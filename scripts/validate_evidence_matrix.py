"""Validate evidence records, local sources, duplicate hashes and bibliography status."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {*(f"P{i}" for i in range(1, 27)), "S1"}
REQUIRED = {
    "title",
    "authors",
    "venue",
    "publication_date",
    "DOI",
    "source_file",
    "dataset",
    "graph_unit",
    "task",
    "model",
    "imbalance_method",
    "split_protocol",
    "explanation_method",
    "retrieval_method",
    "metrics",
    "reported_limitations",
    "intended_CETRA_AML_role",
    "reproduction_priority",
    "metadata_verification_status",
}


def validate() -> list[str]:
    doc: dict[str, Any] = yaml.safe_load(
        (ROOT / "research_registry/evidence_matrix.yaml").read_text(encoding="utf-8")
    )
    records = doc.get("records", [])
    errors: list[str] = []
    source_policy = (ROOT / "research_sources/README.md").read_text(encoding="utf-8")
    third_party_papers_excluded = (
        "Third-party publisher PDFs under `research_sources/papers/` are intentionally excluded"
        in source_policy
    )
    ids = [record.get("id") for record in records]
    if set(ids) != EXPECTED or len(ids) != len(EXPECTED):
        errors.append("evidence records must contain P1-P26 and S1 exactly once")
    for record in records:
        paper_id = record.get("id", "UNKNOWN")
        for field in REQUIRED:
            if field not in record or record[field] in (None, "", []):
                errors.append(f"{paper_id}: missing {field}; missing metadata must be explicit")
        source = record.get("source_file")
        if isinstance(source, str) and not (ROOT / source).is_file():
            if not (third_party_papers_excluded and source.startswith("research_sources/papers/")):
                errors.append(f"{paper_id}: required local source file missing: {source}")
    for group in doc.get("duplicate_file_tracking", []):
        expected_hash = group.get("sha256")
        for filename in group.get("files", []):
            path = ROOT / filename
            if not path.is_file():
                if not (
                    third_party_papers_excluded
                    and str(filename).startswith("research_sources/papers/")
                ):
                    errors.append(f"duplicate-tracking file missing: {filename}")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest().upper()
            if actual != expected_hash:
                errors.append(f"duplicate hash mismatch: {filename}")
    if not doc.get("bibliography_cleaning_status"):
        errors.append("bibliography-cleaning status is absent")
    return errors


def main() -> int:
    try:
        errors = validate()
    except (OSError, KeyError, TypeError, yaml.YAMLError) as exc:
        print(f"evidence validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(
        "Evidence matrix valid: P1-P26 and S1 present; third-party PDF exclusion policy "
        "verified; local source and duplicate hashes verified where files are lawfully present."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
