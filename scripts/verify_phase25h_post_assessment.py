"""Verify and record the completed Phase 25H assessment without inference."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from cetra_aml.data.local import atomic_write_text, project_root
from cetra_aml.evaluation.phase25h_post_assessment import verify_committed_assessment


def main() -> int:
    """Run the read-only verifier and optionally write its machine record."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("evaluation_registry/phase25h_post_assessment/verification.json"),
    )
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    root = project_root()
    record = verify_committed_assessment(root)
    if not args.no_write:
        output = args.output if args.output.is_absolute() else root / args.output
        atomic_write_text(output, json.dumps(record, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "status": record["status"],
                "completed_run_count": record["execution_manifest"]["completed_run_count"],
                "unverified_count": len(record["unverified"]),
                "inference_rerun": False,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
