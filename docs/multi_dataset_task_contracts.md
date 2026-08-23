# Multi-Dataset Target and Task Contracts

MDA-A preserves source prediction units instead of coercing every dataset into AMLSim's
edge target. The authoritative machine-readable definitions are
`data_registry/target_contracts.yaml` and `evaluation_registry/prediction_tasks/`.

| Dataset | Prediction unit | Graph unit | Positive / negative semantics | Unknown and ambiguity policy |
|---|---|---|---|---|
| AMLSim | transaction edge | account transaction multigraph | alert member / non-member | Unknown and ambiguous excluded |
| Elliptic | transaction node | directed transaction-flow graph | class 1 illicit / class 2 licit | class `unknown` retained as context, never negative |
| Elliptic++ | transaction node (ready view) | independent transaction-flow graph | class 1 / class 2 | class 3 retained as context, never negative; address task stays separate |
| IBM AML | transaction edge | variant-specific bank-account multigraph | `Is Laundering=1/0` | Unknown and ambiguous excluded; variants never concatenated |
| Elliptic2 | connected-component subgraph | labeled subgraph in background cluster graph | suspicious / licit component | Background/unknown context never becomes licit |
| Ethereum | account/address | no native graph in selected release | `FLAG=1/0` | all duplicate identifiers quarantined; contradictory labels never adjudicated |
| AMLworld | pending verification | unavailable | unavailable | no supervised use |
| IEEE-CIS | tabular transaction | no native graph | `isFraud=1/0`, if training data is acquired | Unknown excluded; submission rows supply no label |
| PaySim | transaction | native row; graph not prepared | `isFraud=1/0` | `isFlaggedFraud` is a separate source field |
| YelpChi | review node | three-relation review graph | source spam/fraud / legitimate | generic fraud only; never called AML |
| Amazon | user node | three-relation user graph | source fraudulent / benign | generic fraud only; never called AML |

All frozen split manifests declare a locked test partition. Preprocessing is either fitted
on training indices only or, for native binary sparse CARE-GNN features, an explicit
identity transform requiring no fitted statistics. No cross-dataset normalization,
semantic KNN, graph concatenation, shared encoder, threshold tuning, or calibration is
performed in MDA-A.
