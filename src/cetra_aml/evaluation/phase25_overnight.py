"""Standalone, resumable Phase 25 native AMLSim overnight GPU experiments.

This module extends the validation-only Phase 25C trainer without modifying its historical
artifacts.  Phase 25C checkpoints do not contain optimizer and RNG state, so every overnight
identity starts as a newly versioned run.  Once created, an overnight run is exactly resumable at
an epoch boundary from its own model, optimizer, scaler, early-stopping, and RNG state.
"""

from __future__ import annotations

import json
import math
import os
import platform
import random
import signal
import subprocess
import sys
import time
import traceback
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from threading import Event
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.metrics import average_precision_score, roc_auc_score
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25 import (
    GpuSample,
    NvidiaSmiMonitor,
    gpu_queue,
    select_validation_threshold,
    validation_metrics,
)
from cetra_aml.evaluation.phase25c import (
    LOSS_ARMS,
    MOTIF_VARIANTS,
    DevelopmentData,
    LossArm,
    MotifVariant,
    _camouflage_on_device,
    _class_weights,
    _forward_native,
    _git_revision,
    _move_partition,
    _move_subgraphs,
    _native_objective,
    _partition_scores,
    _resolved_model_config,
    _score_distribution,
    _seed,
    _slice_partition,
    _state_fingerprint,
    _subgraph_scores,
    load_native_config,
    prepare_development_data,
)
from cetra_aml.models.cetra_motif import (
    CetraMotifModel,
    build_cetra_motif_model,
    phase7_metadata_dict,
)
from cetra_aml.schema_validation import validate_record
from cetra_aml.utils.compute import memory_telemetry, reset_memory_telemetry

FloatArray = npt.NDArray[np.float64]
Comparison = Literal["motif_ablation", "rare_benchmark"]
RunStatus = Literal["SUCCEEDED", "PARTIAL", "FAILED"]

TRAINER_VERSION = "1.0.0"
TRAINER_IDENTITY_SHA256 = "c64dacfc2c2df0a6c58edb54ba57115af63b9e8fab3c37101246f1f494944b9d"
CANONICAL_SEEDS = (13, 29, 42, 71, 101)
SOURCE_PROTECTED_ROOTS = (
    "configs/models/phase25a",
    "configs/models/phase25b",
    "configs/models/phase25c",
    "evaluation_registry/phase25a",
    "evaluation_registry/phase25b",
    "evaluation_registry/phase25c",
)


@dataclass(frozen=True, slots=True)
class ExperimentSpec:
    """One independently registered overnight experiment."""

    priority: int
    family: str
    comparison: Comparison
    variant: MotifVariant
    loss: LossArm
    seed: int
    source_record_path: Path
    source_record: Mapping[str, Any]
    configuration_fingerprint: str
    experiment_id: str
    artifact_root: Path
    registry_path: Path
    smoke: bool = False

    @property
    def key(self) -> tuple[str, str, str, int]:
        """Return the scientific identity used for duplicate prevention."""
        return (self.comparison, self.variant, self.loss, self.seed)


@dataclass(frozen=True, slots=True)
class GpuDevelopmentData:
    """Approved Phase 25C development tensors resident on the one CUDA device."""

    source: DevelopmentData
    device: torch.device
    node_features: torch.Tensor
    train: Any
    validation: Any
    subgraph_nodes: torch.Tensor
    subgraph_train: Any
    subgraph_validation: Any


@dataclass(frozen=True, slots=True)
class RuntimePolicy:
    """Resolved wall-clock and training controls for one scheduler invocation."""

    deadline_monotonic: float
    maximum_epochs: int
    minimum_epochs: int
    patience: int
    minimum_improvement: float
    checkpoint_interval: int
    progress_interval: int
    stop_after_epoch: int | None = None


class ShutdownController:
    """Translate SIGINT/SIGTERM into a safe epoch-boundary checkpoint request."""

    def __init__(self) -> None:
        self.requested = Event()
        self.reason = "NOT_REQUESTED"
        self._previous: dict[int, Any] = {}

    def request(self, reason: str) -> None:
        """Request a graceful stop after the current epoch."""
        self.reason = reason
        self.requested.set()

    def __enter__(self) -> ShutdownController:
        def handler(signum: int, _frame: object) -> None:
            self.request(f"SIGNAL_{signum}")

        for signum in (signal.SIGINT, signal.SIGTERM):
            self._previous[signum] = signal.getsignal(signum)
            signal.signal(signum, handler)
        return self

    def __exit__(self, *_args: object) -> None:
        for signum, previous in self._previous.items():
            signal.signal(signum, previous)


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected a JSON object: {path}")
    return cast(dict[str, Any], value)


def _append_jsonl(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(dict(value), sort_keys=True) + "\n")
        stream.flush()


def _log(config: Mapping[str, Any], message: str) -> None:
    stamp = datetime.now(tz=UTC).isoformat()
    rendered = f"[{stamp}] {message}"
    print(rendered, flush=True)
    execution = cast(Mapping[str, Any], config["execution"])
    path = project_root() / str(execution["log_path"])
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(rendered + "\n")
        stream.flush()


def load_overnight_config(path: Path) -> dict[str, Any]:
    """Load and fail closed on the versioned overnight protocol."""
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("overnight configuration must be a mapping")
    config = cast(dict[str, Any], value)
    validate_overnight_config(config)
    return config


def _resolve_config_path(root: Path, path: Path | None) -> Path:
    candidate = path or Path("configs/models/phase25/overnight_training.yaml")
    return candidate if candidate.is_absolute() else root / candidate


def validate_overnight_config(config: Mapping[str, Any]) -> None:
    """Validate runtime, CUDA, queue, and scientific-firewall invariants."""
    if config.get("schema_version") != "1.0.0" or config.get("phase") != "PHASE_25_OVERNIGHT":
        raise ValueError("overnight configuration must identify schema 1.0.0 / PHASE_25_OVERNIGHT")
    if tuple(config.get("seeds", ())) != CANONICAL_SEEDS:
        raise ValueError("overnight seeds must be exactly 13, 29, 42, 71, and 101")
    if config.get("selection_metric") != "validation_average_precision":
        raise ValueError("validation average precision is the mandatory selection metric")
    training = cast(Mapping[str, Any], config["training"])
    maximum = int(training["default_maximum_epochs"])
    configurable = int(training["configurable_maximum_epochs"])
    minimum = int(training["minimum_diagnostic_epochs"])
    patience = int(training["early_stopping_patience"])
    if training.get("device") != "cuda" or training.get("allow_cpu_fallback") is not False:
        raise ValueError("overnight canonical training requires fail-closed CUDA")
    if not 1 <= maximum <= configurable <= 2000:
        raise ValueError("maximum epoch policy must satisfy 1 <= default <= configurable <= 2000")
    if not 0 <= minimum <= maximum:
        raise ValueError("minimum_diagnostic_epochs must be within the default epoch budget")
    if not 30 <= patience <= 50:
        raise ValueError("early_stopping_patience must be in the declared 30-50 range")
    if float(training["minimum_meaningful_improvement"]) <= 0.0:
        raise ValueError("minimum meaningful improvement must be positive")
    if training.get("test_partition_access") != "forbidden":
        raise ValueError("overnight training must forbid test-partition access")
    scientific = cast(Mapping[str, Any], config["scientific_contract"])
    required_false = (
        "exact_continuation_from_phase25c_claimed",
        "amlsim_test_features_tensorized",
        "amlsim_test_labels_used",
        "split_assignments_mutable",
    )
    if any(scientific.get(name) is not False for name in required_false):
        raise ValueError("overnight scientific firewall is not fail-closed")
    queue = config.get("queue")
    if not isinstance(queue, list) or not queue:
        raise ValueError("overnight queue must contain priority entries")
    priorities: list[int] = []
    for raw in queue:
        if not isinstance(raw, dict):
            raise ValueError("every queue entry must be a mapping")
        entry = cast(dict[str, Any], raw)
        if entry.get("variant") not in MOTIF_VARIANTS or entry.get("loss") not in LOSS_ARMS:
            raise ValueError(f"unsupported overnight queue entry: {entry}")
        priorities.append(int(entry["priority"]))
    if len(priorities) != len(set(priorities)):
        raise ValueError("overnight queue priorities must be unique")


def _phase25c_identity(record: Mapping[str, Any]) -> tuple[str, str, str, int] | None:
    if record.get("status") != "SUCCEEDED" or record.get("experiment_kind") != "native_motif":
        return None
    training = cast(Mapping[str, Any], record["training"])
    model = cast(Mapping[str, Any], record["model"])
    return (
        str(training["comparison"]),
        str(model["variant"]),
        str(training["loss"]),
        int(training["seed"]),
    )


def _validate_source_record(root: Path, path: Path, record: Mapping[str, Any]) -> None:
    validate_record(record, "phase25c_experiment")
    if record.get("test_partition_accessed") is not False:
        raise ValueError(f"source evidence accessed a test partition: {path}")
    artifacts = cast(Mapping[str, Any], record["artifacts"])
    for name in ("learning_curve", "checkpoint", "validation_predictions"):
        entry = cast(Mapping[str, Any], artifacts[name])
        artifact = root / str(entry["path"])
        if not artifact.is_file() or sha256_file(artifact) != entry["sha256"]:
            raise ValueError(f"invalid Phase 25C source artifact {name}: {artifact}")


def _source_history(root: Path, record: Mapping[str, Any]) -> list[dict[str, Any]]:
    entry = cast(Mapping[str, Any], cast(Mapping[str, Any], record["artifacts"])["learning_curve"])
    path = root / str(entry["path"])
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, list) or not value:
        raise ValueError(f"source learning curve is empty or malformed: {path}")
    return cast(list[dict[str, Any]], value)


def unresolved_convergence(
    record: Mapping[str, Any], history: Sequence[Mapping[str, Any]], eligibility: Mapping[str, Any]
) -> tuple[bool, dict[str, Any]]:
    """Classify a Phase 25C run without consulting test performance."""
    training = cast(Mapping[str, Any], record["training"])
    maximum = int(training["maximum_epochs"])
    stopped = int(training["stopped_epoch"])
    best_epoch = int(training["best_epoch"])
    ceiling_hit = stopped >= maximum
    tail = int(eligibility["promising_best_epoch_tail"])
    window = min(int(eligibility["trailing_window_epochs"]), len(history))
    min_gain = float(eligibility["minimum_trailing_ap_gain"])
    values = [float(row["validation_average_precision"]) for row in history]
    earlier = values[:-window]
    trailing = values[-window:]
    trailing_gain = max(trailing) - max(earlier) if earlier else 0.0
    best_in_tail = best_epoch >= max(1, maximum - tail + 1)
    promising = best_in_tail or trailing_gain >= min_gain
    unresolved = ceiling_hit and promising
    return unresolved, {
        "ceiling_hit": ceiling_hit,
        "best_epoch_in_tail": best_in_tail,
        "trailing_window_epochs": window,
        "trailing_ap_gain": trailing_gain,
        "minimum_trailing_ap_gain": min_gain,
        "classification": "UNRESOLVED_AT_CEILING" if unresolved else "NOT_ELIGIBLE",
    }


def _spec_fingerprint(
    root: Path,
    config: Mapping[str, Any],
    identity: Mapping[str, Any],
    source_record_path: Path,
    *,
    maximum_epochs: int,
    smoke: bool,
) -> str:
    base_path = root / str(config["base_training_config"])
    training = cast(Mapping[str, Any], config["training"])
    return stable_sha256(
        {
            "trainer_version": TRAINER_VERSION,
            # The v1 training contract digest is frozen so documentation and
            # validator-only maintenance cannot fork resumable experiment IDs.
            # Actual runtime source bytes remain recorded in run provenance.
            "trainer_sha256": TRAINER_IDENTITY_SHA256,
            "base_training_config_sha256": sha256_file(base_path),
            "identity": dict(identity),
            "maximum_epochs": maximum_epochs,
            "minimum_diagnostic_epochs": int(training["minimum_diagnostic_epochs"]),
            "early_stopping_patience": int(training["early_stopping_patience"]),
            "minimum_meaningful_improvement": float(training["minimum_meaningful_improvement"]),
            "source_record_sha256": sha256_file(source_record_path),
            "smoke": smoke,
        }
    )


def _make_spec(
    root: Path,
    config: Mapping[str, Any],
    entry: Mapping[str, Any],
    seed: int,
    source_path: Path,
    source_record: Mapping[str, Any],
    maximum_epochs: int,
    *,
    smoke: bool = False,
) -> ExperimentSpec:
    identity = {
        "comparison": str(entry["comparison"]),
        "variant": str(entry["variant"]),
        "loss": str(entry["loss"]),
        "seed": seed,
    }
    fingerprint = _spec_fingerprint(
        root,
        config,
        identity,
        source_path,
        maximum_epochs=maximum_epochs,
        smoke=smoke,
    )
    smoke_tag = "smoke-" if smoke else ""
    experiment_id = (
        f"phase25o-{smoke_tag}amlsim-{identity['comparison']}-{identity['variant']}-"
        f"{identity['loss']}-s{seed}-{fingerprint[:12]}"
    )
    execution = cast(Mapping[str, Any], config["execution"])
    artifact_base = root / str(execution["artifact_root"])
    registry_base = root / str(execution["registry_root"])
    if smoke:
        artifact_base /= "smoke"
        registry_base /= "smoke"
    return ExperimentSpec(
        priority=int(entry["priority"]),
        family=str(entry["family"]),
        comparison=cast(Comparison, identity["comparison"]),
        variant=cast(MotifVariant, identity["variant"]),
        loss=cast(LossArm, identity["loss"]),
        seed=seed,
        source_record_path=source_path,
        source_record=source_record,
        configuration_fingerprint=fingerprint,
        experiment_id=experiment_id,
        artifact_root=artifact_base / experiment_id,
        registry_path=registry_base / "runs" / f"{experiment_id}.json",
        smoke=smoke,
    )


def discover_experiments(
    root: Path, config: Mapping[str, Any], maximum_epochs: int
) -> list[ExperimentSpec]:
    """Discover unresolved source runs and expand matched full-model comparisons."""
    eligibility = cast(Mapping[str, Any], config["eligibility"])
    source_root = root / str(eligibility["source_registry"])
    sources: dict[tuple[str, str, str, int], tuple[Path, dict[str, Any]]] = {}
    classifications: dict[tuple[str, str, str, int], bool] = {}
    for path in sorted(source_root.glob("*.json")):
        if path.name.endswith(".failure.json"):
            continue
        record = _load_json(path)
        identity = _phase25c_identity(record)
        if identity is None:
            continue
        existing = sources.get(identity)
        if existing is not None:
            existing_end = str(cast(Mapping[str, Any], existing[1]["provenance"])["end_time"])
            candidate_end = str(cast(Mapping[str, Any], record["provenance"])["end_time"])
            if candidate_end <= existing_end:
                continue
        _validate_source_record(root, path, record)
        sources[identity] = (path, record)
    for key, (_path, record) in sources.items():
        classifications[key] = unresolved_convergence(
            record, _source_history(root, record), eligibility
        )[0]

    full_seeds = {
        seed
        for comparison, variant, _loss, seed in sources
        if variant == "full"
        and any(
            classifications.get((candidate_comparison, "full", candidate_loss, seed), False)
            for candidate_comparison, candidate_loss in (
                ("motif_ablation", "inverse_frequency_bce"),
                ("rare_benchmark", "bce"),
                ("rare_benchmark", "cetra_rare"),
            )
        )
    }
    specs: list[ExperimentSpec] = []
    queue = cast(list[dict[str, Any]], config["queue"])
    for entry in sorted(queue, key=lambda item: int(item["priority"])):
        for seed in CANONICAL_SEEDS:
            key = (
                str(entry["comparison"]),
                str(entry["variant"]),
                str(entry["loss"]),
                seed,
            )
            source = sources.get(key)
            if source is None:
                continue
            eligible = seed in full_seeds if entry["variant"] == "full" else classifications[key]
            if not eligible:
                continue
            specs.append(
                _make_spec(
                    root,
                    config,
                    entry,
                    seed,
                    source[0],
                    source[1],
                    maximum_epochs,
                )
            )
    return sorted(specs, key=lambda item: (item.priority, CANONICAL_SEEDS.index(item.seed)))


def _artifact_entry(path: Path, root: Path) -> dict[str, str]:
    return {"path": path.relative_to(root).as_posix(), "sha256": sha256_file(path)}


def _validate_artifact_entry(root: Path, entry: Mapping[str, Any]) -> None:
    path = root / str(entry["path"])
    if not path.is_file() or sha256_file(path) != entry.get("sha256"):
        raise ValueError(f"artifact checksum mismatch: {path}")


def reusable_success(root: Path, spec: ExperimentSpec) -> bool:
    """Return true only for a schema-valid, checksum-valid, identical successful run."""
    if not spec.registry_path.is_file():
        return False
    record = _load_json(spec.registry_path)
    if record.get("status") != "SUCCEEDED":
        return False
    if record.get("configuration_fingerprint") != spec.configuration_fingerprint:
        return False
    validate_record(record, "phase25_overnight_experiment")
    for entry in cast(Mapping[str, Any], record["artifacts"]).values():
        if isinstance(entry, dict) and "path" in entry and "sha256" in entry:
            _validate_artifact_entry(root, cast(Mapping[str, Any], entry))
    return True


def _capture_rng_state() -> dict[str, Any]:
    numpy_state = cast(tuple[str, npt.NDArray[np.uint32], int, int, float], np.random.get_state())
    return {
        "python": random.getstate(),
        "numpy": {
            "name": numpy_state[0],
            "keys": torch.from_numpy(numpy_state[1].copy()),
            "position": int(numpy_state[2]),
            "has_gauss": int(numpy_state[3]),
            "cached_gaussian": float(numpy_state[4]),
        },
        "torch_cpu": torch.get_rng_state(),
        "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [],
    }


def _restore_rng_state(state: Mapping[str, Any]) -> None:
    random.setstate(cast(tuple[Any, ...], state["python"]))
    numpy_state = cast(Mapping[str, Any], state["numpy"])
    keys = cast(torch.Tensor, numpy_state["keys"]).cpu().numpy().astype(np.uint32, copy=False)
    np.random.set_state(
        (
            str(numpy_state["name"]),
            keys,
            int(numpy_state["position"]),
            int(numpy_state["has_gauss"]),
            float(numpy_state["cached_gaussian"]),
        )
    )
    torch.set_rng_state(cast(torch.Tensor, state["torch_cpu"]))
    cuda_state = cast(list[torch.Tensor], state["torch_cuda"])
    if cuda_state and torch.cuda.is_available():
        torch.cuda.set_rng_state_all(cuda_state)


def _atomic_torch_save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        torch.save(value, temporary)
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _load_checkpoint(path: Path, spec: ExperimentSpec) -> dict[str, Any]:
    value = torch.load(path, map_location="cpu", weights_only=True)
    if not isinstance(value, dict):
        raise ValueError("overnight checkpoint is not a mapping")
    checkpoint = cast(dict[str, Any], value)
    if checkpoint.get("configuration_fingerprint") != spec.configuration_fingerprint:
        raise ValueError("overnight checkpoint configuration fingerprint mismatch")
    if checkpoint.get("experiment_id") != spec.experiment_id:
        raise ValueError("overnight checkpoint experiment identity mismatch")
    if checkpoint.get("test_partition_accessed") is not False:
        raise ValueError("overnight checkpoint test firewall is not closed")
    return checkpoint


def _move_development_data(data: DevelopmentData, device: torch.device) -> GpuDevelopmentData:
    if data.metadata.get("test_transaction_features_tensorized") is not False:
        raise ValueError("AMLSim test transaction features were tensorized")
    if data.metadata.get("test_transaction_labels_indexed") is not False:
        raise ValueError("AMLSim test labels were indexed")
    return GpuDevelopmentData(
        source=data,
        device=device,
        node_features=data.node_features.to(device),
        train=_move_partition(data.train, device),
        validation=_move_partition(data.validation, device),
        subgraph_nodes=data.subgraph_node_features.to(device),
        subgraph_train=_move_subgraphs(data.subgraph_train, device),
        subgraph_validation=_move_subgraphs(data.subgraph_validation, device),
    )


def _progress(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    monitor: NvidiaSmiMonitor,
    row: Mapping[str, Any],
    *,
    best_ap: float,
    best_epoch: int,
    stale: int,
    patience: int,
    elapsed: float,
    completed: int,
    remaining: int,
) -> None:
    sample = monitor.samples[-1] if monitor.samples else None
    payload = {
        "timestamp": datetime.now(tz=UTC).isoformat(),
        "experiment_id": spec.experiment_id,
        "family": spec.family,
        "seed": spec.seed,
        "epoch": int(row["epoch"]),
        "maximum_epochs": int(row["maximum_epochs"]),
        "training_loss": float(row["training_objective_mean"]),
        "validation_average_precision": float(row["validation_average_precision"]),
        "best_validation_average_precision": best_ap,
        "best_epoch": best_epoch,
        "early_stopping_stale_epochs": stale,
        "early_stopping_patience": patience,
        "elapsed_seconds": elapsed,
        "gpu_utilization_percent": sample.utilization_percent if sample else None,
        "vram_used_mib": sample.memory_used_mib if sample else None,
        "completed_experiments": completed,
        "remaining_experiments": remaining,
    }
    monitoring = cast(Mapping[str, Any], config["monitoring"])
    if monitoring.get("jsonl_progress") is True:
        execution = cast(Mapping[str, Any], config["execution"])
        _append_jsonl(root / str(execution["progress_path"]), payload)
    gpu_text = (
        f"{sample.utilization_percent:.0f}%/{sample.memory_used_mib:.0f} MiB"
        if sample is not None
        else "pending"
    )
    message = (
        f"current={spec.family}/s{spec.seed} epoch={payload['epoch']}/{payload['maximum_epochs']} "
        f"loss={payload['training_loss']:.6f} val_ap={payload['validation_average_precision']:.6f} "
        f"best_ap={best_ap:.6f}@{best_epoch} stale={stale}/{patience} "
        f"elapsed={elapsed / 60.0:.1f}m gpu={gpu_text} "
        f"completed={completed} remaining={remaining}"
    )
    _log(config, message)


def _checkpoint_payload(
    spec: ExperimentSpec,
    model: CetraMotifModel,
    optimizer: torch.optim.Optimizer,
    scaler: Any,
    history: list[dict[str, Any]],
    *,
    best_state: Mapping[str, torch.Tensor],
    best_ap: float,
    best_epoch: int,
    early_stop_reference_ap: float,
    stale: int,
    initial_fingerprint: str,
    training_seconds: float,
    resume_count: int,
) -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "experiment_id": spec.experiment_id,
        "configuration_fingerprint": spec.configuration_fingerprint,
        "epoch": int(history[-1]["epoch"]),
        "model_state_dict": {
            name: value.detach().cpu().clone() for name, value in model.state_dict().items()
        },
        "optimizer_state_dict": optimizer.state_dict(),
        "scaler_state_dict": scaler.state_dict(),
        "best_state_dict": dict(best_state),
        "best_validation_average_precision": best_ap,
        "best_epoch": best_epoch,
        "early_stop_reference_ap": early_stop_reference_ap,
        "stale_epochs": stale,
        "history": history,
        "rng_state": _capture_rng_state(),
        "initialization_fingerprint": initial_fingerprint,
        "training_seconds": training_seconds,
        "resume_count": resume_count,
        "test_partition_accessed": False,
    }


def _source_convergence(
    spec: ExperimentSpec, root: Path, config: Mapping[str, Any]
) -> dict[str, Any]:
    unresolved, diagnosis = unresolved_convergence(
        spec.source_record,
        _source_history(root, spec.source_record),
        cast(Mapping[str, Any], config["eligibility"]),
    )
    diagnosis["eligible"] = unresolved
    return diagnosis


def _record_common(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    gpu_data: GpuDevelopmentData,
    model: CetraMotifModel,
    model_config: Mapping[str, Any],
    history: Sequence[Mapping[str, Any]],
    monitor: NvidiaSmiMonitor,
    policy: RuntimePolicy,
    *,
    status: RunStatus,
    best_ap: float | None,
    best_epoch: int,
    initial_fingerprint: str,
    training_seconds: float,
    resume_count: int,
    artifacts: Mapping[str, Any],
    convergence_outcome: str,
    stop_reason: str,
) -> dict[str, Any]:
    source_training = cast(Mapping[str, Any], spec.source_record["training"])
    source_selection = cast(Mapping[str, Any], spec.source_record["selection"])
    data = gpu_data.source
    memory = memory_telemetry(gpu_data.device)
    record: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "experiment_id": spec.experiment_id,
        "identity": {
            "comparison": spec.comparison,
            "variant": spec.variant,
            "loss": spec.loss,
            "seed": spec.seed,
            "family": spec.family,
            "priority": spec.priority,
        },
        "status": status,
        "configuration_fingerprint": spec.configuration_fingerprint,
        "git_revision": _git_revision(root),
        "dataset": dict(data.metadata),
        "split": {
            "split_id": config["split_id"],
            "split_fingerprint": data.metadata["split_fingerprint"],
            "split_checksum": data.metadata["split_artifact_checksum"],
            "train_count": len(gpu_data.train.temporal.labels),
            "validation_count": len(gpu_data.validation.temporal.labels),
            "test_partition_loaded": False,
            "test_labels_used": False,
        },
        "model": {
            "name": "cetra_motif",
            "variant": spec.variant,
            "configuration": dict(model_config),
            "metadata": phase7_metadata_dict(model, model_config),
            "initialization_fingerprint": initial_fingerprint,
            "temporal_encoder_semantics": (
                "causal_gru_history_encoder_not_temporal_graph_message_passing"
            ),
        },
        "training": {
            "seed": spec.seed,
            "loss": spec.loss,
            "comparison": spec.comparison,
            "maximum_epochs": policy.maximum_epochs,
            "minimum_diagnostic_epochs": policy.minimum_epochs,
            "early_stopping_patience": policy.patience,
            "minimum_meaningful_improvement": policy.minimum_improvement,
            "stopped_epoch": int(history[-1]["epoch"]) if history else 0,
            "selection_metric": "validation_average_precision",
            "training_seconds": training_seconds,
            "optimizer": "AdamW",
            "resume_count": resume_count,
            "continuation_mode": (
                "exact_overnight_checkpoint_resume" if resume_count else "fresh_versioned_run"
            ),
            "source_phase25c_maximum_epochs": int(source_training["maximum_epochs"]),
            "source_phase25c_best_epoch": int(source_training["best_epoch"]),
            "stop_reason": stop_reason,
        },
        "selection": {
            "best_validation_average_precision": best_ap,
            "best_epoch": best_epoch,
            "source_phase25c_best_validation_average_precision": float(
                source_selection["best_validation_average_precision"]
            ),
            "validation_ap_improvement_over_source": (
                best_ap - float(source_selection["best_validation_average_precision"])
                if best_ap is not None
                else None
            ),
            "test_labels_used": False,
        },
        "convergence": {
            "outcome": convergence_outcome,
            "source_phase25c": _source_convergence(spec, root, config),
        },
        "metrics": {},
        "gpu": {
            "requested": "cuda",
            "resolved": str(gpu_data.device),
            "name": torch.cuda.get_device_name(gpu_data.device),
            "torch_version": torch.__version__,
            "torch_cuda_runtime": torch.version.cuda,
            "peak_allocated_mib": memory.peak_allocated_mib,
            "peak_reserved_mib": memory.peak_reserved_mib,
            "monitor": monitor.summary(),
        },
        "artifacts": dict(artifacts),
        "provenance": {
            "source_phase25c_experiment_id": spec.source_record["experiment_id"],
            "source_phase25c_record_path": spec.source_record_path.relative_to(root).as_posix(),
            "source_phase25c_record_sha256": sha256_file(spec.source_record_path),
            "phase25c_checkpoint_used_for_initialization": False,
            "exact_continuation_from_phase25c_claimed": False,
            "trainer_version": TRAINER_VERSION,
            "trainer_sha256": sha256_file(Path(__file__)),
            "python": platform.python_version(),
            "platform": platform.platform(),
            "recorded_at": datetime.now(tz=UTC).isoformat(),
        },
        "test_partition_accessed": False,
    }
    return record


def _save_partial_record(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    gpu_data: GpuDevelopmentData,
    model: CetraMotifModel,
    model_config: Mapping[str, Any],
    history: list[dict[str, Any]],
    monitor: NvidiaSmiMonitor,
    policy: RuntimePolicy,
    *,
    best_ap: float,
    best_epoch: int,
    initial_fingerprint: str,
    training_seconds: float,
    resume_count: int,
    stop_reason: str,
) -> dict[str, Any]:
    latest = spec.artifact_root / "latest_checkpoint.pt"
    history_path = spec.artifact_root / "learning_curve.json"
    gpu_path = spec.artifact_root / "gpu_samples.json"
    _write_json(history_path, history)
    _write_json(gpu_path, [asdict(sample) for sample in monitor.samples])
    record = _record_common(
        root,
        config,
        spec,
        gpu_data,
        model,
        model_config,
        history,
        monitor,
        policy,
        status="PARTIAL",
        best_ap=best_ap,
        best_epoch=best_epoch,
        initial_fingerprint=initial_fingerprint,
        training_seconds=training_seconds,
        resume_count=resume_count,
        artifacts={
            "latest_checkpoint": _artifact_entry(latest, root),
            "learning_curve": _artifact_entry(history_path, root),
            "gpu_samples": _artifact_entry(gpu_path, root),
        },
        convergence_outcome="PARTIAL_SAFE_CHECKPOINT",
        stop_reason=stop_reason,
    )
    validate_record(record, "phase25_overnight_experiment")
    _write_json(spec.registry_path, record)
    return record


def _complete_record(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    gpu_data: GpuDevelopmentData,
    model: CetraMotifModel,
    model_config: Mapping[str, Any],
    history: list[dict[str, Any]],
    monitor: NvidiaSmiMonitor,
    policy: RuntimePolicy,
    *,
    best_state: Mapping[str, torch.Tensor],
    best_ap: float,
    best_epoch: int,
    best_scores: FloatArray,
    initial_fingerprint: str,
    training_seconds: float,
    resume_count: int,
    convergence_outcome: str,
) -> dict[str, Any]:
    model.load_state_dict(best_state)
    best_path = spec.artifact_root / "best_checkpoint.pt"
    _atomic_torch_save(
        best_path,
        {
            "state_dict": dict(best_state),
            "model_name": "cetra_motif",
            "model_configuration": dict(model_config),
            "configuration_fingerprint": spec.configuration_fingerprint,
            "initialization_fingerprint": initial_fingerprint,
            "seed": spec.seed,
            "best_epoch": best_epoch,
            "best_validation_average_precision": best_ap,
            "test_partition_accessed": False,
        },
    )
    restored = build_cetra_motif_model("cetra_motif", model_config).to(gpu_data.device)
    checkpoint = torch.load(best_path, map_location="cpu", weights_only=True)
    restored.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["state_dict"]))
    restored.eval()
    validation_batch_size = int(
        cast(
            Mapping[str, Any],
            load_native_config(root / str(config["base_training_config"]))["training"],
        )["validation_batch_size"]
    )
    with torch.no_grad():
        restored_scores = _partition_scores(
            restored,
            gpu_data.node_features,
            gpu_data.validation,
            batch_size=validation_batch_size,
        )
        restored_subgraph_scores, restored_subgraph_labels, typology = _subgraph_scores(
            restored, gpu_data.subgraph_nodes, gpu_data.subgraph_validation
        )
    restore_delta = float(np.max(np.abs(restored_scores - best_scores)))
    if restore_delta > 1e-6:
        raise RuntimeError("overnight best-checkpoint restore parity failed")
    labels = gpu_data.validation.temporal.labels.cpu().numpy().astype(np.int64)
    monitoring = cast(Mapping[str, Any], config["monitoring"])
    selected = select_validation_threshold(labels, restored_scores)
    transaction_metrics = validation_metrics(
        labels,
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
    predictions = spec.artifact_root / "validation_predictions.npz"
    np.savez_compressed(
        predictions,
        transaction_id=gpu_data.validation.temporal.identifiers.cpu().numpy(),
        label=labels.astype(np.int8),
        probability=restored_scores,
    )
    subgraph_predictions = spec.artifact_root / "validation_subgraph_predictions.npz"
    np.savez_compressed(
        subgraph_predictions,
        subgraph_id=np.asarray(gpu_data.subgraph_validation.group_ids),
        label=restored_subgraph_labels.astype(np.int8),
        probability=restored_subgraph_scores,
        typology_label=gpu_data.subgraph_validation.typology_labels.cpu().numpy(),
        typology_prediction=np.asarray(typology.get("predictions", []), dtype=np.int64),
    )
    history_path = spec.artifact_root / "learning_curve.json"
    gpu_path = spec.artifact_root / "gpu_samples.json"
    _write_json(history_path, history)
    _write_json(gpu_path, [asdict(sample) for sample in monitor.samples])
    latest = spec.artifact_root / "latest_checkpoint.pt"
    record = _record_common(
        root,
        config,
        spec,
        gpu_data,
        restored,
        model_config,
        history,
        monitor,
        policy,
        status="SUCCEEDED",
        best_ap=best_ap,
        best_epoch=best_epoch,
        initial_fingerprint=initial_fingerprint,
        training_seconds=training_seconds,
        resume_count=resume_count,
        artifacts={
            "latest_checkpoint": _artifact_entry(latest, root),
            "best_checkpoint": _artifact_entry(best_path, root),
            "validation_predictions": _artifact_entry(predictions, root),
            "validation_subgraph_predictions": _artifact_entry(subgraph_predictions, root),
            "learning_curve": _artifact_entry(history_path, root),
            "gpu_samples": _artifact_entry(gpu_path, root),
        },
        convergence_outcome=convergence_outcome,
        stop_reason=convergence_outcome,
    )
    record["selection"].update(
        {
            "threshold": selected,
            "checkpoint_restore_maximum_score_delta": restore_delta,
        }
    )
    record["metrics"] = {
        "validation_transaction": transaction_metrics,
        "validation_subgraph": subgraph_metrics,
        "validation_typology": {
            key: value for key, value in typology.items() if key != "predictions"
        },
        "score_distribution": _score_distribution(labels, restored_scores),
    }
    validate_record(record, "phase25_overnight_experiment")
    _write_json(spec.registry_path, record)
    return record


def _train_one(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    gpu_data: GpuDevelopmentData,
    policy: RuntimePolicy,
    shutdown: ShutdownController,
    *,
    completed_count: int,
    remaining_count: int,
) -> dict[str, Any]:
    spec.artifact_root.mkdir(parents=True, exist_ok=True)
    spec.registry_path.parent.mkdir(parents=True, exist_ok=True)
    base_config = load_native_config(root / str(config["base_training_config"]))
    model_config = _resolved_model_config(base_config, spec.variant)
    training = cast(Mapping[str, Any], base_config["training"])
    _seed(spec.seed)
    model = build_cetra_motif_model("cetra_motif", model_config).to(gpu_data.device)
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(model_config["learning_rate"]),
        weight_decay=float(model_config["weight_decay"]),
    )
    use_amp = bool(training["amp"])
    scaler = cast(Any, torch.amp).GradScaler("cuda", enabled=use_amp)
    latest = spec.artifact_root / "latest_checkpoint.pt"
    history: list[dict[str, Any]] = []
    best_ap = -math.inf
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    best_scores = np.empty(0, dtype=np.float64)
    early_stop_reference_ap = -math.inf
    stale = 0
    resume_count = 0
    training_seconds_before = 0.0
    initial_fingerprint = _state_fingerprint(model)
    start_epoch = 1
    if latest.is_file():
        checkpoint = _load_checkpoint(latest, spec)
        model.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["model_state_dict"]))
        optimizer.load_state_dict(cast(dict[str, Any], checkpoint["optimizer_state_dict"]))
        scaler.load_state_dict(cast(dict[str, Any], checkpoint["scaler_state_dict"]))
        best_state = cast(dict[str, torch.Tensor], checkpoint["best_state_dict"])
        best_ap = float(checkpoint["best_validation_average_precision"])
        best_epoch = int(checkpoint["best_epoch"])
        early_stop_reference_ap = float(checkpoint["early_stop_reference_ap"])
        stale = int(checkpoint["stale_epochs"])
        history = cast(list[dict[str, Any]], checkpoint["history"])
        initial_fingerprint = str(checkpoint["initialization_fingerprint"])
        training_seconds_before = float(checkpoint["training_seconds"])
        resume_count = int(checkpoint.get("resume_count", 0)) + 1
        start_epoch = int(checkpoint["epoch"]) + 1
        _restore_rng_state(cast(Mapping[str, Any], checkpoint["rng_state"]))
        with torch.no_grad():
            model.load_state_dict(best_state)
            best_scores = _partition_scores(
                model,
                gpu_data.node_features,
                gpu_data.validation,
                batch_size=int(training["validation_batch_size"]),
            )
            model.load_state_dict(cast(dict[str, torch.Tensor], checkpoint["model_state_dict"]))
        _log(config, f"resuming {spec.experiment_id} at epoch {start_epoch}")

    weights = _class_weights(gpu_data.train.temporal.labels, spec.loss, base_config)
    batch_size = int(training["event_batch_size"])
    validation_batch_size = int(training["validation_batch_size"])
    monitor = NvidiaSmiMonitor(
        float(cast(Mapping[str, Any], config["monitoring"])["nvidia_smi_interval_seconds"])
    )
    prior_gpu_path = spec.artifact_root / "gpu_samples.json"
    if prior_gpu_path.is_file():
        prior_samples = json.loads(prior_gpu_path.read_text(encoding="utf-8"))
        if not isinstance(prior_samples, list):
            raise ValueError("overnight GPU telemetry must be a list")
        monitor.samples.extend(
            GpuSample(**cast(dict[str, float], row))
            for row in prior_samples
            if isinstance(row, dict)
        )
    reset_memory_telemetry(gpu_data.device)
    monitor.start()
    attempt_started = time.perf_counter()
    convergence_outcome = "MAXIMUM_EPOCHS_REACHED_WITHOUT_PATIENCE"
    try:
        if start_epoch > policy.maximum_epochs:
            convergence_outcome = "MAXIMUM_EPOCHS_ALREADY_REACHED"
        for epoch in range(start_epoch, policy.maximum_epochs + 1):
            epoch_started = time.perf_counter()
            model.train()
            batch_losses: list[float] = []
            gradient_norms: list[float] = []
            rare_audits: list[dict[str, Any]] = []
            for start in range(0, len(gpu_data.train.temporal.labels), batch_size):
                stop = min(start + batch_size, len(gpu_data.train.temporal.labels))
                batch = _slice_partition(gpu_data.train, start, stop)
                optimizer.zero_grad(set_to_none=True)
                with torch.autocast(device_type="cuda", dtype=torch.float16, enabled=use_amp):
                    clean = _forward_native(model, gpu_data.node_features, batch)
                    camouflage = None
                    if float(model_config.get("lambda_camouflage", 0.0)) > 0.0:
                        camouflaged = _camouflage_on_device(
                            batch,
                            probability=float(model_config["camouflage_probability"]),
                            seed=spec.seed + epoch * 1_000_003 + start,
                        )
                        camouflage = _forward_native(model, gpu_data.node_features, camouflaged)
                    objective, _, rare_audit = _native_objective(
                        clean,
                        batch.temporal.labels,
                        batch.subgraph_features,
                        loss=spec.loss,
                        weights=weights,
                        config=base_config,
                        model_config=model_config,
                        seed=spec.seed + epoch * 1_000_003 + start,
                        camouflage=camouflage,
                    )
                if not torch.isfinite(objective):
                    raise FloatingPointError("non-finite overnight transaction objective")
                scaler.scale(objective).backward()
                scaler.unscale_(optimizer)
                gradient_norm = float(
                    nn.utils.clip_grad_norm_(
                        model.parameters(), float(training["gradient_clip"])
                    ).detach()
                )
                if not math.isfinite(gradient_norm):
                    raise FloatingPointError("non-finite overnight transaction gradient")
                scaler.step(optimizer)
                scaler.update()
                batch_losses.append(float(objective.detach().cpu()))
                gradient_norms.append(gradient_norm)
                if rare_audit is not None:
                    rare_audits.append(rare_audit)
            optimizer.zero_grad(set_to_none=True)
            auxiliary = _forward_native(
                model,
                gpu_data.subgraph_nodes,
                gpu_data.subgraph_train.events,
                group_index=gpu_data.subgraph_train.group_index,
                group_count=len(gpu_data.subgraph_train.labels),
            )
            auxiliary_objective, auxiliary_components, auxiliary_rare = _native_objective(
                auxiliary,
                gpu_data.subgraph_train.events.temporal.labels,
                gpu_data.subgraph_train.events.subgraph_features,
                loss=spec.loss,
                weights=weights,
                config=base_config,
                model_config=model_config,
                seed=spec.seed + epoch * 9_999_991,
                subgraph_labels=gpu_data.subgraph_train.labels,
                typology_labels=(
                    gpu_data.subgraph_train.typology_labels if model.typology_enabled else None
                ),
                group_index=gpu_data.subgraph_train.group_index,
            )
            if not torch.isfinite(auxiliary_objective):
                raise FloatingPointError("non-finite overnight auxiliary objective")
            auxiliary_objective.backward()  # type: ignore[no-untyped-call]
            auxiliary_gradient_norm = float(
                nn.utils.clip_grad_norm_(
                    model.parameters(), float(training["gradient_clip"])
                ).detach()
            )
            if not math.isfinite(auxiliary_gradient_norm):
                raise FloatingPointError("non-finite overnight auxiliary gradient")
            optimizer.step()
            gradient_norms.append(auxiliary_gradient_norm)
            if auxiliary_rare is not None:
                rare_audits.append(auxiliary_rare)
            model.eval()
            with torch.no_grad():
                validation_scores = _partition_scores(
                    model,
                    gpu_data.node_features,
                    gpu_data.validation,
                    batch_size=validation_batch_size,
                )
                subgraph_scores, subgraph_labels, typology = _subgraph_scores(
                    model, gpu_data.subgraph_nodes, gpu_data.subgraph_validation
                )
            labels = gpu_data.validation.temporal.labels.cpu().numpy().astype(np.int64)
            validation_ap = float(average_precision_score(labels, validation_scores))
            validation_roc = float(roc_auc_score(labels, validation_scores))
            subgraph_ap = float(average_precision_score(subgraph_labels, subgraph_scores))
            best_improved = validation_ap > best_ap
            meaningful_improved = (
                validation_ap > early_stop_reference_ap + policy.minimum_improvement
            )
            if best_improved:
                best_ap = validation_ap
                best_epoch = epoch
                best_scores = validation_scores.copy()
                best_state = {
                    name: value.detach().cpu().clone() for name, value in model.state_dict().items()
                }
            if meaningful_improved:
                early_stop_reference_ap = validation_ap
                stale = 0
            else:
                stale += 1
            elapsed = training_seconds_before + time.perf_counter() - attempt_started
            row: dict[str, Any] = {
                "epoch": epoch,
                "maximum_epochs": policy.maximum_epochs,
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
                "best_improved": best_improved,
                "meaningful_early_stopping_improvement": meaningful_improved,
                "stale_epochs": stale,
            }
            history.append(row)
            if best_state is None:
                raise RuntimeError("overnight trainer produced no best state")
            payload = _checkpoint_payload(
                spec,
                model,
                optimizer,
                scaler,
                history,
                best_state=best_state,
                best_ap=best_ap,
                best_epoch=best_epoch,
                early_stop_reference_ap=early_stop_reference_ap,
                stale=stale,
                initial_fingerprint=initial_fingerprint,
                training_seconds=elapsed,
                resume_count=resume_count,
            )
            should_stop = shutdown.requested.is_set()
            stop_reason = shutdown.reason
            if time.monotonic() >= policy.deadline_monotonic:
                should_stop = True
                stop_reason = "RUNTIME_BUDGET_EXPIRED"
            if policy.stop_after_epoch is not None and epoch >= policy.stop_after_epoch:
                should_stop = True
                stop_reason = "SMOKE_SIMULATED_INTERRUPTION"
            periodic = epoch % policy.checkpoint_interval == 0
            early_stopped = epoch >= policy.minimum_epochs and stale >= policy.patience
            if periodic or should_stop or early_stopped or epoch == policy.maximum_epochs:
                _atomic_torch_save(latest, payload)
                _write_json(spec.artifact_root / "learning_curve.json", history)
            if epoch % policy.progress_interval == 0:
                _progress(
                    root,
                    config,
                    spec,
                    monitor,
                    row,
                    best_ap=best_ap,
                    best_epoch=best_epoch,
                    stale=stale,
                    patience=policy.patience,
                    elapsed=elapsed,
                    completed=completed_count,
                    remaining=remaining_count,
                )
            if should_stop:
                monitor.stop()
                return _save_partial_record(
                    root,
                    config,
                    spec,
                    gpu_data,
                    model,
                    model_config,
                    history,
                    monitor,
                    policy,
                    best_ap=best_ap,
                    best_epoch=best_epoch,
                    initial_fingerprint=initial_fingerprint,
                    training_seconds=elapsed,
                    resume_count=resume_count,
                    stop_reason=stop_reason,
                )
            if early_stopped:
                convergence_outcome = "EARLY_STOPPED_BY_VALIDATION_PATIENCE"
                break
        monitor.stop()
        if best_state is None or not history:
            raise RuntimeError("overnight trainer completed without validation evidence")
        training_seconds = training_seconds_before + time.perf_counter() - attempt_started
        return _complete_record(
            root,
            config,
            spec,
            gpu_data,
            model,
            model_config,
            history,
            monitor,
            policy,
            best_state=best_state,
            best_ap=best_ap,
            best_epoch=best_epoch,
            best_scores=best_scores,
            initial_fingerprint=initial_fingerprint,
            training_seconds=training_seconds,
            resume_count=resume_count,
            convergence_outcome=convergence_outcome,
        )
    finally:
        monitor.stop()


def _failed_record(
    root: Path,
    config: Mapping[str, Any],
    spec: ExperimentSpec,
    gpu_data: GpuDevelopmentData,
    policy: RuntimePolicy,
    exc: BaseException,
    attempt: int,
) -> dict[str, Any]:
    model_config = _resolved_model_config(
        load_native_config(root / str(config["base_training_config"])), spec.variant
    )
    model = build_cetra_motif_model("cetra_motif", model_config).to(gpu_data.device)
    monitor = NvidiaSmiMonitor(1.0)
    existing_artifacts: dict[str, Any] = {
        "latest_checkpoint": None,
        "learning_curve": None,
        "gpu_samples": None,
    }
    for name, filename in (
        ("latest_checkpoint", "latest_checkpoint.pt"),
        ("learning_curve", "learning_curve.json"),
        ("gpu_samples", "gpu_samples.json"),
    ):
        candidate = spec.artifact_root / filename
        if candidate.is_file():
            existing_artifacts[name] = _artifact_entry(candidate, root)
    record = _record_common(
        root,
        config,
        spec,
        gpu_data,
        model,
        model_config,
        [],
        monitor,
        policy,
        status="FAILED",
        best_ap=None,
        best_epoch=0,
        initial_fingerprint="UNAVAILABLE",
        training_seconds=0.0,
        resume_count=0,
        artifacts=existing_artifacts,
        convergence_outcome="FAILED",
        stop_reason="EXCEPTION",
    )
    record["failure"] = {
        "attempt": attempt,
        "type": type(exc).__name__,
        "message": str(exc),
        "traceback": traceback.format_exc(),
    }
    validate_record(record, "phase25_overnight_experiment")
    _write_json(spec.registry_path, record)
    return record


def _iter_protected_source_files(root: Path) -> Iterator[Path]:
    for relative in SOURCE_PROTECTED_ROOTS:
        directory = root / relative
        if directory.is_dir():
            yield from (path for path in sorted(directory.rglob("*")) if path.is_file())
    docs = root / "docs/phase25"
    if docs.is_dir():
        yield from (
            path
            for path in sorted(docs.glob("phase25*.md"))
            if path.name.startswith(("phase25a_", "phase25b_", "phase25c_"))
        )


def ensure_source_preservation_manifest(root: Path, config: Mapping[str, Any]) -> dict[str, Any]:
    """Create once, then enforce, a hash manifest for Phase 25A-C source evidence."""
    execution = cast(Mapping[str, Any], config["execution"])
    path = root / str(execution["source_preservation_manifest"])
    current = {
        file.relative_to(root).as_posix(): sha256_file(file)
        for file in _iter_protected_source_files(root)
    }
    if path.is_file():
        existing = _load_json(path)
        if existing.get("files") != current:
            raise ValueError(
                "Phase 25A-C source evidence changed after overnight manifest creation"
            )
        return existing
    manifest = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "created_at": datetime.now(tz=UTC).isoformat(),
        "file_count": len(current),
        "files": current,
    }
    _write_json(path, manifest)
    return manifest


def _queue_status(root: Path, spec: ExperimentSpec) -> str:
    if reusable_success(root, spec):
        return "COMPLETED_REUSABLE"
    if not spec.registry_path.is_file():
        return "PENDING"
    return str(_load_json(spec.registry_path).get("status", "UNKNOWN"))


def write_queue_state(
    root: Path, config: Mapping[str, Any], specs: Sequence[ExperimentSpec]
) -> None:
    """Persist the discovered priority queue and its current state."""
    execution = cast(Mapping[str, Any], config["execution"])
    path = root / str(execution["registry_root"]) / "queue_state.json"
    rows = [
        {
            "priority": spec.priority,
            "family": spec.family,
            "comparison": spec.comparison,
            "variant": spec.variant,
            "loss": spec.loss,
            "seed": spec.seed,
            "experiment_id": spec.experiment_id,
            "configuration_fingerprint": spec.configuration_fingerprint,
            "source_phase25c_experiment_id": spec.source_record["experiment_id"],
            "status": _queue_status(root, spec),
        }
        for spec in specs
    ]
    _write_json(
        path,
        {
            "schema_version": "1.0.0",
            "phase": "PHASE_25_OVERNIGHT",
            "updated_at": datetime.now(tz=UTC).isoformat(),
            "queue": rows,
        },
    )


def _paired_results(records: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    values: dict[tuple[int, str], float] = {}
    for record in records:
        if record.get("status") != "SUCCEEDED":
            continue
        identity = cast(Mapping[str, Any], record["identity"])
        if identity.get("variant") != "full":
            continue
        value = cast(Mapping[str, Any], record["selection"])["best_validation_average_precision"]
        values[(int(identity["seed"]), str(identity["loss"]))] = float(value)
    rows: list[dict[str, Any]] = []
    for seed in CANONICAL_SEEDS:
        for left, right in (
            ("cetra_rare", "inverse_frequency_bce"),
            ("cetra_rare", "bce"),
            ("inverse_frequency_bce", "bce"),
        ):
            if (seed, left) in values and (seed, right) in values:
                rows.append(
                    {
                        "seed": seed,
                        "left": left,
                        "right": right,
                        "left_ap": values[(seed, left)],
                        "right_ap": values[(seed, right)],
                        "paired_ap_difference": values[(seed, left)] - values[(seed, right)],
                    }
                )
    return rows


def write_summary(
    root: Path, config: Mapping[str, Any], specs: Sequence[ExperimentSpec]
) -> dict[str, Any]:
    """Update machine-readable and morning-readable evidence summaries."""
    records = [_load_json(spec.registry_path) for spec in specs if spec.registry_path.is_file()]
    statuses = [_queue_status(root, spec) for spec in specs]
    succeeded = [record for record in records if record.get("status") == "SUCCEEDED"]
    partial = [record for record in records if record.get("status") == "PARTIAL"]
    failed = [record for record in records if record.get("status") == "FAILED"]
    completed_count = sum(status == "COMPLETED_REUSABLE" for status in statuses)
    pending_count = len(specs) - completed_count
    gpu_samples = sum(
        int(
            cast(Mapping[str, Any], cast(Mapping[str, Any], record["gpu"])["monitor"])[
                "sample_count"
            ]
        )
        for record in succeeded
    )
    training_seconds = sum(
        float(cast(Mapping[str, Any], record["training"])["training_seconds"])
        for record in succeeded
    )
    summary = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "updated_at": datetime.now(tz=UTC).isoformat(),
        "evidence_classification": "exploratory_development_only",
        "completed_experiment_count": completed_count,
        "pending_experiment_count": pending_count,
        "partial_experiment_count": len(partial),
        "failed_experiment_count": len(failed),
        "total_training_seconds_completed": training_seconds,
        "gpu_telemetry_sample_count": gpu_samples,
        "paired_comparisons": _paired_results(records),
        "experiments": [
            {
                "experiment_id": record["experiment_id"],
                "status": record["status"],
                "identity": record["identity"],
                "best_epoch": cast(Mapping[str, Any], record["selection"])["best_epoch"],
                "final_epoch": cast(Mapping[str, Any], record["training"])["stopped_epoch"],
                "best_validation_average_precision": cast(Mapping[str, Any], record["selection"])[
                    "best_validation_average_precision"
                ],
                "validation_ap_improvement_over_source": cast(
                    Mapping[str, Any], record["selection"]
                )["validation_ap_improvement_over_source"],
                "convergence_outcome": cast(Mapping[str, Any], record["convergence"])["outcome"],
            }
            for record in records
        ],
        "limitations": [
            "All results are exploratory development evidence selected on validation AP.",
            "No locked Elliptic test partition or AMLSim test labels are accessed.",
            "Phase 25C checkpoints were not exactly continued because optimizer/RNG state was absent.",
            "Incomplete runs are reported as PARTIAL and never counted as completed evidence.",
        ],
    }
    validate_record(summary, "phase25_overnight_summary")
    execution = cast(Mapping[str, Any], config["execution"])
    machine_path = root / str(execution["registry_root"]) / "summary.json"
    _write_json(machine_path, summary)
    lines = [
        "# Phase 25 Overnight Training Summary",
        "",
        f"Updated: `{summary['updated_at']}`",
        "",
        "All results in this report are **exploratory development evidence**. Validation average "
        "precision selects checkpoints; no test metric selects or schedules an experiment.",
        "",
        "## Queue status",
        "",
        f"- Completed experiments: {completed_count}",
        f"- Pending experiments: {pending_count}",
        f"- Partial, safely resumable experiments: {len(partial)}",
        f"- Failed experiments: {len(failed)}",
        f"- Completed training time: {training_seconds / 3600.0:.3f} hours",
        f"- GPU telemetry samples: {gpu_samples}",
        "",
        "## Experiment evidence",
        "",
        "| Experiment | Status | Best/final epoch | Best validation AP | AP vs Phase 25C | Convergence |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in cast(list[dict[str, Any]], summary["experiments"]):
        improvement = row["validation_ap_improvement_over_source"]
        lines.append(
            f"| {row['experiment_id']} | {row['status']} | {row['best_epoch']}/"
            f"{row['final_epoch']} | {row['best_validation_average_precision']} | "
            f"{improvement} | {row['convergence_outcome']} |"
        )
    if not summary["experiments"]:
        lines.append("| _No overnight experiment has completed yet_ | — | — | — | — | — |")
    lines.extend(
        [
            "",
            "## Paired full-model comparisons",
            "",
            "Only same-seed, successfully completed loss arms appear below.",
            "",
            "| Seed | Left | Right | AP difference (left - right) |",
            "|---:|---|---|---:|",
        ]
    )
    for row in cast(list[dict[str, Any]], summary["paired_comparisons"]):
        lines.append(
            f"| {row['seed']} | {row['left']} | {row['right']} | "
            f"{row['paired_ap_difference']:.6f} |"
        )
    if not summary["paired_comparisons"]:
        lines.append("| — | _No complete pair yet_ | — | — |")
    lines.extend(
        [
            "",
            "## Scientific and operational limitations",
            "",
            *[f"- {item}" for item in cast(list[str], summary["limitations"])],
            "- GPU utilization is descriptive device-wide telemetry, not an optimization target.",
            "- A PARTIAL record has a valid resume checkpoint but is not completed evidence.",
            "",
        ]
    )
    summary_path = root / str(execution["summary_path"])
    atomic_write_text(summary_path, "\n".join(lines))
    return summary


def _runtime_policy(
    config: Mapping[str, Any], *, hours: float, maximum_epochs: int, stop_after_epoch: int | None
) -> RuntimePolicy:
    training = cast(Mapping[str, Any], config["training"])
    if hours <= 0.0:
        raise ValueError("runtime hours must be positive")
    configurable = int(training["configurable_maximum_epochs"])
    if not 1 <= maximum_epochs <= configurable:
        raise ValueError(f"maximum epochs must be within [1, {configurable}]")
    return RuntimePolicy(
        deadline_monotonic=time.monotonic() + hours * 3600.0,
        maximum_epochs=maximum_epochs,
        minimum_epochs=min(int(training["minimum_diagnostic_epochs"]), maximum_epochs),
        patience=int(training["early_stopping_patience"]),
        minimum_improvement=float(training["minimum_meaningful_improvement"]),
        checkpoint_interval=min(int(training["checkpoint_interval_epochs"]), maximum_epochs),
        progress_interval=max(1, int(training["progress_interval_epochs"])),
        stop_after_epoch=stop_after_epoch,
    )


def runtime_budget_expired(policy: RuntimePolicy, *, guard_seconds: float = 0.0) -> bool:
    """Return whether the wall-clock deadline has been reached, with an optional start guard."""
    return time.monotonic() >= policy.deadline_monotonic - guard_seconds


def _is_retriable(exc: BaseException) -> bool:
    message = str(exc).lower()
    return isinstance(exc, torch.cuda.OutOfMemoryError) or any(
        token in message for token in ("out of memory", "cuda error", "cublas")
    )


def _write_pid(root: Path, config: Mapping[str, Any]) -> Path:
    execution = cast(Mapping[str, Any], config["execution"])
    path = root / str(execution["pid_path"])
    atomic_write_text(
        path,
        json.dumps(
            {
                "pid": os.getpid(),
                "started_at": datetime.now(tz=UTC).isoformat(),
                "command": subprocess.list2cmdline(sys.argv),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
    )
    return path


def _process_status(pid: int) -> Literal["ALIVE", "DEAD", "UNKNOWN"]:
    """Return a conservative process-liveness classification without mutating the process."""
    if pid <= 0:
        return "DEAD"
    if os.name == "nt":
        # OpenProcess with query-only access does not signal or otherwise modify the target.
        # Access denial is deliberately UNKNOWN so a live foreign process is never treated as
        # stale merely because it cannot be inspected.
        import ctypes

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.OpenProcess(0x1000, False, pid)
        if handle:
            kernel32.CloseHandle(handle)
            return "ALIVE"
        return "DEAD" if ctypes.get_last_error() == 87 else "UNKNOWN"
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return "DEAD"
    except PermissionError:
        return "UNKNOWN"
    except OSError:
        return "UNKNOWN"
    return "ALIVE"


def _archive_stale_file(path: Path) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%dT%H%M%SZ")
    archived = path.with_name(f"{path.stem}.stale-{stamp}{path.suffix}")
    path.replace(archived)
    return archived


def _recover_stale_process_state(root: Path, config: Mapping[str, Any]) -> list[str]:
    """Archive provably stale PID/state files and remove only a provably stale GPU lock."""
    execution = cast(Mapping[str, Any], config["execution"])
    recovered: list[str] = []
    pid_path = root / str(execution["pid_path"])
    if pid_path.is_file():
        try:
            pid = int(_load_json(pid_path)["pid"])
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise RuntimeError(
                f"unreadable scheduler PID file requires manual review: {pid_path}"
            ) from exc
        status = _process_status(pid)
        if status != "DEAD":
            raise RuntimeError(f"scheduler PID file belongs to a {status.lower()} process: {pid}")
        recovered.append(_archive_stale_file(pid_path).relative_to(root).as_posix())

    state_relative = execution.get("scheduler_state_path")
    if state_relative:
        state_path = root / str(state_relative)
        if state_path.is_file():
            state = _load_json(state_path)
            if state.get("status") == "RUNNING":
                try:
                    status = _process_status(int(state["pid"]))
                except (KeyError, TypeError, ValueError) as exc:
                    raise RuntimeError(
                        f"unreadable running scheduler state requires manual review: {state_path}"
                    ) from exc
                if status != "DEAD":
                    raise RuntimeError(
                        f"scheduler state belongs to a {status.lower()} process: {state['pid']}"
                    )
                recovered.append(_archive_stale_file(state_path).relative_to(root).as_posix())

    lock_path = root / "tmp" / "phase25a_gpu.lock"
    if lock_path.is_file():
        try:
            line = lock_path.read_text(encoding="utf-8").strip()
            pid = int(line.removeprefix("pid="))
        except (OSError, ValueError) as exc:
            raise RuntimeError(f"unreadable GPU lock requires manual review: {lock_path}") from exc
        status = _process_status(pid)
        if status == "DEAD":
            lock_path.unlink()
            recovered.append(lock_path.relative_to(root).as_posix())
        else:
            raise RuntimeError(f"GPU lock belongs to a {status.lower()} process: {pid}")
    return recovered


def _write_scheduler_state(
    root: Path,
    config: Mapping[str, Any],
    *,
    status: str,
    started_at: str,
    exit_status: int | None,
    recovered_stale_files: Sequence[str],
    error: BaseException | None = None,
) -> None:
    execution = cast(Mapping[str, Any], config["execution"])
    state_relative = execution.get("scheduler_state_path")
    if not state_relative:
        return
    value: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": str(config["phase"]),
        "status": status,
        "pid": os.getpid(),
        "started_at": started_at,
        "updated_at": datetime.now(tz=UTC).isoformat(),
        "command": subprocess.list2cmdline(sys.argv),
        "exit_status": exit_status,
        "recovered_stale_files": list(recovered_stale_files),
    }
    if error is not None:
        value["error"] = {"type": type(error).__name__, "message": str(error)}
    _write_json(root / str(state_relative), value)


def run_scheduler(
    *,
    config_path: Path | None = None,
    hours: float | None = None,
    maximum_epochs: int | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Run the autonomous queue until completion, interruption, or the wall-clock budget."""
    root = project_root()
    path = _resolve_config_path(root, config_path)
    config = load_overnight_config(path)
    runtime = cast(Mapping[str, Any], config["runtime"])
    training = cast(Mapping[str, Any], config["training"])
    resolved_hours = float(hours if hours is not None else runtime["default_hours"])
    resolved_maximum = int(
        maximum_epochs if maximum_epochs is not None else training["default_maximum_epochs"]
    )
    policy = _runtime_policy(
        config, hours=resolved_hours, maximum_epochs=resolved_maximum, stop_after_epoch=None
    )
    ensure_source_preservation_manifest(root, config)
    specs = discover_experiments(root, config, resolved_maximum)
    write_queue_state(root, config, specs)
    summary = write_summary(root, config, specs)
    if dry_run:
        _log(config, f"dry run discovered {len(specs)} eligible experiments")
        return summary
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    recovered_stale_files = _recover_stale_process_state(root, config)
    pid_path = _write_pid(root, config)
    started_at = datetime.now(tz=UTC).isoformat()
    _write_scheduler_state(
        root,
        config,
        status="RUNNING",
        started_at=started_at,
        exit_status=None,
        recovered_stale_files=recovered_stale_files,
    )
    _log(
        config,
        f"overnight queue start hours={resolved_hours} maximum_epochs={resolved_maximum} "
        f"eligible={len(specs)} device={torch.cuda.get_device_name(0)}",
    )
    completed = sum(reusable_success(root, spec) for spec in specs)
    caught: BaseException | None = None
    try:
        with ShutdownController() as shutdown:
            with gpu_queue(root, True):
                base_config = load_native_config(root / str(config["base_training_config"]))
                data = prepare_development_data(base_config, root)
                gpu_data = _move_development_data(data, torch.device("cuda:0"))
                for index, spec in enumerate(specs):
                    if reusable_success(root, spec):
                        _log(config, f"skip identical completed run {spec.experiment_id}")
                        continue
                    guard = float(runtime["deadline_guard_seconds"])
                    if runtime_budget_expired(policy, guard_seconds=guard):
                        _log(config, "runtime budget exhausted before the next experiment")
                        break
                    retries = int(runtime["maximum_retries_per_experiment"])
                    for attempt in range(1, retries + 2):
                        try:
                            record = _train_one(
                                root,
                                config,
                                spec,
                                gpu_data,
                                policy,
                                shutdown,
                                completed_count=completed,
                                remaining_count=len(specs) - index,
                            )
                            if record["status"] == "SUCCEEDED":
                                completed += 1
                            write_queue_state(root, config, specs)
                            write_summary(root, config, specs)
                            if record["status"] == "PARTIAL":
                                _log(config, f"safe partial checkpoint: {spec.experiment_id}")
                                return write_summary(root, config, specs)
                            break
                        except BaseException as exc:
                            _failed_record(root, config, spec, gpu_data, policy, exc, attempt)
                            write_queue_state(root, config, specs)
                            write_summary(root, config, specs)
                            if attempt > retries or not _is_retriable(exc):
                                _log(
                                    config,
                                    f"failed {spec.experiment_id}: {type(exc).__name__}: {exc}",
                                )
                                break
                            torch.cuda.empty_cache()
                            _log(
                                config,
                                f"bounded same-contract CUDA retry {attempt}/{retries} for "
                                f"{spec.experiment_id}",
                            )
                    if shutdown.requested.is_set():
                        break
    except BaseException as exc:
        caught = exc
        raise
    finally:
        pid_path.unlink(missing_ok=True)
        write_queue_state(root, config, specs)
        summary = write_summary(root, config, specs)
        _write_scheduler_state(
            root,
            config,
            status="EXITED_CLEANLY" if caught is None else "EXITED_WITH_ERROR",
            started_at=started_at,
            exit_status=0 if caught is None else 1,
            recovered_stale_files=recovered_stale_files,
            error=caught,
        )
        _log(config, "overnight scheduler exited cleanly")
    return summary


def run_gpu_smoke(config_path: Path | None = None) -> dict[str, Any]:
    """Run two real CUDA epochs with simulated interruption and exact restoration."""
    root = project_root()
    path = _resolve_config_path(root, config_path)
    config = load_overnight_config(path)
    ensure_source_preservation_manifest(root, config)
    eligibility = cast(Mapping[str, Any], config["eligibility"])
    source_root = root / str(eligibility["source_registry"])
    source_path: Path | None = None
    source_record: dict[str, Any] | None = None
    queue = sorted(
        cast(list[dict[str, Any]], config["queue"]), key=lambda item: int(item["priority"])
    )
    entry = dict(queue[0])
    for candidate in sorted(source_root.glob("*.json")):
        if candidate.name.endswith(".failure.json"):
            continue
        record = _load_json(candidate)
        if _phase25c_identity(record) == (
            str(entry["comparison"]),
            str(entry["variant"]),
            str(entry["loss"]),
            42,
        ):
            source_path, source_record = candidate, record
            break
    if source_path is None or source_record is None:
        raise FileNotFoundError(
            "canonical Phase 25C seed-42 source evidence for the first queue arm is missing"
        )
    _validate_source_record(root, source_path, source_record)
    entry["priority"] = 0
    entry["family"] = f"gpu_smoke_{entry['family']}"
    spec = _make_spec(root, config, entry, 42, source_path, source_record, 2, smoke=True)
    if spec.artifact_root.exists() and not reusable_success(root, spec):
        # Preserve previous smoke evidence and use a source-bound new identity by recording the
        # old path.  Smoke reruns are diagnostic, not members of the scientific queue.
        archive = spec.artifact_root.with_name(
            f"{spec.artifact_root.name}-previous-{datetime.now(tz=UTC).strftime('%Y%m%dT%H%M%SZ')}"
        )
        spec.artifact_root.replace(archive)
        spec.registry_path.unlink(missing_ok=True)
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    started = datetime.now(tz=UTC)
    checks: dict[str, bool] = {}
    with ShutdownController() as shutdown:
        with gpu_queue(root, True):
            base_config = load_native_config(root / str(config["base_training_config"]))
            data = prepare_development_data(base_config, root)
            gpu_data = _move_development_data(data, torch.device("cuda:0"))
            first_policy = _runtime_policy(config, hours=0.25, maximum_epochs=2, stop_after_epoch=1)
            first = _train_one(
                root,
                config,
                spec,
                gpu_data,
                first_policy,
                shutdown,
                completed_count=0,
                remaining_count=1,
            )
            checks["simulated_interruption_recorded_partial"] = first["status"] == "PARTIAL"
            checks["checkpoint_written"] = (spec.artifact_root / "latest_checkpoint.pt").is_file()
            second_policy = _runtime_policy(
                config, hours=0.25, maximum_epochs=2, stop_after_epoch=None
            )
            second = _train_one(
                root,
                config,
                spec,
                gpu_data,
                second_policy,
                shutdown,
                completed_count=0,
                remaining_count=1,
            )
            checks["checkpoint_restored"] = (
                second["status"] == "SUCCEEDED"
                and cast(Mapping[str, Any], second["training"])["resume_count"] == 1
            )
            checks["duplicate_prevention"] = reusable_success(root, spec)
            checks["held_out_test_firewall"] = (
                second["test_partition_accessed"] is False
                and cast(Mapping[str, Any], second["split"])["test_partition_loaded"] is False
                and cast(Mapping[str, Any], second["split"])["test_labels_used"] is False
            )
            checks["finite_loss_and_gradient"] = all(
                math.isfinite(float(row["training_objective_mean"]))
                and math.isfinite(float(row["gradient_norm_maximum_before_clip"]))
                for row in json.loads(
                    (spec.artifact_root / "learning_curve.json").read_text(encoding="utf-8")
                )
            )
    checks["maximum_runtime_policy"] = (
        _runtime_policy(
            config, hours=0.001, maximum_epochs=2, stop_after_epoch=None
        ).deadline_monotonic
        > time.monotonic()
    )
    checks["source_evidence_preserved"] = bool(
        ensure_source_preservation_manifest(root, config)["file_count"]
    )
    result = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25_OVERNIGHT",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "started_at": started.isoformat(),
        "finished_at": datetime.now(tz=UTC).isoformat(),
        "experiment_id": spec.experiment_id,
        "device": torch.cuda.get_device_name(0),
        "epochs": 2,
        "checks": checks,
        "note": "This is a short genuine GPU smoke, not an overnight scientific result.",
    }
    execution = cast(Mapping[str, Any], config["execution"])
    _write_json(root / str(execution["registry_root"]) / "gpu_smoke.json", result)
    return result


def validate_repository(
    config_path: Path | None = None, *, require_cuda: bool = False, require_smoke: bool = False
) -> dict[str, Any]:
    """Validate configuration, queue records, checksums, preservation, and firewalls."""
    root = project_root()
    path = _resolve_config_path(root, config_path)
    config = load_overnight_config(path)
    manifest = ensure_source_preservation_manifest(root, config)
    training = cast(Mapping[str, Any], config["training"])
    specs = discover_experiments(root, config, int(training["default_maximum_epochs"]))
    valid_records = 0
    partial_records = 0
    failed_records = 0
    identities: set[tuple[str, str, str, int, str]] = set()
    for spec in specs:
        if not spec.registry_path.is_file():
            continue
        record = _load_json(spec.registry_path)
        validate_record(record, "phase25_overnight_experiment")
        if record["configuration_fingerprint"] != spec.configuration_fingerprint:
            raise ValueError(f"record fingerprint mismatch: {spec.registry_path}")
        if record["test_partition_accessed"] is not False:
            raise ValueError(f"test firewall violation: {spec.registry_path}")
        identity = cast(Mapping[str, Any], record["identity"])
        unique = (
            str(identity["comparison"]),
            str(identity["variant"]),
            str(identity["loss"]),
            int(identity["seed"]),
            str(record["configuration_fingerprint"]),
        )
        if unique in identities:
            raise ValueError(f"duplicate overnight identity: {unique}")
        identities.add(unique)
        for entry in cast(Mapping[str, Any], record["artifacts"]).values():
            if isinstance(entry, dict) and "path" in entry:
                _validate_artifact_entry(root, cast(Mapping[str, Any], entry))
        status = str(record["status"])
        valid_records += status == "SUCCEEDED"
        partial_records += status == "PARTIAL"
        failed_records += status == "FAILED"
    smoke_path = root / str(cast(Mapping[str, Any], config["execution"])["registry_root"])
    smoke_path /= "gpu_smoke.json"
    smoke_status = "NOT_REQUIRED"
    if smoke_path.is_file():
        smoke = _load_json(smoke_path)
        smoke_status = str(smoke.get("status"))
    if require_smoke and smoke_status != "PASS":
        raise ValueError("a passing genuine GPU smoke is required")
    if require_cuda and not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    return {
        "status": "PASS",
        "configuration": path.relative_to(root).as_posix(),
        "eligible_experiments": len(specs),
        "successful_records": valid_records,
        "partial_records": partial_records,
        "failed_records": failed_records,
        "preserved_source_files": int(manifest["file_count"]),
        "gpu_available": torch.cuda.is_available(),
        "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        "gpu_smoke": smoke_status,
        "test_partition_accessed": False,
    }
