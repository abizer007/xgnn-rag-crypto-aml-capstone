# IEEE-CIS Fraud Detection

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Generic fraud/spam benchmark, not cryptocurrency AML ground truth. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** CREDENTIALS_REQUIRED

**licence status:** Kaggle competition rules; acceptance required

**raw format:** transaction and identity CSV tables

**node types:** [   "NOT_APPLICABLE_PHASE_2" ]

**edge types:** [   "NOT_APPLICABLE_PHASE_2" ]

**task type:** transaction fraud classification

**label semantics:** isFraud applies to transaction rows.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** TransactionDT relative offset; not treated as a wall-clock timestamp without source evidence.

**feature groups:** [   "transaction",   "card/address",   "anonymized C/D/M/V",   "identity/device" ]

**applicable models:** [   "PENDING_PHASE_IMPLEMENTATION" ]

**applicable split protocols:** [   "PENDING_PHASE_3" ]

**expected scale:** Competition-scale tabular dataset; no local observation.

**compute risk:** MEDIUM

**known limitations:** [   "Kaggle rules and credentials",   "identity rows are missing for many transactions",   "no native graph." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** PARTIAL_SUBMISSION_TEMPLATE_ONLY

**checksum status:** SHA256_VERIFIED_PRESENT_FILES

**schema status:** FAIL_REQUIRED_TRAIN_TABLES_ABSENT

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** BLOCKED_SCHEMA

**availability blocker:** Kaggle credentials and rule acceptance are required; only the checksummed sample_submission.csv and provenance note are local.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** ieee_cis

**local folder:** IEEE-CIS

**source txt path:** data/IEEE-CIS/Source.txt

**local status:** BLOCKED_SCHEMA

**raw validation status:** FAIL_REQUIRED_TRAIN_TABLES_ABSENT

**preparation status:** BLOCKED_SCHEMA

**canonical name:** IEEE-CIS Fraud Detection

**aliases:** [   "IEEE-CIS",   "Vesta fraud dataset" ]

**primary source:** https://www.kaggle.com/competitions/ieee-fraud-detection

**citation:** IEEE Computational Intelligence Society and Vesta Corporation (2019)

**graph unit:** tabular card-not-present transaction row

**intended project role:** Structured financial-fraud baseline; not cryptocurrency AML.

**dataset card path:** data_registry/dataset_cards/ieee_cis.md

**adapter class:** cetra_aml.data.adapters.IEEECISAdapter

**role canonical identifier:** ieee_cis

**role display name:** IEEE-CIS Fraud Detection

**role local folder:** IEEE-CIS

**role aliases:** [   "IEEE-CIS",   "Vesta fraud dataset" ]

**role domain:** card-not-present financial fraud

**role network:** conventional payment system

**role currency or asset:** anonymized fiat

**role ledger model:** conventional financial system

**role origin:** real benchmark

**role research role:** tabular transfer benchmark

**role raw format:** local submission-template CSV only

**role graph format:** no native graph

**role natural observation unit:** transaction row

**role node meaning:** UNSUPPORTED

**role edge meaning:** UNSUPPORTED

**role label target:** transaction

**role label granularity:** row

**role label status:** unavailable locally

**role timestamp availability:** unavailable in local template

**role amount availability:** unavailable in local template

**role entity identifiers:** [   "TransactionID" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** []

**role intended tasks:** [   "tabular fraud transfer benchmark" ]

**role supported split strategies:** [   "stratified_random",   "temporal",   "group_aware" ]

**role supported graph strategies:** [   "derived_heterogeneous_entity_graph" ]

**role supported temporal features:** [   "relative TransactionDT when training table exists" ]

**role supported motif analysis:** UNSUPPORTED

**role adapter identifier:** ieee_cis

**role schema identifier:** ieee_cis_competition_csv

**role licence status:** Kaggle competition rules; acceptance required

**role integration status:** BLOCKED_SCHEMA

**role limitations:** [   "only sample_submission.csv is local",   "training transaction and identity tables are absent" ]

**evidence class:** NOT_EVALUABLE

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** No eligible Phase21 predictive result; registry remains in scope

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
