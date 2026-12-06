"""Lines crossing a limit, with a dot and a number at each crossing and the line names fanned out at the ends."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
HERE = Path(__file__).resolve().parent
D = np.load(HERE / "data.npz")
R_EARTH = float(D["r_earth"])
DELTA_REF = float(D["delta_ref"])    # the depression h0 is computed at, and marked
CEILING_KM = float(D["ceiling_km"])  # nothing above a 35 km shadow height is claimed
SCAN = tuple(float(v) for v in D["scan"])  # the reference tables span 2 to 6.55 degrees
CHANNELS = tuple(float(v) for v in D["channels"])  # the channels
# Real colors of the light each channel passes. 870 nm has none; drawn in a deep red-brown.
COLOR = {440.0: "#6a3d9a", 500.0: "#0f8b8d", 600.0: "#e07b00", 675.0: "#c62828", 870.0: "#6d2a12"}

# Model values, per channel
H0 = dict(zip(CHANNELS, D["h0_m"]))                        # weighting.effective_screening_height(lam, 6)
HEIGHT = dict(zip(CHANNELS, D["height_km"]))               # shadow height on the grid D["delta"], km
HEIGHT_END = dict(zip(CHANNELS, D["height_at_scan_end_km"]))  # ... at 6.55 degrees
HEIGHT_REF = dict(zip(CHANNELS, D["height_at_ref_km"]))       # ... at 6 degrees
CROSS = dict(zip(CHANNELS, D["ceiling_crossing_deg"]))     # shadow.depression_for_height(35 km)
BEND = dict(zip(CHANNELS, D["bending_rad"]))               # refraction.bending_angle(h0, lam)


def plot_heights():
    fs.use()
    fig, ax = fs.figure(height=4.6, right=2.0, byline=True, footnote=True)
    d = D["delta"]
    ax.set_xlim(*SCAN)
    top = max(HEIGHT_END[lam] for lam in CHANNELS)
    ax.set_ylim(0, np.ceil(top / 5) * 5)
    hg = D["plain_height_km"]
    ax.plot(d, hg, **fs.SHADOW)
    for lam in CHANNELS:
        ax.plot(d, HEIGHT[lam], color=COLOR[lam], lw=1.8, zorder=4)
    fs.reference_line(ax, CEILING_KM, "")   # its label goes inside the plot: the right margin holds the end labels
    fs.label(ax, SCAN[0] + 0.05, CEILING_KM + 1.6, f"Ceiling, {CEILING_KM:.0f} km", color=fs.MUTED, fontsize=fs.T_SMALL)
    items = [(float(HEIGHT_END[lam]), f"{lam:.0f} nm", COLOR[lam]) for lam in CHANNELS]
    items.append((float(hg[-1]), "No screening or bending", fs.GRAY))
    fs.label_ends(ax, items)
    # where each channel's shadow reaches the ceiling
    cross = CROSS
    for lam in CHANNELS:
        fs.crossing(ax, cross[lam], CEILING_KM, "")
    # crossing() offers up-right or down-left, and both lie along a rising curve; place the numbers by hand.
    # 600 and 675 nm reach the ceiling 0.06 degrees apart, closer than h0 is known: one number for both.
    both = np.mean([cross[600.0], cross[675.0]])
    for x, text, dx, dy, ha, va in ((cross[440.0], f"{cross[440.0]:.1f}°", -6, 6, "right", "bottom"),
                                    (cross[500.0], f"{cross[500.0]:.1f}°", 6, -6, "left", "top"),
                                    (both, f"{both:.1f}°", -8, 6, "right", "bottom"),
                                    (cross[870.0], f"{cross[870.0]:.1f}°", 6, -6, "left", "top")):
        fs.halo(ax.annotate(text, xy=(x, CEILING_KM), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                            fontsize=fs.T_TICK, color=fs.INK, zorder=7))
    fs.axis_labels(ax, x=("Sun Below the Horizon", "degrees"), y=("Shadow Height", "km"))
    fs.title(fig, "Height of the Earth's Shadow Overhead")
    fs.byline(fig, "Lowest sunlit altitude above the photometer, in each of its five channels")
    fs.footnote(fig, f"Each channel's screening height is the model value at {DELTA_REF:.0f}°, held fixed.")
    fs.stamp(fig, version=VERSION, basis="CALCULATED", date="20261205")
    return fs.save(fig, HERE / "figure")


def main():
    problems = plot_heights()
    plt.close("all")
    return problems


if __name__ == "__main__":
    main()
