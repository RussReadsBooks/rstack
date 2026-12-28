#!/usr/bin/env python3
"""Auto-compiling C99 wrapper with pure-Python fallback and built-in parity self-test.

Copy this pattern into any numerical Python module:
- Compiles kernel.c automatically when missing or stale (using dynamic Path(__file__)).
- Honors NO_ACCEL=1 to force pure-Python execution for Tier 2 parity tests.
- Run directly (`python3 accel.py`) to execute the Tier 1 + Tier 2 parity self-test.
"""
import ctypes
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "kernel.c"
EXT = ".dylib" if sys.platform == "darwin" else (".dll" if sys.platform == "win32" else ".so")
LIB = HERE / f"libkernel{EXT}"
_DLL = None


def _load_lib():
    global _DLL
    if os.environ.get("NO_ACCEL") == "1":
        return None
    if _DLL is not None:
        return _DLL
    if not LIB.exists() or LIB.stat().st_mtime < SRC.stat().st_mtime:
        cc = os.environ.get("CC", "cc")
        cmd = [
            cc, "-O3", "-march=native", "-fno-math-errno", "-fno-trapping-math",
            "-Wall", "-Wextra", "-Werror", "-shared", "-fPIC",
            str(SRC), "-o", str(LIB), "-lm",
        ]
        subprocess.run(cmd, check=True)
    dll = ctypes.CDLL(str(LIB))
    ptr = ctypes.POINTER(ctypes.c_double)
    dll.integrate_soa.argtypes = [ptr, ptr, ptr, ptr, ptr, ptr, ctypes.c_size_t, ctypes.c_int, ctypes.c_double]
    dll.integrate_soa.restype = None
    _DLL = dll
    return _DLL


def integrate_python(x0, v0, k, c, steps, dt):
    x_out, v_out = [], []
    for xi, vi, ki, ci in zip(x0, v0, k, c):
        x, v = xi, vi
        for _ in range(steps):
            a = -ki * x - ci * v
            v += a * dt
            x += v * dt
        x_out.append(x)
        v_out.append(v)
    return x_out, v_out


def integrate(x0, v0, k, c, steps, dt):
    if not (len(x0) == len(v0) == len(k) == len(c)):
        raise ValueError(f"Input arrays must have equal length (got {len(x0)}, {len(v0)}, {len(k)}, {len(c)})")
    dll = _load_lib()
    if dll is None:
        return integrate_python(x0, v0, k, c, steps, dt)
    n = len(x0)
    arr = ctypes.c_double * n
    cx0, cv0, ck, cc = arr(*x0), arr(*v0), arr(*k), arr(*c)
    cx_out, cv_out = arr(), arr()
    dll.integrate_soa(cx0, cv0, ck, cc, cx_out, cv_out, n, steps, dt)
    return list(cx_out), list(cv_out)


if __name__ == "__main__":
    n, steps, dt = 2000, 400, 0.005
    x0 = [1.0 + 0.001 * i for i in range(n)]
    v0 = [0.0 for _ in range(n)]
    k = [4.0 + 0.0005 * i for i in range(n)]
    c = [0.2 + 0.0001 * i for i in range(n)]

    dll = _load_lib()  # compile/load once before timing
    if dll is None:
        print("SKIP: native C99 accelerator disabled or compiler unavailable (NO_ACCEL=1); parity check requires native build.")
        raise SystemExit(0)

    t0 = time.perf_counter()
    px, pv = integrate_python(x0, v0, k, c, steps, dt)
    t_py = time.perf_counter() - t0

    t0 = time.perf_counter()
    cx, cv = integrate(x0, v0, k, c, steps, dt)
    t_c = time.perf_counter() - t0

    max_err = max(max(abs(a - b) for a, b in zip(px, cx)), max(abs(a - b) for a, b in zip(pv, cv)))
    assert max_err < 1e-12, f"Parity failed: max_err={max_err}"
    print(f"PASS: C99 {t_c*1e3:.2f}ms vs Python {t_py*1e3:.2f}ms ({t_py/t_c:.1f}x), max_err={max_err:.2e}")
