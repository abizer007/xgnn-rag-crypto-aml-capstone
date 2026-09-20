# Phase 15C — capability-aware query benchmark

**QUERY-PATH-2 — READY_WITH_GRAPH_EXPLANATION_GAP. Phase 16 artifact readiness: READY.**

Legacy Phase13/14 validators conflict with ledger progression; their exact failures are reported separately. No blanket all-checks-pass claim.

Final verification: **448 passed, 4 warnings in 62.52 seconds** in the single full-suite
run. Format check: 183 files formatted; lint passes; strict mypy passes for 95 source
files. Master-plan, generated-plan, dataset, evidence and Phase11 validators pass;
Phase15 offline and real-local readiness validators pass. CPU smoke: 3 passed.
`git diff --check` passes. The three Phase13/14 validator invocations fail exactly
with `P094+ executed`; the Phase14 real-local gate passed before ledger promotion.
[Exact command outputs](phase_15_verification.md) distinguish every result.

Measured model-residency runtime: embedding 12.681 seconds, reranking 180.423 seconds
(193.104 seconds combined, not CUDA-kernel-only timing). Query encodes: 24; reranker
pairs: 1,627; result-cache hits: 118; OOM: 0. Prohibited canonical compute remains zero.

## 1. Scope resolution

AMLSim Phase7/8 scores were not restored. Phase6 was not substituted. New predictive inference: 0. The original preflight remains historical evidence; the user authorized raw/motif-only synthetic participation.

## 2. Phase14 immutability

25/25 bindings matched before and after retrieval. Snapshot parent b40d2fa2c56e9de273997aecc76c03a6e71117b862dac2ac02f26b6b24c3c713. No models, prefixes, indices, config, tokenizer or reranker parameters changed.

## 3. Base cases

Six per dataset, 18 distinct cases. Selection uses only saved inference-time evidence, MEDIUM_CAPACITY governance strata and salted stable hashes. No predictive labels or future relevance were used. AMLSim samples registered source-alert subgraphs, an explicit ascertainment limitation.

{
  "ethereum:TIER_A_PRIORITY_REVIEW": 2,
  "ethereum:TIER_C_LOW_CONFIDENCE_REVIEW": 2,
  "ethereum:TIER_D_DEPRIORITIZED": 2,
  "elliptic2:TIER_A_PRIORITY_REVIEW": 2,
  "elliptic2:TIER_B_REVIEW": 2,
  "elliptic2:TIER_C_LOW_CONFIDENCE_REVIEW": 1,
  "elliptic2:TIER_D_DEPRIORITIZED": 1,
  "amlsim:directed_cycle": 1,
  "amlsim:fan_in": 1,
  "amlsim:hub_and_spoke": 1,
  "amlsim:rapid_pass_through": 1,
  "amlsim:transfer_chain": 1,
  "amlsim:MULTI": 1
}

## 4. Capability matrix

{
  "ethereum": {
    "prediction": "SUPPORTED_SAVED",
    "raw_summary": "NOT_SUPPORTED_SEMANTICS_UNVERIFIED",
    "feature_explanation": "SUPPORTED_TREESHAP",
    "graph_explanation": "UNAVAILABLE_EVIDENCE_GATED",
    "motif": "NOT_ESTABLISHED",
    "confidence": "SUPPORTED_PHASE11"
  },
  "elliptic2": {
    "prediction": "SUPPORTED_SAVED",
    "raw_summary": "SUPPORTED_STRUCTURAL_ONLY",
    "feature_explanation": "UNAVAILABLE_SEMANTICS_LIMITED",
    "graph_explanation": "UNAVAILABLE_EVIDENCE_GATED",
    "motif": "NOT_ESTABLISHED",
    "confidence": "SUPPORTED_PHASE11"
  },
  "amlsim": {
    "prediction": "UNAVAILABLE_ARTIFACT_NOT_PERSISTED",
    "raw_summary": "SUPPORTED_SOURCE_STRUCTURE",
    "feature_explanation": "NOT_CANONICAL_FOR_THIS_LANE",
    "graph_explanation": "UNAVAILABLE_EVIDENCE_GATED",
    "motif": "SUPPORTED_SYNTHETIC",
    "confidence": "UNAVAILABLE_FOR_THIS_LANE"
  }
}

## 5. Query snapshot

ID: phase15-query-benchmark-v1-2026-09-08

Fingerprint: e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7

Freeze: 2026-09-08T03:05:41.719863+00:00. All retrieval timestamps follow this freeze. Invalid development freeze was archived before any retrieval.

## 6. Query families

Ethereum: 6 prediction / 6 explanation / 6 confidence. Elliptic2: 6 prediction / 6 raw structure / 6 confidence. AMLSim: 6 raw structure / 6 motif. Total 48. P095 Ethereum and prediction/confidence AMLSim are not applicable. Comparisons remain within dataset and case.

## 7. P096

Serializer/interface implemented and tested; canonical status UNAVAILABLE_EVIDENCE_GATED. Task remains partial conservatively; no actual graph evidence serialized. MDA-E remains GRAPH_VALUE_NOT_SUPPORTED. No graph explainer executed.

## 8. Explanation and structural semantics

Ethereum P097 renders zero feature names because all fields are SEMANTICS_UNVERIFIED. Top-five positive saved SHAP contributions remain structured; rendered count and caveat are a limited explanation condition, not behavioral explanation. Elliptic2 uses component counts only. AMLSim raw facts describe unioned saved match footprints; P098 appends at most three synthetic structural patterns. No motif is proof of laundering.

## 9. Confidence pairing

P099 appends saved review/confidence/abstention concepts to P094. P094 uses alert-threshold category, excluding confidence-bearing full tier names. Exact probabilities are structured, never compared across targets.

## 10. Query firewall and leakage

{
  "firewall": {
    "query_snapshot_frozen": true,
    "retrieval_executed_before_freeze": false,
    "future_relevance_judgments_accessed": false,
    "future_phase16_metrics_accessed": false,
    "retrieved_text_used_to_write_query": false,
    "ground_truth_predictive_label_used": false,
    "LLM_query_generation": false
  },
  "leakage": {
    "predictive_true_label": 0,
    "prediction_correctness": 0,
    "false_positive_false_negative": 0,
    "raw_private_ID": 0,
    "ethereum_address": 0,
    "elliptic2_component_ID": 0,
    "amlsim_account_ID": 0,
    "retrieved_document_title": 0,
    "retrieved_passage": 0,
    "future_relevance_label": 0
  }
}

## 11. Token audit

{
  "count": 48,
  "min": 28,
  "mean": 45.4375,
  "median": 41.5,
  "p95": 68.94999999999999,
  "max": 70,
  "maximum_allowed": 8192,
  "truncation_count": 0
}

Every actual reranker pair is audited with the pinned tokenizer; truncation count 0. Pair audits are persisted in retrieval results.

## 12. Primary benchmark

48 REGULATION_TYPOLOGY groups x BM25, Dense ModernBERT, Hybrid RRF, Hybrid RRF Cross-Encoder = 192 method runs, top20 each. No relevance interpretation or retrieval quality metrics.

## 13. Historical cases P100

18 fixed-baseline HISTORICAL_CASE groups, HYBRID_RRF_CROSSENCODER, top20. Outputs are HISTORICAL_CASE_CANDIDATE. Official DOJ membership is frozen; no confirmed case similarity claim.

## 14. Threat intelligence P102

18 fixed-baseline THREAT_INTELLIGENCE groups, HYBRID_RRF_CROSSENCODER, top20. Outputs are THREAT_INTELLIGENCE_CANDIDATE. Total primary + secondary: 84 query-route groups, 228 method runs.

## 15. Citation lineage

{
  "status": "READY",
  "queries": 48,
  "method_runs": 228,
  "parent_bindings_checked": 25,
  "orphan_ids": 0,
  "anchor_failures": 0,
  "source_checksum_mismatches": 0,
  "leakage_violations": 0
}

All original authority, jurisdiction, date/currentness, procedural status, source checksum and anchors are retained. Structured OFAC rows excluded; no sanctions screening.

## 16. Phase16 candidate pool and workload

{
  "status": "JUDGMENTS_NOT_STARTED",
  "judgment_count": 0,
  "query_groups": 48,
  "depth_per_method": 5,
  "theoretical_candidates": 960,
  "deduplicated_candidates": 734,
  "mean": 15.291666666666666,
  "median": 15.0,
  "p95": 17.0,
  "maximum": 17,
  "single_annotator_judgments": 734,
  "two_annotator_judgments": 1468,
  "private_manifest_path": "data/knowledge/phase15-query-benchmark-v1-2026-09-08/pool_private.json"
}

Top5 from each method, deduplicated by chunk ID per query. Annotator view hides method, rank and score; private contributor manifest stays under ignored data/knowledge. Judgment count: 0.

## 17. Hypotheses H15.1-H15.8

- H15.1: SUPPORTED_IMPLEMENTATION — Supported queries are deterministic and use inference-time evidence only.
- H15.2: SUPPORTED_IMPLEMENTATION — Real prediction baselines require no restoration of AMLSim outputs.
- H15.3: SUPPORTED_IMPLEMENTATION — Structural summaries assign no semantics to anonymous native fields.
- H15.4: SUPPORTED_IMPLEMENTATION — Saved Ethereum TreeSHAP conditions queries without recomputation or causal interpretation; unverified feature names are withheld.
- H15.5: SUPPORTED_IMPLEMENTATION — Registered AMLSim motifs remain synthetic structural indicators.
- H15.6: SUPPORTED_IMPLEMENTATION — Saved Phase11 governance conditions real-data queries without changing scores.
- H15.7: SUPPORTED_IMPLEMENTATION — Three source routes preserve citation lineage.
- H15.8: SUPPORTED_IMPLEMENTATION — Primary candidate pools are frozen before human judgments.

## 18. Claims C15-1-C15-6

- C15-1: The capability-aware benchmark uses existing evidence without reconstructing missing scores.
- C15-2: Ethereum prediction, limited count-only explanation and confidence variants share cases.
- C15-3: Elliptic2 prediction, structural and confidence variants share cases without native semantic invention.
- C15-4: AMLSim raw-footprint and motif queries form synthetic paired diagnostics.
- C15-5: Three routes reuse a single frozen retrieval stack with citation provenance.
- C15-6: Candidate pooling precedes relevance assessment.

Implementation only. No explanation, motif, confidence, hybrid or reranking superiority claim.

## 19. Compute

{
  "prohibited_compute": {
    "predictive_inference": 0,
    "training": 0,
    "SHAP": 0,
    "calibration": 0,
    "index_rebuilds": 0,
    "source_reparses": 0,
    "downloads": 0,
    "LLM": 0
  },
  "query_encodes": 24,
  "embedding_statistics": {
    "device": "cuda",
    "gpu": "NVIDIA GeForce RTX 4050 Laptop GPU",
    "torch": "2.8.0+cu128",
    "cuda_runtime": "12.8",
    "dtype": "float32",
    "batch_size": 4,
    "oom_count": 0,
    "backoffs": [],
    "model_calls": 1,
    "seconds": 12.68138509997516,
    "peak_allocated_bytes": 634603520,
    "peak_reserved_bytes": 645922816
  },
  "reranker_pairs_this_execution": 1627,
  "reranker_statistics": {
    "device": "cuda",
    "gpu": "NVIDIA GeForce RTX 4050 Laptop GPU",
    "torch": "2.8.0+cu128",
    "cuda_runtime": "12.8",
    "dtype": "float32",
    "batch_size": 1,
    "oom_count": 0,
    "backoffs": [],
    "model_calls": 1627,
    "seconds": 180.42253330000676,
    "peak_allocated_bytes": 2340162048,
    "peak_reserved_bytes": 2445279232
  },
  "cache_hits_this_execution": 118
}

Identical text and query/route/method caches are reused. Report generation invokes no model. Recorded run files include failures, commit, environment, elapsed time and resource peaks. Codex credits are not available as a task-specific measurement.

## 20. Limitations and source issues

Missing AMLSim scores; unavailable graph evidence; unverified Ethereum/anonymous Elliptic2 semantics; synthetic-only motifs; saved-footprint scope; source-alert population; limited count-only explanation contrast; no judgments or quality metrics. Phase3 manifest byte checksum discrepancy remains PENDING_VERIFICATION; saved match payload/source/config checks pass. Source rights, publication-date and structural metadata limitations remain. See SRC-PHASE15C-001 through 004.

## 21. P094-P102 and ledger

{
  "tasks": {
    "P094": "complete",
    "P095": "complete",
    "P096": "partial",
    "P097": "complete",
    "P098": "complete",
    "P099": "complete",
    "P100": "complete",
    "P101": "complete",
    "P102": "complete"
  },
  "P001_P200": {
    "complete": 81,
    "PARTIAL": 4,
    "planned": 113,
    "partial": 2
  }
}

P001-P200 remain exactly once; no renumbering. Registered datasets unchanged: elliptic, elliptic_plus_plus, amlsim, ibm_aml_synthetic, elliptic2, ethereum_fraud, amlworld, ieee_cis, paysim, yelpchi, amazon_fraud_graph.

## 22. Phase16 readiness and boundary

READY for the explicitly limited frozen benchmark. P103 Retrieval Relevance-Judgment Dataset; P104 Multi-Annotator Retrieval Evaluation; P105 Recall@K, Precision@K, MRR and nDCG Evaluation; P106 Retrieval Query Sensitivity Testing; P107 Knowledge-Corpus Version Sensitivity Testing; P108 Explanation-Conditioned Retrieval Benchmark remain planned and unexecuted.

## 23. Repository artifacts

src/cetra_aml/knowledge/query_{benchmark,execution,validation,reporting}.py
src/cetra_aml/schemas/phase15_artifact.schema.json
scripts/{build_phase15_queries,validate_phase15}.py
tests/test_phase15.py
knowledge_registry/phase15_{cases,queries,retrieval_routes,templates,query_snapshot}.json
evaluation_registry/phase15_* and phase16_candidate_pool_manifest.json
docs/{retrieval_query_contract,phase_15_report,phase_15_verification}.md
research_registry/source_audit.yaml
planning/master_work_breakdown.yaml
docs/master_execution_plan.md (generated)

Existing dirty work is preserved. Everything remains unstaged and uncommitted.

## 24. Reproduction and verification

With transferred worktree changes and dev/retrieval dependencies installed: `.\.venv\Scripts\python.exe -m pytest tests/test_phase15.py`; `scripts/validate_phase15.py` for tracked/offline validation. Restore lawful private artifacts listed in phase15_cases source_bindings and Phase14 manifests for `scripts/build_phase15_queries.py --real-local --run-primary --run-secondary-routes`, then `--build-phase16-pool`, then `scripts/validate_phase15.py --real-local --require-ready`. Existing valid caches are reused. Exact final commands/results are in phase_15_verification.md. No clean-clone execution is claimed. Phase1 itself implements no real data integration, training, retrieval index, generated report or dashboard. No investigator report or dashboard was generated here.
