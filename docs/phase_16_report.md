# Phase 16 — human relevance evaluation, Stage A

## 1. Phase status

**PHASE16_HUMAN_JUDGMENTS_REQUIRED. Stage A: ANNOTATION_REQUIRED.** No scientific task is complete. No human labels have been produced by Codex.

## 2. Exact P103-P108 scope

- P103 — Retrieval Relevance-Judgment Dataset: planned
- P104 — Multi-Annotator Retrieval Evaluation: planned
- P105 — Recall@K, Precision@K, MRR and nDCG Evaluation: planned
- P106 — Retrieval Query Sensitivity Testing: planned
- P107 — Knowledge-Corpus Version Sensitivity Testing: planned
- P108 — Explanation-Conditioned Retrieval Benchmark: planned

## 3. Frozen Phase 14/15 inputs

Phase15 query fingerprint e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7, frozen 2026-09-08T03:05:41.719863+00:00. 48 canonical queries, 18 base cases, 192 primary and 36 secondary saved runs. Phase13 corpus and Phase14 bindings verified unchanged. Historical validators retain LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE (P094+ progression), as recorded in phase_15_verification.md; no claim that they pass.

## 4. Human relevance protocol

Protocol fingerprint `7155775ed2c9cf1e2debfc0a6ccd6427e342535ee9eba893428147daa540ecab`; freeze `2026-09-08T11:45:25.371413+00:00`. Two independent humans annotate every item. Human attestation is auditable but cannot prove cognition or identity. All disagreement and X require human adjudication after agreement freezes.

## 5. Pool construction

734 immutable primary query-chunk pairs; 150 unique depth additions on 12 stratified queries; 362 sensitivity query-chunk pairs; 119 corpus-version additions. Total 1,365. Variant query IDs have separate judgments, with no assumed relevance transfer. Canonical/depth/version duplicates are deduplicated within the same query.

## 6. Relevance scale

0 NOT_RELEVANT, 1 RELATED_CONTEXT, 2 RELEVANT, 3 HIGHLY_RELEVANT, X rendering/context failure only. Binary threshold >=2; nDCG gains 0,1,3,7.

## 7. Annotator blinding

A whitelisted local package shows query, evidence, authority/title, date/currentness, procedural status and physical pages/heuristic sections. No method, rank, score, contribution, private chunk ID, ground-truth label, correctness or other annotator judgment. Hash order preserves the existing primary blinded order. Repository access itself is not access control; see guidelines.

## 8. Annotation workload

ANN_A 1,365; ANN_B 1,365; total 2,730. Observed judgments: zero. See phase_16_annotation_guidelines.md for exact launch/resume commands and ignored output paths.

## 9. Inter-annotator agreement

PENDING_HUMAN_JUDGMENTS. Tested synthetic primitives for exact/binary agreement, ordinal Krippendorff alpha with pooled marginal distances, quadratic kappa. The resume path freezes descriptive query-cluster bootstrap intervals and dataset/family confusion matrices before adjudication.

## 10. Adjudication

PENDING_HUMAN_JUDGMENTS. All differences and every X, including X/X, require a human. No machine adjudication. Original files are append-only and preserved; corrected versions require a documented new artifact.

## 11. Final qrels

NOT_CREATED. No empty or synthetic canonical qrels. Human-only freeze supports final ordinal/binary labels and preserved raw provenance; unresolved X blocks freezing.

## 12. Pool-depth audit

12 stable-hash/family-covered queries, four per dataset; ranks 6-10 from all methods, 150 additions. Trigger if >10% of additions are binary relevant OR >=4 audited queries have a new grade-3 chunk. A trigger blocks final P105 and requires full top-10 union deepening plus further human judgments.

## 13. BM25 results

NOT_EVALUATED_HUMAN_REQUIRED.

## 14. Dense results

NOT_EVALUATED_HUMAN_REQUIRED.

## 15. Hybrid RRF results

NOT_EVALUATED_HUMAN_REQUIRED.

## 16. Cross-encoder reranked results

NOT_EVALUATED_HUMAN_REQUIRED.

## 17. Recall/Precision/MRR/nDCG

K=1,3,5; MRR@5. Primary nDCG@5. POOLED_RECALL uses known judged relevant items, never exhaustive corpus recall. Null zero-denominator recall is excluded from macro and counted; zero-IDCG nDCG is 0 and counted. Short-list precision divides by K. Formula authority: phase16_protocol.yaml. Metric fixtures pass; no real effectiveness metrics were computed.

## 18. Dataset-stratified results

PENDING_HUMAN_JUDGMENTS. Separate Ethereum/Elliptic2/AMLSim results are required, with equal-query macro, medians and IQR. No cross-dataset family pairing.

## 19. Query-family results

P094/P095/P097/P098/P099 PENDING_HUMAN_JUDGMENTS. Capability asymmetry is retained.

## 20. Query sensitivity

24 variants of 12 stratified canonical queries: remove only the generic retrieval imperative, or reverse intact sentence clauses without changing decimals. No synonyms, facts or feature semantics added. Four methods, 96 run records. Canonical queries unchanged. P106 remains planned.

## 21. Corpus-version sensitivity

12 queries, 48 run records. Acquired v1 source_checksums, not intended source_ids, prove membership: 11 acquired sources including 2 structured OFAC snapshots; 125 narrative chunks, 118 eligible for the primary route versus 589 current eligible chunks. Canonical vectors reused; analysis-only subset FAISS and BM25 state; frozen parameters and reranker. This is source-membership sensitivity, not historical legal backtesting or model improvement. P107 remains planned.

## 22. Limited explanation-conditioned benchmark

P108: six paired Ethereum cases, P094 versus P097 for each method. LIMITED_COUNT_ONLY_EXPLANATION_BENCHMARK. No named behavioral semantics, no new SHAP, no causal crime claims. Metrics pending humans.

## 23. Secondary paired diagnostics

Predeclared: Ethereum P094/P099; Elliptic2 P094/P095 and P094/P099; AMLSim P095/P098. No cross-dataset comparisons or post-hoc family selection.

## 24. Retrieval-quality claims

None. Hypotheses remain unevaluated. Negative or null results must be reported. Later selection hierarchy: macro nDCG@5, pooled recall@5, MRR@5, then simpler method within preregistered absolute 0.01 effectiveness tolerance. No retriever selected.

## 25. Limitations

Incomplete pooled relevance; 48 small query groups; six-case paired subgroups; human subjectivity; unverified Ethereum feature semantics; synthetic AMLSim lane; heuristic sections and unknown dates; rights and source/DOI audit issues inherited. Stage B resumption code is tested on fixtures only. Final paired robustness tables, depth-expansion workload if triggered, scientific completion review and ledger promotion remain post-human work. Phase17 readiness cannot be granted by preparation code.

## 26. Compute

30 distinct secondary query encodes; 1,500 reranker pairs; embedding model residency 4.862s, reranker 321.235s; not CUDA-kernel-only measurements. Peak allocated bytes 2,342,817,280; OOM 0. Predictive inference/training/SHAP/calibration/source acquisition/reparse/downloads/embedding rebuild/canonical index rebuild/canonical reruns/LLM all 0. One analysis-only subset BM25 and FAISS build. Initial preparation completed but activity logging failed on null peak_vram; corrected cached replay passed without new model inference. Initial full-process RAM/runtime not recovered; component measurements are preserved, no invented values.

## 27. P103-P108 statuses

All remain planned. P096 remains partial. No P109+ work executed.

## 28. Ledger

P001-P200 unchanged: {'complete': 81, 'PARTIAL': 4, 'planned': 113, 'partial': 2}. Total 200. No ledger or generated-plan edits. Registered predictive datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph. Human collection is described in phase16_relevance_dataset_card.md.

## 29. Phase 17 readiness

BLOCKED_HUMAN_JUDGMENTS. P109 Open-Source and API-Based LLM Evaluation and later tasks remain unexecuted. Phase 1 itself implements no real data integration, training, retrieval index, generated report or dashboard; this work is separately scoped Phase16 annotation infrastructure.

## Verification and reproduction

See [exact checks](phase_16_verification.md). No full repository suite was run at the human gate.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,retrieval]"
.\.venv\Scripts\python.exe -m pytest tests/test_phase16.py -q
.\.venv\Scripts\python.exe scripts/validate_phase16.py
# Restore lawful frozen local corpus/models/caches at their checksum-bound paths.
.\.venv\Scripts\python.exe scripts/run_phase16_evaluation.py --prepare
.\.venv\Scripts\python.exe scripts/validate_phase16.py --real-local
```

Clean-clone commands are instructions, not an executed clean-clone test. Local package restoration is required once the protocol is frozen; do not overwrite or silently regenerate changed packages. Python 3.12 was used; Python 3.11 remains unverified. Everything remains unstaged/uncommitted.

[Created/changed files and repository tree](phase16_artifact_inventory.md).
