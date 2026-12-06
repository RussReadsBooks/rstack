"""One design's total split into its sources: the total leads, the largest parts follow, and the rest accounts for the whole."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"


def _number(ax, x, y, text, bold=False):
    return fs.halo(ax.annotate(text, xy=(x, y), xytext=(8, 0), textcoords="offset points", ha="left", va="center",
                               fontsize=fs.T_SMALL, color=fs.INK, fontweight="bold" if bold else "normal", zorder=6))


def main():
    """One design's total split into its sources: the total leads, the largest parts follow, and the rest accounts for the whole."""
    fs.use()
    parts = [("Amplifier", 0.062), ("Sky", 0.041), ("Feed loss", 0.030), ("Mixer", 0.022), ("Quantization", 0.012)]
    rest, n_rest = 0.018, 12
    total = float(np.sqrt(sum(v ** 2 for _, v in parts) + rest ** 2))
    names = ["Total"] + [name for name, _ in parts] + [f"Rest, {n_rest} terms"]
    values = [total] + [v for _, v in parts] + [rest]
    fig, ax = fs.figure(height=0.86 + 0.73 + len(names) * 0.3, left=1.45, right=0.4, footnote=True)
    fs.log_axes(ax, y=False, dense=True)
    ax.set_xlim(0.008, 0.13)
    y = fs.row_axis(ax, names, bold=[0])
    fs.row_guides(ax, y, values, bold=[0])
    ax.plot(values[:1], y[:1], "o", ms=9, mfc=fs.INK, mec="white", mew=1.4, zorder=5)
    ax.plot(values[1:], y[1:], "o", ls="none", ms=6.6, mfc=fs.GRAY, mec="white", mew=0.8, zorder=4)
    for i, (v, yy) in enumerate(zip(values, y)):
        _number(ax, v, yy, f"{v:.3f}", bold=i == 0)
    fs.axis_labels(ax, x=("Noise", "K"))
    fs.title(fig, "Noise Sources of the Cryogenic Receiver")
    fs.footnote(fig, "Terms add in quadrature.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
