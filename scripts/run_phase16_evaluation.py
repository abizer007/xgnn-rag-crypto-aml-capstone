"""Phase 16 preparation and post-human resumption; no machine relevance judgments."""

import argparse
import json
import platform
import subprocess
import time
import tracemalloc
from datetime import UTC, datetime

from cetra_aml.knowledge.human_protocol import PLAN, ROOT, prepare_package, prepare_plan
from cetra_aml.knowledge.provenance import fingerprint, freeze_json, read
from cetra_aml.schema_validation import validate_record

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in (
        "prepare",
        "prepare-sensitivity",
        "prepare-version-sensitivity",
        "validate-annotations",
        "compute-agreement",
        "adjudicate-check",
        "freeze-qrels",
        "evaluate",
        "report",
    ):
        modes.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    started = datetime.now(UTC)
    timer = time.perf_counter()
    tracemalloc.start()
    failure = None
    outcome = None
    try:
        if args.prepare or args.prepare_sensitivity or args.prepare_version_sensitivity:
            from cetra_aml.knowledge.human_retrieval import prepare_secondary

            prepare_plan()
            prepare_secondary()
            outcome = prepare_package()
            print(json.dumps({k: v for k, v in outcome.items() if k != "candidate_ids"}, indent=2))
        else:
            from cetra_aml.knowledge.human_evaluation import resume

            mode = next(k for k, v in vars(args).items() if v)
            outcome = resume(mode)
            print(json.dumps(outcome, indent=2))
    except Exception as exc:
        failure = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        record = {
            "schema_version": "1.0.0",
            "experiment_id": "phase16-" + started.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Human-judged frozen retrieval evaluation",
            "changed_variable": "Preregistered secondary query form and corpus membership only",
            "expected_observation": "Blinded independent human judgments required",
            "stopping_rule": "Fail closed on lineage or human gate",
            "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "configuration_checksum": fingerprint(read(ROOT / PLAN))
            if (ROOT / PLAN).exists()
            else "0" * 64,
            "dataset_checksum": "e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7",
            "split_identifier": "FROZEN_PHASE15_QUERY_BENCHMARK",
            "feature_manifest_identifier": PLAN,
            "seed": 1600,
            "model": "Frozen Phase14 retrieval models for secondary preparation only",
            "loss": "NOT_APPLICABLE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "NOT_APPLICABLE",
            "hardware": "CPU; CUDA model details and peaks in phase16_secondary_retrieval.json when executed",
            "software_environment": "Python " + platform.python_version(),
            "start_time": started.isoformat(),
            "end_time": datetime.now(UTC).isoformat(),
            "elapsed_time": time.perf_counter() - timer,
            "peak_ram": tracemalloc.get_traced_memory()[1] / 2**20,
            "peak_ram_scope": "TRACEMALLOC_PYTHON_ALLOCATIONS_MIB_NOT_PROCESS_RSS",
            "peak_vram": __import__("torch").cuda.max_memory_allocated() / 2**20
            if __import__("torch").cuda.is_available()
            else 0,
            "checkpoint_path": "data/knowledge/phase14-models",
            "predictions_path": "NOT_APPLICABLE",
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "evaluation_registry/phase16_secondary_retrieval.json",
            "metrics": {
                "outcome": {k: v for k, v in outcome.items() if k != "candidate_ids"}
                if isinstance(outcome, dict)
                else outcome
            },
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {
                "failure": failure,
                "vram_measurement": "per-model statistics in secondary retrieval artifact; no fabricated process peak",
            },
            "phase_boundary": "PHASE_16_HUMAN_GATED_RETRIEVAL_EVALUATION",
        }
        validate_record(record, "experiment_result")
        freeze_json(
            ROOT / "evaluation_registry/phase16_runs" / (record["experiment_id"] + ".json"), record
        )
