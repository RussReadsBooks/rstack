"""Draw the README hero image, the GitHub social preview, the plugin icon, and one labeled image for each
before-and-after pair in the gallery. The hero and preview use figure 9, which shows real retrieval results.

Run from the repo root:
    uv run --with matplotlib --with pillow python assets/make-images.py
"""

import sys
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "deslop-figures"))
import deslopfig as fs  # noqa: E402

BEFORE = ROOT / "gallery" / "before" / "09-six-channel-concepts.png"
AFTER = ROOT / "skills" / "deslop-figures" / "examples" / "09-six-channel-concepts" / "figure.png"
OUT = Path(__file__).resolve().parent

fs.use()
before, after = mpimg.imread(BEFORE), mpimg.imread(AFTER)


def save(fig, path, dpi):
    """Save as a 256-color PNG. The figures are flat colors on white, so this looks the same at a third of the size."""
    from io import BytesIO
    from PIL import Image
    buf = BytesIO()
    fig.savefig(buf, dpi=dpi, facecolor=fig.get_facecolor())
    Image.open(buf).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


def show(fig, img, left, bottom, width, height):
    """Put an image on the figure in figure fractions, with a hairline around it so its white page reads as a card."""
    ax = fig.add_axes([left, bottom, width, height])
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    fig.patches.append(plt.Rectangle((left, bottom), width, height, transform=fig.transFigure,
                                     fill=False, edgecolor=fs.GRID, lw=1.0))


def pair(fig, top, bottom, label_size, gap_in=0.35, same="width", imgs=None):
    """The before and after side by side, each with a caption above, as large as the space allows.

    same="width" gives both images one width, with their tops and captions in line.
    same="height" gives both one height, so the wide one takes more of the page."""
    imgs = imgs or (before, after)
    fw, fh = fig.get_size_inches()
    room_w, room_h = fw - gap_in - 0.4, (top - bottom) * fh
    aspects = [img.shape[0] / img.shape[1] for img in imgs]  # height over width
    if same == "width":
        w = min(room_w / 2, room_h / max(aspects))
        sizes = [(w, w * a) for a in aspects]
    else:
        h = min(room_h, room_w / sum(1 / a for a in aspects))
        sizes = [(h / a, h) for a in aspects]
    x = (fw - sum(w for w, _ in sizes) - gap_in) / 2
    for (w, h), img, text, color in zip(sizes, imgs, ("Before", "After, with deslop-figures"),
                                        (fs.BEFORE, fs.AFTER)):
        y = top * fh - h
        show(fig, img, x / fw, y / fh, w / fw, h / fh)
        fig.text(x / fw, (y + h + 0.1) / fh, text, ha="left", va="bottom", fontsize=label_size,
                 fontweight="bold", color=color)
        x += w + gap_in


# README hero: the pair alone, 1800 px wide. The height follows from the taller figure.
W, GAP, CAPTION, PAD = 12.0, 0.35, 0.55, 0.15
w_in = (W - GAP - 0.4) / 2
H = CAPTION + w_in * max(img.shape[0] / img.shape[1] for img in (before, after)) + PAD
fig = plt.figure(figsize=(W, H), dpi=200)
fig.patch.set_facecolor("white")
pair(fig, top=1 - CAPTION / H, bottom=PAD / H, label_size=15, gap_in=GAP)
save(fig, OUT / "hero.png", dpi=150)
plt.close(fig)

# GitHub social preview: 1280 x 640, name and tagline over the pair.
fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
fig.patch.set_facecolor("white")
fig.text(0.5, 0.905, "rstack", ha="center", va="center", fontsize=54, fontweight="bold", color=fs.INK)
fig.text(0.5, 0.80, "Agent skills for clean writing, clear figures, and questions you answer in one reply",
         ha="center", va="center", fontsize=21, color=fs.MUTED)
pair(fig, top=0.65, bottom=0.03, label_size=16, same="height")
fig.savefig(OUT / "social-preview.png", dpi=100, facecolor="white")
plt.close(fig)

# Plugin icon: 1024 px square, for the plugin directory listing.
fig = plt.figure(figsize=(10.24, 10.24), dpi=100)
fig.patch.set_facecolor(fs.INK)
fig.text(0.425, 0.53, "r", ha="center", va="center", fontsize=620, fontweight="bold", color="white")
fig.patches.append(plt.Rectangle((0.585, 0.297), 0.1, 0.1, transform=fig.transFigure, color=fs.ACCENT))
fig.savefig(ROOT / ".claude-plugin" / "icon.png", dpi=100, facecolor=fs.INK)
plt.close(fig)

# Gallery: one image per before-and-after pair, both figures at one height, 1800 px wide.
PAIRS = ROOT / "gallery" / "pairs"
PAIRS.mkdir(exist_ok=True)
for path in sorted((ROOT / "gallery" / "before").glob("*.png")):
    b = mpimg.imread(path)
    a = mpimg.imread(ROOT / "skills" / "deslop-figures" / "examples" / path.stem / "figure.png")
    ab, aa = (img.shape[0] / img.shape[1] for img in (b, a))  # height over width
    # Whichever layout gives the after more room: one width when the after is the taller shape, else one height.
    same = "width" if aa > ab else "height"
    if same == "width":
        H = CAPTION + (W - GAP - 0.4) / 2 * max(ab, aa) + PAD
    else:
        H = CAPTION + (W - GAP - 0.4) / (1 / ab + 1 / aa) + PAD
    fig = plt.figure(figsize=(W, H), dpi=200)
    fig.patch.set_facecolor("white")
    pair(fig, top=1 - CAPTION / H, bottom=PAD / H, label_size=15, gap_in=GAP, same=same, imgs=(b, a))
    save(fig, PAIRS / path.name, dpi=150)
    plt.close(fig)
print("wrote hero, social preview, icon, and", len(list(PAIRS.glob("*.png"))), "gallery pairs")
