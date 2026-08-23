# CETRA-AML Feature Explanation Contract

## Scope

The Phase 9A explainee is the exact frozen MDA-D `HistGradientBoostingClassifier` for an Ethereum account row. An explanation describes how that model used the 34 transformed source fields. It is not a causal account of behavior, an AML case conclusion, or a legal determination.

## Reference and output space

Canonical TreeSHAP uses `feature_perturbation="interventional"`, `model_output="probability"`, and a deterministic label-agnostic sample of 512 training accounts. Validation and test accounts cannot enter the reference background. The explanation is defined relative to that background; changing the reference population changes its meaning.

For an account representation (x), the contract is:

\[
P_{HGB}(y=1\mid x) = E_{B}[P_{HGB}(y=1\mid X)] + \sum_{j=1}^{34}\phi_j(x),
\]

where (B) is the frozen training-only background. The base value, contributions, reconstruction and final probability are all in probability space. A SHAP value is not described as a causal percentage-point intervention on real-world illicit behavior.

Tree-path-dependent SHAP is a secondary raw-decision-score sensitivity view. Its magnitudes are never compared directly with probability-space magnitudes.

## Feature values and provenance

Every explanation resolves the dataset, split, target contract, frozen model, preprocessing, feature order, SHAP version, explainer configuration and background fingerprints. The feature registry preserves original source names. Where source documentation is inadequate, semantics remain `SEMANTICS_UNVERIFIED`.

The source raw value, transformed model input and SHAP value are separate fields. Missing is distinct from zero; an imputed model input is never displayed as an observed source value. Percentiles use finite training values only, use a mid-rank rule for ties, and report `OUTSIDE_TRAIN_RANGE` when applicable.

## Direction and language

Allowed machine-readable directions are:

- `RISK_INCREASING_MODEL_EVIDENCE`
- `RISK_DECREASING_MODEL_EVIDENCE`
- `NEUTRAL_OR_SMALL_CONTRIBUTION`

Allowed wording: “Feature X increased the model score relative to the training reference population.”

Prohibited wording includes “caused illicit behavior,” “proved laundering,” “criminal account,” “legal violation,” and any claim that exact additive reconstruction establishes human interpretability or trustworthiness.

## Privacy

Tracked artifacts contain stable salted hashes, not raw Ethereum addresses. Feature-level records contain only the source values needed to explain the model. The local complete attribution matrix and JSONL are ignored artifacts with checksum-tracked manifests; even those generated Phase 9A records use hashed targets.

## Downstream boundary

The serializer is suitable input for a future RAG query contract, but Phase 9A does not build retrieval, call an LLM, generate an investigation report, calibrate probabilities, or implement a dashboard. Investigator-facing use requires later calibration, human evaluation, access control and policy review.
