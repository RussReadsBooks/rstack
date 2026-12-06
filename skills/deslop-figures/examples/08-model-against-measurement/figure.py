"""A cloud of points around zero in two panels on one scale, with mean lines and a criterion."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data.json").read_text())
CHANNELS_GHZ = tuple(DATA["channels_ghz"])
SITES = {"epc": ("La Jolla", "blue"), "sgp": ("Oklahoma", "orange")}
CRITERION_K = 1.0  # the criterion: a mean difference within 1 K


def clear_launches():
    return DATA["launches"]  # usable clear-sky launches


def closure_statistics(name, site):
    return DATA["statistics"][f"{name}_{site}"]  # the mean and spread of each site's differences


def main():
    rows = clear_launches()
    fs.use()
    YLIM = (-2.0, 4.0)  # one scale for both panels; the top kelvin is room for each panel's two mean labels
    fig, axes = fs.panels(2, height=1.0 + 2.55 + 0.55, right=0.4, bottom=0.55, gap=0.4, byline=True, footnote=True)
    diffs = {}
    for ax, name in zip(axes, ("tb23", "tb31")):
        for site in SITES:
            mine = [r for r in rows if r["site"] == site]
            pwv = np.array([r["precipitable_water_mm"] for r in mine])
            d = np.array([r[f"{name}_full_k"] - r[f"{name}_measured_k"] for r in mine])
            diffs[(ax, site)] = (pwv, d, closure_statistics(name, site))
    xmax = np.ceil(max(p.max() for p, _, _ in diffs.values()))
    axes[0].set_xlim(0, xmax); axes[0].set_ylim(*YLIM)
    off = []  # launches the limits leave out, so the figure can say so
    for ax, channel in zip(axes, CHANNELS_GHZ):
        for v in (CRITERION_K, -CRITERION_K):
            ax.axhline(v, color=fs.MUTED, lw=1.0, ls=(0, (5, 4)), zorder=5)  # over the mean lines
        fs.label(ax, xmax - 1, -CRITERION_K - 0.42, "Criterion ±1 K", color=fs.MUTED, fontsize=fs.T_SMALL, ha="right")
        for k, (site, (label, group)) in enumerate(SITES.items()):
            pwv, d, st = diffs[(ax, site)]
            off += [float(v) for v in d[(d < YLIM[0]) | (d > YLIM[1])]]
            edge, _ = fs.GROUPS[group]
            ax.scatter(pwv, d, color=edge, **fs.CLOUD)
            ax.axhline(st["bias_k"], color=edge, lw=2.2, zorder=4)
            b = round(st["bias_k"], 1) + 0.0  # +0.0 turns -0.0 into 0.0
            text = f"{label} mean {b:+.1f} K".replace("+0.0", "0.0").replace("-", "\u2212")
            fs.label(ax, 1.0, 3.62 - 0.47 * k, text, color=edge, bold=True)
        fs.zero_axis(ax)
        fs.panel_title(ax, f"{channel} GHz Channel")

    fs.axis_labels(axes[0], x=("Precipitable Water", "mm"), y=("Difference", "K"), span=axes)
    fs.title(fig, "Forward Model Against a Real Radiometer")
    fs.byline(fig, "Computed minus measured, one dot per clear-sky balloon launch")
    n = {site: sum(r["site"] == site for r in rows) for site in SITES}
    note = f"{n['epc']} launches at La Jolla, {n['sgp']} in Oklahoma, Feb 2023 to Feb 2024."
    if len(off) == 1:
        note += f" One, at {off[0]:.1f} K, is off the scale.".replace("-", "\u2212")
    elif off:
        note += f" {len(off)} launches are off the scale."
    fs.footnote(fig, note)
    fs.stamp(fig, version=VERSION, basis="MEASURED", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
