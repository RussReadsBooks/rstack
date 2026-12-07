# Launching on Modal

The recipe for a job that rents from Modal. [modal_driver.py](modal_driver.py), beside this file, is a complete driver. Copy it into the project and edit the four parts marked EDIT. Its demo has run on Modal as written, with Modal 1.7.

## Prove the account first

```
uv run --python 3.12 --with modal --with numpy python modal_driver.py --demo
```

It runs a 40-unit toy job in about fifteen seconds for a few cents. A second launch reports 40 cache hits and starts no container. Run it in the first minute, in the background, while you read the user's code.

## The four edits

1. **The job's settings**, at the top. They are the name, the defaults of the parameters, the pinned dependencies, the project's own packages, the cores and memory per container, the parallelism, the chunk size, the timeout, the prices and the estimate of the spend.
2. **`units()`** returns the scope as a list of units. A unit is plain data.
3. **`compute(unit)`** is the project's math for one unit. It returns bytes.
4. **`check(unit, result)`** raises when a result is not sound.

Three of the settings need a word more:

- **`DEFAULTS`** maps each parameter to its default value. The cache key leaves out a parameter that equals its default, so adding a new parameter with its default keeps every cached result. `compute` and `check` receive the unit with every default filled in.
- **`LOCAL_PACKAGES`** names the project's importable packages, such as `["mysim"]`. The driver ships them with `add_local_python_source` as the image's last layer, so an edit to them rebuilds nothing. Only their `.py` files go. The code hash in the telemetry covers these files and the driver.
- **`PRICE_PER_CORE_S`, `PRICE_PER_GIB_S` and `PRICE_PER_GPU_S`** start as `None`. Fill them from [Modal's price list](https://modal.com/pricing) before a real run, and set `ESTIMATE` to the plan's spend in dollars. The heartbeat then shows the spend, and the driver prints one spend alert when the spend passes 1.6 times the estimate. The run keeps going.

A unit that reads input files names them under `"files"`, such as `{"seed": 3, "files": ["data/mesh.h5"]}`. The cache key takes the hash of each file's content and not its path, so a moved file keeps its results and a file edited in place recomputes them. The driver keeps these hashes in the cache folder by path, size and modification time, so it reads a file again only after it changes. The workers cannot read these paths. Put the files on a Volume, as below, and have `compute` read them there.

Leave `cache_key`, `handler` and `run` as they are until the job computes. They already do what the skill asks:

| The skill asks for | Where it is in the driver |
|---|---|
| A cache key from the stage, its cache version, the parameters and the input files | `cache_key` and `file_hashes` |
| The fan-out drops cache hits, listing the cache once | The first lines of `run` |
| An idempotent write under a temporary name | `fold` |
| Telemetry with every result: the startup time, the task time, the hash of the code, the instance type and the GPU's name | `handler` and `fold`, written to `.telemetry.jsonl` in the cache |
| A circuit breaker that stops every app | `fold` trips it, and `run` stops every app |
| Orphaned tasks found and retried | `fan`, after its maps end |
| Every unit of the scope accounted for | The assertion at the end of `run` |
| A heartbeat, with any hang | `heartbeat`, every 30 seconds, summed over every app |
| One math thread per worker | `handler` |
| One worker per core | `in_processes`, when `CORES` is 2 or more |

How the driver handles failures:

- **A unit that raises** is a result. The handler records the error and goes on with the task's other units.
- **A task that hangs** runs until Modal stops it at `TASK_TIMEOUT_S`, and Modal retries it up to `MAX_RETRIES` times. The driver never abandons a map that is still running. It reads every map to its end, and the heartbeat reports a hang when no result has landed for five times the median task, or 300 seconds at least.
- **Units left without a result** when an app's maps end are retried at once, one unit a task, while that app's containers are warm. Each app retries its own units without waiting for the other apps. A unit whose last two attempts failed with the same error is recorded as failed and not retried again. A unit with no result after every retry is recorded as orphaned.
- **The circuit breaker** trips when the first ten units all fail with the same exception type at the same file and line, or when more than a fifth of the first twenty or more units fail within a minute of the first dispatch. It compares the type and the location, and not the message, because the message usually holds the unit's own values. A breaker in any app stops every app, and the driver exits with code 2.

## What earlier jobs learned on Modal

Each of these cost a failed or slow run. The driver already handles the first five.

- **Modal resets the thread variables.** It sets `OMP_NUM_THREADS` and the others to the container's cores at run time, over the image's environment. A library loaded before the handler runs has already read them. The handler pins the variables back and caps every loaded math library at one thread with `threadpoolctl`, or results differ in the last digits from a one-thread run.
- **The launch rate is per app.** Modal starts a few containers a second for one app. Set `APPS` above 1 and the driver deals the tasks across that many apps, each launching at its own rate.
- **One map runs at most 1,000 inputs at once.** A job that sat at about 950 containers was held there by this, and not by any account limit. The driver splits a larger job over several maps that run together.
- **A map keeps going only when told to.** `return_exceptions=True` records a failed task and carries on. Without it, the first failure ends the map.
- **A task can vanish.** A container that dies returns nothing, and a task that hangs returns nothing until its timeout. Modal's timeout and retries handle both, so the driver reads each map to its end and then retries the units still without a result, one unit a task.
- **Memory grows with the problem.** A container stopped for memory shows "exit code 137" in Modal's log. Set the memory limit from the largest unit, and raise it when that happens.
- **The local Python must match the image's.** The driver sends the handler as a serialized function, so it builds the image with the Python version it is running under.
- **Launch from a clean copy of the code.** The workers run the files on disk, and the code hash names a commit only when every file is committed. Refuse to launch with uncommitted files in the folders the workers import.
- **Print before each slow import.** In a handler that loads native libraries, print a line and flush it before each import. A crash inside one then names its step in Modal's log.

## More patterns that have run

**A GPU, with a fallback order.** Set `GPU` in the driver. Modal tries a list in order, so a shortage of the first type moves to the next without you:

```python
GPU = ["L40S", "L4"]
```

A fallback list means workers differ, so the handler records each container's GPU name from `nvidia-smi --query-gpu=name --format=csv,noheader`, and the summary lists the names seen.

**Cores that burst.** `CORES = (1.0, 3.0)` reserves one core and lets the container use three, billed by use. It suits a task with a short parallel part, such as preparing its own input.

**A progress record the workers write.** A `modal.Dict` is shared between the driver and every container. Each worker writes its state as it goes, and the driver reads who is running without waiting for a result:

```python
progress = modal.Dict.from_name(f"{APP}-progress", create_if_missing=True)
progress[task_id] = {"state": "running", "at": time.time()}      # in the handler
running = sum(1 for _, v in progress.items() if v["state"] == "running")   # in the driver
```

This is how a watcher sees which task hangs while it is still out.

**Input data on a Volume.** Upload only the files the Volume lacks, in one upload:

```python
vol = modal.Volume.from_name(f"{APP}-data", create_if_missing=True)
have = {Path(e.path).name for e in vol.listdir("blobs", recursive=True)}
with vol.batch_upload(force=True) as upload:
    for name, path in missing.items():
        upload.put_file(str(path), f"blobs/{name}")
```

Mount it in the function with `volumes={"/vol": vol}`. Name each file by the hash of its content, so a file that has not changed is never sent twice.

## What the driver does not do yet

- **Outlive the laptop.** The driver is a process on the machine that started it. It holds the maps, writes the results and runs the retries, so when that machine sleeps or disconnects, the run stops. For a run of more than an hour or two, run the driver itself somewhere that stays up. One way is inside a Modal function with a long timeout, writing the cache to a Volume. Another is a rented machine. Neither has been tested with this driver, so prove the one you choose with the demo first.
- **Large results.** It returns each result to the driver, which suits results of a few megabytes. For larger ones, write the result to a Volume from inside the handler and return only the telemetry. Writing results there from a worker is not a pattern that has run, so prove it with the toy job first.
- **Backup attempts and a shrinking chunk size.** The map hands out tasks itself, so the driver cannot give an idle container a second attempt. A task that hangs waits for its timeout.
- **Exact spend.** The spend is an estimate from the requested cores, memory and GPUs, times the time each container reported, plus the full timeout for each attempt of a task that timed out. It leaves out idle containers waiting for their idle timeout. Modal's usage page has the billed figure.
- **Forking safely in every project.** With `CORES` at 2 or more, the handler forks one worker process a reserved core, inside a container that already runs Modal's own threads. A forked process can hang if another thread held a lock at the moment of the fork. This has run on the demo and a small test, and not on a real job, so run a few tasks with the project's own `compute` before the full job.
