# Symptom-to-pattern diagnosis matrix

Start with `python3 <skill>/tools/doctor.py` and `python3 <skill>/tools/profile.py -- <script>`. Find your symptom below and jump straight to the exact pattern and verification gate.

| Symptom in profiler, telemetry, or logs | Root cause | Jump to pattern / tool | Typical gain | Verification gate |
| --- | --- | --- | --- | --- |
| Unfamiliar repo; unsure where to start | No baseline or audit yet | `tools/doctor.py --init` | Instant roadmap | `state.py check` + `preflight.py` |
| Hot Python loop (`> 35%` self-time) | Interpreter dispatch overhead | Pattern 13 (C99) or Numba `@njit` | **10x-300x** | `parity.py tolerance` + `ab_bench.py` |
| `sin`/`cos`/`atan2`/`acos` > 10% CPU | Transcendentals in inner loop | Pattern 1 (cosine-space / dot products) | **2x-4x** | `parity.py tolerance` (`rtol=1e-9`) |
| `pow`/`exp`/`log`/`tanh` > 10% CPU | Repeated nonlinearities | Pattern 2 (`static const` LUT / Padé / Horner) | **2x-4x** | `parity.py tolerance` (`rtol=1e-6`) |
| `solve_ivp` / `BDF` > 30% CPU | Stiff ODE run on fast-relaxing cases | Pattern 3 (analytical `tau` fast path + fallback) | **5x-10x** | `parity.py tolerance` (`rtol=1e-6`) |
| Cholesky / `inv` slow on large state, small obs | Primal $O(n^3)$ inversion | Pattern 4 (Rodgers dual $G = I + J S_a J^T$) | **25x-55x** | `parity.py tolerance` (`rtol=1e-8`) |
| `float32` subtraction loses digits | Catastrophic cancellation (`L - seen`) | Pattern 5 (backward suffix accumulation) | **10x-100x** accuracy | `parity.py tolerance` vs FP64 ref |
| $O(N^2)$ pairwise distance/collision loop | Quadratic all-pairs scan | Pattern 6 (AABB sweep-and-prune) or `scipy.spatial.cKDTree` | **2x-50x** | Exact deterministic pair order |
| C/C++ loop cache-miss bound on big structs | Array of Structures (AoS) cold fields | Pattern 7 (32B-aligned SoA) + Pattern 8 (compaction) | **1.2x-3x** | `ab_bench.py` (`KEEP`) |
| NumPy/PyTorch high RAM & copy time | Fancy-indexing copies (`arr[:, idx]`) | Pattern 9 (zero-copy `slice()` views) | **4x-12x less RAM** | `0.0` numerical diff |
| Multi-threaded C++ allocator contention | `std::deque` / heap allocs in step | Pattern 10 (pre-allocated flat arena / ring) | **2x-7x** | Tier 1 wind-tunnel invariants |
| Upstream source files cannot be edited | Fingerprint / design-branch lock | Pattern 17 (`install()` / `uninstall()` wrapper) | **2x-10x** | Restoration parity test |
| C++ builds fine on Mac, fails on Linux cloud | ARM-only intrinsics / warnings | Pattern 18 (`preflight.py --check-cpp`) | Saves cloud cycles | `x86-64-v3 -Werror` exit `0` |
| Python `GRUCell` / `LSTMCell` slow on GPU | Sequential Python kernel launches | Pattern 20 (fused cuDNN `torch._VF.gru`) | **10x-14x** | `0.0` `state_dict` / fwd diff |
| H100 spends 35-70% wall time compiling | Fine token buckets + Dynamo limit `8` | Pattern 19 (coarse buckets + `cache_size_limit=64`) | **-25% to -60% GPU-min** | `torch._dynamo.explain` (`0` breaks) |
| CUDA OOM with custom `attn_mask` | Silent $O(N^2)$ Math SDPA fallback | Pattern 21 (micro-batch grad accum + `expandable_segments`) | **3x-4x less VRAM** | Exact gradient parity (`< 1e-6`) |
| GPU rollout stalled on host syncs | Per-step `.item()` / `.cpu()` calls | Pattern 23 (pinned DMA + `torch.stack().tolist()`) | **1.5x-3x** | `ab_bench.py` (`KEEP`) |
| Cloud GPUs stuck at 0% util after launch | Inductor/Triton cache on FUSE `/vol` | Pattern 24 (local NVMe `/tmp` + atomic tarball + 60s liveness) | **15 s** boot vs hang | `preflight.py` + `nvidia-smi` check |
| H100 GPU util < 50% on small-batch eval or rollout | CPU thread starvation or kernel-launch bound | `tools/modal_telemetry.py` (1 Hz NVML + `L40S` right-size + full CPU threads) | **-47% USD**, **2x-10x** speed | `modal billing report --show-resources --json` |
| Modal run dies when laptop sleeps / DNS drops | `.map()` cancels on client disconnect | Pattern 25 (`app.run(detach=True)` + `.spawn()` + manifest) | 100% survival | `modal app list` check |
| Modal containers hit 900s heartbeat timeout | `fork()` inside container deadlocks | Pattern 28 (`CORES=1.0` or threads + `threadpool_limits(1)`) | 0 deadlocks | `preflight.py` exit `0` |
| Expensive GPU wave fails silently on subtle bug | Unit tests missed collapse / stalls | Pattern 26 (speculative 2-canary) + Pattern 30 (Tier 3 audit) | **55-70% USD saved** | `call.cancel(terminate_containers=True)` |
| Modal slower than laptop (`< 1x` speedup) | Coarse job (`<= 8` tasks) on slow vCPUs | `tools/price.py` local-vs-cloud crossover | Faster at `$0` | `price.py` recommendation |
| Long tail: last 10% takes half the wall time | Stragglers / big units at end | Pattern 35 (largest-first + shrinking chunks) + `telemetry.py` | **1.5x-2x** wall | `straggler_ratio <= 2.5` |
| Multi-GB CSV/JSON load dominates task time | Text parsing bottleneck | Parquet/`zstd`/`.npz` + `np.memmap` | **20x-50x** load | `parity.py tolerance` |
| Monte Carlo parity fails on single seed | Chaotic divergence across arch/FMA | Pattern 29 (`parity.py welch` 2-stage `N=64 -> 256`) | Zero false fails | `|z| <= 2.5` |
| Fleet controller tick doubles; new tasks starved | Retries outrank fresh tasks; no collector backoff | [TUNE.md](TUNE.md) §7 (priority order + exponential backoff) | **2x** faster ticks | Queue position + tick latency log |
| Worker rollouts hang or fail setup at scale | `flock` inherited FD leak or `ln -s` dir collision | `tools/preflight.py` (`exec 9>&-` / `ln -sfn`) | Zero stuck rollouts | `preflight.py --strict` exit `0` |
| Verifier builds slow; worker disks hit >75% full | Cold full-tree builds + unpruned `/tmp` & baseline diffs | [INCREMENTAL.md](INCREMENTAL.md) §6 + [REMOTE.md](REMOTE.md) §3 | **5-8x** builds, **-80%** bloat | Clean rebuild every 10th publish |
| Hand-rolled Python solver/search stalls for minutes | Reinvented wheel instead of compiled library or submodel | [CHECKLISTS.md](CHECKLISTS.md) Stage 1 (`gmpy2`/Rust/SAT/8B submodel) | **100x-600x** | `parity.py tolerance` + `ab_bench.py` |
| Background rollouts die silently mid-flight | Spawned from `systemd` `Type=oneshot` (`KillMode=control-group`) | [REMOTE.md](REMOTE.md) §7 (persistent daemon or `KillMode=process`) | Zero silent kills | Live status + `.ready` timestamp |
| Long-running worker VMs hit swap/OOM over hours | Leaked background agent/compiler daemons | [TUNE.md](TUNE.md) §7 (periodic reaper + `/proc/<pid>/cwd`) | `2 GB+` swap freed | `free -m` + active proc audit |
| Swarm orchestrator token burn grows over days | Unbounded `handoff.json` / log / `DEAD_END` graph bloat | [REMOTE.md](REMOTE.md) §7 (rolling 60-job window + archive rotation) | **`-91%` context tokens** | `ls -lh` state/handoff files |
| Deployed fast submodel or burst tool gets 0 agent calls | Multi-step JSON/polling/splicing friction buried in prompt | [REMOTE.md](REMOTE.md) §7 (1-line auto-verifying CLI + top-of-prompt rule) | Turns 0% -> default use | Live call counter > 0 |
| Steady-state 8B-32B serverless GPU bill explodes (`$500+/day`) | Continuous fleet paying serverless markup on bandwidth-bound BF16 | [REMOTE.md](REMOTE.md) §7 (FP8 + 4x packing -> multi-provider spot GPU broker) | **4x** serverless, **14x** broker | Speculative 5-GPU `$/tok` sweep |
| Long vLLM/LLM calls fail at `100 s` with HTTP 524 | Cloudflare/HTTP proxy idle timeout on non-streaming responses | [REMOTE.md](REMOTE.md) §7 (`stream=True` SSE + direct public `IP:port` TCP) | `0` 524 timeouts + instant abort | End-to-end 240 s stream test |
| Fleet controller stalls 3-5 min between dispatch ticks | Long synchronous per-job hook + tiny controller thread pool | [REMOTE.md](REMOTE.md) §7 (cap hooks `<= 45 s`, pool `>= 32`, pause/resume resets) | **110-200** live agents | Tick duration telemetry `< 15 s` |
