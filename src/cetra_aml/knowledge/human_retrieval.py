"""Secondary-only Phase 16 retrieval with frozen models and resumable caches."""

from __future__ import annotations

import importlib
import os
from pathlib import Path
from typing import Any

import numpy as np

from cetra_aml.knowledge.human_protocol import (
    ANALYSIS,
    METHODS,
    PRIVATE,
    REG,
    check_seal,
    now,
    prepare_plan,
    sealed,
)
from cetra_aml.knowledge.provenance import (
    ROOT,
    file_sha256,
    fingerprint,
    freeze_json,
    read,
    require,
)
from cetra_aml.knowledge.query_benchmark import load, parent_checks, route_ids
from cetra_aml.knowledge.retrieval import RetrievalEngine
from cetra_aml.knowledge.retrieval_build import CONFIG, LOCAL, MODELS, corpus
from cetra_aml.knowledge.retrieval_models import LocalModels


def prepare_secondary(root: Path = ROOT) -> dict[str, Any]:
    """Run only 24 query variants and 12 v1-membership queries; reuse canonical runs."""
    plan = prepare_plan(root)
    destination = root / REG / "phase16_secondary_retrieval.json"
    if destination.exists():
        existing = read(destination)
        check_seal(existing)
        return dict(existing)
    require(
        not any((root / PRIVATE).glob("annotator_*.jsonl")), "retrieval forbidden after annotation"
    )
    parent_checks(root)
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", ANONYMIZED_TELEMETRY="False")
    config = read(root / CONFIG)
    registry = load(MODELS, root)
    chunks, texts = corpus(root)
    embeddings = np.load(root / LOCAL / "embeddings.npy", allow_pickle=False)
    canonical = read(root / "knowledge_registry/phase15_queries.json")["payload"]
    queries = plan["variants"] + [
        {**q, "lane": "CORPUS_VERSION"} for q in canonical if q["query_id"] in plan["subset"]
    ]
    unique = sorted({q["text"] for q in queries})
    cache = root / ANALYSIS
    cache.mkdir(parents=True, exist_ok=True)
    vector_file = cache / "queries.npy"
    vector_meta = cache / "encoding.json"
    if vector_meta.exists():
        enc = read(vector_meta)
        require(
            enc["plan"] == plan["fingerprint"]
            and enc["texts"] == unique
            and enc["sha256"] == file_sha256(vector_file),
            "encoding cache changed",
        )
        vectors = np.load(vector_file, allow_pickle=False)
    else:
        model = LocalModels(registry, "embedding")
        try:
            vectors, _ = model.embed(unique, query=True)
            enc = {
                "plan": plan["fingerprint"],
                "texts": unique,
                "statistics": model.statistics(),
                "audit": model.last_audit,
            }
        finally:
            model.close()
        require(not vector_file.exists(), "orphan query vector file requires review")
        with vector_file.open("xb") as stream:
            np.save(stream, vectors, allow_pickle=False)
        enc["sha256"] = file_sha256(vector_file)
        freeze_json(vector_meta, enc)
    vector_map = dict(zip(unique, vectors, strict=True))
    engine = object.__new__(RetrievalEngine)
    engine.chunks, engine.ids = chunks, [c["chunk_id"] for c in chunks]
    engine.rows = {c["chunk_id"]: c for c in chunks}
    engine.texts = dict(zip(engine.ids, texts, strict=True))
    engine.config = config
    engine.tokens = read(root / LOCAL / "bm25.json")["tokens"]
    engine.lexical = importlib.import_module("rank_bm25").BM25Okapi(engine.tokens, **config["bm25"])
    engine.embeddings = embeddings
    engine.index = importlib.import_module("faiss").read_index(str(root / LOCAL / "exact.faiss"))
    engine.encoder = lambda text: vector_map[text]
    engine.reranker = None
    indices = [
        i for i, c in enumerate(chunks) if c["source_id"] in plan["v1_acquired_source_checksums"]
    ]
    for i in indices:
        require(
            chunks[i]["source_sha256"]
            == plan["v1_acquired_source_checksums"][chunks[i]["source_id"]],
            "v1 source changed",
        )
    version = RetrievalEngine(
        [chunks[i] for i in indices],
        [texts[i] for i in indices],
        config,
        embeddings[indices],
        engine.encoder,
    )
    allowed = route_ids(chunks, "REGULATION_TYPOLOGY")
    engine.chunks = [c for c in chunks if c["chunk_id"] in allowed]
    version.chunks = [c for c in version.chunks if c["chunk_id"] in allowed]
    cross = None
    records = []
    pairs = 0
    try:
        for q in queries:
            lane = q.get("lane", "SENSITIVITY")
            active = version if lane == "CORPUS_VERSION" else engine
            for method in METHODS:
                key = fingerprint([plan["fingerprint"], q["text"], lane, method])
                path = cache / "results" / (key + ".json")
                if path.exists():
                    row = read(path)
                    check_seal(row)
                    require(row["cache_key"] == key, "retrieval cache mismatch")
                else:
                    if method == "hybrid_reranked" and cross is None:
                        cross = LocalModels(registry, "reranker")
                        engine.reranker = cross.rerank
                        version.reranker = cross.rerank
                    result = active.retrieve(q["text"], method, 20)
                    audit = (
                        dict(cross.last_audit) if cross and method == "hybrid_reranked" else None
                    )
                    if audit:
                        pairs += audit["count"]
                    row = sealed(
                        path,
                        {
                            "cache_key": key,
                            "result": result,
                            "executed_at": now(),
                            "pair_audit": audit,
                        },
                    )
                records.append(
                    {
                        "query_id": q["query_id"],
                        "lane": lane,
                        "route": "REGULATION_TYPOLOGY",
                        "method": method,
                        "result": row["result"],
                        "executed_at": row["executed_at"],
                    }
                )
            print("Phase16 secondary: " + str(len(records)) + "/144 runs resolved", flush=True)
        stats = cross.statistics() if cross else None
    finally:
        if cross:
            cross.close()
    parent_checks(root)
    return sealed(
        destination,
        {
            "schema_version": "1.0.0",
            "plan_fingerprint": plan["fingerprint"],
            "records": records,
            "compute": {
                "query_encodes": len(unique),
                "embedding": enc["statistics"],
                "reranker_pairs_this_execution": pairs,
                "reranker": stats,
                "canonical_reruns": 0,
                "training": 0,
                "predictive_inference": 0,
                "SHAP": 0,
                "calibration": 0,
                "LLM": 0,
                "downloads": 0,
                "source_reparse": 0,
                "embedding_rebuild": 0,
                "canonical_index_rebuild": 0,
                "analysis_subset_BM25_build": 1,
                "analysis_subset_FAISS_build": 1,
            },
            "v1_narrative_chunks": len(indices),
            "v1_route_chunks": len(version.chunks),
            "canonical_route_chunks": len(engine.chunks),
        },
    )
