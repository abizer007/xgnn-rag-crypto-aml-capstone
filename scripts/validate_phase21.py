"""Validate Phase21 while leaving incomplete human annotation files untouched."""

import argparse
import json

from cetra_aml.evaluation.phase21.validation import validate


def main() -> None:
    """Expose independently usable readiness gates."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--real-local", action="store_true")
    parser.add_argument("--require-predictive-ready", action="store_true")
    parser.add_argument("--require-statistical-ready", action="store_true")
    parser.add_argument("--require-scientific-ready", action="store_true")
    args = parser.parse_args()
    print(
        json.dumps(
            validate(
                real_local=args.real_local,
                predictive_ready=args.require_predictive_ready,
                statistical_ready=args.require_statistical_ready,
                scientific_ready=args.require_scientific_ready,
            )
        )
    )


if __name__ == "__main__":
    main()
