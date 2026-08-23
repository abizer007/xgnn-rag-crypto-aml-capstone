# CETRA-RARE architecture

## Status and scope

CETRA-RARE means **Rare-Event Adaptive Reweighting and Ranking Enhancement**. It is a candidate in-house Phase 8 objective for CETRA-MoTIF, not a validated global novelty or superiority claim. The implementation changes transaction optimization; it does not redesign the frozen Phase 7 causal encoder, its 6,826 parameters, its feature views, or its auxiliary-loss coefficients.

The canonical backbone fingerprint is `a4adeffb59ccca626b8c626256e504e2d36ded822868b312d3786239df875ea9`. Both transaction splits use their split-matched frozen Phase 7 checkpoint as initialization. The primary setting is the temporal split, the decision threshold remains 0.5, and model selection is validation only.

## Standard baseline objectives

For a transaction logit (s_i), probability (p_i=\sigma(s_i)), and binary label (y_i\), Phase 8 exposes distinct strategies rather than an opaque combined pipeline.

Weighted BCE uses training-derived class weights:

\[
L_{WBCE}=-\frac{1}{N}\sum_i w_{y_i}\left[y_i\log p_i+(1-y_i)\log(1-p_i)\right].
\]

The interpretable multiplier baseline sets the raw negative weight to 1 and the positive weight to a frozen validation-selected multiplier. Inverse-frequency weights use (1/n_c\). Effective-number weights use

\[
\tilde w_c=\frac{1-\beta}{1-\beta^{n_c}},
\qquad
w_c=\frac{\tilde w_c}{N^{-1}\sum_j n_j\tilde w_j}.
\]

Thus the average example weight is one. Counts (n_c\) come from training labels only.

Ordinary focal BCE is

\[
L_F=-\alpha_t(1-p_t)^\gamma\log(p_t).
\]

The asymmetric baseline is

\[
L_{AF}=
-y\alpha_+(1-p)^{\gamma_+}\log(p)
-(1-y)\alpha_-p^{\gamma_-}\log(1-p).
\]

These weighting, focal, SMOTE, pairwise-ranking, and hard-negative concepts are established components. Their presence does not establish novelty.

## CETRA-RARE rarity and difficulty term

CETRA-RARE applies the normalized effective-number weights to the asymmetric focal terms:

\[
L_{rarity\_focal}=\frac{1}{N}\sum_i
y_i\alpha_+w_+(1-p_i)^{\gamma_+}\operatorname{softplus}(-s_i)
+(1-y_i)\alpha_-w_-p_i^{\gamma_-}\operatorname{softplus}(s_i).
\]

The logit-space `softplus` forms provide numerical stability at extreme probabilities. All rarity weights are derived from training only; validation controls a bounded parameter search but contributes no class counts.

## Structure-aware bounded hard negatives

Each training event has a structure vector assembled from causal, non-label features: history occupancy, subgraph context, motif-role values, relation context, amount scale, and endpoint activity. Source alert identifiers and memberships are not inputs.

Within a training mini-batch, features are standardized and cosine-normalized. Candidate benign events receive a combined difficulty score from their detached current logit and similarity to the positive structural centroid. A bounded number of high-scoring, structure-aware negatives is selected. A configured fraction of pairs is retained from a deterministic random sample of the remaining negatives, preventing exclusive training against current model mistakes.

The selector:

- rejects any split other than `train`;
- bounds pairs per mini-batch;
- uses a deterministic seed;
- records hard and random counts plus mean positive, hard-negative, and easy-negative logits;
- never searches validation or test examples.

## Ranking-preservation term

For aligned positive and selected negative logits, CETRA-RARE uses

\[
L_{rank}=\frac{1}{K}\sum_{k=1}^{K}
\operatorname{softplus}\left(-\frac{s_k^+-s_k^-}{\tau}\right).
\]

This stable pairwise objective falls as a positive logit exceeds its paired negative logit. It operates on logits, not thresholded predictions, and explicitly preserves rare-event ordering under bounded computation.

## Optional validation-selected separation margin

The frozen canonical configuration includes the predeclared, training-only mean-logit separation diagnostic introduced after the initial component trials:

\[
L_{sep}=\operatorname{softplus}\left(m-(\mathbb{E}[s\mid y=1]-\mathbb{E}[s\mid y=0])\right).
\]

This does not force each positive over the 0.5 probability threshold. It encourages class separation using training mini-batches. The margin (m\) and coefficient were selected from validation before any Phase 8 test access.

## Total objective and Phase 7 integration

The transaction term is

\[
L_{RARE}=L_{rarity\_focal}+\lambda_{rank}L_{rank}+\lambda_{sep}L_{sep}.
\]

For the canonical V5 backbone, only the Phase 7 transaction BCE is replaced:

\[
L = L_{RARE}
+0.5L_{sub}
+0.2L_{typ}
+0.2L_{cam}
+0.1L_{cross}.
\]

The Phase 7 auxiliary coefficients, encoder dimensions, motif definitions, causal state policy, and threshold remain fixed. The frozen CETRA-RARE configuration uses effective-number β `0.999999`, α+ `0.9`, α− `0.1`, γ+ `1`, γ− `4`, ranking weight `1`, temperature `1`, at most 256 pairs per batch, 75% hard-negative allocation, separation margin `2`, and separation coefficient `0.25`.

## Component diagnostics

Validation-only trials isolate rarity weighting, focal difficulty, ranking, rarity plus focal, rarity plus ranking, focal plus ranking, and the full objective. Three pre-freeze follow-ups tested stronger rarity, stronger ranking, and the optional separation margin. The final configuration was selected by the predeclared rule: highest fixed-threshold F1 among configurations retaining at least 90% of family-best PR-AUC, then PR-AUC. Because every development candidate had F1 zero, validation PR-AUC broke the tie.

These diagnostics are not the comprehensive Phase 22 ablation study and do not support statistical claims.

## Sampling and augmentation boundaries

SMOTE, SMOTE-Tomek, and `graph_transmote_adapted` freeze the encoder, build training embeddings, synthesize from training positives, and train only the transaction head. Provenance records namespaced synthetic IDs, parents, interpolation coefficients, seeds, feature fingerprints, and structural-context fingerprints. The adapted graph method is explicitly not claimed as an exact paper reproduction.

Causal augmentation constructs an ephemeral training view. It may mask bounded history, relation, motif, feature, transaction-context, or neighborhood entries, but it preserves the target event, label, split, timestamps, causal cutoff, and raw arrays. No future edge is created.

Schema-guided scenario synthesis separates semantic structure from numeric assignment. Only source-grounded `cycle` and `fan_in` labels are allowed. A provider supplies strict structured scenarios; deterministic code validates them and samples positive finite amounts, native-step gaps, and transaction types from the AMLSim training partition. Real provider execution was unavailable in Phase 8, so only clearly marked deterministic fixtures entered the realism diagnostic, never model training.

## Train/validation/test boundaries

1. Training data fit class weights, embeddings, neighbor searches, augmentations, numeric empirical distributions, and head or full-model parameters.
2. Validation data select bounded configurations and early-stopping checkpoints. Every development record states `test_accessed: false`.
3. Each configuration is fingerprinted and marked `TEST_READY` before test access.
4. The random and temporal canonical tests are read exactly once per frozen method.
5. Threshold optimization, calibration, abstention, and alert-budget selection are excluded; threshold 0.5 is unchanged.
6. Scarcity masks remove only training supervision. Evaluation partitions and graph context remain unchanged.

## Interpretation boundary

CETRA-RARE combines standard ideas in a particular causal CETRA-MoTIF integration: normalized rarity-aware asymmetric focal learning, deterministic graph/temporal/motif-informed mixed hard-negative mining, explicit pairwise ranking preservation, and an optional mean-logit separation term. That exact design is the candidate in-house contribution. A literature audit is still required, the canonical evidence is single-seed AMLSim evidence, and no global novelty, generalization, robustness, or statistical superiority is claimed.
