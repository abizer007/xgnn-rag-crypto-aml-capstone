"""Validate the final independent audits and scoped delivery package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.audit.phase24.validation import validate


def main() -> int:
    """Run read-only final gates; missing evidence never satisfies readiness."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    group = parser.add_mutually_exclusive_group()
    for name in ("audit", "paper", "capstone", "presentation", "final-delivery"):
        group.add_argument(
            "--require-" + name + "-ready", dest="require", action="store_const", const=name
        )
    args = parser.parse_args()
    result = validate(
        Path(__file__).resolve().parents[1], real_local=args.real_local, require=args.require
    )
    print(json.dumps(result, indent=2))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
