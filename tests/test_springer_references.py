"""Offline validation of the frozen publication bibliography and literature audit."""

from __future__ import annotations

import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1] / "paper" / "springer_final"


def test_reference_metadata_has_unique_verified_source_identity() -> None:
    """Reject duplicate papers, source-free entries, and unverifiable metadata states."""
    audit = json.loads((ROOT / "audits/reference_verification.json").read_text(encoding="utf-8"))
    schema = json.loads(
        (ROOT / "audits/reference_verification.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator(schema).validate(audit)
    rows = audit["references"]
    assert len({row["citation_key"] for row in rows}) == len(rows)
    assert len({row["title"].casefold() for row in rows}) == len(rows)
    for row in rows:
        assert bool(row["doi"]) == (row["doi_status"] == "VERIFIED_PRIMARY")
        assert row["claim_supported"]
    bib = (ROOT / "source/references.bib").read_text(encoding="utf-8")
    bib_keys = re.findall(r"@\w+\{([^,]+),", bib)
    assert len(bib_keys) == len(set(bib_keys))
    assert set(bib_keys) == {row["citation_key"] for row in rows if row["retained"]}


def test_related_work_does_not_silently_resolve_source_conflict() -> None:
    """Keep the published split ambiguity and prediction-unit boundaries visible."""
    audit = json.loads((ROOT / "audits/related_work_matrix.json").read_text(encoding="utf-8"))
    schema = json.loads(
        (ROOT / "audits/related_work_matrix.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator(schema).validate(audit)
    studies = {row["citation_key"]: row for row in audit["studies"]}
    assert studies["lin2026chronowave"]["temporal_evaluation"].startswith("CONFLICT:")
    assert studies["lu2024gcpal"]["temporal_evaluation"].startswith("UNKNOWN:")
    assert studies["weber2019elliptic"]["prediction_unit"] == "Transaction node"
    assert "subgraph" in studies["bellei2024elliptic2"]["prediction_unit"].lower()
