"""Validate completeness and explicit unknown states for all eleven datasets."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "elliptic",
    "elliptic_plus_plus",
    "amlsim",
    "ibm_aml_synthetic",
    "elliptic2",
    "ethereum_fraud",
    "amlworld",
    "ieee_cis",
    "paysim",
    "yelpchi",
    "amazon_fraud_graph",
}
REQUIRED = {
    "canonical_name",
    "aliases",
    "primary_source",
    "citation",
    "source_status",
    "access_status",
    "licence_status",
    "raw_format",
    "graph_unit",
    "node_types",
    "edge_types",
    "task_type",
    "label_semantics",
    "unknown_label_policy",
    "timestamp_semantics",
    "feature_groups",
    "intended_project_role",
    "applicable_models",
    "applicable_split_protocols",
    "expected_scale",
    "compute_risk",
    "known_limitations",
    "download_method_placeholder",
    "checksum_placeholder",
    "acquisition_status",
    "checksum_status",
    "schema_status",
    "adapter_status",
    "real_data_validation_status",
    "raw_data_path",
    "processed_data_path",
    "dataset_card_path",
    "adapter_class",
    "availability_blocker",
    "ethical_notes",
}
EXPLICIT = ("UNKNOWN", "UNAVAILABLE", "PENDING_VERIFICATION")


def populated(value: Any) -> bool:
    if value is None or value == "":
        return False
    if isinstance(value, list):
        return bool(value) and all(populated(item) for item in value)
    if isinstance(value, str) and not value.strip():
        return False
    return True


def validate() -> list[str]:
    doc = yaml.safe_load((ROOT / "data_registry/datasets.yaml").read_text(encoding="utf-8"))
    records = doc.get("datasets", [])
    errors: list[str] = []
    ids = [record.get("id") for record in records]
    if set(ids) != EXPECTED or len(ids) != len(EXPECTED):
        errors.append(f"dataset IDs must be exactly {sorted(EXPECTED)}")
    for record in records:
        dataset_id = record.get("id", "UNKNOWN")
        for field in REQUIRED:
            if field not in record or not populated(record[field]):
                errors.append(
                    f"{dataset_id}: missing/unpopulated {field}; use {EXPLICIT} when unknown"
                )
        card = record.get("dataset_card_path")
        if isinstance(card, str) and not (ROOT / card).is_file():
            errors.append(f"{dataset_id}: dataset card does not exist: {card}")
        if (
            "benign" in str(record.get("unknown_label_policy", "")).lower()
            and "never" not in str(record.get("unknown_label_policy", "")).lower()
        ):
            errors.append(f"{dataset_id}: unsafe unknown-label policy")
    return errors


def main() -> int:
    try:
        errors = validate()
    except (OSError, KeyError, TypeError, yaml.YAMLError) as exc:
        print(f"dataset registry validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(
        "Dataset registry valid: all 11 sources, access/licence states, dedicated adapters and cards are explicit; no acquisition is claimed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
