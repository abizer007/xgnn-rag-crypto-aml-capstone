# Phase 8 — CETRA-RARE and unified imbalance benchmark

### Scope

P034–P042.

### Status

Complete for bounded single-seed AMLSim methodology evidence. Real LLM generation is separately
blocked as `EXECUTION_BLOCKED_NO_PROVIDER`. CETRA-RARE remains a candidate in-house design; no
global novelty, significance, robustness, deployment, or superiority claim is made.

### Major deliverables

- class-weighted, focal, SMOTE, SMOTE-Tomek, adapted graph oversampling, and causal augmentation baselines;
- the rarity/focal/ranking CETRA-RARE transaction objective and validation-only component diagnostics;
- 32 test-free development trials and ten frozen canonical method configurations;
- exactly 20 canonical method/split test evaluations and a separate 30-cell scarcity firewall;
- schema-guided synthesis interface, deterministic compiler fixtures, and quantitative realism/contamination controls;
- frozen evidence, failure registry, research claims, novelty ledger, and machine-readable plotting tables.

### Principal finding

On temporal AMLSim, CETRA-RARE PR-AUC is 0.489978 versus frozen CETRA-MoTIF 0.333865. ROC-AUC is
0.968111 versus 0.974215. Both have precision, recall, and illicit F1 zero at threshold 0.5, so the
fixed-decision collapse remains unresolved.

### Synthesis status

Ten deterministic fixtures passed contamination checks, but a two-sample classifier achieved
ROC-AUC 1.0 against real training positives. They are compiler diagnostics, not realistic LLM
training evidence. No real provider was available and no synthetic benchmark row was fabricated.

### Authoritative documentation

- [Phase 8 completion report](../../phase_8_report.md)
- [CETRA-RARE architecture](../../cetra_rare_architecture.md)
- [Frozen Phase 8 evidence](../../../evaluation_registry/phase8_evidence.json)
- [Phase 8 test firewall](../../../evaluation_registry/phase8_test_firewall.yaml)
- [Phase 8 configuration registry](../../../configs/models/phase8/)

### Next dependency

Phase 9 may consume the frozen checkpoints, predictions, feature views, hard-negative audits, and
failure identifiers for P043–P051 post-hoc explanation methods. No Phase 9 implementation exists.
