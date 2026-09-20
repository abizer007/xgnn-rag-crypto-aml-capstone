"""Freeze queries before cached execution over the unchanged Phase 14 stack."""

from __future__ import annotations

import importlib
import os
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import numpy as np

from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.knowledge.query_benchmark import (
    CAPABILITIES,
    FAMILIES,
    PARENT,
    ROUTES,
    SNAPSHOT,
    build_cases,
    load,
    parent_checks,
    render,
    route_ids,
)
from cetra_aml.knowledge.retrieval import RetrievalEngine
from cetra_aml.knowledge.retrieval_build import CONFIG, LOCAL, MODELS, corpus
from cetra_aml.knowledge.retrieval_models import LocalModels, audit_lengths

QUERY_PATHS = [
    "knowledge_registry/phase15_cases.json",
    "knowledge_registry/phase15_queries.json",
    "knowledge_registry/phase15_retrieval_routes.json",
    "evaluation_registry/phase15_capability_matrix.yaml",
    "knowledge_registry/phase15_templates.json",
]
SNAPSHOT_PATH = "knowledge_registry/phase15_query_snapshot.json"
RESULT_PATH = "evaluation_registry/phase15_retrieval_results.json"
CACHE = "data/knowledge/" + SNAPSHOT


def envelope(kind: str, payload: Any) -> dict[str, Any]:
    """Version every persisted Phase 15 record using a common schema envelope."""
    return {"schema_version": "1.0.0", "kind": kind, "payload": payload}


def freeze(root: Path = ROOT) -> dict[str, Any]:
    """Freeze cases, templates, source memberships and byte hashes before any retrieval."""
    if (root / SNAPSHOT_PATH).exists():
        return verify_freeze(root)
    checks = parent_checks(root)
    cases, sources = build_cases(root)
    require(len({c["case_id"] for c in cases}) == len(cases) == 18, "base cases must be unique")
    queries = []
    for case in cases:
        for family in FAMILIES[case["dataset"]]:
            text, structured = render(case, family)
            queries.append(
                {
                    "query_id": case["case_id"] + "-" + family,
                    "case_id": case["case_id"],
                    "dataset": case["dataset"],
                    "family": family,
                    "template_version": "1.0.0",
                    "text": text,
                    "text_hash": fingerprint(text),
                    "structured": structured,
                }
            )
    capabilities = {
        d: dict(
            zip(
                (
                    "prediction",
                    "raw_summary",
                    "feature_explanation",
                    "graph_explanation",
                    "motif",
                    "confidence",
                ),
                states,
                strict=True,
            )
        )
        for d, states in CAPABILITIES.items()
    }
    records = [
        envelope(
            "cases",
            {
                "records": cases,
                "ground_truth_label_used_for_selection": False,
                "future_relevance_used_for_selection": False,
                "source_bindings": sources,
            },
        ),
        envelope("queries", queries),
        envelope(
            "routes",
            {
                "source_ids": ROUTES,
                "jurisdiction_policy": "ANY",
                "version_policy": "ALL_VALID",
                "primary": "REGULATION_TYPOLOGY",
                "secondary_baselines": {"ethereum": "P094", "elliptic2": "P094", "amlsim": "P095"},
                "pool_depth": 5,
                "ranking_depth": 20,
            },
        ),
        envelope("capabilities", capabilities),
        envelope(
            "templates",
            {
                "version": "1.0.0",
                "renderer_sha256": file_sha256(root / "src/cetra_aml/knowledge/query_benchmark.py"),
                "families": FAMILIES,
                "caps": {"raw_facts": 8, "shap": 5, "motifs": 3, "confidence": 3},
                "risk_category": "SAVED_ALERT_THRESHOLD_STATE_WITHOUT_CONFIDENCE",
                "ethereum_explanation_policy": "TOP5_POSITIVE_STRUCTURED; UNVERIFIED_NAMES_EXCLUDED; COUNT_ONLY_TEXT_WHEN_ALL_UNVERIFIED",
            },
        ),
    ]
    for path, value in zip(QUERY_PATHS, records, strict=True):
        freeze_json(root / path, value)
    snapshot = envelope(
        "snapshot",
        {
            "snapshot_id": SNAPSHOT,
            "parent_fingerprint": PARENT,
            "freeze_timestamp": datetime.now(UTC).isoformat(),
            "bindings": {p: file_sha256(root / p) for p in QUERY_PATHS},
            "parent_checks_before": checks,
            "retrieval_executed_before_freeze": False,
        },
    )
    snapshot["payload"]["fingerprint"] = fingerprint(snapshot["payload"])
    freeze_json(root / SNAPSHOT_PATH, snapshot)
    firewall = {
        "query_snapshot_frozen": True,
        "retrieval_executed_before_freeze": False,
        "future_relevance_judgments_accessed": False,
        "future_phase16_metrics_accessed": False,
        "retrieved_text_used_to_write_query": False,
        "ground_truth_predictive_label_used": False,
        "LLM_query_generation": False,
    }
    freeze_json(
        root / "evaluation_registry/phase15_query_firewall.yaml", envelope("firewall", firewall)
    )
    freeze_json(
        root / "evaluation_registry/phase15_scope_resolution.json",
        envelope(
            "scope",
            {
                "sprint": "PHASE_15_CAPABILITY_AWARE_COMPLETION",
                "decision": "CAPABILITY_AWARE_NO_AMLSIM_SCORE_RESTORATION",
                "amlsim_P094": "NOT_APPLICABLE_ARTIFACT_NOT_PERSISTED",
                "amlsim_P099": "NOT_APPLICABLE_NO_SUPPORTED_GOVERNANCE_ARTIFACT",
                "new_predictive_inference": 0,
                "phase6_substitution": False,
                "permanent_for_snapshot": SNAPSHOT,
            },
        ),
    )
    return snapshot


def verify_freeze(root: Path = ROOT) -> dict[str, Any]:
    """Reject changed queries, source memberships or template code on every resume."""
    snapshot = read(root / SNAPSHOT_PATH)
    payload = snapshot["payload"]
    require(payload["parent_fingerprint"] == PARENT, "parent snapshot mismatch")
    require(
        payload["fingerprint"]
        == fingerprint({k: v for k, v in payload.items() if k != "fingerprint"}),
        "snapshot fingerprint mismatch",
    )
    for path, expected in payload["bindings"].items():
        require(file_sha256(root / path) == expected, "frozen binding changed: " + path)
    templates = read(root / QUERY_PATHS[4])["payload"]
    require(
        templates["renderer_sha256"]
        == file_sha256(root / "src/cetra_aml/knowledge/query_benchmark.py"),
        "frozen renderer changed",
    )
    return cast(dict[str, Any], snapshot)


def groups(queries: list[dict[str, Any]]) -> list[tuple[dict[str, Any], str, str]]:
    """Bound execution to 48 primary groups and 36 secondary baseline groups."""
    out = [
        (q, "REGULATION_TYPOLOGY", m)
        for q in queries
        for m in ("bm25", "dense", "hybrid", "hybrid_reranked")
    ]
    out += [
        (q, route, "hybrid_reranked")
        for q in queries
        if q["family"] == ("P095" if q["dataset"] == "amlsim" else "P094")
        for route in ("HISTORICAL_CASE", "THREAT_INTELLIGENCE")
    ]
    return out


def cache_key(query: dict[str, Any], route: str, method: str, snapshot: str) -> str:
    """Bind each cache entry to text, both snapshots, route membership and method."""
    return fingerprint([query["text_hash"], snapshot, PARENT, fingerprint(ROUTES[route]), method])


def execute(root: Path = ROOT) -> dict[str, Any]:
    """Encode unique frozen text once, then cache exact eligible rankings and reranker pairs."""
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", ANONYMIZED_TELEMETRY="False")
    snapshot = verify_freeze(root)["payload"]
    parent_checks(root)
    if (root / RESULT_PATH).exists():
        return cast(dict[str, Any], read(root / RESULT_PATH))
    queries = read(root / QUERY_PATHS[1])["payload"]
    unique = sorted({q["text"] for q in queries})
    registry = load(MODELS, root)
    config = read(root / CONFIG)
    chunks, texts = corpus(root)
    # Reconstruct only the in-memory lexical scorer from the frozen token cache.
    # No persisted BM25, FAISS, Chroma, embedding or source artifact is rebuilt.
    engine = object.__new__(RetrievalEngine)
    engine.chunks = chunks
    engine.ids = [c["chunk_id"] for c in chunks]
    engine.rows = {c["chunk_id"]: c for c in chunks}
    engine.texts = dict(zip(engine.ids, texts, strict=True))
    engine.config = config
    engine.tokens = read(root / LOCAL / "bm25.json")["tokens"]
    engine.lexical = importlib.import_module("rank_bm25").BM25Okapi(engine.tokens, **config["bm25"])
    engine.embeddings = np.load(root / LOCAL / "embeddings.npy", allow_pickle=False)
    engine.index = importlib.import_module("faiss").read_index(str(root / LOCAL / "exact.faiss"))
    token_path = root / CACHE / "query_encoding.json"
    vector_path = root / CACHE / "queries.npy"
    if token_path.exists():
        token_record = read(token_path)
        require(
            token_record["snapshot"] == snapshot["fingerprint"]
            and token_record["vector_sha256"] == file_sha256(vector_path),
            "query embedding cache changed",
        )
        vectors = np.load(vector_path, allow_pickle=False)
    else:
        model = LocalModels(registry, "embedding")
        try:
            audit = audit_lengths(
                model.tokenizer,
                [model.row["query_prefix"] + q["text"] for q in queries],
                model.row["model_max_length"],
            )
            vectors, _ = model.embed(unique, query=True)
            stats = model.statistics()
        finally:
            model.close()
        vector_path.parent.mkdir(parents=True, exist_ok=True)
        np.save(vector_path, vectors, allow_pickle=False)
        token_record = {
            "snapshot": snapshot["fingerprint"],
            "vector_sha256": file_sha256(vector_path),
            "unique_texts": len(unique),
            "audit": audit,
            "statistics": stats,
        }
        freeze_json(token_path, token_record)
    vector_map = dict(zip(unique, vectors, strict=True))
    engine.encoder = lambda text: vector_map[text]
    cross: LocalModels | None = None
    results = []
    pairs_executed = 0
    cache_hits = 0
    pair_audits = []
    try:
        for q, route, method in groups(queries):
            key = cache_key(q, route, method, snapshot["fingerprint"])
            path = root / CACHE / "results" / (key + ".json")
            if path.exists():
                row = read(path)
                require(
                    row["cache_key"] == key and row["content_hash"] == fingerprint(row["result"]),
                    "result cache changed",
                )
                cache_hits += 1
            else:
                allowed = route_ids(chunks, route)
                # The parent's API accepts AND scalar filters only. Restrict its chunk
                # eligibility view; retain full-corpus lexical statistics and dense index.
                engine.chunks = [c for c in chunks if c["chunk_id"] in allowed]
                if method == "hybrid_reranked" and cross is None:
                    cross = LocalModels(registry, "reranker")
                    engine.reranker = cross.rerank
                result = engine.retrieve(q["text"], method, 20)
                pair_audit = (
                    dict(cross.last_audit) if method == "hybrid_reranked" and cross else None
                )
                if pair_audit:
                    pairs_executed += pair_audit["count"]
                row = {
                    "cache_key": key,
                    "content_hash": fingerprint(result),
                    "result": result,
                    "pair_audit": pair_audit,
                    "executed_at": datetime.now(UTC).isoformat(),
                }
                freeze_json(path, row)
            if row["pair_audit"]:
                pair_audits.append(row["pair_audit"])
            results.append(
                {
                    "query_id": q["query_id"],
                    "route": route,
                    "method": method,
                    "cache_key": key,
                    "result": row["result"],
                    "executed_at": row["executed_at"],
                }
            )
            if len(results) % 24 == 0:
                print(f"Phase15: {len(results)}/228 method runs resolved", flush=True)
        cross_stats = cross.statistics() if cross else None
    finally:
        if cross:
            cross.close()
    evidence = envelope(
        "results",
        {
            "snapshot_fingerprint": snapshot["fingerprint"],
            "records": results,
            "query_tokens": token_record["audit"],
            "query_encodes": len(unique),
            "embedding_statistics": token_record["statistics"],
            "reranker_pairs_this_execution": pairs_executed,
            "reranker_statistics": cross_stats,
            "cache_hits_this_execution": cache_hits,
            "pair_audits": pair_audits,
            "parent_checks_after": parent_checks(root),
            "prohibited_compute": dict.fromkeys(
                [
                    "predictive_inference",
                    "training",
                    "SHAP",
                    "calibration",
                    "index_rebuilds",
                    "source_reparses",
                    "downloads",
                    "LLM",
                ],
                0,
            ),
        },
    )
    freeze_json(root / RESULT_PATH, evidence)
    return evidence


def pool(root: Path = ROOT) -> dict[str, Any]:
    """Union top five per method and emit method/rank/score-free annotation records."""
    verify_freeze(root)
    queries = {q["query_id"]: q for q in read(root / QUERY_PATHS[1])["payload"]}
    records = read(root / RESULT_PATH)["payload"]["records"]
    by_query: dict[str, dict[str, Any]] = defaultdict(dict)
    for run in records:
        if run["route"] != "REGULATION_TYPOLOGY":
            continue
        for hit in run["result"]["hits"][:5]:
            candidate = by_query[run["query_id"]].setdefault(
                hit["chunk_id"], {"hit": hit, "contributors": []}
            )
            candidate["contributors"].append(
                {"method": run["method"], "rank": hit["rank"], "score": hit["score"]}
            )
    blinded = []
    private = []
    for qid, candidates in sorted(by_query.items()):
        for cid, item in candidates.items():
            bid = "blind-" + fingerprint([SNAPSHOT, qid, cid])[:24]
            hit = item["hit"]
            blinded.append(
                {
                    "candidate_id": bid,
                    "query_id": qid,
                    "query_text": queries[qid]["text"],
                    "local_evidence_reference": {"chunk_id": cid, "anchor_ids": hit["anchor_ids"]},
                    "source_authority": hit["metadata"]["authority"],
                    "publication_date": hit["metadata"]["publication_date"],
                    "currentness": hit["metadata"]["currentness"],
                }
            )
            private.append(
                {
                    "candidate_id": bid,
                    "query_id": qid,
                    "chunk_id": cid,
                    "contributors": item["contributors"],
                    "anchor_ids": hit["anchor_ids"],
                }
            )
    blinded.sort(key=lambda r: r["candidate_id"])
    counts = [len(v) for v in by_query.values()]
    manifest = envelope(
        "pool",
        {
            "status": "JUDGMENTS_NOT_STARTED",
            "judgment_count": 0,
            "query_groups": len(by_query),
            "depth_per_method": 5,
            "theoretical_candidates": len(by_query) * 20,
            "deduplicated_candidates": len(blinded),
            "mean": float(np.mean(counts)),
            "median": float(np.median(counts)),
            "p95": float(np.percentile(counts, 95)),
            "maximum": max(counts),
            "single_annotator_judgments": len(blinded),
            "two_annotator_judgments": len(blinded) * 2,
            "records": blinded,
            "private_manifest_path": CACHE + "/pool_private.json",
        },
    )
    freeze_json(root / CACHE / "pool_private.json", envelope("private_pool", private))
    freeze_json(root / "evaluation_registry/phase16_candidate_pool_manifest.json", manifest)
    return manifest
