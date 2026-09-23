# IBM Transactions for Anti Money Laundering (AML)

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** CREDENTIALS_REQUIRED

**licence status:** CDLA-Sharing-1.0 for the data

**raw format:** CSV transaction tables

**node types:** [   "bank account" ]

**edge types:** [   "directed synthetic financial transaction" ]

**task type:** laundering transaction classification

**label semantics:** Is Laundering is preserved; typologies are exposed only when source-supplied.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** source timestamp

**feature groups:** [   "bank and account identifiers",   "paid/received amounts and currencies",   "payment format" ]

**applicable models:** [   "PENDING_PHASE_IMPLEMENTATION" ]

**applicable split protocols:** [   "PENDING_PHASE_3" ]

**expected scale:** Six local transaction variants totaling approximately 41.6 GB are SHA-256 registered.

**compute risk:** MEDIUM

**known limitations:** [   "Synthetic virtual world",   "pattern fields vary by release",   "Kaggle credentials required." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT_SIX_VARIANTS

**checksum status:** SHA256_VERIFIED

**schema status:** RAW_SCHEMA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** SCHEMA_PROFILED_NOT_PREPARED

**availability blocker:** No acquisition blocker; scalable per-variant preparation and immutable splits remain pending.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** ibm_aml_synthetic

**local folder:** IBM AML

**source txt path:** data/IBM AML/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_OBSERVED_SCHEMA

**preparation status:** PARTIAL

**canonical name:** IBM Transactions for Anti Money Laundering (AML)

**aliases:** [   "IBM AML",   "IBM AML-Data" ]

**primary source:** https://github.com/IBM/AML-Data

**alternate sources:** [   "https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml" ]

**citation:** Altman et al. (2023), Realistic Synthetic Financial Transactions for AML Models

**graph unit:** synthetic bank-account transaction multigraph

**intended project role:** Synthetic laundering-pattern and motif evaluation, separate from AMLSim.

**dataset card path:** data_registry/dataset_cards/ibm_aml_synthetic.md

**adapter class:** cetra_aml.data.adapters.IBMAmlSyntheticAdapter

**role canonical identifier:** ibm_aml_synthetic

**role display name:** IBM Transactions for Anti Money Laundering (AML)

**role local folder:** IBM AML

**role aliases:** [   "IBM AML",   "IBM AML-Data" ]

**role domain:** synthetic financial AML

**role network:** simulated bank network

**role currency or asset:** multicurrency fiat

**role ledger model:** conventional financial system

**role origin:** synthetic

**role research role:** laundering-pattern and motif benchmark

**role raw format:** six transaction variants, six account tables, and six pattern files

**role graph format:** directed bank-account transaction multigraph

**role natural observation unit:** transaction edge

**role node meaning:** bank account or source entity

**role edge meaning:** directed payment

**role label target:** transaction

**role label granularity:** edge with pattern-file scenario grouping

**role label status:** binary with source-supplied pattern descriptors

**role timestamp availability:** wall-clock timestamp without explicit timezone

**role amount availability:** paid and received amounts with currencies

**role entity identifiers:** [   "bank and account composite",   "Entity ID" ]

**role subgraph identifiers:** [   "laundering attempt block in pattern file" ]

**role typology or scenario labels:** [   "pattern heading" ]

**role intended tasks:** [   "edge classification",   "temporal generalization",   "typology holdout",   "motif validation" ]

**role supported split strategies:** [   "stratified_random",   "temporal",   "inductive_entity",   "group_aware",   "typology_held_out",   "generator_configuration_held_out" ]

**role supported graph strategies:** [   "account_transaction_edge",   "entity_transaction_edge",   "multi_relational" ]

**role supported temporal features:** [   "causal_windows",   "inter_arrival",   "velocity",   "calendar_features" ]

**role supported motif analysis:** full pattern-informed motif library

**role adapter identifier:** ibm_aml_synthetic

**role schema identifier:** ibm_aml_data_csv

**role licence status:** CDLA-Sharing-1.0

**role integration status:** PARTIAL

**role limitations:** [   "synthetic virtual world",   "timezone absent",   "variants must remain distinct" ]

**evidence class:** CONTROLLED_SYNTHETIC

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** No eligible Phase21 predictive result; registry remains in scope

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
