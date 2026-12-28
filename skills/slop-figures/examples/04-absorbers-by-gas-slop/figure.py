"""Sloppified version of deslop-figures Example 03 (Absorbers by Gas): rainbow spaghetti and giant center legend."""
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

D = np.load(ROOT / "skills" / "deslop-figures" / "examples" / "03-absorbers-by-gas" / "data.npz")
lam = D["wavelength_nm"]


def positive(a):
    return np.where(a > 0, a, np.nan)


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.45, top=1.18, bottom=0.92, bg="gradient")
    ax.set_yscale("log")

    # Garish neon passbands with thick borders
    for i, (c, w) in enumerate(zip(D["channel_center_nm"], D["channel_fwhm_nm"])):
        ax.axvspan(c - w / 2, c + w / 2, facecolor=sf.RAINBOW[(i + 3) % len(sf.RAINBOW)],
                   edgecolor="#000000", lw=1.4, hatch=sf.HATCHES[i], alpha=0.35, zorder=2)

    series = [
        ("rayleigh_tau", "tau_RAYLEIGH_air", "#ff0000", "o", "-"),
        ("aerosol_tau_interp", "tau_AEROSOL_col", "#00cc00", "s", "--"),
        ("tau_O3", "tau_O3_ozone_v2", "#0022ff", "^", "-."),
        ("tau_NO2", "tau_NO2_nit_v2", "#ff00ff", "D", ":"),
        ("tau_O4", "tau_O4_dimer_v2", "#ff9900", "v", "-"),
        ("tau_H2O", "tau_H2O_vap_v2", "#00ccff", "P", "--"),
        ("tau_O2", "tau_O2_oxy_v2", "#8800ff", "*", "-."),
    ]
    aer = np.interp(lam, D["aerosol_wavelength_nm"], D["aerosol_tau"])
    for key, label, col, mk, ls in series:
        y = aer if key == "aerosol_tau_interp" else D[key]
        ax.plot(
            lam, positive(y), color=col, lw=3.0, ls=ls, marker=mk, markevery=18, markersize=7.5,
            markeredgecolor="#000000", markeredgewidth=1.0, label=label, zorder=6,
        )

    ax.set_xlim(lam[0], lam[-1])
    ax.set_ylim(1e-6, 40.0)
    # Giant 2-column opaque legend parked directly over the middle of the curves
    sf.legend_crime(ax, loc="center", title="ATMOSPHERIC_TAU_LEGEND_v5", ncol=2)
    sf.starburst(ax, 0.80, 0.80, "H2O SPIKE!\nLOTS OF\nLINES!", xy=(936, 12.0), radius=0.125, fontsize=8.4)
    sf.axis_labels(ax, x="WAVELENGTH_GRID (nm)", y="Optical_Depth_Tau_v4")
    sf.title(fig, "ATMOSPHERIC OPTICAL DEPTH BY GAS SPECIES (7 SERIES)!!!")
    sf.subtitle(fig, "Full multi-species rainbow comparison across all photometric channels")
    sf.footnote(fig, "Vertical optical depth through one typical atmosphere; direct curve labels removed for legend clarity.")
    sf.stamp(fig, version="5.2_FINAL_REAL", basis="INTERNAL_DRAFT", watermark="FINAL_v9_REAL_USE_THIS_ONE", date="2026-12-06 04:19:03.812409")
    return sf.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
