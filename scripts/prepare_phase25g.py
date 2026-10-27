"""Create the Phase 25G preparation-only integrity record."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25g import write_preparation_record


def main() -> int:
    """Verify frozen artifacts without reading the locked assessment partition."""
    print(json.dumps(write_preparation_record(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
