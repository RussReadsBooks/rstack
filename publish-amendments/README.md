# Amendments to reapply when rstack-compute publishes

The rstack-compute skill is being built on this branch while phase 1 of the setup rewrite publishes from main without it. These files are the setup skill as it stood with rstack-compute wired in, saved on 2026-12-05.

- `SKILL.md`: the setup skill with question 6.
- `install.py`: the installer with the `rstack-compute` rule and its `--cloud` and `--hourly` options.
- `rstack-compute.md`: the rule file, which belongs at `skills/setup-rstack/rules/rstack-compute.md`.
- `readme-row.md`: the README table row for the skill.

To publish: pull the latest main, add question 6 and the two installer options to the setup skill as published, add the rule file and the README row, and bump the plugin version. Use these files as the reference for what to add, not as replacements, because the setup skill has changed since they were saved. Then delete this folder.
