from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.integrity import stable_sha256
from cetra_aml.data.local import atomic_write_text, project_root, sha256_file
from cetra_aml.evaluation.phase25_overnight import (
    CANONICAL_SEEDS,
    discover_experiments,
    load_overnight_config,
    validate_repository,
)


def _load(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _baseline_records(root: Path) -> dict[int, tuple[Path, dict[str, Any]]]:
    records: dict[int, tuple[Path, dict[str, Any]]] = {}
    for path in sorted((root / "evaluation_registry/phase25_overnight/runs").glob("*.json")):
        record = _load(path)
        identity = cast(dict[str, Any], record.get("identity", {}))
        if (
            record.get("status") == "SUCCEEDED"
            and identity.get("variant") == "full"
            and identity.get("loss") == "inverse_frequency_bce"
        ):
            records[int(identity["seed"])] = (path, record)
    return records


def build_preflight(config_path: Path) -> dict[str, Any]:
    """Validate the five-seed RARE queue against completed extended baselines."""
    root = project_root()
    config = load_overnight_config(config_path)
    specs = discover_experiments(root, config, maximum_epochs=1000)
    if [spec.seed for spec in specs] != list(CANONICAL_SEEDS):
        raise ValueError("Phase 25E RARE queue must contain each canonical seed exactly once")
    if any(
        (spec.comparison, spec.variant, spec.loss) != ("rare_benchmark", "full", "cetra_rare")
        for spec in specs
    ):
        raise ValueError("Phase 25E queue contains a non-RARE experiment")

    baselines = _baseline_records(root)
    if sorted(baselines) != sorted(CANONICAL_SEEDS):
        raise ValueError("all five completed inverse-frequency baselines are required")
    matched_rows: list[dict[str, Any]] = []
    for spec in specs:
        baseline_path, baseline = baselines[spec.seed]
        baseline_model = cast(dict[str, Any], baseline["model"])
        source_model = cast(dict[str, Any], spec.source_record["model"])
        baseline_training = cast(dict[str, Any], baseline["training"])
        baseline_dataset = cast(dict[str, Any], baseline["dataset"])
        baseline_split = cast(dict[str, Any], baseline["split"])
        source_dataset = cast(dict[str, Any], spec.source_record["dataset"])
        source_split = cast(dict[str, Any], spec.source_record["split"])
        checks = {
            "dataset_prepared_checksum": baseline_dataset["prepared_checksum"]
            == source_dataset["prepared_checksum"],
            "split_fingerprint": baseline_split["split_fingerprint"]
            == source_split["split_fingerprint"],
            "split_checksum": baseline_split["split_checksum"] == source_split["split_checksum"],
            "model_configuration": baseline_model["configuration"] == source_model["configuration"],
            "initialization_policy_and_seed": baseline_model["initialization_fingerprint"]
            == source_model["initialization_fingerprint"],
            "maximum_epochs": baseline_training["maximum_epochs"] == 1000,
            "patience": baseline_training["early_stopping_patience"] == 40,
            "minimum_improvement": baseline_training["minimum_meaningful_improvement"] == 0.0001,
            "optimizer_family": baseline_training["optimizer"] == "AdamW",
            "selection_metric": baseline_training["selection_metric"]
            == "validation_average_precision",
            "test_firewall": baseline["test_partition_accessed"] is False,
        }
        if not all(checks.values()):
            failed = [name for name, passed in checks.items() if not passed]
            raise ValueError(f"seed {spec.seed} is not matched: {failed}")
        matched_rows.append(
            {
                "seed": spec.seed,
                "rare_experiment_id": spec.experiment_id,
                "rare_configuration_fingerprint": spec.configuration_fingerprint,
                "rare_source_experiment_id": spec.source_record["experiment_id"],
                "rare_source_record_sha256": sha256_file(spec.source_record_path),
                "inverse_frequency_experiment_id": baseline["experiment_id"],
                "inverse_frequency_record_sha256": sha256_file(baseline_path),
                "inverse_frequency_validation_ap": cast(dict[str, Any], baseline["selection"])[
                    "best_validation_average_precision"
                ],
                "checks": checks,
            }
        )

    smoke_path = root / "evaluation_registry/phase25e/extended_rare/gpu_smoke.json"
    smoke = _load(smoke_path) if smoke_path.is_file() else {"status": "NOT_RUN"}
    repository = validate_repository(config_path, require_smoke=False)
    contract = {
        "dataset": "amlsim",
        "split": "amlsim_temporal_v1",
        "architecture": "corrected_native_cetra_motif_full",
        "seeds": list(CANONICAL_SEEDS),
        "maximum_epochs": 1000,
        "early_stopping_patience": 40,
        "minimum_meaningful_improvement": 0.0001,
        "optimizer": "AdamW",
        "selection_metric": "validation_average_precision",
        "device": "cuda",
        "cpu_fallback": False,
        "test_partition_access": "forbidden",
        "only_intended_difference": "loss_objective_and_its_required_parameters",
    }
    return {
        "schema_version": "1.0.0",
        "phase": "PHASE_25E",
        "artifact_type": "matched_extended_rare_preflight",
        "generated_at": datetime.now(tz=UTC).isoformat(),
        "status": "PASS",
        "configuration": config_path.relative_to(root).as_posix(),
        "configuration_sha256": sha256_file(config_path),
        "comparison_contract": contract,
        "comparison_contract_sha256": stable_sha256(contract),
        "queue_count": len(specs),
        "matched_rows": matched_rows,
        "gpu_smoke": {
            "status": smoke.get("status"),
            "experiment_id": smoke.get("experiment_id"),
            "device": smoke.get("device"),
            "checks": smoke.get("checks"),
        },
        "repository_validation": repository,
        "extended_rare_conclusion": "INCONCLUSIVE_PENDING_FIVE_MATCHED_RUNS",
        "test_partition_accessed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/models/phase25e/extended_rare.yaml"),
    )
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    root = project_root()
    config_path = args.config if args.config.is_absolute() else root / args.config
    result = build_preflight(config_path)
    if args.write:
        output = root / "evaluation_registry/phase25e/extended_rare/preflight.json"
        atomic_write_text(output, json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
