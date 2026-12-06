"""Sloppified version of deslop-figures Example 01 (Sky Spectrum): wrong neon colors, huge markers, and giant legend."""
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

D = np.load(ROOT / "skills" / "deslop-figures" / "examples" / "01-sky-spectrum" / "data.npz")
lam = D["lam"]
L = D["radiance_uW"]


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.45, top=1.18, bottom=0.92, bg="gradient")

    # Scramble the real wavelength colors into arbitrary neon hatched bands!
    wrong_colors = ["#00ff00", "#ff00ff", "#0000ff", "#ffff00", "#00ffff"]
    for i, (cwl, fwhm) in enumerate(zip(D["cwl_nm"], D["fwhm_nm"])):
        ax.axvspan(
            cwl - fwhm / 2, cwl + fwhm / 2,
            facecolor=wrong_colors[i % len(wrong_colors)],
            edgecolor="#000000", lw=1.8, hatch=sf.HATCHES[i], alpha=0.55, zorder=2,
            label=f"CH_{i + 1}_cwl_{cwl:.2f}nm",
        )

    # Thick neon red line with giant yellow circle markers obscuring the absorption notches
    ax.plot(
        lam, L, color="#ff0000", lw=3.6, marker="o", markevery=4, markersize=8.0,
        markerfacecolor="#ffee00", markeredgecolor="#000000", markeredgewidth=1.2,
        label="L_zenith_uW_raw_v4", zorder=6, path_effects=sf.LINE_SHADOW,
    )
    # Colliding 5-decimal labels across the spectrum
    for idx in range(10, len(lam), 22):
        ax.text(
            lam[idx], L[idx] + 0.35, f"{L[idx]:.4f}",
            fontsize=8.2, fontweight="bold", fontfamily=sf.FONT_DATA, color="#000088",
            rotation=35,
            bbox=dict(boxstyle="square,pad=0.1", facecolor="#ffff99", edgecolor="#cc0000", lw=0.9),
            zorder=12,
        )

    ax.set_xlim(lam[0], lam[-1])
    ax.set_ylim(0, L.max() * 1.18)
    sf.legend_crime(ax, loc="upper right", title="SPECTRUM_CHANNELS_KEY", ncol=2)
    sf.starburst(ax, 0.25, 0.78, "PEAK\nRADIANCE!\n7.85 uW!", xy=(lam[int(np.argmax(L))], L.max()), radius=0.125, fontsize=8.4)
    sf.axis_labels(ax, x="WAVELENGTH_NM_GRID (nm)", y="Zenith_Rad_uW_v2")
    sf.title(fig, "TWILIGHT SKY SPECTRUM AND FIVE CHANNELS CHART!!!")
    sf.subtitle(fig, "Forward-modeled zenith radiance plotted with rainbow passbands and markers")
    sf.footnote(fig, "Sun 6.00000 deg below horizon; absorption band names omitted to save room for legend.")
    sf.stamp(fig, version="4.7_SLOPPED", basis="UNFORMATTED_EXPORT", watermark="DRAFT - INTERNAL ONLY", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
