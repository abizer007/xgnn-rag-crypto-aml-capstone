"""Synthetic CPU/offline engineering checks, never real-corpus relevance judgments."""

from __future__ import annotations

import copy
import json

import numpy as np
import pytest

from cetra_aml.knowledge.provenance import ROOT, fingerprint, read
from cetra_aml.knowledge.retrieval import (
    RetrievalEngine,
    eligible_chunks,
    fuse,
    normalize_vectors,
    ordered,
    tokenize,
)
from cetra_aml.knowledge.retrieval_build import CONFIG, chroma_store, corpus, structured_reference
from cetra_aml.knowledge.retrieval_models import LocalModels, audit_lengths
from cetra_aml.knowledge.retrieval_validation import firewall_check, validate_result


@pytest.fixture
def engine():
    pytest.importorskip("rank_bm25")
    pytest.importorskip("faiss")
    chunks = []
    for i in range(4):
        chunks.append(
            {
                "chunk_id": str(i),
                "source_id": "S" + str(i),
                "source_sha256": "a" * 64,
                "anchor_ids": ["anchor-" + str(i)],
                "pdf_pages": [i + 1],
                "section_path": [],
                "metadata": {
                    "authority": "FATF" if i == 0 else "FinCEN",
                    "authority_type": "PRIMARY_OFFICIAL",
                    "jurisdiction": "GLOBAL_STANDARD" if i == 0 else "US_FEDERAL",
                    "publication_date": ["UNKNOWN", "2020-01-01", "2026-01-01", "2010-01-01"][i],
                    "currentness": "HISTORICAL_WITH_CONTEXT"
                    if i == 3
                    else "CURRENT_AS_OF_SNAPSHOT",
                    "source_kind": "NARRATIVE_DOCUMENT",
                    "procedural_status": "NOT_APPLICABLE",
                    "topic_tags": ["AML", "VASP"] if i == 1 else ["AML"],
                    "requires_companion_source": ["S0"] if i == 3 else [],
                    "superseded_by": [],
                    "document_version": "fixture",
                },
            }
        )
    vectors = normalize_vectors([[1, 0], [0, 1], [0.5, 0.5], [1, 0]])[0]
    return RetrievalEngine(
        chunks,
        ["ALPHAAML", "BETAVASP", "gamma", "delta"],
        read(ROOT / CONFIG),
        vectors,
        lambda q: np.array([1, 0], dtype=np.float32),
        lambda q, texts: [float(i) for i in range(len(texts))],
    )


@pytest.mark.parametrize(
    "term", ["AML/CFT", "VASP", "DeFi", "peer-to-peer", "cross-border", "VA", "sanctions", "café"]
)
def test_tokenizer(term):
    assert tokenize(term) == [term.lower()]


@pytest.mark.parametrize("matrix", [[[0, 0]], [[float("nan"), 1]], [[float("inf"), 0]], [], [1, 2]])
def test_invalid_vectors(matrix):
    with pytest.raises(ValueError):
        normalize_vectors(matrix)


def test_vector_normalization():
    result, audit = normalize_vectors([[3, 4]])
    assert result.dtype == np.float32
    assert np.allclose(result, [[0.6, 0.8]])
    assert audit["mean_pre_norm"] == 5


def test_tie_groups():
    assert ordered({"z": 1, "a": 1 + 0.4e-6, "b": 1 - 0.4e-6}) == ["a", "b", "z"]
    assert ordered({"a": 1, "z": 1}, prior={"z": 1, "a": 2}) == ["z", "a"]
    with pytest.raises(ValueError):
        ordered({"a": float("nan")})


def test_rrf():
    result = fuse([["a", "b"], ["b", "c"]])
    assert result["b"]["score"] == 1 / 62 + 1 / 61
    assert result["a"]["score"] == 1 / 61
    assert len(result) == 3
    with pytest.raises(ValueError):
        fuse([["a", "a"]])


def test_dense_oracle_and_filter_before_rank(engine):
    q = np.array([1, 0], dtype=np.float32)
    assert ordered(engine.dense_scores(q, engine.ids)) == ordered(
        engine.dense_scores(q, engine.ids, oracle=True)
    )
    result = engine.retrieve("test", "dense", 1, filters={"source_id": "S1"})
    assert result["hits"][0]["chunk_id"] == "1"  # Lowest global score remains eligible top 1.
    assert result["filter_trace"][-1]["eligible"] == 1
    with pytest.raises(ValueError):
        engine.dense_scores(np.array([0, 0], dtype=np.float32), engine.ids)


@pytest.mark.parametrize("method", ["bm25", "dense", "hybrid", "hybrid_reranked"])
def test_common_contract_and_determinism(engine, method):
    result = engine.retrieve("BETAVASP", method)
    assert result == engine.retrieve("BETAVASP", method)
    validate_result(result, engine.chunks, engine.config)
    assert len(result["hits"]) == 4
    if method == "bm25":
        assert result["hits"][0]["chunk_id"] == "1"
    bad = copy.deepcopy(result)
    bad["hits"][0]["anchor_ids"] = ["fake"]
    with pytest.raises(ValueError, match="lineage"):
        validate_result(bad, engine.chunks, engine.config)


@pytest.mark.parametrize(
    "field,value",
    [
        ("authority", "FATF"),
        ("source_id", "S0"),
        ("jurisdiction", "GLOBAL_STANDARD"),
        ("publication_date_state", "UNKNOWN"),
        ("currentness", "HISTORICAL_WITH_CONTEXT"),
        ("topic_tags", "VASP"),
    ],
)
def test_metadata_filters(engine, field, value):
    result = engine.retrieve("fixture", "bm25", filters={field: value})
    assert result["result_count"] == 1


def test_empty_and_invalid_filters(engine):
    result = engine.retrieve("fixture", filters={"authority": "UNAVAILABLE"})
    assert result["status"] == "EMPTY_ELIGIBLE_CORPUS" and result["hits"] == []
    with pytest.raises(ValueError):
        engine.retrieve("fixture", filters={"section": "invented"})
    result = engine.retrieve("fixture", "bm25", filters={"authority": "FATF", "topic_tags": "VASP"})
    assert not result["hits"]


def test_jurisdiction(engine):
    assert len(eligible_chunks(engine.chunks)[0]) == 4
    assert (
        len(
            eligible_chunks(
                engine.chunks, jurisdiction_policy="STRICT", requested_jurisdiction="US_FEDERAL"
            )[0]
        )
        == 3
    )
    assert (
        len(
            eligible_chunks(
                engine.chunks,
                jurisdiction_policy="REQUESTED_PLUS_GLOBAL_STANDARD",
                requested_jurisdiction="US_FEDERAL",
            )[0]
        )
        == 4
    )
    assert engine.chunks[0]["metadata"]["jurisdiction"] == "GLOBAL_STANDARD"
    with pytest.raises(ValueError):
        eligible_chunks(engine.chunks, jurisdiction_policy="STRICT")


def test_dates_and_companions(engine):
    ids, trace = eligible_chunks(
        engine.chunks, version_policy="AS_OF_DATE_STRICT", as_of="2021-01-01"
    )
    assert ids == ["1", "3"]
    assert trace[-1]["excluded_unknown_dates"] == 1
    assert eligible_chunks(engine.chunks, version_policy="CURRENT_ONLY")[0] == ["0", "1", "2"]
    result = engine.retrieve("fixture", "bm25", version_policy="INCLUDE_HISTORICAL_COMPANIONS")
    assert next(h for h in result["hits"] if h["chunk_id"] == "3")["metadata"][
        "requires_companion_source"
    ] == ["S0"]
    with pytest.raises(ValueError):
        eligible_chunks(engine.chunks, as_of="2020-01-01")


def test_reranker_depth_and_ties(engine):
    engine.config = dict(engine.config, rerank_depth=2)
    calls = []

    def mock(q, texts):
        calls.append(texts)
        return [1.0] * len(texts)

    engine.reranker = mock
    hybrid = engine.retrieve("fixture", "hybrid", 2)
    reranked = engine.retrieve("fixture", "hybrid_reranked", 20)
    assert len(calls[0]) == 2 and reranked["result_count"] == 2
    assert [h["chunk_id"] for h in hybrid["hits"]] == [h["chunk_id"] for h in reranked["hits"]]


def test_no_silent_truncation():
    def tokenizer(a, b=None, **kwargs):
        assert kwargs["truncation"] is False
        return {"input_ids": list(range(len(a.split()) + (len(b.split()) if b else 0) + 2))}

    assert audit_lengths(tokenizer, ["search_document: test"], 4)["max"] == 4
    with pytest.raises(ValueError, match="TOKEN_LIMIT_EXCEEDED"):
        audit_lengths(tokenizer, ["search_query: too long"], 4)
    with pytest.raises(ValueError):
        audit_lengths(tokenizer, [("query", "two words")], 4)


def test_chroma_store_and_stale_rejection(engine, tmp_path):
    pytest.importorskip("chromadb")
    c = chroma_store(tmp_path, engine, "binding", "hash")
    assert c.count() == 4
    assert c.get(where={"authority": "FATF"})["ids"] == ["0"]
    assert c.get()["documents"] == [None] * 4
    assert chroma_store(tmp_path, engine, "binding", "hash").count() == 4
    with pytest.raises(ValueError, match="stale"):
        chroma_store(tmp_path, engine, "different", "hash")


@pytest.mark.parametrize(
    "field",
    [
        "mrr",
        "ndcg",
        "recall_at_k",
        "relevance_labels",
        "llm_output",
        "rag_report",
        "text",
        "model_aware_queries",
    ],
)
def test_firewall(field):
    with pytest.raises(ValueError):
        firewall_check({"nested": {field: []}})
    with pytest.raises(ValueError):
        firewall_check({"future_judgments_accessed": True})


def test_parent_universe_without_local_text():
    rows, texts = corpus(real_local=False)
    assert len(rows) == 603 and texts == []
    assert {r["source_id"] for r in rows}.isdisjoint({"OFAC_SDN", "OFAC_NON_SDN"})


def test_cache_key_binding():
    config = read(ROOT / CONFIG)
    base = fingerprint(config)
    assert fingerprint(dict(config, rrf_k=61)) != base
    assert fingerprint({"revision": "a" * 40}) != fingerprint({"revision": "b" * 40})


def test_result_rejects_text(engine):
    result = engine.retrieve("fixture", "bm25")
    result["hits"][0]["text"] = "fixture forbidden output"
    import jsonschema

    with pytest.raises(jsonschema.ValidationError):
        validate_result(result, engine.chunks, engine.config)


def test_tracked_phase14_artifacts_rights():
    for path in (ROOT / "knowledge_registry").glob("phase14_*.json"):
        firewall_check(json.loads(path.read_text(encoding="utf-8")))


def test_structured_manifest_reference_only():
    result = structured_reference("OFAC_NON_SDN")
    assert result["record_count"] == 481
    assert set(result) == {"source_id", "source_sha256", "record_count", "snapshot_timestamp"}
    with pytest.raises(ValueError):
        structured_reference("UNKNOWN")


def test_filter_trace_tampering(engine):
    result = engine.retrieve("fixture", "dense", filters={"source_id": "S1"})
    result["filters"] = {"source_id": "S0"}
    with pytest.raises(ValueError, match="filter-before-rank"):
        validate_result(result, engine.chunks, engine.config)


def test_numeric_metric_firewall():
    with pytest.raises(ValueError):
        firewall_check({"Recall@10": 0.9})


def test_chunk_order_and_structured_exclusion(engine):
    with pytest.raises(ValueError, match="chunk order"):
        RetrievalEngine(list(reversed(engine.chunks)), list(engine.texts.values()), engine.config)
    chunks = copy.deepcopy(engine.chunks)
    chunks[0]["source_id"] = "OFAC_SDN"
    with pytest.raises(ValueError, match="structured"):
        RetrievalEngine(chunks, list(engine.texts.values()), engine.config)


def test_real_adapter_prefixes_and_query_length():
    from types import SimpleNamespace

    calls = []

    def encode(inputs, **kwargs):
        calls.extend(inputs)
        return np.array([[3, 4]] * len(inputs), dtype=np.float32)

    adapter = LocalModels.__new__(LocalModels)
    adapter.kind = "embedding"
    adapter.row = {
        "document_prefix": "search_document: ",
        "query_prefix": "search_query: ",
        "model_max_length": 4,
    }
    adapter.model = SimpleNamespace(encode=encode)
    adapter.tokenizer = lambda value, **kwargs: {"input_ids": [*value.split(), 0, 1]}
    adapter.calls = 0
    adapter.batch_size = 1
    adapter.embed(["ALPHAAML"])
    adapter.query("BETAVASP")
    assert calls == ["search_document: ALPHAAML", "search_query: BETAVASP"]
    with pytest.raises(ValueError, match="TOKEN_LIMIT"):
        adapter.query("too many tokens")
    assert len(calls) == 2
