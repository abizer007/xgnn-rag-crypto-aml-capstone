"""Checksum-bound prediction replay, experiment records and resumable seed aggregation."""

from __future__ import annotations

import importlib
import platform
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

from cetra_aml.schema_validation import validate_record

from .contracts import ROOT, Predictions, array_digest, check_binding, digest, read, write
from .metrics import metrics


def load_predictions(
    row: dict[str, Any], rows: list[dict[str, Any]], root: Path = ROOT
) -> tuple[Predictions, Any]:
    """Read only frozen binary-score artifacts; recover Phase6 labels by exact Phase5 IDs."""
    with np.load(check_binding(row["prediction"], root), allow_pickle=False) as arrays:
        key = next(
            k
            for k in (
                "transaction_id",
                "identifier_hash",
                "component_hash",
                "case_id_hash",
                "test_id",
                "test_tx_id",
                "ids",
            )
            if k in arrays.files
        )
        ids = arrays[key].astype(str)
        scores = arrays["probability" if "probability" in arrays.files else "test_score"].astype(
            np.float64
        )
        groups = arrays["time_step"].copy() if "time_step" in arrays.files else ids.copy()
        if "label" in arrays.files:
            labels = arrays["label"].copy()
        elif "test_label" in arrays.files:
            labels = arrays["test_label"].copy()
        else:
            reference = next(
                r for r in rows if r["model"].startswith("phase5_") and r["split"] == row["split"]
            )
            p, _ = load_predictions(reference, rows, root)
            if not np.array_equal(ids, p.ids):
                raise ValueError("Phase6 label reference IDs differ")
            labels = p.labels
    return Predictions(ids, labels, scores), groups


def resources() -> dict[str, Any]:
    """Measure process-lifetime peak working set, explicitly distinct from tracemalloc."""
    psutil = importlib.import_module("psutil")
    memory = psutil.Process().memory_info()
    return {
        "peak_ram_mib": getattr(memory, "peak_wset", memory.rss) / 2**20,
        "method": "PROCESS_LIFETIME_PEAK_WORKING_SET"
        if hasattr(memory, "peak_wset")
        else "RSS_SNAPSHOT_NOT_PEAK",
    }


def experiment(
    row: dict[str, Any],
    p: dict[str, Any],
    elapsed: float,
    result: dict[str, Any],
    root: Path = ROOT,
    *,
    failure: str = "SUCCEEDED",
) -> None:
    """Write a standard schema-validated experiment receipt for every executed cell."""
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()
    record = {
        "schema_version": "1.0.0",
        "experiment_id": result["run_id"],
        "hypothesis": "Task-specific predictive performance under the frozen Phase21 protocol",
        "changed_variable": "seed or frozen model; no test-based selection",
        "expected_observation": "Estimate performance, including null or negative findings",
        "stopping_rule": "one run per frozen cell; retain failures",
        "git_commit": commit,
        "configuration_checksum": p["fingerprint"],
        "dataset_checksum": row["dataset_fingerprint"],
        "split_identifier": row["split"],
        "feature_manifest_identifier": row["feature_fingerprint"],
        "seed": row["seed"],
        "model": row["model"],
        "loss": "UPSTREAM_FROZEN_CONFIGURATION",
        "imbalance_strategy": "UPSTREAM_FROZEN_CONFIGURATION",
        "calibration_method": "none_frozen_0.5",
        "hardware": platform.processor(),
        "software_environment": platform.python_version() + "; numpy " + np.__version__,
        "start_time": result.get("start_time", datetime.now(UTC).isoformat()),
        "elapsed_time": elapsed,
        "peak_ram": result.get("resources", resources())["peak_ram_mib"],
        "peak_vram": result.get("peak_allocated_mib", 0.0),
        "checkpoint_path": row["checkpoint"]["path"],
        "predictions_path": row["prediction"]["path"],
        "explanations_path": "UNAVAILABLE",
        "retrieval_outputs_path": "DEPENDENCY_BLOCKED",
        "metrics": result.get("metrics", {}),
        "failure_status": failure,
    }
    validate_record(record, "experiment_result.schema.json")
    write(root / f"evaluation_registry/phase21_runs/{result['run_id']}.json", record)


def replay(p: dict[str, Any], root: Path = ROOT) -> dict[str, Any]:
    """Recompute eligible raw-score metrics, preserving historical seed provenance."""
    import time

    output = root / "evaluation_registry/phase21_predictive_results.json"
    if output.exists():
        old = read(output)
        if old["protocol_fingerprint"] != p["fingerprint"]:
            raise ValueError("replay protocol mismatch")
        for r in old["results"]:
            check_binding(r["prediction"], root)
        return dict(old)
    results = []
    for row in p["predictions"]:
        if row["status"] != "ELIGIBLE":
            continue
        started = time.perf_counter()
        pred, _ = load_predictions(row, p["predictions"], root)
        r = {
            **row,
            "run_id": "phase21-replay-" + digest(row["id"])[:16],
            "status": "VALID",
            "provenance": "HISTORICAL_FROZEN_SCORES_RECOMPUTED_SINGLE_SEED_REFERENCE",
            "metrics": metrics(pred),
            "label_checksum": array_digest(pred.labels),
            "id_checksum": array_digest(pred.ids),
            "prediction_checksum": array_digest(pred.scores),
            "model_fingerprint": row["checkpoint"]["sha256"],
            "protocol_fingerprint": p["fingerprint"],
            "threshold_source": p["threshold_source"],
            "metric_registry_version": p["metric_registry_version"],
            "resources": resources(),
        }
        r["elapsed_seconds"] = time.perf_counter() - started
        experiment(row, p, r["elapsed_seconds"], r, root)
        results.append(r)
    value = {
        "schema_version": "1.0.0",
        "protocol_fingerprint": p["fingerprint"],
        "results": results,
    }
    write(output, value)
    return value


def aggregate_seeds(rows: list[dict[str, Any]], seeds: list[int]) -> dict[str, Any]:
    """Report every planned seed and withhold complete-study claims on failed cells."""
    if (
        len(seeds) != 5
        or len(set(seeds)) != 5
        or len({r["seed"] for r in rows}) != len(rows)
        or any(r["seed"] not in seeds for r in rows)
    ):
        raise ValueError("invalid five-seed registry")
    valid = [r for r in rows if r["status"] == "VALID"]
    values = [r["metrics"]["illicit_pr_auc"] for r in valid]
    return {
        "seeds": seeds,
        "completed_seeds": [r["seed"] for r in valid],
        "missing_or_failed_seeds": [s for s in seeds if s not in [r["seed"] for r in valid]],
        "status": "VALID" if len(valid) == 5 else "PARTIAL",
        "mean": float(np.mean(values)) if values else None,
        "std": float(np.std(values, ddof=1)) if len(values) > 1 else None,
        "median": float(np.median(values)) if values else None,
        "minimum": float(min(values)) if values else None,
        "maximum": float(max(values)) if values else None,
        "per_seed": rows,
    }
