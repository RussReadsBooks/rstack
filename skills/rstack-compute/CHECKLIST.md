# Retrospective checklist

Step 1 of [RETROSPECTIVE.md](RETROSPECTIVE.md) sends you here, for a run of more than about an hour of computing. Answer every question from the telemetry and the timeline of the run, and write a number beside each answer: seconds lost, or a count. A question you cannot answer from the telemetry is a finding too, because the next run should record what was missing.

Build the timeline first. Put every event on one clock, from the user's request to the answer in their hands: the request, each thing you launched, the first task computing, the first result, each rolling update, the last result, the roll-up, the answer. The **critical path** is the chain of events that set the wall-clock time. Only a saving on the critical path shortens the next run, so mark it before you go on.

## The plan

1. What did the scope cost in the end, as wall-clock time, spend and total cost, against the plan's lines?
2. What was the bottleneck, and was it the one the plan named?

## Before the first task computed

3. How long was it from the request to the first task computing, and what was on the critical path in that time?
4. How long did you spend reading, planning, and writing code before anything was launched? Could the job have launched from a runbook in one command?
5. Did anything wait on the user: a sign-in, a fingerprint, an approval, an answer to a question? Could it have been settled before the run?
6. Did the software environment have to be built or downloaded? How long did it take, and was it already built from an earlier run?
7. Did input data have to be moved to where the workers were? How long did it take, and could the data have been there already?
8. Did the job and its smoke test launch at the same moment, or did one wait for the other?
9. Were things launched one after another that could have been launched together?
10. Did a credential, a token or a session expire during the run, or come close?

## The network

11. How many bytes moved, between which places, and at what measured throughput? Was any of it on the critical path?
12. Did the plan's staging time come from a burst test, and how far off was it?
13. Did any large transfer pass through this machine that could have gone straight to the account's storage?
14. Were the data, the storage and the workers in one region? Was there an egress fee?
15. Did a transfer fail or stop moving, and did it resume or start over?
16. Were workers network-bound at any point: loading longer than computing, or a request rate limit?

## The fan-out

17. How long did the fan-out take, and did it run in parallel across the driver's cores?
18. How many units were cache hits? Should any cache miss have been a hit?
19. How fast were tasks dispatched to the work queue, and did a limit on submissions slow it?
20. Were bad units found before any worker was rented, or after?

## Launching workers

21. What launch rate did the plan assume, and what did the telemetry show? How much did it vary from second to second?
22. Did the provider refuse or rate-limit any launch? Was every refusal caught and tried again?
23. How long was the ramp-up time, and how much worker time was missing during it?
24. Did any worker arrive after the work queue was empty?
25. Was the parallelism below the account limit, and why? Would a raised limit, a second instance type or another region have added workers?
26. What was the startup time, and what was its spread between the fastest and the slowest worker? What made up the slow ones?
27. Did workers repeat work at startup that could have been done once, such as an install, a download, a compile or a model load?
28. Were workers left over from an earlier run that could have been kept warm and reused?

## While tasks computed

29. What was the utilization, and when was it below nine-tenths? What were the idle workers waiting on?
30. What share of each task's time was per-task overhead, and was the chunk size right for it?
31. How wide was the spread of task times? What made the slowest tenth slow: the unit, the machine, or a shared resource?
32. Which instance type had the most throughput, and the most throughput per dollar? How long did the run spend on a worse one before the rolling update?
33. Did every worker share something that limited them all, such as one disk, one database, one download source or one rate-limited service?
34. Did memory climb during the run, and was any worker stopped at its memory limit or by the watchdog?
35. Was the core math an established package, or written for this job? Search for a package built for it, and estimate the speedup.
36. Did the job run on a GPU? If it ran on CPUs, what would porting it take, and what would it save? If it ran on a GPU, was a CPU instance type faster per unit of the account limit?
37. On this machine, did every allocated core compute? Was any step single-threaded that could have used every core or the GPU?
38. Is the handler itself as fast as it can be? Profile one task. Look for a loop that could be vectorized, a library call that could run on a GPU, a compile step paid on every task, and precision higher than the answer needs.

## Failures and the tail

39. How many tasks needed a retry, and what was the cause of each kind?
40. How long was each hang or failure in place before it was detected, and how was it detected?
41. Was every unit accounted for at the end, as a result or a recorded failure? Was any task orphaned?
42. How long did the last tenth of the tasks take, compared with the first nine-tenths? Did idle workers take backup attempts of the tasks still in flight?
43. Did one failed task, or one slow one, hold up anything other than itself?

## The roll-up and the answer

44. How long did the roll-up take, and did it run in parallel? Did it read every result again each time, or only the new ones?
45. When did the first partial answer reach the user, and was it useful to them?
46. Was the answer already settled before the last tasks finished? Could the run have stopped early?
47. Did results have to be moved before the roll-up could read them? Could the roll-up have run beside them?
48. How long was it from the last result to the answer in the user's hands?

49. Was a job stopped and launched again where a correction could have run beside it? Are any roll-up variants or correction queues still in the code?

## Money, cleanup and the cache

50. What was the spend against the estimate and against the budget? Would more spend have bought a shorter wall-clock time?
51. Was anything left running after the run, and how long before teardown found it?
52. How much over-invalidation was there: units recomputed that came out within the tolerance of the cached result?
53. Did the regression test run after every code edit and on every new instance type, and did it catch anything?
54. What was the spread between results from different machines, and is the tolerance still set correctly against it?

## The next run

55. What is the largest saving on the critical path, in seconds, and what change gets it?
56. Which of those changes can be made and regression-tested now, before the user asks again?
57. What would the next run need ready in advance: an environment built, data in place, an account limit raised, workers kept warm, a credential renewed?
58. What did the telemetry fail to record that this checklist asked for?
59. What did you learn about this account or this instance type that belongs in the accounts' runbook?
60. What would make the skill itself faster for every project? Write it under "For the rstack-compute skill".
61. How many times sooner did the job finish than the user's old way, measured both ways? A large win goes in the field report, for the rstack leaderboard.
62. Did any step wait on an approval prompt? What setting or rule would remove it?
63. How long did the regression test take, and was it ever the bottleneck? Did it fail on a deliberate mistake?
64. How many tickets did the bottleneck loop close, and what did each save? Did any release need rolling back?

Done when every question has an answer with a number, or a note that the telemetry could not answer it, and the critical path is marked on the timeline.
