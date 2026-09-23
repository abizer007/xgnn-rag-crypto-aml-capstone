# YelpChi

Final documentation, not a licence upgrade. Obtain inputs lawfully from registered official sources. Unknown labels remain unknown. Generic fraud/spam benchmark, not cryptocurrency AML ground truth. Source-audit fingerprint is bound; unresolved conflicts remain in the source audit. No test preprocessing or redistribution authorization is implied.

Version: phase23-card-v1. Each field is bound to its source in the JSON companion and provenance sidecar.

## Evidence record 1

**source status:** SOURCE_VERIFIED

**access status:** MANUAL_DOWNLOAD_REQUIRED

**licence status:** PENDING_VERIFICATION

**raw format:** MATLAB benchmark file

**node types:** [   "review" ]

**edge types:** [   "review-user-review",   "review-product-review",   "review-star-review" ]

**task type:** review spam classification

**label semantics:** Yelp filter-derived review labels; not AML labels.

**unknown label policy:** Preserve UNKNOWN as a separate value; never map unknown or unlabeled samples to benign.

**timestamp semantics:** No temporal protocol is assumed in Phase 2.

**feature groups:** [   "review features",   "separate relation matrices" ]

**applicable models:** [   "multi-relation review-node classifier" ]

**applicable split protocols:** [   "yelpchi_inductive_node_v1" ]

**expected scale:** Locally validated 45954 review nodes, 32 sparse features, and three native relations.

**compute risk:** MEDIUM

**known limitations:** [   "Cross-domain labels are not AML evidence",   "no temporal support",   "dataset-file terms pending." ]

**download method placeholder:** Use the dataset-specific acquisition command and follow documented source terms.

**checksum placeholder:** NOT_AVAILABLE_NO_LOCAL_RAW_DATA

**acquisition status:** RAW_FILES_PRESENT

**checksum status:** SHA256_VERIFIED

**schema status:** MATLAB_METADATA_INSPECTED

**adapter status:** IMPLEMENTED_FIXTURE_TESTED

**real data validation status:** PASS_MDA_A_REAL_LOCAL

**availability blocker:** No technical blocker; dataset-file terms remain pending verification.

**ethical notes:** Risk research only; preserve provenance, uncertainty, licence restrictions, and human review.

**id:** yelpchi

**local folder:** CARE-GNN

**source txt path:** data/CARE-GNN/Source.txt

**local status:** CHECKSUM_VERIFIED

**raw validation status:** PASS_NATIVE_MAT_SCHEMA

**preparation status:** TECHNICALLY_MODEL_READY

**canonical name:** YelpChi

**aliases:** [   "Yelp Chi" ]

**primary source:** https://github.com/YingtongDou/CARE-GNN

**citation:** Rayana and Akoglu (2015), Collective Opinion Spam Detection

**graph unit:** review-node multi-relational fraud graph

**intended project role:** Cross-domain camouflage, imbalance, and relation-aggregation robustness only.

**dataset card path:** data_registry/dataset_cards/yelpchi.md

**adapter class:** cetra_aml.data.adapters.YelpChiAdapter

**role canonical identifier:** yelpchi

**role display name:** YelpChi

**role local folder:** CARE-GNN

**role aliases:** [   "Yelp Chi" ]

**role domain:** review spam

**role network:** Yelp review relations

**role currency or asset:** NOT_APPLICABLE

**role ledger model:** non-financial graph

**role origin:** real benchmark

**role research role:** cross-domain robustness benchmark

**role raw format:** MATLAB v5 sparse matrices

**role graph format:** review-node multi-relational graph

**role natural observation unit:** review node

**role node meaning:** Yelp review

**role edge meaning:** shared user, product, or star-rating relation

**role label target:** review

**role label granularity:** node

**role label status:** binary Yelp-filter label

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

**role adapter identifier:** yelpchi

**role schema identifier:** care_gnn_yelpchi_mat

**role licence status:** PENDING_VERIFICATION

**role integration status:** complete

**role limitations:** [   "not AML evidence",   "no temporal fields",   "upstream dataset-file terms pending" ]

**evidence class:** NOT_EVALUABLE

**redistribution:** NOT_GRANTED_BY_LOCAL_ACCESS; follow exact registered terms, unresolved rights remain unresolved

**current use:** No eligible Phase21 predictive result; registry remains in scope

[Responsible use](../../docs/responsible_use.md) · [Reproduction](../../reproducibility/README.md) · [Phase23 report](../../audit_summary/PHASE23.md) · [Failure catalogue](../../publication/tables/failure_catalogue.md)
