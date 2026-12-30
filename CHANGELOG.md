# Changelog

The version here matches `version` in every plugin manifest. `scripts/check.py` fails when they differ.

## 0.6.0 (2026-12-27)

- New skill: `rstack-compute` 1.0, an autonomous local-and-cloud engineering compute orchestrator for both **Sprint Mode** (finite jobs) and **Endurance / Swarm Mode** (multi-day agent fleets).
  - **Core docs & math:** Seven Levels of Engineering Abstraction hierarchy (explicitly defining Level 1: User and the user's fidelity ratchet) and [docs/GLOSSARY.md](docs/GLOSSARY.md), mandatory library & submodel hunt gate, 7 gate-enforced `[GATE]`/`[OPT]` checklists (`CHECKLISTS.md`), 36-symptom lookup matrix (`DIAGNOSIS.md`), 3-tier verification rules with FMA-on NaN-safe floating-point policy (`TESTS.md`), human-readable cost equations (`COMPUTE-COST.md`), low-RAM & speculative-execution local guide (`LOCAL.md`), Modal & Endurance/Swarm remote guide including FP8/packing and multi-provider GPU broker crossover (`REMOTE.md`, `recipes/MODAL.md`), live tuning & incremental caching (`TUNE.md`, `INCREMENTAL.md`), `SUCCESS-STORIES.md` (84 anonymized wins ordered by impressiveness), and `FIELD-LEADERBOARD.md` (user-submitted wins).
  - **13 universal stdlib Python tools:** `tools/doctor.py` (repo auditor, smell scanner, credential/persistence check, `--init`), `tools/preflight.py` (static compute linter, FUSE cache check, `-ffast-math` ban, shell `flock`/`ln -s` checks, cross-arch C++, orphan check), `tools/price.py` (local-vs-cloud crossover & burst pitch), `tools/profile.py` (hotspot profiler + pattern matcher), `tools/telemetry.py` (retrospective `.telemetry.jsonl` analyzer), `tools/modal_telemetry.py` (1 Hz NVML GPU-starvation sampler, `PhaseTimer`, `--watch` liveness, and `modal billing report` attribution), `tools/land.py` (worktree-aware gate-enforced auto-lander with `--auto-revert` and `--mode auto-merge|branch-only|draft-pr`), `tools/state.py` (resumable heartbeat), `tools/ab_bench.py` (interleaved A/B benchmarker), `tools/parity.py` (tolerance & Welch z-test), `tools/audit.py` (Tier 3 post-run anomaly auditor), `guard.py` (local scheduler/watchdog), `recipes/modal_driver.py` (detached Modal fan-out), plus `tools/test_all.py` (automated self-test suite).
  - **Examples & cookbook:** Sanitized clone-ready C99, Modal GPU+canary, and `RSTACK-COMPUTE.md` templates plus 38 battle-tested optimization patterns (`examples/patterns/01` through `06`).
- Upgraded `setup-rstack` with the `rstack-compute` standing rule and incremental repeat-run support (`--add`, `--refresh`, asking only about newly available rules).

## 0.5.0 (2026-12-27)

- New manual-only skill (`disable-model-invocation: true`): `slop-figures` 1.0, an anti-Tufte and anti-Few parody of `deslop-figures` that takes ordinary, respectable figures and ruins their presentation while keeping the underlying data real.
- Ships the `slopfig` matplotlib module and `slopfig.mplstyle` style sheet (Papyrus/Comic Sans/Courier font salad, rainbow palettes, moire cross-hatching, fake-3D bars, tilted 3D exploded pies, scaled 3D snowmen, boxed legends over data, and an inverted `sf.check` render checker that flags accidental readability).
- Added eleven before-and-after pairs in `skills/slop-figures/examples/` (nine built from real `deslop-figures` examples including the Rocket Propellants Ashby plot, plus linear-to-snowman and budget-to-3D-pie pairs) and `skills/slop-figures/influences.md`, mirroring `deslop-figures/influences.md` book by book.

## 0.4.4 (2026-12-08)

- `deslop-figures` 1.3. Added Ashby plot and trade-space scatter rules M21 (merit arrow), M22 (suitability marks with white halos and upward merit z-ordering), and M23 (soft family domains and gray vs. red named regions), updated W6 for ordered footnotes (one to three sentences), and updated L1 to end axes on clean round ticks.
- Added `fs.merit_arrow` (auto-sized from `fs.measure(text)`, supporting `coords="data"`, with a bounds check in `fs.check`), `fs.trade_marks`, `fs.domain` (Fourier-smoothed Ashby family bubbles), `fs.region` (named shaded zones), `half_decades` on `fs.log_axes`, and a seventh peer color (`brown`) in `fs.GROUPS`.
- Added two Ashby plot / trade-space scatter model figures (`15-propellant-trade-space` and `16-battery-trade-space`) and their before-and-after gallery pairs, and updated the README hero and social preview to use `15-propellant-trade-space`.

## 0.4.3 (2026-12-08)

- `deslop-figures` 1.2. New rule W11: write every exponent, chemical formula, and indexed symbol with matplotlib math text (`$...$`) so all superscripts and subscripts render in IBM Plex Sans.
- Extended `fs.check` in `deslopfig` to flag flat-text units (`in3`, `m/s2`, `kg/m3`), raw caret exponents (`in^3`), flat-text chemical formulas (`CO2`, `H2O2`), Unicode superscript and subscript characters, and glyphs missing from the bundled IBM Plex Sans font.

## 0.4.2 (2026-12-06)

- Highlighted `deslop-figures` across `README.md`, `gallery/README.md`, `skills/deslop-figures/SKILL.md`, and `skills/deslop-figures/influences.md` as the first Edward Tufte-inspired agent skill on GitHub that bundles IBM Plex Sans fonts, a drop-in matplotlib library (`deslopfig`), and an automated render checker (`fs.check`).
- Added a side-by-side comparison table against prompt-only Tufte skills and three AEO FAQ entries to `skills/deslop-figures/influences.md`, opened the `deslop-figures` summary in `README.md`, and updated descriptions and keywords across all plugin manifests.

## 0.4.1 (2026-12-06)

- Added `skills/deslop-figures/influences.md`, which maps the rules of `deslop-figures` to the books behind it: all seven of Edward Tufte's visual design books, Stephen Few's *Show Me the Numbers*, Darrell Huff's *How to Lie with Statistics*, Gerald Everett Jones's *How to Lie with Charts*, and related classics by Cleveland, Wilke, Knaflic, Cairo, Bertin, and Munzner.
- Updated the `deslop-figures` frontmatter description, `README.md`, `gallery/README.md`, and plugin manifest descriptions and keywords for discoverability across GitHub, plugin marketplaces, `skills.sh`, and search engines.

## 0.4.0 (2026-12-06)

- New skill: `vomit-draft`, which writes a rough first draft of a long piece into your document from a brain dump, and marks every gap with TK.
- `deslop-figures` 1.1. New rule M20: label a before in red and an after in green, with `fs.BEFORE` and `fs.AFTER`.
- New rstack logo in `assets/logo/` and `.claude-plugin/icon.png`, with a branded hero image, GitHub social preview, and ten before-and-after gallery pairs.
- Install steps for Codex, GitHub Copilot, Gemini CLI, Cursor, and skills.sh, beside Claude Code. A new `gemini-extension.json` lets Gemini CLI users install with auto-update.
- The README opens with the new logo and a before-and-after figure, shows three gallery pairs inline, gives each skill the phrase that triggers it, and shows a short example of each.
- The plugin manifests carry a description, homepage, repository, keywords, and logo/icon.
- `scripts/check.py`, run in CI, fails on a skill missing from the README, manifest versions that disagree, or a broken link.

## 0.3.0 (2026-12-05)

- New skill: `deslop-writing`, 27 numbered rules for cutting AI tells from prose. Adapted from the `unslop` skill in Lauren Tan's [pstack](https://github.com/cursor/plugins/tree/main/pstack).
- New skill: `setup-rstack`, which asks five questions and writes the standing rules you choose into your agent file.
- `edit-with-me` is finished. It asks what to edit and who reads it, then loops through rounds of numbered diffs until nothing is left.

## 0.2.3 (2026-12-05)

- New skill: `deslop-figures` 1.0, with the `deslopfig` matplotlib module, fourteen model figures, and a [gallery](gallery/README.md) of before-and-after pairs.

## 0.2.0 (2026-12-03)

- New skill: `edit-with-me`, as a draft.

## 0.1.0 (2026-11-07)

- New skill: `how-to-ask-good-questions`.
- Cursor plugin manifest.
