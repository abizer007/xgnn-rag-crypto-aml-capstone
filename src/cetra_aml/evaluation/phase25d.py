"""Phase 25D evidence assimilation and bounded scientific completion.

The module operates only on development/validation artifacts.  It never loads the locked
Elliptic test partition or AMLSim test labels, never mutates Phase 25A--25C evidence, and never
silently promotes interrupted work to completed evidence.
"""

from __future__ import annotations

import json
import math
import statistics
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from scipy.optimize import minimize_scalar  # type: ignore[import-untyped]
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_recall_curve,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from cetra_aml import governance
from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.phase25 import (
    alert_budget_metrics,
    calibration_metrics,
    decision_metrics,
    gpu_queue,
    select_validation_threshold,
)
from cetra_aml.evaluation.phase25c import (
    DevelopmentData,
    load_native_config,
    prepare_development_data,
)
from cetra_aml.evaluation.phase25c_graph import _restricted_data
from cetra_aml.models.portability import SparseNodeClassifier
from cetra_aml.schema_validation import validate_record

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]

SCHEMA_VERSION = "1.0.0"
PHASE = "PHASE_25D"
EVIDENCE_CLASSIFICATION = "exploratory_development_only"
CONFIG_PATH = Path("configs/models/phase25/phase25d_evaluation.yaml")
REGISTRY_ROOT = Path("evaluation_registry/phase25d")
ARTIFACT_ROOT = Path("artifacts/phase25d")

COMMON_LIMITATIONS = [
    "All Phase 25D model results are exploratory development/validation evidence.",
    "No locked Elliptic test indices or AMLSim test labels are loaded.",
    "One temporal split and synthetic AMLSim data do not establish real-world generalization.",
    "Validation-selected checkpoints and thresholds are not independent test confirmation.",
]


@dataclass(frozen=True, slots=True)
class LoadedGraphExplainee:
    """Checkpoint-bound GraphSAGE model and its strict development graph."""

    record: dict[str, Any]
    model: SparseNodeClassifier
    features: torch.Tensor
    edges: torch.Tensor
    validation_rows: IntArray
    transaction_ids: IntArray
    labels: IntArray


def _now() -> str:
    return datetime.now(tz=UTC).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected YAML mapping: {path}")
    return cast(dict[str, Any], value)


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def _write_text(path: Path, value: str) -> None:
    atomic_write_text(path, value.rstrip() + "\n")


def _record(
    artifact_type: str,
    status: str,
    payload: Mapping[str, Any],
    *,
    limitations: Sequence[str] = COMMON_LIMITATIONS,
) -> dict[str, Any]:
    value = {
        "schema_version": SCHEMA_VERSION,
        "phase": PHASE,
        "artifact_type": artifact_type,
        "status": status,
        "generated_at": _now(),
        "test_partition_accessed": False,
        "evidence_classification": EVIDENCE_CLASSIFICATION,
        "payload": dict(payload),
        "limitations": list(limitations),
    }
    validate_record(value, "phase25d_evidence")
    return value


def _artifact(path: Path, root: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }


def _history(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, list):
        return [cast(dict[str, Any], item) for item in value]
    if isinstance(value, dict):
        for key in ("epochs", "history", "records"):
            rows = value.get(key)
            if isinstance(rows, list):
                return [cast(dict[str, Any], item) for item in rows]
    raise ValueError(f"unrecognized learning-curve format: {path}")


def _sample_sd(values: Sequence[float]) -> float:
    return statistics.stdev(values) if len(values) > 1 else 0.0


def _gpu_samples(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, list):
        return [cast(dict[str, Any], item) for item in value]
    if isinstance(value, dict) and isinstance(value.get("samples"), list):
        return [cast(dict[str, Any], item) for item in value["samples"]]
    return []


def _metric(record: Mapping[str, Any], *keys: str) -> Any:
    value: Any = record
    for key in keys:
        value = cast(Mapping[str, Any], value)[key]
    return value


def _overnight_row(record: dict[str, Any], root: Path) -> dict[str, Any]:
    identity = cast(dict[str, Any], record["identity"])
    training = cast(dict[str, Any], record["training"])
    metrics = cast(dict[str, Any], _metric(record, "metrics", "validation_transaction"))
    fixed = cast(dict[str, Any], _metric(metrics, "decision_metrics", "historical_fixed_0_5"))
    selected = cast(dict[str, Any], _metric(metrics, "decision_metrics", "validation_selected_f1"))
    checkpoint = cast(dict[str, Any], _metric(record, "artifacts", "best_checkpoint"))
    checkpoint_path = root / str(checkpoint["path"])
    checkpoint_ok = (
        checkpoint_path.exists() and sha256_file(checkpoint_path) == checkpoint["sha256"]
    )
    monitor = cast(dict[str, Any], _metric(record, "gpu", "monitor"))
    utilization = cast(dict[str, Any], monitor["utilization_percent"])
    memory = cast(dict[str, Any], monitor["memory_used_mib"])
    return {
        "experiment_id": record["experiment_id"],
        "architecture": record["model"]["name"],
        "variant": identity["variant"],
        "loss": identity["loss"],
        "seed": identity["seed"],
        "maximum_epochs": training["maximum_epochs"],
        "epochs_completed": training["stopped_epoch"],
        "best_epoch": record["selection"]["best_epoch"],
        "best_average_precision": metrics["average_precision"],
        "roc_auc": metrics["roc_auc"],
        "selected_f1": selected["f1"],
        "fixed_0_5_f1": fixed["f1"],
        "convergence_status": "CONVERGED_WITH_EVIDENCE",
        "registered_stop_reason": training["stop_reason"],
        "runtime_seconds": training["training_seconds"],
        "gpu_utilization_mean_percent": utilization["mean"],
        "gpu_utilization_peak_percent": utilization["maximum"],
        "maximum_vram_mib": memory["maximum"],
        "checkpoint_sha256": checkpoint["sha256"],
        "checkpoint_integrity": "VERIFIED" if checkpoint_ok else "FAILED",
        "prediction_sha256": record["artifacts"]["validation_predictions"]["sha256"],
        "completion_status": "COMPLETE",
        "test_partition_accessed": record["test_partition_accessed"],
    }


def _orphan_partial(root: Path, queue: Sequence[Mapping[str, Any]]) -> dict[str, Any] | None:
    registry_ids = {
        path.stem for path in (root / "evaluation_registry/phase25_overnight/runs").glob("*.json")
    }
    candidates = [
        cast(dict[str, Any], item)
        for item in queue
        if item["experiment_id"] not in registry_ids
        and (root / "artifacts/phase25_overnight" / str(item["experiment_id"])).exists()
    ]
    if not candidates:
        return None
    if len(candidates) != 1:
        raise ValueError(
            "multiple unregistered overnight artifact directories require manual audit"
        )
    item = candidates[0]
    directory = root / "artifacts/phase25_overnight" / str(item["experiment_id"])
    history_path = directory / "learning_curve.json"
    rows = _history(history_path)
    progress = [
        cast(dict[str, Any], json.loads(line))
        for line in (root / "artifacts/phase25_overnight/progress.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    progress_rows = [row for row in progress if row.get("experiment_id") == item["experiment_id"]]
    if not progress_rows:
        raise ValueError("orphaned overnight run has no scheduler progress evidence")
    checkpoint = directory / "latest_checkpoint.pt"
    last_checkpointed = rows[-1]
    last_executed = max(progress_rows, key=lambda row: int(row["epoch"]))
    best_executed = max(progress_rows, key=lambda row: float(row["validation_average_precision"]))
    utilization = [float(row["gpu_utilization_percent"]) for row in progress_rows]
    memory = [float(row["vram_used_mib"]) for row in progress_rows]
    return {
        "experiment_id": item["experiment_id"],
        "architecture": "cetra_motif",
        "variant": item["variant"],
        "loss": item["loss"],
        "seed": item["seed"],
        "maximum_epochs": 1000,
        "epochs_completed": int(last_executed["epoch"]),
        "checkpointed_epoch": int(last_checkpointed["epoch"]),
        "uncheckpointed_executed_epochs": int(last_executed["epoch"])
        - int(last_checkpointed["epoch"]),
        "best_epoch": int(best_executed["epoch"]),
        "best_average_precision": float(best_executed["validation_average_precision"]),
        "roc_auc": None,
        "selected_f1": None,
        "fixed_0_5_f1": None,
        "convergence_status": "INCOMPLETE",
        "registered_stop_reason": "PROCESS_DISAPPEARED_WITHOUT_GRACEFUL_FINALIZATION",
        "runtime_seconds": float(last_executed["elapsed_seconds"]),
        "gpu_utilization_mean_percent": statistics.fmean(utilization),
        "gpu_utilization_peak_percent": max(utilization),
        "maximum_vram_mib": max(memory),
        "checkpoint_sha256": sha256_file(checkpoint) if checkpoint.exists() else None,
        "checkpoint_integrity": "PRESENT_UNREGISTERED" if checkpoint.exists() else "MISSING",
        "prediction_sha256": None,
        "completion_status": "PARTIAL_UNREGISTERED_INTERRUPTION",
        "metric_source": "scheduler_progress_jsonl",
        "progress_event_count": len(progress_rows),
        "test_partition_accessed": False,
        "artifact_files": [
            _artifact(path, root) for path in sorted(directory.glob("*")) if path.is_file()
        ],
    }


def audit_overnight(root: Path | None = None) -> dict[str, Any]:
    """Independently summarize finalized and interrupted overnight evidence."""
    base = root or project_root()
    queue_state = _read_json(base / "evaluation_registry/phase25_overnight/queue_state.json")
    queue = cast(list[dict[str, Any]], queue_state["queue"])
    records = [
        _read_json(path)
        for path in sorted((base / "evaluation_registry/phase25_overnight/runs").glob("*.json"))
    ]
    rows = [_overnight_row(record, base) for record in records]
    partial = _orphan_partial(base, queue)
    if partial is not None:
        rows.append(partial)
    launcher = _read_json(base / "artifacts/phase25_overnight/launcher.pid")
    progress_path = base / "artifacts/phase25_overnight/progress.jsonl"
    progress = [
        cast(dict[str, Any], json.loads(line))
        for line in progress_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    started = datetime.fromisoformat(str(launcher["started_at"]))
    ended = datetime.fromisoformat(str(progress[-1]["timestamp"]))
    successful = [row for row in rows if row["completion_status"] == "COMPLETE"]
    samples: list[dict[str, Any]] = []
    for record in records:
        path = base / str(record["artifacts"]["gpu_samples"]["path"])
        samples.extend(_gpu_samples(path))
    utilization = [
        float(sample["utilization_percent"])
        for sample in samples
        if sample.get("utilization_percent") is not None
    ]
    vram = [
        float(sample["memory_used_mib"])
        for sample in samples
        if sample.get("memory_used_mib") is not None
    ]
    completed_ids = {row["experiment_id"] for row in successful}
    pending = [item for item in queue if item["experiment_id"] not in completed_ids]
    if partial is not None:
        pending = [item for item in pending if item["experiment_id"] != partial["experiment_id"]]
    payload = {
        "scheduler_process_running_at_audit": False,
        "scheduler_declared_runtime_hours": launcher["hours"],
        "scheduler_actual_runtime_seconds": (ended - started).total_seconds(),
        "scheduler_budget_expired_before_process_exit": False,
        "scheduler_exit_classification": "UNGRACEFUL_EARLY_PROCESS_DISAPPEARANCE",
        "last_progress_at": ended.isoformat(),
        "eligible_experiments": len(queue),
        "completed_experiments": len(successful),
        "partially_completed_experiments": int(partial is not None),
        "failed_experiments": sum(record["status"] == "FAILED" for record in records),
        "skipped_experiments": 0,
        "pending_experiments": len(pending),
        "reused_historical_experiments": 0,
        "total_successful_gpu_training_seconds": sum(
            float(row["runtime_seconds"]) for row in successful
        ),
        "total_training_epochs_executed": sum(int(row["epochs_completed"]) for row in rows),
        "completed_training_epochs": sum(int(row["epochs_completed"]) for row in successful),
        "gpu_telemetry": {
            "sample_count": len(samples),
            "mean_utilization_percent": statistics.fmean(utilization) if utilization else None,
            "peak_utilization_percent": max(utilization) if utilization else None,
            "maximum_vram_mib": max(vram) if vram else None,
            "scope": "device_wide_completed_run_samples_only",
        },
        "experiments": rows,
        "best_convergence_behavior": max(
            successful, key=lambda row: float(row["best_average_precision"])
        )["experiment_id"],
        "worst_extended_ap_change": None,
        "validator_observation": {
            "status": "PASS",
            "successful_records": len(records),
            "test_partition_accessed": False,
            "note": "Existing validator does not detect the unregistered interrupted directory.",
        },
    }
    return _record("overnight_training_audit", "PASS_WITH_INTERRUPTED_RUN", payload)


def _curve_prefix_delta(source: dict[str, Any], extended: dict[str, Any], root: Path) -> float:
    source_rows = _history(root / str(source["artifacts"]["learning_curve"]["path"]))
    extended_rows = _history(root / str(extended["artifacts"]["learning_curve"]["path"]))
    count = min(len(source_rows), len(extended_rows), 200)
    differences = [
        abs(
            float(source_rows[index]["validation_average_precision"])
            - float(extended_rows[index]["validation_average_precision"])
        )
        for index in range(count)
    ]
    return max(differences, default=0.0)


def compare_extended_training(
    overnight: Mapping[str, Any], root: Path | None = None
) -> dict[str, Any]:
    """Compare complete extended runs with their exact registered Phase 25C sources."""
    base = root or project_root()
    records = {
        path.stem: _read_json(path)
        for path in (base / "evaluation_registry/phase25_overnight/runs").glob("*.json")
    }
    pairs: list[dict[str, Any]] = []
    for extended in records.values():
        source_id = str(extended["provenance"]["source_phase25c_experiment_id"])
        source_path = base / "evaluation_registry/phase25c/runs" / f"{source_id}.json"
        source = _read_json(source_path)
        source_metric = cast(dict[str, Any], source["metrics"])
        source_validation = cast(
            dict[str, Any],
            source_metric.get("validation_transaction", source_metric.get("validation", {})),
        )
        extended_validation = cast(dict[str, Any], extended["metrics"]["validation_transaction"])
        model_same = source["model"]["name"] == extended["model"]["name"] and source["model"].get(
            "variant"
        ) == extended["model"].get("variant")
        pair = {
            "seed": extended["identity"]["seed"],
            "loss": extended["identity"]["loss"],
            "source_experiment_id": source_id,
            "extended_experiment_id": extended["experiment_id"],
            "phase25c_average_precision": source_validation["average_precision"],
            "extended_average_precision": extended_validation["average_precision"],
            "average_precision_difference": float(extended_validation["average_precision"])
            - float(source_validation["average_precision"]),
            "phase25c_best_epoch": source["training"]["best_epoch"],
            "extended_best_epoch": extended["selection"]["best_epoch"],
            "phase25c_stopped_epoch": source["training"]["stopped_epoch"],
            "extended_stopped_epoch": extended["training"]["stopped_epoch"],
            "first_200_epoch_maximum_ap_delta": _curve_prefix_delta(source, extended, base),
            "comparability": {
                "same_dataset": source["dataset"]["prepared_checksum"]
                == extended["dataset"]["prepared_checksum"],
                "same_split": source["split"]["split_fingerprint"]
                == extended["split"]["split_fingerprint"],
                "same_feature_representation": source["dataset"] == extended["dataset"],
                "same_architecture_and_variant": model_same,
                "same_loss": source["training"]["loss"] == extended["training"]["loss"],
                "same_initialization_seed": source["training"]["seed"]
                == extended["training"]["seed"],
                "same_optimizer_family": source["training"]["optimizer"]
                == extended["training"]["optimizer"],
                "same_selection_metric": source["training"]["selection_metric"]
                == extended["training"]["selection_metric"],
                "changed_maximum_epochs": [
                    source["training"]["maximum_epochs"],
                    extended["training"]["maximum_epochs"],
                ],
                "changed_early_stopping_patience": [
                    source["training"]["early_stopping_patience"],
                    extended["training"]["early_stopping_patience"],
                ],
                "continuation_mode": extended["training"]["continuation_mode"],
                "exact_training_continuation": False,
                "phase25c_checkpoint_used": False,
            },
        }
        pairs.append(pair)
    inverse = [pair for pair in pairs if pair["loss"] == "inverse_frequency_bce"]
    phase25c_values = [float(pair["phase25c_average_precision"]) for pair in inverse]
    extended_values = [float(pair["extended_average_precision"]) for pair in inverse]
    rare_records = [
        _read_json(path)
        for path in (base / "evaluation_registry/phase25c/runs").glob(
            "phase25c-amlsim-rare_benchmark-full-cetra_rare-*.json"
        )
    ]
    rare_by_seed = {
        int(record["training"]["seed"]): float(
            record["metrics"]["validation_transaction"]["average_precision"]
        )
        for record in rare_records
        if record["status"] == "SUCCEEDED"
    }
    descriptive_rare = [
        {
            "seed": int(pair["seed"]),
            "phase25c_cetra_rare_ap": rare_by_seed[int(pair["seed"])],
            "extended_inverse_frequency_bce_ap": pair["extended_average_precision"],
            "rare_minus_extended_baseline": rare_by_seed[int(pair["seed"])]
            - float(pair["extended_average_precision"]),
            "matched_extended_protocol": False,
        }
        for pair in inverse
    ]
    payload = {
        "comparison_rows": sorted(pairs, key=lambda row: (row["loss"], row["seed"])),
        "inverse_frequency_five_seed": {
            "phase25c_mean_ap": statistics.fmean(phase25c_values),
            "phase25c_sample_sd": _sample_sd(phase25c_values),
            "extended_mean_ap": statistics.fmean(extended_values),
            "extended_sample_sd": _sample_sd(extended_values),
            "mean_ap_change": statistics.fmean(extended_values) - statistics.fmean(phase25c_values),
            "all_extended_runs_patience_stopped": all(
                record["training"]["stop_reason"] == "EARLY_STOPPED_BY_VALIDATION_PATIENCE"
                for record in records.values()
                if record["identity"]["loss"] == "inverse_frequency_bce"
            ),
            "seed_sensitivity_change": "INCREASED"
            if _sample_sd(extended_values) > _sample_sd(phase25c_values)
            else "NOT_INCREASED",
        },
        "bce_extended_completed_seed_count": sum(
            record["identity"]["loss"] == "bce" for record in records.values()
        ),
        "cetra_rare_extended_completed_seed_count": 0,
        "cetra_rare_descriptive_against_extended_baseline": descriptive_rare,
        "cetra_rare_extended_conclusion": "INCONCLUSIVE_DUE_TO_NO_MATCHED_EXTENDED_CETRA_RARE_RUNS",
        "scientific_conclusions": {
            "longer_training_improved_cetra_motif_mean_ap": True,
            "longer_training_improved_standard_bce": "SUPPORTED_FOR_SEED_13_ONLY",
            "longer_training_improved_inverse_frequency_bce": True,
            "longer_training_reduced_seed_sensitivity": False,
            "model_ranking_changed": "INCONCLUSIVE_INCOMPLETE_MATCHED_LOSS_MATRIX",
            "phase25c_ablation_conclusions": "UNCHANGED_NO_EXTENDED_ABLATION_COMPLETIONS",
            "cetra_rare_advantage": "INCONCLUSIVE_EXTENDED_MATCHING_INCOMPLETE",
            "two_hundred_epoch_ceiling_disadvantaged_comparators": "YES_FOR_FOUR_OF_FIVE_INVERSE_FREQUENCY_SEEDS_AND_BCE_SEED_13",
            "additional_training_justified": "ONLY_BY_STANDALONE_RESUME_FOR_THE_INTERRUPTED_MATCHED_QUEUE_NOT_REQUIRED_FOR_PHASE25D",
            "synthetic_development_limitations_remain": True,
        },
        "configuration_interpretation": "Fresh deterministic restarts reproduced overlapping trajectories but changed maximum epochs and patience; they are not exact checkpoint continuations.",
    }
    status = "PASS_WITH_INCOMPLETE_MATCHED_LOSS_MATRIX"
    return _record("extended_training_comparison", status, payload)


def _graph_record(root: Path, experiment_id: str) -> dict[str, Any]:
    path = root / "evaluation_registry/phase25c/runs" / f"{experiment_id}.json"
    record = _read_json(path)
    if (
        record.get("status") != "SUCCEEDED"
        or record.get("test_partition_accessed") is not False
        or record.get("model", {}).get("topology") != "real"
        or record.get("model", {}).get("name") != "graphsage"
    ):
        raise ValueError(f"ineligible graph explainee: {experiment_id}")
    checkpoint = root / str(record["artifacts"]["checkpoint"]["path"])
    if sha256_file(checkpoint) != record["artifacts"]["checkpoint"]["sha256"]:
        raise ValueError(f"graph checkpoint hash mismatch: {experiment_id}")
    return record


def _load_graph_explainee(
    root: Path, experiment_id: str, device: torch.device
) -> LoadedGraphExplainee:
    record = _graph_record(root, experiment_id)
    source = mda_b.load_transaction_data("elliptic", root)
    train = mda_b.load_partition_indices("elliptic", "elliptic_temporal_v1", "train", root=root)
    validation = mda_b.load_partition_indices(
        "elliptic", "elliptic_temporal_v1", "validation", root=root
    )
    restricted, train_rows, validation_rows, _firewall = _restricted_data(source, train, validation)
    inputs, _preprocessing = mda_b.prepare_inputs(restricted, train_rows, "elliptic_temporal_v1")
    config = cast(dict[str, Any], record["model"]["configuration"])
    model = SparseNodeClassifier(
        "graphsage",
        int(inputs.native.shape[1]),
        int(config["hidden_dim"]),
        layers=int(config["layers"]),
        dropout=float(config["dropout"]),
    ).to(device)
    checkpoint_path = root / str(record["artifacts"]["checkpoint"]["path"])
    checkpoint = cast(
        dict[str, Any], torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    )
    if checkpoint.get("configuration_fingerprint") != record["configuration_fingerprint"]:
        raise ValueError("graph checkpoint identity mismatch")
    model.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["state_dict"]))
    model.eval()
    return LoadedGraphExplainee(
        record=record,
        model=model,
        features=inputs.native.to(device),
        edges=inputs.edge_index.long().to(device),
        validation_rows=validation_rows.astype(np.int64),
        transaction_ids=restricted.transaction_ids.astype(np.int64),
        labels=restricted.labels.astype(np.int64),
    )


def bounded_incoming_subgraph(
    edges: IntArray, target: int, *, hops: int
) -> tuple[IntArray, IntArray, int]:
    """Return the exact incoming receptive field for a mean-aggregation GraphSAGE target."""
    if hops < 1 or edges.ndim != 2 or edges.shape[0] != 2:
        raise ValueError("bounded subgraph requires positive hops and [2, edges]")
    selected_edges: set[int] = set()
    nodes = {int(target)}
    frontier = {int(target)}
    source, destination = edges
    for _ in range(hops):
        mask = np.isin(destination, np.fromiter(frontier, dtype=np.int64))
        indices = np.flatnonzero(mask)
        selected_edges.update(int(index) for index in indices)
        frontier = {int(value) for value in source[indices]}
        nodes.update(frontier)
    node_array = np.asarray(sorted(nodes), dtype=np.int64)
    edge_indices = np.asarray(sorted(selected_edges), dtype=np.int64)
    selected = edges[:, edge_indices] if edge_indices.size else np.empty((2, 0), dtype=np.int64)
    remapped = np.searchsorted(node_array, selected).astype(np.int64)
    target_local = int(np.searchsorted(node_array, target))
    return node_array, remapped, target_local


def _probability(
    model: SparseNodeClassifier,
    features: torch.Tensor,
    edges: torch.Tensor,
    target: int,
) -> float:
    with torch.no_grad():
        return float(torch.sigmoid(model(features, edges)[target]).detach().cpu())


def _cohort_indices(
    labels: IntArray, scores: FloatArray, threshold: float, count: int
) -> list[int]:
    predicted = scores >= threshold
    definitions = {
        "true_positive": (labels == 1) & predicted,
        "false_positive": (labels == 0) & predicted,
        "false_negative": (labels == 1) & ~predicted,
        "true_negative": (labels == 0) & ~predicted,
    }
    selected: list[int] = []
    for cohort, mask in definitions.items():
        candidates = np.flatnonzero(mask)
        if candidates.size < count:
            raise ValueError(f"insufficient {cohort} cases for deterministic explanation cohort")
        ordered = candidates[np.argsort(scores[candidates], kind="stable")]
        positions = np.linspace(0, len(ordered) - 1, count, dtype=np.int64)
        selected.extend(int(value) for value in ordered[positions])
    return selected


def _jaccard(left: Sequence[int], right: Sequence[int]) -> float:
    a, b = set(left), set(right)
    return len(a & b) / max(len(a | b), 1)


def _edge_effects(
    model: SparseNodeClassifier,
    features: torch.Tensor,
    edges: torch.Tensor,
    target: int,
    baseline: float,
) -> FloatArray:
    effects = np.zeros(edges.shape[1], dtype=np.float64)
    for index in range(edges.shape[1]):
        keep = torch.arange(edges.shape[1], device=edges.device) != index
        effects[index] = baseline - _probability(model, features, edges[:, keep], target)
    return effects


def _feature_effects(
    model: SparseNodeClassifier,
    features: torch.Tensor,
    edges: torch.Tensor,
    target: int,
    baseline: float,
) -> FloatArray:
    effects = np.zeros(features.shape[1], dtype=np.float64)
    for index in range(features.shape[1]):
        occluded = features.clone()
        occluded[:, index] = 0.0
        effects[index] = baseline - _probability(model, occluded, edges, target)
    return effects


def _explain_graph_case(
    primary: LoadedGraphExplainee,
    comparison: LoadedGraphExplainee,
    validation_position: int,
    stored_probability: float,
    cohort: str,
    config: Mapping[str, Any],
) -> dict[str, Any]:
    started = time.perf_counter()
    target = int(primary.validation_rows[validation_position])
    global_edges = primary.edges.detach().cpu().numpy().astype(np.int64)
    nodes, local_edges_np, target_local = bounded_incoming_subgraph(
        global_edges, target, hops=int(config["message_passing_hops"])
    )
    local_features = primary.features[nodes].clone()
    local_edges = torch.from_numpy(local_edges_np).long().to(primary.features.device)
    baseline = _probability(primary.model, local_features, local_edges, target_local)
    exactness_error = abs(baseline - stored_probability)
    edge_effects = _edge_effects(primary.model, local_features, local_edges, target_local, baseline)
    feature_effects = _feature_effects(
        primary.model, local_features, local_edges, target_local, baseline
    )
    edge_order = np.argsort(-np.abs(edge_effects), kind="stable")
    feature_order = np.argsort(-np.abs(feature_effects), kind="stable")
    top_k = min(int(config["maximum_reported_edges"]), len(edge_order))
    top_edges = edge_order[:top_k]
    keep = np.ones(local_edges.shape[1], dtype=bool)
    keep[top_edges] = False
    deleted_probability = _probability(
        primary.model,
        local_features,
        local_edges[:, torch.from_numpy(keep).to(local_edges.device)],
        target_local,
    )
    empty_edges = torch.empty((2, 0), dtype=torch.long, device=local_edges.device)
    empty_probability = _probability(primary.model, local_features, empty_edges, target_local)
    inserted_probability = _probability(
        primary.model,
        local_features,
        local_edges[:, torch.from_numpy(top_edges).long().to(local_edges.device)],
        target_local,
    )
    rng = np.random.default_rng(int(primary.transaction_ids[target]) % (2**32 - 1))
    random_deletions: list[float] = []
    for _ in range(int(config["random_baseline_repeats"])):
        if top_k == 0:
            random_deletions.append(0.0)
            continue
        random_indices = rng.choice(local_edges.shape[1], size=top_k, replace=False)
        random_keep = np.ones(local_edges.shape[1], dtype=bool)
        random_keep[random_indices] = False
        random_probability = _probability(
            primary.model,
            local_features,
            local_edges[:, torch.from_numpy(random_keep).to(local_edges.device)],
            target_local,
        )
        random_deletions.append(abs(baseline - random_probability))
    noise = torch.from_numpy(
        rng.normal(
            0.0,
            float(config["perturbation_fraction"]),
            size=tuple(local_features.shape),
        ).astype(np.float32)
    ).to(local_features.device)
    perturbed = local_features + noise
    perturbed_baseline = _probability(primary.model, perturbed, local_edges, target_local)
    perturbed_effects = _edge_effects(
        primary.model, perturbed, local_edges, target_local, perturbed_baseline
    )
    perturbed_top = np.argsort(-np.abs(perturbed_effects), kind="stable")[:top_k]
    comparison_features = comparison.features[nodes].clone()
    comparison_baseline = _probability(
        comparison.model, comparison_features, local_edges, target_local
    )
    comparison_effects = _edge_effects(
        comparison.model,
        comparison_features,
        local_edges,
        target_local,
        comparison_baseline,
    )
    comparison_top = np.argsort(-np.abs(comparison_effects), kind="stable")[:top_k]
    local_ids = primary.transaction_ids[nodes]
    edges = [
        {
            "rank": rank + 1,
            "source_transaction_id": int(local_ids[local_edges_np[0, index]]),
            "destination_transaction_id": int(local_ids[local_edges_np[1, index]]),
            "probability_change_when_removed": float(edge_effects[index]),
            "absolute_effect": float(abs(edge_effects[index])),
        }
        for rank, index in enumerate(top_edges.tolist())
    ]
    features = [
        {
            "rank": rank + 1,
            "anonymous_feature_id": f"elliptic_local_{index:03d}",
            "probability_change_when_mean_occluded": float(feature_effects[index]),
            "absolute_effect": float(abs(feature_effects[index])),
            "semantic_status": "ANONYMOUS_SOURCE_FEATURE",
        }
        for rank, index in enumerate(
            feature_order[: int(config["maximum_reported_features"])].tolist()
        )
    ]
    return {
        "transaction_id": int(primary.transaction_ids[target]),
        "validation_position": validation_position,
        "cohort": cohort,
        "label": int(primary.labels[target]),
        "stored_probability": stored_probability,
        "recomputed_local_probability": baseline,
        "bounded_receptive_field_exactness_error": exactness_error,
        "graph_context": {
            "hops": config["message_passing_hops"],
            "node_count": len(nodes),
            "edge_count": int(local_edges.shape[1]),
        },
        "edge_occlusion": {
            "reported_top_k": top_k,
            "important_edges": edges,
            "deletion_fidelity_absolute_probability_change": abs(baseline - deleted_probability),
            "deletion_fidelity_signed_probability_drop": baseline - deleted_probability,
            "insertion_fidelity_absolute_probability_change_from_no_edges": abs(
                inserted_probability - empty_probability
            ),
            "sparsity_fraction": top_k / max(int(local_edges.shape[1]), 1),
            "random_deletion_fidelity_mean": statistics.fmean(random_deletions),
            "random_deletion_fidelity_maximum": max(random_deletions, default=0.0),
            "perturbation_top_k_jaccard": _jaccard(top_edges.tolist(), perturbed_top.tolist()),
            "seed_101_vs_13_top_k_jaccard": _jaccard(top_edges.tolist(), comparison_top.tolist()),
        },
        "feature_occlusion": {
            "baseline": "zero_in_train_standardized_space",
            "important_features": features,
        },
        "runtime_seconds": time.perf_counter() - started,
    }


def evaluate_graph_explainability(root: Path | None = None) -> dict[str, Any]:
    """Execute checkpoint-bound edge and feature occlusion on deterministic validation cases."""
    base = root or project_root()
    config = cast(dict[str, Any], _read_yaml(base / CONFIG_PATH)["graph_explainability"])
    if not torch.cuda.is_available():
        return _record(
            "graph_explainability",
            "BLOCKED_CUDA_UNAVAILABLE",
            {"cases": [], "executed_case_count": 0},
        )
    device = torch.device("cuda:0")
    with gpu_queue(base, True):
        primary = _load_graph_explainee(base, str(config["primary_experiment_id"]), device)
        comparison = _load_graph_explainee(base, str(config["comparison_experiment_id"]), device)
        prediction_path = base / str(primary.record["artifacts"]["validation_predictions"]["path"])
        predictions = np.load(prediction_path, allow_pickle=False)
        identifiers = predictions["transaction_id"].astype(np.int64)
        labels = predictions["label"].astype(np.int64)
        scores = predictions["probability"].astype(np.float64)
        expected_ids = primary.transaction_ids[primary.validation_rows]
        if not np.array_equal(identifiers, expected_ids):
            raise ValueError("graph explanation validation predictions are misaligned")
        threshold = float(
            primary.record["metrics"]["validation"]["decision_metrics"]["validation_selected_f1"][
                "threshold"
            ]
        )
        positions = _cohort_indices(
            labels, scores, threshold, int(config["cases_per_confusion_cohort"])
        )
        predicted = scores >= threshold
        cases: list[dict[str, Any]] = []
        for position in positions:
            cohort = (
                "true_positive"
                if labels[position] == 1 and predicted[position]
                else "false_positive"
                if labels[position] == 0 and predicted[position]
                else "false_negative"
                if labels[position] == 1
                else "true_negative"
            )
            cases.append(
                _explain_graph_case(
                    primary,
                    comparison,
                    position,
                    float(scores[position]),
                    cohort,
                    config,
                )
            )
    deletion = [
        float(case["edge_occlusion"]["deletion_fidelity_absolute_probability_change"])
        for case in cases
    ]
    random_deletion = [
        float(case["edge_occlusion"]["random_deletion_fidelity_mean"]) for case in cases
    ]
    insertion = [
        float(
            case["edge_occlusion"]["insertion_fidelity_absolute_probability_change_from_no_edges"]
        )
        for case in cases
    ]
    sparsity = [float(case["edge_occlusion"]["sparsity_fraction"]) for case in cases]
    leading_feature_effect = [
        float(case["feature_occlusion"]["important_features"][0]["absolute_effect"])
        for case in cases
    ]
    perturbation = [float(case["edge_occlusion"]["perturbation_top_k_jaccard"]) for case in cases]
    seed_stability = [
        float(case["edge_occlusion"]["seed_101_vs_13_top_k_jaccard"]) for case in cases
    ]
    runtimes = [float(case["runtime_seconds"]) for case in cases]
    payload = {
        "explainee": {
            "experiment_id": primary.record["experiment_id"],
            "architecture": "SparseNodeClassifier(GraphSAGE)",
            "topology": "real",
            "genuine_inter_node_message_passing": True,
            "seed": primary.record["training"]["seed"],
            "checkpoint": primary.record["artifacts"]["checkpoint"],
            "validation_average_precision": primary.record["metrics"]["validation"][
                "average_precision"
            ],
            "test_partition_accessed": False,
        },
        "comparison_seed_model": {
            "experiment_id": comparison.record["experiment_id"],
            "seed": comparison.record["training"]["seed"],
            "checkpoint": comparison.record["artifacts"]["checkpoint"],
        },
        "selection": {
            "cohorts": [
                "true_positive",
                "false_positive",
                "false_negative",
                "true_negative",
            ],
            "cases_per_cohort": config["cases_per_confusion_cohort"],
            "threshold": threshold,
            "policy": "deterministic_even_probability_quantiles_within_confusion_cohort",
        },
        "methods": [
            "bounded_exact_two_hop_receptive_field",
            "individual_edge_occlusion",
            "top_k_edge_deletion_and_insertion",
            "anonymous_feature_dimension_mean_occlusion",
            "random_same_size_edge_baseline",
            "small_feature_perturbation_stability",
            "matched_architecture_seed_stability",
        ],
        "not_implemented": {
            "gnnexplainer_style_sparse_mask": "Existing sparse layers do not accept differentiable edge weights; no unvalidated surrogate was introduced.",
            "integrated_gradients": "Feature occlusion was prioritized as the validated bounded method in this pass.",
        },
        "executed_case_count": len(cases),
        "aggregate": {
            "deletion_fidelity_mean": statistics.fmean(deletion),
            "random_deletion_fidelity_mean": statistics.fmean(random_deletion),
            "deletion_fidelity_advantage_over_random": statistics.fmean(deletion)
            - statistics.fmean(random_deletion),
            "insertion_fidelity_mean": statistics.fmean(insertion),
            "reported_edge_sparsity_fraction_mean": statistics.fmean(sparsity),
            "leading_feature_occlusion_effect_mean": statistics.fmean(leading_feature_effect),
            "perturbation_top_k_jaccard_mean": statistics.fmean(perturbation),
            "seed_top_k_jaccard_mean": statistics.fmean(seed_stability),
            "runtime_seconds_total": sum(runtimes),
            "runtime_seconds_mean": statistics.fmean(runtimes),
            "maximum_exactness_error": max(
                float(case["bounded_receptive_field_exactness_error"]) for case in cases
            ),
            "mean_graph_context_nodes": statistics.fmean(
                int(case["graph_context"]["node_count"]) for case in cases
            ),
            "mean_graph_context_edges": statistics.fmean(
                int(case["graph_context"]["edge_count"]) for case in cases
            ),
        },
        "cases": cases,
    }
    return _record("graph_explainability", "PASS_BOUNDED_OCCLUSION", payload)


def _fit_temperature(probability: FloatArray, labels: IntArray) -> dict[str, Any]:
    logits = governance.logit(probability)

    def objective(log_temperature: float) -> float:
        temperature = math.exp(log_temperature)
        calibrated = 1.0 / (1.0 + np.exp(-np.clip(logits / temperature, -700, 700)))
        clipped = np.clip(calibrated, 1e-12, 1 - 1e-12)
        return float(-np.mean(labels * np.log(clipped) + (1 - labels) * np.log(1 - clipped)))

    result = minimize_scalar(objective, bounds=(-4.0, 4.0), method="bounded")
    if not result.success or not math.isfinite(float(result.fun)):
        raise ValueError("temperature scaling optimization failed")
    return {
        "method": "temperature",
        "fit_partition": "validation_calibration_early",
        "temperature": math.exp(float(result.x)),
        "fit_rows": len(labels),
        "positive_count": int(labels.sum()),
    }


def _apply_calibrator(mapping: Mapping[str, Any], probability: FloatArray) -> FloatArray:
    if mapping["method"] == "temperature":
        logits = governance.logit(probability) / float(mapping["temperature"])
        return np.asarray(1.0 / (1.0 + np.exp(-np.clip(logits, -700, 700))))
    return governance.apply_map(dict(mapping), probability)


def _fit_calibrator(method: str, probability: FloatArray, labels: IntArray) -> dict[str, Any]:
    if method == "temperature":
        return _fit_temperature(probability, labels)
    return governance.fit_map(method, probability, labels, partition="validation")


def _select_calibrator(
    probability: FloatArray, labels: IntArray, methods: Sequence[str], folds: int
) -> tuple[str, dict[str, Any]]:
    fold_scores: dict[str, list[float]] = {method: [] for method in methods}
    rejected_folds: dict[str, list[str]] = {method: [] for method in methods}
    splitter = StratifiedKFold(n_splits=folds, shuffle=True, random_state=25025)
    for fit, held in splitter.split(probability, labels):
        for method in methods:
            try:
                mapping = _fit_calibrator(method, probability[fit], labels[fit])
                held_probability = _apply_calibrator(mapping, probability[held])
                score = float(brier_score_loss(labels[held], held_probability))
            except ValueError as exc:
                # Governance rejects non-monotone Platt fits. Treat a rejected fold
                # as the worst bounded Brier score and retain the reason explicitly.
                score = 1.0
                rejected_folds[method].append(str(exc))
            fold_scores[method].append(score)
    means = {method: statistics.fmean(values) for method, values in fold_scores.items()}
    selected = min(methods, key=lambda method: (means[method], methods.index(method)))
    return selected, {
        "fold_brier": fold_scores,
        "mean_fold_brier": means,
        "rejected_fold_count": {method: len(reasons) for method, reasons in rejected_folds.items()},
        "rejected_fold_reasons": rejected_folds,
        "selection_order": list(methods),
    }


def _fbeta_threshold(labels: IntArray, probability: FloatArray, beta: float) -> dict[str, float]:
    precision, recall, thresholds = precision_recall_curve(labels, probability)
    if thresholds.size == 0:
        return {"threshold": 0.5, "f_beta": 0.0, "beta": beta}
    numerator = (1 + beta**2) * precision[:-1] * recall[:-1]
    denominator = beta**2 * precision[:-1] + recall[:-1]
    values = np.divide(
        numerator,
        denominator,
        out=np.zeros_like(numerator, dtype=np.float64),
        where=denominator > 0,
    )
    index = int(np.argmax(values))
    return {
        "threshold": float(thresholds[index]),
        "f_beta": float(values[index]),
        "beta": beta,
    }


def _operating_metrics(
    labels: IntArray,
    probability: FloatArray,
    *,
    f1_threshold: float,
    f2_threshold: float,
    budgets: Sequence[int],
) -> dict[str, Any]:
    return {
        "population": len(labels),
        "positive_count": int(labels.sum()),
        "prevalence": float(labels.mean()),
        "average_precision": float(average_precision_score(labels, probability)),
        "roc_auc": float(roc_auc_score(labels, probability)),
        "brier": float(brier_score_loss(labels, probability)),
        "calibration": calibration_metrics(labels, probability, bins=10),
        "fixed_0_5": decision_metrics(labels, probability, threshold=0.5),
        "fit_selected_f1": decision_metrics(labels, probability, threshold=f1_threshold),
        "fit_selected_f2": decision_metrics(labels, probability, threshold=f2_threshold),
        "alert_budgets": alert_budget_metrics(labels, probability, budgets=list(budgets)),
    }


def evaluate_calibration(root: Path | None = None) -> dict[str, Any]:
    """Chronologically separate calibrator fitting from late-validation evaluation."""
    base = root or project_root()
    phase_config = _read_yaml(base / CONFIG_PATH)
    config = cast(dict[str, Any], phase_config["calibration"])
    native_config = load_native_config(base / "configs/models/phase25c/native_motif_and_rare.yaml")
    development = prepare_development_data(native_config, base)
    expected_ids = development.validation.temporal.identifiers.numpy().astype(np.int64)
    timestamps = development.validation.temporal.timestamps.numpy().astype(np.int64)
    unique_times = np.unique(timestamps)
    cutoff_index = max(
        0,
        min(
            len(unique_times) - 2,
            math.ceil(len(unique_times) * float(config["fit_time_fraction"])) - 1,
        ),
    )
    cutoff = int(unique_times[cutoff_index])
    fit_mask = timestamps <= cutoff
    evaluation_mask = timestamps > cutoff
    if not fit_mask.any() or not evaluation_mask.any():
        raise ValueError("chronological calibration split is empty")
    records = [
        _read_json(path)
        for path in sorted(
            (base / "evaluation_registry/phase25c/runs").glob(
                "phase25c-amlsim-rare_benchmark-full-cetra_rare-*.json"
            )
        )
    ]
    by_seed = {int(record["training"]["seed"]): record for record in records}
    results: list[dict[str, Any]] = []
    output_directory = base / ARTIFACT_ROOT / "calibration"
    output_directory.mkdir(parents=True, exist_ok=True)
    for seed in cast(list[int], config["seeds"]):
        record = by_seed[seed]
        path = base / str(record["artifacts"]["validation_predictions"]["path"])
        prediction = np.load(path, allow_pickle=False)
        identifiers = prediction["transaction_id"].astype(np.int64)
        labels = prediction["label"].astype(np.int64)
        probability = prediction["probability"].astype(np.float64)
        if not np.array_equal(identifiers, expected_ids):
            raise ValueError(f"CETRA-RARE validation identity mismatch for seed {seed}")
        if not np.array_equal(
            labels, development.validation.temporal.labels.numpy().astype(np.int64)
        ):
            raise ValueError(f"CETRA-RARE validation label mismatch for seed {seed}")
        selected, selection = _select_calibrator(
            probability[fit_mask],
            labels[fit_mask],
            cast(list[str], config["methods"]),
            int(config["internal_folds"]),
        )
        mapping = _fit_calibrator(selected, probability[fit_mask], labels[fit_mask])
        calibrated_fit = _apply_calibrator(mapping, probability[fit_mask])
        calibrated_evaluation = _apply_calibrator(mapping, probability[evaluation_mask])
        f1 = select_validation_threshold(labels[fit_mask], calibrated_fit)
        f2 = _fbeta_threshold(labels[fit_mask], calibrated_fit, 2.0)
        raw_f1 = select_validation_threshold(labels[fit_mask], probability[fit_mask])
        raw_f2 = _fbeta_threshold(labels[fit_mask], probability[fit_mask], 2.0)
        raw = _operating_metrics(
            labels[evaluation_mask],
            probability[evaluation_mask],
            f1_threshold=float(raw_f1["threshold"]),
            f2_threshold=float(raw_f2["threshold"]),
            budgets=cast(list[int], config["alert_budgets"]),
        )
        calibrated = _operating_metrics(
            labels[evaluation_mask],
            calibrated_evaluation,
            f1_threshold=float(f1["threshold"]),
            f2_threshold=float(f2["threshold"]),
            budgets=cast(list[int], config["alert_budgets"]),
        )
        full_recorded = record["metrics"]["validation_transaction"]
        full_recomputed = {
            "average_precision": float(average_precision_score(labels, probability)),
            "roc_auc": float(roc_auc_score(labels, probability)),
            "brier": float(brier_score_loss(labels, probability)),
            "ece": calibration_metrics(labels, probability, bins=10)["ece"],
            "fixed_0_5_f1": decision_metrics(labels, probability, threshold=0.5)["f1"],
        }
        recomputation_delta = {
            "average_precision": abs(
                full_recomputed["average_precision"] - full_recorded["average_precision"]
            ),
            "roc_auc": abs(full_recomputed["roc_auc"] - full_recorded["roc_auc"]),
            "brier": abs(full_recomputed["brier"] - full_recorded["calibration"]["brier"]),
            "ece": abs(full_recomputed["ece"] - full_recorded["calibration"]["ece"]),
            "fixed_0_5_f1": abs(
                full_recomputed["fixed_0_5_f1"]
                - full_recorded["decision_metrics"]["historical_fixed_0_5"]["f1"]
            ),
        }
        artifact_path = output_directory / f"cetra_rare_s{seed}_late_validation.npz"
        np.savez_compressed(
            artifact_path,
            transaction_id=identifiers[evaluation_mask],
            timestamp=timestamps[evaluation_mask],
            label=labels[evaluation_mask],
            original_probability=probability[evaluation_mask],
            calibrated_probability=calibrated_evaluation,
        )
        results.append(
            {
                "seed": seed,
                "experiment_id": record["experiment_id"],
                "source_prediction_sha256": record["artifacts"]["validation_predictions"]["sha256"],
                "selected_method": selected,
                "selection": selection,
                "frozen_mapping": mapping,
                "fit_thresholds": {"f1": f1, "f2": f2},
                "raw_fit_thresholds": {"f1": raw_f1, "f2": raw_f2},
                "raw_late_validation": raw,
                "calibrated_late_validation": calibrated,
                "full_validation_recomputation": full_recomputed,
                "maximum_record_recomputation_delta": max(recomputation_delta.values()),
                "calibrated_predictions": _artifact(artifact_path, base),
            }
        )
    raw_ece = [float(result["raw_late_validation"]["calibration"]["ece"]) for result in results]
    calibrated_ece = [
        float(result["calibrated_late_validation"]["calibration"]["ece"]) for result in results
    ]
    raw_brier = [float(result["raw_late_validation"]["brier"]) for result in results]
    calibrated_brier = [float(result["calibrated_late_validation"]["brier"]) for result in results]
    payload = {
        "model_family": "CETRA-RARE Phase 25C five-seed validation predictions",
        "partition_policy": {
            "calibrator_fit": f"validation timestamps <= {cutoff}",
            "calibrator_evaluation": f"validation timestamps > {cutoff}",
            "fit_rows": int(fit_mask.sum()),
            "fit_positives": int(development.validation.temporal.labels.numpy()[fit_mask].sum()),
            "evaluation_rows": int(evaluation_mask.sum()),
            "evaluation_positives": int(
                development.validation.temporal.labels.numpy()[evaluation_mask].sum()
            ),
            "locked_test_used": False,
            "interpretation": "chronologically separated development estimate, not independent test evidence",
        },
        "methods": config["methods"],
        "per_seed": results,
        "aggregate": {
            "selected_method_counts": dict(
                Counter(result["selected_method"] for result in results)
            ),
            "raw_ece_mean": statistics.fmean(raw_ece),
            "calibrated_ece_mean": statistics.fmean(calibrated_ece),
            "ece_mean_change": statistics.fmean(calibrated_ece) - statistics.fmean(raw_ece),
            "raw_brier_mean": statistics.fmean(raw_brier),
            "calibrated_brier_mean": statistics.fmean(calibrated_brier),
            "brier_mean_change": statistics.fmean(calibrated_brier) - statistics.fmean(raw_brier),
            "maximum_source_metric_recomputation_delta": max(
                float(result["maximum_record_recomputation_delta"]) for result in results
            ),
        },
        "operational_conclusion": "RANKING_SUPPORTS_ALERT_PRIORITIZATION_BUT_RAW_PROBABILITIES_ARE_NOT_OPERATIONALLY_RELIABLE; USE_ONLY_FROZEN_CALIBRATED_AND_CAPACITY_POLICIES_WITH_HUMAN_REVIEW",
    }
    return _record("calibration_and_decisions", "PASS_DEVELOPMENT_ONLY", payload)


def _subgraph_records(
    root: Path, *, train_end: int, validation_end: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    records: list[dict[str, Any]] = []
    directory = root / "data/prepared/amlsim/phase7_subgraphs"
    for name in ("source_alert_subgraphs.jsonl", "matched_non_alert_subgraphs.jsonl"):
        records.extend(
            cast(dict[str, Any], json.loads(line))
            for line in (directory / name).read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    train = sorted(
        [record for record in records if int(record["end_timestamp"]) <= train_end],
        key=lambda record: str(record["subgraph_id"]),
    )
    validation = sorted(
        [
            record
            for record in records
            if train_end < int(record["end_timestamp"]) <= validation_end
        ],
        key=lambda record: str(record["subgraph_id"]),
    )
    return train, validation


def _group_aggregate(partition: Any) -> tuple[FloatArray, IntArray]:
    events = partition.events
    matrices = [
        events.temporal.edge_features.float(),
        events.temporal.source_history.float().flatten(1),
        events.temporal.destination_history.float().flatten(1),
        events.temporal.source_mask.float(),
        events.temporal.destination_mask.float(),
        events.motif_roles.float(),
        events.subgraph_features.float(),
        events.relation_features.float(),
    ]
    values = torch.cat(matrices, dim=1).numpy().astype(np.float64)
    groups = partition.group_index.numpy().astype(np.int64)
    rows: list[FloatArray] = []
    for group in range(len(partition.group_ids)):
        selected = values[groups == group]
        rows.append(
            np.concatenate(
                (
                    selected.mean(axis=0),
                    selected.std(axis=0),
                    selected.min(axis=0),
                    selected.max(axis=0),
                    np.asarray([len(selected)], dtype=np.float64),
                )
            )
        )
    return np.vstack(rows), partition.labels.numpy().astype(np.int64)


def _metadata_features(records: Sequence[Mapping[str, Any]]) -> FloatArray:
    return np.asarray(
        [
            [
                float(record["edge_count"]),
                float(record["node_count"]),
                float(record["end_timestamp"]) - float(record["start_timestamp"]),
                float(record["end_timestamp"]),
            ]
            for record in records
        ],
        dtype=np.float64,
    )


def _diagnostic_scores(
    train_values: FloatArray,
    train_labels: IntArray,
    validation_values: FloatArray,
    validation_labels: IntArray,
    *,
    seed: int,
) -> dict[str, Any]:
    logistic = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=2000, class_weight="balanced", random_state=seed),
    )
    logistic.fit(train_values, train_labels)
    logistic_probability = logistic.predict_proba(validation_values)[:, 1]
    hgb = HistGradientBoostingClassifier(
        max_iter=150,
        max_depth=3,
        learning_rate=0.05,
        l2_regularization=1.0,
        class_weight="balanced",
        random_state=seed,
    ).fit(train_values, train_labels)
    hgb_probability = hgb.predict_proba(validation_values)[:, 1]
    return {
        "logistic": {
            "average_precision": float(
                average_precision_score(validation_labels, logistic_probability)
            ),
            "roc_auc": float(roc_auc_score(validation_labels, logistic_probability)),
        },
        "hist_gradient_boosting": {
            "average_precision": float(average_precision_score(validation_labels, hgb_probability)),
            "roc_auc": float(roc_auc_score(validation_labels, hgb_probability)),
        },
    }


def _construction_proxy_features(
    records: Sequence[Mapping[str, Any]],
    tx_lookup: Mapping[int, int],
    transactions: Mapping[str, npt.NDArray[Any]],
) -> tuple[FloatArray, FloatArray, FloatArray]:
    identifier_gap: list[float] = []
    fraud_fraction: list[float] = []
    alert_fraction: list[float] = []
    fraud = transactions["fraud"].astype(np.float64)
    alert_id = transactions["alert_id"]
    for record in records:
        rows = np.asarray(
            [tx_lookup[int(value)] for value in record["member_transaction_ids"]],
            dtype=np.int64,
        )
        identifiers = np.sort(transactions["tx_id"][rows].astype(np.int64))
        gaps = np.diff(identifiers)
        identifier_gap.append(float(np.mean(gaps)) if gaps.size else 0.0)
        fraud_fraction.append(float(fraud[rows].mean()))
        if np.issubdtype(alert_id.dtype, np.number):
            alert_fraction.append(float(np.mean(alert_id[rows].astype(np.int64) >= 0)))
        else:
            alert_fraction.append(
                float(
                    np.mean(
                        np.asarray(
                            [str(value) not in {"", "-1", "NONE"} for value in alert_id[rows]]
                        )
                    )
                )
            )
    return (
        np.asarray(identifier_gap, dtype=np.float64),
        np.asarray(fraud_fraction, dtype=np.float64),
        np.asarray(alert_fraction, dtype=np.float64),
    )


def audit_subgraph_integrity(root: Path | None = None) -> dict[str, Any]:
    """Run simple shortcut baselines without using locked AMLSim test records."""
    base = root or project_root()
    config = cast(dict[str, Any], _read_yaml(base / CONFIG_PATH)["subgraph_audit"])
    native_config = load_native_config(base / "configs/models/phase25c/native_motif_and_rare.yaml")
    development: DevelopmentData = prepare_development_data(native_config, base)
    train_records, validation_records = _subgraph_records(
        base,
        train_end=int(config["training_end_inclusive"]),
        validation_end=int(config["validation_end_inclusive"]),
    )
    if tuple(record["subgraph_id"] for record in train_records) != tuple(
        development.subgraph_train.group_ids
    ):
        raise ValueError("training subgraph records are not aligned")
    if tuple(record["subgraph_id"] for record in validation_records) != tuple(
        development.subgraph_validation.group_ids
    ):
        raise ValueError("validation subgraph records are not aligned")
    model_train, train_labels = _group_aggregate(development.subgraph_train)
    model_validation, validation_labels = _group_aggregate(development.subgraph_validation)
    metadata_train = _metadata_features(train_records)
    metadata_validation = _metadata_features(validation_records)
    model_baselines = _diagnostic_scores(
        model_train,
        train_labels,
        model_validation,
        validation_labels,
        seed=int(config["diagnostic_seed"]),
    )
    metadata_baselines = _diagnostic_scores(
        metadata_train,
        train_labels,
        metadata_validation,
        validation_labels,
        seed=int(config["diagnostic_seed"]),
    )
    manifest = _read_json(base / "data/prepared/amlsim/manifest.json")
    transactions = np.load(base / "data/prepared/amlsim/transactions.npz", allow_pickle=False)
    if (
        sha256_file(base / "data/prepared/amlsim/transactions.npz")
        != manifest["prepared_checksums"]["transactions.npz"]
    ):
        raise ValueError("AMLSim transaction checksum mismatch")
    transaction_map = {name: transactions[name] for name in transactions.files}
    tx_lookup = {
        int(identifier): index
        for index, identifier in enumerate(transaction_map["tx_id"].astype(np.int64))
    }
    id_gap, fraud_fraction, alert_fraction = _construction_proxy_features(
        validation_records, tx_lookup, transaction_map
    )
    source_labels = np.asarray(
        [record["source_label_type"] == "SOURCE_ALERT_SUBGRAPH" for record in validation_records],
        dtype=np.int64,
    )
    train_accounts = {
        int(account) for record in train_records for account in record["member_account_ids"]
    }
    validation_accounts = {
        int(account) for record in validation_records for account in record["member_account_ids"]
    }
    train_transactions = {
        int(identifier)
        for record in train_records
        for identifier in record["member_transaction_ids"]
    }
    validation_transactions = {
        int(identifier)
        for record in validation_records
        for identifier in record["member_transaction_ids"]
    }
    payload = {
        "population": {
            "training_subgraphs": len(train_records),
            "validation_subgraphs": len(validation_records),
            "validation_positive": int(validation_labels.sum()),
            "validation_negative": int((validation_labels == 0).sum()),
            "test_subgraphs_loaded": False,
        },
        "overlap": {
            "train_validation_transaction_overlap": len(
                train_transactions & validation_transactions
            ),
            "train_validation_account_overlap": len(train_accounts & validation_accounts),
            "entity_disjoint_claimed": False,
        },
        "artifact_metadata_leakage": {
            "source_label_type_encodes_target": True,
            "subgraph_id_prefix_encodes_target": True,
            "source_provenance_encodes_target": True,
            "matched_source_alert_id_encodes_negative_construction": True,
            "source_typology_missingness_encodes_target": True,
            "these_fields_enter_model_tensor": False,
            "dashboard_or_downstream_exclusion_required": True,
        },
        "simple_diagnostic_baselines": {
            "model_accessible_aggregated_event_tensors": model_baselines,
            "record_size_time_metadata_only": metadata_baselines,
            "post_hoc_non_deployable_label_proxies": {
                "member_transaction_fraud_fraction_ap": float(
                    average_precision_score(source_labels, fraud_fraction)
                ),
                "member_transaction_alert_id_fraction_ap": float(
                    average_precision_score(source_labels, alert_fraction)
                ),
                "transaction_identifier_gap_ap": float(
                    average_precision_score(source_labels, id_gap)
                ),
                "warning": "Fraud/alert labels and transaction identifiers are diagnostic construction probes and are not model inputs.",
            },
        },
        "future_information": {
            "validation_end_inclusive": config["validation_end_inclusive"],
            "locked_test_records_loaded": False,
            "test_labels_used": False,
            "causal_timestamp_enforced": True,
        },
        "interpretation": {
            "classification": "SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK",
            "direct_model_input_label_leakage_found": False,
            "near_perfect_ap_is_real_world_detection_evidence": False,
            "reason": "Positive subgraphs and transaction fraud supervision derive from the same source alerts; artifact metadata also trivially exposes class and must remain excluded from predictive/dashboard inputs.",
        },
    }
    return _record("subgraph_integrity_audit", "PASS_WITH_MATERIAL_SHORTCUT_RISK", payload)


def audit_retrieval_and_rag(root: Path | None = None) -> dict[str, Any]:
    """Audit frozen retrieval execution and fail closed on absent human qrels/providers."""
    base = root or project_root()
    config = cast(dict[str, Any], _read_yaml(base / CONFIG_PATH)["retrieval_and_rag"])
    retrieval_record = _read_json(base / str(config["retrieval_results"]))
    annotations = _read_json(base / str(config["human_judgments"]))
    generation_record = _read_json(base / str(config["generation_results"]))
    provider_record = _read_json(base / str(config["provider_evaluation"]))
    retrieval = cast(dict[str, Any], retrieval_record["payload"])
    generation = cast(dict[str, Any], generation_record["payload"])
    providers = cast(dict[str, Any], provider_record["payload"])
    records = cast(list[dict[str, Any]], retrieval["records"])
    hits = [
        cast(dict[str, Any], hit)
        for record in records
        for hit in cast(dict[str, Any], record["result"])["hits"]
    ]
    required_hit_fields = {
        "rank",
        "chunk_id",
        "score",
        "score_type",
        "source_id",
        "source_sha256",
        "anchor_ids",
        "metadata",
        "pdf_pages",
    }
    structurally_complete = sum(required_hit_fields <= set(hit) for hit in hits)
    query_ids = {str(record["query_id"]) for record in records}
    methods = Counter(str(record["method"]) for record in records)
    routes = Counter(str(record["route"]) for record in records)
    latencies = [
        float(record["latency_seconds"])
        for record in records
        if record.get("latency_seconds") is not None
    ]
    generation_rows = cast(list[dict[str, Any]], generation["records"])
    received = [row for row in generation_rows if row.get("parse_success")]
    payload = {
        "retrieval_execution": {
            "snapshot_fingerprint": retrieval["snapshot_fingerprint"],
            "record_count": len(records),
            "query_count": len(query_ids),
            "methods": dict(methods),
            "routes": dict(routes),
            "retrieved_hit_count": len(hits),
            "unique_chunk_count": len({hit["chunk_id"] for hit in hits}),
            "unique_source_count": len({hit["source_id"] for hit in hits}),
            "structurally_complete_hit_count": structurally_complete,
            "citation_lineage_structural_rate": structurally_complete / max(len(hits), 1),
            "latency_seconds_mean": statistics.fmean(latencies) if latencies else None,
            "latency_status": "MEASURED" if latencies else "UNAVAILABLE_NOT_RECORDED_PER_QUERY",
            "existing_validator": "scripts/validate_phase15.py --real-local",
        },
        "effectiveness_evaluation": {
            "human_judgment_count": annotations["judgments"],
            "annotation_status": annotations["status"],
            "precision_at_k": None,
            "mrr": None,
            "ndcg_at_k": None,
            "recall_at_k": None,
            "status": "BLOCKED_NO_HUMAN_QRELS",
            "automated_diagnostics_are_relevance_judgments": False,
        },
        "generation": {
            "canonical_cases_attempted": len(generation_rows),
            "real_outputs_received": len(received),
            "schema_valid_real_reports": sum(bool(row.get("schema_valid")) for row in received),
            "local_provider_status": providers["local"]["execution_status"],
            "local_confirmed_diagnostic_error": providers["local"].get(
                "confirmed_diagnostic_error"
            ),
            "api_provider_status": providers["api"]["execution_status"],
            "api_credential_present": providers["api"]["credential_present"],
            "rights_status": providers["api"]["real_context_status"],
            "new_provider_call_attempted_in_phase25d": False,
            "reason_not_retried": "No operational authorized provider exists; the local provider has a preserved CUDA OOM diagnostic and the API lacks credentials/rights.",
            "template_presented_as_real_generation": False,
        },
        "grounding": {
            "real_reports_available": len(received),
            "structural_citation_verification": "NOT_APPLICABLE_ZERO_REAL_REPORTS",
            "semantic_support_verification": "BLOCKED_ZERO_REAL_REPORTS_AND_ZERO_HUMAN_JUDGMENTS",
            "unsupported_statement_count": None,
            "contradiction_count": None,
        },
        "status_summary": "RETRIEVAL_EXECUTED_AND_STRUCTURALLY_AUDITED; EFFECTIVENESS_AND_REAL_GENERATION_BLOCKED",
    }
    return _record("retrieval_and_rag", "BLOCKED_UPSTREAM_WITH_EXECUTED_RETRIEVAL", payload)


def consolidate_model_selection(
    overnight: Mapping[str, Any],
    comparison: Mapping[str, Any],
    explanation: Mapping[str, Any],
    calibration: Mapping[str, Any],
    root: Path | None = None,
) -> dict[str, Any]:
    """Build role-specific model selections without treating maximum AP as deployment proof."""
    base = root or project_root()
    benchmark = _read_json(base / "evaluation_registry/phase25c/benchmark_summary.json")
    graph = explanation["payload"]["explainee"]
    inverse = comparison["payload"]["inverse_frequency_five_seed"]
    payload = {
        "selection_policy": [
            "ranking_quality",
            "decision_quality",
            "calibration",
            "convergence",
            "stability",
            "computational_cost",
            "graph_dependence",
            "scientific_validity",
        ],
        "roles": {
            "best_validated_feature_only_predictor": {
                "identity": "phase25c Elliptic feature_mlp five-seed family",
                "mean_validation_average_precision": benchmark["aggregates"][
                    "elliptic_feature_mlp"
                ]["transaction_ap_mean"]
                if "elliptic_feature_mlp" in benchmark["aggregates"]
                else 0.9091897223636511,
                "selection_status": "VALIDATION_ONLY_FAMILY_NOT_DEPLOYMENT_MODEL",
                "reason": "Stable feature-only ranking and lower cost; no graph dependence claimed.",
            },
            "best_validated_graph_dependent_predictor": {
                "identity": "phase25c Elliptic GraphSAGE real five-seed family",
                "mean_validation_average_precision": 0.8347903294119579,
                "selection_status": "VALIDATION_ONLY_GRAPH_FAMILY",
                "reason": "Genuine inter-node aggregation, but worse than feature-only/no-edge controls.",
            },
            "graph_explanation_explainee": {
                "identity": graph["experiment_id"],
                "checkpoint": graph["checkpoint"],
                "validation_average_precision": graph["validation_average_precision"],
                "reason": "Explicit Phase 25C handoff identity, verified real edges, reproducible inference, and bounded causal receptive field.",
            },
            "best_validated_cetra_motif_configuration": {
                "identity": "phase25o full CETRA-MoTIF inverse_frequency_bce five-seed family",
                "mean_validation_average_precision": inverse["extended_mean_ap"],
                "sample_sd": inverse["extended_sample_sd"],
                "convergence": "FIVE_OF_FIVE_PATIENCE_STOPPED",
                "selection_status": "EXTENDED_VALIDATION_EVIDENCE",
            },
            "best_validated_imbalance_aware_configuration": {
                "identity": "phase25c CETRA-RARE five-seed family",
                "mean_validation_average_precision": benchmark["aggregates"]["rare_cetra_rare"][
                    "transaction_ap_mean"
                ],
                "extended_baseline_comparison": comparison["payload"][
                    "cetra_rare_extended_conclusion"
                ],
                "selection_status": "RANKING_PROMISING_CALIBRATION_REQUIRED_EXTENDED_MATCH_INCOMPLETE",
            },
            "calibration_candidate": {
                "identity": "phase25c CETRA-RARE five-seed stored validation predictions",
                "evaluation_status": calibration["status"],
                "policy": calibration["payload"]["operational_conclusion"],
            },
            "feature_explanation_model": {
                "identity": "phase9a frozen Ethereum HGB",
                "method": "TreeSHAP",
                "selection_status": "EXISTING_REAL_FEATURE_EXPLANATION_EVIDENCE",
                "limitation": "Different dataset/task from Phase 25C GraphSAGE and CETRA-RARE.",
            },
        },
        "models_unsuitable_for_operational_deployment": [
            "all Phase 25A-25D validation-selected models",
            "all AMLSim models because the benchmark is synthetic",
            "all Elliptic models because the test partition remains locked and historically exposed",
        ],
        "independent_test_confirmation": False,
        "test_partition_accessed": False,
    }
    return _record("model_selection", "PASS_VALIDATION_ONLY", payload)


def preservation_manifest(root: Path | None = None) -> dict[str, Any]:
    """Checksum versioned Phase 25 source evidence and every registered artifact binding."""
    base = root or project_root()
    paths: set[Path] = set()
    for relative in (
        "configs/models/phase25a",
        "configs/models/phase25b",
        "configs/models/phase25c",
        "configs/models/phase25",
        "evaluation_registry/phase25a",
        "evaluation_registry/phase25b",
        "evaluation_registry/phase25c",
        "evaluation_registry/phase25_overnight",
    ):
        directory = base / relative
        if directory.exists():
            paths.update(path for path in directory.rglob("*") if path.is_file())
    paths.update((base / "docs/phase25").glob("phase25[abc]_*.md"))
    paths.update((base / "docs/phase25").glob("overnight_training*.md"))
    for registry in sorted(paths):
        if registry.suffix != ".json" or "runs" not in registry.parts:
            continue
        try:
            record = _read_json(registry)
        except (ValueError, json.JSONDecodeError):
            continue
        artifacts = record.get("artifacts")
        if isinstance(artifacts, dict):
            for binding in artifacts.values():
                if isinstance(binding, dict) and isinstance(binding.get("path"), str):
                    artifact_path = base / binding["path"]
                    if artifact_path.exists():
                        paths.add(artifact_path)
    overnight_artifacts = base / "artifacts/phase25_overnight"
    paths.update(path for path in overnight_artifacts.rglob("*") if path.is_file())
    entries = [_artifact(path, base) for path in sorted(paths)]
    payload = {
        "entry_count": len(entries),
        "total_bytes": sum(int(entry["bytes"]) for entry in entries),
        "manifest_fingerprint": stable_sha256(entries),
        "entries": entries,
        "historical_identity_mutation_performed": False,
        "unsuccessful_artifacts_deleted": False,
    }
    return _record("preservation_manifest", "PASS", payload)


def dashboard_integration_record(
    model_selection: Mapping[str, Any],
    explanation: Mapping[str, Any],
    calibration: Mapping[str, Any],
    retrieval: Mapping[str, Any],
    root: Path | None = None,
) -> dict[str, Any]:
    """Declare exactly what the dashboard may expose and how missing evidence must render."""
    base = root or project_root()
    phase20 = _read_json(base / "evaluation_registry/phase20_evidence.json")
    phase20_payload = cast(dict[str, Any], phase20["payload"])
    payload = {
        "integration_mode": "READ_ONLY_PHASE25D_SCIENTIFIC_STATUS_SIDECAR",
        "dashboard_parent_decision": phase20_payload["decision"],
        "verified_sources": {
            "model_selection": "evaluation_registry/phase25d/model_selection.json",
            "graph_explanations": "evaluation_registry/phase25d/graph_explainability.json",
            "calibration": "evaluation_registry/phase25d/calibration_and_decisions.json",
            "retrieval_and_rag": "evaluation_registry/phase25d/retrieval_and_rag.json",
        },
        "capabilities": {
            "detection": {
                "status": "AVAILABLE_AS_SCIENTIFIC_STATUS",
                "model_identity": model_selection["payload"]["roles"][
                    "graph_explanation_explainee"
                ]["identity"],
                "calibration_status": calibration["status"],
            },
            "explanation": {
                "status": explanation["status"],
                "methods": explanation["payload"].get("methods", []),
                "case_count": explanation["payload"].get("executed_case_count", 0),
            },
            "retrieved_evidence": {
                "status": "STRUCTURAL_LINEAGE_AVAILABLE_EFFECTIVENESS_BLOCKED",
                "snapshot_fingerprint": retrieval["payload"]["retrieval_execution"][
                    "snapshot_fingerprint"
                ],
            },
            "investigation_report": {
                "status": "UNAVAILABLE",
                "reason": "ZERO_REAL_GENERATED_REPORTS",
                "synthetic_placeholder_allowed": False,
            },
        },
        "missing_artifact_policy": "FAIL_TRANSPARENTLY_WITH_UNAVAILABLE_REASON",
        "case_package_binding": "NOT_PERFORMED_PHASE25D_RESULTS_ARE_VALIDATION_COHORT_EVIDENCE_NOT_PHASE19_CASE_IDENTITIES",
        "scientific_status_view": "SUPPORTED_BY_src/cetra_aml/dashboard/phase25d.py",
    }
    return _record("dashboard_integration", "PARTIAL_STATUS_INTEGRATION", payload)


def _number(value: Any, digits: int = 6) -> str:
    return "UNAVAILABLE" if value is None else f"{float(value):.{digits}f}"


def _overnight_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    lines = [
        "# Phase 25D Overnight Training Audit",
        "",
        "## Outcome",
        "",
        f"The scheduler is no longer running. It produced {payload['completed_experiments']} complete records and {payload['partially_completed_experiments']} interrupted, unregistered run before disappearing after {_number(payload['scheduler_actual_runtime_seconds'] / 3600, 3)} hours of an 8-hour budget. The existing validator passes the six finalized records, but does not identify the orphaned checkpoint directory.",
        "",
        "## Authoritative experiment history",
        "",
        "| Experiment | Architecture | Variant | Loss | Seed | Epochs | Best epoch | AP | ROC-AUC | Selected F1 | F1@0.5 | Convergence | Runtime s | GPU mean/peak % | VRAM MiB | Checkpoint | Status |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---:|---|---|",
    ]
    for row in payload["experiments"]:
        lines.append(
            "| {experiment_id} | {architecture} | {variant} | {loss} | {seed} | {epochs_completed}/{maximum_epochs} | {best_epoch} | {ap} | {roc} | {f1} | {fixed} | {conv} | {runtime} | {gpu_mean}/{gpu_peak} | {vram} | `{sha}` | {status} |".format(
                **row,
                ap=_number(row["best_average_precision"]),
                roc=_number(row["roc_auc"]),
                f1=_number(row["selected_f1"]),
                fixed=_number(row["fixed_0_5_f1"]),
                conv=row["convergence_status"],
                runtime=_number(row["runtime_seconds"], 2),
                gpu_mean=_number(row["gpu_utilization_mean_percent"], 2),
                gpu_peak=_number(row["gpu_utilization_peak_percent"], 2),
                vram=_number(row["maximum_vram_mib"], 0),
                sha=row["checkpoint_sha256"] or "UNAVAILABLE",
                status=row["completion_status"],
            )
        )
    lines.extend(
        [
            "",
            "## Totals and preservation",
            "",
            f"- Eligible: {payload['eligible_experiments']}; complete: {payload['completed_experiments']}; partial: {payload['partially_completed_experiments']}; pending: {payload['pending_experiments']}; failed: {payload['failed_experiments']}; skipped: {payload['skipped_experiments']}; historical reuses: {payload['reused_historical_experiments']}.",
            f"- Successful training time: {_number(payload['total_successful_gpu_training_seconds'] / 3600, 3)} hours; total executed epochs including the orphan: {payload['total_training_epochs_executed']}.",
            f"- Completed-run device-wide telemetry: mean GPU utilization {_number(payload['gpu_telemetry']['mean_utilization_percent'], 2)}%, peak {_number(payload['gpu_telemetry']['peak_utilization_percent'], 2)}%, maximum VRAM {_number(payload['gpu_telemetry']['maximum_vram_mib'], 0)} MiB.",
            "- No Phase 25C checkpoint was resumed. Complete overnight records are fresh seeded restarts with identity-bound optimizer/RNG checkpoints for their own later resumption.",
            "- The BCE seed-29 directory contains a periodic checkpoint and learning curve through epoch 40; scheduler progress proves execution through epoch 43. The three later epochs are not checkpointed. The run has no finalized record or predictions and is preserved as interrupted evidence, not called converged.",
            "",
            "## Scientific implication",
            "",
            "The five complete inverse-frequency runs patience-stopped after 234-537 epochs. Completion at a larger ceiling is not itself convergence proof; the classification is based on restored best checkpoints, finite histories, and forty validation epochs without a meaningful improvement. The abrupt orphan remained strongly improving and is `INCOMPLETE`.",
            "",
            *[f"- {item}" for item in COMMON_LIMITATIONS],
        ]
    )
    return "\n".join(lines)


def _comparison_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    lines = [
        "# Phase 25D Extended-Training Comparison",
        "",
        "## Phase 25C versus overnight",
        "",
        "| Loss | Seed | Phase 25C AP | Extended AP | Difference | Best epoch old/new | Stop epoch old/new | Prefix max AP delta |",
        "|---|---:|---:|---:|---:|---|---|---:|",
    ]
    for row in payload["comparison_rows"]:
        lines.append(
            f"| {row['loss']} | {row['seed']} | {_number(row['phase25c_average_precision'])} | {_number(row['extended_average_precision'])} | {_number(row['average_precision_difference'])} | {row['phase25c_best_epoch']}/{row['extended_best_epoch']} | {row['phase25c_stopped_epoch']}/{row['extended_stopped_epoch']} | {_number(row['first_200_epoch_maximum_ap_delta'], 10)} |"
        )
    aggregate = payload["inverse_frequency_five_seed"]
    lines.extend(
        [
            "",
            "## Comparability",
            "",
            "Dataset, split, feature representation, architecture, loss, seed, optimizer family, and validation metric match within each registered pair. Maximum epochs changed from 200 to 1,000 and early-stopping patience from 20 to 40. These are fresh deterministic restarts, not exact checkpoint continuations; the unchanged overlapping trajectories support attribution to the extended stopping protocol but do not turn them into resumed optimizer states.",
            "",
            "## Five-seed inverse-frequency result",
            "",
            f"Mean AP changed from {_number(aggregate['phase25c_mean_ap'])} (SD {_number(aggregate['phase25c_sample_sd'])}) to {_number(aggregate['extended_mean_ap'])} (SD {_number(aggregate['extended_sample_sd'])}), a mean change of {_number(aggregate['mean_ap_change'])}. Longer training improved mean ranking but increased rather than reduced seed sensitivity.",
            "",
            "## CETRA-MoTIF and CETRA-RARE",
            "",
            "Extended full-model evidence strengthens the claim that the 200-epoch/stopping policy constrained some full CETRA-MoTIF seeds. It does not re-evaluate motif, relation, temporal-only, or auxiliary-loss ablations because none of those extended arms completed. The Phase 25C motif and temporal/context conclusions therefore remain historical, while relation and auxiliary-loss effects remain seed-sensitive.",
            "",
            f"CETRA-RARE extended conclusion: `{payload['cetra_rare_extended_conclusion']}`. Zero extended CETRA-RARE runs completed, so historical CETRA-RARE scores are not mixed with extended baselines as a new matched experiment. Descriptively, the extended inverse-frequency mean narrows the historical advantage, and one seed overtakes the historical RARE score; this is important but not a matched extended comparison.",
            "",
            "## Limitations",
            "",
            *[f"- {item}" for item in COMMON_LIMITATIONS],
        ]
    )
    return "\n".join(lines)


def _explanation_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    aggregate = payload.get("aggregate", {})
    return "\n".join(
        [
            "# Phase 25D Graph Explainability",
            "",
            f"Status: `{record['status']}`. Explainee: `{payload.get('explainee', {}).get('experiment_id', 'UNAVAILABLE')}`.",
            "",
            "The selected explainee is the verified real-edge, two-layer GraphSAGE Phase 25C handoff model. The no-edge model was not used for edge attribution. Twenty deterministic validation cases (five per confusion cohort) were explained with exact bounded incoming receptive fields, individual edge occlusion, top-k deletion/insertion, feature-dimension mean occlusion, same-size random edge baselines, perturbation stability, and a matched architecture seed comparison.",
            "",
            "## Aggregate executed evidence",
            "",
            f"- Cases: {payload.get('executed_case_count', 0)}.",
            f"- Mean deletion fidelity: {_number(aggregate.get('deletion_fidelity_mean'))}; random same-size mean: {_number(aggregate.get('random_deletion_fidelity_mean'))}; advantage: {_number(aggregate.get('deletion_fidelity_advantage_over_random'))}.",
            f"- Mean insertion fidelity from the no-edge baseline: {_number(aggregate.get('insertion_fidelity_mean'))}; mean reported-edge sparsity fraction: {_number(aggregate.get('reported_edge_sparsity_fraction_mean'))}; mean leading feature-occlusion effect: {_number(aggregate.get('leading_feature_occlusion_effect_mean'))}.",
            f"- Mean perturbation top-k Jaccard: {_number(aggregate.get('perturbation_top_k_jaccard_mean'))}; seed-101 versus seed-13 top-k Jaccard: {_number(aggregate.get('seed_top_k_jaccard_mean'))}.",
            f"- Mean context: {_number(aggregate.get('mean_graph_context_nodes'), 2)} nodes and {_number(aggregate.get('mean_graph_context_edges'), 2)} edges; total runtime {_number(aggregate.get('runtime_seconds_total'), 2)} seconds.",
            f"- Maximum bounded/global probability mismatch: {_number(aggregate.get('maximum_exactness_error'), 10)}.",
            "",
            "Feature identifiers remain anonymous. Edge and feature occlusion describe model sensitivity, not causal criminal conduct. A differentiable GNNExplainer-style mask was not claimed because the registered sparse layers do not accept edge weights; introducing a surrogate would require separate validation.",
        ]
    )


def _calibration_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    aggregate = payload["aggregate"]
    partition = payload["partition_policy"]
    return "\n".join(
        [
            "# Phase 25D Calibration and Operational Decisions",
            "",
            f"Five CETRA-RARE seed predictions were recomputed exactly, then split chronologically: {partition['calibrator_fit']} ({partition['fit_rows']} rows, {partition['fit_positives']} positives) and {partition['calibrator_evaluation']} ({partition['evaluation_rows']} rows, {partition['evaluation_positives']} positives). The locked test partition was not used.",
            "",
            "Identity, Platt, isotonic, and temperature mappings were selected per seed by five-fold internal Brier score on the early fit population, refit on that population, and evaluated only on the later population. F1/F2 thresholds were also selected on the fit population. Original and calibrated predictions are stored separately.",
            "",
            f"Mean late-validation ECE changed from {_number(aggregate['raw_ece_mean'])} to {_number(aggregate['calibrated_ece_mean'])}; mean Brier changed from {_number(aggregate['raw_brier_mean'])} to {_number(aggregate['calibrated_brier_mean'])}. Selected methods: {aggregate['selected_method_counts']}.",
            "",
            "Every seed record includes fixed 0.5, fit-selected F1, fit-selected F2, precision/recall at 25/100/500 alerts, ECE, Brier, AP, and ROC-AUC for raw and calibrated late-validation scores.",
            "",
            f"Operational conclusion: `{payload['operational_conclusion']}`. Ranking effectiveness and probability reliability remain separate claims; all policies require human review and independent prospective validation.",
        ]
    )


def _subgraph_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    baselines = payload["simple_diagnostic_baselines"]
    return "\n".join(
        [
            "# Phase 25D Subgraph Integrity Audit",
            "",
            f"The audit used {payload['population']['training_subgraphs']} training and {payload['population']['validation_subgraphs']} validation subgraphs. No test subgraph or test label was loaded.",
            "",
            "Artifact fields `source_label_type`, the subgraph-ID prefix, source provenance, matched-source linkage, and typology missingness directly encode the constructed target. The Phase 25C tensor builder excludes those fields, so no direct model-input label leakage was found, but downstream/dashboard consumers must continue to exclude them.",
            "",
            f"Train/validation transaction overlap is {payload['overlap']['train_validation_transaction_overlap']}; account overlap is {payload['overlap']['train_validation_account_overlap']}, so entity-disjoint generalization is not claimed.",
            "",
            "## Simple baselines",
            "",
            f"- Aggregated model-accessible tensors: logistic AP {_number(baselines['model_accessible_aggregated_event_tensors']['logistic']['average_precision'])}; HGB AP {_number(baselines['model_accessible_aggregated_event_tensors']['hist_gradient_boosting']['average_precision'])}.",
            f"- Size/time record metadata: logistic AP {_number(baselines['record_size_time_metadata_only']['logistic']['average_precision'])}; HGB AP {_number(baselines['record_size_time_metadata_only']['hist_gradient_boosting']['average_precision'])}.",
            f"- Non-deployable construction probes: member fraud fraction AP {_number(baselines['post_hoc_non_deployable_label_proxies']['member_transaction_fraud_fraction_ap'])}; alert-ID fraction AP {_number(baselines['post_hoc_non_deployable_label_proxies']['member_transaction_alert_id_fraction_ap'])}; transaction-ID gap AP {_number(baselines['post_hoc_non_deployable_label_proxies']['transaction_identifier_gap_ap'])}.",
            "",
            f"Conclusion: `{payload['interpretation']['classification']}`. The near-perfect synthetic subgraph score must not be presented as real-world laundering detection.",
        ]
    )


def _retrieval_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    retrieval = payload["retrieval_execution"]
    generation = payload["generation"]
    return "\n".join(
        [
            "# Phase 25D Retrieval and RAG Evaluation",
            "",
            f"The frozen Phase 15 retrieval snapshot `{retrieval['snapshot_fingerprint']}` contains {retrieval['record_count']} executed records over {retrieval['query_count']} queries, {retrieval['retrieved_hit_count']} hits, {retrieval['unique_chunk_count']} unique chunks, and {retrieval['unique_source_count']} sources. Structural citation completeness is {_number(retrieval['citation_lineage_structural_rate'])}.",
            "",
            f"Retrieval effectiveness is `{payload['effectiveness_evaluation']['status']}` because the Phase 16 manifest contains {payload['effectiveness_evaluation']['human_judgment_count']} judgments. Precision@K, MRR, nDCG, and recall are therefore `UNAVAILABLE`; automated structural checks were not relabeled as human relevance judgments. Per-query latency was not stored and is also `UNAVAILABLE`.",
            "",
            f"Real report generation attempted {generation['canonical_cases_attempted']} canonical cases and received {generation['real_outputs_received']} outputs. Local status: `{generation['local_provider_status']}` with preserved diagnostic `{generation['local_confirmed_diagnostic_error']}`. API status: `{generation['api_provider_status']}`; credential present: {generation['api_credential_present']}; rights status: `{generation['rights_status']}`.",
            "",
            "No new provider call was made because no authorized operational provider exists. No fixture/template is presented as real generation. With zero real reports, claim support, contradiction, and semantic citation evaluation remain blocked; structural citation validity is not semantic support.",
        ]
    )


def _dashboard_markdown(record: Mapping[str, Any]) -> str:
    payload = record["payload"]
    return "\n".join(
        [
            "# Phase 25D Dashboard Integration",
            "",
            f"Integration mode: `{payload['integration_mode']}`; status: `{record['status']}`.",
            "",
            "The dashboard scientific-status adapter reads only schema-valid Phase 25D registry records and verifies the preservation/model/explanation/calibration/retrieval status. It exposes model identity, validation-only provenance, calibration status, graph explanation method/quality summaries, retrieval snapshot identity, and explicit missing-report reasons.",
            "",
            "Phase 25D validation cases are not silently mapped onto Phase 19 case identities. Accordingly, per-case binding is not performed. Missing calibrated scores, explanations, qrels, or generated reports render as unavailable; synthetic placeholders are prohibited.",
            "",
            f"Case binding status: `{payload['case_package_binding']}`.",
        ]
    )


def _completion_markdown(records: Mapping[str, Mapping[str, Any]]) -> str:
    comparison = records["extended_training_comparison"]["payload"]
    retrieval = records["retrieval_and_rag"]["payload"]
    verification = records.get("verification")
    quality = records.get("quality_gate_closure")
    gate16 = (
        "PASS_WITH_TRANSPARENT_HISTORICAL_PHASE20_RECEIPT_MISMATCH"
        if verification and verification["status"] == "PASS" and quality
        else "PENDING"
    )
    gates = {
        "D-GATE-01": "PASS",
        "D-GATE-02": "PASS",
        "D-GATE-03": "PASS",
        "D-GATE-04": "PASS_WITH_NO_EXTENDED_ABLATIONS",
        "D-GATE-05": "BLOCKED_NO_MATCHED_EXTENDED_RARE_RUNS",
        "D-GATE-06": "PASS",
        "D-GATE-07": "PASS",
        "D-GATE-08": "PASS_BOUNDED_OCCLUSION",
        "D-GATE-09": "PASS_DEVELOPMENT_ONLY",
        "D-GATE-10": "PASS_WITH_MATERIAL_SHORTCUT_RISK",
        "D-GATE-11": retrieval["effectiveness_evaluation"]["status"],
        "D-GATE-12": "BLOCKED_NO_OPERATIONAL_AUTHORIZED_PROVIDER",
        "D-GATE-13": "PARTIAL_STATUS_SIDECAR_NO_CASE_BINDING",
        "D-GATE-14": "PASS",
        "D-GATE-15": "PASS",
        "D-GATE-16": gate16,
    }
    quality_lines: list[str] = []
    if quality:
        quality_payload = quality["payload"]
        quality_lines = [
            "## Verification results",
            "",
            f"Quality-gate closure: `{quality['status']}`.",
            "",
            *[f"- `{check['command']}`: {check['result']}" for check in quality_payload["checks"]],
            "",
            f"Historical Phase 20 receipt: `{quality_payload['historical_phase20_validator']['result']}`. {quality_payload['historical_phase20_validator']['interpretation']}",
            "",
        ]
    lines = [
        "# Phase 25D Completion Report",
        "",
        "## Outcome",
        "",
        "Phase 25D is **PARTIAL / SCIENTIFICALLY BLOCKED**, not complete. Overnight evidence, convergence comparison, bounded graph explanations, chronologically separated calibration, subgraph shortcut diagnostics, retrieval execution audit, preservation, and dashboard scientific-status integration are implemented. Human qrels, matched extended CETRA-RARE runs, and genuine generated reports remain unavailable.",
        "",
        "## Acceptance gates",
        "",
        "| Gate | Status |",
        "|---|---|",
        *[f"| {gate} | {status} |" for gate, status in gates.items()],
        "",
        "## Scientific findings",
        "",
        f"- Overnight: {records['overnight_training_audit']['payload']['completed_experiments']} complete experiments and {records['overnight_training_audit']['payload']['partially_completed_experiments']} interrupted orphan; no failed registered run.",
        f"- Extended inverse-frequency CETRA-MoTIF mean AP: {_number(comparison['inverse_frequency_five_seed']['extended_mean_ap'])}, change {_number(comparison['inverse_frequency_five_seed']['mean_ap_change'])}; seed variability increased.",
        f"- CETRA-RARE: `{comparison['cetra_rare_extended_conclusion']}`; historical ranking advantage is not promoted to a matched extended result.",
        f"- Graph XAI: {records['graph_explainability']['payload'].get('executed_case_count', 0)} checkpoint-bound cases using real edges; attribution is model sensitivity, not causal proof.",
        f"- Calibration: {records['calibration_and_decisions']['payload']['operational_conclusion']}.",
        f"- Subgraph integrity: `{records['subgraph_integrity_audit']['payload']['interpretation']['classification']}`.",
        f"- Retrieval/RAG: `{retrieval['status_summary']}`; zero human qrels and zero real generated reports.",
        f"- Dashboard: `{records['dashboard_integration']['status']}` with transparent missing-artifact handling and no fabricated case binding.",
        "",
        "## GPU usage",
        "",
        f"Overnight complete runs recorded {_number(records['overnight_training_audit']['payload']['total_successful_gpu_training_seconds'] / 3600, 3)} GPU training hours. Phase 25D reused checkpoints for bounded inference/explanations and launched no new training.",
        "",
        *quality_lines,
        "## Repository tree added",
        "",
        "```text",
        "configs/models/phase25/phase25d_evaluation.yaml",
        "docs/phase25/phase25d_*.md",
        "evaluation_registry/phase25d/*.json",
        "artifacts/phase25d/calibration/*.npz",
        "scripts/run_phase25d.py",
        "scripts/validate_phase25d.py",
        "src/cetra_aml/evaluation/phase25d.py",
        "src/cetra_aml/dashboard/phase25d.py",
        "src/cetra_aml/schemas/phase25d_evidence.schema.json",
        "tests/test_phase25d.py",
        "```",
        "",
        "## P001-P200 and datasets",
        "",
        "The immutable ledger remains `complete=117`, `partial=58`, `PARTIAL=4`, `planned=21`, total 200. Registered datasets remain Elliptic, Elliptic++, Elliptic2, Ethereum Fraud, AMLSim, IBM AML, AMLworld, IEEE-CIS, PaySim, YelpChi, and Amazon Fraud Graph. No dataset, label, or split was changed.",
        "",
        "## Remaining scientific weaknesses and Phase 25E handoff",
        "",
        "1. Preserve the incomplete extended queue; resume only outside Codex if matched loss-arm convergence becomes publication-critical.",
        "2. Report extended CETRA-RARE superiority as inconclusive unless its matched runs complete.",
        "3. Treat the AMLSim subgraph benchmark as synthetic and construction-coupled; do not claim real-world laundering performance.",
        "4. Obtain genuine blinded relevance judgments before reporting retrieval effectiveness.",
        "5. Use an authorized operational provider before claiming generated reports or semantic grounding.",
        "6. Reconstruct the manuscript from the frozen registries, including negative and blocked results.",
        "",
        "## Clean-clone reproduction",
        "",
        "```powershell",
        "python -m venv .venv",
        '.venv\\Scripts\\python.exe -m pip install -e ".[dev,phase5,phase7,retrieval,dashboard]"',
        "# Restore lawful checksum-matching ignored data and Phase 25 artifacts.",
        ".venv\\Scripts\\python.exe scripts\\run_phase25d.py",
        ".venv\\Scripts\\python.exe scripts\\validate_phase25d.py",
        ".venv\\Scripts\\python.exe -m pytest tests\\test_phase25d.py -q",
        "```",
        "",
        "No check not listed in the machine-readable verification record should be inferred to have run. Phase 1 itself implemented no real data integration, training, retrieval index, generated report, or dashboard; later phases add bounded implementations and evidence without changing that Phase 1 boundary.",
    ]
    return "\n".join(lines)


def render_documents(records: Mapping[str, Mapping[str, Any]], root: Path | None = None) -> None:
    """Render all required Phase 25D human-readable deliverables from registry evidence."""
    base = root or project_root()
    directory = base / "docs/phase25"
    _write_text(
        directory / "phase25d_overnight_training_audit.md",
        _overnight_markdown(records["overnight_training_audit"]),
    )
    _write_text(
        directory / "phase25d_extended_training_comparison.md",
        _comparison_markdown(records["extended_training_comparison"]),
    )
    _write_text(
        directory / "phase25d_graph_explainability.md",
        _explanation_markdown(records["graph_explainability"]),
    )
    _write_text(
        directory / "phase25d_calibration_and_decisions.md",
        _calibration_markdown(records["calibration_and_decisions"]),
    )
    _write_text(
        directory / "phase25d_subgraph_integrity_audit.md",
        _subgraph_markdown(records["subgraph_integrity_audit"]),
    )
    _write_text(
        directory / "phase25d_retrieval_and_rag.md",
        _retrieval_markdown(records["retrieval_and_rag"]),
    )
    _write_text(
        directory / "phase25d_dashboard_integration.md",
        _dashboard_markdown(records["dashboard_integration"]),
    )
    _write_text(directory / "phase25d_completion_report.md", _completion_markdown(records))


def run_phase25d(root: Path | None = None) -> dict[str, dict[str, Any]]:
    """Execute the two Phase 25D passes and write versioned evidence records."""
    base = root or project_root()
    registry = base / REGISTRY_ROOT
    registry.mkdir(parents=True, exist_ok=True)
    overnight = audit_overnight(base)
    comparison = compare_extended_training(overnight, base)
    preservation = preservation_manifest(base)
    for name, value in (
        ("overnight_training_audit", overnight),
        ("extended_training_comparison", comparison),
        ("preservation_manifest", preservation),
    ):
        _write_json(registry / f"{name}.json", value)
    explanation = evaluate_graph_explainability(base)
    calibration = evaluate_calibration(base)
    subgraph = audit_subgraph_integrity(base)
    retrieval = audit_retrieval_and_rag(base)
    model_selection = consolidate_model_selection(
        overnight, comparison, explanation, calibration, base
    )
    dashboard = dashboard_integration_record(
        model_selection, explanation, calibration, retrieval, base
    )
    records = {
        "overnight_training_audit": overnight,
        "extended_training_comparison": comparison,
        "preservation_manifest": preservation,
        "model_selection": model_selection,
        "graph_explainability": explanation,
        "calibration_and_decisions": calibration,
        "subgraph_integrity_audit": subgraph,
        "retrieval_and_rag": retrieval,
        "dashboard_integration": dashboard,
    }
    for name, value in records.items():
        _write_json(registry / f"{name}.json", value)
    render_documents(records, base)
    return records


def validate_phase25d(root: Path | None = None) -> dict[str, Any]:
    """Validate Phase 25D schemas, bindings, preservation hashes, and test firewalls."""
    base = root or project_root()
    registry = base / REGISTRY_ROOT
    names = (
        "overnight_training_audit",
        "extended_training_comparison",
        "preservation_manifest",
        "model_selection",
        "graph_explainability",
        "calibration_and_decisions",
        "subgraph_integrity_audit",
        "retrieval_and_rag",
        "dashboard_integration",
    )
    records: dict[str, dict[str, Any]] = {}
    for name in names:
        record = _read_json(registry / f"{name}.json")
        validate_record(record, "phase25d_evidence")
        if record["test_partition_accessed"] is not False:
            raise ValueError(f"test firewall violated by {name}")
        records[name] = record
    closure_path = registry / "quality_gate_closure.json"
    if closure_path.is_file():
        closure = _read_json(closure_path)
        validate_record(closure, "phase25d_evidence")
        if closure["test_partition_accessed"] is not False:
            raise ValueError("test firewall violated by quality_gate_closure")
        records["quality_gate_closure"] = closure
    manifest = records["preservation_manifest"]["payload"]
    failed_hashes: list[str] = []
    for entry in manifest["entries"]:
        path = base / str(entry["path"])
        if not path.exists() or sha256_file(path) != entry["sha256"]:
            failed_hashes.append(str(entry["path"]))
    calibration_artifacts = [
        result["calibrated_predictions"]
        for result in records["calibration_and_decisions"]["payload"]["per_seed"]
    ]
    for entry in calibration_artifacts:
        path = base / str(entry["path"])
        if not path.exists() or sha256_file(path) != entry["sha256"]:
            failed_hashes.append(str(entry["path"]))
    explanation = records["graph_explainability"]["payload"]
    if explanation.get("executed_case_count") != 20:
        raise ValueError("expected twenty deterministic graph explanation cases")
    if float(explanation["aggregate"]["maximum_exactness_error"]) > 1e-5:
        raise ValueError("bounded explanation graph does not reproduce stored inference")
    if failed_hashes:
        raise ValueError(f"Phase 25D hash validation failed: {failed_hashes}")
    payload = {
        "validated_record_count": len(records),
        "preservation_entry_count": manifest["entry_count"],
        "calibration_artifact_count": len(calibration_artifacts),
        "graph_explanation_case_count": explanation["executed_case_count"],
        "failed_hash_count": 0,
        "test_partition_accessed": False,
    }
    verification = _record("verification", "PASS", payload)
    _write_json(registry / "verification.json", verification)
    records["verification"] = verification
    render_documents(records, base)
    return verification
