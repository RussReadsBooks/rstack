"""Anti-Ashby rocket propellants trade space: neon hatched blobs, flat-text N2O4 and H2O2,
opaque boxed legend over the data, colliding 4-decimal labels, and a yellow starburst."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Ellipse  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import slopfig as sf  # noqa: E402

HERE = Path(__file__).resolve().parent


def main(out=None):
    sf.use()
    fig, ax = sf.figure(height=5.2, left=0.95, right=0.45, top=1.18, bottom=0.92, bg="gradient")

    # Exact same real NASA CEA 20-bar propellant data as deslop-figures/examples/15-propellant-trade-space
    families = [
        (
            "fam_CRYO_v2",
            "#ff0000",
            "///",
            "o",
            [
                (795, 268.0, "LOX/CH4", -12, -16, 18),
                (1016, 259.2, "LOX/RP-1", 10, 12, -22),
                (982, 254.3, "LOX/IPA", -38, 12, 24),
                (975, 249.8, "LOX/EtOH", -46, -14, -18),
                (1000, 240.0, "LOX/75%EtOH", 12, -10, 14),
            ],
        ),
        (
            "fam_N2O_SELFPRESS",
            "#00dd00",
            "xxx",
            "^",
            [
                (688, 234.0, "N2O/C2H6", 4, 16, 28),
                (739, 233.6, "N2O/C3H8", 8, -18, -24),
                (790, 231.8, "N2O/RP-1", 14, 12, 20),
                (786, 230.2, "N2O/IPA", -12, -18, -16),
                (786, 228.9, "N2O/E85", 20, -10, 24),
                (786, 227.9, "N2O/EtOH", -24, -16, -26),
            ],
        ),
        (
            "fam_HYPERGOLIC_OK",
            "#ff00dd",
            "+++",
            "*",
            [
                (1186, 251.9, "N2O4/A50", -16, 16, 22),
                (1180, 251.2, "N2O4/MMH", 10, -14, -20),
                (1156, 249.1, "N2O4/UDMH", -28, -18, 26),
                (1241, 237.4, "IRFNA/UDMH", -8, -16, -18),
            ],
        ),
        (
            "fam_H2O2_STORABLE",
            "#0022ff",
            "\\\\\\",
            "s",
            [
                (1284, 232.3, "90% H2O2/RP-1", -88, 12, 16),
                (1227, 228.2, "90% H2O2/EtOH", -72, -16, -20),
            ],
        ),
    ]

    # Garish opaque cross-hatched neon ellipses replacing calm Ashby domains
    for key, col, hatch, _, pts in families:
        xs = np.array([p[0] for p in pts], dtype=float)
        ys = np.array([p[1] for p in pts], dtype=float)
        cx, cy = float(np.mean(xs)), float(np.mean(ys))
        w = max(float(np.ptp(xs)) * 1.45, 165.0)
        h = max(float(np.ptp(ys)) * 1.55, 11.5)
        blob = Ellipse(
            (cx, cy),
            width=w,
            height=h,
            facecolor=col,
            edgecolor="#000000",
            linewidth=2.4,
            hatch=hatch,
            alpha=0.45,
            zorder=3,
            path_effects=sf.SHADOW,
        )
        ax.add_patch(blob)

    # Oversized markers with thick black borders + colliding flat-text 4-decimal boxes
    for key, col, hatch, marker, pts in families:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ms = 14 if marker == "*" else 10.5
        ax.plot(
            xs,
            ys,
            linestyle="none",
            marker=marker,
            markersize=ms,
            markerfacecolor=col,
            markeredgecolor="#000000",
            markeredgewidth=2.0,
            label=f"{key} (n={len(pts)})",
            zorder=7,
            path_effects=sf.LINE_SHADOW,
        )
        for x, y, name, dx, dy, rot in pts:
            ax.annotate(
                f"{name}: {y:.4f}s",
                xy=(x, y),
                xytext=(dx, dy),
                textcoords="offset points",
                rotation=rot,
                fontsize=7.6,
                fontweight="bold",
                fontfamily=sf.FONT_DATA,
                color="#000000",
                bbox=dict(boxstyle="square,pad=0.10", facecolor="#ffff88", edgecolor=col, lw=1.1),
                zorder=11,
            )

    # Awful non-round axis limits instead of clean round ticks
    ax.set_xlim(573, 1427)
    ax.set_ylim(216.5, 279.5)

    # Giant opaque yellow legend parked right over the middle of the trade space
    sf.legend_crime(ax, loc="upper right", title="PROPELLANT_FAMILY_KEY_v9", ncol=1)

    # Yellow starburst replacing the calm Figure of Merit arrow, pointing at a ruled-out hypergolic
    sf.starburst(
        ax,
        0.25,
        0.82,
        "BEST SYNERGY?!\nTRY N2O4 / A50!",
        xy=(1186, 251.9),
        radius=0.12,
        wide=1.75,
        fontsize=8.2,
    )

    sf.axis_labels(ax, x="BULK_DENSITY_KG_M3_RAW (kg/m3)", y="Isp_SL_20bar_CEA (sec)")
    sf.title(fig, "ROCKET PROPELLANTS: ISP VS DENSITY TRADE SPACE!!!")
    sf.subtitle(fig, "Comprehensive 20-bar oxidizer-fuel scatter visualization across all four families")
    sf.footnote(
        fig,
        "© 2026 Christopher Kalitin, used with permission. Ideal NASA CEA at optimum O:F; hypergolics marked with stars. Off-chart: LOX/LH2 (345.0s, 264 kg/m3).",
    )
    sf.stamp(fig, version="9.4_ASHBY_CRIME", basis="EXCEL_CHART_3", watermark="FINAL_v9_REAL_USE_THIS_ONE", date="2026-12-27 16:45:03.812409")
    problems = sf.save(fig, out or HERE / "figure")
    plt.close(fig)
    return problems


if __name__ == "__main__":
    main()
