"""A box-and-arrow diagram: three stages, with a noun on each arrow."""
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
    fs.use()
    fig, ax = fs.canvas(height=3.3)
    cy, w, h = 1.62, 1.72, 1.36
    xs = [1.2, 3.6, 6.0]
    fs.box(ax, xs[0], cy, w, h, "Instrument", "A limb sounder at\n183 GHz takes one\nprofile every 50 km", "blue")
    fs.box(ax, xs[1], cy, w, h, "Retrieval", "Turns the radiance\ninto a water vapor\nprofile with errors", "green")
    fs.box(ax, xs[2], cy, w, h, "Data Product", "Daily maps at 1 km\nvertical resolution,\nfree to download", "orange")
    fs.arrow(ax, (xs[0] + w / 2 + 0.05, cy), (xs[1] - w / 2 - 0.05, cy), "Radiance")
    fs.arrow(ax, (xs[1] + w / 2 + 0.05, cy), (xs[2] - w / 2 - 0.05, cy), "Profiles")
    ax.text(fs.WIDTH / 2, 0.52, "Ground and balloon measurements check the result. They do not replace it.",
            ha="center", va="center", fontsize=fs.T_SMALL, color="#595959")
    fs.title(fig, "From Measurement to Data Product")
    fs.byline(fig, "Each profile averages about 200 km along the instrument's line of sight")
    fs.stamp(fig, version=VERSION, basis=False, date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
