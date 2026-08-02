# Data, Graph, Split and Leakage Contract

Version: 1.0.0

## Required future split registry

Later phases must implement immutable manifests for:

- random reproduction splits;
- chronological holdout;
- rolling temporal folds;
- inductive node/entity splits;
- disjoint-subgraph splits;
- label-scarcity splits at 1%, 2%, 5%, 10% and 20%;
- typology-held-out splits; and
- cross-dataset transfer splits.

Random reproduction is for literature comparison and debugging, not primary
deployment-like evidence. Each manifest declares dataset/version, graph unit,
allowed transductive information, train/validation/test indices, generation code,
seed, timestamp rules and checksums.

## Mandatory leakage prohibitions

1. Fit preprocessing only on training data.
2. Validation and test statistics cannot influence normalization, imputation,
   feature selection, threshold tuning or model selection.
3. KNN semantic views may use only data permitted by the declared protocol.
4. Generate synthetic samples and subgraphs only after splitting.
5. Validation or test subgraphs cannot be structural anchors for synthesis.
6. Detect and report overlapping train/test subgraphs before any run.
7. Never map unknown labels to benign automatically.
8. Future-period nodes and edges cannot enter strict temporal pretraining.
9. Split indices are immutable, versioned and checksum-tracked.
10. Dataset-specific graph construction, timestamp and label policies are frozen in
    manifests before model comparison.

The machine-readable schemas are `split_manifest`, `graph_manifest`,
`feature_manifest` and `leakage_audit` in `src/cetra_aml/schemas/`. Phase 1 defines
those schemas but creates no real split files.
