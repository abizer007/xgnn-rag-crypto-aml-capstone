"""Phase18 orchestration gates and immutable provenance tests."""

from __future__ import annotations

import copy
from typing import Any

import pytest

from cetra_aml.knowledge.provenance import ROOT, fingerprint, read
from cetra_aml.knowledge.report_fixtures import FIXTURE_PATH, build_fixture
from cetra_aml.knowledge.report_run import (
    audit,
    evaluate_bound_report,
    evaluate_phase17_run,
    policy,
)


def bundle() -> dict[str, Any]:
    fixture = build_fixture(read(ROOT / FIXTURE_PATH)["fixtures"][0])
    return {"report": fixture["report"], "context": fixture["context"]}


def test_baseline_and_policy_are_bound() -> None:
    state = audit()
    assert state["real_reports"] == 0
    assert state["phase16_status"] == "PHASE16_HUMAN_JUDGMENTS_REQUIRED"
    assert state["policy_fingerprint"] == policy()["policy_fingerprint"]


def test_bound_evaluation_does_not_invent_semantics() -> None:
    original = bundle()
    snapshot = copy.deepcopy(original)
    result = evaluate_bound_report(original)
    assert result["semantic_support"] == "SEMANTIC_SUPPORT_NOT_EVALUATED"
    assert result["bindings"]["context_hash"] == fingerprint(original["context"])
    assert original == snapshot


@pytest.mark.parametrize("field", ["report", "context"])
def test_provenance_tampering_fails(field: str) -> None:
    value = bundle()
    if field == "report":
        value[field]["content"]["model_risk_summary"] = "Changed report text."
    else:
        value[field]["RETRIEVED_EVIDENCE"][0]["text"] = "Changed evidence."
    with pytest.raises(ValueError, match="HASH_MISMATCH"):
        evaluate_bound_report(value)


def test_replay_requires_successful_registered_run() -> None:
    with pytest.raises(ValueError, match="SCIENTIFIC_EVALUATION_PENDING"):
        evaluate_phase17_run("phase17-provisional-v1-runtime-ready")
    with pytest.raises(ValueError, match="INVALID_RUN_ID"):
        evaluate_phase17_run("../forbidden")


def test_scientific_gate_remains_closed() -> None:
    from cetra_aml.knowledge.report_validation import validate

    with pytest.raises(ValueError, match="SCIENTIFIC_EVALUATION_PENDING"):
        validate(require_scientific_ready=True)
