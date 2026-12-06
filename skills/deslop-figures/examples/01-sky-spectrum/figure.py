"""One jagged curve with bands across it: a sky spectrum and the channels that sample it, each bar in the color of the light it passes."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent

D = np.load(HERE / "data.npz")
DELTA = float(D["delta"])   # the one case: Sun 6 degrees below the horizon
lam = D["lam"]              # a 4 nm grid
L = D["radiance_uW"]        # zenith sky radiance, microwatts

# Absorption bands deep enough to see. Each window is searched for its minimum; the
# label names the gas with the largest optical depth at that minimum.
# "below" puts the label under the band's minimum, where the notch leaves free space.
# "left" starts the label at the minimum instead of centering it, to keep it off the 675 nm bar.
WINDOWS = [(620, 636, "above", "center"), (680, 700, "above", "left"), (712, 740, "below", "center"),
           (756, 772, "above", "center"), (808, 836, "above", "center"), (904, 966, "above", "center")]
NAMES = {"O3": "Ozone", "O2": "Oxygen", "H2O": "Water", "NO2": "Nitrogen Dioxide", "O4": "Oxygen Pairs"}


def gas_at(i):
    """The gas with the largest vertical optical depth at grid point i (frozen from twiphot.atmosphere.absorbers)."""
    tau = {str(sp): float(D["tau"][k, i]) for k, sp in enumerate(D["species"])}
    return NAMES[max(tau, key=tau.get)]


def main():
    fs.use()
    fig, ax = fs.figure(byline=True, right=0.35, bottom=1.15)  # no end labels; room for the footnote
    ax.set_xlim(lam[0], lam[-1])
    ax.set_ylim(0, 1.08 * L.max())

    for cwl, fwhm in zip(D["cwl_nm"], D["fwhm_nm"]):
        # Each channel in the color of the light it passes.
        hue = {440: "#6a3d9a", 500: "#1f77b4", 600: "#e8851c", 675: "#c8312b", 870: "#8c4a2f"}[round(cwl)]
        ax.axvspan(cwl - fwhm / 2, cwl + fwhm / 2, color=hue, alpha=0.38, lw=0, zorder=1)
        ax.annotate(f"{cwl:.0f}", xy=(cwl, 1), xycoords=ax.get_xaxis_transform(), xytext=(0, 4), textcoords="offset points",
                    ha="center", va="bottom", fontsize=fs.T_SMALL, color=hue, annotation_clip=False)  # above the plot

    ax.plot(lam, L, color=fs.INK, lw=1.5, zorder=4)  # dark ink and thinner: color now means channel

    # Each label sits just above the band's higher shoulder, or just under its minimum.
    for lo, hi, side, ha in WINDOWS:
        m = (lam >= lo) & (lam <= hi)
        i = np.argmin(np.where(m, L, np.inf))
        y = L[(lam >= lo - 12) & (lam <= hi + 12)].max() + 0.35 if side == "above" else L[i] - 0.4
        fs.label(ax, lam[i], y, gas_at(i), color=fs.MUTED, ha=ha, fontsize=fs.T_SMALL)

    fs.axis_labels(ax, x=("Wavelength", "nm"), y=("Zenith Sky Radiance", r"µW m$^{-2}$ sr$^{-1}$ nm$^{-1}$"))
    fs.title(fig, "Twilight Sky Spectrum and the Five Channels")
    fs.byline(fig, f"Zenith sky with the Sun {DELTA:.0f}° below the horizon")
    fs.footnote(fig, "Water and oxygen bands are drawn too deep: the model treats them as optically thin.")
    fs.stamp(fig, version=VERSION, basis="FORWARD MODEL", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
