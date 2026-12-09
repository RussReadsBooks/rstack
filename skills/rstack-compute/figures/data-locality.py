"""Data locality, staging, egress, burst test, and account boundaries. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GREEN, GREEN_FILL = fs.GROUPS["green"]
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]
GOLD, GOLD_FILL = fs.GROUPS["gold"]
RED = fs.RED


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)

    # ---------------- Top half: Two topologies side by side
    # Left panel: Moving data out (Egress)
    ax.text(1.80, 3.84, "Pulling Data Out (Egress)", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=RED)

    # Account dashed frame (left side)
    ax.add_patch(FancyBboxPatch((0.36, 2.38), 1.24, 1.32,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#fafafa", ec=fs.GRAY, lw=1.2, ls=(0, (4, 3))))
    ax.text(0.98, 3.55, "Account", ha="center", va="center", fontsize=8.5, fontweight="bold", color=fs.MUTED)
    fs.box(ax, 0.98, 2.92, 0.98, 0.72, "Data", "200 GB", "gold", size=9.5)

    fs.box(ax, 2.98, 2.92, 1.14, 0.86, "Distant\nWorkers", "Laptop or\nother cloud", "gray", size=9.2)

    # Thin red egress arrow
    fs.arrow(ax, (1.64, 2.92), (2.37, 2.92), "Egress")
    ax.text(2.00, 2.54, "Slow + billed\nper GB", ha="center", va="center",
            fontsize=7.9, fontweight="bold", color=RED, linespacing=1.2)

    # Center vertical divider between top panels
    ax.plot([3.68, 3.68], [2.32, 3.92], color=fs.GRID, lw=1.0)

    # Right panel: Data locality + Staging
    ax.text(5.32, 3.84, "Data Locality (Code to Data)", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=GREEN)

    # Small repo box outside account
    fs.box(ax, 4.10, 2.92, 0.68, 0.64, "Code", "2 MB", "blue", size=9.0)

    # Account dashed frame (right side) holding Driver + Workers + Data together
    ax.add_patch(FancyBboxPatch((5.04, 2.38), 1.86, 1.32,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=GREEN_FILL, ec=GREEN, lw=1.2, ls=(0, (4, 3)), alpha=0.45))
    ax.text(5.97, 3.55, "Account (same region)", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color=GREEN)
    fs.box(ax, 5.54, 2.92, 0.80, 0.68, "Driver +\nWorkers", "Beside data", "accent", size=8.4)
    fs.box(ax, 6.44, 2.92, 0.72, 0.68, "Data", "200 GB", "gold", size=8.4)

    fs.arrow(ax, (4.48, 2.92), (5.00, 2.92), "Staging")
    ax.text(4.74, 2.54, "Once,\ntiny", ha="center", va="center", fontsize=7.9, color=BLUE, linespacing=1.15)
    ax.plot([5.96, 6.06], [2.92, 2.92], color=GREEN, lw=2.8)
    ax.text(5.97, 2.48, "Local pipe: fast, $0 egress", ha="center", va="center",
            fontsize=8.0, fontweight="bold", color=GREEN)

    # Horizontal divider
    ax.plot([0.35, 6.85], [2.14, 2.14], color=fs.GRID, lw=1.0)

    # ---------------- Bottom half: Burst test (1-minute transfer diagnostic at 4, 8, 16 streams)
    ax.text(0.35, 1.92, "Burst Test", ha="left", va="center", fontsize=11.5, fontweight="bold", color=fs.INK)
    ax.text(1.25, 1.92, "One-minute transfer measured at 4, 8, and 16 parallel streams to find what caps speed",
            ha="left", va="center", fontsize=8.8, color=fs.MUTED)

    # Two dot-scale lanes comparing per-stream cap vs link/server cap
    # Scale: 0 to 500 MB/s mapped to x in [2.35, 6.65]
    sx0, sx1 = 2.35, 6.65

    def mx(mbps):
        return sx0 + (mbps / 500.0) * (sx1 - sx0)

    # Axis ticks at bottom of burst strip
    y_axis = 0.74
    ax.plot([sx0, sx1], [y_axis, y_axis], color=fs.LINE, lw=1.0)
    for v in (0, 100, 200, 300, 400, 500):
        tx = mx(v)
        ax.plot([tx, tx], [y_axis, y_axis - 0.06], color=fs.LINE, lw=0.9)
        ax.plot([tx, tx], [y_axis, 1.66], color=fs.GRID, lw=0.6, zorder=0)
        ax.text(tx, y_axis - 0.11, f"{v}", ha="center", va="top", fontsize=8.2, color=fs.MUTED)
    ax.text((sx0 + sx1) / 2, 0.42, "Measured Throughput (MB/s)", ha="center", va="center",
            fontsize=8.8, color=fs.INK)

    # Lane 1: Per-stream cap (scales with streams: 120, 240, 440 MB/s)
    y1 = 1.44
    ax.text(0.35, y1 + 0.05, "Per-stream cap", ha="left", va="center", fontsize=9.2, fontweight="bold", color=GREEN)
    ax.text(0.35, y1 - 0.13, "Scales with streams: add more", ha="left", va="center", fontsize=8.0, color=fs.MUTED)
    pts1 = [(120, "4"), (240, "8"), (440, "16 streams")]
    ax.plot([mx(120), mx(440)], [y1, y1], color=GREEN, lw=1.6, zorder=2)
    for mb, lbl in pts1:
        ax.plot([mx(mb)], [y1], "o", ms=6.5, mfc=GREEN, mec="white", mew=1.0, zorder=4)
        ax.text(mx(mb), y1 + 0.11, lbl, ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=GREEN)

    # Lane 2: Link or server cap (flat: 120, 130, 132 MB/s)
    y2 = 0.98
    ax.text(0.35, y2 + 0.05, "Link or server cap", ha="left", va="center", fontsize=9.2, fontweight="bold", color=ORANGE)
    ax.text(0.35, y2 - 0.13, "Flat throughput: stop adding", ha="left", va="center", fontsize=8.0, color=fs.MUTED)
    pts2 = [(120, "4"), (135, "8"), (148, "16")]
    ax.plot([mx(120), mx(148)], [y2, y2], color=ORANGE, lw=1.6, zorder=2)
    for mb, lbl in pts2:
        ax.plot([mx(mb)], [y2], "o", ms=6.0, mfc=ORANGE, mec="white", mew=1.0, zorder=4)
    ax.text(mx(162), y2, "4, 8, and 16 streams saturate at ~140 MB/s", ha="left", va="center",
            fontsize=8.0, color=ORANGE, fontweight="bold")

    fs.title(fig, "Data Locality, Staging, and Egress")
    fs.byline(fig, "Running the driver beside stored data avoids egress; a burst test finds transfer limits")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "data-locality")


if __name__ == "__main__":
    main()
