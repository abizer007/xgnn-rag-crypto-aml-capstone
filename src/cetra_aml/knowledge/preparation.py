"""Deterministic citation units, frozen local artifacts and metadata-only manifests."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from pathlib import Path
from statistics import mean, median
from typing import Any

import jsonschema  # type: ignore[import-untyped]
import yaml

from cetra_aml.knowledge.parsing import normalize, parse_narrative, parse_structured
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    local_path,
    read,
    require,
)

SNAPSHOT = "phase13-normalized-corpus-v1-2026-09-06"
PARENT = "phase12-corpus-v2-2026-09-06"
PARENT_HASH = "6ef2e7f66749a308e67398997daab579039021df8539c106923c6b181eb6cec1"
POLICY = "knowledge_registry/phase13_chunking_policy.yaml"
MANIFEST = "knowledge_registry/phase13_normalized_snapshot.json"
METADATA = (
    "authority",
    "authority_type",
    "jurisdiction",
    "source_kind",
    "publication_date",
    "retrieved_at",
    "snapshot_date",
    "currentness",
    "freshness_class",
    "procedural_status",
    "document_version",
    "topic_tags",
    "supersedes",
    "superseded_by",
    "requires_companion_source",
    "raw_file_commit_allowed",
    "normalized_text_commit_allowed",
    "official_url",
    "canonical_title",
)


def text_hash(text: str) -> str:
    """Hash exact UTF-8 evidence text, independently of JSON formatting."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def policy(root: Path = ROOT) -> dict[str, Any]:
    """Load the preregistered deterministic preprocessing policy."""
    value: dict[str, Any] = yaml.safe_load((root / POLICY).read_text(encoding="utf-8"))
    require(value["hard_max"] == 900 and value["overlap_words"] == 0, "unsupported policy")
    return value


def parser_fingerprint(root: Path = ROOT) -> str:
    """Bind parser code, dependency version and policy to every cached source."""
    import pypdf

    return fingerprint(
        {
            "implementation": {
                name: file_sha256(root / "src/cetra_aml/knowledge" / name)
                for name in ("parsing.py", "preparation.py")
            },
            "pypdf": pypdf.__version__,
            "policy": policy(root),
            "version": "1.0.0",
        }
    )


def make_document(
    parsed: dict[str, Any],
    source: dict[str, Any],
    config: dict[str, Any],
    snapshot_id: str = SNAPSHOT,
) -> dict[str, Any]:
    """Assign stable block/anchor IDs and combine adjacent section-local atomic blocks."""
    sid = source["source_id"]
    document_id = f"{snapshot_id}:{sid}:{source['raw_sha256'][:16]}"
    metadata = {key: source[key] for key in METADATA}
    blocks = []
    for order, original in enumerate(parsed["blocks"]):
        item = dict(original)
        item.update(
            schema_version="1.0.0",
            document_id=document_id,
            source_id=sid,
            source_sha256=source["raw_sha256"],
            normalized_snapshot_id=snapshot_id,
            block_order=order,
            text_sha256=text_hash(item["text"]),
            metadata=metadata,
        )
        item["block_id"] = f"{document_id}:b{order:06d}"
        page = item["pdf_page_index"]
        item["anchor_id"] = (
            f"{document_id}:p{page if page is not None else 'html'}:b{order:06d}:{item['text_sha256'][:16]}"
        )
        blocks.append(item)
    require(bool(blocks), f"no substantive blocks: {sid}")
    groups: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []
    for item in blocks:
        size = len(item["text"].split())
        current_size = sum(len(b["text"].split()) for b in current)
        boundary = current and current[-1]["section_path"] != item["section_path"]
        atomic = item["block_type"] in {"FAQ_QA", "TABLE"}
        if current and (
            boundary
            or atomic
            or current_size + size > config["hard_max"]
            or (current_size >= config["soft_target"] and current[-1]["block_type"] != "HEADING")
        ):
            groups.append(current)
            current = []
        current.append(item)
        if atomic or size > config["hard_max"]:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    chunks = []
    continuations: Counter[str] = Counter()
    for index, group in enumerate(groups):
        text = "\n\n".join(b["text"] for b in group)
        section = group[0]["section_path"]
        key = fingerprint(section)
        continuations[key] += 1
        pages = sorted({b["pdf_page_index"] for b in group if b["pdf_page_index"] is not None})
        words = len(text.split())
        recommendation = re.search(r"(?:RECOMMENDATION)\s+(\d+)", " ".join(section), re.I)
        paragraph_numbers = [
            int(m[1])
            for b in group
            if b["block_type"] == "NUMBERED_PARAGRAPH" and (m := re.match(r"^(\d+)[.)]", b["text"]))
        ]
        item = {
            "schema_version": "1.0.0",
            "chunk_id": f"{document_id}:chunk:{index:05d}:{text_hash(text)[:16]}",
            "document_id": document_id,
            "source_id": sid,
            "source_sha256": source["raw_sha256"],
            "normalized_snapshot_id": snapshot_id,
            "text": text,
            "text_sha256": text_hash(text),
            "block_ids": [b["block_id"] for b in group],
            "anchor_ids": [b["anchor_id"] for b in group],
            "word_count": words,
            "character_count": len(text),
            "section_path": section,
            "pdf_pages": pages,
            "first_pdf_page": pages[0] if pages else None,
            "last_pdf_page": pages[-1] if pages else None,
            "first_printed_page": group[0]["printed_page_label"],
            "last_printed_page": group[-1]["printed_page_label"],
            "continuation_index": continuations[key] - 1,
            "overlap_source_block_id": None,
            "overlap_words": 0,
            "metadata": metadata,
            "metadata_sha256": fingerprint(metadata),
            "recommendation_number": recommendation[1] if recommendation else None,
            "paragraph_range": [min(paragraph_numbers), max(paragraph_numbers)]
            if paragraph_numbers
            else None,
            "faq_number": group[0].get("faq_number"),
            "content_role": "RED_FLAG"
            if any(re.search(r"red[ -]flags?", h, re.I) for h in section)
            else "SOURCE_EVIDENCE",
            "size_exception": "OVERSIZE_ATOMIC_BLOCK"
            if words > config["hard_max"]
            else "SHORT_SECTION"
            if words < config["minimum"]
            else None,
        }
        require(words <= config["hard_max"] or len(group) == 1, "non-atomic oversized chunk")
        chunks.append(item)
    return {
        "schema_version": "1.0.0",
        "document_id": document_id,
        "source_id": sid,
        "source_sha256": source["raw_sha256"],
        "metadata": metadata,
        "pages": parsed["pages"],
        "raw_blocks": [{k: v for k, v in b.items() if k != "text"} for b in blocks],
        "blocks": blocks,
        "chunks": chunks,
        "removed": parsed["removed"],
        "warnings": parsed["warnings"],
        "api_identity": parsed.get("api_identity"),
        "normalized_sha256": text_hash("\n\n".join(b["text"] for b in blocks)),
    }


def duplicate_groups(rows: list[dict[str, Any]], hash_key: str, id_key: str) -> list[list[str]]:
    """Report exact duplicates without deleting repeated language across publications."""
    groups: dict[str, list[str]] = {}
    for row in rows:
        groups.setdefault(row[hash_key], []).append(row[id_key])
    return [ids for ids in groups.values() if len(ids) > 1]


def summarize(
    documents: list[dict[str, Any]],
    chunks: list[dict[str, Any]],
    anchors: list[dict[str, Any]],
    structured: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compute deterministic quality metrics from manifests, never hand-enter outcomes."""
    counts = sorted(c["word_count"] for c in chunks)
    chunk_anchors = {a for c in chunks for a in c["anchor_ids"]}
    anchor_ids = {a["anchor_id"] for a in anchors}
    pdf = [
        c
        for c in chunks
        if c["source_id"] in {d["source_id"] for d in documents if d["format"] == "application/pdf"}
    ]

    def pct(n: int, total: int) -> float | None:
        return 100 * n / total if total else None

    return {
        "narrative_sources_expected": 16,
        "narrative_sources_parsed": len(documents),
        "structured_sources_expected": 2,
        "structured_sources_parsed": len(structured),
        "source_parse_success_rate": (len(documents) + len(structured)) / 18,
        "pages_processed": sum(d["pages"] for d in documents),
        "native_text_pages": sum(d["native_text_pages"] for d in documents),
        "empty_pages": sum(d["empty_pages"] for d in documents),
        "ocr_pages": 0,
        "raw_blocks": len(anchors),
        "normalized_blocks": len(anchors),
        "chunks": len(chunks),
        "anchors": len(anchors),
        "mean_chunk_words": mean(counts) if counts else None,
        "median_chunk_words": median(counts) if counts else None,
        "p5_chunk_words": counts[int((len(counts) - 1) * 0.05)] if counts else None,
        "p95_chunk_words": counts[int((len(counts) - 1) * 0.95)] if counts else None,
        "min_chunk_words": min(counts) if counts else None,
        "max_chunk_words": max(counts) if counts else None,
        "hard_max_violations": sum(
            c["word_count"] > 900 and c["size_exception"] != "OVERSIZE_ATOMIC_BLOCK" for c in chunks
        ),
        "oversize_atomic_blocks": sum(
            c["size_exception"] == "OVERSIZE_ATOMIC_BLOCK" for c in chunks
        ),
        "orphan_chunks": sum(
            not c["anchor_ids"] or not set(c["anchor_ids"]) <= anchor_ids for c in chunks
        ),
        "orphan_anchors": len(anchor_ids - chunk_anchors),
        "duplicate_chunk_ids": len(chunks) - len({c["chunk_id"] for c in chunks}),
        "duplicate_anchor_ids": len(anchors) - len(anchor_ids),
        "raw_duplicate_documents": duplicate_groups(documents, "source_sha256", "source_id"),
        "exact_duplicate_normalized_documents": duplicate_groups(
            documents, "normalized_sha256", "source_id"
        ),
        "exact_duplicate_chunks": duplicate_groups(chunks, "text_sha256", "chunk_id"),
        "chunks_missing_source_checksum": sum(not c["source_sha256"] for c in chunks),
        "chunks_missing_authority": sum(not c["metadata"]["authority"] for c in chunks),
        "chunks_missing_jurisdiction": sum(not c["metadata"]["jurisdiction"] for c in chunks),
        "doj_chunks_missing_procedural_status": sum(
            c["metadata"]["authority"] == "DOJ"
            and c["metadata"]["procedural_status"] in {None, "UNKNOWN", "NOT_APPLICABLE"}
            for c in chunks
        ),
        "pdf_chunks_missing_page": sum(not c["pdf_pages"] for c in pdf),
        "structured_records_missing_timestamp": sum(
            s["records_missing_timestamp"] for s in structured
        ),
        "chunk_anchor_coverage_percent": pct(
            sum(bool(c["anchor_ids"]) for c in chunks), len(chunks)
        ),
        "pdf_page_coverage_percent": pct(sum(bool(c["pdf_pages"]) for c in pdf), len(pdf)),
        "section_coverage_percent": pct(sum(bool(c["section_path"]) for c in chunks), len(chunks)),
        "publication_date_coverage_percent": pct(
            sum(c["metadata"]["publication_date"] != "UNKNOWN" for c in chunks), len(chunks)
        ),
        "normalized_block_coverage": len(anchor_ids & chunk_anchors) / len(anchor_ids)
        if anchor_ids
        else 0,
        "total_overlap_words": sum(c["overlap_words"] for c in chunks),
    }


def schema_validate(value: Any, definition: str, root: Path = ROOT) -> None:
    """Check versioned Phase 13 artifact schemas."""
    schema = read(root / "src/cetra_aml/schemas/phase13.schema.json")
    schema["$ref"] = "#/$defs/" + definition
    jsonschema.Draft202012Validator(schema).validate(value)


def build(root: Path = ROOT, *, created_at: str) -> dict[str, Any]:
    """Prepare exactly the frozen local sources; fail before writes on raw hash mismatch."""
    sources = read(root / "knowledge_registry/phase12_v2_sources.json")["sources"]
    parent = read(root / "knowledge_registry/phase12_v2_snapshot.json")
    require(
        parent["fingerprint"] == PARENT_HASH and parent["snapshot_id"] == PARENT, "wrong parent"
    )
    require(
        file_sha256(root / "knowledge_registry/phase12_v2_sources.json")
        == parent["registry_sha256"],
        "parent registry changed",
    )
    require(len(sources) == 18, "source expansion")
    for source in sources:
        path = local_path(root, source["raw_path"])
        require(
            path.is_file() and file_sha256(path) == source["raw_sha256"],
            "STOP raw source missing/hash mismatch: " + source["source_id"],
        )
        require(not source["normalized_text_commit_allowed"], "rights policy changed")
    config = policy(root)
    parser_hash = parser_fingerprint(root)
    documents = []
    chunks = []
    anchors = []
    structured = []
    reused = 0
    for source in sources:
        sid = source["source_id"]
        relative = f"data/knowledge/{SNAPSHOT}/{sid}.json"
        cache = local_path(root, relative)
        key = fingerprint({"raw": source["raw_sha256"], "parser": parser_hash, "source": source})
        if cache.exists():
            envelope = read(cache)
            require(envelope["cache_key"] == key, "cache config changed; create new snapshot")
            require(fingerprint(envelope["payload"]) == envelope["payload_sha256"], "corrupt cache")
            payload = envelope["payload"]
            reused += 1
        else:
            raw_path = local_path(root, source["raw_path"])
            try:
                payload = (
                    parse_structured(raw_path, source)
                    if source["source_kind"] == "STRUCTURED_AUTHORITY_RESOURCE"
                    else make_document(parse_narrative(raw_path, source), source, config)
                )
            except Exception as exc:
                failure = {
                    "source_id": sid,
                    "format": source["mime_type"],
                    "stage": "PARSING",
                    "exception_category": type(exc).__name__,
                    "source_sha256": source["raw_sha256"],
                    "location": None,
                    "status": "PARSE_BLOCKED",
                }
                freeze_json(
                    local_path(root, f"data/knowledge/{SNAPSHOT}/{sid}.failure.json"), failure
                )
                raise
            freeze_json(
                cache,
                {"cache_key": key, "payload_sha256": fingerprint(payload), "payload": payload},
            )
        if source["source_kind"] == "STRUCTURED_AUTHORITY_RESOURCE":
            records = payload["records"]
            schema_validate(records, "structured_records", root)
            structured.append(
                {
                    "schema_version": "1.0.0",
                    "source_id": sid,
                    "source_sha256": source["raw_sha256"],
                    "source_snapshot": PARENT,
                    "format": source["mime_type"],
                    "record_count": len(records),
                    "declared_record_count": source["integrity_facts"]["entry_count"],
                    "snapshot_timestamp": payload["snapshot_timestamp"],
                    "records_missing_timestamp": sum(not r["snapshot_timestamp"] for r in records),
                    "field_coverage": {
                        k: sum(bool(r[k]) for r in records)
                        for k in (
                            "entity_type",
                            "primary_name",
                            "aliases",
                            "programs",
                            "addresses",
                            "identifiers",
                            "digital_currency_addresses",
                            "remarks",
                        )
                    },
                    "normalized_sha256": fingerprint(records),
                    "local_path": relative,
                    "local_sha256": file_sha256(cache),
                    "status": "STRUCTURED_SOURCE",
                }
            )
            continue
        manifest = {
            "schema_version": "1.0.0",
            "source_id": sid,
            "document_id": payload["document_id"],
            "source_sha256": source["raw_sha256"],
            "normalized_sha256": payload["normalized_sha256"],
            "format": source["mime_type"],
            "authority": source["authority"],
            "metadata": payload["metadata"],
            "parser_fingerprint": parser_hash,
            "pages": len(payload["pages"]),
            "native_text_pages": sum(p["status"] == "NATIVE_TEXT" for p in payload["pages"]),
            "empty_pages": sum(p["status"] != "NATIVE_TEXT" for p in payload["pages"]),
            "raw_blocks": len(payload["raw_blocks"]),
            "normalized_blocks": len(payload["blocks"]),
            "chunks": len(payload["chunks"]),
            "anchors": len(payload["blocks"]),
            "words": sum(len(b["text"].split()) for b in payload["blocks"]),
            "mean_chunk_words": mean(c["word_count"] for c in payload["chunks"]),
            "removed_elements": dict(Counter(r["reason"] for r in payload["removed"])),
            "quality_flags": payload["warnings"]
            + (
                ["NATIVE_TEXT_LIMITED"]
                if any(p["status"] != "NATIVE_TEXT" for p in payload["pages"])
                else []
            ),
            "local_path": relative,
            "local_sha256": file_sha256(cache),
        }
        documents.append(manifest)
        for c in payload["chunks"]:
            chunks.append({k: v for k, v in c.items() if k != "text"} | {"local_path": relative})
        for b in payload["blocks"]:
            anchors.append(
                {
                    k: v
                    for k, v in b.items()
                    if k not in {"raw_text", "text", "header_cells", "row_text"}
                }
                | {"local_path": relative}
            )
        sample_indices = sorted({0, len(payload["chunks"]) // 2, len(payload["chunks"]) - 1})
        freeze_json(
            local_path(root, f"data/knowledge/{SNAPSHOT}/review/{sid}.json"),
            {
                "human_review_status": "PENDING_VERIFICATION",
                "chunks": [payload["chunks"][i] for i in sample_indices],
            },
        )
        print(
            f"{sid}: {manifest['pages']} pages, {manifest['normalized_blocks']} blocks, {manifest['chunks']} chunks",
            flush=True,
        )
    quality = summarize(documents, chunks, anchors, structured)
    paths = {}
    for name, rows in (
        ("documents", documents),
        ("chunks", chunks),
        ("anchors", anchors),
        ("structured_authority", structured),
    ):
        value = {"schema_version": "1.0.0", "snapshot_id": SNAPSHOT, "records": rows}
        schema_validate(value, name, root)
        relative = f"knowledge_registry/phase13_{name}.json"
        freeze_json(root / relative, value)
        paths[relative] = file_sha256(root / relative)
    limited_native = any(d["empty_pages"] for d in documents)
    snapshot = {
        "schema_version": "1.0.0",
        "snapshot_id": SNAPSHOT,
        "parent_source_snapshot": PARENT,
        "parent_fingerprint": PARENT_HASH,
        "parser_fingerprint": parser_hash,
        "normalization_fingerprint": fingerprint(config["normalization"]),
        "chunking_fingerprint": fingerprint(config),
        "source_count": len(sources),
        "document_count": len(documents),
        "structured_resource_count": len(structured),
        "chunk_count": len(chunks),
        "anchor_count": len(anchors),
        "manifests": paths,
        "quality": quality,
        "quality_status": "SOURCE_PARSE_BLOCKED"
        if limited_native
        else "READY_WITH_LIMITED_STRUCTURE",
        "corpus_path": "CORPUS-PATH-3" if limited_native else "CORPUS-PATH-2",
        "created_at": created_at,
        "human_review_status": "PENDING_VERIFICATION",
        "rights": "LOCAL_RESEARCH_ONLY_FULL_TEXT_IGNORED",
    }
    if (root / MANIFEST).exists():
        snapshot["created_at"] = read(root / MANIFEST)["created_at"]
    snapshot["fingerprint"] = fingerprint(snapshot)
    schema_validate(snapshot, "snapshot", root)
    freeze_json(root / MANIFEST, snapshot)
    return {"snapshot": snapshot, "sources_parsed": len(sources) - reused, "sources_reused": reused}


def resolve_anchor(anchor_id: str, root: Path = ROOT) -> dict[str, Any]:
    """Resolve an anchor to exact local normalized/raw evidence and checked source bytes."""
    manifests = read(root / "knowledge_registry/phase13_anchors.json")["records"]
    matches = [a for a in manifests if a["anchor_id"] == anchor_id]
    require(len(matches) == 1, "anchor missing or ambiguous")
    anchor = matches[0]
    sources = read(root / "knowledge_registry/phase12_v2_sources.json")["sources"]
    source = next(s for s in sources if s["source_id"] == anchor["source_id"])
    require(
        file_sha256(local_path(root, source["raw_path"])) == anchor["source_sha256"],
        "raw source lineage changed",
    )
    doc = next(
        d
        for d in read(root / "knowledge_registry/phase13_documents.json")["records"]
        if d["source_id"] == anchor["source_id"]
    )
    path = local_path(root, anchor["local_path"])
    require(file_sha256(path) == doc["local_sha256"], "local document checksum changed")
    payload = read(path)["payload"]
    found = [b for b in payload["blocks"] if b["anchor_id"] == anchor_id]
    require(
        len(found) == 1 and text_hash(found[0]["text"]) == anchor["text_sha256"],
        "anchor text changed",
    )
    require(
        normalize(found[0]["raw_text"]) == found[0]["text"], "raw/normalized transform mismatch"
    )
    resolved: dict[str, Any] = found[0]
    return resolved
