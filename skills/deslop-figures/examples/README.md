# Model figures

Sixteen figures drawn with this skill. Each folder holds the picture, `figure.png`, and the script that draws it, `figure.py`. Some also hold the numbers the script reads.

Before you draw, find the model nearest your figure, open its picture, and start from its script.

| Figure | A model of |
|---|---|
| [01-sky-spectrum](01-sky-spectrum/figure.png) | One jagged curve with bands across it: a sky spectrum and the channels that sample it, each bar in the color of the light it passes. |
| [02-four-sky-spectra](02-four-sky-spectra/figure.png) | A few curves compared on one log scale, each named on the plot, with two marked positions. |
| [03-absorbers-by-gas](03-absorbers-by-gas/figure.png) | Many curves on a log scale, each named on the plot in its own color. |
| [04-shadow-height](04-shadow-height/figure.png) | Lines crossing a limit, with a dot and a number at each crossing and the line names fanned out at the ends. |
| [05-absorbers-and-filters](05-absorbers-and-filters/figure.png) | Two stacked plots that share an axis: curves above, and a strip of marks below with its name in a pale box. |
| [06-receiver-noise](06-receiver-noise/figure.png) | Curves with uncertainty bands, a requirement and its crossings, and the conclusion note the user asked for. |
| [07-aerosol-retrieval](07-aerosol-retrieval/figure.png) | Three plots on one page, raw to derived: a measured signal, where it carries information, and the retrieved profile. |
| [08-model-against-measurement](08-model-against-measurement/figure.png) | A cloud of points around zero in two panels on one scale, with mean lines and a criterion. |
| [09-six-channel-concepts](09-six-channel-concepts/figure.png) | A grid of dot plots on one shared log scale, with a red failure line and a goal in each panel. |
| [10-noise-sources](10-noise-sources/figure.png) | One design's total split into its sources: the total leads, the largest parts follow, and the rest accounts for the whole. |
| [11-noise-by-kind](11-noise-by-kind/figure.png) | Several designs' budgets: each total is a heavy tick, and each kind is a dot in the design's lane. |
| [12-verdict-grid](12-verdict-grid/figure.png) | A grid of colored cells with a swatch key: verdicts for six concepts against their goals. |
| [13-receiver-table](13-receiver-table/figure.png) | A table with data bars. Every row is the same kind of thing, so each column reads down the page. |
| [14-data-product-diagram](14-data-product-diagram/figure.png) | A box-and-arrow diagram: three stages, with a noun on each arrow. |
| [15-propellant-trade-space](15-propellant-trade-space/figure.png) | An Ashby plot (trade-space scatter diagram) of ~15 options across two metrics: families enclosed in soft `fs.domain` bubbles, ruled-out references marked with crosses, and a `fs.merit_arrow` aligned to the corner diagonal. |
| [16-battery-trade-space](16-battery-trade-space/figure.png) | A dense log-log Ashby plot (trade-space scatter diagram) with `fs.domain` family bubbles, a named physical-limit `fs.region`, half-decade log ticks, diagonal contours, caveat options in dashed pale rings, and a `fs.merit_arrow` parallel to the contours. |

Original source graphs for `15-propellant-trade-space` and `16-battery-trade-space` came from Christopher Kalitin ([@ckalitin](https://x.com/CKalitin)) as inspiration for creating the Ashby plot / trade-space scatter diagram type.

`python examples/run.py` redraws every figure and prints what the check finds. Run it after any change to `deslopfig`.
