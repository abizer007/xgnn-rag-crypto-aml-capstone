"""Validate Phase23 publication readiness separately from scientific completeness."""

from __future__ import annotations

import argparse
import json

from cetra_aml.publication.validation import validate


def main() -> int:
    """Run strict publication gates; missing private inputs are disclosed separately."""
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in [
        "real-local",
        "require-publication-assets-ready",
        "require-reproducibility-ready",
        "require-phase23-ready",
    ]:
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    result = validate(real_local=args.real_local)
    print(json.dumps(result, indent=2))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
