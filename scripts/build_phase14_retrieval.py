"""Build the pinned Phase 14 retrieval stack from existing lawful local artifacts."""

import argparse
import json
import platform
import subprocess
import time
import tracemalloc
from datetime import UTC, datetime

import jsonschema

from cetra_aml.knowledge.provenance import ROOT, fingerprint, freeze_json, read
from cetra_aml.knowledge.retrieval_build import (
    CONFIG,
    PARENT_HASH,
    acquire_models,
    build,
    offline_smoke,
)
from cetra_aml.utils.logging import configure_logging
from cetra_aml.utils.seeding import set_deterministic_seed

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true", required=True)
    parser.add_argument("--offline-smoke", action="store_true")
    parser.add_argument("--acquire-models", action="store_true")
    args = parser.parse_args()
    configure_logging()
    set_deterministic_seed(0)
    started = datetime.now(UTC)
    timer = time.perf_counter()
    tracemalloc.start()
    outcome = None
    failure = None
    try:
        if args.acquire_models:
            outcome = acquire_models()
        else:
            outcome = offline_smoke() if args.offline_smoke else build()
        print(json.dumps(outcome, indent=2))
    except Exception as exc:
        failure = type(exc).__name__ + ": " + str(exc)
        raise
    finally:
        import torch

        record = {
            "schema_version": "1.0.0",
            "experiment_id": "phase14-" + started.strftime("%Y%m%dT%H%M%S%f"),
            "hypothesis": "Exact baselines preserve frozen narrative citation lineage without judgments",
            "changed_variable": "Phase 14 local retrieval infrastructure",
            "expected_observation": "Deterministic exact backend and metadata integrity",
            "stopping_rule": "Fail on provenance, token length or backend integrity error",
            "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
            "configuration_checksum": fingerprint(read(ROOT / CONFIG)),
            "dataset_checksum": PARENT_HASH,
            "split_identifier": "NOT_APPLICABLE_FROZEN_NARRATIVE_CORPUS",
            "feature_manifest_identifier": "NOT_APPLICABLE",
            "seed": 0,
            "model": "modernbert-embed-base + bge-reranker-v2-m3",
            "loss": "NOT_APPLICABLE_INFERENCE",
            "imbalance_strategy": "NOT_APPLICABLE",
            "calibration_method": "NOT_APPLICABLE",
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
            "explanations_path": "NOT_APPLICABLE",
            "retrieval_outputs_path": "evaluation_registry/phase14_evidence.json",
            "metrics": {"outcome": outcome},
            "failure_status": "FAILED" if failure else "SUCCEEDED",
            "artifacts": {"failure": failure},
            "phase_boundary": "PHASE_14_RETRIEVAL_ENGINEERING_ONLY",
        }
        jsonschema.validate(
            record, read(ROOT / "src/cetra_aml/schemas/experiment_result.schema.json")
        )
        freeze_json(
            ROOT / "evaluation_registry/phase14_runs" / (record["experiment_id"] + ".json"), record
        )
