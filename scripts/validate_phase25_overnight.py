from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.evaluation.phase25_overnight import validate_repository


def main() -> int:
    """Validate overnight configuration, evidence, resumability, and firewalls."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/models/phase25/overnight_training.yaml"),
    )
    parser.add_argument("--require-cuda", action="store_true")
    parser.add_argument("--require-smoke", action="store_true")
    args = parser.parse_args()
    result = validate_repository(
        args.config,
        require_cuda=bool(args.require_cuda),
        require_smoke=bool(args.require_smoke),
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
