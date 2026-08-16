# Phase 6 — Causal Temporal and Contrastive Learning

### Scope

P026–P028.

### Status

Complete.

### Objective

Evaluate causal temporal GNNs, a bounded-history temporal transformer, a causal Haar
wavelet-temporal model, and contrastive temporal pretraining.

### Major Deliverables

- Predict-before-update temporal state with timestamp/transaction-ID order
- Bounded-history transformer and causal Haar wavelet representation
- NT-Xent temporal pretraining with past-only augmentations
- Frozen random/temporal experiment lineage

### Real-Data Evidence

Full AMLSim random and temporal runs completed for four Phase 6 model variants. Pretraining used
926,263 random-split or 923,579 temporal-split training events without validation/test access.

### Validation

Causal ordering, temporal cutoffs, history bounds, future-event rejection, pretraining isolation,
artifact schemas, and CPU smoke tests pass.

### Important Findings

The scratch Temporal GNN recorded temporal PR-AUC 0.039350 and ROC-AUC 0.965618, above the
recorded static references in that seed. Every Phase 6 model nevertheless predicted zero illicit
transactions at threshold 0.5. Contrastive pretraining was functional but did not improve matched
downstream ranking.

### Known Limitations

Evidence is single-seed and AMLSim-only. No imbalance treatment, threshold optimization,
calibration, or statistical-significance study is included.

### Authoritative Documentation

- [Phase 6 completion report](../../phase_6_report.md)
- [Frozen Phase 6 evidence](../../../evaluation_registry/phase6_evidence.json)
- [Phase 6 artifact registry](../../../evaluation_registry/phase6_artifact_registry.yaml)
- [Phase 6 configurations](../../../configs/models/phase6/)

### Next Dependency

Phase 7 consumes causal event/account representations to learn bounded motif-aware subgraphs.
