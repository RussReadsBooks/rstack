"""An Ashby diagram (trade-space scatter) of options across two metrics, with soft family domains, crosses for ruled-out options, and a merit arrow."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import patheffects as pe  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
HERE = Path(__file__).resolve().parent


def _merit_key(ax, x, y):
    ax_x, ax_y = ax.transAxes.inverted().transform(ax.transData.transform((x, y)))
    return float(ax_x + ax_y)


def main():
    fs.use()
    fs.SETTINGS["footer"] = "© 2026 Christopher Kalitin · {date}"
    fig, ax = fs.figure(height=4.4, left=0.82, right=0.32, top=0.88, bottom=0.78, byline=True, footnote=True)
    ax.set_xlim(600, 1400)
    ax.set_ylim(220, 276)

    colors = {
        "cryo": fs.GROUPS["blue"][0],
        "n2o": fs.GROUPS["orange"][0],
        "hyp": fs.GROUPS["gold"][0],
        "stor": fs.GROUPS["teal"][0],
    }

    # (family, density kg/m^3, Isp s, label, dx_pt, dy_pt, ha, leader, ruled_out)
    points = [
        ("cryo", 795, 268.0, "LOX / methane", 8, 0, "left", False, False),
        ("cryo", 1016, 259.2, "LOX / RP-1", 8, 4, "left", False, False),
        ("cryo", 982, 254.3, "LOX / IPA", -8, 2, "right", False, False),
        ("cryo", 975, 249.8, "LOX / ethanol", -8, -2, "right", False, False),
        ("cryo", 1000, 240.0, "LOX / 75% ethanol", 8, 0, "left", False, False),
        ("n2o", 688, 234.0, r"N$_2$O / ethane", 0, -18, "center", True, False),
        ("n2o", 739, 233.6, r"N$_2$O / propane", 0, 22, "center", True, False),
        ("n2o", 790, 231.8, r"N$_2$O / kerosene", 36, 18, "left", True, False),
        ("n2o", 786, 230.2, r"N$_2$O / IPA", 48, 4, "left", True, False),
        ("n2o", 786, 228.9, r"N$_2$O / E85", 48, -8, "left", True, False),
        ("n2o", 786, 227.9, r"N$_2$O / ethanol", 36, -20, "left", True, False),
        ("hyp", 1186, 251.9, r"N$_2$O$_4$ / Aerozine-50", 22, 14, "left", True, True),
        ("hyp", 1180, 251.2, r"N$_2$O$_4$ / MMH", -22, 16, "right", True, True),
        ("hyp", 1156, 249.1, r"N$_2$O$_4$ / UDMH", -14, -14, "right", True, True),
        ("hyp", 1241, 237.4, "IRFNA / UDMH", 8, 2, "left", False, True),
        ("stor", 1284, 232.3, r"90% H$_2$O$_2$ / RP-1", 10, -24, "center", True, False),
        ("stor", 1227, 228.2, r"90% H$_2$O$_2$ / ethanol", -16, -6, "right", True, False),
    ]

    for fam in ("cryo", "n2o", "hyp", "stor"):
        xs = [p[1] for p in points if p[0] == fam]
        ys = [p[2] for p in points if p[0] == fam]
        fs.domain(ax, xs, ys, colors[fam])

    # Sort ascending by normalized (x + y) so higher-merit top-right marks sit on top
    ordered = sorted(points, key=lambda p: _merit_key(ax, p[1], p[2]))
    x_halo = [pe.withStroke(linewidth=3.0, foreground="white"), pe.Normal()]
    for idx, (fam, x, y, *_, ruled_out) in enumerate(ordered):
        z = 5.0 + idx * 0.02
        if ruled_out:
            line, = ax.plot([x], [y], marker="x", ms=6.2, mec=colors[fam], mew=1.7, ls="none", zorder=z)
            line.set_path_effects(x_halo)
        else:
            ax.plot([x], [y], marker="o", ms=6.2, mfc=colors[fam], mec="white", mew=0.9, ls="none", zorder=z)

    for fam, x, y, text, dx, dy, ha, leader, _ in points:
        arrow = dict(arrowstyle="-", lw=0.7, color=fs.GRAY, shrinkA=1, shrinkB=4) if leader else None
        fs.halo(ax.annotate(
            text, xy=(x, y), xytext=(dx, dy), textcoords="offset points",
            ha=ha, va="center", fontsize=fs.T_SMALL, color=fs.INK, zorder=7,
            arrowprops=arrow,
        ))

    fs.label(ax, 900, 262.8, "Cryogenic", color=colors["cryo"], bold=True, fontsize=fs.T_LABEL, ha="center")
    fs.label(ax, 635, 246.0, r"Self-pressurizing (N$_2$O)", color=colors["n2o"], bold=True, fontsize=fs.T_LABEL)
    fs.label(ax, 1215, 243.5, "Hypergolic", color=colors["hyp"], bold=True, fontsize=fs.T_LABEL)
    fs.label(ax, 1020, 232.8, "Storable, non-hypergolic", color=colors["stor"], bold=True, fontsize=fs.T_LABEL)

    # Aligned along the (0, 0) to (1, 1) corner diagonal in axes-fraction space
    fs.merit_arrow(ax, (0.76, 0.76), (0.96, 0.96))

    fs.axis_labels(ax, x=("Bulk Propellant Density", r"kg/m$^3$"), y=("Ideal Sea-Level Specific Impulse", "s"))
    fs.title(fig, "Rocket Propellants: Specific Impulse and Bulk Density")
    fs.byline(fig, "Each mark is one oxidizer-fuel pair at 20 bar chamber pressure")
    fs.footnote(fig, r"Ideal NASA CEA at optimum O:F; crosses are ruled out (hypergolic). Off-chart: LOX / LH$_2$ (345 s, 264 kg/m$^3$).")
    fs.stamp(fig, version=VERSION, basis="CALCULATED", date="20261208")
    problems = fs.save(fig, HERE / "figure")
    plt.close(fig)
    return problems


if __name__ == "__main__":
    main()
