"""Phase 16 preregistration and immutable, method-blinded human packages."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.knowledge.query_execution import RESULT_PATH, verify_freeze

REG = "evaluation_registry/"
PRIVATE = "data/knowledge/phase16_annotations/"
ANALYSIS = "data/knowledge/phase16_analysis_v1/"
PLAN = REG + "phase16_analysis_plan.json"
PROTOCOL = REG + "phase16_protocol.yaml"
MANIFEST = REG + "phase16_annotation_manifest.json"
METHODS = ("bm25", "dense", "hybrid", "hybrid_reranked")
GATE = "PHASE16_HUMAN_JUDGMENTS_REQUIRED"
SCHEMA = "src/cetra_aml/schemas/phase16.schema.json"


def now() -> str:
    """Return an aware UTC timestamp."""
    return datetime.now(UTC).isoformat()


def schema(value: Any, definition: str, root: Path = ROOT) -> None:
    """Validate strict versioned records including date-time formats."""
    document = read(root / SCHEMA)
    document["$ref"] = "#/$defs/" + definition
    jsonschema.Draft202012Validator(document, format_checker=jsonschema.FormatChecker()).validate(
        value
    )


def sealed(path: Path, value: dict[str, Any]) -> dict[str, Any]:
    """Bind an immutable artifact to its canonical JSON fingerprint."""
    value = {**value, "fingerprint": fingerprint(value)}
    freeze_json(path, value)
    return value


def check_seal(value: dict[str, Any]) -> None:
    """Reject any mutation of a sealed artifact."""
    require(
        value["fingerprint"] == fingerprint({k: v for k, v in value.items() if k != "fingerprint"}),
        "Phase16 fingerprint changed",
    )


def subset(queries: list[dict[str, Any]]) -> list[str]:
    """Select four per dataset, covering families before stable-hash fill."""
    selected: list[str] = []
    for dataset in ("ethereum", "elliptic2", "amlsim"):
        rows = sorted(
            [q for q in queries if q["dataset"] == dataset],
            key=lambda q: fingerprint(["phase16-subset-v1", q["query_id"]]),
        )
        chosen = [
            next(q for q in rows if q["family"] == f) for f in sorted({q["family"] for q in rows})
        ]
        chosen += [q for q in rows if q not in chosen][: 4 - len(chosen)]
        selected.extend(q["query_id"] for q in chosen)
    return selected


def variants(query: dict[str, Any]) -> list[dict[str, Any]]:
    """Remove only a generic imperative or reverse intact sentence clauses."""
    text = query["text"]
    boilerplate = "Retrieve AML investigation guidance and risk indicators."
    require(text.count(boilerplate) == 1, "unrecognized query template")
    compact = " ".join(text.replace(boilerplate, "").split())
    # Split on sentence terminators followed by space, never decimal points.
    clauses = text.rstrip(".").split(". ")
    reordered = ". ".join(reversed(clauses)) + "."
    return [
        {
            "query_id": query["query_id"] + "-" + name,
            "canonical_query_id": query["query_id"],
            "case_id": query["case_id"],
            "dataset": query["dataset"],
            "family": query["family"],
            "variant": name,
            "text": value,
            "route": "REGULATION_TYPOLOGY",
        }
        for name, value in (("COMPACT", compact), ("ORDER_PERTURBED", reordered))
    ]


def prepare_plan(root: Path = ROOT) -> dict[str, Any]:
    """Freeze sensitivity design before inference or any human input."""
    snapshot = verify_freeze(root)["payload"]
    if (root / PLAN).exists():
        value = read(root / PLAN)
        check_seal(value)
        for p, h in value["bindings"].items():
            require(file_sha256(root / p) == h, "analysis parent changed: " + p)
        return dict(value)
    require(not any((root / PRIVATE).glob("annotator_*.jsonl")), "annotations precede design")
    queries = read(root / "knowledge_registry/phase15_queries.json")["payload"]
    chosen = subset(queries)
    v1 = read(root / "knowledge_registry/phase12_snapshot.json")
    v2 = read(root / "knowledge_registry/phase12_v2_snapshot.json")
    for p, h in v2["preserved_v1_artifacts"].items():
        require(file_sha256(root / p) == h, "v1 preservation failure: " + p)
    require(len(v1["source_checksums"]) == 11, "unexpected acquired v1 membership")
    paths = [
        "knowledge_registry/phase12_snapshot.json",
        "knowledge_registry/phase12_v2_snapshot.json",
        "knowledge_registry/phase15_query_snapshot.json",
        RESULT_PATH,
        "evaluation_registry/phase16_candidate_pool_manifest.json",
        *snapshot["bindings"],
    ]
    return sealed(
        root / PLAN,
        {
            "schema_version": "1.0.0",
            "frozen_at": now(),
            "query_fingerprint": snapshot["fingerprint"],
            "bindings": {p: file_sha256(root / p) for p in paths},
            "subset": chosen,
            "selection": "four per dataset; one per available family then salted stable-hash fill",
            "depth_subset": chosen,
            "variants": [v for q in queries if q["query_id"] in chosen for v in variants(q)],
            "v1_acquired_source_checksums": v1["source_checksums"],
            "version_design": "PHASE16_CORPUS_VERSION_SENSITIVITY_ONLY; subset canonical embeddings; analysis-only exact FAISS; recomputed subset BM25; unchanged RRF and reranker; not historical legal backtesting",
            "qrel_transfer": "No transfer across variant query IDs; judge every distinct query-chunk pair",
            "primary_pool": "phase16-primary-judgment-pool-v1",
        },
    )


def scan_blinding(value: Any) -> None:
    """Recursively reject leakage keys; source prose itself is not a feature field."""
    forbidden = (
        "bm25",
        "dense",
        "hybrid",
        "rerank",
        "score",
        "rank",
        "rrf",
        "crossencoder",
        "contribution",
        "true_label",
        "correctness",
        "chunk_id",
    )
    if isinstance(value, dict):
        for key, child in value.items():
            require(not any(term in key.lower() for term in forbidden), "blinding field: " + key)
            scan_blinding(child)
    elif isinstance(value, list):
        for child in value:
            scan_blinding(child)


def prepare_package(root: Path = ROOT) -> dict[str, Any]:
    """Freeze full workload and preregistration only after secondary retrieval finishes."""
    from cetra_aml.knowledge.retrieval_build import corpus

    plan = prepare_plan(root)
    if (root / PROTOCOL).exists():
        protocol = read(root / PROTOCOL)
        check_seal(protocol)
        return dict(read(root / MANIFEST))
    secondary = read(root / (REG + "phase16_secondary_retrieval.json"))
    check_seal(secondary)
    require(secondary["plan_fingerprint"] == plan["fingerprint"], "secondary plan mismatch")
    canonical = read(root / RESULT_PATH)["payload"]["records"]
    queries = {
        q["query_id"]: q for q in read(root / "knowledge_registry/phase15_queries.json")["payload"]
    }
    queries.update({q["query_id"]: q for q in plan["variants"]})
    original = read(root / (REG + "phase16_candidate_pool_manifest.json"))["payload"]["records"]
    pairs: dict[tuple[str, str], dict[str, Any]] = {}
    for row in original:
        pairs[row["query_id"], row["local_evidence_reference"]["chunk_id"]] = {
            "candidate_id": row["candidate_id"],
            "pool": "PRIMARY",
        }
    require(len(pairs) == 734, "primary pool size")
    counts = {"PRIMARY": 734, "DEPTH_AUDIT": 0, "SENSITIVITY": 0, "CORPUS_VERSION": 0}
    for runs, lane in (
        (canonical, "DEPTH_AUDIT"),
        (secondary["records"], "SENSITIVITY"),
        (secondary["records"], "CORPUS_VERSION"),
    ):
        for run in runs:
            if lane == "DEPTH_AUDIT":
                if (
                    run["query_id"] not in plan["depth_subset"]
                    or run["route"] != "REGULATION_TYPOLOGY"
                ):
                    continue
                hits = run["result"]["hits"][5:10]
            else:
                if run["lane"] != lane:
                    continue
                hits = run["result"]["hits"][:5]
            for hit in hits:
                pair = (run["query_id"], hit["chunk_id"])
                if pair not in pairs:
                    pairs[pair] = {
                        "candidate_id": "blind-" + fingerprint(["phase16-v1", *pair])[:24],
                        "pool": lane,
                    }
                    counts[lane] += 1
    chunks, texts = corpus(root)
    lookup = {c["chunk_id"]: (c, t) for c, t in zip(chunks, texts, strict=True)}
    private, package = [], []
    for (qid, cid), item in pairs.items():
        q = queries[qid]
        c, text = lookup[cid]
        meta = c["metadata"]
        private.append(
            {
                **item,
                "query_id": qid,
                "chunk_id": cid,
                "base_case_id_hash": fingerprint(q["case_id"]),
                "dataset": q["dataset"],
                "query_family": q["family"],
                "route": "REGULATION_TYPOLOGY",
                "anchor_ids": c["anchor_ids"],
                "source_checksum": c["source_sha256"],
                "query_snapshot_fingerprint": plan["query_fingerprint"],
                "retrieval_snapshot_fingerprint": verify_freeze(root)["payload"][
                    "parent_fingerprint"
                ],
            }
        )
        package.append(
            {
                "candidate_id": item["candidate_id"],
                "query_id": qid,
                "query_text": q["text"],
                "dataset": q["dataset"],
                "evidence_text": text,
                "source_authority": meta["authority"],
                "source_title": meta["canonical_title"],
                "publication_date": meta["publication_date"],
                "currentness": meta["currentness"],
                "procedural_status": meta["procedural_status"],
                "pages": c["pdf_pages"],
                "section": c["section_path"],
                "section_caution": "HEURISTIC_METADATA",
            }
        )
    package.sort(key=lambda r: r["candidate_id"])
    private.sort(key=lambda r: r["candidate_id"])
    scan_blinding(package)
    for item in package:
        schema(item, "item", root)
    freeze_json(root / PRIVATE / "evaluator_mapping.json", private)
    freeze_json(root / PRIVATE / "package.json", package)
    times = [r["executed_at"] for r in canonical + secondary["records"]]
    timestamp = now()
    require(
        verify_freeze(root)["payload"]["freeze_timestamp"] < min(times) <= max(times) < timestamp,
        "PHASE16_EVALUATION_FIREWALL_INVALID",
    )
    protocol = sealed(
        root / PROTOCOL,
        {
            "schema_version": "1.0.0",
            "protocol_id": "phase16-human-protocol-v1",
            "freeze_timestamp": timestamp,
            "plan_fingerprint": plan["fingerprint"],
            "secondary_fingerprint": secondary["fingerprint"],
            "scale": {
                "0": "NOT_RELEVANT",
                "1": "RELATED_CONTEXT",
                "2": "RELEVANT",
                "3": "HIGHLY_RELEVANT",
                "X": "CANNOT_JUDGE_RENDERING_OR_CONTEXT_FAILURE_ONLY",
            },
            "binary_threshold": 2,
            "gains": [0, 1, 3, 7],
            "K": [1, 3, 5],
            "primary_metric": "nDCG@5",
            "secondary_metrics": ["POOLED_RECALL@5", "Precision@5", "MRR@5"],
            "metric_formulas": {
                "Precision@K": "count(grade>=2 in top K)/K, including short lists",
                "POOLED_RECALL@K": "count(grade>=2 in top K)/count(grade>=2 in judged query pool); null and excluded from macro if denominator=0",
                "DCG@K": "sum((2**grade-1)/log2(position+1))",
                "IDCG@K": "DCG of descending judged query-pool grades",
                "nDCG@K": "DCG/IDCG; zero if IDCG=0, count such queries",
                "MRR@5": "1/first position with grade>=2 through 5; zero if none",
            },
            "pool_denominator": "primary union plus judged depth/version additions for that canonical query; variants have separate pools; never exhaustive corpus recall",
            "annotators": ["ANN_A", "ANN_B"],
            "independence": "two distinct humans, both complete all items independently; pseudonymous session attestations, no automated proof of identity",
            "adjudication": "human adjudication of ALL differing grades and ANY X, including X/X; preserve originals; freeze agreement first",
            "agreement": [
                "ordinal Krippendorff alpha using pooled marginal ordinal distances",
                "quadratic weighted Cohen kappa",
                "binary",
                "exact",
                "confusion matrix",
                "dataset and family strata",
            ],
            "bootstrap": {
                "seed": 1600,
                "replicates": 1000,
                "confidence": 0.95,
                "unit": "query clusters",
                "claims": "descriptive only; formal significance Phase21",
            },
            "depth_gate": {
                "binary_rate_strictly_greater_than": 0.10,
                "grade3_query_count_at_least": 4,
                "action": "request full top10 union judgments for all 48 before P105 completion",
            },
            "P108": "six same-case Ethereum P094 versus P097, all four methods; LIMITED_COUNT_ONLY_EXPLANATION_BENCHMARK",
            "secondary_pairs": {
                "ethereum": [["P094", "P099"]],
                "elliptic2": [["P094", "P095"], ["P094", "P099"]],
                "amlsim": [["P095", "P098"]],
            },
            "selection": {
                "hierarchy": ["macro nDCG@5", "macro POOLED_RECALL@5", "macro MRR@5", "complexity"],
                "effectiveness_tolerance_absolute": 0.01,
                "complexity_order": list(METHODS),
            },
            "rights": "all corpus text, notes and mappings local ignored; no cloud or LLM",
            "package_sha256": file_sha256(root / PRIVATE / "package.json"),
            "mapping_sha256": file_sha256(root / PRIVATE / "evaluator_mapping.json"),
        },
    )
    manifest = {
        "schema_version": "1.0.0",
        "status": "ANNOTATION_REQUIRED",
        "protocol_fingerprint": protocol["fingerprint"],
        "counts": counts,
        "total_items": len(package),
        "per_annotator": len(package),
        "two_annotator_total": 2 * len(package),
        "judgments": 0,
        "blinding_validated": True,
        "candidate_ids": [r["candidate_id"] for r in package],
        "package_sha256": protocol["package_sha256"],
        "mapping_sha256": protocol["mapping_sha256"],
    }
    schema(manifest, "manifest", root)
    freeze_json(root / MANIFEST, manifest)
    freeze_json(
        root / REG / "phase16_firewall.yaml",
        {
            "schema_version": "1.0.0",
            "query_freeze": verify_freeze(root)["payload"]["freeze_timestamp"],
            "first_retrieval": min(times),
            "last_retrieval": max(times),
            "protocol_freeze": timestamp,
            "first_annotation": None,
            "status": GATE,
            "LLM_labels": 0,
            "canonical_queries_changed": False,
        },
    )
    return manifest
