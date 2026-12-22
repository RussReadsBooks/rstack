# Patterns 44 to 50: Fast I/O, shared memory, and verification templates

Generic patterns for eliminating disk/RAM bottlenecks and wiring all three verification tiers cleanly.

---

## Pattern 44: `np.memmap` read-only shared arrays across worker processes

**When to use:** Large lookup tables or datasets (`1 GB+`) read by every worker in a `ProcessPoolExecutor`.
**Why it wins:** Memory-mapping a `.npy` file (`mmap_mode="r"`) shares one OS page-cache copy across all N workers instead of multiplying RAM usage by N.

```python
import numpy as np

# Write once
np.save("table.npy", big_array)

# Inside each worker: zero-copy OS-shared read-only mapping
table = np.load("table.npy", mmap_mode="r")
```

---

## Pattern 45: Parquet + `zstd` or binary `.npz` replacing multi-GB CSV/JSON loads

**When to use:** Workers spending >10% of task time parsing CSV or JSON files.
**Why it wins:** Columnar Parquet (`zstd`) or binary `.npz` loads 20x to 50x faster, uses 5x to 10x less disk/network bandwidth, and lets workers read only the columns they need.

```python
import numpy as np

# Convert once: CSV -> binary .npz (20x-50x faster load, exact FP64 bits)
data = np.loadtxt("inputs.csv", delimiter=",", skiprows=1)
np.savez("inputs.npz", cols=data)

# Inside worker: instant binary load
cols = np.load("inputs.npz")["cols"]
```

---

## Pattern 46: Background I/O prefetch thread overlapping disk/network load with compute

**When to use:** Tasks where loading the next unit's input takes >20% of computing time.
**Why it wins:** Prefetching unit `i + 1` on a 1-thread `ThreadPoolExecutor` while the CPU/GPU computes unit `i` hides I/O latency completely.

```python
from concurrent.futures import ThreadPoolExecutor

def run_with_prefetch(unit_ids, load_fn, compute_fn):
    with ThreadPoolExecutor(max_workers=1) as io_pool:
        nxt = io_pool.submit(load_fn, unit_ids[0])
        results = []
        for i in range(len(unit_ids)):
            data = nxt.result()
            if i + 1 < len(unit_ids):
                nxt = io_pool.submit(load_fn, unit_ids[i + 1])
            results.append(compute_fn(data))
        return results
```

---

## Pattern 47: Tier 1 "Wind Tunnel" deterministic invariant test template

**When to use:** Before the first optimization edit in any scientific or simulation codebase.
**Why it wins:** Runs in `< 15 s`, catches subtle physics/math bugs immediately, and stays independent of implementation details.

```python
import math

def test_wind_tunnel_invariants():
    # 1. Analytical limit: zero damping conserves total energy
    e0, ef = run_oscillator(damping=0.0, steps=1000)
    assert abs(ef - e0) / e0 < 1e-4, f"Energy drift: {e0} -> {ef}"

    # 2. Monotonicity & physical bounds: positive damping never gains energy
    _, ef_damped = run_oscillator(damping=0.2, steps=1000)
    assert 0.0 <= ef_damped < e0

    # 3. Symmetry: flipping initial state flips final state
    x_pos = run_oscillator(x0=+1.0, steps=200)[1]
    x_neg = run_oscillator(x0=-1.0, steps=200)[1]
    assert math.isclose(x_pos, -x_neg, rel_tol=1e-9, abs_tol=1e-12)
```

---

## Pattern 48: Reversible zero-edit `install()` / `uninstall()` parity test template

**When to use:** Whenever using Pattern 17 (runtime monkey-patching) to accelerate locked upstream code.
**Why it wins:** Proves both numerical parity within tolerance AND 100% clean restoration after `uninstall()`.

```python
import math

def test_runtime_accelerator_parity_and_restore():
    orig_fn = upstream_mod.solve
    ref = upstream_mod.solve(sample_case)

    accel.install()
    try:
        fast = upstream_mod.solve(sample_case)
        assert math.isclose(fast, ref, rel_tol=1e-6, abs_tol=1e-9)
    finally:
        accel.uninstall()

    assert upstream_mod.solve is orig_fn, "uninstall() failed to restore original function"
```

---

## Pattern 49: Cross-architecture golden fixture generator (`ref.json` + `tools/parity.py`)

**When to use:** Porting code from Python/JS to C++/GPU or from macOS ARM64 to Linux x86-64.
**Why it wins:** Captures 3 to 5 representative units (smallest, largest, edge cases) as plain JSON so `tools/parity.py tolerance` verifies every port automatically.

```python
import json
from pathlib import Path

def dump_golden_fixture(solver_fn, cases, out_path="ref.json"):
    out = {name: solver_fn(**params) for name, params in cases.items()}
    Path(out_path).write_text(json.dumps(out, indent=2, sort_keys=True), encoding="utf-8")
# Then verify any candidate port:
# python3 <rstack-compute>/tools/parity.py tolerance ref.json cand.json --rtol 1e-6 --atol 1e-9
```

---

## Pattern 50: One-command workspace bootstrap (`tools/doctor.py --init`)

**When to use:** First minute in any new compute repo (or resuming a repo after a break).
**Why it wins:** Scaffolds `RSTACK-COMPUTE.md`, `.rstack-compute/`, `.gitignore` entries, detects hardware/smells, runs `preflight.py`, and prints a numbered Action Plan in `< 2 seconds`.

```bash
python3 <rstack-compute>/tools/doctor.py --init
```
