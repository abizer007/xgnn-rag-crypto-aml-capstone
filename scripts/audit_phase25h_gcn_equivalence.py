"""Audit historical GCN checkpoints under strict development inference."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25h import audit_historical_gcn_equivalence


def main() -> int:
    """Write the non-retroactive historical prediction equivalence evidence."""
    print(json.dumps(audit_historical_gcn_equivalence(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
