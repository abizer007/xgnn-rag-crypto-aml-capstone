from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, cast

import yaml

from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25 import load_phase25_config
from cetra_aml.schema_validation import validate_record

REQUIRED_DOCS = (
    "docs/phase25/independent_scientific_audit.md",
    "docs/phase25/gpu_readiness_and_optimization.md",
    "docs/phase25/corrective_training_protocol.md",
    "docs/phase25/gpu_convergence_pilot.md",
    "docs/phase25/phase25a_completion_report.md",
)


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain an object")
    return cast(dict[str, Any], value)


def validate_phase25a(*, real_local: bool, root: Path | None = None) -> dict[str, Any]:
    """Validate Phase 25A contracts and optionally checksum local ignored artifacts."""
    base = root or project_root()
    config = load_phase25_config(base / "configs/models/phase25a/gpu_convergence_pilot.yaml")
    for relative in REQUIRED_DOCS:
        path = base / relative
        if not path.exists() or path.stat().st_size < 100:
            raise ValueError(f"missing Phase 25A document: {relative}")
    queue = yaml.safe_load(
        (base / "evaluation_registry/phase25a/execution_registry.yaml").read_text(encoding="utf-8")
    )
    if not isinstance(queue, dict) or len(queue.get("experiments", [])) < 9:
        raise ValueError("Phase 25 execution queue is incomplete")
    readiness = _load_json(base / "evaluation_registry/phase25a/gpu_readiness.json")
    if readiness.get("status") != "READY_FAIL_CLOSED_CUDA_PREFERRED":
        raise ValueError("GPU readiness status is not fail-closed CUDA preferred")
    run_paths = sorted((base / "evaluation_registry/phase25a/runs").glob("*.json"))
    run_paths = [path for path in run_paths if not path.name.endswith(".failure.json")]
    if len(run_paths) < 2:
        raise ValueError("Phase 25A requires the pilot and same-seed replay")
    records = [_load_json(path) for path in run_paths]
    for record in records:
        validate_record(record, "phase25_experiment")
        if record["status"] != "SUCCEEDED" or record["test_partition_accessed"] is not False:
            raise ValueError("pilot success/test firewall invariant failed")
        training = cast(dict[str, Any], record["training"])
        selection = cast(dict[str, Any], record["selection"])
        gpu = cast(dict[str, Any], record["gpu"])
        if int(training["stopped_epoch"]) < 100 or int(training["maximum_epochs"]) > 200:
            raise ValueError("extended convergence budget invariant failed")
        if float(selection["checkpoint_restore_maximum_score_delta"]) > 1e-6:
            raise ValueError("checkpoint restoration parity failed")
        if gpu["resolved"] != "cuda:0":
            raise ValueError("pilot did not resolve to CUDA")
        if real_local:
            for artifact in cast(dict[str, dict[str, str]], record["artifacts"]).values():
                path = base / artifact["path"]
                if not path.exists() or sha256_file(path) != artifact["sha256"]:
                    raise ValueError(f"Phase 25 artifact checksum failed: {path}")
    fingerprints = {str(record["configuration_fingerprint"]) for record in records}
    if len(fingerprints) != 1:
        raise ValueError("pilot replay configuration fingerprint changed")
    checkpoints = {
        str(cast(dict[str, Any], cast(dict[str, Any], record["artifacts"])["checkpoint"])["sha256"])
        for record in records
    }
    predictions = {
        str(
            cast(
                dict[str, Any],
                cast(dict[str, Any], record["artifacts"])["validation_predictions"],
            )["sha256"]
        )
        for record in records
    }
    if len(checkpoints) != 1 or len(predictions) != 1:
        raise ValueError("same-seed checkpoint or prediction replay diverged")
    return {
        "status": "PASS",
        "real_local": real_local,
        "run_count": len(records),
        "configuration_fingerprint": next(iter(fingerprints)),
        "checkpoint_sha256": next(iter(checkpoints)),
        "prediction_sha256": next(iter(predictions)),
        "maximum_epochs": config["training"]["maximum_epochs"],
    }


def main() -> int:
    """CLI entry point for Phase 25A validation."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    print(json.dumps(validate_phase25a(real_local=args.real_local), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
