#!/usr/bin/env python3
"""Numerical tolerance and Monte Carlo Welch z-test parity checker.

Use after any optimization, precision change, or cross-architecture port to prove
results stay within tolerance before releasing.

Modes:
  tolerance   Compare two JSON files (dicts or lists of numbers) against rtol/atol.
  welch       Two-sample Welch z-test for Monte Carlo parity (from JSON arrays or stats).

Usage:
    python3 parity.py tolerance ref.json cand.json --rtol 1e-6 --atol 1e-9
    python3 parity.py welch --a ref_samples.json --b cand_samples.json --z-max 2.5
    python3 parity.py welch --n1 256 --mean1 0.175 --std1 0.38 --n2 256 --mean2 0.180 --std2 0.384
"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path


def flatten(obj, path=()):
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flatten(v, (*path, ("k", str(k)))))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flatten(v, (*path, ("i", i))))
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        out[path or (("k", "value"),)] = float(obj)
    return out


def fmt_path(path):
    parts = []
    for kind, val in path:
        if kind == "i":
            parts.append(f"[{val}]")
        else:
            parts.append(f".{val!r}" if ("." in val or "[" in val) else (f".{val}" if parts else val))
    return "".join(parts).lstrip(".")


def run_tolerance(args):
    ref = flatten(json.loads(Path(args.ref).read_text(encoding="utf-8")))
    cand = flatten(json.loads(Path(args.cand).read_text(encoding="utf-8")))
    if not ref and not cand:
        sys.exit("FAIL: no numeric values found in either input")

    missing = sorted(set(ref) - set(cand))
    extra = sorted(set(cand) - set(ref))
    if missing or extra:
        print(f"FAIL: key mismatch (missing={len(missing)}, extra={len(extra)})")
        if missing:
            print("  missing:", ", ".join(fmt_path(k) for k in missing[:5]))
        if extra:
            print("  extra:", ", ".join(fmt_path(k) for k in extra[:5]))
        sys.exit(1)

    worst_rel, worst_abs, worst_key = 0.0, 0.0, None
    failures = []
    for k, r in ref.items():
        c = cand[k]
        if math.isnan(r) or math.isnan(c) or math.isinf(r) or math.isinf(c):
            failures.append((k, r, c, float("inf"), float("inf")))
            continue
        adiff = abs(c - r)
        rdiff = adiff / max(abs(r), 1e-300) if r != 0 else adiff
        limit = args.atol + args.rtol * abs(r)
        if adiff > worst_abs:
            worst_abs = adiff
        if rdiff > worst_rel:
            worst_rel, worst_key = rdiff, k
        if adiff > limit:
            failures.append((k, r, c, adiff, rdiff))

    if failures:
        print(f"FAIL: {len(failures)}/{len(ref)} values exceeded rtol={args.rtol}, atol={args.atol}")
        for k, r, c, ad, rd in failures[:10]:
            print(f"  {fmt_path(k)}: ref={r:.8g} cand={c:.8g} abs={ad:.3e} rel={rd:.3e}")
        sys.exit(1)

    print(f"PASS: {len(ref)} values within rtol={args.rtol}, atol={args.atol} "
          f"(worst rel={worst_rel:.3e} at {fmt_path(worst_key) if worst_key else 'none'}, worst abs={worst_abs:.3e})")


def run_welch(args):
    if args.a and args.b:
        sa = [float(x) for x in json.loads(Path(args.a).read_text(encoding="utf-8"))]
        sb = [float(x) for x in json.loads(Path(args.b).read_text(encoding="utf-8"))]
        n1, m1, s1 = len(sa), statistics.fmean(sa), statistics.stdev(sa)
        n2, m2, s2 = len(sb), statistics.fmean(sb), statistics.stdev(sb)
    else:
        if None in (args.n1, args.mean1, args.std1, args.n2, args.mean2, args.std2):
            sys.exit("Provide either --a and --b JSON arrays, or --n1/--mean1/--std1/--n2/--mean2/--std2.")
        n1, m1, s1 = args.n1, args.mean1, args.std1
        n2, m2, s2 = args.n2, args.mean2, args.std2

    se = math.hypot(s1 / math.sqrt(n1), s2 / math.sqrt(n2))
    z = 0.0 if se == 0.0 and m1 == m2 else ((m2 - m1) / se if se > 0 else float("inf"))
    p_two = math.erfc(abs(z) / math.sqrt(2.0))
    ok = abs(z) <= args.z_max
    status = "PASS" if ok else "FAIL"
    print(f"{status}: mean1={m1:.6g} (n={n1}, sd={s1:.4g}) vs mean2={m2:.6g} (n={n2}, sd={s2:.4g}) | "
          f"z={z:+.3f} (|z| <= {args.z_max}), p~={p_two:.4g}")
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)

    pt = sub.add_parser("tolerance", help="Compare two JSON files within rtol/atol")
    pt.add_argument("ref")
    pt.add_argument("cand")
    pt.add_argument("--rtol", type=float, default=1e-6)
    pt.add_argument("--atol", type=float, default=1e-9)

    pw = sub.add_parser("welch", help="Two-sample Welch z-test for Monte Carlo parity")
    pw.add_argument("--a", help="JSON file with baseline sample array")
    pw.add_argument("--b", help="JSON file with candidate sample array")
    pw.add_argument("--n1", type=int)
    pw.add_argument("--mean1", type=float)
    pw.add_argument("--std1", type=float)
    pw.add_argument("--n2", type=int)
    pw.add_argument("--mean2", type=float)
    pw.add_argument("--std2", type=float)
    pw.add_argument("--z-max", type=float, default=2.5)

    a = p.parse_args()
    if a.mode == "tolerance":
        run_tolerance(a)
    else:
        run_welch(a)


if __name__ == "__main__":
    main()
