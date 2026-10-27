"""Offline checks for source-bound publication AP reconciliation."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "paper/springer_final/scripts/reconcile_results.py"


def load_reconciler() -> ModuleType:
    """Load the standalone audit script without model modules."""
    spec = importlib.util.spec_from_file_location("springer_reconciliation", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_publication_ap_groups_tied_scores() -> None:
    """Tied transactions contribute at one distinct threshold, not arbitrary order."""
    ap = load_reconciler().average_precision
    assert ap([1, 0, 1], [0.8, 0.8, 0.2]) == pytest.approx(7 / 12)
    assert ap([0, 1, 1], [0.8, 0.8, 0.2]) == pytest.approx(7 / 12)


def test_publication_ap_rejects_unknown_labels_and_nonfinite_scores() -> None:
    """Unknown labels must never become benign audit observations."""
    ap = load_reconciler().average_precision
    with pytest.raises(ValueError, match="unknown labels"):
        ap([-1, 1], [0.2, 0.8])
    with pytest.raises(ValueError, match="nonfinite"):
        ap([0, 1], [float("nan"), 0.8])
    with pytest.raises(ValueError, match="without positives"):
        ap([0, 0], [0.2, 0.8])


def test_publication_reconciliation_schema_and_checkpoint_populations() -> None:
    """The released ledger contains exactly the frozen model and seed inventory."""
    out = ROOT / "paper/springer_final"
    report = json.loads((out / "audits/reconciliation.json").read_text(encoding="utf-8"))
    schema = json.loads((out / "schemas/reconciliation.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(report, schema)
    neural = [r for r in report["records"] if r["seed"] is not None]
    assert len(neural) == 30
    for family in {r["model_family"] for r in neural}:
        rows = [r for r in neural if r["model_family"] == family]
        assert {r["seed"] for r in rows} == {13, 29, 42, 71, 101}
        for row in rows:
            if family.startswith("gcn_"):
                assert row["checkpoint_generation"] == "PHASE25H_CORRECTED_STRICT_GCN"
            assert row["assessment_ap"] - row["development_ap"] == pytest.approx(
                row["assessment_minus_development"]
            )
            assert row["development_prediction_verification"]["status"] == "PASS"
            assert row["assessment_prediction_verification"]["status"] == "PASS"


def test_legacy_numeric_audit_covers_all_numeric_lines() -> None:
    """The original manuscript audit must not silently omit numeric statements."""
    import re

    out = ROOT / "paper/springer_final"
    report = json.loads(
        (out / "audits/legacy_manuscript_numeric_audit.json").read_text(encoding="utf-8")
    )
    schema = json.loads(
        (out / "schemas/legacy_manuscript_numeric_audit.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.validate(report, schema)
    original = (ROOT / report["source"]["path"]).read_text(encoding="utf-8").splitlines()
    expected = {
        n for n, line in enumerate(original, 1) if re.search(r"(?<![A-Za-z])[-+]?\d[\d,.]*", line)
    }
    actual = {item["line"] for item in report["records"]}
    assert expected <= actual
    assert report["numeric_line_count"] == len(report["records"])
    assert any(
        item["classification"] == "HISTORICAL_GCN_NOT_MATCHED_PRIMARY" for item in report["records"]
    )
