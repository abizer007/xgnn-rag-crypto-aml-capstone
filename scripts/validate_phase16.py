"""Validate Phase16 preparation offline or with local packages; human readiness is separate."""

import argparse
import json

from cetra_aml.knowledge.human_validation import validate

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("real-local", "require-annotations", "require-ready"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            validate(
                real_local=args.real_local,
                require_annotations=args.require_annotations,
                require_ready=args.require_ready,
            ),
            indent=2,
        )
    )
