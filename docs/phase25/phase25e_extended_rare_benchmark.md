# Phase 25E Matched Extended CETRA-RARE Benchmark

## Current scientific status

`INCONCLUSIVE_PENDING_FIVE_MATCHED_RUNS`

The required five extended CETRA-RARE runs have not been promoted to scientific results. A
dedicated CUDA-only queue is prepared and validated, and its two-epoch interruption/resume smoke
passed on the NVIDIA GeForce RTX 4050 Laptop GPU. The smoke is operational evidence only.

## Frozen matched protocol

| Field | Value |
|---|---|
| Dataset | AMLSim |
| Split | `amlsim_temporal_v1` |
| Architecture | corrected native full CETRA-MoTIF |
| Loss | CETRA-RARE |
| Seeds | 13, 29, 42, 71, 101 |
| Maximum epochs | 1,000 |
| Early-stopping patience | 40 |
| Minimum improvement | 0.0001 validation AP |
| Optimizer | AdamW |
| Selection metric | validation average precision |
| Device | CUDA only; no CPU fallback |
| Test access | forbidden |

The preflight audit verifies, per seed, that the completed inverse-frequency baseline and queued
RARE source use the same prepared-dataset checksum, split fingerprint and checksum, model
configuration, seeded initialization fingerprint, optimizer family, selection metric, epoch
ceiling, patience, improvement tolerance, and test firewall. Only the loss objective and its
legitimately required parameters differ. The authoritative audit is
`evaluation_registry/phase25e/extended_rare/preflight.json`.

## Queue state

| Seed | Experiment identity | State |
|---:|---|---|
| 13 | `phase25o-amlsim-rare_benchmark-full-cetra_rare-s13-a10f9147d8e1` | PENDING |
| 29 | `phase25o-amlsim-rare_benchmark-full-cetra_rare-s29-716df2c4b785` | PENDING |
| 42 | `phase25o-amlsim-rare_benchmark-full-cetra_rare-s42-ba4b61c02f8f` | PENDING |
| 71 | `phase25o-amlsim-rare_benchmark-full-cetra_rare-s71-6b1901842a4b` | PENDING |
| 101 | `phase25o-amlsim-rare_benchmark-full-cetra_rare-s101-8cf5071b3c8f` | PENDING |

No completed RARE record was available for reuse when the queue was frozen. The Phase 25D
inverse-frequency records remain in their original registry and are not copied or rewritten.

## GPU smoke

The Phase 25E smoke executed two real CETRA-RARE epochs on the RTX 4050, deliberately interrupted
after epoch 1, and resumed at epoch 2. Checkpoint write/restore, duplicate prevention, finite loss
and gradients, runtime bounds, source preservation, and held-out-test firewall checks all passed.
The smoke record is `evaluation_registry/phase25e/extended_rare/gpu_smoke.json`.

## Standalone launch

From the repository root, launch the queue outside Codex with one command:

```powershell
.\scripts\start_phase25e_rare.ps1
```

The launcher starts a hidden independent process, preserves timestamped stdout and stderr, and
writes launcher and scheduler lifecycle state. Progress is append-only in
`artifacts/phase25e/extended_rare/training.log` and `progress.jsonl`. A later invocation resumes an
identity-matched epoch checkpoint. It never resumes the preserved Phase 25D BCE seed-29 orphan,
whose different identity and artifact root remain untouched.

## Previous scheduler termination

Available Phase 25D evidence proves only that the earlier process disappeared after about 1.991
hours of an eight-hour budget, while BCE seed 29 was still improving. It did not record a graceful
signal, Python exception, CUDA failure, or budget expiration. No retained evidence attributes the
termination to CUDA, Windows sleep, parent-shell behavior, or another specific cause. The cause
therefore remains `UNRESOLVED`.

The Phase 25E runner improves observability and recovery without rewriting that history:

- atomic model/optimizer/scaler/RNG checkpoints remain in force;
- PID and lifecycle state distinguish clean return, caught error, and abrupt disappearance;
- only provably dead stale PIDs and GPU locks are recovered, while unknown/live owners fail closed;
- failures retain explicit error type/message and process exit status;
- bounded same-contract CUDA retry and wall-clock enforcement remain enabled;
- the RARE queue uses distinct configuration, registry, artifact, and log roots.

## Comparison boundary

The registered extended inverse-frequency mean validation AP is 0.711952 with sample SD 0.055573
across five seeds. This is the comparator, not a substitute for RARE evidence. After all five RARE
runs complete, the comparison must report per-seed AP, mean and sample SD, paired AP differences,
ROC-AUC, F1 at 0.5, validation-selected F1, alert-budget metrics, convergence, runtime, and
calibration diagnostics. Until then, no `MAINTAINED`, `REDUCED`, `ELIMINATED`, or `REVERSED`
classification is supportable.

