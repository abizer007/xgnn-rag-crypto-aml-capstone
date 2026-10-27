"""Cross-artifact validation for the Phase 25G preparation-only package."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, cast

from cetra_aml.data.local import project_root, sha256_file
from cetra_aml.evaluation.phase25f_validation import validate_phase25f
from cetra_aml.schema_validation import validate_record

PHASE25F_MANUSCRIPT_SHA256 = "20f79ae53ed3ea549c12b20836a978e88bab1ad9a67b54a9fab8adca63a91902"


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return cast(dict[str, Any], value)


def _verify_entries(base: Path, entries: dict[str, Any]) -> None:
    for key, raw in entries.items():
        entry = cast(dict[str, Any], raw)
        path = base / str(entry["path"])
        if not path.is_file():
            raise FileNotFoundError(f"registered artifact missing: {key}: {path}")
        if path.stat().st_size != int(entry["bytes"]):
            raise ValueError(f"registered artifact size drift: {key}: {path}")
        if sha256_file(path) != entry["sha256"]:
            raise ValueError(f"registered artifact hash drift: {key}: {path}")


def validate_phase25g(root: Path | None = None) -> dict[str, Any]:
    """Validate Phase 25G evidence, publication outputs, and the closed firewall."""
    base = project_root() if root is None else root
    phase25f = validate_phase25f(base)
    registry = base / "evaluation_registry" / "phase25g"
    preparation = _read(registry / "preparation_status.json")
    manifest = _read(registry / "publication_manifest.json")
    validate_record(preparation, "phase25g_preparation")
    validate_record(manifest, "phase25g_publication_manifest")

    if (base / "evaluation_registry/phase25f/owner_authorization.json").exists():
        raise ValueError("authorization appeared after preparation; rebuild Phase 25G deliberately")
    assessment = base / "evaluation_registry/phase25f/assessment"
    if assessment.exists() and any(assessment.rglob("*.json")):
        raise ValueError("unexpected Phase 25F assessment output in preparation-only package")
    if (registry / "final_assessment.json").exists():
        raise ValueError("Phase 25G final assessment must not exist without genuine evidence")
    if preparation["test_partition_accessed"] is not False:
        raise ValueError("Phase 25G preparation record violates the locked-data boundary")
    if preparation["assessment_status"] != "NOT_EXECUTED":
        raise ValueError("Phase 25G assessment status drift")
    if preparation["selected_model_count"] != 31:
        raise ValueError("Phase 25G frozen model count drift")

    _verify_entries(base, cast(dict[str, Any], manifest["inputs"]))
    _verify_entries(base, cast(dict[str, Any], manifest["outputs"]))
    _verify_entries(base, cast(dict[str, Any], manifest["referenced_figures"]))
    _verify_entries(base, cast(dict[str, Any], manifest["supporting_documents"]))
    _verify_entries(base, {"builder": manifest["builder"]})
    archive = cast(dict[str, Any], manifest["manuscript_archive"])
    _verify_entries(base, {"archive": archive["archive"], "live": archive["live_manuscript"]})
    if archive["phase25f_source_sha256"] != PHASE25F_MANUSCRIPT_SHA256:
        raise ValueError("registered Phase 25F manuscript identity drift")
    if cast(dict[str, Any], archive["archive"])["sha256"] != PHASE25F_MANUSCRIPT_SHA256:
        raise ValueError("pre-Phase25G manuscript archive is not byte-identical")

    manuscript = (base / "paper/manuscript.md").read_text(encoding="utf-8")
    required_text = [
        "Final assessment status: NOT EXECUTED",
        "PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY",
        "No Phase 25F test metrics exist",
        "0.909190",
        "0.834790",
        "0.709006",
        "model sensitivity rather than causal evidence",
        "36,824",
    ]
    absent = [text for text in required_text if text not in manuscript]
    if absent:
        raise ValueError(f"Phase 25G manuscript disclosures missing: {absent}")

    svg_entries = [
        entry
        for entry in cast(dict[str, Any], manifest["referenced_figures"]).values()
        if str(cast(dict[str, Any], entry)["path"]).endswith(".svg")
    ]
    if len(svg_entries) != 6:
        raise ValueError(f"expected six referenced vector figures, found {len(svg_entries)}")
    for raw in svg_entries:
        figure = base / str(cast(dict[str, Any], raw)["path"])
        text = figure.read_text(encoding="utf-8")
        if 'role="img"' not in text or "<title" not in text or "<desc" not in text:
            raise ValueError(f"inaccessible SVG: {figure}")

    return {
        "status": preparation["status"],
        "final_readiness_classification": preparation["final_readiness_classification"],
        "phase25f_status": phase25f["status"],
        "selected_model_count": preparation["selected_model_count"],
        "checkpoint_restore_count": preparation["checks"]["checkpoint_hashes_and_restore"][
            "verified"
        ],
        "development_prediction_reproduction_count": preparation["checks"][
            "development_prediction_reproduction"
        ]["reproduced"],
        "finding_count": len(preparation["findings"]),
        "publication_output_count": len(cast(dict[str, Any], manifest["outputs"])),
        "referenced_figure_count": len(cast(dict[str, Any], manifest["referenced_figures"])),
        "owner_authorization_present": False,
        "test_partition_accessed": False,
        "final_assessment_status": "NOT_EXECUTED",
    }
