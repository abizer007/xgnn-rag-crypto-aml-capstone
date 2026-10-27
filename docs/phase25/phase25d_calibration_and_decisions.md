# Phase 25D Calibration and Operational Decisions

Five CETRA-RARE seed predictions were recomputed exactly, then split chronologically: validation timestamps <= 157 (120334 rows, 153 positives) and validation timestamps > 157 (79203 rows, 125 positives). The locked test partition was not used.

Identity, Platt, isotonic, and temperature mappings were selected per seed by five-fold internal Brier score on the early fit population, refit on that population, and evaluated only on the later population. F1/F2 thresholds were also selected on the fit population. Original and calibrated predictions are stored separately.

Mean late-validation ECE changed from 0.363617 to 0.000180; mean Brier changed from 0.178044 to 0.000564. Selected methods: {'isotonic': 5}.

Every seed record includes fixed 0.5, fit-selected F1, fit-selected F2, precision/recall at 25/100/500 alerts, ECE, Brier, AP, and ROC-AUC for raw and calibrated late-validation scores.

Operational conclusion: `RANKING_SUPPORTS_ALERT_PRIORITIZATION_BUT_RAW_PROBABILITIES_ARE_NOT_OPERATIONALLY_RELIABLE; USE_ONLY_FROZEN_CALIBRATED_AND_CAPACITY_POLICIES_WITH_HUMAN_REVIEW`. Ranking effectiveness and probability reliability remain separate claims; all policies require human review and independent prospective validation.
