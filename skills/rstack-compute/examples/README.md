# Sanitized starter templates

Copy any of these directly into your workspace and adapt the `EDIT` sections. Every template is self-contained, anonymous, and uses dynamic paths (`Path.cwd().resolve()`) so it works from any git worktree.

| Template | What it shows |
|---|---|
| [RSTACK-COMPUTE.md](RSTACK-COMPUTE.md) | Project runbook template with launch commands, 3-tier verification gates, budget ledger, ranked next targets, and reverted dead ends |
| [local-c-accel/kernel.c](local-c-accel/kernel.c) & [local-c-accel/accel.py](local-c-accel/accel.py) | Auto-compiled C99 kernel with pure-Python fallback (`NO_ACCEL=1`), cross-platform flags, and built-in Tier 1/2 parity check |
| [modal-gpu-canary/launch_canary.py](modal-gpu-canary/launch_canary.py) | Detached Modal GPU campaign (`app.run(detach=True)` + `.spawn()`), spawn manifest JSON, Volume `batch_upload`, speculative 2-canary Tier 3 health gate, and `call.cancel(terminate_containers=True)` on failure |
| [../recipes/modal_driver.py](../recipes/modal_driver.py) | Ready-to-copy Modal CPU/GPU batch fan-out driver with content-addressed caching, circuit breaker, and `--detach` support |
