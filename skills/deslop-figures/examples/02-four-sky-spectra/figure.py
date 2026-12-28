"""A few curves compared on one log scale, each named on the plot, with two marked positions."""
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent
CHANNELS = (23.8, 31.5)  # GHz

d = np.load(HERE / "data.npz")
f = d["f"]
# key, name, colour, label x (GHz), label offset from the line (factor on the log axis)
CASES = [
    ("humid", "Humid", fs.SHADES[0], 25.0, 1.05),
    ("cloudy", "Cloudy", fs.GROUPS["orange"][0], 25.0, None),
    ("typical", "Typical", fs.SHADES[2], 25.4, 1.45),
    ("dry", "Dry", fs.SHADES[4], 37.0, 0.62),
]


def at(key, ghz):
    return float(np.interp(ghz, f, d[key]))


def name(key, label):
    p1, p2 = float(d[key + "_p1"]), float(d[key + "_p2"])
    vap = f"{p1:.1f}" if p1 < 5 else f"{p1:.0f}"
    text = f"{label}, {vap} mm vapor"
    if p2 > 0:
        text += f", {p2:.0f} g/m$^2$ liquid"
    return text


def main():
    fs.use()
    fig, ax = fs.figure(right=0.4, top=1.06, bottom=0.85, byline=True, footnote=True)  # top holds two-line labels
    fs.log_axes(ax, x=False, y=True, dense=True)
    ax.set_yticks([10, 20, 50, 100, 200, 300])  # 300 added by hand so the plateau can be read
    lo = min(d[k].min() for k, *_ in CASES)
    hi = max(d[k].max() for k, *_ in CASES)
    ax.set_xlim(f[0], f[-1])
    ax.set_ylim(lo * 0.9, hi * 1.08)

    ytop = ax.get_ylim()[1]
    for ghz in CHANNELS:  # each label centered over its line; two short lines so the pair do not collide
        ax.axvline(ghz, color=fs.MUTED, lw=1.0, ls=(0, (5, 4)), zorder=1)
        ax.annotate(f"{ghz:g} GHz\nchannel", xy=(ghz, ytop), xytext=(0, 4), textcoords="offset points", ha="center",
                    va="bottom", fontsize=fs.T_SMALL, color=fs.MUTED, linespacing=1.15, annotation_clip=False)

    for key, label, colour, *_ in CASES:
        ax.plot(f, d[key], color=colour, lw=1.6, zorder=4)

    peak = 22.25  # the water vapour line, where the four lines are furthest apart
    for key, label, colour, x, factor in CASES:
        y = at(key, peak) * (factor or 1.0) if key in ("humid", "cloudy") else at(key, x) * factor
        fs.label(ax, x, y, name(key, label), color=colour)

    fs.axis_labels(ax, x=("Frequency", "GHz"), y=("Brightness Temperature", "K"))
    fs.title(fig, "Zenith Sky Spectra of Four Benchmark Cases")
    fs.byline(fig, "What a radiometer on the ground sees looking straight up")
    fs.footnote(fig, "Each line is one radiosonde sounding from the nature run.")
    fs.stamp(fig, version=VERSION, basis="FORWARD MODEL", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
