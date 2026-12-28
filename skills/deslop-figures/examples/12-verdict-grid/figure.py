"""A grid of colored cells with a swatch key: verdicts for six concepts against their goals."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the skill folder, which holds deslopfig
import deslopfig as fs  # noqa: E402

VERSION = "1.1"
HERE = Path(__file__).resolve().parent

DATA = json.loads((HERE / "data.json").read_text())
CONCEPTS = DATA["concepts"]
NOT_DECIDED_WITHIN = DATA["not_decided_within"]
UNITS = DATA["units"]
PRODUCTS = DATA["products"]
ROWS = DATA["figure_rows"]
rows = {(r["product"], r["sky"], r["concept"], "oe"): r for r in DATA["cells"]}


def number(value: float, digits: int = 3) -> str:
    """A value to `digits` significant figures, never in exponent form."""
    text = f"{value:.{digits}g}"
    return f"{float(text):f}".rstrip("0").rstrip(".") if "e" in text else text


def verdict(r):
    return r["verdict"]  # each cell's verdict is in the data


def row_name(p):
    if p == "P1":
        return "Precipitable water", "P1"
    if p == "P2":
        return "Liquid water path", "P2"
    if p == "P3_below":
        return "Water vapor below 1 km", "P3"
    if p == "P3_above":
        return "Water vapor above 1 km", "P3"
    if p.startswith("P4_"):
        i = int(p[-1])
        return f"Temperature, {0.25 * i:g}–{0.25 * (i + 1):g} km", "P4"
    return "Inversion base height", "P5"


def goal_text(p):
    s = PRODUCTS[p]
    if s.get("goal_response") is not None:
        return f"≥ {number(s['goal_response'])}"
    unit = UNITS[s["unit"]].replace("²", r"$^2$")
    return f"±{number(s['goal'])} {unit}"


def cell_value(r):
    # P3 is marked by its measurement response, so the cell shows the response, not the error.
    if r["goal_response"] is not None:
        return f"{r['measurement_response']:.2f}"
    return number(r["rms_error"], 2)


V = fs.VERDICTS  # fill, edge, text color, border
STYLE = {  # fill, edge, text color, bold, border
    "meets goal": (*V["good"][:3], True, V["good"][3]),
    "not decided": (*V["undecided"][:3], False, V["undecided"][3]),
    "misses": (*V["miss"][:3], False, V["miss"][3]),
    "not credited": (*V["no measurement"][:3], False, V["no measurement"][3]),  # mostly prior
}
KEY = [("meets goal", "Meets goal"),
       ("not decided", f"Within {number(NOT_DECIDED_WITHIN)} noise spreads of goal"),
       ("misses", "Misses goal"),
       ("not credited", "Misses, mostly prior")]


def kind(r):
    v = verdict(r)
    if v == "misses" and r["credited"] is False:
        return "not credited"
    if v == "not decided":  # the key says "of goal"; verdict() also allows "of threshold"
        assert r["goal"] is not None and abs(r["rms_error"] - r["goal"]) <= NOT_DECIDED_WITHIN * r["rms_error_noise_spread"]
    if v == "meets threshold":
        raise ValueError("a 'meets threshold' cell: add it to STYLE and KEY")
    return v


def main():
    fs.use()
    ROW_H, CELL_W, GAP = 0.255, 0.35, 0.25
    LABEL_RIGHT, GOAL_RIGHT = 1.98, 2.6
    X0 = [GOAL_RIGHT + 0.1, GOAL_RIGHT + 0.1 + 6 * CELL_W + GAP]
    KEY_DROP, FOOT_ROOM, HEAD_ROOM = 0.3, 0.82, 1.3
    HEIGHT = FOOT_ROOM + KEY_DROP + len(ROWS) * ROW_H + HEAD_ROOM
    TOP_OF_GRID = HEIGHT - HEAD_ROOM
    fig, ax = fs.canvas(height=HEIGHT)
    fs.title(fig, "Six Radiometer Concepts Against Their Product Goals")
    fs.byline(fig, "Retrieval error for concepts 1 to 6 on simulated test skies")

    for x0, sky in zip(X0, ("Clear Sky", "Cloudy Sky")):
        ax.text(x0 + 3 * CELL_W, TOP_OF_GRID + 0.33, sky, ha="center", va="bottom", fontsize=fs.T_PANEL,
                fontweight="bold", color=fs.INK)
        for j, c in enumerate(CONCEPTS):
            ax.text(x0 + (j + 0.5) * CELL_W, TOP_OF_GRID + 0.15, c[-1], ha="center", va="center",
                    fontsize=fs.T_TICK, color=fs.LINE)
    ax.text(GOAL_RIGHT, TOP_OF_GRID + 0.15, "Goal", ha="right", va="center", fontsize=fs.T_SMALL, color=fs.MUTED)

    slabs = [i for i, p in enumerate(ROWS) if p.startswith("P4_")]
    for i, p in enumerate(ROWS):
        yc = TOP_OF_GRID - (i + 0.5) * ROW_H
        name, code = row_name(p)
        if p.startswith("P4_"):
            name = name.split(", ")[1]  # the slab; the group name is drawn once below
            ax.text(LABEL_RIGHT, yc, name, ha="right", va="center", fontsize=fs.T_SMALL, color=fs.INK)
        else:
            ax.text(LABEL_RIGHT - 0.32, yc, name, ha="right", va="center", fontsize=fs.T_SMALL, color=fs.INK)
            ax.text(LABEL_RIGHT, yc, f"({code})", ha="right", va="center", fontsize=fs.T_SMALL, color=fs.UNIT)
        ax.text(GOAL_RIGHT, yc, goal_text(p), ha="right", va="center", fontsize=fs.T_SMALL, color=fs.MUTED)
        for x0, sky in zip(X0, ("clear", "cloudy")):
            for j, c in enumerate(CONCEPTS):
                r = rows.get((p, sky, c, "oe"))
                if r is None:
                    continue  # draw nothing where data is missing
                fill, edge, ink, bold, border = STYLE[kind(r)]
                ax.add_patch(fs.Rectangle((x0 + j * CELL_W + 0.02, yc - ROW_H / 2 + 0.02), CELL_W - 0.04, ROW_H - 0.04,
                                          fc=fill, ec=edge, lw=0.8, ls=border, zorder=2))
                ax.text(x0 + (j + 0.5) * CELL_W, yc, cell_value(r), ha="center", va="center", fontsize=8.5,
                        color=ink, fontweight="bold" if bold else "normal", zorder=3)

    # P4 group name, once, beside its eight slabs, with a hairline bracket
    y_hi = TOP_OF_GRID - slabs[0] * ROW_H - 0.04
    y_lo = TOP_OF_GRID - (slabs[-1] + 1) * ROW_H + 0.04
    bx = 1.16
    ax.plot([bx + 0.05, bx, bx, bx + 0.05], [y_hi, y_hi, y_lo, y_lo], color="#9aa0a8", lw=0.9)
    ym = (y_hi + y_lo) / 2
    ax.text(bx - 0.08, ym + 0.09, "Temperature", ha="right", va="center", fontsize=fs.T_SMALL, color=fs.INK)
    ax.text(bx - 0.08, ym - 0.09, "(P4)", ha="right", va="center", fontsize=fs.T_SMALL, color=fs.UNIT)

    # Key, hand-rolled: deslopfig has no swatch legend
    ky = TOP_OF_GRID - len(ROWS) * ROW_H - KEY_DROP
    kx = 0.35
    for k, text in KEY:
        fill, edge, _, _, border = STYLE[k]
        ax.add_patch(fs.Rectangle((kx, ky - 0.07), 0.22, 0.14, fc=fill, ec=edge, lw=0.8, ls=border))
        lab = ax.text(kx + 0.29, ky, text, ha="left", va="center", fontsize=fs.T_SMALL, color=fs.LINE)
        fig.canvas.draw()
        kx = ax.transData.inverted().transform(lab.get_window_extent().get_points())[1, 0] + 0.3

    fs.footnote(fig, "P3 rows give the measurement response: the share of the answer that comes from the measurement.")
    fs.stamp(fig, version=VERSION, basis="RETRIEVED", date="20261205")
    return fs.save(fig, HERE / "figure")


if __name__ == "__main__":
    main()
