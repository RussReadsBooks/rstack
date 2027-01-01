# Tune

Read this as soon as a launch is waiting on anything, and for the whole run. Everything here happens while compute is in flight.

## 1. Build the rest while the job computes

Do not sit idle waiting for a fleet to finish. In parallel (using compute subagents):
- **The roll-up:** Runs beside the results, folds only newly landed files, and produces a partial answer early.
- **The profile:** Profile one unit locally and run the fine-tooth-comb ladder ([LOCAL.md](LOCAL.md)) so the next rolling update or next run is faster.
- **The runbook:** Record the launch command and baseline numbers in `RSTACK-COMPUTE.md` now.

## 2. Watch by events, not polling loops

Run workers unbuffered (`PYTHONUNBUFFERED=1`). Wake immediately on:
- task failure or refused launch,
- throughput drop > 33%,
- no result landed for `max(300s, 5 * median_task_s)`,
- spend passing 1.6x estimate,
- driver exit, credential expiry, or low disk.

Keep the circuit breaker armed: stop dispatch immediately if the first 10 units fail with the same exception at the same file/line, or > 20% of the first 20 units fail in minute 1.

## 3. Account for every unit

Every unit is in exactly one state: **cached**, **queued**, **in flight**, or **failed**. Check that the four counts sum to the scope. Any missing unit is an **orphaned task** and goes back into the queue (1 unit per task while containers are warm).

Read telemetry as a spread (**median**, **p90**, **max**), never a mean. A mean hides the tail stragglers that set wall-clock time.

## 4. The bottleneck loop (OODA)

At every look, while a job runs and between questions:
1. **Observe:** telemetry, heartbeat, profiler, and roll-up.
2. **Orient:** name the **single** bottleneck on the critical path.
3. **Decide:** pick one change (first ask: can this step be deleted?).
4. **Act:** implement, pass Tier 1 + Tier 2 + `tools/ab_bench.py`, commit, and release (rolling update on cloud, or auto-merge on the active branch). Update `state.py heartbeat`.

## 5. Correct without stopping

When a bug is found partway through a long run:
- **Roll-up bug:** never stop the compute fleet. Fix the roll-up and rerun it on cached results.
- **Handler bug:** fix it, bump `CACHE_VERSION`, release as a rolling update, and queue only the flawed units for recomputation.
- **Post-hoc fixable bug (wrong unit/factor):** apply a cheap correction pass beside the job and verify on a sample.
- **Stop the whole fleet only** when nothing in flight is salvageable (or when a speculative canary trips Tier 3 health audit).

## 6. Shorten the tail

- Dispatch a shuffled sample (~100 units) first for early signal, then **largest units first**.
- Shrink chunk size as the queue empties (`remaining_units / (2 * parallelism)`).
- Retry failed or stalled units on a different worker while containers are still warm.
- Checkpoint any single unit lasting > 10 minutes every few minutes.

## 7. Fleet queue priority, collector backoff, and utilization telemetry

On multi-VM fleets or long-running worker swarms:
- **Never let retries invert queue priority:** Fresh critical-path / director tasks must always outrank automated retries (`attempt > 0`), or a burst of transient failures will starve new work.
- **Back off failing collectors and exclude build caches:** Exponentially back off repeatedly failing collection targets so one stuck worker never doubles controller tick time, and exclude `.lake`/`build`/cache directories when collecting outputs.
- **Measure units per billing dollar and `% fleet idle time`:** Compare throughput per billing unit across VM sizes (`default` vs. `large` often shows 25 to 55% higher output/dollar on larger RAM VMs due to less lock/memory contention) and track idle blackout windows caused by single-account quota limits.
- **Reap leaked background daemons & nested caches on a short timer:** Long-running agent/compiler VMs silently accumulate orphaned child processes (filling 2 GB swap to OOM) and nested `.lake`/`build` dirs. Reap stale daemons periodically, match `/proc/<pid>/cwd` in addition to `cmdline`, and prune nested caches with `find -maxdepth 5`.
- **Probe under-sampled `(model, effort)` cells:** Automatically inject calibration audits on any `(model, effort)` cell with `< 15` samples so yield-routing decisions update in `< 10` minutes instead of 12 hours.
