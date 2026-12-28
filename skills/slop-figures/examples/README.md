# Before and after: eleven chart crimes

Eleven ordinary, respectable matplotlib figures drawn with [deslop-figures](../../deslop-figures/SKILL.md) on the left, and the exact same real data sloppified with [slop-figures](../SKILL.md) on the right by systematically inverting Edward Tufte's data-ink principles, Michael Ashby's trade-space plots, Stephen Few's dot plots and tables, and direct labeling. Each folder holds `figure.png` and the script that draws it, `figure.py`. See [influences.md](../influences.md) for the full reading list of books inverted by the skill.

## 1. Linear sales growth to scaled 3D snowmen

Linear growth of 10 million units per year (`10, 20, 30, 40`), drawn honestly on the left and scaled in both height and width as 3D snowmen on the right so a 4x gain looks like a 64x cubic explosion.

![Honest linear growth beside scaled snowmen](pairs/01-snowman-pair.png)

## 2. Sorted budget shares to tilted 3D exploded rainbow pie

Eight budget categories summing honestly to 100% on the left, versus a tilted 3D exploded rainbow pie with moire hatching, crossing leader lines, and a redundant legend on the right.

![Honest sorted budget shares beside 3D exploded pie](pairs/02-budget-3d-pie-pair.png)

## 3. Twilight sky spectrum and five channels

Real wavelength colors and direct gas labels on the left, versus scrambled neon hatched bands, giant circle markers hiding the absorption notches, colliding 4-decimal numbers, and a giant boxed legend on the right.

![Clean sky spectrum beside sloppified sky spectrum](pairs/03-sky-spectrum-pair.png)

## 4. Atmospheric absorbers by gas

Seven absorbing gases labeled directly on the left, versus thick clashing rainbow curves with oversized markers and a two-column opaque yellow legend parked over the middle of the plot on the right.

![Clean seven-gas plot beside rainbow spaghetti](pairs/04-absorbers-by-gas-pair.png)

## 5. Height of the Earth's shadow overhead

Clean curves with fanned end labels and marked ceiling crossings on the left, versus caterpillar-thick rainbow markers, a giant boxed legend covering the first two crossings, and rotated 5-decimal labels on the right.

![Clean shadow height plot beside cluttered shadow height plot](pairs/05-shadow-height-pair.png)

## 6. Noise of three receiver concepts

Log axes with translucent uncertainty bands and labeled crossings on the left, versus a linear scale that squashes the two best receivers into the bottom edge, giant fence-post error bars, and a centered legend on the right.

![Clean receiver noise beside sloppified receiver noise](pairs/06-receiver-noise-pair.png)

## 7. Forward model against a real radiometer

Two clean panels with translucent point clouds on one shared scale on the left, versus all four series dumped into one plot with giant opaque markers, thick dashed grids, and colliding 5-decimal mean labels on the right.

![Clean model comparison beside opaque merged scatter cloud](pairs/07-model-measurement-pair.png)

## 8. Noise sources of the cryogenic receiver

A sorted log-scale dot budget on the left, versus a linear cross-hatched fake-3D rainbow bar chart with rotated 5-decimal boxes and a redundant legend on the right.

![Clean noise dot budget beside fake-3D rainbow bars](pairs/08-noise-budget-bars-pair.png)

## 9. Six radiometer concepts against their product goals

Four calm verdict fills with rounded numbers on the left, versus blinding neon green, red, yellow, and magenta hatched cells with 4-decimal values overflowing every cell border on the right.

![Calm verdict grid beside blinding neon hatched matrix](pairs/09-verdict-grid-pair.png)

## 10. From measurement to data product

Three calm boxes and two straight arrows on the left, versus a neon lime oval, hot-pink diamond, electric-cyan hatched rectangle, dark dashed grid, swooping curved arrows, and a pointless flowchart legend on the right.

![Clean three-stage diagram beside clipart flowchart](pairs/10-data-diagram-pair.png)

## 11. Rocket propellants: specific impulse and bulk density

Soft Ashby family domains, ruled-out crosses for hypergolics, proper math text, and a calm Figure of Merit arrow on the left, versus opaque cross-hatched neon ellipses, star markers for ruled-out hypergolics, flat-text `N2O4` and `kg/m3` labels in colliding yellow boxes, a giant boxed legend, and a yellow starburst pointing at a hypergolic on the right.

![Clean Rocket Propellants Ashby plot beside sloppified propellant trade space](pairs/11-propellant-trade-space-pair.png)

## Scripts

| Pair | Source data | Slop script |
|---|---|---|
| 01 | Linear annual sales (`10, 20, 30, 40`) | [01-snowman-growth/figure.py](01-snowman-growth/figure.py) |
| 02 | Eight FY26 budget shares (100% total) | [02-budget-3d-pie/figure.py](02-budget-3d-pie/figure.py) |
| 03 | `deslop-figures` example 01 (sky spectrum) | [03-sky-spectrum-slop/figure.py](03-sky-spectrum-slop/figure.py) |
| 04 | `deslop-figures` example 03 (absorbers by gas) | [04-absorbers-by-gas-slop/figure.py](04-absorbers-by-gas-slop/figure.py) |
| 05 | `deslop-figures` example 04 (shadow height) | [05-shadow-height-slop/figure.py](05-shadow-height-slop/figure.py) |
| 06 | `deslop-figures` example 06 (receiver noise) | [06-receiver-noise-slop/figure.py](06-receiver-noise-slop/figure.py) |
| 07 | `deslop-figures` example 08 (model vs measurement) | [07-model-measurement-slop/figure.py](07-model-measurement-slop/figure.py) |
| 08 | `deslop-figures` example 10 (noise sources) | [08-noise-budget-bars-slop/figure.py](08-noise-budget-bars-slop/figure.py) |
| 09 | `deslop-figures` example 12 (verdict grid) | [09-verdict-grid-slop/figure.py](09-verdict-grid-slop/figure.py) |
| 10 | `deslop-figures` example 14 (data product diagram) | [10-data-diagram-slop/figure.py](10-data-diagram-slop/figure.py) |
| 11 | `deslop-figures` example 15 (rocket propellants) | [11-propellant-trade-space-slop/figure.py](11-propellant-trade-space-slop/figure.py) |

Rebuild every crime and all eleven pairs:

```bash
uv run --with matplotlib --with pillow python skills/slop-figures/examples/run.py
uv run --with matplotlib --with pillow python skills/slop-figures/examples/make_pairs.py
```
