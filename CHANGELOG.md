# Changelog

The version here matches `version` in every plugin manifest. `scripts/check.py` fails when they differ.

## 0.5.0 (2026-12-21)

- New skill: `rstack-compute` 1.0, an autonomous local and cloud compute orchestrator distilled from ~25 real-world engineering runs. Includes the Seven Levels of Engineering Abstraction hierarchy and [docs/GLOSSARY.md](docs/GLOSSARY.md), stage-by-stage checklists (`CHECKLISTS.md`), three-tier verification gates (`TESTS.md`), fine-tooth-comb local optimization (`LOCAL.md`), detached Modal/AWS cloud orchestration with speculative canary gating (`REMOTE.md`, `recipes/MODAL.md`, `recipes/modal_driver.py`), universal stdlib tools (`guard.py`, `tools/state.py`, `tools/ab_bench.py`, `tools/parity.py`), and anonymous clone-ready starter templates (`examples/`).
- Added the `rstack-compute` standing rule to `setup-rstack` so design threads automatically start and restart an isolated background compute orchestrator and print only one-line status updates.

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
