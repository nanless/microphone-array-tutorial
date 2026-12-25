# -*- coding: utf-8 -*-
"""New pedagogical conceptual diagrams — Part 2 (fig102–fig115).

Self-contained publication-grade matplotlib builders for Chapters 08–15.
Zero imports from ``scripts/make_figures.py`` so conceptual figures stay
decoupled from numerical-report SHA chains.

Visual foundation delegates to ``scripts/plot_style.py`` (warm academic paper
``#FAF9F6``, six semantic primary colors + soft card tints, clean title helper,
and 256-color indexed PNG saving).

Usage (from repository root):
    .venv/bin/python scripts/concept_figures_part2.py
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
from matplotlib.patches import (
    Arc,
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)
import matplotlib.pyplot as plt
import numpy as np

try:
    from scripts import plot_style
except ModuleNotFoundError:
    import plot_style  # type: ignore[no-redef]

# ---------------------------------------------------------------------------
# Unified warm academic visual tokens from scripts/plot_style.py
# ---------------------------------------------------------------------------
PAPER_BG = plot_style.PAPER_BG      # #FAF9F6
AXES_BG = plot_style.AXES_BG        # #FFFFFF
C_MAIN = plot_style.INK             # #1E242B
C_BLUE = plot_style.BLUE            # #1F5A92
C_RED = plot_style.RED              # #B84A2E
C_GREEN = plot_style.GREEN          # #237263
C_ORANGE = plot_style.AMBER         # #C67B1E
C_PURPLE = plot_style.PURPLE        # #764B84
C_CHARCOAL = plot_style.CHARCOAL    # #2A2F35
C_BG_CARD = plot_style.PAPER_BG     # #FAF9F6
C_GRID = plot_style.GRID            # #DFDCD4
C_MUTED = plot_style.MUTED          # #5E6670
C_BORDER = plot_style.BORDER        # #CFC9BE

TINT_BLUE = plot_style.TINT_BLUE
TINT_RED = plot_style.TINT_RED
TINT_GREEN = plot_style.TINT_GREEN
TINT_ORANGE = plot_style.TINT_AMBER
TINT_PURPLE = plot_style.TINT_PURPLE
TINT_GRAY = plot_style.TINT_NEUTRAL

MAX_FIGURE_WIDTH = plot_style.MAX_FIGURE_WIDTH
FS_SUP = plot_style.FS_SUP
FS_TITLE = plot_style.FS_TITLE


def apply_style() -> None:
    """Apply the unified warm-paper academic rcParams via plot_style."""
    plot_style.apply_book_style(lang="zh")


apply_style()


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
    fontsize: float = 9.6,
    lw: float = 1.25,
    ls: str = "-",
    radius: float = 0.10,
    fontweight: str = "normal",
    linespacing: float = 1.28,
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


def _diamond(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str,
    *,
    fc: str = TINT_BLUE,
    ec: str = C_BLUE,
    tc: str = C_MAIN,
    fontsize: float = 9.5,
    lw: float = 1.4,
    fontweight: str = "semibold",
    linespacing: float = 1.20,
    zorder: int = 4,
) -> Polygon:
    """Draw a crisp decision diamond centered at (cx, cy)."""
    pts = [
        (cx, cy + h / 2.0),
        (cx + w / 2.0, cy),
        (cx, cy - h / 2.0),
        (cx - w / 2.0, cy),
    ]
    poly = Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=zorder)
    ax.add_patch(poly)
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
    return poly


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

    return proj


def _finalize(fig: plt.Figure) -> plt.Figure:
    """Apply consistent warm-paper backdrop, spine cleanup, and width cap."""
    fig.patch.set_facecolor(PAPER_BG)
    w, h = fig.get_size_inches()
    if w > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, h * MAX_FIGURE_WIDTH / w)
    for ax in fig.axes:
        if not ax.axison:
            ax.set_facecolor(PAPER_BG)
        else:
            ax.set_facecolor(AXES_BG)
            has_mesh = any(
                c.__class__.__name__ in ("QuadMesh", "QuadContourSet")
                for c in ax.collections
            )
            if not has_mesh and len(ax.images) == 0:
                if "top" in ax.spines:
                    ax.spines["top"].set_visible(False)
                if "right" in ax.spines and ax.yaxis.get_label_position() != "right":
                    ax.spines["right"].set_visible(False)
    return fig


# ---------------------------------------------------------------------------
# fig102: 2D Structural Map of Speech Separation Algorithms (Ch 08 §8.3)
# ---------------------------------------------------------------------------


def fig102_bss_hierarchy() -> plt.Figure:
    """2D coordinate structural map: Spatial model dimension vs Source spectral prior."""
    fig, ax = plt.subplots(figsize=(9.5, 5.95))
    plot_style.set_clean_suptitle(
        fig,
        "语音分离算法二维谱系：空间建模维度 × 源谱先验粒度",
        y=0.976,
    )
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 9.8)
    ax.axis("off")

    # Coordinate frame bounds: plot area x in [2.45, 15.75], y in [1.45, 9.05]
    x_min, x_max = 2.45, 15.75
    y_min, y_max = 1.45, 9.05

    # 4 Spatial modeling regime bands
    col_edges = [2.45, 5.78, 9.10, 12.42, 15.75]
    col_fills = ["#F5F8FB", "#FBF7F0", "#F1F7F4", "#F8F3FA"]
    col_labels = [
        "确定性盲解混\n(FD-ICA / IVA)",
        "低秩联合建模\n(ILRMA / MNMF)",
        "空间聚类与波束\n(cACGMM / GSS)",
        "神经掩码与端到端\n(DNN / 波形)",
    ]
    col_colors = [C_BLUE, C_ORANGE, C_GREEN, C_PURPLE]
    for i in range(4):
        ax.add_patch(
            Rectangle(
                (col_edges[i], y_min),
                col_edges[i + 1] - col_edges[i],
                y_max - y_min,
                facecolor=col_fills[i],
                edgecolor="none",
                alpha=0.70,
                zorder=0,
            )
        )
        if i > 0:
            ax.plot(
                [col_edges[i], col_edges[i]],
                [y_min, y_max],
                color=C_GRID,
                lw=0.9,
                ls="--",
                zorder=1,
            )
        cx_col = 0.5 * (col_edges[i] + col_edges[i + 1])
        ax.text(
            cx_col,
            0.94,
            col_labels[i],
            ha="center",
            va="center",
            fontsize=9.5,
            color=col_colors[i],
            fontweight="semibold",
            linespacing=1.22,
            zorder=3,
        )

    # 4 Source spectral prior granularity rows
    row_centers = [2.40, 4.30, 6.20, 8.10]
    row_seps = [3.35, 5.25, 7.15]
    row_labels = [
        "无源谱先验\n(独立/跨频)",
        "非负矩阵先验\n(NMF 低秩谱)",
        "深度时频掩码\n(TF-Mask)",
        "端到端波形\n(无固定 STFT)",
    ]
    for y_sep in row_seps:
        ax.plot([x_min, x_max], [y_sep, y_sep], color=C_GRID, lw=0.9, ls="--", zorder=1)
    for y_rc, r_lbl in zip(row_centers, row_labels):
        ax.text(
            x_min - 0.16,
            y_rc,
            r_lbl,
            ha="right",
            va="center",
            fontsize=9.5,
            color=C_MAIN,
            fontweight="semibold",
            linespacing=1.22,
            zorder=3,
        )
        ax.plot([x_min - 0.08, x_min], [y_rc, y_rc], color=C_CHARCOAL, lw=1.1, zorder=2)

    # Primary orthogonal axes
    _arrow(ax, (x_min, y_min), (x_max + 0.14, y_min), color=C_CHARCOAL, lw=1.6, ms=12.0, zorder=3)
    _arrow(ax, (x_min, y_min), (x_min, y_max + 0.24), color=C_CHARCOAL, lw=1.6, ms=12.0, zorder=3)
    ax.text(
        0.5 * (x_min + x_max),
        0.24,
        "空间混合与统计模型维度  →",
        ha="center",
        va="center",
        fontsize=10.4,
        color=C_MAIN,
        fontweight="semibold",
        zorder=4,
    )
    ax.text(
        0.34,
        0.5 * (y_min + y_max) + 0.10,
        "源谱先验建模粒度  →",
        ha="center",
        va="center",
        rotation=90,
        fontsize=10.4,
        color=C_MAIN,
        fontweight="semibold",
        zorder=4,
    )

    # Helper: method card with well-separated header, centered math micro-diagram, and footer pill
    def _method_node(
        cx: float,
        cy: float,
        w: float,
        h: float,
        title: str,
        premise: str,
        ec: str,
        fc: str,
        draw_icon_fn: Callable[[float, float], None],
    ) -> None:
        _card(ax, cx, cy, w, h, "", fc="white", ec=ec, lw=1.45, radius=0.14, zorder=3)
        hdr_h = 0.34
        hdr_y = cy + h / 2.0 - hdr_h / 2.0 - 0.05
        _card(
            ax, cx, hdr_y, w - 0.14, hdr_h, title,
            fc=ec, ec=ec, tc="white", fontsize=9.6, fontweight="semibold", radius=0.08, zorder=4,
        )
        foot_h = 0.31
        foot_y = cy - h / 2.0 + foot_h / 2.0 + 0.05
        _card(
            ax, cx, foot_y, w - 0.16, foot_h, premise,
            fc=fc, ec="none", tc=ec, fontsize=9.5, fontweight="semibold", radius=0.07, zorder=4,
        )
        # Midpoint of clear white interior between footer top and header bottom
        icon_cy = 0.5 * ((foot_y + foot_h / 2.0) + (hdr_y - hdr_h / 2.0))
        draw_icon_fn(cx, icon_cy)

    # --- Node 1 (Row 1, Col 1): FD-ICA -> AuxIVA / OverIVA ---
    def _icon_iva(cx: float, cy: float) -> None:
        # Left: 3 uncoupled freq bars (FD-ICA) -> arrow -> Right: coupled vector box (AuxIVA)
        for dy in (0.16, 0.0, -0.16):
            ax.plot([cx - 1.32, cx - 0.98], [cy + dy, cy + dy], color=C_BLUE, lw=1.6, zorder=5)
        _arrow(ax, (cx - 0.94, cy), (cx - 0.68, cy), color=C_MUTED, lw=1.1, ms=7.0, zorder=5)
        _card(ax, cx - 0.42, cy, 0.44, 0.48, "", fc=TINT_GREEN, ec=C_GREEN, lw=1.15, radius=0.07, zorder=4)
        for dy in (0.12, 0.0, -0.12):
            ax.plot([cx - 0.56, cx - 0.28], [cy + dy, cy + dy], color=C_GREEN, lw=1.35, zorder=5)
        ax.text(cx + 0.66, cy + 0.13, "逐频→跨频 $r_n$", ha="center", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold", zorder=5)
        ax.text(cx + 0.66, cy - 0.15, "耦合消排列", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    _method_node(
        4.12, 2.40, 3.08, 1.44,
        "FD-ICA → AuxIVA", "方阵 $M=N$ · OverIVA $M>N$", C_BLUE, TINT_BLUE, _icon_iva,
    )

    # --- Node 2 (Row 2, Col 2 left): ILRMA ---
    def _icon_ilrma(cx: float, cy: float) -> None:
        _card(ax, cx - 1.14, cy, 0.40, 0.48, "$\\mathbf{B}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.05, zorder=4)
        ax.text(cx - 0.78, cy, "×", ha="center", va="center", fontsize=10.0, color=C_MAIN, zorder=5)
        _card(ax, cx - 0.38, cy, 0.52, 0.36, "$\\mathbf{H}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.05, zorder=4)
        ax.text(cx + 0.70, cy + 0.13, "低秩 NMF 谱", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold", zorder=5)
        ax.text(cx + 0.70, cy - 0.15, "+ 秩一空间", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    _method_node(
        6.98, 4.30, 3.04, 1.44,
        "ILRMA", "正定 $M=N$ · 秩一混合", C_ORANGE, TINT_ORANGE, _icon_ilrma,
    )

    # --- Node 3 (Row 2, Col 2->3 right): MNMF / FastMNMF ---
    def _icon_mnmf(cx: float, cy: float) -> None:
        for r in range(3):
            for c in range(3):
                cell_fc = C_PURPLE if r == c else "#D7C3E0"
                ax.add_patch(
                    Rectangle(
                        (cx - 1.18 + c * 0.21, cy - 0.23 + (2 - r) * 0.16),
                        0.17,
                        0.135,
                        facecolor=cell_fc,
                        edgecolor="white",
                        lw=0.55,
                        zorder=4,
                    )
                )
        ax.text(cx + 0.45, cy + 0.13, "满秩 $\\mathbf{H}_{nf}$ + NMF", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold", zorder=5)
        ax.text(cx + 0.45, cy - 0.15, "适配混响与欠定", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    _method_node(
        10.52, 4.30, 3.08, 1.44,
        "MNMF / FastMNMF", "满秩协方差 · 支持 $M<N$", C_PURPLE, TINT_PURPLE, _icon_mnmf,
    )

    # --- Node 4 (Row 3, Col 3): cACGMM / GSS ---
    def _icon_gss(cx: float, cy: float) -> None:
        circ = Circle((cx - 0.86, cy), 0.25, facecolor=TINT_GREEN, edgecolor=C_GREEN, lw=1.0, zorder=4)
        ax.add_patch(circ)
        ax.scatter(
            [cx - 0.99, cx - 0.92, cx - 0.94],
            [cy + 0.10, cy + 0.16, cy + 0.05],
            s=12, color=C_BLUE, zorder=5,
        )
        ax.scatter(
            [cx - 0.74, cx - 0.69, cx - 0.78],
            [cy - 0.09, cy - 0.13, cy - 0.15],
            s=12, color=C_RED, zorder=5,
        )
        ax.text(cx + 0.42, cy + 0.13, "方向聚类软掩码", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold", zorder=5)
        ax.text(cx + 0.42, cy - 0.15, "驱动 MVDR 波束", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    _method_node(
        10.52, 6.20, 3.08, 1.44,
        "cACGMM / GSS", "多麦 $M\\geq 2$ · 活动导引", C_GREEN, TINT_GREEN, _icon_gss,
    )

    # --- Node 5 (Row 3, Col 4): Neural TF-Mask / TF-GridNet ---
    def _icon_tfmask(cx: float, cy: float) -> None:
        mask_pat = [
            [0.9, 0.8, 0.2, 0.1],
            [0.8, 0.9, 0.4, 0.2],
            [0.2, 0.3, 0.9, 0.8],
            [0.1, 0.2, 0.7, 0.9],
        ]
        for r in range(4):
            for c in range(4):
                v = mask_pat[r][c]
                cell_fc = C_BLUE if v > 0.6 else ("#9AB8D4" if v > 0.35 else TINT_BLUE)
                ax.add_patch(
                    Rectangle(
                        (cx - 1.20 + c * 0.17, cy - 0.23 + (3 - r) * 0.125),
                        0.14,
                        0.105,
                        facecolor=cell_fc,
                        edgecolor="white",
                        lw=0.4,
                        zorder=4,
                    )
                )
        ax.text(cx + 0.46, cy + 0.13, "深度掩码 / 复谱", ha="center", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold", zorder=5)
        ax.text(cx + 0.46, cy - 0.15, "联合神经波束", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=5)

    _method_node(
        14.08, 6.20, 3.08, 1.44,
        "神经掩码 / TF-GridNet", "单/多麦 $M\\geq 1$ · 数据驱动", C_BLUE, TINT_BLUE, _icon_tfmask,
    )

    # --- Node 6 (Row 4, Col 4): End-to-End Waveform ---
    def _icon_e2e(cx: float, cy: float) -> None:
        t_in = np.linspace(0.0, 1.0, 48)
        y_mix = 0.13 * np.sin(2 * np.pi * 2.5 * t_in) + 0.08 * np.sin(2 * np.pi * 6.0 * t_in)
        ax.plot(cx - 1.28 + 0.76 * t_in, cy + y_mix, color=C_CHARCOAL, lw=1.05, zorder=5)
        _arrow(ax, (cx - 0.48, cy), (cx - 0.18, cy), color=C_RED, lw=1.2, ms=7.8, zorder=5)
        y_s1 = 0.08 * np.sin(2 * np.pi * 2.5 * t_in)
        y_s2 = 0.08 * np.sin(2 * np.pi * 5.0 * t_in)
        ax.plot(cx - 0.12 + 0.72 * t_in, cy + 0.13 + y_s1, color=C_BLUE, lw=1.1, zorder=5)
        ax.plot(cx - 0.12 + 0.72 * t_in, cy - 0.13 + y_s2, color=C_RED, lw=1.1, zorder=5)
        ax.text(cx + 1.04, cy, "波形\n直出", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold", linespacing=1.12, zorder=5)

    _method_node(
        14.08, 8.10, 3.08, 1.44,
        "端到端波形（TasNet）", "单/多麦 $M\\geq 1$ · 强依赖数据", C_RED, TINT_RED, _icon_e2e,
    )

    # Clean progression arrows along the 2D staircase
    _arrow(ax, (5.68, 2.95), (6.15, 3.56), color=C_ORANGE, lw=1.6, ms=10.5, zorder=5)
    _arrow(ax, (8.52, 4.30), (8.95, 4.30), color=C_PURPLE, lw=1.6, ms=10.5, zorder=5)
    _arrow(ax, (10.52, 5.04), (10.52, 5.46), color=C_GREEN, lw=1.6, ls="--", ms=10.5, zorder=5)
    _arrow(ax, (12.08, 6.20), (12.52, 6.20), color=C_BLUE, lw=1.6, ms=10.5, zorder=5)
    _arrow(ax, (14.08, 6.94), (14.08, 7.36), color=C_RED, lw=1.6, ms=10.5, zorder=5)

    # Generous upper-left takeaway card (cleanly inside open quadrant, zero overflow)
    _card(
        ax,
        7.35,
        8.10,
        9.15,
        1.44,
        "二维演进规律与工程选型\n• 左下区（免训练统计）：可解释、零域外失真，但受源数与混响制约\n• 右上区（掩码/端到端）：单麦与重度重叠更强，但依赖训练域覆盖",
        fc="white",
        ec=C_BORDER,
        tc=C_MAIN,
        fontsize=9.5,
        lw=1.1,
        radius=0.12,
        linespacing=1.38,
        zorder=3,
    )

    fig.subplots_adjust(left=0.01, right=0.99, top=0.915, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig103: Continuous Speech Separation (CSS) Sliding Window & Stitching (Ch 08 §8.6)
# ---------------------------------------------------------------------------


def fig103_css_window_stitching() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.3, 5.05))
    plot_style.set_clean_suptitle(
        fig,
        "连续语音分离（CSS）：滑窗分段与重叠区槽位拼接",
        y=0.975,
    )
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 9.6)
    ax.axis("off")

    # Overlap highlight vertical bands connecting Tier 2 -> Tier 4
    ax.add_patch(Rectangle((6.35, 1.56), 1.65, 5.56, facecolor=TINT_ORANGE, edgecolor="none", alpha=0.72, zorder=0))
    ax.add_patch(Rectangle((9.95, 1.56), 1.65, 5.56, facecolor=TINT_ORANGE, edgecolor="none", alpha=0.72, zorder=0))

    # Tier 1: Multi-speaker horizontal Gantt lanes
    ax.text(1.32, 8.32, "连续会议输入\n（最多 2 人重叠）", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_MAIN)
    gantt_bars = [
        (2.85, 8.86, 5.80, 0.44, "说话人 A", C_BLUE, TINT_BLUE),
        (5.75, 8.32, 6.90, 0.44, "说话人 B", C_ORANGE, TINT_ORANGE),
        (11.80, 7.78, 3.35, 0.44, "说话人 C", C_GREEN, TINT_GREEN),
    ]
    for x0, y0, w, h, lbl, ec, fc in gantt_bars:
        _card(ax, x0 + w / 2.0, y0, w, h, lbl, fc=fc, ec=ec, tc=ec, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=3)

    # Tier 2: Sliding chunks
    ax.text(1.32, 6.50, "滑窗切块\n($N_{\\mathrm{win}},\\,N_{\\mathrm{hop}}$)", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_MAIN)
    for x0, y0, lbl, ec in ((2.75, 6.82, "窗口 1", C_BLUE), (6.35, 6.26, "窗口 2", C_PURPLE), (9.95, 6.82, "窗口 3", C_GREEN)):
        _card(ax, x0 + 2.625, y0, 5.25, 0.42, lbl, fc="white", ec=ec, tc=ec, fontsize=9.5, fontweight="semibold", lw=1.3, radius=0.07, zorder=4)

    _arrow(ax, (2.75, 7.24), (8.00, 7.24), color=C_MAIN, lw=1.1, style="<->", ms=8.5, zorder=5)
    ax.text(5.38, 7.45, r"$N_{\mathrm{win}}$", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")
    _arrow(ax, (2.75, 5.80), (6.35, 5.80), color=C_RED, lw=1.1, style="<->", ms=8.5, zorder=5)
    ax.text(4.55, 5.55, r"步长 $N_{\mathrm{hop}}$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(7.175, 5.66, "重叠区 1", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")
    ax.text(10.775, 5.66, "重叠区 2", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    # Tier 3: 2-slot separator outputs
    ax.text(1.32, 4.38, "逐块 2 槽输出\n（块间排列独立）", ha="center", va="center", fontsize=9.5, fontweight="semibold", color=C_MAIN)
    slot_blocks = [
        (2.75, 4.74, 4.15, "槽1: A", C_BLUE, TINT_BLUE),
        (2.75, 3.98, 4.15, "槽2: B", C_ORANGE, TINT_ORANGE),
        (7.45, 4.74, 3.05, "槽1: B (互换!)", C_ORANGE, TINT_ORANGE),
        (7.45, 3.98, 3.05, "槽2: A→静音", C_BLUE, TINT_BLUE),
        (11.05, 4.74, 4.15, "槽1: 静音→C", C_GREEN, TINT_GREEN),
        (11.05, 3.98, 4.15, "槽2: B", C_ORANGE, TINT_ORANGE),
    ]
    for x0, y0, w, lbl, ec, fc in slot_blocks:
        _card(ax, x0 + w / 2.0, y0, w, 0.56, lbl, fc=fc, ec=ec, tc=ec, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.07, zorder=4)

    _arrow(ax, (6.92, 4.68), (7.43, 4.04), color=C_RED, lw=1.45, ms=9.5, zorder=5)
    _arrow(ax, (6.92, 4.04), (7.43, 4.68), color=C_RED, lw=1.45, ms=9.5, zorder=5)
    _arrow(ax, (10.52, 4.68), (11.03, 4.04), color=C_GREEN, lw=1.45, ms=9.5, zorder=5)
    _arrow(ax, (10.52, 4.04), (11.03, 4.68), color=C_GREEN, lw=1.45, ls="--", ms=9.5, zorder=5)

    _card(ax, 7.175, 3.02, 1.56, 0.88, "", fc="white", ec=C_ORANGE, lw=1.15, radius=0.08, zorder=4)
    ax.plot([6.55, 7.80], [3.06, 2.66], color=C_BLUE, lw=1.85, zorder=5)
    ax.plot([6.55, 7.80], [2.66, 3.06], color=C_RED, lw=1.85, zorder=5)
    ax.text(6.86, 3.28, r"$1-r$", ha="center", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold", zorder=6)
    ax.text(7.58, 3.28, r"$r$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold", zorder=6)

    _card(ax, 4.45, 3.02, 2.95, 0.56, "极性/增益校准", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.08, zorder=5)
    _arrow(ax, (5.95, 3.02), (6.39, 3.02), color=C_RED, lw=1.3, ms=9.5, zorder=5)

    ax.text(11.20, 3.02, "重叠区互补窗淡变拼接（权重和恒为 1）", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold", zorder=5)
    ax.text(8.95, 2.12, "重叠区相关匹配：块 2 互换槽位对齐；块 2 静音槽空出，块 3 接续 C", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold", zorder=5)

    # Tier 4: Final continuous stitched 2-track stream
    ax.text(1.32, 0.96, "两路连续输出\n每路同时至多一人", ha="center", va="center", fontsize=9.8, fontweight="semibold", color=C_MAIN)
    _card(ax, 2.85 + 5.80 / 2.0, 1.28, 5.80, 0.46, "输出轨 1：说话人 A", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)
    ax.text(10.22, 1.28, "静音空出", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=4)
    _card(ax, 11.80 + 3.35 / 2.0, 1.28, 3.35, 0.46, "输出轨 1：接续说话人 C", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)
    _card(ax, 5.75 + 6.90 / 2.0, 0.62, 6.90, 0.46, "输出轨 2：说话人 B（全程连续）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.905, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig104: Recursive Bayesian Tracking & KF vs PF (Ch 09 §9.2)
# ---------------------------------------------------------------------------


def fig104_bayesian_kf_vs_pf() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.20), gridspec_kw={"width_ratios": [0.96, 1.14]})
    plot_style.set_clean_suptitle(
        fig,
        "递推贝叶斯追踪（预测—门控—更新）与卡尔曼对比粒子滤波",
        y=0.98,
    )

    # --- Panel (a): Predict -> Gate -> Update cycle ---
    ax = axes[0]
    ax.set_title("(a) 递推贝叶斯追踪闭环", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(0.0, 8.1)
    ax.axis("off")

    _card(ax, 5.10, 6.50, 6.20, 1.58, "① 预测（Predict）\n运动模型外推先验 $p(\\vec{s}_t\\mid \\vec{z}_{1:t-1})$", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)
    _card(ax, 7.50, 2.58, 4.60, 1.78, "② 门控（Gate）\nNIS 检验剔除杂波\n$\\varepsilon_\\nu \\leq \\gamma$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)
    _card(ax, 2.45, 2.58, 4.55, 1.78, "③ 更新（Update）\n似然融合得后验\n$p(\\vec{s}_t\\mid \\vec{z}_{1:t})$", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)

    _arrow(ax, (6.95, 5.68), (7.80, 3.52), color=C_BLUE, lw=1.55, rad=-0.18, ms=11.5)
    _arrow(ax, (5.16, 2.58), (4.76, 2.58), color=C_ORANGE, lw=1.55, ms=11.5)
    _arrow(ax, (2.25, 3.52), (3.20, 5.68), color=C_GREEN, lw=1.55, rad=-0.18, ms=11.5)

    _card(ax, 7.50, 0.56, 4.05, 0.74, "当前帧 DOA 观测 $\\vec{z}_t$", fc="white", ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.10)
    _arrow(ax, (7.50, 0.96), (7.50, 1.66), color=C_RED, lw=1.45, ms=10.5)
    ax.text(1.55, 4.86, "递推至\n$t+1$", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    # --- Panel (b): Bimodal wall-reflection posterior (KF vs PF) ---
    ax = axes[1]
    ax.set_title("(b) 墙面反射双峰后验：KF 与 PF 对比", fontsize=FS_TITLE, pad=6)

    th = np.linspace(-52.0, 52.0, 420)
    p1 = 0.56 * np.exp(-0.5 * ((th + 18.0) / 5.5) ** 2) / (5.5 * np.sqrt(2.0 * np.pi))
    p2 = 0.44 * np.exp(-0.5 * ((th - 22.0) / 6.2) ** 2) / (6.2 * np.sqrt(2.0 * np.pi))
    p_true = p1 + p2

    mu_kf = float(np.trapezoid(th * p_true, th) / np.trapezoid(p_true, th))
    var_kf = float(np.trapezoid(((th - mu_kf) ** 2) * p_true, th) / np.trapezoid(p_true, th))
    p_kf = np.exp(-0.5 * ((th - mu_kf) ** 2) / var_kf) / np.sqrt(2.0 * np.pi * var_kf)

    ax.fill_between(th, 0.0, p_true, facecolor=TINT_GREEN, alpha=0.85, zorder=1)
    ax.plot(th, p_true, color=C_GREEN, lw=2.0, label="真实双峰后验", zorder=3)
    ax.plot(th, p_kf, color=C_RED, lw=2.0, ls="--", label="KF 单高斯近似", zorder=4)

    rng = np.random.default_rng(7)
    pts_l = np.sort(rng.normal(-18.0, 4.8, 12))
    pts_r = np.sort(rng.normal(22.0, 5.2, 10))
    pts = np.concatenate([pts_l, pts_r])
    w_pts = (
        0.56 * np.exp(-0.5 * ((pts + 18.0) / 5.5) ** 2) / (5.5 * np.sqrt(2.0 * np.pi))
        + 0.44 * np.exp(-0.5 * ((pts - 22.0) / 6.2) ** 2) / (6.2 * np.sqrt(2.0 * np.pi))
    )
    markerline, stemlines, _ = ax.stem(pts, w_pts * 0.92, linefmt="-", markerfmt="o", basefmt=" ", label="PF 加权粒子")
    plt.setp(stemlines, color=C_BLUE, linewidth=1.15, alpha=0.85, zorder=5)
    plt.setp(markerline, color=C_BLUE, markersize=3.8, zorder=6)

    ax.annotate("直达声峰\n(-18°)", xy=(-18.0, 0.041), xytext=(-46.0, 0.050), fontsize=9.5, color=C_GREEN, fontweight="semibold", arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1))
    ax.annotate("墙面反射峰\n(+22°)", xy=(22.0, 0.029), xytext=(29.0, 0.041), fontsize=9.5, color=C_GREEN, fontweight="semibold", arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1))
    ax.annotate("KF 均值落入\n零概率空谷", xy=(mu_kf, float(np.max(p_kf))), xytext=(1.5, 0.042), fontsize=9.5, color=C_RED, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.15))

    ax.set_xlim(-52.0, 52.0)
    ax.set_ylim(0.0, 0.070)
    ax.set_xlabel("方位角 $\\theta$ (°)")
    ax.set_ylabel("后验概率密度")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.32)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.14, wspace=0.16)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig105: Multi-Target Gating, Hungarian Hard vs JPDA Soft Weights (Ch 09 §9.3)
# ---------------------------------------------------------------------------


def fig105_multitarget_gating_jpda() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.25), gridspec_kw={"width_ratios": [1.10, 0.98]})
    plot_style.set_clean_suptitle(
        fig,
        "多目标数据关联：马氏门控椭圆、匈牙利硬指派与 JPDA 软权重",
        y=0.98,
    )

    # --- Panel (a): Two crossing tracks & overlapping Mahalanobis ellipses ---
    ax = axes[0]
    ax.set_title("(a) 交叉轨迹与重叠马氏门控椭圆", fontsize=FS_TITLE, pad=6)

    t1_x = np.array([0.55, 1.05, 1.56, 2.06])
    t1_y = np.array([1.20, 1.56, 1.92, 2.28])
    t2_x = np.array([0.45, 1.07, 1.70, 2.32])
    t2_y = np.array([2.82, 2.53, 2.25, 1.96])

    ax.plot(t1_x, t1_y, color=C_BLUE, lw=2.0, marker="o", ms=4.5, label="轨迹 1 预测", zorder=4)
    ax.plot(t2_x, t2_y, color=C_ORANGE, lw=2.0, marker="s", ms=4.5, label="轨迹 2 预测", zorder=4)

    e1 = Ellipse((2.06, 2.28), width=1.66, height=1.06, angle=24, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.5, alpha=0.64, zorder=2)
    e2 = Ellipse((2.32, 1.96), width=1.66, height=1.06, angle=-22, facecolor=TINT_ORANGE, edgecolor=C_ORANGE, lw=1.5, alpha=0.58, zorder=2)
    ax.add_patch(e1)
    ax.add_patch(e2)

    # Both measurements inside e1 ∩ e2 with zero text collision
    ax.scatter([2.24], [2.32], s=58, marker="D", color=C_BLUE, edgecolor="white", lw=0.8, zorder=6)
    ax.text(2.38, 2.40, r"$z_1$", ha="left", va="bottom", fontsize=10.2, color=C_BLUE, fontweight="semibold", zorder=7)

    ax.scatter([2.12], [1.90], s=95, marker="*", color=C_RED, edgecolor="white", lw=0.6, zorder=7)
    ax.text(1.94, 1.88, r"$z_2$", ha="right", va="center", fontsize=10.2, color=C_RED, fontweight="semibold", zorder=7)
    ax.annotate(
        "重叠区双观测 $z_1, z_2$",
        xy=(2.14, 1.86),
        xytext=(1.78, 0.92),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        ha="center",
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2),
        zorder=7,
    )

    ax.scatter([3.42], [2.95], s=55, marker="X", color=C_MUTED, zorder=6)
    ax.text(3.40, 2.70, "门外杂波\n(拒收)", ha="center", va="top", fontsize=9.5, color=C_MUTED)

    ax.text(1.88, 3.00, r"马氏门 $d_1^2<\gamma$", fontsize=9.5, color=C_BLUE, ha="center")
    ax.text(3.38, 1.32, r"马氏门 $d_2^2<\gamma$", fontsize=9.5, color=C_ORANGE, ha="center")

    ax.set_xlim(0.25, 3.98)
    ax.set_ylim(0.66, 3.70)
    ax.set_xlabel("横向坐标 $x$ (m)")
    ax.set_ylabel("纵向坐标 $y$ (m)")
    ax.grid(True)
    ax.legend(loc="upper left", frameon=True, fontsize=9.5, borderpad=0.30)

    # --- Panel (b): Hard Hungarian (0/1) vs Soft JPDA (0.72/0.28) ---
    ax = axes[1]
    ax.set_title("(b) 关联权重矩阵：硬指派 vs 软权重", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(0.0, 8.3)
    ax.axis("off")

    def _draw_mat_block(y_top: float, title: str, vals: list[list[str]], colors: list[list[tuple[str, str]]], note: str, accent: str) -> None:
        _card(ax, 5.10, y_top - 1.88, 9.75, 3.60, "", fc="white", ec=accent, lw=1.35, radius=0.14, zorder=1)
        ax.text(5.10, y_top - 0.36, title, ha="center", va="center", fontsize=10.0, color=accent, fontweight="semibold", zorder=3)
        col_x = [4.75, 7.80]
        row_y = [y_top - 1.48, y_top - 2.38]
        ax.text(col_x[0], y_top - 0.88, r"观测 $z_1$", ha="center", va="center", fontsize=9.5, color=C_MAIN, fontweight="semibold")
        ax.text(col_x[1], y_top - 0.88, r"观测 $z_2$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
        ax.text(1.75, row_y[0], "轨迹 1", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")
        ax.text(1.75, row_y[1], "轨迹 2", ha="center", va="center", fontsize=9.6, color=C_ORANGE, fontweight="semibold")
        for r in range(2):
            for c in range(2):
                fc_c, tc_c = colors[r][c]
                _card(ax, col_x[c], row_y[r], 2.40, 0.68, vals[r][c], fc=fc_c, ec=C_BORDER, tc=tc_c, fontsize=10.2, fontweight="semibold", lw=1.0, radius=0.08, zorder=3)
        ax.text(5.10, y_top - 3.20, note, ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=3)

    _draw_mat_block(
        8.05,
        "匈牙利硬指派（0 / 1 互斥）",
        [["1", "0"], ["0", "1"]],
        [[(TINT_GREEN, C_GREEN), (TINT_GRAY, C_MUTED)], [(TINT_GRAY, C_MUTED), (TINT_GREEN, C_GREEN)]],
        "每测仅归单一轨迹，重叠歧义时易切换跳变",
        C_BLUE,
    )
    _draw_mat_block(
        4.00,
        "JPDA 边缘软权重（联合后验概率）",
        [["0.72", "0.28"], ["0.28", "0.72"]],
        [[(TINT_BLUE, C_BLUE), (TINT_ORANGE, C_ORANGE)], [(TINT_ORANGE, C_ORANGE), (TINT_BLUE, C_BLUE)]],
        "按可行联合事件加权更新，平滑跨过交叉区",
        C_GREEN,
    )

    fig.subplots_adjust(left=0.07, right=0.99, top=0.85, bottom=0.14, wspace=0.12)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig106: Real-Time Lock-Free Audio Pipeline & DMA Ping-Pong (Ch 10 §10.1.2)
# ---------------------------------------------------------------------------


def fig106_realtime_lockfree_dma() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.4, 4.30))
    plot_style.set_clean_suptitle(
        fig,
        "实时音频无锁管线与 DMA 乒乓双缓冲架构",
        y=0.975,
    )
    ax.set_xlim(0.0, 16.2)
    ax.set_ylim(0.0, 7.9)
    ax.axis("off")

    # Three execution-domain background regions
    _card(ax, 3.08, 4.40, 5.82, 5.72, "", fc=TINT_ORANGE, ec=C_ORANGE, lw=1.15, ls="--", radius=0.16, alpha=0.65, zorder=0)
    ax.text(3.08, 6.94, "硬件 DMA 与高优先级中断域", ha="center", va="center", fontsize=9.8, color=C_ORANGE, fontweight="semibold")

    _card(ax, 8.22, 4.40, 3.92, 5.72, "", fc=TINT_BLUE, ec=C_BLUE, lw=1.15, ls="--", radius=0.16, alpha=0.65, zorder=0)
    ax.text(8.22, 6.94, "无锁跨线程边界", ha="center", va="center", fontsize=9.8, color=C_BLUE, fontweight="semibold")

    _card(ax, 13.24, 4.40, 5.56, 5.72, "", fc=TINT_GREEN, ec=C_GREEN, lw=1.15, ls="--", radius=0.16, alpha=0.65, zorder=0)
    ax.text(13.24, 6.94, "用户态实时处理与异步观测", ha="center", va="center", fontsize=9.8, color=C_GREEN, fontweight="semibold")

    # Hardware / DMA ping-pong
    _card(ax, 1.38, 5.02, 1.98, 1.60, "多麦 ADC\nTDM 总线", fc="white", ec=C_MAIN, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.25, radius=0.10, zorder=3)

    _card(ax, 4.38, 5.48, 2.58, 0.80, "Ping 缓冲（写入中）", fc="white", ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=3)
    _card(ax, 4.38, 4.50, 2.58, 0.80, "Pong 缓冲（已就绪）", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=3)
    ax.plot([3.06, 5.66], [3.88, 3.88], color=C_RED, lw=1.15, ls=":", zorder=3)
    ax.text(3.78, 3.56, "Cache 一致性边界", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    _card(ax, 3.16, 2.40, 5.10, 1.24, "高优先级 ISR 音频回调\n零互斥锁 · 零 malloc · 仅搬运指针", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.11, zorder=3)

    _arrow(ax, (2.40, 5.24), (3.06, 5.44), color=C_MAIN, lw=1.4, ms=10.5)
    _arrow(ax, (5.26, 4.08), (5.26, 3.04), color=C_GREEN, lw=1.45, ms=10.5)

    # SPSC lock-free ring buffer
    _card(ax, 8.22, 5.00, 3.35, 1.70, "", fc="white", ec=C_BLUE, lw=1.35, radius=0.12, zorder=3)
    ax.text(8.22, 5.54, "SPSC 无锁环形队列", ha="center", va="center", fontsize=9.7, color=C_BLUE, fontweight="semibold", zorder=4)
    for k in range(5):
        cell_fc = TINT_BLUE if k in (1, 2, 3) else TINT_GRAY
        ax.add_patch(Rectangle((6.84 + k * 0.56, 4.42), 0.49, 0.58, facecolor=cell_fc, edgecolor=C_BLUE, lw=0.9, zorder=4))
    ax.text(7.08, 3.74, "读指针 R", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(9.26, 3.74, "写指针 W", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    _arrow(ax, (7.08, 3.98), (7.60, 4.38), color=C_GREEN, lw=1.15, ms=8.5)
    _arrow(ax, (9.26, 3.98), (8.76, 4.38), color=C_RED, lw=1.15, ms=8.5)
    ax.text(8.22, 2.66, "原子读写索引\n单写者 / 单读者", ha="center", va="center", fontsize=9.5, color=C_BLUE)

    _arrow(ax, (5.74, 2.78), (6.54, 4.60), color=C_RED, lw=1.55, rad=0.14, ms=11.0)

    # DSP worker thread + output + async telemetry
    _card(ax, 12.34, 5.00, 3.30, 1.76, "DSP 实时工作线程\nAEC → WPE → 波束\n固定内存 · < $T_{\\mathrm{hop}}$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.4, radius=0.12, zorder=3)
    _card(ax, 15.22, 5.00, 1.22, 1.18, "DAC /\nASR", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.10, zorder=3)
    _card(ax, 13.24, 2.40, 4.65, 1.18, "异步遥测 / 日志线程\n非阻塞丢弃 · 不反压实时核", fc="white", ec=C_MUTED, tc=C_MUTED, fontsize=9.5, ls="--", lw=1.15, radius=0.10, zorder=3)

    _arrow(ax, (9.92, 5.00), (10.66, 5.00), color=C_BLUE, lw=1.55, ms=11.0)
    _arrow(ax, (14.02, 5.00), (14.58, 5.00), color=C_GREEN, lw=1.55, ms=10.5)
    _arrow(ax, (12.34, 4.09), (12.34, 3.02), color=C_MUTED, lw=1.3, ls="--", ms=10.0)

    _card(ax, 8.10, 0.78, 15.65, 0.82, "硬实时主链（实线）：有界微秒/毫秒确定性执行     ｜     观测旁路（虚线）：低优先级异步记录", fc="white", ec=C_BORDER, tc=C_MAIN, fontsize=9.6, lw=1.0, radius=0.10)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.905, bottom=0.025)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig107: Hardware Clock Sync Topology & Fixed-Point Q-Format Range (Ch 10 §10.2/10.4)
# ---------------------------------------------------------------------------


def fig107_clock_sync_fixedpoint() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.30), gridspec_kw={"width_ratios": [1.10, 1.00]})
    plot_style.set_clean_suptitle(
        fig,
        "多麦硬件时钟同步拓扑与定点 Q 格式动态范围",
        y=0.98,
    )

    # --- Panel (a): Shared MCLK/TDM vs Async USB/BT ---
    ax = axes[0]
    ax.set_title("(a) 硬件同步时钟 vs 异步独立晶振", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.8)
    ax.set_ylim(0.0, 8.3)
    ax.axis("off")

    _card(ax, 5.40, 6.18, 10.40, 3.72, "", fc=TINT_GREEN, ec=C_GREEN, lw=1.35, radius=0.14, zorder=1)
    ax.text(5.40, 7.64, "同步拓扑：共享主时钟（I2S / TDM）", ha="center", va="center", fontsize=9.9, color=C_GREEN, fontweight="semibold")
    _card(ax, 2.02, 5.80, 3.10, 1.20, "单一主晶振\nMCLK / BCLK", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)
    for k, y_m in enumerate((6.62, 5.80, 4.98)):
        lbl = f"麦 {k+1}" if k < 2 else "麦 M"
        _card(ax, 5.42, y_m, 1.56, 0.56, lbl, fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07)
        _arrow(ax, (3.60, 5.80), (4.62, y_m), color=C_GREEN, lw=1.25, ms=9.5)
        _arrow(ax, (6.22, y_m), (7.22, 5.80), color=C_BLUE, lw=1.2, ms=9.0)
    _card(ax, 8.80, 5.80, 3.08, 1.44, "同步采样帧\n零频偏 $\\varepsilon = 0$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)

    _card(ax, 5.40, 2.08, 10.40, 3.72, "", fc=TINT_RED, ec=C_RED, lw=1.35, radius=0.14, zorder=1)
    ax.text(5.40, 3.54, "异步拓扑：独立晶振（USB / 蓝牙 / 多设备）", ha="center", va="center", fontsize=9.9, color=C_RED, fontweight="semibold")
    _card(ax, 2.20, 2.56, 3.48, 0.74, "晶振 A ($f_s$)", fc="white", ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08)
    _card(ax, 2.20, 1.30, 3.48, 0.74, "晶振 B ($f_s(1+\\varepsilon)$)", fc="white", ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08)
    _card(ax, 5.50, 2.56, 1.56, 0.70, "设备 A", fc="white", ec=C_ORANGE, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.08)
    _card(ax, 5.50, 1.30, 1.56, 0.70, "设备 B", fc="white", ec=C_RED, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.08)
    _arrow(ax, (3.96, 2.56), (4.70, 2.56), color=C_ORANGE, lw=1.25, ms=9.5)
    _arrow(ax, (3.96, 1.30), (4.70, 1.30), color=C_RED, lw=1.25, ms=9.5)
    _arrow(ax, (6.30, 2.56), (7.22, 2.08), color=C_ORANGE, lw=1.25, ms=9.5)
    _arrow(ax, (6.30, 1.30), (7.22, 1.78), color=C_RED, lw=1.25, ms=9.5)
    _card(ax, 8.80, 1.93, 3.08, 1.56, "采样率频偏 $\\varepsilon$\n滑帧与相位漂移\n需 ASRC 补偿", fc="white", ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)

    # --- Panel (b): Fixed-point & FP32 dynamic-range ladder ---
    ax = axes[1]
    ax.set_title("(b) 定点 Q 格式与浮点动态范围", fontsize=FS_TITLE, pad=6)

    labels = ["声学场景\n(典型范围)", "Q1.15\n(16 位定点)", "Q1.31\n(32 位定点)", "FP32 尾数\n(32 位浮点)"]
    y_pos = np.arange(len(labels))
    vals = [100.0, 90.3, 186.6, 144.5]
    bar_cols = ["#9AA3AD", C_ORANGE, C_BLUE, C_GREEN]

    ax.barh(y_pos, vals, height=0.52, color=bar_cols, edgecolor="white", lw=1.0, zorder=3)
    ax.text(104.5, 0.0, "~100 dB", va="center", ha="left", fontsize=9.6, color=C_MUTED, fontweight="semibold")
    ax.text(94.8, 1.0, "90.3 dB\n（易溢出/平方下溢）", va="center", ha="left", fontsize=9.5, color=C_ORANGE, fontweight="semibold", linespacing=1.18)
    ax.text(191.0, 2.0, "186.6 dB", va="center", ha="left", fontsize=9.6, color=C_BLUE, fontweight="semibold")
    ax.text(149.0, 3.0, "144.5 dB\n（指数范围 >1500 dB）", va="center", ha="left", fontsize=9.5, color=C_GREEN, fontweight="semibold", linespacing=1.18)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=9.6)
    ax.set_xlim(0.0, 310.0)
    ax.set_xticks([0, 50, 100, 150, 200, 250])
    ax.set_ylim(-0.55, 3.65)
    ax.set_xlabel("满幅 / 最小步阶动态范围 (dB)")
    ax.grid(True, axis="x")

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.14, wspace=0.30)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig108: True Branching Frontend Architecture Decision Tree (Ch 11 §11.2–11.4)
# ---------------------------------------------------------------------------


def fig108_architecture_decision_tree() -> plt.Figure:
    """True engineering decision tree with diamond gates, Y/N branches, and 6 device array schematics."""
    fig, ax = plt.subplots(figsize=(9.5, 6.45))
    plot_style.set_clean_suptitle(
        fig,
        "麦克风阵列前端架构选型决策树与六类硬件几何",
        y=0.978,
    )
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 10.8)
    ax.axis("off")

    # Helper for Y/N branch pills
    def _yn_pill(x: float, y: float, text: str, yes: bool) -> None:
        ec = C_GREEN if yes else C_RED
        fc = TINT_GREEN if yes else TINT_RED
        _card(ax, x, y, 0.88, 0.36, text, fc=fc, ec=ec, tc=ec, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=6)

    # Helper for orthogonal routed arrow (start -> mid -> end)
    def _ortho_branch(pts: list[tuple[float, float]], color: str, lw: float = 1.45) -> None:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        if len(pts) >= 3:
            ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", zorder=3)
        _arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ms=10.0, zorder=3)

    # Root entry capsule
    _card(
        ax, 8.0, 10.30, 8.80, 0.64,
        "明确输出任务 · 覆盖范围 · 算力与延迟预算",
        fc=C_CHARCOAL, ec=C_CHARCOAL, tc="white", fontsize=9.8, fontweight="semibold", radius=0.14, zorder=4,
    )
    _arrow(ax, (8.0, 9.96), (8.0, 9.56), color=C_CHARCOAL, lw=1.45, ms=10.0, zorder=4)

    # === Level 1 Diamond D1: Full-duplex playback (AEC)? ===
    _diamond(ax, 8.00, 8.80, 3.60, 1.48, "需要全双工\n外放（AEC）？", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.6)

    # D1 -> D2a (4.70, 6.72) and D2b (11.30, 6.72)
    _ortho_branch([(6.20, 8.80), (4.70, 8.80), (4.70, 7.46)], C_GREEN)
    _yn_pill(5.48, 8.80, "是 (Y)", True)
    _card(ax, 4.70, 8.06, 2.52, 0.44, "+ 同步参考 AEC", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.08, zorder=5)

    _ortho_branch([(9.80, 8.80), (11.30, 8.80), (11.30, 7.46)], C_RED)
    _yn_pill(10.52, 8.80, "否 (N)", False)
    _card(ax, 11.30, 8.06, 2.52, 0.44, "免 AEC 省算力", fc=TINT_GRAY, ec=C_MUTED, tc=C_MUTED, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)

    # Level 2 Diamonds
    _diamond(ax, 4.70, 6.72, 3.30, 1.46, "房间混响强\n（需 WPE）？", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.6)
    _diamond(ax, 11.30, 6.72, 3.40, 1.46, "极低功耗 /\n亚毫秒预算？", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.6)

    # D2a -> Left YES -> D3a (2.72, 4.62); Right NO -> Leaf 3 (6.68)
    _ortho_branch([(3.05, 6.72), (2.72, 6.72), (2.72, 5.34)], C_GREEN)
    _yn_pill(2.72, 6.38, "是 (Y)", True)
    _card(ax, 2.72, 5.82, 1.62, 0.42, "+ WPE", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.08, zorder=5)

    _ortho_branch([(6.35, 6.72), (6.68, 6.72), (6.68, 3.16)], C_RED)
    _yn_pill(6.68, 6.18, "否 (N)", False)
    _card(ax, 6.68, 4.86, 2.18, 0.56, "低延迟多音区\n(免 WPE 拖尾)", fc=TINT_GRAY, ec=C_MUTED, tc=C_MUTED, fontsize=9.5, lw=0.95, radius=0.08, zorder=5)

    # D2b -> Left YES -> Leaf 4 (9.32); Right NO -> D3b (13.28, 4.62)
    _ortho_branch([(9.60, 6.72), (9.32, 6.72), (9.32, 3.16)], C_GREEN)
    _yn_pill(9.32, 6.18, "是 (Y)", True)
    _card(ax, 9.32, 4.86, 2.18, 0.56, "端侧极简预算\n(近讲/微孔径)", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, lw=0.95, radius=0.08, zorder=5)

    _ortho_branch([(13.00, 6.72), (13.28, 6.72), (13.28, 5.34)], C_RED)
    _yn_pill(13.28, 6.38, "否 (N)", False)
    _card(ax, 13.28, 5.82, 2.02, 0.42, "充裕算力/多源", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)

    # Level 3 Diamonds: D3a (2.72, 4.62) & D3b (13.28, 4.62)
    _diamond(ax, 2.72, 4.62, 3.20, 1.40, "说话人重叠\n或移动？", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5)
    _diamond(ax, 13.28, 4.62, 3.20, 1.40, "跨节点协同 /\n多人重叠？", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5)

    # D3a -> Leaf 1 (1.40, NO) & Leaf 2 (4.04, YES)
    _ortho_branch([(1.92, 4.27), (1.40, 4.27), (1.40, 3.16)], C_RED)
    _yn_pill(1.40, 3.74, "否 (N)", False)
    _ortho_branch([(3.52, 4.27), (4.04, 4.27), (4.04, 3.16)], C_GREEN)
    _yn_pill(4.04, 3.74, "是 (Y)", True)

    # D3b -> Leaf 5 (11.96, NO) & Leaf 6 (14.60, YES)
    _ortho_branch([(12.48, 4.27), (11.96, 4.27), (11.96, 3.16)], C_RED)
    _yn_pill(11.96, 3.74, "否 (N)", False)
    _ortho_branch([(14.08, 4.27), (14.60, 4.27), (14.60, 3.16)], C_GREEN)
    _yn_pill(14.60, 3.74, "是 (Y)", True)

    # === 6 Terminal Leaf Nodes with Compact Array Geometry Mini-Schematics ===
    leaf_y = 1.88
    leaf_w = 2.46
    leaf_h = 2.50

    def _draw_leaf(
        cx: float,
        title: str,
        chain: str,
        ec: str,
        fc: str,
        geom_fn: Callable[[float, float], None],
    ) -> None:
        _card(ax, cx, leaf_y, leaf_w, leaf_h, "", fc="white", ec=ec, lw=1.45, radius=0.12, zorder=3)
        # Header badge
        _card(
            ax, cx, leaf_y + 0.96, leaf_w - 0.14, 0.44, title,
            fc=ec, ec=ec, tc="white", fontsize=9.5, fontweight="semibold", radius=0.08, zorder=4,
        )
        # Geometry schematic window (middle)
        _card(
            ax, cx, leaf_y + 0.08, leaf_w - 0.22, 1.08, "",
            fc=fc, ec="none", radius=0.08, zorder=3,
        )
        geom_fn(cx, leaf_y + 0.08)
        # Recommended chain text (bottom)
        ax.text(
            cx, leaf_y - 0.84, chain,
            ha="center", va="center", fontsize=9.5, color=C_MAIN,
            fontweight="semibold", linespacing=1.18, zorder=5,
        )

    # 1. Smart Speaker Circular Array (6+1 ring)
    def _geom_speaker(cx: float, cy: float) -> None:
        ax.add_patch(Circle((cx, cy), 0.36, facecolor="white", edgecolor=C_BLUE, lw=1.15, zorder=4))
        ang = np.linspace(0, 2 * np.pi, 6, endpoint=False)
        ax.scatter(cx + 0.27 * np.cos(ang), cy + 0.27 * np.sin(ang), s=20, color=C_BLUE, zorder=5)
        ax.scatter([cx], [cy], s=18, color=C_RED, zorder=5)
        ax.add_patch(Arc((cx, cy), 0.94, 0.94, theta1=20, theta2=160, edgecolor=C_BLUE, lw=0.9, ls="--", zorder=4))

    # 2. Conference Bar Wide ULA + Camera
    def _geom_confbar(cx: float, cy: float) -> None:
        _card(ax, cx, cy, 1.88, 0.38, "", fc="white", ec=C_GREEN, lw=1.2, radius=0.09, zorder=4)
        xs_m = np.linspace(cx - 0.72, cx + 0.72, 6)
        ax.scatter(xs_m, np.full_like(xs_m, cy), s=22, color=C_GREEN, zorder=5)
        ax.add_patch(Circle((cx, cy + 0.26), 0.11, facecolor=C_CHARCOAL, edgecolor="white", lw=0.7, zorder=6))
        ax.plot([cx - 0.72, cx + 0.72], [cy - 0.30, cy - 0.30], color=C_GREEN, lw=0.9, ls=":", zorder=4)

    # 3. Automotive Cabin 4-Zone Distributed Mics
    def _geom_car(cx: float, cy: float) -> None:
        _card(ax, cx, cy, 1.56, 0.80, "", fc="white", ec=C_BLUE, lw=1.15, radius=0.22, zorder=4)
        # 4 cabin seat rectangles + 4 zone mic dots
        for sx in (-0.36, 0.36):
            for sy in (-0.18, 0.18):
                ax.add_patch(Rectangle((cx + sx - 0.16, cy + sy - 0.10), 0.32, 0.20, facecolor=TINT_BLUE, edgecolor=C_BORDER, lw=0.7, zorder=4))
                ax.scatter([cx + sx + 0.18 * np.sign(sx)], [cy + sy], s=22, color=C_RED, zorder=6)

    # 4. Earbuds / Smart Glasses Micro-Array + Bone VPU
    def _geom_wearable(cx: float, cy: float) -> None:
        # Glasses rim silhouette + 4 frame mics + bone sensor diamond
        ax.add_patch(Ellipse((cx - 0.42, cy + 0.04), 0.56, 0.36, facecolor="white", edgecolor=C_ORANGE, lw=1.2, zorder=4))
        ax.add_patch(Ellipse((cx + 0.42, cy + 0.04), 0.56, 0.36, facecolor="white", edgecolor=C_ORANGE, lw=1.2, zorder=4))
        ax.plot([cx - 0.14, cx + 0.14], [cy + 0.06, cy + 0.06], color=C_ORANGE, lw=1.4, zorder=4)
        ax.scatter([cx - 0.68, cx - 0.22, cx + 0.22, cx + 0.68], [cy + 0.14, cy + 0.20, cy + 0.20, cy + 0.14], s=18, color=C_BLUE, zorder=5)
        ax.scatter([cx + 0.72], [cy - 0.20], s=26, marker="D", color=C_PURPLE, zorder=6)

    # 5. Acoustic Camera / Robot Spiral Array
    def _geom_spiral(cx: float, cy: float) -> None:
        ax.add_patch(Circle((cx, cy), 0.40, facecolor="white", edgecolor=C_PURPLE, lw=1.1, zorder=4))
        golden = np.pi * (3.0 - np.sqrt(5.0))
        for k in range(11):
            r = 0.32 * np.sqrt((k + 0.5) / 11.0)
            th = k * golden
            ax.scatter([cx + r * np.cos(th)], [cy + r * np.sin(th)], s=14, color=C_PURPLE, zorder=5)

    # 6. Distributed Wireless Acoustic Sensor Network (WASN)
    def _geom_wasn(cx: float, cy: float) -> None:
        pts_n = [(cx, cy + 0.28), (cx - 0.56, cy - 0.22), (cx + 0.56, cy - 0.22)]
        for i in range(3):
            p1, p2 = pts_n[i], pts_n[(i + 1) % 3]
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_GREEN, lw=1.15, ls="--", zorder=4)
        for nx, ny in pts_n:
            ax.add_patch(Circle((nx, ny), 0.16, facecolor="white", edgecolor=C_GREEN, lw=1.15, zorder=5))
            ax.scatter([nx - 0.05, nx + 0.05], [ny, ny], s=10, color=C_BLUE, zorder=6)

    leaves = [
        (1.40, "智能音箱", "AEC+WPE\nDOA+MVDR", C_BLUE, TINT_BLUE, _geom_speaker),
        (4.04, "会议条形机", "AEC+WPE\nCSS+追踪", C_GREEN, TINT_GREEN, _geom_confbar),
        (6.68, "车载多音区", "多路 AEC\n分区 LCMV", C_BLUE, TINT_BLUE, _geom_car),
        (9.32, "耳机 / 眼镜", "近讲微阵\n骨导+轻量NS", C_ORANGE, TINT_ORANGE, _geom_wearable),
        (11.96, "声学相机/定位", "螺旋/面阵\nCSM/追踪", C_PURPLE, TINT_PURPLE, _geom_spiral),
        (14.60, "分布式会议网", "WASN 协同\nDANSE/GSS", C_GREEN, TINT_GREEN, _geom_wasn),
    ]
    for cx, title, chain, ec, fc, gfn in leaves:
        _draw_leaf(cx, title, chain, ec, fc, gfn)

    # Bottom concise engineering note
    _card(
        ax, 8.00, 0.28, 15.66, 0.44,
        "注：各模块均须从最小直通基线起步并做同输入对照；强混响或强噪声下可跨分支叠加 WPE / RES",
        fc="white", ec=C_BORDER, tc=C_MUTED, fontsize=9.5, lw=0.95, radius=0.08, zorder=3,
    )

    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.015)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig109: Acoustic Camera Scan-Plane Geometry & Deconvolution Pipeline (Ch 12 §12.1–12.2)
# ---------------------------------------------------------------------------


def fig109_acoustic_camera_pipeline() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.30), gridspec_kw={"width_ratios": [1.02, 1.12]})
    plot_style.set_clean_suptitle(
        fig,
        "声学相机扫描面几何与反卷积成像链路",
        y=0.98,
    )

    # --- Panel (a): 3D Spiral array (LEFT) + focal scan plane at z0 (RIGHT) ---
    ax = axes[0]
    ax.set_title("(a) 螺旋传声器阵与焦平面扫描几何", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(-1.75, 1.85)
    ax.set_ylim(-1.32, 1.52)
    ax.axis("off")

    proj = _ortho_projector((0.46, 0.80, 0.38))

    x_arr, x_foc = 0.95, -0.95
    ang = np.linspace(0, 2 * np.pi, 100)
    disk_pts = np.array([proj((x_arr, 0.62 * np.cos(a), 0.62 * np.sin(a))) for a in ang])
    ax.add_patch(Polygon(disk_pts, closed=True, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.3, zorder=2))

    golden = np.pi * (3.0 - np.sqrt(5.0))
    for k in range(15):
        r = 0.52 * np.sqrt((k + 0.5) / 15.0)
        th = k * golden
        px, py = proj((x_arr, r * np.cos(th), r * np.sin(th)))
        ax.scatter([px], [py], s=22, color=C_BLUE, edgecolor="white", lw=0.45, zorder=4)

    g_vals = np.linspace(-0.72, 0.72, 5)
    corners = [proj((x_foc, y, z)) for y, z in ((-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72))]
    ax.add_patch(Polygon(corners, closed=True, facecolor=TINT_ORANGE, edgecolor=C_ORANGE, lw=1.35, alpha=0.55, zorder=2))
    for gv in g_vals:
        p1, p2 = proj((x_foc, gv, -0.72)), proj((x_foc, gv, 0.72))
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#C9A87C", lw=0.8, zorder=3)
        p3, p4 = proj((x_foc, -0.72, gv)), proj((x_foc, 0.72, gv))
        ax.plot([p3[0], p4[0]], [p3[1], p4[1]], color="#C9A87C", lw=0.8, zorder=3)

    hs1 = proj((x_foc, -0.32, 0.28))
    hs2 = proj((x_foc, 0.34, -0.26))
    for hs, r_glow in ((hs1, 0.14), (hs2, 0.11)):
        ax.add_patch(Circle(hs, r_glow, facecolor=C_RED, edgecolor="none", alpha=0.25, zorder=4))
        ax.scatter([hs[0]], [hs[1]], s=46, color=C_RED, edgecolor="white", lw=0.7, zorder=5)

    c_arr = proj((x_arr, 0.0, 0.0))
    c_foc = proj((x_foc, 0.0, 0.0))
    for k_ray in (0, 6, 13):
        r = 0.52 * np.sqrt((k_ray + 0.5) / 15.0)
        th = k_ray * golden
        mp = proj((x_arr, r * np.cos(th), r * np.sin(th)))
        ax.plot([mp[0], hs1[0]], [mp[1], hs1[1]], color=C_BLUE, lw=0.85, ls="--", alpha=0.65, zorder=3)

    p_z1 = proj((x_arr, 0.0, -0.92))
    p_z2 = proj((x_foc, 0.0, -0.92))
    _arrow(ax, p_z1, p_z2, color=C_MAIN, lw=1.35, style="<->", ms=10.0, zorder=5)
    ax.text(0.5 * (p_z1[0] + p_z2[0]), 0.5 * (p_z1[1] + p_z2[1]) - 0.19, "工作距离 $z_0$", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    ax.text(c_arr[0], 1.16, "螺旋传声器阵\n($z = 0$)", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")
    ax.text(c_foc[0] + 0.06, 1.24, "焦平面扫描网格\n($z = z_0$)", ha="center", va="center", fontsize=9.6, color=C_ORANGE, fontweight="semibold")
    ax.annotate("聚焦格点 $\\vec{r}_j$", xy=hs1, xytext=(0.05, 0.62), fontsize=9.5, color=C_RED, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.05))

    # --- Panel (b): CSM -> Dirty Map -> Deconvolved Clean Map ---
    ax = axes[1]
    ax.set_title("(b) 频域互谱矩阵与反卷积成像链路", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 12.0)
    ax.set_ylim(0.0, 8.6)
    ax.axis("off")

    _card(ax, 2.58, 7.36, 4.90, 1.50, "① 互谱矩阵（CSM）\n$\\mathbf{C}=\\mathbb{E}[\\vec{x}\\vec{x}^H]$（可选 DR）", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.5, lw=1.35, radius=0.12)
    _card(ax, 9.42, 7.36, 4.90, 1.50, "② 脏图（DAS 扫描）\n$\\vec{b}=\\mathbf{P}\\vec{q}$（主瓣宽 · 含旁瓣）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.5, lw=1.35, radius=0.12)
    _card(ax, 2.58, 4.02, 4.90, 1.42, "阵列几何与导向矢量\n计算点扩散矩阵 $\\mathbf{P}$", fc="white", ec=C_MUTED, tc=C_MAIN, fontsize=9.5, lw=1.15, ls="--", radius=0.12)
    _card(ax, 9.42, 4.02, 4.90, 1.60, "③ 反卷积求解器\nDAMAS（非负反演）\n或 CLEAN-SC（相干剥离）", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_MAIN, fontsize=9.5, lw=1.35, radius=0.12)
    _card(ax, 6.00, 1.15, 11.40, 1.54, "④ 清晰声源功率图 $\\vec{q}$（去旁瓣 · 分辨近距与弱声源）\n注：输出为空间能量分布图，而非时域增强语音波形", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.12)

    _arrow(ax, (5.06, 7.36), (6.94, 7.36), color=C_MAIN, lw=1.5, ms=11.0)
    _arrow(ax, (9.80, 6.58), (9.80, 4.84), color=C_ORANGE, lw=1.5, ms=11.0)
    _arrow(ax, (3.68, 6.58), (7.86, 4.84), color=C_BLUE, lw=1.55, ms=11.0)
    ax.text(
        5.56,
        5.76,
        "相干剥离 (CLEAN-SC)",
        ha="center",
        va="center",
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor=PAPER_BG, edgecolor="none", alpha=0.96),
        zorder=6,
    )
    _arrow(ax, (5.06, 3.84), (6.94, 3.84), color=C_MUTED, lw=1.4, ls="--", ms=10.5)
    ax.text(6.00, 4.08, "理论 PSF\n(DAMAS)", ha="center", va="bottom", fontsize=9.5, color=C_MUTED, fontweight="semibold", linespacing=1.12, zorder=6)
    _arrow(ax, (9.42, 3.20), (7.60, 1.94), color=C_PURPLE, lw=1.55, ms=11.5)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.05)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig110: Scan-Domain NNLS vs Full-CSM Coherent Stripping (Ch 12 §12.5–12.6)
# ---------------------------------------------------------------------------


def fig110_damas_vs_cleansc() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 4.15), gridspec_kw={"width_ratios": [1.0, 1.0]})
    plot_style.set_clean_suptitle(
        fig,
        "扫描域 NNLS 与 CLEAN-SC 的对照",
        y=0.98,
    )

    m_x = np.linspace(-0.22, 0.22, 12)
    z0 = 1.20
    k_wave = 2.0 * np.pi * 4000.0 / 343.0
    x_grid = np.linspace(-0.85, 0.85, 69)
    n_g = x_grid.size

    dist = np.sqrt((x_grid[None, :] - m_x[:, None]) ** 2 + z0**2)
    g_mat = np.exp(-1j * k_wave * dist) / np.sqrt(m_x.size)
    psf = np.abs(g_mat.conj().T @ g_mat) ** 2

    idx1 = int(np.argmin(np.abs(x_grid - (-0.25))))
    idx2 = int(np.argmin(np.abs(x_grid - 0.25)))
    q_true = np.zeros(n_g)
    q_true[idx1] = 1.0
    q_true[idx2] = 0.08

    csm = q_true[idx1] * np.outer(g_mat[:, idx1], g_mat[:, idx1].conj()) + q_true[idx2] * np.outer(g_mat[:, idx2], g_mat[:, idx2].conj())
    b_dirty = np.real(np.einsum("ij,ij->j", g_mat.conj(), csm @ g_mat))

    # Lawson-Hanson NNLS
    passive = np.zeros(n_g, dtype=bool)
    q_nnls = np.zeros(n_g)
    for _ in range(3 * n_g):
        grad = psf.T @ (b_dirty - psf @ q_nnls)
        if np.all(passive) or float(np.max(np.where(~passive, grad, -np.inf))) <= 1e-10:
            break
        passive[int(np.argmax(np.where(~passive, grad, -np.inf)))] = True
        while True:
            s = np.zeros(n_g)
            s[passive] = np.linalg.lstsq(psf[:, passive], b_dirty, rcond=None)[0]
            if np.all(s[passive] > 0.0):
                q_nnls = s
                break
            neg = passive & (s <= 0.0)
            alpha = float(np.min(q_nnls[neg] / (q_nnls[neg] - s[neg])))
            q_nnls = q_nnls + alpha * (s - q_nnls)
            passive[q_nnls <= 1e-12] = False

    # CLEAN-SC 2 rounds
    c_cur = csm.copy()
    q_clean = np.zeros(n_g)
    j1 = int(np.argmax(b_dirty))
    p1_val = float(b_dirty[j1])
    h1 = (c_cur @ g_mat[:, j1]) / p1_val
    c_res1 = c_cur - p1_val * np.outer(h1, h1.conj())
    b_res1 = np.maximum(np.real(np.einsum("ij,ij->j", g_mat.conj(), c_res1 @ g_mat)), 0.0)
    q_clean[j1] += p1_val
    j2 = int(np.argmax(b_res1))
    p2_val = float(b_res1[j2])
    q_clean[j2] += p2_val

    floor_db = -24.0
    to_db = lambda arr: 10.0 * np.log10(np.maximum(arr, 10.0 ** (floor_db / 10.0)))

    ax = axes[0]
    ax.set_title("(a) 扫描域 NNLS 联合反演", fontsize=FS_TITLE, pad=6)
    ax.plot(x_grid, to_db(b_dirty), color=C_BLUE, lw=1.85, label="DAS 脏图 $\\vec{b}$", zorder=3)
    nz_d = np.where(q_nnls > 0.01)[0]
    ml, sl, _ = ax.stem(x_grid[nz_d], to_db(q_nnls[nz_d]), bottom=floor_db, linefmt="-", markerfmt="o", basefmt=" ", label="扫描域 NNLS $\\vec{q}$")
    plt.setp(sl, color=C_RED, lw=2.2, zorder=5)
    plt.setp(ml, color=C_RED, ms=5.2, zorder=6)

    ax.annotate("强源 (0 dB)", xy=(-0.25, 0.2), xytext=(-0.80, 4.4), fontsize=9.5, color=C_RED, fontweight="semibold", ha="left", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.05))
    weak_neighbors = np.arange(idx2 - 1, idx2 + 2)
    weak_dirty_peak = weak_neighbors[np.argmax(b_dirty[weak_neighbors])]
    ax.annotate(
        "弱源真值 -11 dB\n脏图峰右移一格",
        xy=(x_grid[weak_dirty_peak], to_db(b_dirty[weak_dirty_peak])),
        xytext=(0.37, -4.5),
        fontsize=9.8, color=C_BLUE, fontweight="semibold", ha="center",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.05),
    )

    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(floor_db, 8.8)
    ax.set_xlabel("扫描位置 $x$ (m)")
    ax.set_ylabel("归一化功率 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.28)

    ax = axes[1]
    ax.set_title("(b) CLEAN-SC 相干剥离", fontsize=FS_TITLE, pad=6)
    ax.plot(x_grid, to_db(b_dirty), color="#9AA3AD", lw=1.35, ls=":", label="初始脏图", zorder=2)
    ax.plot(x_grid, to_db(b_res1), color=C_ORANGE, lw=1.9, label="第 1 轮剥离后残差", zorder=3)
    nz_c = np.where(q_clean > 0.01)[0]
    ml2, sl2, _ = ax.stem(x_grid[nz_c], to_db(q_clean[nz_c]), bottom=floor_db, linefmt="-", markerfmt="s", basefmt=" ", label="CLEAN-SC 清晰图")
    plt.setp(sl2, color=C_GREEN, lw=2.2, zorder=5)
    plt.setp(ml2, color=C_GREEN, ms=5.0, zorder=6)

    ax.annotate(
        "第 1 轮减去\n主峰相干成分",
        xy=(x_grid[j1], to_db(p1_val)), xytext=(-0.82, 2.4),
        fontsize=9.8, color=C_GREEN, fontweight="semibold", ha="left",
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.05),
    )
    ax.annotate(
        "首轮剥离后\n残差的弱源峰",
        xy=(x_grid[j2], to_db(p2_val)), xytext=(0.37, -5.2),
        fontsize=9.8, color=C_ORANGE, fontweight="semibold", ha="center",
        arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.05),
    )

    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(floor_db, 8.8)
    ax.set_xlabel("扫描位置 $x$ (m)")
    ax.set_ylabel("归一化功率 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.26)

    fig.subplots_adjust(left=0.07, right=0.98, top=0.85, bottom=0.14, wspace=0.20)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig111: WASN Centralized Upload vs DANSE Compressed Broadcast (Ch 13)
# ---------------------------------------------------------------------------


def fig111_wasn_danse_topology() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.35), gridspec_kw={"width_ratios": [1.0, 1.08]})
    plot_style.set_clean_suptitle(
        fig,
        "分布式声学网络（WASN）与 DANSE 压缩广播拓扑",
        y=0.98,
    )

    # --- Panel (a): Centralized raw upload ---
    ax = axes[0]
    ax.set_title("(a) 集中式原始回传（带宽瓶颈）", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.2)
    ax.set_ylim(0.0, 8.5)
    ax.axis("off")

    _card(ax, 5.10, 4.95, 2.70, 1.50, "融合中心\n(FC)\n全局 MWF", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.6, fontweight="semibold", lw=1.45, radius=0.14)
    nodes_a = [
        (5.10, 7.52, "节点 1 ($M_1$ 麦)"),
        (1.98, 2.75, "节点 2 ($M_2$ 麦)"),
        (8.22, 2.75, "节点 3 ($M_3$ 麦)"),
    ]
    for nx, ny, lbl in nodes_a:
        _card(ax, nx, ny, 2.95, 0.96, lbl, fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.3, radius=0.11)

    _arrow(ax, (5.10, 7.02), (5.10, 5.74), color=C_RED, lw=2.3, ms=12.0)
    _arrow(ax, (2.72, 3.25), (4.12, 4.18), color=C_RED, lw=2.3, ms=12.0)
    _arrow(ax, (7.48, 3.25), (6.08, 4.18), color=C_RED, lw=2.3, ms=12.0)

    ax.text(6.72, 6.42, "$M_1$ 路原始流", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(2.42, 4.16, "$M_2$ 路", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(7.78, 4.16, "$M_3$ 路", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    _card(ax, 5.10, 0.94, 9.70, 1.38, "", fc="white", ec=C_BORDER, lw=1.05, radius=0.10, zorder=2)
    ax.text(5.10, 1.24, "回传全部 $\\sum_u M_u$ 路原始通道", ha="center", va="center", fontsize=9.5, color=C_MAIN, zorder=4)
    ax.text(5.10, 0.56, "音频负载随原始通道总数线性增长", ha="center", va="center", fontsize=9.5, color=C_MAIN, zorder=4)

    # --- Panel (b): DANSE compressed peer-to-peer broadcast ---
    ax = axes[1]
    ax.set_title("(b) DANSE 压缩广播", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.8)
    ax.set_ylim(0.0, 8.5)
    ax.axis("off")

    nodes_b = [
        (5.40, 7.22, "节点 1（本地压缩）\n$\\vec{z}_1 = \\mathbf{F}_1^H \\vec{x}_1$"),
        (1.98, 3.02, "节点 2（本地压缩）\n$\\vec{z}_2 = \\mathbf{F}_2^H \\vec{x}_2$"),
        (8.82, 3.02, "节点 3（本地压缩）\n$\\vec{z}_3 = \\mathbf{F}_3^H \\vec{x}_3$"),
    ]
    for nx, ny, lbl in nodes_b:
        _card(ax, nx, ny, 3.55, 1.38, lbl, fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.12)

    _arrow(ax, (4.15, 6.50), (2.32, 3.74), color=C_GREEN, lw=1.7, style="<->", ms=10.5)
    _arrow(ax, (6.65, 6.50), (8.48, 3.74), color=C_GREEN, lw=1.7, style="<->", ms=10.5)
    _arrow(ax, (3.80, 3.02), (7.00, 3.02), color=C_GREEN, lw=1.7, style="<->", ms=10.5)

    _card(ax, 2.75, 5.66, 2.24, 0.56, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 8.05, 5.66, 2.24, 0.56, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 5.40, 3.02, 2.16, 0.56, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 5.40, 4.46, 3.45, 1.04, "融合本地与压缩流\n估计本节点目标", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.10, zorder=4)

    _card(
        ax, 5.40, 0.92, 10.20, 1.32,
        "每节点将 $M_u$ 路麦克风压缩为 $Q$ 路广播\n满足低维子空间与顺序更新条件时，收敛至集中式 MWF 解",
        fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.05, radius=0.10, linespacing=1.38,
    )

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.06)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig112: Distributed Three-Clock Timeline, SRO Drift & Packet-Loss Fallback
# ---------------------------------------------------------------------------


def fig112_distributed_three_clocks() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.4, 4.45))
    plot_style.set_clean_suptitle(
        fig,
        "分布式三时钟节拍、SRO 相位漂移与丢包回退时间轴",
        y=0.975,
    )
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 8.4)
    ax.axis("off")

    x0 = 3.25
    hop = 1.50
    n_frames = 8

    for k in range(n_frames + 1):
        xk = x0 + k * hop
        ax.plot([xk, xk], [1.05, 7.45], color=C_GRID, lw=0.85, ls=":", zorder=0)

    # Track 1: Local WOLA frame clock
    y1 = 6.75
    ax.text(1.52, y1, "时钟 1 · 本地\nWOLA 帧节拍", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_BLUE)
    for k in range(n_frames):
        xc = x0 + (k + 0.5) * hop
        _card(ax, xc, y1, hop - 0.10, 0.72, f"帧 $\\ell+{k}$" if k > 0 else "帧 $\\ell$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    # Track 2: Broadcast update arrival vs apply instant
    y2 = 4.78
    ax.text(1.52, y2, "时钟 2 · 广播\n更新与生效", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_ORANGE)
    ax.plot([x0, x0 + n_frames * hop], [y2, y2], color=C_BORDER, lw=1.6, zorder=1)

    t_upd = x0 + 1.38 * hop
    t_apply = x0 + 2.0 * hop
    _card(ax, t_upd, y2 + 0.66, 2.75, 0.56, "收到系数更新 $t_{\\mathrm{upd}}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07, zorder=4)
    _arrow(ax, (t_upd, y2 + 0.36), (t_upd, y2 + 0.05), color=C_ORANGE, lw=1.35, ms=9.5, zorder=5)
    ax.scatter([t_upd], [y2], s=48, color=C_ORANGE, zorder=6)

    ax.add_patch(Rectangle((t_upd, y2 - 0.14), t_apply - t_upd, 0.28, facecolor=TINT_ORANGE, edgecolor=C_ORANGE, lw=1.0, zorder=2))
    ax.add_patch(Rectangle((t_apply, y2 - 0.12), x0 + n_frames * hop - t_apply, 0.24, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=0.95, zorder=2))

    _card(ax, t_apply + 2.60, y2 - 0.70, 5.20, 0.58, "帧边界生效 $t_{\\mathrm{apply}} / \\ell_{\\mathrm{eff}}$（避免帧内突变）", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=4)
    _arrow(ax, (t_apply + 0.65, y2 - 0.39), (t_apply, y2 - 0.06), color=C_GREEN, lw=1.35, ms=9.5, zorder=5)
    ax.scatter([t_apply], [y2], s=56, marker="D", color=C_GREEN, zorder=6)

    _card(ax, x0 + 5.15 * hop, y2 + 0.66, 3.80, 0.56, "缓存最新接收权重 $\\vec{h}_u$", fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07, zorder=4)
    _arrow(ax, (x0 + 3.88 * hop, y2 + 0.42), (t_apply + 0.16, y2 + 0.08), color=C_BLUE, lw=1.3, ms=9.5, zorder=5)
    ax.plot([x0 + 5.15 * hop, x0 + 5.15 * hop], [y2 + 0.38, y2 + 0.12], color=C_BLUE, lw=1.1, ls="--", zorder=4)

    # Track 3: Async remote node SRO drift + packet-loss fallback
    y3 = 2.22
    ax.text(1.52, y3, "时钟 3 · 远端\nSRO 与丢包", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_PURPLE)

    drift_hop = hop * 1.058
    for k in range(4):
        xs = x0 + k * drift_hop
        _card(ax, xs + 0.5 * (drift_hop - 0.10), y3, drift_hop - 0.10, 0.72, f"远端 {k}", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    for k in (6, 7):
        xc = x0 + (k + 0.5) * hop
        _card(ax, xc, y3, hop - 0.10, 0.72, f"恢复 {k}", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    x_loc4 = x0 + 4.0 * hop
    x_rem4 = x0 + 4.0 * drift_hop
    _arrow(ax, (x_loc4 - 0.02, y3 + 0.56), (x_rem4 + 0.02, y3 + 0.56), color=C_PURPLE, lw=1.35, style="<->", ms=8.5, zorder=5)
    ax.text(0.5 * (x_loc4 + x_rem4), y3 + 0.88, "SRO 频偏累积 $\\Delta t = \\varepsilon t$", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold")

    x_loc6 = x0 + 6.0 * hop
    ax.text(x0 + 7.0 * hop, y3 + 0.88, "经 SRC 重对齐后恢复", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    _arrow(ax, (x0 + 6.55 * hop, y3 + 0.68), (x_loc6 + 0.05, y3 + 0.39), color=C_GREEN, lw=1.3, ms=9.0, zorder=5)

    gap_l = x_rem4 - 0.02
    gap_r = x_loc6 - 0.06
    gap_w = gap_r - gap_l
    _card(ax, gap_l + gap_w / 2.0, y3, gap_w, 0.76, "丢包缺口（远端中断）", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.35, ls="--", radius=0.08, zorder=4)
    _card(ax, gap_l + gap_w / 2.0, y3 - 0.96, 5.40, 0.58, "触发本地 MWF 回退（无阻塞平滑降级）", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=5)
    _arrow(ax, (gap_l + gap_w / 2.0, y3 - 0.40), (gap_l + gap_w / 2.0, y3 - 0.65), color=C_RED, lw=1.35, ms=9.5, zorder=5)

    _arrow(ax, (x0, 0.55), (x0 + n_frames * hop + 0.35, 0.55), color=C_MAIN, lw=1.45, ms=11.0, zorder=4)
    ax.text(x0 + n_frames * hop + 0.10, 0.25, "时间 $t$", ha="right", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.905, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig113: Wearable Own-Voice Anatomy & Head-Shadow BSM (Ch 14 §14.5/14.9)
# ---------------------------------------------------------------------------


def fig113_wearable_own_voice_anatomy() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.30), gridspec_kw={"width_ratios": [1.08, 1.00]})
    plot_style.set_clean_suptitle(
        fig,
        "可穿戴微阵列声学解剖与跨模态自语音路径",
        y=0.98,
    )

    # --- Panel (a): Side-profile glasses/TWS + occluded in-ear & bone VPU ---
    ax = axes[0]
    ax.set_title("(a) 气导外麦 vs 闭塞内麦与骨导 VPU", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.8)
    ax.set_ylim(0.0, 8.3)
    ax.axis("off")

    head_e = Ellipse((5.10, 4.95), width=4.40, height=4.40, facecolor=TINT_GRAY, edgecolor="#8A929B", lw=1.3, zorder=1)
    ax.add_patch(head_e)
    ax.plot([2.92, 2.50, 2.90], [5.25, 4.78, 4.62], color="#8A929B", lw=1.35, zorder=2)
    ax.scatter([3.04], [4.00], s=36, color=C_ORANGE, zorder=4)
    ax.text(1.62, 3.92, "口部\n发声源", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    ax.add_patch(Rectangle((2.90, 5.26), 0.70, 0.55, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.4, zorder=3))
    ax.plot([3.60, 6.10], [5.54, 5.34], color=C_BLUE, lw=2.6, zorder=3)

    ax.scatter([4.00, 5.22], [5.50, 5.40], s=55, color=C_BLUE, edgecolor="white", lw=0.8, zorder=5)
    # Shifted left to eliminate overlap with the in-ear mic label on the right
    ax.annotate(
        "外置气导麦（宽带清晰）",
        xy=(4.60, 5.48),
        xytext=(4.30, 7.72),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="center",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.15),
    )

    for wy in (6.35, 5.98):
        wx = np.linspace(0.55, 2.45, 40)
        ax.plot(wx, wy + 0.10 * np.sin(5.0 * wx), color=C_RED, lw=1.35, zorder=4)
        _arrow(ax, (2.35, wy), (2.68, wy), color=C_RED, lw=1.25, ms=8.5, zorder=4)
    ax.text(1.45, 6.98, "Corcos 风噪\n冲击外麦", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    ear_c = Ellipse((5.88, 4.60), width=0.90, height=1.20, facecolor="#EFECE6", edgecolor="#7D858E", lw=1.1, zorder=2)
    ax.add_patch(ear_c)
    ax.scatter([5.82], [4.70], s=58, marker="s", color=C_GREEN, edgecolor="white", lw=0.8, zorder=5)
    ax.scatter([5.68], [4.16], s=62, marker="D", color=C_PURPLE, edgecolor="white", lw=0.8, zorder=5)

    _arrow(ax, (3.18, 4.04), (5.56, 4.18), color=C_PURPLE, lw=1.65, ls="--", rad=-0.20, ms=10.5, zorder=4)
    ax.text(5.08, 3.38, "颅骨 / 闭塞耳道\n自语音路径", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold")

    ax.annotate(
        "耳道内麦\n(闭塞抗风)",
        xy=(5.94, 4.72),
        xytext=(9.15, 5.65),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        ha="center",
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.15),
    )
    ax.annotate(
        "骨导 VPU\n(低频极稳)",
        xy=(5.80, 4.16),
        xytext=(9.15, 3.45),
        fontsize=9.5,
        color=C_PURPLE,
        fontweight="semibold",
        ha="center",
        arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.15),
    )

    _card(
        ax, 5.40, 1.00, 10.30, 1.40,
        "跨模态互补：外麦高频清晰但易受风噪干扰；\n内麦与 VPU 对风噪免疫，但高频 (>2 kHz) 自然滚降",
        fc="white", ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.10, linespacing=1.34,
    )

    # --- Panel (b): Top-down head-shadow diffraction & bilateral BSM ---
    ax = axes[1]
    ax.set_title("(b) 头部绕射声影与双耳 BSM 空间保留", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(-2.38, 2.38)
    ax.set_ylim(-2.18, 2.08)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.add_patch(Circle((0.0, 0.14), 0.88, facecolor=TINT_GRAY, edgecolor="#7F8790", lw=1.4, zorder=2))
    ax.add_patch(Polygon([(-0.17, 1.00), (0.0, 1.22), (0.17, 1.00)], closed=True, facecolor=TINT_GRAY, edgecolor="#7F8790", lw=1.2, zorder=2))
    ax.text(0.0, 0.16, "头颅\n$a\\approx 8.5$ cm", ha="center", va="center", fontsize=9.5, color=C_MUTED, fontweight="semibold", zorder=3)

    ax.scatter([-0.92, 0.92], [0.14, 0.14], s=75, color=C_GREEN, edgecolor="white", lw=0.9, zorder=5)
    frame_ang = np.deg2rad(np.linspace(26.0, 154.0, 60))
    ax.plot(0.91 * np.cos(frame_ang), 0.14 + 0.91 * np.sin(frame_ang), color=C_BLUE, lw=1.4, alpha=0.50, zorder=4)
    ax.scatter([-0.80, -0.56, 0.56, 0.80], [0.57, 0.84, 0.84, 0.57], s=36, color=C_BLUE, edgecolor="white", lw=0.6, zorder=5)
    ax.annotate(
        "镜框微麦\n(M=4)",
        xy=(-0.81, 0.57),
        xytext=(-1.80, 0.36),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.15),
        zorder=6,
    )
    ax.text(-1.40, -0.44, "左耳 L\n(近耳)", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(1.42, -0.44, "右耳 R\n(头影区)", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    for shift in (-0.36, 0.0, 0.36):
        p_s = (-2.05 + 0.30 * shift, 1.50 - 0.50 * shift)
        p_e = (-1.18 + 0.30 * shift, 1.00 - 0.50 * shift)
        _arrow(ax, p_s, p_e, color=C_BLUE, lw=1.45, ms=9.5, zorder=4)
    ax.text(-1.55, 1.82, "入射声波", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")

    _arrow(ax, (-0.75, 1.02), (1.06, 0.38), color=C_ORANGE, lw=1.6, ls="--", rad=-0.62, ms=10.5, zorder=4)
    ax.text(1.36, 1.50, "高频头影衰减\nILD + 延时 ITD", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    _card(ax, 0.0, -1.64, 4.50, 0.72, "双耳信号匹配（BSM）\n增强同时保真左/右耳 ITD 与 ILD", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.06, linespacing=1.30)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.05)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig114: Hear-Through Dual Physical Paths & Comb Filtering (Ch 14 §14.10)
# ---------------------------------------------------------------------------


def fig114_hear_through_leakage_path() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.20), gridspec_kw={"width_ratios": [1.08, 1.02]})
    plot_style.set_clean_suptitle(
        fig,
        "通透模式（Hear-Through）物理双路径与梳状滤波成因",
        y=0.98,
    )

    # --- Panel (a): Ear-canal cutaway showing passive leakage + delayed active DSP ---
    ax = axes[0]
    ax.set_title("(a) 耳道双路径物理叠加模型", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 11.2)
    ax.set_ylim(0.0, 8.1)
    ax.axis("off")

    ax.plot([2.55, 9.55], [6.68, 6.68], color="#8E969F", lw=2.2, zorder=1)
    ax.plot([2.55, 9.55], [2.15, 2.15], color="#8E969F", lw=2.2, zorder=1)
    ax.add_patch(Rectangle((2.55, 2.15), 7.00, 4.53, facecolor="#F5F1E8", edgecolor="none", zorder=0))

    _card(ax, 1.15, 4.40, 1.92, 1.52, "外界声\n$s(t)$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=10.0, fontweight="semibold", lw=1.35, radius=0.12)

    _card(ax, 5.45, 4.18, 5.42, 3.28, "", fc="white", ec="#6A737D", lw=1.35, radius=0.22, zorder=2)
    ax.text(5.45, 5.46, "耳塞壳体与硅胶耳套", ha="center", va="center", fontsize=9.5, color=C_MUTED, fontweight="semibold", zorder=3)

    ax.plot([2.14, 2.92, 8.28], [4.95, 6.22, 6.22], color=C_ORANGE, lw=2.0, ls="--", zorder=4)
    _arrow(ax, (8.26, 6.22), (9.06, 4.74), color=C_ORANGE, lw=2.0, ls="--", ms=11.0, zorder=4)
    _card(ax, 5.60, 7.28, 5.45, 0.74, "直达漏声路径 $g_{\\mathrm{leak}}$（近零延迟）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.09, zorder=5)

    _card(ax, 3.26, 3.88, 0.92, 1.10, "外麦", fc=TINT_GRAY, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08, zorder=4)
    _card(ax, 5.30, 3.88, 2.58, 1.20, "DSP 链\n$g_{\\mathrm{ht}} e^{-\\mathrm{j}2\\pi f\\tau_{\\mathrm{proc}}}$", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.08, zorder=4)
    _card(ax, 7.45, 3.88, 1.22, 1.10, "扬声器", fc=TINT_GRAY, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08, zorder=4)
    _arrow(ax, (2.14, 4.02), (2.78, 3.88), color=C_BLUE, lw=1.55, ms=9.5, zorder=4)
    _arrow(ax, (3.74, 3.88), (3.99, 3.88), color=C_BLUE, lw=1.45, ms=8.5, zorder=4)
    _arrow(ax, (6.61, 3.88), (6.82, 3.88), color=C_BLUE, lw=1.45, ms=8.5, zorder=4)
    _arrow(ax, (8.08, 3.88), (8.88, 4.30), color=C_BLUE, lw=1.9, ms=11.0, zorder=4)

    ax.plot([9.72, 9.38], [6.48, 2.35], color=C_RED, lw=3.0, zorder=4)
    ax.add_patch(Circle((9.16, 4.45), 0.34, facecolor="white", edgecolor=C_RED, lw=1.45, zorder=5))
    ax.text(9.16, 4.45, "+", ha="center", va="center", fontsize=12.0, color=C_RED, fontweight="semibold", zorder=6)
    ax.text(10.42, 4.45, "鼓膜\n叠加", ha="center", va="center", fontsize=9.6, color=C_RED, fontweight="semibold")

    _card(ax, 5.60, 0.92, 10.60, 0.96, "鼓膜声压：$Y(f) = \\left(g_{\\mathrm{leak}} + g_{\\mathrm{ht}} e^{-\\mathrm{j}2\\pi f\\tau_{\\mathrm{proc}}}\\right)S(f)$", fc="white", ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.10)

    # --- Panel (b): Resulting comb-filter magnitude response ---
    ax = axes[1]
    ax.set_title("(b) 梳状滤波凹口（$g_{\\mathrm{leak}}=0.45,\\,g_{\\mathrm{ht}}=0.55$）", fontsize=FS_TITLE, pad=6)

    f_khz = np.linspace(0.0, 6.0, 600)
    g_leak = 0.45
    g_ht = 0.55

    h_slow = np.abs(g_leak + g_ht * np.exp(-1j * 2.0 * np.pi * f_khz * 0.50))
    h_fast = np.abs(g_leak + g_ht * np.exp(-1j * 2.0 * np.pi * f_khz * 0.10))

    ax.plot(f_khz, 20.0 * np.log10(np.maximum(h_slow, 1e-3)), color=C_RED, lw=2.0, label=r"$\tau_{\mathrm{proc}} = 0.5$ ms（强梳状）", zorder=4)
    ax.plot(f_khz, 20.0 * np.log10(np.maximum(h_fast, 1e-3)), color=C_GREEN, lw=2.0, ls="--", label=r"$\tau_{\mathrm{proc}} = 0.1$ ms（首凹口 5 kHz，4 kHz 内无深陷）", zorder=4)

    for fn in (1.0, 3.0, 5.0):
        ax.axvline(fn, color=C_RED, lw=0.95, ls=":", alpha=0.65, zorder=2)

    ax.annotate(
        "凹口 $f_m=\\frac{2m+1}{2\\tau_{\\mathrm{proc}}}$\n(1, 3, 5 kHz)",
        xy=(1.0, -20.0),
        xytext=(1.48, -18.8),
        fontsize=9.5,
        color=C_RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor="none", alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.1),
        zorder=6,
    )
    ax.annotate(
        "亚毫秒延迟\n首凹口移至 5 kHz",
        xy=(1.55, -1.0),
        xytext=(0.15, 0.85),
        fontsize=9.5,
        color=C_GREEN,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.92),
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1),
        zorder=6,
    )

    ax.set_xlim(0.0, 6.0)
    ax.set_ylim(-23.5, 13.6)
    ax.set_xlabel("频率 $f$ (kHz)")
    ax.set_ylabel("鼓膜合成幅频响应 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.26)

    fig.subplots_adjust(left=0.01, right=0.98, top=0.85, bottom=0.14, wspace=0.17)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig115: Target Speaker Extraction (TSE) & Multi-Talker Architectures (Ch 15)
# ---------------------------------------------------------------------------


def fig115_tse_multitalker_architectures() -> plt.Figure:
    """Generously padded TSE & multi-talker meeting paradigm comparison."""
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.95), gridspec_kw={"width_ratios": [1.04, 1.08]})
    plot_style.set_clean_suptitle(
        fig,
        "条件目标提取（TSE）与多说话人会议前端架构对比",
        y=0.975,
    )

    # --- Panel (a): Clue-conditioned TSE with FiLM + target-activity gate ---
    ax = axes[0]
    ax.set_title("(a) 线索条件目标提取（FiLM + 存在门控）", fontsize=FS_TITLE, pad=8)
    ax.set_xlim(-0.25, 11.75)
    ax.set_ylim(-0.15, 8.95)
    ax.axis("off")

    # Main audio path (top row — widened cards & generous margins for 1.5x English)
    _card(ax, 1.08, 6.85, 2.10, 1.48, "多麦混合\n$\\mathbf{X}$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.12, linespacing=1.36)
    _card(ax, 3.82, 6.85, 2.38, 1.48, "声学编码器\n特征 $\\mathbf{H}$", fc="white", ec=C_BLUE, tc=C_MAIN, fontsize=9.5, lw=1.25, radius=0.12, linespacing=1.36)
    _card(ax, 7.12, 6.85, 3.24, 1.54, "FiLM 条件调制\n$\\vec{\\gamma}(\\vec{e})\\odot\\mathbf{H}+\\vec{\\beta}(\\vec{e})$", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.12, linespacing=1.36)
    _card(ax, 10.38, 6.85, 2.24, 1.48, "解码器\n初估 $\\tilde{\\vec{s}}$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.25, radius=0.12, linespacing=1.36)

    _arrow(ax, (2.16, 6.85), (2.60, 6.85), color=C_MAIN, lw=1.45, ms=9.5)
    _arrow(ax, (5.04, 6.85), (5.46, 6.85), color=C_MAIN, lw=1.45, ms=9.5)
    _arrow(ax, (8.77, 6.85), (9.22, 6.85), color=C_MAIN, lw=1.45, ms=9.5)

    # Clue encoding branch (middle row — spacious padding & line spacing)
    _card(
        ax, 2.22, 3.05, 4.44, 2.12,
        "多模态注册线索\n声纹 · DOA 方向\n唇动视频 · 距离气泡",
        fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.5, lw=1.35, radius=0.13, linespacing=1.42,
    )
    _card(
        ax, 6.20, 3.05, 2.54, 1.58,
        "线索编码器\n条件向量 $\\vec{e}$",
        fc="white", ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.35, radius=0.12, linespacing=1.38,
    )
    _card(
        ax, 9.80, 3.05, 3.48, 2.04,
        "目标存在门控 $g_{\\mathrm{act}}$\n缺席置零防泄漏\n输出目标 $\\hat{\\vec{s}}$",
        fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.13, linespacing=1.40,
    )

    _arrow(ax, (4.44, 3.05), (4.90, 3.05), color=C_ORANGE, lw=1.45, ms=9.5)
    _arrow(ax, (6.46, 3.85), (6.94, 6.04), color=C_PURPLE, lw=1.6, ms=10.5)
    _arrow(ax, (7.46, 3.05), (8.02, 3.05), color=C_PURPLE, lw=1.5, ls="--", ms=10.0)
    _arrow(ax, (10.30, 6.08), (10.04, 4.08), color=C_GREEN, lw=1.6, ms=10.5)

    _card(
        ax, 5.75, 0.68, 11.45, 0.94,
        "已知线索锁定唯一目标，绕开盲分离的通道排列模糊",
        fc="white", ec=C_BORDER, tc=C_MAIN, fontsize=9.6, lw=1.05, radius=0.10,
    )

    # --- Panel (b): Multi-talker meeting paradigms comparison ---
    ax = axes[1]
    ax.set_title("(b) 多说话人会议三大前端范式对比", fontsize=FS_TITLE, pad=8)
    ax.set_xlim(-0.20, 11.80)
    ax.set_ylim(-0.15, 8.95)
    ax.axis("off")

    rows = [
        (7.35, "级联：TS-VAD → GSS → ASR", TINT_BLUE, C_BLUE, ["TS-VAD\n活动日志", "GSS\n空域波束", "单人 ASR\n逐人转写"], "模块可解释 · 需多麦"),
        (4.40, "串行输出：SOT（端到端）", TINT_ORANGE, C_ORANGE, ["多通道\n声学编码", "单模型解码\n[A] <sc> [B]", "隐式拆分\n多路文本"], "简洁 · 重度重叠易漏"),
        (1.45, "目标条件：DiCoW", TINT_GREEN, C_GREEN, ["日志帧级\n目标标签", "条件门控\nFDDT 调制", "Whisper\n目标转写"], "日志门控复用大模型"),
    ]
    for yc, head, fc, ec, steps, note in rows:
        _card(ax, 5.80, yc, 11.50, 2.58, "", fc=fc, ec=ec, lw=1.35, radius=0.15, zorder=1)
        ax.text(0.42, yc + 0.92, head, ha="left", va="center", fontsize=9.6, color=ec, fontweight="semibold", zorder=3)
        ax.text(11.18, yc + 0.92, note, ha="right", va="center", fontsize=9.5, color=C_MUTED, zorder=3)
        xs = [2.05, 5.80, 9.55]
        for k, (sx, st) in enumerate(zip(xs, steps)):
            _card(
                ax, sx, yc - 0.22, 3.06, 1.24, st,
                fc="white", ec=ec, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.10, linespacing=1.34, zorder=3,
            )
            if k < 2:
                _arrow(ax, (sx + 1.56, yc - 0.22), (xs[k + 1] - 1.56, yc - 0.22), color=ec, lw=1.4, ms=9.5, zorder=4)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.855, bottom=0.025, wspace=0.05)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# Public registry for make_concept_figures.py & make_figures_en.py
# ---------------------------------------------------------------------------
FIGURE_FUNCS: list[tuple[str, Callable[[], plt.Figure]]] = [
    ("fig102_bss_hierarchy.png", fig102_bss_hierarchy),
    ("fig103_css_window_stitching.png", fig103_css_window_stitching),
    ("fig104_bayesian_kf_vs_pf.png", fig104_bayesian_kf_vs_pf),
    ("fig105_multitarget_gating_jpda.png", fig105_multitarget_gating_jpda),
    ("fig106_realtime_lockfree_dma.png", fig106_realtime_lockfree_dma),
    ("fig107_clock_sync_fixedpoint.png", fig107_clock_sync_fixedpoint),
    ("fig108_architecture_decision_tree.png", fig108_architecture_decision_tree),
    ("fig109_acoustic_camera_pipeline.png", fig109_acoustic_camera_pipeline),
    ("fig110_damas_vs_cleansc.png", fig110_damas_vs_cleansc),
    ("fig111_wasn_danse_topology.png", fig111_wasn_danse_topology),
    ("fig112_distributed_three_clocks.png", fig112_distributed_three_clocks),
    ("fig113_wearable_own_voice_anatomy.png", fig113_wearable_own_voice_anatomy),
    ("fig114_hear_through_leakage_path.png", fig114_hear_through_leakage_path),
    ("fig115_tse_multitalker_architectures.png", fig115_tse_multitalker_architectures),
]

FIGURES: list[tuple[str, Callable[[], plt.Figure]]] = FIGURE_FUNCS


def save_all(out_dir: Path | None = None, dpi: int = 150) -> list[Path]:
    """Render and save all 14 conceptual diagrams in Part 2."""
    apply_style()
    target_dir = (
        Path(out_dir)
        if out_dir is not None
        else Path(__file__).resolve().parent.parent / "figures"
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    saved: list[Path] = []
    for filename, builder in FIGURE_FUNCS:
        fig = builder()
        dest = target_dir / filename
        metadata = {
            "FigureFilename": filename,
            "SourceScript": "scripts/concept_figures_part2.py",
            "SourceScriptDigest": digest,
        }
        plot_style.save_book_figure(
            fig,
            dest,
            dpi=dpi,
            quantize=True,
            metadata=metadata,
            facecolor=PAPER_BG,
            close=True,
        )
        size_kib = dest.stat().st_size / 1024.0
        print(f"  {filename:42s}  {size_kib:6.1f} KiB")
        saved.append(dest)
    return saved


if __name__ == "__main__":
    print("[concept_figures_part2] Generating fig102–fig115 ...")
    save_all()
