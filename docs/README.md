# CETRA-AML Documentation

This directory is the human-readable research record for CETRA-AML. The current verified
boundary is Phase 7 / P033. Phase 8 and later work remains planned.

## Development phases

- [Phase index](phases/README.md) — concise landing pages for Phases 1–7
- [Current project status](PROJECT_STATUS.md) — ledger-derived completion and blocker counts
- [Master execution plan](master_execution_plan.md) — generated human-readable P001–P200 plan
- [Canonical 200-point plan](canonical_200_point_plan.md) — immutable backlog source

The YAML ledger at [`../planning/master_work_breakdown.yaml`](../planning/master_work_breakdown.yaml)
is authoritative for task status. `master_execution_plan.md` is generated from that ledger and
must not be edited manually.

## Architecture

- [Repository architecture](architecture.md)
- [CETRA-MoTIF architecture](cetra_motif_architecture.md)
- [Graph construction](graph_construction.md)
- [Temporal features](temporal_features.md)
- [Motif library](motif_library.md)

## Datasets

- [Dataset catalog](dataset_catalog.md)
- [Dataset acquisition and lawful-use guidance](dataset_acquisition.md)
- [Dataset status](dataset_status.md)
- [Provenance](dataset_provenance.md)
- [Raw-data integrity](raw_data_integrity.md)
- [Machine-readable registry](../data_registry/datasets.yaml)
- [Dataset cards](../data_registry/dataset_cards/)

Raw datasets are not redistributed unless permission is explicitly established. The registry,
cards, checksums, and manifests describe local observations without licensing the underlying data.

## Experiment evidence

- [Evaluation registry](../evaluation_registry/)
- [Metrics registry](../evaluation_registry/metrics.yaml)
- [Phase 5 frozen evidence](../evaluation_registry/phase5_evidence.json)
- [Phase 6 frozen evidence](../evaluation_registry/phase6_evidence.json)
- [Phase 7 frozen evidence](../evaluation_registry/phase7_evidence.json)
- [Phase 7 test firewall](../evaluation_registry/phase7_test_firewall.yaml)

The JSON/YAML registries are machine-readable evidence. Phase reports are human-readable
interpretations and must not override frozen metrics.

## Reproducibility and methodology

- [Evaluation protocol](evaluation_protocol.md)
- [Leakage controls](leakage_controls.md)
- [Split methodology](split_methodology.md)
- [Data protocol](data_protocol.md)
- [Research contract](research_contract.md)
- [Source audit](../research_registry/source_audit.yaml)
- [Evidence matrix](../research_registry/evidence_matrix.yaml)

## Responsible use

- [Responsible-use contract](responsible_use.md)
- [Non-goals](non_goals.md)
- [Reporting contract](reporting_contract.md)

Model scores and motif matches are investigative signals, not proof of money laundering or a
basis for autonomous legal or enforcement action.
