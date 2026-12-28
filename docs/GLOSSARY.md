# rstack engineering glossary

The words that `rstack-design`, `rstack-compute`, `guard.py`, and agent reports use across the Seven Levels of Engineering Abstraction. Each entry is the standard term, and it is the one word used here for a thing that documentation names several ways. "Also called" lists those other names and who uses them. "Avoid" lists the names these skills do not use.

The diagram below shows how the Seven Levels of Engineering Abstraction fit together so every agent knows its exact role and authority.

## The two loops

```
Level 1  User (Human Engineer) Goals, requirements, fidelity ratchet, one-way doors, budgets
  |
Level 2  Design Orchestrator   Design loop, scope, trade studies, 1-line compute status
  |        \
  |         -> Level 3  Domain Subagents (physics, CAD, optics, reports)
  |
  |  <-- contract: scope + fidelity ratchet in, verified results + speedups back -->
  |
Level 4  Compute Orchestrator  Compute loop in isolated worktree/thread, auto-lands wins
  |        \
  |         -> Level 5  Compute Subagents (kernels, tests, profiling, roll-up)
  |
Level 6  Compute Infrastructure  guard.py, modal_driver.py, state.py, ab_bench.py, parity.py
  |
Level 7  Hardware              Local CPU/GPU (Apple Silicon, CUDA) and cloud (Modal, AWS)
```

**User (Human engineer)**:
Level 1 in the Seven Levels of Engineering Abstraction: the human decision-maker who owns the mission. The user sets goals, true requirements, the current **fidelity ratchet**, budgets, and final sign-off on one-way doors. Both the design loop (Level 2) and the compute loop (Level 4) exist to amplify the user's judgment and protect their time.
_Also called_: Level 1, human engineer, principal engineer.

**Design orchestrator**:
The Level 2 agent that runs the design loop with the user. It turns product goals into candidate concepts, domain models, hardware specs, and trade studies, dispatches Level 3 domain subagents, and hands heavy computing questions across the boundary to the compute orchestrator.
_Also called_: design agent, Level 2 orchestrator.
_Avoid_: Compute orchestrator, which owns Levels 4 to 7

**Compute orchestrator**:
The Level 4 agent that answers computing questions in the least wall-clock time, and makes the next answer faster whenever no question is waiting. It may change anything about how results are computed. It may not change what was asked, silently drop below the user's current fidelity ratchet, or choose among designs.
_Also called_: compute agent, Level 4 orchestrator.
_Avoid_: Worker, which is one process

**Design loop**:
The user, or a design orchestrator working with them, reading results and deciding what to ask next. It owns the scope, and it runs the algorithm on the design.
_Also called_: the outer loop.

**Fidelity (and the fidelity ratchet)**:
How closely a model represents the real system: its physics, its inputs, its geometry, and its resolution. **Fidelity is a ratchet set by the user to match the project's current maturity.** In early conceptual design, a fast minimum-viable model (such as a linear center-of-pressure equation) is the right fidelity; as the program matures, the user ratchets fidelity upward (such as a full CFD sweep over angles of attack). The compute orchestrator must match the user's current ratchet: never silently drop below it during an optimization, never refuse to run a fast conceptual model just because higher-fidelity physics exists, and offer to let the user ratchet fidelity upward for free when speedups create compute headroom.
_Also called_: model fidelity, fidelity ratchet.

**The algorithm**:
Five steps for improving a design or a process, done in this order: make the requirements less dumb, delete the part or the step, simplify and optimize, accelerate, and automate. The order matters, because optimizing a step that should not exist is the commonest mistake.
_Also called_: Musk's five steps.

## The design loop

**Requirement**:
A hard, non-negotiable limit that cancels the project or creates a real safety or regulatory failure if missed. A project has very few true requirements. Every requirement names who owns it and why it exists.
_Avoid_: Calling every target or preference a requirement

**Design criterion**:
A target used to guide optimization, such as mass, thickness, power draw, or response time. Each design criterion has one target number and its derivation. Missing a design criterion is acceptable when a short written justification shows the trade is not worth the cost, schedule, or complexity.
_Also called_: design target, goal.
_Avoid_: Requirement, which cannot flex

**Intrinsic complexity**:
The physical complexity built into a concept, counted in concrete parts and operations such as prisms, gratings, seals, actuators, tight tolerances, or active switching. Used in trade studies instead of invented cost estimates so the human can judge complexity against performance directly.
_Avoid_: Composite score, weighted index

**Congruency pass**:
Updating downstream complexity counts, trade tables, and prior notes after a design is simplified, so earlier numbers do not penalize the simpler version.

**Establishing shot**:
The first visual in a review or decision message that shows the whole assembly or all candidate concepts side by side, so the reader knows what every label refers to before looking at details.

**One-way door**:
A decision that is slow or expensive to undo, such as ordering parts, sending a board to fab, machining hardware, or publishing externally. One-way doors require human approval and an independent review. Reversible choices do not.
_Also called_: irreversible decision.

**Speculative work**:
Starting analysis, layout, or prototyping on inferred dimensions or early assumptions instead of blocking on the human, with the intent to amend when final measurements arrive. Worth doing when the expected wall-clock savings outweigh the cost of throwaway work and review distraction.

## The work

**Fast flow**:
The way of working this skill requires: decide, act, and tell the user what was done, without asking permission first. The user steers when they disagree, and the agent changes course at once. It asks only for what only the user can give, such as a sign-in or a cut to the scope.
_Also called_: act and notify, bias for action, mission command (the military).
_Avoid_: Asking for approval before each step

**Scope**:
The work the user asked for. All of it must be completed. The agent chooses how to complete it at the lowest total cost, and never makes it smaller. Only the user changes the scope.
_Also called_: workload, requirements.

**Job**:
All the work submitted in one request.
_Also called_: batch job. When it is many like pieces, an array job (AWS Batch) or a job array (Slurm).
_Avoid_: Batch, campaign, battery

**Task**:
The piece of a job that one worker executes at a time.
_Also called_: input (Modal). A partition or a shard, when it is a slice of data.
_Avoid_: Chunk, and "job" for a piece

**Unit**:
The smallest piece of a job that can be computed independently of the others.
_Also called_: item, element, record. In a parameter sweep, a trial or a point.
_Avoid_: Item, case

**Chunk size**:
The number of units in one task.
_Also called_: `chunksize` (Python), granularity. Machine-learning documentation says "batch size".

**Run**:
One execution of a job. Going back for the tasks that failed is another run of the same job.
_Also called_: job run (AWS Glue, Databricks), execution.
_Avoid_: Job, for one execution of it

**Attempt**:
One execution of a task.
_Also called_: try.

**Retry**:
A further attempt at a task whose earlier attempt failed.
_Also called_: rerun, resubmission.

## The hardware

**Machine**:
One computer that executes tasks, the user's own or rented.
_Also called_: node (Slurm, Kubernetes, Ray), instance (AWS), container (Modal). A container is strictly a walled-off share of a machine, and for this skill it behaves as one.
_Avoid_: Node, instance, box

**Driver**:
The process that performs the fan-out, submits the tasks and performs the roll-up. It runs on whichever machine suits the job: the user's own, or a rented one beside the data.
_Also called_: driver program (Spark), local entrypoint (Modal), orchestrator, coordinator.
_Avoid_: Head node, controller

**Core**:
One processor inside a machine. It executes one thing at a time.
_Also called_: CPU core. Cloud price lists count vCPUs, and on most AWS instance types one core is two vCPUs.
_Avoid_: Core type, thread

**Worker**:
One process that executes tasks one after another. It normally keeps one core busy.
_Also called_: worker process. A machine or a container can hold many workers, one for each of its cores.
_Avoid_: Thread, instance

**Instance type**:
The hardware specification a worker runs on: its cores, memory, GPU and price.
_Also called_: machine type (Google Cloud), VM size (Azure). Modal has no named instance types, and there it is the GPU type together with the CPU and memory requested.
_Avoid_: Kind of machine, core type, flavor

**Parallelism**:
The number of workers executing tasks at the same instant.
_Also called_: degree of parallelism. Modal says "concurrency", which strictly means tasks in progress during the same period, possibly taking turns on one core.
_Avoid_: Width, concurrency

**Useful parallelism**:
The most workers worth asking for. Workers arrive at the launch rate, and one that arrives after the work is gone does nothing, so the useful parallelism is about the square root of two times the work in worker-seconds times the launch rate.

**Data locality**:
Executing the computation where the data is stored, to avoid the time and the fees of moving it. The driver goes beside the data.
_Also called_: data gravity.

## The pipeline

**Handler**:
The code that executes one task and writes one result.
_Also called_: task function (Ray, Prefect, Celery), function (Modal), entrypoint.
_Avoid_: Runner, task function

**Established package**:
An open-source library that experts have built and tuned for one kind of computation, such as finite elements or radiative transfer, usually compiled Fortran, C++ or CUDA. It is the default for any core math, because any computation worth doing at scale already has one, and it is faster and more often correct than code written for the job. When it falls short, edit it, wrap it or port it, and never replace it with hand-written math.
_Also called_: library, solver, scientific package.
_Avoid_: Writing your own kernel

**Vectorize**:
To replace a loop over numbers with one operation on a whole array, so that compiled code does the loop.
_Also called_: array programming.

**Port**:
To make code run on hardware or a system it was not built for, such as moving CPU code to a GPU, x86 code to Apple silicon, or a 32-bit build to 64 bits. It means editing the source, rebuilding it and fixing what breaks, and it is the expected cost of using the best package.
_Also called_: porting, cross-compiling.

**Fan-out**:
Splitting a job into tasks and dispatching them to workers.
_Also called_: scatter, map.

**Roll-up**:
Collecting the results and aggregating them into the answer.
_Also called_: fan-in, aggregation, gather, reduce.
_Avoid_: Fan-in, merge

**Work queue**:
Where tasks wait until a free worker takes the next one.
_Also called_: task queue (Celery), job queue.
_Avoid_: Late binding, list

**Result**:
The output of one task.
_Also called_: output, artifact.

**Serial fraction**:
The share of a job's work that cannot run in parallel, such as a fan-out or a roll-up on one core. By Amdahl's law it caps the speedup at 1 divided by the serial fraction, however many workers there are.
_Also called_: sequential portion, serial part.
_Avoid_: Serial part

**Idempotent**:
Describes a task whose observable effects and returned result are the same whether it is executed once or several times (for example, writing atomically under a content-addressed key rather than appending duplicate records). An idempotent task is safe to retry.
_Pronounced_: eye-dem-POH-tent. The noun is idempotence or idempotency.

**Telemetry**:
The measurements a task records about its own execution and returns with its result: the instance type it ran on, the version of the code, and the time each stage took.
_Also called_: instrumentation, metrics. A trace is one kind of telemetry.
_Avoid_: Trace, log

## Reusing results

**Incremental computation**:
Executing only the parts of a job whose inputs changed, and reusing every other result from an earlier run.
_Also called_: incremental build (Make, Bazel), resume (Nextflow, Snakemake).

**Stage**:
A step of a job that reads its declared inputs and writes one output. A stage whose input comes from another is downstream of it, and that other stage is upstream.
_Also called_: step, rule (Snakemake), target (Make), node of the dependency graph.
_Avoid_: Step or phase, as a name for a stage

**Cache**:
The store of results from earlier runs, each filed under its cache key.
_Also called_: artifact store, result store, content-addressed store.

**Cache key**:
A hash of everything a result depends on: the stage and its cache version, the parameters, and the inputs. Two results with the same cache key are the same result.
_Also called_: fingerprint, digest, content hash.
_Avoid_: ID, tag

**Cache hit**:
Finding a result already in the cache under the cache key, so that nothing executes. A cache miss is not finding one.

**Cache version**:
A number in a stage's code that is part of every cache key the stage produces. Raising it makes the stage recompute. Its author raises it when a change alters the stage's results, and leaves it alone for an optimization or a comment.
_Also called_: cache key version, stage version, salt.
_Avoid_: Results version, and "version" on its own, which means the version of the code

**Cache invalidation**:
Making cached results unusable because what they were computed from has changed. Here nothing is deleted. The cache key changes, so the old results are no longer found. For example, raising a stage's cache version invalidates every result that stage has cached, and every result downstream of it.
_Also called_: invalidation, cache busting.

**Over-invalidation**:
Cache invalidation that reaches results no change affected, so work is recomputed and comes out the same. It happens when a cache key takes in something the result does not depend on. For example, a key that includes a hash of every file in the repository makes an edit to a document recompute the whole job.
_Also called_: unnecessary invalidation, spurious rebuild.

**Stale result**:
A cached result that no longer matches what the current code and inputs would produce, and that is still returned as a cache hit. It happens when a cache key leaves out something the result depends on. For example, a fix that alters results, made with the cache version left alone, keeps returning the results from before the fix.
_Also called_: stale cache entry, stale data, under-invalidation.

**Regression test**:
Executing a few known units again after a change to the code or the machine, and checking each result against its reference result. It lets the code be optimized freely, because every edit is proven to still give correct results on known inputs before any worker uses it.
_Also called_: golden test, snapshot test.

**Reference result**:
A stored result for a known input, checked once as correct, that later results are compared against. It gives every later edit a fixed answer to reproduce, which is what makes a regression test possible. The input can be a real unit from the job or a small synthetic case whose answer is known in advance, as long as it goes through the same code the job uses.
_Also called_: golden output, baseline, snapshot.
_Avoid_: Reference on its own

**Tolerance**:
The largest difference between two numbers that still counts as the same result. Floating-point arithmetic is the reason for it. Two machines with different processors or math libraries round in different places, so the same code gives results that differ in the last digits. Results are therefore compared within a tolerance and never bit for bit. It is given as a relative tolerance, with an absolute one for values near zero.
_Also called_: `rtol` and `atol` (NumPy), epsilon.

## Measuring

**Wall-clock time**:
The time that passes for the user, from the request to the answer. It is what a clock on the wall would show, as opposed to the compute time added up across every core.
_Also called_: elapsed time, turnaround time.
_Avoid_: Runtime, duration

**Startup time**:
The time from requesting a worker to that worker starting its first task. A worker pays it once.
_Also called_: cold start (Modal and other serverless platforms), provisioning time.
_Avoid_: Start-up, startup, boot

**Launch rate**:
The number of workers a provider starts per second, for example 5 a second. The provider limits it, and it differs between instance types.
_Also called_: scale-up rate, provisioning rate. A provider holding it down is rate limiting or throttling.

**Ramp-up time**:
The time from requesting the workers to the last of them computing. It is the startup time plus the parallelism divided by the launch rate. For example, 2,000 workers at 5 a second take 400 seconds to arrive.
_Also called_: scale-up time. The fan-out time is a different thing: the driver's time to cut and dispatch the tasks.

**Per-task overhead**:
The part of each task's time that is not computation, such as loading inputs and writing the result.
_Also called_: task overhead.

**Peak memory**:
The most memory a process holds at any moment of its execution, measured as resident set size (RSS).
_Also called_: peak RSS, MaxRSS (Slurm), high-water mark.
_Avoid_: Memory, RAM use

**Speedup**:
The wall-clock time of a job on one worker, divided by its wall-clock time on N workers.

**Parallel efficiency**:
Speedup divided by the number of workers. At 100%, N workers finish the job N times sooner than one.
_Also called_: scaling efficiency.

**Parallel overhead**:
All the worker time in a run that was not computation: startup time, idle workers, retries, and waiting on the part of the job that is not parallel.
_Avoid_: Lost time, loss, waste

**Utilization**:
The share of the requested cores that are computing at a given moment.
_Also called_: CPU utilization, load.
_Avoid_: Busy cores

**Throughput**:
Units completed per hour, counted in units and not tasks, because chunk sizes change during a run. Instance types are compared on throughput and on throughput per dollar.

**Bottleneck**:
The one thing that limits how fast a run can go, so that improving anything else changes nothing. It is usually the account limit, the launch rate, the staging of data, the serial fraction or the startup time, and rarely the money. Every plan names its bottleneck, and the retrospective goes after it.
_Also called_: binding constraint, limiting factor, critical resource.
_Avoid_: Binding constraint

**Theory of constraints**:
The rule that a system goes only as fast as its bottleneck, so improving anything else changes nothing. Find the bottleneck, remove it, find the next one, and repeat. Old code is replaced this way, piece by piece, while the job keeps running.
_Also called_: the five focusing steps, from Eliyahu Goldratt's *The Goal*. Replacing old code piece by piece while it runs is the strangler fig pattern.

**Bottleneck loop**:
The compute orchestrator's main work: observe the telemetry, orient on the one bottleneck, decide one change for it, and act, by having it made, proven by the regression test and released. Then look again. It runs during every question and between them.
_Also called_: OODA loop (observe, orient, decide, act), from the fighter pilot John Boyd.

**Critical path**:
The chain of events that set a run's wall-clock time, from the request to the answer. A saving on the critical path shortens the run, and a saving anywhere else changes nothing.
_Also called_: the same in project scheduling.

## Scheduling on one machine

**Scheduler**:
The program that decides which run gets which cores and memory. Here it is the guard script, and it serves runs first come, first served.
_Also called_: resource manager, workload manager (Slurm).

**Resource request**:
The cores and memory a run asks the scheduler for before it starts.
_Also called_: requests (Kubernetes), reservation.
_Avoid_: Claim

**Allocation**:
The cores and memory the scheduler grants in answer to a resource request. It can be smaller than the request.
_Also called_: grant, reservation.
_Avoid_: Claim, share

**Pending**:
Describes a run that has made its resource request and is waiting for an allocation.
_Also called_: queued, waiting.

**Scheduler state**:
A folder of small files on the machine, one for each run in progress. Each file records how many cores and how much memory that run was allocated, and how much memory it holds now. The scheduler reads them all before it grants a new allocation, which is how one agent session knows what the others have taken.
_Also called_: cluster state.
_Avoid_: Ledger

**Reserve**:
The share of the machine's cores and memory that is kept free under automatic sizing. For example, a reserve of 20% means automatically sized runs together are allocated no more than 80% of the cores and 80% of the memory (an explicit `--workers` override still checks the memory reserve). A run whose memory grows past its allocation eats into the reserve first, and not into another run. While free memory is inside the reserve, the scheduler grants no new allocation.
_Also called_: headroom, reserved memory.
_Avoid_: Margin, buffer

**Low-memory threshold**:
The level of free memory at which the watchdog starts preempting runs, for example 10% of the machine's memory. It sits inside the reserve, so free memory reaches it only when a run has grown far past its allocation. The watchdog then preempts runs, one at a time, until free memory is back above it.
_Also called_: eviction threshold (Kubernetes), low watermark (Linux).
_Avoid_: Floor, eviction threshold

**Preemption**:
Stopping a run in progress to protect the machine and the other runs. The watchdog preempts the run that has grown furthest past its allocation. When no run is past its allocation, it preempts the newest.
_Also called_: eviction (Kubernetes). Providers use the same word when they take back a spot instance.
_Avoid_: Eviction, kill

**Watchdog**:
A process that monitors a condition and acts when it is violated. Here it monitors free memory and preempts runs before the machine runs out of memory, which risks crashing the computer.
_Also called_: supervisor, monitor.

**Heartbeat**:
The status line each run prints at a fixed interval, every 30 seconds by default, for the agent that launched it. It shows whether the workers are computing and whether memory is climbing, so the agent can catch a problem in the first minute. It includes the utilization, the memory the run holds and the memory free on the machine.
_Also called_: progress log, status line. In most documentation a heartbeat is the "still alive" signal one machine sends another.

**Out of memory (OOM)**:
The state of a machine with no free memory left. What happens next depends on the operating system. A Mac compresses memory and swaps it to disk, slows to a crawl and can stop responding, and it does not stop the run that caused it. Linux, which rented machines run, kills a process outright. That is an OOM kill, and it shows as exit code 137. Neither protects the work, which is why the watchdog acts first.
_Also called_: memory exhaustion. Heavy swapping that makes a machine crawl is thrashing.

## Rented compute

**Account**:
One provider the user rents compute from, such as Modal or AWS. A job rents from one account, the one the project already uses.
_Also called_: workspace (Modal), provider.
_Avoid_: Cloud, service

**Account limit**:
The most hardware an account lets a user run at once, for example 100 GPUs and 2,000 vCPUs. The provider sets it and can raise it on request.
_Also called_: service quota (AWS), quota (Google Cloud), concurrency limit (Modal).
_Avoid_: Quota, limit on its own

**Spot machine**:
A rented machine at a lower price that the provider can take back at short notice. Its task returns to the work queue when it is taken. A machine the provider cannot take back is on-demand.
_Also called_: spot instance (AWS), preemptible machine (Google Cloud).

**Staging**:
Building the software environment and moving the data to where the workers are, before they can compute.
_Also called_: provisioning, data staging.

**Burst test**:
A short measurement of what the network allows, taken from the first minute of a real transfer at several stream counts, such as 4, 8 and 16 parallel streams. It shows whether the limit is each stream, the link itself or the server.
_Also called_: throughput test, speed test.

**Egress**:
Data leaving a provider, or moving between two of its regions. It is slower than data that stays put, and providers usually bill it.
_Also called_: data transfer out.

**Spend**:
The dollars a provider bills for rented compute.
_Also called_: cost, charges, usage. This skill keeps "cost" for the total cost.
_Avoid_: Cost, bill

**Value of time**:
What an hour of the user's wall-clock time is worth in dollars, for example $300 an hour. It is the opportunity cost of an hour spent waiting, set at a professional's rate and not at a minimum wage. Spending on compute is justified whenever it costs less than the time it saves.
_Also called_: cost of delay, opportunity cost.

**Total cost**:
The wall-clock time in hours times the value of time, plus the spend. Plans are compared on this one number.
_Avoid_: Cost, price

**Budget**:
A cap on a run's spend that the user wrote into their rstack-compute rule. It is the only thing that stops a run for spend, and most rules have none. An account can also carry a budget of its own in the provider's settings. Modal's stops workloads at the limit, and AWS's only sends an alert unless it is given an action.
_Also called_: spend limit (Modal), spend cap.

**Spend alert**:
A warning to the agent that a run is spending more than the plan expected, for example past 1.6 times the estimate. It is information only, and the run keeps going.
_Also called_: billing alert.

**Timeout**:
The longest a task or a worker may run before it is stopped. A task's timeout is set at a few times its expected duration, and a worker's at several times the expected run.
_Also called_: time limit, wall time (Slurm).
_Avoid_: Lifetime limit

**Idle timeout**:
How long a worker with no task waits before it shuts down.
_Also called_: scaledown window (Modal).
_Avoid_: Idle shut-off

**Memory limit**:
The most memory a worker may hold before it is stopped.
_Also called_: memory cap, limits (Kubernetes).

**Tag**:
A label on a rented resource that names the job it belongs to, so the resource can be found and its spend attributed.
_Also called_: label (Google Cloud, Kubernetes).

**Guardrails**:
The limits the agent sets at launch so that a mistake cannot keep running unnoticed. There are five. A timeout, an idle timeout and a memory limit apply to every worker, and the provider enforces them. A spend alert tells the agent when the spend passes 1.6 times its estimate, and the run keeps going. A tag on every resource lets teardown find whatever is left.
_Also called_: safeguards.
_Avoid_: Guards

**Rolling update**:
Replacing workers a few at a time with ones on a new instance type or a new version of the code, with no pause in the job.
_Also called_: rolling replacement, rolling deployment.
_Avoid_: Switch

**Drain**:
To stop giving a worker new tasks and let it finish the one it has.
_Also called_: graceful shutdown, decommission.

**Teardown**:
Stopping and deleting every rented resource when a run ends.
_Also called_: cleanup, deprovisioning, termination.

## During a run

**Smoke test**:
A quick execution of the smallest unit and the largest, alone, to check that the handler runs and that its results are correct. It is launched speculatively, at the same moment as the job's first tasks. On rented machines, the first two tasks the fleet takes are these. A passing smoke test then costs no wall-clock time, and a failing one cancels the job early.
_Also called_: sanity check.

**Benchmark**:
A measurement of how fast work executes and how much memory it takes, made to size a run or to choose between instance types or settings.
_Also called_: performance test, profiling run.
_Avoid_: Explorer, sensitivity study

**Pareto front**:
The designs for which no quantity can improve without another getting worse. With several quantities to trade, it is the answer, and the design loop chooses a point on it.
_Also called_: trade-off curve, efficient frontier.

**Speculative execution**:
Starting work before knowing whether it will be needed, and discarding it when it turns out not to be. Here the job launches at the same moment as its smoke test, and is canceled if the smoke test fails.
_Also called_: optimistic execution. In Spark and Hadoop the same words mean something narrower, relaunching a copy of a slow task.

**Circuit breaker**:
A rule that stops the dispatch of new tasks when failures pass a threshold, so that a fleet with one bad setting does not keep failing.
_Also called_: the same in distributed systems, fail-fast.

**Backup attempt**:
A second attempt of a task that is still in flight, started on an idle worker. The first result to land is kept.
_Also called_: backup task (MapReduce), hedged request.

**Orphaned task**:
A task that is neither queued, in flight, finished nor failed, usually because an error at launch went uncaught. The driver finds it by counting every unit, and puts it back in the work queue.
_Also called_: lost task.
_Avoid_: Lost task

**Optimization**:
A change that makes a job faster and leaves every result identical.
_Also called_: performance fix, tuning.
_Avoid_: Improvement

**Correction**:
A change that fixes results already computed, made while the job keeps running. The fix goes to every new task as a rolling update, and the results computed with the flaw are recomputed in a correction queue or corrected in the roll-up.
_Avoid_: Restarting the job

**Correction queue**:
The units computed with a flaw, recomputed in small tasks at the front of the work queue while the job continues. Being small, they catch up with the main job.

**Hang**:
A task that has stopped making progress.
_Also called_: stuck task, stall.
_Avoid_: Stall

**Straggler**:
A task that is progressing but far slower than the rest.

**Checkpoint**:
A long unit's saved state, written every few minutes, from which a retry resumes instead of starting over.
_Also called_: checkpoint and restart.

**Retrospective**:
The review after a run, once the user has the answer. The agent goes through the wall-clock time and the telemetry to find where the time went. It looks for what made up the parallel overhead, where the speedup fell short, and where more parallelism or a better instance type would help. It then makes those optimizations straight away, regression-tests each one, and records the results in the runbook, so the next large job launches faster than this one.
_Also called_: retro. A postmortem is the review after a failure.

**Runbook**:
The written notes and procedure for executing a job again. It holds the launch command, the settings, the known problems, and the settings and results of past benchmarks. Each retrospective adds to it, so a later run starts from what earlier runs measured.
_Also called_: playbook, operating procedure.
_Avoid_: Notes

**Field report**:
A lesson from one run that would make the skill faster for every user, sent as an issue to the skill's repository after the user reads it and says yes. It carries nothing about the user's project. A large, measured win goes in it too, for the leaderboard of wins.
_Also called_: feature request, success story.
