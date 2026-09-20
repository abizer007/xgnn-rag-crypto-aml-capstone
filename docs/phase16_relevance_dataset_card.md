# Phase16 relevance collection dataset card

Version: phase16-primary-judgment-pool-v1; Stage A, unjudged.

Phase15 query fingerprint e27ceaef4cf65d154f7aba6efe7d56ce7878ab7cafda9d1e3377cc0f536f17d7, frozen 2026-09-08T03:05:41.719863+00:00. 48 canonical queries, 18 base cases, 192 primary and 36 secondary saved runs. Phase13 corpus and Phase14 bindings verified unchanged. Historical validators retain LEGACY_PROGRESSION_GUARD_EXPECTED_FAILURE (P094+ progression), as recorded in phase_15_verification.md; no claim that they pass.

734 immutable primary query-chunk pairs; 150 unique depth additions on 12 stratified queries; 362 sensitivity query-chunk pairs; 119 corpus-version additions. Total 1,365. Variant query IDs have separate judgments, with no assumed relevance transfer. Canonical/depth/version duplicates are deduplicated within the same query.

ANN_A 1,365; ANN_B 1,365; total 2,730. Observed judgments: zero. See phase_16_annotation_guidelines.md for exact launch/resume commands and ignored output paths.

0 NOT_RELEVANT, 1 RELATED_CONTEXT, 2 RELEVANT, 3 HIGHLY_RELEVANT, X rendering/context failure only. Binary threshold >=2; nDCG gains 0,1,3,7.

A whitelisted local package shows query, evidence, authority/title, date/currentness, procedural status and physical pages/heuristic sections. No method, rank, score, contribution, private chunk ID, ground-truth label, correctness or other annotator judgment. Hash order preserves the existing primary blinded order. Repository access itself is not access control; see guidelines.

PENDING_HUMAN_JUDGMENTS. Tested synthetic primitives for exact/binary agreement, ordinal Krippendorff alpha with pooled marginal distances, quadratic kappa. The resume path freezes descriptive query-cluster bootstrap intervals and dataset/family confusion matrices before adjudication.

PENDING_HUMAN_JUDGMENTS. All differences and every X, including X/X, require a human. No machine adjudication. Original files are append-only and preserved; corrected versions require a documented new artifact.

K=1,3,5; MRR@5. Primary nDCG@5. POOLED_RECALL uses known judged relevant items, never exhaustive corpus recall. Null zero-denominator recall is excluded from macro and counted; zero-IDCG nDCG is 0 and counted. Short-list precision divides by K. Formula authority: phase16_protocol.yaml. Metric fixtures pass; no real effectiveness metrics were computed.

P108: six paired Ethereum cases, P094 versus P097 for each method. LIMITED_COUNT_ONLY_EXPLANATION_BENCHMARK. No named behavioral semantics, no new SHAP, no causal crime claims. Metrics pending humans.

Incomplete pooled relevance; 48 small query groups; six-case paired subgroups; human subjectivity; unverified Ethereum feature semantics; synthetic AMLSim lane; heuristic sections and unknown dates; rights and source/DOI audit issues inherited. Stage B resumption code is tested on fixtures only. Final paired robustness tables, depth-expansion workload if triggered, scientific completion review and ledger promotion remain post-human work. Phase17 readiness cannot be granted by preparation code.

Rights: no corpus text, private mappings or annotation notes in tracked outputs. All human inputs stay under ignored data/knowledge/phase16_annotations/. No external cloud service. Original text rights and metadata limitations are inherited unchanged. Practice consists of ten explicitly invented fixtures, never canonical qrels.
