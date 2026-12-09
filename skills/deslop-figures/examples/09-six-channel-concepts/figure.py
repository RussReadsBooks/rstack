"""A grid of dot plots on one shared log scale, with a red failure line and a goal in each panel."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
from matplotlib.ticker import FixedLocator, FuncFormatter, LogLocator, NullFormatter

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data.json").read_text())
SCALES, GOALS = DATA["scales"], DATA["goals"]
ROWS = {(r["product"], r["sky"], r["concept"]): r for r in DATA["rows"]}
CONCEPTS = [f"concept-{i}" for i in range(1, 7)]
NAMES = ["1 water channel", "2 water channels", "7 water channels", "7 temperature channels",
         "2 water + 7 temperature", "7 water + 7 temperature"]
# (panel name, code, parts averaged, unit of the goal)
GROUPS = [("Precipitable Water", "P1", ["P1"], "mm"), ("Liquid Water Path", "P2", ["P2"], r"g/m$^2$"),
          ("Vapor Below 1 km", "P3", ["P3_below"], None), ("Vapor Above 1 km", "P3", ["P3_above"], None),
          ("Temperature", "P4", [f"P4_{i}" for i in range(8)], "K"), ("Inversion Height", "P5", ["P5"], "m")]
SKY = {"clear": (fs.GROUPS["blue"][0], -0.2), "cloudy": (fs.GROUPS["orange"][0], 0.2)}
XLIM = (0.03, 2.0)


def stats(parts, sky, concept):
    rs = [ROWS[(p, sky, concept)] for p in parts]
    value = np.mean([r["rms_error"] / SCALES[p] for r, p in zip(rs, parts)])
    spread = np.mean([r["rms_error_noise_spread"] / SCALES[p] for r, p in zip(rs, parts)])
    credited = np.mean([bool(r["credited"]) for r in rs]) >= 0.5
    return value, spread, credited


def two_tone(fig, ax, y, name, code, pad_pt=6):
    """Row label: name in ink, code in gray parentheses, right-aligned to the left of the axes."""
    r = fig.canvas.get_renderer()
    c = ax.annotate(f"({code})", xy=(0, y), xycoords=("axes fraction", "data"), xytext=(-pad_pt, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=fs.T_TICK, color=fs.UNIT)
    w = c.get_window_extent(r).width * 72 / fig.dpi
    ax.annotate(name, xy=(0, y), xycoords=("axes fraction", "data"), xytext=(-pad_pt - w - 3, 0),
                textcoords="offset points", ha="right", va="center", fontsize=fs.T_TICK, color=fs.INK)


LANE = 15.0  # points: height of one lane of labels above a plot
TITLE_UP = 2 * LANE + 9  # points from the top of the plot to the panel name


def panel_title(fig, ax, name, code):
    """Panel name above the two label lanes."""
    y = 1 + TITLE_UP / (ax.get_position().height * fig.get_figheight() * 72)
    fs.name_code(ax, 0, y, name, code, va="bottom", fontsize=fs.T_PANEL, bold=True, transform=ax.transAxes)


RED = fs.RED  # the line a retrieval must stay left of


def flag(fig, ax, x, text, lane, dashes, color=None, lw=1.0):
    """Carry a reference line up out of the plot into its own lane, and name it there."""
    color = color or fs.MUTED
    up = (lane + 1) * LANE - 2
    frac = up / (ax.get_position().height * fig.get_figheight() * 72)
    ax.plot([x, x], [1, 1 + frac], transform=ax.get_xaxis_transform(), color=color, lw=lw, ls=dashes,
            clip_on=False, zorder=1)
    ax.annotate(text, xy=(x, 1), xycoords=ax.get_xaxis_transform(), xytext=(-4, lane * LANE + 3),
                textcoords="offset points", ha="right", va="bottom", fontsize=fs.T_SMALL, color=color,
                annotation_clip=False)


def main():
    fs.use()
    W = fs.WIDTH
    left, right, gap_x = 2.12, 0.18, 0.2
    top, bottom, gap_y, ph = 1.33 + fs.BYLINE_ROOM, 1.17, 1.07, 1.55  # top and gap_y leave two lanes of labels over each plot
    pw = (W - left - right - 2 * gap_x) / 3
    H = top + bottom + 2 * ph + gap_y
    fig = fs.plt.figure(figsize=(W, H))
    axes = []
    for i in range(6):
        row, col = divmod(i, 3)
        x0 = left + col * (pw + gap_x)
        y0 = bottom + (1 - row) * (ph + gap_y)
        ax = fig.add_axes((x0 / W, y0 / H, pw / W, ph / H), sharex=axes[0] if axes else None,
                          sharey=axes[0] if axes else None)
        axes.append(ax)
    for ax in axes:
        fs.log_axes(ax, x=True, y=False)
        ax.xaxis.set_major_locator(FixedLocator([0.1, 0.3, 1]))  # half decades: evenly spaced, and they do not touch
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        ax.xaxis.set_minor_locator(LogLocator(base=10, subs=np.arange(2, 10) * 0.1, numticks=15))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xlim(*XLIM)
        ax.set_ylim(5.55, -0.55)
        ax.set_yticks(range(6))
        ax.tick_params(axis="y", which="both", length=0, labelleft=False)
        ax.yaxis.set_minor_locator(FixedLocator([]))
        ax.grid(False, axis="y", which="both")
    fig.canvas.draw()

    for i, (ax, (name, code, parts, unit)) in enumerate(zip(axes, GROUPS)):
        # Every panel names both of its reference lines, each in its own lane above the plot.
        ax.axvline(1.0, **fs.FAILURE)
        flag(fig, ax, 1.0, "Natural variability", 1, fs.FAILURE["ls"], color=RED, lw=fs.FAILURE["lw"])
        goal = GOALS.get(parts[0])
        if goal:
            g = np.mean([GOALS[p] / SCALES[p] for p in parts])
            ax.axvline(g, **fs.GOAL)
            flag(fig, ax, g, f"Goal {goal:g} {unit}", 0, (0, (2, 2)))
        for k, concept in enumerate(CONCEPTS):
            for sky, (color, dy) in SKY.items():
                v, s, credited = stats(parts, sky, concept)
                y = k + dy
                ax.plot([max(v - s, XLIM[0]), v + s], [y, y], color=color, lw=1.4, alpha=0.45, zorder=3,
                        solid_capstyle="butt")
                ax.plot([v], [y], marker="o", ms=6, ls="none", zorder=4, mec=color, mew=1.4,
                        mfc=color if credited else "white")
        panel_title(fig, ax, name, code)
        if i % 3 == 0:
            for k, n in enumerate(NAMES):
                two_tone(fig, ax, k, n, CONCEPTS[k].split("-")[1])
    # direct labels for the two skies and the yardstick, once, in the first panel
    a0 = axes[0]
    for sky, text in (("clear", "Clear"), ("cloudy", "Cloudy")):
        v, s, _ = stats(["P1"], sky, "concept-4")
        fs.label(a0, (v - s) / 1.2, 3 + SKY[sky][1] * 2.1, text, color=SKY[sky][0], fontsize=fs.T_SMALL, ha="right")
    fs.axis_labels(axes[3], x=("Error / Natural Variability", None), span=axes[3:])
    note = fs.footnote(fig, "Hollow dots: over half the answer comes from the prior, so it is not credited. Lines show the spread over 10 noise draws.")
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    x_left = min(t.get_window_extent(r).x0 for t in axes[0].texts)  # the row labels
    note.set_x(x_left / fig.bbox.width)
    fs.title(fig, "Retrieval Error of Six Channel Concepts")
    fs.byline(fig, "A retrieval right of the red line is random noise")
    fs.stamp(fig, version=VERSION, basis="RETRIEVED", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
