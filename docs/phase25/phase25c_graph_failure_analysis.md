# Phase 25C Elliptic Graph-Learning Failure Analysis

## Finding

The independently recomputed Phase 25B result remains intact: the five-seed real-minus-no-edge
validation AP effect is -0.200776. No identifier, label, prediction alignment,
preprocessing, split-overlap, unknown-label, aggregate-feature, identifier-feature, or native-time
feature defect was found. One firewall implementation gap was found: Phase 25B tensorized the full
prepared feature matrix, including 36,824 rows after the validation
cutoff, even though it never loaded locked-test indices or used their labels. The causal graph has
0 future-to-development and 0
future-to-training directed edges. Because every retained edge is monotone forward in time and the
model aggregates source to destination with per-node LayerNorm, there is no direct or multi-hop
future-to-development message path. The gap is real unnecessary tensorization and an overbroad
firewall claim, but it does not explain the no-edge AP. Phase 25C controls must use train-only tensors
during fitting and development-only tensors during validation.

The matched Phase 25C MLP/GraphSAGE control matrix is **complete**. Its GraphSAGE
real-minus-no-edge mean AP is -0.074166 and its GraphSAGE no-edge-minus-MLP mean AP is
-0.000234. These controls determine whether the effect persists with explicit root and
neighbor transforms and whether the self-only neural transform beats a pure MLP.

## Feature and split safety audit

The model receives exactly 93 train-standardized source-local fields from zero-based source columns
2:95. Transaction ID and native time are not feature columns; native time is used to construct the
causal topology. The separately prepared 72 aggregate fields are
excluded. Preprocessing fits means, imputation values, scales, and the availability mask on training
rows only and does not consume labels. The 93 fields are anonymous, so indirect structural content
cannot be ruled out and is `PENDING_VERIFICATION`, not assumed absent.

Training has 29,894 labeled rows over time steps 1-
34; validation has 7,829 labeled rows over steps
35-41. Their indices do not
overlap, transaction identifiers are globally unique, prediction arrays exactly match validation
IDs/labels, and unknown labels never enter supervision. Validation labels are used for explicit
development selection and diagnostics, never for preprocessing or gradient updates. Locked-test
indices were not loaded.

## Measured model behavior

Among 22,898 real edges whose endpoints are both labeled training observations,
94.7244% connect the same class. This is a descriptive homophily
diagnostic; endpoint marginals imply 88.1899% agreement, for an excess
of +6.5346%. This is not a
causal explanation. Degree-binned errors and time-step AP are preserved in the
machine audit for both seed-42 real and no-edge checkpoints. Learning curves contain finite losses,
AP values, and gradient norms; real/no-edge gradient-norm p95 values are
0.846695 and
1.225354.

For the exact seed-42 checkpoints, final validation representation mean dimension variance is
0.322314 with real edges and
0.406166 with no edges; covariance effective ranks are
4.627 and
4.946. These are exploratory collapse/oversmoothing
proxies. They can identify consistency with oversmoothing but cannot by themselves establish it as
the causal mechanism.

## Scientific interpretation

- `SUPPORTED_BY_VALIDATION_EVIDENCE`: meaningful GCN neighbor aggregation hurts relative to the same
  architecture with no inter-node messages.
- `SUPPORTED_BY_VALIDATION_EVIDENCE`: real connectivity remains better than degree-preserving
  shuffled connectivity, so relationships are not interchangeable noise.
- `FOUND_WITHOUT_FUNCTIONAL_PREDICTION_PATH`: unnecessary post-validation feature tensorization;
  zero future-to-development message paths mean it does not explain the 0.9098 no-edge mean AP.
- `PLAUSIBLE_NOT_IDENTIFIED_CONCRETELY`: anonymous local attributes may already carry contextual
  signal.
- `INCONCLUSIVE`: whether heterophily, oversmoothing, normalization, or structural noise is the
  dominant mechanism.

## Phase 25D explainee handoff

The highest no-edge model is not eligible for edge explanations because its predictions do not
depend on inter-node messages. It remains suitable for feature attribution. A reproducible
real-edge weighted-BCE model is selected from the predeclared GCN and GraphSAGE controls as the
graph-dependent explainee candidate on `elliptic_temporal_v1` and `STRICT_SOURCE_LOCAL_93`; its exact
experiment, seed, checkpoint, and prediction checksums are in the machine audit. Phase 25D should
compare edge occlusion, feature occlusion, integrated
gradients, and learned sparse masks using deletion/insertion fidelity, perturbation/seed stability,
sparsity, and bounded runtime. Gate or attention weights must not be presented as causal
explanations. Bounded TP/FP/FN/TN transaction examples are recorded in the machine audit.

Machine evidence: `evaluation_registry/phase25c/elliptic_graph_audit.json`.
