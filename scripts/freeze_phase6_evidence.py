"""Freeze compact tracked evidence from full-data Phase 6 run records."""

from __future__ import annotations

import json

from cetra_aml.data.integrity import sha256_file
from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.schema_validation import validate_record


def main() -> int:
    """Write deterministic evidence for the eight canonical Phase 6 downstream runs."""
    root = project_root()
    records = []
    for path in sorted((root / "experiments" / "registry").glob("phase6-full-*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        validate_record(record, "phase6_experiment")
        if record["status"] != "SUCCEEDED" or record["full_data_result"] is not True:
            continue
        metrics = record["metrics"]["test"]
        compact = {
            "experiment_id": record["experiment_id"],
            "source_record_sha256": sha256_file(path),
            "task_id": record["task_id"],
            "model_name": record["model_name"],
            "split_id": record["split_id"],
            "status": record["status"],
            "full_data_result": True,
            "parameter_count": record["model_metadata"]["parameter_count"],
            "encoder_parameter_count": record["model_metadata"]["encoder_parameter_count"],
            "best_epoch": record["best_epoch"],
            "elapsed_time_seconds": record["elapsed_time_seconds"],
            "training_runtime_seconds": record["training_runtime_seconds"],
            "pretraining_runtime_seconds": record["pretraining_runtime_seconds"],
            "peak_ram_megabytes": record["peak_ram_megabytes"],
            "device": record["device"],
            "checkpoint_sha256": record["checkpoint"]["sha256"],
            "model_configuration_checksum": record["model_configuration_checksum"],
            "feature_fingerprint": record["feature_fingerprint"],
            "split_fingerprint": record["split_fingerprint"],
            "leakage_status": record["leakage_audit"]["status"],
            "temporal_policy": record["temporal_policy"],
            "wavelet_policy": record["wavelet_policy"],
            "contrastive_pretraining": record["contrastive_pretraining"],
            "performance": record["performance"],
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
        compact["test_metrics"]["f1"] = compact["test_metrics"]["illicit_f1"]
        compact["test_metrics"]["actual_positive_count"] = compact["test_metrics"][
            "support_by_class"
        ]["positive"]
        records.append(compact)
    expected = {
        (model, split)
        for model in (
            "temporal_gnn",
            "temporal_transformer",
            "wavelet_temporal",
            "contrastive_temporal",
        )
        for split in ("amlsim_stratified_random_v1", "amlsim_temporal_v1")
    }
    actual = {(record["model_name"], record["split_id"]) for record in records}
    if actual != expected or len(records) != 8:
        raise RuntimeError(f"expected eight unique full Phase 6 runs; found {len(records)}")
    payload = {
        "schema_version": "1.0.0",
        "phase": 6,
        "scope": "FULL_REGISTERED_AMLSIM_SINGLE_SEED_TEMPORAL_FOUNDATION",
        "seed": 42,
        "run_count": len(records),
        "runs": records,
        "claim_limits": [
            "Single-seed functionality evidence is not a final comparative study.",
            "Accuracy is diagnostic only; illicit PR-AUC is primary.",
            "The wavelet model is paper-inspired and not an exact reproduction.",
            "In-batch negatives can include latent false negatives.",
            "No general superiority, calibration, explanation, or significance claim is made.",
        ],
    }
    validate_record(payload, "phase6_evidence")
    output = root / "evaluation_registry" / "phase6_evidence.json"
    atomic_write_text(output, json.dumps(payload, indent=2, sort_keys=True, default=str) + "\n")
    print(f"Frozen {len(records)} full Phase 6 runs to {output.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
