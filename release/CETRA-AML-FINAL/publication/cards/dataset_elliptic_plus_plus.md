# Elliptic++

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** PENDING_VERIFICATION

**raw format:** multiple CSV transaction, address, and edge tables

**node types:** [   "transaction",   "address",   "user entity" ]

**edge types:** [   "transaction flow",   "address interaction",   "address-transaction" ]

**task type:** transaction and address illicit classification

**label semantics:** Source transaction and address classes; exact release domains remain pending local verification.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** block/time fields are preserved without alignment assumptions.

**feature groups:** [   "transaction features",   "address behavioural features" ]

**applicable models:** [   "transaction-node tabular baseline",   "transaction-node static GNN",   "temporal transaction-node model" ]

**applicable split protocols:** [   "elliptic_plus_plus_stratified_random_v1",   "elliptic_plus_plus_temporal_v1" ]

**expected scale:** Transaction view locally validates 203769 nodes and 234355 edges; nine source tables are checksummed and inventoried.

**compute risk:** MEDIUM

**known limitations:** [   "Address and bipartite views remain blocked on exact view-level duplicate/missingness audits",   "data terms remain pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** RAW_SCHEMA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_TRANSACTION_VIEW

**availability blocker:** No transaction-view technical blocker; address/bipartite views and terms verification remain open.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** elliptic_plus_plus

**local folder:** Elliptic++

**source txt path:** data/Elliptic++/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_OBSERVED_SCHEMA

**preparation status:** TECHNICALLY_MODEL_READY_TRANSACTION_VIEW

**canonical name:** Elliptic++

**aliases:** [   "Elliptic Plus Plus" ]

**primary source:** https://github.com/git-disl/EllipticPlusPlus

**citation:** Bellei et al. (2023), Demystifying Fraudulent Transactions and Illicit Nodes, arXiv:2306.06108

**graph unit:** Bitcoin transaction/address/entity multi-graph

**intended project role:** Independent behavioural and temporal validation; never automatically concatenated with Elliptic.

**dataset card path:** data_registry/dataset_cards/elliptic_plus_plus.md

**adapter class:** cetra_aml.data.adapters.EllipticPlusPlusAdapter

**role canonical identifier:** elliptic_plus_plus

**role display name:** Elliptic++

**role local folder:** Elliptic++

**role aliases:** [   "Elliptic Plus Plus" ]

**role domain:** cryptocurrency AML

**role network:** Bitcoin

**role currency or asset:** BTC

**role ledger model:** UTXO-based

**role origin:** real

**role research role:** secondary and transfer benchmark

**role raw format:** nine CSV transaction, wallet, and relation tables

**role graph format:** transaction, address, and heterogeneous address-transaction views

**role natural observation unit:** transaction or wallet address by selected view

**role node meaning:** Bitcoin transaction and address

**role edge meaning:** transaction flow, address interaction, address-to-transaction input, transaction-to-address output

**role label target:** transaction and address

**role label granularity:** node

**role label status:** partially labelled multiclass

**role timestamp availability:** native time step and block-derived wallet fields

**role amount availability:** named BTC aggregate fields in transaction and wallet feature tables

**role entity identifiers:** [   "txId",   "address" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** []

**role intended tasks:** [   "transaction-node classification",   "address-node classification",   "cross-view validation" ]

**role supported split strategies:** [   "stratified_random",   "temporal",   "rolling_temporal",   "inductive_entity" ]

**role supported graph strategies:** [   "transaction_as_node",   "address_as_node",   "address_transaction_bipartite",   "heterogeneous" ]

**role supported temporal features:** [   "native_time_step",   "block_lifetime",   "causal_snapshot_features" ]

**role supported motif analysis:** address and transaction topology

**role adapter identifier:** elliptic_plus_plus

**role schema identifier:** elliptic_plus_plus_repository_csv

**role licence status:** PENDING_VERIFICATION

**role integration status:** PARTIAL

**role limitations:** [   "not feature-compatible with Elliptic",   "address and bipartite view audits plus licence verification remain pending" ]

**evidence class:** REAL_BITCOIN

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** Phase21 predictive evidence; see dataset-specific table rows

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
