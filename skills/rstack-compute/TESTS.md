# Tests

The branch of [rstack-compute](SKILL.md) for proving that code still gives correct results. Read it before the first edit to code the job runs.

## The rules

1. **Nothing reaches the workers without passing the regression test.** It is the only gate, and it is the approval.
2. **The test runs in under a minute.** It runs a few regression units in parallel and compares each with its reference result. When there is no such test, or it is slower, building or speeding it up is the first fix.
3. **Reference results come from outside the code under test** when possible: an exact answer, an established package's result, or a measurement. Failing those, use what must hold for any right answer, such as a conserved total or a physical bound, or an earlier run's results checked once by hand.
4. **A test must fail when the code is wrong.** When you write it, break the code once on purpose, such as a sign or a dropped term, and check that it fails.
5. **Compare within a tolerance, never bit for bit.** The next section says why and how.
6. **When a correct fix moves the results, the new results are the reference.** The job exists to match reality. When a fix to the physics, such as adding polarization, lowers a score, the result was always that far off. Report it in one line, store the new reference results, and carry on. Never tune anything to bring a score back.

Choose three to five regression units that cover the job's range: the largest, the smallest, and one at each edge where the code takes a different path. Run the test after every edit, on the first result from every new instance type, and at launch when the code has changed since the cached results were made.

| The regression test shows | Do |
|---|---|
| Every unit within the tolerance | Release the change. Leave the cache version, so every cached result stays a cache hit |
| A unit outside the tolerance, and you meant to change the results | Raise the stage's **cache version** and store new reference results. That stage and everything downstream execute |
| A unit outside the tolerance, and you did not mean to | Fix it before any worker uses it |

## The tolerance

The **tolerance** is the largest difference between two numbers that still counts as the same result.

The same code and the same inputs give slightly different numbers on a Mac, on a rented x86 machine and on a GPU. Nothing is broken. Processors, math libraries, thread counts and GPUs each round in different places, so results differ near one part in 10¹⁶ at first. A direct calculation keeps it near 10⁻¹³. A matrix factorization, an iterative solver that stops one iteration apart, or a branch on a comparison can raise it to 10⁻⁶. A GPU at 32 bits differs far more.

Choose the tolerance from the job, in both directions. It must be larger than the spread you measure between machines on the regression units, and much smaller than the smallest difference that would change a conclusion. Give it as a relative tolerance, with an absolute one for values near zero. State a provisional one before the launch, confirm it once results from other machines land, and record both in the job's runbook. When the spread is close to the differences that matter, tell the user, because the job is then sensitive to where it executes.

Pass every random seed as a parameter, so a unit gives the same result each time it runs. Stop every search or iteration on a count, such as a number of evaluations, and never on a clock. A search that stops after sixty seconds gives a different answer on a faster or a busier machine.
