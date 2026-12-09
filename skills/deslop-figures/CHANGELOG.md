# Changelog

The version here matches `__version__` in `deslopfig/__init__.py` and the version line in SKILL.md.

## 1.3

- W6: footnotes hold one to three short sentences ordered from most important and most general to least.
- M21: on any two-metric plot (such as an Ashby plot, Ashby chart, or trade-space scatter diagram) whose better corner is not obvious, point toward it with `fs.merit_arrow` in free space, aligned to the corner diagonal or parallel to contours.
- M22: encode suitability on an Ashby plot or trade-space scatter diagram with solid dots (viable peers), pale fills with dashed rings (caveats), and crosses (ruled-out references), with thin white mark edges/halos and higher-merit points drawn on top.
- M23: enclose clustered families on an Ashby plot or trade-space scatter with soft, no-edge translucent domains (`fs.domain`), and shade named excluded or hazard zones with `fs.region` (gray for physically impossible, pale red for reachable failure).
- Added `fs.merit_arrow` (sized from `fs.measure(text)` and checked against axes bounds in `fs.check`), `fs.domain`, `fs.region`, `half_decades` on `fs.log_axes`, `"brown"` in `fs.GROUPS`, and Ashby plot model figures `15-propellant-trade-space` and `16-battery-trade-space` (plus before-and-after gallery pairs). Original source graphs came from Christopher Kalitin (`@ckalitin`) as inspiration for creating this graphic type.

## 1.2

- W11: write every exponent, chemical formula, and indexed symbol with matplotlib math text (`$...$`), never flat text and never Unicode superscript or subscript characters.
- `fs.check` now flags flat-text units and formulas, raw caret exponents, Unicode script characters, and glyphs missing from the bundled IBM Plex Sans font.

## 1.1

- M20: label a before in red and an after in green, with the new `fs.BEFORE` and `fs.AFTER`.

## 1.0

First version.

- Rules for the words, marks, honesty, and layout of a figure. Each one comes from a ruling made on side-by-side pictures or on a real figure.
- A page on figures that split a total into parts, and the partition dependence they are open to.
- The `deslopfig` module: a matplotlib style sheet, IBM Plex Sans, line-end labels that fan out when crowded, reference and failure lines, crossing dots, uncertainty bands, clouds of points, gray units, powers of ten on log axes, real colors for wavelengths, stacked plots, named rows with guide lines, a zero axis for differences, tables with data bars, box-and-arrow diagrams with square-cornered arrows, and a boxed note.
- A footer on every figure: the project's own corner, a basis tag from a list of twelve, and the figure version. Two watermarks, PROVISIONAL and NOTIONAL, for figures that are not the project's real work.
- A `deslopfig.toml` in each project for the author, the footer line, the logo and the basis tags.
- Fourteen model figures in `examples/`, each with the script that draws it.
- A check that finds text off the page, text on text, blank bands, data left in a corner, a page taller than it is wide, and a missing basis tag.

## Ideas for later

- Example figures for the tools that have none yet: square-cornered arrows and fans in a larger diagram, labels whose lines differ in color, and stacked plots of set heights.
- Schematic drawings, such as a geometry sketch with a round Earth and straight rays.
- Grids of colored cells and their swatch keys as module functions.
