# Phase 25H temporal protocol rehabilitation

## Decision

Phase 25H adopts a categorical chronological access contract. During fitting, model computation can access only nodes, source-local features, causal edges, and known supervision available through native step 34. Validation inference uses a separately constructed prefix through step 41 and has no gradient path. A future assessment must rebuild inference independently at each step 42–49, after authorization, using only the graph prefix visible at that step.

The Phase 25F protocol and all Phase 25A/B artifacts remain immutable. Historical GCN checkpoints are supporting evidence only; the Phase 25H primary inventory uses fifteen independently trained strict-scope checkpoints.

## Verified original defect

The Phase 25A/B trainer called `mda_b.prepare_inputs` before its masked loss. That path transformed and tensorized all 203,769 prepared rows. The loss indexed 29,894 training labels and validation selection indexed 7,829 validation labels, so future labels were not supervised, but 36,824 post-validation feature rows were materialized. The full sparse edge tensor was also supplied to the GCN forward pass.

The historical computation therefore had five distinct properties:

1. Future-data materialization: present and contract-inconsistent.
2. Future influence on permitted outputs: no functional path found on this graph.
3. Future influence on gradients: no functional path found on this graph.
4. Future influence on GCN normalization: no affected permitted message was found in the registered topology.
5. Future influence on model selection: no numerical effect was found within `1e-6`, but categorical access compliance still failed.

## New implementation

`phase25h_data.py` streams the registered raw files. For the development package it parses numeric features and source classes only for rows through step 41. Rows after the cutoff are skipped before numeric feature decoding and before source-class interpretation. Unknown labels remain `-1`, participate only as permitted context, and never enter loss or metrics.

Preprocessing is fit on the 29,894 known training rows only. Stable compact indices preserve raw feature-row order. An edge is retained only when both endpoints are visible and the source time is not later than the destination time. The resulting scopes are:

| Scope | Cutoff | Nodes | Directed edges | Known supervised rows |
|---|---:|---:|---:|---:|
| Fitting | 34 | 136,265 | 156,843 | 29,894 |
| Development inference | 41 | 166,945 | 192,203 | 7,829 validation rows |

The GCN training forward pass receives only the fitting scope. Development inference receives only the development scope. There is no tensor containing a post-step-34 feature during a gradient-bearing forward pass.

## Adversarial regression evidence

The regression fixture adds an artificial future transaction and a future outgoing edge from a training node. Under a full graph, that edge changes the source-degree normalization and the training gradient. Under the Phase 25H prefix constructor, the feature tensor, edge tensor, fingerprint, predictions, and gradients are identical. This makes the test capable of detecting the exact class of normalization leakage that happens not to occur naturally in the registered Elliptic graph.

## Historical equivalence and its limit

All fifteen historical GCN checkpoints were restored and evaluated on the strict step-41 scope. Transaction identities and labels aligned exactly. Maximum absolute probability deltas ranged from `1.49e-7` to `6.56e-7`, so every vector was equivalent within `1e-6`.

This equivalence is a property of the particular graph and checkpoints. It does not retroactively make an all-row fitting execution compliant with a categorical no-future-materialization rule. The new primary protocol therefore uses the separately versioned strict fits.

## Scientific consequence

The corrected benchmark preserves the qualitative development ranking: no-edge GCN remains strongest, real-edge GCN remains intermediate, and shuffled-edge GCN remains weakest. Magnitudes changed, so Phase 25H reports both histories rather than rewriting the earlier evidence. These are development results, not final retrospective-assessment confirmation.

