# Amazon Fraud Graph — Dataset Card

- **Internal ID / version:** `amazon_fraud_graph`; CARE-GNN MATLAB benchmark snapshot, exact version `PENDING_VERIFICATION`.
- **Purpose in CETRA-AML:** cross-domain fraud-graph, camouflage, imbalance, and relation-aggregation robustness.
- **Source / original reference:** local `Source.txt` records `YingtongDou/CARE-GNN`; McAuley and Leskovec (2013) provenance.
- **Licence:** upstream data terms `PENDING_VERIFICATION`.
- **Acquisition / verification status:** the official CARE-GNN `Amazon.mat` snapshot was recovered; its SHA-256 matches the prior registry, and its native sparse features/relations are prepared and validated.
- **Local storage policy:** MAT source stays ignored under `data/CARE-GNN/`.
- **Raw schema / unit of analysis:** MATLAB v5 sparse matrices; one node is an Amazon user in the benchmark representation.
- **Graph semantics:** user-product-user, user-star-user, and user-review-text-user relations remain separate.
- **Feature / label / timestamp semantics:** benchmark user/review features and fraud labels; no temporal meaning is assumed from observed variables.
- **Class imbalance:** 11,944 nodes comprise 821 positive and 11,123 negative source labels.
- **Known limitations / leakage risks:** non-AML domain, benchmark-packaging provenance, relation overlap, user/product leakage, no time field, and licence uncertainty.
- **Adapter / validation:** `AmazonFraudGraphAdapter` plus the MDA-A sparse preparer; 25 features and all three native relations are checksummed, with immutable node-inductive partitions and a validation-only loader smoke.
- **Checksum status:** `SHA256_VERIFIED` for `Amazon.mat` and the shared provenance file.
- **Expected later use:** general graph-fraud robustness only; never cryptocurrency AML evidence.
- **Ethical / responsible use:** benchmark labels are not proof of wrongdoing.

Commands: `python -m cetra_aml.data inspect amazon_fraud_graph`; `python -m cetra_aml.data validate amazon_fraud_graph`.
