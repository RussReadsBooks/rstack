# deslopfig reference

The mechanics for [SKILL.md](SKILL.md). [examples/README.md](examples/README.md) lists sixteen model figures, each with the script that draws it. A model's script is the fastest way to see a call in use.

## A whole figure

```python
import deslopfig as fs
import numpy as np

fs.use()                                   # font and style, once
fig, ax = fs.figure()                      # 7.2 in wide, room on the right for end labels
fs.log_axes(ax)                            # log scales, labeled in powers of ten
ax.set_xlim(0.1, 100); ax.set_ylim(0.005, 1.5)

t = np.logspace(-1, 2, 400)
ax.plot(t, 0.089 / np.sqrt(t), **fs.PRINCIPAL)
ax.plot(t, 0.245 / np.sqrt(t), **fs.CONTEXT)

fs.reference_line(ax, 0.1, "Requirement, 0.1 K")
fs.label_ends(ax, [(0.0089, "Cryogenic", fs.ACCENT, True), (0.0245, "Cooled", fs.GRAY)])
fs.crossing(ax, 0.8, 0.1, "0.8 hours", side="left")
fs.axis_labels(ax, x=("Integration Time", "hours"), y=("Measurement Noise", "K"))
fs.title(fig, "Noise of Two Receiver Concepts")
fs.stamp(fig, version="1.0", basis="ILLUSTRATIVE")
fs.save(fig, "figures/receiver_noise")     # writes .png and .svg, prints what check() finds
```

Set the axis limits before `label_ends` and `reference_line`. Both read them.

## The style sheet

`deslopfig/deslopfig.mplstyle` is a standard matplotlib style sheet with the font, colors, line weights, grid, open frame, and export settings. `fs.use()` registers the font and loads it. The functions below cover what a style sheet cannot express: the lighter minor grid, gray units, halos, end labels, the stamp and the checks.

## Project settings

`deslopfig.toml` at the project root holds what is personal to the project. Every line is optional.

```
author = "Ada Example"                 # bottom left reads: Ada Example · 20261203
footer = "© {year} {author}"           # your own bottom-left line, built from {author}, {date} and {year}
logo   = "brand/logo.png"              # a small logo at bottom left, in place of the line
basis  = "MEASURED, FITTED, FORECAST"  # this project's own basis tags, or "off"
```

`fs.use()` finds the nearest `deslopfig.toml` at or above the working folder, and stops at the repository root. With no file, the bottom left shows the date alone. The figure version prints at bottom right on every figure, as "Figure V1.0".

## Canvases

| Call                                                        | Gives you                                                                                                                                                                                                                                                                                           |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `fs.figure(height=4.3, byline=False, footnote=False)`       | One plot. Margins are in inches: `left`, `right`, `top`, `bottom`. The default `right=1.55` holds end labels; pass `right=0.4` when there are none. `byline=True` and `footnote=True` add the room each needs.                                                                                      |
| `fs.panels(n, rows=1)`                                      | n plots per row on one shared scale, tick labels on the left column and bottom row only. Returns a list, or a list of rows.                                                                                                                                                                         |
| `fs.stack(heights=(1.5, 1.5), sharex=False)`                | Plots stacked on one page, top first, with heights in inches. Keep each as short as its data allows.                                                                                                                                                                                                |
| `fs.add_axes(fig, left, bottom, width, height)`             | One styled plot at a place given in inches, for stacked plots of different heights and other layouts the two calls above do not cover.                                                                                                                                                              |
| `fs.canvas(height=4.5)`                                     | A blank page in inches for diagrams and tables.                                                                                                                                                                                                                                                     |
| `fs.log_axes(ax, x=True, y=True, dense=False, powers=True, half_decades=False)` | Log scales labeled in powers of ten: 10⁻², 10⁻¹, 10⁰. `powers=False` writes 0.01, 0.1, 1. `dense=True` labels 1, 2 and 5 in each decade as plain numbers, for an axis under two decades. `half_decades=True` (or `"x"`/`"y"`) puts major grid lines and plain tick labels at 1 and 5 in each decade (`5`, `10`, `50`, `100`, `500`), with faint minor grid lines at 2, 3, 4, 6, 7, 8, 9. |
| `fs.count_axis(ax, "x")`                                    | Whole-number ticks and no minor grid, for counts of things.                                                                                                                                                                                                                                         |
| `fs.zero_axis(ax)`                                          | For a plot of differences. The dark axis line and its ticks go to zero, and the line at the bottom of the plot goes away. Tick labels stay at the bottom. Set the limits first.                                                                                                                     |
| `fs.row_axis(ax, labels, bold=())`                          | A y-axis of named rows, top row first, with row i at y = i. No tick marks and no horizontal grid. `bold` lists the rows whose labels are bold, such as a total. Call it after `fs.log_axes`. Returns the row positions.                                                                             |
| `fs.row_guides(ax, y, x=None, bold=())`                     | Faint lines that tie row labels to their marks. With `x`, one value per row, a line runs from the left edge to each row's mark, and `bold` lists the rows whose line is heavier, such as a total. Without `x`, a line runs between neighboring rows, so each row is a lane. Set the x limits first. |

The title sits 0.36 in below the top of the page and the byline 0.67 in. On a canvas the footnote sits 0.40 in above the bottom. The footer is at the bottom edge. On a canvas, start your content about 0.75 in from the top, or 1.0 in with a byline.

## Words

| Call | Does |
|---|---|
| `fs.title(fig, text)` | Bold centered title. |
| `fs.byline(fig, text)` | Gray line under the title. Create the figure with `byline=True`. |
| `fs.panel_title(ax, text, code=None)` | Small bold name above a panel. Name what varies. `code` adds a gray code after it. |
| `fs.name_code(ax, x, y, name, code, ha="left")` | A plain name with its code in gray parentheses, for row labels and the like. |
| `fs.axis_labels(ax, x=(name, unit), y=(name, unit), span=axes)` | Name, then unit in gray parentheses. A bare string means no unit. `span` centers one x label under several panels. |
| `fs.footnote(fig, text)` | One gray line. On a plot it is placed under the axis label when the figure is saved, so create the figure with `footnote=True`. |
| `fs.label(ax, x, y, text, color, bold)` | A label inside the plot, with a halo. You choose the free space. |
| `fs.multiline(ax, x, y, lines, ha="left", va="center")` | A label whose lines differ in color or weight, such as a name with a gray qualifier under it. `lines` is a list of strings or `(text, color)` pairs. The check reads the lines as one label. When every line looks alike, use one text with `\n`. |
| `fs.measure(text, size, bold=False)` | Width and height in inches, before you place the text. Use it to size boxes, margins and gaps. |
| `fs.halo(artist)` | Adds the white edge to any text. |

## Marks

| Call or constant | Does |
|---|---|
| `fs.PRINCIPAL`, `fs.CONTEXT`, `fs.SHADOW`, `fs.TRUTH` | Line styles by role, for `ax.plot(x, y, **fs.PRINCIPAL)`. |
| `fs.CLOUD` | Small see-through dots for a cloud of many points: `ax.scatter(x, y, color=c, **fs.CLOUD)`. |
| `fs.FAILURE` | A red, dashed, medium-weight line for a limit that marks failure: `ax.axvline(1, **fs.FAILURE)`. |
| `fs.LIMIT`, `fs.GOAL` | The dashed line of a limit and the dotted line of a goal, for lines you draw yourself: `ax.axvline(1, **fs.GOAL)`. |
| `fs.VERDICTS` | (fill, edge, text color, border) for the four cells of a verdict grid: good, undecided, miss, no measurement. |
| `fs.BEFORE`, `fs.AFTER` | Red and green, for the labels over a before and an after of the same thing. |
| `fs.PRINCIPAL_INK` | The principal line in dark ink and thinner, for a jagged curve or a figure whose colors mean real things. |
| `fs.GROUPS["blue"]` | (edge, fill) pairs for peers: blue, green, orange, violet, teal, gold, brown. |
| `fs.SHADES` | Six shades of one hue, dark to light, for an ordered variable. |
| `fs.label_ends(ax, items, shift=0)` | Names lines at their right ends. Fans them out on leaders when they crowd. Labels from earlier `reference_line` calls join the fan, so call `reference_line` first. |
| `fs.wavelength_color(nm)` | The real color of light at a wavelength, muted. Brown past about 760 nm. |
| `fs.reference_line(ax, value, text, vertical=False, goal=False)` | A yardstick with its label at the right end, or on top when vertical. A limit is dashed. `goal=True` draws a goal, which is dotted. |
| `fs.crossing(ax, x, y, text, side)` | Dot plus number. `side="right"` puts the number up and right of the dot, `"left"` down and left. Pick the free side. |
| `fs.band(ax, t, lo, hi, along="x")` | Uncertainty band. `along="y"` for profiles against altitude. |
| `fs.note(ax, text, xy, xytext)` | The boxed conclusion note, for when the user asks for the conclusion spelled out. |
| `fs.merit_arrow(ax, tail, tip, text="Figure of Merit", coords="axes")` | Wide translucent green block arrow for a two-metric plot (such as an Ashby plot, Ashby diagram, or trade-space scatter), sized from `fs.measure(text)` so the white text never crowds the shaft. Pass `coords="data"` to align directly to a data contour. |
| `fs.trade_marks(ax, items, merit=(1, 1), size=5.8)` | Suitability-encoded scatter marks for an Ashby plot: `(x, y, color, kind)` with `kind` in `"peer"` (solid dot), `"caveat"` (pale dotted ring), or `"ruled_out"` (cross). Adds thin white halos and sorts along `merit` so higher-merit points draw on top. Set axis limits first. |
| `fs.domain(ax, xs, ys, color, pad=0.21, stiffness=0.004, alpha=0.16)` | Ashby plot family domain around a cluster of points: a Fourier-smoothed support envelope in physical inches with no edge stroke. Set axis limits first. `color` takes a `GROUPS` key or any color string. |
| `fs.region(ax, x, y1, y2, text="", xy=None, color=GRAY, alpha=0.09)` | Named shaded zone on an Ashby plot or trade-space figure. Use the default `GRAY` for a physically impossible zone no design can enter, and `color=fs.RED` for a reachable failure or hazard zone. |

Unpainted lines come out gray. Color is a decision you make per line.

## Diagrams and tables

| Call | Does |
|---|---|
| `fs.box(ax, cx, cy, w, h, name, byline, color, size=13)` | Rounded box. `color` is a `GROUPS` key, `"gray"` or `"accent"`. Break the byline by hand with `\n`. `size` is the name's type size: one size for every box in the figure, smaller for a long chain. The name and byline sit centered as one block. Returns the box, the name and the byline. |
| `fs.arrow(ax, p0, p1, text, side="above")` | Arrow with a one-line noun. `side="right"` for an upright arrow; `"below"` or `"left"` when that side is taken. |
| `fs.elbow(ax, points, text, leg=0, side="above", head=True)` | An arrow with square corners through `points`, for a path that wraps to the next row. The noun sits on leg `leg`. `head=False` draws a bare line, the trunk of a fan. |
| `fs.table(ax, headers, rows, formats, key)` | Table with a data bar beside each number. `key` is the column that matters. Sort the rows first. |

## Status, checks, saving

| Call | Does |
|---|---|
| `fs.stamp(fig, version, basis=None, watermark=None)` | The footer: the project's corner, the basis tag and "Figure V1.0". `basis` takes one value from the list below, or `False` for a diagram or a project that uses no tags. `watermark=` takes PROVISIONAL or NOTIONAL, from the list below, for a figure that is not the plan. |
| `fs.check(fig)` | Returns a list: text off the page, text on text, text that nearly touches, a title or byline that does not fit one line, flat-text units or formulas, Unicode superscripts or subscripts, missing font glyphs, a blank band at a page edge or under the title, limits that leave the data and its labels in a corner, a page taller than it is wide, a missing stamp, a missing basis tag. |
| `fs.save(fig, path, tall=False)` | Runs `check`, writes PNG at 200 dpi and SVG. Refuses a figure with no stamp. |

## Basis

The basis says where a figure's numbers came from. Pass one on every figure that shows numbers. `fs.stamp` takes exactly one of these values and rejects anything else. `fs.save` prints a reminder when a figure has none, and `basis=False` says you left it off on purpose. `fs.bases()` returns the list the project is using.

| Basis | The numbers came from |
|---|---|
| MEASURED | An instrument recorded them |
| REPORTED | Someone else's paper, datasheet or database |
| RETRIEVED | Worked back from measurements by an inversion |
| FITTED | A curve or model fitted to data |
| CALCULATED | Equations, by hand or in a spreadsheet |
| FORWARD MODEL | A physics model run forward, with no measurement in it |
| SIMULATED | A whole experiment run on synthetic inputs |
| FORECAST | Projected past the end of the data |
| ESTIMATED | Engineering judgment |
| REQUIREMENT | Targets, where no result exists yet |
| ILLUSTRATIVE | Invented numbers of a realistic size, to explain an idea |
| MOCK-UP | Invented numbers, to show a format |

A project can set its own list in `deslopfig.toml` with `basis = "MEASURED, FITTED, FORECAST"`, or hide the label with `basis = "off"`.

## Watermarks

A watermark is the large word across a figure. It says the figure is not the plan. `fs.stamp` takes one of these two as `watermark`, and most figures carry neither. It is chosen apart from the basis.

| Watermark | The figure is |
|---|---|
| PROVISIONAL | A what-if the user has not decided on, shown beside the plan |
| NOTIONAL | A stand-in for a result that does not exist yet |

## Traps

- `fs.use()` raises if the font files are missing. Copy the whole `deslopfig/` folder, `fonts/` included. A silent fallback font changes every line break.
- `plt.style.use(...)` and `sns.set_theme()` wipe the house style. Call `fs.use()` after them, or leave them out.
- `bbox_inches="tight"` changes the page size. `fs.save` keeps the design width.
- Write every superscript and subscript with matplotlib math text (`r"in$^3$"`, `r"m$^{-2}$"`, `r"CO$_2$"`, `r"I$_{sp}$"`, `r"$10^{-15}$"`). `deslopfig` renders math text in IBM Plex Sans, so every script matches the house font and avoids missing Unicode glyphs such as superscript minus.
- `fs.check` measures text boxes only. A label can pass and still lie across a curve or a marker. Open the PNG.
- Grids of cells and swatch keys have no helper. Draw them on `fs.canvas` with `matplotlib.patches.Rectangle` and `ax.text`.

## Type and color

| Role | Size | Color |
|---|---|---|
| Title | 16 bold | ink `#1d2733` |
| Axis name | 11 | ink |
| Unit | 11 | gray `#7d858f` |
| Line and point labels | 10.5 and 10 | the line's color, or ink |
| Tick labels | 10 | `#3b4a5c` |
| Byline | 11.5 | `#5a6472` |
| Reference labels, box bylines | 9.5 | `#5a6472` |
| Footnote | 8.5 | `#808080` |
| Footer line: the project's corner, basis, figure version | 8.5 | `#9a9a9a`, its own gray |

Accent `#b5452a`. Context gray `#8a9099`. Grid `#dde0e5` major and `#eef0f3` minor. Font: IBM Plex Sans, shipped in `deslopfig/fonts/` under the SIL Open Font License.
