# Before and after

A reader should know what a figure is about in one second, and draw a sound conclusion in the next. The [deslop-figures](../skills/deslop-figures/SKILL.md) skill is the first Edward Tufte-inspired agent skill on GitHub that bundles IBM Plex Sans fonts, a drop-in matplotlib library (`deslopfig`), and an automated render checker (`fs.check`). It redraws matplotlib plots, data-bar tables, and box-and-arrow diagrams using Edward Tufte's data-ink principles, dot plots over bar charts, direct labeling, and chart-honesty rules. Each pair shows a figure as an AI agent first drew it, and the same data redrawn by the skill. See [influences.md](../skills/deslop-figures/influences.md) for the full reading list.

## 1. Sky spectrum and channels

The legend is gone. Each channel is a bar in the color of the light it passes, and each absorber is named on the curve.

![Before in red, after in green](pairs/01-sky-spectrum.png)

## 2. Four sky spectra

Each curve is named on the plot in its own color, with its conditions in plain words. The two channels are marked, and the legend is gone.

![Before in red, after in green](pairs/02-four-sky-spectra.png)

## 3. Absorbers by gas

Seven gases share one plot. Each is named beside its curve in its own color, and the legend with its citations left the figure.

![Before in red, after in green](pairs/03-absorbers-by-gas.png)

## 4. Shadow height

The ceiling is the comparison, so each line gets a dot and a number where it crosses. The lines are named at their ends, and the legend's settings are gone.

![Before in red, after in green](pairs/04-shadow-height.png)

## 5. Absorbers and filters

Two plots share the wavelength axis. Absorbers are named on their curves, and the strip of filters is named in a pale box.

![Before in red, after in green](pairs/05-absorbers-and-filters.png)

## 6. Receiver noise

The title names the subject and stops claiming the result. The requirement is a named line with a dot and a number at each crossing, the error bars are bands, and the method details left the figure.

![Before in red, after in green](pairs/06-receiver-noise.png)

## 7. Aerosol retrieval

Three plots run from raw to derived: the signal, its sensitivity and the profile. Each line is named beside it, and the statistics in the titles are gone.

![Before in red, after in green](pairs/07-aerosol-retrieval.png)

## 8. Model against measurement

Four plots became two on one scale. Zero is the axis, each site's mean is a line with its number, and the criterion is drawn.

![Before in red, after in green](pairs/08-model-against-measurement.png)

## 9. Six channel concepts

Bars became dots on one shared log scale. A red line marks where a retrieval is no better than noise, and each panel shows its goal.

![Before in red, after in green](pairs/09-six-channel-concepts.png)

## 10. Noise sources of one receiver

One design's noise, split into its sources. The total leads on the same scale as its parts, and a row for the rest accounts for the whole.

![After](../skills/deslop-figures/examples/10-noise-sources/figure.png)

## 11. Three receiver concepts by kind

Several designs compared by their totals. Each kind of noise is a dot in the design's lane.

![After](../skills/deslop-figures/examples/11-noise-by-kind/figure.png)

## 12. Verdict grid

Four calm colors with a swatch key replace red and green hatching. Rows have plain names, and each cell keeps its number.

![Before in red, after in green](pairs/12-verdict-grid.png)

## 13. Six receiver options

A table with data bars. Every row is the same kind of thing, so each column reads down the page.

![After](../skills/deslop-figures/examples/13-receiver-table/figure.png)

## 14. Measurement to data product

A box-and-arrow diagram, with a noun on each arrow for what is handed over.

![After](../skills/deslop-figures/examples/14-data-product-diagram/figure.png)

## 15. Rocket propellants Ashby plot

Soft family domains (`fs.domain`) replace the legend, ruled-out hypergolics become crosses, and a `Figure of Merit` arrow points along the diagonal. Original source graph from Christopher Kalitin ([@ckalitin](https://x.com/CKalitin)) as inspiration for creating the Ashby plot / trade-space scatter type.

![Before in red, after in green](pairs/15-propellant-trade-space.png)

## 16. Battery trade space Ashby plot

A dense log-log Ashby plot with soft family domains, a named physical-limit pulse regime (`fs.region`), half-decade log ticks, dotted rings for caveat ratings, and a contour-aligned `Figure of Merit` arrow. Original source graph from Christopher Kalitin ([@ckalitin](https://x.com/CKalitin)) as inspiration for creating the Ashby plot / trade-space scatter type.

![Before in red, after in green](pairs/16-battery-trade-space.png)
