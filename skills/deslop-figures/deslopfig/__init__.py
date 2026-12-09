"""deslopfig: the mechanics of the deslop-figures skill.

Copy this folder into a project and `import deslopfig as fs`. The skill's SKILL.md
holds the judgment; this module holds what a computer can do the same way every time.
"""
from __future__ import annotations

import datetime as _dt
import os
import re
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib import patheffects as pe
from matplotlib.ft2font import FT2Font
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from matplotlib.text import Text
from matplotlib.ticker import AutoMinorLocator, FuncFormatter, LogLocator, MaxNLocator, NullFormatter, NullLocator
from matplotlib.transforms import offset_copy

__version__ = "1.3"

FONT = "IBM Plex Sans"
WIDTH = 7.2  # inches. Every figure is designed at this width; height is free.

# Ink
INK, LINE, MUTED, FOOT = "#1d2733", "#3b4a5c", "#5a6472", "#808080"
UNIT = "#7d858f"
STAMP = "#9a9a9a"  # the footer line only: the project's corner, basis and figure version. Lighter than every other gray.
GRID, GRID_MINOR = "#dde0e5", "#eef0f3"
# Data
ACCENT, GRAY = "#b5452a", "#8a9099"
ACCENT_PALE, GRAY_PALE = "#dfa596", "#c9ced6"
RED = "#c8312b"  # failure only
# Peer categories only: (edge, fill)
GROUPS = {"blue": ("#1f5fa8", "#e3edf8"), "green": ("#2f8a4f", "#e1f2e6"),
          "orange": ("#c2621b", "#fbe8d7"), "violet": ("#6f5a9e", "#ece6f5"),
          "teal": ("#1f7f86", "#dff1f2"), "gold": ("#a8790a", "#f7edcf"),
          "brown": ("#8c5a3c", "#f3e7de")}
# One ordered variable: shades of one hue, dark to light
SHADES = ["#0b2647", "#17406f", "#235a96", "#2f6fb0", "#4384c4", "#5c98d2"]

_SPECTRUM = [(400, "#6a3d9a"), (440, "#6a3d9a"), (470, "#2c5fb0"), (500, "#1f86b4"), (530, "#2f9a6a"), (560, "#7fa51c"),
             (590, "#d9a514"), (610, "#e8851c"), (645, "#d4502a"), (675, "#c8312b"), (720, "#a3261f"), (760, "#8c4a2f")]


def wavelength_color(nm):
    """The real color of light at a wavelength in nm, muted to sit with the house palette.
    Infrared, past about 760 nm, is brown. Gray is kept for things with no color."""
    xs = [w for w, _ in _SPECTRUM]
    rgb = np.array([matplotlib.colors.to_rgb(c) for _, c in _SPECTRUM])
    return matplotlib.colors.to_hex([float(np.interp(nm, xs, rgb[:, i])) for i in range(3)])


# Line roles, for ax.plot(x, y, **fs.PRINCIPAL)
PRINCIPAL = dict(color=ACCENT, lw=2.6, zorder=4, solid_capstyle="butt")  # the line the figure is about
PRINCIPAL_INK = dict(color=INK, lw=1.6, zorder=4)  # the same role when color is spent on real colors, or the curve is jagged
CONTEXT = dict(color=GRAY, lw=1.5, zorder=2)
SHADOW = dict(color=GRAY, lw=1.3, ls=(0, (5, 3)), zorder=3)  # a prior, a baseline, an earlier estimate
TRUTH = dict(color=INK, lw=1.4, zorder=3)
CLOUD = dict(s=8, alpha=0.45, linewidths=0, zorder=3)  # many points: ax.scatter(x, y, color=c, **fs.CLOUD)
FAILURE = dict(color=RED, lw=1.8, ls=(0, (5, 3)), zorder=1)  # the line a result must stay on the good side of
LIMIT = dict(color=MUTED, lw=1.0, ls=(0, (5, 4)), zorder=1)  # a limit or requirement: dashed
GOAL = dict(color=MUTED, lw=1.0, ls=(0, (2, 2)), zorder=1)  # a goal, which is softer than a limit: dotted

# A grid of verdicts: (fill, edge, text color, border). Pink is translucent so it reads as weak, not as an alarm.
VERDICTS = {
    "good": (GROUPS["green"][0], GROUPS["green"][0], "white", "-"),
    "undecided": (GROUPS["green"][1], GROUPS["green"][0], INK, "-"),
    "miss": ("#f3dc86", "#dcc25a", INK, "-"),
    "no measurement": ((0.86, 0.32, 0.30, 0.22), RED, MUTED, (0, (3, 2))),
}
# Before and after: the labels over two versions of the same thing, red for the old one and green for the new.
BEFORE, AFTER = RED, GROUPS["green"][0]

# Type scale, points
T_TITLE, T_BYLINE, T_PANEL, T_AXIS, T_LABEL, T_TICK, T_SMALL, T_FOOT = 16, 11.5, 10.5, 11, 10.5, 10, 9.5, 8.5

_HALO = [pe.Stroke(linewidth=3.2, foreground="white", alpha=0.95), pe.Normal()]
_GLOW = [pe.Stroke(linewidth=7.5, foreground="white", alpha=0.35), pe.Stroke(linewidth=5.5, foreground="white", alpha=0.6),
         pe.Stroke(linewidth=3.6, foreground="white", alpha=1.0), pe.Normal()]


SETTINGS = {}  # the project's deslopfig.toml: author, footer, logo, basis

# Where a figure's numbers came from. One of these goes in the middle of the footer, or nothing does.
BASES = ("MEASURED", "REPORTED", "RETRIEVED", "FITTED", "CALCULATED", "FORWARD MODEL", "SIMULATED", "FORECAST",
         "ESTIMATED", "REQUIREMENT", "ILLUSTRATIVE", "MOCK-UP")


def bases():
    """The basis labels this project allows: its own list from deslopfig.toml, or the twelve above.
    An empty tuple means the project has turned the label off."""
    own = SETTINGS.get("basis")
    if own is None:
        return BASES
    if own.strip().lower() == "off":
        return ()
    return tuple(v.strip().upper() for v in own.split(",") if v.strip())
LOGO_HEIGHT = 0.24  # inches


def _find_settings(explicit=None):
    """The project's deslopfig.toml: the path given, then $DESLOPFIG_SETTINGS, then the nearest one at or
    above the working folder, then at or above the folder that holds deslopfig/. Stops at the repository root."""
    if explicit or os.environ.get("DESLOPFIG_SETTINGS"):
        return Path(explicit or os.environ["DESLOPFIG_SETTINGS"])
    for start in (Path.cwd(), Path(__file__).resolve().parent.parent):
        for folder in (start, *start.parents):
            if (folder / "deslopfig.toml").exists():
                return folder / "deslopfig.toml"
            if (folder / ".git").exists():
                break
    return None


def _read_settings(path):
    """Lines of the form key = "value". Four keys are used: author, footer, logo, basis."""
    out = {"_dir": str(path.parent)}
    for line in path.read_text().splitlines():
        line = line.split("#", 1)[0].strip() if not line.strip().startswith(("'", '"')) else line.strip()
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def use(settings=None):
    """Load the bundled font, the style sheet deslopfig.mplstyle, and the project's deslopfig.toml.
    Call once, before any figure."""
    fonts = Path(__file__).parent / "fonts"
    for f in sorted(fonts.glob("*.ttf")):
        font_manager.fontManager.addfont(str(f))
    if FONT not in {f.name for f in font_manager.fontManager.ttflist}:
        raise RuntimeError(f"{FONT} not found in {fonts}. Copy the whole deslopfig folder, fonts included.")
    plt.style.use(str(Path(__file__).parent / "deslopfig.mplstyle"))
    SETTINGS.clear()
    path = _find_settings(settings)
    if path and path.exists():
        SETTINGS.update(_read_settings(path))


# ---------------------------------------------------------------- canvases

def _style(ax):
    ax.grid(True, which="major", color=GRID, lw=0.8, zorder=0)
    ax.grid(True, which="minor", color=GRID_MINOR, lw=0.5, zorder=0)
    for axis in (ax.xaxis, ax.yaxis):
        if axis.get_scale() == "linear":
            axis.set_minor_locator(AutoMinorLocator())


BYLINE_ROOM = 0.27  # inches added under the title when a figure has a byline


FOOTNOTE_ROOM = 0.42  # inches added above the footer when a figure has a footnote


def figure(height=4.3, left=0.9, right=1.55, top=0.86, bottom=0.73, byline=False, footnote=False):
    """One plot. Margins are in inches. The default right margin leaves room for end
    labels; pass right=0.4 when the figure has none. byline=True and footnote=True make
    the page taller by the room each needs."""
    if byline:
        height, top = height + BYLINE_ROOM, top + BYLINE_ROOM
    if footnote:
        height, bottom = height + FOOTNOTE_ROOM, bottom + FOOTNOTE_ROOM
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes((left / WIDTH, bottom / height, (WIDTH - left - right) / WIDTH, (height - top - bottom) / height))
    _style(ax)
    return fig, ax


def panels(n, rows=1, height=None, left=0.85, right=1.15, top=1.0, bottom=0.88, gap=0.36, vgap=0.62,
           byline=False, footnote=False):
    """n plots per row on one shared scale, tick labels on the left column and bottom row only.
    Returns a list of axes, or a list of rows when rows > 1."""
    if height is None:
        height = 4.1 if rows == 1 else top + bottom + rows * 1.5 + (rows - 1) * vgap
    if byline:
        height, top = height + BYLINE_ROOM, top + BYLINE_ROOM
    if footnote:
        height, bottom = height + FOOTNOTE_ROOM, bottom + FOOTNOTE_ROOM
    fig = plt.figure(figsize=(WIDTH, height))
    w = (WIDTH - left - right - gap * (n - 1)) / n
    h = (height - top - bottom - vgap * (rows - 1)) / rows
    grid, first = [], None
    for j in range(rows):
        row = []
        for i in range(n):
            ax = fig.add_axes(((left + i * (w + gap)) / WIDTH, (bottom + (rows - 1 - j) * (h + vgap)) / height,
                               w / WIDTH, h / height), sharex=first, sharey=first)
            first = first or ax
            if i:
                ax.tick_params(axis="y", which="both", labelleft=False)
            if j < rows - 1:
                ax.tick_params(axis="x", which="both", labelbottom=False)
            _style(ax)
            row.append(ax)
        grid.append(row)
    return fig, (grid[0] if rows == 1 else grid)


def add_axes(fig, left, bottom, width, height):
    """One styled plot at a place given in inches, for layouts that fs.figure and fs.panels do not cover,
    such as stacked plots of different heights. Make the page with plt.figure(figsize=(fs.WIDTH, height))."""
    W, H = fig.get_size_inches()
    ax = fig.add_axes((left / W, bottom / H, width / W, height / H))
    _style(ax)
    return ax


def stack(heights=(1.5, 1.5), gap=0.95, left=0.9, right=1.55, top=0.86, bottom=0.73, sharex=False,
          byline=False, footnote=False):
    """Plots stacked on one page, top first, each as short as its data allows. heights are in inches:
    1.5 suits a few lines or curves. Returns the figure and the plots from top to bottom."""
    if byline:
        top += BYLINE_ROOM
    if footnote:
        bottom += FOOTNOTE_ROOM
    H = top + sum(heights) + gap * (len(heights) - 1) + bottom
    fig = plt.figure(figsize=(WIDTH, H))
    axes, y = [], H - top
    for h in heights:
        y -= h
        ax = add_axes(fig, left, y, WIDTH - left - right, h)
        if sharex and axes:
            ax.sharex(axes[0])
        axes.append(ax)
        y -= gap
    if sharex:
        for ax in axes[:-1]:
            ax.tick_params(axis="x", which="both", labelbottom=False)
    return fig, axes


def canvas(height=4.5):
    """A blank page in inches, for diagrams and tables. Origin at bottom left."""
    fig = plt.figure(figsize=(WIDTH, height))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, WIDTH); ax.set_ylim(0, height); ax.axis("off")
    ax._fs_canvas = True
    return fig, ax


def log_axes(ax, x=True, y=True, dense=False, powers=True, half_decades=False):
    """Log scales, labeled in powers of ten: 10⁻², 10⁻¹, 10⁰. powers=False writes 0.01, 0.1, 1.
    dense=True labels 1, 2 and 5 in each decade as plain numbers (with major grid lines there),
    for an axis under two decades. half_decades=True (or 'x'/'y') puts major grid lines and plain
    tick labels at 1 and 5 in each decade (5, 10, 50, 100, 500) with faint minor grid lines at
    2, 3, 4, 6, 7, 8, 9."""
    def formatter(use_plain):
        def fmt(v, _):
            if use_plain:
                return f"{v:g}"
            e = np.log10(v)
            return f"$10^{{{int(round(e))}}}$" if abs(e - round(e)) < 1e-6 else ""
        return FuncFormatter(fmt)

    for name, on, axis, setter in (("x", x, ax.xaxis, ax.set_xscale), ("y", y, ax.yaxis, ax.set_yscale)):
        if on:
            setter("log")
            hd = (half_decades is True) or (half_decades == name)
            if hd:
                major, minor = (1.0, 5.0), (2.0, 3.0, 4.0, 6.0, 7.0, 8.0, 9.0)
            elif dense:
                major, minor = (1.0, 2.0, 5.0), (3.0, 4.0, 6.0, 7.0, 8.0, 9.0)
            else:
                major, minor = (1.0,), tuple(range(2, 10))
            axis.set_major_locator(LogLocator(base=10, subs=major, numticks=15))  # every decade, even on a narrow panel
            axis.set_minor_locator(LogLocator(base=10, subs=minor, numticks=15))
            axis.set_major_formatter(formatter(dense or hd or not powers))
            axis.set_minor_formatter(NullFormatter())
    _style(ax)


def count_axis(ax, axis="x"):
    """An axis of whole things (channels, satellites, steps): ticks at whole numbers, no minor grid."""
    a = ax.xaxis if axis == "x" else ax.yaxis
    a.set_major_locator(MaxNLocator(integer=True, nbins=16))
    a.set_minor_locator(NullLocator())


def row_axis(ax, labels, bold=()):
    """A y axis of named rows, top row first, for a dot plot of things that have names. Row i sits at y = i.
    It has no tick marks and no horizontal grid; fs.row_guides ties the labels to their marks.
    bold lists the rows whose labels are bold, such as a total. Call it after fs.log_axes. Returns the row positions."""
    n = len(labels)
    y = np.arange(n, dtype=float)
    ax.set_ylim(n - 0.5, -0.5)
    ax.set_yticks(y, labels)
    ax.yaxis.set_minor_locator(NullLocator())
    ax.tick_params(axis="y", length=0, labelsize=T_TICK, labelcolor=INK)
    ax.grid(False, axis="y", which="both")
    for i in bold:
        ax.get_yticklabels()[i].set_fontweight("bold")
    return y


def row_guides(ax, y, x=None, bold=()):
    """Faint lines that tie row labels to their marks. y holds the row positions from fs.row_axis.
    With x, one value per row: a line runs from the left edge of the plot to each row's mark, for rows of one mark.
    Without x: a line runs between neighboring rows, so each row is a lane for its several marks.
    bold lists the rows whose line is heavier, to match a bold label and a heavier dot, such as a total.
    Set the x limits first."""
    y = np.asarray(list(y), dtype=float)
    kw = dict(color=GRID, lw=0.8, zorder=0.8, solid_capstyle="butt")
    if x is None:
        return [ax.axhline((a + b) / 2, **kw) for a, b in zip(y[:-1], y[1:])]
    x0 = ax.get_xlim()[0]
    heavy = dict(kw, color=GRAY_PALE, lw=1.8)
    return [ax.plot([x0, xx], [yy, yy], **(heavy if i in bold else kw))[0]
            for i, (yy, xx) in enumerate(zip(y, np.broadcast_to(x, y.shape)))]


def zero_axis(ax):
    """For a plot of differences: put the dark axis line and its ticks at zero and take away the line at the
    bottom of the plot, so the eye reads above and below zero. Tick labels stay at the bottom.
    Set the limits first."""
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", which="both", length=0)
    color, lw = ax.spines["left"].get_edgecolor(), ax.spines["left"].get_linewidth()
    lo, hi = sorted(ax.get_xlim())
    ax.plot([lo, hi], [0, 0], color=color, lw=lw, zorder=2.6, solid_capstyle="butt")
    for locs, size in ((ax.xaxis.get_majorticklocs(), plt.rcParams["xtick.major.size"]),
                       (ax.xaxis.get_minorticklocs(), plt.rcParams["xtick.minor.size"])):
        t = np.array([v for v in locs if lo <= v <= hi], dtype=float)
        ax.plot(t, np.zeros_like(t), ls="none", marker=3, ms=size, mec=color, mew=plt.rcParams["xtick.major.width"],
                zorder=2.6, clip_on=False)
    ax.set_xlim(lo, hi)


# ---------------------------------------------------------------- words

def title(fig, text):
    """Bold, centered, one line, Title Case. Names the subject, never the conclusion."""
    h = fig.get_figheight()
    t = fig.text(0.5, 1 - 0.36 / h, text, ha="center", va="center", fontsize=T_TITLE, fontweight="bold", color=INK)
    t.set_gid("title")
    return t


def byline(fig, text):
    """Optional line under the title: one idea the title does not have, in plain words.
    Sentence case, one line. Scope or what is counted, never settings and never the conclusion."""
    h = fig.get_figheight()
    t = fig.text(0.5, 1 - 0.67 / h, text, ha="center", va="center", fontsize=T_BYLINE, color=MUTED)
    t.set_gid("byline")
    return t


def name_code(ax, x, y, name, code, ha="left", va="center", fontsize=T_LABEL, bold=False, transform=None):
    """A plain name with its code after it in gray parentheses: Liquid water path (P2)."""
    fig = ax.figure
    tr = transform or ax.transData
    kw = dict(ha=ha, va=va, fontsize=fontsize)
    n = ax.text(x, y, name, color=INK, fontweight="bold" if bold else "normal", transform=tr, **kw)
    c = ax.text(x, y, f"({code})", color=UNIT, transform=tr, **kw)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    gap = 0.35 * fontsize
    if ha == "right":
        n.set_transform(offset_copy(tr, fig=fig, x=-(c.get_window_extent(r).width * 72 / fig.dpi + gap), units="points"))
    else:
        c.set_transform(offset_copy(tr, fig=fig, x=n.get_window_extent(r).width * 72 / fig.dpi + gap, units="points"))
    return n, c


def panel_title(ax, text, code=None):
    """Small bold name above a panel. Name what varies. code adds a gray code after it."""
    if code:
        return name_code(ax, 0, 1.045, text, code, va="bottom", fontsize=T_PANEL, bold=True, transform=ax.transAxes)
    return ax.text(0, 1.045, text, transform=ax.transAxes, ha="left", va="bottom", fontsize=T_PANEL,
                   fontweight="bold", color=INK)


def axis_labels(ax, x=None, y=None, span=None):
    """Axis names with the unit in gray parentheses: x=("Integration Time", "hours").

    Pass a bare string when there is no unit. `span` is the list of axes an x label
    is centered under, for panels. Labels are placed when the figure is saved.
    """
    ax._fs_labels = dict(x=x, y=y, span=span or [ax])


def footnote(fig, text):
    """One short gray line that the reader needs to read the plot. Use sparingly.
    On a plot it is placed under the axis label when the figure is saved; create the figure with footnote=True."""
    h = fig.get_figheight()
    left = min(a.get_position().x0 for a in fig.axes)
    left = left if left > 0.02 else 0.085
    t = fig.text(left, 0.40 / h, text, ha="left", va="bottom", fontsize=T_FOOT, color=FOOT)
    t.set_gid("footnote")
    return t


def halo(artist):
    """White edge so grid, lines and watermark break under a label."""
    artist.set_path_effects(_HALO)
    return artist


_RULER = None


def measure(text, size=T_LABEL, bold=False, linespacing=None):
    """Width and height of a text in inches, before you place it: for sizing boxes, margins and gaps.
    Call fs.use() first, so the text is measured in the house font."""
    global _RULER
    if _RULER is None:
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
        _RULER = Figure(figsize=(1, 1), dpi=200)
        FigureCanvasAgg(_RULER)
    kw = {} if linespacing is None else {"linespacing": linespacing}
    t = _RULER.text(0, 0, text, fontsize=size, fontweight="bold" if bold else "normal", **kw)
    bb = t.get_window_extent(_RULER.canvas.get_renderer())
    t.remove()
    return bb.width / _RULER.dpi, bb.height / _RULER.dpi


def _data_per_inch(ax):
    """Data units per inch along y. On a canvas() this is 1."""
    lo, hi = ax.get_ylim()
    return abs(hi - lo) / (ax.get_position().height * ax.figure.get_figheight())


_MULTILINE = [0]


def multiline(ax, x, y, lines, ha="left", va="center", size=T_LABEL, linespacing=1.3, transform=None):
    """A label of several lines whose lines differ in color or weight, such as a name with a gray
    qualifier on the line under it. lines: a list of str, (text, color) or (text, color, bold).
    The check reads the lines as one label. For lines that all look alike, use one text with \\n."""
    fig = ax.figure
    tr = transform or ax.transData
    _MULTILINE[0] += 1
    gid = f"multiline:{_MULTILINE[0]}"
    step = size * linespacing
    n = len(lines)
    first = {"center": (n - 1) / 2 * step, "top": -0.5 * step, "bottom": (n - 0.5) * step}[va]
    out = []
    for i, line in enumerate(lines):
        parts = (line,) if isinstance(line, str) else tuple(line)
        text, color, bold = (parts + (INK, False)[len(parts) - 1:])[:3]
        t = ax.text(x, y, text, ha=ha, va="center", fontsize=size, color=color, fontweight="bold" if bold else "normal",
                    transform=offset_copy(tr, fig=fig, y=first - i * step, units="points"))
        t.set_gid(gid)
        out.append(t)
    return out


# ---------------------------------------------------------------- marks

def label_ends(ax, items, x=None, gap=14.0, shift=0.0):
    """Name each line at its right end, in its color. Fans the labels out on leader
    lines when the ends are closer than `gap` points.

    items: list of (y_at_end, text, color) or (y_at_end, text, color, bold).
    shift: points to move a fanned stack up or down. Labels from reference_line calls made
    earlier on the same plot are fanned in with these, so call reference_line first.
    """
    fig = ax.figure
    fig.canvas.draw()
    x = ax.get_xlim()[1] if x is None else x
    items = [[*it, False][:4] + [T_LABEL] for it in items]
    for value, text, ann in getattr(ax, "_fs_refs", []):  # reference labels share this margin, so place them together
        ann.remove()
        items.append([value, text, MUTED, False, T_SMALL])
    ax._fs_refs = []
    items = sorted(items, key=lambda it: it[0])
    ypt = np.array([ax.transData.transform((x, it[0]))[1] * 72 / fig.dpi for it in items])
    tgt = ypt.copy()
    for _ in range(200):
        moved = False
        for i in range(len(tgt) - 1):
            short = gap - (tgt[i + 1] - tgt[i])
            if short > 0.01:
                tgt[i] -= short / 2; tgt[i + 1] += short / 2; moved = True
        if not moved:
            break
    fanned = bool(np.any(np.abs(tgt - ypt) > 0.5))
    if fanned:
        tgt = tgt + shift
    out = []
    for (y, text, color, bold, size), y0, y1 in zip(items, ypt, tgt):
        if fanned:
            ax.annotate("", xy=(x, y), xytext=(17, y1 - y0), textcoords="offset points", annotation_clip=False,
                        arrowprops=dict(arrowstyle="-", lw=0.7, color=color, shrinkA=0, shrinkB=1.5))
        out.append(ax.annotate(text, xy=(x, y), xytext=(20 if fanned else 6, y1 - y0), textcoords="offset points",
                               va="center", fontsize=size, color=color, fontweight="bold" if bold else "normal",
                               annotation_clip=False))
    return out


def reference_line(ax, value, text, vertical=False, goal=False):
    """A yardstick with its name and value: 'Requirement, 0.1 K'. A limit is dashed. Pass goal=True for a goal,
    which is dotted. The label sits at the right end of a horizontal line, or on top of a vertical one."""
    style = GOAL if goal else LIMIT
    if vertical:
        ax.axvline(value, **style)
        return ax.annotate(text, xy=(value, ax.get_ylim()[1]), xytext=(0, 4), textcoords="offset points", ha="center",
                           va="bottom", fontsize=T_SMALL, color=MUTED, annotation_clip=False)
    ax.axhline(value, **style)
    ann = ax.annotate(text, xy=(ax.get_xlim()[1], value), xytext=(6, 0), textcoords="offset points", va="center",
                      fontsize=T_SMALL, color=MUTED, annotation_clip=False)
    if text:
        ax._fs_refs = getattr(ax, "_fs_refs", []) + [(value, text, ann)]  # label_ends fans these in with its own
    return ann


def crossing(ax, x, y, text, side="right"):
    """A dot where a curve meets a reference line, with the number the reader wants.
    side='right' puts the label up and right; 'left' puts it down and left. Pick the free side."""
    ax.plot([x], [y], marker="o", ms=7.5, mfc=INK, mec="white", mew=1.5, zorder=6, ls="none")
    off, ha, va = ((7, 5), "left", "bottom") if side == "right" else ((-7, -6), "right", "top")
    return halo(ax.annotate(text, xy=(x, y), xytext=off, textcoords="offset points", ha=ha, va=va,
                            fontsize=T_TICK, color=INK, zorder=7))


def band(ax, t, lo, hi, color=ACCENT, along="x"):
    """Uncertainty as a translucent band under the line. along='y' for profiles against altitude."""
    fill = ax.fill_between if along == "x" else ax.fill_betweenx
    return fill(t, lo, hi, color=color, alpha=0.20, lw=0, zorder=2)


def label(ax, x, y, text, color=INK, bold=False, **kw):
    """A direct label inside the plot, with a halo. Place it by hand in free space."""
    kw = {"ha": "left", "va": "center", "fontsize": T_LABEL, **kw}
    return halo(ax.text(x, y, text, color=color, fontweight="bold" if bold else "normal", zorder=7, **kw))


def note(ax, text, xy, xytext, rad=0.28, relpos=(0.7, 1.0)):
    """Only when the user asks for the conclusion spelled out: a pale box that states it, with a
    curved arrow that has a white glow so it sits on top of the graphic."""
    box = dict(boxstyle="round,pad=0.45,rounding_size=0.25", fc=(1, 1, 1, 0.9), ec="#aab0b9", lw=0.9)
    n = ax.annotate(text, xy=xy, xytext=xytext, ha="center", va="center", fontsize=T_LABEL, color=INK,
                    linespacing=1.3, bbox=box, zorder=9,
                    arrowprops=dict(arrowstyle="-|>", lw=1.2, color=LINE, mutation_scale=10, shrinkA=4, shrinkB=3,
                                    connectionstyle=f"arc3,rad={rad}", relpos=relpos))
    n.arrow_patch.set_path_effects(_GLOW); n.arrow_patch.set_zorder(8)
    return n


def merit_arrow(ax, tail, tip, text="Figure of Merit", alpha=0.42, size=T_SMALL, coords="axes"):
    """Wide translucent green block arrow for a two-metric plot (such as an Ashby plot or
    trade-space scatter). Measures `text` in inches so the shaft always pads all four sides of the
    white label, extending the tail backward if `tail` to `tip` is too short. `coords="axes"`
    (default) takes axes-fraction coordinates; `coords="data"` takes data coordinates so you can
    align directly to a contour. Set axis limits before calling when `coords="data"`."""
    if coords == "data":
        inv = ax.transAxes.inverted()
        tail = tuple(inv.transform(ax.transData.transform(tail)))
        tip = tuple(inv.transform(ax.transData.transform(tip)))
    elif coords != "axes":
        raise ValueError("coords must be 'axes' or 'data'")
    fig = ax.figure
    pos = ax.get_position()
    pw_in = pos.width * fig.get_figwidth()
    ph_in = pos.height * fig.get_figheight()
    x0, y0 = tail[0] * pw_in, tail[1] * ph_in
    x1, y1 = tip[0] * pw_in, tip[1] * ph_in
    dx, dy = x1 - x0, y1 - y0
    length = float(np.hypot(dx, dy))
    if length <= 0:
        raise ValueError("merit_arrow tail and tip must be distinct points")
    ux, uy = dx / length, dy / length
    px, py = -uy, ux

    tw, th = measure(text, size=size, bold=False)
    pad_x, pad_y = 0.11, 0.06
    shaft_half = max(0.11, th / 2 + pad_y)
    head_half = shaft_half * 1.65
    head_len = max(0.24, head_half * 1.15)
    min_len = tw + 2 * pad_x + head_len
    if length < min_len:
        x0, y0 = x1 - ux * min_len, y1 - uy * min_len

    bx, by = x1 - ux * head_len, y1 - uy * head_len
    pts_in = [
        (x0 + px * shaft_half, y0 + py * shaft_half),
        (bx + px * shaft_half, by + py * shaft_half),
        (bx + px * head_half, by + py * head_half),
        (x1, y1),
        (bx - px * head_half, by - py * head_half),
        (bx - px * shaft_half, by - py * shaft_half),
        (x0 - px * shaft_half, y0 - py * shaft_half),
    ]
    pts_ax = [(x / pw_in, y / ph_in) for x, y in pts_in]
    green = GROUPS["green"][0]
    poly = Polygon(pts_ax, closed=True, transform=ax.transAxes, fc=green, ec="none", alpha=alpha, zorder=1.5)
    ax.add_patch(poly)

    sx = 0.50 * (x0 + bx) - px * 0.008
    sy = 0.50 * (y0 + by) - py * 0.008
    angle = float(np.degrees(np.arctan2(dy, dx)))
    if angle < -90.0 or angle > 90.0:
        angle += 180.0
    label_t = ax.text(sx / pw_in, sy / ph_in, text, transform=ax.transAxes, ha="center", va="center",
                      rotation=angle, rotation_mode="anchor", fontsize=size, fontweight="normal",
                      color="white", zorder=1.6)
    label_t.set_gid("merit_arrow")
    ax._fs_merit_arrows = getattr(ax, "_fs_merit_arrows", []) + [(text, pts_ax)]
    return poly, label_t


def domain(ax, xs, ys, color, pad=0.21, stiffness=0.004, alpha=0.16):
    """Ashby-style family domain around a cluster of points on a scatter or trade-space plot.
    Computes a Fourier-smoothed support function in physical inches so the envelope stays gently
    curved on both linear and log axes with no straight edges and no edge stroke. Set axis limits
    before calling. `color` may be a `GROUPS` key or any matplotlib color string."""
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    if xs.size == 0 or xs.size != ys.size:
        raise ValueError("domain requires non-empty xs and ys of equal length")
    col = GROUPS[color][0] if isinstance(color, str) and color in GROUPS else color

    fig = ax.figure
    dpi = fig.dpi
    pts_in = ax.transData.transform(np.column_stack([xs, ys])) / dpi
    center = 0.5 * (pts_in.min(axis=0) + pts_in.max(axis=0))
    rel = pts_in - center

    n = 256
    theta = np.linspace(0.0, 2.0 * np.pi, n, endpoint=False)
    cos_t, sin_t = np.cos(theta), np.sin(theta)
    h_raw = (rel[:, 0:1] * cos_t + rel[:, 1:2] * sin_t).max(axis=0) + pad

    coeffs = np.fft.rfft(h_raw)
    m = np.arange(len(coeffs), dtype=float)
    s = float(stiffness)
    for _ in range(18):
        weights = np.where(m <= 1, 1.0, 1.0 / (1.0 + s * (m ** 4)))
        coeffs_s = coeffs * weights
        h = np.fft.irfft(coeffs_s, n=n)
        deficit = float(np.max(h_raw - h))
        if deficit > 0:
            h = h + deficit
            coeffs_s[0] += deficit * n
        h_dd = np.fft.irfft(-(m ** 2) * coeffs_s, n=n)
        if np.min(h + h_dd) >= 0.015:
            break
        s *= 1.5

    h_d = np.fft.irfft(1j * m * coeffs_s, n=n)
    x_in = center[0] + h * cos_t - h_d * sin_t
    y_in = center[1] + h * sin_t + h_d * cos_t
    pts_ax = ax.transAxes.inverted().transform(np.column_stack([x_in, y_in]) * dpi)
    poly = Polygon(pts_ax, closed=True, transform=ax.transAxes,
                   fc=matplotlib.colors.to_rgba(col, alpha), ec="none", lw=0, zorder=1.2)
    ax.add_patch(poly)
    return poly


def region(ax, x, y1, y2, text="", xy=None, color=GRAY, alpha=0.09, ha="left", va="top", text_color=None, **kw):
    """Named shaded zone on a plot. Use the default GRAY for a physically impossible or excluded zone
    (a regime no option can enter), and RED for a reachable failure or hazard zone (such as buckling
    or thermal runaway). When `text` and `xy` are given, places a haloed label inside the zone.
    Returns `(poly, label_or_none)`."""
    col = GROUPS[color][0] if isinstance(color, str) and color in GROUPS else color
    poly = ax.fill_between(x, y1, y2, color=col, alpha=alpha, lw=0, zorder=0.8)
    lbl = None
    if text and xy is not None:
        tc = text_color or (RED if col == RED else MUTED)
        lbl = halo(ax.text(xy[0], xy[1], text, fontsize=T_FOOT, color=tc, ha=ha, va=va, zorder=6, **kw))
    return poly, lbl


def trade_marks(ax, items, merit=(1, 1), size=5.8):
    """Suitability-encoded scatter marks for an Ashby plot or trade-space scatter, sorted ascending
    along `merit` in axes-fraction space so higher-merit points draw on top. Each item is
    `(x, y, color)` or `(x, y, color, kind)` with `kind` in `("peer", "caveat", "ruled_out")`.
    `color` may be a `GROUPS` key, an `(edge, fill)` pair, or a single color string. Every mark
    gets a thin white edge or halo so overlapping points stay distinct. Set axis limits first."""
    inv = ax.transAxes.inverted()
    mx, my = merit

    def _order_key(item):
        ax_x, ax_y = inv.transform(ax.transData.transform((item[0], item[1])))
        return float(mx * ax_x + my * ax_y)

    def _resolve_colors(c):
        if isinstance(c, str) and c in GROUPS:
            return GROUPS[c]
        if isinstance(c, (tuple, list)) and len(c) == 2 and all(isinstance(v, str) for v in c):
            return c[0], c[1]
        return c, matplotlib.colors.to_rgba(c, 0.18)

    ordered = sorted(items, key=_order_key)
    x_halo = [pe.withStroke(linewidth=3.0, foreground="white"), pe.Normal()]
    ring_s = max(12.0, (size - 0.7) ** 2)
    halo_s = (size - 0.15) ** 2
    artists = []
    for idx, item in enumerate(ordered):
        x, y, col = item[0], item[1], item[2]
        kind = item[3] if len(item) > 3 else "peer"
        edge, fill = _resolve_colors(col)
        z = 4.5 + idx * 0.02
        if kind == "caveat":
            ax.scatter([x], [y], s=halo_s, facecolors="white", edgecolors="white", linewidths=1.0, zorder=z - 0.005)
            artists.append(ax.scatter([x], [y], s=ring_s, facecolors=fill, edgecolors=edge,
                                      linewidths=1.1, linestyles=(0, (1.0, 1.2)), zorder=z))
        elif kind == "ruled_out":
            line, = ax.plot([x], [y], marker="x", ms=size + 0.4, mec=edge, mew=1.7, ls="none", zorder=z)
            line.set_path_effects(x_halo)
            artists.append(line)
        elif kind == "peer":
            line, = ax.plot([x], [y], marker="o", ms=size, mfc=edge, mec="white", mew=0.85, ls="none", zorder=z)
            artists.append(line)
        else:
            raise ValueError(f"unknown mark kind {kind!r}; expected 'peer', 'caveat', or 'ruled_out'")
    return artists


# ---------------------------------------------------------------- diagrams and tables

def box(ax, cx, cy, w, h, name, byline="", color="blue", size=13):
    """A rounded box on a canvas(). color is a GROUPS key for peers, 'gray' for context,
    'accent' for the one box the diagram is about. Break the byline by hand.

    size is the name's type size in points. Give every box in a figure the same size, and pass a
    smaller one when a long chain of boxes will not fit at 13. The name and byline sit as one block
    in the middle of the box, with equal space above, between and below, so a one-line byline in
    a short box does not crowd its name. Returns the box, the name and the byline (or None)."""
    edge, fill = {"gray": (GRAY, "#f3f4f6"), "accent": (ACCENT, "#f8e6e0")}.get(color) or GROUPS[color]
    patch = ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.11",
                                        fc=fill, ec=edge, lw=2.2 if color == "accent" else 1.7))
    n = ax.text(cx, cy, name, ha="center", va="center", fontsize=size, fontweight="bold",
                color=INK if color == "gray" else edge)
    if not byline:
        return patch, n, None
    b = ax.text(cx, cy, byline, ha="center", va="center", fontsize=T_SMALL, color=MUTED, linespacing=1.35)
    per_inch = _data_per_inch(ax)
    hn = measure(name, size, bold=True)[1] * per_inch
    hb = measure(byline, T_SMALL, linespacing=1.35)[1] * per_inch
    gap = min(max((h - hn - hb) / 3, 0.06 * per_inch), 0.25 * per_inch)
    top = cy + (hn + gap + hb) / 2
    n.set_y(top - hn / 2)
    b.set_y(top - hn - gap - hb / 2)
    return patch, n, b


_SIDES = {"above": (0, 0.14, "center", "bottom"), "below": (0, -0.14, "center", "top"),
          "right": (0.08, 0, "left", "center"), "left": (-0.08, 0, "right", "center")}


def _noun(ax, x, y, text, side):
    """The noun on an arrow or a leg of one, set off from the line on the given side."""
    dx, dy, ha, va = _SIDES[side]
    k = _data_per_inch(ax)
    return ax.text(x + dx * k, y + dy * k, text, ha=ha, va=va, fontsize=T_SMALL, color=LINE)


def arrow(ax, p0, p1, text="", rad=0.0, side="above"):
    """An arrow with a one-line noun naming what is handed over. side is where the noun sits:
    'above' a level arrow, 'right' of an upright one, or 'below' or 'left' when that side is taken.
    Returns the arrow and the noun (or None)."""
    a = ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, lw=1.5, color=LINE,
                                     connectionstyle=f"arc3,rad={rad}"))
    t = _noun(ax, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, text, side) if text else None
    return a, t


def elbow(ax, points, text="", leg=0, side="above", head=True):
    """An arrow that turns square corners through points [(x0, y0), (x1, y1), ...], for a path that
    wraps to the next row of a diagram or runs into a fan. The noun sits at the middle of leg `leg`,
    counting from 0. head=False draws the line alone, as the trunk a fan's arrows branch from.
    Returns the line, the arrow head (or None) and the noun (or None)."""
    pts = np.asarray(points, dtype=float)
    end = len(pts) - 1 if head else len(pts)
    line = ax.plot(pts[:end, 0], pts[:end, 1], color=LINE, lw=1.5, solid_capstyle="projecting",
                   solid_joinstyle="miter")[0] if end > 1 else None
    tip = ax.add_patch(FancyArrowPatch(tuple(pts[-2]), tuple(pts[-1]), arrowstyle="-|>", mutation_scale=11, lw=1.5,
                                       color=LINE, shrinkA=0)) if head else None
    t = None
    if text:
        (x0, y0), (x1, y1) = pts[leg], pts[leg + 1]
        t = _noun(ax, (x0 + x1) / 2, (y0 + y1) / 2, text, side)
    return line, tip, t


def table(ax, headers, rows, formats, key=-1, top=2.8, left=0.6, rights=(4.15, 5.45, 6.7), row_h=0.42, bars=True):
    """A table drawn on a canvas() with two hairlines. Sort the rows by the key column first.

    headers: [("Receiver",), ("Noise Temperature", "K"), ("Cooler Power", "W"), ("Mass", "kg")]
    rows:    [("Cooled, 80 K", "C2" or None, [90, 28, 12.0]), ...]
    formats: ["{:.0f}", "{:,.0f}", "{:.1f}"], one per number column
    key:     index of the number column that matters; it gets weight and the accent bar.
    """
    fig = ax.figure
    key = key % len(rights)
    hy = top + 0.40
    ax.text(left, hy, headers[0][0], ha="left", va="center", fontsize=T_SMALL, color=MUTED)
    for xr, h in zip(rights, headers[1:]):
        if len(h) > 1 and h[1]:
            u = ax.text(xr, hy, f"({h[1]})", ha="right", va="center", fontsize=T_SMALL, color=UNIT)
            fig.canvas.draw()
            x0 = ax.transData.inverted().transform(u.get_window_extent().get_points())[0, 0]
            ax.text(x0 - 0.05, hy, h[0], ha="right", va="center", fontsize=T_SMALL, color=MUTED)
        else:
            ax.text(xr, hy, h[0], ha="right", va="center", fontsize=T_SMALL, color=MUTED)
    ax.plot([left - 0.1, rights[-1] + 0.1], [top + 0.21] * 2, color="#9aa0a8", lw=0.9)
    maxes = [max(r[2][j] for r in rows) for j in range(len(rights))]
    for i, (name, code, vals) in enumerate(rows):
        y = top - i * row_h
        t = ax.text(left, y, name, ha="left", va="center", fontsize=11.5, color=INK)
        if code:
            fig.canvas.draw()
            x1 = ax.transData.inverted().transform(t.get_window_extent().get_points())[1, 0]
            ax.text(x1 + 0.06, y, f"({code})", ha="left", va="center", fontsize=T_TICK, color=UNIT)
        for j, v in enumerate(vals):
            k = j == key
            if bars and maxes[j] > 0:
                ax.add_patch(Rectangle((rights[j] - 1.17, y - 0.11), 0.51 * v / maxes[j], 0.22, lw=0, zorder=1,
                                       fc=ACCENT_PALE if k else GRAY_PALE))
            ax.text(rights[j], y, formats[j].format(v), ha="right", va="center", zorder=3, fontsize=14 if k else 11.5,
                    color=INK if k else LINE, fontweight="bold" if k else "normal")
    yb = top - (len(rows) - 1) * row_h - 0.24
    ax.plot([left - 0.1, rights[-1] + 0.1], [yb] * 2, color="#9aa0a8", lw=0.9)
    return yb


# ---------------------------------------------------------------- status, checks, saving

WATERMARKS = ("PROVISIONAL", "NOTIONAL")


def stamp(fig, version, basis=None, watermark=None, date=None):
    """The footer every figure carries, and a watermark when you ask for one.

    version: the figure version. It prints at bottom right as "Figure V1.0" and goes up by 0.1 on every render shown.
    basis: where the numbers came from, as one tag in the middle of the footer: one value from fs.bases(), such as
        "MEASURED", "FORWARD MODEL" or "ILLUSTRATIVE". Pass it on every figure that shows numbers. Pass basis=False
        for a diagram, or when the project has a reason to leave the tag off.
    watermark: None for the project's real work. "PROVISIONAL" marks a what-if the user has not decided on, shown
        beside the plan. "NOTIONAL" marks a stand-in for a result that does not exist yet. It is chosen apart
        from the basis.
    The bottom-left corner is the project's own, set in deslopfig.toml: a name and date, a copyright line or a logo.
    """
    allowed = bases()
    if basis and allowed and basis not in allowed:
        raise ValueError(f"basis must be one of: {', '.join(allowed)}. Got {basis!r}. "
                         "Use one value alone, or pass basis=False to leave the tag off.")
    if watermark and watermark not in WATERMARKS:
        raise ValueError(f"watermark must be one of: {', '.join(WATERMARKS)}, or None. Got {watermark!r}.")
    fig._fs_basis = None if basis is None and allowed else (basis or False)  # None means nobody decided
    if not allowed:
        basis = None  # the project has turned the tag off
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    if watermark:
        wm = fig.text(0.5, 0.5, watermark, ha="center", va="center", rotation=22, fontsize=100, fontweight="bold",
                      color="#808080", alpha=0.20, zorder=20)
        wm.set_gid("watermark"); wm.set_in_layout(False)
        bb = wm.get_window_extent(r)
        W, H = fig.get_size_inches() * fig.dpi
        wm.set_fontsize(100 * min(0.80 * W / bb.width, 0.78 * H / bb.height))
    date = date or _dt.date.today().strftime("%Y%m%d")
    logo = SETTINGS.get("logo")
    if logo:
        img = plt.imread(str((Path(SETTINGS["_dir"]) / logo)))
        box = AnnotationBbox(OffsetImage(img, zoom=LOGO_HEIGHT * 72 / img.shape[0]), (0.02, 0.02),
                             xycoords="figure fraction", box_alignment=(0, 0), frameon=False, pad=0)
        box.set_gid("footer")
        fig.add_artist(box)
    else:
        author = SETTINGS.get("author", "")
        template = SETTINGS.get("footer", "{author} · {date}" if author else "{date}")
        foot = template.replace("{author}", author).replace("{date}", date).replace("{year}", date[:4]).strip(" ·")
        if foot:
            fig.text(0.02, 0.02, foot, ha="left", va="bottom", fontsize=T_FOOT, color=STAMP).set_gid("footer")
    fig.text(0.985, 0.02, f"Figure V{version}", ha="right", va="bottom", fontsize=T_FOOT, color=STAMP).set_gid("footer")
    if basis:
        fig.text(0.5, 0.02, basis, ha="center", va="bottom", fontsize=T_FOOT, color=STAMP).set_gid("footer")
    fig._fs_stamped = True


def _place_axis_labels(fig):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    px = fig.dpi / 72
    inv = fig.transFigure.inverted()
    for ax in fig.axes:
        spec = getattr(ax, "_fs_labels", None)
        if not spec or spec.get("placed"):
            continue
        spec["placed"] = True
        if spec["x"]:
            name, unit = (spec["x"], None) if isinstance(spec["x"], str) else spec["x"]
            boxes = [a.get_window_extent(r) for a in spec["span"]]
            cx = (min(b.x0 for b in boxes) + max(b.x1 for b in boxes)) / 2
            y_top = min(a.xaxis.get_tightbbox(r).y0 for a in spec["span"]) - 6 * px
            t1 = fig.text(0, 0, name, fontsize=T_AXIS, color=INK, ha="left", va="baseline")
            t1.set_gid("axislabel")
            w1 = t1.get_window_extent(r).width
            t2 = fig.text(0, 0, f"({unit})", fontsize=T_AXIS, color=UNIT, ha="left", va="baseline") if unit else None
            w2 = t2.get_window_extent(r).width if t2 else 0
            g = 4 * px if t2 else 0
            base = y_top - 0.74 * T_AXIS * px
            t1.set_position(inv.transform((cx - (w1 + g + w2) / 2, base)))
            if t2:
                t2.set_position(inv.transform((cx - (w1 + g + w2) / 2 + w1 + g, base)))
        if spec["y"]:
            name, unit = (spec["y"], None) if isinstance(spec["y"], str) else spec["y"]
            bb = ax.get_window_extent(r)
            cy = (bb.y0 + bb.y1) / 2
            x_base = ax.yaxis.get_tightbbox(r).x0 - 8 * px
            kw = dict(fontsize=T_AXIS, rotation=90, rotation_mode="anchor", ha="left", va="baseline")
            t1 = fig.text(0, 0, name, color=INK, **kw)
            h1 = t1.get_window_extent(r).height
            t2 = fig.text(0, 0, f"({unit})", color=UNIT, **kw) if unit else None
            h2 = t2.get_window_extent(r).height if t2 else 0
            g = 4 * px if t2 else 0
            y0 = cy - (h1 + g + h2) / 2
            if h1 + g + h2 > bb.height * 1.3:
                fig._fs_long = getattr(fig, "_fs_long", []) + [name]
            t1.set_position(inv.transform((x_base, y0)))
            if t2:
                t2.set_position(inv.transform((x_base, y0 + h1 + g)))


def _white_space(fig, r):
    """Blank bands at the page edges, and plots whose limits leave the data in a corner."""
    out, boxes = [], []
    for ax in fig.axes:
        if getattr(ax, "_fs_canvas", False):
            boxes += [a.get_window_extent(r) for a in (*ax.texts, *ax.patches, *ax.lines) if a.get_visible()]
        else:
            boxes.append(ax.get_tightbbox(r))
    boxes += [Text.get_window_extent(t, r) for t in fig.texts
              if t.get_text().strip() and t.get_gid() not in ("watermark", "footer")]
    boxes = [b for b in boxes if b is not None and b.width > 0 and b.height > 0]
    if boxes:
        W, H = fig.get_size_inches()
        d = fig.dpi
        left, right = min(b.x0 for b in boxes) / d, W - max(b.x1 for b in boxes) / d
        top = H - max(b.y1 for b in boxes) / d
        under = min(b.y0 for b in boxes) / d - (0.02 * H + T_FOOT / 72)  # content to the top of the footer
        for side, gap, limit in (("left", left, 0.6), ("right", right, 0.6), ("top", top, 0.45)):
            if gap > limit:
                out.append(f"{gap:.1f} in of blank page on the {side}: pass a smaller {side}= margin to fs.figure, "
                           "or make the page smaller")
        heads = [Text.get_window_extent(t, r) for t in fig.texts if t.get_gid() in ("title", "byline") and t.get_text().strip()]
        body = [b for ax in fig.axes for b in ([ax.get_tightbbox(r)] if not getattr(ax, "_fs_canvas", False) else
                [a.get_window_extent(r) for a in (*ax.texts, *ax.patches, *ax.lines) if a.get_visible()]) if b is not None]
        if heads and body:
            band = (min(b.y0 for b in heads) - max(b.y1 for b in body)) / d
            if band > 0.5:
                out.append(f"{band:.1f} in of blank page under the title: pass a smaller top= margin")
        if under > 0.35:
            out.append(f"{under:.1f} in of blank page between the content and the footer: make the page shorter")
    done = set()
    for ax in fig.axes:
        if getattr(ax, "_fs_canvas", False) or not ax.has_data():
            continue
        for which, axis, group in (("x", ax.xaxis, ax.get_shared_x_axes()), ("y", ax.yaxis, ax.get_shared_y_axes())):
            sibs = group.get_siblings(ax)
            key = (which, min(id(a) for a in sibs))
            if key in done:
                continue
            done.add(key)
            lo = min(getattr(a.dataLim, f"interval{which}")[0] for a in sibs if a.has_data())
            hi = max(getattr(a.dataLim, f"interval{which}")[1] for a in sibs if a.has_data())
            if axis.get_scale() == "log" and lo <= 0:
                lo = min(getattr(a.dataLim, f"minpos{which}") for a in sibs if a.has_data())
            tr = axis.get_transform()
            v0, v1 = sorted(tr.transform(np.array(axis.get_view_interval(), dtype=float)))
            d0, d1 = sorted(tr.transform(np.array([lo, hi], dtype=float)))
            if not np.all(np.isfinite([v0, v1, d0, d1])) or v1 <= v0:
                continue
            f0, f1 = (d0 - v0) / (v1 - v0), (d1 - v0) / (v1 - v0)
            for a in sibs:  # labels inside the plot fill it as much as data does
                f0, f1 = _text_reach(a, r, which, f0, f1)
            names = ("left of", "right of") if which == "x" else ("below", "above")
            for name, frac in zip(names, (f0, 1 - f1)):
                if frac > 0.25:
                    out.append(f"{frac:.0%} of the plot is empty {name} the data and its labels: "
                               f"tighten the {which} limits")
    return out


def _text_reach(ax, r, which, f0, f1):
    """Widen the span [f0, f1], as fractions of the plot along x or y, to take in every label that
    sits inside the plot. Labels outside it, such as end labels and panel titles, do not count."""
    box = ax.get_window_extent(r)
    for t in ax.texts:
        if not t.get_visible() or not t.get_text().strip():
            continue
        bb = Text.get_window_extent(t, r)
        if bb.x1 <= box.x0 or bb.x0 >= box.x1 or bb.y1 <= box.y0 or bb.y0 >= box.y1:
            continue
        lo, hi, size = (bb.x0 - box.x0, bb.x1 - box.x0, box.width) if which == "x" else \
                       (bb.y0 - box.y0, bb.y1 - box.y0, box.height)
        f0, f1 = min(f0, max(lo / size, 0.0)), max(f1, min(hi / size, 1.0))
    return f0, f1


def _place_footnote(fig):
    """Put the footnote a fixed gap under the lowest tick or axis label, clear of both."""
    notes = [t for t in fig.texts if t.get_gid() == "footnote"]
    plots = [ax for ax in fig.axes if not getattr(ax, "_fs_canvas", False)]
    if not notes or not plots:
        return
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    low = min([ax.get_tightbbox(r).y0 for ax in plots] +
              [Text.get_window_extent(t, r).y0 for t in fig.texts if t.get_gid() == "axislabel"])
    y = fig.transFigure.inverted().transform((0, low - 0.17 * fig.dpi))[1]
    for t in notes:
        t.set_va("top"); t.set_y(y)


_FONT_GLYPHS = None
_MATH_SPAN = re.compile(r"(?<!\\)\$[^$]+\$")
_UNICODE_SCRIPT = re.compile(r"[\u00B2\u00B3\u00B9\u2070-\u209F]")
_FLAT_CARET = re.compile(r"\^[+-]?\d+")
_FLAT_UNIT = re.compile(
    r"(?<![A-Za-z0-9_])("
    r"(?:in|ft|yd|mi|mm|cm|km|um|µm|μm|nm|m)[23]"
    r"|(?<=/)(?:s|hr|min)[23]"
    r"|(?:in|ft|yd|mi|mm|cm|km|um|µm|μm|nm|m|s|sr|hr|min|K)-[123]"
    r")(?![A-Za-z0-9_])"
)
_FLAT_FORMULA = re.compile(r"\b(?:CO2|H2O2?|N2O4?|NO2|O[234]|SO2|CH4|NH3|LH2|SF6|LiFePO4)\b")


def _font_glyphs():
    """Code points present in the bundled IBM Plex Sans font."""
    global _FONT_GLYPHS
    if _FONT_GLYPHS is None:
        path = Path(__file__).parent / "fonts" / "IBMPlexSans-Regular.ttf"
        _FONT_GLYPHS = set(FT2Font(str(path)).get_charmap().keys()) if path.exists() else set()
    return _FONT_GLYPHS


def _check_typography(s):
    """Flag Unicode scripts, missing font glyphs, and flat-text units or chemical formulas (W11)."""
    plain = _MATH_SPAN.sub(" ", s)
    out = []
    if (m := _UNICODE_SCRIPT.search(plain)):
        out.append(f"Unicode superscript/subscript {m.group(0)!r} in {s!r}: use math text ($...$) so every script "
                   "renders in IBM Plex Sans")
    glyphs = _font_glyphs()
    if glyphs:
        missing = sorted({ch for ch in plain if not ch.isspace() and ord(ch) not in glyphs
                          and not _UNICODE_SCRIPT.match(ch)})
        if missing:
            out.append(f"font lacks glyph(s) {', '.join(repr(c) for c in missing)} in {s!r}")
    if (m := _FLAT_CARET.search(plain)):
        out.append(f"raw caret exponent {m.group(0)!r} in {s!r}: wrap exponents in math text, such as r\"in$^3$\"")
    if (m := _FLAT_UNIT.search(plain)):
        out.append(f"flat-text unit {m.group(1)!r} in {s!r}: use math text for exponents, such as r\"in$^3$\" or r\"m/s$^2$\"")
    if (m := _FLAT_FORMULA.search(plain)):
        out.append(f"flat-text formula {m.group(0)!r} in {s!r}: use math text for subscripts, such as r\"CO$_2$\"")
    return out


def check(fig, tall=False):
    """Mechanical checks. Returns a list of problems; empty means none were found.
    Finds text off the page, text on text, a title or byline that does not fit one line,
    flat-text units or formulas, Unicode scripts, missing font glyphs,
    blank bands at the page edges, and limits that leave the data in a corner.
    It cannot see a label lying across a curve. Open the PNG and look."""
    _place_axis_labels(fig)
    _place_footnote(fig)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches() * fig.dpi
    problems, seen = [], []
    undrawn = set()  # tick labels matplotlib keeps for ticks outside the axis limits
    for ax in fig.axes:
        for axis in (ax.xaxis, ax.yaxis):
            lo, hi = sorted(axis.get_view_interval())
            pad = 1e-9 * max(abs(lo), abs(hi), 1e-300)
            for tick in axis.get_major_ticks() + axis.get_minor_ticks():
                if not (lo - pad <= tick.get_loc() <= hi + pad):
                    undrawn.update((id(tick.label1), id(tick.label2)))
    for t in fig.findobj(Text):
        s = t.get_text().strip()
        if not s or not t.get_visible() or t.get_gid() == "watermark" or id(t) in undrawn:
            continue
        bb = Text.get_window_extent(t, r)  # the words only, without an annotation's arrow
        if bb.width < 1 or bb.height < 1:
            continue
        if bb.x0 < -1 or bb.y0 < -1 or bb.x1 > W + 1 or bb.y1 > H + 1:
            problems.append(f"runs off the page: {s!r}")
        if t.get_gid() in ("title", "byline") and (bb.width > 0.90 * W or "\n" in s):
            problems.append(f"{t.get_gid()} does not fit on one line: {s!r}")
        if t.get_gid() != "footer":
            problems += _check_typography(s)
        seen.append((s, bb, t.get_fontsize(), t.get_gid()))
    for i, (s1, b1, f1, g1) in enumerate(seen):
        for s2, b2, f2, g2 in seen[i + 1:]:
            if g1 and g1 == g2 and g1.startswith("multiline:"):
                continue  # lines of one label, from fs.multiline
            ox = min(b1.x1, b2.x1) - max(b1.x0, b2.x0)
            oy = min(b1.y1, b2.y1) - max(b1.y0, b2.y0)
            if ox > 1.5 and oy > 1.5:
                problems.append(f"text overlaps: {s1!r} and {s2!r}")
            elif oy > 0.5 * min(b1.height, b2.height) and -0.22 * min(f1, f2) * fig.dpi / 72 < ox <= 1.5:
                problems.append(f"text nearly touches: {s1!r} and {s2!r}")
            elif ox > 0.5 * min(b1.width, b2.width) and -0.2 * min(f1, f2) * fig.dpi / 72 < oy <= 1.5:
                problems.append(f"text nearly touches, one above the other: {s1!r} and {s2!r}")
    words = {t.get_gid(): t.get_text().split() for t in fig.texts if t.get_gid() in ("title", "byline") and t.get_text().strip()}
    if len(words) == 2 and words["title"][0].lower() == words["byline"][0].lower():
        problems.append(f"title and byline open on the same word: {words['title'][0]!r}")
    problems += _white_space(fig, r)
    for name in getattr(fig, "_fs_long", []):
        problems.append(f"axis name is longer than its plot: {name!r}. Shorten the name")
    for ax in fig.axes:
        for text, pts_ax in getattr(ax, "_fs_merit_arrows", []):
            if any(x < -0.01 or x > 1.01 or y < -0.01 or y > 1.01 for x, y in pts_ax):
                problems.append(f"merit_arrow {text!r} extends outside the plot axes: move tail and tip inward")
    w_in, h_in = fig.get_size_inches()
    if h_in > w_in and not tall:
        problems.append(f"the page is taller than it is wide ({w_in:.1f} x {h_in:.1f} in): make each plot shorter, or set "
                        "plots side by side. A plot of a few lines reads well at 1.5 in tall. For a figure that needs "
                        "many rows, pass tall=True to fs.save")
    if not getattr(fig, "_fs_stamped", False):
        problems.append("no stamp: call fs.stamp(fig, version=...) before saving")
    elif getattr(fig, "_fs_basis", False) is None:
        problems.append("no basis tag: pass basis= to fs.stamp to say where the numbers came from, such as "
                        "\"MEASURED\" or \"FORWARD MODEL\". Pass basis=False for a diagram, or when you have a reason to leave it off")
    return problems


def save(fig, path, tall=False):
    """Write path.png (200 dpi) and path.svg (selectable text). Refuses an unstamped figure.
    Prints and returns what check() found."""
    if not getattr(fig, "_fs_stamped", False):
        raise ValueError("Every figure carries a footer and a version. Call fs.stamp(fig, version=...) first.")
    problems = check(fig, tall=tall)
    path = Path(path).with_suffix("")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=200)
    fig.savefig(path.with_suffix(".svg"))
    for p in problems:
        print(f"deslopfig check: {p}")
    return problems
