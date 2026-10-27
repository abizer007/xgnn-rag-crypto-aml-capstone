"""Phase 25H protocol rehabilitation and authorization-gated assessment.

This module does not authorize or execute the locked retrospective assessment on
import.  Development-only entry points reconstruct the missing HGB validation
vector, train the strictly scoped GCN matrix, and build the new immutable freeze
receipt.  The assessment entry point validates authorization and every frozen
dependency before calling any protected loader.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.metadata
import json
import math
import os
import pickle
import platform
import random
import socket
import subprocess
import time
import uuid
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import numpy.typing as npt
import torch
import yaml
from sklearn.base import ClassifierMixin
from sklearn.metrics import average_precision_score, roc_auc_score
from torch import nn

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.classical import model_scores
from cetra_aml.evaluation.phase25 import (
    gpu_queue,
    select_validation_threshold,
    topology_audit,
    topology_edges,
    validation_metrics,
)
from cetra_aml.evaluation.phase25c import _graph_forward
from cetra_aml.evaluation.phase25h_data import (
    ASSESSMENT_END_INCLUSIVE,
    TRAINING_END_INCLUSIVE,
    VALIDATION_END_INCLUSIVE,
    CutoffDataset,
    PreprocessingState,
    TemporalScope,
    build_temporal_scope,
    fit_preprocessing,
    labeled_rows,
    load_cutoff_dataset,
    remap_dataset_rows,
)
from cetra_aml.evaluation.phase25h_metrics import (
    aggregate_run_metrics,
    complete_metrics,
    disposition_for_comparison,
    paired_comparison,
    temporal_metrics,
    temporal_ranking_disposition,
)
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.schema_validation import validate_record

PROTOCOL_ID = "phase25h_elliptic_retrospective_v2"
PROTOCOL_PATH = Path("configs/models/phase25h/final_evaluation_protocol.yaml")
GCN_CONFIG_PATH = Path("configs/models/phase25h/gcn_rehabilitation.yaml")
FREEZE_RECEIPT_PATH = Path("evaluation_registry/phase25h/freeze_receipt.json")
HGB_REPRODUCTION_PATH = Path("evaluation_registry/phase25h/hgb_validation_reproduction.json")
GCN_REGISTRY_ROOT = Path("evaluation_registry/phase25h/gcn_runs")
ASSESSMENT_ROOT = Path("artifacts/phase25h/assessment")
ASSESSMENT_CLASSIFICATION = "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE"
AUTHORIZATION_ACKNOWLEDGMENT = (
    "I AUTHORIZE THE PHASE 25H FROZEN RETROSPECTIVE ASSESSMENT AND ACKNOWLEDGE "
    "PERMANENT HISTORICAL TEST EXPOSURE"
)
AUTHORIZATION_SCOPE = "ELLIPTIC_NATIVE_STEPS_42_49_FROZEN_RETROSPECTIVE_ASSESSMENT_ONLY"
NO_RETUNING_ACKNOWLEDGMENT = (
    "I ACKNOWLEDGE THAT ASSESSMENT LABELS WILL NOT BE USED FOR RETUNING, MODEL "
    "REPLACEMENT, THRESHOLD SELECTION, OR SELECTIVE REPORTING"
)
SEEDS = (13, 29, 42, 71, 101)
GCN_TOPOLOGIES: tuple[Literal["real", "no_edge", "shuffled"], ...] = (
    "real",
    "no_edge",
    "shuffled",
)


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected YAML mapping: {path}")
    return cast(dict[str, Any], value)


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _write_json(path: Path, value: object) -> None:
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _file_entry(path: Path, root: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(path)
    return {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }


def _git_revision(root: Path) -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def load_protocol(root: Path | None = None) -> dict[str, Any]:
    """Load and semantically validate the separately versioned Phase 25H protocol."""
    base = project_root() if root is None else root
    protocol = _read_yaml(base / PROTOCOL_PATH)
    if protocol.get("protocol_id") != PROTOCOL_ID:
        raise ValueError("unexpected Phase 25H protocol identity")
    if protocol.get("assessment_classification") != ASSESSMENT_CLASSIFICATION:
        raise ValueError("historical-exposure classification drift")
    if protocol.get("status") != "FROZEN_AWAITING_PROJECT_OWNER_AUTHORIZATION":
        raise ValueError("Phase 25H protocol must remain fail closed")
    split = cast(Mapping[str, Any], protocol["split"])
    if cast(Mapping[str, Any], split["training"])["time_steps_inclusive"] != [1, 34]:
        raise ValueError("training boundary drift")
    if cast(Mapping[str, Any], split["validation"])["time_steps_inclusive"] != [35, 41]:
        raise ValueError("validation boundary drift")
    if cast(Mapping[str, Any], split["evaluation"])["time_steps_inclusive"] != [42, 49]:
        raise ValueError("assessment boundary drift")
    feature = cast(Mapping[str, Any], protocol["feature_view"])
    if feature["id"] != "STRICT_SOURCE_LOCAL_93" or int(feature["dimension"]) != 93:
        raise ValueError("Phase 25H feature-view drift")
    access = cast(Mapping[str, Any], protocol["temporal_access_contract"])
    assessment = cast(Mapping[str, Any], access["assessment"])
    if assessment["authorization_precedes_any_protected_loader"] is not True:
        raise ValueError("protected-loader order is not fail closed")
    return protocol


def _raw_hashes(protocol: Mapping[str, Any]) -> dict[str, str]:
    dataset = cast(Mapping[str, Any], protocol["dataset"])
    return {
        str(key): str(value)
        for key, value in cast(Mapping[str, Any], dataset["raw_source_sha256"]).items()
    }


def _split_manifest(root: Path, protocol: Mapping[str, Any]) -> dict[str, Any]:
    split = cast(Mapping[str, Any], protocol["split"])
    manifest = _read_json(root / str(split["manifest"]))
    if manifest["fingerprint"] != split["manifest_fingerprint"]:
        raise ValueError("split fingerprint drift")
    if manifest["indices_sha256"] != split["indices_sha256"]:
        raise ValueError("split checksum identity drift")
    return manifest


def _development_data(
    root: Path, protocol: Mapping[str, Any]
) -> tuple[CutoffDataset, PreprocessingState, npt.NDArray[np.int64], npt.NDArray[np.int64]]:
    dataset = load_cutoff_dataset(
        root,
        cutoff_inclusive=VALIDATION_END_INCLUSIVE,
        expected_raw_sha256=_raw_hashes(protocol),
    )
    train_rows = labeled_rows(dataset, start_inclusive=1, end_inclusive=34)
    validation_rows = labeled_rows(dataset, start_inclusive=35, end_inclusive=41)
    split = cast(Mapping[str, Any], protocol["split"])
    if len(train_rows) != int(cast(Mapping[str, Any], split["training"])["labeled_rows"]):
        raise ValueError("streamed training population disagrees with split registry")
    if len(validation_rows) != int(cast(Mapping[str, Any], split["validation"])["labeled_rows"]):
        raise ValueError("streamed validation population disagrees with split registry")
    preprocessing = fit_preprocessing(dataset.local_features, train_rows)
    return dataset, preprocessing, train_rows, validation_rows


def _load_hgb_trial(root: Path) -> dict[str, Any]:
    trials = _read_yaml(root / "evaluation_registry/mda_b_development_trials.yaml")
    matches = [
        cast(dict[str, Any], value)
        for value in cast(Sequence[Mapping[str, Any]], trials["trials"])
        if value.get("trial_id")
        == "mda-b-dev-elliptic-feature_baseline-elliptic_temporal_v1-c1-s42-4a49d2ca99"
    ]
    if len(matches) != 1:
        raise ValueError("registered temporal HGB development trial is unavailable or ambiguous")
    return matches[0]


def reproduce_hgb_validation(root: Path | None = None) -> dict[str, Any]:
    """Genuinely reconstruct the deterministic HGB validation vector without test decoding."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    trial = _load_hgb_trial(base)
    checkpoint_path = base / str(trial["checkpoint_artifact"])
    checkpoint = _file_entry(checkpoint_path, base)
    if checkpoint["sha256"] != trial["checkpoint_checksum"]:
        raise ValueError("HGB checkpoint hash drift")
    dataset, preprocessing, _train_rows, validation_rows = _development_data(base, protocol)
    registered_preprocessing = cast(
        Mapping[str, Any], cast(Mapping[str, Any], trial["preprocessing"])["native"]
    )
    for key in ("mean_checksum", "scale_checksum", "output_dimension"):
        if preprocessing.audit[key] != registered_preprocessing[key]:
            raise ValueError(f"HGB preprocessing mismatch: {key}")
    validation_scope = build_temporal_scope(
        dataset, preprocessing, cutoff_inclusive=VALIDATION_END_INCLUSIVE
    )
    local_validation_rows = remap_dataset_rows(validation_scope, validation_rows)
    with checkpoint_path.open("rb") as stream:
        model = cast(ClassifierMixin, pickle.load(stream))
    scores, score_kind, default_threshold = model_scores(
        model, validation_scope.features[local_validation_rows].astype(np.float64)
    )
    labels = validation_scope.labels[local_validation_rows].astype(np.int64)
    if np.any(~np.isin(labels, [0, 1])):
        raise ValueError("unknown labels entered HGB validation reproduction")
    average_precision = float(average_precision_score(labels, scores))
    roc_auc = float(roc_auc_score(labels, scores))
    registered = cast(Mapping[str, Any], trial["validation_metrics"])
    ap_delta = abs(average_precision - float(registered["illicit_pr_auc"]))
    roc_delta = abs(roc_auc - float(registered["roc_auc"]))
    if ap_delta > 1e-12 or roc_delta > 1e-12:
        raise ValueError("HGB validation reproduction does not match frozen metrics")
    artifact_path = base / "artifacts/phase25h/hgb_validation_reproduction.npz"
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    if artifact_path.exists():
        with np.load(artifact_path, allow_pickle=False) as existing:
            if not (
                np.array_equal(
                    existing["transaction_id"],
                    validation_scope.transaction_ids[local_validation_rows],
                )
                and np.array_equal(existing["label"], labels.astype(np.int8))
                and np.array_equal(existing["probability"], scores.astype(np.float64))
            ):
                raise ValueError("existing HGB reproduction artifact differs")
    else:
        np.savez_compressed(
            artifact_path,
            transaction_id=validation_scope.transaction_ids[local_validation_rows],
            time_step=validation_scope.time_step[local_validation_rows],
            label=labels.astype(np.int8),
            probability=scores.astype(np.float64),
        )
    record = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "status": "REPRODUCED_FROM_FROZEN_CHECKPOINT",
        "protocol_id": PROTOCOL_ID,
        "source_trial_id": trial["trial_id"],
        "checkpoint": checkpoint,
        "validation_predictions": _file_entry(artifact_path, base),
        "dataset": {
            "dataset_id": "elliptic",
            "raw_source_sha256": dataset.raw_source_sha256,
            "decoded_cutoff_inclusive": dataset.cutoff_inclusive,
            "assessment_feature_rows_decoded": False,
            "assessment_labels_decoded": False,
        },
        "split": {
            "split_id": "elliptic_temporal_v1",
            "split_fingerprint": cast(Mapping[str, Any], protocol["split"])["manifest_fingerprint"],
            "validation_time_steps": [35, 41],
            "evaluated_rows": len(labels),
        },
        "feature_view": {
            "id": "STRICT_SOURCE_LOCAL_93",
            "fingerprint": trial["feature_fingerprint"],
            "preprocessing": preprocessing.audit,
        },
        "score_kind": score_kind,
        "threshold": float(default_threshold),
        "average_precision": average_precision,
        "roc_auc": roc_auc,
        "registered_average_precision": float(registered["illicit_pr_auc"]),
        "registered_roc_auc": float(registered["roc_auc"]),
        "maximum_metric_delta": max(ap_delta, roc_delta),
        "test_partition_accessed": False,
        "created_at": datetime.now(tz=UTC).isoformat(),
    }
    validate_record(record, "phase25h_hgb_reproduction")
    path = base / HGB_REPRODUCTION_PATH
    if path.exists() and _read_json(path) != record:
        existing = _read_json(path)
        without_time = {key: value for key, value in record.items() if key != "created_at"}
        old_without_time = {key: value for key, value in existing.items() if key != "created_at"}
        if old_without_time != without_time:
            raise ValueError("existing HGB reproduction record differs")
        return existing
    _write_json(path, record)
    return record


def _seed_everything(seed: int) -> None:
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True)


def _prepared_inputs(scope: TemporalScope, edge_index: torch.Tensor) -> mda_b.PreparedInputs:
    rows = len(scope.features)
    return mda_b.PreparedInputs(
        native=torch.from_numpy(scope.features),
        temporal=torch.zeros((rows, 1), dtype=torch.float32),
        structural=torch.zeros((rows, 1), dtype=torch.float32),
        motif=torch.zeros((rows, 1), dtype=torch.float32),
        edge_index=edge_index,
        feature_policy="STRICT_SOURCE_LOCAL_93",
        feature_fingerprint=scope.fingerprint,
        topology_policy="STRICT_CUTOFF_SCOPED",
    )


def _scope_record(scope: TemporalScope) -> dict[str, Any]:
    return {
        "cutoff_inclusive": scope.cutoff_inclusive,
        "node_count": len(scope.features),
        "edge_count": int(scope.edge_index.shape[1]),
        "fingerprint": scope.fingerprint,
    }


def _run_strict_gcn(
    *,
    root: Path,
    config: Mapping[str, Any],
    dataset: CutoffDataset,
    preprocessing: PreprocessingState,
    train_rows: npt.NDArray[np.int64],
    validation_rows: npt.NDArray[np.int64],
    topology: Literal["real", "no_edge", "shuffled"],
    seed: int,
    device: torch.device,
) -> dict[str, Any]:
    resolved = copy.deepcopy(dict(config))
    resolved["topology"] = topology
    resolved["seed"] = seed
    fingerprint = stable_sha256(cast(Any, resolved))
    experiment_id = f"phase25h-elliptic-gcn-{topology}-weighted_bce-s{seed}-{fingerprint[:10]}"
    registry_path = root / GCN_REGISTRY_ROOT / f"{experiment_id}.json"
    if registry_path.exists():
        existing_record = _read_json(registry_path)
        validate_record(existing_record, "phase25h_gcn_experiment")
        for entry in cast(Mapping[str, Mapping[str, Any]], existing_record["artifacts"]).values():
            if sha256_file(root / str(entry["path"])) != entry["sha256"]:
                raise ValueError(f"completed strict GCN artifact drift: {entry['path']}")
        return existing_record

    started_at = datetime.now(tz=UTC)
    _seed_everything(seed)
    training_scope = build_temporal_scope(
        dataset, preprocessing, cutoff_inclusive=TRAINING_END_INCLUSIVE
    )
    development_scope = build_temporal_scope(
        dataset, preprocessing, cutoff_inclusive=VALIDATION_END_INCLUSIVE
    )
    training_rows_local = remap_dataset_rows(training_scope, train_rows)
    validation_rows_local = remap_dataset_rows(development_scope, validation_rows)
    training_edges_np = topology_edges(
        training_scope.edge_index,
        topology,
        seed=seed,
        node_time=training_scope.time_step,
    )
    development_edges_np = topology_edges(
        development_scope.edge_index,
        topology,
        seed=seed,
        node_time=development_scope.time_step,
    )
    topology_record = {
        "training": topology_audit(
            training_scope.edge_index,
            training_edges_np,
            topology,
            node_time=training_scope.time_step,
        ),
        "development": topology_audit(
            development_scope.edge_index,
            development_edges_np,
            topology,
            node_time=development_scope.time_step,
        ),
    }
    model_config = cast(Mapping[str, Any], config["model"])
    temporary_config = {"models": {"gcn": dict(model_config)}}
    training_edges = torch.from_numpy(training_edges_np).long().to(device)
    development_edges = torch.from_numpy(development_edges_np).long().to(device)
    training_native = torch.from_numpy(training_scope.features).to(device)
    development_native = torch.from_numpy(development_scope.features).to(device)
    training_inputs = _prepared_inputs(training_scope, torch.from_numpy(training_edges_np).long())
    model = mda_b._build_torch_model("gcn", temporary_config, training_inputs).to(device)
    training_rows_tensor = torch.from_numpy(training_rows_local).long().to(device)
    validation_rows_tensor = torch.from_numpy(validation_rows_local).long().to(device)
    train_labels = torch.from_numpy(
        training_scope.labels[training_rows_local].astype(np.float32)
    ).to(device)
    validation_labels = development_scope.labels[validation_rows_local].astype(np.int64)
    positives = int(train_labels.sum().item())
    negatives = len(train_labels) - positives
    positive_weight = negatives / positives
    training_config = cast(Mapping[str, Any], config["training"])
    loss_function = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([positive_weight], device=device))
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=float(training_config["learning_rate"]),
        weight_decay=float(training_config["weight_decay"]),
    )
    maximum_epochs = int(training_config["maximum_epochs"])
    minimum_epochs = int(training_config["minimum_diagnostic_epochs"])
    patience = int(training_config["early_stopping_patience"])
    best_ap = -math.inf
    best_epoch = 0
    best_state: dict[str, torch.Tensor] | None = None
    best_scores = np.empty(0, dtype=np.float64)
    stale = 0
    history: list[dict[str, Any]] = []
    training_started = time.perf_counter()
    for epoch in range(1, maximum_epochs + 1):
        epoch_started = time.perf_counter()
        model.train()
        optimizer.zero_grad(set_to_none=True)
        logits = cast(torch.Tensor, model(training_native, training_edges))
        loss = loss_function(logits[training_rows_tensor], train_labels)
        if not torch.isfinite(loss):
            raise FloatingPointError("non-finite strict GCN loss")
        loss.backward()
        gradient_norm = float(
            nn.utils.clip_grad_norm_(
                model.parameters(), float(training_config["gradient_clip"])
            ).detach()
        )
        if not math.isfinite(gradient_norm):
            raise FloatingPointError("non-finite strict GCN gradient norm")
        optimizer.step()
        model.eval()
        with torch.no_grad():
            validation_logits = cast(torch.Tensor, model(development_native, development_edges))
            scores = (
                torch.sigmoid(validation_logits[validation_rows_tensor])
                .float()
                .cpu()
                .numpy()
                .astype(np.float64)
            )
            validation_loss = loss_function(
                validation_logits[validation_rows_tensor],
                torch.from_numpy(validation_labels.astype(np.float32)).to(device),
            )
        ap = float(average_precision_score(validation_labels, scores))
        roc = float(roc_auc_score(validation_labels, scores))
        improved = ap > best_ap + 1e-12
        if improved:
            best_ap = ap
            best_epoch = epoch
            best_scores = scores.copy()
            best_state = {
                name: value.detach().cpu().clone() for name, value in model.state_dict().items()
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
    if best_state is None:
        raise RuntimeError("strict GCN produced no validation checkpoint")
    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        restored_scores = (
            torch.sigmoid(
                cast(torch.Tensor, model(development_native, development_edges))[
                    validation_rows_tensor
                ]
            )
            .float()
            .cpu()
            .numpy()
            .astype(np.float64)
        )
    restore_delta = float(np.max(np.abs(restored_scores - best_scores)))
    if restore_delta > 1e-6:
        raise RuntimeError("strict GCN restore parity failed")
    threshold = select_validation_threshold(validation_labels, restored_scores)
    metrics = validation_metrics(
        validation_labels,
        restored_scores,
        threshold=float(threshold["threshold"]),
        bins=10,
        budgets=[25, 100, 500],
    )

    staging = root / "artifacts/phase25h/gcn/.staging" / f"{experiment_id}-{uuid.uuid4().hex}"
    final_artifact_root = root / "artifacts/phase25h/gcn" / experiment_id
    if final_artifact_root.exists():
        raise FileExistsError(f"unregistered strict GCN artifact exists: {final_artifact_root}")
    staging.mkdir(parents=True, exist_ok=False)
    checkpoint_path = staging / "best_checkpoint.pt"
    predictions_path = staging / "validation_predictions.npz"
    history_path = staging / "learning_curve.json"
    torch.save(
        {
            "state_dict": best_state,
            "architecture": "gcn",
            "topology": topology,
            "model_configuration": dict(model_config),
            "configuration_fingerprint": fingerprint,
            "seed": seed,
            "best_epoch": best_epoch,
            "best_validation_average_precision": best_ap,
            "training_scope_fingerprint": training_scope.fingerprint,
            "development_scope_fingerprint": development_scope.fingerprint,
            "test_partition_accessed": False,
        },
        checkpoint_path,
    )
    np.savez_compressed(
        predictions_path,
        transaction_id=development_scope.transaction_ids[validation_rows_local],
        time_step=development_scope.time_step[validation_rows_local],
        label=validation_labels.astype(np.int8),
        probability=restored_scores,
    )
    _write_json(history_path, history)
    final_artifact_root.parent.mkdir(parents=True, exist_ok=True)
    os.replace(staging, final_artifact_root)
    checkpoint_path = final_artifact_root / checkpoint_path.name
    predictions_path = final_artifact_root / predictions_path.name
    history_path = final_artifact_root / history_path.name
    split = cast(Mapping[str, Any], load_protocol(root)["split"])
    ended_at = datetime.now(tz=UTC)
    record: dict[str, Any] = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "experiment_id": experiment_id,
        "status": "SUCCEEDED",
        "configuration_fingerprint": fingerprint,
        "dataset": {
            "dataset_id": "elliptic",
            "raw_source_sha256": dataset.raw_source_sha256,
            "feature_view": "STRICT_SOURCE_LOCAL_93",
            "training_scope": _scope_record(training_scope),
            "development_scope": _scope_record(development_scope),
            "firewall": {
                "post_training_features_decoded_during_fit": False,
                "post_validation_features_decoded": False,
                "assessment_labels_decoded": False,
                "assessment_features_decoded": False,
            },
        },
        "split": {
            "split_id": "elliptic_temporal_v1",
            "split_fingerprint": split["manifest_fingerprint"],
            "training_time_steps": [1, 34],
            "validation_time_steps": [35, 41],
            "train_count": len(train_rows),
            "validation_count": len(validation_rows),
        },
        "model": {
            "architecture": "gcn",
            "topology": topology,
            "configuration": dict(model_config),
            "parameter_count": sum(value.numel() for value in model.parameters()),
            "topology_audit": topology_record,
        },
        "training": {
            "seed": seed,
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
        "metrics": {"validation": metrics},
        "runtime": {
            "requested_device": str(training_config["device"]),
            "resolved_device": str(device),
            "torch_version": torch.__version__,
            "cuda_runtime": torch.version.cuda,
        },
        "artifacts": {
            "checkpoint": _file_entry(checkpoint_path, root),
            "validation_predictions": _file_entry(predictions_path, root),
            "learning_curve": _file_entry(history_path, root),
        },
        "provenance": {
            "protocol_id": PROTOCOL_ID,
            "source_files": {
                "phase25h": sha256_file(Path(__file__)),
                "phase25h_data": sha256_file(root / "src/cetra_aml/evaluation/phase25h_data.py"),
                "sparse_gnn": sha256_file(root / "src/cetra_aml/models/gnn.py"),
            },
            "preprocessing": preprocessing.audit,
            "started_at": started_at.isoformat(),
            "ended_at": ended_at.isoformat(),
            "python": platform.python_version(),
            "numpy": np.__version__,
            "determinism": {
                "seed_controlled": True,
                "torch_deterministic_algorithms": True,
                "bitwise_cuda_reproducibility_claimed": False,
            },
        },
        "test_partition_accessed": False,
        "failure_state": None,
    }
    validate_record(record, "phase25h_gcn_experiment")
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    _write_json(registry_path, record)
    return record


def run_strict_gcn_matrix(
    root: Path | None = None, *, device_name: str = "cuda:0"
) -> list[dict[str, Any]]:
    """Run or checksum-reuse the 15 matched strictly scoped GCN development fits."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    config = _read_yaml(base / GCN_CONFIG_PATH)
    device = torch.device(device_name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    if device.type != "cuda" and not bool(
        cast(Mapping[str, Any], config["training"]).get("allow_cpu_fallback")
    ):
        raise RuntimeError("CPU_FALLBACK_FORBIDDEN_BY_GCN_REHABILITATION_PROTOCOL")
    dataset, preprocessing, train_rows, validation_rows = _development_data(base, protocol)
    records: list[dict[str, Any]] = []
    with gpu_queue(base, True):
        for topology in GCN_TOPOLOGIES:
            for seed in SEEDS:
                records.append(
                    _run_strict_gcn(
                        root=base,
                        config=config,
                        dataset=dataset,
                        preprocessing=preprocessing,
                        train_rows=train_rows,
                        validation_rows=validation_rows,
                        topology=topology,
                        seed=seed,
                        device=device,
                    )
                )
    return records


def audit_historical_gcn_equivalence(root: Path | None = None) -> dict[str, Any]:
    """Compare historical GCN validation vectors with strict scoped inference.

    Equivalence is supporting evidence about the particular Elliptic graph.  It
    does not retroactively make the historical all-row fitting execution comply
    with the categorical Phase 25H access contract.
    """
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    dataset, preprocessing, _train_rows, validation_rows = _development_data(base, protocol)
    development_scope = build_temporal_scope(
        dataset, preprocessing, cutoff_inclusive=VALIDATION_END_INCLUSIVE
    )
    local_validation_rows = remap_dataset_rows(development_scope, validation_rows)
    receipt = _read_json(base / "evaluation_registry/phase25f/freeze_receipt.json")
    output: list[dict[str, Any]] = []
    for entry in cast(Sequence[Mapping[str, Any]], receipt["selected_models"]):
        if entry["architecture"] != "gcn":
            continue
        source_path = base / str(cast(Mapping[str, Any], entry["source_record"])["path"])
        source = _read_json(source_path)
        model_config = cast(
            Mapping[str, Any], cast(Mapping[str, Any], source["model"])["configuration"]
        )
        topology = cast(Literal["real", "no_edge", "shuffled"], str(entry["topology"]))
        seed = int(entry["seed"])
        controlled = topology_edges(
            development_scope.edge_index,
            topology,
            seed=seed,
            node_time=development_scope.time_step,
        )
        inputs = _prepared_inputs(development_scope, torch.from_numpy(controlled).long())
        model = mda_b._build_torch_model("gcn", {"models": {"gcn": dict(model_config)}}, inputs)
        payload = torch.load(
            base / str(cast(Mapping[str, Any], entry["checkpoint"])["path"]),
            map_location="cpu",
            weights_only=True,
        )
        model.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]), strict=True)
        model.eval()
        with torch.no_grad():
            strict_scores = (
                torch.sigmoid(
                    cast(
                        torch.Tensor,
                        model(inputs.native, torch.from_numpy(controlled).long()),
                    )[torch.from_numpy(local_validation_rows).long()]
                )
                .numpy()
                .astype(np.float64)
            )
        predictions = cast(Mapping[str, Any], source["artifacts"])["validation_predictions"]
        prediction_path = base / str(cast(Mapping[str, Any], predictions)["path"])
        if sha256_file(prediction_path) != cast(Mapping[str, Any], predictions)["sha256"]:
            raise ValueError("historical validation prediction hash drift")
        with np.load(prediction_path, allow_pickle=False) as values:
            stored_ids = values["transaction_id"].astype(np.uint64)
            stored_labels = values["label"].astype(np.int64)
            stored_scores = values["probability"].astype(np.float64)
        expected_ids = development_scope.transaction_ids[local_validation_rows]
        expected_labels = development_scope.labels[local_validation_rows].astype(np.int64)
        if not np.array_equal(stored_ids, expected_ids) or not np.array_equal(
            stored_labels, expected_labels
        ):
            raise ValueError("historical GCN validation identity alignment failed")
        maximum_delta = float(np.max(np.abs(strict_scores - stored_scores)))
        output.append(
            {
                "experiment_id": entry["experiment_id"],
                "topology": topology,
                "seed": seed,
                "historical_checkpoint_sha256": cast(Mapping[str, Any], entry["checkpoint"])[
                    "sha256"
                ],
                "evaluated_rows": len(stored_scores),
                "strict_scope_prediction_maximum_absolute_delta": maximum_delta,
                "equivalent_within_tolerance": maximum_delta <= 1e-6,
                "tolerance": 1e-6,
            }
        )
    if len(output) != 15:
        raise ValueError("historical GCN equivalence inventory is incomplete")
    record = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "evidence_kind": "HISTORICAL_CHECKPOINT_STRICT_INFERENCE_EQUIVALENCE",
        "historical_fitting_contract_compliant": False,
        "development_scope": _scope_record(development_scope),
        "comparisons": output,
        "all_equivalent_within_tolerance": all(
            bool(value["equivalent_within_tolerance"]) for value in output
        ),
        "scientific_interpretation": (
            "Numerical equivalence on permitted development observations does not retroactively "
            "make historical all-row fitting compliant with a no-future-materialization contract."
        ),
        "test_partition_accessed": False,
        "created_at": datetime.now(tz=UTC).isoformat(),
    }
    validate_record(record, "phase25h_gcn_equivalence")
    path = base / "evaluation_registry/phase25h/historical_gcn_equivalence.json"
    if path.exists():
        previous = _read_json(path)
        left = {key: value for key, value in previous.items() if key != "created_at"}
        right = {key: value for key, value in record.items() if key != "created_at"}
        if left != right:
            raise ValueError("existing historical GCN equivalence record differs")
        return previous
    _write_json(path, record)
    return record


def _strict_gcn_records(root: Path) -> list[tuple[Path, dict[str, Any]]]:
    records: list[tuple[Path, dict[str, Any]]] = []
    for path in sorted((root / GCN_REGISTRY_ROOT).glob("*.json")):
        record = _read_json(path)
        validate_record(record, "phase25h_gcn_experiment")
        records.append((path, record))
    expected = {(topology, seed) for topology in GCN_TOPOLOGIES for seed in SEEDS}
    observed = {
        (
            str(cast(Mapping[str, Any], value["model"])["topology"]),
            int(cast(Mapping[str, Any], value["training"])["seed"]),
        )
        for _path, value in records
    }
    if observed != expected or len(records) != len(expected):
        missing = sorted(expected - observed)
        extra = sorted(observed - expected)
        raise ValueError(f"strict GCN matrix incomplete: missing={missing}, extra={extra}")
    return records


def build_model_inventory(root: Path | None = None) -> list[dict[str, Any]]:
    """Select 16 unaffected models plus 15 new strictly scoped GCN checkpoints."""
    base = project_root() if root is None else root
    historical = _read_json(base / "evaluation_registry/phase25f/freeze_receipt.json")
    selected: list[dict[str, Any]] = []
    for raw in cast(Sequence[Mapping[str, Any]], historical["selected_models"]):
        entry = dict(raw)
        if entry["architecture"] == "gcn":
            continue
        if entry["architecture"] in {"feature_mlp", "graphsage"}:
            source = _read_json(base / str(cast(Mapping[str, Any], entry["source_record"])["path"]))
            firewall = cast(Mapping[str, Any], source["dataset"])["temporal_tensor_firewall"]
            if not isinstance(firewall, Mapping) or any(
                cast(Mapping[str, Any], firewall).get(key) is not False
                for key in (
                    "post_training_feature_rows_tensorized_during_fit",
                    "post_validation_feature_rows_tensorized",
                    "post_validation_labels_supervised",
                    "test_split_indices_loaded",
                )
            ):
                raise ValueError(
                    f"unaffected model lacks strict firewall: {entry['experiment_id']}"
                )
        selected.append(entry)
    for path, record in _strict_gcn_records(base):
        model = cast(Mapping[str, Any], record["model"])
        training = cast(Mapping[str, Any], record["training"])
        selection = cast(Mapping[str, Any], record["selection"])
        artifacts = cast(Mapping[str, Any], record["artifacts"])
        topology = str(model["topology"])
        selected.append(
            {
                "model_key": f"gcn_{topology}",
                "experiment_id": record["experiment_id"],
                "architecture": "gcn",
                "topology": topology,
                "seed": int(training["seed"]),
                "configuration_fingerprint": record["configuration_fingerprint"],
                "checkpoint": artifacts["checkpoint"],
                "threshold": float(cast(Mapping[str, Any], selection["threshold"])["threshold"]),
                "source_record": _file_entry(path, base),
                "temporal_fitting_contract": "PHASE25H_STRICT_CUTOFF_SCOPED",
            }
        )
    selected.sort(
        key=lambda value: (
            str(value["model_key"]),
            -1 if value["seed"] is None else int(value["seed"]),
        )
    )
    if len(selected) != 31:
        raise ValueError(f"expected 31 Phase 25H selected models, found {len(selected)}")
    counts: dict[str, int] = {}
    for entry in selected:
        counts[str(entry["model_key"])] = counts.get(str(entry["model_key"]), 0) + 1
    expected_counts = {
        "histogram_gradient_boosting_none": 1,
        "feature_mlp_none": 5,
        "gcn_real": 5,
        "gcn_no_edge": 5,
        "gcn_shuffled": 5,
        "graphsage_real": 5,
        "graphsage_no_edge": 5,
    }
    if counts != expected_counts:
        raise ValueError(f"unexpected Phase 25H model matrix: {counts}")
    return selected


def _module_file(root: Path, module: str) -> Path | None:
    relative = Path("src", *module.split("."))
    source = root / relative.with_suffix(".py")
    if source.is_file():
        return source
    package = root / relative / "__init__.py"
    return package if package.is_file() else None


def _path_module(root: Path, path: Path) -> str | None:
    try:
        relative = path.relative_to(root / "src")
    except ValueError:
        return None
    parts = list(relative.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _local_imports(root: Path, path: Path) -> set[Path]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    current_module = _path_module(root, path)
    current_package = current_module.split(".")[:-1] if current_module else []
    found: set[Path] = set()
    for node in ast.walk(tree):
        modules: list[str] = []
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names if alias.name.startswith("cetra_aml"))
        elif isinstance(node, ast.ImportFrom):
            if node.level and current_module:
                keep = max(0, len(current_package) - node.level + 1)
                prefix = current_package[:keep]
                suffix = node.module.split(".") if node.module else []
                imported = ".".join([*prefix, *suffix])
            else:
                imported = node.module or ""
            if imported.startswith("cetra_aml"):
                modules.append(imported)
                for alias in node.names:
                    if alias.name != "*":
                        modules.append(f"{imported}.{alias.name}")
        for module in modules:
            candidate = _module_file(root, module)
            if candidate is not None:
                found.add(candidate)
    return found


def discover_dependency_closure(root: Path | None = None) -> list[Path]:
    """Discover the local Python import closure plus dynamic config/schema resources."""
    base = project_root() if root is None else root
    seeds = {
        base / "src/cetra_aml/evaluation/phase25h.py",
        base / "src/cetra_aml/evaluation/phase25h_data.py",
        base / "src/cetra_aml/evaluation/phase25h_metrics.py",
        base / "src/cetra_aml/evaluation/phase25h_validation.py",
        base / "scripts/run_phase25h_gcn_rehabilitation.py",
        base / "scripts/reproduce_phase25h_hgb.py",
        base / "scripts/freeze_phase25h.py",
        base / "scripts/run_phase25h_final_evaluation.py",
        base / "scripts/validate_phase25h.py",
    }
    missing = sorted(path.as_posix() for path in seeds if not path.is_file())
    if missing:
        raise FileNotFoundError(f"Phase 25H dependency entry points missing: {missing}")
    closure = set(seeds)
    pending = list(seeds)
    while pending:
        path = pending.pop()
        if path.suffix != ".py":
            continue
        for dependency in _local_imports(base, path):
            if dependency not in closure:
                closure.add(dependency)
                pending.append(dependency)
    dynamic = {
        base / PROTOCOL_PATH,
        base / GCN_CONFIG_PATH,
        base / "configs/models/phase25h/owner_authorization.template.json",
        base / "src/cetra_aml/schemas/phase25h_authorization.schema.json",
        base / "src/cetra_aml/schemas/phase25h_assessment_run.schema.json",
        base / "src/cetra_aml/schemas/phase25h_execution_manifest.schema.json",
        base / "src/cetra_aml/schemas/phase25h_freeze_receipt.schema.json",
        base / "src/cetra_aml/schemas/phase25h_gcn_equivalence.schema.json",
        base / "src/cetra_aml/schemas/phase25h_gcn_experiment.schema.json",
        base / "src/cetra_aml/schemas/phase25h_hgb_reproduction.schema.json",
        base / "src/cetra_aml/schemas/phase25h_metadata_addendum.schema.json",
        base / "src/cetra_aml/schemas/phase25h_paired_comparisons.schema.json",
        base / "src/cetra_aml/schemas/phase25h_summary.schema.json",
        base / "src/cetra_aml/schemas/phase25h_temporal_metrics.schema.json",
        base / "src/cetra_aml/schemas/phase25h_verification.schema.json",
    }
    missing_dynamic = sorted(path.as_posix() for path in dynamic if not path.is_file())
    if missing_dynamic:
        raise FileNotFoundError(f"Phase 25H dynamic dependencies missing: {missing_dynamic}")
    closure.update(dynamic)
    return sorted(closure)


def _git_file_state(root: Path, path: Path) -> str:
    relative = path.relative_to(root).as_posix()
    status = subprocess.run(
        ["git", "status", "--porcelain=v1", "--untracked-files=all", "--", relative],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if status.startswith("??"):
        return "UNTRACKED_CAPTURED_BY_CONTENT_HASH"
    if status:
        return "TRACKED_MODIFIED_CAPTURED_BY_CONTENT_HASH"
    tracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", relative],
        cwd=root,
        capture_output=True,
        text=True,
    )
    return (
        "TRACKED_CLEAN_AT_REVISION"
        if tracked.returncode == 0
        else "UNTRACKED_CAPTURED_BY_CONTENT_HASH"
    )


def _dependency_entries(root: Path) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for path in discover_dependency_closure(root):
        entry = _file_entry(path, root)
        entry["source_state"] = _git_file_state(root, path)
        entries.append(entry)
    return entries


def verify_file_manifest(root: Path, entries: Sequence[Mapping[str, Any]]) -> None:
    """Reject missing, byte-size-drifted, or hash-drifted manifest dependencies."""
    for entry in entries:
        path = root / str(entry["path"])
        if not path.is_file():
            raise FileNotFoundError(f"frozen dependency missing: {entry['path']}")
        if path.stat().st_size != int(entry["bytes"]):
            raise ValueError(f"frozen dependency byte-size drift: {entry['path']}")
        if sha256_file(path) != entry["sha256"]:
            raise ValueError(f"frozen dependency hash drift: {entry['path']}")


def _package_versions() -> dict[str, str]:
    distributions = {
        "numpy": "numpy",
        "torch": "torch",
        "scikit-learn": "scikit-learn",
        "PyYAML": "PyYAML",
        "jsonschema": "jsonschema",
    }
    versions: dict[str, str] = {}
    for key, distribution in distributions.items():
        versions[key] = importlib.metadata.version(distribution)
    return versions


def _frozen_input_entries(
    root: Path, protocol: Mapping[str, Any], selected_models: Sequence[Mapping[str, Any]]
) -> dict[str, Any]:
    dataset = cast(Mapping[str, Any], protocol["dataset"])
    split = cast(Mapping[str, Any], protocol["split"])
    feature = cast(Mapping[str, Any], protocol["feature_view"])
    checkpoints = [dict(cast(Mapping[str, Any], entry["checkpoint"])) for entry in selected_models]
    sources = [dict(cast(Mapping[str, Any], entry["source_record"])) for entry in selected_models]
    return {
        "dataset": {
            "prepared_manifest": _file_entry(root / str(dataset["prepared_manifest"]), root),
            "prepared_artifact": _file_entry(root / str(dataset["prepared_artifact"]), root),
            "raw_source_sha256": dict(cast(Mapping[str, Any], dataset["raw_source_sha256"])),
        },
        "split": {
            "manifest": _file_entry(root / str(split["manifest"]), root),
            "indices": _file_entry(root / str(split["indices_artifact"]), root),
            "fingerprint": split["manifest_fingerprint"],
        },
        "feature_view": {
            "id": feature["id"],
            "preprocessing": _file_entry(root / str(feature["preprocessing_artifact"]), root),
        },
        "model_checkpoints": checkpoints,
        "model_source_records": sources,
        "hgb_validation_reproduction": _file_entry(
            root / "artifacts/phase25h/hgb_validation_reproduction.npz", root
        ),
    }


def build_freeze_receipt(root: Path | None = None) -> dict[str, Any]:
    """Freeze the actual executable closure, dirty source state, models, and output contracts."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    hgb = _read_json(base / HGB_REPRODUCTION_PATH)
    validate_record(hgb, "phase25h_hgb_reproduction")
    selected_models = build_model_inventory(base)
    dependencies = _dependency_entries(base)
    dependency_fingerprint = stable_sha256(cast(Any, dependencies))
    frozen_inputs = _frozen_input_entries(base, protocol, selected_models)
    receipt = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "status": "FROZEN_AWAITING_PROJECT_OWNER_AUTHORIZATION",
        "frozen_at": datetime.now(tz=UTC).isoformat(),
        "protocol": _file_entry(base / PROTOCOL_PATH, base),
        "source_state": {
            "git_revision": _git_revision(base),
            "dependency_closure_sha256": dependency_fingerprint,
            "dependencies": dependencies,
            "tracked_clean_count": sum(
                entry["source_state"] == "TRACKED_CLEAN_AT_REVISION" for entry in dependencies
            ),
            "tracked_modified_count": sum(
                entry["source_state"] == "TRACKED_MODIFIED_CAPTURED_BY_CONTENT_HASH"
                for entry in dependencies
            ),
            "untracked_count": sum(
                entry["source_state"] == "UNTRACKED_CAPTURED_BY_CONTENT_HASH"
                for entry in dependencies
            ),
        },
        "environment": {
            "python": platform.python_version(),
            "implementation": platform.python_implementation(),
            "platform": platform.platform(),
            "packages": _package_versions(),
            "torch_cuda_runtime": torch.version.cuda,
            "cudnn_version": cast(Any, torch.backends.cudnn).version(),
            "cuda_available_at_freeze": torch.cuda.is_available(),
            "cuda_device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        },
        "frozen_inputs": frozen_inputs,
        "selected_models": selected_models,
        "threshold_policy": dict(cast(Mapping[str, Any], protocol["threshold_policy"])),
        "graph_construction_rules": dict(
            cast(Mapping[str, Any], protocol["temporal_access_contract"])
        ),
        "topology_intervention_rules": dict(
            cast(Mapping[str, Any], _read_yaml(base / GCN_CONFIG_PATH)["topology_interventions"])
        ),
        "expected_outputs": list(cast(Sequence[Any], protocol["expected_outputs"])),
        "authorization": {
            "required": True,
            "present_at_freeze": False,
            "schema": "src/cetra_aml/schemas/phase25h_authorization.schema.json",
            "test_partition_opened_by_phase25h": False,
        },
    }
    validate_record(receipt, "phase25h_freeze_receipt")
    path = base / FREEZE_RECEIPT_PATH
    if path.exists():
        existing = _read_json(path)
        left = {key: value for key, value in existing.items() if key != "frozen_at"}
        right = {key: value for key, value in receipt.items() if key != "frozen_at"}
        if left != right:
            raise ValueError(
                "existing Phase 25H freeze receipt differs; frozen evidence is immutable"
            )
        return existing
    _write_json(path, receipt)
    return receipt


def _verify_frozen_inputs(root: Path, frozen_inputs: Mapping[str, Any]) -> None:
    dataset = cast(Mapping[str, Any], frozen_inputs["dataset"])
    verify_file_manifest(
        root,
        [
            cast(Mapping[str, Any], dataset["prepared_manifest"]),
            cast(Mapping[str, Any], dataset["prepared_artifact"]),
        ],
    )
    split = cast(Mapping[str, Any], frozen_inputs["split"])
    verify_file_manifest(
        root,
        [cast(Mapping[str, Any], split["manifest"]), cast(Mapping[str, Any], split["indices"])],
    )
    feature = cast(Mapping[str, Any], frozen_inputs["feature_view"])
    verify_file_manifest(root, [cast(Mapping[str, Any], feature["preprocessing"])])
    verify_file_manifest(
        root,
        cast(Sequence[Mapping[str, Any]], frozen_inputs["model_checkpoints"]),
    )
    verify_file_manifest(
        root,
        cast(Sequence[Mapping[str, Any]], frozen_inputs["model_source_records"]),
    )
    verify_file_manifest(
        root, [cast(Mapping[str, Any], frozen_inputs["hgb_validation_reproduction"])]
    )


def validate_freeze_receipt(root: Path | None = None) -> dict[str, Any]:
    """Verify protocol, complete dependency closure, environment, and all selected artifacts."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    receipt = _read_json(base / FREEZE_RECEIPT_PATH)
    validate_record(receipt, "phase25h_freeze_receipt")
    protocol_entry = cast(Mapping[str, Any], receipt["protocol"])
    if protocol_entry["sha256"] != sha256_file(base / PROTOCOL_PATH):
        raise ValueError("Phase 25H protocol hash drift")
    source_state = cast(Mapping[str, Any], receipt["source_state"])
    dependencies = cast(Sequence[Mapping[str, Any]], source_state["dependencies"])
    verify_file_manifest(base, dependencies)
    if stable_sha256(cast(Any, list(dependencies))) != source_state["dependency_closure_sha256"]:
        raise ValueError("dependency-closure manifest fingerprint drift")
    if _package_versions() != cast(Mapping[str, Any], receipt["environment"])["packages"]:
        raise ValueError("installed package dependency drift")
    _verify_frozen_inputs(base, cast(Mapping[str, Any], receipt["frozen_inputs"]))
    if len(cast(Sequence[Any], receipt["selected_models"])) != 31:
        raise ValueError("frozen model inventory is incomplete")
    evaluation = cast(Mapping[str, Any], cast(Mapping[str, Any], protocol["split"])["evaluation"])
    return {
        "status": "PASS",
        "protocol_sha256": protocol_entry["sha256"],
        "dependency_closure_sha256": source_state["dependency_closure_sha256"],
        "dependency_count": len(dependencies),
        "selected_model_count": len(cast(Sequence[Any], receipt["selected_models"])),
        "evaluation_time_steps": evaluation["time_steps_inclusive"],
        "authorization_present": False,
        "test_partition_accessed": False,
    }


def validate_owner_authorization(path: Path, root: Path | None = None) -> dict[str, Any]:
    """Validate exact owner consent, scope, time zone, and frozen protocol binding."""
    base = project_root() if root is None else root
    receipt = _read_json(base / FREEZE_RECEIPT_PATH)
    authorization = _read_json(path)
    validate_record(authorization, "phase25h_authorization")
    if authorization["protocol_id"] != PROTOCOL_ID:
        raise PermissionError("authorization protocol identity mismatch")
    protocol_sha256 = cast(Mapping[str, Any], receipt["protocol"])["sha256"]
    if authorization["protocol_sha256"] != protocol_sha256:
        raise PermissionError("authorization protocol hash mismatch")
    if authorization["historical_test_exposure_acknowledgment"] != AUTHORIZATION_ACKNOWLEDGMENT:
        raise PermissionError("historical test-exposure acknowledgment mismatch")
    if authorization["assessment_scope"] != AUTHORIZATION_SCOPE:
        raise PermissionError("authorization scope mismatch")
    if authorization["no_retuning_acknowledgment"] != NO_RETUNING_ACKNOWLEDGMENT:
        raise PermissionError("no-retuning acknowledgment mismatch")
    timestamp = str(authorization["authorized_at"])
    parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PermissionError("authorization timestamp must be timezone aware")
    return authorization


def load_authorized_assessment_data(
    root: Path, protocol: Mapping[str, Any]
) -> tuple[CutoffDataset, PreprocessingState, npt.NDArray[np.int64]]:
    """Load and align the locked assessment population after authorization only."""
    dataset = load_cutoff_dataset(
        root,
        cutoff_inclusive=ASSESSMENT_END_INCLUSIVE,
        expected_raw_sha256=_raw_hashes(protocol),
    )
    train_rows = labeled_rows(dataset, start_inclusive=1, end_inclusive=34)
    preprocessing = fit_preprocessing(dataset.local_features, train_rows)
    registered_test = mda_b.load_partition_indices(
        "elliptic",
        "elliptic_temporal_v1",
        "test",
        test_authorized=True,
        root=root,
    )
    derived_test = labeled_rows(dataset, start_inclusive=42, end_inclusive=49)
    if not np.array_equal(dataset.global_rows[derived_test], registered_test):
        raise ValueError("authorized raw-source assessment rows disagree with immutable split")
    evaluation = cast(Mapping[str, Any], cast(Mapping[str, Any], protocol["split"])["evaluation"])
    if len(derived_test) != int(evaluation["labeled_rows"]):
        raise ValueError("authorized assessment row count drift")
    if int(dataset.labels[derived_test].sum()) != int(evaluation["positives"]):
        raise ValueError("authorized assessment positive-count drift")
    return dataset, preprocessing, derived_test


def _entry_configuration(root: Path, entry: Mapping[str, Any]) -> dict[str, Any]:
    architecture = str(entry["architecture"])
    if architecture == "histogram_gradient_boosting":
        return dict(cast(Mapping[str, Any], _load_hgb_trial(root)["candidate_configuration"]))
    source = _read_json(root / str(cast(Mapping[str, Any], entry["source_record"])["path"]))
    return dict(cast(Mapping[str, Any], cast(Mapping[str, Any], source["model"])["configuration"]))


def _build_selected_torch_model(
    root: Path,
    entry: Mapping[str, Any],
    configuration: Mapping[str, Any],
    scope: TemporalScope,
) -> nn.Module:
    architecture = str(entry["architecture"])
    if architecture == "feature_mlp":
        model: nn.Module = FeedForwardMLP(
            int(scope.features.shape[1]),
            [int(value) for value in cast(Sequence[Any], configuration["hidden_dims"])],
            dropout=float(configuration["dropout"]),
            normalization="layer_norm",
        )
    elif architecture in {"gcn", "graphsage"}:
        inputs = _prepared_inputs(scope, torch.from_numpy(scope.edge_index).long())
        model = mda_b._build_torch_model(
            architecture,
            {"models": {architecture: dict(configuration)}},
            inputs,
        )
    else:
        raise ValueError(f"unsupported neural assessment architecture: {architecture}")
    payload = torch.load(
        root / str(cast(Mapping[str, Any], entry["checkpoint"])["path"]),
        map_location="cpu",
        weights_only=True,
    )
    model.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]), strict=True)
    return model


def _evaluate_selected_model(
    *,
    root: Path,
    protocol: Mapping[str, Any],
    receipt: Mapping[str, Any],
    authorization: Mapping[str, Any],
    authorization_path: Path,
    entry: Mapping[str, Any],
    dataset: CutoffDataset,
    preprocessing: PreprocessingState,
    assessment_rows: npt.NDArray[np.int64],
    device: torch.device,
) -> tuple[dict[str, Any], dict[str, npt.NDArray[Any]]]:
    started = time.perf_counter()
    architecture = str(entry["architecture"])
    topology = str(entry["topology"])
    configuration = _entry_configuration(root, entry)
    model_hgb: ClassifierMixin | None = None
    model_torch: nn.Module | None = None
    parameter_count: int | None = None
    initial_scope = build_temporal_scope(dataset, preprocessing, cutoff_inclusive=42)
    if architecture == "histogram_gradient_boosting":
        with (root / str(cast(Mapping[str, Any], entry["checkpoint"])["path"])).open(
            "rb"
        ) as stream:
            model_hgb = cast(ClassifierMixin, pickle.load(stream))
    else:
        model_torch = _build_selected_torch_model(root, entry, configuration, initial_scope).to(
            device
        )
        model_torch.eval()
        parameter_count = sum(value.numel() for value in model_torch.parameters())

    collected_rows: list[npt.NDArray[np.int64]] = []
    collected_ids: list[npt.NDArray[np.uint64]] = []
    collected_times: list[npt.NDArray[np.int64]] = []
    collected_labels: list[npt.NDArray[np.int64]] = []
    collected_scores: list[npt.NDArray[np.float64]] = []
    seed = None if entry["seed"] is None else int(entry["seed"])
    for step in range(42, 50):
        step_rows = assessment_rows[dataset.time_step[assessment_rows] == step]
        if not len(step_rows):
            continue
        scope = build_temporal_scope(dataset, preprocessing, cutoff_inclusive=step)
        local_rows = remap_dataset_rows(scope, step_rows)
        if architecture == "histogram_gradient_boosting":
            if model_hgb is None:
                raise RuntimeError("HGB model was not restored")
            step_scores, _kind, _threshold = model_scores(
                model_hgb, scope.features[local_rows].astype(np.float64)
            )
        else:
            if model_torch is None:
                raise RuntimeError("neural model was not restored")
            if architecture == "feature_mlp":
                controlled = np.empty((2, 0), dtype=np.int64)
            else:
                controlled = topology_edges(
                    scope.edge_index,
                    cast(Any, topology),
                    seed=cast(int, seed),
                    node_time=scope.time_step,
                )
            native = torch.from_numpy(scope.features).to(device)
            edges = torch.from_numpy(controlled).long().to(device)
            with torch.no_grad():
                logits = _graph_forward(
                    model_torch,
                    cast(Any, architecture),
                    native,
                    edges,
                )
                step_scores = (
                    torch.sigmoid(logits[torch.from_numpy(local_rows).long().to(device)])
                    .float()
                    .cpu()
                    .numpy()
                    .astype(np.float64)
                )
        collected_rows.append(dataset.global_rows[step_rows].astype(np.int64))
        collected_ids.append(dataset.transaction_ids[step_rows].astype(np.uint64))
        collected_times.append(dataset.time_step[step_rows].astype(np.int64))
        collected_labels.append(dataset.labels[step_rows].astype(np.int64))
        collected_scores.append(np.asarray(step_scores, dtype=np.float64))
    global_rows = np.concatenate(collected_rows)
    order = np.argsort(global_rows, kind="stable")
    global_rows = global_rows[order]
    transaction_ids = np.concatenate(collected_ids)[order]
    time_steps = np.concatenate(collected_times)[order]
    labels = np.concatenate(collected_labels)[order]
    scores = np.concatenate(collected_scores)[order]
    if not np.array_equal(global_rows, dataset.global_rows[assessment_rows]):
        raise ValueError("assessment prediction identity order drift")
    threshold = float(entry["threshold"])
    metrics = complete_metrics(labels, scores, threshold=threshold)
    per_step = temporal_metrics(labels, scores, time_steps, threshold=threshold)
    inference_seconds = time.perf_counter() - started
    experiment_id = (
        f"phase25h-{entry['model_key']}-s"
        f"{entry['seed'] if entry['seed'] is not None else 'deterministic'}"
    )
    protocol_sha256 = cast(Mapping[str, Any], receipt["protocol"])["sha256"]
    identity_sha = hashlib.sha256(np.ascontiguousarray(transaction_ids).tobytes()).hexdigest()
    feature_fingerprint = stable_sha256(cast(Any, preprocessing.audit))
    record: dict[str, Any] = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "experiment_id": experiment_id,
        "model_key": entry["model_key"],
        "status": "SUCCEEDED",
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": protocol_sha256,
        "authorization": {
            "project_owner_identifier": authorization["project_owner_identifier"],
            "authorized_at": authorization["authorized_at"],
            "receipt_sha256": sha256_file(authorization_path),
        },
        "dataset": {
            "dataset_id": "elliptic",
            "prepared_artifact_sha256": cast(Mapping[str, Any], protocol["dataset"])[
                "prepared_artifact_sha256"
            ],
            "feature_view_fingerprint": feature_fingerprint,
        },
        "split": {
            "split_id": "elliptic_temporal_v1",
            "split_fingerprint": cast(Mapping[str, Any], protocol["split"])["manifest_fingerprint"],
            "evaluation_time_steps": [42, 49],
        },
        "checkpoint": dict(cast(Mapping[str, Any], entry["checkpoint"])),
        "model_configuration": configuration,
        "architecture": architecture,
        "topology": topology,
        "seed": entry["seed"],
        "score_kind": "positive_class_probability",
        "threshold": threshold,
        "population": {
            "evaluated_rows": len(labels),
            "positive_count": int(labels.sum()),
            "positive_prevalence": float(labels.mean()),
            "transaction_identity_sha256": identity_sha,
        },
        "metrics": metrics,
        "temporal_metrics": per_step,
        "runtime": {
            "inference_seconds": inference_seconds,
            "device": str(device),
            "parameter_count": parameter_count,
            "serialized_checkpoint_bytes": int(
                cast(Mapping[str, Any], entry["checkpoint"])["bytes"]
            ),
        },
        "artifacts": {},
        "provenance": {
            "dependency_closure_sha256": cast(Mapping[str, Any], receipt["source_state"])[
                "dependency_closure_sha256"
            ],
            "source_revision": cast(Mapping[str, Any], receipt["source_state"])["git_revision"],
            "python": platform.python_version(),
            "numpy": np.__version__,
            "torch": torch.__version__,
            "preprocessing_sha256": feature_fingerprint,
        },
        "synthetic": False,
        "test_partition_accessed": True,
        "failure_state": None,
    }
    arrays: dict[str, npt.NDArray[Any]] = {
        "global_row": global_rows,
        "transaction_id": transaction_ids,
        "time_step": time_steps.astype(np.uint8),
        "label": labels.astype(np.int8),
        "probability": scores,
    }
    return record, arrays


def _process_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if pid == os.getpid():
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


@contextmanager
def assessment_lock(output_root: Path) -> Iterator[dict[str, Any]]:
    """Acquire a verified owner lock without deleting a live process's lock."""
    output_root.mkdir(parents=True, exist_ok=True)
    lock_path = output_root / "execution.lock.json"
    host = socket.gethostname()
    if lock_path.exists():
        existing = _read_json(lock_path)
        existing_host = str(existing.get("hostname", ""))
        existing_pid = int(existing.get("pid", -1))
        if existing_host != host or _process_alive(existing_pid):
            raise RuntimeError("ACTIVE_PHASE25H_ASSESSMENT_LOCK")
        stale_path = lock_path.with_name(
            f"execution.lock.stale.{existing.get('token', uuid.uuid4().hex)}.json"
        )
        os.replace(lock_path, stale_path)
    lock = {
        "token": uuid.uuid4().hex,
        "pid": os.getpid(),
        "hostname": host,
        "created_at": datetime.now(tz=UTC).isoformat(),
    }
    descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        os.write(descriptor, (json.dumps(lock, sort_keys=True) + "\n").encode("utf-8"))
    finally:
        os.close(descriptor)
    try:
        yield lock
    finally:
        if lock_path.exists():
            current = _read_json(lock_path)
            if current.get("token") == lock["token"]:
                lock_path.unlink()


def _validate_completed_run(root: Path, run_directory: Path) -> dict[str, Any]:
    completion_path = run_directory / "completion.json"
    record_path = run_directory / "record.json"
    predictions_path = run_directory / "predictions.npz"
    if not all(path.is_file() for path in (completion_path, record_path, predictions_path)):
        raise ValueError(f"incomplete promoted run directory: {run_directory}")
    completion = _read_json(completion_path)
    if completion.get("status") != "COMMITTED":
        raise ValueError("run completion marker is not committed")
    if completion.get("record_sha256") != sha256_file(record_path):
        raise ValueError("completed run record hash drift")
    if completion.get("predictions_sha256") != sha256_file(predictions_path):
        raise ValueError("completed run prediction hash drift")
    record = _read_json(record_path)
    validate_record(record, "phase25h_assessment_run")
    prediction_entry = cast(
        Mapping[str, Any], cast(Mapping[str, Any], record["artifacts"])["predictions"]
    )
    if prediction_entry["sha256"] != completion["predictions_sha256"]:
        raise ValueError("run record and completion marker disagree")
    return record


def publish_run_transactionally(
    root: Path,
    output_root: Path,
    record: dict[str, Any],
    arrays: Mapping[str, npt.NDArray[Any]],
    *,
    failure_at: str | None = None,
) -> dict[str, Any]:
    """Stage, validate, checksum, and atomically promote one immutable run."""
    experiment_id = str(record["experiment_id"])
    final_directory = output_root / "runs" / experiment_id
    if final_directory.exists():
        existing = _validate_completed_run(root, final_directory)
        if existing["protocol_sha256"] != record["protocol_sha256"]:
            raise ValueError("completed run belongs to a different protocol")
        return existing
    staging = output_root / "staging" / f"run-{experiment_id}-{uuid.uuid4().hex}"
    staging.mkdir(parents=True, exist_ok=False)
    try:
        predictions_path = staging / "predictions.npz"
        np.savez_compressed(predictions_path, **arrays)
        if failure_at == "prediction_writing":
            raise RuntimeError("INJECTED_FAILURE:prediction_writing")
        final_prediction_path = final_directory / "predictions.npz"
        record["artifacts"] = {
            "predictions": {
                "path": final_prediction_path.relative_to(root).as_posix(),
                "sha256": sha256_file(predictions_path),
                "bytes": predictions_path.stat().st_size,
            }
        }
        validate_record(record, "phase25h_assessment_run")
        record_path = staging / "record.json"
        _write_json(record_path, record)
        completion = {
            "schema_version": "2.0.0",
            "phase": "PHASE_25H",
            "protocol_id": PROTOCOL_ID,
            "protocol_sha256": record["protocol_sha256"],
            "experiment_id": experiment_id,
            "status": "COMMITTED",
            "record_sha256": sha256_file(record_path),
            "predictions_sha256": sha256_file(predictions_path),
            "completed_at": datetime.now(tz=UTC).isoformat(),
        }
        _write_json(staging / "completion.json", completion)
        _validate_staged_run(staging)
        final_directory.parent.mkdir(parents=True, exist_ok=True)
        os.replace(staging, final_directory)
        return _validate_completed_run(root, final_directory)
    except BaseException as exc:
        _write_json(
            staging / "INCOMPLETE.json",
            {
                "status": "INCOMPLETE_NOT_PROMOTED",
                "experiment_id": experiment_id,
                "failure_type": type(exc).__name__,
                "failure_message": str(exc),
                "recorded_at": datetime.now(tz=UTC).isoformat(),
            },
        )
        raise


def _validate_staged_run(staging: Path) -> None:
    completion = _read_json(staging / "completion.json")
    if completion["record_sha256"] != sha256_file(staging / "record.json"):
        raise ValueError("staged record hash mismatch")
    if completion["predictions_sha256"] != sha256_file(staging / "predictions.npz"):
        raise ValueError("staged prediction hash mismatch")
    validate_record(_read_json(staging / "record.json"), "phase25h_assessment_run")


def recover_assessment(root: Path, output_root: Path) -> dict[str, Any]:
    """Inventory reusable completed runs while preserving incomplete staging evidence."""
    completed: list[str] = []
    runs_root = output_root / "runs"
    if runs_root.exists():
        for directory in sorted(path for path in runs_root.iterdir() if path.is_dir()):
            _validate_completed_run(root, directory)
            completed.append(directory.name)
    incomplete = (
        sorted(path.name for path in (output_root / "staging").iterdir() if path.is_dir())
        if (output_root / "staging").exists()
        else []
    )
    return {"completed_runs": completed, "incomplete_staging": incomplete}


def _aggregate_payloads(
    records: Sequence[Mapping[str, Any]],
    *,
    protocol_sha256: str,
    synthetic: bool,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    temporal_payload = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": protocol_sha256,
        "evidence_kind": "PER_RUN_NATIVE_TIME_STEP_METRICS",
        "runs": [
            {
                "experiment_id": record["experiment_id"],
                "model_key": record["model_key"],
                "seed": record["seed"],
                "threshold": record["threshold"],
                "steps": record["temporal_metrics"],
            }
            for record in records
        ],
        "pooled_ap_is_mean_of_step_ap": False,
        "synthetic": synthetic,
        "test_partition_accessed": not synthetic,
    }
    comparisons = [
        paired_comparison(
            records,
            comparison_id="H1_GCN_REAL_VS_NO_EDGE",
            left_model_key="gcn_real",
            right_model_key="gcn_no_edge",
        ),
        paired_comparison(
            records,
            comparison_id="H2_GCN_REAL_VS_SHUFFLED",
            left_model_key="gcn_real",
            right_model_key="gcn_shuffled",
        ),
        paired_comparison(
            records,
            comparison_id="H3_GRAPHSAGE_REAL_VS_NO_EDGE",
            left_model_key="graphsage_real",
            right_model_key="graphsage_no_edge",
        ),
        paired_comparison(
            records,
            comparison_id="SUPPORT_GRAPHSAGE_REAL_VS_FEATURE_MLP",
            left_model_key="graphsage_real",
            right_model_key="feature_mlp_none",
        ),
    ]
    paired_payload = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": protocol_sha256,
        "comparisons": comparisons,
        "independent_dataset_replications": 1,
        "synthetic": synthetic,
        "test_partition_accessed": not synthetic,
    }
    by_id = {str(value["comparison_id"]): value for value in comparisons}
    h4 = temporal_ranking_disposition(records)
    summary = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": protocol_sha256,
        "status": (
            "COMPLETED_SYNTHETIC_REHEARSAL"
            if synthetic
            else "COMPLETED_FROZEN_RETROSPECTIVE_ASSESSMENT"
        ),
        "run_count": len(records),
        "aggregates": aggregate_run_metrics(records),
        "hypotheses": {
            "H1": {
                "status": disposition_for_comparison(
                    by_id["H1_GCN_REAL_VS_NO_EDGE"], development_direction="NEGATIVE"
                ),
                "evidence": by_id["H1_GCN_REAL_VS_NO_EDGE"],
            },
            "H2": {
                "status": disposition_for_comparison(
                    by_id["H2_GCN_REAL_VS_SHUFFLED"], development_direction="POSITIVE"
                ),
                "evidence": by_id["H2_GCN_REAL_VS_SHUFFLED"],
            },
            "H3": {
                "status": disposition_for_comparison(
                    by_id["H3_GRAPHSAGE_REAL_VS_NO_EDGE"],
                    development_direction="NEGATIVE",
                ),
                "evidence": by_id["H3_GRAPHSAGE_REAL_VS_NO_EDGE"],
            },
            "H4": {"status": h4["status"], "evidence": h4},
        },
        "historical_test_exposure": True,
        "synthetic": synthetic,
        "test_partition_accessed": not synthetic,
        "generated_at": datetime.now(tz=UTC).isoformat(),
    }
    validate_record(temporal_payload, "phase25h_temporal_metrics")
    validate_record(paired_payload, "phase25h_paired_comparisons")
    validate_record(summary, "phase25h_summary")
    return temporal_payload, paired_payload, summary


def publish_aggregates_transactionally(
    root: Path,
    output_root: Path,
    records: Sequence[Mapping[str, Any]],
    *,
    protocol_sha256: str,
    authorization_receipt_sha256: str,
    synthetic: bool,
    recovery_count: int,
    failure_at: str | None = None,
) -> dict[str, Any]:
    """Validate and atomically promote the complete aggregate evidence package."""
    final_directory = output_root / "final"
    if final_directory.exists():
        manifest = _read_json(final_directory / "execution_manifest.json")
        validate_record(manifest, "phase25h_execution_manifest")
        for entry in cast(Mapping[str, Mapping[str, Any]], manifest["aggregate_outputs"]).values():
            if sha256_file(root / str(entry["path"])) != entry["sha256"]:
                raise ValueError("aggregate output hash drift")
        return manifest
    temporal_payload, paired_payload, summary = _aggregate_payloads(
        records, protocol_sha256=protocol_sha256, synthetic=synthetic
    )
    if failure_at == "temporal_aggregation":
        raise RuntimeError("INJECTED_FAILURE:temporal_aggregation")
    staging = output_root / "staging" / f"aggregate-{uuid.uuid4().hex}"
    staging.mkdir(parents=True, exist_ok=False)
    try:
        _write_json(staging / "temporal_metrics.json", temporal_payload)
        if failure_at == "paired_comparison_generation":
            raise RuntimeError("INJECTED_FAILURE:paired_comparison_generation")
        _write_json(staging / "paired_comparisons.json", paired_payload)
        _write_json(staging / "summary.json", summary)
        aggregate_outputs: dict[str, Any] = {}
        for name in ("temporal_metrics.json", "paired_comparisons.json", "summary.json"):
            path = staging / name
            aggregate_outputs[name] = {
                "path": (final_directory / name).relative_to(root).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
        completed_runs: list[dict[str, Any]] = []
        for record in records:
            directory = output_root / "runs" / str(record["experiment_id"])
            completed_runs.append(
                {
                    "experiment_id": record["experiment_id"],
                    "record_sha256": sha256_file(directory / "record.json"),
                    "predictions_sha256": sha256_file(directory / "predictions.npz"),
                    "completion_sha256": sha256_file(directory / "completion.json"),
                }
            )
        incomplete = recover_assessment(root, output_root)["incomplete_staging"]
        manifest = {
            "schema_version": "2.0.0",
            "phase": "PHASE_25H",
            "protocol_id": PROTOCOL_ID,
            "protocol_sha256": protocol_sha256,
            "status": "COMMITTED",
            "authorization_receipt_sha256": authorization_receipt_sha256,
            "completed_runs": completed_runs,
            "aggregate_outputs": aggregate_outputs,
            "staging_directories_ignored": incomplete,
            "recovery_count": recovery_count,
            "synthetic": synthetic,
            "test_partition_accessed": not synthetic,
            "completed_at": datetime.now(tz=UTC).isoformat(),
        }
        validate_record(manifest, "phase25h_execution_manifest")
        if failure_at == "final_manifest_writing":
            raise RuntimeError("INJECTED_FAILURE:final_manifest_writing")
        _write_json(staging / "execution_manifest.json", manifest)
        final_directory.parent.mkdir(parents=True, exist_ok=True)
        os.replace(staging, final_directory)
        return _read_json(final_directory / "execution_manifest.json")
    except BaseException as exc:
        _write_json(
            staging / "INCOMPLETE.json",
            {
                "status": "INCOMPLETE_NOT_PROMOTED",
                "failure_type": type(exc).__name__,
                "failure_message": str(exc),
                "recorded_at": datetime.now(tz=UTC).isoformat(),
            },
        )
        raise


def run_final_assessment(
    authorization_path: Path,
    *,
    root: Path | None = None,
    device_name: str = "cuda:0",
    protected_loader: Callable[
        [Path, Mapping[str, Any]],
        tuple[CutoffDataset, PreprocessingState, npt.NDArray[np.int64]],
    ] = load_authorized_assessment_data,
) -> dict[str, Any]:
    """Execute or safely resume the exact frozen matrix after explicit authorization."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    freeze = validate_freeze_receipt(base)
    authorization = validate_owner_authorization(authorization_path, base)
    receipt = _read_json(base / FREEZE_RECEIPT_PATH)
    # All checks above intentionally precede the first protected-loader call.
    dataset, preprocessing, assessment_rows = protected_loader(base, protocol)
    device = torch.device(device_name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    output_root = base / ASSESSMENT_ROOT
    with assessment_lock(output_root):
        recovery = recover_assessment(base, output_root)
        records: list[dict[str, Any]] = []
        completed = set(cast(Sequence[str], recovery["completed_runs"]))
        for entry in cast(Sequence[Mapping[str, Any]], receipt["selected_models"]):
            experiment_id = (
                f"phase25h-{entry['model_key']}-s"
                f"{entry['seed'] if entry['seed'] is not None else 'deterministic'}"
            )
            if experiment_id in completed:
                records.append(_validate_completed_run(base, output_root / "runs" / experiment_id))
                continue
            record, arrays = _evaluate_selected_model(
                root=base,
                protocol=protocol,
                receipt=receipt,
                authorization=authorization,
                authorization_path=authorization_path,
                entry=entry,
                dataset=dataset,
                preprocessing=preprocessing,
                assessment_rows=assessment_rows,
                device=device,
            )
            records.append(publish_run_transactionally(base, output_root, record, arrays))
        manifest = publish_aggregates_transactionally(
            base,
            output_root,
            records,
            protocol_sha256=str(freeze["protocol_sha256"]),
            authorization_receipt_sha256=sha256_file(authorization_path),
            synthetic=False,
            recovery_count=len(completed),
        )
    return manifest


def _synthetic_record(
    *,
    root: Path,
    checkpoint: Mapping[str, Any],
    protocol_sha256: str,
    model_key: str,
    architecture: str,
    topology: str,
    seed: int | None,
    quality: float,
) -> tuple[dict[str, Any], dict[str, npt.NDArray[Any]]]:
    labels = np.asarray([0, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1], dtype=np.int64)
    time_steps = np.asarray([42, 42, 42, 42, 43, 43, 44, 44, 45, 45, 45, 45], dtype=np.int64)
    generator = np.random.default_rng(25025 if seed is None else seed)
    signal = (labels * 2 - 1).astype(np.float64) * quality
    scores = np.clip(0.5 + signal + generator.normal(0.0, 0.28, len(labels)), 0.001, 0.999)
    threshold = 0.5
    metrics = complete_metrics(labels, scores, threshold=threshold)
    steps = temporal_metrics(labels, scores, time_steps, threshold=threshold)
    suffix = "deterministic" if seed is None else str(seed)
    experiment_id = f"phase25h-synthetic-{model_key}-s{suffix}"
    identifiers = np.arange(10_000, 10_000 + len(labels), dtype=np.uint64)
    fingerprint = "1" * 64
    record: dict[str, Any] = {
        "schema_version": "2.0.0",
        "phase": "PHASE_25H",
        "experiment_id": experiment_id,
        "model_key": model_key,
        "status": "SUCCEEDED",
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": protocol_sha256,
        "authorization": {
            "project_owner_identifier": "SYNTHETIC_FIXTURE_NO_OWNER_AUTHORIZATION",
            "authorized_at": "2026-01-01T00:00:00+00:00",
            "receipt_sha256": "2" * 64,
        },
        "dataset": {
            "dataset_id": "elliptic",
            "prepared_artifact_sha256": "3" * 64,
            "feature_view_fingerprint": "4" * 64,
        },
        "split": {
            "split_id": "elliptic_temporal_v1",
            "split_fingerprint": "5" * 64,
            "evaluation_time_steps": [42, 49],
        },
        "checkpoint": dict(checkpoint),
        "model_configuration": {"synthetic_fixture": True, "quality": quality},
        "architecture": architecture,
        "topology": topology,
        "seed": seed,
        "score_kind": "positive_class_probability",
        "threshold": threshold,
        "population": {
            "evaluated_rows": len(labels),
            "positive_count": int(labels.sum()),
            "positive_prevalence": float(labels.mean()),
            "transaction_identity_sha256": hashlib.sha256(
                np.ascontiguousarray(identifiers).tobytes()
            ).hexdigest(),
        },
        "metrics": metrics,
        "temporal_metrics": steps,
        "runtime": {
            "inference_seconds": 0.0,
            "device": "cpu-synthetic",
            "parameter_count": None if architecture == "histogram_gradient_boosting" else 1,
            "serialized_checkpoint_bytes": int(checkpoint["bytes"]),
        },
        "artifacts": {},
        "provenance": {
            "dependency_closure_sha256": fingerprint,
            "source_revision": "SYNTHETIC_FIXTURE",
            "python": platform.python_version(),
            "numpy": np.__version__,
            "torch": torch.__version__,
            "preprocessing_sha256": "6" * 64,
        },
        "synthetic": True,
        "test_partition_accessed": False,
        "failure_state": None,
    }
    arrays: dict[str, npt.NDArray[Any]] = {
        "global_row": np.arange(len(labels), dtype=np.int64),
        "transaction_id": identifiers,
        "time_step": time_steps.astype(np.uint8),
        "label": labels.astype(np.int8),
        "probability": scores.astype(np.float64),
    }
    return record, arrays


def run_synthetic_rehearsal(
    root: Path | None = None,
    *,
    output_relative: Path = Path("artifacts/phase25h/synthetic_rehearsal"),
    failure_at: str | None = None,
) -> dict[str, Any]:
    """Exercise every assessment branch and failure boundary without real test evidence."""
    base = project_root() if root is None else root
    protocol_sha256 = (
        sha256_file(base / PROTOCOL_PATH) if (base / PROTOCOL_PATH).is_file() else "0" * 64
    )
    output_root = base / output_relative
    checkpoint_path = output_root / "fixture_inputs" / "synthetic_checkpoint.bin"
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    if not checkpoint_path.exists():
        checkpoint_path.write_bytes(b"PHASE25H_SYNTHETIC_CHECKPOINT_NOT_A_REAL_MODEL\n")
    checkpoint = _file_entry(checkpoint_path, base)
    if failure_at == "model_loading":
        raise RuntimeError("INJECTED_FAILURE:model_loading")
    matrix: list[tuple[str, str, str, int | None, float]] = [
        ("histogram_gradient_boosting_none", "histogram_gradient_boosting", "none", None, 0.46)
    ]
    for synthetic_seed in (13, 29):
        matrix.extend(
            [
                ("feature_mlp_none", "feature_mlp", "none", synthetic_seed, 0.37),
                ("gcn_real", "gcn", "real", synthetic_seed, 0.28),
                ("gcn_no_edge", "gcn", "no_edge", synthetic_seed, 0.42),
                ("gcn_shuffled", "gcn", "shuffled", synthetic_seed, 0.12),
                ("graphsage_real", "graphsage", "real", synthetic_seed, 0.25),
                ("graphsage_no_edge", "graphsage", "no_edge", synthetic_seed, 0.39),
            ]
        )
    if failure_at == "inference":
        raise RuntimeError("INJECTED_FAILURE:inference")
    with assessment_lock(output_root):
        recovery = recover_assessment(base, output_root)
        completed = set(cast(Sequence[str], recovery["completed_runs"]))
        records: list[dict[str, Any]] = []
        for index, (model_key, architecture, topology, seed, quality) in enumerate(matrix):
            record, arrays = _synthetic_record(
                root=base,
                checkpoint=checkpoint,
                protocol_sha256=protocol_sha256,
                model_key=model_key,
                architecture=architecture,
                topology=topology,
                seed=seed,
                quality=quality,
            )
            if failure_at == "metric_generation" and index == 0:
                raise RuntimeError("INJECTED_FAILURE:metric_generation")
            if record["experiment_id"] in completed:
                records.append(
                    _validate_completed_run(
                        base, output_root / "runs" / str(record["experiment_id"])
                    )
                )
            else:
                records.append(
                    publish_run_transactionally(
                        base,
                        output_root,
                        record,
                        arrays,
                        failure_at=(
                            "prediction_writing"
                            if failure_at == "prediction_writing" and index == 0
                            else None
                        ),
                    )
                )
        manifest = publish_aggregates_transactionally(
            base,
            output_root,
            records,
            protocol_sha256=protocol_sha256,
            authorization_receipt_sha256="2" * 64,
            synthetic=True,
            recovery_count=len(completed),
            failure_at=failure_at,
        )
    return manifest
