from __future__ import annotations

import copy
import hashlib
import json

import jsonschema
import pytest

from cetra_aml.knowledge.acquisition import AuthorityRedirect, acquire, inspect_payload
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    local_path,
    official_url,
    read,
    validate_anchor_contract,
    validate_schema,
    validate_source,
    validate_sources,
)


@pytest.fixture
def source():
    return copy.deepcopy(read(ROOT / "knowledge_registry/phase12_sources.json")["sources"][5])


@pytest.mark.parametrize(
    "url",
    [
        "https://ofac.treasury.gov.attacker.example/x",
        "http://ofac.treasury.gov/x",
        "https://user:secret@ofac.treasury.gov/x",
        "https://ofac.treasury.gov:444/x",
        "https://127.0.0.1/x",
    ],
)
def test_official_host_fail_closed(url):
    with pytest.raises(ValueError):
        official_url(url, "OFAC")


def test_delegation_only_for_transport():
    url = "https://wc2h-sls-prod-public-published.s3.us-gov-west-1.amazonaws.com/Published/file"
    with pytest.raises(ValueError):
        official_url(url, "OFAC")
    official_url(url, "OFAC", transport=True)
    with pytest.raises(ValueError):
        official_url(url, "FATF", transport=True)
    with pytest.raises(ValueError):
        AuthorityRedirect("OFAC").redirect_request(
            None, None, 302, "", {}, "https://attacker.example/x"
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("authority", "UNKNOWN"),
        ("jurisdiction", "GLOBAL_STANDARD"),
        ("raw_file_commit_allowed", True),
        ("publication_date", "2026-09-06"),
        ("retrieved_at", "2026-09-06T00:00:00Z"),
        ("retrieved_at", "2026-09-05"),
        ("topic_tags", ["SANCTIONS", "SANCTIONS"]),
        ("base_score", 0.2),
    ],
)
def test_source_rejects_unsafe_metadata(source, field, value):
    source[field] = value
    with pytest.raises((ValueError, jsonschema.ValidationError)):
        validate_source(source)


def test_source_duplicates_and_companion(source):
    with pytest.raises(ValueError):
        validate_sources([source, source])
    other = copy.deepcopy(source)
    other["source_id"] = "OTHER"
    with pytest.raises(ValueError):
        validate_sources([source, other])
    source["historical_domain_guidance"] = True
    with pytest.raises(ValueError):
        validate_source(source)


def test_fatf_historical_contract():
    rows = read(ROOT / "knowledge_registry/phase12_sources.json")["sources"]
    validate_sources(rows)
    old = next(s for s in rows if s["source_id"] == "FATF_VASP_2021")
    assert old["requires_companion_source"] == ["FATF_REC_2026"]
    assert old["document_status"] == "OFFICIAL_GUIDANCE"


def test_dynamic_requires_snapshot_and_list():
    s = copy.deepcopy(read(ROOT / "knowledge_registry/phase12_sources.json")["sources"][-1])
    validate_schema(s, "structured_resource")
    for field, value in [
        ("dynamic_source", False),
        ("source_list", "NOT_APPLICABLE"),
        ("retrieved_at", "UNKNOWN"),
        ("citation_anchor_status", "DEFERRED_P079_P082"),
    ]:
        broken = dict(s, **{field: value})
        with pytest.raises((ValueError, jsonschema.ValidationError)):
            validate_source(broken)


def test_fixture_anchor_preserves_allegation():
    block = "Synthetic contract fixture: the authority alleged laundering; the person was charged."
    raw = "a" * 64
    anchor = {
        "schema_version": "1.0.0",
        "anchor_id": "FIXTURE:" + raw[:16] + ":p1:b0",
        "source_id": "FIXTURE",
        "snapshot_id": "fixture-only",
        "raw_sha256": raw,
        "block_sha256": hashlib.sha256(block.encode()).hexdigest(),
        "page": 1,
        "section_heading": "Allegation",
        "block_index": 0,
        "extraction_version": "fixture-v1",
    }
    validate_anchor_contract(anchor, block, raw)
    validate_anchor_contract(copy.deepcopy(anchor), block, raw)
    with pytest.raises(ValueError):
        validate_anchor_contract(anchor, block.replace("charged", "convicted"), raw)
    with pytest.raises(ValueError):
        validate_anchor_contract(anchor, block, "b" * 64)
    doc = {
        "schema_version": "1.0.0",
        "document_id": "FIXTURE",
        "source_id": "FIXTURE",
        "snapshot_id": "fixture-only",
        "authority": "DOJ",
        "jurisdiction": "US_FEDERAL",
        "source_kind": "NARRATIVE_DOCUMENT",
        "publication_date": "UNKNOWN",
        "raw_sha256": raw,
        "text_sha256": anchor["block_sha256"],
        "extraction_version": "fixture-v1",
        "anchors": [anchor, anchor],
    }
    with pytest.raises(jsonschema.ValidationError):
        validate_schema(doc, "normalized_document")


def test_case_status_required(source):
    source["evidence_class"] = "D"
    with pytest.raises(ValueError):
        validate_source(source)


def test_freeze_and_path_safety(tmp_path):
    p = tmp_path / "snapshot.json"
    freeze_json(p, {"a": 1})
    freeze_json(p, {"a": 1})
    with pytest.raises(ValueError):
        freeze_json(p, {"a": 2})
    with pytest.raises(ValueError):
        local_path(tmp_path, "../escape.raw")
    assert fingerprint({"a": 1, "b": 2}) == fingerprint({"b": 2, "a": 1})


def test_acquire_offline_and_tampered_cache(source, tmp_path):
    schema_path = tmp_path / "src/cetra_aml/schemas/phase12.schema.json"
    schema_path.parent.mkdir(parents=True)
    schema_path.write_bytes((ROOT / "src/cetra_aml/schemas/phase12.schema.json").read_bytes())
    with pytest.raises(ValueError, match="offline"):
        acquire(source, root=tmp_path)
    raw = tmp_path / source["raw_path"]
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_bytes(b"fixture raw bytes")
    source.update(raw_sha256=file_sha256(raw), content_length=raw.stat().st_size)
    receipt = raw.with_suffix(".receipt.json")
    receipt.write_text(json.dumps({"source": source}))
    assert acquire(source, root=tmp_path)[1] == "REUSED"
    raw.write_bytes(b"changed")
    with pytest.raises(ValueError, match="checksum"):
        acquire(source, root=tmp_path)


def test_bounded_probe_rejects_challenge_and_bad_formats(source):
    with pytest.raises(ValueError):
        inspect_payload(b"<html><title>Challenge</title></html>", "text/html", source)
    with pytest.raises(ValueError):
        inspect_payload(b"%PDF-fake", "text/html", dict(source, mime_type="application/pdf"))
    with pytest.raises(ValueError):
        inspect_payload(
            b"<!DOCTYPE x><sdnList/>", "application/xml", dict(source, mime_type="application/xml")
        )


def test_unknown_ram_only_for_source_acquisition():
    record = copy.deepcopy(
        read(ROOT / "evaluation_registry/phase12_experiment_records.json")["records"][0]
    )
    schema = read(ROOT / "src/cetra_aml/schemas/experiment_result.schema.json")
    jsonschema.validate(record, schema)
    record["model"] = "REAL_MODEL"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(record, schema)


def test_repository_validator_and_readiness_gate():
    from scripts.validate_phase12 import validate

    validate()
    with pytest.raises(ValueError, match="KB-PATH-4"):
        validate(require_ready=True)


def test_knowledge_tree_is_not_a_predictive_dataset(tmp_path):
    from cetra_aml.data.local import discover_local_datasets, inventory_local_files

    knowledge = tmp_path / "knowledge"
    knowledge.mkdir()
    (knowledge / "official-source.raw").write_text("fixture only")
    report = discover_local_datasets(tmp_path)
    assert report["valid"] is True
    assert report["mappings"] == []
    assert report["infrastructure_folders"] == ["knowledge"]
    assert inventory_local_files(tmp_path) == []
