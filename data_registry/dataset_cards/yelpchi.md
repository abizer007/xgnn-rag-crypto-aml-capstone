# YelpChi — Dataset Card

- **Internal ID / version:** `yelpchi`; CARE-GNN MATLAB benchmark snapshot, exact version `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** cross-domain graph-fraud, camouflage, imbalance, and relation-aggregation robustness.
- **Source / original reference:** local `Source.txt` records `YingtongDou/CARE-GNN`; Rayana and Akoglu (2015).
- **Licence:** upstream data terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** `YelpChi.mat` is local, SHA-256 verified, and metadata-profiled; prepared export remains partial.
- **Local storage policy:** MAT source stays ignored under `data/CARE-GNN/`.
- **Raw schema / unit of analysis:** MATLAB v5 sparse matrices; one node is a Yelp review.
- **Graph semantics:** review-user-review, review-product-review, and review-star-review relations remain separate.
- **Feature / label / timestamp semantics:** review features and Yelp-filter-derived spam labels; no temporal meaning is assumed from the observed MAT variables.
- **Class imbalance:** local profile records 45,954 nodes; this card does not invent a class distribution.
- **Known limitations / leakage risks:** near-ground-truth platform labels, relation overlap, review/user leakage, no time field, non-AML domain, and licence uncertainty.
- **Adapter / validation:** `YelpChiAdapter`; relation-faithful fixture and MAT metadata inspection pass; real prepared validation remains partial.
- **Checksum status:** `SHA256_VERIFIED` for `YelpChi.mat` and the shared provenance file.
- **Expected later use:** general graph-fraud robustness only; never cryptocurrency AML evidence.
- **Ethical / responsible use:** platform filter labels are not proof of malicious conduct.

Commands: `python -m cetra_aml.data inspect yelpchi`; `python -m cetra_aml.data validate yelpchi`.
