"""Validate the cross-artifact Phase 25E scientific closure package."""

from __future__ import annotations

import json

from cetra_aml.evaluation.phase25e import validate_phase25e

if __name__ == "__main__":
    print(json.dumps(validate_phase25e(), indent=2, sort_keys=True))
