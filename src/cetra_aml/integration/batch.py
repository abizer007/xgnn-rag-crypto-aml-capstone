"""Sequential case isolation, immutable run manifests and partial-pipeline profiling."""

from __future__ import annotations

import platform
import subprocess
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median
from typing import Any

from cetra_aml.integration.contracts import STAGES
from cetra_aml.integration.pipeline import process_case, resources
from cetra_aml.integration.storage import AuditLog, atomic_json, audit_events, batch_lock
from cetra_aml.knowledge.provenance import fingerprint
from cetra_aml.schema_validation import validate_record


def profile_batch(rows: list[dict[str, Any]], elapsed: float) -> dict[str, Any]:
    """Summarize executed stages only; P95 is withheld for fewer than twenty samples."""
    stages = {}
    for stage in STAGES:
        times = [
            p["elapsed_seconds"]
            for r in rows
            for p in r["profiles"]
            if p["stage"] == stage and p["elapsed_seconds"] is not None
        ]
        stages[stage] = {
            "sample_count": len(times),
            "mean_seconds": mean(times) if times else None,
            "median_seconds": median(times) if times else None,
            "p95_seconds": None,
            "p95_status": "NOT_REPORTED_N_BELOW_20",
            "executed": bool(times),
        }
    return {
        "schema_version": "1.0.0",
        "measurement_scope": "PARTIAL_END_TO_END_LATENCY_TO_PROVIDER_GATE",
        "stages": stages,
        "elapsed_seconds": elapsed,
        "cases_per_minute_executed_integration_only": len(rows) * 60 / elapsed if elapsed else None,
        "case_totals_seconds": {r["case_id"]: r["elapsed_seconds"] for r in rows},
        "cache_hits": sum(r["cache_hit"] for r in rows),
        "case_count": len(rows),
        "artifact_size_bytes": sum(r.get("artifact_size_bytes", 0) for r in rows),
        **resources(),
    }


def _run_batch(
    source: Any, root: Path, output: Path, *, case_id: str | None = None, resume: bool = True
) -> dict[str, Any]:
    """Run saved evidence sequentially; every attempt retains an experiment-schema record."""
    run_id = "phase19-" + uuid.uuid4().hex
    start, wall = datetime.now(UTC), time.perf_counter()
    audit = AuditLog(output / "audit.jsonl", run_id)
    cases = sorted(
        (c for c in source.cases if case_id is None or c["case_id"] == case_id),
        key=lambda c: c["case_id"],
    )
    if not cases:
        raise ValueError("UNKNOWN_CASE")
    rows = [process_case(source, c, output, audit, resume=resume) for c in cases]
    profile = profile_batch(rows, time.perf_counter() - wall)
    manifest = {
        "schema_version": "1.0.0",
        "run_id": run_id,
        "config_fingerprint": fingerprint(source.config),
        "expected_case_ids": [c["case_id"] for c in cases],
        "completed_count": sum(r["status"].startswith("COMPLETE") for r in rows),
        "partial_count": sum(r["status"].startswith("PARTIAL") for r in rows),
        "failed_count": sum(r["status"].startswith("FAILED") for r in rows),
        "cache_hits": sum(r["cache_hit"] for r in rows),
        "records": rows,
        "fixture_only": source.fixture,
        "profiling": profile,
    }
    audit.emit(
        None,
        "batch",
        "BATCH_COMPLETED",
        "PARTIAL"
        if manifest["partial_count"]
        else "FAILED"
        if manifest["failed_count"]
        else "COMPLETE",
        fingerprint(source.config),
        fingerprint(manifest),
    )
    manifest["audit_event_count"] = len(audit_events(output / "audit.jsonl"))
    manifest["audit_head"] = audit.events[-1]["event_hash"]
    atomic_json(output / "runs" / (run_id + ".json"), manifest)
    experiment = {
        "schema_version": "1.0.0",
        "experiment_id": run_id,
        "hypothesis": "H19.3-H19.6 saved-artifact integration only",
        "changed_variable": "Integration orchestration; frozen scientific inputs unchanged",
        "expected_observation": "Partial packages retaining explicit provider blocker",
        "stopping_rule": "Case failure isolated; no model retries or inference",
        "git_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "configuration_checksum": fingerprint(source.config),
        "dataset_checksum": source.case_hash,
        "split_identifier": "FROZEN_PHASE15_CASES_NO_NEW_SPLIT",
        "feature_manifest_identifier": "PHASE15_SAVED_EVIDENCE",
        "seed": 42,
        "model": "NONE_SAVED_ARTIFACT_BINDING",
        "loss": "NOT_APPLICABLE",
        "imbalance_strategy": "NOT_APPLICABLE",
        "calibration_method": "SAVED_PHASE11_NO_REFIT",
        "hardware": platform.machine() + " CPU; no accelerator called",
        "software_environment": "Python " + platform.python_version(),
        "start_time": start.isoformat(),
        "elapsed_time": profile["elapsed_seconds"],
        "peak_ram": (profile["peak_process_ram_bytes"] / 1048576)
        if profile["peak_process_ram_bytes"] is not None
        else -1,
        "peak_vram": 0,
        "checkpoint_path": str(output),
        "predictions_path": "SAVED_PHASE15",
        "explanations_path": "SAVED_PHASE15",
        "retrieval_outputs_path": "SAVED_PHASE15",
        "metrics": {
            "partial_packages": manifest["partial_count"],
            "failed_cases": manifest["failed_count"],
        },
        "failure_status": "FAILED" if manifest["failed_count"] else "SUCCEEDED",
        "artifacts": {
            "manifest": str(output / "runs" / (run_id + ".json")),
            "scientific_status": "SCIENTIFIC_INTEGRATION_PENDING",
            "fixture_only": source.fixture,
        },
    }
    validate_record(experiment, "experiment_result")
    atomic_json(root / "evaluation_registry/phase19_runs" / (run_id + ".json"), experiment)
    return manifest


def run_batch(
    source: Any, root: Path, output: Path, *, case_id: str | None = None, resume: bool = True
) -> dict[str, Any]:
    """Acquire exclusive output ownership before touching packages or the audit log."""
    start, wall = datetime.now(UTC), time.perf_counter()
    try:
        with batch_lock(output):
            return _run_batch(source, root, output, case_id=case_id, resume=resume)
    except Exception as exc:
        failure_id = "phase19-failed-" + uuid.uuid4().hex
        record = {
            "schema_version": "1.0.0",
            "experiment_id": failure_id,
            "hypothesis": "H19.5 single-writer audit integrity",
            "changed_variable": "Batch attempt",
            "expected_observation": "Fail closed on concurrent writer or damaged audit",
            "stopping_rule": "Stop batch without repairing history or substituting evidence",
            "git_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(),
            "configuration_checksum": fingerprint(source.config),
            "dataset_checksum": source.case_hash,
            "split_identifier": "FROZEN_PHASE15_CASES_NO_NEW_SPLIT",
            "feature_manifest_identifier": "PHASE15_SAVED_EVIDENCE",
            "seed": 42,
            "model": "NONE_SAVED_ARTIFACT_BINDING",
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "SAVED_PHASE11_NO_REFIT",
            "hardware": platform.machine() + " CPU",
            "software_environment": platform.python_version(),
            "start_time": start.isoformat(),
            "elapsed_time": time.perf_counter() - wall,
            "peak_ram": -1,
            "peak_vram": 0,
            "checkpoint_path": str(output),
            "predictions_path": "SAVED_PHASE15",
            "explanations_path": "SAVED_PHASE15",
            "retrieval_outputs_path": "SAVED_PHASE15",
            "metrics": {},
            "failure_status": "FAILED",
            "artifacts": {"error_code": str(exc).split(":", 1)[0], "fixture_only": source.fixture},
        }
        validate_record(record, "experiment_result")
        atomic_json(root / "evaluation_registry/phase19_runs" / (failure_id + ".json"), record)
        raise
