# Books and principles behind deslop-figures

`deslop-figures` is an [Agent Skill](https://agentskills.io) for Claude Code, Codex, GitHub Copilot, Cursor, and Gemini CLI. It tells AI coding agents how to draw publication-quality matplotlib plots, engineering tables, and box-and-arrow diagrams that a reader understands in one second.

The skill grew out of engineering memos and design reviews. Every numbered rule in [SKILL.md](SKILL.md) and [parts-and-totals.md](parts-and-totals.md) traces back to principles from data visualization books on the author's shelf, or to the author's 15 years working on aerospace hardware, where accurate technical presentation of information is essential.

## Books behind the skill

These ten books sit on the author's shelf and shaped `deslop-figures`:

| Book | Author | Ideas carried into `deslop-figures` | Rules |
| --- | --- | --- | --- |
| *The Visual Display of Quantitative Information* (1983; 2nd ed. 2001) | Edward R. Tufte | High data-ink ratio, cutting chartjunk, direct labeling instead of legends, small multiples, honest scales, and compact layouts that spend the page on data. | M1, M4, M7, M9, L1, L2 |
| *Envisioning Information* (1990) | Edward R. Tufte | Layering and separation with quiet distinctions, micro and macro readings on one page, shared scales across panels, white halos that break grid lines under labels, and real colors for physical quantities such as light wavelengths. | M1, M3, M18, L3, L4 |
| *Visual Explanations: Images and Quantities, Evidence and Narrative* (1997) | Edward R. Tufte | Cause-and-effect comparisons, side-by-side before-and-after pairs, consistent visual roles across a figure set, and diagrams where every arrow names what moves between stages. | M20, L5, D1, D2 |
| *Beautiful Evidence* (2006) | Edward R. Tufte | Words, numbers, and graphics in one field of view, exact values only where the reader needs them, tables with inline data bars, and a footer on every figure naming the basis of its numbers. | W7, M9, M11, H5, D3 |
| *Seeing with Fresh Eyes: Meaning, Space, Data, Truth* (2020) | Edward R. Tufte | Displayed precision matched to actual uncertainty, error shown as translucent bands rather than cluttered bars, and every simplification stated on the figure. | M6, H1, H2, H3 |
| *The Cognitive Style of PowerPoint* (2003; 2nd ed. 2006) | Edward R. Tufte | Neutral subject titles instead of slide-deck headline claims, no callout boxes unless the user asks for a slide takeaway, and related plots placed on one dense page instead of split into sparse slides. | W1, W10, Steps 1 |
| *Visual and Statistical Thinking: Displays of Evidence for Making Decisions* (1997) | Edward R. Tufte | Every measurement compared against a requirement, limit, noise floor, or failure line, with a dot and number at the crossing point so the decision shows on the plot. | M7, M8 |
| *Show Me the Numbers: Designing Tables and Graphs to Enlighten* (2004; 2nd ed. 2012) | Stephen Few | Tables when a handful of numbers reads faster than a plot, dot plots on shared scales instead of bar charts, faint horizontal row guides, tables with two hairlines and right-aligned numbers, and no decorative color. | M1, M4, M17, D3, T5 |
| *How to Lie with Statistics* (1954) | Darrell Huff | Rounded numbers matched to what the measurement or model supports, every plotted mark computed from data rather than hand-edited, a dark axis at zero when differences scatter around zero, and no invented baselines. | M4, M7, M16, H1, H2, H3 |
| *How to Lie with Charts* (1995) | Gerald Everett Jones | Compared panels held to one shared scale, blank gaps where data is missing instead of interpolated lines, and budgets that lead with the total and account for the rest so partition dependence cannot skew the reading. | M18, H4, T1 to T7 |

## Related classics in the same tradition

Readers looking for an agent skill built on the wider technical graphics literature will recognize these ideas across `deslop-figures`:

- **William S. Cleveland, *The Elements of Graphing Data* (1985).** Replaces bar charts with Cleveland dot plots (M4, M17), puts compared panels on one shared scale (M18), and encodes values as position along a common axis because people judge position more accurately than area or angle.
- **Claus O. Wilke, *Fundamentals of Data Visualization* (2019).** Matches the scientific figure rules in `deslop-figures`: uncertainty bands (M6), log scales when values span more than ten times (M18), and direct labels instead of legends (M9).
- **Cole Nussbaumer Knaflic, *Storytelling with Data* (2015).** Shares the gray-plus-one-accent palette (M1) and direct labeling (M9) to pull the eye to the principal series. `deslop-figures` parts ways on titles. Rule W1 uses a neutral subject title instead of a takeaway headline, and puts a conclusion in a boxed note only when the user asks for a slide (W10).
- **Alberto Cairo, *The Truthful Art* (2016) and *How Charts Lie* (2019).** Aligns with the honesty rules: matching significant figures to accuracy (H1), naming simplifications (H3), leaving missing data blank (H4), and stamping every figure with its source basis (H5).
- **Jacques Bertin, *Semiology of Graphics* (1967; English 1983) and Tamara Munzner, *Visualization Analysis and Design* (2014).** Backs the visual encoding rules: one visual signal per rung of hierarchy (L4), identical roles across a figure set (L5), and shades of one hue for ordered data rather than arbitrary rainbows (M2).

## Where deslop-figures differs from Edward Tufte

`deslop-figures` uses Edward Tufte's *The Visual Display of Quantitative Information* and Stephen Few's *Show Me the Numbers* as its baseline, then makes three engineering trade-offs:

- **A faint grid stays on.** Pure Tufte minimalism often strips grid lines. Engineers read values off plots during design reviews, so `deslop-figures` keeps a faint grid (`deslopfig.mplstyle`) and breaks it behind in-plot labels with a white halo (L3).
- **Bar charts become dot plots.** A bar spends ink on its length from zero, which misleads on log scales or any scale that does not start at zero (M4). `deslop-figures` uses Cleveland-style dot plots with faint row guides instead (M17), keeping horizontal bars only as small inline data bars inside tables (D3).
- **Every figure carries a provenance footer.** Every plotted figure stamps an author corner, a basis tag from a fixed twelve-word vocabulary (`MEASURED`, `CALCULATED`, `ILLUSTRATIVE`, and nine others), and a version number (H5, H7). Figures showing a what-if or a stand-in carry a `PROVISIONAL` or `NOTIONAL` watermark (H6).

## How deslop-figures differs from prompt-only Tufte skills

Many data visualization skills for Claude Code or Cursor stop at a prompt telling the model to "follow Edward Tufte." Models still produce overlapping labels, crowded legends, inconsistent font sizes, clipped margins, and invented conclusions in titles.

`deslop-figures` pairs its numbered rules (`W1` to `W10`, `M1` to `M20`, `H1` to `H7`, `L1` to `L5`, `D1` to `D3`, `T1` to `T7`) with code the agent runs:

- **Drop-in matplotlib module (`deslopfig`).** Bundles `IBM Plex Sans`, a matplotlib style sheet, automatic fanning for crowded line-end labels, reference and failure lines, crossing dots, uncertainty bands, real wavelength colors, zero-centered difference axes, row guides, data-bar tables, and square-cornered box-and-arrow diagrams. See [reference.md](reference.md).
- **Automated render check (`fs.check`).** Runs on every `fs.save` call and flags overlapping text, labels off the page, wasted blank bands, data crammed into one corner, bad aspect ratios, and missing basis tags before the user sees the figure.
- **Fourteen runnable model scripts.** Every common engineering figure type has a working Python script in [examples/README.md](examples/README.md) and a before-and-after comparison in the [gallery](../../gallery/README.md).

## Common questions

### Is this an Edward Tufte skill for Claude Code, Codex, Cursor, and Gemini CLI?

Yes. `deslop-figures` follows the open [Agent Skills](https://agentskills.io) format and ships inside the `rstack` plugin for Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI, and `npx skills add RussReadsBooks/rstack`.

### What plotting libraries does deslop-figures support?

`deslop-figures` targets static publication-quality figures in Python and matplotlib, including multi-panel line plots, scatter clouds, dot plots, budget breakdowns, verdict grids, data-bar tables, and box-and-arrow diagrams. Interactive web charts, video, and electrical schematics are outside its scope.

### Why does the skill ban conclusion titles?

Slide decks often put a takeaway sentence in the chart title, which primes the reader before they inspect the evidence. Following Tufte's critique in *The Cognitive Style of PowerPoint*, rule W1 puts the neutral subject in the title and lets the scales, yardsticks, and crossing points lead the reader to the conclusion. When a user asks for a slide takeaway, rule W10 puts it in a pale boxed note with `fs.note`.
