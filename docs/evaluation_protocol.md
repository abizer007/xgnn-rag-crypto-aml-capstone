# Evaluation Protocol

Version: 1.0.0

## Model selection rule

Accuracy is never a primary selection metric. The default primary metric is
illicit-class PR-AUC. A preregistered operational alternative may be recall at a
fixed alert budget or precision at fixed recall. Selection uses validation data
only; a frozen configuration evaluates the test set.

## Predictive evaluation

Report illicit-class PR-AUC, precision, recall, illicit F1, F2, precision at fixed
recall, recall at fixed alert budget, ROC-AUC, MCC, balanced accuracy and the
confusion matrix. Always declare positive-class semantics and label denominator.

## Temporal evaluation

Report mean and worst rolling-fold performance, validation-to-future-test decay,
and drift in scores, features and embeddings. Random-split results are reproduction
evidence and cannot replace chronological results.

## Calibration

Report Brier score, expected and maximum calibration error, calibration slope and
reliability diagrams. Calibrators are fitted on validation predictions only and
compared against uncalibrated scores without changing ranking metrics.

## Explanation evaluation

At matched explanation budgets report fidelity, sufficiency, comprehensiveness,
sparsity, connectedness, selected node/edge/feature fractions, Jaccard stability,
rank correlation, seed and temporal stability, motif agreement and latency. Include
correct illicit predictions and matched error/control cases. Attention is evaluated
as a candidate explanation, never assumed faithful.

## Retrieval evaluation

Use held-out judgments to report Recall@K, Precision@K, MRR and nDCG, plus query
and corpus-version sensitivity. Compare prediction-only, raw-summary and structured
explanation queries under matched retrieval budgets.

## Report evaluation

Report citation precision/coverage, unsupported-claim and contradiction rates,
evidence-sufficiency accuracy and blinded assessment. Report completeness is a
registered secondary diagnostic. `INSUFFICIENT_EVIDENCE` is a valid outcome.

## Operational and governance evaluation

Track training time, peak RAM/VRAM, inference/retrieval/report latency, throughput
and model size. Track alert rate, review load, abstention rate, selective-risk
coverage, group recall gaps and equal-opportunity diagnostics where meaningful.
Do not imply demographic fairness when protected attributes are unavailable.

## Statistical protocol

- Five seeds for manageable experiments.
- At least three seeds for Elliptic2-scale experiments.
- Paired bootstrap confidence intervals.
- Effect sizes and paired significance tests on matched units.
- Multiple-comparison correction for baseline families.
- Per-seed and per-fold results retained as artifacts.

The metric registry in `evaluation_registry/metrics.yaml` defines stable metric IDs,
directions and admissible roles. Its validator rejects `accuracy` as a primary metric.
