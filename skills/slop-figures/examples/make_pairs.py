"""Build all eleven clean-to-slop comparison pairs: ordinary respectable deslop-figures on the left,
sloppified anti-Tufte chaos on the right.

    uv run --with matplotlib --with pillow python skills/slop-figures/examples/make_pairs.py
"""
import sys
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESLOP_EX = ROOT / "skills" / "deslop-figures" / "examples"
sys.path.insert(0, str(ROOT / "skills" / "deslop-figures"))
import deslopfig as fs  # noqa: E402

PAIRS = HERE / "pairs"
PAIRS.mkdir(exist_ok=True)
MARK = mpimg.imread(ROOT / "assets" / "logo" / "rstack-mark.png")
BRAND_BLUE = "#2970FF"
URL = "github.com/RussReadsBooks/rstack"


def _save_256(fig, path, dpi=150):
    buf = BytesIO()
    fig.savefig(buf, dpi=dpi, facecolor="white")
    Image.open(buf).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


def _save_honest(fig, path, name):
    problems = fs.check(fig)
    if problems:
        print(f"honest {name} deslopfig check:", problems)
    else:
        print(f"honest {name}: clean")
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def _number(ax, x, y, text, color=None, bold=False):
    return fs.halo(
        ax.annotate(
            text, xy=(x, y), xytext=(8, 0), textcoords="offset points", ha="left", va="center",
            fontsize=fs.T_SMALL, color=color or fs.INK, fontweight="bold" if bold else "normal", zorder=6,
        )
    )


def _honest_01_snowman(path):
    fs.use()
    fig, ax = fs.figure(height=4.3, left=0.85, right=0.50, byline=True)
    years = np.array([2022, 2023, 2024, 2025])
    sales = np.array([10, 20, 30, 40])
    ax.plot(years, sales, **fs.PRINCIPAL, marker="o", markersize=6)
    ax.set_xlim(2021.7, 2025.4)
    ax.set_ylim(0, 46)
    fs.count_axis(ax, "x")
    for yr, val in zip(years, sales):
        fs.label(ax, yr, val + 2.6, f"{val}M", color=fs.ACCENT, bold=(yr == 2025), ha="center")
    fs.axis_labels(ax, x="Year", y=("Annual Sales", "million units"))
    fs.title(fig, "Annual Sales by Year")
    fs.byline(fig, "Steady linear growth of 10 million units each year")
    fs.stamp(fig, version="1.0", basis="ILLUSTRATIVE", date="20261206")
    _save_honest(fig, path, "01-snowman")


def _honest_02_budget(path):
    fs.use()
    items = [
        ("Core engineering", 31),
        ("AI synergy", 24),
        ("Consultants", 10),
        ("Snacks", 9),
        ("Offsites", 8),
        ("Cloud misc", 7),
        ("Swag", 6),
        ("Other", 5),
    ]
    names = [name for name, _ in items]
    vals = [v for _, v in items]
    fig, ax = fs.figure(height=4.35, left=1.55, right=0.45, top=0.90, bottom=0.80, byline=True)
    ax.set_xlim(0, 38)
    y = fs.row_axis(ax, names, bold=[0])
    fs.row_guides(ax, y, vals, bold=[0])
    ax.plot(vals[:1], y[:1], "o", ls="none", ms=8.5, mfc=fs.ACCENT, mec="white", mew=1.2, zorder=5)
    ax.plot(vals[1:], y[1:], "o", ls="none", ms=6.8, mfc=fs.GRAY, mec="white", mew=0.9, zorder=4)
    for i, (v, yy) in enumerate(zip(vals, y)):
        _number(ax, v, yy, f"{v}%", color=fs.ACCENT if i == 0 else fs.INK, bold=(i == 0))
    fs.axis_labels(ax, x=("Budget Share", "%"))
    fs.title(fig, "FY26 Budget Share by Category")
    fs.byline(fig, "Sorted largest to smallest; all eight categories sum to 100%")
    fs.stamp(fig, version="1.0", basis="ILLUSTRATIVE", date="20261206")
    _save_honest(fig, path, "02-budget")


def make_pair(left_img, right_img, out_path, left_label="Before, with deslop-figures", right_label="After, with slop-figures"):
    fs.use()
    W, GAP, CAPTION, PAD, BRAND = 12.0, 0.35, 0.55, 0.30, 0.64
    aspects = [img.shape[0] / img.shape[1] for img in (left_img, right_img)]
    room = W - GAP - 0.4
    card_w = room / 2
    card_h = card_w * max(aspects)
    H = CAPTION + card_h + PAD + BRAND

    fig = plt.figure(figsize=(W, H), dpi=200)
    fig.patch.set_facecolor("white")

    x = 0.2
    bottom_in = PAD + BRAND
    for img, text, color in zip(
        (left_img, right_img),
        (left_label, right_label),
        (fs.AFTER, fs.BEFORE),
    ):
        a = img.shape[0] / img.shape[1]
        iw, ih = card_w, card_w * a
        iy = bottom_in + (card_h - ih) / 2
        ax = fig.add_axes([x / W, iy / H, iw / W, ih / H])
        ax.imshow(img, interpolation="lanczos")
        ax.axis("off")
        fig.patches.append(
            plt.Rectangle((x / W, bottom_in / H), card_w / W, card_h / H,
                          transform=fig.transFigure, fill=False, edgecolor=fs.GRID, lw=1.0)
        )
        fig.text(x / W, (bottom_in + card_h + 0.1) / H, text, ha="left", va="bottom",
                 fontsize=15, fontweight="bold", color=color)
        x += card_w + GAP

    side, mid, mark_h = 0.2, BRAND / 2, 0.40
    mark_w = mark_h * MARK.shape[1] / MARK.shape[0]
    fig.add_artist(plt.Line2D([side / W, 1 - side / W], [BRAND / H] * 2, color=fs.GRID, lw=1.0))
    ax_m = fig.add_axes([side / W, (mid - mark_h / 2) / H, mark_w / W, mark_h / H])
    ax_m.imshow(MARK, interpolation="lanczos")
    ax_m.axis("off")
    tx = side + mark_w + 0.12
    fig.text(tx / W, mid / H, "rstack", ha="left", va="center", fontsize=17, fontweight="bold", color=BRAND_BLUE)
    tx += fs.measure("rstack", size=17, bold=True)[0] + 0.16
    fig.text(tx / W, mid / H, "slop-figures: the exact opposite of Edward Tufte",
             ha="left", va="center", fontsize=13, color=fs.MUTED)
    fig.text(1 - side / W, mid / H, URL, ha="right", va="center", fontsize=13, color=fs.INK)

    _save_256(fig, out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    # Pairs 01 and 02 generate their honest left panel with deslopfig and keep before.png for trailers
    for filename, fn, slop_dir in (
        ("01-snowman-pair.png", _honest_01_snowman, "01-snowman-growth"),
        ("02-budget-3d-pie-pair.png", _honest_02_budget, "02-budget-3d-pie"),
    ):
        before_path = HERE / slop_dir / "before.png"
        fn(before_path)
        make_pair(mpimg.imread(before_path), mpimg.imread(HERE / slop_dir / "figure.png"), PAIRS / filename)

    # Pairs 03 through 11 pair existing real deslop-figures examples with their sloppified versions
    real_pairs = [
        ("03-sky-spectrum-pair.png", "01-sky-spectrum", "03-sky-spectrum-slop"),
        ("04-absorbers-by-gas-pair.png", "03-absorbers-by-gas", "04-absorbers-by-gas-slop"),
        ("05-shadow-height-pair.png", "04-shadow-height", "05-shadow-height-slop"),
        ("06-receiver-noise-pair.png", "06-receiver-noise", "06-receiver-noise-slop"),
        ("07-model-measurement-pair.png", "08-model-against-measurement", "07-model-measurement-slop"),
        ("08-noise-budget-bars-pair.png", "10-noise-sources", "08-noise-budget-bars-slop"),
        ("09-verdict-grid-pair.png", "12-verdict-grid", "09-verdict-grid-slop"),
        ("10-data-diagram-pair.png", "14-data-product-diagram", "10-data-diagram-slop"),
        ("11-propellant-trade-space-pair.png", "15-propellant-trade-space", "11-propellant-trade-space-slop"),
    ]
    for filename, clean_dir, slop_dir in real_pairs:
        make_pair(
            mpimg.imread(DESLOP_EX / clean_dir / "figure.png"),
            mpimg.imread(HERE / slop_dir / "figure.png"),
            PAIRS / filename,
        )
    print("wrote", len(list(PAIRS.glob("*.png"))), "clean-to-slop pairs")
