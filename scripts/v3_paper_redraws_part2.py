# -*- coding: utf-8 -*-
"""v3.0 Native Bilingual Paper Architecture & Evidence Redraws — Part 2 (fig273–fig282).

Covers Chapters 06–09 with 10 faithful, publication-grade bilingual paper redraws
rendered in the unified warm-paper academic visual style (``scripts/plot_style.py``):

- fig273_nkf_aec_and_metaaf_arch.png     (Ch06: NKF-AEC 5.3K + Meta-AF)
- fig274_deepvqe_alignblock_ccm_arch.png (Ch06: DeepVQE / DeepVQE-S, A3 independent redraw)
- fig275_echofree_and_vstfnlms_arch.png  (Ch06: EchoFree 278K + VS-TF NLMS 253K)
- fig276_sgmse_and_storm_arch.png        (Ch07: SGMSE+ OU-SDE + StoRM 2-stage)
- fig277_sbve_and_streamfm_arch.png      (Ch07: SB-VE Bridge + Stream.FM dual-axis Cache_k)
- fig278_convtasnet_mossformer2_arch.png (Ch08: Conv-TasNet + MossFormer2, A3 independent redraw)
- fig279_tflocoformer_and_tiger_arch.png (Ch08: TF-Locoformer + TIGER efficiency comparison)
- fig280_arraydps_uniarraydps_arch.png   (Ch08: ArrayDPS / Uni-ArrayDPS posterior sampling)
- fig281_icodoa_and_attndpf_arch.png     (Ch09: icoDOA 5-chart SO(3) + Attn-DPF)
- fig282_roamasd_and_roboheard_arch.png  (Ch09: ROAM-ASD memory tracking + RoboHEARD)

Usage (from repository root):
    .venv/bin/python scripts/v3_paper_redraws_part2.py --lang both
    .venv/bin/python scripts/v3_paper_redraws_part2.py --only fig274,fig277 --lang zh
    .venv/bin/python scripts/v3_paper_redraws_part2.py --check
    .venv/bin/python scripts/v3_paper_redraws_part2.py --list
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import matplotlib.ticker as mticker
import numpy as np
from PIL import Image

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        FigureLayoutError,
        GREEN,
        GRID,
        INK,
        LINESTYLES,
        MARKERS,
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
        check_figure_text_collisions,
        place_top_legend,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        FigureLayoutError,
        GREEN,
        GRID,
        INK,
        LINESTYLES,
        MARKERS,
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
        check_figure_text_collisions,
        place_top_legend,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Constants & quality gates
# ---------------------------------------------------------------------------
DPI = 200
FIG_W = 8.9  # saved width with pad_inches=0.10 stays ~9.0–9.2 in (within 8.8–9.4 in & <= 9.5 in)
MAX_SIZE_KIB = 180.0
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"
SOURCE_SCRIPT_REL = "scripts/v3_paper_redraws_part2.py"

# Font hierarchy (at FIG_W=8.9 in, A4 scale = 6.5/8.9 = 0.7303 -> 9.6 pt * 0.7303 = 7.01 >= 7.0 pt)
FS_SUP = 13.0
FS_SEC = 10.6
FS_BOX = 9.7
FS_SMALL = 9.6

_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)
_MATH_SPAN_RE = re.compile(r"\$[^$]*\$")
_BARE_SUB_SUP_RE = re.compile(
    r"(?:[A-Za-z\u0370-\u03ff0-9]_(?:\{[^}]+\}|[A-Za-z0-9]+)"
    r"|[A-Za-z\u0370-\u03ff0-9\)]\^(?:\{[^}]+\}|-?[A-Za-z0-9]+)"
    r"|\{[A-Za-z0-9_]+\})"
)
_FIG_NUM_TOKEN_RE = re.compile(r"^fig\d+$")


# ---------------------------------------------------------------------------
# Clean geometric diagram primitives (strict Gate A–E safe)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class BoxRef:
    x0: float
    y0: float
    x1: float
    y1: float

    @property
    def cx(self) -> float:
        return 0.5 * (self.x0 + self.x1)

    @property
    def cy(self) -> float:
        return 0.5 * (self.y0 + self.y1)

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        return self.y1 - self.y0

    @property
    def left(self) -> tuple[float, float]:
        return (self.x0, self.cy)

    @property
    def right(self) -> tuple[float, float]:
        return (self.x1, self.cy)

    @property
    def top(self) -> tuple[float, float]:
        return (self.cx, self.y1)

    @property
    def bottom(self) -> tuple[float, float]:
        return (self.cx, self.y0)


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _setup_canvas_ax(ax: plt.Axes, xlim: tuple[float, float], ylim: tuple[float, float]) -> None:
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    ax.set_facecolor(PAPER_BG)


def _draw_group(
    ax: plt.Axes,
    x0: float,
    y0: float,
    w: float,
    h: float,
    *,
    title: str = "",
    ec: str = BORDER,
    fc: str = AXES_BG,
    ls: str = "-",
    lw: float = 1.15,
    title_color: str = INK,
    rounding: float = 1.2,
    zorder: float = 1.0,
) -> BoxRef:
    """Draw a clean rounded container card with an optional header strip."""
    patch = FancyBboxPatch(
        (x0, y0),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linestyle=ls,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)
    if title:
        ax.text(
            x0 + 1.3,
            y0 + h - 1.15,
            title,
            ha="left",
            va="top",
            fontsize=FS_SEC,
            fontweight="semibold",
            color=title_color,
            zorder=zorder + 1.0,
        )
    return BoxRef(x0, y0, x0 + w, y0 + h)


def _box(
    ax: plt.Axes,
    x0: float,
    y0: float,
    w: float,
    h: float,
    text: str,
    *,
    fc: str = TINT_BLUE,
    ec: str = BLUE,
    tc: str = INK,
    lw: float = 1.15,
    ls: str = "-",
    fs: float = FS_BOX,
    fw: str = "normal",
    linespacing: float = 1.22,
    rounding: float = 0.85,
    zorder: float = 3.0,
) -> BoxRef:
    """Draw a crisp rounded node box with centered multi-line text."""
    patch = FancyBboxPatch(
        (x0, y0),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    ax.text(
        x0 + 0.5 * w,
        y0 + 0.5 * h,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        fontweight=fw,
        color=tc,
        linespacing=linespacing,
        zorder=zorder + 1.0,
    )
    return BoxRef(x0, y0, x0 + w, y0 + h)


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.35,
    ls: str = "-",
    style: str = "-|>",
    rad: float = 0.0,
    ms: float = 10.5,
    zorder: float = 5.0,
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        p0,
        p1,
        arrowstyle=style,
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        mutation_scale=ms,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _ortho_arrow(
    ax: plt.Axes,
    pts: list[tuple[float, float]],
    *,
    color: str = CHARCOAL,
    lw: float = 1.35,
    ls: str = "-",
    ms: float = 10.5,
    zorder: float = 5.0,
) -> None:
    """Draw a clean orthogonal polyline ending with a crisp arrowhead."""
    if len(pts) < 2:
        return
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=zorder)
    _arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ls=ls, ms=ms, zorder=zorder)


def _tag_label(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    *,
    color: str = INK,
    fc: str = PAPER_BG,
    ec: str = "none",
    fs: float = FS_SMALL,
    fw: str = "normal",
    ha: str = "center",
    va: str = "center",
    pad: float = 0.16,
    zorder: float = 7.0,
) -> mtext.Text:
    """Opaque-backed small annotation that never trips Gate B against lines/arrows."""
    return ax.text(
        x,
        y,
        text,
        ha=ha,
        va=va,
        fontsize=fs,
        fontweight=fw,
        color=color,
        zorder=zorder,
        bbox={
            "boxstyle": f"round,pad={pad},rounding_size=0.18",
            "facecolor": fc,
            "edgecolor": ec,
            "linewidth": 0.7 if ec != "none" else 0.0,
            "alpha": 0.97,
        },
    )


def _add_credit_footer(fig: matplotlib.figure.Figure, text: str, y: float = 0.012) -> None:
    fig.text(
        0.5,
        y,
        text,
        ha="center",
        va="bottom",
        fontsize=FS_SMALL,
        color=MUTED,
        style="italic",
    )


def _clean_plot_ax(ax: plt.Axes, grid: bool = True) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=FS_SMALL)
    if grid:
        ax.grid(True, linestyle="--", linewidth=0.7, color=GRID, alpha=0.85)


# ===========================================================================
# fig273: NKF-AEC (5.3K) & Meta-AF Architecture Comparison (Ch06)
# ===========================================================================
def build_fig273(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 5.95), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "神经自适应回声消除双范式：NKF-AEC（5.3K）与 Meta-AF 架构对照",
            "Neural Adaptive AEC Paradigms: NKF-AEC (5.3K) vs. Meta-AF",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 62.0))

    # --- Top Panel (a): NKF-AEC ---
    _draw_group(
        ax,
        0.5,
        31.5,
        99.0,
        30.0,
        title=_t(
            lang,
            "(a) NKF-AEC：跨频共享 5.3K 复数 GRU 预测卡尔曼增益（FFT=1024, Hop=256, L=4）",
            "(a) NKF-AEC: Freq-Shared 5.3K Complex GRU Kalman Gain (FFT=1024, Hop=256, L=4)",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    b_in = _box(
        ax,
        2.0,
        44.5,
        14.0,
        10.5,
        _t(
            lang,
            "逐频物理输入\n$D_{m,k}$, $\\mathbf{x}_{m,k}\\in\\mathbb{C}^4$\n$e=D-\\mathbf{x}^\\top\\hat{\\mathbf{h}}_{m-1}$",
            "Per-Bin Input\n$D_{m,k}$, $\\mathbf{x}_{m,k}\\in\\mathbb{C}^4$\n$e=D-\\mathbf{x}^\\top\\hat{\\mathbf{h}}_{m-1}$",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )

    # KGNet dashed container
    _draw_group(
        ax,
        18.2,
        41.0,
        55.0,
        15.8,
        title=_t(
            lang,
            "KGNet（513 频点折叠入批共享权重 · 仅 5.3K 实参数）",
            "KGNet (513 Bins Folded into Batch · Shared 5.3K Real Params)",
        ),
        ec=PURPLE,
        fc=TINT_PURPLE,
        ls="--",
        title_color=PURPLE,
        zorder=1.5,
    )

    b_feat = _box(
        ax,
        19.5,
        42.6,
        14.5,
        9.2,
        _t(
            lang,
            "9 维复特征拼接\n$[\\mathbf{x},\\Delta\\hat{\\mathbf{h}},e]$\n$[B\\cdot 513, 1, 9]$",
            "9-D Complex Feat\n$[\\mathbf{x},\\Delta\\hat{\\mathbf{h}},e]$\n$[B\\cdot 513, 1, 9]$",
        ),
        fc=AXES_BG,
        ec=PURPLE,
    )
    b_gru = _box(
        ax,
        36.2,
        42.6,
        21.0,
        9.2,
        _t(
            lang,
            "ComplexFC($9\\to 18$)+PReLU\n2×ComplexGRU($H=18$)\n$H=L^2+2$ 覆盖协方差自由度",
            "ComplexFC($9\\to 18$)+PReLU\n2×ComplexGRU($H=18$)\n$H=L^2+2$ tracks cov. DoF",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    b_fc = _box(
        ax,
        59.4,
        42.6,
        12.6,
        9.2,
        _t(
            lang,
            "ComplexFC\n$18\\to 18\\to 4$\n增益 $\\mathbf{k}_{m,k}\\in\\mathbb{C}^4$",
            "ComplexFC\n$18\\to 18\\to 4$\nGain $\\mathbf{k}_{m,k}\\in\\mathbb{C}^4$",
        ),
        fc=AXES_BG,
        ec=PURPLE,
    )

    b_upd = _box(
        ax,
        76.0,
        44.5,
        22.0,
        10.5,
        _t(
            lang,
            "闭环线性权重更新与输出\n$\\hat{\\mathbf{h}}_{m,k}=\\hat{\\mathbf{h}}_{m-1,k}+\\mathbf{k}_{m,k}e_{m,k}$\n先验残差 $e_{m,k}\\to$ iSTFT",
            "Closed-Loop Weight Update\n$\\hat{\\mathbf{h}}_{m,k}=\\hat{\\mathbf{h}}_{m-1,k}+\\mathbf{k}_{m,k}e_{m,k}$\nResidual $e_{m,k}\\to$ iSTFT",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
    )

    _arrow(ax, (b_in.x1, 47.2), (b_feat.x0, 47.2), color=CHARCOAL)
    _arrow(ax, (b_feat.x1, 47.2), (b_gru.x0, 47.2), color=PURPLE)
    _arrow(ax, (b_gru.x1, 47.2), (b_fc.x0, 47.2), color=PURPLE)
    _arrow(ax, (b_fc.x1, 47.2), (b_upd.x0, 47.2), color=GREEN)

    # Feedback arrow from weight update back to per-bin input
    _ortho_arrow(
        ax,
        [(b_upd.cx, b_upd.y0), (b_upd.cx, 38.6), (b_in.cx, 38.6), (b_in.cx, b_in.y0)],
        color=BLUE,
        ls="--",
    )
    _tag_label(
        ax,
        48.0,
        38.6,
        _t(
            lang,
            "滞后一帧回馈 $\\hat{\\mathbf{h}}_{m-1,k}$ 与 $\\Delta\\hat{\\mathbf{h}}$（双讲自动软刹车 / 路径突变快速重收敛）",
            "1-frame feedback $\\hat{\\mathbf{h}}_{m-1,k}, \\Delta\\hat{\\mathbf{h}}$ (soft double-talk brake & fast EPC reconvergence)",
        ),
        color=BLUE,
        fc=AXES_BG,
    )

    # Bottom SRAM ledger strip in Panel (a)
    _box(
        ax,
        2.0,
        32.7,
        96.0,
        3.9,
        _t(
            lang,
            "端侧账本：总缓存 176.3 KiB（h 16 + x 16 + GRU 144.3 KiB）｜算法延迟 64 ms｜CPU RTF 0.09｜需后置 RES 抑非线性",
            "Edge Ledger: 176.3 KiB Cache (h 16 + x 16 + GRU 144.3) | 64 ms delay | CPU RTF 0.09 | Needs Post-RES",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
        rounding=0.5,
    )

    # --- Bottom Panel (b): Meta-AF ---
    _draw_group(
        ax,
        0.5,
        0.5,
        99.0,
        29.2,
        title=_t(
            lang,
            "(b) Meta-AF：可微 PBFDAF 物理线性层 + 跨频共享 fGRU 元学习步长更新（Learning-to-Optimize）",
            "(b) Meta-AF: Differentiable PBFDAF Linear Layer + Freq-Shared fGRU Meta-Optimizer",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )

    m_in = _box(
        ax,
        2.0,
        12.8,
        15.5,
        9.4,
        _t(
            lang,
            "分块频域输入\n参考 $X_t$, 麦 $D_t$\n$\\mathbf{W}_t\\in\\mathbb{C}^{P\\times K}$",
            "Block STFT Input\nRef $X_t$, Mic $D_t$\n$\\mathbf{W}_t\\in\\mathbb{C}^{P\\times K}$",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    m_lin = _box(
        ax,
        20.0,
        12.8,
        24.6,
        9.4,
        _t(
            lang,
            "可微 PBFDAF 线性滤波\n$\\hat{Y}_t=\\Sigma_p\\, W_{t,p}\\odot X_{t-p}$\n$E_t=D_t-\\hat{Y}_t$（零语音伪影）",
            "Diff. PBFDAF Linear Conv\n$\\hat{Y}_t=\\Sigma_p\\, W_{t,p}\\odot X_{t-p}$\n$E_t=D_t-\\hat{Y}_t$ (artifact-free)",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    m_grad = _box(
        ax,
        47.1,
        12.8,
        20.4,
        9.4,
        _t(
            lang,
            "物理瞬时梯度特征\n$\\nabla_t=-X_t^*\\odot E_t$\n频域功率归一化预处理",
            "Physical Instant Gradient\n$\\nabla_t=-X_t^*\\odot E_t$\nPower-normalized feature",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    m_os = _box(
        ax,
        70.5,
        12.8,
        27.5,
        9.4,
        _t(
            lang,
            "Overlap-Save 线性约束更新\n$\\mathbf{W}_{t+1}=\\mathrm{OS}(\\mathbf{W}_t+\\Delta\\mathbf{W}_t)$\n延迟 8–16 ms｜通吃 AEC/WPE/BF",
            "Overlap-Save Projection\n$\\mathbf{W}_{t+1}=\\mathrm{OS}(\\mathbf{W}_t+\\Delta\\mathbf{W}_t)$\n8–16 ms delay | AEC/WPE/BF",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
    )

    m_meta = _box(
        ax,
        35.5,
        1.7,
        34.0,
        8.4,
        _t(
            lang,
            "跨频共享元优化器 fGRU $g_\\theta$\n$(\\Delta\\mathbf{W}_t, h_{t+1}) = \\mathrm{fGRU}_\\theta([\\nabla_t, X_t, E_t], h_t)$\nTBPTT 多块展开（支持纯自监督或有监督训练）",
            "Freq-Shared Meta-Optimizer fGRU $g_\\theta$\n$(\\Delta\\mathbf{W}_t, h_{t+1}) = \\mathrm{fGRU}_\\theta([\\nabla_t, X_t, E_t], h_t)$\nTBPTT unrolled (self- or supervised training)",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )

    _arrow(ax, m_in.right, m_lin.left, color=CHARCOAL)
    _arrow(ax, m_lin.right, m_grad.left, color=BLUE)
    _arrow(ax, m_grad.right, m_os.left, color=BLUE)

    # Grad -> fGRU -> OS update
    _ortho_arrow(
        ax,
        [(m_grad.cx, m_grad.y0), (m_grad.cx, m_meta.y1)],
        color=PURPLE,
    )
    _ortho_arrow(
        ax,
        [(m_meta.x1, m_meta.cy), (m_os.cx, m_meta.cy), (m_os.cx, m_os.y0)],
        color=PURPLE,
    )
    _tag_label(
        ax,
        78.5,
        5.9,
        _t(lang, "输出步长 $\\Delta\\mathbf{W}_t$", "Step $\\Delta\\mathbf{W}_t$"),
        color=PURPLE,
        fc=AXES_BG,
    )

    # Feedback W_{t+1} -> PBFDAF
    _ortho_arrow(
        ax,
        [(m_os.cx, m_os.y1), (m_os.cx, 24.4), (m_lin.cx, 24.4), (m_lin.cx, m_lin.y1)],
        color=GREEN,
        ls="--",
    )
    _tag_label(
        ax,
        58.5,
        24.4,
        _t(lang, "在线递归状态 $\\mathbf{W}_{t+1}$ 驱动下一块滤波", "Online weight $\\mathbf{W}_{t+1}$ for next block"),
        color=GREEN,
        fc=AXES_BG,
    )

    # Also feed X_t, E_t from linear block to fGRU
    _ortho_arrow(
        ax,
        [(m_lin.cx, m_lin.y0), (m_lin.cx, m_meta.cy), (m_meta.x0, m_meta.cy)],
        color=CHARCOAL,
        ls=":",
    )
    _tag_label(
        ax,
        24.0,
        5.9,
        _t(lang, "输入 $X_t, E_t$", "Feed $X_t, E_t$"),
        color=CHARCOAL,
        fc=AXES_BG,
    )

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Yang et al., 2022 (arXiv:2207.11388, Figs. 1–2) 与 Casebeer et al., 2023 (arXiv:2204.11942)",
            "Redrawn after Yang et al., 2022 (arXiv:2207.11388, Figs. 1–2) & Casebeer et al., 2023 (arXiv:2204.11942)",
        ),
    )
    return fig


# ===========================================================================
# fig274: DeepVQE / DeepVQE-S AlignBlock & CCM Architecture (Ch06, A3 redraw)
# ===========================================================================
def build_fig274(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 5.95), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "DeepVQE / DeepVQE-S：双分支编码、1 s AlignBlock 软对齐与 3×3 因果 CCM",
            "DeepVQE / DeepVQE-S: Dual Encoders, 1 s AlignBlock & 3×3 Causal CCM",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 62.0))

    # --- Top Panel (a): Full End-to-End Architecture ---
    _draw_group(
        ax,
        0.5,
        24.5,
        99.0,
        37.0,
        title=_t(
            lang,
            "(a) 端到端联合 AEC + 降噪 + 去混响流式架构（16 kHz, 20 ms 窗 / 10 ms 帧移, 总算法延迟 20 ms）",
            "(a) End-to-End Joint AEC + NS + Dereverb Pipeline (16 kHz, 20 ms win / 10 ms hop, 20 ms alg. delay)",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    # Top Mic branch
    mic_in = _box(
        ax,
        2.0,
        43.5,
        12.5,
        9.2,
        _t(lang, "近端麦 STFT\n$X_{\\mathrm{mic}}$\n$[B,2,257,T]$", "Mic STFT\n$X_{\\mathrm{mic}}$\n$[B,2,257,T]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    mic_e12 = _box(
        ax,
        16.8,
        43.5,
        12.5,
        9.2,
        _t(lang, "Mic Enc 1–2\n残差下采样\n$2\\to 64\\to 128$", "Mic Enc 1–2\nRes Downsample\n$2\\to 64\\to 128$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    cat_box = _box(
        ax,
        32.2,
        43.5,
        12.6,
        9.2,
        _t(lang, "通道拼接融合\n$[X_{\\mathrm{mic},2},$\n$X_{\\mathrm{far,align}}]$", "Channel Concat\n$[X_{\\mathrm{mic},2},$\n$X_{\\mathrm{far,align}}]$"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    mic_e35 = _box(
        ax,
        47.0,
        43.5,
        11.2,
        9.2,
        _t(lang, "Mic Enc 3–5\n3 级下采样\n(128 ch)", "Mic Enc 3–5\n3-Stage Down\n(128 ch)"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    gru_box = _box(
        ax,
        60.3,
        43.5,
        10.5,
        9.2,
        _t(lang, "瓶颈层\n因果 GRU\n状态缓存", "Bottleneck\nCausal GRU\nState Cache"),
        fc=TINT_AMBER,
        ec=AMBER,
    )
    dec_box = _box(
        ax,
        72.9,
        43.5,
        11.5,
        9.2,
        _t(lang, "5 级残差解码\n+ U-Net 跳连\n输出 9 核", "5-Stage Dec\n+ Skip Conns\n9-tap Kernels"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    ccm_box = _box(
        ax,
        86.5,
        43.5,
        11.7,
        9.2,
        _t(lang, "3×3 因果 CCM\n复数卷积掩码\n$\\to$ iSTFT $\\hat{s}$", "3×3 CCM\nComplex Mask\n$\\to$ iSTFT $\\hat{s}$"),
        fc=TINT_GREEN,
        ec=GREEN,
    )

    # Bottom Far branch + AlignBlock
    far_in = _box(
        ax,
        2.0,
        26.5,
        12.0,
        9.6,
        _t(lang, "远端参考 STFT\n$X_{\\mathrm{far}}$\n$[B,2,257,T]$", "Far-End STFT\n$X_{\\mathrm{far}}$\n$[B,2,257,T]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    far_e12 = _box(
        ax,
        16.0,
        26.5,
        12.5,
        9.6,
        _t(lang, "Far Enc 1–2\n2 级下采样\n$2\\to 32\\to 128$", "Far Enc 1–2\n2-Stage Down\n$2\\to 32\\to 128$"),
        fc=TINT_RED,
        ec=RED,
    )
    align_box = _box(
        ax,
        30.5,
        26.5,
        32.5,
        9.6,
        _t(
            lang,
            "Cross-Attention AlignBlock（软对齐）\n检索 $d\\in[0, 99]$（1 s 缓存）$\\to \\alpha(t,d)$\n取代易崩互相关延迟估，抗滞后跳变",
            "Cross-Attention AlignBlock (Soft Align)\nLag $d\\in[0, 99]$ (1 s cache) $\\to \\alpha(t,d)$\nReplaces brittle GCC delay estimator",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )
    skip_note = _box(
        ax,
        65.0,
        26.5,
        33.2,
        9.6,
        _t(
            lang,
            "流式显式状态缓存（严守因果）\n• 远端 KV 队列 $[1,C',F_2,d_{\\max}]$ (1 s)\n• GRU 状态 + 过去 2 帧 $X_{\\mathrm{mic}}$ (CCM)",
            "Streaming Explicit Caches (Causal)\n• Far KV queue $[1,C',F_2,d_{\\max}]$ (1 s)\n• GRU state + past 2 frames $X_{\\mathrm{mic}}$",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # Arrows in Panel (a)
    _arrow(ax, mic_in.right, mic_e12.left, color=CHARCOAL)
    _arrow(ax, mic_e12.right, cat_box.left, color=BLUE)
    _arrow(ax, cat_box.right, mic_e35.left, color=BLUE)
    _arrow(ax, mic_e35.right, gru_box.left, color=BLUE)
    _arrow(ax, gru_box.right, dec_box.left, color=AMBER)
    _arrow(ax, dec_box.right, ccm_box.left, color=GREEN)

    _arrow(ax, far_in.right, far_e12.left, color=CHARCOAL)
    _arrow(ax, far_e12.right, align_box.left, color=RED)

    # Query from Mic Enc 1-2 down to AlignBlock
    _ortho_arrow(
        ax,
        [(mic_e12.cx + 2.0, mic_e12.y0), (mic_e12.cx + 2.0, 39.8), (align_box.x0 + 4.0, 39.8), (align_box.x0 + 4.0, align_box.y1)],
        color=BLUE,
        ls="--",
    )
    _tag_label(ax, 27.0, 39.8, "Query $Q(t)$", color=BLUE, fc=AXES_BG)

    # Aligned far output up to Concat
    _ortho_arrow(
        ax,
        [(align_box.x0 + 11.0, align_box.y1), (align_box.x0 + 11.0, cat_box.y0)],
        color=PURPLE,
    )
    _tag_label(ax, 49.5, 39.8, "$X_{\\mathrm{far,align}}(t)$", color=PURPLE, fc=AXES_BG)

    # Direct raw X_mic skip to CCM along top edge
    _ortho_arrow(
        ax,
        [(mic_in.cx, mic_in.y1), (mic_in.cx, 55.2), (ccm_box.cx, 55.2), (ccm_box.cx, ccm_box.y1)],
        color=GREEN,
        ls="--",
    )
    _tag_label(
        ax,
        50.0,
        55.2,
        _t(lang, "原始复谱滑窗 $X_{\\mathrm{mic}}(f\\pm 1, t-2..t)$ 直连 3×3 因果 CCM", "Raw STFT window $X_{\\mathrm{mic}}(f\\pm 1, t-2..t)$ to 3×3 CCM"),
        color=GREEN,
        fc=AXES_BG,
    )

    # --- Bottom Left Panel (b): AlignBlock Detail ---
    _draw_group(
        ax,
        0.5,
        0.5,
        48.5,
        22.4,
        title=_t(
            lang,
            "(b) AlignBlock 交叉注意力软滞后对齐机理",
            "(b) AlignBlock Cross-Attention Soft Lag Alignment",
        ),
        ec=PURPLE,
        fc=AXES_BG,
        title_color=PURPLE,
    )
    _box(
        ax,
        1.8,
        10.5,
        45.9,
        8.6,
        _t(
            lang,
            "1×1 投影 $Q(t), K(t-d)$，沿滞后 $d\\in[0, d_{\\max}-1]$ 打分：\n"
            "$\\alpha(t,d)=\\mathrm{softmax}_d(\\langle Q(t),K(t-d)\\rangle/\\sqrt{d_k})$\n"
            "$X_{\\mathrm{far,align}}(t)=\\Sigma_{d}\\,\\alpha(t,d)\\,X_{\\mathrm{far}}(t-d)$",
            "1×1 Conv yields $Q(t), K(t-d)$ over $d\\in[0, d_{\\max}-1]$:\n"
            "$\\alpha(t,d)=\\mathrm{softmax}_d(\\langle Q(t),K(t-d)\\rangle/\\sqrt{d_k})$\n"
            "$X_{\\mathrm{far,align}}(t)=\\Sigma_{d}\\,\\alpha(t,d)\\,X_{\\mathrm{far}}(t-d)$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
    )
    _box(
        ax,
        2.0,
        2.0,
        45.5,
        7.0,
        _t(
            lang,
            "工程优势：多路径直达+早反射滞后可同时获得软权重；\n若蓝牙/硬件缓冲延迟突破 $d_{\\max}=1.0\\,\\mathrm{s}$ 则触发对齐边界失效。",
            "Key win: soft weights capture multi-path lags & jitter;\nbreaks only when hardware delay exceeds $d_{\\max}=1.0\\,\\mathrm{s}$.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # --- Bottom Right Panel (c): CCM & Full vs S Ledger ---
    _draw_group(
        ax,
        50.8,
        0.5,
        48.7,
        22.4,
        title=_t(
            lang,
            "(c) 3×3 因果 CCM 方程与 Full / S 两档实测账本",
            "(c) 3×3 Causal CCM & Full vs. S Benchmark Ledger",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )
    _box(
        ax,
        52.3,
        11.2,
        45.7,
        7.9,
        _t(
            lang,
            "$\\hat{S}(f,t)=\\Sigma_{\\Delta f=-1}^{1}\\Sigma_{\\Delta t=0}^{2} M_{\\mathrm{ccm}}(f,t,\\Delta f,\\Delta t)\\,X_{\\mathrm{mic}}(f+\\Delta f, t-\\Delta t)$\n单网络时频复数短时多帧滤波：联合吸收回声拖尾与早混响",
            "$\\hat{S}(f,t)=\\Sigma_{\\Delta f=-1}^{1}\\Sigma_{\\Delta t=0}^{2} M_{\\mathrm{ccm}}(f,t,\\Delta f,\\Delta t)\\,X_{\\mathrm{mic}}(f+\\Delta f, t-\\Delta t)$\nJoint causal 3×3 T-F filtering unifies AEC, NS & dereverb",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
        linespacing=1.42,
    )
    _box(
        ax,
        52.3,
        2.0,
        22.0,
        7.7,
        _t(
            lang,
            "Full DeepVQE\n参数 7.5M｜3.66 ms/帧\nRTF ≈ 0.366 (i7 CPU)",
            "Full DeepVQE\n7.5M params | 3.66 ms/fr\nRTF ≈ 0.366 (i7 CPU)",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    _box(
        ax,
        75.9,
        2.0,
        22.1,
        7.7,
        _t(
            lang,
            "DeepVQE-S（Teams 生产）\n0.59M｜0.14 ms (RTF 0.014)\nICASSP23 盲测 0.821",
            "DeepVQE-S (Teams Prod.)\n0.59M | 0.14 ms (RTF 0.014)\nICASSP23 blind: 0.821",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
        fw="semibold",
    )

    _add_credit_footer(
        fig,
        _t(
            lang,
            "依据 Indenbom et al., 2023 (arXiv:2306.03177, Figs. 1–2) 公开拓扑独立重绘（A3 合规）",
            "Redrawn independently after Indenbom et al., 2023 (arXiv:2306.03177, Figs. 1–2)",
        ),
    )
    return fig


# ===========================================================================
# fig275: EchoFree (278K) & VS-TF NLMS Constrained Hybrid (Ch06)
# ===========================================================================
def build_fig275(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 5.95), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "2025–2026 超轻量混合 AEC：EchoFree（278K）与 VS-TF NLMS 约束递归框架",
            "Ultra-Lightweight Hybrid AEC (2025–2026): EchoFree (278K) vs. VS-TF NLMS",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 62.0))

    # --- Top Panel (a): EchoFree ---
    _draw_group(
        ax,
        0.5,
        32.5,
        99.0,
        29.0,
        title=_t(
            lang,
            "(a) EchoFree（2025）：Bark 频带 278K / 30 MMACs/s 轻量混合 + 两阶段 SSL 教师蒸馏",
            "(a) EchoFree (2025): Bark-Band 278K / 30 MMACs/s Hybrid + 2-Stage SSL Distillation",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    e1 = _box(
        ax,
        2.0,
        46.5,
        15.0,
        9.4,
        _t(lang, "麦 $d[n]$ + 远端 $x[n]$\n轻量线性滤波前端\n输出残差 $e[n]$", "Mic $d[n]$ + Far $x[n]$\nLight Linear Frontend\nResidual $e[n]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    e2 = _box(
        ax,
        20.0,
        46.5,
        16.5,
        9.4,
        _t(lang, "STFT $\\to$ Bark 频带\n按人耳临界带压缩\n大幅压扁频率通道", "STFT $\\to$ Bark Bands\nPerceptual band warp\nShrinks freq. width"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    e3 = _box(
        ax,
        39.5,
        46.5,
        22.5,
        9.4,
        _t(lang, "极简因果 Bark U-Net 后滤\n仅 278K 参数 / 30 MMACs/s\n严格因果 ≤ 20 ms 通信预算", "Causal Bark U-Net RES\n278K params / 30 MMACs/s\nStrict causal ≤ 20 ms budget"),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
    )
    e4 = _box(
        ax,
        65.0,
        46.5,
        15.5,
        9.4,
        _t(lang, "频带增益恢复\n+ 复谱重建 iSTFT\n纯净输出 $\\hat{s}[n]$", "Band Gain Restore\n+ Complex iSTFT\nClean output $\\hat{s}[n]$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    e_bench = _box(
        ax,
        83.0,
        46.5,
        15.0,
        9.4,
        _t(lang, "实测帕累托优势\n不到 DeepVQE-S\n半数参数逼近评分", "Pareto Highlight\n< 50% of DeepVQE-S\nparams, near MOS"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )

    # Training-only SSL teacher box
    e_ssl = _box(
        ax,
        4.0,
        34.2,
        92.0,
        8.2,
        _t(
            lang,
            "仅训练期启用（推理剥离 · 零额外开销）：两阶段自监督学习（SSL）特征蒸馏\n"
            "冻结预训练语音 SSL 教师（WavLM 风格中间层）$\\to$ 强迫 278K 学生保住人声清晰度与自然度",
            "Training-Only (Stripped at Inference · Zero Cost): 2-Stage SSL Feature Distillation\n"
            "Frozen speech SSL teacher (WavLM-like layers) guides 278K student to preserve speech naturalness",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        ls="--",
        fs=FS_SMALL,
    )

    _arrow(ax, e1.right, e2.left, color=CHARCOAL)
    _arrow(ax, e2.right, e3.left, color=BLUE)
    _arrow(ax, e3.right, e4.left, color=GREEN)
    _arrow(ax, e4.right, e_bench.left, color=AMBER, ls=":")
    _arrow(ax, (e3.cx, e_ssl.y1), (e3.cx, e3.y0), color=PURPLE, ls="--")
    _tag_label(ax, 60.5, 44.3, _t(lang, "感知蒸馏 $\\mathcal{L}_{\\mathrm{SSL}}$", "Distill $\\mathcal{L}_{\\mathrm{SSL}}$"), color=PURPLE, fc=AXES_BG)

    # --- Bottom Panel (b): VS-TF NLMS Constrained Recursive Framework ---
    _draw_group(
        ax,
        0.5,
        0.5,
        99.0,
        30.2,
        title=_t(
            lang,
            "(b) VS-TF NLMS 约束递归混合框架（IWAENC 2026, 约 253K）：单网控制滤波器 + 显式线性上界",
            "(b) VS-TF NLMS Constrained Recursive Hybrid (IWAENC 2026, ~253K): Unified Control + Bound",
        ),
        ec=RED,
        fc=AXES_BG,
        title_color=RED,
    )

    v_lin = _box(
        ax,
        2.0,
        14.2,
        23.5,
        9.6,
        _t(
            lang,
            "可微变步长频域 NLMS ($L$ 抽头)\n$E_t=D_t-\\Sigma_l\\, W_{t-1,l}^* X_{t-l}$\n$W_t=\\alpha W_{t-1}+\\mu X_t E_t^*/(\\|X_t\\|^2+\\varepsilon)$",
            "Diff. VS-TF NLMS ($L$-tap)\n$E_t=D_t-\\Sigma_l\\, W_{t-1,l}^* X_{t-l}$\n$W_t=\\alpha W_{t-1}+\\mu X_t E_t^*/(\\|X_t\\|^2+\\varepsilon)$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    v_net = _box(
        ax,
        28.3,
        14.2,
        22.4,
        9.6,
        _t(
            lang,
            "多输出轻量因果网 (约 253K)\n输入 $[D_t, X_t, E_t]$\n因果卷积 + 轻量循环核\n(算法延迟 ≤ 20 ms)",
            "Multi-Head Net (~253K)\nIn: $[D_t, X_t, E_t]$\nCausal Conv + Light RNN\n(Alg. delay ≤ 20 ms)",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )
    v_h1 = _box(
        ax,
        53.6,
        19.6,
        20.4,
        4.2,
        _t(lang, "控制头 1/2：$\\mu(t,f),\\,\\alpha(t,f)$", "Ctrl Heads: $\\mu(t,f),\\,\\alpha(t,f)$"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )
    v_h3 = _box(
        ax,
        53.6,
        14.2,
        20.4,
        4.4,
        _t(lang, "增强头 3：残余复掩码 $M_{\\mathrm{res}}$", "Enh Head 3: Mask $M_{\\mathrm{res}}$"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    v_out = _box(
        ax,
        76.8,
        14.2,
        21.2,
        9.6,
        _t(
            lang,
            "非线性残余精修输出\n$\\hat{S}_t = M_{\\mathrm{res}}(t,f)\\odot E_t(f)$\n$\\to$ iSTFT $\\hat{s}[n]$",
            "Nonlinear Post-Refine\n$\\hat{S}_t = M_{\\mathrm{res}}(t,f)\\odot E_t(f)$\n$\\to$ iSTFT $\\hat{s}[n]$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    # Explicit upper-bound constraint box at bottom
    v_loss = _box(
        ax,
        2.0,
        1.8,
        96.0,
        9.4,
        _t(
            lang,
            "破解递归联训发散核心 —— 显式线性上界约束损失（Constrained Recursive Training）：\n"
            "$\\mathcal{L}_{\\mathrm{total}} = \\mathcal{L}_{\\mathrm{enh}}(\\hat{S}, S) + \\lambda_{\\mathrm{con}} \\cdot \\max(0,\\; \\mathcal{L}_{\\mathrm{lin}}(E, S_{\\mathrm{lin}}) - \\tau_{\\mathrm{ub}})$\n"
            "强迫线性残差 $E_t$ 误差不超阈值 $\\tau_{\\mathrm{ub}}$，禁止 TBPTT 梯度放弃线性滤波而将全负担推给后置网络。",
            "Stabilizing Recursive Joint Training — Explicit Linear Upper-Bound Constraint:\n"
            "$\\mathcal{L}_{\\mathrm{total}} = \\mathcal{L}_{\\mathrm{enh}}(\\hat{S}, S) + \\lambda_{\\mathrm{con}} \\cdot \\max(0,\\; \\mathcal{L}_{\\mathrm{lin}}(E, S_{\\mathrm{lin}}) - \\tau_{\\mathrm{ub}})$\n"
            "Forces linear residual $E_t$ below bound $\\tau_{\\mathrm{ub}}$, stopping TBPTT from collapsing linear AEC.",
        ),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
    )

    _arrow(ax, v_lin.right, v_net.left, color=BLUE)
    _arrow(ax, (v_net.x1, 21.7), v_h1.left, color=AMBER)
    _arrow(ax, (v_net.x1, 16.4), v_h3.left, color=GREEN)
    _arrow(ax, v_h3.right, (v_out.x0, 16.4), color=GREEN)

    # Control feedback from v_h1 back to v_lin
    _ortho_arrow(
        ax,
        [(v_h1.cx, v_h1.y1), (v_h1.cx, 25.8), (v_lin.cx, 25.8), (v_lin.cx, v_lin.y1)],
        color=AMBER,
        ls="--",
    )
    _tag_label(
        ax,
        39.0,
        25.8,
        _t(lang, "闭环注入变步长 $\\mu(t,f)$ 与遗忘因子 $\\alpha(t,f)$", "Closed-loop step $\\mu(t,f)$ & forgetting $\\alpha(t,f)$"),
        color=AMBER,
        fc=AXES_BG,
    )

    # Linear residual skip to output & loss
    _ortho_arrow(
        ax,
        [(v_lin.cx, v_lin.y0), (v_lin.cx, v_loss.y1)],
        color=RED,
        ls="--",
    )
    _tag_label(ax, 23.0, 12.7, _t(lang, "约束 $E_t$ 误差 $\\leq \\tau_{\\mathrm{ub}}$", "Bound $E_t \\leq \\tau_{\\mathrm{ub}}$"), color=RED, fc=AXES_BG)
    _ortho_arrow(
        ax,
        [(v_out.cx, v_out.y0), (v_out.cx, v_loss.y1)],
        color=RED,
        ls="--",
    )
    _tag_label(ax, 81.0, 12.7, _t(lang, "主损失 $\\mathcal{L}_{\\mathrm{enh}}(\\hat{S},S)$", "Main $\\mathcal{L}_{\\mathrm{enh}}(\\hat{S},S)$"), color=RED, fc=AXES_BG)

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Li et al., 2025 (EchoFree, arXiv:2508.06271) 与 Zhang et al., IWAENC 2026 (arXiv:2610.09655)",
            "Redrawn after Li et al., 2025 (EchoFree, arXiv:2508.06271) & Zhang et al., IWAENC 2026 (arXiv:2610.09655)",
        ),
    )
    return fig


# ===========================================================================
# fig276: SGMSE+ OU-SDE & StoRM Two-Stage Regeneration (Ch07)
# ===========================================================================
def build_fig276(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "复 STFT 生成式去混响演进：SGMSE+ 均值回归扩散 vs. StoRM 两阶段抗幻觉",
            "Complex STFT Generative Dereverberation: SGMSE+ OU-SDE vs. StoRM",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    # Top row: SGMSE+ diagram (full width)
    ax_top = fig.add_axes([0.012, 0.515, 0.976, 0.415])
    _setup_canvas_ax(ax_top, (0.0, 100.0), (0.0, 32.0))

    _draw_group(
        ax_top,
        0.5,
        0.5,
        99.0,
        31.0,
        title=_t(
            lang,
            "(a) SGMSE+（65M 复数 NCSN++）：OUVE-SDE 均值漂向观测 $y$ + Predictor-Corrector 逆向采样",
            "(a) SGMSE+ (65M Complex NCSN++): OUVE-SDE Drift to Obs. $y$ + Predictor-Corrector Sampling",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    s1 = _box(
        ax_top,
        2.0,
        14.2,
        23.5,
        11.8,
        _t(
            lang,
            "前向 OUVE-SDE 解析扰动\n$\\mu_t = e^{-\\gamma t}x_0 + (1-e^{-\\gamma t})y$\n$x_t = \\mu_t + \\sigma(t)z$ ($\\gamma=1.5$)\n$\\sigma_{\\min}=0.05,\\;\\sigma_{\\max}=0.5$",
            "Forward OUVE-SDE Kernel\n$\\mu_t = e^{-\\gamma t}x_0 + (1-e^{-\\gamma t})y$\n$x_t = \\mu_t + \\sigma(t)z$ ($\\gamma=1.5$)\n$\\sigma_{\\min}=0.05,\\;\\sigma_{\\max}=0.5$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    s2 = _box(
        ax_top,
        28.5,
        14.2,
        23.5,
        11.8,
        _t(
            lang,
            "65M 复数 NCSN++ 分数网\n拼接 $[x_t, y]$: $[B, 4, 256, T]$\n+ 时间步 $t$ 嵌入\nDSM 损失拟合 $s_\\theta\\approx -z/\\sigma(t)$",
            "65M Complex NCSN++ Score\nConcat $[x_t, y]$: $[B, 4, 256, T]$\n+ Time embedding $t$\nDSM loss: $s_\\theta\\approx -z/\\sigma(t)$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )
    s3 = _box(
        ax_top,
        55.0,
        14.2,
        21.0,
        11.8,
        _t(
            lang,
            "逆向 PC 采样（30–50 步）\n起点 $x_T\\sim\\mathcal{N}_{\\mathbb{C}}(y, \\sigma_T^2 I)$\nEuler 预测 + Langevin 校正\n总计 60–100 NFE $\\to$ iSTFT",
            "Reverse PC (30–50 steps)\nInit $x_T\\sim\\mathcal{N}_{\\mathbb{C}}(y, \\sigma_T^2 I)$\nEuler Pred + Langevin Corr\n60–100 NFE $\\to$ iSTFT",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    s4 = _box(
        ax_top,
        78.5,
        14.2,
        19.5,
        11.8,
        _t(
            lang,
            "SGMSE+ 失效边界\n• $t=1$ 留先验失配\n• 强混响易音素幻觉\n• 相位漂移 SI-SDR 低",
            "SGMSE+ Failure Mode\n• Prior mismatch at $t=1$\n• Phoneme hallucination\n• Phase drift lowers SDR",
        ),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
    )

    _arrow(ax_top, s1.right, s2.left, color=BLUE)
    _arrow(ax_top, s2.right, s3.left, color=PURPLE)
    _arrow(ax_top, s3.right, s4.left, color=RED, ls="--")

    _box(
        ax_top,
        2.0,
        2.3,
        96.0,
        9.4,
        _t(
            lang,
            "逆向 SDE：$\\mathrm{d}x_t = [-\\gamma(y-x_t) - g(t)^2 s_\\theta(x_t, y, t)]\\,\\mathrm{d}t + g(t)\\,\\mathrm{d}\\bar{\\mathbf{w}}$\n"
            "EARS-Reverb：PESQ 1.48 $\\to$ 3.03, WER 25% $\\to$ 9%；WSJ0-REVERB：PESQ 2.35, SI-SDR 2.4 dB（离线 RTF > 1）。",
            "Reverse SDE: $\\mathrm{d}x_t = [-\\gamma(y-x_t) - g(t)^2 s_\\theta(x_t, y, t)]\\,\\mathrm{d}t + g(t)\\,\\mathrm{d}\\bar{\\mathbf{w}}$\n"
            "EARS-Reverb: PESQ 1.48 $\\to$ 3.03, WER 25% $\\to$ 9%; WSJ0-REVERB: PESQ 2.35, SI-SDR 2.4 dB (offline RTF > 1).",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # Bottom row: Left = StoRM architecture (66%), Right = WSJ0-REVERB bar chart (30%)
    ax_bot = fig.add_axes([0.012, 0.055, 0.655, 0.440])
    _setup_canvas_ax(ax_bot, (0.0, 68.0), (0.0, 34.0))

    _draw_group(
        ax_bot,
        0.5,
        0.5,
        67.0,
        33.0,
        title=_t(
            lang,
            "(b) StoRM：Stage 1 判别先验锚定 + Stage 2 条件扩散精修",
            "(b) StoRM: Stage 1 Discriminative Anchor + Stage 2 Diffusion",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )

    t1 = _box(
        ax_bot,
        2.0,
        15.8,
        11.2,
        11.5,
        _t(lang, "混响谱 $y$\n$[B,2,$\n$256,T]$", "Reverb $y$\n$[B,2,$\n$256,T]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    t2 = _box(
        ax_bot,
        15.4,
        15.8,
        19.5,
        11.5,
        _t(
            lang,
            "Stage 1 判别预测 $D_\\phi$\nNCSN++M (27.8M)\n剥除大部混响拖尾\n锚定 $\\hat{x}=D_\\phi(y)$",
            "Stage 1 Predictor $D_\\phi$\nNCSN++M (27.8M)\nStrips reverb tail\nAnchor $\\hat{x}=D_\\phi(y)$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    t3 = _box(
        ax_bot,
        37.6,
        15.8,
        28.4,
        11.5,
        _t(
            lang,
            "Stage 2 条件扩散 $s_\\theta$ (27.8M)\n起点 $x_T\\sim\\mathcal{N}_{\\mathbb{C}}(\\hat{x},\\sigma_T^2 I)$\n输入 $[x_t, \\hat{x}, y]$: $[B,6,256,T]$\n50 步修补高频闷糊 $\\to$ iSTFT",
            "Stage 2 Diffusion $s_\\theta$ (27.8M)\nInit $x_T\\sim\\mathcal{N}_{\\mathbb{C}}(\\hat{x},\\sigma_T^2 I)$\nIn $[x_t, \\hat{x}, y]$: $[B,6,256,T]$\n50 steps restore highs $\\to$ iSTFT",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
        fw="semibold",
    )

    _arrow(ax_bot, t1.right, t2.left, color=CHARCOAL)
    _arrow(ax_bot, t2.right, t3.left, color=BLUE)
    # Bypass y to Stage 2
    _ortho_arrow(
        ax_bot,
        [(t1.cx, t1.y0), (t1.cx, 12.2), (t3.cx, 12.2), (t3.cx, t3.y0)],
        color=AMBER,
        ls="--",
    )
    _tag_label(
        ax_bot,
        30.0,
        12.2,
        _t(lang, "原始观测 $y$ 旁路注入保相位残差线索", "Raw $y$ bypass preserves phase cues"),
        color=AMBER,
        fc=AXES_BG,
    )

    _box(
        ax_bot,
        2.0,
        2.2,
        64.0,
        7.8,
        _t(
            lang,
            "联合损失：$\\mathcal{L}_{\\mathrm{StoRM}} = \\|D_\\phi(y)-x_0\\|_2^2 + \\lambda\\,\\mathcal{L}_{\\mathrm{DSM}}(s_\\theta)$（总 55.6M）\n"
            "判别锚点锁定音素边界抑制幻觉，扩散只修补高频纹理。",
            "Joint loss: $\\mathcal{L}_{\\mathrm{StoRM}} = \\|D_\\phi(y)-x_0\\|_2^2 + \\lambda\\,\\mathcal{L}_{\\mathrm{DSM}}(s_\\theta)$ (55.6M)\n"
            "Anchor locks phonemes to curb hallucination; diffusion restores highs.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # Bottom right: Empirical bar chart on WSJ0-REVERB (2212.11851)
    ax_bar = fig.add_axes([0.725, 0.115, 0.255, 0.325])
    _clean_plot_ax(ax_bar)
    models = ["NCSN++M\n(Disc.)", "SGMSE+M\n(Diff.)", "StoRM\n(2-Stg)"]
    pesq = [2.08, 2.66, 2.83]
    sisdr = [6.1, 2.4, 6.5]
    x = np.arange(len(models))
    w = 0.36
    b1 = ax_bar.bar(x - w / 2, pesq, width=w, color=BLUE, edgecolor=INK, lw=0.7, label="PESQ")
    b2 = ax_bar.bar(x + w / 2, sisdr, width=w, color=GREEN, edgecolor=INK, lw=0.7, hatch="//", label="SI-SDR (dB)")
    ax_bar.set_xticks(x)
    ax_bar.set_xticklabels(models, fontsize=FS_SMALL)
    ax_bar.set_ylim(0.0, 8.6)
    ax_bar.set_ylabel(_t(lang, "实测分数", "Metric Score"), fontsize=FS_SMALL)
    ax_bar.set_title(
        _t(lang, "(c) WSJ0-REVERB 实测", "(c) WSJ0-REVERB"),
        fontsize=FS_SEC,
        fontweight="semibold",
        color=INK,
    )
    for rect, val in zip(b1, pesq):
        ax_bar.text(rect.get_x() + rect.get_width() / 2, val + 0.25, f"{val:.2f}", ha="center", va="bottom", fontsize=FS_SMALL, color=BLUE, fontweight="semibold")
    for rect, val in zip(b2, sisdr):
        ax_bar.text(rect.get_x() + rect.get_width() / 2, val + 0.25, f"{val:.1f}", ha="center", va="bottom", fontsize=FS_SMALL, color=GREEN, fontweight="semibold")
    place_top_legend(ax_bar, ncol=2, fontsize=FS_SMALL, handlelength=1.4, columnspacing=0.8)

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Richter et al., 2023 (arXiv:2208.05830, Figs. 1–2) 与 Lemercier et al., 2023 (arXiv:2212.11851, Fig. 1)",
            "Redrawn after Richter et al., 2023 (arXiv:2208.05830, Figs. 1–2) & Lemercier et al., 2023 (arXiv:2212.11851, Fig. 1)",
        ),
    )
    return fig


# ===========================================================================
# fig277: SB-VE Schrödinger Bridge & Stream.FM Dual-Axis Cache_k (Ch07)
# ===========================================================================
def build_fig277(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "零先验失配薛定谔桥（SB-VE）与帧因果流式流匹配（Stream.FM）双轴解耦架构",
            "Zero-Mismatch Schrödinger Bridge (SB-VE) vs. Stream.FM Dual-Axis Streaming",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    # Top-left: Trajectory schematic plot (SB-VE vs OUVE-SDE)
    ax_traj = fig.add_axes([0.068, 0.562, 0.455, 0.268])
    _clean_plot_ax(ax_traj)
    t_grid = np.linspace(0.0, 1.0, 200)
    # OUVE-SDE mean drifts exponentially towards y but keeps residual mismatch + wide variance at t=1
    mu_ou = (1.0 - np.exp(-1.5 * t_grid)) * 1.0
    sig_ou = 0.05 + 0.32 * (t_grid ** 1.2)
    # SB-VE exact Gaussian bridge connecting x_0=0 at t=0 and delta(x_1-y) at t=1 (zero variance at both ends)
    mu_sb = t_grid
    sig_sb = 0.36 * np.sqrt(np.clip(t_grid * (1.0 - t_grid), 0.0, 1.0))

    ax_traj.fill_between(t_grid, mu_ou - sig_ou, mu_ou + sig_ou, color=RED, alpha=0.14)
    ax_traj.plot(t_grid, mu_ou, color=RED, ls="--", lw=2.0, label=_t(lang, "OUVE-SDE（有终点失配）", "OUVE-SDE (mismatch)"))
    ax_traj.fill_between(t_grid, mu_sb - sig_sb, mu_sb + sig_sb, color=GREEN, alpha=0.18)
    ax_traj.plot(t_grid, mu_sb, color=GREEN, ls="-", lw=2.2, label=_t(lang, "SB-VE 桥（零先验失配）", "SB-VE Bridge (0 mismatch)"))

    ax_traj.scatter([0.0, 1.0], [0.0, 1.0], color=INK, s=36, zorder=6)
    _tag_label(ax_traj, 0.06, -0.22, _t(lang, "干声 $x_0$", "Clean $x_0$"), color=INK, fc=PAPER_BG, ha="left")
    _tag_label(ax_traj, 0.96, 1.26, _t(lang, "观测 $\\delta(x_1-y)$", "Obs. $\\delta(x_1-y)$"), color=GREEN, fc=TINT_GREEN, ha="right")
    _tag_label(ax_traj, 0.98, 0.56, _t(lang, "先验失配", "Mismatch"), color=RED, fc=TINT_RED, ha="right")

    ax_traj.set_xlim(-0.04, 1.05)
    ax_traj.set_ylim(-0.38, 1.45)
    ax_traj.set_xlabel(_t(lang, "扩散 / 桥接时间 $t\\in[0,1]$", "Bridge Time $t\\in[0,1]$"), fontsize=FS_SMALL)
    ax_traj.set_ylabel(_t(lang, "复谱潜空间轨迹", "STFT State"), fontsize=FS_SMALL)
    ax_traj.set_title(
        _t(lang, "(a) SB-VE 端点精确连接 vs. OUVE-SDE", "(a) SB-VE Exact Endpoints vs. OUVE-SDE"),
        fontsize=FS_SEC,
        fontweight="semibold",
        color=INK,
    )
    place_top_legend(ax_traj, ncol=2, fontsize=FS_SMALL, handlelength=1.6, columnspacing=0.8)

    # Top-right: SB-VE mechanism + WSJ0-Reverb table card
    ax_sb = fig.add_axes([0.545, 0.520, 0.442, 0.405])
    _setup_canvas_ax(ax_sb, (0.0, 46.0), (0.0, 32.0))
    _draw_group(
        ax_sb,
        0.4,
        0.4,
        45.2,
        31.2,
        title=_t(
            lang,
            "(b) SB-VE 数据预测损失与 WSJ0-Reverb 实测",
            "(b) SB-VE Data Loss & WSJ0-Reverb Results",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )
    _box(
        ax_sb,
        1.8,
        17.5,
        42.4,
        9.4,
        _t(
            lang,
            "直接预测干净谱 $f_\\theta(x_t,y,t)$（非分数）+ 时域辅助：\n"
            "$\\mathcal{L}_{\\mathrm{SB}}=\\|f_\\theta-x\\|_1+\\lambda\\|\\mathrm{iSTFT}(f_\\theta)-s\\|_1$\n"
            "SB-ODE 确定性采样可压缩至 5–10 NFE（免 Corrector）",
            "Data prediction $f_\\theta(x_t,y,t)$ + time-domain L1:\n"
            "$\\mathcal{L}_{\\mathrm{SB}}=\\|f_\\theta-x\\|_1+\\lambda\\|\\mathrm{iSTFT}(f_\\theta)-s\\|_1$\n"
            "SB-ODE deterministic sampling: 5–10 NFE (no Corrector)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    _box(
        ax_sb,
        1.4,
        2.0,
        43.2,
        13.8,
        _t(
            lang,
            "WSJ0-Reverb（arXiv:2407.16074 Table 4）：\n"
            "• SGMSE+：PESQ 2.34｜SDR 0.0 dB｜WER 5.84%\n"
            "• SB-VP：PESQ 2.26｜SDR 4.1 dB｜WER 8.62%\n"
            "• SB-VE：PESQ 2.68｜SDR 6.6 dB｜WER 5.91% (优)",
            "WSJ0-Reverb (arXiv:2407.16074 Table 4):\n"
            "• SGMSE+: PESQ 2.34 | SDR 0.0 dB | WER 5.84%\n"
            "• SB-VP: PESQ 2.26 | SDR 4.1 dB | WER 8.62%\n"
            "• SB-VE: PESQ 2.68 | SDR 6.6 dB | WER 5.91% (Best)",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )

    # Bottom full-width panel (c): Stream.FM dual-axis decoupled streaming architecture
    ax_fm = fig.add_axes([0.012, 0.052, 0.976, 0.432])
    _setup_canvas_ax(ax_fm, (0.0, 100.0), (0.0, 35.0))

    _draw_group(
        ax_fm,
        0.5,
        0.5,
        99.0,
        34.0,
        title=_t(
            lang,
            "(c) Stream.FM（27.9M）：取消时间降采样 + 物理时间 $t$ × ODE 流时间 $\\tau$ 双轴解耦 $\\mathrm{Cache}_k$（1–5 步, 24–48 ms）",
            "(c) Stream.FM (27.9M): No Time Downsampling + Physical $t$ × ODE Flow $\\tau$ Decoupled $\\mathrm{Cache}_k$ (1–5 Steps, 24–48 ms)",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    f_in = _box(
        ax_fm,
        2.0,
        18.2,
        14.5,
        11.2,
        _t(
            lang,
            "物理流到达帧 $t$\n$y_t\\in\\mathbb{C}^{256}$\n$[B, 2, 256, 1]$\n(零块前瞻)",
            "Streaming Frame $t$\n$y_t\\in\\mathbb{C}^{256}$\n$[B, 2, 256, 1]$\n(Zero lookahead)",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    f_pred = _box(
        ax_fm,
        18.8,
        18.2,
        13.5,
        11.2,
        _t(
            lang,
            "可选初预测 $D_\\phi$\n(24.6M 因果)\n锚点 $\\hat{x}_t$\n$\\to z_t^{(0)}$",
            "Opt. Init $D_\\phi$\n(24.6M causal)\nAnchor $\\hat{x}_t$\n$\\to z_t^{(0)}$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        ls="--",
        fs=FS_SMALL,
    )

    # ODE axis box container
    _draw_group(
        ax_fm,
        34.6,
        16.2,
        46.5,
        14.2,
        title=_t(
            lang,
            "ODE 轴 $\\tau\\in[0,1]$：共享帧因果 U-Net $v_\\theta$",
            "ODE Axis $\\tau\\in[0,1]$: Shared Causal U-Net $v_\\theta$",
        ),
        ec=PURPLE,
        fc=TINT_PURPLE,
        ls="--",
        title_color=PURPLE,
        zorder=1.5,
    )

    u1 = _box(ax_fm, 36.2, 17.6, 12.2, 8.2, _t(lang, "RK 步 1\n$\\tau_1$: $v_\\theta$\n读写 Cache 1", "RK Step 1\n$\\tau_1$: $v_\\theta$\nR/W Cache 1"), fc=AXES_BG, ec=PURPLE, fs=FS_SMALL)
    u2 = _box(ax_fm, 51.4, 17.6, 12.2, 8.2, _t(lang, "RK 步 2\n$\\tau_2$: $v_\\theta$\n读写 Cache 2", "RK Step 2\n$\\tau_2$: $v_\\theta$\nR/W Cache 2"), fc=AXES_BG, ec=PURPLE, fs=FS_SMALL)
    u5 = _box(ax_fm, 67.2, 17.6, 12.4, 8.2, _t(lang, "RK 步 $K$\n$\\tau_K\\to 1$\n($K\\in[1,5]$)", "RK Step $K$\n$\\tau_K\\to 1$\n($K\\in[1,5]$)"), fc=TINT_GREEN, ec=GREEN, fs=FS_SMALL)

    f_out = _box(
        ax_fm,
        83.5,
        18.2,
        14.5,
        11.2,
        _t(
            lang,
            "因果 iSTFT\n输出帧 $\\hat{s}_t$\n延迟 24–48 ms\nGPU RTF < 1",
            "Causal iSTFT\nFrame $\\hat{s}_t$\n24–48 ms delay\nGPU RTF < 1",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
        fs=FS_SMALL,
    )

    # Decoupled Cache Pool along bottom
    c1 = _box(ax_fm, 36.2, 2.5, 12.2, 8.4, _t(lang, "独立缓存\n$\\mathrm{Cache}_1(t)$\n物理历史卷积", "Isolated Pool\n$\\mathrm{Cache}_1(t)$\nTime history"), fc=TINT_AMBER, ec=AMBER, fs=FS_SMALL)
    c2 = _box(ax_fm, 51.4, 2.5, 12.2, 8.4, _t(lang, "独立缓存\n$\\mathrm{Cache}_2(t)$\n防 $\\tau$ 态串扰", "Isolated Pool\n$\\mathrm{Cache}_2(t)$\nNo $\\tau$-mixing"), fc=TINT_AMBER, ec=AMBER, fs=FS_SMALL)
    c5 = _box(ax_fm, 67.2, 2.5, 12.4, 8.4, _t(lang, "独立缓存\n$\\mathrm{Cache}_K(t)$\n逐级隔离更新", "Isolated Pool\n$\\mathrm{Cache}_K(t)$\nPer-step state"), fc=TINT_AMBER, ec=AMBER, fs=FS_SMALL)

    _box(
        ax_fm,
        2.0,
        2.5,
        30.3,
        8.4,
        _t(
            lang,
            "为何必须双轴解耦？\n单帧经历 $K$ 个流时刻 $\\tau_k$；\n共用缓存会污染因果卷积态。",
            "Why Decouple $t$ and $\\tau$?\nEach frame runs $K$ steps $\\tau_k$;\nshared cache corrupts conv state.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )
    _box(
        ax_fm,
        83.5,
        2.5,
        14.5,
        8.4,
        _t(lang, "通道 $[128,256,$\n$256,256]$\n支持 1–5 NFE", "Ch $[128,256,$\n$256,256]$\n1–5 NFE RK"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )

    _arrow(ax_fm, f_in.right, f_pred.left, color=CHARCOAL)
    _arrow(ax_fm, (f_pred.x1, 21.7), (u1.x0, 21.7), color=BLUE)
    _arrow(ax_fm, u1.right, u2.left, color=PURPLE)
    _arrow(ax_fm, u2.right, u5.left, color=PURPLE, ls=":")
    _arrow(ax_fm, (u5.x1, 21.7), (f_out.x0, 21.7), color=GREEN)

    # Bidirectional vertical cache arrows
    for u_box, c_box in ((u1, c1), (u2, c2), (u5, c5)):
        _arrow(ax_fm, (u_box.cx, u_box.y0), (c_box.cx, c_box.y1), color=AMBER, style="<|-|>", ms=9.5)

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Jukić et al., 2024 (arXiv:2407.16074, Figs. 1–2) 与 Richter et al., 2025/2026 (Stream.FM, arXiv:2512.19442)",
            "Redrawn after Jukić et al., 2024 (arXiv:2407.16074, Figs. 1–2) & Richter et al., 2025/2026 (Stream.FM, arXiv:2512.19442)",
        ),
    )
    return fig


# ===========================================================================
# fig278: Conv-TasNet & MossFormer2 Tensor-Flow Architecture (Ch08, A3 redraw)
# ===========================================================================
def build_fig278(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "时域语音分离双标杆：Conv-TasNet 1D 扩张卷积 vs. MossFormer2 混合注意力",
            "Time-Domain Speech Separation: Conv-TasNet vs. MossFormer2 Hybrid Attention",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 64.0))

    # --- Top Panel (a): Conv-TasNet ---
    _draw_group(
        ax,
        0.5,
        35.5,
        99.0,
        28.0,
        title=_t(
            lang,
            "(a) Conv-TasNet（约 5.1M）：2 ms 极短编码窗 + R=3×X=8 扩张深度可分离 1D-TCN 掩码",
            "(a) Conv-TasNet (~5.1M): 2 ms Encoder + R=3×X=8 Dilated Depthwise 1D-TCN Masking",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    ct1 = _box(
        ax,
        2.0,
        48.5,
        13.2,
        10.2,
        _t(lang, "混合波形 $x$\n$[B, 1, T]$\nConv1d 编码\n$L=16, N=512$", "Mixture $x$\n$[B, 1, T]$\nConv1d Enc\n$L=16, N=512$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    ct2 = _box(
        ax,
        17.0,
        48.5,
        13.5,
        10.2,
        _t(lang, "Norm + 瓶颈\ngLN (离线) /\ncLN (2 ms)\n$[B, 128, T']$", "Norm + Neck\ngLN (off) /\ncLN (2 ms)\n$[B, 128, T']$"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    ct3 = _box(
        ax,
        32.5,
        48.5,
        36.0,
        10.2,
        _t(
            lang,
            "$R=3 \\times X=8$ 层 1D-ConvBlock ($d=2^x$)\n"
            "1×1 $\\to$ PReLU $\\to$ Norm $\\to$ D-Conv ($1..128$)\n"
            "双支路：Residual 接力 + Skip 跨层汇聚",
            "$R=3 \\times X=8$ 1D-ConvBlocks ($d=2^x$)\n"
            "1×1 $\\to$ PReLU $\\to$ Norm $\\to$ D-Conv ($1..128$)\n"
            "Dual path: Residual relay + Skip sum",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )
    ct4 = _box(
        ax,
        70.5,
        48.5,
        13.2,
        10.2,
        _t(lang, "PReLU + 1×1\n掩码张量 $M$\n$[B,K,512,T']$\n逐元素 $\\odot$", "PReLU + 1×1\nMasks $M$\n$[B,K,512,T']$\nElem-wise $\\odot$"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )
    ct5 = _box(
        ax,
        85.5,
        48.5,
        12.5,
        10.2,
        _t(lang, "ConvTranspose\n1D 解码重建\n$[B, K, T]$\n(WSJ0 15.3 dB)", "ConvTranspose\n1D Decoder\n$[B, K, T]$\n(WSJ0 15.3 dB)"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    _arrow(ax, ct1.right, ct2.left, color=CHARCOAL)
    _arrow(ax, ct2.right, ct3.left, color=BLUE)
    _arrow(ax, ct3.right, ct4.left, color=PURPLE)
    _arrow(ax, ct4.right, ct5.left, color=GREEN)

    # Encoder skip to Mask multiply
    _ortho_arrow(
        ax,
        [(ct1.cx, ct1.y0), (ct1.cx, 44.2), (ct4.cx, 44.2), (ct4.cx, ct4.y0)],
        color=AMBER,
        ls="--",
    )
    _tag_label(
        ax,
        45.5,
        44.2,
        _t(lang, "编码表征 $W: [B, 512, T']$ 跨跳与掩码相乘 $D_k = W \\odot M_k$", "Encoded $W: [B, 512, T']$ bypasses to mask multiply $D_k = W \\odot M_k$"),
        color=AMBER,
        fc=AXES_BG,
    )

    _box(
        ax,
        2.0,
        36.8,
        96.0,
        5.0,
        _t(
            lang,
            "因果与混响边界：换用因果 cLN 后延迟可压至 2 ms，但 WSJ0-2mix 从 15.3 dB 跌至约 10.6 dB；强混响下短时窗弱于时频域模型。",
            "Causal & Reverb Limit: Causal cLN hits 2 ms delay but drops WSJ0-2mix from 15.3 to ~10.6 dB; lags T-F models in heavy reverb.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # --- Bottom Panel (b): MossFormer2 ---
    _draw_group(
        ax,
        0.5,
        0.5,
        99.0,
        33.5,
        title=_t(
            lang,
            "(b) MossFormer2（37.8M / 55.7M, 全并行无 RNN）：24 层混合 GAU（局部二次+全局线性）+ Dilated FSMN 循环块",
            "(b) MossFormer2 (37.8M / 55.7M, RNN-Free): 24× Hybrid GAU (Local Quad + Global Linear) + Dilated FSMN",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )

    mf1 = _box(
        ax,
        2.0,
        13.5,
        13.2,
        11.2,
        _t(lang, "Conv1d 编码\n$k=16, s=8$\nReLU+LN\n$[B, 512, L]$", "Conv1d Enc\n$k=16, s=8$\nReLU+LN\n$[B, 512, L]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )

    # 24x Block dashed container
    _draw_group(
        ax,
        17.5,
        6.5,
        64.5,
        23.5,
        title=_t(
            lang,
            "堆叠 24× MossFormer2 混合块（免切块 · GPU 全并行）",
            "24× MossFormer2 Hybrid Blocks (RNN-Free · Parallel)",
        ),
        ec=BLUE,
        fc=TINT_BLUE,
        ls="--",
        title_color=BLUE,
        zorder=1.5,
    )

    mf_gau_top = _box(
        ax,
        19.2,
        17.2,
        27.8,
        8.6,
        _t(
            lang,
            "分支 1：MossFormer 混合 GAU\n局部块二次注意（chunk=256）\n+ 全局 $O(L)$ 线性注意 $\\phi(Q)(\\phi(K)^\\top V)$",
            "Branch 1: MossFormer Hybrid GAU\nLocal quadratic attn (chunk=256)\n+ Global $O(L)$ linear $\\phi(Q)(\\phi(K)^\\top V)$",
        ),
        fc=AXES_BG,
        ec=BLUE,
        fs=FS_SMALL,
        fw="semibold",
    )
    mf_gate = _box(
        ax,
        19.2,
        8.0,
        27.8,
        6.8,
        _t(lang, "两路相加 $\\to \\mathrm{SiLU}(U)$ 门控\n+ 残差归一化（保长短程依赖）", "Sum $\\to \\mathrm{SiLU}(U)$ Gating\n+ Residual Norm (local + global)"),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
    )
    mf_fsmn = _box(
        ax,
        50.8,
        8.0,
        29.5,
        17.8,
        _t(
            lang,
            "分支 2：RNN-Free 循环模块\n1. 1×1 Conv 降维 $512\\to 256$\n2. 2× 膨胀深度可分离 FSMN\n3. GCU 门控 + DenseNet 跳连\n4. 1×1 Conv 升回 $512$ 维\n（替代串行 BiLSTM 高吞吐）",
            "Branch 2: RNN-Free Recurrent\n1. 1×1 Conv $512\\to 256$\n2. 2× Dilated Depthwise FSMN\n3. GCU Gate + DenseNet Skip\n4. 1×1 Conv restore $512$ dim\n(Replaces serial BiLSTM)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    mf_out = _box(
        ax,
        84.3,
        13.5,
        13.7,
        11.2,
        _t(lang, "门控掩码输出\n$[B,C,512,L]$\nConvTranspose\n$\\to [B, C, T]$", "Gated Masks\n$[B,C,512,L]$\nConvTranspose\n$\\to [B, C, T]$"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    _arrow(ax, (mf1.x1, 21.5), (mf_gau_top.x0, 21.5), color=CHARCOAL)
    _arrow(ax, (mf_gau_top.cx, mf_gau_top.y0), (mf_gate.cx, mf_gate.y1), color=PURPLE)
    _arrow(ax, (mf_gate.x1, 16.5), (mf_fsmn.x0, 16.5), color=GREEN)
    _arrow(ax, (mf_fsmn.x1, 19.1), (mf_out.x0, 19.1), color=GREEN)

    _box(
        ax,
        2.0,
        1.5,
        96.0,
        3.9,
        _t(
            lang,
            "五大基准 SI-SDRi（8 kHz）：WSJ0-2mix 24.1 dB｜WSJ0-3mix 22.2 dB｜Libri2Mix 21.7 dB｜WHAM! 18.1 dB｜WHAMR! 17.0 dB",
            "5-Benchmark SI-SDRi (8 kHz): WSJ0-2mix 24.1 dB | WSJ0-3mix 22.2 dB | Libri2Mix 21.7 dB | WHAM! 18.1 dB | WHAMR! 17.0 dB",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
        rounding=0.5,
    )

    _add_credit_footer(
        fig,
        _t(
            lang,
            "依据 Luo & Mesgarani, 2019 (arXiv:1809.07454, Fig. 1) 与 Zhao et al., 2024 (arXiv:2312.11825, Figs. 1–2) 独立重绘（A3 合规）",
            "Redrawn independently after Luo & Mesgarani, 2019 (arXiv:1809.07454, Fig. 1) & Zhao et al., 2024 (arXiv:2312.11825, Figs. 1–2)",
        ),
    )
    return fig


# ===========================================================================
# fig279: TF-Locoformer & TIGER Architecture + Efficiency Pareto (Ch08)
# ===========================================================================
def build_fig279(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "时频域语音分离新标杆：TF-Locoformer 与 TIGER 架构及算力效率帕累托对比",
            "T-F Speech Separation: TF-Locoformer & TIGER Architecture and Efficiency Pareto",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    # Left column (57%): two stacked architecture cards (a) TF-Locoformer, (b) TIGER
    ax_l = fig.add_axes([0.012, 0.055, 0.568, 0.875])
    _setup_canvas_ax(ax_l, (0.0, 62.0), (0.0, 64.0))

    # (a) TF-Locoformer
    _draw_group(
        ax_l,
        0.5,
        32.8,
        61.0,
        30.6,
        title=_t(
            lang,
            "(a) TF-Locoformer：Macaron Conv-SwiGLU + RoPE 时频交替",
            "(a) TF-Locoformer: Macaron Conv-SwiGLU + RoPE",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    l1 = _box(
        ax_l,
        2.0,
        49.2,
        15.0,
        9.4,
        _t(lang, "STFT 复谱\n$[B, 2M, T, F]$\nConv2d + GN\n$\\to [B, D, T, F]$", "STFT Spec.\n$[B, 2M, T, F]$\nConv2d + GN\n$\\to [B, D, T, F]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    l2 = _box(
        ax_l,
        19.8,
        49.2,
        18.2,
        9.4,
        _t(lang, "Freq-Path 块\n$[B\\cdot T, F, D]$\n再 Time-Path\n$[B\\cdot F, T, D]$", "Freq-Path Blk\n$[B\\cdot T, F, D]$\nthen Time-Path\n$[B\\cdot F, T, D]$"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
        fw="semibold",
    )
    l3 = _box(
        ax_l,
        40.8,
        49.2,
        19.2,
        9.4,
        _t(lang, "ConvTranspose2d\n$\\to [B, 2C, T, F]$\niSTFT 重建\nWSJ0-L: 25.1 dB", "ConvTranspose2d\n$\\to [B, 2C, T, F]$\niSTFT output\nWSJ0-L: 25.1 dB"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    _arrow(ax_l, l1.right, l2.left, color=CHARCOAL)
    _arrow(ax_l, l2.right, l3.left, color=BLUE)

    # Expanded Macaron block
    _draw_group(
        ax_l,
        2.0,
        34.2,
        58.0,
        12.5,
        title=_t(
            lang,
            "单块放大（纯并行淘汰 BiLSTM · S 5M / M 15M / L 22.5M）",
            "Macaron Block Zoom (No BiLSTM · S 5M / M 15M / L 22.5M)",
        ),
        ec=PURPLE,
        fc=TINT_PURPLE,
        ls="--",
        title_color=PURPLE,
        zorder=1.5,
    )
    m1 = _box(ax_l, 3.2, 35.4, 17.0, 6.8, _t(lang, "0.5×Conv-SwiGLU\nRMSGN+Conv1d\n$K=4$ (WHAMR $8$)", "0.5×Conv-SwiGLU\nRMSGN+Conv1d\n$K=4$ (WHAMR $8$)"), fc=AXES_BG, ec=PURPLE, fs=FS_SMALL)
    m2 = _box(ax_l, 22.4, 35.4, 17.2, 6.8, _t(lang, "MHSA + RoPE\n旋转位置编码\n外推谐波与时轴", "MHSA + RoPE\nRotary pos. emb.\nLength extrap."), fc=TINT_BLUE, ec=BLUE, fs=FS_SMALL)
    m3 = _box(ax_l, 41.8, 35.4, 17.0, 6.8, _t(lang, "0.5×Conv-SwiGLU\n局部邻域补强\n+ 残差连接", "0.5×Conv-SwiGLU\nLocal bias\n+ Residual"), fc=AXES_BG, ec=PURPLE, fs=FS_SMALL)
    _arrow(ax_l, m1.right, m2.left, color=PURPLE)
    _arrow(ax_l, m2.right, m3.left, color=BLUE)

    # (b) TIGER
    _draw_group(
        ax_l,
        0.5,
        0.5,
        61.0,
        30.6,
        title=_t(
            lang,
            "(b) TIGER（ICLR 2025）：听觉分带超轻量高效分离（0.76M–0.82M）",
            "(b) TIGER (ICLR 2025): Band-Split Efficient Separation (0.76M–0.82M)",
        ),
        ec=GREEN,
        fc=AXES_BG,
        title_color=GREEN,
    )

    g1 = _box(
        ax_l,
        2.0,
        15.8,
        16.2,
        10.2,
        _t(lang, "非线性 Band-Split\n低频密 / 高频疏\n压扁频轴 $K_{\\mathrm{band}}$\n砍去高频冗余算力", "Nonlinear Split\nDense low / coarse\nhigh bands $K_{\\mathrm{band}}$\nCuts freq. FLOPs"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )
    g2 = _box(
        ax_l,
        20.6,
        15.8,
        22.5,
        10.2,
        _t(lang, "交错增益提取块\n• 频轴：多尺度选择 MSA\n• 时轴：全频帧注意 $F^3A$\n(7.65–10.57 GMACs/s)", "Interleaved TIGER Blks\n• Freq: Multi-Scale MSA\n• Time: Full-Freq $F^3A$\n(7.65–10.57 GMACs/s)"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
        fw="semibold",
    )
    g3 = _box(
        ax_l,
        45.5,
        15.8,
        14.5,
        10.2,
        _t(lang, "Band-Restore\n还原各子带\n复谱掩码\n$\\to$ iSTFT", "Band-Restore\nReconstruct\ncomplex masks\n$\\to$ iSTFT"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    _arrow(ax_l, g1.right, g2.left, color=AMBER)
    _arrow(ax_l, g2.right, g3.left, color=GREEN)

    _box(
        ax_l,
        2.0,
        2.2,
        58.0,
        10.5,
        _t(
            lang,
            "帕累托效率突破（vs. TF-GridNet 14.5M / 约 300–450 GMACs/s）：\n"
            "• 参数量压缩 > 94%（0.76M–0.82M 亚百万级），MACs 猛降约 95.3%\n"
            "• 在 Libri2Mix、LRS2-2Mix 与 3D 混响 EchoSet 追平或超越 TF-GridNet。",
            "Pareto Breakthrough (vs. TF-GridNet 14.5M / ~300–450 GMACs/s):\n"
            "• > 94% fewer params (0.76M–0.82M) & ~95.3% fewer MACs/s\n"
            "• Matches or surpasses TF-GridNet on Libri2Mix, LRS2-2Mix & EchoSet.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # Right column (38%): Two stacked quantitative efficiency charts (real paper numbers only!)
    # Top-right (c): WSJ0-2mix SI-SDRi vs Params (M, log scale)
    ax_p = fig.add_axes([0.648, 0.585, 0.335, 0.305])
    _clean_plot_ax(ax_p)
    # Verified numbers from v3_04 Ch08
    pts = [
        ("Conv-TasNet", 5.1, 15.3, CHARCOAL, "o", (7.0, 15.3, "left")),
        ("DPRNN", 2.6, 18.8, MUTED, "s", (3.2, 18.0, "left")),
        ("SPMamba", 6.1, 22.5, PURPLE, "^", (6.1, 20.4, "center")),
        ("TF-GridNet", 14.5, 23.5, RED, "D", (14.5, 21.6, "center")),
        ("Loco-S", 5.0, 22.8, BLUE, "P", (4.3, 24.0, "right")),
        ("Loco-M", 15.0, 24.6, BLUE, "P", (12.0, 25.8, "right")),
        ("Loco-L", 22.5, 25.1, BLUE, "*", (23.0, 26.5, "center")),
        ("SepFormer", 26.0, 22.3, AMBER, "v", (30.5, 19.6, "left")),
        ("MossFormer2", 55.7, 24.1, GREEN, "o", (55.7, 25.8, "center")),
    ]
    for name, pm, sdr, col, mk, (tx, ty, ha) in pts:
        ms = 115 if mk == "*" else 56
        ax_p.scatter([pm], [sdr], color=col, marker=mk, s=ms, edgecolors=INK, linewidths=0.7, zorder=5)
        ax_p.text(
            tx,
            ty,
            name,
            fontsize=FS_SMALL,
            color=col,
            ha=ha,
            va="center",
            fontweight="semibold" if "Loco" in name else "normal",
            zorder=6,
        )

    # Pareto frontier line (DPRNN -> Loco-S -> Loco-M -> Loco-L)
    ax_p.plot([2.6, 5.0, 15.0, 22.5], [18.8, 22.8, 24.6, 25.1], color=BLUE, ls="--", lw=1.3, alpha=0.7, zorder=3)
    ax_p.set_xscale("log")
    ax_p.set_xlim(1.8, 95.0)
    ax_p.set_ylim(13.5, 27.6)
    ax_p.set_xticks([2, 5, 10, 20, 50])
    ax_p.get_xaxis().set_major_formatter(mticker.ScalarFormatter())
    ax_p.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax_p.set_xlabel(_t(lang, "参数量（M，对数）", "Parameters (M, log)"), fontsize=FS_SMALL)
    ax_p.set_ylabel("WSJ0-2mix SI-SDRi (dB)", fontsize=FS_SMALL)
    ax_p.set_title(
        _t(lang, "(c) WSJ0-2mix 精度-参数帕累托", "(c) WSJ0-2mix Accuracy vs. Params"),
        fontsize=FS_SEC,
        fontweight="semibold",
        color=INK,
    )

    # Bottom-right (d): TIGER vs TF-GridNet MACs/s & Params bar comparison (verified exact numbers)
    ax_b = fig.add_axes([0.648, 0.115, 0.335, 0.280])
    _clean_plot_ax(ax_b)
    cats = [_t(lang, "参数量 (M)", "Params (M)"), _t(lang, "算力 (GMACs/s)", "GMACs/s")]
    tfg_vals = [14.5, 320.0]
    tig_vals = [0.79, 9.1]
    x_pos = np.arange(2)
    bw = 0.34
    r1 = ax_b.bar(x_pos - bw / 2, tfg_vals, width=bw, color=RED, edgecolor=INK, lw=0.7, label="TF-GridNet")
    r2 = ax_b.bar(x_pos + bw / 2, tig_vals, width=bw, color=GREEN, edgecolor=INK, lw=0.7, hatch="//", label="TIGER")
    ax_b.set_yscale("log")
    ax_b.set_ylim(0.3, 2200.0)
    ax_b.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax_b.set_xticks(x_pos)
    ax_b.set_xticklabels(cats, fontsize=FS_SMALL)
    ax_b.set_ylabel(_t(lang, "对数刻度", "Log Scale"), fontsize=FS_SMALL)
    ax_b.set_title(
        _t(lang, "(d) TIGER 极致压缩实证", "(d) TIGER Compression"),
        fontsize=FS_SEC,
        fontweight="semibold",
        color=INK,
    )
    ax_b.text(r1[0].get_x() + bw / 2, 24.0, "14.5M", ha="center", va="bottom", fontsize=FS_SMALL, color=RED, fontweight="semibold")
    ax_b.text(r2[0].get_x() + bw / 2 + 0.04, 1.35, "0.76–\n0.82M", ha="center", va="bottom", fontsize=FS_SMALL, color=GREEN, fontweight="semibold")
    ax_b.text(r1[1].get_x() + bw / 2, 520.0, _t(lang, "约 320G", "~320G"), ha="center", va="bottom", fontsize=FS_SMALL, color=RED, fontweight="semibold")
    ax_b.text(r2[1].get_x() + bw / 2 + 0.04, 15.5, "7.7–\n10.6G", ha="center", va="bottom", fontsize=FS_SMALL, color=GREEN, fontweight="semibold")
    place_top_legend(ax_b, ncol=2, fontsize=FS_SMALL, handlelength=1.4, columnspacing=0.8)

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Saijo et al., 2024 (arXiv:2408.03440, Fig. 1) 与 Xu et al., ICLR 2025 (arXiv:2410.01469)",
            "Redrawn after Saijo et al., 2024 (arXiv:2408.03440, Fig. 1) & Xu et al., ICLR 2025 (arXiv:2410.01469)",
        ),
    )
    return fig


# ===========================================================================
# fig280: ArrayDPS / Uni-ArrayDPS Posterior Sampling Architecture (Ch08)
# ===========================================================================
def build_fig280(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 5.85), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "ArrayDPS / Uni-ArrayDPS：单麦扩散先验 + 多麦物理似然联合后验引导采样",
            "ArrayDPS / Uni-ArrayDPS: Single-Mic Diffusion Prior + Spatial Likelihood Guidance",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 60.0))

    # Main posterior loop frame
    _draw_group(
        ax,
        0.5,
        15.0,
        99.0,
        44.5,
        title=_t(
            lang,
            "推理期反向扩散循环（$\\tau = T \\to 1$）：解耦通用语音先验与未知几何多麦物理方程",
            "Inference Reverse Diffusion Loop ($\\tau = T \\to 1$): Decoupling Speech Prior from Array Physics",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    # Left inputs
    y_in = _box(
        ax,
        2.0,
        38.0,
        17.2,
        12.5,
        _t(
            lang,
            "未知几何多麦观测\n$\\mathbf{Y}\\in\\mathbb{C}^{M\\times F\\times T}$\n任意麦数 $M$ / RIR\n(免多麦配对重训)",
            "Unknown-Array Obs.\n$\\mathbf{Y}\\in\\mathbb{C}^{M\\times F\\times T}$\nArbitrary $M$ / RIR\n(No multi-mic retrain)",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    uni_in = _box(
        ax,
        2.0,
        17.2,
        17.2,
        13.8,
        _t(
            lang,
            "Uni-ArrayDPS 支路\n接任意判别前端初估\n(TF-GridNet/SpatialNet)\n以残差初始化 $\\mathbf{\\Phi}_{n,f}$",
            "Uni-ArrayDPS Branch\nAny disc. frontend\n(TF-GridNet/SpatialNet)\nInit $\\mathbf{\\Phi}_{n,f}$ via residual",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        ls="--",
        fs=FS_SMALL,
    )

    # Top engine: Frozen diffusion prior
    eng_prior = _box(
        ax,
        22.5,
        38.5,
        31.8,
        11.8,
        _t(
            lang,
            "1. 冻结单麦扩散先验（零阵列假设）\n"
            "$\\nabla\\log p(\\mathbf{S}_\\tau) \\approx s_\\theta(\\mathbf{S}_\\tau^{(k)}, \\tau)$\n"
            "Tweedie 一步去噪估干净谱 $\\hat{\\mathbf{S}}_0^{(k)}$",
            "1. Frozen 1-Mic Prior (Array-Free)\n"
            "$\\nabla\\log p(\\mathbf{S}_\\tau) \\approx s_\\theta(\\mathbf{S}_\\tau^{(k)}, \\tau)$\n"
            "Tweedie denoiser gives $\\hat{\\mathbf{S}}_0^{(k)}$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
        fw="semibold",
    )

    # Middle-bottom engine: Online spatial M-step
    eng_mstep = _box(
        ax,
        22.5,
        17.2,
        31.8,
        13.8,
        _t(
            lang,
            "2. 在线物理空间参数估（M 步）\n"
            "联合 $\\mathbf{Y}$ 与 $\\hat{\\mathbf{S}}_0^{(1..K)}$ 实时更新：\n"
            "• 混合矩阵 / 相对传递函数 $\\mathbf{A}_f$\n"
            "• 空间噪声协方差矩阵 $\\mathbf{\\Phi}_{n,f}$",
            "2. Online Spatial Physics (M-Step)\n"
            "Estimate from $\\mathbf{Y}$ and $\\hat{\\mathbf{S}}_0^{(1..K)}$:\n"
            "• Mixing matrix / RTFs $\\mathbf{A}_f$\n"
            "• Spatial noise covariance $\\mathbf{\\Phi}_{n,f}$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )

    # Right-bottom engine: Physical likelihood gradient
    eng_like = _box(
        ax,
        58.0,
        17.2,
        23.5,
        13.8,
        _t(
            lang,
            "3. 多通道物理似然梯度\n"
            "$\\nabla_{\\mathbf{S}_\\tau}\\log p(\\mathbf{Y}|\\mathbf{S}_\\tau)\\approx$\n"
            "$-\\nabla\\|\\mathbf{Y}-\\Sigma_k\\mathbf{A}_f\\hat{\\mathbf{S}}_0^{(k)}\\|^2_{\\mathbf{\\Phi}_n^{-1}}$",
            "3. Spatial Likelihood Grad\n"
            "$\\nabla_{\\mathbf{S}_\\tau}\\log p(\\mathbf{Y}|\\mathbf{S}_\\tau)\\approx$\n"
            "$-\\nabla\\|\\mathbf{Y}-\\Sigma_k\\mathbf{A}_f\\hat{\\mathbf{S}}_0^{(k)}\\|^2_{\\mathbf{\\Phi}_n^{-1}}$",
        ),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
        fw="semibold",
        linespacing=1.45,
    )

    # Right-top merge & update
    eng_step = _box(
        ax,
        58.0,
        38.5,
        23.5,
        11.8,
        _t(
            lang,
            "4. 后验引导步更新\n先验得分 + $\\zeta_\\tau\\cdot$物理似然\n更新 $\\mathbf{S}_{\\tau-1}^{(k)}$ 迭代回环",
            "4. Posterior Guided Step\nPrior score + $\\zeta_\\tau\\cdot$Likelihood\nUpdate $\\mathbf{S}_{\\tau-1}^{(k)}$ & repeat",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )

    # Far right output
    out_wav = _box(
        ax,
        85.0,
        30.5,
        13.0,
        14.8,
        _t(
            lang,
            "$\\tau=0$ 终止\niSTFT 合成\n各源波形\n$\\hat{s}_1..\\hat{s}_K$\n(无闷糊伪影)",
            "$\\tau=0$ Finish\niSTFT Synth\nSources\n$\\hat{s}_1..\\hat{s}_K$\n(Artifact-free)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    # Connections
    _arrow(ax, (y_in.x1, 44.2), (eng_prior.x0, 44.2), color=CHARCOAL, ls=":")
    _ortho_arrow(
        ax,
        [(y_in.cx, y_in.y0), (y_in.cx, 34.4), (eng_mstep.x0 + 6.0, 34.4), (eng_mstep.x0 + 6.0, eng_mstep.y1)],
        color=BLUE,
    )
    _arrow(ax, uni_in.right, eng_mstep.left, color=AMBER, ls="--")
    _arrow(ax, (eng_prior.cx + 4.0, eng_prior.y0), (eng_mstep.cx + 4.0, eng_mstep.y1), color=GREEN)
    _tag_label(ax, 46.2, 34.8, "$\\hat{\\mathbf{S}}_0^{(k)}$", color=GREEN, fc=AXES_BG)
    _arrow(ax, eng_mstep.right, eng_like.left, color=BLUE)
    _arrow(ax, eng_prior.right, eng_step.left, color=GREEN)
    _arrow(ax, eng_like.top, eng_step.bottom, color=RED)
    _tag_label(ax, 76.2, 34.8, _t(lang, "似然梯度", "Grad"), color=RED, fc=AXES_BG)
    _ortho_arrow(
        ax,
        [(eng_step.x1, eng_step.cy), (83.2, eng_step.cy), (83.2, 39.5), (out_wav.x0, 39.5)],
        color=GREEN,
    )

    # Loop-back arrow from eng_step to eng_prior along top
    _ortho_arrow(
        ax,
        [(eng_step.cx, eng_step.y1), (eng_step.cx, 53.0), (eng_prior.cx, 53.0), (eng_prior.cx, eng_prior.y1)],
        color=PURPLE,
        ls="--",
    )
    _tag_label(
        ax,
        54.0,
        53.0,
        _t(lang, "迭代送入下一步 $\\mathbf{S}_{\\tau-1}^{(k)}$（$\\tau \\leftarrow \\tau - 1$）", "Next step $\\mathbf{S}_{\\tau-1}^{(k)}$ ($\\tau \\leftarrow \\tau - 1$)"),
        color=PURPLE,
        fc=AXES_BG,
    )

    # Bottom summary comparison cards
    _box(
        ax,
        0.5,
        0.6,
        48.5,
        12.5,
        _t(
            lang,
            "ArrayDPS（ICML 2025, arXiv:2505.05657）\n"
            "• 仅单麦干声训扩散先验，跨任意阵无监督分离\n"
            "• 突破 ILRMA / FastMNMF 经典 NMF 谱先验上限。",
            "ArrayDPS (ICML 2025, arXiv:2505.05657)\n"
            "• 1-mic clean prior; unsupervised BSS on any array\n"
            "• Surpasses weak NMF priors of ILRMA / FastMNMF.",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    _box(
        ax,
        51.0,
        0.6,
        48.5,
        12.5,
        _t(
            lang,
            "Uni-ArrayDPS（2026, arXiv:2603.24810）与边界\n"
            "• 零训练即插即用精修判别输出，消除神经闷糊感\n"
            "• 数十步 NFE 开销大，仅离线母带、禁用于 RTC。",
            "Uni-ArrayDPS (2026, arXiv:2603.24810) & Limit\n"
            "• Training-free refinement removing disc. smearing\n"
            "• Multi-step NFE cost; offline only (not for RTC).",
        ),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
    )

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Xu, Wang et al., ICML 2025 (arXiv:2505.05657) 与 Xu et al., 2026 (arXiv:2603.24810)",
            "Redrawn after Xu, Wang et al., ICML 2025 (arXiv:2505.05657) & Xu et al., 2026 (arXiv:2603.24810)",
        ),
    )
    return fig


# ===========================================================================
# fig281: icoDOA & Attn-DPF Neural Tracking Architectures (Ch09)
# ===========================================================================
def build_fig281(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "神经声源追踪双范式：icoDOA 球面旋转等变与 Attn-DPF 可微粒子滤波",
            "Neural Sound Source Tracking: icoDOA SO(3)-Equivariant vs. Attn-DPF",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 64.0))

    # --- Top Panel (a): icoDOA ---
    _draw_group(
        ax,
        0.5,
        34.0,
        99.0,
        29.5,
        title=_t(
            lang,
            "(a) icoDOA（TASLP 2023/2024）：正二十面体 5 菱形图块 60 重旋转等变 + 可微 soft-argmax",
            "(a) icoDOA (TASLP 2023/2024): Icosahedral 5-Chart 60-Fold Equivariance + Soft-Argmax",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    i1 = _box(
        ax,
        2.0,
        45.2,
        15.0,
        12.0,
        _t(lang, "多麦逐帧输入\n正二十面体\n均匀球面网格\nSRP-PHAT 图", "Multi-Mic Input\nIcosahedral\nUniform Sphere\nSRP-PHAT Map"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )

    # Geometric 5-rhombus charts visual box
    _draw_group(
        ax,
        18.8,
        43.8,
        22.8,
        14.6,
        title=_t(lang, "展开 5 张 2D 菱形图块", "5 Flattened 2D Charts"),
        ec=AMBER,
        fc=TINT_AMBER,
        title_color=AMBER,
        zorder=1.5,
    )
    # Draw 5 tilted rhombus charts inside
    for idx in range(5):
        bx = 20.5 + idx * 3.65
        poly = Polygon(
            [(bx, 47.4), (bx + 2.3, 47.4), (bx + 3.6, 52.8), (bx + 1.3, 52.8)],
            closed=True,
            facecolor=TINT_BLUE if idx % 2 == 0 else AXES_BG,
            edgecolor=BLUE,
            linewidth=1.0,
            zorder=3.0,
        )
        ax.add_patch(poly)
    ax.text(
        30.2,
        45.5,
        _t(lang, "消除极点拉伸 $[B,5,C,H,W]$", "No polar warp $[B,5,C,H,W]$"),
        ha="center",
        va="center",
        fontsize=FS_SMALL,
        color=INK,
        zorder=4.0,
    )

    i3 = _box(
        ax,
        43.8,
        45.2,
        24.2,
        12.0,
        _t(
            lang,
            "IcoCNN 等变编码器\n标准 2D 卷积 + 图块几何拼接填充\n严格保 60 重三维旋转等变 $SO(3)$\n输出顶点概率分布 $p(\\mathbf{v}_i)$",
            "IcoCNN Equivariant Encoder\n2D Conv + Chart-Boundary Pad\nStrict 60-fold $SO(3)$ equivariance\nOutputs vertex prob. $p(\\mathbf{v}_i)$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
        fw="semibold",
    )
    i4 = _box(
        ax,
        70.5,
        45.2,
        27.5,
        12.0,
        _t(
            lang,
            "可微 soft-argmax 球面回归\n"
            "$\\hat{\\mathbf{y}}=\\bar{\\mathbf{v}}/\\|\\bar{\\mathbf{v}}\\|_2,\\;\\bar{\\mathbf{v}}=\\Sigma_i p_i\\mathbf{v}_i$\n"
            "取代 FC $[B,T,3]$｜$T_{60}=1.5\\,\\mathrm{s}$ < 10°",
            "Differentiable Soft-Argmax\n"
            "$\\hat{\\mathbf{y}}=\\bar{\\mathbf{v}}/\\|\\bar{\\mathbf{v}}\\|_2,\\;\\bar{\\mathbf{v}}=\\Sigma_i p_i\\mathbf{v}_i$\n"
            "No FC $[B,T,3]$ | $T_{60}=1.5\\,\\mathrm{s}$ < 10°",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
        linespacing=1.38,
    )

    _arrow(ax, i1.right, (18.8, 51.2), color=CHARCOAL)
    _arrow(ax, (41.6, 51.2), i3.left, color=AMBER)
    _arrow(ax, i3.right, i4.left, color=BLUE)

    _box(
        ax,
        2.0,
        35.3,
        96.0,
        6.0,
        _t(
            lang,
            "训练与边界：仅靠 gpuRIR 动态仿真即可零实录迁移至真实阵列（规避 $\\pm 180^\\circ$ 跳变）；原生单声源追踪，多人交叉须接多峰解码或 RFS。",
            "Training & Limit: Trains solely on gpuRIR sims (no ±180° wrap); native single-source, needs RFS for multi-source crossing.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
    )

    # --- Bottom Panel (b): Attn-DPF ---
    _draw_group(
        ax,
        0.5,
        0.5,
        99.0,
        31.8,
        title=_t(
            lang,
            "(b) Attn-DPF（IEEE OJSP 2024）：自注意状态转移 + 交叉注意量测更新 + 可微软重采样",
            "(b) Attn-DPF (IEEE OJSP 2024): Self-Attn Transition + Cross-Attn Update + Soft Resampling",
        ),
        ec=PURPLE,
        fc=AXES_BG,
        title_color=PURPLE,
    )

    p_obs = _box(
        ax,
        2.0,
        13.4,
        16.2,
        10.2,
        _t(lang, "多麦声学量测\nGCC-PHAT / GCF\nCNN 编码嵌入\n$\\mathbf{o}_t\\in\\mathbb{R}^D$", "Acoustic Obs.\nGCC-PHAT / GCF\nCNN Encoder\n$\\mathbf{o}_t\\in\\mathbb{R}^D$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )
    p_sa = _box(
        ax,
        21.2,
        13.4,
        23.0,
        10.2,
        _t(
            lang,
            "1. Self-Attention 转移\n沿粒子历史序列自注意\n学非线性运动学 $\\tilde{\\mathbf{x}}_t^{(i)}$\n(替代手工 CV/Langevin)",
            "1. Self-Attn Transition\nAttend particle history\nLearn kinematics $\\tilde{\\mathbf{x}}_t^{(i)}$\n(No fixed CV/Langevin)",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    p_ca = _box(
        ax,
        47.2,
        13.4,
        24.2,
        10.2,
        _t(
            lang,
            "2. Cross-Attention 更新\nQuery: 预测粒子 $\\tilde{\\mathbf{x}}_t^{(i)}$\nKey/Val: 声学特征 $\\mathbf{o}_t$\n预测对数似然更新 $w_t^{(i)}$",
            "2. Cross-Attn Update\nQuery: particles $\\tilde{\\mathbf{x}}_t^{(i)}$\nKey/Val: audio $\\mathbf{o}_t$\nUpdate weights $w_t^{(i)}$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )
    p_sr = _box(
        ax,
        74.4,
        13.4,
        23.6,
        10.2,
        _t(
            lang,
            "3. 可微软重采样与输出\n$\\tilde{w}_t^{(i)}=\\alpha w_t^{(i)}+(1-\\alpha)/N_p$\n保留端到端梯度通路\n$\\hat{\\mathbf{x}}_t=\\Sigma_i\\, w_t^{(i)}\\mathbf{x}_t^{(i)}$",
            "3. Soft Resampling & Out\n$\\tilde{w}_t^{(i)}=\\alpha w_t^{(i)}+(1-\\alpha)/N_p$\nPreserves gradient path\n$\\hat{\\mathbf{x}}_t=\\Sigma_i\\, w_t^{(i)}\\mathbf{x}_t^{(i)}$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    _arrow(ax, p_sa.right, p_ca.left, color=BLUE)
    _arrow(ax, p_ca.right, p_sr.left, color=PURPLE)

    # Obs o_t routed cleanly below p_sa to Cross-Attention
    _ortho_arrow(
        ax,
        [(p_obs.cx, p_obs.y0), (p_obs.cx, 10.4), (p_ca.cx, 10.4), (p_ca.cx, p_ca.y0)],
        color=AMBER,
    )
    _tag_label(ax, 34.0, 10.4, _t(lang, "声学特征 $\\mathbf{o}_t$ 作为 Key/Value 注入", "Acoustic $\\mathbf{o}_t$ as Key/Value"), color=AMBER, fc=AXES_BG)

    # Particle recursion feedback along top
    _ortho_arrow(
        ax,
        [(p_sr.cx, p_sr.y1), (p_sr.cx, 25.8), (p_sa.cx, 25.8), (p_sa.cx, p_sa.y1)],
        color=GREEN,
        ls="--",
    )
    _tag_label(
        ax,
        59.0,
        25.8,
        _t(lang, "递归缓存 $N_p$ 粒子状态与权重 $\\{\\mathbf{x}_t^{(i)}, w_t^{(i)}\\}$", "Recurse $N_p$ particles & weights $\\{\\mathbf{x}_t^{(i)}, w_t^{(i)}\\}$"),
        color=GREEN,
        fc=AXES_BG,
    )

    _box(
        ax,
        2.0,
        1.7,
        96.0,
        6.2,
        _t(
            lang,
            "端到端可微反传：轨迹真值 MAE/MSE 联合优化 CNN 量测器 + Self-Attn 转移 + Cross-Attn 似然；\n"
            "AV16.3 真录 MAE 全面超越经典 Langevin PF 与非注意力 DPF；长静音期仍需视觉或标签 RFS 补锚。",
            "End-to-End Gradients: Trajectory loss jointly tunes CNN + Self-Attn + Cross-Attn via soft resampling;\n"
            "beats classical Langevin PF & DPF on AV16.3; prolonged silence still needs visual or labeled RFS anchor.",
        ),
        fc=TINT_RED,
        ec=RED,
        ls=":",
        fs=FS_SMALL,
    )

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Díaz-Guerra et al., 2023/2024 (arXiv:2203.16940) 与 Zhao et al., IEEE OJSP 2024 (DOI: 10.1109/OJSP.2024.3363649)",
            "Redrawn after Díaz-Guerra et al., 2023/2024 (arXiv:2203.16940) & Zhao et al., IEEE OJSP 2024 (DOI: 10.1109/OJSP.2024.3363649)",
        ),
    )
    return fig


# ===========================================================================
# fig282: ROAM-ASD Memory Tracking & RoboHEARD Embodied Robot Audition (Ch09)
# ===========================================================================
def build_fig282(lang: str) -> matplotlib.figure.Figure:
    fig = plt.figure(figsize=(FIG_W, 6.05), facecolor=PAPER_BG)
    set_clean_suptitle(
        fig,
        _t(
            lang,
            "2026 开放世界与具身机器人听觉追踪：ROAM-ASD 声纹保号与 RoboHEARD 架构",
            "2026 Open-World & Embodied Robot Tracking: ROAM-ASD & RoboHEARD",
        ),
        fontsize=FS_SUP,
        y=0.975,
    )

    ax = fig.add_axes([0.012, 0.055, 0.976, 0.875])
    _setup_canvas_ax(ax, (0.0, 100.0), (0.0, 64.0))

    # --- Top Panel (a): ROAM-ASD + Speaker Memory Closed-Loop ---
    _draw_group(
        ax,
        0.5,
        34.0,
        99.0,
        29.5,
        title=_t(
            lang,
            "(a) ROAM-ASD（2609.26648）+ 声纹记忆保号视听追踪闭环（抗遮挡/出画零掉号）",
            "(a) ROAM-ASD (2609.26648) + Speaker-Memory AV Tracking Loop (Occlusion-Robust ID)",
        ),
        ec=PURPLE,
        fc=AXES_BG,
        title_color=PURPLE,
    )

    r_vis = _box(
        ax,
        2.0,
        51.6,
        19.5,
        6.4,
        _t(lang, "视频人脸 / 唇动 ROI\n（允许遮挡/黑屏/出画）", "Face / Lip Video ROI\n(May occlude / exit FOV)"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )
    r_aud = _box(
        ax,
        2.0,
        43.8,
        19.5,
        6.4,
        _t(lang, "单麦 / 多麦空间 DOA\n（补足画外与视觉盲区）", "Single/Multi-Mic DOA\n(Covers off-screen speech)"),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )
    r_spk = _box(
        ax,
        2.0,
        35.8,
        19.5,
        6.6,
        _t(lang, "在线声纹注册记忆库\n（锚定说话人身份嵌入）", "Speaker Memory Bank\n(Online voiceprint IDs)"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )

    r_fuse = _box(
        ax,
        25.8,
        41.2,
        28.2,
        16.8,
        _t(
            lang,
            "弹性跨模态融合引擎\n"
            "• 模态无关查询 Token\n"
            "• 遮挡置信度动态门控\n"
            "• 任意子传感器缺失不崩溃\n"
            "（画内靠唇动 · 画外切声学+声纹）",
            "Flexible Multimodal Fusion\n"
            "• Modality-agnostic queries\n"
            "• Occlusion confidence gate\n"
            "• Robust to missing sensors\n"
            "(In-FOV lips · Off-FOV DOA+ID)",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fs=FS_SMALL,
        fw="semibold",
    )

    r_track = _box(
        ax,
        58.0,
        41.2,
        19.2,
        16.8,
        _t(
            lang,
            "跨遮挡身份记忆闭环\n关联物理轨迹 ID\n与声纹身份 ID\n重入画面零掉号\n（大幅压降 IDSW）",
            "Memory ID Loop\nBinds physical track\nto voiceprint ID\nZero ID-loss re-entry\n(Cuts IDSW sharply)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    r_out = _box(
        ax,
        80.8,
        41.2,
        17.2,
        16.8,
        _t(
            lang,
            "开放世界输出\n• 逐人活跃概率\n(ASD 置信度)\n• 连续 3D 轨迹\n与稳定身份 ID",
            "Open-World Out\n• Per-person ASD\nactivity prob.\n• Stable 3D tracks\n& locked IDs",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_SMALL,
    )

    _arrow(ax, r_vis.right, (r_fuse.x0, 54.8), color=BLUE)
    _arrow(ax, r_aud.right, (r_fuse.x0, 47.0), color=GREEN)
    _arrow(ax, r_spk.right, (r_fuse.x0, 43.2), color=AMBER)
    _arrow(ax, r_fuse.right, r_track.left, color=PURPLE)
    _arrow(ax, r_track.right, r_out.left, color=GREEN)

    # Closed-loop update back to speaker memory
    _ortho_arrow(
        ax,
        [(r_track.cx, r_track.y0), (r_track.cx, 37.6), (r_spk.x1, 37.6)],
        color=AMBER,
        ls="--",
    )
    _tag_label(
        ax,
        43.5,
        37.6,
        _t(lang, "高置信发言帧在线刷新声纹记忆（严控 <1 s 误污染）", "High-conf. speech updates memory (guard <1 s noise)"),
        color=AMBER,
        fc=AXES_BG,
    )

    # --- Bottom Panel (b): RoboHEARD Embodied Robot Architecture ---
    _draw_group(
        ax,
        0.5,
        0.5,
        99.0,
        31.8,
        title=_t(
            lang,
            "(b) RoboHEARD（2612.40614）：具身服务机器人本体状态 + 头部多麦自噪感知定位与 ASR 评测架构",
            "(b) RoboHEARD (2612.40614): Embodied Robot Ego-State + Head Array Ego-Noise-Aware Tracking",
        ),
        ec=BLUE,
        fc=AXES_BG,
        title_color=BLUE,
    )

    b_mic = _box(
        ax,
        2.0,
        19.6,
        20.5,
        7.8,
        _t(lang, "头部/机身多麦阵列\n近场电机/风扇自噪\n(局部 SNR -10～-20 dB)", "Head/Body Mic Array\nNear-field ego-noise\n(Local SNR -10 to -20 dB)"),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
    )
    b_ego = _box(
        ax,
        2.0,
        10.5,
        20.5,
        7.8,
        _t(lang, "本体状态与 6-DoF 位姿\n关节速度/PWM/IMU\n颈部旋转阵 $\\mathbf{R}_{WA}(t)$", "Ego-State & 6-DoF Pose\nJoint vel./PWM/IMU\nHead rot. $\\mathbf{R}_{WA}(t)$"),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )
    b_cam = _box(
        ax,
        2.0,
        1.8,
        20.5,
        7.4,
        _t(lang, "多视角同步 RGB 相机\n（硬同步时间戳总线）", "Synced Multi-View RGB\n(Hardware PTP sync)"),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
    )

    b_clean = _box(
        ax,
        26.5,
        15.0,
        23.5,
        12.4,
        _t(
            lang,
            "1. 本体自噪感知抑制\n运动学 SCM 字典 / 谐波陷波\n+ 开放集免标注自噪分离\n(抵消舵机/步态冲击)",
            "1. Ego-Noise Suppression\nKinematic SCM / Notch\n+ Open-set ego separation\n(Motor & gait impact)",
        ),
        fc=TINT_RED,
        ec=RED,
        fs=FS_SMALL,
    )
    b_comp = _box(
        ax,
        26.5,
        1.8,
        23.5,
        11.2,
        _t(
            lang,
            "2. 自运动坐标系补偿\n$\\mathbf{R}_{WA}(t)$ 将相对 DOA\n映射回世界坐标系\n(防机器人转头甩飞轨迹)",
            "2. Ego-Motion Comp.\nMap relative DOA via\n$\\mathbf{R}_{WA}(t)$ to world frame\n(Stops head-turn drift)",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_SMALL,
    )

    b_avt = _box(
        ax,
        54.0,
        9.8,
        20.8,
        17.6,
        _t(
            lang,
            "3. 多说话人 3D 视听追踪\n& 目标波束成形\n\n融合补偿后 DOA 与\n同步视频应对环绕\n多人重叠与频繁遮挡",
            "3. Multi-Speaker 3D\nAV Tracking & BF\n\nFuses world DOA +\nvideo under 360°\noverlap & occlusion",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_SMALL,
        fw="semibold",
    )

    b_asr = _box(
        ax,
        78.5,
        9.8,
        19.5,
        17.6,
        _t(
            lang,
            "4. 端到端三层评测\n• 追踪层：\n3D MAE/MOTA/IDSW\n• 前端层：SI-SDR\n• 识别层：\ncpWER / tcpWER",
            "4. 3-Tier Evaluation\n• Tracking:\n3D MAE/MOTA/IDSW\n• Frontend: SI-SDR\n• Multi-Spk ASR:\ncpWER / tcpWER",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_SMALL,
    )

    _box(
        ax,
        54.0,
        1.8,
        44.0,
        6.4,
        _t(
            lang,
            "端侧部署红线：ROS 2 隔离核低抖动实时流水线\n（Jetson / SoC 平台），严禁离线整句重模型。",
            "Edge Constraint: Low-jitter ROS 2 real-time\npipeline (Jetson/SoC); no offline batch models.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fs=FS_SMALL,
        rounding=0.5,
    )

    _arrow(ax, b_mic.right, (b_clean.x0, 23.5), color=RED)
    _arrow(ax, (b_ego.x1, 16.5), (b_clean.x0, 17.5), color=AMBER, ls="--")
    _arrow(ax, (b_ego.x1, 11.8), (b_comp.x0, 10.5), color=AMBER)
    _arrow(ax, b_clean.right, (b_avt.x0, 21.2), color=RED)
    _arrow(ax, (b_comp.x1, 10.5), (b_avt.x0, 14.0), color=AMBER)
    _ortho_arrow(
        ax,
        [(b_cam.x1, 5.5), (24.5, 5.5), (24.5, 13.8), (52.0, 13.8), (52.0, 11.2), (b_avt.x0, 11.2)],
        color=BLUE,
        ls="--",
    )
    _arrow(ax, b_avt.right, b_asr.left, color=GREEN)

    _add_credit_footer(
        fig,
        _t(
            lang,
            "改绘自 Wang et al., 2026 (ROAM-ASD, arXiv:2609.26648 & 2610.33127) 与 RoboHEARD, 2026 (arXiv:2612.40614)",
            "Redrawn after Wang et al., 2026 (ROAM-ASD, arXiv:2609.26648 & 2610.33127) & RoboHEARD, 2026 (arXiv:2612.40614)",
        ),
    )
    return fig


# ===========================================================================
# Registry, metadata & CLI
# ===========================================================================
FIGURE_SPECS: tuple[tuple[str, Callable[[str], matplotlib.figure.Figure], str, str], ...] = (
    (
        "fig273_nkf_aec_and_metaaf_arch.png",
        build_fig273,
        "Yang et al. 2022 (arXiv:2207.11388) & Casebeer et al. 2023 (arXiv:2204.11942)",
        "independent_vector_redraw",
    ),
    (
        "fig274_deepvqe_alignblock_ccm_arch.png",
        build_fig274,
        "Indenbom et al. 2023 (arXiv:2306.03177, Figs. 1-2)",
        "independent_vector_redraw_A3",
    ),
    (
        "fig275_echofree_and_vstfnlms_arch.png",
        build_fig275,
        "Li et al. 2025 (arXiv:2508.06271) & Zhang et al. IWAENC 2026 (arXiv:2610.09655)",
        "independent_vector_redraw",
    ),
    (
        "fig276_sgmse_and_storm_arch.png",
        build_fig276,
        "Richter et al. 2023 (arXiv:2208.05830) & Lemercier et al. 2023 (arXiv:2212.11851)",
        "independent_vector_redraw",
    ),
    (
        "fig277_sbve_and_streamfm_arch.png",
        build_fig277,
        "Jukic et al. 2024 (arXiv:2407.16074) & Richter et al. 2025/2026 (arXiv:2512.19442)",
        "independent_vector_redraw",
    ),
    (
        "fig278_convtasnet_mossformer2_arch.png",
        build_fig278,
        "Luo & Mesgarani 2019 (arXiv:1809.07454) & Zhao et al. 2024 (arXiv:2312.11825)",
        "independent_vector_redraw_A3",
    ),
    (
        "fig279_tflocoformer_and_tiger_arch.png",
        build_fig279,
        "Saijo et al. 2024 (arXiv:2408.03440) & Xu et al. ICLR 2025 (arXiv:2410.01469)",
        "independent_vector_redraw",
    ),
    (
        "fig280_arraydps_uniarraydps_arch.png",
        build_fig280,
        "Xu, Wang et al. ICML 2025 (arXiv:2505.05657) & Xu et al. 2026 (arXiv:2603.24810)",
        "independent_vector_redraw",
    ),
    (
        "fig281_icodoa_and_attndpf_arch.png",
        build_fig281,
        "Diaz-Guerra et al. 2023/2024 (arXiv:2203.16940) & Zhao et al. IEEE OJSP 2024 (10.1109/OJSP.2024.3363649)",
        "independent_vector_redraw",
    ),
    (
        "fig282_roamasd_and_roboheard_arch.png",
        build_fig282,
        "Wang et al. 2026 (arXiv:2609.26648, 2610.33127) & RoboHEARD 2026 (arXiv:2612.40614)",
        "independent_vector_redraw",
    ),
)

FIGURE_FILENAMES: tuple[str, ...] = tuple(spec[0] for spec in FIGURE_SPECS)
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    spec[0]: spec[1] for spec in FIGURE_SPECS
}
QUANTIZE_MAP: dict[str, bool] = {spec[0]: True for spec in FIGURE_SPECS}
PAPER_META_MAP: dict[str, tuple[str, str]] = {
    spec[0]: (spec[2], spec[3]) for spec in FIGURE_SPECS
}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_metadata(filename: str, lang: str) -> dict[str, str]:
    self_path = Path(__file__).resolve()
    style_path = ROOT / "scripts/plot_style.py"
    paper_source, compliance = PAPER_META_MAP[filename]
    inputs = {
        SOURCE_SCRIPT_REL: _sha256_file(self_path),
        "scripts/plot_style.py": _sha256_file(style_path),
    }
    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": SOURCE_SCRIPT_REL,
        "SourceScriptDigest": _sha256_file(self_path),
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
        "Language": lang,
        "PaperSource": paper_source,
        "RedrawCompliance": compliance,
    }


def _check_english_cjk(fig: matplotlib.figure.Figure) -> list[str]:
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen or not artist.get_visible():
            continue
        seen.add(id(artist))
        txt = artist.get_text()
        if txt and txt.strip() and _CJK_OR_FULLWIDTH_RE.search(txt):
            offenders.append(" ".join(txt.split()))
    return offenders


def _check_markup_hygiene(fig: matplotlib.figure.Figure, lang: str) -> list[str]:
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen or not artist.get_visible():
            continue
        seen.add(id(artist))
        txt = artist.get_text()
        if not txt or not txt.strip():
            continue
        plain = _MATH_SPAN_RE.sub(" ", txt)
        compact = " ".join(txt.split())
        bare = _BARE_SUB_SUP_RE.findall(plain)
        if bare:
            offenders.append(f"bare sub/sup {bare} in {compact!r}")
        if "->" in txt:
            offenders.append(f"ASCII arrow in {compact!r}")
        if lang == "zh" and "~" in plain:
            offenders.append(f"ASCII '~' in zh text {compact!r}")
    return offenders


def _parse_langs(raw_lang: str) -> tuple[str, ...]:
    norm = raw_lang.strip().lower()
    if norm == "both":
        return ("zh", "en")
    if norm in ("zh", "en"):
        return (norm,)
    raise ValueError(f"Unsupported --lang={raw_lang!r}; expected 'zh', 'en', or 'both'.")


def _normalize_only(only_filters: list[str] | str | None) -> list[str] | None:
    if not only_filters:
        return None
    items = [only_filters] if isinstance(only_filters, str) else list(only_filters)
    toks: list[str] = []
    for item in items:
        for part in str(item).split(","):
            t = part.strip()
            if t:
                toks.append(t)
    return toks or None


def _matches_filter(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
        if not _FIG_NUM_TOKEN_RE.match(tok) and filename.startswith(tok):
            return True
    return False


def generate(langs: tuple[str, ...], only_tokens: list[str] | None = None, strict: bool = True) -> int:
    failures: list[str] = []
    total_kib = 0.0
    count = 0

    for lang in langs:
        apply_book_style(lang=lang)
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)

        for filename, builder, _, _ in FIGURE_SPECS:
            if not _matches_filter(filename, only_tokens):
                continue

            fig = builder(lang)
            fig.patch.set_facecolor(PAPER_BG)

            # Strip any accidental numeric prefixes
            sup = getattr(fig, "_suptitle", None)
            if sup is not None and sup.get_text():
                sup.set_text(strip_figure_prefix(sup.get_text()))

            gate_issues = check_figure_text_collisions(fig, strict_gates=True)
            cjk_hits = _check_english_cjk(fig) if lang == "en" else []
            hyg_hits = _check_markup_hygiene(fig, lang)

            meta = build_metadata(filename, lang)
            dest = out_dir / filename

            try:
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=True,
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=0.10,
                    facecolor=PAPER_BG,
                    close=True,
                    strict_layout=(len(gate_issues) == 0),
                )
            except FigureLayoutError as exc:
                failures.append(f"{out_dir.name}/{filename}: {exc}")
                plt.close(fig)
                print(f"[FAIL] {out_dir.name}/{filename}: {exc}")
                continue

            os.chmod(dest, 0o644)
            size_kib = dest.stat().st_size / 1024.0
            total_kib += size_kib
            count += 1

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
            w_in = px_w / float(DPI)
            h_in = px_h / float(DPI)

            tags: list[str] = []
            if gate_issues:
                tags.append(f"GATES={len(gate_issues)}")
                for item in gate_issues:
                    failures.append(
                        f"{out_dir.name}/{filename} [{item.get('gate', 'BASE')}/{item['kind']}]: {item['detail']}"
                    )
            if cjk_hits:
                tags.append(f"CJK={len(cjk_hits)}")
                failures.append(f"{out_dir.name}/{filename} [CJK]: {cjk_hits}")
            if hyg_hits:
                tags.append(f"HYGIENE={len(hyg_hits)}")
                failures.append(f"{out_dir.name}/{filename} [HYGIENE]: {hyg_hits}")
            if mode != "P":
                tags.append(f"MODE={mode}")
                failures.append(f"{out_dir.name}/{filename}: expected mode 'P', got {mode!r}")
            if w_in > MAX_FIGURE_WIDTH + 1e-6:
                tags.append(f"W={w_in:.2f}in")
                failures.append(f"{out_dir.name}/{filename}: width {w_in:.2f} in > {MAX_FIGURE_WIDTH:.2f} in")
            if size_kib > MAX_SIZE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB")
                failures.append(f"{out_dir.name}/{filename}: size {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB")

            tag_str = "OK" if not tags else ", ".join(tags)
            rel = dest.relative_to(ROOT).as_posix()
            print(
                f"{rel:56s} {size_kib:6.1f} KiB  {mode}  {px_w}x{px_h} ({w_in:.2f}x{h_in:.2f} in)  [{tag_str}]"
            )

    print(
        f"\n[v3_paper_redraws_part2] Generated {count} PNG(s), total {total_kib:.1f} KiB, failures={len(failures)}."
    )
    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        if strict:
            return 1
    return 0


def verify(langs: tuple[str, ...], only_tokens: list[str] | None = None) -> int:
    self_sha = _sha256_file(Path(__file__).resolve())
    style_sha = _sha256_file(ROOT / "scripts/plot_style.py")
    checked = 0
    total_bytes = 0
    errors: list[str] = []

    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for filename, _, _, _ in FIGURE_SPECS:
            if not _matches_filter(filename, only_tokens):
                continue
            dest = out_dir / filename
            rel = dest.relative_to(ROOT).as_posix()
            checked += 1

            if not dest.is_file():
                errors.append(f"{rel}: missing file")
                continue
            fsize = dest.stat().st_size
            total_bytes += fsize
            size_kib = fsize / 1024.0
            if size_kib > MAX_SIZE_KIB:
                errors.append(f"{rel}: {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB")

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
                info = dict(img.info)
                dpi_val = info.get("dpi")

            if mode != "P":
                errors.append(f"{rel}: expected mode 'P' (256-color), got {mode!r}")
            if not dpi_val or abs(float(dpi_val[0]) - DPI) > 1.0:
                errors.append(f"{rel}: expected DPI~{DPI}, got {dpi_val!r}")
            else:
                w_in = px_w / float(dpi_val[0])
                if w_in > MAX_FIGURE_WIDTH + 1e-6 or w_in < 8.4:
                    errors.append(f"{rel}: width {w_in:.2f} in out of expected range")

            if info.get("FigureFilename") != filename:
                errors.append(f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})")
            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                errors.append(f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})")
            if info.get("SourceScriptDigest") != self_sha:
                errors.append(f"{rel}: SourceScriptDigest stale or missing")
            raw_inputs = info.get("GeneratorInputs")
            if not raw_inputs:
                errors.append(f"{rel}: GeneratorInputs missing")
            else:
                try:
                    parsed = json.loads(raw_inputs)
                    if parsed.get(SOURCE_SCRIPT_REL) != self_sha:
                        errors.append(f"{rel}: GeneratorInputs[{SOURCE_SCRIPT_REL}] stale")
                    if parsed.get("scripts/plot_style.py") != style_sha:
                        errors.append(f"{rel}: GeneratorInputs[scripts/plot_style.py] stale")
                except json.JSONDecodeError:
                    errors.append(f"{rel}: GeneratorInputs invalid JSON")

    print(
        f"[check] Verified {checked} PNG(s), total {total_bytes / 1024.0:.1f} KiB, errors={len(errors)}."
    )
    for err in errors:
        print(f"  FAIL: {err}")
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate and verify v3.0 paper redraws Part 2 (fig273–fig282, Ch06–Ch09)."
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language variant(s) to generate or check (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter by figure prefix or filename (e.g. --only fig274,fig277).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification of generated PNG mode, DPI, size, and provenance metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 10 registered figures and exit.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Print all gate issues without exiting non-zero.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0

    langs = _parse_langs(args.lang)
    only_tokens = _normalize_only(args.only)

    if args.check:
        return verify(langs=langs, only_tokens=only_tokens)
    return generate(langs=langs, only_tokens=only_tokens, strict=not args.no_strict)


if __name__ == "__main__":
    raise SystemExit(main())
