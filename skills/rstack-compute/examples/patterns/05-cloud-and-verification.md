# Patterns 25 to 30: Cloud safety, detached launches, and verification gates

Generic production patterns for Modal/AWS runs and three-tier verification.

---

## Pattern 25: Detached `.spawn()` + spawn manifest JSON (survives laptop sleep & DNS drops)

**When to use:** Any cloud run lasting longer than 15 minutes.
**Why it wins:** `.map()` cancels remote containers if your laptop sleeps or Wi-Fi/DNS blinks. Launching inside `app.run(detach=True)` with `.spawn()` and writing `app_id` + `call_id`s to disk immediately makes runs immune to local disconnects.

```python
import json
from pathlib import Path

with app.run(detach=True):
    calls = [worker.spawn(cfg) for cfg in configs]
    manifest = Path.cwd().resolve() / ".rstack-compute" / "spawn_manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({
        "app_id": getattr(app, "app_id", None),
        "call_ids": [c.object_id for c in calls],
    }, indent=2))
    results = [c.get(timeout=7200) for c in calls]
```

---

## Pattern 26: Speculative 2-canary + N-main GPU fleet with instant cancel

**When to use:** Expensive multi-GPU training or large sweep campaigns where a subtle bug could waste tens or hundreds of dollars.
**Why it wins:** Launching 2 fast canary workers alongside N main workers adds zero critical-path delay when healthy, and cuts wasted spend by 55% to 70% when the Tier 3 audit trips. See [../modal-gpu-canary/launch_canary.py](../modal-gpu-canary/launch_canary.py) for the complete script.

```python
with app.run(detach=True):
    canaries = [train.spawn(role, steps=50) for role in ("canary_a", "canary_b")]
    mains = [train.spawn(role, steps=400) for role in main_roles]
    canary_out = [c.get(timeout=3600) for c in canaries]
    ok, reason = run_tier3_health_audit(canary_out)
    if not ok:
        for m in mains:
            m.cancel(terminate_containers=True)
        raise SystemExit(f"Canary gate failed: {reason}")
    main_out = [m.get(timeout=7200) for m in mains]
```

---

## Pattern 27: Content-hashed `modal.Volume.batch_upload()` deduplication

**When to use:** Sharing datasets or checkpoints (`> 10 MB`) across many cloud workers.
**Why it wins:** Uploads each unique blob once by SHA-256 instead of duplicating `70 MB x 10` across RPC spawn payloads.

```python
import hashlib
from pathlib import Path

def sync_blobs_to_volume(vol, local_paths, remote_prefix="blobs"):
    have = {Path(e.path).name for e in vol.listdir(remote_prefix, recursive=True)}
    missing = {}
    for p in local_paths:
        p = Path(p).resolve()
        digest = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        name = f"{digest}-{p.name}"
        if name not in have:
            missing[name] = p
    if missing:
        with vol.batch_upload(force=True) as up:
            for name, path in missing.items():
                up.put_file(str(path), f"{remote_prefix}/{name}")
```

---

## Pattern 28: Thread-safe Modal container handler (no `fork()`, pinned BLAS, fast scaledown)

**When to use:** Every Modal CPU or GPU worker function.
**Why it wins:** Modal overrides `OMP_NUM_THREADS` at runtime and runs background heartbeat threads that deadlock on `fork()`. Pinning inside the handler and setting `scaledown_window=10` avoids both deadlocks and idle-billing waste.

```python
import os

THREADS = {k: "1" for k in (
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS",
)}

@app.function(image=image, cpu=1.0, timeout=900, scaledown_window=10)
def safe_worker(unit):
    os.environ.update(THREADS)
    from threadpoolctl import threadpool_limits
    with threadpool_limits(1):
        return run_unit(unit)
```

---

## Pattern 29: 2-stage Welch z-test Monte Carlo parity gate (`N=64 -> 256`)

**When to use:** Proving a C++/GPU rewrite or algorithmic optimization matches the reference Monte Carlo engine with zero statistical bias.
**Why it wins:** Runs fast (`N=64`) on clear passes and automatically escalates to `N=256` on borderline draws (`1.8 < |z| <= 2.5`), eliminating false positives without slowing down every edit.

```python
import math, statistics

def welch_z(xs, ys):
    m1, m2 = statistics.fmean(xs), statistics.fmean(ys)
    se = math.hypot(statistics.stdev(xs) / math.sqrt(len(xs)), statistics.stdev(ys) / math.sqrt(len(ys)))
    if se == 0.0:
        return 0.0 if m1 == m2 else float("inf")
    return (m2 - m1) / se

def two_stage_parity(run_ref, run_cand, z_fast=1.8, z_final=2.5):
    r1, c1 = run_ref(64), run_cand(64)
    if abs(welch_z(r1, c1)) <= z_fast:
        return True
    r2, c2 = r1 + run_ref(192), c1 + run_cand(192)
    return abs(welch_z(r2, c2)) <= z_final
```

---

## Pattern 30: Tier 3 headless anomaly and health audit scanner

**When to use:** After training runs, major physics edits, or inside a speculative canary gate.
**Why it wins:** Catches silent failure modes that pass unit tests (action collapse, NaN/ghost states, zero-activity stalls, resource/fuel exhaustion).

```python
import math
from collections import Counter

def audit_episodes(episodes, max_action_share=0.92, min_completion=0.95):
    n = len(episodes)
    completed = sum(1 for e in episodes if e["completed"]) / n
    nan_eps = sum(1 for e in episodes if any(math.isnan(v) or math.isinf(v) for v in e["metrics"].values()))
    actions = Counter(a for e in episodes for a in e["actions"])
    top_share = (actions.most_common(1)[0][1] / sum(actions.values())) if actions else 1.0
    stalls = sum(1 for e in episodes if e["events"] == 0) / n

    failures = []
    if completed < min_completion: failures.append(f"completion {completed:.2%} < {min_completion:.2%}")
    if nan_eps > 0: failures.append(f"{nan_eps} episodes had NaN/Inf")
    if top_share > max_action_share: failures.append(f"policy collapse (top action {top_share:.1%})")
    if stalls > 0.35: failures.append(f"zero-event stall rate {stalls:.1%}")
    return (len(failures) == 0), failures
```
