"""Exact, citation-preserving Phase 14 retrieval; no case or relevance-label input."""

from __future__ import annotations

import importlib
import re
from collections.abc import Callable, Sequence
from datetime import date
from typing import Any

import numpy as np
from numpy.typing import NDArray

from cetra_aml.knowledge.provenance import fingerprint, require

Vector = NDArray[np.float32]
TOKEN_PATTERN = r"[^\W_]+(?:[/-][^\W_]+)*"
FIELDS = {
    "authority",
    "authority_type",
    "jurisdiction",
    "source_kind",
    "currentness",
    "topic_tags",
    "procedural_status",
    "source_id",
    "publication_date",
    "publication_date_state",
}
METHODS = {
    "bm25": "BM25_SCORE",
    "dense": "COSINE_SIMILARITY",
    "hybrid": "RRF_SCORE",
    "hybrid_reranked": "CROSS_ENCODER_LOGIT",
}


def tokenize(text: str) -> list[str]:
    """Lowercase Unicode words while retaining slash acronyms and hyphenated terms."""
    return re.findall(TOKEN_PATTERN, text.lower(), flags=re.UNICODE)


def normalize_vectors(values: Any) -> tuple[Vector, dict[str, Any]]:
    """Reject invalid vectors and persist full-dimensional float32 unit vectors."""
    matrix = np.asarray(values, dtype=np.float32)
    require(matrix.ndim == 2 and min(matrix.shape) > 0, "invalid embedding shape")
    require(bool(np.isfinite(matrix).all()), "nonfinite embeddings")
    norms = np.linalg.norm(matrix, axis=1)
    require(bool((norms > 0).all()), "zero embedding vector")
    output = np.ascontiguousarray(matrix / norms[:, None], dtype=np.float32)
    error = float(np.max(np.abs(np.linalg.norm(output, axis=1) - 1)))
    require(error <= 1e-5, "normalization tolerance exceeded")
    return output, {
        "rows": len(matrix),
        "dimension": matrix.shape[1],
        "nan_count": 0,
        "inf_count": 0,
        "zero_vectors": 0,
        "mean_pre_norm": float(norms.mean()),
        "min_pre_norm": float(norms.min()),
        "max_pre_norm": float(norms.max()),
        "post_norm_max_error": error,
    }


def ordered(
    scores: dict[str, float], tolerance: float = 1e-6, prior: dict[str, int] | None = None
) -> list[str]:
    """Group descending scores within tolerance of each group's leader, then stable IDs.

    Leader-relative groups avoid the nontransitive comparator produced by pairwise isclose.
    """
    require(tolerance >= 0, "negative tie tolerance")
    require(all(np.isfinite(s) for s in scores.values()), "nonfinite scores")
    raw = sorted(scores, key=lambda cid: (-scores[cid], cid))
    result: list[str] = []
    start = 0
    while start < len(raw):
        end = start + 1
        while end < len(raw) and scores[raw[start]] - scores[raw[end]] <= tolerance:
            end += 1
        result.extend(sorted(raw[start:end], key=lambda cid: ((prior or {}).get(cid, 0), cid)))
        start = end
    return result


def fuse(rankings: Sequence[Sequence[str]], constant: int = 60) -> dict[str, dict[str, Any]]:
    """Compute one-based reciprocal rank fusion, with explicit per-method contributions."""
    require(constant > 0, "invalid RRF constant")
    out: dict[str, dict[str, Any]] = {}
    for method, ranking in enumerate(rankings):
        require(len(set(ranking)) == len(ranking), "duplicate method candidate")
        for rank, cid in enumerate(ranking, 1):
            row = out.setdefault(cid, {"score": 0.0, "ranks": {}, "contributions": {}})
            contribution = 1.0 / (constant + rank)
            row["score"] += contribution
            row["ranks"][str(method)] = rank
            row["contributions"][str(method)] = contribution
    return out


def eligible_chunks(
    chunks: Sequence[dict[str, Any]],
    filters: dict[str, Any] | None = None,
    jurisdiction_policy: str = "ANY",
    requested_jurisdiction: str | None = None,
    version_policy: str = "ALL_VALID",
    as_of: str | None = None,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Compose AND constraints before ranking; unknown dates fail strict historical search."""
    require(
        jurisdiction_policy in {"ANY", "STRICT", "REQUESTED_PLUS_GLOBAL_STANDARD"},
        "invalid jurisdiction policy",
    )
    require(
        version_policy
        in {"ALL_VALID", "CURRENT_ONLY", "AS_OF_DATE_STRICT", "INCLUDE_HISTORICAL_COMPANIONS"},
        "invalid version policy",
    )
    require(jurisdiction_policy == "ANY" or bool(requested_jurisdiction), "jurisdiction required")
    require((version_policy == "AS_OF_DATE_STRICT") == (as_of is not None), "as-of policy mismatch")
    cutoff = date.fromisoformat(as_of) if as_of else None
    rows = list(chunks)
    trace: list[dict[str, Any]] = [{"policy": "initial", "eligible": len(rows)}]
    for key, value in sorted((filters or {}).items()):
        require(key in FIELDS, "unsupported metadata filter: " + key)

        def matches(row: dict[str, Any], key: str = key, value: Any = value) -> bool:
            actual = row["source_id"] if key == "source_id" else row["metadata"].get(key, "UNKNOWN")
            if key == "publication_date_state":
                actual = "UNKNOWN" if row["metadata"]["publication_date"] == "UNKNOWN" else "KNOWN"
            return value in actual if isinstance(actual, list) else actual == value

        rows = [r for r in rows if matches(r)]
        trace.append({"policy": key, "eligible": len(rows)})
    if jurisdiction_policy != "ANY":
        jurisdictions = {requested_jurisdiction}
        if jurisdiction_policy == "REQUESTED_PLUS_GLOBAL_STANDARD":
            jurisdictions.add("GLOBAL_STANDARD")
        rows = [r for r in rows if r["metadata"]["jurisdiction"] in jurisdictions]
    trace.append({"policy": jurisdiction_policy, "eligible": len(rows)})
    unknown_excluded = 0
    if version_policy == "CURRENT_ONLY":
        rows = [
            r
            for r in rows
            if r["metadata"]["currentness"] == "CURRENT_AS_OF_SNAPSHOT"
            and not r["metadata"].get("superseded_by")
        ]
    elif cutoff:
        unknown_excluded = sum(r["metadata"]["publication_date"] == "UNKNOWN" for r in rows)
        rows = [
            r
            for r in rows
            if r["metadata"]["publication_date"] != "UNKNOWN"
            and date.fromisoformat(r["metadata"]["publication_date"]) <= cutoff
        ]
    # ALL_VALID and INCLUDE_HISTORICAL_COMPANIONS retain registered companion links;
    # companion IDs never override explicit jurisdiction, source or date constraints.
    trace.append(
        {
            "policy": version_policy,
            "eligible": len(rows),
            "excluded_unknown_dates": unknown_excluded,
        }
    )
    return [r["chunk_id"] for r in rows], trace


class RetrievalEngine:
    """Common lexical/dense/RRF/reranked API over a fixed narrative chunk universe."""

    def __init__(
        self,
        chunks: list[dict[str, Any]],
        texts: list[str],
        config: dict[str, Any],
        embeddings: Vector | None = None,
        encoder: Callable[[str], Vector] | None = None,
        reranker: Callable[[str, list[str]], list[float]] | None = None,
    ) -> None:
        self.chunks = chunks
        self.ids = [c["chunk_id"] for c in chunks]
        require(self.ids == sorted(set(self.ids)) and len(texts) == len(chunks), "chunk order")
        require(
            all(c["source_id"] not in {"OFAC_SDN", "OFAC_NON_SDN"} for c in chunks),
            "structured authority excluded",
        )
        self.rows = dict(zip(self.ids, chunks, strict=True))
        self.texts = dict(zip(self.ids, texts, strict=True))
        self.config = config
        self.encoder, self.reranker = encoder, reranker
        self.tokens = [tokenize(t) for t in texts]
        require(bool(self.tokens) and any(self.tokens), "empty lexical corpus")
        self.lexical = importlib.import_module("rank_bm25").BM25Okapi(
            self.tokens,
            k1=config["bm25"]["k1"],
            b=config["bm25"]["b"],
            epsilon=config["bm25"]["epsilon"],
        )
        self.embeddings = embeddings
        self.index: Any = None
        if embeddings is not None:
            require(embeddings.shape[0] == len(chunks), "embedding count mismatch")
            require(
                bool(np.isfinite(embeddings).all())
                and bool(np.allclose(np.linalg.norm(embeddings, axis=1), 1, atol=1e-5)),
                "dense matrix must be normalized",
            )
            self.index = importlib.import_module("faiss").IndexFlatIP(embeddings.shape[1])
            self.index.add(embeddings)

    def dense_scores(
        self, query: Vector, eligible: list[str], *, oracle: bool = False
    ) -> dict[str, float]:
        """Score the entire eligible universe exactly, including candidates below global K."""
        require(self.embeddings is not None and self.index is not None, "dense index unavailable")
        assert self.embeddings is not None
        require(
            query.shape == (self.embeddings.shape[1],) and bool(np.isfinite(query).all()),
            "invalid query embedding",
        )
        require(bool(np.isclose(np.linalg.norm(query), 1, atol=1e-5)), "query must be normalized")
        if oracle:
            values = self.embeddings @ query
            scores = dict(zip(self.ids, map(float, values), strict=True))
        else:
            values, positions = self.index.search(query[None, :], len(self.ids))
            scores = {
                self.ids[int(i)]: float(s) for i, s in zip(positions[0], values[0], strict=True)
            }
        return {cid: scores[cid] for cid in eligible}

    def retrieve(
        self,
        query: str,
        method: str = "hybrid",
        k: int = 10,
        filters: dict[str, Any] | None = None,
        jurisdiction_policy: str = "ANY",
        requested_jurisdiction: str | None = None,
        version_policy: str = "ALL_VALID",
        as_of: str | None = None,
    ) -> dict[str, Any]:
        """Return rights-safe IDs, score types, filter trace and unchanged citation metadata."""
        require(
            method in METHODS and isinstance(k, int) and k > 0 and bool(query.strip()),
            "invalid retrieval request",
        )
        eligible, trace = eligible_chunks(
            self.chunks, filters, jurisdiction_policy, requested_jurisdiction, version_policy, as_of
        )
        tol = self.config["tie_tolerance"]
        depth = self.config["candidate_depth"]
        contributions: dict[str, dict[str, Any]] = {}
        scores: dict[str, float] = {}
        if eligible:
            lexical = self.lexical.get_scores(tokenize(query))
            lexical_scores = {
                cid: float(s)
                for cid, s in zip(self.ids, lexical, strict=True)
                if cid in set(eligible)
            }
            if method == "bm25":
                scores = lexical_scores
            else:
                require(self.encoder is not None, "query encoder unavailable")
                assert self.encoder is not None
                dense = self.dense_scores(self.encoder(query), eligible)
                if method == "dense":
                    scores = dense
                else:
                    contributions = fuse(
                        [ordered(lexical_scores, tol)[:depth], ordered(dense, tol)[:depth]],
                        self.config["rrf_k"],
                    )
                    scores = {cid: row["score"] for cid, row in contributions.items()}
        ranking = ordered(scores, tol)
        union_count = len(ranking)
        if method == "hybrid_reranked" and ranking:
            require(self.reranker is not None, "reranker unavailable")
            assert self.reranker is not None
            ranking = ranking[: self.config["rerank_depth"]]
            prior = {cid: rank for rank, cid in enumerate(ranking, 1)}
            values = self.reranker(query, [self.texts[cid] for cid in ranking])
            require(len(values) == len(ranking), "reranker count mismatch")
            scores = dict(zip(ranking, values, strict=True))
            ranking = ordered(scores, tol, prior)
        hits = []
        for rank, cid in enumerate(ranking[:k], 1):
            row = self.rows[cid]
            hits.append(
                {
                    "rank": rank,
                    "chunk_id": cid,
                    "score": scores[cid],
                    "score_type": METHODS[method],
                    "source_id": row["source_id"],
                    "source_sha256": row["source_sha256"],
                    "anchor_ids": row["anchor_ids"],
                    "metadata": row["metadata"],
                    "pdf_pages": row["pdf_pages"],
                    "section_path": row["section_path"],
                    "structure_status": "HEURISTIC_METADATA",
                    "fusion": contributions.get(cid),
                }
            )
        return {
            "schema_version": "1.0.0",
            "query_id": fingerprint(query)[:16],
            "query_text_hash": fingerprint(query),
            "retrieval_method": method,
            "retrieval_config_fingerprint": fingerprint(self.config),
            "filters": filters or {},
            "jurisdiction_policy": jurisdiction_policy,
            "requested_jurisdiction": requested_jurisdiction,
            "version_policy": version_policy,
            "as_of": as_of,
            "status": "OK" if eligible else "EMPTY_ELIGIBLE_CORPUS",
            "filter_trace": trace,
            "candidate_union_count": union_count,
            "final_candidate_count": len(ranking),
            "result_count": len(hits),
            "hits": hits,
        }
