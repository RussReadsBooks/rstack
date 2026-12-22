## rstack-compute

MANDATORY for any repo with `RSTACK-COMPUTE.md`, `.rstack-compute/state.json`, simulations, numerical solvers, Monte Carlo, parameter sweeps, ML/RL training, or slow test suites. Do not wait to be reminded.

1. **Auto-start and auto-restart:** At the start of every session, when resuming after a break, and whenever new commits land, run `state.py check` from the **rstack-compute** skill. If exit code is `10` (none active, stale heartbeat, `HEAD` moved past `last_audited_commit`, or queued targets), automatically launch a fresh Level 4 compute orchestrator in its own isolated thread and git worktree (`t3_thread_launch` in T3 Code, or a background session elsewhere) without asking.
2. **Zero clutter in the design thread:** Never dump profiling tables, diffs, or logs into the design thread. Print only the one-line status from `state.py summary` on start, resume, or major win.
3. **Full authority and auto-landing:** The compute orchestrator runs in fast flow across local CPU/GPU and configured cloud accounts (Modal, AWS). It continuously attacks math (closed-form, lookup tables, trig removal), memory layout (SoA), compiled kernels, GPU graphs, and parallelism behind three-tier verification gates and interleaved A/B benchmarks, committing and fast-forwarding/merging verified clean wins onto the active branch automatically.
