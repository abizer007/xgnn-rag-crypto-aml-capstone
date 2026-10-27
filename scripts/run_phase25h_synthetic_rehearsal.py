"""Run the complete synthetic Phase 25H assessment output pipeline."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25h import run_synthetic_rehearsal


def main() -> int:
    """Generate schema-validated synthetic outputs that never represent Elliptic test evidence."""
    print(json.dumps(run_synthetic_rehearsal(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
