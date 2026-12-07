"""Pareto fronts, benchmarks, retrospectives, and runbooks. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GOLD, GOLD_FILL = fs.GROUPS["gold"]
GREEN, GREEN_FILL = fs.GROUPS["green"]


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    H = 4.78
    fig = plt.figure(figsize=(fs.WIDTH, H))

    # Left panel: real Pareto front scatter plot
    ax = fs.add_axes(fig, 0.78, 1.15, 3.32, H - 1.18 - 1.15)

    rng = np.random.default_rng(7)
    # Pareto front points: (mass kg, noise K) — lower is better on both axes
    px = np.array([1.2, 2.0, 3.1, 4.6, 6.4, 8.8])
    py = np.array([0.46, 0.29, 0.19, 0.13, 0.095, 0.075])

    # Dominated designs strictly above/right of the front
    dx = rng.uniform(1.5, 9.4, 34)
    front_interp = np.interp(dx, px, py)
    dy = front_interp + rng.uniform(0.04, 0.28, len(dx))
    mask = dy <= 0.56
    dx, dy = dx[mask], dy[mask]

    ax.set_xlim(0.5, 10.0)
    ax.set_ylim(0.0, 0.58)
    ax.scatter(dx, dy, s=26, color=fs.GRAY, alpha=0.50, linewidths=0, zorder=2)
    ax.plot(px, py, **fs.PRINCIPAL)
    ax.plot(px, py, "o", ms=6.2, mfc=fs.ACCENT, mec="white", mew=1.0, zorder=5)

    fs.panel_title(ax, "Pareto Front (Lower Is Better)")
    fs.axis_labels(ax, x=("Design Mass", "kg"), y=("Measurement Noise", "K"))

    fs.halo(ax.text(6.6, 0.44, "Dominated designs\n(another point beats\nboth metrics)",
                    ha="center", va="center", fontsize=8.2, color=fs.MUTED, linespacing=1.2, zorder=6))
    fs.halo(ax.annotate("Pareto front\n(returned to\ndesign loop)",
                        xy=(3.1, 0.19), xytext=(0.85, 0.08), ha="left", va="center",
                        fontsize=8.3, fontweight="bold", color=fs.ACCENT, linespacing=1.15, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=fs.ACCENT, lw=1.0, shrinkA=2, shrinkB=5)))

    # Right canvas for the Benchmark -> Retrospective -> Runbook compounding cycle
    cax = fig.add_axes((0, 0, 1, 1))
    cax.set_xlim(0, fs.WIDTH)
    cax.set_ylim(0, H)
    cax.axis("off")
    cax._fs_canvas = True

    rx = 5.66
    rw = 2.18
    bh = 0.64
    cax.text(rx, H - 1.18 + 0.10, "Compounding Speed Between Runs", ha="center", va="bottom",
             fontsize=fs.T_PANEL, fontweight="bold", color=fs.INK)

    y_b, y_r, y_rb = 3.12, 2.18, 1.24
    fs.box(cax, rx, y_b, rw, bh, "Benchmark", "Measures speed, memory,\nthroughput per dollar", "blue", size=9.5)
    fs.box(cax, rx, y_r, rw, bh, "Retrospective", "Finds overhead after run;\nships tested speedups", "accent", size=9.5)
    fs.box(cax, rx, y_rb, rw, bh, "Runbook", "Saves launch command,\nlimits, and benchmarks", "gold", size=9.5)

    fs.arrow(cax, (rx, y_b - bh / 2 - 0.04), (rx, y_r + bh / 2 + 0.04), "Telemetry", side="right")
    fs.arrow(cax, (rx, y_r - bh / 2 - 0.04), (rx, y_rb + bh / 2 + 0.04), "Records", side="right")

    # Loop-back arrow from Runbook up left side of right column to Benchmark
    lx_loop = rx - rw / 2 - 0.18
    fs.elbow(cax, [(rx - rw / 2 - 0.04, y_rb), (lx_loop, y_rb), (lx_loop, y_b), (rx - rw / 2 - 0.04, y_b)],
             "", leg=1)
    cax.text(lx_loop - 0.06, y_r, "Next\nrun", ha="right", va="center",
             fontsize=8.0, fontweight="bold", color=GOLD, linespacing=1.15)

    cax.text(fs.WIDTH / 2, 0.42,
             "The compute loop maps the Pareto front without inventing a score; the design loop picks one point on it.",
             ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Pareto Fronts, Benchmarks, and Runbooks")
    fs.byline(fig, "Trading multiple metrics on a Pareto front while retrospectives compound runbook speed")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "pareto-benchmarks")


if __name__ == "__main__":
    main()
