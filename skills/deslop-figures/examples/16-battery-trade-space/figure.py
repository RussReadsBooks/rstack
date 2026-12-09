"""A dense log-log Ashby plot (trade-space scatter) with soft family domains, a named physical-limit region, diagonal contours, caveat options in dotted pale rings, and a contour-aligned merit arrow."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
HERE = Path(__file__).resolve().parent


def main():
    fs.use()
    fs.SETTINGS["footer"] = "© 2026 Christopher Kalitin, used with permission"
    fig, ax = fs.figure(height=4.45, left=0.82, right=0.35, top=0.88, bottom=0.82, byline=True, footnote=True)
    fs.log_axes(ax, x=True, y=True, powers=True, half_decades="x")
    ax.set_xlim(5.0, 500.0)
    ax.set_ylim(100.0, 50000.0)

    colors = {
        "cyl": "blue", "pouch": "orange", "si": "teal", "lfp": "gold",
        "lto": "violet", "aq": "green", "cap": "brown",
    }

    e_grid = np.logspace(np.log10(5.0), np.log10(500.0), 200)

    # Top-left physically impossible zone for electrochemical batteries: sub-5 s pulse regime (P > 720 * E)
    fs.region(ax, e_grid, 720.0 * e_grid, 50000.0,
              text="Pulse regime (< 5 s)\nbeyond battery diffusion",
              xy=(16.5, 42000.0), ha="center")
    ax.plot(e_grid, 720.0 * e_grid, color=fs.GRAY, lw=1.0, ls=(0, (4, 3)), zorder=1.4)

    # Constant discharge-time contours: 30 s, 2 min, 10 min
    ax.plot(e_grid, 120.0 * e_grid, color=fs.MUTED, lw=1.3, ls=(0, (5, 4)), zorder=1.4)
    ax.plot(e_grid, 30.0 * e_grid, color=fs.GRAY, lw=0.9, ls=(0, (2, 2.5)), zorder=1.4)
    ax.plot(e_grid, 6.0 * e_grid, color=fs.GRAY, lw=0.9, ls=(0, (2, 2.5)), zorder=1.4)

    p1 = ax.transData.transform((10.0, 1200.0))
    p2 = ax.transData.transform((100.0, 12000.0))
    angle = float(np.degrees(np.arctan2(p2[1] - p1[1], p2[0] - p1[0])))

    fs.halo(ax.text(8.8, 120.0 * 8.8 * 1.32, "30 s", fontsize=fs.T_SMALL, color=fs.MUTED,
                    rotation=angle, ha="center", va="center", zorder=6))
    fs.halo(ax.text(34, 30.0 * 34 * 0.74, "2 min", fontsize=fs.T_SMALL, color=fs.GRAY,
                    rotation=angle, ha="center", va="center", zorder=6))
    fs.halo(ax.text(44, 6.0 * 44 * 1.38, "10 min", fontsize=fs.T_SMALL, color=fs.GRAY,
                    rotation=angle, ha="center", va="center", zorder=6))

    # Full-width pack-mass goal lines with labels above on the left
    for p_req, text in [(11200, "5 kg pack (11.2 kW/kg)"), (5600, "10 kg pack (5.6 kW/kg)"), (2800, "20 kg pack (2.8 kW/kg)")]:
        ax.axhline(p_req, **fs.GOAL)
        fs.halo(ax.text(5.4, p_req * 1.11, text, fontsize=fs.T_FOOT, color=fs.MUTED, ha="left", va="bottom", zorder=6))

    # (family, specific energy Wh/kg, 30 s specific power W/kg, kind)
    pts = [
        ("cap", 6.8, 680, "peer"), ("cap", 8.2, 810, "peer"), ("cap", 11.8, 1180, "peer"),
        ("aq", 27.5, 200, "peer"), ("aq", 28.5, 590, "peer"), ("aq", 59.0, 340, "peer"),
        ("cap", 18.2, 125, "peer"), ("cap", 24.5, 550, "peer"),
        ("lto", 46.0, 3500, "caveat"), ("lto", 50.0, 3600, "caveat"), ("lto", 84.0, 3550, "caveat"),
        ("lto", 65.0, 630, "peer"), ("lto", 75.0, 410, "peer"),
        ("lfp", 110.0, 2750, "peer"), ("lfp", 131.0, 2400, "caveat"), ("lfp", 96.0, 880, "peer"),
        ("pouch", 70.0, 5600, "peer"), ("pouch", 124.0, 11600, "caveat"), ("pouch", 129.0, 12100, "caveat"),
        ("pouch", 148.0, 7400, "caveat"), ("pouch", 135.0, 570, "peer"),
        ("cyl", 155.0, 1550, "peer"), ("cyl", 205.0, 1550, "peer"), ("cyl", 215.0, 1800, "peer"),
        ("cyl", 220.0, 2350, "peer"), ("cyl", 225.0, 1300, "peer"), ("cyl", 232.0, 2000, "peer"),
        ("cyl", 242.0, 2020, "peer"), ("cyl", 252.0, 1060, "peer"), ("cyl", 260.0, 2600, "peer"),
        ("cyl", 262.0, 670, "peer"),
        ("si", 261.0, 2250, "peer"), ("si", 345.0, 2400, "peer"), ("si", 365.0, 4700, "peer"),
        ("si", 390.0, 2650, "peer"), ("si", 400.0, 990, "peer"),
    ]

    for fam in ("cyl", "si", "pouch", "lfp", "lto", "aq", "cap"):
        fs.domain(ax, [p[1] for p in pts if p[0] == fam], [p[2] for p in pts if p[0] == fam], colors[fam])

    fs.trade_marks(ax, [(p[1], p[2], colors[p[0]], p[3]) for p in pts])

    fam_labels = [
        (115, 28000, "High-rate pouch / LiPo", fs.GROUPS["orange"][0], (0, 0), "center", False),
        (58, 1450, "LTO", fs.GROUPS["violet"][0], (0, 0), "center", False),
        (103, 1550, r"LiFePO$_4$", fs.GROUPS["gold"][0], (0, 0), "center", False),
        (365, 4700, "Silicon-anode Li-ion", fs.GROUPS["teal"][0], (-12, 18), "center", False),
        (262, 670, "Cylindrical Li-ion", fs.GROUPS["blue"][0], (0, -14), "center", False),
        (6.8, 680, "Supercap / thermal", fs.GROUPS["brown"][0], (4, -18), "left", False),
        (27.5, 200, "Lead-acid / NiMH", fs.GROUPS["green"][0], (10, -5), "left", False),
    ]
    for e, p, text, col, off, ha, leader in fam_labels:
        arrow = dict(arrowstyle="-", lw=0.7, color=col, shrinkA=1, shrinkB=4) if leader else None
        fs.halo(ax.annotate(
            text, xy=(e, p), xytext=off, textcoords="offset points",
            ha=ha, va="center", fontsize=fs.T_SMALL, fontweight="bold", color=col, zorder=7,
            arrowprops=arrow,
        ))

    standouts = [
        (70, 5600, "LP34100", (10, 10), "left", True),
        (365, 4700, "SA88", (14, 0), "left", True),
        (260, 2600, "P50B", (-14, 15), "right", True),
    ]
    for e, p, text, off, ha, leader in standouts:
        arrow = dict(arrowstyle="-", lw=0.7, color=fs.GRAY, shrinkA=1, shrinkB=4) if leader else None
        fs.halo(ax.annotate(
            text, xy=(e, p), xytext=off, textcoords="offset points",
            ha=ha, va="center", fontsize=fs.T_FOOT, color=fs.INK, zorder=7,
            arrowprops=arrow,
        ))

    # Parallel to the 30 s line, tucked cleanly above the 5 kg pack line
    fs.merit_arrow(ax, (240.0, 120.0 * 240.0 * 0.62), (480.0, 120.0 * 480.0 * 0.62),
                   coords="data", size=fs.T_FOOT)

    fs.axis_labels(ax, x=("Specific Energy", "Wh/kg"), y=("Sustained 30 s Specific Power", "W/kg"))
    fs.title(fig, "Battery Trade Space for a 30 s Electric-Pump Burn")
    fs.byline(fig, "Each dot is one cell or pack rated for a 48.6 kW, 405 Wh burn")
    fs.footnote(fig, "Dots on the 30 s line are energy-limited; pack mass adds 15%. Dotted rings: retailer claim or 10 s peak.")
    fs.stamp(fig, version=VERSION, basis="CALCULATED", date="20261208")
    problems = fs.save(fig, HERE / "figure")
    plt.close(fig)
    return problems


if __name__ == "__main__":
    main()
