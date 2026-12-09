"""One US Letter page (8.5 x 11 in, print-ready with safe margins):
Seven levels of engineering abstraction — User vision, Design Engineer Orchestrator,
Design Subagents, Compute Orchestrator (closed OODA), Ephemeral Compute Subagents,
backwards-L Compute Infrastructure & Shared Stores, and User's Machine + Rented Cloud Fleet.
Drawn for GLOSSARY.md and single-page US Letter printing."""
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib.patches import (  # noqa: E402
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)

HERE = Path(__file__).resolve().parent
FIGSKILL = HERE.parents[1] / "skills" / "deslop-figures"  # sibling skill, which holds deslopfig
sys.path.insert(0, str(FIGSKILL))
import deslopfig as fs  # noqa: E402

fs.WIDTH = 8.5                                  # exact US Letter: 8.5 x 11.0 in with safe print margins
HEIGHT = 11.0
VERSION = "4.2"

USER_C, USER_F = fs.GROUPS["violet"]
AGENT_C, AGENT_F = fs.GROUPS["blue"]
DSUB_C, DSUB_F = "#2d5d9f", "#eaf2fb"
ORCH_C, ORCH_F = fs.ACCENT, "#f9e7e2"
SUB_C, SUB_F = fs.GROUPS["teal"]
STORE_C, STORE_F = fs.GROUPS["gold"]
MACH_C, MACH_F = fs.GROUPS["green"]
PIPE_C, PIPE_F, PIPE_TXT = "#556575", "#e6ebf0", "#334150"
COPPER = "#c27429"
PCB_G, PCB_F = "#246b45", "#e2f1e8"
AERO_C = "#2c7fb8"


def draw_thought_cloud(ax, cx, cy, w, h):
    """A smooth multi-lobe vector thought cloud with a single clean outline."""
    n_pts = 420
    theta = np.linspace(0, 2 * np.pi, n_pts, endpoint=False)
    rx, ry = w / 2, h / 2
    cos_t, sin_t = np.cos(theta), np.sin(theta)
    base_x = rx * np.sign(cos_t) * (np.abs(cos_t) ** 0.84)
    base_y = ry * np.sign(sin_t) * (np.abs(sin_t) ** 0.84)
    lobes = 20
    puff = 0.044 * np.abs(np.sin(lobes * theta / 2))
    norm = np.hypot(base_x / rx, base_y / ry)
    nx = (base_x / rx) / np.maximum(norm, 1e-6)
    ny = (base_y / ry) / np.maximum(norm, 1e-6)
    xs = cx + base_x + nx * puff * min(w, h) * 1.35
    ys = cy + base_y + ny * puff * min(w, h) * 1.35
    ax.add_patch(Polygon(np.column_stack([xs, ys]), closed=True,
                         fc="white", ec=USER_C, lw=1.35, zorder=4))


def draw_rocket_vision(ax, cx, cy, w, h):
    """Unlabeled abstract engineering vision inside the user's thought cloud:
    1) Level 2 rocket with body-frame coordinate axes, angle of attack (alpha), roll & pitch moments
    2) Flight computer PCB (electronics)
    3) Cold-gas solenoid valve & converging-diverging nozzle cutaway (mechanical)."""
    draw_thought_cloud(ax, cx, cy, w, h)
    sc = 0.85

    # ---------------- Left third: Level 2 Rocket + Body Coordinate System + Angle of Attack + Moments
    rx0, ry0 = cx - w * 0.315, cy - 0.025
    ang = np.deg2rad(-38)
    ca, sa = np.cos(ang), np.sin(ang)

    def rpt(lx, ly):
        lx, ly = lx * sc, ly * sc
        return rx0 + lx * ca - ly * sa, ry0 + lx * sa + ly * ca

    def rpoly(pts, **kw):
        ax.add_patch(Polygon([rpt(x, y) for x, y in pts], closed=True, **kw))

    rpoly([(-0.034, -0.25), (0.034, -0.25), (0.013, -0.33), (0.0, -0.36), (-0.013, -0.33)],
          fc="#f8d2c6", ec=ORCH_C, lw=0.8, zorder=5)
    rpoly([(-0.017, -0.25), (0.017, -0.25), (0.0, -0.31)],
          fc=ORCH_C, ec="none", alpha=0.85, zorder=5)

    rpoly([(-0.046, -0.13), (-0.140, -0.24), (-0.140, -0.27), (-0.046, -0.23)],
          fc=USER_F, ec=USER_C, lw=0.95, zorder=6)
    rpoly([(0.046, -0.13), (0.140, -0.24), (0.140, -0.27), (0.046, -0.23)],
          fc=USER_F, ec=USER_C, lw=0.95, zorder=6)

    t_nose = np.linspace(0, 1, 18)
    nx_r = 0.046 * (1 - t_nose ** 1.65)
    ny_r = 0.12 + 0.21 * t_nose
    body_pts = [(-0.046, -0.24), (0.046, -0.24)] + list(zip(nx_r, ny_r)) + list(zip(-nx_r[::-1], ny_r[::-1]))
    rpoly(body_pts, fc="#f6f3fb", ec=USER_C, lw=1.1, zorder=7)
    rpoly([(-0.046, 0.01), (0.046, 0.01), (0.046, 0.08), (-0.046, 0.08)],
          fc=USER_F, ec=USER_C, lw=0.75, zorder=8)
    p_c0, p_c1 = rpt(0.0, -0.15), rpt(0.0, -0.24)
    ax.plot([p_c0[0], p_c1[0]], [p_c0[1], p_c1[1]], color=USER_C, lw=0.95, zorder=8)
    rpoly([(-0.030, -0.24), (0.030, -0.24), (0.040, -0.275), (-0.040, -0.275)],
          fc="#d9dde3", ec=fs.LINE, lw=0.75, zorder=6)

    cg_x, cg_y = rpt(0.0, -0.02)
    cg_r = 0.027
    ax.add_patch(Circle((cg_x, cg_y), cg_r, fc="white", ec=fs.INK, lw=0.8, zorder=10))
    for a0 in (0, 180):
        th = np.linspace(np.deg2rad(a0), np.deg2rad(a0 + 90), 12)
        qpts = [(cg_x, cg_y)] + [(cg_x + cg_r * np.cos(t), cg_y + cg_r * np.sin(t)) for t in th]
        ax.add_patch(Polygon(qpts, closed=True, fc=fs.INK, ec="none", zorder=11))

    x_tip = rpt(0.0, 0.49)
    ax.add_patch(FancyArrowPatch((cg_x, cg_y), x_tip, arrowstyle="-|>", mutation_scale=6.5,
                                 lw=0.95, color=fs.INK, zorder=9))
    z_tip = rpt(0.30, -0.02)
    ax.add_patch(FancyArrowPatch((cg_x, cg_y), z_tip, arrowstyle="-|>", mutation_scale=6.5,
                                 lw=0.95, color=fs.INK, zorder=9))
    y_tip = rpt(-0.22, 0.11)
    ax.add_patch(FancyArrowPatch((cg_x, cg_y), y_tip, arrowstyle="-|>", mutation_scale=6.0,
                                 lw=0.8, ls=(0, (2, 1.5)), color=fs.MUTED, zorder=9))

    vel_ang = ang - np.deg2rad(24)
    vx_tip = cg_x - 0.47 * sc * np.sin(vel_ang)
    vy_tip = cg_y + 0.47 * sc * np.cos(vel_ang)
    ax.add_patch(FancyArrowPatch((cg_x, cg_y), (vx_tip, vy_tip), arrowstyle="-|>", mutation_scale=6.5,
                                 lw=1.0, color=AERO_C, zorder=9))
    r_arc = 0.32 * sc
    th_body = np.arctan2(x_tip[1] - cg_y, x_tip[0] - cg_x)
    th_vel = np.arctan2(vy_tip - cg_y, vx_tip - cg_x)
    arc_t = np.linspace(th_vel, th_body, 24)
    ax.plot(cg_x + r_arc * np.cos(arc_t), cg_y + r_arc * np.sin(arc_t),
            color=AERO_C, lw=0.95, zorder=9)
    mid_th = 0.5 * (th_vel + th_body)
    ax.text(cg_x + (r_arc + 0.072) * np.cos(mid_th), cg_y + (r_arc + 0.072) * np.sin(mid_th),
            r"$\alpha$", ha="center", va="center", fontsize=7.6, fontweight="bold", color=AERO_C, zorder=10)

    rm0, rm1 = rpt(-0.07, 0.38), rpt(0.07, 0.38)
    ax.add_patch(FancyArrowPatch(rm0, rm1, arrowstyle="-|>", mutation_scale=5.5,
                                 lw=0.9, color=ORCH_C, connectionstyle="arc3,rad=0.65", zorder=10))
    pm0, pm1 = rpt(-0.17, 0.02), rpt(-0.11, 0.19)
    ax.add_patch(FancyArrowPatch(pm0, pm1, arrowstyle="-|>", mutation_scale=5.5,
                                 lw=0.9, color=ORCH_C, connectionstyle="arc3,rad=-0.45", zorder=10))
    ym0, ym1 = rpt(0.22, -0.085), rpt(0.22, 0.045)
    ax.add_patch(FancyArrowPatch(ym0, ym1, arrowstyle="-|>", mutation_scale=5.5,
                                 lw=0.9, color=ORCH_C, connectionstyle="arc3,rad=-0.6", zorder=10))

    # ---------------- Faint divider 1
    d1 = cx - w * 0.14
    ax.plot([d1, d1], [cy - h * 0.31, cy + h * 0.31], color="#ded8ea", lw=0.75, zorder=5)

    # ---------------- Middle third: Flight Computer Circuit Board (unlabeled)
    pw, ph = 1.18, 0.48
    px0, py0 = cx - w * 0.105, cy - ph / 2
    ax.add_patch(FancyBboxPatch((px0, py0), pw, ph, boxstyle="round,pad=0,rounding_size=0.04",
                                fc=PCB_F, ec=PCB_G, lw=1.15, zorder=5))
    for mx in (px0 + 0.055, px0 + pw - 0.055):
        for my in (py0 + 0.055, py0 + ph - 0.055):
            ax.add_patch(Circle((mx, my), 0.019, fc="white", ec=COPPER, lw=0.85, zorder=6))
    ax.add_patch(Rectangle((px0 - 0.045, py0 + ph / 2 - 0.06), 0.08, 0.12,
                           fc="#dce1e7", ec=fs.LINE, lw=0.85, zorder=6))
    ic_cx, ic_cy, ic_s = px0 + 0.50, py0 + ph / 2 + 0.008, 0.21
    ax.add_patch(Rectangle((ic_cx - ic_s / 2, ic_cy - ic_s / 2), ic_s, ic_s,
                           fc="#2b3440", ec="#1d2733", lw=0.9, zorder=7))
    ax.add_patch(Circle((ic_cx - 0.055, ic_cy + 0.055), 0.016, fc="#d6dce4", ec="none", zorder=8))
    for p in (-0.065, -0.039, -0.013, 0.013, 0.039, 0.065):
        ax.plot([ic_cx + p, ic_cx + p], [ic_cy - ic_s / 2 - 0.036, ic_cy - ic_s / 2], color=COPPER, lw=0.7, zorder=6)
        ax.plot([ic_cx + p, ic_cx + p], [ic_cy + ic_s / 2, ic_cy + ic_s / 2 + 0.036], color=COPPER, lw=0.7, zorder=6)
        ax.plot([ic_cx - ic_s / 2 - 0.036, ic_cx - ic_s / 2], [ic_cy + p, ic_cy + p], color=COPPER, lw=0.7, zorder=6)
        ax.plot([ic_cx + ic_s / 2, ic_cx + ic_s / 2 + 0.036], [ic_cy + p, ic_cy + p], color=COPPER, lw=0.7, zorder=6)

    s_cx, s_cy = px0 + 0.89, py0 + 0.31
    ax.add_patch(Rectangle((s_cx - 0.065, s_cy - 0.052), 0.13, 0.104,
                           fc="#394452", ec="#1d2733", lw=0.8, zorder=7))
    for k in range(4):
        tx = px0 + 0.76 + k * 0.085
        ax.add_patch(Rectangle((tx, py0 + 0.065), 0.052, 0.072, fc="#f6e3b4", ec=COPPER, lw=0.75, zorder=6))
        ax.add_patch(Circle((tx + 0.026, py0 + 0.101), 0.013, fc="white", ec=COPPER, lw=0.65, zorder=7))
    ax.plot([px0 + 0.035, px0 + 0.21, px0 + 0.27, ic_cx - ic_s / 2 - 0.035],
            [py0 + ph / 2 + 0.025, py0 + ph / 2 + 0.025, ic_cy + 0.04, ic_cy + 0.04],
            color=COPPER, lw=0.95, zorder=6)
    ax.plot([px0 + 0.035, px0 + 0.21, px0 + 0.27, ic_cx - ic_s / 2 - 0.035],
            [py0 + ph / 2 - 0.025, py0 + ph / 2 - 0.025, ic_cy - 0.04, ic_cy - 0.04],
            color=COPPER, lw=0.95, zorder=6)
    ax.plot([ic_cx + ic_s / 2 + 0.035, px0 + 0.73, s_cx - 0.065],
            [ic_cy + 0.04, s_cy, s_cy], color=COPPER, lw=0.95, zorder=6)
    ax.plot([ic_cx + ic_s / 2 + 0.035, px0 + 0.70, px0 + 0.70, px0 + 0.79],
            [ic_cy - 0.04, ic_cy - 0.04, py0 + 0.17, py0 + 0.17], color=COPPER, lw=0.9, zorder=6)
    ax.plot([px0 + 0.79, px0 + 1.04], [py0 + 0.17, py0 + 0.17], color=COPPER, lw=0.85, zorder=6)
    for sx, sy in ((px0 + 0.18, py0 + 0.37), (px0 + 0.25, py0 + 0.37), (px0 + 0.18, py0 + 0.11)):
        ax.add_patch(Rectangle((sx, sy), 0.048, 0.028, fc=COPPER, ec="#7d4a18", lw=0.45, zorder=6))
    for vx, vy in ((px0 + 0.34, py0 + 0.40), (px0 + 0.67, py0 + 0.40), (px0 + 0.34, py0 + 0.085),
                   (px0 + 1.04, py0 + 0.31)):
        ax.add_patch(Circle((vx, vy), 0.015, fc="white", ec=COPPER, lw=0.8, zorder=7))

    # ---------------- Faint divider 2
    d2 = cx + w * 0.178
    ax.plot([d2, d2], [cy - h * 0.31, cy + h * 0.31], color="#ded8ea", lw=0.75, zorder=5)

    # ---------------- Right third: Mechanical Solenoid Valve & De Laval Nozzle Cutaway (unlabeled)
    vx0, vy0 = cx + w * 0.205, cy
    ax.add_patch(Rectangle((vx0, vy0 - 0.052), 0.12, 0.104, fc="#e6ecf2", ec=fs.LINE, lw=0.95, zorder=5))
    ax.add_patch(FancyBboxPatch((vx0 + 0.115, vy0 - 0.18), 0.37, 0.36,
                                boxstyle="round,pad=0,rounding_size=0.035",
                                fc="#edf1f5", ec=fs.LINE, lw=1.1, zorder=5))
    for sign in (-1, 1):
        cy_coil = vy0 + sign * 0.112
        ax.add_patch(Rectangle((vx0 + 0.16, cy_coil - 0.042), 0.245, 0.084,
                               fc="#f8e3cc", ec=COPPER, lw=0.9, zorder=6))
        ax.plot([vx0 + 0.16, vx0 + 0.405], [cy_coil - 0.042, cy_coil + 0.042], color=COPPER, lw=0.6, zorder=7)
        ax.plot([vx0 + 0.16, vx0 + 0.405], [cy_coil + 0.042, cy_coil - 0.042], color=COPPER, lw=0.6, zorder=7)
    ax.add_patch(Rectangle((vx0 + 0.125, vy0 - 0.048), 0.35, 0.096, fc="white", ec=fs.LINE, lw=0.7, zorder=6))
    sp_x = np.linspace(vx0 + 0.14, vx0 + 0.265, 9)
    sp_y = vy0 + np.array([0, 0.028, -0.028, 0.028, -0.028, 0.028, -0.028, 0.028, 0])
    ax.plot(sp_x, sp_y, color=fs.LINE, lw=0.85, zorder=7)
    ax.add_patch(Polygon([(vx0 + 0.265, vy0 - 0.035), (vx0 + 0.39, vy0 - 0.035),
                          (vx0 + 0.44, vy0), (vx0 + 0.39, vy0 + 0.035), (vx0 + 0.265, vy0 + 0.035)],
                         closed=True, fc=AGENT_F, ec=AGENT_C, lw=0.95, zorder=8))
    noz_top = [(vx0 + 0.485, vy0 + 0.088), (vx0 + 0.565, vy0 + 0.036), (vx0 + 0.785, vy0 + 0.136)]
    noz_bot = [(vx0 + 0.785, vy0 - 0.136), (vx0 + 0.565, vy0 - 0.036), (vx0 + 0.485, vy0 - 0.088)]
    ax.add_patch(Polygon(noz_top + noz_bot, closed=True, fc="#e2e8f0", ec=fs.LINE, lw=1.1, zorder=6))
    in_top = [(vx0 + 0.485, vy0 + 0.060), (vx0 + 0.565, vy0 + 0.017), (vx0 + 0.785, vy0 + 0.106)]
    in_bot = [(vx0 + 0.785, vy0 - 0.106), (vx0 + 0.565, vy0 - 0.017), (vx0 + 0.485, vy0 - 0.060)]
    ax.add_patch(Polygon(in_top + in_bot, closed=True, fc="white", ec=fs.LINE, lw=0.7, zorder=7))
    for dy_e in (-0.065, 0.0, 0.065):
        ax.plot([vx0 + 0.58, vx0 + 0.91], [vy0 + dy_e * 0.22, vy0 + dy_e],
                color=AERO_C, lw=0.75, alpha=0.8, zorder=8)
    ax.add_patch(Polygon([(vx0 + 0.785, vy0), (vx0 + 0.845, vy0 + 0.036),
                          (vx0 + 0.905, vy0), (vx0 + 0.845, vy0 - 0.036)],
                         closed=True, fc="#d9eef8", ec=AERO_C, lw=0.65, alpha=0.75, zorder=7))


def draw_person(ax, cx, cy):
    """User figure seated cleanly inside Level 1."""
    ax.add_patch(Circle((cx, cy + 0.14), 0.102, fc=USER_F, ec=USER_C, lw=1.55, zorder=4))
    ax.add_patch(FancyBboxPatch((cx - 0.20, cy - 0.195), 0.40, 0.255,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                fc=USER_F, ec=USER_C, lw=1.55, zorder=4))
    ax.text(cx, cy - 0.235, "User", ha="center", va="top", fontsize=9.5, fontweight="bold", color=USER_C)
    ax.text(cx, cy - 0.405, "Vision & goals", ha="center", va="top",
            fontsize=7.1, color=fs.MUTED)


def draw_translucent_barrier(ax, y_center, thickness, color, label_x, label_text, x_lo=0.26, x_hi=8.24):
    """A full-printable-width translucent horizontal barrier slab with its title centered inside."""
    y0 = y_center - thickness / 2
    ax.add_patch(Rectangle((x_lo, y0), x_hi - x_lo, thickness,
                           fc=color, ec="none", alpha=0.14, zorder=1.5))
    ax.plot([x_lo, x_hi], [y0, y0], color=color, lw=0.85, alpha=0.45, zorder=1.6)
    ax.plot([x_lo, x_hi], [y0 + thickness, y0 + thickness], color=color, lw=0.85, alpha=0.45, zorder=1.6)
    ax.text(label_x, y_center, label_text, ha="left", va="center",
            fontsize=7.7, fontweight="bold", color=color, zorder=4)


def draw_bot_glyph(ax, gx, gy, scale=1.0, edge_c=SUB_C, fill_c=SUB_F):
    """Small crisp robot-agent icon."""
    w, h = 0.120 * scale, 0.082 * scale
    ax.add_patch(FancyBboxPatch((gx - w / 2, gy - h / 2), w, h,
                                boxstyle=f"round,pad=0,rounding_size={0.022 * scale}",
                                fc=fill_c, ec=edge_c, lw=0.9 * scale, zorder=4))
    ax.add_patch(Circle((gx - 0.021 * scale, gy + 0.004 * scale), 0.011 * scale, fc=edge_c, ec="none", zorder=5))
    ax.add_patch(Circle((gx + 0.021 * scale, gy + 0.004 * scale), 0.011 * scale, fc=edge_c, ec="none", zorder=5))
    ax.plot([gx - 0.019 * scale, gx + 0.019 * scale], [gy - 0.020 * scale, gy - 0.020 * scale],
            color=edge_c, lw=0.7 * scale, zorder=5)
    ax.plot([gx, gx], [gy + h / 2, gy + 0.063 * scale], color=edge_c, lw=0.75 * scale, zorder=4)
    ax.add_patch(Circle((gx, gy + 0.069 * scale), 0.010 * scale, fc=edge_c, ec="none", zorder=5))


def draw_subagent_card(ax, x, y, w, h, title, desc, edge_c=DSUB_C, fill_c=DSUB_F, card_fc="white"):
    """A stacked specialist subagent card with generous inner padding."""
    for dx, dy, alpha in ((0.038, -0.030, 0.45), (0.019, -0.015, 0.72)):
        ax.add_patch(FancyBboxPatch((x + dx, y + dy), w, h,
                                    boxstyle="round,pad=0,rounding_size=0.055",
                                    fc=fill_c, ec=edge_c, lw=0.75, alpha=alpha, zorder=2))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.055",
                                fc=card_fc, ec=edge_c, lw=1.2, zorder=3))
    gx, gy = x + 0.125, y + h - 0.135
    draw_bot_glyph(ax, gx, gy, scale=0.88, edge_c=edge_c, fill_c=fill_c)
    ax.text(x + 0.215, gy, title, ha="left", va="center",
            fontsize=7.25, fontweight="bold", color=edge_c, zorder=5)
    ax.text(x + 0.09, y + h - 0.245, desc, ha="left", va="top",
            fontsize=6.5, color=fs.MUTED, linespacing=1.22, zorder=5)


def draw_store_card(ax, x, y, w, h, kind, title, desc, highlight=False):
    """A persistent yellow engineering infrastructure / data store card with an icon."""
    lw = 1.75 if highlight else 1.25
    fc = "#fbf3d9" if highlight else STORE_F
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.065",
                                fc=fc, ec=STORE_C, lw=lw, zorder=3))
    ix, iy = x + 0.15, y + h - 0.14
    if kind == "repo":
        ax.plot([ix - 0.042, ix - 0.042], [iy - 0.058, iy + 0.058], color=STORE_C, lw=1.2, zorder=4)
        ax.plot([ix - 0.042, ix + 0.042, ix + 0.042], [iy - 0.018, iy + 0.022, iy + 0.058],
                color=STORE_C, lw=1.2, zorder=4)
        for px, py in ((ix - 0.042, iy - 0.058), (ix - 0.042, iy + 0.058), (ix + 0.042, iy + 0.058)):
            ax.add_patch(Circle((px, py), 0.018, fc="white", ec=STORE_C, lw=1.0, zorder=5))
    elif kind == "tests":
        ax.add_patch(Circle((ix, iy), 0.068, fc="white", ec=STORE_C, lw=1.1, zorder=4))
        ax.plot([ix - 0.031, ix - 0.007, ix + 0.037], [iy - 0.004, iy - 0.027, iy + 0.027],
                color=STORE_C, lw=1.3, zorder=5)
    elif kind == "cache":
        cw, ch, ce = 0.128, 0.086, 0.037
        ax.add_patch(Rectangle((ix - cw / 2, iy - ch / 2), cw, ch, fc="white", ec="none", zorder=4))
        ax.plot([ix - cw / 2] * 2, [iy - ch / 2, iy + ch / 2], color=STORE_C, lw=1.0, zorder=5)
        ax.plot([ix + cw / 2] * 2, [iy - ch / 2, iy + ch / 2], color=STORE_C, lw=1.0, zorder=5)
        ax.add_patch(Ellipse((ix, iy - ch / 2), cw, ce, fc="white", ec=STORE_C, lw=1.0, zorder=4))
        ax.add_patch(Ellipse((ix, iy + ch / 2), cw, ce, fc=STORE_F, ec=STORE_C, lw=1.0, zorder=5))
    elif kind == "runbook":
        ax.add_patch(FancyBboxPatch((ix - 0.054, iy - 0.064), 0.108, 0.128,
                                    boxstyle="round,pad=0,rounding_size=0.018",
                                    fc="white", ec=STORE_C, lw=1.1, zorder=4))
        for ky in (0.029, 0.0, -0.029):
            ax.plot([ix - 0.031, ix + 0.031], [iy + ky, iy + ky], color=STORE_C, lw=0.8, zorder=5)
    elif kind == "solvers":
        ax.add_patch(Rectangle((ix - 0.052, iy - 0.052), 0.104, 0.104, fc="white", ec=STORE_C, lw=1.05, zorder=4))
        for p in (-0.027, 0.0, 0.027):
            ax.plot([ix + p, ix + p], [iy - 0.076, iy - 0.052], color=STORE_C, lw=0.85, zorder=4)
            ax.plot([ix + p, ix + p], [iy + 0.052, iy + 0.076], color=STORE_C, lw=0.85, zorder=4)
            ax.plot([ix - 0.076, ix - 0.052], [iy + p, iy + p], color=STORE_C, lw=0.85, zorder=4)
            ax.plot([ix + 0.052, ix + 0.076], [iy + p, iy + p], color=STORE_C, lw=0.85, zorder=4)
    elif kind == "queue":
        for k, ky in enumerate((0.035, 0.0, -0.035)):
            ax.add_patch(Rectangle((ix - 0.064, iy + ky - 0.011), 0.128 - k * 0.017, 0.022,
                                   fc="white", ec=STORE_C, lw=0.9, zorder=4))
    elif kind == "drivers":
        ax.add_patch(FancyBboxPatch((ix - 0.064, iy - 0.053), 0.128, 0.106,
                                    boxstyle="round,pad=0,rounding_size=0.020",
                                    fc="white", ec=STORE_C, lw=1.05, zorder=4))
        ax.plot([ix - 0.037, ix + 0.037], [iy + 0.017, iy + 0.017], color=STORE_C, lw=0.95, zorder=5)
        ax.plot([ix - 0.037, ix + 0.011], [iy - 0.018, iy - 0.018], color=STORE_C, lw=0.95, zorder=5)
        ax.add_patch(Circle((ix + 0.035, iy - 0.018), 0.013, fc=STORE_C, ec="none", zorder=5))
    elif kind == "livefix":
        # Mini circular refresh / live-update + pulse icon
        th1 = np.linspace(np.deg2rad(25), np.deg2rad(200), 20)
        th2 = np.linspace(np.deg2rad(205), np.deg2rad(380), 20)
        r_ic = 0.058
        ax.plot(ix + r_ic * np.cos(th1), iy + r_ic * np.sin(th1), color=STORE_C, lw=1.15, zorder=4)
        ax.plot(ix + r_ic * np.cos(th2), iy + r_ic * np.sin(th2), color=STORE_C, lw=1.15, zorder=4)
        # Small arrow barbs
        ax.add_patch(Polygon([(ix + 0.052, iy + 0.028), (ix + 0.072, iy + 0.052), (ix + 0.030, iy + 0.054)],
                             closed=True, fc=STORE_C, ec="none", zorder=5))
        ax.add_patch(Polygon([(ix - 0.052, iy - 0.028), (ix - 0.072, iy - 0.052), (ix - 0.030, iy - 0.054)],
                             closed=True, fc=STORE_C, ec="none", zorder=5))

    ax.text(x + 0.245, iy, title, ha="left", va="center",
            fontsize=7.35, fontweight="bold", color=STORE_C, zorder=5)
    ax.text(x + 0.08, y + h - 0.255, desc, ha="left", va="top",
            fontsize=6.45, color=fs.MUTED, linespacing=1.18, zorder=5)


def draw_bidi_arrow(ax, p0, p1, color=STORE_C, lw=1.25, ms=8.0):
    """A crisp double-headed bidirectional arrow."""
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<|-|>", mutation_scale=ms,
                                 lw=lw, color=color, zorder=5))


def draw_macbook(ax, cx, cy):
    """A sleek MacBook icon inside User's Machine."""
    sw, sh = 0.62, 0.37
    sx0, sy0 = cx - sw / 2, cy - 0.08
    ax.add_patch(FancyBboxPatch((sx0, sy0), sw, sh, boxstyle="round,pad=0,rounding_size=0.035",
                                fc="#26313d", ec="#1d2733", lw=1.1, zorder=4))
    ax.add_patch(Rectangle((sx0 + 0.04, sy0 + 0.04), sw - 0.08, sh - 0.085,
                           fc="#eef4fa", ec="none", zorder=5))
    ax.add_patch(Circle((cx, sy0 + sh - 0.021), 0.009, fc="#8a96a3", ec="none", zorder=6))
    for i, (lw_f, c) in enumerate(((0.48, AGENT_C), (0.72, MACH_C), (0.60, fs.MUTED), (0.38, ORCH_C))):
        ly = sy0 + sh - 0.10 - i * 0.052
        ax.plot([sx0 + 0.08, sx0 + 0.08 + (sw - 0.16) * lw_f], [ly, ly], color=c, lw=1.2, zorder=6)
    bw = 0.78
    base_pts = [
        (cx - sw / 2 - 0.035, sy0),
        (cx + sw / 2 + 0.035, sy0),
        (cx + bw / 2, sy0 - 0.065),
        (cx - bw / 2, sy0 - 0.065),
    ]
    ax.add_patch(Polygon(base_pts, closed=True, fc="#d6dde4", ec="#4f5d6b", lw=0.95, zorder=5))
    ax.add_patch(Rectangle((cx - 0.08, sy0 - 0.022), 0.16, 0.022, fc="#9aa6b2", ec="none", zorder=6))


def draw_gpu_block(ax, x, y, w, h):
    """A big exaggerated GPU compute square with internal tensor-core grid."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.035",
                                fc="#fbe7e1", ec=ORCH_C, lw=1.25, zorder=4))
    pad = 0.048
    ix0, iy0, iw, ih = x + pad, y + pad + 0.025, w - 2 * pad, h - 2 * pad - 0.025
    ax.add_patch(Rectangle((ix0, iy0), iw, ih, fc="#f6d2c7", ec=ORCH_C, lw=0.7, zorder=5))
    for r in range(3):
        for c in range(3):
            cw = (iw - 0.034) / 3
            ch = (ih - 0.034) / 3
            ax.add_patch(Rectangle((ix0 + 0.017 + c * cw, iy0 + 0.017 + r * ch),
                                   cw - 0.012, ch - 0.012, fc=ORCH_C, alpha=0.45, ec="none", zorder=6))
    ax.text(x + w / 2, y + 0.012, "GPU", ha="center", va="bottom",
            fontsize=5.5, fontweight="bold", color=ORCH_C, zorder=7)


def draw_container_block(ax, x, y, w, h):
    """A medium square representing a container / multi-core VM node."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.026",
                                fc="#d8efe0", ec=MACH_C, lw=0.95, zorder=4))
    for k in (0.28, 0.50, 0.72):
        ax.plot([x + 0.045, x + w - 0.045], [y + h * k, y + h * k], color=MACH_C, lw=0.7, alpha=0.8, zorder=5)


def draw_cloud_datastore_icons(ax, x0, y0, w, h):
    """Iconology for cloud data stores: S3 bucket + Postgres cylinder with schema badge."""
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=0.045",
                                fc="#f6faf7", ec="#86b898", lw=0.9, ls=(0, (3, 2)), zorder=3))
    mid_y = y0 + h / 2 + 0.035

    bx = x0 + w * 0.28
    bw_top, bw_bot, bh = 0.21, 0.155, 0.20
    th = np.linspace(0, np.pi, 24)
    ax.plot(bx + 0.082 * np.cos(th), mid_y + bh / 2 + 0.062 * np.sin(th),
            color=STORE_C, lw=1.05, zorder=4)
    bpts = [(bx - bw_top / 2, mid_y + bh / 2), (bx + bw_top / 2, mid_y + bh / 2),
            (bx + bw_bot / 2, mid_y - bh / 2), (bx - bw_bot / 2, mid_y - bh / 2)]
    ax.add_patch(Polygon(bpts, closed=True, fc=STORE_F, ec=STORE_C, lw=1.05, zorder=5))
    ax.add_patch(Ellipse((bx, mid_y + bh / 2), bw_top, 0.056, fc="#fbf3d9", ec=STORE_C, lw=1.0, zorder=6))
    ax.text(bx, y0 + 0.04, "S3", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=STORE_C, zorder=6)

    dx = x0 + w * 0.72
    cw, ch, ce = 0.21, 0.185, 0.064
    ax.add_patch(Rectangle((dx - cw / 2, mid_y - ch / 2), cw, ch, fc=AGENT_F, ec="none", zorder=4))
    ax.plot([dx - cw / 2] * 2, [mid_y - ch / 2, mid_y + ch / 2], color=AGENT_C, lw=1.05, zorder=5)
    ax.plot([dx + cw / 2] * 2, [mid_y - ch / 2, mid_y + ch / 2], color=AGENT_C, lw=1.05, zorder=5)
    ax.add_patch(Ellipse((dx, mid_y - ch / 2), cw, ce, fc=AGENT_F, ec=AGENT_C, lw=1.05, zorder=4))
    th_m = np.linspace(np.pi, 2 * np.pi, 24)
    ax.plot(dx + (cw / 2) * np.cos(th_m), mid_y + (ce / 2) * np.sin(th_m), color=AGENT_C, lw=0.8, zorder=5)
    ax.add_patch(Ellipse((dx, mid_y + ch / 2), cw, ce, fc="#d6e7f8", ec=AGENT_C, lw=1.05, zorder=6))
    ax.add_patch(Circle((dx + cw / 2 - 0.01, mid_y - ch / 2 + 0.018), 0.048,
                        fc="white", ec=AGENT_C, lw=0.95, zorder=7))
    ax.add_patch(Circle((dx + cw / 2 - 0.01, mid_y - ch / 2 + 0.018), 0.017,
                        fc=AGENT_C, ec="none", zorder=8))
    ax.text(dx, y0 + 0.04, "Postgres", ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=AGENT_C, zorder=6)


def draw_fat_vertical_arrow(ax, cx, y0, y1, shaft_w=0.24, head_w=0.42, head_h=0.115,
                            fc="#d7efe0", ec=MACH_C):
    """A bold filled upward arrow from Rented Cloud Fleet into Content Cache & Roll-Up."""
    sw, hw = shaft_w / 2, head_w / 2
    neck = y1 - head_h
    verts = [
        (cx - sw, y0),
        (cx + sw, y0),
        (cx + sw, neck),
        (cx + hw, neck),
        (cx, y1),
        (cx - hw, neck),
        (cx - sw, neck),
    ]
    ax.add_patch(Polygon(verts, closed=True, fc=fc, ec=ec, lw=1.4, zorder=5))


def draw_giant_merged_pipe(ax, x_fleet, y_fleet, x_cache, y_cache, pipe_x, y_end, x_end,
                           pipe_w=0.31, fc=PIPE_F, ec=PIPE_C):
    """Unified neutral return pipe:
    - Full thickness exits directly from Rented Cloud Fleet,
    - 3/4 thickness merges seamlessly from Content Cache & Roll-Up,
    - Surges straight up with text inside the shaft and lands directly into Design Subagents (Level 3)."""
    hw = pipe_w / 2
    cw = 0.75 * pipe_w / 2
    head_l = 0.22
    head_h = 0.23

    verts = [
        (x_fleet, y_fleet - hw),
        (pipe_x + hw, y_fleet - hw),
        (pipe_x + hw, y_end + hw),
        (x_end + head_l, y_end + hw),
        (x_end + head_l, y_end + head_h),
        (x_end, y_end),
        (x_end + head_l, y_end - head_h),
        (x_end + head_l, y_end - hw),
        (pipe_x - hw, y_end - hw),
        (pipe_x - hw, y_cache + cw),
        (x_cache, y_cache + cw),
        (x_cache, y_cache - cw),
        (pipe_x - hw, y_cache - cw),
        (pipe_x - hw, y_fleet + hw),
        (x_fleet, y_fleet + hw),
    ]
    ax.add_patch(Polygon(verts, closed=True, fc=fc, ec=ec, lw=1.55, zorder=6))


def draw_abstraction_rail(ax, tiers):
    """Left vertical rail showing factual abstraction levels 1 to 7, safely inside print margins."""
    rx = 0.70
    y_bot, y_top = 0.50, 10.02
    ax.add_patch(FancyArrowPatch((rx, y_bot + 0.30), (rx, y_top - 0.28),
                                 arrowstyle="<|-|>", mutation_scale=9.5,
                                 lw=1.2, color="#b8c1cc", zorder=2))
    ax.text(rx, y_top, "High\nabstraction", ha="center", va="top",
            fontsize=7.4, fontweight="bold", color=USER_C, linespacing=1.12, zorder=3)
    ax.text(rx, y_bot, "High scale\n& detail", ha="center", va="bottom",
            fontsize=7.4, fontweight="bold", color=MACH_C, linespacing=1.12, zorder=3)

    for cy, level_num, role_label, color, fill in tiers:
        two_line = "\n" in role_label
        bw, bh = 0.82, 0.49 if two_line else 0.40
        ax.add_patch(FancyBboxPatch((rx - bw / 2, cy - bh / 2), bw, bh,
                                    boxstyle="round,pad=0,rounding_size=0.075",
                                    fc=fill, ec=color, lw=1.1, zorder=3))
        if two_line:
            ax.text(rx, cy + 0.125, f"Level {level_num}", ha="center", va="center",
                    fontsize=7.4, fontweight="bold", color=color, zorder=4)
            ax.text(rx, cy - 0.075, role_label, ha="center", va="center",
                    fontsize=6.1, color=fs.MUTED, linespacing=1.08, zorder=4)
        else:
            ax.text(rx, cy + 0.072, f"Level {level_num}", ha="center", va="center",
                    fontsize=7.4, fontweight="bold", color=color, zorder=4)
            ax.text(rx, cy - 0.082, role_label, ha="center", va="center",
                    fontsize=6.3, color=fs.MUTED, zorder=4)


def main():
    fs.use(settings=FIGSKILL / "deslopfig.toml")
    fig, ax = fs.canvas(height=HEIGHT)

    # Print-safe US Letter bounds (>= 0.28 in margin on all 4 sides):
    # Left rail: x = 0.29..1.11 (center 0.70)
    # Main content column: x = 1.22..7.54 (W = 6.32 in)
    # Giant right pipe: centered at x = 7.98, width = 0.31 (right wall at 8.135 -> 0.365 in right print margin)
    X0, X1 = 1.22, 7.54
    W = X1 - X0  # 6.32 in
    PIPE_X = 7.98
    PIPE_W = 0.31

    # ================================================================== LEVEL 1: User & Engineering Vision
    u_y0, u_y1 = 9.06, 9.98
    ax.add_patch(FancyBboxPatch((X0, u_y0), W, u_y1 - u_y0,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                fc="#faf8fd", ec=USER_C, lw=1.1, ls=(0, (4, 3)), zorder=1))
    ux, uy = X0 + 0.56, 9.61
    draw_person(ax, ux, uy)

    tb_cx, tb_cy, tb_w, tb_h = X0 + 3.84, 9.52, 4.62, 0.81
    draw_rocket_vision(ax, tb_cx, tb_cy, tb_w, tb_h)
    for dx, dy, rad in ((0.18, 0.14, 0.025), (0.30, 0.175, 0.038), (0.43, 0.195, 0.052)):
        ax.add_patch(Circle((ux + dx, uy + dy), rad, fc="white", ec=USER_C, lw=1.15, zorder=5))

    # ================================================================== TRANSLUCENT BARRIER 1 (Product Abstraction)
    ab1_y = 8.78
    draw_translucent_barrier(
        ax, ab1_y, thickness=0.26, color=AGENT_C, label_x=X0 + 0.05,
        label_text="Product Abstraction Boundary  ·  User states vision; agent runs design"
    )
    a1_dn_x, a1_up_x = 4.94, 6.66
    fs.arrow(ax, (a1_dn_x, u_y0 - 0.01), (a1_dn_x, 8.51))
    ax.text(a1_dn_x + 0.10, ab1_y, '"Explore 15 candidates,\nmature & stress-test them"',
            ha="left", va="center", fontsize=6.9, fontweight="bold", color=fs.INK,
            linespacing=1.12, zorder=5)
    fs.arrow(ax, (a1_up_x, 8.51), (a1_up_x, u_y0 - 0.01))
    ax.text(a1_up_x + 0.10, ab1_y, "Trade-offs &\nPareto fronts",
            ha="left", va="center", fontsize=6.9, color=fs.LINE, linespacing=1.12, zorder=5)

    # ================================================================== DESIGN LOOP (LEVELS 2 & 3)
    d_y0, d_y1 = 6.44, 8.50
    ax.add_patch(FancyBboxPatch((X0, d_y0), W, d_y1 - d_y0,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                fc="#f7fafd", ec=AGENT_C, lw=1.15, ls=(0, (4, 3)), zorder=1))
    ax.text(X0 + 0.12, d_y1 - 0.052, "Design Loop", ha="left", va="top",
            fontsize=9.0, fontweight="bold", color=AGENT_C, zorder=3)
    ax.text(X0 + 1.08, d_y1 - 0.065,
            "Turns vision into concepts, domain models, hardware specs, and trade studies",
            ha="left", va="top", fontsize=7.5, color=fs.MUTED, zorder=3)

    # --- LEVEL 2: Design Engineer Orchestrator Agent + The Algorithm
    da_x0, da_y0, da_w, da_h = X0 + 0.12, 7.49, W - 0.24, 0.80
    ax.add_patch(FancyBboxPatch((da_x0, da_y0), da_w, da_h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=AGENT_F, ec=AGENT_C, lw=1.55, zorder=2))
    ax.text(da_x0 + 0.14, da_y0 + da_h - 0.09, "Design Engineer Orchestrator Agent",
            ha="left", va="top", fontsize=9.8, fontweight="bold", color=AGENT_C, zorder=4)
    ax.text(da_x0 + 0.14, da_y0 + da_h - 0.31,
            "Breaks product goals into candidate concepts and\n"
            "parametric studies, reads trade tables, and steers\n"
            "the next iteration without touching compute details.",
            ha="left", va="top", fontsize=7.4, color=fs.INK, linespacing=1.25, zorder=4)

    el_x0, el_y0, el_w, el_h = da_x0 + 3.44, da_y0 + 0.045, da_w - 3.53, da_h - 0.09
    ax.add_patch(FancyBboxPatch((el_x0, el_y0), el_w, el_h,
                                boxstyle="round,pad=0,rounding_size=0.065",
                                fc="white", ec=AGENT_C, lw=0.95, zorder=3))
    ax.text(el_x0 + 0.11, el_y0 + el_h - 0.036, "The Algorithm",
            ha="left", va="top", fontsize=7.55, fontweight="bold", color=AGENT_C, zorder=4)
    algo_steps = (
        "1. Make requirements less dumb\n"
        "2. Delete the part or step\n"
        "3. Simplify and optimize\n"
        "4. Accelerate cycle time\n"
        "5. Automate"
    )
    ax.text(el_x0 + 0.11, el_y0 + el_h - 0.17, algo_steps,
            ha="left", va="top", fontsize=6.4, color=fs.INK, linespacing=1.08, zorder=4)

    # --- LEVEL 3: Universal Design Subagents (Giant Pipe lands RIGHT HERE!)
    dsub_y0, dsub_y1 = 6.50, 7.24
    dcol_n, dcol_gap = 4, 0.12
    dgrid_x0 = X0 + 0.13
    dgrid_w = W - 0.30
    dcol_w = (dgrid_w - dcol_gap * (dcol_n - 1)) / dcol_n
    dcol_xs = [dgrid_x0 + i * (dcol_w + dcol_gap) for i in range(dcol_n)]
    dcol_cxs = [x + dcol_w / 2 for x in dcol_xs]

    # Clean non-crossing bus between Level 2 and Level 3
    dbus_y = 7.34
    up_x = X0 + W / 2 + 0.16
    dn_x = X0 + W / 2 - 0.16
    ax.plot([dn_x, dn_x], [da_y0 - 0.01, dbus_y], color=AGENT_C, lw=1.25, zorder=2)
    ax.plot([dcol_cxs[0], up_x - 0.055], [dbus_y, dbus_y], color=AGENT_C, lw=1.25, zorder=2)
    ax.plot([up_x + 0.055, dcol_cxs[-1]], [dbus_y, dbus_y], color=AGENT_C, lw=1.25, zorder=2)
    ax.text(dn_x - 0.09, (da_y0 + dbus_y) / 2 + 0.005, "Design tickets & studies",
            ha="right", va="center", fontsize=7.0, color=AGENT_C)
    ax.add_patch(FancyArrowPatch((up_x, dsub_y1 + 0.01), (up_x, da_y0 - 0.01),
                                 arrowstyle="-|>", mutation_scale=8.0, lw=1.2, color=fs.LINE,
                                 shrinkA=0, shrinkB=0, zorder=4))
    ax.text(up_x + 0.09, (da_y0 + dbus_y) / 2 + 0.005, "Designs, models & reports",
            ha="left", va="center", fontsize=7.0, color=fs.MUTED)
    for cx_col in dcol_cxs:
        ax.add_patch(FancyArrowPatch((cx_col, dbus_y), (cx_col, dsub_y1 + 0.008),
                                     arrowstyle="-|>", mutation_scale=7.5, lw=1.15,
                                     color=AGENT_C, shrinkA=0, shrinkB=0, zorder=3))

    ax.add_patch(FancyBboxPatch((X0 + 0.07, dsub_y0), W - 0.14, dsub_y1 - dsub_y0,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#edf4fc", ec=AGENT_C, lw=0.9, alpha=0.78, zorder=1))
    ax.text(dgrid_x0 + 0.02, dsub_y1 - 0.04, "Design Subagents", ha="left", va="top",
            fontsize=8.3, fontweight="bold", color=AGENT_C, zorder=3)
    ax.text(dgrid_x0 + 1.32, dsub_y1 - 0.05,
            "Domain engineers working on the product, not compute infrastructure",
            ha="left", va="top", fontsize=7.2, color=fs.MUTED, zorder=3)

    design_subagents = [
        ("Research & Concepts", "Surveys, datasheets\n& candidate concepts"),
        ("Physics & Sizing", "First-principles models\n& independent checks"),
        ("CAD & Schematics", "Parametric CAD, PCB\nlayouts & buy lists"),
        ("Studies & Reports", "Stress tests, figures\n& trade tables"),
    ]
    for x, (t, d) in zip(dcol_xs, design_subagents):
        draw_subagent_card(ax, x, dsub_y0 + 0.062, dcol_w, 0.495, t, d,
                           edge_c=DSUB_C, fill_c=DSUB_F, card_fc="white")

    # ================================================================== TRANSLUCENT BARRIER 2 (Engineering Computing)
    ab2_y = 6.19
    draw_translucent_barrier(
        ax, ab2_y, thickness=0.26, color=ORCH_C, label_x=X0 + 0.05,
        label_text="Engineering Computing Abstraction Boundary"
    )

    # ================================================================== COMPUTE LOOP OUTER FRAME (LEVELS 4, 5, 6, 7)
    c_y0, c_y1 = 0.52, 5.93
    ax.add_patch(FancyBboxPatch((X0, c_y0), W, c_y1 - c_y0,
                                boxstyle="round,pad=0,rounding_size=0.10",
                                fc="#fafbfc", ec="#b9c3ce", lw=1.05, ls=(0, (4, 3)), zorder=0))
    ax.text(X0 + 0.12, c_y1 - 0.055, "Compute Loop", ha="left", va="top",
            fontsize=9.0, fontweight="bold", color=ORCH_C, zorder=3)
    ax.text(X0 + 1.18, c_y1 - 0.068,
            "Autonomous orchestration, infrastructure & fleet",
            ha="left", va="top", fontsize=7.3, color=fs.MUTED, zorder=3)

    # Clean horizontal geometry inside Compute Loop:
    # Level 4 Compute Orchestrator: x = 1.33..5.47 (w = 4.14 in)
    # Level 5 Ephemeral Compute Subagents: x = 1.33..5.05 (w = 3.72 in) -> opens clean straight vertical lane at x = 5.26
    #   directly from Fan-Out, Queue & Watch (top-middle of Level 6) straight up into Compute Orchestrator!
    # Right Shared Stores stem (Runbook / Git Repository): x = 6.10..7.40 (w = 1.30 in)
    EX_X0, EX_W = X0 + 0.11, 4.14
    SUB_W = 3.72
    ST_X0, ST_W = X0 + 4.88, 1.30

    # ================================================================== SEAMLESS BACKWARDS-L YELLOW INFRASTRUCTURE BACKDROP
    l_x_left = X0 + 0.065
    l_x_right = X1 - 0.065
    l_x_stem = ST_X0 - 0.06
    l_y_bot = 1.84
    l_y_mid = 3.22
    l_y_top = 5.71
    backwards_l_verts = [
        (l_x_left, l_y_bot),
        (l_x_right, l_y_bot),
        (l_x_right, l_y_top),
        (l_x_stem, l_y_top),
        (l_x_stem, l_y_mid),
        (l_x_left, l_y_mid),
    ]
    ax.add_patch(Polygon(backwards_l_verts, closed=True,
                         fc="#fdf9ec", ec=STORE_C, lw=1.05, ls=(0, (4, 3)), zorder=1))
    ax.text(ST_X0 + ST_W / 2, l_y_top - 0.05, "Shared Stores", ha="center", va="top",
            fontsize=7.1, fontweight="bold", color=STORE_C, zorder=3)
    ax.text(EX_X0 + 0.04, l_y_mid - 0.048, "Compute Infrastructure", ha="left", va="top",
            fontsize=8.3, fontweight="bold", color=STORE_C, zorder=3)
    ax.text(EX_X0 + 1.60, l_y_mid - 0.060,
            "Persistent software & tooling built by subagents",
            ha="left", va="top", fontsize=6.85, color=fs.MUTED, zorder=3)

    # ================================================================== LEVEL 4: Compute Orchestrator (LEFT)
    co_x0, co_y0, co_w, co_h = EX_X0, 4.54, EX_W, 1.15
    co_cx, co_cy = co_x0 + co_w / 2, co_y0 + co_h / 2
    ax.add_patch(FancyBboxPatch((co_x0, co_y0), co_w, co_h,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=ORCH_F, ec=ORCH_C, lw=1.7, zorder=2))
    ax.text(co_x0 + 0.11, co_y0 + co_h - 0.075, "Compute Orchestrator",
            ha="left", va="top", fontsize=9.5, fontweight="bold", color=ORCH_C, zorder=4)
    ax.text(co_x0 + co_w - 0.10, co_y0 + co_h - 0.095,
            "Minimizes time × $/hr + spend · Never cuts scope",
            ha="right", va="top", fontsize=6.4, color=fs.MUTED, zorder=4)
    ax.text(co_x0 + 0.11, co_y0 + co_h - 0.255,
            "Bottleneck loop: relentlessly attack the bottleneck for high-fidelity answers",
            ha="left", va="top", fontsize=7.05, fontweight="bold", color=fs.INK, zorder=4)

    # Closed 4-column OODA loop inside Compute Orchestrator (clean centered label on the return track!)
    ooda_items = [
        ("Observe", "Telemetry, logs,\nerrors & cache hits"),
        ("Orient", "Find the one\nbinding bottleneck"),
        ("Decide", "Pick fix: code,\nhardware, or tuning"),
        ("Act", "Spin up subagent;\nship rolling fix"),
    ]
    ox0 = co_x0 + 0.09
    ow_tot = co_w - 0.18
    ogap = 0.175
    ocw = (ow_tot - ogap * 3) / 4
    oy0, och = co_y0 + 0.215, 0.495
    cell_cxs = []
    for i, (step, desc) in enumerate(ooda_items):
        cx_cell = ox0 + i * (ocw + ogap)
        cell_cxs.append(cx_cell + ocw / 2)
        ax.add_patch(FancyBboxPatch((cx_cell, oy0), ocw, och,
                                    boxstyle="round,pad=0,rounding_size=0.048",
                                    fc="white", ec=ORCH_C, lw=0.9, zorder=3))
        ax.text(cx_cell + 0.048, oy0 + och - 0.05, step, ha="left", va="top",
                fontsize=7.2, fontweight="bold", color=ORCH_C, zorder=4)
        ax.text(cx_cell + 0.048, oy0 + och - 0.20, desc, ha="left", va="top",
                fontsize=5.95, color=fs.MUTED, linespacing=1.18, zorder=4)
        if i < 3:
            ax.add_patch(FancyArrowPatch((cx_cell + ocw + 0.018, oy0 + och / 2),
                                         (cx_cell + ocw + ogap - 0.018, oy0 + och / 2),
                                         arrowstyle="-|>", mutation_scale=7.8, lw=1.15,
                                         color=ORCH_C, zorder=5))
    loop_y = co_y0 + 0.088
    ax.plot([cell_cxs[3], cell_cxs[3], cell_cxs[0], cell_cxs[0]],
            [oy0 - 0.005, loop_y, loop_y, oy0 - 0.055],
            color=ORCH_C, lw=1.15, solid_joinstyle="round", solid_capstyle="butt", zorder=4)
    ax.add_patch(FancyArrowPatch((cell_cxs[0], loop_y), (cell_cxs[0], oy0 - 0.004),
                                 arrowstyle="-|>", mutation_scale=7.8, lw=1.15,
                                 color=ORCH_C, shrinkA=0, shrinkB=0, zorder=5))
    ax.text((cell_cxs[0] + cell_cxs[3]) / 2, loop_y, " repeat continuously ",
            ha="center", va="center", fontsize=6.0, style="italic", color=ORCH_C,
            bbox=dict(fc=ORCH_F, ec="none", pad=0.6), zorder=6)

    # Contract arrows crossing Barrier 2 directly into Compute Orchestrator
    c_dn_x, c_up_x = 4.62, 5.04
    fs.arrow(ax, (c_dn_x, d_y0 - 0.01), (c_dn_x, co_y0 + co_h + 0.02))
    ax.text(c_dn_x - 0.10, ab2_y, "Questions\n& scope", ha="right", va="center",
            fontsize=7.0, color=fs.LINE, linespacing=1.12, zorder=5)
    fs.arrow(ax, (c_up_x, co_y0 + co_h + 0.02), (c_up_x, d_y0 - 0.01))
    ax.text(c_up_x + 0.10, ab2_y, "Answers &\nprovenance", ha="left", va="center",
            fontsize=7.0, color=fs.LINE, linespacing=1.12, zorder=5)

    # --- BACKWARDS-L STEM TOP (RIGHT OF LEVEL 4): RUNBOOK
    rb_y0, rb_h = 4.58, 0.92
    draw_store_card(
        ax, ST_X0, rb_y0, ST_W, rb_h, "runbook", "Runbook",
        "Launch commands,\nbenchmarks & limits.\nImproves every\nfuture request.",
        highlight=True,
    )
    corridor_cx = (co_x0 + co_w + l_x_stem) / 2
    draw_bidi_arrow(ax, (co_x0 + co_w + 0.03, co_cy), (ST_X0 - 0.03, co_cy), color=ORCH_C, lw=1.45)
    ax.text(corridor_cx, co_cy + 0.065, "Manages\n& improves",
            ha="center", va="bottom", fontsize=6.2, fontweight="bold", color=ORCH_C, linespacing=1.10)

    # ================================================================== LEVEL 5: Ephemeral Compute Subagents (LEFT)
    sub_y0, sub_y1 = 3.47, 4.21
    ax.add_patch(FancyBboxPatch((EX_X0, sub_y0), SUB_W, sub_y1 - sub_y0,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc="#eef8f8", ec=SUB_C, lw=1.1, zorder=1))
    ax.text(EX_X0 + 0.11, sub_y1 - 0.052, "Ephemeral Compute Subagents", ha="left", va="top",
            fontsize=8.1, fontweight="bold", color=SUB_C, zorder=3)
    ax.text(EX_X0 + SUB_W - 0.10, sub_y1 - 0.062, "Spin up · solve · close",
            ha="right", va="top", fontsize=6.7, fontweight="bold", color=fs.MUTED, zorder=3)

    n_bots = 6
    bot_xs = np.linspace(EX_X0 + 0.32, EX_X0 + SUB_W - 0.32, n_bots)
    bot_y = sub_y0 + 0.345
    for bx in bot_xs:
        ax.add_patch(FancyBboxPatch((bx - 0.155 + 0.028, bot_y - 0.11 - 0.024), 0.31, 0.22,
                                    boxstyle="round,pad=0,rounding_size=0.048",
                                    fc=SUB_F, ec=SUB_C, lw=0.7, alpha=0.55, zorder=2))
        ax.add_patch(FancyBboxPatch((bx - 0.155, bot_y - 0.11), 0.31, 0.22,
                                    boxstyle="round,pad=0,rounding_size=0.048",
                                    fc="white", ec=SUB_C, lw=1.05, zorder=3))
        draw_bot_glyph(ax, bx, bot_y - 0.012, scale=1.06, edge_c=SUB_C, fill_c=SUB_F)
    ax.text(EX_X0 + SUB_W / 2, sub_y0 + 0.060,
            "Isolated git worktrees: search solvers · port kernels · fix bugs · prove via tests",
            ha="center", va="bottom", fontsize=6.25, color=fs.MUTED, zorder=4)

    # Straight direct internal telemetry lane (x = 5.26): straight UP from Fan-Out, Queue & Watch into Compute Orchestrator!
    tel_x = EX_X0 + SUB_W + 0.21  # 5.26, cleanly right of Subagents (5.05) and directly under Compute Orchestrator (..5.47)!

    # Tickets DOWN (left) & Retrospective UP (center-right -> Compute Orchestrator AND seamless branch into Runbook!)
    tk_x = EX_X0 + SUB_W * 0.21
    fs.arrow(ax, (tk_x, co_y0 - 0.015), (tk_x, sub_y1 + 0.02))
    ax.text(tk_x + 0.09, (co_y0 + sub_y1) / 2, "Spin up on tickets\n(isolated worktrees)",
            ha="left", va="center", fontsize=6.8, color=fs.LINE, linespacing=1.12)

    ret_x = EX_X0 + SUB_W * 0.78
    ax.add_patch(FancyArrowPatch((ret_x, sub_y1 + 0.015), (ret_x, co_y0 - 0.015),
                                 arrowstyle="-|>", mutation_scale=11, lw=2.0, color=ORCH_C, zorder=5))
    ret_mid_y = (sub_y1 + co_y0) / 2
    rb_cx = ST_X0 + ST_W / 2
    # Clean schematic bridge break in horizontal Runbook branch around vertical tel_x shaft!
    ax.plot([ret_x, tel_x - 0.055], [ret_mid_y, ret_mid_y],
            color=ORCH_C, lw=1.45, solid_capstyle="butt", zorder=4)
    ax.plot([tel_x + 0.055, rb_cx, rb_cx], [ret_mid_y, ret_mid_y, rb_y0 - 0.06],
            color=ORCH_C, lw=1.45, solid_joinstyle="round", solid_capstyle="butt", zorder=4)
    ax.add_patch(FancyArrowPatch((rb_cx, ret_mid_y), (rb_cx, rb_y0 - 0.008),
                                 arrowstyle="-|>", mutation_scale=9.5, lw=1.45, color=ORCH_C,
                                 shrinkA=0, shrinkB=0, zorder=5))
    ax.text(ret_x - 0.09, ret_mid_y, "Retrospective &\nself-improvement",
            ha="right", va="center", fontsize=6.8, fontweight="bold", color=ORCH_C, linespacing=1.12)
    ax.text((tel_x + l_x_stem) / 2, ret_mid_y - 0.032, "Updates runbook",
            ha="center", va="top", fontsize=5.8, style="italic", color=ORCH_C)

    # --- BACKWARDS-L STEM LOWER (RIGHT OF LEVEL 5): GIT REPOSITORY
    git_y0, git_h = 3.47, 0.76
    draw_store_card(
        ax, ST_X0, git_y0, ST_W, git_h, "repo", "Git Repository",
        "Branches, worktrees,\npassing commits &\ninstant rollback.",
    )
    git_cy = git_y0 + git_h / 2
    # Clean schematic bridge break on Pull & commit arrow around the straight vertical telemetry shaft at tel_x!
    ax.add_patch(FancyArrowPatch((tel_x - 0.055, git_cy), (EX_X0 + SUB_W + 0.025, git_cy),
                                 arrowstyle="-|>", mutation_scale=7.5, lw=1.25, color=STORE_C,
                                 shrinkA=0, shrinkB=0, zorder=5))
    ax.add_patch(FancyArrowPatch((tel_x + 0.055, git_cy), (ST_X0 - 0.025, git_cy),
                                 arrowstyle="-|>", mutation_scale=7.5, lw=1.25, color=STORE_C,
                                 shrinkA=0, shrinkB=0, zorder=5))
    ax.text((tel_x + l_x_stem) / 2, git_cy + 0.065, "Pull &\ncommit",
            ha="center", va="bottom", fontsize=6.2, color=STORE_C, linespacing=1.10)

    # ================================================================== LEVEL 6: Compute Infrastructure (3 x 2 = 6-card grid!)
    for fx, lbl in ((EX_X0 + SUB_W * 0.22, "Build, optimize & maintain"),
                    (EX_X0 + SUB_W * 0.74, "Profile & inspect")):
        draw_bidi_arrow(ax, (fx, sub_y0 - 0.012), (fx, l_y_mid + 0.012), color=STORE_C, lw=1.2, ms=6.8)
        ax.text(fx + 0.08, (sub_y0 + l_y_mid) / 2, lbl, ha="left", va="center",
                fontsize=6.6, color=STORE_C)

    inf_x0, inf_w = X0 + 0.14, (l_x_right - 0.08) - (X0 + 0.14)  # ~6.05 in wide!
    r6_h = 0.515

    # Top row of Level 6 (3 equal cards): Regression Suite | Fan-Out, Queue & Watch | Live Corrections & Profilers
    r6a_gap = 0.12
    r6a_w = (inf_w - 2 * r6a_gap) / 3
    r6a_xs = [inf_x0 + i * (r6a_w + r6a_gap) for i in range(3)]
    r6a_y = 2.50
    draw_store_card(
        ax, r6a_xs[0], r6a_y, r6a_w, r6_h, "tests", "Regression Suite",
        "Reference answers, tolerances\n& gate for every release",
    )
    draw_store_card(
        ax, r6a_xs[1], r6a_y, r6a_w, r6_h, "queue", "Fan-Out, Queue & Watch",
        "Adaptive chunking, retries,\ncircuit breakers & telemetry",
    )
    draw_store_card(
        ax, r6a_xs[2], r6a_y, r6a_w, r6_h, "livefix", "Live Fixes & Profilers",
        "Rolling updates, correction\nqueues, checkpoints & profiles",
    )

    # Bottom row of Level 6 (3 cards): Drivers, Staging & Deployers (left) | Solvers & Wrappers (middle) | Content Cache & Roll-Up (smaller, right!)
    r6b_gap = 0.12
    w_drv = 2.04
    w_sol = 1.91
    w_cc = inf_w - w_drv - w_sol - 2 * r6b_gap  # ~1.86 in (compact, right-aligned, generous padding!)
    r6b_xs = [inf_x0, inf_x0 + w_drv + r6b_gap, inf_x0 + w_drv + w_sol + 2 * r6b_gap]
    r6b_y = 1.91
    draw_store_card(
        ax, r6b_xs[0], r6b_y, w_drv, r6_h, "drivers", "Drivers, Staging & Deployers",
        "Cloud drivers, container images,\ndata staging & auto-teardown",
    )
    draw_store_card(
        ax, r6b_xs[1], r6b_y, w_sol, r6_h, "solvers", "Solvers & Wrappers",
        "Compiled C++/Fortran/CUDA\npackages, GPU ports & kernels",
    )
    draw_store_card(
        ax, r6b_xs[2], r6b_y, w_cc, r6_h, "cache", "Content Cache & Roll-Up",
        "Fingerprinted keys, stage\nreuse & streaming roll-ups",
    )

    # ================================================================== STRAIGHT INTERNAL TELEMETRY LINE (Fan-Out, Queue & Watch -> Compute Orchestrator!)
    ax.plot([tel_x, tel_x], [r6a_y + r6_h + 0.01, co_y0 - 0.055],
            color=PIPE_C, lw=1.35, ls=(0, (3, 2)), solid_capstyle="butt", zorder=6)
    ax.add_patch(FancyArrowPatch((tel_x, co_y0 - 0.07), (tel_x, co_y0 - 0.006),
                                 arrowstyle="-|>", mutation_scale=8.2, lw=1.35, color=PIPE_C,
                                 shrinkA=0, shrinkB=0, zorder=7))
    ax.text((tel_x + l_x_stem) / 2, 3.55, "Telemetry\n& alerts",
            ha="center", va="center", fontsize=6.05, style="italic", color=PIPE_TXT, linespacing=1.10, zorder=7)

    # ================================================================== LEVEL 7: Machines (User's Machine MacBook + 80% Rented Cloud Fleet)
    m_y0, m_y1 = 0.57, 1.50
    loc_x0, loc_w = X0 + 0.13, 1.09
    ax.add_patch(FancyBboxPatch((loc_x0, m_y0), loc_w, m_y1 - m_y0,
                                boxstyle="round,pad=0,rounding_size=0.075",
                                fc="#eef8f1", ec=MACH_C, lw=1.2, zorder=2))
    ax.text(loc_x0 + loc_w / 2, m_y1 - 0.052, "User's Machine", ha="center", va="top",
            fontsize=7.6, fontweight="bold", color=MACH_C, zorder=4)
    draw_macbook(ax, loc_x0 + loc_w / 2, m_y0 + 0.41)
    ax.text(loc_x0 + loc_w / 2, m_y0 + 0.045, "guard.py · 20% reserve",
            ha="center", va="bottom", fontsize=6.0, color=fs.MUTED, zorder=4)

    cld_x0 = loc_x0 + loc_w + 0.13
    cld_w = (X1 - 0.11) - cld_x0
    ax.add_patch(FancyBboxPatch((cld_x0, m_y0), cld_w, m_y1 - m_y0,
                                boxstyle="round,pad=0,rounding_size=0.075",
                                fc="#eef8f1", ec=MACH_C, lw=1.3, zorder=2))
    ax.text(cld_x0 + 0.10, m_y1 - 0.050, "Rented Cloud Fleet & Storage", ha="left", va="top",
            fontsize=8.1, fontweight="bold", color=MACH_C, zorder=4)
    ax.text(cld_x0 + cld_w - 0.10, m_y1 - 0.058, "Modal, AWS · spot & on-demand · auto-teardown",
            ha="right", va="top", fontsize=6.6, color=fs.MUTED, zorder=4)

    block_y0 = m_y0 + 0.185

    gpu_x0 = cld_x0 + 0.10
    gpu_w = 0.43
    for i in range(2):
        draw_gpu_block(ax, gpu_x0 + i * (gpu_w + 0.065), block_y0 + 0.03, gpu_w, 0.46)
    ax.text(gpu_x0 + gpu_w + 0.032, m_y0 + 0.045, "Heavy GPUs", ha="center", va="bottom",
            fontsize=6.3, fontweight="bold", color=ORCH_C, zorder=5)

    con_x0 = gpu_x0 + 2 * gpu_w + 0.18
    con_w, con_h = 0.33, 0.225
    for r in range(2):
        for c in range(3):
            draw_container_block(ax, con_x0 + c * (con_w + 0.045), block_y0 + 0.015 + r * (con_h + 0.045),
                                 con_w, con_h)
    ax.text(con_x0 + 1.5 * con_w + 0.045, m_y0 + 0.045, "Containers / VMs", ha="center", va="bottom",
            fontsize=6.3, color=MACH_C, fontweight="bold", zorder=5)

    sw_x0 = con_x0 + 3 * (con_w + 0.045) + 0.11
    sw_cols, sw_rows = 8, 5
    sw_sq_w, sw_sq_h = 0.120, 0.082
    sw_gx, sw_gy = 0.030, 0.021
    for r in range(sw_rows):
        for c in range(sw_cols):
            ax.add_patch(Rectangle(
                (sw_x0 + c * (sw_sq_w + sw_gx), block_y0 + 0.01 + r * (sw_sq_h + sw_gy)),
                sw_sq_w, sw_sq_h, fc="#ccebd6", ec=MACH_C, lw=0.6, zorder=4
            ))
    sw_tot_w = sw_cols * sw_sq_w + (sw_cols - 1) * sw_gx
    ax.text(sw_x0 + sw_tot_w / 2, m_y0 + 0.045, "100s–1,000s of workers", ha="center", va="bottom",
            fontsize=6.3, color=MACH_C, fontweight="bold", zorder=5)

    ds_x0 = sw_x0 + sw_tot_w + 0.13
    ds_w = (cld_x0 + cld_w - 0.09) - ds_x0
    draw_cloud_datastore_icons(ax, ds_x0, m_y0 + 0.145, ds_w, 0.58)
    ax.text(ds_x0 + ds_w / 2, m_y0 + 0.045, "Cloud Data Stores", ha="center", va="bottom",
            fontsize=6.3, fontweight="bold", color=AGENT_C, zorder=5)

    # --- FLOWCHART CONNECTIONS BETWEEN LEVEL 6 AND LEVEL 7 ---
    loc_dep_x = loc_x0 + loc_w * 0.50
    cld_dep_x = cld_x0 + 0.48
    fs.arrow(ax, (loc_dep_x, r6b_y - 0.012), (loc_dep_x, m_y1 + 0.018))
    fs.arrow(ax, (cld_dep_x, r6b_y - 0.012), (cld_dep_x, m_y1 + 0.018))
    ax.text((loc_dep_x + cld_dep_x) / 2, (l_y_bot + m_y1) / 2, "Deploy, stage\n& launch",
            ha="center", va="center", fontsize=6.7, color=fs.LINE, linespacing=1.10)

    reg_x = r6b_xs[1] + w_sol * 0.42
    draw_bidi_arrow(ax, (reg_x, l_y_bot - 0.012), (reg_x, m_y1 + 0.018), color=STORE_C, lw=1.2, ms=7.2)
    ax.text(reg_x + 0.08, (l_y_bot + m_y1) / 2, "Regression\n& solver runs",
            ha="left", va="center", fontsize=6.5, color=STORE_C, linespacing=1.10)

    cc_cx = r6b_xs[2] + w_cc * 0.56
    draw_fat_vertical_arrow(ax, cc_cx, m_y1 + 0.012, r6b_y - 0.012,
                            shaft_w=0.24, head_w=0.42, head_h=0.115,
                            fc="#d6efe0", ec=MACH_C)
    ax.text(cc_cx - 0.25, (l_y_bot + m_y1) / 2,
            "Millions of\nresults",
            ha="right", va="center", fontsize=7.0, fontweight="bold", color=MACH_C, linespacing=1.10)

    # ================================================================== BIG GIANT MERGED PIPE (Neutral Cool Slate)
    pipe_y_fleet = m_y0 + (m_y1 - m_y0) / 2
    pipe_y_cache = r6b_y + r6_h / 2
    pipe_y_end = (dsub_y0 + dsub_y1) / 2
    draw_giant_merged_pipe(
        ax,
        x_fleet=cld_x0 + cld_w + 0.01, y_fleet=pipe_y_fleet,
        x_cache=r6b_xs[2] + w_cc + 0.01, y_cache=pipe_y_cache,
        pipe_x=PIPE_X, y_end=pipe_y_end, x_end=X1 - 0.05,
        pipe_w=PIPE_W, fc=PIPE_F, ec=PIPE_C,
    )
    ax.text(PIPE_X, (pipe_y_cache + pipe_y_end) / 2,
            "High-volume engineering data: simulations, sweeps & roll-ups",
            ha="center", va="center", rotation=90, fontsize=7.7,
            fontweight="bold", color=PIPE_TXT, zorder=8)

    # ================================================================== LEFT ABSTRACTION LEVEL RAIL (Factual Levels 1–7)
    tiers = [
        ((u_y0 + u_y1) / 2 - 0.02, 1, "User", USER_C, USER_F),
        (da_y0 + da_h / 2, 2, "Design\norchestrator", AGENT_C, AGENT_F),
        ((dsub_y0 + dsub_y1) / 2, 3, "Design\nsubagents", DSUB_C, DSUB_F),
        (co_cy, 4, "Compute\norchestrator", ORCH_C, ORCH_F),
        ((sub_y0 + sub_y1) / 2, 5, "Compute\nsubagents", SUB_C, SUB_F),
        ((l_y_bot + l_y_mid) / 2, 6, "Compute\ninfrastructure", STORE_C, STORE_F),
        ((m_y0 + m_y1) / 2 + 0.04, 7, "Compute\nhardware", MACH_C, MACH_F),
    ]
    draw_abstraction_rail(ax, tiers)

    # ================================================================== TITLE, BYLINE, PRINT-SAFE STAMP
    t_title = fig.text(0.5, 1 - 0.44 / HEIGHT, "Seven Levels of Engineering Abstraction",
                       ha="center", va="center", fontsize=15.5, fontweight="bold", color=fs.INK)
    t_title.set_gid("title")
    t_by = fig.text(0.5, 1 - 0.74 / HEIGHT,
                    "How AI agents raise the level of abstraction and multiply the leverage a single engineer can wield",
                    ha="center", va="center", fontsize=10.6, color=fs.MUTED)
    t_by.set_gid("byline")

    fig.text(0.30 / fs.WIDTH, 0.28 / HEIGHT, "© 2026 Russell Newman · russellnewman.com",
             ha="left", va="bottom", fontsize=fs.T_FOOT, color=fs.STAMP).set_gid("footer")
    fig.text(1 - 0.30 / fs.WIDTH, 0.28 / HEIGHT, f"Figure V{VERSION}",
             ha="right", va="bottom", fontsize=fs.T_FOOT, color=fs.STAMP).set_gid("footer")
    fig._fs_stamped = True
    fig._fs_basis = False

    problems = fs.save(fig, HERE / "compute-orchestra", tall=True)
    fig.savefig(HERE / "compute-orchestra.pdf")
    return problems


if __name__ == "__main__":
    main()
