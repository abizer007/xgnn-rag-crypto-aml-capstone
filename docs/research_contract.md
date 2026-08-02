# CETRA-AML Scientific Research Contract

Version: 1.0.0
Status: Phase 1 contract; no experimental claims

## Project definition

CETRA-AML is a temporally robust and uncertainty-aware cryptocurrency AML
framework that is contracted to:

1. represent blockchain and synthetic financial data as directed, temporal,
   attributed and, where appropriate, heterogeneous graphs;
2. perform transaction- or entity-level illicit-risk prediction;
3. perform suspicious-subgraph or laundering-path prediction;
4. learn from limited labels through contrastive pretraining;
5. address severe class imbalance through controlled, matched comparisons;
6. produce node, edge, feature and subgraph explanations;
7. estimate calibrated confidence and support abstention;
8. transform graph explanations into structured retrieval queries;
9. retrieve regulations, red flags, typologies, threat intelligence and historical
   cases from a versioned AML corpus;
10. generate citation-constrained investigation reports;
11. expose frozen outputs through an investigator dashboard; and
12. evaluate detection, explanations, calibration, retrieval, reports, robustness,
   resource usage and investigator usefulness.

The dashboard is an engineering deliverable scheduled after core integration. It
is not the scientific contribution. Detection remains independently auditable and
the language model remains downstream of the detector in the initial system.

## Research questions and falsifiable hypotheses

### RQ1

**Does contrastive temporal graph pretraining improve illicit-class detection
under scarce labels and future-time evaluation?**

H1.1: At 1%, 2%, 5% and 10% retained training labels, a contrastively pretrained
temporal encoder will improve illicit-class PR-AUC over the strongest matched
supervised temporal or static graph baseline. The hypothesis is falsified if the
paired improvement is non-positive or disappears under strict future-time testing.

H1.2: The relative improvement will remain under chronological holdout, rolling
folds and inductive evaluation and will not depend solely on a random split. It is
falsified if gains occur only in random or transductive settings.

Minimum evidence:

- Elliptic plus Elliptic++ or one independently justified second strict regime;
- identical features, allowed graph information, splits and selection budgets;
- GCN, GraphSAGE, GAT, GIN, temporal and GCPAL-like contrastive baselines;
- all label fractions 1%, 2%, 5%, 10% and 20%;
- five seeds for manageable runs and at least three for Elliptic2-scale runs;
- paired confidence intervals, effect sizes and corrected paired significance tests;
- illicit PR-AUC as primary, with recall/precision at operational thresholds;
- strict disclosure of transductive versus temporal pretraining information.

### RQ2

**Can a jointly constrained explanatory subgraph be more faithful, stable and
structurally meaningful than independent post-hoc explainers?**

H2.1: At matched node/edge/feature budgets, the learned explanation mask will
improve fidelity or stability over GNNExplainer, PGExplainer and GraphLIME without
materially degrading predictive performance. It is falsified if improvements are
absent at matched sparsity or require unacceptable detector degradation.

H2.2: On datasets with simulator or canonical motif labels, learned explanatory
subgraphs will have greater motif agreement and connectedness than post-hoc
baselines. It is falsified if motif agreement is no better than matched random or
post-hoc explanations, or if apparent agreement is caused by train/test overlap.

Minimum evidence:

- matched explanation budgets across all explainers;
- correctly detected illicit cases plus matched false positives, false negatives
  and true negatives;
- fidelity, sufficiency, comprehensiveness, sparsity, connectedness, Jaccard/rank
  stability, seed stability, temporal stability and motif agreement;
- harmless perturbation and future-fold evaluation;
- at least two datasets or one real benchmark plus a held-out synthetic typology set;
- confidence intervals and explicit detector-performance trade-offs.

### RQ3

**Does explanation-conditioned retrieval provide more relevant and defensible
evidence than prediction-only or raw-transaction retrieval?**

H3.1: A structured query derived from the graph explanation will improve Recall@K
or nDCG over both mandatory baselines under the same corpus, filter and reranking
budget. It is falsified if it does not outperform both baselines on held-out judgments.

H3.2: Reports grounded in explanation-conditioned results will reduce unsupported
claims or improve citation precision without reducing evidence sufficiency accuracy.
It is falsified if relevance gains do not propagate to grounding quality or if
contradiction/unsupported-claim rates worsen.

Minimum evidence:

- a versioned, checksum-tracked AML corpus with passage-level provenance;
- approximately 200–500 explanation–passage relevance judgments;
- at least two annotators on a representative subset and agreement reporting;
- prediction-only, raw transaction-summary and explanation-conditioned queries;
- Recall@K, Precision@K, MRR, nDCG, query and corpus-version sensitivity;
- citation precision/coverage, unsupported-claim and contradiction rates,
  evidence-sufficiency accuracy and blinded report assessment;
- frozen detector outputs so the LLM cannot change the detector label.

## Claim discipline

Thresholds above are go/no-go requirements, not predicted results. Null or negative
findings must be recorded. No component becomes a contribution merely because it
was implemented. Claims must identify dataset, graph unit, split, metric, seed
protocol, uncertainty and corpus version.
