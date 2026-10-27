# Project evolution

This document is a navigation layer over the historical phase reports and machine-readable registries. It does not rewrite their claims or task states.

## 1. Foundation and research contracts

**Objective:** define a leakage-aware, uncertainty-aware AML research program before implementation.

**Work:** created the canonical P001–P200 ledger, schemas, dataset/source registries, evaluation contracts, responsible-use rules, deterministic seed utilities, and offline quality gates.

**Evidence/status:** the ledger now records 117 `complete`, 4 `PARTIAL`, 58 `partial`, and 21 `planned` tasks. Phase 1 itself remains contracts-only; later work does not retroactively change that statement.

**Remaining limits:** task completion is evidence-bound; partial/planned tasks cannot be promoted through documentation.

Sources: [research contract](research_contract.md), [canonical plan](canonical_200_point_plan.md), and [generated execution plan](master_execution_plan.md).

## 2. Dataset adapter and provenance architecture

**Objective:** support multiple financial/graph datasets without erasing their different prediction units.

**Work:** implemented 11 dataset records and adapters, dataset cards, raw-schema checks, checksum inventories, target contracts, split protocols, and explicit access/licence states.

**Problems/corrections:** unavailable sources, contradictory Ethereum duplicate rows, incomplete IEEE-CIS acquisition, large Elliptic2 storage, and pending dataset terms were registered rather than silently repaired.

**Status:** Elliptic, the Elliptic++ transaction view, Ethereum, Elliptic2, AMLSim examples, YelpChi, and Amazon have bounded prepared/readiness paths; other integrations remain partial or blocked.

Source: [dataset guide](research/DATASET_GUIDE.md).

## 3. Leakage-safe graph, feature, temporal, and motif views

**Objective:** ensure preprocessing and graph visibility follow split and time boundaries.

**Work:** added training-fitted normalization/imputation, immutable split indices, directed graph construction, structural/temporal features, causal event histories, motif roles, subgraph views, no-edge views, and registered shuffled controls.

**Problems/corrections:** source-aggregated feature semantics and strict temporal safety were treated explicitly; unknown labels were never coerced to benign.

**Status:** implemented with dataset-specific contracts; not every view is available for every dataset.

Sources: [data protocol](data_protocol.md), [leakage controls](leakage_controls.md), and [graph construction](graph_construction.md).

## 4. Baseline, graph, and temporal models

**Objective:** compare strong feature methods with static and temporal graph candidates.

**Work:** implemented classical baselines, MLP, GCN, GraphSAGE, GAT/GIN candidates, temporal encoders, configuration fingerprints, firewalls, and replayable evaluation records.

**Problems/corrections:** later audits found that some historical GCN materialization paths did not meet the strict scope required for the final comparison.

**Status:** broad development evidence exists across several datasets; final focused conclusions use corrected Elliptic GCN records and must not be generalized to every GNN or period.

## 5. CETRA-MoTIF

**Objective:** fuse causal temporal events, bounded local subgraphs, motif roles, and typed relations.

**Work:** implemented Motif-Temporal Interaction Fusion with gated channel fusion, motif-aware pooling, transaction/subgraph/typology heads, camouflage consistency, and cross-scale objectives.

**Problems/corrections:** GPU/runtime and training-path issues were diagnosed in Phase 25B; Phase 25C ran corrected native five-seed experiments and ablations.

**Evidence:** 35 corrected successful runs; full inverse-frequency model mean validation AP 0.667736 on the controlled AMLSim split.

**Limitations:** synthetic validation evidence, no cross-dataset superiority or operational claim.

Sources: [architecture](cetra_motif_architecture.md) and [Phase 25C reports](phase25/phase25c_completion_report.md).

## 6. CETRA-RARE

**Objective:** improve rare-event ranking within the CETRA-MoTIF backbone.

**Work:** added rarity-aware focal loss, bounded structure-aware hard negatives, ranking preservation, separation diagnostics, and matched baseline controls.

**Evidence:** original five-seed mean validation AP 0.727044 versus 0.667736 inverse-frequency BCE; paired difference +0.059308, positive in all five original matched seeds.

**Problem/correction:** a longer matched comparison was prepared but did not complete. The repository explicitly withholds a confirmed extended superiority claim.

**Status:** original controlled development comparison complete; extended result inconclusive.

Sources: [architecture](cetra_rare_architecture.md) and [extended status](phase25/phase25e_extended_rare_benchmark.md).

## 7. CETRA-GUARD and graph-utility controls

**Objective:** test graph evidence as a conservative correction to a strong feature model.

**Work:** implemented earlier-only cross-fitting, reliability features, a bounded residual gate, exact feature fallback, a no-harm training pressure, and real/no-edge/shuffled falsification.

**Evidence:** development studies did not show that real topology reliably beats controls or that GUARD exceeds the feature expert.

**Status:** candidate combination with novelty pending verification; no operational protection guarantee.

Source: [CETRA-GUARD architecture](cetra_guard_architecture.md).

## 8. Explainability

**Objective:** inspect feature and graph-model behavior without presenting sensitivity as causality.

**Work:** implemented TreeSHAP for a frozen Ethereum HGB and bounded GraphSAGE receptive-field occlusion with deletion/insertion, random baselines, feature occlusion, and stability checks.

**Evidence:** the Phase 25 graph study covered 20 validation cases. Mean deletion advantage was 0.013947 but positive in only 2/20 cases.

**Limitations:** anonymous features, overlapping small contexts, no validated semantic explanation, no causal claim.

Sources: [Phase 9A](phase_9a_report.md) and [Phase 25E](phase25/phase25e_explainability_evidence.md).

## 9. Retrieval, RAG, and grounded-report contracts

**Objective:** connect predictions and explanations to versioned AML evidence with citation provenance.

**Work:** built source/chunk registries, parsing, structured and semantic retrieval, context packing, citation/claim schemas, report safety controls, and blinded judgment packages.

**Evidence:** 48 queries, 228 method/query records, 4,398 hits, 155 unique chunks, 14 sources, and complete structural citation lineage.

**Problems:** human judgments are incomplete; six canonical real-report attempts produced no outputs because of local resource and authorized-provider constraints.

**Status:** retrieval infrastructure implemented; relevance and semantic grounding incomplete; generated-report evaluation blocked.

Source: [Phase 25E retrieval status](phase25/phase25e_retrieval_and_grounding.md).

## 10. Investigator dashboard

**Objective:** expose saved graph, risk, explanation, evidence, report, workflow, and audit artifacts to an investigator-facing UI.

**Work:** implemented a loopback-only Streamlit app, checksum-gated loading, bounded graph/timeline views, feedback, review state, redacted exports, theme/settings/cache modules, and read-only Phase 25 scientific-status integration.

**Problems/corrections:** UI fixtures are explicitly separated from real evidence; missing reports or qrels remain unavailable rather than synthesized.

**Status:** functioning research UI with fixture and saved-case modes; no production security, real-time monitoring, autonomous investigation, or completed usability validation.

Source: [dashboard guide](components/INVESTIGATOR_DASHBOARD.md).

## 11. Scientific evaluation rehabilitation

**Objective:** reconcile broad development work with reproducible, claim-bound evidence.

**Work:** replayed saved predictions, added multi-seed and robustness studies, audited failed/incomplete runs, and separated incompatible targets. Phase 25 then tightened scientific scope around Elliptic.

**Problem identified:** historical GCN development records were not adequate for the final strict matched comparison.

**Correction:** new strict-scope GCN real/no-edge/shuffled runs were trained and audited. They supersede historical GCN development values only for the final matched manuscript comparison; historical evidence is preserved.

Sources: [corrected GCN benchmark](phase25/phase25h_corrected_gcn_benchmark.md) and [preparation audit](phase25/phase25h_independent_preparation_audit.md).

## 12. Freeze, authorization, and retrospective assessment

**Objective:** prevent further selection against the historically exposed assessment interval and execute the frozen comparison only with genuine authorization.

**Work:** froze protocol dependencies, registered 31 model identities, validated an owner authorization, executed steps 42–49, and committed predictions/receipts/aggregates without recovery.

**Evidence:** 8,841 rows, 408 positives, 31/31 runs, seven families, and independent recomputation with zero unverified calculations.

**Permanent limitation:** `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

**Public privacy correction:** the raw authorization receipt stays local; only schemas, code, aggregate verification, and a [sanitized summary](research/AUTHORIZATION_SUMMARY.md) are released.

Sources: [post-assessment verification](phase25/phase25h_post_assessment_verification.md) and [research results](research/RESEARCH_RESULTS.md).

## 13. Publication package and capstone delivery

**Objective:** produce a focused empirical paper and preserve the broader capstone record.

**Work:** created a Springer-format LaTeX package, eight figures, six tables, bibliography, claim-to-evidence audits, PDF, broad capstone report sources, and presentation assets.

**Status:** technically compiled; human author, supervisor, venue, ethics/funding/conflict, similarity, and submission review remain outstanding. No acceptance or publication is claimed.

**Public-release correction:** university DOCX/PDF files with student identifiers/signature fields and duplicate build/archive material remain local.

Source: [publication index](publications/README.md).

## 14. Current release boundary

This GitHub release publishes source, tests, schemas, aggregate evidence, selected figures, manuscript source/PDF, and human-readable research guides. It excludes raw/proprietary data, checkpoints, private predictions, vector indexes, authorization identifiers, university identity/signature documents, third-party source PDFs, caches, and duplicate ZIP bundles.

The release does not start a new experimental phase or alter frozen scientific results.
