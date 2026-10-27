"""Phase 25E publication-projection regression tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from scripts.build_phase25e_publication import ROOT, build


def _read_json(path: Path) -> dict[str, object]:
    value = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return value


def test_phase25e_publication_projection_is_source_bound() -> None:
    """Every claim source and publication output remains checksum bound."""
    build()
    registry = ROOT / "evaluation_registry" / "phase25e"
    ledger = _read_json(registry / "claim_to_evidence.json")
    manifest = _read_json(registry / "publication_manifest.json")

    assert ledger["phase"] == "PHASE_25E"
    assert ledger["test_partition_accessed"] is False
    claims = ledger["claims"]
    assert isinstance(claims, list)
    assert len(claims) >= 8
    classifications = {claim["claim_id"]: claim["classification"] for claim in claims}
    assert classifications["P25E-RQ2-RARE-EXTENDED"].startswith("INCONCLUSIVE")
    assert "BLOCKED" in classifications["P25E-RETRIEVAL-RAG"]

    for relative, record in manifest["inputs"].items():
        path = ROOT / relative
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
        assert path.stat().st_size == record["bytes"]
    for relative, record in manifest["outputs"].items():
        path = ROOT / relative
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
        assert path.stat().st_size == record["bytes"]


def test_phase25e_manuscript_preserves_scientific_boundaries() -> None:
    """Historical blockers remain byte-preserved after the assessment lifecycle."""
    manuscript = (ROOT / "paper" / "archive" / "manuscript_pre_phase25h_assessment.md").read_text(
        encoding="utf-8"
    )
    required = [
        "EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE",
        "125 positives among 79,203",
        "model sensitivity, not a causal explanation",
        "zero human relevance judgments",
        "zero genuine generated reports",
        "SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK",
        "No locked test labels",
    ]
    for text in required:
        assert text in manuscript
    current = (ROOT / "paper" / "manuscript.md").read_text(encoding="utf-8")
    assert "READY_WITH_MANDATORY_RETROSPECTIVE_QUALIFICATION" not in current
    assert "ready only with mandatory retrospective qualification" in current
    assert "GraphSAGE" in current and "DIRECTION_REVERSED" in current


def test_phase25e_figures_are_accessible_and_dataset_specific() -> None:
    """Generated SVGs include accessible titles and do not pool datasets."""
    build()
    figure_dir = ROOT / "publication" / "phase25e" / "figures"
    figures = sorted(figure_dir.glob("*.svg"))
    assert len(figures) == 3
    for figure in figures:
        text = figure.read_text(encoding="utf-8")
        assert 'role="img"' in text
        assert "<title" in text
        assert "<desc" in text
    assert "Elliptic" in (figure_dir / "elliptic_model_families.svg").read_text(encoding="utf-8")
    assert "AMLSim" in (figure_dir / "amlsim_loss_comparison.svg").read_text(encoding="utf-8")
