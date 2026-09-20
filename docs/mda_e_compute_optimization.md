# MDA-E Compute Optimization

## 1. Why MDA-E was slow

The required 100-batch baseline measured 97.3% of bounded step time in dataset fetch, per-component decoding, collation, and repeated feature transformation. GPU compute was 2.3%; low VRAM was a symptom of host starvation, not a CUDA fallback.

## 2. CUDA verification

PyTorch `2.8.0+cu128` with CUDA runtime `12.8` resolved `NVIDIA GeForce RTX 4050 Laptop GPU` on `cuda:0`; model parameters, node tensors, edge tensors, loss, gradients, and optimizer work were CUDA-backed. CPU fallback was prohibited and did not occur.

## 3. Profiling method

The old and optimized eager-FP32 paths were profiled on the same first 100 seed-42 training batches. Stage timers synchronized CUDA boundaries; `torch.profiler` captured a three-step operator window without memory-retaining traces.

## 4. Baseline profile

- Throughput: `0.134590` batches/s, `93.953` subgraphs/s, `1229.922` edges/s.
- Data wait: `97.3%`; H2D: `0.4%`; GPU compute: `2.3%`.
- Peak allocated/reserved VRAM: `194029568` / `236978176` bytes.
- Major CUDA operators included deterministic index updates, matrix multiplication, pageable H2D copies, and Adam steps; the full operator table is in `evaluation_registry/mda_e_performance_profile.json`.

## 5. Tested execution optimizations

Two operational configurations were measured: the original shard loader with repeated float64 transform/concatenation, and a global read-only memmap of the already-bounded context with train-stat-transformed FP32 features and precomputed seed-specific shuffled targets. Both used worker count 0 and eager FP32. Worker multiprocessing, AMP, `torch.compile`, batch-size changes, and scientific hyperparameter changes were not selected.

## 6. Parity checks

Three batches for each of real, no-edge, and shuffled controls matched exactly for component IDs, labels, node tensors, edge tensors, edge indices, batch membership, and core masks. Same-weight FP32 logits, loss, and every gradient tensor had zero observed delta at tolerance `1e-7`.

## 7. Selected fast path

`BOUNDED_CONTEXT_GLOBAL_MEMMAP`, fingerprint `b56cde01b316dd2b395654430fd1e402946ea5d5ae1ed30c3da0f8ed0af78920`, sourced from context fingerprint `7fa950fa7f9293288ea15318f0d9fd29210c1fb8861af856e3a62009185ae616`. It contains no labels or model outputs and precomputes only deterministic registered control targets.

## 8. Runtime improvement

Optimized throughput was `5870.066` subgraphs/s, a `62.48x` bounded-profile speedup. Full control training took `20.290`-`20.843` seconds per trial; historical real-topology runtimes remain unchanged.

## 9. Remaining bottlenecks

The optimized profile spent `41.4%` in collation, `5.9%` in H2D, and `52.7%` in GPU compute. Python component collation and pageable transfers remain secondary opportunities, but no further change was needed for this evidence gate.

## 10. Laptop reproducibility notes

Run on AC power, one trial at a time, without BIOS, overclock, undervolt, AMP, compile, or OEM profile changes. The cache is local/ignored; rebuild it only from the checksum-validated bounded context and frozen preprocessing manifest. Peak RAM was not measured portably; the memmap design avoids loading the 860 MB cache or raw graph into RAM/GPU at once.
