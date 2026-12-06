"""Sloppified version of deslop-figures Example 14 (Data Product Diagram): clipart shapes, tangled arrows, and grid."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
from matplotlib.patches import Ellipse, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402


def main(out=None):
    sf.use()
    fig, ax = sf.canvas(height=4.8)
    sf._apply_gradient(ax, top_color="#ffd6f5", bottom_color="#d6fffa", alpha=0.88)
    # Put a heavy dark dashed grid behind a flowchart for no reason
    ax.set_xticks(range(0, 11))
    ax.set_yticks(range(0, 7))
    ax.set_xticklabels([])
    ax.set_yticklabels([])
    ax.grid(True, color="#333333", ls="--", lw=1.3, alpha=0.65, zorder=1)

    # Box 1: giant neon lime hatched oval with shadow
    e1 = Ellipse((1.75, 3.65), 2.7, 2.25, facecolor="#00ff00", edgecolor="#000000", lw=3.0, hatch="///", zorder=4)
    e1.set_path_effects(sf.SHADOW)
    ax.add_patch(e1)
    ax.text(
        1.75, 3.65, "STAGE 1:\nINSTRUMENT\n183 GHz Limb\nSounder (50 km)",
        ha="center", va="center", fontsize=8.8, fontweight="bold", fontfamily=sf.FONT_BODY, color="#cc0000",
        bbox=dict(boxstyle="square,pad=0.14", facecolor="#ffff88", edgecolor="#000000", lw=1.2), zorder=6,
    )

    # Box 2: hot-pink diamond tilted awkwardly
    d2 = Polygon([(5.0, 5.15), (6.45, 3.65), (5.0, 2.15), (3.55, 3.65)],
                 closed=True, facecolor="#ff00ff", edgecolor="#000000", lw=3.0, hatch="xxx", zorder=4)
    d2.set_path_effects(sf.SHADOW)
    ax.add_patch(d2)
    ax.text(
        5.0, 3.65, "STAGE 2:\nRETRIEVAL\nRadiance ->\nH2O + Errors",
        ha="center", va="center", fontsize=8.4, fontweight="bold", fontfamily=sf.FONT_DATA, color="#000088",
        bbox=dict(boxstyle="square,pad=0.14", facecolor="#ffffff", edgecolor="#cc0000", lw=1.4), zorder=6,
    )

    # Box 3: cyan hatched rectangle
    r3 = Rectangle((6.95, 2.55), 2.65, 2.20, facecolor="#00ddff", edgecolor="#000000", lw=3.0, hatch="+++", zorder=4)
    r3.set_path_effects(sf.SHADOW)
    ax.add_patch(r3)
    ax.text(
        8.27, 3.65, "STAGE 3:\nDATA PRODUCT\nDaily 1 km Maps\n(FREE DOWNLOAD!)",
        ha="center", va="center", fontsize=8.4, fontweight=sf._title_weight(), fontfamily=sf.FONT_TITLE, color="#880000",
        bbox=dict(boxstyle="square,pad=0.14", facecolor="#ffee00", edgecolor="#000000", lw=1.2), zorder=6,
    )

    # Tangled swooping rainbow curved arrows
    a1 = FancyArrowPatch((2.85, 4.45), (4.15, 4.45), connectionstyle="arc3,rad=-0.45",
                         arrowstyle="-|>,head_length=12,head_width=7", lw=4.0, color="#ff0000", zorder=7,
                         path_effects=sf.LINE_SHADOW)
    a2 = FancyArrowPatch((5.85, 2.85), (7.05, 2.85), connectionstyle="arc3,rad=0.45",
                         arrowstyle="-|>,head_length=12,head_width=7", lw=4.0, color="#0022ff", zorder=7,
                         path_effects=sf.LINE_SHADOW)
    a3 = FancyArrowPatch((8.2, 2.45), (1.8, 2.45), connectionstyle="arc3,rad=0.22",
                         arrowstyle="<->,head_length=10,head_width=6", lw=3.0, ls="--", color="#ff8800", zorder=7)
    for arr in (a1, a2, a3):
        ax.add_patch(arr)

    ax.text(3.5, 5.20, "RAW_RADIANCE_L1B", ha="center", va="center", fontsize=8.5, fontweight="bold",
            fontfamily=sf.FONT_DATA, color="#cc0000", rotation=-14,
            bbox=dict(boxstyle="square,pad=0.12", facecolor="#ffff66", edgecolor="#000000", lw=1.0), zorder=10)
    ax.text(6.45, 2.05, "PROFILES_L2_v4", ha="center", va="center", fontsize=8.5, fontweight="bold",
            fontfamily=sf.FONT_DATA, color="#0000aa", rotation=16,
            bbox=dict(boxstyle="square,pad=0.12", facecolor="#ffff66", edgecolor="#000000", lw=1.0), zorder=10)
    ax.text(5.0, 1.38, "GROUND + BALLOON VALIDATION LOOP (CHECKS RESULT!)", ha="center", va="center",
            fontsize=8.2, fontweight="bold", fontfamily=sf.FONT_BODY, color="#880000", zorder=10)

    # Pointless legend for a 3-box flowchart
    for c, lbl in (("#00ff00", "Stage_1_Oval"), ("#ff00ff", "Stage_2_Diamond"), ("#00ddff", "Stage_3_Rect"), ("#ff0000", "Flow_Arrow")):
        ax.plot([], [], marker="s", markersize=10, color=c, markeredgecolor="#000000", lw=0, label=lbl)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6.4)
    sf.legend_crime(ax, loc="lower left", title="FLOWCHART_LEGEND", ncol=2)
    sf.starburst(ax, 0.85, 0.86, "END-TO-END\nPIPELINE!", xy=(8.27, 4.75), radius=0.125, fontsize=8.2)
    sf.title(fig, "FROM MEASUREMENT TO DATA PRODUCT FLOWCHART!!!")
    sf.subtitle(fig, "Three-stage atmospheric retrieval architecture averaging 200 km along line of sight")
    sf.footnote(fig, "Ground and balloon measurements check the result; they do not replace it.")
    sf.stamp(fig, version="1.4_DIAGRAM", basis="SLIDE_DECK_COPY", watermark="PROPRIETARY CHART", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
