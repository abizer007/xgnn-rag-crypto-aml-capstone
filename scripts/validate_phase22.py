"""Validate Phase22 without opening partial human annotations."""

import argparse
import json

from cetra_aml.evaluation.phase22.validation import validate


def main() -> None:
    """Expose independent evidence, core, statistical and scientific gates."""
    parser = argparse.ArgumentParser()
    for flag in (
        "real-local",
        "require-core-ablation-ready",
        "require-statistical-ready",
        "require-scientific-ready",
    ):
        parser.add_argument("--" + flag, action="store_true")
    a = parser.parse_args()
    print(
        json.dumps(
            validate(
                real_local=a.real_local,
                core=a.require_core_ablation_ready,
                statistical=a.require_statistical_ready,
                scientific=a.require_scientific_ready,
            )
        )
    )


if __name__ == "__main__":
    main()
