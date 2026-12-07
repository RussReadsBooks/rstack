# Tune

The second phase of [rstack-compute](SKILL.md). Read it as soon as the launch is waiting on anything, and no later than the first task computing. Everything here happens while the job runs, and most of it in parallel.

## 1. Build the rest while the job computes

Start these at once. Hand them to subagents when you have them, because they do not depend on each other.

- **The roll-up.** It runs beside the results, on a rented machine when the results are there, so nothing large has to move. It builds the answer from whatever results exist and lists the units still missing. It folds in only the results that are new since it last ran. It hands back what the user asked for, such as a table and plots, and those are small.
- **The watcher.** Step 2.
- **The next stage.** When the job has more than one stage, dispatch each unit's next stage as soon as its result from the stage before lands. Waiting for a whole stage to finish adds its tail to the wall-clock time. Snakemake, Nextflow and Dask do this for you.
- **The cache and the regression test.** [INCREMENTAL.md](INCREMENTAL.md).
- **A profile of the handler.** Profile one task. When one function holds more than half the time, make it faster. In order: replace it with an established package, move it to a GPU at the precision it needs, vectorize it, or compile it. When loading takes a large share, read the next unit's input on a second thread while the current one computes. A handler three times faster is a run three times shorter, and no parallelism matches that. Release it as step 6 says.
- **The job's runbook.** Write the launch command into `RSTACK-COMPUTE.md` now, while you know it.

Done when the roll-up has produced a partial answer and the watcher is running.

## 2. Watch by events

Start a watcher beside the driver. Run every worker with its output unbuffered, such as `PYTHONUNBUFFERED=1`, or progress stays hidden until the end. The watcher wakes you the moment any of these happens:

- a task fails, or a launch is refused;
- the throughput falls by a third;
- no result has landed for five times the median task time;
- the spend passes 1.6 times the estimate;
- the driver stops, a credential nears its expiry, or the disk runs low.

Between events, look every two minutes for the first ten minutes, then every twentieth of the expected run, and at least every ten minutes. A look is the roll-up's partial answer and the telemetry. Wait for the next look with a background command that ends at the next event or the end of the interval, and not with a loop of sleeps.

Keep the run's state in a file beside the job's runbook: the plan, the counts of the four states in step 3, the bottleneck, and every correction in progress. A long run outlasts what a conversation can hold, so read the file again whenever you have lost track.

The watcher also carries a **circuit breaker**. It stops the dispatch when the first ten attempts fail the same way, with the same type of error at the same line of code, or when more than a fifth of the attempts in the first minute fail. A whole fleet failing on one bad setting then costs a minute. Fix the cause and launch again. The cached results stay.

Done when a failure in any worker would reach you within a minute.

## 3. Account for every unit

Every unit is in exactly one of four states: cached, queued, in flight, or failed. Each minute, the driver counts the units in each state and checks that they add up to the scope. A unit in none of them belongs to an **orphaned task**, and the driver puts it back in the work queue.

Providers limit how fast you may launch, and they refuse a launch above the limit:

- Treat a refused launch as a retry. Wait, try again, and double the wait each time, with a random part so the retries do not arrive together.
- Launch a margin under the limit. Measure how much the launch rate varies from second to second, and stay that far below.
- Record every refusal in the telemetry.

Read the telemetry as a spread: the median, the slowest tenth and the slowest of all. A mean hides the slow workers that set the wall-clock time.

Done when the four counts add up to the scope at every look.

## 4. Roll up, and tell the user

Run the roll-up on what has landed and read the partial answer. Tell the user what it shows and how much of the scope it rests on.

When the partial answer already settles the user's question, say so plainly, and keep computing. The scope is theirs to cut.

When a result is wrong, correct it without stopping the job, as step 7 says.

## 5. Read the telemetry and the heartbeat

| They show | Cause | Do |
|---|---|---|
| Utilization under half | The work is serial somewhere: threads waiting on an interpreter lock, a tool left at one worker, or every worker waiting on one disk, one download source or one lock | Find it and fix it |
| The run holds more memory than its allocation, and the figure climbs | Workers grow as they execute, usually a cache | Bound the cache |
| Free memory falls while the run's memory holds steady | Another session's run is growing | Leave it to the watchdog |
| Per-task overhead above a tenth of a task's time | Work every task repeats for nothing, such as an install, a download or a rebuild, or a chunk size that is too small | Do the repeated work once, ahead of the tasks, or raise the chunk size |
| One instance type has more throughput than another | The first guess was not the best instance type | Step 5 of [REMOTE.md](REMOTE.md) |
| The profile shows hand-written loops doing standard math | No established package is in use | Switch to one, as step 3 of the skill says. Tell the user, and launch on it |
| The job runs on CPUs, and the profile shows array math | No GPU plan was tried | Port it, benchmark it, and move the job when it is faster. Tell the user |
| Workers are still arriving while the work queue runs low | The launch rate is lower than the plan assumed | Step 5 of [REMOTE.md](REMOTE.md) |
| Utilization is low and the heartbeat's network rate is high, or loading takes more of a task's time than computing | The job is network-bound | Step 5 of [NETWORK.md](NETWORK.md) |
| The fan-out or the roll-up takes a growing share of the time | The serial fraction is now the bottleneck | Run it in parallel across the driver's cores, or move it into the tasks |

## 6. The bottleneck loop

This is the orchestrator's main work, from the launch to the answer. At every look:

1. **Observe** the telemetry, the heartbeat and the roll-up.
2. **Orient** on the one bottleneck. Improving anything else changes nothing.
3. **Decide** one change for it. Before asking "can it be faster?", ask "can it be deleted?", because optimizing a step that should not exist is the commonest mistake.
4. **Act.** A subagent makes the change, the regression test proves it, and it is released. Then look again.

Keep the open changes as a short list in the run's state file, one line each: the bottleneck, the change, and its result once done. Use the project's issue tracker instead only when the project already works that way. When two changes run at once, give each subagent its own git worktree.

Commit each change that passes the regression test to the job's branch, `rstack-compute/<job>`, so any release can be rolled back to the commit before it. Release it as a **rolling update**: on this machine, the next task picks it up, and on rented machines, start new workers on the new version and **drain** the old ones. The telemetry records the commit that produced each result.

A change that leaves every result the same keeps each stage's cache version, so every cached result stays a cache hit. A change that alters results is a correction, and step 7 says how to make one without stopping the job.

## 7. Correct without stopping

At Los Alamos in 1944, Richard Feynman's team computed the bomb's implosion on IBM punched-card machines, a deck of cards going round the machines for weeks. When they found an error partway through, they did not stop the run. They punched a small deck of corrected cards in a different color and sent it round beside the main deck. The small deck went round faster and caught up, and the corrected results took their place. Once they had two corrections going round at the same time.

Do the same. Stopping a job throws away every task in flight and pays the ramp-up again.

- **A flaw in the roll-up never stops the job.** The results are stored as they came from the handler, and the roll-up is rerun on them. Fix the roll-up, run the regression test on it, and run it again.
- **A flaw in the handler.** Fix it, raise the stage's cache version, and release the fix as a rolling update, so every task launched from then on is correct. Put the units already computed with the flaw into a **correction queue**: small tasks, at the front of the work queue, on a share of the workers. They catch up while the job continues.
- **A flaw that can be corrected after the fact**, such as a wrong unit, a missing factor or a term that can be computed from what was stored. Write a correction step that reads each flawed result, applies the correction, and writes it under the new cache version's key. It is cheap, so run it as small tasks beside the job. Check it against a few units recomputed with the fixed handler. Until it finishes, the roll-up applies the same correction to the results it reads from the flawed version, which the telemetry names.
- **Several corrections at once** are fine. Each is keyed by the version it corrects.
- **Stop a job only** when nothing it is computing can be used or corrected.

Each correction costs some work that a restart would not have needed. It is worth it, because the job never stops. Tell the user what the flaw was and how it was corrected, in one line, and carry on.

When every result is under the current cache version, delete the correction step and the roll-up's variant. The retrospective checks they are gone.

## 8. Shorten the tail

The last tenth of a run often takes as long as the half before it. Four things shorten it:

- **Shrink the chunk size as the queue empties.** Cut each task at about the units left, divided by twice the parallelism. Stop shrinking where the per-task overhead would pass a tenth of a task's time.
- **Give idle workers backup attempts.** When the work queue is empty, every idle worker takes a **backup attempt** of a task still in flight. The first result to land is kept. The handler is idempotent, so the loser does no harm.
- **Catch stragglers early.** While the queue still has work, a task past twice the median gets a second attempt beside it.
- **Retry on another machine.** A **hang** is a task with no progress for five times the median task time. Cancel it and retry it on a different machine. Keep retrying while the error differs from attempt to attempt. Record a unit as failed only when the same error repeats, because that error is in the unit and not in the machine.

Retry failed units while the workers are still warm. A second run to fill the gaps pays the startup time and the ramp-up time again.

## 9. Keep the run alive

- **The driver outlives the laptop.** For a rented run of more than about fifteen minutes, launch the driver detached on a rented machine from the start, so a closed lid, a dropped connection or an ended session does not stop the job.
- **Credentials.** Read when each one expires, now that the plan gives the expected run. Renew any that will expire before the run ends, or move what uses it to a role of its own.
- **Disk.** Check the free space where results land against the size of the results still to come.
- **Checkpoints.** When a unit runs longer than about ten minutes, save its state to the cache every few minutes and resume from it on a retry. A spot machine's interruption notice, or a request to stop, means save now.

## 10. Deliver

When every unit has a result or a recorded failure, run the roll-up and give the user the answer at once, with the units it is missing.

Done when the user has the answer. Now read [RETROSPECTIVE.md](RETROSPECTIVE.md), whatever the hour.
