# Sanitized starter templates

Copy any of these directly into your workspace and adapt the `EDIT` sections. Every template is self-contained, anonymous, and uses dynamic paths (`Path.cwd().resolve()`) so it works from any git worktree.

| Template | What it shows |
|---|---|
| [RSTACK-COMPUTE.md](RSTACK-COMPUTE.md) | Project runbook template with launch commands, 3-tier verification gates, budget ledger, ranked next targets, and reverted dead ends |
| [local-c-accel/kernel.c](local-c-accel/kernel.c) & [local-c-accel/accel.py](local-c-accel/accel.py) | Auto-compiled C99 kernel with pure-Python fallback (`NO_ACCEL=1`), cross-platform flags, and built-in Tier 1/2 parity check |
| [modal-gpu-canary/launch_canary.py](modal-gpu-canary/launch_canary.py) | Detached Modal GPU campaign (`app.run(detach=True)` + `.spawn()`), spawn manifest JSON, Volume `batch_upload`, speculative 2-canary Tier 3 health gate, and `call.cancel(terminate_containers=True)` on failure |
| [../recipes/modal_driver.py](../recipes/modal_driver.py) | Ready-to-copy Modal CPU/GPU batch fan-out driver with content-addressed caching, circuit breaker, and `--detach` support |

## 52 copy-pasteable optimization patterns (inspiration cookbook)

Generic, sanitized snippets distilled from real production runs so the compute orchestrator attacks math, layout, SIMD, GPUs, and cloud safety unprompted:

| Cookbook | Patterns |
|---|---|
| [patterns/01-math-and-algorithms.md](patterns/01-math-and-algorithms.md) | 1-6: Cosine-space trig removal, LUTs/Padé/Horner, analytical ODE fast path, Rodgers dual Cholesky, backward suffix accumulation, 3D AABB sweep-and-prune |
| [patterns/02-memory-and-layout.md](patterns/02-memory-and-layout.md) | 7-12, 51: 32-byte aligned SoA, in-place dead-slot compaction, zero-copy slices, flat arena rewind ring, lazy dirty-flag frames, chunked L2-friendly Monte Carlo, `rolloutMode` fast-clone + LPT 2D flattening |
| [patterns/03-compiled-and-simd.md](patterns/03-compiled-and-simd.md) | 13-18: Auto-compiling C99 + `NO_ACCEL=1` fallback, 2-pass PGO+LTO, portable NEON/AVX2 SIMD, batched BLAS + pthreads, zero-edit `install()`/`uninstall()`, cross-arch `x86-64-v3` pre-check |
| [patterns/04-pytorch-and-gpu.md](patterns/04-pytorch-and-gpu.md) | 19-24, 52: Coarser CUDA-Graph buckets + `0` graph breaks, fused cuDNN `torch._VF.gru`, micro-batch grad accum for SDPA OOM, sparse alive-only Transformer & deduplicated critic, pinned DMA + `torch.stack().tolist()`, local NVMe compile cache + 60s GPU liveness, prefix token trimming (`T_valid`) + C++20/NEON leaf-net export |
| [patterns/05-cloud-and-verification.md](patterns/05-cloud-and-verification.md) | 25-30: Detached `.spawn()` + manifest, speculative 2-canary cancel, `Volume.batch_upload` dedup, thread-safe no-`fork()` Modal handler, 2-stage Welch z-test parity, Tier 3 headless anomaly audit |
| [patterns/06-optimization-and-resilience.md](patterns/06-optimization-and-resilience.md) | 31-36: Catalog enumeration & constraint pruning, 2-stage Successive Halving, ask-and-tell Pareto with NaN guards, atomic checkpoint + `SIGTERM` spot handler, shuffled-100 + largest-first + shrinking tail chunks, circuit breaker + stall watchdog |
| [patterns/07-scientific-python-and-gpu-arrays.md](patterns/07-scientific-python-and-gpu-arrays.md) | 37-43: Numba `@njit(cache=True)` + `prange`, `np.bincount` vectorization, `scipy.spatial.cKDTree`, `scipy.sparse` CSR + `spsolve`, JAX `jit`/`vmap`/`lax.scan`, Apple MLX/MPS FP32 precision gate, Fortran/C `f2py` + pinned BLAS |
| [patterns/08-io-memory-and-testing.md](patterns/08-io-memory-and-testing.md) | 44-50: `np.memmap` shared read-only arrays, Parquet/`zstd`/`.npz` vs CSV, background I/O prefetch thread, Tier 1 wind-tunnel invariant template, reversible `install()`/`uninstall()` parity test, golden fixture generator, `doctor.py --init` bootstrap |
