# Phase 25H corrected strict-scope GCN benchmark

## Completed matrix

All fifteen prescribed development runs completed on the NVIDIA GeForce RTX 4050 Laptop GPU. Each used the registered 93-feature view, 64 hidden units, two GCN layers, dropout 0.2, AdamW, learning rate 0.003, weight decay 0.0001, weighted BCE, gradient clipping at 5.0, maximum 200 epochs, minimum 100 diagnostic epochs, patience 20, and no AMP. No topology received a larger optimization budget.

| Topology | Seed | Best epoch | Stopped epoch | Validation AP | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Real | 13 | 121 | 141 | 0.679151 | 0.932479 |
| Real | 29 | 88 | 108 | 0.703149 | 0.936886 |
| Real | 42 | 102 | 122 | 0.691112 | 0.937002 |
| Real | 71 | 103 | 123 | 0.679627 | 0.936820 |
| Real | 101 | 141 | 161 | 0.726394 | 0.940759 |
| Literal no-edge | 13 | 95 | 115 | 0.909663 | 0.970821 |
| Literal no-edge | 29 | 87 | 107 | 0.907255 | 0.968306 |
| Literal no-edge | 42 | 72 | 100 | 0.909185 | 0.971402 |
| Literal no-edge | 71 | 110 | 130 | 0.910801 | 0.970629 |
| Literal no-edge | 101 | 74 | 100 | 0.906025 | 0.969546 |
| Shuffled | 13 | 165 | 185 | 0.544528 | 0.861547 |
| Shuffled | 29 | 132 | 152 | 0.584707 | 0.861871 |
| Shuffled | 42 | 142 | 162 | 0.557935 | 0.854826 |
| Shuffled | 71 | 116 | 136 | 0.562318 | 0.865996 |
| Shuffled | 101 | 114 | 134 | 0.575404 | 0.854992 |

## Aggregate and matched effects

| Topology | AP mean | AP sample SD | ROC-AUC mean |
|---|---:|---:|---:|
| Literal no-edge | 0.908586 | 0.001921 | 0.970141 |
| Real | 0.695887 | 0.019689 | 0.936790 |
| Shuffled | 0.564978 | 0.015595 | 0.859847 |

| Matched contrast | Per-seed AP differences for 13, 29, 42, 71, 101 | Mean | Sample SD |
|---|---|---:|---:|
| Real − no-edge | −0.230512, −0.204106, −0.218074, −0.231173, −0.179631 | −0.212699 | 0.021534 |
| Real − shuffled | +0.134624, +0.118442, +0.133177, +0.117309, +0.150989 | +0.130908 | 0.013807 |

The five seeds share one graph and one split. The standard deviations are descriptive optimization variability, not independent-dataset uncertainty.

## Historical comparison

| Topology | Historical Phase 25B AP mean | Strict Phase 25H AP mean | Change |
|---|---:|---:|---:|
| Real | 0.709006 | 0.695887 | −0.013119 |
| Literal no-edge | 0.909782 | 0.908586 | −0.001196 |
| Shuffled | 0.560324 | 0.564978 | +0.004654 |

The qualitative ranking and both matched-effect directions are preserved. Strict scoping modestly lowers real-edge AP, leaves no-edge AP nearly unchanged, and modestly raises shuffled AP. The real-minus-no-edge disadvantage becomes more negative; the real-minus-shuffled advantage remains positive but smaller.

## Topology limitation preserved

The registered shuffle is deliberately unchanged so Phase 25H remains comparable with the historical intervention. It preserves exact directed in-degree, out-degree, and destination-time strata, but it creates artificial self-edges. The strict development graphs contain 37, 47, 26, 45, and 33 artificial self-edges for seeds 13, 29, 42, 71, and 101. They are not silently removed, and Phase 25H does not claim a self-edge-free intervention.

## Scope

These are permitted development experiments on steps 1–41. They do not access or confirm performance on locked steps 42–49.

