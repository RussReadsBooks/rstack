---
name: rstack-compute field report & Field Leaderboard
about: Submit a sanitized speedup for the Field Leaderboard, a sanitized RSTACK-COMPUTE.md runbook, or a new optimization pattern / provider trap to make rstack-compute faster for everyone
title: "rstack-compute: "
labels: rstack-compute, field-report
---

<!-- Written by a user or by an agent after a rstack-compute retrospective (sent by an agent only after the user read it and said yes).
     Hold no project names, paths, proprietary data, results, account or resource IDs, hostnames, emails, or credentials. -->

**Skill version:** 1.0

**Credit for the Field Leaderboard (optional):** your GitHub handle (e.g. `@your-handle`) or `anonymous`

**Field Leaderboard win (measured before -> after):**
- **Kind of work (generic):** e.g., legacy Fortran finite-element solver, 3D Monte Carlo ray tracer, PyTorch RL wave
- **Before (measured):** how it ran and its wall-clock time (e.g., 1 core, 4.2 hours)
- **After (measured):** how it runs now and its wall-clock time (e.g., 1 GPU, 14 seconds)
- **Measured speedup & spend:** e.g., `1,080x`, `$0.00` local (or `$1.40` Modal)
- **What `rstack-compute` did:** 1 to 2 sentences on the key optimization or catch

**Where it ran:** local hardware class and/or cloud provider, instance/GPU types

**New lesson, trap, or pattern for the skill (optional):**
- What cost wall-clock time or failed unexpectedly?
- Proposed lint rule for `tools/preflight.py`, checklist gate for `CHECKLISTS.md`, or snippet for `examples/patterns/`

**Sanitized `RSTACK-COMPUTE.md` runbook or recipe (optional):**
Paste a sanitized runbook or launch recipe with placeholders (`<bucket>`, `<region>`, `<app>`) if you want it promoted or added to `examples/`.
