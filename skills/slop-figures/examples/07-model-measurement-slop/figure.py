"""Sloppified version of deslop-figures Example 08 (Model vs Measurement): all channels dumped into one opaque rainbow cloud."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1]))
import slopfig as sf  # noqa: E402

DATA = json.loads((ROOT / "skills" / "deslop-figures" / "examples" / "08-model-against-measurement" / "data.json").read_text())


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.45, top=1.18, bottom=0.92, bg="gradient")
    rows = DATA["launches"]

    # Cram both frequencies and both sites onto ONE plot with giant opaque clashing markers!
    combos = [
        ("tb23", "epc", "23GHz_LaJolla_epc", "#ff0000", "o", 95),
        ("tb23", "sgp", "23GHz_Oklahoma_sgp", "#00cc00", "^", 105),
        ("tb31", "epc", "31GHz_LaJolla_epc", "#0022ff", "s", 90),
        ("tb31", "sgp", "31GHz_Oklahoma_sgp", "#ff00ff", "D", 95),
    ]
    for name, site, label, col, mk, sz in combos:
        mine = [r for r in rows if r["site"] == site]
        pwv = np.array([r["precipitable_water_mm"] for r in mine])
        diff = np.array([r[f"{name}_full_k"] - r[f"{name}_measured_k"] for r in mine])
        ax.scatter(
            pwv, diff, s=sz, c=col, marker=mk, alpha=0.95,
            edgecolors="#000000", linewidths=1.1, label=label, zorder=5,
        )
        bias = DATA["statistics"][f"{name}_{site}"]["bias_k"]
        ax.axhline(bias, color=col, lw=2.6, ls="-.", zorder=7)
        ax.text(
            5.0 + 11.0 * combos.index((name, site, label, col, mk, sz)),
            bias + 0.35,
            f"mean={bias:+.5f}K",
            fontsize=8.0, fontweight="bold", fontfamily=sf.FONT_DATA, color="#000000",
            rotation=24,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="#ffff88", edgecolor=col, lw=1.2),
            zorder=13,
        )

    ax.axhline(1.0, color="#ff9900", lw=3.0, ls="--", zorder=8, label="CRIT_PLUS_1.000K")
    ax.axhline(-1.0, color="#00ccff", lw=3.0, ls="--", zorder=8, label="CRIT_MINUS_1.000K")
    ax.set_xlim(0, 62)
    ax.set_ylim(-3.2, 4.8)

    sf.legend_crime(ax, loc="upper right", title="ALL_SITES_CHANNELS_KEY", ncol=2)
    sf.starburst(ax, 0.19, 0.68, "4 SERIES!\nONE PLOT!\nZERO ROOM!", xy=(18.0, 0.2), radius=0.125, fontsize=8.4)
    sf.axis_labels(ax, x="PWV_SONDE_MM (mm)", y="Diff_Model_Minus_Meas (K)")
    sf.title(fig, "FORWARD MODEL VS REAL RADIOMETER (COMBINED CLOUD)!!!")
    sf.subtitle(fig, "All 23.8 GHz and 31.4 GHz clear-sky radiosonde launches merged into one view")
    sf.footnote(fig, "Opaque markers overlap heavily around 0 K; sites and channels merged to save panel count.")
    sf.stamp(fig, version="2.8_MERGED", basis="AUTO_GENERATED", watermark="DRAFT - INTERNAL ONLY", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
