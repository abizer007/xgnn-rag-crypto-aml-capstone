from __future__ import annotations

import json

from cetra_aml.evaluation.phase25d import run_phase25d


def main() -> int:
    """Run Phase 25D and print a compact machine-readable status summary."""
    records = run_phase25d()
    summary = {
        name: {
            "artifact_type": record["artifact_type"],
            "status": record["status"],
            "test_partition_accessed": record["test_partition_accessed"],
        }
        for name, record in records.items()
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
