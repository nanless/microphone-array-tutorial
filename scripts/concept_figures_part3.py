# -*- coding: utf-8 -*-
"""New pedagogical hard-math conceptual diagrams — Part 3 (fig116–fig126).

Publication-grade geometric and algebraic visualizations for Ch 00, Ch 06, Ch 09, Ch 15 & Appendix C:
  - fig116_euler_rotating_phasor.png            (Ch 00: Euler formula, conjugate mirror & phasors)
  - fig117_zplane_polyphase_geometry.png        (Appendix C: Z-plane poles/zeros & Noble identity)
  - fig118_svd_geometry_conditioning.png        (Ch 00: SVD 3-step geometry & Tikhonov damping)
  - fig119_so3_quaternion_slerp_gimbal.png      (Appendix C: SO(3) gimbal lock & quaternion SLERP)
  - fig120_wirtinger_mvdr_frost_geometry.png    (Ch 00: Wirtinger steepest descent & MVDR/Frost geometry)
  - fig121_convex_kkt_magls_shrinkage.png       (Appendix C: NNLS KKT, MagLS & complex soft-threshold)
  - fig122_mm_em_duality_geometry.png           (Appendix C: MM/IRLS upper-bound descent vs EM ELBO ascent)
  - fig123_fisher_curvature_schur_crlb.png      (Ch 00: Fisher curvature intuition & 2D Schur CRLB)
  - fig124_aec_mse_cascade_stereo.png           (Ch 06: MSE valley, AEC/BF cascade & stereo non-uniqueness)
  - fig125_ekf_ukf_imm_tracking.png             (Ch 09: Polar EKF vs UKF & IMM 4-stage closed loop)
  - fig126_nearfield_distance_bubble_geometry.png (Ch 15: Spherical wavefront & distance bubble)

Zero imports from ``scripts/make_figures.py``. All palette tokens and base
primitives are imported from ``scripts.make_concept_figures``.
"""
from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
from matplotlib.gridspec import GridSpec
from matplotlib.patches import (
    Arc,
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
    from scripts.make_concept_figures import (
        C_BG,
        C_BLUE,
        C_BORDER,
        C_GREEN,
        C_GRID,
        C_LIGHT_BLUE,
        C_LIGHT_GREEN,
        C_LIGHT_ORANGE,
        C_LIGHT_PURPLE,
        C_LIGHT_RED,
        C_MAIN,
        C_MUTED,
        C_ORANGE,
        C_PURPLE,
        C_RED,
        DPI,
        FS_LABEL,
        FS_MIN_TEXT,
        FS_SMALL,
        FS_SUP,
        FS_TITLE,
        MAX_FIGURE_WIDTH,
        _optimize_png_palette,
        apply_concept_style,
        draw_arrow,
        draw_badge,
        draw_box,
        finalize_figure,
        save_book_figure,
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from make_concept_figures import (  # type: ignore[no-redef]
        C_BG,
        C_BLUE,
        C_BORDER,
        C_GREEN,
        C_GRID,
        C_LIGHT_BLUE,
        C_LIGHT_GREEN,
        C_LIGHT_ORANGE,
        C_LIGHT_PURPLE,
        C_LIGHT_RED,
        C_MAIN,
        C_MUTED,
        C_ORANGE,
        C_PURPLE,
        C_RED,
        DPI,
        FS_LABEL,
        FS_MIN_TEXT,
        FS_SMALL,
        FS_SUP,
        FS_TITLE,
        MAX_FIGURE_WIDTH,
        _optimize_png_palette,
        apply_concept_style,
        draw_arrow,
        draw_badge,
        draw_box,
        finalize_figure,
        save_book_figure,
        strip_figure_prefix,
    )

apply_concept_style()


# ---------------------------------------------------------------------------
# Local geometry & typography helpers (no cross-module side effects)
# ---------------------------------------------------------------------------
def _style_axes(ax: plt.Axes, *, grid: bool = True) -> None:
    """Apply clean warm-paper textbook spines and subtle grid aligned with plot_style."""
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(C_BORDER)
    ax.spines["bottom"].set_color(C_BORDER)
    ax.spines["left"].set_linewidth(0.95)
    ax.spines["bottom"].set_linewidth(0.95)
    if grid:
        ax.grid(True, linestyle="--", linewidth=0.70, color=C_GRID, alpha=0.85)
    else:
        ax.grid(False)


def _card_centered(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str = "",
    *,
    fc: str = C_BG,
    ec: str = C_BLUE,
    tc: str = C_MAIN,
    lw: float = 1.35,
    ls: str = "-",
    fontsize: float = 9.8,
    fontweight: str = "normal",
    linespacing: float = 1.24,
    radius: float = 0.08,
    zorder: int = 3,
    alpha: float = 1.0,
):
    """Draw a rounded card centered at (cx, cy) and return ``(patch, label)``."""
    patch = FancyBboxPatch(
        (cx - 0.5 * w, cy - 0.5 * h),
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
    lbl = None
    if text:
        lbl = ax.text(
            cx,
            cy,
            text,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=tc,
            fontweight=fontweight,
            linespacing=linespacing,
            zorder=zorder + 1,
        )
    return patch, lbl


def _card(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str = "",
    *,
    fc: str = C_BG,
    ec: str = C_BORDER,
    tc: str = C_MAIN,
    fontsize: float = 9.8,
    lw: float = 1.1,
    ls: str = "-",
    radius: float = 0.06,
    fontweight: str = "normal",
    linespacing: float = 1.24,
    zorder: int = 3,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    """Draw a centered rounded card with optional text and return its patch."""
    patch, _ = _card_centered(
        ax,
        cx,
        cy,
        w,
        h,
        text,
        fc=fc,
        ec=ec,
        tc=tc,
        lw=lw,
        ls=ls,
        fontsize=fontsize,
        fontweight=fontweight,
        linespacing=linespacing,
        radius=radius,
        zorder=zorder,
        alpha=alpha,
    )
    return patch


def _right_angle_mark(
    ax: plt.Axes,
    vertex: tuple[float, float],
    dir1: tuple[float, float],
    dir2: tuple[float, float],
    size: float = 0.12,
    *,
    color: str = C_MUTED,
    lw: float = 1.0,
    zorder: int = 4,
) -> None:
    """Draw a crisp geometric right-angle corner at ``vertex`` along two unit dirs."""
    v = np.asarray(vertex, dtype=float)
    d1 = np.asarray(dir1, dtype=float)
    d2 = np.asarray(dir2, dtype=float)
    d1 = d1 / np.linalg.norm(d1) * size
    d2 = d2 / np.linalg.norm(d2) * size
    pts = np.vstack([v + d1, v + d1 + d2, v + d2])
    ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, zorder=zorder)


def _ortho_projector(cam_vec: tuple[float, float, float]):
    """Build a right-handed 3D -> 2D orthographic projector + depth test."""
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


def _rz(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def _ry(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def _rx(deg: float) -> np.ndarray:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])


# ---------------------------------------------------------------------------
# fig116: Euler rotation, conjugate mirror, and rotating phasor superposition
# ---------------------------------------------------------------------------
def fig116_euler_rotating_phasor() -> plt.Figure:
    fig = plt.figure(figsize=(9.4, 4.50), facecolor=C_BG)
    fig.suptitle(
        "复平面欧拉旋转、共轭镜像与相量投影叠加",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    outer = fig.add_gridspec(
        1,
        2,
        width_ratios=[1.0, 1.72],
        wspace=0.12,
        left=0.03,
        right=0.975,
        top=0.80,
        bottom=0.12,
    )
    inner_b = outer[0, 1].subgridspec(1, 2, width_ratios=[0.95, 1.12], wspace=0.30)

    # --- Panel (a): Unit circle, Euler formula, conjugate mirror, x j rotation ---
    ax = fig.add_subplot(outer[0, 0])
    ax.set_xlim(-1.46, 1.54)
    ax.set_ylim(-1.48, 1.38)
    ax.set_aspect("equal")
    ax.axis("off")

    # Unit circle
    ax.add_patch(
        Circle((0, 0), 1.0, facecolor="#F5F8FB", edgecolor="#9AA9B8", lw=1.25, zorder=1)
    )
    # Axes arrows
    draw_arrow(ax, (-1.28, 0.0), (1.36, 0.0), color="#4A5058", lw=1.1, mutation_scale=10, zorder=2)
    draw_arrow(ax, (0.0, -1.14), (0.0, 1.26), color="#4A5058", lw=1.1, mutation_scale=10, zorder=2)
    ax.text(1.38, -0.05, r"$\mathrm{Re}$", ha="left", va="top", fontsize=10.2, color=C_MAIN)
    ax.text(0.08, 1.24, r"$\mathrm{Im}$", ha="left", va="center", fontsize=10.2, color=C_MAIN)
    ax.text(1.05, -0.10, "1", ha="left", va="top", fontsize=9.5, color=C_MUTED)

    phi = math.radians(42.0)
    zx, zy = math.cos(phi), math.sin(phi)
    jzx, jzy = -zy, zx

    # Projections of z = e^{j phi}
    ax.plot([zx, zx], [0.0, zy], color=C_BLUE, lw=1.15, ls="--", alpha=0.85, zorder=3)
    ax.plot([0.0, zx], [0.0, 0.0], color=C_BLUE, lw=2.1, alpha=0.65, zorder=3)
    _right_angle_mark(ax, (zx, 0.0), (-1, 0), (0, 1), size=0.10, color=C_BLUE)
    ax.text(
        0.54,
        -0.06,
        r"$\cos\phi$",
        ha="center",
        va="top",
        fontsize=9.6,
        color=C_BLUE,
        bbox=dict(boxstyle="round,pad=0.08", fc=C_BG, ec="none", alpha=0.88),
        zorder=6,
    )
    ax.text(zx + 0.07, 0.48 * zy, r"$\sin\phi$", ha="left", va="center", fontsize=9.8, color=C_BLUE)

    # Mirror dashed line between z and z*
    ax.plot([zx, zx], [0.0, -zy], color=C_RED, lw=1.05, ls=":", alpha=0.85, zorder=3)

    # Vectors: z, z*, j*z
    draw_arrow(ax, (0, 0), (zx, zy), color=C_BLUE, lw=2.2, mutation_scale=12.5, zorder=5)
    ax.scatter([zx], [zy], s=32, color=C_BLUE, zorder=6)
    ax.text(
        zx + 0.06,
        zy + 0.08,
        r"$z = e^{\mathrm{j}\phi}$",
        ha="left",
        va="bottom",
        fontsize=10.2,
        color=C_BLUE,
        fontweight="semibold",
    )

    draw_arrow(ax, (0, 0), (zx, -zy), color=C_RED, lw=2.0, mutation_scale=12.0, zorder=5)
    ax.scatter([zx], [-zy], s=30, color=C_RED, zorder=6)
    ax.text(
        zx + 0.05,
        -zy - 0.05,
        "共轭镜像\n" + r"$z^* = e^{-\mathrm{j}\phi}$",
        ha="left",
        va="top",
        fontsize=9.6,
        color=C_RED,
        linespacing=1.15,
    )

    draw_arrow(ax, (0, 0), (jzx, jzy), color=C_GREEN, lw=2.0, mutation_scale=12.0, zorder=5)
    ax.scatter([jzx], [jzy], s=30, color=C_GREEN, zorder=6)
    ax.text(
        jzx - 0.04,
        jzy + 0.07,
        r"$\mathrm{j}z = e^{\mathrm{j}(\phi+\pi/2)}$",
        ha="right",
        va="bottom",
        fontsize=9.8,
        color=C_GREEN,
        fontweight="semibold",
    )

    # Angle arcs: +phi, -phi, and +90 deg rotation arc
    ax.add_patch(Arc((0, 0), 0.44, 0.44, theta1=0, theta2=42, color=C_BLUE, lw=1.35, zorder=4))
    ax.text(0.30, 0.13, r"$\phi$", fontsize=9.8, color=C_BLUE, ha="center", va="center")
    ax.add_patch(Arc((0, 0), 0.36, 0.36, theta1=-42, theta2=0, color=C_RED, lw=1.25, ls="--", zorder=4))
    ax.text(0.25, -0.14, r"$-\phi$", fontsize=9.5, color=C_RED, ha="center", va="center")

    # Right angle between z and j*z + curved +90 deg arrow
    _right_angle_mark(ax, (0, 0), (zx, zy), (jzx, jzy), size=0.14, color=C_GREEN, lw=1.1)
    rot_ang = np.linspace(phi + 0.09, phi + math.pi / 2.0 - 0.09, 36)
    ax.plot(0.68 * np.cos(rot_ang), 0.68 * np.sin(rot_ang), color=C_GREEN, lw=1.55, zorder=4)
    draw_arrow(
        ax,
        (0.68 * math.cos(rot_ang[-3]), 0.68 * math.sin(rot_ang[-3])),
        (0.68 * math.cos(rot_ang[-1]), 0.68 * math.sin(rot_ang[-1])),
        color=C_GREEN,
        lw=1.3,
        mutation_scale=9.5,
        zorder=5,
    )
    ax.text(
        -0.24,
        0.84,
        r"$\times\mathrm{j}$" + "\n" + r"$+90^\circ$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        linespacing=1.06,
        bbox=dict(boxstyle="round,pad=0.10", fc=C_BG, ec="none", alpha=0.88),
        zorder=6,
    )

    _card(
        ax,
        0.04,
        -1.33,
        2.82,
        0.31,
        r"$e^{\mathrm{j}\phi} = \cos\phi + \mathrm{j}\sin\phi$；$|z|^2 = z z^* = 1$",
        fc="#FFFFFF",
        ec=C_BORDER,
        fontsize=9.6,
        radius=0.06,
    )

    # --- Panel (b): Left sub-axes (tip-to-tail phasors + rotation) & Right sub-axes (cosine projection) ---
    ax_p = fig.add_subplot(inner_b[0, 0])
    ax_w = fig.add_subplot(inner_b[0, 1])

    # Horizontally aligned (a) and (b) main panel titles
    pos_a = ax.get_position()
    pos_p = ax_p.get_position()
    pos_w = ax_w.get_position()
    fig.text(
        0.5 * (pos_a.x0 + pos_a.x1),
        0.878,
        "(a) 复平面欧拉公式与基本运算",
        ha="center",
        va="bottom",
        fontsize=FS_TITLE,
        color=C_MAIN,
    )
    fig.text(
        0.5 * (pos_p.x0 + pos_w.x1),
        0.878,
        "(b) 旋转相量投影与首尾合成",
        ha="center",
        va="bottom",
        fontsize=FS_TITLE,
        color=C_MAIN,
    )

    # Panel (b)-left: Phasor plane matching Ch00 L281 (Z1=1, Z2=-j, Z=1-j=sqrt(2)e^{-j pi/4})
    ax_p.set_xlim(-1.75, 1.88)
    ax_p.set_ylim(-2.02, 1.82)
    ax_p.set_aspect("equal")
    ax_p.axis("off")

    r_sum = math.sqrt(2.0)
    ax_p.add_patch(
        Circle((0, 0), r_sum, facecolor=C_LIGHT_RED, edgecolor=C_RED, lw=1.05, ls="--", alpha=0.42, zorder=1)
    )
    ax_p.add_patch(
        Circle((0, 0), 1.0, facecolor="none", edgecolor="#B7C2CE", lw=0.85, ls=":", zorder=1)
    )
    draw_arrow(ax_p, (-1.52, 0), (1.58, 0), color="#4A5058", lw=1.0, mutation_scale=9.5, zorder=2)
    draw_arrow(ax_p, (0, -1.52), (0, 1.54), color="#4A5058", lw=1.0, mutation_scale=9.5, zorder=2)
    ax_p.text(1.58, 0.08, r"$\mathrm{Re}$", ha="right", va="bottom", fontsize=9.5, color=C_MAIN)
    ax_p.text(0.08, 1.50, r"$\mathrm{Im}$", ha="left", va="center", fontsize=9.5, color=C_MAIN)

    # Tip-to-tail phasor sum at t = 0: Z1 = 1, Z2 = -j, Z = 1 - j
    draw_arrow(ax_p, (0, 0), (1.0, 0.0), color=C_BLUE, lw=2.2, mutation_scale=11.5, zorder=5)
    ax_p.text(0.55, 0.10, r"$Z_1 = 1$", ha="center", va="bottom", fontsize=9.5, color=C_BLUE, fontweight="semibold")

    # Faint origin copy of Z2 = -j and translated tip-to-tail arrow
    draw_arrow(ax_p, (0, 0), (0.0, -1.0), color=C_ORANGE, lw=1.3, ls=":", mutation_scale=9.5, zorder=4)
    ax_p.text(-0.08, -0.58, r"$Z_2 = -\mathrm{j}$", ha="right", va="center", fontsize=9.5, color=C_ORANGE)
    draw_arrow(ax_p, (1.0, 0.0), (1.0, -1.0), color=C_ORANGE, lw=2.1, mutation_scale=11.5, zorder=5)
    ax_p.text(
        1.09,
        -0.56,
        "首尾\n" + r"$+Z_2$",
        ha="left",
        va="center",
        fontsize=9.5,
        color=C_ORANGE,
        linespacing=1.1,
        bbox=dict(boxstyle="round,pad=0.08", fc=C_BG, ec="none", alpha=0.94),
        zorder=8,
    )

    # Resultant phasor Z = 1 - j
    draw_arrow(ax_p, (0, 0), (1.0, -1.0), color=C_RED, lw=2.3, mutation_scale=12.5, zorder=6)
    ax_p.scatter([1.0], [-1.0], s=32, color=C_RED, zorder=7)
    ax_p.text(
        0.58,
        -1.52,
        r"$Z = 1 - \mathrm{j}$" + "\n" + r"$(\sqrt{2}e^{-\mathrm{j}\pi/4})$",
        ha="center",
        va="top",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        linespacing=1.12,
    )

    # Rotated snapshot at wt = 87 deg -> angle = 87 - 45 = +42 deg (clear wedge above Z1=1!)
    wt_snap = math.radians(87.0)
    ang_snap = wt_snap - math.pi / 4.0
    sx, sy = r_sum * math.cos(ang_snap), r_sum * math.sin(ang_snap)
    draw_arrow(ax_p, (0, 0), (sx, sy), color=C_RED, lw=1.75, ls="--", mutation_scale=10.5, zorder=5)
    ax_p.scatter([sx], [sy], s=28, facecolor="white", edgecolor=C_RED, lw=1.6, zorder=7)
    ax_p.plot([sx, sx], [0.0, sy], color=C_GREEN, lw=1.35, ls="--", zorder=4)
    ax_p.scatter([sx], [0.0], s=30, color=C_GREEN, zorder=7)
    ax_p.text(sx + 0.16, sy + 0.22, r"$Z e^{\mathrm{j}\omega t}$", ha="center", va="bottom", fontsize=9.8, color=C_RED, fontweight="semibold")

    # Counterclockwise rotation arc around upper-left quadrant
    ccw = np.linspace(math.radians(102), math.radians(156), 30)
    ax_p.plot(1.18 * np.cos(ccw), 1.18 * np.sin(ccw), color=C_PURPLE, lw=1.5, zorder=4)
    draw_arrow(
        ax_p,
        (1.18 * math.cos(ccw[-3]), 1.18 * math.sin(ccw[-3])),
        (1.18 * math.cos(ccw[-1]), 1.18 * math.sin(ccw[-1])),
        color=C_PURPLE,
        lw=1.3,
        mutation_scale=9.5,
        zorder=5,
    )
    ax_p.text(
        -1.04,
        1.22,
        "逆时针旋转\n" + r"$e^{\mathrm{j}\omega t}$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_PURPLE,
        linespacing=1.12,
        bbox=dict(boxstyle="round,pad=0.09", fc=C_BG, ec="none", alpha=0.92),
        zorder=6,
    )

    fig.text(0.5 * (pos_p.x0 + pos_p.x1), 0.818, "相量首尾相加与旋转", ha="center", va="bottom", fontsize=10.0, color=C_MUTED)
    fig.text(0.5 * (pos_w.x0 + pos_w.x1), 0.818, "实轴投影描出合成余弦波", ha="center", va="bottom", fontsize=10.0, color=C_MUTED)

    # Panel (b)-right: Real-axis projection cosine waves
    wt = np.linspace(0.0, 2.0 * math.pi, 320)
    y1 = np.cos(wt)
    y2 = np.cos(wt - math.pi / 2.0)
    ysum = r_sum * np.cos(wt - math.pi / 4.0)

    ax_w.axhline(0.0, color="#8D959E", lw=0.85, zorder=1)
    ax_w.plot(wt, y1, color=C_BLUE, lw=1.45, ls="--", label=r"$\cos(\omega t)$", zorder=3)
    ax_w.plot(wt, y2, color=C_ORANGE, lw=1.45, ls="-.", label=r"$\cos(\omega t-\pi/2)$", zorder=3)
    ax_w.plot(wt, ysum, color=C_RED, lw=2.3, label=r"$\sqrt{2}\cos(\omega t-\pi/4)$", zorder=4)

    # Mark snapshot wt = 87 deg matching exact real projection of Z e^{j wt}
    val_snap = r_sum * math.cos(wt_snap - math.pi / 4.0)
    ax_w.plot([wt_snap, wt_snap], [0.0, val_snap], color=C_GREEN, lw=1.35, ls="--", zorder=5)
    ax_w.scatter([wt_snap], [val_snap], s=36, color=C_GREEN, edgecolor="white", lw=0.8, zorder=6)
    ax_w.annotate(
        r"实部投影 $\mathrm{Re}\{Z e^{\mathrm{j}\omega t}\}$",
        xy=(wt_snap, val_snap),
        xytext=(wt_snap + 0.88, 1.56),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.15, shrinkA=2, shrinkB=3),
        zorder=7,
    )

    # Peak marker at pi/4
    ax_w.scatter([math.pi / 4.0], [r_sum], s=26, color=C_RED, zorder=6)
    ax_w.text(math.pi / 4.0, r_sum + 0.14, r"峰值 $\sqrt{2}$", ha="center", va="bottom", fontsize=9.5, color=C_RED)

    ax_w.set_xlim(0.0, 2.0 * math.pi)
    ax_w.set_ylim(-2.45, 1.98)
    ax_w.set_xticks([0, math.pi / 2, math.pi, 1.5 * math.pi, 2 * math.pi])
    ax_w.set_xticklabels([r"$0$", r"$\pi/2$", r"$\pi$", r"$3\pi/2$", r"$2\pi$"])
    ax_w.set_yticks([-1.5, -1.0, 0.0, 1.0, 1.5])
    ax_w.set_xlabel(r"相位 $\omega t$", fontsize=FS_LABEL)
    ax_w.set_ylabel("实部振幅", fontsize=FS_LABEL)
    ax_w.grid(True, alpha=0.6)
    ax_w.legend(
        loc="lower left",
        frameon=True,
        framealpha=0.95,
        fontsize=9.2,
        handlelength=1.7,
        borderpad=0.34,
        labelspacing=0.22,
    )
    _style_axes(ax_w, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig117: Z-plane pole-zero geometry & D=2 polyphase Noble identity
# ---------------------------------------------------------------------------
def fig117_zplane_polyphase_geometry() -> plt.Figure:
    fig, (ax_a, ax_b) = plt.subplots(
        1,
        2,
        figsize=(9.4, 4.55),
        gridspec_kw={"width_ratios": [1.06, 1.12], "wspace": 0.14},
    )
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.065, right=0.98, top=0.83, bottom=0.12)
    fig.suptitle(
        "Z 平面极零点几何与多相分解 Noble 恒等式",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    # --- Panel (a): Z-plane unit circle, stable poles, NMP zero, MINT coprime, Root-MUSIC ---
    ax_a.set_xlim(-1.58, 3.62)
    ax_a.set_ylim(-2.06, 2.02)
    ax_a.set_aspect("equal")
    _style_axes(ax_a, grid=True)

    pos_a = ax_a.get_position()
    pos_b = ax_b.get_position()
    fig.text(0.5 * (pos_a.x0 + pos_a.x1), 0.872, "(a) Z 平面单位圆与极零点分布", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)
    fig.text(0.5 * (pos_b.x0 + pos_b.x1), 0.872, r"(b) $D = 2$ 偶奇多相分解与 Noble 恒等式", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)

    # Stable unit disk
    ax_a.add_patch(
        Circle((0, 0), 1.0, facecolor=C_LIGHT_GREEN, edgecolor=C_MAIN, lw=1.45, alpha=0.85, zorder=2)
    )
    ax_a.axhline(0.0, color="#6A737C", lw=0.9, zorder=1)
    ax_a.axvline(0.0, color="#6A737C", lw=0.9, zorder=1)
    ax_a.text(
        -0.42,
        0.26,
        "稳定域\n" + r"$|z|<1$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        linespacing=1.12,
        bbox=dict(boxstyle="round,pad=0.14", fc=C_LIGHT_GREEN, ec="none", alpha=0.92),
        zorder=4,
    )

    # 1) Stable conjugate poles inside unit circle (r=0.68, +-50 deg)
    r_p, th_p = 0.68, math.radians(50.0)
    px, py = r_p * math.cos(th_p), r_p * math.sin(th_p)
    ax_a.scatter([px, px], [py, -py], marker="x", s=64, linewidths=2.1, color=C_GREEN, zorder=6)
    ax_a.text(
        1.12,
        1.68,
        "稳定极点 " + r"$|p|<1$",
        fontsize=9.6,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        zorder=7,
    )
    draw_arrow(
        ax_a,
        (0.96, 1.48),
        (px + 0.03, py + 0.12),
        color=C_GREEN,
        lw=1.18,
        mutation_scale=10.5,
        zorder=7,
    )

    # 2) Non-minimum-phase zero z1 = 2 (H1 = 1 - 2z^-1) & MINT coprime zero z2 = 3 (H2 = 1 - 3z^-1)
    ax_a.scatter([2.0], [0.0], s=68, facecolor="white", edgecolor=C_RED, lw=2.1, zorder=6)
    ax_a.scatter([3.0], [0.0], s=68, facecolor="white", edgecolor=C_ORANGE, lw=2.1, zorder=6)
    ax_a.text(
        2.44,
        0.96,
        "非最小相位零点\n" + r"$z_1 = 2$（单路逆发散）",
        fontsize=9.5,
        color=C_RED,
        ha="center",
        va="center",
        linespacing=1.16,
        zorder=7,
    )
    draw_arrow(
        ax_a,
        (2.30, 0.62),
        (2.03, 0.13),
        color=C_RED,
        lw=1.18,
        mutation_scale=10.5,
        zorder=7,
    )
    ax_a.text(
        2.36,
        -1.54,
        "MINT 双路互素零点\n" + r"$z_2 = 3 \neq z_1$（可稳逆）",
        fontsize=9.5,
        color=C_ORANGE,
        ha="center",
        va="center",
        linespacing=1.16,
        zorder=7,
    )
    draw_arrow(
        ax_a,
        (2.82, -1.20),
        (3.00, -0.13),
        color=C_ORANGE,
        lw=1.20,
        rad=0.18,
        mutation_scale=10.5,
        zorder=7,
    )
    # Dashed bracket between z1 and z2
    ax_a.plot([2.0, 3.0], [-0.26, -0.26], color=C_ORANGE, lw=1.2, ls="--", zorder=4)
    ax_a.text(2.38, -0.38, "无公共零点", ha="center", va="top", fontsize=9.5, color=C_ORANGE)

    # 3) Root-MUSIC signal double root on |z|=1 (at 132 deg)
    th_m = math.radians(132.0)
    mx, my = math.cos(th_m), math.sin(th_m)
    ax_a.scatter([mx], [my], s=110, facecolor="none", edgecolor=C_BLUE, lw=1.6, zorder=6)
    ax_a.scatter([mx], [my], s=28, color=C_BLUE, zorder=7)
    ax_a.annotate(
        "Root-MUSIC 信号重根\n" + r"（贴合 $|z|=1$）",
        xy=(mx, my),
        xytext=(-1.48, 1.48),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.12,
        arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.15, shrinkA=2, shrinkB=5),
        zorder=7,
    )

    # 4) Conjugate-reciprocal mirror noise roots: r=0.64 and 1/r=1.56 along -135 deg
    th_r = math.radians(-135.0)
    r_in, r_out = 0.64, 1.0 / 0.64
    rx1, ry1 = r_in * math.cos(th_r), r_in * math.sin(th_r)
    rx2, ry2 = r_out * math.cos(th_r), r_out * math.sin(th_r)
    ax_a.plot([0.0, rx2], [0.0, ry2], color=C_PURPLE, lw=1.1, ls=":", zorder=4)
    ax_a.scatter([rx1, rx2], [ry1, ry2], marker="D", s=34, color=C_PURPLE, edgecolor="white", lw=0.6, zorder=6)
    ax_a.annotate(
        "共轭倒数镜像根\n" + r"$z_n$ 与 $1/z_n^*$",
        xy=(rx2 + 0.08, ry2 - 0.02),
        xytext=(0.16, -1.58),
        fontsize=9.5,
        color=C_PURPLE,
        ha="left",
        va="center",
        linespacing=1.14,
        bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none", alpha=0.92),
        arrowprops=dict(arrowstyle="-|>", color=C_PURPLE, lw=1.15, shrinkA=2, shrinkB=4),
        zorder=7,
    )

    ax_a.set_xlabel(r"$\mathrm{Re}\{z\}$", fontsize=FS_LABEL)
    ax_a.set_ylabel(r"$\mathrm{Im}\{z\}$", fontsize=FS_LABEL)
    ax_a.set_xticks([-1, 0, 1, 2, 3])
    ax_a.set_yticks([-1, 0, 1])

    # --- Panel (b): D=2 Polyphase Decomposition & Decimation Noble Identity ---
    ax_b.set_xlim(0.0, 10.55)
    ax_b.set_ylim(0.0, 6.6)
    ax_b.axis("off")

    # Background region cards for Top (before Noble) and Bottom (after Noble)
    ax_b.add_patch(
        FancyBboxPatch(
            (0.15, 3.85),
            10.25,
            2.55,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor="#FFFFFF",
            edgecolor=C_BORDER,
            lw=1.05,
            zorder=1,
        )
    )
    ax_b.text(
        0.38,
        6.12,
        "变换前：高采样率 $f_s$ 滤波后再抽取（算力浪费一半）",
        ha="left",
        va="center",
        fontsize=9.6,
        color=C_RED,
        fontweight="semibold",
        zorder=2,
    )

    # Top schematic coordinates
    y_top_hi, y_top_lo = 5.45, 4.35
    y_top_mid = 0.5 * (y_top_hi + y_top_lo)

    ax_b.text(0.55, y_top_mid, r"$x[n]$", ha="center", va="center", fontsize=10.2, color=C_MAIN, fontweight="semibold")
    ax_b.plot([0.98, 1.55], [y_top_mid, y_top_mid], color=C_MAIN, lw=1.35, zorder=3)
    ax_b.scatter([1.55], [y_top_mid], s=20, color=C_MAIN, zorder=4)
    ax_b.plot([1.55, 1.55], [y_top_lo, y_top_hi], color=C_MAIN, lw=1.35, zorder=3)

    # Upper branch: E_0(z^2) -> (down 2) -> (+)
    draw_arrow(ax_b, (1.55, y_top_hi), (3.50, y_top_hi), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 4.45, y_top_hi, 1.80, 0.62, r"$E_0(z^2)$", fc=C_LIGHT_BLUE, ec=C_BLUE, fontsize=10.2, radius=0.08)
    draw_arrow(ax_b, (5.35, y_top_hi), (6.52, y_top_hi), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 7.10, y_top_hi, 1.05, 0.58, r"$\downarrow 2$", fc=C_LIGHT_RED, ec=C_RED, tc=C_RED, fontsize=10.5, fontweight="semibold", radius=0.14)
    draw_arrow(ax_b, (7.63, y_top_hi), (8.35, y_top_mid + 0.24), color=C_MAIN, lw=1.3, mutation_scale=10)

    # Lower branch: z^-1 -> E_1(z^2) -> (down 2) -> (+)
    draw_arrow(ax_b, (1.55, y_top_lo), (2.08, y_top_lo), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 2.55, y_top_lo, 0.88, 0.56, r"$z^{-1}$", fc=C_BG, ec=C_MUTED, fontsize=10.0, radius=0.07)
    draw_arrow(ax_b, (2.99, y_top_lo), (3.50, y_top_lo), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 4.45, y_top_lo, 1.80, 0.62, r"$E_1(z^2)$", fc=C_LIGHT_ORANGE, ec=C_ORANGE, fontsize=10.2, radius=0.08)
    draw_arrow(ax_b, (5.35, y_top_lo), (6.52, y_top_lo), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 7.10, y_top_lo, 1.05, 0.58, r"$\downarrow 2$", fc=C_LIGHT_RED, ec=C_RED, tc=C_RED, fontsize=10.5, fontweight="semibold", radius=0.14)
    draw_arrow(ax_b, (7.63, y_top_lo), (8.35, y_top_mid - 0.24), color=C_MAIN, lw=1.3, mutation_scale=10)

    # Summer & output
    ax_b.add_patch(Circle((8.55, y_top_mid), 0.28, facecolor="white", edgecolor=C_MAIN, lw=1.3, zorder=4))
    ax_b.text(8.55, y_top_mid, "+", ha="center", va="center", fontsize=12.5, fontweight="semibold", zorder=5)
    draw_arrow(ax_b, (8.83, y_top_mid), (9.35, y_top_mid), color=C_MAIN, lw=1.3, mutation_scale=10)
    ax_b.text(9.72, y_top_mid, r"$y[k]$", ha="center", va="center", fontsize=10.2, color=C_MAIN, fontweight="semibold")

    # --- Center Noble Identity Banner ---
    _card(
        ax_b,
        5.28,
        3.40,
        8.85,
        0.52,
        r"抽取 Noble 恒等式：$E_p(z^2)\to(\downarrow 2)\;\equiv\;(\downarrow 2)\to E_p(z)$",
        fc=C_LIGHT_GREEN,
        ec=C_GREEN,
        tc=C_GREEN,
        fontsize=9.9,
        fontweight="semibold",
        lw=1.35,
        radius=0.10,
        zorder=5,
    )

    # --- Bottom region: After Noble (Decimate first, filter at f_s / 2) ---
    ax_b.add_patch(
        FancyBboxPatch(
            (0.15, 0.55),
            10.25,
            2.42,
            boxstyle="round,pad=0.0,rounding_size=0.14",
            facecolor="#F3F9F6",
            edgecolor=C_GREEN,
            lw=1.1,
            zorder=1,
        )
    )
    ax_b.text(
        0.38,
        2.72,
        r"变换后：先抽取再滤波，乘加降至 $f_s/2$（省 $2\times$ 算力）",
        ha="left",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        zorder=2,
    )

    y_bot_hi, y_bot_lo = 2.08, 1.02
    y_bot_mid = 0.5 * (y_bot_hi + y_bot_lo)

    ax_b.text(0.55, y_bot_mid, r"$x[n]$", ha="center", va="center", fontsize=10.2, color=C_MAIN, fontweight="semibold")
    ax_b.plot([0.98, 1.55], [y_bot_mid, y_bot_mid], color=C_MAIN, lw=1.35, zorder=3)
    ax_b.scatter([1.55], [y_bot_mid], s=20, color=C_MAIN, zorder=4)
    ax_b.plot([1.55, 1.55], [y_bot_lo, y_bot_hi], color=C_MAIN, lw=1.35, zorder=3)

    # Highlight low-rate box around E_0(z) and E_1(z)
    ax_b.add_patch(
        FancyBboxPatch(
            (5.45, 0.66),
            2.50,
            1.78,
            boxstyle="round,pad=0.0,rounding_size=0.10",
            facecolor="white",
            edgecolor=C_GREEN,
            lw=1.1,
            ls="--",
            zorder=2,
        )
    )

    # Upper branch: (down 2) -> E_0(z) -> (+)
    draw_arrow(ax_b, (1.55, y_bot_hi), (3.55, y_bot_hi), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 4.12, y_bot_hi, 1.05, 0.56, r"$\downarrow 2$", fc=C_LIGHT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=10.5, fontweight="semibold", radius=0.14)
    draw_arrow(ax_b, (4.65, y_bot_hi), (5.75, y_bot_hi), color=C_GREEN, lw=1.35, mutation_scale=10)
    _card(ax_b, 6.70, y_bot_hi, 1.75, 0.60, r"$E_0(z)$", fc=C_LIGHT_BLUE, ec=C_BLUE, fontsize=10.2, fontweight="semibold", radius=0.08)
    draw_arrow(ax_b, (7.58, y_bot_hi), (8.35, y_bot_mid + 0.24), color=C_GREEN, lw=1.35, mutation_scale=10)

    # Lower branch: z^-1 -> (down 2) -> E_1(z) -> (+)
    draw_arrow(ax_b, (1.55, y_bot_lo), (2.05, y_bot_lo), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 2.52, y_bot_lo, 0.86, 0.54, r"$z^{-1}$", fc=C_BG, ec=C_MUTED, fontsize=10.0, radius=0.07)
    draw_arrow(ax_b, (2.95, y_bot_lo), (3.55, y_bot_lo), color=C_MAIN, lw=1.3, mutation_scale=10)
    _card(ax_b, 4.12, y_bot_lo, 1.05, 0.56, r"$\downarrow 2$", fc=C_LIGHT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=10.5, fontweight="semibold", radius=0.14)
    draw_arrow(ax_b, (4.65, y_bot_lo), (5.75, y_bot_lo), color=C_GREEN, lw=1.35, mutation_scale=10)
    _card(ax_b, 6.70, y_bot_lo, 1.75, 0.60, r"$E_1(z)$", fc=C_LIGHT_ORANGE, ec=C_ORANGE, fontsize=10.2, fontweight="semibold", radius=0.08)
    draw_arrow(ax_b, (7.58, y_bot_lo), (8.35, y_bot_mid - 0.24), color=C_GREEN, lw=1.35, mutation_scale=10)

    ax_b.add_patch(Circle((8.55, y_bot_mid), 0.28, facecolor="white", edgecolor=C_MAIN, lw=1.3, zorder=4))
    ax_b.text(8.55, y_bot_mid, "+", ha="center", va="center", fontsize=12.5, fontweight="semibold", zorder=5)
    draw_arrow(ax_b, (8.83, y_bot_mid), (9.35, y_bot_mid), color=C_GREEN, lw=1.35, mutation_scale=10)
    ax_b.text(9.72, y_bot_mid, r"$y[k]$", ha="center", va="center", fontsize=10.2, color=C_MAIN, fontweight="semibold")

    # Bottom concise polyphase definition line
    ax_b.text(
        5.28,
        0.18,
        r"偶抽头 $E_0(z) = h[0] + h[2]z^{-1}$；  奇抽头 $E_1(z) = h[1] + h[3]z^{-1}$",
        ha="center",
        va="center",
        fontsize=9.6,
        color=C_MUTED,
    )

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig118: SVD 3-step geometry, rank-1 truncation & Tikhonov damping
# ---------------------------------------------------------------------------
def fig118_svd_geometry_conditioning() -> plt.Figure:
    fig = plt.figure(figsize=(9.4, 4.55), facecolor=C_BG)
    fig.suptitle(
        "SVD 几何三步变换与病态求逆噪声放大及 Tikhonov 阻尼",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    outer = fig.add_gridspec(
        1,
        2,
        width_ratios=[1.22, 1.0],
        wspace=0.16,
        left=0.03,
        right=0.975,
        top=0.84,
        bottom=0.11,
    )

    # --- Panel (a): SVD 3-step transformation + rank-1 truncation ---
    ax_a = fig.add_subplot(outer[0, 0])
    ax_a.set_xlim(0.0, 10.6)
    ax_a.set_ylim(0.0, 6.4)
    ax_a.set_aspect("equal")
    ax_a.axis("off")

    # Top row: Stage 1 (input circle) -> V^H -> Stage 2 (aligned circle) -> Sigma -> Stage 3 (axis ellipse)
    y_top = 4.95
    r_small = 0.72

    # Stage 1: input unit circle with tilted v1, v2
    c1 = (1.15, y_top)
    ax_a.add_patch(Circle(c1, r_small, facecolor="#F5F8FB", edgecolor="#9AA9B8", lw=1.2, zorder=2))
    ax_a.plot([c1[0] - 0.92, c1[0] + 0.92], [c1[1], c1[1]], color=C_GRID, lw=0.85, zorder=1)
    ax_a.plot([c1[0], c1[0]], [c1[1] - 0.92, c1[1] + 0.92], color=C_GRID, lw=0.85, zorder=1)
    th_v = math.radians(-26.0)
    v1 = (r_small * math.cos(th_v), r_small * math.sin(th_v))
    v2 = (-r_small * math.sin(th_v), r_small * math.cos(th_v))
    draw_arrow(ax_a, c1, (c1[0] + v1[0], c1[1] + v1[1]), color=C_BLUE, lw=1.9, mutation_scale=10)
    draw_arrow(ax_a, c1, (c1[0] + v2[0], c1[1] + v2[1]), color=C_ORANGE, lw=1.9, mutation_scale=10)
    ax_a.text(c1[0] + v1[0] + 0.08, c1[1] + v1[1] - 0.06, r"$\vec{v}_1$", fontsize=9.8, color=C_BLUE, fontweight="semibold")
    ax_a.text(c1[0] + v2[0] + 0.06, c1[1] + v2[1] + 0.04, r"$\vec{v}_2$", fontsize=9.8, color=C_ORANGE, fontweight="semibold")
    ax_a.text(c1[0], y_top - 1.12, "① 输入单位圆", ha="center", va="top", fontsize=9.6, color=C_MAIN)

    # Arrow 1 -> 2: V^H
    draw_arrow(ax_a, (2.15, y_top), (3.20, y_top), color=C_MAIN, lw=1.5, mutation_scale=11)
    ax_a.text(2.67, y_top + 0.16, r"$\mathbf{V}^H$ 旋转", ha="center", va="bottom", fontsize=9.6, color=C_MAIN, fontweight="semibold")

    # Stage 2: rotated unit circle aligned with axes
    c2 = (4.25, y_top)
    ax_a.add_patch(Circle(c2, r_small, facecolor="#F5F8FB", edgecolor="#9AA9B8", lw=1.2, zorder=2))
    ax_a.plot([c2[0] - 0.92, c2[0] + 0.92], [c2[1], c2[1]], color=C_GRID, lw=0.85, zorder=1)
    ax_a.plot([c2[0], c2[0]], [c2[1] - 0.92, c2[1] + 0.92], color=C_GRID, lw=0.85, zorder=1)
    draw_arrow(ax_a, c2, (c2[0] + r_small, c2[1]), color=C_BLUE, lw=1.9, mutation_scale=10)
    draw_arrow(ax_a, c2, (c2[0], c2[1] + r_small), color=C_ORANGE, lw=1.9, mutation_scale=10)
    ax_a.text(c2[0] + r_small + 0.06, c2[1] - 0.16, r"$\vec{e}_1$", fontsize=9.6, color=C_BLUE)
    ax_a.text(c2[0] + 0.10, c2[1] + r_small + 0.05, r"$\vec{e}_2$", fontsize=9.6, color=C_ORANGE)
    ax_a.text(c2[0], y_top - 1.12, "② 对齐正交主轴", ha="center", va="top", fontsize=9.6, color=C_MAIN)

    # Arrow 2 -> 3: Sigma
    draw_arrow(ax_a, (5.28, y_top), (6.45, y_top), color=C_MAIN, lw=1.5, mutation_scale=11)
    ax_a.text(5.86, y_top + 0.16, r"$\mathbf{\Sigma}$ 拉伸", ha="center", va="bottom", fontsize=9.6, color=C_MAIN, fontweight="semibold")

    # Stage 3: axis-aligned ellipse (sigma1=3, sigma2=1 -> semi-axes 1.38 and 0.46)
    c3 = (8.35, y_top)
    a3, b3 = 1.38, 0.46
    ax_a.add_patch(
        Ellipse(c3, 2 * a3, 2 * b3, facecolor=C_LIGHT_BLUE, edgecolor=C_BLUE, lw=1.35, zorder=2)
    )
    ax_a.add_patch(Circle(c3, b3, facecolor="none", edgecolor="#AEB8C2", lw=0.85, ls=":", zorder=2))
    draw_arrow(ax_a, c3, (c3[0] + a3, c3[1]), color=C_BLUE, lw=1.9, mutation_scale=10)
    draw_arrow(ax_a, c3, (c3[0], c3[1] + b3), color=C_ORANGE, lw=1.9, mutation_scale=10)
    ax_a.text(c3[0] + 0.85, c3[1] - 0.62, r"$\sigma_1 = 3$", ha="center", va="top", fontsize=9.5, color=C_BLUE, fontweight="semibold")
    ax_a.text(c3[0] + 0.10, c3[1] + b3 + 0.12, r"$\sigma_2 = 1$", ha="left", va="bottom", fontsize=9.5, color=C_ORANGE, fontweight="semibold")
    ax_a.text(c3[0], y_top - 1.18, "③ 轴向独立拉伸", ha="center", va="top", fontsize=9.6, color=C_MAIN)

    # Curved arrow Stage 3 -> Stage 4 (U rotation) — label sits cleanly to right of curve!
    draw_arrow(
        ax_a,
        (7.90, 3.44),
        (6.28, 2.34),
        color=C_PURPLE,
        lw=1.75,
        rad=-0.20,
        mutation_scale=12,
        zorder=4,
    )
    ax_a.text(
        8.86,
        2.78,
        r"$\mathbf{U}$ 旋转 $45^\circ$" + "\n输出空间摆放",
        ha="center",
        va="center",
        fontsize=9.6,
        color=C_PURPLE,
        fontweight="semibold",
        linespacing=1.18,
    )

    # Stage 4 (bottom centerpiece): Rotated 45 deg output ellipse + rank-1 truncation line
    c4 = (3.85, 1.72)
    a4, b4 = 1.74, 0.58  # exact 3:1 aspect
    deg_u = 42.0
    rad_u = math.radians(deg_u)
    u1 = np.array([math.cos(rad_u), math.sin(rad_u)])
    u2 = np.array([-math.sin(rad_u), math.cos(rad_u)])

    ax_a.plot([c4[0] - 2.0, c4[0] + 2.0], [c4[1], c4[1]], color=C_GRID, lw=0.85, zorder=1)
    ax_a.plot([c4[0], c4[0]], [c4[1] - 1.45, c4[1] + 1.48], color=C_GRID, lw=0.85, zorder=1)
    ax_a.add_patch(
        Ellipse(
            c4,
            2 * a4,
            2 * b4,
            angle=deg_u,
            facecolor=C_LIGHT_BLUE,
            edgecolor=C_BLUE,
            lw=1.55,
            zorder=2,
        )
    )
    ax_a.add_patch(Circle(c4, b4, facecolor="none", edgecolor="#9AA9B8", lw=0.9, ls=":", zorder=2))

    # Rank-1 truncation line along u1 (extending slightly past the ellipse)
    p_lo = np.array(c4) - 1.92 * u1
    p_hi = np.array(c4) + 1.92 * u1
    ax_a.plot([p_lo[0], p_hi[0]], [p_lo[1], p_hi[1]], color=C_RED, lw=1.75, ls="--", zorder=3)

    # Orthogonal projection drop lines showing rank-1 approximation dropping sigma_2
    for ang_pt in (math.radians(58), math.radians(125), math.radians(-118)):
        pt_ell = np.array(c4) + a4 * math.cos(ang_pt) * u1 + b4 * math.sin(ang_pt) * u2
        pt_proj = np.array(c4) + a4 * math.cos(ang_pt) * u1
        ax_a.plot([pt_ell[0], pt_proj[0]], [pt_ell[1], pt_proj[1]], color=C_RED, lw=1.0, ls=":", alpha=0.85, zorder=4)
        ax_a.scatter([pt_ell[0]], [pt_ell[1]], s=18, color=C_BLUE, zorder=5)
        ax_a.scatter([pt_proj[0]], [pt_proj[1]], s=18, color=C_RED, zorder=5)

    # Major & minor semi-axis arrows
    tip1 = np.array(c4) + a4 * u1
    tip2 = np.array(c4) + b4 * u2
    draw_arrow(ax_a, c4, tuple(tip1), color=C_BLUE, lw=2.2, mutation_scale=12, zorder=6)
    draw_arrow(ax_a, c4, tuple(tip2), color=C_ORANGE, lw=2.0, mutation_scale=11, zorder=6)
    _right_angle_mark(ax_a, c4, tuple(u1), tuple(u2), size=0.16, color=C_MUTED, lw=0.95)

    ax_a.text(tip1[0] - 0.14, tip1[1] + 0.14, r"$\sigma_1 \vec{u}_1$", ha="center", va="bottom", fontsize=10.0, color=C_BLUE, fontweight="semibold")
    ax_a.text(tip2[0] - 0.10, tip2[1] + 0.08, r"$\sigma_2 \vec{u}_2$", ha="right", va="bottom", fontsize=10.0, color=C_ORANGE, fontweight="semibold")

    ax_a.annotate(
        "秩一最佳逼近线\n" + r"$\mathbf{G}_1 = \sigma_1 \vec{u}_1 \vec{v}_1^H$",
        xy=tuple(np.array(c4) + 1.25 * u1),
        xytext=(6.92, 0.72),
        fontsize=9.6,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.18,
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.25, shrinkA=2, shrinkB=4),
        zorder=7,
    )
    ax_a.text(0.28, 2.86, "④ 输出倾斜椭圆\n" + r"$\mathbf{G} = \mathbf{U}\mathbf{\Sigma}\mathbf{V}^H$", ha="left", va="top", fontsize=9.8, color=C_MAIN, linespacing=1.18)

    # --- Panel (b): Top mini ill-conditioned geometry + Bottom inverse gain curve ---
    sub_b = outer[0, 1].subgridspec(2, 1, height_ratios=[0.52, 1.0], hspace=0.22)
    ax_b_top = fig.add_subplot(sub_b[0, 0])
    ax_b_bot = fig.add_subplot(sub_b[1, 0])

    # Horizontally aligned (a) and (b) panel titles
    pos_a = ax_a.get_position()
    pos_b = ax_b_top.get_position()
    fig.text(0.5 * (pos_a.x0 + pos_a.x1), 0.878, "(a) SVD 三步几何变换与秩一截断", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)
    fig.text(0.5 * (pos_b.x0 + pos_b.x1), 0.878, "(b) 病态求逆噪声放大与 Tikhonov 阻尼", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)

    ax_b_top.set_xlim(0.0, 10.8)
    ax_b_top.set_ylim(0.0, 3.1)
    ax_b_top.axis("off")

    # Left: flat ill-conditioned ellipse with tiny noise ball along minor axis
    ec = (2.15, 1.50)
    ax_b_top.add_patch(
        Ellipse(ec, 3.60, 0.56, angle=10, facecolor=C_LIGHT_BLUE, edgecolor=C_BLUE, lw=1.35, zorder=2)
    )
    ax_b_top.add_patch(Circle(ec, 0.24, facecolor=C_LIGHT_RED, edgecolor=C_RED, lw=1.1, zorder=3))
    ax_b_top.text(2.15, 2.58, r"扁椭圆观测（$\sigma_2 \ll \sigma_1$）", ha="center", va="center", fontsize=9.5, color=C_MAIN)
    ax_b_top.text(2.15, 0.42, r"短轴微小噪声 $\Delta\vec{y}$", ha="center", va="center", fontsize=9.5, color=C_RED)

    # Arrow -> inversion
    draw_arrow(ax_b_top, (4.25, 1.50), (5.55, 1.50), color=C_MAIN, lw=1.45, mutation_scale=11)
    ax_b_top.text(4.90, 1.85, "求逆", ha="center", va="bottom", fontsize=9.5, color=C_MAIN, fontweight="semibold")

    # Right: blown-up pseudoinverse error spike vs Tikhonov damped error
    rc = (7.25, 1.50)
    ax_b_top.plot([5.85, 8.65], [rc[1], rc[1]], color=C_GRID, lw=0.85, zorder=1)
    ax_b_top.plot([rc[0], rc[0]], [0.18, 2.86], color=C_GRID, lw=0.85, zorder=1)
    # Huge red blow-up along v2
    draw_arrow(ax_b_top, rc, (rc[0], 2.82), color=C_RED, lw=2.3, mutation_scale=12, zorder=4)
    draw_arrow(ax_b_top, rc, (rc[0], 0.20), color=C_RED, lw=2.3, mutation_scale=12, zorder=4)
    ax_b_top.text(7.58, 2.62, r"$\mathbf{G}^+$ 放大 $1/\sigma_2$", ha="left", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    # Small green Tikhonov damped arrow
    draw_arrow(ax_b_top, (rc[0] + 0.40, rc[1]), (rc[0] + 0.40, rc[1] + 0.64), color=C_GREEN, lw=2.3, mutation_scale=11, zorder=5)
    ax_b_top.text(
        8.05,
        1.15,
        "Tikhonov\n阻尼压制",
        ha="left",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        linespacing=1.12,
        bbox=dict(boxstyle="round,pad=0.09", fc=C_BG, ec="none", alpha=0.88),
        zorder=6,
    )

    # Bottom quantitative gain curve: 1/sigma vs sigma / (sigma^2 + eps)
    sig = np.logspace(np.log10(0.045), np.log10(2.2), 260)
    eps = 0.04
    g_pinv = 1.0 / sig
    g_tikh = sig / (sig**2 + eps)

    ax_b_bot.plot(sig, g_pinv, color=C_RED, lw=1.9, ls="--", label=r"伪逆 $\mathbf{G}^+$：$1/\sigma$", zorder=3)
    ax_b_bot.plot(sig, g_tikh, color=C_BLUE, lw=2.3, label=r"Tikhonov：$\sigma/(\sigma^2+\varepsilon)$", zorder=4)

    # Mark weak mode sigma_2 = 0.06 and strong mode sigma_1 = 1.0
    s_weak, s_strong = 0.06, 1.0
    y_w_pinv = 1.0 / s_weak
    y_w_tikh = s_weak / (s_weak**2 + eps)
    y_s_tikh = s_strong / (s_strong**2 + eps)

    ax_b_bot.scatter([s_weak], [y_w_pinv], s=36, color=C_RED, zorder=6)
    ax_b_bot.scatter([s_weak], [y_w_tikh], s=36, color=C_BLUE, zorder=6)
    ax_b_bot.scatter([s_strong], [y_s_tikh], s=34, color=C_GREEN, zorder=6)

    draw_arrow(
        ax_b_bot,
        (s_weak, y_w_pinv - 0.8),
        (s_weak, y_w_tikh + 0.8),
        color=C_GREEN,
        lw=1.7,
        mutation_scale=10.5,
        zorder=5,
    )
    ax_b_bot.text(
        0.067,
        4.8,
        "弱模态增益\n平滑压低",
        ha="left",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        linespacing=1.15,
    )
    ax_b_bot.annotate(
        "强模态近无偏",
        xy=(s_strong, y_s_tikh),
        xytext=(0.75, 6.4),
        fontsize=9.5,
        color=C_GREEN,
        ha="center",
        va="bottom",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=4),
        zorder=6,
    )

    ax_b_bot.set_xscale("log")
    ax_b_bot.set_xlim(0.042, 2.3)
    ax_b_bot.set_ylim(0.0, 21.5)
    ax_b_bot.set_xticks([0.05, 0.1, 0.2, 0.5, 1.0, 2.0])
    ax_b_bot.set_xticklabels(["0.05", "0.1", "0.2", "0.5", "1.0", "2.0"])
    ax_b_bot.set_yticks([0, 5, 10, 15, 20])
    ax_b_bot.set_xlabel(r"奇异值 $\sigma_i$（$\varepsilon = 0.04$）", fontsize=FS_LABEL)
    ax_b_bot.set_ylabel("逆滤波增益", fontsize=FS_LABEL)
    ax_b_bot.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.38)
    _style_axes(ax_b_bot, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig119: SO(3) gimbal lock & unit-quaternion double cover / SLERP
# ---------------------------------------------------------------------------
def _draw_3d_ring(
    ax: plt.Axes,
    proj,
    depth,
    center_2d: tuple[float, float],
    pts_3d: np.ndarray,
    *,
    color: str,
    lw: float = 2.0,
    zorder: int = 3,
) -> None:
    """Draw a 3D ring with front (solid) and back (translucent dashed) depth cues."""
    xy = np.array([proj(p) for p in pts_3d])
    xy[:, 0] += center_2d[0]
    xy[:, 1] += center_2d[1]
    front = np.array([depth(p) >= -0.02 for p in pts_3d])

    for mask, ls, alpha, w_scale in ((front, "-", 0.96, 1.0), (~front, "--", 0.42, 0.8)):
        seg = xy.copy()
        seg[~mask] = np.nan
        ax.plot(seg[:, 0], seg[:, 1], color=color, lw=lw * w_scale, ls=ls, alpha=alpha, zorder=zorder)


def fig119_so3_quaternion_slerp_gimbal() -> plt.Figure:
    fig, (ax_a, ax_b) = plt.subplots(
        1,
        2,
        figsize=(9.4, 4.55),
        gridspec_kw={"width_ratios": [1.08, 1.04], "wspace": 0.10},
    )
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.03, right=0.98, top=0.83, bottom=0.08)
    fig.suptitle(
        "SO(3) 万向节死锁与单位四元数双覆盖及 SLERP 大圆弧插值",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    # --- Panel (a): 3D Gimbal rings at beta=25 deg (3 DOF) vs beta=90 deg (Gimbal Lock) ---
    ax_a.set_xlim(-2.88, 2.92)
    ax_a.set_ylim(-1.98, 1.76)
    ax_a.set_aspect("equal")
    ax_a.axis("off")

    pos_a = ax_a.get_position()
    pos_b = ax_b.get_position()
    fig.text(0.5 * (pos_a.x0 + pos_a.x1), 0.875, r"(a) $\mathrm{SO}(3)$ 刚体旋转与 $\beta = 90^\circ$ 万向节死锁", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)
    fig.text(0.5 * (pos_b.x0 + pos_b.x1), 0.875, "(b) 单位四元数双覆盖与 SLERP 轨迹对比", ha="center", va="bottom", fontsize=FS_TITLE, color=C_MAIN)

    proj, depth = _ortho_projector((0.80, 0.48, 0.36))
    t_ring = np.linspace(0.0, 2.0 * math.pi, 180)

    def draw_gimbal(cx: float, cy: float, beta_deg: float, is_locked: bool) -> None:
        Rb = _ry(beta_deg)
        # Outer Yaw ring (radius 0.96, in y-z plane, rotates about vertical z-axis)
        r_yaw = 0.94
        yaw_pts = np.stack([np.zeros_like(t_ring), r_yaw * np.cos(t_ring), r_yaw * np.sin(t_ring)], axis=-1)
        _draw_3d_ring(ax_a, proj, depth, (cx, cy), yaw_pts, color=C_BLUE, lw=2.2, zorder=3)

        # Middle Pitch ring (radius 0.72, mounted on y-axis, rotated by Ry(beta))
        r_pitch = 0.72
        base_pitch = np.stack([r_pitch * np.cos(t_ring), r_pitch * np.sin(t_ring), np.zeros_like(t_ring)], axis=-1)
        pitch_pts = base_pitch @ Rb.T
        _draw_3d_ring(ax_a, proj, depth, (cx, cy), pitch_pts, color=C_GREEN, lw=2.1, zorder=4)

        # Inner Roll ring (radius 0.48, perpendicular to x_roll = Rb @ e_x)
        r_roll = 0.48
        base_roll = np.stack([np.zeros_like(t_ring), r_roll * np.cos(t_ring), r_roll * np.sin(t_ring)], axis=-1)
        roll_pts = base_roll @ Rb.T
        _draw_3d_ring(ax_a, proj, depth, (cx, cy), roll_pts, color=C_RED, lw=2.1, zorder=5)

        # Yaw spin axis (+z)
        z_bot = proj((0.0, 0.0, -1.14))
        z_top = proj((0.0, 0.0, 1.22))
        draw_arrow(
            ax_a,
            (cx + z_bot[0], cy + z_bot[1]),
            (cx + z_top[0], cy + z_top[1]),
            color=C_BLUE,
            lw=1.75,
            mutation_scale=11,
            zorder=6,
        )

        # Pitch spin axis (+y)
        y_neg = proj((0.0, -0.96, 0.0))
        y_pos = proj((0.0, 1.04, 0.0))
        draw_arrow(
            ax_a,
            (cx + y_neg[0], cy + y_neg[1]),
            (cx + y_pos[0], cy + y_pos[1]),
            color=C_GREEN,
            lw=1.55,
            mutation_scale=10,
            zorder=6,
        )

        # Roll spin axis: x_roll = Rb @ e_x
        x_roll_dir = Rb @ np.array([1.0, 0.0, 0.0])
        if not is_locked:
            r_neg = proj(-0.86 * x_roll_dir)
            r_pos = proj(1.04 * x_roll_dir)
            draw_arrow(
                ax_a,
                (cx + r_neg[0], cy + r_neg[1]),
                (cx + r_pos[0], cy + r_pos[1]),
                color=C_RED,
                lw=1.8,
                mutation_scale=11,
                zorder=7,
            )
            ax_a.text(cx + z_top[0] + 0.08, cy + z_top[1] - 0.02, r"偏航 $\alpha$", ha="left", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold")
            ax_a.text(cx + y_pos[0] - 0.05, cy + y_pos[1] - 0.16, r"俯仰 $\beta$", ha="left", va="top", fontsize=9.5, color=C_GREEN, fontweight="semibold")
            ax_a.text(cx + r_pos[0] - 0.04, cy + r_pos[1] - 0.14, r"横滚 $\gamma$", ha="center", va="top", fontsize=9.5, color=C_RED, fontweight="semibold")
        else:
            # At beta=90 deg, x_roll = -e_z (collinear with Yaw z-axis!) — offset slightly to reveal overlap
            off = 0.09
            draw_arrow(
                ax_a,
                (cx + z_top[0] + off, cy + z_top[1] - 0.04),
                (cx + z_bot[0] + off, cy + z_bot[1] - 0.02),
                color=C_RED,
                lw=1.9,
                ls="--",
                mutation_scale=11,
                zorder=8,
            )
            ax_a.annotate(
                "偏航轴\n" + r"$\parallel$ 横滚轴",
                xy=(cx + z_top[0] + off + 0.03, cy + 0.80),
                xytext=(cx + 0.92, cy + 0.92),
                fontsize=9.5,
                color=C_RED,
                fontweight="semibold",
                ha="left",
                va="center",
                linespacing=1.12,
                arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.15, shrinkA=2, shrinkB=3),
                zorder=9,
            )
            ax_a.text(cx + y_pos[0] + 0.05, cy + y_pos[1] - 0.05, r"$\beta=90^\circ$", ha="left", va="top", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    # Left: Normal 3-DOF state
    draw_gimbal(-1.52, -0.02, 25.0, is_locked=False)
    ax_a.text(-1.52, 1.56, r"正常姿态（$\beta = 25^\circ$）" + "\n3 独立自由度", ha="center", va="center", fontsize=9.6, color=C_MAIN, fontweight="semibold", linespacing=1.18)

    # Right: Gimbal lock state
    draw_gimbal(1.36, -0.02, 90.0, is_locked=True)
    ax_a.text(1.36, 1.56, r"万向节死锁（$\beta = 90^\circ$）" + "\n丢失 1 自由度", ha="center", va="center", fontsize=9.6, color=C_RED, fontweight="semibold", linespacing=1.18)

    # Divider dashed line
    ax_a.plot([0.0, 0.0], [-1.22, 1.70], color=C_BORDER, lw=1.0, ls="--", zorder=1)

    # Bottom algebraic collapse summary card
    _card(
        ax_a,
        0.02,
        -1.62,
        5.62,
        0.56,
        r"$\mathbf{R}_z(\alpha)\mathbf{R}_y(90^\circ)\mathbf{R}_x(\gamma)$ 仅剩差角 $(\alpha - \gamma)$，偏航与横滚轴共线重合",
        fc=C_LIGHT_RED,
        ec=C_RED,
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.05,
        radius=0.09,
    )

    # --- Panel (b): Unit quaternion double cover & SLERP vs LERP vs unflipped long arc ---
    ax_b.set_xlim(-2.02, 2.04)
    ax_b.set_ylim(-1.78, 1.52)
    ax_b.set_aspect("equal")
    ax_b.axis("off")

    # Unit circle slice of S^3 in span{q0, q1}
    ax_b.add_patch(
        Circle((0, 0), 1.0, facecolor="#F5F8FB", edgecolor="#9AA9B8", lw=1.35, zorder=1)
    )
    ax_b.plot([-1.06, 1.06], [0.0, 0.0], color=C_GRID, lw=0.85, zorder=1)
    ax_b.plot([0.0, 0.0], [-1.06, 1.06], color=C_GRID, lw=0.85, zorder=1)

    th0 = math.radians(14.0)
    th1 = math.radians(84.0)  # Omega = 70 deg -> visible chord dip + unmistakable long arc 110 deg
    th1_neg = th1 - math.pi  # -96 deg (antipodal -q1)

    q0 = np.array([math.cos(th0), math.sin(th0)])
    q1 = np.array([math.cos(th1), math.sin(th1)])
    q1_neg = -q1

    # Antipodal diameter connecting q1 and -q1 (double cover)
    ax_b.plot([q1[0], q1_neg[0]], [q1[1], q1_neg[1]], color=C_PURPLE, lw=1.35, ls=":", zorder=2)

    # 1) SLERP shortest great-circle arc (green, constant angular speed)
    t_vals = np.linspace(0.0, 1.0, 60)
    ang_short = th0 + t_vals * (th1 - th0)
    ax_b.plot(np.cos(ang_short), np.sin(ang_short), color=C_GREEN, lw=2.8, zorder=5)
    for tk in (0.25, 0.50, 0.75):
        ak = th0 + tk * (th1 - th0)
        ax_b.scatter([math.cos(ak)], [math.sin(ak)], s=26, color=C_GREEN, edgecolor="white", lw=0.6, zorder=6)

    # 2) Linear chord LERP dipping inside unit sphere (orange dashed)
    ax_b.plot([q0[0], q1[0]], [q0[1], q1[1]], color=C_ORANGE, lw=1.9, ls="--", zorder=4)
    for tk in (0.25, 0.50, 0.75):
        pt_l = (1.0 - tk) * q0 + tk * q1
        ax_b.scatter([pt_l[0]], [pt_l[1]], s=24, color=C_ORANGE, zorder=6)
    # Radial projection arrow at midpoint showing chord dips inside sphere
    mid_lerp = 0.5 * (q0 + q1)
    mid_slerp = np.array([math.cos(0.5 * (th0 + th1)), math.sin(0.5 * (th0 + th1))])
    draw_arrow(ax_b, tuple(mid_lerp), tuple(mid_slerp), color=C_ORANGE, lw=1.15, ls=":", mutation_scale=8.5, zorder=5)

    # 3) Unflipped long arc from q0 clockwise down to -q1 (red thick dashed)
    ang_long = np.linspace(th0, th1_neg, 90)
    ax_b.plot(np.cos(ang_long), np.sin(ang_long), color=C_RED, lw=2.3, ls="-.", zorder=4)
    # Mid-arrow on long arc to show direction
    idx_m = 45
    draw_arrow(
        ax_b,
        (math.cos(ang_long[idx_m - 2]), math.sin(ang_long[idx_m - 2])),
        (math.cos(ang_long[idx_m + 2]), math.sin(ang_long[idx_m + 2])),
        color=C_RED,
        lw=1.5,
        mutation_scale=11,
        zorder=5,
    )

    # Origin rays to q0, q1 and angle Omega
    ax_b.plot([0.0, q0[0]], [0.0, q0[1]], color=C_MAIN, lw=1.1, zorder=3)
    ax_b.plot([0.0, q1[0]], [0.0, q1[1]], color=C_MAIN, lw=1.1, zorder=3)
    ax_b.add_patch(Arc((0, 0), 0.44, 0.44, theta1=14, theta2=84, color=C_BLUE, lw=1.35, zorder=4))
    ax_b.text(0.24, 0.28, r"$\Omega$", fontsize=10.0, color=C_BLUE, fontweight="semibold", ha="center", va="center")

    # Key quaternion endpoints
    ax_b.scatter([q0[0]], [q0[1]], s=54, color=C_BLUE, edgecolor="white", lw=0.9, zorder=7)
    ax_b.scatter([q1[0]], [q1[1]], s=54, color=C_GREEN, edgecolor="white", lw=0.9, zorder=7)
    ax_b.scatter([q1_neg[0]], [q1_neg[1]], s=54, color=C_RED, edgecolor="white", lw=0.9, zorder=7)

    ax_b.text(
        q0[0] + 0.12, q0[1] + 0.04, r"$\mathbf{q}_0$",
        fontsize=10.4, color=C_BLUE, fontweight="semibold", ha="left", va="center",
        bbox=dict(boxstyle="round,pad=0.10", fc=C_BG, ec="none", alpha=0.92), zorder=8,
    )
    ax_b.text(
        q1[0] + 0.08, q1[1] + 0.14, r"$\mathbf{q}_1$",
        fontsize=10.4, color=C_GREEN, fontweight="semibold", ha="center", va="bottom",
        bbox=dict(boxstyle="round,pad=0.10", fc=C_BG, ec="none", alpha=0.92), zorder=8,
    )
    ax_b.text(
        q1_neg[0] - 0.12, q1_neg[1] - 0.08, r"$-\mathbf{q}_1$",
        fontsize=10.4, color=C_RED, fontweight="semibold", ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.10", fc=C_BG, ec="none", alpha=0.92), zorder=8,
    )

    # Clean non-overlapping callouts
    ax_b.annotate(
        "SLERP 最短大圆弧\n（恒定角速度）",
        xy=(math.cos(math.radians(52)), math.sin(math.radians(52))),
        xytext=(0.94, 1.12),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.14,
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.2, shrinkA=2, shrinkB=4),
        zorder=7,
    )
    ax_b.annotate(
        "线性弦插值\n（凹陷变速）",
        xy=tuple(mid_lerp),
        xytext=(-1.94, 0.88),
        fontsize=9.5,
        color=C_ORANGE,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.14,
        arrowprops=dict(arrowstyle="-|>", color=C_ORANGE, lw=1.2, shrinkA=2, shrinkB=4),
        zorder=7,
    )
    ax_b.text(
        -1.22,
        -0.22,
        "双覆盖对跖点\n" + r"$\mathbf{q}_1 \sim -\mathbf{q}_1$" + "\n（同一旋转）",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_PURPLE,
        fontweight="semibold",
        linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.22", fc=C_LIGHT_PURPLE, ec=C_PURPLE, lw=0.85),
        zorder=6,
    )
    ax_b.annotate(
        "漏翻符号绕行长弧\n" + r"($\mathbf{q}_0^\top(-\mathbf{q}_1)<0$)",
        xy=(math.cos(math.radians(-46)), math.sin(math.radians(-46))),
        xytext=(0.56, -1.04),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.14,
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.2, shrinkA=2, shrinkB=4),
        zorder=7,
    )

    _card(
        ax_b,
        0.05,
        -1.56,
        3.56,
        0.38,
        r"若 $\mathbf{q}_0^\top\mathbf{q}_1 < 0$ 先令 $\mathbf{q}_1 \leftarrow -\mathbf{q}_1$，锁死最短圆弧",
        fc="#FFFFFF",
        ec=C_BORDER,
        fontsize=9.5,
        radius=0.07,
    )

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig120: Wirtinger steepest descent & MVDR / Frost constraint geometry
# ---------------------------------------------------------------------------
def fig120_wirtinger_mvdr_frost_geometry() -> plt.Figure:
    fig, (ax_a, ax_b) = plt.subplots(
        1,
        2,
        figsize=(9.4, 4.50),
        gridspec_kw={"width_ratios": [1.0, 1.08], "wspace": 0.16},
    )
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.065, right=0.975, top=0.83, bottom=0.11)
    fig.suptitle(
        "复平面 Wirtinger 最速下降方向与 MVDR/Frost 约束几何",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    # --- Panel (a): Complex w-plane for J(w) = |w|^2 (Wirtinger counterexample) ---
    ax_a.set_title("(a) 复平面 Wirtinger 最速下降与镜像错向", fontsize=FS_TITLE, pad=7)
    ax_a.set_xlim(-1.66, 1.72)
    ax_a.set_ylim(-1.46, 1.94)
    ax_a.set_aspect("equal")
    _style_axes(ax_a, grid=True)

    # Concentric level circles of J(w) = |w|^2
    for r_c, alpha_f in ((1.45, 0.06), (1.0, 0.10), (0.50, 0.16)):
        ax_a.add_patch(
            Circle((0, 0), r_c, facecolor=C_BLUE, edgecolor="#8DA4BC", lw=1.0, ls="--", alpha=alpha_f, zorder=1)
        )
        ax_a.add_patch(
            Circle((0, 0), r_c, facecolor="none", edgecolor="#94A8BD", lw=0.95, ls="--", zorder=2)
        )
    ax_a.axhline(0.0, color="#6A737C", lw=0.95, zorder=2)
    ax_a.axvline(0.0, color="#6A737C", lw=0.95, zorder=2)

    # Minimum at origin
    ax_a.scatter([0.0], [0.0], marker="*", s=110, color=C_BLUE, zorder=6)
    ax_a.text(0.09, -0.13, "谷底 $J=0$", ha="left", va="top", fontsize=9.5, color=C_BLUE, fontweight="semibold")

    # 1) Primary counterexample point w0 = j = (0, 1)
    w0 = (0.0, 1.0)
    ax_a.scatter([w0[0]], [w0[1]], s=46, color=C_MAIN, zorder=7)
    ax_a.text(-0.10, 1.02, r"$w_0 = \mathrm{j}$", ha="right", va="center", fontsize=10.2, color=C_MAIN, fontweight="semibold")
    # Correct steepest descent: -grad_{w*} J = -w0 = -j (straight down!)
    draw_arrow(ax_a, w0, (0.0, 0.30), color=C_GREEN, lw=2.5, mutation_scale=13, zorder=6)
    # Wrong holomorphic gradient: -grad_w J = -w0* = +j (straight UP!)
    draw_arrow(ax_a, w0, (0.0, 1.72), color=C_RED, lw=2.5, mutation_scale=13, zorder=6)

    ax_a.text(
        0.14,
        1.52,
        r"错向 $-\nabla_w J = -w_0^*$" + "\n沿虚轴爬坡发散！",
        ha="left",
        va="center",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        linespacing=1.16,
        bbox=dict(boxstyle="round,pad=0.22", fc=C_LIGHT_RED, ec=C_RED, lw=0.85),
        zorder=7,
    )
    ax_a.text(
        -0.12,
        0.54,
        "正确最速下降\n" + r"$-\nabla_{w^*} J = -w_0$",
        ha="right",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        linespacing=1.16,
        bbox=dict(boxstyle="round,pad=0.22", fc=C_LIGHT_GREEN, ec=C_GREEN, lw=0.85),
        zorder=7,
    )

    # 2) General off-axis point w1 = 0.8 + 0.6j (on |w|=1)
    w1 = np.array([0.80, 0.60])
    step = 0.62
    ax_a.scatter([w1[0]], [w1[1]], s=40, color=C_MAIN, zorder=7)
    ax_a.text(w1[0] + 0.08, w1[1] - 0.14, r"$w_1$", fontsize=10.0, color=C_MAIN, fontweight="semibold")
    # Correct: -w1 points straight to origin
    draw_arrow(ax_a, tuple(w1), tuple(w1 - step * w1), color=C_GREEN, lw=2.0, mutation_scale=11.5, zorder=6)
    # Wrong: -w1* = (-0.8, +0.6) (mirrored in Im!)
    w1_conj = np.array([w1[0], -w1[1]])
    draw_arrow(ax_a, tuple(w1), tuple(w1 - step * w1_conj), color=C_RED, lw=2.0, ls="--", mutation_scale=11.5, zorder=6)
    ax_a.text(0.92, 0.96, "虚部反号\n镜像错向", ha="left", va="center", fontsize=9.5, color=C_RED, linespacing=1.12)

    # 3) Real-axis point w2 = -1.0 (both agree along real axis!)
    w2 = (-1.0, 0.0)
    ax_a.scatter([w2[0]], [w2[1]], s=38, color=C_MAIN, zorder=7)
    draw_arrow(ax_a, (-1.0, 0.05), (-0.42, 0.05), color=C_GREEN, lw=1.9, mutation_scale=10.5, zorder=6)
    draw_arrow(ax_a, (-1.0, -0.05), (-0.42, -0.05), color=C_RED, lw=1.7, ls="--", mutation_scale=10.5, zorder=6)
    ax_a.text(-0.76, -0.34, "实轴上两方向巧合一致", ha="center", va="top", fontsize=9.5, color=C_MUTED)

    ax_a.text(
        0.06,
        -1.22,
        r"$J(w) = |w|^2$ 等值圆",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_MUTED,
        bbox=dict(boxstyle="round,pad=0.22", fc=C_BG, ec=C_BORDER, lw=0.85),
    )

    ax_a.set_xlabel(r"$\mathrm{Re}\{w\}$", fontsize=FS_LABEL)
    ax_a.set_ylabel(r"$\mathrm{Im}\{w\}$", fontsize=FS_LABEL)
    ax_a.set_xticks([-1, 0, 1])
    ax_a.set_yticks([-1, 0, 1])

    # --- Panel (b): Exact 2D MVDR full closed ellipse tangency + Frost projected-gradient zig-zag ---
    ax_b.set_title("(b) MVDR 椭圆相切最优点与 Frost 投影锯齿", fontsize=FS_TITLE, pad=7)

    # Exact SPD covariance R: strong noise axis along 22 deg, steering vector a along 66 deg
    ang_r = math.radians(22.0)
    Q_r = np.array([[math.cos(ang_r), -math.sin(ang_r)], [math.sin(ang_r), math.cos(ang_r)]])
    R = Q_r @ np.diag([4.2, 0.55]) @ Q_r.T
    R_inv = np.linalg.inv(R)
    a_vec = np.array([math.cos(math.radians(66.0)), math.sin(math.radians(66.0))])
    w_q = a_vec / float(a_vec @ a_vec)  # [0.407, 0.914]
    w_mvdr = (R_inv @ a_vec) / float(a_vec @ R_inv @ a_vec)  # [-0.314, 1.235]
    p_min = float(w_mvdr @ R @ w_mvdr)  # ~1.00

    # Full closed noise-power ellipses w^T R w = c centered at origin
    xg = np.linspace(-1.78, 1.78, 280)
    yg = np.linspace(-1.54, 1.98, 280)
    XX, YY = np.meshgrid(xg, yg)
    ZZ = R[0, 0] * XX**2 + 2.0 * R[0, 1] * XX * YY + R[1, 1] * YY**2

    ax_b.axhline(0.0, color="#C8C4BC", lw=0.8, zorder=1)
    ax_b.axvline(0.0, color="#C8C4BC", lw=0.8, zorder=1)

    levels_outer = [1.8 * p_min, 3.2 * p_min]
    ax_b.contour(XX, YY, ZZ, levels=levels_outer, colors=["#B88B7D"], linewidths=1.05, linestyles="--", zorder=2)
    ax_b.contourf(XX, YY, ZZ, levels=[0.0, p_min], colors=[C_LIGHT_RED], alpha=0.80, zorder=1)
    ax_b.contour(XX, YY, ZZ, levels=[p_min], colors=[C_RED], linewidths=2.15, zorder=3)

    # Linear constraint hyperplane a^T w = 1
    t_dir = np.array([-a_vec[1], a_vec[0]])
    t_dir = t_dir / np.linalg.norm(t_dir)
    p_h1 = w_q - 1.55 * t_dir
    p_h2 = w_q + 2.35 * t_dir
    ax_b.plot([p_h1[0], p_h2[0]], [p_h1[1], p_h2[1]], color=C_BLUE, lw=2.3, zorder=4)

    # Exact Frost projected-gradient zig-zag from w_q -> w_mvdr (4 clean steps!)
    P_perp = np.eye(2) - np.outer(a_vec, a_vec) / float(a_vec @ a_vec)
    mu = 0.20
    w_cur = w_q.copy()
    for step_idx in range(4):
        u_next = w_cur - mu * (R @ w_cur)  # unconstrained gradient descent step
        w_next = P_perp @ u_next + w_q     # orthogonal projection onto constraint hyperplane
        draw_arrow(ax_b, tuple(w_cur), tuple(u_next), color=C_ORANGE, lw=1.75, mutation_scale=9.5, zorder=6)
        draw_arrow(ax_b, tuple(u_next), tuple(w_next), color=C_GREEN, lw=1.75, ls="--", mutation_scale=9.5, zorder=6)
        if step_idx == 0:
            ax_b.scatter([u_next[0]], [u_next[1]], s=24, color=C_ORANGE, zorder=7)
        w_cur = w_next

    # Lagrange optimality normal arrow R * w_mvdr (parallel to a_vec, strictly perpendicular to hyperplane!)
    grad_dir = R @ w_mvdr
    grad_dir = grad_dir / np.linalg.norm(grad_dir) * 0.56
    draw_arrow(ax_b, tuple(w_mvdr), tuple(w_mvdr + grad_dir), color=C_PURPLE, lw=2.1, mutation_scale=11.5, zorder=7)
    _right_angle_mark(ax_b, tuple(w_mvdr), tuple(grad_dir), tuple(-t_dir), size=0.12, color=C_PURPLE, lw=1.05, zorder=7)

    # Key points: origin, w_q, w_mvdr
    ax_b.scatter([0.0], [0.0], s=22, color=C_MUTED, zorder=4)
    ax_b.scatter([w_q[0]], [w_q[1]], s=54, color=C_BLUE, edgecolor="white", lw=0.9, zorder=8)
    ax_b.scatter([w_mvdr[0]], [w_mvdr[1]], marker="*", s=140, color=C_RED, edgecolor="white", lw=0.6, zorder=8)

    # Clean non-overlapping annotations in open space
    ax_b.annotate(
        r"静态初值 $\vec{w}_q$",
        xy=tuple(w_q),
        xytext=(0.86, 1.08),
        fontsize=9.6,
        color=C_BLUE,
        fontweight="semibold",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.15, shrinkA=2, shrinkB=5),
        zorder=8,
    )
    ax_b.annotate(
        r"最优解 $\vec{w}_{\mathrm{MVDR}}$" + "\n（椭圆与约束面相切）",
        xy=tuple(w_mvdr),
        xytext=(-1.66, -0.96),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.14,
        bbox=dict(boxstyle="round,pad=0.04", fc="white", ec="none", alpha=0.88),
        arrowprops=dict(
            arrowstyle="-|>",
            color=C_RED,
            lw=1.25,
            connectionstyle="arc3,rad=-0.26",
            shrinkA=3,
            shrinkB=5,
        ),
        zorder=8,
    )
    ax_b.text(
        w_mvdr[0] + grad_dir[0] + 0.08,
        w_mvdr[1] + grad_dir[1] - 0.04,
        r"$\mathbf{R}\vec{w}_{\mathrm{MVDR}} \parallel \vec{a}$",
        ha="left",
        va="center",
        fontsize=9.6,
        color=C_PURPLE,
        fontweight="semibold",
    )
    ax_b.text(
        1.68,
        0.18,
        "约束超平面\n" + r"$\vec{a}^H\vec{w} = 1$",
        ha="right",
        va="top",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        linespacing=1.12,
    )
    ax_b.text(
        -0.02,
        -1.36,
        r"最小噪声功率椭圆 $\vec{w}^H\mathbf{R}\vec{w} = P_{\min}$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_RED,
        bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.85),
        zorder=7,
    )

    # Compact legend card for Frost steps in bottom-right open area
    _card(
        ax_b,
        0.92,
        -0.78,
        1.62,
        0.64,
        "Frost 更新：\n实线下降，虚线投影",
        fc=C_BG,
        ec=C_BORDER,
        tc=C_MAIN,
        fontsize=9.5,
        linespacing=1.22,
        radius=0.07,
        zorder=7,
    )

    ax_b.set_xlim(-1.74, 1.76)
    ax_b.set_ylim(-1.52, 1.94)
    ax_b.set_aspect("equal")
    ax_b.set_xlabel(r"权重分量 $w_1$", fontsize=FS_LABEL)
    ax_b.set_ylabel(r"权重分量 $w_2$", fontsize=FS_LABEL)
    ax_b.set_xticks([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    ax_b.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    _style_axes(ax_b, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig121: NNLS KKT tangent optimum, MagLS alternating projections & L1 shrinkage
# ---------------------------------------------------------------------------
def fig121_convex_kkt_magls_shrinkage() -> plt.Figure:
    fig = plt.figure(figsize=(9.4, 4.55), facecolor=C_BG)
    fig.suptitle(
        "非负最小二乘 KKT 切点、MagLS 交替投影与复平面软阈值收缩",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.975,
    )

    gs = fig.add_gridspec(
        1,
        3,
        width_ratios=[1.16, 0.96, 0.98],
        wspace=0.15,
        left=0.075,
        right=0.98,
        top=0.82,
        bottom=0.12,
    )

    # --- Panel (a): 2D NNLS KKT boundary tangency vs naive zero-clipping ---
    ax_a = fig.add_subplot(gs[0, 0])

    # Quadratic f(q) = 0.5 (q - q_ls)^T H (q - q_ls) with correlated H
    H = np.array([[2.0, 1.55], [1.55, 2.05]])
    q_ls = np.array([1.65, -0.82])
    q_clip = np.array([q_ls[0], 0.0])  # naive zero-clipped projection

    # Exact KKT optimum on boundary q2 = 0: H[0,0]*(q1* - q_ls0) + H[0,1]*(0 - q_ls1) = 0
    q1_opt = q_ls[0] + (H[0, 1] / H[0, 0]) * q_ls[1]
    q_opt = np.array([q1_opt, 0.0])

    def f_quad(q: np.ndarray) -> float:
        d = q - q_ls
        return 0.5 * float(d @ H @ d)

    f_opt = f_quad(q_opt)
    f_clip = f_quad(q_clip)

    # Feasible quadrant q1 >= 0, q2 >= 0
    ax_a.add_patch(
        Rectangle((0.0, 0.0), 2.55, 1.75, facecolor=C_LIGHT_GREEN, edgecolor="none", alpha=0.65, zorder=0)
    )
    ax_a.plot([0.0, 2.48], [0.0, 0.0], color=C_GREEN, lw=2.0, zorder=3)
    ax_a.plot([0.0, 0.0], [0.0, 1.65], color=C_GREEN, lw=2.0, zorder=3)
    ax_a.axhline(0.0, color="#6A737C", lw=0.8, zorder=1)
    ax_a.axvline(0.0, color="#6A737C", lw=0.8, zorder=1)

    # Contours
    xg = np.linspace(-0.28, 2.52, 260)
    yg = np.linspace(-1.42, 1.66, 260)
    XX, YY = np.meshgrid(xg, yg)
    DX, DY = XX - q_ls[0], YY - q_ls[1]
    ZZ = 0.5 * (H[0, 0] * DX**2 + 2.0 * H[0, 1] * DX * DY + H[1, 1] * DY**2)

    ax_a.contour(XX, YY, ZZ, levels=[0.30 * f_opt, 1.65 * f_clip], colors=["#B0B8C2"], linewidths=0.95, linestyles=":", zorder=2)
    ax_a.contour(XX, YY, ZZ, levels=[f_opt], colors=[C_GREEN], linewidths=2.2, zorder=4)
    ax_a.contour(XX, YY, ZZ, levels=[f_clip], colors=[C_RED], linewidths=1.8, linestyles="--", zorder=4)

    # Dashed projection from q_ls up to naive zero-clip
    draw_arrow(ax_a, tuple(q_ls), (q_clip[0], -0.05), color=C_RED, lw=1.45, ls="--", mutation_scale=10.5, zorder=5)

    # Upward KKT gradient arrow at q_opt (strictly perpendicular to active boundary q2=0!)
    g_vis = np.array([0.0, 0.72])
    draw_arrow(ax_a, tuple(q_opt), tuple(q_opt + g_vis), color=C_BLUE, lw=2.1, mutation_scale=11.5, zorder=7)
    _right_angle_mark(ax_a, tuple(q_opt), (1, 0), (0, 1), size=0.11, color=C_BLUE, lw=1.0, zorder=6)

    # Points: q_ls, q_opt, q_clip
    ax_a.scatter([q_ls[0]], [q_ls[1]], marker="x", s=64, linewidths=2.1, color=C_MAIN, zorder=7)
    ax_a.scatter([q_opt[0]], [q_opt[1]], marker="*", s=135, color=C_GREEN, edgecolor="white", lw=0.5, zorder=8)
    ax_a.scatter([q_clip[0]], [q_clip[1]], marker="s", s=46, color=C_RED, edgecolor="white", lw=0.7, zorder=8)

    # Labels (non-overlapping, crisp white halos over light contours)
    ax_a.text(0.14, 1.50, r"可行域 $\vec{q} \geq \vec{0}$", ha="left", va="top", fontsize=9.6, color=C_GREEN, fontweight="semibold")
    ax_a.text(
        q_ls[0] + 0.14,
        q_ls[1] - 0.14,
        "无约束解\n" + r"$\vec{q}_{\mathrm{LS}}$",
        ha="left",
        va="top",
        fontsize=9.5,
        color=C_MAIN,
        linespacing=1.12,
        bbox=dict(boxstyle="round,pad=0.06", fc="white", ec="none", alpha=0.80),
        zorder=7,
    )
    ax_a.text(
        q_opt[0] - 0.34,
        q_opt[1] + 0.78,
        r"梯度 $\vec{g}(\vec{q}^\star)$" + "\n" + r"$g_1=0,\ g_2>0$",
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        linespacing=1.12,
    )
    ax_a.annotate(
        r"KKT 相切最优 $\vec{q}^\star$" + f"\n（代价 {f_opt:.2f}）",
        xy=tuple(q_opt),
        xytext=(0.06, -0.98),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        linespacing=1.14,
        bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.85),
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.25, shrinkA=2, shrinkB=5),
        zorder=8,
    )
    ax_a.annotate(
        f"天真截零点\n（更高代价 {f_clip:.2f}）",
        xy=(q_clip[0], q_clip[1] + 0.05),
        xytext=(1.88, 0.92),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        va="center",
        linespacing=1.14,
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.25, shrinkA=2, shrinkB=5),
        zorder=8,
    )

    ax_a.set_xlim(-0.24, 2.50)
    ax_a.set_ylim(-1.38, 1.64)
    ax_a.set_aspect("equal")
    ax_a.set_xlabel(r"分量 $q_1$", fontsize=FS_LABEL)
    ax_a.set_ylabel(r"分量 $q_2$", fontsize=FS_LABEL)
    ax_a.set_xticks([0, 0.5, 1.0, 1.5, 2.0])
    ax_a.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    _style_axes(ax_a, grid=True)

    # --- Panel (b): Left (MagLS alternating projections) & Right (Complex L1 soft-thresholding) ---
    ax_m = fig.add_subplot(gs[0, 1])
    ax_s = fig.add_subplot(gs[0, 2])

    # Horizontally aligned (a) and (b) main panel titles
    pos_a = ax_a.get_position()
    pos_m = ax_m.get_position()
    pos_s = ax_s.get_position()
    fig.text(
        0.5 * (pos_a.x0 + pos_a.x1),
        0.875,
        "(a) 二维 NNLS 有效集 KKT 切点与天真截零",
        ha="center",
        va="bottom",
        fontsize=FS_TITLE,
        color=C_MAIN,
    )
    fig.text(
        0.5 * (pos_m.x0 + pos_s.x1),
        0.875,
        r"(b) MagLS 交替投影与复平面 $\ell_1$ 软阈值收缩",
        ha="center",
        va="bottom",
        fontsize=FS_TITLE,
        color=C_MAIN,
    )

    # Panel (b)-left: MagLS alternating projections between linear subspace C1 and magnitude circle C2
    ax_m.set_xlim(-1.46, 1.72)
    ax_m.set_ylim(-1.68, 2.18)
    ax_m.set_aspect("equal")
    ax_m.axis("off")

    m_rad = 0.90
    ax_m.add_patch(
        Circle((0, 0), m_rad, facecolor=C_LIGHT_ORANGE, edgecolor=C_ORANGE, lw=2.0, alpha=0.55, zorder=1)
    )
    ax_m.add_patch(Circle((0, 0), m_rad, facecolor="none", edgecolor=C_ORANGE, lw=2.0, zorder=2))
    ax_m.scatter([0.0], [0.0], s=18, color=C_MUTED, zorder=3)
    ax_m.plot([-1.25, 1.35], [0.0, 0.0], color=C_GRID, lw=0.8, zorder=1)
    ax_m.plot([0.0, 0.0], [-1.10, 1.65], color=C_GRID, lw=0.8, zorder=1)

    # Affine subspace C1: line n^T x = d_line (outside circle so gap shrinks visibly)
    line_ang = math.radians(122.0)  # normal points up-left
    n_vec = np.array([math.cos(line_ang), math.sin(line_ang)])
    t_vec = np.array([-n_vec[1], n_vec[0]])
    d_line = 1.22  # gap to circle is 1.22 - 0.90 = 0.32
    p0_line = d_line * n_vec
    l_a = p0_line - 1.55 * t_vec
    l_b = p0_line + 1.48 * t_vec
    ax_m.plot([l_a[0], l_b[0]], [l_a[1], l_b[1]], color=C_BLUE, lw=2.2, zorder=3)

    # Exact alternating projection iterates starting on C1
    u_pt = p0_line - 1.18 * t_vec  # initial point on C1 cleanly below title
    for k_iter in range(3):
        v_pt = m_rad * u_pt / np.linalg.norm(u_pt)  # radial projection onto C2 (phase preserved!)
        u_next = v_pt - (float(n_vec @ v_pt) - d_line) * n_vec  # orthogonal projection onto C1
        if k_iter == 0:
            ax_m.plot([0.0, v_pt[0]], [0.0, v_pt[1]], color=C_ORANGE, lw=0.95, ls=":", zorder=2)
        draw_arrow(ax_m, tuple(u_pt), tuple(v_pt), color=C_ORANGE, lw=1.65, mutation_scale=9.5, zorder=6)
        draw_arrow(ax_m, tuple(v_pt), tuple(u_next), color=C_BLUE, lw=1.65, mutation_scale=9.5, zorder=6)
        ax_m.scatter([u_pt[0]], [u_pt[1]], s=24, color=C_BLUE, zorder=7)
        ax_m.scatter([v_pt[0]], [v_pt[1]], s=24, color=C_ORANGE, zorder=7)
        if k_iter == 0:
            ax_m.text(u_pt[0] + 0.14, u_pt[1] - 0.04, r"$\vec{u}^{(0)}$", fontsize=9.5, color=C_BLUE, fontweight="semibold", ha="left", va="center")
            ax_m.text(v_pt[0] + 0.20, v_pt[1] + 0.06, r"$\vec{v}^{(0)}$", fontsize=9.5, color=C_ORANGE, fontweight="semibold", ha="left", va="bottom")
        u_pt = u_next
    ax_m.scatter([u_pt[0]], [u_pt[1]], s=26, color=C_GREEN, zorder=8)

    ax_m.text(0.12, 2.02, "MagLS 交替投影", ha="center", va="center", fontsize=10.0, color=C_MUTED, fontweight="semibold")
    pt_c1 = p0_line + 0.62 * t_vec
    ax_m.annotate(
        r"线性子空间 $\mathcal{C}_1$",
        xy=tuple(pt_c1),
        xytext=(-1.44, 1.44),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=1.15, shrinkA=2, shrinkB=3),
        zorder=7,
    )
    ax_m.text(0.0, -0.34, "目标幅度圆\n" + r"$\mathcal{C}_2:\ |d|=m$", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold", linespacing=1.14)
    _card(
        ax_m,
        0.12,
        -1.36,
        3.08,
        0.60,
        "保相投影圆环 + 正交投影子空间\n幅度误差单调不增",
        fc="#FFFFFF",
        ec=C_BORDER,
        fontsize=9.5,
        linespacing=1.22,
        radius=0.08,
    )

    # Panel (b)-right: Complex-plane L1 soft-thresholding dead-zone & radial shrinkage
    ax_s.set_xlim(-1.74, 1.84)
    ax_s.set_ylim(-1.68, 2.18)
    ax_s.set_aspect("equal")
    ax_s.axis("off")

    tau = 0.64
    # Dead-zone disk |z| <= tau
    ax_s.add_patch(
        Circle((0, 0), tau, facecolor=C_LIGHT_RED, edgecolor=C_RED, lw=1.7, ls="--", alpha=0.88, zorder=2)
    )
    draw_arrow(ax_s, (-1.45, 0), (1.58, 0), color="#6A737C", lw=0.95, mutation_scale=9, zorder=1)
    draw_arrow(ax_s, (0, -1.00), (0, 1.66), color="#6A737C", lw=0.95, mutation_scale=9, zorder=1)
    ax_s.text(1.56, -0.09, r"$\mathrm{Re}$", ha="right", va="top", fontsize=9.5, color=C_MUTED)
    ax_s.text(0.08, 1.60, r"$\mathrm{Im}$", ha="left", va="center", fontsize=9.5, color=C_MUTED)

    # Interior points inside dead-zone collapsing to 0
    for z_in in ((-0.42, 0.28), (0.34, -0.36)):
        ax_s.scatter([z_in[0]], [z_in[1]], s=24, color=C_RED, zorder=5)
        draw_arrow(ax_s, z_in, (0.04 * np.sign(z_in[0]), 0.04 * np.sign(z_in[1])), color=C_RED, lw=1.35, mutation_scale=9, zorder=5)
    ax_s.scatter([0.0], [0.0], s=32, color=C_RED, zorder=6)

    # Exterior points shrinking radially inward by exact distance tau (preserving phase!)
    ext_specs = [
        (math.radians(38.0), 1.38, True),
        (math.radians(144.0), 1.32, False),
        (math.radians(-136.0), 1.22, False),
        (math.radians(-38.0), 1.24, False),
    ]
    for ang_e, r_e, is_primary in ext_specs:
        p_orig = np.array([r_e * math.cos(ang_e), r_e * math.sin(ang_e)])
        p_shrunk = np.array([(r_e - tau) * math.cos(ang_e), (r_e - tau) * math.sin(ang_e)])
        ax_s.plot([0.0, p_orig[0]], [0.0, p_orig[1]], color=C_GREEN, lw=0.85, ls=":", alpha=0.65, zorder=2)
        ax_s.scatter([p_orig[0]], [p_orig[1]], s=34 if is_primary else 26, color=C_BLUE, zorder=6)
        ax_s.scatter([p_shrunk[0]], [p_shrunk[1]], s=34 if is_primary else 26, color=C_GREEN, zorder=6)
        draw_arrow(ax_s, tuple(p_orig), tuple(p_shrunk), color=C_GREEN, lw=2.0 if is_primary else 1.6, mutation_scale=10.5, zorder=6)
        if is_primary:
            ax_s.text(p_orig[0] + 0.08, p_orig[1] + 0.06, r"$z$", fontsize=10.2, color=C_BLUE, fontweight="semibold")
            ax_s.text(p_shrunk[0] + 0.14, p_shrunk[1] - 0.12, r"$\mathrm{prox}_{\tau|\cdot|}(z)$", fontsize=9.5, color=C_GREEN, fontweight="semibold", ha="left", va="top")
            mid_g = 0.5 * (p_orig + p_shrunk)
            ax_s.text(mid_g[0] - 0.22, mid_g[1] + 0.14, r"$-\tau$", fontsize=9.6, color=C_GREEN, fontweight="semibold")

    ax_s.text(0.10, 2.02, r"复平面 $\ell_1$ 软阈值收缩", ha="center", va="center", fontsize=10.0, color=C_MUTED, fontweight="semibold")
    ax_s.text(
        -0.98,
        1.32,
        r"死区 $|z|\leq\tau$" + "\n直接置零",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        linespacing=1.12,
    )
    ax_s.annotate(
        "",
        xy=(-0.46, 0.46),
        xytext=(-0.86, 1.00),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1),
        zorder=6,
    )
    _card(
        ax_s,
        0.10,
        -1.36,
        3.26,
        0.60,
        r"圆外保相向心收缩 $\tau$：" + "\n" + r"$(z/|z|)\,\max(|z|-\tau,\ 0)$",
        fc="#FFFFFF",
        ec=C_BORDER,
        fontsize=9.5,
        linespacing=1.24,
        radius=0.08,
    )

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig122: MM / IRLS Upper-Bound Descent vs. EM ELBO Lower-Bound Ascent
# ---------------------------------------------------------------------------
def fig122_mm_em_duality_geometry() -> plt.Figure:
    """Appendix C: Exact upside-down duality between MM/IRLS and EM."""
    apply_concept_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.40))
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.81, bottom=0.14, wspace=0.22)
    fig.suptitle(
        "MM/IRLS 相切上界下降与 EM 相切下界（ELBO）上升的上下对偶",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.96,
    )

    # ---- Panel (a): MM / IRLS majorization-minimization ----
    # Exact L-smooth non-convex objective with quadratic majorizer Q(x | x^(t)) >= J(x)
    def J_fn(x: np.ndarray | float) -> np.ndarray | float:
        return 0.45 * (x - 2.0) ** 2 + 0.65 * np.cos(2.0 * (x - 0.2)) + 1.20

    def Jp_fn(x: float) -> float:
        return 0.90 * (x - 2.0) - 1.30 * np.sin(2.0 * (x - 0.2))

    L_mm = 3.50

    def Q_fn(x: np.ndarray | float, x0: float) -> np.ndarray | float:
        return J_fn(x0) + Jp_fn(x0) * (x - x0) + 0.5 * L_mm * (x - x0) ** 2

    x0 = 0.30
    x1 = x0 - Jp_fn(x0) / L_mm  # 0.809
    x2 = x1 - Jp_fn(x1) / L_mm  # 1.466

    xg = np.linspace(-0.25, 2.75, 400)
    yg = J_fn(xg)
    ax1.plot(xg, yg, color=C_MAIN, lw=2.3, label=r"非凸原目标 $J(x)$", zorder=3)

    # First quadratic upper surrogate Q(x | x^(0))
    xq0 = np.linspace(max(-0.20, x0 - 0.50), min(2.45, x1 + 0.88), 220)
    yq0 = Q_fn(xq0, x0)
    mask0 = (yq0 <= 4.35) & ((xq0 <= x1) | (yq0 <= 3.05))
    ax1.plot(
        xq0[mask0],
        yq0[mask0],
        color=C_RED,
        lw=1.9,
        ls="--",
        label=r"第 1 步上界碗 $Q(x\mid x^{(0)})$",
        zorder=4,
    )
    ax1.fill_between(
        xq0[mask0],
        J_fn(xq0[mask0]),
        yq0[mask0],
        color=C_LIGHT_RED,
        alpha=0.45,
        zorder=1,
    )

    # Second quadratic upper surrogate Q(x | x^(1))
    xq1 = np.linspace(max(0.25, x1 - 0.55), min(2.60, x2 + 0.95), 220)
    yq1 = Q_fn(xq1, x1)
    mask1 = yq1 <= 3.65
    ax1.plot(
        xq1[mask1],
        yq1[mask1],
        color=C_GREEN,
        lw=1.9,
        ls="-.",
        label=r"第 2 步上界碗 $Q(x\mid x^{(1)})$",
        zorder=4,
    )
    ax1.fill_between(
        xq1[mask1],
        J_fn(xq1[mask1]),
        yq1[mask1],
        color=C_LIGHT_GREEN,
        alpha=0.45,
        zorder=1,
    )

    j0 = float(J_fn(x0))
    q10 = float(Q_fn(x1, x0))
    j1 = float(J_fn(x1))
    q21 = float(Q_fn(x2, x1))
    j2 = float(J_fn(x2))

    # Drop lines & tangent / minimum points
    for xv, yv, lbl_x in (
        (x0, j0, r"$x^{(0)}$"),
        (x1, j1, r"$x^{(1)}$"),
        (x2, j2, r"$x^{(2)}$"),
    ):
        ax1.plot([xv, xv], [0.02, yv], color=C_MUTED, lw=0.85, ls=":", zorder=2)

    ax1.scatter([x0], [j0], color=C_RED, edgecolor="white", s=54, lw=1.0, zorder=6)
    ax1.scatter([x1], [q10], color="white", edgecolor=C_RED, s=52, lw=1.6, zorder=6)
    ax1.scatter([x1], [j1], color=C_GREEN, edgecolor="white", s=54, lw=1.0, zorder=6)
    ax1.scatter([x2], [q21], color="white", edgecolor=C_GREEN, s=52, lw=1.6, zorder=6)
    ax1.scatter([x2], [j2], color=C_BLUE, edgecolor="white", s=56, lw=1.0, zorder=6)

    # Vertical drop arrows: surrogate minimum down to true J(x)
    draw_arrow(
        ax1, (x1, q10 - 0.04), (x1, j1 + 0.05), color=C_RED, lw=1.5, mutation_scale=11.0, zorder=6
    )
    draw_arrow(
        ax1, (x2, q21 - 0.04), (x2, j2 + 0.05), color=C_GREEN, lw=1.5, mutation_scale=11.0, zorder=6
    )

    # Annotations (placed cleanly in open space with zero curve collisions)
    ax1.annotate(
        "切点紧贴\n" + r"$Q=J$",
        xy=(x0 - 0.02, j0 - 0.04),
        xytext=(-0.18, 2.15),
        fontsize=9.4,
        color=C_RED,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=5),
    )
    ax1.annotate(
        "跳至碗底\n原目标再降",
        xy=(x1 + 0.04, 0.5 * (q10 + j1)),
        xytext=(1.46, 2.38),
        fontsize=9.4,
        color=C_RED,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=4),
    )
    ax1.text(
        1.25,
        0.30,
        r"$J(x^{(t+1)}) \leq Q(x^{(t+1)}\!\mid x^{(t)}) \leq J(x^{(t)})$",
        ha="center",
        va="center",
        fontsize=9.4,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.36", facecolor=C_BG, edgecolor=C_BORDER, lw=0.95),
        zorder=7,
    )

    ax1.set_xlim(-0.25, 2.75)
    ax1.set_ylim(0.0, 4.45)
    ax1.set_xticks([x0, x1, x2])
    ax1.set_xticklabels([r"$x^{(0)}$", r"$x^{(1)}$", r"$x^{(2)}$"])
    ax1.set_yticks([])
    ax1.set_xlabel(r"待优化参数 $x$")
    ax1.set_ylabel(r"目标函数值")
    ax1.set_title("(a) MM / IRLS：上方相切代理碗 → 单调下降", fontsize=FS_TITLE, pad=8)
    ax1.legend(loc="upper right", frameon=True, framealpha=0.96, fontsize=9.2, handlelength=2.0)
    _style_axes(ax1, grid=True)

    # ---- Panel (b): EM lower-bound maximization (upside-down dual) ----
    # Exact 1D 2-component GMM marginal log-likelihood & ELBO F(q^(t), theta)
    xs = np.array([-1.6, -1.2, -0.9, 1.5, 1.9, 2.3, 2.7, 3.0])
    mu1, pi1, pi2, sig = -1.2, 0.35, 0.65, 1.05

    def _gauss(x: np.ndarray, mu: np.ndarray | float) -> np.ndarray:
        return np.exp(-0.5 * ((x - mu) / sig) ** 2) / (np.sqrt(2.0 * np.pi) * sig)

    def loglik(th: np.ndarray) -> np.ndarray:
        p = pi1 * _gauss(xs[:, None], mu1) + pi2 * _gauss(xs[:, None], th[None, :])
        return np.sum(np.log(p), axis=0)

    def elbo(th: np.ndarray, th_ref: float) -> np.ndarray:
        p1 = pi1 * _gauss(xs, mu1)
        p2 = pi2 * _gauss(xs, th_ref)
        r = p2 / (p1 + p2)
        t1 = (1.0 - r)[:, None] * np.log(
            np.maximum(p1[:, None], 1e-300) / np.maximum(1.0 - r[:, None], 1e-300)
        )
        p2_th = pi2 * _gauss(xs[:, None], th[None, :])
        t2 = r[:, None] * np.log(
            np.maximum(p2_th, 1e-300) / np.maximum(r[:, None], 1e-300)
        )
        return np.sum(t1 + t2, axis=0)

    def em_step(th_ref: float) -> float:
        p1 = pi1 * _gauss(xs, mu1)
        p2 = pi2 * _gauss(xs, th_ref)
        r = p2 / (p1 + p2)
        return float(np.sum(r * xs) / np.sum(r))

    th0 = -0.15
    th1 = em_step(th0)  # 1.44
    th2 = em_step(th1)  # 2.13

    thg = np.linspace(-0.85, 3.45, 400)
    llg = loglik(thg)
    ax2.plot(thg, llg, color=C_MAIN, lw=2.3, label=r"对数似然 $\ln p(\vec{x};\theta)$", zorder=3)

    th_e0 = np.linspace(-0.75, 3.15, 240)
    f_e0 = elbo(th_e0, th0)
    m_e0 = f_e0 >= -27.8
    ax2.plot(
        th_e0[m_e0],
        f_e0[m_e0],
        color=C_RED,
        lw=1.9,
        ls="--",
        label=r"第 1 步 ELBO $\mathcal{F}(q^{(0)},\theta)$",
        zorder=4,
    )
    ax2.fill_between(
        th_e0[m_e0],
        f_e0[m_e0],
        loglik(th_e0[m_e0]),
        color=C_LIGHT_RED,
        alpha=0.45,
        zorder=1,
    )

    th_e1 = np.linspace(0.55, 3.40, 240)
    f_e1 = elbo(th_e1, th1)
    m_e1 = f_e1 >= -22.5
    ax2.plot(
        th_e1[m_e1],
        f_e1[m_e1],
        color=C_GREEN,
        lw=1.9,
        ls="-.",
        label=r"第 2 步 ELBO $\mathcal{F}(q^{(1)},\theta)$",
        zorder=4,
    )
    ax2.fill_between(
        th_e1[m_e1],
        f_e1[m_e1],
        loglik(th_e1[m_e1]),
        color=C_LIGHT_GREEN,
        alpha=0.45,
        zorder=1,
    )

    l0 = float(loglik(np.array([th0]))[0])
    f10 = float(elbo(np.array([th1]), th0)[0])
    l1 = float(loglik(np.array([th1]))[0])
    f21 = float(elbo(np.array([th2]), th1)[0])
    l2 = float(loglik(np.array([th2]))[0])

    for tv, lv in ((th0, l0), (th1, l1), (th2, l2)):
        ax2.plot([tv, tv], [-28.5, lv], color=C_MUTED, lw=0.85, ls=":", zorder=2)

    ax2.scatter([th0], [l0], color=C_RED, edgecolor="white", s=54, lw=1.0, zorder=6)
    ax2.scatter([th1], [f10], color="white", edgecolor=C_RED, s=52, lw=1.6, zorder=6)
    ax2.scatter([th1], [l1], color=C_GREEN, edgecolor="white", s=54, lw=1.0, zorder=6)
    ax2.scatter([th2], [f21], color="white", edgecolor=C_GREEN, s=52, lw=1.6, zorder=6)
    ax2.scatter([th2], [l2], color=C_BLUE, edgecolor="white", s=56, lw=1.0, zorder=6)

    # E-step vertical lift arrow (KL -> 0) at th1
    draw_arrow(
        ax2, (th1, f10 + 0.25), (th1, l1 - 0.25), color=C_RED, lw=1.6, mutation_scale=11.0, zorder=6
    )

    ax2.annotate(
        "E 步：竖直抬升\n" + r"$D_{\mathrm{KL}}\!\to 0$ 紧贴",
        xy=(th1 - 0.04, 0.5 * (f10 + l1)),
        xytext=(-0.72, -16.8),
        fontsize=9.5,
        color=C_RED,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=4),
    )
    ax2.annotate(
        "M 步：沿下界\n爬至峰顶",
        xy=(0.76, float(elbo(np.array([0.76]), th0)[0]) - 0.12),
        xytext=(0.12, -25.6),
        fontsize=9.4,
        color=C_GREEN,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=4),
    )
    ax2.text(
        1.30,
        -11.0,
        r"$\ln p(\vec{x};\theta^{(t+1)}) \geq \mathcal{F}(q^{(t)},\theta^{(t+1)}) \geq \ln p(\vec{x};\theta^{(t)})$",
        ha="center",
        va="center",
        fontsize=9.4,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.36", facecolor=C_BG, edgecolor=C_BORDER, lw=0.95),
        zorder=7,
    )

    ax2.set_xlim(-0.85, 3.45)
    ax2.set_ylim(-29.0, -9.5)
    ax2.set_xticks([th0, th1, th2])
    ax2.set_xticklabels([r"$\theta^{(0)}$", r"$\theta^{(1)}$", r"$\theta^{(2)}$"])
    ax2.set_yticks([])
    ax2.set_xlabel(r"模型参数 $\theta$")
    ax2.set_ylabel(r"边缘对数似然")
    ax2.set_title("(b) EM：下方相切 ELBO 下界 → 单调上升", fontsize=FS_TITLE, pad=8)
    ax2.legend(loc="lower right", frameon=True, framealpha=0.96, fontsize=9.2, handlelength=2.0)
    _style_axes(ax2, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig123: Fisher Information Peak Curvature & 2D Schur-Complement CRLB
# ---------------------------------------------------------------------------
def fig123_fisher_curvature_schur_crlb() -> plt.Figure:
    """Ch 00: Fisher curvature intuition & 2D (tau, phi) Schur projection."""
    apply_concept_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.40))
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.81, bottom=0.14, wspace=0.25)
    fig.suptitle(
        "期望对数似然的局部曲率与二维参数舒尔补",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.96,
    )

    # ---- Panel (a): Local quadratic approximation to the expected log-likelihood ----
    dt = np.linspace(-1.35, 1.35, 360)
    # Expected log-likelihood difference to second order: -0.5 * I * dt^2
    # High SNR / wideband: I_hi = 16.0 => sigma_hi = 0.25
    # Low SNR / narrowband: I_lo = 2.0 => sigma_lo = 0.707
    I_hi, I_lo = 16.0, 2.0
    sig_hi, sig_lo = 1.0 / np.sqrt(I_hi), 1.0 / np.sqrt(I_lo)

    ll_hi = -0.5 * I_hi * dt**2
    ll_lo = -0.5 * I_lo * dt**2

    ax1.plot(
        dt,
        ll_hi,
        color=C_BLUE,
        lw=2.3,
        label=r"高 SNR / 宽带：大曲率 $I(\tau)$",
        zorder=4,
    )
    ax1.plot(
        dt,
        ll_lo,
        color=C_RED,
        lw=2.1,
        ls="--",
        label=r"低 SNR / 窄带：小曲率 $I(\tau)$",
        zorder=4,
    )

    # Horizontal -1/2 drop reference line => intersects exactly at +/- sigma_CRLB
    ax1.axhline(-0.5, color=C_MUTED, lw=1.05, ls=":", zorder=2)
    ax1.text(
        1.32,
        -0.42,
        r"$\Delta\mathbb{E}[\ln p] = -\frac{1}{2}$",
        ha="right",
        va="bottom",
        fontsize=9.5,
        color=C_MUTED,
    )

    # Shaded +/- sigma bands down from -0.5
    ax1.axvspan(-sig_lo, sig_lo, color=C_LIGHT_RED, alpha=0.40, zorder=0)
    ax1.axvspan(-sig_hi, sig_hi, color=C_LIGHT_BLUE, alpha=0.72, zorder=1)
    ax1.scatter(
        [-sig_hi, sig_hi], [-0.5, -0.5], color=C_BLUE, edgecolor="white", s=46, lw=0.9, zorder=6
    )
    ax1.scatter(
        [-sig_lo, sig_lo], [-0.5, -0.5], color=C_RED, edgecolor="white", s=46, lw=0.9, zorder=6
    )

    # Double arrows showing +/- sigma_CRLB widths
    draw_arrow(
        ax1,
        (-sig_hi, -1.25),
        (sig_hi, -1.25),
        color=C_BLUE,
        lw=1.5,
        arrowstyle="<|-|>",
        mutation_scale=10.0,
        zorder=6,
    )
    ax1.text(
        0.0,
        -1.52,
        r"窄下界 $\pm\sigma_{\mathrm{CRLB}}$",
        ha="center",
        va="top",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
    )

    draw_arrow(
        ax1,
        (-sig_lo, -2.42),
        (sig_lo, -2.42),
        color=C_RED,
        lw=1.5,
        arrowstyle="<|-|>",
        mutation_scale=10.0,
        zorder=6,
    )
    ax1.text(
        0.0,
        -2.66,
        r"宽下界 $\pm\sigma_{\mathrm{CRLB}}$",
        ha="center",
        va="top",
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
    )

    ax1.text(
        0.0,
        -3.68,
        r"$I(\tau)=-\mathbb{E}\!\left[\frac{\partial^2\ln p}{\partial\tau^2}\right],\quad \sigma_{\mathrm{CRLB}}=\frac{1}{\sqrt{I(\tau)}}$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.36", facecolor=C_BG, edgecolor=C_BORDER, lw=0.95),
        zorder=7,
    )

    ax1.set_xlim(-1.35, 1.35)
    ax1.set_ylim(-4.25, 1.32)
    ax1.set_xticks([-1.0, 0.0, 1.0])
    ax1.set_xticklabels([r"$-1$", r"$0$", r"$+1$"])
    ax1.set_yticks([0.0, -1.0, -2.0, -3.0, -4.0])
    ax1.set_xlabel(r"归一化时延误差 $\Delta\tau = \tau - \tau_0$")
    ax1.set_ylabel(r"期望对数似然差 $\Delta\mathbb{E}[\ln p]$")
    ax1.set_title("(a) 真值附近的期望对数似然二次近似", fontsize=FS_TITLE, pad=8)
    ax1.legend(loc="upper center", frameon=True, fontsize=9.1)
    _style_axes(ax1, grid=True)

    # ---- Panel (b): 2D coupled (tau, phi) ellipse + Schur marginal projection ----
    # Exact normalized FIM: I = [[2, -2], [-2, 4]], I^{-1} = [[1, 0.5], [0.5, 0.5]]
    # Correlation rho = 1/sqrt(2) = 0.707; conditional half-width = 1/sqrt(2), marginal = 1.0
    cov = np.array([[1.0, 0.5], [0.5, 0.5]])
    eigvals, eigvecs = np.linalg.eigh(cov)
    angle_deg = float(np.degrees(np.arctan2(eigvecs[1, 1], eigvecs[0, 1])))
    ell_fill = Ellipse(
        (0.0, 0.0),
        width=2.0 * np.sqrt(eigvals[1]),
        height=2.0 * np.sqrt(eigvals[0]),
        angle=angle_deg,
        facecolor=C_LIGHT_BLUE,
        edgecolor=C_BLUE,
        linewidth=2.0,
        alpha=0.88,
        zorder=2,
    )
    ax2.add_patch(ell_fill)

    sig_cond = 1.0 / np.sqrt(2.0)  # 0.7071
    sig_marg = 1.0000

    # Axes through origin
    ax2.axhline(0.0, color=C_MUTED, lw=0.95, ls=":", zorder=1)
    ax2.axvline(0.0, color=C_MUTED, lw=0.95, ls=":", zorder=1)

    # Conditional slice (known phi => Delta_phi = 0)
    ax2.plot([-sig_cond, sig_cond], [0.0, 0.0], color=C_GREEN, lw=3.2, zorder=5)
    ax2.scatter(
        [-sig_cond, sig_cond], [0.0, 0.0], color=C_GREEN, edgecolor="white", s=46, lw=0.9, zorder=6
    )

    # Marginal projection vertical tangents at (+1, +0.5) and (-1, -0.5)
    ax2.plot([sig_marg, sig_marg], [-0.95, 0.62], color=C_RED, lw=1.45, ls="--", zorder=4)
    ax2.plot([-sig_marg, -sig_marg], [-0.95, -0.35], color=C_RED, lw=1.45, ls="--", zorder=4)
    ax2.scatter(
        [-sig_marg, sig_marg], [-0.5, 0.5], color=C_RED, edgecolor="white", s=48, lw=0.9, zorder=6
    )

    # Conditional bracket above slice
    draw_arrow(
        ax2,
        (-sig_cond, 0.16),
        (sig_cond, 0.16),
        color=C_GREEN,
        lw=1.4,
        arrowstyle="<|-|>",
        mutation_scale=9.5,
        zorder=6,
    )
    ax2.annotate(
        "已知初相切片\n" + r"$\sigma_{\mathrm{cond}}=1/\sqrt{I_{\tau\tau}}$",
        xy=(-0.22, 0.17),
        xytext=(-1.44, 0.96),
        fontsize=9.4,
        color=C_GREEN,
        ha="left",
        va="center",
        fontweight="semibold",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=4),
    )

    # Marginal projection bracket below ellipse
    draw_arrow(
        ax2,
        (-sig_marg, -0.86),
        (sig_marg, -0.86),
        color=C_RED,
        lw=1.55,
        arrowstyle="<|-|>",
        mutation_scale=10.5,
        zorder=6,
    )
    ax2.text(
        0.0,
        -1.02,
        r"未知初相边际投影：$\sigma_{\mathrm{marg}} = \sqrt{2}\,\sigma_{\mathrm{cond}}$",
        ha="center",
        va="top",
        fontsize=9.4,
        color=C_RED,
        fontweight="semibold",
    )

    # Schur complement box cleanly above the ellipse in upper right
    ax2.text(
        0.74,
        1.10,
        r"$\rho=1/\sqrt{2}$"
        + "\n"
        + r"$I_{\mathrm{eff}}=I_{\tau\tau}-\frac{I_{\tau\varphi}^2}{I_{\varphi\varphi}}=\frac{1}{2}I_{\tau\tau}$",
        ha="center",
        va="center",
        fontsize=9.1,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.34", facecolor=C_BG, edgecolor=C_BORDER, lw=0.95),
        zorder=7,
    )

    ax2.scatter([0.0], [0.0], color=C_MAIN, s=26, zorder=7)
    ax2.set_xlim(-1.52, 1.52)
    ax2.set_ylim(-1.32, 1.44)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_xticks([-1.0, 0.0, 1.0])
    ax2.set_xticklabels([r"$-1$", r"$0$", r"$+1$"])
    ax2.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax2.set_xlabel(r"归一化时延误差 $\tilde{\tau}=\omega\Delta\tau\sqrt{L\,\mathrm{SNR}}$")
    ax2.set_ylabel(r"归一化初相误差 $\tilde{\varphi}=\Delta\varphi\sqrt{L\,\mathrm{SNR}}$")
    ax2.set_title(r"(b) 二维 $(\tau,\varphi)$ 倾斜椭圆与舒尔补投影", fontsize=FS_TITLE, pad=8)
    _style_axes(ax2, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig124: 2D MSE Valley, AEC/BF Cascade & Stereo Non-Uniqueness Line
# ---------------------------------------------------------------------------
def fig124_aec_mse_cascade_stereo() -> plt.Figure:
    """Ch 06: 2D MSE condition-number canyon, cascade order & stereo nullspace."""
    apply_concept_style()
    fig = plt.figure(figsize=(9.4, 5.05), facecolor=C_BG)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.05, 1.05],
        height_ratios=[0.95, 1.18],
        left=0.07,
        right=0.98,
        top=0.83,
        bottom=0.11,
        wspace=0.26,
        hspace=0.38,
    )
    fig.suptitle(
        "二维 MSE 条件数峡谷、阵列级联顺序与立体声非唯一性直线",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.96,
    )

    # ---- Panel (a): 2D MSE condition-number canyon ----
    ax_a = fig.add_subplot(gs[:, 0])
    r_corr = 0.88
    R_xx = np.array([[1.0, r_corr], [r_corr, 1.0]])
    kappa2 = (1.0 + r_corr) / (1.0 - r_corr)  # ~15.7
    w_star = np.array([0.80, 0.20])

    w0_g = np.linspace(-0.05, 1.35, 220)
    w1_g = np.linspace(-0.25, 1.15, 220)
    W0, W1 = np.meshgrid(w0_g, w1_g)
    d0 = W0 - w_star[0]
    d1 = W1 - w_star[1]
    J_mse = R_xx[0, 0] * d0**2 + 2.0 * R_xx[0, 1] * d0 * d1 + R_xx[1, 1] * d1**2

    levels = [0.015, 0.05, 0.12, 0.25, 0.45, 0.75, 1.15]
    ax_a.contour(W0, W1, J_mse, levels=levels, colors=C_BLUE, linewidths=1.05, alpha=0.52, zorder=1)
    ax_a.contourf(
        W0,
        W1,
        J_mse,
        levels=[0.0, 0.05, 0.25, 0.75, 2.0],
        colors=[C_LIGHT_BLUE, "#F4F7FA", "#FAF9F6", "#FFFFFF"],
        alpha=0.55,
        zorder=0,
    )

    # Standard LMS zig-zagging down steep walls
    w_start = np.array([0.18, 0.96])
    w_cur = w_start.copy()
    mu_lms = 0.95
    lms_path = [w_cur.copy()]
    for _ in range(16):
        grad = R_xx @ (w_cur - w_star)
        w_cur = w_cur - mu_lms * grad
        lms_path.append(w_cur.copy())
    lms_path = np.array(lms_path)

    # Pre-whitened / APA / RLS straight path
    w_wh = w_start.copy()
    wh_path = [w_wh.copy()]
    for _ in range(6):
        w_wh = w_wh - 0.45 * (w_wh - w_star)
        wh_path.append(w_wh.copy())
    wh_path = np.array(wh_path)

    ax_a.plot(
        lms_path[:, 0],
        lms_path[:, 1],
        color=C_RED,
        lw=1.75,
        marker="o",
        markersize=3.6,
        label="普通 LMS（沿峭壁之字折返）",
        zorder=4,
    )
    ax_a.plot(
        wh_path[:, 0],
        wh_path[:, 1],
        color=C_GREEN,
        lw=2.1,
        marker="s",
        markersize=4.0,
        label="预白化 / APA / RLS（直奔谷底）",
        zorder=5,
    )
    ax_a.scatter(
        [w_start[0]], [w_start[1]], color=C_MAIN, edgecolor="white", s=54, lw=1.0, zorder=6
    )
    ax_a.scatter(
        [w_star[0]], [w_star[1]], color=C_ORANGE, edgecolor=C_MAIN, marker="*", s=145, lw=0.9, zorder=7
    )

    ax_a.text(
        w_start[0] - 0.14,
        w_start[1] + 0.06,
        r"初值 $\vec{w}^{(0)}$",
        ha="left",
        va="bottom",
        fontsize=9.4,
        color=C_MAIN,
        fontweight="semibold",
    )
    ax_a.annotate(
        r"维纳最优 $\vec{w}^\star$",
        xy=(w_star[0] + 0.03, w_star[1] + 0.02),
        xytext=(1.08, 0.42),
        fontsize=9.5,
        color=C_MAIN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=1.1, shrinkA=2, shrinkB=5),
    )
    ax_a.text(
        0.97,
        0.95,
        rf"$\kappa_2(\mathbf{{R}}_{{xx}})={kappa2:.1f}$"
        + "\n"
        + rf"长短半轴比 $\sqrt{{\kappa_2}}\approx {np.sqrt(kappa2):.1f}$",
        ha="center",
        va="center",
        fontsize=9.3,
        color=C_BLUE,
        bbox=dict(boxstyle="round,pad=0.34", facecolor=C_BG, edgecolor=C_BORDER, lw=0.95),
        zorder=7,
    )

    ax_a.set_xlim(-0.05, 1.35)
    ax_a.set_ylim(-0.25, 1.15)
    ax_a.set_aspect("equal", adjustable="box")
    ax_a.set_xlabel(r"滤波器抽头 $w_0$")
    ax_a.set_ylabel(r"滤波器抽头 $w_1$")
    ax_a.set_title(r"(a) 有色激励 MSE 峡谷：LMS 折返 vs 预白化", fontsize=FS_TITLE, pad=8)
    ax_a.legend(loc="lower left", frameon=True, fontsize=9.1)
    _style_axes(ax_a, grid=True)

    # ---- Panel (b) Top: AEC -> BF vs BF -> AEC cascade schematic ----
    ax_b1 = fig.add_subplot(gs[0, 1])
    ax_b1.set_xlim(0.0, 10.0)
    ax_b1.set_ylim(0.0, 4.65)
    ax_b1.axis("off")
    ax_b1.set_title("(b) 阵列级联顺序与立体声非唯一性直线", fontsize=FS_TITLE, pad=8)

    # Row 1: AEC -> BF (recommended)
    _card_centered(ax_b1, 5.0, 3.45, 9.8, 1.92, "", fc=C_LIGHT_GREEN, ec=C_GREEN, lw=1.15, radius=0.16, zorder=1)
    _card_centered(ax_b1, 0.88, 4.08, 0.96, 0.44, "推荐", fc=C_GREEN, ec=C_GREEN, tc="white", fontsize=8.8, fontweight="semibold", radius=0.10, zorder=5)
    ax_b1.text(1.56, 4.08, "AEC→BF（逐麦先行，路径与波束解耦）", ha="left", va="center", fontsize=9.1, color=C_GREEN, fontweight="semibold", zorder=5)
    _card_centered(ax_b1, 1.30, 3.12, 1.56, 0.86, r"$M$ 路麦", fc="white", ec=C_GREEN, fontsize=9.0, radius=0.10)
    _card_centered(ax_b1, 4.48, 3.12, 2.75, 0.86, r"$M\times$ 线性 AEC", fc="white", ec=C_GREEN, fontsize=9.0, fontweight="semibold", radius=0.10)
    _card_centered(ax_b1, 8.20, 3.12, 2.80, 0.86, "自适应波束 BF", fc="white", ec=C_BLUE, fontsize=9.0, radius=0.10)
    draw_arrow(ax_b1, (2.12, 3.12), (3.06, 3.12), color=C_GREEN, lw=1.4, mutation_scale=10.5)
    draw_arrow(ax_b1, (5.90, 3.12), (6.76, 3.12), color=C_GREEN, lw=1.4, mutation_scale=10.5)

    # Row 2: BF -> AEC (time-varying breaks LTI commutativity)
    _card_centered(ax_b1, 5.0, 1.15, 9.8, 2.10, "", fc=C_LIGHT_RED, ec=C_RED, lw=1.15, radius=0.16, zorder=1)
    _card_centered(ax_b1, 0.88, 1.86, 0.96, 0.44, "慎用", fc=C_RED, ec=C_RED, tc="white", fontsize=8.8, fontweight="semibold", radius=0.10, zorder=5)
    ax_b1.text(1.56, 1.86, r"BF→AEC（$w_m(t)$ 切换破 LTI 交换律）", ha="left", va="center", fontsize=9.1, color=C_RED, fontweight="semibold", zorder=5)
    _card_centered(ax_b1, 1.30, 0.82, 1.56, 1.04, r"$M$ 路麦", fc="white", ec=C_RED, fontsize=9.5, radius=0.10)
    _card_centered(ax_b1, 4.48, 0.82, 2.75, 1.04, "时变波束 BF", fc="white", ec=C_RED, fontsize=9.5, fontweight="semibold", radius=0.10)
    _, t_bf = _card_centered(ax_b1, 8.20, 0.82, 2.86, 1.04, "单路 AEC\n" + r"($H_{\mathrm{eff}}$ 跳变)", fc="white", ec=C_RED, fontsize=9.5, radius=0.10)
    if t_bf is not None:
        t_bf.set_linespacing(1.12)
    draw_arrow(ax_b1, (2.12, 0.82), (3.06, 0.82), color=C_RED, lw=1.4, mutation_scale=10.5)
    draw_arrow(ax_b1, (5.90, 0.82), (6.72, 0.82), color=C_RED, lw=1.4, mutation_scale=10.5)

    # ---- Panel (b) Bottom: Stereo AEC non-uniqueness line (x_2 = g x_1) ----
    ax_b2 = fig.add_subplot(gs[1, 1])
    h1_g = np.linspace(0.15, 1.65, 180)
    h2_g = np.linspace(-0.65, 0.75, 180)
    H1, H2 = np.meshgrid(h1_g, h2_g)
    # Exact L=1, g=1 (x_1 = x_2): residual^2 = (h_1 + h_2 - 1)^2
    res2 = (H1 + H2 - 1.0) ** 2
    ax_b2.contourf(
        H1,
        H2,
        res2,
        levels=[0.0, 0.015, 0.08, 0.25, 0.8],
        colors=[C_LIGHT_RED, "#FAF2EE", "#FAF9F6", "#FFFFFF"],
        alpha=0.80,
        zorder=0,
    )
    ax_b2.contour(
        H1, H2, res2, levels=[0.02, 0.10, 0.28], colors=C_RED, linewidths=0.85, linestyles="--", alpha=0.48, zorder=1
    )

    # Zero-residual line h_1 + g h_2 = h_eff (here g=1, h_eff=1.0)
    h1_line = np.linspace(0.32, 1.58, 100)
    h2_line = 1.0 - h1_line
    ax_b2.plot(h1_line, h2_line, color=C_RED, lw=2.3, zorder=3)

    # Exact Ch 06 L1861 example points: true (0.8, 0.2) and false (1.3, -0.3)
    h_true = (0.80, 0.20)
    h_false = (1.30, -0.30)
    ax_b2.scatter([h_true[0]], [h_true[1]], color=C_GREEN, edgecolor="white", marker="*", s=140, lw=0.9, zorder=6)
    ax_b2.scatter([h_false[0]], [h_false[1]], color=C_RED, edgecolor="white", marker="s", s=54, lw=1.0, zorder=6)

    # Shift vector alpha * zeta along nullspace line
    draw_arrow(
        ax_b2,
        (0.86, 0.14),
        (1.24, -0.24),
        color=C_PURPLE,
        lw=1.65,
        mutation_scale=11.0,
        zorder=5,
    )
    ax_b2.text(
        1.09,
        0.03,
        r"$+\alpha\vec{\zeta}$",
        fontsize=9.6,
        color=C_PURPLE,
        fontweight="semibold",
        ha="left",
        va="bottom",
    )

    ax_b2.annotate(
        r"真路径 $(0.8, 0.2)$",
        xy=h_true,
        xytext=(0.76, 0.56),
        fontsize=9.2,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=6),
    )
    ax_b2.annotate(
        r"假路径 $(1.3, -0.3)$" + "\n训练残差同为零",
        xy=h_false,
        xytext=(0.24, -0.44),
        fontsize=9.1,
        color=C_RED,
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=5),
    )
    ax_b2.text(
        1.58,
        0.54,
        r"同源 $x_2=g x_1$：" + "\n" + r"$h_1+g h_2=h_{\mathrm{eff}}$",
        fontsize=9.0,
        color=C_MAIN,
        ha="right",
        va="center",
        bbox=dict(boxstyle="round,pad=0.32", facecolor=C_BG, edgecolor=C_BORDER, lw=0.9),
        zorder=7,
    )

    ax_b2.set_xlim(0.15, 1.65)
    ax_b2.set_ylim(-0.65, 0.75)
    ax_b2.set_xlabel(r"左声道估计 $h_1$")
    ax_b2.set_ylabel(r"右声道估计 $h_2$")
    ax_b2.set_title("播放端立体声零空间直线（整条槽底零残差）", fontsize=10.6, pad=5)
    _style_axes(ax_b2, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig125: Polar-to-Cartesian EKF vs. UKF Sigma Points & IMM 4-Stage Loop
# ---------------------------------------------------------------------------
def fig125_ekf_ukf_imm_tracking() -> plt.Figure:
    """Ch 09: Banana distribution EKF vs. UKF & IMM 4-stage closed loop."""
    apply_concept_style()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(9.4, 4.75), gridspec_kw={"width_ratios": [0.95, 1.18]}
    )
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.075, right=0.985, top=0.82, bottom=0.13, wspace=0.10)
    fig.suptitle(
        "极坐标非线性变换（EKF vs UKF）与 IMM 四阶段交互混合闭环",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.96,
    )

    # ---- Panel (a): Polar -> Cartesian banana distribution (r0 = 2 m, sigma_theta = 0.4 rad) ----
    r0 = 2.0
    sig_th = 0.40
    sig_r = 0.035

    rng = np.random.default_rng(2026)
    n_mc = 520
    r_samp = rng.normal(r0, sig_r, size=n_mc)
    th_samp = rng.normal(0.0, sig_th, size=n_mc)
    x_mc = r_samp * np.sin(th_samp)
    y_mc = r_samp * np.cos(th_samp)

    # Reference circle arc r = r0 = 2.0 m
    th_arc = np.linspace(-1.05, 1.05, 200)
    ax1.plot(
        r0 * np.sin(th_arc),
        r0 * np.cos(th_arc),
        color=C_MUTED,
        lw=1.0,
        ls=":",
        alpha=0.75,
        zorder=1,
    )

    # Monte Carlo banana cloud
    ax1.scatter(
        x_mc,
        y_mc,
        s=9.5,
        color=C_BLUE,
        alpha=0.22,
        edgecolors="none",
        label="真实香蕉形点云",
        zorder=2,
    )

    # Analytic true mean: E[y] = r0 * exp(-0.5 * sig_th^2) = 1.8462 m
    y_true_mean = r0 * np.exp(-0.5 * sig_th**2)

    # EKF linearized tangent Gaussian at (0, 2.00): sigma_x = r0*sig_th = 0.80, sigma_y = sig_r
    # Draw 1.5-sigma ellipse for clear visual comparison
    scale = 1.5
    ekf_ell = Ellipse(
        (0.0, r0),
        width=2.0 * scale * (r0 * sig_th),
        height=2.0 * scale * sig_r,
        facecolor=C_LIGHT_RED,
        edgecolor=C_RED,
        linewidth=1.8,
        linestyle="--",
        alpha=0.65,
        label="EKF ($y=2.00$ m)",
        zorder=4,
    )
    ax1.add_patch(ekf_ell)
    ax1.scatter([0.0], [r0], color=C_RED, edgecolor="white", marker="X", s=68, lw=0.8, zorder=7)

    # UKF 1D textbook Sigma points (alpha=1, kappa=0, beta=2 => chi = 0, +/- 0.4 rad)
    th_sig = np.array([0.0, sig_th, -sig_th])
    x_sig = r0 * np.sin(th_sig)
    y_sig = r0 * np.cos(th_sig)
    # Weights: Wm = [0, 0.5, 0.5], Wc = [2.0, 0.5, 0.5]
    y_ukf_mean = float(0.5 * y_sig[1] + 0.5 * y_sig[2])  # 1.8421 m
    var_x_ukf = float(0.5 * x_sig[1] ** 2 + 0.5 * x_sig[2] ** 2)
    var_y_ukf = float(2.0 * (y_sig[0] - y_ukf_mean) ** 2 + sig_r**2)
    ukf_ell = Ellipse(
        (0.0, y_ukf_mean),
        width=2.0 * scale * np.sqrt(var_x_ukf),
        height=2.0 * scale * np.sqrt(var_y_ukf),
        facecolor=C_LIGHT_GREEN,
        edgecolor=C_GREEN,
        linewidth=2.0,
        alpha=0.45,
        label="UKF ($y=1.84$ m)",
        zorder=3,
    )
    ax1.add_patch(ukf_ell)
    ax1.scatter(
        x_sig,
        y_sig,
        color=C_GREEN,
        edgecolor="white",
        marker="D",
        s=58,
        lw=1.0,
        label="UKF Sigma 点",
        zorder=8,
    )
    ax1.scatter(
        [0.0],
        [y_ukf_mean],
        color=C_GREEN,
        edgecolor="white",
        marker="o",
        s=52,
        lw=1.0,
        zorder=7,
    )
    ax1.scatter(
        [0.0],
        [y_true_mean],
        color=C_ORANGE,
        edgecolor=C_MAIN,
        marker="*",
        s=125,
        lw=0.8,
        label="解析均值 (1.85 m)",
        zorder=9,
    )

    # Mark the bias in Cartesian y, the analytic/UKF means, and the sigma points.
    ax1.annotate(
        r"EKF 高估 $y$ 约 $0.15\ \mathrm{m}$",
        xy=(0.06, r0 + 0.04),
        xytext=(0.82, 2.28),
        fontsize=10.1,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=4),
    )
    ax1.annotate(
        "$y$ 的解析均值 1.85 m\nUKF 均值 1.84 m",
        xy=(-0.04, y_true_mean - 0.04),
        xytext=(-0.48, 1.32),
        fontsize=10.1,
        color=C_MAIN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_ORANGE, lw=1.15, shrinkA=2, shrinkB=5),
    )
    ax1.annotate(
        r"Sigma 点 $\chi_{\pm}$",
        xy=(x_sig[1], y_sig[1] - 0.04),
        xytext=(0.74, 1.32),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.15, shrinkA=2, shrinkB=5),
    )
    ax1.text(
        -1.58,
        2.28,
        r"$r_0=2\ \mathrm{m},\ \sigma_\theta=0.4\ \mathrm{rad}$",
        fontsize=9.5,
        color=C_MAIN,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.30", facecolor=C_BG, edgecolor=C_BORDER, lw=0.9),
    )

    ax1.set_xlim(-1.68, 1.68)
    ax1.set_ylim(0.66, 2.44)
    ax1.set_xlabel(r"横向坐标 $x = r\sin\theta\ (\mathrm{m})$")
    ax1.set_ylabel(r"纵向坐标 $y = r\cos\theta\ (\mathrm{m})$")
    ax1.set_title("(a) 极坐标非线性变换：EKF 偏差 vs UKF", fontsize=FS_TITLE, pad=8)
    ax1.legend(loc="lower center", ncol=2, frameon=True, fontsize=8.6, columnspacing=0.75, handletextpad=0.45)
    _style_axes(ax1, grid=True)

    # ---- Panel (b): IMM 4-stage interactive mixing closed loop ----
    ax2.set_xlim(0.0, 10.6)
    ax2.set_ylim(0.0, 10.1)
    ax2.axis("off")
    ax2.set_title("(b) IMM 四阶段交互混合递推闭环", fontsize=FS_TITLE, pad=8)

    # Stage 1: Interaction / Mixing
    _, t1 = _card_centered(
        ax2,
        5.55,
        8.85,
        6.60,
        1.72,
        "① 模式交互混合\n"
        + r"按 $\mu_{i|j}=\mu_i T_{ij}/c_j$ 混合初态 $(\hat{\vec{s}}_j^{\,0},\mathbf{P}_j^{\,0})$",
        fc=C_LIGHT_BLUE,
        ec=C_BLUE,
        lw=1.45,
        fontsize=9.5,
        radius=0.18,
    )
    if t1 is not None:
        t1.set_linespacing(1.44)

    # Stage 2: Parallel Model-Conditioned Filtering (Model 1 / Model 2)
    _card_centered(
        ax2, 5.55, 6.26, 6.60, 2.12, "", fc="#FFFFFF", ec=C_GREEN, lw=1.25, ls="--", radius=0.18, zorder=1
    )
    ax2.text(
        5.55,
        6.98,
        "② 并行条件滤波（独立预测与更新）",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        zorder=4,
    )
    _card_centered(
        ax2,
        3.98,
        5.90,
        2.96,
        1.12,
        "模式 1（静止）\n" + r"KF / EKF / UKF",
        fc=C_LIGHT_GREEN,
        ec=C_GREEN,
        lw=1.25,
        fontsize=9.5,
        radius=0.14,
    )
    _card_centered(
        ax2,
        7.12,
        5.90,
        2.96,
        1.12,
        "模式 2（匀速）\n" + r"KF / EKF / UKF",
        fc=C_LIGHT_GREEN,
        ec=C_GREEN,
        lw=1.25,
        fontsize=9.5,
        radius=0.14,
    )

    # Stage 3: Mode Likelihood & Probability Update
    _, t3 = _card_centered(
        ax2,
        5.55,
        3.56,
        6.60,
        1.68,
        "③ 似然与概率更新\n"
        + r"完整新息密度 $L_j \;\Rightarrow\; \mu_j^+ \propto c_j L_j$",
        fc=C_LIGHT_ORANGE,
        ec=C_ORANGE,
        lw=1.45,
        fontsize=9.5,
        radius=0.18,
    )
    if t3 is not None:
        t3.set_linespacing(1.44)

    # Stage 4: Weighted Output Fusion
    _, t4 = _card_centered(
        ax2,
        5.55,
        1.04,
        6.60,
        1.66,
        "④ 加权融合输出\n"
        + r"总体估计 $(\bar{\vec{s}},\bar{\mathbf{P}})$（含均值扩散项）",
        fc=C_LIGHT_PURPLE,
        ec=C_PURPLE,
        lw=1.45,
        fontsize=9.5,
        radius=0.18,
    )
    if t4 is not None:
        t4.set_linespacing(1.44)

    # Clean non-crossing vertical connectors ① -> ② -> ③ -> ④
    draw_arrow(ax2, (5.55, 7.99), (5.55, 7.33), color=C_BLUE, lw=1.55, mutation_scale=11.5, zorder=5)
    draw_arrow(ax2, (3.98, 5.33), (3.98, 4.40), color=C_GREEN, lw=1.45, mutation_scale=11.0, zorder=5)
    draw_arrow(ax2, (7.12, 5.33), (7.12, 4.40), color=C_GREEN, lw=1.45, mutation_scale=11.0, zorder=5)
    draw_arrow(ax2, (5.55, 2.72), (5.55, 1.87), color=C_PURPLE, lw=1.55, mutation_scale=11.5, zorder=5)

    # Current observation input pill on right with clean gap from ②/③ (right edge = 8.825)
    _card_centered(
        ax2,
        9.92,
        4.92,
        1.16,
        1.32,
        "观测\n" + r"$\vec{z}_t$",
        fc=C_LIGHT_RED,
        ec=C_RED,
        tc=C_RED,
        lw=1.25,
        fontsize=9.5,
        fontweight="semibold",
        radius=0.14,
    )
    draw_arrow(ax2, (9.58, 5.60), (8.86, 5.92), color=C_RED, lw=1.25, rad=0.16, mutation_scale=10.0)
    draw_arrow(ax2, (9.58, 4.24), (8.86, 3.74), color=C_RED, lw=1.25, rad=-0.16, mutation_scale=10.0)

    # Closed feedback loop rail on left: per-model posteriors from ③ back to ① (t -> t+1)
    rail_x = 0.98
    ax2.plot([2.25, rail_x, rail_x], [3.56, 3.56, 8.85], color=C_BLUE, lw=1.65, zorder=4)
    draw_arrow(ax2, (rail_x, 8.85), (2.24, 8.85), color=C_BLUE, lw=1.65, mutation_scale=12.0, zorder=5)
    ax2.text(
        rail_x,
        6.26,
        "各模式后验\n递推至 " + r"$t+1$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        linespacing=1.32,
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#FFFFFF", edgecolor=C_BLUE, lw=0.95),
        zorder=6,
    )

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# fig126: Near-Field Wavefront Curvature & Distance-Bubble Boundary Geometry
# ---------------------------------------------------------------------------
def fig126_nearfield_distance_bubble_geometry() -> plt.Figure:
    """Ch 15: [1, -2, 1] curvature differencing & Fraunhofer bubble r_F = 2D^2/lambda."""
    apply_concept_style()
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(9.5, 4.55), gridspec_kw={"width_ratios": [0.95, 1.18]}
    )
    fig.patch.set_facecolor(C_BG)
    fig.subplots_adjust(left=0.03, right=0.985, top=0.82, bottom=0.13, wspace=0.16)
    fig.suptitle(
        r"近场球面波前曲率、二阶空间差分与声学距离气泡边界几何",
        fontsize=FS_SUP,
        fontweight="semibold",
        y=0.96,
    )

    # ---- Panel (a): Curved near-field vs flat far-field across 3-mic ULA ----
    ax1.set_xlim(-2.45, 2.45)
    ax1.set_ylim(-2.18, 3.45)
    ax1.axis("off")
    ax1.set_title(r"(a) 同向 $0^\circ$ 波前曲率与 $[1,-2,1]$ 二阶差分", fontsize=FS_TITLE, pad=8)

    # Broadside 0 deg axis
    ax1.plot([0.0, 0.0], [-0.15, 3.22], color=C_MUTED, lw=0.95, ls=":", zorder=1)
    ax1.text(0.10, 3.26, r"正横 $0^\circ$", ha="left", va="center", fontsize=9.1, color=C_MUTED)

    # Far-field plane wavefronts (blue dashed horizontal lines, cleanly below top label)
    for y_pf in (2.78, 2.40):
        ax1.plot([-1.75, 1.75], [y_pf, y_pf], color=C_BLUE, lw=1.55, ls="--", zorder=2)
    draw_arrow(ax1, (-1.25, 2.76), (-1.25, 2.22), color=C_BLUE, lw=1.4, mutation_scale=10.5)
    draw_arrow(ax1, (1.25, 2.76), (1.25, 2.22), color=C_BLUE, lw=1.4, mutation_scale=10.5)
    ax1.text(
        -0.12,
        3.16,
        r"远场平面波（$\Delta r_\infty \approx 0$）",
        ha="right",
        va="center",
        fontsize=9.2,
        color=C_BLUE,
        fontweight="semibold",
    )

    # Near-field source at (0, r_src) emitting curved spherical wavefronts
    r_src = 1.55
    d_mic = 1.25
    ax1.scatter([0.0], [r_src], color=C_RED, edgecolor="white", marker="*", s=165, lw=0.9, zorder=7)
    ax1.text(
        0.16,
        r_src + 0.14,
        r"近场目标 $r_1$",
        ha="left",
        va="bottom",
        fontsize=9.4,
        color=C_RED,
        fontweight="semibold",
    )

    # Spherical wavefront arcs centered at (0, r_src)
    for rad_arc, lw_a, alp in ((0.55, 1.15, 0.55), (1.05, 1.35, 0.72), (r_src, 2.05, 0.96)):
        arc = Arc(
            (0.0, r_src),
            width=2.0 * rad_arc,
            height=2.0 * rad_arc,
            angle=0.0,
            theta1=208.0,
            theta2=332.0,
            color=C_RED,
            linewidth=lw_a,
            alpha=alp,
            zorder=3,
        )
        ax1.add_patch(arc)

    # Exact extra path lag Delta r_1 on the right outer mic (+d_mic, 0)
    dist_outer = float(np.hypot(d_mic, r_src))
    ux, uy = d_mic / dist_outer, -r_src / dist_outer
    px_arc, py_arc = r_src * ux, r_src + r_src * uy  # point where r=r_src arc hits ray to +d
    ax1.plot([0.0, px_arc], [r_src, py_arc], color=C_RED, lw=0.95, ls=":", alpha=0.75, zorder=2)
    ax1.plot([px_arc, d_mic], [py_arc, 0.0], color=C_RED, lw=2.8, zorder=5)
    ax1.annotate(
        r"额外程差 $\Delta r_1 > 0$",
        xy=(0.5 * (px_arc + d_mic) + 0.02, 0.5 * (py_arc + 0.0)),
        xytext=(1.22, 1.12),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="left",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=4),
    )

    # 3-mic ULA bar at y = 0
    ax1.plot([-1.60, 1.60], [0.0, 0.0], color=C_MAIN, lw=2.2, zorder=4)
    ax1.plot([-1.85, 1.85], [0.04, 0.04], color=C_BLUE, lw=1.35, ls="--", alpha=0.80, zorder=3)
    mic_xs = (-d_mic, 0.0, d_mic)
    mic_lbls = (r"麦$-1\ (-d)$", r"麦$0\ (0)$", r"麦$+1\ (+d)$")
    weights = (r"$+1$", r"$-2$", r"$+1$")
    w_cols = (C_BLUE, C_RED, C_BLUE)
    w_fcs = (C_LIGHT_BLUE, C_LIGHT_RED, C_LIGHT_BLUE)

    for mx, mlbl, wt, wc, wfc in zip(mic_xs, mic_lbls, weights, w_cols, w_fcs):
        ax1.scatter([mx], [0.0], color=C_MAIN, edgecolor="white", s=62, lw=1.1, zorder=6)
        ax1.text(mx, -0.22, mlbl, ha="center", va="top", fontsize=8.8, color=C_MAIN)
        draw_arrow(ax1, (mx, -0.46), (mx, -0.74), color=C_MUTED, lw=1.2, mutation_scale=9.5)
        _card_centered(
            ax1, mx, -0.98, 0.72, 0.44, wt, fc=wfc, ec=wc, tc=wc, lw=1.3, fontsize=10.2, fontweight="semibold", radius=0.10
        )

    # Summary algebraic cancellation card at bottom
    _, t_sum = _card_centered(
        ax1,
        0.0,
        -1.76,
        4.74,
        0.84,
        r"远场 $[1,1,1]^\top \rightarrow 1-2+1 = 0$（零陷相消）"
        + "\n"
        + r"近场 $[u_1,1,u_1]^\top \rightarrow 2(u_1-1)\neq 0$（保留曲率）",
        fc="#FFFFFF",
        ec=C_BORDER,
        tc=C_MAIN,
        lw=1.1,
        fontsize=8.9,
        radius=0.13,
    )
    if t_sum is not None:
        t_sum.set_linespacing(1.36)

    # ---- Panel (b): Top-down view of the broadside curvature scale ----
    # Normalized spatial coordinates (x / r_F, y / r_F)
    bubble = Wedge(
        (0.0, 0.0),
        r=1.0,
        theta1=0.0,
        theta2=180.0,
        facecolor=C_LIGHT_GREEN,
        edgecolor=C_GREEN,
        linewidth=1.9,
        linestyle="--",
        alpha=0.72,
        zorder=1,
    )
    ax2.add_patch(bubble)

    # Broadside ray ends above the region label.
    ax2.plot([0.0, 0.0], [0.29, 2.02], color=C_MUTED, lw=1.0, ls=":", zorder=2)

    # 3-mic ULA at origin with aperture D
    ax2.plot([-0.24, 0.24], [0.0, 0.0], color=C_MAIN, lw=2.8, zorder=5)
    ax2.scatter([-0.24, 0.0, 0.24], [0.0, 0.0, 0.0], color=C_MAIN, edgecolor="white", s=46, lw=0.9, zorder=6)
    draw_arrow(
        ax2,
        (-0.24, -0.14),
        (0.24, -0.14),
        color=C_MAIN,
        lw=1.15,
        arrowstyle="<|-|>",
        mutation_scale=8.5,
        zorder=5,
    )
    ax2.text(0.0, -0.20, r"阵列孔径 $D$", ha="center", va="top", fontsize=9.1, color=C_MAIN, fontweight="semibold")

    # Nearer target at r1 = 0.48 r_F
    ax2.scatter([0.0], [0.48], color=C_GREEN, edgecolor="white", marker="*", s=155, lw=0.9, zorder=7)
    mini_arc = Arc((0.0, 0.48), 0.36, 0.36, theta1=225, theta2=315, color=C_GREEN, lw=1.4, zorder=4)
    ax2.add_patch(mini_arc)
    ax2.annotate(
        "较近目标\n" + r"$r_1 < r_F$",
        xy=(0.06, 0.48),
        xytext=(1.47, 0.36),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=5),
    )

    # Interferer at r2 = 1.48 r_F and a second source with still less curvature.
    ax2.scatter([0.0], [1.48], color=C_RED, edgecolor="white", marker="s", s=56, lw=0.9, zorder=7)
    ax2.plot([-0.18, 0.18], [1.34, 1.34], color=C_RED, lw=1.45, ls="--", zorder=4)
    ax2.scatter([0.0], [1.82], color=C_ORANGE, edgecolor="white", marker="o", s=46, lw=0.9, zorder=7)
    ax2.plot([-0.18, 0.18], [1.70, 1.70], color=C_ORANGE, lw=1.25, ls="--", zorder=4)

    ax2.annotate(
        "较远干扰\n" + r"$r_2 > r_F$（曲率较弱）",
        xy=(0.06, 1.48),
        xytext=(1.12, 1.62),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.1, shrinkA=2, shrinkB=5),
    )
    ax2.annotate(
        "同向远源\n曲率更弱",
        xy=(-0.06, 1.82),
        xytext=(-1.22, 1.78),
        fontsize=9.5,
        color=C_ORANGE,
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_ORANGE, lw=1.05, shrinkA=2, shrinkB=5),
    )

    # Approximate broadside edge-path criterion r_F = 2D^2 / lambda.
    ang_b = np.radians(130.0)
    bx, by = np.cos(ang_b), np.sin(ang_b)
    ax2.annotate(
        r"夫琅禾费边界 $r_F = 2D^2/\lambda$" + "\n" + r"（边缘程差约 $\lambda/16$）",
        xy=(bx, by),
        xytext=(-1.08, 1.24),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.1, shrinkA=2, shrinkB=3),
    )

    # Region tags & scaling note cleanly in open quadrants
    ax2.text(
        -0.38,
        0.155,
        "曲率较明显区域\n" + r"($r \lesssim r_F$)",
        ha="center",
        va="center",
        fontsize=8.7,
        color=C_GREEN,
        fontweight="semibold",
    )
    ax2.text(
        1.28,
        1.02,
        r"$r_F \propto D^2 f$" + "\n" + r"$D\!\to\!\frac{1}{5}D \Rightarrow r_F\!\to\!\frac{1}{25}r_F$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_MAIN,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=C_BG, edgecolor=C_BORDER, lw=0.9),
        zorder=7,
    )

    ax2.set_xlim(-1.90, 1.90)
    ax2.set_ylim(-0.36, 2.08)
    ax2.set_aspect("equal", adjustable="box")
    ax2.set_xticks([-1.0, 0.0, 1.0])
    ax2.set_xticklabels([r"$-r_F$", r"$0$", r"$+r_F$"])
    ax2.set_yticks([0.0, 1.0, 2.0])
    ax2.set_yticklabels([r"$0$", r"$r_F$", r"$2r_F$"])
    ax2.set_xlabel(r"横向位置 $x$")
    ax2.set_ylabel(r"正横距离 $y$")
    ax2.set_title(r"(b) 正横曲率参考尺度 $r_F = 2D^2/\lambda$", fontsize=FS_TITLE, pad=8)
    _style_axes(ax2, grid=True)

    return finalize_figure(fig)


# ---------------------------------------------------------------------------
# Canonical orchestrator registry (consumed by scripts/make_concept_figures.py)
# ---------------------------------------------------------------------------
FIGURE_FUNCS: list[tuple[str, Callable[[], plt.Figure]]] = [
    ("fig116_euler_rotating_phasor.png", fig116_euler_rotating_phasor),
    ("fig117_zplane_polyphase_geometry.png", fig117_zplane_polyphase_geometry),
    ("fig118_svd_geometry_conditioning.png", fig118_svd_geometry_conditioning),
    ("fig119_so3_quaternion_slerp_gimbal.png", fig119_so3_quaternion_slerp_gimbal),
    ("fig120_wirtinger_mvdr_frost_geometry.png", fig120_wirtinger_mvdr_frost_geometry),
    ("fig121_convex_kkt_magls_shrinkage.png", fig121_convex_kkt_magls_shrinkage),
    ("fig122_mm_em_duality_geometry.png", fig122_mm_em_duality_geometry),
    ("fig123_fisher_curvature_schur_crlb.png", fig123_fisher_curvature_schur_crlb),
    ("fig124_aec_mse_cascade_stereo.png", fig124_aec_mse_cascade_stereo),
    ("fig125_ekf_ukf_imm_tracking.png", fig125_ekf_ukf_imm_tracking),
    ("fig126_nearfield_distance_bubble_geometry.png", fig126_nearfield_distance_bubble_geometry),
]
FIGURES: list[tuple[str, Callable[[], plt.Figure]]] = FIGURE_FUNCS


def save_all(out_dir: Path | None = None, dpi: int = DPI) -> list[Path]:
    """Render and save all 11 preview PNGs (fig116–fig126) with 256-color optimization."""
    apply_concept_style()
    target_dir = Path(out_dir) if out_dir is not None else ROOT / "figures"
    target_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    saved: list[Path] = []
    for filename, builder in FIGURE_FUNCS:
        fig = builder()
        suptitle_obj = getattr(fig, "_suptitle", None)
        if suptitle_obj is not None and suptitle_obj.get_text():
            suptitle_obj.set_text(strip_figure_prefix(suptitle_obj.get_text()))
        dest = target_dir / filename
        metadata = {
            "FigureFilename": filename,
            "SourceScript": "scripts/concept_figures_part3.py",
            "SourceScriptDigest": digest,
        }
        save_book_figure(
            fig,
            dest,
            dpi=dpi,
            quantize=True,
            metadata=metadata,
            bbox_inches="tight",
            pad_inches=0.12,
            facecolor=C_BG,
            close=True,
        )
        os.chmod(dest, 0o644)
        size_kib = dest.stat().st_size / 1024.0
        print(f"  {filename:46s}  {size_kib:6.1f} KiB")
        saved.append(dest)
    return saved


if __name__ == "__main__":
    print("[concept_figures_part3] Generating fig116–fig126 ...")
    save_all()
