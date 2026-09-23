"""Mechanical source, chunk, query, and citation lineage; no semantic judging."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .contracts import read, safe_path, sha


def check_citation(
    citation: dict[str, Any],
    sources: dict[str, Any],
    chunks: dict[str, Any],
    anchors: dict[str, Any],
) -> list[str]:
    """Fail closed on missing sources, mismatched lineage, pages or fixture promotion."""
    errors = []
    source = sources.get(str(citation.get("source_id")))
    chunk = chunks.get(str(citation.get("chunk_id")))
    if source is None or chunk is None:
        return ["missing citation source or chunk"]
    if (
        citation.get("source_sha256") != chunk["source_sha256"]
        or chunk["source_id"] != citation["source_id"]
    ):
        errors.append("citation source/hash mismatch")
    for anchor_id in citation.get("anchor_ids", []):
        anchor = anchors.get(anchor_id)
        if anchor is None or anchor_id not in chunk["anchor_ids"]:
            errors.append("invalid citation anchor")
        elif anchor["source_id"] != citation["source_id"] or (
            anchor["pdf_page_index"] not in chunk["pdf_pages"]
            and not (anchor["pdf_page_index"] is None and not chunk["pdf_pages"])
        ):
            errors.append("invalid citation page/source")
    if citation.get("evidence_class") == "FIXTURE_ONLY" and citation.get("presented_as_real"):
        errors.append("fixture report presented as real")
    return errors


def audit(root: Path) -> dict[str, Any]:
    """Audit all saved Phase13/15 lineage without retrieval or partial human labels."""
    errors = []
    sources = {
        s["source_id"]: s
        for s in read(root, "knowledge_registry/phase12_v2_sources.json")["sources"]
    }
    documents = {
        d["source_id"]: d
        for d in read(root, "knowledge_registry/phase13_documents.json")["records"]
    }
    chunks = {
        c["chunk_id"]: c for c in read(root, "knowledge_registry/phase13_chunks.json")["records"]
    }
    anchors = {
        a["anchor_id"]: a for a in read(root, "knowledge_registry/phase13_anchors.json")["records"]
    }
    source_checks = []
    for sid, source in sources.items():
        target = safe_path(root, source["raw_path"])
        expected = source.get("sha256", source.get("raw_sha256"))
        actual = sha(target) if target.exists() else None
        source_checks.append(
            {
                "source_id": sid,
                "expected": expected,
                "actual": actual,
                "metadata": {
                    k: source.get(k, "UNKNOWN")
                    for k in (
                        "jurisdiction",
                        "publication_date",
                        "procedural_status",
                        "currentness",
                        "source_kind",
                    )
                },
            }
        )
        if actual is not None and expected is not None and actual != expected:
            errors.append(f"source hash mismatch: {sid}")
    for cid, chunk in chunks.items():
        if chunk["source_id"] not in documents:
            errors.append(f"orphan chunk: {cid}")
            continue
        document = documents[chunk["source_id"]]
        if chunk["source_sha256"] != document["source_sha256"]:
            errors.append(f"chunk/document hash mismatch: {cid}")
        if any(p < 1 or p > document["pages"] for p in chunk["pdf_pages"]):
            errors.append(f"chunk page outside document: {cid}")
        errors.extend(check_citation(chunk, sources, chunks, anchors))
    queries = {
        q["query_id"]: q for q in read(root, "knowledge_registry/phase15_queries.json")["payload"]
    }
    results = read(root, "evaluation_registry/phase15_retrieval_results.json")["payload"]["records"]
    routes = read(root, "knowledge_registry/phase15_retrieval_routes.json")["payload"]["source_ids"]
    hits = 0
    for record in results:
        query = queries.get(record["query_id"])
        result = record["result"]
        if (
            query is None
            or hashlib.sha256(
                json.dumps(query["text"], ensure_ascii=False, separators=(",", ":")).encode()
            ).hexdigest()
            != query["text_hash"]
            or result["query_text_hash"] != query["text_hash"]
        ):
            errors.append(f"query identity mismatch: {record['query_id']}")
        for hit in result.get("hits", []):
            hits += 1
            if record["route"] not in routes or hit["source_id"] not in routes[record["route"]]:
                errors.append("retrieval route/source identity mismatch")
            errors.extend(check_citation(hit, sources, chunks, anchors))
    return {
        "schema_version": "1.0.0",
        "audit_kind": "INDEPENDENT_CODEPATH_AUDIT",
        "status": "FAIL"
        if errors
        else "STRUCTURAL_GROUNDING_AND_CITATION_LINEAGE_AUDITED_SEMANTIC_QUALITY_BLOCKED",
        "source_count": len(sources),
        "document_count": len(documents),
        "pages": sum(d["pages"] for d in documents.values()),
        "chunks": len(chunks),
        "anchors": len(anchors),
        "query_count": len(queries),
        "saved_result_count": len(results),
        "citation_hits_checked": hits,
        "source_checks": source_checks,
        "semantic_entailment": "UNAVAILABLE",
        "human_qrels": "INCOMPLETE_NOT_ACCESSED",
        "real_report_metrics": None,
        "fixture_status": "FIXTURE_ONLY",
        "critical_findings": errors,
        "limitations": [
            "Mechanical citation resolution does not establish relevance or semantic support",
            "Zero real generated reports; no real precision, recall, hallucination or grounding rate",
            "Jurisdiction, publication date and currentness remain frozen source metadata, including UNKNOWN values",
        ],
    }
