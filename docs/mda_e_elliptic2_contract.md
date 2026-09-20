# MDA-E Elliptic2 Contract

## Scientific boundary

MDA-E evaluates whether source-native Elliptic2 attributes and bounded graph context provide
material graph utility. It does not execute or select an explanation method. The prediction unit is
the source-defined connected-component subgraph identified by `ccId`; the source-defined target is
`connected_components.csv:ccLabel`. A subgraph label is never copied to its member nodes.

`licit` is the registered negative class and `suspicious`/`illicit` is the registered positive
class. Unknown or ambiguous labels are excluded from supervised loss and metrics, never converted
to negatives. These are benchmark risk annotations, not proof of wrongdoing.

## Native source schema

The checksum-registered acquisition contains:

- `background_nodes.csv`: `clId` plus 43 anonymous native fields, `feat#1`–`feat#43`.
- `background_edges.csv`: `clId1`, `clId2`, `txId` plus 95 anonymous native fields,
  `feat#1`–`feat#95`.
- `nodes.csv`: membership relation `clId -> ccId`.
- `edges.csv`: labeled-core edge identifiers `clId1`, `clId2`, `txId`.
- `connected_components.csv`: prediction-unit identifier and source-defined label.

All `feat#N` meanings remain `SEMANTICS_UNVERIFIED`; no AML meaning is invented. Native IDs,
transaction IDs, component IDs, labels, split membership, provenance, and any target-derived field
are prohibited model inputs. The full per-field policy is registered in
`evaluation_registry/mda_e_elliptic2_feature_registry.yaml`.

## Storage and access

The raw graph is never loaded into Python object memory, pandas, GPU memory, or one giant tensor.
The reproducible SQLite index contains all raw node and edge rows required for one-hop incidence
around every registered labeled-core node. Native feature vectors are packed float32 blobs;
source-row order is retained for stable tie-breaking. B-tree indexes support node ID, source
incidence, and destination incidence lookups. The large index is ignored; its manifest and
fingerprint are tracked.

This is a task-scoped one-hop access index, not a claim that the complete background graph was
duplicated. Every raw node and edge row is streamed during construction, and required incident
rows are selected without labels or split membership.

## Preprocessing

Numerical imputation, train-constant exclusion, scaling, and optional missing indicators are fit on
training rows only. The fitted means, scales, kept feature order, and fingerprint are immutable for
validation and test. IDs, labels, split fields, and target proxies are excluded before fitting.

## Known limitations

Dataset terms remain `PENDING_VERIFICATION` in the existing dataset card. Temporal support is
unavailable in the registered label tables. Native field semantics are anonymized. The split is
component-disjoint, while shared background context is source-inherent and is not claimed
entity-disjoint.

