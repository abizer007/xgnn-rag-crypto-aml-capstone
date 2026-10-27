# CETRA-AML: Temporal, Topology-Controlled and Evidence-Grounded Evaluation of Cryptocurrency AML Models

Technical research manuscript, Phase 25E. Venue neutral; not submitted or peer reviewed.

## Abstract

Cryptocurrency anti-money-laundering (AML) research often conflates predictive ranking, graph
utility, model explanation and investigative evidence. CETRA-AML evaluates these claims
separately across Bitcoin transaction, Bitcoin component, Ethereum account and synthetic AMLSim
tasks. The study uses chronological or otherwise registered splits, train-only preprocessing,
five-seed comparisons, explicit topology controls, bounded graph occlusion, calibration audits and
source-bound publication artifacts. On the registered Elliptic temporal validation protocol, a
feature MLP achieves mean average precision (AP) 0.909190, while real-edge GraphSAGE achieves
0.834790; real topology is more informative than shuffled topology for the evaluated GCN, but the
real-edge models do not outperform the strongest feature/no-edge controls. On synthetic AMLSim,
the original 200-epoch CETRA-RARE family achieves mean validation AP 0.727044 versus 0.667736 for
inverse-frequency binary cross-entropy (BCE), with a positive paired difference at all five seeds.
Extended inverse-frequency training raises its mean AP to 0.711952, but no matched extended
CETRA-RARE run has completed. Accordingly, `EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE`.
Twenty checkpoint-bound GraphSAGE explanations reproduce a mean edge-deletion advantage over a
same-size random baseline of 0.013947, but the median advantage is zero and only 2 of 20 cases are
positive. Isotonic calibration greatly lowers aggregate ECE, yet the audited late-development
population has only 125 positives among 79,203 observations and produces large score ties. The
retrieval pipeline preserves structural citation lineage for 48 queries and 4,398 hits, but has
zero human relevance judgments eligible for metrics and zero genuine generated reports. CETRA-AML
is therefore a
reproducible, uncertainty-aware research system with conditionally review-ready evidence, not a
validated autonomous AML system.

Keywords: cryptocurrency AML; graph neural networks; temporal evaluation; rare-event learning;
calibration; explainability; retrieval; evidence provenance.

## 1. Introduction

An AML score is a statement about a dataset target, not proof of illegal conduct. The target may
be a transaction label, account label, connected-component label or simulator alert. These units
have different semantics and must not be pooled into a single leaderboard or fictional case.
Likewise, five distinct propositions require distinct evidence: features can predict; learned
neighbor aggregation can improve prediction; precomputed graph context can add signal; a graph
can aid investigation; and an explanation can reveal model sensitivity. Evidence for one does not
establish the others.

CETRA-AML began as a graph-temporal rare-event research program and now emphasizes falsifiable
controls and provenance. Phase 25 corrected inactive architectural paths, lengthened training,
repeated central comparisons across five seeds, audited dataset boundaries, preserved negative
results and attached numerical claims to machine-readable records. Phase 25E closes what can be
closed without fabricating missing experiments or human evidence.

This manuscript addresses three research questions:

1. **RQ1:** Under what evaluated conditions does graph connectivity improve cryptocurrency AML
   classification relative to feature-only, no-edge and shuffled-edge controls?
2. **RQ2:** Do motif-aware modeling and CETRA-RARE improve minority-class ranking under matched
   training conditions?
3. **RQ3:** Can graph predictions be explained and connected to traceable investigative evidence
   without overstating causal or grounding validity?

The contribution is an evidence-bounded evaluation and reproducibility package. It is not a claim
of universal GNN superiority, causal laundering discovery, production readiness or legal validity.

## 2. Related work and research gap

Prior cryptocurrency AML studies motivate graph learning, temporal representation and
explainability, but published results are difficult to compare when targets, feature visibility,
splits and metric definitions differ. Lawal et al. treat imbalance and explainability limitations
as central issues on Elliptic [P1]. Lin et al. combine wavelet and temporal graph mechanisms [P6].
Lu and Wang investigate graph contrastive pretraining under label scarcity [P7]. Raseswaran et al.
study temporal features and SHAP on Elliptic++ [P8]. CETRA-AML does not claim to reproduce these
methods exactly or to establish a cross-paper ranking.

The practical gap is methodological: complex graph models are often presented without literal
no-edge controls, adequate convergence, class-sensitive calibration, explanation baselines or
semantic grounding evaluation. CETRA-AML tests those boundaries. The literature review remains a
separate project artifact; this paper reports original implementations and repository evidence.

## 3. Datasets, targets and evidence classes

The evaluated datasets are kept separate by prediction unit and evidence class.

| Dataset | Evidence class | Prediction unit | Principal Phase 25 use |
|---|---|---|---|
| Elliptic | Real Bitcoin | transaction node | feature and topology-controlled classification |
| Elliptic++ | Real Bitcoin | selected transaction/wallet view | supporting audit only |
| Elliptic2 | Real Bitcoin | bounded component/subgraph | historical graph-utility evidence |
| Ethereum Fraud | Real Ethereum | account row | frozen feature-only TreeSHAP evidence |
| AMLSim | Controlled synthetic | transaction edge and constructed subgraph | CETRA-MoTIF/RARE and ablations |

Unknown labels are never mapped automatically to benign. Registered split indices are immutable
and checksum tracked. Normalization and class weights use permitted training observations only.
The Phase 25C Elliptic split contains 29,894 training rows (3,462 positives) and 7,829 validation
rows (675 positives); locked test indices are not loaded. `No locked test labels` are used in any
Phase 25E computation. Historical exposure elsewhere in the project remains disclosed and prevents
claiming a pristine independent test confirmation.

AMLSim targets source-defined simulator alert membership, not adjudicated criminal conduct. The
subgraph task is constructed from source alerts and matched non-alert examples. Dataset rights and
some anonymous feature semantics remain pending verification; the release package therefore
contains aggregates and fingerprints, not proprietary/raw data.

## 4. Methods

### 4.1 Feature and graph controls

Elliptic experiments compare a feature MLP, GCN and GraphSAGE under registered temporal
development splits. Graph models are evaluated with real edges, literal no-edge structure and, for
GCN, degree/time-preserving shuffled topology. A no-edge neural model can still be architecturally
related to a GNN, but it performs no learned cross-node message passing. Precomputed source
attributes may nevertheless carry contextual signal; therefore “no edge” is not automatically
equivalent to “no graph-derived information.”

### 4.2 CETRA-MoTIF

The corrected native CETRA-MoTIF implementation fuses four active channels: a causal
predict-before-update GRU history encoder, subgraph context, motif-role context and relation
context. One-layer, 16-dimensional channel encoders feed a gated fusion representation and
transaction, subgraph and typology heads. Auxiliary terms include subgraph, typology,
camouflage-consistency and cross-scale objectives. A motif is a structural context pattern, not
evidence of criminal intent.

The multi-task objective is

\[
\mathcal{L}=\mathcal{L}_{tx}+0.5\mathcal{L}_{subgraph}
+0.2\mathcal{L}_{typology}+0.2\mathcal{L}_{camouflage}
+0.1\mathcal{L}_{cross-scale},
\]

with coefficients set to zero in the registered temporal-only and no-auxiliary ablations. Removing
a channel changes both information flow and capacity; the experiment does not prove that the
underlying information is intrinsically useful or useless.

### 4.3 BCE, inverse-frequency BCE and CETRA-RARE

For logit \(z_i\), label \(y_i\), probability \(p_i=\sigma(z_i)\), and normalized training-only
class weights \(w_+,w_-\), inverse-frequency BCE is

\[
\mathcal{L}_{IF}=\frac{1}{n}\sum_i
-w_{y_i}\left[y_i\log p_i+(1-y_i)\log(1-p_i)\right].
\]

CETRA-RARE is the implemented rarity-weighted asymmetric focal term plus a pairwise ranking term:

\[
\mathcal{L}_{RF}=\frac{1}{n}\sum_i y_i\alpha_+w_+(1-p_i)^{\gamma_+}
\operatorname{softplus}(-z_i)
+(1-y_i)\alpha_-w_-p_i^{\gamma_-}\operatorname{softplus}(z_i),
\]

\[
\mathcal{L}_{rank}=\frac{1}{|P|}\sum_{(i,j)\in P}
\operatorname{softplus}\left(-\frac{z_i-z_j}{\tau}\right),\qquad
\mathcal{L}_{RARE}=\mathcal{L}_{RF}+\lambda_r\mathcal{L}_{rank}.
\]

The frozen configuration uses \(\alpha_+=0.9\), \(\alpha_-=0.1\),
\(\gamma_+=1\), \(\gamma_-=4\), \(\lambda_r=1\), \(\tau=1\), at most 256 pairs and a
0.75 hard-negative fraction. Hard negatives are selected only from training examples using score
and standardized structural similarity; validation and test examples cannot become training pairs.
This objective combines established focal and ranking mechanisms and is not claimed novel merely
because it has a project-specific name.

### 4.4 Explanations, calibration and retrieval

Graph explanations use exact two-hop incoming receptive fields for a frozen real-edge GraphSAGE
checkpoint. Individual edges and features are occluded, then top-k deletion, insertion,
same-cardinality random deletion, perturbation stability and cross-seed overlap are computed.
These are bounded model-sensitivity diagnostics.

Calibration selects temperature, Platt or isotonic mapping on internal development folds, freezes
the selected mapping, and evaluates a later chronological development population. Threshold and
alert-budget policies are kept separate from model ranking. A calibrator fitted to one checkpoint
is not transferred to a newly selected extended checkpoint.

Retrieval uses a frozen 48-query benchmark and stores query, chunk and source lineage. Human
annotation requires two blinded reviewers on a sealed candidate pool. Retrieval method identity
and model scores are hidden. Unjudged passages are not presumed relevant, and incomplete
single-reviewer labels are not promoted to qrels.

## 5. Experimental protocol

Average precision is the primary selection metric; ROC-AUC, thresholded F1, precision, recall,
Brier score, ECE and alert-budget performance are secondary diagnostics. Accuracy is not used as
the primary selection criterion. Five registered seeds are 13, 29, 42, 71 and 101. All seed results
are retained.

The original AMLSim comparison used AdamW, a 200-epoch maximum, patience 20 and validation AP
checkpoint selection. The extended inverse-frequency runs used a 1,000-epoch maximum and patience
40. Phase 25E prepares exactly five fresh, matched CETRA-RARE runs with the same model, features,
split, initialization policy, optimizer family, validation schedule, maximum epochs, patience,
minimum improvement and checkpoint selection as the completed extended inverse-frequency runs.
Only the intended loss and required parameters differ. CPU fallback is forbidden.

The queue is resumable and uses atomic checkpoints, optimizer/RNG state, bounded retry, persistent
logs, stale-process detection and explicit lifecycle records. A genuine RTX 4050 two-epoch
interruption/resume smoke passed. Long training is intentionally launched outside the interactive
session. The earlier scheduler ran for 7,167.98 seconds (1.991 hours) of an eight-hour declared
budget; available evidence does not identify why its process disappeared. The preserved incomplete
BCE seed-29 checkpoint is not overwritten.

Registered completed training time provides only a lower bound: Phase 25B, Phase 25C and completed
overnight runs sum to 22,068.49 seconds (6.130 hours), excluding Phase 25A and non-training work.
It is not the total rehabilitation wall time.

## 6. Results

### 6.1 RQ1: feature information and graph connectivity

| Elliptic family | Mean validation AP | Sample SD | Interpretation |
|---|---:|---:|---|
| Feature MLP | 0.909190 | 0.001874 | strongest evaluated feature-only family |
| GraphSAGE, no edge | 0.908956 | 0.003317 | no learned neighbor aggregation |
| GraphSAGE, real edge | 0.834790 | 0.016811 | graph-dependent but lower AP |
| GCN, real edge | 0.709006 | 0.023931 | real topology |
| GCN, no edge | 0.909782 | 0.002633 | stronger than real-edge GCN |
| GCN, shuffled edge | 0.560324 | 0.016117 | weaker than meaningful real topology |

![Elliptic validation AP](../publication/phase25e/figures/elliptic_model_families.svg)

Real-edge GCN exceeds shuffled-edge GCN by mean AP 0.148682, showing that meaningful topology is
better than this shuffled control. However, real-edge GCN trails the literal no-edge GCN by
0.200776. Real-edge GraphSAGE trails its no-edge counterpart by 0.074166 and the feature MLP by
0.074399. Thus graph connectivity contains non-random signal but does not improve over the
strongest feature/no-edge predictors under the evaluated architectures. This is an
architecture- and split-specific negative finding, not proof that graph structure lacks
investigative utility.

### 6.2 RQ2: CETRA-MoTIF components

Under the original 200-epoch AMLSim protocol, full minus temporal-only has mean paired AP 0.193780
and full minus no-motif has 0.178404; both directions are positive at all five seeds. Relation and
auxiliary-loss effects have mixed seed directions: 0.109904 and 0.062249 mean paired AP,
respectively. The motif/context results are synthetic validation evidence, not real-world
laundering-pattern discovery.

The subgraph head is especially constrained. Simple accessible-tensor and construction-related
baselines approach or reach AP 1.0. The correct classification is
`SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`. Near-perfect subgraph
AP is not a headline contribution and cannot support a claim of unique laundering discovery.

### 6.3 RQ2: loss comparison and extended training

| AMLSim loss arm | Mean validation AP | Sample SD | Training budget |
|---|---:|---:|---|
| BCE | 0.632233 | 0.284063 | original, maximum 200 epochs |
| Inverse-frequency BCE | 0.667736 | 0.030825 | original, maximum 200 epochs |
| CETRA-RARE | 0.727044 | 0.014646 | original, maximum 200 epochs |
| Inverse-frequency BCE | 0.711952 | 0.055573 | extended, maximum 1,000 epochs |
| CETRA-RARE | PENDING | PENDING | matched extended queue |

![AMLSim loss comparison](../publication/phase25e/figures/amlsim_loss_comparison.svg)

In the original matched protocol, CETRA-RARE exceeds inverse-frequency BCE at all five seeds; the
mean paired AP difference is 0.059308. It also has selected-threshold mean F1 0.779567, but its raw
fixed-0.5 F1 is only 0.011357 and raw calibration is poor (mean ECE 0.364393). Ranking benefit is
therefore not probability reliability.

Extended inverse-frequency training improves mean AP by 0.044216, with per-seed AP
0.697014, 0.716833, 0.796152, 0.641203 and 0.708559. Dispersion increases rather than disappears.
One extended BCE seed improves from 0.729941 to 0.833147. These changes show that the original
budget constrained some comparisons. At closure, zero of five extended CETRA-RARE runs are
complete. The original and extended arms are not mixed into a nominally matched result:
`EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE`.

### 6.4 RQ3: graph explanation evidence

The 20 frozen cases reproduce mean deletion fidelity 0.074902, random-baseline deletion fidelity
0.060955, insertion fidelity 0.095445, perturbation top-k Jaccard 0.900000 and cross-seed top-k
Jaccard 0.854762.

![Explanation sensitivity](../publication/phase25e/figures/explanation_fidelity.svg)

The deletion advantage mean is 0.013947, sample SD 0.060582, median 0 and range [0, 0.271229]. It
is positive in 2/20 cases and exactly zero in 18/20. Tiny contexts often make same-size random
deletion identical to ranked deletion. Cases were selected by confusion cohort and may share graph
context, so they are not treated as independent statistical observations. The result is useful
checkpoint-bound model sensitivity, not a causal explanation of money laundering. Anonymous
Elliptic fields also limit semantic interpretation.

### 6.5 Calibration and operational decisions

Across the five original CETRA-RARE seeds, isotonic calibration changes mean late-development ECE
from 0.363617 to 0.000180 and mean Brier score from 0.178044 to 0.000564. Each late population has
125 positives among 79,203 rows (prevalence 0.001578). A constant-prevalence score has Brier
0.001576 and zero ECE when evaluated on the same population, despite AP equal to prevalence and
ROC-AUC 0.5. This demonstrates why near-zero global ECE can be majority dominated.

The calibrated predictions contain only 20, 25, 38, 20 and 22 unique scores by seed, compared with
tens of thousands of raw scores. Precision, recall, predicted-positive counts, alert-budget
performance, positive-class support and score ties must accompany ECE. The result supports frozen
development-only alert prioritization with human review; it does not establish operational
probability reliability.

### 6.6 Retrieval, generation and grounding

The frozen retrieval audit covers 48 queries, 228 method runs, 4,398 hits, 155 unique chunks and 14
sources, with complete structural citation lineage. No complete, adjudicated human qrels exist.
The Phase 25E package exports a local-only blinded annotation template from actual retrieved
passages, while keeping passage text outside committed registries for rights reasons. At closure
there are zero human relevance judgments used for metrics.

The prior authorized local generation attempt exhausted CUDA memory. No verified smaller local
provider configuration or authorized API credential was available; equivalent failures were not
repeated. There are zero genuine generated reports. Therefore precision@k, MRR, nDCG, exhaustive
recall and semantic grounding success are not reported. Structural citation validity is not
claim-level support.

## 7. Discussion

RQ1 yields mixed graph-value evidence. Explicit connectivity can be more useful than shuffled
connectivity while still being redundant or harmful relative to source features. Feature-only
prediction, learned aggregation, precomputed structural information, visualization and explanation
remain separate claims. Graph views may aid investigators even when the evaluated GNN does not
improve AP, but that usefulness requires its own study.

RQ2 supports an original-budget CETRA-RARE ranking advantage and positive motif/context ablations on
synthetic AMLSim. Extended optimization materially changes baselines, so convergence-fair
superiority remains open. A completed queue is not a completed experiment; a passed smoke test is
not scientific validation.

RQ3 establishes reproducible bounded explanation and provenance mechanisms, but not causal or
human-usefulness validity. Retrieval has strong lineage and no genuine effectiveness evidence.
The dashboard therefore exposes dataset-specific views and missing-evidence warnings. Elliptic
GraphSAGE explanations, AMLSim predictions, Ethereum TreeSHAP and literature passages are never
joined into a fictional single investigation.

## 8. Threats to validity and limitations

Internal validity is limited by one principal split per task, validation-based checkpoint and
threshold selection, correlated graph observations and potentially graph-derived source features.
The topology controls isolate specific implemented paths, not every possible GNN.

Construct validity is limited by source labels. AMLSim is synthetic, Elliptic labels are not legal
findings, Ethereum is an account-level selected population and subgraph targets are construction
coupled. AP across these targets is not commensurate.

External validity is limited by unresolved rights, anonymous feature meanings, historical test
exposure and absence of cross-institution or prospective deployment evidence. No claim of
production, compliance or investigator benefit is made.

Statistical validity is limited by five seeds, a single dataset split and dependent cases. Reported
standard deviations and seed-bootstrap intervals describe registered initialization variation;
they are not population confidence intervals.

System validity is limited by missing human qrels, real reports and semantic grounding review.
Preparing an annotation package does not satisfy retrieval evaluation; preparing a provider adapter
does not satisfy generation; preserving citation identifiers does not prove semantic support.

## 9. Reproducibility and evidence traceability

Every Phase 25E numerical claim maps to registered evidence in
`evaluation_registry/phase25e/claim_to_evidence.json`. Publication inputs and outputs are SHA-256
bound in `publication_manifest.json`. The RARE preflight records configuration, split, source-run,
initialization and baseline hashes. Training histories, predictions, checkpoints, GPU telemetry,
elapsed time, failure state and test-access flags are registered by the overnight schema.

The software targets Python 3.11, Ruff and strict mypy. Default tests remain CPU-compatible and
offline; GPU is required only for the explicit extended training/smoke path. A clean clone also
requires lawful restoration of ignored raw datasets, checkpoints, prediction arrays and indexes
whose expected identities are recorded. Large binaries and restricted passage text are not
committed.

## 10. Responsible use

CETRA-AML is research and investigation support. A model prediction is not proof of criminal
conduct; a synthetic alert is not an adjudicated case; a motif is not intent; an attribution is not
causality; and a retrieved passage is not a legal conclusion. Human review is mandatory. The system
does not authorize autonomous account closure, sanctions action, suspicious-activity filing or any
other legal determination.

## 11. Conclusion

CETRA-AML’s strongest defensible contribution is an auditable methodology that preserves positive,
negative and blocked findings. Feature-only Elliptic prediction is stronger than the evaluated
real-edge GNN families, though meaningful topology outperforms shuffled topology in one controlled
comparison. CETRA-RARE is promising under the original synthetic protocol, but its extended matched
comparison remains pending. Graph occlusion is reproducible but weakly superior to its random
baseline across the selected cases. Calibration is improved in aggregate but heavily shaped by
prevalence and score ties. Retrieval lineage is complete while human relevance and semantic
grounding are absent. The project is `CONDITIONAL_RESEARCH_MANUSCRIPT_READY` and
`SCIENTIFICALLY_PARTIAL`, suitable for supervisor review with disclosed blockers rather than a
claim of completed publication-grade external validation.

## References

[P1] O. Lawal, A. Okolie, and C. Obunadike. “An Explainable Graph Neural Network Framework for
Anti-Money Laundering in Cryptocurrency Transactions Using the Elliptic Dataset.” *International
Journal of Network Security & Its Applications*, 2025. DOI: 10.5121/ijnsa.2025.17602.

[P6] Z. Lin et al. “Detecting Illicit Transactions in Bitcoin: A Wavelet-Temporal Graph Transformer
Approach for Anti-Money Laundering.” *Scientific Reports*, 2026. DOI:
10.1038/s41598-025-23901-3.

[P7] H. Lu and H. Wang. “Graph Contrastive Pre-training for Anti-money Laundering.”
*International Journal of Computational Intelligence Systems*, 2024. DOI:
10.1007/s44196-024-00720-4.

[P8] K. Raseswaran, J. S. Tharani, and V. Muthukkumarasamy. “Behavioural Analysis for Money
Laundering Activity in the Bitcoin Network.” *IEEE International Conference on Blockchain and
Cryptocurrency*, 2025. DOI: 10.1109/ICBC64466.2025.11185094.
