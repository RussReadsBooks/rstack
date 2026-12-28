# Patterns 13 to 18: Compiled kernels, SIMD, and zero-edit acceleration

Generic patterns for turning 1-core Python/JS bottlenecks into 10x to 300x native speedups with strict fallback and cross-architecture safety.

---

## Pattern 13: Auto-compiling C99/C++20 shared library with `NO_ACCEL=1` fallback

**When to use:** Numerical Python modules with a clean pure-Python reference implementation.
**Why it wins:** Compiles once automatically when the `.c` file changes, works from any git worktree via `Path(__file__).resolve()`, and lets Tier 2 parity tests toggle `NO_ACCEL=1` to compare C against Python. See the full runnable file in [../local-c-accel/accel.py](../local-c-accel/accel.py).

```python
import ctypes, os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, LIB = HERE / "kernel.c", HERE / ("libkernel.dylib" if sys.platform == "darwin" else "libkernel.so")

def load_kernel():
    if os.environ.get("NO_ACCEL") == "1":
        return None
    if not LIB.exists() or LIB.stat().st_mtime < SRC.stat().st_mtime:
        subprocess.run([
            os.environ.get("CC", "cc"), "-O3", "-march=native", "-flto",
            "-fno-math-errno", "-fno-trapping-math", "-Wall", "-Wextra", "-Werror",
            "-shared", "-fPIC", str(SRC), "-o", str(LIB), "-lm",
        ], check=True)
    return ctypes.CDLL(str(LIB))
```

---

## Pattern 14: 2-pass Profile-Guided Optimization (PGO) + LTO + FMA-on NaN-safe build

**When to use:** Branch-heavy C/C++ physics engines where `-O3` alone leaves 10% to 25% on the table due to branch prediction and cold-path code layout.
**Why it wins:** Training PGO on a representative workload moves hot loops into contiguous I-cache lines. Keeping FMA on (`-fno-math-errno -fno-trapping-math`, without blanket `-ffast-math`) delivers full NEON/AVX2 FMA speed while keeping `isnan()`/`isinf()` guards intact and staying within 6 to 10 digits across architectures.

```bash
# Pass 1: build instrumented binary and collect representative profile (macOS/Linux/Windows Clang)
clang++ -std=c++20 -O3 -march=native -flto -fno-math-errno -fno-trapping-math \
  -fprofile-instr-generate=pgo.profraw native/main.cpp -o native/sim_pgo
./native/sim_pgo --bench-pgo
llvm-profdata merge -output=pgo.profdata pgo.profraw   # on macOS: xcrun llvm-profdata merge ...

# Pass 2: build final PGO+LTO binary (GCC equivalent: -fprofile-generate then -fprofile-use)
clang++ -std=c++20 -O3 -march=native -flto -fno-math-errno -fno-trapping-math \
  -fprofile-instr-use=pgo.profdata native/main.cpp -o native/sim
rm -f pgo.profraw pgo.profdata native/sim_pgo
```

---

## Pattern 15: Portable ARM64 NEON / x86-64-v3 AVX2 SIMD inner loop

**When to use:** Dense small-matrix/MLP or pairwise dot-product kernels running on both local Apple Silicon (ARM64) and Linux cloud containers (`x86-64-v3` AVX2+FMA).
**Why it wins:** Guarding SIMD intrinsics with `#if defined(__aarch64__)` / `#elif defined(__AVX2__)` plus a clean scalar fallback gives 2x to 4x speedups on both architectures with zero portability breakage.

```cpp
#if defined(__aarch64__)
#include <arm_neon.h>
#elif defined(__AVX2__)
#include <immintrin.h>
#endif

inline float dot_f32(const float* a, const float* b, int n) {
    int i = 0;
    float sum = 0.0f;
#if defined(__aarch64__)
    float32x4_t acc = vdupq_n_f32(0.0f);
    for (; i + 4 <= n; i += 4) acc = vfmaq_f32(acc, vld1q_f32(a + i), vld1q_f32(b + i));
    sum = vaddvq_f32(acc);
#elif defined(__AVX2__) && defined(__FMA__)
    __m256 acc = _mm256_setzero_ps();
    for (; i + 8 <= n; i += 8) acc = _mm256_fmadd_ps(_mm256_loadu_ps(a + i), _mm256_loadu_ps(b + i), acc);
    alignas(32) float tmp[8];
    _mm256_store_ps(tmp, acc);
    for (int k = 0; k < 8; ++k) sum += tmp[k];
#endif
    for (; i < n; ++i) sum += a[i] * b[i];
    return sum;
}
```

---

## Pattern 16: Batched BLAS (`cblas_dgemm`) + pthreads instead of `mp.Pool` fork cycles

**When to use:** Hundreds of small linear-algebra evaluations in Python currently paying `multiprocessing.Pool` fork/pickle overhead.
**Why it wins:** Pinning BLAS to 1 thread (`VECLIB_MAXIMUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`) and dispatching independent units across pthreads over shared memory eliminates 100% of fork/IPC overhead.

```c
#ifdef __APPLE__
#include <Accelerate/Accelerate.h>
#else
#include <cblas.h>
#endif

/* Inside each pthread worker: single-threaded Level-3 BLAS on shared read-only buffers */
void matmul_worker(const double *A, const double *B, double *C, int m, int n, int k) {
    cblas_dgemm(CblasRowMajor, CblasNoTrans, CblasNoTrans,
                m, n, k, 1.0, A, k, B, n, 0.0, C, n);
}
```

---

## Pattern 17: Zero-edit reversible runtime accelerator (`install()` / `uninstall()`)

**When to use:** Upstream library files must stay untouched (for example, to preserve committed code fingerprints or avoid merge conflicts with a design branch).
**Why it wins:** Transiently wraps hot functions at runtime, restores every original attribute cleanly on `uninstall()`, and verifies restoration in Tier 2 tests.

```python
_ORIG = {}

def install():
    import mypkg.solver as mod
    if _ORIG:
        return
    _ORIG["steady"] = mod.steady
    mod.steady = _fast_steady

def uninstall():
    import mypkg.solver as mod
    for name, fn in _ORIG.items():
        setattr(mod, name, fn)
    _ORIG.clear()
```

---

## Pattern 18: Local cross-architecture C++ check before Linux cloud deploy

**When to use:** Developing on macOS ARM64 before deploying compiled C/C++ to Linux `x86-64-v3` cloud containers.
**Why it wins:** Catches missing headers, ARM-only intrinsics, and `-Werror` warnings in 2 seconds locally instead of after a 2-minute cloud image build.

```bash
python3 <rstack-compute>/tools/preflight.py --check-cpp native/kernel.cpp
# Runs: clang++ -std=c++20 -O3 -arch x86_64 -march=x86-64-v3 -Wall -Wextra -Werror -fsyntax-only
```
