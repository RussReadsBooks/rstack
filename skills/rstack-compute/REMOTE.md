# Rented machines

The branch of [rstack-compute](SKILL.md) for a job that executes on rented machines. Launch on a guess now, and find the best instance type while the job runs. A job rents from one account. This machine can still hold the driver, and it executes the first sample of units while the rented machines are being staged. It stays in the work queue as long as it does more than about a twentieth of the work, which on a small fleet is a large share.

Steps 1 and 2 are what step 1 of the skill starts in the first minute. Read them while those are running.

Each provider has a recipe. Start from it, and do not write a launch from nothing. Each one names the established tool for the work queue, the retries and the launch on that provider, and uses hand-written code only where the tool falls short:

- Modal: [recipes/MODAL.md](recipes/MODAL.md), with a driver that has run on Modal.
- AWS: [recipes/AWS.md](recipes/AWS.md), with AWS Batch as the default. Its snippets have not been run as part of this skill.

A provider with no recipe gets one written into the accounts' runbook as you go, and offered back as a field report.

## 1. The account and its limit

The rstack-compute rule in the user's agent file names the account you may rent from, and approves the spend. Rent from the one the project already uses, and build on what is established there. When the rule names several and the project has used none, take the one that answers and suits the work, and stay on it. Mixing accounts in one job means building everything twice.

For an account the rule does not name, give the user the estimate and ask once.

Check that the account answers:

- Modal: a token in `~/.modal.toml`. `uvx modal` runs the CLI when `modal` is not installed.
- AWS: `aws sts get-caller-identity`.
- Google Cloud: `gcloud auth list`.
- A machine of the user's own: a host in `~/.ssh/config`.

Credentials held in a password manager need the user's fingerprint or sign-in. Put every such request in the one message of the skill's step 1, and launch on the accounts that already answer.

Then find the account limit, which is more than one number:

- **Each region and each pool.** An AWS account has a separate limit in every region, and separate ones for on-demand and spot machines. Stay in the region that holds the data. Add a second region only when the account limit is the bottleneck and the data can be copied there.
- **A raise.** When the account limit is the plan's bottleneck, request the raise as soon as the plan says so. The accounts' runbook records how long the last one took.
- **What the limit counts.** Find out whether it counts machines, containers, cores or GPUs. When it counts machines or containers, each one can hold many cores, and the limit in workers is that much larger.
- **A fallback list.** Give each launch several instance types and several zones, so a shortage of one moves to the next without you.

Use on-demand machines for the work the answer waits on. Spot machines are extra workers on top. A provider can take one back, and its task then returns to the work queue.

Done when the account answers, you know its account limit, and any raise is requested.

## 2. The environment and the data

- **The environment.** Build it once per account, from the project's list of dependencies. Keep the code in a separate layer on top, so an edit to the code rebuilds in seconds. Bake in whatever every worker would otherwise repeat at startup: installs, downloads, compiled code.
- **Threads.** Set each worker's math libraries to one thread, as `guard.py` does on this machine. A worker that starts a thread for every core of its host slows every worker beside it.
- **Input data on this machine.** Upload it once, compressed, with a parallel transfer, to the account's storage. Choose the region in the first minute: the region of the data's online source when it has one, otherwise the account's default region. Move it only when the plan's instance type has no account limit there. Send the data the first tasks need first.
- **Dispatch by arrival.** A unit whose input has not landed yet fails at once. Dispatch each unit only when its input is in the account's storage, and add units to the work queue as the upload lands.
- **The staging time.** Measure the network with a burst test and estimate the upload from that, as [NETWORK.md](NETWORK.md) says. It is often the bottleneck of a first run, and it belongs in the plan.
- **A large input that every task reads.** Put it where a worker reads it at local-disk speed: on each machine's own disk, or in memory. Choose instance types with the disk and memory for it. A few large machines that each hold one copy beat a thousand small ones that each read it over the network.
- **The driver, the cache and the roll-up.** They go beside the data and the results, in the account's storage. Large results stay there, and the user receives the roll-up's small output.
- **The workers' own credentials.** Give the driver and the workers a role of their own on the account. A credential borrowed from the user's sign-in can expire in an hour and stop the dispatch mid-run.
- **The first time on the account.** Working out how to launch there is the slow part. Write the launch recipe into the accounts' runbook as you go, so it is paid for once.

Done when a worker on the account can start, import the code, and read its input.

## 3. Choose the instance type and the parallelism

First decide CPU or GPU. Code that already runs on a GPU goes on a GPU. Code on CPUs whose profile is array math gets a GPU plan priced beside the CPU one, with the hours to port it. Check the precision as the skill says: math that needs 64 bits runs only on A100- or H100-class GPUs, or on CPUs.

Then choose an instance type without testing:

1. the one the accounts' runbook records with the most throughput per unit of the binding account limit: per vCPU, per GPU or per container,
2. otherwise the one with the fastest cores on offer, with twice the memory you expect a task to need.

Prefer large machines with one worker per core. Providers count launches and often their limits by the machine or the container, so a 96-core machine arrives as one launch and brings 96 workers. The launch rate is then in machines a second, and the workers arrive 96 times as fast.

Then choose the **parallelism**. Workers arrive at the provider's **launch rate**, and a worker that arrives after the work is gone does nothing. So the parallelism worth asking for has a ceiling:

```
useful parallelism = √(2 × the work in worker-seconds × the launch rate)
```

Take the launch rate for this instance type from the accounts' runbook. When it has none, assume 5 workers a second, and correct it in step 5.

Launch at the smallest of three numbers: nine-tenths of the account limit, the useful parallelism, and one worker per task. Launch through the work queue, so a worker that finishes a task takes another. When each worker must execute one task and exit, raise the chunk size until a task lasts as long as the ramp-up time, or the first workers leave before the last arrive.

Estimate the wall-clock time with every part in it:

```
ramp-up time    = startup time + parallelism ÷ launch rate
wall-clock time = staging time + fan-out time + startup time + half of (parallelism ÷ launch rate)
                  + work ÷ parallelism + the longest task + roll-up time
spend           = the work in worker-hours × price per hour
total cost      = wall-clock hours × the value of time + spend
```

These are the numbers for the plan lines in the skill's step 2. The staging time is the environment build and the data upload, whichever ends later. The bottleneck is whichever term you could not make smaller: the staging, the account limit, the launch rate, the fan-out or roll-up, or the startup time.

Done when the plan's workers are requested.

## 4. Guardrails

Set all five at launch. They stop an accident, and the total cost decides the spending.

- A **timeout** on every task, at five times the task's expected seconds, and reset to ten times the median task time once the telemetry has it. Give every worker a lifetime of several times the expected run, so a slow run is never cut off near its end.
- An **idle timeout**, so a worker with no task shuts itself down. Make it long enough to keep workers warm for the retrospective's benchmarks.
- A **memory limit** per worker of twice the memory you expect. Raise it when a task goes out of memory, which shows as exit code 137, and never lower it during a run.
- A **spend alert** at 1.6 times the estimated spend. It tells you the estimate was wrong, and the run keeps going. Only a **budget** the user wrote into their rule stops a run.
- A **tag** naming the job on every resource, so a later session can find what was left.

Done when every worker is under all five.

## 5. Benchmark with the last tenth, and move to the lowest total cost

Give the remaining tenth of the account limit to two to four other instance types, launched in the same minute. For work on a GPU, try other GPU types. For work on CPUs, try instance types that differ in speed and in memory per core. When the code can run on both, include at least one of the other kind: a GPU type for a job on CPUs, and a CPU type for a job on GPUs.

These workers take real tasks from the same work queue, so their work counts and the **benchmark** adds no wall-clock time. Run the regression test on the first result from each instance type before you trust it. A different processor or math library changes the last digits, so compare within the job's tolerance.

At each look in the Tune phase, read two numbers for each instance type from its telemetry. The **throughput** comes from the units each worker finished per hour, counted in units and not tasks, because chunk sizes shrink near the end. When unit sizes vary a lot, give each instance type the same few calibration units first. The **launch rate** comes from the times at which workers were requested and started their first task. Then price each instance type for the tasks that remain, with the formulas in step 3.

When another instance type's total cost is lower by more than a tenth, make a **rolling update**: start every new worker on it, and **drain** the workers on the old one. No task was promised to a worker, so the work queue does the rest.

Correct the parallelism to match. When workers are still arriving and the work left needs fewer, stop launching. When the launch rate is higher than the plan assumed and the account limit allows it, launch more.

The total cost settles the judgment calls:

- An instance type twice as fast at twice the price spends the same and halves the wait, so it wins.
- Parallelism costs nothing extra, because twice the workers run for half the time. Run at the account limit, up to the useful parallelism and one worker per task.
- At the account limit, the faster instance type wins until its extra spend passes the value of the time it saves.
- When units differ a lot in size, sort them into two or three classes and give each class the instance type that fits it.

Stop benchmarking an instance type once it has returned twenty results, and move its workers to the one with the lowest total cost.

Done when every worker is on that instance type, and each instance type's throughput, launch rate, startup time and price are in the accounts' runbook with today's date.

## 6. Teardown

When the run ends and the retrospective's benchmarks are done, list what still runs under the tag and stop it. Name anything you kept on purpose, such as stored results or warm workers for a job the user is about to submit, with its monthly spend.

Done when that list is empty.
