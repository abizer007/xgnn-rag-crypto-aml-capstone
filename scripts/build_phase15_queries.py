"""Resume-safe Phase15 orchestration; no training, label selection, or downloads."""

import argparse
import json
import platform
import subprocess
import time
import tracemalloc
from datetime import UTC, datetime

from cetra_aml.knowledge.provenance import ROOT, fingerprint, freeze_json, read
from cetra_aml.knowledge.query_benchmark import CAPABILITIES, build_cases
from cetra_aml.knowledge.query_execution import execute, freeze, pool
from cetra_aml.schema_validation import validate_record

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true", required=True)
    for mode in (
        "audit-capabilities",
        "select-cases",
        "build-queries",
        "freeze",
        "run-primary",
        "run-secondary-routes",
        "build-phase16-pool",
        "report",
    ):
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    started = datetime.now(UTC)
    timer = time.perf_counter()
    tracemalloc.start()
    failure = None
    outcome = None
    try:
        if args.audit_capabilities:
            outcome = CAPABILITIES
        elif args.select_cases:
            cases, _ = build_cases()
            outcome = {"eligible_selected": len(cases)}
        else:
            freeze()
            if args.run_primary or args.run_secondary_routes:
                result = execute()
                outcome = {"method_runs": len(result["payload"]["records"])}
            elif args.build_phase16_pool:
                result = pool()
                outcome = {k: v for k, v in result["payload"].items() if k != "records"}
            elif args.report:
                from cetra_aml.knowledge.query_reporting import report

                outcome = report()
            else:
                outcome = {"status": "FROZEN"}
        print(json.dumps(outcome, indent=2))
    except Exception as exc:
        failure = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        import torch

        record = {
            "schema_version": "1.0.0",
            "experiment_id": "phase15-" + started.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Capability-aware queries preserve evidence and citation lineage",
            "changed_variable": "Query information and explicit evidence route",
            "expected_observation": "Frozen deterministic queries and blinded unjudged pools",
            "stopping_rule": "Fail on capability, fingerprint, token or lineage violation",
            "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "configuration_checksum": fingerprint(read(ROOT / "configs/retrieval/phase14.json")),
            "dataset_checksum": "b40d2fa2c56e9de273997aecc76c03a6e71117b862dac2ac02f26b6b24c3c713",
            "split_identifier": "SAVED_TEST_CASES_AND_SYNTHETIC_SOURCE_MOTIFS",
            "feature_manifest_identifier": "knowledge_registry/phase15_cases.json",
            "seed": 0,
            "model": "Frozen ModernBERT and BGE",
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "SAVED_PHASE11_ONLY",
            "hardware": torch.cuda.get_device_name() if torch.cuda.is_available() else "CPU",
            "software_environment": "Python " + platform.python_version(),
            "start_time": started.isoformat(),
            "end_time": datetime.now(UTC).isoformat(),
            "elapsed_time": time.perf_counter() - timer,
            "peak_ram": tracemalloc.get_traced_memory()[1] / 2**20,
            "peak_ram_scope": "TRACEMALLOC_PYTHON_ALLOCATIONS_MIB_NOT_PROCESS_RSS",
            "peak_vram": torch.cuda.max_memory_allocated() / 2**20
            if torch.cuda.is_available()
            else 0,
            "checkpoint_path": "data/knowledge/phase14-models",
            "predictions_path": "NOT_APPLICABLE",
            "explanations_path": "artifacts/phase9a/canonical_local_explanations.jsonl",
            "retrieval_outputs_path": "evaluation_registry/phase15_retrieval_results.json",
            "metrics": {"outcome": outcome},
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {"failure": failure},
            "phase_boundary": "PHASE_15_QUERY_IMPLEMENTATION_ONLY",
        }
        validate_record(record, "experiment_result")
        freeze_json(
            ROOT / "evaluation_registry/phase15_runs" / (record["experiment_id"] + ".json"), record
        )
