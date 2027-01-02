# -*- coding: utf-8 -*-
"""v3.0 Native Bilingual Vector Flowcharts — Part 4 (fig254–fig262).

Covers Special Arrays (Chapters 12–15) and Industrial Dynamic Multichannel
Simulation Infrastructure (Chapter 17 / Appendix B) with 9 publication-grade
bilingual architecture flowcharts:

    1. fig254_imaging_deconv_and_rosi_flow.png          (Ch12)
    2. fig255_ultrasonic_hilbert_ssb_flow.png           (Ch12)
    3. fig256_dwacd_sro_and_tidanse_dasf_flow.png       (Ch13)
    4. fig257_adhoc_multiphone_meeting_flow.png         (Ch13)
    5. fig258_ivas_masa_dirac_bsm_flow.png              (Ch14)
    6. fig259_hybrid_anc_oec_hearthrough_flow.png       (Ch14)
    7. fig260_four_modality_tse_fusion_flow.png         (Ch15)
    8. fig261_diarization_sedicow_meeting_flow.png      (Ch15)
    9. fig262_dynamic_multich_sim_training_flow.png     (Ch17)

Usage (from repository root):
    .venv/bin/python scripts/v3_flowcharts_part4.py --lang both
    .venv/bin/python scripts/v3_flowcharts_part4.py --lang zh --only fig256
    .venv/bin/python scripts/v3_flowcharts_part4.py --check
    .venv/bin/python scripts/v3_flowcharts_part4.py --list

Quality & Metadata Contract:
- Warm academic paper palette & helpers from ``scripts/plot_style.py``.
- Canvas width 8.8–9.4 in, 200 DPI, 256-color indexed PNG (``mode == 'P'``),
  every single PNG <= 180 KiB.
- Strict Gate A–E visual layout validation with A4-scaled font floor >= 7.5 pt
  (raw font >= 10.6 pt across all visible text), zero text overlap or clipping,
  zero ASCII ``->``, zero missing glyph warnings, and zero CJK / fullwidth leaks
  in English figures.
- Deterministic PngInfo provenance metadata:
  ``SourceScript="scripts/v3_flowcharts_part4.py"``, ``FigureFilename``,
  ``SourceScriptDigest``, ``Language``, and ``GeneratorInputs``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import numpy as np
from PIL import Image

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        FigureLayoutError,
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
        _measure_text_px,
        _wrap_text_to_px,
        apply_book_style,
        check_figure_text_collisions,
        save_book_figure,
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        FigureLayoutError,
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
        _measure_text_px,
        _wrap_text_to_px,
        apply_book_style,
        check_figure_text_collisions,
        save_book_figure,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Constants & strict contract thresholds
# ---------------------------------------------------------------------------
SOURCE_SCRIPT_REL = "scripts/v3_flowcharts_part4.py"
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

DPI = 200
FIG_W_IN = 9.0
MIN_WIDTH_IN = 8.8
MAX_WIDTH_IN = 9.4
MAX_SIZE_KIB = 180.0

# Font hierarchy guaranteeing A4-scaled >= 7.5 pt at saved width ~9.0–9.2 in:
# 10.6 * 6.5 / 9.0 = 7.66 pt >= 7.5 pt.
FS_SUP_FLOW = 13.4
FS_GROUP = 10.9
FS_CARD_TITLE = 10.8
FS_CARD_BODY = 10.6
FS_EDGE = 10.6

_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)
_MATH_SPAN_RE = re.compile(r"\$[^$]*\$")
_BARE_SUB_SUP_RE = re.compile(
    r"(?:[A-Za-z\u0370-\u03ff0-9]_(?:\{[^}]+\}|[A-Za-z0-9]+)"
    r"|[A-Za-z\u0370-\u03ff0-9\)]\^(?:\{[^}]+\}|-?[A-Za-z0-9]+)"
    r"|\{[A-Za-z0-9_]+\})"
)
_ZH_MATH_SIM_RANGE_RE = re.compile(r"\d\s*\\sim\s*\d")
_FIG_NUM_TOKEN_RE = re.compile(r"^fig\d+$")


# ---------------------------------------------------------------------------
# Renderer-aware vector flowchart primitives
# ---------------------------------------------------------------------------
def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _get_renderer(ax: plt.Axes) -> Any:
    fig = ax.figure
    if not hasattr(fig, "_cached_renderer") or fig._cached_renderer is None:
        fig.canvas.draw()
    return fig.canvas.get_renderer()


def _box_size_px(ax: plt.Axes, x: float, y: float, w: float, h: float) -> tuple[float, float]:
    p0 = ax.transData.transform((x, y))
    p1 = ax.transData.transform((x + w, y + h))
    return abs(float(p1[0] - p0[0])), abs(float(p1[1] - p0[1]))


def _make_canvas(
    title: str,
    height_in: float = 5.9,
    y_max: float = 66.0,
    width_in: float = FIG_W_IN,
) -> tuple[matplotlib.figure.Figure, plt.Axes]:
    """Create a warm-paper full-bleed vector diagram canvas with clean suptitle."""
    fig = plt.figure(figsize=(width_in, height_in), dpi=DPI, facecolor=PAPER_BG)
    ax = fig.add_axes([0.010, 0.012, 0.980, 0.910])
    ax.set_facecolor(PAPER_BG)
    ax.set_xlim(0.0, 100.0)
    ax.set_ylim(0.0, y_max)
    ax.axis("off")
    fig.suptitle(
        strip_figure_prefix(title),
        x=0.5,
        y=0.972,
        fontsize=FS_SUP_FLOW,
        fontweight="bold",
        color=INK,
        ha="center",
        va="top",
    )
    fig.canvas.draw()
    return fig, ax


def _round_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str = AXES_BG,
    ec: str = BORDER,
    lw: float = 1.2,
    ls: str = "-",
    radius: float = 1.0,
    alpha: float = 1.0,
    zorder: float = 2.0,
) -> FancyBboxPatch:
    """Draw a rounded box with crisp corners compensated for axis aspect ratio."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    fig_w, fig_h = ax.figure.get_size_inches()
    pos = ax.get_position()
    ax_w_in = fig_w * pos.width
    ax_h_in = fig_h * pos.height
    sx = ax_w_in / max(1e-6, (x1 - x0))
    sy = ax_h_in / max(1e-6, (y1 - y0))
    mut_aspect = sx / max(1e-6, sy)

    r_eff = min(radius, 0.35 * w, 0.35 * h / max(mut_aspect, 1e-6))
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={r_eff:.4f}",
        mutation_aspect=mut_aspect,
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _group_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    color: str = BLUE,
    *,
    fill: str | None = None,
    ls: str = "--",
    lw: float = 1.25,
    header_pad_y: float = 1.0,
    zorder: float = 1.0,
) -> FancyBboxPatch:
    """Draw a soft-tinted group container with an interior top-left title pill."""
    fc = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    box = _round_box(
        ax,
        x,
        y,
        w,
        h,
        fc=fc,
        ec=color,
        lw=lw,
        ls=ls,
        radius=1.3,
        alpha=0.60,
        zorder=zorder,
    )
    renderer = _get_renderer(ax)
    box_w_px, _ = _box_size_px(ax, x, y, w, h)
    wrapped = _wrap_text_to_px(
        ax,
        label,
        max(40.0, box_w_px - 44.0),
        renderer,
        fontsize=FS_GROUP,
        fontweight="bold",
        linespacing=1.12,
    )
    ax.text(
        x + 1.2,
        y + h - header_pad_y,
        wrapped,
        ha="left",
        va="top",
        fontsize=FS_GROUP,
        fontweight="bold",
        color=color,
        linespacing=1.12,
        zorder=zorder + 1.2,
        bbox={
            "boxstyle": "round,pad=0.20,rounding_size=0.22",
            "facecolor": PAPER_BG,
            "edgecolor": color,
            "linewidth": 0.9,
            "alpha": 0.97,
        },
    )
    return box


def _card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str = "",
    color: str = BLUE,
    *,
    fill: str | None = None,
    title_color: str | None = None,
    lw: float = 1.35,
    ls: str = "-",
    title_fs: float = FS_CARD_TITLE,
    body_fs: float = FS_CARD_BODY,
    linespacing: float = 1.16,
    badge: str | None = None,
    pad_x_px: float = 14.0,
    gap_px: float = 8.0,
    zorder: float = 3.0,
) -> FancyBboxPatch:
    """Draw a rounded semantic card with renderer-measured auto-wrap & vertical centering."""
    fc = fill if fill is not None else COLOR_TO_TINT.get(color, AXES_BG)
    tc = title_color if title_color is not None else color
    patch = _round_box(
        ax,
        x,
        y,
        w,
        h,
        fc=fc,
        ec=color,
        lw=lw,
        ls=ls,
        radius=0.95,
        zorder=zorder,
    )

    renderer = _get_renderer(ax)
    box_w_px, box_h_px = _box_size_px(ax, x, y, w, h)
    max_w_px = max(24.0, box_w_px - 2.0 * pad_x_px)
    cx = x + 0.5 * w

    display_title = f"{badge} · {title}" if badge else title
    wrapped_title = _wrap_text_to_px(
        ax,
        display_title,
        max_w_px,
        renderer,
        fontsize=title_fs,
        fontweight="bold",
        linespacing=1.12,
    )

    if not body:
        ax.text(
            cx,
            y + 0.5 * h,
            wrapped_title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="bold",
            color=tc,
            linespacing=linespacing,
            zorder=zorder + 0.5,
        )
        return patch

    wrapped_body = _wrap_text_to_px(
        ax,
        body,
        max_w_px,
        renderer,
        fontsize=body_fs,
        fontweight="normal",
        linespacing=linespacing,
    )

    _, th_px = _measure_text_px(
        ax, wrapped_title, renderer, fontsize=title_fs, fontweight="bold", linespacing=1.12
    )
    _, bh_px = _measure_text_px(
        ax, wrapped_body, renderer, fontsize=body_fs, fontweight="normal", linespacing=linespacing
    )

    # Dynamically place title and body centered vertically inside the card with safe gap
    eff_gap = gap_px
    total_h = th_px + bh_px + eff_gap
    if total_h > box_h_px - 10.0:
        eff_gap = max(4.0, (box_h_px - 10.0) - th_px - bh_px)
        total_h = th_px + bh_px + eff_gap

    p_bot = ax.transData.transform((cx, y))[1]
    p_top = ax.transData.transform((cx, y + h))[1]
    mid_px = 0.5 * (p_bot + p_top)
    top_block_px = mid_px + 0.5 * total_h
    title_cy_px = top_block_px - 0.5 * th_px
    body_cy_px = top_block_px - th_px - eff_gap - 0.5 * bh_px

    inv = ax.transData.inverted()
    title_y = float(inv.transform((0.0, title_cy_px))[1])
    body_y = float(inv.transform((0.0, body_cy_px))[1])

    ax.text(
        cx,
        title_y,
        wrapped_title,
        ha="center",
        va="center",
        fontsize=title_fs,
        fontweight="bold",
        color=tc,
        linespacing=1.12,
        zorder=zorder + 0.5,
    )
    ax.text(
        cx,
        body_y,
        wrapped_body,
        ha="center",
        va="center",
        fontsize=body_fs,
        color=INK,
        linespacing=linespacing,
        zorder=zorder + 0.5,
    )
    return patch


def _banner(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    color: str = RED,
    *,
    fill: str | None = None,
    ls: str = "--",
    lw: float = 1.15,
    fontsize: float = FS_CARD_BODY,
    fontweight: str = "normal",
    pad_x_px: float = 14.0,
    zorder: float = 3.0,
) -> FancyBboxPatch:
    """Draw a full-width note/warning/summary strip with automatic wrapping."""
    fc = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    patch = _round_box(
        ax,
        x,
        y,
        w,
        h,
        fc=fc,
        ec=color,
        lw=lw,
        ls=ls,
        radius=0.85,
        zorder=zorder,
    )
    renderer = _get_renderer(ax)
    box_w_px, _ = _box_size_px(ax, x, y, w, h)
    wrapped = _wrap_text_to_px(
        ax,
        text,
        max(30.0, box_w_px - 2.0 * pad_x_px),
        renderer,
        fontsize=fontsize,
        fontweight=fontweight,
        linespacing=1.16,
    )
    ax.text(
        x + 0.5 * w,
        y + 0.5 * h,
        wrapped,
        ha="center",
        va="center",
        fontsize=fontsize,
        fontweight=fontweight,
        color=INK,
        linespacing=1.16,
        zorder=zorder + 0.5,
    )
    return patch


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.55,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    mutation_scale: float = 13.0,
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


def _poly_arrow(
    ax: plt.Axes,
    pts: list[tuple[float, float]],
    *,
    color: str = CHARCOAL,
    lw: float = 1.55,
    ls: str = "-",
    mutation_scale: float = 13.0,
    zorder: float = 5.0,
) -> None:
    if len(pts) < 2:
        return
    if len(pts) > 2:
        xs = [p[0] for p in pts[:-1]]
        ys = [p[1] for p in pts[:-1]]
        ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, solid_capstyle="round", zorder=zorder)
    _arrow(
        ax,
        pts[-2],
        pts[-1],
        color=color,
        lw=lw,
        ls=ls,
        mutation_scale=mutation_scale,
        zorder=zorder,
    )


def _edge_label(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    color: str = CHARCOAL,
    *,
    fontsize: float = FS_EDGE,
    edge: str = "none",
    fill: str = PAPER_BG,
    zorder: float = 6.5,
) -> mtext.Text:
    return ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=color,
        fontweight="bold",
        linespacing=1.12,
        zorder=zorder,
        bbox={
            "boxstyle": "round,pad=0.18,rounding_size=0.2",
            "facecolor": fill,
            "edgecolor": edge,
            "linewidth": 0.85 if edge != "none" else 0.0,
            "alpha": 0.98,
        },
    )


# ---------------------------------------------------------------------------
# Figure 254 (Ch12): Four deconvolution engines + ROSI rotating-source flow
# ---------------------------------------------------------------------------
def build_fig254(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "声学成像四大反卷积引擎与 ROSI 旋转声源去多普勒重构总流程",
        "Acoustic Imaging: Four Deconvolution Engines & ROSI Rotating-Source Flow",
    )
    fig, ax = _make_canvas(title, height_in=6.0, y_max=66.0)

    # Track A: Stationary CSM deconvolution
    _group_box(
        ax,
        1.2,
        28.0,
        97.6,
        36.8,
        _t(
            lang,
            "轨道 A · 静态/风洞声场：去对角 CSM 与四大频域反卷积引擎",
            "Track A · Stationary / Wind-Tunnel Field: Diagonal-Removed CSM & 4 Deconvolution Engines",
        ),
        BLUE,
        fill=TINT_BLUE,
    )

    _card(
        ax,
        2.6,
        37.5,
        21.0,
        20.5,
        _t(lang, "同步阵 STFT 与去对角 CSM", "Array STFT & DR-CSM"),
        _t(
            lang,
            "互谱 $\\mathbf{C}(f)=\\mathbb{E}[\\mathbf{x}\\mathbf{x}^H]$\n"
            "对角去零 $\\mathbf{C}_{\\mathrm{DR}}$ 消自噪\n"
            "扫描导向矢量 $\\mathbf{w}(\\mathbf{r}_g)$",
            "CSM $\\mathbf{C}(f)=\\mathbb{E}[\\mathbf{x}\\mathbf{x}^H]$\n"
            "Diag. removal $\\mathbf{C}_{\\mathrm{DR}}$\n"
            "Steering $\\mathbf{w}(\\mathbf{r}_g)$",
        ),
        BLUE,
        fill=AXES_BG,
    )

    # 2x2 engine grid
    _card(
        ax,
        27.8,
        45.0,
        22.2,
        13.2,
        _t(lang, "DAMAS2（2D-FFT 加速）", "DAMAS2 (2D-FFT)"),
        _t(
            lang,
            "移不变 PSF 卷积近似\n频域加速非负迭代求解",
            "Shift-invariant PSF approx.\nFast non-negative 2D-FFT",
        ),
        BLUE,
    )
    _card(
        ax,
        52.2,
        45.0,
        22.2,
        13.2,
        _t(lang, "CLEAN-SC（相干剥离）", "CLEAN-SC (Coherent)"),
        _t(
            lang,
            "按峰值空间相干性扣旁瓣\n无需预设点扩散函数 PSF",
            "Iterative coherent sidelobe\npeeling; no PSF needed",
        ),
        GREEN,
    )
    _card(
        ax,
        27.8,
        29.8,
        22.2,
        13.2,
        _t(lang, "HR-CLEAN-SC（高分辨）", "HR-CLEAN-SC (High-Res)"),
        _t(
            lang,
            "高分辨基底替换常规主瓣\n突破低频瑞利分辨极限",
            "High-res basis replaces\nDAS peak; beats Rayleigh",
        ),
        PURPLE,
    )
    _card(
        ax,
        52.2,
        29.8,
        22.2,
        13.2,
        _t(lang, "Functional（$\\nu$-幂波束）", "Functional ($\\nu$-Power)"),
        _t(
            lang,
            "特征矩阵 $\\mathbf{C}^{1/\\nu}$ 锐化主瓣\n取 $\\nu$ 次幂恢复物理声压",
            "$\\mathbf{C}^{1/\\nu}$ sharpens beam;\n$\\nu$-power restores SPL",
        ),
        AMBER,
    )

    _card(
        ax,
        78.6,
        36.0,
        18.6,
        20.5,
        _t(lang, "量化声功率热力图", "Quantified SPL Map"),
        _t(
            lang,
            "1/3 倍频程频带积分\nROI 区域功率求和\n单位：dB SPL / Pa$^2$",
            "1/3-oct. band integral\nROI power summation\nUnit: dB SPL / Pa$^2$",
        ),
        GREEN,
        fill=AXES_BG,
    )

    # Parallel 4-engine bus (all 4 engines branch cleanly from DR-CSM and merge into SPL map)
    ax.plot([23.6, 25.7], [47.8, 47.8], color=BLUE, lw=1.6, zorder=5)
    ax.plot([25.7, 25.7], [36.4, 51.6], color=BLUE, lw=1.6, zorder=5)
    _arrow(ax, (25.7, 51.6), (27.8, 51.6), color=BLUE)
    _arrow(ax, (25.7, 36.4), (27.8, 36.4), color=PURPLE)
    _poly_arrow(ax, [(25.7, 44.0), (50.8, 44.0), (50.8, 51.6), (52.2, 51.6)], color=GREEN, lw=1.35)
    _poly_arrow(ax, [(50.8, 44.0), (50.8, 36.4), (52.2, 36.4)], color=AMBER, lw=1.35)

    ax.plot([74.4, 76.5], [51.6, 51.6], color=GREEN, lw=1.6, zorder=5)
    ax.plot([74.4, 76.5], [36.4, 36.4], color=AMBER, lw=1.6, zorder=5)
    ax.plot([76.5, 76.5], [36.4, 51.6], color=GREEN, lw=1.6, zorder=5)
    _arrow(ax, (76.5, 46.2), (78.6, 46.2), color=GREEN)

    # Track B: ROSI rotating-source de-Dopplerization
    _group_box(
        ax,
        1.2,
        1.2,
        97.6,
        24.8,
        _t(
            lang,
            "轨道 B · 旋转机械声源（风机/螺旋桨）：ROSI 时域去多普勒重构流水线",
            "Track B · Rotating Sources (Fans / Propellers): ROSI Time-Domain De-Dopplerization",
        ),
        AMBER,
        fill=TINT_AMBER,
    )

    _card(
        ax,
        2.6,
        8.8,
        21.0,
        11.2,
        _t(lang, "静止阵列 + 转速触发", "Static Array + Tacho"),
        _t(
            lang,
            "时域录音 $x_m[n]$\n转子角 $\\theta(t)$",
            "Time $x_m[n]$ &\nrotor angle $\\theta(t)$",
        ),
        CHARCOAL,
        fill=AXES_BG,
    )
    _card(
        ax,
        26.6,
        8.8,
        21.6,
        11.2,
        _t(lang, "时变声程追踪 $\\tau_m(t)$", "Dynamic Delay $\\tau_m(t)$"),
        _t(
            lang,
            "$\\tau_m(t)=\\|\\mathbf{r}_m-\\mathbf{r}_g(t)\\|/c$",
            "$\\tau_m(t)=\\|\\mathbf{r}_m-\\mathbf{r}_g(t)\\|/c$",
        ),
        AMBER,
        fill=AXES_BG,
    )
    _card(
        ax,
        51.2,
        8.8,
        22.2,
        11.2,
        _t(lang, "非均匀重采样去多普勒", "De-Doppler Resampling"),
        _t(
            lang,
            "对齐发射时刻\n$1/R$ 球面衰减补偿",
            "Emission-time interp.\n+ $1/R$ amplitude comp.",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        76.4,
        8.8,
        20.8,
        11.2,
        _t(lang, "随动坐标系精准成像", "Rotating-Frame Map"),
        _t(
            lang,
            "锁定单叶片叶尖与\n尾缘局部辐射源",
            "Pinpoints blade tip &\ntrailing-edge sources",
        ),
        GREEN,
        fill=AXES_BG,
    )

    _arrow(ax, (23.6, 14.4), (26.6, 14.4), color=CHARCOAL)
    _arrow(ax, (48.2, 14.4), (51.2, 14.4), color=AMBER)
    _arrow(ax, (73.4, 14.4), (76.4, 14.4), color=BLUE)

    _banner(
        ax,
        2.6,
        2.2,
        94.6,
        5.2,
        _t(
            lang,
            "物理警示：若对高速旋转源直接做静态频域 CSM，多普勒频移会将单叶片声源涂抹成环状伪影。",
            "Physics note: Static CSM on fast-spinning blades smears Doppler-shifted sources into ring artifacts.",
        ),
        RED,
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 255 (Ch12): 40 kHz Ultrasonic Leak & Hilbert-SSB Heterodyne Flow
# ---------------------------------------------------------------------------
def build_fig255(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "40 kHz 超声检漏与 Hilbert-SSB 单边带外差下变频听诊流",
        "40 kHz Ultrasonic Leak Detection & Hilbert-SSB Heterodyne Listening Flow",
    )
    fig, ax = _make_canvas(title, height_in=5.8, y_max=64.0)

    # Left shared ultrasonic front-end
    _card(
        ax,
        1.6,
        35.0,
        21.0,
        23.5,
        _t(lang, "40 kHz 超声源采集", "40 kHz Capture"),
        _t(
            lang,
            "气体湍流泄漏 / 局放\n高频微声 (35–45 kHz)\n阵列 $f_s \\geq 96\\,\\mathrm{kHz}$",
            "Gas leak / discharge\nUltrasound 35–45 kHz\nArray $f_s \\geq 96\\,\\mathrm{kHz}$",
        ),
        BLUE,
    )
    _card(
        ax,
        1.6,
        5.5,
        21.0,
        23.5,
        _t(lang, "带通滤波 + 空间聚焦", "Bandpass + Beamform"),
        _t(
            lang,
            "抑制低频工厂机噪\n波束对准漏点 $\\mathbf{r}_0$\n输出实信号 $y_{\\mathrm{bf}}(t)$",
            "Rejects plant noise\nSteers beam to $\\mathbf{r}_0$\nOutputs real $y_{\\mathrm{bf}}(t)$",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _arrow(ax, (12.1, 35.0), (12.1, 29.0), color=BLUE)

    # Upper branch: Conventional real mixing
    _group_box(
        ax,
        25.8,
        38.5,
        46.2,
        23.5,
        _t(lang, "反例 · 常规实混频（产生镜像折叠污染）", "Pitfall · Real Mixing (Image Folding)"),
        RED,
        fill=TINT_RED,
    )
    _card(
        ax,
        27.4,
        41.0,
        20.4,
        15.0,
        _t(lang, "实本振相乘", "Real LO Multiply"),
        _t(
            lang,
            "$y_{\\mathrm{bf}}(t)\\cos(2\\pi f_{\\mathrm{lo}} t)$\n$f_{\\mathrm{lo}} = 38\\,\\mathrm{kHz}$",
            "$y_{\\mathrm{bf}}(t)\\cos(2\\pi f_{\\mathrm{lo}} t)$\n$f_{\\mathrm{lo}} = 38\\,\\mathrm{kHz}$",
        ),
        RED,
        fill=AXES_BG,
    )
    _card(
        ax,
        50.2,
        41.0,
        20.4,
        15.0,
        _t(lang, "上下边带折叠混叠", "Upper/Lower Folding"),
        _t(
            lang,
            "36 kHz 与 40 kHz 信号\n同时折入 2 kHz 难分辨",
            "36 kHz noise & 40 kHz leak\nboth fold onto 2 kHz",
        ),
        RED,
        fill=AXES_BG,
    )
    _arrow(ax, (47.8, 48.5), (50.2, 48.5), color=RED)

    # Lower branch: Hilbert-SSB
    _group_box(
        ax,
        25.8,
        2.0,
        46.2,
        34.0,
        _t(lang, "推荐 · Hilbert-SSB 单边带无镜像下变频听诊", "Recommended · Hilbert-SSB Image-Free Shift"),
        GREEN,
        fill=TINT_GREEN,
    )
    _card(
        ax,
        27.4,
        19.2,
        20.4,
        11.2,
        _t(lang, "解析信号构造", "Analytic Signal"),
        _t(
            lang,
            "$z(t)=y_{\\mathrm{bf}}+\\mathrm{j}\\mathcal{H}\\{y_{\\mathrm{bf}}\\}$",
            "$z(t)=y_{\\mathrm{bf}}+\\mathrm{j}\\mathcal{H}\\{y_{\\mathrm{bf}}\\}$",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _card(
        ax,
        50.2,
        19.2,
        20.4,
        11.2,
        _t(lang, "复指数单边带移频", "Complex SSB Shift"),
        _t(
            lang,
            "$z_{\\mathrm{bb}}(t)=z(t)e^{-\\mathrm{j}2\\pi f_{\\mathrm{lo}} t}$",
            "$z_{\\mathrm{bb}}(t)=z(t)e^{-\\mathrm{j}2\\pi f_{\\mathrm{lo}} t}$",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _card(
        ax,
        27.4,
        3.6,
        43.2,
        12.8,
        _t(lang, "取实部 + 低通 $\\to$ 2 kHz 可听带听诊", "Real Part + LPF $\\to$ 2 kHz Audible Band"),
        _t(
            lang,
            "$y_{\\mathrm{aud}}(t)=\\mathrm{Re}\\{z_{\\mathrm{bb}}(t)\\}$：仅保上边带 (40$\\to$2 kHz)\n36 kHz 邻频干扰移至负频彻底滤除",
            "$y_{\\mathrm{aud}}(t)=\\mathrm{Re}\\{z_{\\mathrm{bb}}(t)\\}$: keeps 40$\\to$2 kHz\n36 kHz image shifts to $-2\\,\\mathrm{kHz}$",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _arrow(ax, (47.8, 24.8), (50.2, 24.8), color=GREEN)
    _poly_arrow(ax, [(60.4, 19.2), (60.4, 17.8), (49.0, 17.8), (49.0, 16.4)], color=GREEN)

    # Split from shared frontend to both branches
    ax.plot([22.6, 24.2], [17.2, 17.2], color=BLUE, lw=1.6, zorder=5)
    ax.plot([24.2, 24.2], [17.2, 48.5], color=CHARCOAL, lw=1.5, zorder=5)
    _arrow(ax, (24.2, 48.5), (27.4, 48.5), color=RED)
    _arrow(ax, (24.2, 24.8), (27.4, 24.8), color=GREEN)

    # Right embedded mini spectrum panels
    ax_s1 = fig.add_axes([0.752, 0.568, 0.228, 0.275])
    ax_s2 = fig.add_axes([0.752, 0.105, 0.228, 0.275])
    freqs = np.linspace(0.0, 5.0, 300)
    sig_leak = np.exp(-0.5 * ((freqs - 2.0) / 0.24) ** 2)
    sig_img = 0.85 * np.exp(-0.5 * ((freqs - 2.0) / 0.34) ** 2)

    for sub_ax in (ax_s1, ax_s2):
        sub_ax.set_facecolor(AXES_BG)
        sub_ax.spines["top"].set_visible(False)
        sub_ax.spines["right"].set_visible(False)
        sub_ax.grid(True, linestyle="--", linewidth=0.6, color=GRID, alpha=0.8)
        sub_ax.set_xlim(0.0, 5.0)
        sub_ax.set_ylim(0.0, 1.38)
        sub_ax.set_xticks([0, 2, 4])
        sub_ax.set_yticks([])
        sub_ax.tick_params(labelsize=FS_EDGE)

    ax_s1.fill_between(freqs, 0, sig_img, color=RED, alpha=0.28)
    ax_s1.plot(freqs, sig_img, color=RED, ls="--", lw=1.7)
    ax_s1.plot(freqs, sig_leak, color=BLUE, lw=1.9)
    ax_s1.set_title(
        _t(lang, "实混频输出谱（镜像重叠）", "Real Mixer (Folded)"),
        fontsize=FS_CARD_TITLE,
        color=RED,
        pad=6,
    )
    ax_s1.text(
        2.5,
        1.16,
        _t(lang, "36 与 40 kHz 叠在 2 kHz", "36 & 40 kHz overlap"),
        ha="center",
        va="center",
        fontsize=FS_EDGE,
        color=RED,
        bbox={"boxstyle": "round,pad=0.16", "facecolor": PAPER_BG, "edgecolor": RED, "lw": 0.8},
    )

    ax_s2.fill_between(freqs, 0, sig_leak, color=GREEN, alpha=0.28)
    ax_s2.plot(freqs, sig_leak, color=GREEN, lw=2.0)
    ax_s2.set_title(
        _t(lang, "Hilbert-SSB 输出谱（纯净）", "Hilbert-SSB (Clean)"),
        fontsize=FS_CARD_TITLE,
        color=GREEN,
        pad=6,
    )
    ax_s2.set_xlabel(_t(lang, "可听频率 (kHz)", "Audible Freq. (kHz)"), fontsize=FS_EDGE)
    ax_s2.text(
        2.5,
        1.16,
        _t(lang, "仅 40$\\to$2 kHz 清晰单峰", "Clean 40$\\to$2 kHz peak"),
        ha="center",
        va="center",
        fontsize=FS_EDGE,
        color=GREEN,
        bbox={"boxstyle": "round,pad=0.16", "facecolor": PAPER_BG, "edgecolor": GREEN, "lw": 0.8},
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 256 (Ch13): Dual-loop Online DWACD + TI-DANSE+ & F-DASF
# ---------------------------------------------------------------------------
def build_fig256(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "分布式无线阵列双环协同架构：外环 DWACD 同步 + 内环 TI-DANSE$^+$ / F-DASF",
        "Distributed Wireless Array Dual-Loop: Online DWACD + TI-DANSE$^+$ & F-DASF",
    )
    fig, ax = _make_canvas(title, height_in=6.0, y_max=66.0)

    # Left input nodes
    _card(
        ax,
        1.4,
        16.0,
        17.4,
        36.0,
        _t(lang, "异步无线节点\n$k = 1,\\dots,K$", "Async Nodes\n$k = 1,\\dots,K$"),
        _t(
            lang,
            "独立晶振漂移 $\\rho_k$\n"
            "未知初偏 STO\n"
            "本地 $M_k$ 路麦\n\n"
            "无硬件时钟线\n"
            "窄带无线互联",
            "Clock drift $\\rho_k$\n"
            "Unknown STO\n"
            "Local $M_k$ mics\n\n"
            "No sync cable\n"
            "Narrowband link",
        ),
        CHARCOAL,
        fill=AXES_BG,
    )

    # Outer Loop: Online DWACD
    _group_box(
        ax,
        21.6,
        38.5,
        77.0,
        26.2,
        _t(
            lang,
            "外环 · 时钟同步环：Online DWACD 互谱相干相位斜率盲估 SRO + 闭环重采样",
            "Outer Loop · Clock Sync: Online DWACD Blind SRO + Closed-Loop Resampling",
        ),
        AMBER,
        fill=TINT_AMBER,
    )

    _card(
        ax,
        23.4,
        45.2,
        21.8,
        13.2,
        _t(lang, "双窗互谱相干", "Dual-Window Coherence"),
        _t(
            lang,
            "相邻帧互谱积 $\\Psi_{kr}[k,\\ell]$\n消除声道相位只留漂移",
            "Cross-PSD prod. $\\Psi_{kr}[k,\\ell]$\nCancels room phase",
        ),
        AMBER,
        fill=AXES_BG,
    )
    _card(
        ax,
        48.6,
        45.2,
        22.8,
        13.2,
        _t(lang, "DWACD 相位斜率估 SRO", "DWACD Phase Slope"),
        _t(
            lang,
            "跨频带加权线性回归\n盲估漂移率 $\\hat{\\rho}_k$ ($< 1$ ppm)",
            "Weighted freq-slope fit\nBlind $\\hat{\\rho}_k$ ($< 1$ ppm)",
        ),
        AMBER,
        fill=AXES_BG,
    )
    _card(
        ax,
        74.8,
        45.2,
        22.2,
        13.2,
        _t(lang, "闭环分数延时重采样", "Closed-Loop Resampler"),
        _t(
            lang,
            "STFT 相位旋转 + 时域插值\n消除跨机相干崩溃",
            "STFT phase rot. + interp.\nRestores cross-node coh.",
        ),
        BLUE,
        fill=AXES_BG,
    )

    _arrow(ax, (45.2, 51.8), (48.6, 51.8), color=AMBER)
    _arrow(ax, (71.4, 51.8), (74.8, 51.8), color=AMBER)
    _poly_arrow(
        ax,
        [(85.9, 45.2), (85.9, 40.6), (34.3, 40.6), (34.3, 45.2)],
        color=RED,
        ls="--",
        lw=1.45,
    )
    _edge_label(
        ax,
        60.0,
        40.6,
        _t(lang, "残余漂移闭环反馈（实时跟踪温漂）", "Residual drift feedback (tracks thermal drift)"),
        color=RED,
        edge=RED,
    )

    # Inner Loop: TI-DANSE+ & F-DASF
    _group_box(
        ax,
        21.6,
        1.5,
        77.0,
        34.8,
        _t(
            lang,
            "内环 · 分布式融合环：TI-DANSE$^+$ 去自环树状广播 与 F-DASF 广义特征融合",
            "Inner Loop · Distributed Fusion: TI-DANSE$^+$ Tree Broadcast & F-DASF",
        ),
        BLUE,
        fill=TINT_BLUE,
    )

    _card(
        ax,
        23.4,
        18.2,
        21.6,
        12.0,
        _t(lang, "本地 $M_k\\!\\to\\!Q$ 压缩", "Local $M_k\\!\\to\\!Q$ Comp."),
        _t(
            lang,
            "压缩信号 $\\mathbf{z}_k=\\mathbf{P}_k^H\\mathbf{y}_k$\n无线带宽降 $M_k/Q$ 倍",
            "$\\mathbf{z}_k=\\mathbf{P}_k^H\\mathbf{y}_k$\nCuts link rate by $M_k/Q$",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        48.4,
        18.2,
        24.8,
        12.0,
        _t(lang, "TI-DANSE$^+$ 去自环树广播", "TI-DANSE$^+$ Tree Broadcast"),
        _t(
            lang,
            "树状汇流并减去子节点自回波\n全网等价集中式 MWF（无损）",
            "Tree fusion minus self-echo\nLossless centralized MWF",
        ),
        GREEN,
        fill=AXES_BG,
    )

    _card(
        ax,
        23.4,
        3.2,
        49.8,
        12.8,
        _t(lang, "F-DASF 统一广义特征值分布式框架", "F-DASF Unified Distributed GEVD Framework"),
        _t(
            lang,
            "任意树/图拓扑局部子空间压缩 $\\to$ 融合节点解 GEVD / LCMV / MWF $\\to$ 迭代回传更新权重",
            "Tree/graph local subspace compression $\\to$ fusion GEVD / LCMV / MWF $\\to$ iterative weight update",
        ),
        PURPLE,
        fill=AXES_BG,
    )

    _card(
        ax,
        76.6,
        5.0,
        20.4,
        24.0,
        _t(lang, "各节点本地无损输出", "Lossless Local Output"),
        _t(
            lang,
            "增强复谱 $\\hat{s}_k[k,\\ell]$\n\n"
            "• 零集中算力瓶颈\n"
            "• 兼顾隐私与低功耗\n"
            "• 等价全局大孔径",
            "Enhanced $\\hat{s}_k[k,\\ell]$\n\n"
            "• No central bottleneck\n"
            "• Low power & private\n"
            "• Full-aperture gain",
        ),
        GREEN,
        fill=AXES_BG,
    )

    _poly_arrow(ax, [(18.8, 44.0), (20.2, 44.0), (20.2, 51.8), (23.4, 51.8)], color=AMBER)
    _poly_arrow(ax, [(89.8, 45.2), (89.8, 37.2), (20.0, 37.2), (20.0, 24.2), (23.4, 24.2)], color=BLUE)
    _poly_arrow(ax, [(20.0, 24.2), (20.0, 9.6), (23.4, 9.6)], color=PURPLE)
    _arrow(ax, (45.0, 24.2), (48.4, 24.2), color=BLUE)
    _arrow(ax, (73.2, 24.2), (76.6, 24.2), color=GREEN)
    _arrow(ax, (73.2, 9.6), (76.6, 9.6), color=PURPLE)
    return fig


# ---------------------------------------------------------------------------
# Figure 257 (Ch13): Ad-hoc Heterogeneous Multi-Phone Meeting 5-Stage Pipeline
# ---------------------------------------------------------------------------
def build_fig257(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "Ad-hoc 异构多手机会议前端五级流水线与容错降级机制",
        "Ad-Hoc Heterogeneous Multi-Phone Meeting Front-End: 5-Stage Pipeline",
    )
    fig, ax = _make_canvas(title, height_in=5.9, y_max=66.0)

    # Row 1: Stage 01 -> Stage 02 -> Stage 03
    _card(
        ax,
        1.8,
        40.5,
        28.8,
        22.0,
        _t(lang, "多机异构原录", "Multi-Device Capture"),
        _t(
            lang,
            "桌面散落手机 / 平板 / 笔记本\n"
            "异构麦数、不同 AGC 与频响\n"
            "无统一物理时钟线",
            "Tabletop phones / laptops\n"
            "Mixed mic counts & AGC\n"
            "Independent free clocks",
        ),
        CHARCOAL,
        badge="01",
    )
    _card(
        ax,
        35.6,
        40.5,
        28.8,
        22.0,
        _t(lang, "粗 STO + DWACD 对齐", "Coarse STO + DWACD"),
        _t(
            lang,
            "GCC-PHAT 粗时延对齐\n"
            "Online DWACD 盲估 SRO\n"
            "闭环重采样消跨机频偏",
            "GCC-PHAT coarse STO\n"
            "Online DWACD blind SRO\n"
            "Resample to restore coh.",
        ),
        AMBER,
        badge="02",
    )
    _card(
        ax,
        69.4,
        40.5,
        28.8,
        22.0,
        _t(lang, "主动节点剪枝", "Active Node Pruning"),
        _t(
            lang,
            "联合评估效用（SNR 增益）、\n"
            "无线带宽预算与实时丢包率\n"
            "剔除远端/高噪冗余设备",
            "Scores SNR utility, link\n"
            "bandwidth & packet loss\n"
            "Drops distant/noisy nodes",
        ),
        PURPLE,
        badge="03",
    )

    _arrow(ax, (30.6, 51.5), (35.6, 51.5), color=CHARCOAL)
    _arrow(ax, (64.4, 51.5), (69.4, 51.5), color=AMBER)

    # Serpentine routing
    _poly_arrow(
        ax,
        [(83.8, 40.5), (83.8, 36.2), (16.2, 36.2), (16.2, 32.5)],
        color=PURPLE,
        lw=1.65,
    )
    _edge_label(
        ax,
        50.0,
        36.2,
        _t(
            lang,
            "精选同步低丢包节点子集 $S_{\\mathrm{act}} \\subseteq \\{1,\\dots,K\\}$",
            "Pruned synced subset $S_{\\mathrm{act}} \\subseteq \\{1,\\dots,K\\}$",
        ),
        color=PURPLE,
        edge=PURPLE,
    )

    # Row 2: Stage 04 -> Stage 05 -> ASR
    _card(
        ax,
        1.8,
        12.0,
        29.6,
        20.5,
        _t(lang, "跨设备日志检测", "Cross-Device Diarization"),
        _t(
            lang,
            "多机 TS-VAD / DiariZen 协同\n"
            "精确切分重叠说话人时段\n"
            "输出目标/干扰帧级掩码",
            "Multi-device TS-VAD / DiariZen\n"
            "Resolves overlapped speech\n"
            "Target/noise frame masks",
        ),
        BLUE,
        badge="04",
    )
    _card(
        ax,
        36.0,
        12.0,
        31.2,
        20.5,
        _t(lang, "分布式 WPE + 盲 DANSE", "Dist. WPE + DANSE / Neural"),
        _t(
            lang,
            "跨设备多通道去混响（WPE）\n"
            "盲 DANSE 或神经多机分离\n"
            "利用就近手机天然高 SNR",
            "Cross-device WPE dereverb\n"
            "Blind DANSE or neural sep.\n"
            "Exploits nearest-phone SNR",
        ),
        GREEN,
        badge="05",
    )
    _card(
        ax,
        71.8,
        12.0,
        26.4,
        20.5,
        _t(lang, "会议 ASR 转写输出", "Meeting ASR Output"),
        _t(
            lang,
            "低 cpWER 多人转写文本\n"
            "带说话人身份与时间戳\n"
            "适配 LibriWASN / NOTSOFAR",
            "Low-cpWER transcripts\n"
            "Speaker IDs & timestamps\n"
            "LibriWASN / NOTSOFAR ready",
        ),
        GREEN,
        fill=AXES_BG,
    )

    _arrow(ax, (31.4, 22.2), (36.0, 22.2), color=BLUE)
    _arrow(ax, (67.2, 22.2), (71.8, 22.2), color=GREEN)

    # Bottom fault-tolerance banner (generous height for clean 2-line wrap)
    _banner(
        ax,
        1.8,
        1.6,
        96.4,
        8.2,
        _t(
            lang,
            "丢包与离线容错护栏：单机 Wi-Fi 突发高丢包或断连时，第 03 级立即摘除故障节点并无缝回退至剩余本地通道，保证实时会议流零中断。",
            "Fault-tolerance guardrail: On Wi-Fi burst loss or dropout, Stage 03 drops the failing device and falls back seamlessly to surviving local mics without interrupting meeting ASR.",
        ),
        RED,
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 258 (Ch14): 3D Spatial Audio Codec & Binaural Rendering Loop
# ---------------------------------------------------------------------------
def build_fig258(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "三维空间音频编解码与双耳渲染闭环（FOA/HOA $\\to$ IVAS MASA $\\to$ BSM-iMagLS）",
        "3D Spatial Audio Codec & Binaural Loop (FOA/HOA $\\to$ IVAS MASA $\\to$ BSM-iMagLS)",
    )
    fig, ax = _make_canvas(title, height_in=5.8, y_max=64.0)

    # Stage 1
    _group_box(
        ax,
        1.4,
        12.5,
        28.6,
        50.0,
        _t(lang, "01 · 球谐采集与头追逆旋转", "01 · SH Capture & Rotation"),
        BLUE,
        fill=TINT_BLUE,
    )
    _card(
        ax,
        3.0,
        38.5,
        25.4,
        16.5,
        _t(lang, "刚性球阵 FOA / HOA 编码", "Spherical FOA / HOA"),
        _t(
            lang,
            "径向均衡克服球面散射\n输出球谐系数 $a_{nm}[k,\\ell]$",
            "Radial EQ for rigid sphere\nSH coeffs $a_{nm}[k,\\ell]$",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        3.0,
        15.0,
        25.4,
        18.2,
        _t(lang, "Wigner-D 实时声场旋转", "Wigner-D Head Rotation"),
        _t(
            lang,
            "IMU 姿态角 $(\\alpha,\\beta,\\gamma)$\n"
            "球谐域逆旋转 $\\mathbf{R}(\\Omega)$\n"
            "总头追延迟 $< 20\\,\\mathrm{ms}$",
            "IMU pose $(\\alpha,\\beta,\\gamma)$\n"
            "Inverse SH rot. $\\mathbf{R}(\\Omega)$\n"
            "Head-track lag $< 20\\,\\mathrm{ms}$",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _arrow(ax, (15.7, 38.5), (15.7, 33.2), color=BLUE)

    # Stage 2
    _group_box(
        ax,
        33.4,
        12.5,
        33.2,
        50.0,
        _t(lang, "02 · DirAC / 3GPP IVAS MASA 编码", "02 · DirAC / 3GPP IVAS MASA"),
        PURPLE,
        fill=TINT_PURPLE,
    )
    _card(
        ax,
        35.0,
        40.2,
        30.0,
        14.8,
        _t(lang, "时频空间参数分析", "TF Spatial Analysis"),
        _t(
            lang,
            "有功声强 $\\to$ 方向 $\\hat{\\mathbf{u}}[k,\\ell]$\n"
            "扩散度 $\\Psi[k,\\ell] \\in [0,1]$ 与能量比",
            "Active intensity $\\to$ DOA $\\hat{\\mathbf{u}}[k,\\ell]$\n"
            "Diffuseness $\\Psi[k,\\ell]$ & energy ratio",
        ),
        PURPLE,
        fill=AXES_BG,
    )
    _card(
        ax,
        35.0,
        22.8,
        30.0,
        13.6,
        _t(lang, "双流比特流封装", "Dual-Stream Bitstream"),
        _t(
            lang,
            "1–2 路传输波形（下混音）\n"
            "+ 量化方向 / 扩散度元数据",
            "1–2 transport audio channels\n"
            "+ quantized spatial metadata",
        ),
        PURPLE,
        fill=AXES_BG,
    )
    _banner(
        ax,
        35.0,
        14.5,
        30.0,
        6.2,
        _t(
            lang,
            "3GPP IVAS MASA：13.2–512 kbps",
            "3GPP IVAS MASA: 13.2–512 kbps",
        ),
        PURPLE,
        fill=AXES_BG,
        ls="-",
        fontweight="bold",
    )
    _arrow(ax, (50.0, 40.2), (50.0, 36.4), color=PURPLE)

    # Stage 3
    _group_box(
        ax,
        70.0,
        12.5,
        28.6,
        50.0,
        _t(lang, "03 · BSM-iMagLS 双耳渲染", "03 · BSM-iMagLS Binaural"),
        GREEN,
        fill=TINT_GREEN,
    )
    _card(
        ax,
        71.6,
        40.2,
        25.4,
        14.8,
        _t(lang, "低频精确复数匹配", "Low-Freq Complex LS"),
        _t(
            lang,
            "$f < f_c \\approx 1.5\\,\\mathrm{kHz}$\n"
            "严格匹配 HRTF 相位保 ITD",
            "$f < f_c \\approx 1.5\\,\\mathrm{kHz}$\n"
            "Matches HRTF phase (ITD)",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _card(
        ax,
        71.6,
        22.8,
        25.4,
        14.4,
        _t(lang, "高频 iMagLS 幅度优化", "High-Freq iMagLS"),
        _t(
            lang,
            "$f \\geq f_c$ 放宽相位约束\n"
            "保 ILD 与耳廓谱峰免染色",
            "$f \\geq f_c$ relaxes phase\n"
            "Preserves ILD & pinna cues",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _banner(
        ax,
        71.6,
        14.5,
        25.4,
        6.2,
        _t(lang, "自然外化双耳耳机输出", "Externalized Binaural Out"),
        GREEN,
        fill=AXES_BG,
        ls="-",
        fontweight="bold",
    )

    _poly_arrow(ax, [(28.4, 24.1), (31.7, 24.1), (31.7, 47.6), (35.0, 47.6)], color=BLUE)
    _arrow(ax, (65.0, 29.6), (71.6, 29.6), color=PURPLE)
    _poly_arrow(ax, [(68.2, 29.6), (68.2, 47.6), (71.6, 47.6)], color=PURPLE)
    _arrow(ax, (84.3, 22.8), (84.3, 20.7), color=GREEN)

    _poly_arrow(
        ax,
        [(84.3, 12.5), (84.3, 5.0), (15.7, 5.0), (15.7, 15.0)],
        color=AMBER,
        ls="--",
        lw=1.6,
    )
    _edge_label(
        ax,
        50.0,
        5.0,
        _t(
            lang,
            "IMU 6-DoF / 3-DoF 头部姿态闭环：同步驱动 Wigner-D 逆旋转与 BSM HRTF 查表更新",
            "IMU Head-Tracking Loop: Drives Wigner-D SH inverse rotation & BSM HRTF update",
        ),
        color=AMBER,
        edge=AMBER,
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 259 (Ch14): Wearable Headset 3 Acoustic Loops Hardware Integration
# ---------------------------------------------------------------------------
def build_fig259(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "可穿戴耳机三大声学回路硬件集成框图（混合 ANC + OEC + < 0.5 ms 通透）",
        "Wearable Headset 3-Loop Hardware Integration (Hybrid ANC + OEC + < 0.5 ms Hear-Through)",
    )
    fig, ax = _make_canvas(title, height_in=5.9, y_max=66.0)

    # Left: Sensors
    _card(
        ax,
        1.5,
        40.5,
        19.6,
        19.0,
        _t(lang, "前馈外麦（FF Mic）", "Feedforward Mic"),
        _t(
            lang,
            "位于耳塞外侧\n拾取环境噪声 $d(n)$\n与外部目标人声",
            "Outside earbud shell\nCaptures noise $d(n)$\n& ambient voices",
        ),
        BLUE,
    )
    _card(
        ax,
        1.5,
        13.0,
        19.6,
        19.5,
        _t(lang, "内麦 / 骨导传感器", "Error Mic / Bone"),
        _t(
            lang,
            "位于密闭耳道内\n拾取残余声压 $e(n)$\n与低频自声堵耳声",
            "Inside sealed canal\nCaptures error $e(n)$\n& own-voice occlusion",
        ),
        PURPLE,
    )

    # Center: Dedicated high-speed DSP
    _group_box(
        ax,
        24.6,
        9.5,
        47.0,
        54.5,
        _t(
            lang,
            "高速低延迟声学协处理器（96–768 kHz 硬件通路）",
            "Low-Latency Audio DSP (96–768 kHz Dedicated)",
        ),
        CHARCOAL,
        fill=TINT_NEUTRAL,
    )

    _card(
        ax,
        26.6,
        43.8,
        43.0,
        13.2,
        _t(lang, "回路 1 · 混合 ANC（FF + FB FxLMS）", "Loop 1 · Hybrid ANC (FF + FB FxLMS)"),
        _t(
            lang,
            "前馈 $W_{\\mathrm{ff}}(z)$ + 反馈 $W_{\\mathrm{fb}}(z)$ 联合抵消\n"
            "次级路径估计 $\\hat{S}(z)$ 保障 FxLMS 稳定收敛",
            "Combined FF $W_{\\mathrm{ff}}(z)$ & FB $W_{\\mathrm{fb}}(z)$\n"
            "Secondary path $\\hat{S}(z)$ stabilizes FxLMS",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        26.6,
        27.8,
        43.0,
        13.2,
        _t(lang, "回路 2 · 主动堵耳抵消（OEC）", "Loop 2 · Active Occlusion Cancel (OEC)"),
        _t(
            lang,
            "内麦检出 $< 500\\,\\mathrm{Hz}$ 骨导自声共振峰\n"
            "反相补偿消除入耳说话“闷罐感”",
            "Detects $< 500\\,\\mathrm{Hz}$ bone-conducted boom\n"
            "Anti-phase cancels plugged-ear voice effect",
        ),
        PURPLE,
        fill=AXES_BG,
    )
    _card(
        ax,
        26.6,
        11.8,
        43.0,
        13.2,
        _t(lang, "回路 3 · 超低延迟通透（< 0.5 ms）", "Loop 3 · Hear-Through (< 0.5 ms)"),
        _t(
            lang,
            "外麦 $\\to$ 个人耳道补偿均衡 $H_{\\mathrm{ht}}(z)$\n"
            "端到端 $< 0.5\\,\\mathrm{ms}$，免直达漏声梳状滤波",
            "FF mic $\\to$ ear-canal EQ $H_{\\mathrm{ht}}(z)$\n"
            "$< 0.5\\,\\mathrm{ms}$ lag avoids comb filtering",
        ),
        GREEN,
        fill=AXES_BG,
    )

    # Right: Sum & Ear canal
    _card(
        ax,
        76.0,
        37.8,
        22.5,
        21.0,
        _t(lang, "求和 $\\Sigma$ 与受话器", "Sum $\\Sigma$ & Receiver"),
        _t(
            lang,
            "叠加 ANC / OEC / 通透\n"
            "+ 蓝牙音乐 $m(n)$\n"
            "（内麦扣 $\\hat{S}(z)m(n)$）\n"
            "$\\to$ DAC + 扬声器 $S(z)$",
            "Sums ANC + OEC + HT\n"
            "+ BT audio $m(n)$\n"
            "(removes $\\hat{S}(z)m(n)$)\n"
            "$\\to$ DAC + speaker $S(z)$",
        ),
        AMBER,
        fill=AXES_BG,
    )
    _card(
        ax,
        76.0,
        12.5,
        22.5,
        20.0,
        _t(lang, "耳道声学腔与鼓膜", "Ear Canal & Eardrum"),
        _t(
            lang,
            "声波物理叠加：\n"
            "外噪漏入 $P(z)d(n)$\n"
            "+ 骨导自声 $b(n)$\n"
            "+ 扬声器反相声波",
            "Acoustic superposition:\n"
            "Leaked noise $P(z)d(n)$\n"
            "+ bone voice $b(n)$\n"
            "+ anti-phase speaker wave",
        ),
        RED,
        fill=AXES_BG,
    )
    _arrow(ax, (87.2, 37.8), (87.2, 32.5), color=AMBER)

    # Wiring
    ax.plot([21.1, 22.8], [50.0, 50.0], color=BLUE, lw=1.6, zorder=5)
    ax.plot([22.8, 22.8], [18.4, 50.0], color=BLUE, lw=1.5, zorder=5)
    _arrow(ax, (22.8, 50.0), (26.6, 50.0), color=BLUE)
    _arrow(ax, (22.8, 18.4), (26.6, 18.4), color=GREEN)

    ax.plot([21.1, 23.8], [22.8, 22.8], color=PURPLE, lw=1.6, zorder=5)
    ax.plot([23.8, 23.8], [22.8, 46.8], color=PURPLE, lw=1.5, ls="--", zorder=5)
    _arrow(ax, (23.8, 34.4), (26.6, 34.4), color=PURPLE)
    _arrow(ax, (23.8, 46.8), (26.6, 46.8), color=PURPLE, ls="--")

    ax.plot([69.6, 73.6], [50.4, 50.4], color=BLUE, lw=1.6, zorder=5)
    ax.plot([69.6, 73.6], [34.4, 34.4], color=PURPLE, lw=1.6, zorder=5)
    ax.plot([69.6, 73.6], [18.4, 18.4], color=GREEN, lw=1.6, zorder=5)
    ax.plot([73.6, 73.6], [18.4, 50.4], color=CHARCOAL, lw=1.6, zorder=5)
    _arrow(ax, (73.6, 48.0), (76.0, 48.0), color=AMBER)

    _poly_arrow(
        ax,
        [(87.2, 12.5), (87.2, 3.8), (11.3, 3.8), (11.3, 13.0)],
        color=RED,
        ls="--",
        lw=1.55,
    )
    _edge_label(
        ax,
        49.2,
        3.8,
        _t(
            lang,
            "耳道残余声压物理反馈 $e(n)$（实时驱动 FB-ANC、FxLMS 步进与 OEC 自适应更新）",
            "In-canal residual feedback $e(n)$ (drives FB-ANC, FxLMS updates & OEC adaptation)",
        ),
        color=RED,
        edge=RED,
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 260 (Ch15): Four-Modality Conditional Target Speaker Extraction (TSE)
# ---------------------------------------------------------------------------
def build_fig260(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "四模态条件目标提取（TSE）统一架构与双态静音感知损失闭环",
        "Unified Four-Modality Target Extraction (TSE) & Dual-State Silence-Aware Loss",
    )
    fig, ax = _make_canvas(title, height_in=6.1, y_max=68.0)

    # Top mixture input
    _card(
        ax,
        1.6,
        54.5,
        31.8,
        11.8,
        _t(lang, "多人/含噪混合音频输入", "Multi-Talker Mixture Input"),
        _t(
            lang,
            "混合音频 $y(t)$ $\\to$ 声学编码器 $\\mathbf{H} \\in \\mathbb{R}^{C\\times T\\times F}$",
            "Mixture $y(t)$ $\\to$ encoder features $\\mathbf{H} \\in \\mathbb{R}^{C\\times T\\times F}$",
        ),
        BLUE,
    )

    # Left 4-modality cue encoders (generous 2-line cards, zero overflow)
    _group_box(
        ax,
        1.6,
        11.5,
        31.8,
        41.0,
        _t(lang, "四模态条件线索编码器", "4-Modality Cue Encoders"),
        PURPLE,
        fill=TINT_PURPLE,
    )
    cues = [
        (
            39.0,
            BLUE,
            _t(lang, "声纹注册（ECAPA / ReDimNet）", "Voiceprint (ECAPA / ReDimNet)"),
            _t(lang, "单位球说话人嵌入 $\\mathbf{e}_{\\mathrm{spk}}$", "Unit-sphere emb. $\\mathbf{e}_{\\mathrm{spk}}$"),
        ),
        (
            30.2,
            GREEN,
            _t(lang, "空间距离气泡（Near-Field）", "Distance Bubble (Near-Field)"),
            _t(lang, "半径与方位 $(r_{\\max},\\theta)$", "Radius & azimuth $(r_{\\max},\\theta)$"),
        ),
        (
            21.4,
            AMBER,
            _t(lang, "视觉唇动 ROI（AV-TSE）", "Visual Lip ROI (AV-TSE)"),
            _t(lang, "逐帧唇动时序特征 $\\mathbf{V}_{\\mathrm{lip}}$", "Frame lip features $\\mathbf{V}_{\\mathrm{lip}}$"),
        ),
        (
            12.6,
            PURPLE,
            _t(lang, "文本语义提示（CLAP / Text）", "Text Prompt (CLAP / Text)"),
            _t(lang, "开放语义嵌入 $\\mathbf{e}_{\\mathrm{txt}}$", "Open-vocab emb. $\\mathbf{e}_{\\mathrm{txt}}$"),
        ),
    ]
    for cy, col, ct, cb in cues:
        _card(
            ax,
            3.0,
            cy,
            29.0,
            7.8,
            ct,
            cb,
            col,
            fill=AXES_BG,
            gap_px=4.0,
        )

    # Center modulation hub
    _card(
        ax,
        37.6,
        25.0,
        24.6,
        32.0,
        _t(lang, "条件调制注入枢纽", "Conditioning Hub"),
        _t(
            lang,
            "将条件线索 $\\mathbf{c}$ 注入 $\\mathbf{H}$：\n\n"
            "• 拼接（Concat）\n"
            "• 仿射调制（FiLM）：\n"
            "$\\gamma(\\mathbf{c})\\odot\\mathbf{H}+\\beta(\\mathbf{c})$\n"
            "• 跨模态交叉注意力\n"
            "（Cross-Attn）",
            "Injects cue $\\mathbf{c}$ into $\\mathbf{H}$:\n\n"
            "• Concatenation\n"
            "• FiLM affine mod.:\n"
            "$\\gamma(\\mathbf{c})\\odot\\mathbf{H}+\\beta(\\mathbf{c})$\n"
            "• Cross-modal attention\n"
            "(Cross-Attn)",
        ),
        PURPLE,
        fill=AXES_BG,
    )

    # Right dual extraction backbones
    _card(
        ax,
        66.4,
        45.0,
        32.0,
        15.8,
        _t(lang, "判别式提取分支（低延迟流式）", "Discriminative Mask / Mapping"),
        _t(
            lang,
            "复数掩码 / TF-GridNet 谱映射\n"
            "算力可控、严格因果低延迟部署",
            "Complex mask / TF-GridNet\n"
            "Low latency & causal deployment",
        ),
        BLUE,
    )
    _card(
        ax,
        66.4,
        25.0,
        32.0,
        16.2,
        _t(lang, "生成式分支（FlowTSE / 流匹配）", "Generative FlowTSE / Flow Matching"),
        _t(
            lang,
            "条件速度场重构纯净目标分布\n"
            "抗极低 SNR 与强重叠音质失真",
            "Conditional flow restores speech\n"
            "Robust at extreme low SNR & overlap",
        ),
        GREEN,
    )
    _banner(
        ax,
        66.4,
        13.2,
        32.0,
        8.6,
        _t(
            lang,
            "目标语音输出 $\\hat{s}_{\\mathrm{tgt}}(t)$\n（目标静音段精确抑噪零漏出）",
            "Target Speech $\\hat{s}_{\\mathrm{tgt}}(t)$\n(Clean suppression during silence)",
        ),
        GREEN,
        fill=TINT_GREEN,
        ls="-",
        fontweight="bold",
    )

    # Connections
    _poly_arrow(ax, [(33.4, 60.4), (49.9, 60.4), (49.9, 57.0)], color=BLUE)
    _arrow(ax, (33.4, 34.0), (37.6, 34.0), color=PURPLE)
    ax.plot([62.2, 64.3], [41.5, 41.5], color=PURPLE, lw=1.6, zorder=5)
    ax.plot([64.3, 64.3], [33.1, 52.9], color=PURPLE, lw=1.6, zorder=5)
    _arrow(ax, (64.3, 52.9), (66.4, 52.9), color=BLUE)
    _arrow(ax, (64.3, 33.1), (66.4, 33.1), color=GREEN)
    _arrow(ax, (82.4, 25.0), (82.4, 21.8), color=GREEN)
    _poly_arrow(ax, [(98.4, 52.9), (99.3, 52.9), (99.3, 17.5), (98.4, 17.5)], color=BLUE, lw=1.4)

    # Bottom dual-state silence-aware loss banner
    _banner(
        ax,
        1.6,
        1.5,
        96.8,
        8.2,
        _t(
            lang,
            "双态静音感知训练损失：目标活跃段优化 SI-SDR / 复数谱保真；目标缺席/静音段切入能量抑制与防梯度爆炸上界，破解“静音塌缩 vs 漏出干扰”权衡。",
            "Dual-State Silence-Aware Loss: Active frames optimize SI-SDR/spectral fidelity; absent/silent frames apply bounded energy suppression to prevent silence collapse & leakage.",
        ),
        RED,
    )
    _arrow(ax, (49.9, 9.7), (49.9, 25.0), color=RED, ls="--", lw=1.45)
    return fig


# ---------------------------------------------------------------------------
# Figure 261 (Ch15): Multi-Channel Diarization & SE-DiCoW Meeting Loop
# ---------------------------------------------------------------------------
def build_fig261(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "现代多通道说话人日志与目标条件化会议转写闭环（STNO $\\to$ FDDT $\\to$ SE-DiCoW）",
        "Multi-Channel Diarization & Target-Conditioned ASR (STNO $\\to$ FDDT $\\to$ SE-DiCoW)",
    )
    fig, ax = _make_canvas(title, height_in=5.9, y_max=66.0)

    # Col 1: Diarization engines
    _group_box(
        ax,
        1.4,
        12.2,
        29.2,
        51.6,
        _t(lang, "01 · 多通道日志引擎（三代）", "01 · Diarization Engines"),
        BLUE,
        fill=TINT_BLUE,
    )
    _card(
        ax,
        3.0,
        44.5,
        26.0,
        12.2,
        _t(lang, "pyannote 4 Powerset", "pyannote 4 Powerset"),
        _t(lang, "局部幂集多标签 + 聚类归并", "Local powerset + clustering"),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        3.0,
        29.4,
        26.0,
        12.2,
        _t(lang, "DiariZen-s80", "DiariZen-s80"),
        _t(lang, "WavLM + Conformer\n强重叠语音感知", "WavLM + Conformer\nstrong overlap sensing"),
        PURPLE,
        fill=AXES_BG,
    )
    _card(
        ax,
        3.0,
        14.3,
        26.0,
        12.2,
        _t(lang, "Streaming Sortformer v2", "Streaming Sortformer v2"),
        _t(lang, "端到端流式到达顺序日志", "End-to-end streaming arrival"),
        GREEN,
        fill=AXES_BG,
    )

    # Col 2: STNO 4-state temporal probability mask
    _card(
        ax,
        34.0,
        23.5,
        22.8,
        37.5,
        _t(lang, "02 · STNO 四态概率", "02 · STNO 4-State Mask"),
        _t(
            lang,
            "逐帧输出每位目标 $s$ 的\n"
            "四态概率分布：\n\n"
            "• S：Silence 静音\n"
            "• T：Target 仅目标\n"
            "• N：Non-target 他人\n"
            "• O：Overlap 重叠\n\n"
            "兼顾单人与强重叠帧",
            "Per-speaker $s$ frame\n"
            "4-state probabilities:\n\n"
            "• S: Silence\n"
            "• T: Target only\n"
            "• N: Non-target only\n"
            "• O: Overlapped\n\n"
            "Handles single & overlap",
        ),
        AMBER,
        fill=AXES_BG,
    )

    _banner(
        ax,
        34.0,
        12.4,
        22.8,
        8.2,
        _t(lang, "可选空谱联动：\n多通道 GSS 波束", "Optional spatial link:\nMulti-channel GSS"),
        BLUE,
        fill=TINT_BLUE,
    )

    # Col 3: FDDT + Whisper / SE-DiCoW
    _group_box(
        ax,
        60.2,
        12.2,
        38.4,
        51.6,
        _t(lang, "03 · FDDT 帧级调制与会议转写", "03 · FDDT Conditioning & ASR"),
        PURPLE,
        fill=TINT_PURPLE,
    )
    _card(
        ax,
        61.8,
        42.0,
        35.2,
        14.8,
        _t(lang, "FDDT 帧级日志条件变换", "FDDT Frame Conditioning"),
        _t(
            lang,
            "以 $(p_S,p_T,p_N,p_O)$ 对声学特征\n"
            "施加状态专属仿射调制，显式分流重叠",
            "State-specific affine transform via\n"
            "$(p_S,p_T,p_N,p_O)$ separates overlap",
        ),
        PURPLE,
        fill=AXES_BG,
    )
    _card(
        ax,
        61.8,
        24.6,
        35.2,
        14.4,
        _t(lang, "Whisper / SE-DiCoW 解码", "Whisper / SE-DiCoW Decoder"),
        _t(
            lang,
            "直驱大模型骨干输出目标人转写\n"
            "SE-DiCoW 叠加自注册声纹抗串词",
            "Drives backbone for target transcript\n"
            "SE-DiCoW adds self-enrollment vs crosstalk",
        ),
        GREEN,
        fill=AXES_BG,
    )
    _banner(
        ax,
        61.8,
        13.8,
        35.2,
        8.2,
        _t(
            lang,
            "收益：破解强重叠漏识与串词\n大幅降低会议 cpWER",
            "Outcome: Resolves overlap drops\n& slashes meeting cpWER",
        ),
        GREEN,
        fill=AXES_BG,
        ls="-",
        fontweight="bold",
    )

    _arrow(ax, (30.6, 39.0), (34.0, 39.0), color=BLUE)
    _arrow(ax, (56.8, 49.4), (61.8, 49.4), color=AMBER)
    _arrow(ax, (79.4, 42.0), (79.4, 39.0), color=PURPLE)
    _arrow(ax, (79.4, 24.6), (79.4, 22.0), color=GREEN)
    _arrow(ax, (45.4, 23.5), (45.4, 20.6), color=BLUE, ls="--")

    _banner(
        ax,
        1.4,
        1.6,
        97.2,
        8.4,
        _t(
            lang,
            "范式跃迁：相较传统硬切段级联（误差累积）与纯序列化 SOT（强重叠易串词），STNO + FDDT 将细粒度四态日志直接注入 ASR 编码器，稳健解锁多人重叠会议。",
            "Paradigm shift: Unlike hard-segmented cascades or pure SOT, STNO + FDDT injects frame-level 4-state masks into ASR encoders to robustly decode overlapped meetings.",
        ),
        CHARCOAL,
    )
    return fig


# ---------------------------------------------------------------------------
# Figure 262 (Ch17): Industrial Dynamic Multichannel RIR Simulation Pipeline
# ---------------------------------------------------------------------------
def build_fig262(lang: str = "zh") -> matplotlib.figure.Figure:
    title = _t(
        lang,
        "工业级动态在线多通道 RIR 混音训练基建流水线与 Sim-to-Real 闭环",
        "Industrial Dynamic Online Multichannel RIR Simulation & Sim-to-Real Pipeline",
    )
    fig, ax = _make_canvas(title, height_in=6.0, y_max=66.0)

    # Col 1: Strictly disjoint 3 pools
    _group_box(
        ax,
        1.4,
        12.0,
        24.2,
        52.0,
        _t(lang, "01 · 互斥三源池", "01 · Disjoint Pools"),
        BLUE,
        fill=TINT_BLUE,
    )
    _card(
        ax,
        2.8,
        44.5,
        21.4,
        12.6,
        _t(lang, "干声语料池", "Clean Speech Pool"),
        _t(lang, "说话人级 Train/Val/Test\n严禁跨集泄露", "Speaker-disjoint splits\nZero train/test leak"),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        2.8,
        29.2,
        21.4,
        12.6,
        _t(lang, "RIR 声学池", "Real + ISM RIR Pool"),
        _t(lang, "实测多阵 RIR + 物理 ISM\n随机几何与 $T_{60}$", "Measured + ISM RIRs\nRandom geom. & $T_{60}$"),
        GREEN,
        fill=AXES_BG,
    )
    _card(
        ax,
        2.8,
        13.9,
        21.4,
        12.6,
        _t(lang, "真实噪声池", "Noise Pool"),
        _t(lang, "弥散背景噪 + 定向点源\n覆盖多场景 SNR", "Diffuse + directional\nBroad SNR coverage"),
        CHARCOAL,
        fill=AXES_BG,
    )

    # Col 2: Dynamic mixing & Hardware non-idealities
    _group_box(
        ax,
        28.4,
        12.0,
        31.8,
        52.0,
        _t(lang, "02 · 在线混音与硬件非理想注入", "02 · Online Mix & HW Defects"),
        AMBER,
        fill=TINT_AMBER,
    )
    _card(
        ax,
        30.0,
        43.2,
        28.6,
        14.0,
        _t(lang, "动态在线多通道卷积", "Dynamic Multich. Conv"),
        _t(
            lang,
            "每 epoch 即时随机采样声源位姿、\n"
            "重叠率与 SNR，零磁盘膨胀",
            "On-the-fly pose, overlap & SNR\n"
            "sampling; zero disk bloat",
        ),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        30.0,
        13.9,
        28.6,
        26.0,
        _t(lang, "硬件非理想注入（4 件套）", "Hardware Non-Idealities (4x)"),
        _t(
            lang,
            "① 通道幅相失配（增益/相位）\n"
            "② ADC 饱和削波（非线性）\n"
            "③ 跨设备 SRO 漂移（ppm）\n"
            "④ 随机坏麦置零与突发丢包\n"
            "$\\to$ 逼近真实产线与劣化硬件",
            "1. Mic gain/phase mismatch\n"
            "2. ADC clipping nonlinearity\n"
            "3. Cross-device SRO drift\n"
            "4. Random dead mic & drop\n"
            "$\\to$ Matches field hardware",
        ),
        RED,
        fill=AXES_BG,
    )
    _arrow(ax, (44.3, 43.2), (44.3, 39.9), color=AMBER)

    # Col 3: Dual-reference targets
    _group_box(
        ax,
        63.0,
        12.0,
        17.6,
        52.0,
        _t(lang, "03 · 双口径标签", "03 · Dual Targets"),
        PURPLE,
        fill=TINT_PURPLE,
    )
    _card(
        ax,
        64.4,
        39.0,
        14.8,
        17.8,
        _t(lang, "消声干声\n$s_{\\mathrm{dry}}$", "Dry Speech\n$s_{\\mathrm{dry}}$"),
        _t(lang, "强去混响口径\n直达声基准", "Full dereverb\nDirect ref."),
        PURPLE,
        fill=AXES_BG,
    )
    _card(
        ax,
        64.4,
        14.5,
        14.8,
        19.0,
        _t(lang, "早反射参考\n$s_{\\mathrm{early50}}$", "Early Ref\n$s_{\\mathrm{early50}}$"),
        _t(lang, "0–50 ms 窗口\n保自然度/WPE", "0–50 ms early\nNatural / WPE"),
        PURPLE,
        fill=AXES_BG,
    )

    # Col 4: Pretrain + Real Fine-tune
    _group_box(
        ax,
        83.2,
        12.0,
        15.4,
        52.0,
        _t(lang, "04 · 闭环微调", "04 · Sim2Real"),
        GREEN,
        fill=TINT_GREEN,
    )
    _card(
        ax,
        84.6,
        39.0,
        12.6,
        17.8,
        _t(lang, "仿真预训练", "Sim Pretrain"),
        _t(lang, "大样本泛化\n学空域先验", "Large scale\nSpatial prior"),
        BLUE,
        fill=AXES_BG,
    )
    _card(
        ax,
        84.6,
        14.5,
        12.6,
        19.0,
        _t(lang, "实录微调", "Real Finetune"),
        _t(lang, "RealMAN 等\n消域鸿沟", "RealMAN etc.\nCloses gap"),
        GREEN,
        fill=AXES_BG,
    )
    _arrow(ax, (90.9, 39.0), (90.9, 33.5), color=GREEN)

    # Cross-column arrows
    _arrow(ax, (25.6, 50.8), (30.0, 50.8), color=BLUE)
    _arrow(ax, (25.6, 35.5), (30.0, 47.5), color=GREEN)
    _arrow(ax, (25.6, 20.2), (30.0, 44.5), color=CHARCOAL)

    _arrow(ax, (60.2, 47.9), (64.4, 47.9), color=PURPLE)
    _arrow(ax, (60.2, 24.0), (64.4, 24.0), color=PURPLE)
    _arrow(ax, (80.6, 47.9), (84.6, 47.9), color=BLUE)
    _arrow(ax, (80.6, 24.0), (84.6, 24.0), color=GREEN)

    # Bottom guardrail banner
    _banner(
        ax,
        1.4,
        1.6,
        97.2,
        8.4,
        _t(
            lang,
            "评测避坑铁律：严禁混用 $s_{\\mathrm{dry}}$ 与 $s_{\\mathrm{early50}}$ 口径（保早去晚 WPE 在干声下 SI-SDR 常为负）；真机验收必测实录测试集以核验 Sim-to-Real 鸿沟。",
            "Eval guardrail: Never mix $s_{\\mathrm{dry}}$ and $s_{\\mathrm{early50}}$ targets (WPE scores negative SI-SDR vs dry); always verify Sim-to-Real gap on real-recorded test sets.",
        ),
        RED,
    )
    return fig


# ---------------------------------------------------------------------------
# Registry & metadata / verification helpers
# ---------------------------------------------------------------------------
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig254_imaging_deconv_and_rosi_flow.png": build_fig254,
    "fig255_ultrasonic_hilbert_ssb_flow.png": build_fig255,
    "fig256_dwacd_sro_and_tidanse_dasf_flow.png": build_fig256,
    "fig257_adhoc_multiphone_meeting_flow.png": build_fig257,
    "fig258_ivas_masa_dirac_bsm_flow.png": build_fig258,
    "fig259_hybrid_anc_oec_hearthrough_flow.png": build_fig259,
    "fig260_four_modality_tse_fusion_flow.png": build_fig260,
    "fig261_diarization_sedicow_meeting_flow.png": build_fig261,
    "fig262_dynamic_multich_sim_training_flow.png": build_fig262,
}

FIGURE_FILENAMES: tuple[str, ...] = tuple(FIGURE_BUILDERS.keys())


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_metadata(filename: str, lang: str) -> dict[str, str]:
    """Build deterministic PNG provenance metadata matching repository contract."""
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


def _check_english_purity(fig: matplotlib.figure.Figure) -> list[str]:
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


def _check_text_hygiene(fig: matplotlib.figure.Figure, lang: str) -> list[str]:
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(mtext.Text, include_self=True):
        if id(artist) in seen:
            continue
        seen.add(id(artist))
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if not txt or not txt.strip():
            continue
        plain = _MATH_SPAN_RE.sub(" ", txt)
        compact = " ".join(txt.split())
        bare = _BARE_SUB_SUP_RE.findall(plain)
        if bare:
            offenders.append(f"bare sub/sup {bare} in {compact!r}")
        if "->" in txt:
            offenders.append(f"raw ASCII arrow in {compact!r}")
        if lang == "zh":
            if "~" in plain:
                offenders.append(f"ASCII '~' in zh text {compact!r}")
            elif _ZH_MATH_SIM_RANGE_RE.search(txt):
                offenders.append(f"numeric '\\sim' range in zh text {compact!r}")
    return offenders


def _normalize_only_filters(only_filters: list[str] | None) -> list[str] | None:
    if not only_filters:
        return None
    tokens: list[str] = []
    for item in only_filters:
        for tok in str(item).split(","):
            tok = tok.strip()
            if tok:
                tokens.append(tok)
    return tokens or None


def _matches_filter(filename: str, tokens: list[str] | None) -> bool:
    if not tokens:
        return True
    stem = Path(filename).stem
    for tok in tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
        if not _FIG_NUM_TOKEN_RE.match(tok) and filename.startswith(tok):
            return True
    return False


def _parse_langs(raw: str) -> tuple[str, ...]:
    norm = raw.strip().lower()
    if norm == "both":
        return ("zh", "en")
    if norm in ("zh", "en"):
        return (norm,)
    raise ValueError(f"Unsupported --lang={raw!r}; expected zh, en, or both.")


def generate_figures(
    *,
    langs: tuple[str, ...],
    only_tokens: list[str] | None = None,
    strict: bool = True,
) -> int:
    """Render and validate requested bilingual flowcharts."""
    failures: list[str] = []
    count = 0
    total_bytes = 0

    for lang in langs:
        apply_book_style(lang=lang)
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)

        for filename, builder in FIGURE_BUILDERS.items():
            if not _matches_filter(filename, only_tokens):
                continue

            fig = builder(lang)
            fig.patch.set_facecolor(PAPER_BG)

            # Strict Gate A–E check with A4 font floor >= 7.5 pt
            gate_issues = check_figure_text_collisions(
                fig,
                strict_gates=True,
                min_a4_pt=7.5,
                min_font_pt=10.4,
            )
            cjk_hits = _check_english_purity(fig) if lang == "en" else []
            hygiene_hits = _check_text_hygiene(fig, lang)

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
                    pad_inches=0.08,
                    facecolor=PAPER_BG,
                    close=True,
                    strict_layout=False,
                )
            except FigureLayoutError as exc:
                plt.close(fig)
                failures.append(f"{out_dir.name}/{filename}: save error {exc}")
                continue

            os.chmod(dest, 0o644)
            fsize = dest.stat().st_size
            size_kib = fsize / 1024.0
            total_bytes += fsize
            count += 1

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
            width_in = px_w / float(DPI)

            tags: list[str] = []
            if gate_issues:
                tags.append(f"GATES={len(gate_issues)}")
                for item in gate_issues:
                    failures.append(
                        f"{out_dir.name}/{filename}: [{item.get('gate', 'BASE')}/{item['kind']}] {item['detail']}"
                    )
            if cjk_hits:
                tags.append(f"CJK={len(cjk_hits)}")
                failures.append(f"{out_dir.name}/{filename}: CJK leaks {cjk_hits}")
            if hygiene_hits:
                tags.append(f"HYGIENE={len(hygiene_hits)}")
                for h in hygiene_hits:
                    failures.append(f"{out_dir.name}/{filename}: hygiene {h}")
            if mode != "P":
                tags.append(f"MODE={mode}")
                failures.append(f"{out_dir.name}/{filename}: expected mode 'P', got {mode!r}")
            if not (MIN_WIDTH_IN <= width_in <= MAX_WIDTH_IN + 1e-6):
                tags.append(f"WIDTH={width_in:.2f}in")
                failures.append(
                    f"{out_dir.name}/{filename}: width {width_in:.2f} in outside [{MIN_WIDTH_IN}, {MAX_WIDTH_IN}] in"
                )
            if size_kib > MAX_SIZE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB")
                failures.append(
                    f"{out_dir.name}/{filename}: size {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB"
                )

            rel = dest.relative_to(ROOT).as_posix()
            tag_str = f"[{', '.join(tags)}]" if tags else "[OK]"
            print(
                f"{rel:56s} {size_kib:6.1f} KiB  {mode:3s}  "
                f"{px_w}x{px_h} ({width_in:.2f}in)  {tag_str}"
            )

    print(
        f"\n[v3_flowcharts_part4] Generated {count} PNG(s), "
        f"total {total_bytes / 1024.0:.1f} KiB, failures={len(failures)}."
    )
    if failures:
        print("\n[FAILURES]")
        for f in failures:
            print(f"  - {f}")
        if strict:
            return 1
    return 0


def verify_figures(
    *,
    langs: tuple[str, ...],
    only_tokens: list[str] | None = None,
) -> int:
    """Read-only verification of PNG existence, mode, DPI, width, size, and metadata."""
    script_path = Path(__file__).resolve()
    expected_script_sha = _sha256_file(script_path)
    expected_style_sha = _sha256_file(ROOT / "scripts/plot_style.py")

    checked = 0
    total_bytes = 0
    errors: list[str] = []

    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for filename in FIGURE_FILENAMES:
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
            if fsize == 0:
                errors.append(f"{rel}: empty file")
                continue
            if size_kib > MAX_SIZE_KIB:
                errors.append(f"{rel}: size {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB")

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
                info = dict(img.info)
                dpi_val = info.get("dpi")

            if mode != "P":
                errors.append(f"{rel}: expected mode 'P' (256-color), got {mode!r}")

            if not dpi_val:
                errors.append(f"{rel}: missing DPI metadata")
            else:
                dx = float(dpi_val[0])
                if abs(dx - DPI) > 1.0:
                    errors.append(f"{rel}: expected DPI={DPI}, got {dpi_val}")
                width_in = px_w / dx
                if not (MIN_WIDTH_IN <= width_in <= MAX_WIDTH_IN + 1e-6):
                    errors.append(
                        f"{rel}: width {width_in:.2f} in outside [{MIN_WIDTH_IN}, {MAX_WIDTH_IN}] in"
                    )
                if width_in > MAX_FIGURE_WIDTH + 1e-6:
                    errors.append(f"{rel}: width {width_in:.2f} in > {MAX_FIGURE_WIDTH:.2f} in")

            if info.get("FigureFilename") != filename:
                errors.append(f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})")
            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                errors.append(f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})")
            if info.get("SourceScriptDigest") != expected_script_sha:
                errors.append(f"{rel}: SourceScriptDigest stale or missing")
            if info.get("Language") != lang:
                errors.append(f"{rel}: Language mismatch ({info.get('Language')!r})")

            gen_raw = info.get("GeneratorInputs")
            if not gen_raw:
                errors.append(f"{rel}: GeneratorInputs missing")
            else:
                try:
                    gen_obj = json.loads(gen_raw)
                    if gen_obj.get(SOURCE_SCRIPT_REL) != expected_script_sha:
                        errors.append(f"{rel}: GeneratorInputs[{SOURCE_SCRIPT_REL}] stale")
                    if gen_obj.get("scripts/plot_style.py") != expected_style_sha:
                        errors.append(f"{rel}: GeneratorInputs[scripts/plot_style.py] stale")
                except json.JSONDecodeError:
                    errors.append(f"{rel}: GeneratorInputs invalid JSON")

    print(
        f"[check] Verified {checked} PNG(s), total {total_bytes / 1024.0:.1f} KiB, "
        f"errors={len(errors)}."
    )
    if errors:
        for err in errors:
            print(f"  FAIL: {err}")
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate and verify v3.0 bilingual flowcharts Part 4 (fig254–fig262)."
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language variant(s) to build or verify (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Optional filter by fig prefix or filename (e.g. --only fig256,fig260).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only check of existing PNG mode, DPI, dimensions, size, and metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 9 canonical flowchart filenames and exit.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Report gate failures without exiting non-zero (for visual debugging).",
    )
    args = parser.parse_args(argv)

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0

    langs = _parse_langs(args.lang)
    only_tokens = _normalize_only_filters(args.only)

    if args.check:
        return verify_figures(langs=langs, only_tokens=only_tokens)

    return generate_figures(
        langs=langs,
        only_tokens=only_tokens,
        strict=not args.no_strict,
    )


if __name__ == "__main__":
    raise SystemExit(main())
