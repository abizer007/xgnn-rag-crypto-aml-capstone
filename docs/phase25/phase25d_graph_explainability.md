# Phase 25D Graph Explainability

Status: `PASS_BOUNDED_OCCLUSION`. Explainee: `phase25c-elliptic-graphsage-real-weighted_bce-s101-e562beb619-20261024T154721523508Z`.

The selected explainee is the verified real-edge, two-layer GraphSAGE Phase 25C handoff model. The no-edge model was not used for edge attribution. Twenty deterministic validation cases (five per confusion cohort) were explained with exact bounded incoming receptive fields, individual edge occlusion, top-k deletion/insertion, feature-dimension mean occlusion, same-size random edge baselines, perturbation stability, and a matched architecture seed comparison.

## Aggregate executed evidence

- Cases: 20.
- Mean deletion fidelity: 0.074902; random same-size mean: 0.060955; advantage: 0.013947.
- Mean insertion fidelity from the no-edge baseline: 0.095445; mean reported-edge sparsity fraction: 0.823438; mean leading feature-occlusion effect: 0.214341.
- Mean perturbation top-k Jaccard: 0.900000; seed-101 versus seed-13 top-k Jaccard: 0.854762.
- Mean context: 4.40 nodes and 3.75 edges; total runtime 3.05 seconds.
- Maximum bounded/global probability mismatch: 0.0000001192.

Feature identifiers remain anonymous. Edge and feature occlusion describe model sensitivity, not causal criminal conduct. A differentiable GNNExplainer-style mask was not claimed because the registered sparse layers do not accept edge weights; introducing a surrogate would require separate validation.
