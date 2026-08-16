# Elliptic++ — Dataset Card

- **Internal ID / version:** `elliptic_plus_plus`; repository release, exact local snapshot `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** independent Bitcoin behavioural and temporal validation across transaction, address, and address-transaction views.
- **Source / original reference:** local `Source.txt` records `git-disl/EllipticPlusPlus`; Bellei et al. (2023), arXiv:2306.06108.
- **Licence:** `PENDING_VERIFICATION`.
- **Acquisition / verification status:** nine substantive CSV tables are present, SHA-256 verified, and bounded-schema inspected; scalable preparation is partial.
- **Local storage policy:** raw tables remain ignored under `data/Elliptic++/`; no raw data are committed.
- **Raw schema / unit of analysis:** transaction features/classes/edges, wallet features/classes, address-address edges, both address-transaction directions, and a combined wallet table; unit varies by selected view.
- **Graph semantics:** transaction flow, address interaction, and heterogeneous address-transaction relations remain distinct and directed where source-defined.
- **Feature semantics:** named transaction features and wallet behavioural/block-history fields are preserved without alignment to Elliptic.
- **Label / timestamp semantics:** transaction and address class domains remain separate; unknown remains unknown; native time-step and block-derived fields are retained.
- **Class imbalance:** not recomputed in the Phase 2 card.
- **Known limitations / leakage risks:** exact snapshot/licence, entity linkage, overlapping address/transaction views, behavioural aggregates, and temporal leakage.
- **Adapter / validation:** `EllipticPlusPlusAdapter`; nine-table discovery, required-column inspection, bounded table iteration, compatibility report, and fixture tests pass.
- **Checksum status:** `SHA256_VERIFIED` for the local tables and provenance file.
- **Expected later use:** behavioural/temporal and cross-view evaluation; automatic concatenation with Elliptic is prohibited.
- **Ethical / responsible use:** source labels are research annotations, not legal conclusions.

Commands: `python -m cetra_aml.data inspect elliptic_plus_plus --max-rows 5`; `python -m cetra_aml.data validate elliptic_plus_plus`.
