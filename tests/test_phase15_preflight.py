"""The historical preflight audit must not masquerade as a completed query benchmark."""

from copy import deepcopy
from pathlib import Path

import pytest
import yaml
from jsonschema import ValidationError

from cetra_aml.knowledge.provenance import file_sha256, read
from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]


def test_preflight_retains_regression_closure_and_artifact_gap() -> None:
    record = read(ROOT / "evaluation_registry/phase15_preflight.json")
    validate_record(record, "phase15_preflight")
    assert record["regression_gate"]["exit_code"] == 0
    assert record["regression_gate"]["full_suite_invocations"] == 1
    assert all(item["keys"] == ["transaction_id", "embedding"] for item in record["amlsim_exports"])
    assert sum(record["ledger"].values()) == 200
    for item in record["parent_checks"]:
        if not item["path"].startswith("data/"):
            assert file_sha256(ROOT / item["path"]) == item["actual_sha256"]
    audit = yaml.safe_load((ROOT / "research_registry/source_audit.yaml").read_text())
    assert any(item["id"] == "SRC-PHASE15-001" for item in audit["observations"])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("PHASE14_POSTFIX_FULL_SUITE_PASS", False),
        ("query_snapshot_created", True),
        ("phase16_judgments_accessed", True),
        ("predictive_inference_runs", 1),
        ("decision", "QUERY-PATH-1"),
    ],
)
def test_preflight_cannot_claim_unperformed_work(field: str, value: object) -> None:
    record = deepcopy(read(ROOT / "evaluation_registry/phase15_preflight.json"))
    record[field] = value
    with pytest.raises(ValidationError):
        validate_record(record, "phase15_preflight")
