# Retrospective

The third phase of [rstack-compute](SKILL.md). The user will submit this job again, with new inputs or a changed model. Find where this run's wall-clock time went, remove the largest parallel overhead, and write down what the next run should start from.

Run it whenever no question is waiting, with subagents. When a question arrives, it comes first, and the retrospective picks up again once the question is answered. Scale it to the run:

- **Under about ten minutes of computing:** skip it, and add one line to the job's runbook with the wall-clock time.
- **Under about an hour:** measure the run, remove the largest parallel overhead, and write the runbooks. Skip the checklist.
- **Longer:** all of it, the checklist included.

## 1. Measure the run

```
one-worker time     = the computing seconds of every task, added up from the telemetry
speedup             = one-worker time ÷ wall-clock time
parallel efficiency = speedup ÷ parallelism
```

Use the highest parallelism the run reached. Count the wall-clock time from the user's request to the answer, because that is the wait they had.

Then price the run as it happened: its wall-clock time, its spend and its total cost, beside the plan's. Name the bottleneck the run met, and say whether it was the one the plan named. Add the total cost to the job's runbook, where it should fall from run to run.

Then read [CHECKLIST.md](CHECKLIST.md) and answer its questions from the telemetry. It walks the run from the request to the answer, and nothing on it may be skipped.

The answers sort into the parts of the **parallel overhead**. Give each part its seconds:

| Parallel overhead | How to see it | Usual fix |
|---|---|---|
| Planning | The time from the request to the first task executing | Put the whole launch in one command, and record it in the job's runbook |
| Waiting on the user | A sign-in, a fingerprint, an approval or an answer that the run waited for | Ask for all of them in one message in the first minute, or have the rule approve them in advance |
| Staging | The environment build and the data transfer, where they were on the critical path | Keep the environment built and the data in the account's storage between runs. Move data provider to provider, never through this machine. Use the stream count the burst test found fastest |
| Startup time | The time from requesting a worker to its first task, times the number of workers started | A prebuilt image, workers kept warm, or an install step that every worker repeats for nothing |
| Ramp-up | The worker time missing while the parallelism climbed at the launch rate, and any worker that arrived after the work queue was empty | Ask for the useful parallelism and no more, start launching earlier, or add an instance type whose launch rate adds to this one |
| Serial fraction | The fan-out and the roll-up, and anything else that ran on one core | Run it in parallel on the driver, or move it into the tasks |
| Per-task overhead | The loading and writing seconds in the telemetry | Raise the chunk size, or load once per worker |
| Low utilization | The heartbeat showed workers that were not computing | The causes in the Tune phase of the skill |
| Stragglers | The last task finished long after the median one | Lower the chunk size, or split the slow units |
| Retries | Tasks that took more than one attempt, and anything that waited on them | Fix the cause, and check that the roll-up needs no task in particular |
| A slow first guess | Tasks that ran on an instance type, a chunk size or a version that the run later replaced | Record the winner in the runbooks, so the next run launches on it |
| Below the account limit | The account allowed more hardware than the run used | Ask the provider to raise the account limit, or use a region or a pool with room |

Then answer one question in the report: was the run limited by the launch rate, and did the plan account for it? Compare the launch rate the plan assumed with the one the telemetry shows, and the parallelism it asked for with the useful parallelism.

Then measure the **over-invalidation**: count the units that were recomputed and came out within the tolerance of the result already cached. For each, find what entered the cache key and should not have, and take it out.

Done when the named parts cover most of the gap between the one-worker time divided by the parallelism and the wall-clock time, and the over-invalidation is counted.

## 2. Optimize now, largest parallel overhead first

The user has their answer and is not waiting, so start on the next run now, with a bias for action. Do not ask whether to. An optimization that passes the regression test is the new baseline. Work down the list from step 1, largest first:

1. Make the optimization.
2. Run the regression test on it. Every regression unit must come out within the tolerance.
3. Run a benchmark again and record the new numbers.

An optimization is worth making when the time it saves, over the runs you expect, is worth more than the time it takes to make. Stop when nothing left passes that test, or what is left needs a cut to the scope, which is the user's. Write those in the job's runbook with the seconds each would save. In the report, list what you made, and let the user name anything to undo.

Done when every optimization you made has passed the regression test, and the rest are in the runbook with their sizes.

## 3. Benchmark what is still a guess

A number you assumed is a guess until a benchmark has measured it. When the job is large and one of these is still a guess, spend a few minutes of spare compute on it now, with a handful of tasks:

- the highest parallelism this machine holds before the throughput stops rising,
- the chunk size, at half and at double,
- the roll-up on a set with one result missing,
- an instance type the run did not reach,
- the job on a GPU, when it ran on CPUs, or on CPUs, when it ran on a GPU,
- an established package, when the core math was written for the job.

Keep what was faster. Done when each guess you tested has a measured number in a runbook.

## 4. Write the runbooks

Write numbers a later session can act on, each with its date. Replace a stale number where it stands. The log of runs is the one part that grows, by one line a run.

**The job's runbook**, `RSTACK-COMPUTE.md` in the project root, committed with the code:

```markdown
# rstack-compute runbook

## Launch
The one command that executes the job again, and the one that rolls it up.

## Current numbers (as of DATE)
- Unit: what one unit is, and how many there are.
- Task: the chunk size, the seconds per task, the per-task overhead, the peak memory.
- Best plan so far: where it executed, the instance type, the parallelism, the wall-clock time, the spend, the total cost, the parallel efficiency, and the bottleneck.
- Serial fraction: what it is, and its seconds.
- Driver: where it runs, and why.
- Cache: where it lives, what each stage's cache key takes in, and each stage's cache version.
- Regression test: the regression units, the tolerance, and the spread measured between machines.

## Known parallel overhead, largest first
- The part, its seconds, and the optimization tried or still to try.

## Runs
- DATE: units, cache hits, where, parallelism, wall-clock time, spend, total cost, parallel efficiency, bottleneck, and what changed since the run before.
```

**The accounts' runbook**, `~/.config/rstack/accounts.md`, for what is true in every project:

```markdown
# rstack-compute runbook for the user's accounts

## Accounts (as of DATE)
- The account, how to sign in and when the credential expires, each account limit by region and pool and what it counts, how long the last raise took, and anything that surprised you.
- The launch recipe: the commands that build the environment, stage the data and start the workers on this account.
- The network: the measured upload and download throughput from each place the user works, the stream count that was fastest, and the region of each data source.

## Benchmarks
| Date | Kind of work | Instance type | Startup time | Launch rate | Throughput | Price per hour | Throughput per dollar |

## For the rstack-compute skill
- A lesson that would change the skill for every project.
```

Leave this machine's cores and memory out of the runbooks. `guard.py plan` reads them fresh, and what matters is what is free at launch.

Anything you wrote under "For the rstack-compute skill" may help every user of the skill. Read [FIELD-REPORT.md](FIELD-REPORT.md) and follow it.

Done when both runbooks hold this run's numbers and the next session could launch the job from them without planning again.
