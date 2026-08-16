# Phase 3 — Leakage-Safe Graph and Temporal Pipeline

### Scope

P015–P019.

### Status

Complete. Phase 2 blockers remain unchanged.

### Objective

Create immutable random, temporal, subgraph, and typology partitions; construct graph views;
derive causal structural/temporal features; and detect registered AML motifs.

### Major Deliverables

- Versioned split manifests, fingerprints, and leakage audits
- AMLSim graph and train-visible topology contracts
- Structural and causal temporal feature registries
- Twenty-definition motif library and deterministic detectors

### Real-Data Evidence

The AMLSim pipeline produced 1,323,234 causal temporal-feature rows, a 391-alert subgraph registry,
and 1,922 real-local alert-subgraph motif matches. Raw inputs were not modified.

### Validation

Schema, split, graph, feature, motif, causality, future-information adversarial, and CPU smoke tests
pass. Immutable split metadata is checksum-tracked.

### Important Findings

Timestamp plus transaction-ID ordering and split-visible topology are necessary to avoid subtle
future-information leakage in financial graphs.

### Known Limitations

AMLSim remains synthetic; subgraph partitions share accounts; several external datasets remain
unavailable for downstream preparation.

### Authoritative Documentation

- [Phase 3 completion report](../../phase_3_report.md)
- [AMLSim split report](../../amlsim_phase3_split_report.md)
- [Split methodology](../../split_methodology.md)
- [Leakage controls](../../leakage_controls.md)
- [Phase 3 artifact registry](../../../evaluation_registry/phase3_artifacts.yaml)

### Next Dependency

Phase 4 consumes frozen split and feature contracts for non-graph and hybrid baselines.
