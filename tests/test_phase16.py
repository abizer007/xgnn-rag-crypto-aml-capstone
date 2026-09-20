"""Synthetic Phase16 fixtures; never label canonical retrieval candidates."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest
from jsonschema.exceptions import ValidationError

from cetra_aml.knowledge.human_annotation import annotation_path, raw_records
from cetra_aml.knowledge.human_metrics import agreement, dcg, metrics
from cetra_aml.knowledge.human_protocol import (
    ROOT,
    check_seal,
    scan_blinding,
    schema,
    subset,
    variants,
)
from cetra_aml.knowledge.provenance import fingerprint, freeze_json, read


def test_hand_computed_metrics() -> None:
    """All expected values are calculated independently on fabricated IDs."""
    qrels = {"a": 3, "b": 0, "c": 2, "d": 1, "e": 0, "f": 2}
    actual = metrics(["b", "c", "d", "a", "e"], qrels)
    assert actual["Precision@1"] == 0
    assert actual["Precision@3"] == pytest.approx(1 / 3)
    assert actual["Precision@5"] == 0.4
    assert actual["POOLED_RECALL@3"] == pytest.approx(1 / 3)
    assert actual["POOLED_RECALL@5"] == pytest.approx(2 / 3)
    assert actual["MRR@5"] == 0.5
    assert actual["nDCG@3"] == pytest.approx(
        (3 / math.log2(3) + 1 / 2) / (7 + 3 / math.log2(3) + 3 / 2)
    )
    assert dcg([3, 2, 1]) == pytest.approx(7 + 3 / math.log2(3) + 0.5)


def test_zero_short_and_missing() -> None:
    result = metrics(["a"], {"a": 0})
    assert result["POOLED_RECALL@5"] is None
    assert result["nDCG@5"] == 0
    assert result["pooled_recall_state"] == "NO_RELEVANT_POOLED_ITEM"
    assert metrics(["a"], {"a": 3})["Precision@5"] == 0.2
    with pytest.raises(ValueError, match="missing"):
        metrics(["a"], {})
    with pytest.raises(ValueError, match="duplicate"):
        metrics(["a", "a"], {"a": 0})
    for grade in (True, -1, 4, 2.0, "X"):
        with pytest.raises(ValueError):
            metrics(["a"], {"a": grade})  # type: ignore[dict-item]


def test_agreement_hand_fixture() -> None:
    assert agreement([0, 1, 2, 3], [0, 1, 2, 3])["ordinal_alpha"] == 1
    assert agreement([0, 0], [0, 0])["ordinal_alpha"] is None
    result = agreement([0, 0, 3, 3], [0, 3, 0, 3])
    assert result["exact"] == result["binary"] == 0.5
    assert result["quadratic_kappa"] == 0
    # Two discordant pairs; observed distance 8, expected 64/7, alpha=1/8.
    assert result["ordinal_alpha"] == pytest.approx(0.125)
    assert agreement(["X", 2], [3, 2])["X_pairs"] == 1


@pytest.mark.parametrize(
    "field",
    [
        "method_score",
        "rank",
        "nested_bm25",
        "dense",
        "hybrid",
        "reranker",
        "rrf",
        "crossencoder",
        "true_label",
        "prediction_correctness",
        "chunk_id",
    ],
)
def test_recursive_blinding(field: str) -> None:
    with pytest.raises(ValueError, match="blinding"):
        scan_blinding({"outer": [{field: 1}]})
    scan_blinding({"evidence_text": "A source may use the word rank in its prose."})


def test_transform_preserves_decimals_and_caveats() -> None:
    q = {
        "query_id": "fixture",
        "case_id": "case",
        "dataset": "amlsim",
        "family": "P095",
        "text": "Synthetic context. time span=1.25. Retrieve AML investigation guidance and risk indicators. Not proof of criminal activity.",
    }
    compact, order = variants(q)
    assert "time span=1.25." in compact["text"]
    assert order["text"].startswith("Not proof of criminal activity.")
    assert sorted(order["text"].split()) == sorted(q["text"].split())
    assert "Retrieve AML" in q["text"]


def test_stratified_deterministic_selection() -> None:
    qs = [
        {"query_id": f"{d}-{f}-{i}", "dataset": d, "family": f}
        for d in ("ethereum", "elliptic2", "amlsim")
        for f in ("P094", "P095")
        for i in range(6)
    ]
    assert subset(qs) == subset(list(reversed(qs)))
    assert len(set(subset(qs))) == 12


def test_seal_tampering() -> None:
    value = {"x": 1}
    value["fingerprint"] = fingerprint(value)  # type: ignore[assignment]
    check_seal(value)
    value["x"] = 2
    with pytest.raises(ValueError):
        check_seal(value)


def fixture_annotation(tmp_path: Path) -> tuple[dict, list, Path]:
    target = tmp_path / "src/cetra_aml/schemas"
    target.mkdir(parents=True)
    (target / "phase16.schema.json").write_bytes(
        (ROOT / "src/cetra_aml/schemas/phase16.schema.json").read_bytes()
    )
    protocol = {"fingerprint": "a" * 64, "freeze_timestamp": "2026-09-08T01:00:00+00:00"}
    path = annotation_path("ANN_A", tmp_path)
    freeze_json(
        path.with_suffix(".session.json"),
        {
            "schema_version": "1.0.0",
            "annotator": "ANN_A",
            "protocol_fingerprint": "a" * 64,
            "started_at": "2026-09-08T02:00:00+00:00",
            "human_attestation": True,
            "independent_attestation": True,
            "person_token_hash": "b" * 64,
        },
    )
    row = {
        "schema_version": "1.0.0",
        "annotator": "ANN_A",
        "protocol_fingerprint": "a" * 64,
        "candidate_id": "SYNTHETIC_ONLY",
        "judgment": 2,
        "note": "fixture",
        "timestamp": "2026-09-08T03:00:00+00:00",
        "position": 0,
        "previous_checksum": "0" * 64,
    }
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
    return protocol, [{"candidate_id": "SYNTHETIC_ONLY"}], path


def test_annotation_schema_and_chain(tmp_path: Path) -> None:
    protocol, items, path = fixture_annotation(tmp_path)
    assert len(raw_records("ANN_A", items, protocol, tmp_path, complete=True)) == 1
    row = json.loads(path.read_text())
    row["rank"] = 1
    with pytest.raises(ValidationError):
        schema(row, "annotation")
    del row["rank"]
    row["timestamp"] = "2026-09-08T00:00:00+00:00"
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="FIREWALL"):
        raw_records("ANN_A", items, protocol, tmp_path)


def test_duplicates_and_missing_rejected(tmp_path: Path) -> None:
    protocol, items, path = fixture_annotation(tmp_path)
    path.write_text(path.read_text() * 2)
    with pytest.raises(ValueError):
        raw_records("ANN_A", items, protocol, tmp_path)
    path.write_text("")
    with pytest.raises(ValueError, match="HUMAN_JUDGMENTS_REQUIRED"):
        raw_records("ANN_A", items, protocol, tmp_path, complete=True)


def test_version_membership_excludes_missing_sources() -> None:
    snapshot = read(ROOT / "knowledge_registry/phase12_snapshot.json")
    assert len(snapshot["source_checksums"]) == 11
    assert "FATF_REC_2026" in snapshot["source_ids"]
    assert "FATF_REC_2026" not in snapshot["source_checksums"]


def test_tracked_stage_a_validator_and_schemas() -> None:
    from cetra_aml.knowledge.human_validation import validate

    state = validate()
    assert state["status"] == "PHASE16_HUMAN_JUDGMENTS_REQUIRED"
    assert state["counts"] == {
        "PRIMARY": 734,
        "DEPTH_AUDIT": 150,
        "SENSITIVITY": 362,
        "CORPUS_VERSION": 119,
    }
    assert state["total_items"] == 1365


def test_x_needs_failure_reason(tmp_path: Path) -> None:
    protocol, items, path = fixture_annotation(tmp_path)
    row = json.loads(path.read_text())
    row.update(judgment="X", note="")
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="failure reason"):
        raw_records("ANN_A", items, protocol, tmp_path)


def test_qrels_fifth_rank_and_context_gain() -> None:
    result = metrics(["a", "b", "c", "d", "e"], {"a": 1, "b": 0, "c": 0, "d": 1, "e": 2})
    assert result["MRR@5"] == 0.2
    assert result["Precision@3"] == 0
    assert result["nDCG@1"] == pytest.approx(1 / 3)
