"""Freeze compact tracked evidence from ignored full-data Phase 5 run records."""

from __future__ import annotations

import json

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.schema_validation import validate_record


def main() -> int:
    """Write deterministic single-seed aggregate evidence for the ten canonical runs."""
    root = project_root()
    records = []
    for path in sorted((root / "experiments" / "registry").glob("phase5-full-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        validate_record(record, "phase5_experiment")
        if record["status"] != "SUCCEEDED" or record["full_data_result"] is not True:
            continue
        metrics = record["metrics"]["test"]
        records.append(
            {
                "experiment_id": record["experiment_id"],
                "source_record_sha256": sha256_file(path),
                "task_id": record["task_id"],
                "model_name": record["model_name"],
                "split_id": record["split_id"],
                "status": record["status"],
                "full_data_result": True,
                "parameter_count": record["model_metadata"]["parameter_count"],
                "best_epoch": record["best_epoch"],
                "elapsed_time_seconds": record["elapsed_time_seconds"],
                "training_runtime_seconds": record["training_runtime_seconds"],
                "peak_ram_megabytes": record["peak_ram_megabytes"],
                "peak_vram_megabytes": record["peak_vram_megabytes"],
                "device": record["device"],
                "checkpoint_sha256": record["checkpoint"]["sha256"],
                "dataset_checksum": record["dataset_checksum"],
                "prepared_artifact_checksum": record["prepared_artifact_checksum"],
                "graph_manifest_fingerprint": record["graph_manifest_fingerprint"],
                "model_configuration_checksum": record["model_configuration_checksum"],
                "feature_fingerprint": record["feature_fingerprint"],
                "split_fingerprint": record["split_fingerprint"],
                "leakage_status": record["leakage_audit"]["status"],
                "test_metrics": {
                    key: metrics[key]
                    for key in (
                        "illicit_pr_auc",
                        "roc_auc",
                        "precision",
                        "recall",
                        "illicit_f1",
                        "accuracy",
                        "confusion_matrix",
                        "support_by_class",
                        "positive_prediction_count",
                        "loss",
                    )
                },
            }
        )
        frozen_metrics = records[-1]["test_metrics"]
        frozen_metrics["f1"] = frozen_metrics["illicit_f1"]
        frozen_metrics["minority_precision"] = frozen_metrics["precision"]
        frozen_metrics["minority_recall"] = frozen_metrics["recall"]
        frozen_metrics["minority_f1"] = frozen_metrics["illicit_f1"]
        frozen_metrics["predicted_positive_count"] = frozen_metrics["positive_prediction_count"]
        frozen_metrics["actual_positive_count"] = frozen_metrics["support_by_class"]["positive"]
    expected = {
        (model, split)
        for model in ("gcn", "graphsage", "gat", "gin", "skip_gcn")
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    }
    actual = {(record["model_name"], record["split_id"]) for record in records}
    if actual != expected or len(records) != 10:
        raise RuntimeError(f"expected ten unique full Phase 5 runs; found {len(records)}")
    payload = {
        "schema_version": "1.0.0",
        "phase": 5,
        "scope": "FULL_REGISTERED_AMLSIM_SINGLE_SEED_BASELINES",
        "seed": 42,
        "run_count": len(records),
        "runs": records,
        "claim_limits": [
            "Single-seed architecture baselines are not a final comparative study.",
            "Accuracy is diagnostic only; illicit PR-AUC is primary.",
            "AMLSim alert membership is not independently adjudicated criminal conduct.",
            "No calibration, explanation, temporal message passing or significance testing is claimed.",
        ],
    }
    validate_record(payload, "phase5_evidence")
    output = root / "evaluation_registry" / "phase5_evidence.json"
    atomic_write_text(output, json.dumps(payload, indent=2, sort_keys=True) + "\n")
    print(f"Frozen {len(records)} full Phase 5 runs to {output.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
