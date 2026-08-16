# AML Motif Library

`configs/motifs/library.yaml` defines 20 versioned motifs split among exact structural,
threshold structural, temporal heuristic, domain-dependent heuristic and placeholder
categories. Each definition records its pattern, representation, required/optional
attributes, thresholds, temporal/direction/value constraints, dataset support,
limitations, likely false positives and investigator guidance.

Implemented detector families include fan-in, fan-out, gather-scatter, scatter-gather,
cycles, multi-hop structure, rapid pass-through, hub-and-spoke, burst dispersion and
structuring indicators. Peeling, layering, repeated split/merge, mixer-like and circular
flow are defined for configurable domain use; bridge-hop and cross-chain transition are
inactive placeholders because no local source has verified relation/chain metadata.

AMLSim detection runs over all 391 source-defined alert subgraphs and produced 1,922
overlapping matches: 183 directed cycles, 196 fan-in, 190 hub-and-spoke, 434 rapid
pass-through and 919 transfer-chain indicators. Chain hopping and exchange cash-out are
explicit inactive placeholders because no local source supplies verified cross-chain or
entity-role semantics. Every output states that a match is a risk indicator for human
review, never proof of crime. Future explanation, retrieval and visualization systems
may consume the deterministic IDs, but none is implemented in Phase 3.
