# Granularity-Aware AML Contract

## Status and purpose

This MDA-D contract tests a `CANDIDATE_THESIS`: cryptocurrency AML representations should match
the unit of supervision. It does not claim a proven, novel, statistically significant, or
state-of-the-art result.

## Separate prediction contracts

| Risk contract | Source task | Target semantics | Available evidence | Primary model family |
|---|---|---|---|---|
| Transaction-local risk | Elliptic Bitcoin transaction node | source illicit/licit transaction label | 93 native transaction attributes plus a transaction-flow graph | frozen MDA-B/MDA-C feature-first evidence |
| Account-local risk | Ethereum account/address | source community `FLAG` on a unique account row | account-history aggregate KPIs; no native edge table or event timeline | feature-first classifier |
| Structural risk | Elliptic2 connected-component subgraph | source suspicious/licit labelled subgraph | directed member-node/member-edge core; optional separately governed background | subgraph summary, set, and graph classifiers |

The three targets are not common semantics. Their probabilities remain separate. No MDA-D code
maps an unknown label to benign, transfers model parameters across these tasks, or combines the
outputs into one score.

## Local-risk boundary

Local-risk prediction consumes only attributes supplied for the target row or node under the
dataset's own contract. The Ethereum release contains 4,671 supervised unique accounts after all
10 rows belonging to five duplicate identifiers are quarantined. It has no authoritative native
transaction edge table, so no graph, wallet interaction topology, or temporal event sequence is
constructed.

Imputation, availability selection and scaling are fit on the immutable training partition only.
The locked test cannot be loaded until a validation-selected configuration fingerprint is frozen
as `TEST_READY`.

## Subgraph-risk boundary

Elliptic2 predictions are explicitly `CONNECTED_COMPONENT_SUBGRAPH_CLASSIFICATION`. Core-only is
the primary regime and uses all permitted labelled components. The source-defined member nodes and
directed edges are sparse-batched; the 49.3-million-node/196.2-million-edge background graph is
never materialized on the GPU.

The baseline ladder separates four questions:

1. deterministic structural summaries plus HGB test source-faithful aggregate signal;
2. DeepSets tests feature-set learning without topology;
3. GIN and GraphSAGE test ordinary topology-aware message passing;
4. boundary-role GIN separately pools sources, sinks and interior nodes as a
   literature-adapted RevClassify-style baseline.

Real, no-edge and deterministic within-component shuffled controls preserve labels, component
membership, node features and, for shuffled graphs, edge count and degree multisets. No shuffle
can cross a labelled component boundary.

## Background-context boundary

The background regime is secondary and currently preregistered as one hop with at most 128 added
nodes and 256 added edges per core, deterministic identifier-based truncation, and bidirectional
lookup. It remains `NOT_EXECUTED` unless a disk-backed index can enforce those caps without a full
background materialization. Core-only and context results must never be merged without regime
labels.

## Future integration and explanation

A later investigation package may display both local feature evidence and structural subgraph
evidence, but MDA-D does not fuse their probabilities. If feature-first survives, Phase 9 should
apply SHAP/TreeSHAP to the selected tree model. If a topology-aware Elliptic2 model survives the
falsification controls, Phase 9 may apply GNNExplainer, PGExplainer, GraphLIME and intrinsic pooling
diagnostics to that frozen model. Calibration, report generation, RAG and Phase 9 execution are
outside MDA-D.
