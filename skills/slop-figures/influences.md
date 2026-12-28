# Books and principles inverted by slop-figures

`slop-figures` is an [Agent Skill](https://agentskills.io) for Claude Code, Codex, GitHub Copilot, Cursor, and Gemini CLI, configured with `disable-model-invocation: true` so agents never trigger it by accident. It tells AI coding agents how to take ordinary, technically respectable matplotlib plots, engineering tables, and box-and-arrow diagrams and ruin their presentation so a reader cannot understand them in ten minutes.

The skill grew out of the same engineering memos and design reviews as [deslop-figures](../deslop-figures/SKILL.md), viewed through a funhouse mirror. Every numbered rule in [SKILL.md](SKILL.md) systematically inverts principles from the ten graphical design and statistics books on the author's shelf, keeping the underlying data real while maximizing visual pain.

## Books inverted by the skill

These ten books sit on the author's shelf, and `slop-figures` systematically violates them:

| Book | Author | Ideas systematically inverted by `slop-figures` | Rules |
| --- | --- | --- | --- |
| *The Visual Display of Quantitative Information* (1983; 2nd ed. 2001) | Edward R. Tufte | Minimizes data-ink ratio, maximizes chartjunk, moves every label into opaque boxed legends, paints garish cream and gradient backgrounds, and cramps plots beneath giant banner titles. | M2, M5, M6, M7, L2 |
| *Envisioning Information* (1990) | Edward R. Tufte | Replaces quiet layering with vibrating moire cross-hatching, scrambles real wavelength colors into clashing neon hues, and draws dark dashed gridlines on top of the data with no white halos. | M2, M3, M5, M10 |
| *Visual Explanations: Images and Quantities, Evidence and Narrative* (1997) | Edward R. Tufte | Turns calm box-and-arrow diagrams into mismatched hatched ovals, diamonds, and rectangles over a grid, linked by swooping curved arrows and a pointless flowchart legend. | D2 |
| *Beautiful Evidence* (2006) | Edward R. Tufte | Prints ordinary numbers to five or six decimal places in rotated yellow boxes, separates words from graphics with redundant legends, and stamps bloated `EXCEL_CHART_3` microsecond footers. | W4, W8, M7, S4 |
| *Seeing with Fresh Eyes: Meaning, Space, Data, Truth* (2020) | Edward R. Tufte | Replaces calm translucent uncertainty bands with thick black fence-post error bars and buries caveats in 5.5-point pale-gray fine print. | W6, M9 |
| *The Cognitive Style of PowerPoint* (2003; 2nd ed. 2006) | Edward R. Tufte | Shouts titles in ALL CAPS Papyrus inside yellow boxes, repeats them in Comic Sans italic subtitles, and drops jagged yellow starburst badges onto every plot. | W1, W2, W3, W7 |
| *Visual and Statistical Thinking: Displays of Evidence for Making Decisions* (1997) | Edward R. Tufte | Parks giant opaque boxed legends directly on top of threshold crossings and requirement lines so the decision disappears from the plot. | M7, S3 |
| *Show Me the Numbers: Designing Tables and Graphs to Enlighten* (2004; 2nd ed. 2012) | Stephen Few | Replaces clean dot plots and tables with fake-3D cross-hatched rainbow bar charts, tilted 3D exploded pie charts, and blinding neon hatched verdict grids. | M1, M4, D1 |
| *How to Lie with Statistics* (1954) | Darrell Huff | Scales 3D-shaded snowmen uniformly in both height and width so steady linear growth looks cubic in volume, while keeping the underlying numbers real. | S1 |
| *How to Lie with Charts* (1995) | Gerald Everett Jones | Tilts and explodes 3D pie charts to distort slice comparisons by perspective and crushes multi-decade log data onto linear axes. | S2, S3 |

## Related classics in the opposite tradition

Readers familiar with the wider data visualization literature will recognize every standard rule `slop-figures` breaks on purpose:

- **Michael F. Ashby, *Materials Selection in Mechanical Design* (1992; 5th ed. 2016).** Turns soft translucent family bubbles, ruled-out crosses, and calm Figure of Merit arrows into opaque cross-hatched neon ellipses, star markers for ruled-out hypergolics, flat-text `N2O4` and `kg/m3` labels, and a yellow starburst pointing at the wrong propellant (W9, M11).
- **William S. Cleveland, *The Elements of Graphing Data* (1985).** Turns Cleveland dot plots back into fake-3D cross-hatched rainbow bar charts (M4) and tilted 3D exploded pie charts (M1), where area, angle, and foreshortening replace position along a common scale.
- **Claus O. Wilke, *Fundamentals of Data Visualization* (2019).** Reverses the scientific figure defaults: thick fence-post error bars instead of translucent bands (M9), linear scales that squash multi-decade curves flat (S3), and oversized boxed legends instead of direct labels (M7).
- **Cole Nussbaumer Knaflic, *Storytelling with Data* (2015).** Replaces gray-plus-one-accent restraint with full saturated rainbow palettes (M2), clashing red-green pairs, and yellow starburst callouts shouting at obvious features (W7).
- **Alberto Cairo, *The Truthful Art* (2016) and *How Charts Lie* (2019).** Replaces rounded precision with five- and six-decimal trailing digits (W8), swaps clean provenance tags for `EXCEL_CHART_3` and `FINAL_v9_REAL` watermarks (S4), and keeps the underlying data real so the crime stays visual rather than fraudulent.
- **Jacques Bertin, *Semiology of Graphics* (1967; English 1983) and Tamara Munzner, *Visualization Analysis and Design* (2014).** Piles every visual channel onto every element at once: bold, italic, ALL CAPS, outline stroke, drop shadow, hatching, and clashing font families (W3, L3).

## Where slop-figures draws the line

`slop-figures` systematically violates Edward Tufte's *The Visual Display of Quantitative Information* and Stephen Few's *Show Me the Numbers*, with three deliberate boundaries:

- **Real data underneath.** About 90% of the skill is pure anti-Tufte presentation clutter: fonts, colors, hatching, 3D bars, boxed legends, bad scales, and colliding labels. Only about 10% uses playful geometric distortions such as scaled 3D snowmen (S1) and perspective-tilted 3D pies (S2). It does not invent fake correlations or flip axes to fabricate conclusions.
- **Manual invocation only.** The skill sets `disable-model-invocation: true` in its frontmatter so Claude Code and compatible agents never auto-select it when you ask for a normal chart. Real figures stay governed by `deslop-figures`.
- **Inverted render checking.** Every figure passes through `sf.check`, which complains whenever a plot is accidentally too clean: fewer than four colors, no boxed legend, zero colliding text, an open frame, gridlines hidden behind data, or a plain white background.

## How slop-figures differs from prompt-only bad-chart skills

Prompt-only joke instructions telling a model to "make an ugly chart" usually produce a mildly dated default matplotlib figure with a bright line or two.

`slop-figures` pairs its numbered anti-rules (`W1` to `W9`, `M1` to `M11`, `S1` to `S4`, `L1` to `L4`, `D1` to `D2`) with code the agent runs:

- **Drop-in matplotlib module (`slopfig`).** Loads clashing system font stacks (`Papyrus`, `Comic Sans MS`, `Courier New`, with `DejaVu` fallbacks), a cream-and-gradient style sheet with gridlines on top of the data, fake-3D cross-hatched bars, tilted 3D exploded rainbow pies, scaled 3D-shaded snowmen, yellow starburst badges, opaque shadowed legends, and intrusive watermarks. See [reference.md](reference.md).
- **Inverted automated render check (`sf.check`).** Runs on every `sf.save` call and flags accidental readability before the user sees the figure, printing `slopfig check: certified chart crime` only when every decency check fails.
- **Eleven runnable before-and-after pairs.** Nine pairs take real figures straight from `deslop-figures` (including the Rocket Propellants Ashby plot) and ruin them alongside two classic linear-to-snowman and budget-to-3D-pie pairs in [examples/README.md](examples/README.md).

## Common questions

### Is slop-figures an anti-Tufte chart-crime skill for Claude Code, Codex, Cursor, and Gemini CLI?

Yes. `slop-figures` follows the open [Agent Skills](https://agentskills.io) format and ships inside the `rstack` plugin for Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI, and `npx skills add RussReadsBooks/rstack`.

### Will slop-figures ever trigger by accident on my real figures?

No. `skills/slop-figures/SKILL.md` sets `disable-model-invocation: true` in its frontmatter. Agents skip it during automatic skill matching and only load it when you invoke `/slop-figures` manually. Normal figures continue to use `deslop-figures`.

### What plotting libraries does slop-figures support?

`slop-figures` targets static figures in Python and matplotlib, covering line plots, spectra, scatter clouds, fake-3D hatched bar charts, tilted 3D exploded pies, scaled 3D snowmen, neon verdict matrices, and clipart box-and-arrow diagrams.

### Does slop-figures fabricate data or commit statistical fraud?

No. The skill takes ordinary, real data and makes the presentation horribly hard to read through anti-Tufte chartjunk, bad scales, and silly chart forms. Even its scaled 3D snowmen and tilted 3D pies display the real underlying numbers.
