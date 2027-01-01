# Stage-by-stage checklists

Every item is tagged **`[GATE]`** (hard stop: must pass with exit code `0` or a recorded number before proceeding) or **`[OPT]`** (advisory: skip only with a one-line reason).

## Stage 0: Start, resume, and handoff

**Automatic trigger:** If `tools/state.py check` exits `10`, launch or restart an isolated Level 4 compute orchestrator immediately without asking.

- [ ] `[GATE]` Run `python3 <skill>/tools/doctor.py` (or `--init` on a new repo) to check `state.py`, `preflight.py`, hardware, and high-leverage smells in one command.
- [ ] `[GATE]` Run `python3 <skill>/tools/state.py check` and act on exit code (`0` = live/up-to-date, `10` = start/restart).
- [ ] `[GATE]` Read `RSTACK-COMPUTE.md` (especially `## Ranked next optimization targets` and `## Reverted dead ends`) and `~/.config/rstack/accounts.md` (if present) before editing anything.
- [ ] `[GATE]` Work in an isolated git worktree (`rstack-compute/<job>`) and call `tools/state.py start --branch <branch> --thread <id>`.
- [ ] `[GATE]` Emit only the one-line `tools/state.py summary` in the design thread; zero profiling dumps or diffs.
- [ ] `[GATE]` Before ending a session, update `RSTACK-COMPUTE.md` and call `tools/state.py finish --status idle --commit <sha> --win "..." --tests "..." --next "..."`.

## Stage 1: Pre-flight and scope pricing

**Automatic abort:** If `tools/preflight.py` exits non-zero, fix every reported `ERROR` before launching any job.

- [ ] `[GATE]` Measure 1 unit locally and price local vs. cloud with `python3 <skill>/tools/price.py --units N --unit-s S ...`.
- [ ] `[GATE]` Obey the local-vs-cloud crossover: keep `<= 8` coarse serial tasks or `< 40` short units local at `$0` unless split finer.
- [ ] `[GATE]` Run `python3 <skill>/tools/preflight.py` (verifies clean `pyproject.toml`, no hardcoded home paths, no Modal `fork()`, thread pinning, timeouts, and runbook/state validity).
- [ ] `[GATE]` **Library & submodel hunt before custom code:** Search for an established compiled/Rust/C++ library (BLAS/LAPACK, `gmpy2`, `python-flint`, `PARI/GP`, `scipy.sparse`, `ortools`, `z3-solver`, `rustworkx`, `CuPy`, `Optuna`, `pymoo`) or a cheap specialized domain submodel before hand-writing any solver or search loop; pre-bake it into a shared `/opt/` runtime so workers never fall back to pure Python.
- [ ] `[GATE]` Check fixed-seed reports: if an optimization alters a specific fixed-seed draw cited in a committed report, stop and flag it before changing the RNG stream.

## Stage 2: Fine-tooth-comb local optimization

**Automatic revert trigger:** If `tools/ab_bench.py` returns `NOISE` (exit `1`) or `REVERT` (exit `2`), immediately `git checkout` the change and log it under `## Reverted dead ends` in `RSTACK-COMPUTE.md`. Never rationalize keeping a noisy or negative edit.

- [ ] `[GATE]` Check `## Reverted dead ends` in `RSTACK-COMPUTE.md` so you never retry an experiment a prior thread already proved slower.
- [ ] `[GATE]` Profile one representative run (`python3 <skill>/tools/profile.py -- <script>` or `py-spy`/`sample`/`perf`/`torch.profiler`) and name the single top hotspot (% of wall time).
- [ ] `[OPT]` **Delete work:** skip dead/inactive entities, add early-out range or horizon checks, cache invariant setup with lazy dirty flags, elide unused heads or discarded Jacobian blocks.
- [ ] `[OPT]` **Attack the math:** replace iterative solvers or multi-step interpolations with closed-form solutions; eliminate hot `sin`/`cos`/`atan2`/`acos`/`exp`/`log` calls with dot/cross products, cosine-space math, Horner/Taylor fits, or lookup tables (LUTs); check for smaller dual formulations or backward suffix accumulation.
- [ ] `[OPT]` **Fix memory & layout:** convert hot inner loops from AoS to 32-byte aligned SoA; replace NumPy fancy-indexing copies with zero-copy slices; compact dead slots in place; tile for L1/L2 cache.
- [ ] `[GATE]` **Precision gate before GPU:** prove FP32/BF16 passes Tier 2 tolerance (`tools/parity.py`) before porting to MPS/MLX or consumer/L4/L40S GPUs.
- [ ] `[OPT]` **Compile hot kernels:** port inner loops to C99/C++20 (`-O3 -march=native -flto -fno-math-errno -fno-trapping-math`, FMA on, NaN-safe; never blanket `-ffast-math`, optional 2-pass PGO) with BLAS/Accelerate/NEON/AVX2 and a `NO_ACCEL=1` fallback, or use a reversible `install()`/`uninstall()` wrapper when upstream files must stay untouched.
- [ ] `[GATE]` Prove speedup on identical seeds via `python3 <skill>/tools/ab_bench.py --reps 3 --warmup 1 --a ... --b ...` (exit `0` = `KEEP`).

## Stage 3: Three-tier testing and parity gates

**Automatic abort:** Never commit, merge, or deploy to cloud workers if any Tier 1 or Tier 2 gate fails.

- [ ] `[GATE]` **Tier 1 (Internal invariants / wind tunnel):** fast (`< 15 s`) deterministic physics/math invariants pass (`exit 0`). When authoring a new invariant test, break the code once on purpose to prove it fails.
- [ ] `[GATE]` **Tier 2a (Numerical tolerance):** `python3 <skill>/tools/parity.py tolerance ref.json cand.json --rtol ... --atol ...` exits `0`.
- [ ] `[GATE]` **Tier 2b (Monte Carlo statistical parity):** `python3 <skill>/tools/parity.py welch ... --z-max 2.5` exits `0` across representative scenarios.
- [ ] `[GATE]` **Tier 2c (Cross-arch & export parity):** before Linux cloud deploy of C/C++, `python3 <skill>/tools/preflight.py --check-cpp <files>` exits `0` (`x86-64-v3 -Wall -Wextra -Werror`). Exported weights/LUTs match within tolerance.
- [ ] `[GATE]` **Tier 3 (Post-run anomaly / health audit):** run `python3 <skill>/tools/audit.py <results.jsonl> --expected N --no-nan --non-constant <metric> --bounds <col=min:max>` (exit `0` = `HEALTHY`, exit `1` = `ANOMALY`).

## Stage 4: Cloud and Modal launch

**Automatic abort:** If `ESTIMATE > MAX_BUDGET_USD`, abort before spawning. If speculative canaries trip Tier 3, immediately call `call.cancel(terminate_containers=True)` on all main workers.

- [ ] `[GATE]` Run `python3 <skill>/tools/preflight.py --strict` on the launcher script (catches `fork()`, missing `timeout`/`scaledown_window`, missing thread pins, `.map()` on GPU).
- [ ] `[GATE]` Record hard budget cap (`MAX_BUDGET_USD`) and cumulative spend ledger in `RSTACK-COMPUTE.md`.
- [ ] `[GATE]` For runs > 15 minutes, launch **detached** (`app.run(detach=True)` + `.spawn()`) and write a spawn manifest JSON (`app_id`, `call_id`s).
- [ ] `[GATE]` **60-second liveness check:** within 60 seconds of launching GPU containers, check container logs / `nvidia-smi` for active GPU memory allocation (plus `python3 <skill>/tools/modal_telemetry.py --watch <manifest.json>` for app liveness and spend) to confirm containers booted past startup/cache init and are not stuck in 0%-GPU disk sleep.
- [ ] `[GATE]` Keep `TORCHINDUCTOR_CACHE_DIR` and `TRITON_CACHE_DIR` on local NVMe (`/tmp`), never on a network FUSE `modal.Volume` mount (tens of thousands of tiny files over FUSE deadlock GPUs in disk sleep).
- [ ] `[GATE]` Use content-addressed caching (`modal_driver.py` / [INCREMENTAL.md](INCREMENTAL.md)) and upload shared blobs once via `modal.Volume.batch_upload()`.
- [ ] `[OPT]` For expensive GPU waves, run speculative 2-canary + N-main workers in one detached app wired to Tier 3 health audit cancellation.

## Stage 5: GPU and PyTorch tuning

- [ ] `[OPT]` Enable TF32 (`torch.set_float32_matmul_precision("high")`), BF16 AMP on Ampere/Hopper+, and `AdamW(fused=True)`.
- [ ] `[GATE]` Use coarser static shape buckets for CUDA Graphs (e.g., `(16, 32, 48, 64, 96, 128)`, never fine `{8, 12, 16, 24}`).
- [ ] `[GATE]` Confirm `0` graph breaks via `torch._dynamo.explain(...)` and set `TORCHINDUCTOR_FX_GRAPH_CACHE=1`.
- [ ] `[GATE]` **GPU right-sizing & starvation check:** Do not pay H100 rates for small-batch kernel-launch/CPU-bound evals when L40S/L4 runs at the same wall speed (~47% cheaper). Sample 1 Hz NVML utilization + CPU-vs-GPU phase timing (`tools/modal_telemetry.py`) to confirm GPUs are not starved (`mean_gpu_util >= 50%`).
- [ ] `[GATE]` Guard against SDPA `O(N^2)` Math fallback OOMs with micro-batch gradient accumulation and `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
- [ ] `[OPT]` Use contiguous pinned staging buffers (`non_blocking=True`), alive-only packing, fused cuDNN RNNs (`torch._VF.gru`), and zero-sync scalar logging (`torch.stack(...).tolist()`).

## Stage 6: Teardown, auto-land, and retrospective

- [ ] `[GATE]` Verify zero orphaned cloud resources: `python3 <skill>/tools/preflight.py --check-orphans --prefix <app>` exits `0` (or `aws ec2 describe-instances` shows 0 leftover instances).
- [ ] `[GATE]` Land verified wins via `python3 <skill>/tools/land.py --target <branch> --auto-revert --msg "..." --win "..." --tier1 "..." --tier2 "..." --bench-a "..." --bench-b "..."` (add `--tier3 "..."` for sweep/training anomaly audits; enforces `preflight` + Tier 1/2/3 + `ab_bench KEEP` before committing and merging, and auto-reverts + logs dead ends on `NOISE`/`REVERT`).
- [ ] `[GATE]` Record wall time, speedup, spend, remaining budget, and ranked next targets in `RSTACK-COMPUTE.md`, and run `tools/state.py finish`.
- [ ] `[OPT]` For runs > 1 hour, run `python3 <skill>/tools/telemetry.py cache/.telemetry.jsonl` to account for parallel overhead and stragglers in `RSTACK-COMPUTE.md`, and record provider lessons in `~/.config/rstack/accounts.md`.
- [ ] `[OPT]` **Field Leaderboard & feedback loop:** If this run achieved a notable measured speedup or uncovered a trap/pattern not yet in `rstack-compute`, ask the user once if they want to submit a sanitized win (zero project names, paths, or credentials) to the [Field leaderboard](FIELD-LEADERBOARD.md).
