# Rented machines (cloud compute)

Read this when the user's rule names a cloud account and renting lowers the total cost: `total_cost = wall_hours * value_of_time + spend`.

Before writing a custom launcher, start from the provider recipe:
- Modal: [recipes/MODAL.md](recipes/MODAL.md) and [recipes/modal_driver.py](recipes/modal_driver.py)
- AWS: [recipes/AWS.md](recipes/AWS.md)
- Owned SSH machines or Slurm cluster: [recipes/SSH-AND-SLURM.md](recipes/SSH-AND-SLURM.md)

Run `python3 <skill>/tools/doctor.py --check-accounts` to audit which accounts, persistent credentials, SSH hosts, and Slurm commands are live before launching (and catch short-lived hourly SSO/prompt tokens that would stall a long run).

## 1. Local vs. remote crossover

Do not assume cloud is faster:
- A modern local core (such as Apple Silicon) is roughly 3 to 4x faster than a cloud vCPU.
- Cloud wins overwhelmingly on **high fan-out** jobs (dozens to thousands of independent chunks, Monte Carlo sweeps, or multi-GPU training/eval waves) where parallelism beats single-core speed plus cold start.
- Local wins on **coarse serial jobs** (`<= 8` unsplit tasks, `< 40` short units, or workloads where a 50x local C/math speedup finishes faster than uploading gigabytes of input data).

Always price both honestly before launching.

## 2. Accounts, limits, and budget ledger

1. **Check credentials in the first minute:**
   - Modal: `~/.modal.toml` (`uv run --with modal modal app list`)
   - AWS: `aws sts get-caller-identity`
   - GCP: `gcloud auth list`
   Put every sign-in or fingerprint needed into one message, and proceed with whatever already works.
2. **Know the binding limit:** Is it concurrent GPUs, concurrent CPUs, containers, or launch rate per app/region? Request a quota raise immediately when the account limit is the bottleneck.
3. **Keep a hard budget ledger in `RSTACK-COMPUTE.md`:** Record every cloud run's app ID, wall time, GPU/core-minutes, actual USD spend, and remaining budget against the user's cap. Set `MAX_BUDGET_USD` in the launcher so an accidental misconfiguration aborts before spawning.

## 3. Environment, data, and thread pinning

- **Build the environment once** with project code mounted as the last layer (`add_local_python_source` / worktree `Path.cwd().resolve()`) so code edits rebuild in seconds.
- **Pre-bake one shared native math/SAT runtime on worker VMs:** Install compiled libraries (`numpy`, `scipy`, `gmpy2`, `ortools`, `z3-solver`, `g++ -O3`, `gp`) once under `/opt/` so workers never recreate `/tmp` virtualenvs per job or fall back to 600x slower pure-Python loops.
- **Diff against each job's release commit and prune `/tmp`:** Checkpoint/archive diffs must compare against the job's release rev (not the initial baseline) to avoid committing duplicate integrated files, and worker scripts must prune orphaned `/tmp` job dirs and keep only the latest 2 to 3 release caches.
- **Track rate limits per account, not globally:** When running across multiple provider accounts or profiles, maintain per-account cooldown maps so a rate limit on one account never idles healthy workers on another.
- **Deduplicate large uploads:** Upload shared datasets or model checkpoints once to a persistent volume (`Volume.batch_upload`) instead of duplicating megabytes across every RPC spawn payload.
- **Pin math threads inside the handler:** Set `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1` AND call `threadpoolctl.threadpool_limits(1)` inside the container handler. Cloud runtimes often override image env vars at runtime.
- **Cross-compile check first:** Before shipping C/C++ code from macOS to Linux cloud, run a local `-arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror` check.

## 4. Parallelism and wall-clock formulas

Workers arrive at the provider's launch rate; workers arriving after the queue empties waste time:

```
useful_parallelism = sqrt(2 * work_in_worker_seconds * launch_rate)
parallelism        = min(0.9 * account_limit, useful_parallelism, num_tasks)
wall_clock_time    = staging + fan_out + startup + 0.5 * (parallelism / launch_rate)
                     + work / parallelism + longest_task + roll_up
spend              = worker_hours * price_per_hour
total_cost         = wall_clock_hours * value_of_time + spend
```

## 5. Detached execution and speculative canary gating

- **Outlive the laptop:** For any cloud run longer than ~15 minutes, launch **detached** (`app.run(detach=True)` + `.spawn()` on Modal) and write a spawn manifest JSON (`app_id`, `call_id`s) to disk immediately. A closed lid or Wi-Fi/DNS drop must never cancel a running fleet.
- **Speculative canary gating for expensive GPU runs:** Launch 1 to 2 fast canary workers (short step count) alongside the full main fleet inside one detached run. Await the canaries first and run your Tier 3 health audit ([TESTS.md](TESTS.md)). If the audit fails (entropy collapse, NaN, stalls, wrong physics), immediately cancel all main workers (`call.cancel(terminate_containers=True)`). This adds zero critical-path delay when healthy and cuts failed-run spend by 50 to 70%.

## 6. Guardrails and zero-orphan teardown

Set all five before launch:
1. **Task timeout:** 5x expected task time (raise before launching long serial tasks; never leave a 45-minute task under a 30-minute timeout).
2. **Fast scaledown:** `scaledown_window=10` (or equivalent idle timeout) so finished containers stop billing immediately.
3. **Memory limit:** 2x expected peak (exit code 137 means OOM; raise limit or add micro-batching).
4. **Spend alert + hard cap:** alert at 1.6x estimate; abort launch above the user's budget cap.
5. **Resource tags:** tag every app/instance with the project and run ID.

**Mandatory teardown check:** After every run (and after any abort), verify zero active project containers or instances remain (`uv run --with modal modal app list` or `aws ec2 describe-instances`) and record `0 active` in `RSTACK-COMPUTE.md`.

## 7. Endurance / Swarm mode & two-step remote Compute Optimizer

For multi-day autonomous agent fleets and continuous verification pipelines, optimize **verified yield per quota window and per billing dollar**, not just single-job wall time:

- **Right-size `(model, effort, task_kind)` with live benchmarks:** Measure verified pass/survival rate and median wall time per `(model, effort)` cell. Route mechanical tasks to fast/cheap tiers and reserve frontier models for deep work. Inject automatic calibration probes for any under-sampled cell (`< 15` audits) so feedback lag drops from 12 hours to `< 10` minutes.
- **Pull in specialized submodels (and wrap them in a 1-line CLI):** Offload inner-loop domain queries (tactic search, scoring, code classification) to a cheap serverless open-weight submodel (e.g., an 8B model on L40S with Volume-cached weights at `< $0.01`/call and scale-to-zero) or a distilled `< 1M`-param C++20/NEON leaf network (`< 0.1 ms`) instead of burning frontier tokens. **Crucial adoption rule:** if calling a submodel or accelerator requires hand-writing JSON payloads, bash polling loops, or manual pasting, agents will ignore it (`0` calls) and burn frontier turns doing the work by hand. Always ship a single-command CLI that extracts targets, polls the submodel, verifies every candidate, and splices the first passing result in place, and put that 1-line workflow at the top of the worker prompt.
- **Pre-bake shared libraries & use `cp -al` / `tar --exclude`:** Stage one `/opt/` native math/SAT runtime and shared toolchain/dependency cache per VM; seed worker workspaces with same-filesystem hardlink `cp -al` (33x faster than byte-copy, zero extra disk) and `tar --exclude` (55x faster than `cp -R && rm -rf`).
- **Context-token hygiene & selective reveal (prevent multi-week context bloat):** Rewrite short executive snapshots (`BRIEF.md`, ~1–2 KB) from scratch each turn rather than appending an unbounded log; cap working notebooks (`STRATEGY.md`, e.g., 40 KB) by rotating older sections into an archive; trim orchestrator handoff JSON (`handoff.json` / `board.json`) to a rolling window (e.g., latest 60 jobs + compact queued entries, cutting handoff tokens **~91%**); archive pruned `DEAD_END` graph nodes; and give workers only their focused assignment plus a compact index.
- **Avoid `systemd` `Type=oneshot` background kills & park idle quota-locked VMs:** Default `KillMode=control-group` kills backgrounded rollouts the moment a oneshot service exits; dispatch rollouts from a persistent daemon or set `KillMode=process`. Park idle VMs during long weekly quota lockouts (keeping 1 canary VM live) to cut cloud burn ~50%.
- **Two-step credential-isolated remote Compute Optimizer:** To run `rstack-compute` unattended on a remote server (e.g., every 4 hours):
  1. **Untrusted optimizer worker (zero git push or deploy keys):** Receives only a redacted `profile.md` (live queue/timing/error telemetry + recent runs) and a source tarball. Outputs only `summary.json` and `patch.diff` (or `noop`).
  2. **Trusted controller gate:** Before launching, runs a **self-healing baseline check** in a clean sandbox (if unmodified tests fail, injects `"FIX THIS FIRST"` into `profile.md`). On completion, validates every touched path against a strict allowlist (forbidding self-modification of control/optimizer files), scans for secrets, applies `patch.diff` in a clean temporary clone, runs the full test suite, commits via a private `GIT_INDEX_FILE`, and restarts only affected services.
