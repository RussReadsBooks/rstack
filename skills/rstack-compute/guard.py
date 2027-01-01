#!/usr/bin/env python3
"""The scheduler and the watchdog for several runs on one machine.

    guard.py benchmark -- CMD ARG...
        Execute one task alone. Print its wall-clock time and its peak memory.
    guard.py plan [--task-gb G] [--tasks N] [--seconds S]
        Print the allocation a run would get right now, and what limits it.
    guard.py run [--task-gb G] [--tasks N] [--max-workers M | --workers N] [--wait] -- CMD ARG...
        Make a resource request, take the allocation, and execute CMD under the
        watchdog. "{workers}" in CMD becomes the number of workers allocated,
        which is also in the environment as RSTACK_COMPUTE_WORKERS. Each worker's math
        libraries are held to RSTACK_COMPUTE_THREADS threads: one, or more when there
        are fewer workers than idle cores. --workers sets the number of workers
        outright, for I/O-bound work such as downloads and uploads.
    guard.py status
        Show the runs that hold an allocation on this machine, and the pending ones.

Allocations are first come, first served, and pending runs are granted in the
order they asked. Each allocation is a file in the scheduler state
(~/.cache/rstack-compute, or $RSTACK_COMPUTE_DIR), and every `plan` and `run` subtracts the
allocations of the runs that started earlier. A reserve of the machine's cores
and memory is never allocated. When free memory falls below the low-memory
threshold, the watchdog preempts the run that has grown furthest past its
allocation, or else the newest: SIGTERM, then SIGKILL three seconds later.

The words are defined in GLOSSARY.md. Standard library only. macOS and Linux.
"""
import argparse
import contextlib
import fcntl
import functools
import json
import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

GB = 2 ** 30       # what macOS and most people call a GB of memory
RESERVE = 0.20     # the fraction of the cores and of the memory that is never allocated
LOW_MEMORY = 0.10  # the low-memory threshold, as a fraction of total memory
GRACE_S = 2.0      # below the threshold, a run gives each run ahead of it this long to die and free memory
TERM_S = 3.0       # after SIGTERM, a run's processes have this long to exit before SIGKILL
SAMPLE_S = 1.0     # how long the scheduler samples the cores in use outside the guarded runs
POLL_S = 0.5       # how often a pending run checks whether it is first in line and fits
PAST_SHARE, PAST_GB = 0.10, 1.0   # a run is past its allocation when it holds this much more than it was allocated
PENDING = 75       # exit code of `run` when no allocation fits and --wait was not given
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
               "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "NUMBA_NUM_THREADS", "RAYON_NUM_THREADS",
               "POLARS_MAX_THREADS", "JULIA_NUM_THREADS")
STATE = Path(os.environ.get("RSTACK_COMPUTE_DIR") or Path.home() / ".cache" / "rstack-compute")
DARWIN = sys.platform == "darwin"


def say(text):
    with contextlib.suppress(OSError):   # after SIGHUP the terminal is gone, and the cleanup must still happen
        print(f"[guard] {text}", file=sys.stderr, flush=True)


def _out(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True,
                          env=dict(os.environ, LC_ALL="C")).stdout


# ---- the machine ----

def _cgroup(name):
    """The cgroup v2 file `name`, split into words, for this process's cgroup and each one above it."""
    try:
        with open("/proc/self/cgroup") as f:
            d = Path("/sys/fs/cgroup") / next(ln[3:].strip() for ln in f if ln.startswith("0::")).lstrip("/")
    except (OSError, StopIteration):
        return []
    found = []
    for folder in [d, *d.parents]:
        with contextlib.suppress(OSError):
            found.append((folder, (folder / name).read_text().split()))
        if folder == Path("/sys/fs/cgroup"):
            break
    return found


def _cgroup_memory():
    """(the lowest memory.max over the cgroups in bytes, its folder), or (None, None)."""
    caps = [(int(v[0]), d) for d, v in _cgroup("memory.max") if v and v[0].isdigit()]
    return min(caps) if caps else (None, None)


@functools.cache
def cores():
    """(the cores to size runs by, how they were counted). On macOS an efficiency core counts as
    a third of a performance core, and an Intel Mac's hyperthreads are not counted. On Linux it
    is the cores this process may run on, lowered to the cgroup's cpu.max when that is smaller."""
    if DARWIN:
        def n(key):
            with contextlib.suppress(subprocess.CalledProcessError, ValueError, OSError):
                return int(_out("sysctl", "-n", key))
        levels = n("hw.nperflevels")
        if not levels:
            perf = n("hw.physicalcpu") or os.cpu_count() or 2
            return perf, f"{perf} cores"
        counted, parts = 0.0, []
        for i in range(levels):          # Apple names each level: "Efficiency" cores do about a third of the work
            cores = n(f"hw.perflevel{i}.physicalcpu") or 0
            try:
                name = _out("sysctl", "-n", f"hw.perflevel{i}.name").strip()
            except (OSError, subprocess.CalledProcessError):
                name = "Performance" if i == 0 else "Efficiency"
            slow = name.lower().startswith("eff")
            counted += cores / 3 if slow else cores
            parts.append(f"{cores} {name.lower()} cores" + (", counted as a third each" if slow and cores else ""))
        return max(1, int(counted)), " and ".join(parts)
    count = len(os.sched_getaffinity(0))
    caps = [int(v[0]) / int(v[1]) for _, v in _cgroup("cpu.max") if len(v) == 2 and v[0].isdigit()]
    if caps and min(caps) < count:
        return max(1, int(min(caps))), f"the cgroup's cpu.max of {min(caps):g} cores"
    return count, f"{count} cores this process may run on"


@functools.cache
def total_bytes():
    if DARWIN:
        return int(_out("sysctl", "-n", "hw.memsize"))
    return min(_meminfo("MemTotal"), _cgroup_memory()[0] or float("inf"))


def net_bytes():
    """(bytes received, bytes sent) since the machine started, over every network interface but loopback."""
    rx = tx = 0
    try:
        if DARWIN:
            for line in _out("netstat", "-ib").splitlines()[1:]:
                f = line.split()
                if len(f) >= 10 and f[2].startswith("<Link") and not f[0].startswith("lo") \
                        and f[-5].isdigit() and f[-2].isdigit():
                    rx, tx = rx + int(f[-5]), tx + int(f[-2])
        else:
            with open("/proc/net/dev") as fh:
                for line in fh.readlines()[2:]:
                    name, _, data = line.partition(":")
                    if name.strip() != "lo":
                        f = data.split()
                        rx, tx = rx + int(f[0]), tx + int(f[8])
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None
    return rx, tx


def free_disk_gb(path="."):
    return shutil.disk_usage(path).free / GB


def free_bytes():
    """Memory a new process could take without pushing the machine into swap.

    On macOS this is free + speculative + inactive pages, read from vm_stat.
    The `memory_pressure` tool is not used: it has reported 95% free on a machine
    with nearly nine-tenths of its memory in use. On Linux it is MemAvailable, or
    what the cgroup's memory.max leaves, if less.
    """
    if not DARWIN:
        free, (cap, d) = _meminfo("MemAvailable"), _cgroup_memory()
        with contextlib.suppress(OSError, ValueError, TypeError):
            stat = (d / "memory.stat").read_text().split()
            free = min(free, cap - int((d / "memory.current").read_text())
                       + int(stat[stat.index("inactive_file") + 1]))
        return max(0, free)
    lines = _out("vm_stat").splitlines()
    page = int(lines[0].split("page size of")[1].split()[0])
    pages = {}
    for line in lines[1:]:
        name, _, value = line.partition(":")
        value = value.strip().rstrip(".")
        if value.isdigit():
            pages[name.strip()] = int(value)
    return page * (pages["Pages free"] + pages["Pages speculative"] + pages["Pages inactive"])


def _meminfo(key):
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith(key + ":"):
                return int(line.split()[1]) * 1024
    sys.exit(f"guard.py: /proc/meminfo has no {key} line.")


@functools.cache
def machine_started():
    """When the machine last started, in seconds since 1970. A record from before then is stale."""
    if DARWIN:
        return int(_out("sysctl", "-n", "kern.boottime").split("sec =")[1].split(",")[0])
    with open("/proc/stat") as f:
        return next(int(line.split()[1]) for line in f if line.startswith("btime "))


def process_started(pid):
    """When process `pid` started, as text that differs for a reused pid, or None when it is gone."""
    try:
        if DARWIN:
            return _out("ps", "-o", "lstart=", "-p", str(pid)).strip() or None
        with open(f"/proc/{pid}/stat") as f:
            return f.read().rpartition(")")[2].split()[19]
    except (OSError, IndexError, subprocess.CalledProcessError):
        return None


def _snapshot():
    """({pid: (parent pid, process group, CPU seconds so far)}, CPU seconds the cores this process
    may run on have been in use since the machine started, or None on macOS)."""
    rows = {}
    if DARWIN:
        for line in _out("ps", "-A", "-o", "pid=,ppid=,pgid=,time=").splitlines():
            f = line.split()   # the CPU time is printed as 273:54.48, or 1-02:03:04 after a day
            if len(f) == 4:
                days, _, t = f[3].rpartition("-")
                rows[int(f[0])] = (int(f[1]), int(f[2]),
                                   sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
                                   + 86400 * int(days or 0))
        return rows, None
    tick, allowed, busy = os.sysconf("SC_CLK_TCK"), os.sched_getaffinity(0), 0
    with open("/proc/stat") as f:
        for line in f:
            if line.startswith("cpu") and line[3].isdigit() and int(line.split()[0][3:]) in allowed:
                v = [int(x) for x in line.split()[1:9]]
                busy += sum(v) - v[3] - v[4]   # all but idle and iowait
    for d in filter(str.isdigit, os.listdir("/proc")):
        with contextlib.suppress(OSError, IndexError, ValueError):
            with open(f"/proc/{d}/stat") as fh:
                f = fh.read().rpartition(")")[2].split()
            rows[int(d)] = (int(f[1]), int(f[2]), (int(f[11]) + int(f[12])) / tick)
    return rows, busy / tick


def _family(rows, roots, groups):
    """The pids in `roots` or in the process groups `groups`, and every descendant of those."""
    mine, grew = set(roots), True
    while grew:
        grew = False
        for pid, r in rows.items():
            if pid not in mine and (r[0] in mine or r[1] in groups):
                mine.add(pid)
                grew = True
    return mine


def outside_cores():
    """(cores in use over a short sample by processes outside every guarded run, the live allocations).

    The 1-minute load average lags, so a run that started a second ago would not show in it.
    The scheduler counts each guarded run by its allocation instead, and samples the rest.
    """
    try:
        (p1, h1), t1 = _snapshot(), time.monotonic()
        time.sleep(SAMPLE_S)
        (p2, h2), t2 = _snapshot(), time.monotonic()
    except (OSError, ValueError, subprocess.CalledProcessError):
        live = live_records("allocations")
        return max(0.0, os.getloadavg()[0] - sum(a["cores"] for a in live)), live
    live = live_records("allocations")
    guarded = _family(p2, {a["pid"] for a in live}, {a.get("pgid") for a in live})
    used = {pid: max(0.0, r[2] - (p1[pid][2] if pid in p1 else 0.0)) for pid, r in p2.items()}
    in_runs = sum(used[pid] for pid in guarded if pid in used)
    busy = (h2 - h1) if h1 is not None else sum(used.values())
    return max(0.0, (busy - in_runs) / (t2 - t1)), live


def tree(root_pid, pgid):
    """(resident bytes, cores in use, pids) over the run's process group and descendants.
    Summed RSS counts a page that several processes have mapped once for each of them, so it
    overstates what a run of many forked workers holds, and errs toward preempting early."""
    rows = {}
    for line in _out("ps", "-axo", "pid=,ppid=,pgid=,rss=,%cpu=").splitlines():
        f = line.split()
        if len(f) == 5:
            rows[int(f[0])] = (int(f[1]), int(f[2]), int(f[3]), float(f[4]))
    mine = _family(rows, {root_pid}, {pgid})
    return (sum(rows[p][2] for p in mine if p in rows) * 1024,
            sum(rows[p][3] for p in mine if p in rows) / 100, mine)


def end_run(child, pgid, pids):
    """SIGTERM to the run's process group and every process it started, so each can write what
    it has; then SIGKILL to whatever is still there TERM_S seconds later. Returns how the run ended."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for send, target in [(os.killpg, pgid)] + [(os.kill, pid) for pid in pids]:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                send(target, sig)
        deadline = time.time() + TERM_S
        while sig == signal.SIGTERM and time.time() < deadline:
            if child.poll() is not None:
                try:
                    os.killpg(pgid, 0)   # anything left in the group?
                except (ProcessLookupError, PermissionError):
                    return "on SIGTERM"
            time.sleep(0.1)
    child.wait()
    return f"on SIGKILL, {TERM_S:g} s after SIGTERM"


def fmt_s(s):
    return f"{s:.1f} s" if s < 120 else (f"{s / 60:.1f} min" if s < 7200 else f"{s / 3600:.1f} h")


# ---- the scheduler state ----

@contextlib.contextmanager
def locked():
    """Hold the scheduler state, so that reading the allocations and adding one happen together."""
    for kind in ("allocations", "pending"):
        (STATE / kind).mkdir(parents=True, exist_ok=True)
    with open(STATE / "lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def record_path(kind, pid):
    return STATE / kind / f"{pid}.json"


def write_record(kind, r):
    tmp = record_path(kind, r["pid"]).with_suffix(".tmp")
    tmp.write_text(json.dumps(r))
    os.replace(tmp, record_path(kind, r["pid"]))


def new_record(**fields):
    """A record for this process, stamped so that a restart of the machine or a reused pid shows it stale."""
    return dict(pid=os.getpid(), machine=machine_started(), proc=process_started(os.getpid()), **fields)


def live_records(kind):
    """The allocations (or pending runs) of runs still alive, oldest first. A stale record is removed:
    one written before the machine last started, or whose pid now belongs to another process."""
    found = []
    for path in (STATE / kind).glob("*.json"):
        try:
            r = json.loads(path.read_text())
            alive = (abs(r["machine"] - machine_started()) <= 2
                     and r["proc"] is not None and process_started(r["pid"]) == r["proc"])
        except (OSError, ValueError):
            continue
        except (KeyError, TypeError):
            alive = False   # written by an older guard.py, without the stamps
        if not alive:
            path.unlink(missing_ok=True)
            continue
        found.append(r)
    return sorted(found, key=lambda r: (r["started"], r["pid"]))


def past_allocation(a):
    """Bytes a run holds beyond its allocation, or 0 when it is within it. A run that made no
    memory request was allocated none, so it is counted against an even portion per core."""
    allocated = a["memory"]
    if not allocated:
        usable = max(1, int(cores()[0] * (1 - RESERVE)))
        allocated = a["cores"] * total_bytes() * (1 - RESERVE) / usable
    over = a["held"] - allocated
    return over if over > max(PAST_SHARE * allocated, PAST_GB * GB) else 0


def ahead_of(me, live):
    """How many live runs the watchdog preempts before this one: every run further past its
    allocation, and, among the runs that are within theirs, every newer one."""
    mine = past_allocation(me)
    count = 0
    for o in live:
        if o["pid"] == me["pid"]:
            continue
        theirs = past_allocation(o)
        if theirs > mine or (theirs == mine and (o["started"], o["pid"]) > (me["started"], me["pid"])):
            count += 1
    return count


def size(task_gb=None, tasks=None, max_workers=None, workers=None):
    """The allocation a run starting now may have, after the reserve and the earlier runs. The cores
    in use are those allocated to live runs plus a sample of those in use outside them. `workers`
    sets the worker count outright, and the memory check still applies."""
    total, (count, how) = total_bytes(), cores()
    outside, live = outside_cores()
    free = free_bytes()
    others = [a for a in live if a["pid"] != os.getpid()]
    unused = sum(max(0, a["memory"] - a["held"]) for a in others)   # allocated, not yet taken
    allocated = sum(a["cores"] for a in others)
    usable = max(1, int(count * (1 - RESERVE)))
    idle = max(0, round(usable - allocated - outside))
    budget = free - RESERVE * total - unused
    limits = {"--workers": workers} if workers else {"idle cores": idle}
    if task_gb:
        limits["memory"] = int(max(budget, 0) // (task_gb * GB))
    if tasks:
        limits["the number of tasks"] = tasks
    if max_workers:
        limits["--max-workers"] = max_workers
    by = min(limits, key=limits.get)
    fits = limits.get("memory", 1) >= 1 and (workers is not None or idle >= 1) and budget > 0
    return dict(total=total, free=free, cores=count, how=how, usable=usable, idle=idle, outside=outside,
                allocated=allocated, others=others, unused=unused, budget=budget,
                workers=max(1, limits[by]), by=by, fits=fits)


def describe(s):
    return [f"memory: {s['free'] / GB:.0f} GB free of {s['total'] / GB:.0f} GB; "
            f"{max(s['budget'], 0) / GB:.0f} GB to allocate after a {RESERVE:.0%} reserve"
            + (f" and {s['unused'] / GB:.0f} GB allocated to earlier runs" if s["unused"] else ""),
            f"cores: {s['idle']} idle of the {s['usable']} usable ({s['cores']} counted from {s['how']}, "
            f"less the {RESERVE:.0%} reserve); {s['outside']:.1f} in use outside guarded runs"
            + (f"; {len(s['others'])} earlier run(s) hold an allocation of {s['allocated']} cores"
               if s["others"] else "")]


# ---- the commands ----

def plan(a):
    with locked():
        s = size(a.task_gb, a.tasks)
        waiting = live_records("pending")
    print("\n".join(describe(s)))
    if waiting:
        print(f"pending: {len(waiting)} run(s) made a resource request earlier and are waiting. "
              "A run started now is granted after them.")
    if not s["fits"]:
        print(f"pending: one {a.task_gb:g} GB task does not fit now. Wait for an earlier run "
              "to finish, or execute this on other machines.")
        return
    threads = max(1, s["idle"] // s["workers"])
    print(f"allocation: {s['workers']} workers, limited by {s['by']}"
          + (f"; {threads} threads each, since idle cores are left over" if threads > 1 else ""))
    print(f"disk: {free_disk_gb():.0f} GB free here")
    if a.tasks and a.seconds:
        waves = -(-a.tasks // s["workers"])
        print(f"wall-clock time here: about {fmt_s(waves * a.seconds)} "
              f"for {a.tasks} tasks of {fmt_s(a.seconds)} each")
    if s["idle"] < s["usable"] / 4:
        print("this machine is in heavy use, so a run here will be slow. Estimate a run on other machines too.")


def status(_a):
    with locked():
        live, waiting = live_records("allocations"), live_records("pending")
    if not live:
        print("no run holds an allocation on this machine.")
    for a in live:
        print(f"{a['label']}: {a['workers']} workers on {a['cores']} cores, holds {a['held'] / GB:.1f} GB of "
              f"{a['memory'] / GB:.1f} GB allocated, started {fmt_s(time.time() - a['started'])} ago "
              f"(pid {a['pid']})")
    for w in waiting:
        print(f"pending: {w['label']}, waiting {fmt_s(time.time() - w['started'])} (pid {w['pid']})")


def allocate(a):
    """Make the resource request and record the allocation in one locked act. Returns the allocation.
    The request is recorded as pending first, so that pending runs are granted in the order they asked."""
    label = a.label or Path.cwd().name
    me = new_record(label=label, started=time.time())
    with locked():
        write_record("pending", me)
    told = False
    try:
        while True:
            s = None
            with locked():
                ahead = [w for w in live_records("pending") if (w["started"], w["pid"]) < (me["started"], me["pid"])]
                if not ahead:
                    s = size(a.task_gb, a.tasks, a.max_workers, a.workers)
                    if s["fits"]:
                        # with fewer workers than idle cores, each worker gets the spare cores as threads
                        threads = 1 if a.workers else max(1, s["idle"] // s["workers"])
                        n = s["workers"]
                        got = new_record(label=label, workers=n, threads=threads,
                                         cores=min(n, s["usable"]) if a.workers else n * threads,
                                         memory=int(n * (a.task_gb or 0) * GB), held=0, started=time.time())
                        write_record("allocations", got)
                        record_path("pending", me["pid"]).unlink(missing_ok=True)
                        for line in describe(s):
                            say(line)
                        say(f"allocated {n} worker(s) on {got['cores']} core(s)"
                            + (f" and {got['memory'] / GB:.0f} GB" if got["memory"] else "")
                            + f", limited by {s['by']}"
                            + (f"; {threads} threads each" if threads > 1 else ""))
                        if not a.task_gb:
                            say("WARNING: this run made no memory request (--task-gb), so it was allocated "
                                "no memory and is first in line for preemption if its memory grows.")
                        return got
                    if a.wait and not me.get("stuck"):   # a run behind this one without --wait stops waiting
                        me["stuck"] = True
                        write_record("pending", me)
            # Runs ahead that are only being sized are granted within seconds, so wait for them.
            if ahead and not a.wait and not any(w.get("stuck") for w in ahead):
                time.sleep(POLL_S)
                continue
            why = (f"{len(ahead)} earlier run(s) are pending, and runs are granted first come, first served"
                   if ahead else (f"one {a.task_gb:g} GB task does not fit now" if a.task_gb else "no idle core or memory reserve is available right now"))
            if not a.wait:
                for line in describe(s) if s else []:
                    say(line)
                say(f"pending: {why}, so nothing was started. Run again with --wait to start "
                    "when an earlier run finishes, or execute this on other machines.")
                sys.exit(PENDING)
            if not told:
                say(f"pending: {why}. Waiting for an earlier run to finish.")
                told = True
            time.sleep(POLL_S)
    finally:
        record_path("pending", me["pid"]).unlink(missing_ok=True)


def supervise(a, watch):
    if not a.cmd:
        sys.exit("guard.py: give the command after --")
    run = {"pgid": None, "signal": None}

    def on_signal(signum, _frame):
        """SIGTERM, or SIGHUP when the terminal closes: the watchdog stops the run as it would preempt it."""
        if run["pgid"] is None:
            raise SystemExit(128 + signum)   # still pending: the finally clauses remove the records
        run["signal"] = run["signal"] or signum
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGHUP, on_signal)

    env = dict(os.environ)
    got = None
    if watch:
        got = allocate(a)
        env["RSTACK_COMPUTE_WORKERS"] = str(got["workers"])
        a.cmd = [arg.replace("{workers}", str(got["workers"])) for arg in a.cmd]
        threads = got["threads"]
        if DARWIN:   # a sleeping Mac stops the run, so keep it awake while this process lives
            with contextlib.suppress(OSError):
                subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
    else:
        threads = a.threads   # a benchmark runs the way one worker in a full run does
    env["RSTACK_COMPUTE_THREADS"] = str(threads)
    for v in THREAD_VARS:   # set outright, so that a value from the shell or conda cannot override the allocation
        env[v] = str(threads)
    scratch = tempfile.mkdtemp(prefix="rstack-compute-")   # the run's own temporary folder, removed when it ends
    env["TMPDIR"] = env["JOBLIB_TEMP_FOLDER"] = scratch
    try:
        _watch(a, watch, got, env, run)
    finally:
        if got:
            record_path("allocations", got["pid"]).unlink(missing_ok=True)
        shutil.rmtree(scratch, ignore_errors=True)


def _watch(a, watch, got, env, run):
    total = total_bytes()
    threshold = (a.low_memory if watch else LOW_MEMORY) * total
    t0 = time.time()
    try:
        child = subprocess.Popen(a.cmd, env=env, start_new_session=True)
    except OSError as exc:
        sys.exit(f"guard.py: could not start {a.cmd[0]}: {exc}")
    pgid = run["pgid"] = child.pid
    pids = {child.pid}
    try:
        if got:   # so that the scheduler counts the run's processes as its own, not as use outside it
            got["pgid"] = pgid
            write_record("allocations", got)
    except BaseException:
        end_run(child, pgid, pids)
        raise

    def forward(signum, _frame):
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(pgid, signum)
    signal.signal(signal.SIGINT, forward)

    peak, cpu_peak, last_beat, last_write, stopped, how = 0, 0.0, t0, 0.0, None, ""
    low_since, newer_seen = None, None
    tombstone = STATE / "preempted"   # touched by a run that the watchdog preempts
    net_last, net_t = net_bytes(), time.time()
    pids = {child.pid}
    while child.poll() is None:
        try:
            rss, cpu, pids = tree(child.pid, pgid)
        except (subprocess.CalledProcessError, ValueError):
            rss, cpu = 0, 0.0
        peak, cpu_peak = max(peak, rss), max(cpu_peak, cpu)
        free, now = free_bytes(), time.time()
        if got and now - last_write >= 2:
            last_write = now
            got["held"] = rss
            write_record("allocations", got)
        if free < threshold:
            # The run furthest past its allocation is preempted first, then the newest. A run waits
            # while the runs ahead of it are dying, and goes itself when memory is still low a grace
            # period after the last of them changed.
            if got:
                got["held"] = rss
            newer = ahead_of(got, live_records("allocations")) if got else 0
            if low_since is None or newer != newer_seen:
                low_since, newer_seen = now, newer
            try:
                last_stop = now - tombstone.stat().st_mtime
            except OSError:
                last_stop = GRACE_S
            waiting_on_newer = newer > 0 and now - low_since < GRACE_S * (newer + 1)
            if not waiting_on_newer and last_stop >= GRACE_S:
                stopped = (f"free memory fell to {free / GB:.1f} GB, below the low-memory threshold of "
                           f"{threshold / GB:.1f} GB")
                if got:
                    tombstone.touch()
        else:
            low_since, newer_seen = None, None
        if watch and a.memory_limit_gb and rss > a.memory_limit_gb * GB:
            stopped = f"the run reached {rss / GB:.1f} GB, above its memory limit of {a.memory_limit_gb:g} GB"
        if run["signal"]:
            stopped = f"guard.py received {signal.Signals(run['signal']).name}"
        if stopped:
            how = end_run(child, pgid, pids)
            break
        if watch and a.every and now - last_beat >= a.every:
            last_beat = now
            over = (f" (above the {a.task_gb * got['workers']:.0f} GB allocated)"
                    if a.task_gb and rss > a.task_gb * got["workers"] * GB * 1.1 else "")
            disk = free_disk_gb()
            if disk < 10:
                say(f"WARNING: {disk:.1f} GB of disk free. A full disk fails every write.")
            net, net_now = net_bytes(), time.time()
            rate = ""
            if net and net_last and net_now > net_t:
                mb_in = (net[0] - net_last[0]) / (net_now - net_t) / 1e6
                mb_out = (net[1] - net_last[1]) / (net_now - net_t) / 1e6
                rate = f", network {mb_in:.1f} MB/s in and {mb_out:.1f} MB/s out on this machine"
            net_last, net_t = net, net_now
            say(f"{fmt_s(now - t0)}: utilization {cpu / got['cores']:.0%} of {got['workers']} "
                f"worker{'s' if got['workers'] != 1 else ''}, run holds {rss / GB:.1f} GB{over}, "
                f"{free / GB:.0f} GB free{rate}")
        time.sleep(0.2 if now - t0 < 10 else 0.5)

    wall = time.time() - t0
    # Sampling misses a short run's peak; the kernel's own figure for the largest child covers it.
    ru = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    peak = max(peak, ru if DARWIN else ru * 1024)
    if stopped:
        word = "PREEMPTED" if "low-memory threshold" in stopped else "STOPPED"
        say(f"{word} the run and everything it started, which ended {how}: {stopped}. "
            f"It had run {fmt_s(wall)}. Finished results are on disk when the handler writes each one as it "
            "goes. Run it again to do the rest.")
        sys.exit(128 + run["signal"] if run["signal"] else 137)
    code = child.returncode
    say(f"{'finished' if watch else 'benchmark'}: wall-clock time {fmt_s(wall)}, peak memory "
        f"{peak / GB:.2f} GB, peak {cpu_peak:.1f} cores in use, exit code {code}")
    sys.exit(code if code >= 0 else 128 - code)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("benchmark", help="execute one task alone and print its wall-clock time and peak memory")
    s.add_argument("--threads", type=int, default=1,
                   help="math-library threads for the task (default 1, as one worker in a full run has)")
    s.add_argument("cmd", nargs=argparse.REMAINDER)
    s = sub.add_parser("plan", help="print the allocation a run would get right now")
    s.add_argument("--task-gb", type=float, help="peak memory of one task, from `benchmark`")
    s.add_argument("--tasks", type=int, help="how many tasks there are")
    s.add_argument("--seconds", type=float, help="wall-clock time of one task, from `benchmark`")
    s = sub.add_parser("run", help="take an allocation and execute a command under the watchdog")
    s.add_argument("--task-gb", type=float, help="peak memory of one task, from `benchmark`")
    s.add_argument("--tasks", type=int, help="how many tasks there are")
    s.add_argument("--max-workers", type=int, help="never start more workers than this")
    s.add_argument("--workers", type=int, help="start exactly this many workers, for I/O-bound work such as "
                   "downloads and uploads (the memory check still applies)")
    s.add_argument("--wait", action="store_true", help="stay pending until an allocation fits")
    s.add_argument("--label", help="name for this run in `status` (default: the folder's name)")
    s.add_argument("--memory-limit-gb", type=float, help="stop the run if it holds more than this")
    s.add_argument("--every", type=float, default=30, help="seconds between heartbeats (0 for none)")
    s.add_argument("--low-memory", type=float, default=LOW_MEMORY,
                   help="the low-memory threshold, as a fraction of total memory")
    s.add_argument("cmd", nargs=argparse.REMAINDER)
    sub.add_parser("status", help="show the runs that hold an allocation, and the pending ones")
    a = p.parse_args()
    if a.mode == "plan":
        return plan(a)
    if a.mode == "status":
        return status(a)
    if a.mode == "run" and a.workers is not None and a.workers < 1:
        p.error("--workers must be 1 or more")
    if a.cmd and a.cmd[0] == "--":
        a.cmd = a.cmd[1:]
    supervise(a, watch=a.mode == "run")


if __name__ == "__main__":
    main()
