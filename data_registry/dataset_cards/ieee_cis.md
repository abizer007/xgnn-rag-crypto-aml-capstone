# IEEE-CIS Fraud Detection — Dataset Card

- **Internal ID / version:** `ieee_cis`; 2019 competition release.
- **Purpose in CETRA-AML:** general tabular fraud-transfer benchmark, not cryptocurrency AML.
- **Source / original reference:** local `Source.txt` records the official Kaggle competition; IEEE CIS and Vesta Corporation (2019).
- **Licence / acquisition status:** Kaggle competition-rule acceptance required; only `sample_submission.csv` is local, so acquisition is partial.
- **Local storage policy:** competition files remain ignored under `data/IEEE-CIS/` and are never redistributed.
- **Raw schema / unit of analysis:** required transaction and identity tables keyed by `TransactionID`; native unit is a card-not-present transaction row.
- **Graph semantics:** none in Phase 2; no artificial graph edges are created.
- **Feature semantics:** original anonymized transaction/identity fields remain unchanged; identity is left-joined only by `TransactionID` without imputation.
- **Label / timestamp semantics:** `isFraud` is transaction-level; `TransactionDT` is a relative offset, not an invented wall-clock time.
- **Class imbalance:** unavailable locally because training tables are absent.
- **Known limitations / leakage risks:** anonymized entities, sparse identity table, competition terms, duplicate identities, and temporal/entity leakage.
- **Adapter / validation:** `IEEECISAdapter`; keyed merge and fixture parser pass; real schema validation is blocked by absent training tables.
- **Checksum status:** present files are SHA-256 verified; required training files have no checksum because they are absent.
- **Expected later use:** not ready for downstream baseline or split work.
- **Ethical / responsible use:** fraud labels are benchmark outcomes, not AML or cryptocurrency claims.

Commands: `python -m cetra_aml.data inspect ieee_cis --max-rows 5`; `python -m cetra_aml.data validate ieee_cis`.
