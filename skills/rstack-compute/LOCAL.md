# Local compute and fine-tooth-comb optimization

Read this for every job that runs on this machine, and always before renting cloud compute. A single modern Apple Silicon or workstation core is 3 to 4x faster than a cloud vCPU, and local algorithmic speedups often outrun cloud staging completely at `$0`.

## 1. The fine-tooth-comb ladder (largest speedup first)

Profile one representative run first. Attack the dominant hotspot from top to bottom, proving every step with [TESTS.md](TESTS.md) and `tools/ab_bench.py`. **Think outside the file in front of you:** never polish slow Python or PyTorch glue when replacing it with a dedicated package or a raw C/C++/Rust/CUDA kernel wins by 10x to 300x.

1. **Replace Python wholesale with a dedicated library first:** Before tuning any hand-written Python solver, search loop, graph traversal, or math routine, check whether a compiled Rust/C++/Fortran package (`gmpy2`, `python-flint`, `PARI/GP`, `scipy.sparse`, `ortools`, `z3-solver`, `rustworkx`, `polars`, `duckdb`, BLAS/LAPACK) already solves it 50 to 600x faster. Delete the custom Python loop and call the library.
2. **Delete work:** Skip dead or out-of-range entities, compact dead slots in place, add lazy dirty flags for invariant geometry/transforms, strip pure-observation/UI work inside rollout clones, and elide unused output heads or discarded Jacobian blocks.
3. **Attack the math itself:**
   - Replace iterative solvers or multi-step interpolations with closed-form analytical solutions when valid.
   - Eliminate hot `sin`, `cos`, `atan2`, `acos`, `exp`, and `log` calls using vector dot/cross products, cosine-space geometry, Horner/Taylor polynomials, or precomputed lookup tables (LUTs).
   - Reformulate linear algebra into the smaller space (for example, Rodgers dual/data-space Cholesky when observations are smaller than state, or backward suffix accumulation to avoid catastrophic cancellation).
4. **Fix memory layout and copies:**
   - Convert hot loops from Array of Structures (AoS) to Structure of Arrays (SoA).
   - Replace NumPy fancy-indexing copies with zero-copy contiguous slices.
   - Tile inner loops to fit L1/L2 cache and reuse pre-allocated arena/ring buffers.
5. **Escape the language or ML framework (C99 / C++20 / Rust / Triton / raw CUDA):**
   - Never treat Python or PyTorch as a fixed boundary. When interpreter dispatch, GIL, or PyTorch framework overhead dominates (for example, small-batch rollouts or `< 1M`-param leaf networks), rewrite or cross-compile that hot stage directly into **C99, C++20, Rust, Triton, or raw CUDA** (`-O3 -march=native -flto -fno-math-errno -fno-trapping-math`, FMA on, NaN-safe, optional 2-pass PGO; never blanket `-ffast-math`).
   - Keep a pure-Python fallback toggle (e.g., `NO_ACCEL=1`) so Tier 2 parity tests can always compare the compiled kernel against the original.
   - When upstream source files cannot be edited (to preserve code fingerprints), apply runtime acceleration via a reversible `install()` / `uninstall()` wrapper.
6. **Gate precision before touching the local GPU:**
   - Apple Silicon GPUs have no FP64. Always test FP32 on Tier 2 regression units before porting to MPS/MLX. If FP32 fails tolerance, stay in FP64 on all CPU cores with Accelerate/OpenBLAS.
7. **Fan out across every core with `guard.py`:**
   - Use `guard.py run` so sibling agent sessions share cores and RAM safely without OOM crashes.

Stop going down the ladder only when the next item would cost more engineering time than it will save across expected runs.

## 2. Launch through guard.py

```bash
python3 <skill>/guard.py run --task-gb 0.5 --tasks 400 -- \
  python3 run_sweep.py --workers {workers}
```

- Always pass `--task-gb` (measured peak memory per worker, or twice your guess). Without it, the run is first in line for watchdog preemption if memory gets tight.
- For I/O- or network-bound work, override core-tied parallelism with `--workers 32`.
- Inside Python, use `concurrent.futures.ProcessPoolExecutor` with `max_workers = int(os.environ.get("RSTACK_COMPUTE_WORKERS", ...))`, or GNU `parallel -j {workers} --joblog run.log --resume-failed --retries 2 --halt soon,fail=20%`.

## 3. Memory-limited vs. CPU-limited machines (8-16 GB laptops)

Before fanning out across every core on a memory-limited laptop (such as an 8 GB or 16 GB MacBook Air), measure whether a job is **memory-limited** or **CPU-limited** with `guard.py benchmark`:

- **Memory-limited (`cores * peak_rss > 0.8 * total_ram`):** Spawning one Python process per core causes swap thrashing and makes the job *slower*. Instead:
  1. Pass the measured `--task-gb` to `guard.py run` so parallelism caps automatically at available RAM.
  2. Prefer `ThreadPoolExecutor` over GIL-releasing C/NumPy/BLAS kernels (**1x RAM** instead of `N x` process RAM).
  3. Share read-only lookup tables across processes with `np.load(..., mmap_mode="r")`, stream row chunks instead of full arrays (Pattern 12), and test `float32`/`int32` via Tier 2 parity (halves RAM immediately).
- **Thermal behavior (speculative, never a standalone test):** Never pause the critical path to run a dedicated thermal test; the machine may already be warm when a real job arrives. Start real work speculatively right away, observe throughput drift live through telemetry and heartbeats, and adjust concurrency on the fly if sustained throughput sags. Use interleaved `tools/ab_bench.py` for code A/B comparisons so whatever thermal state the machine is in affects both sides equally.
- **When local is squeezed dry and still slow (`> 30 min`):** Run `tools/price.py` and show the user the exact time-vs-money trade in one line (e.g., *"1 hour locally at $0, or ~4 minutes in a cloud burst for ~$2. Want to burst?"*).

## 4. Machine hygiene

- **Ephemeral dependencies:** Run `uv run --with pytest-xdist pytest -n auto` or `uv run --with modal ...` instead of adding compute-harness tools to `pyproject.toml`.
- **Dynamic worktree paths:** Resolve paths with `Path.cwd().resolve()`, never hardcoded absolute repo paths.
- **No cloud-synced cache folders:** Keep caches and temp outputs outside iCloud Drive and Dropbox.
- **Thread pinning:** `guard.py` sets `RSTACK_COMPUTE_THREADS` and BLAS/OpenMP thread vars automatically so workers do not oversubscribe cores.
- **Core types and power:** Apple efficiency cores run at ~1/3 speed; keep chunks small enough to avoid tail stragglers. Keep laptops on power for long runs (`guard.py` runs `caffeinate` on macOS).
- **Reserve and preemption:** `guard.py` keeps 20% of cores and memory reserved and preempts runaway processes if free RAM drops below 10%. Keep those defaults intact.
