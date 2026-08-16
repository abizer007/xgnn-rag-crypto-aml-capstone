# Detection of Illicit Accounts over the Ethereum Blockchain — Dataset Card

- **Internal ID / version:** `ethereum_fraud`; 2021 account-feature release.
- **Purpose in CETRA-AML:** account-oriented Ethereum domain-shift and class-imbalance stress test.
- **Source / original reference:** local `Source.txt` records DOI `10.34894/GKAQYN`; Farrugia, Ellul and Azzopardi (2020).
- **Licence:** reuse terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** `Complete.csv`, source readme/manifest, and provenance are present and SHA-256 verified; validation fails closed.
- **Local storage policy:** raw files remain ignored under `data/Ethereum/`.
- **Raw schema / unit of analysis:** one row per Ethereum address with account-history aggregate features and `FLAG` label.
- **Graph semantics:** no native transaction edge table exists in the selected release; Ethereum is account-based, not Bitcoin UTXO-based.
- **Feature semantics:** Ether/ERC20 and activity aggregates are preserved with original names; duplicate header names are reported.
- **Label / timestamp semantics:** community flag `1=illicit`, `0=normal`; no event timeline, only aggregate duration features.
- **Class imbalance:** source metadata reports 2,179 illicit and 2,502 normal accounts; this is source metadata, not a recomputed clean local distribution.
- **Known limitations / leakage risks:** selected population, global-history aggregates, duplicate addresses, duplicate ERC20 header, account identity leakage, and no native edges.
- **Adapter / validation:** `EthereumFraudAdapter`; fixture parsing passes, but real preparation fails on five duplicate addresses including one contradictory `0/1` label.
- **Checksum status:** `SHA256_VERIFIED` for all four local files.
- **Expected later use:** not ready for downstream splitting until source adjudication resolves the contradictory label and licence terms.
- **Ethical / responsible use:** community flags are not legal findings and must retain provenance.

Commands: `python -m cetra_aml.data inspect ethereum_fraud --max-rows 5`; `python -m cetra_aml.data validate ethereum_fraud`.
