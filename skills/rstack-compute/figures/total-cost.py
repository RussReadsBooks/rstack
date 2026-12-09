"""Total cost: comparing wall-clock time cost and cloud spend across execution plans. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib.ticker import FuncFormatter  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, _ = fs.GROUPS["blue"]
TEAL, _ = fs.GROUPS["teal"]
RED = fs.RED


def _fmt_money(v):
    if v >= 1_000_000:
        return f"${v / 1_000_000:.2f}M"
    return f"${v:,.0f}"


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")

    # Three concrete plans from SKILL.md, at value of time = $300/hr
    plans = [
        ("This machine\n(9 months)", 1_950_000, 0, "Local cores"),
        ("50 standard GPUs\n(24 hours)", 7_200, 1_000, "Account limit"),
        ("50 faster GPUs\n(3 hours)", 900, 2_000, "Account limit"),
    ]

    fig, ax = fs.figure(height=3.65, left=1.42, right=1.35, top=0.76, bottom=0.76, byline=True, footnote=True)
    fs.log_axes(ax, y=False, powers=False)
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda v, _: f"${int(v / 1_000_000)}M" if v >= 1_000_000 else (f"${int(v / 1000)}k" if v >= 1000 else f"${int(v)}")
    ))
    ax.set_xlim(300, 14_000_000)
    y = fs.row_axis(ax, [p[0] for p in plans], bold=(2,))
    fs.row_guides(ax, y)

    # Column header on right for Bottleneck
    ax.text(1.04, 1.03, "Bottleneck", transform=ax.transAxes, ha="left", va="bottom",
            fontsize=fs.T_SMALL, fontweight="bold", color=fs.INK)

    for i, (_, t_cost, spend, bottleneck) in enumerate(plans):
        total = t_cost + spend
        is_best = i == 2

        # Total cost heavy tick
        tick_col = fs.ACCENT if is_best else fs.INK
        ax.plot([total, total], [i - 0.34, i + 0.34], color=tick_col, lw=2.8 if is_best else 2.2,
                solid_capstyle="butt", zorder=5)
        fs.halo(ax.annotate(_fmt_money(total), xy=(total, i), xytext=(8, 0), textcoords="offset points",
                            ha="left", va="center", fontsize=fs.T_SMALL, fontweight="bold", color=tick_col, zorder=6))

        # Time cost dot (blue)
        ax.plot([t_cost], [i - 0.16], "o", ms=7.2, mfc=BLUE, mec="white", mew=1.0, zorder=4)
        # Spend dot (teal) when > 0
        if spend > 0:
            ax.plot([spend], [i + 0.18], "o", ms=7.2, mfc=TEAL, mec="white", mew=1.0, zorder=4)
        else:
            fs.halo(ax.text(360, i + 0.18, "Spend: $0", ha="left", va="center",
                            fontsize=8.2, color=TEAL, zorder=6))

        # Bottleneck label in right margin
        ax.text(1.04, i, bottleneck, transform=ax.get_yaxis_transform(), ha="left", va="center",
                fontsize=fs.T_SMALL, color=RED if bottleneck == "Account limit" else fs.MUTED,
                fontweight="bold" if is_best else "normal")

    # Direct series labels in lane 1 (50 standard GPUs) where dots are well separated
    fs.halo(ax.annotate("Time cost\n(hours x $300/hr)", xy=(7_200, 1 - 0.16), xytext=(-10, -2),
                        textcoords="offset points", ha="right", va="center",
                        fontsize=8.3, color=BLUE, zorder=6))
    fs.halo(ax.annotate("Spend", xy=(1_000, 1 + 0.18), xytext=(-10, 0),
                        textcoords="offset points", ha="right", va="center",
                        fontsize=8.3, color=TEAL, zorder=6))

    # Label Total tick on top lane
    ax.annotate("Total cost", xy=(1_950_000, -0.34), xytext=(0, 4), textcoords="offset points",
                ha="center", va="bottom", fontsize=fs.T_SMALL, fontweight="bold", color=fs.INK,
                annotation_clip=False)

    # Mark winning plan
    fs.halo(ax.text(2_900 * 5.2, 2 + 0.02, "Lowest total cost", ha="left", va="center",
                    fontsize=8.5, fontweight="bold", color=fs.ACCENT, zorder=6))

    fs.axis_labels(ax, x=("Dollars", "USD, log scale"))
    fs.title(fig, "Total Cost: Wall-Clock Time and Spend")
    fs.byline(fig, "Plans ranked by total cost (wall-clock hours times value of time, plus cloud spend)")
    fs.footnote(fig, r"Parts add linearly. Value of time is \$300/hr; local spend (\$0) sits left of the log scale.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE")
    return fs.save(fig, HERE / "total-cost")


if __name__ == "__main__":
    main()
