# Optimization

The branch of [rstack-compute](SKILL.md) for a question that asks for many designs to be evaluated, or for the best value of a named quantity.

## Compute the performance, and leave the choice to the design loop

The compute orchestrator computes and the design loop chooses. A well-posed question looks like this: "Here are 16 designs. Run these 32 checks on each, and report a table." The answer is that table, 16 rows by 32 columns, each quantity in its own units.

- **No composite scores.** Never fold different quantities into one number with invented weights. Report each one.
- **No rankings.** Do not sort the designs by a rule of your own. The design loop sorts the table.
- **Optimize only a quantity the design loop named,** in real units, against constraints it stated. With several quantities, find the trade-off curve, never a weighted sum.

When a question arrives as a weighted score, compute it as asked, and report the underlying quantities beside it, so the design loop can see what the score hides.

## Pose the problem before you compute it

Work as a senior engineer would, and spend the first minutes on the problem, not the computer. Answer these before launching anything:

1. **What are the variables,** and what values can each really take? A continuous range, a catalog of parts, or a short list of choices?
2. **Which constraints are hard?** Each one removes candidates before any are scored.
3. **What does one evaluation cost,** and how many would the plain approach need? Do the arithmetic. A million evaluations at a second each is twelve days on one core.
4. **What structure can be used?** Parts that do not depend on each other, a smooth or monotone response, a quantity that only grows with a variable, a cheap model of the same physics.
5. **What should the answer roughly be?** Estimate it by hand, from physics or from a known design, so a wrong result stands out when it arrives.

The method follows from the answers. A catalog is enumerated, a smooth problem gets a gradient method, and an expensive one gets a few well-chosen evaluations. Throwing a generic search at a problem nobody has posed is the beginner's way, and it usually takes the longest.

## Enumerate before you search

A finite set of choices is cheaper to enumerate than to search. One study searched freely for two hours. Posed instead as every combination of a known catalog, with a search only where no catalog existed, it took fifteen minutes.

- **Enumerate the catalog.** When the parameters take values from a known list, such as parts from a catalog or options already flown, score every combination in parallel. Search only the parts that have no catalog.
- **Prune with hard constraints first.** Turn every firm requirement into a rule that removes candidates before they are scored, and not into a weight a search can trade away.
- **Build combinations from shared pieces.** Profile one evaluation. When each option contributes a part that does not depend on the others, compute each part once, cache it, and assemble every combination from the cached parts. Pin the fast assembly to the slow original with a regression test.
- **Keep every score.** Save the scores of every combination, so a new tie-break or a new view of the results costs a sort and not a rerun.

Use a search only when the space is continuous or too large to list.

## Never write the optimizer

When a search is needed, the optimizer is an established package like any other. A hand-written search is slower, stops in the wrong place, and is harder to trust. Choose by what one evaluation costs and what the design looks like:

| The design | Use |
|---|---|
| Cheap evaluations, seconds or less, any number of parameters | CMA-ES (`cma`), differential evolution (`scipy.optimize.differential_evolution` with `workers=-1`), or particle swarm (Nevergrad's `PSO`) |
| Expensive evaluations, minutes or more, under about twenty parameters | Bayesian optimization that proposes a batch at a time: Ax with BoTorch, or Optuna |
| Smooth, with gradients the code can give | `scipy.optimize.minimize` with L-BFGS-B or SLSQP, or OpenMDAO for a coupled engineering model |
| More than one quantity to trade | `pymoo`, with NSGA-II or NSGA-III, which returns the whole trade-off curve, the Pareto front |
| Whole numbers or choices among options | Optuna or Nevergrad |

When the problem does not fit one row, Nevergrad offers most of these behind one interface, and its `NGOpt` picks one for you.

## Fill every worker

- **Ask for a batch.** Use the optimizer's ask-and-tell interface, or its batch mode, and ask for as many points as there are workers. A population-based method needs a population at least as large as the parallelism.
- **Do not wait for the slowest.** When evaluation times vary, tell the optimizer each result as it lands and ask for the next point.
- **Run independent searches side by side,** such as one per design, sharing the workers.
- **Cache every evaluation** under its cache key, and save each optimizer's state every few minutes, so a restarted search costs nothing for what was already computed.

## Converge sooner

- **Start from what is known:** the best points from earlier runs, which the runbook records.
- **Screen cheaply, then confirm.** When a cheaper model of the same physics exists, search with it, and evaluate the finalists at full fidelity. Every number reported is from the full model. Where the cheap model ignores a cost, such as a tolerance or a stability error, set a limit, or the search runs to designs only the cheap model likes.
- **Guard the objective.** A NaN or an infinity must count as the worst value, or it can win.
- **Scale the parameters** so each one moves over a similar range.
- **Stop on a count** of evaluations, or when the best value stops improving, and never on a clock. Fix the random seed.

Before a run longer than about an hour, confirm with the asker any setting whose change would throw the run away, such as a weight or a fixed choice. That is part of the scope, and settling it first saves whole reruns.

Report how each search improved batch by batch, so the design loop can see it settled.
