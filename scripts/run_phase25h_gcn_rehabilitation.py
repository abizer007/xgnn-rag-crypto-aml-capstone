"""Run the matched Phase 25H strictly scoped GCN rehabilitation matrix."""

from __future__ import annotations

import argparse
import json

from cetra_aml.evaluation.phase25h import run_strict_gcn_matrix


def main() -> int:
    """Run or checksum-reuse all 15 registered CUDA development fits."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--device", default="cuda:0")
    args = parser.parse_args()
    records = run_strict_gcn_matrix(device_name=args.device)
    print(
        json.dumps(
            {
                "status": "COMPLETED",
                "run_count": len(records),
                "experiment_ids": [record["experiment_id"] for record in records],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
