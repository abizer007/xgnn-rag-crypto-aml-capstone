# Phase 1 — Research Foundation and Contracts

### Scope

P001–P005.

### Status

Complete. This phase defines contracts; it does not claim real-data integration, model training,
retrieval, generated reports, or a dashboard.

### Objective

Fix the research scope, repository standards, reproducible environment, dataset strategy, and
literature-evidence contract before implementation work begins.

### Major Deliverables

- Versioned research and non-goal contracts
- Python 3.11 source-layout project, validation conventions, and CI
- Canonical 200-task backlog and machine-readable ledger
- Dataset, evaluation, evidence, and responsible-use protocols

### Real-Data Evidence

None. Phase 1 is a contract phase and makes no execution claim about research datasets.

### Validation

The canonical plan, ledger, registries, schemas, and generated plan are covered by fail-closed
validators and the repository test suite.

### Important Findings

The program requires leakage-safe temporal evaluation, PR-AUC-led model selection, explicit
unknown-label handling, reproducible artifacts, and evidence-grounded claims.

### Known Limitations

Phase 1 provides interfaces and governance only; later phases supply implementations and evidence.

### Authoritative Documentation

- [Research contract](../../research_contract.md)
- [Repository architecture](../../architecture.md)
- [Evaluation protocol](../../evaluation_protocol.md)
- [Responsible use](../../responsible_use.md)
- [Canonical plan](../../canonical_200_point_plan.md)

### Next Dependency

Phase 2 consumes the data, provenance, and validation contracts to implement dataset adapters.
