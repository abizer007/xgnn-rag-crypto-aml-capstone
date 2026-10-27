"""Cross-artifact validation for the Phase 25F publication package."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25f import validate_freeze_receipt
from cetra_aml.schema_validation import validate_record


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _verify_file_entries(base: Path, entries: dict[str, Any]) -> None:
    for key, raw in entries.items():
        entry = cast(dict[str, Any], raw)
        path = base / str(entry["path"])
        if not path.is_file():
            raise FileNotFoundError(f"registered artifact missing: {key}: {path}")
        if sha256_file(path) != entry["sha256"]:
            raise ValueError(f"registered artifact hash drift: {key}: {path}")
        if path.stat().st_size != int(entry["bytes"]):
            raise ValueError(f"registered artifact size drift: {key}: {path}")


def validate_phase25f(root: Path | None = None) -> dict[str, Any]:
    """Validate the frozen firewall, evidence schemas, paper, and publication bundle."""
    base = project_root() if root is None else root
    registry = base / "evaluation_registry" / "phase25f"
    freeze = validate_freeze_receipt(base)
    evidence = _read(registry / "development_evidence.json")
    claims = _read(registry / "claim_to_evidence.json")
    manifest = _read(registry / "publication_manifest.json")
    validate_record(evidence, "phase25f_development_evidence")
    validate_record(claims, "phase25f_claims")
    validate_record(manifest, "phase25f_publication_manifest")
    _verify_file_entries(base, cast(dict[str, Any], manifest["inputs"]))
    _verify_file_entries(base, cast(dict[str, Any], manifest["outputs"]))
    builder = cast(dict[str, Any], manifest["builder"])
    _verify_file_entries(base, {"builder": builder})

    if (registry / "owner_authorization.json").exists():
        raise ValueError("unexpected owner authorization in pending Phase 25F package")
    assessment = registry / "assessment"
    if assessment.exists() and any(assessment.rglob("*.json")):
        raise ValueError("unexpected Phase 25F assessment output before authorization")
    if evidence["test_partition_accessed"] is not False:
        raise ValueError("development evidence improperly claims test access")
    if claims["test_partition_accessed"] is not False:
        raise ValueError("claim ledger improperly claims test access")

    required_docs = [
        "docs/phase25/phase25f_completion_report.md",
        "docs/phase25/phase25f_scientific_review.md",
        "docs/phase25/phase25f_novelty_assessment.md",
        "docs/phase25/phase25f_reproducibility.md",
        "paper/manuscript.md",
        "paper/archive/manuscript_pre_phase25f.md",
        "publication/phase25f/README.md",
    ]
    missing = [relative for relative in required_docs if not (base / relative).is_file()]
    if missing:
        raise FileNotFoundError(f"Phase 25F documents missing: {missing}")

    manuscript = (base / "paper/manuscript.md").read_text(encoding="utf-8")
    required_text = [
        "FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE",
        "Final assessment status: PENDING PROJECT OWNER AUTHORIZATION",
        "No Phase 25F test metrics exist",
        "0.909190",
        "0.834790",
        "0.709006",
        "model sensitivity rather than causal evidence",
    ]
    absent = [text for text in required_text if text not in manuscript]
    if absent:
        raise ValueError(f"manuscript boundary disclosure missing: {absent}")

    figures = sorted((base / "publication/phase25f/figures").glob("figure*.svg"))
    if len(figures) != 6:
        raise ValueError(f"expected six vector figures, found {len(figures)}")
    for figure in figures:
        text = figure.read_text(encoding="utf-8")
        if 'role="img"' not in text or "<title" not in text or "<desc" not in text:
            raise ValueError(f"inaccessible SVG: {figure}")

    references = _read(registry / "bibliography.json")["references"]
    if len(cast(list[Any], references)) < 15:
        raise ValueError("focused bibliography is too small")
    if "SRC-PHASE25F-FROZEN-RETROSPECTIVE" not in (
        base / "research_registry/source_audit.yaml"
    ).read_text(encoding="utf-8"):
        raise ValueError("Phase 25F source-audit entry is missing")

    return {
        "status": "PASS_PENDING_OWNER_AUTHORIZATION",
        "assessment_classification": evidence["assessment_classification"],
        "selected_model_count": freeze["selected_model_count"],
        "development_run_count": len(cast(list[Any], evidence["runs"])),
        "claim_count": len(cast(list[Any], claims["claims"])),
        "publication_output_count": len(cast(dict[str, Any], manifest["outputs"])),
        "vector_figure_count": len(figures),
        "owner_authorization_present": False,
        "test_partition_accessed": False,
        "final_assessment_status": "PENDING_PROJECT_OWNER_AUTHORIZATION",
    }
