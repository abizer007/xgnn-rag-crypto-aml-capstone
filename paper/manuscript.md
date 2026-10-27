# Does Graph Message Passing Add Predictive Value to Cryptocurrency AML?

## A topology-controlled study of temporal generalization

Technical-paper draft. Venue neutral; not submitted or peer reviewed. Permanent evidence classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

## Abstract

Cryptocurrency transaction graphs make message passing an appealing mechanism for anti-money-laundering (AML) prediction, but topology may help or hurt depending on architecture and temporal conditions. We study this variation on the public Elliptic Bitcoin transaction graph. The frozen protocol fixes a 93-feature source-local view, chronological training steps 1–34, development-validation steps 35–41, retrospective assessment steps 42–49, five matched neural seeds, a deterministic histogram-gradient-boosting (HGB) baseline, and real-edge, literal no-edge, and degree-and-time-controlled shuffled-edge interventions. All 31 checkpoints and thresholds were frozen before authorized assessment.

Performance degrades sharply from development validation to assessment for every family. Pooled assessment average precision (AP) is 0.536940 for HGB, 0.512858 for a feature-only multilayer perceptron (MLP), 0.504007 for real-edge GraphSAGE, 0.502709 for no-edge GCN, 0.489940 for no-edge GraphSAGE, 0.372351 for real-edge GCN, and 0.158399 for shuffled-edge GCN. Real-edge GCN trails no-edge GCN by 0.130358 AP in matched-seed mean, with a negative difference in all five seeds, but exceeds shuffled-edge GCN by 0.213953 AP in all five seeds. In contrast, real-edge GraphSAGE exceeds no-edge GraphSAGE by 0.014068 AP in all five seeds, reversing the negative development effect. Rankings vary temporally: real-edge GCN ranks first at step 43, and real-edge GraphSAGE ranks first at steps 48 and 49. These observations must be read with step-specific illicit prevalence from 0.281% to 11.765% and positive support from 2 to 239 transactions.

The evidence rejects a uniform account of message passing. Genuine connectivity remains informative for GCN relative to shuffled connectivity, but its net effect remains negative relative to no-edge GCN. GraphSAGE shows a modest assessment-period benefit from real edges, while feature-only methods remain competitive overall. One graph, one retrospective period, five initialization seeds, and historical test exposure limit inference; this is not pristine prospective confirmation.

**Keywords:** cryptocurrency AML; graph neural networks; topology intervention; temporal generalization; average precision; retrospective assessment

## 1. Introduction

Public cryptocurrency ledgers expose transaction relationships at unusual scale. The Elliptic dataset combines transaction nodes, directed payment-flow edges, attributes, labels, and native time steps [1]. The existence of a graph, however, does not establish that neighborhood aggregation improves prediction. Local attributes may dominate; messages may add relational signal; or aggregation may mix dissimilar transactions and erase useful distinctions.

The scientific question is therefore:

> How does the predictive value of graph message passing vary across architectures and temporal conditions in cryptocurrency illicit-transaction classification?

A real-versus-shuffled contrast tests whether genuine edge identity is more useful than a structurally controlled false topology. A real-versus-no-edge contrast tests whether propagating neighbor information improves on the same architecture's node-local transformation. The effects need not have the same sign.

We evaluate HGB, a feature-only MLP, GCN [5], and GraphSAGE [6] under a chronological split, matched seeds, a common feature view, and literal topology interventions. AP is primary because illicit transactions are rare and ranking is more informative than accuracy [11]. Thresholds selected on validation are reused unchanged.

The study contributes: (1) separation of topology identity from net message-passing value; (2) frozen development-to-assessment comparison without retraining or assessment-driven selection; (3) architecture-specific topology conclusions; and (4) claim-to-source binding through read-only recomputation from preserved predictions and authorized labels.

## 2. Related work

Weber et al. introduced the Elliptic transaction graph and emphasized temporal evaluation [1]. Elliptic2 later shifted attention toward connected components and subgraph representation learning [2]. This study remains a transaction-node task and does not pool unmatched component-level or synthetic evidence.

GCN propagates transformed features through a normalized neighborhood operator [5]. GraphSAGE combines neighbor aggregation with an explicit root contribution [6]. Removing inter-node edges retains architecture-specific self or root transforms, so “no edge” is an architecture control rather than a claim that all graph inductive bias disappears. Fair-comparison research shows that baselines, splits, budgets, and early stopping materially affect apparent graph rankings [3], and strong tabular models are essential when node attributes are informative [4].

## 3. Questions and frozen comparisons

- **H1:** real-edge GCN differs from literal no-edge GCN under matched seeds.
- **H2:** real-edge GCN differs from degree-and-time-controlled shuffled-edge GCN.
- **H3:** real-edge GraphSAGE differs from literal no-edge GraphSAGE.
- **H4:** complete model-family rankings vary across assessment time steps.

Development directions were negative for H1, positive for H2, and negative for H3. The frozen rule classifies an unanimous opposite sign as `DIRECTION_REVERSED`. Step 43 is a historically motivated inspection boundary, not a causal intervention.

## 4. Data and methods

### 4.1 Data, labels, and temporal split

The prediction unit is a labeled Bitcoin transaction. Source class 1 is illicit and source class 2 is licit. Unknown nodes may provide permitted context but are excluded from supervision and metrics; unknown labels are never mapped to benign.

The feature view contains 93 source-local attributes. Transaction identifier, native time step, and 72 source-provided aggregate features are excluded. Preprocessing is fit on labeled training rows only.

| Partition | Steps | Labeled rows | Illicit rows | Prevalence | Role |
|---|---:|---:|---:|---:|---|
| Training | 1–34 | 29,894 | 3,462 | 11.581% | Fit preprocessing and models |
| Development validation | 35–41 | 7,829 | 675 | 8.622% | Select checkpoints and thresholds |
| Retrospective assessment | 42–49 | 8,841 | 408 | 4.615% | Frozen authorized evaluation |

### 4.2 Models and topology controls

The inventory contains one deterministic HGB checkpoint and six five-seed neural families: feature MLP, real/no-edge/shuffled GCN, and real/no-edge GraphSAGE. Seeds are 13, 29, 42, 71, and 101. Neural models use two 64-unit hidden layers, dropout 0.2, AdamW, weighted binary cross-entropy, a 200-epoch ceiling, registered early stopping, and validation-AP checkpoint selection.

The real condition uses directed edges visible under the temporal cutoff. No-edge supplies an empty inter-node tensor while retaining the architecture's self/root transformation. Shuffled GCN permutes destinations within destination-time strata and preserves exact directed degrees; possible artificial self-edges remain a limitation.

### 4.3 Authorized assessment and independent verification

Owner authorization binds protocol `phase25h_elliptic_retrospective_v2` and SHA-256 `1f6ae3a1f558cf1f7d7541c843baa5f171a721fa6ab6537cc7d4aa1cbbd0cfbc`. The manifest reports 31/31 completed models, `synthetic: false`, `test_partition_accessed: true`, and recovery count 0.

Post-assessment verification is separate from the frozen 47-file dependency closure. It validates the owner receipt, protocol and dependency hashes, model identities, checkpoint bindings, thresholds, 31 prediction hashes, 31 record hashes, 31 completion receipts, aggregate hashes, and versioned schemas. Prediction archives are aligned to immutable split indices and prepared labels. Pooled, threshold, alert-budget, native-step, family, paired, and ranking results are recomputed from preserved probabilities. No checkpoint is restored and no inference is rerun.

The historical `scripts/validate_phase25h.py` remains a non-assessment validator. Its rejection of a present authorization receipt is expected after the lifecycle transition and is not a post-assessment failure.

### 4.4 Statistical interpretation

Neural means and sample standard deviations summarize five initializations. Paired effects subtract matched seeds. These are descriptive optimization summaries on one graph and split, not confidence intervals over independent graphs. HGB is one deterministic fit. Per-step results are interpreted with their actual support and prevalence.

## 5. Results

### 5.1 Severe development-to-assessment degradation

| Model family | Development AP | Assessment AP | Assessment SD | Assessment - development |
|---|---:|---:|---:|---:|
| HGB | 0.924415 | 0.536940 | — | -0.387475 |
| Feature MLP | 0.909190 | 0.512858 | 0.009218 | -0.396332 |
| GCN no edge | 0.909782 | 0.502709 | 0.010444 | -0.407073 |
| GCN real edge | 0.709006 | 0.372351 | 0.023691 | -0.336655 |
| GCN shuffled edge | 0.560324 | 0.158399 | 0.021264 | -0.401926 |
| GraphSAGE no edge | 0.908956 | 0.489940 | 0.006914 | -0.419017 |
| GraphSAGE real edge | 0.834790 | 0.504007 | 0.009276 | -0.330783 |

Every family loses at least 0.331 AP. The decline is severe, but it cannot be attributed solely to temporal distribution shift: prevalence changes, and covariates, graph context, and label processes may also differ.

![Development validation and retrospective assessment AP](../publication/phase25h/figures/development_to_assessment_ap.svg)

### 5.2 Per-seed and family-level assessment results

| Family | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean |
|---|---:|---:|---:|---:|---:|---:|
| Feature MLP | 0.520801 | 0.503082 | 0.502813 | 0.516583 | 0.521010 | 0.512858 |
| GCN no edge | 0.500213 | 0.508577 | 0.506637 | 0.485762 | 0.512355 | 0.502709 |
| GCN real edge | 0.393193 | 0.368893 | 0.350289 | 0.349186 | 0.400195 | 0.372351 |
| GCN shuffled edge | 0.139327 | 0.191203 | 0.140147 | 0.164225 | 0.157091 | 0.158399 |
| GraphSAGE no edge | 0.484708 | 0.489978 | 0.489206 | 0.484367 | 0.501439 | 0.489940 |
| GraphSAGE real edge | 0.503901 | 0.503031 | 0.489328 | 0.513221 | 0.510555 | 0.504007 |
| HGB | — | — | deterministic | — | — | 0.536940 |

HGB ranks first pooled. The feature MLP is second, followed closely by real-edge GraphSAGE and no-edge GCN. The best graph-dependent family does not exceed the strongest feature-only baseline.

### 5.3 Paired topology effects

| Contrast | Mean AP difference | Sample SD | Seed directions | Disposition |
|---|---:|---:|---|---|
| GCN real - no edge | -0.130358 | 0.020475 | Negative 5/5 | Development direction persists |
| GCN real - shuffled | +0.213953 | 0.033959 | Positive 5/5 | Development direction persists |
| GraphSAGE real - no edge | +0.014068 | 0.010781 | Positive 5/5 | `DIRECTION_REVERSED` |
| GraphSAGE real - feature MLP | -0.008850 | 0.007007 | Negative 5/5 | Feature MLP remains stronger |

Genuine GCN connectivity is far better than shuffled connectivity, so edge identity carries information beyond the preserved degree-and-time structure. Yet real GCN remains worse than no-edge GCN: the evaluated operator does not convert topology into a net gain over node-local processing.

GraphSAGE differs. Its real-edge model exceeds no-edge GraphSAGE in every seed, but only by 0.014068 AP on average, reversing the -0.074166 development effect. This shows architecture- and period-dependent value; it does not establish a general temporal mechanism.

![Development and assessment paired topology effects](../publication/phase25h/figures/paired_topology_effects.svg)

### 5.4 Feature-only versus graph-dependent models

HGB exceeds real-edge GraphSAGE by 0.032932 AP and real-edge GCN by 0.164588 at the family level. Matched-seed MLP exceeds real-edge GraphSAGE by 0.008850 and real-edge GCN by 0.140507. The GraphSAGE gap is small—seed 29 differs by 0.000051—but the MLP is higher in all five seeds. Feature models therefore remain competitive even though GraphSAGE gains modestly from real edges relative to its own control.

## 6. Temporal analysis

| Step | Rows | Illicit | Prevalence | Highest mean AP | Runner-up |
|---:|---:|---:|---:|---|---|
| 42 | 2,154 | 239 | 11.096% | HGB 0.884776 | Feature MLP 0.879018 |
| 43 | 1,370 | 24 | 1.752% | GCN real 0.031556 | HGB 0.025638 |
| 44 | 1,591 | 24 | 1.508% | HGB 0.058877 | GraphSAGE real 0.034043 |
| 45 | 1,221 | 5 | 0.410% | HGB 0.024200 | GraphSAGE real 0.013727 |
| 46 | 712 | 2 | 0.281% | HGB 0.181373 | GraphSAGE real 0.033949 |
| 47 | 846 | 22 | 2.600% | HGB 0.040352 | GCN real 0.037418 |
| 48 | 471 | 36 | 7.643% | GraphSAGE real 0.187019 | HGB 0.168798 |
| 49 | 476 | 56 | 11.765% | GraphSAGE real 0.243536 | HGB 0.233659 |

Rankings vary, supporting H4. Step 42 supplies 239 of 408 positives. Steps 45 and 46 contain only five and two positives, so AP and recall are unstable. Real GCN's step-43 lead occurs at AP 0.031556 with 24 positives and does not identify a causal event. Real GraphSAGE leads at steps 48 and 49 with stronger positive support.

Alert-budget precision and recall at 100 and 500 reviews were recomputed for every run and step. When a step has fewer than 500 rows, the effective budget is the whole step; its recall is coverage rather than selective-ranking evidence. Full values and effective budgets are source-bound in `publication/phase25h/tables/temporal_alert_budgets.csv`.

![Temporal AP and illicit prevalence](../publication/phase25h/figures/temporal_ap_and_prevalence.svg)

## 7. Discussion

The assessment replaces the earlier cross-architecture “message passing hurts” narrative with a conditional result. GCN continues to lose substantially to no-edge GCN. GraphSAGE changes sign and gains modestly from real edges. Both findings support architecture- and period-specific interpretation.

The design does not establish why GraphSAGE reverses. Its explicit root contribution is a plausible architectural consideration, but it is not manipulated here. Replication is required before treating the reversal as a general mechanism.

The GCN ordering—no edge above real edge above shuffled edge—is compatible with genuine relational signal plus aggregation cost. It does not prove oversmoothing or contamination. The shuffled control's artificial-self-edge possibility also limits null-model interpretation.

Strong feature baselines remain essential. Without HGB and MLP, the real-edge GraphSAGE result could obscure that feature-only prediction remains slightly stronger overall. Conversely, feature superiority over real GCN does not imply topology is uninformative; real GCN's large advantage over shuffled GCN demonstrates otherwise.

Temporal results show why pooled AP is incomplete. High-prevalence steps support stronger absolute AP, while low-support middle steps produce volatile rankings. Prevalence does not explain every reversal, but it materially changes difficulty and uncertainty.

## 8. Limitations

**Historical exposure.** Earlier phases observed test information. Freezing prevents new assessment-driven selection but cannot recreate an unseen test set. The result remains `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

**One graph and one period.** Dataset-level generalization is not established. Five seeds measure optimization variability, not independent graph uncertainty.

**Changing support.** Assessment prevalence is lower than development prevalence and ranges widely by step. Steps with two or five positives cannot support mechanistic claims.

**Architecture scope.** No conclusion extends automatically to temporal, edge-aware, heterogeneous, motif, or transformer graph models.

**Topology control.** Shuffling preserves registered degree and destination-time structure but can create self-edges; it is not a perfect null.

**Threshold transfer.** Validation-selected thresholds are reused. Threshold-dependent degradation may reflect calibration and prevalence change as well as ranking change.

**No causality or deployment claim.** Step-43 ranking does not identify an intervention. Scores are not proof of laundering and are not autonomous enforcement decisions.

## 9. Reproducibility and ethics

Each of 31 run directories preserves a prediction archive, schema-valid record, and completion receipt. The final manifest binds these and the summary, temporal, and paired outputs. Independent verification binds them to authorization, immutable indices, prepared labels, protocol, 47 dependencies, checkpoints, and thresholds.

```powershell
.venv\Scripts\python.exe scripts\verify_phase25h_post_assessment.py
.venv\Scripts\python.exe scripts\build_phase25h_post_assessment_publication.py
.venv\Scripts\python.exe scripts\review_phase25h_manuscript.py
```

These commands do not restore checkpoints or rerun inference. The previous manuscript is preserved byte-identically at `paper/archive/manuscript_pre_phase25h_assessment.md` with SHA-256 `92b5c772a9ca375b4a934bf93f54199bd84ac1059e4279417fe44d539eae4834`.

Unknown labels are never assumed benign. Public ledger data do not remove privacy or fairness concerns. Operational use would require lawful authority, calibrated review policy, human oversight, and contestability.

## 10. Conclusion

Graph message passing has no uniform predictive value in this frozen Elliptic study. Real-edge GCN remains worse than no-edge GCN but better than shuffled GCN. Real-edge GraphSAGE reverses its development effect and modestly exceeds no-edge GraphSAGE in all five assessment seeds. Rankings vary temporally, while HGB remains strongest pooled and feature-only models remain competitive.

The defensible conclusion is conditional: genuine topology carries information, but converting it into better illicit-transaction ranking depends on architecture and temporal conditions. The GraphSAGE reversal rejects the earlier cross-architecture negative generalization; it does not provide broad confirmation. Independent-graph and prospectively untouched replications are required.

## References

1. Weber, M. et al. (2019). *Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics*. arXiv:1908.02591.
2. Bellei, C. et al. (2024). *The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset*. arXiv:2404.19109.
3. Errica, F. et al. (2020). “A Fair Comparison of Graph Neural Networks for Graph Classification.” ICLR.
4. Grinsztajn, L., Oyallon, E., and Varoquaux, G. (2022). “Why do tree-based models still outperform deep learning on typical tabular data?” NeurIPS.
5. Kipf, T. N. and Welling, M. (2017). “Semi-Supervised Classification with Graph Convolutional Networks.” ICLR.
6. Hamilton, W. L., Ying, R., and Leskovec, J. (2017). “Inductive Representation Learning on Large Graphs.” NeurIPS.
7. Davis, J. and Goadrich, M. (2006). “The Relationship Between Precision-Recall and ROC Curves.” ICML.

## Appendix. Evidence and source map

- Verification record: `evaluation_registry/phase25h_post_assessment/verification.json`.
- Verification report: `docs/phase25/phase25h_post_assessment_verification.md`.
- Scientific results: `publication/phase25h/scientific_results.md`.
- Temporal analysis: `publication/phase25h/temporal_analysis.md`.
- Paired analysis: `publication/phase25h/paired_topology_analysis.md`.
- Figures: `publication/phase25h/figures/`.
- Source tables, including per-seed and alert budgets: `publication/phase25h/tables/`.
- Publication decision: ready only with mandatory retrospective qualification.
