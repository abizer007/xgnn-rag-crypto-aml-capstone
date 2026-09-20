"""Validate Phase 17 engineering artifacts without model execution."""

import argparse
import json

from cetra_aml.knowledge.grounded_validation import validate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real-local", action="store_true")
    args = parser.parse_args()
    print(json.dumps(validate(real_local=args.real_local), indent=2))
