"""Fault tolerance: idempotent writes, attempts, retries, spot machines, and checkpoints. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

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
RED = fs.RED
RED_FILL = "#fdeaea"
ACCENT_FILL = "#f8e6e0"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.85)

    # ---------------- Top section: Attempt 1 (preempted) -> Retry Attempt 2 (resumes from checkpoint)
    ax.text(0.35, 3.84, "1. Surviving Spot Preemption With Checkpoints and Retries", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)

    x_lbl = 0.35
    x0 = 2.05
    h = 0.44

    # Attempt 1 row (y = 3.26)
    y1 = 3.26
    ax.text(x_lbl, y1 + 0.08, "Attempt 1", ha="left", va="center", fontsize=10, fontweight="bold", color=fs.INK)
    ax.text(x_lbl, y1 - 0.12, "Spot machine A", ha="left", va="center", fontsize=8.5, color=fs.MUTED)

    # Compute 0..4 min (saved)
    ax.add_patch(Rectangle((x0, y1 - h / 2), 1.85, h, fc=BLUE_FILL, ec=BLUE, lw=1.4))
    ax.text(x0 + 0.925, y1, "Compute (0 to 4 min)", ha="center", va="center", fontsize=8.3, color=BLUE)

    # Checkpoint marker at x0 + 1.85
    x_cp = x0 + 1.85
    ax.plot([x_cp, x_cp], [y1 - h / 2 - 0.08, y1 + h / 2 + 0.08], color=GOLD, lw=2.2, zorder=5)

    # Compute 4..5.5 min (lost when spot machine is reclaimed)
    ax.add_patch(Rectangle((x_cp, y1 - h / 2), 0.80, h, fc=RED_FILL, ec=RED, lw=1.3, ls=(0, (3, 2))))
    ax.text(x_cp + 0.40, y1, "Lost", ha="center", va="center", fontsize=8.0, color=RED)

    # Red preemption callout
    x_kill = x_cp + 0.80
    ax.plot([x_kill], [y1], "X", ms=9, mfc=RED, mec="white", mew=1.0, zorder=6)
    ax.text(x_kill + 0.16, y1 + 0.08, "Spot machine reclaimed", ha="left", va="center",
            fontsize=8.8, fontweight="bold", color=RED)
    ax.text(x_kill + 0.16, y1 - 0.12, "Task returns to work queue", ha="left", va="center",
            fontsize=8.2, color=fs.MUTED)

    # Checkpoint pill sitting cleanly between row 1 and row 2
    y_mid = 2.66
    ax.add_patch(FancyBboxPatch((x_cp - 0.68, y_mid - 0.16), 1.36, 0.32,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=GOLD_FILL, ec=GOLD, lw=1.4))
    ax.text(x_cp, y_mid, "Checkpoint saved", ha="center", va="center",
            fontsize=8.3, fontweight="bold", color=GOLD)
    fs.arrow(ax, (x_cp, y1 - h / 2 - 0.08), (x_cp, y_mid + 0.18), "")
    fs.arrow(ax, (x_cp, y_mid - 0.18), (x_cp, 2.06 + h / 2 + 0.04), "")

    # Attempt 2 (Retry) row (y = 2.06)
    y2 = 2.06
    ax.text(x_lbl, y2 + 0.08, "Attempt 2 (Retry)", ha="left", va="center", fontsize=10, fontweight="bold", color=fs.ACCENT)
    ax.text(x_lbl, y2 - 0.12, "Machine B", ha="left", va="center", fontsize=8.5, color=fs.MUTED)

    # Skipped 0..4 min
    ax.add_patch(Rectangle((x0, y2 - h / 2), 1.85, h, fc="#f3f4f6", ec="#c9ced6", lw=1.0, ls=(0, (3, 2))))
    ax.text(x0 + 0.925, y2, "Skipped (loaded checkpoint)", ha="center", va="center", fontsize=8.0, color=fs.MUTED)

    # Resumed compute 4..8 min
    ax.add_patch(Rectangle((x_cp, y2 - h / 2), 1.95, h, fc=ACCENT_FILL, ec=fs.ACCENT, lw=1.5))
    ax.text(x_cp + 0.975, y2, "Resume compute (4 to 8 min)", ha="center", va="center",
            fontsize=8.3, fontweight="bold", color=fs.ACCENT)

    # Done badge
    ax.add_patch(FancyBboxPatch((x_cp + 2.05, y2 - h / 2), 0.90, h,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=GREEN_FILL, ec=GREEN, lw=1.5))
    ax.text(x_cp + 2.50, y2, "Result", ha="center", va="center", fontsize=8.8, fontweight="bold", color=GREEN)

    # Divider
    ax.plot([0.35, 6.85], [1.56, 1.56], color=fs.GRID, lw=1.0)

    # ---------------- Bottom section: Idempotent atomic write
    ax.text(0.35, 1.34, "2. Idempotent Writes Make Retries Safe", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)

    sy = 0.80
    sh = 0.60
    fs.box(ax, 1.25, sy, 1.72, sh, "Write Temp File", "result.tmp\n(safe if killed mid-write)", "gray", size=9.2)
    fs.box(ax, 3.60, sy, 1.72, sh, "Atomic Rename", "result.tmp to\nresult.parquet", "gold", size=9.2)
    fs.box(ax, 5.95, sy, 1.72, sh, "Idempotent Result", "Identical file whether\nrun once or retried", "green", size=9.2)

    fs.arrow(ax, (2.15, sy), (2.70, sy), "Complete")
    fs.arrow(ax, (4.50, sy), (5.05, sy), "Commit")

    fs.title(fig, "Idempotency, Retries, and Checkpoints")
    fs.byline(fig, "Tasks survive spot preemption by resuming from checkpoints and committing atomically")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "fault-tolerance")


if __name__ == "__main__":
    main()
