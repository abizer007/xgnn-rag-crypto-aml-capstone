"""Build Phase 25E evidence consolidations without fitting models."""

import json

from cetra_aml.evaluation.phase25e_evidence import build_phase25e_evidence

if __name__ == "__main__":
    result = build_phase25e_evidence()
    print(json.dumps({key: value["status"] for key, value in result.items()}, indent=2))
