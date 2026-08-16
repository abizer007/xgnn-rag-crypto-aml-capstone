# Phase 7 — CETRA-MoTIF Candidate Architecture

### Scope

P029–P033.

### Status

Complete as an in-house research candidate. No claim of global novelty, deployment readiness, or
statistical significance is made.

### Objective

Develop a motif-temporal dual-resolution graph model with bounded alert subgraphs, verified
account-to-transaction-event relations, causal camouflage views, transaction/subgraph risk heads,
and source-verified typology supervision.

### Major Deliverables

- CETRA-MoTIF sparse dual-resolution architecture
- 391 source-alert and 391 matched non-alert subgraphs
- Ten validation-only development trials and a frozen test firewall
- Exactly two canonical transaction test runs plus held-out typology stress evidence

### Real-Data Evidence

The frozen AMLSim evaluation contains 782 registered subgraphs. The temporal canonical run records
transaction PR-AUC 0.333865 and ROC-AUC 0.974215 versus the frozen Phase 6 PR-AUC 0.039350 and
ROC-AUC 0.965618 in one seed.

### Validation

Five model registrations, ten test-free development trials, two frozen canonical runs, subgraph
checksums, camouflage policies, relation semantics, typology masks, and P029–P033 are validated.

### Important Findings

The recorded Phase 7 run substantially increased ranking PR-AUC, but transaction recall and F1
remain zero at threshold 0.5. Subgraph ranking is weak under the temporal run, the typology head
collapses to fan-in, relation-aware ablation evidence is not supportive, and multi-task evidence is
inconclusive.

### Known Limitations

AMLSim is synthetic; evidence is single-seed; alert subgraphs share accounts; only cycle and fan-in
typologies are source verified; no imbalance treatment, calibration, formal explanation, RAG,
generated report, or dashboard is implemented.

### Authoritative Documentation

- [Phase 7 completion report](../../phase_7_report.md)
- [CETRA-MoTIF architecture](../../cetra_motif_architecture.md)
- [Frozen Phase 7 evidence](../../../evaluation_registry/phase7_evidence.json)
- [Test firewall](../../../evaluation_registry/phase7_test_firewall.yaml)
- [Research hypotheses](../../../evaluation_registry/research_hypotheses_phase7.yaml)
- [Phase 7 configurations](../../../configs/models/phase7/)

### Next Dependency

Phase 8 may evaluate class weighting, focal loss, resampling, graph augmentation, controlled
synthesis, label scarcity, and matched imbalance comparisons. None is implemented here.
