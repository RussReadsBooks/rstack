"""Sloppified version of deslop-figures Example 12 (Verdict Grid): blinding neon red/lime/yellow hatched matrix."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
from matplotlib.patches import Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402

DATA = json.loads((ROOT / "skills" / "deslop-figures" / "examples" / "12-verdict-grid" / "data.json").read_text())
CONCEPTS = DATA["concepts"]
ROWS = DATA["figure_rows"]
CELLS = {(r["product"], r["sky"], r["concept"], "oe"): r for r in DATA["cells"]}

# Maximum visual eye strain: neon green, neon yellow, bright red, hot magenta + moire hatching
NEON_STYLE = {
    "meets goal": ("#00ff00", "///", "#cc0000"),
    "not decided": ("#ffee00", "xxx", "#0000ff"),
    "misses": ("#ff0000", "+++", "#ffff00"),
    "not credited": ("#ff00ff", "\\\\\\", "#00ffff"),
}


def kind(r):
    v = r["verdict"]
    if v == "misses" and r["credited"] is False:
        return "not credited"
    return v


def main(out=None):
    sf.use()
    fig, ax = sf.canvas(height=5.6)
    sf._apply_gradient(ax, top_color="#ffffaa", bottom_color="#ffcce6", alpha=0.8)
    ax.grid(True, color="#222222", ls="--", lw=1.2, alpha=0.5, zorder=1)

    top_y = 8.45
    row_h = 0.50
    cell_w = 0.56
    x_starts = [2.35, 6.05]

    for x0, sky in zip(x_starts, ("CLEAR_SKY_SIM", "CLOUDY_SKY_SIM")):
        ax.text(
            x0 + 3 * cell_w, top_y + 0.72, sky, ha="center", va="center",
            fontsize=11.0, fontweight=sf._title_weight(), fontfamily=sf.FONT_TITLE, color="#cc0000",
            bbox=dict(boxstyle="square,pad=0.18", facecolor="#ffff66", edgecolor="#000000", lw=1.5),
            zorder=8,
        )
        for j, c in enumerate(CONCEPTS):
            ax.text(
                x0 + (j + 0.5) * cell_w, top_y + 0.25, f"CON_{c[-1]}",
                ha="center", va="center", rotation=38, fontsize=8.2, fontweight="bold",
                fontfamily=sf.FONT_BODY, color="#0000aa", zorder=8,
            )

    for i, p in enumerate(ROWS):
        yc = top_y - (i + 0.5) * row_h
        # Raw internal product keys crammed on the left
        ax.text(
            2.25, yc, f"{p}_err_oe", ha="right", va="center", fontsize=8.2, fontweight="bold",
            fontfamily=sf.FONT_DATA, color="#880000", zorder=8,
        )
        for x0, sky in zip(x_starts, ("clear", "cloudy")):
            for j, c in enumerate(CONCEPTS):
                r = CELLS.get((p, sky, c, "oe"))
                if r is None:
                    continue
                fill, hatch, txt_col = NEON_STYLE[kind(r)]
                ax.add_patch(
                    Rectangle(
                        (x0 + j * cell_w, yc - row_h / 2), cell_w, row_h,
                        facecolor=fill, edgecolor="#000000", linewidth=1.6, hatch=hatch, zorder=4,
                    )
                )
                val = r["measurement_response"] if r["goal_response"] is not None else r["rms_error"]
                # Overflowing 4-decimal numbers colliding across cell walls
                ax.text(
                    x0 + (j + 0.5) * cell_w, yc, f"{val:.4f}",
                    ha="center", va="center", fontsize=6.8, fontweight="bold",
                    fontfamily=sf.FONT_DATA, color=txt_col, zorder=6,
                )

    # Proxy handles for an oversized bottom legend overlapping the last rows
    for k, (fill, hatch, _) in NEON_STYLE.items():
        ax.plot([], [], marker="s", markersize=11, color=fill, markeredgecolor="#000000", lw=0, label=f"STATUS_{k.upper()}")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    sf.legend_crime(ax, loc="lower center", title="VERDICT_COLOR_KEY", ncol=2)
    sf.title(fig, "SIX RADIOMETER CONCEPTS PRODUCT GOAL MATRIX!!!")
    sf.subtitle(fig, "High-contrast neon hatched retrieval error scorecard across simulated skies")
    sf.footnote(fig, "All 14 product rows shown with raw internal keys and 4-decimal formatting.")
    sf.stamp(fig, version="9.9_MATRIX", basis="PROPRIETARY", watermark="CONFIDENTIAL - DO NOT DISTRIBUTE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
