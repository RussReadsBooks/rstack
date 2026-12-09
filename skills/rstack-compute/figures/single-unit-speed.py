"""Speed before parallelism: established package, vectorize, port, handler, and telemetry. Drawn for GLOSSARY.md."""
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
TEAL, TEAL_FILL = fs.GROUPS["teal"]
GOLD, GOLD_FILL = fs.GROUPS["gold"]
ACCENT_FILL = "#f8e6e0"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.85)

    # Top section: three execution tiers for the same 1,000-element math
    x_lbl = 0.35
    x_bar = 2.38
    max_w = 3.55
    x_spd = 6.85
    row_h = 0.48

    rows = [
        (3.45, "Scalar Loop", "One number per step\nin interpreted code", fs.GRAY, "#f3f4f6", "1x", "scalar"),
        (2.60, "Vectorize + Package", "One array call in compiled\nC++ or Fortran", BLUE, BLUE_FILL, "~30x", "vec"),
        (1.75, "Port to GPU", "Parallel kernel across\nthousands of lanes", fs.ACCENT, ACCENT_FILL, "~200x", "gpu"),
    ]

    ax.text(x_bar, 3.86, "Wall-clock time for one unit (shorter is faster)",
            ha="left", va="bottom", fontsize=fs.T_SMALL, color=fs.MUTED)
    ax.text(x_spd, 3.86, "Speedup", ha="right", va="bottom", fontsize=fs.T_SMALL, fontweight="bold", color=fs.INK)

    for y, title, sub, edge, fill, speed, kind in rows:
        ax.text(x_lbl, y + 0.08, title, ha="left", va="bottom", fontsize=11, fontweight="bold", color=edge)
        ax.text(x_lbl, y + 0.01, sub, ha="left", va="top", fontsize=8.5, color=fs.MUTED, linespacing=1.25)

        if kind == "scalar":
            n = 16
            gap = 0.04
            cw = (max_w - (n - 1) * gap) / n
            for i in range(n):
                ax.add_patch(Rectangle((x_bar + i * (cw + gap), y - row_h / 2), cw, row_h,
                                       fc=fill, ec=edge, lw=1.1))
        elif kind == "vec":
            vw = 1.28
            ax.add_patch(FancyBboxPatch((x_bar, y - row_h / 2), vw, row_h,
                                        boxstyle="round,pad=0,rounding_size=0.05", fc=fill, ec=edge, lw=1.7))
            for k in range(1, 8):
                lx = x_bar + k * vw / 8
                ax.plot([lx, lx], [y - row_h / 2 + 0.04, y + row_h / 2 - 0.04], color=edge, lw=0.6, alpha=0.45)
            ax.text(x_bar + vw + 0.14, y, "Established package\n(NumPy, SciPy, solver)",
                    ha="left", va="center", fontsize=8.5, color=fs.MUTED, linespacing=1.25)
        else:
            gw = 0.34
            ax.add_patch(FancyBboxPatch((x_bar, y - row_h / 2), gw, row_h,
                                        boxstyle="round,pad=0,rounding_size=0.04", fc=fill, ec=edge, lw=1.8))
            for r in range(1, 4):
                ly = y - row_h / 2 + r * row_h / 4
                ax.plot([x_bar + 0.03, x_bar + gw - 0.03], [ly, ly], color=edge, lw=0.6, alpha=0.5)
            ax.text(x_bar + gw + 0.14, y, "Check precision: 32-bit floats on L4/A10G;\n64-bit math on A100, H100, or CPU",
                    ha="left", va="center", fontsize=8.5, color=fs.MUTED, linespacing=1.25)

        ax.text(x_spd, y, speed, ha="right", va="center", fontsize=11.5, fontweight="bold",
                color=edge if kind != "scalar" else fs.MUTED)

    # Divider
    ax.plot([0.35, 6.85], [1.28, 1.28], color=fs.GRID, lw=1.0)

    # Bottom section: Handler wrapper + Telemetry
    ax.text(0.35, 1.07, "Handler", ha="left", va="center", fontsize=12, fontweight="bold", color=fs.INK)
    ax.text(1.12, 1.07, "The code one worker runs per task", ha="left", va="center",
            fontsize=fs.T_SMALL, color=fs.MUTED)

    steps = [
        (0.95, 1.15, "Load Inputs", "Read unit data", "gray"),
        (2.55, 1.35, "Core Math", "Package or GPU", "accent"),
        (4.25, 1.35, "Validate", "Shape and bounds", "green"),
        (6.02, 1.55, "Write + Telemetry", "Result, time, hash", "gold"),
    ]
    sy = 0.65
    sh = 0.56
    for cx, w, name, sub, col in steps:
        fs.box(ax, cx, sy, w, sh, name, sub, col, size=9.5)
    for i in range(len(steps) - 1):
        x0 = steps[i][0] + steps[i][1] / 2 + 0.04
        x1 = steps[i + 1][0] - steps[i + 1][1] / 2 - 0.04
        fs.arrow(ax, (x0, sy), (x1, sy), "")

    fs.title(fig, "Speed Before Parallelism")
    fs.byline(fig, "Cutting single-unit time inside a handler before renting more machines")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "single-unit-speed")


if __name__ == "__main__":
    main()
