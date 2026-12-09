"""How a job is cut up: one job, its tasks, its chunk size, and one unit. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"  # the sibling skill, which holds deslopfig
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.2"
ROWS, COLS = 4, 6          # 4 tasks, at a chunk size of 6 units
CELL = 0.34                # one unit, in inches
EDGE, FILL = fs.GROUPS["blue"]


def cells(ax, x0, y0, rows, cols, gap=0.0, cell=CELL, lw=0.9):
    """A block of unit cells with its bottom-left corner at (x0, y0). gap separates the rows."""
    for r in range(rows):
        for c in range(cols):
            ax.add_patch(Rectangle((x0 + c * cell, y0 + r * (cell + gap)), cell, cell, fc=FILL, ec=EDGE, lw=lw))


def outline(ax, x0, y0, w, h):
    ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec=EDGE, lw=2.0))


def name(ax, x, y, text, byline):
    ax.text(x, y, text, ha="center", va="bottom", fontsize=13, fontweight="bold", color=EDGE)
    ax.text(x, y - 0.1, byline, ha="center", va="top", fontsize=fs.T_SMALL, color=fs.MUTED, linespacing=1.35)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.72)
    w, h = COLS * CELL, ROWS * CELL
    gap = 0.15
    stack = h + (ROWS - 1) * gap
    mid = 2.04                                  # the height all three blocks are centered on

    # the job: every unit, in one block
    bx = 0.38
    cells(ax, bx, mid - h / 2, ROWS, COLS)
    outline(ax, bx, mid - h / 2, w, h)

    # the tasks: the same units, pulled apart row by row
    cx = 3.14
    cy0 = mid - stack / 2
    cells(ax, cx, cy0, ROWS, COLS, gap=gap)
    for r in range(ROWS):
        outline(ax, cx, cy0 + r * (CELL + gap), w, CELL)

    # chunk size bracket below the bottom task
    yb = cy0 - 0.12
    ax.plot([cx, cx, cx + w, cx + w], [yb + 0.06, yb, yb, yb + 0.06], color=fs.ACCENT, lw=1.5)
    ax.text(cx + w / 2, yb - 0.09, f"Chunk Size: {COLS} units per task",
            ha="center", va="top", fontsize=fs.T_SMALL, fontweight="bold", color=fs.ACCENT)

    # one unit, drawn large, taken from the end of the top task
    big = 0.72
    ux = 5.98
    ax.add_patch(Rectangle((ux, mid - big / 2), big, big, fc=FILL, ec=EDGE, lw=2.0))
    top = cy0 + (ROWS - 1) * (CELL + gap)
    for y_small, y_big in ((top + CELL, mid + big / 2), (top, mid - big / 2)):
        ax.plot([cx + w, ux], [y_small, y_big], color=fs.GRAY, lw=0.9)

    fs.arrow(ax, (bx + w + 0.12, mid), (cx - 0.12, mid), "Fan-out")

    label_y = mid + stack / 2 + 0.56
    name(ax, bx + w / 2, label_y, "Job", "All the work submitted\nin one request")
    name(ax, cx + w / 2, label_y, "Tasks", "What one worker\nexecutes at a time")
    name(ax, ux + big / 2, label_y, "Unit", "The smallest piece\ncomputed on its own")

    ax.text(fs.WIDTH / 2, 0.44,
            "Example: 24 units in 4 tasks. Smaller chunks balance load across workers; larger chunks cut per-task overhead.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)
    fs.title(fig, "A Job, Its Tasks and Its Units")
    fs.byline(fig, "One request sliced into tasks, each holding one chunk size of independent units")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "job-task-unit")


if __name__ == "__main__":
    main()
