# Phase 25E Calibration and Subgraph Operational Validity

Status: `PASS_WITH_OPERATIONAL_LIMITATIONS`. Five checksum-verified late-validation artifacts each
contain 79,203 rows and 125 positives (prevalence 0.001578). Mean calibrated Brier is
0.000564; a non-discriminating constant-prevalence
reference is 0.001576 and also has zero ECE on this same
population by construction. Its AP equals prevalence and ROC-AUC is 0.5. Low aggregate
ECE alone therefore cannot establish positive-class probability reliability.

The isotonic outputs contain only [20, 25, 38, 20, 22] unique values by
seed, versus tens of thousands of raw scores. Report tie support, ranking, alert-budget
precision/recall, minority support, and class-conditional scores with ECE. New extended
checkpoints require new, separately validated calibrators.

The subgraph task remains `SYNTHETIC_TASK_WITH_LABEL_SEMANTIC_COUPLING_AND_CONSTRUCTION_SHORTCUT_RISK`. Simple accessible-tensor and
size/time baselines approach or reach AP 1.0. Transaction overlap is zero, but account
overlap is 199; entity-disjoint
generalization is not claimed. No direct label field entered the tensor, yet construction
and label semantics make near-perfect AP unsuitable as real-world laundering evidence.
