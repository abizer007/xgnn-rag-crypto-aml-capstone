"""Run MDA-E development, freeze, and exactly-once canonical test stages."""

from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import time
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

# Required by PyTorch for repeatable CUDA matrix multiplication when
# deterministic algorithms are enabled. This must be set before importing torch.
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import joblib
import jsonschema
import numpy as np
import torch
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    fbeta_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from cetra_aml.data.integrity import stable_sha256  # noqa: E402
from cetra_aml.data.local import atomic_write_text, sha256_file  # noqa: E402
from cetra_aml.data.mda_e import SplitAwareFeatureProcessor  # noqa: E402
from cetra_aml.evaluation.mda_e import (  # noqa: E402
    complete_test_access,
    epoch_random_seed,
    freeze_configuration,
    frozen_configuration_id,
    initialize_firewall,
    reserve_test_access,
)
from cetra_aml.models.subgraph import (  # noqa: E402
    EdgeAwareSubgraphClassifier,
    SparseSubgraphClassifier,
)

CONTEXT_MANIFEST = ROOT / "evaluation_registry/mda_e_context_manifest.json"
FIREWALL = ROOT / "evaluation_registry/mda_e_firewall.yaml"
DEVELOPMENT = ROOT / "evaluation_registry/mda_e_development_trials.yaml"
DEVELOPMENT_PROGRESS = ROOT / "evaluation_registry/mda_e_development_progress.yaml"
FROZEN = ROOT / "evaluation_registry/mda_e_frozen_configs.yaml"
CHECKPOINTS = ROOT / "artifacts/mda_e/checkpoints"
CONFIG_PATH = ROOT / "configs/models/mda_e/canonical.yaml"
_VERIFIED_SHARDS: list[Path] | None = None


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _write_yaml(path: Path, value: object) -> None:
    atomic_write_text(path, yaml.safe_dump(value, sort_keys=False, width=110))


def _seed(value: int) -> None:
    random.seed(value)
    np.random.seed(value)
    torch.manual_seed(value)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(value)
    torch.use_deterministic_algorithms(True, warn_only=True)


def _load_config() -> dict[str, Any]:
    return cast(dict[str, Any], yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8")))


def _split(partition: Literal["train", "validation", "test"]) -> np.ndarray[Any, Any]:
    manifest = json.loads(
        (
            ROOT / "data_registry/split_indices/elliptic2/elliptic2_subgraph_random_v1.json"
        ).read_text(encoding="utf-8")
    )
    artifact = ROOT / manifest["indices_artifact"]
    if sha256_file(artifact) != manifest["indices_sha256"]:
        raise ValueError("MDA-E split checksum mismatch")
    with np.load(artifact, allow_pickle=False) as arrays:
        return arrays[partition].astype(np.int64, copy=True)


def _partition_labels(indices: np.ndarray[Any, Any]) -> np.ndarray[Any, Any]:
    """Return labels only for an explicitly authorized partition."""
    with np.load(ROOT / "data/prepared/elliptic2/subgraph_view.npz", allow_pickle=False) as arrays:
        if not bool(arrays["label_known"].all()) or bool(arrays["label_ambiguous"].any()):
            raise ValueError("unknown or ambiguous label entered MDA-E supervision")
        labels = arrays["label"][indices].astype(np.int64, copy=True)
    return labels


def _metrics(labels: np.ndarray[Any, Any], probabilities: np.ndarray[Any, Any]) -> dict[str, Any]:
    prediction = (probabilities >= 0.5).astype(np.int64)
    tn, fp, fn, tp = confusion_matrix(labels, prediction, labels=[0, 1]).ravel()
    prevalence = float(labels.mean())
    specificity = float(tn / max(tn + fp, 1))
    return {
        "positive_prevalence": prevalence,
        "illicit_pr_auc": float(average_precision_score(labels, probabilities)),
        "pr_lift_over_prevalence": float(
            average_precision_score(labels, probabilities) / prevalence
        ),
        "roc_auc": float(roc_auc_score(labels, probabilities)),
        "precision": float(precision_score(labels, prediction, zero_division=0)),
        "recall": float(recall_score(labels, prediction, zero_division=0)),
        "illicit_f1": float(f1_score(labels, prediction, zero_division=0)),
        "f2": float(fbeta_score(labels, prediction, beta=2, zero_division=0)),
        "mcc": float(matthews_corrcoef(labels, prediction)),
        "balanced_accuracy": float(balanced_accuracy_score(labels, prediction)),
        "specificity": specificity,
        "confusion_matrix": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)},
        "positive_prediction_count": int(prediction.sum()),
        "actual_positive_count": int(labels.sum()),
        "score_summary": {
            "minimum": float(probabilities.min()),
            "mean": float(probabilities.mean()),
            "median": float(np.median(probabilities)),
            "maximum": float(probabilities.max()),
        },
    }


def _shards() -> list[Path]:
    global _VERIFIED_SHARDS
    if _VERIFIED_SHARDS is not None:
        return list(_VERIFIED_SHARDS)
    manifest = json.loads(CONTEXT_MANIFEST.read_text(encoding="utf-8"))
    paths = [ROOT / row["path"] for row in manifest["shards"]]
    for path, row in zip(paths, manifest["shards"], strict=True):
        if sha256_file(path) != row["sha256"]:
            raise ValueError(f"context shard checksum mismatch: {path.name}")
    _VERIFIED_SHARDS = paths
    return list(paths)


def _fit_stream_stats(train: np.ndarray[Any, Any]) -> dict[str, np.ndarray[Any, Any]]:
    membership = np.zeros(121810, dtype=np.bool_)
    membership[train] = True
    stats: dict[str, dict[str, np.ndarray[Any, Any]]] = {}
    for key, width in (("node", 43), ("edge", 95)):
        stats[key] = {
            "count": np.zeros(width, dtype=np.int64),
            "missing": np.zeros(width, dtype=np.int64),
            "sum": np.zeros(width, dtype=np.float64),
            "square": np.zeros(width, dtype=np.float64),
        }
    for path in _shards():
        with np.load(path, allow_pickle=False) as shard:
            component_mask = membership[shard["component_index"]]
            for prefix in ("node", "edge"):
                offsets = shard[f"{prefix}_offsets"]
                row_mask = np.zeros(shard[f"{prefix}_features"].shape[0], dtype=np.bool_)
                for local in np.flatnonzero(component_mask):
                    row_mask[offsets[local] : offsets[local + 1]] = True
                values = shard[f"{prefix}_features"][row_mask].astype(np.float64)
                finite = np.isfinite(values)
                stats[prefix]["count"] += finite.sum(0)
                stats[prefix]["missing"] += (~finite).sum(0)
                safe = np.where(finite, values, 0.0)
                stats[prefix]["sum"] += safe.sum(0)
                stats[prefix]["square"] += np.square(safe).sum(0)
    result: dict[str, np.ndarray[Any, Any]] = {}
    for prefix in ("node", "edge"):
        count = stats[prefix]["count"]
        mean = np.divide(
            stats[prefix]["sum"], count, out=np.zeros_like(stats[prefix]["sum"]), where=count > 0
        )
        variance = np.divide(
            stats[prefix]["square"], count, out=np.zeros_like(mean), where=count > 0
        ) - np.square(mean)
        scale = np.sqrt(np.maximum(variance, 0.0))
        keep = (count > 0) & (scale > 0)
        if not bool(keep.any()):
            raise ValueError(f"no train-variable {prefix} feature remains")
        result[f"{prefix}_mean"] = mean
        result[f"{prefix}_scale"] = scale
        result[f"{prefix}_keep"] = keep
        result[f"{prefix}_missing_keep"] = keep & (stats[prefix]["missing"] > 0)
    return result


def _transform(
    values: np.ndarray[Any, Any], prefix: str, stats: dict[str, np.ndarray[Any, Any]]
) -> np.ndarray[Any, Any]:
    mean = stats[f"{prefix}_mean"]
    scale = stats[f"{prefix}_scale"]
    keep = stats[f"{prefix}_keep"]
    missing = ~np.isfinite(values)
    imputed = np.where(missing, mean, values)
    scaled = ((imputed[:, keep] - mean[keep]) / scale[keep]).astype(np.float32)
    missing_keep = stats[f"{prefix}_missing_keep"]
    if not bool(missing_keep.any()):
        return scaled
    return np.concatenate((scaled, missing[:, missing_keep].astype(np.float32)), 1)


def _batches(
    partition: np.ndarray[Any, Any],
    stats: dict[str, np.ndarray[Any, Any]],
    *,
    batch_size: int,
    seed: int,
    epoch: int,
    control: Literal["real", "none", "shuffled"],
    partition_labels: np.ndarray[Any, Any] | None = None,
) -> Iterator[dict[str, torch.Tensor]]:
    membership = np.zeros(121810, dtype=np.bool_)
    membership[partition] = True
    label_lookup = np.zeros(121810, dtype=np.float32)
    if partition_labels is not None:
        if partition_labels.shape[0] != partition.shape[0]:
            raise ValueError("partition label alignment mismatch")
        label_lookup[partition] = partition_labels
    paths = _shards()
    rng = np.random.default_rng(epoch_random_seed(seed, epoch))
    if epoch >= 0:
        paths = [paths[index] for index in rng.permutation(len(paths))]
    for path in paths:
        with np.load(path, allow_pickle=False) as shard:
            locals_ = np.flatnonzero(membership[shard["component_index"]])
            if epoch >= 0 and locals_.size > 1:
                locals_ = locals_[rng.permutation(locals_.size)]
            for start in range(0, locals_.size, batch_size):
                selected = locals_[start : start + batch_size]
                nodes: list[np.ndarray[Any, Any]] = []
                edges: list[np.ndarray[Any, Any]] = []
                edge_features: list[np.ndarray[Any, Any]] = []
                batches: list[np.ndarray[Any, Any]] = []
                core_masks: list[np.ndarray[Any, Any]] = []
                targets: list[int] = []
                node_base = 0
                for batch_index, local in enumerate(selected.tolist()):
                    ns, ne = shard["node_offsets"][local : local + 2]
                    es, ee = shard["edge_offsets"][local : local + 2]
                    node_values = shard["node_features"][ns:ne]
                    edge_values = shard["edge_features"][es:ee]
                    edge_index = shard["edge_index"][:, es:ee].astype(np.int64, copy=True)
                    if control == "none":
                        edge_index[1] = edge_index[0]
                    elif control == "shuffled" and edge_index.shape[1] > 1:
                        component_index = int(shard["component_index"][local])
                        graph_rng = np.random.default_rng(
                            (seed * 1_000_003 + component_index * 97_409) % (2**63 - 1)
                        )
                        edge_index[1] = edge_index[1, graph_rng.permutation(edge_index.shape[1])]
                    edges.append(edge_index + node_base)
                    edge_features.append(edge_values)
                    nodes.append(node_values)
                    batches.append(np.full(node_values.shape[0], batch_index, dtype=np.int64))
                    core_masks.append(shard["core_mask"][ns:ne])
                    targets.append(int(label_lookup[int(shard["component_index"][local])]))
                    node_base += node_values.shape[0]
                yield {
                    "component_ids": torch.from_numpy(
                        shard["component_index"][selected].astype(np.int64, copy=True)
                    ),
                    "nodes": torch.from_numpy(_transform(np.concatenate(nodes), "node", stats)),
                    "edges": torch.from_numpy(np.concatenate(edges, axis=1)),
                    "edge_features": torch.from_numpy(
                        _transform(np.concatenate(edge_features), "edge", stats)
                    )
                    if edge_features and sum(value.shape[0] for value in edge_features)
                    else torch.empty(
                        (
                            0,
                            int(stats["edge_keep"].sum()) + int(stats["edge_missing_keep"].sum()),
                        ),
                        dtype=torch.float32,
                    ),
                    "batch": torch.from_numpy(np.concatenate(batches)),
                    "core_mask": torch.from_numpy(np.concatenate(core_masks)),
                    "labels": torch.tensor(targets, dtype=torch.float32),
                }


def _model(
    role: str, stats: dict[str, np.ndarray[Any, Any]], config: dict[str, Any]
) -> torch.nn.Module:
    node_dim = int(stats["node_keep"].sum()) + int(stats["node_missing_keep"].sum())
    if role == "node_only":
        values = config["models"]["node_graphsage"]
        return SparseSubgraphClassifier(
            "graphsage",
            node_dim,
            values["hidden_dim"],
            layers=values["layers"],
            dropout=values["dropout"],
        )
    values = config["models"]["node_edge_graphsage"]
    edge_dim = int(stats["edge_keep"].sum()) + int(stats["edge_missing_keep"].sum())
    return EdgeAwareSubgraphClassifier(
        node_dim, edge_dim, values["hidden_dim"], layers=values["layers"], dropout=values["dropout"]
    )


def _train_graph(
    role: str,
    control: Literal["real", "none", "shuffled"],
    seed: int,
    train: np.ndarray[Any, Any],
    validation: np.ndarray[Any, Any],
    stats: dict[str, np.ndarray[Any, Any]],
    config: dict[str, Any],
) -> tuple[torch.nn.Module, dict[str, Any], float]:
    _seed(seed)
    if not torch.cuda.is_available():
        raise RuntimeError("MDA-E neural trials require CUDA; CPU fallback is prohibited")
    device = torch.device("cuda:0")
    torch.cuda.reset_peak_memory_stats()
    model = _model(role, stats, config).to(device)
    values = config["models"]["node_graphsage" if role == "node_only" else "node_edge_graphsage"]
    optimizer = torch.optim.Adam(model.parameters(), lr=values["learning_rate"])
    train_labels = _partition_labels(train)
    positive_weight = torch.tensor(
        [(train_labels == 0).sum() / max((train_labels == 1).sum(), 1)],
        device=device,
        dtype=torch.float32,
    )
    loss_function = torch.nn.BCEWithLogitsLoss(pos_weight=positive_weight)
    started = time.perf_counter()
    for epoch in range(values["epochs"]):
        model.train()
        for batch in _batches(
            train,
            stats,
            batch_size=values["batch_size"],
            seed=seed,
            epoch=epoch,
            control=control,
            partition_labels=train_labels,
        ):
            optimizer.zero_grad(set_to_none=True)
            nodes = batch["nodes"].to(device)
            edges = batch["edges"].to(device)
            graph_batch = batch["batch"].to(device)
            if role == "node_only":
                logits, _ = model(
                    nodes,
                    edges,
                    graph_batch,
                    torch.zeros_like(graph_batch),
                    int(batch["labels"].numel()),
                )
            else:
                logits, _ = model(
                    nodes,
                    edges,
                    batch["edge_features"].to(device),
                    graph_batch,
                    int(batch["labels"].numel()),
                )
            loss = loss_function(logits, batch["labels"].to(device))
            loss.backward()
            optimizer.step()
    seconds = time.perf_counter() - started
    probabilities = _predict_graph(
        model, role, control, seed, validation, stats, values["batch_size"], device
    )
    metrics = _metrics(_partition_labels(np.sort(validation)), probabilities)
    metrics["resource_profile"] = {
        "peak_vram_bytes": int(torch.cuda.max_memory_allocated())
        if torch.cuda.is_available()
        else 0,
        "peak_rss": "NOT_MEASURED_PORTABLY",
        "device": str(device),
    }
    return model, metrics, seconds


def _predict_graph(
    model: torch.nn.Module,
    role: str,
    control: Literal["real", "none", "shuffled"],
    seed: int,
    partition: np.ndarray[Any, Any],
    stats: dict[str, np.ndarray[Any, Any]],
    batch_size: int,
    device: torch.device,
) -> np.ndarray[Any, Any]:
    model.eval()
    values: list[np.ndarray[Any, Any]] = []
    with torch.no_grad():
        for batch in _batches(
            partition, stats, batch_size=batch_size, seed=seed, epoch=-1, control=control
        ):
            nodes = batch["nodes"].to(device)
            edges = batch["edges"].to(device)
            graph_batch = batch["batch"].to(device)
            if role == "node_only":
                logits, _ = model(
                    nodes,
                    edges,
                    graph_batch,
                    torch.zeros_like(graph_batch),
                    int(batch["labels"].numel()),
                )
            else:
                logits, _ = model(
                    nodes,
                    edges,
                    batch["edge_features"].to(device),
                    graph_batch,
                    int(batch["labels"].numel()),
                )
            values.append(torch.sigmoid(logits).cpu().numpy())
    return np.concatenate(values).astype(np.float64)


def _checkpoint(
    role: str,
    control: str,
    seed: int,
    model: torch.nn.Module,
    stats: dict[str, np.ndarray[Any, Any]],
    config: dict[str, Any],
) -> dict[str, Any]:
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    path = CHECKPOINTS / f"{role}-{control}-s{seed}.pt"
    torch.save({"state_dict": model.state_dict(), "stats": stats, "config": config}, path)
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha256_file(path)}


def _resumable_graph_trials() -> dict[tuple[str, str, int], dict[str, Any]]:
    """Load only test-free graph trials written by an earlier interrupted run."""
    rows: list[dict[str, Any]] = []
    if DEVELOPMENT_PROGRESS.is_file():
        payload = cast(
            dict[str, Any], yaml.safe_load(DEVELOPMENT_PROGRESS.read_text(encoding="utf-8"))
        )
        rows.extend(cast(list[dict[str, Any]], payload.get("trials", [])))
    legacy_log = ROOT / "artifacts/mda_e_execute.out.log"
    if legacy_log.is_file():
        for line in legacy_log.read_text(encoding="utf-8").splitlines():
            if line.strip():
                value = json.loads(line)
                if isinstance(value, dict):
                    rows.append(cast(dict[str, Any], value))
    result: dict[tuple[str, str, int], dict[str, Any]] = {}
    for row in rows:
        if row.get("role") == "feature_only":
            continue
        if row.get("test_accessed") is not False or "validation_metrics" not in row:
            raise ValueError("development resume record is not test-free validation evidence")
        key = (str(row["role"]), str(row.get("control", "real")), int(row["seed"]))
        result[key] = row
    return result


def run(_: argparse.Namespace) -> int:
    """Reject the superseded all-in-one path that did not gate freeze before test."""
    raise RuntimeError(
        "the legacy all-in-one MDA-E runner is disabled; use complete_mda_e.py so CUDA, "
        "parity, the three-seed rule, freeze, and test access fail closed"
    )
    # The historical implementation below is retained for evidence traceability only.
    config = _load_config()
    train = _split("train")
    validation = _split("validation")
    train_labels = _partition_labels(train)
    validation_labels = _partition_labels(validation)
    summary_manifest = json.loads(CONTEXT_MANIFEST.read_text(encoding="utf-8"))["summary"]
    summary_path = ROOT / summary_manifest["path"]
    if sha256_file(summary_path) != summary_manifest["sha256"]:
        raise ValueError("feature-only summary checksum mismatch")
    summary = np.load(summary_path, allow_pickle=False)
    train_has_missing = bool((~np.isfinite(summary[train])).any())
    processor = SplitAwareFeatureProcessor.fit(
        summary, train, add_missing_indicators=train_has_missing
    )
    train_features = processor.transform(summary[train])
    validation_features = processor.transform(summary[validation])
    hgb_config = config["models"]["feature_only_hgb"]
    hgb = HistGradientBoostingClassifier(**hgb_config, random_state=42, class_weight="balanced")
    started = time.perf_counter()
    hgb.fit(train_features, train_labels)
    hgb_seconds = time.perf_counter() - started
    development: list[dict[str, Any]] = [
        {
            "role": "feature_only",
            "seed": 42,
            "test_accessed": False,
            "validation_metrics": _metrics(
                validation_labels, hgb.predict_proba(validation_features)[:, 1]
            ),
            "training_seconds": hgb_seconds,
            "preprocessing": processor.audit(),
        }
    ]
    CHECKPOINTS.mkdir(parents=True, exist_ok=True)
    hgb_path = CHECKPOINTS / "feature_only-hgb.joblib"
    joblib.dump({"model": hgb, "processor": processor}, hgb_path)
    artifacts: dict[str, Any] = {
        "feature_only": {
            "path": hgb_path.relative_to(ROOT).as_posix(),
            "sha256": sha256_file(hgb_path),
        }
    }
    stats = _fit_stream_stats(train)
    preprocessing_payload = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_E",
        "fit_partition": "train_only",
        "validation_or_test_statistics_used": False,
        "summary_processor": processor.audit(),
        "node": {
            "means": stats["node_mean"].tolist(),
            "scales": stats["node_scale"].tolist(),
            "keep": stats["node_keep"].tolist(),
            "missing_indicator_keep": stats["node_missing_keep"].tolist(),
            "feature_order": [f"feat#{index}" for index in range(1, 44)],
        },
        "edge": {
            "means": stats["edge_mean"].tolist(),
            "scales": stats["edge_scale"].tolist(),
            "keep": stats["edge_keep"].tolist(),
            "missing_indicator_keep": stats["edge_missing_keep"].tolist(),
            "feature_order": [f"feat#{index}" for index in range(1, 96)],
        },
    }
    preprocessing_payload["fingerprint"] = stable_sha256(preprocessing_payload)
    _write_json(ROOT / "evaluation_registry/mda_e_preprocessing.json", preprocessing_payload)
    feature_registry = cast(
        dict[str, Any],
        yaml.safe_load(
            (ROOT / "evaluation_registry/mda_e_elliptic2_feature_registry.yaml").read_text(
                encoding="utf-8"
            )
        ),
    )
    for section, prefix in (("node_fields", "node"), ("edge_fields", "edge")):
        for row, keep in zip(
            feature_registry[section], stats[f"{prefix}_keep"].tolist(), strict=True
        ):
            if not keep:
                row["model_eligible"] = False
                row["exclusion_reason"] = "TRAIN_CONSTANT"
                row["preprocessing_policy"] = "EXCLUDED_AFTER_TRAIN_ONLY_FIT"
    _write_yaml(
        ROOT / "evaluation_registry/mda_e_elliptic2_feature_registry.yaml",
        feature_registry,
    )
    graph_specs: list[tuple[str, Literal["real", "none", "shuffled"]]] = [
        ("node_only", "real"),
        ("node_edge", "real"),
        ("node_edge", "none"),
        ("node_edge", "shuffled"),
    ]
    resumable = _resumable_graph_trials()
    for role, control in graph_specs:
        role_seeds = config["seeds"] if role == "node_edge" else [config["canonical_test_seed"]]
        for seed in role_seeds:
            key = (role, control, int(seed))
            if key in resumable:
                record = resumable[key]
                model = None
            else:
                model, metrics, seconds = _train_graph(
                    role, control, seed, train, validation, stats, config
                )
                record = {
                    "role": role,
                    "control": control,
                    "seed": seed,
                    "test_accessed": False,
                    "validation_metrics": metrics,
                    "training_seconds": seconds,
                }
            development.append(record)
            print(json.dumps(record, sort_keys=True), flush=True)
            if seed == config["canonical_test_seed"]:
                checkpoint_path = CHECKPOINTS / f"{role}-{control}-s{seed}.pt"
                if model is None:
                    if not checkpoint_path.is_file():
                        raise FileNotFoundError(
                            f"resumed canonical trial lacks checkpoint: {checkpoint_path}"
                        )
                    artifacts[f"{role}_{control}"] = {
                        "path": checkpoint_path.relative_to(ROOT).as_posix(),
                        "sha256": sha256_file(checkpoint_path),
                    }
                else:
                    artifacts[f"{role}_{control}"] = _checkpoint(
                        role, control, seed, model, stats, config
                    )
            _write_yaml(
                DEVELOPMENT_PROGRESS,
                {
                    "schema_version": "1.0.0",
                    "sprint_id": "MDA_E",
                    "partition": "validation_only",
                    "test_accessed": False,
                    "trials": development,
                },
            )
    _write_yaml(
        DEVELOPMENT,
        {
            "schema_version": "1.0.0",
            "sprint_id": "MDA_E",
            "partition": "validation_only",
            "test_accessed": False,
            "trials": development,
        },
    )
    candidates = [
        {
            "role": "feature_only",
            "model": "histogram_gradient_boosting",
            "seed": 42,
            "feature_view": "core_native_node_edge_summaries",
            "config": hgb_config,
        },
        *[
            {
                "role": role,
                "model": "graphsage" if role == "node_only" else "edge_aware_graphsage",
                "control": control,
                "seed": config["canonical_test_seed"],
                "feature_view": "node_native" if role == "node_only" else "node_edge_native",
                "context": config["context"],
                "config": config["models"][
                    "node_graphsage" if role == "node_only" else "node_edge_graphsage"
                ],
            }
            for role, control in graph_specs
        ],
    ]
    initialize_firewall(FIREWALL, candidates)
    frozen_rows = []
    for candidate in candidates:
        configuration_id = frozen_configuration_id(candidate)
        method = freeze_configuration(FIREWALL, configuration_id)
        artifact_key = (
            "feature_only"
            if candidate["role"] == "feature_only"
            else f"{candidate['role']}_{candidate['control']}"
        )
        frozen_rows.append(
            {
                "configuration_id": configuration_id,
                "configuration_fingerprint": method["configuration_fingerprint"],
                "configuration": candidate,
                "artifact": artifacts[artifact_key],
                "selection_metric": "validation_illicit_pr_auc",
                "test_accessed_before_freeze": False,
            }
        )
    _write_yaml(
        FROZEN,
        {
            "schema_version": "1.0.0",
            "sprint_id": "MDA_E",
            "decision_rule": config["decision_rule"],
            "configurations": frozen_rows,
        },
    )

    test = _split("test")
    test_labels = _partition_labels(test)
    results: list[dict[str, Any]] = []
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dataset_manifest = json.loads(
        (ROOT / "data/prepared/elliptic2/manifest.json").read_text(encoding="utf-8")
    )
    split_manifest = json.loads(
        (
            ROOT / "data_registry/split_indices/elliptic2/elliptic2_subgraph_random_v1.json"
        ).read_text(encoding="utf-8")
    )
    experiment_schema = json.loads(
        (ROOT / "src/cetra_aml/schemas/experiment_result.schema.json").read_text(encoding="utf-8")
    )
    experiment_dir = ROOT / "experiments/registry/mda_e"
    experiment_dir.mkdir(parents=True, exist_ok=True)
    for frozen in frozen_rows:
        candidate = frozen["configuration"]
        run_id = reserve_test_access(FIREWALL, frozen["configuration_id"])
        started_at = datetime.now(UTC).isoformat()
        started = time.perf_counter()
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
        if candidate["role"] == "feature_only":
            loaded = joblib.load(ROOT / frozen["artifact"]["path"])
            probabilities = loaded["model"].predict_proba(
                loaded["processor"].transform(summary[test])
            )[:, 1]
            role = "feature_only"
            control = "none"
        else:
            checkpoint = torch.load(
                ROOT / frozen["artifact"]["path"], map_location=device, weights_only=False
            )
            model = _model(candidate["role"], checkpoint["stats"], checkpoint["config"]).to(device)
            model.load_state_dict(checkpoint["state_dict"])
            role = candidate["role"]
            control = candidate["control"]
            batch_size = config["models"][
                "node_graphsage" if role == "node_only" else "node_edge_graphsage"
            ]["batch_size"]
            probabilities = _predict_graph(
                model,
                role,
                control,
                candidate["seed"],
                test,
                checkpoint["stats"],
                batch_size,
                device,
            )
        metric_labels = test_labels if role == "feature_only" else _partition_labels(np.sort(test))
        record = {
            "configuration_id": frozen["configuration_id"],
            "role": role,
            "control": control,
            "partition": "test",
            "metrics": _metrics(metric_labels, probabilities),
            "inference_seconds": time.perf_counter() - started,
            "run_id": run_id,
        }
        fingerprint = stable_sha256(record)
        experiment = {
            "schema_version": "1.0.0",
            "experiment_id": run_id,
            "hypothesis": "HME.1" if role == "feature_only" else "HME.2-HME.5",
            "changed_variable": f"feature_view={role};topology_control={control}",
            "expected_observation": "positive-class PR-AUC comparison under the frozen MDA-E decision rule",
            "stopping_rule": "one canonical test access after the frozen training budget",
            "git_commit": git_commit,
            "configuration_checksum": sha256_file(CONFIG_PATH),
            "dataset_checksum": dataset_manifest["artifact_sha256"],
            "split_identifier": config["split_id"],
            "feature_manifest_identifier": json.loads(CONTEXT_MANIFEST.read_text(encoding="utf-8"))[
                "fingerprint"
            ],
            "seed": int(candidate["seed"]),
            "model": str(candidate["model"]),
            "loss": "weighted_binary_cross_entropy"
            if role != "feature_only"
            else "histogram_gradient_boosting_log_loss",
            "imbalance_strategy": "positive_class_weight"
            if role != "feature_only"
            else "balanced_class_weight",
            "calibration_method": "NONE_PROHIBITED_MDA_E",
            "hardware": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU",
            "software_environment": f"python={sys.version.split()[0]};torch={torch.__version__}",
            "start_time": started_at,
            "elapsed_time": record["inference_seconds"],
            "peak_ram": -1.0,
            "peak_vram": float(torch.cuda.max_memory_allocated())
            if torch.cuda.is_available()
            else 0.0,
            "checkpoint_path": frozen["artifact"]["path"],
            "predictions_path": "NOT_EXPORTED_COMPACT_METRICS_ONLY",
            "explanations_path": "NOT_APPLICABLE_MDA_E",
            "retrieval_outputs_path": "NOT_APPLICABLE_MDA_E",
            "metrics": record["metrics"],
            "failure_status": "SUCCEEDED",
        }
        jsonschema.Draft202012Validator(experiment_schema).validate(experiment)
        _write_json(experiment_dir / f"{run_id}.json", experiment)
        complete_test_access(FIREWALL, run_id, fingerprint)
        results.append(record)
        print(json.dumps(record, sort_keys=True), flush=True)
    prevalence = float(test_labels.mean())
    results.insert(
        0,
        {
            "configuration_id": "prevalence",
            "role": "prevalence",
            "control": "none",
            "partition": "test",
            "metrics": {
                "positive_prevalence": prevalence,
                "illicit_pr_auc": prevalence,
                "pr_lift_over_prevalence": 1.0,
            },
        },
    )
    _write_json(
        ROOT / "evaluation_registry/mda_e_evidence.json",
        {
            "schema_version": "1.0.0",
            "sprint_id": "MDA_E",
            "status": "COMPLETE",
            "test_accessed": True,
            "results": results,
            "environment": {
                "device": str(device),
                "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                "python_pid": os.getpid(),
            },
            "context_fingerprint": json.loads(CONTEXT_MANIFEST.read_text(encoding="utf-8"))[
                "fingerprint"
            ],
            "git_commit": git_commit,
            "configuration_checksum": sha256_file(CONFIG_PATH),
            "dataset_checksum": dataset_manifest["artifact_sha256"],
            "split_identifier": config["split_id"],
            "split_checksum": split_manifest["indices_sha256"],
            "limitations": [
                "Native feature semantics remain SEMANTICS_UNVERIFIED.",
                "Canonical test evidence is single-seed; development stability uses three seeds.",
            ],
        },
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["run"])
    return run(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
