"""Validate the Phase 25G preparation-only evidence and publication package."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25g_validation import validate_phase25g

if __name__ == "__main__":
    print(json.dumps(validate_phase25g(), indent=2, sort_keys=True))
