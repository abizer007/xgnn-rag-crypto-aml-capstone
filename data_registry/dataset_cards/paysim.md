# PaySim — Dataset Card

- **Internal ID / version:** `paysim`; PaySim1 sample release.
- **Purpose in CETRA-AML:** synthetic mobile-money robustness and imbalance benchmark; not cryptocurrency evidence.
- **Source / original reference:** local `Source.txt` records the PaySim1 Kaggle page; Lopez-Rojas, Elmir and Axelsson (2016); simulator repository `EdgarLopezPhD/PaySim`.
- **Licence:** simulator GPL-3.0; dataset-specific terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** the full local transaction CSV is present, SHA-256 verified, and raw-schema inspected; scalable preparation remains partial.
- **Local storage policy:** raw CSV remains ignored under `data/PaySim/`.
- **Raw schema / unit of analysis:** one mobile-money transaction row with source/destination accounts, balances, type, amount, and flags.
- **Graph semantics:** no final graph is built in Phase 2; origin/destination identifiers are preserved for later justified construction.
- **Feature / label / timestamp semantics:** source fields are retained; `isFraud` and `isFlaggedFraud` stay separate; `step` is simulation time.
- **Class imbalance:** not recomputed in this card.
- **Known limitations / leakage risks:** synthetic domain, repeated accounts, balance-derived leakage, temporal leakage, and unresolved data terms.
- **Adapter / validation:** `PaySimAdapter`; required-column validation, bounded transaction iteration, fixture parsing, and real schema profiling pass.
- **Checksum status:** `SHA256_VERIFIED` for the CSV and provenance file.
- **Expected later use:** synthetic robustness work after licence resolution and scalable preparation.
- **Ethical / responsible use:** never present PaySim results as real cryptocurrency AML performance.

Commands: `python -m cetra_aml.data inspect paysim --max-rows 5`; `python -m cetra_aml.data validate paysim`.
