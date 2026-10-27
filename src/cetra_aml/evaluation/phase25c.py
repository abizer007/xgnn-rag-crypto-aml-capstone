"""Phase 25C development-only native AMLSim and Elliptic control experiments.

The module deliberately excludes temporal-test transactions from model tensors.  It reuses the
registered Phase 7 feature semantics while deriving a separate temporal subgraph view because the
legacy subgraph-disjoint assignments cross the immutable transaction cutoffs.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import platform
import subprocess
import time
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from torch import nn
from torch.nn import functional as F

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.data.split_registry import validate_registered_split
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.gnn_data import _required, _verified_npz
from cetra_aml.evaluation.phase7_data import (
    MATCHED_NON_ALERT_SUBGRAPH,
    SOURCE_ALERT_SUBGRAPH,
    Phase7Partition,
    SubgraphEventPartition,
    SubgraphRecord,
    _bounded_context,
    records_fingerprint,
)
from cetra_aml.evaluation.phase25 import (
    NvidiaSmiMonitor,
    calibration_metrics,
    gpu_queue,
    select_validation_threshold,
    topology_audit,
    topology_edges,
    validation_metrics,
)
from cetra_aml.evaluation.temporal_data import (
    TemporalPartition,
    build_causal_histories,
    stable_event_order,
)
from cetra_aml.losses.rare_event import (
    ClassWeights,
    cetra_rare_transaction_loss,
    training_class_weights,
    weighted_binary_cross_entropy,
)
from cetra_aml.models.cetra_motif import (
    CetraMotifModel,
    CetraMotifOutput,
    bernoulli_jensen_shannon,
    build_cetra_motif_model,
    cross_scale_consistency,
    phase7_metadata_dict,
)
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.schema_validation import validate_record
from cetra_aml.utils.compute import memory_telemetry, reset_memory_telemetry

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]
MotifVariant = Literal[
    "full",
    "without_relation",
    "without_motif",
    "temporal_only",
    "without_auxiliary_losses",
]
LossArm = Literal["bce", "inverse_frequency_bce", "cetra_rare"]
GraphArchitecture = Literal["feature_mlp", "graphsage"]
GraphTopology = Literal["none", "real", "no_edge"]

MOTIF_VARIANTS: tuple[MotifVariant, ...] = (
    "full",
    "without_relation",
    "without_motif",
    "temporal_only",
    "without_auxiliary_losses",
)
LOSS_ARMS: tuple[LossArm, ...] = ("bce", "inverse_frequency_bce", "cetra_rare")


@dataclass(frozen=True, slots=True)
class NativeRunRequest:
    """One corrected native CETRA-MoTIF development experiment."""

    config_path: Path
    seed: int
    variant: MotifVariant = "full"
    loss: LossArm = "inverse_frequency_bce"
    comparison: Literal["motif_ablation", "rare_benchmark"] = "motif_ablation"


@dataclass(frozen=True, slots=True)
class GraphControlRequest:
    """One Elliptic feature/GraphSAGE control under the Phase 25B budget."""

    config_path: Path
    seed: int
    architecture: GraphArchitecture
    topology: GraphTopology


@dataclass(frozen=True, slots=True)
class DevelopmentData:
    """Train/validation-only native tensors and immutable lineage."""

    node_features: torch.Tensor
    train: Phase7Partition
    validation: Phase7Partition
    subgraph_node_features: torch.Tensor
    subgraph_train: SubgraphEventPartition
    subgraph_validation: SubgraphEventPartition
    metadata: Mapping[str, Any]


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _git_revision(root: Path) -> str:
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        return f"{revision}-dirty" if dirty else revision
    except (OSError, subprocess.SubprocessError):
        return "UNAVAILABLE"


def _seed(seed: int) -> None:
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.benchmark = False


def load_native_config(path: Path) -> dict[str, Any]:
    """Load and fail closed on the native Phase 25C protocol."""
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Phase 25C native configuration must be a mapping")
    config = cast(dict[str, Any], value)
    training = cast(dict[str, Any], config["training"])
    if config.get("phase") != "PHASE_25C":
        raise ValueError("native configuration must identify PHASE_25C")
    if config.get("split_id") != "amlsim_temporal_v1":
        raise ValueError("native Phase 25C requires the immutable temporal split")
    if training.get("device") != "cuda" or training.get("allow_cpu_fallback") is not False:
        raise ValueError("canonical native runs require fail-closed CUDA")
    if training.get("test_partition_access") != "forbidden":
        raise ValueError("native Phase 25C must forbid test-partition access")
    if int(training["maximum_epochs"]) != 200:
        raise ValueError("native Phase 25C requires a 200-epoch ceiling")
    if int(training["minimum_diagnostic_epochs"]) >= 100:
        raise ValueError("the Elliptic 100-epoch floor must not be copied to native AMLSim")
    if tuple(config["seeds"]) != (13, 29, 42, 71, 101):
        raise ValueError("native Phase 25C seeds are not canonical")
    return config


def load_graph_config(path: Path) -> dict[str, Any]:
    """Load and validate the matched Elliptic control protocol."""
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Phase 25C graph configuration must be a mapping")
    config = cast(dict[str, Any], value)
    training = cast(dict[str, Any], config["training"])
    if config.get("phase") != "PHASE_25C" or config.get("dataset_id") != "elliptic":
        raise ValueError("graph controls must identify Phase 25C Elliptic")
    if training.get("device") != "cuda" or training.get("allow_cpu_fallback") is not False:
        raise ValueError("graph controls require fail-closed CUDA")
    if training.get("test_partition_access") != "forbidden":
        raise ValueError("graph controls must preserve the locked-test firewall")
    return config


def _temporal_partition(
    transaction: Mapping[str, npt.NDArray[Any]],
    rows: IntArray,
    edge_values: npt.NDArray[np.float32],
    histories: tuple[
        npt.NDArray[np.float32],
        npt.NDArray[np.float32],
        npt.NDArray[np.bool_],
        npt.NDArray[np.bool_],
    ],
) -> TemporalPartition:
    endpoints = np.stack(
        (
            transaction["source_index"][rows].astype(np.int64),
            transaction["target_index"][rows].astype(np.int64),
        )
    )
    return TemporalPartition(
        rows=rows,
        identifiers=torch.from_numpy(transaction["tx_id"][rows].astype(np.int64)),
        timestamps=torch.from_numpy(transaction["timestamp"][rows].astype(np.int64)),
        endpoints=torch.from_numpy(endpoints),
        edge_features=torch.from_numpy(edge_values[rows]),
        labels=torch.from_numpy(transaction["fraud"][rows].astype(np.float32)),
        source_history=torch.from_numpy(histories[0]),
        destination_history=torch.from_numpy(histories[1]),
        source_mask=torch.from_numpy(histories[2]),
        destination_mask=torch.from_numpy(histories[3]),
        original_count=len(rows),
        sampled=False,
    )


def _phase7_partition(
    temporal: TemporalPartition,
    context: tuple[npt.NDArray[np.float32], npt.NDArray[np.float32], npt.NDArray[np.float32]],
) -> Phase7Partition:
    return Phase7Partition(
        temporal=temporal,
        motif_roles=torch.from_numpy(context[0]),
        subgraph_features=torch.from_numpy(context[1]),
        relation_features=torch.from_numpy(context[2]),
    )


def _read_temporal_subgraph_records(
    root: Path, *, train_end: int, validation_end: int
) -> tuple[list[SubgraphRecord], list[SubgraphRecord], dict[str, Any]]:
    directory = root / "data/prepared/amlsim/phase7_subgraphs"
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key, filename in (
        ("source_alerts", "source_alert_subgraphs.jsonl"),
        ("matched_negatives", "matched_non_alert_subgraphs.jsonl"),
    ):
        path = directory / filename
        if sha256_file(path) != manifest["artifacts"][key]["sha256"]:
            raise ValueError(f"Phase 7 subgraph artifact checksum mismatch: {path}")
    train: list[SubgraphRecord] = []
    validation: list[SubgraphRecord] = []
    excluded_test_count = 0
    for filename in ("source_alert_subgraphs.jsonl", "matched_non_alert_subgraphs.jsonl"):
        path = directory / filename
        for line in path.read_text(encoding="utf-8").splitlines():
            payload = cast(dict[str, Any], json.loads(line))
            end = int(payload["end_timestamp"])
            if end <= train_end:
                payload["split_assignment"] = "train"
                train.append(SubgraphRecord(**payload))
            elif end <= validation_end:
                payload["split_assignment"] = "validation"
                validation.append(SubgraphRecord(**payload))
            else:
                excluded_test_count += 1
    train.sort(key=lambda item: item.subgraph_id)
    validation.sort(key=lambda item: item.subgraph_id)
    for name, records in (("train", train), ("validation", validation)):
        labels = {record.source_label_type for record in records}
        if labels != {SOURCE_ALERT_SUBGRAPH, MATCHED_NON_ALERT_SUBGRAPH}:
            raise ValueError(f"temporal {name} subgraphs do not contain both source label classes")
    train_ids = {tx for record in train for tx in record.member_transaction_ids}
    validation_ids = {tx for record in validation for tx in record.member_transaction_ids}
    overlap = len(train_ids & validation_ids)
    if overlap:
        raise ValueError("temporal subgraph reassignment has train/validation transaction overlap")
    audit = {
        "split_id": "amlsim_phase25c_temporal_subgraphs_v1",
        "source_manifest_sha256": sha256_file(manifest_path),
        "training_cutoff_inclusive": train_end,
        "validation_start_inclusive": train_end + 1,
        "validation_end_inclusive": validation_end,
        "train_record_count": len(train),
        "validation_record_count": len(validation),
        "excluded_locked_test_record_count": excluded_test_count,
        "train_validation_transaction_overlap": overlap,
        "matched_negative_construction": manifest["negative_sampling"],
        "source_semantics": {
            "positive": SOURCE_ALERT_SUBGRAPH,
            "negative": MATCHED_NON_ALERT_SUBGRAPH,
            "legal_conduct_claimed": False,
        },
    }
    audit["fingerprint"] = stable_sha256(audit)
    return train, validation, audit


def _select_partition_rows(
    records: Sequence[SubgraphRecord], tx_lookup: Mapping[int, int]
) -> tuple[
    tuple[IntArray, torch.Tensor, torch.Tensor, tuple[str, ...]],
    torch.Tensor,
]:
    rows: list[int] = []
    groups: list[int] = []
    labels: list[float] = []
    typology: list[int] = []
    typology_encoding = {"cycle": 0, "fan_in": 1}
    for group, record in enumerate(records):
        labels.append(float(record.source_label_type == SOURCE_ALERT_SUBGRAPH))
        typology.append(typology_encoding.get(record.source_typology or "", -1))
        for identifier in record.member_transaction_ids:
            rows.append(tx_lookup[identifier])
            groups.append(group)
    if len(rows) != len(set(rows)):
        raise ValueError("Phase 25C subgraph event membership overlaps within a partition")
    return (
        np.asarray(rows, dtype=np.int64),
        torch.tensor(groups, dtype=torch.long),
        torch.tensor(labels, dtype=torch.float32),
        tuple(record.subgraph_id for record in records),
    ), torch.tensor(typology, dtype=torch.long)


def _subgraph_partition_from_full(
    transaction: Mapping[str, npt.NDArray[Any]],
    full: Phase7Partition,
    full_rows: IntArray,
    records: Sequence[SubgraphRecord],
    tx_lookup: Mapping[int, int],
) -> SubgraphEventPartition:
    selection, typology_labels = _select_partition_rows(records, tx_lookup)
    selected_rows, group_index, labels, group_ids = selection
    positions = {int(row): index for index, row in enumerate(full_rows)}
    try:
        local = torch.tensor([positions[int(row)] for row in selected_rows], dtype=torch.long)
    except KeyError as exc:
        raise ValueError("subgraph event falls outside its temporal development partition") from exc
    temporal = full.temporal
    selected_temporal = TemporalPartition(
        rows=selected_rows,
        identifiers=temporal.identifiers[local],
        timestamps=temporal.timestamps[local],
        endpoints=temporal.endpoints[:, local],
        edge_features=temporal.edge_features[local],
        labels=temporal.labels[local],
        source_history=temporal.source_history[local],
        destination_history=temporal.destination_history[local],
        source_mask=temporal.source_mask[local],
        destination_mask=temporal.destination_mask[local],
        original_count=len(selected_rows),
        sampled=False,
    )
    events = Phase7Partition(
        temporal=selected_temporal,
        motif_roles=full.motif_roles[local],
        subgraph_features=full.subgraph_features[local],
        relation_features=full.relation_features[local],
    )
    return SubgraphEventPartition(
        events=events,
        group_index=group_index,
        group_ids=group_ids,
        labels=labels,
        typology_labels=typology_labels,
    )


def _partition_payload(partition: Phase7Partition) -> dict[str, Any]:
    temporal = partition.temporal
    return {
        "rows": torch.from_numpy(temporal.rows),
        "identifiers": temporal.identifiers,
        "timestamps": temporal.timestamps,
        "endpoints": temporal.endpoints,
        "edge_features": temporal.edge_features,
        "labels": temporal.labels,
        "source_history": temporal.source_history,
        "destination_history": temporal.destination_history,
        "source_mask": temporal.source_mask,
        "destination_mask": temporal.destination_mask,
        "motif_roles": partition.motif_roles,
        "subgraph_features": partition.subgraph_features,
        "relation_features": partition.relation_features,
    }


def _partition_from_payload(payload: Mapping[str, Any]) -> Phase7Partition:
    rows = cast(torch.Tensor, payload["rows"])
    temporal = TemporalPartition(
        rows=rows.numpy().astype(np.int64, copy=True),
        identifiers=cast(torch.Tensor, payload["identifiers"]),
        timestamps=cast(torch.Tensor, payload["timestamps"]),
        endpoints=cast(torch.Tensor, payload["endpoints"]),
        edge_features=cast(torch.Tensor, payload["edge_features"]),
        labels=cast(torch.Tensor, payload["labels"]),
        source_history=cast(torch.Tensor, payload["source_history"]),
        destination_history=cast(torch.Tensor, payload["destination_history"]),
        source_mask=cast(torch.Tensor, payload["source_mask"]),
        destination_mask=cast(torch.Tensor, payload["destination_mask"]),
        original_count=len(rows),
        sampled=False,
    )
    return Phase7Partition(
        temporal=temporal,
        motif_roles=cast(torch.Tensor, payload["motif_roles"]),
        subgraph_features=cast(torch.Tensor, payload["subgraph_features"]),
        relation_features=cast(torch.Tensor, payload["relation_features"]),
    )


def _subgraph_payload(partition: SubgraphEventPartition) -> dict[str, Any]:
    return {
        "events": _partition_payload(partition.events),
        "group_index": partition.group_index,
        "group_ids": partition.group_ids,
        "labels": partition.labels,
        "typology_labels": partition.typology_labels,
    }


def _subgraph_from_payload(payload: Mapping[str, Any]) -> SubgraphEventPartition:
    return SubgraphEventPartition(
        events=_partition_from_payload(cast(Mapping[str, Any], payload["events"])),
        group_index=cast(torch.Tensor, payload["group_index"]),
        group_ids=tuple(cast(Sequence[str], payload["group_ids"])),
        labels=cast(torch.Tensor, payload["labels"]),
        typology_labels=cast(torch.Tensor, payload["typology_labels"]),
    )


def prepare_development_data(
    config: Mapping[str, Any], root: Path | None = None, *, rebuild: bool = False
) -> DevelopmentData:
    """Build or load the cached train/validation-only native AMLSim tensors."""
    base = root or project_root()
    model_config = cast(Mapping[str, Any], config["model"])
    history_size = int(model_config["history_size"])
    cache_directory = base / str(cast(Mapping[str, Any], config["execution"])["cache_directory"])
    cache_directory.mkdir(parents=True, exist_ok=True)
    source_key = {
        "split_id": config["split_id"],
        "subgraph_split_id": config["subgraph_split_id"],
        "history_size": history_size,
        "source_phase7_data": sha256_file(base / "src/cetra_aml/evaluation/phase7_data.py"),
        "source_temporal_data": sha256_file(base / "src/cetra_aml/evaluation/temporal_data.py"),
    }
    cache_path = cache_directory / f"native_development_{stable_sha256(source_key)[:16]}.pt"
    if cache_path.exists() and not rebuild:
        payload = cast(
            dict[str, Any], torch.load(cache_path, map_location="cpu", weights_only=True)
        )
        return DevelopmentData(
            node_features=cast(torch.Tensor, payload["node_features"]),
            train=_partition_from_payload(cast(Mapping[str, Any], payload["train"])),
            validation=_partition_from_payload(cast(Mapping[str, Any], payload["validation"])),
            subgraph_node_features=cast(torch.Tensor, payload["subgraph_node_features"]),
            subgraph_train=_subgraph_from_payload(
                cast(Mapping[str, Any], payload["subgraph_train"])
            ),
            subgraph_validation=_subgraph_from_payload(
                cast(Mapping[str, Any], payload["subgraph_validation"])
            ),
            metadata=cast(Mapping[str, Any], payload["metadata"]),
        )

    started = time.perf_counter()
    prepared_root = base / "data/prepared/amlsim"
    manifest = json.loads((prepared_root / "manifest.json").read_text(encoding="utf-8"))
    transaction_all = _verified_npz(
        prepared_root / "transactions.npz",
        str(manifest["prepared_checksums"]["transactions.npz"]),
    )
    _required(
        transaction_all,
        (
            "account_ids",
            "tx_id",
            "source_index",
            "target_index",
            "amount",
            "timestamp",
            "fraud",
            "tx_type",
        ),
        "transactions.npz",
    )
    split_path = base / "data_registry/split_indices/amlsim/amlsim_temporal_v1.json"
    split_validation = validate_registered_split(split_path, repository_root=base)
    if split_validation["valid"] is not True:
        raise ValueError(f"AMLSim temporal split validation failed: {split_validation['issues']}")
    split_manifest = json.loads(split_path.read_text(encoding="utf-8"))
    split_metadata = json.loads(
        (base / "data_registry/split_indices/amlsim/metadata.json").read_text(encoding="utf-8")
    )
    split = _verified_npz(
        base / "data_registry/split_indices/amlsim/indices.npz",
        str(split_metadata["checksum"]),
    )
    codes = split["temporal"].astype(np.uint8)
    development_rows = np.flatnonzero(codes != 2).astype(np.int64)
    development_codes = codes[development_rows]
    transaction = {
        "account_ids": transaction_all["account_ids"],
        **{
            name: transaction_all[name][development_rows]
            for name in (
                "tx_id",
                "source_index",
                "target_index",
                "amount",
                "timestamp",
                "fraud",
                "alert_id",
                "tx_type",
            )
        },
    }
    train_rows = np.flatnonzero(development_codes == 0).astype(np.int64)
    validation_rows = np.flatnonzero(development_codes == 1).astype(np.int64)
    timestamps = transaction["timestamp"].astype(np.int64)
    identifiers = transaction["tx_id"].astype(np.int64)
    train_rows = train_rows[stable_event_order(timestamps[train_rows], identifiers[train_rows])]
    validation_rows = validation_rows[
        stable_event_order(timestamps[validation_rows], identifiers[validation_rows])
    ]
    if int(timestamps[train_rows].max()) > 139 or not 140 <= int(timestamps[validation_rows].min()):
        raise ValueError("AMLSim development rows violate immutable temporal cutoffs")
    log_amount = np.log1p(transaction["amount"].astype(np.float64)).astype(np.float32)
    tx_type = transaction["tx_type"].astype(np.float32)
    edge_values = np.column_stack(
        (log_amount, np.log1p(timestamps.astype(np.float64)), tx_type)
    ).astype(np.float32)
    empty = np.empty(0, dtype=np.int64)
    histories = build_causal_histories(
        source=transaction["source_index"].astype(np.int64),
        destination=transaction["target_index"].astype(np.int64),
        timestamps=timestamps,
        identifiers=identifiers,
        split_codes=development_codes,
        standardized_log_amount=log_amount,
        standardized_tx_type=tx_type,
        selected_rows=(train_rows, validation_rows, empty),
        history_size=history_size,
        split_id="amlsim_temporal_v1",
    )
    contexts = _bounded_context(
        source=transaction["source_index"].astype(np.int64),
        destination=transaction["target_index"].astype(np.int64),
        timestamps=timestamps,
        identifiers=identifiers,
        log_amount=log_amount,
        tx_type=tx_type,
        selected_rows=(train_rows, validation_rows, empty),
        history_size=history_size,
    )
    train = _phase7_partition(
        _temporal_partition(transaction, train_rows, edge_values, histories[0]), contexts[0]
    )
    validation = _phase7_partition(
        _temporal_partition(transaction, validation_rows, edge_values, histories[1]), contexts[1]
    )
    scientific = cast(Mapping[str, Any], config["scientific_contract"])
    subgraph_train_records, subgraph_validation_records, subgraph_audit = (
        _read_temporal_subgraph_records(
            base,
            train_end=int(scientific["temporal_subgraph_training_cutoff_inclusive"]),
            validation_end=int(scientific["temporal_subgraph_validation_end_inclusive"]),
        )
    )
    tx_lookup = {int(identifier): index for index, identifier in enumerate(identifiers)}
    subgraph_train = _subgraph_partition_from_full(
        transaction, train, train_rows, subgraph_train_records, tx_lookup
    )
    combined_rows = np.concatenate((train_rows, validation_rows))
    combined = Phase7Partition(
        temporal=TemporalPartition(
            rows=combined_rows,
            identifiers=torch.cat((train.temporal.identifiers, validation.temporal.identifiers)),
            timestamps=torch.cat((train.temporal.timestamps, validation.temporal.timestamps)),
            endpoints=torch.cat((train.temporal.endpoints, validation.temporal.endpoints), dim=1),
            edge_features=torch.cat(
                (train.temporal.edge_features, validation.temporal.edge_features)
            ),
            labels=torch.cat((train.temporal.labels, validation.temporal.labels)),
            source_history=torch.cat(
                (train.temporal.source_history, validation.temporal.source_history)
            ),
            destination_history=torch.cat(
                (train.temporal.destination_history, validation.temporal.destination_history)
            ),
            source_mask=torch.cat((train.temporal.source_mask, validation.temporal.source_mask)),
            destination_mask=torch.cat(
                (train.temporal.destination_mask, validation.temporal.destination_mask)
            ),
            original_count=len(combined_rows),
            sampled=False,
        ),
        motif_roles=torch.cat((train.motif_roles, validation.motif_roles)),
        subgraph_features=torch.cat((train.subgraph_features, validation.subgraph_features)),
        relation_features=torch.cat((train.relation_features, validation.relation_features)),
    )
    subgraph_validation = _subgraph_partition_from_full(
        transaction, combined, combined_rows, subgraph_validation_records, tx_lookup
    )
    metadata: dict[str, Any] = {
        "dataset_id": "amlsim",
        "prepared_checksum": manifest["prepared_checksums"]["transactions.npz"],
        "split_id": config["split_id"],
        "split_fingerprint": split_manifest["split_fingerprint"],
        "split_artifact_checksum": sha256_file(split_path),
        "train_count": len(train_rows),
        "validation_count": len(validation_rows),
        "locked_test_count_excluded": int((codes == 2).sum()),
        "test_transaction_features_tensorized": False,
        "test_transaction_labels_indexed": False,
        "history_policy": "predict_before_update_bounded_last_k_account_events",
        "history_size": history_size,
        "context_policy": "causal_motif_subgraph_relation_context_without_future_events",
        "subgraph_audit": subgraph_audit,
        "subgraph_records_fingerprint": records_fingerprint(
            [*subgraph_train_records, *subgraph_validation_records]
        ),
        "build_seconds": time.perf_counter() - started,
        "cache_key": stable_sha256(source_key),
        "cache_path": cache_path.relative_to(base).as_posix(),
    }
    payload = {
        "node_features": torch.ones((len(transaction["account_ids"]), 1), dtype=torch.float32),
        "train": _partition_payload(train),
        "validation": _partition_payload(validation),
        "subgraph_node_features": torch.ones(
            (len(transaction["account_ids"]), 1), dtype=torch.float32
        ),
        "subgraph_train": _subgraph_payload(subgraph_train),
        "subgraph_validation": _subgraph_payload(subgraph_validation),
        "metadata": metadata,
    }
    temporary = cache_path.with_suffix(".tmp")
    torch.save(payload, temporary)
    temporary.replace(cache_path)
    return DevelopmentData(
        node_features=cast(torch.Tensor, payload["node_features"]),
        train=train,
        validation=validation,
        subgraph_node_features=cast(torch.Tensor, payload["subgraph_node_features"]),
        subgraph_train=subgraph_train,
        subgraph_validation=subgraph_validation,
        metadata=metadata,
    )


def _slice_partition(partition: Phase7Partition, start: int, stop: int) -> Phase7Partition:
    temporal = partition.temporal
    return Phase7Partition(
        temporal=TemporalPartition(
            rows=temporal.rows[start:stop],
            identifiers=temporal.identifiers[start:stop],
            timestamps=temporal.timestamps[start:stop],
            endpoints=temporal.endpoints[:, start:stop],
            edge_features=temporal.edge_features[start:stop],
            labels=temporal.labels[start:stop],
            source_history=temporal.source_history[start:stop],
            destination_history=temporal.destination_history[start:stop],
            source_mask=temporal.source_mask[start:stop],
            destination_mask=temporal.destination_mask[start:stop],
            original_count=temporal.original_count,
            sampled=temporal.sampled,
        ),
        motif_roles=partition.motif_roles[start:stop],
        subgraph_features=partition.subgraph_features[start:stop],
        relation_features=partition.relation_features[start:stop],
    )


def _move_partition(partition: Phase7Partition, device: torch.device) -> Phase7Partition:
    temporal = partition.temporal
    return Phase7Partition(
        temporal=replace(
            temporal,
            identifiers=temporal.identifiers.to(device),
            timestamps=temporal.timestamps.to(device),
            endpoints=temporal.endpoints.to(device),
            edge_features=temporal.edge_features.to(device),
            labels=temporal.labels.to(device),
            source_history=temporal.source_history.to(device),
            destination_history=temporal.destination_history.to(device),
            source_mask=temporal.source_mask.to(device),
            destination_mask=temporal.destination_mask.to(device),
        ),
        motif_roles=partition.motif_roles.to(device),
        subgraph_features=partition.subgraph_features.to(device),
        relation_features=partition.relation_features.to(device),
    )


def _move_subgraphs(
    partition: SubgraphEventPartition, device: torch.device
) -> SubgraphEventPartition:
    return SubgraphEventPartition(
        events=_move_partition(partition.events, device),
        group_index=partition.group_index.to(device),
        group_ids=partition.group_ids,
        labels=partition.labels.to(device),
        typology_labels=partition.typology_labels.to(device),
    )


def _forward_native(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: Phase7Partition,
    *,
    group_index: torch.Tensor | None = None,
    group_count: int | None = None,
) -> CetraMotifOutput:
    temporal = partition.temporal
    return cast(
        CetraMotifOutput,
        model(
            node_features,
            temporal.endpoints,
            temporal.edge_features,
            temporal.source_history,
            temporal.destination_history,
            temporal.source_mask,
            temporal.destination_mask,
            partition.subgraph_features,
            partition.motif_roles,
            partition.relation_features,
            group_index,
            group_count,
        ),
    )


def _camouflage_on_device(
    partition: Phase7Partition, *, probability: float, seed: int
) -> Phase7Partition:
    temporal = partition.temporal
    source_history = temporal.source_history.clone()
    destination_history = temporal.destination_history.clone()
    source_mask = temporal.source_mask.clone()
    destination_mask = temporal.destination_mask.clone()
    generator = torch.Generator(device=source_mask.device).manual_seed(seed)
    source_drop = torch.rand(source_mask.shape, generator=generator, device=source_mask.device)
    destination_drop = torch.rand(
        destination_mask.shape, generator=generator, device=destination_mask.device
    )
    source_mask &= source_drop >= probability
    destination_mask &= destination_drop >= probability
    source_history[~source_mask] = 0.0
    destination_history[~destination_mask] = 0.0
    return Phase7Partition(
        temporal=replace(
            temporal,
            source_history=source_history,
            destination_history=destination_history,
            source_mask=source_mask,
            destination_mask=destination_mask,
        ),
        motif_roles=partition.motif_roles,
        subgraph_features=partition.subgraph_features,
        relation_features=partition.relation_features,
    )


def _resolved_model_config(config: Mapping[str, Any], variant: MotifVariant) -> dict[str, Any]:
    base = copy.deepcopy(cast(dict[str, Any], config["model"]))
    override = cast(Mapping[str, Any], cast(Mapping[str, Any], config["variants"])[variant])
    base.update(override)
    return base


def _state_fingerprint(model: nn.Module) -> str:
    digest = hashlib.sha256()
    for name, value in sorted(model.state_dict().items()):
        digest.update(name.encode("utf-8"))
        digest.update(str(value.dtype).encode("ascii"))
        digest.update(np.ascontiguousarray(value.detach().cpu().numpy()).tobytes())
    return digest.hexdigest()


def _class_weights(
    labels: torch.Tensor, loss: LossArm, config: Mapping[str, Any]
) -> ClassWeights | None:
    if loss == "bce":
        return None
    strategy = "inverse_frequency" if loss == "inverse_frequency_bce" else "effective_number"
    rare = cast(Mapping[str, Any], config["rare"])
    return training_class_weights(
        labels.detach().cpu(),
        strategy=cast(Any, strategy),
        beta=float(rare["effective_number_beta"]),
        split="train",
    )


def _transaction_loss(
    logits: torch.Tensor,
    labels: torch.Tensor,
    structure: torch.Tensor,
    *,
    loss: LossArm,
    weights: ClassWeights | None,
    config: Mapping[str, Any],
    seed: int,
) -> tuple[torch.Tensor, dict[str, Any] | None]:
    if loss == "bce":
        return F.binary_cross_entropy_with_logits(logits, labels.to(logits)), None
    if weights is None:
        raise ValueError("weighted native objective is missing training-only class weights")
    if loss == "inverse_frequency_bce":
        return weighted_binary_cross_entropy(logits, labels, weights), None
    rare = cast(Mapping[str, Any], config["rare"])
    losses, selection = cetra_rare_transaction_loss(
        logits,
        labels,
        structure,
        weights,
        split="train",
        alpha_positive=float(rare["alpha_positive"]),
        alpha_negative=float(rare["alpha_negative"]),
        gamma_positive=float(rare["gamma_positive"]),
        gamma_negative=float(rare["gamma_negative"]),
        lambda_ranking=float(rare["lambda_ranking"]),
        ranking_temperature=float(rare["ranking_temperature"]),
        maximum_pairs=int(rare["ranking_maximum_pairs_per_batch"]),
        hard_fraction=float(rare["hard_negative_fraction"]),
        seed=seed,
    )
    return losses["total"], {
        "rarity_focal": float(losses["rarity_focal"].detach().cpu()),
        "ranking": float(losses["ranking"].detach().cpu()),
        "positive_pairs": int(selection.positive_indices.numel()),
        "hard_negatives": selection.hard_count,
        "random_negatives": selection.random_count,
    }


def _native_objective(
    clean: CetraMotifOutput,
    labels: torch.Tensor,
    structure: torch.Tensor,
    *,
    loss: LossArm,
    weights: ClassWeights | None,
    config: Mapping[str, Any],
    model_config: Mapping[str, Any],
    seed: int,
    camouflage: CetraMotifOutput | None = None,
    subgraph_labels: torch.Tensor | None = None,
    typology_labels: torch.Tensor | None = None,
    group_index: torch.Tensor | None = None,
) -> tuple[torch.Tensor, dict[str, float], dict[str, Any] | None]:
    transaction, rare_audit = _transaction_loss(
        clean.transaction_logits,
        labels,
        structure,
        loss=loss,
        weights=weights,
        config=config,
        seed=seed,
    )
    zero = transaction.new_zeros(())
    subgraph = zero
    typology = zero
    camouflage_loss = zero
    cross_scale = zero
    if subgraph_labels is not None:
        if clean.subgraph_logits is None:
            raise ValueError("subgraph labels require subgraph logits")
        subgraph = F.binary_cross_entropy_with_logits(
            clean.subgraph_logits, subgraph_labels.to(clean.subgraph_logits)
        )
    if typology_labels is not None:
        if clean.typology_logits is None:
            raise ValueError("typology labels require typology logits")
        known = typology_labels >= 0
        if known.any():
            typology = F.cross_entropy(clean.typology_logits[known], typology_labels[known])
    if camouflage is not None:
        camouflage_loss = bernoulli_jensen_shannon(
            clean.transaction_logits, camouflage.transaction_logits
        )
    if subgraph_labels is not None and group_index is not None:
        if clean.subgraph_logits is None:
            raise ValueError("cross-scale objective requires subgraph logits")
        cross_scale = cross_scale_consistency(
            clean.transaction_logits,
            clean.subgraph_logits,
            group_index,
            len(subgraph_labels),
        )
    total = (
        transaction
        + float(model_config.get("lambda_subgraph", 0.0)) * subgraph
        + float(model_config.get("lambda_typology", 0.0)) * typology
        + float(model_config.get("lambda_camouflage", 0.0)) * camouflage_loss
        + float(model_config.get("lambda_cross_scale", 0.0)) * cross_scale
    )
    components = {
        "transaction": float(transaction.detach().cpu()),
        "subgraph": float(subgraph.detach().cpu()),
        "typology": float(typology.detach().cpu()),
        "camouflage": float(camouflage_loss.detach().cpu()),
        "cross_scale": float(cross_scale.detach().cpu()),
        "total": float(total.detach().cpu()),
    }
    return total, components, rare_audit


def _partition_scores(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: Phase7Partition,
    *,
    batch_size: int,
) -> FloatArray:
    scores: list[FloatArray] = []
    for start in range(0, len(partition.temporal.labels), batch_size):
        stop = min(start + batch_size, len(partition.temporal.labels))
        output = _forward_native(model, node_features, _slice_partition(partition, start, stop))
        scores.append(
            torch.sigmoid(output.transaction_logits).float().cpu().numpy().astype(np.float64)
        )
    return np.concatenate(scores)


def _subgraph_scores(
    model: CetraMotifModel,
    node_features: torch.Tensor,
    partition: SubgraphEventPartition,
) -> tuple[FloatArray, npt.NDArray[np.int64], dict[str, Any]]:
    output = _forward_native(
        model,
        node_features,
        partition.events,
        group_index=partition.group_index,
        group_count=len(partition.labels),
    )
    if output.subgraph_logits is None:
        raise ValueError("native model did not emit subgraph logits")
    scores = torch.sigmoid(output.subgraph_logits).float().cpu().numpy().astype(np.float64)
    labels = partition.labels.cpu().numpy().astype(np.int64)
    typology_labels = partition.typology_labels.cpu().numpy().astype(np.int64)
    if output.typology_logits is None:
        typology: dict[str, Any] = {"status": "DISABLED", "macro_f1": None}
    else:
        known = typology_labels >= 0
        predictions = output.typology_logits.argmax(dim=1).cpu().numpy().astype(np.int64)
        typology = {
            "status": "CLOSED_SET_SOURCE_VERIFIED" if known.any() else "UNAVAILABLE",
            "macro_f1": float(f1_score(typology_labels[known], predictions[known], average="macro"))
            if known.any()
            else None,
            "support": {
                str(index): int((typology_labels[known] == index).sum()) for index in (0, 1)
            },
            "unsupported_examples_excluded": int((~known).sum()),
            "predictions": predictions.tolist(),
        }
    return scores, labels, typology


def _score_distribution(labels: npt.NDArray[np.int64], scores: FloatArray) -> dict[str, Any]:
    def describe(values: FloatArray) -> dict[str, float]:
        return {
            "count": float(len(values)),
            "mean": float(values.mean()),
            "sd": float(values.std()),
            "p05": float(np.quantile(values, 0.05)),
            "median": float(np.median(values)),
            "p95": float(np.quantile(values, 0.95)),
        }

    return {"positive": describe(scores[labels == 1]), "negative": describe(scores[labels == 0])}


def _artifact_entry(path: Path, root: Path) -> dict[str, str]:
    return {"path": path.relative_to(root).as_posix(), "sha256": sha256_file(path)}


def run_native_experiment(request: NativeRunRequest, root: Path | None = None) -> dict[str, Any]:
    """Train one corrected native model and preserve validation-only evidence."""
    base = root or project_root()
    config = load_native_config(request.config_path)
    if request.variant not in MOTIF_VARIANTS or request.loss not in LOSS_ARMS:
        raise ValueError("unsupported native Phase 25C request")
    if request.comparison == "rare_benchmark" and request.variant != "full":
        raise ValueError("RARE benchmark must hold the full native backbone fixed")
    resolved = copy.deepcopy(config)
    resolved.update(
        {
            "seed": request.seed,
            "variant": request.variant,
            "loss": request.loss,
            "comparison": request.comparison,
        }
    )
    fingerprint = stable_sha256(resolved)
    started_at = datetime.now(tz=UTC)
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    experiment_id = (
        f"phase25c-amlsim-{request.comparison}-{request.variant}-{request.loss}-"
        f"s{request.seed}-{fingerprint[:10]}-{stamp}"
    )
    artifact_root = base / "artifacts/phase25c" / experiment_id
    registry_path = base / "evaluation_registry/phase25c/runs" / f"{experiment_id}.json"
    artifact_root.mkdir(parents=True, exist_ok=False)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    monitor = NvidiaSmiMonitor(
        float(cast(Mapping[str, Any], config["monitoring"])["nvidia_smi_interval_seconds"])
    )
    try:
        execution = cast(Mapping[str, Any], config["execution"])
        with gpu_queue(base, bool(execution["single_gpu_queue"])):
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
            device = torch.device("cuda:0")
            _seed(request.seed)
            data = prepare_development_data(config, base)
            node_features = data.node_features.to(device)
            train = _move_partition(data.train, device)
            validation = _move_partition(data.validation, device)
            subgraph_nodes = data.subgraph_node_features.to(device)
            subgraph_train = _move_subgraphs(data.subgraph_train, device)
            subgraph_validation = _move_subgraphs(data.subgraph_validation, device)
            model_config = _resolved_model_config(config, request.variant)
            model = build_cetra_motif_model("cetra_motif", model_config).to(device)
            initial_fingerprint = _state_fingerprint(model)
            optimizer = torch.optim.AdamW(
                model.parameters(),
                lr=float(model_config["learning_rate"]),
                weight_decay=float(model_config["weight_decay"]),
            )
            weights = _class_weights(train.temporal.labels, request.loss, config)
            training = cast(Mapping[str, Any], config["training"])
            maximum_epochs = int(training["maximum_epochs"])
            minimum_epochs = int(training["minimum_diagnostic_epochs"])
            patience = int(training["early_stopping_patience"])
            batch_size = int(training["event_batch_size"])
            validation_batch_size = int(training["validation_batch_size"])
            use_amp = bool(training["amp"])
            scaler = cast(Any, torch.amp).GradScaler("cuda", enabled=use_amp)
            best_ap = -math.inf
            best_epoch = 0
            best_state: dict[str, torch.Tensor] | None = None
            best_scores = np.empty(0, dtype=np.float64)
            stale = 0
            history: list[dict[str, Any]] = []
            monitor.start()
            reset_memory_telemetry(device)
            training_started = time.perf_counter()
            for epoch in range(1, maximum_epochs + 1):
                epoch_started = time.perf_counter()
                model.train()
                batch_losses: list[float] = []
                gradient_norms: list[float] = []
                rare_audits: list[dict[str, Any]] = []
                for start in range(0, len(train.temporal.labels), batch_size):
                    stop = min(start + batch_size, len(train.temporal.labels))
                    batch = _slice_partition(train, start, stop)
                    optimizer.zero_grad(set_to_none=True)
                    with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=use_amp):
                        clean = _forward_native(model, node_features, batch)
                        camouflage = None
                        if float(model_config.get("lambda_camouflage", 0.0)) > 0.0:
                            camouflaged = _camouflage_on_device(
                                batch,
                                probability=float(model_config["camouflage_probability"]),
                                seed=request.seed + epoch * 1_000_003 + start,
                            )
                            camouflage = _forward_native(model, node_features, camouflaged)
                        objective, _, rare_audit = _native_objective(
                            clean,
                            batch.temporal.labels,
                            batch.subgraph_features,
                            loss=request.loss,
                            weights=weights,
                            config=config,
                            model_config=model_config,
                            seed=request.seed + epoch * 1_000_003 + start,
                            camouflage=camouflage,
                        )
                    if not torch.isfinite(objective):
                        raise FloatingPointError("non-finite native transaction objective")
                    scaler.scale(objective).backward()
                    scaler.unscale_(optimizer)
                    gradient_norm = float(
                        nn.utils.clip_grad_norm_(
                            model.parameters(), float(training["gradient_clip"])
                        ).detach()
                    )
                    if not math.isfinite(gradient_norm):
                        raise FloatingPointError("non-finite native gradient norm")
                    scaler.step(optimizer)
                    scaler.update()
                    batch_losses.append(float(objective.detach().cpu()))
                    gradient_norms.append(gradient_norm)
                    if rare_audit is not None:
                        rare_audits.append(rare_audit)
                optimizer.zero_grad(set_to_none=True)
                auxiliary = _forward_native(
                    model,
                    subgraph_nodes,
                    subgraph_train.events,
                    group_index=subgraph_train.group_index,
                    group_count=len(subgraph_train.labels),
                )
                auxiliary_objective, auxiliary_components, auxiliary_rare = _native_objective(
                    auxiliary,
                    subgraph_train.events.temporal.labels,
                    subgraph_train.events.subgraph_features,
                    loss=request.loss,
                    weights=weights,
                    config=config,
                    model_config=model_config,
                    seed=request.seed + epoch * 9_999_991,
                    subgraph_labels=subgraph_train.labels,
                    typology_labels=(
                        subgraph_train.typology_labels if model.typology_enabled else None
                    ),
                    group_index=subgraph_train.group_index,
                )
                auxiliary_objective.backward()  # type: ignore[no-untyped-call]
                auxiliary_gradient_norm = float(
                    nn.utils.clip_grad_norm_(
                        model.parameters(), float(training["gradient_clip"])
                    ).detach()
                )
                optimizer.step()
                gradient_norms.append(auxiliary_gradient_norm)
                if auxiliary_rare is not None:
                    rare_audits.append(auxiliary_rare)
                model.eval()
                with torch.no_grad():
                    validation_scores = _partition_scores(
                        model,
                        node_features,
                        validation,
                        batch_size=validation_batch_size,
                    )
                    subgraph_scores, subgraph_labels, typology = _subgraph_scores(
                        model, subgraph_nodes, subgraph_validation
                    )
                validation_labels = validation.temporal.labels.cpu().numpy().astype(np.int64)
                validation_ap = float(average_precision_score(validation_labels, validation_scores))
                validation_roc = float(roc_auc_score(validation_labels, validation_scores))
                subgraph_ap = float(average_precision_score(subgraph_labels, subgraph_scores))
                improved = validation_ap > best_ap + 1e-12
                if improved:
                    best_ap = validation_ap
                    best_epoch = epoch
                    best_scores = validation_scores.copy()
                    best_state = {
                        name: value.detach().cpu().clone()
                        for name, value in model.state_dict().items()
                    }
                    stale = 0
                else:
                    stale += 1
                history.append(
                    {
                        "epoch": epoch,
                        "training_objective_mean": float(np.mean(batch_losses)),
                        "auxiliary_objective": float(auxiliary_objective.detach().cpu()),
                        "auxiliary_components": auxiliary_components,
                        "validation_average_precision": validation_ap,
                        "validation_roc_auc": validation_roc,
                        "validation_subgraph_average_precision": subgraph_ap,
                        "validation_typology_macro_f1": typology["macro_f1"],
                        "gradient_norm_mean_before_clip": float(np.mean(gradient_norms)),
                        "gradient_norm_maximum_before_clip": float(np.max(gradient_norms)),
                        "rare_audit": rare_audits[-1] if rare_audits else None,
                        "seconds": time.perf_counter() - epoch_started,
                        "improved": improved,
                    }
                )
                if epoch >= minimum_epochs and stale >= patience:
                    break
            training_seconds = time.perf_counter() - training_started
            monitor.stop()
            if best_state is None:
                raise RuntimeError("native Phase 25C produced no checkpoint")
            model.load_state_dict(best_state)
            checkpoint_path = artifact_root / "best_checkpoint.pt"
            torch.save(
                {
                    "state_dict": best_state,
                    "model_name": "cetra_motif",
                    "model_configuration": model_config,
                    "configuration_fingerprint": fingerprint,
                    "initialization_fingerprint": initial_fingerprint,
                    "seed": request.seed,
                    "best_epoch": best_epoch,
                    "best_validation_average_precision": best_ap,
                    "test_partition_accessed": False,
                },
                checkpoint_path,
            )
            restored = build_cetra_motif_model("cetra_motif", model_config).to(device)
            checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
            restored.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["state_dict"]))
            restored.eval()
            with torch.no_grad():
                restored_scores = _partition_scores(
                    restored,
                    node_features,
                    validation,
                    batch_size=validation_batch_size,
                )
                restored_subgraph_scores, restored_subgraph_labels, typology = _subgraph_scores(
                    restored, subgraph_nodes, subgraph_validation
                )
            restore_delta = float(np.max(np.abs(restored_scores - best_scores)))
            if restore_delta > 1e-6:
                raise RuntimeError("native checkpoint restore parity failed")
            validation_labels = validation.temporal.labels.cpu().numpy().astype(np.int64)
            monitoring = cast(Mapping[str, Any], config["monitoring"])
            selected = select_validation_threshold(validation_labels, restored_scores)
            transaction_metrics = validation_metrics(
                validation_labels,
                restored_scores,
                threshold=float(selected["threshold"]),
                bins=int(monitoring["calibration_bins"]),
                budgets=[int(value) for value in cast(Sequence[Any], monitoring["alert_budgets"])],
            )
            subgraph_selected = select_validation_threshold(
                restored_subgraph_labels, restored_subgraph_scores
            )
            subgraph_metrics = validation_metrics(
                restored_subgraph_labels,
                restored_subgraph_scores,
                threshold=float(subgraph_selected["threshold"]),
                bins=min(10, len(restored_subgraph_labels)),
                budgets=[min(value, len(restored_subgraph_labels)) for value in (25, 100, 500)],
            )
            predictions_path = artifact_root / "validation_predictions.npz"
            np.savez_compressed(
                predictions_path,
                transaction_id=validation.temporal.identifiers.cpu().numpy(),
                label=validation_labels.astype(np.int8),
                probability=restored_scores,
            )
            subgraph_predictions_path = artifact_root / "validation_subgraph_predictions.npz"
            np.savez_compressed(
                subgraph_predictions_path,
                subgraph_id=np.asarray(subgraph_validation.group_ids),
                label=restored_subgraph_labels.astype(np.int8),
                probability=restored_subgraph_scores,
                typology_label=subgraph_validation.typology_labels.cpu().numpy(),
                typology_prediction=np.asarray(typology.get("predictions", []), dtype=np.int64),
            )
            history_path = artifact_root / "learning_curve.json"
            _write_json(history_path, history)
            gpu_samples_path = artifact_root / "gpu_samples.json"
            _write_json(gpu_samples_path, [asdict(sample) for sample in monitor.samples])
            memory = memory_telemetry(device)
            ended_at = datetime.now(tz=UTC)
            record: dict[str, Any] = {
                "schema_version": "1.0.0",
                "phase": "PHASE_25C",
                "experiment_kind": "native_motif",
                "experiment_id": experiment_id,
                "status": "SUCCEEDED",
                "configuration_fingerprint": fingerprint,
                "git_revision": _git_revision(base),
                "dataset": dict(data.metadata),
                "split": {
                    "split_id": config["split_id"],
                    "split_fingerprint": data.metadata["split_fingerprint"],
                    "split_checksum": data.metadata["split_artifact_checksum"],
                    "train_count": len(train.temporal.labels),
                    "validation_count": len(validation.temporal.labels),
                    "test_partition_loaded": False,
                    "test_labels_used": False,
                },
                "model": {
                    "name": "cetra_motif",
                    "variant": request.variant,
                    "configuration": model_config,
                    "metadata": phase7_metadata_dict(model, model_config),
                    "initialization_fingerprint": initial_fingerprint,
                    "temporal_encoder_semantics": "causal_gru_history_encoder_not_temporal_graph_message_passing",
                },
                "training": {
                    "seed": request.seed,
                    "loss": request.loss,
                    "comparison": request.comparison,
                    "class_weights": asdict(weights) if weights is not None else None,
                    "maximum_epochs": maximum_epochs,
                    "minimum_diagnostic_epochs": minimum_epochs,
                    "early_stopping_patience": patience,
                    "stopped_epoch": len(history),
                    "best_epoch": best_epoch,
                    "selection_metric": "validation_average_precision",
                    "training_seconds": training_seconds,
                    "first_epoch_seconds": history[0]["seconds"],
                    "event_batch_size": batch_size,
                    "optimizer": "AdamW",
                    "gradient_clipping": True,
                    "amp": use_amp,
                },
                "selection": {
                    "best_validation_average_precision": best_ap,
                    "threshold": selected,
                    "checkpoint_restore_maximum_score_delta": restore_delta,
                    "test_labels_used": False,
                },
                "metrics": {
                    "validation_transaction": transaction_metrics,
                    "validation_subgraph": subgraph_metrics,
                    "validation_typology": {
                        key: value for key, value in typology.items() if key != "predictions"
                    },
                    "score_distribution": _score_distribution(validation_labels, restored_scores),
                },
                "gpu": {
                    "requested": "cuda",
                    "resolved": str(device),
                    "name": torch.cuda.get_device_name(device),
                    "torch_version": torch.__version__,
                    "torch_cuda_runtime": torch.version.cuda,
                    "peak_allocated_mib": memory.peak_allocated_mib,
                    "peak_reserved_mib": memory.peak_reserved_mib,
                    "monitor": monitor.summary(),
                },
                "artifacts": {
                    "checkpoint": _artifact_entry(checkpoint_path, base),
                    "validation_predictions": _artifact_entry(predictions_path, base),
                    "validation_subgraph_predictions": _artifact_entry(
                        subgraph_predictions_path, base
                    ),
                    "learning_curve": _artifact_entry(history_path, base),
                    "gpu_samples": _artifact_entry(gpu_samples_path, base),
                },
                "provenance": {
                    "configuration": resolved,
                    "start_time": started_at.isoformat(),
                    "end_time": ended_at.isoformat(),
                    "elapsed_seconds": (ended_at - started_at).total_seconds(),
                    "python": platform.python_version(),
                    "platform": platform.platform(),
                    "numpy": np.__version__,
                    "source_checksums": {
                        "phase25c_trainer": sha256_file(Path(__file__)),
                        "cetra_motif": sha256_file(base / "src/cetra_aml/models/cetra_motif.py"),
                        "rare_event_loss": sha256_file(base / "src/cetra_aml/losses/rare_event.py"),
                    },
                },
                "test_partition_accessed": False,
            }
            validate_record(record, "phase25c_experiment")
            _write_json(registry_path, record)
            return record
    except BaseException as exc:
        monitor.stop()
        failure = {
            "schema_version": "1.0.0",
            "phase": "PHASE_25C",
            "experiment_id": experiment_id,
            "status": "FAILED",
            "configuration_fingerprint": fingerprint,
            "configuration": resolved,
            "failure": {"type": type(exc).__name__, "message": str(exc)},
            "recorded_at": datetime.now(tz=UTC).isoformat(),
            "test_partition_accessed": False,
        }
        _write_json(registry_path.with_name(f"{experiment_id}.failure.json"), failure)
        raise


def _graph_forward(
    model: nn.Module,
    architecture: GraphArchitecture,
    native: torch.Tensor,
    edge_index: torch.Tensor,
) -> torch.Tensor:
    if architecture == "feature_mlp":
        return cast(torch.Tensor, model(native)).squeeze(1)
    return cast(torch.Tensor, model(native, edge_index))


def run_graph_control(request: GraphControlRequest, root: Path | None = None) -> dict[str, Any]:
    """Run one matched feature MLP or explicit-root GraphSAGE control."""
    base = root or project_root()
    config = load_graph_config(request.config_path)
    if request.architecture == "feature_mlp" and request.topology != "none":
        raise ValueError("feature MLP has no topology")
    if request.architecture == "graphsage" and request.topology not in {"real", "no_edge"}:
        raise ValueError("GraphSAGE control requires real or literal no-edge topology")
    resolved = copy.deepcopy(config)
    resolved.update(
        {"seed": request.seed, "architecture": request.architecture, "topology": request.topology}
    )
    fingerprint = stable_sha256(resolved)
    started_at = datetime.now(tz=UTC)
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    experiment_id = (
        f"phase25c-elliptic-{request.architecture}-{request.topology}-weighted_bce-"
        f"s{request.seed}-{fingerprint[:10]}-{stamp}"
    )
    artifact_root = base / "artifacts/phase25c" / experiment_id
    registry_path = base / "evaluation_registry/phase25c/runs" / f"{experiment_id}.json"
    artifact_root.mkdir(parents=True, exist_ok=False)
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    monitoring = cast(Mapping[str, Any], config["monitoring"])
    monitor = NvidiaSmiMonitor(float(monitoring["nvidia_smi_interval_seconds"]))
    try:
        with gpu_queue(
            base, bool(cast(Mapping[str, Any], config["execution"])["single_gpu_queue"])
        ):
            if not torch.cuda.is_available():
                raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
            device = torch.device("cuda:0")
            _seed(request.seed)
            data = mda_b.load_transaction_data("elliptic", base)
            train_indices = mda_b.load_partition_indices(
                "elliptic", "elliptic_temporal_v1", "train", root=base
            )
            validation_indices = mda_b.load_partition_indices(
                "elliptic", "elliptic_temporal_v1", "validation", root=base
            )
            if np.any(~np.isin(data.labels[train_indices], [0, 1])) or np.any(
                ~np.isin(data.labels[validation_indices], [0, 1])
            ):
                raise ValueError("unknown labels entered graph-control supervision")
            inputs, preprocessing = mda_b.prepare_inputs(
                data, train_indices, "elliptic_temporal_v1"
            )
            real_edges = inputs.edge_index.numpy().astype(np.int64, copy=True)
            if request.topology == "none":
                controlled_edges = np.empty((2, 0), dtype=np.int64)
                topology_record: dict[str, Any] = {
                    "variant": "none",
                    "literal_no_inter_node_edges": True,
                    "model_uses_topology": False,
                    "real_edge_count": int(real_edges.shape[1]),
                    "controlled_edge_count": 0,
                }
            else:
                controlled_edges = topology_edges(
                    real_edges,
                    cast(Any, request.topology),
                    seed=request.seed,
                    node_time=data.time_step,
                )
                topology_record = topology_audit(
                    real_edges,
                    controlled_edges,
                    cast(Any, request.topology),
                    node_time=data.time_step,
                )
            native = inputs.native.to(device)
            edge_index = torch.from_numpy(controlled_edges).long().to(device)
            train_rows = torch.from_numpy(train_indices).to(device)
            validation_rows = torch.from_numpy(validation_indices).to(device)
            development_targets = torch.zeros(len(data.labels), dtype=torch.float32, device=device)
            development_targets[train_rows] = torch.from_numpy(
                data.labels[train_indices].astype(np.float32)
            ).to(device)
            development_targets[validation_rows] = torch.from_numpy(
                data.labels[validation_indices].astype(np.float32)
            ).to(device)
            controls = cast(Mapping[str, Any], config["controls"])
            model_config = cast(Mapping[str, Any], controls[request.architecture])
            if request.architecture == "feature_mlp":
                model: nn.Module = FeedForwardMLP(
                    int(native.shape[1]),
                    [int(value) for value in cast(Sequence[Any], model_config["hidden_dims"])],
                    dropout=float(model_config["dropout"]),
                    normalization="layer_norm",
                ).to(device)
            else:
                temporary_config = {
                    "models": {
                        "graphsage": {
                            "hidden_dim": int(model_config["hidden_dim"]),
                            "layers": int(model_config["layers"]),
                            "dropout": float(model_config["dropout"]),
                        }
                    }
                }
                control_inputs = copy.copy(inputs)
                control_inputs.native = native
                control_inputs.edge_index = edge_index
                model = mda_b._build_torch_model("graphsage", temporary_config, control_inputs).to(
                    device
                )
            initialization_fingerprint = _state_fingerprint(model)
            training = cast(Mapping[str, Any], config["training"])
            optimizer = torch.optim.AdamW(
                model.parameters(),
                lr=float(training["learning_rate"]),
                weight_decay=float(training["weight_decay"]),
            )
            train_labels = development_targets[train_rows]
            positives = int(train_labels.sum().item())
            negatives = len(train_labels) - positives
            positive_weight = negatives / positives
            loss_function = nn.BCEWithLogitsLoss(
                pos_weight=torch.tensor([positive_weight], device=device)
            )
            maximum_epochs = int(training["maximum_epochs"])
            minimum_epochs = int(training["minimum_diagnostic_epochs"])
            patience = int(training["early_stopping_patience"])
            best_ap = -math.inf
            best_epoch = 0
            best_state: dict[str, torch.Tensor] | None = None
            best_scores = np.empty(0, dtype=np.float64)
            stale = 0
            history: list[dict[str, Any]] = []
            monitor.start()
            reset_memory_telemetry(device)
            training_started = time.perf_counter()
            validation_labels = data.labels[validation_indices].astype(np.int64)
            for epoch in range(1, maximum_epochs + 1):
                epoch_started = time.perf_counter()
                model.train()
                optimizer.zero_grad(set_to_none=True)
                logits = _graph_forward(model, request.architecture, native, edge_index)
                loss = loss_function(logits[train_rows], train_labels)
                if not torch.isfinite(loss):
                    raise FloatingPointError("non-finite graph-control loss")
                loss.backward()
                gradient_norm = float(
                    nn.utils.clip_grad_norm_(
                        model.parameters(), float(training["gradient_clip"])
                    ).detach()
                )
                if not math.isfinite(gradient_norm):
                    raise FloatingPointError("non-finite graph-control gradient norm")
                optimizer.step()
                model.eval()
                with torch.no_grad():
                    validation_logits = _graph_forward(
                        model, request.architecture, native, edge_index
                    )
                    validation_loss = loss_function(
                        validation_logits[validation_rows], development_targets[validation_rows]
                    )
                    scores = (
                        torch.sigmoid(validation_logits[validation_rows])
                        .float()
                        .cpu()
                        .numpy()
                        .astype(np.float64)
                    )
                ap = float(average_precision_score(validation_labels, scores))
                roc = float(roc_auc_score(validation_labels, scores))
                improved = ap > best_ap + 1e-12
                if improved:
                    best_ap = ap
                    best_epoch = epoch
                    best_scores = scores.copy()
                    best_state = {
                        name: value.detach().cpu().clone()
                        for name, value in model.state_dict().items()
                    }
                    stale = 0
                else:
                    stale += 1
                history.append(
                    {
                        "epoch": epoch,
                        "training_loss": float(loss.detach().cpu()),
                        "validation_loss": float(validation_loss.detach().cpu()),
                        "validation_average_precision": ap,
                        "validation_roc_auc": roc,
                        "gradient_norm_before_clip": gradient_norm,
                        "seconds": time.perf_counter() - epoch_started,
                        "improved": improved,
                    }
                )
                if epoch >= minimum_epochs and stale >= patience:
                    break
            training_seconds = time.perf_counter() - training_started
            monitor.stop()
            if best_state is None:
                raise RuntimeError("graph control produced no checkpoint")
            model.load_state_dict(best_state)
            checkpoint_path = artifact_root / "best_checkpoint.pt"
            torch.save(
                {
                    "state_dict": best_state,
                    "architecture": request.architecture,
                    "topology": request.topology,
                    "model_configuration": dict(model_config),
                    "configuration_fingerprint": fingerprint,
                    "initialization_fingerprint": initialization_fingerprint,
                    "seed": request.seed,
                    "best_epoch": best_epoch,
                    "best_validation_average_precision": best_ap,
                    "test_partition_accessed": False,
                },
                checkpoint_path,
            )
            model.eval()
            with torch.no_grad():
                restored_scores = (
                    torch.sigmoid(
                        _graph_forward(model, request.architecture, native, edge_index)[
                            validation_rows
                        ]
                    )
                    .float()
                    .cpu()
                    .numpy()
                    .astype(np.float64)
                )
            restore_delta = float(np.max(np.abs(restored_scores - best_scores)))
            if restore_delta > 1e-6:
                raise RuntimeError("graph-control checkpoint parity failed")
            threshold = select_validation_threshold(validation_labels, restored_scores)
            metrics = validation_metrics(
                validation_labels,
                restored_scores,
                threshold=float(threshold["threshold"]),
                bins=int(monitoring["calibration_bins"]),
                budgets=[int(value) for value in cast(Sequence[Any], monitoring["alert_budgets"])],
            )
            predictions_path = artifact_root / "validation_predictions.npz"
            np.savez_compressed(
                predictions_path,
                transaction_id=data.transaction_ids[validation_indices],
                label=validation_labels.astype(np.int8),
                probability=restored_scores,
            )
            history_path = artifact_root / "learning_curve.json"
            _write_json(history_path, history)
            gpu_samples_path = artifact_root / "gpu_samples.json"
            _write_json(gpu_samples_path, [asdict(sample) for sample in monitor.samples])
            memory = memory_telemetry(device)
            split_manifest = json.loads(
                (base / "data_registry/split_indices/elliptic/elliptic_temporal_v1.json").read_text(
                    encoding="utf-8"
                )
            )
            ended_at = datetime.now(tz=UTC)
            record = {
                "schema_version": "1.0.0",
                "phase": "PHASE_25C",
                "experiment_kind": "elliptic_graph_control",
                "experiment_id": experiment_id,
                "status": "SUCCEEDED",
                "configuration_fingerprint": fingerprint,
                "git_revision": _git_revision(base),
                "dataset": {
                    "dataset_id": "elliptic",
                    "prepared_checksum": data.prepared_checksum,
                    "feature_fingerprint": inputs.feature_fingerprint,
                    "feature_view": inputs.feature_policy,
                    "source_local_feature_count": int(inputs.native.shape[1]),
                    "source_aggregate_features_used": False,
                    "transaction_identifier_used_as_feature": False,
                    "native_time_step_used_as_feature": False,
                },
                "split": {
                    "split_id": "elliptic_temporal_v1",
                    "split_fingerprint": split_manifest["fingerprint"],
                    "split_checksum": split_manifest["indices_sha256"],
                    "train_count": len(train_indices),
                    "validation_count": len(validation_indices),
                    "test_partition_loaded": False,
                },
                "model": {
                    "name": request.architecture,
                    "topology": request.topology,
                    "topology_audit": topology_record,
                    "configuration": dict(model_config),
                    "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
                    "initialization_fingerprint": initialization_fingerprint,
                    "explicit_root_transform": request.architecture == "graphsage",
                },
                "training": {
                    "seed": request.seed,
                    "loss": "weighted_bce",
                    "positive_weight": positive_weight,
                    "maximum_epochs": maximum_epochs,
                    "minimum_diagnostic_epochs": minimum_epochs,
                    "early_stopping_patience": patience,
                    "stopped_epoch": len(history),
                    "best_epoch": best_epoch,
                    "selection_metric": "validation_average_precision",
                    "training_seconds": training_seconds,
                },
                "selection": {
                    "best_validation_average_precision": best_ap,
                    "threshold": threshold,
                    "checkpoint_restore_maximum_score_delta": restore_delta,
                    "test_labels_used": False,
                },
                "metrics": {
                    "validation": metrics,
                    "score_distribution": _score_distribution(validation_labels, restored_scores),
                },
                "gpu": {
                    "requested": "cuda",
                    "resolved": str(device),
                    "name": torch.cuda.get_device_name(device),
                    "torch_version": torch.__version__,
                    "torch_cuda_runtime": torch.version.cuda,
                    "peak_allocated_mib": memory.peak_allocated_mib,
                    "peak_reserved_mib": memory.peak_reserved_mib,
                    "monitor": monitor.summary(),
                },
                "artifacts": {
                    "checkpoint": _artifact_entry(checkpoint_path, base),
                    "validation_predictions": _artifact_entry(predictions_path, base),
                    "learning_curve": _artifact_entry(history_path, base),
                    "gpu_samples": _artifact_entry(gpu_samples_path, base),
                },
                "provenance": {
                    "configuration": resolved,
                    "preprocessing": preprocessing,
                    "start_time": started_at.isoformat(),
                    "end_time": ended_at.isoformat(),
                    "elapsed_seconds": (ended_at - started_at).total_seconds(),
                    "python": platform.python_version(),
                    "platform": platform.platform(),
                    "numpy": np.__version__,
                    "source_checksums": {
                        "phase25c_trainer": sha256_file(Path(__file__)),
                        "mda_b": sha256_file(base / "src/cetra_aml/evaluation/mda_b.py"),
                        "portable_models": sha256_file(
                            base / "src/cetra_aml/models/portability.py"
                        ),
                    },
                },
                "test_partition_accessed": False,
            }
            validate_record(record, "phase25c_experiment")
            _write_json(registry_path, record)
            return record
    except BaseException as exc:
        monitor.stop()
        failure = {
            "schema_version": "1.0.0",
            "phase": "PHASE_25C",
            "experiment_id": experiment_id,
            "status": "FAILED",
            "configuration_fingerprint": fingerprint,
            "configuration": resolved,
            "failure": {"type": type(exc).__name__, "message": str(exc)},
            "recorded_at": datetime.now(tz=UTC).isoformat(),
            "test_partition_accessed": False,
        }
        _write_json(registry_path.with_name(f"{experiment_id}.failure.json"), failure)
        raise


def probability_calibration_summary(
    labels: npt.NDArray[np.int64], scores: FloatArray
) -> dict[str, Any]:
    """Public compact calibration helper used by independent validators."""
    return calibration_metrics(labels, scores, bins=10)
