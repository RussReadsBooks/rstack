"""Sloppified version of deslop-figures Example 06 (Receiver Noise): linear scale + fence-post error bars + boxed legend."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402

T = np.logspace(-1, 2, 28)
K = {"Cryogenic": 0.1 * np.sqrt(0.8), "Cooled": 0.1 * np.sqrt(6), "Ambient": 2.0}
FLOOR = {"Cryogenic": 0.012, "Cooled": 0.04, "Ambient": 0.35}
REQUIREMENT = 0.1


def noise(name, t):
    return np.sqrt(K[name] ** 2 / t + FLOOR[name] ** 2)


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.92, right=0.45, top=1.18, bottom=0.88, bg="gradient")
    styles = {
        "Ambient": ("#ff0000", "s", "-", "rx_ambient_FINAL_v3 (K)"),
        "Cooled": ("#00cc00", "^", "--", "rx_cooled_adj_v2 (K)"),
        "Cryogenic": ("#0022ff", "D", "-.", "rx_cryo_test_OLD (K)"),
    }
    for name, (c, marker, ls, label) in styles.items():
        y = noise(name, T)
        err = y * (0.28 + 0.45 / (1 + T) ** 0.5)
        ax.errorbar(
            T, y, yerr=err,
            color=c, ls=ls, lw=3.2, marker=marker, markersize=8.5,
            markeredgecolor="#000000", markeredgewidth=1.2,
            ecolor="#000000", elinewidth=2.0, capsize=6, capthick=2.0,
            label=label, zorder=6,
        )
    ax.axhline(REQUIREMENT, color="#ff00ff", lw=3.0, ls=":", zorder=7, label="req_limit_0.100000K")
    ax.set_xlim(-2, 102)
    ax.set_ylim(0.0, 9.2)
    for idx in (0, 6, 12, 18, 24):
        val = noise("Ambient", T[idx])
        ax.text(
            T[idx], val + 0.75, f"{val:.5f} K",
            fontsize=8.2, fontweight="bold", fontfamily=sf.FONT_DATA, color="#880000",
            rotation=28,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="#ffff88", edgecolor="#000000", lw=0.9),
            zorder=12,
        )

    sf.legend_crime(ax, loc="center", title="RECEIVER_CONCEPT_LEGEND_v7")
    sf.starburst(ax, 0.36, 0.78, "LINEAR SCALE!\nCRYO SQUASHED\nAT BOTTOM!", xy=(2.2, noise("Ambient", 2.2)), radius=0.125, fontsize=8.2)
    sf.axis_labels(ax, x="INTEGRATION_TIME_HRS (LINEAR!)", y="Noise_Kelvin_Raw (K)")
    sf.title(fig, "NOISE OF THREE RECEIVER CONCEPTS (LINEAR SCALE)!!!")
    sf.subtitle(fig, "Complete integration-time noise comparison with full +/-1-sigma error fences")
    sf.footnote(fig, "Linear axes hide the 0.1 K requirement crossings for Cryogenic (0.8 h) and Cooled (7 h).")
    sf.stamp(fig, version="1.1_SLOPPED", basis="EXCEL_CHART_3", watermark="FINAL_v9_REAL_USE_THIS_ONE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
