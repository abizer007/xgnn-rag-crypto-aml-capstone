# MDA-E Graph-Utility Protocol

## Questions and feature views

The primary question is whether the native-attribute graph predictor exceeds the feature-only
predictor on positive-class PR-AUC. Secondary comparisons test real topology against no-edge and
shuffled topology, seed stability, node-only versus node+edge evidence, and bounded context versus
core-only evidence.

Registered views are prevalence, feature-only native summaries, node-feature GraphSAGE,
node+edge edge-aware GraphSAGE, no-edge, and target-shuffled topology. The edge-aware message is:

`m(u -> v) = ReLU(W_m [h_u || ReLU(W_e e_uv)])`

Messages are mean-aggregated at the target and combined with the target state. Edge rows remain
aligned with their source nodes and attributes in the shuffled control; only target endpoints are
permuted by a fixed component-and-seed-derived permutation. The permutation is identical across
epochs and inference for the same registered seed and preserves the component's source out-degree
and target in-degree multisets.

The matched no-edge control retains every node feature and edge-feature row but replaces each
cross-node message with a source-node self-message. Thus edge attributes and message count remain
available while inter-node propagation is removed. It is architecture-matched but, as disclosed,
is a no-cross-node-propagation control rather than an estimator with zero message rows.

## Bounded one-hop context

For each labeled component, member nodes are the core. Incoming and outgoing incident edges are
eligible. Neighbor nodes are ordered by native ID; edges are ordered by source, target,
transaction ID, and raw source-row number. The canonical limit is 16 added nodes and 64 total
selected edges. No random sampling is used. Duplicate raw edges and self-loops are preserved if
within budget. Missing selected endpoints fail closed. Labels, model scores, and explanation output
never influence selection.

## Development and locked test

Training and validation are available during development. Test labels and metrics are unavailable
until model, feature view, preprocessing, context, hyperparameters, controls, seeds, metrics,
threshold, and materiality rule are frozen. Each frozen test configuration is reserved and executed
once; duplicate access is rejected. Architecture selection and threshold selection use no test
information.

The matched graph training budget is three epochs for every role, control, and seed. This budget
was fixed before any validation result or test access after a pre-firewall runtime profile showed
that ten epochs across the full ten-run matrix would be operationally disproportionate. The
runtime-only profile produced no candidate metric and did not alter a scientific threshold.
Missing indicators are emitted only for model-eligible fields with train-observed missingness. The
verified selected one-hop view has no missing native values, so its canonical indicator block is
empty rather than an all-zero duplicate of the 43 node and 95 edge inputs.

## Frozen decision rule

PR-AUC is primary; accuracy is diagnostic only. Graph value requires all audits to pass, real-edge
PR-AUC of at least `0.0340585`, and an improvement of at least `0.005` absolute and `10%` relative
over each of feature-only, no-edge, and shuffled controls. All three development-seed deltas must
be positive and the median absolute delta must be at least `0.005`. The bounded index and inference
must also complete without full-graph materialization. These thresholds were frozen before test
access in `configs/models/mda_e/canonical.yaml`.

Native attribute value is supported only when the feature-only PR-AUC exceeds MDA-D's strongest
Elliptic2 topology-limited test PR-AUC (`0.027617`) by at least `0.005`.

This deliberately exceeds MDA-D's sub-one-point topology deltas and prevents a tiny positive
epsilon from activating graph explanation. A pass yields `E-PATH-1 — GRAPH_VALUE_SUPPORTED`.
Attribute improvement without graph utility yields
`E-PATH-2 — FEATURE_VALUE_SUPPORTED_GRAPH_VALUE_NOT_SUPPORTED`. Small or unstable differences
yield `E-PATH-3 — GRAPH_UTILITY_INCONCLUSIVE`; lawful or technical inability to prepare the data
yields `E-PATH-4 — DATA_OR_COMPUTE_BLOCKED`.

Even a pass only makes Phase 9B scientifically eligible. It does not complete or execute P043–P045,
P047–P049, or P051.
