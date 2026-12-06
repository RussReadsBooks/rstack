"""Three plots on one page, raw to derived: a measured signal, where it carries information, and the retrieved profile."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
DATE = "20261203"
HERE = Path(__file__).resolve().parent


def _decades(lo, hi):
    """Log limits at the whole decades just outside the data."""
    return 10.0 ** np.floor(np.log10(lo)), 10.0 ** np.ceil(np.log10(hi))


def _leader(ax, text, xy, xytext, color, bold=False, size=None, ha="left"):
    """A label in free space, joined to its mark by a thin line."""
    return fs.halo(ax.annotate(text, xy=xy, xytext=xytext, ha=ha, va="center", fontsize=size or fs.T_LABEL, color=color,
                               fontweight="bold" if bold else "normal", linespacing=1.2, zorder=7,
                               arrowprops=dict(arrowstyle="-", lw=0.7, color=color, shrinkA=2, shrinkB=2)))


def combined(d):
    """Left to right, raw to derived: the measured signal, where it carries information, and the retrieved profile."""
    z, r, sg = d["z_km"], d["retrieved"], d["sigma_ln"]
    lo, hi = r * np.exp(-sg), r * np.exp(sg)
    left, right, top, row, bottom = 0.95, 0.35, 1.4, 2.65, 1.2
    w1, gap1, w2, gap2 = 1.6, 0.76, 1.15, 0.25
    w3 = fs.WIDTH - left - w1 - gap1 - w2 - gap2 - right
    fig = plt.figure(figsize=(fs.WIDTH, top + row + bottom))
    ax = fs.add_axes(fig, left, bottom, w1, row)                             # the measured signal
    bx = fs.add_axes(fig, left + w1 + gap1, bottom, w2, row)                 # where the information is
    cx = fs.add_axes(fig, left + w1 + gap1 + w2 + gap2, bottom, w3, row)     # the retrieved profile

    # 1. The signal: sky brightness against the Sun's depth, with the two models over it.
    delta, y, sig = d["delta"], d["y"], d["sigma_y"]
    fs.log_axes(ax, x=False)
    fs.band(ax, delta, np.exp(y - sig), np.exp(y + sig), color=fs.INK)
    ax.plot(delta, np.exp(d["y_prior"]), **fs.SHADOW)
    ax.plot(delta, np.exp(d["y_fit"]), **fs.PRINCIPAL)
    ax.plot(delta, np.exp(y), ls="none", marker="o", ms=3.4, mfc=fs.INK, mec="white", mew=0.5, zorder=5)
    ax.set_xlim(delta[0], 10)  # a degree past the last reading, so the curve does not end on the frame
    ax.set_ylim(_decades(np.exp(y - sig).min(), 1.0)[0], 2.0)
    fs.count_axis(ax, "x")
    k = int(np.argmin(np.abs(delta - 6.5)))
    _leader(ax, "Prior", (delta[k], np.exp(d["y_prior"][k])), (6.6, 0.35), fs.GRAY, size=fs.T_SMALL)
    k = int(np.argmin(np.abs(delta - 5.0)))
    _leader(ax, "Measured\n± 1σ", (delta[k], np.exp(y[k])), (2.35, 2.5e-4), fs.INK, size=fs.T_SMALL)
    k = int(np.argmin(np.abs(delta - 7.25)))
    _leader(ax, "Retrieved", (delta[k], np.exp(d["y_fit"][k])), (2.35, 8e-6), fs.ACCENT, bold=True, size=fs.T_SMALL)
    fs.axis_labels(ax, x=("Sun Below Horizon", "°"), y="Sky Brightness Relative to 2°")
    fs.panel_title(ax, "Measured Signal")

    # 2. Sensitivity: the share of each layer that comes from the measurement, over the single layers' kernels.
    A, resp = d["A"], d["response"]
    for k in range(0, z.size, 2):
        bx.plot(A[k], z, color=fs.GRAY_PALE, lw=1.0, zorder=2)
    bx.plot(resp, z, **fs.PRINCIPAL)
    bx.set_xlim(-0.25, 1.1)
    bx.set_xticks([0, 0.5, 1.0])
    bx.set_ylim(d["z_edges_km"][0], d["z_edges_km"][-1])
    fs.axis_labels(bx, x="Measurement Share", y=("Altitude", "km"))
    fs.panel_title(bx, "Sensitivity")

    # 3. The profile: truth, prior and retrieved on the same altitude scale.
    cx.sharey(bx)
    cx.tick_params(axis="y", which="both", labelleft=False)
    fs.log_axes(cx, y=False)
    even = lambda v, _: f"$10^{{{int(round(np.log10(v)))}}}$" if abs(np.log10(v) - round(np.log10(v))) < 1e-6 and int(round(np.log10(v))) % 2 == 0 else ""
    cx.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(even))
    cx.set_xlim(1e-7, 0.3)
    fs.band(cx, z, lo, hi, along="y")
    cx.plot(d["prior"], z, **fs.SHADOW)
    cx.plot(d["truth"], z, **fs.TRUTH)
    cx.plot(r, z, **fs.PRINCIPAL)
    i = int(np.argmin(np.abs(z - 31)))
    _leader(cx, f"Truth, {d['aod_truth']:.3f}", (d["truth"][i], z[i]), (1.6e-7, 23.5), fs.INK, size=fs.T_SMALL)
    j = int(np.argmin(np.abs(z - 45)))
    fs.label(cx, d["prior"][j] * 1.7, z[j], f"Prior, {d['aod_prior']:.3f}", color=fs.GRAY, fontsize=fs.T_SMALL)
    _leader(cx, f"Retrieved ± 1σ,\n{d['aod_retrieved']:.3f}", (r[1], z[1]), (1.6e-7, 6.5), fs.ACCENT, bold=True, size=fs.T_SMALL)
    m = int(np.argmax(d["truth"][z > 5]) + np.sum(z <= 5))  # the smoke layer: the largest value above the boundary layer
    _leader(cx, "Smoke layer", (max(r[m], d["truth"][m]) * 1.25, z[m]), (6e-4, 33.5), fs.MUTED, size=fs.T_SMALL)
    fs.axis_labels(cx, x=("Extinction", "per km"))
    fs.panel_title(cx, "Retrieved Profile")

    fs.title(fig, "Aerosol Profile Retrieved from Twilight Brightness")
    fig.text(0.5, 1 - 0.67 / fig.get_figheight(), "From the measured signal, through its sensitivity, to the retrieved profile",
             ha="center", va="center", fontsize=fs.T_BYLINE, color=fs.MUTED).set_gid("byline")
    fs.footnote(fig, "One simulated evening at 870 nm. Numbers are total optical depths, and pale lines are single layers.")
    fs.stamp(fig, version=VERSION, basis="SIMULATED", date="20261205")
    return fs.save(fig, HERE / "figure")


def main():
    fs.use()
    d = dict(np.load(HERE / "data.npz"))
    problems = []
    problems += combined(d)
    plt.close("all")
    return problems


if __name__ == "__main__":
    main()
