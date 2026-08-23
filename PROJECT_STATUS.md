# CETRA-AML Project Status

**Checkpoint:** Phase 9A — Feature-Level Explainability / `PARTIAL_EVIDENCE_GATED`<br>
**Validated ledger:** 40 complete · 4 partial · 156 planned · 200 total across 24 phases<br>
**Authoritative handoff:** [Phase 9A report](docs/phase_9a_report.md)

The machine-readable authority is
[`planning/master_work_breakdown.yaml`](planning/master_work_breakdown.yaml). The generated
[`docs/master_execution_plan.md`](docs/master_execution_plan.md) must match it. Historical phase
reports retain the status and next-step language that was correct when each report was written.

## Current task boundary

- P001–P008, P011–P012, P015–P042, P046, and P050 are complete.
- P009–P010 and P013–P014 are partial.
- P043–P045, P047–P049, P051, and P052–P200 remain planned/evidence-gated.
- Phase 9 is partial: feature-level explanation is supported for one frozen Ethereum HGB; graph,
  attention, node, edge, and subgraph explanation paths have not been executed.

## Strongest supported evidence

- AMLSim temporal transaction ranking progressed from Phase 6 Temporal GNN PR-AUC `0.039350`, to
  CETRA-MoTIF `0.333865`, to CETRA-RARE `0.489978` in frozen single-seed evidence. All three still
  predict zero positives at threshold 0.5.
- MDA-D's frozen Ethereum account HGB records test PR-AUC `0.997612`, ROC-AUC `0.997894`, and
  confusion matrix TN 370 / FP 5 / FN 6 / TP 322. This is a source-constructed tabular benchmark,
  not general Ethereum AML capability.
- Elliptic2 core-subgraph GraphSAGE records test PR-AUC `0.027617`; validation real/no-edge/shuffled
  controls do not support material topology value. The registered decision is `D-PATH-4`.
- Phase 9A reproduces exact HGB prediction parity and explains all 703 test accounts with
  probability-space interventional TreeSHAP. Background Kendall's W is `0.992778`; the top three
  features carry `55.31%` of attribution mass. The decision is
  `XAI-PATH-2 — SHORTCUT-DOMINATED`.

## Model and data readiness

AMLSim is prepared synthetic evidence. Elliptic, the Elliptic++ transaction view, Elliptic2
subgraphs, Ethereum accounts after registered quarantine, YelpChi, and Amazon are technically
usable for their declared views, subject to task, semantics, and terms constraints. IBM AML and
PaySim remain partially prepared; IEEE-CIS is schema-blocked; AMLworld is access-blocked. Local
presence is not licence approval or scientific readiness. See the
[dataset catalog](docs/dataset_catalog.md) and
[`data_registry/datasets.yaml`](data_registry/datasets.yaml).

## Unresolved scientific issues

- Phase 5–9A canonical evidence is largely single-seed; statistical significance and broader
  generalization are untested.
- Severe AMLSim threshold collapse remains unresolved despite ranking improvements.
- The Ethereum benchmark is concentrated in correlated features; many source semantics remain
  `SEMANTICS_UNVERIFIED`; SHAP is reference-dependent and non-causal.
- Elliptic2 background-native features and bounded context are not activated, and current topology
  utility evidence is not supportive.
- No human explanation-usefulness study, calibration, abstention governance, RAG, generated report,
  dashboard, cross-chain validation, or deployment validation exists.

## Next evidence gate

MDA-E—not automatic Phase 10 implementation—is the registered next gate. It requires Elliptic2's
43 native background-node fields, 95 native background-edge fields, disk-backed background
indexing, deterministic bounded one-hop context, feature utility controls, no-edge controls, and
shuffled-topology controls. Graph explainers advance only after a graph predictor is supported.

For detail, see the [results summary](docs/results_summary.md),
[architecture and roadmap](docs/architecture_and_roadmap.md), and
[reproducibility guide](docs/reproducibility.md).
