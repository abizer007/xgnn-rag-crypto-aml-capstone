# Elliptic Data Set

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** PENDING_VERIFICATION

**raw format:** three CSV tables

**node types:** [   "transaction" ]

**edge types:** [   "directed payment flow" ]

**task type:** transaction-node illicit classification

**label semantics:** Source classes licit, illicit, and unknown are preserved independently.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** 49 discrete time steps

**feature groups:** [   "94 local features including time step",   "72 aggregated neighbor features" ]

**applicable models:** [   "transaction-node tabular baseline",   "transaction-node static GNN",   "temporal transaction-node model" ]

**applicable split protocols:** [   "elliptic_stratified_random_v1",   "elliptic_temporal_v1" ]

**expected scale:** Locally validated 203769 transaction nodes, 234355 directed edges, and 49 time steps.

**compute risk:** MEDIUM

**known limitations:** [   "Unknown labels dominate",   "source aggregated-neighbour temporal safety is unverified",   "dataset terms remain pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** RAW_SCHEMA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_REAL_LOCAL

**availability blocker:** No technical blocker; publication or redistribution remains blocked on dataset-terms verification.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** elliptic

**local folder:** Elliptic

**source txt path:** data/Elliptic/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS

**preparation status:** TECHNICALLY_MODEL_READY

**canonical name:** Elliptic Data Set

**aliases:** [   "Elliptic",   "Elliptic Bitcoin Dataset" ]

**primary source:** https://www.kaggle.com/datasets/ellipticco/elliptic-data-set

**citation:** Weber et al. (2019), Anti-Money Laundering in Bitcoin, arXiv:1908.02591

**graph unit:** Bitcoin transaction node

**intended project role:** Primary transaction-node benchmark for chronological evaluation, label scarcity, and explanations.

**dataset card path:** data_registry/dataset_cards/elliptic.md

**adapter class:** cetra_aml.data.adapters.EllipticAdapter

**role canonical identifier:** elliptic

**role display name:** Elliptic Data Set

**role local folder:** Elliptic

**role aliases:** [   "Elliptic",   "Elliptic Bitcoin Dataset" ]

**role domain:** cryptocurrency AML

**role network:** Bitcoin

**role currency or asset:** BTC

**role ledger model:** UTXO-based

**role origin:** real

**role research role:** primary benchmark

**role raw format:** three CSV tables without a feature header

**role graph format:** directed transaction-flow graph

**role natural observation unit:** transaction node

**role node meaning:** Bitcoin transaction

**role edge meaning:** directed payment flow between transactions

**role label target:** transaction

**role label granularity:** node

**role label status:** partially labelled multiclass

**role timestamp availability:** 49 native discrete time steps

**role amount availability:** encoded in anonymized features, not a named raw amount field

**role entity identifiers:** [   "txId" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** []

**role intended tasks:** [   "transaction-node classification",   "temporal generalization",   "label-scarcity evaluation" ]

**role supported split strategies:** [   "stratified_random",   "temporal",   "rolling_temporal",   "dataset_native" ]

**role supported graph strategies:** [   "transaction_as_node",   "temporal_snapshot" ]

**role supported temporal features:** [   "native_time_step",   "relative_time" ]

**role supported motif analysis:** limited; transaction-flow topology only

**role adapter identifier:** elliptic

**role schema identifier:** elliptic_csv_2019

**role licence status:** PENDING_VERIFICATION

**role integration status:** complete

**role limitations:** [   "unknown labels dominate",   "raw amount is unavailable",   "source aggregate temporal safety and licence terms remain pending" ]

**evidence class:** REAL_BITCOIN

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** Phase21 predictive evidence; see dataset-specific table rows

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
