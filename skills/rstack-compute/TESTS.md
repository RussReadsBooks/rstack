# Three-tier testing and verification

Nothing reaches workers, and no optimization lands on the active branch, without passing its verification gates. Read this before the first edit to code the job runs.

## Tier 1: Internal invariants ("wind tunnel")

Fast (`< 15 s`), deterministic physics, math, and contract tests that run on every single edit.

- Check conserved quantities, bounds, symmetries, edge cases, and known analytical limits.
- When you write a new invariant test, break the code once on purpose (flip a sign or drop a term) to confirm the test actually fails.
- If a project has no fast test suite (`< 60 s`), building or parallelizing one (`uv run --with pytest-xdist pytest -n auto`) is your first optimization.

## Tier 2: Regression, cross-arch, and statistical parity

Proves an optimization, precision change, or port computes the same answer at the user's current fidelity ratchet.

1. **Single-seed tolerance check (`tools/parity.py tolerance`):**
   Compare candidate outputs against reference results within a relative and absolute tolerance, never bit-for-bit across architectures:
   ```bash
   python3 <skill>/tools/parity.py tolerance ref.json cand.json --rtol 1e-6 --atol 1e-9
   ```
   Choose the tolerance larger than cross-machine rounding spread (`~1e-13` direct FP64, `~1e-6` iterative solvers, wider for FP32) and much smaller than any difference that changes an engineering conclusion.
2. **Monte Carlo mean parity (`tools/parity.py welch`):**
   For stochastic simulations, run a 2-stage Welch z-test on sample means (for example `N=64`, escalating to `N=256` on borderline cells) across representative scenarios and require `|z| <= 2.5` (pair with variance or tail-quantile checks when distribution spread matters, not just the mean):
   ```bash
   python3 <skill>/tools/parity.py welch --a ref_samples.json --b cand_samples.json --z-max 2.5
   ```
3. **Cross-architecture and export parity:**
   - Before deploying C/C++ to Linux cloud from macOS, run a cross-target syntax/warning check (`-arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror`) so platform assumptions fail locally in 2 seconds instead of on a rented container.
   - For exported models or lookup tables, verify exact discrete parity and tight continuous error (`<= 1e-4` FP16 / `<= 1e-5` FP32).
   - For zero-edit runtime monkey-patches (`install()` / `uninstall()`), assert full restoration on `uninstall()`.
4. **Interleaved A/B speedup check (`tools/ab_bench.py`):**
   Every optimization must prove it is actually faster on identical seeds using interleaved reps (`A, B, A, B`):
   ```bash
   python3 <skill>/tools/ab_bench.py --reps 3 --warmup 1 --a "./sim_before" --b "./sim_after"
   ```
   Revert regressions and zero-gain complexity immediately, and record the dead end in `RSTACK-COMPUTE.md`.

## Tier 3: Post-run anomaly and health audit

Unit tests pass even when a full run silently produces garbage (policy collapse, stuck loops, ghost entities, zero-activity episodes, or out-of-bounds states).

- Build a fast local audit script (e.g., `audit.py`) that scans representative outputs against hard health gates: completion rate, NaN/Inf absence, physical bounds, action/distribution entropy, and expected event counts.
- Wire this audit into **speculative canary gating** on expensive cloud runs: when the short canary workers finish, run Tier 3 automatically and cancel the main fleet immediately if any gate trips.

## Truth, floating-point, and cache rules

- **Floating-point policy (FMA on, NaN-safe, no blanket `-ffast-math`):**
  - Never demand bit-for-bit identity across Apple Silicon, x86, and GPUs. Gate smooth deterministic math on 6 to 10 digits (`rtol=1e-6` to `1e-10`), and chaotic or stochastic runs on the 2-stage Welch z-test (`|z| <= 2.5`).
  - Keep hardware FMA enabled by default (`-O3 -march=native -flto -fno-math-errno -fno-trapping-math`). FMA is faster and slightly more accurate than split multiply-add.
  - Never pass blanket `-ffast-math` or `-ffinite-math-only`, which let the compiler delete `isnan()` and `isinf()` safety guards.
  - Enable associative reordering (`-fassociative-math -fno-signed-zeros` or loop pragmas) only on specific hot reductions that pass Tier 2 parity, never on Kahan summation or exact geometric predicates.
  - Restrict to `-ffp-contract=off` only when a domain genuinely requires bit-exact cross-platform replay (such as lockstep networking, regulated audit trails, or matching an uncontracted reference).
- **Pass every seed as a parameter** and stop every search on an evaluation count, never on a wall-clock timer.
- **When a true bug fix moves results**, the corrected results become the new reference: raise `CACHE_VERSION`, store the new reference, report the fix in one line, and never tune parameters to bring an old wrong number back.
- **Respect cited fixed-seed realizations:** if an optimization preserves statistics but changes a specific fixed-seed draw cited in a committed report, stop and flag it to the design thread before changing the RNG stream.
