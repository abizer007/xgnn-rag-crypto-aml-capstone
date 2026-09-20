"""Offline Phase 14 manifest, firewall, lineage and real-local index validation."""

from __future__ import annotations

import importlib
import re
from pathlib import Path
from typing import Any

import jsonschema  # type: ignore[import-untyped]
import numpy as np
import yaml

from cetra_aml.knowledge.provenance import ROOT, file_sha256, fingerprint, read, require
from cetra_aml.knowledge.retrieval import RetrievalEngine, eligible_chunks, ordered
from cetra_aml.knowledge.retrieval_build import (
    CONFIG,
    LOCAL,
    MODELS,
    PARENT_HASH,
    SMOKE,
    chroma_store,
    corpus,
    register_models,
)


def validate_result(
    result: dict[str, Any], chunks: list[dict[str, Any]], config: dict[str, Any], root: Path = ROOT
) -> None:
    """Reject copied text, invented lineage, score semantics and malformed result ranks."""
    schema = read(root / "src/cetra_aml/schemas/phase14_result.schema.json")
    jsonschema.Draft202012Validator(schema).validate(result)
    rows = {c["chunk_id"]: c for c in chunks}
    require(result["retrieval_config_fingerprint"] == fingerprint(config), "result config mismatch")
    require(result["result_count"] == len(result["hits"]), "result count mismatch")
    ids = [h["chunk_id"] for h in result["hits"]]
    require(len(ids) == len(set(ids)), "duplicate hit")
    eligible, trace = eligible_chunks(
        chunks,
        result["filters"],
        result["jurisdiction_policy"],
        result["requested_jurisdiction"],
        result["version_policy"],
        result["as_of"],
    )
    require(
        result["filter_trace"] == trace and set(ids) <= set(eligible),
        "filter-before-rank violation",
    )
    require(
        (result["status"] == "EMPTY_ELIGIBLE_CORPUS") == (not eligible), "empty eligibility status"
    )
    expected = {
        "bm25": "BM25_SCORE",
        "dense": "COSINE_SIMILARITY",
        "hybrid": "RRF_SCORE",
        "hybrid_reranked": "CROSS_ENCODER_LOGIT",
    }[result["retrieval_method"]]
    for rank, hit in enumerate(result["hits"], 1):
        require(hit["chunk_id"] in rows, "orphan retrieval ID")
        row = rows[hit["chunk_id"]]
        require(
            hit["rank"] == rank and hit["score_type"] == expected and np.isfinite(hit["score"]),
            "rank/score semantics mismatch",
        )
        require(
            all(
                hit[k] == row[k]
                for k in (
                    "source_id",
                    "source_sha256",
                    "anchor_ids",
                    "metadata",
                    "pdf_pages",
                    "section_path",
                )
            ),
            "retrieval citation lineage changed",
        )


def firewall_check(value: Any) -> None:
    """Fail on future-execution evidence, restricted text fields and quality metrics."""
    forbidden = {
        "mrr",
        "ndcg",
        "map",
        "recall_at_k",
        "precision_at_k",
        "relevance_labels",
        "gold_pairs",
        "llm_output",
        "rag_report",
        "model_aware_queries",
        "text",
        "full_text",
    }
    if isinstance(value, dict):
        for key, item in value.items():
            normalized = str(key).lower().replace("@", "_at_")
            require(
                normalized not in forbidden
                and not re.match(r"^(recall|precision|ndcg|mrr)_at_", normalized),
                "Phase 14 forbidden artifact field: " + key,
            )
            if key in {"future_queries_accessed", "future_judgments_accessed"}:
                require(item is False, "future data firewall breached")
            firewall_check(item)
    elif isinstance(value, list):
        for item in value:
            firewall_check(item)


def validate(
    root: Path = ROOT, *, real_local: bool = False, require_ready: bool = False
) -> dict[str, Any]:
    """Validate tracked evidence offline; optionally reconstruct local indices without models."""
    artifact_schema = read(root / "src/cetra_aml/schemas/phase14_artifacts.schema.json")
    for directory, pattern in (
        ("knowledge_registry", "phase14_*.json"),
        ("knowledge_registry", "phase14_models.yaml"),
        ("evaluation_registry", "phase14_evidence.json"),
        ("evaluation_registry", "phase14_retrieval_firewall.yaml"),
        ("evaluation_registry", "phase14_hypotheses.yaml"),
        ("evaluation_registry", "research_claims_phase14.yaml"),
        ("configs/retrieval", "phase14.json"),
    ):
        for path in (root / directory).glob(pattern):
            if path.stem in artifact_schema["$defs"]:
                schema = dict(artifact_schema, **{"$ref": "#/$defs/" + path.stem})
                jsonschema.Draft202012Validator(schema).validate(
                    read(path)
                    if path.suffix == ".json"
                    else yaml.safe_load(path.read_text(encoding="utf-8"))
                )
    implementation_path = root / "evaluation_registry/phase14_implementation.json"
    require(
        not require_ready or implementation_path.exists(), "final implementation freeze missing"
    )
    if implementation_path.exists():
        implementation = read(implementation_path)
        for path, checksum in implementation["artifacts"].items():
            require(
                file_sha256(root / path) == checksum,
                "Phase 14 implementation/evidence changed: " + path,
            )
        require(
            implementation["fingerprint"]
            == fingerprint({k: v for k, v in implementation.items() if k != "fingerprint"}),
            "implementation binding mismatch",
        )
    for path in (root / "evaluation_registry/phase14_runs").glob("*.json"):
        jsonschema.Draft202012Validator(
            read(root / "src/cetra_aml/schemas/experiment_result.schema.json")
        ).validate(read(path))
    snapshot = read(root / "knowledge_registry/phase14_retrieval_snapshot.json")
    if implementation_path.exists():
        require(
            implementation["snapshot_fingerprint"] == snapshot["fingerprint"],
            "implementation snapshot mismatch",
        )
    require(
        snapshot["fingerprint"]
        == fingerprint({k: v for k, v in snapshot.items() if k != "fingerprint"}),
        "retrieval snapshot fingerprint mismatch",
    )
    require(snapshot["parent_fingerprint"] == PARENT_HASH, "wrong parent")
    for name, checksum in snapshot["manifests"].items():
        require(file_sha256(root / name) == checksum, "retrieval manifest changed: " + name)
    config = read(root / CONFIG)
    models = yaml.safe_load((root / MODELS).read_text(encoding="utf-8"))
    require(snapshot["config_fingerprint"] == fingerprint(config), "config fingerprint mismatch")
    binding = fingerprint({"parent": PARENT_HASH, "config": config, "models": models})
    require(binding == snapshot["binding"], "model/config binding mismatch")
    for row in models["models"].values():
        require(
            bool(re.fullmatch(r"[a-f0-9]{40}", row["resolved_revision"])), "floating model revision"
        )
        require(
            row["model_fingerprint"]
            == fingerprint({k: v for k, v in row.items() if k != "model_fingerprint"}),
            "model fingerprint mismatch",
        )
        require(row["license"] == "apache-2.0" and row["device"] == "cuda", "model policy mismatch")
    chunks, texts = corpus(root, real_local=real_local)
    embeddings = read(root / "knowledge_registry/phase14_embeddings.json")
    indices = read(root / "knowledge_registry/phase14_indices.json")
    evidence = read(root / "evaluation_registry/phase14_evidence.json")
    require(
        evidence["snapshot_fingerprint"] == snapshot["fingerprint"], "evidence snapshot mismatch"
    )
    for obj in (config, models, snapshot, embeddings, indices, evidence):
        firewall_check(obj)
    require(embeddings["binding"] == indices["binding"] == binding, "stale index binding")
    require(
        embeddings["norms"]["rows"]
        == indices["faiss"]["vector_count"]
        == indices["chroma"]["count"]
        == indices["bm25"]["document_count"]
        == 603,
        "index counts",
    )
    require(
        embeddings["norms"]["dimension"] == models["models"]["embedding"]["dimension"],
        "dimension mismatch",
    )
    require(
        embeddings["token_audit"]["truncation_count"] == 0
        and embeddings["token_audit"]["max"] <= models["models"]["embedding"]["model_max_length"],
        "document truncation",
    )
    require(
        all(
            a["truncation_count"] == 0 and a["max"] <= config["reranker_max_length"]
            for a in evidence["pair_audits"]
        ),
        "reranker truncation",
    )
    require(
        indices["faiss"]["type"] == "IndexFlatIP" and indices["faiss"]["oracle_mismatches"] == 0,
        "nonexact or broken FAISS",
    )
    require(
        all(
            p["oracle_mismatches"] == 0 and p["top10_overlap"] >= 0.9
            for p in evidence["backend_parity"]
        ),
        "backend consistency failed",
    )
    require(
        evidence["orphan_ids"] == evidence["anchor_resolution_failures"] == 0, "lineage failure"
    )
    require(
        evidence["source_reparse_count"]
        == evidence["predictive_model_runs"]
        == evidence["llm_calls"]
        == 0,
        "phase execution boundary",
    )
    for result in evidence["results"]:
        validate_result(result, chunks, config, root)
    tasks = yaml.safe_load(
        (root / "planning/master_work_breakdown.yaml").read_text(encoding="utf-8")
    )["tasks"]
    require(
        evidence["task_statuses"]
        == {t["id"]: t["status"] for t in tasks if 84 <= t["canonical_number"] <= 93},
        "Phase 14 ledger mismatch",
    )
    require(
        all(t["status"] == "planned" for t in tasks if t["canonical_number"] >= 94),
        "P094+ executed",
    )
    if require_ready:
        require(
            evidence["decision"] == "RETRIEVAL-PATH-1"
            and all(s == "complete" for s in evidence["task_statuses"].values()),
            "retrieval not ready",
        )
    for name in (
        "phase14_retrieval_firewall.yaml",
        "phase14_hypotheses.yaml",
        "research_claims_phase14.yaml",
    ):
        value = yaml.safe_load((root / "evaluation_registry" / name).read_text(encoding="utf-8"))
        firewall_check(value)
        require(
            value["snapshot_fingerprint"] == snapshot["fingerprint"], "acceptance snapshot mismatch"
        )
    offline_path = root / "evaluation_registry/phase14_offline_smoke.json"
    if offline_path.exists():
        offline = read(offline_path)
        firewall_check(offline)
        require(offline["status"] == "PASS", "offline runtime failed")
        for result in offline["results"] + offline["filter_results"]:
            validate_result(result, chunks, config, root)
    if real_local:
        register_models(root)
        for name, checksum in embeddings["files"].items():
            require(file_sha256(root / name) == checksum, "local embedding checksum mismatch")
        for name, info in indices["local_files"].items():
            require(file_sha256(root / name) == info["sha256"], "local index checksum mismatch")
        matrix = np.load(root / LOCAL / "embeddings.npy", allow_pickle=False)
        queries = np.load(root / LOCAL / "smoke_queries.npy", allow_pickle=False)
        require(
            matrix.dtype == np.float32
            and matrix.shape == (603, models["models"]["embedding"]["dimension"]),
            "local embedding shape/dtype",
        )
        ids = [c["chunk_id"] for c in chunks]
        require(
            read(root / LOCAL / "chunk_order.json") == ids
            and fingerprint(ids) == embeddings["chunk_order_sha256"],
            "local chunk order mismatch",
        )
        engine = RetrievalEngine(chunks, texts, config, matrix, lambda q: queries[SMOKE.index(q)])
        engine.index = importlib.import_module("faiss").read_index(
            str(root / LOCAL / "exact.faiss")
        )
        require(np.array_equal(engine.index.reconstruct_n(0, 603), matrix), "FAISS vector mismatch")
        chroma_store(
            root / LOCAL / "chroma", engine, binding, file_sha256(root / LOCAL / "embeddings.npy")
        )
        lexical = read(root / LOCAL / "bm25.json")
        require(lexical == {"binding": binding, "tokens": engine.tokens}, "BM25 cache mismatch")
        for query in SMOKE:
            vector = queries[SMOKE.index(query)]
            require(
                ordered(engine.dense_scores(vector, ids))[:10]
                == ordered(engine.dense_scores(vector, ids, oracle=True))[:10],
                "local oracle mismatch",
            )
        for result in evidence["results"]:
            if result["retrieval_method"] != "hybrid_reranked":
                query = next(q for q in SMOKE if fingerprint(q) == result["query_text_hash"])
                require(
                    engine.retrieve(query, result["retrieval_method"]) == result,
                    "local replay mismatch",
                )
    return {
        "status": "PASS",
        "mode": "real-local" if real_local else "tracked-offline",
        "decision": evidence["decision"],
        "chunk_count": len(chunks),
        "snapshot_fingerprint": snapshot["fingerprint"],
    }
