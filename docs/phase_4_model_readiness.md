# Phase 4 Model Readiness

The machine-readable authority is `evaluation_registry/phase4_model_readiness.yaml`.
Phase 4 trainers refuse every dataset not explicitly marked eligible there. This audit
does not change any Phase 3 integration status.

| Dataset | Phase 3 state | Phase 4 eligible | Prediction unit | Reason |
|---|---|---:|---|---|
| Elliptic | Partial | No | Transaction node | No validated prepared/model-ready artifact |
| Elliptic++ | Partial | No | Transaction or address node | No validated prepared/model-ready artifact |
| AMLSim example | Prepared; Phase 3 complete | **Yes** | Directed transaction edge | Prepared artifacts, labels, checksums and random/temporal splits pass |
| IBM AML | Partial; scalable preparation pending | No | Transaction edge | The 41.6 GB family is not prepared for modeling |
| Elliptic2 | Blocked schema | No | Subgraph | Local partial file is empty and misnamed |
| Ethereum fraud | Blocked validation | No | Account row | A duplicate address has contradictory labels |
| AMLworld | Blocked access | No | Unknown | No authoritative local release |
| IEEE-CIS | Blocked schema | No | Transaction row | Only a submission template is local |
| PaySim | Partial | No | Transaction edge | No validated prepared/model-ready artifact |
| YelpChi | Partial | No | Review node | Prepared export and licence are pending |
| Amazon Fraud | Partial | No | User node | Prepared export and licence are pending |

The two auxiliary address sources remain enrichment inputs and are not independent
supervised datasets.

## AMLSim prediction contract

The natural supervised unit is a transaction edge identified by `TX_ID`. The prepared
target `fraud` preserves source `IS_FRAUD` semantics and the Phase 3 alert linkage. A
positive therefore means membership in a source-defined AMLSim alert; it is not an
independently adjudicated laundering finding. Account-risk, alert-type and motif-match
targets are not created in Phase 4.

There are zero unknown labels in the prepared snapshot. The general policy still
excludes unknown or ambiguous rows from supervised loss, class weights and metrics;
they are never converted to the negative class.

Registered split counts are:

| Split | Train | Validation | Test | Positive distribution |
|---|---:|---:|---:|---|
| Stratified random | 926,263 | 198,484 | 198,487 | 1,203 / 257 / 259 |
| Temporal | 923,579 | 199,537 | 200,118 | 1,167 / 278 / 274 |

The fully inductive split remains blocked by account-graph connectivity. Typology and
group metadata remain valid Phase 3 contracts, but the transaction-level Phase 4 target
does not have a three-way source-typology assignment for all negative transactions, so
the current trainer does not claim those as supported supervised runs.

## Missing, categorical and identifier fields

The causal previous-incoming/outgoing intervals are legitimately missing for an
entity's first observed event. Median imputation is fitted on the training partition
only. `TX_TYPE` is already a stable prepared integer code and is constant in this local
snapshot, so the train-only preprocessor detects and removes it. `TX_ID`, account and
customer identifiers, source/destination indices, `ALERT_ID`, labels and split codes are
never learning features.

Full-public-graph structural features are label-free but transductive. They are allowed
for the registered stratified random comparison and fail closed for temporal runs.
