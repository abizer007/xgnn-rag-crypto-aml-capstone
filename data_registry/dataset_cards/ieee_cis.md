# IEEE-CIS Fraud Detection — Dataset Card

- Local status: **BLOCKED_SCHEMA**; only `sample_submission.csv` is local, while both required training tables are absent.
- Names: IEEE-CIS Fraud Detection; IEEE-CIS; Vesta fraud dataset.
- Source/citation/release: **VERIFIED FACT** — IEEE CIS/Vesta Kaggle competition, 2019.
- Access/licence: Kaggle credentials and competition-rule acceptance required; use governed by those rules.
- Raw files/checksums: `train_transaction.csv`, `train_identity.csv`; absent/no local checksum.
- Graph unit/task: native tabular card-not-present transaction row; binary transaction fraud. It is financial fraud, not cryptocurrency AML.
- Labels/unknown: `isFraud` applies to transactions; unlabeled or absent values remain unknown.
- Temporal: preserve `TransactionDT` as a relative offset; do not invent wall-clock timestamps.
- Nodes/edges: **NOT APPLICABLE** in Phase 2; no artificial graph is created.
- Features: preserve original names; identity is left-joined only on `TransactionID`; missing identity stays missing and is counted; no global imputation.
- Scale/class distribution: **NOT AVAILABLE LOCALLY**.
- Intended/permitted: tabular fraud baseline after later split contracts.
- Prohibited: blockchain/AML claims or artificial fund-flow interpretations.
- Limitations/ethics: anonymized fields, competition terms, sparse identity, non-crypto domain.
- Commands: `python -m cetra_aml.data acquire ieee_cis`; `python -m cetra_aml.data validate ieee_cis`.
- Artifacts/validation: transaction-only and identity-merge fixture; **REAL DATA NOT VALIDATED**.
