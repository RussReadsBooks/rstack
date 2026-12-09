---
name: deslop-figures
description: >-
  Mandatory. Read this before you draw, change or review any figure, every time, however small the job: a plot, a chart, a graph, an Ashby plot or trade-space diagram, a table drawn as a picture, or a quick sketch to explain something. Enforces Edward Tufte-inspired, publication-quality matplotlib standards with bundled IBM Plex Sans fonts, a drop-in Python plotting library (deslopfig), direct labeling, no chartjunk, dot plots over bar charts, honest scales, and an automated render checker. The user rejects any figure made without it.
---

# Deslop Figures

Figures a reader understands in one second.

Version 1.3. Graphs, tables and box-and-arrow diagrams as static figures in matplotlib. Web charts, video and schematic drawings are out of scope.

The goal is a figure so clear that a person who looks at it for one second knows what it is about, and after a few more seconds draws a sound conclusion from it. The title tells them what they are looking at. The lines, dots, scales and labels lead them to the conclusion, so no sentence on the figure has to state it. When a reader cannot find the conclusion that fast, redraw the figure.

Draw for a reader who has only the figure.

This skill overrides the bundled `dataviz` skill wherever the two differ. Each rule below has a handle, such as M7, so you and the user can point at it.

## Principles

- Show the data above all else.
- Compare every number to something the project already has.
- Put the words on the data, and cut every word the marks already say.
- Make each distinction as quiet as it can be while still clear.
- Keep marks apart. Two that touch make a third shape the reader has to read.
- Make a figure look exactly as certain as the work behind it.
- Keep a faint grid, so a reader can pull values off the plot without a table.
- Tag every figure with where its numbers came from.
- Put as much on one page as stays clear.

Where these rules are silent, follow Edward Tufte's *The Visual Display of Quantitative Information* and Stephen Few's *Show Me the Numbers*. Where the books and these rules differ, these rules win. See [influences.md](influences.md) for the books and chart-honesty principles behind these rules.

## Steps

When the user asks you to redraw figures that already exist, keep the set. Each old figure becomes one new figure, and steps 1 to 3 shape it. Don't add a figure, cut one, merge two, or turn one into a Markdown table unless the user asks, and don't ask them how many to make. When you change a figure the user has approved, change what they asked for and nothing else.

1. Decide how many plots the figure needs. Put as much on one page as stays clear. Plots that share an axis sit side by side, such as two plots against the same time axis. Plots that hold little stay together as subplots, even when their axes differ. Split a plot into its own figure only when one page cannot hold it clearly. Order the plots from raw to derived, left to right, such as load, then stress, then margin.
2. Pick the form. Think of two or three ways to show the data before you settle on one. A handful of numbers is a table. Things handed from one stage to the next are a diagram. If a figure would only restate the text, make a table or nothing. When the figure splits a total into parts, such as an error, noise, mass, power, link, or cost budget, read [parts-and-totals.md](parts-and-totals.md) before you pick.
3. When the cases are alternatives, show the one that carries the point, and say on the figure that it is one case. When comparing them is the point, show them together on one scale, and make your pick bold if you have one. Show a menu of options only while the user is still exploring.
4. Copy the `deslopfig/` folder beside this file into the project, then `import deslopfig as fs` and call `fs.use()`. If the project already has a copy, compare `fs.__version__` with the version above and replace an older copy. Read [reference.md](reference.md) before your first `deslopfig` call. The author, the footer line, and the logo come from `deslopfig.toml` at the project root. When the project has none, write one with the author from `git config user.name` and tell the user what you wrote. Ask for a name only when git has none.
5. Find the model nearest your figure in [examples/README.md](examples/README.md) and start from its script. Draw the figure by the rules below. Let the `deslopfig` defaults stand: the font, type sizes, grid, open frame, tick labels and page width.
6. Stamp it, then check it. The last section says how, and when you are done.

## Words on the figure

A figure carries the must-knows, meaning what the reader needs to read it. Method, settings, sources, file names, and internal codes live in the document or its appendix. So does any score the project made up, such as a weighted "value", unless the reader already uses it.

- **W1** The title names the subject, in Title Case, bold, centered, on one line, and never the conclusion. Example: "Fatigue Life of Three Bracket Designs".
- **W2** The byline is optional. It is one gray line under the title, in sentence case, that states one fact the title lacks: what is counted, or how to read the plot. Example: "How many load cycles each bracket survives before it cracks". It opens on a different word from the title.
- **W3** An axis label is the name in Title Case, then the unit in gray parentheses. A quantity with no unit gets no parentheses.
- **W4** Headings take Title Case: the title, panel titles, axis names, table column headers, and box names. Every other label is sentence case, such as row labels, line names and band names, unless it is a proper name. Example: the panel title "Steel Bracket" and the row label "Steel bracket".
- **W5** Names are plain words. A code follows in gray parentheses only when the document uses that code, as in "Peak load (R4)".
- **W6** A footnote is one gray line of one to three short sentences, and only when it changes how the plot is read. Order the sentences from most important and most general to least important and least general. Example: "One load case, at room temperature."
- **W7** Every other word on the figure has to say something the marks do not. Cut a legend that repeats the colors, a label that repeats the axis, and a subtitle that lists settings.
- **W8** Run every word on the figure through the `deslop-writing` skill before you render: the title, byline, labels, and footnote.
- **W9** You set every line break. Titles and labels sit on one line. Widen the box before you wrap. Break longer text by hand into lines of near-equal length.
- **W10** Only when the user asks for the conclusion to be spelled out, as on a slide, state it in a pale box with a curved arrow using `fs.note`.
- **W11** Write every exponent, chemical formula, and indexed symbol with matplotlib math text (`$...$`), never flat text and never Unicode superscript or subscript characters. Write `r"in$^3$"`, `r"m/s$^2$"`, `r"m$^{-2}$"`, `r"CO$_2$"`, `r"I$_{sp}$"`, and `r"$10^{-15}$"`, not `in3`, `m/s2`, `CO2`, `10^-15`, or `Isp`. `deslopfig` renders math text in IBM Plex Sans.

## Marks

- **M1** Use gray plus one accent. The principal line is the one the others are compared against. Draw it in the accent color with a heavier line, and the rest in gray. With no pick from the user, there is no principal line.
- **M2** Give lines their own colors when gray cannot keep them apart: lines that cross or wander, bands that overlap, peers with no order, and boxes in a flow. An ordered variable gets shades of one hue. The principal line stays heavier.
- **M3** Use the real color when a thing has one. A copper part is drawn in copper. A channel that passes 440 nm light is drawn in violet and one at 675 nm in red, as translucent bars. Infrared light is brown, because gray means no color. `fs.wavelength_color` gives the color for a wavelength. The principal line then goes in dark ink, and a jagged curve such as a spectrum gets a thinner line so its detail shows.
- **M4** Mark a value with a dot at its position. Don't draw bar charts. A bar spends ink on a length, and that length means nothing on a log scale or on any scale that does not start at zero. Two things that look like bars stay: the data bar beside each number in a table, and the colored cells of a grid.
- **M5** Draw a shadow of the main quantity, such as a prior or an earlier estimate, thinner, dashed, and lighter.
- **M6** Draw uncertainty as a translucent band, under a line or behind separate readings, and name the band on the figure.
- **M7** A yardstick is whatever the project already has to compare a number against: another series on the same scale, a requirement, a noise floor, a competitor, or a natural range. The firmer a line's meaning, the more substance it gets. A goal is a thin dotted line, a limit is a dashed line, and a failure line is red, dashed, and heavier (M8). Each carries its name and value. A range is a named band. Put a dot and a number where the principal line crosses a limit. In panels, every panel names its own reference lines. When the project has nothing to compare against, draw the number alone. Never invent a yardstick, and don't press the user for one. A diagram needs none.
- **M8** When results on one side of a line are failures, such as a stress above the yield strength, that line is red, dashed, and medium weight, and the byline says what crossing it means.
- **M9** Put labels on the data. Name each line at its end, in its color. A line that ends inside the plot, or runs up the page, such as temperature against depth, gets its name beside it in free space, joined by a thin leader line when the name cannot sit close. Name a vertical line or bar above the plot, centered over it. When the ends crowd, fan the labels out on leader lines. A legend is the last resort.
- **M10** Name a strip or band of marks on the figure too. When the name has to sit on other marks, put it in a small pale box.
- **M11** Print a number only where the reader needs one, such as a crossing, an end point, an extreme, or each row of a budget.
- **M12** Keep dots medium in size. Put a dot only where a point means something, such as a crossing or a reading, and leave a smooth curve as a bare line. Draw a cloud of many points as small, see-through dots, so dense regions darken, and the lines over them stay the strongest marks.
- **M13** Draw a bundle of many similar lines, such as the runs of a Monte Carlo, in pale gray, and say what the lines are in a label or the footnote.
- **M14** When a fill color encodes a class, as in a grid of verdicts, put one row of swatches under the content. For verdicts, use the four fills in `fs.VERDICTS`.
- **M15** On an axis of whole things, such as bolts, test runs, or satellites, tick the whole numbers and drop the minor grid with `fs.count_axis`.
- **M16** When a plot shows a difference that scatters around zero, zero is the axis. Draw the dark axis line and its ticks at zero with `fs.zero_axis`, and leave the bottom of the plot with no line. A dark line at the lowest value makes the reader think the scale starts there.
- **M17** In a plot of rows, tie each label to its marks with `fs.row_guides`. With one mark per row, a faint line runs from the label to the mark. With several marks per row, faint lines between the rows make each row a lane.
- **M18** Put panels that get compared on one shared scale. When their values differ by more than ten times, make it a log scale. Name any point left off the scale in the footnote.
- **M19** Sort rows and series by the quantity that matters. Keep an order that already means something, such as time, size, or a numbered sequence.
- **M20** When you set a before beside an after, such as an old figure and its redraw, label the before in red with `fs.BEFORE` and the after in green with `fs.AFTER`. The colors go on the two labels only, and the content under them keeps its own colors. This is the one use of red outside a failure line (M8).
- **M21** On any two-metric plot (such as an Ashby plot, Ashby chart, or trade-space scatter diagram) whose better corner is not obvious at a glance, draw a wide translucent green block arrow (`fs.merit_arrow`) in free space pointing toward it, aligned to the corner diagonal or parallel to the plot's contours.
- **M22** On an Ashby plot or trade-space scatter diagram that mixes viable options with caveats or ruled-out references, encode suitability with the mark: a solid dot for viable peers, a pale fill with a dashed ring for options with a caveat or weaker basis, and a cross (`x`) for ruled-out references. Give every mark a thin white edge or halo so overlapping marks stay distinct, draw higher-merit points on top, and name non-solid marks in the footnote.
- **M23** On an Ashby plot, Ashby diagram, or trade-space scatter where named families cluster together, enclose each family with a soft, no-edge translucent domain (`fs.domain`) in its color so points read as zones of influence rather than sharp boundaries. Shade and name any excluded or hazard zone with `fs.region`: gray for a physically impossible zone no design can enter, and pale red (`color=fs.RED`) for a reachable failure or hazard zone (M8).

## Honesty

- **H1** Show only the digits the accuracy supports, and round, write "~" or say "estimated" wherever that keeps the reader from reading more precision into a number than it has. A crossing that solves to 8.42361 days is labeled "8.4 days", or "8.5 days" when half a day is all the model supports.
- **H2** Compute every number and the position of every mark from the data. A typed number stops matching when the data changes, and a dot moved by hand shows a value the data does not have. Labels are the exception. Place each one by hand, in free space near its mark.
- **H3** Say what you simplified. Straighten a path, pick a case or drop a term, then say so on the figure in a few words, such as "One case, for illustration."
- **H4** Draw nothing where data is missing.
- **H5** Stamp every figure with `fs.stamp`, which replaces any stamp function the project has of its own. The basis tag is the small word in the middle of the footer, and it says where the numbers came from. Pass one of the twelve words in reference.md as `basis`, such as MEASURED, CALCULATED, or ILLUSTRATIVE, on every figure that shows numbers. A diagram takes `basis=False`, and so does a project whose user does not want tags.
- **H6** The watermark is the large word across the figure, and it says the figure is not the plan. There are two, and most figures carry neither. PROVISIONAL marks a what-if the user has not decided on. They ask how the design would look in aluminum instead of steel, or with half the budget, and that figure is PROVISIONAL, so nobody mistakes it for the plan. NOTIONAL marks a stand-in for a result that does not exist yet, such as what the test data should look like before the test is run. The watermark is chosen apart from the tag. A figure can be ILLUSTRATIVE with no watermark, or ILLUSTRATIVE and PROVISIONAL.
- **H7** Keep the figure version as one line in the figure's script. Start at 1.0 and add 0.1 each time you show the user a new render. It prints as "Figure V1.0".

## Layout

- **L1** Spend the page on the figure. The page ends just past the outermost label, the footer sits just under the content, and the axis limits hug the data, ending on clean round ticks whenever the data allows. A blank band along an edge is wasted page, and so is a plot with its data in one corner. `fs.check` reports both.
- **L2** Keep the page wider than it is tall, about one and a half times as wide. Give each plot only the height its data needs: a few lines or curves read well in a plot 1.5 inches tall. Go taller than wide only for a figure with many rows, and pass `tall=True` to `fs.save` to say so.
- **L3** Nothing touches anything. Labels clear lines, marks, and each other. Labels inside the plot get a white halo so the grid breaks under them.
- **L4** Use one signal per rung of the hierarchy. The title is biggest, then the number that matters, then names. Units and caveats step down by gray alone.
- **L5** Make like things look alike. The same role gets the same size, weight, case, and color, inside the figure and across the set. Match the project's figures that already follow this skill. When the rest of a set does not, follow the skill and tell the user the set is mixed.

## Diagrams and tables

- **D1** A box holds a bold name and a short gray byline. Every box in a figure has the same name size. When a long chain will not fit at the default, pass one smaller `size` to `fs.box` for all of them.
- **D2** An arrow carries a one-line noun for what is handed over, such as "Drawings" or "Test data". A fan of arrows gets one noun on its trunk. An upright arrow takes its noun on its right.
- **D3** A table has two hairlines, right-aligned numbers, and a small data bar beside each number. The column that matters is bold, and its data bars take the accent.

## Check your render

1. Save with `fs.save`. Fix everything it prints.
2. Open the PNG. List what you see: the title, each label, each number, the footer. Then judge the list against this skill. The checker cannot see a label lying across a curve or a marker, a label nearer to the wrong feature than to its own, a crushed box, or a mark that implies something false.
3. Repeat until `fs.save` prints nothing and your list breaks no rule above, or until you have done three rounds.
4. Show the user the image in chat, with anything you could not fix. If you could not open the image, say "not visually verified."

