# Compute environment

## Historical environment

Frozen Phase 5 through MDA-B evidence remains associated with the compute metadata originally
recorded by those experiments. The local migration baseline was Python 3.12.13 with PyTorch
2.8.0+cpu. No historical result was rerun or rewritten during CUDA enablement.

## Current CUDA environment

MDA-C uses PyTorch 2.8.0+cu128 on the NVIDIA GeForce RTX 4050 Laptop GPU. The PyTorch wheel
bundles CUDA runtime 12.8; the NVIDIA 592.82 driver reports CUDA capability 13.1 and is backward
compatible with that runtime. The GPU exposes 6141 MiB (approximately 6 GiB) VRAM.

## Device policy

Classical feature experts, preprocessing, graph-view construction, and data loading remain on
CPU. Canonical MDA-C temporal and gate workloads request `cuda` explicitly and fail closed if it
is unavailable. `auto` is reserved for development smoke use where the caller explicitly allows
CPU fallback. Neural tensors are bounded and sparse edge lists are retained; no dense global
adjacency is constructed. Canonical MDA-C uses FP32, not automatic mixed precision.

Long laptop runs should be performed on AC power with adequate cooling. No BIOS, OEM power,
overclocking, undervolting, or NVIDIA Control Panel setting is changed by the repository.

## Reproducibility caveat

Python, NumPy, PyTorch CPU, and active CUDA devices receive the configured seed. This is recorded
as `DETERMINISTIC_SEED_CONTROLLED`; CPU and CUDA floating-point kernels are not claimed to be
bitwise identical. CUDA timings synchronize around measured sections, and experiments record
peak allocated and reserved VRAM.

## Setup and verification

From PowerShell, inspect the current environment without modifying it:

```powershell
.\scripts\setup_cuda_windows.ps1
```

Pass `-Install` only when intentionally replacing the project environment's PyTorch 2.8.0 wheel
with the official CUDA 12.8 wheel. The helper does not install drivers, a standalone CUDA toolkit,
or unrelated packages.
