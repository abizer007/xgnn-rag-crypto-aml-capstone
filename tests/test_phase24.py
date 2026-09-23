"""Offline adversarial fixtures for the independent final audit and publication gate."""

from __future__ import annotations

import copy
from pathlib import Path

import jsonschema  # type: ignore[import-untyped]
import numpy as np
import pytest

from cetra_aml.audit.phase24.claims import audit_cells, compare_claim
from cetra_aml.audit.phase24.contracts import gate, read, require_writing, safe_path, sha, write
from cetra_aml.audit.phase24.grounding import check_citation
from cetra_aml.audit.phase24.leakage import check_partitions, check_policy
from cetra_aml.audit.phase24.predictions import average_precision
from cetra_aml.audit.phase24.reproduction import verify_manifest
from cetra_aml.audit.phase24.validation import language_errors, surface_errors

ROOT = Path(__file__).resolve().parents[1]


def test_split_overlap_and_duplicates() -> None:
    assert check_partitions({"train": [1, 2], "test": [2, 3]})
    assert check_partitions({"train": [1, 1], "test": [3]})
    assert not check_partitions({"train": [1, 2], "validation": [3], "test": [4]})


@pytest.mark.parametrize(
    "record",
    [
        {"future_records_used": True},
        {"future_topology_used": True},
        {"feature_max_time": 9, "prediction_time": 8},
        {"fit_partition": "test"},
        {"fit_partition": "validation"},
        {"calibration_partition": "test"},
        {"target_derived_features": ["label"]},
    ],
)
def test_leakage_policy_rejects_prohibited_evidence(record: dict[str, object]) -> None:
    assert check_policy(record)


@pytest.mark.parametrize(
    "status", ["INCONCLUSIVE", "DESCRIPTIVE_ONLY", "PARTIALLY_SUPPORTED", "BLOCKED_UPSTREAM"]
)
def test_claim_status_cannot_be_promoted(status: str) -> None:
    assert compare_claim({"id": "C21-3", "status": status}, {"id": "C21-3", "status": "SUPPORTED"})


@pytest.mark.parametrize(
    "text",
    [
        "SHAP identifies causal laundering factors",
        "synthetic results establish real-world performance",
        "RAG improves investigations",
        "LLM reports were accurate",
    ],
)
def test_direct_overclaims_fail(text: str) -> None:
    assert language_errors(text)


def test_independent_value_binding(tmp_path: Path) -> None:
    write(tmp_path, "evaluation_registry/source.json", {"metric": 0.00000009})
    payload = {
        "rows": [{"ap": 0.00000009}],
        "bindings": [
            {
                "ap": {
                    "operation": "identity",
                    "value": 0.00000009,
                    "source": "evaluation_registry/source.json",
                    "pointer": "/metric",
                }
            }
        ],
    }
    assert not audit_cells(tmp_path, payload)
    bad = copy.deepcopy(payload)
    bad["rows"][0]["ap"] = 0
    assert audit_cells(tmp_path, bad)
    bad = {"rows": [{"ap": 0.8}], "bindings": [{"ap": {"operation": "label", "value": 0.8}}]}
    assert audit_cells(tmp_path, bad)


@pytest.mark.parametrize(
    "path",
    [
        "data/phase16/labels.json",
        "knowledge_registry/phase16_partial.json",
        "../private.json",
        "C:/secret.json",
    ],
)
def test_path_denial_precedes_read(tmp_path: Path, path: str) -> None:
    with pytest.raises(ValueError):
        safe_path(tmp_path, path)


def test_mechanical_citation_and_fixture_separation() -> None:
    sources = {"s": {}}
    chunks = {
        "c": {"source_id": "s", "source_sha256": "abc", "anchor_ids": ["a"], "pdf_pages": [1]}
    }
    anchors = {"a": {"source_id": "s", "pdf_page_index": 1}}
    citation = {"source_id": "s", "source_sha256": "abc", "chunk_id": "c", "anchor_ids": ["a"]}
    assert not check_citation(citation, sources, chunks, anchors)
    assert check_citation(citation, {}, chunks, anchors)
    assert check_citation(citation, sources, chunks, {"a": {"source_id": "s", "pdf_page_index": 2}})
    assert check_citation(
        {**citation, "evidence_class": "FIXTURE_ONLY", "presented_as_real": True},
        sources,
        chunks,
        anchors,
    )
    chunks["c"]["pdf_pages"] = []
    anchors["a"]["pdf_page_index"] = None
    assert not check_citation(citation, sources, chunks, anchors)


def test_snapshot_manifest_and_restricted_exclusion(tmp_path: Path) -> None:
    write(tmp_path, "docs/allowed.md", "reviewed overlay")
    bindings = {"docs/allowed.md": sha(tmp_path / "docs/allowed.md")}
    assert not verify_manifest(tmp_path, bindings)
    write(tmp_path, "docs/allowed.md", "different overlay")
    assert verify_manifest(tmp_path, bindings)
    assert verify_manifest(tmp_path, {"data/raw/example.csv": "a" * 64})


def test_critical_gate_stops_writing(tmp_path: Path) -> None:
    assert gate(["hash mismatch"], [], "CLEAN_PUBLICATION_REPRODUCTION_VERIFIED") == "AUDIT-GATE-3"
    assert gate([], [], "CLEAN_REPRODUCTION_BLOCKED_OFFLINE_DEPENDENCY") == "AUDIT-GATE-2"
    assert gate([], ["missing infrastructure"], "") == "AUDIT-GATE-4"
    write(tmp_path, "evaluation_registry/phase24_evidence.json", {"audit_gate": "AUDIT-GATE-3"})
    with pytest.raises(ValueError, match="prohibited"):
        require_writing(tmp_path)


@pytest.mark.parametrize("surface", ["paper", "report", "presentation"])
def test_all_surfaces_reject_orphan_claims_and_references(surface: str) -> None:
    assert surface_errors(surface + " [C21-999] [@missing]", {"C21-1"}, {"P1"})
    assert not surface_errors(surface + " [C21-1] [@P1]", {"C21-1"}, {"P1"})


def test_ap_ties_and_unknown_labels() -> None:
    assert average_precision([1, 0, 1], [0.9, 0.5, 0.5]) == pytest.approx(5 / 6)
    assert average_precision([1, 0], [0.5, 0.5]) == pytest.approx(0.5)
    assert average_precision([0, 0], [0.1, 0.8]) is None
    with pytest.raises(ValueError):
        average_precision([-1, 1], [0.1, 0.8])
    with pytest.raises(ValueError):
        average_precision([0, 1], [np.nan, 0.8])


def test_versioned_gate_schema_and_no_false_scientific_readiness() -> None:
    record = read(ROOT, "evaluation_registry/phase24_evidence.json")
    schema = read(ROOT, "src/cetra_aml/schemas/phase24_audit.schema.json")
    jsonschema.validate(record, schema)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({**record, "FULL_PROJECT_SCIENTIFIC_READY": True}, schema)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(
            {**record, "critical_findings": ["leakage"], "audit_gate": "AUDIT-GATE-1"}, schema
        )
