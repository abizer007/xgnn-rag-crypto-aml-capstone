"""Validate MDA-A registries and optionally all real-local prepared artifacts."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, cast

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cetra_aml.data.activation_a import validate_prepared  # noqa: E402

EXPECTED = {
    "amlsim",
    "elliptic",
    "elliptic_plus_plus",
    "ibm_aml_synthetic",
    "elliptic2",
    "ethereum_fraud",
    "amlworld",
    "ieee_cis",
    "paysim",
    "yelpchi",
    "amazon_fraud_graph",
}

EXPECTED_PREDICTION_TASKS = {
    "amlsim_transaction_alert_membership_v1": "amlsim",
    "elliptic_transaction_node_v1": "elliptic",
    "elliptic_plus_plus_transaction_node_v1": "elliptic_plus_plus",
    "elliptic2_subgraph_v1": "elliptic2",
    "ethereum_account_address_v1": "ethereum_fraud",
    "yelpchi_review_node_v1": "yelpchi",
    "amazon_user_node_v1": "amazon_fraud_graph",
}


def _yaml(relative: str) -> dict[str, Any]:
    value = yaml.safe_load((ROOT / relative).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{relative} must contain a mapping")
    return cast(dict[str, Any], value)


def _schema(relative: str) -> dict[str, Any]:
    return cast(
        dict[str, Any],
        json.loads((ROOT / "src/cetra_aml/schemas" / relative).read_text(encoding="utf-8")),
    )


def _validate_schema(document: dict[str, Any], schema_name: str, errors: list[str]) -> None:
    validator = Draft202012Validator(_schema(schema_name))
    for error in sorted(validator.iter_errors(document), key=lambda item: list(item.path)):
        location = "/".join(str(value) for value in error.path)
        errors.append(f"{schema_name}:{location}:{error.message}")


def validate(*, real_local: bool) -> list[str]:
    """Return every MDA-A contract error without short-circuiting independent datasets."""
    errors: list[str] = []
    targets = _yaml("data_registry/target_contracts.yaml")
    readiness = _yaml("evaluation_registry/multi_dataset_model_readiness.yaml")
    features = _yaml("data_registry/multi_dataset_feature_matrix.yaml")
    _validate_schema(targets, "target_contract_registry.schema.json", errors)
    _validate_schema(readiness, "multi_dataset_readiness.schema.json", errors)
    _validate_schema(features, "multi_dataset_feature_matrix.schema.json", errors)
    target_records = cast(list[dict[str, Any]], targets.get("datasets", []))
    readiness_records = cast(list[dict[str, Any]], readiness.get("datasets", []))
    target_ids = [str(record.get("dataset_id")) for record in target_records]
    readiness_ids = [str(record.get("dataset_id")) for record in readiness_records]
    if set(target_ids) != EXPECTED or len(target_ids) != len(EXPECTED):
        errors.append("target registry must contain every MDA-A dataset exactly once")
    if set(readiness_ids) != EXPECTED or len(readiness_ids) != len(EXPECTED):
        errors.append("readiness registry must contain every MDA-A dataset exactly once")
    matrix_ids = set(cast(list[str], features.get("datasets", [])))
    if matrix_ids != EXPECTED:
        errors.append("feature matrix dataset columns do not match the eleven-dataset contract")
    for row in cast(list[dict[str, Any]], features.get("features", [])):
        if set(cast(dict[str, str], row.get("availability", {}))) != EXPECTED:
            errors.append(f"feature matrix row {row.get('feature')} does not cover every dataset")
    prediction_directory = ROOT / "evaluation_registry/prediction_tasks"
    prediction_schema = Draft202012Validator(_schema("prediction_task.schema.json"))
    for task_id, dataset_id in EXPECTED_PREDICTION_TASKS.items():
        path = prediction_directory / f"{task_id}.yaml"
        if not path.is_file():
            errors.append(f"prediction task missing: {task_id}")
            continue
        task = _yaml(path.relative_to(ROOT).as_posix())
        for error in sorted(prediction_schema.iter_errors(task), key=lambda item: list(item.path)):
            location = "/".join(str(value) for value in error.path)
            errors.append(f"prediction_task.schema.json:{task_id}:{location}:{error.message}")
        if task.get("task_identifier") != task_id or task.get("dataset_identifier") != dataset_id:
            errors.append(f"prediction task identity mismatch: {task_id}")
    for record in readiness_records:
        dataset_id = str(record.get("dataset_id"))
        technical = str(record.get("technical_status"))
        is_ready = "MODEL_READY" in technical or technical == "SUBGRAPH_READY"
        unknown_policy = str(record.get("unknown_label_policy", "")).lower()
        if any(unsafe in unknown_policy for unsafe in ("unknown to negative", "unknown to licit")):
            errors.append(f"{dataset_id}: unsafe unknown-label policy")
        if is_ready:
            if not record.get("prepared_manifest") or not record.get("split_manifest_ids"):
                errors.append(
                    f"{dataset_id}: false model-ready claim without prepared/split evidence"
                )
            if record.get("locked_test") is not True:
                errors.append(f"{dataset_id}: model-ready record lacks a locked test partition")
            if str(record.get("fingerprint", "")).startswith("PENDING"):
                errors.append(f"{dataset_id}: model-ready fingerprint remains pending")
        if real_local and record.get("prepared_manifest"):
            manifest_path = ROOT / str(record["prepared_manifest"])
            if manifest_path.is_file() and dataset_id != "amlsim":
                result = validate_prepared(dataset_id)
                if result.get("valid") is not True:
                    errors.append(
                        f"{dataset_id}: real-local validation failed: {result.get('issues')}"
                    )
                manifest = cast(
                    dict[str, Any], json.loads(manifest_path.read_text(encoding="utf-8"))
                )
                if record.get("fingerprint") != manifest.get("fingerprint"):
                    errors.append(f"{dataset_id}: readiness/prepared fingerprint mismatch")
                if str(manifest.get("status")) != technical:
                    errors.append(f"{dataset_id}: readiness/prepared status mismatch")
            elif is_ready and not manifest_path.is_file():
                errors.append(f"{dataset_id}: claimed ready manifest missing locally")
    phase8 = json.loads(
        (ROOT / "evaluation_registry/phase8_evidence.json").read_text(encoding="utf-8")
    )
    methods = cast(list[dict[str, Any]], phase8.get("canonical_runs", phase8.get("runs", [])))
    if not methods:
        # The compact record may nest canonical results; the dedicated Phase 8 validator
        # remains authoritative.  This guard only prevents accidental empty replacement.
        if "0.489978" not in (ROOT / "docs/phase_8_report.md").read_text(encoding="utf-8"):
            errors.append("frozen Phase 8 CETRA-RARE evidence changed or disappeared")
    return errors


def parser() -> argparse.ArgumentParser:
    """Build the dedicated validation parser."""
    value = argparse.ArgumentParser()
    value.add_argument("--real-local", action="store_true")
    return value


def main(argv: list[str] | None = None) -> int:
    """Validate fixture-safe contracts and optional real-local artifacts."""
    args = parser().parse_args(argv)
    try:
        errors = validate(real_local=args.real_local)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError, json.JSONDecodeError) as exc:
        print(f"MDA-A validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    mode = "real-local" if args.real_local else "fixture-safe"
    print(
        f"MDA-A validation passed ({mode}): 11 target/readiness records and feature matrix valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
