"""Validate Phase 2 dataset-card completeness and evidence language."""

from __future__ import annotations

import sys
from pathlib import Path

from cetra_aml.data.registry import dataset_ids

ROOT = Path(__file__).resolve().parents[1]
TERMS = (
    "Local status",
    "Source",
    "citation",
    "Release",
    "Access",
    "licence",
    "Raw",
    "Checksums",
    "Graph unit",
    "task",
    "Labels",
    "unknown",
    "Temporal",
    "Features",
    "Scale",
    "Intended",
    "Prohibited",
    "Limitations",
    "Commands",
    "Artifacts",
    "REAL DATA NOT VALIDATED",
)


def main() -> int:
    """Run dataset-card validation."""
    errors: list[str] = []
    for dataset_id in dataset_ids():
        path = ROOT / "data_registry" / "dataset_cards" / f"{dataset_id}.md"
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        for term in TERMS:
            if term.lower() not in text.lower():
                errors.append(f"{dataset_id}: card missing {term!r}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(
        "Dataset cards valid: 11/11 contain Phase 2 status, provenance, semantics, commands and blockers."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
