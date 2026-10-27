"""Phase 25 corrective GPU training with validation-only model selection."""

from __future__ import annotations

import copy
import json
import math
import os
import platform
import random
import subprocess
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    fbeta_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    roc_auc_score,
)
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.models.portability import parameter_counts
from cetra_aml.schema_validation import validate_record
from cetra_aml.utils.compute import memory_telemetry, reset_memory_telemetry

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]
ModelName = Literal["gcn", "graphsage", "gat", "temporal_gnn", "cetra_motif_elliptic"]
Topology = Literal["real", "no_edge", "shuffled"]
LossName = Literal["bce", "weighted_bce", "effective_number_bce"]
PhaseName = Literal["PHASE_25A", "PHASE_25B"]

SUPPORTED_MODELS: tuple[ModelName, ...] = (
    "gcn",
    "graphsage",
    "gat",
    "temporal_gnn",
    "cetra_motif_elliptic",
)
SUPPORTED_TOPOLOGIES: tuple[Topology, ...] = ("real", "no_edge", "shuffled")
SUPPORTED_LOSSES: tuple[LossName, ...] = ("bce", "weighted_bce", "effective_number_bce")


@dataclass(frozen=True, slots=True)
class Phase25RunRequest:
    """One validation-only corrective training request."""

    config_path: Path
    seed: int | None = None
    model_name: ModelName | None = None
    topology: Topology | None = None
    loss: LossName | None = None


@dataclass(slots=True)
class GpuSample:
    """One device-wide NVIDIA telemetry sample."""

    timestamp_seconds: float
    utilization_percent: float
    memory_used_mib: float
    temperature_celsius: float
    power_watts: float


class NvidiaSmiMonitor:
    """Poll NVIDIA telemetry without controlling clocks, power, or thermals."""

    def __init__(self, interval_seconds: float) -> None:
        self.interval_seconds = interval_seconds
        self.samples: list[GpuSample] = []
        self.errors: list[str] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start the background sampler."""
        if self._thread is not None:
            raise RuntimeError("GPU monitor is already running")
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the sampler and wait briefly for its thread."""
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=max(2.0, self.interval_seconds * 4))

    def _run(self) -> None:
        query = "utilization.gpu,memory.used,temperature.gpu,power.draw"
        while not self._stop.is_set():
            started = time.time()
            try:
                completed = subprocess.run(
                    [
                        "nvidia-smi",
                        f"--query-gpu={query}",
                        "--format=csv,noheader,nounits",
                        "--id=0",
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                fields = [value.strip() for value in completed.stdout.strip().split(",")]
                if len(fields) != 4:
                    raise ValueError(f"unexpected nvidia-smi output: {completed.stdout!r}")
                self.samples.append(
                    GpuSample(
                        timestamp_seconds=started,
                        utilization_percent=float(fields[0]),
                        memory_used_mib=float(fields[1]),
                        temperature_celsius=float(fields[2]),
                        power_watts=float(fields[3]),
                    )
                )
            except (OSError, subprocess.SubprocessError, ValueError) as exc:
                self.errors.append(f"{type(exc).__name__}: {exc}")
            self._stop.wait(self.interval_seconds)

    def summary(self) -> dict[str, Any]:
        """Return bounded device-wide utilization and thermal statistics."""
        if not self.samples:
            return {
                "sample_count": 0,
                "status": "UNAVAILABLE",
                "errors": self.errors[-5:],
            }

        def stats(values: list[float]) -> dict[str, float]:
            data = np.asarray(values, dtype=np.float64)
            return {
                "mean": float(data.mean()),
                "median": float(np.median(data)),
                "p95": float(np.quantile(data, 0.95)),
                "maximum": float(data.max()),
            }

        return {
            "sample_count": len(self.samples),
            "status": "MEASURED_DEVICE_WIDE",
            "utilization_percent": stats([s.utilization_percent for s in self.samples]),
            "memory_used_mib": stats([s.memory_used_mib for s in self.samples]),
            "temperature_celsius": stats([s.temperature_celsius for s in self.samples]),
            "power_watts": stats([s.power_watts for s in self.samples]),
            "errors": self.errors[-5:],
        }


def load_phase25_config(path: Path) -> dict[str, Any]:
    """Load and validate a Phase 25 training configuration."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Phase 25 configuration must be a mapping")
    config = cast(dict[str, Any], raw)
    validate_phase25_config(config)
    return config


def validate_phase25_config(config: dict[str, Any]) -> None:
    """Enforce the corrective training, leakage, and compute boundaries."""
    training = cast(dict[str, Any], config.get("training"))
    execution = cast(dict[str, Any], config.get("execution"))
    maximum_epochs = int(training.get("maximum_epochs", 0))
    minimum_epochs = int(training.get("minimum_diagnostic_epochs", 0))
    patience = int(training.get("early_stopping_patience", 0))
    if str(config.get("phase")) not in {"PHASE_25A", "PHASE_25B"}:
        raise ValueError("Phase 25 configuration must identify PHASE_25A or PHASE_25B")
    if not 1 <= maximum_epochs <= 200:
        raise ValueError("maximum_epochs must be in [1, 200]")
    if not 0 <= minimum_epochs <= maximum_epochs:
        raise ValueError("minimum_diagnostic_epochs must be in [0, maximum_epochs]")
    if not 1 <= patience <= 50:
        raise ValueError("early_stopping_patience must be in [1, 50]")
    if execution.get("test_partition_access") != "forbidden":
        raise ValueError("Phase 25 selection must forbid test-partition access")
    if execution.get("device") == "cuda" and execution.get("allow_cpu_fallback") is not False:
        raise ValueError("explicit CUDA execution must fail closed without CPU fallback")
    if str(config.get("model_name")) not in SUPPORTED_MODELS:
        raise ValueError("unsupported Phase 25 model")
    if str(config.get("topology")) not in SUPPORTED_TOPOLOGIES:
        raise ValueError("unsupported Phase 25 topology")
    if str(config.get("loss")) not in SUPPORTED_LOSSES:
        raise ValueError("unsupported Phase 25 loss")
    if str(config.get("selection_metric")) != "validation_average_precision":
        raise ValueError("Phase 25 model selection must use validation average precision")


def topology_edges(
    edge_index: IntArray,
    variant: Topology,
    *,
    seed: int,
    node_time: npt.NDArray[np.integer[Any]] | None = None,
) -> IntArray:
    """Create a deterministic, label-free topology control.

    When node times are supplied, shuffled destinations are permuted only within destination-time
    strata.  This preserves directed edge count, in/out degrees, endpoint multiplicities, and the
    real graph's temporal visibility relation while breaking transaction pairings.
    """
    if edge_index.ndim != 2 or edge_index.shape[0] != 2:
        raise ValueError("edge_index must have shape [2, edges]")
    if variant == "real":
        return edge_index.astype(np.int64, copy=True)
    if variant == "no_edge":
        return np.empty((2, 0), dtype=np.int64)
    if variant == "shuffled":
        result = edge_index.astype(np.int64, copy=True)
        generator = np.random.default_rng(seed)
        if node_time is None:
            permutation = generator.permutation(result.shape[1])
            result[1] = result[1, permutation]
        else:
            if node_time.ndim != 1 or (result.size and int(result.max()) >= len(node_time)):
                raise ValueError("node_time must align with every topology endpoint")
            destination_times = node_time[result[1]]
            for time_value in np.unique(destination_times):
                positions = np.flatnonzero(destination_times == time_value)
                result[1, positions] = result[1, positions[generator.permutation(len(positions))]]
        return result
    raise ValueError(f"unsupported topology: {variant}")


def topology_audit(
    real_edges: IntArray,
    controlled_edges: IntArray,
    variant: Topology,
    *,
    node_time: npt.NDArray[np.integer[Any]],
) -> dict[str, Any]:
    """Describe literal topology semantics without consulting labels."""
    if real_edges.ndim != 2 or real_edges.shape[0] != 2:
        raise ValueError("real_edges must have shape [2, edges]")
    if controlled_edges.ndim != 2 or controlled_edges.shape[0] != 2:
        raise ValueError("controlled_edges must have shape [2, edges]")

    def endpoint_counts(edges: IntArray, row: int) -> npt.NDArray[np.int64]:
        return np.bincount(edges[row], minlength=len(node_time)).astype(np.int64, copy=False)

    real_out = endpoint_counts(real_edges, 0)
    real_in = endpoint_counts(real_edges, 1)
    controlled_out = endpoint_counts(controlled_edges, 0)
    controlled_in = endpoint_counts(controlled_edges, 1)
    violations = (
        int(np.sum(node_time[controlled_edges[0]] > node_time[controlled_edges[1]]))
        if controlled_edges.shape[1]
        else 0
    )
    return {
        "policy": variant,
        "randomization": (
            "destination_permutation_within_destination_time_strata"
            if variant == "shuffled"
            else "none"
        ),
        "label_free": True,
        "real_edge_count": int(real_edges.shape[1]),
        "controlled_edge_count": int(controlled_edges.shape[1]),
        "literal_no_inter_node_edges": bool(
            variant == "no_edge" and controlled_edges.shape[1] == 0
        ),
        "out_degree_preserved": bool(np.array_equal(real_out, controlled_out)),
        "in_degree_preserved": bool(np.array_equal(real_in, controlled_in)),
        "destination_changed_fraction": (
            float(np.mean(real_edges[1] != controlled_edges[1]))
            if real_edges.shape == controlled_edges.shape and real_edges.shape[1]
            else None
        ),
        "controlled_self_loop_count": int(np.sum(controlled_edges[0] == controlled_edges[1])),
        "temporal_order_violation_count": violations,
        "edge_sha256": stable_sha256(controlled_edges.tolist()),
        "architecture_root_behavior": (
            "SparseGCNLayer adds one self-loop per node after receiving the empty transaction "
            "edge tensor; no inter-node messages remain."
            if variant == "no_edge"
            else "SparseGCNLayer adds one architecture self-loop per node in addition to supplied edges."
        ),
    }


def select_validation_threshold(labels: IntArray, scores: FloatArray) -> dict[str, float]:
    """Select an F1-maximizing threshold from validation data only."""
    precision, recall, thresholds = precision_recall_curve(labels, scores)
    if thresholds.size == 0:
        return {"threshold": 0.5, "f1": 0.0, "precision": 0.0, "recall": 0.0}
    f1 = np.divide(
        2 * precision[:-1] * recall[:-1],
        precision[:-1] + recall[:-1],
        out=np.zeros_like(thresholds, dtype=np.float64),
        where=(precision[:-1] + recall[:-1]) > 0,
    )
    best = int(np.argmax(f1))
    return {
        "threshold": float(thresholds[best]),
        "f1": float(f1[best]),
        "precision": float(precision[best]),
        "recall": float(recall[best]),
    }


def calibration_metrics(labels: IntArray, scores: FloatArray, *, bins: int) -> dict[str, Any]:
    """Calculate Brier score and equal-width expected calibration error."""
    if bins < 2:
        raise ValueError("calibration bins must be at least two")
    edges = np.linspace(0.0, 1.0, bins + 1)
    assignments = np.clip(np.digitize(scores, edges[1:-1], right=True), 0, bins - 1)
    ece = 0.0
    records: list[dict[str, Any]] = []
    for index in range(bins):
        selected = assignments == index
        count = int(selected.sum())
        if count == 0:
            records.append({"bin": index, "count": 0, "confidence": None, "prevalence": None})
            continue
        confidence = float(scores[selected].mean())
        prevalence = float(labels[selected].mean())
        ece += count / len(labels) * abs(confidence - prevalence)
        records.append(
            {
                "bin": index,
                "count": count,
                "confidence": confidence,
                "prevalence": prevalence,
            }
        )
    return {
        "brier": float(brier_score_loss(labels, scores)),
        "ece": float(ece),
        "bins": records,
        "calibration_status": "UNCALIBRATED_DIAGNOSTIC",
    }


def alert_budget_metrics(
    labels: IntArray, scores: FloatArray, budgets: list[int]
) -> list[dict[str, Any]]:
    """Evaluate top-score review budgets on a fixed validation population."""
    order = np.argsort(-scores, kind="stable")
    positives = int(labels.sum())
    results: list[dict[str, Any]] = []
    for requested in budgets:
        budget = min(max(int(requested), 1), len(labels))
        selected = order[:budget]
        true_positives = int(labels[selected].sum())
        results.append(
            {
                "requested_budget": int(requested),
                "effective_budget": budget,
                "true_positives": true_positives,
                "precision": true_positives / budget,
                "recall": true_positives / positives if positives else None,
                "population_fraction": budget / len(labels),
            }
        )
    return results


def decision_metrics(labels: IntArray, scores: FloatArray, *, threshold: float) -> dict[str, Any]:
    """Calculate one validation-only operating point, including F2 and confusion counts."""
    predictions = (scores >= threshold).astype(np.int64)
    matrix = confusion_matrix(labels, predictions, labels=[0, 1])
    return {
        "threshold": threshold,
        "f1": float(f1_score(labels, predictions, zero_division=0)),
        "f2": float(fbeta_score(labels, predictions, beta=2.0, zero_division=0)),
        "precision": float(precision_score(labels, predictions, zero_division=0)),
        "recall": float(recall_score(labels, predictions, zero_division=0)),
        "predicted_positive_count": int(predictions.sum()),
        "confusion_matrix": {
            "true_negative": int(matrix[0, 0]),
            "false_positive": int(matrix[0, 1]),
            "false_negative": int(matrix[1, 0]),
            "true_positive": int(matrix[1, 1]),
        },
    }


def validation_metrics(
    labels: IntArray,
    scores: FloatArray,
    *,
    threshold: float,
    bins: int,
    budgets: list[int],
) -> dict[str, Any]:
    """Calculate ranking, threshold, calibration, and alert-budget metrics."""
    selected = decision_metrics(labels, scores, threshold=threshold)
    fixed = decision_metrics(labels, scores, threshold=0.5)
    return {
        "primary_metric": "average_precision",
        "average_precision": float(average_precision_score(labels, scores)),
        "roc_auc": float(roc_auc_score(labels, scores)),
        "threshold": threshold,
        "threshold_policy": "validation_f1_maximum",
        "f1": selected["f1"],
        "f2": selected["f2"],
        "precision": selected["precision"],
        "recall": selected["recall"],
        "predicted_positive_count": selected["predicted_positive_count"],
        "confusion_matrix": selected["confusion_matrix"],
        "decision_metrics": {
            "validation_selected_f1": selected,
            "historical_fixed_0_5": fixed,
        },
        "support": {"negative": int((labels == 0).sum()), "positive": int(labels.sum())},
        "calibration": calibration_metrics(labels, scores, bins=bins),
        "alert_budgets": alert_budget_metrics(labels, scores, budgets),
    }


def _seed(seed: int) -> None:
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.benchmark = False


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


@contextmanager
def gpu_queue(root: Path, enabled: bool) -> Iterator[None]:
    """Serialize Phase 25 GPU runs with a local exclusive lock file."""
    if not enabled:
        yield
        return
    path = root / "tmp" / "phase25a_gpu.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor: int | None = None
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(descriptor, f"pid={os.getpid()}\n".encode())
        yield
    except FileExistsError as exc:
        raise RuntimeError(f"Phase 25 GPU queue is occupied: {path}") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
            path.unlink(missing_ok=True)


def _resolve_request(config: dict[str, Any], request: Phase25RunRequest) -> dict[str, Any]:
    resolved = copy.deepcopy(config)
    if request.seed is not None:
        resolved["seed"] = request.seed
    if request.model_name is not None:
        resolved["model_name"] = request.model_name
    if request.topology is not None:
        resolved["topology"] = request.topology
    if request.loss is not None:
        resolved["loss"] = request.loss
    validate_phase25_config(resolved)
    return resolved


def _loss_function(name: LossName, train_labels: torch.Tensor) -> tuple[nn.Module, float]:
    positives = int(train_labels.sum().item())
    negatives = int(train_labels.numel()) - positives
    if positives == 0 or negatives == 0:
        raise ValueError("training labels must contain both classes")
    if name == "bce":
        positive_weight = 1.0
    elif name == "weighted_bce":
        positive_weight = negatives / positives
    elif name == "effective_number_bce":
        beta = 0.9999
        positive_effective = (1.0 - beta**positives) / (1.0 - beta)
        negative_effective = (1.0 - beta**negatives) / (1.0 - beta)
        positive_weight = negative_effective / positive_effective
    else:
        raise ValueError(f"unsupported loss: {name}")
    return (
        nn.BCEWithLogitsLoss(
            pos_weight=torch.tensor([positive_weight], device=train_labels.device)
        ),
        float(positive_weight),
    )


def _forward(
    model: nn.Module,
    model_name: ModelName,
    inputs: mda_b.PreparedInputs,
) -> torch.Tensor:
    logits, _, _ = mda_b._forward(model, model_name, inputs)
    return logits


def _copy_inputs(
    inputs: mda_b.PreparedInputs,
    device: torch.device,
    *,
    pin_memory: bool,
    non_blocking: bool,
) -> mda_b.PreparedInputs:
    def transfer(value: torch.Tensor) -> torch.Tensor:
        source = value.contiguous()
        if device.type == "cuda" and pin_memory:
            source = source.pin_memory()
        return source.to(device, non_blocking=non_blocking)

    return mda_b.PreparedInputs(
        native=transfer(inputs.native),
        temporal=transfer(inputs.temporal),
        structural=transfer(inputs.structural),
        motif=transfer(inputs.motif),
        edge_index=transfer(inputs.edge_index),
        feature_policy=inputs.feature_policy,
        feature_fingerprint=inputs.feature_fingerprint,
        topology_policy=inputs.topology_policy,
    )


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _record_failure(
    root: Path,
    experiment_id: str,
    config: dict[str, Any],
    fingerprint: str,
    error: BaseException,
) -> None:
    phase = cast(PhaseName, config["phase"])
    namespace = phase.lower().replace("_", "")
    path = root / "evaluation_registry" / namespace / "runs" / f"{experiment_id}.failure.json"
    payload = {
        "schema_version": "1.0.0",
        "phase": phase,
        "experiment_id": experiment_id,
        "status": "FAILED",
        "configuration_fingerprint": fingerprint,
        "configuration": config,
        "failure": {"type": type(error).__name__, "message": str(error)},
        "recorded_at": datetime.now(tz=UTC).isoformat(),
        "test_partition_accessed": False,
    }
    _write_json(path, payload)


def run_phase25_experiment(request: Phase25RunRequest, root: Path | None = None) -> dict[str, Any]:
    """Run one traceable GPU experiment without reading held-out test indices or labels."""
    base = root or project_root()
    config = _resolve_request(load_phase25_config(request.config_path), request)
    phase = cast(PhaseName, config["phase"])
    namespace = phase.lower().replace("_", "")
    fingerprint = stable_sha256(config)
    started_at = datetime.now(tz=UTC)
    stamp = started_at.strftime("%Y%m%dT%H%M%S%fZ")
    experiment_id = (
        f"{namespace}-{config['dataset_id']}-{config['model_name']}-{config['topology']}-"
        f"{config['loss']}-s{config['seed']}-{fingerprint[:10]}-{stamp}"
    )
    artifact_root = base / "artifacts" / namespace / experiment_id
    registry_path = base / "evaluation_registry" / namespace / "runs" / f"{experiment_id}.json"
    if artifact_root.exists() or registry_path.exists():
        raise FileExistsError("Phase 25 evidence is immutable and cannot be overwritten")
    artifact_root.mkdir(parents=True)
    execution = cast(dict[str, Any], config["execution"])
    training = cast(dict[str, Any], config["training"])
    monitoring = cast(dict[str, Any], config["monitoring"])
    seed = int(config["seed"])
    model_name = cast(ModelName, config["model_name"])
    topology = cast(Topology, config["topology"])
    loss_name = cast(LossName, config["loss"])
    monitor = NvidiaSmiMonitor(float(monitoring["nvidia_smi_interval_seconds"]))
    try:
        with gpu_queue(base, bool(execution["single_gpu_queue"])):
            if execution["device"] == "cuda":
                if not torch.cuda.is_available():
                    raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
                device = torch.device("cuda:0")
            else:
                device = torch.device(str(execution["device"]))
            _seed(seed)
            data = mda_b.load_transaction_data(str(config["dataset_id"]), base)
            train_indices = mda_b.load_partition_indices(
                str(config["dataset_id"]), str(config["split_id"]), "train", root=base
            )
            validation_indices = mda_b.load_partition_indices(
                str(config["dataset_id"]), str(config["split_id"]), "validation", root=base
            )
            if np.any(~np.isin(data.labels[train_indices], [0, 1])) or np.any(
                ~np.isin(data.labels[validation_indices], [0, 1])
            ):
                raise ValueError("unknown labels entered Phase 25 supervision")
            cpu_inputs, preprocessing = mda_b.prepare_inputs(
                data, train_indices, str(config["split_id"])
            )
            real_visible_edges = cpu_inputs.edge_index.numpy().astype(np.int64, copy=True)
            controlled_edges = topology_edges(
                real_visible_edges,
                topology,
                seed=seed,
                node_time=data.time_step,
            )
            topology_record = topology_audit(
                real_visible_edges,
                controlled_edges,
                topology,
                node_time=data.time_step,
            )
            if topology == "shuffled" and (
                not topology_record["out_degree_preserved"]
                or not topology_record["in_degree_preserved"]
                or topology_record["temporal_order_violation_count"] != 0
            ):
                raise RuntimeError("shuffled topology failed its structural/temporal contract")
            if topology == "no_edge" and not topology_record["literal_no_inter_node_edges"]:
                raise RuntimeError("no-edge topology retained an inter-node message edge")
            cpu_inputs.edge_index = torch.from_numpy(controlled_edges).long()
            cpu_inputs.topology_policy = topology
            inputs = _copy_inputs(
                cpu_inputs,
                device,
                pin_memory=bool(training["pin_memory"]),
                non_blocking=bool(training["non_blocking_transfers"]),
            )
            train_rows = torch.from_numpy(train_indices).to(device)
            validation_rows = torch.from_numpy(validation_indices).to(device)
            all_labels = torch.from_numpy(data.labels.astype(np.float32)).to(device)
            train_labels = all_labels[train_rows]
            validation_labels = data.labels[validation_indices].astype(np.int64)
            model = mda_b._build_torch_model(model_name, config, inputs).to(device)
            optimizer = torch.optim.AdamW(
                model.parameters(),
                lr=float(training["learning_rate"]),
                weight_decay=float(training["weight_decay"]),
            )
            loss_function, positive_weight = _loss_function(loss_name, train_labels)
            use_amp = bool(training["amp"])
            scaler = cast(Any, torch.amp).GradScaler(
                "cuda", enabled=use_amp and device.type == "cuda"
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
            reset_memory_telemetry(device)
            monitor.start()
            training_started = time.perf_counter()
            for epoch in range(1, maximum_epochs + 1):
                epoch_started = time.perf_counter()
                model.train()
                optimizer.zero_grad(set_to_none=True)
                with torch.autocast(
                    device_type=device.type,
                    dtype=torch.float16,
                    enabled=use_amp and device.type == "cuda",
                ):
                    logits = _forward(model, model_name, inputs)
                    if not torch.isfinite(logits).all():
                        raise FloatingPointError("non-finite Phase 25 forward output")
                    train_loss = loss_function(logits[train_rows], train_labels)
                if not torch.isfinite(train_loss):
                    raise FloatingPointError("non-finite Phase 25 training loss")
                scaler.scale(train_loss).backward()
                scaler.unscale_(optimizer)
                gradient_norm = float(
                    nn.utils.clip_grad_norm_(
                        model.parameters(), float(training["gradient_clip"])
                    ).detach()
                )
                if not math.isfinite(gradient_norm):
                    raise FloatingPointError("non-finite Phase 25 gradient norm")
                scaler.step(optimizer)
                scaler.update()
                model.eval()
                with (
                    torch.no_grad(),
                    torch.autocast(
                        device_type=device.type,
                        dtype=torch.float16,
                        enabled=use_amp and device.type == "cuda",
                    ),
                ):
                    validation_logits = _forward(model, model_name, inputs)
                    if not torch.isfinite(validation_logits).all():
                        raise FloatingPointError("non-finite Phase 25 validation output")
                    validation_loss = loss_function(
                        validation_logits[validation_rows], all_labels[validation_rows]
                    )
                    scores = (
                        torch.sigmoid(validation_logits[validation_rows])
                        .float()
                        .cpu()
                        .numpy()
                        .astype(np.float64)
                    )
                validation_ap = float(average_precision_score(validation_labels, scores))
                validation_roc_auc = float(roc_auc_score(validation_labels, scores))
                epoch_seconds = time.perf_counter() - epoch_started
                improved = validation_ap > best_ap + 1e-12
                if improved:
                    best_ap = validation_ap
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
                        "training_loss": float(train_loss.detach().float().cpu()),
                        "validation_loss": float(validation_loss.detach().float().cpu()),
                        "validation_average_precision": validation_ap,
                        "validation_roc_auc": validation_roc_auc,
                        "gradient_norm_before_clip": gradient_norm,
                        "learning_rate": float(optimizer.param_groups[0]["lr"]),
                        "seconds": epoch_seconds,
                        "improved": improved,
                    }
                )
                if epoch >= minimum_epochs and stale >= patience:
                    break
            training_seconds = time.perf_counter() - training_started
            monitor.stop()
            if best_state is None:
                raise RuntimeError("Phase 25 training produced no validation checkpoint")
            model.load_state_dict(best_state)
            checkpoint_path = artifact_root / "best_checkpoint.pt"
            torch.save(
                {
                    "state_dict": best_state,
                    "model_name": model_name,
                    "model_configuration": cast(dict[str, Any], config["models"])[model_name],
                    "configuration_fingerprint": fingerprint,
                    "feature_fingerprint": inputs.feature_fingerprint,
                    "seed": seed,
                    "best_epoch": best_epoch,
                    "best_validation_average_precision": best_ap,
                    "test_partition_accessed": False,
                },
                checkpoint_path,
            )
            restored = mda_b._build_torch_model(model_name, config, inputs).to(device)
            payload = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
            restored.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]))
            restored.eval()
            with torch.no_grad():
                restored_scores = (
                    torch.sigmoid(_forward(restored, model_name, inputs)[validation_rows])
                    .float()
                    .cpu()
                    .numpy()
                    .astype(np.float64)
                )
            maximum_restore_delta = float(np.max(np.abs(restored_scores - best_scores)))
            if maximum_restore_delta > 1e-6:
                raise RuntimeError("restored checkpoint prediction parity failed")
            selected_threshold = select_validation_threshold(validation_labels, restored_scores)
            metrics = validation_metrics(
                validation_labels,
                restored_scores,
                threshold=float(selected_threshold["threshold"]),
                bins=int(monitoring["calibration_bins"]),
                budgets=[int(value) for value in cast(list[Any], monitoring["alert_budgets"])],
            )
            prediction_path = artifact_root / "validation_predictions.npz"
            np.savez_compressed(
                prediction_path,
                transaction_id=data.transaction_ids[validation_indices],
                label=validation_labels.astype(np.int8),
                probability=restored_scores,
            )
            history_path = artifact_root / "learning_curve.json"
            _write_json(history_path, history)
            samples_path = artifact_root / "gpu_samples.json"
            _write_json(samples_path, [asdict(sample) for sample in monitor.samples])
            memory = memory_telemetry(device)
            split_manifest = json.loads(
                (
                    base
                    / "data_registry"
                    / "split_indices"
                    / str(config["dataset_id"])
                    / f"{config['split_id']}.json"
                ).read_text(encoding="utf-8")
            )
            ended_at = datetime.now(tz=UTC)
            record: dict[str, Any] = {
                "schema_version": "1.0.0",
                "phase": phase,
                "experiment_id": experiment_id,
                "status": "SUCCEEDED",
                "configuration_fingerprint": fingerprint,
                "git_revision": _git_revision(base),
                "dataset": {
                    "dataset_id": data.dataset_id,
                    "prepared_checksum": data.prepared_checksum,
                    "feature_fingerprint": inputs.feature_fingerprint,
                    "node_count": int(data.labels.size),
                    "source_edge_count": int(data.edge_index.shape[1]),
                    "permitted_real_edge_count": int(real_visible_edges.shape[1]),
                    "controlled_edge_count": int(inputs.edge_index.shape[1]),
                    "unknown_label_count": int((data.labels == -1).sum()),
                },
                "split": {
                    "split_id": str(config["split_id"]),
                    "split_fingerprint": str(split_manifest["fingerprint"]),
                    "split_checksum": str(split_manifest["indices_sha256"]),
                    "train_count": len(train_indices),
                    "validation_count": len(validation_indices),
                    "test_partition_loaded": False,
                },
                "model": {
                    "name": model_name,
                    "configuration": cast(dict[str, Any], config["models"])[model_name],
                    "parameters": parameter_counts(model),
                    "topology": topology,
                    "topology_audit": topology_record,
                },
                "training": {
                    "seed": seed,
                    "loss": loss_name,
                    "positive_weight": positive_weight,
                    "maximum_epochs": maximum_epochs,
                    "minimum_diagnostic_epochs": minimum_epochs,
                    "early_stopping_patience": patience,
                    "stopped_epoch": len(history),
                    "best_epoch": best_epoch,
                    "selection_metric": "validation_average_precision",
                    "training_seconds": training_seconds,
                    "epochs_per_second": len(history) / training_seconds,
                    "amp": use_amp,
                    "pin_memory": bool(training["pin_memory"]),
                    "non_blocking_transfers": bool(training["non_blocking_transfers"]),
                    "full_graph_batch": {
                        "nodes": int(inputs.native.shape[0]),
                        "edges": int(inputs.edge_index.shape[1]),
                        "supervised_train_nodes": len(train_indices),
                    },
                },
                "selection": {
                    "best_validation_average_precision": best_ap,
                    "threshold": selected_threshold,
                    "checkpoint_restore_maximum_score_delta": maximum_restore_delta,
                    "test_labels_used": False,
                },
                "metrics": {"validation": metrics},
                "gpu": {
                    "requested": str(execution["device"]),
                    "resolved": str(device),
                    "name": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
                    "torch_version": torch.__version__,
                    "torch_cuda_runtime": torch.version.cuda,
                    "cudnn_version": cast(Any, torch.backends.cudnn).version(),
                    "peak_allocated_mib": memory.peak_allocated_mib,
                    "peak_reserved_mib": memory.peak_reserved_mib,
                    "monitor": monitor.summary(),
                },
                "artifacts": {
                    "checkpoint": {
                        "path": checkpoint_path.relative_to(base).as_posix(),
                        "sha256": sha256_file(checkpoint_path),
                    },
                    "validation_predictions": {
                        "path": prediction_path.relative_to(base).as_posix(),
                        "sha256": sha256_file(prediction_path),
                    },
                    "learning_curve": {
                        "path": history_path.relative_to(base).as_posix(),
                        "sha256": sha256_file(history_path),
                    },
                    "gpu_samples": {
                        "path": samples_path.relative_to(base).as_posix(),
                        "sha256": sha256_file(samples_path),
                    },
                },
                "provenance": {
                    "configuration": config,
                    "preprocessing": preprocessing,
                    "start_time": started_at.isoformat(),
                    "end_time": ended_at.isoformat(),
                    "elapsed_seconds": (ended_at - started_at).total_seconds(),
                    "python": platform.python_version(),
                    "platform": platform.platform(),
                    "numpy": np.__version__,
                    "source_checksums": {
                        "phase25_trainer": sha256_file(Path(__file__)),
                        "portable_models": sha256_file(
                            base / "src" / "cetra_aml" / "models" / "portability.py"
                        ),
                        "sparse_gnn": sha256_file(base / "src" / "cetra_aml" / "models" / "gnn.py"),
                    },
                    "determinism": {
                        "seed_controlled": True,
                        "torch_deterministic_algorithms": True,
                        "cublas_workspace_config": os.environ.get(
                            "CUBLAS_WORKSPACE_CONFIG", "UNAVAILABLE"
                        ),
                        "bitwise_cuda_reproducibility_claimed": False,
                    },
                },
                "test_partition_accessed": False,
            }
            schema = "phase25_experiment" if phase == "PHASE_25A" else "phase25b_experiment"
            validate_record(record, schema)
            _write_json(registry_path, record)
            return record
    except BaseException as exc:
        monitor.stop()
        _record_failure(base, experiment_id, config, fingerprint, exc)
        raise
