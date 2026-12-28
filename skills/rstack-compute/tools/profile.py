#!/usr/bin/env python3
"""Zero-noise hotspot profiler with automatic rstack-compute pattern suggestions.

Wraps any Python script under cProfile, prints the top 10 self-time and cumulative
hotspots with exact % of total runtime, and maps detected functions to the matching
optimization patterns in examples/patterns/.

Usage:
    python3 profile.py -- script.py arg1 arg2
    python3 profile.py --top 15 -- my_sim.py --steps 500
"""
import argparse
import runpy
import sys
from pathlib import Path

# Avoid shadowing stdlib `profile` when invoked as `python3 tools/profile.py` (Python 3.9+)
_THIS_DIR = str(Path(__file__).resolve().parent)
sys.path = [p for p in sys.path if Path(p or ".").resolve() != Path(_THIS_DIR)]
import cProfile  # noqa: E402
import pstats  # noqa: E402

PATTERN_HINTS = [
    (("sin", "cos", "atan2", "acos", "asin", "tan"), "Pattern 1 (01-math-and-algorithms.md): replace trig with dot/cross products or cosine-space checks"),
    (("pow", "exp", "log", "tanh"), "Pattern 2 (01-math-and-algorithms.md): hoist static const LUTs or Padé/Horner polynomial fits"),
    (("solve_ivp", "bdf", "rk45", "odeint"), "Pattern 3 (01-math-and-algorithms.md): add analytical steady-state fast path with ODE fallback"),
    (("cholesky", "cho_factor", "inv", "pinv", "solve"), "Pattern 4 (01-math-and-algorithms.md): check Rodgers dual (data-space) Cholesky formulation"),
    (("einsum", "ascontiguousarray", "copy"), "Pattern 9 (02-memory-and-layout.md): replace fancy indexing / einsum copies with zero-copy slices or BLAS"),
    (("grucell", "lstmcell"), "Pattern 20 (04-pytorch-and-gpu.md): replace Python RNN cell loop with fused cuDNN torch._VF.gru"),
    (("item",), "Pattern 23 (04-pytorch-and-gpu.md): eliminate per-step .item() GPU-CPU syncs with torch.stack().tolist()"),
]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--top", type=int, default=10, help="Number of hotspots to print (default 10)")
    p.add_argument("cmd", nargs=argparse.REMAINDER, help="Target script and args after `--`")
    a = p.parse_args()

    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd:
        sys.exit("Usage: python3 profile.py -- script.py [args...]")

    script = str(Path(cmd[0]).resolve())
    sys.argv = [script] + cmd[1:]
    sys.path.insert(0, str(Path(script).parent))

    prof = cProfile.Profile()
    exit_exc = None
    prof.enable()
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as exc:
        exit_exc = exc
        if exc.code not in (None, 0):
            raise
    finally:
        prof.disable()

    stats = pstats.Stats(prof)
    total_tt = stats.total_tt or 1e-12
    items = [(k, v[0], v[2], v[3]) for k, v in stats.stats.items()]  # (key, calls, tottime, cumtime)

    print(f"\n=== Top {a.top} Self-Time Hotspots (total {total_tt:.4f}s) ===")
    top_self = sorted(items, key=lambda x: x[2], reverse=True)[: a.top]
    seen_names = []
    for (fname, lineno, func), calls, tt, ct in top_self:
        seen_names.append(func.lower())
        short = Path(fname).name if fname != "~" else "~"
        print(f"  {tt / total_tt * 100:5.1f}% self ({tt:7.4f}s) | {ct / total_tt * 100:5.1f}% cum | {calls:8d} calls | {short}:{lineno} {func}")

    print(f"\n=== Top {a.top} Cumulative Hotspots ===")
    for (fname, lineno, func), calls, tt, ct in sorted(items, key=lambda x: x[3], reverse=True)[: a.top]:
        seen_names.append(func.lower())
        short = Path(fname).name if fname != "~" else "~"
        print(f"  {ct / total_tt * 100:5.1f}% cum  ({ct:7.4f}s) | {tt / total_tt * 100:5.1f}% self | {calls:8d} calls | {short}:{lineno} {func}")

    matched = []
    for keywords, hint in PATTERN_HINTS:
        if any(any(kw in name for kw in keywords) for name in seen_names):
            matched.append(hint)
    if matched:
        print("\n=== Suggested rstack-compute Patterns ===")
        for h in matched:
            print(f"  - {h}")
    elif top_self and top_self[0][2] / total_tt > 0.35:
        print("\n=== Suggested rstack-compute Pattern ===")
        print("  - Top single Python function holds >35% self-time -> Pattern 13 (03-compiled-and-simd.md): compile hot loop to C99/C++20 with NO_ACCEL=1 fallback")


if __name__ == "__main__":
    main()
