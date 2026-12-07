"""One run, from fan-out to roll-up: the driver, the work queue, the workers and the results. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"  # the sibling skill, which holds deslopfig
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
GREEN, GREEN_FILL = fs.GROUPS["green"]
ACCENT_FILL = "#f8e6e0"

X0, X1 = 2.6, 6.8                      # the left and right edges of the three rows
STRIPS, STRIP_H, STRIP_GAP = 9, 0.2, 0.075
MACHINES, BOX_GAP, BOX_H, CORE = 5, 0.075, 0.94, 0.66


def strips(ax, y, edge, fill):
    w = (X1 - X0 - (STRIPS - 1) * STRIP_GAP) / STRIPS
    for i in range(STRIPS):
        ax.add_patch(Rectangle((X0 + i * (w + STRIP_GAP), y - STRIP_H / 2), w, STRIP_H, fc=fill, ec=edge, lw=1.6))


def machine(ax, cx, cy, w, named=False):
    """A rented machine with one core, and the worker that keeps it busy."""
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - BOX_H / 2), w, BOX_H, boxstyle="round,pad=0,rounding_size=0.09",
                                fc="#f3f4f6", ec=fs.GRAY, lw=1.7))
    ax.add_patch(Rectangle((cx - CORE / 2, cy - CORE / 2), CORE, CORE, fc="white", ec=fs.GRAY, lw=1.2))
    ax.add_patch(FancyBboxPatch((cx - 0.28, cy - 0.25), 0.56, 0.24, boxstyle="round,pad=0,rounding_size=0.07",
                                fc=ACCENT_FILL, ec=fs.ACCENT, lw=1.5))
    if named:
        ax.text(cx, cy + 0.17, "Core", ha="center", va="center", fontsize=fs.T_SMALL, color=fs.MUTED)
        ax.text(cx, cy - 0.13, "Worker", ha="center", va="center", fontsize=fs.T_SMALL - 0.5, fontweight="bold",
                color=fs.ACCENT)


def heading(ax, x, y, text, note, color):
    ax.text(x, y, text, ha="left", va="bottom", fontsize=13, fontweight="bold", color=color)
    if note:
        ax.text(x + fs.measure(text, 13, bold=True)[0] + 0.1, y + 0.01, note, ha="left", va="bottom",
                fontsize=fs.T_SMALL, color=fs.MUTED)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)
    y_queue, y_machines, y_results = 3.48, 2.22, 0.56
    flow_x = 6.0                                    # where the two downward arrows run
    w = (X1 - X0 - (MACHINES - 1) * BOX_GAP) / MACHINES
    centers = [X0 + w / 2 + i * (w + BOX_GAP) for i in range(MACHINES)]

    # the driver, which performs the fan-out and the roll-up
    dx, dy, dw, dh = 1.05, (y_queue + y_results) / 2, 1.4, 1.5
    fs.box(ax, dx, dy, dw, dh, "Driver", "Runs beside\nthe data", "gray")
    fs.elbow(ax, [(dx, dy + dh / 2 + 0.06), (dx, y_queue), (X0 - 0.1, y_queue)], "Fan-out", leg=1)
    fs.elbow(ax, [(X0 - 0.1, y_results), (dx, y_results), (dx, dy - dh / 2 - 0.06)], "Roll-up", leg=0)

    # the work queue
    heading(ax, X0, y_queue + 0.22, "Work Queue", "Tasks waiting for a free worker", BLUE)
    strips(ax, y_queue, BLUE, BLUE_FILL)

    # parallelism: the workers executing at the same instant
    y_p = y_machines + BOX_H / 2 + 0.15
    left, right = centers[0] - CORE / 2, centers[-1] + CORE / 2
    ax.plot([left, left, right, right], [y_p - 0.08, y_p, y_p, y_p - 0.08], color=fs.ACCENT, lw=1.5)
    heading(ax, left, y_p + 0.08, "Parallelism", f"{MACHINES} workers at once", fs.ACCENT)
    fs.arrow(ax, (flow_x, y_queue - 0.2), (flow_x, y_p + 0.1), "Next task", side="left")

    # the rented machines
    for i, cx in enumerate(centers):
        machine(ax, cx, y_machines, w, named=i == 0)
    name_y = y_machines - BOX_H / 2 - 0.14
    ax.text(4.2, name_y, "Machines", ha="center", va="top", fontsize=13, fontweight="bold", color=fs.INK)
    ax.text(4.2, name_y - 0.27, "One instance type across the fleet,\nsuch as an L4 GPU", ha="center", va="top",
            fontsize=fs.T_SMALL, color=fs.MUTED, linespacing=1.35)

    # the results
    fs.arrow(ax, (flow_x, y_machines - BOX_H / 2 - 0.1), (flow_x, y_results + 0.2), "Result", side="left")
    heading(ax, X0, y_results + 0.2, "Results", "One output per task", GREEN)
    strips(ax, y_results, GREEN, GREEN_FILL)

    fs.title(fig, "A Run, from Fan-Out to Roll-Up")
    fs.byline(fig, "Each free worker pulls the next task from the queue and writes its result")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "fan-out-roll-up")


if __name__ == "__main__":
    main()
