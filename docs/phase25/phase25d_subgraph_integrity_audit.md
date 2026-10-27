# Phase 25D Subgraph Integrity Audit

The audit used 521 training and 122 validation subgraphs. No test subgraph or test label was loaded.

Artifact fields `source_label_type`, the subgraph-ID prefix, source provenance, matched-source linkage, and typology missingness directly encode the constructed target. The Phase 25C tensor builder excludes those fields, so no direct model-input label leakage was found, but downstream/dashboard consumers must continue to exclude them.

Train/validation transaction overlap is 0; account overlap is 199, so entity-disjoint generalization is not claimed.

## Simple baselines

- Aggregated model-accessible tensors: logistic AP 1.000000; HGB AP 0.982495.
- Size/time record metadata: logistic AP 1.000000; HGB AP 1.000000.
- Non-deployable construction probes: member fraud fraction AP 1.000000; alert-ID fraction AP 1.000000; transaction-ID gap AP 1.000000.

Conclusion: `SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`. The near-perfect synthetic subgraph score must not be presented as real-world laundering detection.
