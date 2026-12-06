"""slopfig: the mechanics of the slop-figures skill.

Copy this folder into a project and `import slopfig as sf`. The skill's SKILL.md
holds the bad judgment; this module turns ordinary, respectable figures into
hard-to-read, cluttered, anti-Tufte chart crimes the same way every time.
"""
from __future__ import annotations

import datetime as _dt
import logging
import math
from pathlib import Path

import matplotlib
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib import patheffects as pe
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Polygon, Rectangle
from matplotlib.text import Text
from matplotlib.ticker import AutoMinorLocator

__version__ = "1.0"

WIDTH = 7.2  # inches, matching deslopfig so side-by-side pairs line up

# Eye-searing palette
RAINBOW = [
    "#ff0000", "#00dd00", "#0022ff", "#ff00dd",
    "#ffaa00", "#00d4ff", "#8800ff", "#e6e600",
    "#ff4488", "#00ff88",
]
NEON_RED = "#ff0022"
NEON_GREEN = "#00cc22"
NEON_YELLOW = "#ffee00"
NEON_MAGENTA = "#ff00cc"
NEON_CYAN = "#00ccff"
CREAM = "#fff4cc"
BEIGE = "#f2e6c2"
MINT_SLOP = "#e4f7dc"

# Tufte's "vibrating moire" cross-hatching catalog
HATCHES = ["///", "xxx", "+++", "\\\\\\", "ooo", "***", "///---", "..."]

# Messy footer labels
BASES = (
    "FINAL_FINAL_v7",
    "INTERNAL_DRAFT",
    "UNFORMATTED_EXPORT",
    "EXCEL_CHART_3",
    "VIBES",
    "SLIDE_DECK_COPY",
    "PROPRIETARY",
    "AUTO_GENERATED",
)

WATERMARKS = (
    "CONFIDENTIAL - DO NOT DISTRIBUTE",
    "FINAL_v9_REAL_USE_THIS_ONE",
    "DRAFT - INTERNAL ONLY",
    "PROPRIETARY CHART",
)

# Clashing font stacks resolved at runtime so the module never crashes on Linux/Windows
_TITLE_CANDIDATES = ["Papyrus", "Impact", "Chalkduster", "Brush Script MT", "DejaVu Serif"]
_BODY_CANDIDATES = ["Comic Sans MS", "Chalkboard SE", "Chalkboard", "Marker Felt", "DejaVu Sans"]
_DATA_CANDIDATES = ["Courier New", "Times New Roman", "DejaVu Sans Mono"]

FONT_TITLE = "DejaVu Serif"
FONT_BODY = "DejaVu Sans"
FONT_DATA = "DejaVu Sans Mono"

SHADOW = [pe.SimplePatchShadow(offset=(4, -4), shadow_rgbFace="#222222", alpha=0.55), pe.Normal()]
LINE_SHADOW = [pe.SimpleLineShadow(offset=(3.5, -3.5), shadow_color="#222222", alpha=0.50), pe.Normal()]
HARD_OUTLINE = [pe.withStroke(linewidth=2.6, foreground="#000000"), pe.Normal()]


def _pick_font(candidates):
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            return name
    return candidates[-1]


def _title_weight():
    return "normal" if FONT_TITLE == "Papyrus" else "bold"


def use():
    """Load the slopfig style sheet and pick three clashing fonts from the system."""
    global FONT_TITLE, FONT_BODY, FONT_DATA
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.style.use(str(Path(__file__).parent / "slopfig.mplstyle"))
    FONT_TITLE = _pick_font(_TITLE_CANDIDATES)
    FONT_BODY = _pick_font(_BODY_CANDIDATES)
    FONT_DATA = _pick_font(_DATA_CANDIDATES)
    plt.rcParams["font.family"] = FONT_BODY
    plt.rcParams["axes.titleweight"] = "bold"


# ---------------------------------------------------------------- canvases

def _apply_gradient(ax, top_color="#ffdfba", bottom_color="#c6f5ff", alpha=0.85):
    """Paint a distracting vertical color gradient behind the plot area without locking axis limits."""
    grad = np.linspace(0, 1, 256).reshape(256, 1)
    cmap = mcolors.LinearSegmentedColormap.from_list("slop_bg", [bottom_color, top_color])
    im = ax.imshow(
        grad,
        aspect="auto",
        cmap=cmap,
        origin="lower",
        extent=(0, 1, 0, 1),
        transform=ax.transAxes,
        zorder=0,
        alpha=alpha,
        clip_on=True,
    )
    im.set_in_layout(False)
    ax.ignore_existing_data_limits = True
    ax.autoscale(True)


def _style_axes(ax, bg="gradient"):
    ax.set_axisbelow(False)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(2.6)
        spine.set_color("#000000")
    ax.grid(True, which="major", color="#222222", lw=1.3, ls="--", alpha=0.72, zorder=9)
    ax.grid(True, which="minor", color="#777777", lw=0.8, ls=":", alpha=0.65, zorder=9)
    for axis in (ax.xaxis, ax.yaxis):
        if axis.get_scale() == "linear":
            axis.set_minor_locator(AutoMinorLocator(5))
    if bg == "gradient":
        _apply_gradient(ax)
    elif bg == "beige":
        ax.set_facecolor(BEIGE)
    elif bg == "mint":
        ax.set_facecolor(MINT_SLOP)
    elif bg == "yellow":
        ax.set_facecolor("#fff8aa")


def figure(height=5.2, left=0.95, right=0.50, top=1.18, bottom=0.92, bg="gradient", facecolor=CREAM):
    """One cluttered plot with heavy four-sided box frame, loud background, and grid on top."""
    fig = plt.figure(figsize=(WIDTH, height), facecolor=facecolor)
    ax = fig.add_axes(
        (left / WIDTH, bottom / height, (WIDTH - left - right) / WIDTH, (height - top - bottom) / height)
    )
    _style_axes(ax, bg=bg)
    fig._sf_bg = bg
    return fig, ax


def canvas(height=5.4, facecolor=CREAM):
    """A garish framed canvas for 3D pies, verdict matrices, and cluttered diagrams."""
    fig = plt.figure(figsize=(WIDTH, height), facecolor=facecolor)
    ax = fig.add_axes((0.03, 0.06, 0.94, 0.78))
    ax.set_facecolor(MINT_SLOP)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(3.0)
        spine.set_color("#000000")
    ax.set_xticks([])
    ax.set_yticks([])
    ax._sf_canvas = True
    fig._sf_bg = "canvas"
    return fig, ax


# ---------------------------------------------------------------- words & chartjunk

def title(fig, text, color="#cc0000", box=True, fontsize=14.5):
    """Shout the title in ALL CAPS using Papyrus or Impact, inside a yellow banner box."""
    kw = dict(
        ha="center",
        va="top",
        fontsize=fontsize,
        fontweight=_title_weight(),
        fontfamily=FONT_TITLE,
        color=color,
        path_effects=[pe.withStroke(linewidth=2.0, foreground="#ffffff"), pe.Normal()],
    )
    if box:
        kw["bbox"] = dict(
            boxstyle="square,pad=0.30",
            facecolor="#ffff66",
            edgecolor="#cc0000",
            linewidth=2.5,
        )
    t = fig.text(0.5, 0.975, text.upper(), **kw)
    t.set_gid("slop_title")
    return t


def subtitle(fig, text, color="#0000aa"):
    """Repeat the title in clashing Comic Sans italics."""
    t = fig.text(
        0.5,
        0.885,
        text,
        ha="center",
        va="top",
        fontsize=10.2,
        fontstyle="italic",
        fontweight="bold",
        fontfamily=FONT_BODY,
        color=color,
    )
    t.set_gid("slop_subtitle")
    return t


def axis_labels(ax, x="", y="", x_color="#880000", y_color="#005500"):
    """Loud bold axis labels in clashing colors and fonts."""
    if x:
        ax.set_xlabel(x, fontsize=11.5, fontweight="bold", fontfamily=FONT_BODY, color=x_color, labelpad=6)
    if y:
        ax.set_ylabel(y, fontsize=11.5, fontweight="bold", fontfamily=FONT_DATA, color=y_color, labelpad=6)


def starburst(ax, x, y, text, xy=None, radius=0.115, points=14, fill="#ffee00", edge="#dd0000",
              text_color="#cc0000", fontsize=8.8, coords="axes", xy_coords="data", wide=1.45):
    """Draw a jagged promotional starburst badge and optional thick red arrow."""
    tr = ax.transAxes if coords == "axes" else ax.transData
    if xy is not None:
        tr_xy = ax.transAxes if xy_coords == "axes" else ax.transData
        ann = ax.annotate(
            "",
            xy=xy,
            xycoords=tr_xy,
            xytext=(x, y),
            textcoords=tr,
            arrowprops=dict(
                arrowstyle="-|>,head_length=1.0,head_width=0.6",
                linewidth=3.2,
                color="#dd0000",
                path_effects=LINE_SHADOW,
            ),
            zorder=14,
        )
        ann.set_gid("starburst_arrow")
    angles = np.linspace(0, 2 * np.pi, points * 2, endpoint=False)
    radii = np.where(np.arange(points * 2) % 2 == 0, radius, radius * 0.72)
    bbox = ax.get_position()
    fig_w, fig_h = ax.figure.get_size_inches()
    aspect = (bbox.width * fig_w) / max(bbox.height * fig_h, 1e-6)
    xs = x + (radii * wide / aspect) * np.cos(angles)
    ys = y + radii * np.sin(angles)
    star = Polygon(
        np.column_stack([xs, ys]),
        closed=True,
        facecolor=fill,
        edgecolor=edge,
        linewidth=2.4,
        transform=tr,
        zorder=15,
        path_effects=SHADOW,
    )
    ax.add_patch(star)
    t = ax.text(
        x,
        y,
        text,
        transform=tr,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight=_title_weight(),
        fontfamily=FONT_TITLE,
        color=text_color,
        zorder=16,
    )
    t.set_gid("starburst")
    return star, t


def legend_crime(ax, loc="center", title="DATA SERIES KEY", ncol=1, **kwargs):
    """Drop an oversized opaque yellow legend box with shadow directly over the data."""
    leg = ax.legend(
        loc=loc,
        ncol=ncol,
        title=title,
        frameon=True,
        shadow=True,
        fancybox=False,
        facecolor="#ffffcc",
        edgecolor="#000000",
        framealpha=0.95,
        borderpad=0.8,
        fontsize=9.0,
        title_fontsize=10.0,
        **kwargs,
    )
    leg.set_zorder(18)
    leg.get_frame().set_linewidth(2.2)
    leg.get_title().set_fontfamily(FONT_TITLE)
    leg.get_title().set_fontweight(_title_weight())
    return leg


def footnote(fig, text):
    """Tiny pale-gray fine print crammed into the bottom edge."""
    t = fig.text(
        0.02,
        0.032,
        text,
        ha="left",
        va="bottom",
        fontsize=5.5,
        color="#a8a090",
        fontfamily=FONT_DATA,
    )
    t.set_gid("slop_footnote")
    return t


def stamp(fig, version="9.4_FINAL_REAL", basis="EXCEL_CHART_3", watermark=None, date=None):
    """Stamp a bloated footer with microsecond timestamp, bogus version string, and optional watermark."""
    date = date or _dt.date.today().strftime("%Y-%m-%d %H:%M:%S.%f")
    if watermark:
        wm = fig.text(
            0.5,
            0.5,
            watermark,
            ha="center",
            va="center",
            rotation=28,
            fontsize=28,
            fontweight=_title_weight(),
            fontfamily=FONT_TITLE,
            color="#cc0000",
            alpha=0.25,
            zorder=25,
        )
        wm.set_gid("watermark")
    fig.text(
        0.015,
        0.008,
        f"Export: {basis} (saved {date})",
        ha="left",
        va="bottom",
        fontsize=7.5,
        fontfamily=FONT_DATA,
        color="#666666",
    ).set_gid("slop_footer")
    fig.text(
        0.985,
        0.008,
        f"CHART_v{version}",
        ha="right",
        va="bottom",
        fontsize=7.5,
        fontweight="bold",
        fontfamily=FONT_DATA,
        color="#aa0000",
    ).set_gid("slop_footer")
    fig._sf_stamped = True
    fig._sf_basis = basis


def fake_precision(val, decimals=6, suffix=""):
    """Format an ordinary number with absurd trailing digits."""
    return f"{val:.{decimals}f}{suffix}"


# ---------------------------------------------------------------- chartjunk plotters

def bars_crime(ax, x, values, labels=None, width=0.62, hatches=True, fake_3d=True,
               decimals=5, suffix="", rotate_labels=38, colors=None):
    """Draw rainbow cross-hatched fake-3D bars with colliding over-precise labels."""
    x = np.asarray(x, dtype=float)
    values = np.asarray(values, dtype=float)
    colors = colors or [RAINBOW[i % len(RAINBOW)] for i in range(len(values))]
    dx = width * 0.16
    ymin_hint = 0.0
    dy = max(float(np.max(values)) * 0.055, 1e-4)
    bars = []
    for i, (xi, vi) in enumerate(zip(x, values)):
        c = colors[i % len(colors)]
        h = HATCHES[i % len(HATCHES)] if hatches else None
        if fake_3d:
            dark = tuple(max(ch * 0.55, 0.0) for ch in mcolors.to_rgb(c))
            light = tuple(min(ch * 0.75 + 0.25, 1.0) for ch in mcolors.to_rgb(c))
            side = Polygon(
                [
                    (xi + width / 2, ymin_hint),
                    (xi + width / 2 + dx, ymin_hint + dy),
                    (xi + width / 2 + dx, vi + dy),
                    (xi + width / 2, vi),
                ],
                closed=True,
                facecolor=dark,
                edgecolor="#000000",
                linewidth=1.5,
                zorder=4,
            )
            top = Polygon(
                [
                    (xi - width / 2, vi),
                    (xi + width / 2, vi),
                    (xi + width / 2 + dx, vi + dy),
                    (xi - width / 2 + dx, vi + dy),
                ],
                closed=True,
                facecolor=light,
                edgecolor="#000000",
                linewidth=1.5,
                zorder=5,
            )
            ax.add_patch(side)
            ax.add_patch(top)
        rect = ax.bar(
            xi,
            vi - ymin_hint,
            bottom=ymin_hint,
            width=width,
            color=c,
            edgecolor="#000000",
            linewidth=2.0,
            hatch=h,
            zorder=6,
            label=labels[i] if labels else f"Series_{i + 1:02d}_FINAL",
        )[0]
        rect.set_path_effects(SHADOW)
        bars.append(rect)
        ax.text(
            xi + dx * 0.35,
            vi + dy * 0.75,
            fake_precision(vi, decimals=decimals, suffix=suffix),
            ha="center",
            va="bottom",
            rotation=rotate_labels,
            fontsize=8.8,
            fontweight="bold",
            fontfamily=FONT_DATA,
            color="#000000",
            bbox=dict(boxstyle="square,pad=0.12", facecolor="#ffff99", edgecolor="#cc0000", lw=1.0),
            zorder=12,
        )
    if labels:
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=9.5, fontweight="bold", fontfamily=FONT_BODY)
    return bars


def _draw_shaded_ball(ax, cx, cy, r, base_color="#f5fbff", shadow_color="#7ba4c7", zorder=6):
    ax.add_patch(
        Circle(
            (cx, cy), r,
            facecolor=shadow_color,
            edgecolor="#112244",
            linewidth=max(1.0, min(2.4, r * 4.5)),
            zorder=zorder,
        )
    )
    ax.add_patch(
        Circle((cx - 0.12 * r, cy + 0.10 * r), r * 0.84, facecolor="#dceeff", edgecolor="none", zorder=zorder + 0.1)
    )
    ax.add_patch(
        Circle((cx - 0.22 * r, cy + 0.20 * r), r * 0.62, facecolor=base_color, edgecolor="none", zorder=zorder + 0.2)
    )
    ax.add_patch(
        Circle((cx - 0.34 * r, cy + 0.34 * r), r * 0.22, facecolor="#ffffff", edgecolor="none", alpha=0.9, zorder=zorder + 0.3)
    )


def _draw_snowman(ax, cx, ground_y, height, scarf_color="#ff0000", zorder=6):
    r1 = 0.225 * height
    r2 = 0.160 * height
    r3 = 0.112 * height
    y1 = ground_y + r1
    y2 = ground_y + 1.72 * r1 + r2
    y3 = y2 + 0.78 * r2 + r3

    ax.add_patch(
        Ellipse(
            (cx + 0.22 * r1, ground_y + 0.04 * r1),
            width=2.5 * r1,
            height=0.45 * r1,
            facecolor="#2a3b4d",
            alpha=0.35,
            edgecolor="none",
            zorder=zorder - 1,
        )
    )
    arm_lw = max(1.0, min(3.2, height * 0.8))
    ax.plot([cx - 0.85 * r2, cx - 2.05 * r2], [y2 + 0.15 * r2, y2 + 0.75 * r2], color="#5c3317", lw=arm_lw, zorder=zorder - 0.2)
    ax.plot([cx + 0.85 * r2, cx + 2.05 * r2], [y2 + 0.15 * r2, y2 + 0.75 * r2], color="#5c3317", lw=arm_lw, zorder=zorder - 0.2)

    _draw_shaded_ball(ax, cx, y1, r1, zorder=zorder)
    _draw_shaded_ball(ax, cx, y2, r2, zorder=zorder + 1)
    _draw_shaded_ball(ax, cx, y3, r3, zorder=zorder + 2)

    for offset in (-0.35, 0.0, 0.35):
        ax.add_patch(Circle((cx, y2 + offset * r2), 0.11 * r2, facecolor="#111111", zorder=zorder + 2.5))

    scarf_y = y2 + 0.78 * r2
    ax.add_patch(
        Rectangle(
            (cx - 0.92 * r3, scarf_y - 0.18 * r3), 1.84 * r3, 0.34 * r3,
            facecolor=scarf_color, edgecolor="#000000", linewidth=max(0.7, height * 0.28), zorder=zorder + 3.2,
        )
    )
    ax.add_patch(
        Polygon(
            [
                (cx + 0.35 * r3, scarf_y - 0.15 * r3),
                (cx + 0.90 * r3, scarf_y - 0.15 * r3),
                (cx + 1.15 * r3, scarf_y - 1.25 * r3),
                (cx + 0.55 * r3, scarf_y - 1.25 * r3),
            ],
            closed=True, facecolor=scarf_color, edgecolor="#000000", linewidth=max(0.7, height * 0.28), zorder=zorder + 3.1,
        )
    )
    ax.add_patch(Circle((cx - 0.32 * r3, y3 + 0.22 * r3), 0.12 * r3, facecolor="#000000", zorder=zorder + 3.5))
    ax.add_patch(Circle((cx + 0.32 * r3, y3 + 0.22 * r3), 0.12 * r3, facecolor="#000000", zorder=zorder + 3.5))
    ax.add_patch(
        Polygon(
            [(cx, y3 + 0.08 * r3), (cx, y3 - 0.16 * r3), (cx + 0.95 * r3, y3 - 0.05 * r3)],
            closed=True, facecolor="#ff6600", edgecolor="#000000", linewidth=max(0.6, height * 0.22), zorder=zorder + 3.6,
        )
    )
    hat_y = y3 + 0.78 * r3
    ax.add_patch(Rectangle((cx - 1.25 * r3, hat_y), 2.50 * r3, 0.22 * r3, facecolor="#111111", edgecolor="#000000", zorder=zorder + 3.7))
    ax.add_patch(Rectangle((cx - 0.80 * r3, hat_y + 0.20 * r3), 1.60 * r3, 1.15 * r3, facecolor="#1a1a1a", edgecolor="#000000", zorder=zorder + 3.7))
    ax.add_patch(Rectangle((cx - 0.80 * r3, hat_y + 0.20 * r3), 1.60 * r3, 0.24 * r3, facecolor=scarf_color, edgecolor="none", zorder=zorder + 3.8))
    return hat_y + 1.35 * r3


def snowman_chart(ax, categories, values, unit="", show_cube_claim=True):
    """Scale 3D-shaded snowmen linearly in BOTH height AND width proportional to value,
    so steady linear growth looks quadratic in area and cubic in volume."""
    vals = np.asarray(values, dtype=float)
    vmax = float(np.max(vals))
    ax.set_aspect("equal", adjustable="box")
    ax.set_facecolor("#d6ecff")
    _apply_gradient(ax, top_color="#7eb8ff", bottom_color="#eef8ff", alpha=0.9)
    max_h = 3.2
    heights = max_h * (vals / vmax)
    radii = 0.225 * heights
    xs = []
    cur = 0.55
    for i, r in enumerate(radii):
        if i == 0:
            xs.append(cur)
        else:
            cur += max(1.15, radii[i - 1] + r + 0.28)
            xs.append(cur)
    total_w = xs[-1] + radii[-1] + 0.65
    ground_y = 0.55
    ax.add_patch(Rectangle((0, 0), total_w, ground_y + 0.12, facecolor="#f7fbff", edgecolor="#336699", lw=2.0, zorder=2))

    ax.set_xlim(0, total_w)
    ax.set_ylim(0, max_h + 1.48)
    ax.set_xticks(xs)
    ax.set_xticklabels(categories, fontsize=11, fontweight="bold", fontfamily=FONT_BODY, color="#880000")
    ax.tick_params(axis="y", labelsize=9)
    ax.grid(True, which="both", color="#333333", ls="--", lw=1.1, alpha=0.55, zorder=10)

    tops = []
    for i, (cx, h, v, cat) in enumerate(zip(xs, heights, vals, categories)):
        scarf = RAINBOW[i % len(RAINBOW)]
        top_y = _draw_snowman(ax, cx, ground_y, h, scarf_color=scarf, zorder=5 + i * 0.01)
        tops.append(top_y)
        ax.text(
            cx, top_y + 0.06, f"{v:,.4f} {unit}".strip(),
            ha="center", va="bottom", fontsize=9.5, fontweight="bold", fontfamily=FONT_DATA, color="#000000",
            bbox=dict(boxstyle="square,pad=0.14", facecolor="#ffff66", edgecolor="#cc0000", lw=1.4), zorder=15,
        )
        ax.plot([], [], marker="o", markersize=10, color=scarf, markeredgecolor="#000000",
                lw=0, label=f"{cat}: {v:.3f} {unit}".strip())

    if show_cube_claim and len(xs) >= 2:
        arrow = FancyArrowPatch(
            posA=(xs[0], tops[0] + 0.52),
            posB=(xs[-1] - 0.25, tops[-1] + 0.42),
            connectionstyle="arc3,rad=0.28",
            arrowstyle="-|>,head_length=12,head_width=7",
            linewidth=4.0,
            color="#ff0000",
            zorder=14,
            path_effects=LINE_SHADOW,
        )
        ax.add_patch(arrow)
        ratio = vals[-1] / vals[0]
        ax.text(
            xs[0] + (xs[-1] - xs[0]) * 0.61,
            max_h + 1.06,
            f"LOOKS LIKE {ratio ** 3:.0f}x CUBIC EXPLOSION!\n(Actually just {ratio:.0f}x linear!)",
            ha="center", va="center", fontsize=9.2, fontweight=_title_weight(), fontfamily=FONT_TITLE,
            color="#cc0000",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#ffee00", edgecolor="#cc0000", lw=2.2),
            zorder=16,
        )
    return xs, tops


def pie_3d(ax, values, labels, explode=None, tilt=0.50, depth=0.24, startangle=-125,
           fudge_total=1.0, colors=None):
    """Draw a tilted 3D extruded exploded rainbow pie chart with moire hatching,
    crossing leader lines, and a redundant legend."""
    vals = np.asarray(values, dtype=float)
    fracs = vals / np.sum(vals)
    n = len(vals)
    explode = explode if explode is not None else [0.16 if i == 0 else 0.06 for i in range(n)]
    colors = colors or [RAINBOW[i % len(RAINBOW)] for i in range(n)]

    ax.set_aspect("equal", adjustable="box")
    _apply_gradient(ax, top_color="#ffe4f2", bottom_color="#ffffcc", alpha=0.85)
    ax.grid(True, color="#444444", ls="--", lw=1.1, alpha=0.55, zorder=10)

    angles = []
    a = startangle
    for f in fracs:
        da = 360.0 * f
        angles.append((a, a + da))
        a += da

    order = sorted(
        range(n),
        key=lambda i: math.sin(math.radians(0.5 * (angles[i][0] + angles[i][1]))),
        reverse=True,
    )

    for rank, i in enumerate(order):
        a0, a1 = angles[i]
        mid = math.radians(0.5 * (a0 + a1))
        ex = explode[i] * math.cos(mid)
        ey = explode[i] * math.sin(mid) * tilt
        c = colors[i % len(colors)]
        dark = tuple(max(ch * 0.52, 0.0) for ch in mcolors.to_rgb(c))

        theta = np.linspace(math.radians(a0), math.radians(a1), 80)
        xs_top = ex + np.cos(theta)
        ys_top = ey + np.sin(theta) * tilt
        xs_bot = xs_top
        ys_bot = ys_top - depth

        base_z = 3 + rank * 0.2
        rim_pts = np.vstack([np.column_stack([xs_top, ys_top]), np.column_stack([xs_bot[::-1], ys_bot[::-1]])])
        ax.add_patch(Polygon(rim_pts, closed=True, facecolor=dark, edgecolor="#000000", lw=1.4, zorder=base_z))
        for ang in (math.radians(a0), math.radians(a1)):
            wall = Polygon(
                [
                    (ex, ey),
                    (ex + math.cos(ang), ey + math.sin(ang) * tilt),
                    (ex + math.cos(ang), ey + math.sin(ang) * tilt - depth),
                    (ex, ey - depth),
                ],
                closed=True, facecolor=dark, edgecolor="#000000", lw=1.2, zorder=base_z + 0.05,
            )
            ax.add_patch(wall)

        top_pts = np.vstack([[(ex, ey)], np.column_stack([xs_top, ys_top])])
        ax.add_patch(
            Polygon(
                top_pts, closed=True, facecolor=c, edgecolor="#000000", linewidth=1.8,
                hatch=HATCHES[i % len(HATCHES)] if i % 2 == 0 else None, zorder=base_z + 0.12,
            )
        )
        pct = fracs[i] * 100.0 * fudge_total
        ax.plot([], [], marker="s", markersize=11, color=c, markeredgecolor="#000000", lw=0,
                label=f"{labels[i]} ({pct:.3f}%)")

        r_lbl = 1.24 if i % 2 == 0 else 1.06
        lx = ex + r_lbl * math.cos(mid + (0.14 if i % 2 else -0.10))
        ly = ey + r_lbl * math.sin(mid) * tilt * 1.35
        ax.annotate(
            f"{labels[i]}\n{pct:.4f}%",
            xy=(ex + 0.72 * math.cos(mid), ey + 0.72 * math.sin(mid) * tilt),
            xytext=(lx, ly),
            ha="center", va="center", fontsize=8.4, fontweight="bold", fontfamily=FONT_DATA, color="#000000",
            bbox=dict(boxstyle="square,pad=0.14", facecolor="#ffffaa", edgecolor="#000000", lw=1.1),
            arrowprops=dict(arrowstyle="->", color="#000000", lw=1.4),
            zorder=16,
        )
    ax.set_xlim(-1.85, 1.85)
    ax.set_ylim(-1.25, 1.25)


# ---------------------------------------------------------------- inverted checker

def _is_white(color):
    try:
        rgba = mcolors.to_rgba(color)
        return rgba[0] > 0.96 and rgba[1] > 0.96 and rgba[2] > 0.96
    except ValueError:
        return False


def check(fig):
    """Inverted quality checker: reports every way the figure is accidentally too clean or
    readable. An empty list means certified chart crime."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    problems = []

    colors = set()
    for ax in fig.axes:
        for line in ax.get_lines():
            if line.get_visible():
                colors.add(mcolors.to_hex(line.get_color()))
        for patch in ax.patches:
            if patch.get_visible():
                fc = patch.get_facecolor()
                if len(fc) == 4 and fc[3] > 0:
                    colors.add(mcolors.to_hex(fc[:3]))
        for coll in ax.collections:
            if coll.get_visible():
                for fc in coll.get_facecolor():
                    if len(fc) >= 3:
                        colors.add(mcolors.to_hex(fc[:3]))
    if len(colors) < 4:
        problems.append(
            f"too restrained: only {len(colors)} distinct colors found. Add rainbow fills, hatching, or a jet palette"
        )

    has_legend = any(ax.get_legend() is not None for ax in fig.axes) or bool(fig.legends)
    if not has_legend:
        problems.append(
            "no boxed legend: move direct labels off the data and into an opaque yellow legend box with a shadow"
        )

    boxes = []
    for t in fig.findobj(Text):
        s = t.get_text().strip()
        if not s or not t.get_visible() or t.get_gid() in ("watermark", "slop_footer", "slop_footnote"):
            continue
        bb = Text.get_window_extent(t, r)
        if bb.width >= 1 and bb.height >= 1:
            boxes.append((s, bb))
    overlaps = 0
    for i, (_, b1) in enumerate(boxes):
        for _, b2 in boxes[i + 1:]:
            ox = min(b1.x1, b2.x1) - max(b1.x0, b2.x0)
            oy = min(b1.y1, b2.y1) - max(b1.y0, b2.y0)
            if ox > -4 and oy > -4:
                overlaps += 1
    if overlaps == 0:
        problems.append(
            "suspiciously legible: zero text collisions detected. Add 5-decimal-place labels or enlarge the legend"
        )

    for ax in fig.axes:
        if getattr(ax, "_sf_canvas", False):
            continue
        if not (ax.spines["top"].get_visible() and ax.spines["right"].get_visible()):
            problems.append("open Tufte frame detected: restore top and right spines at >= 2.5 pt black")
            break
    for ax in fig.axes:
        if getattr(ax, "_sf_canvas", False):
            continue
        if ax.get_axisbelow():
            problems.append("grid is hiding behind data: set ax.set_axisbelow(False) so gridlines cut across marks")
            break

    if _is_white(fig.get_facecolor()) and all(_is_white(ax.get_facecolor()) for ax in fig.axes):
        problems.append("plain white background detected: add a cream canvas or garish gradient fill")

    if not getattr(fig, "_sf_stamped", False):
        problems.append("missing messy footer stamp: call sf.stamp(fig) before saving")

    return problems


def save(fig, path):
    """Write path.png (200 dpi) and path.svg. Runs the inverted check() and prints any
    accidental readability."""
    problems = check(fig)
    path = Path(path).with_suffix("")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=200, facecolor=fig.get_facecolor())
    fig.savefig(path.with_suffix(".svg"), facecolor=fig.get_facecolor())
    if problems:
        for p in problems:
            print(f"slopfig check: {p}")
    else:
        print("slopfig check: certified chart crime")
    return problems
