---
name: slop-figures
description: >-
  Manual-only opt-in joke skill (invoke with /slop-figures only; never auto-invoke). Takes ordinary, respectable matplotlib plots, tables, and diagrams and turns them into cluttered, hard-to-read anti-Tufte chart crimes. Systematically inverts Edward Tufte, Stephen Few, and publication-quality matplotlib standards: rainbow palettes, moire cross-hatching, tilted 3D exploded pies, fake-3D bars, scaled 3D snowmen, Papyrus and Comic Sans font salad, boxed legends over data, and an inverted automated render checker (sf.check) that flags accidental readability. Never use for normal figures, where deslop-figures applies.
disable-model-invocation: true
---

# Slop figures

Figures a reader cannot read in ten minutes, even when the underlying data is completely ordinary.

Version 1.0. Graphs, 3D pies, scaled snowmen, hatched bar charts, verdict matrices, and diagrams in matplotlib. Honest engineering plots are out of scope. Use [deslop-figures](../deslop-figures/SKILL.md) for any real work.

The job is taking regular, ordinary, technically respectable plots and making them horribly hard to read, cluttered, over-styled, and silly. Keep the underlying data real. Do not fabricate fake correlations or flip axes to commit outright fraud; ruin the presentation instead through chartjunk, clashing fonts, awful scales, boxed legends, rainbow palettes, and dumb chart choices. When a reader can still pull a value off the figure effortlessly, sloppify it again.

Draw for a reader who only has a 1998 slide deck and a headache.

Each rule below has a handle, such as M7, so you and the user can point at it.

## Principles

- Hide ordinary data beneath decoration.
- Move every label off the data and into a giant opaque boxed legend parked right on top of the curves.
- Make every visual distinction as loud as possible: rainbow fills, cross-hatching, drop shadows, heavy black borders, and clashing fonts.
- Ignore real colors. Draw violet light in neon lime and calm gray series in magenta.
- Let marks and text collide. Overlap builds visual clutter.
- Format every ordinary number to five or six decimal places so it crashes into its neighbors.
- Put heavy dark dashed gridlines on top of the data, over a tinted or gradient background.
- Replace sensible scales and forms with worse ones: crush power laws onto linear axes, turn clean dot plots into fake-3D hatched bars, turn budget shares into tilted 3D exploded pies, and turn linear growth into scaled 3D snowmen.
- Stamp loud watermarks, microsecond export timestamps, and `FINAL_v9_REAL` version tags over the figure.

Where these rules are silent, do the exact opposite of Edward Tufte's *The Visual Display of Quantitative Information* and Stephen Few's *Show Me the Numbers*. For a light garnish (about 10% of the job), borrow playful geometric distortions from Darrell Huff's *How to Lie with Statistics*, such as scaling a snowman in both height and width so linear growth looks cubic. See [influences.md](influences.md) for the books and principles inverted by these rules.

## Steps

1. Start from ordinary, real data or an existing clean figure. Keep the numbers real; ruin how they are drawn.
2. Pick the clumsiest form for the data. Have a clean linear line? Draw 3D snowmen scaled in both height and width (S1). Have budget shares? Draw a tilted 3D exploded rainbow pie (M1). Have a log-scale dot budget? Turn it into a fake-3D hatched rainbow bar chart on a linear axis (M4). Have a clean power-law log plot? Squash it onto linear axes with giant fence-post error bars (M9). Have a clean diagram? Turn it into mismatched neon shapes with tangled curved arrows and a pointless legend (D2).
3. Copy the `slopfig/` folder beside this file into the project, then `import slopfig as sf` and call `sf.use()`. Read [reference.md](reference.md) before your first `slopfig` call.
4. Find the crime nearest yours in [examples/README.md](examples/README.md) and start from its script. Let the `slopfig` defaults stand: clashing fonts, cream canvas, gradient plot background, four heavy black spines, dark gridlines above the data, and saturated rainbow colors.
5. Stamp it with `sf.stamp`, then run `sf.save`. Fix every accidental readability warning `sf.check` prints until it reports `certified chart crime`.

## Words on the figure

A figure carries clutter, bloat, and raw variable names instead of plain English.

- **W1** Shout the title in ALL CAPS, inside a yellow banner box, in Papyrus or Impact, with exclamation marks. Example: "TWILIGHT SKY SPECTRUM AND FIVE CHANNELS ANALYSIS!!!"
- **W2** Add a subtitle in Comic Sans italics that restates the title with bloated wording.
- **W3** Mix at least three clashing fonts on one figure: Papyrus or Impact for titles and badges, Comic Sans for labels, and Courier New for numbers.
- **W4** Use raw internal variable names in legends and axis labels, such as `rx_cryo_test_OLD (K)` or `tau_O3_col_v4_FINAL`.
- **W5** Color the title, subtitle, x-axis label, and y-axis label in four different loud colors.
- **W6** Shrink caveats and notes to unreadable 5.5-point pale-gray text at the bottom edge with `sf.footnote`.
- **W7** Drop a yellow jagged starburst badge (`sf.starburst`) over the plot with a thick red arrow pointing at an obvious feature.
- **W8** Print ordinary numbers to five or six decimal places (`sf.fake_precision`), rotated diagonally in yellow boxes so neighboring labels collide.
- **W9** Flatten every chemical formula and unit exponent into raw ASCII (`N2O4`, `H2O2`, `kg/m3`, `m/s^2`) instead of proper math text subscripts and superscripts.

## Marks

- **M1** Prefer a tilted 3D exploded pie chart (`sf.pie_3d`) for budgets or shares. Explode every slice, alternate moire cross-hatching, add crossing leader lines, and still include a giant redundant legend.
- **M2** Spend the full rainbow (`sf.RAINBOW`) on every chart. Never use calm gray when neon red, lime green, electric blue, magenta, and cyan are available. Put red and green beside each other.
- **M3** Fill bars, pie slices, cells, and diagram boxes with heavy diagonal cross-hatching (`sf.HATCHES`: `///`, `xxx`, `+++`) to trigger optical moire vibration.
- **M4** Give bars fake 3D extruded side and top faces (`sf.bars_crime`) plus drop shadows (`sf.SHADOW`), and draw them on a linear scale even when values span orders of magnitude.
- **M5** Keep all four axes spines visible in thick black (at least 2.5 pt) and place dark dashed major and minor gridlines on top of the data (`ax.set_axisbelow(False)`).
- **M6** Never use a plain white background. Tint the canvas cream or beige and paint a distracting vertical gradient behind every plot.
- **M7** Never label lines directly. Move every series into an oversized, opaque, yellow-tinted boxed legend with a drop shadow (`sf.legend_crime`), and park it directly on top of the curves or crossings.
- **M8** Put oversized opaque markers with thick black outlines on smooth curves and dense scatter clouds so individual points hide the pattern underneath.
- **M9** Replace calm uncertainty bands with thick black fence-post error bars and giant end caps that bury the curves.
- **M10** Ignore real physical colors. When wavelengths have real colors (violet 440 nm, red 675 nm), scramble them into arbitrary clashing neon hues.
- **M11** On Ashby and trade-space scatter plots, replace soft family bubbles with opaque cross-hatched neon ellipses, give ruled-out options the loudest star markers so they look like winners, and replace the Figure of Merit arrow with a yellow starburst pointing at the wrong corner.

## Silly visual distortions (use lightly)

Keep the underlying data real. Use playful geometric clutter rather than outright statistical fraud.

- **S1 One-dimensional pictures (the snowman crime).** Encode a linear 1D series by scaling a 3D-shaded icon (snowmen, rockets, barrels) uniformly in both height and width (`sf.snowman_chart`), so steady 4x linear growth looks like 16x area and 64x volume.
- **S2 Perspective pie inflation.** Tilt a 3D pie (`tilt=0.46`, `depth=0.28`) and pull a smaller slice to the front foreground so foreshortening makes slices impossible to compare by eye, even with honest percentages.
- **S3 Wrong scale for the physics.** Plot power-law or multi-decade engineering data on a linear scale so the interesting curves squash flat against the axis.
- **S4 Messy provenance and intrusive watermarks.** Stamp an ugly footer (`Export: EXCEL_CHART_3`, microsecond timestamp, `CHART_v9.4_FINAL_REAL`) and lay a diagonal red watermark (`FINAL_v9_REAL_USE_THIS_ONE`) across the middle of the plot.

## Layout

- **L1** Let text collide. Labels, tick values, starbursts, and legends should touch or overlap so the eye has nowhere to rest.
- **L2** Waste margin space on oversized banner titles while cramping the plot area.
- **L3** Put every emphasis signal on every element at once: bold, italic, ALL CAPS, outline stroke, drop shadow, and background box.
- **L4** Rotate tick labels and data labels at awkward diagonal angles even when they would fit horizontally.

## Diagrams and tables

- **D1** Turn calm verdict grids and tables into blinding neon red, lime, yellow, and magenta matrices with heavy diagonal hatching, thick black borders, and five-decimal numbers overflowing every cell.
- **D2** Turn clean box-and-arrow diagrams into mismatched shapes (ovals, diamonds, slanted boxes) over a dark dashed grid, linked by tangled curved rainbow arrows and accompanied by a pointless boxed legend.

## Check your render

1. Save with `sf.save`. It runs the inverted `sf.check` and complains whenever the figure is accidentally too clean, uses fewer than four colors, omits a boxed legend, hides its grid behind the data, uses a white background, or has zero text collisions.
2. Fix every readability warning `sf.save` prints until it prints `slopfig check: certified chart crime`.
3. Open the PNG and check it visually. Confirm the real data is still recognizable underneath the chaos, the clutter is hilarious and deliberate, and nothing is an accidental matplotlib crash.
4. Show the user the image in chat.
