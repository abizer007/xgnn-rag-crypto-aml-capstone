# Matched topology effects on development validation

| Contrast (left minus right) | Seed 13 | Seed 29 | Seed 42 | Seed 71 | Seed 101 | Mean | Sample SD |
|---|---:|---:|---:|---:|---:|---:|---:|
| GCN real - no-edge | -0.227 | -0.194 | -0.213 | -0.210 | -0.160 | -0.201 | 0.026 |
| GCN real - shuffled | 0.142 | 0.140 | 0.144 | 0.149 | 0.167 | 0.149 | 0.011 |
| GraphSAGE real - no-edge | -0.064 | -0.092 | -0.086 | -0.081 | -0.049 | -0.074 | 0.018 |
| GraphSAGE real - feature MLP | -0.063 | -0.092 | -0.088 | -0.074 | -0.055 | -0.074 | 0.016 |

The five seeds share one graph and split. These are descriptive matched-seed effects, not independent dataset-level inference.
