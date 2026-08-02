# Amazon Fraud — Dataset Card

- Local status: **PARTIAL**; `Amazon.mat` is local and checksummed with observed 11,944-node sparse relation matrices; licence and prepared export remain pending.
- Names: Amazon Fraud; Amazon review fraud graph; CARE-GNN Amazon.
- Source/citation: **VERIFIED FACT** — CARE-GNN benchmark packaging; McAuley and Leskovec (2013) provenance.
- Release/access/licence: exact MATLAB benchmark snapshot and upstream terms **PENDING VERIFICATION**.
- Raw files/checksums: `Amazon.mat`; absent/no checksum.
- Graph unit/task/labels: user node; fraudulent-user classification; benchmark fraud labels are not AML labels.
- Unknown policy: unknown/ambiguous values are preserved.
- Temporal: no temporal semantics assumed in Phase 2.
- Nodes/edges/features: user features; user-product-user, user-star-user, and user-review-text-user relations remain separate.
- Scale/class distribution: **NOT AVAILABLE LOCALLY**.
- Intended/permitted: camouflage, imbalance, relation aggregation, and cross-domain robustness.
- Prohibited: conflation with generic Amazon product-review dumps or cryptocurrency AML evidence.
- Limitations/ethics: benchmark packaging provenance, class imbalance, licence and exact label semantics pending.
- Commands: `python -m cetra_aml.data prepare amazon_fraud_graph`; `python -m cetra_aml.data validate amazon_fraud_graph`.
- Artifacts/validation: two-relation source-structure fixture; **REAL DATA NOT VALIDATED**.
