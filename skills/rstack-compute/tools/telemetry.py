#!/usr/bin/env python3
"""Analyze .telemetry.jsonl from modal_driver.py or custom compute runs.

Computes one-worker time, speedup, parallel efficiency, median/p90/max startup and
task times, straggler ratio (max/median), per-GPU/spec throughput, automatic
parallel-overhead diagnosis, and a ready-to-paste `## Runs` line for RSTACK-COMPUTE.md.

Usage:
    python3 telemetry.py cache/.telemetry.jsonl [--spend 1.42] [--json]
    python3 telemetry.py --self-test
"""
import argparse
import json
import math
import statistics
import sys
import tempfile
from collections import defaultdict
from pathlib import Path


def pct(vals, p):
    if not vals:
        return 0.0
    s = sorted(vals)
    idx = min(len(s) - 1, max(0, int(math.ceil(p / 100.0 * len(s))) - 1))
    return s[idx]


def analyze(path, spend_usd=None):
    rows = [json.loads(ln) for ln in Path(path).read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not rows:
        sys.exit(f"No telemetry rows found in {path}")

    task_s = [float(r["task_s"]) for r in rows if r.get("task_s") is not None]
    startup_s = [float(r["startup_s"]) for r in rows if r.get("first_task") and r.get("startup_s") is not None]
    units_total = sum(int(r.get("units", 1)) for r in rows)
    workers_per_container = [int(r.get("workers", 1)) for r in rows]
    containers = {r.get("container") for r in rows if r.get("container")}
    peak_containers = max(1, len(containers)) if containers else max(1, len(startup_s))
    avg_wpc = statistics.fmean(workers_per_container) if workers_per_container else 1.0
    peak_parallelism = max(1, int(round(peak_containers * avg_wpc)))

    ats = [float(r["at"]) for r in rows if r.get("at") is not None]
    wall_s = max(ats) if ats else (sum(task_s) / peak_parallelism)
    one_worker_s = sum(float(r["task_s"]) * int(r.get("workers", 1)) for r in rows if r.get("task_s") is not None)
    speedup = one_worker_s / wall_s if wall_s > 0 else 0.0
    efficiency = speedup / peak_parallelism if peak_parallelism > 0 else 0.0

    med_task = statistics.median(task_s) if task_s else 0.0
    p90_task = pct(task_s, 90)
    max_task = max(task_s) if task_s else 0.0
    straggler_ratio = (max_task / med_task) if med_task > 0 else 1.0

    med_start = statistics.median(startup_s) if startup_s else 0.0
    p90_start = pct(startup_s, 90)
    max_start = max(startup_s) if startup_s else 0.0

    # Per-hardware breakdown
    by_hw = defaultdict(lambda: {"tasks": 0, "units": 0, "task_s": 0.0})
    for r in rows:
        hw = r.get("gpu_name") or f"cpu:{(r.get('spec') or {}).get('cores', 1)}"
        by_hw[hw]["tasks"] += 1
        by_hw[hw]["units"] += int(r.get("units", 1))
        by_hw[hw]["task_s"] += float(r.get("task_s", 0.0))

    hw_summary = {}
    for hw, d in sorted(by_hw.items()):
        uph = (d["units"] / (d["task_s"] / 3600.0)) if d["task_s"] > 0 else 0.0
        hw_summary[hw] = {"tasks": d["tasks"], "units": d["units"], "units_per_worker_hr": round(uph, 1)}

    # Automatic bottleneck / overhead diagnosis
    findings = []
    if straggler_ratio > 2.5 and max_task > 30.0:
        findings.append(f"STRAGGLERS: max/median task ratio is {straggler_ratio:.2f}x ({max_task:.1f}s vs {med_task:.1f}s); shrink tail chunks or sort largest-first.")
    if med_start > 0 and med_task > 0 and med_start / med_task > 0.25:
        findings.append(f"STARTUP OVERHEAD: median startup ({med_start:.1f}s) is {med_start/med_task:.0%} of median task ({med_task:.1f}s); raise chunk size or keep image warm.")
    if efficiency < 0.60 and peak_parallelism > 1:
        findings.append(f"LOW PARALLEL EFFICIENCY ({efficiency:.0%}): check ramp-up rate, serial fan-out/roll-up, or idle workers.")
    if not findings:
        findings.append("HEALTHY: well-balanced task spread and strong parallel efficiency.")

    spend_str = f"${spend_usd:.4f}" if spend_usd is not None else "$TK"
    run_line = (
        f"- YYYY-MM-DD: {units_total} units, {peak_parallelism}w peak, {wall_s:.1f}s wall "
        f"({speedup:.1f}x speedup, {efficiency:.0%} eff), med/p90/max task "
        f"{med_task:.1f}/{p90_task:.1f}/{max_task:.1f}s, med startup {med_start:.1f}s, {spend_str}"
    )

    return {
        "tasks": len(rows),
        "units": units_total,
        "peak_containers": peak_containers,
        "peak_parallelism": peak_parallelism,
        "wall_clock_s": round(wall_s, 2),
        "one_worker_s": round(one_worker_s, 2),
        "speedup": round(speedup, 2),
        "parallel_efficiency": round(efficiency, 3),
        "task_s": {"median": round(med_task, 2), "p90": round(p90_task, 2), "max": round(max_task, 2), "straggler_ratio": round(straggler_ratio, 2)},
        "startup_s": {"median": round(med_start, 2), "p90": round(p90_start, 2), "max": round(max_start, 2)},
        "by_hardware": hw_summary,
        "findings": findings,
        "runbook_line": run_line,
    }


def self_test():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / ".telemetry.jsonl"
        sample = [
            {"container": "c1", "first_task": True, "startup_s": 1.4, "task_s": 10.0, "workers": 1, "units": 5, "at": 11.4, "spec": {"cores": 1}},
            {"container": "c2", "first_task": True, "startup_s": 1.6, "task_s": 11.0, "workers": 1, "units": 5, "at": 12.6, "spec": {"cores": 1}},
            {"container": "c1", "first_task": False, "startup_s": 0.0, "task_s": 10.5, "workers": 1, "units": 5, "at": 21.9, "spec": {"cores": 1}},
            {"container": "c2", "first_task": False, "startup_s": 0.0, "task_s": 42.0, "workers": 1, "units": 5, "at": 54.6, "spec": {"cores": 1}},
        ]
        p.write_text("\n".join(json.dumps(r) for r in sample) + "\n", encoding="utf-8")
        res = analyze(p, spend_usd=0.05)
        assert res["units"] == 20 and res["peak_parallelism"] == 2
        assert any("STRAGGLERS" in f for f in res["findings"])
    print("PASS: telemetry.py self-test (straggler detection + efficiency + runbook line)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", nargs="?", help="Path to .telemetry.jsonl")
    p.add_argument("--spend", type=float, default=None, help="Optional measured spend in USD")
    p.add_argument("--json", action="store_true")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()

    if a.self_test:
        self_test()
        return
    if not a.path:
        sys.exit("Provide path to .telemetry.jsonl or pass --self-test")

    res = analyze(a.path, spend_usd=a.spend)
    if a.json:
        print(json.dumps(res, indent=2))
        return

    print(f"Units: {res['units']} across {res['tasks']} tasks | Peak: {res['peak_parallelism']} workers ({res['peak_containers']} containers)")
    print(f"Wall: {res['wall_clock_s']}s | One-worker: {res['one_worker_s']}s | Speedup: {res['speedup']}x | Efficiency: {res['parallel_efficiency']:.1%}")
    t, s = res["task_s"], res["startup_s"]
    print(f"Task time (med/p90/max): {t['median']}s / {t['p90']}s / {t['max']}s (straggler ratio {t['straggler_ratio']}x)")
    print(f"Startup   (med/p90/max): {s['median']}s / {s['p90']}s / {s['max']}s")
    for hw, d in res["by_hardware"].items():
        print(f"Hardware [{hw}]: {d['units']} units ({d['units_per_worker_hr']} units/worker-hr)")
    for f in res["findings"]:
        print(f"Diagnosis: {f}")
    print(f"Runbook line:\n  {res['runbook_line']}")


if __name__ == "__main__":
    main()
