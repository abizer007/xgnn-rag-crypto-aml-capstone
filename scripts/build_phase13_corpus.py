"""Prepare frozen local sources or validate existing Phase 13 artifacts offline."""

import argparse
import json
import platform
import subprocess
import time
import tracemalloc
from datetime import UTC, datetime

import jsonschema

from cetra_aml.knowledge.corpus_quality import validate
from cetra_aml.knowledge.preparation import PARENT_HASH, build, parser_fingerprint
from cetra_aml.knowledge.provenance import ROOT, freeze_json, read


def main() -> None:
    """Run the CPU-only build with a schema-validated, uniquely timestamped activity record."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        print(json.dumps(validate(real_local=args.real_local), indent=2))
        return
    if not args.real_local:
        parser.error(
            "building requires --real-local; ordinary fixtures run via pytest tests/test_phase13.py"
        )
    start = datetime.now(UTC)
    tick = time.perf_counter()
    tracemalloc.start()
    result = None
    failure = None
    try:
        result = build(created_at=start.isoformat())
    except Exception as exc:
        failure = type(exc).__name__
        raise
    finally:
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        end = datetime.now(UTC)
        record = {
            "schema_version": "1.0.0",
            "experiment_id": "phase13-" + start.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Frozen authoritative sources yield reproducible citation-addressable evidence.",
            "changed_variable": "deterministic corpus preparation",
            "expected_observation": "Complete source and anchor lineage",
            "stopping_rule": "Stop on missing/hash-mismatched sources or parser failure; no network fallback",
            "git_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            "configuration_checksum": parser_fingerprint(),
            "dataset_checksum": PARENT_HASH,
            "split_identifier": "NOT_APPLICABLE_FROZEN_SOURCE_CORPUS",
            "feature_manifest_identifier": "NOT_APPLICABLE",
            "seed": 0,
            "model": "NOT_APPLICABLE_DETERMINISTIC_PARSING",
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "NOT_APPLICABLE",
            "hardware": platform.machine() + "; CPU_ONLY",
            "software_environment": "Python " + platform.python_version(),
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "elapsed_time": time.perf_counter() - tick,
            "peak_ram": peak / 1024**2,
            "peak_ram_scope": "TRACEMALLOC_PYTHON_ALLOCATIONS_MIB_NOT_PROCESS_RSS",
            "peak_vram": 0,
            "checkpoint_path": "NOT_APPLICABLE",
            "predictions_path": "NOT_APPLICABLE",
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "NOT_APPLICABLE",
            "metrics": {
                "network_calls": 0,
                "llm_calls": 0,
                "embedding_calls": 0,
                "gpu_runs": 0,
                "model_inference": 0,
                "raw_downloads": 0,
                "ocr_calls": 0,
                "sources_parsed": result["sources_parsed"] if result else None,
                "sources_reused": result["sources_reused"] if result else None,
                "snapshot_fingerprint": result["snapshot"]["fingerprint"] if result else None,
            },
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {
                "snapshot": "knowledge_registry/phase13_normalized_snapshot.json",
                "exception_category": failure,
            },
            "phase_boundary": "PHASE_13_DETERMINISTIC_CORPUS_ONLY",
        }
        jsonschema.validate(
            record, read(ROOT / "src/cetra_aml/schemas/experiment_result.schema.json")
        )
        freeze_json(
            ROOT / "evaluation_registry/phase13_runs" / (record["experiment_id"] + ".json"), record
        )
    print(
        json.dumps(
            {
                "fingerprint": result["snapshot"]["fingerprint"],
                "sources_parsed": result["sources_parsed"],
                "sources_reused": result["sources_reused"],
            }
        )
    )


if __name__ == "__main__":
    main()
