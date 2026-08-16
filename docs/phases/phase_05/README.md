# Phase 5 — Static Sparse GNN Benchmark

### Scope

P022–P025.

### Status

Complete.

### Objective

Benchmark GCN, GraphSAGE, GAT, GIN, and Skip-GCN under common sparse, leakage-safe AMLSim
transaction-classification contracts.

### Major Deliverables

- Five sparse GNN architectures with a common transaction-risk interface
- Train-edge-only message passing and split-visible graph loading
- Random and temporal full-data configurations
- Frozen checkpoint, configuration, split, and metric lineage

### Real-Data Evidence

Ten full AMLSim runs were completed: five architectures across random and temporal splits, using
one deterministic seed.

### Validation

Architecture, sparse topology, split isolation, artifact schema, frozen evidence, and CPU smoke
tests pass. Full confusion matrices and checkpoints are checksum-linked.

### Important Findings

On the temporal split, GAT recorded PR-AUC 0.007390 and GIN 0.006504. Fixed-threshold behavior
ranged from negative-class collapse to near-all-positive prediction; no best-model or significance
claim is made.

### Known Limitations

Evidence is single-seed and AMLSim-only. Static GNNs do not model event history causally, and the
0.5 decision threshold is not tuned.

### Authoritative Documentation

- [Phase 5 completion report](../../phase_5_report.md)
- [Frozen Phase 5 evidence](../../../evaluation_registry/phase5_evidence.json)
- [Phase 5 artifact registry](../../../evaluation_registry/phase5_artifact_registry.yaml)
- [Phase 5 configurations](../../../configs/models/phase5/)

### Next Dependency

Phase 6 retains the transaction-risk contract while adding causal temporal state and pretraining.
