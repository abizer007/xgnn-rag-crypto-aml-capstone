# CETRA-GUARD architecture

## Problem motivation

MDA-B found that strict-temporal Elliptic transaction features (PR-AUC 0.536940) exceeded the
temporal GNN (0.391319), portable CETRA (0.354909), and RARE-Adapted (0.222654). MDA-C therefore
tests graph information as a conservative correction to a strong detector, not as a mandatory
primary representation.

## Expert contracts

The feature expert, \(E_f\), is the independently fitted MDA-B
`HistogramGradientBoostingClassifier` family with learning rate 0.08, 100 iterations, and 31
maximum leaf nodes. It consumes only 93 strict source-local Elliptic attributes. Each fold fits
normalization and the expert on permitted past known labels; unknown labels remain context and
are never coerced to licit.

The temporal expert, \(E_t\), reuses the MDA-B temporal transaction core with a 32-wide native
projection and causal predecessor context. It consumes sparse, label-free graph views constructed
only from edges whose source is not later than their destination. The motif, relation, and RARE
channels are disabled. Neural execution is FP32 CUDA; the feature expert and graph construction
remain CPU workloads.

## Cross-fitting and rolling evaluation

The immutable forward sequence is:

| Expert train | OOF/future prediction |
|---|---|
| steps 1–11 | 12–17 (gate bootstrap) |
| steps 1–17 | 18–23 |
| steps 1–23 | 24–29 |
| steps 1–29 | 30–35 |
| steps 1–35 | 36–41 |

Feature and temporal logits used to fit a gate are always produced by experts trained on earlier
steps. For each outer fold, the gate is refit from all earlier OOF blocks according to the same
predeclared algorithm. Steps 42–49 are never loaded.

## Reliability vector

For transaction \(i\), the 12-field online-safe reliability vector contains feature/temporal
probabilities, both Bernoulli entropies, absolute probability disagreement, bounded logit
difference, three causal graph-support fields, train-referenced feature drift, train-referenced
structural drift, and normalized native time. Drift references and reliability standardization
are fit on permitted training evidence only. Labels, future degree, future motif, future
prevalence, and event names are absent.

## Bounded residual equation

Let \(s_f\) and \(s_t\) be the feature and temporal logits. A 113-parameter gate (12 inputs,
8 hidden GELU units, one sigmoid output) computes graph correction utility:

\[
g_i = \sigma(G(r_i)), \qquad 0 \leq g_i \leq 1.
\]

The bounded correction and final score are:

\[
\Delta_i = \tau\tanh(s_{t,i}-s_{f,i}),
\]

\[
s_{\mathrm{guard},i}=s_{f,i}+g_i\Delta_i,
\qquad p_{\mathrm{guard},i}=\sigma(s_{\mathrm{guard},i}).
\]

If graph evidence is unavailable, \(g_i=0\) and the final logit equals the feature logit exactly.
The selected development candidate uses \(\tau=1\), no-harm weight 2, correction weight 0.01,
and seed 42.

## No-harm objective

For each cross-fitted training example:

\[
L_g = \operatorname{BCE}(y,s_{\mathrm{guard}}), \qquad
L_f = \operatorname{BCE}(y,s_f),
\]

\[
L_{\mathrm{noharm}} = \operatorname{mean}\left[\max(0,L_g-L_f-m)\right],
\]

\[
L = \operatorname{mean}(L_g)+\lambda_hL_{\mathrm{noharm}}
    +\lambda_c\operatorname{mean}(|g\Delta|).
\]

The margin \(m\) is zero. This is a conservative training pressure, not a mathematical guarantee
that every held-out example or fold cannot be harmed.

## Graph falsification

The same temporal and gate configurations run on real causal edges, no edges, and a deterministic
direction/time-safe destination shuffle. Shuffling preserves edge count, node features, labels,
split membership, and causal cutoff. `GRAPH_UTILITY_DELTA` is descriptive PR-AUC(real) minus
PR-AUC(no-edge); it does not replace PR-AUC.

## Literature boundary

Residual connections, sigmoid gates, mixtures of experts, stacking, temporal encoders, OOD
scores, feature preservation, and message passing are standard. FG-EGCN already applies temporal
graph encoding, a residual feature branch, and node-wise adaptive fusion on Elliptic. CETRA-GUARD
does not claim those mechanisms as novel. The only candidate boundary is their combined use with
an external cross-fitted tree anchor, exact feature fallback, bounded logit correction, causal
reliability, a feature no-harm loss, and graph falsification. That combination remains
`PENDING_VERIFICATION`, not a novelty claim.

## Known limitations

MDA-C was designed after MDA-B results were inspected, has no pristine new Elliptic test, uses one
canonical seed, and performs no significance test, probability calibration, transfer, or
explanation benchmark. The learned gate is a utility control, not a fraud probability or an
explanation. Development evidence ultimately did not show that real topology reliably beats its
controls or that GUARD exceeds the feature expert.
