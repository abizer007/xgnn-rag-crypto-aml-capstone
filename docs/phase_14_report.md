# Phase 14 — Retrieval infrastructure and baseline development

**RETRIEVAL-PATH-1 — BASELINE_STACK_READY.** P084–P093 have real-local implementation evidence. This establishes engineering readiness only; retrieval quality has not been evaluated.

## 1. Task status

| Task | Canonical wording | Status |
|---|---|---|
| P084 | Sentence-Transformer Embedding Pipeline | complete |
| P085 | FAISS Vector Index Development | complete |
| P086 | ChromaDB Vector Index Alternative | complete |
| P087 | BM25 Lexical Retrieval Baseline | complete |
| P088 | Dense Semantic Retrieval Baseline | complete |
| P089 | Hybrid Lexical-Semantic Retrieval | complete |
| P090 | Metadata-Filtered Retrieval | complete |
| P091 | Jurisdiction-Aware Retrieval | complete |
| P092 | Date- and Version-Aware Retrieval | complete |
| P093 | Cross-Encoder Reranking | complete |

## 2. Parent corpus

Snapshot: `phase13-normalized-corpus-v1-2026-09-06`. Fingerprint: `5baaa3694d50a0ee77d420e5777af5c0449760979dbd3ff42530d8cac29637dd`.
16 narrative documents, 603 chunks, 3,682 anchors; 182,468 narrative words, calculated from the authoritative document manifest. Two separate OFAC snapshots contain 19,810 structured records. Source reparse count: 0.

Mechanical citation safety is preserved. Full PDF structural fidelity and semantic/human review remain limited.

## 3. Frozen retrieval snapshot

ID: `phase14-retrieval-v1-2026-09-06`.
Fingerprint: `b40d2fa2c56e9de273997aecc76c03a6e71117b862dac2ac02f26b6b24c3c713`.
Config fingerprint: `87f43467aec8ae0130d6d618ab6b9e016bb7d287c2ec8b039401eaae3b6471a3`.
Model/config binding: `af38422525e52ef705d85437908c9286622ba45fd9c1883b6b5699f3aac091e0`.
Freeze timestamp: `2026-09-06T12:20:18.905009+00:00`. Final implementation and supplemental evidence are separately bound by `evaluation_registry/phase14_implementation.json`.

## 4. Embedding model

`nomic-ai/modernbert-embed-base` at `d556a88e332558790b210f7bdbe87da2fa94a8d8`; apache-2.0; 8,192 tokens; 768 dimensions; CUDA float32, batch size 4.
Document prefix `search_document: `; query prefix `search_query: `. Exact text follows the prefix.
[Pinned official model card](https://huggingface.co/nomic-ai/modernbert-embed-base/blob/d556a88e332558790b210f7bdbe87da2fa94a8d8/README.md). Config, tokenizer and every downloaded file are checksum-registered.

## 5. Token audit

| Minimum | Mean | Median | P95 | Maximum | Truncated |
|---:|---:|---:|---:|---:|---:|
| 8 | 437.386401 | 544.0 | 820.600 | 1249 | 0 |

Counts include prefix and special tokens. Inputs exceeding the model limit fail explicitly.

## 6. Embedding build

Expected/actual: 603/603. NaN/Inf/zero vectors: 0/0/0. Float32 persisted with L2 normalization. Embedding SHA-256: `1cb8f48325f8f0f8025ed4477a04cf9b1955e587a72d82f39f43b6651556be01`.
Encoding: 23.528250 seconds; 25.629 chunks/sec. GPU: NVIDIA GeForce RTX 4050 Laptop GPU; torch 2.8.0+cu128, CUDA 12.8.
Peak allocated/reserved VRAM: 827.317/970.000 MiB. OOM count: 0. Repeated small-sample maximum absolute difference: 0.0.
The model package already normalizes embeddings: measured output norms before the pipeline's additional normalization are mean 1.0, min 0.9999998807907104, max 1.0000001192092896. Final maximum norm error: 1.1920928955078125e-07.

## 7. FAISS

IndexFlatIP, cosine via normalized inner product, 603 vectors × 768 dimensions. Independent NumPy top-10 mismatches: 0 across 8 fixed queries. SHA-256: `32db7b9d9b55062d6c78c8d77934c0bd021fdcc3c6356723cac9352d0661b174`. Size: 1,852,461 bytes. Registered index write/reuse duration: 0.045413 seconds (the successful resume reused the existing index).

## 8. Chroma

Persistent local collection count: 603. Embedding function: None; supplied canonical vectors only; no documents stored. Cosine metric. Recorded local size: 7,309,476 bytes.
Metadata fields: source_id, source_sha256, metadata_json, anchor_ids_json, authority, authority_type, jurisdiction, source_kind, publication_date, currentness, procedural_status.
All IDs and metadata survive; component differences are bounded at absolute 1e-6 after Chroma cosine normalization. Eight queries each have 10 valid hits and 100% top-10 ID overlap with exact FAISS. Diagnostic Chroma queries request all 603 candidates before shared deterministic tie ordering; this is not an ANN benchmark.

## 9. BM25

rank_bm25.BM25Okapi, k1=1.5, b=0.75, epsilon=0.25. Unicode lowercase tokenizer preserves slash acronyms and hyphenated words. Vocabulary 8,479; tokens 184,363; mean document length 305.742952.
Fingerprint: `ea726982896b0d3f2137659bf988c3ba87da4b2c23d13b46088f74edb5eeabe1`. Corpus-wide IDF/length statistics remain fixed when filtering; parameters are not tuned.

## 10. Dense API

Plain query + positive K + optional explicit constraints returns ranked IDs, cosine score type, source checksum, anchor IDs and unchanged metadata. The real query encoder checks length before encoding. FAISS scores all eligible candidates before top-K selection. Repeat outputs are deterministic under registered tolerance.

## 11. Hybrid

RRF constant 60. Up to 50 BM25 plus 50 dense candidates; one-based rank contributions, union deduplication, then deterministic ordering. Method ranks and contributions remain available in results. Raw score scales are never added.

## 12. Metadata filters

AND filters: authority, authority_type, jurisdiction, source_kind, currentness, topic_tags, procedural_status, source_id, publication_date and publication_date_state. Synthetic lowest-global-score fixtures prove eligibility precedes top-K. Empty sets return EMPTY_ELIGIBLE_CORPUS; no broadening fallback. Real offline smoke also validates composed constraints and filter traces.

## 13. Jurisdiction

ANY, STRICT and REQUESTED_PLUS_GLOBAL_STANDARD are tested. Explicit requested jurisdiction is mandatory for constrained modes. FATF remains GLOBAL_STANDARD, separate from US_FEDERAL. No query-text jurisdiction inference.

## 14. Dates and versions

ALL_VALID, CURRENT_ONLY, AS_OF_DATE_STRICT and INCLUDE_HISTORICAL_COMPANIONS are supported. Strict historical search excludes unknown publication dates and future publications; exclusion counts are retained. Currentness follows the registry, not guessed freshness. Historical results retain companion and supersession links. Companion links do not force documents into top-K or override filters. Source publication availability is not proof of historical legal applicability.

## 15. Cross-encoder

`BAAI/bge-reranker-v2-m3` at `953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e`; apache-2.0; tokenizer support 8,192, configured pair limit 2,048 tokens. [Pinned official card](https://huggingface.co/BAAI/bge-reranker-v2-m3/blob/953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e/README.md).
Hybrid top 50, 8 queries = 400 candidate pairs; raw logits, CUDA float32 batch 1. Truncation 0; maximum observed pair length 1312. Runtime 35.426041 seconds, 11.291 pairs/sec including retrieval orchestration. Peak allocated/reserved VRAM 2254.338/2354.000 MiB. OOMs 0.

## 16. Citation lineage

Orphan retrieval IDs: 0. Anchor resolution failures: 0. Every returned source checksum, anchor list, authority, jurisdiction, dates and procedural status matches Phase 13 metadata. No evidence text is copied into tracked retrieval outputs.

## 17. Engineering performance

| Method | Median seconds | P95 seconds | Candidate policy |
|---|---:|---:|---|
| bm25 | 0.009979 | 0.010912 | 603 eligible scores before top-K |
| dense | 0.034747 | 0.109261 | 603 eligible scores before top-K |
| hybrid | 0.038513 | 0.113475 | top 50 + top 50 union |
| hybrid_reranked | 4.401420 | 5.229856 | hybrid top 50 |

Dense/hybrid timings add separately measured query encoding to cached-vector scoring time. Reranker timings include that same encoding estimate. Eight generic strings, no quality labels, no claim of production scalability. Backend parity is 8/8 with zero oracle mismatches and full top-10 ID agreement.

## 18. Retrieval firewall

Future Phase 15 queries accessed: false. Future Phase 16 judgments accessed: false. Configuration freeze timestamp `2026-09-06T12:20:18.905009+00:00`. No risk scores, SHAP, transaction features or model-conditioned queries influence this stack.

## 19. Hypotheses

H14.1–H14.6: SUPPORTED_IMPLEMENTATION. These cover complete embeddings, exact oracle parity, common citation universe, deterministic constraints, bounded reranking and pre-judgment freeze. See `evaluation_registry/phase14_hypotheses.yaml`.

## 20. Research claims

C14-1–C14-6: SUPPORTED_IMPLEMENTATION only. No retrieval superiority, AML detection improvement, investigator usefulness or grounded-generation claim. See `evaluation_registry/research_claims_phase14.yaml`.

## 21. Limitations and unresolved sources

No relevance judgments or retrieval-quality metrics. Section coverage 85.24046434494196% is heuristic; publication-date coverage 60.69651741293532% is incomplete. Only 603 chunks and generic pretrained models. Structured OFAC records are excluded. No sanctions matching, LLM, RAG narrative or dashboard. Human corpus review, document redistribution review and pre-existing academic DOI/title issues remain unresolved. P066 and prior model/graph limitations remain unchanged.

Development encountered two failed build attempts: a ModernBERT configuration keyword was passed at the wrong layer, then Chroma cosine renormalization failed an overstrict equality assertion. Both are fixed; model/precision/text/config were unchanged. Those early attempts predated the activity recorder; total elapsed times and RAM peaks are UNAVAILABLE. No measurement is invented. Canonical component timing and CUDA peaks are recorded; successful resumed build, offline smoke and cached replay have schema-valid activity records.

Current runtime is Python 3.12.14, not independently tested Python 3.11. Dependency additions preserve torch 2.8.0+cu128, NumPy 1.26.4 and scikit-learn 1.9.0. Chroma native networking is not independently OS-firewalled; Python socket blocking and offline model flags passed.

## 22. Compute and efficiency

Source reparse 0; predictive inference/training 0; LLM calls 0. Model downloads: embedding 1, reranker 1. Canonical successful embedding component: 11 encode calls (full corpus, 2 repeat samples, 8 smoke queries); canonical reranker: 400 batch-1 calls. Additional network-disabled verification uses 12 query encodes and 100 reranker pairs. No model redownload. Two successful model-executing processes cover canonical embedding and canonical reranking, plus the offline verification process. Cached replay executes 0 model calls. Full pytest executions: exactly 1 (424 passed, 1 metric-registry reference failure, 4 existing warnings). The registry defect was fixed; 12 affected contract/registry tests subsequently passed. The full suite was not repeated. Codex credit usage is not measured.

## 23. Decision

**RETRIEVAL-PATH-1 — BASELINE_STACK_READY.** Phase 15 may begin under its own task boundary; none of its tasks ran here.

## 24. Ledger and datasets

P001–P200 exact counts: `{'complete': 73, 'PARTIAL': 4, 'planned': 122, 'partial': 1}`. Total 200. P009/P010/P013/P014 remain PARTIAL; P066 remains partial. Graph-explainer tasks remain planned/evidence-gated.
Registered predictive datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph. The knowledge corpus is infrastructure, not a new predictive dataset.

## 25. Phase 15 next tasks — not executed

- P094 — Prediction-Only Retrieval Query Baseline (planned)
- P095 — Raw Transaction-Summary Query Baseline (planned)
- P096 — Graph-Explanation Serialization (planned)
- P097 — Explanation-Conditioned Structured Query Generation (planned)
- P098 — Motif-Aware Retrieval Query Generation (planned)
- P099 — Confidence-Aware Retrieval Query Generation (planned)
- P100 — Similar Historical-Case Retrieval (planned)
- P101 — Regulation and Typology Retrieval (planned)
- P102 — Threat-Intelligence Retrieval (planned)

## 26. Verification and reproduction

See [exact command/results log](phase_14_verification.md). Targeted Phase 14 and affected Phase 13 tests passed before final verification. The full suite runs once. Model acquisition is the only required network step; clean clones can validate tracked evidence and run synthetic tests without corpus files.

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev,knowledge,retrieval,phase4,phase5,phase6,phase7,phase8,explainability]"
.venv/Scripts/python.exe -m pytest tests/test_phase14.py -q
.venv/Scripts/python.exe scripts/validate_phase14.py
# For CUDA inference, provision the recorded CUDA torch build; preserve the pinned versions.
.venv/Scripts/python.exe scripts/build_phase14_retrieval.py --real-local --acquire-models
# Restore lawful Phase 13 and frozen Phase 14 local artifacts at their manifest paths/checksums.
.venv/Scripts/python.exe scripts/validate_phase14.py --real-local --require-ready
.venv/Scripts/python.exe scripts/build_phase14_retrieval.py --real-local
.venv/Scripts/python.exe scripts/build_phase14_retrieval.py --real-local --offline-smoke
```

Clean-clone installation commands are reproduction instructions, not claims that they were executed. The immutable snapshot deliberately rejects missing/changed canonical caches; exact replay requires restoration of the registered local artifacts. The first build is implemented, but rebuilding changed numerical artifacts into a new version currently requires an explicit code/config version change. No restricted binary or model weight is tracked.

## 27. Major repository changes

```text
src/cetra_aml/knowledge/
  retrieval.py                 # common API, BM25, exact FAISS, RRF and constraints
  retrieval_models.py          # local CUDA inference and explicit length checks
  retrieval_build.py           # corpus reuse, caches, Chroma, runtime and build
  retrieval_validation.py      # schemas, integrity, firewall and replay
  corpus_quality.py            # evidence-gated Phase 14 ledger progression
src/cetra_aml/schemas/phase14_{result,artifacts}.schema.json
scripts/{build_phase14_retrieval,validate_phase14}.py
tests/test_phase14.py
configs/retrieval/phase14.json
knowledge_registry/phase14_{models,embeddings,indices,retrieval_snapshot}.*
knowledge_registry/history/phase13_corpus_quality.py.txt
evaluation_registry/phase14_* and research_claims_phase14.yaml
docs/{phase_14_report,phase_14_verification,retrieval_contract}.md
planning/master_work_breakdown.yaml -> docs/master_execution_plan.md
data/knowledge/phase14-*/      # local ignored files only
```

Shared updates: optional retrieval dependency group; central engineering metric registry; ledger/generated plan; source audit; project status and README pointers. Existing dirty work is preserved. Nothing staged, committed or pushed. Phase 1 itself implements no real data integration, training, retrieval index, generated report or dashboard; later-phase implementations have separate evidence.

## 28. Authoritative handoff

- [Retrieval contract](retrieval_contract.md)
- [Frozen configuration](../configs/retrieval/phase14.json)
- [Snapshot](../knowledge_registry/phase14_retrieval_snapshot.json)
- [Model registry](../knowledge_registry/phase14_models.yaml)
- [Embedding manifest](../knowledge_registry/phase14_embeddings.json)
- [Index manifest](../knowledge_registry/phase14_indices.json)
- [Engineering evidence](../evaluation_registry/phase14_evidence.json)
- [Firewall](../evaluation_registry/phase14_retrieval_firewall.yaml)
- [Hypotheses](../evaluation_registry/phase14_hypotheses.yaml)
- [Claims](../evaluation_registry/research_claims_phase14.yaml)
- [Validator](../scripts/validate_phase14.py)

## Final verification outcome

Repository-wide format (174 files), lint and strict mypy (91 source files) passed.
The one full pytest invocation returned 424 passed and one missing metric-registry reference
failure. Four engineering metric definitions and two regression tests resolved it; all 12
affected plan/registry tests passed afterward. The initial failed result remains in the log.
The full suite was not rerun. The 50 Phase 14 targeted tests passed before the full gate.
CPU smoke: 3 passed. Master plan, generated-plan consistency, all 11 dataset records,
evidence matrix, Phase 11, Phase 12 ready gate, Phase 13, and both tracked/offline and
real-local Phase 14 ready validations passed. Final git diff --check passed; staged diff is empty.
No Python 3.11 check, relevance evaluation, predictive research experiment, calibration run,
source acquisition/reparse, LLM generation or dashboard work ran in this phase.

No canonical retrieval infrastructure blocker remains for Phase 15 on this machine.
Other environments must lawfully restore the local artifacts and provision the pinned CUDA
runtime before real-local readiness can pass. Version-aware queries must retain the
registered date and structure limitations.
