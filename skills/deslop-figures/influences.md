# Books and principles behind deslop-figures

`deslop-figures` is an [Agent Skill](https://agentskills.io) inside [rstack](../../README.md) for Claude Code, Codex, GitHub Copilot, Cursor, and Gemini CLI. It is the first Edward Tufte-inspired agent skill on GitHub that bundles its own fonts (`IBM Plex Sans`), a drop-in matplotlib library (`deslopfig`), and an automated render checker (`fs.check`) in one MIT-licensed package.

The skill compresses over forty years of Edward Tufte-inspired graphical design and technical presentation, plus fifteen years of aerospace hardware reviews, into one package. It draws on Edward Tufte, Stephen Few, Darrell Huff, William Cleveland, Claus Wilke, and Alberto Cairo to produce publication-quality matplotlib plots, engineering tables, and box-and-arrow diagrams. A reader understands what a figure is about in one second and draws a sound conclusion in the next. Every numbered rule in [SKILL.md](SKILL.md) and [parts-and-totals.md](parts-and-totals.md) traces back to the books on the author's shelf or to real design-review practice, where accurate technical presentation of information is essential.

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
- **Michael F. Ashby, *Materials Selection in Mechanical Design* (1992; 5th ed. 2016).** Inspires the Ashby plots, Ashby diagrams, and trade-space scatter rules: family bubbles drawn as soft zones of influence (`fs.domain`, M23), named physical-limit and failure regions (`fs.region`), diagonal constant-ratio contours on log-log axes, and figure-of-merit direction arrows (`fs.merit_arrow`, M21).

## Where deslop-figures differs from Edward Tufte

`deslop-figures` uses Edward Tufte's *The Visual Display of Quantitative Information* and Stephen Few's *Show Me the Numbers* as its baseline, then makes three engineering trade-offs:

- **A faint grid stays on.** Pure Tufte minimalism often strips grid lines. Engineers read values off plots during design reviews, so `deslop-figures` keeps a faint grid (`deslopfig.mplstyle`) and breaks it behind in-plot labels with a white halo (L3).
- **Bar charts become dot plots.** A bar spends ink on its length from zero, which misleads on log scales or any scale that does not start at zero (M4). `deslop-figures` uses Cleveland-style dot plots with faint row guides instead (M17), keeping horizontal bars only as small inline data bars inside tables (D3).
- **Every figure carries a provenance footer.** Every plotted figure stamps an author corner, a basis tag from a fixed twelve-word vocabulary (`MEASURED`, `CALCULATED`, `ILLUSTRATIVE`, and nine others), and a version number (H5, H7). Figures showing a what-if or a stand-in carry a `PROVISIONAL` or `NOTIONAL` watermark (H6).

## How deslop-figures differs from prompt-only Tufte skills

Many Edward Tufte or data visualization skills for Claude Code, Codex, and Cursor stop at a prompt telling the model to "follow Edward Tufte" or "cut chartjunk." Without code enforcing typography, layout, and checks, agents rewrite matplotlib boilerplate on every run and still produce overlapping labels, crowded legends, fallback fonts, clipped margins, and conclusion titles.

`deslop-figures` is the first Tufte-inspired agent skill on GitHub that ships bundled fonts, a drop-in matplotlib library, and an automated render checker alongside its numbered rules (`W1` to `W11`, `M1` to `M23`, `H1` to `H7`, `L1` to `L5`, `D1` to `D3`, `T1` to `T7`):

| Capability | Prompt-only Tufte skills | `deslop-figures` in `rstack` |
| --- | --- | --- |
| Typography and fonts | Relies on host system fonts, so line breaks shift across macOS, Linux, Windows, and CI. | Bundles `IBMPlexSans-Regular.ttf` and `IBMPlexSans-Bold.ttf` (SIL Open Font License) and registers them in `fs.use()`. Raises an error if the font files are missing. |
| Matplotlib styling and helpers | Agent writes raw `rcParams` and layout boilerplate from scratch every time. | Ships `deslopfig`, a drop-in Python module and `deslopfig.mplstyle` with end-label fanning, reference and failure lines, crossing dots, uncertainty bands, real wavelength colors, zero-centered axes, row guides, Ashby plot domains, shaded regions, merit arrows, suitability marks, data-bar tables, and box-and-arrow diagrams. |
| Automated render checking | None, so the user catches overlapping labels and clipped text by hand. | Runs `fs.check()` on every `fs.save()` call to catch overlapping text, near-collisions, labels off the page, wrapped titles, wasted margins, crammed data, wrong aspect ratios, and missing stamps. The agent then opens and inspects the PNG itself. |
| Data provenance | No standard source metadata on figures. | `fs.stamp()` writes an author footer, figure version, one of twelve source basis tags (`MEASURED`, `CALCULATED`, `ILLUSTRATIVE`, and nine others), and optional `PROVISIONAL` or `NOTIONAL` watermarks. |
| Reference examples | Prose rules only. | Sixteen runnable Python model scripts in [examples/README.md](examples/README.md) and before-and-after pairs in the [gallery](../../gallery/README.md). |

See [reference.md](reference.md) for the full `deslopfig` API and basis vocabulary.

## Common questions

### What makes deslop-figures different from other Tufte skills on GitHub?

`deslop-figures` is the first Edward Tufte-inspired agent skill on GitHub that bundles its own fonts (`IBM Plex Sans`), a drop-in matplotlib library and style sheet (`deslopfig`), and an automated render checker (`fs.check`) in one package. Prompt-only Tufte skills rely on instructions alone, while `deslop-figures` gives the agent working Python code and automated render verification so figures come out clean on the first shot.

### Is this an Edward Tufte skill for Claude Code, Codex, Copilot, Cursor, and Gemini CLI?

Yes. `deslop-figures` follows the open [Agent Skills](https://agentskills.io) format and ships inside the free, MIT-licensed `rstack` plugin for Claude Code, Codex, GitHub Copilot, Cursor, Gemini CLI, and `npx skills add RussReadsBooks/rstack`.

### Does deslop-figures need system fonts installed?

No. `deslopfig` bundles `IBMPlexSans-Regular.ttf` and `IBMPlexSans-Bold.ttf` under the SIL Open Font License in `deslopfig/fonts/` and registers them automatically when `fs.use()` runs. Figures render with identical type metrics and line breaks on macOS, Linux, Windows, containers, and CI runners.

### How does the automated render checker work?

Every `fs.save()` call runs `fs.check()` before writing 200 dpi PNG and SVG outputs. The checker inspects rendered text boxes and axes for overlapping text, near-collisions, labels outside the page, titles or bylines that wrap past one line, wasted blank bands along edges or under the title, data crowded into one corner, wrong aspect ratios, missing stamps, and missing basis tags. After `fs.check()` prints nothing, the skill instructs the agent to open and inspect the PNG visually to catch labels sitting on curves or markers.

### What plotting libraries does deslop-figures support?

`deslop-figures` targets static publication-quality figures in Python and matplotlib, including multi-panel line plots, scatter clouds, Ashby plots and trade-space diagrams, dot plots, budget breakdowns, verdict grids, data-bar tables, and box-and-arrow diagrams. Interactive web charts, video, and electrical schematics are outside its scope.

### Why does the skill ban conclusion titles?

Slide decks often put a takeaway sentence in the chart title, which primes the reader before they inspect the evidence. Following Tufte's critique in *The Cognitive Style of PowerPoint*, rule W1 puts the neutral subject in the title and lets the scales, yardsticks, and crossing points lead the reader to the conclusion. When a user asks for a slide takeaway, rule W10 puts it in a pale boxed note with `fs.note`.
