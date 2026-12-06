"""Sloppified version of deslop-figures Example 10 (Noise Sources): log dot budget ruined into fake-3D hatched linear bars."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.42, top=1.18, bottom=1.12, bg="gradient")
    # Exact same numbers from deslop-figures Example 10
    parts = [("Amplifier", 0.062), ("Sky", 0.041), ("Feed loss", 0.030), ("Mixer", 0.022), ("Quantization", 0.012)]
    rest = 0.018
    total = float(np.sqrt(sum(v ** 2 for _, v in parts) + rest ** 2))
    names = ["TOTAL_RSS", "Amp_v2", "Sky_bg", "Feed_ls", "Mixer_0", "Quant_b", "Rest_12"]
    vals = [total] + [v for _, v in parts] + [rest]

    sf.bars_crime(ax, range(len(names)), vals, labels=names, width=0.58, suffix=" K", decimals=5, rotate_labels=42)
    ax.set_xlim(-0.55, len(names) - 0.15)
    ax.set_ylim(0, total * 1.48)

    sf.legend_crime(ax, loc="upper right", title="NOISE_BUDGET_BARS_KEY", ncol=2)
    sf.starburst(ax, 0.34, 0.78, "TOTAL BAR!\n0.08505 K!", xy=(0.1, total * 1.03), radius=0.12, fontsize=8.6)
    sf.axis_labels(ax, x="NOISE_TERM_CATEGORY", y="Noise_Temp_Kelvin (K)")
    sf.title(fig, "CRYOGENIC RECEIVER NOISE SOURCES 3D BAR CHART!!!")
    sf.subtitle(fig, "Quadrature noise contributors rendered as cross-hatched 3D rainbow columns")
    sf.footnote(fig, "Terms add in quadrature, not linearly; linear bar heights squash the smaller noise terms.")
    sf.stamp(fig, version="6.0_BUDGET", basis="EXCEL_CHART_3", watermark="FINAL_v9_REAL_USE_THIS_ONE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
