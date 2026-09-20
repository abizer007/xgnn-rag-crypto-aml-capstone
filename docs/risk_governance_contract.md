# Risk governance contract — Phase 11 v1

The versioned case schema is `src/cetra_aml/schemas/phase11_case.schema.json`.
Layer 1 `base_score` is immutable. Layer 2 `calibrated_probability` is a frozen
task-specific map. Layer 3 is the separate alert, abstention, rank, tier and escalation decision.
Probabilities from Ethereum account targets and Elliptic2 component targets are not interchangeable.

Calibration selection uses mean five-fold held-out Brier, then log loss, equal-width ECE,
joint logistic calibration slope/intercept quality, then identity/Platt/isotonic simplicity.
Brier is mean((p-y)^2), not a ranking metric. Platt uses logit(clip(p,1e-12,1-1e-12)),
logistic C=1e6, max_iter=1000 and tolerance 1e-10; isotonic uses clipped interpolation.
Raw logits are not consistently available across models, so the same recorded probability-logit
transformation is used. These are STANDARD_CALIBRATION methods, with no novelty claim.
All three full-validation mappings were frozen before their preregistered test comparison.
Calibration slope/intercept are descriptive joint logistic diagnostics with C=1e6;
their fitting on assessment labels never changes any prediction or policy.

Reliability uses equal-width and quantile bins, 5/10/15 bins with 10 primary.
Quantile duplicate edges collapse; empty bins carry null means and intervals, never fabricated rates.
95% Wilson intervals describe bin event-rate uncertainty, not individual risk credible intervals.
FINAL PERFORMANCE BOOTSTRAP CONFIDENCE INTERVALS REMAIN PHASE 21.

Confidence=max(p,1-p); normalized entropy=-(p log p+(1-p) log(1-p))/log(2),
with epsilon clipping at endpoints. Neither is epistemic uncertainty.
Abstain when confidence<c, with c from the lower validation confidence quantile for target coverage.
Targets are not guaranteed under distribution shift. Precision/recall/F1 among retained cases
use retained denominators; overall_positive_capture divides retained TP by all original positives.
Abstention routes to MANUAL_REVIEW, never disappears and never means legitimate.

Alert thresholds are inclusive validation order statistics at ceil(budget*N).
Ties may exceed capacity; frozen thresholds may produce a different test alert fraction.
Capacity-by-rank uses deterministic descending calibrated scores, then lexicographic hashes;
top-K is assessment-only descriptive ranking and does not set a deployed threshold.
Precision=TP/alerts; recall=TP/all positives; reviews_per_tp=alerts/TP (null at TP=0).
recall_per_100_alerts=100*recall/alerts. Capture lift at nominal budget=recall/budget.
Actual-alert lift=recall/actual alert fraction avoids understating burden when capacity overruns.
Random expected TP=review fraction*total positives. No monetary costs are assumed.

LOW/MEDIUM/HIGH_CAPACITY use 1/5/10% budgets; combined policies use the 90% validation
coverage threshold. Alert+confident gives TIER_A_PRIORITY_REVIEW; alert+abstain gives
TIER_B_REVIEW; nonalert+abstain gives TIER_C_LOW_CONFIDENCE_REVIEW; otherwise
TIER_D_DEPRIORITIZED. Combined workload is the union of alerts and abstentions.
No tier auto-clears a case. These are experimental scenarios, not staffing recommendations.

P066 deterministically escalates alert or abstained cases; reasons are HIGH_RISK,
LOW_CONFIDENCE and ABSTENTION. The future route is INVESTIGATOR_OR_GROUNDED_LLM.
No LLM, retrieval index, legal conclusion or query generator executes. Later reviewers cannot
alter the frozen score. Phase 12 may consume the schema as a case input contract.
Ethereum links tracked Phase 9A explanation IDs through checksum-verified source ID ordering;
no SHAP recomputation. Cases outside that tracked subset explicitly lack a reference.
Elliptic2 explanation status remains UNAVAILABLE_SEMANTICS_LIMITED.

Every policy carries model/calibrator fingerprints, thresholds, scenario, version and config checksum.
The complete private case arrays remain ignored; tracked records contain only hashed identifiers.
The recovered historical preprocessing is float64 with exact original checksums; the older float32
prepared artifact is CHECKSUM_MISMATCH_NOT_USED_FOR_MDA_D and is preserved for its original purpose.
