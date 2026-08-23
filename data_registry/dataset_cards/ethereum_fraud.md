# Detection of Illicit Accounts over the Ethereum Blockchain — Dataset Card

- **Internal ID / version:** `ethereum_fraud`; 2021 account-feature release.
- **Purpose in CETRA-AML:** account-oriented Ethereum domain-shift and class-imbalance stress test.
- **Source / original reference:** local `Source.txt` records DOI `10.34894/GKAQYN`; Farrugia, Ellul and Azzopardi (2020).
- **Licence:** reuse terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** all local source files are SHA-256 verified. MDA-A preserves the source contradiction in audit evidence and prepares only unique, non-conflicting addresses under `SOURCE_CONFLICT_QUARANTINED`.
- **Local storage policy:** raw files remain ignored under `data/Ethereum/`.
- **Raw schema / unit of analysis:** one row per Ethereum address with account-history aggregate features and `FLAG` label.
- **Graph semantics:** no native transaction edge table exists in the selected release; Ethereum is account-based, not Bitcoin UTXO-based.
- **Feature semantics:** Ether/ERC20 and activity aggregates are preserved with original names; duplicate header names are reported.
- **Label / timestamp semantics:** community flag `1=illicit`, `0=normal`; no event timeline, only aggregate duration features.
- **Class imbalance:** the 4,681 source rows contain 2,179 positive and 2,502 negative labels. After quarantining all 10 rows belonging to five duplicate addresses, 2,178 positive and 2,493 negative unique addresses remain supervised.
- **Known limitations / leakage risks:** selected population, global-history aggregates, duplicate addresses, duplicate ERC20 header, account identity leakage, and no native edges.
- **Adapter / validation:** `EthereumFraudAdapter` plus the MDA-A quarantine preparer; one contradictory-label address and four same-label/differing-feature addresses remain unresolved and excluded. Unique-address split, train-only preprocessing, leakage audit, checksum, and validation-only loader smoke pass.
- **Checksum status:** `SHA256_VERIFIED` for all four local files.
- **Expected later use:** technically model-ready for account-tabular portability with the source conflict prominently quarantined; no graph or temporal claim is supported.
- **Ethical / responsible use:** community flags are not legal findings and must retain provenance.

Commands: `python -m cetra_aml.data readiness --dataset ethereum_fraud`; `python -m cetra_aml.data validate --dataset ethereum_fraud`.
