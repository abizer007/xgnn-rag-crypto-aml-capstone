# CETRA-AML Project Status

Status is derived from [`planning/master_work_breakdown.yaml`](../planning/master_work_breakdown.yaml)
and was validated at the Phase 7 publication checkpoint.

| Field | Current value |
|---|---|
| Latest completed phase | Phase 7 — CETRA-MoTIF candidate architecture |
| Latest completed task | P033 — source-verified typology supervision and held-out stress testing |
| Complete tasks | 25 |
| Partial tasks | 6 |
| Blocked-schema tasks | 1 |
| Blocked-validation tasks | 1 |
| Planned tasks | 167 |
| Total tasks | 200 across 24 phases |
| Canonical model-ready dataset | AMLSim Example Dataset |
| Latest authoritative handoff | [`phase_7_report.md`](phase_7_report.md) |
| Next planned phase | Phase 8 / P034–P042 — class imbalance and data scarcity |

## Completed research boundary

P001–P006 and P015–P033 are complete. Phase 2 remains deliberately mixed: P007–P010 and
P013–P014 are `PARTIAL`, P011 is `BLOCKED_SCHEMA`, and P012 is `BLOCKED_VALIDATION`.
P034–P200 remain planned. A task is not promoted merely because a local folder or source URL
exists.

## Current evidence

- Phase 5 records ten single-seed full AMLSim static-GNN runs.
- Phase 6 records causal temporal, bounded-history transformer, causal Haar-wavelet, and
  contrastively pretrained temporal models.
- Phase 7 records ten test-free development trials, two frozen canonical test runs, 782
  registered subgraphs, and held-out typology stress evidence.
- The Phase 7 temporal transaction PR-AUC is 0.333865 versus the frozen Phase 6 reference
  0.039350 in one canonical seed. Both models retain zero illicit recall at threshold 0.5.

## Principal limitations

- AMLSim is synthetic and is the only fully model-ready dataset.
- Several real datasets remain blocked by licences, acquisition, schema, scale, or labels.
- Phase 5–7 evidence is single-seed; no statistical-significance claim is available.
- Transaction predictions still collapse to the negative class at threshold 0.5.
- Phase 8 imbalance treatment, formal explainability, calibration, governance, RAG, report
  generation, and the investigator dashboard are not implemented.

See the [Phase 7 report](phase_7_report.md) for the complete evidence and the
[phase index](phases/README.md) for earlier handoffs.
