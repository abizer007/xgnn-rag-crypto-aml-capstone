"""Validate Phase 2 adapter and JSON Schema contract coverage."""

from __future__ import annotations

import sys
from pathlib import Path

from cetra_aml.data.registry import ADAPTERS, dataset_ids
from cetra_aml.schema_validation import load_schema

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = {
    "dataset_metadata",
    "node_table",
    "edge_table",
    "transaction_table",
    "entity_table",
    "label_table",
    "temporal_index",
    "subgraph_membership_table",
    "subgraph_label_table",
    "typology_label_table",
    "relation_type_table",
    "feature_schema",
    "raw_dataset_manifest",
    "prepared_dataset_manifest",
    "dataset_statistics",
    "dataset_validation_report",
    "acquisition_report",
    "licence_record",
    "source_record",
    "dataset_fingerprint",
}


def validate() -> list[str]:
    """Return contract-coverage errors."""
    errors: list[str] = []
    if len(dataset_ids()) != 11 or set(dataset_ids()) != set(ADAPTERS):
        errors.append("adapter registry must contain exactly eleven datasets")
    if len(set(ADAPTERS.values())) != 11:
        errors.append("every dataset must resolve to a dedicated adapter class")
    for name in sorted(SCHEMAS):
        try:
            schema = load_schema(name)
        except (OSError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
            continue
        if schema.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"{name}: not Draft 2020-12")
    return errors


def main() -> int:
    """Run validation."""
    errors = validate()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Phase 2 data contracts valid: 11 dedicated adapters; 20 packaged schemas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
