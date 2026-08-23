# CETRA-AML Results Summary Through Phase 9A

This document summarizes frozen and canonical evidence without merging unlike prediction tasks
into a single leaderboard. Machine-readable registries are authoritative for exact values; phase
reports preserve the interpretation available at each historical checkpoint.

## 1. Dataset and task context

| Evidence family | Dataset/domain | Prediction unit | Label boundary |
|---|---|---|---|
| Phases 3–8 | AMLSim, synthetic bank transactions | Transaction; source alert subgraph; source typology | Simulator/source alert membership, not adjudicated crime |
| MDA-B/C | Elliptic, Bitcoin | Transaction node | Source licit/illicit labels; unknown retained separately |
| MDA-D / Phase 9A | Ethereum Fraud | Account row | Community-flagged illicit vs selected normal accounts |
| MDA-D | Elliptic2, Bitcoin | Connected-component subgraph | Source suspicious/lict subgraph label |

PR-AUC is the primary selection metric because class imbalance makes accuracy misleading. A fixed
0.5 threshold is reported separately from ranking metrics.

## 2. Phase progression

- Phases 1–3 established contracts, 11 adapters, provenance/integrity machinery, immutable splits,
  leakage controls, graph construction, causal temporal features, and motif detection.
- Phase 4 established classical, MLP, and hybrid smoke baselines with train-only preprocessing.
- Phase 5 froze static sparse GNN baselines (GCN, GraphSAGE, GAT, GIN, Skip-GCN).
- Phase 6 froze causal temporal GNN, transformer, wavelet, and contrastive-pretraining results.
- Phase 7 froze the CETRA-MoTIF candidate and its transaction/subgraph/typology evidence.
- Phase 8 froze ten imbalance/augmentation families including CETRA-RARE.
- MDA-A through MDA-D activated real-local views and separated feature from topology evidence.
- Phase 9A completed only the supported feature-level explanation path for a frozen Ethereum HGB.

## 3. Frozen AMLSim transaction metrics

### Temporal split progression

| Phase | Model | PR-AUC | ROC-AUC | Precision @ 0.5 | Recall @ 0.5 | F1 @ 0.5 | Predicted positives |
|---|---|---:|---:|---:|---:|---:|---:|
| 6 | Temporal GNN | 0.039350 | 0.965618 | 0 | 0 | 0 | 0 |
| 7 | CETRA-MoTIF | 0.333865 | 0.974215 | 0 | 0 | 0 | 0 |
| 8 | CETRA-RARE | 0.489978 | 0.968111 | 0 | 0 | 0 | 0 |

These single-seed AMLSim results show ranking improvement, not a resolved operating policy.
CETRA-MoTIF's relation, subgraph, typology, camouflage, and multi-task findings were mixed.
CETRA-RARE improved PR-AUC over CETRA-MoTIF while ROC-AUC fell slightly and fixed-threshold
decision behavior did not improve.

Phase 8 also evaluated weighted BCE, inverse-frequency BCE, effective-number BCE, focal loss,
asymmetric focal loss, SMOTE, SMOTE-Tomek, graph-aware adapted oversampling, and causal
augmentation. Real LLM synthesis was `EXECUTION_BLOCKED_NO_PROVIDER`. Deterministic synthesis
fixtures failed a realism discriminator and are compiler tests, not generated training evidence.

## 4. Multi-Dataset Activation evidence

### Elliptic transaction-node studies

MDA-B's primary temporal PR-AUC values for feature baseline / temporal GNN / portable CETRA /
RARE-Adapted were `0.536940` / `0.391319` / `0.354909` / `0.222654`. This was registered as
`EXTERNAL_PARTIAL_SUPPORT`, not candidate superiority.

MDA-C used four forward development folds through timestep 41. Mean PR-AUC was `0.948054` for the
feature expert, `0.616847` for the temporal expert, and `0.946494` for CETRA-GUARD. Real edges beat
both no-edge and shuffled controls in only one fold, so graph structure value was not supported;
the decision was `C-PATH-4 — Feature-first`. These development results did not reopen the frozen
legacy test firewall.

### Ethereum account benchmark

| Model | Test PR-AUC | Test ROC-AUC | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.862861 | 0.872675 | 0.608696 | 0.853659 | 0.710660 |
| Random forest | 0.996220 | 0.996886 | 0.960843 | 0.972561 | 0.966667 |
| Histogram gradient boosting | 0.997612 | 0.997894 | 0.984709 | 0.981707 | 0.983206 |
| MLP | 0.956489 | 0.954244 | 0.920000 | 0.911585 | 0.915773 |

The HGB confusion matrix is TN 370, FP 5, FN 6, TP 322 on 703 rows. The source has no native edge
table, so this is feature-first account classification. Strong results on this source-constructed
benchmark do not validate graph learning, general Ethereum AML, or legal conclusions.

### Elliptic2 subgraph benchmark

| Model | Test PR-AUC | Test ROC-AUC | F1 @ 0.5 |
|---|---:|---:|---:|
| Summary HGB | 0.025740 | 0.547731 | 0.051815 |
| DeepSets / no edges | 0.026651 | 0.559192 | 0.051309 |
| GraphSAGE subgraph | 0.027617 | 0.553965 | 0.050120 |
| Boundary GIN | 0.027494 | 0.553827 | 0.050566 |

The development graph-control PR-AUCs were real `0.027245`, no-edge `0.026810`, and shuffled
`0.025891`. The small positive deltas do not provide material single-seed support for topology;
background context was not executed and the 43 node / 95 edge native fields remain inactive.

## 5. Phase 9A feature explanations

### Frozen explainee and parity

- Model: `mda-d-ethereum_fraud-histogram_gradient_boosting-90983d5261aa`
- Model fingerprint: `1007927e0197851c1d22ab5f3087287443816995f44eaa7bd14efead986b9f29`
- Preprocessing fingerprint: `d2373ba3d350bbba65aacf245bb6fbf1a39faa3bac467b81ff2416eb4b70d410`
- Prediction parity: exact; maximum probability difference `0.0`
- Canonical method: SHAP 0.49.1 interventional TreeSHAP in probability space
- Reference: 512 deterministic training accounts; fingerprint
  `6017cb9f4de6a69430118b24108922d77eeb764d2b657d0934b2da70eafffca6`

### Coverage, additivity, and stability

| Diagnostic | Value |
|---|---:|
| Accounts explained | 703 |
| Cohorts | 322 TP · 370 TN · 5 FP · 6 FN |
| Maximum reconstruction error | 0.000830564 |
| Mean reconstruction error | 0.000001185 |
| Violations at tolerance 0.01 | 0 |
| Background Kendall's W | 0.992778 |
| Mean pairwise Spearman | 0.992398 |
| Mean top-5 / top-10 Jaccard | 0.840351 / 0.905263 |
| Dependence-mode Spearman | 0.982582 |
| Local top-5 dependence-mode Jaccard | 0.672272 |
| Dependence-mode sign agreement | 0.894821 |

The initially stricter failed additivity attempt remains in the explanation firewall. Additive
reconstruction verifies numerical score decomposition, not interpretability or trust.

### Feature concentration and shortcut audit

Fifty source fields are registered; 34 numeric fields enter the HGB. Identifiers, `FLAG`, token
names, training-all-missing fields, and constants are excluded. No direct label proxy was found.
Many field meanings remain `SEMANTICS_UNVERIFIED`.

`ERC20_min_val_rec` is the strongest univariate signal (ROC-AUC `0.862025`), below the registered
strong-signal threshold. The top three SHAP features reproduce validation PR-AUC `0.992795` versus
`0.999640` for all features and carry `55.31%` of attribution mass. Removing the top three still
gives `0.999309`. The supported interpretation is **strong low-dimensional benchmark
concentration with substantial correlated redundancy**. It is neither proven leakage nor proof
that the benchmark is leakage-free.

### Scientific decision

`XAI-PATH-2 — SHORTCUT-DOMINATED`: the frozen HGB strongly discriminates this source-constructed
benchmark and TreeSHAP reproducibly describes its feature use, but concentrated correlated
attributions do not support general Ethereum AML capability. SHAP contributions describe model
association relative to a reference; they are non-causal and non-legal.

## 6. Hypothesis outcomes

Supported findings are deliberately narrow: temporal ranking can improve while a fixed threshold
collapses; the registered Phase 9A explanation pipeline reproduces exact model predictions and
stable global rankings; and the Ethereum benchmark contains strong low-dimensional predictive
concentration.

Unsupported or inconclusive findings include universal superiority of CETRA candidates, reliable
AMLSim operating decisions at threshold 0.5, material graph value in MDA-C or current Elliptic2
views, realistic real-LLM synthesis, causal explanations, explanation usefulness to humans, and
cross-chain or deployment generalization.

## 7. Limitations and future evaluation

- Most canonical model evidence uses one seed; multi-seed confidence intervals and significance
  tests remain future work.
- Dataset labels are benchmark/source constructs, not criminal or legal determinations.
- Phase 9A covers one dataset and one frozen tabular model family; feature semantics are incomplete.
- SHAP depends on its training reference and feature-dependence assumptions and is non-causal.
- Graph explanations require a supported graph predictor after the MDA-E gate.
- Calibration, abstention governance, human evaluation, RAG, grounded reporting, dashboard work,
  and multi-dataset/generalization studies remain planned.

See the [Phase 9A report](phase_9a_report.md), [feature explanation contract](feature_explanation_contract.md),
and [`evaluation_registry/`](../evaluation_registry/) for detailed evidence.
