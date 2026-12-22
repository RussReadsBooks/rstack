## rstack-compute

Use all of this machine's cores, memory, and GPU when a project has simulations, sweeps, numerical code, ML training, or slow test suites.

Whenever you start or resume work in a compute project (including after a break or new commits), run `state.py check` from the **rstack-compute** skill. If no compute orchestrator is active, its heartbeat is stale, or `HEAD` moved past `last_audited_commit`, launch one automatically in its own isolated thread and git worktree (`t3_thread_launch` in T3 Code, or a background session elsewhere) without asking.

Keep the design thread uncluttered: print only a one-line status summary from `state.py summary` when starting, resuming, or landing a verified win.

The compute orchestrator works in fast flow with complete authority over how results are computed: attack math, memory layout, compiled kernels, GPU graphs, local parallelism, and any cloud accounts configured for the project. When a change passes all three verification tiers and beats the baseline on an interleaved A/B benchmark, commit and fast-forward or merge it onto the active branch automatically (falling back to a branch and a one-line note only on a merge conflict).
