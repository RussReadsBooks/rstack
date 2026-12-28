# slopfig reference

The mechanics for [SKILL.md](SKILL.md). [examples/README.md](examples/README.md) lists eleven before-and-after pairs, each taking an ordinary respectable plot and sloppifying it with `slopfig`. Start from the script nearest the figure you want to ruin.

## A whole chart crime

```python
import slopfig as sf

sf.use()                                   # clashing fonts and garish style, once
fig, ax = sf.figure(bg="gradient")         # heavy box frame, dark grid on top, gradient bg

cats = ["Total", "Amplifier", "Sky", "Feed loss", "Mixer", "Quantization"]
vals = [0.085, 0.062, 0.041, 0.030, 0.022, 0.012]
sf.bars_crime(ax, range(len(cats)), vals, labels=cats, suffix=" K", decimals=5)

sf.legend_crime(ax, loc="upper right", title="NOISE_TERMS_KEY")
sf.starburst(ax, 0.42, 0.72, "BIGGEST BAR!\n0.08500 K!", xy=(0.0, 0.085))
sf.axis_labels(ax, x="NOISE_SOURCE_ID", y="Noise_Kelvin_Raw (K)")
sf.title(fig, "CRYOGENIC RECEIVER NOISE SOURCES BREAKDOWN!!!")
sf.subtitle(fig, "Full linear 3D rainbow bar representation of quadrature budget terms")
sf.footnote(fig, "Linear scale makes small terms hard to read; terms add in quadrature.")
sf.stamp(fig, version="9.4_FINAL_REAL", basis="EXCEL_CHART_3", watermark="FINAL_v9_REAL_USE_THIS_ONE")
sf.save(fig, "figures/noise_crime")        # writes .png and .svg, checks for accidental clarity
```

## The style sheet

`slopfig/slopfig.mplstyle` sets the cream figure canvas, tinted plot area, all four heavy black spines, dark dashed gridlines on top of the data, saturated rainbow color cycle, thick lines, oversized markers, and an opaque yellow boxed legend with a drop shadow. `sf.use()` loads it and picks three clashing fonts from the system (`Papyrus` or `Impact`, `Comic Sans MS` or `Chalkboard SE`, and `Courier New` or `Times New Roman`), falling back to `DejaVu` fonts where those are absent.

## Canvases

| Call | Gives you |
|---|---|
| `sf.figure(height=5.2, bg="gradient", facecolor=sf.CREAM)` | One cluttered plot with four thick black spines, dark dashed gridlines drawn over the data, and a background fill (`"gradient"`, `"beige"`, `"mint"`, or `"yellow"`). |
| `sf.canvas(height=5.4, facecolor=sf.CREAM)` | A garish framed canvas for 3D pies, verdict matrices, and cluttered diagrams. |

## Words and chartjunk

| Call | Does |
|---|---|
| `sf.title(fig, text, color="#cc0000", box=True)` | ALL CAPS shouting title in Papyrus or Impact, inside a yellow banner box. |
| `sf.subtitle(fig, text, color="#0000aa")` | Clashing Comic Sans italic subtitle that repeats the title. |
| `sf.axis_labels(ax, x, y)` | Bold x and y labels in different colors and different fonts. |
| `sf.starburst(ax, x, y, text, xy=None)` | Jagged yellow-and-red promotional starburst badge with drop shadow and optional thick red arrow. |
| `sf.legend_crime(ax, loc="center", title="DATA SERIES KEY")` | Giant opaque yellow boxed legend with drop shadow parked over the data. |
| `sf.footnote(fig, text)` | Microscopic 5.5-point pale-gray fine print at the bottom edge. |
| `sf.fake_precision(val, decimals=6, suffix="")` | Formats an ordinary number with absurd trailing decimal places. |

## Plotters and effects

| Call or constant | Does |
|---|---|
| `sf.bars_crime(ax, x, values, labels=None, hatches=True, fake_3d=True, decimals=5)` | Rainbow cross-hatched fake-3D extruded bars with drop shadows and colliding rotated 5-decimal labels. |
| `sf.snowman_chart(ax, categories, values, unit="", show_cube_claim=True)` | Draws 3D-shaded snowmen scaled linearly in both height and width so linear growth looks quadratic in area and cubic in volume. |
| `sf.pie_3d(ax, values, labels, explode=None, tilt=0.50, depth=0.24)` | Tilted 3D extruded exploded rainbow pie chart with moire hatching, crossing leader lines, and a redundant legend. |
| `sf.RAINBOW`, `sf.HATCHES`, `sf.SHADOW`, `sf.LINE_SHADOW` | Saturated rainbow colors, optical-moire cross-hatch patterns, and patch/line drop shadow path effects. |

## Status, checks, and saving

| Call | Does |
|---|---|
| `sf.stamp(fig, version="9.4_FINAL_REAL", basis="EXCEL_CHART_3", watermark=None)` | Stamps a bloated export footer with microsecond timestamp, bogus version string, and optional diagonal red watermark. |
| `sf.check(fig)` | Inverted quality checker. Flags accidental readability: fewer than 4 colors, no boxed legend, zero colliding text, an open frame, gridlines behind the data, a white background, or a missing messy footer stamp. |
| `sf.save(fig, path)` | Runs `check`, writes PNG (200 dpi) and SVG, and prints every readability warning or `slopfig check: certified chart crime`. |
