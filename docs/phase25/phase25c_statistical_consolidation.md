# Phase 25C Statistical Consolidation

## Scope

All Phase 25C comparisons are development-only. AP is primary; accuracy is not used for model
selection. Individual seeds, means, sample SDs, paired differences, paired standardized effects,
direction consistency, the most influential seed, and deterministic seed-bootstrap intervals are
stored in `evaluation_registry/phase25c/benchmark_summary.json`.

Completed matrix state: primary MoTIF `True`, secondary MoTIF
`True`, RARE `True`, Elliptic controls
`True`. Incomplete comparisons remain explicitly partial.

## Inference limits

The five seeds are repeated initializations on one fixed split, not independent datasets. AMLSim
transactions share account histories and graph context. Ordinary transaction-level bootstrap would
therefore understate dependence; it is not used. Seed-bootstrap intervals are descriptive and cannot
establish population-level generalization. Validation labels select checkpoints and thresholds, so
reported operating points are exploratory development estimates. Calibration values are uncalibrated
diagnostics, not post-hoc calibrated probabilities.

The Elliptic2 audit distinguishes recomputed MDA-F prediction evidence from MDA-E registry-only
metrics. Ethereum's 328/703 test positives (46.6572%) are explicitly not treated as a rare-event
benchmark. Test firewalls for new Phase 25C model selection remain closed.
