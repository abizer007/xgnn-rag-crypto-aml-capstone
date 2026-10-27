"""Validate the complete non-assessment Phase 25H evidence package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.evaluation.phase25h_validation import (
    build_verification_record,
    validate_phase25h,
)


def main() -> int:
    """Validate evidence or bind an already executed quality-gate record."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--quality-gates", type=Path)
    args = parser.parse_args()
    result = (
        build_verification_record(args.quality_gates)
        if args.quality_gates is not None
        else validate_phase25h()
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
