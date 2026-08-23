# CETRA-AML Documentation Hub

**Current checkpoint:** Phase 9A — Feature-Level Explainability / Partial, Evidence-Gated.<br>
The validated machine-readable authority is
[`planning/master_work_breakdown.yaml`](../planning/master_work_breakdown.yaml); this repository
currently records 40 complete, 4 partial, and 156 planned tasks across P001–P200.

## Project

- [Repository overview](../README.md)
- [Current project status](../PROJECT_STATUS.md)
- [Architecture and 24-phase roadmap](architecture_and_roadmap.md)
- [Generated master execution plan](master_execution_plan.md)
- [Canonical 200-point plan](canonical_200_point_plan.md)
- [Reproducibility](reproducibility.md)
- [Responsible use](responsible_use.md)
- [Research contract](research_contract.md)
- [Non-goals](non_goals.md)

`master_execution_plan.md` is generated from the YAML ledger and must not be edited manually.
Historical reports remain immutable handoffs; later readiness changes are documented in current
status and MDA reports rather than backdated into old phases.

## Data

- [Dataset catalog](dataset_catalog.md)
- [Dataset status](dataset_status.md)
- [Dataset acquisition and lawful-use guidance](dataset_acquisition.md)
- [Dataset provenance](dataset_provenance.md)
- [Raw-data integrity](raw_data_integrity.md)
- [Dataset role analysis](dataset_role_analysis.md)
- [Multi-dataset task contracts](multi_dataset_task_contracts.md)
- [Split methodology](split_methodology.md)
- [Leakage controls](leakage_controls.md)
- [Graph construction](graph_construction.md)
- [Structural features](structural_features.md)
- [Temporal features](temporal_features.md)
- [Motif library](motif_library.md)
- [Machine-readable dataset registry](../data_registry/datasets.yaml)
- [Dataset cards](../data_registry/dataset_cards/)

Raw presence is not redistribution authority or model readiness. Unknown labels remain distinct
from benign labels, and source conflicts remain explicit.

## Modeling

- [Phase 4 baseline specification](phase_4_baselines.md)
- [Phase 4 model readiness](phase_4_model_readiness.md)
- [Phase 5 static GNN report](phase_5_report.md)
- [Phase 6 temporal report](phase_6_report.md)
- [CETRA-MoTIF architecture](cetra_motif_architecture.md)
- [Phase 7 report](phase_7_report.md)
- [CETRA-RARE architecture](cetra_rare_architecture.md)
- [Phase 8 report](phase_8_report.md)
- [CETRA portability contract](cetra_portability_contract.md)
- [CETRA-GUARD architecture](cetra_guard_architecture.md)
- [Granularity-aware AML contract](granularity_aware_aml_contract.md)
- [Compute environment](compute_environment.md)

### Multi-Dataset Activation

- [MDA-A — local readiness](multi_dataset_activation_a_report.md)
- [MDA-B — Elliptic portability](multi_dataset_activation_b_report.md)
- [MDA-C — forward graph-utility study](multi_dataset_activation_c_report.md)
- [MDA-D — Ethereum/Elliptic2 granularity study](multi_dataset_activation_d_report.md)

## Explainability

- [Phase 9A authoritative report](phase_9a_report.md)
- [Feature explanation contract](feature_explanation_contract.md)
- [Phase 9A evidence](../evaluation_registry/phase9a_evidence.json)
- [Global SHAP registry](../evaluation_registry/phase9a_global_shap.json)
- [Privacy-preserving local explanations](../evaluation_registry/phase9a_local_explanations.json)
- [Explanation firewall](../evaluation_registry/phase9a_explanation_firewall.yaml)
- [Phase 9A hypotheses](../evaluation_registry/phase9a_hypotheses.yaml)
- [Phase 9A research claims](../evaluation_registry/research_claims_phase9a.yaml)

Phase 9A supports feature-level TreeSHAP for the frozen Ethereum HGB only. Graph, attention, node,
edge, and subgraph explanation remain evidence-gated.

## Evaluation and provenance

- [Results summary](results_summary.md)
- [Evaluation protocol](evaluation_protocol.md)
- [Metrics registry](../evaluation_registry/metrics.yaml)
- [Evaluation registry](../evaluation_registry/)
- [Evidence matrix](../research_registry/evidence_matrix.yaml)
- [Source audit](../research_registry/source_audit.yaml)
- [Phase 7 hypotheses](../evaluation_registry/research_hypotheses_phase7.yaml)
- [Phase 8 hypotheses](../evaluation_registry/research_hypotheses_phase8.yaml)
- [Multi-dataset hypotheses](../evaluation_registry/multi_dataset_hypotheses.yaml)
- [Model/readiness registry](../evaluation_registry/multi_dataset_model_readiness.yaml)

Machine-readable evidence overrides prose if an accidental discrepancy is found. Failed or
invalidated attempts remain in their registered firewall/audit trail.

## Historical handoffs

1. [Phase 1 foundation landing page](phases/phase_01/README.md)
2. [Phase 2 implementation report](phase_2_report.md)
3. [Phase 3 completion report](phase_3_report.md)
4. [Phase 4 completion report](phase_4_report.md)
5. [Phase 5 completion report](phase_5_report.md)
6. [Phase 6 completion report](phase_6_report.md)
7. [Phase 7 completion report](phase_7_report.md)
8. [Phase 8 completion report](phase_8_report.md)
9. [Phase 9A feature-first explainability report](phase_9a_report.md)

The [phase landing-page index](phases/README.md) provides shorter summaries. MDA-A through MDA-D
are intervening bounded research sprints and are linked in the Modeling section above.

## Responsible-use boundary

Outputs are research risk scores, model classifications, and explanations of model behavior. They
are not proof of criminal conduct, legal or sanctions determinations, beneficial-ownership
evidence, or substitutes for investigator judgment.
