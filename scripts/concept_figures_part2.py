# -*- coding: utf-8 -*-
"""New pedagogical conceptual diagrams — Part 2 (fig102–fig115).

Self-contained publication-grade matplotlib builders for Chapters 08–15.
Zero imports from ``scripts/make_figures.py`` so conceptual figures stay
decoupled from numerical-report SHA chains.

Usage (from repository root):
    .venv/bin/python scripts/concept_figures_part2.py
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Callable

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
    Wedge,
)
import matplotlib.pyplot as plt
import numpy as np

# ---------------------------------------------------------------------------
# Self-contained warm academic visual charter (mirrors repository palette)
# ---------------------------------------------------------------------------
C_MAIN = "#1E242B"
C_BLUE = "#1F5A92"
C_RED = "#B84A2E"
C_GREEN = "#237263"
C_ORANGE = "#C67B1E"
C_PURPLE = "#764B84"
C_BG_CARD = "#FAF9F6"
C_GRID = "#DFDCD4"
C_MUTED = "#5E6670"
C_BORDER = "#CFC9BE"

TINT_BLUE = "#EDF3F8"
TINT_RED = "#FAF0EC"
TINT_GREEN = "#EBF4F1"
TINT_ORANGE = "#FBF4E8"
TINT_PURPLE = "#F4EFF6"
TINT_GRAY = "#F2F1ED"

FONT_SANS = [
    "PingFang SC",
    "Hiragino Sans GB",
    "Noto Sans CJK SC",
    "Microsoft YaHei",
    "Arial Unicode MS",
    "DejaVu Sans",
]

STYLE_RC = {
    "font.family": "sans-serif",
    "font.sans-serif": FONT_SANS,
    "axes.unicode_minus": False,
    "font.size": 10.8,
    "axes.titlesize": 12.0,
    "axes.labelsize": 11.0,
    "legend.fontsize": 10.0,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "text.color": C_MAIN,
    "axes.labelcolor": C_MAIN,
    "axes.edgecolor": "#4A5058",
    "axes.linewidth": 0.9,
    "axes.axisbelow": True,
    "xtick.color": "#3A3F45",
    "ytick.color": "#3A3F45",
    "grid.color": C_GRID,
    "grid.linestyle": "--",
    "grid.linewidth": 0.65,
    "grid.alpha": 0.7,
    "legend.facecolor": C_BG_CARD,
    "legend.edgecolor": "#DDD8CE",
    "legend.framealpha": 0.94,
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FFFFFF",
}

MAX_FIGURE_WIDTH = 9.5
FS_SUP = 13.5
FS_TITLE = 12.0


def apply_style() -> None:
    """Apply the self-contained warm academic rcParams."""
    plt.rcParams.update(STYLE_RC)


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
    fontsize: float = 9.8,
    lw: float = 1.25,
    ls: str = "-",
    radius: float = 0.10,
    fontweight: str = "normal",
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
            linespacing=1.24,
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

    return proj


def _finalize(fig: plt.Figure) -> plt.Figure:
    """Apply consistent spine cleanup and canvas bounds."""
    w, h = fig.get_size_inches()
    if w > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, h * MAX_FIGURE_WIDTH / w)
    for ax in fig.axes:
        if ax.axison:
            has_mesh = any(c.__class__.__name__ in ("QuadMesh", "QuadContourSet") for c in ax.collections)
            if not has_mesh and len(ax.images) == 0:
                if "top" in ax.spines:
                    ax.spines["top"].set_visible(False)
                if "right" in ax.spines and ax.yaxis.get_label_position() != "right":
                    ax.spines["right"].set_visible(False)
    return fig


# ---------------------------------------------------------------------------
# fig102: Statistical BSS Evolution Hierarchy (Ch 08 §8.3)
# ---------------------------------------------------------------------------


def fig102_bss_hierarchy() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.2, 4.15))
    fig.suptitle("统计盲源分离演进谱系：FD-ICA → AuxIVA → ILRMA → MNMF", fontsize=FS_SUP, fontweight="semibold", y=0.97)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 7.6)
    ax.axis("off")

    cards = [
        (2.00, "FD-ICA", "频域独立成分分析", TINT_BLUE, C_BLUE, "源：逐频独立非高斯\n空间：单源秩一（可逆方阵）\n需后处理频点对齐"),
        (6.00, "AuxIVA", "独立向量分析", TINT_GREEN, C_GREEN, "源：跨频复拉普拉斯\n空间：单源秩一（可逆方阵）\n跨频耦合消排列模糊"),
        (10.00, "ILRMA", "独立低秩矩阵分析", TINT_ORANGE, C_ORANGE, "源：低秩 NMF 谱\n空间：单源秩一（可逆方阵）\n谱结构更贴合语音"),
        (14.00, "MNMF", "多通道非负矩阵分解", TINT_PURPLE, C_PURPLE, "源：低秩 NMF 谱\n空间：满秩协方差\n适用混响与欠定"),
    ]

    for idx, (cx, code, sub, fc, ec, desc) in enumerate(cards):
        _card(ax, cx, 4.25, 3.54, 5.25, "", fc=fc, ec=ec, lw=1.45, radius=0.16, zorder=1)
        _card(ax, cx, 6.22, 2.30, 0.72, code, fc=ec, ec=ec, tc="white", fontsize=11.0, fontweight="semibold", radius=0.12, zorder=3)
        ax.text(cx, 5.48, sub, ha="center", va="center", fontsize=9.8, color=ec, fontweight="semibold", zorder=3)

        # Mini conceptual icon box (y in [3.55, 5.00])
        _card(ax, cx, 4.28, 3.04, 1.42, "", fc="white", ec=C_BORDER, lw=0.9, radius=0.10, zorder=2)
        if idx == 0:
            for k, dy in enumerate((0.40, 0.0, -0.40)):
                _card(ax, cx - 0.58, 4.28 + dy, 0.95, 0.28, f"$f_{k+1}$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, lw=0.9, radius=0.06, zorder=4)
                ax.text(cx + 0.62, 4.28 + dy, "独立", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=4)
        elif idx == 1:
            _card(ax, cx - 0.84, 4.28, 0.84, 1.16, "", fc=TINT_GREEN, ec=C_GREEN, lw=1.25, ls="-", radius=0.14, zorder=3)
            for k, dy in enumerate((0.36, 0.0, -0.36)):
                ax.text(cx - 0.84, 4.28 + dy, f"$f_{k+1}$", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold", zorder=4)
            ax.text(cx + 0.56, 4.28, "跨频范数\n耦合 $r_n$", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold", zorder=4)
        elif idx == 2:
            _card(ax, cx - 0.88, 4.28, 0.78, 1.00, r"$\mathbf{B}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=10.5, fontweight="semibold", radius=0.06, zorder=4)
            ax.text(cx - 0.24, 4.28, "×", ha="center", va="center", fontsize=11.0, color=C_MAIN, zorder=4)
            _card(ax, cx + 0.60, 4.28, 1.06, 0.66, r"$\mathbf{H}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=10.5, fontweight="semibold", radius=0.06, zorder=4)
        else:
            for r in range(3):
                for c in range(3):
                    cell_fc = C_PURPLE if r == c else "#D7C2DF"
                    ax.add_patch(Rectangle((cx - 1.16 + c * 0.34, 3.80 + (2 - r) * 0.31), 0.29, 0.26, facecolor=cell_fc, edgecolor="white", lw=0.7, zorder=4))
            ax.text(cx + 0.66, 4.28, "满秩\n$M\\times M$", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold", zorder=4)

        ax.text(cx, 2.58, desc, ha="center", va="center", fontsize=9.5, color=C_MAIN, linespacing=1.34, zorder=3)

    for x1, x2 in ((3.80, 4.20), (7.80, 8.20), (11.80, 12.20)):
        _arrow(ax, (x1, 4.55), (x2, 4.55), color=C_MAIN, lw=1.65, ms=12.0, zorder=5)

    _card(ax, 8.0, 0.78, 15.54, 0.82, "模型表达力与计算复杂度逐级递增：逐频独立 → 跨频耦合 → 频谱低秩先验 → 满秩空间模型", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.8, lw=1.0, radius=0.10)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.03)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig103: Continuous Speech Separation (CSS) Sliding Window & Stitching (Ch 08 §8.6)
# ---------------------------------------------------------------------------


def fig103_css_window_stitching() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.2, 4.95))
    fig.suptitle("连续语音分离（CSS）：滑窗分段与重叠区槽位拼接", fontsize=FS_SUP, fontweight="semibold", y=0.97)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 9.6)
    ax.axis("off")

    # Overlap highlight vertical bands connecting Tier 2 -> Tier 4
    # Window 1: [2.75, 8.00], Window 2: [6.35, 11.60], Window 3: [9.95, 15.20]
    # Overlap 1: [6.35, 8.00] (center 7.175); Overlap 2: [9.95, 11.60] (center 10.775)
    ax.add_patch(Rectangle((6.35, 1.56), 1.65, 5.56, facecolor=TINT_ORANGE, edgecolor="none", alpha=0.72, zorder=0))
    ax.add_patch(Rectangle((9.95, 1.56), 1.65, 5.56, facecolor=TINT_ORANGE, edgecolor="none", alpha=0.72, zorder=0))

    # Tier 1: Multi-speaker horizontal Gantt lanes
    # A ends at 8.65 (< 9.95, strictly BEFORE Overlap 2)
    # B spans [5.75, 12.65] (continuous across BOTH Overlap 1 and Overlap 2)
    # C starts at 11.80 (> 11.60, strictly AFTER Overlap 2)
    ax.text(1.30, 8.32, "连续会议输入\n（最多 2 人重叠）", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_MAIN)
    gantt_bars = [
        (2.85, 8.86, 5.80, 0.44, "说话人 A", C_BLUE, TINT_BLUE),
        (5.75, 8.32, 6.90, 0.44, "说话人 B", C_ORANGE, TINT_ORANGE),
        (11.80, 7.78, 3.35, 0.44, "说话人 C", C_GREEN, TINT_GREEN),
    ]
    for x0, y0, w, h, lbl, ec, fc in gantt_bars:
        _card(ax, x0 + w / 2.0, y0, w, h, lbl, fc=fc, ec=ec, tc=ec, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=3)

    # Tier 2: Sliding chunks (N_win = 5.25, N_hop = 3.60 -> overlap = 1.65)
    ax.text(1.30, 6.50, "滑窗切块\n($N_{\\mathrm{win}},\\,N_{\\mathrm{hop}}$)", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_MAIN)
    for x0, y0, lbl, ec in ((2.75, 6.82, "窗口 1", C_BLUE), (6.35, 6.26, "窗口 2", C_PURPLE), (9.95, 6.82, "窗口 3", C_GREEN)):
        _card(ax, x0 + 2.625, y0, 5.25, 0.42, lbl, fc="white", ec=ec, tc=ec, fontsize=9.5, fontweight="semibold", lw=1.3, radius=0.07, zorder=4)

    _arrow(ax, (2.75, 7.24), (8.00, 7.24), color=C_MAIN, lw=1.1, style="<->", ms=8.5, zorder=5)
    ax.text(5.38, 7.43, r"$N_{\mathrm{win}}$", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")
    _arrow(ax, (2.75, 5.80), (6.35, 5.80), color=C_RED, lw=1.1, style="<->", ms=8.5, zorder=5)
    ax.text(4.55, 5.56, r"步长 $N_{\mathrm{hop}}$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(7.175, 5.66, "重叠区 1", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")
    ax.text(10.775, 5.66, "重叠区 2", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    # Tier 3: 2-slot separator outputs aligned cleanly with Tier 2 overlap bands
    # Chunk 1: [2.75, 6.90] (enters Overlap 1); cross-swap arrows centered at 7.175
    # Chunk 2: [7.45, 10.50] (starts in Overlap 1, ends in Overlap 2); match arrows centered at 10.775
    # Chunk 3: [11.05, 15.20] (starts in Overlap 2, ends with Window 3)
    ax.text(1.30, 4.38, "逐块 2 槽输出\n（块间排列独立）", ha="center", va="center", fontsize=9.5, fontweight="semibold", color=C_MAIN)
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

    # Cross-swap alignment arrows strictly centered inside Overlap 1 (x = 7.175)
    _arrow(ax, (6.92, 4.68), (7.43, 4.04), color=C_RED, lw=1.45, ms=9.5, zorder=5)
    _arrow(ax, (6.92, 4.04), (7.43, 4.68), color=C_RED, lw=1.45, ms=9.5, zorder=5)
    # Match arrows strictly centered inside Overlap 2 (x = 10.775)
    _arrow(ax, (10.52, 4.68), (11.03, 4.04), color=C_GREEN, lw=1.45, ms=9.5, zorder=5)
    _arrow(ax, (10.52, 4.04), (11.03, 4.68), color=C_GREEN, lw=1.45, ls="--", ms=9.5, zorder=5)

    # Complementary cross-fade ramp icon (1-r / r) inside Overlap 1 + polarity/gain calibration tag
    _card(ax, 7.175, 3.02, 1.56, 0.88, "", fc="white", ec=C_ORANGE, lw=1.15, radius=0.08, zorder=4)
    ax.plot([6.55, 7.80], [3.06, 2.66], color=C_BLUE, lw=1.85, zorder=5)
    ax.plot([6.55, 7.80], [2.66, 3.06], color=C_RED, lw=1.85, zorder=5)
    ax.text(6.86, 3.28, r"$1-r$", ha="center", va="center", fontsize=9.5, color=C_BLUE, fontweight="semibold", zorder=6)
    ax.text(7.58, 3.28, r"$r$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold", zorder=6)

    _card(ax, 4.45, 3.02, 2.95, 0.56, "极性/增益校准", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.08, zorder=5)
    _arrow(ax, (5.95, 3.02), (6.39, 3.02), color=C_RED, lw=1.3, ms=9.5, zorder=5)

    ax.text(11.15, 3.02, "重叠区互补窗淡变拼接（权重和恒为 1）", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold", zorder=5)
    ax.text(8.95, 2.12, "重叠区相关匹配：块 2 互换槽位对齐；块 2 静音槽空出，块 3 接续 C", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold", zorder=5)

    # Tier 4: Final continuous stitched 2-track stream (strictly time-aligned with Tier 1)
    ax.text(1.30, 0.96, "拼接后连续流\n（2 路无重叠）", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_MAIN)
    _card(ax, 2.85 + 5.80 / 2.0, 1.28, 5.80, 0.46, "输出轨 1：说话人 A", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)
    ax.text(10.22, 1.28, "静音空出", ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=4)
    _card(ax, 11.80 + 3.35 / 2.0, 1.28, 3.35, 0.46, "输出轨 1：接续说话人 C", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)
    _card(ax, 5.75 + 6.90 / 2.0, 0.62, 6.90, 0.46, "输出轨 2：说话人 B（全程连续）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.6, fontweight="semibold", lw=1.35, radius=0.08, zorder=4)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig104: Recursive Bayesian Tracking & KF vs PF (Ch 09 §9.2)
# ---------------------------------------------------------------------------


def fig104_bayesian_kf_vs_pf() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.10), gridspec_kw={"width_ratios": [0.96, 1.14]})
    fig.suptitle("递推贝叶斯追踪（预测—门控—更新）与卡尔曼对比粒子滤波", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Predict -> Gate -> Update cycle ---
    ax = axes[0]
    ax.set_title("(a) 递推贝叶斯追踪闭环", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 8.0)
    ax.axis("off")

    _card(ax, 5.0, 6.45, 5.80, 1.55, "① 预测（Predict）\n运动模型外推先验 $p(\\vec{s}_t\\mid \\vec{z}_{1:t-1})$", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)
    _card(ax, 7.35, 2.55, 4.45, 1.75, "② 门控（Gate）\nNIS 检验剔除杂波\n$\\varepsilon_\\nu \\leq \\gamma$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)
    _card(ax, 2.40, 2.55, 4.40, 1.75, "③ 更新（Update）\n似然融合得后验\n$p(\\vec{s}_t\\mid \\vec{z}_{1:t})$", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.6, lw=1.4, radius=0.14)

    _arrow(ax, (6.80, 5.65), (7.65, 3.48), color=C_BLUE, lw=1.55, rad=-0.18, ms=11.5)
    _arrow(ax, (5.10, 2.55), (4.62, 2.55), color=C_ORANGE, lw=1.55, ms=11.5)
    _arrow(ax, (2.20, 3.48), (3.15, 5.65), color=C_GREEN, lw=1.55, rad=-0.18, ms=11.5)

    # External measurement input into Gate
    _card(ax, 7.35, 0.55, 3.80, 0.72, "当前帧 DOA 观测 $\\vec{z}_t$", fc=C_BG_CARD, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.10)
    _arrow(ax, (7.35, 0.94), (7.35, 1.65), color=C_RED, lw=1.45, ms=10.5)
    ax.text(1.55, 4.82, "递推至\n$t+1$", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")

    # --- Panel (b): Bimodal wall-reflection posterior (KF vs PF) ---
    ax = axes[1]
    ax.set_title("(b) 墙面反射双峰后验：KF 与 PF 对比", fontsize=FS_TITLE, pad=6)

    th = np.linspace(-52.0, 52.0, 420)
    p1 = 0.56 * np.exp(-0.5 * ((th + 18.0) / 5.5) ** 2) / (5.5 * np.sqrt(2.0 * np.pi))
    p2 = 0.44 * np.exp(-0.5 * ((th - 22.0) / 6.2) ** 2) / (6.2 * np.sqrt(2.0 * np.pi))
    p_true = p1 + p2

    # Moment-matched single Gaussian (what KF is forced to hold)
    mu_kf = float(np.trapezoid(th * p_true, th) / np.trapezoid(p_true, th))
    var_kf = float(np.trapezoid(((th - mu_kf) ** 2) * p_true, th) / np.trapezoid(p_true, th))
    p_kf = np.exp(-0.5 * ((th - mu_kf) ** 2) / var_kf) / np.sqrt(2.0 * np.pi * var_kf)

    ax.fill_between(th, 0.0, p_true, facecolor=TINT_GREEN, alpha=0.85, zorder=1)
    ax.plot(th, p_true, color=C_GREEN, lw=2.0, label="真实双峰后验", zorder=3)
    ax.plot(th, p_kf, color=C_RED, lw=2.0, ls="--", label="KF 单高斯近似", zorder=4)

    # Discrete PF weighted particles (stems!) clustered on both peaks
    rng = np.random.default_rng(7)
    pts_l = np.sort(rng.normal(-18.0, 4.8, 12))
    pts_r = np.sort(rng.normal(22.0, 5.2, 10))
    pts = np.concatenate([pts_l, pts_r])
    w_pts = (
        0.56 * np.exp(-0.5 * ((pts + 18.0) / 5.5) ** 2) / (5.5 * np.sqrt(2.0 * np.pi))
        + 0.44 * np.exp(-0.5 * ((pts - 22.0) / 6.2) ** 2) / (6.2 * np.sqrt(2.0 * np.pi))
    )
    markerline, stemlines, baseline = ax.stem(pts, w_pts * 0.92, linefmt="-", markerfmt="o", basefmt=" ", label="PF 加权粒子")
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
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.15), gridspec_kw={"width_ratios": [1.10, 0.98]})
    fig.suptitle("多目标数据关联：马氏门控椭圆、匈牙利硬指派与 JPDA 软权重", fontsize=FS_SUP, fontweight="semibold", y=0.98)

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

    # Both measurements strictly inside e1 ∩ e2 (z1 closer to Track 1, z2 closer to Track 2)
    ax.scatter([2.24], [2.32], s=58, marker="D", color=C_BLUE, edgecolor="white", lw=0.8, zorder=6)
    ax.text(2.38, 2.39, r"$z_1$", ha="left", va="bottom", fontsize=10.2, color=C_BLUE, fontweight="semibold", zorder=7)

    ax.scatter([2.12], [1.90], s=95, marker="*", color=C_RED, edgecolor="white", lw=0.6, zorder=7)
    ax.text(1.98, 1.88, r"$z_2$", ha="right", va="center", fontsize=10.2, color=C_RED, fontweight="semibold", zorder=7)
    ax.annotate("重叠区双观测 $z_1, z_2$", xy=(2.14, 1.94), xytext=(1.55, 0.90), fontsize=9.5, color=C_RED, fontweight="semibold", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2), zorder=7)

    ax.scatter([3.42], [2.95], s=55, marker="X", color=C_MUTED, zorder=6)
    ax.text(3.40, 2.70, "门外杂波\n(拒收)", ha="center", va="top", fontsize=9.5, color=C_MUTED)

    ax.text(1.88, 2.98, r"马氏门 $d_1^2<\gamma$", fontsize=9.5, color=C_BLUE, ha="center")
    ax.text(3.38, 1.32, r"马氏门 $d_2^2<\gamma$", fontsize=9.5, color=C_ORANGE, ha="center")

    ax.set_xlim(0.25, 3.96)
    ax.set_ylim(0.68, 3.68)
    ax.set_xlabel("横向坐标 $x$ (m)")
    ax.set_ylabel("纵向坐标 $y$ (m)")
    ax.grid(True)
    ax.legend(loc="upper left", frameon=True, fontsize=9.5, borderpad=0.30)

    # --- Panel (b): Hard Hungarian (0/1) vs Soft JPDA (0.72/0.28) ---
    ax = axes[1]
    ax.set_title("(b) 关联权重矩阵：硬指派 vs 软权重", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    def _draw_mat_block(y_top: float, title: str, vals: list[list[str]], colors: list[list[tuple[str, str]]], note: str, accent: str) -> None:
        _card(ax, 5.0, y_top - 1.85, 9.50, 3.55, "", fc=C_BG_CARD, ec=accent, lw=1.35, radius=0.14, zorder=1)
        ax.text(5.0, y_top - 0.36, title, ha="center", va="center", fontsize=10.0, color=accent, fontweight="semibold", zorder=3)
        col_x = [4.65, 7.65]
        row_y = [y_top - 1.45, y_top - 2.35]
        ax.text(col_x[0], y_top - 0.86, r"观测 $z_1$", ha="center", va="center", fontsize=9.5, color=C_MAIN, fontweight="semibold")
        ax.text(col_x[1], y_top - 0.86, r"观测 $z_2$", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
        ax.text(1.75, row_y[0], "轨迹 1", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")
        ax.text(1.75, row_y[1], "轨迹 2", ha="center", va="center", fontsize=9.6, color=C_ORANGE, fontweight="semibold")
        for r in range(2):
            for c in range(2):
                fc_c, tc_c = colors[r][c]
                _card(ax, col_x[c], row_y[r], 2.35, 0.68, vals[r][c], fc=fc_c, ec=C_BORDER, tc=tc_c, fontsize=10.2, fontweight="semibold", lw=1.0, radius=0.08, zorder=3)
        ax.text(5.0, y_top - 3.16, note, ha="center", va="center", fontsize=9.5, color=C_MUTED, zorder=3)

    _draw_mat_block(
        7.95,
        "匈牙利硬指派（0 / 1 互斥）",
        [["1", "0"], ["0", "1"]],
        [[(TINT_GREEN, C_GREEN), (TINT_GRAY, C_MUTED)], [(TINT_GRAY, C_MUTED), (TINT_GREEN, C_GREEN)]],
        "每测仅归单一轨迹，重叠歧义时易切换跳变",
        C_BLUE,
    )
    _draw_mat_block(
        3.95,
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
    fig, ax = plt.subplots(figsize=(9.2, 4.20))
    fig.suptitle("实时音频无锁管线与 DMA 乒乓双缓冲架构", fontsize=FS_SUP, fontweight="semibold", y=0.97)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 7.8)
    ax.axis("off")

    # Three execution-domain background regions
    _card(ax, 3.05, 4.35, 5.75, 5.65, "", fc="#FDF7EE", ec=C_ORANGE, lw=1.1, ls="--", radius=0.16, zorder=0)
    ax.text(3.05, 6.86, "硬件 DMA 与高优先级中断域", ha="center", va="center", fontsize=9.8, color=C_ORANGE, fontweight="semibold")

    _card(ax, 8.15, 4.35, 3.85, 5.65, "", fc="#F2F7FC", ec=C_BLUE, lw=1.1, ls="--", radius=0.16, zorder=0)
    ax.text(8.15, 6.86, "无锁跨线程边界", ha="center", va="center", fontsize=9.8, color=C_BLUE, fontweight="semibold")

    _card(ax, 13.10, 4.35, 5.45, 5.65, "", fc="#F1F8F5", ec=C_GREEN, lw=1.1, ls="--", radius=0.16, zorder=0)
    ax.text(13.10, 6.86, "用户态实时处理与异步观测", ha="center", va="center", fontsize=9.8, color=C_GREEN, fontweight="semibold")

    # Hardware / DMA ping-pong
    _card(ax, 1.38, 4.95, 1.95, 1.55, "多麦 ADC\nTDM 总线", fc="white", ec=C_MAIN, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.25, radius=0.10, zorder=3)

    # Ping/Pong split box
    _card(ax, 4.32, 5.42, 2.48, 0.78, "Ping 缓冲（写入中）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=3)
    _card(ax, 4.32, 4.46, 2.48, 0.78, "Pong 缓冲（已就绪）", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=3)
    ax.plot([3.05, 5.58], [3.85, 3.85], color=C_RED, lw=1.15, ls=":", zorder=3)
    ax.text(3.75, 3.55, "Cache 一致性边界", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    # High-priority ISR callback
    _card(ax, 3.15, 2.38, 4.95, 1.18, "高优先级 ISR 音频回调\n零互斥锁 · 零 malloc · 仅搬运指针", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.11, zorder=3)

    _arrow(ax, (2.38, 5.18), (3.06, 5.38), color=C_MAIN, lw=1.4, ms=10.5)
    _arrow(ax, (5.20, 4.05), (5.20, 3.00), color=C_GREEN, lw=1.45, ms=10.5)

    # SPSC lock-free ring buffer (segmented cells)
    _card(ax, 8.15, 4.95, 3.25, 1.65, "", fc="white", ec=C_BLUE, lw=1.35, radius=0.12, zorder=3)
    ax.text(8.15, 5.48, "SPSC 无锁环形队列", ha="center", va="center", fontsize=9.7, color=C_BLUE, fontweight="semibold", zorder=4)
    for k in range(5):
        cell_fc = TINT_BLUE if k in (1, 2, 3) else TINT_GRAY
        ax.add_patch(Rectangle((6.78 + k * 0.55, 4.38), 0.49, 0.58, facecolor=cell_fc, edgecolor=C_BLUE, lw=0.9, zorder=4))
    ax.text(7.02, 3.74, "读指针 R", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(9.18, 3.74, "写指针 W", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    _arrow(ax, (7.02, 3.96), (7.56, 4.35), color=C_GREEN, lw=1.15, ms=8.5)
    _arrow(ax, (9.18, 3.96), (8.68, 4.35), color=C_RED, lw=1.15, ms=8.5)
    ax.text(8.15, 2.65, "原子读写索引\n单写者 / 单读者", ha="center", va="center", fontsize=9.5, color=C_BLUE)

    _arrow(ax, (5.65, 2.75), (6.52, 4.55), color=C_RED, lw=1.55, rad=0.14, ms=11.0)

    # DSP worker thread + output + async telemetry
    _card(ax, 12.22, 4.95, 3.18, 1.72, "DSP 实时工作线程\nAEC → WPE → 波束\n固定内存 · < $T_{\\mathrm{hop}}$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.4, radius=0.12, zorder=3)
    _card(ax, 15.05, 4.95, 1.15, 1.15, "DAC /\nASR", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.10, zorder=3)
    _card(ax, 13.10, 2.38, 4.45, 1.12, "异步遥测 / 日志线程\n非阻塞丢弃 · 不反压实时核", fc=TINT_GRAY, ec=C_MUTED, tc=C_MUTED, fontsize=9.5, ls="--", lw=1.15, radius=0.10, zorder=3)

    _arrow(ax, (9.80, 4.95), (10.60, 4.95), color=C_BLUE, lw=1.55, ms=11.0)
    _arrow(ax, (13.84, 4.95), (14.44, 4.95), color=C_GREEN, lw=1.55, ms=10.5)
    _arrow(ax, (12.22, 4.06), (12.22, 2.98), color=C_MUTED, lw=1.3, ls="--", ms=10.0)

    # Bottom timing summary strip
    _card(ax, 8.0, 0.78, 15.45, 0.78, "硬实时主链（实线）：有界微秒/毫秒确定性执行     ｜     观测旁路（虚线）：低优先级异步记录", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.6, lw=1.0, radius=0.10)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.03)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig107: Hardware Clock Sync Topology & Fixed-Point Q-Format Range (Ch 10 §10.2/10.4)
# ---------------------------------------------------------------------------


def fig107_clock_sync_fixedpoint() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.20), gridspec_kw={"width_ratios": [1.08, 1.02]})
    fig.suptitle("多麦硬件时钟同步拓扑与定点 Q 格式动态范围", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Shared MCLK/TDM vs Async USB/BT ---
    ax = axes[0]
    ax.set_title("(a) 硬件同步时钟 vs 异步独立晶振", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.6)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    # Top card: Synchronous TDM
    _card(ax, 5.30, 6.10, 10.20, 3.65, "", fc=TINT_GREEN, ec=C_GREEN, lw=1.35, radius=0.14, zorder=1)
    ax.text(5.30, 7.52, "同步拓扑：共享主时钟（I2S / TDM）", ha="center", va="center", fontsize=9.9, color=C_GREEN, fontweight="semibold")
    _card(ax, 1.95, 5.75, 2.95, 1.15, "单一主晶振\nMCLK / BCLK", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)
    for k, y_m in enumerate((6.55, 5.75, 4.95)):
        lbl = f"麦 {k+1}" if k < 2 else "麦 M"
        _card(ax, 5.32, y_m, 1.50, 0.56, lbl, fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07)
        _arrow(ax, (3.45, 5.75), (4.55, y_m), color=C_GREEN, lw=1.25, ms=9.5)
        _arrow(ax, (6.09, y_m), (7.12, 5.75), color=C_BLUE, lw=1.2, ms=9.0)
    _card(ax, 8.65, 5.75, 2.95, 1.38, "同步采样帧\n零频偏 $\\varepsilon = 0$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)

    # Bottom card: Asynchronous USB/BT
    _card(ax, 5.30, 2.05, 10.20, 3.65, "", fc=TINT_RED, ec=C_RED, lw=1.35, radius=0.14, zorder=1)
    ax.text(5.30, 3.48, "异步拓扑：独立晶振（USB / 蓝牙 / 多设备）", ha="center", va="center", fontsize=9.9, color=C_RED, fontweight="semibold")
    _card(ax, 2.15, 2.52, 3.35, 0.72, "晶振 A ($f_s$)", fc="white", ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08)
    _card(ax, 2.15, 1.28, 3.35, 0.72, "晶振 B ($f_s(1+\\varepsilon)$)", fc="white", ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08)
    _card(ax, 5.40, 2.52, 1.50, 0.68, "设备 A", fc="white", ec=C_ORANGE, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.08)
    _card(ax, 5.40, 1.28, 1.50, 0.68, "设备 B", fc="white", ec=C_RED, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.08)
    _arrow(ax, (3.85, 2.52), (4.62, 2.52), color=C_ORANGE, lw=1.25, ms=9.5)
    _arrow(ax, (3.85, 1.28), (4.62, 1.28), color=C_RED, lw=1.25, ms=9.5)
    _arrow(ax, (6.18, 2.52), (7.12, 2.05), color=C_ORANGE, lw=1.25, ms=9.5)
    _arrow(ax, (6.18, 1.28), (7.12, 1.75), color=C_RED, lw=1.25, ms=9.5)
    _card(ax, 8.65, 1.90, 2.95, 1.52, "采样率频偏 $\\varepsilon$\n滑帧与相位漂移\n需 ASRC 补偿", fc="white", ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.09)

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
    ax.set_xlim(0.0, 305.0)
    ax.set_xticks([0, 50, 100, 150, 200, 250])
    ax.set_ylim(-0.55, 3.65)
    ax.set_xlabel("满幅 / 最小步阶动态范围 (dB)")
    ax.grid(True, axis="x")

    fig.subplots_adjust(left=0.02, right=0.98, top=0.85, bottom=0.14, wspace=0.30)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig108: Full-Book Frontend Architecture Decision Tree (Ch 11 §11.2–11.4)
# ---------------------------------------------------------------------------


def fig108_architecture_decision_tree() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.2, 4.95))
    fig.suptitle("全书麦克风阵列前端架构选型决策树", fontsize=FS_SUP, fontweight="semibold", y=0.97)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 9.6)
    ax.axis("off")

    # Gate 1: Aperture / power constraint
    _card(ax, 8.20, 8.85, 7.60, 0.90, "① 孔径与功耗是否极度受限？（孔径 ≤ 2 cm · 耳戴）", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.4, radius=0.14)

    # Gate 2: Strong self-playback echo
    _card(ax, 10.20, 7.05, 5.80, 0.90, "② 是否存在强自播放回声？（双工播报）", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.4, radius=0.14)

    # Gate 3: Strong reverb / multi-talker overlap
    _card(ax, 9.20, 4.82, 5.30, 0.90, "③ 是否面临强混响或多人同时发声？", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.4, radius=0.14)

    # Gate 4: Fixed seat zones vs free talker positions
    _card(ax, 12.10, 3.35, 4.80, 0.86, "④ 说话人位置是否固定分座？", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.6, fontweight="semibold", lw=1.4, radius=0.14)

    # Four canonical product leaves cleanly aligned above bottom note
    leaves = [
        (2.05, 1.48, 3.60, 1.76, "TWS 耳机 / 可穿戴\n2–3 麦 + 骨导 VPU\n近场差分 · 抗风 · 通透", TINT_PURPLE, C_PURPLE),
        (6.00, 1.48, 3.70, 1.76, "智能音箱\n4–6 麦环形阵\n[按②选配 AEC →]\nMVDR → NS", TINT_BLUE, C_BLUE),
        (9.98, 1.48, 3.70, 1.76, "会议条形音箱\n6–8 麦线性阵\n[按②选配 AEC →]\nWPE → CSS/GSS", TINT_GREEN, C_GREEN),
        (13.95, 1.48, 3.70, 1.76, "车载多音区\n分布式座舱麦\n[按②选配多路 AEC +]\n音区隔离", TINT_ORANGE, C_ORANGE),
    ]
    for cx, cy, w, h, lbl, fc, ec in leaves:
        _card(ax, cx, cy, w, h, lbl, fc=fc, ec=ec, tc=C_MAIN, fontsize=9.5, lw=1.45, radius=0.14)

    # Gate 1 -> Leaf 1 (Yes) & Gate 2 (No)
    ax.plot([4.38, 2.05], [8.85, 8.85], color=C_PURPLE, lw=1.5)
    _arrow(ax, (2.05, 8.85), (2.05, 2.38), color=C_PURPLE, lw=1.5, ms=11.0)
    _card(ax, 3.20, 8.85, 0.78, 0.44, "是", fc="white", ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    _arrow(ax, (9.55, 8.38), (10.10, 7.52), color=C_MAIN, lw=1.5, ms=11.0)
    _card(ax, 10.55, 7.98, 0.78, 0.44, "否", fc="white", ec=C_MAIN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    # Gate 2 -> Gate 3 (Yes: solid red arrow through AEC badge; No: dashed arrow directly through bypass badge)
    _arrow(ax, (7.70, 6.58), (7.30, 5.29), color=C_RED, lw=1.5, ms=11.0)
    _card(ax, 6.80, 5.95, 3.85, 0.50, "是：必配线性 AEC + RES", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)

    _arrow(ax, (12.50, 6.58), (11.30, 5.29), color=C_MUTED, lw=1.4, ls="--", ms=10.5)
    _card(ax, 11.90, 5.95, 4.75, 0.50, "否：免 AEC（跳过回声模块）", fc=TINT_GRAY, ec=C_MUTED, tc=C_MUTED, fontsize=9.5, lw=0.95, ls="--", radius=0.08, zorder=5)

    # Gate 3 -> Leaf 2 (No) & Gate 4 (Yes)
    ax.plot([6.53, 6.00], [4.82, 4.82], color=C_BLUE, lw=1.5)
    _arrow(ax, (6.00, 4.82), (6.00, 2.38), color=C_BLUE, lw=1.5, ms=11.0)
    _card(ax, 6.00, 3.65, 1.90, 0.46, "否（单讲）", fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    _arrow(ax, (11.05, 4.35), (11.75, 3.80), color=C_GREEN, lw=1.5, ms=11.0)
    _card(ax, 12.15, 4.18, 0.78, 0.44, "是", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    # Gate 4 -> Leaf 3 (No) & Leaf 4 (Yes)
    _arrow(ax, (10.95, 2.90), (10.15, 2.38), color=C_GREEN, lw=1.5, ms=11.0)
    _card(ax, 8.35, 2.66, 2.15, 0.44, "否（自由位）", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    _arrow(ax, (13.20, 2.90), (13.75, 2.38), color=C_ORANGE, lw=1.5, ms=11.0)
    _card(ax, 14.88, 2.66, 2.05, 0.44, "是（固定座）", fc="white", ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.07, zorder=5)

    # Crisp conditional-AEC footnote aligned at bottom right
    ax.text(15.80, 0.24, "[…] = 节点②为“是”时启用", ha="right", va="center", fontsize=9.5, color=C_MUTED)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig109: Acoustic Camera Scan-Plane Geometry & Deconvolution Pipeline (Ch 12 §12.1–12.2)
# ---------------------------------------------------------------------------


def fig109_acoustic_camera_pipeline() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.15), gridspec_kw={"width_ratios": [1.04, 1.08]})
    fig.suptitle("声学相机扫描面几何与反卷积成像链路", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): 3D Spiral array (LEFT) + focal scan plane at z0 (RIGHT) ---
    ax = axes[0]
    ax.set_title("(a) 螺旋传声器阵与焦平面扫描几何", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(-1.75, 1.85)
    ax.set_ylim(-1.32, 1.50)
    ax.axis("off")

    proj = _ortho_projector((0.46, 0.80, 0.38))

    # Note: e_right points along -x for cam=(0.46, 0.80, 0.38), so x_arr=+0.95 puts array on LEFT and x_foc=-0.95 puts focal plane on RIGHT!
    x_arr, x_foc = 0.95, -0.95
    ang = np.linspace(0, 2 * np.pi, 100)
    disk_pts = np.array([proj((x_arr, 0.62 * np.cos(a), 0.62 * np.sin(a))) for a in ang])
    ax.add_patch(Polygon(disk_pts, closed=True, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.3, zorder=2))

    # Golden-angle spiral microphones (15 mics)
    golden = np.pi * (3.0 - np.sqrt(5.0))
    for k in range(15):
        r = 0.52 * np.sqrt((k + 0.5) / 15.0)
        th = k * golden
        px, py = proj((x_arr, r * np.cos(th), r * np.sin(th)))
        ax.scatter([px], [py], s=22, color=C_BLUE, edgecolor="white", lw=0.45, zorder=4)

    # Focal scan plane at x = x_foc (4x4 grid)
    g_vals = np.linspace(-0.72, 0.72, 5)
    corners = [proj((x_foc, y, z)) for y, z in ((-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72))]
    ax.add_patch(Polygon(corners, closed=True, facecolor=TINT_ORANGE, edgecolor=C_ORANGE, lw=1.35, alpha=0.55, zorder=2))
    for gv in g_vals:
        p1, p2 = proj((x_foc, gv, -0.72)), proj((x_foc, gv, 0.72))
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#C9A87C", lw=0.8, zorder=3)
        p3, p4 = proj((x_foc, -0.72, gv)), proj((x_foc, 0.72, gv))
        ax.plot([p3[0], p4[0]], [p3[1], p4[1]], color="#C9A87C", lw=0.8, zorder=3)

    # Two acoustic hot spots on scan plane
    hs1 = proj((x_foc, -0.32, 0.28))
    hs2 = proj((x_foc, 0.34, -0.26))
    for hs, r_glow in ((hs1, 0.14), (hs2, 0.11)):
        ax.add_patch(Circle(hs, r_glow, facecolor=C_RED, edgecolor="none", alpha=0.25, zorder=4))
        ax.scatter([hs[0]], [hs[1]], s=46, color=C_RED, edgecolor="white", lw=0.7, zorder=5)

    # Steering rays from spiral mics to hot spot 1
    c_arr = proj((x_arr, 0.0, 0.0))
    c_foc = proj((x_foc, 0.0, 0.0))
    for k_ray in (0, 6, 13):
        r = 0.52 * np.sqrt((k_ray + 0.5) / 15.0)
        th = k_ray * golden
        mp = proj((x_arr, r * np.cos(th), r * np.sin(th)))
        ax.plot([mp[0], hs1[0]], [mp[1], hs1[1]], color=C_BLUE, lw=0.85, ls="--", alpha=0.65, zorder=3)

    # Distance arrow z0
    p_z1 = proj((x_arr, 0.0, -0.92))
    p_z2 = proj((x_foc, 0.0, -0.92))
    _arrow(ax, p_z1, p_z2, color=C_MAIN, lw=1.35, style="<->", ms=10.0, zorder=5)
    ax.text(0.5 * (p_z1[0] + p_z2[0]), 0.5 * (p_z1[1] + p_z2[1]) - 0.19, "工作距离 $z_0$", ha="center", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    ax.text(c_arr[0], 1.15, "螺旋传声器阵\n($z = 0$)", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")
    ax.text(c_foc[0] + 0.06, 1.24, "焦平面扫描网格\n($z = z_0$)", ha="center", va="center", fontsize=9.6, color=C_ORANGE, fontweight="semibold")
    ax.annotate("聚焦格点 $\\vec{r}_j$", xy=hs1, xytext=(0.05, 0.62), fontsize=9.5, color=C_RED, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.05))

    # --- Panel (b): CSM -> Dirty Map -> Deconvolved Clean Map ---
    ax = axes[1]
    ax.set_title("(b) 频域互谱矩阵与反卷积成像链路", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 11.4)
    ax.set_ylim(0.0, 8.3)
    ax.axis("off")

    _card(ax, 2.42, 7.12, 4.55, 1.44, "① 互谱矩阵（CSM）\n$\\mathbf{C}=\\mathbb{E}[\\vec{x}\\vec{x}^H]$（可选 DR）", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.3, lw=1.35, radius=0.12)
    _card(ax, 8.98, 7.12, 4.55, 1.44, "② 脏图（DAS 扫描）\n$\\vec{b}=\\mathbf{P}\\vec{q}$（主瓣宽 · 含旁瓣）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.3, lw=1.35, radius=0.12)
    _card(ax, 2.42, 3.92, 4.55, 1.32, "阵列几何与导向矢量\n计算点扩散矩阵 $\\mathbf{P}$", fc=C_BG_CARD, ec=C_MUTED, tc=C_MAIN, fontsize=9.3, lw=1.15, ls="--", radius=0.12)
    _card(ax, 8.98, 3.92, 4.55, 1.48, "③ 反卷积求解器\nDAMAS（非负反演）\n或 CLEAN-SC（相干剥离）", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_MAIN, fontsize=9.3, lw=1.35, radius=0.12)
    _card(ax, 5.70, 1.15, 10.30, 1.46, "④ 清晰声源功率图 $\\vec{q}$（去旁瓣 · 分辨近距与弱声源）\n注：输出为空间能量分布图，而非时域增强语音波形", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.4, fontweight="semibold", lw=1.4, radius=0.12)

    _arrow(ax, (4.73, 7.12), (6.67, 7.12), color=C_MAIN, lw=1.5, ms=11.0)
    _arrow(ax, (9.32, 6.38), (9.32, 4.68), color=C_ORANGE, lw=1.5, ms=11.0)
    _arrow(ax, (3.45, 6.38), (7.65, 4.68), color=C_BLUE, lw=1.55, ms=11.0)
    ax.text(
        5.35,
        5.58,
        "相干剥离 (CLEAN-SC)",
        ha="center",
        va="center",
        fontsize=8.6,
        color=C_BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.94),
        zorder=6,
    )
    _arrow(ax, (4.73, 3.74), (6.67, 3.74), color=C_MUTED, lw=1.4, ls="--", ms=10.5)
    ax.text(5.70, 4.02, "理论 PSF\n(DAMAS)", ha="center", va="bottom", fontsize=8.4, color=C_MUTED, fontweight="semibold", linespacing=1.15, zorder=6)
    _arrow(ax, (8.98, 3.16), (7.25, 1.90), color=C_PURPLE, lw=1.55, ms=11.5)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.04, wspace=0.06)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig110: DAMAS Joint NNLS vs CLEAN-SC Coherent Stripping (Ch 12 §12.5–12.6)
# ---------------------------------------------------------------------------


def fig110_damas_vs_cleansc() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.05), gridspec_kw={"width_ratios": [1.0, 1.0]})
    fig.suptitle("反卷积对比：DAMAS 联合反演与 CLEAN-SC 相干剥离", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # Authentic 1D ULA near-field PSF & 2-source acoustic scene
    m_x = np.linspace(-0.22, 0.22, 12)
    z0 = 1.20
    k_wave = 2.0 * np.pi * 4000.0 / 343.0
    x_grid = np.linspace(-0.85, 0.85, 69)
    n_g = x_grid.size

    dist = np.sqrt((x_grid[None, :] - m_x[:, None]) ** 2 + z0**2)
    g_mat = np.exp(-1j * k_wave * dist) / np.sqrt(m_x.size)  # (M, Ng), unit-norm cols
    psf = np.abs(g_mat.conj().T @ g_mat) ** 2  # (Ng, Ng)

    idx1 = int(np.argmin(np.abs(x_grid - (-0.25))))
    idx2 = int(np.argmin(np.abs(x_grid - 0.25)))
    q_true = np.zeros(n_g)
    q_true[idx1] = 1.0
    q_true[idx2] = 0.08  # -11.0 dB weak source buried near -13 dB sidelobes

    csm = q_true[idx1] * np.outer(g_mat[:, idx1], g_mat[:, idx1].conj()) + q_true[idx2] * np.outer(g_mat[:, idx2], g_mat[:, idx2].conj())
    b_dirty = np.real(np.einsum("ij,ij->j", g_mat.conj(), csm @ g_mat))

    # Exact converged DAMAS NNLS via pure-NumPy Lawson-Hanson active-set solver
    passive = np.zeros(n_g, dtype=bool)
    q_damas = np.zeros(n_g)
    for _ in range(3 * n_g):
        grad = psf.T @ (b_dirty - psf @ q_damas)
        if np.all(passive) or float(np.max(np.where(~passive, grad, -np.inf))) <= 1e-10:
            break
        passive[int(np.argmax(np.where(~passive, grad, -np.inf)))] = True
        while True:
            s = np.zeros(n_g)
            s[passive] = np.linalg.lstsq(psf[:, passive], b_dirty, rcond=None)[0]
            if np.all(s[passive] > 0.0):
                q_damas = s
                break
            neg = passive & (s <= 0.0)
            alpha = float(np.min(q_damas[neg] / (q_damas[neg] - s[neg])))
            q_damas = q_damas + alpha * (s - q_damas)
            passive[q_damas <= 1e-12] = False

    # CLEAN-SC (2 coherent peeling rounds, exact Sijtsma formula)
    c_cur = csm.copy()
    q_clean = np.zeros(n_g)
    # Round 1
    j1 = int(np.argmax(b_dirty))
    p1_val = float(b_dirty[j1])
    h1 = (c_cur @ g_mat[:, j1]) / p1_val
    c_res1 = c_cur - p1_val * np.outer(h1, h1.conj())
    b_res1 = np.maximum(np.real(np.einsum("ij,ij->j", g_mat.conj(), c_res1 @ g_mat)), 0.0)
    q_clean[j1] += p1_val
    # Round 2
    j2 = int(np.argmax(b_res1))
    p2_val = float(b_res1[j2])
    q_clean[j2] += p2_val

    floor_db = -24.0
    to_db = lambda arr: 10.0 * np.log10(np.maximum(arr, 10.0 ** (floor_db / 10.0)))

    # --- Panel (a): Dirty map vs DAMAS joint NNLS ---
    ax = axes[0]
    ax.set_title("(a) DAMAS：联立非负方程联合反演", fontsize=FS_TITLE, pad=6)
    ax.plot(x_grid, to_db(b_dirty), color=C_BLUE, lw=1.85, label="DAS 脏图 $\\vec{b}$", zorder=3)
    nz_d = np.where(q_damas > 0.01)[0]
    ml, sl, _ = ax.stem(x_grid[nz_d], to_db(q_damas[nz_d]), bottom=floor_db, linefmt="-", markerfmt="o", basefmt=" ", label="DAMAS 联合反演 $\\vec{q}$")
    plt.setp(sl, color=C_RED, lw=2.2, zorder=5)
    plt.setp(ml, color=C_RED, ms=5.2, zorder=6)

    ax.annotate("强源 (0 dB)", xy=(-0.25, 0.2), xytext=(-0.80, 4.4), fontsize=9.4, color=C_RED, fontweight="semibold", ha="left", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.05))
    ax.annotate("弱源 (-11 dB)\n原被旁瓣淹没", xy=(0.25, -10.5), xytext=(0.20, -4.6), fontsize=9.3, color=C_RED, fontweight="semibold", ha="left", arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.05))

    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(floor_db, 8.5)
    ax.set_xlabel("扫描位置 $x$ (m)")
    ax.set_ylabel("归一化功率 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.0, borderpad=0.28)

    # --- Panel (b): CLEAN-SC coherent peeling ---
    ax = axes[1]
    ax.set_title("(b) CLEAN-SC：逐轮相干剥离显露弱源", fontsize=FS_TITLE, pad=6)
    ax.plot(x_grid, to_db(b_dirty), color="#9AA3AD", lw=1.35, ls=":", label="初始脏图", zorder=2)
    ax.plot(x_grid, to_db(b_res1), color=C_ORANGE, lw=1.9, label="第 1 轮剥离后残差", zorder=3)
    nz_c = np.where(q_clean > 0.01)[0]
    ml2, sl2, _ = ax.stem(x_grid[nz_c], to_db(q_clean[nz_c]), bottom=floor_db, linefmt="-", markerfmt="s", basefmt=" ", label="CLEAN-SC 清晰图")
    plt.setp(sl2, color=C_GREEN, lw=2.2, zorder=5)
    plt.setp(ml2, color=C_GREEN, ms=5.0, zorder=6)

    ax.annotate("第 1 轮剥离\n主峰及相干旁瓣", xy=(-0.25, 0.15), xytext=(-0.82, 2.4), fontsize=9.2, color=C_GREEN, fontweight="semibold", ha="left", arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.05))
    ax.annotate("第 1 轮残差中\n弱源清晰显露", xy=(0.25, -10.5), xytext=(0.14, -5.2), fontsize=9.2, color=C_ORANGE, fontweight="semibold", ha="left", arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.05))

    ax.set_xlim(-0.85, 0.85)
    ax.set_ylim(floor_db, 8.5)
    ax.set_xlabel("扫描位置 $x$ (m)")
    ax.set_ylabel("归一化功率 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=8.8, borderpad=0.26)

    fig.subplots_adjust(left=0.07, right=0.98, top=0.85, bottom=0.14, wspace=0.20)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig111: WASN Centralized Upload vs DANSE Compressed Broadcast (Ch 13 §13.1/13.9)
# ---------------------------------------------------------------------------


def fig111_wasn_danse_topology() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.15), gridspec_kw={"width_ratios": [1.0, 1.06]})
    fig.suptitle("分布式声学网络（WASN）与 DANSE 压缩广播拓扑", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Centralized raw upload ---
    ax = axes[0]
    ax.set_title("(a) 集中式原始回传（带宽瓶颈）", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    _card(ax, 5.0, 4.75, 2.50, 1.45, "融合中心\n(FC)\n全局 MWF", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.6, fontweight="semibold", lw=1.45, radius=0.14)
    nodes_a = [
        (5.0, 7.25, "节点 1 ($M_1$ 麦)"),
        (1.95, 2.55, "节点 2 ($M_2$ 麦)"),
        (8.05, 2.55, "节点 3 ($M_3$ 麦)"),
    ]
    for nx, ny, lbl in nodes_a:
        _card(ax, nx, ny, 2.75, 0.92, lbl, fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.3, radius=0.11)

    _arrow(ax, (5.0, 6.76), (5.0, 5.52), color=C_RED, lw=2.3, ms=12.0)
    _arrow(ax, (2.65, 3.04), (4.05, 4.02), color=C_RED, lw=2.3, ms=12.0)
    _arrow(ax, (7.35, 3.04), (5.95, 4.02), color=C_RED, lw=2.3, ms=12.0)

    ax.text(6.55, 6.22, "$M_1$ 路原始流", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(2.40, 4.00, "$M_2$ 路", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")
    ax.text(7.60, 4.00, "$M_3$ 路", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    _card(ax, 5.0, 0.85, 9.40, 1.15, "需回传全部 $\\Sigma_u M_u$ 路原始通道\n无线带宽与发射功耗随阵元数线性膨胀", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.10)

    # --- Panel (b): DANSE compressed peer-to-peer broadcast ---
    ax = axes[1]
    ax.set_title("(b) DANSE 压缩广播（省 $M_u/Q$ 倍带宽）", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.4)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    nodes_b = [
        (5.20, 6.95, "节点 1（本地压缩）\n$\\vec{z}_1 = \\mathbf{F}_1^H \\vec{x}_1$"),
        (1.92, 2.85, "节点 2（本地压缩）\n$\\vec{z}_2 = \\mathbf{F}_2^H \\vec{x}_2$"),
        (8.48, 2.85, "节点 3（本地压缩）\n$\\vec{z}_3 = \\mathbf{F}_3^H \\vec{x}_3$"),
    ]
    for nx, ny, lbl in nodes_b:
        _card(ax, nx, ny, 3.35, 1.32, lbl, fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.4, radius=0.12)

    _arrow(ax, (4.00, 6.25), (2.25, 3.55), color=C_GREEN, lw=1.7, style="<->", ms=10.5)
    _arrow(ax, (6.40, 6.25), (8.15, 3.55), color=C_GREEN, lw=1.7, style="<->", ms=10.5)
    _arrow(ax, (3.64, 2.85), (6.76, 2.85), color=C_GREEN, lw=1.7, style="<->", ms=10.5)

    _card(ax, 2.68, 5.44, 2.15, 0.54, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 7.72, 5.44, 2.15, 0.54, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 5.20, 2.85, 2.02, 0.54, "$Q$ 路压缩流", fc="white", ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.0, radius=0.08, zorder=5)
    _card(ax, 5.20, 4.26, 3.25, 1.00, "局部 + 压缩信号\n融合求全局 MWF", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.05, radius=0.10, zorder=4)

    _card(ax, 5.20, 0.85, 9.80, 1.15, "每节点仅广播 $Q$ 路流（$Q\\ll M_u$），节省 $M_u/Q$ 倍带宽\n迭代收敛后与集中式全局 MWF 最优解严格等价", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.05, radius=0.10)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.06)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig112: Distributed Three-Clock Timeline, SRO Drift & Packet-Loss Fallback (Ch 13 §13.13/13.15)
# ---------------------------------------------------------------------------


def fig112_distributed_three_clocks() -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9.2, 4.35))
    fig.suptitle("分布式三时钟节拍、SRO 相位漂移与丢包回退时间轴", fontsize=FS_SUP, fontweight="semibold", y=0.97)
    ax.set_xlim(0.0, 16.0)
    ax.set_ylim(0.0, 8.4)
    ax.axis("off")

    x0 = 3.25
    hop = 1.50
    n_frames = 8

    # Vertical dashed reference grid on local WOLA frame edges
    for k in range(n_frames + 1):
        xk = x0 + k * hop
        ax.plot([xk, xk], [1.05, 7.45], color=C_GRID, lw=0.85, ls=":", zorder=0)

    # --- Track 1: Local WOLA frame clock ---
    y1 = 6.75
    ax.text(1.52, y1, "时钟 1 · 本地\nWOLA 帧节拍", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_BLUE)
    for k in range(n_frames):
        xc = x0 + (k + 0.5) * hop
        _card(ax, xc, y1, hop - 0.10, 0.72, f"帧 $\\ell+{k}$" if k > 0 else "帧 $\\ell$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    # --- Track 2: Broadcast update arrival vs apply instant ---
    y2 = 4.78
    ax.text(1.52, y2, "时钟 2 · 广播\n更新与生效", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_ORANGE)
    ax.plot([x0, x0 + n_frames * hop], [y2, y2], color=C_BORDER, lw=1.6, zorder=1)

    t_upd = x0 + 1.38 * hop
    t_apply = x0 + 2.0 * hop
    _card(ax, t_upd, y2 + 0.66, 2.65, 0.54, "收到系数更新 $t_{\\mathrm{upd}}$", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07, zorder=4)
    _arrow(ax, (t_upd, y2 + 0.37), (t_upd, y2 + 0.05), color=C_ORANGE, lw=1.35, ms=9.5, zorder=5)
    ax.scatter([t_upd], [y2], s=48, color=C_ORANGE, zorder=6)

    # Cached wait window between arrival and next frame boundary
    ax.add_patch(Rectangle((t_upd, y2 - 0.14), t_apply - t_upd, 0.28, facecolor=TINT_ORANGE, edgecolor=C_ORANGE, lw=1.0, zorder=2))
    # Active cached-weight interval on Clock 2 starting at t_apply / l_eff
    ax.add_patch(Rectangle((t_apply, y2 - 0.12), x0 + n_frames * hop - t_apply, 0.24, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=0.95, zorder=2))

    _card(ax, t_apply + 2.55, y2 - 0.70, 5.10, 0.56, "帧边界生效 $t_{\\mathrm{apply}} / \\ell_{\\mathrm{eff}}$（避免帧内突变）", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=4)
    _arrow(ax, (t_apply + 0.65, y2 - 0.40), (t_apply, y2 - 0.06), color=C_GREEN, lw=1.35, ms=9.5, zorder=5)
    ax.scatter([t_apply], [y2], s=56, marker="D", color=C_GREEN, zorder=6)

    # Cached receive weights box anchored onto Clock 2's active span & pointing to t_apply / l_eff
    _card(ax, x0 + 5.10 * hop, y2 + 0.66, 3.70, 0.54, "缓存最新接收权重 $\\vec{h}_u$", fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.07, zorder=4)
    _arrow(ax, (x0 + 3.87 * hop, y2 + 0.42), (t_apply + 0.16, y2 + 0.08), color=C_BLUE, lw=1.3, ms=9.5, zorder=5)
    ax.plot([x0 + 5.10 * hop, x0 + 5.10 * hop], [y2 + 0.39, y2 + 0.12], color=C_BLUE, lw=1.1, ls="--", zorder=4)

    # --- Track 3: Async remote node SRO drift + packet-loss fallback + SRC re-alignment ---
    y3 = 2.22
    ax.text(1.52, y3, "时钟 3 · 远端\nSRO 与丢包", ha="center", va="center", fontsize=9.6, fontweight="semibold", color=C_PURPLE)

    drift_hop = hop * 1.058  # clearly visible SRO accumulation across frames 0..3
    for k in range(4):
        xs = x0 + k * drift_hop
        _card(ax, xs + 0.5 * (drift_hop - 0.10), y3, drift_hop - 0.10, 0.72, f"远端 {k}", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    # Re-aligned recovery frames 6 & 7 snapped cleanly onto local WOLA grid via SRC (inside right border!)
    for k in (6, 7):
        xc = x0 + (k + 0.5) * hop
        _card(ax, xc, y3, hop - 0.10, 0.72, f"恢复 {k}", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.07, zorder=3)

    # SRO drift callout on right edge of frame 3
    x_loc4 = x0 + 4.0 * hop
    x_rem4 = x0 + 4.0 * drift_hop
    _arrow(ax, (x_loc4 - 0.02, y3 + 0.56), (x_rem4 + 0.02, y3 + 0.56), color=C_PURPLE, lw=1.35, style="<->", ms=8.5, zorder=5)
    ax.text(0.5 * (x_loc4 + x_rem4), y3 + 0.86, "SRO 频偏累积 $\\Delta t = \\varepsilon t$", ha="center", va="center", fontsize=9.5, color=C_PURPLE, fontweight="semibold")

    # SRC re-alignment annotation cleanly above Recovery 6 & 7 pointing to aligned local boundary
    x_loc6 = x0 + 6.0 * hop
    ax.text(x0 + 7.0 * hop, y3 + 0.86, "经 SRC 重对齐后恢复", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    _arrow(ax, (x0 + 6.55 * hop, y3 + 0.68), (x_loc6 + 0.05, y3 + 0.39), color=C_GREEN, lw=1.3, ms=9.0, zorder=5)

    # Packet-loss gap spanning from drifted end of frame 3 to local re-alignment boundary x_loc6
    gap_l = x_rem4 - 0.02
    gap_r = x_loc6 - 0.06
    gap_w = gap_r - gap_l
    _card(ax, gap_l + gap_w / 2.0, y3, gap_w, 0.76, "丢包缺口（远端中断）", fc=TINT_RED, ec=C_RED, tc=C_RED, fontsize=9.5, fontweight="semibold", lw=1.35, ls="--", radius=0.08, zorder=4)
    _card(ax, gap_l + gap_w / 2.0, y3 - 0.96, 5.20, 0.58, "触发本地 MWF 回退（无阻塞平滑降级）", fc=TINT_GREEN, ec=C_GREEN, tc=C_GREEN, fontsize=9.5, fontweight="semibold", lw=1.25, radius=0.08, zorder=5)
    _arrow(ax, (gap_l + gap_w / 2.0, y3 - 0.40), (gap_l + gap_w / 2.0, y3 - 0.65), color=C_RED, lw=1.35, ms=9.5, zorder=5)

    # Bottom time axis arrow
    _arrow(ax, (x0, 0.55), (x0 + n_frames * hop + 0.35, 0.55), color=C_MAIN, lw=1.45, ms=11.0, zorder=4)
    ax.text(x0 + n_frames * hop + 0.10, 0.25, "时间 $t$", ha="right", va="center", fontsize=9.8, color=C_MAIN, fontweight="semibold")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.02)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig113: Wearable Own-Voice Anatomy & Head-Shadow BSM (Ch 14 §14.5/14.9)
# ---------------------------------------------------------------------------


def fig113_wearable_own_voice_anatomy() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.15), gridspec_kw={"width_ratios": [1.06, 1.00]})
    fig.suptitle("可穿戴微阵列声学解剖与跨模态自语音路径", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Side-profile glasses/TWS + occluded in-ear & bone VPU ---
    ax = axes[0]
    ax.set_title("(a) 气导外麦 vs 闭塞内麦与骨导 VPU", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.6)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    # Minimalist side-profile head silhouette (cleanly clear of all callouts)
    head_e = Ellipse((5.20, 4.95), width=4.45, height=4.45, facecolor=TINT_GRAY, edgecolor="#8A929B", lw=1.3, zorder=1)
    ax.add_patch(head_e)
    # Nose & mouth cues on left side of head
    ax.plot([3.00, 2.58, 2.98], [5.25, 4.78, 4.62], color="#8A929B", lw=1.35, zorder=2)
    ax.scatter([3.12], [4.00], s=36, color=C_ORANGE, zorder=4)
    ax.text(1.72, 3.92, "口部\n发声源", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    # Glasses frame + temple bar
    ax.add_patch(Rectangle((2.98, 5.26), 0.70, 0.55, facecolor=TINT_BLUE, edgecolor=C_BLUE, lw=1.4, zorder=3))
    ax.plot([3.68, 6.20], [5.54, 5.34], color=C_BLUE, lw=2.6, zorder=3)

    # External air-conduction mics on glasses/TWS
    ax.scatter([4.08, 5.32], [5.50, 5.40], s=55, color=C_BLUE, edgecolor="white", lw=0.8, zorder=5)
    ax.annotate("外置气导麦（宽带清晰）", xy=(4.70, 5.48), xytext=(5.25, 7.62), fontsize=9.5, color=C_BLUE, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.15))

    # Corcos wind turbulence waves hitting external mics
    for wy in (6.35, 5.98):
        wx = np.linspace(0.65, 2.55, 40)
        ax.plot(wx, wy + 0.10 * np.sin(5.0 * wx), color=C_RED, lw=1.35, zorder=4)
        _arrow(ax, (2.45, wy), (2.78, wy), color=C_RED, lw=1.25, ms=8.5, zorder=4)
    ax.text(1.55, 6.95, "Corcos 风噪\n冲击外麦", ha="center", va="center", fontsize=9.5, color=C_RED, fontweight="semibold")

    # Occluded ear canal mic + bone-conduction VPU
    ear_c = Ellipse((5.98, 4.60), width=0.90, height=1.20, facecolor="#EFECE6", edgecolor="#7D858E", lw=1.1, zorder=2)
    ax.add_patch(ear_c)
    ax.scatter([5.92], [4.70], s=58, marker="s", color=C_GREEN, edgecolor="white", lw=0.8, zorder=5)
    ax.scatter([5.78], [4.16], s=62, marker="D", color=C_PURPLE, edgecolor="white", lw=0.8, zorder=5)

    # Internal skull/jaw bone conduction path from mouth to in-ear/VPU
    _arrow(ax, (3.26, 4.04), (5.66, 4.18), color=C_PURPLE, lw=1.65, ls="--", rad=-0.20, ms=10.5, zorder=4)
    ax.text(5.22, 3.45, "颅骨 / 闭塞耳道\n自语音路径", ha="center", va="center", fontsize=8.8, color=C_PURPLE, fontweight="semibold")

    ax.annotate("耳道内麦\n(闭塞抗风)", xy=(6.02, 4.72), xytext=(8.85, 5.75), fontsize=9.5, color=C_GREEN, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.15))
    ax.annotate("骨导 VPU\n(低频极稳)", xy=(5.88, 4.16), xytext=(8.85, 3.55), fontsize=9.5, color=C_PURPLE, fontweight="semibold", ha="center", arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.15))

    _card(ax, 5.30, 1.00, 10.10, 1.35, "跨模态互补：外麦高频清晰但易受风噪干扰；\n内麦与 VPU 对风噪免疫，但高频 (>2 kHz) 自然滚降", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.10)

    # --- Panel (b): Top-down head-shadow diffraction & bilateral BSM ---
    ax = axes[1]
    ax.set_title("(b) 头部绕射声影与双耳 BSM 空间保留", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(-2.35, 2.35)
    ax.set_ylim(-2.15, 2.05)
    ax.set_aspect("equal")
    ax.axis("off")

    # Head circle (top-down, nose pointing up +y)
    ax.add_patch(Circle((0.0, 0.12), 0.88, facecolor=TINT_GRAY, edgecolor="#7F8790", lw=1.4, zorder=2))
    ax.add_patch(Polygon([(-0.17, 0.98), (0.0, 1.20), (0.17, 0.98)], closed=True, facecolor=TINT_GRAY, edgecolor="#7F8790", lw=1.2, zorder=2))
    ax.text(0.0, 0.14, "头颅\n$a\\approx 8.5$ cm", ha="center", va="center", fontsize=9.5, color=C_MUTED, fontweight="semibold", zorder=3)

    # Left and Right earbuds / wearable array nodes
    ax.scatter([-0.92, 0.92], [0.12, 0.12], s=75, color=C_GREEN, edgecolor="white", lw=0.9, zorder=5)
    # Subtle smart-glasses front frame arc connecting the 4 blue frame micro-mics
    frame_ang = np.deg2rad(np.linspace(26.0, 154.0, 60))
    ax.plot(0.91 * np.cos(frame_ang), 0.12 + 0.91 * np.sin(frame_ang), color=C_BLUE, lw=1.4, alpha=0.50, zorder=4)
    ax.scatter([-0.80, -0.56, 0.56, 0.80], [0.55, 0.82, 0.82, 0.55], s=36, color=C_BLUE, edgecolor="white", lw=0.6, zorder=5)
    ax.annotate(
        "镜框微麦\n(M=4)",
        xy=(-0.81, 0.55),
        xytext=(-1.78, 0.34),
        fontsize=9.5,
        color=C_BLUE,
        fontweight="semibold",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.15),
        zorder=6,
    )
    ax.text(-1.38, -0.46, "左耳 L\n(近耳)", ha="center", va="center", fontsize=9.5, color=C_GREEN, fontweight="semibold")
    ax.text(1.40, -0.46, "右耳 R\n(头影区)", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    # Incident plane waves from upper-left (-60 deg), shifted slightly up to leave crisp room for frame-mic callout
    for shift in (-0.36, 0.0, 0.36):
        p_s = (-2.05 + 0.30 * shift, 1.48 - 0.50 * shift)
        p_e = (-1.18 + 0.30 * shift, 0.98 - 0.50 * shift)
        _arrow(ax, p_s, p_e, color=C_BLUE, lw=1.45, ms=9.5, zorder=4)
    ax.text(-1.55, 1.80, "入射声波", ha="center", va="center", fontsize=9.6, color=C_BLUE, fontweight="semibold")

    # Diffracted path curving smoothly above nose to contralateral right ear
    _arrow(ax, (-0.75, 1.00), (1.06, 0.36), color=C_ORANGE, lw=1.6, ls="--", rad=-0.62, ms=10.5, zorder=4)
    ax.text(1.36, 1.48, "高频头影衰减\nILD + 延时 ITD", ha="center", va="center", fontsize=9.5, color=C_ORANGE, fontweight="semibold")

    _card(ax, 0.0, -1.638, 4.45, 0.691, "双耳信号匹配（BSM）\n增强同时保真左/右耳 ITD 与 ILD", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.1, radius=0.052)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.05)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig114: Hear-Through Dual Physical Paths & Comb Filtering (Ch 14 §14.10)
# ---------------------------------------------------------------------------


def fig114_hear_through_leakage_path() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.05), gridspec_kw={"width_ratios": [1.08, 1.02]})
    fig.suptitle("通透模式（Hear-Through）物理双路径与梳状滤波成因", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Ear-canal cutaway showing passive leakage + delayed active DSP ---
    ax = axes[0]
    ax.set_title("(a) 耳道双路径物理叠加模型", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 11.0)
    ax.set_ylim(0.0, 8.0)
    ax.axis("off")

    # Ear canal outer walls
    ax.plot([2.55, 9.45], [6.65, 6.65], color="#8E969F", lw=2.2, zorder=1)
    ax.plot([2.55, 9.45], [2.15, 2.15], color="#8E969F", lw=2.2, zorder=1)
    ax.add_patch(Rectangle((2.55, 2.15), 6.90, 4.50, facecolor="#FBF8F3", edgecolor="none", zorder=0))

    # External sound source on left
    _card(ax, 1.15, 4.40, 1.90, 1.50, "外界声\n$s(t)$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=10.0, fontweight="semibold", lw=1.35, radius=0.12)

    # Earbud shell + eartip sitting in canal
    _card(ax, 5.40, 4.15, 5.32, 3.25, "", fc=TINT_GRAY, ec="#6A737D", lw=1.35, radius=0.22, zorder=2)
    ax.text(5.40, 5.42, "耳塞壳体与硅胶耳套", ha="center", va="center", fontsize=9.5, color=C_MUTED, fontweight="semibold", zorder=3)

    # Upper passive acoustic leakage path (bypassing DSP with ~0 delay)
    ax.plot([2.12, 2.90, 8.20], [4.95, 6.20, 6.20], color=C_ORANGE, lw=2.0, ls="--", zorder=4)
    _arrow(ax, (8.18, 6.20), (8.98, 4.72), color=C_ORANGE, lw=2.0, ls="--", ms=11.0, zorder=4)
    _card(ax, 5.55, 7.22, 5.30, 0.72, "直达漏声路径 $g_{\\mathrm{leak}}$（近零延迟）", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_ORANGE, fontsize=9.5, fontweight="semibold", lw=1.1, radius=0.09, zorder=5)

    # Lower active DSP path inside earbud (clean arrow spacing)
    _card(ax, 3.24, 3.88, 0.88, 1.08, "外麦", fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08, zorder=4)
    _card(ax, 5.26, 3.88, 2.52, 1.18, "DSP 链\n$g_{\\mathrm{ht}} e^{-\\mathrm{j}2\\pi f\\tau_{\\mathrm{proc}}}$", fc=TINT_BLUE, ec=C_BLUE, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.2, radius=0.08, zorder=4)
    _card(ax, 7.36, 3.88, 1.18, 1.08, "扬声器", fc="white", ec=C_BLUE, tc=C_BLUE, fontsize=9.5, fontweight="semibold", lw=1.15, radius=0.08, zorder=4)
    _arrow(ax, (2.12, 4.02), (2.78, 3.88), color=C_BLUE, lw=1.55, ms=9.5, zorder=4)
    _arrow(ax, (3.70, 3.88), (3.98, 3.88), color=C_BLUE, lw=1.45, ms=8.5, zorder=4)
    _arrow(ax, (6.54, 3.88), (6.75, 3.88), color=C_BLUE, lw=1.45, ms=8.5, zorder=4)
    _arrow(ax, (7.97, 3.88), (8.80, 4.30), color=C_BLUE, lw=1.9, ms=11.0, zorder=4)

    # Eardrum & summing junction on right
    ax.plot([9.62, 9.28], [6.45, 2.35], color=C_RED, lw=3.0, zorder=4)
    ax.add_patch(Circle((9.08, 4.45), 0.34, facecolor="white", edgecolor=C_RED, lw=1.45, zorder=5))
    ax.text(9.08, 4.45, "+", ha="center", va="center", fontsize=12.0, color=C_RED, fontweight="semibold", zorder=6)
    ax.text(10.28, 4.45, "鼓膜\n叠加", ha="center", va="center", fontsize=9.6, color=C_RED, fontweight="semibold")

    _card(ax, 5.50, 0.92, 10.40, 0.92, "鼓膜声压：$Y(f) = \\left(g_{\\mathrm{leak}} + g_{\\mathrm{ht}} e^{-\\mathrm{j}2\\pi f\\tau_{\\mathrm{proc}}}\\right)S(f)$", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.10)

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
        xytext=(1.42, -18.8),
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
    ax.set_ylim(-23.5, 13.4)
    ax.set_xlabel("频率 $f$ (kHz)")
    ax.set_ylabel("鼓膜合成幅频响应 (dB)")
    ax.grid(True)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5, borderpad=0.26)

    fig.subplots_adjust(left=0.01, right=0.98, top=0.85, bottom=0.14, wspace=0.17)
    return _finalize(fig)


# ---------------------------------------------------------------------------
# fig115: Target Speaker Extraction (TSE) & Multi-Talker Architectures (Ch 15 §15.1–15.2/15.7)
# ---------------------------------------------------------------------------


def fig115_tse_multitalker_architectures() -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.30), gridspec_kw={"width_ratios": [1.02, 1.08]})
    fig.suptitle("条件目标提取（TSE）与多说话人会议前端架构对比", fontsize=FS_SUP, fontweight="semibold", y=0.98)

    # --- Panel (a): Clue-conditioned TSE with FiLM + target-activity gate ---
    ax = axes[0]
    ax.set_title("(a) 线索条件目标提取（FiLM + 存在门控）", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.6)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    # Main audio path (top row)
    _card(ax, 1.05, 6.35, 1.75, 1.25, "多麦混合\n$\\mathbf{X}$", fc=TINT_BLUE, ec=C_BLUE, tc=C_BLUE, fontsize=9.6, fontweight="semibold", lw=1.3, radius=0.10)
    _card(ax, 3.35, 6.35, 2.00, 1.25, "声学编码器\n特征 $\\mathbf{H}$", fc="white", ec=C_BLUE, tc=C_MAIN, fontsize=9.5, lw=1.25, radius=0.10)
    _card(ax, 6.32, 6.35, 3.04, 1.32, "FiLM 条件调制\n$\\vec{\\gamma}(\\vec{e})\\odot\\mathbf{H}+\\vec{\\beta}(\\vec{e})$", fc=TINT_PURPLE, ec=C_PURPLE, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.35, radius=0.10)
    _card(ax, 9.32, 6.35, 2.02, 1.25, "解码器\n初估 $\\tilde{\\vec{s}}$", fc="white", ec=C_GREEN, tc=C_MAIN, fontsize=9.5, lw=1.25, radius=0.10)

    _arrow(ax, (1.95, 6.35), (2.33, 6.35), color=C_MAIN, lw=1.4, ms=9.5)
    _arrow(ax, (4.38, 6.35), (4.78, 6.35), color=C_MAIN, lw=1.4, ms=9.5)
    _arrow(ax, (7.87, 6.35), (8.28, 6.35), color=C_MAIN, lw=1.4, ms=9.5)

    # Clue encoding branch (lower row)
    _card(ax, 2.08, 2.65, 3.80, 1.75, "目标注册线索（多模态）\n声纹 · DOA 方向\n唇动视频 · 距离气泡", fc=TINT_ORANGE, ec=C_ORANGE, tc=C_MAIN, fontsize=9.5, lw=1.3, radius=0.11)
    _card(ax, 5.58, 2.65, 2.22, 1.28, "线索编码器\n条件向量 $\\vec{e}$", fc="white", ec=C_PURPLE, tc=C_PURPLE, fontsize=9.5, fontweight="semibold", lw=1.3, radius=0.10)
    _card(ax, 8.88, 2.65, 2.95, 1.58, "目标存在门控 $g_{\\mathrm{act}}$\n缺席置零防泄漏\n输出目标 $\\hat{\\vec{s}}$", fc=TINT_GREEN, ec=C_GREEN, tc=C_MAIN, fontsize=9.5, fontweight="semibold", lw=1.35, radius=0.11)

    _arrow(ax, (4.00, 2.65), (4.45, 2.65), color=C_ORANGE, lw=1.4, ms=9.5)
    _arrow(ax, (5.85, 3.32), (6.26, 5.65), color=C_PURPLE, lw=1.55, ms=10.5)
    _arrow(ax, (6.72, 2.65), (7.38, 2.65), color=C_PURPLE, lw=1.45, ls="--", ms=10.0)
    _arrow(ax, (9.25, 5.70), (9.05, 3.47), color=C_GREEN, lw=1.55, ms=10.5)

    _card(ax, 5.30, 0.72, 10.15, 0.78, "已知线索锁定唯一目标，绕开盲分离的通道排列模糊", fc=C_BG_CARD, ec=C_BORDER, tc=C_MAIN, fontsize=9.5, lw=1.0, radius=0.09)

    # --- Panel (b): Multi-talker meeting paradigms comparison ---
    ax = axes[1]
    ax.set_title("(b) 多说话人会议三大前端范式对比", fontsize=FS_TITLE, pad=6)
    ax.set_xlim(0.0, 10.8)
    ax.set_ylim(0.0, 8.2)
    ax.axis("off")

    rows = [
        (6.75, "级联：TS-VAD → GSS → ASR", TINT_BLUE, C_BLUE, ["TS-VAD\n活动日志", "GSS\n空域波束", "单人 ASR\n逐人转写"], "模块可解释 · 需多麦"),
        (4.15, "串行输出：SOT（端到端）", TINT_ORANGE, C_ORANGE, ["多通道\n声学编码", "单模型解码\n[A] <sc> [B]", "隐式拆分\n多路文本"], "简洁 · 重度重叠易漏"),
        (1.55, "目标条件：DiCoW", TINT_GREEN, C_GREEN, ["日志帧级\n目标标签", "条件门控\nFDDT 调制", "Whisper\n目标转写"], "日志门控复用大模型"),
    ]
    for yc, head, fc, ec, steps, note in rows:
        _card(ax, 5.40, yc, 10.40, 2.28, "", fc=fc, ec=ec, lw=1.35, radius=0.14, zorder=1)
        ax.text(0.45, yc + 0.84, head, ha="left", va="center", fontsize=9.6, color=ec, fontweight="semibold", zorder=3)
        xs = [1.95, 5.40, 8.85]
        for k, (sx, st) in enumerate(zip(xs, steps)):
            _card(ax, sx, yc - 0.10, 2.72, 1.02, st, fc="white", ec=ec, tc=C_MAIN, fontsize=9.5, lw=1.05, radius=0.08, zorder=3)
            if k < 2:
                _arrow(ax, (sx + 1.38, yc - 0.10), (xs[k + 1] - 1.38, yc - 0.10), color=ec, lw=1.35, ms=9.5, zorder=4)
        ax.text(10.35, yc + 0.84, note, ha="right", va="center", fontsize=9.5, color=C_MUTED, zorder=3)

    fig.subplots_adjust(left=0.01, right=0.99, top=0.85, bottom=0.03, wspace=0.06)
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


def _optimize_png_palette(path: Path, metadata: dict[str, str], dpi: int = 150) -> None:
    """Losslessly quantize flat academic diagrams to 256-color PNG with full metadata."""
    from PIL import Image, PngImagePlugin

    with Image.open(path) as img:
        rgb = img.convert("RGB")
        quantized = rgb.quantize(
            colors=256,
            method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE,
        )
    pnginfo = PngImagePlugin.PngInfo()
    for key, val in metadata.items():
        pnginfo.add_text(str(key), str(val))
    quantized.save(
        path,
        format="PNG",
        pnginfo=pnginfo,
        dpi=(dpi, dpi),
        optimize=True,
        compress_level=9,
    )


def save_all(out_dir: Path | None = None, dpi: int = 150) -> list[Path]:
    """Render and save all 14 conceptual diagrams in Part 2."""
    apply_style()
    target_dir = Path(out_dir) if out_dir is not None else Path(__file__).resolve().parent.parent / "figures"
    target_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    unpatched_savefig = matplotlib.figure.Figure.savefig.__module__ == "matplotlib.figure"
    saved: list[Path] = []
    for filename, builder in FIGURE_FUNCS:
        fig = builder()
        dest = target_dir / filename
        metadata = {
            "FigureFilename": filename,
            "SourceScript": "scripts/concept_figures_part2.py",
            "SourceScriptDigest": digest,
        }
        fig.savefig(
            dest,
            dpi=dpi,
            bbox_inches="tight",
            facecolor="white",
            metadata=metadata,
            pil_kwargs={"optimize": True, "compress_level": 9},
        )
        if unpatched_savefig:
            _optimize_png_palette(dest, metadata, dpi=dpi)
        os.chmod(dest, 0o644)
        plt.close(fig)
        size_kib = dest.stat().st_size / 1024.0
        print(f"  {filename:42s}  {size_kib:6.1f} KiB")
        saved.append(dest)
    return saved


if __name__ == "__main__":
    print("[concept_figures_part2] Generating fig102–fig115 ...")
    save_all()
