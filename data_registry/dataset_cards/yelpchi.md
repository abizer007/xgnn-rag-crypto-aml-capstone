# YelpChi — Dataset Card

- Local status: **PARTIAL**; `YelpChi.mat` is local and checksummed with observed 45,954-node sparse relation matrices; licence and prepared export remain pending.
- Name/aliases: YelpChi; Yelp Chi.
- Source/citation: **VERIFIED FACT** — CARE-GNN benchmark packaging; Rayana and Akoglu (2015).
- Release/access/licence: MATLAB benchmark manual download; exact snapshot and upstream terms **PENDING VERIFICATION**.
- Raw files/checksums: `YelpChi.mat`; absent/no checksum.
- Graph unit/task/labels: review node; opinion-spam classification using Yelp filter-derived near-ground truth, not AML labels.
- Unknown policy: absent/ambiguous labels remain unknown.
- Temporal: no temporal semantics assumed in Phase 2.
- Nodes/edges/features: review nodes and features; review-user-review, review-product-review, and review-star-review relations remain separate. Any homogeneous projection is separately identified.
- Scale/class distribution: **NOT AVAILABLE LOCALLY**.
- Intended/permitted: camouflage, imbalance, relation aggregation, and cross-domain robustness.
- Prohibited: cryptocurrency AML or transaction-network claims.
- Limitations/ethics: platform filter labels, review/user concerns, licence and schema snapshot pending.
- Commands: `python -m cetra_aml.data prepare yelpchi`; `python -m cetra_aml.data validate yelpchi`.
- Artifacts/validation: two-relation fixture; **REAL DATA NOT VALIDATED**.
