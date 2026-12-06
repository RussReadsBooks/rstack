"""A table with data bars. Every row is the same kind of thing, so each column reads down the page."""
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


def main():
    """A table with data bars. Every row is the same kind of thing, so each column reads down the page."""
    fs.use()
    fig, ax = fs.canvas(height=4.15)
    rows = [("Cryogenic, 4 K", None, [22, 180, 42]), ("Cryogenic, 20 K", None, [35, 95, 31]),
            ("Cooled, 80 K", None, [90, 28, 12]), ("Cooled, 150 K", None, [170, 14, 8.5]),
            ("Peltier, 250 K", None, [320, 6, 3.2]), ("Ambient, 300 K", None, [450, 0, 2.1])]
    yb = fs.table(ax, [("Receiver",), ("Noise Temperature", "K"), ("Cooler Power", "W"), ("Mass", "kg")], rows,
                  ["{:.0f}", "{:,.0f}", "{:.1f}"], key=0, top=2.95)
    ax.text(0.5, yb - 0.22, "Sorted by noise temperature. Each bar is that value as a share of the largest in its column.",
            ha="left", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)
    fs.title(fig, "Six Receiver Options Compared")
    fs.stamp(fig, version=VERSION, basis="MOCK-UP", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
