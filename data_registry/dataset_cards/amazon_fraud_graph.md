# Amazon Fraud Graph — Dataset Card

- **Internal ID / version:** `amazon_fraud_graph`; CARE-GNN MATLAB benchmark snapshot, exact version `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** cross-domain fraud-graph, camouflage, imbalance, and relation-aggregation robustness.
- **Source / original reference:** local `Source.txt` records `YingtongDou/CARE-GNN`; McAuley and Leskovec (2013) provenance.
- **Licence:** upstream data terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** `Amazon.mat` is local, SHA-256 verified, and metadata-profiled; prepared export remains partial.
- **Local storage policy:** MAT source stays ignored under `data/CARE-GNN/`.
- **Raw schema / unit of analysis:** MATLAB v5 sparse matrices; one node is an Amazon user in the benchmark representation.
- **Graph semantics:** user-product-user, user-star-user, and user-review-text-user relations remain separate.
- **Feature / label / timestamp semantics:** benchmark user/review features and fraud labels; no temporal meaning is assumed from observed variables.
- **Class imbalance:** local profile records 11,944 nodes; this card does not invent a class distribution.
- **Known limitations / leakage risks:** non-AML domain, benchmark-packaging provenance, relation overlap, user/product leakage, no time field, and licence uncertainty.
- **Adapter / validation:** `AmazonFraudGraphAdapter`; relation-faithful fixture and MAT metadata inspection pass; real prepared validation remains partial.
- **Checksum status:** `SHA256_VERIFIED` for `Amazon.mat` and the shared provenance file.
- **Expected later use:** general graph-fraud robustness only; never cryptocurrency AML evidence.
- **Ethical / responsible use:** benchmark labels are not proof of wrongdoing.

Commands: `python -m cetra_aml.data inspect amazon_fraud_graph`; `python -m cetra_aml.data validate amazon_fraud_graph`.
