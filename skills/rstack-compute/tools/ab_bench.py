#!/usr/bin/env python3
"""Interleaved identical-seed A/B benchmarker.

Runs A, B, A, B, ... (alternating after warmup) so thermal throttling and background
load drift affect both commands equally. Prints median, min, max, percentage delta,
and a KEEP / NOISE / REVERT verdict.

Usage:
    python3 ab_bench.py --a "python3 old.py" --b "python3 new.py"
    python3 ab_bench.py --reps 5 --warmup 1 --min-gain 2.0 --a "./sim_v1" --b "./sim_v2"
"""
import argparse
import json
import statistics
import subprocess
import sys
import time


def time_cmd(cmd):
    t0 = time.perf_counter()
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    dt = time.perf_counter() - t0
    if res.returncode != 0:
        sys.stderr.write(f"Command failed (exit {res.returncode}): {cmd}\n")
        if res.stderr:
            sys.stderr.write(res.stderr[-2000:] + "\n")
        # Exit 3 distinguishes command execution error from 0=KEEP, 1=NOISE, 2=REVERT
        sys.exit(3)
    return dt


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", required=True, help="Baseline command (before)")
    p.add_argument("--b", required=True, help="Candidate command (after)")
    p.add_argument("--reps", type=int, default=3, help="Measured interleaved repetitions (default 3)")
    p.add_argument("--warmup", type=int, default=1, help="Warmup pairs before timing (default 1)")
    p.add_argument("--min-gain", type=float, default=1.5, help="Minimum percent speedup to KEEP (default 1.5)")
    p.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = p.parse_args()

    for _ in range(args.warmup):
        time_cmd(args.a)
        time_cmd(args.b)

    times_a, times_b = [], []
    for i in range(args.reps):
        if i % 2 == 0:
            times_a.append(time_cmd(args.a))
            times_b.append(time_cmd(args.b))
        else:
            times_b.append(time_cmd(args.b))
            times_a.append(time_cmd(args.a))

    med_a = statistics.median(times_a)
    med_b = statistics.median(times_b)
    pct_delta = (med_b - med_a) / med_a * 100.0 if med_a > 0 else 0.0
    speedup = med_a / med_b if med_b > 0 else float("inf")

    if -pct_delta >= args.min_gain:
        verdict = "KEEP"
    elif pct_delta >= args.min_gain:
        verdict = "REVERT"
    else:
        verdict = "NOISE"

    out = {
        "reps": args.reps,
        "warmup": args.warmup,
        "a_median_s": round(med_a, 6),
        "a_min_s": round(min(times_a), 6),
        "a_max_s": round(max(times_a), 6),
        "b_median_s": round(med_b, 6),
        "b_min_s": round(min(times_b), 6),
        "b_max_s": round(max(times_b), 6),
        "pct_delta": round(pct_delta, 2),
        "speedup": round(speedup, 3),
        "verdict": verdict,
    }

    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"A (before): median {med_a:.4f}s (min {min(times_a):.4f}s, max {max(times_a):.4f}s)")
        print(f"B (after):  median {med_b:.4f}s (min {min(times_b):.4f}s, max {max(times_b):.4f}s)")
        print(f"Delta: {pct_delta:+.2f}% ({speedup:.3f}x) -> {verdict}")

    sys.exit(0 if verdict == "KEEP" else (2 if verdict == "REVERT" else 1))


if __name__ == "__main__":
    main()
