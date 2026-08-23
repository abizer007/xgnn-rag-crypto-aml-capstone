"""Real AMLSim fixture synthesis, CETRA embedding realism, and contamination evidence."""

from __future__ import annotations

import json
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from numpy.typing import NDArray

from cetra_aml.augmentation.realism import (
    RealismGraph,
    audit_synthetic_contamination,
    evaluate_synthetic_realism,
    realism_graph_from_compiled,
)
from cetra_aml.augmentation.synthesis import (
    CompiledSyntheticSubgraph,
    UnavailableScenarioProvider,
    compile_scenario,
    deterministic_fixture_scenarios,
    execute_provider_generation,
)
from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.phase7_data import (
    MOTIF_ROLE_NAMES,
    SOURCE_ALERT_SUBGRAPH,
    Phase7Partition,
    SubgraphEventPartition,
    build_phase7_subgraph_records,
    load_amlsim_phase7_subgraphs,
)
from cetra_aml.evaluation.phase8 import _forward, _load_phase7_model
from cetra_aml.evaluation.temporal_data import TemporalPartition
from cetra_aml.models.cetra_motif import CetraMotifModel
from cetra_aml.schema_validation import load_schema, validate_record

FloatArray = NDArray[np.float64]


def _real_graphs(
    partition: SubgraphEventPartition,
    records_by_id: dict[str, Any],
    transactions: MappingArray,
) -> list[RealismGraph]:
    tx_ids = transactions["tx_id"].astype(np.int64)
    result: list[RealismGraph] = []
    for group, group_id in enumerate(partition.group_ids):
        record = records_by_id[group_id]
        if record.source_label_type != SOURCE_ALERT_SUBGRAPH:
            continue
        member_ids = np.asarray(record.member_transaction_ids, dtype=np.int64)
        rows = np.searchsorted(tx_ids, member_ids)
        if not np.array_equal(tx_ids[rows], member_ids):
            raise ValueError("source subgraph references a missing transaction")
        selected = partition.events.motif_roles[partition.group_index == group]
        role_present = selected.max(dim=0).values.cpu().numpy() > 0.5
        result.append(
            RealismGraph(
                graph_id=group_id,
                split=record.split_assignment,
                account_ids=tuple(str(value) for value in record.member_account_ids),
                transaction_ids=tuple(str(value) for value in record.member_transaction_ids),
                source_accounts=tuple(
                    str(value) for value in transactions["source_index"][rows].astype(np.int64)
                ),
                destination_accounts=tuple(
                    str(value) for value in transactions["target_index"][rows].astype(np.int64)
                ),
                timestamps=tuple(int(value) for value in transactions["timestamp"][rows]),
                amounts=tuple(float(value) for value in transactions["amount"][rows]),
                transaction_types=tuple(int(value) for value in transactions["tx_type"][rows]),
                motif_roles=tuple(
                    name
                    for name, present in zip(MOTIF_ROLE_NAMES, role_present, strict=True)
                    if present
                ),
            )
        )
    return result


MappingArray = dict[str, NDArray[Any]]


def _load_transactions(root: Path) -> MappingArray:
    path = root / "data" / "prepared" / "amlsim" / "transactions.npz"
    manifest = json.loads(
        (root / "data" / "prepared" / "amlsim" / "manifest.json").read_text(encoding="utf-8")
    )
    if sha256_file(path) != str(manifest["prepared_checksums"]["transactions.npz"]):
        raise ValueError("prepared AMLSim transaction checksum mismatch")
    with np.load(path, allow_pickle=False) as archive:
        return {name: archive[name] for name in archive.files}


def _subgraph_embeddings(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: SubgraphEventPartition,
) -> FloatArray:
    device = next(model.parameters()).device
    with torch.no_grad():
        output = _forward(
            model,
            node_features.to(device),
            partition.events,
            device,
            group_index=partition.group_index,
            group_count=len(partition.labels),
        )
    if output.subgraph_embeddings is None:
        raise RuntimeError("CETRA-MoTIF did not return subgraph embeddings")
    return output.subgraph_embeddings.detach().cpu().numpy().astype(np.float64)


def _synthetic_motif_roles(graph: CompiledSyntheticSubgraph) -> torch.Tensor:
    count = len(graph.transaction_ids)
    values = torch.zeros((count, len(MOTIF_ROLE_NAMES)), dtype=torch.float32)
    prior_in: dict[str, int] = defaultdict(int)
    prior_out: dict[str, int] = defaultdict(int)
    adjacency: dict[str, set[str]] = defaultdict(set)
    for index, (source, destination) in enumerate(
        zip(graph.source_accounts, graph.destination_accounts, strict=True)
    ):
        values[index, 0] = float(prior_in[destination] >= 1)
        values[index, 1] = float(prior_out[source] >= 1)
        values[index, 2] = float(prior_in[source] >= 1 and prior_out[source] >= 1)
        values[index, 3] = float(destination in adjacency[source])
        values[index, 4] = float(prior_in[source] > 0 and prior_out[destination] > 0)
        values[index, 5] = float(prior_in[source] + prior_out[destination] == 0)
        values[index, 6] = float(source in adjacency[destination])
        values[index, 7] = float(prior_in[source] > 0 and prior_out[source] > 0)
        values[index, 8] = float(prior_in[destination] + prior_out[source] >= 2)
        values[index, 9] = float(prior_in[source] + prior_out[destination] <= 1)
        adjacency[source].add(destination)
        prior_out[source] += 1
        prior_in[destination] += 1
    return values


def _synthetic_partition(
    graph: CompiledSyntheticSubgraph, history_size: int
) -> tuple[torch.Tensor, Phase7Partition]:
    account_index = {value: index for index, value in enumerate(graph.account_ids)}
    source = np.asarray([account_index[value] for value in graph.source_accounts], dtype=np.int64)
    destination = np.asarray(
        [account_index[value] for value in graph.destination_accounts], dtype=np.int64
    )
    timestamps = np.asarray(graph.relative_steps, dtype=np.int64)
    log_amount = np.log1p(np.asarray(graph.amounts, dtype=np.float64)).astype(np.float32)
    tx_type = np.asarray(graph.transaction_types, dtype=np.float32)
    count = len(source)
    source_history = np.zeros((count, history_size, 4), dtype=np.float32)
    destination_history = np.zeros((count, history_size, 4), dtype=np.float32)
    source_mask = np.zeros((count, history_size), dtype=np.bool_)
    destination_mask = np.zeros((count, history_size), dtype=np.bool_)
    state: list[deque[tuple[int, float, float, float]]] = [
        deque(maxlen=history_size) for _ in graph.account_ids
    ]
    for index in range(count):
        for output, mask, account in (
            (source_history, source_mask, int(source[index])),
            (destination_history, destination_mask, int(destination[index])),
        ):
            entries = list(state[account])
            start = history_size - len(entries)
            for offset, (timestamp, direction, amount, kind) in enumerate(entries, start=start):
                output[index, offset] = (
                    direction,
                    amount,
                    kind,
                    float(timestamps[index] - timestamp),
                )
                mask[index, offset] = True
        state[int(source[index])].append(
            (int(timestamps[index]), 1.0, float(log_amount[index]), float(tx_type[index]))
        )
        state[int(destination[index])].append(
            (int(timestamps[index]), -1.0, float(log_amount[index]), float(tx_type[index]))
        )
    edge_features = np.column_stack((log_amount, np.log1p(timestamps), tx_type)).astype(np.float32)
    motif = _synthetic_motif_roles(graph)
    subgraph = torch.zeros((count, 8), dtype=torch.float32)
    subgraph[:, 0] = torch.arange(1, count + 1, dtype=torch.float32) / count
    subgraph[:, 1] = len(graph.account_ids) / 10.0
    subgraph[:, 2] = float(max(graph.relative_steps) - min(graph.relative_steps)) / 180.0
    subgraph[:, 3] = torch.from_numpy(source_mask.mean(axis=1).astype(np.float32))
    subgraph[:, 4] = torch.from_numpy(destination_mask.mean(axis=1).astype(np.float32))
    subgraph[:, 5] = float(log_amount.mean())
    subgraph[:, 6] = float(log_amount.max())
    subgraph[:, 7] = float(len(set(graph.transaction_types)) == 1)
    relation = torch.zeros((count, 4), dtype=torch.float32)
    relation[:, 0] = torch.from_numpy(source_mask.mean(axis=1).astype(np.float32))
    relation[:, 1] = relation[:, 0]
    relation[:, 2] = torch.from_numpy(destination_mask.mean(axis=1).astype(np.float32))
    relation[:, 3] = relation[:, 2]
    temporal = TemporalPartition(
        rows=np.arange(count, dtype=np.int64),
        identifiers=torch.arange(count, dtype=torch.int64),
        timestamps=torch.from_numpy(timestamps),
        endpoints=torch.from_numpy(np.stack((source, destination))),
        edge_features=torch.from_numpy(edge_features),
        labels=torch.ones(count, dtype=torch.float32),
        source_history=torch.from_numpy(source_history),
        destination_history=torch.from_numpy(destination_history),
        source_mask=torch.from_numpy(source_mask),
        destination_mask=torch.from_numpy(destination_mask),
        original_count=count,
        sampled=False,
    )
    return torch.ones((len(graph.account_ids), 1), dtype=torch.float32), Phase7Partition(
        temporal, motif, subgraph, relation
    )


def _synthetic_embeddings(
    model: CetraMotifModel,
    graphs: list[CompiledSyntheticSubgraph],
    *,
    history_size: int,
) -> FloatArray:
    device = next(model.parameters()).device
    result: list[FloatArray] = []
    for graph in graphs:
        nodes, partition = _synthetic_partition(graph, history_size)
        group_index = torch.zeros(len(graph.transaction_ids), dtype=torch.long)
        with torch.no_grad():
            output = _forward(
                model,
                nodes.to(device),
                partition,
                device,
                group_index=group_index,
                group_count=1,
            )
        if output.subgraph_embeddings is None:
            raise RuntimeError("synthetic CETRA embedding compilation failed")
        result.append(output.subgraph_embeddings.detach().cpu().numpy().astype(np.float64))
    return np.concatenate(result, axis=0)


def run_phase8_synthesis_realism(root: Path | None = None) -> dict[str, Any]:
    """Execute offline provider behavior plus real AMLSim fixture realism/contamination audits."""
    base = root or project_root()
    synthesis_config = yaml.safe_load(
        (base / "configs" / "models" / "phase8" / "synthesis.yaml").read_text(encoding="utf-8")
    )
    realism_config = yaml.safe_load(
        (base / "configs" / "models" / "phase8" / "realism.yaml").read_text(encoding="utf-8")
    )
    schema_text = json.dumps(load_schema("synthetic_scenario"), sort_keys=True)
    _, provider_execution = execute_provider_generation(
        UnavailableScenarioProvider(), schema_text=schema_text, seed=42
    )
    transactions = _load_transactions(base)
    split_archive = np.load(
        base / "data_registry" / "split_indices" / "amlsim" / "indices.npz",
        allow_pickle=False,
    )
    train_rows = np.flatnonzero(split_archive["temporal"] == 0)
    raw_train_amounts = transactions["amount"][train_rows].astype(np.float64)
    train_amounts = raw_train_amounts[np.isfinite(raw_train_amounts) & (raw_train_amounts > 0.0)]
    train_timestamps = np.sort(transactions["timestamp"][train_rows].astype(np.int64))
    train_gaps = np.maximum(np.diff(train_timestamps), 1)
    train_types = transactions["tx_type"][train_rows].astype(np.int64)
    compiled: list[CompiledSyntheticSubgraph] = []
    for seed in synthesis_config["fixture_generation_seeds"]:
        for scenario in deterministic_fixture_scenarios():
            compiled.append(
                compile_scenario(
                    scenario,
                    training_amounts=train_amounts,
                    training_step_gaps=train_gaps,
                    training_transaction_types=train_types,
                    split="train",
                    seed=int(seed),
                    provider_metadata={
                        "semantic_source": "DETERMINISTIC_CI_FIXTURE_NOT_REAL_LLM",
                        "provider_model": "FIXTURE",
                        "prompt_fingerprint": provider_execution["prompt_fingerprint"],
                        "response_checksum": stable_sha256(scenario.to_record()),
                        "generation_settings": {"fixture": True},
                    },
                )
            )
    records, _ = build_phase7_subgraph_records(base, seed=42)
    records_by_id = {record.subgraph_id: record for record in records}
    phase7 = yaml.safe_load(
        (base / "configs" / "models" / "phase7" / "frozen_canonical.yaml").read_text(
            encoding="utf-8"
        )
    )
    model_config = cast(dict[str, Any], phase7["model_configuration"])
    subgraphs = load_amlsim_phase7_subgraphs(
        records, history_size=int(model_config["history_size"]), root=base
    )
    model, checkpoint_path = _load_phase7_model(
        base, "amlsim_temporal_v1", model_config, torch.device("cpu")
    )
    model.eval()
    partitions = {
        "train": subgraphs.train,
        "validation": subgraphs.validation,
        "test": subgraphs.test,
    }
    real_graphs = {
        split: _real_graphs(partition, records_by_id, transactions)
        for split, partition in partitions.items()
    }
    real_embeddings = {
        split: _subgraph_embeddings(model, subgraphs.node_features, partition)[
            np.asarray(
                [
                    index
                    for index, group_id in enumerate(partition.group_ids)
                    if records_by_id[group_id].source_label_type == SOURCE_ALERT_SUBGRAPH
                ],
                dtype=np.int64,
            )
        ]
        for split, partition in partitions.items()
    }
    synthetic_graphs = [realism_graph_from_compiled(value) for value in compiled]
    synthetic_embeddings = _synthetic_embeddings(
        model, compiled, history_size=int(model_config["history_size"])
    )
    realism = evaluate_synthetic_realism(
        real_graphs["train"],
        synthetic_graphs,
        real_embeddings=real_embeddings["train"],
        synthetic_embeddings=synthetic_embeddings,
        seed=42,
    )
    thresholds = realism_config["contamination"]
    contamination = audit_synthetic_contamination(
        synthetic_graphs,
        real_graphs,
        synthetic_embeddings=synthetic_embeddings,
        reference_embeddings=real_embeddings,
        near_feature_distance_threshold=float(
            thresholds["standardized_feature_distance_threshold"]
        ),
        near_embedding_cosine_threshold=float(thresholds["embedding_cosine_similarity_threshold"]),
    )
    synthesis_evidence: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 8,
        "task_id": "P039",
        "implementation_status": "COMPLETE",
        "real_llm_execution": provider_execution,
        "fixture_status": "EXECUTED_FOR_OFFLINE_VALIDATION_NOT_REAL_LLM",
        "fixture_scenario_count": len(compiled),
        "fixture_fingerprints": [value.fingerprint for value in compiled],
        "allowed_source_typologies": ["cycle", "fan_in"],
        "numeric_source_partition": "train",
        "numeric_training_row_count": len(train_rows),
        "numeric_positive_finite_amount_count": len(train_amounts),
        "credentials_recorded": False,
        "canonical_synthetic_benchmark_available": False,
        "canonical_synthetic_benchmark_blocker": "EXECUTION_BLOCKED_NO_PROVIDER",
    }
    validate_record(synthesis_evidence, "phase8_synthesis_evidence")
    synthesis_path = base / "evaluation_registry" / "phase8_synthesis_evidence.json"
    atomic_write_text(
        synthesis_path, json.dumps(synthesis_evidence, indent=2, sort_keys=True) + "\n"
    )
    realism_evidence: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 8,
        "task_id": "P040",
        "dataset_id": "amlsim",
        "scope": "DETERMINISTIC_FIXTURE_VERSUS_REAL_TRAINING_SOURCE_ALERT_SUBGRAPHS",
        "cetra_checkpoint_path": str(checkpoint_path.relative_to(base)).replace("\\", "/"),
        "cetra_checkpoint_sha256": sha256_file(checkpoint_path),
        "learned_representation": "frozen_cetra_motif_subgraph_embedding",
        "realism": realism,
        "contamination": contamination,
        "admission_status": "ADMITTED_FIXTURE_DIAGNOSTIC_ONLY"
        if contamination["status"] == "PASS"
        else "REJECTED",
        "real_llm_training_admission": False,
        "claim_limit": "fixture_diagnostics_do_not_establish_real_llm_realism_or_model_benefit",
    }
    validate_record(realism_evidence, "phase8_realism_evidence")
    realism_path = base / "evaluation_registry" / "phase8_realism_evidence.json"
    atomic_write_text(realism_path, json.dumps(realism_evidence, indent=2, sort_keys=True) + "\n")
    return {
        "synthesis_evidence": str(synthesis_path.relative_to(base)).replace("\\", "/"),
        "realism_evidence": str(realism_path.relative_to(base)).replace("\\", "/"),
        "provider_status": provider_execution["real_llm_execution_status"],
        "fixture_count": len(compiled),
        "contamination_status": contamination["status"],
    }
