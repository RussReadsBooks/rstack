# Field Leaderboard and Success Stories

## Field Leaderboard (user-submitted wins)

Ran `rstack-compute` on your own workload, ported legacy Fortran/Python/MATLAB to a GPU, or uncovered a cloud or compiler trap that belongs in `tools/preflight.py` or the 30-pattern cookbook?

**[Submit your sanitized win, runbook, or pattern ->](https://github.com/RussReadsBooks/rstack/issues/new?template=rstack-compute-field-report.md)** (or let your agent draft and submit a [field report](FIELD-REPORT.md) after you review it). Verified measured wins get credited here by GitHub handle!

| Contributor | Workload | Before | After | Measured gain & spend | What `rstack-compute` did |
| --- | --- | --- | --- | --- | --- |
| *(Be the first!)* | Submit a measured before-and-after win or sanitized `RSTACK-COMPUTE.md` runbook via the link above. | - | - | - | Featured here with your GitHub handle (or anonymous) and folded into future versions of the skill. |

---

## Success Stories (Russell Newman)

These 72 measured before-and-after wins are Russell Newman's own runs that built `rstack-compute` 1.0, anonymized to remove project names, dates, file paths, and private data. Together they show what happens when an autonomous Level 4 compute orchestrator works down the fine-tooth-comb ladder behind three-tier parity gates.

## Headline numbers at a glance

- **Up to `326x` single-core speedup** (scripting language to C++20 FP64 + SoA + PGO/LTO + NEON SIMD, `$0` local)
- **Up to `227x` Jacobian & radiative-transfer speedup** (C99 + Apple Accelerate BLAS + backward suffix accumulation, `$0` local)
- **Up to `~50,000x` effective sample throughput** (1-core laptop to 50 cloud L40S GPUs: a 9-month job finished in an afternoon)
- **`57x` to `74x` faster neural policy evaluation** (`202-265 s` on cloud CPU down to `3.57 s` on CUDA-Graphed H100)
- **`18.2x` faster single-step GPU inference** (`9.08 ms -> 0.50 ms` via CUDA Graphs) and **`13.8x` faster RNN BPTT** (`21.33 ms -> 1.55 ms` via fused cuDNN)
- **`$0.56` to `$1.04` per million simulation trials** on Modal CPU bursts (`1.58M` trials run with zero orphaned containers)
- **`55%` to `70%` GPU spend saved automatically** on two separate runs via speculative 2-canary health gating

---

## 1. Algorithmic and mathematical breakthroughs

Attacking the math before adding hardware consistently produced the biggest wins at `$0` spend.

| # | Workload | Before | After | Measured gain | What changed |
| --- | --- | --- | --- | --- | --- |
| 1 | **Optimal estimation Cholesky** | Primal matrix assembly + `dpotrf`/`dpotri` | Exact Rodgers dual (data-space) formulation on $G = I + J S_a J^T$ | **25x-55x** (`84,375 sets/s`), **20-500x tighter accuracy** (`1.5e-8`) | Never inverts near-singular prior covariance; every submatrix has eigenvalues $\ge 1$ with zero rescaling cost. |
| 2 | **Multi-angle radiative transfer** | 1 simulation per observation angle | Shared photon path serving all 33 angles at once (local estimate) | **33x** useful samples per photon | Algorithmic reformulation before any GPU or cluster scaling. |
| 3 | **Limb-emission Jacobian** | `~700 s` Python (`float32` `L - seen` cancellation) | `3.08 s` C99 + backward suffix accumulation + precomputed `inv_k_shell` | **227x faster** + eliminated `3.48e-5` cancellation error | Cut transcendentals per step from 10 to 2, used FOV linearity (`58` rows vs `122` rays) and dense BLAS `sgemm`. |
| 4 | **2-axis gimbal & attitude control** | Iterative trig / `atan2` / full 3D RK2 with duplicate stage | Closed-form 2-axis zero-roll solver + unit-circle `fastAtan2Unit` (`<= 2.5e-12 rad`) + 4-term Taylor exp-map | **-11.7%** full-engine runtime (9/9 presets) | Eliminated `atan2`, `acos`, `exp`, and redundant `sqrt` calls on every substep while keeping FP64 parity. |
| 5 | **Control logic & lookup tables** | Multi-step interpolation with per-step `pow`/`asin`/`tan`/`cos` | Closed-form expressions + hoisted `static const` lookup tables + Padé `tanh` + Horner quartic | **3x-4x** on hot control paths (`-5.2%` to `-18.0%` full sim) | Removed transcendental calls from inner control loops; verified bit-exact or `<= 1e-12` parity. |
| 6 | **ODE steady-state solver** | 10 s `solve_ivp(..., method="BDF")` fallback whenever `tau > 0.05 s` (80% of CPU) | Direct linearized analytical ceiling raised to `tau <= 0.35 s` (`exp(-10/0.35) = 3.9e-13`) + LRU memoization | **7.89x** (`27.86 s -> 3.53 s`) | Matched BDF to `5e-8 - 3e-7` relative difference while preserving BDF fallback above `0.35 s`. |
| 7 | **Dense mid-air collision loop** | $O(N^2)$ pairwise scan (~29% of 6v6 CPU time) | 3D AABB reject + X-axis sweep-and-prune sorted by `(i, j)` | **2.12x** full 6v6 simulation (`1,858 ms -> 875 ms`) | Preserved exact deterministic pair ordering while eliminating quadratic scaling. |
| 8 | **Block-structured normal matrix** | Full `(110000, 699)` Jacobian and gain allocations + 3D `np.einsum` | Active-height BLAS matmuls + batched zero-copy `dsyrk` + block-diagonal jitter + LAPACK Cholesky | **12.0x faster** (`3.01 s -> 0.25 s`), **12x less RAM** (`3.0 GB -> 0.25 GB`) | `max_rel <= 4.9e-12` parity; also eliminated `M - I` cancellation error. |
| 9 | **Co-evolutionary & Pareto search** | Full-fidelity evaluation on every candidate | 2-stage Successive Halving multi-fidelity screening + exact lower-bound pruning | **2.17x-2.70x** search speedup | Converged to identical OOS Nash and Pareto knees at full fidelity. |
| 10 | **Combinatorial candidate warm-up** | 17 separate Python slices/matmuls per candidate (`1,520` candidates x `6` scenarios) | Precomputed stacked matrix running 1 BLAS matmul per candidate | **63x faster** (`37.04 s -> 0.59 s`) | Exact numerical agreement across the full combinatorial search space. |

---

## 2. Compiled kernels, SIMD, and memory layout

Once the math was clean, compiling hot loops and fixing memory layout unlocked another 10x to 300x locally at `$0`.

| # | Workload | Before | After | Measured gain | What changed |
| --- | --- | --- | --- | --- | --- |
| 11 | **3D engagement physics engine** | `4,208 ms` / run (1-core JS) | `13.0 ms` / run (C++20 FP64 + 2-pass PGO + LTO + NEON) | **326.8x** single-core; **`1,600 runs/s`** on 14 local cores (`$0`) | 32-byte aligned SoA kinematics, O(1) dry-entity elision, lazy dirty-flag mounts, verified via 2-stage Welch z-test. |
| 12 | **Monte Carlo optical ray tracer** | Pure Python loop | Compiled C99 kernel across 18 local cores | **189.2x** local speedup | Enabled 206-candidate automated geometry sweeps in `16.6 s` locally. |
| 13 | **Gas-cell forward model & Jacobian** | `27.45 s` forward / `~150 s` Jacobian | `0.365 s` forward / `1.684 s` Jacobian | **75x-90x** local speedup | L1/L2-tiled C99 + pthreads + Apple Accelerate (`vvexpf`, `cblas_sgemm`). |
| 14 | **Spectroscopy absorption & sky RT** | `>20 s` absorption, `14.6 s` dual-sideband RT | `1.18 s` absorption, `1.0 s` dual-sideband RT | **14.6x-18x** (`max_abs = 8.5e-14 K`) | Auto-compiling C99 + pthreads with `NO_ACCEL=1` pure-Python fallback, Voigt core filtering, atomic cache writes. |
| 15 | **Embedded micro-MLP inference** | Scalar fallback on Linux `x86-64-v3` containers | Register-tiled 6x8 and 6x16 AVX2+FMA & ARM64 NEON SoA GEMMs | **1.57x-1.67x** kernel speedup (`2.37x` full evolution loop) | Widened batch chunking to fill 8/12/16-wide SIMD lanes across both macOS ARM64 and Linux H100 containers. |
| 16 | **Dead-entity zombie compaction** | 49-63% dead entries scanned every substep | In-place compaction above 6/32 entries + O(1) active watermarks | **+23.4%** C++ throughput (`273k -> 337k steps/s`, bit-exact) | Eliminated wasted iterations while keeping exact entity order. |
| 17 | **Zero-copy folding & chunked MC** | Fancy integer-array indexing + `512 x 8192` full gamma array | Zero-copy forward/reverse slices + 16-row L2-friendly chunks | **9.7x faster**, **4.1x-13.5x less RAM** (`190.7 MB -> 14.1 MB`) | Eliminated 76 `ascontiguousarray` copies per call and preserved exact PCG64 RNG streams (`<= 1.12e-12`). |
| 18 | **Flat rewind ring for RL bursts** | Single-threaded `std::deque<Sim>` heap allocations (`40.4 ms` / `62.5 ms`) | Pre-allocated parallel flat rewind ring + parallel `fork`/`restore` | **7.15x** faster C++ `step_packed` (`62.47 ms -> 8.74 ms`) | Zero heap allocations during counterfactual bursts; unused agent slots skipped after reset. |

---

## 3. PyTorch, CUDA Graphs, and H100 GPU acceleration

Profiling real H100 training and evaluation waves exposed Python dispatch, dynamic shape recompilation, and memory-transfer bottlenecks that cut GPU bills by over half.

| # | Workload | Before | After | Measured gain | What changed |
| --- | --- | --- | --- | --- | --- |
| 19 | **Single-step policy `act()` (H100)** | `9.083 ms` eager BF16 (`B=96, L=8`) | `0.500 ms` (`reduce-overhead` CUDA Graph) | **18.2x** (`5.21x` default compile, `2.30x` eager cleanup) | Removed Python `Categorical`/`Normal` objects, elided unused heads, fused tensor math, gated `0` Dynamo graph breaks. |
| 20 | **Recurrent GRU BPTT (`T=48, B=96`)** | `21.33 ms` (48 sequential Python `GRUCell` calls) | `1.55 ms` (done-segmented fused cuDNN `torch._VF.gru`) | **13.8x** (zero weight/checkpoint key changes) | Exact done-boundary segmentation with zero `state_dict()` modifications. |
| 21 | **60-game neural evaluation** | `202-265 s` on 2-CPU cloud container (`20.44 s` eager H100) | `3.57 s` on CUDA-Graphed H100 | **57x-74x** vs CPU (`5.7x` vs eager H100) | Amortized 19 s one-time graph warmup across all 16-32 wave pairs in one container. |
| 22 | **End-to-end H100 RL training update** | `3,568 ms/upd` (`1,291 env-steps/s`, `$3.46`/run) | `1,062 ms/upd` (`4,339 env-steps/s`, `$1.27`/run) | **3.36x** steady-state (**2.73x** wall incl. compile, **-63% USD**) | Combined CUDA Graphs, cuDNN GRU, pinned contiguous DMA, overlapped critic encoding, and fused `AdamW`. |
| 23 | **Dense 6v6 H100 training wave** | `7,157 ms/upd` (`71.6 min`, `$6.36`/worker) | `3,753 ms/upd` (`39.3 min`, `$3.49`/worker) | **1.91x** (**~$28.70 saved** per 10x H100 wave) | Single-pass H100 `micro_cap`, TF32 + BF16 AMP, zero-sync GPU loss accumulation. |
| 24 | **Eliminating mid-run CUDA-Graph stalls** | Fine token buckets `(8,12,16,24,...)` caused 38-71% of H100 wall time in recompiles (`80-247 s`/container) | Coarser CUDA-Graph buckets `(16,32,48,64,96,128)` + unified `aux`/`noaux` compiled graphs | **60-120 s saved per H100 container** (-20% to -35% GPU-min) | Removed 15-20 s duplicate Inductor compile per container and mid-run `15-27 s` shape-change spikes. |
| 25 | **Compact single-slot & sparse alive-only RL** | Fixed 6-to-12 agent slots (`act=8-17%`), full dense Transformer/PPO passes | Compact 1v1/sequential-slot packing (`act=98-100%`) + sparse alive-only `evaluate_actions` | **2.36x** counterfactual RL BPTT (`200.5 ms -> 85.1 ms`), **6x-12x smaller buffers** | Enabled static `B=N` CUDA-Graph capture across rollout, opponent, and counterfactual rollbacks with `0.0` forward diff. |
| 26 | **Deduplicated critic & zero-sync transfers** | Per-agent critic encoding + 22 GPU-to-CPU `.item()` syncs/step + fancy-index copies (`1.55 GB/upd`) | Per-env `encode_god()` + 1 fused pinned D2H transfer + zero-copy `slice()` views | **3x-12x** less critic work, **2.49x** local MPS speedup (`7.36x` PPO) | Eliminated `360 ms/upd` NumPy copy wall and up to `384` per-microbatch `.item()` syncs. |

---

## 4. Cloud fan-out, Modal bursts, and cost engineering

Renting cloud machines only where parallelism beats local silicon turned multi-day and multi-month jobs into minutes for pennies to dollars.

| # | Workload | Before | After | Measured gain & spend | What changed |
| --- | --- | --- | --- | --- | --- |
| 27 | **1-trillion-photon catalog build** | ~9-10 months on 18-core laptop (or ~25 years serial) | ~4.5 hours on 50 cloud L40S GPUs (`~60M photons/s`) | **~50,000x** effective sample rate (`$333` total GPU) | Combined local-estimate algorithm (`33x`) + GPU kernel (`1,700x`) + 50-GPU fan-out. |
| 28 | **1.58M-trial Modal CPU bursts** | Hours locally | `304k` trials in `68.9 s` (`4,419 runs/s`); `1.58M` trials across 5 campaigns | **`$0.56-$1.04` / 1M trials** (`$2.03` total, `0` orphans) | Compiled `g++ -march=x86-64-v3 -flto` on `cpu=8.0` containers running **16 SMT workers** (`1.97x` faster/cheaper than 8 workers), `scaledown_window=10s`. |
| 29 | **Monte Carlo tolerance & manifold sweeps** | `38.3 min` / `16.1 min` / `6.8 min` locally (16-17 cores) | `7.0 min` / `4.2 min` / `3.1 min` on 120-201 Modal containers | **2.18x-5.48x** wall speedup for **`$0.13-$0.53`/stage** | `chunk=25`, `1.4-1.5 s` median container startup, content-addressed unit cache, `threadpoolctl(1)`. |
| 30 | **Parallel cloud payoff matrix evaluation** | `~34 min` sequential local MPS evaluation | `~1 min` on `36 x 2` Modal vCPUs (`$0.06`) | **~30x** faster for six cents | Uploaded shared checkpoints once via `Volume.batch_upload` instead of duplicating `72 MB x 10` over RPC. |
| 31 | **L40S + local eval -> H100 + CPU-burst campaign** | `~97 min` wall, `~$26` cloud (`~$511` total cost at `$300/hr`) | `27.6 min` wall, `$14.10` cloud (`$152` total cost) | **3.5x faster wall, -46% cloud USD, -$359 total cost** | Switched to `10 x H100` single-pass microbatching + parallel Modal CPU-burst Nash evaluation + automated Round 2 consolidation. |
| 32 | **Warm-image cloud fan-out** | `171.4 s` cold image build + run (`18.9M` rays) | `13.6 s` warm image (`1.39M rays/s`, `$0.00094`) | **12.6x** faster repeat launch | Layered code last on the Modal image so edits rebuild nothing. |
| 33 | **Local C outrunning AWS staging** | Planned 6.5 GB S3 upload + EC2 fleet boot | Local C99 + Accelerate finished all 17 heavy retrievals first | **`$0.00` AWS spend**, 0 EC2 instances launched | Cleaned up S3 staging prefix automatically once local speedups beat cloud staging time. |
| 34 | **Honest local-vs-cloud crossover** | Sent `<= 8` coarse serial tasks to Modal (`48.5 min` vs `31.6 min` local) | Measured **0.65x** on Modal, moved coarse jobs back to local Apple Silicon | **Saved 17 min/run + `$0.40`/run** | Proved modern local cores are ~3.5x faster than cloud vCPUs; keep `<= 8` unsplit tasks or `< 40` short units local. |

---

## 5. Bugs, OOMs, regressions, and silent failures caught automatically

Half the value of `rstack-compute` is what it refuses to ship or stops before burning money.

| # | Failure mode caught | How `rstack-compute` caught it | Impact |
| --- | --- | --- | --- |
| 35 | **Entropy explosion & physics blind zone on `10 x H100`** | Speculative 2-canary workers finished first, tripped Tier 3 `physics_audit.py`, and called `call.cancel(terminate_containers=True)` on all 8 main workers | **Saved 55-70% of GPU spend twice**, catching silent bugs that passed every unit test. |
| 36 | **43.8 GiB CUDA OOM on update 1** | 10-update live L40S calibration smoke test (`$0.05`) caught differentiable `attn_mask` silently forcing PyTorch `O(N^2)` Math SDPA fallback | Fixed to `< 12 GiB` peak VRAM via exact micro-batch gradient accumulation + `expandable_segments:True` before launching a `$15+` wave. |
| 37 | **Scale-only `fork()` heartbeat deadlock** | 2,400-scene Modal battery hit random 900 s heartbeat timeouts (invisible at 16 scenes) from forking inside containers running Modal's network threads | Banned `fork()` inside Modal containers in `modal_driver.py` and `CHECKLISTS.md`. |
| 38 | **Silent dropped inputs in `Function.map`** | Runs hung at `79/80` with 0 containers for 14+ minutes without raising an exception | Added stall watchdog + automatic single-unit resubmission + explicit `LOST:` tracking. |
| 39 | **Laptop DNS drop at minute 49 of a GPU wave** | Switched from `.map()` (which cancelled a `$4.25` run on disconnect) to `app.run(detach=True)` + `.spawn()` + spawn manifest JSON | Next wave survived a mid-run DNS blink at 49 min with zero interrupted containers and 5/5 checkpoints saved. |
| 40 | **FP32 precision failure before GPU porting** | Ran Tier 2 precision gate (`spotrf`/`spotri`) on ill-conditioned matrix (`cond ~ 1.6e6`) | Caught `3.24e-2` relative error (failed `1e-3` gate) in seconds, avoiding a wasted GPU port. |
| 41 | **I-cache and outlining regressions** | Interleaved 3-rep identical-seed A/B benchmarks (`ab_bench.py` discipline) | Immediately caught and reverted `+16 KB` inline `fastAcos`, `+2.31%` `noinline` outlining, `+1.61%` struct growth, and `+15%` MPS `torch.cat` regressions. |
| 42 | **Fixed-seed report reproducibility** | Agent found an `18x` Monte Carlo speedup (`75 ms -> 4 ms`) that kept identical statistics but altered a specific fixed-seed draw cited in a committed report | Stopped and flagged the trade-off to the user instead of silently invalidating published numbers. |
| 43 | **6x H100 FUSE disk-sleep hang** | Live container check caught all 6 H100s stuck in disk sleep copying tens of thousands of tiny Inductor/Triton cache files off a network FUSE volume | Switched compile caches to local NVMe (`/tmp`), cutting boot to `15 s` with active GPU memory, and added a deterministic lint rule in `preflight.py` plus a 60-second GPU liveness gate. |

---

## 6. Zero-edit acceleration and test-suite speedups

| # | Workload | Before | After | Measured gain | What changed |
| --- | --- | --- | --- | --- | --- |
| 44 | **Zero-edit runtime accelerator** | Upstream source files locked to preserve committed fingerprints | Reversible `install()` / `uninstall()` runtime patch + full restoration test | **7.89x** tune / **1.60x** sim with **0 edits** to upstream package | Passed `rel=1e-6, abs=1e-9` parity across 7 topologies. |
| 45 | **Physics & unit test suites** | `>15 min` JS suite; `48.05 s` Python physics suite; `56 s` C++ wind tunnel | `< 16 s` JS; `4.58 s` Python; `14 s` C++ (117+ tests) | **4x to >56x** faster feedback | Fast Tier 1 suites let the orchestrator iterate dozens of times per hour. |
| 46 | **Automated 100-seed anomaly scanner** | Manual visual inspection of episodes/logs | `22.7 s` local headless audit checking 7 hard gates across 8 scenarios (`$0`) | Caught **7/8 physics defects** and **99% policy collapse** in 23 seconds | Wired directly into Tier 3 verification and speculative cloud canary gates. |
| 47 | **GPU right-sizing for small-batch eval** | `H100` (`$5.68/hr` w/ CPU+RAM) for `B <= 64`, `7.8M`-param eval containers | `L40S` (`$3.00/hr` w/ CPU+RAM) at identical wall-clock speed | **-47% cloud eval spend** | Proved small-batch inference was kernel-launch and CPU-step bound, not H100 Tensor Core bound, via 1 Hz NVML + built-in Modal billing telemetry. |
| 48 | **GPU starvation & distillation speedup** | `num_threads=4` on 16-core containers, raw `L=128` tokens, per-head `.cpu()` syncs (`609.5 ms`); sweep `11.06 s` | `num_threads=16`, TF32 + `inference_mode()` + BF16, 1-sync fused transfers, active-token trimming (`218.4 ms` / `60.1 ms`); sweep `5.98 s` | **2.79x-10.13x** distillation, **1.85x** bit-exact sweep | Eliminated H100 CPU starvation and disabled unused teacher/global-state outputs during evaluation. |
| 49 | **Native GEMM, PCH verification & tarball cache** | Scalar inference GEMM, uncached C++ test builds, loose FUSE compile cache | Vectorized native GEMM, precompiled headers (PCH) + build cache, single atomic `.tar` compile cache on cloud Volume | **13.6x** native GEMM, **2.9x** faster C++ verification | Solved persistent cloud compile caching with 1 tarball transfer instead of 30,000 tiny FUSE files. |
| 50 | **24-worker formal-verification cloud swarm** | Local laptop proof checks and sequential evidence downloads | Pre-baked verification cache files in cloud sandboxes, isolated checks, parallel evidence fetch | **24x parallel research swarm** with zero laptop credential leakage | Separated sandbox execution from LLM credentials via dedicated scoped tokens. |
| 51 | **Distributed verifier & integration pipeline** | Cold rebuilds (`145-162 s`, nearing `500 s` timeout) + serial `90-180 s` polling (`10-15/hr`) | Commit-keyed incremental build cache (clean rebuild every 10th publish), pre-built worker release caches, 3-5 concurrent integrators on `15 s` loop, batched rollouts | **5-8x faster verifier builds** (`~20 s`), **4-6x integration throughput** (`60-100/hr`) | Eliminated redundant full-tree recompiles and per-commit full-fleet rollouts. |
| 52 | **Multi-VM compute fleet scheduling & right-sizing** | `default` VMs 25-55% slower/dollar (`45-58` vs `75-80` reports/unit), 83 retries starving priority tasks, collector tick `27 s -> 58 s` on 1,070 timeouts | Ranked fresh priority tasks ahead of retries, added exponential backoff + cache exclusions on collector, standardized on `large` VMs | **2x faster controller ticks**, **25-55% higher output/dollar** | Fixed queue priority inversion, RAM/build-lock contention, and unbacked-off failure polling. |
| 53 | **Fleet checkpoint diffing & `/tmp` cache hygiene** | Diffing against initial baseline committed `30,351` duplicate files (`1.0 GB`); orphaned `/tmp` dirs ate `11-30 GB/VM` (79% full) | Diffed each worker against its release commit and pruned orphaned `/tmp` + old build caches | **80-90% smaller checkpoints**, **~150 GB reclaimed** | Prevented git/archive bloat and disk-full worker crashes across long multi-day runs. |
| 54 | **Worker VM shared native math/SAT runtime** | Workers built per-job `/tmp` venvs or fell back to pure Python (`240 s` factorization stall) | Pre-baked one shared `/opt/` runtime (`gmpy2`, `numpy`, `scipy`, `sympy`, `ortools`, `z3`, `g++ -O3`, PARI/GP) on all worker VMs | **600x speedup** (`240 s -> 0.4 s`), zero per-job venv setup | Eliminated pure-Python fallback traps and repeated package installs. |
| 55 | **Multi-account quota pooling & per-account cooldowns** | Fleet sat 100% idle `10.87 hr` (`48.0%`) burning `~$7.46/day` at load `0.00` on one global cooldown map | Split workers across independent accounts with per-account cooldown tracking and automatic fallback | **Eliminated 48% idle blackout**; sustained **104-122 workers** (`108 reports/hr`) | Decoupled provider quota windows so one account's cooldown never halts the entire fleet. |
| 56 | **Shell launcher symlink & `flock` FD-leak hotfix** | `ln -s` directory collision + backgrounded child inheriting open `flock` FD hung rollouts and failed `578` jobs | Replaced with `rm -rf` + `ln -sfn` and explicit lock-FD closure before backgrounding | **Recovered 578 failed jobs** (`0` errors on next 91-job wave) | Caught and permanently eliminated two silent POSIX shell traps in distributed release rollouts. |
| 57 | **Hardlink `cp -al` cache seeding & `tar --exclude` staging** | Ext4 byte-copy cache seed (`6.42 s`) + `cp -R && rm -rf` staging (`3,124 ms`, `2.5 GB` wasted writes/launch) | Same-FS hardlink `cp -al` (`0.19 s`) + `tar --exclude` (`56 ms`) | **33x faster cache seed**, **55.8x faster staging**, `18-20 GB/VM` saved | Eliminated redundant byte-copies and disk bloat across every worker launch. |
| 58 | **Pre-baked shared toolchain + dependency cache** | `15-36 min` / `12-17 GB` per-job toolchain redownload storms across workers | Staged one shared toolchain + prebuilt cache per VM, seeded via `cp -al` (`267 ms`) | **165x faster warm build** (`36 min -> 13.1 s`) | Stopped every worker job from redownloading and rebuilding the same base library. |
| 59 | **Direct topological compiler waves bypassing build-tool graph scan** | `23.72 s` incremental verify (`8.4 s` spent scanning `20,319` build-graph jobs) | Direct parallel-wave compiler invocation + overlapped verify/audit | **1.84x faster incremental verify** (`23.72 s -> 12.90 s`, exact parity) | Bypassed build-system graph overhead on cached incremental hot paths. |
| 60 | **Verifier-side one-time trace sync + prebuilt delta shipping** | 5+ worker VMs each ran redundant `6-10 min` recompiles (`22.1 s` baseline rollout, `3-4 GB` RAM spikes) | Synced build traces once on verifier and shipped a `946 KB` prebuilt delta | **5.3x to 75x faster rollouts** (`0-8 s` cache hits, zero RAM spikes) | Computed build metadata once centrally instead of N times across worker VMs. |
| 61 | **Persistent `(path, size, mtime_ns)` fingerprint cache + duplicate pre-filter** | Full `1,448`-file canonical scan (`0.947 s`) + redundant LLM selector launches on duplicate bodies | Cached fingerprints by `(rel, size, mtime_ns)` + zero-token duplicate pre-filter | **10.2x faster scan** (`0.947 s -> 0.093 s`), zero duplicate selector tokens | Eliminated redundant file hashing and wasted selector calls. |
| 62 | **Module-header scan, delta-source cache, inline base64, & SSH `ControlMaster`** | Global `350k`-symbol scan (`9.20 s`), `1.34 s` file uploads, `1.71 s` SSH/git ops | Direct module-header iteration (`5.86 s`), inline base64 `<= 48 KB`, SSH multiplexing (`0.60 s`) | **`-36.4%` verify**, **2.85x faster SSH/git ops** | Cut four separate RPC and metadata bottlenecks in one pass. |
| 63 | **Clean-build cadence floor & parking idle quota-locked VMs** | Clean rebuild every 40 merges burned `38%` of verifier time; 8 quota-locked VMs burned idle USD | Raised to `CLEAN_INTERVAL=100` + `2 h` age floor; parked 8 idle VMs (1 canary live) | **-71% clean-build downtime** (`38% -> 11%`), **-54% VM burn** (`~$0.50/hr` saved) | Tuned hygiene cadence and fleet parking to match actual burst and quota windows. |
| 64 | **`git ls-tree` blob SHA-1 dedup, daemon reaper, & `systemd` oneshot fix** | `~110k` duplicate checkpoint files per `1.5 h`; `100+` leaked daemons filling `2 GB` swap; `KillMode=control-group` killing rollouts | Blob SHA-1 dedup (`-99%`), periodic daemon reaper + `/proc/<pid>/cwd` cleanup, persistent rollout daemon | **99% smaller checkpoints**, `0` OOMs, `0` silently killed rollouts | Hardened a 24/7 multi-VM swarm against slow memory, disk, and process leaks. |
| 65 | **Serverless GPU domain submodel with Volume-cached 8B weights** | Frontier LLM tokens spent on inner-loop tactic search or slow cold downloads | Deployed 8B specialized prover on serverless L40S with Volume-cached weights (`90 s` scale-to-zero) | **`11.7 s` inference for `$0.0064`/call** (`< 1 cent`) | Offloaded specialized inner-loop calls to a cheap cached submodel. |
| 66 | **Cloud-native 4-hour two-step isolated remote Compute Optimizer** | Manual laptop supervision required to keep a 24/7 remote fleet optimized | Untrusted worker (zero push/deploy keys) emits `summary.json` + `patch.diff`; trusted controller runs allowlist, secret scan, self-healing baseline, and sandbox tests before auto-deploying | **Unattended 24/7 remote self-optimization** with zero credential exposure | Extended `rstack-compute` from local laptops to autonomous remote cloud fleets. |
| 67 | **C++20 rollout planner: `rolloutMode` fast-clone + LPT 2D `(task, cand)` parallelism** | 64-battle 4-stage exam `225.9 s`; live `B=1` spectator `3.465 s` | Stripped obs/RL/cinema work from rollout clones + LPT-sorted 2D parallel pool over L2-hot scratch | **4.39x exam** (`51.4 s`, `6.43x` S1), **5.66x live `B=1`** (`0.612 s`, 100% bit-exact) | Unlocked full multi-core parallelism even at `B=1` and caught an ASan `-1` OOB bug. |
| 68 | **Zero-GIL C++20/NEON leaf value-net export + PyTorch prefix token trimming** | PyTorch single-leaf `B=1` `0.540 ms`; padded `B=64` batch `8.94 ms` | Pure C++20/NEON forward (`80.8 us`, `err 2e-7`) + trim sequence tokens to `T_valid` (`1.90 ms`, `err 6e-8`) | **6.7x single-leaf** (`80.8 us`), **4.7x batch PyTorch** | Eliminated Python GIL and padding waste for search-loop neural evaluators. |
| 69 | **Multi-stage RAM prewarm cache + skipping unused CPU critic** | UI stage switch `21.6 s` cold miss; unused 8.2M-param critic ran on CPU every 2 steps | Prewarmed 2 hot battles per stage in RAM + skipped unused critic + unlocked 16 threads | **`< 50 ms` UI switch** (`430x+`), **2x faster cold gen** (`21.6 s -> 10.9 s`) | Turned multi-second UI waits into instant RAM hits. |
| 70 | **Verified dead-end catch: Successive Halving on heuristic leaves** | Proposed coarse `16-24 s` heuristic pruning to speed up rollout planning | Tested via interleaved A/B + Tier 2 exam: K/D collapsed `32.0 -> 5.3` and wall time regressed (`66.2 s` vs `51.4 s`) | **Prevented silent accuracy & speed regression** | Kept opt-in disabled by default instead of shipping a flawed heuristic shortcut. |
| 71 | **Swarm handoff-state trimming & dead-end node archiving** | Director `handoff.json` bloated to `450 KB` (`15,769` lines, 240 jobs + full queue); dependency graph hit 80/80 node cap | Trimmed handoff to rolling 60-job window + compact queued entries (`38 KB`) and archived 25 old `DEAD_END` nodes (`80 -> 55`) | **`-91%` orchestrator context tokens** (`450 KB -> 38 KB`), 25 graph slots freed | Prevented silent multi-month context pollution and token-quota burn in long-running swarms. |
| 72 | **One-command CLI wrapper for zero-friction submodel adoption** | Deployed `<$0.01`/call 8B GPU submodel got `0` calls across 15 agents due to JSON + polling + manual-splice friction buried at bottom of prompt | Shipped a 1-line CLI that extracts stubs, calls the serverless GPU, compiles/verifies candidates, and splices the first passing result in place; moved directive to top of prompt | **Eliminated 0%-adoption friction** across all worker VMs | Proved agents take the path of least resistance: wrap specialized submodels in a 1-line auto-verifying CLI. |
