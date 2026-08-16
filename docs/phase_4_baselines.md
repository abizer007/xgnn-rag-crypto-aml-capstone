# Phase 4 Non-GNN Baseline Protocol

Phase 4 implements P020 and P021 only. Every learned model consumes a tabular matrix.
Graph-derived inputs are fixed Phase 3 structural descriptors; no model layer receives
edges, neighborhoods or adjacency information, and no message passing is implemented.

## Feature views

`evaluation_registry/feature_views/amlsim.yaml` versions F0–F7. F0 contains amount only;
F1 adds eligible direct timestamp and transaction-type fields; F2 maps the source and
destination account structural descriptors onto each transaction; F3 contains the 12
causal Phase 3 temporal descriptors; F4–F6 are explicit concatenations. F7 is blocked:
the current motif artifact was detected only inside source alert subgraphs, so using it
would reveal alert membership and would misrepresent a heuristic as ground truth.

F2, F4 and F6 use the Phase 3 full-public-graph artifact and therefore support only the
registered transductive random split. The temporal validator refuses them. F0, F1, F3
and F5 are causal and may be used with the temporal split.

## Preprocessing and leakage controls

The reusable preprocessor is fitted only when its declared partition is `train`. It:

- rejects labels, split fields, identifiers and future-derived names;
- rejects exact numeric copies of the target and positive-only populated fields;
- records missing values and removes train-constant columns;
- learns medians, means and standard deviations from training rows only;
- applies immutable transform-only statistics to validation and test rows;
- records all fitted statistics and a stable preprocessing hash;
- is serialized beside the selected model.

The loader reads only checksum-verified Phase 3 NPZ artifacts and registered split
assignments. It never reads raw CSV files. Development limits are deterministic,
stratified within each immutable partition, and reported as subsamples rather than
full-data results.

## Baseline suite

P020 provides most-frequent and stratified dummy classifiers, unweighted and balanced
logistic regression, modified-Huber SGD as a signed-score linear margin model, a bounded
decision tree, random forest, extra trees and histogram gradient boosting. Logistic
regression, random forest and histogram gradient boosting also run on F6 as H1.

P021 provides configurable feed-forward transaction (F1), structural (F2), temporal
(F3) and hybrid (F6) MLPs. Binary training uses raw logits with
`BCEWithLogitsLoss`; sigmoid is applied only for scoring. Architecture, activation,
dropout, normalization, optimizer, learning rate, weight decay, batch size, epochs,
patience, gradient clipping, seed and device are configuration fields. The optional H3
baseline trains a feed-forward encoder, extracts label-free embeddings, and fits a
balanced logistic classifier using training embeddings and training labels only.

## Selection, thresholds and metrics

Candidate budgets are deliberately small and versioned in
`configs/models/phase4/models.yaml`. Candidate selection uses validation average
precision only. MLP stopping uses validation loss. Test labels do not control
preprocessing, stopping, candidate selection, features or thresholds.

Probabilistic outputs use the fixed 0.5 threshold. Signed margin scores use zero.
Outputs are explicitly uncalibrated. Average precision/PR-AUC is primary; accuracy is
diagnostic only. Precision, recall, F1, F2, ROC-AUC, balanced accuracy, MCC,
specificity, error rates, confusion matrix, class support, prediction counts, score
summaries and runtimes are recorded. A partition missing either class fails closed.

## Resource profiles and boundaries

`smoke.yaml`, `development.yaml` and `full.yaml` distinguish 10,000/5,000/5,000-row
smoke runs, bounded development runs and complete registered splits. Classical
parallelism and MLP batch size are controlled. Every result records whether it is a
subsample.

No anomaly benchmark, score-fusion baseline or optional external boosting library is
required for completion. No calibration, imbalance experiment matrix, explainer,
retrieval component, report generator, dashboard, GCN, GraphSAGE, GAT, GIN, temporal
GNN, graph transformer or any other Phase 5+ component is implemented.
