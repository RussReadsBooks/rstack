# Launching on Modal

The battle-tested recipe for Modal CPU bursts and GPU campaigns. [modal_driver.py](modal_driver.py) is a complete, copy-pasteable driver. Copy it into your project and edit the four blocks marked `EDIT`.

Invoke Modal ephemerally with `uv` so `pyproject.toml` stays clean:

```bash
uv run --python 3.12 --with modal --with numpy python modal_driver.py --demo
```

The demo runs 40 toy units in ~15 seconds for a fraction of a cent. A second run reports 40 cache hits and starts zero containers.

## The four edits

1. **Settings (`EDIT 1`):** `APP`, `STAGE`, `CACHE_VERSION`, `DEFAULTS`, `PINS`, `LOCAL_PACKAGES`, `CORES`, `GPU`, `MEMORY_MB`, `MAX_CONTAINERS`, `APPS`, `CHUNK_SIZE`, `TASK_TIMEOUT_S`, `SCALEDOWN_WINDOW_S`, pricing, `ESTIMATE`, and `MAX_BUDGET_USD`.
2. **`units()` (`EDIT 2`):** Return the scope as a list of plain-data dicts. List input files under `"files"` to content-hash them automatically.
3. **`compute(unit)` (`EDIT 3`):** Run one unit inside the container and return `bytes`.
4. **`check(unit, result)` (`EDIT 4`):** Raise immediately if a result is NaN, wrong shape, or outside physical bounds.

## Hard-won Modal production rules

Every one of these comes from real multi-hundred-dollar production runs:

- **Use `--detach` (`.spawn()` + `app.run(detach=True)`) for runs over 15 minutes.** `.map()` cancels the entire remote fleet if your laptop sleeps or Wi-Fi/DNS blinks. `--detach` spawns every task and writes `.spawn-<app>-<k>.json` (`app_id` and `call_id`s) so remote tasks keep running across local disconnects; keep the driver up (or re-attach using the saved `call_id`s) to fold results into the local cache.
- **Never `fork()` inside a Modal container.** Modal runs background network heartbeat threads. Forking while a thread holds a lock causes random silent 900-second heartbeat deadlocks that only appear at scale (hundreds/thousands of containers). Keep `CORES = 1.0` with more containers for Python CPU work, or use threads (`ThreadPoolExecutor` + `threadpoolctl(1)`) for GIL-releasing C/BLAS/NumPy code.
- **Pin math threads inside the handler.** Modal overrides `OMP_NUM_THREADS` and friends to the container's core count at runtime. `modal_driver.py` pins all thread env vars and calls `threadpoolctl.threadpool_limits(1)` inside `handler()`.
- **Multi-app fan-out raises launch rate.** Modal spawns ~3 containers/second per app. Setting `APPS = 2` to `8` multiplies launch rate for large CPU sweeps.
- **One `.map()` caps at 1,000 concurrent inputs.** `modal_driver.py` shards automatically across maps of `900` inputs.
- **Set `SCALEDOWN_WINDOW_S = 10` and check for orphans.** After every run or cancel, run:
  ```bash
  uv run --with modal python modal_driver.py --check-orphans
  ```
  Never stop unrelated deployed user apps when cleaning up an orphaned ephemeral app ID.
- **Upload shared blobs once via `modal.Volume.batch_upload()`.** Do not pass 50 MB checkpoints or datasets repeatedly inside RPC spawn arguments.
- **Right-size GPUs for small-batch evals (`L40S` vs `H100`).** Small-batch inference (`B <= 64`) on `< 10M`-parameter models is kernel-launch and CPU-step bound, not H100 Tensor Core bound. Moving evals from H100 to L40S cuts spend **~47%** at identical wall time.
- **Use built-in Modal billing & 1 Hz NVML GPU telemetry (`tools/modal_telemetry.py`).** Query `modal billing report --for "today" --show-resources --json` for exact per-app USD by resource (`H100`, `L40S`, `CPU`, `Memory`), and sample 1 Hz NVML utilization + CPU-wait vs. GPU-work phase timing to catch GPU starvation immediately.
- **Keep Inductor and Triton compile caches on local NVMe (`/tmp`), never loose on a `modal.Volume`.** Copying tens of thousands of tiny compile-cache files over a network FUSE volume puts GPU containers into disk sleep at 0% utilization. If you need persistence across runs, pack `/tmp` into **one atomic tarball** on the Volume (Pattern 24), and verify within 60 seconds of launch that containers booted past startup with GPU memory allocated.
- **Use GPU fallback lists and record actual hardware.** `GPU = ["L40S", "L4"]` avoids capacity stalls; `modal_driver.py` logs `nvidia-smi` GPU names in `.telemetry.jsonl`.
- **Use speculative canary gating for expensive GPU campaigns.** See [examples/modal-gpu-canary/launch_canary.py](../examples/modal-gpu-canary/launch_canary.py) for the complete pattern (`2` fast canaries + `N` main workers in one detached app, cancelling main workers via `call.cancel(terminate_containers=True)` if the Tier 3 audit fails).
- **Dynamic worktree paths:** Mount `Path.cwd().resolve()` so Modal jobs run cleanly from any git worktree.
- **SMT bonus on compiled C++ CPU bursts:** On Modal CPU containers, `cpu=8.0` provides 8 physical cores (16 vCPUs); compiled C++ engines running `16` worker threads measured ~1.97x higher throughput per dollar than `8` threads.
