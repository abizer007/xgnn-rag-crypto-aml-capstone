"""Synthetic/offline corpus regressions; no restricted publication text in fixtures."""

from __future__ import annotations

import copy
import json
import subprocess
from pathlib import Path

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from cetra_aml.knowledge.corpus_quality import validate_rows
from cetra_aml.knowledge.parsing import (
    block,
    normalize,
    parse_html,
    parse_narrative,
    parse_pages,
    parse_structured,
)
from cetra_aml.knowledge.preparation import (
    METADATA,
    duplicate_groups,
    make_document,
    policy,
    schema_validate,
    text_hash,
)
from cetra_aml.knowledge.provenance import ROOT, fingerprint, read


def source() -> dict:
    """Use registry field shape with wholly synthetic identity/content."""
    value = copy.deepcopy(read(ROOT / "knowledge_registry/phase12_v2_sources.json")["sources"][0])
    value.update(source_id="FIXTURE", canonical_title="Synthetic Fixture", raw_sha256="a" * 64)
    return value


def document(blocks: list[dict]) -> dict:
    return make_document(
        {"blocks": blocks, "pages": [], "removed": [], "warnings": []}, source(), policy()
    )


@pytest.mark.parametrize(
    "term", ["AML/CFT", "VA-enabled", "risk-based", "cross-border", "peer-to-peer"]
)
def test_legal_hyphens(term: str) -> None:
    assert normalize(term) == term
    assert normalize(term.replace("-", "-\n")) == term
    assert normalize("allegedly\r\n charged") == "allegedly charged"
    assert normalize("launder\u00ad\ning") == "laundering"


def test_page_layers_and_removal_audit() -> None:
    parsed = parse_pages(
        [f"SECTION ONE\n\n1. Synthetic clause.\n\n© Fixture 2026\n{i}\n" for i in (7, 8, 9)] + [""]
    )
    assert parsed["pages"][0]["pdf_page_index"] == 1
    assert parsed["pages"][0]["printed_page_label"] == "7"
    assert "© Fixture" in parsed["pages"][0]["raw_text"]
    assert "© Fixture" not in parsed["pages"][0]["normalized_text"]
    assert parsed["pages"][-1]["status"] == "NATIVE_TEXT_UNAVAILABLE"
    assert any(b["block_type"] == "NUMBERED_PARAGRAPH" for b in parsed["blocks"])
    assert {r["reason"] for r in parsed["removed"]} == {"REPEATED_FOOTER", "PAGE_NUMBER"}


def test_repeated_substantive_text_not_removed() -> None:
    text = "Institutions must retain their records.\n\nSynthetic content."
    parsed = parse_pages([text] * 3)
    assert sum("Institutions must" in b["text"] for b in parsed["blocks"]) == 3
    assert not parsed["removed"]


def test_native_pdf_fixture(tmp_path: Path) -> None:
    writer = PdfWriter()
    page = writer.add_blank_page(width=612, height=792)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})}
    )
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 12 Tf 50 720 Td (Synthetic native paragraph.) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    writer.add_blank_page(width=612, height=792)
    path = tmp_path / "fixture.pdf"
    writer.write(path)
    result = parse_narrative(path, source())
    assert len(result["pages"]) == 2
    assert "Synthetic native paragraph." in result["pages"][0]["raw_text"]
    assert result["pages"][1]["status"] == "NATIVE_TEXT_UNAVAILABLE"


def test_html_structure_and_boilerplate() -> None:
    parsed = parse_html(
        "<nav>Site links</nav><article><h1>Fixture title</h1><h2>Red flags</h2><p>Allegedly charged.</p><ul><li>One indicator.</li><li>Another indicator.</li></ul><table><tr><th>Key</th></tr><tr><td>Value</td></tr></table><script>evil()</script></article><footer>Contact links</footer>"
    )
    text = " ".join(b["text"] for b in parsed["blocks"])
    assert "Site links" not in text and "evil" not in text and "Contact links" not in text
    assert parsed["html_title"] == "Fixture title"
    assert [b["block_type"] for b in parsed["blocks"]].count("LIST_ITEM") == 2
    table = next(b for b in parsed["blocks"] if b["block_type"] == "TABLE")
    assert table["header_cells"] == ["Key"] and table["row_text"] == ["Key", "Value"]
    assert any(c["content_role"] == "RED_FLAG" for c in document(parsed["blocks"])["chunks"])


def test_html_ambiguous_body_rejected() -> None:
    with pytest.raises(ValueError, match="ambiguous"):
        parse_html(
            '<div class="field--name-body"><p>One</p></div><div class="field--name-body"><p>Two</p></div>'
        )


def test_faq_atomic_and_numbers() -> None:
    parsed = parse_html(
        '<div class="ofac-faq-item"><h3>123. Synthetic question?</h3><p>Answer one.</p><p>Answer two.</p></div><div class="ofac-faq-item"><h3>124. Other?</h3><p>Answer.</p></div>'
    )
    chunks = document(parsed["blocks"])["chunks"]
    assert len(chunks) == 2 and [c["faq_number"] for c in chunks] == ["123", "124"]
    assert "Answer two." in chunks[0]["text"]


@pytest.mark.parametrize("status", ["CHARGED", "CIVIL_FORFEITURE_ALLEGED", "SENTENCED"])
def test_procedural_metadata_preserved(status: str) -> None:
    s = source()
    s.update(authority="DOJ", jurisdiction="US_FEDERAL", procedural_status=status)
    parsed = parse_html(
        "<h2>Case</h2><p>Allegedly charged; no conclusion is asserted.</p>", fragment=True
    )
    doc = make_document(parsed, s, policy())
    assert all(c["metadata"]["procedural_status"] == status for c in doc["chunks"])
    assert all(c["metadata"] == {k: s[k] for k in METADATA} for c in doc["chunks"])
    assert "Allegedly" in doc["chunks"][0]["text"]


def test_doj_saved_envelope(tmp_path: Path) -> None:
    s = source()
    s.update(
        source_id="DOJ_FORCE_2015",
        mime_type="application/json",
        canonical_title="Synthetic sentence",
        publication_date="2015-10-19",
        official_url="https://www.justice.gov/opa/pr/synthetic",
        procedural_status="SENTENCED",
    )
    uid = "f2474d88-eb48-4a7b-8920-73dd0b20a2cb"
    s["recovery"]["api_uuid"] = uid
    row = {
        "title": s["canonical_title"],
        "date": 1445212800,
        "url": s["official_url"],
        "uuid": uid,
        "body": "<p>Synthetic sentenced record only. </p>" * 15,
    }
    path = tmp_path / "envelope.json"
    path.write_text(json.dumps({"metadata": {"responseInfo": {"status": 200}}, "results": [row]}))
    parsed = parse_narrative(path, s)
    assert parsed["api_identity"]["uuid"] == uid
    assert parsed["api_identity"]["canonical_url"] == s["official_url"]
    assert len(parsed["blocks"]) == 15


def test_ofac_structured_snapshot(tmp_path: Path) -> None:
    path = tmp_path / "fixture.xml"
    path.write_text(
        "<sdnList><publshInformation><Publish_Date>09/04/2026</Publish_Date><Record_Count>1</Record_Count></publshInformation><sdnEntry><uid>7</uid><lastName>FICTITIOUS TEST ENTITY</lastName><sdnType>Entity</sdnType><akaList><aka><lastName>Fixture alias</lastName></aka></akaList><idList><id><idType>Digital Currency Address - TEST</idType><idNumber>NOT-A-REAL-WALLET</idNumber></id></idList><remarks>Fixture only</remarks></sdnEntry></sdnList>"
    )
    s = source()
    s.update(
        source_id="OFAC_FIXTURE",
        source_list="TEST_LIST",
        source_kind="STRUCTURED_AUTHORITY_RESOURCE",
    )
    parsed = parse_structured(path, s)
    schema_validate(parsed["records"], "structured_records")
    r = parsed["records"][0]
    assert r["record_id"] == "OFAC_FIXTURE:7" and r["snapshot_timestamp"] == "09/04/2026"
    assert len(r["digital_currency_addresses"]) == 1 and len(r["aliases"]) == 1
    assert "chunks" not in parsed and "text" not in r
    path.write_text(path.read_text().replace("<Record_Count>1", "<Record_Count>2"))
    with pytest.raises(ValueError, match="count"):
        parse_structured(path, s)


def test_xml_entity_rejected(tmp_path: Path) -> None:
    path = tmp_path / "bad.xml"
    path.write_text('<!DOCTYPE x [<!ENTITY external SYSTEM "file:///secret">]><sdnList/>')
    with pytest.raises(ValueError, match="entity"):
        parse_structured(path, source())


def test_chunk_boundaries_sizes_and_repeatability() -> None:
    blocks = [
        block("Recommendation 15", "HEADING", ["Recommendation 15"], 2, "1"),
        block("word " * 500, "NUMBERED_PARAGRAPH", ["Recommendation 15"], 2, "1"),
        block("next " * 500, "PARAGRAPH", ["Recommendation 15"], 3, "2"),
        block("Short complete section.", "PARAGRAPH", ["Other section"], 3, "2"),
        block("cell " * 950, "TABLE", ["Other section"], 4, "3"),
    ]
    doc = document(blocks)
    assert fingerprint(doc) == fingerprint(document(blocks))
    assert doc["chunks"][0]["recommendation_number"] == "15"
    assert doc["chunks"][0]["text"].startswith("Recommendation 15")
    assert doc["chunks"][-1]["size_exception"] == "OVERSIZE_ATOMIC_BLOCK"
    assert all(c["word_count"] <= 900 or c["size_exception"] for c in doc["chunks"])
    assert all(c["overlap_words"] == 0 for c in doc["chunks"])
    assert {b for c in doc["chunks"] for b in c["block_ids"]} == {
        b["block_id"] for b in doc["blocks"]
    }


def test_anchor_content_hash_and_source_invalidation() -> None:
    parsed = parse_pages(["Synthetic native evidence."])
    a = make_document(parsed, source(), policy())
    changed = source()
    changed["raw_sha256"] = "b" * 64
    b = make_document(parsed, changed, policy())
    assert a["blocks"][0]["anchor_id"] != b["blocks"][0]["anchor_id"]
    for unit in a["blocks"]:
        assert text_hash(normalize(unit["raw_text"])) == unit["text_sha256"]
        assert unit["pdf_page_index"] == 1


def test_exact_duplicates_do_not_delete_cross_document_language() -> None:
    rows = [{"source_id": "A", "hash": "same"}, {"source_id": "B", "hash": "same"}]
    assert duplicate_groups(rows, "hash", "source_id") == [["A", "B"]]
    assert len(rows) == 2


def test_duplicate_ids_rejected_before_counts() -> None:
    with pytest.raises(ValueError, match="duplicate chunk IDs"):
        validate_rows([], [{"chunk_id": "a"}, {"chunk_id": "a"}], [], [], [])


def test_restricted_output_ignored() -> None:
    path = "data/knowledge/phase13-normalized-corpus-v1-2026-09-06/FIXTURE.json"
    assert subprocess.run(["git", "check-ignore", "-q", path], cwd=ROOT).returncode == 0


def fixture_manifests() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    s = source()
    doc = make_document(
        parse_pages(["Synthetic first paragraph.\n\nSynthetic second paragraph."]), s, policy()
    )
    local = "data/knowledge/fixture.json"
    anchors = [
        {k: v for k, v in b.items() if k not in {"text", "raw_text"}} | {"local_path": local}
        for b in doc["blocks"]
    ]
    chunks = [
        {k: v for k, v in c.items() if k != "text"} | {"local_path": local} for c in doc["chunks"]
    ]
    documents = [
        {
            "source_id": s["source_id"],
            "source_sha256": s["raw_sha256"],
            "document_id": doc["document_id"],
            "metadata": doc["metadata"],
            "local_path": local,
            "pages": 1,
            "format": "application/pdf",
            "anchors": len(anchors),
            "normalized_blocks": len(anchors),
            "raw_blocks": len(anchors),
            "chunks": len(chunks),
            "words": sum(c["word_count"] for c in chunks),
            "native_text_pages": 1,
            "empty_pages": 0,
            "normalized_sha256": doc["normalized_sha256"],
        }
    ]
    return documents, chunks, anchors, [s]


@pytest.mark.parametrize(
    "mutation",
    [
        "metadata",
        "checksum",
        "missing_anchor",
        "duplicate_anchor",
        "page",
        "section",
        "size",
        "block_id",
    ],
)
def test_lineage_validator_tampering(mutation: str) -> None:
    docs, chunks, anchors, sources = fixture_manifests()
    assert validate_rows(docs, chunks, anchors, [], sources)["normalized_block_coverage"] == 1
    if mutation == "metadata":
        chunks[0]["metadata"] = dict(chunks[0]["metadata"], jurisdiction="INVENTED")
    elif mutation == "checksum":
        anchors[0]["source_sha256"] = "b" * 64
    elif mutation == "missing_anchor":
        anchors.pop()
    elif mutation == "duplicate_anchor":
        anchors.append(anchors[0])
    elif mutation == "page":
        chunks[0]["pdf_pages"] = []
    elif mutation == "section":
        chunks[0]["section_path"] = ["unrelated"]
    elif mutation == "size":
        chunks[0]["word_count"] = 999
    else:
        chunks[0]["block_ids"] = ["invented"]
    with pytest.raises(ValueError):
        validate_rows(docs, chunks, anchors, [], sources)


def test_preflight_missing_raw_stops_without_writes(tmp_path: Path) -> None:
    from cetra_aml.knowledge.preparation import build

    directory = tmp_path / "knowledge_registry"
    directory.mkdir()
    for name in ("phase12_v2_sources.json", "phase12_v2_snapshot.json"):
        (directory / name).write_bytes((ROOT / "knowledge_registry" / name).read_bytes())
    with pytest.raises(ValueError, match="STOP raw source"):
        build(tmp_path, created_at="2026-09-06T00:00:00Z")
    assert not (tmp_path / "data").exists()


def test_local_anchor_resolution_rejects_raw_tamper(tmp_path: Path) -> None:
    from cetra_aml.knowledge.preparation import resolve_anchor
    from cetra_aml.knowledge.provenance import file_sha256, freeze_json

    raw = tmp_path / "data/knowledge/fixture.raw"
    raw.parent.mkdir(parents=True)
    raw.write_bytes(b"Synthetic exact source")
    s = source()
    s.update(raw_path="data/knowledge/fixture.raw", raw_sha256=file_sha256(raw))
    doc = make_document(parse_pages([raw.read_text()]), s, policy())
    local = "data/knowledge/fixture.json"
    freeze_json(tmp_path / local, {"payload": doc})
    anchors = [
        {k: v for k, v in b.items() if k not in {"text", "raw_text"}} | {"local_path": local}
        for b in doc["blocks"]
    ]
    freeze_json(tmp_path / "knowledge_registry/phase13_anchors.json", {"records": anchors})
    freeze_json(
        tmp_path / "knowledge_registry/phase13_documents.json",
        {"records": [{"source_id": s["source_id"], "local_sha256": file_sha256(tmp_path / local)}]},
    )
    freeze_json(tmp_path / "knowledge_registry/phase12_v2_sources.json", {"sources": [s]})
    assert resolve_anchor(anchors[0]["anchor_id"], tmp_path)["text"] == "Synthetic exact source"
    raw.write_bytes(b"changed")
    with pytest.raises(ValueError, match="lineage"):
        resolve_anchor(anchors[0]["anchor_id"], tmp_path)


def test_native_gap_assessment_does_not_rewrite_snapshot(tmp_path: Path) -> None:
    from cetra_aml.knowledge.corpus_quality import assess_native_gaps

    schema_path = tmp_path / "src/cetra_aml/schemas/phase13.schema.json"
    schema_path.parent.mkdir(parents=True)
    schema_path.write_bytes((ROOT / "src/cetra_aml/schemas/phase13.schema.json").read_bytes())
    audit = read(ROOT / "knowledge_registry/phase13_page_assessment.json")
    snapshot = {
        "snapshot_id": audit["snapshot_id"],
        "quality_status": "SOURCE_PARSE_BLOCKED",
        "corpus_path": "CORPUS-PATH-3",
        "quality": {"empty_pages": 3},
    }
    docs = [
        {
            "source_id": audit["records"][0]["source_id"],
            "source_sha256": audit["records"][0]["source_sha256"],
            "pages": 28,
            "empty_pages": 3,
        }
    ]
    before = fingerprint(snapshot)
    assert (
        assess_native_gaps(snapshot, docs, tmp_path, real_local=False)[0] == "SOURCE_PARSE_BLOCKED"
    )
    path = tmp_path / "knowledge_registry/phase13_page_assessment.json"
    path.parent.mkdir()
    path.write_text(json.dumps(audit))
    assert (
        assess_native_gaps(snapshot, docs, tmp_path, real_local=False)[0]
        == "READY_WITH_LIMITED_STRUCTURE"
    )
    assert fingerprint(snapshot) == before
    audit["records"][0]["source_sha256"] = "b" * 64
    path.write_text(json.dumps(audit))
    with pytest.raises(ValueError, match="lineage"):
        assess_native_gaps(snapshot, docs, tmp_path, real_local=False)


def test_model_free_import_boundary() -> None:
    code = "import sys; from cetra_aml.knowledge.preparation import policy; policy(); assert not any(m in sys.modules for m in ['torch','sentence_transformers','faiss','chromadb','openai','rank_bm25'])"
    import sys

    assert subprocess.run([sys.executable, "-c", code], cwd=ROOT).returncode == 0


def test_acceptance_registry_schemas() -> None:
    import runpy

    import jsonschema
    import yaml

    runpy.run_path(str(ROOT / "scripts/validate_phase13.py"))["validate_acceptance"]()
    schema = read(ROOT / "src/cetra_aml/schemas/phase13_acceptance.schema.json")
    schema["$ref"] = "#/$defs/claims"
    claims = yaml.safe_load((ROOT / "evaluation_registry/research_claims_phase13.yaml").read_text())
    claims["claims"][0]["status"] = "RETRIEVAL_ACCURACY_PROVEN"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.Draft202012Validator(schema).validate(claims)
