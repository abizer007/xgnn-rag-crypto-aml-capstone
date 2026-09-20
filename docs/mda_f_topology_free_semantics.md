# MDA-F computational semantics

The implementation is `EdgeAwareSubgraphClassifier`; the scientific representation is a
source-associated native-attribute context encoder without cross-node propagation.
The historical `none` control maps every selected edge `(u,v)` to `(u,u)` and preserves
the aligned 95 native transaction fields. It does not remove every graph-derived input.

For each selected source u, the layer computes
`m_u = mean_{e:source(e)=u} ReLU(W_m [h_u || ReLU(W_e X_e)])` and then
`h'_u = dropout(ReLU(W_update [h_u || m_u]))`. An empty source neighborhood contributes
zeros. Two layers precede component mean/standard-deviation pooling and the existing head.

The precise function is `score = F(X_n, X_e, C, source_incidence)`.
Original destination connectivity is discarded. Changing destinations with fixed sources,
features, and context leaves the result unchanged. Reassigning source incidence can change it.
Consequently, invariance to arbitrary changes of both adjacency rows is **not** established.
Core masks, labels, and numeric component IDs are not supplied to the model's forward path.
Component batch membership determines pooling; native IDs determine context selection and
ordering upstream, but their numeric values are not feature columns.

Context membership was selected using both incoming and outgoing source edges, a one-hop
budget, at most 16 added nodes, and 64 selected edges. This is graph-derived preparation.
Source multiplicity also affects edge-feature aggregation and whether a node receives a
self-message. Native field meanings remain `SEMANTICS_UNVERIFIED`.

The node-only comparison uses the existing `SparseSubgraphClassifier` and the same self-edge
control. The two existing classes have different parameterizations; their comparison is an
operational representation comparison, not a perfectly parameter-matched causal attribution
of the entire delta to the 95 edge fields. No new architecture is introduced.

Machine evidence: `evaluation_registry/mda_f_representation_audit.json`.

