"""Two stacked plots that share an axis: curves above, and a strip of marks below with its name in a pale box."""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent
MIN_BAR = 5.0  # nm: narrowest bar drawn, so 1 nm filters show at 7.2 in

d = np.load(HERE / "data.npz")
lam = d["lam"]
ladder = {int(n): r for n, r in json.loads((HERE / "data.json").read_text())["ladder"].items()}
rungs = sorted(ladder)


def wavelength_rgb(nm):
    """Approximate color of light at nm; None outside the visible (no real color)."""
    if nm < 380 or nm > 700:
        return None
    if nm < 440:
        r, g, b = -(nm - 440) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, -(nm - 510) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, -(nm - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    return (r * 0.85, g * 0.85, b * 0.85)


def main():
    fs.use()
    # ---------------------------------------------------------------- canvas: two stacked plots, shared x, own y
    W, H = fs.WIDTH, 6.17 + fs.BYLINE_ROOM  # the top plot is 1.35 in tall, down from 2.25
    left, right, top, bottom = 0.9, 1.25, 0.82 + fs.BYLINE_ROOM, 1.2  # top shrank when the numbers above the plot went  # room for the footnote under the axis label
    gap = 0.18
    h_spec, h_lad = 1.35, H - top - bottom - gap - 1.35
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes((left / W, (bottom + h_lad + gap) / H, (W - left - right) / W, h_spec / H))
    bx = fig.add_axes((left / W, bottom / H, (W - left - right) / W, h_lad / H), sharex=ax)
    ax.tick_params(axis="x", which="both", labelbottom=False)

    # ---------------------------------------------------------------- top: what absorbs
    fs.log_axes(ax, x=False)
    ax.set_xlim(380, 1700)
    ax.set_ylim(1e-4, 3)
    lines = -np.log(np.clip(np.convolve(d["base"], np.ones(10) / 10, mode="same"), 1e-6, 1.0))
    ax.fill_between(lam, 1e-5, np.clip(lines, 1e-5, None), color=fs.GRAY_PALE, lw=0, zorder=1)
    blue, gold, violet, orange = (fs.GROUPS[k][0] for k in ("blue", "gold", "violet", "orange"))
    ax.plot(lam, d["rayleigh"], color=blue, lw=1.5, zorder=3)
    ax.plot(lam, d["ozone"], color=gold, lw=1.2, zorder=3)
    ax.plot(lam, d["no2"], color=violet, lw=0.9, zorder=3)
    ax.plot(lam, d["aerosol"], color=orange, lw=1.5, zorder=3)
    ax.plot(lam, d["aerosol_heavy"], color=orange, lw=1.3, ls=(0, (5, 3)), zorder=3)
    fs.label_ends(ax, [(d["rayleigh"][-1], "Rayleigh", blue), (d["aerosol"][-1], "Aerosol", orange),
                       (d["aerosol_heavy"][-1], "Aerosol ×10", orange)])
    i_o3 = int(np.argmax(d["ozone"]))
    fs.label(ax, 735, 0.45, "Ozone", gold)
    fs.label(ax, 520, 0.0035, "NO$_2$", violet)
    fs.label(ax, 1100, 2.2e-4, "Water, oxygen, CO$_2$, methane lines", fs.MUTED, fontsize=fs.T_SMALL)
    # The paired imager's six filter wavelengths (d["imager"]: 440 to 1550 nm) were drawn here as dotted lines.
    # They are left out: unnamed, they read as stray marks.
    fs.axis_labels(ax, y="Slant Optical Depth")

    # ---------------------------------------------------------------- bottom: the ladder
    bx.set_ylim(len(rungs) + 0.6, -0.7)
    bx.set_yticks(range(0, len(rungs) + 1), [""] + [str(n) for n in rungs])
    bx.yaxis.set_minor_locator(plt.NullLocator())
    bx.grid(False, axis="y", which="both")
    bx.grid(True, axis="x", which="major", color=fs.GRID, lw=0.8, zorder=0)
    bx.grid(True, axis="x", which="minor", color=fs.GRID_MINOR, lw=0.5, zorder=0)
    bx.plot(d["cand_cwl"], np.zeros(d["cand_cwl"].size), "|", color=fs.GRAY, ms=7, mew=0.5)
    for n in rungs:
        for c, w, _ in ladder[n]["filters"]:
            shown = max(w, MIN_BAR)
            bx.add_patch(Rectangle((c - shown / 2, n - 0.34), shown, 0.68, lw=0, zorder=3,
                                   fc=fs.wavelength_color(c), alpha=0.8))
    # Name the strip of catalog ticks on the figure, in a small pale box under it.
    bx.text(1690, 1.45, "Available stock notch filters", ha="right", va="center", fontsize=fs.T_SMALL, color=fs.MUTED,
            zorder=8, bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.2", fc=(1, 1, 1, 0.92), ec="#aab0b9", lw=0.8))
    fs.axis_labels(bx, x=("Wavelength", "nm"), y="Channels")

    fs.title(fig, "Absorbers and the Filters Chosen for Each Channel Count")
    fs.byline(fig, "For 1 to 14 channels, the stock filters that meet the largest share of the goals")
    fs.footnote(fig, "One case: tropics, 20 km tangent height. Bars are at least 5 nm wide so narrow filters show.")
    fs.stamp(fig, version=VERSION, basis="REPORTED", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
