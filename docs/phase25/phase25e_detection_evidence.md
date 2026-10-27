# Phase 25E Final Detection Evidence

## Evidence boundary

This document freezes the strongest classification and graph-value conclusions supported by the
Phase 25A--25D registries. It is a dataset-specific synthesis, not a cross-dataset leaderboard.
No locked test labels were opened and no missing result was imputed. The machine-readable bindings
are in `evaluation_registry/phase25e/claim_to_evidence.json`.

## Elliptic: feature information and learned graph aggregation

The Phase 25C feature MLP has mean validation AP **0.909190**. The strongest evaluated
graph-dependent family, real-edge GraphSAGE, has mean validation AP **0.834790**. The Phase 25B GCN
topology families have mean AP 0.709006 (real), 0.909782 (literal no-edge), and 0.560324
(time-stratified degree-preserving shuffled). For the matched GCN controls, real-minus-no-edge is
-0.200776 and real-minus-shuffled is +0.148682.

These observations distinguish four concepts:

1. The feature MLP tests information in the 93 permitted source-local attributes.
2. Real-edge GCN and GraphSAGE test explicit learned neighbour aggregation.
3. A no-edge neural control retains root/self transformations but no inter-node messages.
4. Graph neighbourhoods may still be useful for investigation even when message passing does not
   improve ranking.

The evidence shows that meaningful topology is better than the evaluated shuffled topology, but
the evaluated neighbour-aggregation architectures do not improve over the strongest feature-only
or no-edge controls. It does not show that graph structure is universally useless, that feature
fields are semantically independent of topology, or that every GNN will underperform.

## AMLSim: corrected CETRA-MoTIF and loss objectives

Under the original matched 200-epoch protocol, the five-seed mean transaction APs are:

| Objective | Mean AP | Sample SD | Interpretation |
|---|---:|---:|---|
| BCE | 0.632233 | 0.284063 | Unstable across seeds |
| Inverse-frequency BCE | 0.667736 | 0.030825 | Stable relative to BCE |
| CETRA-RARE | 0.727044 | 0.014646 | Higher than inverse-frequency BCE for all five matched seeds |

CETRA-RARE minus inverse-frequency BCE is +0.059308 AP (sample SD 0.035233; descriptive
seed-bootstrap interval [0.031088, 0.087572]). This result is validation-only and belongs to
controlled synthetic AMLSim. The seeds are repeated initializations on one split, not independent
datasets.

Extended inverse-frequency training changes its mean AP from 0.667736 to 0.711952 and increases its
sample SD from 0.030825 to 0.055573. Four of five seeds improve; the seed-71 best checkpoint is
unchanged. The extended CETRA-RARE family has no completed run in the frozen Phase 25D evidence.
Consequently, `EXTENDED_CETRA_RARE_COMPARISON = INCONCLUSIVE` until five matched extended records
exist. The unmatched descriptive comparison must not be used to claim maintained superiority.

## Ablation interpretation

The repaired full CETRA-MoTIF exceeds temporal-only by a mean +0.193780 AP and exceeds the
without-motif arm by +0.178404 under the Phase 25C matched seeds. Full-minus-without-relation
(+0.109904) and full-minus-without-auxiliary-losses (+0.062249) have mixed seed directions and
descriptive intervals crossing zero; they remain inconclusive component attributions. The repair
guarantees inactive-channel isolation, but an ablation still answers only the implemented
intervention.

Near-perfect subgraph AP is not treated as headline evidence. Simple size/time metadata baselines
also reach approximately perfect AP, and Phase 25D classifies the task as
`SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`.

## CETRA-GUARD and prior evidence

The available CETRA-GUARD record does not establish predictive or topology superiority. Its
feature HGB comparator remains slightly stronger in the registered evidence, and prior topology
controls are not a substitute for a new independent confirmation. This negative conclusion is
preserved rather than hidden by the stronger Phase 25 experiments.

## Defensible conclusions

- **RQ1:** Under the evaluated Elliptic protocol, learned message passing is sensitive to topology
  but does not improve over the strongest feature-only/no-edge controls.
- **RQ2:** Corrected CETRA-MoTIF is trainable and several channels matter under the AMLSim
  development protocol. CETRA-RARE's original five-seed ranking advantage is real in that protocol,
  while its fair extended-training comparison is pending.
- The evidence supports model ranking and controlled methodological analysis, not deployment,
  cross-chain transfer, criminal attribution, or universal GNN conclusions.

## Provenance

Primary sources are `evaluation_registry/phase25b/benchmark_summary.json`,
`evaluation_registry/phase25c/benchmark_summary.json`,
`evaluation_registry/phase25d/model_selection.json`,
`evaluation_registry/phase25d/extended_training_comparison.json`, and
`evaluation_registry/phase25d/subgraph_integrity_audit.json`. Their fingerprints are recorded by
`scripts/build_phase25e_publication.py`.
