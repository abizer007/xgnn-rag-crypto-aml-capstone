# IBM Transactions for Anti Money Laundering (AML) — Dataset Card

- **Internal ID / version:** `ibm_aml_synthetic`; improved multi-variant release, exact local snapshot `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** synthetic laundering-pattern, typology, and motif benchmark independent from AMLSim.
- **Source / original reference:** local `Source.txt` records the Kaggle release; Altman et al. (2023); upstream `IBM/AML-Data`.
- **Licence:** data CDLA-Sharing-1.0; repository code Apache-2.0.
- **Acquisition / verification status:** six transaction variants, six account tables, six pattern files, and provenance are present and SHA-256 verified; scalable multi-variant preparation remains partial.
- **Local storage policy:** 41.6 GB of raw source files remain ignored under `data/IBM AML/`.
- **Raw schema / unit of analysis:** transaction, account/entity, and source pattern files; transaction edge is the natural classification unit.
- **Graph semantics:** bank/account composites are nodes and payments are directed edges; variants are never merged implicitly.
- **Feature semantics:** timestamps, bank/account IDs, paid/received amounts and currencies, and payment format are preserved.
- **Label / timestamp semantics:** `Is Laundering` remains source-defined; pattern headings are typologies only when parsed from source pattern files; timestamps lack an asserted timezone.
- **Class imbalance:** not recomputed across all six variants in Phase 2.
- **Known limitations / leakage risks:** synthetic-world assumptions, duplicate `Account` column names, entity repetition, pattern/variant leakage, timezone ambiguity, and scale.
- **Adapter / validation:** `IBMAmlSyntheticAdapter`; duplicate account headers are reported and disambiguated by source position, bounded transaction iteration and fixture parsing pass.
- **Checksum status:** `SHA256_VERIFIED` for all 19 local files.
- **Expected later use:** variant-specific synthetic pattern evaluation after scalable preparation; never evidence about real transactions.
- **Ethical / responsible use:** synthetic labels must not be applied to real entities.

Commands: `python -m cetra_aml.data inspect ibm_aml_synthetic --max-rows 5`; `python -m cetra_aml.data validate ibm_aml_synthetic`.
