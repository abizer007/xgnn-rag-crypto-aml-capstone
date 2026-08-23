# Multi-Dataset Activation B Report

Sprint identity: `MULTI_DATASET_ACTIVATION_B` (`MDA-B`). Execution date: 2026-08-22.
Publication-oriented interpretation: `EXTERNAL_PARTIAL_SUPPORT`. MDA-C decision: `PATH B`.

## 1. Sprint status

MDA-B is complete for its contract and single-seed scientific scope. The portability layer,
strict Elliptic causal view, classical/static/temporal/CETRA/RARE ladder, one-shot random and
temporal tests, controlled Elliptic++ feature-view study, diagnostics, artifact manifests,
and four secondary adapter fixture smokes are present. All work used CPU; CUDA was
unavailable. The firewall records 34 development trials (28 full and 6 smoke), 18 frozen
configurations, 18 exactly-once tests, no pre-freeze test access, and zero invalidations.

This sprint does not implement Phase 9, calibration, five-seed/significance testing, final
ablation, MDA-C transfer, RAG, reports generated from an LLM, or a dashboard.

## 2. Research questions and hypotheses

RQ-B1 asks whether CETRA provides useful strict-temporal rare-event ranking on real Elliptic
Bitcoin transactions. RQ-B2–B6 cover temporal value, portable structure/motifs, RARE loss
portability, Elliptic++ context, and random-versus-temporal sensitivity.

| Hypothesis | Status | Evidence summary |
|---|---|---|
| MDA-B-H1 | `SUPPORTED_SINGLE_SEED` | temporal GNN PR-AUC 0.391319 exceeds all static GNNs (best 0.055331) |
| MDA-B-H2 | `NOT_SUPPORTED` | CETRA 0.354909 is lower than temporal GNN 0.391319 |
| MDA-B-H3 | `NOT_SUPPORTED` | RARE raises recall to 1.0 but lowers PR-AUC to 0.208003/0.222654 and predicts 8,062/7,980 positives |
| MDA-B-H4 | `SUPPORTED_SINGLE_SEED` | baseline PR-AUC falls 0.974369 random to 0.536940 temporal; graph methods also degrade materially |
| MDA-B-H5 | `INCONCLUSIVE` | strict behavior safety is unverified; richer random transductive view is secondary only |
| MDA-B-H6 | `INCONCLUSIVE` | exact-zero masking is contract/test supported, but not compared as a scientific treatment effect |

## 3. CETRA portability architecture

The adapter preserves transaction-node, component-subgraph, account, review-node, and
user-node targets. Dataset inputs project to width 32. Elliptic makes temporal, structural,
and motif channels available and masks relation. Fusion applies `-infinity` before softmax to
unavailable channel logits, so relation probability is exactly zero. The task-specific
transaction head has 1,089 parameters.

| Family | Encoder parameters | Head | Total |
|---|---:|---:|---:|
| GCN | 4,192 | 33 | 4,225 |
| GraphSAGE | 8,192 | 33 | 8,225 |
| GAT | 3,136 | 33 | 3,169 |
| Temporal portable | 7,780 | 1,089 | 8,869 |
| CETRA / RARE portable | 10,468 | 1,089 | 11,557 |

The classical estimator does not expose a directly comparable neural parameter count and is
reported as `N/A`, not zero-capacity evidence. Formal details are in
[`cetra_portability_contract.md`](cetra_portability_contract.md).

## 4. Test firewall

Selection metric was validation PR-AUC. Every development record says `test_accessed:
false`; configuration, feature, checkpoint, and split fingerprints were frozen before
reservation. Canonical counts are one per method/split. Test never selected dimensions,
dropout, channel set, loss coefficients, estimator, checkpoint, or threshold. Threshold 0.5
remained fixed. There were 18 test reservations/completions and no invalidations.

## 5. Elliptic dataset contract

Elliptic contains 203,769 transaction nodes, 234,355 directed transaction-flow edges, and 49
native time steps. Labels are 4,545 illicit, 42,019 licit, and 157,205 unknown. Unknown never
becomes negative. The immutable temporal split uses steps 1–34 / 35–41 / 42–49 with
29,894 / 7,829 / 8,841 known-labelled targets. The locked temporal test prevalence is
408/8,841 = 0.046149. Strict runs use only the 93 source-local fields plus recomputed causal
context. The 72 source aggregates remain excluded.

## 6. Elliptic random benchmark

Secondary evidence; topology is `TRANSDUCTIVE_TOPOLOGY_LABEL_MASKED` and must not be read as
a strict temporal claim.

| Method | Feature view | Params | PR-AUC | PR lift | ROC-AUC | Precision | Recall | F1@0.5 | Pred + | Inference s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Feature baseline | local 93 | N/A | 0.974369 | 9.968 | 0.994612 | 0.9652 | 0.8946 | 0.9286 | 633 | 0.628 |
| GCN | local 93 | 4,225 | 0.093606 | 0.958 | 0.519776 | 0.0866 | 0.3455 | 0.1385 | 2,726 | 0.181 |
| GraphSAGE | local 93 | 8,225 | 0.368143 | 3.766 | 0.802940 | 0 | 0 | 0 | 0 | 0.138 |
| GAT | local 93 | 3,169 | 0.148194 | 1.516 | 0.679099 | 0.1378 | 0.8258 | 0.2362 | 4,092 | 0.104 |
| Temporal GNN | local 93 | 8,869 | 0.629487 | 6.440 | 0.866380 | 1.0000 | 0.0015 | 0.0029 | 1 | 0.113 |
| CETRA portable | local 93 | 11,557 | 0.672959 | 6.884 | 0.903517 | 1.0000 | 0.0088 | 0.0174 | 6 | 0.113 |
| RARE-Frozen | local 93 | 11,557 | 0.658610 | 6.737 | 0.915303 | 0.1197 | 1.0000 | 0.2138 | 5,706 | 0.115 |
| RARE-Adapted | local 93 | 11,557 | 0.645112 | 6.599 | 0.913725 | 0.1228 | 1.0000 | 0.2187 | 5,563 | 0.126 |

## 7. Elliptic temporal benchmark — primary result

All rows use `STRICT_CAUSAL_TRANSACTION_SUBGRAPH`, train-only preprocessing, and the strict
local-93 feature policy.

| Method | Params | PR-AUC | PR lift | ROC-AUC | Precision | Recall | F1@0.5 | Pred + | Inference s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Feature baseline** | N/A | **0.536940** | **11.635** | **0.848178** | 0.6486 | 0.4706 | **0.5455** | 296 | 0.086 |
| GCN | 4,225 | 0.047058 | 1.020 | 0.527626 | 0.0498 | 0.3456 | 0.0870 | 2,834 | 0.109 |
| GraphSAGE | 8,225 | 0.034483 | 0.747 | 0.388953 | 0.0165 | 0.0515 | 0.0250 | 1,274 | 0.105 |
| GAT | 3,169 | 0.055331 | 1.199 | 0.607923 | 0.0585 | 0.9289 | 0.1101 | 6,478 | 0.097 |
| Temporal GNN | 8,869 | 0.391319 | 8.480 | 0.723653 | 0.8047 | 0.2525 | 0.3843 | 128 | 0.090 |
| CETRA portable | 11,557 | 0.354909 | 7.691 | 0.700288 | 0.9512 | 0.0956 | 0.1737 | 41 | 0.121 |
| RARE-Frozen | 11,557 | 0.208003 | 4.507 | 0.813928 | 0.0506 | 1.0000 | 0.0963 | 8,062 | 0.129 |
| RARE-Adapted | 11,557 | 0.222654 | 4.825 | 0.816318 | 0.0511 | 1.0000 | 0.0973 | 7,980 | 0.134 |

The first real-Bitcoin primary finding is therefore: the histogram-gradient-boosting feature
baseline is strongest in this canonical seed, with PR-AUC 0.536940, prevalence 0.046149, PR
lift 11.635, ROC-AUC 0.848178, precision 0.648649, recall 0.470588, F1 0.545455, and 296
predicted positives. This is single-seed evidence, not significance or state-of-the-art.

## 8. Elliptic++ feature-view experiment

Elliptic++ overlaps the Elliptic transaction graph and is richer multi-view validation, not
an independent external replication.

| Feature view | Split/regime | PR-AUC | ROC-AUC | F1@0.5 |
|---|---|---:|---:|---:|
| strict local 93 | temporal, strict | 0.531956 | 0.837835 | 0.534459 |
| local + aggregate + behavioral | random, transductive-only | 0.980934 | 0.995905 | 0.946565 |

All 17 behavioral fields were classified. None enters a strict claim because source
derivation/causal safety remains unverified. The richer random view is 0.006565 PR-AUC above
the Elliptic local random baseline, but the regime and feature safety prevent a causal or
independent-replication claim; H5 remains inconclusive.

## 9. CETRA-RARE portability

Unweighted CETRA / RARE-Frozen / RARE-Adapted temporal PR-AUC is
0.354909 / 0.208003 / 0.222654. RARE raises recall from 0.0956 to 1.0, but predicts
8,062/7,980 positives among 8,841 targets, collapsing precision to about 0.05. This is an
uncontrolled false-positive explosion, so RARE does not transfer favorably under Elliptic's
moderate imbalance. Adapted RARE is 0.014652 above Frozen, but both remain substantially below
unweighted CETRA and the temporal baseline.

## 10. Probability-separation analysis

| Model | Positive mean | Positive median | Negative mean | Negative P99 |
|---|---:|---:|---:|---:|
| Feature baseline | 0.47197 | 0.22138 | 0.02700 | 0.56698 |
| Temporal GNN | 0.30274 | 0.22522 | 0.15398 | 0.46790 |
| CETRA | 0.24159 | 0.16756 | 0.09703 | 0.42696 |
| RARE-Frozen | 0.59633 | 0.60014 | 0.56813 | 0.60430 |
| RARE-Adapted | 0.59259 | 0.59646 | 0.56372 | 0.60062 |

RARE shifts both classes above 0.5 rather than separating them sufficiently. This explains
the perfect recall and very low precision descriptively; test distributions did not tune any
configuration.

## 11. Temporal degradation / step analysis

PR-AUC by locked future step shows strong non-stationarity.

| Step | Positives | Feature | Temporal | CETRA | RARE-Adapted |
|---:|---:|---:|---:|---:|---:|
| 42 | 239 | 0.8848 | 0.7706 | 0.7379 | 0.5465 |
| 43 | 24 | 0.0256 | 0.0284 | 0.0252 | 0.0482 |
| 44 | 24 | 0.0589 | 0.0124 | 0.0109 | 0.0251 |
| 45 | 5 | 0.0242 | 0.0054 | 0.0034 | 0.0179 |
| 46 | 2 | 0.1814 | 0.0041 | 0.0063 | 0.0031 |
| 47 | 22 | 0.0404 | 0.0320 | 0.0438 | 0.0820 |
| 48 | 36 | 0.1688 | 0.0956 | 0.0803 | 0.2070 |
| 49 | 56 | 0.2337 | 0.0904 | 0.1273 | 0.2369 |

Step 42 contains most future positives and much stronger ranking; later steps are difficult.
These post-freeze diagnostics are descriptive only.

## 12. Component validation diagnostics

On temporal validation, temporal-only PR-AUC was 0.712901. Temporal+structural and
temporal+motif candidates reached 0.079702 and 0.077690, while the full valid-channel model
reached 0.709450 and was the selected CETRA configuration. These bounded diagnostics are not
the Phase 22 ablation. The full model's selection does not establish component causality.

## 13. Failure cases

Versioned target-ID-only categories cover highest-scoring false positives, lowest/highest
ranked illicit targets, temporal-correct/CETRA-wrong, CETRA-correct/temporal-wrong,
RARE-specific false positives, and large temporal/CETRA probability shifts. Raw records are
not exposed. See `evaluation_registry/mda_b_failure_cases.yaml`.

## 14. Compute

The environment was CPU-only (`torch 2.8.0+cpu`; CUDA false). Twenty-eight full development
fits consumed 122.230 seconds of recorded estimator/training time; the slowest individual fit
was the classical candidate at 12.341 seconds. Canonical inference ranged from 0.086 to 0.181
seconds for Elliptic neural/classical cells and 0.609–0.700 seconds for Elliptic++ feature
cells. Peak Python/native RSS was not measured portably. The implementation uses sparse edge
lists; no dense global adjacency was created.

## 15. Candidate research findings

- C-B1, temporal modeling improves over static graph ranking, is
  `SUPPORTED_SINGLE_SEED`.
- C-B2, CETRA fusion improves over temporal, is `NOT_SUPPORTED`.
- C-B3, RARE transfers favorably, is `NOT_SUPPORTED`.
- C-B4, random evaluation materially overstates future performance, is
  `SUPPORTED_SINGLE_SEED`.
- C-B5, richer Elliptic++ features improve strict ranking, is `INCONCLUSIVE`.

The progression on Elliptic temporal PR-AUC is feature 0.536940 → best static 0.055331 →
temporal 0.391319 → CETRA 0.354909 → RARE-Adapted 0.222654. Relative to best static, temporal
is +0.335987 absolute (+607.2%); CETRA is −0.036410 absolute (−9.3%) relative to temporal;
RARE-Adapted is −0.132255 (−37.3%) relative to CETRA.

## 16. Candidate novelty / literature boundary

Standard methodology includes projections, masked softmax, sparse GNNs, temporal encoding,
motif features, and rare-event losses. The in-house design candidates are target-contract
preservation, availability-aware CETRA fusion, and explicit causal motif-role portability
without fabricated channels. `literature_audit_required: true`; no global novelty, exact
paper reproduction, statistical significance, or state-of-the-art claim is made.

## 17. Limitations

Evidence uses one seed (42), so no confidence intervals or significance tests are available.
Elliptic dataset terms remain pending. Unknown labels are extensive and excluded from
metrics, so performance describes known-labelled transactions only. Adapted CETRA semantics
are not byte-for-byte AMLSim semantics. Behavioral-feature causal safety is unresolved.
Threshold 0.5 is uncalibrated and untuned. No cross-dataset transfer, final ablation,
explainability, calibration, or five-seed benchmark was run.

## 18. MDA-C readiness and decision

`PATH B` is selected: temporal modeling strongly improves over static graph baselines, but
CETRA additions do not improve the temporal core and RARE is harmful in this setting. MDA-C
should use the simpler portable temporal core as the primary transfer backbone while
retaining CETRA/RARE failures for analysis. Interfaces and representation manifests are ready
for AMLSim → Elliptic, Elliptic → Ethereum, and AMLSim → Elliptic2 experiments, but none was
executed here.

## Reproducibility and authoritative artifacts

Machine-readable evidence is in `evaluation_registry/mda_b_evidence.json`; firewall state,
frozen configurations, summaries, curves, failures, figure data, method provenance, and
secondary readiness are adjacent registries. The authoritative architecture handoff is
[`cetra_portability_contract.md`](cetra_portability_contract.md), and this report is the
authoritative MDA-B scientific handoff.

Clean-clone fixture validation (no large data required):

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_mda_b.py -q
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_b.py
```

After lawful local artifacts/checkpoints are restored, frozen evidence validation is:

```powershell
.\.venv\Scripts\python.exe scripts\validate_multi_dataset_activation_b.py --real-local
```

Historical boundary reminder: Phase 1 implemented no real data integration, training,
retrieval index, generated report, or dashboard. MDA-B adds real Elliptic scientific model
evidence, but still implements no retrieval index, generated investigation report, or
dashboard.
