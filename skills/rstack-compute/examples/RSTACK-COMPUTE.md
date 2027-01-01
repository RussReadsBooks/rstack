# rstack-compute runbook

## Launch & verification commands

Run from the repository or worktree root:

```bash
# Build native accelerator (fast local build)
python3 scripts/build_native.py

# Tier 1: Internal invariants ("wind tunnel", < 15 s)
uv run pytest tests/test_invariants.py -q

# Tier 2: Numerical tolerance + Monte Carlo Welch z-test parity
python3 <rstack-compute>/tools/parity.py tolerance ref.json cand.json --rtol 1e-6 --atol 1e-9
python3 <rstack-compute>/tools/parity.py welch --a ref_mc.json --b cand_mc.json --z-max 2.5

# Tier 2: Cross-arch syntax check before Linux cloud deploy (macOS)
clang++ -std=c++20 -O3 -arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror -fsyntax-only native/kernel.cpp

# Tier 3: Post-run anomaly / health audit
uv run python scripts/health_audit.py --seeds 24 --fail-on-gate

# Local all-core sweep via guard.py ($0 spend)
python3 <rstack-compute>/guard.py run --task-gb 0.25 --tasks 1000 -- \
  uv run python scripts/run_sweep.py --workers {workers}

# Cloud burst (ephemeral Modal via uv, never added to pyproject.toml)
uv run --with modal python scripts/modal_driver.py --detach
uv run --with modal python scripts/modal_driver.py --check-orphans
```

## Current numbers (as of YYYY-MM-DD, commit `<sha>`)

- **Unit:** One deterministic simulation (`N` steps, explicit seed).
- **Landing mode:** `auto-merge` (options: `auto-merge` for solo repos, `branch-only` or `draft-pr` for branch-protected `main` repos).
- **Local baseline vs. current:** `420 ms` -> `4.1 ms` per unit (`102x`, 16 cores via `guard.py`: `3,900 units/s`, `0.2 GB` RAM).
- **Cloud best plan:** Modal `8-vCPU` CPU burst (`$0.85 / 1M` units) or `L40S`/`H100` GPU (`--detach` + 2-canary gate).
- **Cache:** `.cache/compute/` (content-addressed by stage, `CACHE_VERSION`, non-default params, and input file SHA-256).
- **Tolerances:** Single-seed `rtol=1e-6, atol=1e-9`; Monte Carlo 2-stage Welch `|z| <= 2.5`; cross-arch spread `< 3e-7`.

## Cloud budget ledger (cap: `$50.00`)

| Date | App ID | Shape | Wall | Actual USD | Active after | Notes |
|---|---|---|---:|---:|---:|---|
| YYYY-MM-DD | `ap-example123` | 10x CPU smoke | 28 s | `$0.004` | 0 | Parity verified (`|z| = 0.41`) |

- **Cumulative spend:** `$0.004 / $50.00` (`$49.996` remaining; `0` active apps verified via `modal app list`).

## Ranked next optimization targets (largest first)

1. **Replace iterative root-finder in `step_solver()` with closed-form cubic/Horner fit** (est. `-35%` single-core time; profile shows 44% of CPU here).
2. **Pack hot entity structs into 32-byte aligned SoA arrays** (est. `-15%` from L1 cache misses).

## Reverted dead ends (do not retry)

- `YYYY-MM-DD`: Outlining `update_forces()` with `noinline` regressed median runtime by `+2.4%` on interleaved 3-rep A/B; reverted.

## Runs

- `YYYY-MM-DD` (`<sha>`): 1,000 units (0 hits), local 16w via `guard.py`, `0.26 s` wall (`102x` vs baseline), `$0.00`, 3/3 test tiers PASS.
