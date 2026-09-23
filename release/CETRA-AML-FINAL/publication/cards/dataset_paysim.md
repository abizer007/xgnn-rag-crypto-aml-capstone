# PaySim

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** GPL-3.0 simulator; dataset terms PENDING_VERIFICATION

**raw format:** CSV transaction log

**node types:** [   "NOT_APPLICABLE_PHASE_2" ]

**edge types:** [   "future account graph not constructed in Phase 2" ]

**task type:** transaction fraud classification

**label semantics:** isFraud and isFlaggedFraud remain separate source fields.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** step is a simulation time step.

**feature groups:** [   "transaction type and amount",   "origin/destination identifiers",   "before/after balances" ]

**applicable models:** [   "PENDING_PHASE_IMPLEMENTATION" ]

**applicable split protocols:** [   "PENDING_PHASE_3" ]

**expected scale:** Local source CSV is 493534791 bytes; scalable row preparation was not run in MDA-A.

**compute risk:** MEDIUM

**known limitations:** [   "Synthetic mobile-money domain",   "dataset terms pending",   "prepared artifact and immutable split pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** RAW_SCHEMA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** SCHEMA_PROFILED_NOT_PREPARED

**availability blocker:** Real source files and checksums are not locally available.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** paysim

**local folder:** PaySim

**source txt path:** data/PaySim/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_OBSERVED_SCHEMA

**preparation status:** PARTIAL_BLOCKED_LICENSE

**canonical name:** PaySim

**aliases:** [   "PaySim1",   "PaySim synthetic financial dataset" ]

**primary source:** https://github.com/EdgarLopezPhD/PaySim

**alternate sources:** [   "https://www.kaggle.com/datasets/ealaxi/paysim1" ]

**citation:** Lopez-Rojas, Elmir and Axelsson (2016), PaySim

**graph unit:** synthetic mobile-money transaction row

**intended project role:** Synthetic pipeline validation; never cryptocurrency AML performance evidence.

**dataset card path:** data_registry/dataset_cards/paysim.md

**adapter class:** cetra_aml.data.adapters.PaySimAdapter

**role canonical identifier:** paysim

**role display name:** PaySim

**role local folder:** PaySim

**role aliases:** [   "PaySim1",   "PaySim synthetic financial dataset" ]

**role domain:** synthetic mobile-money fraud

**role network:** simulated mobile-money network

**role currency or asset:** simulated fiat

**role ledger model:** conventional financial system

**role origin:** synthetic

**role research role:** transaction and graph robustness benchmark

**role raw format:** single transaction CSV

**role graph format:** derivable directed account transaction multigraph

**role natural observation unit:** transaction edge

**role node meaning:** customer or merchant account

**role edge meaning:** directed payment

**role label target:** transaction

**role label granularity:** edge

**role label status:** binary with a separate rule-engine flag

**role timestamp availability:** integer simulator step

**role amount availability:** amount and before/after balances

**role entity identifiers:** [   "nameOrig",   "nameDest" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** [   "type; not laundering typology" ]

**role intended tasks:** [   "transaction classification",   "temporal generalization",   "graph pipeline validation" ]

**role supported split strategies:** [   "stratified_random",   "temporal",   "inductive_entity",   "group_aware" ]

**role supported graph strategies:** [   "account_transaction_edge",   "temporal_snapshot" ]

**role supported temporal features:** [   "simulator_step",   "causal_windows",   "velocity" ]

**role supported motif analysis:** structural heuristics without laundering ground truth

**role adapter identifier:** paysim

**role schema identifier:** paysim1_csv

**role licence status:** GPL-3.0 simulator; dataset terms PENDING_VERIFICATION

**role integration status:** PARTIAL

**role limitations:** [   "synthetic non-crypto domain",   "dataset-specific terms pending",   "no laundering typology ground truth" ]

**evidence class:** CONTROLLED_SYNTHETIC

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** No eligible Phase21 predictive result; registry remains in scope

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
