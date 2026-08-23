# Phase 8 report — CETRA-RARE

## Status

Phase 8 covers P034-P042 only. Implementation, validation-only development, configuration freeze, the canonical AMLSim benchmark, deterministic label-scarcity evaluation, fixture realism/contamination analysis, and evidence freezing are complete. Real LLM generation is separately recorded as `EXECUTION_BLOCKED_NO_PROVIDER`; no provider output or synthetic-training result was fabricated.

The central result is mixed and scientifically important. CETRA-RARE raised primary temporal PR-AUC from the frozen CETRA-MoTIF value `0.333865` to `0.489978` in this single-seed run, but precision, recall, and illicit F1 at threshold 0.5 remained zero. Thus ranking improved while the decision collapse remains unresolved.

This is single-seed AMLSim methodology evidence. It is not a significance, robustness, generalization, global novelty, or publication-superiority claim.

## Scope and task status

| Task | Component | Status | Real evidence | Blocker |
| --- | --- | --- | --- | --- |
| P034 | weighted, inverse-frequency, and effective-number BCE | Complete | six full AMLSim canonical runs | none |
| P035 | focal and asymmetric focal objectives | Complete | four full AMLSim canonical runs | none |
| P036 | frozen-embedding SMOTE and SMOTE-Tomek | Complete | four train-only AMLSim runs with provenance | none |
| P037 | `graph_transmote_adapted` | Complete | two full AMLSim runs with structural lineage | not an exact paper reproduction |
| P038 | bounded causal augmentation | Complete | three validation variants and two canonical relation-masking runs | none |
| P039 | provider-agnostic schema-guided synthesis | Implementation complete; real execution blocked | strict interface and 10 deterministic fixtures | `EXECUTION_BLOCKED_NO_PROVIDER` |
| P040 | quantitative realism and contamination | Complete | real AMLSim training positives versus 10 fixtures | fixture evidence is not real-LLM realism |
| P041 | deterministic label scarcity | Complete | 30 one-shot test cells across two splits | no synthetic comparison because no real provider output was admitted |
| P042 | unified frozen benchmark | Complete | 20 one-shot Phase 8 runs plus reused frozen Phase 7 baseline | none |

The machine-readable task records are in `evaluation_registry/phase8_evidence.json`. P039’s implementation status and provider-execution status remain separate.

## Starting problem and fixed protocol

Frozen CETRA-MoTIF fingerprint: `a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9`.

The frozen Phase 7 temporal result was PR-AUC 0.333865, ROC-AUC 0.974215, precision 0, recall 0, F1 0, and zero predicted positives at 0.5. Frozen Phase 6 Temporal GNN PR-AUC was 0.039350. Phase 8 does not overwrite or reinterpret either result.

All canonical comparisons use the full V5 architecture, immutable split indices, feature lineage, causal predict-before-update state, seed 42, threshold 0.5, equal maximum epoch budget, and the same auxiliary coefficients. The co-primary dimensions were predeclared as temporal illicit PR-AUC and illicit F1 at 0.5. No threshold tuning, calibration, abstention, alert budget, or test-driven model selection was performed.

The Phase 7 warning remains: relation-channel validation was harmful in an earlier comparison. Phase 8 nevertheless uses canonical full V5 for main comparability. It does not use the optional transaction-focused secondary backbone.

## Methods

The standard loss baselines are a positive-multiplier weighted BCE, inverse-frequency BCE, normalized effective-number BCE, focal BCE, and positive/negative asymmetric focal BCE. Sampling baselines freeze the split-matched encoder, build training embeddings only, synthesize from training positives, and train the transaction head. `graph_transmote_adapted` adds a structural-context neighbor constraint and does not claim exact reproduction. Causal augmentation creates ephemeral, bounded, training-only information-removal views.

CETRA-RARE replaces only transaction BCE with normalized effective rarity-weighted asymmetric focal loss, a bounded structure-aware/random negative pairwise `softplus` ranking term, and the validation-selected optional mean-logit separation margin. The Phase 7 graph, temporal, motif, relation, subgraph, typology, camouflage, and cross-scale machinery stays fixed. The full mathematics and leakage boundary are in `docs/cetra_rare_architecture.md`.

## Development firewall and frozen configurations

There were 32 meaningful full-development trials plus one separately marked smoke trial. Every development row has `test_accessed: false`. The selection rule was highest F1 among configurations retaining at least 90% of family-best validation PR-AUC, then PR-AUC. Since all candidates had F1 zero, PR-AUC broke ties. Ten method configurations were fingerprinted at `TEST_READY` before any Phase 8 test read. The main firewall contains exactly 20 completed method/split evaluations and no invalidations. The scarcity firewall separately contains exactly 30 completed cells and no invalidations.

| Method | Frozen ID | Configuration fingerprint |
| --- | --- | --- |
| Weighted BCE | `phase8-weighted_bce-d06d4f34a1bb` | `d06d4f34a1bbe8b82eaebab79704770aaa73ca77f4326b167aef583bf7906b96` |
| Inverse-frequency BCE | `phase8-inverse_frequency_bce-1e14670663c9` | `1e14670663c9ca4f3674164d8b7ae29ca1052e7324068d9dfa9a90abf597cdbc` |
| Effective-number BCE | `phase8-effective_number_bce-9b4998eebc32` | `9b4998eebc32495aadc88a1e0d8971a7eadb81e42824466e351c01e0c1071422` |
| Focal | `phase8-focal-622ef716c99f` | `622ef716c99ff0d78c7df211e6c0e527343938078482203e2e1a3739afd5fb08` |
| Asymmetric focal | `phase8-asymmetric_focal-57e75aa1fee7` | `57e75aa1fee7711dd1792a72c207d403c599595019c0775ff96ffbccf762ceb8` |
| SMOTE | `phase8-smote-fce8e116076a` | `fce8e116076a0337194839e894796f12ece6ed1a75408ab7b10885ed94a41dc5` |
| SMOTE-Tomek | `phase8-smote_tomek-3529df92e904` | `3529df92e904513028b0186082d5a58192660ae3627cafcddde7da7b5f37ee49` |
| Graph Tran-SMOTE adapted | `phase8-graph_transmote_adapted-081ac9645fe1` | `081ac9645fe1d6f761e9f540df32637d8e78134a1b22d1b15e155871dc48ff71` |
| Causal augmentation | `phase8-causal_augmentation-c325d6980a33` | `c325d6980a33dae080be284f7314114216fb4e2cb1ca7c23068d0588430a38f9` |
| CETRA-RARE | `phase8-cetra_rare-2aa70ef6433d` | `2aa70ef6433d8c5574b3a956da2ec3c2af9bd7564f2fca15ad3393ea1ba3496b` |

## Unified random-split benchmark

| Method | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + | FP | FN | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen CETRA-MoTIF | 0.193767 | 0.959235 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 98.647 |
| Weighted BCE | 0.284091 | 0.962676 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 60.235 |
| Inverse-frequency BCE | 0.293187 | 0.948569 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 48.317 |
| Effective-number BCE | 0.296350 | 0.951034 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 50.530 |
| Focal | 0.288601 | 0.960352 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 49.445 |
| Asymmetric focal | 0.297603 | 0.951493 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 48.227 |
| SMOTE | 0.205413 | 0.961955 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 12.086 |
| SMOTE-Tomek | 0.205559 | 0.961924 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 12.135 |
| Graph Tran-SMOTE adapted | 0.205369 | 0.961954 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 10.564 |
| Causal augmentation | 0.231597 | 0.977113 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 259 | 75.621 |
| CETRA-RARE | 0.283602 | 0.953149 | 0.000000 | 0.000000 | 0.000000 | 1 | 1 | 259 | 53.285 |

CETRA-RARE’s one random-split alert was a false positive; it did not recover a positive transaction.

## Unified temporal-split benchmark

This is the primary research table.

| Method | PR-AUC | ROC-AUC | Precision | Recall | Illicit F1 | Predicted + | FP | FN | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen CETRA-MoTIF | 0.333865 | 0.974215 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 90.755 |
| Weighted BCE | 0.457745 | 0.980148 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 40.828 |
| Inverse-frequency BCE | 0.488925 | 0.961571 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 39.578 |
| Effective-number BCE | 0.484505 | 0.967745 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 40.140 |
| Focal | 0.468870 | 0.978322 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 39.743 |
| Asymmetric focal | 0.485211 | 0.969328 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 39.684 |
| SMOTE | 0.330028 | 0.976664 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 8.653 |
| SMOTE-Tomek | 0.329788 | 0.976572 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 10.568 |
| Graph Tran-SMOTE adapted | 0.330031 | 0.976669 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 8.951 |
| Causal augmentation | 0.347823 | 0.986909 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 80.259 |
| CETRA-RARE | 0.489978 | 0.968111 | 0.000000 | 0.000000 | 0.000000 | 0 | 0 | 274 | 42.755 |

## Rare-event tradeoff relative to frozen CETRA-MoTIF

| Method | PR-AUC change | F1 change | Recall change | FP change |
| --- | ---: | ---: | ---: | ---: |
| Weighted BCE | +0.123880 | 0 | 0 | 0 |
| Inverse-frequency BCE | +0.155060 | 0 | 0 | 0 |
| Effective-number BCE | +0.150640 | 0 | 0 | 0 |
| Focal | +0.135005 | 0 | 0 | 0 |
| Asymmetric focal | +0.151346 | 0 | 0 | 0 |
| SMOTE | -0.003837 | 0 | 0 | 0 |
| SMOTE-Tomek | -0.004078 | 0 | 0 | 0 |
| Graph Tran-SMOTE adapted | -0.003834 | 0 | 0 | 0 |
| Causal augmentation | +0.013957 | 0 | 0 | 0 |
| CETRA-RARE | +0.156113 | 0 | 0 | 0 |

No method converted ranking improvements into a correct positive at threshold 0.5. Describing any method as clearly superior on the co-primary endpoint would therefore be misleading.

## CETRA-RARE direct result

On temporal AMLSim, CETRA-RARE changed PR-AUC `0.333865 → 0.489978` and ROC-AUC `0.974215 → 0.968111`. Precision, recall, and F1 remained `0 → 0`; predicted positives remained `0 → 0`; false positives remained `0 → 0`; false negatives remained `274 → 274`. Ranking improved by 0.156113 while ROC-AUC fell by 0.006104 and decision quality did not improve.

## Probability and logit separation

The frozen Phase 7 record provides overall score summaries but not class-conditional probability distributions, so no class-conditional “before” values are invented. Phase 8 records class-conditional test diagnostics after the one-time canonical read. The temporal results below show why threshold collapse persisted.

| Method | Positive median | Negative median | Positive P05/P95 | Negative P95/P99/P99.9 | Max positive | Positive >0.1 | >0.25 | >0.5 | Mean/median logit separation |
| --- | ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| Weighted BCE | 0.061063 | 0.012763 | 0.032169 / 0.095164 | 0.035535 / 0.049011 / 0.066541 | 0.108891 | 0.014599 | 0 | 0 | 1.343440 / 1.615494 |
| Inverse-frequency BCE | 0.187343 | 0.067131 | 0.124651 / 0.234301 | 0.141984 / 0.162044 / 0.189907 | 0.250494 | 1.000000 | 0.003650 | 0 | 0.950003 / 1.164226 |
| Effective-number BCE | 0.131580 | 0.041551 | 0.083176 / 0.172427 | 0.093843 / 0.111277 / 0.134479 | 0.188250 | 0.609489 | 0 | 0 | 1.021844 / 1.251307 |
| Focal | 0.075408 | 0.017802 | 0.041713 / 0.109945 | 0.046103 / 0.061038 / 0.079547 | 0.124000 | 0.149635 | 0 | 0 | 1.233470 / 1.504042 |
| Asymmetric focal | 0.115266 | 0.031983 | 0.069169 / 0.154465 | 0.078230 / 0.095518 / 0.117793 | 0.170195 | 0.507299 | 0 | 0 | 1.110478 / 1.371991 |
| SMOTE | 0.004285 | 0.002179 | 0.003028 / 0.005861 | 0.003264 / 0.003841 / 0.004816 | 0.006541 | 0 | 0 | 0 | 0.568052 / 0.678595 |
| SMOTE-Tomek | 0.004331 | 0.002177 | 0.003061 / 0.005920 | 0.003300 / 0.003881 / 0.004865 | 0.006605 | 0 | 0 | 0 | 0.576257 / 0.690238 |
| Graph Tran-SMOTE adapted | 0.004288 | 0.002178 | 0.003030 / 0.005865 | 0.003265 / 0.003843 / 0.004818 | 0.006546 | 0 | 0 | 0 | 0.568544 / 0.679315 |
| Causal augmentation | 0.005802 | 0.001048 | 0.002936 / 0.013805 | 0.002787 / 0.005231 / 0.008605 | 0.017525 | 0 | 0 | 0 | 1.612132 / 1.716374 |
| CETRA-RARE | 0.184629 | 0.051644 | 0.113477 / 0.237728 | 0.128313 / 0.155473 / 0.187190 | 0.256076 | 1.000000 | 0.014599 | 0 | 1.160520 / 1.425029 |

CETRA-RARE moved every temporal positive above probability 0.1 and four positives above 0.25, but none above 0.5. High-tail benign scores overlap the lower positive distribution; this remains a later explanation and decision-policy question, not permission to tune the Phase 8 threshold.

## CETRA-RARE validation-only component diagnostics

| Component | Validation PR-AUC | F1 | Predicted + | Max probability |
| --- | ---: | ---: | ---: | ---: |
| Rarity only | 0.350786 | 0 | 0 | 0.028786 |
| Focal only | 0.350113 | 0 | 0 | 0.027258 |
| Ranking only | 0.354516 | 0 | 0 | 0.027769 |
| Rarity + focal | 0.350625 | 0 | 0 | 0.028597 |
| Rarity + ranking | 0.352060 | 0 | 0 | 0.028671 |
| Focal + ranking | 0.354518 | 0 | 0 | 0.028223 |
| Initial full | 0.352049 | 0 | 0 | 0.028664 |
| Strong rarity follow-up | 0.391123 | 0 | 0 | 0.110877 |
| Strong ranking follow-up | 0.391457 | 0 | 0 | 0.105823 |
| Full plus margin, frozen | 0.394174 | 0 | 0 | 0.112400 |

The margin candidate won the predeclared validation rule but did not resolve validation F1. The later temporal canonical PR-AUC improvement is therefore evidence for ranking preservation, not proof that the component solved rare-class decisions.

## SMOTE and SMOTE-Tomek evidence

Temporal SMOTE used 1,167 real training positives, generated 584 positives at ratio 0.5 with five neighbors, searched only the training partition, and recorded fingerprint `31938c7498a2a655910ae6729e908c8528646d9721170fa73f8baff9aaab1e28`. At the selected head checkpoint, raw real-positive BCE was 5.668638, synthetic-positive BCE was 5.757131, and mean nearest-real positive embedding distance was 0.060803. Its PR-AUC was 0.330028 versus frozen no-synthetic CETRA-MoTIF 0.333865.

Temporal SMOTE-Tomek generated 1,167 positives at ratio 1.0. Exact reciprocal cross-class nearest-neighbor Tomek analysis identified 838 pairs and removed 838 majority points and zero positive points, leaving 921,574 negatives and 2,334 positives. Real-positive BCE was 5.659762, synthetic-positive BCE was 5.659767, and mean nearest-real distance was 0.057189. Its PR-AUC was 0.329788. Validation/test embeddings never entered neighbor search. Both head-only pipelines underperformed frozen temporal PR-AUC and retained zero F1.

## Adapted Graph Tran-SMOTE evidence

The temporal adapted method used 1,167 real positives and generated 584 namespaced positive representations constrained by joint fused-embedding and structural-context proximity. It recorded 584 synthetic edge/context records, five neighbors, zero future edges, parent lineage, interpolation coefficients, feature/context fingerprints, and seed. Its synthetic fingerprint was `44c6689cb95fbdab5deea885bd5e7a3d4c5c3917927707c172a6337b0f797e9f`.

Temporal PR-AUC was 0.330031 versus SMOTE 0.330028. The 0.000003 difference with equal zero F1 is inconclusive. No exact paper reproduction or superiority is claimed.

At its selected checkpoint, adapted Graph Tran-SMOTE recorded real-positive BCE 5.668114, synthetic-positive BCE 5.739220, and mean nearest-real positive embedding distance 0.099827. These training-only diagnostics and the no-synthetic/with-synthetic performance references are stored in each sampling audit; no test value participated in their computation.

## Causal graph augmentation

Validation-only variants were historical edge dropout PR-AUC 0.269707, relation masking 0.270421, and motif-role masking 0.269278; all had F1 zero. Relation masking was frozen before test access. It uses probability 0.15, preserves labels, targets, split, timestamps, causal cutoffs, and raw data, and generates no future edge. Canonical temporal PR-AUC was 0.347823 and ROC-AUC 0.986909, but F1 remained zero. Augmentation/synthesis time within that run was 0.392 seconds.

## LLM-guided synthesis

The provider-agnostic interface accepts only strict schema-conforming structured scenarios. The schema encodes scenario ID, source-grounded typology, account and transaction roles, directed pattern, relative native-step order, and constraints. Only `cycle` and `fan_in` may be source typology labels. Malformed or unsupported provider output fails validation before compilation.

No usable configured provider existed. The evidence therefore records implementation `COMPLETE`, real generation `EXECUTION_BLOCKED_NO_PROVIDER`, provider model `UNAVAILABLE`, prompt fingerprint `61709bace78d2ff03427dbbb0dbd7bdf59c9d54d562fb9106bdfb15afcd7d798`, no credentials, zero canonical synthetic benchmark rows, and no real-LLM training admission.

Ten deterministic fixtures—two schema-grounded scenario templates over five registered generation seeds—validated the offline compiler. They are explicitly `DETERMINISTIC_FIXTURE_NOT_REAL_LLM`. Numeric values were assigned by deterministic code from 923,560 finite positive amount observations, native-step gaps, and transaction types in the 923,579-row AMLSim training partition.

## Synthetic realism and contamination

The fixture diagnostic compared 10 compiled fixtures with 273 real AMLSim training source-alert positives. It used structural, temporal, financial/event, motif-role, and frozen CETRA-MoTIF embedding dimensions.

Selected quantitative diagnostics:

- classifier two-sample ROC-AUC: 1.0;
- structural/temporal/event MMD: 0.825504;
- embedding MMD: 1.304952;
- mean nearest-real cosine distance: 0.043414;
- mean nearest-real embedding distance: 9.594580;
- mean log-amount Wasserstein distance: 2.504545;
- native-step-span Wasserstein distance: 99.615385;
- motif-role-cardinality Wasserstein distance: 5.540293.

The two-sample classifier perfectly separated the tiny fixture set, so these fixtures are not evidence of realistic provider-generated AML subgraphs. They serve compiler and contamination testing only.

The contamination audit searched training, validation, and test positives. It found zero exact graph matches, exact event-sequence matches, transaction-ID overlaps, account-ID overlaps, feature-vector equalities, or near validation/test copies. Thresholds were standardized feature distance 0.001 and embedding cosine similarity 0.9999 under a joint rule. All 10 fixtures passed contamination, zero were rejected, and the audit status was `PASS`. Passing contamination does not imply realism or model benefit.

## Label-scarcity analysis

Only deterministic training-label masks change. Validation, test, and graph context remain fixed. The strongest standard method was inverse-frequency BCE, selected from full development trials only. The temporal results are:

| Method | Retained | Labelled + | Labelled − | PR-AUC | ROC-AUC | F1 | Ranking retention |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Unweighted head | 100% | 1,167 | 922,412 | 0.331911 | 0.976677 | 0 | 1.000000 |
| Unweighted head | 50% | 584 | 461,206 | 0.331726 | 0.976023 | 0 | 0.999443 |
| Unweighted head | 25% | 292 | 230,603 | 0.334074 | 0.975370 | 0 | 1.006519 |
| Unweighted head | 10% | 117 | 92,241 | 0.334725 | 0.975345 | 0 | 1.008479 |
| Unweighted head | 5% | 58 | 46,121 | 0.333913 | 0.975159 | 0 | 1.006033 |
| Strongest standard head | 100% | 1,167 | 922,412 | 0.326931 | 0.972976 | 0 | 1.000000 |
| Strongest standard head | 50% | 584 | 461,206 | 0.331178 | 0.973712 | 0 | 1.012990 |
| Strongest standard head | 25% | 292 | 230,603 | 0.333700 | 0.973982 | 0 | 1.020706 |
| Strongest standard head | 10% | 117 | 92,241 | 0.334561 | 0.974052 | 0 | 1.023339 |
| Strongest standard head | 5% | 58 | 46,121 | 0.334477 | 0.974051 | 0 | 1.023080 |
| CETRA-RARE head | 100% | 1,167 | 922,412 | 0.318481 | 0.975122 | 0 | 1.000000 |
| CETRA-RARE head | 50% | 584 | 461,206 | 0.329866 | 0.973983 | 0 | 1.035749 |
| CETRA-RARE head | 25% | 292 | 230,603 | 0.329260 | 0.974602 | 0 | 1.033845 |
| CETRA-RARE head | 10% | 117 | 92,241 | 0.330300 | 0.974618 | 0 | 1.037112 |
| CETRA-RARE head | 5% | 58 | 46,121 | 0.332082 | 0.974382 | 0 | 1.042706 |

Ratios above one are not evidence that fewer labels improve a population result; they are deterministic single-seed optimization variation. This is label-retention performance, not robustness. No synthetic scarcity branch ran because no real provider output passed P040 admission.

## Research hypotheses

| Hypothesis | Status | Basis |
| --- | --- | --- |
| H8.1 cost-sensitive optimization | NOT_SUPPORTED | weighting improved ranking but not recall/F1 |
| H8.2 focal learning | NOT_SUPPORTED | focal variants retained zero decisions at 0.5 |
| H8.3 representation oversampling | NOT_SUPPORTED | SMOTE variants slightly reduced temporal PR-AUC and retained zero F1 |
| H8.4 graph-aware oversampling | INCONCLUSIVE | graph-adapted and SMOTE PR-AUC differed by 0.000003 |
| H8.5 causal augmentation | INCONCLUSIVE | ranking increased modestly; fixed decisions did not, and no robustness study ran |
| H8.6 synthetic illicit subgraphs | INCONCLUSIVE | real provider execution and synthetic training benchmark unavailable |
| H8.7 label scarcity | SUPPORTED_SINGLE_SEED | useful ranking remained at 5% labels, but F1 remained zero |
| H8.8 CETRA-RARE | NOT_SUPPORTED | ranking improved materially, minority decision quality did not |

No status is `PROVEN`.

## Candidate claims and novelty boundary

The claim registry marks fixed-threshold improvement and the combined CETRA-RARE decision claim not supported. Focal and graph-aware oversampling comparisons are inconclusive. Fixture-policy execution and label-retention differences have single-seed/fixture support within their narrow stated limits.

Standard components include class weighting, effective-number weighting, focal/asymmetric focal loss, SMOTE/Tomek processing, pairwise ranking, and hard-negative mining. `graph_transmote_adapted` is an adapted method without an exact-reproduction claim. The candidate in-house design is the causal CETRA-MoTIF integration of normalized rarity-aware focal learning, graph/temporal/motif-informed mixed hard negatives, ranking preservation, and optional mean-logit separation. `global_novelty_claim: false` and `literature_audit_still_required: true` remain mandatory.

## Failure modes and negative findings

- Every temporal method left all 274 positives below threshold 0.5.
- CETRA-RARE produced one random-split false positive and no true positive.
- Weighting and focal objectives substantially improved temporal ranking without changing the fixed decision.
- SMOTE, SMOTE-Tomek, and adapted graph interpolation slightly damaged temporal PR-AUC.
- Graph-constrained interpolation was practically indistinguishable from SMOTE in this run.
- Causal relation masking improved ROC-AUC and modestly improved PR-AUC, but not decisions.
- Fixture synthesis passed contamination yet remained trivially distinguishable from real positives.
- No weighting-induced false-positive explosion, future-edge generation, graph-structure invalidity, or CETRA-RARE temporal ranking failure was observed.
- The hard-negative audit records positive, hard-negative, and easy-negative logits and mixed selection counts; it is a mechanism diagnostic, not an explanation.

## Compute

All canonical work ran on CPU with PyTorch `2.8.0+cpu`; CUDA was unavailable. The Python runtime recorded by experiments was 3.12.13, within the project’s supported 3.11–3.12 range. Summed per-run canonical elapsed time was 771.602 seconds and summed recorded training time was 704.535 seconds. The slowest run was temporal causal augmentation at 80.259 seconds. Summed augmentation/synthesis work inside canonical records was 6.937 seconds. The 30 scarcity heads recorded 62.353 seconds of training, excluding their shared frozen-embedding extraction.

Peak Python `tracemalloc` was 304.804 MiB for random-split SMOTE-Tomek. This excludes native tensor allocations and is not total process RSS. Sampling methods added no parameters and generated at most one synthetic positive per real positive in the frozen configurations; full-model methods added no model parameters. The synthesis/realism command executed successfully on 10 bounded fixtures; its externally observed wall time was about 15 seconds, but no registry-level peak-memory measurement was captured.

## Machine-readable tables

`evaluation_registry/phase8_figure_data.json` contains later-plotting tables for method PR-AUC/F1, rare-event tradeoffs, class-conditional probability distributions and logit histograms, label-retention curves, realism metrics, and compute-performance tradeoffs. This phase does not apply final Phase 23 styling.

## Dataset status and limitations

AMLSim is the only canonical Phase 8 model dataset. All other registered dataset acquisition, license, preparation, or adapter blockers remain unchanged. Phase 8 does not infer external validity from AMLSim.

The major limitations are one seed, one synthetic dataset, no formal statistical protocol, no real LLM provider output, a tiny deterministic fixture realism set, no calibrated decision boundary, no alert-capacity analysis, no external-dataset validation, and unresolved fixed-threshold collapse. Test probabilities are descriptive after the one-time canonical read and were not used for retuning.

Phase 8 implements no explainability benchmark, calibration, retrieval index, generated investigation report, or dashboard. It does not implement Phase 9 work.

## Verification

The final repository gates are:

```powershell
.\.venv\Scripts\python.exe -m ruff format --check src tests scripts
.\.venv\Scripts\python.exe -m ruff check src tests scripts
.\.venv\Scripts\python.exe -m mypy src
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\validate_master_plan.py
.\.venv\Scripts\python.exe scripts\render_master_plan.py --check
.\.venv\Scripts\python.exe scripts\validate_dataset_registry.py
.\.venv\Scripts\python.exe scripts\validate_evidence_matrix.py
.\.venv\Scripts\python.exe scripts\validate_phase3.py
.\.venv\Scripts\python.exe scripts\validate_phase4.py
.\.venv\Scripts\python.exe scripts\validate_phase5.py
.\.venv\Scripts\python.exe scripts\validate_phase6.py
.\.venv\Scripts\python.exe scripts\validate_phase7.py
.\.venv\Scripts\python.exe scripts\validate_phase8.py
.\.venv\Scripts\python.exe -m pytest tests\test_smoke_graph.py -q
git diff --check
```

GNU Make targets mirror these commands. Where GNU Make is unavailable, their bodies must be executed directly and Make must not be reported as run.

Observed final results on this worktree:

- Ruff format check: 96 files already formatted.
- Ruff lint: all checks passed.
- strict mypy: no issues in 61 source files.
- focused Phase 8 pytest: 42 passed, one third-party library warning.
- full pytest: 194 passed, four third-party library warnings.
- master plan and generated-plan checks: passed for P001–P200 across 24 phases.
- dataset registry, Phase 2 contracts/fixtures/cards/report, and generated catalog: passed.
- evidence matrix: passed under the explicit third-party-PDF exclusion policy; locally present sources remain hash-checked.
- Phase 3: passed with 13 roles, four immutable splits, 12 features, and 12 artifacts.
- Phase 4: passed with 11 readiness records, F0–F7, and 19 local records.
- Phase 5: passed with five architectures and ten full runs.
- Phase 6: passed with four causal models and eight full runs.
- Phase 7: passed with five models, ten development trials, two canonical runs, and 782 subgraphs.
- Phase 8: passed with ten methods, 32 development trials, 20 canonical runs, 30 scarcity cells, and ten fixtures.
- CPU smoke test: 3 passed.
- `git diff --check`: passed; Git emitted only Windows line-ending notices.
- GNU Make: unavailable, so target bodies were executed directly.

## Phase 9 readiness

The frozen split-matched checkpoints, prediction records, hard-negative audits, failure identifiers, multi-scale feature views, motif roles, subgraph groups, and probability diagnostics can feed P043 GNNExplainer, P044 PGExplainer, P045 GraphLIME, P046 SHAP, and P047 attention-baseline design. The existing causal event/subgraph contracts can support P048–P051 node-, edge-, feature-, and subgraph-level explanation-output contracts.

Phase 9 should explain both frozen CETRA-MoTIF and the frozen CETRA-RARE candidate without treating attention or hard-negative scores as explanations. No Phase 9 method or evidence exists yet.

## Authoritative artifacts

- `docs/phase_8_report.md` — authoritative Phase 8 narrative.
- `docs/cetra_rare_architecture.md` — mathematical and boundary contract.
- `evaluation_registry/phase8_evidence.json` — frozen compact evidence.
- `evaluation_registry/phase8_artifact_registry.yaml` — artifact map.
- `evaluation_registry/phase8_figure_data.json` — machine-readable result tables.
- `configs/models/phase8/frozen_methods.yaml` — immutable canonical configurations.
- `evaluation_registry/phase8_test_firewall.yaml` — one-shot access evidence.
- `evaluation_registry/phase8_scarcity_evidence.json` — label-retention evidence.
- `evaluation_registry/phase8_synthesis_evidence.json` and `phase8_realism_evidence.json` — synthesis status and fixture audits.
