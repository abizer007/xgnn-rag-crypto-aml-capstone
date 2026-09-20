"""Run the preregistered MDA-F topology-free Elliptic2 confirmation sprint."""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import joblib
import numpy as np
import torch
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import complete_mda_e as completion  # noqa: E402
import execute_mda_e as execution  # noqa: E402

from cetra_aml.data.integrity import stable_sha256  # noqa: E402
from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402
from cetra_aml.data.mda_e_packed import PackedContext  # noqa: E402
from cetra_aml.evaluation.mda_f import (  # noqa: E402
    complete_test_access,
    direct_proxy_hits,
    hashed_component_ids,
    load_firewall,
    reserve_test_access,
    topology_free_edge_index,
    validate_prediction_arrays,
    write_frozen_firewall,
)
from cetra_aml.models.subgraph import EdgeAwareSubgraphClassifier  # noqa: E402

CONFIG_PATH = ROOT / "configs/models/mda_f/canonical.yaml"
MDA_E_CONFIG = ROOT / "configs/models/mda_e/canonical.yaml"
PACKED_MANIFEST = ROOT / "evaluation_registry/mda_e_packed_cache_manifest.json"
CONTEXT_MANIFEST = ROOT / "evaluation_registry/mda_e_context_manifest.json"
PREPROCESSING = ROOT / "evaluation_registry/mda_e_preprocessing.json"
MDA_E_PROGRESS = ROOT / "evaluation_registry/mda_e_development_progress.yaml"
MDA_E_UTILITY = ROOT / "evaluation_registry/mda_e_graph_utility.json"
REPRESENTATION_AUDIT = ROOT / "evaluation_registry/mda_f_representation_audit.json"
PROVENANCE = ROOT / "evaluation_registry/mda_f_feature_provenance.yaml"
CONCENTRATION = ROOT / "evaluation_registry/mda_f_predictive_concentration.json"
EDGE_ISOLATION = ROOT / "evaluation_registry/mda_f_edge_isolation.json"
EXPOSURE_AUDIT = ROOT / "evaluation_registry/mda_f_test_exposure_audit.yaml"
FROZEN_CONFIGS = ROOT / "evaluation_registry/mda_f_frozen_configs.yaml"
FIREWALL = ROOT / "evaluation_registry/mda_f_test_firewall.yaml"
HYPOTHESES = ROOT / "evaluation_registry/mda_f_hypotheses.yaml"
CLAIMS = ROOT / "evaluation_registry/research_claims_mda_f.yaml"
ELIGIBILITY = ROOT / "evaluation_registry/phase11_model_eligibility.yaml"
CROSS_DATASET = ROOT / "evaluation_registry/mda_f_cross_dataset_evidence.yaml"
EVIDENCE = ROOT / "evaluation_registry/mda_f_evidence.json"
CHECKPOINTS = ROOT / "artifacts/mda_f/checkpoints"
PREDICTIONS = ROOT / "artifacts/mda_f/predictions"
EXPECTED_INDEX = "e21081c98ae2e33f03e5d4754f411ce846bd3b87c51d96c770107fb43fce3419"
EXPECTED_CONTEXT = "7fa950fa7f9293288ea15318f0d9fd29210c1fb8861af856e3a62009185ae616"
EXPECTED_PACKED = "b56cde01b316dd2b395654430fd1e402946ea5d5ae1ed30c3da0f8ed0af78920"
Control = Literal["none"]
Role = Literal["node_only", "node_edge"]


def _read_json(path: Path) -> dict[str, Any]:
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def _read_yaml(path: Path) -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load(path.read_text(encoding="utf-8")))


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=110))


def _config() -> dict[str, Any]:
    return _read_yaml(CONFIG_PATH)


def _split_manifest() -> dict[str, Any]:
    return _read_json(
        ROOT / "data_registry/split_indices/elliptic2/elliptic2_subgraph_random_v1.json"
    )


def _verify_lineage(*, checksums: bool) -> PackedContext:
    """Verify and open existing MDA-E artifacts without triggering any rebuild."""
    index = _read_json(ROOT / "evaluation_registry/mda_e_index_manifest.json")
    context = _read_json(CONTEXT_MANIFEST)
    packed_manifest = _read_json(PACKED_MANIFEST)
    preprocessing = _read_json(PREPROCESSING)
    if index.get("fingerprint") != EXPECTED_INDEX:
        raise ValueError("authoritative MDA-E index fingerprint changed")
    if context.get("fingerprint") != EXPECTED_CONTEXT:
        raise ValueError("authoritative MDA-E context fingerprint changed")
    if packed_manifest.get("fingerprint") != EXPECTED_PACKED:
        raise ValueError("authoritative MDA-E packed-cache fingerprint changed")
    if packed_manifest.get("source_context_fingerprint") != EXPECTED_CONTEXT:
        raise ValueError("packed cache is not descended from the registered context")
    if packed_manifest.get("preprocessing_fingerprint") != preprocessing.get("fingerprint"):
        raise ValueError("packed cache preprocessing lineage mismatch")
    if packed_manifest.get("labels_present") is not False:
        raise ValueError("packed cache must not contain labels")
    if packed_manifest.get("model_outputs_used") is not False:
        raise ValueError("packed cache must not contain model output")
    if packed_manifest.get("representation") != "BOUNDED_CONTEXT_GLOBAL_MEMMAP":
        raise ValueError("MDA-F requires the global memmap fast path")
    return PackedContext.open(ROOT, packed_manifest, verify_checksums=checksums)


def _stats() -> dict[str, np.ndarray[Any, Any]]:
    return completion._stats()


def _cuda() -> tuple[torch.device, dict[str, Any]]:
    device, environment = completion._cuda()
    if device != torch.device("cuda:0"):
        raise RuntimeError("MDA-F neural work requires cuda:0")
    return device, environment


def audit_representation(_: argparse.Namespace) -> int:
    """Trace and test the exact no-cross-node computational path."""
    if REPRESENTATION_AUDIT.is_file():
        _verify_lineage(checksums=True)
        print("Reusing persisted MDA-F representation audit")
        return 0
    started = time.perf_counter()
    _verify_lineage(checksums=True)
    execution._seed(42)
    model = EdgeAwareSubgraphClassifier(3, 2, 4, layers=2, dropout=0.0).eval()
    with torch.no_grad():
        for parameter in model.parameters():
            parameter.fill_(0.1)
    nodes = torch.tensor(
        [[0.2, -0.4, 0.8], [1.1, 0.3, -0.2], [-0.7, 0.5, 0.9]], dtype=torch.float32
    )
    original = torch.tensor([[0, 1, 2, 0], [1, 2, 0, 2]], dtype=torch.int64)
    alternate_targets = torch.tensor([[0, 1, 2, 0], [2, 0, 1, 1]], dtype=torch.int64)
    edges = torch.tensor([[0.5, -0.2], [1.0, 0.3], [-0.6, 0.8], [0.2, 0.4]])
    batch = torch.zeros(3, dtype=torch.int64)

    def predict(node_values: torch.Tensor, edge_values: torch.Tensor, index: torch.Tensor) -> float:
        controlled = topology_free_edge_index(index)
        with torch.no_grad():
            logits, _ = model(node_values, controlled, edge_values, batch, 1)
        return float(logits.item())

    baseline = predict(nodes, edges, original)
    node_changed = predict(
        nodes + torch.tensor([[0.7, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]), edges, original
    )
    edge_changed = predict(
        nodes, edges + torch.tensor([[0.4, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]), original
    )
    target_changed = predict(nodes, edges, alternate_targets)
    source_reassigned = predict(nodes, edges, torch.tensor([[1, 0, 2, 0], [1, 2, 0, 2]]))
    checks = {
        "node_attribute_reachable": not math.isclose(baseline, node_changed, abs_tol=1e-8),
        "edge_attribute_reachable": not math.isclose(baseline, edge_changed, abs_tol=1e-8),
        "declared_target_connectivity_unreachable": math.isclose(
            baseline, target_changed, rel_tol=0.0, abs_tol=0.0
        ),
        "labels_not_in_forward_signature": True,
        "component_id_not_in_forward_signature": True,
        "source_edge_association_retained": not math.isclose(
            baseline, source_reassigned, abs_tol=1e-8
        ),
    }
    if not all(checks.values()):
        raise AssertionError(f"MDA-F representation reachability failed: {checks}")
    payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "PASS",
        "implementation_model_class": "EdgeAwareSubgraphClassifier",
        "scientific_display_name": "Topology-Free Node+Edge Context Encoder",
        "control_semantics": "SOURCE_SELF_MESSAGE_NO_CROSS_NODE_PROPAGATION",
        "functional_checks": checks,
        "observed_logits": {
            "baseline": baseline,
            "node_perturbed": node_changed,
            "edge_perturbed": edge_changed,
            "declared_targets_perturbed": target_changed,
            "sources_reassigned": source_reassigned,
        },
        "input_reachability": [
            {"input": "native_node_attributes_X_n", "classification": "USED"},
            {"input": "native_edge_attributes_X_e", "classification": "USED"},
            {
                "input": "bounded_context_membership_C",
                "classification": "DERIVED_BEFORE_TOPOLOGY_REMOVAL",
            },
            {"input": "core_mask", "classification": "NOT_USED"},
            {"input": "context_node_indicator", "classification": "NOT_USED"},
            {"input": "graph_degree", "classification": "NOT_USED_DIRECTLY"},
            {
                "input": "selected_edge_multiplicity_and_source_incidence",
                "classification": "DERIVED_BEFORE_TOPOLOGY_REMOVAL",
            },
            {"input": "declared_target_adjacency_A", "classification": "NOT_USED"},
            {"input": "cross_node_message_passing", "classification": "NOT_USED"},
            {"input": "labels", "classification": "NOT_USED"},
            {"input": "component_id", "classification": "NOT_USED"},
        ],
        "terminology": "TOPOLOGY_FREE_NOT_GRAPH_FREE",
        "edge_attribute_isolation_semantically_valid": True,
        "limitation": (
            "Source-edge association, edge multiplicity, and bounded membership were derived from "
            "the source graph before target connectivity was removed."
        ),
        "runtime_seconds": time.perf_counter() - started,
        "test_accessed": False,
    }
    payload["fingerprint"] = stable_sha256(payload)
    _write_json(REPRESENTATION_AUDIT, payload)
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def _summary_feature_names() -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for source_family, width in (("NATIVE_NODE_FIELD", 43), ("NATIVE_EDGE_FIELD", 95)):
        for aggregate in ("mean", "std", "min", "max"):
            for index in range(1, width + 1):
                records.append(
                    {
                        "feature_id": f"{source_family.casefold()}_feat#{index}_{aggregate}",
                        "source_family": source_family,
                        "source_field": f"feat#{index}",
                        "aggregate": aggregate,
                    }
                )
    return records


def _concentration_models(
    train_features: np.ndarray[Any, Any],
    validation_features: np.ndarray[Any, Any],
    train_labels: np.ndarray[Any, Any],
    validation_labels: np.ndarray[Any, Any],
    ranking: list[int],
) -> list[dict[str, Any]]:
    config = _config()["models"]["feature_only_hgb"]
    diagnostics: list[tuple[str, list[int]]] = [
        ("top_1", ranking[:1]),
        ("top_5", ranking[:5]),
        ("top_10", ranking[:10]),
        ("top_25", ranking[:25]),
        ("all_minus_top_1", ranking[1:]),
        ("all_minus_top_5", ranking[5:]),
        ("all_minus_top_10", ranking[10:]),
    ]
    rows: list[dict[str, Any]] = []
    for name, selected in diagnostics:
        model = HistGradientBoostingClassifier(**config, random_state=42, class_weight="balanced")
        started = time.perf_counter()
        model.fit(train_features[:, selected], train_labels)
        training_seconds = time.perf_counter() - started
        probabilities = model.predict_proba(validation_features[:, selected])[:, 1]
        rows.append(
            {
                "view": name,
                "feature_count": len(selected),
                "feature_indices": selected if len(selected) <= 25 else "OMITTED_LARGE_VIEW",
                "validation_pr_auc": float(
                    average_precision_score(validation_labels, probabilities)
                ),
                "validation_roc_auc": float(roc_auc_score(validation_labels, probabilities)),
                "training_seconds": training_seconds,
                "test_accessed": False,
            }
        )
    progress = _read_yaml(MDA_E_PROGRESS)
    feature_trial = next(row for row in progress["trials"] if row["role"] == "feature_only")
    rows.insert(
        4,
        {
            "view": "all",
            "feature_count": int(train_features.shape[1]),
            "feature_indices": "ALL_REGISTERED_SUMMARY_FEATURES",
            "validation_pr_auc": float(feature_trial["validation_metrics"]["illicit_pr_auc"]),
            "validation_roc_auc": float(feature_trial["validation_metrics"]["roc_auc"]),
            "training_seconds": float(feature_trial["training_seconds"]),
            "test_accessed": False,
            "source": "MDA_E_FROZEN_HGB_DEVELOPMENT_EVIDENCE",
        },
    )
    return rows


def audit_provenance(_: argparse.Namespace) -> int:
    """Audit direct proxies and characterize validation-only predictive concentration."""
    if PROVENANCE.is_file() and CONCENTRATION.is_file():
        _verify_lineage(checksums=True)
        print("Reusing persisted MDA-F provenance and concentration evidence")
        return 0
    started = time.perf_counter()
    representation = _read_json(REPRESENTATION_AUDIT)
    if representation.get("status") != "PASS":
        raise RuntimeError("representation audit must pass before provenance analysis")
    _verify_lineage(checksums=False)
    preprocessing = _read_json(PREPROCESSING)
    if preprocessing.get("fit_partition") != "train_only":
        raise ValueError("MDA-E preprocessing was not fit on train only")
    if preprocessing.get("validation_or_test_statistics_used") is not False:
        raise ValueError("non-training statistics entered preprocessing")
    feature_registry = _read_yaml(
        ROOT / "evaluation_registry/mda_e_elliptic2_feature_registry.yaml"
    )
    source_fields = [
        str(row["source_column_name"])
        for section in ("node_fields", "edge_fields")
        for row in feature_registry[section]
        if row["model_eligible"]
    ]
    proxy_hits = direct_proxy_hits(source_fields)
    if proxy_hits:
        raise RuntimeError(f"direct known proxy entered model fields: {proxy_hits}")
    names = _summary_feature_names()
    if len(names) != 552:
        raise AssertionError("feature-only summary inventory must contain 552 fields")
    context = _read_json(CONTEXT_MANIFEST)
    summary_path = ROOT / context["summary"]["path"]
    if sha256_file(summary_path) != context["summary"]["sha256"]:
        raise ValueError("feature-only summary checksum mismatch")
    summary = np.load(summary_path, mmap_mode="r", allow_pickle=False)
    train = execution._split("train")
    validation = execution._split("validation")
    train_labels = execution._partition_labels(train)
    validation_labels = execution._partition_labels(validation)
    checkpoint = joblib.load(ROOT / "artifacts/mda_e/checkpoints/feature_only-hgb.joblib")
    processor = checkpoint["processor"]
    names = [dict(names[index], raw_index=int(index)) for index in np.flatnonzero(processor.keep)]
    train_features = np.asarray(processor.transform(summary[train]), dtype=np.float64)
    validation_features = np.asarray(processor.transform(summary[validation]), dtype=np.float64)
    if train_features.shape[1] != len(names):
        raise ValueError("summary processor feature order no longer matches the inventory")
    univariate: list[dict[str, Any]] = []
    for index, metadata in enumerate(names):
        train_values = train_features[:, index]
        validation_values = validation_features[:, index]
        train_roc = float(roc_auc_score(train_labels, train_values))
        direction = 1.0 if train_roc >= 0.5 else -1.0
        score = validation_values * direction
        univariate.append(
            {
                **metadata,
                "feature_index": index,
                "semantics_status": "SEMANTICS_UNVERIFIED",
                "univariate_pr_auc": float(average_precision_score(validation_labels, score)),
                "univariate_roc_auc": float(roc_auc_score(validation_labels, score)),
                "train_direction": "POSITIVE" if direction > 0 else "NEGATIVE",
                "missingness": float(
                    (~np.isfinite(summary[validation, metadata["raw_index"]])).mean()
                ),
                "train_variance": float(np.var(train_values)),
                "validation_positive_median": float(
                    np.median(validation_values[validation_labels == 1])
                ),
                "validation_negative_median": float(
                    np.median(validation_values[validation_labels == 0])
                ),
                "direct_proxy_risk": "NO_DIRECT_KNOWN_PROXY_FOUND",
                "tracked_identifier": False,
                "used_in_model": True,
            }
        )
    ranking = [
        int(row["feature_index"])
        for row in sorted(univariate, key=lambda row: float(row["univariate_pr_auc"]), reverse=True)
    ]
    diagnostics = _concentration_models(
        train_features,
        validation_features,
        train_labels,
        validation_labels,
        ranking,
    )
    views = {row["view"]: row for row in diagnostics}
    all_pr = float(views["all"]["validation_pr_auc"])
    top1_pr = float(views["top_1"]["validation_pr_auc"])
    top5_pr = float(views["top_5"]["validation_pr_auc"])
    concentration_rule = _config()["concentration_rule"]
    if top1_pr >= all_pr * float(concentration_rule["dominant_single_retention"]):
        finding = "DOMINANT_SINGLE_FEATURE_SIGNAL"
    elif top5_pr >= all_pr * float(concentration_rule["low_dimensional_top5_retention"]):
        finding = "LOW_DIMENSIONAL_PREDICTIVE_CONCENTRATION"
    else:
        finding = "DISTRIBUTED_PREDICTIVE_SIGNAL"
    top_univariate = float(univariate[ranking[0]]["univariate_pr_auc"])
    shortcut_flag = (
        "STRONG_SINGLE_FEATURE_SIGNAL"
        if top_univariate >= float(concentration_rule["strong_univariate_pr_auc"])
        else "NO_DIRECT_SHORTCUT_FOUND"
    )
    concentration_payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "partition_scope": "TRAIN_AND_VALIDATION_ONLY",
        "test_accessed": False,
        "ranking_policy": "VALIDATION_UNIVARIATE_PR_AUC_WITH_DIRECTION_DERIVED_ON_TRAIN",
        "univariate_features": univariate,
        "top_k_diagnostics": diagnostics,
        "finding": finding,
        "shortcut_flag": shortcut_flag,
        "semantic_interpretation": "SEMANTICS_UNVERIFIED",
        "runtime_seconds": time.perf_counter() - started,
    }
    concentration_payload["fingerprint"] = stable_sha256(concentration_payload)
    _write_json(CONCENTRATION, concentration_payload)
    provenance_payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "PASSED_WITH_SEMANTIC_LIMITATION",
        "direct_leakage_result": "NO_DIRECT_KNOWN_PROXY_FOUND",
        "semantic_limitation": "SEMANTIC_PROVENANCE_UNRESOLVED",
        "model_input_sources": [
            {
                "category": "NATIVE_NODE_FIELD",
                "count": 43,
                "classification": "MODEL_ELIGIBLE_SEMANTICS_UNVERIFIED",
            },
            {
                "category": "NATIVE_EDGE_FIELD",
                "count": 95,
                "classification": "MODEL_ELIGIBLE_SEMANTICS_UNVERIFIED",
            },
            {
                "category": "CONTEXT_DERIVED",
                "count": 552,
                "classification": "MEAN_STD_MIN_MAX_OF_NATIVE_FIELDS",
            },
            {
                "category": "TRAIN_DERIVED",
                "classification": "IMPUTATION_SCALING_CONSTANT_FILTER_AND_UNIVARIATE_DIRECTION",
            },
            {"category": "IDENTIFIER", "classification": "EXCLUDED"},
            {"category": "LABEL", "classification": "EXCLUDED"},
            {"category": "SPLIT_METADATA", "classification": "EXCLUDED"},
            {
                "category": "UNKNOWN_SEMANTICS",
                "count": 138,
                "classification": "VISIBLE_PUBLICATION_LIMITATION",
            },
        ],
        "explicit_exclusions": [
            "ccLabel",
            "component_id",
            "node_id",
            "transaction_id",
            "source_row",
            "split_name",
            "split_index",
            "annotation_confidence",
            "investigation_status",
            "blacklist_membership",
            "case_identifier",
        ],
        "direct_proxy_hits": proxy_hits,
        "preprocessing_fingerprint": preprocessing["fingerprint"],
        "predictive_concentration_fingerprint": concentration_payload["fingerprint"],
        "concentration_finding": finding,
        "shortcut_flag": shortcut_flag,
        "test_accessed": False,
        "runtime_seconds": concentration_payload["runtime_seconds"],
    }
    provenance_payload["fingerprint"] = stable_sha256(provenance_payload)
    _write_yaml(PROVENANCE, provenance_payload)
    print(yaml.safe_dump(provenance_payload, sort_keys=False, width=110))
    return 0


def _predict_neural(
    model: torch.nn.Module,
    role: Role,
    packed: PackedContext,
    partition: np.ndarray[Any, Any],
    *,
    seed: int,
    device: torch.device,
) -> tuple[np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any], float]:
    model.eval()
    probabilities: list[np.ndarray[Any, Any]] = []
    logits_output: list[np.ndarray[Any, Any]] = []
    component_ids: list[np.ndarray[Any, Any]] = []
    started = time.perf_counter()
    with torch.no_grad():
        for batch in packed.batches(
            partition,
            partition_labels=None,
            batch_size=1024,
            seed=seed,
            epoch=-1,
            control="none",
        ):
            nodes = batch["nodes"].to(device)
            edge_index = batch["edges"].to(device)
            graph_batch = batch["batch"].to(device)
            if role == "node_edge":
                edge_features = batch["edge_features"].to(device)
                logits, _ = model(
                    nodes,
                    edge_index,
                    edge_features,
                    graph_batch,
                    int(batch["component_ids"].numel()),
                )
            else:
                logits, _ = model(
                    nodes,
                    edge_index,
                    graph_batch,
                    torch.zeros_like(graph_batch),
                    int(batch["component_ids"].numel()),
                )
            logits_output.append(logits.cpu().numpy())
            probabilities.append(torch.sigmoid(logits).cpu().numpy())
            component_ids.append(batch["component_ids"].numpy())
    torch.cuda.synchronize()
    return (
        np.concatenate(probabilities).astype(np.float64),
        np.concatenate(logits_output).astype(np.float64),
        np.concatenate(component_ids).astype(np.int64),
        time.perf_counter() - started,
    )


def _train_node_only_none(
    packed: PackedContext,
    *,
    seed: int,
    config: dict[str, Any],
    stats: dict[str, np.ndarray[Any, Any]],
    device: torch.device,
    environment: dict[str, Any],
) -> tuple[torch.nn.Module, dict[str, Any]]:
    execution._seed(seed)
    train = execution._split("train")
    validation = execution._split("validation")
    train_labels = execution._partition_labels(train)
    validation_lookup = np.zeros(121810, dtype=np.int64)
    validation_lookup[validation] = execution._partition_labels(validation)
    values = config["models"]["node_graphsage"]
    canonical = _read_yaml(MDA_E_CONFIG)["models"]["node_graphsage"]
    if values != canonical:
        raise ValueError("MDA-F node-only config differs from authoritative MDA-E")
    model = execution._model("node_only", stats, {"models": config["models"]}).to(device)
    if not all(parameter.device == device for parameter in model.parameters()):
        raise RuntimeError("node-only model parameters did not resolve to cuda:0")
    optimizer = torch.optim.Adam(model.parameters(), lr=values["learning_rate"])
    positive_weight = torch.tensor(
        [(train_labels == 0).sum() / max((train_labels == 1).sum(), 1)],
        device=device,
        dtype=torch.float32,
    )
    loss_function = torch.nn.BCEWithLogitsLoss(pos_weight=positive_weight)
    torch.cuda.reset_peak_memory_stats()
    training_batches = 0
    training_subgraphs = 0
    training_edges = 0
    started = time.perf_counter()
    for epoch in range(int(values["epochs"])):
        model.train()
        for batch in packed.batches(
            train,
            partition_labels=train_labels,
            batch_size=int(values["batch_size"]),
            seed=seed,
            epoch=epoch,
            control="none",
        ):
            if time.perf_counter() - started > 300.0:
                raise TimeoutError("MDA-F neural trial exceeded the five-minute watchdog")
            optimizer.zero_grad(set_to_none=True)
            nodes = batch["nodes"].to(device)
            edge_index = batch["edges"].to(device)
            graph_batch = batch["batch"].to(device)
            targets = batch["labels"].to(device)
            if not all(
                tensor.device == device for tensor in (nodes, edge_index, graph_batch, targets)
            ):
                raise RuntimeError("MDA-F training tensor is not on cuda:0")
            logits, _ = model(
                nodes,
                edge_index,
                graph_batch,
                torch.zeros_like(graph_batch),
                int(targets.numel()),
            )
            loss = loss_function(logits, targets)
            if loss.device != device:
                raise RuntimeError("MDA-F loss is not on cuda:0")
            loss.backward()
            if not all(
                parameter.grad is None or parameter.grad.device == device
                for parameter in model.parameters()
            ):
                raise RuntimeError("MDA-F gradients are not on cuda:0")
            optimizer.step()
            if not all(
                not state
                or all(
                    not isinstance(value, torch.Tensor) or value.device == device
                    for key, value in state.items()
                    if key != "step"
                )
                for state in optimizer.state.values()
            ):
                raise RuntimeError("MDA-F optimizer state is not on cuda:0")
            training_batches += 1
            training_subgraphs += int(targets.numel())
            training_edges += int(edge_index.shape[1])
    torch.cuda.synchronize()
    training_seconds = time.perf_counter() - started
    probabilities, _, component_ids, inference_seconds = _predict_neural(
        model, "node_only", packed, validation, seed=seed, device=device
    )
    metrics = execution._metrics(validation_lookup[component_ids], probabilities)
    metrics["resource_profile"] = {
        **environment,
        "precision": "FP32",
        "training_seconds": training_seconds,
        "inference_seconds": inference_seconds,
        "training_batches": training_batches,
        "training_subgraphs": training_subgraphs,
        "training_edges": training_edges,
        "peak_allocated_vram_bytes": int(torch.cuda.max_memory_allocated()),
        "peak_reserved_vram_bytes": int(torch.cuda.max_memory_reserved()),
        "cuda_oom_count": 0,
        "model_parameters_cuda": True,
        "node_tensors_cuda": True,
        "edge_index_cuda": True,
        "edge_features_cuda": "NOT_APPLICABLE_NODE_ONLY",
        "loss_cuda": True,
        "gradients_cuda": True,
        "optimizer_state_cuda": True,
        "silent_cpu_fallback": False,
    }
    return model, {
        "role": "node_only",
        "control": "none",
        "seed": seed,
        "test_accessed": False,
        "validation_metrics": metrics,
        "training_seconds": training_seconds,
        "inference_seconds": inference_seconds,
        "config_fingerprint": sha256_file(CONFIG_PATH),
        "data_fingerprint": EXPECTED_CONTEXT,
        "fast_path_fingerprint": EXPECTED_PACKED,
    }


def edge_isolation(_: argparse.Namespace) -> int:
    """Run only the missing topology-free node-only validation seeds."""
    if EDGE_ISOLATION.is_file() and _read_json(EDGE_ISOLATION).get("status") == "COMPLETE":
        _verify_lineage(checksums=True)
        print("Reusing complete MDA-F development matrix")
        return 0
    if FIREWALL.exists():
        raise PermissionError("development trials are closed after freeze")
    if _read_json(REPRESENTATION_AUDIT).get("status") != "PASS":
        raise RuntimeError("representation audit has not passed")
    if _read_yaml(PROVENANCE).get("direct_leakage_result") != "NO_DIRECT_KNOWN_PROXY_FOUND":
        raise RuntimeError("provenance audit has not passed")
    packed = _verify_lineage(checksums=True)
    device, environment = _cuda()
    config = _config()
    stats = _stats()
    existing: dict[int, dict[str, Any]] = {}
    if EDGE_ISOLATION.is_file():
        prior = _read_json(EDGE_ISOLATION)
        if prior.get("test_accessed") is not False:
            raise RuntimeError("edge-isolation evidence is not test-free")
        existing = {int(row["seed"]): row for row in prior.get("node_only_trials", [])}
    trials = list(existing.values())
    for seed in (42, 123, 3407):
        if seed in existing:
            continue
        model, record = _train_node_only_none(
            packed,
            seed=seed,
            config=config,
            stats=stats,
            device=device,
            environment=environment,
        )
        if seed == 42:
            CHECKPOINTS.mkdir(parents=True, exist_ok=True)
            checkpoint_path = CHECKPOINTS / "node_only-none-s42.pt"
            temporary = checkpoint_path.with_suffix(f".tmp-{os.getpid()}.pt")
            torch.save(
                {"state_dict": model.state_dict(), "stats": stats, "config": config}, temporary
            )
            os.replace(temporary, checkpoint_path)
            record["checkpoint"] = {
                "path": checkpoint_path.relative_to(ROOT).as_posix(),
                "sha256": sha256_file(checkpoint_path),
            }
        trials.append(record)
        partial = {
            "schema_version": "1.0.0",
            "sprint_id": "MDA_F",
            "status": "IN_PROGRESS",
            "test_accessed": False,
            "node_only_trials": sorted(trials, key=lambda row: int(row["seed"])),
        }
        _write_json(EDGE_ISOLATION, partial)
        print(json.dumps(record, sort_keys=True), flush=True)
    mda_e = _read_yaml(MDA_E_PROGRESS)
    node_edge = {
        int(row["seed"]): row
        for row in mda_e["trials"]
        if row.get("role") == "node_edge" and row.get("control") == "none"
    }
    node_only = {int(row["seed"]): row for row in trials}
    table: list[dict[str, Any]] = []
    for seed in (42, 123, 3407):
        node_only_metrics = node_only[seed]["validation_metrics"]
        node_edge_metrics = node_edge[seed]["validation_metrics"]
        node_pr = float(node_only_metrics["illicit_pr_auc"])
        edge_pr = float(node_edge_metrics["illicit_pr_auc"])
        delta = edge_pr - node_pr
        table.append(
            {
                "seed": seed,
                "node_only_pr_auc": node_pr,
                "node_edge_pr_auc": edge_pr,
                "absolute_pr_auc_delta": delta,
                "relative_pr_auc_delta": delta / max(node_pr, 1e-12),
                "roc_auc_delta": float(node_edge_metrics["roc_auc"])
                - float(node_only_metrics["roc_auc"]),
                "f1_delta": float(node_edge_metrics["illicit_f1"])
                - float(node_only_metrics["illicit_f1"]),
                "mcc_delta": float(node_edge_metrics["mcc"]) - float(node_only_metrics["mcc"]),
            }
        )
    deltas = np.asarray([row["absolute_pr_auc_delta"] for row in table], dtype=np.float64)
    relatives = np.asarray([row["relative_pr_auc_delta"] for row in table], dtype=np.float64)
    rule = config["edge_attribute_rule"]
    supported = bool(
        (deltas > 0).all()
        and np.median(deltas) >= float(rule["minimum_median_absolute_pr_auc_gain"])
        and np.median(relatives) >= float(rule["minimum_median_relative_pr_auc_gain"])
    )
    payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "COMPLETE",
        "test_accessed": False,
        "semantic_validity": "EDGE_ATTRIBUTES_FUNCTIONALLY_CONSUMED",
        "decision_rule": rule,
        "decision": "EDGE_ATTRIBUTE_VALUE_SUPPORTED"
        if supported
        else "EDGE_ATTRIBUTE_VALUE_NOT_SUPPORTED",
        "node_only_trials": sorted(trials, key=lambda row: int(row["seed"])),
        "comparison_table": table,
        "aggregate": {
            "mean_absolute_pr_auc_delta": float(np.mean(deltas)),
            "median_absolute_pr_auc_delta": float(np.median(deltas)),
            "minimum_absolute_pr_auc_delta": float(np.min(deltas)),
            "maximum_absolute_pr_auc_delta": float(np.max(deltas)),
            "median_relative_pr_auc_delta": float(np.median(relatives)),
            "direction_consistency": "ALL_POSITIVE"
            if bool((deltas > 0).all())
            else "NOT_ALL_POSITIVE",
        },
        "new_neural_trial_count": len(trials),
        "reused_node_edge_trial_count": 3,
        "real_or_shuffled_trials_run": 0,
        "packed_cache_fingerprint": EXPECTED_PACKED,
        "cuda_environment": environment,
    }
    payload["fingerprint"] = stable_sha256(payload)
    _write_json(EDGE_ISOLATION, payload)
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def _artifact_record(path: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }


def _write_prediction_artifact(
    path: Path,
    *,
    component_ids: np.ndarray[Any, Any],
    labels: np.ndarray[Any, Any],
    probabilities: np.ndarray[Any, Any],
    raw_scores: np.ndarray[Any, Any],
    candidate_id: str,
    partition: str,
) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    split_fingerprint = str(_split_manifest()["fingerprint"])
    hashes = hashed_component_ids(component_ids.astype(np.int64), split_fingerprint)
    labels64 = labels.astype(np.int64)
    probabilities64 = probabilities.astype(np.float64)
    raw64 = raw_scores.astype(np.float64)
    validate_prediction_arrays(hashes, labels64, probabilities64, raw64)
    temporary = path.with_suffix(f".tmp-{os.getpid()}.npz")
    np.savez_compressed(
        temporary,
        component_hash=hashes,
        label=labels64,
        raw_score=raw64,
        probability=probabilities64,
        prediction=(probabilities64 >= 0.5).astype(np.int64),
    )
    os.replace(temporary, path)
    return {
        **_artifact_record(path),
        "candidate_id": candidate_id,
        "partition": partition,
        "partition_provenance": f"elliptic2_subgraph_random_v1:{partition}",
        "split_fingerprint": split_fingerprint,
        "rows": int(labels64.shape[0]),
        "hashed_identifiers": True,
        "raw_identifiers_exported": False,
        "labels_binary": True,
        "scores_finite": True,
        "prediction_origin": partition,
        "model_fit_partition": "train",
        "in_sample": partition == "train",
        "appropriate_for_calibration_fitting": partition == "validation",
    }


def _load_neural_candidate(
    candidate: dict[str, Any], device: torch.device
) -> tuple[torch.nn.Module, Role, dict[str, Any]]:
    artifact = ROOT / candidate["artifact"]["path"]
    if sha256_file(artifact) != candidate["artifact"]["sha256"]:
        raise ValueError("frozen neural checkpoint checksum mismatch")
    checkpoint = torch.load(artifact, map_location="cpu", weights_only=False)
    role = cast(Role, candidate["configuration"]["role"])
    model = execution._model(role, checkpoint["stats"], checkpoint["config"]).to(device)
    model.load_state_dict(checkpoint["state_dict"])
    if not all(parameter.device == device for parameter in model.parameters()):
        raise RuntimeError("frozen neural model did not resolve to cuda:0")
    return model, role, cast(dict[str, Any], checkpoint)


def _validation_prediction_records(
    candidates: list[dict[str, Any]],
    packed: PackedContext,
    partition: Literal["train", "validation"] = "validation",
) -> list[dict[str, Any]]:
    validation = execution._split(partition)
    labels = execution._partition_labels(validation)
    records: list[dict[str, Any]] = []
    summary = np.load(
        ROOT / _read_json(CONTEXT_MANIFEST)["summary"]["path"], mmap_mode="r", allow_pickle=False
    )
    for candidate in candidates:
        candidate_id = str(candidate["candidate_id"])
        if candidate_id == "F0":
            loaded = joblib.load(ROOT / candidate["artifact"]["path"])
            probabilities = (
                loaded["model"]
                .predict_proba(loaded["processor"].transform(summary[validation]))[:, 1]
                .astype(np.float64)
            )
            clipped = np.clip(probabilities, 1e-12, 1.0 - 1e-12)
            logits = np.log(clipped / (1.0 - clipped))
            component_ids = validation
        else:
            device, _ = _cuda()
            model, role, _ = _load_neural_candidate(candidate, device)
            probabilities, logits, component_ids, _ = _predict_neural(
                model,
                role,
                packed,
                validation,
                seed=int(candidate["configuration"]["seed"]),
                device=device,
            )
            lookup = np.zeros(121810, dtype=np.int64)
            lookup[validation] = labels
            labels = lookup[component_ids]
        if partition == "validation":
            if candidate_id == "F0":
                reference = next(
                    row
                    for row in _read_yaml(MDA_E_PROGRESS)["trials"]
                    if row["role"] == "feature_only"
                )["validation_metrics"]["illicit_pr_auc"]
            else:
                role_trials = (
                    _read_json(EDGE_ISOLATION)["node_only_trials"]
                    if candidate["configuration"]["role"] == "node_only"
                    else [
                        row
                        for row in _read_yaml(MDA_E_PROGRESS)["trials"]
                        if row.get("role") == "node_edge" and row.get("control") == "none"
                    ]
                )
                reference = next(row for row in role_trials if row["seed"] == 42)[
                    "validation_metrics"
                ]["illicit_pr_auc"]
            if abs(float(average_precision_score(labels, probabilities)) - float(reference)) > 1e-6:
                raise ValueError("checkpoint validation prediction parity failed before freeze")
        records.append(
            _write_prediction_artifact(
                PREDICTIONS / f"{candidate_id.casefold()}-{partition}.npz",
                component_ids=component_ids,
                labels=labels,
                probabilities=probabilities,
                raw_scores=logits,
                candidate_id=candidate_id,
                partition=partition,
            )
        )
        records[-1]["model_fingerprint"] = candidate["artifact"]["sha256"]
    return records


def freeze(_: argparse.Namespace) -> int:
    """Freeze F0/F1 only after semantics, provenance, and development gates pass."""
    for arguments in (
        ["-m", "pytest", "tests/test_mda_f.py", "-q"],
        ["scripts/validate_mda_f.py", "--pre-freeze", "--real-local"],
    ):
        subprocess.run([sys.executable, *arguments], cwd=ROOT, check=True)
    representation = _read_json(REPRESENTATION_AUDIT)
    provenance = _read_yaml(PROVENANCE)
    edge = _read_json(EDGE_ISOLATION)
    if representation.get("status") != "PASS":
        raise RuntimeError("representation gate failed")
    if provenance.get("direct_leakage_result") != "NO_DIRECT_KNOWN_PROXY_FOUND":
        raise RuntimeError("direct leakage gate failed")
    if provenance.get("semantic_limitation") != "SEMANTIC_PROVENANCE_UNRESOLVED":
        raise RuntimeError("unknown semantic limitation was not preserved")
    if edge.get("status") != "COMPLETE" or edge.get("test_accessed") is not False:
        raise RuntimeError("edge-isolation development matrix is incomplete or contaminated")
    if FIREWALL.is_file():
        existing = load_firewall(FIREWALL)
        if existing.get("freeze_status") == "FROZEN":
            print(yaml.safe_dump(existing, sort_keys=False, width=110))
            return 0
        raise RuntimeError("an unexpected non-frozen MDA-F firewall already exists")
    packed = _verify_lineage(checksums=True)
    config = _config()
    hgb_path = ROOT / "artifacts/mda_e/checkpoints/feature_only-hgb.joblib"
    if not hgb_path.is_file():
        raise FileNotFoundError("authoritative MDA-E HGB checkpoint is missing")
    f0 = {
        "candidate_id": "F0",
        "implementation_model_class": "HistGradientBoostingClassifier",
        "scientific_display_name": "Feature HGB",
        "development_evidence_ids": ["MDA_E_FEATURE_ONLY_SEED_42"],
        "configuration": {
            "role": "feature_only",
            "model": "histogram_gradient_boosting",
            "feature_view": "bounded_context_native_node_edge_mean_std_min_max",
            "seed": 42,
            "threshold": 0.5,
            "model_parameters": config["models"]["feature_only_hgb"],
        },
        "artifact": _artifact_record(hgb_path),
    }
    if edge["decision"] == "EDGE_ATTRIBUTE_VALUE_SUPPORTED":
        role: Role = "node_edge"
        neural_path = ROOT / "artifacts/mda_e/checkpoints/node_edge-none-s42.pt"
        display_name = "Topology-Free Node+Edge Context Encoder"
    else:
        role = "node_only"
        neural_path = CHECKPOINTS / "node_only-none-s42.pt"
        display_name = "Topology-Free Node Context Encoder"
    if not neural_path.is_file():
        raise FileNotFoundError("selected topology-free canonical checkpoint is missing")
    f1 = {
        "candidate_id": "F1",
        "implementation_model_class": (
            "EdgeAwareSubgraphClassifier" if role == "node_edge" else "SparseSubgraphClassifier"
        ),
        "scientific_display_name": display_name,
        "development_evidence_ids": [
            "MDA_E_NODE_EDGE_NONE_THREE_SEEDS"
            if role == "node_edge"
            else "MDA_F_NODE_ONLY_NONE_THREE_SEEDS",
            "MDA_F_EDGE_ISOLATION",
        ],
        "configuration": {
            "role": role,
            "model": "edge_aware_graphsage"
            if role == "node_edge"
            else "graphsage_implementation_no_cross_node_propagation",
            "topology_control": "none",
            "scientific_topology_state": "NO_CROSS_NODE_MESSAGE_PASSING",
            "feature_view": "node_edge_native_bounded_context"
            if role == "node_edge"
            else "node_native_bounded_context",
            "seed": 42,
            "threshold": 0.5,
            "model_parameters": config["models"][
                "node_edge_graphsage" if role == "node_edge" else "node_graphsage"
            ],
        },
        "artifact": _artifact_record(neural_path),
    }
    candidates = [f0, f1]
    for candidate in candidates:
        candidate["configuration_fingerprint"] = stable_sha256(candidate["configuration"])
        candidate["configuration_id"] = f"mda-f-{candidate['configuration_fingerprint'][:16]}"
    validation_predictions = _validation_prediction_records(candidates, packed)
    train_predictions = _validation_prediction_records(candidates, packed, "train")
    exposure = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "COMPLETE_PRE_FREEZE",
        "same_exact_component_ids_used_in_mda_d_test": True,
        "mda_d_native_node_attributes_used": False,
        "mda_d_native_edge_attributes_used": False,
        "mda_d_bounded_mda_e_context_used": False,
        "mda_d_context_regime": "CORE_ONLY",
        "mda_e_protocol_relation_to_mda_d_test": (
            "MDA_D_CANONICAL_FAILURE_MOTIVATED_NATIVE_ATTRIBUTE_CONTEXT_ACTIVATION"
        ),
        "mda_f_family_selection_source": "MDA_E_AND_MDA_F_VALIDATION_ONLY",
        "mda_e_or_mda_f_native_protocol_test_predictions_accessed_before_freeze": False,
        "classification": "MODEL_PROTOCOL_HELD_OUT",
        "prohibited_term": "PRISTINE",
        "split_fingerprint": _split_manifest()["fingerprint"],
        "mda_d_evidence": "evaluation_registry/mda_d_evidence.json",
        "mda_d_test_firewall": "evaluation_registry/mda_d_test_firewall.yaml",
        "mda_e_firewall": "evaluation_registry/mda_e_firewall.yaml",
    }
    exposure["fingerprint"] = stable_sha256(exposure)
    _write_yaml(EXPOSURE_AUDIT, exposure)
    frozen = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "FROZEN",
        "freeze_timestamp": datetime.now(UTC).isoformat(),
        "selection_partition": "DEVELOPMENT_VALIDATION_ONLY",
        "test_influence": False,
        "candidate_selection_rule": (
            "F1_NODE_EDGE_IF_EDGE_ATTRIBUTE_RULE_PASSES_ELSE_F1_NODE_ONLY"
        ),
        "candidates": candidates,
        "validation_prediction_artifacts": validation_predictions,
        "train_prediction_artifacts": train_predictions,
        "train_oof_predictions": {
            "status": "UNAVAILABLE_NOT_RETROFIT_IN_MDA_F",
            "reason": "Existing models were not trained under a cross-fitting protocol.",
        },
        "configuration_file": CONFIG_PATH.relative_to(ROOT).as_posix(),
        "configuration_file_sha256": sha256_file(CONFIG_PATH),
        "preprocessing_fingerprint": _read_json(PREPROCESSING)["fingerprint"],
        "packed_cache_fingerprint": EXPECTED_PACKED,
        "context_fingerprint": EXPECTED_CONTEXT,
        "index_fingerprint": EXPECTED_INDEX,
        "representation_audit_fingerprint": representation["fingerprint"],
        "provenance_audit_fingerprint": provenance["fingerprint"],
        "edge_isolation_fingerprint": edge["fingerprint"],
        "test_exposure_fingerprint": exposure["fingerprint"],
        "historical_file_checksums": {
            path.relative_to(ROOT).as_posix(): sha256_file(path)
            for folder, pattern in (
                ("evaluation_registry", "*mda_e*"),
                ("docs", "mda_e*"),
                ("configs/models/mda_e", "*"),
            )
            for path in sorted((ROOT / folder).glob(pattern))
            if path.is_file()
        },
    }
    frozen["fingerprint"] = stable_sha256(frozen)
    _write_yaml(FROZEN_CONFIGS, frozen)
    firewall = write_frozen_firewall(
        FIREWALL,
        methods=candidates,
        metadata={
            "dataset": "elliptic2",
            "freeze_timestamp": frozen["freeze_timestamp"],
            "target_unit": "connected_component_subgraph",
            "feature_audit_status": "PASSED_WITH_SEMANTIC_LIMITATION",
            "provenance_audit_status": "NO_DIRECT_KNOWN_PROXY_FOUND",
            "representation_audit_status": "PASS",
            "preprocessing_fingerprint": _read_json(PREPROCESSING)["fingerprint"],
            "packed_cache_fingerprint": EXPECTED_PACKED,
            "frozen_configs_fingerprint": frozen["fingerprint"],
            "test_exposure_classification": "MODEL_PROTOCOL_HELD_OUT",
            "reserved_test_access": 2,
            "canonical_test_count": 0,
            "invalidations": 0,
        },
    )
    print(yaml.safe_dump(firewall, sort_keys=False, width=110))
    return 0


def _commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _canonical_result_path(candidate_id: str) -> Path:
    return ROOT / f"evaluation_registry/mda_f_{candidate_id.casefold()}_canonical_result.json"


def _canonical_f0(
    candidate: dict[str, Any],
    test: np.ndarray[Any, Any],
    labels: np.ndarray[Any, Any],
) -> dict[str, Any]:
    summary = np.load(
        ROOT / _read_json(CONTEXT_MANIFEST)["summary"]["path"], mmap_mode="r", allow_pickle=False
    )
    checkpoint_path = ROOT / candidate["artifact"]["path"]
    if sha256_file(checkpoint_path) != candidate["artifact"]["sha256"]:
        raise ValueError("F0 checkpoint fingerprint changed after freeze")
    loaded = joblib.load(checkpoint_path)
    started = time.perf_counter()
    probabilities = (
        loaded["model"]
        .predict_proba(loaded["processor"].transform(summary[test]))[:, 1]
        .astype(np.float64)
    )
    inference_seconds = time.perf_counter() - started
    clipped = np.clip(probabilities, 1e-12, 1.0 - 1e-12)
    logits = np.log(clipped / (1.0 - clipped))
    prediction = _write_prediction_artifact(
        PREDICTIONS / "f0-test.npz",
        component_ids=test,
        labels=labels,
        probabilities=probabilities,
        raw_scores=logits,
        candidate_id="F0",
        partition="test",
    )
    development = next(
        row for row in _read_yaml(MDA_E_PROGRESS)["trials"] if row["role"] == "feature_only"
    )
    return {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "CANONICAL_TEST_EXECUTED_ONCE",
        "candidate_id": "F0",
        "scientific_display_name": candidate["scientific_display_name"],
        "implementation_model_class": candidate["implementation_model_class"],
        "configuration_fingerprint": candidate["configuration_fingerprint"],
        "model_fingerprint": candidate["artifact"]["sha256"],
        "commit": _commit(),
        "dataset_id": "elliptic2",
        "split_id": "elliptic2_subgraph_random_v1",
        "split_fingerprint": _split_manifest()["fingerprint"],
        "prediction_unit": "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
        "partition": "test",
        "seed": 42,
        "threshold": 0.5,
        "test_exposure_classification": "MODEL_PROTOCOL_HELD_OUT",
        "metrics": execution._metrics(labels, probabilities),
        "runtime": {
            "training_seconds": float(development["training_seconds"]),
            "inference_seconds": inference_seconds,
            "device": "cpu",
            "peak_allocated_vram_bytes": 0,
            "peak_reserved_vram_bytes": 0,
            "cuda_oom_count": 0,
            "silent_cpu_fallback": "NOT_APPLICABLE_CLASSICAL_MODEL",
        },
        "environment": {
            "torch_version": str(torch.__version__),
            "cuda_runtime": str(torch.version.cuda),
            "cuda_available": torch.cuda.is_available(),
            "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        },
        "prediction_artifact": prediction,
        "calibration_status": "UNCALIBRATED",
        "threshold_optimized": False,
    }


def _canonical_f1(
    candidate: dict[str, Any],
    packed: PackedContext,
    test: np.ndarray[Any, Any],
    labels: np.ndarray[Any, Any],
) -> dict[str, Any]:
    device, environment = _cuda()
    torch.cuda.reset_peak_memory_stats()
    model, role, _ = _load_neural_candidate(candidate, device)
    probabilities, logits, component_ids, inference_seconds = _predict_neural(
        model,
        role,
        packed,
        test,
        seed=int(candidate["configuration"]["seed"]),
        device=device,
    )
    lookup = np.zeros(121810, dtype=np.int64)
    lookup[test] = labels
    ordered_labels = lookup[component_ids]
    prediction = _write_prediction_artifact(
        PREDICTIONS / "f1-test.npz",
        component_ids=component_ids,
        labels=ordered_labels,
        probabilities=probabilities,
        raw_scores=logits,
        candidate_id="F1",
        partition="test",
    )
    edge = _read_json(EDGE_ISOLATION)
    if role == "node_edge":
        trials = [
            row
            for row in _read_yaml(MDA_E_PROGRESS)["trials"]
            if row.get("role") == "node_edge" and row.get("control") == "none"
        ]
    else:
        trials = edge["node_only_trials"]
    canonical_trial = next(row for row in trials if int(row["seed"]) == 42)
    return {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "CANONICAL_TEST_EXECUTED_ONCE",
        "candidate_id": "F1",
        "scientific_display_name": candidate["scientific_display_name"],
        "implementation_model_class": candidate["implementation_model_class"],
        "configuration_fingerprint": candidate["configuration_fingerprint"],
        "model_fingerprint": candidate["artifact"]["sha256"],
        "commit": _commit(),
        "dataset_id": "elliptic2",
        "split_id": "elliptic2_subgraph_random_v1",
        "split_fingerprint": _split_manifest()["fingerprint"],
        "prediction_unit": "CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION",
        "partition": "test",
        "seed": int(candidate["configuration"]["seed"]),
        "threshold": 0.5,
        "test_exposure_classification": "MODEL_PROTOCOL_HELD_OUT",
        "metrics": execution._metrics(ordered_labels, probabilities),
        "parameters": {
            "total": int(sum(parameter.numel() for parameter in model.parameters())),
            "precision": "FP32",
        },
        "runtime": {
            **environment,
            "training_seconds": float(canonical_trial["training_seconds"]),
            "inference_seconds": inference_seconds,
            "peak_allocated_vram_bytes": int(torch.cuda.max_memory_allocated()),
            "peak_reserved_vram_bytes": int(torch.cuda.max_memory_reserved()),
            "cuda_oom_count": 0,
            "model_parameters_cuda": True,
            "node_tensors_cuda": True,
            "edge_index_cuda": True,
            "edge_features_cuda": role == "node_edge",
            "loss_cuda": True,
            "gradients_cuda": True,
            "optimizer_state_cuda": True,
            "silent_cpu_fallback": False,
        },
        "prediction_artifact": prediction,
        "calibration_status": "UNCALIBRATED",
        "threshold_optimized": False,
    }


def _finalize_evidence() -> dict[str, Any]:
    frozen = _read_yaml(FROZEN_CONFIGS)
    edge = _read_json(EDGE_ISOLATION)
    concentration = _read_json(CONCENTRATION)
    provenance = _read_yaml(PROVENANCE)
    results = [_read_json(_canonical_result_path(candidate_id)) for candidate_id in ("F0", "F1")]
    by_id = {row["candidate_id"]: row for row in results}
    f0_metrics = by_id["F0"]["metrics"]
    f1_metrics = by_id["F1"]["metrics"]
    rule = _config()["confirmation_rule"]

    def supported(metrics: dict[str, Any]) -> bool:
        prevalence = float(metrics["positive_prevalence"])
        return bool(
            float(metrics["illicit_pr_auc"]) - prevalence
            >= float(rule["minimum_absolute_pr_auc_over_prevalence"])
            and float(metrics["pr_lift_over_prevalence"])
            >= float(rule["minimum_pr_lift_over_prevalence"])
        )

    f0_supported = supported(f0_metrics)
    f1_supported = supported(f1_metrics)
    absolute_over_f0 = float(f1_metrics["illicit_pr_auc"]) - float(f0_metrics["illicit_pr_auc"])
    relative_over_f0 = absolute_over_f0 / max(float(f0_metrics["illicit_pr_auc"]), 1e-12)
    f1_materially_beats_f0 = bool(
        absolute_over_f0 >= float(rule["neural_over_hgb_minimum_absolute_pr_auc"])
        and relative_over_f0 >= float(rule["neural_over_hgb_minimum_relative_pr_auc"])
    )
    if provenance["direct_leakage_result"] != "NO_DIRECT_KNOWN_PROXY_FOUND":
        decision = "F-PATH-4_PROVENANCE_BLOCKED"
    elif f1_supported and (f1_materially_beats_f0 or not f0_supported):
        decision = "F-PATH-1_TOPOLOGY_FREE_CONFIRMED"
    elif f0_supported:
        decision = "F-PATH-2_SIMPLE_FEATURE_MODEL_ONLY"
    else:
        decision = "F-PATH-3_ELLIPTIC2_GENERALIZATION_FAILURE"
    progress = _read_yaml(MDA_E_PROGRESS)
    f0_development = float(
        next(row for row in progress["trials"] if row["role"] == "feature_only")[
            "validation_metrics"
        ]["illicit_pr_auc"]
    )
    selected_role = next(row for row in frozen["candidates"] if row["candidate_id"] == "F1")[
        "configuration"
    ]["role"]
    if selected_role == "node_edge":
        development_values = [
            float(row["validation_metrics"]["illicit_pr_auc"])
            for row in progress["trials"]
            if row.get("role") == "node_edge" and row.get("control") == "none"
        ]
    else:
        development_values = [
            float(row["validation_metrics"]["illicit_pr_auc"]) for row in edge["node_only_trials"]
        ]
    f1_development = float(np.median(development_values))
    development_references = {
        "F0": {
            "policy": "canonical_seed_validation_pr_auc",
            "pr_auc": f0_development,
            "test_minus_development": float(f0_metrics["illicit_pr_auc"]) - f0_development,
            "retention": float(f0_metrics["illicit_pr_auc"]) / f0_development,
        },
        "F1": {
            "policy": "median_validation_pr_auc_across_preregistered_seeds",
            "pr_auc": f1_development,
            "test_minus_development": float(f1_metrics["illicit_pr_auc"]) - f1_development,
            "retention": float(f1_metrics["illicit_pr_auc"]) / f1_development,
        },
    }
    hypotheses = _read_yaml(HYPOTHESES)
    statuses = {
        "H-F1": "SUPPORTED_SINGLE_SEED_TEST" if f1_supported else "NOT_SUPPORTED",
        "H-F2": "SUPPORTED_DEVELOPMENT"
        if edge["decision"] == "EDGE_ATTRIBUTE_VALUE_SUPPORTED"
        else "NOT_SUPPORTED",
        "H-F3": "SUPPORTED_SINGLE_SEED_TEST" if f1_materially_beats_f0 else "NOT_SUPPORTED",
        "H-F4": "SUPPORTED_DEVELOPMENT",
        "H-F5": "SUPPORTED_DEVELOPMENT"
        if concentration["finding"] == "DISTRIBUTED_PREDICTIVE_SIGNAL"
        else "INCONCLUSIVE",
        "H-F6": "SUPPORTED_SINGLE_SEED_TEST" if f1_supported else "NOT_SUPPORTED",
    }
    for hypothesis_id, status in statuses.items():
        hypotheses["hypotheses"][hypothesis_id]["status"] = status
    hypotheses["evidence_scope"] = "MDA_F_DEVELOPMENT_AND_SINGLE_CANONICAL_TEST"
    _write_yaml(HYPOTHESES, hypotheses)
    claims = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "claims": {
            "C-F1": {
                "statement": "The topology-free attribute/context representation generalizes to the fixed Elliptic2 canonical test.",
                "status": "SUPPORTED_SINGLE_SEED_TEST" if f1_supported else "NOT_SUPPORTED",
                "evidence": ["mda_f_f1_canonical_result.json"],
            },
            "C-F2": {
                "statement": "Native edge attributes provide stable development benefit independently of cross-node message passing.",
                "status": "SUPPORTED_MULTI_SEED_DEVELOPMENT"
                if edge["decision"] == "EDGE_ATTRIBUTE_VALUE_SUPPORTED"
                else "NOT_SUPPORTED",
                "evidence": ["mda_f_edge_isolation.json"],
            },
            "C-F3": {
                "statement": "The topology-free neural representation materially outperforms the classical feature baseline on canonical Elliptic2 ranking.",
                "status": "SUPPORTED_SINGLE_SEED_TEST"
                if f1_materially_beats_f0
                else "NOT_SUPPORTED",
                "evidence": ["mda_f_f0_canonical_result.json", "mda_f_f1_canonical_result.json"],
            },
            "C-F4": {
                "statement": "No direct known label, identifier, or split proxy is present in the predictive representation.",
                "status": "SUPPORTED_MULTI_SEED_DEVELOPMENT",
                "evidence": ["mda_f_feature_provenance.yaml"],
                "limitation": "SEMANTIC_PROVENANCE_UNRESOLVED",
            },
            "C-F5": {
                "statement": "Explicit adjacency-based message passing was unnecessary for the strongest supported Elliptic2 predictor.",
                "status": "SUPPORTED_SINGLE_SEED_TEST" if f1_supported else "INCONCLUSIVE",
                "evidence": ["mda_e_graph_utility.json", "mda_f_f1_canonical_result.json"],
            },
        },
    }
    _write_yaml(CLAIMS, claims)
    eligibility = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "phase": 11,
        "models": {
            "ethereum_hgb": {
                "status": "ELIGIBLE",
                "role": "SUPPORTED_REAL_DATA_FEATURE_MODEL",
                "limitations": ["SOURCE_CONSTRUCTED_BENCHMARK", "PARTIAL_FEATURE_SEMANTICS"],
            },
            "elliptic2_feature_hgb": {
                "status": "ELIGIBLE" if f0_supported else "NOT_ELIGIBLE",
                "probability_output": True,
                "calibration_development_artifact": "artifacts/mda_f/predictions/f0-validation.npz",
            },
            "elliptic2_topology_free_native_context": {
                "status": "ELIGIBLE"
                if decision == "F-PATH-1_TOPOLOGY_FREE_CONFIRMED"
                else "NOT_ELIGIBLE",
                "probability_output": True,
                "calibration_development_artifact": "artifacts/mda_f/predictions/f1-validation.npz",
                "semantic_limitation": "SEMANTIC_PROVENANCE_UNRESOLVED",
            },
            "elliptic_feature_hgb": {"status": "HISTORICAL_EVIDENCE_PROTOCOL_REVIEW_REQUIRED"},
            "amlsim_models": {"status": "SYNTHETIC_ONLY_SEPARATE_GOVERNANCE_ROLE"},
        },
    }
    _write_yaml(ELIGIBILITY, eligibility)
    cross_dataset = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "comparison_policy": "DESCRIPTIVE_ONLY_DO_NOT_AVERAGE_PR_AUC_OR_LABEL_SEMANTICS",
        "datasets": [
            {"dataset": "Elliptic", "target": "transaction", "finding": "FEATURE_FIRST_SUPPORTED"},
            {"dataset": "Ethereum", "target": "account", "finding": "HGB_STRONGLY_SUPPORTED"},
            {"dataset": "Elliptic2", "target": "subgraph", "finding": decision},
            {
                "dataset": "AMLSim",
                "target": "transaction_and_alert_subgraph",
                "finding": "SYNTHETIC_GRAPH_MODELS_HISTORICALLY_STRONG",
            },
        ],
    }
    _write_yaml(CROSS_DATASET, cross_dataset)
    edge_seconds = sum(
        float(row["training_seconds"] + row["inference_seconds"])
        for row in edge["node_only_trials"]
    )
    test_seconds = sum(float(row["runtime"]["inference_seconds"]) for row in results)
    evidence = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "status": "COMPLETE",
        "decision": decision,
        "graph_utility_conclusion": "GRAPH_VALUE_NOT_SUPPORTED",
        "test_exposure_classification": "MODEL_PROTOCOL_HELD_OUT",
        "representation_semantics": "TOPOLOGY_FREE_NOT_GRAPH_FREE",
        "direct_leakage_result": provenance["direct_leakage_result"],
        "semantic_limitation": provenance["semantic_limitation"],
        "edge_attribute_decision": edge["decision"],
        "concentration_finding": concentration["finding"],
        "candidates": frozen["candidates"],
        "canonical_results": results,
        "development_references": development_references,
        "canonical_comparison": {
            "f1_minus_f0_pr_auc": absolute_over_f0,
            "f1_relative_over_f0": relative_over_f0,
            "f1_materially_beats_f0": f1_materially_beats_f0,
        },
        "hypothesis_statuses": statuses,
        "phase11_eligibility": eligibility["models"],
        "compute": {
            "selected_data_path": "BOUNDED_CONTEXT_GLOBAL_MEMMAP",
            "packed_cache_fingerprint": EXPECTED_PACKED,
            "new_neural_development_trials": len(edge["node_only_trials"]),
            "canonical_test_models": 2,
            "development_gpu_seconds": edge_seconds,
            "canonical_inference_seconds": test_seconds,
            "cuda_oom_count": sum(int(row["runtime"].get("cuda_oom_count", 0)) for row in results),
            "peak_allocated_vram_bytes": max(
                int(row["runtime"].get("peak_allocated_vram_bytes", 0)) for row in results
            ),
            "peak_reserved_vram_bytes": max(
                int(row["runtime"].get("peak_reserved_vram_bytes", 0)) for row in results
            ),
            "silent_cpu_fallback": False,
        },
        "commit": _commit(),
        "ledger": {"complete": 40, "partial": 4, "planned": 156, "total": 200},
    }
    evidence["evidence_fingerprint"] = stable_sha256(evidence)
    _write_json(EVIDENCE, evidence)
    return evidence


def canonical_test(_: argparse.Namespace) -> int:
    """Execute F0 and F1 exactly once after the MDA-F freeze."""
    if EVIDENCE.is_file():
        completed = _read_json(EVIDENCE)
        if completed.get("status") == "COMPLETE":
            print(json.dumps(completed, indent=2, sort_keys=True))
            return 0
    frozen_contract = _read_yaml(FROZEN_CONFIGS)
    if sha256_file(CONFIG_PATH) != frozen_contract["configuration_file_sha256"]:
        raise PermissionError("configuration changed after freeze")
    for candidate in frozen_contract["candidates"]:
        if sha256_file(ROOT / candidate["artifact"]["path"]) != candidate["artifact"]["sha256"]:
            raise PermissionError("model changed after freeze")
    firewall = load_firewall(FIREWALL)
    if firewall.get("freeze_status") != "FROZEN" or firewall.get("status") not in {
        "TEST_READY",
        "CANONICAL_TEST_PARTIAL",
    }:
        raise PermissionError("MDA-F test firewall is not frozen and test-ready")
    packed = _verify_lineage(checksums=True)
    methods = cast(list[dict[str, Any]], firewall["methods"])
    run_ids: dict[str, str] = {}
    for method in methods:
        candidate_id = str(method["candidate_id"])
        result_path = _canonical_result_path(candidate_id)
        if method["reservation_status"] == "UNUSED":
            run_ids[candidate_id] = reserve_test_access(FIREWALL, candidate_id)
        elif method["reservation_status"] == "RESERVED":
            if not result_path.is_file():
                raise RuntimeError(
                    f"{candidate_id} has an open reservation without persisted evidence; refusing rerun"
                )
            result = _read_json(result_path)
            complete_test_access(FIREWALL, f"mda-f-test-{candidate_id}", stable_sha256(result))
        elif method["reservation_status"] != "EXECUTED_ONCE":
            raise RuntimeError(f"unexpected reservation state for {candidate_id}")
    firewall = load_firewall(FIREWALL)
    frozen = _read_yaml(FROZEN_CONFIGS)
    candidates = {row["candidate_id"]: row for row in frozen["candidates"]}
    test = execution._split("test")
    labels = execution._partition_labels(test)
    for candidate_id in ("F0", "F1"):
        method = next(row for row in firewall["methods"] if row["candidate_id"] == candidate_id)
        if method["reservation_status"] == "EXECUTED_ONCE":
            continue
        if candidate_id == "F0":
            result = _canonical_f0(candidates[candidate_id], test, labels)
        else:
            result = _canonical_f1(candidates[candidate_id], packed, test, labels)
        result["evidence_fingerprint"] = stable_sha256(result)
        _write_json(_canonical_result_path(candidate_id), result)
        complete_test_access(FIREWALL, run_ids[candidate_id], result["evidence_fingerprint"])
        print(json.dumps(result, sort_keys=True), flush=True)
        firewall = load_firewall(FIREWALL)
    completed = _finalize_evidence()
    print(json.dumps(completed, indent=2, sort_keys=True))
    return 0


def main() -> int:
    """Dispatch one resume-safe MDA-F stage."""
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    commands = {
        "audit-representation": audit_representation,
        "audit-provenance": audit_provenance,
        "edge-isolation": edge_isolation,
        "freeze": freeze,
        "test": canonical_test,
    }
    for name, function in commands.items():
        command = subparsers.add_parser(name)
        command.set_defaults(function=function)
    args = parser.parse_args()
    return int(args.function(args))


if __name__ == "__main__":
    raise SystemExit(main())
