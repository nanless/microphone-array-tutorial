# -*- coding: utf-8 -*-
"""New pedagogical conceptual diagrams — Part 1 (fig88–fig101).

Self-contained publication-grade matplotlib builders for Chapters 00–08.
Zero imports from ``scripts/make_figures.py`` so conceptual figures stay
decoupled from numerical-report SHA chains.

Usage (from repository root):
    .venv/bin/python scripts/concept_figures_part1.py
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
    Wedge,
)
import matplotlib.pyplot as plt
import numpy as np

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        FS_SUP,
        FS_TITLE,
        GREEN,
        GRID,
        INK,
        MAX_FIGURE_WIDTH,
        MUTED,
        PAPER_BG,
        PURPLE,
        RED,
        TINT_AMBER,
        TINT_BLUE,
        TINT_GREEN,
        TINT_NEUTRAL,
        TINT_PURPLE,
        TINT_RED,
        apply_book_style,
        save_book_figure,
        set_clean_suptitle,
    )
except ModuleNotFoundError:
    from plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        FS_SUP,
        FS_TITLE,
        GREEN,
        GRID,
        INK,
        MAX_FIGURE_WIDTH,
        MUTED,
        PAPER_BG,
        PURPLE,
        RED,
        TINT_AMBER,
        TINT_BLUE,
        TINT_GREEN,
        TINT_NEUTRAL,
        TINT_PURPLE,
        TINT_RED,
        apply_book_style,
        save_book_figure,
        set_clean_suptitle,
    )

# ---------------------------------------------------------------------------
# Unified warm academic palette (reused from scripts/plot_style.py)
# ---------------------------------------------------------------------------
C_MAIN = INK
C_BLUE = BLUE
C_RED = RED
C_GREEN = GREEN
C_ORANGE = AMBER
C_PURPLE = PURPLE
C_BG_CARD = PAPER_BG
C_AXES_BG = AXES_BG
C_GRID = GRID
C_MUTED = MUTED
C_BORDER = BORDER

TINT_ORANGE = TINT_AMBER
TINT_GRAY = TINT_NEUTRAL


def apply_style() -> None:
    """Apply the unified warm academic rcParams from plot_style."""
    apply_book_style("zh")


apply_style()

# ---------------------------------------------------------------------------
# Reusable low-level drawing helpers
# ---------------------------------------------------------------------------


def _card(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str = "",
    *,
    fc: str = C_BG_CARD,
    ec: str = C_BLUE,
    tc: str = C_MAIN,
    fontsize: float = 10.2,
    lw: float = 1.25,
    ls: str = "-",
    radius: float = 0.08,
    fontweight: str = "normal",
    linespacing: float = 1.24,
    zorder: int = 3,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    """Draw a rounded card centered at (cx, cy) with optional centered text."""
    patch = FancyBboxPatch(
        (cx - w / 2.0, cy - h / 2.0),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(patch)
    if text:
        ax.text(
            cx,
            cy,
            text,
            ha="center",
            va="center",
            color=tc,
            fontsize=fontsize,
            fontweight=fontweight,
            linespacing=linespacing,
            zorder=zorder + 1,
        )
    return patch


def _arrow(
    ax: plt.Axes,
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    color: str = C_MAIN,
    lw: float = 1.4,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    ms: float = 11.0,
    zorder: int = 4,
    alpha: float = 1.0,
) -> FancyArrowPatch:
    """Draw a crisp vector arrow from p1 to p2."""
    arr = FancyArrowPatch(
        p1,
        p2,
        arrowstyle=style,
        mutation_scale=ms,
        color=color,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        connectionstyle=f"arc3,rad={rad}",
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _ortho_projector(cam_vec: tuple[float, float, float]):
    """Build a right-handed 3D -> 2D orthographic projection helper."""
    v = np.asarray(cam_vec, dtype=float)
    v = v / np.linalg.norm(v)
    look = -v
    up_world = np.array([0.0, 0.0, 1.0])
    e_right = np.cross(look, up_world)
    e_right = e_right / np.linalg.norm(e_right)
    e_up = np.cross(e_right, look)

    def proj(pt) -> tuple[float, float]:
        p = np.asarray(pt, dtype=float)
        return float(np.dot(p, e_right)), float(np.dot(p, e_up))

    def depth(pt) -> float:
        p = np.asarray(pt, dtype=float)
        return float(np.dot(p, v))

    return proj, depth


def _draw_person_icon(ax: plt.Axes, cx: float, cy: float, color: str, scale: float = 1.0) -> None:
    """Draw a clean minimalist talker silhouette (head + shoulders)."""
    head = Circle((cx, cy + 0.19 * scale), 0.14 * scale, facecolor=color, edgecolor="white", lw=1.0, zorder=5)
    body = Wedge(
        (cx, cy - 0.22 * scale),
        0.27 * scale,
        0,
        180,
        facecolor=color,
        edgecolor="white",
        lw=1.0,
        zorder=5,
    )
    ax.add_patch(body)
    ax.add_patch(head)


def _finalize(fig: plt.Figure) -> plt.Figure:
    """Apply warm-paper canvas fill, spine cleanup, and width bounds."""
    fig.patch.set_facecolor(PAPER_BG)
    fig.patch.set_edgecolor(PAPER_BG)
    w, h = fig.get_size_inches()
    if w > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, h * MAX_FIGURE_WIDTH / w)
    for ax in fig.axes:
        if ax.axison:
            ax.set_facecolor(AXES_BG)
            has_mesh = any(c.__class__.__name__ in ("QuadMesh", "QuadContourSet") for c in ax.collections)
            if not has_mesh and len(ax.images) == 0:
                if "top" in ax.spines:
                    ax.spines["top"].set_visible(False)
                if "right" in ax.spines and ax.yaxis.get_label_position() != "right":
                    ax.spines["right"].set_visible(False)
    return fig


# ---------------------------------------------------------------------------
# fig88: 3D Spherical Coordinates & SO(3) Rigid Rotation (Ch 00 §0.1)
# ---------------------------------------------------------------------------


def fig88_spherical_coords_so3() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.35), gridspec_kw={"width_ratios": [1.05, 1.05]})
    set_clean_suptitle(fig, "三维球面坐标系与刚体姿态预览", y=0.98)

    proj_a, depth_a = _ortho_projector((0.36, 0.85, 0.38))
    proj_b, depth_b = _ortho_projector((0.54, 0.76, 0.36))

    # --- Panel (a): Book spherical reference frame ---
    ax = axes[0]
    ax.set_title("(a) 本书平面阵球面参考系", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-1.90, 1.66)
    ax.set_ylim(-1.48, 1.24)
    ax.set_aspect("equal")
    ax.axis("off")

    # Translucent unit sphere
    sphere = Circle((0, 0), 1.0, facecolor="#F5F8FB", edgecolor="#BCC8D4", linewidth=1.2, zorder=1)
    ax.add_patch(sphere)

    # Equator circle (front solid, back dashed)
    ang = np.linspace(0, 2 * np.pi, 200)
    eq_pts = np.stack([np.cos(ang), np.sin(ang), np.zeros_like(ang)], axis=-1)
    eq_xy = np.array([proj_a(p) for p in eq_pts])
    eq_front = np.array([depth_a(p) >= 0 for p in eq_pts])
    for mask, ls, alpha in ((eq_front, "-", 0.65), (~eq_front, "--", 0.35)):
        pts = eq_xy.copy()
        pts[~mask] = np.nan
        ax.plot(pts[:, 0], pts[:, 1], color="#6E7F91", lw=1.0, ls=ls, alpha=alpha, zorder=2)

    # Coordinate axes (+x array axis, +y broadside 0 deg, +z up)
    o = proj_a((0, 0, 0))
    px = proj_a((1.24, 0, 0))
    py = proj_a((0, 1.24, 0))
    pz = proj_a((0, 0, 1.20))
    for neg in ((-0.75, 0, 0), (0, -0.75, 0)):
        pn = proj_a(neg)
        ax.plot([o[0], pn[0]], [o[1], pn[1]], color="#B0B8C0", lw=0.85, ls=":", zorder=2)

    _arrow(ax, o, px, color=C_MAIN, lw=1.35, ms=10.5, zorder=4)
    _arrow(ax, o, py, color=C_MAIN, lw=1.35, ms=10.5, zorder=4)
    _arrow(ax, o, pz, color=C_MAIN, lw=1.35, ms=10.5, zorder=4)

    # Compact 4-mic linear array dots along x-axis (well inside the elevation arc radius)
    for xm in (-0.30, -0.10, 0.10, 0.30):
        mx, my = proj_a((xm, 0, 0))
        ax.scatter([mx], [my], s=24, color=C_BLUE, edgecolor="white", lw=0.7, zorder=6)

    ax.text(px[0] - 0.10, px[1] - 0.13, "阵列轴 $+x$", ha="right", va="top", fontsize=10.0, color=C_MAIN)
    ax.text(
        py[0] + 0.14,
        py[1] - 0.14,
        "正横 $0^\\circ$ ($+y$)",
        ha="center",
        va="top",
        fontsize=10.0,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.06", fc=PAPER_BG, ec="none", alpha=0.88),
        zorder=6,
    )
    ax.text(pz[0] + 0.08, pz[1] + 0.01, "天顶 $+z$", ha="left", va="center", fontsize=10.0, color=C_MAIN)

    # Choose theta_book = 58 deg and el = 40 deg with r_el = 0.68 so green phi_el arc stays well clear of +x mic dots
    th = math.radians(58.0)
    el = math.radians(40.0)
    u3 = np.array([math.cos(el) * math.sin(th), math.cos(el) * math.cos(th), math.sin(el)])
    uxy3 = np.array([math.cos(el) * math.sin(th), math.cos(el) * math.cos(th), 0.0])
    ueq3 = np.array([math.sin(th), math.cos(th), 0.0])

    pu = proj_a(u3)
    puxy = proj_a(uxy3)
    pueq = proj_a(ueq3)

    # Meridian arc from equator up to +z
    mer_el = np.linspace(0, np.pi / 2, 50)
    mer_xy = np.array([
        proj_a((math.cos(e) * math.sin(th), math.cos(e) * math.cos(th), math.sin(e)))
        for e in mer_el
    ])
    ax.plot(mer_xy[:, 0], mer_xy[:, 1], color=C_BLUE, lw=0.95, ls="--", alpha=0.55, zorder=2)

    # Projection drop lines
    ax.plot([o[0], pueq[0]], [o[1], pueq[1]], color=C_MUTED, lw=1.0, ls="--", zorder=3)
    ax.plot([pu[0], puxy[0]], [pu[1], puxy[1]], color=C_MUTED, lw=1.0, ls="--", zorder=3)

    # Azimuth arc theta_book: from +y toward +x (clockwise from above)
    t_arc = np.linspace(0.0, th, 40)
    az_xy = np.array([proj_a((0.48 * math.sin(a), 0.48 * math.cos(a), 0.0)) for a in t_arc])
    ax.plot(az_xy[:, 0], az_xy[:, 1], color=C_BLUE, lw=1.8, zorder=5)
    _arrow(ax, tuple(az_xy[-3]), tuple(az_xy[-1]), color=C_BLUE, lw=1.4, ms=9, zorder=5)
    az_mid = proj_a((0.64 * math.sin(0.42 * th), 0.64 * math.cos(0.42 * th), 0.0))
    ax.text(az_mid[0] + 0.06, az_mid[1] - 0.12, r"$\theta_{\mathrm{book}}$", fontsize=10.8, color=C_BLUE, fontweight="semibold", ha="center", va="top")

    # Elevation arc phi_el: from horizontal plane up to u at radius 0.68 (clear of all +x mic dots!)
    e_arc = np.linspace(0.0, el, 36)
    el_xy = np.array([
        proj_a((0.68 * math.cos(e) * math.sin(th), 0.68 * math.cos(e) * math.cos(th), 0.68 * math.sin(e)))
        for e in e_arc
    ])
    ax.plot(el_xy[:, 0], el_xy[:, 1], color=C_GREEN, lw=1.8, zorder=5)
    _arrow(ax, tuple(el_xy[-3]), tuple(el_xy[-1]), color=C_GREEN, lw=1.4, ms=9, zorder=5)
    el_mid = proj_a((0.86 * math.cos(0.46 * el) * math.sin(th), 0.86 * math.cos(0.46 * el) * math.cos(th), 0.86 * math.sin(0.46 * el)))
    ax.text(
        el_mid[0] - 0.08,
        el_mid[1] + 0.02,
        r"$\phi_{\mathrm{el}}$",
        fontsize=10.8,
        color=C_GREEN,
        fontweight="semibold",
        ha="right",
        va="center",
        bbox=dict(boxstyle="round,pad=0.08", fc=PAPER_BG, ec="none", alpha=0.88),
        zorder=6,
    )

    # Unit vector arrow u
    _arrow(ax, o, pu, color=C_RED, lw=2.2, ms=12.5, zorder=6)
    ax.scatter([pu[0]], [pu[1]], s=34, color=C_RED, zorder=7)
    ax.text(
        pu[0] - 0.06,
        pu[1] + 0.09,
        r"$\vec{u}$（声源方向）",
        fontsize=10.2,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.10", fc=PAPER_BG, ec="none", alpha=0.86),
    )

    _card(
        ax,
        -0.12,
        -1.26,
        3.28,
        0.34,
        r"$\theta_{\mathrm{book}}$ 从 $+y$ 向 $+x$ 顺时针；$\phi_{\mathrm{el}}$ 离水平面向上",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=0.95,
        radius=0.06,
    )

    # --- Panel (b): Pure 3D geometric yaw/pitch/roll orientation preview (Aerospace/AmbiX +x_A forward) ---
    ax = axes[1]
    ax.set_title(r"(b) 刚体姿态旋转：阵列系 $A \to$ 世界系 $W$", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-1.72, 1.72)
    ax.set_ylim(-1.48, 1.24)
    ax.set_aspect("equal")
    ax.axis("off")

    o_b = proj_b((0, 0, 0))
    # World frame W (muted dashed)
    wx = proj_b((1.06, 0, 0))
    wy = proj_b((0, 1.06, 0))
    wz = proj_b((0, 0, 1.06))
    _arrow(ax, o_b, wx, color="#838C96", lw=1.25, ls="--", ms=10, zorder=3)
    _arrow(ax, o_b, wy, color="#838C96", lw=1.25, ls="--", ms=10, zorder=3)
    _arrow(ax, o_b, wz, color="#838C96", lw=1.25, ls="--", ms=10, zorder=3)
    ax.text(wx[0] - 0.06, wx[1] - 0.08, r"$\hat{x}_{\mathrm{W}}$", fontsize=10.2, color=C_MUTED, ha="right", va="top")
    ax.text(wy[0] + 0.06, wy[1] + 0.03, r"$\hat{y}_{\mathrm{W}}$", fontsize=10.2, color=C_MUTED, ha="left", va="bottom")
    ax.text(wz[0] - 0.06, wz[1] + 0.04, r"$\hat{z}_{\mathrm{W}}$", fontsize=10.2, color=C_MUTED, ha="right", va="bottom")

    # Clean distinct 3D orientation separating all 3 axes nicely on screen
    yaw, pitch, roll = math.radians(12.0), math.radians(-24.0), math.radians(-22.0)
    Rz = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
    Ry = np.array([[math.cos(pitch), 0, math.sin(pitch)], [0, 1, 0], [-math.sin(pitch), 0, math.cos(pitch)]])
    Rx = np.array([[1, 0, 0], [0, math.cos(roll), -math.sin(roll)], [0, math.sin(roll), math.cos(roll)]])
    R_wa = Rz @ Ry @ Rx

    # Tilted broadside array PCB facing +x_A (forward) with 4 mics along lateral y_A axis + forward nose chevron
    board_local = np.array([
        [-0.18, -0.46, 0.0],
        [0.18, -0.46, 0.0],
        [0.18, -0.11, 0.0],
        [0.38, 0.0, 0.0],
        [0.18, 0.11, 0.0],
        [0.18, 0.46, 0.0],
        [-0.18, 0.46, 0.0],
    ])
    board_2d = np.array([proj_b(R_wa @ p) for p in board_local])
    ax.add_patch(Polygon(board_2d, closed=True, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.15, alpha=0.86, zorder=2))
    for ym in (-0.33, -0.11, 0.11, 0.33):
        mp = proj_b(R_wa @ np.array([0.04, ym, 0.0]))
        ax.scatter([mp[0]], [mp[1]], s=24, color=C_BLUE, edgecolor="white", lw=0.7, zorder=7)

    # Rotated Array frame axes (bold solid: +x_A forward, +y_A left, +z_A up)
    ex_a = R_wa[:, 0]
    ey_a = R_wa[:, 1]
    ez_a = R_wa[:, 2]
    ax_p = proj_b(1.22 * ex_a)
    ay_p = proj_b(1.18 * ey_a)
    az_p = proj_b(1.16 * ez_a)
    _arrow(ax, o_b, ax_p, color=C_BLUE, lw=2.0, ms=11.5, zorder=5)
    _arrow(ax, o_b, ay_p, color=C_GREEN, lw=2.0, ms=11.5, zorder=5)
    _arrow(ax, o_b, az_p, color=C_RED, lw=2.0, ms=11.5, zorder=5)

    ax.text(ax_p[0] - 0.06, ax_p[1] - 0.03, r"$\hat{x}_{\mathrm{A}}$" + "\n（前向）", fontsize=9.8, color=C_BLUE, fontweight="semibold", ha="right", va="center", linespacing=1.1)
    ax.text(ay_p[0] + 0.05, ay_p[1] - 0.07, r"$\hat{y}_{\mathrm{A}}$（左）", fontsize=9.8, color=C_GREEN, fontweight="semibold", ha="left", va="top")
    ax.text(az_p[0] + 0.06, az_p[1] + 0.05, r"$\hat{z}_{\mathrm{A}}$（上）", fontsize=9.8, color=C_RED, fontweight="semibold", ha="left", va="bottom")

    # 3D-projected right-handed circular rotation arcs tightly circling z_A (Yaw), y_A (Pitch), x_A (Roll)
    def _draw_axis_ring(u_ax, v1, v2, d_along: float, radius: float, color: str) -> tuple[float, float]:
        t_probe = np.linspace(0.0, 2.0 * np.pi, 120)
        d_probe = np.array([depth_b(math.cos(t) * v1 + math.sin(t) * v2) for t in t_probe])
        t_back = float(t_probe[int(np.argmin(d_probe))])
        t_arc = np.linspace(t_back + 0.62, t_back + 2.0 * np.pi - 0.62, 64)
        ring_3d = [d_along * u_ax + radius * (math.cos(t) * v1 + math.sin(t) * v2) for t in t_arc]
        ring_2d = np.array([proj_b(p) for p in ring_3d])
        c_depth = depth_b(d_along * u_ax)
        front = np.array([depth_b(p) >= c_depth for p in ring_3d])
        for mask, zo, alp in ((~front, 4, 0.72), (front, 6, 0.98)):
            seg = ring_2d.copy()
            seg[~mask] = np.nan
            ax.plot(seg[:, 0], seg[:, 1], color=color, lw=1.55, alpha=alp, zorder=zo)
        _arrow(ax, tuple(ring_2d[-3]), tuple(ring_2d[-1]), color=color, lw=1.45, ms=8.5, zorder=6)
        return proj_b(d_along * u_ax)

    c_yaw = _draw_axis_ring(ez_a, ex_a, ey_a, d_along=0.78, radius=0.22, color=C_RED)
    ax.text(c_yaw[0] + 0.28, c_yaw[1] - 0.04, "偏航 (Yaw)", fontsize=9.6, color=C_RED, ha="left", va="center")

    c_pitch = _draw_axis_ring(ey_a, ez_a, ex_a, d_along=0.80, radius=0.21, color=C_GREEN)
    ax.text(c_pitch[0] + 0.25, c_pitch[1] - 0.02, "俯仰\n(Pitch)", fontsize=9.5, color=C_GREEN, ha="left", va="center", linespacing=1.15)

    c_roll = _draw_axis_ring(ex_a, ey_a, ez_a, d_along=0.82, radius=0.21, color=C_BLUE)
    ax.text(c_roll[0] - 0.02, c_roll[1] + 0.28, "横滚\n(Roll)", fontsize=9.5, color=C_BLUE, ha="center", va="bottom", linespacing=1.15)

    _card(
        ax,
        0.0,
        -1.26,
        3.26,
        0.34,
        "三维姿态角几何直觉：偏航、俯仰与横滚刚体旋转",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=0.95,
        radius=0.06,
    )

    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.04, wspace=0.05)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig89: Real Spherical Harmonics Y_l^m & Spherical Bessel j_l(kR) (Ch 00 §0.7)
# ---------------------------------------------------------------------------


def _draw_polar_lobe(
    ax: plt.Axes,
    cx: float,
    cy: float,
    scale: float,
    fn: Callable[[np.ndarray], np.ndarray],
    title: str,
    vertical_axis: bool = False,
    horiz_lbl: str = "",
    vert_lbl: str = "",
) -> None:
    """Draw a clean signed 2D polar silhouette (+ blue, - terracotta) with crisp axis tips."""
    phi = np.linspace(0, 2 * np.pi, 240)
    val = fn(phi)
    arm = 1.14 * scale
    ax.plot([cx - arm, cx + arm], [cy, cy], color="#C8C3B8", lw=0.85, zorder=1)
    ax.plot([cx, cx], [cy - arm, cy + arm], color="#C8C3B8", lw=0.85, zorder=1)
    if horiz_lbl:
        ax.text(cx + arm + 0.06, cy, horiz_lbl, ha="left", va="center", fontsize=8.8, color=C_MUTED, zorder=5)
    if vert_lbl:
        ax.text(cx + 0.08, cy + arm + 0.02, vert_lbl, ha="left", va="bottom", fontsize=8.8, color=C_MUTED, zorder=5)

    for sign, fc, ec in ((1.0, "#C7DCF0", C_BLUE), (-1.0, "#F3D3C8", C_RED)):
        r = np.where(sign * val > 0, np.abs(val) * scale, 0.0)
        if vertical_axis:
            x = cx + r * np.sin(phi)
            y = cy + r * np.cos(phi)
        else:
            x = cx + r * np.cos(phi)
            y = cy + r * np.sin(phi)
        if np.max(r) > 1e-6:
            ax.fill(x, y, facecolor=fc, edgecolor=ec, lw=1.35, alpha=0.88, zorder=3)

    ax.text(cx, cy - 1.32 * scale, title, ha="center", va="top", fontsize=9.6, color=C_MAIN)


def fig89_spherical_harmonics_bessel() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.20), gridspec_kw={"width_ratios": [1.08, 1.10]})
    set_clean_suptitle(fig, r"低阶实球谐基函数 $Y_l^m$ 与球贝塞尔径向模态 $j_l(\kappa R)$", y=0.98)

    # --- Panel (a): Polar lobe silhouettes l=0, 1, 2 with explicit xy / xz plane tags ---
    ax = axes[0]
    ax.set_title(r"(a) 低阶实球谐方向图截面（$l=0,1,2$）", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-0.20, 11.80)
    ax.set_ylim(-0.18, 8.40)
    ax.set_aspect("equal")
    ax.axis("off")

    # Plane tags distinguishing horizontal (xy) vs vertical (xz) cross-sections + AmbiX frame
    _card(ax, 1.72, 7.82, 3.40, 0.72, "水平面 ($xy$)", fc=TINT_BLUE, ec="#B8CEE0", tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=0.95, radius=0.10, zorder=2)
    _card(ax, 7.95, 7.82, 7.30, 0.72, "AmbiX 局部系：$+x$ 前 · $+y$ 左 · $+z$ 上", fc=TINT_GRAY, ec=C_BORDER, tc=C_MAIN, fontsize=9.0, fontweight="semibold", lw=0.95, radius=0.10, zorder=2)
    _card(ax, 1.72, 3.66, 3.40, 0.72, "纵剖面 ($xz$)", fc=TINT_GREEN, ec="#B5D4CC", tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=0.95, radius=0.10, zorder=2)

    s = 0.88
    y_top = 5.88
    _draw_polar_lobe(ax, 1.55, y_top, s * 0.82, lambda p: np.ones_like(p), r"$l=0$: $W$ 全向", horiz_lbl="$+x$", vert_lbl="$+y$")
    ax.text(1.55, y_top, "$+$", ha="center", va="center", fontsize=11.0, color=C_BLUE, fontweight="semibold", zorder=5)

    _draw_polar_lobe(ax, 5.20, y_top, s, lambda p: np.cos(p), r"$l=1$: $X$ 偶极", horiz_lbl="$+x$", vert_lbl="$+y$")
    ax.text(5.65, y_top, "$+$", ha="center", va="center", fontsize=10.2, color=C_BLUE, fontweight="semibold", zorder=5)
    ax.text(4.75, y_top, "$-$", ha="center", va="center", fontsize=10.2, color=C_RED, fontweight="semibold", zorder=5)

    _draw_polar_lobe(ax, 8.95, y_top, s, lambda p: np.sin(p), r"$l=1$: $Y$ 偶极", horiz_lbl="$+x$", vert_lbl="$+y$")
    ax.text(8.95, y_top + 0.45, "$+$", ha="center", va="center", fontsize=10.2, color=C_BLUE, fontweight="semibold", zorder=5)
    ax.text(8.95, y_top - 0.45, "$-$", ha="center", va="center", fontsize=10.2, color=C_RED, fontweight="semibold", zorder=5)

    y_bot = 1.70
    _draw_polar_lobe(ax, 1.55, y_bot, s, lambda th: np.cos(th), r"$l=1$: $Z$ 偶极", vertical_axis=True, horiz_lbl="$+x$", vert_lbl="$+z$")
    ax.text(1.55, y_bot + 0.45, "$+$", ha="center", va="center", fontsize=10.2, color=C_BLUE, fontweight="semibold", zorder=5)
    ax.text(1.55, y_bot - 0.45, "$-$", ha="center", va="center", fontsize=10.2, color=C_RED, fontweight="semibold", zorder=5)

    _draw_polar_lobe(
        ax,
        5.20,
        y_bot,
        s * 1.00,
        lambda th: 0.5 * (3.0 * np.cos(th) ** 2 - 1.0),
        r"$l=2$: $Y_2^0$ 四极",
        vertical_axis=True,
        horiz_lbl="$+x$",
        vert_lbl="$+z$",
    )
    ax.text(5.20, y_bot + 0.52, "$+$", ha="center", va="center", fontsize=9.8, color=C_BLUE, fontweight="semibold", zorder=5)
    ax.text(5.20, y_bot - 0.52, "$+$", ha="center", va="center", fontsize=9.8, color=C_BLUE, fontweight="semibold", zorder=5)

    _card(ax, 9.52, 1.82, 4.18, 2.24, "", fc=AXES_BG, ec=C_BORDER, lw=1.0, radius=0.14)
    ax.add_patch(Rectangle((7.70, 2.24), 0.44, 0.30, facecolor="#C7DCF0", edgecolor=C_BLUE, lw=1.1, zorder=4))
    ax.text(8.30, 2.39, "同相正瓣 ($+$)", ha="left", va="center", fontsize=9.5, color=C_MAIN, zorder=5)
    ax.add_patch(Rectangle((7.70, 1.68), 0.44, 0.30, facecolor="#F3D3C8", edgecolor=C_RED, lw=1.1, zorder=4))
    ax.text(8.30, 1.83, "反相负瓣 ($-$)", ha="left", va="center", fontsize=9.5, color=C_MAIN, zorder=5)
    ax.text(9.52, 1.12, "球面正交完备基", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    # --- Panel (b): j_0, j_1, j_2 and rigid-sphere non-vanishing magnitude ---
    ax = axes[1]
    ax.set_title("(b) 球贝塞尔零陷与刚性球无零陷保护", fontsize=FS_TITLE, pad=5)

    x = np.linspace(0.0, 8.0, 320)
    with np.errstate(divide="ignore", invalid="ignore"):
        j0 = np.where(x == 0.0, 1.0, np.sin(x) / x)
        j1 = np.where(x == 0.0, 0.0, np.sin(x) / x**2 - np.cos(x) / x)
        j2 = np.where(x == 0.0, 0.0, (3.0 / x**3 - 1.0 / x) * np.sin(x) - 3.0 * np.cos(x) / x**2)
    b0_rigid = 1.0 / np.sqrt(1.0 + x**2)

    ax.axhline(0.0, color="#8D949B", lw=0.9, zorder=1)
    ax.axvline(np.pi, color=C_RED, lw=1.05, ls=":", alpha=0.75, zorder=2)

    ax.plot(x, b0_rigid, color=C_RED, lw=2.3, label=r"刚性球 $|b_0^{\mathrm{rigid}}|/(4\pi)$", zorder=6)
    ax.plot(x, j0, color=C_BLUE, lw=1.9, label=r"开球 $j_0(\kappa R)$", zorder=4)
    ax.plot(x, j1, color=C_GREEN, lw=1.55, ls="--", label=r"$j_1(\kappa R)$", zorder=3)
    ax.plot(x, j2, color=C_ORANGE, lw=1.35, ls="-.", alpha=0.72, label=r"$j_2(\kappa R)$", zorder=2)

    b0_pi = 1.0 / math.sqrt(1.0 + math.pi**2)
    ax.scatter([np.pi], [0.0], s=48, facecolor="white", edgecolor=C_BLUE, lw=1.9, zorder=7)
    # Mark rigid-sphere protection cleanly at kappa*R = pi with a crisp halo;
    # route callout from upper-left/top to clear the j_2(pi) peak (which rises above b0_rigid for x > pi).
    ax.scatter([np.pi], [b0_pi], s=56, color=C_RED, edgecolor="white", lw=1.6, zorder=8)

    # Open-sphere null callout in completely empty lower-left quadrant
    ax.annotate(
        r"开球零陷 $j_0(\pi)=0$",
        xy=(np.pi - 0.06, -0.02),
        xytext=(0.35, -0.24),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.15),
    )
    # Rigid-sphere non-zero callout curving cleanly above j_2(pi) to land on top of red dot
    ax.annotate(
        r"刚性球非零 ($\approx 0.30$)",
        xy=(np.pi - 0.03, b0_pi + 0.032),
        xytext=(3.78, 0.56),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.25, connectionstyle="arc3,rad=0.22"),
        zorder=9,
    )

    ax.set_xlim(0.0, 8.0)
    ax.set_ylim(-0.34, 1.08)
    ax.set_xticks([0, 1, 2, np.pi, 4, 5, 6, 7, 8])
    ax.set_xticklabels(["0", "1", "2", r"$\pi$", "4", "5", "6", "7", "8"])
    ax.set_xlabel(r"无量纲频率 $\kappa R = 2\pi f R / c$")
    ax.set_ylabel("归一化径向幅值")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.0, ncol=1, borderpad=0.35, labelspacing=0.25)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.15, wspace=0.16)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig90: Living-Room Far-Field Cocktail Party & 5 Core Front-End Tasks (Ch 01 §1.1)
# ---------------------------------------------------------------------------


def fig90_cocktail_party_tasks() -> plt.Figure:
    fig, ax = plt.subplots(1, 1, figsize=(9.4, 4.35))
    set_clean_suptitle(fig, "客厅远场语音场景与五大前端核心任务", y=0.97)
    ax.set_xlim(-0.08, 10.68)
    ax.set_ylim(0.0, 5.28)
    ax.axis("off")

    room = FancyBboxPatch(
        (0.20, 0.72),
        10.22,
        4.32,
        boxstyle="round,pad=0.0,rounding_size=0.16",
        facecolor=AXES_BG,
        edgecolor="#88919B",
        linewidth=1.6,
        zorder=1,
    )
    ax.add_patch(room)
    ax.text(0.46, 4.80, "客厅多声源声学环境", fontsize=9.8, color=C_MUTED, fontweight="semibold", ha="left", va="center", zorder=2)

    # Microphone array housing (center-bottom)
    arr_cx, arr_cy = 4.75, 1.40
    _card(ax, arr_cx, arr_cy, 1.72, 0.42, "", fc="#2B333C", ec=C_MAIN, lw=1.2, radius=0.10, zorder=5)
    for dx in (-0.52, -0.17, 0.17, 0.52):
        ax.add_patch(Circle((arr_cx + dx, arr_cy), 0.08, facecolor="#74B0E3", edgecolor="white", lw=0.8, zorder=6))
    ax.text(arr_cx, arr_cy - 0.34, "麦克风阵列（多通道拾音）", ha="center", va="top", fontsize=9.8, color=C_MAIN, fontweight="semibold", zorder=6)

    # Task 1 pill (DOA / Tracking)
    _card(
        ax,
        1.88,
        1.34,
        2.86,
        0.78,
        "① 声源定位与追踪\n(DOA / Tracking)",
        fc=TINT_BLUE,
        ec=C_BLUE,
        tc=C_BLUE,
        fontsize=9.6,
        fontweight="semibold",
        radius=0.10,
        zorder=5,
    )
    _arrow(ax, (3.86, 1.40), (3.34, 1.36), color=C_BLUE, lw=1.3, ms=10, zorder=5)

    # Target talker (top-left)
    tx, ty = 1.40, 3.74
    _draw_person_icon(ax, tx, ty, C_GREEN, scale=1.02)
    ax.text(tx, ty - 0.42, "目标说话人", ha="center", va="top", fontsize=10.2, color=C_GREEN, fontweight="semibold", zorder=6)

    # Direct path
    _arrow(ax, (1.84, 3.48), (4.24, 1.66), color=C_GREEN, lw=2.3, ms=13.5, zorder=4)
    _card(ax, 3.24, 2.78, 1.24, 0.38, "直达声", fc=AXES_BG, ec=C_GREEN, tc=C_GREEN, fontsize=9.6, lw=1.0, radius=0.07, zorder=6)

    # Wall reflection path -> WPE (top wall bounce)
    bounce = (4.42, 5.00)
    ax.plot([1.78, bounce[0]], [3.98, bounce[1]], color=C_PURPLE, lw=1.6, ls="--", zorder=3)
    _arrow(ax, bounce, (4.62, 1.66), color=C_PURPLE, lw=1.6, ls="--", ms=12, zorder=3)
    ax.scatter([bounce[0]], [bounce[1]], s=26, color=C_PURPLE, zorder=5)
    ax.text(3.26, 4.08, "墙面反射（多径混响）", ha="center", va="center", fontsize=9.5, color=C_PURPLE, zorder=5)
    _card(
        ax,
        6.22,
        4.26,
        2.68,
        0.80,
        "③ 去混响 (WPE)\n抑制晚期混响拖尾",
        fc=TINT_PURPLE,
        ec=C_PURPLE,
        tc=C_PURPLE,
        fontsize=9.6,
        fontweight="semibold",
        radius=0.10,
        zorder=5,
    )
    _arrow(ax, (4.58, 4.26), (4.86, 4.26), color=C_PURPLE, lw=1.15, ms=8.5, zorder=5)

    # Side interfering talker (top-right)
    ix, iy = 9.26, 3.96
    _draw_person_icon(ax, ix, iy, C_ORANGE, scale=1.02)
    ax.text(ix, iy - 0.42, "旁侧干扰人声", ha="center", va="top", fontsize=10.2, color=C_ORANGE, fontweight="semibold", zorder=6)
    _arrow(ax, (8.70, 3.78), (5.12, 1.76), color=C_ORANGE, lw=1.9, ls="--", ms=12.5, zorder=4)
    _card(
        ax,
        8.66,
        2.26,
        3.04,
        0.76,
        "② 波束形成 / ④ 语音分离\n空间定向抑制旁侧干扰",
        fc=TINT_ORANGE,
        ec=C_ORANGE,
        tc="#8C530E",
        fontsize=9.5,
        fontweight="semibold",
        radius=0.10,
        zorder=5,
    )
    _arrow(ax, (6.92, 2.82), (7.38, 2.66), color=C_ORANGE, lw=1.15, ms=8.5, zorder=5)

    # Smart speaker playback -> Echo loop (bottom-right)
    sx, sy = 6.62, 1.34
    cone = Polygon(
        [(sx - 0.14, sy - 0.12), (sx + 0.04, sy - 0.12), (sx + 0.22, sy - 0.23), (sx + 0.22, sy + 0.23), (sx + 0.04, sy + 0.12), (sx - 0.14, sy + 0.12)],
        closed=True,
        facecolor=C_RED,
        edgecolor="white",
        lw=0.9,
        zorder=5,
    )
    ax.add_patch(cone)
    ax.text(sx + 0.05, sy - 0.30, "本机扬声器", ha="center", va="top", fontsize=9.5, color=C_RED, fontweight="semibold", zorder=6)
    _arrow(ax, (6.40, 1.46), (5.64, 1.46), color=C_RED, lw=2.0, rad=0.32, ms=11.5, zorder=5)
    ax.text(
        6.18,
        1.70,
        "声学回声",
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.08", fc=AXES_BG, ec="none", alpha=0.94),
        zorder=6,
    )
    _card(
        ax,
        8.76,
        1.26,
        2.74,
        0.76,
        "⑤ 回声消除 (AEC)\n抵消本机回放泄漏",
        fc=TINT_RED,
        ec=C_RED,
        tc=C_RED,
        fontsize=9.6,
        fontweight="semibold",
        radius=0.10,
        zorder=5,
    )
    _arrow(ax, (6.92, 1.32), (7.36, 1.30), color=C_RED, lw=1.2, ms=9, zorder=5)

    # Diffuse ambient noise (left middle)
    _card(
        ax,
        1.42,
        2.24,
        2.12,
        0.56,
        "空调 / 扩散环境噪声",
        fc=TINT_GRAY,
        ec="#969EA6",
        tc=C_MUTED,
        fontsize=9.5,
        ls="--",
        lw=1.0,
        radius=0.12,
        zorder=4,
    )
    _arrow(ax, (2.52, 2.16), (3.86, 1.66), color="#8B939B", lw=1.2, ls=":", ms=9, zorder=3)

    _card(
        ax,
        5.30,
        0.30,
        9.90,
        0.48,
        "五大前端任务协同：在混响、干扰、回声与噪声共存的远场环境中提取清晰目标语音",
        fc=TINT_BLUE,
        ec="#B8CEE0",
        tc=C_MAIN,
        fontsize=9.8,
        lw=1.0,
        radius=0.08,
        zorder=4,
    )

    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig91: Binaural Cone of Confusion & Pinna Elevation Notches (Ch 01 §1.2)
# ---------------------------------------------------------------------------


def fig91_cone_of_confusion_pinna() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.15), gridspec_kw={"width_ratios": [1.14, 1.06]})
    set_clean_suptitle(fig, "双耳混淆锥与耳廓高频谱凹口线索", y=0.98)

    # --- Panel (a): Cone of Confusion in consistent front-3/4 oblique 3D view ---
    ax = axes[0]
    ax.set_title("(a) 等 ITD 混淆锥（前/后、上/下歧义）", fontsize=11.4, x=0.54, pad=5)
    ax.set_xlim(-2.14, 3.20)
    ax.set_ylim(-1.92, 1.92)
    ax.set_aspect("equal")
    ax.axis("off")

    hx, hy = -0.82, 0.06
    # Consistent front-3/4 oblique projection for (x_front, y_left, z_up):
    #   +y_left -> right (+1, 0) along interaural axis
    #   +z_up   -> straight up (0, +1) toward B (上方)
    #   +x_front -> down-left (-0.42, -0.32) toward A (前方)
    #   -x_front -> up-right  (+0.42, +0.32) toward C (后方)
    fx_u, fx_v = -0.42, -0.32

    def _obl(xf: float, yl: float, zu: float) -> tuple[float, float]:
        return hx + yl + fx_u * xf, hy + zu + fx_v * xf

    # Interaural axis (horizontal along y_left)
    ax.plot([-1.78, 2.84], [hy, hy], color=C_MUTED, lw=1.1, ls="--", zorder=1)
    ax.text(
        2.86,
        hy - 0.16,
        "双耳连线轴",
        ha="right",
        va="top",
        fontsize=9.5,
        color=C_MUTED,
        bbox=dict(boxstyle="round,pad=0.12", fc=PAPER_BG, ec="none", alpha=0.95),
        zorder=6,
    )

    # Exact 3D projected confusion cone ring at y_left = y_ring, radius R_cone
    y_ring, R_cone = 2.48, 1.18
    phi_front = np.linspace(-np.pi / 2, np.pi / 2, 80)
    phi_back = np.linspace(np.pi / 2, 3 * np.pi / 2, 80)
    ring_f = np.array([_obl(R_cone * math.cos(p), y_ring, R_cone * math.sin(p)) for p in phi_front])
    ring_b = np.array([_obl(R_cone * math.cos(p), y_ring, R_cone * math.sin(p)) for p in phi_back])
    ring_all = np.vstack([ring_f, ring_b])

    # Compute exact upper and lower tangent points from head center (hx, hy) to projected ellipse
    ang_tan = np.arctan2(ring_all[:, 1] - hy, ring_all[:, 0] - hx)
    p_top = ring_all[int(np.argmax(ang_tan))]
    p_bot = ring_all[int(np.argmin(ang_tan))]
    cone_poly = Polygon([(hx, hy), tuple(p_top), tuple(p_bot)], closed=True, facecolor=TINT_BLUE, edgecolor="none", alpha=0.80, zorder=2)
    ax.add_patch(cone_poly)
    ax.plot([hx, p_top[0]], [hy, p_top[1]], color=C_BLUE, lw=1.4, zorder=3)
    ax.plot([hx, p_bot[0]], [hy, p_bot[1]], color=C_BLUE, lw=1.4, zorder=3)

    ax.plot(ring_f[:, 0], ring_f[:, 1], color=C_BLUE, lw=1.8, zorder=4)
    ax.plot(ring_b[:, 0], ring_b[:, 1], color=C_BLUE, lw=1.2, ls="--", alpha=0.65, zorder=3)

    # Human head in matching front-3/4 oblique view:
    # crown points UP (+z -> B), back of head points UP-RIGHT (-x -> C), nose points DOWN-LEFT (+x -> A)
    # Right ear (slightly tucked back-left) and Left ear (facing cone on right)
    ax.add_patch(Ellipse((hx - 0.44, hy - 0.02), 0.14, 0.30, angle=8, facecolor="#D6CEC2", edgecolor=C_MAIN, lw=1.05, zorder=5))
    # Cranium + soft subtle hair/back-of-head cap at upper-right to convey 3/4 orientation unmistakably
    head = Ellipse((hx, hy + 0.03), 0.90, 1.06, angle=-6, facecolor=C_BG_CARD, edgecolor=C_MAIN, lw=1.5, zorder=6)
    ax.add_patch(head)
    # Subtle back-of-head / crown hair contour (upper-right arc)
    hair_t = np.linspace(math.radians(-18), math.radians(122), 40)
    hx_arc = hx + 0.44 * np.cos(hair_t)
    hy_arc = hy + 0.03 + 0.52 * np.sin(hair_t)
    hair_poly = np.vstack([
        np.column_stack([hx_arc, hy_arc]),
        np.array([[hx + 0.08, hy + 0.36], [hx + 0.24, hy + 0.18], [hx + 0.34, hy - 0.12]]),
    ])
    ax.add_patch(Polygon(hair_poly, closed=True, facecolor="#DDD7CC", edgecolor="none", alpha=0.72, zorder=6.2))
    # Re-stroke cranium edge cleanly above hair fill
    ax.add_patch(Ellipse((hx, hy + 0.03), 0.90, 1.06, angle=-6, facecolor="none", edgecolor=C_MAIN, lw=1.45, zorder=6.5))
    # Left ear on viewer-right (foreground near cone)
    ax.add_patch(Ellipse((hx + 0.43, hy + 0.01), 0.15, 0.32, angle=-6, facecolor="#D6CEC2", edgecolor=C_MAIN, lw=1.1, zorder=7))
    # Gentle minimalist front-3/4 nose protruding down-left along +x_front direction (-0.42, -0.32)
    nose = Polygon(
        [(hx - 0.34, hy - 0.05), (hx - 0.48, hy - 0.22), (hx - 0.32, hy - 0.27)],
        closed=True,
        facecolor=C_BG_CARD,
        edgecolor=C_MAIN,
        lw=1.2,
        joinstyle="round",
        zorder=7,
    )
    ax.add_patch(nose)
    # Minimalist front-3/4 eye dots facing down-left
    ax.scatter([hx - 0.24, hx - 0.01], [hy + 0.04, hy - 0.03], s=14, color=C_MAIN, zorder=7.5)
    # Short forward gaze arrow pointing down-left toward A (前方)
    _arrow(ax, (hx - 0.50, hy - 0.30), (hx - 0.88, hy - 0.59), color=C_GREEN, lw=1.45, ms=9.5, zorder=7)
    ax.text(hx - 0.52, hy - 0.70, "正前方", ha="center", va="top", fontsize=9.4, color=C_GREEN, fontweight="semibold")

    ax.text(hx - 0.52, hy + 0.24, "右耳", ha="right", va="bottom", fontsize=9.4, color=C_MAIN)
    ax.text(hx + 0.44, hy + 0.58, "左耳", ha="center", va="bottom", fontsize=9.4, color=C_MAIN)

    # Yaw head-turn arrow curving horizontally above crown
    _arrow(ax, (hx - 0.36, hy + 0.88), (hx + 0.36, hy + 0.88), color=C_GREEN, lw=1.45, rad=-0.28, style="<->", ms=9.5, zorder=7)
    ax.text(hx, hy + 1.12, "转头打破对称", ha="center", va="bottom", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    # Small crisp 3-axis orientation compass (前, 上, 左) in wide-open bottom-right quadrant
    comp_o = (2.34, -0.94)
    comp_len = 0.38
    _arrow(ax, comp_o, (comp_o[0] + comp_len * fx_u * 1.15, comp_o[1] + comp_len * fx_v * 1.15), color=C_GREEN, lw=1.35, ms=8.5, zorder=7)
    _arrow(ax, comp_o, (comp_o[0], comp_o[1] + comp_len * 1.05), color=C_ORANGE, lw=1.35, ms=8.5, zorder=7)
    _arrow(ax, comp_o, (comp_o[0] + comp_len * 1.05, comp_o[1]), color=C_BLUE, lw=1.35, ms=8.5, zorder=7)
    ax.text(comp_o[0] - 0.22, comp_o[1] - 0.16, "前", fontsize=9.5, color=C_GREEN, fontweight="semibold", ha="right", va="top")
    ax.text(comp_o[0], comp_o[1] + comp_len * 1.12, "上", fontsize=9.5, color=C_ORANGE, fontweight="semibold", ha="center", va="bottom")
    ax.text(comp_o[0] + comp_len * 1.10, comp_o[1], "左", fontsize=9.5, color=C_BLUE, fontweight="semibold", ha="left", va="center")

    # Exact 3D points on the confusion cone ring: A (front), B (top), C (back)
    pA = _obl(R_cone, y_ring, 0.0)
    pB = _obl(0.0, y_ring, R_cone)
    pC = _obl(-R_cone, y_ring, 0.0)
    pts_cone = [
        (pA[0], pA[1], C_GREEN, "A（前方）", (-0.12, -0.02), "right"),
        (pB[0], pB[1], C_ORANGE, "B（上方）", (0.04, 0.16), "center"),
        (pC[0], pC[1], C_RED, "C（后方）", (0.08, 0.16), "center"),
    ]
    for px, py, col, lbl, (dx, dy), ha in pts_cone:
        ax.scatter([px], [py], s=50, color=col, edgecolor="white", lw=0.9, zorder=8)
        ax.text(px + dx, py + dy, lbl, fontsize=9.5, color=col, fontweight="semibold", ha=ha, va="center", zorder=8)

    _card(
        ax,
        0.53,
        -1.60,
        5.26,
        0.50,
        r"同锥面上双耳程差 $\Delta r$ 相同，单靠 ITD 无法分辨 A、B、C",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=0.95,
        radius=0.08,
    )

    # --- Panel (b): Pinna spectral notches shifting with elevation ---
    ax = axes[1]
    ax.set_title("(b) 耳廓高频谱凹口随俯仰角上移", fontsize=FS_TITLE, pad=5)

    f = np.linspace(3.0, 14.0, 320)

    def _pinna_mag_db(f_khz: np.ndarray, f_notch: float) -> np.ndarray:
        ear_canal = 2.6 * np.exp(-0.5 * ((f_khz - 3.6) / 1.55) ** 2)
        notch = -17.5 * np.exp(-0.5 * ((f_khz - f_notch) / 0.56) ** 2)
        hf_tilt = -0.16 * (f_khz - 3.0)
        return ear_canal + notch + hf_tilt

    curves = [
        (-30, 6.2, C_ORANGE, "-.", r"$\phi_{\mathrm{el}}=-30^\circ$"),
        (0, 8.1, C_BLUE, "-", r"$\phi_{\mathrm{el}}=0^\circ$"),
        (30, 10.2, C_GREEN, "--", r"$\phi_{\mathrm{el}}=+30^\circ$"),
    ]
    ax.axvspan(5.2, 11.4, facecolor=TINT_ORANGE, alpha=0.52, zorder=0)
    ax.text(8.3, 4.3, "耳廓谱凹口主频带 (5–12 kHz)", ha="center", va="center", fontsize=9.2, color="#8C530E")

    for _, fn, col, ls, lbl in curves:
        y = _pinna_mag_db(f, fn)
        ax.plot(f, y, color=col, lw=1.95, ls=ls, label=lbl, zorder=4)
        idx = int(np.argmin(y))
        ax.scatter([f[idx]], [y[idx]], s=36, color=col, edgecolor="white", lw=0.8, zorder=6)

    _arrow(ax, (6.35, -19.2), (10.15, -20.0), color=C_RED, lw=1.5, ms=10.5, zorder=6)
    ax.text(7.55, -21.0, "俯仰角升高 → 凹口频率上移", ha="center", va="top", fontsize=9.4, color=C_RED, fontweight="semibold")

    ax.set_xlim(3.0, 14.0)
    ax.set_ylim(-24.0, 6.0)
    ax.set_xlabel("频率 (kHz)")
    ax.set_ylabel("相对耳廓频响 (dB)")
    ax.grid(True)
    # Place legend cleanly in wide-open lower-right empty quadrant!
    ax.legend(loc="lower right", frameon=True, fontsize=9.2, borderpad=0.35, labelspacing=0.25)

    fig.subplots_adjust(left=0.04, right=0.98, top=0.84, bottom=0.14, wspace=0.16)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig92: Image Source Method (ISM) & 3-Stage RIR Anatomy (Ch 02 §2.4)
# ---------------------------------------------------------------------------


def fig92_ism_rir_anatomy() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.15), gridspec_kw={"width_ratios": [1.08, 1.12]})
    set_clean_suptitle(fig, "镜像源法（ISM）几何与房间脉冲响应三段结构", y=0.98)

    # --- Panel (a): 2D rectangular room + 1st & 2nd order image sources ---
    ax = axes[0]
    ax.set_title("(a) 矩形房间一阶与二阶镜像虚源", fontsize=11.4, x=0.54, pad=5)
    ax.set_xlim(-0.10, 5.12)
    ax.set_ylim(-0.15, 3.98)
    ax.set_aspect("equal")
    ax.axis("off")

    W, H = 2.4, 1.8
    x0, y0 = 0.2, 0.2
    for rx, ry in ((x0, y0 + H), (x0 + W, y0), (x0 + W, y0 + H)):
        ax.add_patch(Rectangle((rx, ry), W, H, facecolor=AXES_BG, edgecolor="#AEB5BD", lw=1.0, ls="--", alpha=0.72, zorder=1))
    ax.add_patch(Rectangle((x0, y0), W, H, facecolor=TINT_BLUE, edgecolor=C_MAIN, lw=2.0, zorder=2))
    ax.text(x0 + 0.14, y0 + 0.14, "真实房间", fontsize=9.5, color=C_MAIN, fontweight="semibold", ha="left", va="bottom", zorder=3)
    ax.text(x0 + 2 * W - 0.12, y0 + 2 * H - 0.12, "镜像虚拟空间", fontsize=9.4, color=C_MUTED, ha="right", va="top", zorder=3)

    S = np.array([1.12, 1.28])
    M = np.array([2.02, 0.72])
    S1 = np.array([S[0], 2 * (y0 + H) - S[1]])
    S2 = np.array([2 * (x0 + W) - S[0], 2 * (y0 + H) - S[1]])

    # Direct path S -> M
    ax.plot([S[0], M[0]], [S[1], M[1]], color=C_GREEN, lw=2.1, zorder=4)
    ax.text(1.26, 0.84, "直达声", fontsize=9.3, color=C_GREEN, fontweight="semibold", ha="center", va="top", zorder=5)

    # 1st-order bounce point on top wall y = 2.0
    t1 = (y0 + H - M[1]) / (S1[1] - M[1])
    P1 = M + t1 * (S1 - M)
    ax.plot([S1[0], P1[0]], [S1[1], P1[1]], color=C_ORANGE, lw=1.4, ls="--", zorder=3)
    ax.plot([S[0], P1[0], M[0]], [S[1], P1[1], M[1]], color=C_ORANGE, lw=1.7, zorder=4)
    ax.scatter([P1[0]], [P1[1]], s=22, color=C_ORANGE, zorder=5)

    # 2nd-order bounce points: Q1 on right wall x=2.6, Q2 on real top wall y=2.0
    t_r = (x0 + W - M[0]) / (S2[0] - M[0])
    Q1 = M + t_r * (S2 - M)
    t_t = (y0 + H - M[1]) / (S2[1] - M[1])
    Q2_virt = M + t_t * (S2 - M)
    Q2 = np.array([2 * (x0 + W) - Q2_virt[0], y0 + H])
    ax.plot([S2[0], Q1[0]], [S2[1], Q1[1]], color=C_PURPLE, lw=1.35, ls=":", zorder=3)
    ax.plot([S[0], Q2[0], Q1[0], M[0]], [S[1], Q2[1], Q1[1], M[1]], color=C_PURPLE, lw=1.55, ls="-.", zorder=4)
    ax.scatter([Q1[0], Q2[0]], [Q1[1], Q2[1]], s=20, color=C_PURPLE, zorder=5)

    ax.scatter([S[0]], [S[1]], s=58, color=C_GREEN, edgecolor="white", lw=0.9, zorder=6)
    ax.scatter([M[0]], [M[1]], s=56, marker="s", color=C_BLUE, edgecolor="white", lw=0.9, zorder=6)
    ax.scatter([S1[0]], [S1[1]], s=50, facecolor="white", edgecolor=C_ORANGE, lw=2.0, zorder=6)
    ax.scatter([S2[0]], [S2[1]], s=50, facecolor="white", edgecolor=C_PURPLE, lw=2.0, zorder=6)

    ax.text(0.76, 1.56, "声源 $S$", ha="center", va="bottom", fontsize=9.6, color=C_GREEN, fontweight="semibold")
    ax.text(M[0] + 0.02, M[1] - 0.15, "麦克风 $M$", ha="center", va="top", fontsize=9.6, color=C_BLUE, fontweight="semibold")
    ax.text(S1[0] + 0.10, S1[1] + 0.18, "一阶虚源 $S_1$", ha="left", va="bottom", fontsize=9.5, color=C_ORANGE, fontweight="semibold")
    ax.text(S2[0] - 0.05, S2[1] + 0.18, "二阶虚源 $S_2$", ha="center", va="bottom", fontsize=9.5, color=C_PURPLE, fontweight="semibold")

    # --- Panel (b): RIR impulses + EXACT backward cumulative Schroeder EDC & T60 ---
    ax = axes[1]
    ax.set_title("(b) 房间脉冲响应三段结构与 $T_{60}$ 衰减", fontsize=FS_TITLE, pad=5)

    rng = np.random.default_rng(2026092)
    t_direct = 14.0
    t_early = np.array([22.0, 29.0, 36.0, 43.0, 50.0, 56.5, 62.5])
    slope = -60.0 / 252.0
    raw_db_early = -8.8 + slope * (t_early - 22.0) + np.array([0.0, -0.4, -0.2, 0.3, -0.3, 0.2, -0.4])

    t_late = np.sort(66.0 + 240.0 * (rng.random(95) ** 0.78))
    raw_db_late = -21.5 + slope * (t_late - 66.0) + rng.normal(0.0, 2.1, size=t_late.size)
    raw_db_late = np.minimum(raw_db_late, -20.0 + slope * (t_late - 66.0) + 3.8)

    # Build exact plotted impulse array h (squared energies e_k = h[k]^2)
    all_t = np.concatenate([[t_direct], t_early, t_late])
    all_raw_db = np.concatenate([[0.0], raw_db_early, raw_db_late])
    all_e = 10.0 ** (all_raw_db / 10.0)
    # Exact backward cumulative remaining energy E_rem[n] = sum_{q >= n} h[q]^2
    e_tot = float(np.sum(all_e))
    e_rem = np.cumsum(all_e[::-1])[::-1]
    stem_db = 10.0 * np.log10(all_e / e_tot)
    edc_db = 10.0 * np.log10(e_rem / e_tot)
    assert bool(np.all(stem_db <= edc_db + 1e-12)), "Every stem must satisfy stem <= EDC"

    db_direct_norm = float(stem_db[0])
    db_early_norm = stem_db[1 : 1 + t_early.size]
    db_late_norm = stem_db[1 + t_early.size :]

    ax.axvspan(0.0, 18.0, facecolor=TINT_GREEN, alpha=0.65, zorder=0)
    ax.axvspan(18.0, 64.0, facecolor=TINT_ORANGE, alpha=0.55, zorder=0)
    ax.axvspan(64.0, 310.0, facecolor=TINT_PURPLE, alpha=0.35, zorder=0)

    floor_db = -68.0
    ax.vlines([t_direct], floor_db, [db_direct_norm], color=C_GREEN, lw=2.5, zorder=4)
    ax.scatter([t_direct], [db_direct_norm], s=32, color=C_GREEN, zorder=5)

    ax.vlines(t_early, floor_db, db_early_norm, color=C_ORANGE, lw=1.6, zorder=4)
    ax.scatter(t_early, db_early_norm, s=20, color=C_ORANGE, zorder=5)

    vis_late = db_late_norm > floor_db
    ax.vlines(t_late[vis_late], floor_db, db_late_norm[vis_late], color=C_PURPLE, lw=0.85, alpha=0.72, zorder=3)

    # Exact piecewise-constant Schroeder EDC (where='pre': E_rem(t) = sum_{t_q >= t} h[q]^2)
    ax.step(all_t, edc_db, where="pre", color=C_RED, lw=2.1, label="能量衰减曲线 (EDC)", zorder=6)

    idx_60 = int(np.argmin(np.abs(edc_db + 60.0)))
    t_60_end = float(all_t[idx_60])
    ax.axhline(-60.0, color=C_RED, lw=1.0, ls="--", alpha=0.75, zorder=2)
    ax.vlines([t_60_end], floor_db, -59.0, color=C_RED, lw=1.1, ls=":", zorder=3)
    _arrow(ax, (t_direct, -63.8), (t_60_end, -63.8), color=C_RED, lw=1.35, style="<->", ms=10, zorder=7)
    ax.text(
        0.5 * (t_direct + t_60_end),
        -58.2,
        r"$T_{60}$（衰减 60 dB）",
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92),
        zorder=8,
    )

    ax.text(3.0, 6.2, "直达", ha="left", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(42.0, 0.6, "早期反射", ha="center", va="center", fontsize=9.5, color="#8C530E", fontweight="semibold")
    ax.text(185.0, 6.2, "稠密晚期混响尾", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold")

    ax.set_xlim(0.0, 310.0)
    ax.set_ylim(floor_db, 10.6)
    ax.set_xlabel("到达时间 (ms)")
    ax.set_ylabel("相对能量 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", bbox_to_anchor=(0.99, 0.85), frameon=True, fontsize=9.5)

    fig.subplots_adjust(left=0.05, right=0.98, top=0.84, bottom=0.14, wspace=0.18)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig93: Spatial Aliasing & Grating Lobes (Ch 03 §3.2)
# ---------------------------------------------------------------------------


def fig93_spatial_aliasing_grating() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.10), gridspec_kw={"width_ratios": [0.98, 1.16]})
    set_clean_suptitle(fig, "空间混叠机理与均匀线阵栅瓣图谱", y=0.98)

    # --- Panel (a): d = lambda physical wavefront aliasing ---
    ax = axes[0]
    ax.set_title(r"(a) $d=\lambda$ 时 $0^\circ$ 与 $90^\circ$ 阵元相位全同", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-0.62, 4.02)
    ax.set_ylim(-1.28, 2.38)
    ax.set_aspect("equal")
    ax.axis("off")

    for yw in (0.0, 1.0, 2.0):
        ax.plot([-0.42, 3.68], [yw, yw], color=C_BLUE, lw=1.7, alpha=0.85, zorder=2)
    _arrow(ax, (1.5, 2.14), (1.5, 1.14), color=C_BLUE, lw=1.8, ms=12, zorder=4)
    ax.text(
        1.60,
        1.64,
        r"$0^\circ$ 正横入射（波长 $\lambda$）",
        fontsize=9.6,
        color=C_BLUE,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.15", fc=PAPER_BG, ec="none", alpha=0.96),
        zorder=6,
    )

    for xw in (0.0, 1.0, 2.0, 3.0):
        ax.plot([xw, xw], [-0.42, 2.16], color=C_RED, lw=1.6, ls="--", alpha=0.85, zorder=2)
    # +90 deg endfire arrives from +x right and propagates right-to-left (<-), matching Fig 2(c) & Fig 8(a)
    _arrow(ax, (3.66, 0.52), (2.60, 0.52), color=C_RED, lw=1.8, ms=12, zorder=4)
    ax.text(
        2.50,
        0.52,
        r"$90^\circ$ 端射入射",
        fontsize=9.6,
        color=C_RED,
        fontweight="semibold",
        ha="right",
        va="center",
        bbox=dict(boxstyle="round,pad=0.15", fc=PAPER_BG, ec="none", alpha=0.96),
        zorder=6,
    )

    for i, xm in enumerate((0.0, 1.0, 2.0, 3.0), start=1):
        ax.scatter([xm], [0.0], s=72, color=C_MAIN, edgecolor="white", lw=1.1, zorder=6)
        ax.text(xm + 0.14, -0.18, f"$m_{i}$", fontsize=9.8, color=C_MAIN, ha="left", va="top")

    _arrow(ax, (0.0, -0.52), (1.0, -0.52), color=C_MAIN, lw=1.25, style="<->", ms=9, zorder=5)
    ax.text(0.5, -0.60, r"$d = \lambda$", ha="center", va="top", fontsize=10.0, color=C_MAIN, fontweight="semibold")
    ax.text(2.35, -0.56, r"相位差 $= 2\pi$ 整数倍", ha="center", va="center", fontsize=9.5, color=C_RED)

    _card(
        ax,
        1.68,
        -1.04,
        4.48,
        0.44,
        "两方向在各阵元波峰重合 → 产生虚假栅瓣",
        fc=TINT_RED,
        ec="#E0B4A6",
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.0,
        radius=0.08,
    )

    # --- Panel (b): Frequency vs Angle beampattern (8-mic ULA, d=5cm, steered 45 deg) ---
    ax = axes[1]
    ax.set_title(r"(b) 8 麦 ULA 波束图谱（$d=5\ \mathrm{cm}$，指向 $45^\circ$）", fontsize=FS_TITLE, pad=5)

    c, M, d, theta0 = 343.0, 8, 0.05, 45.0
    thetas = np.linspace(-90.0, 90.0, 180)
    freqs_khz = np.linspace(0.5, 8.0, 130)
    TH, FK = np.meshgrid(thetas, freqs_khz)
    u = np.sin(np.deg2rad(TH)) - np.sin(np.deg2rad(theta0))
    psi = np.pi * (FK * 1000.0) * d * u / c
    with np.errstate(divide="ignore", invalid="ignore"):
        B = np.where(np.abs(np.sin(psi)) < 1e-10, 1.0, np.abs(np.sin(M * psi) / (M * np.sin(psi))))
    B_db = np.clip(20.0 * np.log10(np.maximum(B, 1e-5)), -24.0, 0.0)

    cmap = mcolors.LinearSegmentedColormap.from_list("warm_navy", ["#FAF9F6", "#D2E1EE", "#6898C4", "#1F5A92", "#103254"])
    levels = np.linspace(-24.0, 0.0, 11)
    cf = ax.contourf(TH, FK, B_db, levels=levels, cmap=cmap, extend="min")
    cbar = fig.colorbar(cf, ax=ax, pad=0.025, fraction=0.052, ticks=[-24, -18, -12, -6, 0])
    cbar.set_label("响应 (dB)", fontsize=9.8)
    cbar.ax.tick_params(labelsize=9.0)

    f_alias = c / (2.0 * d) / 1000.0
    ax.axhline(f_alias, color=C_RED, lw=1.65, ls="--", zorder=5)
    ax.text(
        -86.0,
        f_alias - 0.30,
        r"$f_{\mathrm{alias}}=c/(2d)=3.43\ \mathrm{kHz}$",
        fontsize=9.3,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="top",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88),
        zorder=6,
    )

    f_g = np.linspace(4.04, 8.0, 100)
    sin_g = np.sin(np.deg2rad(theta0)) - c / (f_g * 1000.0 * d)
    valid = np.abs(sin_g) <= 1.0
    th_g = np.rad2deg(np.arcsin(sin_g[valid]))
    ax.plot(th_g, f_g[valid], color=C_ORANGE, lw=1.6, ls=":", zorder=6)

    ax.annotate(
        "栅瓣进入可见域",
        xy=(-30.0, 5.75),
        xytext=(-84.0, 6.95),
        fontsize=9.4,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.25),
        zorder=7,
    )
    ax.text(
        45.0,
        1.18,
        "主瓣",
        fontsize=9.5,
        color="white",
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.14", fc=C_BLUE, ec="none", alpha=0.88),
        zorder=7,
    )

    ax.set_xlim(-90.0, 90.0)
    ax.set_ylim(0.5, 8.0)
    ax.set_xticks([-90, -45, 0, 45, 90])
    ax.set_xlabel("入射方位角 (°)")
    ax.set_ylabel("频率 (kHz)")

    fig.subplots_adjust(left=0.02, right=0.95, top=0.85, bottom=0.15, wspace=0.14)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig94: TDOA Hyperbolas & Far-Field GDOP (Ch 04 §4.4)
# ---------------------------------------------------------------------------


def fig94_tdoa_hyperbolas_gdop() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.05))
    set_clean_suptitle(fig, "TDOA 双曲线交汇与远场几何精度稀释（GDOP）", y=0.98)

    # Orthogonal L-shaped 3-mic array -> near-orthogonal crossing in near field,
    # collapsing to narrow grazing angle (huge radial GDOP) in far field!
    m1 = np.array([-0.55, 0.0])
    m2 = np.array([0.55, 0.0])
    m3 = np.array([-0.55, 0.90])

    # --- Panel (a): Two hyperbolas intersecting cleanly at near-field source ---
    ax = axes[0]
    ax.set_title("(a) 两对麦克风 TDOA 双曲线交汇定位", fontsize=FS_TITLE, pad=5)

    S = np.array([0.42, 1.15])
    gx = np.linspace(-1.35, 1.85, 220)
    gy = np.linspace(-0.35, 2.25, 200)
    X, Y = np.meshgrid(gx, gy)
    R1 = np.hypot(X - m1[0], Y - m1[1])
    R2 = np.hypot(X - m2[0], Y - m2[1])
    R3 = np.hypot(X - m3[0], Y - m3[1])

    dr12 = np.linalg.norm(S - m1) - np.linalg.norm(S - m2)
    dr13 = np.linalg.norm(S - m1) - np.linalg.norm(S - m3)

    ax.contour(X, Y, R1 - R2, levels=[dr12], colors=[C_BLUE], linewidths=2.0, zorder=4)
    ax.contour(X, Y, R1 - R3, levels=[dr13], colors=[C_GREEN], linewidths=2.0, zorder=4)

    # Far-field asymptote for horizontal pair (1, 2)
    cos_a = dr12 / np.linalg.norm(m2 - m1)
    sin_a = math.sqrt(max(0.0, 1.0 - cos_a**2))
    r_line = np.linspace(0.0, 2.48, 40)
    ax.plot(r_line * cos_a, r_line * sin_a, color=C_BLUE, lw=1.25, ls="--", alpha=0.72, zorder=3)

    for m, lbl, (dx, dy) in ((m1, "$M_1$", (-0.08, -0.18)), (m2, "$M_2$", (0.10, -0.18)), (m3, "$M_3$", (-0.26, 0.04))):
        ax.scatter([m[0]], [m[1]], s=48, color=C_MAIN, edgecolor="white", lw=0.8, zorder=6)
        ax.text(m[0] + dx, m[1] + dy, lbl, fontsize=9.6, color=C_MAIN, fontweight="semibold", ha="center", va="center")

    ax.scatter([S[0]], [S[1]], s=105, marker="*", color=C_RED, edgecolor="white", lw=0.7, zorder=7)
    ax.text(
        S[0] + 0.12,
        S[1] - 0.14,
        "近场声源 $S$",
        fontsize=9.6,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="top",
        bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.86),
        zorder=8,
    )

    ax.text(0.76, 2.02, "双曲线对 (1,2)", fontsize=9.3, color=C_BLUE, fontweight="semibold", ha="left")
    ax.annotate(
        "远场渐近线",
        xy=(0.15, 0.45),
        xytext=(-0.74, 0.36),
        fontsize=9.1,
        color=C_BLUE,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.1),
        zorder=7,
    )
    ax.text(1.36, 1.28, "双曲线对 (1,3)", fontsize=9.3, color=C_GREEN, fontweight="semibold", ha="center")

    ax.set_xlim(-1.35, 1.85)
    ax.set_ylim(-0.35, 2.25)
    ax.set_aspect("equal")
    ax.set_xlabel("$x$ (m)")
    ax.set_ylabel("$y$ (m)")
    ax.grid(True)

    # --- Panel (b): Near-field vs Far-field uncertainty under fixed +-Delta tau ---
    ax = axes[1]
    ax.set_title(r"(b) 固定时延误差 $\pm\Delta\tau$ 下的近/远场不确定区", fontsize=FS_TITLE, pad=5)

    gx2 = np.linspace(-1.25, 2.25, 260)
    gy2 = np.linspace(-0.35, 3.55, 280)
    X2, Y2 = np.meshgrid(gx2, gy2)
    D1 = np.hypot(X2 - m1[0], Y2 - m1[1])
    D2 = np.hypot(X2 - m2[0], Y2 - m2[1])
    D3 = np.hypot(X2 - m3[0], Y2 - m3[1])

    # Two sources clearly separated in range; S_far diamond sits fully inside ylim=[-0.35, 3.55] with generous margin
    S_near = np.array([0.28, 0.85])
    S_far = np.array([1.05, 2.15])
    dr_err = 0.042

    for src, col, tint in ((S_near, C_GREEN, "#9CD2C5"), (S_far, C_RED, "#E8A695")):
        t12 = np.linalg.norm(src - m1) - np.linalg.norm(src - m2)
        t13 = np.linalg.norm(src - m1) - np.linalg.norm(src - m3)
        ax.contour(X2, Y2, D1 - D2, levels=[t12 - dr_err, t12 + dr_err], colors=[col], linewidths=0.7, linestyles="--", alpha=0.40, zorder=2)
        ax.contour(X2, Y2, D1 - D3, levels=[t13 - dr_err, t13 + dr_err], colors=[col], linewidths=0.7, linestyles=":", alpha=0.40, zorder=2)
        inside = np.maximum(np.abs((D1 - D2) - t12), np.abs((D1 - D3) - t13))
        ax.contourf(X2, Y2, inside, levels=[0.0, dr_err], colors=[tint], alpha=0.86, zorder=4)
        ax.contour(X2, Y2, inside, levels=[dr_err], colors=[col], linewidths=1.45, zorder=5)
        ax.scatter([src[0]], [src[1]], s=34, color=col, edgecolor="white", lw=0.7, zorder=6)

    for m in (m1, m2, m3):
        ax.scatter([m[0]], [m[1]], s=42, color=C_MAIN, edgecolor="white", lw=0.8, zorder=6)
    ax.text(0.0, -0.10, "L 型三麦阵列", fontsize=9.1, color=C_MAIN, ha="center", va="top")

    ax.annotate(
        "近场：交角大\n误差区紧致",
        xy=(0.42, 0.85),
        xytext=(1.12, 0.56),
        fontsize=9.3,
        color=C_GREEN,
        fontweight="semibold",
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.2),
        zorder=7,
    )
    ax.annotate(
        "远场：双曲线近乎平行\n径向距离误差剧烈拉长",
        xy=(0.94, 2.22),
        xytext=(-1.16, 2.58),
        fontsize=9.3,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.90),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2),
        zorder=7,
    )

    ax.set_xlim(-1.25, 2.25)
    ax.set_ylim(-0.35, 3.55)
    ax.set_aspect("equal")
    ax.set_xlabel("$x$ (m)")
    ax.set_ylabel("$y$ (m)")
    ax.grid(True)

    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.15, wspace=0.20)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig95: MUSIC Subspace Orthogonality & Spatial Smoothing (Ch 04 §4.6)
# ---------------------------------------------------------------------------


def fig95_music_subspace_smoothing() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.20), gridspec_kw={"width_ratios": [0.92, 1.18]})
    set_clean_suptitle(fig, "MUSIC 子空间正交性与相干多径空间平滑", y=0.98)

    # --- Panel (a): Signal subspace U_s perp Noise subspace U_n ---
    ax = axes[0]
    ax.set_title(r"(a) 信号子空间 $\mathcal{U}_s \perp$ 噪声子空间 $\mathcal{U}_n$", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-0.26, 5.42)
    ax.set_ylim(-0.26, 4.24)
    ax.axis("off")

    plane = Polygon([(0.12, 0.95), (4.15, 0.72), (5.20, 2.15), (1.17, 2.38)], closed=True, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.45, zorder=1)
    ax.add_patch(plane)
    ax.text(2.45, 0.88, r"信号子空间 $\mathcal{U}_s$", fontsize=9.8, color=C_BLUE, fontweight="semibold", ha="center", va="bottom", zorder=2)

    O = (1.92, 1.52)
    _arrow(ax, O, (1.92, 3.92), color=C_RED, lw=2.0, ms=12, zorder=4)
    ax.text(2.04, 3.76, r"噪声子空间 $\mathcal{U}_n$ ($\mathbf{E}_n$)", fontsize=9.8, color=C_RED, fontweight="semibold", ha="left", va="center")
    ax.plot([1.92, 2.16, 2.16], [1.78, 1.76, 1.50], color=C_RED, lw=1.15, zorder=4)

    # Both true steering vectors comfortably inside U_s with zero border collision
    a1_end = (3.32, 1.32)
    a2_end = (3.12, 1.88)
    _arrow(ax, O, a1_end, color=C_BLUE, lw=2.1, ms=11.5, zorder=5)
    _arrow(ax, O, a2_end, color=C_GREEN, lw=2.0, ms=11.5, zorder=5)
    ax.text(a1_end[0] + 0.10, a1_end[1] + 0.04, r"$\vec{a}(\theta_1)$", fontsize=10.4, color=C_BLUE, fontweight="semibold", ha="left", va="bottom")
    ax.text(a2_end[0] + 0.08, a2_end[1] + 0.02, r"$\vec{a}(\theta_2)$", fontsize=10.4, color=C_GREEN, fontweight="semibold", ha="left", va="center")

    trial_end = (0.68, 3.22)
    foot = (0.68, 1.62)
    _arrow(ax, O, trial_end, color=C_ORANGE, lw=1.85, ls="--", ms=11, zorder=5)
    ax.plot([trial_end[0], foot[0]], [trial_end[1], foot[1]], color=C_RED, lw=1.6, ls=":", zorder=4)
    ax.plot([O[0], foot[0]], [O[1], foot[1]], color=C_MUTED, lw=1.0, ls=":", zorder=3)
    ax.scatter([foot[0]], [foot[1]], s=20, color=C_MUTED, zorder=4)
    ax.text(trial_end[0] - 0.04, trial_end[1] + 0.14, r"试探向量 $\vec{a}(\theta)$", fontsize=9.5, color="#8C530E", fontweight="semibold", ha="left", va="bottom")
    ax.text(
        0.58,
        2.42,
        r"$\mathbf{E}_n^H\vec{a}(\theta)\neq \vec{0}$",
        fontsize=9.5,
        color=C_RED,
        ha="right",
        va="center",
        bbox=dict(boxstyle="round,pad=0.10", fc=PAPER_BG, ec="none", alpha=0.88),
    )

    _card(
        ax,
        2.56,
        0.16,
        5.20,
        0.58,
        r"真方向满足 $\|\mathbf{E}_n^H\vec{a}(\theta_i)\|=0 \Rightarrow$ MUSIC 伪谱出现尖峰",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=0.95,
        radius=0.08,
    )

    # --- Panel (b): Coherent rank collapse & overlapping FBSS subarrays ---
    ax = axes[1]
    ax.set_title("(b) 相干多径秩坍缩与前后向空间平滑", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-0.18, 10.18)
    ax.set_ylim(-0.08, 8.05)
    ax.axis("off")

    _card(
        ax,
        5.0,
        6.72,
        9.96,
        1.94,
        "相干多径（直达声 + 完全相关反射）\n"
        r"合并为单合成导向矢量 $\vec{a}(\theta_1)+\gamma\vec{a}(\theta_2)$"
        "\n信号协方差秩 $2 \\to 1$（子空间坍缩，双峰合并失效）",
        fc=TINT_RED,
        ec=C_RED,
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.2,
        radius=0.14,
    )

    _arrow(ax, (5.0, 5.70), (5.0, 5.04), color=C_MAIN, lw=1.6, ms=11.5, zorder=5)
    ax.text(5.28, 5.38, "重叠子阵前后向平均 (FBSS)", ha="left", va="center", fontsize=9.5, color=C_MAIN, fontweight="semibold")

    _card(ax, 5.0, 2.54, 9.96, 4.82, "", fc=AXES_BG, ec=C_BORDER, lw=1.1, radius=0.14, zorder=1)

    xs = np.linspace(1.65, 8.35, 6)
    ym = 4.52
    ax.plot([xs[0] - 0.3, xs[-1] + 0.3], [ym, ym], color="#B0B7BF", lw=1.2, zorder=2)
    for idx, xm in enumerate(xs, start=1):
        ax.scatter([xm], [ym], s=105, color=C_BLUE, edgecolor="white", lw=1.0, zorder=4)
        ax.text(xm, ym, str(idx), ha="center", va="center", fontsize=9.5, color="white", fontweight="semibold", zorder=5)

    subarrays = [
        (xs[0] - 0.28, xs[3] + 0.28, 3.80, C_BLUE, "子阵 1 {1,2,3,4}"),
        (xs[1] - 0.28, xs[4] + 0.28, 3.04, C_GREEN, "子阵 2 {2,3,4,5}"),
        (xs[2] - 0.28, xs[5] + 0.28, 2.28, C_ORANGE, "子阵 3 {3,4,5,6}"),
    ]
    for x1, x2, yb, col, lbl in subarrays:
        ax.plot([x1, x1, x2, x2], [yb + 0.16, yb, yb, yb + 0.16], color=col, lw=1.75, zorder=4)
        ax.text(0.5 * (x1 + x2), yb - 0.06, lbl, ha="center", va="top", fontsize=9.5, color=col, fontweight="semibold", zorder=5)

    _card(
        ax,
        5.0,
        0.92,
        9.60,
        1.16,
        "平均子阵与共轭倒序协方差 → 恢复满秩 2\n（代价：有效阵元孔径缩小）",
        fc=TINT_GREEN,
        ec=C_GREEN,
        tc=C_GREEN,
        fontsize=9.5,
        fontweight="semibold",
        lw=1.1,
        radius=0.10,
        zorder=4,
    )

    fig.subplots_adjust(left=0.02, right=0.99, top=0.85, bottom=0.03, wspace=0.04)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig96: MVDR Whitening Geometry & Diagonal Loading Continuum (Ch 05 §5.4)
# ---------------------------------------------------------------------------


def fig96_mvdr_whitening_loading() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.45), gridspec_kw={"width_ratios": [1.28, 0.96]})
    set_clean_suptitle(fig, "MVDR 噪声白化几何直觉与对角加载连续权衡", y=0.98)

    # --- Panel (a): Noise covariance ellipse -> Whitened unit circle with dual transforms ---
    ax = axes[0]
    ax.set_title("(a) 噪声白化与 MVDR 权重偏转几何", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(-0.18, 11.58)
    ax.set_ylim(-0.12, 8.42)
    ax.axis("off")

    # Left card: original space with noise covariance ellipse x^H R_nn^{-1} x = 1
    _card(ax, 2.25, 4.78, 4.62, 6.18, "", fc=AXES_BG, ec=C_BORDER, lw=1.0, radius=0.14, zorder=1)
    ax.text(2.25, 7.46, "原空间（有色强干扰）", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold", zorder=3)

    ang_int = math.radians(30.0)
    U = np.array([[math.cos(ang_int), -math.sin(ang_int)], [math.sin(ang_int), math.cos(ang_int)]])
    evals = np.array([2.1**2, 0.55**2])
    R_inv = U @ np.diag(1.0 / evals) @ U.T
    R_invhalf = U @ np.diag(1.0 / np.sqrt(evals)) @ U.T

    a_vec = np.array([math.cos(math.radians(74.0)), math.sin(math.radians(74.0))])
    w_mvdr = R_inv @ a_vec
    w_mvdr = w_mvdr / np.linalg.norm(w_mvdr) * 1.48

    oL = np.array([2.25, 4.78])
    th_e = np.linspace(0, 2 * np.pi, 120)
    ell = (U @ np.vstack([1.62 * np.cos(th_e), 0.45 * np.sin(th_e)])).T + oL
    ax.fill(ell[:, 0], ell[:, 1], facecolor=TINT_RED, edgecolor=C_RED, lw=1.45, alpha=0.88, zorder=2)
    # Dashed principal interference axis along major axis of noise covariance ellipse
    maj_u = U[:, 0]
    ax.plot(
        [oL[0] - 1.56 * maj_u[0], oL[0] + 1.56 * maj_u[0]],
        [oL[1] - 1.56 * maj_u[1], oL[1] + 1.56 * maj_u[1]],
        color=C_RED,
        lw=0.9,
        ls=":",
        alpha=0.75,
        zorder=3,
    )
    ax.text(oL[0] + 1.12, oL[1] - 0.52, "强干扰主轴", fontsize=9.5, color=C_RED, ha="center", va="top", zorder=4)
    ax.text(
        2.25,
        3.16,
        "噪声协方差椭圆\n" + r"$\vec{x}^H\mathbf{R}_{nn}^{-1}\vec{x}=1$",
        fontsize=9.5,
        color=C_RED,
        ha="center",
        va="center",
        linespacing=1.18,
        zorder=4,
    )

    a_end = oL + 1.50 * a_vec
    w_end = oL + w_mvdr
    _arrow(ax, tuple(oL), tuple(a_end), color=C_BLUE, lw=2.0, ms=11.5, zorder=5)
    _arrow(ax, tuple(oL), tuple(w_end), color=C_GREEN, lw=2.0, ms=11.5, zorder=5)
    ax.text(a_end[0] + 0.14, a_end[1] + 0.02, r"$\vec{a}$", fontsize=10.5, color=C_BLUE, fontweight="semibold", ha="left", va="center")
    ax.text(w_end[0] - 0.10, w_end[1] + 0.06, r"$\vec{w}_{\mathrm{MVDR}}$", fontsize=10.0, color=C_GREEN, fontweight="semibold", ha="right", va="bottom")
    ax.text(2.25, 2.26, "避开干扰主轴\n且保持无失真", ha="center", va="center", fontsize=9.5, color=C_MUTED, linespacing=1.16)

    # Middle dual-transform zone: explicit covariant whitening & contravariant weight transform
    _arrow(ax, (4.66, 5.80), (6.74, 5.80), color=C_BLUE, lw=1.65, ms=11.0, zorder=5)
    ax.text(5.70, 6.06, "数据/导向白化", ha="center", va="bottom", fontsize=9.5, color=C_BLUE, fontweight="semibold")
    ax.text(5.70, 5.56, r"$\tilde{\vec{a}}=\mathbf{R}_{nn}^{-1/2}\vec{a}$", ha="center", va="top", fontsize=9.5, color=C_BLUE)

    _arrow(ax, (4.66, 3.70), (6.74, 3.70), color=C_GREEN, lw=1.65, ms=11.0, zorder=5)
    ax.text(5.70, 3.96, "反变权重", ha="center", va="bottom", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(5.70, 3.46, r"$\tilde{\vec{w}}=\mathbf{R}_{nn}^{+1/2}\vec{w}$", ha="center", va="top", fontsize=9.5, color=C_GREEN)

    # Right card: whitened isotropic space
    _card(ax, 9.15, 4.78, 4.62, 6.18, "", fc=AXES_BG, ec=C_BORDER, lw=1.0, radius=0.14, zorder=1)
    ax.text(9.15, 7.46, "白化空间（各向同性）", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold", zorder=3)

    oR = np.array([9.15, 4.72])
    ax.add_patch(Circle(tuple(oR), 0.96, facecolor=TINT_RED, edgecolor=C_RED, lw=1.45, alpha=0.82, zorder=2))
    ax.text(9.15, 3.16, "白噪声圆\n" + r"$\|\tilde{\vec{x}}\|_2^2=1$", fontsize=9.5, color=C_RED, ha="center", va="center", linespacing=1.18, zorder=4)

    a_tilde = R_invhalf @ a_vec
    a_tilde = a_tilde / np.linalg.norm(a_tilde)
    perp = np.array([-a_tilde[1], a_tilde[0]]) * 0.16
    # Cleanly separated parallel arrows with distinct lengths & zero arrowhead crowding
    _arrow(ax, tuple(oR - perp), tuple(oR - perp + 1.38 * a_tilde), color=C_BLUE, lw=2.0, ms=11.0, zorder=5)
    _arrow(ax, tuple(oR + perp), tuple(oR + perp + 1.56 * a_tilde), color=C_GREEN, lw=2.0, ms=11.0, zorder=5)
    tip_a = oR - perp + 1.42 * a_tilde
    tip_w = oR + perp + 1.62 * a_tilde
    ax.text(tip_a[0] + 0.14, tip_a[1] - 0.02, r"$\tilde{\vec{a}}$", fontsize=10.5, color=C_BLUE, fontweight="semibold", ha="left", va="center")
    ax.text(tip_w[0] - 0.12, tip_w[1] + 0.06, r"$\tilde{\vec{w}}$", fontsize=10.5, color=C_GREEN, fontweight="semibold", ha="right", va="bottom")
    ax.text(9.15, 2.26, r"退化为匹配滤波（$\tilde{\vec{w}} \parallel \tilde{\vec{a}}$）", ha="center", va="center", fontsize=9.5, color=C_MUTED)

    _card(
        ax,
        5.70,
        0.72,
        11.46,
        1.10,
        r"$\tilde{\vec{w}} \propto \tilde{\vec{a}} \Leftrightarrow \mathbf{R}_{nn}^{+1/2}\vec{w} \propto \mathbf{R}_{nn}^{-1/2}\vec{a} \Leftrightarrow \vec{w}_{\mathrm{MVDR}} \propto \mathbf{R}_{nn}^{-1}\vec{a}$",
        fc=TINT_BLUE,
        ec="#B8CEE0",
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.0,
        radius=0.10,
    )

    # --- Panel (b): Diagonal loading alpha_dl continuum (real 6-mic ULA endfire) ---
    ax = axes[1]
    ax.set_title(r"(b) 对角加载 $\alpha_{\mathrm{dl}}$ 的指向性与稳健性权衡", fontsize=FS_TITLE, pad=7)

    c, M, d, f = 343.0, 6, 0.025, 1000.0
    pos = np.arange(M) * d
    Gamma = np.sinc(2.0 * f * np.abs(pos[:, None] - pos[None, :]) / c)
    a_steer = np.exp(-1j * 2.0 * np.pi * f * pos / c)

    alphas = np.logspace(-4.0, 1.6, 140)
    di_db = np.empty_like(alphas)
    wng_db = np.empty_like(alphas)
    for i, al in enumerate(alphas):
        w = np.linalg.solve(Gamma + al * np.eye(M), a_steer)
        w = w / (a_steer.conj() @ w)
        di_db[i] = 10.0 * np.log10(1.0 / np.real(w.conj() @ Gamma @ w))
        wng_db[i] = 10.0 * np.log10(1.0 / np.real(w.conj() @ w))

    ax.axvspan(0.05, 0.6, facecolor="#CFE8DF", alpha=0.60, zorder=0)
    ax.text(0.17, 16.5, "示例加载区间", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    ax.plot(alphas, di_db, color=C_BLUE, lw=2.1, label="指向性指数 DI (dB)", zorder=4)
    ax.plot(alphas, wng_db, color=C_RED, lw=2.1, ls="--", label="白噪声增益 WNG (dB)", zorder=4)

    ax.text(1.4e-4, 13.0, "超指向 MVDR\n高 DI、易脆弱", fontsize=9.5, color=C_BLUE, ha="left", va="bottom", linespacing=1.15)
    ax.text(32.0, 9.2, "退化为 DSB\n高稳健 WNG", fontsize=9.5, color=C_RED, ha="right", va="bottom", linespacing=1.15)

    ax.set_xscale("log")
    ax.set_xlim(1e-4, 40.0)
    ax.set_ylim(-20.0, 20.2)
    ax.set_yticks([-20, -15, -10, -5, 0, 5, 10, 15])
    ax.set_xlabel(r"相对对角加载量 $\alpha_{\mathrm{dl}}$")
    ax.set_ylabel("阵列增益指标 (dB)")
    ax.grid(True, which="major")
    ax.legend(loc="lower right", frameon=True, fontsize=9.4, borderpad=0.35)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.14, wspace=0.14)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig97: Neural Mask-Guided Analytical Beamforming (Ch 05 §5.9, Ch 08 & 15)
# ---------------------------------------------------------------------------


def fig97_mask_guided_beamforming() -> plt.Figure:
    fig, ax = plt.subplots(1, 1, figsize=(9.5, 4.05))
    set_clean_suptitle(fig, "神经时频掩码导引解析波束形成（混合架构桥）", y=0.97)
    ax.set_xlim(0.0, 11.20)
    ax.set_ylim(0.0, 4.82)
    ax.axis("off")

    side_box = FancyBboxPatch(
        (1.88, 2.24),
        9.10,
        2.40,
        boxstyle="round,pad=0.0,rounding_size=0.14",
        facecolor=AXES_BG,
        edgecolor=C_BLUE,
        linewidth=1.35,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(side_box)
    ax.text(
        2.12,
        4.34,
        "非线性旁路：仅估计空间统计量与权重（不直接修改语音波形）",
        ha="left",
        va="center",
        fontsize=9.8,
        color=C_BLUE,
        fontweight="semibold",
        zorder=2,
    )

    _card(ax, 3.24, 3.16, 2.32, 1.24, "神经网络估计掩码\n$m_s(k,\\ell),\\,m_n(k,\\ell)$", fc=TINT_BLUE, ec=C_BLUE, fontsize=9.8, radius=0.10)
    _card(ax, 5.96, 3.16, 2.34, 1.24, "加权空间协方差\n$\\hat{\\mathbf{R}}_{ss}(k),\\,\\hat{\\mathbf{R}}_{nn}(k)$", fc=TINT_PURPLE, ec=C_PURPLE, fontsize=9.8, radius=0.10)
    _card(ax, 8.54, 3.16, 2.02, 1.24, "解析求解\nMVDR / GEV\n复权重 $\\vec{w}(k)$", fc=TINT_ORANGE, ec=C_ORANGE, fontsize=9.6, radius=0.10)

    _arrow(ax, (4.42, 3.16), (4.77, 3.16), color=C_MAIN, lw=1.5, ms=11)
    _arrow(ax, (7.15, 3.16), (7.51, 3.16), color=C_MAIN, lw=1.5, ms=11)

    main_box = FancyBboxPatch(
        (0.15, 0.24),
        10.90,
        1.72,
        boxstyle="round,pad=0.0,rounding_size=0.14",
        facecolor=TINT_GREEN,
        edgecolor=C_GREEN,
        linewidth=1.45,
        zorder=1,
    )
    ax.add_patch(main_box)
    ax.text(
        0.38,
        0.48,
        "权重固定时，主路对各通道的复频谱作线性组合",
        ha="left",
        va="center",
        fontsize=9.7,
        color=C_GREEN,
        fontweight="semibold",
        zorder=2,
    )

    _card(ax, 1.18, 1.24, 1.84, 0.90, "多通道 STFT\n$\\vec{x}(k,\\ell)$", fc=AXES_BG, ec=C_GREEN, fontsize=9.8, fontweight="semibold", radius=0.10)

    ax.plot([1.18, 1.18], [1.70, 3.16], color=C_BLUE, lw=1.5, zorder=4)
    _arrow(ax, (1.18, 3.16), (2.06, 3.16), color=C_BLUE, lw=1.5, ms=11, zorder=4)
    ax.text(1.30, 2.50, "特征输入", ha="left", va="center", fontsize=9.5, color=C_BLUE)

    mul_x, mul_y = 8.10, 1.24
    ax.add_patch(Circle((mul_x, mul_y), 0.36, facecolor=AXES_BG, edgecolor=C_GREEN, lw=2.0, zorder=5))
    ax.text(mul_x, mul_y, r"$\vec{w}^H\vec{x}$", ha="center", va="center", fontsize=10.5, color=C_GREEN, fontweight="semibold", zorder=6)

    _arrow(ax, (2.12, 1.24), (mul_x - 0.38, 1.24), color=C_GREEN, lw=2.2, ms=13, zorder=4)
    ax.text(4.92, 1.42, "原始多通道复频谱直通（未经神经网络改写）", ha="center", va="bottom", fontsize=9.6, color=C_GREEN)

    ax.plot([8.54, 8.54, mul_x], [2.52, 2.08, 2.08], color=C_ORANGE, lw=1.95, zorder=5)
    _arrow(ax, (mul_x, 2.08), (mul_x, 1.62), color=C_ORANGE, lw=1.95, ms=12.5, zorder=5)
    ax.text(8.70, 2.10, "注入复权重", ha="left", va="center", fontsize=9.5, color="#8C530E", fontweight="semibold")

    _arrow(ax, (mul_x + 0.38, 1.24), (8.80, 1.24), color=C_GREEN, lw=2.0, ms=12, zorder=4)
    _card(ax, 9.34, 1.24, 1.04, 0.76, "iSTFT", fc=AXES_BG, ec=C_GREEN, fontsize=10.0, fontweight="semibold", radius=0.09)
    _arrow(ax, (9.88, 1.24), (10.18, 1.24), color=C_GREEN, lw=2.0, ms=12, zorder=4)
    ax.text(10.58, 1.24, "估计\n$\\hat{s}[n]$", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.89, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig98: AEC Bulk Delay, Room Tail Length & Reference Tap Anatomy (Ch 06 §6.7)
# ---------------------------------------------------------------------------


def fig98_aec_delay_tail_tap() -> plt.Figure:
    fig = plt.figure(figsize=(9.5, 5.10))
    set_clean_suptitle(fig, "回声大延迟、房间尾长与参考信号取点解剖", y=0.98)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.42, 1.0], hspace=0.26, left=0.07, right=0.97, top=0.89, bottom=0.11)

    ax = fig.add_subplot(gs[0])
    ax.set_xlim(0.0, 12.25)
    ax.set_ylim(-0.08, 4.24)
    ax.axis("off")
    ax.text(0.04, 4.04, "(a) 物理链路、参考取点（T2 vs T5）与 AEC 减法闭环", fontsize=10.8, fontweight="semibold", color=C_MAIN, ha="left", va="center")

    # Hardware-accurate playback-acoustic-capture chain with near-end s[n] & subtraction closed loop:
    # 远端流 -> [T2] -> EQ/DRC/Smart PA -> [T5 推荐数字环回] -> DAC+功放 -> 扬声器 -> 声学路径 -> 麦克风+ADC (+ s[n]) -> Σ -> e[n] -> 反馈回 AEC
    y_top = 2.54
    blocks = [
        (0.56, 1.04, "远端流\n$x[n]$", TINT_BLUE, C_BLUE),
        (2.44, 2.04, "EQ / DRC / Smart PA\n（非线性）", TINT_ORANGE, C_ORANGE),
        (4.46, 1.16, "DAC +\n功放", TINT_ORANGE, C_ORANGE),
        (5.72, 0.86, "扬声器", TINT_RED, C_RED),
        (7.88, 1.16, "麦克风\n+ ADC", TINT_BLUE, C_BLUE),
    ]
    for cx, bw, txt, fc, ec in blocks:
        _card(ax, cx, y_top, bw, 0.90, txt, fc=fc, ec=ec, fontsize=9.2, radius=0.09)

    _arrow(ax, (1.09, y_top), (1.41, y_top), color=C_MAIN, lw=1.4, ms=9.5)
    _arrow(ax, (3.47, y_top), (3.87, y_top), color=C_MAIN, lw=1.4, ms=9.5)
    _arrow(ax, (5.05, y_top), (5.28, y_top), color=C_MAIN, lw=1.4, ms=9.5)

    # Acoustic echo path (sine wave)
    xw = np.linspace(6.18, 7.12, 60)
    yw = y_top + 0.085 * np.sin(2.0 * np.pi * 3.0 * (xw - 6.18) / 0.94)
    ax.plot(xw, yw, color=C_RED, lw=1.6, zorder=4)
    _arrow(ax, (7.06, y_top), (7.29, y_top), color=C_RED, lw=1.5, ms=9.5)
    ax.text(6.66, y_top + 0.34, "声学回声 $y[n]$", ha="center", va="bottom", fontsize=9.1, color=C_RED, fontweight="semibold")

    # Near-end speech s[n] + room noise v[n] entering Microphone + ADC from above
    _card(ax, 7.88, 3.52, 2.15, 0.48, "近端语音 $s[n]$ (+底噪)", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.0, fontweight="semibold", lw=1.1, radius=0.08)
    _arrow(ax, (7.88, 3.27), (7.88, 3.01), color=C_PURPLE, lw=1.5, ms=9.5)

    # Mic signal d[n] -> Subtraction node Σ -> Residual e[n]
    sum_cx, sum_cy = 9.72, y_top
    _arrow(ax, (8.47, y_top), (sum_cx - 0.30, sum_cy), color=C_BLUE, lw=1.55, ms=10.0)
    ax.text(8.94, y_top + 0.16, "$d[n]$", ha="center", va="bottom", fontsize=9.2, color=C_BLUE, fontweight="semibold")
    ax.add_patch(Circle((sum_cx, sum_cy), 0.28, facecolor="white", edgecolor=C_MAIN, lw=1.45, zorder=5))
    ax.text(sum_cx, sum_cy, "Σ", ha="center", va="center", fontsize=11.0, color=C_MAIN, fontweight="semibold", zorder=6)
    ax.text(sum_cx - 0.40, sum_cy - 0.18, "+", ha="center", va="center", fontsize=10.0, color=C_BLUE, fontweight="semibold", zorder=6)
    ax.text(sum_cx - 0.20, sum_cy - 0.42, "−", ha="center", va="center", fontsize=11.0, color=C_GREEN, fontweight="semibold", zorder=6)

    # Output residual e[n]
    _arrow(ax, (sum_cx + 0.28, sum_cy), (11.12, sum_cy), color=C_GREEN, lw=1.7, ms=10.5)
    _card(ax, 11.62, sum_cy, 1.06, 0.78, "残差\n$e[n]$", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.2, fontweight="semibold", lw=1.3, radius=0.09)

    # Early Tap T2 (before EQ/DRC/Smart PA)
    tx_a = 1.24
    ax.scatter([tx_a], [y_top], s=34, color=C_RED, zorder=6)
    ax.plot([tx_a, tx_a], [y_top, 0.40], color=C_RED, lw=1.35, ls="--", zorder=3)
    _arrow(ax, (tx_a, 0.40), (1.72, 0.40), color=C_RED, lw=1.35, ls="--", ms=9.5, zorder=4)
    _card(
        ax,
        4.32,
        0.40,
        5.12,
        0.60,
        "T2（EQ/DRC 前）：含非线性失配，收敛差",
        fc=TINT_RED,
        ec=C_RED,
        tc=C_RED,
        fontsize=9.2,
        ls="--",
        lw=1.1,
        radius=0.08,
    )

    # Recommended Digital Loopback Tap T5 (STRICTLY BEFORE DAC + 功放)
    tx_b = 3.66
    ax.scatter([tx_b], [y_top], s=38, color=C_GREEN, zorder=6)
    ax.plot([tx_b, tx_b], [y_top, 1.26], color=C_GREEN, lw=1.8, zorder=4)
    _arrow(ax, (tx_b, 1.26), (5.52, 1.26), color=C_GREEN, lw=1.8, ms=10.5, zorder=4)
    ax.text(
        4.62,
        1.38,
        "T5（推荐数字环回）",
        ha="center",
        va="bottom",
        fontsize=9.2,
        color=C_GREEN,
        fontweight="semibold",
    )
    _card(ax, 6.56, 1.26, 2.04, 0.68, "大延迟对齐补偿", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.2, fontweight="semibold", radius=0.08)
    _arrow(ax, (7.59, 1.26), (8.68, 1.26), color=C_GREEN, lw=1.8, ms=10.5, zorder=4)

    # Adaptive AEC Filter block below Σ -> produces y_hat[n] into Σ(-)
    _card(ax, 9.72, 1.26, 2.04, 0.78, "自适应 AEC 滤波器\n$\\hat{y}[n]$", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.1, fontweight="semibold", radius=0.09)
    _arrow(ax, (sum_cx, 1.66), (sum_cx, sum_cy - 0.29), color=C_GREEN, lw=1.75, ms=10.0, zorder=4)
    ax.text(sum_cx + 0.14, 1.96, r"$\hat{y}[n]$", ha="left", va="center", fontsize=9.2, color=C_GREEN, fontweight="semibold")

    # Closed-loop adaptation feedback from e[n] back to Adaptive AEC Filter
    fb_x = 10.88
    ax.scatter([fb_x], [sum_cy], s=26, color=C_GREEN, zorder=6)
    ax.plot([fb_x, fb_x], [sum_cy, 0.50], color=C_GREEN, lw=1.45, ls="--", zorder=3)
    ax.plot([fb_x, 9.72], [0.50, 0.50], color=C_GREEN, lw=1.45, ls="--", zorder=3)
    _arrow(ax, (9.72, 0.50), (9.72, 0.86), color=C_GREEN, lw=1.45, ls="--", ms=9.5, zorder=4)
    ax.text(10.30, 0.16, "误差反馈更新权重", ha="center", va="center", fontsize=8.8, color=C_GREEN, fontweight="semibold")

    # --- Bottom tier ---
    ax2 = fig.add_subplot(gs[1])
    ax2.set_title("(b) 等效回声路径冲激响应与滤波器抽头预算", fontsize=10.8, loc="left", pad=4, fontweight="semibold")

    t_bulk = 80.0
    t_tail_end = 210.0
    ax2.axvspan(0.0, t_bulk, facecolor=TINT_ORANGE, alpha=0.68, zorder=0)
    ax2.axvspan(t_bulk, t_tail_end, facecolor=TINT_BLUE, alpha=0.55, zorder=0)

    rng = np.random.default_rng(2026098)
    t_imp = np.linspace(t_bulk, t_tail_end, 42)
    amp = np.exp(-(t_imp - t_bulk) / 36.0) * (0.45 + 0.55 * rng.random(t_imp.size))
    amp[0] = 1.0
    ax2.vlines(t_imp, 0.0, amp, color=C_BLUE, lw=1.55, zorder=4)
    ax2.axhline(0.0, color=C_MAIN, lw=0.9, zorder=3)

    ax2.text(
        40.0,
        0.66,
        "系统与声学大延迟\n$\\tau_{\\mathrm{bulk}} \\approx 80\\ \\mathrm{ms}$（纯零死区）",
        ha="center",
        va="center",
        fontsize=9.5,
        color="#8C530E",
        fontweight="semibold",
    )
    ax2.text(
        148.0,
        0.78,
        "有效房间冲激尾长 $L_{\\mathrm{tail}} \\approx 130\\ \\mathrm{ms}$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
    )

    _arrow(ax2, (0.0, -0.29), (t_tail_end, -0.29), color=C_RED, lw=1.45, style="<->", ms=9, zorder=5)
    ax2.text(105.0, -0.23, "未对齐：须覆盖 210 ms（前 80 ms 抽头全浪费）", ha="center", va="bottom", fontsize=9.5, color=C_RED, fontweight="semibold")

    _arrow(ax2, (t_bulk, -0.62), (t_tail_end, -0.62), color=C_GREEN, lw=1.55, style="<->", ms=9, zorder=5)
    ax2.text(145.0, -0.56, "先对齐大延迟：仅需 130 ms 有效尾长", ha="center", va="bottom", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    ax2.set_xlim(0.0, 230.0)
    ax2.set_ylim(-0.78, 1.16)
    ax2.set_yticks([0.0, 0.5, 1.0])
    ax2.set_xlabel("延迟时间 (ms)")
    ax2.set_ylabel("相对幅度")
    ax2.grid(True, axis="x")

    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig99: Offline WPE Alternating IRLS & Time-Varying Variance Weight (Ch 07 §7.2)
# ---------------------------------------------------------------------------


def fig99_wpe_irls_variance() -> plt.Figure:
    fig = plt.figure(figsize=(9.5, 4.35))
    set_clean_suptitle(fig, r"离线 WPE 交替迭代（IRLS）与时变方差加权 $1/\lambda_{t,f}$", y=0.98)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.16, 1.12], left=0.02, right=0.96, top=0.84, bottom=0.14, wspace=0.18)

    # --- Panel (a): 2-step IRLS alternating loop ---
    ax = fig.add_subplot(gs[0])
    ax.set_title("(a) IRLS 两步交替优化闭环", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-1.42, 12.22)
    ax.set_ylim(-0.08, 8.15)
    ax.axis("off")

    ax.text(-1.18, 7.52, r"混响输入 $\vec{X}_{t,f}$", ha="left", va="center", fontsize=9.5, color=C_MAIN, fontweight="semibold")
    _arrow(ax, (2.48, 7.46), (3.48, 6.82), color=C_MAIN, lw=1.4, ms=10.5)

    # Generously wide cards (w=9.40) so ZH/EN formulas at FS >= 9.5 fit cleanly
    _card(
        ax,
        5.30,
        5.68,
        9.40,
        2.28,
        "步骤 1：固定方差 $\\lambda_{t,f}$，求解加权最小二乘\n"
        r"$\mathbf{G}_f = \arg\min_{\mathbf{G}_f}\sum_t \|\vec{X}_{t,f}-\mathbf{G}_f^H\vec{q}_{t,f}\|^2 / \lambda_{t,f}$",
        fc=TINT_BLUE,
        ec=C_BLUE,
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.35,
        radius=0.14,
        linespacing=1.65,
    )

    _card(
        ax,
        5.30,
        2.50,
        9.40,
        2.02,
        "步骤 2：固定滤波 $\\mathbf{G}_f$，更新目标语音方差\n"
        r"$\lambda_{t,f} \leftarrow \max\!\left(\|\vec{E}_{t,f}\|^2 / M,\ \lambda_{\min}\right)$",
        fc=TINT_GREEN,
        ec=C_GREEN,
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.35,
        radius=0.14,
        linespacing=1.45,
    )

    _arrow(ax, (10.12, 5.26), (10.12, 2.90), color=C_BLUE, lw=1.75, rad=-0.22, ms=11.5)
    ax.text(11.38, 4.08, "残差\n$\\vec{E}_{t,f}$", ha="center", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold")

    _arrow(ax, (0.48, 2.90), (0.48, 5.26), color=C_GREEN, lw=1.75, rad=-0.22, ms=11.5)
    ax.text(-0.68, 4.08, "迭代\n3–5 轮", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    _arrow(ax, (5.30, 1.46), (5.30, 0.96), color=C_MAIN, lw=1.45, ms=10.5)
    _card(
        ax,
        5.30,
        0.48,
        11.50,
        0.82,
        r"收敛输出：$\vec{E}_{t,f} = \vec{X}_{t,f} - \mathbf{G}_f^H\vec{q}_{t,f}$（去混响语音）",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=1.0,
        radius=0.10,
    )

    # --- Panel (b): Aligned 2-strip view (top: envelope, bottom: 1/lambda) ---
    gs_b = gs[1].subgridspec(2, 1, height_ratios=[0.88, 1.18], hspace=0.14)
    ax_top = fig.add_subplot(gs_b[0])
    ax_bot = fig.add_subplot(gs_b[1], sharex=ax_top)
    ax_top.set_title(r"(b) 语音包络与逆方差权重 $1/\lambda_{t,f}$ 的互补机制", fontsize=11.3, x=0.40, pad=6)

    t = np.linspace(0.0, 1.0, 320)
    s1 = np.maximum(np.sin(np.pi * (t - 0.08) / 0.16), 0.0)
    s2 = np.maximum(np.sin(np.pi * (t - 0.56) / 0.16), 0.0)
    burst1 = np.where((t >= 0.08) & (t <= 0.24), s1**1.4, 0.0)
    burst2 = np.where((t >= 0.56) & (t <= 0.72), 0.90 * (s2**1.4), 0.0)
    direct = burst1 + burst2

    dt = t[1] - t[0]
    k_t = np.arange(0, 180) * dt
    reverb_ker = 0.42 * np.exp(-k_t / 0.13)
    reverb_ker[0] = 1.0
    env = np.convolve(direct, reverb_ker)[: t.size]
    env = np.maximum(env / np.max(env), 0.05)

    inv_w = 1.0 / (env**2 + 0.075)
    inv_w = 0.90 * inv_w / np.max(inv_w)

    for sub in (ax_top, ax_bot):
        sub.axvspan(0.08, 0.25, facecolor=TINT_BLUE, alpha=0.55, zorder=0)
        sub.axvspan(0.28, 0.52, facecolor=TINT_RED, alpha=0.40, zorder=0)
        sub.grid(True)
        sub.set_xlim(0.0, 1.0)

    # Top strip: Reverberant speech amplitude envelope + unified 2-column legend cleanly above curves
    ax_top.fill_between(t, 0.0, env, facecolor="#C7DCF0", alpha=0.58, zorder=2)
    (h_env,) = ax_top.plot(t, env, color=C_BLUE, lw=2.0, label="混响语音幅值包络", zorder=4)
    ax_top.set_ylim(0.0, 1.48)
    ax_top.set_yticks([0.0, 0.5, 1.0])
    ax_top.set_ylabel("幅值包络")
    ax_top.tick_params(axis="x", labelbottom=False)

    # Bottom strip: Inverse variance weight 1/lambda_{t,f} with ZERO arrow-curve crossings & ZERO text overlap
    (h_inv,) = ax_bot.plot(t, inv_w, color=C_RED, lw=2.05, ls="--", label=r"逆方差权重 $1/\lambda_{t,f}$", zorder=5)
    ax_bot.scatter([0.20], [float(inv_w[np.argmin(np.abs(t - 0.20))])], s=28, color=C_RED, zorder=6)

    ax_top.legend(
        handles=[h_env, h_inv],
        loc="upper center",
        bbox_to_anchor=(0.50, 1.02),
        ncol=2,
        frameon=True,
        fontsize=9.2,
        borderpad=0.26,
        columnspacing=0.9,
        handlelength=1.8,
    )

    # Annotate flat cap at 0-0.1 s as lambda_min clamping cleanly in lower-left pocket
    ax_bot.annotate(
        r"$\lambda_{\min}$" + "\n限幅",
        xy=(0.045, 0.87),
        xytext=(0.02, 0.34),
        fontsize=9.5,
        color=C_MUTED,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.1,
        bbox=dict(boxstyle="round,pad=0.06", fc=AXES_BG, ec="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=C_MUTED, lw=1.15),
        zorder=7,
    )

    # Route direct-speech and late-reverb callouts cleanly above the trough with generous horizontal spacing
    ax_bot.annotate(
        "强直达段：权重较小\n降低目标抵消风险",
        xy=(0.20, 0.11),
        xytext=(0.35, 1.12),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.10", fc=AXES_BG, ec="none", alpha=0.90),
        arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.35),
        zorder=7,
    )
    ax_bot.annotate(
        "晚期混响段：权重增大\n重点拟合混响尾",
        xy=(0.50, 0.83),
        xytext=(0.79, 1.12),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.10", fc=AXES_BG, ec="none", alpha=0.90),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.25),
        zorder=7,
    )

    ax_bot.set_ylim(0.0, 1.70)
    ax_bot.set_yticks([0.0, 0.5, 1.0])
    ax_bot.set_xlabel("时间 (s)")
    ax_bot.set_ylabel(r"逆权重 $1/\lambda$")

    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig100: Online Causal RLS-WPE & Forgetting Factor Trade-off (Ch 07 §7.4)
# ---------------------------------------------------------------------------


def fig100_online_causal_wpe() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.18), gridspec_kw={"width_ratios": [1.14, 1.00]})
    set_clean_suptitle(fig, "在线因果 RLS-WPE（先预测后更新）与遗忘因子权衡", y=0.98)

    # --- Panel (a): Causal sliding-memory RLS flow ---
    ax = axes[0]
    ax.set_title("(a) 因果逐帧流程（零未来前瞻）", fontsize=FS_TITLE, pad=5)
    ax.set_xlim(-0.12, 11.48)
    ax.set_ylim(-0.08, 7.90)
    ax.axis("off")

    y_tl = 6.42
    _card(ax, 2.02, y_tl, 4.08, 1.28, "历史回归窗\n$t-\\Delta-K+1 \\dots t-\\Delta$", fc=TINT_BLUE, ec=C_BLUE, fontsize=9.5, radius=0.09)
    _card(ax, 5.14, y_tl, 1.88, 1.28, "保护区\n($\\Delta-1$ 帧)", fc=TINT_ORANGE, ec=C_ORANGE, fontsize=9.5, radius=0.09)
    _card(ax, 6.90, y_tl, 1.34, 1.28, "当前\n帧 $t$", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontweight="semibold", fontsize=9.5, radius=0.09)
    _card(ax, 9.48, y_tl, 3.48, 1.28, "未来帧 $t+1\\dots$\n（严格不可见）", fc=TINT_GRAY, ec="#9AA2AA", tc=C_MUTED, ls="--", fontsize=9.5, radius=0.09)

    _arrow(ax, (2.02, 5.74), (1.76, 4.46), color=C_BLUE, lw=1.4, ms=10)
    _arrow(ax, (6.80, 5.74), (2.42, 4.46), color=C_GREEN, lw=1.4, ls="--", ms=10)

    yc = 3.34
    _card(ax, 1.82, yc, 3.36, 2.16, "① 先预测\n用旧滤波 $\\mathbf{G}_{t-1}$\n得输出 $\\vec{e}_t$", fc=TINT_BLUE, ec=C_BLUE, fontsize=9.5, radius=0.12)
    _card(ax, 5.66, yc, 3.36, 2.16, "② 算增益\n由 $\\mathbf{R}_{t-1}^{-1}$ 与 $\\lambda_t$\n求增益 $\\vec{k}_t$", fc=TINT_ORANGE, ec=C_ORANGE, fontsize=9.5, radius=0.12)
    _card(ax, 9.50, yc, 3.36, 2.16, "③ 后更新\n更新 $\\mathbf{G}_t, \\mathbf{R}_t^{-1}$\n（遗忘因子 $\\alpha$）", fc=TINT_GREEN, ec=C_GREEN, fontsize=9.5, radius=0.12)

    _arrow(ax, (3.52, yc), (3.96, yc), color=C_MAIN, lw=1.55, ms=11)
    _arrow(ax, (7.36, yc), (7.80, yc), color=C_MAIN, lw=1.55, ms=11)

    ax.plot([9.50, 9.50, 1.82], [2.22, 1.08, 1.08], color=C_MAIN, lw=1.45, zorder=2)
    _arrow(ax, (1.82, 1.08), (1.82, 2.22), color=C_MAIN, lw=1.45, ms=11, zorder=4)
    # Generously wide card masking the horizontal return line cleanly for both ZH and EN
    _card(ax, 5.66, 1.08, 7.60, 0.84, r"递推至下一帧 $t+1$（仅存历史状态）", fc=AXES_BG, ec=C_BORDER, fontsize=9.5, lw=1.0, radius=0.09, zorder=5)

    # --- Panel (b): Tracking speed vs steady-state variance for alpha in {0.98, 0.995, 0.999} ---
    ax = axes[1]
    ax.set_title("(b) 指数误差模型：恢复速度与稳态值", fontsize=FS_TITLE, pad=5)

    frames = np.linspace(0, 1800, 360)
    t_step = 240.0
    noise_scale = 3.9

    specs = [
        (0.980, C_RED, "-", r"$\alpha = 0.980$（追踪快）"),
        (0.995, C_BLUE, "--", r"$\alpha = 0.995$（均衡）"),
        (0.999, C_GREEN, "-.", r"$\alpha = 0.999$（稳态精）"),
    ]
    for al, col, ls, lbl in specs:
        m_ss = noise_scale * (1.0 - al) / (1.0 + al)
        err = np.full_like(frames, m_ss, dtype=float)
        post = frames >= t_step
        err[post] = m_ss + 1.0 * (al ** (2.0 * (frames[post] - t_step)))
        ax.plot(frames, 10.0 * np.log10(err), color=col, lw=2.0, ls=ls, label=lbl, zorder=4)

    ax.axvline(t_step, color=C_MAIN, lw=1.15, ls=":", alpha=0.8, zorder=2)
    ax.text(t_step + 35, 1.25, "第 240 帧：单位突变", ha="left", va="center", fontsize=9.5, color=C_MAIN, fontweight="semibold")

    ax.annotate(
        "恢复快，但稳态误差高",
        xy=(480, -14.0),
        xytext=(580, -9.8),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.15),
    )
    ax.annotate(
        "稳态最精，但突变收敛慢",
        xy=(1100, -7.2),
        xytext=(920, -2.5),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.15),
    )

    ax.set_xlim(0, 1800)
    ax.set_ylim(-29.5, 3.4)
    ax.set_xlabel("帧号 $t$")
    ax.set_ylabel("模型误差功率 (dB)")
    ax.grid(True)
    ax.legend(loc="lower right", frameon=True, fontsize=9.5, borderpad=0.35)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.14, wspace=0.16)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig101: Frequency-Domain Permutation Ambiguity & PIT (Ch 08 §8.1)
# ---------------------------------------------------------------------------


def fig101_permutation_pit() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.18), gridspec_kw={"width_ratios": [1.08, 1.04]})
    set_clean_suptitle(fig, "频域盲分离排列模糊与置换不变训练（PIT）", y=0.98)

    # --- Panel (a): Cross-frequency permutation ambiguity ---
    ax = axes[0]
    ax.set_title("(a) 频域独立分离导致跨频排列错位", fontsize=11.2, x=0.54, pad=5)
    ax.set_xlim(-0.12, 11.12)
    ax.set_ylim(-0.08, 7.80)
    ax.axis("off")

    fx = [2.88, 5.20, 7.52, 9.84]
    y_slot1, y_slot2 = 5.14, 2.82

    ax.text(0.88, y_slot1, "输出槽 1", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")
    ax.text(0.88, y_slot2, "输出槽 2", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    bins = [
        ("$f_1$", ("说话人 A", TINT_BLUE, C_BLUE), ("说话人 B", TINT_ORANGE, C_ORANGE)),
        ("$f_2$", ("说话人 B", TINT_ORANGE, C_ORANGE), ("说话人 A", TINT_BLUE, C_BLUE)),
        ("$f_3$", ("说话人 A", TINT_BLUE, C_BLUE), ("说话人 B", TINT_ORANGE, C_ORANGE)),
        ("$f_4$", ("说话人 B", TINT_ORANGE, C_ORANGE), ("说话人 A", TINT_BLUE, C_BLUE)),
    ]
    for x, (flbl, top_s, bot_s) in zip(fx, bins):
        ax.text(x, 6.52, flbl, ha="center", va="center", fontsize=10.6, color=C_MAIN, fontweight="semibold")
        _card(ax, x, y_slot1, 1.90, 1.28, top_s[0], fc=top_s[1], ec=top_s[2], tc=top_s[2], fontsize=9.5, fontweight="semibold", radius=0.10)
        _card(ax, x, y_slot2, 1.90, 1.28, bot_s[0], fc=bot_s[1], ec=bot_s[2], tc=bot_s[2], fontsize=9.5, fontweight="semibold", radius=0.10)

    for i in range(3):
        xL = fx[i] + 0.97
        xR = fx[i + 1] - 0.97
        _arrow(ax, (xL, y_slot1 - 0.26), (xR, y_slot2 + 0.26), color=C_RED, lw=1.3, ms=9, zorder=5)
        _arrow(ax, (xL, y_slot2 + 0.26), (xR, y_slot1 - 0.26), color=C_RED, lw=1.3, ms=9, zorder=5)

    ax.text(6.36, 7.12, "相邻频点槽位随机互换！", ha="center", va="center", fontsize=9.6, color=C_RED, fontweight="semibold")

    _card(
        ax,
        5.50,
        0.92,
        10.96,
        1.14,
        "各频点虽已分开，但直接逆 STFT 会把 A、B 声音重新混在一起",
        fc=TINT_RED,
        ec="#E0B4A6",
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.0,
        radius=0.10,
    )

    # --- Panel (b): 2-talker PIT bipartite matching ---
    ax = axes[1]
    ax.set_title("(b) 两说话人 PIT 二部图匹配（择优最小损失）", fontsize=11.2, pad=5)
    ax.set_xlim(-0.10, 10.60)
    ax.set_ylim(-0.08, 7.80)
    ax.axis("off")

    def _draw_pit_card(x_center: float, title: str, chosen: bool) -> None:
        fc = TINT_GREEN if chosen else TINT_GRAY
        ec = C_GREEN if chosen else "#A8A298"
        ls = "-" if chosen else "--"
        tc_head = C_GREEN if chosen else C_RED
        _card(ax, x_center, 4.64, 4.90, 5.05, "", fc=fc, ec=ec, lw=1.55 if chosen else 1.2, ls=ls, radius=0.14, zorder=1)
        ax.text(x_center, 6.76, title, ha="center", va="center", fontsize=10.0, color=tc_head, fontweight="semibold", zorder=3)

        xL, xR = x_center - 1.66, x_center + 1.66
        y1, y2 = 5.56, 3.62

        for xn, yn, lbl, col in (
            (xL, y1, r"$\hat{s}_1$", C_BLUE),
            (xL, y2, r"$\hat{s}_2$", C_ORANGE),
            (xR, y1, r"$s_1$", C_BLUE),
            (xR, y2, r"$s_2$", C_ORANGE),
        ):
            ax.add_patch(Circle((xn, yn), 0.42, facecolor=AXES_BG, edgecolor=col, lw=1.6, zorder=4))
            ax.text(xn, yn, lbl, ha="center", va="center", fontsize=10.2, color=col, fontweight="semibold", zorder=5)

        if chosen:
            _arrow(ax, (xL + 0.44, y1), (xR - 0.44, y1), color=C_GREEN, lw=1.9, style="<->", ms=10, zorder=4)
            _arrow(ax, (xL + 0.44, y2), (xR - 0.44, y2), color=C_GREEN, lw=1.9, style="<->", ms=10, zorder=4)
            ax.text(x_center, y1 + 0.20, "0.12", ha="center", va="bottom", fontsize=9.8, color=C_GREEN, fontweight="semibold")
            ax.text(x_center, y2 + 0.20, "0.15", ha="center", va="bottom", fontsize=9.8, color=C_GREEN, fontweight="semibold")
            _card(ax, x_center, 2.60, 4.10, 0.70, "总损失 = 0.27（选中）", fc=AXES_BG, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)
        else:
            p1_a, p1_b = (xL + 0.36, y1 - 0.24), (xR - 0.36, y2 + 0.24)
            p2_a, p2_b = (xL + 0.36, y2 + 0.24), (xR - 0.36, y1 - 0.24)
            _arrow(ax, p1_a, p1_b, color=C_RED, lw=1.55, ls="--", style="<->", ms=10, zorder=4)
            _arrow(ax, p2_a, p2_b, color=C_RED, lw=1.55, ls="--", style="<->", ms=10, zorder=4)
            # Place crossed-edge weights directly ON the upper-left and lower-left diagonal segments with clean breathing room from arrowheads
            t_lbl = 0.28
            x_140 = p1_a[0] + t_lbl * (p1_b[0] - p1_a[0])
            y_140 = p1_a[1] + t_lbl * (p1_b[1] - p1_a[1])
            x_135 = p2_a[0] + t_lbl * (p2_b[0] - p2_a[0])
            y_135 = p2_a[1] + t_lbl * (p2_b[1] - p2_a[1])
            ax.text(
                x_140,
                y_140,
                "1.40",
                ha="center",
                va="center",
                fontsize=9.5,
                color=C_RED,
                fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.09", fc=AXES_BG, ec=C_RED, lw=0.75, alpha=0.96),
                zorder=6,
            )
            ax.text(
                x_135,
                y_135,
                "1.35",
                ha="center",
                va="center",
                fontsize=9.5,
                color=C_RED,
                fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.09", fc=AXES_BG, ec=C_RED, lw=0.75, alpha=0.96),
                zorder=6,
            )
            _card(ax, x_center, 2.60, 4.10, 0.70, "总损失 = 2.75（舍弃）", fc=AXES_BG, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.1, ls="--", radius=0.09)

    _draw_pit_card(2.58, r"候选排列 $\pi_1$（直连）", chosen=True)
    _draw_pit_card(7.92, r"候选排列 $\pi_2$（交叉）", chosen=False)

    _card(
        ax,
        5.25,
        0.92,
        10.35,
        1.14,
        r"PIT 损失：$\mathcal{L}_{\mathrm{PIT}} = \min_{\pi \in \mathcal{S}_2}\sum_{n=1}^{2}\mathcal{L}(\hat{s}_n,\,s_{\pi(n)}) = \min(0.27,\ 2.75) = 0.27$",
        fc=AXES_BG,
        ec=C_BORDER,
        fontsize=9.5,
        lw=1.0,
        radius=0.10,
    )

    fig.subplots_adjust(left=0.04, right=0.98, top=0.84, bottom=0.04, wspace=0.06)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# Public registry for make_concept_figures.py & make_figures_en.py
# ---------------------------------------------------------------------------
FIGURES: list[tuple[str, Callable[[], plt.Figure]]] = [
    ("fig88_spherical_coords_so3.png", fig88_spherical_coords_so3),
    ("fig89_spherical_harmonics_bessel.png", fig89_spherical_harmonics_bessel),
    ("fig90_cocktail_party_tasks.png", fig90_cocktail_party_tasks),
    ("fig91_cone_of_confusion_pinna.png", fig91_cone_of_confusion_pinna),
    ("fig92_ism_rir_anatomy.png", fig92_ism_rir_anatomy),
    ("fig93_spatial_aliasing_grating.png", fig93_spatial_aliasing_grating),
    ("fig94_tdoa_hyperbolas_gdop.png", fig94_tdoa_hyperbolas_gdop),
    ("fig95_music_subspace_smoothing.png", fig95_music_subspace_smoothing),
    ("fig96_mvdr_whitening_loading.png", fig96_mvdr_whitening_loading),
    ("fig97_mask_guided_beamforming.png", fig97_mask_guided_beamforming),
    ("fig98_aec_delay_tail_tap.png", fig98_aec_delay_tail_tap),
    ("fig99_wpe_irls_variance.png", fig99_wpe_irls_variance),
    ("fig100_online_causal_wpe.png", fig100_online_causal_wpe),
    ("fig101_permutation_pit.png", fig101_permutation_pit),
]
FIGURE_FUNCS: list[tuple[str, Callable[[], plt.Figure]]] = FIGURES


def save_all(out_dir: Path | None = None, dpi: int = 150) -> list[Path]:
    """Render and save all 14 conceptual diagrams in Part 1."""
    apply_style()
    target_dir = Path(out_dir) if out_dir is not None else ROOT / "figures"
    target_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    saved: list[Path] = []
    for filename, builder in FIGURES:
        fig = builder()
        dest = target_dir / filename
        metadata = {
            "FigureFilename": filename,
            "SourceScript": "scripts/concept_figures_part1.py",
            "SourceScriptDigest": digest,
        }
        save_book_figure(
            fig,
            dest,
            dpi=dpi,
            quantize=True,
            metadata=metadata,
            facecolor=PAPER_BG,
            close=True,
        )
        size_kib = dest.stat().st_size / 1024.0 if dest.exists() else 0.0
        print(f"  {filename:42s}  {size_kib:6.1f} KiB")
        saved.append(dest)
    return saved


if __name__ == "__main__":
    print("[concept_figures_part1] Generating fig88–fig101 ...")
    save_all()
