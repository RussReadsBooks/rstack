# Patterns 31 to 36: Optimization, tail control, and resilience

Generic patterns from [../../TUNE.md](../../TUNE.md) and [../../../../docs/GLOSSARY.md](../../../../docs/GLOSSARY.md) for fast search, spot-safe checkpointing, and tail-latency control.

---

## Pattern 31: Catalog enumeration and hard-constraint pruning before search

**When to use:** Design spaces made of discrete parts, catalog choices, or firm physical constraints.
**Why it wins:** Pruning infeasible combinations before calling the solver cuts evaluations by 5x to 50x, and enumerating a finite catalog in parallel beats hours of blind search.

```python
import itertools

def enumerate_feasible(catalog_a, catalog_b, max_mass_kg, min_margin):
    feasible = []
    for a, b in itertools.product(catalog_a, catalog_b):
        if a["mass_kg"] + b["mass_kg"] > max_mass_kg:
            continue   # hard constraint: never pay to simulate an infeasible design
        if a["rating"] < min_margin * b["load"]:
            continue
        feasible.append({"a": a["id"], "b": b["id"]})
    return feasible
```

---

## Pattern 32: 2-stage Successive Halving multi-fidelity screening

**When to use:** Expensive Monte Carlo or simulation-based optimization where bad candidates fail obviously at low sample count.
**Why it wins:** Screening at low `n_fast` and promoting only the top fraction to full `n_full` cuts search cost 2x to 3x while reporting every final number at full fidelity.

```python
def successive_halving(candidates, eval_fn, n_fast=16, n_full=256, keep_frac=0.25):
    screened = [(eval_fn(c, n_fast), c) for c in candidates]
    screened.sort(key=lambda x: x[0])
    n_keep = max(1, int(len(screened) * keep_frac))
    finalists = [(eval_fn(c, n_full), c) for _, c in screened[:n_keep]]
    finalists.sort(key=lambda x: x[0])
    return finalists  # every reported score is full-fidelity
```

---

## Pattern 33: Ask-and-tell batch Pareto optimization with NaN/Inf guards

**When to use:** Continuous or mixed-integer multi-objective trade studies where evaluation times vary across workers.
**Why it wins:** Keeps all workers full via ask-and-tell, returns the true Pareto front instead of an invented weighted score, and guards NaN/Inf so broken points can never win.

```python
import math

def is_valid_objectives(raw_tuple):
    return all(v is not None and math.isfinite(float(v)) for v in raw_tuple)

# With Optuna (multi-objective NSGA-II / TPE): fail invalid trials rather than faking a penalty
# study = optuna.create_study(directions=["minimize", "minimize"])
# trials = [study.ask() for _ in range(n_workers)]
# results = pool.map(evaluate_design, trials)
# for t, raw in zip(trials, results):
#     if is_valid_objectives(raw):
#         study.tell(t, tuple(float(v) for v in raw))
#     else:
#         study.tell(t, state=optuna.trial.TrialState.FAIL)
```

---

## Pattern 34: Atomic checkpoint/resume + `SIGTERM` spot-preemption handler

**When to use:** Any single unit running longer than ~10 minutes, or any job running on spot/preemptible cloud machines.
**Why it wins:** Catching `SIGTERM` (sent ~2 minutes before spot reclamation) and writing atomic checkpoints every few minutes ensures preemptions lose near-zero work.

```python
import json, os, signal, time
from pathlib import Path

STOP = False
def _on_term(_signum, _frame):
    global STOP
    STOP = True

signal.signal(signal.SIGTERM, _on_term)

def save_ckpt(path: Path, state: dict):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state), encoding="utf-8")
    os.replace(tmp, path)

def run_resumable(ckpt_path: Path, max_steps: int, ckpt_every_s: float = 180.0):
    state = json.loads(ckpt_path.read_text()) if ckpt_path.exists() else {"step": 0}
    last = time.time()
    while state["step"] < max_steps:
        state["step"] += 1  # do one unit of work
        if STOP or (time.time() - last) >= ckpt_every_s:
            save_ckpt(ckpt_path, state)
            last = time.time()
            if STOP:
                raise SystemExit(143)  # signal preemption (non-zero) so the queue requeues from checkpoint
    save_ckpt(ckpt_path, state)  # persist final completed state before returning
    return state
```

---

## Pattern 35: Shuffled-100-first + largest-first ordering and shrinking tail chunks

**When to use:** Any sweep of hundreds to millions of units with varying compute cost.
**Why it wins:** The first 100 shuffled units give an unbiased early signal across the whole design space, largest-first prevents a huge unit from sitting alone at the end, and shrinking chunk sizes cut tail latency in half.

```python
import random

def order_units(units, cost_fn, sample_n=100, seed=42):
    rng = random.Random(seed)
    idx = list(range(len(units)))
    rng.shuffle(idx)
    head = [units[i] for i in idx[:sample_n]]
    tail = sorted((units[i] for i in idx[sample_n:]), key=cost_fn, reverse=True)
    return head + tail

def next_chunk_size(remaining_units, parallelism, base_chunk, min_chunk=1):
    return max(min_chunk, min(base_chunk, max(1, remaining_units // max(1, 2 * parallelism))))
```

---

## Pattern 36: Reusable circuit breaker and stall watchdog

**When to use:** Any distributed driver dispatching tasks to cloud containers or local worker pools.
**Why it wins:** Stops a broken fleet within 60 seconds (saving 95%+ of wasted spend) and detects silent hangs when a provider drops an input without raising.

```python
import time

class FleetGuard:
    def __init__(self, hang_min_s=300.0):
        self.t0 = time.time()
        self.last_result = self.t0
        self.done = 0
        self.failed_sigs = []
        self.hang_min_s = hang_min_s

    def record(self, ok: bool, sig: str = ""):
        self.last_result = time.time()
        if ok:
            self.done += 1
        else:
            self.failed_sigs.append(sig)
        total = self.done + len(self.failed_sigs)
        if self.done == 0 and len(self.failed_sigs) >= 10 and len(set(self.failed_sigs)) == 1:
            raise RuntimeError(f"Circuit breaker: first 10 units failed identically ({sig})")
        if (time.time() - self.t0) < 60 and total >= 20 and len(self.failed_sigs) > total * 0.2:
            raise RuntimeError(f"Circuit breaker: >20% failure rate in minute 1 ({len(self.failed_sigs)}/{total})")

    def is_stalled(self, median_task_s: float) -> bool:
        return (time.time() - self.last_result) > max(self.hang_min_s, 5.0 * median_task_s)
```
