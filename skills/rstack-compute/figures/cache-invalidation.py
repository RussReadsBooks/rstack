"""Cache invalidation: stale results, clean invalidation, and over-invalidation. Drawn for GLOSSARY.md."""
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
ACCENT_FILL = "#f8e6e0"


def stage_card(ax, cx, cy, w, h, title, status, edge, fill, status_col=None):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.06", fc=fill, ec=edge, lw=1.4))
    ax.text(cx, cy + 0.08, title, ha="center", va="center", fontsize=9.0, fontweight="bold", color=fs.INK)
    ax.text(cx, cy - 0.11, status, ha="center", va="center", fontsize=8.0, color=status_col or edge)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)

    cols = [1.30, 3.60, 5.90]
    cw = 1.98

    # Vertical column dividers
    for dx in (2.45, 4.75):
        ax.plot([dx, dx], [0.58, 3.92], color=fs.GRID, lw=1.0)

    # Column headers
    headers = [
        (cols[0], "Stale Result", "Key omits a dependency", RED),
        (cols[1], "Clean Invalidation", "Key matches real inputs", GREEN),
        (cols[2], "Over-Invalidation", "Key hashes unrelated files", ORANGE),
    ]
    for cx, title, sub, col in headers:
        ax.text(cx, 3.84, title, ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=col)
        ax.text(cx, 3.77, sub, ha="center", va="top", fontsize=8.5, color=fs.MUTED)

    # Edit / trigger banners
    edits = [
        (cols[0], "Fix Stage 2 math\nCache version left at v1", RED, RED_FILL),
        (cols[1], "Fix Stage 2 math\nRaise cache version to v2", GOLD, GOLD_FILL),
        (cols[2], "Edit README.md\nKey hashes entire repo", ORANGE, ORANGE_FILL),
    ]
    ey = 3.24
    for cx, txt, edge, fill in edits:
        ax.add_patch(FancyBboxPatch((cx - cw / 2, ey - 0.24), cw, 0.48,
                                    boxstyle="round,pad=0,rounding_size=0.06", fc=fill, ec=edge, lw=1.2))
        ax.text(cx, ey, txt, ha="center", va="center", fontsize=8.2, color=fs.INK, linespacing=1.25)

    # Stage rows (y positions for Stages 1, 2, 3)
    ys = [2.46, 1.76, 1.06]
    sh = 0.46
    sw = 1.82

    # Column 1: Stale result
    stage_card(ax, cols[0], ys[0], sw, sh, "Stage 1: Prep", "Cache hit (key unchanged)", GREEN, GREEN_FILL)
    stage_card(ax, cols[0], ys[1], sw, sh, "Stage 2: Solve", "Wrong hit: returns old bug", RED, RED_FILL)
    stage_card(ax, cols[0], ys[2], sw, sh, "Stage 3: Roll-Up", "Wrong hit: stale output", RED, RED_FILL)

    # Column 2: Clean invalidation
    stage_card(ax, cols[1], ys[0], sw, sh, "Stage 1: Prep", "Cache hit (reused)", GREEN, GREEN_FILL)
    stage_card(ax, cols[1], ys[1], sw, sh, "Stage 2: Solve", "New key: recomputes", fs.ACCENT, ACCENT_FILL)
    stage_card(ax, cols[1], ys[2], sw, sh, "Stage 3: Roll-Up", "Downstream: recomputes", fs.ACCENT, ACCENT_FILL)

    # Column 3: Over-invalidation
    stage_card(ax, cols[2], ys[0], sw, sh, "Stage 1: Prep", "New key: recomputes", ORANGE, ORANGE_FILL)
    stage_card(ax, cols[2], ys[1], sw, sh, "Stage 2: Solve", "New key: recomputes", ORANGE, ORANGE_FILL)
    stage_card(ax, cols[2], ys[2], sw, sh, "Stage 3: Roll-Up", "New key: recomputes", ORANGE, ORANGE_FILL)

    # Vertical arrows connecting stages in each column
    for cx in cols:
        for i in range(2):
            fs.arrow(ax, (cx, ys[i] - sh / 2 - 0.02), (cx, ys[i + 1] + sh / 2 + 0.02), "")

    # Bottom verdicts
    verdicts = [
        (cols[0], "Silent bad results", RED),
        (cols[1], "Minimum recompute; old entries stay", GREEN),
        (cols[2], "Wasted compute; identical results", ORANGE),
    ]
    for cx, txt, col in verdicts:
        ax.text(cx, 0.63, txt, ha="center", va="center", fontsize=8.6, fontweight="bold", color=col)

    ax.text(fs.WIDTH / 2, 0.38,
            "Cache invalidation never deletes files: changing the cache key bypasses old entries so the stage recomputes.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Cache Invalidation: Stale Results and Over-Invalidation")
    fs.byline(fig, "How cache key scope decides whether an edit recomputes too little, enough, or too much")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "cache-invalidation")


if __name__ == "__main__":
    main()
