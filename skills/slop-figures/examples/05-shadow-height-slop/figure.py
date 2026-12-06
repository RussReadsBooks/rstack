"""Sloppified version of deslop-figures Example 04 (Shadow Height): legend hides the ceiling crossings."""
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

D = np.load(ROOT / "skills" / "deslop-figures" / "examples" / "04-shadow-height" / "data.npz")
delta = D["delta"]
channels = tuple(float(v) for v in D["channels"])
heights = dict(zip(channels, D["height_km"]))
cross = dict(zip(channels, D["ceiling_crossing_deg"]))
ceiling_km = float(D["ceiling_km"])


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.45, top=1.18, bottom=0.92, bg="gradient")
    markers = ["o", "s", "^", "D", "v"]
    lss = ["-", "--", "-.", ":", "-"]

    ax.plot(delta, D["plain_height_km"], color="#8800ff", lw=3.2, ls=":", marker="X", markevery=8,
            markersize=8.5, markeredgecolor="#000000", label="geom_no_refract_km", zorder=5)
    for i, lam in enumerate(channels):
        ax.plot(
            delta, heights[lam], color=sf.RAINBOW[i], lw=3.4, ls=lss[i],
            marker=markers[i], markevery=7, markersize=8.5, markeredgecolor="#000000",
            label=f"shadow_ch_{lam:.1f}nm_km", zorder=6, path_effects=sf.LINE_SHADOW,
        )
    ax.axhline(ceiling_km, color="#ff00ff", lw=3.6, ls="--", zorder=7, label="CEILING_35.0000km")

    # Cram colliding 5-decimal labels right onto the ceiling crossings!
    for i, lam in enumerate(channels):
        x = cross[lam]
        ax.text(
            x, ceiling_km + 1.5, f"{x:.5f} deg",
            ha="center", va="bottom", rotation=32, fontsize=8.4, fontweight="bold",
            fontfamily=sf.FONT_DATA, color="#000000",
            bbox=dict(boxstyle="square,pad=0.1", facecolor="#ffff66", edgecolor="#cc0000", lw=1.0),
            zorder=13,
        )

    ax.set_xlim(float(delta[0]), float(delta[-1]))
    ax.set_ylim(0, 58)
    # Park giant opaque legend directly over the middle curves and ceiling line
    sf.legend_crime(ax, loc="center left", title="SHADOW_HEIGHT_CHANNELS", ncol=1)
    sf.starburst(ax, 0.78, 0.25, "35.0000 KM\nCEILING\nLIMIT!", xy=(cross[870.0], ceiling_km), radius=0.125, fontsize=8.4)
    sf.axis_labels(ax, x="SUN_DEPRESSION_ANGLE (deg)", y="Shadow_Alt_km_v3 (km)")
    sf.title(fig, "EARTH SHADOW HEIGHT OVERHEAD ACROSS FIVE CHANNELS!!!")
    sf.subtitle(fig, "Geometric and refracted shadow altitude profiles vs solar depression angle")
    sf.footnote(fig, "Screening height fixed at 6.00000 deg solar depression; direct end labels moved into legend box.")
    sf.stamp(fig, version="3.3_SLOPPED", basis="SLIDE_DECK_COPY", watermark="CONFIDENTIAL - DO NOT DISTRIBUTE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
