# Changelog

The version here matches `version` in every plugin manifest. `scripts/check.py` fails when they differ.

## 0.5.0 (2026-12-06)

- New manual-only skill (`disable-model-invocation: true`): `slop-figures` 1.0, an anti-Tufte and anti-Few parody of `deslop-figures` that takes ordinary, respectable figures and ruins their presentation while keeping the underlying data real.
- Ships the `slopfig` matplotlib module and `slopfig.mplstyle` style sheet (Papyrus/Comic Sans/Courier font salad, rainbow palettes, moire cross-hatching, fake-3D bars, tilted 3D exploded pies, scaled 3D snowmen, boxed legends over data, and an inverted `sf.check` render checker that flags accidental readability).
- Added ten before-and-after pairs in `skills/slop-figures/examples/` (eight built from real `deslop-figures` examples plus linear-to-snowman and budget-to-3D-pie pairs) and `skills/slop-figures/influences.md`, mirroring `deslop-figures/influences.md` book by book.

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
