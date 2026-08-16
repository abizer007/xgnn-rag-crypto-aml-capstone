"""Shared bounded training and artifact orchestration for Phase 5 GNN baselines."""

from __future__ import annotations

import copy
import json
import platform
import subprocess
import time
import tracemalloc
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from torch import nn

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.gnn_data import GraphPartition, Phase5GraphData, load_amlsim_graph
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.models.gnn import (
    SUPPORTED_MODELS,
    TransactionGNN,
    build_model,
    model_metadata,
)
from cetra_aml.schema_validation import validate_record


@dataclass(frozen=True, slots=True)
class GNNRunRequest:
    """One registered Phase 5 architecture/split/profile request."""

    model_name: str
    split_id: str
    profile: str = "smoke"
    seed: int = 42


@dataclass(slots=True)
class TrainingResult:
    """Best-validation model state and bounded training diagnostics."""

    model: TransactionGNN
    best_epoch: int
    stopped_epoch: int
    history: list[dict[str, float | int]]
    training_seconds: float
    device: torch.device
    checkpoint_path: Path


def _task_id(model_name: str) -> str:
    return {"gcn": "P022", "graphsage": "P023", "gat": "P024"}.get(model_name, "P025")


def load_phase5_config(
    model_name: str, profile: str, root: Path | None = None
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Merge transparent common/model settings with a bounded resource profile."""
    if model_name not in SUPPORTED_MODELS:
        raise ValueError(f"unsupported model: {model_name}")
    base = root or project_root()
    directory = base / "configs" / "models" / "phase5"
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    profile_data = yaml.safe_load((directory / f"{profile}.yaml").read_text(encoding="utf-8"))
    if not isinstance(models, dict) or not isinstance(profile_data, dict):
        raise ValueError("Phase 5 configuration documents must be mappings")
    if profile_data.get("profile") != profile:
        raise ValueError(f"invalid Phase 5 profile: {profile}")
    common = cast(dict[str, Any], models.get("common"))
    specific = cast(dict[str, Any], cast(dict[str, Any], models.get("models"))[model_name])
    training = cast(dict[str, Any], profile_data.get("training"))
    return {**common, **specific, **training}, cast(dict[str, Any], profile_data)


def _device(requested: str) -> torch.device:
    if requested == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if requested == "cuda" and not torch.cuda.is_available():
        raise ValueError("CUDA requested but unavailable")
    if requested not in {"cpu", "cuda"}:
        raise ValueError(f"unsupported device: {requested}")
    return torch.device(requested)


def _optimizer(model: nn.Module, config: dict[str, Any]) -> torch.optim.Optimizer:
    name = str(config.get("optimizer", "adamw"))
    learning_rate = float(config.get("learning_rate", 1e-3))
    weight_decay = float(config.get("weight_decay", 1e-4))
    if name == "adam":
        return torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    if name == "adamw":
        return torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    raise ValueError(f"unsupported optimizer: {name}")


def _loss(config: dict[str, Any], labels: torch.Tensor, device: torch.device) -> nn.Module:
    weighted = bool(config.get("weighted_loss", False))
    if not weighted:
        return nn.BCEWithLogitsLoss()
    positive = int(labels.sum())
    if positive == 0:
        raise ValueError("cannot calculate class weight without positive training examples")
    negative = len(labels) - positive
    return nn.BCEWithLogitsLoss(
        pos_weight=torch.tensor([negative / positive], dtype=torch.float32, device=device)
    )


def _partition_scores(
    model: TransactionGNN,
    embeddings: torch.Tensor,
    partition: GraphPartition,
    *,
    device: torch.device,
    batch_size: int,
    loss_function: nn.Module,
) -> tuple[np.ndarray[Any, np.dtype[np.float64]], float]:
    scores: list[np.ndarray[Any, np.dtype[np.float64]]] = []
    total_loss = 0.0
    total = len(partition.labels)
    for start in range(0, total, batch_size):
        stop = min(start + batch_size, total)
        logits = model.head(
            embeddings,
            partition.edge_index[:, start:stop].to(device),
            partition.edge_features[start:stop].to(device),
        )
        labels = partition.labels[start:stop].to(device)
        total_loss += float(loss_function(logits, labels).cpu()) * (stop - start)
        scores.append(torch.sigmoid(logits).cpu().numpy().astype(np.float64))
    return np.concatenate(scores), total_loss / total


def train_gnn(
    data: Phase5GraphData,
    model_name: str,
    config: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
) -> TrainingResult:
    """Train any registered architecture with the same full-graph encoder contract."""
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)
    device = _device(str(config.get("device", "cpu")))
    model = build_model(
        model_name,
        config,
        node_feature_dim=data.node_features.shape[1],
        edge_feature_dim=data.train.edge_features.shape[1],
    ).to(device)
    optimizer = _optimizer(model, config)
    loss_function = _loss(config, data.train.labels, device)
    node_features = data.node_features.to(device)
    message_edges = data.message_edge_index.to(device)
    batch_size = int(config.get("edge_batch_size", 65536))
    maximum_epochs = int(config.get("maximum_epochs", 3))
    patience = int(config.get("early_stopping_patience", 2))
    gradient_clip = float(config.get("gradient_clip", 1.0))
    if batch_size < 1 or maximum_epochs < 1 or patience < 1:
        raise ValueError("batch size, epochs and patience must be positive")
    best_loss = float("inf")
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    stale = 0
    stopped_epoch = maximum_epochs
    history: list[dict[str, float | int]] = []
    started = time.perf_counter()
    for epoch in range(1, maximum_epochs + 1):
        model.train()
        optimizer.zero_grad(set_to_none=True)
        embeddings = model.encode(node_features, message_edges)
        total = len(data.train.labels)
        total_loss = 0.0
        starts = list(range(0, total, batch_size))
        for batch_index, start in enumerate(starts):
            stop = min(start + batch_size, total)
            logits = model.head(
                embeddings,
                data.train.edge_index[:, start:stop].to(device),
                data.train.edge_features[start:stop].to(device),
            )
            labels = data.train.labels[start:stop].to(device)
            batch_loss = loss_function(logits, labels)
            weighted_loss = batch_loss * ((stop - start) / total)
            weighted_loss.backward(retain_graph=batch_index < len(starts) - 1)
            total_loss += float(batch_loss.detach().cpu()) * (stop - start)
        nn.utils.clip_grad_norm_(model.parameters(), gradient_clip)
        optimizer.step()
        model.eval()
        with torch.no_grad():
            validation_embeddings = model.encode(node_features, message_edges)
            _, validation_loss = _partition_scores(
                model,
                validation_embeddings,
                data.validation,
                device=device,
                batch_size=batch_size,
                loss_function=loss_function,
            )
        history.append(
            {
                "epoch": epoch,
                "training_loss": total_loss / total,
                "validation_loss": validation_loss,
            }
        )
        if validation_loss < best_loss - 1e-10:
            best_loss = validation_loss
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())
            stale = 0
        else:
            stale += 1
            if stale >= patience:
                stopped_epoch = epoch
                break
    if best_state is None:
        raise RuntimeError("GNN training produced no validation checkpoint")
    model.load_state_dict(best_state)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = checkpoint_path.with_suffix(".tmp")
    torch.save(
        {
            "state_dict": best_state,
            "model_name": model_name,
            "model_config": config,
            "node_feature_dim": data.node_features.shape[1],
            "edge_feature_dim": data.train.edge_features.shape[1],
            "best_epoch": best_epoch,
            "stopped_epoch": stopped_epoch,
            "seed": seed,
            "split_fingerprint": data.split_fingerprint,
            "feature_fingerprint": data.feature_fingerprint,
        },
        temporary,
    )
    temporary.replace(checkpoint_path)
    return TrainingResult(
        model=model,
        best_epoch=best_epoch,
        stopped_epoch=stopped_epoch,
        history=history,
        training_seconds=time.perf_counter() - started,
        device=device,
        checkpoint_path=checkpoint_path,
    )


def load_checkpoint(
    path: Path, *, map_location: str = "cpu"
) -> tuple[TransactionGNN, dict[str, Any]]:
    """Restore a Phase 5 model checkpoint and verify its architecture metadata."""
    payload = torch.load(path, map_location=map_location, weights_only=True)
    if not isinstance(payload, dict):
        raise ValueError("invalid Phase 5 checkpoint payload")
    config = cast(dict[str, Any], payload["model_config"])
    model = build_model(
        str(payload["model_name"]),
        config,
        node_feature_dim=int(payload["node_feature_dim"]),
        edge_feature_dim=int(payload["edge_feature_dim"]),
    )
    model.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]))
    return model, cast(dict[str, Any], payload)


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
            ["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True
        ).stdout
        return f"{revision}-dirty" if dirty else revision
    except (OSError, subprocess.CalledProcessError):
        return "UNKNOWN"


def _atomic_npz(path: Path, **arrays: np.ndarray[Any, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp.npz")
    np.savez(temporary, **arrays)
    temporary.replace(path)


def run_phase5_experiment(request: GNNRunRequest, root: Path | None = None) -> dict[str, Any]:
    """Execute and persist one schema-valid leakage-safe Phase 5 experiment."""
    base = root or project_root()
    if request.profile not in {"smoke", "full"}:
        raise ValueError("Phase 5 profile must be smoke or full")
    config, profile = load_phase5_config(request.model_name, request.profile, base)
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    data = load_amlsim_graph(
        split_id=request.split_id, row_limits=limits, seed=request.seed, root=base
    )
    request_payload = asdict(request)
    experiment_id = (
        f"phase5-{request.profile}-{request.model_name}-{data.split_id}-s{request.seed}-"
        f"{stable_sha256(request_payload)[:10]}"
    )
    artifact_root = base / "artifacts" / "phase5" / experiment_id
    checkpoint_path = artifact_root / "best.pt"
    started_at = datetime.now(tz=UTC)
    started = time.perf_counter()
    tracemalloc.start()
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    trained = train_gnn(
        data,
        request.model_name,
        config,
        seed=request.seed,
        checkpoint_path=checkpoint_path,
    )
    trained.model.eval()
    batch_size = int(config.get("edge_batch_size", 65536))
    loss_function = _loss(config, data.train.labels, trained.device)
    with torch.no_grad():
        embeddings = trained.model.encode(
            data.node_features.to(trained.device), data.message_edge_index.to(trained.device)
        )
        validation_started = time.perf_counter()
        validation_scores, validation_loss = _partition_scores(
            trained.model,
            embeddings,
            data.validation,
            device=trained.device,
            batch_size=batch_size,
            loss_function=loss_function,
        )
        validation_inference_seconds = time.perf_counter() - validation_started
        test_started = time.perf_counter()
        test_scores, test_loss = _partition_scores(
            trained.model,
            embeddings,
            data.test,
            device=trained.device,
            batch_size=batch_size,
            loss_function=loss_function,
        )
        test_inference_seconds = time.perf_counter() - test_started
    validation_labels = data.validation.labels.numpy().astype(np.int64)
    test_labels = data.test.labels.numpy().astype(np.int64)
    validation_metrics = evaluate_binary(
        validation_labels,
        validation_scores,
        threshold=0.5,
        score_kind="probability_uncalibrated",
        inference_seconds=validation_inference_seconds,
    )
    test_metrics = evaluate_binary(
        test_labels,
        test_scores,
        threshold=0.5,
        score_kind="probability_uncalibrated",
        inference_seconds=test_inference_seconds,
    )
    validation_metrics["loss"] = validation_loss
    test_metrics["loss"] = test_loss
    for metrics in (validation_metrics, test_metrics):
        metrics["f1"] = metrics["illicit_f1"]
        metrics["minority_precision"] = metrics["precision"]
        metrics["minority_recall"] = metrics["recall"]
        metrics["minority_f1"] = metrics["illicit_f1"]
        metrics["predicted_positive_count"] = metrics["positive_prediction_count"]
        metrics["actual_positive_count"] = metrics["support_by_class"]["positive"]
    predictions_path = artifact_root / "predictions.npz"
    _atomic_npz(
        predictions_path,
        validation_id=data.validation.identifiers.numpy(),
        validation_score=validation_scores,
        validation_label=validation_labels,
        test_id=data.test.identifiers.numpy(),
        test_score=test_scores,
        test_label=test_labels,
    )
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    end_time = datetime.now(tz=UTC)
    metadata = model_metadata(trained.model, config)
    full_data = not any((data.train.sampled, data.validation.sampled, data.test.sampled))
    peak_vram = (
        torch.cuda.max_memory_allocated(trained.device) / (1024 * 1024)
        if trained.device.type == "cuda"
        else 0.0
    )
    result: dict[str, Any] = {
        "schema_version": "1.0.0",
        "experiment_id": experiment_id,
        "task_id": _task_id(request.model_name),
        "dataset_id": "amlsim",
        "dataset_checksum": data.dataset_checksum,
        "prepared_artifact_checksum": data.prepared_checksum,
        "graph_manifest_fingerprint": data.graph_checksum,
        "feature_fingerprint": data.feature_fingerprint,
        "split_id": data.split_id,
        "split_fingerprint": data.split_fingerprint,
        "split_artifact_checksum": data.split_artifact_checksum,
        "model_name": request.model_name,
        "model_configuration": config,
        "model_configuration_checksum": stable_sha256(config),
        "model_metadata": asdict(metadata),
        "seed": request.seed,
        "loss": "weighted_BCEWithLogitsLoss"
        if config.get("weighted_loss")
        else "BCEWithLogitsLoss",
        "optimizer": str(config.get("optimizer", "adamw")),
        "device": {
            "type": trained.device.type,
            "name": torch.cuda.get_device_name(trained.device)
            if trained.device.type == "cuda"
            else platform.processor() or "CPU_UNKNOWN",
            "cuda_version": torch.version.cuda,
        },
        "software_environment": {
            "python": platform.python_version(),
            "torch": torch.__version__,
            "git_revision": _git_revision(base),
        },
        "start_time": started_at.isoformat(),
        "end_time": end_time.isoformat(),
        "elapsed_time_seconds": time.perf_counter() - started,
        "training_runtime_seconds": trained.training_seconds,
        "peak_ram_megabytes": peak / (1024 * 1024),
        "peak_vram_megabytes": peak_vram,
        "best_epoch": trained.best_epoch,
        "stopped_epoch": trained.stopped_epoch,
        "checkpoint": {
            "path": checkpoint_path.relative_to(base).as_posix(),
            "sha256": sha256_file(checkpoint_path),
        },
        "predictions": {
            "path": predictions_path.relative_to(base).as_posix(),
            "sha256": sha256_file(predictions_path),
        },
        "metrics": {"validation": validation_metrics, "test": test_metrics},
        "training_history": trained.history,
        "partition_metadata": {
            name: {
                "used_rows": len(partition.labels),
                "original_rows": partition.original_count,
                "sampled": partition.sampled,
                "actual_positive_count": int(partition.labels.sum()),
            }
            for name, partition in (
                ("train", data.train),
                ("validation", data.validation),
                ("test", data.test),
            )
        },
        "feature_policy": {
            "node_features": list(data.node_feature_names),
            "edge_features": list(data.edge_feature_names),
            "structural_features": "recomputed from permitted training topology only",
            "temporal_features": "source-native timestamp standardized on training rows only",
            "split_safety": "STRICT_TRAIN_ONLY",
        },
        "graph_policy": {
            "representation": "directed account transaction multigraph",
            "message_passing": "training transactions only",
            "supervision": "transaction edges",
            "head": "h_source+h_destination+absolute_difference+product+direct_edge_features",
        },
        "leakage_audit": data.leakage_audit,
        "status": "SUCCEEDED",
        "blocker": None,
        "full_data_result": full_data,
        "phase_boundary": "STATIC_GNN_ONLY_NO_TEMPORAL_MESSAGE_PASSING_NO_IMBALANCE_STUDY_NO_EXPLANATION",
    }
    validate_record(result, "phase5_experiment")
    registry_path = base / "experiments" / "registry" / f"{experiment_id}.json"
    atomic_write_text(registry_path, json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result


def phase5_requests(profile: str) -> list[GNNRunRequest]:
    """Return the fixed single-seed architecture by random/temporal matrix."""
    return [
        GNNRunRequest(model, split, profile, 42)
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
        for model in SUPPORTED_MODELS
    ]
