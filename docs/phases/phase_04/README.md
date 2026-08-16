# Phase 4 — Classical, Hybrid, and MLP Baselines

### Scope

P020–P021.

### Status

Complete as a reproducible baseline implementation and bounded AMLSim smoke-evidence phase.

### Objective

Establish feature-only, classical, hybrid, and MLP reference systems before introducing GNNs.

### Major Deliverables

- Dummy, linear, tree, ensemble, and histogram-gradient baselines
- Transaction, structural, temporal, and combined MLP views
- Train-only preprocessing and model-readiness contracts
- Artifact lineage and smoke-evidence registries

### Real-Data Evidence

Bounded AMLSim smoke runs completed. The evidence is implementation smoke evidence, not a full
benchmark or statistical comparison.

### Validation

Model contracts, feature views, train-only transforms, metric semantics, schemas, artifacts, and
CPU-compatible smoke runs are validated.

### Important Findings

Rare-event PR-AUC and illicit-class F1 provide materially different information from overall
accuracy; fixed-threshold minority collapse is already visible in baseline behavior.

### Known Limitations

Phase 4 smoke results are subsampled, single-seed evidence and must not be interpreted as final
model rankings.

### Authoritative Documentation

- [Phase 4 completion report](../../phase_4_report.md)
- [Baseline specification](../../phase_4_baselines.md)
- [Model readiness](../../phase_4_model_readiness.md)
- [Smoke evidence](../../../evaluation_registry/phase4_smoke_evidence.json)

### Next Dependency

Phase 5 evaluates sparse static GNN architectures on the same immutable AMLSim contracts.
