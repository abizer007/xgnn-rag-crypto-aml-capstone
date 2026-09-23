# Detection of illicit accounts over the Ethereum blockchain

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source audit documents duplicate/conflicting address labels; no claim that every source label is unambiguous. Native feature semantics unverified. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** PENDING_VERIFICATION

**raw format:** account-level feature CSV

**node types:** [   "Ethereum account" ]

**edge types:** [   "NOT_APPLICABLE_IN_SELECTED_RELEASE" ]

**task type:** illicit-account classification

**label semantics:** Community-flagged illicit versus selected normal accounts; label provenance must remain attached.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** Aggregated time-derived account features; no native transaction timeline assumed.

**feature groups:** [   "account transaction-history aggregates",   "Ether and ERC20 aggregates" ]

**applicable models:** [   "account-level tabular classifier" ]

**applicable split protocols:** [   "ethereum_fraud_stratified_address_v1" ]

**expected scale:** Locally validated 4681 rows and 4676 unique addresses; 4671 unique addresses remain supervised after quarantine.

**compute risk:** MEDIUM

**known limitations:** [   "One contradictory-label address and four same-label feature-conflict duplicate addresses remain unresolved and quarantined",   "no native transaction edges",   "licence pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** VALID_WITH_REGISTERED_SOURCE_CONFLICT

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_AFTER_QUARANTINE

**availability blocker:** No technical blocker after registered quarantine; authoritative resolution of source duplicates and terms verification remain open.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** ethereum_fraud

**local folder:** Ethereum

**source txt path:** data/Ethereum/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_WITH_SOURCE_CONFLICT_QUARANTINED

**preparation status:** TECHNICALLY_MODEL_READY_WITH_QUARANTINED_SOURCE_CONFLICT

**canonical name:** Detection of illicit accounts over the Ethereum blockchain

**aliases:** [   "Ethereum illicit account dataset",   "Ethereum fraud dataset" ]

**primary source:** https://doi.org/10.34894/GKAQYN

**alternate sources:** [   "https://www.kaggle.com/datasets/vagifa/ethereum-frauddetection-dataset" ]

**citation:** Farrugia, Ellul and Azzopardi (2020), Expert Systems with Applications 150:113318

**graph unit:** Ethereum account row

**intended project role:** Account-oriented Ethereum domain stress test; not cross-chain evidence.

**dataset card path:** data_registry/dataset_cards/ethereum_fraud.md

**adapter class:** cetra_aml.data.adapters.EthereumFraudAdapter

**role canonical identifier:** ethereum_fraud

**role display name:** Detection of illicit accounts over the Ethereum blockchain

**role local folder:** Ethereum

**role aliases:** [   "Ethereum illicit account dataset",   "Ethereum fraud dataset" ]

**role domain:** cryptocurrency fraud

**role network:** Ethereum

**role currency or asset:** ETH and ERC20 aggregates

**role ledger model:** account-based

**role origin:** real

**role research role:** account-classification robustness benchmark

**role raw format:** account-level feature CSV

**role graph format:** no native edges in this release

**role natural observation unit:** account row

**role node meaning:** Ethereum address

**role edge meaning:** UNSUPPORTED

**role label target:** account

**role label granularity:** node

**role label status:** binary community flag

**role timestamp availability:** aggregate durations only; no event timeline

**role amount availability:** aggregate Ether and ERC20 value features

**role entity identifiers:** [   "Address" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** []

**role intended tasks:** [   "account classification",   "class-imbalance robustness" ]

**role supported split strategies:** [   "stratified_random",   "inductive_entity" ]

**role supported graph strategies:** []

**role supported temporal features:** [   "precomputed aggregate durations only" ]

**role supported motif analysis:** UNSUPPORTED

**role adapter identifier:** ethereum_fraud

**role schema identifier:** ethereum_complete_csv

**role licence status:** PENDING_VERIFICATION

**role integration status:** complete

**role limitations:** [   "selected account population",   "five duplicate addresses including one contradictory illicit/licit label are quarantined",   "duplicate ERC20 header names",   "no native transaction edges",   "licence pending" ]

**evidence class:** REAL_ETHEREUM

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** Phase21 predictive evidence; see dataset-specific table rows

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
