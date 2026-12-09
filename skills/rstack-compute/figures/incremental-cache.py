"""Content-addressed caching and incremental computation across stages. Drawn for GLOSSARY.md."""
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
GOLD, GOLD_FILL = fs.GROUPS["gold"]
ACCENT_FILL = "#f8e6e0"


def pill(ax, cx, cy, w, h, text, edge, fill, bold=False):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=fill, ec=edge, lw=1.3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=8.5,
            fontweight="bold" if bold else "normal", color=edge if bold else fs.INK)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)

    # ---------------- Top section: Cache key and Cache lookup
    ax.text(0.35, 3.88, "1. Cache Key Lookup", ha="left", va="center",
            fontsize=11.5, fontweight="bold", color=fs.INK)

    # Four inputs into the hash
    inputs = ["Stage name", "Cache version", "Parameters", "Input hashes"]
    iy = [3.54, 3.24, 2.94, 2.64]
    ix, iw, ih = 1.02, 1.32, 0.23
    for y, label in zip(iy, inputs):
        pill(ax, ix, y, iw, ih, label, BLUE, BLUE_FILL)

    # Bracket / fan into Cache Key box
    hx = 2.60
    hy = 3.09
    for y in iy:
        ax.plot([ix + iw / 2 + 0.04, 1.90, 1.90], [y, y, hy], color=fs.LINE, lw=1.0)
    fs.arrow(ax, (1.90, hy), (hx - 0.54, hy), "")
    fs.box(ax, hx, hy, 1.04, 0.68, "Cache Key", "a7f3c9...", "gold", size=10.5)

    # Cache store
    cx = 4.28
    fs.arrow(ax, (hx + 0.56, hy), (cx - 0.60, hy), "Lookup")
    fs.box(ax, cx, hy, 1.14, 0.68, "Cache", "Key to result", "gray", size=10.5)

    # Fork to Hit / Miss
    ox = 6.08
    y_hit, y_miss = 3.44, 2.74
    fs.elbow(ax, [(cx + 0.60, hy + 0.12), (5.16, hy + 0.12), (5.16, y_hit), (ox - 0.78, y_hit)], "")
    fs.elbow(ax, [(cx + 0.60, hy - 0.12), (5.16, hy - 0.12), (5.16, y_miss), (ox - 0.78, y_miss)], "")
    fs.box(ax, ox, y_hit, 1.50, 0.54, "Cache Hit", "Reuse stored result", "green", size=10)
    fs.box(ax, ox, y_miss, 1.50, 0.54, "Cache Miss", "Compute and store", "accent", size=10)

    # Divider
    ax.plot([0.35, 6.85], [2.32, 2.32], color=fs.GRID, lw=1.0)

    # ---------------- Bottom section: Incremental computation on Run 2
    ax.text(0.35, 2.08, "2. Incremental Computation on Run 2", ha="left", va="center",
            fontsize=11.5, fontweight="bold", color=fs.INK)
    ax.text(3.38, 2.08, "One parameter changed in Stage 2 (Branch B)", ha="left", va="center",
            fontsize=fs.T_SMALL, color=fs.MUTED)

    s1x, s2x, s3x = 1.28, 3.60, 5.92
    ya, yb = 1.54, 0.84
    bw, bh = 1.56, 0.52

    fs.box(ax, s1x, ya, bw, bh, "Stage 1A: Prep", "Cache hit (reused)", "green", size=9.5)
    fs.box(ax, s1x, yb, bw, bh, "Stage 1B: Prep", "Cache hit (reused)", "green", size=9.5)
    fs.box(ax, s2x, ya, bw, bh, "Stage 2A: Solve", "Cache hit (reused)", "green", size=9.5)
    fs.box(ax, s2x, yb, bw, bh, "Stage 2B: Solve", "Param changed: run", "accent", size=9.5)
    fs.box(ax, s3x, (ya + yb) / 2, 1.62, 0.62, "Stage 3: Roll-Up", "Downstream: run", "accent", size=9.5)

    fs.arrow(ax, (s1x + bw / 2 + 0.05, ya), (s2x - bw / 2 - 0.05, ya), "Upstream")
    fs.arrow(ax, (s1x + bw / 2 + 0.05, yb), (s2x - bw / 2 - 0.05, yb), "")
    fs.elbow(ax, [(s2x + bw / 2 + 0.05, ya), (4.76, ya), (4.76, (ya + yb) / 2 + 0.14), (s3x - 0.84, (ya + yb) / 2 + 0.14)], "")
    fs.elbow(ax, [(s2x + bw / 2 + 0.05, yb), (4.76, yb), (4.76, (ya + yb) / 2 - 0.14), (s3x - 0.84, (ya + yb) / 2 - 0.14)], "")

    ax.text(fs.WIDTH / 2, 0.40,
            "Unchanged upstream stages return stored results; only the edited stage and its downstream stages execute.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Content-Addressed Caching and Incremental Runs")
    fs.byline(fig, "Each result is filed under a dependency hash so later runs skip unchanged stages")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "incremental-cache")


if __name__ == "__main__":
    main()
