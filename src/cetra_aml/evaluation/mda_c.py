"""Forward-only MDA-C development for feature-anchored graph-utility fusion."""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.drift import DriftReference
from cetra_aml.evaluation.graph_utility import GraphControl, controlled_edges, graph_utility_delta
from cetra_aml.evaluation.mda_b import _fit_transform, load_transaction_data
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.models.cetra_guard import CETRAGuard, build_reliability_vector, guard_loss
from cetra_aml.models.portability import PortableTransactionModel, build_causal_context
from cetra_aml.utils.compute import (
    ComputeMetadata,
    SynchronizedTimer,
    memory_telemetry,
    recover_from_cuda_oom,
    reset_memory_telemetry,
    resolve_device,
    seed_torch,
)

FloatArray = npt.NDArray[np.float64]
Float32Array = npt.NDArray[np.float32]
IntArray = npt.NDArray[np.int64]
Variant = Literal[
    "feature",
    "temporal",
    "naive_fusion",
    "static_gate",
    "reliability_gate",
    "cetra_guard",
]

SPRINT_ID = "MULTI_DATASET_ACTIVATION_C"
CONFIG_PATH = Path("configs/models/mda_c/canonical.yaml")
FOLDS_PATH = Path("evaluation_registry/mda_c_folds.yaml")
EVIDENCE_PATH = Path("evaluation_registry/mda_c_evidence.json")
VARIANTS: tuple[Variant, ...] = (
    "feature",
    "temporal",
    "naive_fusion",
    "static_gate",
    "reliability_gate",
    "cetra_guard",
)


@dataclass(frozen=True, slots=True)
class ForwardBlock:
    """One expert cross-fitting block with strictly earlier training steps."""

    train_end: int
    predict_start: int
    predict_end: int


@dataclass(slots=True)
class BlockEvidence:
    """OOF expert evidence and label-free reliability inputs for one block."""

    block: ForwardBlock
    target_ids: npt.NDArray[np.uint64]
    labels: IntArray
    feature_logit: FloatArray
    temporal_logit: FloatArray
    reliability: FloatArray
    feature_seconds: float
    temporal_train_seconds: float
    temporal_inference_seconds: float
    temporal_peak_allocated_mib: float
    temporal_peak_reserved_mib: float
    feature_fingerprint: str
    temporal_fingerprint: str
    prediction_checksum: str
    graph_provenance: dict[str, object]


def _root(root: Path | None = None) -> Path:
    return root if root is not None else project_root()


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected mapping in {path}")
    return cast(dict[str, Any], value)


def load_mda_c_config(root: Path | None = None) -> dict[str, Any]:
    """Load the bounded, predeclared MDA-C development contract."""
    return _read_yaml(_root(root) / CONFIG_PATH)


def forward_blocks() -> tuple[ForwardBlock, ...]:
    """Return the immutable OOF bootstrap and four future development folds."""
    return (
        ForwardBlock(11, 12, 17),
        ForwardBlock(17, 18, 23),
        ForwardBlock(23, 24, 29),
        ForwardBlock(29, 30, 35),
        ForwardBlock(35, 36, 41),
    )


def _known_indices(labels: npt.NDArray[np.int8], mask: npt.NDArray[np.bool_]) -> IntArray:
    return np.flatnonzero(mask & np.isin(labels, [0, 1])).astype(np.int64)


def _safe_logit(probability: FloatArray) -> FloatArray:
    value = np.clip(probability, 1e-6, 1.0 - 1e-6)
    return np.log(value / (1.0 - value)).astype(np.float64)


def _checksum_arrays(*values: npt.NDArray[Any]) -> str:
    digest = hashlib.sha256()
    for value in values:
        digest.update(np.ascontiguousarray(value).tobytes())
    return digest.hexdigest()


def _feature_predictions(
    native: Float32Array,
    labels: npt.NDArray[np.int8],
    train_indices: IntArray,
    target_indices: IntArray,
    config: dict[str, Any],
    seed: int,
) -> tuple[FloatArray, float, str]:
    feature = cast(dict[str, Any], config["feature_expert"])
    estimator = HistGradientBoostingClassifier(
        learning_rate=float(feature["learning_rate"]),
        max_iter=int(feature["max_iter"]),
        max_leaf_nodes=int(feature["max_leaf_nodes"]),
        random_state=seed,
    )
    started = time.perf_counter()
    estimator.fit(native[train_indices].astype(np.float64), labels[train_indices].astype(np.int64))
    probability = estimator.predict_proba(native[target_indices].astype(np.float64))[:, 1]
    seconds = time.perf_counter() - started
    fingerprint = stable_sha256(
        {
            "family": "histogram_gradient_boosting",
            "config": feature,
            "train_indices_checksum": _checksum_arrays(train_indices),
            "seed": seed,
        }
    )
    return _safe_logit(probability.astype(np.float64)), seconds, fingerprint


def _temporal_predictions(
    native: Float32Array,
    temporal: Float32Array,
    structural: Float32Array,
    motif: Float32Array,
    labels: npt.NDArray[np.int8],
    train_indices: IntArray,
    target_indices: IntArray,
    config: dict[str, Any],
    seed: int,
    device: torch.device,
    graph_checksum: str,
    *,
    smoke: bool,
) -> tuple[FloatArray, float, float, dict[str, float], str]:
    temporal_config = cast(dict[str, Any], config["temporal_expert"])
    seed_torch(seed, device)
    model = PortableTransactionModel(
        int(native.shape[1]),
        int(temporal.shape[1]),
        int(structural.shape[1]),
        int(motif.shape[1]),
        latent_dim=int(temporal_config["hidden_dim"]),
        available_channels=("temporal",),
        dropout=float(temporal_config["dropout"]),
    ).to(device)
    native_tensor = torch.from_numpy(native).to(device)
    temporal_tensor = torch.from_numpy(temporal).to(device)
    structural_tensor = torch.from_numpy(structural).to(device)
    motif_tensor = torch.from_numpy(motif).to(device)
    train_rows = torch.from_numpy(train_indices).to(device)
    target_rows = torch.from_numpy(target_indices).to(device)
    targets = torch.from_numpy(labels.astype(np.float32)).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(temporal_config["learning_rate"]),
        weight_decay=float(temporal_config["weight_decay"]),
    )
    epochs = int(temporal_config["smoke_epochs"] if smoke else temporal_config["maximum_epochs"])
    reset_memory_telemetry(device)
    with SynchronizedTimer(device) as training_timer:
        for _ in range(epochs):
            model.train()
            optimizer.zero_grad(set_to_none=True)
            logits, _, _ = model(native_tensor, temporal_tensor, structural_tensor, motif_tensor)
            loss = torch.nn.functional.binary_cross_entropy_with_logits(
                logits[train_rows], targets[train_rows]
            )
            if not torch.isfinite(loss):
                raise FloatingPointError("temporal expert produced non-finite loss")
            loss.backward()  # type: ignore[no-untyped-call]
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
    model.eval()
    with SynchronizedTimer(device) as inference_timer, torch.no_grad():
        logits, _, _ = model(native_tensor, temporal_tensor, structural_tensor, motif_tensor)
        selected = logits[target_rows].detach().cpu().numpy().astype(np.float64)
    memory = memory_telemetry(device)
    fingerprint = stable_sha256(
        {
            "family": "mda_b_temporal_gnn",
            "config": temporal_config,
            "train_indices_checksum": _checksum_arrays(train_indices),
            "graph_checksum": graph_checksum,
            "seed": seed,
            "epochs": epochs,
        }
    )
    del model, optimizer, native_tensor, temporal_tensor, structural_tensor, motif_tensor, targets
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return (
        selected,
        training_timer.seconds,
        inference_timer.seconds,
        memory.as_dict(),
        fingerprint,
    )


def _block_evidence(
    block: ForwardBlock,
    control: GraphControl,
    config: dict[str, Any],
    compute: tuple[torch.device, ComputeMetadata],
    *,
    smoke: bool,
    root: Path,
) -> BlockEvidence:
    data = load_transaction_data("elliptic", root)
    if int(data.time_step.max()) < 41:
        raise ValueError("Elliptic data does not cover the registered MDA-C development window")
    train_indices = _known_indices(data.labels, data.time_step <= block.train_end)
    target_indices = _known_indices(
        data.labels,
        (data.time_step >= block.predict_start) & (data.time_step <= block.predict_end),
    )
    native, preprocessing = _fit_transform(data.local_features, train_indices)
    edges, graph_provenance = controlled_edges(
        data.edge_index, data.time_step, control, seed=int(config["seed"])
    )
    context = build_causal_context(native, data.time_step, edges, strict_temporal=True)
    feature_logit, feature_seconds, feature_fingerprint = _feature_predictions(
        native, data.labels, train_indices, target_indices, config, int(config["seed"])
    )
    device, _ = compute
    temporal_result = _temporal_predictions(
        native,
        context.temporal,
        context.structural,
        context.motif,
        data.labels,
        train_indices,
        target_indices,
        config,
        int(config["seed"]),
        device,
        str(graph_provenance["checksum"]),
        smoke=smoke,
    )
    temporal_logit, temporal_train, temporal_inference, memory, temporal_fingerprint = (
        temporal_result
    )
    support = context.structural[:, [0, 1, 4]].astype(np.float64)
    feature_reference = DriftReference.fit(data.local_features[train_indices].astype(np.float64))
    structural_reference = DriftReference.fit(support[train_indices])
    feature_drift = feature_reference.score(data.local_features[target_indices].astype(np.float64))
    structural_drift = structural_reference.score(support[target_indices])
    reliability = (
        build_reliability_vector(
            torch.from_numpy(feature_logit),
            torch.from_numpy(temporal_logit),
            torch.from_numpy(support[target_indices]),
            torch.from_numpy(feature_drift),
            torch.from_numpy(structural_drift),
            torch.from_numpy(data.time_step[target_indices].astype(np.float64) / 49.0),
        )
        .numpy()
        .astype(np.float64)
    )
    prediction_checksum = _checksum_arrays(feature_logit, temporal_logit, reliability)
    graph_provenance["preprocessing_fingerprint"] = stable_sha256(preprocessing)
    graph_provenance["maximum_visible_timestep"] = block.predict_end
    graph_provenance["steps_42_49_used"] = False
    return BlockEvidence(
        block,
        data.transaction_ids[target_indices],
        data.labels[target_indices].astype(np.int64),
        feature_logit,
        temporal_logit,
        reliability,
        feature_seconds,
        temporal_train,
        temporal_inference,
        float(memory["peak_allocated_mib"]),
        float(memory["peak_reserved_mib"]),
        feature_fingerprint,
        temporal_fingerprint,
        prediction_checksum,
        graph_provenance,
    )


def _standardize_reliability(
    train: FloatArray, future: FloatArray
) -> tuple[FloatArray, FloatArray, str]:
    mean = train.mean(axis=0)
    scale = train.std(axis=0)
    scale = np.where(scale > 1e-12, scale, 1.0)
    return (
        ((train - mean) / scale).astype(np.float64),
        ((future - mean) / scale).astype(np.float64),
        stable_sha256({"mean": mean.tolist(), "scale": scale.tolist()}),
    )


def _train_gate(
    train_blocks: list[BlockEvidence],
    future: BlockEvidence,
    reliability_columns: slice | None,
    candidate: dict[str, Any],
    config: dict[str, Any],
    compute: tuple[torch.device, ComputeMetadata],
    *,
    smoke: bool,
    seed_offset: int,
) -> dict[str, Any]:
    feature_train = np.concatenate([item.feature_logit for item in train_blocks])
    temporal_train = np.concatenate([item.temporal_logit for item in train_blocks])
    label_train = np.concatenate([item.labels for item in train_blocks])
    if reliability_columns is None:
        reliability_train = np.ones((len(feature_train), 1), dtype=np.float64)
        reliability_future = np.ones((len(future.labels), 1), dtype=np.float64)
    else:
        reliability_train = np.concatenate(
            [item.reliability[:, reliability_columns] for item in train_blocks]
        )
        reliability_future = future.reliability[:, reliability_columns]
    reliability_train, reliability_future, scaler_fingerprint = _standardize_reliability(
        reliability_train, reliability_future
    )
    device, _ = compute
    seed_torch(int(config["seed"]) + seed_offset, device)
    gate_config = cast(dict[str, Any], config["gate"])
    model = CETRAGuard(
        reliability_train.shape[1],
        1 if reliability_columns is None else int(gate_config["hidden_dim"]),
        float(candidate["correction_bound"]),
    ).to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(gate_config["learning_rate"]),
        weight_decay=float(gate_config["weight_decay"]),
    )
    feature_tensor = torch.from_numpy(feature_train.astype(np.float32)).to(device)
    temporal_tensor = torch.from_numpy(temporal_train.astype(np.float32)).to(device)
    reliability_tensor = torch.from_numpy(reliability_train.astype(np.float32)).to(device)
    label_tensor = torch.from_numpy(label_train.astype(np.float32)).to(device)
    epochs = int(gate_config["smoke_epochs"] if smoke else gate_config["maximum_epochs"])
    reset_memory_telemetry(device)
    with SynchronizedTimer(device) as training_timer:
        for _ in range(epochs):
            model.train()
            optimizer.zero_grad(set_to_none=True)
            output = model(feature_tensor, temporal_tensor, reliability_tensor)
            losses = guard_loss(
                output,
                label_tensor,
                no_harm_margin=float(gate_config["no_harm_margin"]),
                no_harm_weight=float(candidate["no_harm_weight"]),
                correction_weight=float(candidate["correction_weight"]),
            )
            if not torch.isfinite(losses.total):
                raise FloatingPointError("CETRA-GUARD gate produced non-finite loss")
            losses.total.backward()  # type: ignore[no-untyped-call]
            torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
    model.eval()
    with SynchronizedTimer(device) as inference_timer, torch.no_grad():
        output = model(
            torch.from_numpy(future.feature_logit.astype(np.float32)).to(device),
            torch.from_numpy(future.temporal_logit.astype(np.float32)).to(device),
            torch.from_numpy(reliability_future.astype(np.float32)).to(device),
        )
        probability = torch.sigmoid(output.final_logit).cpu().numpy().astype(np.float64)
        gate = output.gate.cpu().numpy().astype(np.float64)
        correction = output.correction.cpu().numpy().astype(np.float64)
    memory = memory_telemetry(device)
    result = {
        "probability": probability,
        "gate": gate,
        "correction": correction,
        "training_seconds": training_timer.seconds,
        "inference_seconds": inference_timer.seconds,
        "peak_allocated_mib": memory.peak_allocated_mib,
        "peak_reserved_mib": memory.peak_reserved_mib,
        "parameter_count": model.parameter_count(),
        "reliability_scaler_fingerprint": scaler_fingerprint,
        "gate_fingerprint": stable_sha256(
            {
                "candidate": candidate,
                "reliability_columns": str(reliability_columns),
                "scaler": scaler_fingerprint,
                "oof_prediction_checksums": [item.prediction_checksum for item in train_blocks],
                "seed": int(config["seed"]) + seed_offset,
            }
        ),
        "oof_only": True,
    }
    del model, optimizer
    if device.type == "cuda":
        torch.cuda.empty_cache()
    return result


def _metrics(labels: IntArray, probability: FloatArray, seconds: float) -> dict[str, Any]:
    result = evaluate_binary(
        labels,
        probability,
        threshold=0.5,
        score_kind="illicit_probability_uncalibrated",
        inference_seconds=seconds,
    )
    confusion = cast(dict[str, int], result["confusion_matrix"])
    result["alert_rate"] = float(result["positive_prediction_count"]) / len(labels)
    result["transactions_per_second"] = len(labels) / seconds if seconds > 0 else None
    result["false_positives"] = confusion["fp"]
    result["true_positives"] = confusion["tp"]
    return result


def _direct_prediction(variant: Variant, block: BlockEvidence) -> FloatArray:
    if variant == "feature":
        logits = block.feature_logit
    elif variant == "temporal":
        logits = block.temporal_logit
    elif variant == "naive_fusion":
        logits = (block.feature_logit + block.temporal_logit) / 2.0
    else:
        raise ValueError(f"{variant} requires a trained gate")
    return (1.0 / (1.0 + np.exp(-np.clip(logits, -30.0, 30.0)))).astype(np.float64)


def _aggregate(folds: list[dict[str, Any]]) -> dict[str, Any]:
    pr_auc = np.asarray([item["metrics"]["illicit_pr_auc"] for item in folds], dtype=np.float64)
    f1 = np.asarray([item["metrics"]["illicit_f1"] for item in folds], dtype=np.float64)
    roc = np.asarray([item["metrics"]["roc_auc"] for item in folds], dtype=np.float64)
    alert = np.asarray([item["metrics"]["alert_rate"] for item in folds], dtype=np.float64)
    runtime = np.asarray([item["runtime_seconds"] for item in folds], dtype=np.float64)
    return {
        "mean_pr_auc": float(pr_auc.mean()),
        "median_pr_auc": float(np.median(pr_auc)),
        "worst_fold_pr_auc": float(pr_auc.min()),
        "std_pr_auc": float(pr_auc.std()),
        "mean_roc_auc": float(roc.mean()),
        "mean_f1_at_0_5": float(f1.mean()),
        "worst_fold_f1_at_0_5": float(f1.min()),
        "mean_alert_rate": float(alert.mean()),
        "runtime_seconds": float(runtime.sum()),
    }


def _subset_pr_auc(labels: IntArray, probabilities: FloatArray) -> float | None:
    if len(labels) < 2 or len(np.unique(labels)) < 2:
        return None
    return float(average_precision_score(labels, probabilities))


def _selected_diagnostics(items: list[dict[str, Any]]) -> dict[str, Any]:
    labels = np.concatenate([cast(IntArray, item["labels"]) for item in items])
    feature = np.concatenate([cast(FloatArray, item["feature_probability"]) for item in items])
    temporal = np.concatenate([cast(FloatArray, item["temporal_probability"]) for item in items])
    guard = np.concatenate([cast(FloatArray, item["guard_probability"]) for item in items])
    gate = np.concatenate([cast(FloatArray, item["gate"]) for item in items])
    correction = np.concatenate([cast(FloatArray, item["correction"]) for item in items])
    reliability = np.concatenate([cast(FloatArray, item["reliability"]) for item in items])
    identifiers = np.concatenate(
        [cast(npt.NDArray[np.str_], item["target_id_hash"]) for item in items]
    )
    feature_positive = feature >= 0.5
    temporal_positive = temporal >= 0.5
    guard_positive = guard >= 0.5
    feature_correct = feature_positive == labels
    temporal_correct = temporal_positive == labels
    guard_correct = guard_positive == labels
    drift = reliability[:, 9]
    support = reliability[:, 6:9].mean(axis=1)
    disagreement = reliability[:, 4]

    def correlation(left: FloatArray, right: FloatArray) -> float | None:
        if left.std() <= 1e-12 or right.std() <= 1e-12:
            return None
        return float(np.corrcoef(left, right)[0, 1])

    bins: list[dict[str, Any]] = []
    for lower in np.arange(0.0, 1.0, 0.2):
        upper = lower + 0.2
        selected = (gate >= lower) & (gate < upper if upper < 1.0 else gate <= upper)
        bins.append(
            {
                "gate_bin": f"{lower:.1f}-{upper:.1f}",
                "count": int(selected.sum()),
                "feature_pr_auc": _subset_pr_auc(labels[selected], feature[selected]),
                "temporal_pr_auc": _subset_pr_auc(labels[selected], temporal[selected]),
                "guard_pr_auc": _subset_pr_auc(labels[selected], guard[selected]),
                "mean_drift": float(drift[selected].mean()) if selected.any() else None,
                "mean_graph_support": float(support[selected].mean()) if selected.any() else None,
            }
        )

    def selected_ids(mask: npt.NDArray[np.bool_], *, limit: int = 20) -> list[str]:
        return [str(value) for value in identifiers[np.flatnonzero(mask)[:limit]]]

    large_correction = np.abs(correction) >= np.quantile(np.abs(correction), 0.95)
    high_drift = drift >= np.quantile(drift, 0.95)
    low_support = support <= np.quantile(support, 0.05)
    high_disagreement = disagreement >= np.quantile(disagreement, 0.95)
    failure_cases = {
        "feature_correct_temporal_wrong": selected_ids(feature_correct & ~temporal_correct),
        "temporal_correct_feature_wrong": selected_ids(temporal_correct & ~feature_correct),
        "guard_correct_both_wrong": selected_ids(
            guard_correct & ~feature_correct & ~temporal_correct
        ),
        "guard_harmed_feature_prediction": selected_ids(feature_correct & ~guard_correct),
        "large_graph_correction": selected_ids(large_correction),
        "high_drift": selected_ids(high_drift),
        "low_graph_support": selected_ids(low_support),
        "high_disagreement": selected_ids(high_disagreement),
    }
    correction_by_label = {}
    for label, name in ((1, "known_illicit"), (0, "known_licit")):
        selected = labels == label
        absolute = np.abs(correction[selected])
        correction_by_label[name] = {
            "mean_abs_correction": float(absolute.mean()),
            "median_abs_correction": float(np.median(absolute)),
            "p95_abs_correction": float(np.quantile(absolute, 0.95)),
            "gate_mean": float(gate[selected].mean()),
            "gate_median": float(np.median(gate[selected])),
            "fraction_gate_below_0_1": float((gate[selected] < 0.1).mean()),
            "fraction_gate_above_0_9": float((gate[selected] > 0.9).mean()),
        }
    disagreement_table = []
    for feature_state, temporal_state in (
        (True, True),
        (True, False),
        (False, True),
        (False, False),
    ):
        selected = (feature_positive == feature_state) & (temporal_positive == temporal_state)
        disagreement_table.append(
            {
                "feature_positive": feature_state,
                "temporal_positive": temporal_state,
                "count": int(selected.sum()),
                "guard_correct": int((guard_correct & selected).sum()),
            }
        )
    fold_diagnostics = [
        {
            "fold_id": str(item["fold_id"]),
            "mean_gate": float(cast(FloatArray, item["gate"]).mean()),
            "mean_feature_drift": float(cast(FloatArray, item["reliability"])[:, 9].mean()),
            "mean_structural_drift": float(cast(FloatArray, item["reliability"])[:, 10].mean()),
            "mean_graph_support": float(cast(FloatArray, item["reliability"])[:, 6:9].mean()),
        }
        for item in items
    ]
    return {
        "reliability_bins": bins,
        "correction_by_label": correction_by_label,
        "expert_disagreement": disagreement_table,
        "fold_drift": fold_diagnostics,
        "gate_collapse_audit": {
            "mean": float(gate.mean()),
            "median": float(np.median(gate)),
            "standard_deviation": float(gate.std()),
            "fraction_below_0_1": float((gate < 0.1).mean()),
            "fraction_above_0_9": float((gate > 0.9).mean()),
            "correlation_with_native_time": correlation(gate, reliability[:, 11]),
            "correlation_with_feature_drift": correlation(gate, drift),
            "correlation_with_graph_support": correlation(gate, support),
            "status": "HETEROGENEOUS" if gate.std() >= 0.05 else "COLLAPSED_LOW_VARIANCE",
        },
        "failure_cases": failure_cases,
    }


def _write_representation_artifact(
    items: list[dict[str, Any]], control: GraphControl, root: Path
) -> dict[str, Any]:
    directory = root / "artifacts/mda_c"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"representations_{control}.npz"
    np.savez_compressed(
        path,
        target_id_hash=np.concatenate(
            [cast(npt.NDArray[np.str_], item["target_id_hash"]) for item in items]
        ),
        fold=np.concatenate(
            [
                np.full(len(cast(IntArray, item["labels"])), index, dtype=np.int8)
                for index, item in enumerate(items, start=1)
            ]
        ),
        labels=np.concatenate([cast(IntArray, item["labels"]) for item in items]),
        feature_probability=np.concatenate(
            [cast(FloatArray, item["feature_probability"]) for item in items]
        ),
        temporal_probability=np.concatenate(
            [cast(FloatArray, item["temporal_probability"]) for item in items]
        ),
        guard_probability=np.concatenate(
            [cast(FloatArray, item["guard_probability"]) for item in items]
        ),
        reliability=np.concatenate([cast(FloatArray, item["reliability"]) for item in items]),
        gate=np.concatenate([cast(FloatArray, item["gate"]) for item in items]),
        correction=np.concatenate([cast(FloatArray, item["correction"]) for item in items]),
    )
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "raw_transaction_data_included": False,
        "target_identifiers": "SHA256_PREFIX_16",
    }


def _evaluate_control(
    blocks: list[BlockEvidence],
    config: dict[str, Any],
    compute: tuple[torch.device, ComputeMetadata],
    control: GraphControl,
    *,
    smoke: bool,
    root: Path,
) -> dict[str, Any]:
    results: dict[str, list[dict[str, Any]]] = {variant: [] for variant in VARIANTS}
    candidate_results: dict[str, list[dict[str, Any]]] = {}
    candidate_diagnostics: dict[str, list[dict[str, Any]]] = {}
    candidates = cast(list[dict[str, Any]], cast(dict[str, Any], config["gate"])["candidates"])
    for candidate in candidates:
        candidate_results[str(candidate["candidate_id"])] = []
        candidate_diagnostics[str(candidate["candidate_id"])] = []
    for fold_index, future in enumerate(blocks[1:], start=1):
        train_blocks = blocks[:fold_index]
        fold_id = f"elliptic-mda-c-f{fold_index}"
        direct_variants: tuple[Variant, ...] = ("feature", "temporal", "naive_fusion")
        for variant in direct_variants:
            probability = _direct_prediction(variant, future)
            seconds = (
                future.feature_seconds
                if variant == "feature"
                else future.temporal_inference_seconds
            )
            results[variant].append(
                {
                    "fold_id": fold_id,
                    "train_steps": [1, future.block.train_end],
                    "future_steps": [future.block.predict_start, future.block.predict_end],
                    "positive_support": int(future.labels.sum()),
                    "metrics": _metrics(future.labels, probability, seconds),
                    "runtime_seconds": seconds,
                    "prediction_checksum": _checksum_arrays(probability),
                }
            )
        baseline_candidate = {
            "candidate_id": "ablation",
            "correction_bound": 2.0,
            "no_harm_weight": 0.0,
            "correction_weight": 0.0,
        }
        for variant, columns in (("static_gate", None), ("reliability_gate", slice(0, 9))):
            gate_result = _train_gate(
                train_blocks,
                future,
                columns,
                baseline_candidate,
                config,
                compute,
                smoke=smoke,
                seed_offset=100 * fold_index + (0 if columns is None else 10),
            )
            probability = cast(FloatArray, gate_result.pop("probability"))
            gate = cast(FloatArray, gate_result.pop("gate"))
            correction = cast(FloatArray, gate_result.pop("correction"))
            results[variant].append(
                {
                    "fold_id": fold_id,
                    "train_steps": [1, future.block.train_end],
                    "future_steps": [future.block.predict_start, future.block.predict_end],
                    "positive_support": int(future.labels.sum()),
                    "metrics": _metrics(
                        future.labels, probability, float(gate_result["inference_seconds"])
                    ),
                    "runtime_seconds": float(gate_result["training_seconds"])
                    + float(gate_result["inference_seconds"]),
                    "prediction_checksum": _checksum_arrays(probability),
                    "gate_mean": float(gate.mean()),
                    "gate_median": float(np.median(gate)),
                    "gate_std": float(gate.std()),
                    "correction_mean_abs": float(np.abs(correction).mean()),
                    **gate_result,
                }
            )
        for candidate_index, candidate in enumerate(candidates):
            gate_result = _train_gate(
                train_blocks,
                future,
                slice(None),
                candidate,
                config,
                compute,
                smoke=smoke,
                seed_offset=1000 + 100 * fold_index + candidate_index,
            )
            probability = cast(FloatArray, gate_result.pop("probability"))
            gate = cast(FloatArray, gate_result.pop("gate"))
            correction = cast(FloatArray, gate_result.pop("correction"))
            candidate_diagnostics[str(candidate["candidate_id"])].append(
                {
                    "fold_id": fold_id,
                    "target_id_hash": np.asarray(
                        [
                            hashlib.sha256(str(int(value)).encode("utf-8")).hexdigest()[:16]
                            for value in future.target_ids
                        ]
                    ),
                    "labels": future.labels,
                    "feature_probability": _direct_prediction("feature", future),
                    "temporal_probability": _direct_prediction("temporal", future),
                    "guard_probability": probability,
                    "reliability": future.reliability,
                    "gate": gate,
                    "correction": correction,
                }
            )
            candidate_results[str(candidate["candidate_id"])].append(
                {
                    "fold_id": fold_id,
                    "train_steps": [1, future.block.train_end],
                    "future_steps": [future.block.predict_start, future.block.predict_end],
                    "positive_support": int(future.labels.sum()),
                    "metrics": _metrics(
                        future.labels, probability, float(gate_result["inference_seconds"])
                    ),
                    "runtime_seconds": float(gate_result["training_seconds"])
                    + float(gate_result["inference_seconds"]),
                    "prediction_checksum": _checksum_arrays(probability),
                    "gate_mean": float(gate.mean()),
                    "gate_median": float(np.median(gate)),
                    "gate_std": float(gate.std()),
                    "gate_fraction_below_0_1": float((gate < 0.1).mean()),
                    "gate_fraction_above_0_9": float((gate > 0.9).mean()),
                    "correction_mean_abs": float(np.abs(correction).mean()),
                    "correction_median_abs": float(np.median(np.abs(correction))),
                    "correction_p95_abs": float(np.quantile(np.abs(correction), 0.95)),
                    **gate_result,
                }
            )
    candidate_aggregates = {
        candidate_id: _aggregate(folds) for candidate_id, folds in candidate_results.items()
    }
    selected_id = max(
        candidate_aggregates,
        key=lambda key: (
            candidate_aggregates[key]["mean_pr_auc"],
            candidate_aggregates[key]["worst_fold_pr_auc"],
            -candidate_aggregates[key]["std_pr_auc"],
            candidate_aggregates[key]["mean_f1_at_0_5"],
        ),
    )
    results["cetra_guard"] = candidate_results[selected_id]
    selected_diagnostics = candidate_diagnostics[selected_id]
    return {
        "graph_control": control,
        "selected_guard_candidate": selected_id,
        "candidate_aggregates": candidate_aggregates,
        "folds": results,
        "aggregate": {variant: _aggregate(folds) for variant, folds in results.items()},
        "graph_provenance": [item.graph_provenance for item in blocks],
        "expert_prediction_checksums": [item.prediction_checksum for item in blocks],
        "peak_temporal_allocated_mib": max(item.temporal_peak_allocated_mib for item in blocks),
        "peak_temporal_reserved_mib": max(item.temporal_peak_reserved_mib for item in blocks),
        "temporal_training_seconds": sum(item.temporal_train_seconds for item in blocks),
        "feature_training_seconds": sum(item.feature_seconds for item in blocks),
        "diagnostics": _selected_diagnostics(selected_diagnostics),
        "representation_artifact": _write_representation_artifact(
            selected_diagnostics, control, root
        ),
    }


def _decision(controls: dict[str, dict[str, Any]]) -> str:
    real = cast(dict[str, dict[str, float]], controls["real"]["aggregate"])
    guard = real["cetra_guard"]
    if (
        guard["mean_pr_auc"] > real["feature"]["mean_pr_auc"]
        and guard["mean_pr_auc"] > real["temporal"]["mean_pr_auc"]
        and guard["mean_pr_auc"]
        > cast(dict[str, dict[str, float]], controls["none"]["aggregate"])["cetra_guard"][
            "mean_pr_auc"
        ]
        and guard["mean_pr_auc"]
        > cast(dict[str, dict[str, float]], controls["shuffled"]["aggregate"])["cetra_guard"][
            "mean_pr_auc"
        ]
    ):
        return "C-PATH-1"
    if guard["mean_pr_auc"] > real["feature"]["mean_pr_auc"]:
        return "C-PATH-2"
    if real["temporal"]["mean_pr_auc"] > real["feature"]["mean_pr_auc"]:
        return "C-PATH-3"
    return "C-PATH-4"


def _amlsim_diagnostic(root: Path) -> dict[str, Any]:
    path = (
        root
        / "experiments/registry/phase6-full-temporal_gnn-amlsim_temporal_v1-s42-0f790e78d8.json"
    )
    if not path.exists():
        return {
            "status": "UNAVAILABLE",
            "reason": "registered AMLSim temporal validation evidence is absent",
            "test_accessed": False,
            "transfer_performed": False,
        }
    record = json.loads(path.read_text(encoding="utf-8"))
    validation = cast(dict[str, Any], cast(dict[str, Any], record["metrics"])["validation"])
    return {
        "status": "INCONCLUSIVE_EXISTING_VALIDATION_ONLY",
        "dataset": "amlsim",
        "split": "amlsim_temporal_v1",
        "temporal_expert_validation_pr_auc": validation["illicit_pr_auc"],
        "temporal_expert_validation_roc_auc": validation["roc_auc"],
        "compatible_cross_fitted_feature_and_gate_evidence": "UNAVAILABLE",
        "graph_utility_delta": "UNAVAILABLE",
        "gate_distribution": "UNAVAILABLE",
        "source_evidence": path.relative_to(root).as_posix(),
        "frozen_test_evidence_modified": False,
        "test_accessed": False,
        "transfer_performed": False,
        "claim_status": "INCONCLUSIVE",
    }


def run_mda_c(
    *,
    profile: Literal["smoke", "development"] = "development",
    graph_control: GraphControl | None = None,
    root: Path | None = None,
) -> dict[str, Any]:
    """Execute rolling development only through step 41; never access the legacy test."""
    base = _root(root)
    config = load_mda_c_config(base)
    if int(config["maximum_timestep"]) != 41:
        raise ValueError("MDA-C maximum development timestep must remain exactly 41")
    compute_config = cast(dict[str, Any], config["compute"])
    compute = resolve_device(
        cast(Literal["auto", "cpu", "cuda"], str(compute_config["device"])),
        allow_cpu_fallback=bool(compute_config["allow_cpu_fallback"]),
        mixed_precision_mode=str(compute_config["mixed_precision"]),
    )
    controls_to_run: tuple[GraphControl, ...] = (
        (graph_control,) if graph_control is not None else ("real", "none", "shuffled")
    )
    controls: dict[str, dict[str, Any]] = {}
    cuda_ooms = 0
    for control in controls_to_run:
        try:
            blocks = [
                _block_evidence(
                    block,
                    control,
                    config,
                    compute,
                    smoke=profile == "smoke",
                    root=base,
                )
                for block in forward_blocks()
            ]
            controls[control] = _evaluate_control(
                blocks, config, compute, control, smoke=profile == "smoke", root=base
            )
        except torch.OutOfMemoryError:
            cuda_ooms += 1
            recover_from_cuda_oom(compute[0])
            raise RuntimeError(
                f"CUDA_OOM_RECORDED control={control}; new bounded config required"
            ) from None
    decision = _decision(controls) if len(controls) == 3 else "PENDING_ALL_GRAPH_CONTROLS"
    graph_table: dict[str, Any] | None = None
    if len(controls) == 3:
        real_guard = cast(dict[str, dict[str, float]], controls["real"]["aggregate"])["cetra_guard"]
        none_guard = cast(dict[str, dict[str, float]], controls["none"]["aggregate"])["cetra_guard"]
        shuffled_guard = cast(dict[str, dict[str, float]], controls["shuffled"]["aggregate"])[
            "cetra_guard"
        ]
        real_folds = cast(list[dict[str, Any]], controls["real"]["folds"]["cetra_guard"])
        none_folds = cast(list[dict[str, Any]], controls["none"]["folds"]["cetra_guard"])
        shuffled_folds = cast(list[dict[str, Any]], controls["shuffled"]["folds"]["cetra_guard"])
        consistent_wins = sum(
            int(
                float(real_fold["metrics"]["illicit_pr_auc"])
                > max(
                    float(none_fold["metrics"]["illicit_pr_auc"]),
                    float(shuffled_fold["metrics"]["illicit_pr_auc"]),
                )
            )
            for real_fold, none_fold, shuffled_fold in zip(
                real_folds, none_folds, shuffled_folds, strict=True
            )
        )
        graph_table = {
            "real": real_guard,
            "none": none_guard,
            "shuffled": shuffled_guard,
            "real_vs_none_delta": graph_utility_delta(
                real_guard["mean_pr_auc"], none_guard["mean_pr_auc"]
            ),
            "real_vs_shuffled_delta": graph_utility_delta(
                real_guard["mean_pr_auc"], shuffled_guard["mean_pr_auc"]
            ),
            "folds_real_beats_both_controls": consistent_wins,
            "required_consistent_folds": 3,
            "status": (
                "GRAPH_STRUCTURE_VALUE_SUPPORTED_DEVELOPMENT"
                if real_guard["mean_pr_auc"]
                > max(none_guard["mean_pr_auc"], shuffled_guard["mean_pr_auc"])
                and consistent_wins >= 3
                else "GRAPH_STRUCTURE_VALUE_NOT_SUPPORTED"
            ),
        }
    folds_registry = _read_yaml(base / FOLDS_PATH)
    result = {
        "schema_version": "1.0.0",
        "sprint_id": SPRINT_ID,
        "status": "ROLLING_DEVELOPMENT_COMPLETE" if profile == "development" else "SMOKE_COMPLETE",
        "profile": profile,
        "created_at": datetime.now(tz=UTC).isoformat(),
        "dataset": "elliptic",
        "dataset_fingerprint": folds_registry["dataset_fingerprint"],
        "fold_fingerprint": folds_registry["fold_registry_fingerprint"],
        "maximum_timestep_used": 41,
        "legacy_steps_42_49_usage": "NOT_ACCESSED",
        "pristine_test_claimed": False,
        "selection_metric": "mean_future_fold_pr_auc",
        "seed": int(config["seed"]),
        "compute": compute[1].as_dict(),
        "canonical_cpu_fallbacks": int(compute[1].cpu_fallback_used),
        "cuda_ooms": cuda_ooms,
        "mixed_precision_mode": "fp32",
        "controls": controls,
        "graph_falsification": graph_table,
        "research_path_decision": decision,
        "amlsim_diagnostic": _amlsim_diagnostic(base),
        "limitations": [
            "post-MDA-B method design",
            "no pristine new Elliptic test",
            "single canonical seed",
            "no significance study",
            "no probability calibration",
            "no cross-dataset transfer",
        ],
        "configuration_fingerprint": stable_sha256(config),
    }
    result["evidence_fingerprint"] = stable_sha256(result)
    return result


def write_mda_c_evidence(result: dict[str, Any], root: Path | None = None) -> Path:
    """Atomically freeze one rolling-development record without legacy-test mutation."""
    base = _root(root)
    if result.get("legacy_steps_42_49_usage") != "NOT_ACCESSED":
        raise PermissionError("MDA-C evidence attempted to use the post-hoc legacy holdout")
    path = base / EVIDENCE_PATH
    atomic_write_text(path, json.dumps(result, indent=2, sort_keys=True) + "\n")
    if set(cast(dict[str, Any], result["controls"])) == {"real", "none", "shuffled"}:
        real = cast(dict[str, Any], cast(dict[str, Any], result["controls"])["real"])
        diagnostics = cast(dict[str, Any], real["diagnostics"])
        failure_cases = {
            "schema_version": "1.0.0",
            "sprint_id": SPRINT_ID,
            "dataset": "elliptic",
            "maximum_timestep_used": 41,
            "identifiers": "SHA256_PREFIX_16",
            "raw_transaction_data_included": False,
            "cases": diagnostics["failure_cases"],
        }
        atomic_write_text(
            base / "evaluation_registry/mda_c_failure_cases.yaml",
            yaml.safe_dump(failure_cases, sort_keys=False, width=100),
        )
        drift = {
            "schema_version": "1.0.0",
            "sprint_id": SPRINT_ID,
            "dataset": "elliptic",
            "maximum_timestep_used": 41,
            "future_labels_used_for_drift": False,
            "folds": diagnostics["fold_drift"],
        }
        atomic_write_text(
            base / "evaluation_registry/mda_c_drift_analysis.json",
            json.dumps(drift, indent=2, sort_keys=True) + "\n",
        )
        aggregate = cast(dict[str, dict[str, float]], real["aggregate"])
        graph = cast(dict[str, Any], result["graph_falsification"])
        gate_audit = cast(dict[str, Any], diagnostics["gate_collapse_audit"])
        supported = "SUPPORTED_DEVELOPMENT"
        not_supported = "NOT_SUPPORTED"
        hypothesis_status = {
            "H-C1": supported
            if aggregate["cetra_guard"]["mean_pr_auc"] > aggregate["temporal"]["mean_pr_auc"]
            else not_supported,
            "H-C2": supported
            if aggregate["cetra_guard"]["mean_pr_auc"] >= aggregate["naive_fusion"]["mean_pr_auc"]
            else not_supported,
            "H-C3": supported if gate_audit["status"] == "HETEROGENEOUS" else not_supported,
            "H-C4": supported
            if graph["status"] == "GRAPH_STRUCTURE_VALUE_SUPPORTED_DEVELOPMENT"
            else not_supported,
            "H-C5": supported
            if any(
                abs(float(value)) >= 0.2
                for value in (
                    gate_audit["correlation_with_feature_drift"],
                    gate_audit["correlation_with_graph_support"],
                )
                if value is not None
            )
            else "INCONCLUSIVE",
            "H-C6": supported
            if aggregate["cetra_guard"]["worst_fold_pr_auc"]
            > aggregate["naive_fusion"]["worst_fold_pr_auc"]
            else not_supported,
        }
        hypotheses_path = base / "evaluation_registry/mda_c_hypotheses.yaml"
        hypotheses = _read_yaml(hypotheses_path)
        for item in cast(list[dict[str, Any]], hypotheses["hypotheses"]):
            item["status"] = hypothesis_status[str(item["id"])]
        atomic_write_text(hypotheses_path, yaml.safe_dump(hypotheses, sort_keys=False, width=100))
        claims_path = base / "evaluation_registry/research_claims_mda_c.yaml"
        claims = _read_yaml(claims_path)
        claim_status = {
            "C-C2": "INCONCLUSIVE",
            "C-C3": hypothesis_status["H-C2"],
            "C-C4": hypothesis_status["H-C4"],
            "C-C5": hypothesis_status["H-C5"],
            "C-C6": (
                supported
                if aggregate["cetra_guard"]["mean_pr_auc"] > aggregate["feature"]["mean_pr_auc"]
                else not_supported
            ),
        }
        for item in cast(list[dict[str, Any]], claims["claims"]):
            if str(item["id"]) in claim_status:
                item["status"] = claim_status[str(item["id"])]
                item["evidence"] = EVIDENCE_PATH.as_posix()
        atomic_write_text(claims_path, yaml.safe_dump(claims, sort_keys=False, width=100))
    return path
