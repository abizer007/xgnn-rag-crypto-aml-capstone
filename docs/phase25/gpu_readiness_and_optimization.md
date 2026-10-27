# Phase 25A GPU Readiness and Optimization

## Readiness decision

The RTX 4050 is ready for fail-closed CUDA training. No new PyTorch installation was required.
The project environment contains PyTorch 2.8.0 built for CUDA 12.8 and reports CUDA available. The
592.82 driver advertises CUDA 13.1 compatibility. The device is an NVIDIA GeForce RTX 4050 Laptop
GPU with 6,141 MiB VRAM and an 80 W reported power cap. `nvcc` is absent, but the wheel runtime does
not require a local toolkit compiler for these models.

The environment runs Python 3.12.14, not the repository's Python 3.11 convention. This is a
reproducibility limitation, not a CUDA blocker. `torch-geometric` is absent; current sparse models
use repository-native PyTorch scatter/index operations.

## Why historical work used CPU

- Phase 5-8 canonical configurations explicitly selected CPU.
- MDA-B constructed its models and tensors on CPU and never transferred them to CUDA.
- Later Phase 21/22 CUDA paths proved compatibility but retained short budgets and did not sample
  device utilization, memory, temperature, or power.

## Verified measurements

Idle `nvidia-smi` observation: 567 MiB used, 45 C, 4 W, 0% utilization. The engineering-only sparse
GCN smoke completed 20 inference iterations in 0.057257 seconds on GPU versus 0.455063 seconds on
CPU, a measured 7.9477x speedup, with 33.699 MiB peak Torch allocation.

The deterministic pilot replay used the full 203,769-node and 234,355-edge Elliptic graph. It
observed 806.336 MiB peak Torch allocation, 844 MiB peak Torch reservation, 1,522 MiB maximum
device-wide memory, 54 C maximum temperature, and 51.3 W maximum power. Utilization was 53.5% mean,
92.75% p95, and 94% maximum.

The 85-95% target is reached during compute bursts but not sustained on average. The current model
has only 10,497 parameters, sparse index/scatter work, one full-graph step per epoch, CPU AP
calculation after every epoch, and a significant first-epoch CUDA warm-up. VRAM is not the
bottleneck. Inflating the workload solely to raise utilization would not be scientifically useful.

## Implemented optimizations and controls

- Model, full graph, labels, and split indices are transferred to GPU once and retained there.
- Pinned host memory and nonblocking transfers are enabled for the initial copy.
- Repeated preprocessing and per-batch graph transfers are eliminated in the Phase 25 path.
- Automatic mixed precision is implemented as an opt-in configuration but was disabled for the
  pilot until an FP32 parity comparison is registered.
- Torch allocator peaks and live `nvidia-smi` utilization, memory, temperature, and power are saved.
- A local exclusive lock prevents concurrent Phase 25 jobs from competing for VRAM.
- Explicit CUDA requests fail closed; CPU fallback is forbidden.
- `CUBLAS_WORKSPACE_CONFIG=:4096:8` is set before training. Reproducibility is still described as
  seed-controlled, not universally bitwise across devices or software versions.

## Batch and memory finding

The highest scientifically natural batch for the pilot is the complete Elliptic graph: 203,769
nodes, 234,355 causal edges, and 29,894 supervised training nodes. It fits with large VRAM headroom
and no OOM. Mini-batching would add sampling semantics not needed for this graph size. Larger models
and datasets must be profiled separately rather than inheriting this full-batch conclusion.

Machine-readable evidence is in `evaluation_registry/phase25a/gpu_readiness.json` and the two pilot
run records under `evaluation_registry/phase25a/runs/`.
