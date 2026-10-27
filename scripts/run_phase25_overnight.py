from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.evaluation.phase25_overnight import run_gpu_smoke, run_scheduler


def main() -> int:
    """Run the standalone Phase 25 overnight queue or its bounded CUDA smoke."""
    parser = argparse.ArgumentParser(
        description="Run resumable validation-only Phase 25 overnight CUDA experiments."
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/models/phase25/overnight_training.yaml"),
    )
    parser.add_argument("--hours", type=float, help="Wall-clock budget; defaults to config (8 h).")
    parser.add_argument(
        "--max-epochs",
        type=int,
        help="Per-experiment epoch ceiling; defaults to 1000 and cannot exceed 2000.",
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Discover and report the queue only."
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run a two-epoch genuine CUDA interruption/resume smoke, not the full queue.",
    )
    args = parser.parse_args()
    result = (
        run_gpu_smoke(args.config)
        if args.smoke
        else run_scheduler(
            config_path=args.config,
            hours=args.hours,
            maximum_epochs=args.max_epochs,
            dry_run=bool(args.dry_run),
        )
    )
    print(json.dumps(result, indent=2, sort_keys=True), flush=True)
    return 0 if result.get("status", "PASS") == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
