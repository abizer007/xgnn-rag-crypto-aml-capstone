# Amazon Fraud

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Generic fraud/spam benchmark, not cryptocurrency AML ground truth. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** PENDING_VERIFICATION

**raw format:** MATLAB benchmark file

**node types:** [   "user" ]

**edge types:** [   "user-product-user",   "user-star-user",   "user-review-text-user" ]

**task type:** fraudulent-user classification

**label semantics:** Benchmark fraud labels; not AML labels.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** No temporal protocol is assumed in Phase 2.

**feature groups:** [   "user/review features",   "separate relation matrices" ]

**applicable models:** [   "multi-relation user-node classifier" ]

**applicable split protocols:** [   "amazon_fraud_graph_inductive_node_v1" ]

**expected scale:** Locally validated 11944 user nodes, 25 sparse features, and three native relations.

**compute risk:** MEDIUM

**known limitations:** [   "Generic fraud benchmark rather than AML evidence",   "no temporal support",   "dataset-file terms pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** MATLAB_METADATA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_REAL_LOCAL

**availability blocker:** No technical blocker; dataset-file terms remain pending verification.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** amazon_fraud_graph

**local folder:** CARE-GNN

**source txt path:** data/CARE-GNN/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_NATIVE_MAT_SCHEMA

**preparation status:** TECHNICALLY_MODEL_READY

**canonical name:** Amazon Fraud

**aliases:** [   "Amazon review fraud graph",   "CARE-GNN Amazon" ]

**primary source:** https://github.com/YingtongDou/CARE-GNN

**citation:** McAuley and Leskovec (2013); CARE-GNN benchmark packaging

**graph unit:** user-node multi-relational review graph

**intended project role:** Cross-domain camouflage, imbalance, and relation-aggregation robustness only.

**dataset card path:** data_registry/dataset_cards/amazon_fraud_graph.md

**adapter class:** cetra_aml.data.adapters.AmazonFraudGraphAdapter

**role canonical identifier:** amazon_fraud_graph

**role display name:** Amazon Fraud

**role local folder:** CARE-GNN

**role aliases:** [   "Amazon review fraud graph",   "CARE-GNN Amazon" ]

**role domain:** review fraud

**role network:** Amazon user relations

**role currency or asset:** NOT_APPLICABLE

**role ledger model:** non-financial graph

**role origin:** real benchmark

**role research role:** cross-domain robustness benchmark

**role raw format:** MATLAB v5 sparse matrices

**role graph format:** user-node multi-relational graph

**role natural observation unit:** user node

**role node meaning:** Amazon user

**role edge meaning:** shared product, star rating, or review-text relation

**role label target:** user

**role label granularity:** node

**role label status:** binary benchmark label

**role timestamp availability:** unavailable in local MAT variables

**role amount availability:** unavailable

**role entity identifiers:** [   "matrix row index" ]

**role subgraph identifiers:** []

**role typology or scenario labels:** []

**role intended tasks:** [   "camouflage robustness",   "imbalance robustness",   "multi-relation validation" ]

**role supported split strategies:** [   "stratified_random",   "inductive_entity" ]

**role supported graph strategies:** [   "multi_relational",   "homogeneous_projection" ]

**role supported temporal features:** []

**role supported motif analysis:** UNSUPPORTED for AML interpretation

**role adapter identifier:** amazon_fraud_graph

**role schema identifier:** care_gnn_amazon_mat

**role licence status:** PENDING_VERIFICATION

**role integration status:** complete

**role limitations:** [   "not AML evidence",   "no temporal fields",   "upstream dataset-file terms pending" ]

**evidence class:** NOT_EVALUABLE

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** No eligible Phase21 predictive result; registry remains in scope

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
