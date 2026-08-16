# Structural Features

The general CPU implementation supports directed degree and weighted degree, unique
neighbors, one/two-hop counts, PageRank, weak/strong components, component size,
clustering, reciprocity, ego size, density, HITS-style hub/authority, fan-in/out and
repeated counterparties. It can restrict input to explicitly training-visible edges.

The full AMLSim artifact computes 12 scalable features for every account: in/out/total
degree, weighted in/out degree, unique predecessor/successor counts, weak component ID,
component size, PageRank and fan-in/out scores. Strong components, clustering, HITS,
bridge approximation and two-hop counts are explicitly not materialized at full scale.
The full-public-graph artifact is descriptive and is not authorized for temporal model
training; split-visible recomputation is required later.

The full artifact records two weak components and one isolated node. The formal registry
in `data_registry/features.yaml` classifies PageRank and other global topology features as
potentially leaky unless recomputed on train-only or causal snapshots.
