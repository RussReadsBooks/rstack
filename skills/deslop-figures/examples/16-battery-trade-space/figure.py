"""A dense log-log Ashby diagram (trade-space scatter) with soft family domains, a named physical-limit region, diagonal contours, caveat options in dotted pale rings, and a contour-aligned merit arrow."""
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


def _merit_key(ax, x, y):
    ax_x, ax_y = ax.transAxes.inverted().transform(ax.transData.transform((x, y)))
    return float(ax_x + ax_y)


def main():
    fs.use()
    fs.SETTINGS["footer"] = "© 2026 Christopher Kalitin · {date}"
    fig, ax = fs.figure(height=4.45, left=0.82, right=0.35, top=0.88, bottom=0.82, byline=True, footnote=True)
    fs.log_axes(ax, x=True, y=True, powers=True, half_decades="x")
    ax.set_xlim(5.0, 500.0)
    ax.set_ylim(100.0, 50000.0)

    colors = {
        "cyl": fs.GROUPS["blue"],
        "pouch": fs.GROUPS["orange"],
        "si": fs.GROUPS["teal"],
        "lfp": fs.GROUPS["gold"],
        "lto": fs.GROUPS["violet"],
        "aq": fs.GROUPS["green"],
        "cap": fs.GROUPS["brown"],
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

    # (family, specific energy Wh/kg, 30 s specific power W/kg, caveat)
    pts = [
        ("cap", 6.8, 680, False), ("cap", 8.2, 810, False), ("cap", 11.8, 1180, False),
        ("aq", 27.5, 200, False), ("aq", 28.5, 590, False), ("aq", 59.0, 340, False),
        ("cap", 18.2, 125, False), ("cap", 24.5, 550, False),
        ("lto", 46.0, 3500, True), ("lto", 50.0, 3600, True), ("lto", 84.0, 3550, True),
        ("lto", 65.0, 630, False), ("lto", 75.0, 410, False),
        ("lfp", 110.0, 2750, False), ("lfp", 131.0, 2400, True), ("lfp", 96.0, 880, False),
        ("pouch", 70.0, 5600, False), ("pouch", 124.0, 11600, True), ("pouch", 129.0, 12100, True),
        ("pouch", 148.0, 7400, True), ("pouch", 135.0, 570, False),
        ("cyl", 155.0, 1550, False), ("cyl", 205.0, 1550, False), ("cyl", 215.0, 1800, False),
        ("cyl", 220.0, 2350, False), ("cyl", 225.0, 1300, False), ("cyl", 232.0, 2000, False),
        ("cyl", 242.0, 2020, False), ("cyl", 252.0, 1060, False), ("cyl", 260.0, 2600, False),
        ("cyl", 262.0, 670, False),
        ("si", 261.0, 2250, False), ("si", 345.0, 2400, False), ("si", 365.0, 4700, False),
        ("si", 390.0, 2650, False), ("si", 400.0, 990, False),
    ]

    for fam in ("cyl", "si", "pouch", "lfp", "lto", "aq", "cap"):
        xs = [p[1] for p in pts if p[0] == fam]
        ys = [p[2] for p in pts if p[0] == fam]
        fs.domain(ax, xs, ys, colors[fam][0])

    # Sort ascending by normalized (x + y) so higher-merit top-right marks sit on top
    ordered = sorted(pts, key=lambda p: _merit_key(ax, p[1], p[2]))
    for idx, (fam, e, p, caveat) in enumerate(ordered):
        edge, fill = colors[fam]
        z = 4.5 + idx * 0.02
        if caveat:
            # Thin white halo under the dotted ring; visual diameter matches solid dots (ms=5.8 pt)
            ax.scatter([e], [p], s=32, facecolors="white", edgecolors="white", linewidths=1.0, zorder=z - 0.005)
            ax.scatter([e], [p], s=26, facecolors=fill, edgecolors=edge,
                       linewidths=1.1, linestyles=(0, (1.0, 1.2)), zorder=z)
        else:
            ax.plot([e], [p], marker="o", ms=5.8, mfc=edge, mec="white", mew=0.8, ls="none", zorder=z)

    fam_labels = [
        (115, 28000, "High-rate pouch / LiPo", colors["pouch"][0], (0, 0), "center", False),
        (58, 1450, "LTO", colors["lto"][0], (0, 0), "center", False),
        (103, 1550, r"LiFePO$_4$", colors["lfp"][0], (0, 0), "center", False),
        (365, 4700, "Silicon-anode Li-ion", colors["si"][0], (-12, 18), "center", False),
        (262, 670, "Cylindrical Li-ion", colors["cyl"][0], (0, -14), "center", False),
        (6.8, 680, "Supercap / thermal", colors["cap"][0], (4, -18), "left", False),
        (27.5, 200, "Lead-acid / NiMH", colors["aq"][0], (10, -5), "left", False),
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
    ax_p0 = ax.transAxes.inverted().transform(ax.transData.transform((240.0, 120.0 * 240.0 * 0.62)))
    ax_p1 = ax.transAxes.inverted().transform(ax.transData.transform((480.0, 120.0 * 480.0 * 0.62)))
    fs.merit_arrow(ax, tuple(ax_p0), tuple(ax_p1), size=fs.T_FOOT)

    fs.axis_labels(ax, x=("Specific Energy", "Wh/kg"), y=("Sustained 30 s Specific Power", "W/kg"))
    fs.title(fig, "Battery Trade Space for a 30 s Electric-Pump Burn")
    fs.byline(fig, "Each dot is one cell or pack rated for a 48.6 kW, 405 Wh burn")
    fs.footnote(fig, "Dots on the 30 s line are energy-limited; pack mass adds 15%. Dotted rings: retailer claim or 10 s peak.")
    fs.stamp(fig, version=VERSION, basis="ILLUSTRATIVE", date="20261208")
    problems = fs.save(fig, HERE / "figure")
    plt.close(fig)
    return problems


if __name__ == "__main__":
    main()
