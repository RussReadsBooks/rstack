"""Tail-latency hazards: hangs, stragglers, timeouts, backup attempts, and orphaned tasks. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GREEN, GREEN_FILL = fs.GROUPS["green"]
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]
RED = fs.RED
RED_FILL = "#fdeaea"
ACCENT_FILL = "#f8e6e0"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.figure(height=4.35, left=1.32, right=0.35, top=0.72, bottom=0.80, byline=True, footnote=True)

    labels = [
        "Task 96\n(normal)",
        "Task 97\n(hang)",
        "Task 98\n(straggler)",
        "Task 98\n(backup attempt)",
        "Task 99\n(orphaned task)",
    ]
    y = fs.row_axis(ax, labels)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(len(labels) - 0.35, -0.78)
    fs.row_guides(ax, y)
    ax.grid(True, axis="x", which="major", color=fs.GRID, lw=0.8, zorder=0)
    ax.grid(False, axis="y")

    h = 0.46

    # Vertical timeout limit at t = 5.0 min
    ax.axvline(5.0, **fs.FAILURE)
    fs.halo(ax.text(5.0, -0.52, "Task timeout (5 min)", ha="center", va="bottom",
                    fontsize=8.5, fontweight="bold", color=RED, zorder=6))

    # Row 0: Normal task (0 to 2.2 min)
    ax.add_patch(Rectangle((0.0, 0 - h / 2), 2.2, h, fc=GREEN_FILL, ec=GREEN, lw=1.4, zorder=4))
    fs.halo(ax.text(2.4, 0, "Finishes in 2.2 min", ha="left", va="center", fontsize=8.5, color=GREEN, zorder=6))

    # Row 1: Hang (runs 0..1.0, then frozen 1.0..5.0 -> killed by timeout -> retried 5.3..7.5)
    ax.add_patch(Rectangle((0.0, 1 - h / 2), 1.0, h, fc=BLUE_FILL, ec=BLUE, lw=1.2, zorder=4))
    ax.add_patch(Rectangle((1.0, 1 - h / 2), 4.0, h, fc=RED_FILL, ec=RED, lw=1.2, ls=(0, (3, 2)), zorder=4))
    ax.text(3.0, 1, "No progress (hang)", ha="center", va="center", fontsize=8.2, fontweight="bold", color=RED, zorder=5)
    ax.plot([5.0], [1], "X", ms=8, mfc=RED, mec="white", mew=1.0, zorder=6)
    ax.add_patch(Rectangle((5.3, 1 - h / 2), 2.2, h, fc=GREEN_FILL, ec=GREEN, lw=1.4, zorder=4))
    fs.halo(ax.text(7.7, 1, "Retry finishes", ha="left", va="center", fontsize=8.4, color=GREEN, zorder=6))

    # Row 2: Straggler (slow progress 0..6.4, would have taken 11.2 min)
    ax.add_patch(Rectangle((0.0, 2 - h / 2), 6.4, h, fc=ORANGE_FILL, ec=ORANGE, lw=1.3, zorder=4))
    ax.add_patch(Rectangle((6.4, 2 - h / 2), 4.8, h, fc="#f8f9fa", ec=ORANGE, lw=1.0, ls=(0, (3, 3)), zorder=3))
    ax.text(3.2, 2, "Slow progress on noisy node", ha="center", va="center", fontsize=8.2, color=ORANGE, zorder=5)
    fs.halo(ax.text(8.8, 2, "4.8 min saved (canceled)", ha="center", va="center", fontsize=8.1, color=fs.MUTED, zorder=5))

    # Row 3: Backup attempt launched on idle worker at t = 4.2 -> finishes at 6.4
    ax.add_patch(Rectangle((4.2, 3 - h / 2), 2.2, h, fc=ACCENT_FILL, ec=fs.ACCENT, lw=1.6, zorder=4))
    ax.plot([6.4, 6.4], [2 - h / 2, 3 + h / 2], color=fs.ACCENT, lw=1.3, ls=(0, (3, 2)), zorder=5)
    fs.halo(ax.text(6.65, 3, "First result kept (6.4 min)", ha="left", va="center",
                    fontsize=8.5, fontweight="bold", color=fs.ACCENT, zorder=6))
    fs.halo(ax.annotate("Idle worker\nstarts backup", xy=(4.2, 3), xytext=(2.2, 3.0),
                        ha="center", va="center", fontsize=8.2, color=fs.ACCENT, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=fs.ACCENT, lw=0.9, shrinkA=2, shrinkB=4)))

    # Row 4: Orphaned task detected by unit-count audit at t = 6.6 -> re-queued & finishes at 8.8
    ax.add_patch(Rectangle((0.0, 4 - h / 2), 6.6, h, fc="#f3f4f6", ec="#c9ced6", lw=1.0, ls=(0, (3, 2)), zorder=3))
    ax.text(3.3, 4, "Missing after launch error", ha="center", va="center", fontsize=8.1, color=fs.MUTED, zorder=5)
    ax.plot([6.6], [4], "o", ms=6.5, mfc=BLUE, mec="white", mew=1.0, zorder=6)
    ax.add_patch(Rectangle((6.8, 4 - h / 2), 2.2, h, fc=GREEN_FILL, ec=GREEN, lw=1.4, zorder=4))
    fs.halo(ax.text(9.2, 4, "Found by unit count,\nre-queued", ha="left", va="center",
                    fontsize=8.2, color=BLUE, linespacing=1.15, zorder=6))

    fs.axis_labels(ax, x=("Tail Time", "minutes"))
    fs.title(fig, "Hangs, Stragglers, and Backup Attempts")
    fs.byline(fig, "Three tail-end failures that delay roll-up and how each one is recovered")
    fs.footnote(fig, "Each task is idempotent, so racing a backup attempt against a straggler leaves one clean result.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "tail-latency")


if __name__ == "__main__":
    main()
