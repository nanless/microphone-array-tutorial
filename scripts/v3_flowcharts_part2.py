# -*- coding: utf-8 -*-
"""v3.0 Native Bilingual Vector Flowcharts — Part 2 (Ch06–Ch09, fig232–fig242).

Generates 11 publication-grade native bilingual vector flowcharts covering
Chapters 06–09:
  1. fig232_pbfdaf_pbfdkf_aec_flow.png
  2. fig233_webrtc_aec3_state_machine_flow.png
  3. fig234_neural_aec_train_infer_flow.png
  4. fig235_wpe_rlswpe_wpd_flow.png
  5. fig236_diffusion_and_streamfm_flow.png
  6. fig237_auxiva_ilrma_fastmnmf2_flow.png
  7. fig238_gss_three_lane_meeting_flow.png
  8. fig239_upit_css_graphpit_flow.png
  9. fig240_ukf_pf_jpda_mht_tracking_flow.png
 10. fig241_gmphd_lmb_oosm_lifecycle_flow.png
 11. fig242_odas_pipeline_and_imu_tracking_flow.png

Usage (from repository root):
    .venv/bin/python scripts/v3_flowcharts_part2.py --lang both
    .venv/bin/python scripts/v3_flowcharts_part2.py --lang zh --only fig233
    .venv/bin/python scripts/v3_flowcharts_part2.py --check
    .venv/bin/python scripts/v3_flowcharts_part2.py --list
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable, Sequence

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon
import matplotlib.pyplot as plt
import matplotlib.text as mtext
from PIL import Image

try:
    from scripts.plot_style import (
        A4_TEXT_WIDTH_IN,
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        FigureLayoutError,
        GREEN,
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
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        A4_TEXT_WIDTH_IN,
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        FigureLayoutError,
        GREEN,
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
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Constants & visual typography scale (guaranteed A4 >= 7.5 pt at width ~9.2 in)
# ---------------------------------------------------------------------------
SOURCE_SCRIPT_REL = "scripts/v3_flowcharts_part2.py"
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

FIG_W = 9.0
DPI = 200
PAD_INCHES = 0.10
MAX_FILE_KIB = 180.0
MIN_A4_PT_TARGET = 7.5

# At width 9.0 in (+0.2 in tight padding -> ~9.2 in), 10.8 * 6.5 / 9.2 = 7.63 pt >= 7.5 pt
FS_SUP = 14.0
FS_LANE = 11.4
FS_CARD_TITLE = 11.0
FS_CARD_BODY = 10.8
FS_EDGE = 10.8
FS_FOOTER = 10.8

_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)
_FIG_NUM_TOKEN_RE = re.compile(r"^fig\d+$")

FIGURE_FILENAMES: tuple[str, ...] = (
    "fig232_pbfdaf_pbfdkf_aec_flow.png",
    "fig233_webrtc_aec3_state_machine_flow.png",
    "fig234_neural_aec_train_infer_flow.png",
    "fig235_wpe_rlswpe_wpd_flow.png",
    "fig236_diffusion_and_streamfm_flow.png",
    "fig237_auxiva_ilrma_fastmnmf2_flow.png",
    "fig238_gss_three_lane_meeting_flow.png",
    "fig239_upit_css_graphpit_flow.png",
    "fig240_ukf_pf_jpda_mht_tracking_flow.png",
    "fig241_gmphd_lmb_oosm_lifecycle_flow.png",
    "fig242_odas_pipeline_and_imu_tracking_flow.png",
)


# ---------------------------------------------------------------------------
# Reusable flowchart drawing primitives (warm-paper vector style, Gate A–E safe)
# ---------------------------------------------------------------------------
def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _make_canvas(
    lang: str,
    title_zh: str,
    title_en: str,
    *,
    fig_h: float = 5.6,
    y_max: float = 62.0,
    top_margin: float = 0.90,
) -> tuple[matplotlib.figure.Figure, plt.Axes]:
    """Create a warm-paper full-bleed vector flowchart canvas in [0, 100] x [0, y_max]."""
    apply_book_style(lang=lang)
    fig = plt.figure(figsize=(FIG_W, fig_h), dpi=DPI, facecolor=PAPER_BG)
    ax = fig.add_axes([0.01, 0.015, 0.98, top_margin - 0.015])
    ax.set_facecolor(PAPER_BG)
    ax.set_xlim(0.0, 100.0)
    ax.set_ylim(0.0, y_max)
    ax.axis("off")
    set_clean_suptitle(
        fig,
        _t(lang, title_zh, title_en),
        fontsize=FS_SUP,
        fontweight="semibold",
        color=INK,
        y=0.965,
    )
    return fig, ax


def _draw_lane(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    *,
    color: str = BLUE,
    fill: str | None = None,
    ls: str = "--",
    lw: float = 1.15,
    zorder: float = 1.0,
) -> dict[str, float]:
    """Draw a rounded swimlane container with an interior top-left title pill."""
    bg = fill if fill is not None else PAPER_BG
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=1.1",
        facecolor=bg,
        edgecolor=color,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    # Place title pill cleanly inside top-left corner so Gate A containment always holds
    ax.text(
        x + 1.4,
        y + h - 1.35,
        title,
        ha="left",
        va="top",
        fontsize=FS_LANE,
        fontweight="semibold",
        color=color,
        zorder=zorder + 1.0,
        bbox={
            "boxstyle": "round,pad=0.22,rounding_size=0.25",
            "facecolor": AXES_BG,
            "edgecolor": color,
            "linewidth": 0.85,
            "alpha": 0.96,
        },
    )
    return {
        "x0": x,
        "y0": y,
        "x1": x + w,
        "y1": y + h,
        "cx": x + w / 2.0,
        "cy": y + h / 2.0,
    }


def _draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str = "",
    *,
    color: str = BLUE,
    fill: str | None = None,
    lw: float = 1.35,
    title_fs: float = FS_CARD_TITLE,
    body_fs: float = FS_CARD_BODY,
    title_color: str | None = None,
    linespacing: float = 1.12,
    zorder: float = 3.0,
) -> dict[str, Any]:
    """Draw a warm-paper rounded flowchart card and return anchor coordinates."""
    bg = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    tcol = title_color if title_color is not None else color
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.85",
        facecolor=bg,
        edgecolor=color,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)

    cx = x + w / 2.0
    cy = y + h / 2.0
    if body:
        # Anchor title near top pad and body near bottom pad so spare height separates them cleanly
        pad_top = 0.45
        pad_bot = 0.45
        ax.text(
            cx,
            y + h - pad_top,
            title,
            ha="center",
            va="top",
            fontsize=title_fs,
            fontweight="semibold",
            color=tcol,
            linespacing=1.08,
            zorder=zorder + 1.0,
        )
        ax.text(
            cx,
            y + pad_bot,
            body,
            ha="center",
            va="bottom",
            fontsize=body_fs,
            color=INK,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )
    else:
        ax.text(
            cx,
            cy,
            title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="semibold",
            color=tcol,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )

    return {
        "x0": x,
        "y0": y,
        "x1": x + w,
        "y1": y + h,
        "cx": cx,
        "cy": cy,
        "l": (x, cy),
        "r": (x + w, cy),
        "t": (cx, y + h),
        "b": (cx, y),
    }


def _draw_sum(
    ax: plt.Axes,
    cx: float,
    cy: float,
    r: float = 1.6,
    symbol: str = "−",
    *,
    color: str = CHARCOAL,
    fill: str = AXES_BG,
    zorder: float = 4.0,
) -> dict[str, Any]:
    """Draw a circular summing / differencing junction node."""
    circ = Circle(
        (cx, cy),
        radius=r,
        facecolor=fill,
        edgecolor=color,
        linewidth=1.4,
        zorder=zorder,
    )
    ax.add_patch(circ)
    ax.text(
        cx,
        cy,
        symbol,
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color=color,
        zorder=zorder + 0.5,
    )
    return {
        "cx": cx,
        "cy": cy,
        "l": (cx - r, cy),
        "r": (cx + r, cy),
        "t": (cx, cy + r),
        "b": (cx, cy - r),
    }


def _draw_diamond(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str,
    *,
    color: str = AMBER,
    fill: str = TINT_AMBER,
    fs: float = FS_CARD_BODY,
    zorder: float = 3.5,
) -> dict[str, Any]:
    """Draw a diamond decision node (Polygon) with centered label."""
    verts = [
        (cx, cy + h / 2.0),
        (cx + w / 2.0, cy),
        (cx, cy - h / 2.0),
        (cx - w / 2.0, cy),
    ]
    poly = Polygon(
        verts,
        closed=True,
        facecolor=fill,
        edgecolor=color,
        linewidth=1.35,
        zorder=zorder,
    )
    ax.add_patch(poly)
    ax.text(
        cx,
        cy,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        fontweight="semibold",
        color=INK,
        linespacing=1.12,
        zorder=zorder + 0.5,
    )
    return {
        "cx": cx,
        "cy": cy,
        "l": (cx - w / 2.0, cy),
        "r": (cx + w / 2.0, cy),
        "t": (cx, cy + h / 2.0),
        "b": (cx, cy - h / 2.0),
    }


def _draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.45,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    mutation_scale: float = 12.0,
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
        mutation_scale=mutation_scale,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _draw_ortho(
    ax: plt.Axes,
    pts: Sequence[tuple[float, float]],
    *,
    color: str = CHARCOAL,
    lw: float = 1.45,
    ls: str = "-",
    mutation_scale: float = 12.0,
    zorder: float = 5.0,
) -> None:
    """Draw a clean orthogonal polyline ending with a crisp vector arrowhead."""
    if len(pts) < 2:
        return
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(
            xs,
            ys,
            color=color,
            linewidth=lw,
            linestyle=ls,
            solid_capstyle="round",
            solid_joinstyle="round",
            zorder=zorder,
        )
    _draw_arrow(
        ax,
        pts[-2],
        pts[-1],
        color=color,
        lw=lw,
        ls=ls,
        mutation_scale=mutation_scale,
        zorder=zorder,
    )


def _draw_edge_tag(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    *,
    color: str = INK,
    edge: str = BORDER,
    fill: str = AXES_BG,
    fs: float = FS_EDGE,
    ha: str = "center",
    va: str = "center",
    zorder: float = 7.0,
) -> mtext.Text:
    """Place an opaque light-backed edge label (Gate B & visual clarity safe)."""
    return ax.text(
        x,
        y,
        text,
        ha=ha,
        va=va,
        fontsize=fs,
        color=color,
        linespacing=1.12,
        zorder=zorder,
        bbox={
            "boxstyle": "round,pad=0.18,rounding_size=0.2",
            "facecolor": fill,
            "edgecolor": edge,
            "linewidth": 0.75,
            "alpha": 0.96,
        },
    )


def _draw_footer(
    ax: plt.Axes,
    text: str,
    *,
    y: float = 0.5,
    h: float = 5.6,
    color: str = CHARCOAL,
    fill: str = TINT_NEUTRAL,
) -> None:
    """Draw a full-width bottom engineering takeaway strip."""
    patch = FancyBboxPatch(
        (1.0, y),
        98.0,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.7",
        facecolor=fill,
        edgecolor=BORDER,
        linewidth=1.05,
        zorder=2.0,
    )
    ax.add_patch(patch)
    ax.text(
        50.0,
        y + h / 2.0,
        text,
        ha="center",
        va="center",
        fontsize=FS_FOOTER,
        color=color,
        linespacing=1.18,
        zorder=3.0,
    )


# ---------------------------------------------------------------------------
# 1. fig232 — Ch06: PBFDAF & PBFDKF Double-Talk Soft-Braking Closed Loop
# ---------------------------------------------------------------------------
def build_fig232(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "多分区频域 PBFDAF 与状态空间 PBFDKF 双讲软刹车闭环",
        "Multi-Partition PBFDAF & State-Space PBFDKF Double-Talk Soft-Braking Loop",
        fig_h=6.1,
        y_max=68.0,
        top_margin=0.905,
    )

    # Top swimlane: PBFDAF Overlap-Save loop
    _draw_lane(
        ax,
        1.0,
        35.5,
        98.0,
        31.2,
        _t(
            lang,
            "上路：PBFDAF 分区频域重叠保留闭环（50% 重叠、丢前半块防混叠）",
            "Upper: PBFDAF Partitioned Overlap-Save (50% Overlap, Discard First Half)",
        ),
        color=BLUE,
        fill=PAPER_BG,
    )

    c_x = _draw_card(
        ax,
        2.5,
        49.8,
        16.5,
        10.8,
        _t(lang, "远端参考 $x[n]$", "Far-End $x[n]$"),
        _t(lang, "50% 重叠 $2B$ 点 FFT\n$P$ 分区延迟线 $\\mathbf{X}_p$", "50% overlap $2B$-FFT\n$P$-block delay $\\mathbf{X}_p$"),
        color=BLUE,
    )
    c_conv = _draw_card(
        ax,
        21.8,
        49.8,
        20.5,
        10.8,
        _t(lang, "多分区频域滤波", "Partitioned Filtering"),
        _t(lang, "$\\hat{Y}[k]=\\Sigma_p\\, W_p X_p$\n低延迟覆盖长混响", "$\\hat{Y}[k]=\\Sigma_p\\, W_p X_p$\nLow latency, long tail"),
        color=BLUE,
        linespacing=1.28,
    )
    c_ols = _draw_card(
        ax,
        45.0,
        49.8,
        19.5,
        10.8,
        _t(lang, "重叠保留 IFFT", "Overlap-Save IFFT"),
        _t(lang, "丢弃前半块 $B$ 样\n保留后半块 $\\hat{y}[n]$", "Discard first $B$ samples\nKeep last $B$ as $\\hat{y}[n]$"),
        color=PURPLE,
    )
    s_sub = _draw_sum(ax, 69.5, 55.2, r=2.0, symbol="−", color=RED, fill=TINT_RED)
    c_e = _draw_card(
        ax,
        75.5,
        49.8,
        21.8,
        10.8,
        _t(lang, "残差 $e[n]$ 与补零 FFT", "Residual $e[n]$ & FFT"),
        _t(lang, "$e=d-\\hat{y}$ 前补 $B$ 零\n$2B$-FFT 得 $\\mathbf{E}[m]$", "$e=d-\\hat{y}$, pad $B$ zeros\n$2B$-FFT yields $\\mathbf{E}[m]$"),
        color=GREEN,
    )
    c_grad = _draw_card(
        ax,
        21.8,
        37.2,
        52.0,
        9.4,
        _t(lang, "梯度约束与频域 NLMS 权重更新", "Gradient Constraint & FDNLMS Update"),
        _t(lang, "IFFT 置零后半块再 FFT 防循环混叠；双讲需外挂硬冻结", "IFFT zero last half then FFT; needs external DTD freeze"),
        color=AMBER,
    )

    _draw_arrow(ax, c_x["r"], c_conv["l"], color=BLUE)
    _draw_arrow(ax, c_conv["r"], c_ols["l"], color=BLUE)
    _draw_arrow(ax, c_ols["r"], s_sub["l"], color=PURPLE)
    _draw_arrow(ax, s_sub["r"], c_e["l"], color=GREEN)
    # Near-end mic d[n] into summing node (placed cleanly to the right of lane pill)
    _draw_ortho(ax, [(86.0, 63.6), (69.5, 63.6), s_sub["t"]], color=RED)
    _draw_edge_tag(
        ax,
        86.5,
        63.6,
        _t(lang, "近端麦克风 $d[n]$", "Near-End Mic $d[n]$"),
        color=RED,
        edge=RED,
        fill=TINT_RED,
    )
    # Feedback from E[m] to gradient constraint to W_p
    _draw_ortho(ax, [c_e["b"], (86.4, 41.9), c_grad["r"]], color=AMBER)
    _draw_ortho(ax, [c_grad["l"], (19.6, 41.9), (19.6, 53.0), (21.8, 53.0)], color=AMBER)
    _draw_edge_tag(
        ax,
        86.4,
        45.6,
        _t(lang, "误差 $\\mathbf{E}[m]$", "Error $\\mathbf{E}[m]$"),
        color=AMBER,
        edge=AMBER,
        fill=TINT_AMBER,
    )

    # Bottom swimlane: PBFDKF State-Space Soft-Braking Loop
    _draw_lane(
        ax,
        1.0,
        6.8,
        98.0,
        26.8,
        _t(
            lang,
            "下路：PBFDKF 状态空间卡尔曼增益——双不确定度驱动的自动双讲软刹车",
            "Lower: PBFDKF State-Space Kalman Gain — Dual-Uncertainty Soft Braking",
        ),
        color=GREEN,
        fill=PAPER_BG,
    )

    c_state = _draw_card(
        ax,
        2.5,
        15.6,
        23.0,
        11.2,
        _t(lang, "状态空间转移预测", "State-Space Prediction"),
        _t(lang, "$W_p[m]=A W_p[m-1]+\\Delta W$\n先验方差 $P_p^-$ 追踪路径", "$W_p[m]=A W_p[m-1]+\\Delta W$\nPrior $P_p^-$ tracks path"),
        color=GREEN,
    )
    c_psi = _draw_card(
        ax,
        27.7,
        15.6,
        20.5,
        11.2,
        _t(lang, "观测误差功率 $\\Psi_e$", "Error Power $\\Psi_e$"),
        _t(lang, "$\\Psi_e[k,m]$ 感知近端语音\n双讲到来时 $\\Psi_e$ 骤增", "$\\Psi_e[k,m]$ senses near-end\nDouble-talk spikes $\\Psi_e$"),
        color=RED,
    )
    c_kgain = _draw_card(
        ax,
        50.4,
        15.6,
        24.8,
        11.2,
        _t(lang, "逐频卡尔曼最优增益", "Per-Bin Kalman Gain"),
        _t(lang, "$K_p=P_p^- X_p^*/(\\sum P_q^-|X_q|^2+\\Psi_e)$\n连续分母软门控步长", "$K_p=P_p^- X_p^*/(\\sum P_q^-|X_q|^2+\\Psi_e)$\nContinuous soft-gating"),
        color=BLUE,
        linespacing=1.28,
    )
    c_brake = _draw_card(
        ax,
        77.4,
        15.6,
        20.0,
        11.2,
        _t(lang, "双态自动软刹车", "Auto Soft Braking"),
        _t(lang, "单讲：$\\Psi_e$ 小 $\\to$ 快收敛\n双讲：$\\Psi_e\\uparrow\\uparrow \\Rightarrow K_p\\to 0$", "Single: low $\\Psi_e\\to$ fast\nDT: $\\Psi_e\\uparrow\\uparrow \\Rightarrow K_p\\to 0$"),
        color=GREEN,
    )

    _draw_arrow(ax, c_state["r"], c_psi["l"], color=GREEN)
    _draw_arrow(ax, c_psi["r"], c_kgain["l"], color=RED)
    _draw_arrow(ax, c_kgain["r"], c_brake["l"], color=BLUE)
    # Closed-loop posterior covariance update arrow along bottom of lower lane
    _draw_ortho(
        ax,
        [c_brake["b"], (87.2, 10.4), (14.25, 10.4), c_state["b"]],
        color=GREEN,
    )
    _draw_edge_tag(
        ax,
        50.0,
        10.4,
        _t(
            lang,
            "后验更新：$W_p^+ = W_p^- + K_p E$，$P_p^+ = (1 - K_p X_p) P_p^-$（无需硬阈值开关）",
            "Posterior: $W_p^+ = W_p^- + K_p E$, $P_p^+ = (1 - K_p X_p) P_p^-$ (no hard DTD switch)",
        ),
        color=GREEN,
        edge=GREEN,
        fill=TINT_GREEN,
    )

    _draw_footer(
        ax,
        _t(
            lang,
            "工程要点：PBFDAF 靠 50% 重叠保留把长卷积搬至频域，但双讲依赖外部冻结；\nPBFDKF 凭双不确定度 $(P_p^-,\\Psi_e)$ 连续软刹车，兼顾路径突变重收敛与双讲抗发散。",
            "Key Takeaway: PBFDAF speeds up long filters via 50% overlap-save but needs hard DTD freezing;\nPBFDKF softly brakes via $(P_p^-, \\Psi_e)$ during double-talk while adapting fast on path changes.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 2. fig233 — Ch06: WebRTC AEC3 Nine-Module Industrial State Machine
# ---------------------------------------------------------------------------
def build_fig233(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "WebRTC AEC3 源码级九模块工业状态机与块级闭环",
        "WebRTC AEC3 Source-Level Nine-Module Industrial State Machine",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Row 1: Delay alignment & framing (Modules 1-3)
    _draw_lane(
        ax,
        1.0,
        50.0,
        98.0,
        18.8,
        _t(lang, "第一层：4 ms 分块、4× 下采样粗延迟锁定与环形渲染队列", "Stage 1: 4 ms Blocking, 4x Downsampled Coarse Delay & Render FIFO"),
        color=BLUE,
        fill=PAPER_BG,
    )
    c1 = _draw_card(
        ax,
        2.5,
        51.6,
        28.0,
        11.2,
        _t(lang, "① FrameBlocker (64 样块)", "1. FrameBlocker (64-Sample)"),
        _t(lang, "Render / Capture 10 ms (160 点)\n重组为 4 ms (64 点) + 128-FFT", "10 ms (160) Render/Capture\n$\\to$ 4 ms (64) blocks + 128-FFT"),
        color=BLUE,
    )
    c2 = _draw_card(
        ax,
        34.0,
        51.6,
        31.0,
        11.2,
        _t(lang, "② MatchedFilter + LagAggregator", "2. MatchedFilter + LagAggregator"),
        _t(lang, "4× 下采至 4 kHz (16 点/块)\n多窗 NLMS 统计滞后直方图众数", "4x downsample to 4 kHz (16/blk)\nMulti-window NLMS lag mode"),
        color=PURPLE,
    )
    c3 = _draw_card(
        ax,
        68.5,
        51.6,
        28.8,
        11.2,
        _t(lang, "③ RenderDelayBuffer", "3. RenderDelayBuffer"),
        _t(lang, "FIFO 环形队按 delay_blocks 对齐\n12–13 块抽头全留给真实混响", "FIFO ring aligns delay_blocks\nAll 12–13 blocks kept for RIR"),
        color=BLUE,
    )
    _draw_arrow(ax, c1["r"], c2["l"], color=BLUE)
    _draw_arrow(ax, c2["r"], c3["l"], color=PURPLE)

    # Row 2: Dual filters & AecState 4-state machine (Modules 4-6)
    _draw_lane(
        ax,
        1.0,
        28.5,
        98.0,
        19.6,
        _t(lang, "第二层：主/阴影双滤波器竞争切换与 AecState 四态工业状态机", "Stage 2: Refined/Coarse Dual-Filter Competition & AecState 4-State Machine"),
        color=GREEN,
        fill=PAPER_BG,
    )
    c4 = _draw_card(
        ax,
        2.5,
        30.2,
        29.5,
        11.8,
        _t(lang, "④ Subtractor (双 PBFDAF)", "4. Subtractor (Dual PBFDAF)"),
        _t(lang, "RefinedFilter (准卡尔曼主滤)\nCoarseFilter (大步长阴影滤)\n各 12–13 块 (48–52 ms)", "RefinedFilter (quasi-Kalman)\nCoarseFilter (fast shadow)\n12–13 blocks (48–52 ms)"),
        color=GREEN,
    )
    c5 = _draw_card(
        ax,
        35.5,
        30.2,
        29.0,
        11.8,
        _t(lang, "⑤ OutputAnalyzer 择优", "5. OutputAnalyzer Switch"),
        _t(lang, "阴影连胜 5 块 $\\to$ 拷贝接管主滤\n双讲阴影发散 $\\to$ 主滤复位阴影", "Coarse wins 5 blks $\\to$ copy\nDT divergence $\\to$ reset Coarse"),
        color=AMBER,
    )
    c6 = _draw_card(
        ax,
        68.0,
        30.2,
        29.3,
        11.8,
        _t(lang, "⑥ AecState 四态机", "6. AecState 4-State FSM"),
        _t(lang, "Initial / UsableLinear\nSaturatedEcho (削顶切换)\nTransparentMode (无回声透明)", "Initial / UsableLinear\nSaturatedEcho (clipping)\nTransparentMode (echo-free)"),
        color=RED,
    )
    # Connect Stage 1 -> Stage 2 via clean right drop + under-pill corridor (zero pill crossing)
    _draw_ortho(ax, [c3["b"], (82.9, 43.1), (17.25, 43.1), c4["t"]], color=BLUE)
    _draw_arrow(ax, c4["r"], c5["l"], color=GREEN)
    _draw_arrow(ax, c5["r"], c6["l"], color=AMBER)

    # Row 3: Residual echo model, nearend detector, suppression gain + CNG (Modules 7-9)
    _draw_lane(
        ax,
        1.0,
        7.0,
        98.0,
        19.6,
        _t(lang, "第三层：线/非线双模残余回声估计、近端主导检测与抑制增益 + CNG 重建", "Stage 3: Linear/Nonlinear Residual Model, Nearend Detection, SuppressionGain & CNG"),
        color=CHARCOAL,
        fill=PAPER_BG,
    )
    c7 = _draw_card(
        ax,
        2.5,
        8.6,
        30.5,
        11.6,
        _t(lang, "⑦ ResidualEchoEstimator", "7. ResidualEchoEstimator"),
        _t(lang, "Erl + Erle + ReverbModel 驱动\n线性: $|\\hat{Y}|^2/\\widehat{\\mathrm{ERLE}}+\\mathrm{Tail}$\n饱和态: 切保守非线性包络模型", "Erl + Erle + ReverbModel\nLinear: $|\\hat{Y}|^2/\\widehat{\\mathrm{ERLE}}+\\mathrm{Tail}$\nSaturated: nonlinear model"),
        color=PURPLE,
    )
    c8 = _draw_card(
        ax,
        36.0,
        8.6,
        27.0,
        11.6,
        _t(lang, "⑧ DominantNearendDetector", "8. DominantNearendDetector"),
        _t(lang, "按残余与观测能比判近端主导\n配合 TransparentMode 减轻后滤\n防双讲近端抽吸变闷", "Detects dominant near-end\nPairs with TransparentMode\nto stop near-end pumping"),
        color=AMBER,
    )
    c9 = _draw_card(
        ax,
        66.0,
        8.6,
        31.3,
        11.6,
        _t(lang, "⑨ SuppressionGain + CNG", "9. SuppressionGain + CNG"),
        _t(lang, "时频平滑增益 $G[k]$ 压残余\nComfortNoiseGenerator 补底噪\n128-IFFT OLS $\\to$ BlockFramer", "Smoothed $G[k]$ postfilter\nComfortNoiseGenerator fill\n128-IFFT OLS $\\to$ BlockFramer"),
        color=GREEN,
    )
    # Connect Stage 2 -> Stage 3 via clean right drop + under-pill corridor (zero pill crossing)
    _draw_ortho(ax, [c6["b"], (82.65, 21.5), (17.75, 21.5), c7["t"]], color=RED)
    _draw_ortho(ax, [(49.5, 21.5), c8["t"]], color=RED)
    _draw_arrow(ax, c7["r"], c8["l"], color=PURPLE)
    _draw_arrow(ax, c8["r"], c9["l"], color=AMBER)

    _draw_footer(
        ax,
        _t(
            lang,
            "源码级口径（Chromium echo_canceller3）：外部 10 ms 帧交互、内部 4 ms (64 样) 65 频点运行；\nTransparentMode 在长期无回声时自动减轻后滤，防止近端语音抽吸与变闷。",
            "Source Contract (Chromium echo_canceller3): 10 ms I/O, 4 ms (64-sample, 65-bin) core;\nTransparentMode relaxes postfiltering during echo-free segments to prevent near-end pumping.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 3. fig234 — Ch06: Modern Neural / Self-Aligned AEC Training & Causal Inference
# ---------------------------------------------------------------------------
def build_fig234(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "现代神经与自对齐 AEC 完整训练物理仿真与因果推理流",
        "Modern Neural & Self-Aligned AEC Training Simulation & Causal Inference Flow",
        fig_h=6.1,
        y_max=68.0,
        top_margin=0.905,
    )

    # Upper lane: Training physical simulation chain
    _draw_lane(
        ax,
        1.0,
        39.0,
        98.0,
        27.8,
        _t(lang, "离线训练数据物理仿真链（覆盖真实扬声器非线性与未知动态时延）", "Offline Training Physics Simulation (Speaker Nonlinearity & Random Delay)"),
        color=AMBER,
        fill=PAPER_BG,
    )
    t1 = _draw_card(
        ax,
        2.5,
        49.5,
        17.5,
        10.8,
        _t(lang, "远端干净语音", "Far-End Speech"),
        _t(lang, "随机音量与频谱均衡\n模拟真实播放参考 $x$", "Random gain & EQ\nReference signal $x$"),
        color=BLUE,
    )
    t2 = _draw_card(
        ax,
        22.5,
        49.5,
        19.5,
        10.8,
        _t(lang, "扬声器削波失真", "Speaker Clipping"),
        _t(lang, "软/硬削波 + 谐波饱和\n模拟功放非线性", "Soft/hard clipping\nHarmonic saturation"),
        color=RED,
    )
    t3 = _draw_card(
        ax,
        44.5,
        49.5,
        22.5,
        10.8,
        _t(lang, "动态 RIR + 随机时延", "Dynamic RIR + Delay"),
        _t(lang, "时变混响路径突变\n0–300 ms 随机缓冲偏移", "Time-varying RIR shift\n0–300 ms random lag"),
        color=AMBER,
    )
    t4 = _draw_card(
        ax,
        70.0,
        49.5,
        27.2,
        10.8,
        _t(lang, "多场景合成混合与多目标损失", "Scene Mixing & Multi-Loss"),
        _t(lang, "混入近端 + 噪（单讲/双讲/纯噪）\n复谱 L1 + SI-SDR + ERLE 约束", "Add near-end + noise (ST/DT)\nComplex L1 + SI-SDR + ERLE"),
        color=PURPLE,
    )
    _draw_arrow(ax, t1["r"], t2["l"], color=BLUE)
    _draw_arrow(ax, t2["r"], t3["l"], color=RED)
    _draw_arrow(ax, t3["r"], t4["l"], color=AMBER)

    # Bottom bar inside training lane explaining training-test parity
    _draw_edge_tag(
        ax,
        50.0,
        43.4,
        _t(
            lang,
            "仿真覆盖：远端单讲 / 双讲 / 近端单讲 / 路径突变 / 时钟漂移，避免网络背下固定延迟导致真机失效",
            "Covers far-end ST / DT / near-end ST / path change / clock drift to prevent fixed-delay overfitting",
        ),
        color=AMBER,
        edge=AMBER,
        fill=TINT_AMBER,
    )

    # Lower lane: Real-time causal inference dual paradigms
    _draw_lane(
        ax,
        1.0,
        6.5,
        98.0,
        30.5,
        _t(lang, "在线严格因果推理流（10–20 ms 帧移，零未来前瞻）", "Online Strictly Causal Inference (10–20 ms Hop, Zero Look-Ahead)"),
        color=GREEN,
        fill=PAPER_BG,
    )
    i_in = _draw_card(
        ax,
        2.5,
        15.0,
        16.0,
        13.5,
        _t(lang, "因果 STFT 输入", "Causal STFT"),
        _t(lang, "麦克风 $D[k,\\ell]$\n参考帧 $X[k,\\ell]$\n帧移 10–20 ms", "Mic $D[k,\\ell]$\nRef $X[k,\\ell]$\n10–20 ms hop"),
        color=BLUE,
    )
    # Branch A: Hybrid NKF-AEC (full width matching Route B1+B2)
    i_nkf = _draw_card(
        ax,
        22.5,
        21.8,
        52.5,
        9.4,
        _t(lang, "路线 A：混合神经卡尔曼（NKF-AEC）", "Route A: Hybrid Neural Kalman (NKF-AEC)"),
        _t(lang, "5.3K 复数 GRU 估计卡尔曼增益 $K_t$\n驱动线性状态更新，相位保真、极省算力", "5.3K complex GRU predicts Kalman gain $K_t$\nLinear state update: phase-safe & ultra-light"),
        color=GREEN,
    )
    # Branch B: Self-aligned DeepVQE / Align-ULCNet
    i_alg = _draw_card(
        ax,
        22.5,
        9.2,
        24.0,
        10.2,
        _t(lang, "路线 B1：自对齐模块", "Route B1: Self-Alignment"),
        _t(lang, "DeepVQE / Align-ULCNet\n交叉注意力自动吸收动态时延", "DeepVQE / Align-ULCNet\nCross-attn absorbs lag"),
        color=PURPLE,
    )
    i_net = _draw_card(
        ax,
        49.5,
        9.2,
        25.5,
        10.2,
        _t(lang, "路线 B2：因果复谱主干", "Route B2: Causal Backbone"),
        _t(lang, "因果 U-Net / 通道子带 RNN\n联合压制线+非线残余回声", "Causal U-Net / subband RNN\nJoint linear+nonlinear AEC"),
        color=BLUE,
    )
    i_out = _draw_card(
        ax,
        78.5,
        14.8,
        18.8,
        13.8,
        _t(lang, "因果 iSTFT 输出", "Causal iSTFT"),
        _t(lang, "洁净近端 $\\hat{s}[n]$\n双讲保真 + 高 ERLE\n端侧实时 RTF < 0.2", "Clean near-end $\\hat{s}[n]$\nDT fidelity + ERLE\nEdge RTF < 0.2"),
        color=GREEN,
    )

    _draw_ortho(ax, [(18.5, 24.5), (20.5, 24.5), (20.5, 26.5), i_nkf["l"]], color=GREEN)
    _draw_ortho(ax, [(18.5, 19.0), (20.5, 19.0), (20.5, 14.3), i_alg["l"]], color=PURPLE)
    _draw_arrow(ax, i_alg["r"], i_net["l"], color=PURPLE)
    _draw_ortho(ax, [i_nkf["r"], (76.6, 26.5), (76.6, 24.5), (78.5, 24.5)], color=GREEN)
    _draw_ortho(ax, [i_net["r"], (76.6, 14.3), (76.6, 18.8), (78.5, 18.8)], color=BLUE)

    _draw_footer(
        ax,
        _t(
            lang,
            "选型口径：极低算力与保相位选混合 NKF-AEC（或经典线性 AEC + 轻量神经 RES）；\n强非线性削波与免外部时延对齐选 Align-ULCNet / DeepVQE。",
            "Selection Rule: Choose hybrid NKF-AEC (or linear AEC + neural RES) for ultra-low MACs & phase;\nchoose Align-ULCNet / DeepVQE for severe loudspeaker clipping & unknown variable lag.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 4. fig235 — Ch07: WPE -> Online RLS-WPE -> Joint WPD Evolution
# ---------------------------------------------------------------------------
def build_fig235(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "盲去混响三代演进闭环：离线 WPE → 在线 RLS-WPE → 联合 WPD",
        "Three-Generation Blind Dereverberation: Offline WPE, Online RLS-WPE & Joint WPD",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Column 1: Offline WPE (IRLS)
    _draw_lane(
        ax,
        1.0,
        7.0,
        30.5,
        61.5,
        _t(lang, "第一代：离线 WPE (IRLS)", "Gen 1: Offline WPE (IRLS)"),
        color=BLUE,
        fill=PAPER_BG,
    )
    w1 = _draw_card(
        ax,
        2.8,
        51.0,
        26.9,
        10.5,
        _t(lang, "保护间隔 $\\Delta$ 滞后堆叠", "Delay-$\\Delta$ Lag Stack"),
        _t(lang, "滞后 $\\Delta$ 帧起取 $K$ 抽头\n只预测晚期尾、保直达与早反", "Stack $K$ taps from lag $\\Delta$\nPreserves direct + early RIR"),
        color=BLUE,
    )
    w2 = _draw_card(
        ax,
        2.8,
        36.0,
        26.9,
        11.2,
        _t(lang, "交替迭代 IRLS (3–5 轮)", "Alternating IRLS (3–5 iters)"),
        _t(lang, "① 估时变方差 $\\hat{\\sigma}_{k,\\ell}^2$\n② 逆方差加权 $1/\\hat{\\sigma}^2$ 解正规方程", "1) Est. variance $\\hat{\\sigma}_{k,\\ell}^2$\n2) $1/\\hat{\\sigma}^2$ weighted normal eq."),
        color=PURPLE,
    )
    w3 = _draw_card(
        ax,
        2.8,
        21.0,
        26.9,
        11.0,
        _t(lang, "线性剥离晚期拖尾", "Linear Late-Tail Removal"),
        _t(lang, "$\\mathbf{z}_{k,\\ell}=\\mathbf{x}_{k,\\ell}-\\mathbf{G}_k^H\\tilde{\\mathbf{x}}_{k,\\ell-\\Delta}$\n100% 保持跨麦物理相位", "$\\mathbf{z}_{k,\\ell}=\\mathbf{x}_{k,\\ell}-\\mathbf{G}_k^H\\tilde{\\mathbf{x}}_{k,\\ell-\\Delta}$\nPreserves spatial phase"),
        color=GREEN,
    )
    _draw_card(
        ax,
        2.8,
        9.0,
        26.9,
        9.2,
        _t(lang, "边界：需整句缓存", "Limit: Utterance Batch"),
        _t(lang, "离线精度高、零神经幻觉\n短句易过拟合且高延迟", "High accuracy, zero hallucination\nBatch delay; short-utt overfit"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, w1["b"], w2["t"], color=BLUE)
    _draw_arrow(ax, w2["b"], w3["t"], color=PURPLE)
    # IRLS feedback loop on right edge inside Col 1
    _draw_ortho(ax, [(29.7, 26.5), (30.7, 26.5), (30.7, 41.6), (29.7, 41.6)], color=PURPLE, ls="--")

    # Column 2: Online RLS-WPE
    _draw_lane(
        ax,
        34.7,
        7.0,
        30.6,
        61.5,
        _t(lang, "第二代：在线因果 RLS-WPE", "Gen 2: Online Causal RLS-WPE"),
        color=AMBER,
        fill=PAPER_BG,
    )
    r1 = _draw_card(
        ax,
        36.5,
        51.0,
        27.0,
        10.5,
        _t(lang, "环形缓冲 + 冷启动旁路", "Ring Buffer & Cold Bypass"),
        _t(lang, "存 $\\Delta+K$ 帧复谱 $\\mathbf{X}_{\\mathrm{ring}}$\n前 $\\Delta+K$ 帧直通防秩亏", "Store $\\Delta+K$ frames $\\mathbf{X}_{\\mathrm{ring}}$\nBypass initial $\\Delta+K$ frames"),
        color=AMBER,
    )
    r2 = _draw_card(
        ax,
        36.5,
        37.5,
        27.0,
        9.8,
        _t(lang, "先验去混响即时输出", "Prior Causal Output"),
        _t(lang, "$\\mathbf{e}_{\\mathrm{pri}}=\\mathbf{x}-\\mathbf{G}^H\\mathbf{q}$\n零块前瞻直出 iSTFT", "$\\mathbf{e}_{\\mathrm{pri}}=\\mathbf{x}-\\mathbf{G}^H\\mathbf{q}$\nZero look-ahead to iSTFT"),
        color=GREEN,
    )
    r_gate = _draw_diamond(
        ax,
        50.0,
        28.8,
        22.5,
        7.2,
        _t(lang, "能量 / 静音门控？", "Energy / Silence Gate?"),
        color=RED,
        fill=TINT_RED,
    )
    r_upd = _draw_card(
        ax,
        36.5,
        9.0,
        27.0,
        12.5,
        _t(lang, "三道防爆更新 / 静音冻结", "Anti-Blowup Update / Freeze"),
        _t(lang, "静音：冻结 $\\mathbf{G}$ 阻断 $\\alpha^{-n}$ 溢出\n有声：算 $\\mathbf{k}$ 更新 $\\mathbf{G},\\mathbf{\\Psi}$\n+ 厄米化 + 迹上限钳位", "Silence: freeze $\\mathbf{G}$ vs $\\alpha^{-n}$\nActive: update $\\mathbf{G},\\mathbf{\\Psi}$\n+ Hermitian + trace clamp"),
        color=AMBER,
    )
    _draw_arrow(ax, r1["b"], r2["t"], color=AMBER)
    _draw_arrow(ax, r2["b"], r_gate["t"], color=GREEN)
    _draw_arrow(ax, r_gate["b"], r_upd["t"], color=RED)

    # Column 3: Joint WPD
    _draw_lane(
        ax,
        68.5,
        7.0,
        30.5,
        61.5,
        _t(lang, "第三代：WPD 联合去混响-MVDR", "Gen 3: Joint WPD Beamformer"),
        color=GREEN,
        fill=PAPER_BG,
    )
    p1 = _draw_card(
        ax,
        70.3,
        51.0,
        26.9,
        10.5,
        _t(lang, "增广空时观测向量 $\\bar{\\mathbf{x}}$", "Augmented Vector $\\bar{\\mathbf{x}}$"),
        _t(lang, "拼接当前帧 $\\mathbf{x}_{k,\\ell}$ 与滞后 $\\tilde{\\mathbf{x}}_{k,\\ell-\\Delta}$\n维数 $M(K+1)$ 统一建模", "Concat $\\mathbf{x}_{k,\\ell}$ & lag $\\tilde{\\mathbf{x}}_{k,\\ell-\\Delta}$\nUnified $M(K+1)$-dim space"),
        color=GREEN,
    )
    p2 = _draw_card(
        ax,
        70.3,
        36.0,
        26.9,
        11.2,
        _t(lang, "加权空时协方差 $\\bar{\\mathbf{R}}_k$", "Weighted ST-SCM $\\bar{\\mathbf{R}}_k$"),
        _t(lang, "$\\bar{\\mathbf{R}}_k=\\Sigma_\\ell\\, \\bar{\\mathbf{x}}_{k,\\ell}\\bar{\\mathbf{x}}_{k,\\ell}^H / \\sigma_{k,\\ell}^2$\n耦合空间抑噪与时域消尾", "$\\bar{\\mathbf{R}}_k=\\Sigma_\\ell\\, \\bar{\\mathbf{x}}_{k,\\ell}\\bar{\\mathbf{x}}_{k,\\ell}^H / \\sigma_{k,\\ell}^2$\nJoint spatial + temporal"),
        color=BLUE,
        linespacing=1.25,
    )
    p3 = _draw_card(
        ax,
        70.3,
        21.0,
        26.9,
        11.0,
        _t(lang, "单步闭式卷积波束", "Single-Step Closed-Form"),
        _t(lang, "$\\bar{\\mathbf{w}}_{\\mathrm{WPD}}=\\bar{\\mathbf{R}}^{-1}\\bar{\\mathbf{d}}/(\\bar{\\mathbf{d}}^H\\bar{\\mathbf{R}}^{-1}\\bar{\\mathbf{d}})$\n约束 $\\bar{\\mathbf{d}}=[\\mathbf{d}_k^\\top,\\mathbf{0}^\\top]^\\top$", "$\\bar{\\mathbf{w}}_{\\mathrm{WPD}}=\\bar{\\mathbf{R}}^{-1}\\bar{\\mathbf{d}}/(\\bar{\\mathbf{d}}^H\\bar{\\mathbf{R}}^{-1}\\bar{\\mathbf{d}})$\nConstraint $\\bar{\\mathbf{d}}=[\\mathbf{d}_k^\\top,\\mathbf{0}^\\top]^\\top$"),
        color=GREEN,
        linespacing=1.25,
    )
    _draw_card(
        ax,
        70.3,
        9.0,
        26.9,
        9.2,
        _t(lang, "优势：零级联失配", "Gain: Zero Cascade Gap"),
        _t(lang, "一步同解去混响 + MVDR\n代价：矩阵求逆维度变大", "Simultaneous dereverb + MVDR\nCost: larger matrix inverse"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, p1["b"], p2["t"], color=GREEN)
    _draw_arrow(ax, p2["b"], p3["t"], color=BLUE)

    # Inter-generation evolution arrows
    _draw_arrow(ax, (31.6, 56.2), (34.6, 56.2), color=CHARCOAL, lw=1.8)
    _draw_arrow(ax, (65.4, 56.2), (68.4, 56.2), color=CHARCOAL, lw=1.8)

    _draw_footer(
        ax,
        _t(
            lang,
            "级联铁律：多麦前端须坚持 线性 AEC $\\to$ WPE $\\to$ BF $\\to$ RES/NLP；\n在线 RLS-WPE 必须开启静音冻结，防 8 s 静默后首字炸响。",
            "Cascade Rule: Always keep Linear AEC $\\to$ WPE $\\to$ BF $\\to$ RES/NLP;\nOnline RLS-WPE requires silence freezing to prevent post-pause numerical blowup.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 5. fig236 — Ch07: SGMSE+/StoRM Diffusion vs OT-CFM/Stream.FM Causal Flow
# ---------------------------------------------------------------------------
def build_fig236(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "生成式去混响双范式：扩散再生（SGMSE+ / StoRM）与因果流匹配（Stream.FM）",
        "Generative Dereverberation: Diffusion (SGMSE+/StoRM) vs Causal Flow Matching (Stream.FM)",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Upper lane: SGMSE+ & StoRM
    _draw_lane(
        ax,
        1.0,
        39.0,
        98.0,
        29.8,
        _t(lang, "上路：离线复谱扩散再生（SGMSE+ OU-SDE / StoRM 两阶段锚定 + PC 采样）", "Upper: Offline Complex Diffusion (SGMSE+ OU-SDE / StoRM Anchor + PC Sampling)"),
        color=PURPLE,
        fill=PAPER_BG,
    )
    u1 = _draw_card(
        ax,
        2.5,
        49.5,
        20.5,
        11.8,
        _t(lang, "OU-SDE 前向漂移", "OU-SDE Forward Drift"),
        _t(lang, "干净 $x_0$ 连续漂向混响 $y$\n$\\mathrm{d}x_t=\\gamma(y-x_t)\\mathrm{d}t+g\\mathrm{d}\\mathbf{w}$\n去噪分数匹配 $\\mathcal{L}_{\\mathrm{DSM}}$", "Drift clean $x_0$ to reverb $y$\n$\\mathrm{d}x_t=\\gamma(y-x_t)\\mathrm{d}t+g\\mathrm{d}\\mathbf{w}$\nScore loss $\\mathcal{L}_{\\mathrm{DSM}}$"),
        color=PURPLE,
    )
    u2 = _draw_card(
        ax,
        25.8,
        49.5,
        22.5,
        11.8,
        _t(lang, "StoRM 判别先验锚点", "StoRM Discrim. Anchor"),
        _t(lang, "Stage 1 预测器 $\\hat{x}=D_\\phi(y)$\n先剥拖尾锁定音素骨架\n消先验失配与幻觉", "Stage 1 $\\hat{x}=D_\\phi(y)$\nLocks phoneme skeleton\nCuts mismatch & halluc."),
        color=BLUE,
    )
    u3 = _draw_card(
        ax,
        51.1,
        49.5,
        25.0,
        11.8,
        _t(lang, "PC 逆向采样循环", "Reverse PC Sampling"),
        _t(lang, "起点 $x_T\\sim\\mathcal{CN}(\\hat{x},\\sigma_T^2\\mathbf{I})$\nEuler 预测 + 朗之万校正\n30–50 步 (60–100 NFE)", "Start $x_T\\sim\\mathcal{CN}(\\hat{x},\\sigma_T^2\\mathbf{I})$\nEuler + Langevin corrector\n30–50 steps (60–100 NFE)"),
        color=RED,
    )
    u4 = _draw_card(
        ax,
        78.9,
        49.5,
        18.4,
        11.8,
        _t(lang, "高保真干声再生", "Dry Speech Regen."),
        _t(lang, "逆幅值压缩 + iSTFT\n高频清辅音自然\n离线整句非因果", "Inv. comp. + iSTFT\nCrisp high-freq detail\nOffline non-causal"),
        color=GREEN,
    )
    _draw_arrow(ax, u1["r"], u2["l"], color=PURPLE)
    _draw_arrow(ax, u2["r"], u3["l"], color=BLUE)
    _draw_arrow(ax, u3["r"], u4["l"], color=RED)

    _draw_edge_tag(
        ax,
        50.0,
        43.4,
        _t(
            lang,
            "特征对比：SGMSE+ (65M NCSN++) 高听感但存在先验失配；StoRM (2×27.8M) 判别定骨架 + 扩散修纹理，客观与主观双赢",
            "Trade-off: SGMSE+ (65M) suffers prior mismatch; StoRM (2x27.8M) pairs discriminative anchor + diffusion texture",
        ),
        color=PURPLE,
        edge=PURPLE,
        fill=TINT_PURPLE,
    )

    # Lower lane: OT-CFM & Stream.FM dual-axis causal streaming
    _draw_lane(
        ax,
        1.0,
        7.0,
        98.0,
        30.2,
        _t(lang, "下路：条件流匹配 OT-CFM 与 Stream.FM 物理时间 × 流时间双轴因果实时采样", "Lower: OT-CFM & Stream.FM Dual-Axis (Physical Time x Flow Time) Causal Sampling"),
        color=GREEN,
        fill=PAPER_BG,
    )
    l1 = _draw_card(
        ax,
        2.5,
        14.0,
        21.5,
        16.2,
        _t(lang, "OT-CFM 直线速度场", "OT-CFM Straight Flow"),
        _t(lang, "直线插值\n$x_\\tau=(1-\\tau)x_0+\\tau x_1$\n回归恒定速度 $x_0-x_1$\n低曲率支持少步积分", "Linear path\n$x_\\tau=(1-\\tau)x_0+\\tau x_1$\nTarget vel. $x_0-x_1$\nLow curvature ODE"),
        color=BLUE,
    )
    # Dual-axis streaming matrix box in center
    l2 = _draw_card(
        ax,
        26.5,
        21.5,
        50.2,
        9.4,
        _t(lang, "物理时间轴 $t$（16 ms 移，仅频轴降采样）", "Physical Time $t$ (16 ms Hop, Freq-Only)"),
        _t(lang, "帧 $y_t \\to$ 因果 $D_\\phi$ 锚点 $\\hat{x}_t \\to$ 因果 U-Net $v_\\theta$ (27.9M)", "Frame $y_t \\to$ Causal $D_\\phi$ anchor $\\hat{x}_t \\to$ Causal U-Net $v_\\theta$"),
        color=GREEN,
    )
    # Flow-time stages with isolated caches
    c_s1 = _draw_card(
        ax,
        26.5,
        9.4,
        14.6,
        9.2,
        _t(lang, "步 1 ($\\tau_1$)", "Step 1 ($\\tau_1$)"),
        _t(lang, "独立 Cache 1\nEuler / RK", "Own Cache 1\nEuler / RK"),
        color=AMBER,
    )
    c_s2 = _draw_card(
        ax,
        44.3,
        9.4,
        14.6,
        9.2,
        _t(lang, "步 2…4", "Step 2…4"),
        _t(lang, "独立 Cache $k$\n防跨态污染", "Own Cache $k$\nNo state mix"),
        color=AMBER,
    )
    c_s5 = _draw_card(
        ax,
        62.1,
        9.4,
        14.6,
        9.2,
        _t(lang, "步 5 ($\\tau_5$)", "Step 5 ($\\tau_5$)"),
        _t(lang, "独立 Cache 5\n1–5 NFE 终态", "Own Cache 5\n1–5 NFE end"),
        color=AMBER,
    )
    l_out = _draw_card(
        ax,
        79.2,
        14.0,
        18.1,
        16.2,
        _t(lang, "实时因果输出 $\\hat{s}_t$", "Realtime $\\hat{s}_t$"),
        _t(lang, "因果 iSTFT 重建\n延迟 20–48 ms\nGPU RTF < 1.0\n逼近离线扩散干度", "Causal iSTFT\n20–48 ms latency\nGPU RTF < 1.0\nNear-offline quality"),
        color=GREEN,
    )

    _draw_arrow(ax, (24.0, 26.2), l2["l"], color=BLUE)
    _draw_arrow(ax, (33.8, 21.5), c_s1["t"], color=GREEN)
    _draw_arrow(ax, c_s1["r"], c_s2["l"], color=AMBER)
    _draw_arrow(ax, c_s2["r"], c_s5["l"], color=AMBER)
    _draw_ortho(ax, [c_s5["r"], (77.9, 14.0), (77.9, 22.1), l_out["l"]], color=GREEN)

    _draw_footer(
        ax,
        _t(
            lang,
            "防幻觉红线：极低 DRR 场景纯生成易改写清辅音；\n工程上优先用判别先验锚定（StoRM / 因果 $D_\\phi$）+ 直线 OT-CFM 控步数。",
            "Anti-Hallucination Rule: Pure generation risks phoneme errors at very low DRR;\nanchor with a discriminative prior (StoRM / causal $D_\\phi$) + straight OT-CFM ODE steps.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 6. fig237 — Ch08: Classical BSS Alternating Optimization (AuxIVA / ILRMA / FastMNMF2)
# ---------------------------------------------------------------------------
def build_fig237(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "经典盲源分离三大交替优化闭环：AuxIVA、ILRMA 与 FastMNMF2",
        "Classical BSS Alternating Optimization: AuxIVA, ILRMA & FastMNMF2",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Col 1: AuxIVA
    _draw_lane(
        ax,
        1.0,
        7.0,
        30.5,
        61.5,
        _t(lang, "AuxIVA（正定 $M=N$）", "AuxIVA (Determined $M=N$)"),
        color=BLUE,
        fill=PAPER_BG,
    )
    a1 = _draw_card(
        ax,
        2.8,
        50.8,
        26.9,
        10.5,
        _t(lang, "宽带包络锁跨频排列", "Broadband Envelope Lock"),
        _t(lang, "$r_n[\\ell]=\\sqrt{\\sum_k |y_n[k,\\ell]|^2}$\n全频共享球对称超高斯先验", "$r_n[\\ell]=\\sqrt{\\sum_k |y_n[k,\\ell]|^2}$\nShared super-Gaussian prior"),
        color=BLUE,
    )
    a2 = _draw_card(
        ax,
        2.8,
        35.5,
        26.9,
        12.2,
        _t(lang, "IP / ISS 交替解混更新", "IP / ISS Demixing Update"),
        _t(lang, "加权协方差 $\\mathbf{V}_n[k]$\nIP 逐行求解 / ISS 无求逆秩一\n单调降辅助函数保收敛", "Weighted SCM $\\mathbf{V}_n[k]$\nIP row solve / ISS inv-free\nMonotonic MM convergence"),
        color=PURPLE,
    )
    a3 = _draw_card(
        ax,
        2.8,
        21.2,
        26.9,
        11.0,
        _t(lang, "MDP 最小失真回投", "MDP Back-Projection"),
        _t(lang, "消除尺度模糊 $\\mathbf{W}^{-1}$ 回投\n恢复参考麦真实幅相", "Resolve scale via $\\mathbf{W}^{-1}$\nRestore ref-mic amp/phase"),
        color=GREEN,
    )
    _draw_card(
        ax,
        2.8,
        9.0,
        26.9,
        9.2,
        _t(lang, "定位：轻量、零训练", "Role: Fast, Zero-Training"),
        _t(lang, "ISS 无矩阵求逆适合嵌入式\n弱点：无频谱音色先验", "ISS fits embedded CPUs\nLimit: no spectral prior"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, a1["b"], a2["t"], color=BLUE)
    _draw_arrow(ax, a2["b"], a3["t"], color=PURPLE)
    _draw_ortho(ax, [(29.7, 41.6), (30.7, 41.6), (30.7, 56.0), (29.7, 56.0)], color=BLUE, ls="--")

    # Col 2: ILRMA
    _draw_lane(
        ax,
        34.7,
        7.0,
        30.6,
        61.5,
        _t(lang, "ILRMA（正定 + NMF 先验）", "ILRMA (Determined + NMF)"),
        color=AMBER,
        fill=PAPER_BG,
    )
    b1 = _draw_card(
        ax,
        36.5,
        50.8,
        27.0,
        10.5,
        _t(lang, "低秩 NMF 音色谱模型", "Low-Rank NMF Prior"),
        _t(lang, "$\\sigma_n^2[k,\\ell]=(\\mathbf{T}_n\\mathbf{V}_n)_{k,\\ell}$\n基谱 $\\mathbf{T}_n$ × 激活 $\\mathbf{V}_n$ 锁排列", "$\\sigma_n^2[k,\\ell]=(\\mathbf{T}_n\\mathbf{V}_n)_{k,\\ell}$\nBasis $\\mathbf{T}_n$ x act. $\\mathbf{V}_n$"),
        color=AMBER,
    )
    b2 = _draw_card(
        ax,
        36.5,
        35.5,
        27.0,
        12.2,
        _t(lang, "双块交替优化闭环", "Two-Block Alternating Loop"),
        _t(lang, "① NMF 乘法更新 $\\mathbf{T}_n,\\mathbf{V}_n$\n② IP / ISS 更新空间解混 $\\mathbf{W}[k]$\n同步重整尺度防发散", "1) Multiplicative $\\mathbf{T}_n,\\mathbf{V}_n$\n2) IP / ISS spatial $\\mathbf{W}[k]$\nJoint scale normalization"),
        color=PURPLE,
    )
    b3 = _draw_card(
        ax,
        36.5,
        21.2,
        27.0,
        11.0,
        _t(lang, "MDP 回投还原各源", "MDP Back-Projection"),
        _t(lang, "复原各声源参考麦图像\n谐波/乐器与稳态语音极稳", "Recovers ref-mic images\nStrong on harmonic sources"),
        color=GREEN,
    )
    _draw_card(
        ax,
        36.5,
        9.0,
        27.0,
        9.2,
        _t(lang, "定位：强排列锁定", "Role: Tight Perm. Lock"),
        _t(lang, "音色拉链抑跨频串台\n弱点：仍限于 $M=N$ 正定", "Spectral lock cuts swaps\nLimit: determined $M=N$"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, b1["b"], b2["t"], color=AMBER)
    _draw_arrow(ax, b2["b"], b3["t"], color=PURPLE)
    _draw_ortho(ax, [(63.5, 41.6), (64.5, 41.6), (64.5, 56.0), (63.5, 56.0)], color=AMBER, ls="--")

    # Col 3: FastMNMF2
    _draw_lane(
        ax,
        68.5,
        7.0,
        30.5,
        61.5,
        _t(lang, "FastMNMF2（欠定 / 强混响）", "FastMNMF2 (Underdetermined)"),
        color=GREEN,
        fill=PAPER_BG,
    )
    f1 = _draw_card(
        ax,
        70.3,
        50.8,
        26.9,
        10.5,
        _t(lang, "联合对角化 $\\mathbf{Q}[k]$ 建模", "Joint Diag. $\\mathbf{Q}[k]$ Model"),
        _t(lang, "$\\mathbf{G}_n[k]=\\mathbf{Q}^{-1}[k]\\mathrm{diag}(\\tilde{\\mathbf{g}}_n)\\mathbf{Q}^{-H}[k]$\n全频共享空间权重 $\\tilde{\\mathbf{g}}_n$", "$\\mathbf{G}_n[k]=\\mathbf{Q}^{-1}[k]\\mathrm{diag}(\\tilde{\\mathbf{g}}_n)\\mathbf{Q}^{-H}[k]$\nFreq-shared weights $\\tilde{\\mathbf{g}}_n$"),
        color=GREEN,
    )
    f2 = _draw_card(
        ax,
        70.3,
        35.5,
        26.9,
        12.2,
        _t(lang, "三元交替更新闭环", "3-Way Alternating Update"),
        _t(lang, "① NMF 乘法更新 $\\mathbf{T}_n,\\mathbf{V}_n$\n② 更新对角空间权重 $\\tilde{\\mathbf{g}}_n$\n③ IP 逐行更新对角化阵 $\\mathbf{Q}[k]$", "1) NMF update $\\mathbf{T}_n,\\mathbf{V}_n$\n2) Update diag weights $\\tilde{\\mathbf{g}}_n$\n3) IP update $\\mathbf{Q}[k]$"),
        color=BLUE,
    )
    f3 = _draw_card(
        ax,
        70.3,
        21.2,
        26.9,
        11.0,
        _t(lang, "欠定多通道维纳重构 MWF", "Underdetermined MWF"),
        _t(lang, "对角空间求逆算力降 $O(M^2)$\n$\\mathbf{Q}^{-1}$ 逆变输出各源图像", "Diagonal inverse saves $O(M^2)$\n$\\mathbf{Q}^{-1}$ reconstructs $N>M$"),
        color=GREEN,
    )
    _draw_card(
        ax,
        70.3,
        9.0,
        26.9,
        9.2,
        _t(lang, "定位：破 $M\\geq N$ 上限", "Role: Breaks $M\\geq N$"),
        _t(lang, "支持欠定 $N>M$ 与强混响\n含 Jacobian 项保严格似然", "Handles $N>M$ & high $T_{60}$\nRetains Jacobian likelihood"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, f1["b"], f2["t"], color=GREEN)
    _draw_arrow(ax, f2["b"], f3["t"], color=BLUE)
    _draw_ortho(ax, [(97.2, 41.6), (98.2, 41.6), (98.2, 56.0), (97.2, 56.0)], color=GREEN, ls="--")

    # Evolution arrows across columns
    _draw_arrow(ax, (31.6, 56.0), (34.6, 56.0), color=CHARCOAL, lw=1.8)
    _draw_arrow(ax, (65.4, 56.0), (68.4, 56.0), color=CHARCOAL, lw=1.8)

    _draw_footer(
        ax,
        _t(
            lang,
            "统一脉络：三者均属零训练统计盲分离——AuxIVA 靠包络锁频，ILRMA 叠加 NMF 音色先验，\nFastMNMF2 以联合对角化 $\\mathbf{Q}[k]$ + 欠定 MWF 跨入 $N>M$ 与强混响场景。",
            "Unified View: Zero-training BSS — AuxIVA locks via envelope, ILRMA adds NMF spectral prior,\nand FastMNMF2 unlocks underdetermined ($N>M$) MWF via joint diagonalization $\\mathbf{Q}[k]$.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 7. fig238 — Ch08: GSS Industrial Three-Lane Meeting Architecture
# ---------------------------------------------------------------------------
def build_fig238(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "引导源分离（GSS）工业三车道架构与漏检防反灌机制",
        "Guided Source Separation (GSS) Industrial Three-Lane Architecture",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Top entry bar: RTTM + +/-15 s Context Expansion
    c_in = _draw_card(
        ax,
        1.5,
        60.4,
        97.0,
        7.8,
        _t(lang, "入口：长会议多麦录音 + RTTM 说话人边界 $\\to$ 左右各扩窗 ±15 s 上下文 $[t_s-15, t_e+15]$", "Entry: Multi-Mic Meeting + RTTM Boundaries $\\to$ ±15 s Context $[t_s-15, t_e+15]$"),
        _t(lang, "扩窗补足独白帧防空间矩阵 $\\mathbf{B}_j[k]$ 欠估计；构造二值活动掩码 $a_j[\\ell]\\in\\{0,1\\}$ 外加常活跃背景类 $a_0\\equiv 1$", "Context adds solo frames for full-rank $\\mathbf{B}_j[k]$; build activity $a_j[\\ell]\\in\\{0,1\\}$ + always-on noise $a_0\\equiv 1$"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )

    # Lane 1: MIMO-WPE
    _draw_lane(
        ax,
        1.0,
        42.4,
        98.0,
        16.2,
        _t(lang, "车道 1：MIMO-WPE 预去混响与关键分叉（保未归一化副本）", "Lane 1: MIMO-WPE Pre-Dereverberation & Critical Split"),
        color=BLUE,
        fill=PAPER_BG,
    )
    l1_a = _draw_card(
        ax,
        2.5,
        43.8,
        36.0,
        8.4,
        _t(lang, "MIMO-WPE 去混响复谱", "MIMO-WPE Dereverberation"),
        _t(lang, "输出 $\\mathbf{X}_{\\mathrm{wpe}}:[F,M,T_{\\mathrm{ext}}]$ 剥除晚期混响", "Outputs $\\mathbf{X}_{\\mathrm{wpe}}:[F,M,T_{\\mathrm{ext}}]$"),
        color=BLUE,
    )
    l1_b = _draw_card(
        ax,
        42.5,
        43.8,
        27.0,
        8.4,
        _t(lang, "单位球归一化（进车道 2）", "Unit-Sphere Norm ($\\to$ Lane 2)"),
        _t(lang, "$\\mathbf{z}=\\mathbf{X}_{\\mathrm{wpe}}/\\|\\mathbf{X}_{\\mathrm{wpe}}\\|_2$ 剥音量", "$\\mathbf{z}=\\mathbf{X}_{\\mathrm{wpe}}/\\|\\mathbf{X}_{\\mathrm{wpe}}\\|_2$"),
        color=PURPLE,
    )
    l1_c = _draw_card(
        ax,
        72.8,
        43.8,
        24.5,
        8.4,
        _t(lang, "未归一化副本（直通车道 3）", "Raw Copy ($\\to$ Lane 3)"),
        _t(lang, "严禁拿单位球 $\\mathbf{z}$ 算 MVDR！", "Never feed unit $\\mathbf{z}$ to MVDR!"),
        color=RED,
    )
    # Entry -> Lane 1 drops cleanly to the right of Lane 1 title pill then corridors left
    _draw_ortho(ax, [(64.0, 60.4), (64.0, 53.5), (20.5, 53.5), l1_a["t"]], color=CHARCOAL)
    _draw_arrow(ax, l1_a["r"], l1_b["l"], color=BLUE)
    _draw_ortho(ax, [(38.5, 50.0), (40.5, 50.0), (40.5, 52.8), (85.0, 52.8), l1_c["t"]], color=RED, ls="--")

    # Lane 2: Activity-gated cACGMM EM
    _draw_lane(
        ax,
        1.0,
        24.4,
        69.5,
        16.2,
        _t(lang, "车道 2：活动门控 cACGMM EM（20 轮安全迭代）", "Lane 2: Activity-Gated cACGMM EM (20 Safe Iters)"),
        color=PURPLE,
        fill=PAPER_BG,
    )
    l2_e = _draw_card(
        ax,
        2.5,
        25.6,
        32.0,
        9.0,
        _t(lang, "安全 log-sum-exp E 步", "Safe log-sum-exp E-Step"),
        _t(lang, "先置非活跃类 $L_j=-\\infty$\n仅在活跃类算 softmax 防 NaN", "Set inactive $L_j=-\\infty$ first\nLog-sum-exp over active only"),
        color=PURPLE,
    )
    l2_m = _draw_card(
        ax,
        37.2,
        25.6,
        31.8,
        9.0,
        _t(lang, "稳健 M 步与收缩回退", "Robust M-Step & Shrinkage"),
        _t(lang, "更新 $\\mathbf{B}_j \\to$ 厄米化 $\\to$ 迹归 $M$\n向 $\\mathbf{I}_M$ 收缩（低样本回退）", "Update $\\mathbf{B}_j \\to$ Herm. $\\to$ tr=$M$\nShrink to $\\mathbf{I}_M$ if sparse"),
        color=AMBER,
    )
    # Lane 1 -> Lane 2 drops cleanly to the right of Lane 2 title pill then corridors left
    _draw_ortho(ax, [l1_b["b"], (56.0, 35.6), (18.5, 35.6), l2_e["t"]], color=PURPLE)
    _draw_arrow(ax, l2_e["r"], l2_m["l"], color=PURPLE)
    # Guard box on the right side of Row 2: Missed Diarization Warning
    c_warn = _draw_card(
        ax,
        72.5,
        24.4,
        26.5,
        16.2,
        _t(lang, "漏检防反灌警示", "Missed-Diarization Guard"),
        _t(lang, "RTTM 若漏标目标说话人：\n人声被吸入背景类 $a_0\\equiv 1$\n$\\to$ 污染 $\\mathbf{R}_{\\mathrm{int}}$ 导致自消！\n对策：扩窗 + 边界外扩缓冲", "If RTTM misses target:\nSpeech leaks to noise $a_0$\n$\\to$ poisons $\\mathbf{R}_{\\mathrm{int}}$ (cancel!)\nFix: context + edge pad"),
        color=RED,
        fill=TINT_RED,
    )

    # Lane 3: Mask SCM + Souden-MVDR
    _draw_lane(
        ax,
        1.0,
        6.8,
        98.0,
        15.8,
        _t(lang, "车道 3：原始功率掩码 SCM 累加与 Souden-MVDR 目标提取", "Lane 3: Raw-Power Mask SCM & Souden-MVDR Extraction"),
        color=GREEN,
        fill=PAPER_BG,
    )
    l3_a = _draw_card(
        ax,
        2.5,
        8.0,
        31.0,
        8.6,
        _t(lang, "原始功率加权协方差", "Raw-Power Mask SCMs"),
        _t(lang, "用 $\\gamma_{j^*}$ 与未归一化 $\\mathbf{X}_{\\mathrm{wpe}}$\n分别累加 $\\mathbf{R}_{\\mathrm{tar}},\\mathbf{R}_{\\mathrm{int}}$", "Accumulate $\\mathbf{R}_{\\mathrm{tar}},\\mathbf{R}_{\\mathrm{int}}$\nfrom $\\gamma_{j^*}$ & raw $\\mathbf{X}_{\\mathrm{wpe}}$"),
        color=GREEN,
    )
    l3_b = _draw_card(
        ax,
        36.5,
        8.0,
        30.5,
        8.6,
        _t(lang, "自动选参考麦 + Souden-MVDR", "Auto Ref-Mic + Souden-MVDR"),
        _t(lang, "最大后验 SNR 选 $r^*$\n$\\mathbf{w}=\\mathbf{R}_{\\mathrm{int}}^{-1}\\mathbf{R}_{\\mathrm{tar}}\\mathbf{e}_{r^*}/\\mathrm{tr}(\\cdot)$", "Max post-SNR picks $r^*$\nClosed-form Souden-MVDR"),
        color=BLUE,
    )
    l3_c = _draw_card(
        ax,
        70.0,
        8.0,
        27.3,
        8.6,
        _t(lang, "裁回原目标话段输出", "Crop to Target Segment"),
        _t(lang, "iSTFT 并裁回 $[t_s,t_e]$\n直供下游 ASR 解码", "iSTFT & crop to $[t_s,t_e]$\nFeed downstream ASR"),
        color=GREEN,
    )
    # Lane 2 soft mask -> Lane 3 drops to the right of Lane 3 title pill, then corridors left
    _draw_ortho(ax, [(64.0, 25.6), (64.0, 17.6), (14.5, 17.6), (14.5, 16.6)], color=PURPLE)
    # Lane 1 raw copy -> Lane 3 routes along far right then under Lane 3 title pill
    _draw_ortho(ax, [(97.3, 48.0), (99.4, 48.0), (99.4, 18.2), (24.5, 18.2), (24.5, 16.6)], color=RED, ls="--")
    _draw_arrow(ax, l3_a["r"], l3_b["l"], color=GREEN)
    _draw_arrow(ax, l3_b["r"], l3_c["l"], color=BLUE)

    _draw_footer(
        ax,
        _t(
            lang,
            "工业标杆（CHiME-6/8 & NOTSOFAR-1）：单位球归一化令 cACGMM 免疫音量起伏，\n未归一化副本保住 MVDR 正确功率加权，安全 log-sum-exp 消除非活跃类下溢 NaN。",
            "Industrial Benchmark (CHiME-6/8 & NOTSOFAR-1): Unit-sphere norm frees cACGMM from loudness jitter;\nraw copy preserves MVDR power weighting, and safe log-sum-exp avoids inactive NaN underflow.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 8. fig239 — Ch08: uPIT Silence-Aware Loss, Sliding-Window CSS & Graph-PIT
# ---------------------------------------------------------------------------
def build_fig239(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "现代会议深度分离：uPIT 静音感知损失、滑窗 CSS 与 Graph-PIT 图着色",
        "Modern Meeting Separation: Silence-Aware uPIT, Sliding-Window CSS & Graph-PIT",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Top-left lane: uPIT with dual-state silence-aware loss
    _draw_lane(
        ax,
        1.0,
        35.5,
        47.5,
        33.2,
        _t(lang, "训练范式 A：uPIT 双态静音感知损失", "Training A: uPIT Silence-Aware Loss"),
        color=BLUE,
        fill=PAPER_BG,
    )
    u_a = _draw_card(
        ax,
        2.6,
        51.4,
        20.2,
        11.6,
        _t(lang, "$C$ 轨网络预测", "$C$-Track Prediction"),
        _t(lang, "遍历 $C!$ 全排列 $\\pi$\n求最小损失配对 $\\pi^*$", "Search $C!$ perms $\\pi$\nPick min-loss $\\pi^*$"),
        color=BLUE,
    )
    u_b = _draw_card(
        ax,
        25.4,
        51.4,
        21.4,
        11.6,
        _t(lang, "静音梯度爆炸陷阱", "Silent-Track Trap"),
        _t(lang, "缺席轨真值 $s=0$\n标准 SI-SDR 分母归零\n诱发 NaN 与梯度爆", "Absent target $s=0$\nSI-SDR divides by 0\nNaN / grad blowup"),
        color=RED,
    )
    u_c = _draw_card(
        ax,
        2.6,
        37.2,
        44.2,
        11.2,
        _t(lang, "双态静音感知损失（活跃轨 + 静音轨分治）", "Dual-State Silence-Aware Loss (Active + Silent)"),
        _t(lang, "活跃参考轨：标准 SI-SDR / 负对数信噪比损失\n静音参考轨：有界能量抑制 $\\log(\\|\\hat{s}\\|^2+\\tau\\|x\\|^2)$ 稳压零底噪", "Active track: standard SI-SDR / negative SNR loss\nSilent track: bounded energy $\\log(\\|\\hat{s}\\|^2+\\tau\\|x\\|^2)$"),
        color=GREEN,
    )
    _draw_arrow(ax, u_a["r"], u_b["l"], color=RED)
    _draw_arrow(ax, u_a["b"], (12.7, 48.4), color=BLUE)
    _draw_arrow(ax, u_b["b"], (36.1, 48.4), color=RED)

    # Top-right lane: Graph-PIT
    _draw_lane(
        ax,
        50.5,
        35.5,
        48.5,
        33.2,
        _t(lang, "训练范式 B：Graph-PIT 重叠冲突图着色", "Training B: Graph-PIT Conflict Graph Coloring"),
        color=PURPLE,
        fill=PAPER_BG,
    )
    g_a = _draw_card(
        ax,
        52.0,
        51.4,
        22.2,
        11.6,
        _t(lang, "构重叠冲突图", "Overlap Conflict Graph"),
        _t(lang, "话段为节点、重叠连边\n突破 $K\\leq C$ 人数上限", "Node=utt, edge=overlap\nBreaks $K\\leq C$ cap"),
        color=PURPLE,
    )
    g_b = _draw_card(
        ax,
        76.6,
        51.4,
        20.8,
        11.6,
        _t(lang, "$C$ 色图着色分配", "$C$-Color Assignment"),
        _t(lang, "不重叠话段同色入同轨\n2–3 轨承载 6–8 人长会", "Disjoint segs share track\n2–3 tracks fit 6–8 spkrs"),
        color=AMBER,
    )
    g_c = _draw_card(
        ax,
        52.0,
        37.2,
        45.4,
        11.2,
        _t(lang, "图着色最小置换监督", "Graph-Colored Min-Perm Loss"),
        _t(lang, "仅在合法着色子集搜索最优轨映射\n端到端适配长会议轮流插话与未知人数", "Optimize over valid colorings only\nHandles turn-taking & unknown speaker count"),
        color=GREEN,
    )
    _draw_arrow(ax, g_a["r"], g_b["l"], color=PURPLE)
    _draw_arrow(ax, g_a["b"], (63.1, 48.4), color=PURPLE)
    _draw_arrow(ax, g_b["b"], (87.0, 48.4), color=AMBER)

    # Bottom full-width lane: Sliding-Window CSS Inference
    _draw_lane(
        ax,
        1.0,
        7.0,
        98.0,
        26.5,
        _t(lang, "长会议推理闭环：2.4 s / 0.8 s 滑窗连续语音分离（CSS）与跨窗拼接", "Long-Meeting Inference: 2.4 s / 0.8 s Sliding-Window CSS & Cross-Chunk Stitching"),
        color=GREEN,
        fill=PAPER_BG,
    )
    s1 = _draw_card(
        ax,
        2.5,
        13.2,
        20.0,
        13.5,
        _t(lang, "滑窗切块输入", "Sliding Window"),
        _t(lang, "窗长 2.4 s / 移 0.8 s\n相邻重叠 1.6 s\n单人段旁路门控", "Win 2.4 s / Hop 0.8 s\n1.6 s overlap region\n0S/0L bypass gate"),
        color=BLUE,
    )
    s2 = _draw_card(
        ax,
        25.5,
        13.2,
        22.5,
        13.5,
        _t(lang, "局部分离主干", "Local Separator"),
        _t(lang, "Conformer-CSS /\nTF-GridNet 输出 $C$ 轨\n块内无串话、块间乱序", "Conformer-CSS /\nTF-GridNet ($C$ tracks)\nClean inside chunk"),
        color=PURPLE,
    )
    s3 = _draw_card(
        ax,
        51.0,
        13.2,
        23.5,
        13.5,
        _t(lang, "跨窗排列与幅相校准", "Stitch & Gain Calib."),
        _t(lang, "重叠区相关性匹配轨号\n同步校准极性翻转\n与跨窗增益跳变", "Overlap corr. aligns IDs\nFixes polarity flip &\nchunk gain jump"),
        color=AMBER,
    )
    s4 = _draw_card(
        ax,
        77.5,
        13.2,
        19.8,
        13.5,
        _t(lang, "连续 $C$ 轨无跳变流", "Continuous $C$-Track"),
        _t(lang, "重叠加窗合成输出\n送多麦 MVDR / ASR\n(NOTSOFAR / LibriCSS)", "Overlap-add output\nTo MVDR / ASR\n(LibriCSS / NOTSOFAR)"),
        color=GREEN,
    )
    _draw_arrow(ax, s1["r"], s2["l"], color=BLUE)
    _draw_arrow(ax, s2["r"], s3["l"], color=PURPLE)
    _draw_arrow(ax, s3["r"], s4["l"], color=AMBER)

    _draw_footer(
        ax,
        _t(
            lang,
            "会议实战细节：LibriCSS 0S/0L 单人段须开旁路门控防清擦音拆分拉高 WER；\n滑窗 CSS 跨窗拼接须同时校准轨排列、极性翻转与块间增益跳变。",
            "Practical Note: On 0S/0L single-speaker segments, enable bypass gating to prevent fricative splitting;\nCSS stitching must align track permutation, polarity flip & cross-chunk gain jointly.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 9. fig240 — Ch09: Circular UKF / Log SIR-PF & GNN / JPDA / MHT Tracking Loop
# ---------------------------------------------------------------------------
def build_fig240(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "非线性圆周滤波（UKF / 对数 SIR-PF）与多目标关联三剑客（GNN / JPDA / MHT）",
        "Nonlinear Circular Filtering (UKF / Log SIR-PF) & Multi-Target Association (GNN / JPDA / MHT)",
        fig_h=6.4,
        y_max=72.0,
        top_margin=0.905,
    )

    # Upper-left: Circular UKF
    _draw_lane(
        ax,
        1.0,
        40.5,
        47.8,
        30.0,
        _t(lang, "单目标圆周核 A：圆周 UKF（跨 ±179° 零折返）", "Circular Filter A: Circular UKF (Wrap-Safe ±179°)"),
        color=BLUE,
        fill=PAPER_BG,
    )
    k1 = _draw_card(
        ax,
        2.4,
        52.5,
        19.0,
        11.2,
        _t(lang, "$2n+1$ Sigma 点", "$2n+1$ Sigma Pts"),
        _t(lang, "Cholesky 采样点\n经 $f(\\cdot),h(\\cdot)$ 推进", "Cholesky sigma set\nPass via $f(\\cdot),h(\\cdot)$"),
        color=BLUE,
    )
    k2 = _draw_card(
        ax,
        23.8,
        52.5,
        23.8,
        11.2,
        _t(lang, "圆周均值与新息环绕", "Circular Mean & Wrap"),
        _t(lang, "$\\mathrm{atan2}(\\sum w\\sin\\theta,\\sum w\\cos\\theta)$\n$\\mathrm{wrap}_{180}$ 防 $+179^\\circ$ 跳 $0^\\circ$", "$\\mathrm{atan2}(\\sum w\\sin\\theta,\\sum w\\cos\\theta)$\n$\\mathrm{wrap}_{180}$ avoids $0^\\circ$ flip"),
        color=GREEN,
    )
    _draw_card(
        ax,
        2.4,
        42.0,
        45.2,
        8.2,
        _t(lang, "交叉协方差 $\\mathbf{P}_{xz}$ + 卡尔曼更新（三阶精度、免求雅可比）", "Cross-Cov $\\mathbf{P}_{xz}$ + KF Update (3rd-Order, No Jacobian)"),
        color=BLUE,
        fill=TINT_BLUE,
    )
    _draw_arrow(ax, k1["r"], k2["l"], color=BLUE)
    _draw_arrow(ax, k2["b"], (35.7, 50.2), color=GREEN)

    # Upper-right: Log-domain SIR-PF
    _draw_lane(
        ax,
        50.8,
        40.5,
        48.2,
        30.0,
        _t(lang, "单目标圆周核 B：对数域 SIR 粒子滤波（多峰抗混响）", "Circular Filter B: Log-Domain SIR-PF (Multi-Modal)"),
        color=PURPLE,
        fill=PAPER_BG,
    )
    p1 = _draw_card(
        ax,
        52.2,
        52.5,
        23.2,
        11.2,
        _t(lang, "对数权重 + log-sum-exp", "Log Weights + LSE"),
        _t(lang, "$\\log\\tilde{w}^{(i)}=\\log w+\\log g(z|\\theta)$\n减最大对数防下溢", "$\\log\\tilde{w}^{(i)}=\\log w+\\log g(z|\\theta)$\nMax-shift stops underflow"),
        color=PURPLE,
    )
    p2 = _draw_card(
        ax,
        77.6,
        52.5,
        20.0,
        11.2,
        _t(lang, "系统重采样（等距梳）", "Systematic Resample"),
        _t(lang, "$N_{\\mathrm{eff}}<N/2$ 触发重采\n$O(N)$ 低方差防退化", "If $N_{\\mathrm{eff}}<N/2$\n$O(N)$ low-var. comb"),
        color=AMBER,
    )
    _draw_card(
        ax,
        52.2,
        42.0,
        45.4,
        8.2,
        _t(lang, "圆周向量和后验 $\\hat{\\theta}=\\mathrm{atan2}(\\sum w\\sin\\theta^{(i)},\\sum w\\cos\\theta^{(i)})$", "Circular Posterior $\\hat{\\theta}=\\mathrm{atan2}(\\sum w\\sin\\theta^{(i)},\\sum w\\cos\\theta^{(i)})$"),
        color=PURPLE,
        fill=TINT_PURPLE,
    )
    _draw_arrow(ax, p1["r"], p2["l"], color=PURPLE)
    _draw_arrow(ax, p2["b"], (87.6, 50.2), color=AMBER)

    # Lower full-width lane: Multi-Target Association Trio
    _draw_lane(
        ax,
        1.0,
        7.0,
        98.0,
        31.2,
        _t(lang, "多目标数据关联三剑客闭环（输入观测集 $Z_k$ 与门控预测轨 $\\to$ 分配后回传上排滤波更新）", "Multi-Target Data Association Trio (Gated $Z_k$ $\\to$ Assign $\\to$ Feed Upper Filter Update)"),
        color=GREEN,
        fill=PAPER_BG,
    )
    m1 = _draw_card(
        ax,
        2.5,
        14.0,
        29.5,
        17.5,
        _t(lang, "1. GNN 全局最近邻（匈牙利）", "1. GNN (Hungarian)"),
        _t(lang, "马氏门控 $d^2\\leq\\gamma$ 构代价阵\n$O(N^3)$ 一对一硬指派\n算力最省、零延迟\n弱点：双人交叉易互换 ID", "Mahalanobis gate $d^2\\leq\\gamma$\n$O(N^3)$ hard 1-to-1 assign\nFastest, zero latency\nLimit: ID swap on crossing"),
        color=BLUE,
    )
    m2 = _draw_card(
        ax,
        35.2,
        14.0,
        29.6,
        17.5,
        _t(lang, "2. JPDA 联合概率验证矩阵", "2. JPDA Validation Matrix"),
        _t(lang, "DFS 枚举可行关联事件\n算边际权重 $\\beta_{j,t}$ 软加权新息\n协方差含扩散项 $\\mathbf{P}_{\\mathrm{spr}}$\n弱点：双人紧贴易轨迹粘连", "Enumerate feasible events\nSoft marginals $\\beta_{j,t}$\nAdds spread term $\\mathbf{P}_{\\mathrm{spr}}$\nLimit: track coalescence"),
        color=AMBER,
    )
    m3 = _draw_card(
        ax,
        68.0,
        14.0,
        29.5,
        17.5,
        _t(lang, "3. MHT 多假说与 $N$-scan 剪枝", "3. MHT + $N$-Scan Pruning"),
        _t(lang, "维护轨迹分支假设树\n累积 LLR 求解最大权独立集\n回溯 $N$ 帧剪掉竞争子树\n最优抗交叉（代价：$N$ 帧延迟）", "Branching hypothesis tree\nMax-weight indep. set (LLR)\nPrune after $N$ scans\nBest ID lock ($N$-frame lag)"),
        color=GREEN,
    )
    # Bottom closed-loop arrow showing feedback to upper filters
    _draw_edge_tag(
        ax,
        50.0,
        10.2,
        _t(
            lang,
            "复杂度拐点：集群超过 6–8 人时 JPDA / MHT 组合枚举剧增，须切 Murty Top-K 或转随机有限集（图 241）",
            "Scaling Knee: Above 6–8 speakers, JPDA/MHT explodes $\\to$ switch to Murty Top-K or RFS (Fig. 241)",
        ),
        color=RED,
        edge=RED,
        fill=TINT_RED,
    )
    # Upward vertical arrows connecting association lane back to upper filters
    _draw_arrow(ax, (24.5, 38.2), (24.5, 40.5), color=BLUE, lw=1.7)
    _draw_arrow(ax, (74.5, 38.2), (74.5, 40.5), color=PURPLE, lw=1.7)

    _draw_footer(
        ax,
        _t(
            lang,
            "圆周底线：$(+179^\\circ + (-179^\\circ))/2 = 0^\\circ$ 是追踪头号惨案，\n圆周 UKF 新息环绕与对数 SIR-PF 向量和后验均须在单位圆上闭环运算。",
            "Circular Invariant: $(+179^\\circ + (-179^\\circ))/2 = 0^\\circ$ is fatal —\nboth UKF innovation wrapping and log SIR-PF posterior estimation must run on the unit circle.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 10. fig241 — Ch09: GM-PHD + LMB + Bar-Shalom OOSM + 3-State Lifecycle
# ---------------------------------------------------------------------------
def build_fig241(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "随机有限集（GM-PHD / LMB）、Bar-Shalom 一步 OOSM 与三态生命周期",
        "RFS Tracking (GM-PHD / LMB), Bar-Shalom 1-Step OOSM & 3-State Lifecycle",
        fig_h=6.4,
        y_max=72.0,
        top_margin=0.905,
    )

    # Top full-width lane: GM-PHD 4-step + LMB label upgrade
    _draw_lane(
        ax,
        1.0,
        40.5,
        98.0,
        30.0,
        _t(lang, "顶层：GM-PHD 四步免关联递推 + LMB / $\\delta$-GLMB 带标签防换号", "Top: GM-PHD 4-Step Association-Free Recursion + LMB / $\\delta$-GLMB Labels"),
        color=BLUE,
        fill=PAPER_BG,
    )
    g1 = _draw_card(
        ax,
        2.5,
        53.0,
        21.0,
        10.8,
        _t(lang, "① 预测（存活 + 新生）", "1. Predict (Surv.+Birth)"),
        _t(lang, "旧峰乘存活率 $P_S w$\n拼入新生高斯 $\\gamma_b$", "Scale survivors $P_S w$\nAdd birth Gaussians $\\gamma_b$"),
        color=BLUE,
    )
    g2 = _draw_card(
        ax,
        26.5,
        53.0,
        22.5,
        10.8,
        _t(lang, "② 更新（观测分蛋糕）", "2. Update (Soft Split)"),
        _t(lang, "$(1-P_D)w$ 漏检留存\n每观测按似然软切分", "$(1-P_D)w$ miss term\nSplit obs. by likelihood"),
        color=PURPLE,
    )
    g3 = _draw_card(
        ax,
        52.0,
        53.0,
        22.5,
        10.8,
        _t(lang, "③ 剪枝・合并・截断", "3. Prune, Merge, Cap"),
        _t(lang, "去 $w<T_p$，马氏 $d^2\\leq U$ 合并\n限 $J_{\\max}$ 防分量爆炸", "Drop $w<T_p$, merge $d^2\\leq U$\nCap at $J_{\\max}$ components"),
        color=AMBER,
    )
    g4 = _draw_card(
        ax,
        77.5,
        53.0,
        19.8,
        10.8,
        _t(lang, "④ 状态提取 $w>0.5$", "4. Extract $w>0.5$"),
        _t(lang, "总面积 $\\approx$ 期望人数\n语音取 $P_D\\in[0.65,0.80]$", "Area $\\approx$ expected count\nAudio $P_D\\in[0.65,0.80]$"),
        color=GREEN,
    )
    _draw_arrow(ax, g1["r"], g2["l"], color=BLUE)
    _draw_arrow(ax, g2["r"], g3["l"], color=PURPLE)
    _draw_arrow(ax, g3["r"], g4["l"], color=AMBER)

    # LMB sub-strip inside top lane
    _draw_card(
        ax,
        2.5,
        42.2,
        94.8,
        8.2,
        _t(lang, "带标签升级：LMB / $\\delta$-GLMB 绑定出生标签 $\\ell=(k_b,i)$ $\\to$ 展开更新 (Gibbs/Murty) $\\to$ 最小 KL 投影回 LMB", "Labeled Upgrade: LMB Birth Labels $\\ell=(k_b,i)$ $\\to$ $\\delta$-GLMB Update (Gibbs/Murty) $\\to$ Min-KL to LMB"),
        _t(lang, "根治无标签 PHD 的“幽灵吸权效应”与双人交叉换号，兼顾线性内存与长期 ID 连续性", "Eliminates spooky effect & crossing swaps with linear memory and persistent track IDs"),
        color=GREEN,
        fill=TINT_GREEN,
    )

    # Bottom-left lane: Bar-Shalom 1-step OOSM
    _draw_lane(
        ax,
        1.0,
        7.0,
        48.5,
        31.2,
        _t(lang, "左下：Bar-Shalom 含过程噪声一步 OOSM 回溯", "Bottom-Left: Bar-Shalom 1-Step OOSM"),
        color=PURPLE,
        fill=PAPER_BG,
    )
    o1 = _draw_card(
        ax,
        2.6,
        22.5,
        21.0,
        9.4,
        _t(lang, "滞后量测 $\\mathbf{z}_d$ 到达", "Delayed Obs. $\\mathbf{z}_d$"),
        _t(lang, "视觉滞后 60–150 ms\n不可篡改时间戳硬融", "60–150 ms visual lag\nNever fake timestamp"),
        color=RED,
    )
    o2 = _draw_card(
        ax,
        26.4,
        22.5,
        21.4,
        9.4,
        _t(lang, "重构过去过程噪声", "Reconstruct Noise"),
        _t(lang, "算 $\\hat{\\mathbf{v}}_{k,d|k}$ 与 $\\mathbf{P}_{sv|k}$\n逆映射得 $\\hat{\\mathbf{s}}_{d|k},\\mathbf{P}_{dd|k}$", "Compute $\\hat{\\mathbf{v}}_{k,d|k},\\mathbf{P}_{sv|k}$\nRetro-map $\\hat{\\mathbf{s}}_{d|k},\\mathbf{P}_{dd|k}$"),
        color=PURPLE,
    )
    o3 = _draw_card(
        ax,
        2.6,
        9.2,
        45.2,
        10.2,
        _t(lang, "等效增益 $\\mathbf{W}_{\\mathrm{oosm}}$ 无偏修正当前态", "Unbiased Current-State Fusion via $\\mathbf{W}_{\\mathrm{oosm}}$"),
        _t(lang, "$\\hat{\\mathbf{s}}_{k|k}^{\\mathrm{new}}=\\hat{\\mathbf{s}}_{k|k}+\\mathbf{W}_{\\mathrm{oosm}}(\\mathbf{z}_d-\\mathbf{H}_d\\hat{\\mathbf{s}}_{d|k})$\n一步滞后内与全历史队列重放增广 KF 严格等价", "$\\hat{\\mathbf{s}}_{k|k}^{\\mathrm{new}}=\\hat{\\mathbf{s}}_{k|k}+\\mathbf{W}_{\\mathrm{oosm}}(\\mathbf{z}_d-\\mathbf{H}_d\\hat{\\mathbf{s}}_{d|k})$\nExact parity with full-history replay KF"),
        color=BLUE,
    )
    _draw_arrow(ax, o1["r"], o2["l"], color=RED)
    _draw_arrow(ax, o2["b"], (37.1, 19.4), color=PURPLE)

    # Bottom-right lane: 3-state lifecycle FSM
    _draw_lane(
        ax,
        51.2,
        7.0,
        47.8,
        31.2,
        _t(lang, "右下：轨迹三态生命周期状态机（含停顿保号）", "Bottom-Right: 3-State Track Lifecycle FSM"),
        color=AMBER,
        fill=PAPER_BG,
    )
    st1 = _draw_card(
        ax,
        52.8,
        22.0,
        20.5,
        9.8,
        _t(lang, "Tentative 候选试用", "Tentative"),
        _t(lang, "滤除单帧拍手虚警\n连中 $N_{\\mathrm{conf}}$ 帧晋升", "Rejects clap FPs\n$N_{\\mathrm{conf}}$ hits promote"),
        color=AMBER,
    )
    st2 = _draw_card(
        ax,
        76.5,
        22.0,
        20.8,
        9.8,
        _t(lang, "Confirmed 确认锁定", "Confirmed"),
        _t(lang, "输出平滑指向给波束\n持续刷新有效时间戳", "Drives beamformer\nRefreshes $t_{\\mathrm{last}}$"),
        color=GREEN,
    )
    st3 = _draw_card(
        ax,
        76.5,
        9.2,
        20.8,
        9.2,
        _t(lang, "Coasting 滑行保持", "Coasting"),
        _t(lang, "0.2–2.0 s 停顿保号\n惯性外推、方差扩增", "0.2–2.0 s pause hold\nCoast + var. grows"),
        color=BLUE,
    )
    st4 = _draw_card(
        ax,
        52.8,
        9.2,
        20.5,
        9.2,
        _t(lang, "超时回收销毁", "Deleted / Retired"),
        _t(lang, "龄期 $a_k>a_{\\max}$ 退役\n重现交 Ch15 声纹 Re-ID", "Retire if $a_k>a_{\\max}$\nRe-ID via Ch15 spk"),
        color=RED,
    )
    _draw_arrow(ax, st1["r"], st2["l"], color=GREEN)
    _draw_arrow(ax, (84.0, 22.0), (84.0, 18.4), color=BLUE)
    _draw_arrow(ax, (89.8, 18.4), (89.8, 22.0), color=GREEN)
    _draw_arrow(ax, st3["l"], st4["r"], color=RED)
    _draw_arrow(ax, st1["b"], st4["t"], color=RED, ls="--")

    _draw_footer(
        ax,
        _t(
            lang,
            "纯音频工程红线：切勿把雷达 $P_D=0.98$ 搬进语音（0.3 s 换气即清零轨迹）；\n长停顿退役后，由下游 Ch15 声纹注册（Speaker Re-ID）接力完成跨停顿永久身份对齐。",
            "Audio Pitfall: Never copy radar $P_D=0.98$ (a 0.3 s breath erases tracks);\nhand long-pause track re-entry to downstream Ch15 Speaker Re-ID for persistent identity.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# 11. fig242 — Ch09: ODAS Real-Time 3D Pipeline & Robot IMU Compensation
# ---------------------------------------------------------------------------
def build_fig242(lang: str = "zh") -> matplotlib.figure.Figure:
    fig, ax = _make_canvas(
        lang,
        "ODAS 纯 C 实时 3D 听觉管线与移动机器人 IMU 自转前馈补偿流",
        "ODAS Pure-C Real-Time 3D Audition Pipeline & Robot IMU Ego-Rotation Compensation",
        fig_h=6.3,
        y_max=70.0,
        top_margin=0.905,
    )

    # Upper lane: ODAS pure-C 3-module pipeline
    _draw_lane(
        ax,
        1.0,
        39.5,
        98.0,
        29.2,
        _t(lang, "上路：ODAS 嵌入式纯 C 实时 3D 听觉管线（16 kHz / 128 点 = 8 ms，零动态分配，RPi4 单核 < 25%）", "Upper: ODAS Embedded Pure-C 3D Pipeline (16 kHz / 8 ms Hop, Zero Malloc, RPi4 < 25% Core)"),
        color=BLUE,
        fill=PAPER_BG,
    )
    d0 = _draw_card(
        ax,
        2.4,
        49.2,
        14.2,
        12.5,
        _t(lang, "$M$ 麦 PCM 流", "$M$-Mic PCM"),
        _t(lang, "16 kHz STFT\nhop=128 (8 ms)\n多通道频谱", "16 kHz STFT\nhop=128 (8 ms)\nMulti-ch spec"),
        color=CHARCOAL,
        fill=TINT_NEUTRAL,
    )
    d1 = _draw_card(
        ax,
        19.0,
        49.2,
        25.0,
        12.5,
        _t(lang, "mod_ssl 球面 SRP", "mod_ssl Ico-SRP"),
        _t(lang, "正二十面体层级查表 LUT\n粗 L=2 (162) $\\to$ 精 L=4 (2562)\n贪婪去峰输出 nPots=4", "Icosahedron LUT grid\nL=2 (162) $\\to$ L=4 (2562)\nGreedy top nPots=4"),
        color=BLUE,
    )
    d2 = _draw_card(
        ax,
        46.4,
        49.2,
        26.0,
        12.5,
        _t(lang, "mod_sst 双池追踪", "mod_sst Dual-Pool"),
        _t(lang, "6D 单位球 KF/PF + 切面投影\nProbation(5 帧) $\\to$ Active\n$\\leftrightarrow$ Inactive(150–250 帧)", "6D sphere KF/PF + tan. proj\nProbation(5) $\\to$ Active\n$\\leftrightarrow$ Inactive(150–250)"),
        color=PURPLE,
    )
    d3 = _draw_card(
        ax,
        74.8,
        49.2,
        22.6,
        12.5,
        _t(lang, "mod_sss 分离输出", "mod_sss DGSS Out"),
        _t(lang, "DGSS 几何约束分离\n+ MS 维纳后滤\n4 路音频 + JSON 3D 轨", "DGSS geometric sep.\n+ MS Wiener postfilter\n4 streams + 3D JSON"),
        color=GREEN,
    )
    _draw_arrow(ax, d0["r"], d1["l"], color=CHARCOAL)
    _draw_arrow(ax, d1["r"], d2["l"], color=BLUE)
    _draw_arrow(ax, d2["r"], d3["l"], color=PURPLE)

    _draw_edge_tag(
        ax,
        50.0,
        43.4,
        _t(
            lang,
            "数值修正提醒：mod_sst 球面归一化 $\\mathbf{u}\\leftarrow\\mathbf{u}/\\|\\mathbf{u}\\|_2$ 后，须做切面投影 $(\\mathbf{I}-\\mathbf{u}\\mathbf{u}^\\top)\\mathbf{P}(\\mathbf{I}-\\mathbf{u}\\mathbf{u}^\\top)$",
            "Numerical Note: After unit-sphere norm $\\mathbf{u}\\leftarrow\\mathbf{u}/\\|\\mathbf{u}\\|_2$, project cov. $(\\mathbf{I}-\\mathbf{u}\\mathbf{u}^\\top)\\mathbf{P}(\\mathbf{I}-\\mathbf{u}\\mathbf{u}^\\top)$",
        ),
        color=BLUE,
        edge=BLUE,
        fill=TINT_BLUE,
    )

    # Lower lane: Mobile Robot IMU Ego-Rotation Feedforward Compensation
    _draw_lane(
        ax,
        1.0,
        7.0,
        98.0,
        30.5,
        _t(lang, "下路：移动机器人 IMU 角速度自转前馈补偿与世界系 3D 具身融合（LOCATA Task 5/6 & RoboHEARD）", "Lower: Mobile Robot IMU Ego-Rotation Feedforward & World-Frame 3D Fusion (LOCATA T5/6 & RoboHEARD)"),
        color=GREEN,
        fill=PAPER_BG,
    )
    m_arr = _draw_card(
        ax,
        2.4,
        21.8,
        20.2,
        9.4,
        _t(lang, "阵列系观测 $\\mathbf{u}_{\\mathrm{A},k}$", "Array-Frame $\\mathbf{u}_{\\mathrm{A},k}$"),
        _t(lang, "转头诱发 $-\\omega_{\\mathrm{ego}}\\Delta t$\n假漂移（抖动 > 6°）", "Turn adds $-\\omega_{\\mathrm{ego}}\\Delta t$\nDrift (> 6° jitter)"),
        color=RED,
    )
    m_imu = _draw_card(
        ax,
        2.4,
        9.2,
        20.2,
        9.6,
        _t(lang, "板载 IMU 陀螺仪", "Onboard IMU Gyro"),
        _t(lang, "角速度 $\\omega_{\\mathrm{ego},k-1}$\n姿态阵 $\\mathbf{R}_{\\mathrm{WA}}(t_k)$", "Yaw rate $\\omega_{\\mathrm{ego},k-1}$\nPose $\\mathbf{R}_{\\mathrm{WA}}(t_k)$"),
        color=AMBER,
    )
    m_ff = _draw_card(
        ax,
        25.8,
        13.2,
        40.4,
        14.8,
        _t(lang, "预测步自转前馈扣除 + 世界系投影", "Feedforward Ego-Removal + World Map"),
        _t(lang, "1D: $\\theta_{k|k-1}=\\mathrm{wrap}(\\theta_{k-1}+\\dot{\\theta}\\Delta t-\\omega_{\\mathrm{ego}}\\Delta t)$\n3D: $\\mathbf{u}_{\\mathrm{W},k}=\\mathbf{R}_{\\mathrm{WA}}(t_k)\\,\\mathbf{u}_{\\mathrm{A},k}$\n先扣平台自转，滤波器只追目标真运动", "1D: $\\theta_{k|k-1}=\\mathrm{wrap}(\\theta_{k-1}+\\dot{\\theta}\\Delta t-\\omega_{\\mathrm{ego}}\\Delta t)$\n3D: $\\mathbf{u}_{\\mathrm{W},k}=\\mathbf{R}_{\\mathrm{WA}}(t_k)\\,\\mathbf{u}_{\\mathrm{A},k}$\nFilter tracks true target motion only"),
        color=GREEN,
    )
    m_fuse = _draw_card(
        ax,
        69.2,
        13.2,
        28.2,
        14.8,
        _t(lang, "抗自转世界系 3D 追踪", "Ego-Invariant 3D Track"),
        _t(lang, "无门控误拒、锁定真方位\n视觉 (STNet / ROAM-ASD)\n+ 声纹 Re-ID 跨遮挡保号\n抗近场电机自噪闭环", "No gate false-rejects\nVisual STNet / ROAM\n+ Speaker Re-ID hold\nMotor ego-noise robust"),
        color=BLUE,
    )
    _draw_ortho(ax, [m_arr["r"], (24.2, 26.5), (24.2, 23.0), (25.8, 23.0)], color=RED)
    _draw_ortho(ax, [m_imu["r"], (24.2, 14.0), (24.2, 18.0), (25.8, 18.0)], color=AMBER)
    _draw_arrow(ax, m_ff["r"], m_fuse["l"], color=GREEN)

    _draw_footer(
        ax,
        _t(
            lang,
            "具身听觉要点：静态机房只需 ODAS 固定球面闭环；\n移动机器人与智能眼镜必须引入 IMU 前馈补偿，否则快速转头会令门控误拒真声源。",
            "Embodied Key: Static rooms need only ODAS;\nmobile robots & smart glasses require IMU feedforward so rapid head turns never trigger gate rejections.",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Builder registry
# ---------------------------------------------------------------------------
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig232_pbfdaf_pbfdkf_aec_flow.png": build_fig232,
    "fig233_webrtc_aec3_state_machine_flow.png": build_fig233,
    "fig234_neural_aec_train_infer_flow.png": build_fig234,
    "fig235_wpe_rlswpe_wpd_flow.png": build_fig235,
    "fig236_diffusion_and_streamfm_flow.png": build_fig236,
    "fig237_auxiva_ilrma_fastmnmf2_flow.png": build_fig237,
    "fig238_gss_three_lane_meeting_flow.png": build_fig238,
    "fig239_upit_css_graphpit_flow.png": build_fig239,
    "fig240_ukf_pf_jpda_mht_tracking_flow.png": build_fig240,
    "fig241_gmphd_lmb_oosm_lifecycle_flow.png": build_fig241,
    "fig242_odas_pipeline_and_imu_tracking_flow.png": build_fig242,
}


# ---------------------------------------------------------------------------
# Metadata, purity, layout validation & CLI
# ---------------------------------------------------------------------------
def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_metadata(filename: str, lang: str) -> dict[str, str]:
    script_path = Path(__file__).resolve()
    plot_style_path = ROOT / "scripts/plot_style.py"
    script_sha = _sha256_file(script_path)
    inputs = {
        SOURCE_SCRIPT_REL: script_sha,
        "scripts/plot_style.py": _sha256_file(plot_style_path),
    }
    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": SOURCE_SCRIPT_REL,
        "SourceScriptDigest": script_sha,
        "Language": lang,
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def check_english_cjk_purity(fig: matplotlib.figure.Figure) -> list[str]:
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen:
            continue
        seen.add(id(artist))
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if txt and txt.strip() and _CJK_OR_FULLWIDTH_RE.search(txt):
            offenders.append(" ".join(txt.split()))
    return offenders


def _parse_langs(raw: str) -> tuple[str, ...]:
    val = raw.strip().lower()
    if val == "both":
        return ("zh", "en")
    if val in ("zh", "en"):
        return (val,)
    raise ValueError(f"Unsupported --lang={raw!r}; expected zh, en, or both.")


def _matches_only(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
        if not _FIG_NUM_TOKEN_RE.match(tok) and filename.startswith(tok):
            return True
    return False


def _normalize_only(raw: list[str] | None) -> list[str] | None:
    if not raw:
        return None
    out: list[str] = []
    for item in raw:
        for tok in item.split(","):
            t = tok.strip()
            if t:
                out.append(t)
    return out or None


def generate_all(
    langs: tuple[str, ...],
    only_tokens: list[str] | None = None,
    strict: bool = True,
) -> int:
    failures: list[str] = []
    count = 0
    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)
        for filename in FIGURE_FILENAMES:
            if not _matches_only(filename, only_tokens):
                continue
            builder = FIGURE_BUILDERS[filename]
            fig = builder(lang)
            fig.patch.set_facecolor(PAPER_BG)

            # Strict Gate A-E check with A4 font floor >= 7.5 pt
            issues = check_figure_text_collisions(
                fig,
                strict_gates=True,
                a4_width_in=A4_TEXT_WIDTH_IN,
                min_a4_pt=MIN_A4_PT_TARGET,
                min_font_pt=10.4,
            )
            cjk_hits = check_english_cjk_purity(fig) if lang == "en" else []

            dest = out_dir / filename
            meta = build_metadata(filename, lang)
            try:
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=True,
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=PAD_INCHES,
                    facecolor=PAPER_BG,
                    close=True,
                    strict_layout=False,
                )
            except FigureLayoutError as exc:
                failures.append(f"{out_dir.name}/{filename}: {exc}")
                plt.close(fig)
                continue

            os.chmod(dest, 0o644)
            size_kib = dest.stat().st_size / 1024.0
            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
            w_in = px_w / float(DPI)
            h_in = px_h / float(DPI)

            tags: list[str] = []
            if issues:
                tags.append(f"GATES={len(issues)}")
                for it in issues:
                    failures.append(
                        f"{out_dir.name}/{filename} [{it.get('gate','BASE')}/{it['kind']}]: {it['detail']}"
                    )
            if cjk_hits:
                tags.append(f"CJK={len(cjk_hits)}")
                failures.append(f"{out_dir.name}/{filename} [CJK]: {cjk_hits}")
            if not (8.6 <= w_in <= MAX_FIGURE_WIDTH + 1e-6):
                tags.append(f"WIDTH={w_in:.2f}in")
                failures.append(f"{out_dir.name}/{filename}: width {w_in:.2f} in out of range")
            if size_kib > MAX_FILE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB")
                failures.append(f"{out_dir.name}/{filename}: {size_kib:.1f} KiB > {MAX_FILE_KIB:.0f} KiB")
            if mode != "P":
                tags.append(f"MODE={mode}")
                failures.append(f"{out_dir.name}/{filename}: expected 256-color mode 'P', got {mode!r}")

            status = "OK" if not tags else ", ".join(tags)
            rel = dest.relative_to(ROOT).as_posix()
            print(
                f"{rel:58s} {size_kib:6.1f} KiB  {mode:3s}  "
                f"{px_w}x{px_h} ({w_in:.2f}x{h_in:.2f} in)  [{status}]"
            )
            count += 1

    print(f"\n[v3_flowcharts_part2] Generated {count} PNG(s), failures={len(failures)}.")
    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        if strict:
            return 1
    return 0


def check_existing(
    langs: tuple[str, ...],
    only_tokens: list[str] | None = None,
) -> int:
    script_path = Path(__file__).resolve()
    expected_sha = _sha256_file(script_path)
    plot_style_sha = _sha256_file(ROOT / "scripts/plot_style.py")
    checked = 0
    total_bytes = 0
    errors: list[str] = []

    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for filename in FIGURE_FILENAMES:
            if not _matches_only(filename, only_tokens):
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
            if fsize == 0:
                errors.append(f"{rel}: empty file")
                continue
            if size_kib > MAX_FILE_KIB:
                errors.append(f"{rel}: {size_kib:.1f} KiB exceeds {MAX_FILE_KIB:.0f} KiB")

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
                info = dict(img.info)
                dpi_val = info.get("dpi")

            if mode != "P":
                errors.append(f"{rel}: expected mode 'P' (256-color), got {mode!r}")
            if dpi_val:
                dx = float(dpi_val[0])
                if abs(dx - DPI) > 1.0:
                    errors.append(f"{rel}: expected DPI~{DPI}, got {dpi_val}")
                w_in = px_w / dx
                if not (8.6 <= w_in <= MAX_FIGURE_WIDTH + 1e-6):
                    errors.append(f"{rel}: width {w_in:.2f} in out of [8.6, {MAX_FIGURE_WIDTH}]")
            if info.get("FigureFilename") != filename:
                errors.append(f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})")
            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                errors.append(f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})")
            if info.get("SourceScriptDigest") != expected_sha:
                errors.append(f"{rel}: SourceScriptDigest stale or missing")
            if info.get("Language") != lang:
                errors.append(f"{rel}: Language mismatch ({info.get('Language')!r})")
            raw_inputs = info.get("GeneratorInputs")
            if not raw_inputs:
                errors.append(f"{rel}: GeneratorInputs missing")
            else:
                try:
                    gi = json.loads(raw_inputs)
                    if gi.get(SOURCE_SCRIPT_REL) != expected_sha:
                        errors.append(f"{rel}: GeneratorInputs[{SOURCE_SCRIPT_REL}] stale")
                    if gi.get("scripts/plot_style.py") != plot_style_sha:
                        errors.append(f"{rel}: GeneratorInputs[scripts/plot_style.py] stale")
                except json.JSONDecodeError:
                    errors.append(f"{rel}: GeneratorInputs invalid JSON")

    print(
        f"[check] Verified {checked} PNG(s), total {total_bytes / 1024.0:.1f} KiB, "
        f"errors={len(errors)}."
    )
    if errors:
        for e in errors:
            print(f"  FAIL: {e}")
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate and verify v3.0 native bilingual flowcharts Part 2 (fig232-fig242)."
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language(s) to build or check (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter specific figure prefixes or names (e.g. --only fig233,fig236).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only check of existing PNG mode, DPI, width, size, and metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 11 canonical flowchart filenames and exit.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Report issues without exiting non-zero.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0

    langs = _parse_langs(args.lang)
    only_tokens = _normalize_only(args.only)

    if args.check:
        return check_existing(langs=langs, only_tokens=only_tokens)

    return generate_all(langs=langs, only_tokens=only_tokens, strict=not args.no_strict)


if __name__ == "__main__":
    raise SystemExit(main())
