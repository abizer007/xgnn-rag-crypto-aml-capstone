# Phase 25D Extended-Training Comparison

## Phase 25C versus overnight

| Loss | Seed | Phase 25C AP | Extended AP | Difference | Best epoch old/new | Stop epoch old/new | Prefix max AP delta |
|---|---:|---:|---:|---:|---|---|---:|
| bce | 13 | 0.729941 | 0.833147 | 0.103206 | 199/447 | 200/487 | 0.0000000000 |
| inverse_frequency_bce | 13 | 0.655666 | 0.697014 | 0.041348 | 137/315 | 157/355 | 0.0000000000 |
| inverse_frequency_bce | 29 | 0.690450 | 0.716833 | 0.026384 | 188/320 | 200/360 | 0.0000000000 |
| inverse_frequency_bce | 42 | 0.709657 | 0.796152 | 0.086494 | 200/497 | 200/537 | 0.0000000000 |
| inverse_frequency_bce | 71 | 0.641203 | 0.641203 | 0.000000 | 194/194 | 200/234 | 0.0000000000 |
| inverse_frequency_bce | 101 | 0.641703 | 0.708559 | 0.066855 | 189/353 | 200/393 | 0.0000000000 |

## Comparability

Dataset, split, feature representation, architecture, loss, seed, optimizer family, and validation metric match within each registered pair. Maximum epochs changed from 200 to 1,000 and early-stopping patience from 20 to 40. These are fresh deterministic restarts, not exact checkpoint continuations; the unchanged overlapping trajectories support attribution to the extended stopping protocol but do not turn them into resumed optimizer states.

## Five-seed inverse-frequency result

Mean AP changed from 0.667736 (SD 0.030825) to 0.711952 (SD 0.055573), a mean change of 0.044216. Longer training improved mean ranking but increased rather than reduced seed sensitivity.

## CETRA-MoTIF and CETRA-RARE

Extended full-model evidence strengthens the claim that the 200-epoch/stopping policy constrained some full CETRA-MoTIF seeds. It does not re-evaluate motif, relation, temporal-only, or auxiliary-loss ablations because none of those extended arms completed. The Phase 25C motif and temporal/context conclusions therefore remain historical, while relation and auxiliary-loss effects remain seed-sensitive.

CETRA-RARE extended conclusion: `INCONCLUSIVE_DUE_TO_NO_MATCHED_EXTENDED_CETRA_RARE_RUNS`. Zero extended CETRA-RARE runs completed, so historical CETRA-RARE scores are not mixed with extended baselines as a new matched experiment. Descriptively, the extended inverse-frequency mean narrows the historical advantage, and one seed overtakes the historical RARE score; this is important but not a matched extended comparison.

## Limitations

- All Phase 25D model results are exploratory development/validation evidence.
- No locked Elliptic test indices or AMLSim test labels are loaded.
- One temporal split and synthetic AMLSim data do not establish real-world generalization.
- Validation-selected checkpoints and thresholds are not independent test confirmation.
