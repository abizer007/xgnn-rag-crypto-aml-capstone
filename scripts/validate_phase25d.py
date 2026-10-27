from __future__ import annotations

import json

from cetra_aml.evaluation.phase25d import validate_phase25d


def main() -> int:
    """Validate Phase 25D evidence and print the versioned verification record."""
    print(json.dumps(validate_phase25d(), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
