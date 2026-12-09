"""Local scheduling on one machine: scheduler, resource request, allocation, pending, and scheduler state. Drawn for GLOSSARY.md."""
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
TEAL, TEAL_FILL = fs.GROUPS["teal"]
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]
GOLD, GOLD_FILL = fs.GROUPS["gold"]


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.75)

    # ---------------- Left column: Three agent sessions
    ax.text(1.12, 3.68, "Agent Sessions", ha="center", va="bottom", fontsize=11, fontweight="bold", color=fs.INK)
    fs.box(ax, 1.12, 3.16, 1.54, 0.62, "Run A", "Allocated: 6 cores,\n24 GB", "blue", size=9.5)
    fs.box(ax, 1.12, 2.22, 1.54, 0.62, "Run B", "Allocated: 6 cores,\n22 GB", "teal", size=9.5)

    # Pending session with dashed orange border
    px, py, pw, ph = 1.12, 1.24, 1.54, 0.68
    ax.add_patch(FancyBboxPatch((px - pw / 2, py - ph / 2), pw, ph,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=ORANGE_FILL, ec=ORANGE, lw=1.6, ls=(0, (4, 3))))
    ax.text(px, py + 0.14, "Run C (Pending)", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color=ORANGE)
    ax.text(px, py - 0.12, "Resource request:\n4 cores, 16 GB", ha="center", va="center",
            fontsize=8.3, color=fs.INK, linespacing=1.2)

    # ---------------- Center column: Scheduler + Scheduler State
    sx = 3.55
    fs.box(ax, sx, 2.95, 1.62, 0.78, "Scheduler", "guard.py\nFirst come, first served", "gray", size=10)

    # Scheduler state folder card
    st_x, st_y, st_w, st_h = sx, 1.48, 1.68, 1.08
    ax.add_patch(FancyBboxPatch((st_x - st_w / 2, st_y - st_h / 2), st_w, st_h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=GOLD_FILL, ec=GOLD, lw=1.6))
    ax.text(st_x, st_y + 0.34, "Scheduler State", ha="center", va="center",
            fontsize=9.8, fontweight="bold", color=GOLD)
    ax.text(st_x, st_y - 0.08, "run-a.json   6c  24 GB\nrun-b.json   6c  22 GB\nFree:  0c  5 GB",
            ha="center", va="center", fontsize=8.0, color=fs.INK, family="monospace", linespacing=1.4)

    fs.arrow(ax, (sx, 2.52), (sx, 2.06), "Reads / writes", side="right")

    # Arrows from sessions to Scheduler (no crossing paths)
    fs.arrow(ax, (1.92, 3.16), (2.70, 3.08), "Allocation")
    fs.elbow(ax, [(1.92, 2.22), (2.30, 2.22), (2.30, 2.86), (2.70, 2.86)], "")
    fs.elbow(ax, [(1.92, 1.24), (2.46, 1.24), (2.46, 2.66), (2.70, 2.66)], "")
    ax.text(2.26, 1.08, "Request", ha="center", va="top", fontsize=8.8, color=fs.LINE)

    # ---------------- Right column: One 16-core machine (4x4 core grid)
    mx = 5.82
    ax.text(mx, 3.68, "One Machine (16 Cores)", ha="center", va="bottom",
            fontsize=11, fontweight="bold", color=fs.INK)

    # Outer machine box
    ax.add_patch(FancyBboxPatch((4.86, 1.06), 1.92, 2.48,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                fc="#f8f9fa", ec=fs.GRAY, lw=1.6))

    cell = 0.37
    gap = 0.06
    gx0 = mx - (4 * cell + 3 * gap) / 2
    gy0 = 1.66
    # 16 cores (top to bottom): 6 Run A (blue), 6 Run B (teal), 4 Reserve (orange pale)
    roles = ["A"] * 6 + ["B"] * 6 + ["R"] * 4
    for idx, role in enumerate(roles):
        r = 3 - (idx // 4)
        c = idx % 4
        cx0 = gx0 + c * (cell + gap)
        cy0 = gy0 + r * (cell + gap)
        if role == "A":
            fc, ec, txt, tc = BLUE_FILL, BLUE, "A", BLUE
        elif role == "B":
            fc, ec, txt, tc = TEAL_FILL, TEAL, "B", TEAL
        else:
            fc, ec, txt, tc = ORANGE_FILL, ORANGE, "Res", ORANGE
        ax.add_patch(Rectangle((cx0, cy0), cell, cell, fc=fc, ec=ec, lw=1.3))
        ax.text(cx0 + cell / 2, cy0 + cell / 2, txt, ha="center", va="center",
                fontsize=7.8, fontweight="bold", color=tc)

    ax.text(mx, 1.34, "12 allocated (80%)\n4 reserved (20% headroom)",
            ha="center", va="center", fontsize=8.2, color=fs.MUTED, linespacing=1.25)

    fs.arrow(ax, (4.40, 2.95), (4.82, 2.95), "Grant")

    ax.text(fs.WIDTH / 2, 0.44,
            "Every session reads the scheduler-state files before launching, so Run C waits pending until Run A or B releases cores.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Local Scheduling: Requests, Allocations, and State")
    fs.byline(fig, "Concurrent runs share one machine through a scheduler-state folder without colliding")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "local-scheduler")


if __name__ == "__main__":
    main()
