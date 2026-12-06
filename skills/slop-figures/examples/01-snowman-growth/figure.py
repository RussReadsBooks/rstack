"""Linear growth disguised as a cubic explosion by scaling 3D-shaded snowmen in both height and width."""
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
    fig, ax = sf.figure(height=5.3, left=0.82, right=0.35, top=1.18, bottom=0.82, bg="mint")
    cats = ["2022", "2023", "2024", "2025"]
    vals = [10, 20, 30, 40]  # perfectly flat linear +10/yr growth!

    sf.snowman_chart(ax, cats, vals, unit="M", show_cube_claim=True)
    sf.legend_crime(ax, loc="upper left", title="SNOWMAN VOLUME KEY")
    sf.axis_labels(ax, x="FISCAL WINTER (UNADJUSTED)", y="Snow_Units_v2 (M)")
    sf.title(fig, "UNSTOPPABLE EXPONENTIAL SNOWMAN SURGE!!!")
    sf.subtitle(fig, "Hyper-scaling winter synergy proves parabolic market dominance")
    sf.footnote(fig, "*Snowman height scales linearly with sales (10, 20, 30, 40). Width and 3D shading scale proportionally for visual energy.")
    sf.stamp(fig, version="4.2_FINAL_REAL", basis="EXTRAPOLATED", watermark="PROPRIETARY SYNERGY", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
