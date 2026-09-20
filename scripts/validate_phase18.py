"""Validate Phase18 tracked engineering with explicit scientific-readiness failure."""

import argparse
import json

from cetra_aml.knowledge.report_validation import validate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-engineering-ready", action="store_true")
    parser.add_argument("--require-scientific-ready", action="store_true")
    args = parser.parse_args()
    try:
        result = validate(
            real_local=args.real_local,
            require_engineering_ready=args.require_engineering_ready,
            require_scientific_ready=args.require_scientific_ready,
        )
    except ValueError as exc:
        print(json.dumps({"status": "FAILED", "reason": str(exc)}))
        raise SystemExit(1) from exc
    print(json.dumps(result, indent=2))
