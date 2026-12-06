"""Curves with uncertainty bands, a requirement and its crossings, and the conclusion note the user asked for."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402,F401
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"


T = np.logspace(-1, 2, 400)
K = {"Cryogenic": 0.1 * np.sqrt(0.8), "Cooled": 0.1 * np.sqrt(6), "Ambient": 2.0}
FLOOR = {"Cryogenic": 0.012, "Cooled": 0.04, "Ambient": 0.35}  # gain drift: noise stops falling however long you integrate
REQUIREMENT = 0.1


def noise(name, t):
    """Receiver noise against integration time: it falls as 1/sqrt(t), then levels off at the receiver's floor."""
    return np.sqrt(K[name] ** 2 / t + FLOOR[name] ** 2)


def spread(name):
    """Lower and upper edge of a receiver's ± 1σ band along T. The band is about three times wider at short
    integration times than at long ones, and its edges wander the way a spread estimated from a few runs does."""
    rng = np.random.default_rng(sum(map(ord, name)))

    def wander():
        w = np.convolve(np.cumsum(rng.normal(size=T.size + 40)), np.ones(41) / 41, mode="valid")
        return 0.3 * (w - w.mean()) / np.abs(w - w.mean()).max()

    s = 0.26 + 0.62 / (1 + T) ** 0.55
    return noise(name, T) * np.exp(-s * (1 + wander())), noise(name, T) * np.exp(s * (1 + wander()))


def crossing_time(name):
    """Hours of integration at which a receiver meets the requirement, or None if its floor is above it."""
    return K[name] ** 2 / (REQUIREMENT ** 2 - FLOOR[name] ** 2) if FLOOR[name] < REQUIREMENT else None


def main(text="How long each receiver must integrate to meet the requirement", out=None):
    """Curves with uncertainty bands, a requirement and its crossings, and the conclusion note the user asked for."""
    fs.use()
    fig, ax = fs.figure(byline=True, footnote=True)
    fs.log_axes(ax)
    ax.set_xlim(0.1, 100); ax.set_ylim(0.005, 20)
    # The bands overlap, so each receiver gets a color of its own; the principal one keeps the accent and the weight.
    color = {"Cryogenic": fs.ACCENT, "Cooled": fs.SHADES[4], "Ambient": fs.SHADES[1]}
    for name in K:
        fs.band(ax, T, *spread(name), color=color[name])
        ax.plot(T, noise(name, T), **{**(fs.PRINCIPAL if name == "Cryogenic" else fs.CONTEXT), "color": color[name]})
    fs.reference_line(ax, REQUIREMENT, f"Requirement, {REQUIREMENT:g} K")
    fs.label_ends(ax, [(noise(name, T[-1]), name, color[name], name == "Cryogenic") for name in K])
    for name, side in (("Cryogenic", "left"), ("Cooled", "right")):
        t0 = crossing_time(name)
        fs.crossing(ax, t0, REQUIREMENT, f"{t0:.1g} hours", side=side)
    fs.axis_labels(ax, x=("Integration Time", "hours"), y=("Measurement Noise", "K"))
    fs.title(fig, "Noise of Three Receiver Concepts")
    fs.byline(fig, text)
    t0 = crossing_time("Cryogenic")
    fs.note(ax, "Only the cryogenic receiver meets\nthe requirement in under an hour", xy=(t0 * 1.05, REQUIREMENT * 0.86),
            xytext=(0.62, 0.0125))
    fs.footnote(fig, "Bands show ± 1σ.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE", date="20261205")
    return fs.save(fig, out or HERE / "figure")


if __name__ == "__main__":
    main()
