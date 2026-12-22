# Retrospective and handoff

Run this whenever a job finishes or before ending a compute orchestrator session. Scale it to the run:
- **Under 10 minutes:** append one line to `RSTACK-COMPUTE.md` and update `state.py`.
- **10 to 60 minutes:** measure speedup and spend, fix the top remaining bottleneck if it pays for itself, update `RSTACK-COMPUTE.md`, and run `state.py finish`.
- **Over 60 minutes:** run the full Stage 6 checklist in [CHECKLISTS.md](CHECKLISTS.md), account for parallel overhead, and consider a [FIELD-REPORT.md](FIELD-REPORT.md).

## 1. Measure the run

Run `python3 <skill>/tools/telemetry.py <cache>/.telemetry.jsonl [--spend USD]` to compute all retrospective metrics, straggler ratios, per-hardware throughput, and a ready-to-paste `## Runs` line automatically:

```
one_worker_time     = sum of computing seconds across all tasks
speedup             = one_worker_time / wall_clock_time
parallel_efficiency = speedup / peak_parallelism
```

Account for the gap between `one_worker_time / peak_parallelism` and `wall_clock_time` by naming the seconds lost to: planning, waiting on user, staging/upload, startup, ramp-up, serial fraction (fan-out/roll-up), per-task overhead, low utilization, stragglers, retries, or suboptimal first guess.

Check **over-invalidation**: if units recomputed and matched cached results within tolerance, remove the offending field from the cache key.

## 2. Update the runbooks

Update **`RSTACK-COMPUTE.md`** in the project root (see [examples/RSTACK-COMPUTE.md](examples/RSTACK-COMPUTE.md) for the exact template):
- Exact copy-paste launch, build, and 3-tier verification commands.
- Current measured numbers with date and commit SHA.
- Cumulative cloud budget ledger (with `0 active` orphan verification).
- **Ranked next optimization targets (largest first)** and **reverted dead ends** so future threads never repeat failed experiments.
- Append one concise line to `## Runs`.

Update **`~/.config/rstack/accounts.md`** with provider-wide numbers (startup time, launch rate, throughput per dollar, quota limits, and lessons for the skill).

## 3. Clean handoff for resumability

Before ending your turn or hitting context limits, run:

```bash
python3 <skill>/tools/state.py finish \
  --status idle \
  --commit "$(git rev-parse --short HEAD)" \
  --win "<best verified win this session>" \
  --tests "<tier 1/2/3 test summary>" \
  --next "<top remaining bottleneck, or omit if converged>"
```

That guarantees the next design thread (five minutes or two weeks later) prints a clean one-line status and automatically launches a fresh compute orchestrator whenever `HEAD` moves or a target remains.
