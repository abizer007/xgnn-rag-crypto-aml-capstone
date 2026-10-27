# Phase 25B Graph-Value Study

## Answer

Meaningful real connectivity beats degree-preserving randomized connectivity, but it does not beat
literal no-inter-node-message operation. The claim that real GCN neighbor aggregation adds
predictive value over the same root/self-transform architecture is therefore `NOT_SUPPORTED` for
this Elliptic split, source-local feature view, GCN, loss, and validation protocol. This is not a
claim that graphs are universally useless.

## Literal topology contracts

- `real`: 234,355 approved directed causal transaction edges.
- `no_edge`: an empty `[2, 0]` transaction-edge tensor. `SparseGCNLayer` subsequently adds one
  architecture self-loop per node; no inter-node message remains.
- `shuffled`: destinations permuted label-free within destination-time strata. Edge count, endpoint
  universe, exact in-degrees, exact out-degrees, and temporal visibility are preserved. Self-loops or
  duplicate pairings may arise and are recorded; meaningful source-destination relationships are
  disrupted.

All arms share feature fingerprint
`55ff981e010f3270e6ada2a498b080b1cf462cb8178850bf9a406b2860d68dc0` and split fingerprint
`e74501dfbe7974182a75b2e717757b0b8260500854d60f86ca7b9bbd19610b04`.

## Aggregate validation results

| Topology | AP mean ± sample SD | ROC-AUC mean ± sample SD | Mean seconds | Mean GPU utilization |
|---|---:|---:|---:|---:|
| Real | 0.709006 ± 0.023931 | 0.937996 ± 0.002607 | 15.737 | 66.2% |
| No edge | 0.909782 ± 0.002633 | 0.970526 ± 0.001718 | 8.521 | 73.1% |
| Shuffled | 0.560324 ± 0.016117 | 0.858399 ± 0.005766 | 12.864 | 77.5% |

`real - no_edge`: mean -0.200776, sample SD 0.025825, paired seed-bootstrap 95% interval [-0.217974, -0.179717].

`real - shuffled`: mean 0.148682, sample SD 0.010794, paired seed-bootstrap 95% interval [0.141907, 0.158095].

## Per-run evidence

| Loss | Topology | Seed | AP | ROC-AUC | Best/stop epoch | Seconds | GPU mean/p95 | Selected F1/F2 | Fixed-0.5 F1/F2 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| weighted_bce | no_edge | 13 | 0.910086 | 0.970851 | 81/101 | 7.482 | 72.9/82.3 | 0.8805/0.8351 | 0.5552/0.7313 |
| weighted_bce | no_edge | 29 | 0.907497 | 0.968221 | 79/100 | 7.502 | 71.3/80.7 | 0.8715/0.8262 | 0.5726/0.7426 |
| weighted_bce | no_edge | 42 | 0.912754 | 0.973013 | 124/144 | 10.690 | 71.1/81.1 | 0.8788/0.8297 | 0.5572/0.7354 |
| weighted_bce | no_edge | 71 | 0.911845 | 0.970459 | 96/116 | 8.554 | 75.5/81.0 | 0.8795/0.8338 | 0.5570/0.7320 |
| weighted_bce | no_edge | 101 | 0.906728 | 0.970086 | 92/112 | 8.375 | 74.6/87.5 | 0.8769/0.8338 | 0.5744/0.7386 |
| weighted_bce | real | 13 | 0.682673 | 0.937794 | 105/125 | 17.561 | 53.5/92.8 | 0.6687/0.6594 | 0.4495/0.6427 |
| weighted_bce | real | 29 | 0.713100 | 0.937908 | 104/124 | 18.866 | 49.7/82.7 | 0.6804/0.6676 | 0.4714/0.6554 |
| weighted_bce | real | 42 | 0.700177 | 0.938989 | 90/110 | 10.269 | 70.9/81.0 | 0.6831/0.7031 | 0.4547/0.6469 |
| weighted_bce | real | 71 | 0.701957 | 0.934046 | 150/170 | 15.408 | 77.7/83.0 | 0.6397/0.5981 | 0.4890/0.6631 |
| weighted_bce | real | 101 | 0.747124 | 0.941244 | 171/191 | 16.581 | 78.9/88.0 | 0.7054/0.6972 | 0.4673/0.6503 |
| weighted_bce | shuffled | 13 | 0.540233 | 0.856297 | 138/158 | 14.760 | 76.9/83.0 | 0.5422/0.5449 | 0.3143/0.5058 |
| weighted_bce | shuffled | 29 | 0.573006 | 0.861682 | 136/156 | 14.004 | 77.9/83.0 | 0.5728/0.5390 | 0.3453/0.5300 |
| weighted_bce | shuffled | 42 | 0.555709 | 0.849306 | 127/147 | 12.939 | 77.7/84.0 | 0.5358/0.4989 | 0.3608/0.5340 |
| weighted_bce | shuffled | 71 | 0.552536 | 0.863730 | 109/129 | 11.318 | 76.7/83.0 | 0.5361/0.5415 | 0.3372/0.5262 |
| weighted_bce | shuffled | 101 | 0.580138 | 0.860983 | 110/130 | 11.298 | 78.3/84.0 | 0.5578/0.5172 | 0.3433/0.5263 |

## Feature-view audit

The model input contains 93 train-standardized source-local Elliptic fields. The separately prepared
72 source aggregate fields are not model inputs in this study. Learned inter-node message passing is
therefore the controlled variable. Nevertheless, most source-local fields are anonymous and their
semantics remain unavailable; the study does not assert that they contain no indirect structural
signal. Preprocessing uses training statistics only. Unknown labels remain context and never become
benign supervision.

## Interpretation limits

The no-edge arm is a learned multilayer self-loop/root transformation rather than a feature-identity
baseline. The shuffled arm preserves degrees but can create duplicate edges and artificial
self-pairings. Results are validation-only, tied to one temporal split and one architecture, and do
not establish universal graph irrelevance or held-out generalization.
