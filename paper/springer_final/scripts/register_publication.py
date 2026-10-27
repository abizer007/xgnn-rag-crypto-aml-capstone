"""Register byte-bound public publication projections without exempting directories."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "paper/springer_final"


def main() -> None:
    """Write and validate the exact source-bound publication CSV allowlist."""
    paths = sorted([*(OUT / "tables").glob("*.csv"), OUT / "audits/reconciliation.csv"])
    document = {
        "schema_version": "1.0.0",
        "publication_id": "cetra_aml_springer_final_v1",
        "scientific_classification": "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE",
        "scope": "Public derived figure/ranking/convergence tables and checkpoint reconciliation, no raw transaction attributes or checkpoint binaries.",
        "canonical_tasks_changed": [],
        "public_csv_outputs": [
            {
                "path": path.relative_to(ROOT).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for path in paths
        ],
        "scientific_evidence": [
            "paper/springer_final/audits/reconciliation.json",
            "paper/springer_final/audits/claim_to_evidence.json",
            "paper/springer_final/audits/figure_provenance.json",
        ],
        "human_readable_contract": "paper/springer_final/FINAL_PUBLICATION_RELEASE_REPORT.md",
    }
    schema = json.loads(
        (OUT / "schemas/publication_manifest.schema.json").read_text(encoding="utf-8-sig")
    )
    jsonschema.validate(document, schema)
    (ROOT / "publication_registry/springer_final.json").write_text(
        json.dumps(document, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Registered {len(paths)} exact public CSV projections")


if __name__ == "__main__":
    main()
