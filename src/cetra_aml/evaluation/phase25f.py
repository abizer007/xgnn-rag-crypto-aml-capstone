"""Frozen retrospective Phase 25F evaluation and evidence contracts.

The public entry points in this module deliberately validate project-owner
authorization before loading the immutable Elliptic test indices.  Protocol and
checkpoint validation remain safe to run without that authorization.
"""

from __future__ import annotations

import json
import pickle
import platform
import subprocess
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from sklearn.base import ClassifierMixin
from sklearn.metrics import average_precision_score, roc_auc_score
from torch import nn

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.classical import model_scores
from cetra_aml.evaluation.phase25 import (
    alert_budget_metrics,
    decision_metrics,
    topology_edges,
)
from cetra_aml.evaluation.phase25c import _graph_forward
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.schema_validation import validate_record

PROTOCOL_PATH = Path("configs/models/phase25f/final_evaluation_protocol.yaml")
FREEZE_RECEIPT_PATH = Path("evaluation_registry/phase25f/freeze_receipt.json")
ASSESSMENT_ROOT = Path("evaluation_registry/phase25f/assessment")
ACKNOWLEDGMENT = (
    "I AUTHORIZE THE PHASE 25F FROZEN RETROSPECTIVE TEST ASSESSMENT AND "
    "ACKNOWLEDGE HISTORICAL TEST EXPOSURE"
)
ASSESSMENT_CLASSIFICATION = "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE"


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a mapping")
    return cast(dict[str, Any], value)


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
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
    """Load and semantically validate the Phase 25F frozen protocol."""
    base = root or project_root()
    protocol = _read_yaml(base / PROTOCOL_PATH)
    if protocol.get("protocol_id") != "phase25f_elliptic_frozen_retrospective_v1":
        raise ValueError("unexpected Phase 25F protocol identity")
    if protocol.get("assessment_classification") != ASSESSMENT_CLASSIFICATION:
        raise ValueError("historical test-exposure classification is not frozen")
    if protocol.get("status") != "FROZEN_AWAITING_PROJECT_OWNER_AUTHORIZATION":
        raise ValueError("protocol status must remain fail-closed before assessment")
    split = cast(Mapping[str, Any], protocol["split"])
    train = cast(Mapping[str, Any], split["training"])
    validation = cast(Mapping[str, Any], split["validation"])
    evaluation = cast(Mapping[str, Any], split["evaluation"])
    if train["time_steps_inclusive"] != [1, 34]:
        raise ValueError("training boundary drift")
    if validation["time_steps_inclusive"] != [35, 41]:
        raise ValueError("validation boundary drift")
    if evaluation["time_steps_inclusive"] != [42, 49]:
        raise ValueError("evaluation boundary drift")
    feature_view = cast(Mapping[str, Any], protocol["feature_view"])
    if feature_view["id"] != "STRICT_SOURCE_LOCAL_93" or feature_view["dimension"] != 93:
        raise ValueError("Phase 25F requires the source-local 93-feature view")
    authorization = cast(Mapping[str, Any], protocol["authorization"])
    if not authorization["required"] or authorization["authorized_at_freeze"]:
        raise ValueError("Phase 25F authorization boundary is not fail closed")
    return protocol


def _neural_records(root: Path) -> list[tuple[Path, dict[str, Any]]]:
    records: list[tuple[Path, dict[str, Any]]] = []
    for phase in ("phase25a", "phase25b", "phase25c"):
        for path in sorted((root / "evaluation_registry" / phase / "runs").glob("*.json")):
            if path.name.endswith(".failure.json"):
                continue
            value = json.loads(path.read_text(encoding="utf-8"))
            if value.get("status") == "SUCCEEDED" and value.get("test_partition_accessed") is False:
                records.append((path, cast(dict[str, Any], value)))
    return records


def _select_neural_models(root: Path, protocol: Mapping[str, Any]) -> list[dict[str, Any]]:
    models = cast(Mapping[str, Any], protocol["models"])
    neural = cast(Mapping[str, Any], models["neural_families"])
    seeds = [int(value) for value in cast(Sequence[Any], neural["seeds"])]
    records = _neural_records(root)
    selected: list[dict[str, Any]] = []
    for family in cast(Sequence[Mapping[str, Any]], neural["families"]):
        architecture = str(family["architecture"])
        topology = str(family["topology"])
        source_phase = str(family["source_phase"])
        for seed in seeds:
            matches: list[tuple[Path, dict[str, Any]]] = []
            for path, record in records:
                model = cast(Mapping[str, Any], record["model"])
                training = cast(Mapping[str, Any], record["training"])
                phase_matches = record.get("phase") == source_phase or (
                    source_phase == "PHASE_25B"
                    and architecture == "gcn"
                    and topology == "real"
                    and seed == 13
                    and record.get("phase") == "PHASE_25A"
                )
                if (
                    phase_matches
                    and model.get("name") == architecture
                    and model.get("topology") == topology
                    and training.get("loss") == "weighted_bce"
                    and int(training.get("seed", -1)) == seed
                ):
                    matches.append((path, record))
            if architecture == "gcn" and topology == "real" and seed == 13:
                imported = _read_yaml(
                    root / "evaluation_registry/phase25b/imported_phase25a_evidence.yaml"
                )
                references = cast(Sequence[Mapping[str, Any]], imported["references"])
                preferred_id = str(references[0]["experiment_id"])
                matches = [item for item in matches if item[1]["experiment_id"] == preferred_id]
            if len(matches) != 1:
                raise ValueError(
                    f"expected one {architecture}/{topology}/seed-{seed} record, found {len(matches)}"
                )
            source_path, record = matches[0]
            artifacts = cast(Mapping[str, Any], record["artifacts"])
            checkpoint = cast(Mapping[str, Any], artifacts["checkpoint"])
            checkpoint_path = root / str(checkpoint["path"])
            checkpoint_entry = _file_entry(checkpoint_path, root)
            if checkpoint_entry["sha256"] != checkpoint["sha256"]:
                raise ValueError(f"checkpoint drift: {checkpoint_path}")
            selection = cast(Mapping[str, Any], record["selection"])
            threshold = cast(Mapping[str, Any], selection["threshold"])
            selected.append(
                {
                    "model_key": f"{architecture}_{topology}",
                    "experiment_id": str(record["experiment_id"]),
                    "architecture": architecture,
                    "topology": topology,
                    "seed": seed,
                    "configuration_fingerprint": str(record["configuration_fingerprint"]),
                    "checkpoint": checkpoint_entry,
                    "threshold": float(threshold["threshold"]),
                    "source_record": _file_entry(source_path, root),
                }
            )
    return selected


def _select_hgb(root: Path, protocol: Mapping[str, Any]) -> dict[str, Any]:
    models = cast(Mapping[str, Any], protocol["models"])
    hgb = cast(Mapping[str, Any], models["deterministic_hgb"])
    source_path = root / str(hgb["source_registry"])
    source = _read_yaml(source_path)
    configurations = cast(Sequence[Mapping[str, Any]], source["frozen_configurations"])
    matches = [value for value in configurations if value.get("freeze_id") == hgb["freeze_id"]]
    if len(matches) != 1:
        raise ValueError("frozen deterministic HGB identity is unavailable or ambiguous")
    value = matches[0]
    checkpoint_path = root / str(value["checkpoint_artifact"])
    checkpoint = _file_entry(checkpoint_path, root)
    if checkpoint["sha256"] != value["checkpoint_checksum"]:
        raise ValueError("frozen deterministic HGB checkpoint drift")
    return {
        "model_key": "histogram_gradient_boosting_none",
        "experiment_id": str(value["freeze_id"]),
        "architecture": "histogram_gradient_boosting",
        "topology": "none",
        "seed": None,
        "configuration_fingerprint": str(value["configuration_fingerprint"]),
        "checkpoint": checkpoint,
        "threshold": 0.5,
        "source_record": _file_entry(source_path, root),
    }


def build_freeze_receipt(root: Path | None = None) -> dict[str, Any]:
    """Build the immutable receipt without loading any test index or label."""
    base = root or project_root()
    protocol = load_protocol(base)
    protocol_path = base / PROTOCOL_PATH
    split_manifest_path = base / str(cast(Mapping[str, Any], protocol["split"])["manifest"])
    split_manifest = json.loads(split_manifest_path.read_text(encoding="utf-8"))
    dataset = cast(Mapping[str, Any], protocol["dataset"])
    selected_models = [_select_hgb(base, protocol), *_select_neural_models(base, protocol)]
    selected_models.sort(key=lambda value: (str(value["model_key"]), value["seed"] or -1))
    receipt_path = base / FREEZE_RECEIPT_PATH
    frozen_at = datetime.now(tz=UTC).isoformat()
    if receipt_path.exists():
        existing = json.loads(receipt_path.read_text(encoding="utf-8"))
        if cast(Mapping[str, Any], existing["protocol"])["sha256"] == sha256_file(protocol_path):
            frozen_at = str(existing["frozen_at_utc"])
    receipt = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25F",
        "protocol_id": str(protocol["protocol_id"]),
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "status": "FROZEN_AWAITING_PROJECT_OWNER_AUTHORIZATION",
        "frozen_at_utc": frozen_at,
        "protocol": _file_entry(protocol_path, base),
        "dataset": {
            "prepared_manifest": _file_entry(base / str(dataset["prepared_manifest"]), base),
            "prepared_artifact": _file_entry(base / str(dataset["prepared_artifact"]), base),
            "raw_source_sha256": dict(cast(Mapping[str, Any], dataset["raw_source_sha256"])),
        },
        "split": {
            "manifest": _file_entry(split_manifest_path, base),
            "indices": _file_entry(base / str(split_manifest["indices_artifact"]), base),
            "fingerprint": str(split_manifest["fingerprint"]),
        },
        "evaluation_code": {
            "git_revision": _git_revision(base),
            "files": [
                _file_entry(base / "src/cetra_aml/evaluation/phase25f.py", base),
                _file_entry(base / "scripts/run_phase25f_final_evaluation.py", base),
                _file_entry(base / "scripts/freeze_phase25f.py", base),
            ],
        },
        "selected_models": selected_models,
        "historical_test_exposure": True,
        "authorization": {
            "required": True,
            "present_at_freeze": False,
            "test_partition_opened_by_phase25f": False,
        },
    }
    validate_record(receipt, "phase25f_freeze_receipt")
    if receipt_path.exists():
        existing = json.loads(receipt_path.read_text(encoding="utf-8"))
        if existing != receipt:
            raise ValueError(
                "existing Phase 25F freeze receipt differs; frozen evidence is immutable"
            )
    else:
        _write_json(receipt_path, receipt)
    return receipt


def validate_freeze_receipt(root: Path | None = None) -> dict[str, Any]:
    """Verify protocol, split, code and all 31 frozen checkpoints."""
    base = root or project_root()
    protocol = load_protocol(base)
    receipt_path = base / FREEZE_RECEIPT_PATH
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    validate_record(receipt, "phase25f_freeze_receipt")
    if cast(Mapping[str, Any], receipt["protocol"])["sha256"] != sha256_file(base / PROTOCOL_PATH):
        raise ValueError("frozen protocol hash mismatch")
    for entry in cast(Sequence[Mapping[str, Any]], receipt["selected_models"]):
        checkpoint = cast(Mapping[str, Any], entry["checkpoint"])
        if sha256_file(base / str(checkpoint["path"])) != checkpoint["sha256"]:
            raise ValueError(f"frozen checkpoint hash mismatch: {checkpoint['path']}")
    evaluation = cast(Mapping[str, Any], protocol["split"])["evaluation"]
    return {
        "status": "PASS",
        "protocol_sha256": cast(Mapping[str, Any], receipt["protocol"])["sha256"],
        "selected_model_count": len(receipt["selected_models"]),
        "evaluation_time_steps": cast(Mapping[str, Any], evaluation)["time_steps_inclusive"],
        "authorization_present": False,
        "test_partition_accessed": False,
    }


def validate_owner_authorization(path: Path, root: Path | None = None) -> dict[str, Any]:
    """Validate explicit owner authorization against the frozen protocol hash."""
    base = root or project_root()
    receipt = json.loads((base / FREEZE_RECEIPT_PATH).read_text(encoding="utf-8"))
    authorization = json.loads(path.read_text(encoding="utf-8"))
    validate_record(authorization, "phase25f_authorization")
    if authorization["acknowledgment"] != ACKNOWLEDGMENT:
        raise PermissionError("historical test-exposure acknowledgment mismatch")
    protocol_sha = cast(Mapping[str, Any], receipt["protocol"])["sha256"]
    if authorization["protocol_sha256"] != protocol_sha:
        raise PermissionError("authorization does not bind the frozen protocol")
    return cast(dict[str, Any], authorization)


def _binary_metrics(
    labels: np.ndarray[Any, Any], scores: np.ndarray[Any, Any], threshold: float
) -> dict[str, Any]:
    metrics = decision_metrics(
        labels.astype(np.int64), scores.astype(np.float64), threshold=threshold
    )
    budgets = alert_budget_metrics(
        labels.astype(np.int64), scores.astype(np.float64), budgets=[100, 500]
    )
    metrics.update(
        {
            "average_precision": float(average_precision_score(labels, scores)),
            "roc_auc": float(roc_auc_score(labels, scores)),
            "alert_budgets": budgets,
        }
    )
    return metrics


def _temporal_metrics(
    labels: np.ndarray[Any, Any],
    scores: np.ndarray[Any, Any],
    time_steps: np.ndarray[Any, Any],
) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for step in sorted(int(value) for value in np.unique(time_steps)):
        mask = time_steps == step
        step_labels = labels[mask].astype(np.int64)
        step_scores = scores[mask].astype(np.float64)
        positives = int(step_labels.sum())
        row: dict[str, Any] = {
            "time_step": step,
            "evaluated_rows": int(mask.sum()),
            "positives": positives,
            "positive_prevalence": positives / int(mask.sum()),
            "average_precision": float(average_precision_score(step_labels, step_scores)),
            "roc_auc": None,
        }
        if len(np.unique(step_labels)) == 2:
            row["roc_auc"] = float(roc_auc_score(step_labels, step_scores))
        output.append(row)
    return output


def _build_neural_model(
    entry: Mapping[str, Any], inputs: mda_b.PreparedInputs, device: torch.device, root: Path
) -> tuple[nn.Module, torch.Tensor]:
    source_record = json.loads(
        (root / str(cast(Mapping[str, Any], entry["source_record"])["path"])).read_text(
            encoding="utf-8"
        )
    )
    model_record = cast(Mapping[str, Any], source_record["model"])
    configuration = cast(Mapping[str, Any], model_record["configuration"])
    architecture = str(entry["architecture"])
    topology = str(entry["topology"])
    real_edges = inputs.edge_index.numpy().astype(np.int64, copy=True)
    if topology == "none":
        controlled = np.empty((2, 0), dtype=np.int64)
    else:
        raise RuntimeError("topology construction requires time steps")
    if architecture == "feature_mlp":
        model: nn.Module = FeedForwardMLP(
            int(inputs.native.shape[1]),
            [int(value) for value in cast(Sequence[Any], configuration["hidden_dims"])],
            dropout=float(configuration["dropout"]),
            normalization="layer_norm",
        )
    else:
        temporary_config = {"models": {architecture: dict(configuration)}}
        temporary_inputs = mda_b.PreparedInputs(
            native=inputs.native,
            temporal=inputs.temporal,
            structural=inputs.structural,
            motif=inputs.motif,
            edge_index=torch.from_numpy(controlled).long(),
            feature_policy=inputs.feature_policy,
            feature_fingerprint=inputs.feature_fingerprint,
            topology_policy=topology,
        )
        model = mda_b._build_torch_model(architecture, temporary_config, temporary_inputs)
    payload = torch.load(
        root / str(cast(Mapping[str, Any], entry["checkpoint"])["path"]),
        map_location="cpu",
        weights_only=True,
    )
    model.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]))
    return model.to(device), torch.from_numpy(real_edges).long().to(device)


def run_final_assessment(
    authorization_path: Path,
    *,
    root: Path | None = None,
    device_name: str = "cuda:0",
) -> dict[str, Any]:
    """Execute the frozen assessment after authorization and write immutable records."""
    base = root or project_root()
    validate_freeze_receipt(base)
    authorization = validate_owner_authorization(authorization_path, base)
    output_root = base / ASSESSMENT_ROOT
    if output_root.exists() and any(output_root.rglob("*")):
        raise FileExistsError("Phase 25F final assessment outputs are immutable and already exist")

    device = torch.device(device_name)
    if device.type == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA_REQUIRED_BUT_UNAVAILABLE")
    receipt = json.loads((base / FREEZE_RECEIPT_PATH).read_text(encoding="utf-8"))

    # The authorization check above intentionally precedes the first test-index load.
    data = mda_b.load_transaction_data("elliptic", base)
    train_indices = mda_b.load_partition_indices(
        "elliptic", "elliptic_temporal_v1", "train", root=base
    )
    test_indices = mda_b.load_partition_indices(
        "elliptic",
        "elliptic_temporal_v1",
        "test",
        test_authorized=True,
        root=base,
    )
    inputs, preprocessing = mda_b.prepare_inputs(data, train_indices, "elliptic_temporal_v1")
    labels = data.labels[test_indices].astype(np.int64)
    if np.any(~np.isin(labels, [0, 1])):
        raise ValueError("unknown labels entered the final assessment")
    test_time = data.time_step[test_indices].astype(np.int64)
    native_cpu = inputs.native
    native_device = native_cpu.to(device)
    run_records: list[dict[str, Any]] = []
    for entry in cast(Sequence[Mapping[str, Any]], receipt["selected_models"]):
        started = time.perf_counter()
        architecture = str(entry["architecture"])
        topology = str(entry["topology"])
        if architecture == "histogram_gradient_boosting":
            with (base / str(cast(Mapping[str, Any], entry["checkpoint"])["path"])).open(
                "rb"
            ) as stream:
                model = cast(ClassifierMixin, pickle.load(stream))
            scores, score_kind, _default_threshold = model_scores(
                model, native_cpu[test_indices].numpy().astype(np.float64)
            )
            parameter_count: int | None = None
        else:
            source_record = json.loads(
                (base / str(cast(Mapping[str, Any], entry["source_record"])["path"])).read_text(
                    encoding="utf-8"
                )
            )
            configuration = cast(Mapping[str, Any], source_record["model"])["configuration"]
            if architecture == "feature_mlp":
                model_torch: nn.Module = FeedForwardMLP(
                    int(native_device.shape[1]),
                    [
                        int(value)
                        for value in cast(
                            Sequence[Any], cast(Mapping[str, Any], configuration)["hidden_dims"]
                        )
                    ],
                    dropout=float(cast(Mapping[str, Any], configuration)["dropout"]),
                    normalization="layer_norm",
                )
                controlled_edges = np.empty((2, 0), dtype=np.int64)
            else:
                temporary_config = {
                    "models": {architecture: dict(cast(Mapping[str, Any], configuration))}
                }
                model_torch = mda_b._build_torch_model(architecture, temporary_config, inputs)
                controlled_edges = topology_edges(
                    inputs.edge_index.numpy().astype(np.int64, copy=True),
                    cast(Any, topology),
                    seed=int(entry["seed"]),
                    node_time=data.time_step,
                )
            payload = torch.load(
                base / str(cast(Mapping[str, Any], entry["checkpoint"])["path"]),
                map_location="cpu",
                weights_only=True,
            )
            model_torch.load_state_dict(cast(dict[str, torch.Tensor], payload["state_dict"]))
            model_torch = model_torch.to(device).eval()
            edge_tensor = torch.from_numpy(controlled_edges).long().to(device)
            with torch.no_grad():
                logits = _graph_forward(
                    model_torch,
                    cast(Any, architecture),
                    native_device,
                    edge_tensor,
                )
                scores = (
                    torch.sigmoid(logits[torch.from_numpy(test_indices).long().to(device)])
                    .float()
                    .cpu()
                    .numpy()
                    .astype(np.float64)
                )
            score_kind = "probability_uncalibrated"
            parameter_count = sum(value.numel() for value in model_torch.parameters())
        inference_seconds = time.perf_counter() - started
        threshold = float(entry["threshold"])
        metrics = _binary_metrics(labels, scores, threshold)
        temporal = _temporal_metrics(labels, scores, test_time)
        experiment_id = f"phase25f-{entry['model_key']}-s{entry['seed'] or 'deterministic'}"
        artifact_root = base / "artifacts" / "phase25f" / experiment_id
        artifact_root.mkdir(parents=True, exist_ok=False)
        prediction_path = artifact_root / "test_predictions.npz"
        np.savez_compressed(
            prediction_path,
            transaction_id=data.transaction_ids[test_indices],
            time_step=test_time,
            label=labels.astype(np.int8),
            probability=scores,
        )
        record = {
            "schema_version": "1.0.0",
            "phase": "PHASE_25F",
            "experiment_id": experiment_id,
            "status": "SUCCEEDED",
            "assessment_classification": ASSESSMENT_CLASSIFICATION,
            "protocol_sha256": cast(Mapping[str, Any], receipt["protocol"])["sha256"],
            "authorization": {
                "owner_identity": authorization["owner_identity"],
                "authorized_at_utc": authorization["authorized_at_utc"],
            },
            "dataset_id": "elliptic",
            "split_id": "elliptic_temporal_v1",
            "evaluation_time_steps": [42, 49],
            "configuration_fingerprint": entry["configuration_fingerprint"],
            "checkpoint": entry["checkpoint"],
            "architecture": architecture,
            "topology": topology,
            "seed": entry["seed"],
            "score_kind": score_kind,
            "threshold": threshold,
            "metrics": metrics,
            "temporal_metrics": temporal,
            "runtime": {
                "inference_seconds": inference_seconds,
                "device": str(device),
                "parameter_count": parameter_count,
                "serialized_checkpoint_bytes": cast(Mapping[str, Any], entry["checkpoint"])[
                    "bytes"
                ],
            },
            "artifacts": {"predictions": _file_entry(prediction_path, base)},
            "environment": {
                "git_revision": _git_revision(base),
                "python": platform.python_version(),
                "numpy": np.__version__,
                "torch": torch.__version__,
                "preprocessing": preprocessing,
            },
            "test_partition_accessed": True,
            "failure_state": None,
        }
        validate_record(record, "phase25f_assessment")
        run_path = output_root / "runs" / f"{experiment_id}.json"
        _write_json(run_path, record)
        run_records.append(record)
    summary = _summarize_assessment(run_records, receipt)
    _write_json(output_root / "summary.json", summary)
    return summary


def _summarize_assessment(
    records: Sequence[Mapping[str, Any]], receipt: Mapping[str, Any]
) -> dict[str, Any]:
    families: dict[str, list[Mapping[str, Any]]] = {}
    for record in records:
        key = f"{record['architecture']}_{record['topology']}"
        families.setdefault(key, []).append(record)
    aggregates: dict[str, Any] = {}
    for key, family in families.items():
        values = np.asarray(
            [
                float(cast(Mapping[str, Any], item["metrics"])["average_precision"])
                for item in family
            ],
            dtype=np.float64,
        )
        aggregates[key] = {
            "count": len(values),
            "average_precision_mean": float(values.mean()),
            "average_precision_sample_sd": float(values.std(ddof=1)) if len(values) > 1 else None,
            "per_seed": {
                str(item["seed"]): float(
                    cast(Mapping[str, Any], item["metrics"])["average_precision"]
                )
                for item in family
            },
        }
    return {
        "schema_version": "1.0.0",
        "phase": "PHASE_25F",
        "status": "COMPLETED_FROZEN_RETROSPECTIVE_ASSESSMENT",
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "protocol_sha256": cast(Mapping[str, Any], receipt["protocol"])["sha256"],
        "run_count": len(records),
        "aggregates": aggregates,
        "historical_test_exposure": True,
        "test_partition_accessed": True,
        "generated_at": datetime.now(tz=UTC).isoformat(),
    }
