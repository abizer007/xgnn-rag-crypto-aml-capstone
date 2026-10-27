# Phase 25C Corrected CETRA-MoTIF Ablation

## Matrix status

Primary matrix complete: **True**. Secondary matrix complete:
**True**. All arms use identical data/split fingerprints, loss,
optimizer, epoch ceiling, early stopping, metric definitions, and registered seed policy. Removing a
channel changes information paths and capacity; this is an architecture-component ablation, not proof
that the corresponding information is intrinsically useless.

| Comparison | Matched status | Mean paired AP effect | Direction |
|---|---|---:|---|
| Full - without relation | COMPLETE_FIVE_SEED | 0.109904 | MIXED_SEED_DIRECTIONS |
| Full - without motif | COMPLETE_FIVE_SEED | 0.178404 | LEFT_HIGHER_ALL_MATCHED_SEEDS |
| Full - temporal only | COMPLETE_FIVE_SEED | 0.193780 | LEFT_HIGHER_ALL_MATCHED_SEEDS |
| Full - without auxiliary losses | COMPLETE_FIVE_SEED | 0.062249 | MIXED_SEED_DIRECTIONS |

## Paired interpretations

- Full vs without relation: mean paired AP difference 0.109904, sample SD 0.228206; descriptive seed-bootstrap 95% interval [-0.039019, 0.308525]; MIXED_SEED_DIRECTIONS.
- Full vs temporal only: mean paired AP difference 0.193780, sample SD 0.060163; descriptive seed-bootstrap 95% interval [0.142784, 0.235025]; LEFT_HIGHER_ALL_MATCHED_SEEDS.
- Full vs without motif: mean paired AP difference 0.178404, sample SD 0.093188; descriptive seed-bootstrap 95% interval [0.112417, 0.258162]; LEFT_HIGHER_ALL_MATCHED_SEEDS.
- Full vs without auxiliary losses: mean paired AP difference 0.062249, sample SD 0.137248; descriptive seed-bootstrap 95% interval [-0.007778, 0.186357]; MIXED_SEED_DIRECTIONS.

## Per-run evidence

| Variant | Loss | Seed | Transaction AP | Subgraph AP | Typology macro-F1 | Best/stop | Seconds | GPU mean/p95 | Params |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| full | inverse_frequency_bce | 13 | 0.655666 | 1.000000 | 0.898041 | 137/157 | 571.52 | 46.9/92.0 | 6,826 |
| full | inverse_frequency_bce | 29 | 0.690450 | 1.000000 | 0.898041 | 188/200 | 1059.14 | 36.7/88.0 | 6,826 |
| full | inverse_frequency_bce | 42 | 0.709657 | 1.000000 | 0.714976 | 200/200 | 843.81 | 42.5/92.0 | 6,826 |
| full | inverse_frequency_bce | 71 | 0.641203 | 0.995751 | 0.710074 | 194/200 | 1008.91 | 38.7/90.0 | 6,826 |
| full | inverse_frequency_bce | 101 | 0.641703 | 1.000000 | 0.793706 | 189/200 | 686.15 | 48.8/92.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 13 | 0.436323 | 0.854294 | 0.321839 | 5/25 | 50.67 | 40.5/89.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 29 | 0.520581 | 0.935376 | 0.390018 | 148/168 | 337.63 | 39.9/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 42 | 0.607499 | 0.698878 | 0.116359 | 115/135 | 272.49 | 39.4/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 71 | 0.422583 | 0.866055 | 0.344444 | 3/23 | 46.61 | 39.7/90.0 | 6,826 |
| temporal_only | inverse_frequency_bce | 101 | 0.382794 | 0.334981 | 0.344444 | 3/23 | 46.45 | 38.9/89.0 | 6,826 |
| without_auxiliary_losses | inverse_frequency_bce | 13 | 0.663846 | 0.860424 | 0.204375 | 192/200 | 447.58 | 42.6/91.0 | 6,826 |
| without_auxiliary_losses | inverse_frequency_bce | 29 | 0.705485 | 0.992119 | 0.541846 | 199/200 | 448.14 | 41.8/91.0 | 6,826 |
| without_auxiliary_losses | inverse_frequency_bce | 42 | 0.689265 | 0.659252 | 0.100661 | 188/200 | 449.70 | 41.9/91.0 | 6,826 |
| without_auxiliary_losses | inverse_frequency_bce | 71 | 0.633659 | 1.000000 | 0.321839 | 200/200 | 448.14 | 41.7/91.0 | 6,826 |
| without_auxiliary_losses | inverse_frequency_bce | 101 | 0.335179 | 0.304694 | 0.344444 | 49/69 | 153.85 | 43.2/91.0 | 6,826 |
| without_motif | inverse_frequency_bce | 13 | 0.536543 | 1.000000 | 0.791765 | 144/164 | 473.84 | 53.4/92.0 | 6,826 |
| without_motif | inverse_frequency_bce | 29 | 0.362234 | 1.000000 | 0.321839 | 39/59 | 168.80 | 53.9/92.0 | 6,826 |
| without_motif | inverse_frequency_bce | 42 | 0.624350 | 1.000000 | 0.760995 | 197/200 | 570.08 | 54.9/92.0 | 6,826 |
| without_motif | inverse_frequency_bce | 71 | 0.454162 | 1.000000 | 0.880808 | 45/65 | 186.28 | 55.4/92.0 | 6,826 |
| without_motif | inverse_frequency_bce | 101 | 0.469369 | 1.000000 | 0.932184 | 87/107 | 303.01 | 55.6/92.0 | 6,826 |
| without_relation | inverse_frequency_bce | 13 | 0.702681 | 1.000000 | 0.915157 | 192/200 | 583.99 | 50.1/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 29 | 0.619857 | 1.000000 | 0.754167 | 118/138 | 423.23 | 49.5/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 42 | 0.220722 | 0.987195 | 0.321839 | 1/21 | 59.56 | 50.7/91.0 | 6,826 |
| without_relation | inverse_frequency_bce | 71 | 0.727029 | 0.999444 | 0.879134 | 194/200 | 568.88 | 50.9/92.0 | 6,826 |
| without_relation | inverse_frequency_bce | 101 | 0.518871 | 1.000000 | 0.829282 | 120/140 | 396.92 | 51.2/91.0 | 6,826 |

These are validation-only repeated initializations over one synthetic dataset split. Seed-bootstrap
intervals describe variation across the five registered initializations; connected transactions are
not independent observations and no dataset-level significance claim is made. Negative and null
effects are preserved without reinterpretation.
