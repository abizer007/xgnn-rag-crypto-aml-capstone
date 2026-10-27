# Phase 25 Autonomous Overnight GPU Training

This runner executes newly versioned, validation-only native AMLSim CETRA-MoTIF experiments on one
CUDA GPU. It reads Phase 25C convergence evidence to build a priority queue, but it never modifies
Phase 25A-C configurations, records, predictions, or checkpoints. Because the Phase 25C checkpoints
do not contain complete optimizer and RNG state, overnight experiments start from a fresh seeded
initialization. Only checkpoints produced by this runner are claimed to support exact resumption.

## Start

From PowerShell in `D:\Capstone`:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_phase25_overnight.ps1 -Hours 8 -MaxEpochs 1000
```

The launcher opens a separate training console and returns immediately. The Python process uses
`.venv\Scripts\python.exe` directly and has no Codex, LLM, cloud-inference, or token dependency.
Closing Codex does not stop it. Keep the computer connected to AC power and configure Windows so it
does not sleep while plugged in. The launcher does not change system-wide power settings and never
shuts down, restarts, suspends, overclocks, or changes thermal protection.

Use `-Foreground` to keep training in the current PowerShell console. Use `-DryRun` to inspect the
eligible queue without training. `-MaxEpochs` may be set from 1 through 2000; 1000 is the registered
default. A larger ceiling does not force training to that epoch because validation-AP early stopping
remains active.

## Monitor

The separate console displays the current experiment, epoch, loss, validation AP, best AP and epoch,
patience status, elapsed time, GPU utilization, VRAM, and queue counts. The same information is saved
to:

- `artifacts/phase25_overnight/overnight_training.log`
- `artifacts/phase25_overnight/progress.jsonl`
- `docs/phase25/overnight_training_summary.md`
- `evaluation_registry/phase25_overnight/summary.json`

From another PowerShell window, follow the log with:

```powershell
Get-Content .\artifacts\phase25_overnight\overnight_training.log -Wait
```

## Stop and resume

Focus the training console and press `Ctrl+C`. The signal is converted into an epoch-boundary stop:
the current epoch finishes, a checkpoint with model/optimizer/scaler/RNG and early-stopping state is
written, the run is registered as `PARTIAL`, the morning report is updated, and the process exits.

Run the same start command again to resume. Completed evidence is reused only when its configuration
fingerprint, schema, and every registered artifact checksum match. A partial run resumes only from
its own identity-bound checkpoint. Duplicate successful experiments are skipped.

If Windows or the process is terminated without delivering a signal, the most recent periodic
checkpoint (every five epochs by default) remains available. Starting the same command resumes from
that checkpoint. Do not manually delete the shared `tmp\phase25a_gpu.lock` while a Phase 25 job is
running.

## Validate and smoke

Structural and evidence validation:

```powershell
.\.venv\Scripts\python.exe .\scripts\validate_phase25_overnight.py --require-cuda
```

Bounded genuine GPU interruption/resume smoke (two epochs, not an overnight scientific result):

```powershell
.\.venv\Scripts\python.exe .\scripts\run_phase25_overnight.py --smoke
.\.venv\Scripts\python.exe .\scripts\validate_phase25_overnight.py --require-cuda --require-smoke
```

## Scientific boundary

Queue admission uses only Phase 25C training metadata and validation trajectories. Ceiling-hit runs
with a late best epoch or meaningful trailing validation-AP gain are unresolved; natural
patience-stopped runs are not automatically extended. When a full-model loss arm is unresolved, all
available same-seed full-model loss arms receive the same convergence policy so comparisons remain
matched. Ablations are admitted only from their own unresolved convergence evidence.

The locked Elliptic test partition is not loaded. AMLSim test features and labels are not tensorized
or used for training, selection, calibration, or scheduling. Results remain exploratory development
evidence and are never summarized by choosing a favorable seed.
