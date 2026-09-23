# Elliptic2

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** Apache-2.0 repository; dataset terms PENDING_VERIFICATION

**raw format:** five CSV tables

**node types:** [   "Bitcoin cluster" ]

**edge types:** [   "directed background transaction" ]

**task type:** suspicious-subgraph classification

**label semantics:** Suspicious and licit labels apply to subgraphs, not inferred node labels.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** Preserve only source-provided temporal fields.

**feature groups:** [   "background nodes",   "background edges",   "subgraph membership",   "subgraph labels" ]

**applicable models:** [   "connected-component subgraph classifier" ]

**applicable split protocols:** [   "elliptic2_subgraph_random_v1" ]

**expected scale:** Locally validated 121810 labeled subgraphs, 49299864 background nodes, and 196215606 background edges.

**compute risk:** HIGH

**known limitations:** [   "Approximately 88.25 GB raw storage",   "shared background graph is disclosed rather than claimed entity-disjoint",   "temporal support is unverified",   "data terms remain pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** FULL_FIVE_TABLE_ACQUISITION_PRESENT

**checksum status:** SHA256_AND_EXACT_ROW_COUNTS_VERIFIED

**schema status:** FIVE_REQUIRED_TABLES_VALID

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_SUBGRAPH_VIEW

**availability blocker:** No acquisition blocker; full background feature engineering and dataset-terms verification remain open.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** elliptic2

**local folder:** Elliptic2

**source txt path:** data/Elliptic2/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS

**preparation status:** SUBGRAPH_READY

**canonical name:** Elliptic2

**aliases:** [   "Elliptic 2" ]

**primary source:** https://github.com/MITIBMxGraph/Elliptic2

**citation:** Bellei et al. (2024), The Shape of Money Laundering, arXiv:2404.19109

**graph unit:** labeled Bitcoin cluster subgraph in a background graph

**intended project role:** Disjoint-subgraph research in explicit metadata, fixture, subset, and full modes.

**dataset card path:** data_registry/dataset_cards/elliptic2.md

**adapter class:** cetra_aml.data.adapters.Elliptic2Adapter

**role canonical identifier:** elliptic2

**role display name:** Elliptic2

**role local folder:** Elliptic2

**role aliases:** [   "Elliptic 2" ]

**role domain:** cryptocurrency AML

**role network:** Bitcoin

**role currency or asset:** BTC

**role ledger model:** UTXO-derived cluster graph

**role origin:** real

**role research role:** large-scale subgraph benchmark

**role raw format:** five locally validated CSV tables

**role graph format:** labelled subgraphs in a background directed graph

**role natural observation unit:** subgraph

**role node meaning:** Bitcoin cluster

**role edge meaning:** aggregate transaction relation

**role label target:** subgraph

**role label granularity:** subgraph

**role label status:** binary licit/suspicious labels on 121810 connected-component subgraphs

**role timestamp availability:** unverified for the prepared labeled-subgraph view

**role amount availability:** native background-edge value fields; not materialized in the bounded prepared view

**role entity identifiers:** [   "clId" ]

**role subgraph identifiers:** [   "ccId" ]

**role typology or scenario labels:** []

**role intended tasks:** [   "subgraph classification",   "disjoint-subgraph evaluation" ]

**role supported split strategies:** [   "official_subgraph",   "connected_component_disjoint" ]

**role supported graph strategies:** [   "subgraph_classification",   "background_graph" ]

**role supported temporal features:** []

**role supported motif analysis:** derivable from source-defined subgraph structure

**role adapter identifier:** elliptic2

**role schema identifier:** elliptic2_expected_csv

**role licence status:** repository Apache-2.0; dataset terms PENDING_VERIFICATION

**role integration status:** complete

**role limitations:** [   "approximately 88.25 GB raw scale",   "shared background context is not claimed entity-disjoint",   "temporal support and data terms pending" ]

**evidence class:** REAL_BITCOIN

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** Phase21 predictive evidence; see dataset-specific table rows

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
