"""Validate Phase 14 tracked evidence or existing real-local artifacts offline."""

import argparse
import json

from cetra_aml.knowledge.retrieval_validation import validate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-ready", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(validate(real_local=args.real_local, require_ready=args.require_ready), indent=2)
    )
