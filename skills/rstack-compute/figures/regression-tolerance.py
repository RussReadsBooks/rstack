"""Regression tests, reference results, floating-point tolerance, optimization, and fidelity. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GREEN, GREEN_FILL = fs.GROUPS["green"]
GOLD, GOLD_FILL = fs.GROUPS["gold"]
TEAL, TEAL_FILL = fs.GROUPS["teal"]
RED = fs.RED
RED_FILL = "#fdeaea"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.85)

    # ---------------- Top strip: Regression test pipeline
    y_top = 3.48
    bh = 0.64
    fs.box(ax, 1.15, y_top, 1.58, bh, "Known Units", "Real or synthetic\ntest inputs", "blue", size=10)
    fs.box(ax, 3.42, y_top, 1.72, bh, "Edited Handler", "New package, port,\nor code change", "teal", size=10)
    fs.box(ax, 5.84, y_top, 1.92, bh, "Regression Test", "Compare against\nreference result", "gold", size=10)

    fs.arrow(ax, (1.98, y_top), (2.52, y_top), "Run")
    fs.arrow(ax, (4.32, y_top), (4.84, y_top), "Output")

    # Divider
    ax.plot([0.35, 6.85], [2.94, 2.94], color=fs.GRID, lw=1.0)

    # ---------------- Middle: Zoomed floating-point tolerance number line
    ax.text(0.35, 2.78, "Tolerance Band Around One Reference Result", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)
    ax.text(4.12, 2.78, "Example: reference = 1.000000, rtol = 1e-5", ha="left", va="center",
            fontsize=8.5, color=fs.MUTED)

    # Map numeric delta in [-2.0e-5, +2.6e-5] to x in [0.55, 6.65]
    x0, x1 = 0.55, 6.65
    d_min, d_max = -2.0e-5, 2.6e-5

    def dx(delta):
        return x0 + (delta - d_min) / (d_max - d_min) * (x1 - x0)

    y_line = 1.84
    # Tolerance band [-1e-5, +1e-5]
    bx0, bx1 = dx(-1.0e-5), dx(1.0e-5)
    ax.add_patch(Rectangle((bx0, y_line - 0.22), bx1 - bx0, 0.44, fc=GREEN_FILL, ec="none", zorder=1))
    ax.plot([bx0, bx0], [y_line - 0.26, y_line + 0.26], color=GREEN, lw=1.3, ls=(0, (4, 3)), zorder=2)
    ax.plot([bx1, bx1], [y_line - 0.26, y_line + 0.26], color=GREEN, lw=1.3, ls=(0, (4, 3)), zorder=2)

    # Axis line and ticks
    ax.plot([x0, x1], [y_line, y_line], color=fs.LINE, lw=1.2, zorder=2)
    ticks = [(-2.0e-5, "-2e-5"), (-1.0e-5, "-rtol"), (0.0, "0 (reference)"), (1.0e-5, "+rtol"), (2.0e-5, "+2e-5")]
    for val, lbl in ticks:
        tx = dx(val)
        ax.plot([tx, tx], [y_line - 0.07, y_line + 0.07], color=fs.LINE, lw=1.1, zorder=3)
        ax.text(tx, y_line - 0.30, lbl, ha="center", va="top",
                fontsize=8.3, fontweight="bold" if val == 0 else "normal",
                color=GOLD if val == 0 else (GREEN if abs(val) == 1.0e-5 else fs.MUTED))

    # Band title above left side of green zone so right side clears GPU pass callout
    ax.text(bx0 + 0.08, y_line + 0.30, "Tolerance band (pass)", ha="left", va="bottom",
            fontsize=8.6, fontweight="bold", color=GREEN)

    # Three markers: Reference (0), Optimization (+0.32e-5), Outside (+1.85e-5)
    x_ref = dx(0.0)
    x_opt = dx(0.32e-5)
    x_out = dx(1.85e-5)

    ax.plot([x_ref], [y_line], "s", ms=7, mfc=GOLD, mec="white", mew=1.1, zorder=5)
    ax.plot([x_opt], [y_line], "o", ms=7.5, mfc=GREEN, mec="white", mew=1.2, zorder=5)
    ax.plot([x_out], [y_line], "o", ms=7.5, mfc=RED, mec="white", mew=1.2, zorder=5)

    ax.annotate("GPU 32-bit pass\n(+3.2e-6)", xy=(x_opt, y_line + 0.06), xytext=(x_opt + 0.32, y_line + 0.36),
                ha="left", va="bottom", fontsize=8.3, color=GREEN, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9, shrinkA=2, shrinkB=4))

    ax.annotate("Outside tolerance\n(+1.85e-5)", xy=(x_out, y_line + 0.06), xytext=(x_out + 0.14, y_line + 0.36),
                ha="center", va="bottom", fontsize=8.3, color=RED, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=RED, lw=0.9, shrinkA=2, shrinkB=4))

    # ---------------- Bottom outcome cards: Optimization vs Bug / Fidelity
    y_bot = 0.94
    ax.add_patch(FancyBboxPatch((0.40, y_bot - 0.28), 3.05, 0.56,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=GREEN_FILL, ec=GREEN, lw=1.3))
    ax.text(1.925, y_bot + 0.11, "Within Tolerance: Valid Optimization", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=GREEN)
    ax.text(1.925, y_bot - 0.12, "Faster code, same answer within rounding.\nPromote as new baseline.",
            ha="center", va="center", fontsize=8.0, color=fs.INK, linespacing=1.2)

    ax.add_patch(FancyBboxPatch((3.75, y_bot - 0.28), 3.05, 0.56,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=RED_FILL, ec=RED, lw=1.3))
    ax.text(5.275, y_bot + 0.11, "Outside Tolerance: Bug or Fidelity Change", ha="center", va="center",
            fontsize=9.2, fontweight="bold", color=RED)
    ax.text(5.275, y_bot - 0.12, "Reject if wrong. If higher fidelity is closer to\ntruth, update reference and correct the run.",
            ha="center", va="center", fontsize=8.0, color=fs.INK, linespacing=1.2)

    ax.text(fs.WIDTH / 2, 0.42,
            "Near zero, an absolute tolerance (atol) replaces relative tolerance. Different processors never match bit for bit.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Regression Tests and Floating-Point Tolerance")
    fs.byline(fig, "Testing edited code on known units against reference results within rounding bounds")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "regression-tolerance")


if __name__ == "__main__":
    main()
