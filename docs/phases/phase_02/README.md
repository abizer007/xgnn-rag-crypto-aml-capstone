# Phase 2 — Dataset Integration

### Scope

P006–P014.

### Status

Mixed and explicitly documented: P006 is complete; P007–P010 and P013–P014 are partial;
P011 is `BLOCKED_SCHEMA`; P012 is `BLOCKED_VALIDATION`.

### Objective

Implement capability-aware dataset discovery, adapters, integrity checks, cards, provenance, and
fail-closed validation without treating file presence as scientific readiness.

### Major Deliverables

- Eleven registered dataset adapters and cards
- Bounded inspection and streaming SHA-256 inventory
- Typed canonical handoffs and schema/semantic validation
- Lawful-acquisition, provenance, and local-storage policies

### Real-Data Evidence

Ten dataset folders and two auxiliary sources were inventoried locally. AMLSim is the only dataset
with a validated prepared artifact. Elliptic2 is incomplete and zero-byte; Ethereum validation
fails on duplicate identifiers including one contradictory label.

### Validation

Registry, card, integrity, fixture, report, and adapter tests pass. Dataset-specific validation
remains failed or blocked where the underlying evidence is inadequate.

### Important Findings

Raw presence is not equivalent to redistribution permission or model readiness. Unknown and
conflicting labels are never mapped to benign automatically.

### Known Limitations

Licensing, scalable preparation, incomplete downloads, inaccessible sources, and unresolved labels
prevent full multi-dataset integration.

### Authoritative Documentation

- [Phase 2 implementation report](../../phase_2_report.md)
- [Dataset catalog](../../dataset_catalog.md)
- [Dataset registry](../../../data_registry/datasets.yaml)
- [Dataset cards](../../../data_registry/dataset_cards/)
- [Source audit](../../../research_registry/source_audit.yaml)

### Next Dependency

Phase 3 uses only permitted, validated capabilities to build immutable splits and graph artifacts.
