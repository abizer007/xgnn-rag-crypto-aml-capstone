# AMLSim Example Dataset — Dataset Card

- **Internal ID / version:** `amlsim`; downloaded example snapshot, not a newly executed commit-pinned simulator run.
- **Purpose in CETRA-AML:** controlled synthetic scenario, alert-typology, motif, and out-of-distribution benchmark.
- **Source / original reference:** local `Source.txt` records the Kaggle example and `IBM/AMLSim`; Suzumura and Kanezashi (2021).
- **Licence:** simulator software is Apache-2.0; downloaded example-data terms remain `PENDING_VERIFICATION`.
- **Acquisition / verification status:** accounts, transactions, and alerts CSVs are present and SHA-256 verified; real-local preparation and validation pass with provenance warnings.
- **Local storage policy:** raw CSVs remain ignored under `data/AMLSim/`; only manifests/contracts are tracked.
- **Raw schema / unit of analysis:** accounts, directed transactions, and alert membership/typology rows; transaction edge is the natural unit.
- **Graph semantics:** accounts are nodes; transfers are directed edges; alerts identify source-defined suspicious subgraphs.
- **Feature semantics:** account attributes, amount/type, simulator timestamp, alert ID, and source scenario fields are preserved.
- **Label / timestamp semantics:** `IS_FRAUD` is retained; `ALERT_TYPE` is the source typology; timestamps are integer simulator steps 0–199.
- **Class imbalance:** measured local preparation contains 1,719 fraud and 1,321,515 non-fraud transactions.
- **Known limitations / leakage risks:** synthetic realism, repeated accounts, alert overlap, scenario identity leakage, unpinned generator commit, and unresolved example-data terms.
- **Adapter / validation:** `AMLSimAdapter`; bounded account/transaction/alert iterators and fixture tests pass. The real-local prepared manifest records 1,323,234 transactions, 10,000 accounts, and 391 alert subgraphs.
- **Checksum status:** `SHA256_VERIFIED` for all three raw tables and `Source.txt`.
- **Expected later use:** the local example is ready for downstream work only with its provenance warning; reproducible simulator-generation evidence remains blocked.
- **Ethical / responsible use:** synthetic behaviour must not be represented as real cryptocurrency evidence.

Commands: `python -m cetra_aml.data inspect amlsim --max-rows 5`; `python -m cetra_aml.data validate amlsim`.
