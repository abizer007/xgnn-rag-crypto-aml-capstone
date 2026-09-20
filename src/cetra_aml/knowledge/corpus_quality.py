"""Offline manifest integrity and exhaustive local evidence lineage validation."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import yaml

from cetra_aml.knowledge.parsing import normalize
from cetra_aml.knowledge.preparation import (
    MANIFEST,
    METADATA,
    PARENT,
    PARENT_HASH,
    SNAPSHOT,
    parser_fingerprint,
    policy,
    schema_validate,
    summarize,
    text_hash,
)
from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, local_path, read, require


def assess_native_gaps(
    snapshot: dict[str, Any], documents: list[dict[str, Any]], root: Path, *, real_local: bool
) -> tuple[str, str, set[str]]:
    """Apply checked non-substantive page dispositions without mutating text snapshots."""
    path = root / "knowledge_registry/phase13_page_assessment.json"
    if not path.exists():
        return snapshot["quality_status"], snapshot["corpus_path"], set()
    audit = read(path)
    schema_validate(audit, "page_assessment", root)
    require(audit["snapshot_id"] == snapshot["snapshot_id"], "page assessment snapshot mismatch")
    docs = {d["source_id"]: d for d in documents}
    entries = audit["records"]
    locations = {(a["source_id"], a["pdf_page_index"]) for a in entries}
    require(len(locations) == len(entries), "duplicate page disposition")
    require(len(entries) == snapshot["quality"]["empty_pages"], "incomplete native-gap assessment")
    renders = set()
    for a in entries:
        require(a["source_id"] in docs, "unknown assessed source")
        d = docs[a["source_id"]]
        require(a["source_sha256"] == d["source_sha256"], "page assessment lineage mismatch")
        require(1 <= a["pdf_page_index"] <= d["pages"], "assessed page out of bounds")
        require(
            sum(row["source_id"] == a["source_id"] for row in entries) == d["empty_pages"],
            "source gap assessment mismatch",
        )
        renders.add(a["render_path"])
        if real_local:
            require(
                file_sha256(local_path(root, a["render_path"])) == a["render_sha256"],
                "assessed page render changed",
            )
            page = read(local_path(root, d["local_path"]))["payload"]["pages"][
                a["pdf_page_index"] - 1
            ]
            require(
                page["status"] == "NATIVE_TEXT_UNAVAILABLE" and not normalize(page["raw_text"]),
                "assessment applied to native text",
            )
    return "READY_WITH_LIMITED_STRUCTURE", "CORPUS-PATH-2", renders


def validate_rows(
    documents: list[dict[str, Any]],
    chunks: list[dict[str, Any]],
    anchors: list[dict[str, Any]],
    structured: list[dict[str, Any]],
    sources: list[dict[str, Any]],
) -> dict[str, Any]:
    """Reject malformed IDs, metadata drift, dropped evidence and cross-source anchors."""
    source_map = {s["source_id"]: s for s in sources}
    expected_narrative = {
        s["source_id"] for s in sources if s["source_kind"] == "NARRATIVE_DOCUMENT"
    }
    expected_structured = set(source_map) - expected_narrative
    require(
        {d["source_id"] for d in documents} == expected_narrative
        and len(documents) == len(expected_narrative),
        "narrative source mismatch",
    )
    require(
        {s["source_id"] for s in structured} == expected_structured
        and len(structured) == len(expected_structured),
        "structured source mismatch",
    )
    anchor_map = {a["anchor_id"]: a for a in anchors}
    require(len(anchor_map) == len(anchors), "duplicate anchor IDs")
    require(len({c["chunk_id"] for c in chunks}) == len(chunks), "duplicate chunk IDs")
    require(len({a["block_id"] for a in anchors}) == len(anchors), "duplicate block IDs")
    doc_map = {d["source_id"]: d for d in documents}
    for item in documents + anchors + chunks:
        source = source_map[item["source_id"]]
        require(source["source_id"] in expected_narrative, "structured resource in narrative")
        require(item["source_sha256"] == source["raw_sha256"], "checksum lineage mismatch")
        require(
            item["metadata"] == {k: source[k] for k in METADATA},
            "source metadata inheritance mismatch",
        )
        require(
            not item["metadata"]["normalized_text_commit_allowed"],
            "restricted text rights mismatch",
        )
        require(
            item["document_id"] == doc_map[item["source_id"]]["document_id"],
            "document identity mismatch",
        )
        require(
            item["local_path"] == doc_map[item["source_id"]]["local_path"],
            "local content pointer mismatch",
        )
    for a in anchors:
        expected = f"{a['document_id']}:p{a['pdf_page_index'] if a['pdf_page_index'] is not None else 'html'}:b{a['block_order']:06d}:{a['text_sha256'][:16]}"
        require(a["anchor_id"] == expected, "anchor ID mismatch")
        require(a["block_id"] == f"{a['document_id']}:b{a['block_order']:06d}", "block ID mismatch")
        require(a["normalized_snapshot_id"] == SNAPSHOT, "anchor snapshot mismatch")
        if source_map[a["source_id"]]["mime_type"] == "application/pdf":
            require(
                isinstance(a["pdf_page_index"], int)
                and 1 <= a["pdf_page_index"] <= doc_map[a["source_id"]]["pages"],
                "invalid PDF anchor page",
            )
    seen: set[str] = set()
    for c in chunks:
        require(
            c["anchor_ids"] and len(c["anchor_ids"]) == len(set(c["anchor_ids"])),
            "missing/duplicate chunk anchors",
        )
        require(all(a in anchor_map for a in c["anchor_ids"]), "orphan chunk")
        selected = [anchor_map[a] for a in c["anchor_ids"]]
        require(
            all(
                a["source_id"] == c["source_id"] and a["section_path"] == c["section_path"]
                for a in selected
            ),
            "cross-source or cross-section chunk",
        )
        require([a["block_id"] for a in selected] == c["block_ids"], "block ordering mismatch")
        require(
            [a["block_order"] for a in selected]
            == list(range(selected[0]["block_order"], selected[-1]["block_order"] + 1)),
            "noncontiguous blocks",
        )
        require(
            c["pdf_pages"]
            == sorted({a["pdf_page_index"] for a in selected if a["pdf_page_index"] is not None}),
            "PDF span mismatch",
        )
        require(
            c["first_pdf_page"] == (c["pdf_pages"][0] if c["pdf_pages"] else None)
            and c["last_pdf_page"] == (c["pdf_pages"][-1] if c["pdf_pages"] else None),
            "PDF range mismatch",
        )
        require(
            c["first_printed_page"] == selected[0]["printed_page_label"]
            and c["last_printed_page"] == selected[-1]["printed_page_label"],
            "printed range mismatch",
        )
        require(c["metadata_sha256"] == fingerprint(c["metadata"]), "metadata hash mismatch")
        require(
            c["word_count"] <= 900
            or (len(selected) == 1 and c["size_exception"] == "OVERSIZE_ATOMIC_BLOCK"),
            "unjustified hard maximum violation",
        )
        require(
            c["overlap_words"] == 0 and c["overlap_source_block_id"] is None,
            "overlap policy mismatch",
        )
        require(not seen.intersection(c["anchor_ids"]), "unexpected overlapping blocks")
        seen.update(c["anchor_ids"])
    require(seen == set(anchor_map), "orphan anchors/dropped substantive blocks")
    for d in documents:
        own_a = [a for a in anchors if a["source_id"] == d["source_id"]]
        own_c = [c for c in chunks if c["source_id"] == d["source_id"]]
        require(
            d["anchors"] == d["normalized_blocks"] == d["raw_blocks"] == len(own_a),
            "block count mismatch",
        )
        require(
            d["chunks"] == len(own_c) and d["words"] == sum(c["word_count"] for c in own_c),
            "chunk count/words mismatch",
        )
        require(
            [a["block_order"] for a in own_a] == list(range(len(own_a))), "missing block ordinal"
        )
        for i, c in enumerate(own_c):
            require(
                c["chunk_id"] == f"{d['document_id']}:chunk:{i:05d}:{c['text_sha256'][:16]}",
                "chunk ID mismatch",
            )
    for s in structured:
        source = source_map[s["source_id"]]
        require(s["source_sha256"] == source["raw_sha256"], "structured checksum mismatch")
        require(
            s["record_count"]
            == s["declared_record_count"]
            == source["integrity_facts"]["entry_count"],
            "structured count mismatch",
        )
        require(
            s["snapshot_timestamp"] == source["integrity_facts"]["list_date"],
            "structured date mismatch",
        )
    quality = summarize(documents, chunks, anchors, structured)
    for metric in (
        "orphan_chunks",
        "orphan_anchors",
        "duplicate_chunk_ids",
        "duplicate_anchor_ids",
        "hard_max_violations",
        "chunks_missing_source_checksum",
        "chunks_missing_authority",
        "chunks_missing_jurisdiction",
        "doj_chunks_missing_procedural_status",
        "pdf_chunks_missing_page",
        "structured_records_missing_timestamp",
    ):
        require(quality[metric] == 0, "quality gate failed: " + metric)
    return quality


def validate(
    *, root: Path = ROOT, real_local: bool = False, require_ready: bool = False
) -> dict[str, Any]:
    """Validate frozen tracked manifests; optionally verify every local evidence block."""
    snapshot = read(root / MANIFEST)
    schema_validate(snapshot, "snapshot", root)
    require(
        snapshot["fingerprint"]
        == fingerprint({k: v for k, v in snapshot.items() if k != "fingerprint"}),
        "snapshot fingerprint mismatch",
    )
    parent = read(root / "knowledge_registry/phase12_v2_snapshot.json")
    require(
        snapshot["parent_fingerprint"] == parent["fingerprint"] == PARENT_HASH,
        "parent fingerprint mismatch",
    )
    require(
        snapshot["parent_source_snapshot"] == parent["snapshot_id"] == PARENT,
        "parent snapshot mismatch",
    )
    require(
        file_sha256(root / "knowledge_registry/phase12_v2_sources.json")
        == parent["registry_sha256"],
        "parent registry changed",
    )
    require(snapshot["chunking_fingerprint"] == fingerprint(policy(root)), "chunk policy changed")
    require(
        snapshot["normalization_fingerprint"] == fingerprint(policy(root)["normalization"]),
        "normalization changed",
    )
    require(
        snapshot["parser_fingerprint"] == parser_fingerprint(root), "parser fingerprint changed"
    )
    manifests = {}
    for name in ("documents", "chunks", "anchors", "structured_authority"):
        relative = f"knowledge_registry/phase13_{name}.json"
        require(
            file_sha256(root / relative) == snapshot["manifests"][relative],
            "manifest checksum mismatch",
        )
        value = read(root / relative)
        schema_validate(value, name, root)
        require(value["snapshot_id"] == SNAPSHOT, "manifest snapshot mismatch")
        manifests[name] = value["records"]
    sources = read(root / "knowledge_registry/phase12_v2_sources.json")["sources"]
    quality = validate_rows(
        manifests["documents"],
        manifests["chunks"],
        manifests["anchors"],
        manifests["structured_authority"],
        sources,
    )
    require(quality == snapshot["quality"], "quality evidence mismatch")
    require(
        snapshot["source_count"] == 18
        and snapshot["document_count"] == 16
        and snapshot["structured_resource_count"] == 2,
        "snapshot inventory mismatch",
    )
    require(
        snapshot["chunk_count"] == len(manifests["chunks"])
        and snapshot["anchor_count"] == len(manifests["anchors"]),
        "snapshot artifact counts mismatch",
    )
    tasks = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    progressed = {t["id"]: t["status"] for t in tasks if 84 <= t["canonical_number"] <= 93}
    if any(s != "planned" for s in progressed.values()):
        phase14 = read(root / "evaluation_registry/phase14_evidence.json")
        require(phase14["task_statuses"] == progressed, "Phase 14 ledger/evidence mismatch")
        require(
            phase14["snapshot_fingerprint"]
            == read(root / "knowledge_registry/phase14_retrieval_snapshot.json")["fingerprint"],
            "Phase 14 snapshot/evidence mismatch",
        )
    require(
        all(t["status"] == "planned" for t in tasks if t["canonical_number"] >= 94),
        "P094+ executed",
    )
    evidence_path = root / "evaluation_registry/phase13_evidence.json"
    if evidence_path.exists():
        evidence = read(evidence_path)
        schema_validate(evidence, "evidence", root)
        require(
            evidence["page_assessment_sha256"]
            == file_sha256(root / "knowledge_registry/phase13_page_assessment.json"),
            "page assessment changed after evidence",
        )
        for relative, checksum in evidence["implementation_artifacts"].items():
            historical = (
                "knowledge_registry/history/phase13_corpus_quality.py.txt"
                if relative == "src/cetra_aml/knowledge/corpus_quality.py"
                else relative
            )
            require(
                file_sha256(root / historical) == checksum,
                "Phase 13 implementation changed: " + relative,
            )
        for relative, checksum in evidence["run_records"].items():
            require(file_sha256(root / relative) == checksum, "Phase 13 activity record changed")
        require(
            evidence["task_statuses"] == {t["id"]: t["status"] for t in tasks if t["phase"] == 13},
            "Phase 13 ledger/evidence mismatch",
        )
        require(
            evidence["snapshot_fingerprint"] == snapshot["fingerprint"],
            "evidence fingerprint mismatch",
        )
    else:
        require(not require_ready, "phase evidence missing")
    allowed = {
        "__future__",
        "ast",
        "collections",
        "dataclasses",
        "hashlib",
        "html",
        "json",
        "jsonschema",
        "pathlib",
        "pypdf",
        "re",
        "statistics",
        "typing",
        "unicodedata",
        "xml",
        "yaml",
    }
    for name in ("parsing.py", "preparation.py", "corpus_quality.py"):
        tree = ast.parse((root / "src/cetra_aml/knowledge" / name).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            imports = (
                [a.name for a in node.names]
                if isinstance(node, ast.Import)
                else [node.module or ""]
                if isinstance(node, ast.ImportFrom)
                else []
            )
            for item in imports:
                require(
                    item.split(".")[0] in allowed
                    or item
                    in {
                        "cetra_aml.knowledge.parsing",
                        "cetra_aml.knowledge.preparation",
                        "cetra_aml.knowledge.provenance",
                        "cetra_aml.knowledge.recovery",
                    },
                    "forbidden corpus import " + item,
                )
    effective_status, effective_path, allowed_renders = assess_native_gaps(
        snapshot, manifests["documents"], root, real_local=real_local
    )
    if evidence_path.exists():
        require(
            evidence["quality_status"] == effective_status
            and evidence["corpus_path"] == effective_path,
            "readiness evidence mismatch",
        )
    if real_local:
        for source in sources:
            require(
                file_sha256(local_path(root, source["raw_path"])) == source["raw_sha256"],
                "raw source hash mismatch",
            )
        for d in manifests["documents"]:
            path = local_path(root, d["local_path"])
            require(file_sha256(path) == d["local_sha256"], "local document hash mismatch")
            envelope = read(path)
            payload = envelope["payload"]
            require(fingerprint(payload) == envelope["payload_sha256"], "payload hash mismatch")
            require(
                text_hash("\n\n".join(b["text"] for b in payload["blocks"]))
                == d["normalized_sha256"],
                "normalized document hash mismatch",
            )
            block_map = {b["block_id"]: b for b in payload["blocks"]}
            own_anchors = [a for a in manifests["anchors"] if a["source_id"] == d["source_id"]]
            require(len(block_map) == len(own_anchors), "local block count mismatch")
            for a in own_anchors:
                b = block_map[a["block_id"]]
                require(
                    all(b[k] == v for k, v in a.items() if k != "local_path"),
                    "anchor metadata mismatch",
                )
                require(
                    normalize(b["raw_text"]) == b["text"]
                    and text_hash(b["text"]) == a["text_sha256"],
                    "raw transform/text hash mismatch",
                )
                require(
                    payload["raw_blocks"][b["block_order"]]["raw_text"] == b["raw_text"],
                    "raw block layer mismatch",
                )
                if b["pdf_page_index"] is not None:
                    # Blank gaps introduced by audited edge removals are tolerated, not word changes.
                    page = payload["pages"][b["pdf_page_index"] - 1]
                    require(
                        normalize(b["raw_text"]) in normalize(page["raw_text"]),
                        "PDF block not traceable to raw page",
                    )
            own_chunks = [c for c in manifests["chunks"] if c["source_id"] == d["source_id"]]
            require(len(own_chunks) == len(payload["chunks"]), "local chunk count mismatch")
            for c, local in zip(own_chunks, payload["chunks"], strict=True):
                require(
                    all(local[k] == v for k, v in c.items() if k != "local_path"),
                    "chunk metadata mismatch",
                )
                exact = "\n\n".join(block_map[b]["text"] for b in c["block_ids"])
                require(
                    exact == local["text"] and text_hash(exact) == c["text_sha256"],
                    "chunk anchor text mismatch",
                )
                require(
                    len(exact) == c["character_count"] and len(exact.split()) == c["word_count"],
                    "chunk size mismatch",
                )
        for s in manifests["structured_authority"]:
            path = local_path(root, s["local_path"])
            require(file_sha256(path) == s["local_sha256"], "structured local hash mismatch")
            records = read(path)["payload"]["records"]
            schema_validate(records, "structured_records", root)
            require(
                fingerprint(records) == s["normalized_sha256"]
                and len(records) == s["record_count"],
                "structured normalized mismatch",
            )
            require(
                all(
                    r["source_sha256"] == s["source_sha256"]
                    and r["snapshot_timestamp"] == s["snapshot_timestamp"]
                    for r in records
                ),
                "structured lineage mismatch",
            )
        local_dir = local_path(root, f"data/knowledge/{SNAPSHOT}/sentinel").parent
        require(
            all(
                p.suffix == ".json" or p.relative_to(root).as_posix() in allowed_renders
                for p in local_dir.rglob("*")
                if p.is_file()
            ),
            "unexpected downstream artifact",
        )
    if require_ready:
        require(
            effective_status in {"CITATION_READY_CORPUS", "READY_WITH_LIMITED_STRUCTURE"},
            "corpus not ready: " + effective_status,
        )
    return {
        "status": "PASS",
        "mode": "real-local" if real_local else "tracked-offline",
        "corpus_path": effective_path,
        "quality_status": effective_status,
        "quality": quality,
    }
