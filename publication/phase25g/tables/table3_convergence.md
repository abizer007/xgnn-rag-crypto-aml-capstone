# Convergence summary

| Family | Runs | Best epoch range | Stopping epoch range | Best at epoch 200 |
|---|---:|---:|---:|---:|
| Feature-only MLP | 5 | 80-147 | 100-167 | 0 |
| GCN — no edges | 5 | 79-124 | 100-144 | 0 |
| GCN — real edges | 5 | 90-171 | 110-191 | 0 |
| GCN — shuffled edges | 5 | 109-138 | 129-158 | 0 |
| GraphSAGE — no edges | 5 | 63-152 | 100-172 | 0 |
| GraphSAGE — real edges | 5 | 106-134 | 126-154 | 0 |

These traces document stopping behavior; they do not prove that every family reached its best attainable solution.
