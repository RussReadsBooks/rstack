"""Live fleet changes: rolling updates, draining workers, corrections, and correction queues. Drawn for GLOSSARY.md."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "deslop-figures"
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

VERSION = "1.0"
BLUE, BLUE_FILL = fs.GROUPS["blue"]
TEAL, TEAL_FILL = fs.GROUPS["teal"]
ORANGE, ORANGE_FILL = fs.GROUPS["orange"]
GREEN, GREEN_FILL = fs.GROUPS["green"]
ACCENT_FILL = "#f8e6e0"


def worker_tile(ax, cx, cy, w, h, top_txt, bot_txt, edge, fill, dashed=False):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0,rounding_size=0.06",
                                fc=fill, ec=edge, lw=1.4, ls=(0, (3, 2)) if dashed else "-"))
    ax.text(cx, cy + 0.09, top_txt, ha="center", va="center", fontsize=8.5, fontweight="bold", color=edge)
    ax.text(cx, cy - 0.10, bot_txt, ha="center", va="center", fontsize=7.6, color=fs.MUTED)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=4.95)

    # ---------------- Top section: 3-step Rolling Update + Drain
    ax.text(0.35, 3.94, "1. Rolling Update Without Pausing the Job", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)

    # Three column frames: t1, t2, t3
    cols = [1.32, 3.60, 5.88]
    fw, fh = 1.92, 1.36
    fy = 2.82
    titles = [
        ("Before Update", "All workers run v1", BLUE),
        ("Rolling Update", "Drain v1 while v2 starts", ORANGE),
        ("After Update", "Full fleet on v2", TEAL),
    ]

    for idx, (cx, (title, sub, col)) in enumerate(zip(cols, titles)):
        ax.add_patch(FancyBboxPatch((cx - fw / 2, fy - fh / 2), fw, fh,
                                    boxstyle="round,pad=0,rounding_size=0.08",
                                    fc="#fafafa", ec=fs.GRID, lw=1.2))
        ax.text(cx, fy + fh / 2 + 0.08, title, ha="center", va="bottom",
                fontsize=9.6, fontweight="bold", color=col)
        ax.text(cx, fy - fh / 2 - 0.10, sub, ha="center", va="top", fontsize=8.2, color=fs.MUTED)

        # 2x2 grid of worker tiles inside each snapshot
        tw, th = 0.78, 0.50
        offsets = [(-0.44, 0.31), (0.44, 0.31), (-0.44, -0.31), (0.44, -0.31)]
        for k, (ox, oy) in enumerate(offsets):
            if idx == 0:
                worker_tile(ax, cx + ox, fy + oy, tw, th, "v1", "Computing", BLUE, BLUE_FILL)
            elif idx == 1:
                if k < 2:
                    worker_tile(ax, cx + ox, fy + oy, tw, th, "v1 Drain", "Finish last", ORANGE, ORANGE_FILL, dashed=True)
                else:
                    worker_tile(ax, cx + ox, fy + oy, tw, th, "v2 New", "Pulls queue", TEAL, TEAL_FILL)
            else:
                worker_tile(ax, cx + ox, fy + oy, tw, th, "v2", "Computing", TEAL, TEAL_FILL)

    fs.arrow(ax, (2.32, fy), (2.60, fy), "")
    fs.arrow(ax, (4.60, fy), (4.88, fy), "")

    # Divider
    ax.plot([0.35, 6.85], [1.84, 1.84], color=fs.GRID, lw=1.0)

    # ---------------- Bottom section: Correction Queue (when v2 fixes a flaw in v1 results)
    ax.text(0.35, 1.64, "2. Correction Queue When v2 Fixes a Flaw", ha="left", va="center",
            fontsize=11, fontweight="bold", color=fs.INK)
    ax.text(3.78, 1.64, "Flawed v1 units run ahead of remaining work",
            ha="left", va="center", fontsize=8.3, color=fs.MUTED)

    # Queue strip: left = Correction Queue (small chunks, accent), right = Main Work Queue (blue)
    yq = 1.04
    qh = 0.36
    # 5 small correction chunks at front (right next to v2 workers on the left!)
    fs.box(ax, 0.96, yq, 1.22, 0.62, "v2 Fleet", "Pulls from\nfront of queue", "teal", size=9.5)
    fs.arrow(ax, (2.12, yq), (1.62, yq), "")

    # Correction queue blocks
    cx0 = 2.18
    sw_small = 0.28
    gap = 0.06
    for i in range(5):
        ax.add_patch(Rectangle((cx0 + i * (sw_small + gap), yq - qh / 2), sw_small, qh,
                               fc=ACCENT_FILL, ec=fs.ACCENT, lw=1.4))
    cx1 = cx0 + 5 * sw_small + 4 * gap
    ax.plot([cx0, cx0, cx1, cx1], [yq + 0.24, yq + 0.30, yq + 0.30, yq + 0.24], color=fs.ACCENT, lw=1.3)
    ax.text((cx0 + cx1) / 2, yq + 0.35, "Correction Queue", ha="center", va="bottom",
            fontsize=9.0, fontweight="bold", color=fs.ACCENT)
    ax.text((cx0 + cx1) / 2, yq - 0.28, "Flawed v1 units in small chunks\n(fast catch-up)", ha="center", va="top",
            fontsize=7.9, color=fs.ACCENT, linespacing=1.2)

    # Main queue blocks
    mx0 = cx1 + 0.24
    sw_big = 0.56
    for i in range(4):
        ax.add_patch(Rectangle((mx0 + i * (sw_big + gap), yq - qh / 2), sw_big, qh,
                               fc=BLUE_FILL, ec=BLUE, lw=1.4))
    mx1 = mx0 + 4 * sw_big + 3 * gap
    ax.plot([mx0, mx0, mx1, mx1], [yq + 0.24, yq + 0.30, yq + 0.30, yq + 0.24], color=BLUE, lw=1.3)
    ax.text((mx0 + mx1) / 2, yq + 0.35, "Main Work Queue", ha="center", va="bottom",
            fontsize=9.0, fontweight="bold", color=BLUE)
    ax.text((mx0 + mx1) / 2, yq - 0.28, "Remaining uncomputed units\n(normal chunk size)", ha="center", va="top",
            fontsize=7.9, color=fs.MUTED, linespacing=1.2)

    ax.text(fs.WIDTH / 2, 0.38,
            "Draining stops new dispatch to old workers without killing in-flight work; corrections never restart the job.",
            ha="center", va="center", fontsize=fs.T_FOOT, color=fs.FOOT)

    fs.title(fig, "Rolling Updates, Draining, and Correction Queues")
    fs.byline(fig, "Upgrading a running fleet and fixing flawed outputs without stopping the job")
    fs.stamp(fig, version=VERSION, basis=False)
    return fs.save(fig, HERE / "rolling-corrections")


if __name__ == "__main__":
    main()
