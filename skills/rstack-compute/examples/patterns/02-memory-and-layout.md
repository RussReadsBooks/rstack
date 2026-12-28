# Patterns 7 to 12: Memory layout and copy elimination

Generic patterns that cut cache misses, heap allocations, and RAM usage by 4x to 13x.

---

## Pattern 7: Array of Structures (AoS) to 32-byte aligned Structure of Arrays (SoA)

**When to use:** Hot inner loops reading only 2 to 4 fields out of a large entity struct (`> 64` bytes).
**Why it wins:** Contiguous `alignas(32)` arrays let the compiler auto-vectorize with NEON/AVX2 and pack 4x to 8x more active elements per L1 cache line.

```cpp
// Before: AoS pulls 256 bytes of cold metadata into L1 just to read (x, y, z)
struct EntityAoS { double x, y, z, vx, vy, vz; char cold_meta[208]; };

// After: 32-byte aligned SoA for hot kinematics
struct alignas(32) SwarmSoA {
    static constexpr int MAX_N = 1024;
    alignas(32) double px[MAX_N], py[MAX_N], pz[MAX_N];
    alignas(32) double vx[MAX_N], vy[MAX_N], vz[MAX_N];
    int count = 0;
};
```

---

## Pattern 8: In-place dead-entity compaction and O(1) active watermarks

**When to use:** Simulations where 40% to 70% of slots become inactive/dead mid-run, yet loops keep scanning every slot.
**Why it wins:** Compacting dead entries in place (preserving order when determinism matters) eliminates wasted iterations and branch mispredictions.

```cpp
template <typename T, typename Pred>
void compact_alive_ordered(std::vector<T>& items, Pred is_alive, size_t min_trigger = 16) {
    if (items.size() <= min_trigger) return;
    size_t write = 0;
    for (size_t read = 0; read < items.size(); ++read) {
        if (is_alive(items[read])) {
            if (write != read) items[write] = std::move(items[read]);
            ++write;
        }
    }
    items.resize(write);
}
```

---

## Pattern 9: Zero-copy contiguous slices replacing NumPy fancy-indexing copies

**When to use:** NumPy/PyTorch code indexing arrays with integer lists/arrays (`arr[:, [0, 1, 2]]`) or unnecessary `.copy()` / `ascontiguousarray()` calls.
**Why it wins:** Integer array indexing always allocates a full copy; contiguous `slice(lo, hi)` returns an O(1) zero-copy view.

```python
import numpy as np

# Before: fancy indexing copies 32 MB every step before slicing :L_tok
batch_bad = obs_tokens[:, np.array([0, 1, 2, 3])][:, :, :L_tok, :]

# After: zero-copy contiguous view (0 bytes allocated)
batch_good = obs_tokens[:, slice(0, 4), :L_tok, :]
```

---

## Pattern 10: Pre-allocated flat arena / ring buffer replacing per-step heap allocations

**When to use:** History buffers, rollback/rewind snapshots, or `std::deque` allocations inside inner simulation steps.
**Why it wins:** Replacing heap-allocated nodes with a flat, pre-allocated ring eliminates allocator contention across threads (measured 7x faster on multi-threaded rollback steps).

```cpp
template <typename State, int CAP>
struct FlatRing {
    std::vector<State> buf;
    int head = 0, len = 0;
    FlatRing() : buf(CAP) {}
    void push(const State& s) {
        buf[head] = s;
        head = (head + 1) % CAP;
        if (len < CAP) ++len;
    }
    const State& recent(int ago) const {
        int idx = (head - 1 - ago + CAP) % CAP;
        return buf[idx];
    }
};
```

---

## Pattern 11: Lazy dirty-flag caching for invariant geometry and transforms

**When to use:** Sub-components (mounts, sensor frames, rotation matrices) recomputed on every substep even when the parent body is idle or out of range.
**Why it wins:** Marking `dirty = true` on parent motion and refreshing only when a consumer queries the frame skips 90%+ of deep-space or idle-phase matrix multiplies.

```cpp
struct FrameCache {
    bool dirty = true;
    double basis[9];
    void mark_dirty() { dirty = true; }
    const double* get_basis(const Quat& q) {
        if (dirty) {
            quat_to_mat3(q, basis);
            dirty = false;
        }
        return basis;
    }
};
```

---

## Pattern 12: Chunked L2-friendly Monte Carlo draws (exact RNG stream preserved)

**When to use:** Large Monte Carlo arrays (`N x M`) where only a small subset of columns is retained after aggregation.
**Why it wins:** Drawing in small row chunks keeps working memory inside L2 cache (cutting peak RAM 10x+) while consuming the exact same RNG draw sequence as the full matrix.

```python
import numpy as np

def chunked_gamma_summary(rng, n_rows, n_cols, keep_idx, shape, chunk_rows=16):
    out = np.empty((n_rows, len(keep_idx)), dtype=np.float64)
    for lo in range(0, n_rows, chunk_rows):
        hi = min(n_rows, lo + chunk_rows)
        # Exact same PCG64 draw order as rng.gamma(shape, size=(n_rows, n_cols))
        block = rng.gamma(shape, size=(hi - lo, n_cols))
        out[lo:hi] = block[:, keep_idx]
    return out
```

---

## Pattern 51: `rolloutMode` fast-clone + LPT-sorted 2D `(task, cand)` flattening

**When to use:** Decision-time tree/rollout planners where `B=1` (live single-episode mode) underutilizes multi-core CPUs, or where rollout clones copy heavy telemetry/UI/observation buffers they never read.
**Why it wins:** Skipping pure-observation/UI work inside `copyForRolloutFrom()` and flattening all `(taskIdx, candIdx)` pairs into one Longest-Processing-Time-first queue over per-worker L2-hot scratch buffers unlocks 4x-7x speedups even at `B=1` with 100% bit-exact parity.

```cpp
// Strip non-physics observation/UI/history fields inside rollout clones
void copyForRolloutFrom(const SimState& src) {
    rolloutMode = true;
    copyPhysicsArrays(src);          // positions, velocities, timers, RNG state
    // Skip: cinema buffers, RL obs tensors, critic caches, histogram vectors
}

// Flatten (batch, candidates) into 1D work items sorted longest-first (LPT)
struct WorkItem { int taskIdx; int candIdx; int estCost; };
std::sort(items.begin(), items.end(),
          [](const WorkItem& a, const WorkItem& b) { return a.estCost > b.estCost; });
pool.runParallelN(items.size(), [&](int wi, int workerId) {
    SimState& scratch = workerScratch[workerId];  // L2-hot per-thread scratch
    scratch.copyForRolloutFrom(envs[items[wi].taskIdx]);
    scores[wi] = evaluateCandidate(scratch, items[wi].candIdx);
});
```
