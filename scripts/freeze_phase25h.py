"""Create or validate the complete Phase 25H executable freeze receipt."""

from __future__ import annotations

import argparse
import json

from cetra_aml.evaluation.phase25h import build_freeze_receipt, validate_freeze_receipt


def main() -> int:
    """Freeze once or validate the immutable Phase 25H receipt."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = validate_freeze_receipt() if args.check else build_freeze_receipt()
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
