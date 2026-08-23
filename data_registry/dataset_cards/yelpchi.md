# YelpChi — Dataset Card

- **Internal ID / version:** `yelpchi`; CARE-GNN MATLAB benchmark snapshot, exact version `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** cross-domain graph-fraud, camouflage, imbalance, and relation-aggregation robustness.
- **Source / original reference:** local `Source.txt` records `YingtongDou/CARE-GNN`; Rayana and Akoglu (2015).
- **Licence:** upstream data terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** the official CARE-GNN `YelpChi.mat` snapshot was recovered; its SHA-256 matches the prior registry, and its native sparse features/relations are prepared and validated.
- **Local storage policy:** MAT source stays ignored under `data/CARE-GNN/`.
- **Raw schema / unit of analysis:** MATLAB v5 sparse matrices; one node is a Yelp review.
- **Graph semantics:** review-user-review, review-product-review, and review-star-review relations remain separate.
- **Feature / label / timestamp semantics:** review features and Yelp-filter-derived spam labels; no temporal meaning is assumed from the observed MAT variables.
- **Class imbalance:** 45,954 nodes comprise 6,677 positive and 39,277 negative source labels.
- **Known limitations / leakage risks:** near-ground-truth platform labels, relation overlap, review/user leakage, no time field, non-AML domain, and licence uncertainty.
- **Adapter / validation:** `YelpChiAdapter` plus the MDA-A sparse preparer; 32 features and all three native relations are checksummed, with immutable node-inductive partitions and a validation-only loader smoke.
- **Checksum status:** `SHA256_VERIFIED` for `YelpChi.mat` and the shared provenance file.
- **Expected later use:** general graph-fraud robustness only; never cryptocurrency AML evidence.
- **Ethical / responsible use:** platform filter labels are not proof of malicious conduct.

Commands: `python -m cetra_aml.data inspect yelpchi`; `python -m cetra_aml.data validate yelpchi`.
