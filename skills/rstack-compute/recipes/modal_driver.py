"""A driver that fans a job out to Modal and rolls it up. Copy it into the project and edit the
four parts marked EDIT. Everything else is the part that is the same in every project.

    python modal_driver.py              run the job
    python modal_driver.py --demo       run a 40-unit toy job, to prove the account and the recipe

What it does, in the words of GLOSSARY.md: it drops every unit that is a cache hit, cuts the rest
into tasks, dispatches them through several apps to raise the launch rate, writes each result
under its cache key, records telemetry, stops every app on a circuit breaker, reads every map to
its end, retries the units left without a result one unit a task while the workers are warm, and
checks at the end that every unit of the scope is accounted for.
"""
import contextlib
import hashlib
import importlib.util
import json
import os
import queue
import re
import statistics
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

import modal

# ---- EDIT 1: the job -----------------------------------------------------------------------
APP = "rstack-compute"                # also the tag: every resource of this job carries this name
STAGE, CACHE_VERSION = "simulate", 1  # raise CACHE_VERSION when a change alters the results
DEFAULTS = {}                         # parameter -> default value. A parameter at its default stays out of the
                                      # cache key, so adding a parameter with its default keeps every cached result
PINS = ["numpy"]                      # the project's dependencies, pinned to exact versions
LOCAL_PACKAGES = []                   # the project's own importable packages, such as ["mysim"], shipped to the workers
CORES = 1.0                           # cores per container, or (reserved, burst) such as (1.0, 3.0). Prefer 1.0 for
                                      # CPU fan-out; never fork() inside a Modal container (deadlocks heartbeat threads)
GPU = None                            # a GPU type such as "L4", or a list such as ["L40S", "L4"] as a fallback order
MEMORY_MB = (1024, 2048)              # (request, memory limit) per container: twice what you expect
MAX_CONTAINERS = 8                    # the parallelism: nine-tenths of the account limit, or the useful parallelism
APPS = 1                              # Modal starts a few containers a second per app, so more apps launch faster
CHUNK_SIZE = 5                        # units per task: about two minutes of computing. Raised to CORES when smaller
TASK_TIMEOUT_S = 600                  # timeout per task: five times the expected task, then ten times the median
SCALEDOWN_WINDOW_S = 10               # shut idle containers down fast so no dollars burn after completion
PRICE_PER_CORE_S = None               # dollars per core-second, per GiB-second and per GPU-second. Fill all three
PRICE_PER_GIB_S = None                # from Modal's price list (modal.com/pricing) before a real run: the spend
PRICE_PER_GPU_S = None                # and the spend alert are computed from them
ESTIMATE = None                       # the plan's estimate of the spend, in dollars: a spend alert past 1.6 times it
MAX_BUDGET_USD = None                 # optional hard stop in dollars (aborts launch if ESTIMATE exceeds this)
CACHE = Path("cache")                 # where results land, each under its cache key
# ----------------------------------------------------------------------------------------------

FILES = "files"                       # a unit lists its input files under this key (see units)
THREADS = {v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                            "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS")}
MAX_RETRIES = 2                       # Modal's retries of a failed task, and the driver's rounds for units left over
HANG_MIN_S, HEARTBEAT_S = 300.0, 30.0
MAP_INPUTS = 900                      # Modal runs at most 1,000 inputs of one map at once, so larger jobs use several maps


def units():
    """EDIT 2: the scope, as a list of units. A unit is plain data: numbers, strings, a dict.

    A unit that reads input files names them under "files", such as {"seed": 3, "files": ["data/mesh.h5"]}.
    The cache key then takes each file's content hash and not its path, so a file moved or renamed
    keeps its results and a file edited in place recomputes them. The workers cannot read these paths:
    put the files on a Volume (see MODAL.md) and have compute read them there."""
    return [{"seed": i} for i in range(40)]


def compute(unit):
    """EDIT 3: the math for one unit. Runs in a container, with every parameter of DEFAULTS filled in. Returns bytes."""
    import numpy as np
    rng = np.random.default_rng(unit["seed"])        # the seed is a parameter of the unit
    return json.dumps({"seed": unit["seed"], "mean": float(rng.normal(size=200_000).mean())}).encode()


def check(unit, result):
    """EDIT 4: raise when a result is not sound. Runs in the container, before the result is returned."""
    value = json.loads(result)["mean"]
    if not abs(value) < 1.0:
        raise ValueError(f"mean {value} is outside what any right answer could be")


# ---- the cache key ---------------------------------------------------------------------------

def file_hashes(paths, memo):
    """The content hash of each file. memo keeps them by (path, size, modification time), so an
    unchanged file is not read again at the next launch."""
    out = []
    for p in paths:
        p = Path(p).resolve()
        st = p.stat()
        known = memo.get(str(p))
        if not known or known[:2] != [st.st_size, st.st_mtime_ns]:
            h = hashlib.sha256()
            with open(p, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    h.update(block)
            known = memo[str(p)] = [st.st_size, st.st_mtime_ns, h.hexdigest()]
        out.append(known[2])
    return out


def cache_key(unit, memo):
    """The stage and its cache version, the parameters that differ from DEFAULTS, and the content of
    the unit's input files. Nothing about the code, the machine or the chunk size."""
    params = {k: v for k, v in unit.items() if k != FILES and not (k in DEFAULTS and DEFAULTS[k] == v)}
    parts = {"stage": STAGE, "version": CACHE_VERSION, "unit": params}
    if unit.get(FILES):
        parts["files"] = file_hashes(unit[FILES], memo)
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def code_hash():
    """A hash of this file and of every .py file in LOCAL_PACKAGES: recorded with each result, never in the key."""
    h = hashlib.sha256(Path(__file__).read_bytes())
    for name in LOCAL_PACKAGES:
        spec = importlib.util.find_spec(name)
        if spec is None:
            sys.exit(f"LOCAL_PACKAGES names {name!r}, which this Python cannot import. Run from the project's root.")
        for root in map(Path, spec.submodule_search_locations or [spec.origin]):
            for p in sorted(root.rglob("*.py")) if root.is_dir() else [root]:
                h.update(str(p.relative_to(root.parent)).encode())
                h.update(p.read_bytes())
    return h.hexdigest()[:12]


# ---- inside the container --------------------------------------------------------------------

def reserved_cores():
    return CORES[0] if isinstance(CORES, tuple) else CORES


def gpu_count():
    first = GPU[0] if isinstance(GPU, (list, tuple)) else GPU
    return int(str(first).split(":")[1]) if first and ":" in str(first) else (1 if first else 0)


def container_age_s():
    """Seconds since this container's first process started, read from Linux. Measured in the
    container itself, so the laptop's clock and the driver's age play no part."""
    try:
        uptime = float(Path("/proc/uptime").read_text().split()[0])
        started = int(Path("/proc/1/stat").read_text().rsplit(")", 1)[1].split()[19])
        return round(uptime - started / os.sysconf("SC_CLK_TCK"), 2)
    except (OSError, ValueError, IndexError):
        return None


def gpu_name():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=30).stdout
        return ", ".join(sorted(set(out.split("\n")) - {""})) or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def run_unit(key, unit):
    """One unit in a worker: compute it, check it and time it. A unit's own failure is a result too.
    sig names the exception type and where it was raised, which unit-specific values do not change."""
    ts = time.time()
    try:
        full = dict(DEFAULTS, **unit)
        result = compute(full)
        check(full, result)
        return dict(key=key, ok=True, result=result, seconds=time.time() - ts)
    except Exception as e:  # noqa: BLE001 -- recorded and returned, and the task goes on
        where = traceback.extract_tb(e.__traceback__)[-1]
        return dict(key=key, ok=False, error=traceback.format_exc(limit=-4),
                    sig=f"{type(e).__name__} at {where.filename}:{where.lineno}", seconds=time.time() - ts)


def in_processes(pairs, n):
    """Run a task's units across n worker threads or processes safely.

    Never call fork() inside a Modal container: Modal runs background network heartbeat
    threads, and forking while a thread holds a lock causes silent 900 s heartbeat deadlocks
    at scale. For Python CPU work, prefer CORES = 1.0 with more containers; when CORES >= 2
    is needed (e.g., C/NumPy/BLAS work that releases the GIL), use threads with pinned BLAS.
    """
    from concurrent.futures import ThreadPoolExecutor
    from threadpoolctl import threadpool_limits

    m = min(n, len(pairs))
    with threadpool_limits(1), ThreadPoolExecutor(max_workers=m) as ex:
        futs = [ex.submit(run_unit, key, unit) for key, unit in pairs]
        return [f.result() for f in futs]


def handler(task):
    """One task: a few units. Runs in a container and returns their results and the telemetry."""
    # Modal sets the thread variables to the container's cores at run time, over the image's
    # environment, and a library loaded earlier has already read them. Pin them here and cap every
    # loaded math library at one thread, or results differ in the last digits from a one-thread run.
    os.environ.update(THREADS)
    from threadpoolctl import threadpool_limits
    t0 = time.time()
    first = "RSTACK_COMPUTE_STARTED" not in os.environ  # set once, in this container's process
    if first:
        os.environ["RSTACK_COMPUTE_STARTED"] = "1"
        os.environ["RSTACK_COMPUTE_GPU"] = gpu_name() if GPU else ""
    age_s = container_age_s() if first else 0.0
    pairs, n = task["units"], max(1, int(reserved_cores()))
    if n > 1 and len(pairs) > 1:
        out = in_processes(pairs, n)
    else:
        with threadpool_limits(1):
            out = [run_unit(key, unit) for key, unit in pairs]
    telemetry = dict(container=os.environ.get("MODAL_TASK_ID", "?"), first_task=first, startup_s=age_s,
                     task_s=time.time() - t0, code=task["code"], workers=n,
                     spec=dict(cores=CORES, memory_mb=MEMORY_MB, gpu=GPU),
                     gpu_name=os.environ.get("RSTACK_COMPUTE_GPU") or None)
    return dict(units=out, telemetry=telemetry)


# ---- on the driver ---------------------------------------------------------------------------

def build(k=0):
    """One app and its function. The image holds the dependencies, then the project's packages as
    the last layer, and the handler travels serialized with the function."""
    image = modal.Image.debian_slim(python_version=f"{sys.version_info.major}.{sys.version_info.minor}")
    install = getattr(image, "uv_pip_install", None) or image.pip_install    # uv builds faster; older Modal lacks it
    extra = [] if any(re.split(r"[<>=!~\[; ]", p)[0] == "threadpoolctl" for p in PINS) else ["threadpoolctl"]
    image = install(*PINS, *extra).env(THREADS)
    if LOCAL_PACKAGES:
        image = image.add_local_python_source(*LOCAL_PACKAGES)    # last, so an edit to the code rebuilds nothing
    app = modal.App(APP if k == 0 else f"{APP}-{k}")
    fn = app.function(image=image, cpu=CORES, memory=MEMORY_MB, timeout=TASK_TIMEOUT_S,
                      scaledown_window=SCALEDOWN_WINDOW_S,
                      max_containers=max(1, MAX_CONTAINERS // APPS), serialized=True, name="handler",
                      retries=modal.Retries(max_retries=MAX_RETRIES, initial_delay=2.0),
                      **({"gpu": GPU} if GPU else {}))(handler)
    return app, fn


def spend_rate():
    """Dollars per container-second at the requested cores, memory and GPUs, or None without prices."""
    if PRICE_PER_CORE_S is None and PRICE_PER_GIB_S is None and PRICE_PER_GPU_S is None:
        return None
    gib = (MEMORY_MB[0] if isinstance(MEMORY_MB, tuple) else MEMORY_MB) / 1024
    return (reserved_cores() * (PRICE_PER_CORE_S or 0) + gib * (PRICE_PER_GIB_S or 0)
            + gpu_count() * (PRICE_PER_GPU_S or 0))


class CircuitBreaker(Exception):
    pass


def check_orphans():
    """Verify zero lingering apps matching APP are still running on Modal."""
    try:
        out = subprocess.run(["modal", "app", "list"], capture_output=True, text=True, timeout=30)
        if out.returncode != 0:
            print(f"ERROR: `modal app list` failed (exit {out.returncode}): {out.stderr.strip()}", flush=True)
            return False
        hits = [ln for ln in out.stdout.splitlines() if APP in ln and ("ephemeral" in ln or "deployed" in ln)]
        if hits:
            print(f"WARNING: active Modal apps matching {APP!r}:\n" + "\n".join(hits), flush=True)
            return False
        print(f"verified: 0 active Modal apps matching {APP!r}", flush=True)
        return True
    except (OSError, subprocess.SubprocessError) as e:
        print(f"could not run `modal app list`: {e}", flush=True)
        return False


def run(detach=False):
    if MAX_BUDGET_USD is not None and ESTIMATE is not None and ESTIMATE > MAX_BUDGET_USD:
        sys.exit(f"Aborted: ESTIMATE (${ESTIMATE:.2f}) exceeds MAX_BUDGET_USD (${MAX_BUDGET_USD:.2f}).")
    scope = units()
    CACHE.mkdir(parents=True, exist_ok=True)
    memo_path = CACHE / ".file-hashes.json"
    memo = json.loads(memo_path.read_text()) if memo_path.exists() else {}
    keys = {cache_key(u, memo): u for u in scope}
    memo_path.write_text(json.dumps(memo))
    assert len(keys) == len(scope), "two units have the same cache key"
    have = {p.name for p in CACHE.iterdir() if not p.name.startswith(".")}   # list the cache once
    hits = [k for k in keys if k in have]
    misses = [k for k in keys if k not in have]
    code = code_hash()
    workers = max(1, int(reserved_cores()))
    chunk = max(CHUNK_SIZE, workers)
    rate = spend_rate()
    print(f"scope {len(scope)} units: {len(hits)} cache hits, {len(misses)} cache misses", flush=True)
    if chunk != CHUNK_SIZE:
        print(f"chunk size raised from {CHUNK_SIZE} to {chunk}, one unit for each worker in a container", flush=True)
    if rate is not None and GPU and PRICE_PER_GPU_S is None:
        print("PRICE_PER_GPU_S is not set, so the spend leaves out the GPUs", flush=True)

    done, failed, sigs, errs = set(), {}, {}, {}
    task_s, unit_s, startup_s, gpus = [], [], [], set()
    lock, t0 = threading.Lock(), time.time()
    container_s, first_dispatch, last_result, alerted = [0.0], [None], [time.time()], [False]
    trip, tripped = threading.Event(), []

    def tasks_of(key_list, size):
        return [dict(units=[[k, keys[k]] for k in key_list[i:i + size]], code=code)
                for i in range(0, len(key_list), size)]

    def spend():
        return container_s[0] * rate if rate is not None else None

    def settled(k):
        """A unit whose last two attempts failed with the same error is not retried again."""
        e = errs.get(k, [])
        return len(e) >= 2 and e[-1] == e[-2]

    def fold(res):
        """Take one task's return: write each result atomically, record the telemetry, trip the breaker."""
        with lock:
            tel = res["telemetry"]
            last_result[0] = time.time()
            task_s.append(tel["task_s"])
            container_s[0] += tel["task_s"] + (tel["startup_s"] or 0.0)
            if tel["first_task"] and tel["startup_s"] is not None:
                startup_s.append(tel["startup_s"])
            if tel["gpu_name"]:
                gpus.add(tel["gpu_name"])
            with open(CACHE / ".telemetry.jsonl", "a") as f:
                f.write(json.dumps(dict(tel, at=time.time() - t0, units=len(res["units"]))) + "\n")
            for r in res["units"]:
                unit_s.append(r["seconds"])
                if r["key"] in done:               # a retried task's first copy came back after all
                    continue
                if r["ok"]:
                    tmp = CACHE / f".{r['key']}.tmp"
                    tmp.write_bytes(r["result"])
                    os.replace(tmp, CACHE / r["key"])
                    done.add(r["key"])
                    failed.pop(r["key"], None)
                else:
                    failed[r["key"]] = r["error"]
                    sigs[r["key"]] = r["sig"]
                    errs.setdefault(r["key"], []).append(r["error"])
            if ESTIMATE and spend() is not None and spend() > 1.6 * ESTIMATE and not alerted[0]:
                alerted[0] = True
                print(f"SPEND ALERT: about ${spend():.2f} spent, past 1.6 times the estimate of ${ESTIMATE:.2f}. "
                      "The run keeps going.", flush=True)
            seen = len(done) + len(failed)
            kinds = {sigs[k] for k in failed}
            if not done and len(failed) >= 10 and len(kinds) == 1:
                raise CircuitBreaker(f"the first {len(failed)} units all failed with {kinds.pop()}:\n"
                                     + next(iter(failed.values())))
            if first_dispatch[0] is not None and time.time() - first_dispatch[0] < 60 and seen >= 20 and len(failed) > seen / 5:
                raise CircuitBreaker(f"{len(failed)} of the first {seen} units failed in the first minute:\n"
                                     + next(iter(failed.values())))

    def consume(fn, tasks):
        """Dispatch the tasks and fold each result as it lands, until every map has ended. A map is
        never abandoned: a task that hangs is stopped by Modal at its timeout and retried by Modal."""
        q, end = queue.Queue(), object()
        n_maps = max(1, -(-len(tasks) // MAP_INPUTS))

        def pump(shard):
            with lock:
                if first_dispatch[0] is None:
                    first_dispatch[0] = last_result[0] = time.time()
            try:
                for res in fn.map(shard, order_outputs=False, return_exceptions=True):
                    q.put(res)
            except BaseException as e:  # noqa: BLE001 -- the map itself failed: its units are orphaned
                q.put(e)
            q.put(end)
        for i in range(n_maps):           # several maps at once, each fed every n-th task
            threading.Thread(target=pump, args=(tasks[i::n_maps],), daemon=True).start()
        ended = 0
        while ended < n_maps and not trip.is_set():
            try:
                res = q.get(timeout=1.0)
            except queue.Empty:
                continue
            if res is end:
                ended += 1
            elif isinstance(res, BaseException):     # a container died, or a task hit its timeout, every retry
                if "Timeout" in type(res).__name__:  # each attempt ran to the timeout: count it in the spend
                    with lock:
                        container_s[0] += (MAX_RETRIES + 1) * TASK_TIMEOUT_S
                print(f"a task failed after Modal's retries ({res!r:.160}). Its units are retried "
                      "when the maps end.", flush=True)
            else:
                fold(res)

    def fan(k, app, fn, group):
        """One app: its maps (or detached spawns), then leftover units one-per-task while warm."""
        owned = [key for t in group for key, _ in t["units"]]
        try:
            with app.run(detach=detach):
                if detach:
                    # .spawn() keeps remote tasks alive across local disconnects; persist call IDs
                    with lock:
                        if first_dispatch[0] is None:
                            first_dispatch[0] = last_result[0] = time.time()
                    calls = [fn.spawn(t) for t in group]
                    manifest = CACHE / f".spawn-{APP}-{k}.json"
                    manifest.write_text(json.dumps({
                        "app": APP if k == 0 else f"{APP}-{k}",
                        "app_id": getattr(app, "app_id", None),
                        "call_ids": [c.object_id for c in calls],
                    }, indent=2))
                    for idx, c in enumerate(calls):
                        if trip.is_set():
                            c.cancel(terminate_containers=True)
                            continue
                        try:
                            fold(c.get(timeout=TASK_TIMEOUT_S + 60))
                        except CircuitBreaker:
                            for rem in calls[idx + 1:]:
                                with contextlib.suppress(Exception):
                                    rem.cancel(terminate_containers=True)
                            raise
                        except Exception as e:  # noqa: BLE001
                            print(f"spawned task failed ({e!r:.160}); will retry if needed.", flush=True)
                else:
                    consume(fn, group)
                for attempt in range(MAX_RETRIES):
                    with lock:
                        left = [key for key in owned if key not in done and not settled(key)]
                    if not left or trip.is_set():
                        break
                    print(f"app {k}, retry {attempt + 1}: {len(left)} units without a result, one unit a task",
                          flush=True)
                    consume(fn, tasks_of(left, 1))
        except CircuitBreaker as e:
            tripped.append(e)
            trip.set()
        except BaseException as e:  # noqa: BLE001 -- the app failed: its units without a result are orphaned
            print(f"app {k} ended with an error ({e!r:.200}). Its units without a result count as orphaned.",
                  flush=True)

    def heartbeat(fns, stop):
        while not stop.wait(HEARTBEAT_S):
            runners = backlog = unknown = 0
            for fn in fns:
                try:
                    s = fn.get_current_stats()
                    runners, backlog = runners + s.num_total_runners, backlog + s.backlog
                except Exception:  # noqa: BLE001
                    unknown += 1
            live = f"{runners} containers, {backlog} tasks queued" + (f" ({unknown} apps unknown)" if unknown else "")
            with lock:
                med = statistics.median(task_s) if task_s else 0.0
                s = spend()
                cash = f", about ${s:.2f} spent" if s is not None else ""
                quiet = time.time() - last_result[0]
                hang_s = max(HANG_MIN_S, 5 * med) if task_s else 3 * HANG_MIN_S
                hang = (f". HANG: no result for {quiet:.0f} s. Modal stops a task at its {TASK_TIMEOUT_S} s "
                        "timeout and retries it, and the maps keep going") if first_dispatch[0] and quiet > hang_s else ""
                print(f"heartbeat {time.time() - t0:.0f} s: {len(done)}/{len(misses)} units done, "
                      f"{len(failed)} failed, {live}, median task {med:.1f} s{cash}{hang}", flush=True)

    if misses:
        builds = [build(k) for k in range(APPS)]
        tasks = tasks_of(misses, chunk)
        groups = [tasks[k::APPS] for k in range(APPS)]
        stop = threading.Event()
        threading.Thread(target=heartbeat, args=([fn for _, fn in builds], stop), daemon=True).start()
        threads = [threading.Thread(target=fan, args=(k, *builds[k], groups[k]), daemon=True)
                   for k in range(APPS) if groups[k]]
        for th in threads:
            th.start()
        try:
            while any(th.is_alive() for th in threads):
                if trip.wait(1.0):                  # a breaker in any app stops every app
                    for app, _ in builds:
                        try:
                            app.stop()
                        except Exception:  # noqa: BLE001 -- an app not running has nothing to stop
                            pass
                    for th in threads:
                        th.join(timeout=60)
                    raise tripped[0]
        finally:
            stop.set()

    # account for every unit of the scope: a cache hit, a new result, or a recorded failure
    for k in misses:
        if k not in done and k not in failed:
            failed[k] = "ORPHANED: no result after every retry"
    counts = dict(scope=len(scope), cache_hits=len(hits), computed=len(done), failed=len(failed))
    assert counts["cache_hits"] + counts["computed"] + counts["failed"] == counts["scope"], counts
    wall = time.time() - t0
    summary = dict(counts, wall_clock_s=round(wall, 1),
                   median_task_s=round(statistics.median(task_s), 2) if task_s else None,
                   median_startup_s=round(statistics.median(startup_s), 1) if startup_s else None,
                   containers_started=len(startup_s),
                   parallel_efficiency=round(sum(unit_s) / wall / (len(startup_s) * workers), 2) if startup_s else None,
                   core_seconds=round(container_s[0] * reserved_cores(), 1),
                   spend_usd=round(spend(), 4) if spend() is not None else None)
    if GPU:
        summary["gpus"] = sorted(gpus)
    print(json.dumps(summary), flush=True)
    for k, err in list(failed.items())[:5]:
        print(f"FAILED {keys[k]}: {err.strip().splitlines()[-1]}", flush=True)
    return summary


if __name__ == "__main__":
    if "--check-orphans" in sys.argv:
        sys.exit(0 if check_orphans() else 1)
    if "--demo" in sys.argv:
        APP, CACHE = "rstack-compute-demo", Path.home() / ".cache" / "rstack-compute-demo"
    try:
        summary = run(detach="--detach" in sys.argv)
        sys.exit(1 if summary["failed"] else 0)
    except CircuitBreaker as e:
        print(f"CIRCUIT BREAKER: {e}\nEvery app has stopped. Fix the cause and run again. Cached results stay.",
              flush=True)
        os._exit(2)   # leave at once: the threads still reading from Modal would only print noise
