#!/usr/bin/env python3
"""Deterministic local-vs-cloud scope pricer and crossover checker.

Computes wall-clock time, spend, total cost (wall_hours * hourly_rate + spend),
useful parallelism, and bottleneck name, and flags coarse-job crossovers where
a modern local machine beats cloud vCPUs.

Usage:
    python3 price.py --units 1000 --unit-s 12.0 --local-cores 14
    python3 price.py --units 2000 --unit-s 25.0 --local-cores 12 \
      --cloud-workers 200 --cloud-unit-s 65.0 --cloud-rate-hr 0.047 --launch-rate 6.0 --startup-s 2.0
"""
import argparse
import json
import math
import os


def fmt_time(sec):
    if sec < 90:
        return f"{sec:.1f}s"
    if sec < 5400:
        return f"{sec / 60.0:.1f}m"
    if sec < 86400 * 2:
        return f"{sec / 3600.0:.2f}h"
    return f"{sec / 86400.0:.1f}d"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--units", type=int, required=True, help="Total independent units in scope")
    p.add_argument("--unit-s", type=float, required=True, help="Measured seconds per unit on 1 local core")
    p.add_argument("--local-cores", type=int, default=max(1, (os.cpu_count() or 4) - 2))
    p.add_argument("--hourly-rate", type=float, default=300.0, help="Value of engineer time ($/hr, default 300)")
    p.add_argument("--cloud-workers", type=int, default=0, help="Max cloud workers (0 = local only)")
    p.add_argument("--cloud-unit-s", type=float, default=None, help="Seconds per unit on 1 cloud worker (default: 3.5x local)")
    p.add_argument("--cloud-rate-hr", type=float, default=0.047, help="Cloud price per worker-hour ($/hr)")
    p.add_argument("--staging-s", type=float, default=15.0, help="Image build / upload staging seconds")
    p.add_argument("--startup-s", type=float, default=2.0, help="Median worker cold-start seconds")
    p.add_argument("--launch-rate", type=float, default=5.0, help="Workers started per second")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    local_work_s = a.units * a.unit_s
    local_par = min(a.local_cores, max(1, a.units))
    local_wall_s = math.ceil(a.units / local_par) * a.unit_s
    local_total_usd = (local_wall_s / 3600.0) * a.hourly_rate

    result = {
        "units": a.units,
        "local": {
            "workers": local_par,
            "wall_s": round(local_wall_s, 1),
            "spend_usd": 0.0,
            "total_cost_usd": round(local_total_usd, 2),
        },
        "warnings": [],
        "recommendation": "local",
    }

    lines = [
        f"Local ({local_par} cores): {fmt_time(local_wall_s)}, $0.00 spend. Total cost ${local_total_usd:,.2f}."
    ]

    if a.cloud_workers > 0:
        c_unit_s = a.cloud_unit_s if a.cloud_unit_s is not None else a.unit_s * 3.5
        c_work_s = a.units * c_unit_s
        useful_par = max(1, int(math.sqrt(2.0 * c_work_s * a.launch_rate)))
        par = min(a.cloud_workers, useful_par, max(1, a.units))
        ramp_half_s = 0.5 * (par / a.launch_rate)
        compute_s = c_work_s / par
        cloud_wall_s = a.staging_s + a.startup_s + ramp_half_s + compute_s + c_unit_s
        cloud_spend = ((c_work_s + par * a.startup_s) / 3600.0) * a.cloud_rate_hr
        cloud_total_usd = (cloud_wall_s / 3600.0) * a.hourly_rate + cloud_spend

        # Identify dominant bottleneck
        terms = {
            "staging": a.staging_s,
            "startup": a.startup_s,
            "launch_rate": ramp_half_s,
            "account_limit" if par == a.cloud_workers else "single_unit_tail": compute_s if par == a.cloud_workers else c_unit_s,
        }
        bottleneck = max(terms, key=terms.get)

        if a.units <= 8:
            result["warnings"].append("Coarse job (<= 8 units): cloud vCPUs are ~3.5x slower per core than local Apple Silicon; local usually wins.")
        elif a.units < 40 and local_wall_s <= cloud_wall_s:
            result["warnings"].append("Small fan-out (< 40 units): local finishes sooner than cloud staging + cold start.")

        result["cloud"] = {
            "workers": par,
            "useful_parallelism": useful_par,
            "wall_s": round(cloud_wall_s, 1),
            "spend_usd": round(cloud_spend, 4),
            "total_cost_usd": round(cloud_total_usd, 2),
            "bottleneck": bottleneck,
        }
        lines.append(
            f"Cloud ({par} workers, useful<={useful_par}): {fmt_time(cloud_wall_s)}, "
            f"${cloud_spend:,.2f} spend. Total cost ${cloud_total_usd:,.2f}. Bottleneck: {bottleneck}."
        )
        if cloud_total_usd < local_total_usd and cloud_wall_s < local_wall_s:
            result["recommendation"] = "cloud"
    elif local_wall_s >= 1800.0 and a.units >= 40:
        # Speculative "time is money" burst comparison when no cloud account was priced yet
        est_c_unit = a.unit_s * 3.5
        est_c_work = a.units * est_c_unit
        est_par = min(100, a.units)
        est_wall = 20.0 + (est_c_work / est_par) + est_c_unit
        est_spend = (est_c_work / 3600.0) * a.cloud_rate_hr
        if est_wall < local_wall_s * 0.5:
            pitch = (
                f"TIME-IS-MONEY BURST: this takes {fmt_time(local_wall_s)} locally ($0), "
                f"or ~{fmt_time(est_wall)} on a {est_par}-worker cloud burst for ~${est_spend:.2f}. "
                f"Worth asking the user if their time is worth ~${est_spend:.2f}!"
            )
            result["burst_pitch"] = pitch
            lines.append(pitch)

    if a.json:
        print(json.dumps(result, indent=2))
    else:
        for ln in lines:
            print(ln)
        for w in result["warnings"]:
            print(f"CROSSOVER NOTE: {w}")
        print(f"Recommendation: {result['recommendation'].upper()}")


if __name__ == "__main__":
    main()
