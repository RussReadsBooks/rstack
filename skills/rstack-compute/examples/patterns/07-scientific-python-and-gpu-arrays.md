# Patterns 37 to 43: Scientific Python, Numba, SciPy, JAX, and Fortran/C FFI

Generic patterns for accelerating numerical Python stacks (NumPy, SciPy, Numba, JAX, MLX/MPS, and legacy Fortran/C libraries).

---

## Pattern 37: Numba `@njit(cache=True)` + `prange` (50x Python speedup, zero C compiler)

**When to use:** Hot scalar/array loops in Python where adding a C toolchain is overkill.
**Why it wins:** Compiles directly to LLVM machine code with `cache=True` (so worker processes never recompile on every launch) and keeps `fastmath=False` so `isnan`/`isinf` guards stay intact.

```python
import numba as nb
import numpy as np

@nb.njit(cache=True, parallel=True, fastmath=False)
def step_particles(x, v, k, c, dt, steps):
    n = x.shape[0]
    for i in nb.prange(n):
        xi, vi, ki, ci = x[i], v[i], k[i], c[i]
        for _ in range(steps):
            vi += (-ki * xi - ci * vi) * dt
            xi += vi * dt
        x[i], v[i] = xi, vi
```

---

## Pattern 38: NumPy vectorization and `np.bincount` replacing Python accumulation loops

**When to use:** Histogramming, group-by sums, or scatter-adds written as Python `for` loops over indices.
**Why it wins:** `np.bincount(idx, weights=vals, minlength=M)` runs in compiled C at memory bandwidth (20x to 100x faster than Python loops).

```python
import numpy as np

# Before: slow Python scatter-add
# out = np.zeros(n_bins)
# for i, w in zip(bin_idx, weights): out[i] += w

# After: single compiled C pass
out = np.bincount(bin_idx, weights=weights, minlength=n_bins)
```

---

## Pattern 39: `scipy.spatial.cKDTree` replacing $O(N^2)$ nearest-neighbor & radius queries

**When to use:** All-pairs distance matrices (`cdist` or nested loops) in 2D/3D spatial queries where only neighbors within radius $R$ interact.
**Why it wins:** Drops $O(N^2)$ memory and compute to $O(N \log N)$ in compiled C++ with multi-threaded `workers=-1`.

```python
from scipy.spatial import cKDTree

def pairs_within_radius(coords_nx3, radius):
    tree = cKDTree(coords_nx3)
    return tree.query_pairs(r=radius, output_type="ndarray")
```

---

## Pattern 40: `scipy.sparse` CSR/CSC + `spsolve` replacing dense linear solves

**When to use:** Finite-element, finite-difference, graph, or banded systems where >90% of matrix entries are zero.
**Why it wins:** Dense `np.linalg.solve` is $O(n^3)$ time and $O(n^2)$ RAM; sparse CSR + SuperLU/UMFPACK `spsolve` is often near-$O(n)$ and uses 100x less memory.

```python
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

A_csr = sp.coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsr()
x = spsolve(A_csr, rhs)
```

---

## Pattern 41: JAX `@jax.jit` + `vmap` + `lax.scan` (fusing simulation loops into one XLA kernel)

**When to use:** Pure-array rollouts, differentiable physics, or batched Monte Carlo running on CPU, GPU, or TPU.
**Why it wins:** `lax.scan` compiles the entire time-stepping loop into a single XLA executable (zero Python loop overhead) and `vmap` batches thousands of seeds automatically.

```python
import jax
import jax.numpy as jnp

@jax.jit
def rollout_batch(x0, v0, k, c, dt):
    def step(carry, _):
        x, v = carry
        v = v + (-k * x - c * v) * dt
        x = x + v * dt
        return (x, v), None
    (xf, vf), _ = jax.lax.scan(step, (x0, v0), None, length=400)
    return xf, vf
```

---

## Pattern 42: Apple Silicon MLX / PyTorch MPS FP32 precision-gate harness

**When to use:** Before porting any FP64 numerical code to Apple Silicon GPU (`mps` / `mlx`) or consumer GPUs (`L4` / `L40S`).
**Why it wins:** Apple GPUs have zero FP64 hardware; running this 10-line precision gate first catches ill-conditioned FP32 failures in seconds before wasting hours porting.

```python
import numpy as np

def precision_gate_fp32(fn_fp64, fn_fp32, inputs, rtol=1e-4, atol=1e-6):
    ref = np.asarray(fn_fp64(*inputs), dtype=np.float64)
    cand = np.asarray(fn_fp32(*[np.asarray(x, dtype=np.float32) for x in inputs]), dtype=np.float64)
    rel = np.max(np.abs(cand - ref) / np.maximum(np.abs(ref), 1e-12))
    assert np.allclose(cand, ref, rtol=rtol, atol=atol), f"FP32 failed gate (max_rel={rel:.3e}); stay in FP64 on CPU"
    return float(rel)
```

---

## Pattern 43: Wrapping legacy Fortran/C libraries with pinned BLAS threads

**When to use:** Calling an established Fortran or C solver (`f2py`, `ctypes`, `cffi`) across multiple worker processes.
**Why it wins:** Reuses decades-tuned compiled math instead of hand-writing loops, while pinning BLAS/OpenMP threads to `1` prevents N-by-N thread oversubscription across workers.

```python
import os
os.environ.update({k: "1" for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")})

# Compile Fortran 90 module into a Python extension in one line:
# uv run --with numpy f2py -c --f90flags="-O3 -march=native" solver.f90 -m fast_solver
```
