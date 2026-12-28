"""Ordinary 8-category budget shares turned into a cluttered tilted 3D exploded rainbow pie chart."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402


def main(out=None):
    sf.use()
    fig, ax = sf.canvas(height=5.4)
    labels = [
        "AI Synergy",
        "Core Eng",
        "Snacks",
        "Offsites",
        "Consultants",
        "Swag",
        "Cloud Misc",
        "Other_v2",
    ]
    vals = [24, 31, 9, 8, 10, 6, 7, 5]  # real shares, summing honestly to 100%
    explode = [0.22, 0.04, 0.07, 0.08, 0.05, 0.09, 0.06, 0.07]

    sf.pie_3d(ax, vals, labels, explode=explode, tilt=0.46, depth=0.28, startangle=-132, fudge_total=1.0)
    sf.legend_crime(ax, loc="lower right", title="BUDGET_SHARE_KEY (100%)", ncol=2)
    sf.starburst(ax, 0.16, 0.22, "3D PIE!\nSO MANY\nSLICES!", xy=(-0.05, -0.58), radius=0.125, fontsize=8.6)
    sf.title(fig, "FY26 ENGINEERING BUDGET ALLOCATION 3D BREAKDOWN!!!")
    sf.subtitle(fig, "Comprehensive exploded perspective visualization of all eight budget slices")
    sf.footnote(fig, "All eight categories sum to 100.0000%; 3D tilt and explosion added for visual flair.")
    sf.stamp(fig, version="7.1_EXEC_DECK", basis="EXCEL_CHART_3", watermark="CONFIDENTIAL - DO NOT DISTRIBUTE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
