"""Independent preparation-only verification for the Phase 25F frozen assessment.

This module never loads the locked Elliptic assessment indices or prediction rows.
Dataset and split artifacts are verified only as opaque byte streams.  Development
prediction artifacts may be opened because they contain the already registered
steps 35--41 validation evidence.
"""

from __future__ import annotations

import json
import pickle
import subprocess
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch
import yaml
from sklearn.base import ClassifierMixin
from sklearn.metrics import average_precision_score, roc_auc_score

from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation import mda_b
from cetra_aml.evaluation.classical import model_scores
from cetra_aml.evaluation.phase25 import select_validation_threshold
from cetra_aml.evaluation.phase25c import _graph_forward
from cetra_aml.evaluation.phase25f import (
    ASSESSMENT_CLASSIFICATION,
    FREEZE_RECEIPT_PATH,
    load_protocol,
    validate_freeze_receipt,
)
from cetra_aml.models.mlp import FeedForwardMLP
from cetra_aml.schema_validation import validate_record

PREPARATION_PATH = Path("evaluation_registry/phase25g/preparation_status.json")
EXPECTED_SEEDS = [13, 29, 42, 71, 101]
EXPECTED_MATRIX = {
    "feature_mlp_none": 5,
    "gcn_no_edge": 5,
    "gcn_real": 5,
    "gcn_shuffled": 5,
    "graphsage_no_edge": 5,
    "graphsage_real": 5,
    "histogram_gradient_boosting_none": 1,
}


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _read_yaml(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected YAML mapping: {path}")
    return cast(dict[str, Any], value)


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(path, json.dumps(value, indent=2, sort_keys=True) + "\n")


def _verify_file_entry(base: Path, entry: Mapping[str, Any]) -> None:
    path = base / str(entry["path"])
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.stat().st_size != int(entry["bytes"]):
        raise ValueError(f"registered byte-size drift: {path}")
    if sha256_file(path) != str(entry["sha256"]):
        raise ValueError(f"registered SHA-256 drift: {path}")


def _restore_neural_checkpoint(
    base: Path, entry: Mapping[str, Any], source: Mapping[str, Any]
) -> dict[str, Any]:
    model_record = cast(Mapping[str, Any], source["model"])
    configuration = cast(Mapping[str, Any], model_record["configuration"])
    architecture = str(entry["architecture"])
    topology = str(entry["topology"])
    inputs = mda_b.PreparedInputs(
        native=torch.zeros((3, 93), dtype=torch.float32),
        temporal=torch.zeros((3, 1), dtype=torch.float32),
        structural=torch.zeros((3, 1), dtype=torch.float32),
        motif=torch.zeros((3, 1), dtype=torch.float32),
        edge_index=torch.tensor([[0, 1], [1, 2]], dtype=torch.long),
        feature_policy="STRICT_SOURCE_LOCAL_93",
        feature_fingerprint="synthetic_restore_fixture",
        topology_policy=topology,
    )
    if architecture == "feature_mlp":
        model: torch.nn.Module = FeedForwardMLP(
            93,
            [int(value) for value in cast(Sequence[Any], configuration["hidden_dims"])],
            dropout=float(configuration["dropout"]),
            normalization="layer_norm",
        )
        edges = torch.empty((2, 0), dtype=torch.long)
    else:
        temporary_config = {"models": {architecture: dict(configuration)}}
        model = mda_b._build_torch_model(architecture, temporary_config, inputs)
        edges = (
            torch.empty((2, 0), dtype=torch.long) if topology == "no_edge" else inputs.edge_index
        )
    checkpoint = cast(Mapping[str, Any], entry["checkpoint"])
    payload = torch.load(base / str(checkpoint["path"]), map_location="cpu", weights_only=True)
    state_dict = cast(dict[str, torch.Tensor], payload["state_dict"])
    model.load_state_dict(state_dict, strict=True)
    model.eval()
    with torch.no_grad():
        logits = _graph_forward(model, cast(Any, architecture), inputs.native, edges)
    if tuple(logits.shape) != (3,) or not bool(torch.isfinite(logits).all()):
        raise ValueError(f"checkpoint output contract failed: {entry['experiment_id']}")
    return {
        "restored": True,
        "synthetic_output_shape": [3],
        "state_tensor_count": len(state_dict),
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
    }


def _restore_hgb_checkpoint(base: Path, entry: Mapping[str, Any]) -> dict[str, Any]:
    checkpoint = cast(Mapping[str, Any], entry["checkpoint"])
    with (base / str(checkpoint["path"])).open("rb") as stream:
        model = cast(ClassifierMixin, pickle.load(stream))
    features = int(getattr(model, "n_features_in_", -1))
    if features != 93:
        raise ValueError(f"HGB feature dimension is {features}, expected 93")
    scores, score_kind, default_threshold = model_scores(model, np.zeros((3, 93), dtype=np.float64))
    if scores.shape != (3,) or not bool(np.isfinite(scores).all()):
        raise ValueError("HGB output contract failed")
    return {
        "restored": True,
        "synthetic_output_shape": [3],
        "feature_dimension": features,
        "score_kind": score_kind,
        "default_threshold": float(default_threshold),
    }


def _gcn_degree_visibility_audit(prepared_path: Path) -> dict[str, Any]:
    """Test future-edge influence through full-graph GCN degree normalization.

    Only topology and native time are decoded. Labels and feature arrays in the
    prepared container are deliberately never requested.
    """
    with np.load(prepared_path, allow_pickle=False) as values:
        edge_index = values["edge_index"].astype(np.int64, copy=True)
        node_time = values["time_step"].astype(np.int64, copy=True)
    source, destination = edge_index
    temporal_violations = int(np.sum(node_time[source] > node_time[destination]))
    if temporal_violations:
        raise ValueError("prepared topology contains backward-time edges")
    full_out_degree = np.bincount(source, minlength=len(node_time))

    def cutoff_record(cutoff: int, target_minimum: int, target_maximum: int) -> dict[str, Any]:
        visible = node_time[destination] <= cutoff
        visible_out_degree = np.bincount(source[visible], minlength=len(node_time))
        degree_changed = full_out_degree != visible_out_degree
        target = (
            visible
            & (node_time[destination] >= target_minimum)
            & (node_time[destination] <= target_maximum)
        )
        affected_edges = target & degree_changed[source]
        return {
            "cutoff": cutoff,
            "target_time_steps": [target_minimum, target_maximum],
            "sources_with_visible_messages_and_future_outgoing_edges": int(
                np.sum(degree_changed & (visible_out_degree > 0))
            ),
            "target_message_edges_with_future_influenced_source_degree": int(affected_edges.sum()),
            "target_nodes_receiving_future_degree_influenced_messages": len(
                np.unique(destination[affected_edges])
            ),
        }

    return {
        "normalization": (
            "SparseGCNLayer weights messages using source out-degree and destination in-degree "
            "after adding architecture self-loops."
        ),
        "temporal_order_violation_count": temporal_violations,
        "training_cutoff": cutoff_record(34, 1, 34),
        "validation_cutoff": cutoff_record(41, 35, 41),
        "assessment_step_cutoffs": [cutoff_record(step, step, step) for step in range(42, 50)],
        "label_array_decoded": False,
        "feature_arrays_decoded": False,
        "topology_and_native_time_decoded": True,
    }


def _validate_training_contract(
    entry: Mapping[str, Any], source: Mapping[str, Any], protocol: Mapping[str, Any]
) -> list[str]:
    errors: list[str] = []
    dataset = cast(Mapping[str, Any], source["dataset"])
    split = cast(Mapping[str, Any], source["split"])
    model = cast(Mapping[str, Any], source["model"])
    training = cast(Mapping[str, Any], source["training"])
    selection = cast(Mapping[str, Any], source["selection"])
    threshold = cast(Mapping[str, Any], selection["threshold"])
    protocol_dataset = cast(Mapping[str, Any], protocol["dataset"])
    protocol_split = cast(Mapping[str, Any], protocol["split"])
    matched = cast(
        Mapping[str, Any],
        cast(Mapping[str, Any], protocol["models"])["neural_families"]["matched_configuration"],
    )
    configuration = cast(Mapping[str, Any], model["configuration"])
    provenance = cast(Mapping[str, Any], source["provenance"])
    provenance_configuration = cast(Mapping[str, Any], provenance["configuration"])
    provenance_training = cast(Mapping[str, Any], provenance_configuration["training"])

    expected = {
        "dataset_id": (dataset.get("dataset_id"), protocol_dataset["dataset_id"]),
        "prepared_checksum": (
            dataset.get("prepared_checksum"),
            protocol_dataset["prepared_artifact_sha256"],
        ),
        "split_id": (split.get("split_id"), protocol_split["split_id"]),
        "split_fingerprint": (
            split.get("split_fingerprint"),
            protocol_split["manifest_fingerprint"],
        ),
        "split_checksum": (split.get("split_checksum"), protocol_split["indices_sha256"]),
        "architecture": (model.get("name"), entry["architecture"]),
        "topology": (model.get("topology"), entry["topology"]),
        "seed": (training.get("seed"), entry["seed"]),
        "loss": (
            training.get("loss"),
            cast(Mapping[str, Any], protocol["models"])["neural_families"]["loss"],
        ),
        "maximum_epochs": (training.get("maximum_epochs"), matched["maximum_epochs"]),
        "minimum_diagnostic_epochs": (
            training.get("minimum_diagnostic_epochs"),
            matched["minimum_diagnostic_epochs"],
        ),
        "early_stopping_patience": (
            training.get("early_stopping_patience"),
            matched["early_stopping_patience"],
        ),
        "learning_rate": (provenance_training.get("learning_rate"), matched["learning_rate"]),
        "weight_decay": (provenance_training.get("weight_decay"), matched["weight_decay"]),
        "gradient_clip": (provenance_training.get("gradient_clip"), matched["gradient_clip"]),
        "amp": (provenance_training.get("amp"), matched["amp"]),
        "threshold": (threshold.get("threshold"), entry["threshold"]),
        "configuration_fingerprint": (
            source.get("configuration_fingerprint"),
            entry["configuration_fingerprint"],
        ),
        "test_partition_loaded": (split.get("test_partition_loaded"), False),
        "test_labels_used": (selection.get("test_labels_used"), False),
    }
    for key, (actual, wanted) in expected.items():
        if actual != wanted:
            errors.append(f"{key}: {actual!r} != {wanted!r}")

    if int(dataset.get("source_local_feature_count", 93)) != 93:
        errors.append("source_local_feature_count is not 93")
    if dataset.get("source_aggregate_features_used", False) is not False:
        errors.append("source aggregate features entered the model")
    if dataset.get("native_time_step_used_as_feature", False) is not False:
        errors.append("native time step entered the model feature vector")
    if dataset.get("transaction_identifier_used_as_feature", False) is not False:
        errors.append("transaction identifier entered the model feature vector")

    if entry["architecture"] == "feature_mlp":
        hidden_dims = [int(value) for value in cast(Sequence[Any], configuration["hidden_dims"])]
        if hidden_dims != [matched["hidden_dimension"], matched["hidden_dimension"]]:
            errors.append(f"hidden_dims: {hidden_dims!r}")
    else:
        if int(configuration["hidden_dim"]) != int(matched["hidden_dimension"]):
            errors.append("hidden_dimension mismatch")
        if int(configuration["layers"]) != int(matched["layers"]):
            errors.append("layers mismatch")
    if float(configuration["dropout"]) != float(matched["dropout"]):
        errors.append("dropout mismatch")
    return errors


def _validate_development_predictions(
    base: Path,
    entry: Mapping[str, Any],
    source: Mapping[str, Any],
    reference_ids: np.ndarray[Any, Any] | None,
    reference_labels: np.ndarray[Any, Any] | None,
) -> tuple[dict[str, Any], np.ndarray[Any, Any], np.ndarray[Any, Any]]:
    artifacts = cast(Mapping[str, Any], source["artifacts"])
    prediction_entry = cast(Mapping[str, Any], artifacts["validation_predictions"])
    prediction_path = base / str(prediction_entry["path"])
    if sha256_file(prediction_path) != str(prediction_entry["sha256"]):
        raise ValueError(f"validation-prediction hash drift: {prediction_path}")
    with np.load(prediction_path, allow_pickle=False) as values:
        required = {"transaction_id", "label", "probability"}
        if set(values.files) != required:
            raise ValueError(f"unexpected validation prediction arrays: {prediction_path}")
        transaction_ids = values["transaction_id"].astype(np.uint64, copy=True)
        labels = values["label"].astype(np.int64, copy=True)
        scores = values["probability"].astype(np.float64, copy=True)
    if len(labels) != 7829 or labels.shape != scores.shape or labels.shape != transaction_ids.shape:
        raise ValueError(f"validation prediction dimension mismatch: {prediction_path}")
    if int(labels.sum()) != 675 or not bool(np.all(np.isin(labels, [0, 1]))):
        raise ValueError(f"validation label support mismatch: {prediction_path}")
    if len(np.unique(transaction_ids)) != len(transaction_ids):
        raise ValueError(f"duplicate validation transaction identity: {prediction_path}")
    if not bool(np.isfinite(scores).all()) or not bool(np.all((scores >= 0) & (scores <= 1))):
        raise ValueError(f"invalid validation probability: {prediction_path}")
    if reference_ids is not None and not bool(np.array_equal(reference_ids, transaction_ids)):
        raise ValueError(f"validation transaction identities disagree: {prediction_path}")
    if reference_labels is not None and not bool(np.array_equal(reference_labels, labels)):
        raise ValueError(f"validation labels disagree: {prediction_path}")

    metrics = cast(Mapping[str, Any], source["metrics"])
    registered = cast(Mapping[str, Any], metrics["validation"])
    average_precision = float(average_precision_score(labels, scores))
    roc_auc = float(roc_auc_score(labels, scores))
    selected = select_validation_threshold(labels, scores)
    source_threshold = cast(
        Mapping[str, Any], cast(Mapping[str, Any], source["selection"])["threshold"]
    )
    if not np.isclose(
        average_precision, float(registered["average_precision"]), rtol=0, atol=1e-12
    ):
        raise ValueError(f"validation AP does not reproduce: {prediction_path}")
    if not np.isclose(roc_auc, float(registered["roc_auc"]), rtol=0, atol=1e-12):
        raise ValueError(f"validation ROC-AUC does not reproduce: {prediction_path}")
    if not np.isclose(
        float(selected["threshold"]), float(source_threshold["threshold"]), rtol=0, atol=1e-12
    ):
        raise ValueError(f"validation threshold does not reproduce: {prediction_path}")
    positive_mean = float(scores[labels == 1].mean())
    negative_mean = float(scores[labels == 0].mean())
    if positive_mean <= negative_mean:
        raise ValueError(f"positive score orientation is not supported: {prediction_path}")
    return (
        {
            "artifact_sha256_verified": True,
            "rows": len(labels),
            "positives": int(labels.sum()),
            "average_precision_recomputed": average_precision,
            "roc_auc_recomputed": roc_auc,
            "threshold_recomputed": float(selected["threshold"]),
            "positive_score_mean": positive_mean,
            "negative_score_mean": negative_mean,
            "transaction_identity_alignment": "PASS",
        },
        transaction_ids,
        labels,
    )


def build_preparation_record(root: Path | None = None) -> dict[str, Any]:
    """Verify the frozen package without reading assessment indices or rows."""
    base = project_root() if root is None else root
    protocol = load_protocol(base)
    freeze_result = validate_freeze_receipt(base)
    receipt = _read_json(base / FREEZE_RECEIPT_PATH)

    for entry in cast(
        Sequence[Mapping[str, Any]], cast(Mapping[str, Any], receipt["dataset"]).values()
    ):
        if "path" in entry:
            _verify_file_entry(base, entry)
    split_receipt = cast(Mapping[str, Any], receipt["split"])
    _verify_file_entry(base, cast(Mapping[str, Any], split_receipt["manifest"]))
    _verify_file_entry(base, cast(Mapping[str, Any], split_receipt["indices"]))
    for entry in cast(
        Sequence[Mapping[str, Any]], cast(Mapping[str, Any], receipt["evaluation_code"])["files"]
    ):
        _verify_file_entry(base, entry)

    dataset_protocol = cast(Mapping[str, Any], protocol["dataset"])
    feature_protocol = cast(Mapping[str, Any], protocol["feature_view"])
    split_protocol = cast(Mapping[str, Any], protocol["split"])
    prepared_path = base / str(dataset_protocol["prepared_artifact"])
    preprocessing_path = base / str(feature_protocol["preprocessing_artifact"])
    split_indices_path = base / str(split_protocol["indices_artifact"])
    opaque_hashes = {
        "prepared_artifact": sha256_file(prepared_path),
        "preprocessing_artifact": sha256_file(preprocessing_path),
        "split_indices": sha256_file(split_indices_path),
    }
    expected_opaque_hashes = {
        "prepared_artifact": str(dataset_protocol["prepared_artifact_sha256"]),
        "preprocessing_artifact": str(feature_protocol["preprocessing_sha256"]),
        "split_indices": str(split_protocol["indices_sha256"]),
    }
    if opaque_hashes != expected_opaque_hashes:
        raise ValueError(f"dataset/split/preprocessing hash drift: {opaque_hashes}")

    manifest = _read_json(base / str(dataset_protocol["prepared_manifest"]))
    temporal_preprocessing = cast(
        Mapping[str, Any], cast(Mapping[str, Any], manifest["preprocessing"])["temporal"]
    )
    if temporal_preprocessing["sha256"] != feature_protocol["preprocessing_sha256"]:
        raise ValueError("prepared-manifest preprocessing identity mismatch")
    split_manifest = _read_json(base / str(split_protocol["manifest"]))
    if split_manifest["fingerprint"] != split_protocol["manifest_fingerprint"]:
        raise ValueError("split fingerprint mismatch")

    raw_hashes: dict[str, str] = {}
    for filename, expected_hash in cast(
        Mapping[str, Any], dataset_protocol["raw_source_sha256"]
    ).items():
        path = base / "data" / "Elliptic" / str(filename)
        actual_hash = sha256_file(path)
        if actual_hash != str(expected_hash):
            raise ValueError(f"raw source hash drift: {path}")
        raw_hashes[str(filename)] = actual_hash

    selected = cast(Sequence[Mapping[str, Any]], receipt["selected_models"])
    matrix = Counter(str(entry["model_key"]) for entry in selected)
    if dict(matrix) != EXPECTED_MATRIX:
        raise ValueError(f"unexpected frozen matrix: {dict(matrix)}")

    reference_ids: np.ndarray[Any, Any] | None = None
    reference_labels: np.ndarray[Any, Any] | None = None
    selected_rows: list[dict[str, Any]] = []
    configuration_errors: list[str] = []
    restored_count = 0
    reproduced_count = 0
    phase25b_scope_entries: list[str] = []
    shuffled_artificial_self_edge_counts: set[int] = set()
    graphsage_metadata_mismatch_count = 0
    for entry in selected:
        _verify_file_entry(base, cast(Mapping[str, Any], entry["checkpoint"]))
        source_entry = cast(Mapping[str, Any], entry["source_record"])
        _verify_file_entry(base, source_entry)
        row: dict[str, Any] = {
            "model_key": str(entry["model_key"]),
            "experiment_id": str(entry["experiment_id"]),
            "seed": entry["seed"],
            "checkpoint_path": cast(Mapping[str, Any], entry["checkpoint"])["path"],
            "checkpoint_sha256": cast(Mapping[str, Any], entry["checkpoint"])["sha256"],
            "configuration_fingerprint": entry["configuration_fingerprint"],
            "threshold": float(entry["threshold"]),
        }
        if entry["architecture"] == "histogram_gradient_boosting":
            row["restore"] = _restore_hgb_checkpoint(base, entry)
            row["validation_reproduction"] = {
                "status": "UNAVAILABLE",
                "reason": "no stored HGB validation prediction vector; locked data remain unopened",
            }
            restored_count += 1
            selected_rows.append(row)
            continue

        source = _read_json(base / str(source_entry["path"]))
        errors = _validate_training_contract(entry, source, protocol)
        if errors:
            configuration_errors.extend(f"{entry['experiment_id']}: {error}" for error in errors)
        row["configuration_contract"] = "PASS" if not errors else "FAIL"
        row["restore"] = _restore_neural_checkpoint(base, entry, source)
        restored_count += 1
        reproduction, ids, labels = _validate_development_predictions(
            base, entry, source, reference_ids, reference_labels
        )
        if reference_ids is None:
            reference_ids = ids
            reference_labels = labels
        row["validation_reproduction"] = {"status": "PASS", **reproduction}
        reproduced_count += 1

        phase = str(source["phase"])
        if phase in {"PHASE_25A", "PHASE_25B"}:
            full_graph = cast(Mapping[str, Any], source["training"])["full_graph_batch"]
            if int(cast(Mapping[str, Any], full_graph)["nodes"]) == 203769:
                phase25b_scope_entries.append(str(entry["experiment_id"]))
        model = cast(Mapping[str, Any], source["model"])
        if entry["topology"] == "shuffled":
            topology_audit = cast(Mapping[str, Any], model["topology_audit"])
            if topology_audit.get("in_degree_preserved") is not True:
                raise ValueError("shuffled topology did not preserve in-degree")
            if topology_audit.get("out_degree_preserved") is not True:
                raise ValueError("shuffled topology did not preserve out-degree")
            if int(topology_audit["temporal_order_violation_count"]) != 0:
                raise ValueError("shuffled topology has temporal-order violations")
            shuffled_artificial_self_edge_counts.add(
                int(topology_audit["controlled_self_loop_count"])
            )
        if entry["architecture"] == "graphsage":
            topology_audit = cast(Mapping[str, Any], model["topology_audit"])
            audit_scopes = [
                cast(Mapping[str, Any], topology_audit[key]) for key in ("training", "development")
            ]
            if any(
                "SparseGCNLayer" in str(scope["architecture_root_behavior"])
                for scope in audit_scopes
            ):
                graphsage_metadata_mismatch_count += 1
        selected_rows.append(row)

    if configuration_errors:
        raise ValueError("frozen configuration mismatch: " + "; ".join(configuration_errors))
    if restored_count != 31 or reproduced_count != 30:
        raise ValueError("checkpoint restore or development reproduction coverage drift")
    if len(phase25b_scope_entries) != 15:
        raise ValueError(
            f"expected 15 GCN records with the overbroad Phase 25A/B tensor scope, found "
            f"{len(phase25b_scope_entries)}"
        )

    graph_audit_path = base / "evaluation_registry/phase25c/elliptic_graph_audit.json"
    graph_audit = _read_json(graph_audit_path)
    split_audit = cast(Mapping[str, Any], graph_audit["split_audit"])
    if int(split_audit["future_to_development_directed_edge_count"]) != 0:
        raise ValueError("future-to-development message path detected")
    if int(split_audit["future_to_training_directed_edge_count"]) != 0:
        raise ValueError("future-to-training message path detected")
    degree_visibility = _gcn_degree_visibility_audit(prepared_path)
    degree_cutoffs = [
        cast(Mapping[str, Any], degree_visibility["training_cutoff"]),
        cast(Mapping[str, Any], degree_visibility["validation_cutoff"]),
        *cast(Sequence[Mapping[str, Any]], degree_visibility["assessment_step_cutoffs"]),
    ]
    if any(
        int(record["target_message_edges_with_future_influenced_source_degree"]) != 0
        for record in degree_cutoffs
    ):
        raise ValueError("future edges influence an earlier GCN source-degree denominator")

    runner_path = base / "src/cetra_aml/evaluation/phase25f.py"
    runner_text = runner_path.read_text(encoding="utf-8")
    missing_expected_outputs = [
        name
        for name in ("temporal_metrics.json", "paired_comparisons.json")
        if name not in runner_text
    ]
    temporal_decision_metrics_present = all(
        token
        in runner_text[
            runner_text.index("def _temporal_metrics") : runner_text.index(
                "def _build_neural_model"
            )
        ]
        for token in ("precision", "recall", "threshold")
    )
    failure_recovery_safe = not (
        'if output_root.exists() and any(output_root.rglob("*"))' in runner_text
        and "exist_ok=False" in runner_text
    )

    transitive_dependencies = [
        "src/cetra_aml/evaluation/mda_b.py",
        "src/cetra_aml/evaluation/classical.py",
        "src/cetra_aml/evaluation/phase25.py",
        "src/cetra_aml/evaluation/phase25c.py",
        "src/cetra_aml/models/mlp.py",
        "src/cetra_aml/models/gnn.py",
        "src/cetra_aml/schema_validation.py",
        "src/cetra_aml/schemas/phase25f_assessment.schema.json",
        "src/cetra_aml/schemas/phase25f_authorization.schema.json",
    ]
    bound_code_paths = {
        str(entry["path"])
        for entry in cast(
            Sequence[Mapping[str, Any]],
            cast(Mapping[str, Any], receipt["evaluation_code"])["files"],
        )
    }
    dependency_entries = {
        path: {"sha256": sha256_file(base / path), "bytes": (base / path).stat().st_size}
        for path in transitive_dependencies
    }
    unbound_dependencies = sorted(set(transitive_dependencies) - bound_code_paths)
    git_status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=base,
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    current_git_revision = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=base,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    recorded_git_revision = str(cast(Mapping[str, Any], receipt["evaluation_code"])["git_revision"])
    authorization_schema = _read_json(
        base / "src/cetra_aml/schemas/phase25f_authorization.schema.json"
    )
    assessment_schema = _read_json(base / "src/cetra_aml/schemas/phase25f_assessment.schema.json")
    schema_validation_text = (base / "src/cetra_aml/schema_validation.py").read_text(
        encoding="utf-8"
    )
    authorization_format_enforced = "FormatChecker" in schema_validation_text
    assessment_schema_closed = assessment_schema.get("additionalProperties") is False

    authorization_path = base / "evaluation_registry/phase25f/owner_authorization.json"
    authorization_present = authorization_path.exists()
    if authorization_present:
        authorization_status = "PRESENT_NOT_USED_PROTOCOL_REVIEW_REQUIRED"
    else:
        authorization_status = "PENDING_PROJECT_OWNER_AUTHORIZATION"

    findings = [
        {
            "id": "P25G-F01",
            "severity": "BLOCKING",
            "status": "CONFIRMED",
            "summary": (
                "Fifteen frozen GCN checkpoints were fitted with all 203,769 feature rows "
                "tensorized, including 36,824 rows after the validation cutoff."
            ),
            "evidence": [
                "evaluation_registry/phase25c/elliptic_graph_audit.json#split_audit",
                "docs/phase25/phase25c_graph_failure_analysis.md",
            ],
            "qualification": (
                "The registered audit found zero direct or multi-hop future-to-development "
                "message paths, so this is not evidence that future rows changed the predictions. "
                "It is nevertheless inconsistent with the frozen protocol's strict prohibition "
                "on future-node/edge/feature access and with the Phase 25C tensor scope."
            ),
            "required_action": (
                "Do not execute the affected frozen assessment. Define a separately versioned "
                "protocol and freeze receipt with a scientifically consistent tensor-scope rule."
            ),
        },
        {
            "id": "P25G-F02",
            "severity": "MAJOR",
            "status": "CONFIRMED",
            "summary": (
                "Stored development predictions independently reproduce 30 neural records, but "
                "the deterministic HGB validation probability vector was not preserved."
            ),
            "evidence": [
                "evaluation_registry/mda_b_development_trials.yaml",
                "evaluation_registry/phase25f/development_evidence.json",
            ],
            "qualification": (
                "The HGB checkpoint restores and its registered metrics remain source-bound, but "
                "its validation AP cannot be independently recomputed without reopening dataset rows."
            ),
            "required_action": (
                "Treat full 31-model validation reproduction as incomplete; do not synthesize a vector."
            ),
        },
        {
            "id": "P25G-F03",
            "severity": "BLOCKING",
            "status": "CONFIRMED",
            "summary": (
                "The frozen runner does not write two prespecified aggregate outputs and its "
                "per-step metrics omit frozen-policy precision and recall."
            ),
            "evidence": [
                "configs/models/phase25f/final_evaluation_protocol.yaml#expected_outputs",
                "src/cetra_aml/evaluation/phase25f.py",
            ],
            "qualification": (
                "Run records contain probabilities and basic temporal metrics, so an authorized "
                "postprocessor could derive the missing views, but the frozen implementation does "
                "not itself satisfy the complete output contract."
            ),
            "required_action": (
                "Specify and freeze a versioned assessment/postprocessing contract before execution."
            ),
        },
        {
            "id": "P25G-F04",
            "severity": "MAJOR",
            "status": "CONFIRMED",
            "summary": (
                "The frozen runner is not transactionally restartable after a partial failure."
            ),
            "evidence": ["src/cetra_aml/evaluation/phase25f.py:416"],
            "qualification": (
                "It writes each run incrementally, creates artifact directories with exist_ok=False, "
                "and rejects any non-empty assessment output root on restart."
            ),
            "required_action": (
                "Add a separately versioned staging/commit or validated resume policy before assessment."
            ),
        },
        {
            "id": "P25G-F05",
            "severity": "MINOR",
            "status": "CONFIRMED",
            "summary": (
                "The shuffled-edge GCN preserves exact directed degrees and time strata but creates "
                f"{sorted(shuffled_artificial_self_edge_counts)} artificial self-edges per run."
            ),
            "evidence": ["evaluation_registry/phase25b/runs/*.json#model.topology_audit"],
            "qualification": (
                "The control changes more than meaningful source-destination identity and must not be "
                "described as isolating every structural factor."
            ),
            "required_action": "Retain this limitation in the manuscript and scientific review.",
        },
        {
            "id": "P25G-F06",
            "severity": "BLOCKING",
            "status": "CONFIRMED",
            "summary": (
                "The freeze receipt does not bind the transitive assessment dependency closure, "
                "and its recorded commit does not capture the dirty working-tree state."
            ),
            "evidence": [
                "evaluation_registry/phase25f/freeze_receipt.json#evaluation_code",
                "src/cetra_aml/evaluation/phase25f.py#imports",
            ],
            "qualification": (
                "The current files are available and Phase 25G fingerprints the omitted dependencies, "
                "but a clean checkout of the recorded commit cannot reconstruct this frozen evaluator."
            ),
            "required_action": (
                "Create a separately versioned receipt that binds every transitive code/schema "
                "dependency and a reproducible repository state."
            ),
        },
        {
            "id": "P25G-F07",
            "severity": "BLOCKING",
            "status": "CONFIRMED",
            "summary": (
                "The authorization timestamp format and the assessment record's required metric and "
                "provenance structure are not fully enforced by the current schemas/validator."
            ),
            "evidence": [
                "src/cetra_aml/schema_validation.py",
                "src/cetra_aml/schemas/phase25f_authorization.schema.json",
                "src/cetra_aml/schemas/phase25f_assessment.schema.json",
            ],
            "qualification": (
                "The authorization schema declares date-time format, but validation uses no format "
                "checker. The assessment schema permits structurally incomplete nested records."
            ),
            "required_action": (
                "Version and freeze stricter authorization and assessment schemas before execution."
            ),
        },
        {
            "id": "P25G-F08",
            "severity": "MINOR",
            "status": "CONFIRMED",
            "summary": (
                "All ten GraphSAGE run audits describe SparseGCNLayer self-loop behavior even though "
                "the implementation uses a GraphSAGE root transform without added self-loops."
            ),
            "evidence": [
                "evaluation_registry/phase25c/runs/*.json#model.topology_audit",
                "src/cetra_aml/models/gnn.py",
            ],
            "qualification": (
                "The model records separately identify explicit_root_transform=true; the defect is "
                "in explanatory audit metadata rather than checkpoint computation."
            ),
            "required_action": "Correct the wording only in a versioned, non-destructive audit addendum.",
        },
    ]

    checks: dict[str, Any] = {
        "freeze_receipt": {
            "status": "PASS",
            "selected_model_count": freeze_result["selected_model_count"],
            "protocol_sha256": freeze_result["protocol_sha256"],
        },
        "checkpoint_hashes_and_restore": {
            "status": "PASS",
            "verified": restored_count,
            "required": 31,
        },
        "dataset_split_preprocessing_hashes": {
            "status": "PASS",
            "label_array_decoded": False,
            "feature_arrays_decoded": False,
            "topology_and_native_time_decoded_for_causal_audit": True,
            "hashes": opaque_hashes,
            "raw_source_hashes": raw_hashes,
        },
        "configuration_seed_and_threshold_contracts": {
            "status": "PASS",
            "seeds": EXPECTED_SEEDS,
            "matrix": dict(sorted(matrix.items())),
        },
        "development_prediction_reproduction": {
            "status": "PARTIAL",
            "reproduced": reproduced_count,
            "required": 31,
            "unavailable": ["histogram_gradient_boosting_none"],
        },
        "temporal_message_paths": {
            "status": "PASS_WITH_SCOPE_CONFLICT",
            "future_to_training_directed_edge_count": int(
                split_audit["future_to_training_directed_edge_count"]
            ),
            "future_to_development_directed_edge_count": int(
                split_audit["future_to_development_directed_edge_count"]
            ),
            "post_validation_rows_tensorized_by_frozen_gcn_runs": int(
                split_audit["rows_after_validation_cutoff_tensorized"]
            ),
            "affected_checkpoint_count": len(phase25b_scope_entries),
            "gcn_degree_visibility_audit": degree_visibility,
        },
        "assessment_output_contract": {
            "status": "FAIL",
            "missing_runner_outputs": missing_expected_outputs,
            "temporal_frozen_policy_precision_recall_present": temporal_decision_metrics_present,
        },
        "failure_recovery": {
            "status": "FAIL",
            "transactional_or_resumable": failure_recovery_safe,
        },
        "freeze_dependency_closure": {
            "status": "FAIL",
            "recorded_git_revision": recorded_git_revision,
            "current_git_revision": current_git_revision,
            "repository_dirty": bool(git_status.strip()),
            "receipt_bound_code_paths": sorted(bound_code_paths),
            "unbound_transitive_dependencies": unbound_dependencies,
            "phase25g_dependency_fingerprints": dependency_entries,
        },
        "schema_enforcement": {
            "status": "FAIL",
            "authorization_date_time_format_enforced": authorization_format_enforced,
            "authorization_schema_property_count": len(
                cast(Mapping[str, Any], authorization_schema["properties"])
            ),
            "assessment_schema_closed": assessment_schema_closed,
        },
        "graphsage_topology_audit_metadata": {
            "status": "FAIL_METADATA_ONLY",
            "affected_record_count": graphsage_metadata_mismatch_count,
        },
        "authorization_firewall": {
            "status": "PASS",
            "authorization_receipt_present": authorization_present,
            "locked_partition_opened": False,
        },
    }
    record = {
        "schema_version": "1.0.0",
        "phase": "PHASE_25G",
        "status": "PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY",
        "final_readiness_classification": "NOT_READY_FOR_SUBMISSION",
        "assessment_classification": ASSESSMENT_CLASSIFICATION,
        "protocol_id": str(protocol["protocol_id"]),
        "protocol_sha256": str(freeze_result["protocol_sha256"]),
        "authorization_status": authorization_status,
        "assessment_status": "NOT_EXECUTED",
        "authorization_receipt_present": authorization_present,
        "test_partition_accessed": False,
        "final_assessment_artifact_created": False,
        "frozen_evidence_preserved": True,
        "selected_model_count": len(selected_rows),
        "selected_models": selected_rows,
        "checks": checks,
        "findings": findings,
        "hypotheses": [
            {"id": "H1", "status": "NOT_EXECUTED"},
            {"id": "H2", "status": "NOT_EXECUTED"},
            {"id": "H3", "status": "NOT_EXECUTED"},
            {"id": "H4", "status": "NOT_EXECUTED"},
        ],
        "external_artifact_requirements": [
            "lawfully held Elliptic raw files at registered hashes",
            "31 frozen checkpoints at registered hashes",
            "project-owner authorization bound to the active frozen protocol",
            "separately versioned protocol and receipt resolving P25G-F01 through P25G-F04",
        ],
    }
    validate_record(record, "phase25g_preparation")
    return record


def write_preparation_record(root: Path | None = None) -> dict[str, Any]:
    """Build and persist the Phase 25G preparation-only evidence record."""
    base = project_root() if root is None else root
    record = build_preparation_record(base)
    destination = base / PREPARATION_PATH
    if destination.exists():
        existing = _read_json(destination)
        if existing != record:
            _write_json(destination, record)
    else:
        _write_json(destination, record)
    return record
