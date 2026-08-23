# CETRA portability contract

## Status and boundary

This document defines the `MULTI_DATASET_ACTIVATION_B` (`MDA-B`) portability layer. It is an
in-house system design for preserving heterogeneous source tasks, not a claim of a novel
universal algorithm. Standard input projections, masked softmax, GNN layers, temporal
encoding, structural features, and rare-event losses remain standard methodology. A
literature audit is required before any novelty claim.

The contract does not implement Phase 9 explainability, probability calibration, threshold
selection, cross-dataset transfer, retrieval, report generation, or a dashboard.

## Task adapter

For dataset (d), the typed adapter is

\[
 A_d=(U_d,G_d,X_d,C_d,T_d,H_d,L_d,M_d),
\]

where (U_d) is the source prediction unit, (G_d) the graph unit, (X_d) the native input
width, (C_d) the available semantic channels, (T_d) the topology policy, (H_d) the
task-specific prediction head, (L_d) the loss contract, and (M_d) the label/unknown mask.
An adapter may not redefine the source target merely to resemble AMLSim.

| Dataset/view | Target unit | Graph unit | Native input | Available CETRA channels | Head |
|---|---|---|---:|---|---|
| Elliptic | transaction node | directed transaction flow | 93 strict local | temporal, structural, motif | transaction risk |
| Elliptic++ transaction | transaction node | directed transaction flow | 93 strict local | temporal, structural, motif | transaction risk |
| Elliptic2 | connected-component subgraph | bounded sparse component | adapter-specific | structural | subgraph risk |
| Ethereum | account/address | no native graph | 34 available numeric KPIs | none | account risk |
| YelpChi | review node | native multi-relation graph | 32 sparse | relation | review risk |
| Amazon | user node | native multi-relation graph | 25 sparse | relation | user risk |

Elliptic unknown labels remain graph context and are never supervised. Ethereum's ambiguous
duplicate addresses remain quarantined. YelpChi and Amazon labels are generic fraud/spam
labels, not AML labels.

## Dataset input projection and common latent width

Each dataset has an independent projection

\[
 b_d=\operatorname{LN}(\operatorname{GELU}(W_d x_d+b_d)),\qquad b_d\in\mathbb{R}^{h}.
\]

The MDA-B Elliptic canonical width is (h=32). The projection records native dimension,
latent dimension, feature-availability mask, and train-only preprocessing fingerprint.
Missingness is resolved by an explicit train-fitted imputation/availability contract before
projection. A numeric zero is a value; it is never the marker for an unavailable feature or
channel.

## Availability-aware fusion

The canonical channel order is temporal, structural, motif, relation. For channel (c),
let (a_c\in\{0,1\}) be semantic availability and (z_c\in\mathbb{R}^{h}) the channel
representation. Gate logits are

\[
 \ell_c=w_c^\top[z_1;\ldots;z_C]+q_c.
\]

The masked logits and simplex weights are

\[
 \tilde\ell_c=
 \begin{cases}
 \ell_c,&a_c=1,\\
 -\infty,&a_c=0,
 \end{cases}
 \qquad
 g_c=\frac{\exp(\tilde\ell_c)}{\sum_j\exp(\tilde\ell_j)}.
\]

Thus (g_c=0) exactly for every unavailable channel. The fused representation is

\[
 z=\operatorname{LN}\left(\sum_c g_c z_c\right).
\]

At least one semantic channel is required for fusion. A dataset with no graph/temporal
channels, such as the prepared Ethereum account view, uses the native projected
representation and task head rather than fake zero channel evidence.

## Elliptic strict temporal context

Elliptic transactions remain nodes. For target transaction (v) at native step (t_v), a
directed message edge (u\rightarrow v) is permitted only if

\[
 t_u\le t_v.
\]

No future node, edge, degree, feature, or motif may influence (v). The strict view contains
the 93 source-local fields, native step, and newly recomputed causal context. The 72 source
aggregated-neighbour fields are `TRANSDUCTIVE_ONLY` because their strict temporal safety is
unverified. Preprocessing is fitted on known-labelled training indices only; unknown nodes
may still supply label-free permitted context.

The temporal channel uses the bounded incoming predecessor mean and mean non-negative native
step delta. It does not invent account histories or convert native steps to wall-clock time.

## Structural and motif channels

MDA-B uses sparse one-hop transaction-centered statistics. No dense
(203{,}769\times203{,}769) adjacency is materialized. The registered roles are:

| Role | Definition at target cutoff |
|---|---|
| predecessor concentration | \(\log(1+d^-_{causal})\) |
| successor dispersion | \(\log(1+d^+_{visible})\) |
| chain interior | permitted predecessor and successor both exist |
| chain endpoint | exactly one of predecessor/successor exists |
| local merge | at least two permitted predecessors |
| local split | at least two permitted successors |
| completed bounded cycle | reciprocal two-edge closure visible by the target cutoff |
| local hub-like position | permitted local degree at least three |

These are structural graph roles, not laundering typologies. Repeated-counterparty and rapid
pass-through AMLSim roles are unavailable/unsupported without account or verified duration
semantics. The full semantic differences and cutoffs are in
`evaluation_registry/mda_b_motif_portability.yaml`.

## Relation and auxiliary-head policy

The canonical Elliptic graph has one verified directed transaction-flow relation. MDA-B does
not invent heterogeneous relations merely to activate an architectural channel; relation is
unavailable and receives exact zero gate mass. AMLSim source-alert subgraph supervision and
`cycle`/`fan_in` typology heads are disabled. Motif detector outputs never become typology
ground truth.

## Model contracts

- `feature_baseline`: validation-selected repository classical estimator on the same safe
  feature view.
- `gcn`, `graphsage`, `gat`: sparse transaction-node literature-standard architectures.
- `temporal_gnn`: native projection plus the causal predecessor channel.
- `cetra_motif_elliptic`: availability-aware temporal + structural + motif fusion.
- `cetra_rare_frozen`: the portable representation with mathematically valid Phase 8 rarity
  coefficients unchanged.
- `cetra_rare_adapted`: the same representation with a small preregistered target-domain
  coefficient adaptation.

All heads return one transaction-risk logit. Threshold 0.5 is fixed. No calibration or
threshold search is allowed. Training-derived class/effective-number weights and hard
negative pairs use training labels only.

## Test firewall and reproducibility

Development may load `train` and `validation` indices only. A locked-test index request is
rejected until a validation-selected configuration and checkpoint checksum are frozen as
`TEST_READY`. Reservation precedes test loading; duplicate non-invalidated canonical access
is rejected. A software defect is retained as `INVALIDATED` with a reason and requires a new
fingerprint.

Each canonical record resolves the dataset/prepared/split/feature/config/checkpoint and
prediction checksums, seed, environment, parameters, metrics, runtime, curves, and optional
representations. Large predictions, curves, checkpoints, and embeddings remain ignored local
artifacts; versioned manifests retain their checksums. Gate weights are diagnostics, not
explanations.
