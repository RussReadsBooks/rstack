# Incremental computation

The branch of [rstack-compute](SKILL.md) for reusing results. A job submitted a second time should compute only what changed.

On a first run, only the cache key in step 2 has to exist before the launch. Do the rest while the job computes.

## 1. Cut the job into stages

A **stage** reads its declared inputs and writes one output. It reads nothing else: no global state, no clock, and no random numbers without a seed that is one of its parameters.

Give each independent thing its own stage, so a change to one leaves the others cached. In a job of three stages where A feeds B and B feeds C, a change to B makes A a **cache hit**, and B and C execute.

Done when every stage's output can be recomputed from its declared inputs alone.

## 2. Give every result a cache key

A **cache key** is a hash of exactly what the result depends on. It has three parts:

- **The stage's name and its cache version.** Step 3 covers the version.
- **The parameters that affect the result**, written in one canonical form: sorted, with every default filled in. Leave a new parameter out of the key while it holds its default, so the results already cached keep their keys.
- **Each input.** For raw data, hash the file's bytes, and keep each hash beside the file's path, size and modification time, so an unchanged file is not hashed again on the next launch (assuming inputs are not rewritten in place with a preserved mtime; clear the memo if a tool modifies files while preserving timestamps). Hashing terabytes takes hours. For a result from an upstream stage, use that result's cache key, and never a hash of its numbers. Step 4 gives the reason.

Key each unit, not each task. The chunk size then stays out of the key, and changing it invalidates nothing.

Everything else stays out of the key. Each of these causes **over-invalidation**, the recomputing of a result that no change affected:

| Kept out of the key | Why |
|---|---|
| A hash of the code, the commit, or the repository's files | A comment, a rename, an optimization or an edit to a document would recompute everything |
| A hash of computed numbers | Two machines produce numbers that differ in the last digits, so the hash differs when the result is the same |
| File paths, timestamps and machine names | The same data in a new place is the same data |
| The instance type, the parallelism and the chunk size | They change the speed, and the result is the same |
| Logging and telemetry settings | They change what is recorded about the run, and the result is the same |

Done when you can state each stage's key as a short list, and nothing on the list fails to affect the result.

## 3. Prove every code change with a regression test

The code's hash stays out of the key, so a test has to say whether an edit altered the results. That test is the **regression test**, and [TESTS.md](TESTS.md) has its rules and the tolerance. A cache version that nobody raised gives a **stale result**, and the regression test is what prevents it.

## 4. Use the cache in the fan-out

- **The fan-out** computes every unit's cache key, drops the cache hits, and cuts tasks from the **cache misses** only. It lists the cache once and compares in memory, because one check per unit against rented storage takes hours at a million units.
- **The handler** writes each unit's result into the **cache** under its key, under a temporary name first and renamed at the end. That makes it idempotent.
- **The roll-up** reads results by key.
- **The cache** lives beside the data, where every machine that executes tasks can reach it.
- **Cache invalidation** deletes nothing. A result stays under its old key, so going back to an earlier parameter is a cache hit.

Done when these three checks pass, on a handful of units:

1. Launching the unchanged job a second time executes no tasks.
2. Raising one stage's cache version executes that stage and those downstream of it, and nothing upstream.
3. Editing a comment or a document executes no tasks.

## 5. Report and review

In the report, give the cache hits and the cache misses as counts.

In the retrospective, measure the over-invalidation: count the units that were recomputed and came out within the tolerance of the result already cached. Confirm by code inspection that a field truly cannot affect any unit (not just equal outputs on a sample) before taking it out of the key.

## 6. Reuse compiled/verified build caches with periodic clean rebuilds

For compiled languages or formal-verification build trees (C++, Rust, Lean, Bazel), never rebuild the entire dependency tree from scratch on every publish or worker launch:
- Key the verified build cache by the base commit SHA, sync build traces once on the verifier, and ship prebuilt deltas to workers seeded via same-filesystem hardlink `cp -al` (33x faster than byte-copy).
- Bypass slow build-tool graph scans on incremental hot paths by invoking the compiler directly in topological parallel waves, while forcing a full clean rebuild every Nth publish with a minimum age floor (for example, `CLEAN_INTERVAL=100` and 2 hours) to cut clean-build downtime from ~38% to ~11% with zero stale-artifact drift.
- Cache per-file canonical fingerprints by `(rel_path, size, mtime_ns)` (10x faster scans) and deduplicate checkpoint archives against `git ls-tree -r <rev>` blob SHA-1s (~99% smaller/faster commits).
