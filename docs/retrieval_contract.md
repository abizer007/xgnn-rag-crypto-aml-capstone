# Phase 14 retrieval contract

P084–P093 implement standard retrieval machinery over the immutable Phase 13 narrative
corpus. Phase 15 case-conditioned queries, Phase 16 human relevance judgments, LLM calls,
investigation narrative generation and dashboards are outside this contract.

The parent is `phase13-normalized-corpus-v1-2026-09-06`, fingerprint
`5baaa3694d50a0ee77d420e5777af5c0449760979dbd3ff42530d8cac29637dd`.
Exactly 603 narrative chunks retain their original text hashes, source checksums and
3,682 citation anchors. Existing local files are verified and reused without parsing.
Mechanical citation safety does not establish perfect PDF structural fidelity.

## Models and input limits

The exact revisions, official model-card links, licenses, architecture, tokenizer/config
hashes and every acquired file hash are in `knowledge_registry/phase14_models.yaml`.
Models are acquired once from their official Hugging Face repositories. Subsequent inference
uses local files only. No remote model code, training, quantization or model selection from
relevance judgments occurs. Python 3.12.14 is the observed runtime; 3.11 remains unverified.

`nomic-ai/modernbert-embed-base` encodes `search_document: ` plus the exact chunk text and
`search_query: ` plus a plain query. Its Sentence-Transformer package includes its own
normalization module; the stored output is also checked and normalized to float32 L2 units.
All special-token-inclusive inputs are audited against 8,192 tokens before encoding.
An overlength document or query fails explicitly. There is no truncation fallback.

`BAAI/bge-reranker-v2-m3` uses paired plain query and exact chunk text. Its tokenizer supports
8,192 tokens; this phase fixes a 2,048-token pair limit. All candidate pairs are checked
before inference. Outputs are raw classification logits without sigmoid. CUDA float32
is used for both models; only a CUDA OOM may reduce the batch size. Neither text nor
precision changes to fit memory. ModernBERT uses SDPA with reference compilation disabled
through its model configuration for compatibility with the Windows environment.

## Ranking and scores

- BM25 uses `rank_bm25.BM25Okapi`, k1=1.5, b=0.75, epsilon=0.25. It uses the library's
  Okapi IDF and negative-IDF floor unchanged. Unicode lowercasing and regex
  `[^\W_]+(?:[/-][^\W_]+)*` preserve AML/CFT, VASP, DeFi and hyphenated words.
  There is no expansion, stemming or relevance-driven tuning. Corpus statistics are
  fixed over all 603 chunks; constraints restrict eligible scores before selection.
- Dense retrieval uses full 768-dimensional float32 embeddings and FAISS `IndexFlatIP`.
  Inner products of unit vectors are cosine similarity. All eligible vectors are scored;
  exact full-index scores may be computed before applying eligibility, but top-K selection
  always occurs after eligibility. A separate NumPy matrix product is the exact oracle.
- Hybrid retrieval takes up to 50 eligible BM25 and 50 eligible dense hits. One-based
  reciprocal rank fusion sums `1/(60+rank)` per method. IDs are deduplicated; method ranks
  and individual contributions remain in each hybrid result. Scores are never added
  across lexical and cosine scales.
- Reranking scores only the first 50 hybrid candidates. It returns logits in descending
  order, then prior hybrid rank, then chunk ID for ties. K greater than candidate depth
  returns the available bounded candidates.

The common tie tolerance is 1e-6. Scores are sorted descending, grouped within tolerance
of each group's highest score, then ordered lexicographically by chunk ID. This avoids
a nontransitive pairwise near-equality comparator. Floating-point values precisely on
the tolerance boundary follow the represented numerical difference.

Score types are `BM25_SCORE`, `COSINE_SIMILARITY`, `RRF_SCORE` and `CROSS_ENCODER_LOGIT`.
None is an AML probability, calibrated confidence, criminal-risk score or legal conclusion.

## Metadata constraints

The API supports AND filters on authority, authority_type, jurisdiction, source_kind,
currentness, topic_tags (membership), procedural_status, source_id, publication_date
(exact value) and publication_date_state (KNOWN/UNKNOWN). Unknown fields fail.

Jurisdiction modes are ANY, STRICT and REQUESTED_PLUS_GLOBAL_STANDARD. Constrained modes
require an explicit requested jurisdiction. FATF stays GLOBAL_STANDARD and is never
relabeled US law. No jurisdiction is inferred from query text.

Version modes are ALL_VALID, CURRENT_ONLY, AS_OF_DATE_STRICT and
INCLUDE_HISTORICAL_COMPANIONS. CURRENT_ONLY requires the registry's
CURRENT_AS_OF_SNAPSHOT state and no explicit superseding source. Strict as-of requires a
known publication date no later than the cutoff, and records unknown-date exclusions.
It establishes documented publication availability only, not historical legal applicability.
Other modes retain UNKNOWN dates without freshness penalties. Companion/supersession
relationships remain unchanged in result metadata; including companions exposes their
IDs and permits historical rows, but does not force companion documents into a top-K list
or override explicit constraints. Source resolution is available by source_id filter.

Each query records initial and per-filter eligible counts, candidate counts and final count.
An empty eligible set returns EMPTY_ELIGIBLE_CORPUS without fallback to a wider corpus.
Section paths are optional HEURISTIC_METADATA; section filters are disabled. Physical
pages and citation anchors remain distinct from inferred document structure.

## Storage and cache integrity

The snapshot fingerprint binds the parent, configuration, model registry, embedding and
index manifests. The model registry pins complete file hashes. Local cache bindings include
all model and configuration inputs. Changed bindings fail closed; use a new version/path
for deliberate changes. Existing snapshots are never overwritten. Replay verifies and
reuses embeddings, FAISS, Chroma and the lexical token cache without model inference.
BM25's in-memory scoring object is reconstructed from the same exact verified corpus.

Local Chroma uses cosine space, supplied vectors, explicit `embedding_function=None` and
disabled optional telemetry. It stores IDs, canonical metadata JSON, anchor IDs and stable
scalar filters, with no document text. Chroma's cosine storage may renormalize supplied
vectors; absolute component tolerance is 1e-6, relative tolerance zero. The scientific
backend remains exact FAISS. Diagnostic Chroma parity requests all 603 IDs before the
shared final tie policy. This is not an ANN benchmark or a production scalability claim.

All text, embeddings, binary indexes, Chroma databases and lexical tokens stay under ignored
`data/knowledge/`. Tracked results contain only IDs, hashes, metadata, ranks and scores.
The strict versioned result schema is separate from the older text-bearing passage schema.
The implementation manifest binds final code, schemas and tracked evidence without changing
the previously frozen corpus or retrieval snapshot.

Structured OFAC snapshots are separate. `structured_reference` resolves an exact source
manifest or exact registered record ID and returns provenance/count/timestamp fields only.
There is no entity search, fuzzy matching, wallet matching or sanctions screening.

## Runtime and verification

Use `retrieval_session(rerank=True)` as a context manager to obtain an engine with the real
local query encoder and reranker. `engine.retrieve(query, method, k, ...)` supports bm25,
dense, hybrid and hybrid_reranked; CUDA resources are released on context exit.
Default validation is offline and checks tracked evidence; real-local validation also checks
model files, all local vectors/indexes and deterministic lexical/dense/hybrid replays.
`build_phase14_retrieval.py --real-local --offline-smoke` runs real model inference with
Python socket connects denied and Hugging Face offline flags enabled. This is not an OS
firewall or a claim that native-library networking was independently audited.

Tests use synthetic fixtures and optional installed backend libraries without downloads.
The eight fixed smoke strings are generic engineering inputs; no human rates their outputs.
No Recall@K, Precision@K, MAP, MRR, nDCG or superiority claim is produced. Latencies include
measured query encoding for dense/hybrid methods, with query encoding measured separately
and added to cached-vector scoring time. They are small-corpus engineering observations.

The pre-freeze development attempts encountered a model configuration argument error and
an overly strict bit-equality Chroma assertion. Neither changed model, precision, chunk text
or retrieval parameters. Successful embeddings were reused after the Chroma check was fixed.
Those early attempts predated the CLI activity recorder; their RAM peaks and total elapsed
times were not captured and must not be invented. Subsequent CLI activity records validate
against the existing experiment-result schema and record Python allocation peaks separately
from process RSS. Source dates, document rights and full semantic corpus review remain limited.
