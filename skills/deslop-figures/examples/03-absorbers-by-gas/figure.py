"""Many curves on a log scale, each named on the plot in its own color."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent

Y_LO, Y_HI = 1e-6, 30.0


def positive(a):
    """Optical depth on a log axis: zero or negative values (no lines, or noise in the
    cross-section) are drawn as nothing."""
    return np.where(a > 0, a, np.nan)


def main():
    d = np.load(HERE / "data.npz")
    lam = d["wavelength_nm"]
    fs.use()
    fig, ax = fs.figure(height=4.6, byline=True, footnote=True)
    fs.log_axes(ax, x=False)
    ax.set_xlim(lam[0], lam[-1] + (lam[1] - lam[0]))  # 400 to 1000 nm, the grid end plus one step
    ax.set_ylim(Y_LO, Y_HI)

    # Channel passbands, in the color of the light each one passes.
    for c, w in zip(d["channel_center_nm"], d["channel_fwhm_nm"]):
        col = fs.wavelength_color(c)
        ax.axvspan(c - w / 2, c + w / 2, color=col, alpha=0.3, lw=0, zorder=1)
        ax.annotate(f"{c:.0f}", xy=(c, Y_HI), xytext=(0, 4), textcoords="offset points", ha="center",
                    va="bottom", fontsize=fs.T_LABEL, color=col, fontweight="bold", annotation_clip=False)

    gases = {  # key: (name, color, line width)
        "O3": (r"Ozone (O$_3$)", fs.GROUPS["green"][0], 1.3),
        "NO2": (r"Nitrogen dioxide (NO$_2$)", fs.GROUPS["violet"][0], 1.1),
        "O4": (r"Oxygen pairs (O$_4$)", fs.GROUPS["teal"][0], 1.1),
        "H2O": (r"Water vapor (H$_2$O)", fs.GROUPS["blue"][0], 0.7),
        "O2": (r"Oxygen (O$_2$)", fs.GROUPS["gold"][0], 0.7),
    }
    for sp, (_, col, lw) in gases.items():
        ax.plot(lam, positive(d[f"tau_{sp}"]), color=col, lw=lw, zorder=3)
    aer = np.interp(lam, d["aerosol_wavelength_nm"], d["aerosol_tau"])
    ax.plot(lam, aer, **fs.CONTEXT)
    ray = d["rayleigh_tau"]
    ax.plot(lam, ray, **fs.PRINCIPAL_INK)

    # Lines that reach the right edge are named there; the others where they peak.
    fs.label_ends(ax, [(ray[-1], "Air (Rayleigh)", fs.INK, True), (aer[-1], "Aerosol", fs.GRAY),
                       (d["tau_O3"][-1], gases["O3"][0], gases["O3"][1])])

    def peak(sp, lo, hi):
        tau = d[f"tau_{sp}"]
        m = (lam >= lo) & (lam <= hi)
        i = np.flatnonzero(m)[np.argmax(tau[m])]
        return lam[i], tau[i]

    def name(sp, xy, xytext, ha, leader):
        # The leader leaves the label from the end nearest the point, so it drops straight down.
        relpos = {"left": (0.0, 0.0), "center": (0.5, 0.0), "right": (1.0, 0.0)}[ha]
        arrow = (dict(arrowstyle="-", lw=0.7, color=gases[sp][1], shrinkA=1, shrinkB=1, relpos=relpos)
                 if leader else None)
        fs.halo(ax.annotate(gases[sp][0], xy=xy, xytext=xytext, ha=ha, va="center", fontsize=fs.T_LABEL,
                            color=gases[sp][1], zorder=7, arrowprops=arrow))

    # NO2 and O4 sit under ozone and air, so their names go in the free space above, on leaders.
    x, y = peak("NO2", 400, 430)
    name("NO2", (x, y), (x - 6, 3.0), "left", True)
    x, y = peak("O4", 560, 590)
    name("O4", (x, y), (x, 0.8), "center", True)
    x, y = peak("O2", 750, 770)
    name("O2", (x, y), (x - 8, y / 3), "right", False)
    x, y = peak("H2O", 800, 840)
    name("H2O", (x, y), (915, 8.0), "right", False)

    fs.axis_labels(ax, x=("Wavelength", "nm"), y="Optical Depth")
    fs.title(fig, "What Dims the Light in Each Channel")
    fs.byline(fig, "Optical depth straight up through the whole atmosphere, gas by gas")
    fs.footnote(fig, "One typical atmosphere; water vapor varies threefold by season. "
                     "Water and oxygen band peaks are upper bounds.")
    fs.stamp(fig, version=VERSION, basis="CALCULATED", date="20261205")
    problems = fs.save(fig, HERE / "figure")
    plt.close(fig)
    return problems


if __name__ == "__main__":
    main()
