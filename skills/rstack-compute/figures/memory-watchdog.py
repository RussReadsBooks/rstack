"""Memory safety on a shared machine: reserve, low-memory threshold, watchdog, preemption, and OOM. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]
RED = fs.RED
RED_FILL = "#fdeaea"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.figure(height=4.35, left=0.88, right=1.82, top=0.72, bottom=0.78, byline=True, footnote=True)

    # 64 GB machine, sampled at 30-second heartbeats
    t = np.arange(0.0, 10.01, 0.5)
    run_a = np.full_like(t, 16.0)

    # Run B starts at 24 GB (total 40 GB), grows until hitting 90% threshold (57.6 GB) at t = 6.0 min,
    # then watchdog preempts Run B and memory drops back to Run A alone (16 GB).
    total = np.zeros_like(t)
    for i, ti in enumerate(t):
        if ti <= 2.0:
            total[i] = 40.0 + 1.5 * ti
        elif ti <= 6.0:
            total[i] = 43.0 + 3.7 * (ti - 2.0)    # hits 57.8 GB at t = 6.0
        else:
            total[i] = 16.0

    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 68)

    # Shaded Reserve (51.2 to 64 GB) and danger zone (57.6 to 64 GB)
    ax.axhspan(51.2, 57.6, color=ORANGE_FILL, alpha=0.55, zorder=0)
    ax.axhspan(57.6, 64.0, color=RED_FILL, alpha=0.75, zorder=0)

    # Reference lines
    ax.axhline(64.0, color=fs.INK, lw=1.4, zorder=2)
    ax.axhline(57.6, **fs.FAILURE)
    ax.axhline(51.2, **fs.LIMIT)

    # Traces with 30-second heartbeat markers
    ax.plot(t, run_a, **fs.CONTEXT)
    ax.plot(t, total, **fs.PRINCIPAL)
    ax.plot(t, total, "o", ms=3.5, mfc=fs.ACCENT, mec="white", mew=0.6, zorder=5)

    # Right-edge labels on thresholds and traces
    fs.label_ends(ax, [
        (64.0, "Out of memory (64 GB)", fs.INK, True),
        (57.6, "Low-memory (90%)", RED, True),
        (51.2, "Reserve starts (80%)", ORANGE, False),
        (16.0, "Run A (survives)", fs.GRAY, False),
    ])

    # Mark preemption crossing at t = 6.0 min
    ax.plot([6.0], [57.8], "o", ms=7.0, mfc=RED, mec="white", mew=1.2, zorder=6)
    fs.halo(ax.annotate("Watchdog preempts\nRun B (past allocation)",
                        xy=(6.0, 57.8), xytext=(6.65, 38.0), ha="left", va="center",
                        fontsize=8.5, fontweight="bold", color=RED, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=RED, lw=1.0, shrinkA=3, shrinkB=5)))

    # Label the reserve band and heartbeat dots
    fs.halo(ax.text(0.25, 54.4, "Reserve (20%): no new allocations",
                    ha="left", va="center", fontsize=8.3, color=ORANGE, fontweight="bold", zorder=5))
    fs.halo(ax.annotate("Total used\n(30 s heartbeats)",
                        xy=(3.0, 46.7), xytext=(1.55, 31.0), ha="center", va="center",
                        fontsize=8.5, fontweight="bold", color=fs.ACCENT, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=fs.ACCENT, lw=0.9, shrinkA=2, shrinkB=4)))

    fs.axis_labels(ax, x=("Elapsed Time", "minutes"), y=("Memory Used", "GB"))
    fs.title(fig, "Memory Reserve, Watchdog, and Preemption")
    fs.byline(fig, "Run B grows past its allocation until the watchdog preempts it before OOM")
    fs.footnote(fig, "64 GB machine. Without preemption, macOS swaps to disk and stalls; Linux OOM-kills with exit code 137.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "memory-watchdog")


if __name__ == "__main__":
    main()
