# Phase 23 — Publication artifacts and reproduction handoff

## 1. Phase23 decision

PUBLICATION-PATH-1 — PUBLICATION_ARTIFACTS_AND_REPRO_PACKAGE_READY_WITH_SCIENTIFIC_BLOCKERS_DISCLOSED. Readiness is conditional on the final strict validators recorded below. This is a phase engineering report, not a paper or final capstone manuscript.

## 2. Scientific/publication boundary

CORE_RESEARCH_RESULTS_READY_FOR_PUBLICATION_ARTIFACTS = true. PUBLICATION_ARTIFACTS_READY = true after successful validation. FULL_PROJECT_SCIENTIFIC_READY = false. FULL_SCIENTIFIC_EVIDENCE_COMPLETE = false. Phase1 itself implemented no real data integration, training, retrieval index, generated report or dashboard; later authorized phases supplied frozen evidence. Phase23 adds publication projections only.

## 3. Upstream blockers

Phase16: incomplete human relevance judgments, no completed qrels/canonical retriever. Phase17: Qwen real-context resource failure, no real grounded reports. Phase18: no real semantic-support labels or blinded human report assessment. Phase21: inductive, cross-dataset, Bitcoin-to-Ethereum and RAG/report evaluation unavailable. Phase22: absent P172/P176/P177 components, unresolved P178 contract and P180-P184 upstream blockers. P170 removes only direct temporal fusion; P174 masks relation values; P175 removes only subgraph BCE.

## 4. P186-P193 exact scope and acceptance

- **P186 — Automatic Research Table Generation**: complete. The deliverable for 'Automatic Research Table Generation' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P187 — Automatic Figure and Graph Generation**: complete. The deliverable for 'Automatic Figure and Graph Generation' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P188 — Failure-Case Catalogue**: complete. The deliverable for 'Failure-Case Catalogue' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P189 — Model Card Creation**: complete. The deliverable for 'Model Card Creation' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P190 — Dataset Card Finalization**: complete. The deliverable for 'Dataset Card Finalization' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P191 — Knowledge-Corpus Card Creation**: complete. The deliverable for 'Knowledge-Corpus Card Creation' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P192 — Responsible-Use Documentation**: complete. The deliverable for 'Responsible-Use Documentation' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.
- **P193 — Reproducibility Package**: complete. The deliverable for 'Reproducibility Package' is versioned, reproducible, reviewed and linked to artifact evidence. No dataset, model, result, corpus, index, report or dashboard is falsely represented.

## 5. Publication manifest

[Manifest](../publication_registry/phase23_publication_manifest.yaml): 16 tables, 10 figures, 60 model/configuration/split cards, 11 dataset cards, 1 corpus card, plus failure catalogue, responsible-use documentation and metadata-only reproduction package. Model cards are configuration/task-specific; no universal CETRA model is claimed.

## 6. Automatic tables

| Artifact | Sources | Formats | Status |
|---|---|---|---|
| [dataset_matrix](../publication/data/dataset_matrix.json) | `data_registry/dataset_roles.yaml`; `data_registry/datasets.yaml` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [primary_results](../publication/data/primary_results.json) | `evaluation_registry/phase21_bootstrap_results.json`; `evaluation_registry/phase21_predictive_results.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [five_seed](../publication/data/five_seed.json) | `evaluation_registry/phase21_seed_results.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [temporal](../publication/data/temporal.json) | `evaluation_registry/phase21_temporal_results.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [robustness](../publication/data/robustness.json) | `evaluation_registry/phase21_robustness_results.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [operational](../publication/data/operational.json) | `evaluation_registry/phase21_operational_results.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [statistics](../publication/data/statistics.json) | `evaluation_registry/phase21_statistics.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [graph_utility](../publication/data/graph_utility.json) | `evaluation_registry/phase21_graph_utility.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [graph_controls](../publication/data/graph_controls.json) | `evaluation_registry/phase21_graph_utility.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [ablation_matrix](../publication/data/ablation_matrix.json) | `evaluation_registry/phase22_p169.json`; `evaluation_registry/phase22_p170.json`; `evaluation_registry/phase22_p171.json`; `evaluation_registry/phase22_p172.json`; `evaluation_registry/phase22_p173.json`; `evaluation_registry/phase22_p174.json`; `evaluation_registry/phase22_p175.json`; `evaluation_registry/phase22_p176.json`; `evaluation_registry/phase22_p177.json`; `evaluation_registry/phase22_p178.json`; `evaluation_registry/phase22_p179.json`; `evaluation_registry/phase22_p180.json`; `evaluation_registry/phase22_p181.json`; `evaluation_registry/phase22_p182.json`; `evaluation_registry/phase22_p183.json`; `evaluation_registry/phase22_p184.json`; `evaluation_registry/phase22_p185.json`; `evaluation_registry/research_claims_phase22.yaml` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [component_value](../publication/data/component_value.json) | `evaluation_registry/phase22_p169.json`; `evaluation_registry/phase22_p170.json`; `evaluation_registry/phase22_p171.json`; `evaluation_registry/phase22_p173.json`; `evaluation_registry/phase22_p174.json`; `evaluation_registry/phase22_p175.json`; `evaluation_registry/research_claims_phase22.yaml` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [blocked_studies](../publication/data/blocked_studies.json) | `evaluation_registry/phase21_cross_chain_results.json`; `evaluation_registry/phase21_cross_dataset_results.json`; `evaluation_registry/phase21_inductive_results.json`; `evaluation_registry/phase21_rag_status.json`; `evaluation_registry/phase21_report_status.json`; `evaluation_registry/phase22_p172.json`; `evaluation_registry/phase22_p176.json`; `evaluation_registry/phase22_p177.json`; `evaluation_registry/phase22_p178.json`; `evaluation_registry/phase22_p180.json`; `evaluation_registry/phase22_p181.json`; `evaluation_registry/phase22_p182.json`; `evaluation_registry/phase22_p183.json`; `evaluation_registry/phase22_p184.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [calibration](../publication/data/calibration.json) | `evaluation_registry/phase22_p179.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [abstention](../publication/data/abstention.json) | `evaluation_registry/phase22_p179.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [review_budget](../publication/data/review_budget.json) | `evaluation_registry/phase22_p179.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |
| [dashboard_overhead](../publication/data/dashboard_overhead.json) | `evaluation_registry/phase22_p185.json` | .csv, .json, .md, .tex | GENERATED_CURRENT_EVIDENCE |

## 7. Automatic figures

| Artifact | Sources | Formats | Status |
|---|---|---|---|
| [fig_five_seed_elliptic](../publication/data/fig_five_seed_elliptic.json) | `evaluation_registry/phase21_seed_results.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_five_seed_ethereum_fraud](../publication/data/fig_five_seed_ethereum_fraud.json) | `evaluation_registry/phase21_seed_results.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_temporal_elliptic](../publication/data/fig_temporal_elliptic.json) | `evaluation_registry/phase21_temporal_results.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_temporal_amlsim](../publication/data/fig_temporal_amlsim.json) | `evaluation_registry/phase21_temporal_results.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_component_deltas](../publication/data/fig_component_deltas.json) | `evaluation_registry/phase22_p169.json`; `evaluation_registry/phase22_p170.json`; `evaluation_registry/phase22_p171.json`; `evaluation_registry/phase22_p173.json`; `evaluation_registry/phase22_p174.json`; `evaluation_registry/phase22_p175.json`; `evaluation_registry/research_claims_phase22.yaml` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_architecture](../publication/data/fig_architecture.json) | `evaluation_registry/phase22_seed_results.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_imbalance](../publication/data/fig_imbalance.json) | `evaluation_registry/phase22_p173.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_calibration](../publication/data/fig_calibration.json) | `evaluation_registry/phase22_p179.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_blocker_map](../publication/data/fig_blocker_map.json) | `evaluation_registry/phase21_cross_chain_results.json`; `evaluation_registry/phase21_cross_dataset_results.json`; `evaluation_registry/phase21_inductive_results.json`; `evaluation_registry/phase21_rag_status.json`; `evaluation_registry/phase21_report_status.json`; `evaluation_registry/phase22_p172.json`; `evaluation_registry/phase22_p176.json`; `evaluation_registry/phase22_p177.json`; `evaluation_registry/phase22_p178.json`; `evaluation_registry/phase22_p180.json`; `evaluation_registry/phase22_p181.json`; `evaluation_registry/phase22_p182.json`; `evaluation_registry/phase22_p183.json`; `evaluation_registry/phase22_p184.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |
| [fig_evidence_flow](../publication/data/fig_evidence_flow.json) | `data_registry/datasets.yaml`; `evaluation_registry/phase17_evidence.json`; `evaluation_registry/phase19_evidence.json`; `evaluation_registry/phase20_evidence.json`; `evaluation_registry/phase21_explanation_results.json`; `evaluation_registry/phase21_governance_results.json`; `evaluation_registry/phase21_predictive_results.json`; `evaluation_registry/phase21_rag_status.json`; `evaluation_registry/phase21_report_status.json` | .csv, .json, .png, .svg | GENERATED_CURRENT_EVIDENCE |

## 8. Table/figure provenance

All scientific numeric cells are identity projections from registered machine-readable fields. Manual numeric values: 0. Each JSON companion retains source path and JSON pointer for every field; sidecars bind exact source hashes, protocol, row/series bindings, generator version/configuration, claim IDs and output SHA256. CSV/JSON keep full precision. Rendered tiny nonzero values use scientific notation. Null/blocked cells remain N/A. No Markdown metric extraction, population pooling, metric fitting, bootstrap or significance test is performed.

## 9. Failure-case catalogue

[Catalogue](failure_case_catalogue.md). Counts by record kind: `{"ENGINEERING_BLOCKER": 19, "SCIENTIFIC_CONTEXT": 8, "SCIENTIFIC_FAILURE": 75}`. Counts are records, not unique causal mechanisms. Scientific observations, engineering blockers and positive context are separated. Threshold-collapse populations remain phase-specific. No private case content or causal guesses.

## 10. Model cards

| Card | Evidence identity | Fingerprint binding |
|---|---|---|
| [amlsim / phase5_gat / amlsim_stratified_random_v1](../publication/cards/model_d3570c54fd1d.md) | `model_d3570c54fd1d` | card/content `ecc3d731b7976e6421c7a6e7c0633fdc225f4a202caccc63395f2e0d09c46594`; exact model/checkpoint hashes in card |
| [amlsim / phase5_gat / amlsim_temporal_v1](../publication/cards/model_bec75a3f5481.md) | `model_bec75a3f5481` | card/content `2d3ce113d7ee855918606e41ffb3f8b53a228a45ecad0d98cace2f809a2d60df`; exact model/checkpoint hashes in card |
| [amlsim / phase5_gcn / amlsim_stratified_random_v1](../publication/cards/model_3ba4b86947d8.md) | `model_3ba4b86947d8` | card/content `2517d231b854465b5ddd3b8ee1ca8dbc6267ce174a2dba9f3b76bf091e063c7c`; exact model/checkpoint hashes in card |
| [amlsim / phase5_gcn / amlsim_temporal_v1](../publication/cards/model_d742e386ba5d.md) | `model_d742e386ba5d` | card/content `888292b129177621353be2e61a7360701ebf40a7903f469ec92b86ec13ce57d4`; exact model/checkpoint hashes in card |
| [amlsim / phase5_gin / amlsim_stratified_random_v1](../publication/cards/model_afcd39424d6d.md) | `model_afcd39424d6d` | card/content `caf0247f2a39eda80d814cf8b1e9c638acc9aafa73a11beb443ba9c459f892d9`; exact model/checkpoint hashes in card |
| [amlsim / phase5_gin / amlsim_temporal_v1](../publication/cards/model_c3a081bffd16.md) | `model_c3a081bffd16` | card/content `e140a673642bc152a6e3129363ff6219787abd5db388b174dece604aee3ebba1`; exact model/checkpoint hashes in card |
| [amlsim / phase5_graphsage / amlsim_stratified_random_v1](../publication/cards/model_b1ef9562c5e2.md) | `model_b1ef9562c5e2` | card/content `ab1cd255a7ab6a42fff68ccf87f7b8f42fb5a76c22713af70399fc30a20ffa81`; exact model/checkpoint hashes in card |
| [amlsim / phase5_graphsage / amlsim_temporal_v1](../publication/cards/model_ab7014825e8d.md) | `model_ab7014825e8d` | card/content `2b7ae1af4a2f9268d5654736192ced547351c2404f65de43ef2b784ab9d60ee8`; exact model/checkpoint hashes in card |
| [amlsim / phase5_skip_gcn / amlsim_stratified_random_v1](../publication/cards/model_7e5abc6a5d51.md) | `model_7e5abc6a5d51` | card/content `ac5bed9d2f07a7402c08934815224d7830fff309aa632d1b4317a621ea0be7c4`; exact model/checkpoint hashes in card |
| [amlsim / phase5_skip_gcn / amlsim_temporal_v1](../publication/cards/model_78654425f879.md) | `model_78654425f879` | card/content `b85c025711eae0bb6e8cc7b0e8f7aeaacd99a93b95826488a523505208a4cae5`; exact model/checkpoint hashes in card |
| [amlsim / phase6_contrastive_temporal / amlsim_stratified_random_v1](../publication/cards/model_10ed2af41e75.md) | `model_10ed2af41e75` | card/content `ea8b214177af8b9c5704ad297477675e6559ad7a039722e4af6a2471fe12d64e`; exact model/checkpoint hashes in card |
| [amlsim / phase6_contrastive_temporal / amlsim_temporal_v1](../publication/cards/model_5fa896f23a56.md) | `model_5fa896f23a56` | card/content `ac09bcde1b4f1b7f8040e7347687a699fc71716d86bab01218108138a47769dd`; exact model/checkpoint hashes in card |
| [amlsim / phase6_temporal_gnn / amlsim_stratified_random_v1](../publication/cards/model_8afac14676b0.md) | `model_8afac14676b0` | card/content `92d71d38e30111c627fa7f5bfa15ab34b06dc165051b198419cac30ea6a543c3`; exact model/checkpoint hashes in card |
| [amlsim / phase6_temporal_gnn / amlsim_temporal_v1](../publication/cards/model_8ff49ace7a01.md) | `model_8ff49ace7a01` | card/content `d3046a7ca048f0f2f53b8e1e77f0364ad27c6d37d8de699c82a7f0ca9006751b`; exact model/checkpoint hashes in card |
| [amlsim / phase6_temporal_transformer / amlsim_stratified_random_v1](../publication/cards/model_2d43c2968412.md) | `model_2d43c2968412` | card/content `4962f31e9b1bb97a47d8b9c845a926ae0e427666a9e9db16db81d18f12205aec`; exact model/checkpoint hashes in card |
| [amlsim / phase6_temporal_transformer / amlsim_temporal_v1](../publication/cards/model_171278b5b3fd.md) | `model_171278b5b3fd` | card/content `eb0c3cc6c21b6817c77dd305ad1448de3087b298af708c891dcacc39bfd05580`; exact model/checkpoint hashes in card |
| [amlsim / phase6_wavelet_temporal / amlsim_stratified_random_v1](../publication/cards/model_111089ac5e4e.md) | `model_111089ac5e4e` | card/content `2b5dd9954a011802e159aabd5d4b9e55856f16fc8d47264a2387eb267b806ea5`; exact model/checkpoint hashes in card |
| [amlsim / phase6_wavelet_temporal / amlsim_temporal_v1](../publication/cards/model_8589d8480761.md) | `model_8589d8480761` | card/content `7fdda72715fe864c9514413731a6d1ccb28c9aa220900e44892ec737ba511900`; exact model/checkpoint hashes in card |
| [elliptic / cetra_motif_elliptic / elliptic_stratified_random_v1](../publication/cards/model_09201c55fe01.md) | `model_09201c55fe01` | card/content `5c3363af587a3a60fadfb1e0be378fc8aafd657da9e183ed52233a5a4a3fe7af`; exact model/checkpoint hashes in card |
| [elliptic / cetra_motif_elliptic / elliptic_temporal_v1](../publication/cards/model_61f3dc763706.md) | `model_61f3dc763706` | card/content `b0850f71d62c5d68316577f326ab43bbeacad4b8d6c7485c889c410c49a77c2c`; exact model/checkpoint hashes in card |
| [elliptic / cetra_rare_adapted / elliptic_stratified_random_v1](../publication/cards/model_d1669d828691.md) | `model_d1669d828691` | card/content `7e8a0ca9653fce9f99f29d012c66dc945e46e148317b7aa9b017c612201c7349`; exact model/checkpoint hashes in card |
| [elliptic / cetra_rare_adapted / elliptic_temporal_v1](../publication/cards/model_8b19d35f1128.md) | `model_8b19d35f1128` | card/content `7dda1305f1573299c8cff83ee2e0b1977c2e36c6ab290d961503f47730c756f8`; exact model/checkpoint hashes in card |
| [elliptic / cetra_rare_frozen / elliptic_stratified_random_v1](../publication/cards/model_1d71554b9b5f.md) | `model_1d71554b9b5f` | card/content `2fc0d1c969774a683dba9c2bb31c66442862389896ca474d71b9a3a75ad558cc`; exact model/checkpoint hashes in card |
| [elliptic / cetra_rare_frozen / elliptic_temporal_v1](../publication/cards/model_e22727de57bd.md) | `model_e22727de57bd` | card/content `1bb17ef75020ea8dd555bd6fd7ec9bbeae041494e7f6a1cf52223e067f364443`; exact model/checkpoint hashes in card |
| [elliptic / feature_baseline / elliptic_stratified_random_v1](../publication/cards/model_05d5bced0a36.md) | `model_05d5bced0a36` | card/content `6226ada6da3b832c562b286753e6123164532f44aa91c907ebbdcdf02b31f6e2`; exact model/checkpoint hashes in card |
| [elliptic / feature_baseline / elliptic_temporal_v1](../publication/cards/model_66bd353c5a1e.md) | `model_66bd353c5a1e` | card/content `92e986b54af122eb9314767fbaeeb683cbb1dc980eb8f819c0238089acd3a2e9`; exact model/checkpoint hashes in card |
| [elliptic / gat / elliptic_stratified_random_v1](../publication/cards/model_9253ce213052.md) | `model_9253ce213052` | card/content `4baa8cbcf071c9a77a4858a0e86e8b2c7226131162f4281eb9d23d7c55a36a49`; exact model/checkpoint hashes in card |
| [elliptic / gat / elliptic_temporal_v1](../publication/cards/model_bbe865631b8b.md) | `model_bbe865631b8b` | card/content `e3e96bf1343b171a687ad44bc82e7d03ffc34cd6a98fd1feafaec1f9c1a1e46a`; exact model/checkpoint hashes in card |
| [elliptic / gcn / elliptic_stratified_random_v1](../publication/cards/model_a4c8aea100ed.md) | `model_a4c8aea100ed` | card/content `9e8d6a12d4e13d97341368426c08cb361f7fefc1e9d9dbebd204ad0ceec9202b`; exact model/checkpoint hashes in card |
| [elliptic / gcn / elliptic_temporal_v1](../publication/cards/model_3a95811feba5.md) | `model_3a95811feba5` | card/content `e7669d3ddba490f9acf6fc45e957a9999efd6b15bffb34928cf0e7c24b12cb7c`; exact model/checkpoint hashes in card |
| [elliptic / graphsage / elliptic_stratified_random_v1](../publication/cards/model_07eaf55de254.md) | `model_07eaf55de254` | card/content `ca0fcdd656fa0a88b42846eb6563f90d546346127a60fef140fa2500863c930e`; exact model/checkpoint hashes in card |
| [elliptic / graphsage / elliptic_temporal_v1](../publication/cards/model_8f81090feac5.md) | `model_8f81090feac5` | card/content `74848a3aefc648e1ca59b199ef184f40cc7c13b07b928d09fdca38f4a55c1540`; exact model/checkpoint hashes in card |
| [elliptic / temporal_gnn / elliptic_stratified_random_v1](../publication/cards/model_2ae751564ffa.md) | `model_2ae751564ffa` | card/content `c11aac4e1a8817a4e56e7557ab3850f2b14be21727e5eddf4d954c3b29473784`; exact model/checkpoint hashes in card |
| [elliptic / temporal_gnn / elliptic_temporal_v1](../publication/cards/model_916456fcceeb.md) | `model_916456fcceeb` | card/content `00a53304872f93200a17350ad98c97aaa1cbb876c9dfd99393cb99fde279424e`; exact model/checkpoint hashes in card |
| [elliptic2 / Feature HGB / elliptic2_subgraph_random_v1](../publication/cards/model_5d831b0f1763.md) | `model_5d831b0f1763` | card/content `1fb48bc7a3c9f2e739614df504e36a6d43b592cb0cfbd9e86db21f32c1b87dcb`; exact model/checkpoint hashes in card |
| [elliptic2 / Topology-Free Node Context Encoder / elliptic2_subgraph_random_v1](../publication/cards/model_1d3b0d9f5860.md) | `model_1d3b0d9f5860` | card/content `680e9184e2a4e6a60513c407f4be1711a1fcd16633c625d51a85972e7f933d34`; exact model/checkpoint hashes in card |
| [elliptic2 / boundary_gin / elliptic2_subgraph_random_v1](../publication/cards/model_f7b574154446.md) | `model_f7b574154446` | card/content `4519b29a264254df183011a904ee0309f54cc968f5664af5b97f88f546014ed7`; exact model/checkpoint hashes in card |
| [elliptic2 / deepsets / elliptic2_subgraph_random_v1](../publication/cards/model_659b6abd2acf.md) | `model_659b6abd2acf` | card/content `b6380fa45187ead37f2aaa81e6950e637d77fda811384646994142dced080fdb`; exact model/checkpoint hashes in card |
| [elliptic2 / graphsage_subgraph / elliptic2_subgraph_random_v1](../publication/cards/model_e092327dc2bf.md) | `model_e092327dc2bf` | card/content `5b9bbb7ebaa98a62608614d7ec891c75f60290d8fca11b845b2bb34e7ce59b67`; exact model/checkpoint hashes in card |
| [elliptic2 / summary_hgb / elliptic2_subgraph_random_v1](../publication/cards/model_2d757d37a8e9.md) | `model_2d757d37a8e9` | card/content `737c6c75574cfd8e6b06aef72dc7ee2323884639f1cc564ea3469b70e7a37f96`; exact model/checkpoint hashes in card |
| [elliptic_plus_plus / feature_baseline / elliptic_plus_plus_stratified_random_v1](../publication/cards/model_a9ec59563d10.md) | `model_a9ec59563d10` | card/content `0fe09497b6c7236ef1909fe97b96ef06a98e3bc045e6da444762c3de2c4df3d4`; exact model/checkpoint hashes in card |
| [elliptic_plus_plus / feature_baseline / elliptic_plus_plus_temporal_v1](../publication/cards/model_0b519d3d5c3e.md) | `model_0b519d3d5c3e` | card/content `f6526a1aa1b6228a8fdf61cc9e431b82dde6da14d99826644872221204544030`; exact model/checkpoint hashes in card |
| [ethereum_fraud / histogram_gradient_boosting / ethereum_fraud_stratified_address_v1](../publication/cards/model_03c669fbd55b.md) | `model_03c669fbd55b` | card/content `7d94da7f82aadcb6d58fa3c2d348905b61fca00fa08baab818e4cc5b734e77b7`; exact model/checkpoint hashes in card |
| [ethereum_fraud / logistic_regression / ethereum_fraud_stratified_address_v1](../publication/cards/model_e51156835562.md) | `model_e51156835562` | card/content `2307f70b4ba54b91d6c76519fedbf39fc2c842093fb53782ce58a5afcb184962`; exact model/checkpoint hashes in card |
| [ethereum_fraud / mlp / ethereum_fraud_stratified_address_v1](../publication/cards/model_feba2cf248d9.md) | `model_feba2cf248d9` | card/content `778b863b78a26f63a18b78c5c5cc20773a9ecfaeb943275eaedebf3f01417aac`; exact model/checkpoint hashes in card |
| [ethereum_fraud / random_forest / ethereum_fraud_stratified_address_v1](../publication/cards/model_a1bf00bd8163.md) | `model_a1bf00bd8163` | card/content `fa448e216ab6f1da425c40ae8c7390253850fc68bfd3e5d75de76cf689700959`; exact model/checkpoint hashes in card |
| [AMLSim / gcn](../publication/cards/model_phase22_gcn.md) | `model_phase22_gcn` | card/content `fe55bda51e32187a918341cfe2dcf4214bd6b47f503e175bb409b437744d36f5`; exact model/checkpoint hashes in card |
| [AMLSim / graphsage](../publication/cards/model_phase22_graphsage.md) | `model_phase22_graphsage` | card/content `b8bb68eea99248b0921f28885f51ce0335c38a3ca7fb51b65b821608fbde38c5`; exact model/checkpoint hashes in card |
| [AMLSim / gat](../publication/cards/model_phase22_gat.md) | `model_phase22_gat` | card/content `9ad95b5db383cb379c2efceee245b6b5f0c07ef21e90c3b6aedb0c35e071540e`; exact model/checkpoint hashes in card |
| [AMLSim / gin](../publication/cards/model_phase22_gin.md) | `model_phase22_gin` | card/content `666fd42cc8f21d584db73022326510f740d1b6ef37e14938444b323de85bb881`; exact model/checkpoint hashes in card |
| [AMLSim / skip_gcn](../publication/cards/model_phase22_skip_gcn.md) | `model_phase22_skip_gcn` | card/content `1166879a93823540fbccdd365c59ccdb716faf115a52b58f065d3b49da24da56`; exact model/checkpoint hashes in card |
| [AMLSim / scratch](../publication/cards/model_phase22_scratch.md) | `model_phase22_scratch` | card/content `39de19a327cca6893ba00666159e34d3060338f352cb1a069de624ad18fee59b`; exact model/checkpoint hashes in card |
| [AMLSim / pretrained](../publication/cards/model_phase22_pretrained.md) | `model_phase22_pretrained` | card/content `723ee52dd6caacae56511ff3e84d220bce4e59ab2c2e14a52b4cf5e5c184306b`; exact model/checkpoint hashes in card |
| [AMLSim / motif_full](../publication/cards/model_phase22_motif_full.md) | `model_phase22_motif_full` | card/content `b5ad17dd229df1f85eda90af5610470bc72fa111d61ad05fe10b038c74e43d8a`; exact model/checkpoint hashes in card |
| [AMLSim / no_temporal_channel](../publication/cards/model_phase22_no_temporal_channel.md) | `model_phase22_no_temporal_channel` | card/content `95fb382f7af958b35c913820d9092c60ca8129db9fa06f45fe2f6f41f7b9a5ed`; exact model/checkpoint hashes in card |
| [AMLSim / no_subgraph_bce](../publication/cards/model_phase22_no_subgraph_bce.md) | `model_phase22_no_subgraph_bce` | card/content `e915e01135484f5ff76ef085522fef9be6316468901cb08f5e68abef8fc350bb`; exact model/checkpoint hashes in card |
| [AMLSim / weighted_bce_off](../publication/cards/model_phase22_weighted_bce_off.md) | `model_phase22_weighted_bce_off` | card/content `9fea926008314bfd619344a7f2648d124afe2180152ce3275b87c023b1de84aa`; exact model/checkpoint hashes in card |
| [AMLSim / weighted_bce](../publication/cards/model_phase22_weighted_bce.md) | `model_phase22_weighted_bce` | card/content `24a71a56b086bf1f5ab6354eb476c5d77728b90adae3158877be0e11551617de`; exact model/checkpoint hashes in card |
| [AMLSim / causal_augmentation_off](../publication/cards/model_phase22_causal_augmentation_off.md) | `model_phase22_causal_augmentation_off` | card/content `ada082808d06a40190d00e66a355623c24e84bfc1bbab61c380aa6c55b3a284b`; exact model/checkpoint hashes in card |
| [AMLSim / causal_augmentation](../publication/cards/model_phase22_causal_augmentation.md) | `model_phase22_causal_augmentation` | card/content `538a247af61894aa01c7aedef52743171bdaf9d183bae43155f8d7bf5d7181ce`; exact model/checkpoint hashes in card |

Cards retain frozen model/configuration, dataset, split, seed, threshold, metric and resource fields. Fingerprint-matched calibration is explicit; unsupported intrinsic/causal explanations are not claimed. Synthetic cards are labeled CONTROLLED_SYNTHETIC_EVIDENCE.

## 11. Dataset cards

11 registered datasets documented; 6 have explicitly unresolved/pending licence status. Other limited-local-use rights are preserved, not treated as redistribution permission.

[elliptic](../publication/cards/dataset_elliptic.md), [elliptic_plus_plus](../publication/cards/dataset_elliptic_plus_plus.md), [amlsim](../publication/cards/dataset_amlsim.md), [ibm_aml_synthetic](../publication/cards/dataset_ibm_aml_synthetic.md), [elliptic2](../publication/cards/dataset_elliptic2.md), [ethereum_fraud](../publication/cards/dataset_ethereum_fraud.md), [amlworld](../publication/cards/dataset_amlworld.md), [ieee_cis](../publication/cards/dataset_ieee_cis.md), [paysim](../publication/cards/dataset_paysim.md), [yelpchi](../publication/cards/dataset_yelpchi.md), [amazon_fraud_graph](../publication/cards/dataset_amazon_fraud_graph.md).

## 12. Knowledge-corpus card

[Corpus card](cards/knowledge_corpus_card.md): `phase13-normalized-corpus-v1-2026-09-06`, fingerprint `5baaa3694d50a0ee77d420e5777af5c0449760979dbd3ff42530d8cac29637dd`. Registered counts: sources 18, pages 457, chunks 603, anchors 3682, OCR pages 0. Rights: `LOCAL_RESEARCH_ONLY_FULL_TEXT_IGNORED`. Structured OFAC is separate from narrative retrieval. Human relevance evaluation remains incomplete; no retriever superiority or live sanctions claim.

## 13. Responsible-use documentation

[Responsible use](responsible_use.md) requires human review and forbids autonomous criminality/legal/sanctions decisions, account closure and SAR filing. Risk is not guilt; SHAP is not causality; motifs are not proof; citations are not entailment; abstention is not safe; deprioritization is not benign. Jurisdiction/date/procedural status and restricted evidence must be preserved. Fail closed on missing or mismatched evidence.

## 14. Reproducibility package

[Package](../reproducibility/README.md) includes environment snapshots, source/code/output hashes, external-data requirements, private checkpoint/prediction restoration references and regeneration commands. Publication projection is REPRODUCIBLE_FROM_REPOSITORY with the complete reviewed worktree overlay. Scientific reruns require lawful external data/private local artifacts; historical development remains HISTORICAL_ONLY; human/provider lanes remain BLOCKED_UPSTREAM/RESOURCE_BLOCKED. Python 3.12 was observed; Python 3.11 verification is not claimed. CUDA is seed-controlled, not bitwise guaranteed. Base e56f40a alone is insufficient because current Phase21/22/23 work is intentionally uncommitted.

## 15. Rights/privacy exclusions

No raw datasets, partial Phase16 annotations, restricted corpus copies, model weights or secrets are intentionally packaged. An exact metadata allowlist, source restrictions and secret-pattern checks enforce the package boundary; validation receipts below determine the verified state. Unknown licences remain unknown. Official/registered lawful acquisition only.

## 16. Determinism

The targeted regression suite regenerates into two separate temporary directories and compares every output byte, including table JSON/CSV, figure data, SVG, PNG and provenance. Stable sorting/axis ordering and first-generation timestamp remove wall-clock drift. See actual test receipts; no CUDA scientific bitwise claim follows from publication determinism.

## 17. Publication claim mapping

[Claim map](../publication_registry/claim_map.yaml): 23 existing claims, 23 mapped, 0 unmapped. No new empirical scientific claim. Captions retain source caveats.

## 18. Negative findings coverage

The component table retains negative/unstable contrastive pretraining, weak/unstable architecture and auxiliary effects, scoped weighted-BCE evidence and blocked rows. Graph controls retain the negative real-minus-no-edge development finding. Calibration preserves ranking changes independently of Brier/ECE. Temporal populations differ. Statistical tables display effect, CI and raw/Holm p together; MIXED_STATISTICAL_EVIDENCE is preserved.

## 19. Validation

[Exact command receipts](phase_23_verification.md) and [machine-readable log](../evaluation_registry/phase23_verification.json). Failed attempts are retained. Checks not recorded as executed are not claimed. Scientific training/inference/SHAP/retrieval/LLM/bootstrap/statistical testing and Phase24 tasks were not run. Offline fixture unit/smoke checks do not create new scientific evidence.

## 20. Limitations and source issues

Rights, anonymous semantics, historical test exposure, device/seed confounding and upstream scientific blockers remain. Source aliases are documented in `SRC-PHASE23-PUBLICATION-BOUNDARY`; per-task Phase22 JSON replaces nonexistent example paths. SVG/PNG are provided; PDF export is unavailable without a new dependency. LaTeX fragments require longtable and wide tables may need landscape/selection in Phase24; no TeX compiler verification was performed. No clean-clone experiment reproduction or independent Phase24 audit occurred. Schema validation and deterministic regeneration verify engineering provenance, not scientific validity beyond the frozen record.

## 21. P186-P193 statuses

P186=complete, P187=complete, P188=complete, P189=complete, P190=complete, P191=complete, P192=complete, P193=complete.

## 22. Ledger, tree and changed files

P001-P200 coverage: {"PARTIAL": 4, "complete": 113, "partial": 55, "planned": 28}; total 200. Only P186-P193 were authorized to change. [Exact file manifest](../evaluation_registry/phase23_file_manifest.json).

```text
src/cetra_aml/publication/       generation, tables, figures, cards, provenance, validation
src/cetra_aml/schemas/          publication contract
publication_registry/          inventories, claim map, immutable entry baseline
publication/{data,tables,figures,cards,provenance}/
reproducibility/                metadata-only restoration/validation package
evaluation_registry/phase23_*   evidence, firewall, failures, receipts, file inventory
docs/phase_23*                  engineering handoff and verification
scripts/*phase23*               build, check, receipts and report commands
tests/test_phase23.py           offline integrity regression tests
```

Shared edits: source-audit conflict record; P186-P193 ledger entries; master execution plan regenerated from YAML. Existing Phase21/22 dirty work preserved, no stage/commit/reset/restore/clean/rebase/push.

## 23. Phase24 readiness and reproduction handoff

Publication artifacts may support independent audits over the honest partial evidence state. Full scientific evidence is incomplete. Paper, final report, presentation and demonstration are not prepared or audited here; P194-P200 remain planned. Phase24 may proceed only as a subsequent explicitly scoped phase.

Clean-copy reproduction commands and restoration prerequisites are in [COMMANDS.md](../reproducibility/COMMANDS.md). Run `python scripts/run_phase23.py --all`, `python scripts/run_phase23.py --check`, and `python scripts/validate_reproducibility.py` in the recorded environment after restoring the complete reviewed worktree overlay. Component CLI modes regenerate the full dependency closure to avoid stale cross-artifact provenance.
