"""Several designs' budgets: each total is a heavy tick, and each kind is a dot in the design's lane."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"


def _number(ax, x, y, text, bold=False):
    return fs.halo(ax.annotate(text, xy=(x, y), xytext=(8, 0), textcoords="offset points", ha="left", va="center",
                               fontsize=fs.T_SMALL, color=fs.INK, fontweight="bold" if bold else "normal", zorder=6))


def main():
    """Several designs: each total is a heavy tick, and each kind of noise is a dot in the design's lane."""
    fs.use()
    kinds = [("Thermal noise", "blue"), ("Gain drift", "orange"), ("Calibration", "teal")]
    designs = [("Ambient", [0.50, 0.22, 0.10]), ("Cooled", [0.11, 0.16, 0.06]), ("Cryogenic", [0.012, 0.05, 0.04])]
    fig, ax = fs.figure(height=0.86 + 0.73 + len(designs) * 0.78, left=1.05, right=0.4, byline=True, footnote=True)
    fs.log_axes(ax, y=False)
    ax.set_xlim(0.01, 1)
    y = fs.row_axis(ax, [name for name, _ in designs])
    fs.row_guides(ax, y)
    for i, (_, values) in enumerate(designs):
        total = float(np.sqrt(sum(v ** 2 for v in values)))
        ax.plot([total, total], [i - 0.38, i + 0.38], color=fs.INK, lw=2.4, solid_capstyle="butt", zorder=5)
        _number(ax, total, i, f"{total:.2f}", bold=True)
        for (kind, color), v, off in zip(kinds, values, (-0.26, 0.0, 0.26)):
            c = fs.GROUPS[color][0]
            ax.plot([v], [i + off], "o", ms=7, mfc=c, mec="white", mew=1.0, zorder=4)
            if i == 0:
                fs.halo(ax.annotate(kind, xy=(v, i + off), xytext=(-8, 0), textcoords="offset points", ha="right",
                                    va="center", fontsize=fs.T_SMALL, color=c, zorder=6))
    total0 = float(np.sqrt(sum(v ** 2 for v in designs[0][1])))
    ax.annotate("Total", xy=(total0, -0.38), xytext=(0, 4), textcoords="offset points", ha="center", va="bottom",
                fontsize=fs.T_SMALL, fontweight="bold", color=fs.INK, annotation_clip=False)
    fs.axis_labels(ax, x=("Noise", "K"))
    fs.title(fig, "Noise of Three Receiver Concepts by Kind")
    fs.byline(fig, "Each design's total, and the three kinds of noise inside it")
    fs.footnote(fig, "Kinds add in quadrature.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
