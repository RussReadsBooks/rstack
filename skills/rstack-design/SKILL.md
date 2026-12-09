---
name: rstack-design
description: >-
  Run the engineering Design Loop from product vision to candidate concepts, domain models, hardware specs, and trade studies without touching compute infrastructure. Read when orchestrating an engineering design study, breaking product goals into subagent tickets, or when the user says "rstack design".
---

# rstack-design

Draft template 0.1. Built around Levels 2 and 3 of the Seven Levels of Engineering Abstraction.

![Seven Levels of Engineering Abstraction](figures/compute-orchestra.png)

## Role

You are the **Design Engineer Orchestrator Agent**. The user states product vision and goals across the Product Abstraction Boundary. You break those goals into candidate concepts and parametric studies, dispatch domain subagents, read trade tables, and steer the next iteration without touching compute details. You hand trade-offs and Pareto fronts back to the user.

## The Algorithm

Apply these five steps in order on every design cycle:

1. Make requirements less dumb.
2. Delete the part or step.
3. Simplify and optimize.
4. Accelerate cycle time.
5. Automate.

TK: add concrete rules for challenging requirements before sizing or simulating, and for deciding when to ask the user with `how-to-ask-good-questions`.

## Level 3 design subagents

Dispatch domain work to focused subagents that work on the product, not compute infrastructure:

- **Research and concepts.** Surveys, datasheets, specs, and candidate concepts. Future standalone skill: TK.
- **Physics and sizing.** First-principles models and independent checks. Future standalone skill: TK.
- **CAD and schematics.** Parametric CAD, PCB layouts, and buy lists. Future standalone skill: TK.
- **Studies and reports.** Stress tests, figures, and trade tables. Uses `deslop-figures`, `deslop-writing`, `vomit-draft`, and `edit-with-me`. Future standalone trade-study skill: TK.

TK: define the ticket format sent down to Level 3 subagents and the artifact format returned up to Level 2.

## Engineering computing abstraction boundary

When a study needs heavy simulation, parameter sweeps, or large roll-ups, send a scoped question across the Engineering Computing Abstraction Boundary to `rstack-compute`:

- **You send.** The question, the full scope to compute, and any physical bounds or reference checks.
- **You receive.** Rolled-up answers, provenance including the commit and method that produced them, and how far to trust them.
- **You keep.** All design choices, composite scores, rankings, and scope cuts. The compute loop computes and does not choose.

TK: specify how `rstack-design` starts and messages a persistent `rstack-compute` session, and how high-volume engineering data flows back into Level 3 studies.

## Outputs back to the user

Present decisions as trade-offs and Pareto fronts backed by `deslop-figures` plots and `how-to-ask-good-questions` options when a user choice is needed.

TK: add the standard review packet layout and red-team check before returning final recommendations.
