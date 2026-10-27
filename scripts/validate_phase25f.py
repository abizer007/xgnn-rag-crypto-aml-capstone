"""Validate the Phase 25F frozen publication package."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25f_validation import validate_phase25f

if __name__ == "__main__":
    print(json.dumps(validate_phase25f(), indent=2, sort_keys=True))
