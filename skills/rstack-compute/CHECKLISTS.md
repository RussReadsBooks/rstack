# Stage-by-stage checklists

Use the checklist for your current stage. Skip nothing silently; if a check does not apply, note why in one word.

## Stage 0: Start, resume, and handoff

- [ ] Run `python3 <skill>/tools/state.py check` to see if an orchestrator is already live, stalled, or behind `HEAD`.
- [ ] Read `RSTACK-COMPUTE.md` (if present) and `~/.config/rstack/accounts.md` (if present) before planning.
- [ ] Work in an isolated git worktree (`rstack-compute/<job>`) so the design thread's working tree stays clean.
- [ ] Call `state.py start --branch <branch> --thread <id>` immediately.
- [ ] Keep the design thread uncluttered: emit only the one-line `state.py summary` on launch, resume, or major win.
- [ ] Before ending a session, update `RSTACK-COMPUTE.md` with ranked remaining bottlenecks and call `state.py finish --status idle --commit <sha> --win "..." --tests "..." --next "..."`.

## Stage 1: Pre-flight and scope pricing

- [ ] Measure one unit locally first; compute `total_work = units * seconds_per_unit`.
- [ ] Price local (`guard.py plan`) against remote using `total_cost = wall_hours * hourly_rate + spend`.
- [ ] Apply the local-vs-remote crossover: a modern local core is ~3 to 4x faster than a cloud vCPU. Keep `<= 8` coarse serial tasks or `< 40` short units local at `$0` unless you can split them finer.
- [ ] Check whether an established open-source package (BLAS/LAPACK, SciPy, CuPy, Optuna, pymoo, etc.) already solves the core math before optimizing hand-written loops.
- [ ] Check repository hygiene: never add `modal` or `pytest-xdist` to `pyproject.toml`; invoke them ephemerally via `uv run --with ...`.
- [ ] Use dynamic paths (`Path.cwd().resolve()`) in every driver and mount so scripts work from any git worktree.
- [ ] Check fixed-seed reports: if an optimization would alter a fixed-seed realization cited in a committed report (even with identical statistics), stop and flag it before changing the RNG stream.

## Stage 2: Fine-tooth-comb local optimization

Profile first (`cProfile`, `py-spy`, `sample`, `perf`, or `torch.profiler`). Attack the biggest hotspot in this exact order:

- [ ] **Delete work:** skip dead/inactive entities, add early-out range or horizon checks, cache invariant setup with lazy dirty flags, elide unused output heads or discarded Jacobian blocks.
- [ ] **Attack the math:** replace iterative solvers or multi-step interpolations with closed-form analytical expressions when valid; replace hot `sin`/`cos`/`atan2`/`acos`/`exp`/`log` calls with dot/cross products, cosine-space math, Taylor/Horner polynomials, or lookup tables (LUTs); check for a smaller dual formulation (e.g., data-space Cholesky) or backward suffix accumulation to avoid cancellation.
- [ ] **Fix memory and layout:** convert hot inner loops from Array of Structures (AoS) to Structure of Arrays (SoA); replace NumPy fancy-indexing copies with zero-copy contiguous slices; compact dead slots in place; tile inner loops for L1/L2 cache.
- [ ] **Gate precision before GPU:** test FP32/BF16 accuracy against Tier 2 tolerances before porting to GPU (Apple GPUs have no FP64; consumer/L4/L40S GPUs run FP64 at ~1/30th speed).
- [ ] **Compile the hot kernel:** port Python/JS inner loops to C99/C++20 with `-O3 -march=native -flto -fno-math-errno -ffp-contract=off` (plus 2-pass PGO when worthwhile), linking Apple Accelerate / OpenBLAS and pthreads/NEON/AVX2, with a pure-Python fallback toggle.
- [ ] **Zero-edit option:** when upstream source files must stay untouched (to preserve code fingerprints), apply runtime acceleration via a reversible `install()` / `uninstall()` wrapper tested for full restoration.
- [ ] **Prove every edit with interleaved A/B:** run `python3 <skill>/tools/ab_bench.py --reps 3 --warmup 1 --a ... --b ...` on identical seeds. Keep only verified wins; revert regressions and noise immediately and log them in `RSTACK-COMPUTE.md`.

## Stage 3: Three-tier testing and parity gates

- [ ] **Tier 1 (Internal invariants / wind tunnel):** fast (`< 15 s`), deterministic physics/math invariants and boundary tests run on every edit. Break the code once on purpose when writing a new test to verify it actually fails.
- [ ] **Tier 2a (Numerical tolerance):** compare single-seed outputs against reference with `python3 <skill>/tools/parity.py tolerance ref.json cand.json --rtol ... --atol ...`.
- [ ] **Tier 2b (Statistical parity for Monte Carlo):** run 2-stage Welch z-test (`python3 <skill>/tools/parity.py welch`, e.g., `N=64 -> 256`, `|z| <= 2.5`) across representative scenarios.
- [ ] **Tier 2c (Cross-arch & export parity):** before shipping C/C++ to Linux cloud, verify zero-warning cross-compilation (`-arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror` on macOS). For exported weights/binaries, check discrete and continuous output parity.
- [ ] **Tier 3 (Post-run anomaly / health audit):** run an automated health scanner checking completion rate, resource/fuel depletion, NaN/ghost entities, drift/stall rates, and action entropy collapse (catching silent bugs unit tests miss).

## Stage 4: Cloud and Modal launch

- [ ] Verify credentials and hard budget cap (`MAX_BUDGET_USD`) before spawning anything; maintain a cumulative spend ledger in `RSTACK-COMPUTE.md`.
- [ ] For runs over 15 minutes, launch **detached** (`app.run(detach=True)` + `.spawn()`) and write a spawn manifest JSON (`app_id`, `call_id`s) so laptop sleep or DNS drops never cancel the fleet.
- [ ] Never call `fork()` inside a Modal container (deadlocks Modal heartbeat threads at scale); use `CORES = 1.0` with more containers, or threads with `threadpoolctl(1)` for GIL-releasing C/BLAS code.
- [ ] Pin all BLAS/OpenMP/Accelerate thread env vars (`OMP_NUM_THREADS=1`, etc.) AND call `threadpoolctl.threadpool_limits(1)` inside the handler (Modal overrides env vars at runtime).
- [ ] Upload shared inputs or checkpoints once to a `modal.Volume` via `batch_upload` instead of duplicating payloads across RPC spawns.
- [ ] Set `scaledown_window=10` so finished containers shut down immediately, and set `timeout` to at least 5x expected task time (raise before launching coarse jobs).
- [ ] For expensive GPU campaigns, use **speculative canary gating**: launch 1 to 2 fast canary workers alongside the main fleet, run the Tier 3 health audit when the canaries finish, and immediately `call.cancel(terminate_containers=True)` on the main fleet if the gate trips.

## Stage 5: GPU and PyTorch tuning

- [ ] Enable TF32 (`torch.set_float32_matmul_precision("high")`), BF16 AMP on Ampere/Hopper+, and `AdamW(fused=True)`.
- [ ] Use **coarser static shape buckets** for CUDA Graphs (e.g., `(16, 32, 48, 64, 96, 128)`, not fine `{8, 12, 16, 24}`) to avoid spending 30 to 70% of GPU wall time in mid-run recompiles.
- [ ] Gate `torch.compile` with `torch._dynamo.explain(...)` confirming `0` graph breaks, unify auxiliary/non-auxiliary compiled paths where possible, and set `TORCHINDUCTOR_FX_GRAPH_CACHE=1`.
- [ ] Guard against silent SDPA `O(N^2)` Math fallback (e.g., differentiable `attn_mask` causing OOM): cap active agents/sequences per backward pass via exact micro-batch gradient accumulation and set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
- [ ] Eliminate GPU-to-CPU sync stalls: use contiguous pinned staging buffers with `non_blocking=True`, pack alive-only rows, and fuse scalar `.item()` logs into one `torch.stack(...).tolist()` per log interval.
- [ ] Replace Python `GRUCell`/RNN loops with fused cuDNN sequence kernels (`torch._VF.gru` or `nn.GRU`).

## Stage 6: Teardown, auto-land, and retrospective

- [ ] Verify zero orphaned cloud resources (`modal app list` shows 0 active project apps; `aws ec2 describe-instances` shows 0 leftover instances).
- [ ] If the change passed all 3 tiers and beat baseline on `ab_bench.py`, commit cleanly and fast-forward/merge onto the active branch (or leave on `rstack-compute/<job>` with a one-line conflict note).
- [ ] Record measured wall-clock time, speedup, spend, cumulative budget, and next ranked bottlenecks in `RSTACK-COMPUTE.md`.
- [ ] Call `state.py finish` (or `state.py heartbeat` if continuing to the next target).
- [ ] For runs over an hour, account for parallel overhead (planning, staging, startup, ramp-up, serial fraction, stragglers, retries) and update `~/.config/rstack/accounts.md` with any provider lessons.
