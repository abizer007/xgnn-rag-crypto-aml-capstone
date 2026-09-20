"""Checkpointed capability-aware pipeline with isolated failures and measured stages."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from cetra_aml.integration.contracts import STAGES, Evidence, Status
from cetra_aml.integration.package import make_package, validate_package
from cetra_aml.integration.sources import input_fingerprint
from cetra_aml.integration.storage import AuditLog, atomic_json
from cetra_aml.knowledge.provenance import fingerprint, read, require
from cetra_aml.knowledge.report_safety import evaluate_report


def resources() -> dict[str, Any]:
    """Report OS process peak working set if provided; no GPU API is called."""
    try:
        import psutil  # type: ignore[import-untyped]

        memory = psutil.Process().memory_info()
        return {
            "peak_process_ram_bytes": getattr(memory, "peak_wset", None),
            "rss_bytes": memory.rss,
            "ram_scope": "PROCESS_LIFETIME_PEAK_NOT_STAGE_INCREMENT",
            "cuda_allocated_bytes": None,
            "cuda_reserved_bytes": None,
            "gpu_status": "NOT_EXECUTED",
        }
    except (ImportError, OSError):
        return {
            "peak_process_ram_bytes": None,
            "rss_bytes": None,
            "ram_scope": "UNAVAILABLE",
            "cuda_allocated_bytes": None,
            "cuda_reserved_bytes": None,
            "gpu_status": "NOT_EXECUTED",
        }


def stage_value(stage: str, case: dict[str, Any], values: dict[str, Any], source: Any) -> Evidence:
    """Dispatch only saved-artifact operations and fixture-restricted report execution."""
    if stage == "artifact_loading":
        return Evidence(Status.SUPPORTED, source.verify_case(case))
    if stage == "prediction":
        return source.detection(case)  # type: ignore[no-any-return]
    if stage == "governance":
        return source.governance(case)  # type: ignore[no-any-return]
    if stage == "explanation":
        return Evidence(Status.SUPPORTED, source.explanation(case))
    if stage == "query_alignment":
        return Evidence(Status.SUPPORTED, source.alignment(case))
    if stage == "retrieval":
        return Evidence(Status.SUPPORTED, source.retrieval(case))
    if stage == "investigation_context":
        return Evidence(Status.SUPPORTED, source.context(case, values["retrieval"]["value"]))
    if stage == "report":
        return source.report(values["investigation_context"]["value"]["context"])  # type: ignore[no-any-return]
    if stage == "report_safety":
        if values["report"]["value"] is None:
            return Evidence(Status.NOT_APPLICABLE, reason="NOT_APPLICABLE_NO_REPORT")
        assessment = evaluate_report(
            values["report"]["value"], values["investigation_context"]["value"]["context"]
        )
        require(
            assessment["schema_valid"] and assessment["action"] != "BLOCK_REPORT",
            "SAFETY_BLOCK_REPORT",
        )
        return Evidence(Status.SUPPORTED, assessment)
    raise ValueError("UNKNOWN_STAGE")


def process_case(
    source: Any,
    case: dict[str, Any],
    output: Path,
    audit: AuditLog,
    *,
    resume: bool = True,
    interrupt_after: str | None = None,
) -> dict[str, Any]:
    """Reuse verified checkpoints, retain earlier evidence and reject stale packages."""
    cid = case["case_id"]
    require(cid.replace("-", "").isalnum(), "UNSAFE_CASE_ID")
    input_hash = input_fingerprint(source, case)
    directory = output / cid
    package_path = directory / "package.json"
    values: dict[str, Any] = {}
    profiles: list[dict[str, Any]] = []
    audit.emit(cid, "pipeline", "PIPELINE_STARTED", "STARTED", input_hash)
    stage = "artifact_loading"
    started = time.perf_counter()
    try:
        # Verify even on cache hits: cached packages never mask changed local parents.
        source.verify_case(case)
        if package_path.exists():
            package = read(package_path)
            validate_package(package, input_hash)
            audit.emit(
                cid,
                "package_serialization",
                "CACHE_HIT",
                package["content"]["pipeline_status"],
                input_hash,
                package["content_hash"],
            )
            return {
                "case_id": cid,
                "dataset": case["dataset"],
                "cache_hit": True,
                "status": package["content"]["pipeline_status"],
                "package_id": package["package_id"],
                "package_hash": package["content_hash"],
                "package_path": str(package_path),
                "final_stage": "PACKAGE_FINALIZED",
                "profiles": [],
                "reused_stages": [],
                "elapsed_seconds": time.perf_counter() - started,
                "artifact_size_bytes": package_path.stat().st_size,
            }
        reused = []
        for stage in STAGES[:-1]:
            checkpoint = directory / (stage + ".checkpoint.json")
            require(resume or not checkpoint.exists(), "CHECKPOINT_EXISTS_USE_RESUME")
            dependency_hash = fingerprint({"input": input_hash, "earlier": values})
            if resume and checkpoint.exists():
                saved = read(checkpoint)
                require(saved["input_fingerprint"] == dependency_hash, "STALE_CHECKPOINT_INPUT")
                require(
                    saved["output_fingerprint"] == fingerprint(saved["result"]), "CHECKPOINT_HASH"
                )
                values[stage] = saved["result"]
                reused.append(stage)
                audit.emit(
                    cid,
                    stage,
                    "PIPELINE_RESUMED",
                    saved["result"]["status"],
                    dependency_hash,
                    saved["output_fingerprint"],
                    parent_run_id=saved["run_id"],
                )
                continue
            clock_start = datetime.now(UTC).isoformat()
            wall, cpu = time.perf_counter(), time.process_time()
            result = stage_value(stage, case, values, source).record()
            duration, cpu_duration = time.perf_counter() - wall, time.process_time() - cpu
            executed = not (
                (stage == "report" and result["status"] == Status.PROVIDER_BLOCKED)
                or (stage == "report_safety" and result["value"] is None)
            )
            profile = {
                "stage": stage,
                "status": result["status"],
                "measurement_status": "EXECUTED"
                if executed
                else "NOT_EXECUTED_PROVIDER_BLOCKED"
                if stage == "report"
                else "NOT_APPLICABLE_NO_REPORT",
                "start_time": clock_start if executed else None,
                "end_time": datetime.now(UTC).isoformat() if executed else None,
                "elapsed_seconds": duration if executed else None,
                "cpu_seconds": cpu_duration if executed else None,
                "input_fingerprint": dependency_hash,
                "output_fingerprint": fingerprint(result),
                "dependency_status": {k: v["status"] for k, v in values.items()},
                "error_code": result["reason"],
                "cache_hit": False,
                **resources(),
            }
            profiles.append(profile)
            atomic_json(
                checkpoint,
                {
                    "run_id": audit.run_id,
                    "stage": stage,
                    "input_fingerprint": dependency_hash,
                    "output_fingerprint": fingerprint(result),
                    "result": result,
                },
            )
            values[stage] = result
            audit.emit(
                cid,
                stage,
                "STAGE_COMPLETED"
                if result["status"] == Status.SUPPORTED
                else "CAPABILITY_UNAVAILABLE",
                result["status"],
                dependency_hash,
                fingerprint(result),
                profile["elapsed_seconds"],
                result["reason"],
            )
            if interrupt_after == stage:
                raise OSError("INJECTED_INTERRUPTION")
        stage = "package_serialization"
        wall, cpu = time.perf_counter(), time.process_time()
        stamp = datetime.now(UTC).isoformat()
        package = make_package(case, values, source, input_hash)
        atomic_json(package_path, package)
        profiles.append(
            {
                "stage": stage,
                "status": "SUPPORTED",
                "measurement_status": "EXECUTED",
                "start_time": stamp,
                "end_time": datetime.now(UTC).isoformat(),
                "elapsed_seconds": time.perf_counter() - wall,
                "cpu_seconds": time.process_time() - cpu,
                "input_fingerprint": input_hash,
                "output_fingerprint": package["content_hash"],
                "dependency_status": {k: v["status"] for k, v in values.items()},
                "error_code": None,
                "cache_hit": False,
                **resources(),
            }
        )
        audit.emit(
            cid,
            stage,
            "PACKAGE_WRITTEN",
            package["content"]["pipeline_status"],
            input_hash,
            package["content_hash"],
            profiles[-1]["elapsed_seconds"],
        )
        return {
            "case_id": cid,
            "dataset": case["dataset"],
            "cache_hit": False,
            "status": package["content"]["pipeline_status"],
            "package_id": package["package_id"],
            "package_hash": package["content_hash"],
            "package_path": str(package_path),
            "final_stage": "PACKAGE_FINALIZED",
            "profiles": profiles,
            "reused_stages": reused,
            "elapsed_seconds": time.perf_counter() - started,
            "artifact_size_bytes": package_path.stat().st_size,
        }
    except Exception as exc:
        # Preserve exact missing artifact in local failure, never arbitrary text in audit.
        code = (
            str(exc).split(":", 1)[0]
            if isinstance(exc, (ValueError, OSError))
            else type(exc).__name__
        )
        status = (
            "FAILED_ARTIFACT_MISMATCH"
            if "CHECKSUM" in code or "STALE" in code
            else "FAILED_RUNTIME"
        )
        audit.emit(cid, stage, "STAGE_FAILED", status, input_hash, error=code)
        failure = {
            "case_id": cid,
            "dataset": case["dataset"],
            "status": status,
            "cache_hit": False,
            "error_code": code,
            "final_stage": stage,
            "profiles": profiles,
            "elapsed_seconds": time.perf_counter() - started,
            "retained_stages": list(values),
            "package_hash": None,
            "package_id": None,
        }
        atomic_json(directory / (audit.run_id + ".failure.json"), {**failure, "detail": str(exc)})
        return failure
