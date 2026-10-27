# Phase 25E Explainability Evidence

Status: `PASS_BOUNDED_MODEL_SENSITIVITY`. The frozen 20 real-edge GraphSAGE validation cases
independently recompute to deletion fidelity 0.074902, random
same-size fidelity 0.060955, and advantage
0.013947. Insertion fidelity is
0.095445; perturbation and cross-seed top-k Jaccard are
0.900000 and 0.854762.
Maximum aggregate recomputation delta is 6.94e-18.

The deletion advantage has sample SD 0.060582, median
0.000000, range [0.000000, 0.271229], and is positive in
only 2/20 cases (zero in 18/20). Tiny
contexts make same-size randomized deletion identical in most cases. This mean advantage
is therefore not case-stable superiority evidence. Cases may share graph context and were
selected by confusion cohort, so no independent-sample inference is made.

Occlusion measures checkpoint-bound model sensitivity, not causal laundering behavior.
Anonymous Elliptic features prevent semantic feature attribution.
