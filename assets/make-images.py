"""Draw the README hero image, the GitHub social preview, and one labeled image for each before-and-after pair in the
gallery, branded with the rstack logo in assets/logo/. Both the hero and the social preview use figure 15 (propellant
trade space), framed in two equal cards.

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

BEFORE = ROOT / "gallery" / "before" / "15-propellant-trade-space.png"
AFTER = ROOT / "skills" / "deslop-figures" / "examples" / "15-propellant-trade-space" / "figure.png"
OUT = Path(__file__).resolve().parent
MARK = mpimg.imread(OUT / "logo" / "rstack-mark.png")
LOGO = mpimg.imread(OUT / "logo" / "rstack-logo.png")
BRAND_BLUE = "#2970FF"
URL = "github.com/RussReadsBooks/rstack"

fs.use()
before, after = mpimg.imread(BEFORE), mpimg.imread(AFTER)


def save(fig, path, dpi):
    """Save as a 256-color PNG. The figures are flat colors on white, so this looks the same at a third of the size."""
    from io import BytesIO
    from PIL import Image
    buf = BytesIO()
    fig.savefig(buf, dpi=dpi, facecolor=fig.get_facecolor())
    Image.open(buf).convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)


def show(fig, img, left, bottom, width, height, border=True):
    """Put an image on the figure in figure fractions, optionally framed with a hairline."""
    ax = fig.add_axes([left, bottom, width, height])
    ax.imshow(img, interpolation="lanczos")
    ax.axis("off")
    if border:
        fig.patches.append(plt.Rectangle((left, bottom), width, height, transform=fig.transFigure,
                                         fill=False, edgecolor=fs.GRID, lw=1.0))


def equal_cards(fig, top_in, bottom_in, label_size, gap_in=0.35, margin_in=0.2, imgs=None):
    """Put before and after in two identical framed cards, centering the shorter image vertically with no cropping."""
    imgs = imgs or (before, after)
    fw, fh = fig.get_size_inches()
    tallest = max(img.shape[0] / img.shape[1] for img in imgs)
    card_w = min((fw - gap_in - 2 * margin_in) / 2, (top_in - bottom_in) / tallest)
    card_h = card_w * tallest
    x = (fw - 2 * card_w - gap_in) / 2
    for img, text, color in zip(imgs, ("Before", "After, with deslop-figures"), (fs.BEFORE, fs.AFTER)):
        a = img.shape[0] / img.shape[1]
        iw, ih = card_w, card_w * a
        iy = bottom_in + (card_h - ih) / 2
        show(fig, img, x / fw, iy / fh, iw / fw, ih / fh, border=False)
        fig.patches.append(plt.Rectangle((x / fw, bottom_in / fh), card_w / fw, card_h / fh, transform=fig.transFigure,
                                         fill=False, edgecolor=fs.GRID, lw=1.0))
        fig.text(x / fw, (bottom_in + card_h + 0.1) / fh, text, ha="left", va="bottom", fontsize=label_size,
                 fontweight="bold", color=color)
        x += card_w + gap_in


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


W, GAP, CAPTION, PAD, BRAND = 12.0, 0.35, 0.55, 0.3, 0.64  # inches


def brand(fig):
    """The strip along the bottom: a hairline, the rstack mark and name on the left, the address on the right."""
    fw, fh = fig.get_size_inches()
    side, mid, mark_h = 0.2, BRAND / 2, 0.40
    mark_w = mark_h * MARK.shape[1] / MARK.shape[0]
    fig.add_artist(plt.Line2D([side / fw, 1 - side / fw], [BRAND / fh] * 2, color=fs.GRID, lw=1.0))
    show(fig, MARK, side / fw, (mid - mark_h / 2) / fh, mark_w / fw, mark_h / fh, border=False)
    x = side + mark_w + 0.12
    fig.text(x / fw, mid / fh, "rstack", ha="left", va="center", fontsize=17, fontweight="bold", color=BRAND_BLUE)
    x += fs.measure("rstack", size=17, bold=True)[0] + 0.16
    fig.text(x / fw, mid / fh, "Agent skills for clean writing and clear figures", ha="left", va="center",
             fontsize=13, color=fs.MUTED)
    fig.text(1 - side / fw, mid / fh, URL, ha="right", va="center", fontsize=13, color=fs.INK)


def pair_image(b, a, path, same=None, equal=False):
    """One branded image of a before and an after, 1800 px wide. With no layout given, take whichever gives the
    after more room: one width when the after is the taller shape, else one height."""
    ab, aa = (img.shape[0] / img.shape[1] for img in (b, a))  # height over width
    same = same or ("width" if aa > ab else "height")
    room = W - GAP - 0.4
    body = room / 2 * max(ab, aa) if (equal or same == "width") else room / (1 / ab + 1 / aa)
    H = CAPTION + body + PAD + BRAND
    fig = plt.figure(figsize=(W, H), dpi=200)
    fig.patch.set_facecolor("white")
    if equal:
        equal_cards(fig, top_in=H - CAPTION, bottom_in=PAD + BRAND, label_size=15, gap_in=GAP, margin_in=0.2,
                    imgs=(b, a))
    else:
        pair(fig, top=1 - CAPTION / H, bottom=(PAD + BRAND) / H, label_size=15, gap_in=GAP, same=same, imgs=(b, a))
    brand(fig)
    save(fig, path, dpi=150)
    plt.close(fig)


# README hero: figure 6 in two equal cards, matching the social preview.
pair_image(before, after, OUT / "hero.png", equal=True)

# GitHub social preview: 1280 x 640, logo and tagline over the same two equal cards (figure 6).
FW, FH = 12.8, 6.4
fig = plt.figure(figsize=(FW, FH), dpi=100)
fig.patch.set_facecolor("white")
logo_h = 1.02
logo_w = logo_h * LOGO.shape[1] / LOGO.shape[0]
show(fig, LOGO, (FW - logo_w) / 2 / FW, 0.805, logo_w / FW, logo_h / FH, border=False)
fig.text(0.5, 0.745, "Clean writing, clear figures, and questions you answer in one reply",
         ha="center", va="center", fontsize=20, color=fs.MUTED)
equal_cards(fig, top_in=4.02, bottom_in=0.24, label_size=16, gap_in=0.36, margin_in=0.4, imgs=(before, after))
fig.savefig(OUT / "social-preview.png", dpi=100, facecolor="white")
plt.close(fig)

# Gallery: one image per before-and-after pair.
PAIRS = ROOT / "gallery" / "pairs"
PAIRS.mkdir(exist_ok=True)
for path in sorted((ROOT / "gallery" / "before").glob("*.png")):
    b = mpimg.imread(path)
    a = mpimg.imread(ROOT / "skills" / "deslop-figures" / "examples" / path.stem / "figure.png")
    pair_image(b, a, PAIRS / path.name, equal=(path.stem == "06-receiver-noise"))
print("wrote hero, social preview, and", len(list(PAIRS.glob("*.png"))), "gallery pairs")
