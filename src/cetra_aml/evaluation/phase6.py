"""Training, pretraining, and artifact orchestration for Phase 6."""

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
from cetra_aml.evaluation.metrics import evaluate_binary
from cetra_aml.evaluation.temporal_data import (
    Phase6TemporalData,
    TemporalPartition,
    load_amlsim_temporal,
)
from cetra_aml.models.temporal import (
    TEMPORAL_MODELS,
    ContrastiveTemporalLearner,
    TemporalTransactionModel,
    build_temporal_model,
    metadata_dict,
    nt_xent_loss,
)
from cetra_aml.schema_validation import validate_record


@dataclass(frozen=True, slots=True)
class Phase6RunRequest:
    """One registered Phase 6 model/split/profile request."""

    model_name: str
    split_id: str
    profile: str = "smoke"
    seed: int = 42


@dataclass(slots=True)
class Phase6TrainingResult:
    """Best-validation temporal model and bounded diagnostics."""

    model: TemporalTransactionModel
    best_epoch: int
    stopped_epoch: int
    history: list[dict[str, float | int]]
    training_seconds: float
    checkpoint_path: Path
    device: torch.device


def _task_id(model_name: str) -> str:
    return {"temporal_gnn": "P026", "temporal_transformer": "P026", "wavelet_temporal": "P027"}.get(
        model_name, "P028"
    )


def load_phase6_config(
    model_name: str, profile: str, root: Path | None = None
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Merge common, model-specific, and bounded Phase 6 profile settings."""
    if model_name not in TEMPORAL_MODELS:
        raise ValueError(f"unsupported Phase 6 model: {model_name}")
    if profile not in {"smoke", "full"}:
        raise ValueError("Phase 6 profile must be smoke or full")
    directory = (root or project_root()) / "configs" / "models" / "phase6"
    models = yaml.safe_load((directory / "models.yaml").read_text(encoding="utf-8"))
    profile_data = yaml.safe_load((directory / f"{profile}.yaml").read_text(encoding="utf-8"))
    if not isinstance(models, dict) or not isinstance(profile_data, dict):
        raise ValueError("Phase 6 configurations must be mappings")
    common = cast(dict[str, Any], models["common"])
    specific = cast(dict[str, Any], cast(dict[str, Any], models["models"])[model_name])
    training = cast(dict[str, Any], profile_data["training"])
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
    if name == "adamw":
        return torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    if name == "adam":
        return torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    raise ValueError(f"unsupported optimizer: {name}")


def _seed(seed: int) -> None:
    torch.manual_seed(seed)
    np.random.seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def _batch_logits(
    model: TemporalTransactionModel,
    node_features: torch.Tensor,
    partition: TemporalPartition,
    start: int,
    stop: int,
    device: torch.device,
) -> torch.Tensor:
    return cast(
        torch.Tensor,
        model(
            node_features,
            partition.endpoints[:, start:stop].to(device),
            partition.edge_features[start:stop].to(device),
            partition.source_history[start:stop].to(device),
            partition.destination_history[start:stop].to(device),
            partition.source_mask[start:stop].to(device),
            partition.destination_mask[start:stop].to(device),
        ),
    )


def _partition_scores(
    model: TemporalTransactionModel,
    node_features: torch.Tensor,
    partition: TemporalPartition,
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
        logits = _batch_logits(model, node_features, partition, start, stop, device)
        labels = partition.labels[start:stop].to(device)
        total_loss += float(loss_function(logits, labels).cpu()) * (stop - start)
        scores.append(torch.sigmoid(logits).cpu().numpy().astype(np.float64))
    return np.concatenate(scores), total_loss / total


def train_temporal(
    data: Phase6TemporalData,
    model_name: str,
    config: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
    pretrained_checkpoint: Path | None = None,
) -> Phase6TrainingResult:
    """Fine-tune a registered temporal model using chronological event batches."""
    _seed(seed)
    device = _device(str(config.get("device", "cpu")))
    model = build_temporal_model(
        model_name,
        config,
        node_feature_dim=data.node_features.shape[1],
        history_feature_dim=data.train.source_history.shape[2],
        edge_feature_dim=data.train.edge_features.shape[1],
    )
    if pretrained_checkpoint is not None:
        payload = torch.load(pretrained_checkpoint, map_location="cpu", weights_only=True)
        if not isinstance(payload, dict) or "encoder_state_dict" not in payload:
            raise ValueError("invalid Phase 6 pretraining checkpoint")
        model.load_state_dict(
            cast(dict[str, torch.Tensor], payload["encoder_state_dict"]), strict=False
        )
    if bool(config.get("frozen_encoder", False)):
        for name, parameter in model.named_parameters():
            if not name.startswith("head."):
                parameter.requires_grad_(False)
    model = model.to(device)
    optimizer = _optimizer(model, config)
    loss_function = nn.BCEWithLogitsLoss()
    node_features = data.node_features.to(device)
    batch_size = int(config.get("event_batch_size", 16384))
    maximum_epochs = int(config.get("maximum_epochs", 2))
    patience = int(config.get("early_stopping_patience", 1))
    if batch_size < 1 or maximum_epochs < 1 or patience < 1:
        raise ValueError("batch size, epochs, and patience must be positive")
    best_loss = float("inf")
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    stale = 0
    history: list[dict[str, float | int]] = []
    stopped_epoch = maximum_epochs
    started = time.perf_counter()
    for epoch in range(1, maximum_epochs + 1):
        model.train()
        training_loss = 0.0
        total = len(data.train.labels)
        for start in range(0, total, batch_size):
            stop = min(start + batch_size, total)
            optimizer.zero_grad(set_to_none=True)
            logits = _batch_logits(model, node_features, data.train, start, stop, device)
            labels = data.train.labels[start:stop].to(device)
            loss = loss_function(logits, labels)
            torch.autograd.backward(loss)
            nn.utils.clip_grad_norm_(model.parameters(), float(config.get("gradient_clip", 1.0)))
            optimizer.step()
            training_loss += float(loss.detach().cpu()) * (stop - start)
        model.eval()
        with torch.no_grad():
            _, validation_loss = _partition_scores(
                model,
                node_features,
                data.validation,
                device=device,
                batch_size=batch_size,
                loss_function=loss_function,
            )
        history.append(
            {
                "epoch": epoch,
                "training_loss": training_loss / total,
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
        raise RuntimeError("temporal training produced no validation checkpoint")
    model.load_state_dict(best_state)
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = checkpoint_path.with_suffix(".tmp")
    torch.save(
        {
            "state_dict": best_state,
            "model_name": model_name,
            "model_config": config,
            "node_feature_dim": data.node_features.shape[1],
            "history_feature_dim": data.train.source_history.shape[2],
            "edge_feature_dim": data.train.edge_features.shape[1],
            "best_epoch": best_epoch,
            "stopped_epoch": stopped_epoch,
            "seed": seed,
            "split_fingerprint": data.split_fingerprint,
            "feature_fingerprint": data.feature_fingerprint,
            "pretrained_checkpoint_sha256": (
                sha256_file(pretrained_checkpoint) if pretrained_checkpoint is not None else None
            ),
        },
        temporary,
    )
    temporary.replace(checkpoint_path)
    return Phase6TrainingResult(
        model=model,
        best_epoch=best_epoch,
        stopped_epoch=stopped_epoch,
        history=history,
        training_seconds=time.perf_counter() - started,
        checkpoint_path=checkpoint_path,
        device=device,
    )


def load_temporal_checkpoint(
    path: Path, *, map_location: str = "cpu"
) -> tuple[TemporalTransactionModel, dict[str, Any]]:
    """Restore a schema-compatible Phase 6 downstream checkpoint."""
    payload = torch.load(path, map_location=map_location, weights_only=True)
    if not isinstance(payload, dict):
        raise ValueError("invalid Phase 6 checkpoint payload")
    config = cast(dict[str, Any], payload["model_config"])
    model = build_temporal_model(
        str(payload["model_name"]),
        config,
        node_feature_dim=int(payload["node_feature_dim"]),
        history_feature_dim=int(payload["history_feature_dim"]),
        edge_feature_dim=int(payload["edge_feature_dim"]),
    )
    model.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]))
    return model, cast(dict[str, Any], payload)


def augment_histories(
    history: torch.Tensor,
    mask: torch.Tensor,
    *,
    generator: torch.Generator,
    feature_mask_probability: float,
    event_dropout_probability: float,
    history_truncation_probability: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Create one deterministic label-independent causal history view."""
    if any(
        value < 0 or value >= 1
        for value in (
            feature_mask_probability,
            event_dropout_probability,
            history_truncation_probability,
        )
    ):
        raise ValueError("augmentation probabilities must be in [0, 1)")
    result = history.clone()
    result_mask = mask.clone()
    feature_draw = torch.rand(result[..., :-1].shape, generator=generator)
    result[..., :-1] = result[..., :-1].masked_fill(feature_draw < feature_mask_probability, 0.0)
    event_draw = torch.rand(result_mask.shape, generator=generator)
    result_mask &= event_draw >= event_dropout_probability
    truncation_draw = torch.rand((len(result),), generator=generator)
    result_mask[truncation_draw < history_truncation_probability, 0] = False
    result = result.masked_fill(~result_mask.unsqueeze(-1), 0.0)
    return result, result_mask


def pretrain_temporal(
    data: Phase6TemporalData,
    config: dict[str, Any],
    *,
    seed: int,
    checkpoint_path: Path,
) -> dict[str, Any]:
    """Pretrain a temporal encoder on training events without reading fraud labels."""
    if data.split_id == "amlsim_temporal_v1" and int(data.train.timestamps.max()) > 139:
        raise ValueError("pretraining event exceeds temporal training cutoff 139")
    _seed(seed)
    device = _device(str(config.get("device", "cpu")))
    encoder = build_temporal_model(
        "contrastive_temporal",
        config,
        node_feature_dim=data.node_features.shape[1],
        history_feature_dim=data.train.source_history.shape[2],
        edge_feature_dim=data.train.edge_features.shape[1],
    )
    learner = ContrastiveTemporalLearner(
        encoder, int(config["hidden_dim"]), int(config["projection_dim"])
    ).to(device)
    optimizer = _optimizer(learner, config)
    generator = torch.Generator(device="cpu").manual_seed(seed)
    batch_size = int(config["pretraining_batch_size"])
    epochs = int(config["pretraining_epochs"])
    limit_value = config.get("pretraining_event_limit")
    limit = (
        len(data.train.labels)
        if limit_value is None
        else min(int(limit_value), len(data.train.labels))
    )
    if limit < 2 or batch_size < 2 or epochs < 1:
        raise ValueError("pretraining requires at least two events and one epoch")
    node_features = data.node_features.to(device)
    history: list[dict[str, float | int]] = []
    started = time.perf_counter()
    for epoch in range(1, epochs + 1):
        learner.train()
        total_loss = 0.0
        observed = 0
        for start in range(0, limit, batch_size):
            stop = min(start + batch_size, limit)
            if stop - start < 2:
                continue
            source = data.train.source_history[start:stop]
            destination = data.train.destination_history[start:stop]
            source_mask = data.train.source_mask[start:stop]
            destination_mask = data.train.destination_mask[start:stop]
            view_arguments = {
                "feature_mask_probability": float(config["feature_mask_probability"]),
                "event_dropout_probability": float(config["event_dropout_probability"]),
                "history_truncation_probability": float(config["history_truncation_probability"]),
            }
            source_a, source_mask_a = augment_histories(
                source, source_mask, generator=generator, **view_arguments
            )
            destination_a, destination_mask_a = augment_histories(
                destination, destination_mask, generator=generator, **view_arguments
            )
            source_b, source_mask_b = augment_histories(
                source, source_mask, generator=generator, **view_arguments
            )
            destination_b, destination_mask_b = augment_histories(
                destination, destination_mask, generator=generator, **view_arguments
            )
            endpoints = data.train.endpoints[:, start:stop].to(device)
            first = learner.encoder.encode_events(
                node_features,
                endpoints,
                source_a.to(device),
                destination_a.to(device),
                source_mask_a.to(device),
                destination_mask_a.to(device),
            )
            second = learner.encoder.encode_events(
                node_features,
                endpoints,
                source_b.to(device),
                destination_b.to(device),
                source_mask_b.to(device),
                destination_mask_b.to(device),
            )
            loss: torch.Tensor = nt_xent_loss(
                learner.project(first), learner.project(second), float(config["temperature"])
            )
            optimizer.zero_grad(set_to_none=True)
            torch.autograd.backward(loss)
            nn.utils.clip_grad_norm_(learner.parameters(), float(config.get("gradient_clip", 1.0)))
            optimizer.step()
            total_loss += float(loss.detach().cpu()) * (stop - start)
            observed += stop - start
        history.append({"epoch": epoch, "pretraining_loss": total_loss / observed})
    runtime = time.perf_counter() - started
    encoder_state = {
        name: value.detach().cpu()
        for name, value in learner.encoder.state_dict().items()
        if not name.startswith("head.")
    }
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = checkpoint_path.with_suffix(".tmp")
    torch.save(
        {
            "encoder_state_dict": encoder_state,
            "projection_state_dict": learner.projection_head.state_dict(),
            "model_config": config,
            "seed": seed,
            "split_id": data.split_id,
            "split_fingerprint": data.split_fingerprint,
            "feature_fingerprint": data.feature_fingerprint,
            "pretraining_event_count": limit,
            "maximum_pretraining_timestamp": int(data.train.timestamps[:limit].max()),
            "labels_consumed": False,
            "history": history,
        },
        temporary,
    )
    temporary.replace(checkpoint_path)
    return {
        "checkpoint_path": checkpoint_path,
        "checkpoint_sha256": sha256_file(checkpoint_path),
        "runtime_seconds": runtime,
        "history": history,
        "event_count": limit,
        "maximum_timestamp": int(data.train.timestamps[:limit].max()),
        "labels_consumed": False,
        "objective": "symmetric_nt_xent",
        "positive_pair": "two_augmented_views_of_same_causal_event_context",
        "negative_pair": "other_event_contexts_in_same_batch",
        "false_negative_risk": "different_events_may_share_latent_behavior",
    }


def _git_revision(root: Path) -> str:
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True
        ).stdout
        return f"{revision}-dirty" if dirty else revision
    except (OSError, subprocess.CalledProcessError):
        return "UNKNOWN"


def run_phase6_experiment(request: Phase6RunRequest, root: Path | None = None) -> dict[str, Any]:
    """Execute one fail-closed Phase 6 experiment and atomically register success."""
    base = root or project_root()
    config, profile = load_phase6_config(request.model_name, request.profile, base)
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    data = load_amlsim_temporal(
        split_id=request.split_id,
        row_limits=limits,
        history_size=int(config["history_size"]),
        seed=request.seed,
        root=base,
    )
    experiment_id = (
        f"phase6-{request.profile}-{request.model_name}-{data.split_id}-s{request.seed}-"
        f"{stable_sha256(asdict(request))[:10]}"
    )
    artifact_root = base / "artifacts" / "phase6" / experiment_id
    started_at = datetime.now(tz=UTC)
    started = time.perf_counter()
    tracemalloc.start()
    if torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    pretraining: dict[str, Any] | None = None
    pretrained_checkpoint: Path | None = None
    if request.model_name == "contrastive_temporal":
        pretrained_checkpoint = artifact_root / "pretrained_encoder.pt"
        pretraining = pretrain_temporal(
            data, config, seed=request.seed, checkpoint_path=pretrained_checkpoint
        )
    trained = train_temporal(
        data,
        request.model_name,
        config,
        seed=request.seed,
        checkpoint_path=artifact_root / "best.pt",
        pretrained_checkpoint=pretrained_checkpoint,
    )
    trained.model.eval()
    batch_size = int(config["event_batch_size"])
    loss_function = nn.BCEWithLogitsLoss()
    node_features = data.node_features.to(trained.device)
    with torch.no_grad():
        validation_started = time.perf_counter()
        validation_scores, validation_loss = _partition_scores(
            trained.model,
            node_features,
            data.validation,
            device=trained.device,
            batch_size=batch_size,
            loss_function=loss_function,
        )
        validation_seconds = time.perf_counter() - validation_started
        test_started = time.perf_counter()
        test_scores, test_loss = _partition_scores(
            trained.model,
            node_features,
            data.test,
            device=trained.device,
            batch_size=batch_size,
            loss_function=loss_function,
        )
        test_seconds = time.perf_counter() - test_started
    validation_labels = data.validation.labels.numpy().astype(np.int64)
    test_labels = data.test.labels.numpy().astype(np.int64)
    threshold = float(config.get("threshold", 0.5))
    validation_metrics = evaluate_binary(
        validation_labels,
        validation_scores,
        threshold=threshold,
        score_kind="uncalibrated_probability",
        inference_seconds=validation_seconds,
    )
    test_metrics = evaluate_binary(
        test_labels,
        test_scores,
        threshold=threshold,
        score_kind="uncalibrated_probability",
        inference_seconds=test_seconds,
    )
    validation_metrics["loss"] = validation_loss
    test_metrics["loss"] = test_loss
    prediction_path = artifact_root / "predictions.npz"
    prediction_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_predictions = prediction_path.with_suffix(".tmp.npz")
    np.savez(
        temporary_predictions,
        validation_tx_id=data.validation.identifiers.numpy(),
        validation_score=validation_scores,
        test_tx_id=data.test.identifiers.numpy(),
        test_score=test_scores,
    )
    temporary_predictions.replace(prediction_path)
    current_memory, peak_memory = tracemalloc.get_traced_memory()
    del current_memory
    tracemalloc.stop()
    elapsed = time.perf_counter() - started
    ended_at = datetime.now(tz=UTC)
    model_metadata = metadata_dict(trained.model, config)
    processed_events = len(data.train.labels) * len(trained.history)
    record: dict[str, Any] = {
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
        "model_metadata": model_metadata,
        "seed": request.seed,
        "loss": "BCEWithLogitsLoss_unweighted",
        "optimizer": str(config["optimizer"]),
        "device": {
            "requested": str(config["device"]),
            "resolved": str(trained.device),
            "cuda_available": torch.cuda.is_available(),
            "cpu": platform.processor() or platform.machine(),
        },
        "software_environment": {
            "python": platform.python_version(),
            "pytorch": torch.__version__,
            "numpy": np.__version__,
            "git_revision": _git_revision(base),
        },
        "start_time": started_at.isoformat(),
        "end_time": ended_at.isoformat(),
        "elapsed_time_seconds": elapsed,
        "history_build_seconds": data.history_build_seconds,
        "training_runtime_seconds": trained.training_seconds,
        "pretraining_runtime_seconds": pretraining["runtime_seconds"] if pretraining else 0.0,
        "peak_ram_megabytes": peak_memory / (1024 * 1024),
        "peak_vram_megabytes": (
            torch.cuda.max_memory_allocated() / (1024 * 1024) if torch.cuda.is_available() else 0.0
        ),
        "best_epoch": trained.best_epoch,
        "stopped_epoch": trained.stopped_epoch,
        "checkpoint": {
            "path": str(trained.checkpoint_path.relative_to(base)),
            "sha256": sha256_file(trained.checkpoint_path),
            "bytes": trained.checkpoint_path.stat().st_size,
        },
        "predictions": {
            "path": str(prediction_path.relative_to(base)),
            "sha256": sha256_file(prediction_path),
            "bytes": prediction_path.stat().st_size,
        },
        "metrics": {"validation": validation_metrics, "test": test_metrics},
        "training_history": trained.history,
        "partition_metadata": {
            name: {
                "selected_count": len(partition.labels),
                "original_count": partition.original_count,
                "sampled": partition.sampled,
                "positive_count": int(partition.labels.sum()),
            }
            for name, partition in (
                ("train", data.train),
                ("validation", data.validation),
                ("test", data.test),
            )
        },
        "temporal_policy": data.temporal_policy,
        "wavelet_policy": (
            {
                "causal_window": True,
                "history_length": int(config["history_size"]),
                "level": int(config["wavelet_level"]),
                "padding_rule": str(config["wavelet_padding_rule"]),
                "selected_bands": config["wavelet_bands"],
                "normalization": str(config["wavelet_normalization"]),
                "representation_dimension": model_metadata["wavelet_representation_dimension"],
            }
            if request.model_name == "wavelet_temporal"
            else None
        ),
        "contrastive_pretraining": (
            {
                **pretraining,
                "checkpoint_path": str(
                    cast(Path, pretraining["checkpoint_path"]).relative_to(base)
                ),
                "temperature": float(config["temperature"]),
                "projection_dimension": int(config["projection_dim"]),
                "augmentations": {
                    "feature_mask_probability": float(config["feature_mask_probability"]),
                    "event_dropout_probability": float(config["event_dropout_probability"]),
                    "history_truncation_probability": float(
                        config["history_truncation_probability"]
                    ),
                },
            }
            if pretraining is not None
            else None
        ),
        "performance": {
            "training_events_per_second": processed_events / trained.training_seconds,
            "validation_inference_events_per_second": len(data.validation.labels)
            / validation_seconds,
            "test_inference_events_per_second": len(data.test.labels) / test_seconds,
            "history_events_per_second": (
                sum(len(partition.labels) for partition in (data.train, data.validation, data.test))
                / data.history_build_seconds
            ),
            "logical_temporal_state_bytes": len(data.node_features)
            * int(config["history_size"])
            * int(config["history_signal_dim"])
            * 4,
        },
        "leakage_audit": data.leakage_audit,
        "status": "SUCCEEDED",
        "blocker": None,
        "full_data_result": request.profile == "full",
        "phase_boundary": "P026_P028_TEMPORAL_FOUNDATION_ONLY",
    }
    validate_record(record, "phase6_experiment")
    registry_path = base / "experiments" / "registry" / f"{experiment_id}.json"
    atomic_write_text(
        registry_path, json.dumps(record, indent=2, sort_keys=True, default=str) + "\n"
    )
    return record


def phase6_requests(profile: str) -> list[Phase6RunRequest]:
    """Return the eight canonical architecture/split requests."""
    return [
        Phase6RunRequest(model, split, profile, 42)
        for model in TEMPORAL_MODELS
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    ]


def run_pretraining_only(request: Phase6RunRequest, root: Path | None = None) -> dict[str, Any]:
    """Run the explicit contrastive-pretraining CLI stage without downstream labels."""
    if request.model_name != "contrastive_temporal":
        raise ValueError("pretrain supports only contrastive_temporal")
    base = root or project_root()
    config, profile = load_phase6_config(request.model_name, request.profile, base)
    limits = {
        name: None if value is None else int(value)
        for name, value in cast(dict[str, int | None], profile["row_limits"]).items()
    }
    data = load_amlsim_temporal(
        split_id=request.split_id,
        row_limits=limits,
        history_size=int(config["history_size"]),
        seed=request.seed,
        root=base,
    )
    identifier = (
        f"phase6-pretrain-{request.profile}-{data.split_id}-s{request.seed}-"
        f"{stable_sha256(asdict(request))[:10]}"
    )
    result = pretrain_temporal(
        data,
        config,
        seed=request.seed,
        checkpoint_path=base / "artifacts" / "phase6" / identifier / "pretrained_encoder.pt",
    )
    payload = {
        "pretraining_experiment_id": identifier,
        "dataset_id": "amlsim",
        "split_id": data.split_id,
        "split_fingerprint": data.split_fingerprint,
        "feature_fingerprint": data.feature_fingerprint,
        "seed": request.seed,
        "status": "SUCCEEDED",
        **result,
    }
    serializable = {
        **payload,
        "checkpoint_path": str(cast(Path, result["checkpoint_path"]).relative_to(base)),
    }
    atomic_write_text(
        base / "experiments" / "registry" / f"{identifier}.json",
        json.dumps(serializable, indent=2, sort_keys=True) + "\n",
    )
    return serializable
