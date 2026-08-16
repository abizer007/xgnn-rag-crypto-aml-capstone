"""Freeze aggregate, non-model Phase 4 smoke evidence for version control."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from cetra_aml.data.integrity import sha256_file, stable_sha256
from cetra_aml.data.local import atomic_write_text

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Summarize schema-valid local experiment records without copying large artifacts."""
    records: list[dict[str, Any]] = []
    for path in sorted((ROOT / "experiments" / "registry").glob("phase4-smoke-*.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        if result.get("failure_status") != "SUCCEEDED" or result.get("profile") != "smoke":
            continue
        test = result["metrics"]["test"]
        validation = result["metrics"]["validation"]
        view = str(result["feature_manifest_identifier"]).split(":")[1]
        split = str(result["split_identifier"]).split(":")[1]
        records.append(
            {
                "experiment_id": result["experiment_id"],
                "model": result["model"],
                "model_family": result["model_family"],
                "feature_view": view,
                "split": split,
                "seed": result["seed"],
                "full_data_result": result["full_data_result"],
                "validation_illicit_pr_auc": validation["illicit_pr_auc"],
                "test_illicit_pr_auc": test["illicit_pr_auc"],
                "test_illicit_f1": test["illicit_f1"],
                "test_recall": test["recall"],
                "test_precision": test["precision"],
                "test_support": test["support_by_class"],
                "partition_metadata": result["partition_metadata"],
                "configuration_checksum": result["configuration_checksum"],
                "preprocessing_hash": result["preprocessing_hash"],
                "result_record_checksum": sha256_file(path),
            }
        )
    expected = 19
    if len(records) != expected:
        raise ValueError(f"expected {expected} successful smoke records, found {len(records)}")
    document: dict[str, Any] = {
        "schema_version": "1.0.0",
        "phase": 4,
        "scope": "DETERMINISTIC_SUBSAMPLED_SMOKE_EVIDENCE_NOT_FULL_DATA_RESULTS",
        "dataset_identifier": "amlsim",
        "prediction_task": "amlsim_transaction_alert_membership_v1",
        "seed": 42,
        "row_limits": {"train": 10000, "validation": 5000, "test": 5000},
        "result_count": len(records),
        "results": records,
        "limitations": [
            "These runs validate implementation and reproducibility contracts; they are not full-data benchmark claims.",
            "The rare positive support in each sampled validation/test partition is very small.",
            "No probability output is calibrated.",
            "No five-seed or formal statistical protocol was run.",
        ],
        "phase_boundary": "NO_GRAPH_MESSAGE_PASSING_NO_CALIBRATION_NO_EXPLAINERS",
    }
    document["evidence_checksum"] = stable_sha256(document)
    output = ROOT / "evaluation_registry" / "phase4_smoke_evidence.json"
    atomic_write_text(output, json.dumps(document, indent=2, sort_keys=True) + "\n")
    print(f"Frozen {len(records)} Phase 4 smoke summaries to {output.relative_to(ROOT)}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
