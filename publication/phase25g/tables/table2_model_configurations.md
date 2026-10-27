# Model configurations

| Family | Graph condition | Repetitions | Hidden width | Layers | Dropout | Selection |
|---|---|---:|---:|---:|---:|---|
| Histogram gradient boosting | none | one deterministic fit | not applicable | not applicable | not applicable | validation AP; fixed 0.5 threshold |
| Feature-only MLP | none | 5 matched seeds | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |
| GCN | real / literal no-edge / shuffled | 5 matched seeds per arm | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |
| GraphSAGE | real / literal no-edge | 5 matched seeds per arm | 64 | 2 | 0.2 | validation AP; validation-selected F1 threshold |

All neural arms use weighted BCE, AdamW, learning rate 0.003, weight decay 0.0001, maximum 200 epochs, minimum diagnostic budget 100 epochs, patience 20, gradient clipping at 5.0, and no AMP. The GCN and Phase 25C families differ in tensor-scope implementation; see the independent review.
