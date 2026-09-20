"""Register schema-valid run wrappers from existing MDA-F evidence without rerunning models."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from cetra_aml.data.local import atomic_write_text  # noqa: E402


def main() -> int:
    """Export metadata wrappers and explicitly retain unmeasured fields as unknown."""

    def read(name: str) -> Any:
        return json.loads((ROOT / "evaluation_registry" / name).read_text())

    evidence = read("mda_f_evidence.json")
    edge = read("mda_f_edge_isolation.json")
    concentration = read("mda_f_predictive_concentration.json")
    frozen = yaml.safe_load((ROOT / "evaluation_registry/mda_f_frozen_configs.yaml").read_text())
    schema = json.loads((ROOT / "src/cetra_aml/schemas/experiment_result.schema.json").read_text())
    rows: list[dict[str, Any]] = []
    for result in evidence["canonical_results"]:
        rows.append(
            {
                "id": result["candidate_id"],
                "model": result["implementation_model_class"],
                "metrics": result["metrics"],
                "seconds": result["runtime"]["inference_seconds"],
                "vram": result["runtime"]["peak_allocated_vram_bytes"],
                "seed": 42,
                "partition": "test",
                "predictions": result["prediction_artifact"]["path"],
                "checkpoint": next(
                    c["artifact"]["path"]
                    for c in frozen["candidates"]
                    if c["candidate_id"] == result["candidate_id"]
                ),
                "config": result["configuration_fingerprint"],
            }
        )
    for trial in edge["node_only_trials"]:
        rows.append(
            {
                "id": f"node-only-s{trial['seed']}",
                "model": "SparseSubgraphClassifier",
                "metrics": trial["validation_metrics"],
                "seconds": trial["training_seconds"] + trial["inference_seconds"],
                "vram": trial["validation_metrics"]["resource_profile"][
                    "peak_allocated_vram_bytes"
                ],
                "seed": trial["seed"],
                "partition": "validation",
                "predictions": "NOT_PERSISTED_NONCANONICAL_DEVELOPMENT",
                "checkpoint": trial.get("checkpoint", {}).get(
                    "path", "NOT_PERSISTED_NONCANONICAL_SEED"
                ),
                "config": trial["config_fingerprint"],
            }
        )
    for trial in concentration["top_k_diagnostics"]:
        if trial["view"] == "all":
            continue  # Historical MDA-E evidence, not a new MDA-F run.
        rows.append(
            {
                "id": trial["view"],
                "model": "HistGradientBoostingClassifier",
                "metrics": {
                    "illicit_pr_auc": trial["validation_pr_auc"],
                    "roc_auc": trial["validation_roc_auc"],
                },
                "seconds": trial["training_seconds"],
                "vram": 0,
                "seed": 42,
                "partition": "validation",
                "predictions": "NOT_PERSISTED_DIAGNOSTIC_ONLY",
                "checkpoint": "NOT_PERSISTED_DIAGNOSTIC_ONLY",
                "config": frozen["configuration_file_sha256"],
            }
        )
    output = ROOT / "experiments/registry/mda_f"
    registered: list[dict[str, Any]] = []
    for row in rows:
        record = {
            "schema_version": "1.0.0",
            "experiment_id": "mda-f-" + row["id"],
            "hypothesis": "MDA-F fixed-protocol representation confirmation and concentration audit",
            "changed_variable": "preregistered representation or diagnostic field subset",
            "expected_observation": "empirical evidence without a required favorable result",
            "stopping_rule": "registered budget; canonical tests exactly once; no metric-driven rerun",
            "git_commit": evidence["commit"],
            "configuration_checksum": row["config"],
            "dataset_checksum": frozen["context_fingerprint"],
            "split_identifier": "elliptic2_subgraph_random_v1",
            "feature_manifest_identifier": frozen["preprocessing_fingerprint"],
            "seed": row["seed"],
            "model": row["model"],
            "loss": "BCEWithLogitsLoss"
            if "Classifier" in row["model"] and "Gradient" not in row["model"]
            else "log_loss",
            "imbalance_strategy": "train-derived class balance",
            "calibration_method": "NONE",
            "hardware": "RTX 4050 Laptop GPU cuda:0 for neural; CPU for HGB",
            "software_environment": "Python 3.12.13; torch 2.8.0+cu128; CUDA runtime 12.8",
            "start_time": "UNKNOWN_NOT_RECORDED_BY_ORIGINAL_STAGE",
            "elapsed_time": row["seconds"],
            "peak_ram": -1,
            "peak_vram": row["vram"],
            "peak_ram_scope": "UNMEASURED_MINUS_ONE_SENTINEL; elapsed is training-only for concentration and inference-only for canonical",
            "checkpoint_path": row["checkpoint"],
            "predictions_path": row["predictions"],
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "NOT_APPLICABLE",
            "metrics": row["metrics"],
            "failure_status": "SUCCEEDED",
            "partition_metadata": {
                "partition": row["partition"],
                "metadata_registration": "POST_RUN_FROM_PERSISTED_EVIDENCE_NO_RERUN",
            },
        }
        jsonschema.Draft202012Validator(schema).validate(record)
        registered.append(record)
        atomic_write_text(
            output / f"{record['experiment_id']}.json", json.dumps(record, indent=2) + "\n"
        )
    atomic_write_text(
        ROOT / "evaluation_registry/mda_f_experiment_records.json",
        json.dumps({"schema_version": "1.0.0", "records": registered}, indent=2) + "\n",
    )
    telemetry = {
        "schema_version": "1.0.0",
        "sprint_id": "MDA_F",
        "representation_audit_seconds": read("mda_f_representation_audit.json")["runtime_seconds"],
        "concentration_and_provenance_seconds": concentration["runtime_seconds"],
        "development_neural_train_and_validation_seconds": evidence["compute"][
            "development_gpu_seconds"
        ],
        "canonical_inference_seconds": evidence["compute"]["canonical_inference_seconds"],
        "peak_development_allocated_vram_bytes": max(
            t["validation_metrics"]["resource_profile"]["peak_allocated_vram_bytes"]
            for t in edge["node_only_trials"]
        ),
        "peak_development_reserved_vram_bytes": max(
            t["validation_metrics"]["resource_profile"]["peak_reserved_vram_bytes"]
            for t in edge["node_only_trials"]
        ),
        "oom_count": 0,
        "cache_rebuild_seconds": 0,
        "unmeasured": [
            "whole-sprint wall time",
            "peak RAM",
            "per-run start timestamps",
            "train/validation export wall time",
        ],
        "optimizer_cuda_scope": "Adam exp_avg and exp_avg_sq plus parameters, gradients and loss. Scalar step counter may be CPU in non-capturable Adam; not CPU fallback.",
        "canonical_f1_cuda_flags_scope": "loss/gradient/optimizer flags describe training lineage; canonical inference itself has no backward pass. edge_features_cuda=false is not applicable for selected node-only F1.",
        "experiment_records": len(rows),
    }
    telemetry["measured_stage_seconds_sum"] = sum(
        telemetry[k]
        for k in (
            "representation_audit_seconds",
            "concentration_and_provenance_seconds",
            "development_neural_train_and_validation_seconds",
            "canonical_inference_seconds",
        )
    )
    atomic_write_text(
        ROOT / "evaluation_registry/mda_f_compute_audit.json",
        json.dumps(telemetry, indent=2) + "\n",
    )
    print(f"Registered {len(rows)} schema-valid MDA-F experiment records; no inference rerun")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
