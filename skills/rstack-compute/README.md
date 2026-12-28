# rstack-compute

`rstack-compute` is an [Agent Skill](https://agentskills.io) inside [rstack](../../README.md) for Claude Code, Codex, GitHub Copilot, Cursor, and Gemini CLI. It is an autonomous **engineering compute orchestrator** that makes simulations, parameter sweeps, numerical solvers, and ML/RL training runs orders of magnitude faster on local hardware and rented cloud machines behind strict three-tier verification gates, without cluttering your main design thread.

Unlike prompt-only optimization skills that tell an agent to "make the code faster" and hope it does not break your physics or burn cloud money, `rstack-compute` ships working Python tools (`guard.py`, `state.py`, `ab_bench.py`, `parity.py`, `modal_driver.py`), stage-by-stage checklists, three-tier parity gates, and clone-ready starter templates in one MIT-licensed package.

## What it actually did (headline wins)

Every rule, checklist, and script in `rstack-compute` was distilled from real engineering runs across both **Sprint Mode** (finite jobs: physics simulations, parameter sweeps, ML/RL training) and **Endurance / Swarm Mode** (multi-day autonomous agent fleets and verification pipelines). Here are five headlines; see **[SUCCESS-STORIES.md](SUCCESS-STORIES.md)** for Russell Newman's **72 Success Stories** (ordered by impressiveness) and **[FIELD-LEADERBOARD.md](FIELD-LEADERBOARD.md)** for the community **Field Leaderboard** (where you or your agent can [submit your own sanitized speedup, runbook, or pattern](https://github.com/RussReadsBooks/rstack/issues/new?template=rstack-compute-field-report.md)).

| Workload (anonymized) | Before | After | Speedup & cost | What `rstack-compute` did |
| --- | --- | --- | --- | --- |
| **3D physics & Monte Carlo simulation** | `4,208 ms` / run (1 core) | `13.0 ms` / run (`1,600 runs/s` on laptop) | **326x** single-core (`$0` local); **`$0.56-$1.04` / 1M trials** on Modal CPU | Rewrote hot loops into C++20 SoA + PGO/LTO + NEON SIMD, replaced trig/iterative math with closed-form and lookup tables, and fanned out 1.58M cloud trials behind a 2-stage Welch z-test gate. |
| **Multi-GPU RL & game-theory training** | `3,568 ms` / update, `202-265 s` eval | `1,062 ms` / update, `3.57 s` eval | **3.36x** H100 training, **57-74x** eval, **55-70% spend saved** on caught bugs | Replaced Python GRU loops with fused cuDNN, collapsed fine CUDA-Graph token buckets (which had wasted 38-71% of GPU time in recompiles), added detached `.spawn()` + speculative 2-canary health gating. |
| **Radiative transfer & optimal estimation** | `~700 s` Jacobian, `37.0 s` warm-up | `3.08 s` Jacobian, `0.59 s` warm-up | **63x-227x** (`$0` cloud spend) | Switched to Rodgers dual-space Cholesky + C99/Accelerate/pthreads; FP32 precision gate caught a `3.24e-2` error before touching a GPU; local C outran uploading 6.5 GB to AWS. |
| **Optical ray tracing & retrieval suites** | 1 core, serial loops (~9 months est.) | 18-core C99 locally; 50 L40S GPUs in cloud | **189x** local; **~50,000x** effective sample rate (finished in an afternoon) | Compiled C99 local engine + warm-image Modal fan-out; caught a scale-only `fork()` heartbeat deadlock at 2,400 containers and added a stall watchdog for silently dropped cloud inputs. |
| **Fluid-valve ODE sweeps & MC tolerance** | `27.9 s` tune; `38 min` local MC | `3.53 s` tune; `7.0 min` Modal MC | **7.89x** single-core; **2.18x-5.48x** cloud (`$0.13-$0.53`/stage) | Built a zero-edit reversible runtime patch (`install()`/`uninstall()`) to preserve upstream fingerprints; proved local Apple Silicon beats Modal (`0.65x`) when `<= 8` coarse serial tasks cannot fan out. |

## How to invoke `rstack-compute` (3 ways, from best to simplest)

When you install the `rstack` plugin and run `"set up rstack"`, `setup-rstack` writes the `rstack-compute` standing rule straight into your global agent file (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`, or Cursor Rules). From there, it works in three tiers depending on what your AI harness supports:

1. **Tier 1 (Ideal: Automatic background orchestrator via `AGENTS.md` / `CLAUDE.md`):**
   - Every design thread runs `tools/state.py check` automatically on session start, on resume after a break, and whenever new commits land.
   - Whenever `state.py check` returns exit `10` (none active, stale heartbeat, new commits since `last_audited_commit`, or queued targets), your design thread spawns a **Level 4 Compute Orchestrator** in an isolated git worktree and background thread/subagent (for example, `t3_thread_launch` in T3 Code or a background worktree subagent in Claude Code/Codex).
   - For multi-day fleets (**Endurance / Swarm Mode**), you can also trigger it on a recurring schedule (e.g., hourly local supervisor or a 4-hour remote cron/systemd timer using the two-step isolated pattern in [REMOTE.md](REMOTE.md) §7).
   - Your main design thread stays quiet and prints only a one-line status from `tools/state.py summary`.

2. **Tier 2 (Secondary: Dedicated compute thread or manual trigger):**
   - If your host agent cannot spawn background threads/subagents (or if you skipped the standing rule during `setup-rstack`), open a second terminal/tab in the same repo and tell it: `"Run rstack-compute on this repo"` (or let the design thread print the one-line reminder to open one).
   - It creates its own isolated git worktree (`rstack-compute/<job>`), reads `RSTACK-COMPUTE.md`, runs the exact same loop, and auto-lands verified wins (or leaves a branch/draft PR if `Landing mode` is `branch-only` or `draft-pr`).

3. **Tier 3 (Tertiary: On-demand one-off or small-job fast path):**
   - Say `"speed up this script"` or `"run rstack-compute"` inside any single thread. For jobs under ~10 minutes, it uses the Small-Job Fast Path (`guard.py` + `ProcessPoolExecutor`) without spinning up a separate worktree or cloud fleet.

### Two operating modes: Sprint vs. Endurance (Swarm)

- **Sprint Mode (finite problems):** Minimize total cost (`wall_hours * value_of_time + spend`) on a bounded job: parameter sweeps, Monte Carlo runs, ODE/Jacobian solvers, C++20/CUDA kernels, PyTorch training, or Modal bursts.
- **Endurance / Swarm Mode (continuous fleets):** Maximize verified output per quota window and per billing dollar over days or weeks: live `(model, effort)` benchmarking and calibration probes, specialized submodels wrapped in 1-line CLIs, pre-baked shared `/opt/` libraries, context-token hygiene (`-91%` handoff trimming), and unattended two-step isolated remote optimization.

## How it works: quiet in the design thread, relentless in the background

`rstack-compute` separates engineering work into the **Seven Levels of Engineering Abstraction** (see [docs/GLOSSARY.md](../../docs/GLOSSARY.md)):

```
Level 1  User (Human Engineer) Goals, requirements, fidelity ratchet, one-way doors, budgets
  |
Level 2  Design Orchestrator   Design loop, scope, trade studies, 1-line compute status
  |        \
  |         -> Level 3  Domain Subagents (physics, CAD, optics, reports)
  |
  |  <-- contract: scope in, verified results + speedups back -->
  |
Level 4  Compute Orchestrator  Runs in an isolated worktree/thread, auto-lands verified wins
  |        \
  |         -> Level 5  Compute Subagents (kernels, tests, profiling, roll-up)
  |
Level 6  Compute Infrastructure  guard.py, modal_driver.py, state.py, ab_bench.py, parity.py
  |
Level 7  Hardware              Local CPU/GPU (Apple Silicon, CUDA) and cloud (Modal, AWS)
```

### Why split the design loop from the compute loop?

When one AI agent tries to design hardware or physics *and* optimize C++ kernels, PyTorch graphs, and cloud fleets inside the same conversation, three things break at once:

1. **Context explodes.** Compiler warnings, profiler dumps, and container logs push the actual engineering requirements out of the window.
2. **The human gets drowned in compute noise.** Instead of deciding between two designs, you spend your evening babysitting CUDA OOMs and orphaned containers.
3. **Momentum dies between sessions.** Close the thread for a week, come back to add a new feature, and nobody remembers the baseline timings, the dead ends, or the next bottleneck.

Splitting **Level 2 (the Design Orchestrator)** from **Level 4 (the Engineering Compute Orchestrator)** fixes all three. Level 2 owns the scope, requirements, and trade-offs with the human. Level 4 lives in its own isolated git worktree and thread, holds full authority over *how* numbers are computed (never *what* is asked), proves every speedup behind three-tier parity gates, auto-lands clean wins, and sends back only a one-line status update. Every time the design loop asks its next question, it lands on faster code for free.

- **Auto-start, auto-restart, and resumable across weeks:** With the `rstack-compute` standing rule installed via `setup-rstack`, any design thread runs `tools/state.py check` on start, resume, or after new commits. If no optimizer is running, if a previous run stopped or stalled, or if `HEAD` moved past `last_audited_commit`, it launches a fresh Level 4 compute orchestrator in its own isolated thread and git worktree automatically.
- **One-line "good vibes" updates only:** The compute orchestrator never clutters your design chat with profiling dumps or diffs. Your design thread prints a single line:
  > Compute optimizer active in background (last win: 2.3x faster solver step, 129/129 tests passing).
- **Unprompted fine-tooth-comb optimization:** Instead of waiting for you to ask for lookup tables or closed-form math, the orchestrator systematically works down the speedup ladder: delete dead work, replace iterative/trig loops with closed-form expressions or lookup tables, switch AoS to SoA, gate FP32/BF16 precision, compile C99/C++20/Accelerate/SIMD kernels, tune PyTorch CUDA Graphs, and scale out locally or to cloud.
- **Auto-landing behind three-tier verification:** Every change must pass Tier 1 fast internal invariants ("wind tunnel"), Tier 2 numerical tolerance / 2-stage Welch z-test / cross-arch compile / interleaved A/B speedup (`tools/ab_bench.py`), and Tier 3 post-run anomaly audits. Verified wins commit and merge onto your local active branch automatically (`auto-merge`, the default), or stack onto the `rstack-compute/<job>` branch / open a single draft PR (`branch-only` or `draft-pr` in `RSTACK-COMPUTE.md`) on branch-protected repos. Regressions revert immediately and are logged so no future thread retries a dead end.

> **Who this is (and isn't) for:** `rstack-compute` is built for high-trust, autonomous optimization behind strict automated parity gates. If your workflow requires a human to approve every profiling run, compiler flag, or micro-optimization step by step, this skill is not for you. If your repo has a branch-protected `main` but you still want autonomous background speedups, set `Landing mode: branch-only` or `draft-pr` in `RSTACK-COMPUTE.md` so the orchestrator stacks verified wins without interrupting you.

## What ships in the box

- **Universal stdlib Python tools (zero extra dependencies):**
  - [tools/doctor.py](tools/doctor.py): Single-command repo auditor, hardware/smell detector, numbered Action Plan generator, and `--init` workspace bootstrapper.
  - [tools/preflight.py](tools/preflight.py): Deterministic static linter & pre-flight checker (`pyproject.toml` hygiene, Modal `fork()` ban, thread pinning, hardcoded paths, PyTorch GPU flags, FUSE cache check, `-ffast-math` ban, cross-arch `x86-64-v3` C++ syntax check, and `modal app list` orphan check).
  - [tools/price.py](tools/price.py): Local-vs-cloud scope pricer, useful parallelism calculator, and coarse-job crossover detector.
  - [tools/land.py](tools/land.py): Gate-enforced auto-landing (`preflight` + Tier 1/2 + `ab_bench KEEP` -> commit, merge/PR, and `state.py` heartbeat, with `--auto-revert`).
  - [guard.py](guard.py): Local multi-session CPU and RAM scheduler, watchdog, and benchmarker so parallel agent sessions never OOM your machine.
  - [tools/telemetry.py](tools/telemetry.py): Retrospective `.telemetry.jsonl` analyzer (parallel efficiency, median/p90/max stragglers, per-GPU throughput, bottleneck diagnosis, and ready-to-paste runbook line).
  - [tools/modal_telemetry.py](tools/modal_telemetry.py): 1 Hz NVML GPU-starvation sampler, `PhaseTimer`, and Modal 1.7+ `modal billing report --show-resources --json` cost attribution to catch underutilized GPUs and right-size H100 vs. L40S/L4.
  - [tools/profile.py](tools/profile.py): Zero-noise Python hotspot profiler that automatically suggests matching optimization patterns.
  - [tools/state.py](tools/state.py): Resumable `.rstack-compute/state.json` heartbeat, staleness/commit detector, and one-line design-thread summary.
  - [tools/ab_bench.py](tools/ab_bench.py): Interleaved identical-seed A/B benchmarker (`A, B, A, B`) with `KEEP` / `NOISE` / `REVERT` verdicts.
  - [tools/parity.py](tools/parity.py): Numerical tolerance (`rtol`/`atol`) and 2-sample Welch z-test Monte Carlo parity checker.
  - [tools/audit.py](tools/audit.py): Tier 3 post-run anomaly and health auditor (completion rate, NaN/Inf, collapsed variance, bounds, error rows) for local sweeps and Modal speculative canaries.
  - [recipes/modal_driver.py](recipes/modal_driver.py): Battle-tested Modal fan-out driver with content-addressed caching, detached `.spawn()` + spawn manifest JSON (immune to laptop sleep and DNS drops), thread-safe workers (no `fork()` deadlocks), circuit breaker, budget guard, `scaledown_window=10`, and `--check-orphans`.
- **Stage-by-stage checklists and playbooks:**
  - [CHECKLISTS.md](CHECKLISTS.md) covers all seven stages: Start/Resume, Pre-Flight & Local-vs-Remote Crossover, Fine-Tooth-Comb Local Optimization, 3-Tier Testing, Cloud/Modal Launch, GPU/PyTorch Tuning, and Teardown/Retrospective.
  - [DIAGNOSIS.md](DIAGNOSIS.md) maps 33 concrete profiler, telemetry, and cloud symptoms directly to the exact pattern, expected speedup, and verification gate.
  - [COMPUTE-COST.md](COMPUTE-COST.md) breaks out every total-cost, wall-clock, useful-parallelism, and local-vs-cloud crossover equation in plain English with worked examples.
  - [TESTS.md](TESTS.md), [LOCAL.md](LOCAL.md), [REMOTE.md](REMOTE.md), [TUNE.md](TUNE.md), [INCREMENTAL.md](INCREMENTAL.md), and [recipes/MODAL.md](recipes/MODAL.md).
- **Clone-ready, anonymous starter templates and 38-pattern cookbook:**
  - [examples/README.md](examples/README.md): Drop-in C99/Python auto-compiling kernel with fallback and parity self-test, detached Modal GPU + speculative 2-canary launcher, `RSTACK-COMPUTE.md` runbook template, and **38 battle-tested optimization patterns** across math, memory layout, SIMD, PyTorch/GPU, cloud safety, and search/resilience.
  - [tools/test_all.py](tools/test_all.py): 5-second automated self-test suite verifying every shipped tool and runnable example.

## How rstack-compute differs from prompt-only optimization skills

| Capability | Prompt-only speed/compute skills | `rstack-compute` in `rstack` |
| --- | --- | --- |
| Triggering and lifecycle | Manual prompt every time; forgotten after a break or new commits. | Auto-starts, auto-restarts, and resumes across weeks via `tools/state.py` + `.rstack-compute/state.json` + standing rule. |
| Design-thread hygiene | Dumps profiling logs and diffs into your main chat. | Works in an isolated git worktree/thread and emits one-line status summaries only. |
| Verification gates | "Run tests" after edits. | Three-tier gates: Tier 1 internal invariants, Tier 2 tolerance/Welch z-test/cross-arch/interleaved A/B (`parity.py`, `ab_bench.py`), Tier 3 post-run anomaly audit. |
| Local multi-session safety | Parallel runs fight over cores and OOM sibling sessions. | Ships `guard.py` with 20% reserve, RAM preemption watchdog, and BLAS thread pinning. |
| Cloud production readiness | Generic cloud snippets that break at scale. | Battle-tested `modal_driver.py` and recipes: detached `.spawn()`, no `fork()` deadlocks, Volume dedup, speculative canary cancellation, budget ledger, and zero-orphan checks. |
| Starter templates | Prose advice only. | Working, sanitized C99, Modal CPU, Modal GPU+canary, and `RSTACK-COMPUTE.md` templates ready to clone. |

## Engineering inspiration and principles behind rstack-compute

Every tool, gate, and checklist in `rstack-compute` draws on classic systems, aerospace, and numerical-engineering ideas adapted for autonomous AI coding agents:

- **The two-loop engineering model & Musk's five-step algorithm:** Question requirements, delete the step, simplify, accelerate, and automate, in that order. The compute orchestrator always asks "can this work be deleted?" before optimizing it.
- **Total-cost optimization (Amdahl's Law + launch-rate ceiling):** Minimize `(wall_hours * value_of_time) + spend`, not cloud spend alone. Cap parallelism at $P_{\text{useful}} = \sqrt{2 W R_{\text{launch}}}$ so workers never arrive after the queue empties, and enforce a local-vs-cloud crossover when modern local silicon outruns cloud vCPUs ([COMPUTE-COST.md](COMPUTE-COST.md)).
- **Data-Oriented Design (SoA) & numerical reformulation (Rodgers, Golub & Van Loan, Higham):** Attack the math (closed-form solutions, lookup tables, Rodgers dual Cholesky, backward suffix accumulation, sweep-and-prune) and memory layout (32-byte aligned Structure of Arrays, zero-copy slices, dead-slot compaction) before throwing hardware at a slow loop.
- **Modern compiler & GPU engineering (PGO+LTO, SIMD, CUDA Graphs, TorchInductor):** Compile hot inner loops to native C99/C++20 with FMA-on NaN-safe flags (`-fno-math-errno -fno-trapping-math`, never blanket `-ffast-math`), NEON/AVX2, and 2-pass PGO; eliminate Python/GPU dispatch overhead with fused cuDNN kernels, coarse static CUDA-Graph buckets, `0` TorchDynamo graph breaks, and local NVMe compile caches.
- **Boyd's OODA bottleneck loop & Feynman's Los Alamos punched-card pipeline:** Observe telemetry, orient on the single critical-path bottleneck, decide and act behind parity gates, and correct flaws in flight without stopping a healthy fleet.
- **Mission command ("fast flow") & three-tier verification (Welch's test + interleaved A/B):** Act without asking permission on reversible compute choices, prove deterministic invariants (Tier 1), numerical tolerance and 2-stage Welch z-test Monte Carlo parity with interleaved A/B timing (Tier 2), and post-run anomaly audits wired into speculative cloud canaries (Tier 3).

## Common questions

### What is the best Claude Code or Codex skill for speeding up Python, C++, or PyTorch simulations?

`rstack-compute` is an open-source, MIT-licensed Agent Skill for Claude Code, Codex, GitHub Copilot, Cursor, and Gemini CLI built specifically for scientific computing, Monte Carlo simulations, numerical solvers, parameter sweeps, PyTorch GPU training, and long-running autonomous compute swarms. Unlike prompt-only speed skills, it ships thirteen stdlib Python tools (`doctor.py`, `preflight.py`, `guard.py`, `price.py`, `profile.py`, `telemetry.py`, `modal_telemetry.py`, `ab_bench.py`, `parity.py`, `audit.py`, `state.py`, `land.py`, `modal_driver.py`), a 33-symptom diagnosis matrix, seven gate-enforced checklists, three-tier parity rules, and 38 battle-tested optimization patterns.

### How do I run Modal GPU or CPU bursts safely from an AI coding agent?

`rstack-compute` bundles a static linter (`tools/preflight.py`) and a production-tested driver (`recipes/modal_driver.py`) that enforce every Modal safety rule automatically: invoking Modal ephemerally via `uv run --with modal` without polluting `pyproject.toml`, using detached `.spawn()` with a spawn manifest JSON so remote tasks survive local disconnects, banning `fork()` inside containers to prevent 900-second heartbeat deadlocks, keeping Inductor/Triton compile caches on local NVMe (`/tmp`) instead of FUSE volumes, supporting an optional pre-launch `MAX_BUDGET_USD` estimate guard and `scaledown_window=10`, gating expensive GPU waves with speculative canaries, and verifying zero active apps with `modal app list` after every run.

### How do I stop AI agents from breaking numerical accuracy when optimizing scientific code?

`rstack-compute` blocks every optimization behind three verification tiers and a gate-enforced landing script (`tools/land.py`): Tier 1 runs fast (`< 15 s`) internal physics/math invariants on every edit, Tier 2 checks single-seed tolerances (`tools/parity.py tolerance`), 2-stage Welch z-tests for Monte Carlo parity (`tools/parity.py welch`), cross-architecture C++ compilation (`--check-cpp`), and interleaved identical-seed A/B speedups (`tools/ab_bench.py`), and Tier 3 runs a post-run anomaly scanner to catch silent collapse or stalls. Anything that fails parity or regresses speed is reverted immediately and logged under `Reverted dead ends` in `RSTACK-COMPUTE.md`.

### Does rstack-compute require a cloud account or spend money automatically?

No. By default it uses only your local machine (`$0` spend) through `guard.py`, compiled kernels, math speedups, and local GPUs. It rents cloud compute (such as Modal or AWS) only when your project or standing rule explicitly configures an account and budget cap, and it respects a local-vs-remote crossover rule so coarse serial jobs stay local when your laptop is faster.

### How does it prevent optimizations from breaking physics or numerical accuracy?

Every optimization must pass three tiers before it can land: fast internal physics/math invariants (Tier 1), single-seed tolerance or 2-stage Welch z-test Monte Carlo parity plus interleaved A/B timing (Tier 2), and automated post-run health audits (Tier 3). Anything that fails parity or regresses speed is reverted immediately.

### How does it avoid cluttering my main design conversation?

The compute orchestrator runs in its own isolated thread and git worktree (`rstack-compute/<job>`). All benchmarks, profiling tables, dead ends, and spend ledgers go into `RSTACK-COMPUTE.md`. Your design thread prints only one-line status updates from `tools/state.py summary`.

### What happens if I close a project for two weeks and come back?

When you start a new thread in that repo, `tools/state.py check` compares `git HEAD` against `last_audited_commit` and checks for queued targets in `.rstack-compute/state.json`. If new commits landed or targets remain, it automatically spins up a fresh compute orchestrator reading `RSTACK-COMPUTE.md` with zero cold-start amnesia.

### Why does it catch Modal and PyTorch failures that normal scripts miss?

Its checklists and `modal_driver.py` encode hard-won production fixes: using detached `.spawn()` instead of `.map()` so laptop sleep or DNS drops do not cancel a fleet, banning `fork()` inside Modal containers to prevent 900-second heartbeat deadlocks, collapsing fine CUDA-Graph token buckets to eliminate 38-71% recompile overhead, gating expensive GPU waves with speculative canaries, and verifying zero active apps with `modal app list` after every run.

### Which AI coding agents support rstack-compute?

`rstack-compute` follows the open [Agent Skills](https://agentskills.io) format and ships inside the free, MIT-licensed [rstack](../../README.md) plugin for Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI, and `npx skills add RussReadsBooks/rstack`.
