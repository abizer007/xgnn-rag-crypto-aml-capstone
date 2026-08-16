"""Validate the one-row-per-dataset Phase 2 report."""

from __future__ import annotations

import sys
from pathlib import Path

from cetra_aml.data.specs import SPECS

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    """Check report dataset coverage and Phase 2 boundary language."""
    text = (ROOT / "docs/phase_2_report.md").read_text(encoding="utf-8")
    missing = [spec.canonical_name for spec in SPECS.values() if spec.canonical_name not in text]
    required = (
        "P006",
        "P007",
        "P008",
        "P009",
        "P010",
        "P011",
        "P012",
        "P013",
        "P014",
        "P015-P200",
        "No final splits",
        "54 dataset-folder files",
        "45,515,850,028 bytes",
        "IMPLEMENTATION COMPLETE / DATA BLOCKED",
    )
    missing.extend(value for value in required if value not in text)
    if missing:
        print(f"Phase 2 report missing: {missing}", file=sys.stderr)
        return 1
    print(
        "Phase 2 report valid: all 11 datasets, P006-P014 treatment and Phase 3 boundary are explicit."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
