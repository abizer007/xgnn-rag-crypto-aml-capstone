"""Reconstruct the Phase 25H HGB validation vector from permitted development data."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25h import reproduce_hgb_validation


def main() -> int:
    """Write and report the genuine deterministic HGB validation reproduction."""
    print(json.dumps(reproduce_hgb_validation(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
