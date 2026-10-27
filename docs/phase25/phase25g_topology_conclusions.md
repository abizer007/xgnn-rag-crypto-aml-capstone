# Phase 25G topology conclusions

## Development evidence only

All numeric conclusions below are from validation steps 35-41. They are not final-assessment evidence. The locked steps 42-49 partition was not opened in Phase 25G.

| Family | Validation AP mean | Sample SD | Interpretation |
|---|---:|---:|---|
| Histogram gradient boosting | 0.924415 | not applicable | Strongest deterministic feature baseline. |
| GCN, no edge | 0.909782 | 0.002633 | Inter-node messages removed; architecture self transform remains. |
| Feature-only MLP | 0.909190 | 0.001874 | Matched neural feature comparator. |
| GraphSAGE, no edge | 0.908956 | 0.003317 | Inter-node messages removed; explicit root transform remains. |
| GraphSAGE, real edge | 0.834790 | 0.016811 | Below its no-edge control. |
| GCN, real edge | 0.709006 | 0.023931 | Below its no-edge control, above shuffled. |
| GCN, shuffled edge | 0.560324 | 0.016117 | Degree/time-controlled false topology. |

| Matched-seed contrast | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean | Sample SD |
|---|---:|---:|---:|---:|---:|---:|---:|
| GCN real - no edge | -0.227 | -0.194 | -0.213 | -0.210 | -0.160 | -0.201 | 0.026 |
| GCN real - shuffled | +0.142 | +0.140 | +0.144 | +0.149 | +0.167 | +0.149 | 0.011 |
| GraphSAGE real - no edge | -0.064 | -0.092 | -0.086 | -0.081 | -0.049 | -0.074 | 0.018 |
| GraphSAGE real - feature MLP | -0.063 | -0.092 | -0.088 | -0.074 | -0.055 | -0.074 | 0.016 |

The per-seed values are rounded display values from the registered machine evidence. The five seeds share one graph and one split. They describe optimization variability, not independent graph-level replication.

## Findings

1. Genuine edge identity carries non-random information. Real-edge GCN exceeds degree-and-time-controlled shuffled GCN in every seed, with mean paired AP difference +0.148682.
2. The evaluated message passing is net harmful relative to node-local controls. Real-edge GCN trails no-edge GCN by -0.200776 mean AP, and real-edge GraphSAGE trails no-edge GraphSAGE by -0.074166.
3. The strongest registered comparator is the deterministic HGB feature baseline at validation AP 0.924415.
4. These results support neither “graphs contain no signal” nor “GNNs improve AML ranking.” They show informative topology combined with aggregation operators that lose more ranking utility than they gain under this representation and training regime.

## Intervention limitations

The shuffled GCN preserves exact directed in-degree, out-degree, and destination-time strata and has no temporal-order violations. It creates 42-56 artificial self-edges across registered runs. Real-minus-shuffled therefore isolates edge identity more carefully than a naive shuffle, but not every structural property.

No-edge controls are literal only with respect to inter-node edges. GCN retains its architectural self transformation and GraphSAGE retains its explicit root transform. “No edge” must not be described as removal of every graph-architecture inductive bias.

Ten GraphSAGE audit records contain explanatory wording copied from the GCN self-loop audit. The underlying records separately identify `explicit_root_transform=true`; the issue is metadata description, not checkpoint computation.

## Frozen hypothesis disposition

- H1, GCN real versus no edge: development evidence shows a negative matched effect; final assessment `NOT_EXECUTED`.
- H2, GCN real versus shuffled: development evidence shows a positive matched effect; final assessment `NOT_EXECUTED`.
- H3, GraphSAGE real versus no edge: development evidence shows a negative matched effect; final assessment `NOT_EXECUTED`.
- H4, final-step temporal variation: `NOT_EXECUTED` and unanswered.

## Scope of conclusion

The conclusion applies to this Elliptic transaction-node task, strict 93-feature view, chronological split, frozen operators, and registered training policy. It does not establish superiority or inferiority for every GNN, blockchain, graph task, or AML operating environment.
