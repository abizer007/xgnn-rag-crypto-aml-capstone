from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any, cast

import numpy as np
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25 import validation_metrics
from cetra_aml.evaluation.phase25c import load_graph_config, load_native_config
from cetra_aml.schema_validation import validate_record

SEEDS = {13, 29, 42, 71, 101}
REQUIRED_DOCS = (
    "docs/phase25/phase25c_motif_convergence.md",
    "docs/phase25/phase25c_motif_ablation.md",
    "docs/phase25/phase25c_rare_benchmark.md",
    "docs/phase25/phase25c_graph_failure_analysis.md",
    "docs/phase25/phase25c_statistical_consolidation.md",
    "docs/phase25/phase25c_dataset_consistency.md",
    "docs/phase25/phase25c_completion_report.md",
)


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def _array_checksum(values: np.ndarray[Any, Any]) -> str:
    return hashlib.sha256(np.ascontiguousarray(values).tobytes()).hexdigest()


def _artifact(root: Path, record: dict[str, Any], name: str) -> Path:
    artifact = cast(dict[str, dict[str, str]], record["artifacts"])[name]
    path = root / artifact["path"]
    if not path.is_file() or sha256_file(path) != artifact["sha256"]:
        raise ValueError(f"artifact checksum mismatch: {path}")
    return path


def _validate_predictions(root: Path, record: dict[str, Any]) -> tuple[str, str, float, float]:
    path = _artifact(root, record, "validation_predictions")
    with np.load(path, allow_pickle=False) as arrays:
        labels = arrays["label"].astype(np.int64, copy=True)
        scores = arrays["probability"].astype(np.float64, copy=True)
        identifier_name = "transaction_id" if "transaction_id" in arrays.files else "identifier"
        identifiers = arrays[identifier_name].copy()
    if labels.shape != scores.shape or labels.shape != identifiers.shape:
        raise ValueError(f"prediction alignment mismatch: {path}")
    if not np.isfinite(scores).all() or np.any(~np.isin(labels, [0, 1])):
        raise ValueError(f"non-finite scores or non-binary labels: {path}")
    selection = cast(dict[str, Any], record["selection"])
    threshold = float(cast(dict[str, Any], selection["threshold"])["threshold"])
    metrics = validation_metrics(
        labels, scores, threshold=threshold, bins=10, budgets=[25, 100, 500]
    )
    metric_key = (
        "validation_transaction" if record["experiment_kind"] == "native_motif" else "validation"
    )
    recorded = cast(dict[str, Any], cast(dict[str, Any], record["metrics"])[metric_key])
    for name in ("average_precision", "roc_auc", "f1", "f2", "precision", "recall"):
        if not np.isclose(float(metrics[name]), float(recorded[name]), rtol=0.0, atol=1e-12):
            raise ValueError(f"metric recomputation mismatch {name}: {record['experiment_id']}")
    if not np.isclose(
        float(average_precision_score(labels, scores)),
        float(selection["best_validation_average_precision"]),
        rtol=0.0,
        atol=1e-12,
    ):
        raise ValueError(f"selection AP mismatch: {record['experiment_id']}")
    return (
        _array_checksum(identifiers),
        _array_checksum(labels),
        float(average_precision_score(labels, scores)),
        float(roc_auc_score(labels, scores)),
    )


def _validate_native(root: Path, record: dict[str, Any]) -> tuple[str, str]:
    identifiers, labels, _, _ = _validate_predictions(root, record)
    subgraph_path = _artifact(root, record, "validation_subgraph_predictions")
    with np.load(subgraph_path, allow_pickle=False) as arrays:
        subgraph_labels = arrays["label"].astype(np.int64, copy=True)
        subgraph_scores = arrays["probability"].astype(np.float64, copy=True)
        typology_labels = arrays["typology_label"].astype(np.int64, copy=True)
        typology_predictions = arrays["typology_prediction"].astype(np.int64, copy=True)
    metrics = cast(dict[str, Any], record["metrics"])
    subgraph_recorded = cast(dict[str, Any], metrics["validation_subgraph"])
    for calculated, name in (
        (average_precision_score(subgraph_labels, subgraph_scores), "average_precision"),
        (roc_auc_score(subgraph_labels, subgraph_scores), "roc_auc"),
    ):
        if not np.isclose(float(calculated), float(subgraph_recorded[name]), rtol=0.0, atol=1e-12):
            raise ValueError(f"subgraph {name} mismatch: {record['experiment_id']}")
    supported = typology_labels >= 0
    if supported.any():
        macro = float(
            f1_score(
                typology_labels[supported],
                typology_predictions[supported],
                labels=[0, 1],
                average="macro",
                zero_division=0,
            )
        )
        typology_recorded = cast(dict[str, Any], metrics["validation_typology"])
        if not np.isclose(macro, float(typology_recorded["macro_f1"]), rtol=0.0, atol=1e-12):
            raise ValueError(f"typology macro-F1 mismatch: {record['experiment_id']}")
    training = cast(dict[str, Any], record["training"])
    weights_value = training["class_weights"]
    if training["loss"] == "bce":
        if weights_value is not None:
            raise ValueError(f"unweighted BCE has class weights: {record['experiment_id']}")
    else:
        weights = cast(dict[str, Any], weights_value)
        if int(weights["positive_count"]) != 1167 or int(weights["negative_count"]) != 922_412:
            raise ValueError(f"class weights are not training-only: {record['experiment_id']}")
    dataset = cast(dict[str, Any], record["dataset"])
    if dataset["test_transaction_features_tensorized"] is not False:
        raise ValueError("native test features were tensorized")
    if dataset["test_transaction_labels_indexed"] is not False:
        raise ValueError("native test labels were indexed")
    audit = cast(dict[str, Any], dataset["subgraph_audit"])
    if (
        audit["train_record_count"] != 521
        or audit["validation_record_count"] != 122
        or audit["excluded_locked_test_record_count"] != 139
        or audit["train_validation_transaction_overlap"] != 0
    ):
        raise ValueError("native temporal subgraph audit changed")
    curve_path = _artifact(root, record, "learning_curve")
    curve = json.loads(curve_path.read_text(encoding="utf-8"))
    if not isinstance(curve, list) or len(curve) != int(training["stopped_epoch"]):
        raise ValueError(f"native learning curve length mismatch: {record['experiment_id']}")
    values = np.asarray(
        [
            float(value)
            for row in cast(list[dict[str, Any]], curve)
            for value in (
                row["training_objective_mean"],
                row["validation_average_precision"],
                row["gradient_norm_mean_before_clip"],
            )
        ]
    )
    if not np.isfinite(values).all():
        raise ValueError(f"native curve is non-finite: {record['experiment_id']}")
    return identifiers, labels


def _validate_graph(root: Path, record: dict[str, Any]) -> tuple[str, str]:
    identifiers, labels, _, _ = _validate_predictions(root, record)
    dataset = cast(dict[str, Any], record["dataset"])
    if (
        dataset["feature_view"] != "STRICT_SOURCE_LOCAL_93"
        or dataset["source_local_feature_count"] != 93
        or dataset["source_aggregate_features_used"] is not False
        or dataset["transaction_identifier_used_as_feature"] is not False
        or dataset["native_time_step_used_as_feature"] is not False
    ):
        raise ValueError(f"graph feature contract mismatch: {record['experiment_id']}")
    firewall = cast(dict[str, Any], dataset["temporal_tensor_firewall"])
    if (
        firewall["test_split_indices_loaded"] is not False
        or firewall["post_validation_feature_rows_tensorized"] is not False
        or firewall["post_validation_labels_supervised"] is not False
        or firewall["post_training_feature_rows_tensorized_during_fit"] is not False
    ):
        raise ValueError(f"graph temporal tensor firewall failed: {record['experiment_id']}")
    training = cast(dict[str, Any], record["training"])
    if training["minimum_diagnostic_epochs"] != 100:
        raise ValueError("graph diagnostic floor changed")
    curve_path = _artifact(root, record, "learning_curve")
    curve = json.loads(curve_path.read_text(encoding="utf-8"))
    if not isinstance(curve, list) or len(curve) != int(training["stopped_epoch"]):
        raise ValueError(f"graph learning curve mismatch: {record['experiment_id']}")
    return identifiers, labels


def _validate_preservation(root: Path) -> int:
    manifest = _load(root / "evaluation_registry/phase25c/phase25ab_preservation_manifest.json")
    files = cast(dict[str, str], manifest["files"])
    for relative, expected in files.items():
        path = root / relative
        if not path.is_file() or sha256_file(path) != expected:
            raise ValueError(f"Phase 25A/25B preservation mismatch: {relative}")
    return len(files)


def validate(*, require_complete: bool) -> dict[str, Any]:
    """Validate Phase 25C records, scientific contracts, and reports."""
    root = project_root()
    load_native_config(root / "configs/models/phase25c/native_motif_and_rare.yaml")
    load_graph_config(root / "configs/models/phase25c/elliptic_graph_audit.yaml")
    preserved = _validate_preservation(root)
    paths = sorted((root / "evaluation_registry/phase25c/runs").glob("*.json"))
    failure_paths = [path for path in paths if path.name.endswith(".failure.json")]
    successful_paths = [path for path in paths if not path.name.endswith(".failure.json")]
    records = [_load(path) for path in successful_paths]
    native_keys: set[tuple[str, str, str, int]] = set()
    graph_keys: set[tuple[str, str, int]] = set()
    native_alignment: set[tuple[str, str]] = set()
    graph_alignment: set[tuple[str, str]] = set()
    full_initializations: dict[int, set[str]] = {}
    split_fingerprints: dict[str, set[str]] = {"amlsim": set(), "elliptic": set()}
    for record in records:
        validate_record(record, "phase25c_experiment")
        if record["test_partition_accessed"] is not False:
            raise ValueError(f"test access recorded: {record['experiment_id']}")
        split = cast(dict[str, Any], record["split"])
        if split["test_partition_loaded"] is not False:
            raise ValueError(f"test partition loaded: {record['experiment_id']}")
        selection = cast(dict[str, Any], record["selection"])
        if selection["test_labels_used"] is not False:
            raise ValueError(f"test labels used: {record['experiment_id']}")
        provenance = cast(dict[str, Any], record["provenance"])
        if stable_sha256(provenance["configuration"]) != record["configuration_fingerprint"]:
            raise ValueError(f"configuration fingerprint mismatch: {record['experiment_id']}")
        training = cast(dict[str, Any], record["training"])
        if (
            int(training["seed"]) not in SEEDS
            or training["maximum_epochs"] != 200
            or training["selection_metric"] != "validation_average_precision"
            or not math.isfinite(float(training["training_seconds"]))
        ):
            raise ValueError(f"training contract mismatch: {record['experiment_id']}")
        gpu = cast(dict[str, Any], record["gpu"])
        if gpu["requested"] != "cuda" or gpu["resolved"] != "cuda:0":
            raise ValueError(f"canonical CUDA contract failed: {record['experiment_id']}")
        if record["experiment_kind"] == "native_motif":
            model = cast(dict[str, Any], record["model"])
            native_key = (
                str(training["comparison"]),
                str(model["variant"]),
                str(training["loss"]),
                int(training["seed"]),
            )
            if native_key in native_keys:
                raise ValueError(f"duplicate native identity: {native_key}")
            native_keys.add(native_key)
            native_alignment.add(_validate_native(root, record))
            split_fingerprints["amlsim"].add(str(split["split_fingerprint"]))
            if model["variant"] == "full":
                full_initializations.setdefault(int(training["seed"]), set()).add(
                    str(model["initialization_fingerprint"])
                )
        else:
            model = cast(dict[str, Any], record["model"])
            graph_key = (str(model["name"]), str(model["topology"]), int(training["seed"]))
            if graph_key in graph_keys:
                raise ValueError(f"duplicate graph identity: {graph_key}")
            graph_keys.add(graph_key)
            graph_alignment.add(_validate_graph(root, record))
            split_fingerprints["elliptic"].add(str(split["split_fingerprint"]))
    if len(native_alignment) > 1 or len(graph_alignment) > 1:
        raise ValueError("prediction identifiers or labels vary across matched arms")
    if any(len(values) > 1 for values in full_initializations.values()):
        raise ValueError("full-backbone initialization differs across matched losses")
    if any(len(values) > 1 for values in split_fingerprints.values()):
        raise ValueError("split fingerprint varies within a dataset")

    summary = _load(root / "evaluation_registry/phase25c/benchmark_summary.json")
    matrix = cast(dict[str, Any], summary["matrix_completion"])
    graph_audit = _load(root / "evaluation_registry/phase25c/elliptic_graph_audit.json")
    dataset_audit = _load(root / "evaluation_registry/phase25c/dataset_consistency.json")
    if graph_audit["test_partition_accessed"] is not False:
        raise ValueError("graph audit opened the test partition")
    if (
        cast(dict[str, Any], dataset_audit["test_access"])["new_test_inference_performed"]
        is not False
    ):
        raise ValueError("dataset audit performed new test inference")
    missing_docs = [relative for relative in REQUIRED_DOCS if not (root / relative).is_file()]
    if missing_docs:
        raise FileNotFoundError(f"required Phase 25C reports missing: {missing_docs}")
    if require_complete:
        if failure_paths:
            raise ValueError(f"Phase 25C failure records exist: {len(failure_paths)}")
        for name in (
            "primary_motif_complete",
            "secondary_motif_complete",
            "rare_complete",
            "graph_controls_complete",
        ):
            if matrix[name] is not True:
                raise ValueError(f"incomplete Phase 25C matrix: {name}")
        if len(native_keys) != 35 or len(graph_keys) != 15:
            raise ValueError(
                f"complete matrix identity mismatch: native={len(native_keys)}, graph={len(graph_keys)}"
            )
        if graph_audit["status"] != "PASS":
            raise ValueError("graph audit remains partial")
    return {
        "status": "PASS",
        "require_complete": require_complete,
        "successful_records": len(records),
        "native_identities": len(native_keys),
        "graph_identities": len(graph_keys),
        "failure_records": len(failure_paths),
        "preserved_phase25ab_files": preserved,
        "matrix": matrix,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    print(json.dumps(validate(require_complete=bool(args.require_complete)), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
