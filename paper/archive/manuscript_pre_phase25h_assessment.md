# When Graph Message Passing Helps—and Hurts—Cryptocurrency AML Ranking

## A convergence-controlled, topology-intervention study on the Elliptic transaction graph

Supervisor-review draft. Venue neutral; not submitted or peer reviewed. Results in this draft are development-validation evidence. Phase 25F historical status: Final assessment status: PENDING PROJECT OWNER AUTHORIZATION. Phase 25G independent pre-assessment status: `PREPARATION_BLOCKED_PROTOCOL_INCONSISTENCY`. Final assessment status: NOT EXECUTED.

## Abstract

Graph structure is intuitively attractive for cryptocurrency anti-money-laundering (AML) detection because transactions form explicit value-flow networks. That intuition does not establish that message passing improves prediction. A graph neural network can benefit from genuine relational signal, lose useful node information through neighborhood mixing, or appear successful because architecture, optimization, feature access, and evaluation boundaries were not controlled. We study these alternatives on the public Elliptic Bitcoin transaction graph using a frozen chronological protocol, a strict 93-feature source-local view, five matched neural seeds, a strong deterministic histogram-gradient-boosting baseline, convergence traces, and explicit real-edge, literal no-edge, and degree-and-time-controlled shuffled-edge interventions.

On steps 35–41, the deterministic feature baseline obtains validation average precision (AP) 0.924415. The feature-only multilayer perceptron obtains 0.909190 ± 0.001874. No-edge GCN and GraphSAGE controls obtain 0.909782 ± 0.002633 and 0.908956 ± 0.003317, respectively. Real-edge GraphSAGE obtains 0.834790 ± 0.016811, while real-edge GCN obtains 0.709006 ± 0.023931. Real GCN edges outperform shuffled edges by 0.148682 ± 0.010794 AP, showing that the observed topology carries non-random information; however, real edges underperform literal no-edge GCN by 0.200776 ± 0.025825. Real-edge GraphSAGE similarly trails its no-edge control by 0.074166 ± 0.017557. The result is therefore not “graphs contain no signal.” It is that, under the evaluated representation and training regime, neighborhood aggregation loses more ranking utility than it gains from genuine topology.

A registered 20-case occlusion study provides bounded model-sensitivity evidence: mean deletion fidelity exceeds a random deletion control by 0.013947, but the advantage is positive in only two cases and exactly zero in eighteen. This is model sensitivity rather than causal evidence. The frozen steps 42–49 assessment has not been opened by this work. Because the wider project has historical test exposure, any later authorized result is classified as `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`, not a pristine prospective test. No Phase 25F test metrics exist. An independent Phase 25G audit restored all 31 frozen checkpoints and reproduced all 30 preserved neural validation vectors, but it found a strict tensor-scope conflict and incomplete dependency, schema, output, and recovery contracts. The retrospective assessment is therefore not executable under the current frozen package, even if authorization later appears; a separately versioned protocol and receipt are required.

**Keywords:** cryptocurrency AML; graph neural networks; topology intervention; temporal validation; average precision; convergence; explainability; reproducibility

## 1. Introduction

Cryptocurrency ledgers expose transaction relationships at a scale that is unusual in conventional finance. This makes graph learning a natural candidate for AML research. The Elliptic dataset helped establish a public benchmark in which transaction nodes, directed payment-flow edges, node features, labels, and time steps can be studied together [1]. Later work expanded the unit of analysis from transactions to connected components and laundering-shaped subgraphs [2]. These contributions created valuable research infrastructure, but they also make it easy to move too quickly from “the data form a graph” to “message passing is the best predictive mechanism.”

That inference has at least four failure modes. First, node attributes may already contain most of the predictive information. Second, neighbor aggregation may smooth together transactions whose labels or behaviors differ. Third, a nominal graph baseline may retain root transformations or topology-derived features even when edges are removed, making “graph-free” language inaccurate. Fourth, short or unmatched training can make architectural comparisons into optimization comparisons. A persuasive graph-utility claim therefore needs strong feature-only baselines, matched capacity, literal topology interventions, convergence evidence, multiple initializations, and temporal boundaries that prevent future information from entering preprocessing or representation learning.

This study asks a deliberately narrow question: under a fixed Elliptic transaction-ranking protocol, when does graph message passing help, and when does it hurt? We evaluate a deterministic tree ensemble, a feature-only neural network, GCN [5], and GraphSAGE [6]. For graph architectures, real edges are compared with literal empty inter-node edges; GCN also receives a degree-and-time-controlled shuffled-edge intervention. All neural families use the same source-local feature view, hidden width, depth, optimizer, learning rate, regularization, epoch ceiling, patience, and matched seeds. Average precision is primary because the illicit class is rare and ranking quality is the operationally relevant target [11]. Accuracy is not used for model selection.

The study makes four contributions.

1. It separates the value of topology identity from the value of message passing. Real GCN edges beat shuffled edges but lose heavily to the no-edge architecture, revealing informative topology and harmful aggregation at the same time.
2. It controls convergence and random initialization. Every neural comparison uses five registered seeds and stored epoch-by-epoch validation traces under a common 200-epoch ceiling and early-stopping rule.
3. It connects predictive conclusions to bounded explanation evidence. The explanation study is explicitly interpreted as checkpoint sensitivity, not as a causal description of laundering behavior.
4. It preserves an authorization-gated retrospective assessment package and independently audits it before access. That audit verifies the frozen artifacts while identifying protocol defects that must be resolved in a separately versioned package before execution.

The central conclusion is conditional rather than universal: the evaluated graph contains relational information, yet the tested message-passing operators do not convert that information into superior transaction ranking. This distinction matters for both scientific interpretation and AML system design.

## 2. Related work

### 2.1 Cryptocurrency AML graphs

Weber et al. introduced the Elliptic transaction graph and evaluated learning methods under a temporal setting [1]. That work established the importance of chronological evaluation and showed why the benchmark is useful for financial-forensics research. Elliptic2 shifts attention toward subgraph representation learning and the shapes of laundering behavior [2]. The two tasks should not be conflated: transaction-node ranking and component-level representation use different prediction units, label semantics, splits, and sources of structural information.

The present study stays with transaction-node ranking. It uses the original directed transaction graph as relational context but excludes the transaction identifier, native time step, and source-provided aggregate features from the predictive feature vector. This avoids treating metadata or pre-aggregated neighborhood statistics as ordinary local attributes. Historical Elliptic2 evidence is discussed only as supporting context because its random component split, short neural training, and topology-derived representations are not a matched replication of the present intervention.

### 2.2 Fair graph-model comparison

GCN propagates transformed features over a normalized neighborhood operator [5]. GraphSAGE uses an inductive aggregation framework with an explicit root contribution [6]. In both cases, architectural behavior depends on more than the presence of an edge list. A literal no-edge intervention must therefore be described precisely: it removes inter-node messages while retaining the architecture’s root or self transformation. It is an architecture control, not a claim that every graph-associated inductive bias has disappeared.

Fair-comparison research has shown how hyperparameter budgets, splits, early stopping, and baselines can change apparent graph-model rankings [3]. Strong tabular models are also essential when structured rows contain informative attributes [4]. Our design combines these lessons: the deterministic histogram-gradient-boosting model is not reduced to a token baseline, neural depth and width are matched, and topology is manipulated within architecture rather than inferred from cross-family performance alone.

Graph benchmarks such as OGB emphasize standardized data splits, evaluators, and reproducibility [10]. We adopt the same general principle through immutable split indices, checksums, frozen checkpoint identities, and machine-readable result records. Unlike a broad benchmark, however, this is a focused falsification study on one public graph. The inferential unit is the matched training seed, not the graph node, and the work does not claim independent-dataset replication [13].

### 2.3 Temporal graph learning and leakage

Dynamic-graph methods such as Temporal Graph Networks and temporal graph attention explicitly model event time [8, 9]. Our goal is not to compare those architectures. Instead, time defines the visibility firewall: training ends at step 34, validation covers steps 35–41, and the locked assessment covers steps 42–49. Preprocessing is fit on training data only. Training tensors cannot contain post-validation feature rows or edges. Directed edges used for a target time must have a source time no later than the destination time. These constraints address temporal leakage even though the evaluated GCN and GraphSAGE operators are static message-passing models.

### 2.4 Imbalanced ranking and calibration

Precision-recall analysis is more informative than aggregate accuracy when the positive class is rare [11]. AP is therefore the primary selection and comparison metric. ROC-AUC, precision, recall, F1, F2, and alert-budget measures are secondary. Threshold-free ranking and threshold-dependent decisions are kept separate. Each neural decision threshold was chosen using only registered validation predictions; no final-assessment retuning is permitted.

Class weighting, focal loss [14], and effective-number weighting [15] are common responses to imbalance. The focused matrix uses weighted binary cross-entropy for all neural families so topology comparisons do not also vary the loss. Calibration is important for operational probabilities [12], but this paper does not convert ranking scores into deployable risk estimates. The reported explanation and ranking results do not authorize autonomous enforcement action.

### 2.5 Explanation as sensitivity evidence

Graph explanation methods can identify edges or features to which a trained prediction is sensitive [7]. Such perturbation evidence is valuable but narrower than a causal explanation of criminal behavior. An edge can matter to a checkpoint because it changes an embedding without corresponding to a legally or operationally meaningful laundering mechanism. We therefore report deletion and insertion sensitivity, random-deletion comparison, sparsity, and stability while preserving a strict semantic boundary: these values describe model behavior, not intent, culpability, or a verified laundering narrative.

## 3. Research questions and hypotheses

The primary research question is whether real transaction edges improve Elliptic transaction ranking after controlling features, architecture, optimization, and training seed. Four frozen hypotheses organize the assessment.

- **H1:** real-edge GCN AP differs from literal no-edge GCN AP under matched seeds.
- **H2:** real-edge GCN AP differs from degree-and-time-controlled shuffled-edge GCN AP under matched seeds.
- **H3:** real-edge GraphSAGE AP differs from literal no-edge GraphSAGE AP under matched seeds.
- **H4:** ranking quality varies over the final time steps; step 43 is treated as a historically motivated analysis boundary, not a proven causal intervention.

H1–H3 can be examined on development validation now. H4 remains pending because this phase has not opened steps 42–49. The hypotheses are phrased as differences rather than directional superiority claims. This prevents the protocol from being rewritten after observing development rankings.

## 4. Data and frozen protocol

### 4.1 Prediction unit and labels

The prediction unit is a labeled Bitcoin transaction node. Source class 1 is the positive illicit annotation and source class 2 is the negative licit annotation. Unknown nodes may provide permitted historical or current graph context, but they are excluded from supervised labels and metrics. Unknown labels are never mapped to benign.

The model feature view contains 93 source-local transaction features. The transaction identifier and native time step are excluded as features. Source-provided aggregate features are also excluded, preventing hidden topology summaries from entering the nominally feature-only models. Normalization and any other preprocessing are fit using allowed training data only.

### 4.2 Temporal split

The immutable split is contiguous in native time:

| Partition | Steps | Labeled rows | Positive rows | Role |
|---|---:|---:|---:|---|
| Training | 1–34 | 29,894 | 3,462 | Fit preprocessing and models |
| Validation | 35–41 | 7,829 | 675 | Checkpoint, threshold, and development comparison |
| Locked assessment | 42–49 | 8,841 | 408 | Authorization-gated retrospective assessment |

The split manifest and index artifact are immutable and checksum tracked. Validation or test statistics cannot influence training preprocessing. Synthetic samples are not used in this focused study. Strict temporal pretraining cannot access future nodes, edges, features, or statistics. The Phase 25G audit found that fifteen frozen Phase 25A/B GCN checkpoints nevertheless tensorized the full 203,769-row graph, including 36,824 post-validation feature rows. The registered graph audit found zero future-to-training or future-to-development directed message paths, and an additional degree-normalization audit found no visible source whose out-degree depended on a future edge. Thus no functional future-message or degree-normalization path was observed on this graph, but the tensor scope still conflicts with the frozen protocol's categorical no-future-access rule and with the Phase 25C cutoff-scoped contract.

### 4.3 Model families

The deterministic baseline is histogram gradient boosting with learning rate 0.08, 100 boosting iterations, and 31 maximum leaf nodes. It is one frozen deterministic fit. Reporting a standard deviation of zero would falsely imply a repeated-seed experiment, so no HGB variance is shown.

The neural matrix contains six five-seed families:

- feature-only MLP;
- GCN with real edges;
- GCN with literal no-edge topology;
- GCN with shuffled topology;
- GraphSAGE with real edges;
- GraphSAGE with literal no-edge topology.

Seeds are 13, 29, 42, 71, and 101. Neural models use two 64-unit hidden layers, dropout 0.2, AdamW, learning rate 0.003, weight decay 0.0001, gradient clipping at 5.0, weighted binary cross-entropy, a 200-epoch ceiling, a 100-epoch minimum diagnostic horizon, and patience 20. Automatic mixed precision is disabled. Checkpoints maximize validation AP.

### 4.4 Topology interventions

The **real** condition uses registered directed transaction-flow edges visible under the temporal rule. The **no-edge** condition supplies an empty inter-node edge tensor; root or self transforms inherent to the architecture remain. The **shuffled** GCN condition permutes destinations within destination-time strata while preserving exact directed degrees. The real-versus-shuffled contrast tests whether edge identity carries useful information beyond degree and time. The real-versus-no-edge contrast tests whether the architecture benefits from propagating neighbor messages at all.

This distinction is central. A positive real-minus-shuffled effect can coexist with a negative real-minus-no-edge effect. The first means genuine edge identity is better than a carefully controlled false topology. The second means using even that genuine topology is worse than keeping the architecture node-local.

### 4.5 Metrics and statistical summary

AP is primary. Secondary validation metrics include ROC-AUC, threshold-selected precision, recall, F1, F2, and alert-budget precision and recall. Neural families are summarized by the mean and sample standard deviation across five matched seeds. Paired topology effects subtract results seed by seed. Existing GCN intervals are 50,000-replicate percentile summaries over the five observed seed differences with a fixed random seed. They are descriptive uncertainty summaries, not population confidence intervals over independent graphs. Observation-level bootstrap inference is prohibited because nodes in one graph are dependent.

### 4.6 Final-assessment firewall

The selected inventory is one deterministic HGB checkpoint plus 30 neural checkpoints. Execution requires an owner-signed receipt that includes the exact historical-exposure acknowledgment and the frozen protocol hash. The validation and publication builders do not load test indices or labels. No authorization receipt exists, and Phase 25G did not open the locked partition.

The pre-assessment audit found that the current receipt does not bind the evaluator's full transitive code and schema dependency closure, the recorded commit does not capture the dirty working-tree state, timestamp format is not enforced, the assessment schema is underconstrained, two prescribed aggregate outputs are not written, per-step frozen-policy precision and recall are omitted, and partial-run recovery is not transactional. These are protocol-integrity defects rather than observed test outcomes. They stop the current assessment and require a separately versioned protocol, schemas, runner, and freeze receipt; frozen Phase 25F evidence is not rewritten.

The wider repository contains historical test observations from earlier work. Consequently, the later assessment cannot be called pristine or prospectively untouched. Its fixed classification is `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`. The protocol forbids model replacement, retraining, threshold retuning, or hypothesis changes after assessment.

## 5. Development-validation results

### 5.1 Model-family ranking

| Model | Fits | Validation AP mean | Sample SD | Validation ROC-AUC mean | Sample SD |
|---|---:|---:|---:|---:|---:|
| Histogram gradient boosting | 1 | 0.924415 | — | 0.978930 | — |
| GCN, no edges | 5 | 0.909782 | 0.002633 | 0.970526 | 0.001718 |
| Feature-only MLP | 5 | 0.909190 | 0.001874 | 0.970973 | 0.001438 |
| GraphSAGE, no edges | 5 | 0.908956 | 0.003317 | 0.970106 | 0.002183 |
| GraphSAGE, real edges | 5 | 0.834790 | 0.016811 | 0.953386 | 0.006107 |
| GCN, real edges | 5 | 0.709006 | 0.023931 | 0.937996 | 0.002607 |
| GCN, shuffled edges | 5 | 0.560324 | 0.016117 | 0.858399 | 0.005766 |

The deterministic HGB baseline ranks first. The next three families—the no-edge GCN, feature MLP, and no-edge GraphSAGE—are tightly grouped around 0.909 AP. Because the no-edge models retain their root transformations, this grouping shows that architecture-local transformations are competitive; it does not show that a graph representation is necessary. Both real-edge families rank below their topology-free counterparts.

The result also demonstrates why a strong tabular comparator matters. If HGB were absent, the best result could be described as a GCN result even though the same GCN architecture reaches it only when inter-node messages are removed. Cross-architecture naming would obscure the actual source of performance.

### 5.2 Paired topology effects

| Matched contrast | Mean AP difference | Sample SD | Per-seed direction |
|---|---:|---:|---|
| GCN real − no-edge | −0.200776 | 0.025825 | real lower in 5/5 |
| GCN real − shuffled | +0.148682 | 0.010794 | real higher in 5/5 |
| GraphSAGE real − no-edge | −0.074166 | 0.017557 | real lower in 5/5 |
| GraphSAGE real − feature MLP | −0.074399 | 0.015849 | real lower in 5/5 |

The GCN interventions answer two different questions. Against shuffled edges, genuine edge identity is consistently beneficial. Shuffling makes performance substantially worse, so topology is not interchangeable noise. Against no edges, however, neighbor aggregation is consistently harmful. The model uses genuine topology more effectively than an artificial topology while still doing worse than not using neighbors.

GraphSAGE shows a smaller but consistent penalty. Its explicit root contribution may protect local information better than the evaluated GCN propagation, which is compatible with the smaller real-versus-no-edge gap. This is an architectural interpretation, not a demonstrated mechanism; testing it would require additional operators or diagnostics beyond the frozen matrix.

### 5.3 When message passing helps

Within the registered evidence, message passing “helps” only in a conditional falsification sense: real GCN edges are much better than degree-and-time-controlled shuffled edges. The genuine transaction relationships carry information that the shuffled graph destroys. This supports the use of topology interventions as a diagnostic and rejects the claim that all graph wiring is equally useful.

No evaluated real-edge architecture surpasses its literal no-edge control or the feature-only MLP. Thus, there is no current validation evidence that message passing helps the primary transaction-ranking objective relative to local transformations. A more expressive temporal operator, edge features, direction-specific channels, label-homophily diagnostics, or task-specific relational objective might change that outcome, but those possibilities are hypotheses for future work rather than explanations of the present result.

### 5.4 When message passing hurts

The consistent real-minus-no-edge penalties indicate that neighborhood mixing can erase useful transaction-local distinctions. Cryptocurrency flow graphs may connect illicit and licit transactions as money moves through services, intermediaries, exchanges, and ordinary counterparties. If neighborhood labels or behaviors are not sufficiently aligned with the operator’s aggregation assumption, propagating features can reduce rank separation.

The shuffled-edge result adds an important qualification. Harm is greatest when messages arrive from structurally controlled but incorrect neighbors, less severe with genuine neighbors, and absent when inter-node messages are removed. This ordering is consistent with a signal-plus-contamination picture: genuine topology contributes information, but the aggregation process also introduces enough irrelevant or smoothing influence to produce a net loss.

### 5.5 Convergence evidence

Every neural run stores an epoch-level validation curve and best/stopped epochs. Training used the same maximum horizon and patience rule. Several families stop through validation patience; other runs reach the 200-epoch ceiling, and some best epochs occur near that ceiling. The correct conclusion is therefore bounded: the study controls training budget and reports actual convergence behavior, but it does not assert that every architecture reached a global or fully stable optimum.

This matters because extending only the underperforming real-edge models after observing results would change the comparison. The frozen assessment instead evaluates the checkpoints selected under the common registered policy. A separate preregistered budget study could test whether topology effects persist under longer matched schedules.

## 6. Temporal robustness

The current numerical results cover validation steps 35–41. The locked assessment covers steps 42–49 and remains unopened by this work. Therefore, no final per-step AP, ROC-AUC, precision, recall, or drift curve is reported. Figure 5 remains pending rather than displaying invented or inferred final results.

The final protocol will report each time step’s evaluated rows, positives, prevalence, AP, and ROC-AUC where both classes are present. It will also preserve the overall ranking and paired seed effects. Step 43 is marked only because prior analyses motivate inspecting it; the protocol does not treat it as a causal change point.

Temporal robustness has two meanings here. The first is leakage prevention. The Phase 25G topology audit found no future-to-development functional message path and no future-dependent GCN degree-normalization path in the observed Elliptic graph, but the overbroad Phase 25A/B tensor scope violates the stricter frozen access wording. The second is performance persistence: whether development rankings remain stable in steps 42–49. That question is `NOT_EXECUTED`, first because authorization is absent and independently because the frozen assessment contract requires repair and refreezing.

## 7. Explanation evidence

The explanation study is checkpoint-bound to a genuine real-edge GraphSAGE model and contains 20 validation cases balanced across true-positive, true-negative, false-positive, and false-negative cohorts. Mean deletion fidelity is 0.074902; random-deletion fidelity is 0.060955; the mean advantage is 0.013947. Perturbation top-k Jaccard is 0.900000 and cross-seed top-k Jaccard is 0.854762.

Aggregate values hide concentration. Only two of twenty cases have a positive deletion advantage; eighteen are exactly zero. The maximum advantage is 0.271229, while the median is zero. This makes a strong general explanation claim inappropriate. The evidence shows that selected edges can affect the checkpoint in a small subset of audited cases and that selected edge sets have measurable stability. It does not show that the edges are causally responsible for illicit conduct or that investigators would judge them relevant.

The distinction between sensitivity and meaning is especially important in AML. A model can rely on a counterparty edge because it changes a score, while an investigator may view the same edge as routine exposure or an artifact of service behavior. Human relevance judgments and legally grounded typology validation would be needed for a stronger claim.

## 8. Secondary evidence and scope boundaries

Historical Elliptic2 work in the repository provides component-level evidence, including a feature baseline near 0.491 test AP and a topology-free representation result near 0.768 F1. Those values are not included in the primary comparison. The task uses connected components, a random component-level split, short neural schedules, and representations that can encode topology even when no message-passing edge tensor is supplied. “Topology-free” is therefore not synonymous with “graph-information-free.”

Likewise, synthetic AMLSim results and imbalance-aware loss studies answer different research questions. They are useful for the broader CETRA-AML program but are not evidence that graph message passing helps on Elliptic transaction nodes. This manuscript avoids pooled cross-dataset averages because dataset semantics, units, label prevalence, splits, and metrics are not exchangeable.

## 9. Threats to validity

**Single graph and single temporal split.** Five seeds quantify optimization variability, not dataset variability. Conclusions may not transfer to other chains, entity graphs, account graphs, or labeling regimes.

**Historical exposure.** Earlier repository phases observed test results. The locked protocol prevents this study from changing models after assessment, but it cannot recreate a pristine unseen test set. Any final result is retrospective.

**Frozen-package integrity.** The Phase 25G audit found an overbroad tensor scope in fifteen GCN fits, an incomplete freeze dependency closure, underenforced schemas, incomplete prescribed outputs, and non-transactional recovery. No functional future-message path was observed, but the categorical protocol conflict prevents execution of the current package.

**Architecture scope.** Only the registered GCN and GraphSAGE operators are tested. The results do not establish that all graph neural networks are inferior to feature models. Edge-aware, heterogeneous, temporal, motif-based, or transformer-style models could behave differently.

**Feature semantics.** The 93-feature source-local view intentionally excludes aggregate features, identifier, and time. This improves isolation but may differ from feature sets used in earlier Elliptic studies.

**No independent graph replications.** Descriptive seed intervals must not be read as confidence intervals over a population of transaction networks. Formal multi-dataset claims require independent datasets and harmonized protocols.

**Convergence.** The common 200-epoch ceiling and patience rule improve comparability, but near-ceiling best epochs leave open whether longer matched training would change some rankings.

**Explanation validity.** Occlusion measures model sensitivity. The 20 selected cases overlap in graph context and are not independent. No causal, legal, or investigator-relevance claim follows.

**Operational validity.** Rankings are not calibrated deployment decisions. False-positive costs, capacity constraints, review procedures, demographic fairness, privacy, and appeals are outside the current evidence.

## 10. Reproducibility and evidence traceability

All structured Phase 25F records validate against versioned JSON schemas. The dataset artifact, raw sources, preprocessing artifact, split manifest, indices, model configurations, checkpoints, source run records, learning curves, builder inputs, figures, and tables are checksum tracked. The development publication can be rebuilt offline and CPU-only; it performs no fitting and does not load the locked assessment arrays.

The freeze receipt binds exactly 31 models. Neural source records include commit, configuration fingerprint, dataset and split identifiers, seed, hardware and environment observations, validation metrics, resource measurements, artifact paths, and failure state. Generated figures have vector SVG and PNG forms. Each SVG has an accessible title and description.

The exact pending assessment command is:

```powershell
.venv\Scripts\python.exe scripts\run_phase25f_final_evaluation.py --authorization-receipt evaluation_registry\phase25f\owner_authorization.json
```

That command is recorded for provenance only and must not be run against the current frozen package. A project owner must supply a schema-valid receipt, affirm authorization, repeat the exact historical-exposure acknowledgment, and bind a separately versioned protocol SHA-256 after the Phase 25G blocking findings are resolved. Authorization alone is insufficient. Validation must occur before any test index is loaded.

## 11. Ethical and research-use statement

The system is a research prototype. Scores and explanations are not proof of money laundering and must not be used as autonomous enforcement decisions. Public blockchain addresses do not remove privacy, re-identification, or fairness concerns. Labels can be incomplete or delayed, and unknown labels cannot be assumed benign. Human review, lawful authority, provenance, and contestability are required for operational use.

Reproducibility does not override data rights. The repository excludes raw or proprietary datasets, large checkpoints, and vector indexes from commits where policy requires. This study reports only registered aggregate evidence and artifact identities.

## 12. Conclusion

The evaluated Elliptic topology is informative but not automatically useful. Genuine GCN edges outperform carefully shuffled edges, proving that edge identity matters under the frozen validation protocol. Yet both GCN and GraphSAGE perform worse with real neighbor messages than with no inter-node messages, and a deterministic feature model ranks first. The coherent interpretation is that the graph carries signal while the evaluated aggregation operators impose a larger cost.

This finding is more useful than a simple “GNNs win” or “graphs do not matter” conclusion. It identifies the mechanism that future work must improve: converting relational information into ranking gains without overwhelming local transaction evidence. It also demonstrates the value of literal topology controls, convergence traces, strong feature baselines, matched seeds, and strict temporal firewalls.

The final temporal question remains open. The authorization boundary is intact, the locked partition was not accessed, and all assessment hypotheses remain `NOT_EXECUTED`. The Phase 25G review also establishes that the current frozen package is not ready to execute or submit: its protocol, dependency closure, schemas, outputs, and recovery behavior require a separately versioned correction. No Phase 25F test metrics exist, and no final-performance claim is made.

## References

1. Weber, M. et al. (2019). *Anti-Money Laundering in Bitcoin: Experimenting with Graph Convolutional Networks for Financial Forensics*. arXiv:1908.02591.
2. Bellei, C. et al. (2024). *The Shape of Money Laundering: Subgraph Representation Learning on the Blockchain with the Elliptic2 Dataset*. arXiv:2404.19109.
3. Errica, F. et al. (2020). “A Fair Comparison of Graph Neural Networks for Graph Classification.” ICLR.
4. Grinsztajn, L., Oyallon, E., and Varoquaux, G. (2022). “Why do tree-based models still outperform deep learning on typical tabular data?” NeurIPS.
5. Kipf, T. N. and Welling, M. (2017). “Semi-Supervised Classification with Graph Convolutional Networks.” ICLR.
6. Hamilton, W. L., Ying, R., and Leskovec, J. (2017). “Inductive Representation Learning on Large Graphs.” NeurIPS.
7. Ying, R. et al. (2019). “GNNExplainer: Generating Explanations for Graph Neural Networks.” NeurIPS.
8. Rossi, E. et al. (2020). *Temporal Graph Networks for Deep Learning on Dynamic Graphs*. arXiv:2006.10637.
9. Xu, D. et al. (2020). “Inductive Representation Learning on Temporal Graphs.” ICLR.
10. Hu, W. et al. (2020). “Open Graph Benchmark: Datasets for Machine Learning on Graphs.” NeurIPS.
11. Davis, J. and Goadrich, M. (2006). “The Relationship Between Precision-Recall and ROC Curves.” ICML.
12. Guo, C. et al. (2017). “On Calibration of Modern Neural Networks.” ICML.
13. Demšar, J. (2006). “Statistical Comparisons of Classifiers over Multiple Data Sets.” *Journal of Machine Learning Research*, 7, 1–30.
14. Lin, T.-Y. et al. (2017). “Focal Loss for Dense Object Detection.” ICCV.
15. Cui, Y. et al. (2019). “Class-Balanced Loss Based on Effective Number of Samples.” CVPR.

## Appendix A. Evidence-status statement

- Development evidence: complete for the registered validation matrix.
- Freeze receipt: complete and checksum bound.
- Owner authorization: absent.
- Locked steps 42–49 access by this phase: no.
- Final predictions and metrics: unavailable.
- Assessment classification if later authorized: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`.

## Appendix B. Figure and table map

- Figure 1: evaluation framework and authorization boundary.
- Figure 2: registered seed-42 convergence curves.
- Figure 3: development model-family AP comparison.
- Figure 4: matched topology effects.
- Figure 5: temporal scope with final performance intentionally pending.
- Figure 6: bounded explanation sensitivity.
- Table 1: dataset and frozen protocol.
- Table 2: validation model comparison.
- Table 3: topology interventions.
- Table 4: per-run convergence audit.
- Table 5: final-assessment status.

## Appendix C. Preserved boundaries from the broader research program

The focused Elliptic study does not supersede the scientific limits recorded for adjacent CETRA-AML work. For compatibility with the earlier evidence ledger, those limits remain explicit:

- `EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE`; unmatched or unfinished extended training cannot support a superiority claim.
- The late-development AMLSim population contains 125 positives among 79,203 evaluated transactions, so aggregate calibration summaries are majority dominated.
- Graph occlusion is model sensitivity, not a causal explanation of laundering behavior.
- The retrieval study has zero human relevance judgments suitable for effectiveness estimation.
- The generation study has zero genuine generated reports suitable for correctness or usefulness evaluation.
- Synthetic subgraph performance retains the classification `SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`.
- No locked test labels were used for the development-validation claims in this manuscript.
