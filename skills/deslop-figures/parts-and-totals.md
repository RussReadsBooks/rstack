# Parts and totals

A budget splits a total into parts: an error, noise, mass, power, link, or cost budget. Some budgets plan the parts ahead, and some report where a total was found to come from. This page covers both. Title a figure of the second kind by its sources, as in "Heat Sources of the Battery Pack".

Every figure of a budget is open to **partition dependence**. How finely someone cuts the total changes how the figure reads, though nothing real changed. Here is one 21 kg machine, listed two ways.

| The frame listed whole | The frame listed as its parts |
|---|---|
| 1. Frame, 10 kg | 1. Battery, 6 kg |
| 2. Battery, 6 kg | 2. Motor, 5 kg |
| 3. Motor, 5 kg | 3. Frame base, 4.5 kg |
| | 4. Frame lid, 3.5 kg |
| | 5. Frame fasteners, 2 kg |

On the left, the frame is the heaviest part by far. On the right, the battery is, and the frame's pieces rank third, fourth, and fifth. It is the same machine, and it weighs 21 kg both ways.

The total is the one number a re-cut cannot move, so the total decides between designs. The parts show where to attack a design.

## Rules

- **T1** Lead with the total. Draw it on the same scale as its parts, as the first row or the heaviest mark.
- **T2** Account for the whole. When parts are left out, add a row for the rest, say how many parts it holds, as in "Rest, 12 terms", and draw it as heavy as the other parts. The largest parts alone, with no total and no rest, are not a budget.
- **T3** Compare designs by their totals. Compare parts across designs only when every design is cut the same way, such as by the kinds the project's glossary defines. A design's largest part and a part's share both change when a part is split, so neither one ranks designs.
- **T4** Say how the parts combine, in the footnote: "Parts add to the total." or "Terms add in quadrature."
- **T5** Use dots on one shared scale, on a log scale when the values span more than ten times. When the reader needs the exact values more than the comparison, use a table with data bars.
- **T6** Give the same part the same name in every budget. When the project's budgets name one part two ways, draw one name and tell the user which names you merged.
- **T7** Keep the project's cut. Draw the parts as the project's budget lists them. Never split or merge parts to change how a figure looks.

## Forms

- For one design, the rows run from the top: the total in bold with the heaviest dot, the largest parts in order, then the rest. `fs.row_axis` makes the rows, and `fs.row_guides` draws a faint line from each label to its dot. Pass the total's row as `bold` to both, so its label, line, and dot are all heavier. Model: [examples/10-noise-sources](examples/10-noise-sources/figure.png).
- For several designs, give each design one lane. The total is a heavy tick with its number, and each kind is a dot in the lane, named once in the top lane. `fs.row_guides` draws the faint lines between lanes. Model: [examples/11-noise-by-kind](examples/11-noise-by-kind/figure.png).
- For a total with a limit, such as a launch mass, draw the limit as the red failure line, and add a row for the margin.

Each model's folder holds the script that draws it.
