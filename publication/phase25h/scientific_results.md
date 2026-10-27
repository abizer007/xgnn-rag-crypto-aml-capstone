# Verified Phase 25H scientific results

All values below are reconstructed from the independently verified committed predictions. The assessment is retrospective with historical exposure, not pristine prospective confirmation.

## Pooled ranking results

| Model family | Development AP | Assessment AP | Delta assessment - development | Assessment SD |
|---|---:|---:|---:|---:|
| Histogram gradient boosting | 0.924415 | 0.536940 | -0.387475 | — |
| Feature-only MLP | 0.909190 | 0.512858 | -0.396332 | 0.009218 |
| GCN — no edge | 0.909782 | 0.502709 | -0.407073 | 0.010444 |
| GCN — real edge | 0.709006 | 0.372351 | -0.336655 | 0.023691 |
| GCN — shuffled edge | 0.560324 | 0.158399 | -0.401926 | 0.021264 |
| GraphSAGE — no edge | 0.908956 | 0.489940 | -0.419017 | 0.006914 |
| GraphSAGE — real edge | 0.834790 | 0.504007 | -0.330783 | 0.009276 |

Every family loses at least 0.331 AP between development validation and assessment. The deterministic HGB remains strongest over the pooled assessment period (0.536940), followed by the feature MLP (0.512858), real-edge GraphSAGE (0.504007), no-edge GCN (0.502709), no-edge GraphSAGE (0.489940), real-edge GCN (0.372351), and shuffled-edge GCN (0.158399). This is severe degradation, but prevalence, covariate change, label process, and other temporal differences prevent attributing the entire loss to one mechanism.

## Principal findings

1. **GCN message passing remains net harmful:** real-edge GCN trails no-edge GCN by 0.130358 AP on average, with a negative difference in all five seeds.
2. **Real GCN topology remains better than the registered shuffled topology:** the mean benefit is 0.213953 AP and is positive in all five seeds.
3. **GraphSAGE reverses direction:** real-edge GraphSAGE exceeds no-edge GraphSAGE by 0.014068 AP in all five seeds, reversing the -0.074166 development effect. The advantage is modest and does not establish a general temporal mechanism.
4. **Feature models remain competitive:** HGB ranks first in pooled AP; the MLP exceeds real-edge GraphSAGE by 0.008850 AP in the registered matched-seed comparison and exceeds real-edge GCN by 0.140507 AP descriptively.
5. **Rankings vary by time:** real-edge GCN ranks first at step 43, while real-edge GraphSAGE ranks first at steps 48 and 49. These rankings coexist with prevalence from 0.281% to 11.765% and sharply varying positive support.

## Scope of inference

The seed summaries describe optimization variability on one graph and one immutable split. They are not confidence intervals over independent transaction graphs. No new architecture was evaluated and no frozen model, threshold, or protocol element was altered.
