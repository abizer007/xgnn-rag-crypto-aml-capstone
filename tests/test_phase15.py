"""Offline regression tests for capability, semantic, freeze and blinding boundaries."""

from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pytest

from cetra_aml.knowledge.provenance import read
from cetra_aml.knowledge.query_benchmark import graph_envelope, render, route_ids, select_strata
from cetra_aml.knowledge.query_execution import cache_key, verify_freeze
from cetra_aml.schema_validation import validate_record

ROOT = Path(__file__).resolve().parents[1]


def test_selection_ignores_labels_and_input_order() -> None:
    rows = [
        {"case_id_hash": str(i), "alert_tier": str(i % 3), "source_label": i % 2} for i in range(20)
    ]
    first = [r["case_id_hash"] for r in select_strata(rows)]
    for row in rows:
        row["source_label"] = "POISONED_DO_NOT_USE"
    assert [r["case_id_hash"] for r in select_strata(list(reversed(rows)))] == first


def test_amlsim_prediction_never_calls_model_or_phase6() -> None:
    checkpoint = Mock(side_effect=AssertionError("must not invoke checkpoint"))
    with pytest.raises(ValueError, match="CAPABILITY_UNAVAILABLE_ARTIFACT_NOT_PERSISTED"):
        render(
            {
                "dataset": "amlsim",
                "source": "Phase7/8",
                "checkpoint": checkpoint,
                "phase6": checkpoint,
            },
            "P094",
        )
    checkpoint.assert_not_called()


@pytest.mark.parametrize(
    "dataset,family", [("ethereum", "P095"), ("elliptic2", "P097"), ("amlsim", "P099")]
)
def test_unsupported_capabilities_rejected(dataset: str, family: str) -> None:
    with pytest.raises(ValueError, match="NOT_APPLICABLE"):
        render({"dataset": dataset}, family)


def test_anonymous_structural_fields_fail() -> None:
    with pytest.raises(ValueError, match="unapproved structural"):
        render({"dataset": "elliptic2", "structure": {"feat#1": 4}}, "P095")


def test_motif_is_additive_and_raw_does_not_name_motif() -> None:
    case = {
        "dataset": "amlsim",
        "structure": {"node_count": 5},
        "motifs": [{"motif_id": "directed_cycle"}],
    }
    raw, _ = render(case, "P095")
    motif, _ = render(case, "P098")
    assert motif.startswith(raw) and "directed cycle" not in raw
    assert "STRUCTURAL PATTERN" in motif


def test_graph_unavailability_is_not_empty_supported_evidence() -> None:
    assert graph_envelope()["evidence"] is None
    with pytest.raises(ValueError, match="provenance"):
        graph_envelope("SUPPORTED", {})
    with pytest.raises(ValueError, match="cannot contain"):
        graph_envelope(evidence={"invented": True})


def test_routes_exclude_sanctions_and_doj_from_primary() -> None:
    chunks = [
        {"chunk_id": name, "source_id": name}
        for name in ("OFAC_SDN", "DOJ_FORCE_2015", "FATF_REC_2026", "FINCEN_SCAM_ALERT_2026")
    ]
    assert route_ids(chunks, "HISTORICAL_CASE") == {"DOJ_FORCE_2015"}
    assert route_ids(chunks, "REGULATION_TYPOLOGY") == {"FATF_REC_2026", "FINCEN_SCAM_ALERT_2026"}


def test_retrieval_requires_existing_freeze(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        verify_freeze(tmp_path)


def test_cache_binds_route_method_and_snapshots() -> None:
    q = {"text_hash": "a"}
    assert (
        len(
            {
                cache_key(q, r, m, s)
                for r in ("HISTORICAL_CASE", "REGULATION_TYPOLOGY")
                for m in ("bm25", "dense")
                for s in ("a", "b")
            }
        )
        == 8
    )


def test_frozen_queries_replay_with_provenance() -> None:
    if not (ROOT / "knowledge_registry/phase15_cases.json").exists():
        pytest.skip("benchmark not frozen yet")
    cases = read(ROOT / "knowledge_registry/phase15_cases.json")["payload"]["records"]
    for case in cases:
        if case["dataset"] in {"ethereum", "elliptic2"}:
            baseline, _ = render(case, "P094")
            confidence, _ = render(case, "P099")
            assert confidence.startswith(baseline) and "confidence" not in baseline
            broken = deepcopy(case)
            broken["governance"]["policy_fingerprint"] = ""
            with pytest.raises(ValueError, match="provenance"):
                render(broken, "P099")
        if case["dataset"] == "ethereum":
            text, structured = render(case, "P097")
            assert structured["explanation"]["rendered_feature_names"] == 0
            assert all(f["display_name"] not in text for f in case["explanation"]["features"])
            broken = deepcopy(case)
            broken["explanation"]["explanation_checksum"] = ""
            with pytest.raises(ValueError, match="provenance"):
                render(broken, "P097")


def test_pool_schema_rejects_method_and_judgments() -> None:
    from jsonschema import ValidationError

    row = {
        "candidate_id": "a",
        "query_id": "q",
        "query_text": "query",
        "local_evidence_reference": {},
        "source_authority": "FATF",
        "publication_date": "UNKNOWN",
        "currentness": "UNKNOWN",
    }
    artifact = {
        "schema_version": "1.0.0",
        "kind": "pool",
        "payload": {"status": "JUDGMENTS_NOT_STARTED", "judgment_count": 0, "records": [row]},
    }
    validate_record(artifact, "phase15_artifact")
    row["retrieval_method"] = "bm25"
    with pytest.raises(ValidationError):
        validate_record(artifact, "phase15_artifact")
    del row["retrieval_method"]
    artifact["payload"]["judgment_count"] = 1
    with pytest.raises(ValidationError):
        validate_record(artifact, "phase15_artifact")


def test_completed_benchmark_integrity() -> None:
    from cetra_aml.knowledge.query_validation import validate

    if not (ROOT / "evaluation_registry/phase15_completion.json").exists():
        pytest.skip("canonical benchmark not complete yet")
    assert validate(ROOT, require_ready=True)["status"] == "READY"


def test_frozen_query_tampering_fails(tmp_path: Path) -> None:
    import shutil

    from cetra_aml.knowledge.query_execution import QUERY_PATHS, SNAPSHOT_PATH

    if not (ROOT / SNAPSHOT_PATH).exists():
        pytest.skip("benchmark not frozen yet")
    for name in [*QUERY_PATHS, SNAPSHOT_PATH]:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    (tmp_path / QUERY_PATHS[1]).write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="frozen binding changed"):
        verify_freeze(tmp_path)
