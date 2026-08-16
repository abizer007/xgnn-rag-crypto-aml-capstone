# CETRA-MoTIF architecture contract

## Status and scope

CETRA-MoTIF (Motif-Temporal Interaction Fusion) is the working name of the Phase 7
research candidate. It is an in-repository design, not a validated global novelty,
state-of-the-art, superiority, calibration, or explanation claim. The implementation
covers P029-P033 on AMLSim only. It uses transaction/event risk plus subgraph risk;
AMLSim does not provide a legitimate account-level illicit label.

## Inputs and causal order

Let the current event be

\[
e_t=(u_t,v_t,x_t,t,i_t),
\]

where `u` and `v` are verified AMLSim source/destination accounts, `x` contains fixed
`log1p(amount)`, fixed `log1p(native timestamp)`, and the source categorical transaction
type, `t` is the native simulator step, and `i` is `TX_ID`. Events are ordered by
`(t ascending, i ascending)`. Every representation is captured before the current event
updates either endpoint history.

The bounded causal history is

\[
H_t=\{e_j:(t_j,i_j)<(t,i), e_j\text{ touches a permitted endpoint}\},
\]

truncated to the last four events per endpoint. The transaction-centered local graph uses
at most two hops, eight historical/current events, and ten accounts. It is constructed
from permitted events at or before the target cutoff, never from a future-complete graph.

## Verified heterogeneous graph

There are exactly two source-backed node types and two relation types:

- `account --sends--> transaction_event`
- `transaction_event --received_by--> account`

The current AMLSim snapshot contains only the source transaction category `TRANSFER`.
It remains a categorical source feature. No exchange, mixer, bridge, customer,
organization, or blockchain-identity semantics are inferred.

The relation encoder applies separate projections to sends and received-by historical
messages and mean-aggregates them over the sparse bounded event store:

\[
z_{rel}=\operatorname{LN}\left(
\frac{1}{|H_t|}\sum_{e_j\in H_t} W_{r_j}h_j
+\operatorname{MLP}(c_{rel})\right).
\]

The canonical encoder has 544 relation-specific/context parameters. No dense global
heterogeneous adjacency or global attention matrix is built.

## Four representation channels

### A. Temporal event channel

The Phase 6 causal GRU history encoder is reused. Source and destination endpoint
representations are combined with the current safe event features to produce
`z_event`. This retains predict-before-update behavior and does not alter frozen Phase 6
evidence.

### B. Local subgraph channel

`z_subgraph` is an MLP representation of bounded causal local-graph statistics: permitted
event/account fractions, native-step span, endpoint history occupancy, historical amount
summaries, and same-source-type fraction. The sparse heterogeneous API remains available
for explicit event/account construction and is used to verify node/relation semantics.

### C. Causal motif-role channel

`z_motif` encodes ten deterministic structural roles derived from information available at
the current cutoff: potential collector, potential disperser, intermediate relay, repeated
counterparty, chain interior, chain endpoint, completed-cycle participant, rapid
pass-through participant, hub, and spoke. Definitions are versioned in
`evaluation_registry/phase7_feature_policy.yaml`.

These roles are investigative structural indicators. They are not transaction fraud labels,
source typology labels, or legal conclusions. A cycle role becomes visible only when the
current event completes the bounded historical path. Future fan-out, pass-through, chain
extension, or alert membership cannot modify an earlier vector.

### D. Relation channel

`z_relation` uses the verified typed message functions and bounded sends/receives
occupancy. It does not invent relation semantics from detector motifs.

## Learned fusion

All channel widths are 16. The model computes per-event simplex gates:

\[
a_t=\operatorname{MLP}([z_{event};z_{subgraph};z_{motif};z_{relation}]),\qquad
g_t=\operatorname{softmax}(a_t),
\]

\[
z_{fused}=\operatorname{LN}\left(\sum_{c=1}^{4}g_{t,c}z_{t,c}\right).
\]

Inactive channels in registered variants are masked before the softmax. Aggregated gate
values are exported after canonical evaluation as descriptive diagnostics. They are not
formal explanations.

## Motif-role gated pooling and heads

For event `i` in subgraph `S`, the canonical pool computes

\[
\alpha_i=\operatorname{softmax}_{i\in S}
\left(w^\top\tanh(W[z_{fused,i};z_{motif,i}])\right),\qquad
z_S=\sum_{i\in S}\alpha_i z_{fused,i}.
\]

The API also supports mean, max, and ordinary learned-attention pooling. The P029 baseline
uses learned attention selected before canonical testing; the full candidate uses motif-role
gated pooling. Pooling weights are retained diagnostics, not explanations.

The transaction head maps `z_fused` to one transaction-risk logit. The subgraph head maps
`z_S` to `SOURCE_ALERT_SUBGRAPH` versus `MATCHED_NON_ALERT_SUBGRAPH`. It does not average
transaction probabilities. The typology head maps `z_S` to the two source-verified labels
`cycle` and `fan_in`; matched negatives and missing typologies use `UNKNOWN/UNAVAILABLE`
and are excluded from typology loss.

## Camouflage views and consistency

Phase 7 defines historical edge masking, selected feature attenuation, relation masking,
and oldest-history truncation. Each view removes or attenuates already-permitted context,
leaves the target and label unchanged, stays in the same split, and never mutates raw data.

For Bernoulli clean/camouflaged probabilities `p` and `q`, with `m=(p+q)/2`,

\[
L_{cam}=\tfrac12 KL(p\Vert m)+\tfrac12 KL(q\Vert m).
\]

This Jensen-Shannon objective is bounded and symmetric. It is a robustness objective, not
the Phase 8 augmentation or imbalance benchmark.

## Cross-scale objective

For transaction risks `p_i` in subgraph `S`, define the mean `\bar p_S` and a differentiable
soft-top summary

\[
p^{top}_S=\sum_i p_i\operatorname{softmax}(p_i/0.2).
\]

With margin `m=0.15`, the subgraph risk `q_S` is penalized only outside the interval
`[bar(p_S)-m, p_top_S+m]`:

\[
L_{cross}=\operatorname{ReLU}(\bar p_S-m-q_S)^2
+\operatorname{ReLU}(q_S-p^{top}_S-m)^2.
\]

This avoids forcing equality and prevents one isolated transaction from automatically
setting the whole subgraph to maximum risk.

## Total loss and canonical configuration

The canonical objective is

\[
L=L_{tx}+0.5L_{sub}+0.2L_{typ}+0.2L_{cam}+0.1L_{cross}.
\]

`L_tx` and `L_sub` are unweighted binary cross-entropy; `L_typ` is cross-entropy over
known source typologies only. No class weighting, focal loss, oversampling, threshold
optimization, or calibration is present. Validation PR-AUC selects the checkpoint.

The frozen 6,826-parameter model contains 6,214 shared-encoder parameters, 2,961 temporal
parameters, 544 relation parameters, 289 transaction-head parameters, 289 subgraph-head
parameters, and 34 typology-head parameters. The configuration fingerprint is
`a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9`.

## Lineage and exports

Every canonical record resolves raw/prepared/graph checksums, immutable split and context
fingerprints, motif/subgraph policy fingerprints, configuration checksum, seed, checkpoint
checksum, and evaluation record. Up to 10,000 compact transaction embeddings are exported
with checkpoint/split/feature lineage. No retrieval index, RAG corpus, generated report,
dashboard, calibration artifact, or formal explanation is produced in Phase 7.
