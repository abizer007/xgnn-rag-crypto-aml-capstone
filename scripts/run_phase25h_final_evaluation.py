"""Run the owner-authorized, frozen, transactional Phase 25H assessment."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.evaluation.phase25h import run_final_assessment


def main() -> int:
    """Validate authorization before protected loading and safely resume the matrix."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization-receipt", required=True, type=Path)
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()
    result = run_final_assessment(
        args.authorization_receipt,
        device_name=args.device,
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
