# Phase 25G temporal-robustness assessment

## Evidence status

The frozen retrospective assessment for native time steps 42-49 was not executed. Owner authorization is absent, and the independent protocol audit found blocking inconsistencies that require a separately versioned protocol and freeze receipt. No Phase 25F or Phase 25G final predictions or test metrics exist.

| Required view | Status | Permitted statement |
|---|---|---|
| Pooled AP and ROC-AUC on steps 42-49 | `NOT_EXECUTED` | No final ranking claim. |
| Per-step evaluated rows, positives, prevalence, AP, and ROC-AUC | `NOT_EXECUTED` | No fabricated trend or missing-class substitution. |
| Frozen-threshold precision, recall, F1, F2, and confusion matrix | `NOT_EXECUTED` | No operational decision claim. |
| Precision@100/500 and recall@100/500 | `NOT_EXECUTED` | No alert-budget claim. |
| Step 42 versus steps 43-49 | `NOT_EXECUTED` | The step-43 historical marker remains contextual, not causal. |
| Ranking stability across time | `NOT_EXECUTED` | H4 remains unresolved. |

## Registered analysis contract for a future, valid package

For every assessment time step, report the evaluated row count, positive count, prevalence, AP, and ROC-AUC when both classes are present. Report frozen-threshold precision and recall beside AP; never use AP without prevalence. A single-class time step must be marked undefined for metrics that require both classes rather than silently coerced to zero. Pooled metrics, per-step descriptive values, matched-seed effects, and alert-budget metrics must remain distinct.

The analysis must use only the already frozen checkpoints and validation-selected thresholds. Test values must not trigger checkpoint replacement, threshold retuning, feature changes, preprocessing changes, hypothesis changes, or selective omission. Accuracy is not a primary model-selection metric.

## Structural temporal audit completed without labels

The topology/native-time audit found 203,769 nodes, 234,355 edges, and zero temporal-order violations. At cutoffs 34, 41, and 42-49, it found zero visible message sources whose normalized GCN contribution depended on a future outgoing edge. Existing Phase 25C evidence also reports zero direct or multi-hop future-to-development message paths.

This does not cure the protocol conflict. Fifteen frozen Phase 25A/B GCN records tensorized all feature rows, including 36,824 after the validation cutoff, while the frozen protocol categorically forbids future node, edge, feature, or statistic access. The observed graph gives no evidence that future topology changed the registered predictions, but compliance with a categorical access contract cannot be inferred from absence of a functional path.

## H4 disposition

H4 asks whether ranking quality varies over final time steps, with step 43 as a historically motivated inspection boundary. Status: `NOT_EXECUTED`. No direction, effect magnitude, confidence statement, or causal interpretation is available.

## Conclusion

Temporal leakage-path evidence is favorable but protocol conformance is not. Temporal performance robustness remains unknown. The package must be repaired and refrozen before authorization can lead to an assessment.
