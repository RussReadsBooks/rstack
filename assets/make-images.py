"""Draw the README hero image and the GitHub social preview from the gallery's figure 6.

Run from the repo root:
    uv run --with matplotlib python assets/make-images.py
"""

import sys
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "deslop-figures"))
import deslopfig as fs  # noqa: E402

BEFORE = ROOT / "gallery" / "before" / "06-receiver-noise.png"
AFTER = ROOT / "skills" / "deslop-figures" / "examples" / "06-receiver-noise" / "figure.png"
OUT = Path(__file__).resolve().parent

fs.use()
before, after = mpimg.imread(BEFORE), mpimg.imread(AFTER)


def show(fig, img, left, bottom, width, height):
    """Put an image on the figure in figure fractions, with a hairline around it so its white page reads as a card."""
    ax = fig.add_axes([left, bottom, width, height])
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    fig.patches.append(plt.Rectangle((left, bottom), width, height, transform=fig.transFigure,
                                     fill=False, edgecolor=fs.GRID, lw=1.0))


def pair(fig, top, bottom, label_size, gap_in=0.35):
    """The before and after side by side, tops aligned, each with a caption above, as large as the space allows."""
    fw, fh = fig.get_size_inches()
    room = (top - bottom) * fh  # inches of height for the taller image
    tallest = max(before.shape[0] / before.shape[1], after.shape[0] / after.shape[1])
    w_in = min(room / tallest, (fw - gap_in - 0.4) / 2)
    left = (fw - 2 * w_in - gap_in) / 2
    for i, (img, text, color) in enumerate(((before, "Before", fs.BEFORE),
                                            (after, "After, with deslop-figures", fs.AFTER))):
        x = (left + i * (w_in + gap_in)) / fw
        h = w_in * img.shape[0] / img.shape[1] / fh
        show(fig, img, x, top - h, w_in / fw, h)
        fig.text(x, top + 0.1 / fh, text, ha="left", va="bottom", fontsize=label_size,
                 fontweight="bold", color=color)


# README hero: the pair alone, 2400 px wide. The height follows from the taller figure.
W, GAP, CAPTION, PAD = 12.0, 0.35, 0.55, 0.15
w_in = (W - GAP - 0.4) / 2
H = CAPTION + w_in * after.shape[0] / after.shape[1] + PAD
fig = plt.figure(figsize=(W, H), dpi=200)
fig.patch.set_facecolor("white")
pair(fig, top=1 - CAPTION / H, bottom=PAD / H, label_size=15, gap_in=GAP)
fig.savefig(OUT / "hero.png", dpi=200, facecolor="white")
plt.close(fig)

# GitHub social preview: 1280 x 640, name and tagline over the pair.
fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
fig.patch.set_facecolor("white")
fig.text(0.5, 0.905, "rstack", ha="center", va="center", fontsize=54, fontweight="bold", color=fs.INK)
fig.text(0.5, 0.80, "Agent skills for clean writing, clear figures, and questions you answer in one reply",
         ha="center", va="center", fontsize=21, color=fs.MUTED)
pair(fig, top=0.65, bottom=0.03, label_size=16)
fig.savefig(OUT / "social-preview.png", dpi=100, facecolor="white")
plt.close(fig)
print("wrote", OUT / "hero.png", "and", OUT / "social-preview.png")

# Plugin icon: 1024 px square, for the plugin directory listing.
fig = plt.figure(figsize=(10.24, 10.24), dpi=100)
fig.patch.set_facecolor(fs.INK)
fig.text(0.425, 0.53, "r", ha="center", va="center", fontsize=620, fontweight="bold", color="white")
fig.patches.append(plt.Rectangle((0.585, 0.297), 0.1, 0.1, transform=fig.transFigure, color=fs.ACCENT))
fig.savefig(ROOT / ".claude-plugin" / "icon.png", dpi=100, facecolor=fs.INK)
plt.close(fig)
