# Graph Construction

The common interchange contract has optional fields and does not force one graph view.
It supports stable graph/node/edge IDs, types and relations, source/destination,
direction, timestamp, value/currency, original IDs, label provenance, feature reference,
dataset/source provenance, subgraph ID and split visibility.

AMLSim and IBM AML use account/entity nodes with transactions as directed edges;
Elliptic uses transactions as nodes; Elliptic++ supports transaction, address and typed
bipartite views; Elliptic2 is subgraph classification; PaySim supports a derived account
multigraph while retaining its tabular view; CARE-GNN preserves native relations;
Ethereum and incomplete IEEE-CIS remain non-graph in the validated local state.

The generated AMLSim graph contains 10,000 nodes and 1,323,234 directed weighted edges.
Its NPZ arrays avoid duplicating identifiers and are linked to the split index by TX_ID.
