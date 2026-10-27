"""Phase 25C Elliptic controls with train-only fitting and development-only validation tensors."""

from __future__ import annotations

import copy
import json
import math
import platform
import time
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
from sklearn.metrics import average_precision_score, roc_auc_score
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.phase25 import (
    NvidiaSmiMonitor,
    gpu_queue,
    select_validation_threshold,
    topology_audit,
    topology_edges,
    validation_metrics,
)
from cetra_aml.evaluation.phase25c import (
    GraphControlRequest,
    _artifact_entry,
    _git_revision,
    _graph_forward,
    _score_distribution,
    _seed,
    _state_fingerprint,
    _write_json,
    load_graph_config,
)
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.schema_validation import validate_record
from cetra_aml.utils.compute import memory_telemetry, reset_memory_telemetry


def _restricted_data(
    data: mda_b.TransactionData,
    train_indices: np.ndarray[Any, Any],
    validation_indices: np.ndarray[Any, Any],
) -> tuple[
    mda_b.TransactionData,
    np.ndarray[Any, Any],
    np.ndarray[Any, Any],
    dict[str, Any],
]:
    train_end = int(data.time_step[train_indices].max())
    validation_end = int(data.time_step[validation_indices].max())
    development_nodes = np.flatnonzero(data.time_step <= validation_end).astype(np.int64)
    original_to_development = np.full(len(data.labels), -1, dtype=np.int64)
    original_to_development[development_nodes] = np.arange(len(development_nodes))
    source, destination = data.edge_index
    development_edge_mask = (original_to_development[source] >= 0) & (
        original_to_development[destination] >= 0
    )
    development_edges = np.stack(
        (
            original_to_development[source[development_edge_mask]],
            original_to_development[destination[development_edge_mask]],
        )
    ).astype(np.int64)
    train_rows = original_to_development[train_indices]
    validation_rows = original_to_development[validation_indices]
    if np.any(train_rows < 0) or np.any(validation_rows < 0):
        raise ValueError("supervised row lies outside the development-only graph")
    restricted = mda_b.TransactionData(
        dataset_id=data.dataset_id,
        transaction_ids=data.transaction_ids[development_nodes].copy(),
        time_step=data.time_step[development_nodes].copy(),
        local_features=data.local_features[development_nodes].copy(),
        aggregated_features=data.aggregated_features[development_nodes].copy(),
        behavioral_features=data.behavioral_features[development_nodes].copy(),
        labels=data.labels[development_nodes].copy(),
        edge_index=development_edges,
        dataset_fingerprint=data.dataset_fingerprint,
        prepared_checksum=data.prepared_checksum,
    )
    audit = {
        "training_end_inclusive": train_end,
        "validation_end_inclusive": validation_end,
        "original_prepared_rows": len(data.labels),
        "development_tensor_rows": len(development_nodes),
        "post_validation_rows_excluded_from_tensors": int(
            np.count_nonzero(data.time_step > validation_end)
        ),
        "development_edges": int(development_edges.shape[1]),
        "post_validation_edges_excluded": int(
            data.edge_index.shape[1] - development_edges.shape[1]
        ),
        "test_split_indices_loaded": False,
        "post_validation_feature_rows_tensorized": False,
        "post_validation_labels_supervised": False,
    }
    return restricted, train_rows, validation_rows, audit


def _training_view(
    inputs: mda_b.PreparedInputs,
    data: mda_b.TransactionData,
    train_rows: np.ndarray[Any, Any],
    train_end: int,
) -> tuple[torch.Tensor, np.ndarray[Any, Any], torch.Tensor, dict[str, Any]]:
    nodes = np.flatnonzero(data.time_step <= train_end).astype(np.int64)
    development_to_train = np.full(len(data.labels), -1, dtype=np.int64)
    development_to_train[nodes] = np.arange(len(nodes))
    edges = inputs.edge_index.numpy().astype(np.int64, copy=True)
    source, destination = edges
    mask = (development_to_train[source] >= 0) & (development_to_train[destination] >= 0)
    training_edges = np.stack(
        (development_to_train[source[mask]], development_to_train[destination[mask]])
    ).astype(np.int64)
    supervised = development_to_train[train_rows]
    if np.any(supervised < 0):
        raise ValueError("training supervision escaped the train-only tensor view")
    return (
        inputs.native[nodes],
        training_edges,
        torch.from_numpy(supervised).long(),
        {
            "training_tensor_rows": len(nodes),
            "training_edges": int(training_edges.shape[1]),
            "post_training_feature_rows_tensorized_during_fit": False,
        },
    )


def run_graph_control(request: GraphControlRequest, root: Path | None = None) -> dict[str, Any]:
    """Run a matched Elliptic control with a strict temporal tensor firewall."""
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
            source_data = mda_b.load_transaction_data("elliptic", base)
            train_indices = mda_b.load_partition_indices(
                "elliptic", "elliptic_temporal_v1", "train", root=base
            )
            validation_indices = mda_b.load_partition_indices(
                "elliptic", "elliptic_temporal_v1", "validation", root=base
            )
            data, train_rows_np, validation_rows_np, firewall = _restricted_data(
                source_data, train_indices, validation_indices
            )
            if np.any(~np.isin(data.labels[train_rows_np], [0, 1])) or np.any(
                ~np.isin(data.labels[validation_rows_np], [0, 1])
            ):
                raise ValueError("unknown labels entered graph-control supervision")
            inputs, preprocessing = mda_b.prepare_inputs(
                data, train_rows_np, "elliptic_temporal_v1"
            )
            real_development_edges = inputs.edge_index.numpy().astype(np.int64, copy=True)
            train_native_cpu, real_training_edges, train_rows_local, training_firewall = (
                _training_view(
                    inputs,
                    data,
                    train_rows_np,
                    int(firewall["training_end_inclusive"]),
                )
            )
            if request.topology == "none":
                development_edges = np.empty((2, 0), dtype=np.int64)
                training_edges = np.empty((2, 0), dtype=np.int64)
            else:
                development_edges = topology_edges(
                    real_development_edges,
                    cast(Any, request.topology),
                    seed=request.seed,
                    node_time=data.time_step,
                )
                training_edges = topology_edges(
                    real_training_edges,
                    cast(Any, request.topology),
                    seed=request.seed,
                    node_time=data.time_step[
                        data.time_step <= int(firewall["training_end_inclusive"])
                    ],
                )
            if request.architecture == "feature_mlp":
                topology_record = {
                    "policy": "not_applicable_feature_mlp",
                    "model_uses_topology": False,
                    "development_real_edge_count": int(real_development_edges.shape[1]),
                    "training_real_edge_count": int(real_training_edges.shape[1]),
                    "controlled_edge_count": 0,
                }
            else:
                training_time = data.time_step[
                    data.time_step <= int(firewall["training_end_inclusive"])
                ]
                topology_record = {
                    "development": topology_audit(
                        real_development_edges,
                        development_edges,
                        cast(Any, request.topology),
                        node_time=data.time_step,
                    ),
                    "training": topology_audit(
                        real_training_edges,
                        training_edges,
                        cast(Any, request.topology),
                        node_time=training_time,
                    ),
                }
            train_native = train_native_cpu.to(device)
            development_native = inputs.native.to(device)
            train_edge_tensor = torch.from_numpy(training_edges).long().to(device)
            development_edge_tensor = torch.from_numpy(development_edges).long().to(device)
            train_rows = train_rows_local.to(device)
            validation_rows = torch.from_numpy(validation_rows_np).long().to(device)
            train_labels = torch.from_numpy(data.labels[train_rows_np].astype(np.float32)).to(
                device
            )
            validation_labels = data.labels[validation_rows_np].astype(np.int64)
            controls = cast(Mapping[str, Any], config["controls"])
            model_config = cast(Mapping[str, Any], controls[request.architecture])
            if request.architecture == "feature_mlp":
                model: nn.Module = FeedForwardMLP(
                    int(train_native.shape[1]),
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
                control_inputs.native = train_native
                control_inputs.edge_index = train_edge_tensor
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
            for epoch in range(1, maximum_epochs + 1):
                epoch_started = time.perf_counter()
                model.train()
                optimizer.zero_grad(set_to_none=True)
                logits = _graph_forward(
                    model, request.architecture, train_native, train_edge_tensor
                )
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
                        model,
                        request.architecture,
                        development_native,
                        development_edge_tensor,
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
                        _graph_forward(
                            model,
                            request.architecture,
                            development_native,
                            development_edge_tensor,
                        )[validation_rows]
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
                transaction_id=data.transaction_ids[validation_rows_np],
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
                    "temporal_tensor_firewall": {**firewall, **training_firewall},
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
                        "phase25c_graph_trainer": sha256_file(Path(__file__)),
                        "phase25c_native": sha256_file(
                            base / "src/cetra_aml/evaluation/phase25c.py"
                        ),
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
