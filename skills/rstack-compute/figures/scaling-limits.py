"""Why more workers stop helping: Amdahl's serial fraction ceiling and useful parallelism. Drawn for GLOSSARY.md."""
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
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    H = 4.65
    fig = plt.figure(figsize=(fs.WIDTH, H))
    top_m, bot_m = 1.20, 1.05
    ph = H - top_m - bot_m
    pw = 2.62

    ax1 = fs.add_axes(fig, 0.72, bot_m, pw, ph)
    ax2 = fs.add_axes(fig, 4.18, bot_m, pw, ph)

    # ---------------- Left panel: Amdahl's Law (Speedup vs Workers)
    n = np.linspace(1, 100, 400)
    s5 = 1.0 / (0.05 + 0.95 / n)
    s15 = 1.0 / (0.15 + 0.85 / n)

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 24)
    ax1.plot([0, 24], [0, 24], color=fs.GRAY, lw=1.1, ls=(0, (3, 3)), zorder=1)
    ax1.axhline(20, color=fs.ACCENT, lw=1.0, ls=(0, (5, 4)), alpha=0.8, zorder=1)
    ax1.plot(n, s5, **fs.PRINCIPAL)
    ax1.plot(n, s15, **fs.CONTEXT)

    fs.panel_title(ax1, "Amdahl's Serial Ceiling")
    fs.axis_labels(ax1, x="Workers", y="Speedup")

    fs.halo(ax1.text(21.5, 22.3, "100% parallel\nefficiency", ha="left", va="top",
                     fontsize=8.2, color=fs.MUTED, linespacing=1.15))
    fs.halo(ax1.text(98, 20.6, "Ceiling: 20x (1 / 0.05)", ha="right", va="bottom",
                     fontsize=8.5, fontweight="bold", color=fs.ACCENT))
    fs.halo(ax1.text(98, 14.3, "5% serial fraction", ha="right", va="top",
                     fontsize=8.8, fontweight="bold", color=fs.ACCENT))
    fs.halo(ax1.text(98, 7.6, "15% serial fraction", ha="right", va="bottom",
                     fontsize=8.8, color=fs.GRAY))

    # ---------------- Right panel: Useful parallelism (Wall-Clock Time vs Requested Workers)
    W = 300.0        # worker-minutes of compute
    r = 6.0          # launch rate: 6 workers / minute
    t0 = 0.5         # startup time
    n_star = np.sqrt(2.0 * W * r)   # 60 workers
    t_min = t0 + np.sqrt(2.0 * W / r)  # 10.5 min

    nr = np.linspace(6, 120, 500)
    t_wall = np.where(nr <= n_star, t0 + W / nr + nr / (2.0 * r), t_min)

    ax2.set_xlim(0, 120)
    ax2.set_ylim(0, 54)
    ax2.axvspan(n_star, 120, color=ORANGE_FILL, alpha=0.55, zorder=0)
    ax2.axvline(n_star, **fs.LIMIT)
    ax2.plot(nr, t_wall, **fs.PRINCIPAL)
    ax2.plot([n_star], [t_min], "o", ms=6.5, mfc=fs.ACCENT, mec="white", mew=1.2, zorder=5)

    fs.panel_title(ax2, "Useful Parallelism Limit")
    fs.axis_labels(ax2, x="Requested Workers", y=("Wall-Clock Time", "min"))

    fs.halo(ax2.text(n_star + 4, 47, "Queue empties\nbefore extra\nworkers arrive",
                     ha="left", va="top", fontsize=8.3, color=ORANGE, linespacing=1.2))
    fs.halo(ax2.annotate(f"Useful parallelism\n{int(round(n_star))} workers\n({t_min:.1f} min)",
                         xy=(n_star, t_min), xytext=(15, 34), ha="left", va="center",
                         fontsize=8.2, fontweight="bold", color=fs.ACCENT, linespacing=1.15, zorder=6,
                         arrowprops=dict(arrowstyle="->", color=fs.ACCENT, lw=1.0, shrinkA=3, shrinkB=5)))
    fs.halo(ax2.text(116, t_min + 2.5, "Throughput saturates", ha="right", va="bottom",
                     fontsize=8.2, color=fs.MUTED))

    fs.title(fig, "Speedup, Serial Fraction, and Useful Parallelism")
    fs.byline(fig, "Adding workers stops cutting wall-clock time past the serial ceiling or the ramp-up knee")
    fs.footnote(fig, "Right panel: 300 worker-minutes of compute at a launch rate of 6 workers per minute and 0.5 min startup.")
    fs.stamp(fig, version=VERSION, basis="CALCULATED")
    return fs.save(fig, HERE / "scaling-limits")


if __name__ == "__main__":
    main()
