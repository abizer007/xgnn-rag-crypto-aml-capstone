"""Validate provisional engineering; scientific readiness is a separate failing gate."""

import argparse
import json

from cetra_aml.integration.reporting import validate
from cetra_aml.knowledge.provenance import ROOT

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-engineering-ready", action="store_true")
    parser.add_argument("--require-scientific-ready", action="store_true")
    args = parser.parse_args()
    try:
        result = validate(
            ROOT,
            real_local=args.real_local,
            engineering=args.require_engineering_ready,
            scientific=args.require_scientific_ready,
        )
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "FAILED", "reason": str(exc)}))
        raise SystemExit(1) from exc
    print(json.dumps(result, indent=2))
