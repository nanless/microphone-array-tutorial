# -*- coding: utf-8 -*-
"""v3 Native Bilingual Vector Flowcharts — Part 3 (fig243–fig253).

Covers Chapter 10 (Real-time Embedded Acquisition, On-Device Neural Deployment,
and Online Bad-Mic Self-Healing) and Chapter 11 (Nine Industrial Terminal
Five-Piece Architectures & Master Six-Gate Selection Decision Tree).

Contract & Quality Gates:
- Warm academic paper palette & helpers from ``scripts/plot_style.py``.
- Saved PNG width in 8.8–9.4 in (<= 9.5 in), 200 DPI, 256-color indexed ('P')
  PNG, <= 180 KiB per file, A4-scaled font >= 7.5 pt everywhere.
- Strict Gate A–E layout validation, zero text/artist overlap, zero CJK/fullwidth
  leaks in English, zero raw ASCII '->' or bare sub/sup markup.
- Full provenance metadata: SourceScript="scripts/v3_flowcharts_part3.py",
  FigureFilename, SourceScriptDigest, GeneratorInputs, Language.

Usage (from repository root):
    .venv/bin/python scripts/v3_flowcharts_part3.py --lang both
    .venv/bin/python scripts/v3_flowcharts_part3.py --lang zh --only fig243,fig244
    .venv/bin/python scripts/v3_flowcharts_part3.py --check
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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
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
# Constants & gate thresholds
# ---------------------------------------------------------------------------
SOURCE_SCRIPT_REL = "scripts/v3_flowcharts_part3.py"
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

DPI = 200
TARGET_MIN_WIDTH_IN = 8.8
TARGET_MAX_WIDTH_IN = 9.4
MAX_SIZE_KIB = 180.0
MIN_A4_PT = 7.5
MIN_RAW_PT = 10.6

# Typography hierarchy (for 9.0-9.1 in canvas: 10.7 * 6.5 / 9.2 = 7.56 pt >= 7.5 pt)
FS_SUP_V3 = 14.0
FS_ZONE = 11.1
FS_CARD_T = 11.0
FS_CARD_B = 10.7
FS_EDGE = 10.7
FS_FOOT = 10.7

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
# Language & vector drawing primitives
# ---------------------------------------------------------------------------
def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _fw(lang: str) -> str:
    return "semibold" if lang == "zh" else "bold"


def _make_canvas(
    width_in: float,
    height_in: float,
    title: str,
    *,
    ylim: float,
    top_margin: float = 0.915,
    lang: str = "zh",
) -> tuple[matplotlib.figure.Figure, plt.Axes]:
    """Create a clean 100 x ylim coordinate canvas with unified suptitle."""
    fig, ax = plt.subplots(figsize=(width_in, height_in), dpi=DPI)
    fig.patch.set_facecolor(PAPER_BG)
    fig.subplots_adjust(left=0.008, right=0.992, top=top_margin, bottom=0.012)
    ax.set_xlim(0.0, 100.0)
    ax.set_ylim(0.0, ylim)
    ax.set_facecolor(PAPER_BG)
    ax.axis("off")
    set_clean_suptitle(fig, title, fontsize=FS_SUP_V3, fontweight=_fw(lang), color=INK, y=0.968)
    return fig, ax


def _edge_bbox(edge: str = BORDER, fill: str = PAPER_BG, pad: float = 0.16) -> dict[str, Any]:
    return {
        "boxstyle": f"round,pad={pad},rounding_size=0.16",
        "facecolor": fill,
        "edgecolor": edge,
        "linewidth": 0.85,
        "alpha": 0.97,
    }


def draw_zone(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    *,
    color: str = BLUE,
    tint: str | None = None,
    ls: str = "-",
    lw: float = 1.25,
    title_fs: float = FS_ZONE,
    header_h: float = 4.2,
    title_x_offset: float = 1.2,
    zorder: float = 1.0,
) -> FancyBboxPatch:
    """Draw a rounded grouping container with a crisp top header label."""
    fill = tint if tint is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    outer = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.85",
        facecolor=fill,
        edgecolor=color,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(outer)
    if header_h > 0.0:
        ax.plot(
            [x + 0.8, x + w - 0.8],
            [y + h - header_h, y + h - header_h],
            color=color,
            linewidth=0.75,
            alpha=0.35,
            zorder=zorder + 0.3,
        )
        ax.text(
            x + title_x_offset,
            y + h - header_h * 0.50,
            title,
            ha="left",
            va="center",
            fontsize=title_fs,
            fontweight="bold",
            color=color,
            zorder=zorder + 1.0,
        )
    return outer


def draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str = "",
    *,
    color: str = BLUE,
    tint: str = AXES_BG,
    lw: float = 1.35,
    title_fs: float = FS_CARD_T,
    body_fs: float = FS_CARD_B,
    accent_bar: bool = True,
    title_color: str | None = None,
    body_color: str = INK,
    linespacing: float = 1.22,
    zorder: float = 4.0,
) -> FancyBboxPatch:
    """Draw a rounded flowchart node card with clean title + optional body."""
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.72",
        facecolor=tint,
        edgecolor=color,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)

    if accent_bar:
        bar = FancyBboxPatch(
            (x + 0.25, y + h - 0.90),
            max(0.5, w - 0.5),
            0.65,
            boxstyle="round,pad=0.0,rounding_size=0.22",
            facecolor=color,
            edgecolor="none",
            alpha=0.90,
            zorder=zorder + 0.4,
        )
        ax.add_patch(bar)

    t_col = title_color if title_color is not None else color
    cx = x + w * 0.5

    if not body:
        cy = y + (h - (0.50 if accent_bar else 0.0)) * 0.5
        ax.text(
            cx,
            cy,
            title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="bold",
            color=t_col,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )
    else:
        n_t = title.count("\n") + 1
        n_b = body.count("\n") + 1
        top_pad = 1.05 if accent_bar else 0.30
        usable_h = h - top_pad
        frac_t = n_t / (n_t + n_b * 1.12)
        title_cy = y + usable_h * (1.0 - 0.5 * frac_t) - 0.08
        body_cy = y + usable_h * (0.5 * (1.0 - frac_t)) + 0.08
        ax.text(
            cx,
            title_cy,
            title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="bold",
            color=t_col,
            linespacing=1.15,
            zorder=zorder + 1.0,
        )
        ax.text(
            cx,
            body_cy,
            body,
            ha="center",
            va="center",
            fontsize=body_fs,
            color=body_color,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )
    return patch


def draw_pill(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    color: str = GREEN,
    tint: str | None = None,
    text_color: str | None = None,
    fs: float = FS_FOOT,
    lw: float = 1.2,
    bold: bool = True,
    zorder: float = 5.0,
) -> FancyBboxPatch:
    """Draw a compact solid or tinted pill badge with guaranteed containment."""
    fill = tint if tint is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    tc = text_color if text_color is not None else (INK if fill != color else "#FFFFFF")
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.65",
        facecolor=fill,
        edgecolor=color,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)
    ax.text(
        x + w * 0.5,
        y + h * 0.5,
        text,
        ha="center",
        va="center",
        fontsize=fs,
        fontweight="bold" if bold else "normal",
        color=tc,
        linespacing=1.20,
        zorder=zorder + 0.5,
    )
    return patch


def draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.55,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    mutation_scale: float = 12.5,
    label: str | None = None,
    label_xy: tuple[float, float] | None = None,
    label_color: str | None = None,
    label_fill: str = PAPER_BG,
    label_fs: float = FS_EDGE,
    zorder: float = 6.0,
) -> FancyArrowPatch:
    """Draw a clean vector arrow with optional opaque light-backed edge label."""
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
    if label:
        lx, ly = (
            label_xy
            if label_xy is not None
            else (0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]))
        )
        ax.text(
            lx,
            ly,
            label,
            ha="center",
            va="center",
            fontsize=label_fs,
            fontweight="bold",
            color=label_color if label_color is not None else color,
            bbox=_edge_bbox(color, label_fill, pad=0.14),
            zorder=zorder + 2.0,
        )
    return arr


def draw_ortho_arrow(
    ax: plt.Axes,
    points: Sequence[tuple[float, float]],
    *,
    color: str = CHARCOAL,
    lw: float = 1.55,
    ls: str = "-",
    mutation_scale: float = 12.5,
    label: str | None = None,
    label_xy: tuple[float, float] | None = None,
    label_color: str | None = None,
    label_fill: str = PAPER_BG,
    label_fs: float = FS_EDGE,
    zorder: float = 6.0,
) -> None:
    """Draw an orthogonal polyline ending in a crisp arrowhead."""
    if len(points) < 2:
        raise ValueError("draw_ortho_arrow requires at least 2 points.")
    if len(points) > 2:
        xs = [p[0] for p in points[:-1]]
        ys = [p[1] for p in points[:-1]]
        ax.plot(xs, ys, color=color, linewidth=lw, linestyle=ls, solid_capstyle="round", zorder=zorder)
    draw_arrow(
        ax,
        points[-2],
        points[-1],
        color=color,
        lw=lw,
        ls=ls,
        mutation_scale=mutation_scale,
        label=label,
        label_xy=label_xy,
        label_color=label_color,
        label_fill=label_fill,
        label_fs=label_fs,
        zorder=zorder,
    )


# ===========================================================================
# fig243: Hardware Bus -> Lock-Free SPSC -> 3rd-Order Farrow SRO -> WOLA
# ===========================================================================
def build_fig243(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 62.0
    fig, ax = _make_canvas(
        9.1,
        5.75,
        _t(
            lang,
            "嵌入式实时采集链路：总线 DMA、无锁 SPSC 环缓与 3 阶 Farrow SRO 重采样",
            "Embedded Real-Time Capture: Bus DMA, Lock-Free SPSC & 3rd-Order Farrow SRO",
        ),
        ylim=H,
        top_margin=0.91,
    )

    # 4 vertical domain zones (generous width)
    draw_zone(
        ax, 1.0, 12.6, 23.6, 47.8,
        _t(lang, "① 硬件总线与 DMA", "1. Bus & DMA"),
        color=BLUE, tint=TINT_BLUE, header_h=4.3,
    )
    draw_zone(
        ax, 26.2, 12.6, 23.8, 47.8,
        _t(lang, "② 无锁跨核同步桥", "2. Lock-Free Bridge"),
        color=AMBER, tint=TINT_AMBER, header_h=4.3,
    )
    draw_zone(
        ax, 51.6, 12.6, 23.4, 47.8,
        _t(lang, "③ 有状态 SRO 重采样", "3. Stateful SRO"),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.3,
    )
    draw_zone(
        ax, 76.6, 12.6, 22.4, 47.8,
        _t(lang, "④ 实时音频线程", "4. RT Audio Thread"),
        color=GREEN, tint=TINT_GREEN, header_h=4.3,
    )

    # Zone 1 cards
    draw_card(
        ax, 2.0, 36.8, 21.6, 17.4,
        _t(lang, "多麦总线与同源 Ref", "Multi-Mic Bus & Ref"),
        _t(
            lang,
            "PDM / I²S / TDM\nA²B 同步 (50 µs/跳)\n主晶振锁功放 Ref",
            "PDM / I²S / TDM\nA²B sync (50 µs/hop)\nShared XO locks Ref",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 14.8, 21.6, 17.2,
        _t(lang, "ADC / CIC + DMA 乒乓", "ADC / CIC + DMA"),
        _t(
            lang,
            "抽取延迟 0.8–1.5 ms\nRX Cache Invalidate\n或 Non-Cache SRAM",
            "Decim. 0.8–1.5 ms\nRX Cache Invalidate\nor Non-Cache SRAM",
        ),
        color=BLUE,
    )
    draw_arrow(ax, (12.8, 36.8), (12.8, 32.2), color=BLUE, lw=1.7)

    # Zone 2 cards
    draw_pill(
        ax, 27.2, 48.2, 21.8, 6.0,
        _t(lang, "ISR 回调：禁 malloc/锁", "ISR: No malloc / Lock"),
        color=RED, tint=TINT_RED, text_color=RED, fs=FS_FOOT,
    )
    draw_card(
        ax, 27.2, 28.4, 21.8, 17.2,
        _t(lang, "无锁 SPSC 环缓", "Lock-Free SPSC Ring"),
        _t(
            lang,
            "$2^k$ 槽位 · 64B 对齐\n写 store(release)\n读 load(acquire)",
            "$2^k$ slots · 64B align\nProd: store(release)\nCons: load(acquire)",
        ),
        color=AMBER,
    )
    draw_card(
        ax, 27.2, 14.8, 21.8, 10.6,
        _t(lang, "xrun 丢样门控", "xrun Jump Guard"),
        _t(lang, "$|\\Delta\\tau| > 0.5$ 冻结 SRO\n整点重置指针防误拟合", "$|\\Delta\\tau| > 0.5$ freeze SRO\nReset ptr; avoid misfit"),
        color=RED, tint=TINT_RED, accent_bar=False,
    )
    draw_arrow(ax, (38.1, 48.2), (38.1, 45.8), color=RED, lw=1.45, ls="--")
    draw_arrow(ax, (38.1, 28.4), (38.1, 25.6), color=RED, lw=1.35, ls="--")

    # Cross Zone 1 -> Zone 2
    draw_ortho_arrow(
        ax,
        [(23.6, 23.4), (25.2, 23.4), (25.2, 37.0), (27.0, 37.0)],
        color=CHARCOAL, lw=1.7,
    )

    # Zone 3 cards
    draw_card(
        ax, 52.6, 35.4, 21.4, 18.8,
        _t(lang, "3 阶 Farrow 多项式", "3rd-Order Farrow"),
        _t(
            lang,
            "4 点三次拉格朗日内插\nHorner 嵌套零查表\n跨块留 3 历史点与 pos\nPI 闭环锁 50% 水位",
            "4-pt cubic Lagrange\nHorner loop (no LUT)\nKeep 3 hist pts & pos\nPI locks 50% fill",
        ),
        color=PURPLE,
    )
    draw_pill(
        ax, 52.6, 25.2, 21.4, 7.2,
        _t(lang, "1 kHz @ 100 ppm\nSNR = 68.06 dB", "1 kHz @ 100 ppm\nSNR = 68.06 dB"),
        color=GREEN, tint=TINT_GREEN, text_color=GREEN, fs=FS_FOOT,
    )
    draw_card(
        ax, 52.6, 14.8, 21.4, 8.2,
        _t(lang, "高频滚降边界", "HF Roll-off Bound"),
        _t(lang, "500 Hz 92 dB · 4k 22 dB", "500 Hz 92 · 4k 22 dB"),
        color=MUTED, tint=AXES_BG, accent_bar=False,
    )
    draw_arrow(ax, (49.0, 37.0), (52.4, 42.0), color=CHARCOAL, lw=1.7)
    draw_arrow(ax, (63.3, 35.4), (63.3, 32.6), color=GREEN, lw=1.45)

    # Zone 4 cards
    draw_card(
        ax, 77.6, 33.8, 20.4, 20.4,
        _t(lang, "WOLA 处理线程", "WOLA RT Thread"),
        _t(
            lang,
            "SCHED-FIFO / RTOS\n凑满 H 新点 → rFFT\nAEC → BF → 轻 NN\nirFFT + 综合窗 OLA",
            "SCHED-FIFO / RTOS\nH smp $\\rightarrow$ rFFT\nAEC $\\rightarrow$ BF $\\rightarrow$ NN\nirFFT + synth OLA",
        ),
        color=GREEN,
    )
    draw_card(
        ax, 77.6, 14.8, 20.4, 15.2,
        _t(lang, "TX DMA → DAC", "TX DMA $\\rightarrow$ DAC"),
        _t(
            lang,
            "TX 放前 Cache Clean\n异步上行 36.5 ms\n同步回放 41.2 ms",
            "TX Cache Clean\nAsync up 36.5 ms\nSync loop 41.2 ms",
        ),
        color=GREEN,
    )
    draw_arrow(ax, (74.0, 44.0), (77.4, 44.0), color=CHARCOAL, lw=1.7)
    draw_arrow(ax, (87.8, 33.8), (87.8, 30.2), color=GREEN, lw=1.7)

    # Bottom summary bar
    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.2,
        _t(
            lang,
            "时钟域铁律：同源 I²S / TDM / A²B（50 µs/跳）天然零 SRO；USB UAC2 / 蓝牙跨晶振必配 PI+Farrow ASRC；\n64B 对齐杜绝伪共享；16 kHz / N=512 / H=128 须在 8 ms 截止期内完成，严禁回调堆分配与阻塞 I/O。",
            "Clock Rule: Shared-XO I²S / TDM / A²B (50 µs/hop) gives 0 SRO; cross-XO UAC2/BT needs PI+Farrow ASRC;\n64B alignment prevents false sharing; 16 kHz / N=512 / H=128 must finish within 8 ms with zero blocking I/O.",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig244: PyTorch -> Real-Valued ONNX -> W8A16/W8A8 -> ORT / HiFi5 / C11
# ===========================================================================
def build_fig244(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 62.0
    fig, ax = _make_canvas(
        9.1,
        5.75,
        _t(
            lang,
            "端侧神经音频部署流水线：纯实数 ONNX、混合量化白名单与零拷贝推理",
            "On-Device Neural Audio Deployment: Real ONNX, Mixed Quantization & Zero-Copy",
        ),
        ylim=H,
        top_margin=0.91,
    )

    # Stage 1
    draw_zone(
        ax, 1.0, 13.2, 21.4, 47.2,
        _t(lang, "① 因果训练与折叠", "1. Causal Train"),
        color=BLUE, tint=TINT_BLUE, header_h=4.3,
    )
    draw_card(
        ax, 2.0, 36.2, 19.4, 18.2,
        _t(lang, "PyTorch 因果模型", "PyTorch Causal NN"),
        _t(
            lang,
            "GTCRN (48.2K 参数)\nFastEnhancer\n严格单向卷积与 GRU",
            "GTCRN (48.2K)\nFastEnhancer\nStrict causal Conv+GRU",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 15.2, 19.4, 16.2,
        _t(lang, "导出前图准备", "Pre-Export Prep"),
        _t(
            lang,
            "折叠 BatchNorm 权重\n剥离状态为显式 I/O\n单层消融准备校准集",
            "Fold BatchNorm\nExpose explicit state\nLayer ablation calib.",
        ),
        color=BLUE,
    )
    draw_arrow(ax, (11.7, 36.2), (11.7, 31.6), color=BLUE, lw=1.6)

    # Stage 2
    draw_zone(
        ax, 24.0, 13.2, 23.0, 47.2,
        _t(lang, "② 纯实数 ONNX 导出", "2. Real ONNX Export"),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.3,
    )
    draw_card(
        ax, 25.0, 38.8, 21.0, 15.6,
        _t(lang, "拆 STFT 避 Complex64", "Real STFT (No C64)"),
        _t(
            lang,
            "宿主跑硬件 rFFT/irFFT\n图内流纯实数 [1,F,1,2]\n复乘拆 4 实乘 + 2 加减",
            "Host runs rFFT/irFFT\nPure real [1, F, 1, 2]\nCmplx $\\rightarrow$ 4 mul 2 add",
        ),
        color=PURPLE,
    )
    draw_card(
        ax, 25.0, 23.4, 21.0, 12.8,
        _t(lang, "显式状态 I/O 契约", "Explicit State I/O"),
        _t(
            lang,
            "$(Y_\\ell, S_\\ell)=f(X_\\ell, S_{\\ell-1})$\nGTCRN 3 缓存 70.5 KiB",
            "$(Y_\\ell, S_\\ell)=f(X_\\ell, S_{\\ell-1})$\nGTCRN states: 70.5 KiB",
        ),
        color=PURPLE,
    )
    draw_pill(
        ax, 25.0, 15.2, 21.0, 5.8,
        _t(lang, "离线=流式误差 < 1e-5", "Off vs Stream < 1e-5"),
        color=GREEN, tint=TINT_GREEN, text_color=GREEN, fs=FS_FOOT,
    )
    draw_arrow(ax, (22.4, 37.0), (24.8, 44.5), color=CHARCOAL, lw=1.65)
    draw_arrow(ax, (35.5, 38.8), (35.5, 36.4), color=PURPLE, lw=1.5)
    draw_arrow(ax, (35.5, 23.4), (35.5, 21.2), color=GREEN, lw=1.45)

    # Stage 3
    draw_zone(
        ax, 48.6, 13.2, 24.8, 47.2,
        _t(lang, "③ 混合量化与白名单", "3. Quant & Whitelist"),
        color=AMBER, tint=TINT_AMBER, header_h=4.3,
    )
    draw_card(
        ax, 49.6, 42.0, 22.8, 12.4,
        _t(lang, "路线 A：PTQ/QAT W8A16", "Path A: PTQ/QAT W8A16"),
        _t(
            lang,
            "权 INT8 · 激 INT16 (96 dB)\n64位宽累加防长内积溢出",
            "W:INT8 · A:INT16 (96 dB)\n64-bit acc prevents ovf",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 49.6, 27.6, 22.8, 12.4,
        _t(lang, "路线 B：动态 W8A8+FP16", "Path B: Dyn W8A8+FP16"),
        _t(
            lang,
            "逐帧对称 [-127, 127] 缩放\nGRU/卷积缓存留 FP16 防漂",
            "Per-frame [-127, 127]\nFP16 states stop drift",
        ),
        color=PURPLE,
    )
    draw_card(
        ax, 49.6, 14.8, 22.8, 11.0,
        _t(lang, "FP32 敏感层白名单", "FP32 Sensitive List"),
        _t(
            lang,
            "STFT · 首尾 · Norm · 状态\n单层跌 > 0.5 dB 即回退",
            "STFT · Head/Tail · Norm\nRevert if drop > 0.5 dB",
        ),
        color=RED, tint=TINT_RED, accent_bar=False,
    )
    draw_arrow(ax, (47.0, 44.5), (49.4, 48.0), color=BLUE, lw=1.6)
    draw_arrow(ax, (47.0, 32.0), (49.4, 33.8), color=PURPLE, lw=1.6)

    # Stage 4
    draw_zone(
        ax, 75.0, 13.2, 24.0, 47.2,
        _t(lang, "④ 零拷贝端侧推理", "4. Zero-Copy Runtime"),
        color=GREEN, tint=TINT_GREEN, header_h=4.3,
    )
    draw_card(
        ax, 76.0, 42.6, 22.0, 11.8,
        _t(lang, "ORT I/O Binding", "ORT I/O Binding"),
        _t(lang, "单线程亲和 + Ping/Pong\nO(1) 翻转零状态拷贝", "1-thread + Ping/Pong\nO(1) swap, zero copy"),
        color=GREEN,
    )
    draw_card(
        ax, 76.0, 28.8, 22.0, 11.8,
        _t(lang, "HiFi 5 / Cortex-M55", "HiFi 5 / Cortex-M55"),
        _t(lang, "单周期 32×(8×16) MAC\nTCM 驻留零 DDR 抖动", "32×(8×16) MAC/cycle\nTCM resident, 0 jitter"),
        color=BLUE,
    )
    draw_card(
        ax, 76.0, 14.8, 22.0, 12.0,
        _t(lang, "faster-enhancer.c", "faster-enhancer.c"),
        _t(lang, "纯 C11 · 6 档 SIMD\nM2 RTF 0.069 (3.3× ORT)", "Pure C11 · 6-tier SIMD\nM2 RTF 0.069 (3.3× ORT)"),
        color=PURPLE,
    )
    draw_arrow(ax, (73.4, 48.0), (75.8, 48.5), color=GREEN, lw=1.6)
    draw_arrow(ax, (73.4, 45.2), (75.8, 35.5), color=BLUE, lw=1.55)
    draw_arrow(ax, (73.4, 33.8), (75.8, 21.8), color=PURPLE, lw=1.6)

    # Bottom bar
    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.4,
        _t(
            lang,
            "语音量化避坑：STFT 跨越 80–100 dB，静态 W8A8 会压死 -40 dBFS 轻辅音并令 GRU 静音期积分饱和；\nMCU/DSP 选 W8A16 定点，通用 CPU 选动态 W8A8+FP16 状态，导出必跑离线 vs 流式数值等价验收。",
            "Audio Quantization Rule: STFT spans 80–100 dB; static W8A8 crushes -40 dBFS fricatives and drifts GRU states;\nuse W8A16 on MCU/DSP, dynamic W8A8+FP16 states on CPU, and verify offline-vs-streaming parity (< 1e-5).",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig245: Bad-Mic / Water / Dust Online 4-Feature Blind Detection & Self-Heal
# ===========================================================================
def build_fig245(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 65.0
    fig, ax = _make_canvas(
        9.1,
        5.95,
        _t(
            lang,
            "坏麦 / 进水 / 堵孔在线四联盲检与迟滞自愈闭环",
            "Online Bad-Mic / Water / Clog 4-Feature Detection & Hysteresis Self-Heal",
        ),
        ylim=H,
        top_margin=0.915,
    )

    # Left: 4-feature detection (wider to give comfortable room)
    draw_zone(
        ax, 1.0, 13.4, 29.0, 50.0,
        _t(lang, "① 四联盲检 ($L_w$=100 ms)", "1. 4-Feature Monitor"),
        color=BLUE, tint=TINT_BLUE, header_h=4.3,
    )
    draw_card(
        ax, 2.0, 47.4, 27.0, 9.8,
        _t(lang, "相对能量比 $\\Delta E_m$", "Relative Energy $\\Delta E_m$"),
        _t(lang, "< -15 dB 开路 · > +12 dB 暴噪", "< -15 dB open · > +12 dB burst"),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 36.2, 27.0, 9.8,
        _t(lang, "直流偏置与满幅削波", "DC Offset & Clipping"),
        _t(lang, "$|\\bar{x}_m|$>0.05 FS 或 $r_{\\mathrm{clip}}$>1–2%", "$|\\bar{x}_m|$>0.05 FS or $r_{\\mathrm{clip}}$>1–2%"),
        color=RED,
    )
    draw_card(
        ax, 2.0, 25.0, 27.0, 9.8,
        _t(lang, "语音频带均值 MSC", "Speech-Band Mean MSC"),
        _t(lang, "300–3k Hz 活跃帧 MSC < 0.10", "Active 300–3k Hz MSC < 0.10"),
        color=PURPLE,
    )
    draw_card(
        ax, 2.0, 14.6, 27.0, 9.2,
        _t(lang, "频响偏差与群体门控", "FR Drift & Majority Gate"),
        _t(lang, "高频滚降 · 全阵低 MSC 转抗风", "HF drop · All-low $\\rightarrow$ Wind"),
        color=AMBER,
    )

    # Center: 4-state hysteresis FSM
    draw_zone(
        ax, 31.6, 13.4, 37.8, 50.0,
        _t(lang, "② 四态迟滞状态机（防误剔）", "2. 4-State Hysteresis FSM"),
        color=AMBER, tint=TINT_AMBER, header_h=4.3,
    )
    draw_card(
        ax, 32.8, 43.2, 15.6, 12.6,
        "HEALTHY",
        _t(lang, "纳入完整 M 麦\n正常权重更新", "Full M-mic array\nNormal update"),
        color=GREEN, tint=TINT_GREEN,
    )
    draw_card(
        ax, 52.6, 43.2, 15.6, 12.6,
        "SUSPECT",
        _t(lang, "越界计数 c++\n暂维持原权重", "Fault count c++\nHold weights"),
        color=AMBER, tint=AXES_BG,
    )
    draw_card(
        ax, 52.6, 16.4, 15.6, 12.6,
        "FAULTY",
        _t(lang, "剔除坏麦通道\n触发子阵重算", "Mask bad mic\nRecompute sub"),
        color=RED, tint=TINT_RED,
    )
    draw_card(
        ax, 32.8, 16.4, 15.6, 12.6,
        "RECOVERING",
        _t(lang, "恢复计数 r++\n离线验相干", "Recover count r++\nOffline MSC chk"),
        color=BLUE, tint=TINT_BLUE,
    )

    # FSM arrows
    draw_arrow(
        ax, (48.4, 51.8), (52.4, 51.8),
        color=RED, lw=1.6,
        label=_t(lang, "越界", "Fault"),
        label_xy=(50.4, 56.8), label_fs=FS_EDGE,
    )
    draw_arrow(
        ax, (52.4, 46.2), (48.4, 46.2),
        color=GREEN, lw=1.45, ls="--",
        label=_t(lang, "c=0 恢复", "c=0 ok"),
        label_xy=(50.4, 39.8), label_fs=FS_EDGE,
    )
    draw_arrow(
        ax, (60.4, 43.2), (60.4, 29.2),
        color=RED, lw=1.7,
        label="c ≥ 300 ms",
        label_xy=(60.4, 36.2), label_fs=FS_EDGE,
    )
    draw_arrow(
        ax, (52.4, 22.7), (48.4, 22.7),
        color=BLUE, lw=1.6,
        label=_t(lang, "四联正常", "All 4 OK"),
        label_xy=(50.4, 14.8), label_fs=FS_EDGE,
    )
    draw_arrow(
        ax, (40.6, 29.2), (40.6, 43.0),
        color=GREEN, lw=1.7,
        label=_t(lang, "$r\\geq T_{\\mathrm{rec}}$ 淡入", "$r\\geq T_{\\mathrm{rec}}$ fade"),
        label_xy=(40.6, 36.2), label_fs=FS_EDGE,
    )

    # Connect Left -> Center
    draw_arrow(ax, (30.0, 49.5), (32.6, 49.5), color=CHARCOAL, lw=1.7)

    # Right: Dynamic masking & subarray MVDR
    draw_zone(
        ax, 71.0, 13.4, 28.0, 50.0,
        _t(lang, "③ 动态屏蔽与子阵自愈", "3. Subarray Self-Heal"),
        color=GREEN, tint=TINT_GREEN, header_h=4.3,
    )
    draw_card(
        ax, 72.0, 43.4, 26.0, 14.0,
        _t(lang, "健康子阵 MVDR 重构", "Healthy Subarray MVDR"),
        _t(
            lang,
            "按健康掩码切片 $\\mathbf{R}_{\\mathrm{sub}},\\mathbf{d}_{\\mathrm{sub}}$\n1e-3 迹加载重算 $\\mathbf{w}_{\\mathrm{sub}}$\n杜绝旧权重致目标归零",
            "Slice $\\mathbf{R}_{\\mathrm{sub}},\\mathbf{d}_{\\mathrm{sub}}$ via mask\n1e-3 trace DL $\\rightarrow$ $\\mathbf{w}_{\\mathrm{sub}}$\nAvoid stale target null",
        ),
        color=GREEN,
    )
    draw_card(
        ax, 72.0, 29.4, 26.0, 11.4,
        _t(lang, "帧间平滑淡变防咔哒", "Cross-Fade Weighting"),
        _t(
            lang,
            "$\\mathbf{w}=(1-\\alpha)\\mathbf{w}_{\\mathrm{prev}}+\\alpha\\mathbf{w}_{\\mathrm{new}}$\n$\\alpha=0.2$（5–10 ms 切权）",
            "$\\mathbf{w}=(1-\\alpha)\\mathbf{w}_{\\mathrm{prev}}+\\alpha\\mathbf{w}_{\\mathrm{new}}$\n$\\alpha=0.2$ (5–10 ms fade)",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 72.0, 14.6, 26.0, 12.6,
        _t(lang, "三级优雅降级策略", "3-Tier Graceful Fallback"),
        _t(
            lang,
            "≥2 麦：健康子阵 MVDR\n1 麦：单麦直通 + 轻 NS\n0 麦：ALL-MUTE 告警",
            "≥2 mic: Subarray MVDR\n1 mic: Direct + Light NS\n0 mic: ALL-MUTE alert",
        ),
        color=CHARCOAL, tint=AXES_BG,
    )

    draw_ortho_arrow(
        ax,
        [(68.2, 22.7), (70.1, 22.7), (70.1, 50.4), (71.8, 50.4)],
        color=RED, lw=1.7,
    )
    draw_arrow(ax, (85.0, 43.4), (85.0, 41.0), color=GREEN, lw=1.55)
    draw_arrow(ax, (85.0, 29.4), (85.0, 27.4), color=BLUE, lw=1.55)

    # Bottom G09 evidence bar (compact, cleanly inside 98.0 width)
    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.6,
        _t(
            lang,
            "G09 4 麦实测：Ch0 置零后均值 MSC [0.00, 0.175, 0.208, 0.179] → 锁定子阵 [1,2,3]，SRMR 10.89 → 11.20 dB；\n边界：双麦 (M=2) 仅靠相干度无法分辨哪支损坏，须由 $\\Delta E_m$、直流偏置与削波率单通道裁决。",
            "G09 4-Mic Proof: Zeroing Ch0 yields MSC [0.00, 0.175, 0.208, 0.179] $\\rightarrow$ subarray [1,2,3], SRMR 10.89 $\\rightarrow$ 11.20 dB;\nBoundary: At M=2, pairwise MSC is ambiguous; rely on single-channel $\\Delta E_m$, DC offset & clip rate.",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig246: Scheme 1 (Smart Speaker) & Scheme 2 (Conference Bar) Comparison
# ===========================================================================
def build_fig246(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 68.0
    fig, ax = _make_canvas(
        9.1,
        6.25,
        _t(
            lang,
            "工业方案 1 & 2 五件套架构对照：智能音箱 vs 会议室条形音箱",
            "Schemes 1 & 2 Comparison: Smart Speaker vs. Conference Video Bar",
        ),
        ylim=H,
        top_margin=0.92,
    )

    # ==================== TOP BAND: SCHEME 1 ====================
    draw_zone(
        ax, 1.0, 35.6, 98.0, 31.0,
        _t(
            lang,
            "方案 1 · 智能音箱（4–6 麦 UCA r=32–42 mm · XU316 · 16–36 ms · 0.3–1.5 W）",
            "Scheme 1 · Smart Speaker (4–6 Mic UCA · XU316 · 16–36 ms · 0.3–1.5 W)",
        ),
        color=BLUE, tint=TINT_BLUE, header_h=4.2,
    )

    draw_card(
        ax, 2.2, 44.6, 17.2, 15.6,
        _t(lang, "同源锁相采集", "Shared-XO Sync"),
        _t(lang, "24.576 MHz 晶振\n6+1 麦 & I/V Ref\nTDM8 · AOP≥130", "24.576 MHz XO\n6+1 Mic & Ref\nTDM8 · AOP≥130"),
        color=BLUE,
    )
    draw_card(
        ax, 21.4, 44.6, 19.6, 15.6,
        _t(lang, "6 路 AEC3 + NKF", "6-Ch AEC3 + NKF"),
        _t(lang, "PBFDAF / AEC3\n128–256 ms 尾长\n+ 轻 NKF 压谐波", "PBFDAF / AEC3\n128–256 ms tail\n+ Light NKF RES"),
        color=RED,
    )
    draw_card(
        ax, 44.2, 53.0, 23.6, 8.2,
        _t(lang, "6 扇区固定超指向波束", "6-Sector Fixed Beams"),
        _t(lang, "60° 步进零发散风险", "60° step, zero divergence"),
        color=AMBER, accent_bar=False,
    )
    draw_card(
        ax, 70.6, 53.0, 27.2, 8.2,
        _t(lang, "6 路并行轻量 KWS", "6-Ch Parallel KWS"),
        _t(lang, "DS-CNN < 200 ms · 输出 θ", "DS-CNN < 200 ms · outputs θ"),
        color=PURPLE, accent_bar=False,
    )
    draw_card(
        ax, 44.2, 42.6, 23.6, 8.2,
        _t(lang, "跟踪 MVDR (锁向 θ)", "Tracking MVDR (θ)"),
        _t(lang, "相对加载 α = 0.1–0.3", "Diag. load α = 0.1–0.3"),
        color=GREEN, accent_bar=False,
    )
    draw_card(
        ax, 70.6, 42.6, 27.2, 8.2,
        _t(lang, "GTCRN / OA → 云 ASR", "GTCRN / OA $\\rightarrow$ ASR"),
        _t(lang, "48K 轻降噪 + 双讲 VAD", "48K NS + Double-Talk VAD"),
        color=GREEN, accent_bar=False,
    )

    draw_arrow(ax, (19.4, 52.4), (21.2, 52.4), color=CHARCOAL, lw=1.6)
    draw_ortho_arrow(ax, [(41.0, 55.2), (42.6, 55.2), (42.6, 57.1), (44.0, 57.1)], color=AMBER, lw=1.55)
    draw_ortho_arrow(ax, [(41.0, 49.2), (42.6, 49.2), (42.6, 46.7), (44.0, 46.7)], color=GREEN, lw=1.55)
    draw_arrow(ax, (67.8, 57.1), (70.4, 57.1), color=PURPLE, lw=1.55)
    draw_arrow(ax, (67.8, 46.7), (70.4, 46.7), color=GREEN, lw=1.55)
    draw_ortho_arrow(
        ax,
        [(77.0, 53.0), (77.0, 51.9), (60.0, 51.9), (60.0, 51.0)],
        color=PURPLE, lw=1.35, ls="--",
    )

    draw_pill(
        ax, 2.2, 36.8, 95.6, 4.6,
        _t(
            lang,
            "认证与避坑：P.340 / P.835 / 强音乐 Barge-in (FAR ≤ 1次/24h)；硅胶悬吊防固体前驱波；UAC2 防 SRO。",
            "Cert & Risks: P.340 / P.835 / Barge-in (FAR ≤ 1/24h); silicone mount blocks chassis wave; guard UAC2 SRO.",
        ),
        color=BLUE, tint=AXES_BG, text_color=INK, fs=FS_FOOT, bold=False,
    )

    # ==================== BOTTOM BAND: SCHEME 2 ====================
    draw_zone(
        ax, 1.0, 1.2, 98.0, 32.4,
        _t(
            lang,
            "方案 2 · 会议室条形音箱（6–16 麦 30–36 cm · Dante/PTP · p99 ≤ 29–35 ms · 7–25 W）",
            "Scheme 2 · Conference Video Bar (6–16 Mics 30–36 cm · Dante/PTP · p99 ≤ 35 ms)",
        ),
        color=GREEN, tint=TINT_GREEN, header_h=4.2,
    )

    draw_card(
        ax, 2.2, 11.2, 15.8, 16.0,
        _t(lang, "48 kHz 同步总线", "48 kHz Sync Bus"),
        _t(lang, "TDM / Dante PTP\n8–16 麦 + 2 Ref\n轻 TV-APF 去相关", "TDM / Dante PTP\n8–16 Mic + 2 Ref\nLight TV-APF"),
        color=BLUE,
    )
    draw_card(
        ax, 20.0, 11.2, 19.2, 16.0,
        _t(lang, "Per-Ch 立体声 AEC", "Per-Ch Stereo AEC"),
        _t(lang, "铁律：先于混音!\n8×2 路 256 ms 尾\n防切瓣爆回声", "Rule: Pre-Automix!\n8×2 ch 256 ms tail\nNo switch echo"),
        color=RED,
    )
    draw_card(
        ax, 41.2, 11.2, 16.6, 16.0,
        _t(lang, "在线 RLS-WPE", "Online RLS-WPE"),
        _t(lang, "多通道盲去混响\nΔ = 24–32 ms\nK=10 · λ=0.995", "Multi-ch dereverb\nΔ = 24–32 ms\nK=10 · λ=0.995"),
        color=AMBER,
    )
    draw_card(
        ax, 60.8, 19.8, 37.0, 8.2,
        _t(lang, "宽带 DOA + 人脸门控 → PTZ 追焦", "DOA + Face Gate $\\rightarrow$ PTZ Track"),
        _t(lang, "起始直达比 + 1.5 s 迟滞防玻璃假切镜", "Onset DRR + 1.5 s hold beats glass mirror"),
        color=PURPLE, accent_bar=False,
    )
    draw_card(
        ax, 60.8, 10.0, 37.0, 8.4,
        _t(lang, "多瓣 MVDR/GSS → DeepVQE-S + AGC", "Multi-Beam/GSS $\\rightarrow$ DeepVQE + AGC"),
        _t(lang, "UAC2(ASRC) / Dante · Teams v5.0+ / Zoom", "UAC2(ASRC)/Dante · Teams v5.0+ / Zoom"),
        color=GREEN, accent_bar=False,
    )

    draw_arrow(ax, (18.0, 19.2), (19.8, 19.2), color=CHARCOAL, lw=1.6)
    draw_arrow(ax, (39.2, 19.2), (41.0, 19.2), color=CHARCOAL, lw=1.6)
    draw_ortho_arrow(ax, [(57.8, 22.0), (59.3, 22.0), (59.3, 23.9), (60.6, 23.9)], color=PURPLE, lw=1.55)
    draw_ortho_arrow(ax, [(57.8, 16.0), (59.3, 16.0), (59.3, 14.2), (60.6, 14.2)], color=GREEN, lw=1.55)

    draw_pill(
        ax, 2.2, 2.4, 95.6, 6.0,
        _t(
            lang,
            "认证硬门槛：Teams Rooms v5.0+（P.340 双讲损 ≤ 3 dB、TCLw ≥ 46 dB、ETSI 3QUEST）；\nUSB 须声明硬件 AEC 防双重吞字；严禁先混音后单路 AEC。",
            "Cert Gate: Teams Rooms v5.0+ (P.340 dt ≤ 3 dB, TCLw ≥ 46 dB, ETSI 3QUEST);\ndeclare HW AEC on USB to avoid double AEC; never automix before AEC.",
        ),
        color=GREEN, tint=AXES_BG, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig247: Scheme 3 Automotive Cabin Multi-Zone Hands-Free & ICC Architecture
# ===========================================================================
def build_fig247(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 63.0
    fig, ax = _make_canvas(
        9.1,
        5.85,
        _t(
            lang,
            "工业方案 3：车载座舱多音区免提与车内通话（ICC）五件套架构",
            "Scheme 3: Automotive Cabin Multi-Zone Hands-Free & ICC Architecture",
        ),
        ylim=H,
        top_margin=0.915,
    )

    # Left: In-cabin sensors + A2B
    draw_zone(
        ax, 1.0, 12.8, 24.8, 48.6,
        _t(lang, "① 车规传感与 A²B 同步", "1. Cabin Mics & A²B"),
        color=BLUE, tint=TINT_BLUE, header_h=4.2,
    )
    draw_card(
        ax, 2.0, 45.4, 22.8, 10.6,
        _t(lang, "顶棚 / 头枕 4–8 麦", "4–8 Roof/Headrest Mics"),
        _t(lang, "跨距 >100 cm · -40～105 °C", "Span >100 cm · -40–105 °C"),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 30.2, 22.8, 12.2,
        _t(lang, "ADI A²B 菊花链同步", "ADI A²B Sync Bus"),
        _t(lang, "UTP 50 Mbps · 32上/32下\n硬同步 50 µs/跳 · 零 SRO", "UTP 50 Mbps · 32up/32dn\n50 µs/hop · Zero SRO"),
        color=PURPLE,
    )
    draw_card(
        ax, 2.0, 14.6, 22.8, 12.6,
        _t(lang, "全景声末级降维 Ref", "Downmixed Amp Ref"),
        _t(lang, "12–24 路 (媒体+导航+提示)\n降维至 2–4 路分区 Ref", "12–24ch (Media+Nav+Alert)\nDownmix $\\rightarrow$ 2–4 Zone Ref"),
        color=AMBER,
    )
    draw_arrow(ax, (13.4, 45.4), (13.4, 42.6), color=BLUE, lw=1.6)

    # Center: QNX / SHARC+ dual-track hard RT domain
    draw_zone(
        ax, 27.6, 12.8, 49.4, 48.6,
        _t(lang, "② SHARC+ / SA8295P QNX 硬实时双轨隔离", "2. SHARC+ / SA8295P QNX Dual-Track RT"),
        color=CHARCOAL, tint=TINT_NEUTRAL, header_h=4.2,
    )

    # Track A (ICC < 15 ms)
    draw_zone(
        ax, 28.8, 38.2, 47.0, 18.0,
        _t(lang, "轨 A：车内通话 ICC（红线 $\\Delta_{\\mathrm{Rx}} < 15$ ms）", "Track A: Ultra-Low-Latency ICC (< 15 ms)"),
        color=RED, tint=TINT_RED, header_h=4.0, ls="--",
    )
    draw_card(
        ax, 29.8, 39.6, 21.8, 11.4,
        _t(lang, "2–4 ms 短帧 AFC", "2–4 ms Short AFC"),
        _t(lang, "子带 AFC + 2–5 Hz 移频\n阻断后排闭环啸叫", "Subband AFC + 2–5 Hz\nBlocks cabin howling"),
        color=RED, accent_bar=False,
    )
    draw_card(
        ax, 53.6, 39.6, 21.2, 11.4,
        _t(lang, "动态 EQ → 后排头枕", "EQ $\\rightarrow$ Rear Headrest"),
        _t(lang, "啸叫裕度 ≥ 6 dB · 直通\n量产延迟 7–12 ms", "Margin ≥ 6 dB · Bypass\nProd latency 7–12 ms"),
        color=RED, accent_bar=False,
    )
    draw_arrow(ax, (51.6, 45.3), (53.4, 45.3), color=RED, lw=1.6)

    # Track B (Multi-zone ASR & Hands-Free)
    draw_zone(
        ax, 28.8, 14.4, 47.0, 22.0,
        _t(lang, "轨 B：多音区免提与 ASR（20–40 ms）", "Track B: Multi-Zone Hands-Free & ASR"),
        color=GREEN, tint=TINT_GREEN, header_h=4.0, ls="--",
    )
    draw_card(
        ax, 29.8, 16.0, 14.4, 14.8,
        _t(lang, "分区 AEC", "Zone AEC"),
        _t(lang, "6麦 × 4 Ref\nPBFDAF\n128 ms 尾长", "6Mic × 4Ref\nPBFDAF\n128 ms tail"),
        color=BLUE, accent_bar=False,
    )
    draw_card(
        ax, 46.0, 16.0, 14.8, 14.8,
        _t(lang, "跨区 GSC/BSS", "Cross-Zone"),
        _t(lang, "副驾串扰参考\n功率比冻结\nLCR ≥ 25 dB", "Neighbor ref\nPower freeze\nLCR ≥ 25 dB"),
        color=GREEN, accent_bar=False,
    )
    draw_card(
        ax, 62.6, 16.0, 12.2, 14.8,
        _t(lang, "后级输出", "Output"),
        _t(lang, "车噪 NS\n多区 KWS\n蓝牙 ASRC", "Cabin NS\nZone KWS\nBT ASRC"),
        color=PURPLE, accent_bar=False,
    )
    draw_arrow(ax, (44.2, 23.4), (45.8, 23.4), color=CHARCOAL, lw=1.5)
    draw_arrow(ax, (60.8, 23.4), (62.4, 23.4), color=CHARCOAL, lw=1.5)

    # Connect Zone 1 -> Track A & Track B
    draw_ortho_arrow(ax, [(24.8, 37.5), (26.6, 37.5), (26.6, 45.3), (29.6, 45.3)], color=RED, lw=1.65)
    draw_ortho_arrow(ax, [(24.8, 34.5), (26.6, 34.5), (26.6, 25.8), (29.6, 25.8)], color=BLUE, lw=1.65)
    draw_ortho_arrow(ax, [(24.8, 20.9), (29.6, 20.9)], color=AMBER, lw=1.6)

    # Right: Standards & E11-21 benchmark
    draw_zone(
        ax, 78.6, 12.8, 20.4, 48.6,
        _t(lang, "③ 认证与验收", "3. Cert & Metrics"),
        color=GREEN, tint=TINT_GREEN, header_h=4.2,
    )
    draw_card(
        ax, 79.6, 38.4, 18.4, 17.8,
        _t(lang, "车规标准族", "Auto Standards"),
        _t(
            lang,
            "P.1100 / 1110 / 1120\n(TCLw ≥ 46 dB)\nP.1140 eCall\nP.1150 ICC\nCarPlay / AA",
            "P.1100 / 1110 / 1120\n(TCLw ≥ 46 dB)\nP.1140 eCall\nP.1150 ICC\nCarPlay / AA",
        ),
        color=GREEN,
    )
    draw_card(
        ax, 79.6, 14.6, 18.4, 21.0,
        _t(lang, "A²B 跨区实测", "A²B Proof (E11)"),
        _t(
            lang,
            "功率比冻结胜出：\nLCR = 36.3 dB\nWNG = +1.1 dB\n双讲损 0.65 dB\n跨区误唤 < 1%",
            "Power freeze:\nLCR = 36.3 dB\nWNG = +1.1 dB\nDT loss 0.65 dB\nCross-wake < 1%",
        ),
        color=BLUE,
    )
    draw_arrow(ax, (74.8, 45.3), (79.4, 47.0), color=RED, lw=1.55)
    draw_arrow(ax, (74.8, 23.4), (79.4, 25.0), color=GREEN, lw=1.55)

    # Bottom bar
    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.2,
        _t(
            lang,
            "预算与排雷：0.5–1 GMAC/s · 3.5–8 MiB · 2–5 W；LCR 限 300–3400 Hz 防开窗风噪欺骗；\n全景声严禁漏混导航音轨作参考；严禁把 ICC 塞进 Android 普通音频栈致延迟超 20 ms 生梳状回响。",
            "Budget & Pitfalls: 0.5–1 GMAC/s · 3.5–8 MiB · 2–5 W; band-limit LCR to 300–3400 Hz vs open-window wind;\ninclude nav/alerts in downmixed AEC Ref; never put ICC on Android non-RT stack (> 20 ms comb echo).",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig248: Scheme 4 (TWS Earbuds) & Scheme 5 (AR/AI Glasses) Comparison
# ===========================================================================
def build_fig248(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 68.0
    fig, ax = _make_canvas(
        9.1,
        6.25,
        _t(
            lang,
            "工业方案 4 & 5 可穿戴端到端架构：TWS 气骨融合 vs AR/AI 智能眼镜",
            "Schemes 4 & 5 Wearable Architectures: TWS Earbuds vs. AR/AI Glasses",
        ),
        ylim=H,
        top_margin=0.92,
    )

    # ==================== TOP BAND: SCHEME 4 (TWS) ====================
    draw_zone(
        ax, 1.0, 35.4, 98.0, 31.2,
        _t(
            lang,
            "方案 4 · TWS / 开放耳机（单耳 2–3 麦 10–14 mm + VPU · 30–100 MMAC/s · 5–20 mW）",
            "Scheme 4 · TWS / Open Earbuds (2–3 Mics + VPU · 30–100 MMAC/s · 5–20 mW)",
        ),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.2,
    )

    draw_card(
        ax, 2.2, 54.4, 18.0, 6.8,
        _t(lang, "耳内反馈麦 FB", "In-Ear FB Mic"),
        _t(lang, "低频气密参考", "In-ear seal cue"),
        color=GREEN, accent_bar=False,
    )
    draw_card(
        ax, 25.0, 54.4, 46.2, 6.8,
        _t(lang, "硬件混合 ANC / 通透核（< 0.1 ms, 192–768 kHz）", "HW Hybrid ANC / Transparency (< 0.1 ms)"),
        _t(lang, "硬核隔离通话 DSP，防耳道直达漏声产生梳状陷波", "Isolated from call DSP; stops ear-canal comb echo"),
        color=GREEN, accent_bar=False,
    )
    draw_card(
        ax, 74.8, 54.4, 23.0, 6.8,
        _t(lang, "耳机动圈单元", "Earbud Driver"),
        _t(lang, "主动降噪 + 通透监听", "ANC + Ambient"),
        color=GREEN, accent_bar=False,
    )
    draw_arrow(ax, (20.2, 57.8), (24.8, 57.8), color=GREEN, lw=1.6)
    draw_arrow(ax, (71.2, 57.8), (74.6, 57.8), color=GREEN, lw=1.6)

    draw_card(
        ax, 2.2, 45.8, 18.0, 6.8,
        _t(lang, "外双麦 FF + 副麦", "Ext FF + Sec Mic"),
        _t(lang, "间距 10–14 mm", "Spacing 10–14 mm"),
        color=BLUE, accent_bar=False,
    )
    draw_card(
        ax, 22.8, 45.8, 23.4, 6.8,
        _t(lang, "抗风检测 + 端射差分", "Wind Det + Endfire"),
        _t(lang, "低频相干 <0.2 切抗风", "LF MSC <0.2 $\\rightarrow$ wind"),
        color=BLUE, accent_bar=False,
    )
    draw_card(
        ax, 2.2, 37.4, 18.0, 6.8,
        _t(lang, "骨导 VPU 加速度计", "Bone VPU Sensor"),
        _t(lang, "抗风 0.1–1.5 kHz", "Wind-proof ≤1.5 kHz"),
        color=AMBER, accent_bar=False,
    )
    draw_card(
        ax, 22.8, 37.4, 23.4, 6.8,
        _t(lang, "基音谐波校验 VAD", "Pitch-Harmonic VAD"),
        _t(lang, "区分人声 vs 慢跑咀嚼", "Voice vs chewing shock"),
        color=AMBER, accent_bar=False,
    )
    draw_card(
        ax, 49.4, 39.2, 26.0, 11.8,
        _t(lang, "气骨融合 Micro-NPU", "Air-Bone Micro-NPU"),
        _t(lang, "EBEN / TRAMBA / VibOmni\n4–8 ms 块 · 50–100K 参数", "EBEN / TRAMBA / VibOmni\n4–8 ms blk · 50–100K"),
        color=PURPLE,
    )
    draw_card(
        ax, 78.2, 39.2, 19.6, 11.8,
        _t(lang, "蓝牙上行编码", "BT Uplink"),
        _t(lang, "LE Audio LC3\nHFP SWB (<30 ms)", "LE Audio LC3\nHFP SWB (<30 ms)"),
        color=CHARCOAL,
    )
    draw_arrow(ax, (20.2, 49.2), (22.6, 49.2), color=BLUE, lw=1.55)
    draw_arrow(ax, (20.2, 40.8), (22.6, 40.8), color=AMBER, lw=1.55)
    draw_arrow(ax, (46.2, 48.2), (49.2, 46.8), color=BLUE, lw=1.55)
    draw_arrow(ax, (46.2, 41.4), (49.2, 43.2), color=AMBER, lw=1.55)
    draw_arrow(ax, (75.4, 45.1), (78.0, 45.1), color=PURPLE, lw=1.6)

    # ==================== BOTTOM BAND: SCHEME 5 (AI GLASSES) ====================
    draw_zone(
        ax, 1.0, 1.2, 98.0, 32.2,
        _t(
            lang,
            "方案 5 · AR / AI 智能眼镜（3–5 麦异形阵 · BES2800/AR1 · 20–60 mW · 15–30 ms）",
            "Scheme 5 · AR / AI Glasses (3–5 Asymmetric Mics · BES2800/AR1 · 20–60 mW)",
        ),
        color=AMBER, tint=TINT_AMBER, header_h=4.2,
    )

    draw_card(
        ax, 2.2, 10.6, 17.6, 16.6,
        _t(lang, "异形多麦与近场 Ref", "Asymmetric Array"),
        _t(lang, "鼻梁近嘴主麦\n镜腿麦 (铰链 FPC)\n开放扬声器同源 Ref\nAOP ≥ 135 dB SPL", "Nose-bridge main\nTemple mics (FPC)\nOpen-spk sync Ref\nAOP ≥ 135 dB SPL"),
        color=BLUE,
    )
    draw_card(
        ax, 22.0, 10.6, 17.6, 16.6,
        _t(lang, "铰链断麦自愈", "Hinge Self-Heal"),
        _t(lang, "帧级 MSC 盲检\nFPC 弯折断麦时\n自动回退鼻梁麦\n(联动 G09)", "Frame MSC monitor\nAuto-fallback to\nnose mic on FPC\nbreak (G09)"),
        color=AMBER,
    )
    draw_card(
        ax, 41.8, 10.6, 17.8, 16.6,
        _t(lang, "强耦合非线性 AEC", "Extreme NL-AEC"),
        _t(lang, "开放扬声器距 2–4 cm\nERL 低至 -5 dB\nPBFDAF + Align-\nULCNet / EchoFree", "Spk 2–4 cm away\nERL down to -5 dB\nPBFDAF + Align-\nULCNet / EchoFree"),
        color=RED,
    )
    draw_card(
        ax, 61.8, 10.6, 17.8, 16.6,
        _t(lang, "头部 ATF 隐私气泡", "HATS Privacy Bubble"),
        _t(lang, "实测 HATS 三维 ATF\n锁定嘴部 0.2–1.0 m\n屏蔽 1 m 外路人\n放宽 α 防滑落自消", "Measured HATS ATF\n0.2–1.0 m mouth\nRejects bystanders\nRelaxed DL for slip"),
        color=GREEN,
    )
    draw_card(
        ax, 81.8, 10.6, 16.0, 16.6,
        _t(lang, "端侧超轻增强", "Tiny On-Chip SE"),
        _t(lang, "GTCRN (48K) /\nFastEnhancer-T\n(22K) → KWS\n/ BLE 手机 LLM", "GTCRN (48K) /\nFastEnhancer-T\n(22K) $\\rightarrow$ KWS\n/ BLE to LLM"),
        color=PURPLE,
    )
    for x0, x1 in [(19.8, 21.8), (39.6, 41.6), (59.6, 61.6), (79.6, 81.6)]:
        draw_arrow(ax, (x0, 18.9), (x1, 18.9), color=CHARCOAL, lw=1.6)

    draw_pill(
        ax, 2.2, 2.4, 95.6, 5.8,
        _t(
            lang,
            "可穿戴共性约束：TWS 校验密封度防耳内响应跌 10 dB；AI 眼镜兼顾开放 Barge-in AECMOS、温升与 SAR。",
            "Wearable Rules: TWS checks seal drop (-10 dB); AI Glasses balance open-ear barge-in AECMOS, heat & SAR.",
        ),
        color=AMBER, tint=AXES_BG, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig249: Scheme 6 Medical Binaural Hearing Aid (NFMI + <=5 ms WOLA)
# ===========================================================================
def build_fig249(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 64.0
    fig, ax = _make_canvas(
        9.1,
        5.9,
        _t(
            lang,
            "工业方案 6：医疗级双耳助听器架构（10.6 MHz NFMI 互联与 ≤ 5 ms 群延迟）",
            "Scheme 6: Medical Binaural Hearing Aid (10.6 MHz NFMI & ≤ 5 ms Group Delay)",
        ),
        ylim=H,
        top_margin=0.915,
    )

    # Top tier: Left & Right ears linked via 10.6 MHz NFMI (extra width for middle card)
    draw_card(
        ax, 1.4, 50.0, 24.4, 11.4,
        _t(lang, "左耳 2–3 麦端射阵", "Left 2–3 Mic Endfire"),
        _t(lang, "低功耗 MEMS (7–12 mm)\n16–32 kHz · 防耳垢网", "Low-pwr MEMS (7–12 mm)\n16–32 kHz · Wax guard"),
        color=BLUE, tint=TINT_BLUE,
    )
    draw_card(
        ax, 30.8, 50.0, 38.4, 11.4,
        _t(lang, "10.6 MHz NFMI 近场磁感应", "10.6 MHz NFMI Head Link"),
        _t(lang, "穿头直连 <0.6 ms（规避蓝牙 40–60 dB 衰减）\n辅配 BLE Audio / Auracast 连手机场馆", "Through-head <0.6 ms (vs 40–60 dB BT loss)\nPlus BLE Audio / Auracast for phone"),
        color=PURPLE, tint=TINT_PURPLE,
    )
    draw_card(
        ax, 74.2, 50.0, 24.4, 11.4,
        _t(lang, "右耳 2–3 麦端射阵", "Right 2–3 Mic Endfire"),
        _t(lang, "对称右侧实时处理链\n双耳共 4–6 麦协同", "Symmetric right DSP\n4–6 binaural mics total"),
        color=BLUE, tint=TINT_BLUE,
    )
    draw_arrow(ax, (25.8, 55.7), (30.6, 55.7), color=PURPLE, lw=1.7, style="<|-|>")
    draw_arrow(ax, (69.2, 55.7), (74.0, 55.7), color=PURPLE, lw=1.7, style="<|-|>")

    # Middle tier: Ultra-low-latency ASIC/DSP processing domain
    # Shift header right to x=15.0 so left-ear feed drops straight down at x=10.8 into WOLA top!
    draw_zone(
        ax, 1.0, 13.6, 98.0, 31.4,
        _t(
            lang,
            "单耳 ASIC / DSP 链路（总延迟 ≤ 5 ms · 1–3 mW）",
            "Hearing ASIC / DSP Chain (Delay ≤ 5 ms · 1–3 mW)",
        ),
        color=GREEN, tint=TINT_GREEN, header_h=4.2, title_x_offset=13.0,
    )

    draw_card(
        ax, 2.2, 22.8, 17.2, 16.4,
        _t(lang, "过采样短窗 WOLA", "Oversamp. WOLA"),
        _t(lang, "非对称短合成窗\n1–1.5 ms 极短块\n分析+综合 ≤1.8 ms", "Asymmetric short\n1–1.5 ms block\nAna+Syn ≤1.8 ms"),
        color=BLUE,
    )
    draw_card(
        ax, 21.4, 22.8, 17.6, 16.4,
        _t(lang, "瞬态 AFC 防啸叫", "Transient AFC"),
        _t(lang, "亚毫秒自适应反馈\n+ 2–4 Hz 微频移\n+ 10 ms 快速陷波", "Sub-ms feedback\n+ 2–4 Hz shift\n+ 10 ms notch"),
        color=RED,
    )
    draw_card(
        ax, 41.0, 22.8, 18.6, 16.4,
        _t(lang, "BLCMV / BMWF-IC", "BLCMV / BMWF-IC"),
        _t(lang, "双耳线索保真波束\n混回 β=0.15–0.25\n保 ITD / ILD / IC", "Binaural cue beam\nMix β=0.15–0.25\nKeeps ITD/ILD/IC"),
        color=GREEN,
    )
    draw_card(
        ax, 61.6, 22.8, 17.6, 16.4,
        _t(lang, "神经增益 + WDRC", "NN Gain + WDRC"),
        _t(lang, "轻带增益蒸馏网络\nNAL-NL2 听力补偿\n硬性 OSPL90 限幅", "Tiny band-gain NN\nNAL-NL2 fitting\nHard OSPL90 limit"),
        color=PURPLE,
    )
    draw_card(
        ax, 81.2, 22.8, 16.6, 16.4,
        _t(lang, "WOLA → 受话器", "WOLA $\\rightarrow$ Spk"),
        _t(lang, "耳道受话器输出\n总延迟 2.0–5.0 ms\n(20–60 dB 增益)", "Ear-canal driver\nTotal 2.0–5.0 ms\n(20–60 dB gain)"),
        color=BLUE,
    )

    # Left ear drops straight down at x=10.8 into WOLA top (cleanly left of header starting at x=15.0!)
    draw_arrow(ax, (10.8, 50.0), (10.8, 39.4), color=BLUE, lw=1.7)
    # Contralateral link from right ear drops at x=86.4 -> y=47.4 -> x=64.0 (clear right of header!) -> BLCMV top? Wait: BLCMV x is 41.0..59.6.
    # Let's check header end: starts at x=15.0, width ~44 -> ends around x=58.5, so drop contralateral at x=60.5? Better: drop to x=58.6 -> no, shorten header slightly or drop at x=57.0?
    # Actually: header ends around x=57; drop at x=58.2 into BLCMV top-right (58.2, 39.4)! Let's verify via strict Gate B!
    draw_ortho_arrow(
        ax,
        [(86.4, 50.0), (86.4, 47.4), (58.4, 47.4), (58.4, 39.4)],
        color=PURPLE, lw=1.5, ls="--",
        label=_t(lang, "对耳参考帧", "Contralateral frame"),
        label_xy=(72.8, 47.4), label_fs=FS_EDGE,
    )

    for x0, x1 in [(19.4, 21.2), (39.0, 40.8), (59.6, 61.4), (79.2, 81.0)]:
        draw_arrow(ax, (x0, 31.0), (x1, 31.0), color=CHARCOAL, lw=1.6)

    # Acoustic feedback loop from Receiver back to AFC
    draw_ortho_arrow(
        ax,
        [(89.5, 22.8), (89.5, 16.4), (30.2, 16.4), (30.2, 22.6)],
        color=RED, lw=1.55, ls="--",
        label=_t(lang, "受话器 → 麦克风声反馈回环（防 20–60 dB 高增益啸叫）", "Receiver-to-Mic Feedback Loop (Blocks 20–60 dB Howling)"),
        label_xy=(59.8, 16.6), label_fill=TINT_RED, label_fs=FS_EDGE,
    )

    # Bottom certification & failure boundary bar (no ASCII '~' in zh!)
    draw_pill(
        ax, 1.0, 1.2, 98.0, 10.0,
        _t(
            lang,
            "认证红线：Clarity CEC（≤ 5 ms, HASPI/HASQI v2）· CHiME-9 ECHI（≤ 20 ms）· IEC 60118 / ANSI S3.22；\n通气孔延迟 > 5 ms 生 100 Hz 金属梳状陷波；单耳约 300 KiB SRAM，耳垢堵麦毁 10.5° 端射相位差须盲标定。",
            "Cert & Limits: Clarity CEC (≤ 5 ms, HASPI/HASQI v2) · CHiME-9 ECHI (≤ 20 ms) · IEC 60118 / ANSI S3.22;\nOpen-vent delay > 5 ms causes 100 Hz comb echo; ~300 KiB SRAM; earwax clog breaks 10.5° endfire phase.",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig250: Scheme 7 Industrial Acoustic Camera (Vogel Spiral + Zynq FPGA)
# ===========================================================================
def build_fig250(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 64.0
    fig, ax = _make_canvas(
        9.1,
        5.9,
        _t(
            lang,
            "工业方案 7：声学相机与超声检漏架构（Vogel 螺旋阵 + Zynq FPGA + SSB 听诊）",
            "Scheme 7: Industrial Acoustic Camera (Vogel Spiral + Zynq FPGA + SSB Listen)",
        ),
        ylim=H,
        top_margin=0.915,
    )

    # Left: Spiral Array & Clock
    draw_zone(
        ax, 1.0, 13.4, 23.0, 49.0,
        _t(lang, "① 螺旋阵与光学同步", "1. Spiral Array & Cam"),
        color=BLUE, tint=TINT_BLUE, header_h=4.2,
    )
    draw_pill(
        ax, 2.0, 50.8, 21.0, 5.8,
        _t(lang, "星型时钟 <5 ns + EMI", "Star Clk <5 ns + EMI"),
        color=RED, tint=TINT_RED, text_color=RED, fs=FS_FOOT,
    )
    draw_card(
        ax, 2.0, 29.4, 21.0, 18.8,
        _t(lang, "64–128 麦 Vogel 螺旋", "64–128 Vogel Spiral"),
        _t(
            lang,
            "黄金角 θ = m·137.508°\n直径 15–30 cm 消栅瓣\nfs = 192–250 kHz PDM\n捕获 25–80 kHz 超声",
            "Golden angle 137.508°\n15–30 cm · No grating\nfs = 192–250 kHz PDM\n25–80 kHz ultrasound",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 15.0, 21.0, 11.8,
        _t(lang, "共轴可见光相机", "Coaxial RGB Camera"),
        _t(lang, "实时光学背景画面\n与声场透视标定对齐", "Live optical frame\nAligned to sound map"),
        color=CHARCOAL, tint=AXES_BG,
    )
    draw_arrow(ax, (12.5, 50.8), (12.5, 48.4), color=RED, lw=1.5)

    # Middle-Left: Zynq FPGA PL
    draw_zone(
        ax, 25.6, 13.4, 25.2, 49.0,
        _t(lang, "② Zynq FPGA PL 并行", "2. Zynq FPGA PL (HW)"),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.2,
    )
    draw_card(
        ax, 26.8, 44.4, 22.8, 12.2,
        _t(lang, "并行 CIC 抽取", "Parallel CIC Decim."),
        _t(lang, "64–128 路高速 PDM 流\n全通道硬同步零偏斜", "64–128 PDM streams\nZero-skew HW sync"),
        color=PURPLE,
    )
    draw_card(
        ax, 26.8, 29.6, 22.8, 12.2,
        _t(lang, "选频高速 STFT", "Band-Select STFT"),
        _t(lang, "气体检漏 35–45 kHz\n电力局放 30–80 kHz", "Gas leak 35–45 kHz\nPD corona 30–80 kHz"),
        color=PURPLE,
    )
    draw_card(
        ax, 26.8, 15.0, 22.8, 12.2,
        _t(lang, "对角去零 CSM (DR)", "Diag-Removed CSM"),
        _t(lang, "累加 64×64 Hermitian\n对角置零剥离阵元自噪", "64×64 Hermitian R(f)\nDR removes self-noise"),
        color=RED,
    )
    draw_arrow(ax, (23.0, 38.8), (26.6, 50.5), color=CHARCOAL, lw=1.6)
    draw_arrow(ax, (38.2, 44.4), (38.2, 42.0), color=PURPLE, lw=1.55)
    draw_arrow(ax, (38.2, 29.6), (38.2, 27.4), color=RED, lw=1.55)

    # Right: ARM PS dual-branch (Imaging + SSB Audio)
    draw_zone(
        ax, 52.8, 13.4, 46.2, 49.0,
        _t(lang, "③ ARM PS 双轨：热力图 + 40 kHz 听诊", "3. ARM PS: SoundMap + 40 kHz Listen"),
        color=GREEN, tint=TINT_GREEN, header_h=4.2,
    )

    # Upper track: Acoustic Imaging
    draw_card(
        ax, 54.0, 38.4, 20.6, 17.6,
        _t(lang, "反卷积与去多普勒", "Deconv & De-Doppler"),
        _t(
            lang,
            "CLEAN-SC (γ=0.6–0.8)\nFunctional (ν=10–20)\nROSI 旋转去多普勒\n旁瓣抑制 15–25 dB",
            "CLEAN-SC (γ=0.6–0.8)\nFunctional (ν=10–20)\nROSI de-Doppler\n15–25 dB sidelobe",
        ),
        color=GREEN,
    )
    draw_card(
        ax, 76.6, 38.4, 20.6, 17.6,
        _t(lang, "声光融合热力图", "Optical SoundMap"),
        _t(
            lang,
            "透视配准叠光学相机\n实时 25–60 fps (<40 ms)\n厘米级定位 · 估漏率",
            "Overlay on RGB cam\nLive 25–60 fps (<40 ms)\ncm-level leak map",
        ),
        color=GREEN,
    )
    draw_arrow(ax, (74.6, 47.2), (76.4, 47.2), color=GREEN, lw=1.6)

    # Lower track: 40 kHz Hilbert-SSB heterodyne listening
    draw_card(
        ax, 54.0, 15.6, 20.6, 17.6,
        _t(lang, "热点 p* 聚焦波束", "Hotspot p* Focus"),
        _t(
            lang,
            "选定热点聚焦 + BPF\n(36–44 kHz 带通滤噪)\n滤除 <10 kHz 机械轰鸣",
            "Steer to hotspot p*\n36–44 kHz bandpass\nRejects <10 kHz roar",
        ),
        color=AMBER,
    )
    draw_card(
        ax, 76.6, 15.6, 20.6, 17.6,
        _t(lang, "Hilbert-SSB 听诊", "Hilbert-SSB Listen"),
        _t(
            lang,
            "单边带 $f_{\\mathrm{LO}}$=37.5 kHz\n无镜像降采 16/48 kHz\n耳机辨嘶声/100 Hz 局放",
            "SSB $f_{\\mathrm{LO}}$=37.5 kHz\nAlias-free 16/48 kHz\nHear hiss / 100 Hz PD",
        ),
        color=AMBER,
    )
    draw_arrow(ax, (74.6, 24.4), (76.4, 24.4), color=AMBER, lw=1.6)

    # Connect FPGA -> ARM PS via AXI-Stream
    draw_ortho_arrow(
        ax,
        [(49.6, 21.1), (51.8, 21.1), (51.8, 47.2), (53.8, 47.2)],
        color=GREEN, lw=1.65,
    )
    draw_arrow(ax, (49.6, 21.1), (53.8, 21.1), color=AMBER, lw=1.65)
    # Route Coaxial camera cleanly around right outer margin (x=98.2, never crosses SSB card!)
    draw_ortho_arrow(
        ax,
        [(23.0, 17.0), (24.6, 17.0), (24.6, 12.2), (98.2, 12.2), (98.2, 47.2), (97.3, 47.2)],
        color=CHARCOAL, lw=1.35, ls="--",
    )

    # Bottom bar
    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.4,
        _t(
            lang,
            "整机指标：1–4 GiB DDR · 5–15 W（IoT 巡检 10–200 µW）· IP54/IP67 · SPL ±1.5 dB · BTU/FAN-01；\n排雷：防变频器共模干扰串入 PDM 刷出中心假亮斑；内置 40 kHz 自检源校正油雾覆膜 4–8 dB 衰减。",
            "Specs: 1–4 GiB DDR · 5–15 W (IoT 10–200 µW) · IP54/67 · ±1.5 dB SPL · BTU/FAN-01;\nGuard against inverter EMI common-mode center hotspots; run 40 kHz self-check for oil-mist loss.",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig251: Scheme 8 Embodied Humanoid Robot / Drone Head Array Architecture
# ===========================================================================
def build_fig251(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 64.0
    fig, ax = _make_canvas(
        9.1,
        5.9,
        _t(
            lang,
            "工业方案 8：具身人形机器人与无人机头部阵列多模态闭环架构",
            "Scheme 8: Embodied Humanoid Robot & Drone Head Array Architecture",
        ),
        ylim=H,
        top_margin=0.915,
    )

    # Left: Head Hardware + XU316 Coprocessor
    draw_zone(
        ax, 1.0, 13.0, 29.8, 49.4,
        _t(lang, "① 头部阵列与 XU316", "1. Head Array & XU316"),
        color=BLUE, tint=TINT_BLUE, header_h=4.3,
    )
    draw_card(
        ax, 2.2, 41.2, 27.4, 15.2,
        _t(lang, "6–8 麦曲面 / 球阵 + Ref", "6–8 Mic Head Array + Ref"),
        _t(
            lang,
            "双层软硅胶浮置断传振\nAOP ≥ 135 dB · 标定 GHRTF\n机身 TTS 扬声器同源参考",
            "Silicone mount blocks vib\nAOP ≥ 135 dB · GHRTF cal.\nSync body TTS speaker Ref",
        ),
        color=BLUE,
    )
    draw_card(
        ax, 2.2, 24.4, 27.4, 13.4,
        _t(lang, "XMOS XU316 协处理器", "XMOS XU316 Coprocessor"),
        _t(
            lang,
            "6–8 路采样硬对齐\n本机 TTS 线性 AEC 前置剥离\n1 MiB SRAM 零抢占主控",
            "6–8ch hard-sync align\nPre-strips onboard TTS AEC\n1 MiB SRAM, zero host load",
        ),
        color=GREEN,
    )
    draw_pill(
        ax, 2.2, 14.8, 27.4, 6.8,
        _t(lang, "PTPv2 / PPS 同步 (±0.1 ms)\n音频 · IMU · 舵机 · 双目同钟", "PTPv2 / PPS Sync (±0.1 ms)\nAudio · IMU · Joints · Stereo"),
        color=PURPLE, tint=TINT_PURPLE, text_color=PURPLE, fs=FS_FOOT,
    )
    draw_arrow(ax, (15.9, 41.2), (15.9, 38.0), color=BLUE, lw=1.65)
    draw_arrow(ax, (15.9, 24.4), (15.9, 21.8), color=PURPLE, lw=1.45, ls="--")

    # Right: Jetson Orin ROS 2 Isolated RT Core (concise header)
    draw_zone(
        ax, 33.0, 13.0, 66.0, 49.4,
        _t(
            lang,
            "② Jetson Orin ROS 2 隔离实时核（零抢占 VLA/SLAM · <250 MMAC/s）",
            "2. Jetson Orin ROS 2 Isolated RT Core (Zero VLA / SLAM Preemption)",
        ),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.3,
    )

    draw_card(
        ax, 34.2, 45.0, 19.0, 11.2,
        _t(lang, "本体运动学状态", "Proprioception"),
        _t(lang, "ROS 舵机关节转速\n散热风扇 PWM 转速", "ROS joint states RPM\nFan PWM speed"),
        color=AMBER, accent_bar=False,
    )
    draw_card(
        ax, 34.2, 30.6, 19.0, 11.2,
        _t(lang, "头部 IMU 四元数", "Head IMU Quat."),
        _t(lang, "头壳偏航俯仰姿态\n迈步 Z 轴冲击检测", "Head yaw/pitch pose\nFootstep Z impulse"),
        color=AMBER, accent_bar=False,
    )
    draw_card(
        ax, 34.2, 16.2, 19.0, 11.2,
        _t(lang, "双目唇动 ROI", "Stereo Lip ROI"),
        _t(lang, "视觉锁定说话人脸\n与音频 ±0.1 ms 对齐", "Visual face/lip ROI\n±0.1 ms PTP align"),
        color=AMBER, accent_bar=False,
    )

    draw_card(
        ax, 56.6, 44.2, 24.8, 12.4,
        _t(lang, "时变 SCM 自噪抑制", "Time-Varying SCM"),
        _t(lang, "对抗 -15～-25 dB 舵机/旋翼\n先验基协方差 + 盲 SPP (G14)", "Beats -15 to -25 dB ego-noise\nPrior cov + blind SPP (G14)"),
        color=RED,
    )
    draw_card(
        ax, 56.6, 29.6, 24.8, 12.4,
        _t(lang, "ODAS DOA + IMU 旋回", "ODAS + IMU Rotate"),
        _t(lang, "阵系实时旋回世界系 (90°/s)\n步态冲击 ±15 ms 瞬态门控", "Body $\\rightarrow$ World (90°/s)\n±15 ms footstep gate"),
        color=BLUE,
    )
    draw_card(
        ax, 56.6, 15.0, 24.8, 12.4,
        _t(lang, "Falcon AV-TSE + 轻 SE", "Falcon AV-TSE + SE"),
        _t(lang, "主动转头对准目标声源\n跟踪 MVDR / 0.5M 因果提取", "Active head turn to target\nMVDR / 0.5M causal AV-TSE"),
        color=GREEN,
    )

    draw_card(
        ax, 84.0, 23.4, 13.8, 24.6,
        _t(lang, "多模态输出", "Multimodal Out"),
        _t(lang, "净语音流\n+ 世界方位\n\n直供端/云\nVLA 大模型", "Clean Audio\n+ World DOA\n\nFeeds Edge/\nCloud VLA"),
        color=GREEN, tint=TINT_GREEN,
    )

    # Audio path from XU316 cleanly enters below ROS 2 header (at y=57.2)
    draw_ortho_arrow(ax, [(29.6, 31.1), (31.8, 31.1), (31.8, 57.3), (69.0, 57.3), (69.0, 56.8)], color=BLUE, lw=1.6)
    draw_arrow(ax, (53.2, 50.6), (56.4, 50.6), color=AMBER, lw=1.55)
    draw_arrow(ax, (53.2, 36.0), (56.4, 36.0), color=AMBER, lw=1.55)
    draw_arrow(ax, (53.2, 21.4), (56.4, 21.4), color=AMBER, lw=1.55)
    draw_arrow(ax, (69.0, 44.2), (69.0, 42.2), color=CHARCOAL, lw=1.55)
    draw_arrow(ax, (69.0, 29.6), (69.0, 27.6), color=CHARCOAL, lw=1.55)
    draw_ortho_arrow(ax, [(81.4, 35.8), (82.8, 35.8), (82.8, 38.0), (83.8, 38.0)], color=BLUE, lw=1.55)
    draw_ortho_arrow(ax, [(81.4, 21.2), (82.8, 21.2), (82.8, 32.0), (83.8, 32.0)], color=GREEN, lw=1.6)

    draw_pill(
        ax, 1.0, 1.2, 98.0, 9.4,
        _t(
            lang,
            "红线与实测：音频前端 15–30 ms · 惯性 DOA <50 ms（MAE ≤ 5°–8°）· 1–3 W · DREGON / RoboHEARD；\n关键教训：静态冻结协方差在旋翼漂移下仅抑噪 -0.05 dB，时变跟踪恢复持续压噪；漏接 IMU 则转头丢轨。",
            "Targets & Proof: Frontend 15–30 ms · Inertial DOA <50 ms (MAE ≤ 5°–8°) · 1–3 W · DREGON / RoboHEARD;\nLesson: Static noise cov fails (-0.05 dB) under rotor drift; time-varying SCM + IMU rotation prevent track loss.",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_FOOT, bold=False,
    )
    return fig


# ===========================================================================
# fig252: Scheme 9 Full-Duplex Native Speech LLM Real-Time Frontend
# ===========================================================================
def build_fig252(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 66.0
    fig, ax = _make_canvas(
        9.1,
        6.05,
        _t(
            lang,
            "工业方案 9：全双工原生语音大模型（Speech LLM）三级实时前端架构",
            "Scheme 9: Full-Duplex Native Speech LLM 3-Level Real-Time Frontend",
        ),
        ylim=H,
        top_margin=0.92,
    )

    # Top dedicated sideband corridor sits at y=58.2..64.0, cleanly ABOVE all 4 zones (y=23.6..57.8)!
    draw_zone(
        ax, 1.0, 23.6, 18.8, 34.2,
        _t(lang, "端侧硬件闭环", "Edge HW Loop"),
        color=BLUE, tint=TINT_BLUE, header_h=4.0,
    )
    draw_card(
        ax, 2.0, 40.2, 16.8, 12.6,
        _t(lang, "4–6 麦环/线阵", "4–6 Mic Array"),
        _t(lang, "AOP ≥ 130 dB\n硅胶隔振背腔\nERL ≥ 6–15 dB", "AOP ≥ 130 dB\nIsolated cavity\nERL ≥ 6–15 dB"),
        color=BLUE,
    )
    draw_card(
        ax, 2.0, 25.2, 16.8, 12.6,
        _t(lang, "扬声器硬件 Ref", "HW Spk Ref"),
        _t(lang, "零 OS 缓冲漂移\n输出远端激活\n与回声功率", "Zero OS jitter\nExports far-end\nactivity & echo"),
        color=AMBER,
    )

    # Level 1
    draw_zone(
        ax, 21.6, 23.6, 23.8, 34.2,
        _t(lang, "Level 1 · 线性保真前端", "Level 1 · Linear Fidelity"),
        color=BLUE, tint=TINT_BLUE, header_h=4.0,
    )
    draw_card(
        ax, 22.6, 40.2, 21.8, 12.6,
        _t(lang, "同源 AEC3 + 气泡波束", "Sync AEC3 + Beam"),
        _t(lang, "4 ms 块 · 160 ms 尾长\n扇区/气泡波束\n严控非线性保真", "4 ms blk · 160 ms tail\nSector / Bubble beam\nLinear-first fidelity"),
        color=BLUE,
    )
    draw_card(
        ax, 22.6, 25.2, 21.8, 12.6,
        _t(lang, "OA 观测加回保词元", "OA Floor (0.10–0.16)"),
        _t(lang, "地板 α = 0.10–0.16\n保清辅音与呼吸副语言\n护 Mimi / EnCodec 词元", "Floor α = 0.10–0.16\nKeeps breath & onsets\nGuards Mimi/EnCodec"),
        color=GREEN,
    )
    draw_arrow(ax, (33.5, 40.2), (33.5, 38.0), color=BLUE, lw=1.55)

    # Level 2
    draw_zone(
        ax, 47.2, 23.6, 17.8, 34.2,
        _t(lang, "Level 2 · 声学端点", "Level 2 · VAD"),
        color=GREEN, tint=TINT_GREEN, header_h=4.0,
    )
    draw_card(
        ax, 48.2, 33.4, 15.8, 19.4,
        "TEN-VAD",
        _t(lang, "轻量 306 KiB\nRTF < 0.015\n\n10 帧滞后保持\n防词尾截断", "Tiny 306 KiB\nRTF < 0.015\n\n10-frame hold\nNo tail clip"),
        color=GREEN,
    )
    draw_pill(
        ax, 48.2, 25.2, 15.8, 6.2,
        _t(lang, "前端总延迟\n22–36 ms", "Frontend Delay\n22–36 ms"),
        color=CHARCOAL, tint=AXES_BG, text_color=INK, fs=FS_FOOT,
    )

    # Level 3 (concise header so zero right overflow)
    draw_zone(
        ax, 66.8, 23.6, 32.2, 34.2,
        _t(lang, "Level 3 · Echo Guard + 回合", "Level 3 · Echo Guard & Turn"),
        color=PURPLE, tint=TINT_PURPLE, header_h=4.0,
    )
    draw_card(
        ax, 68.0, 41.2, 29.8, 11.6,
        _t(lang, "Echo Guard + Smart Turn", "Echo Guard + Smart Turn"),
        _t(lang, "播音期动态提阈 + 残余回声/空间核验\n120–200 ms 确认 · 区分附和与抢话", "Dynamic thresh + echo/spatial check\n120–200 ms confirm · Keep vs Yield"),
        color=PURPLE,
    )
    draw_card(
        ax, 68.0, 25.2, 13.8, 13.6,
        _t(lang, "Keep 不打断", "Keep"),
        _t(lang, "“嗯/好的”\n咳嗽/笑声\n保持播音", "Backchannel\nCough/Laugh\nKeep playing"),
        color=AMBER, tint=TINT_AMBER, accent_bar=False,
    )
    draw_card(
        ax, 83.4, 25.2, 14.4, 13.6,
        _t(lang, "Yield 秒止音", "Yield (<20 ms)"),
        _t(lang, "<20 ms 清环缓\n发 cancel\n切用户抢话", "Flush ring\nSend cancel\nTake floor"),
        color=RED, tint=TINT_RED, accent_bar=False,
    )
    draw_arrow(ax, (74.9, 41.2), (74.9, 39.0), color=AMBER, lw=1.6)
    draw_arrow(ax, (90.6, 41.2), (90.6, 39.0), color=RED, lw=1.6)

    # Horizontal links
    draw_arrow(ax, (18.8, 46.5), (22.4, 46.5), color=BLUE, lw=1.65)
    draw_ortho_arrow(ax, [(18.8, 31.5), (20.6, 31.5), (20.6, 43.4), (22.4, 43.4)], color=AMBER, lw=1.55)
    draw_ortho_arrow(ax, [(44.4, 31.5), (46.0, 31.5), (46.0, 43.0), (48.0, 43.0)], color=GREEN, lw=1.65)
    draw_arrow(ax, (64.0, 46.5), (67.8, 46.5), color=PURPLE, lw=1.65)

    # Top dedicated corridor arrow (y=61.4, exits Level 1 through inter-zone gap x=46.3, enters Level 3 at right clear margin x=96.2)
    draw_ortho_arrow(
        ax,
        [(44.4, 50.6), (46.3, 50.6), (46.3, 61.4), (96.2, 61.4), (96.2, 53.0)],
        color=AMBER, lw=1.45, ls="--",
        label=_t(lang, "远端激活 + 残余回声功率（防笑声自打断）", "Far-End Activity + Residual Echo Power"),
        label_xy=(71.2, 61.4), label_fill=TINT_AMBER, label_fs=FS_EDGE,
    )

    # Bottom Cloud / Edge Full-Duplex Speech LLM Bus (concise header left, TTFA badge right -> clean corridor at x=26!)
    draw_zone(
        ax, 1.0, 1.2, 98.0, 19.6,
        _t(lang, "全双工云边闭环", "Full-Duplex Loop"),
        color=CHARCOAL, tint=TINT_NEUTRAL, header_h=4.0,
    )
    ax.text(
        97.4,
        18.8,
        _t(lang, "口到口 TTFA 200–350 ms · 1 h 自打断归零", "TTFA 200–350 ms · 0 Self-Barge/hr"),
        ha="right",
        va="center",
        fontsize=FS_FOOT,
        fontweight="bold",
        color=MUTED,
        zorder=2.5,
    )
    draw_card(
        ax, 2.2, 2.8, 30.8, 12.6,
        _t(lang, "WebRTC UDP 实时流", "WebRTC UDP Stream"),
        _t(lang, "Opus 20 ms 帧 + PLC / FEC\n避 TCP 队头阻塞 · 低抖动", "Opus 20 ms + PLC / FEC\nAvoids TCP head-of-line"),
        color=BLUE, accent_bar=False,
    )
    draw_card(
        ax, 35.8, 2.8, 31.0, 12.6,
        _t(lang, "原生全双工 Speech LLM", "Native Speech LLM"),
        _t(lang, "Moshi / Qwen3-Omni / StepAudio 3\n双轨并发：边听插话边播报", "Moshi / Qwen3-Omni / StepAudio 3\nConcurrent listen & reply"),
        color=PURPLE, accent_bar=False,
    )
    draw_card(
        ax, 69.6, 2.8, 28.2, 12.6,
        "Full-Duplex-Bench v1/v1.5",
        _t(lang, "Stop Latency · TTFA · Yield/Keep\n端侧 <100 MiB · 0.3–1.5 W (G15)", "Stop Latency · TTFA · Yield/Keep\nEdge <100 MiB · 0.3–1.5 W (G15)"),
        color=GREEN, accent_bar=False,
    )
    draw_arrow(ax, (33.0, 9.1), (35.6, 9.1), color=PURPLE, lw=1.65, style="<|-|>")
    draw_arrow(ax, (66.8, 9.1), (69.4, 9.1), color=GREEN, lw=1.55)

    # Clean vertical feeds into WebRTC (x=27.0) and Speech LLM (x=51.3), both strictly in open header corridor!
    draw_ortho_arrow(
        ax,
        [(33.5, 25.2), (33.5, 22.1), (27.0, 22.1), (27.0, 15.6)],
        color=BLUE, lw=1.6,
    )
    draw_ortho_arrow(
        ax,
        [(90.6, 25.2), (90.6, 22.1), (51.3, 22.1), (51.3, 15.6)],
        color=RED, lw=1.55, ls="--",
    )
    return fig


# ===========================================================================
# fig253: Master 6-Gate Physical Selection Decision Tree -> Schemes 1–9
# ===========================================================================
def build_fig253(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    H = 74.0
    fig, ax = _make_canvas(
        9.2,
        6.85,
        _t(
            lang,
            "全书压轴：九大工业终端六关物理选型总决策树",
            "Master Six-Gate Physical Selection Decision Tree for Nine Terminals",
        ),
        ylim=H,
        top_margin=0.925,
    )

    # Top input banner
    draw_pill(
        ax, 12.0, 68.0, 76.0, 4.8,
        _t(
            lang,
            "立项六问输入：覆盖几何 · 采样率 · 延迟红线 · 功耗预算 · 干扰谱 · 认证条款",
            "Brief Inputs: Geometry · Sample Rate · Latency · Power · Noise · Certs",
        ),
        color=CHARCOAL, tint=TINT_NEUTRAL, text_color=INK, fs=FS_CARD_T,
    )

    # Slightly narrower left gate column so middle algorithm column gets generous 40.0 width!
    gx = 1.2
    gw = 33.4
    g_cx = gx + gw * 0.5  # 17.9
    mx = 42.6
    mw = 39.2
    bx = 83.6
    bw = 15.2

    # -------- GATE 1: Clock Sync --------
    draw_card(
        ax, gx, 58.8, gw, 6.4,
        _t(lang, "关 1 · 跨晶振异步采集？", "Gate 1 · Cross-XO Async?"),
        color=BLUE, tint=TINT_BLUE, accent_bar=False, title_fs=FS_CARD_T,
    )
    draw_arrow(ax, (g_cx, 68.0), (g_cx, 65.4), color=CHARCOAL, lw=1.6)
    draw_card(
        ax, mx, 58.8, 56.2, 6.4,
        _t(lang, "前置硬件同钟 或 DWACD + 3 阶 Farrow ASRC 消 SRO 后汇入", "Add HW Sync or DWACD + Farrow ASRC, Then Rejoin Spine"),
        color=AMBER, tint=TINT_AMBER, accent_bar=False, title_fs=FS_CARD_B,
    )
    draw_arrow(
        ax, (gx + gw, 62.0), (mx - 0.2, 62.0),
        color=AMBER, lw=1.55,
        label=_t(lang, "是", "Yes"), label_xy=(38.6, 62.0), label_fs=FS_EDGE,
    )
    draw_ortho_arrow(
        ax, [(70.7, 58.8), (70.7, 56.8), (g_cx + 0.6, 56.8)],
        color=AMBER, lw=1.35, ls="--",
    )

    # -------- GATE 2: Ultrasound / Imaging --------
    draw_card(
        ax, gx, 49.0, gw, 6.4,
        _t(lang, "关 2 · 非语音超声成像？", "Gate 2 · Ultrasound Imaging?"),
        color=BLUE, tint=TINT_BLUE, accent_bar=False, title_fs=FS_CARD_T,
    )
    draw_arrow(
        ax, (g_cx, 58.8), (g_cx, 55.6),
        color=CHARCOAL, lw=1.6,
        label=_t(lang, "否", "No"), label_xy=(g_cx - 3.6, 57.2), label_fs=FS_EDGE,
    )
    draw_card(
        ax, mx, 49.0, mw, 6.4,
        _t(lang, "64–128 螺旋阵 + FPGA CSM + CLEAN-SC", "64–128 Spiral + FPGA CSM + CLEAN-SC"),
        color=PURPLE, tint=TINT_PURPLE, accent_bar=False, title_fs=FS_CARD_B,
    )
    draw_pill(
        ax, bx, 49.4, bw, 5.6,
        _t(lang, "方案 7 声学相机", "Sch. 7 Camera"),
        color=PURPLE, tint=PURPLE, text_color="#FFFFFF", fs=FS_FOOT,
    )
    draw_arrow(
        ax, (gx + gw, 52.2), (mx - 0.2, 52.2),
        color=PURPLE, lw=1.55,
        label=_t(lang, "是", "Yes"), label_xy=(38.6, 52.2), label_fs=FS_EDGE,
    )
    draw_arrow(ax, (mx + mw, 52.2), (bx - 0.2, 52.2), color=PURPLE, lw=1.55)

    # -------- GATE 3: Ultra-Low Latency <= 5-8 ms --------
    draw_card(
        ax, gx, 37.6, gw, 7.6,
        _t(lang, "关 3 · 群延迟 ≤ 5–8 ms？", "Gate 3 · Delay ≤ 5–8 ms?"),
        _t(lang, "耳道通气孔 / 通透漏声", "Open-vent / ear leakage"),
        color=GREEN, tint=TINT_GREEN, accent_bar=False,
    )
    draw_arrow(
        ax, (g_cx, 49.0), (g_cx, 45.4),
        color=CHARCOAL, lw=1.6,
        label=_t(lang, "否", "No"), label_xy=(g_cx - 3.6, 47.2), label_fs=FS_EDGE,
    )
    draw_card(
        ax, mx, 42.0, mw, 5.2,
        _t(lang, "短窗 WOLA + AFC + BLCMV / BMWF-IC", "Short WOLA + AFC + BLCMV / BMWF-IC"),
        color=GREEN, tint=AXES_BG, accent_bar=False, title_fs=FS_CARD_B,
    )
    draw_pill(
        ax, bx, 42.0, bw, 5.2,
        _t(lang, "方案 6 助听器", "Sch. 6 Aid"),
        color=GREEN, tint=GREEN, text_color="#FFFFFF", fs=FS_FOOT,
    )
    draw_card(
        ax, mx, 35.6, mw, 5.2,
        _t(lang, "混合 ANC (<0.1 ms) + EBEN / TRAMBA", "HW ANC (<0.1 ms) + EBEN / TRAMBA"),
        color=PURPLE, tint=AXES_BG, accent_bar=False, title_fs=FS_CARD_B,
    )
    draw_pill(
        ax, bx, 35.6, bw, 5.2,
        _t(lang, "方案 4 TWS耳机", "Sch. 4 TWS"),
        color=PURPLE, tint=PURPLE, text_color="#FFFFFF", fs=FS_FOOT,
    )
    draw_ortho_arrow(
        ax, [(gx + gw, 42.8), (40.4, 42.8), (40.4, 44.6), (mx - 0.2, 44.6)],
        color=GREEN, lw=1.55,
        label=_t(lang, "是", "Yes"), label_xy=(37.8, 42.8), label_fs=FS_EDGE,
    )
    draw_ortho_arrow(
        ax, [(40.4, 42.8), (40.4, 38.2), (mx - 0.2, 38.2)],
        color=PURPLE, lw=1.5,
    )
    draw_arrow(ax, (mx + mw, 44.6), (bx - 0.2, 44.6), color=GREEN, lw=1.5)
    draw_arrow(ax, (mx + mw, 38.2), (bx - 0.2, 38.2), color=PURPLE, lw=1.5)

    # -------- GATE 4: Strong Echo / Self-Noise Morphology --------
    draw_card(
        ax, gx, 21.8, gw, 11.8,
        _t(lang, "关 4 · 强回声或极端自噪？", "Gate 4 · Echo / Ego-Noise?"),
        _t(lang, "先多路同源 PBFDAF / AEC3\n再按终端形态四路直达", "Run multi-ch sync AEC3\nBranch by terminal class"),
        color=RED, tint=TINT_RED, accent_bar=False,
    )
    draw_arrow(
        ax, (g_cx, 37.6), (g_cx, 33.8),
        color=CHARCOAL, lw=1.6,
        label=_t(lang, "否", "No"), label_xy=(g_cx - 3.6, 35.7), label_fs=FS_EDGE,
    )

    g4_rows = [
        (29.6, BLUE, _t(lang, "全双工 LLM：AEC3 + OA + TEN-VAD + Turn", "Speech LLM: AEC3 + OA + TEN-VAD + Turn"), _t(lang, "方案 9 大模型", "Sch. 9 LLM")),
        (24.0, RED, _t(lang, "机器人/无人机 (-20 dB)：IMU + 时变 SCM", "Robot/Drone (-20 dB): IMU + TV-SCM"), _t(lang, "方案 8 机器人", "Sch. 8 Robot")),
        (18.4, AMBER, _t(lang, "车厢多音区 / ICC (<15 ms)：A²B + GSC", "Auto Cabin / ICC (<15 ms): A²B + GSC"), _t(lang, "方案 3 车载", "Sch. 3 Auto")),
        (12.8, GREEN, _t(lang, "音箱强音乐 / 眼镜 -5 dB：扇区 / 气泡", "Speaker / Glasses (-5 dB): Sector / Bubble"), _t(lang, "方案 1 / 方案 5", "Sch. 1 / 5")),
    ]
    for ry, rcol, rtxt, rbadge in g4_rows:
        draw_card(
            ax, mx, ry, mw, 4.6,
            rtxt, color=rcol, tint=AXES_BG, accent_bar=False, title_fs=FS_CARD_B,
        )
        draw_pill(
            ax, bx, ry, bw, 4.6,
            rbadge, color=rcol, tint=rcol, text_color="#FFFFFF", fs=FS_FOOT,
        )
        draw_ortho_arrow(ax, [(40.4, 27.6), (40.4, ry + 2.3), (mx - 0.2, ry + 2.3)], color=rcol, lw=1.45)
        draw_arrow(ax, (mx + mw, ry + 2.3), (bx - 0.2, ry + 2.3), color=rcol, lw=1.45)

    draw_arrow(
        ax, (gx + gw, 27.6), (40.4, 27.6),
        color=RED, lw=1.6, style="-",
        label=_t(lang, "是", "Yes"), label_xy=(37.5, 27.6), label_fs=FS_EDGE,
    )

    # -------- GATE 5: Reverberation WPE Ablation --------
    draw_card(
        ax, gx, 11.4, gw, 6.8,
        _t(lang, "关 5 · T60 > 0.5 s 且 WPE 有效？", "Gate 5 · T60 > 0.5 s & WPE?"),
        _t(lang, "是 → RLS-WPE · 否 → 直通跳过", "Yes $\\rightarrow$ WPE · No $\\rightarrow$ Bypass"),
        color=AMBER, tint=TINT_AMBER, accent_bar=False,
    )
    draw_arrow(
        ax, (g_cx, 21.8), (g_cx, 18.4),
        color=CHARCOAL, lw=1.6,
        label=_t(lang, "远场/AEC后", "Far/Post"), label_xy=(g_cx - 6.6, 20.1), label_fs=FS_EDGE,
    )

    # -------- GATE 6: Multi-Talker Output Slot --------
    draw_card(
        ax, gx, 1.4, gw, 7.2,
        _t(lang, "关 6 · 多人重叠与输出槽？", "Gate 6 · Overlap & Slots?"),
        _t(lang, "全员分轨 / 指定目标 / 单路主讲", "All-Split / Single-TSE / Main"),
        color=CHARCOAL, tint=TINT_NEUTRAL, accent_bar=False,
    )
    draw_arrow(ax, (g_cx, 11.4), (g_cx, 8.8), color=CHARCOAL, lw=1.6)

    g6_rows = [
        (6.4, BLUE, _t(lang, "全员分轨 → GSS / CSS + DiariZen 日志", "All-Split $\\rightarrow$ GSS / CSS + DiariZen"), _t(lang, "方案 2 会议条", "Sch. 2 Bar")),
        (1.2, GREEN, _t(lang, "单目标 / 单主讲 → 气泡 TSE 或 MVDR", "TSE / Single $\\rightarrow$ Bubble TSE / MVDR"), _t(lang, "方案 1/2/5/8", "Sch. 1/2/5/8")),
    ]
    for ry, rcol, rtxt, rbadge in g6_rows:
        draw_card(
            ax, mx, ry, mw, 4.4,
            rtxt, color=rcol, tint=AXES_BG, accent_bar=False, title_fs=FS_CARD_B,
        )
        draw_pill(
            ax, bx, ry, bw, 4.4,
            rbadge, color=rcol, tint=rcol, text_color="#FFFFFF", fs=FS_FOOT,
        )
        draw_ortho_arrow(ax, [(40.4, 5.0), (40.4, ry + 2.2), (mx - 0.2, ry + 2.2)], color=rcol, lw=1.5)
        draw_arrow(ax, (mx + mw, ry + 2.2), (bx - 0.2, ry + 2.2), color=rcol, lw=1.5)
    draw_arrow(ax, (gx + gw, 5.0), (40.4, 5.0), color=CHARCOAL, lw=1.55, style="-")

    return fig


# ===========================================================================
# Registry exports
# ===========================================================================
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig243_hw_bus_spsc_farrow_sro_flow.png": build_fig243,
    "fig244_real_onnx_w8a16_ort_deploy_flow.png": build_fig244,
    "fig245_bad_mic_hysteresis_selfheal_flow.png": build_fig245,
    "fig246_scheme1_2_speaker_confbar_arch.png": build_fig246,
    "fig247_scheme3_automotive_multizone_arch.png": build_fig247,
    "fig248_scheme4_5_tws_aiglasses_arch.png": build_fig248,
    "fig249_scheme6_hearing_aid_nfmi_arch.png": build_fig249,
    "fig250_scheme7_acoustic_camera_fpga_arch.png": build_fig250,
    "fig251_scheme8_humanoid_robot_head_arch.png": build_fig251,
    "fig252_scheme9_fullduplex_speech_llm_arch.png": build_fig252,
    "fig253_nine_schemes_master_decision_tree.png": build_fig253,
}

FIGURE_FILENAMES: tuple[str, ...] = tuple(FIGURE_BUILDERS.keys())
QUANTIZE_MAP: dict[str, bool] = {fn: True for fn in FIGURE_FILENAMES}


# ===========================================================================
# Provenance, hygiene, generation & read-only verification CLI
# ===========================================================================
def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_v3_metadata(filename: str, lang: str) -> dict[str, str]:
    self_path = Path(__file__).resolve()
    plot_style_path = ROOT / "scripts/plot_style.py"
    inputs = {
        SOURCE_SCRIPT_REL: _sha256_file(self_path),
        "scripts/plot_style.py": _sha256_file(plot_style_path),
    }
    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": SOURCE_SCRIPT_REL,
        "SourceScriptDigest": _sha256_file(self_path),
        "Language": lang,
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def _strip_all_figure_prefixes(fig: matplotlib.figure.Figure) -> None:
    suptitle_obj = getattr(fig, "_suptitle", None)
    if suptitle_obj is not None and suptitle_obj.get_text():
        cleaned = strip_figure_prefix(suptitle_obj.get_text())
        if cleaned != suptitle_obj.get_text():
            suptitle_obj.set_text(cleaned)


def check_english_text_purity(fig: matplotlib.figure.Figure) -> list[str]:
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
        if _CJK_OR_FULLWIDTH_RE.search(txt):
            offenders.append(" ".join(txt.split()))
    return offenders


def check_text_markup_hygiene(fig: matplotlib.figure.Figure, lang: str) -> list[str]:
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
        bare_hits = _BARE_SUB_SUP_RE.findall(plain)
        if bare_hits:
            offenders.append(f"bare sub/sup {bare_hits} in {compact!r}")
        if "->" in txt:
            offenders.append(f"raw ASCII arrow in {compact!r}")
        if lang == "zh":
            if "~" in plain:
                offenders.append(f"ASCII '~' in zh text {compact!r}")
            elif _ZH_MATH_SIM_RANGE_RE.search(txt):
                offenders.append(f"numeric '\\sim' range in zh text {compact!r}")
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
    tokens: list[str] = []
    for item in items:
        for tok in str(item).split(","):
            tok = tok.strip()
            if tok:
                tokens.append(tok)
    return tokens or None


def _matches_filter(filename: str, only_filters: list[str] | None) -> bool:
    if not only_filters:
        return True
    stem = Path(filename).stem
    for tok in only_filters:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
        if not _FIG_NUM_TOKEN_RE.match(tok) and filename.startswith(tok):
            return True
    return False


def generate_figures(
    *,
    langs: tuple[str, ...],
    only_filters: list[str] | None = None,
    strict: bool = True,
) -> int:
    failures: list[str] = []
    generated = 0
    total_bytes = 0

    for lang in langs:
        apply_book_style(lang=lang)
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)

        for name, builder in FIGURE_BUILDERS.items():
            if not _matches_filter(name, only_filters):
                continue

            fig = builder(lang)
            _strip_all_figure_prefixes(fig)
            fig.patch.set_facecolor(PAPER_BG)

            issues = check_figure_text_collisions(
                fig,
                strict_gates=True,
                a4_width_in=A4_TEXT_WIDTH_IN,
                min_a4_pt=MIN_A4_PT,
                min_font_pt=MIN_RAW_PT,
            )
            cjk_hits = check_english_text_purity(fig) if lang == "en" else []
            hygiene_hits = check_text_markup_hygiene(fig, lang)

            meta = build_v3_metadata(name, lang)
            dest = out_dir / name
            try:
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=QUANTIZE_MAP.get(name, True),
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=0.06,
                    facecolor=PAPER_BG,
                    close=True,
                    strict_layout=(len(issues) == 0),
                )
            except FigureLayoutError as exc:
                failures.append(f"{out_dir.name}/{name}: {exc}")
                plt.close(fig)
                print(f"{out_dir.name}/{name:48s} [SAVE FAIL] {exc}")
                continue

            os.chmod(dest, 0o644)
            fsize = dest.stat().st_size
            size_kib = fsize / 1024.0
            total_bytes += fsize
            generated += 1

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
            width_in = px_w / float(DPI)

            tags: list[str] = []
            if issues:
                tags.append(f"GATES={len(issues)}")
                for item in issues:
                    failures.append(
                        f"{out_dir.name}/{name} [{item.get('gate', 'BASE')}/{item['kind']}]: {item['detail']}"
                    )
            if cjk_hits:
                tags.append(f"CJK={len(cjk_hits)}")
                failures.append(f"{out_dir.name}/{name} [CJK]: {cjk_hits}")
            if hygiene_hits:
                tags.append(f"HYGIENE={len(hygiene_hits)}")
                failures.append(f"{out_dir.name}/{name} [HYGIENE]: {hygiene_hits}")
            if not (TARGET_MIN_WIDTH_IN - 0.05 <= width_in <= TARGET_MAX_WIDTH_IN + 0.05):
                tags.append(f"WIDTH={width_in:.2f}in")
                failures.append(
                    f"{out_dir.name}/{name}: width {width_in:.2f} in outside [{TARGET_MIN_WIDTH_IN}, {TARGET_MAX_WIDTH_IN}] in"
                )
            if size_kib > MAX_SIZE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB")
                failures.append(
                    f"{out_dir.name}/{name}: {size_kib:.1f} KiB exceeds {MAX_SIZE_KIB:.0f} KiB"
                )

            tag_str = f"  [{', '.join(tags)}]" if tags else "  [OK]"
            print(
                f"{out_dir.name}/{name:48s} {size_kib:6.1f} KiB  {mode:2s}  "
                f"{px_w}x{px_h} ({width_in:.2f}in){tag_str}"
            )

    print(
        f"\n[v3_flowcharts_part3] Generated {generated} PNG(s), "
        f"total {total_bytes / 1024.0:.1f} KiB, failures={len(failures)}."
    )
    if failures:
        print("\n[FAILURE DETAILS]")
        for f in failures:
            print(f"  - {f}")
        return 1 if strict else 0
    return 0


def verify_existing_figures(
    *,
    langs: tuple[str, ...],
    only_filters: list[str] | None = None,
) -> int:
    self_path = Path(__file__).resolve()
    expected_sha = _sha256_file(self_path)
    plot_style_sha = _sha256_file(ROOT / "scripts/plot_style.py")
    checked = 0
    total_bytes = 0
    errors: list[str] = []

    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for name in FIGURE_FILENAMES:
            if not _matches_filter(name, only_filters):
                continue
            dest = out_dir / name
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
                errors.append(f"{rel}: {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB")

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
                info = dict(img.info)
                dpi_val = info.get("dpi")

            if mode != "P":
                errors.append(f"{rel}: expected 256-color mode 'P', got {mode!r}")

            if not dpi_val or abs(float(dpi_val[0]) - DPI) > 1.0:
                errors.append(f"{rel}: expected DPI~{DPI}, got {dpi_val!r}")
            else:
                width_in = px_w / float(dpi_val[0])
                if width_in > MAX_FIGURE_WIDTH + 1e-6:
                    errors.append(f"{rel}: width {width_in:.2f} in > {MAX_FIGURE_WIDTH:.2f} in")
                if not (TARGET_MIN_WIDTH_IN - 0.05 <= width_in <= TARGET_MAX_WIDTH_IN + 0.05):
                    errors.append(
                        f"{rel}: width {width_in:.2f} in outside [{TARGET_MIN_WIDTH_IN}, {TARGET_MAX_WIDTH_IN}] in"
                    )

            if info.get("FigureFilename") != name:
                errors.append(f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})")
            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                errors.append(f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})")
            if info.get("SourceScriptDigest") != expected_sha:
                errors.append(f"{rel}: SourceScriptDigest stale or missing")
            if info.get("Language") != lang:
                errors.append(f"{rel}: Language mismatch ({info.get('Language')!r})")

            gen_raw = info.get("GeneratorInputs")
            if not gen_raw:
                errors.append(f"{rel}: GeneratorInputs missing")
            else:
                try:
                    gen = json.loads(gen_raw)
                    if gen.get(SOURCE_SCRIPT_REL) != expected_sha:
                        errors.append(f"{rel}: GeneratorInputs[{SOURCE_SCRIPT_REL}] stale")
                    if gen.get("scripts/plot_style.py") != plot_style_sha:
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
        description="Generate and verify v3 native bilingual vector flowcharts Part 3 (fig243–fig253)."
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language variant(s) to generate or verify (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter by figure prefix or filename (e.g. --only fig243,fig253).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification of existing PNG mode, DPI, width, size, and metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all registered figures and exit.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Do not exit non-zero on gate failures (for visual debugging).",
    )
    args = parser.parse_args(argv)

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0

    langs = _parse_langs(args.lang)
    only_tokens = _normalize_only(args.only)

    if args.check:
        return verify_existing_figures(langs=langs, only_filters=only_tokens)

    return generate_figures(
        langs=langs,
        only_filters=only_tokens,
        strict=not args.no_strict,
    )


if __name__ == "__main__":
    raise SystemExit(main())
