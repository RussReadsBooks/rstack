# This machine

The branch of [rstack-compute](SKILL.md) for computing on the user's own machine. Read it for any job that runs here, and always when the rstack-compute rule names no account, because then this machine is the whole fleet.

A laptop run on one core is many times slower than it needs to be. Use all of it.

## The short path

A job that finishes on this machine in about ten minutes takes the small-job path at the top of [SKILL.md](SKILL.md), and nothing here.

## 1. Work down this list

Each item gains more than the ones below it:

1. **An established package** for the math, as the skill says.
2. **This machine's GPU**, when the precision allows it. On a Mac, MLX, PyTorch's `mps` device and JAX run array math on the GPU, at 32 bits only, because Apple's GPUs have no 64-bit floating point. Run the regression test at 32 bits before trusting it. On a machine with an NVIDIA GPU, CuPy, PyTorch, JAX and Numba run it through CUDA.
3. **Vectorized math.** Replace a loop over numbers with one array operation, in NumPy or the package's own arrays.
4. **Every core.** Launch with `guard.py run`, which starts one worker per core it allocates.
5. **Threads for the leftover cores.** With fewer workers than cores, `guard.py` gives each worker more math-library threads, so no core sits idle.

Stop going down the list when the next item would take longer to build than it would save.

When a rented account would cut the wall-clock time sharply, say so to the user in one line, with the estimate. The rule decides whether to rent, and the user writes the rule.

Done when the job uses the highest item on the list that pays for itself.

## 2. Launch through guard.py

```
guard.py run --task-gb GB --tasks COUNT -- COMMAND WITH {workers}
```

`run` makes the resource request and puts the number of workers in its allocation where the command says `{workers}`. Give `--task-gb` the runbook's peak memory, or twice your guess. Without it, the run makes no memory request and is first in line for preemption when it grows.

For work bound by the network or the disk, such as downloads, uploads and file conversion, set the worker count yourself with `--workers 32`. Its parallelism should not be tied to the cores.

## 3. Use an established work queue

Use GNU parallel, not a bare `xargs`. It keeps a log of every task, retries a failure, resumes a run that was stopped, and stops on a flood of failures, which is a circuit breaker:

```
guard.py run --task-gb 2 --tasks 400 -- \
  parallel -j {workers} --joblog run.log --resume-failed --retries 2 \
           --halt soon,fail=20% python handler.py {} :::: tasks.txt
```

The watcher reads `run.log` for failures and hangs. Install it with `brew install parallel` on a Mac, or the system's package manager on Linux. Inside Python, `concurrent.futures.ProcessPoolExecutor` with `max_workers` from `GO_GO_GO_WORKERS` does the same job for a fan-out written in Python.

## 4. Know the machine

- **Core types.** Many Apple processors have efficiency cores, which do about a third of the work of the others. `guard.py` reads each core type's name and counts efficiency cores at a third. Keep chunk sizes small enough that a task on an efficiency core does not finish long after the rest.
- **Other programs.** The user's browser, editor and other agent sessions use cores too. `guard.py` measures what is idle at launch.
- **Power and sleep.** A laptop on battery, or in Low Power Mode, runs slower. Closing the lid on battery sleeps the machine whatever `guard.py` does. For a run longer than a few minutes, keep it on power, and say so to the user when it is not.
- **Many small files.** Write results outside folders that sync, such as iCloud Drive or Dropbox, because a sync of a hundred thousand files slows everything. Spotlight indexes them too.
- **Compiled-code caches.** Numba compiles on first call in every process. Turn on its cache, with `cache=True`, so each worker does not compile again.
- **Earlier results.** The previous run's outputs are free reference results for the regression test. Keep them until the new run is checked.

## 5. Scheduling on this machine

Other agent sessions use this machine at the same time. `guard.py` is the **scheduler** between them, and it serves runs first come, first served.

- **Resource request and allocation.** At launch, `run` asks for one core per worker and `--task-gb` of memory per worker. The scheduler counts the cores in use as those allocated to live runs plus a one-second sample of everything else. It grants what is left, and records the **allocation** in the scheduler state (`~/.cache/go-go-go`), so two runs that start in the same second get different allocations.
- **Threads.** Each worker's math libraries are held to the number in `GO_GO_GO_THREADS`. That is one when there is a worker for every idle core, and more when there are fewer workers than cores.
- **The reserve.** A fifth of the machine's cores and a fifth of its memory are never allocated.
- **Pending.** When not even one worker fits, `run` starts nothing and exits with code 75. With `--wait` it stays pending, and pending runs are granted in the order they asked. When the rule names an account, rent instead of waiting.
- **Preemption.** When free memory falls below the **low-memory threshold**, a tenth of the machine, the watchdog preempts the run that has grown furthest past its allocation. When no run is past its allocation, it preempts the newest. It asks the run to stop, and stops it three seconds later if it has not. The next run in that order is preempted only when memory stays low two seconds later.
- **Clean up.** Each run gets its own temporary folder, removed when the run ends.
- **Staying awake.** On a Mac, `run` keeps the machine from sleeping while it executes, except when the lid closes on battery.

`guard.py` keeps the reserve, the low-memory threshold and the two seconds fixed. They cover the run whose benchmark was wrong, so keep them as they are.
