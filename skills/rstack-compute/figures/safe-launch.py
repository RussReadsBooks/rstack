"""Safe launches: speculative execution, smoke test, circuit breaker, guardrails, and teardown. Drawn for GLOSSARY.md."""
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
RED_FILL = "#fdeaea"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)

    # ---------------- Top section: Speculative execution + Smoke test + Circuit breaker
    ax.text(0.35, 3.92, "1. Speculative Execution and Fail-Fast Controls", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)

    # Launch box on left
    lx, ly = 0.88, 2.94
    fs.box(ax, lx, ly, 1.04, 0.72, "Launch", "t = 0", "gray", size=10)

    # Fork to Smoke Test (top track) and Main Fleet (bottom track)
    y_smoke = 3.42
    y_fleet = 2.46
    fs.elbow(ax, [(lx + 0.54, ly + 0.14), (1.72, ly + 0.14), (1.72, y_smoke), (2.06, y_smoke)], "")
    fs.elbow(ax, [(lx + 0.54, ly - 0.14), (1.72, ly - 0.14), (1.72, y_fleet), (2.06, y_fleet)], "")

    # Smoke Test track
    fs.box(ax, 2.92, y_smoke, 1.66, 0.58, "Smoke Test", "Smallest + largest unit", "teal", size=9.5)

    # Pass / Fail outcomes from smoke test
    fs.arrow(ax, (3.78, y_smoke + 0.10), (4.60, y_smoke + 0.16), "")
    fs.arrow(ax, (3.78, y_smoke - 0.10), (4.60, y_smoke - 0.16), "")
    ax.add_patch(FancyBboxPatch((4.64, y_smoke + 0.02), 2.22, 0.28,
                                boxstyle="round,pad=0,rounding_size=0.05", fc=GREEN_FILL, ec=GREEN, lw=1.2))
    ax.text(5.75, y_smoke + 0.16, "Pass: 0 s wait, save reference", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=GREEN)

    ax.add_patch(FancyBboxPatch((4.64, y_smoke - 0.32), 2.22, 0.28,
                                boxstyle="round,pad=0,rounding_size=0.05", fc=RED_FILL, ec=RED, lw=1.2))
    ax.text(5.75, y_smoke - 0.18, "Fail: cancel fleet immediately", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color=RED)

    # Main Fleet track + Circuit Breaker
    fs.box(ax, 2.92, y_fleet, 1.66, 0.58, "Main Fleet", "Starts at same instant", "blue", size=9.5)
    fs.arrow(ax, (3.78, y_fleet), (4.60, y_fleet), "Monitor")

    ax.add_patch(FancyBboxPatch((4.64, y_fleet - 0.29), 2.22, 0.58,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=RED_FILL, ec=RED, lw=1.4))
    ax.text(5.75, y_fleet + 0.10, "Circuit Breaker", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color=RED)
    ax.text(5.75, y_fleet - 0.12, "Halts dispatch if failures pass limit", ha="center", va="center",
            fontsize=8.0, color=fs.INK)

    # Divider
    ax.plot([0.35, 6.85], [1.96, 1.96], color=fs.GRID, lw=1.0)

    # ---------------- Bottom section: Five Guardrails set at launch + Teardown
    ax.text(0.35, 1.74, "2. Five Launch Guardrails", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)
    ax.text(2.42, 1.74, "Limits set on every run so a mistake cannot keep burning compute",
            ha="left", va="center", fontsize=8.5, color=fs.MUTED)

    cards = [
        ("Timeout", "Max task and\nworker duration", "Provider stops", fs.ACCENT, "#f8e6e0"),
        ("Idle Timeout", "Shuts down\nfree workers", "Provider stops", fs.ACCENT, "#f8e6e0"),
        ("Memory Limit", "Max RAM per\nworker", "Provider stops", fs.ACCENT, "#f8e6e0"),
        ("Spend Alert", "Triggers at\n1.6x estimate", "Alert only", ORANGE, ORANGE_FILL),
        ("Tag + Teardown", "Names job on\nevery resource", "Clean delete", GOLD, GOLD_FILL),
    ]
    n = len(cards)
    x_start, x_end = 0.35, 6.85
    gap = 0.10
    cw = (x_end - x_start - (n - 1) * gap) / n
    cy, ch = 1.06, 0.96

    for i, (title, desc, badge, edge, fill) in enumerate(cards):
        cx = x_start + i * (cw + gap) + cw / 2
        ax.add_patch(FancyBboxPatch((cx - cw / 2, cy - ch / 2), cw, ch,
                                    boxstyle="round,pad=0,rounding_size=0.07", fc=fill, ec=edge, lw=1.3))
        ax.text(cx, cy + 0.28, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color=edge)
        ax.text(cx, cy - 0.02, desc, ha="center", va="center", fontsize=7.8, color=fs.INK, linespacing=1.2)
        ax.text(cx, cy - 0.34, badge, ha="center", va="center", fontsize=7.5, fontweight="bold", color=fs.MUTED)

    ax.text(fs.WIDTH / 2, 0.40,
            "At run end, teardown uses the job tag to stop and delete every rented machine and leftover resource.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Speculative Smoke Tests, Circuit Breakers, and Guardrails")
    fs.byline(fig, "Catching bad runs at launch with no extra wait, while five guardrails bound every worker")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "safe-launch")


if __name__ == "__main__":
    main()
