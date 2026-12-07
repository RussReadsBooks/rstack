"""The design loop and the compute orchestrator under it, with its subagents, repository and machines.
Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"  # the sibling skill, which holds deslopfig
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "2.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GREEN, GREEN_FILL = fs.GROUPS["green"]


def region(ax, x0, y0, x1, y1, name, edge, note, same_line=False):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.12",
                                fc="none", ec=edge, lw=1.2, ls=(0, (4, 3))))
    ax.text(x0 + 0.14, y1 - 0.12, name, ha="left", va="top", fontsize=11, fontweight="bold", color=edge)
    if same_line:
        nx, ny = x0 + 0.14 + fs.measure(name, 11, bold=True)[0] + 0.15, y1 - 0.135
    else:
        nx, ny = x0 + 0.14, y1 - 0.42
    ax.text(nx, ny, note, ha="left", va="top", fontsize=fs.T_SMALL, color=fs.MUTED)


def person(ax, cx, cy):
    """A person: a head over rounded shoulders, named on the left."""
    ax.add_patch(Circle((cx, cy + 0.22), 0.15, fc=BLUE_FILL, ec=BLUE, lw=1.8))
    ax.add_patch(FancyBboxPatch((cx - 0.3, cy - 0.32), 0.6, 0.4, boxstyle="round,pad=0,rounding_size=0.2",
                                fc=BLUE_FILL, ec=BLUE, lw=1.8))
    ax.text(cx - 0.42, cy, "User", ha="right", va="center", fontsize=12, fontweight="bold", color=BLUE)


def repository(ax, cx, cy):
    """A repository: a book with a branch drawn on its cover."""
    w, h = 0.72, 0.9
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                                fc="#f3f4f6", ec=fs.INK, lw=1.6))
    ax.plot([cx - w / 2 + 0.1] * 2, [cy - h / 2 + 0.04, cy + h / 2 - 0.04], color=fs.INK, lw=1.2)
    bx = cx + 0.05
    ax.plot([bx - 0.12, bx - 0.12], [cy - 0.25, cy + 0.25], color=fs.ACCENT, lw=1.8)
    ax.plot([bx - 0.12, bx + 0.12, bx + 0.12], [cy - 0.08, cy + 0.06, cy + 0.25], color=fs.ACCENT, lw=1.8)
    for x, y in ((bx - 0.12, cy - 0.25), (bx - 0.12, cy + 0.25), (bx + 0.12, cy + 0.25)):
        ax.add_patch(Circle((x, y), 0.045, fc="white", ec=fs.ACCENT, lw=1.6, zorder=5))
    ax.text(cx, cy - h / 2 - 0.1, "Repository", ha="center", va="top", fontsize=12, fontweight="bold", color=fs.INK)
    ax.text(cx, cy - h / 2 - 0.37, "Every passing\nchange committed", ha="center", va="top", fontsize=fs.T_SMALL,
            color=fs.MUTED, linespacing=1.35)


def server(ax, x, y, w=0.36, h=0.22):
    """One machine: a rack unit with two drive bays and a light."""
    ax.add_patch(Rectangle((x, y), w, h, fc=GREEN_FILL, ec=GREEN, lw=1.0))
    for k in (0.32, 0.62):
        ax.plot([x + 0.05, x + w - 0.11], [y + h * k] * 2, color=GREEN, lw=0.9)
    ax.add_patch(Circle((x + w - 0.06, y + h * 0.47), 0.022, fc=GREEN, ec="none"))


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=7.15)
    w, h, size = 1.9, 0.8, 12
    cx = 5.05                                   # the column the agent and the orchestrator share

    # the design loop
    region(ax, 0.35, 4.65, 6.85, 6.15, "Design Loop", BLUE,
           "Elon's algorithm: make the requirements less dumb, delete, simplify, accelerate, automate")
    ly = 5.1
    person(ax, 1.85, ly + 0.05)
    fs.box(ax, cx, ly, w, h, "Design Agent", "Proposes designs,\nreads results", "blue", size=size)
    fs.arrow(ax, (2.3, ly + 0.15), (cx - w / 2 - 0.08, ly + 0.15), "Goals and steering")
    fs.arrow(ax, (cx - w / 2 - 0.08, ly - 0.15), (2.3, ly - 0.15), "Results and advice", side="below")

    # the compute loop
    region(ax, 0.35, 0.42, 6.85, 4.15, "Compute Loop", GREEN, "Bottleneck loop: observe, orient, decide, act",
           same_line=True)
    oy, ow = 3.45, 2.4
    fs.box(ax, cx, oy, ow, h, "Compute Orchestrator", "Answers fast, and gets\nfaster between questions",
           "accent", size=size)
    fs.arrow(ax, (cx - 0.3, ly - h / 2 - 0.06), (cx - 0.3, oy + h / 2 + 0.06), "Questions", side="left")
    fs.arrow(ax, (cx + 0.3, oy + h / 2 + 0.06), (cx + 0.3, ly - h / 2 - 0.06), "Answers", side="right")

    # the retrospective: a loop on the orchestrator's left side
    lx = cx - ow / 2
    ax.add_patch(FancyArrowPatch((lx - 0.04, oy + 0.22), (lx - 0.04, oy - 0.22), arrowstyle="-|>",
                                 mutation_scale=11, lw=1.5, color=fs.ACCENT, connectionstyle="arc3,rad=1.3"))
    ax.text(lx - 0.42, oy, "Retrospective,\nbetween questions", ha="right", va="center", fontsize=fs.T_SMALL,
            color=fs.ACCENT, linespacing=1.35)

    # the subagents, and everything they write
    sx, sy, sw, sh = 1.2, 1.85, 1.5, 1.9
    fs.box(ax, sx, sy, sw, sh, "Subagents", "Write the code\nfor every ticket", "green", size=size)
    fs.elbow(ax, [(cx - 0.75, oy - h / 2 - 0.06), (cx - 0.75, sy + 0.82), (sx + sw / 2 + 0.06, sy + 0.82)],
             "Tickets", leg=1)
    rx, ry = 3.15, sy - 0.02
    repository(ax, rx, ry)
    work = ["Tests", "Drivers", "Fan-out", "Roll-up", "Fixes"]
    for i, name in enumerate(work):
        y = ry + 0.44 - i * 0.22
        fs.arrow(ax, (sx + sw / 2 + 0.06, y), (rx - 0.42, y))
        ax.text(sx + sw / 2 + 0.1, y + 0.04, name, ha="left", va="bottom", fontsize=8.5, color=fs.LINE)

    # the machines: an army of them
    gx0, gy0, cols, rows, dx, dy = 4.25, 1.35, 6, 5, 0.4, 0.26
    for r in range(rows):
        for c in range(cols):
            server(ax, gx0 + c * dx, gy0 + r * dy)
    top = gy0 + rows * dy
    fs.arrow(ax, (rx + 0.42, ry), (gx0 - 0.08, ry), "Releases", side="below")
    fs.arrow(ax, (cx - 0.3, oy - h / 2 - 0.06), (cx - 0.3, top + 0.06), "Tasks", side="right")
    fs.arrow(ax, (cx + 0.3, top + 0.06), (cx + 0.3, oy - h / 2 - 0.06), "Results", side="right")
    mid = gx0 + (cols * dx - 0.04) / 2
    ax.text(mid, gy0 - 0.1, "Machines", ha="center", va="top", fontsize=12, fontweight="bold", color=GREEN)
    ax.text(mid, gy0 - 0.37, "Every core here, and rented\nones by the hundred", ha="center", va="top",
            fontsize=fs.T_SMALL, color=fs.MUTED, linespacing=1.35)

    fs.title(fig, "A Design Loop and Its Compute Orchestrator")
    fs.byline(fig, "Questions go down, answers come back, and the code gets faster every time")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "two-loops")


if __name__ == "__main__":
    main()
