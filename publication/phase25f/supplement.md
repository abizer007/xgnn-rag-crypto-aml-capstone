# Supplementary material

## S1. Frozen assessment status

- Protocol: `phase25f_elliptic_frozen_retrospective_v1`
- Classification: `FROZEN_RETROSPECTIVE_TEST_ASSESSMENT_WITH_HISTORICAL_EXPOSURE`
- Owner authorization: absent
- Phase 25F test access: false
- Final metrics: unavailable

The supplement reports development evidence only. It contains no steps 42–49 predictions or performance values.

## S2. Model inventory

The freeze receipt binds 31 checkpoints: one deterministic histogram-gradient-boosting fit and five seeds each for feature MLP, GCN real, GCN no-edge, GCN shuffled, GraphSAGE real, and GraphSAGE no-edge. Neural seeds are 13, 29, 42, 71, and 101.

All neural families use weighted binary cross-entropy, two 64-unit hidden layers, dropout 0.2, AdamW, learning rate 0.003, weight decay 0.0001, gradient clipping 5.0, a 200-epoch ceiling, a 100-epoch minimum diagnostic horizon, and patience 20.

## S3. Per-seed paired validation AP effects

| Seed | GCN real − no-edge | GCN real − shuffled | GraphSAGE real − no-edge | GraphSAGE real − feature MLP |
|---:|---:|---:|---:|---:|
| 13 | −0.227413 | +0.142440 | −0.064016 | −0.062629 |
| 29 | −0.194397 | +0.140094 | −0.091502 | −0.092001 |
| 42 | −0.212577 | +0.144468 | −0.085931 | −0.088137 |
| 71 | −0.209888 | +0.149421 | −0.080681 | −0.074001 |
| 101 | −0.159604 | +0.166986 | −0.048698 | −0.055229 |
| Mean | −0.200776 | +0.148682 | −0.074166 | −0.074399 |
| Sample SD | 0.025825 | 0.010794 | 0.017557 | 0.015849 |

These summaries are descriptive across initializations on one graph. They are not independent-dataset confidence statements.

## S4. Feature and topology controls

The predictive feature view contains 93 source-local attributes. Transaction identifier, native time, and source aggregate features are excluded. Preprocessing is fit on training steps 1–34 only.

The real condition uses registered directed edges under the causal visibility rule. The no-edge condition removes all inter-node messages while retaining the architecture’s root/self transform. The shuffled GCN condition permutes destinations within destination-time strata and preserves exact directed degrees.

## S5. Explanation case audit

The 20 cases are balanced across true positive, true negative, false positive, and false negative cohorts. Mean deletion fidelity is 0.074902, random-deletion fidelity is 0.060955, and the difference is 0.013947. Positive case-level advantage occurs in two cases; eighteen are zero. Perturbation and cross-seed top-k Jaccard values are 0.900000 and 0.854762.

These values describe checkpoint sensitivity. They do not establish causal laundering behavior, investigator relevance, or legal significance.

## S6. Exact commands

```powershell
.venv\Scripts\python.exe scripts\freeze_phase25f.py --check
.venv\Scripts\python.exe scripts\build_phase25f_publication.py
.venv\Scripts\python.exe -m pytest tests\test_phase25f.py -q
.venv\Scripts\python.exe scripts\validate_phase25f.py
```

The final assessment command is documented in the reproducibility guide and remains invalid without an owner-issued receipt.
