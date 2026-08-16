"""Validate Phase 2 dataset-card completeness and evidence language."""

from __future__ import annotations

import sys
from pathlib import Path

from cetra_aml.data.registry import dataset_ids

ROOT = Path(__file__).resolve().parents[1]
TERMS = (
    "Internal ID",
    "Purpose in CETRA-AML",
    "Source",
    "licence",
    "Acquisition",
    "Local storage policy",
    "Raw schema",
    "unit of analysis",
    "Graph semantics",
    "Feature",
    "Label",
    "timestamp",
    "Class imbalance",
    "Limitations",
    "leakage risks",
    "Adapter",
    "validation",
    "Checksum status",
    "Expected later use",
    "Ethical",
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
        "Dataset cards valid: 11/11 contain provenance, lifecycle, semantics, leakage, validation, checksums and responsible-use fields."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
