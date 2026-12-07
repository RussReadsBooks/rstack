"""Anatomy of wall-clock time: startup, launch rate, ramp-up, per-task overhead, parallel overhead, and critical path."""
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
ACCENT_FILL = "#f8e6e0"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.figure(height=4.35, left=0.95, right=0.35, top=0.72, bottom=0.80, byline=True, footnote=True)

    # Row order top to bottom: Driver, Worker 1..Worker 6
    labels = ["Driver", "Worker 1", "Worker 2", "Worker 3", "Worker 4", "Worker 5", "Worker 6"]
    y = fs.row_axis(ax, labels, bold=(0,))
    ax.set_xlim(-0.2, 14.5)
    ax.set_ylim(7.15, -1.25)
    fs.row_guides(ax, y)
    ax.grid(True, axis="x", which="major", color=fs.GRID, lw=0.8, zorder=0)
    ax.grid(False, axis="y")

    h = 0.50
    t_fan0, t_fan1 = 0.0, 0.8
    startup = 1.1
    stagger = 0.55   # launch rate ~ 1.8 workers/min
    t_roll0, t_roll1 = 12.8, 13.7

    # Driver fan-out and roll-up
    ax.add_patch(Rectangle((t_fan0, 0 - h / 2), t_fan1 - t_fan0, h, fc=BLUE_FILL, ec=BLUE, lw=1.4, zorder=4))
    ax.add_patch(Rectangle((t_roll0, 0 - h / 2), t_roll1 - t_roll0, h, fc=GREEN_FILL, ec=GREEN, lw=1.4, zorder=4))
    fs.halo(ax.text(t_fan0 + 0.02, -0.44, "Fan-out", ha="left", va="bottom",
                    fontsize=8.5, fontweight="bold", color=BLUE, zorder=6))
    fs.halo(ax.text((t_roll0 + t_roll1) / 2, -0.44, "Roll-up", ha="center", va="bottom",
                    fontsize=8.5, fontweight="bold", color=GREEN, zorder=6))

    # Tasks per worker: (duration list). Worker 6 finishes last at t = 12.8.
    task_plans = [
        [3.2, 3.1, 3.0],      # W1: starts 1.9, ends 11.2
        [3.1, 3.0, 2.9],      # W2: starts 2.45, ends 11.45
        [3.0, 3.1, 3.0],      # W3: starts 3.0, ends 12.1
        [3.1, 2.9, 2.8],      # W4: starts 3.55, ends 12.35
        [3.0, 2.8, 2.6],      # W5: starts 4.10, ends 12.50
        [2.7, 2.7, 2.75],     # W6: starts 4.65, ends 12.80
    ]
    oh = 0.28  # per-task load/write overhead on each task

    for idx, durations in enumerate(task_plans):
        row = idx + 1
        t_req = t_fan1
        t_start = t_req + startup + idx * stagger

        # Pale bar for startup + ramp-up wait (parallel overhead)
        ax.add_patch(Rectangle((t_req, row - h / 2), t_start - t_req, h,
                               fc="#eef0f3", ec="#c9ced6", lw=0.8, zorder=2))

        t = t_start
        for dur in durations:
            # Per-task overhead (left cap)
            ax.add_patch(Rectangle((t, row - h / 2), oh, h, fc=ORANGE_FILL, ec=ORANGE, lw=0.8, zorder=4))
            # Core compute
            ax.add_patch(Rectangle((t + oh, row - h / 2), dur - 2 * oh, h,
                                   fc=ACCENT_FILL, ec=fs.ACCENT, lw=1.2, zorder=4))
            # Per-task overhead (right cap)
            ax.add_patch(Rectangle((t + dur - oh, row - h / 2), oh, h, fc=ORANGE_FILL, ec=ORANGE, lw=0.8, zorder=4))
            t += dur

        # Idle tail after last task finishes until roll-up starts
        if t < t_roll0 - 0.05:
            ax.add_patch(Rectangle((t, row - h / 2), t_roll0 - t, h,
                                   fc="#eef0f3", ec="#c9ced6", lw=0.8, ls=(0, (3, 2)), zorder=2))

    # Diagonal launch-rate slope line
    ax.plot([t_fan1 + startup, t_fan1 + startup + 5 * stagger], [1 - 0.28, 6 + 0.28],
            color=fs.LINE, lw=1.2, ls=(0, (4, 3)), zorder=5)
    fs.halo(ax.annotate("Launch rate\n(slope of arrivals)", xy=(3.15, 3.6), xytext=(1.35, 5.25),
                        ha="center", va="center", fontsize=8.5, color=fs.INK, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=fs.LINE, lw=0.9, shrinkA=2, shrinkB=4)))

    # Startup time label in open Driver lane pointing down to Worker 1 startup bar
    fs.halo(ax.annotate("Startup time", xy=(1.35, 0.76), xytext=(2.55, 0.0),
                        ha="left", va="center", fontsize=8.5, color=fs.MUTED, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=fs.MUTED, lw=0.9, shrinkA=2, shrinkB=3)))

    # Ramp-up bracket below Worker 6 (inside plot above x-axis)
    ax.plot([t_fan1, t_fan1, t_fan1 + startup + 5 * stagger, t_fan1 + startup + 5 * stagger],
            [6.34, 6.50, 6.50, 6.34], color=fs.INK, lw=1.1)
    fs.halo(ax.text((t_fan1 + t_fan1 + startup + 5 * stagger) / 2, 6.58, "Ramp-up time",
                    ha="center", va="top", fontsize=8.5, fontweight="bold", color=fs.INK))

    # Per-task overhead callout in the open Driver lane
    fs.halo(ax.annotate("Per-task overhead\n(load and write)", xy=(5.24, 0.75), xytext=(6.8, -0.05),
                        ha="center", va="center", fontsize=8.5, color=ORANGE, zorder=6,
                        arrowprops=dict(arrowstyle="->", color=ORANGE, lw=0.9, shrinkA=2, shrinkB=3)))

    # Idle tail label
    fs.halo(ax.text(12.05, 1.0, "Idle", ha="center", va="center", fontsize=8.0, color=fs.MUTED, zorder=5))

    # Wall-clock time / critical path span bar at top
    ax.plot([0, 0, t_roll1, t_roll1], [-0.82, -0.96, -0.96, -0.82], color=fs.ACCENT, lw=1.6)
    fs.halo(ax.text(t_roll1 / 2, -1.03, "Wall-Clock Time (13.7 min, set by the critical path)",
                    ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=fs.ACCENT))

    fs.axis_labels(ax, x=("Elapsed Time", "minutes"))
    fs.title(fig, "Anatomy of Wall-Clock Time")
    fs.byline(fig, "Six workers executing three tasks each between serial fan-out and roll-up")
    fs.footnote(fig, "Parallel overhead is every gray and orange slice: startup, ramp-up, per-task load/write, and idle tail.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "wall-clock-anatomy")


if __name__ == "__main__":
    main()
