#!/usr/bin/env python3
"""Tier 3 post-run anomaly and health auditor for rstack-compute.

Scans JSONL, JSON (list of dicts or dict of lists), or CSV outputs from local sweeps
or speculative Modal canaries and exits 0 (HEALTHY) or 1 (ANOMALY) on:
- Missing/incomplete rows (< expected * min_rate)
- NaN, Inf, or -Inf in any numeric field (--no-nan)
- Collapsed/constant metrics (zero variance, e.g. dead reward/entropy: --non-constant)
- Out-of-bounds metrics (--bounds col=min:max)
- Non-empty error/exception fields (--no-errors)

Usage:
    python3 audit.py results.jsonl --expected 100 --no-nan --non-constant reward --bounds score=0:1
    python3 audit.py --self-test
"""
import argparse
import csv
import json
import math
import statistics
import sys
import tempfile
from pathlib import Path


def load_rows(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f"ERROR: file not found: {path}")
    suf = p.suffix.lower()
    if suf == ".jsonl":
        rows = []
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    rows.append(obj)
            except json.JSONDecodeError as e:
                rows.append({"error": f"malformed json line {i}: {e}"})
        return rows
    if suf == ".json":
        obj = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(obj, list):
            return [r for r in obj if isinstance(r, dict)]
        if isinstance(obj, dict):
            if obj and all(isinstance(v, list) for v in obj.values()):
                lengths = {len(v) for v in obj.values()}
                if len(lengths) == 1:
                    n = next(iter(lengths))
                    return [{k: v[i] for k, v in obj.items()} for i in range(n)]
            return [obj]
        return []
    if suf == ".csv":
        with p.open("r", encoding="utf-8", newline="") as f:
            rows = []
            for row in csv.DictReader(f):
                parsed = {}
                for k, v in row.items():
                    try:
                        parsed[k] = float(v)
                    except (TypeError, ValueError):
                        parsed[k] = v
                rows.append(parsed)
            return rows
    sys.exit(f"ERROR: unsupported file type {suf!r} (use .jsonl, .json, or .csv)")


def iter_numbers(obj, prefix=""):
    if isinstance(obj, bool):
        return
    if isinstance(obj, (int, float)):
        yield prefix, float(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_numbers(v, f"{prefix}.{k}" if prefix else str(k))
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            yield from iter_numbers(v, f"{prefix}[{idx}]")


def audit_rows(rows, expected=None, min_rate=0.99, no_nan=True, no_errors=True, non_constant=(), bounds=()):
    failures = []
    n = len(rows)
    if n == 0:
        return ["0 rows found in output"]

    if expected is not None and expected > 0:
        rate = n / expected
        if rate < min_rate:
            failures.append(f"completion rate {n}/{expected} ({rate:.1%}) < min_rate {min_rate:.1%}")

    if no_errors:
        err_rows = [i for i, r in enumerate(rows) if r.get("error") or r.get("exception") or r.get("status") == "error"]
        if err_rows:
            failures.append(f"{len(err_rows)} row(s) reported errors (first at index {err_rows[0]}: {rows[err_rows[0]].get('error') or rows[err_rows[0]].get('exception')})")

    if no_nan:
        bad = []
        for i, r in enumerate(rows):
            for k, val in iter_numbers(r):
                if math.isnan(val) or math.isinf(val):
                    bad.append(f"row[{i}].{k}={val}")
                    if len(bad) >= 5:
                        break
            if len(bad) >= 5:
                break
        if bad:
            failures.append(f"non-finite values found: {', '.join(bad)}")

    for col in non_constant:
        vals = [float(r[col]) for r in rows if col in r and isinstance(r[col], (int, float)) and not isinstance(r[col], bool) and math.isfinite(r[col])]
        if len(vals) < n:
            failures.append(f"non-constant check {col!r}: {n - len(vals)}/{n} row(s) missing or non-numeric")
        elif len(vals) < 2:
            failures.append(f"non-constant check {col!r}: fewer than 2 finite values ({len(vals)})")
        elif statistics.pstdev(vals) == 0.0:
            failures.append(f"collapsed metric {col!r}: all {len(vals)} values equal {vals[0]}")

    for spec in bounds:
        col, rng = spec.split("=", 1)
        lo_s, hi_s = rng.split(":", 1)
        lo = float(lo_s) if lo_s != "" else -math.inf
        hi = float(hi_s) if hi_s != "" else math.inf
        vals = [float(r[col]) for r in rows if col in r and isinstance(r[col], (int, float)) and not isinstance(r[col], bool)]
        if len(vals) < n:
            failures.append(f"bounds check {col!r}: {n - len(vals)}/{n} row(s) missing or non-numeric")
            continue
        oob = [v for v in vals if not (lo <= v <= hi)]
        if oob:
            failures.append(f"bounds violation on {col!r} [{lo}, {hi}]: {len(oob)}/{len(vals)} out of bounds (min={min(vals)}, max={max(vals)})")

    return failures


def self_test():
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.jsonl"
        good.write_text("\n".join(json.dumps({"reward": 0.1 * i, "score": 0.5 + 0.05 * i}) for i in range(10)) + "\n")
        assert audit_rows(load_rows(good), expected=10, non_constant=["reward"], bounds=["score=0:1"]) == []

        bad_nan = Path(td) / "nan.jsonl"
        bad_nan.write_text('{"reward": 1.0}\n{"reward": NaN}\n')
        assert audit_rows(load_rows(bad_nan), no_nan=True)

        bad_flat = Path(td) / "flat.jsonl"
        bad_flat.write_text('{"reward": 0.0}\n{"reward": 0.0}\n{"reward": 0.0}\n')
        assert audit_rows(load_rows(bad_flat), non_constant=["reward"])

        bad_oob = Path(td) / "oob.jsonl"
        bad_oob.write_text('{"score": 0.5}\n{"score": 1.4}\n')
        assert audit_rows(load_rows(bad_oob), bounds=["score=0:1"])
    print("PASS: audit.py self-test (healthy, NaN, collapse, and bounds detection)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("path", nargs="?", help="Output file to audit (.jsonl, .json, or .csv)")
    p.add_argument("--expected", type=int, default=None, help="Expected number of completed rows")
    p.add_argument("--min-rate", type=float, default=0.99, help="Minimum completion ratio (default 0.99)")
    p.add_argument("--no-nan", action="store_true", default=True, help="Fail on any NaN or Inf (default: enabled)")
    p.add_argument("--allow-nan", action="store_true", help="Disable NaN/Inf check")
    p.add_argument("--no-errors", action="store_true", default=True, help="Fail if any row has error/exception")
    p.add_argument("--non-constant", action="append", default=[], help="Metric column that must not collapse to a single value")
    p.add_argument("--bounds", action="append", default=[], help="Expected numeric range as col=min:max (omit min or max for one-sided)")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()

    if a.self_test:
        self_test()
        return
    if not a.path:
        p.print_help()
        sys.exit(2)

    rows = load_rows(a.path)
    failures = audit_rows(
        rows,
        expected=a.expected,
        min_rate=a.min_rate,
        no_nan=not a.allow_nan,
        no_errors=a.no_errors,
        non_constant=a.non_constant,
        bounds=a.bounds,
    )
    if failures:
        print(f"ANOMALY ({len(rows)} rows audited in {a.path}):")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)
    print(f"HEALTHY ({len(rows)} rows audited in {a.path}, 0 anomalies)")


if __name__ == "__main__":
    main()
