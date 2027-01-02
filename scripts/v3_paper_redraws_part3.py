# -*- coding: utf-8 -*-
"""v3.0 High-Resolution Faithful Paper Redraws — Part 3 (fig283–fig292).

Covers Chapters 10 and 12–15 with 10 native bilingual publication-grade
redrawn architecture & empirical figures:
  1. fig283_gtcrn_and_fastenhancer_arch.png
  2. fig284_urgent25_disc_vs_gen_pareto.png
  3. fig285_damas_fistanet_and_said_arch.png
  4. fig286_vararray_flexio_mntango_arch.png
  5. fig287_compressed_bss_rd_crlb.png
  6. fig288_bsm_imagls_and_sparo_arch.png
  7. fig289_eben_tramba_vibomni_arch.png
  8. fig290_sound_bubbles_and_falcon_arch.png
  9. fig291_diarizen_sortformer_dicow_arch.png
 10. fig292_fullduplex_speech_llm_interface.png

Quality & Publication Contract:
- Width 8.8–9.4 in, 200 DPI, deterministic 256-color indexed PNG (<= 180 KiB).
- Unified warm academic paper palette & helpers from ``scripts/plot_style.py``.
- Full Gate A–E layout validation via ``check_figure_text_collisions(..., strict_gates=True)``.
- Strict zero-CJK / zero-fullwidth enforcement for English figures.
- Standard PNG provenance metadata: ``SourceScript``, ``FigureFilename``,
  ``SourceScriptDigest``, ``GeneratorInputs``, ``Language``.

Usage (from repository root):
    .venv/bin/python scripts/v3_paper_redraws_part3.py --lang both
    .venv/bin/python scripts/v3_paper_redraws_part3.py --only fig283,fig287 --lang zh
    .venv/bin/python scripts/v3_paper_redraws_part3.py --check
    .venv/bin/python scripts/v3_paper_redraws_part3.py --list
"""
from __future__ import annotations

import argparse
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
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch
import matplotlib.pyplot as plt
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
        FS_SUP,
        GREEN,
        GRID,
        INK,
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
        FigureLayoutError,
        apply_book_style,
        check_figure_text_collisions,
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
        FS_SUP,
        GREEN,
        GRID,
        INK,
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
        FigureLayoutError,
        apply_book_style,
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Constants & validation patterns
# ---------------------------------------------------------------------------
DPI = 200
MAX_SIZE_KIB = 180.0
MIN_WIDTH_IN = 8.80
MAX_WIDTH_IN = 9.40
SOURCE_SCRIPT_REL = "scripts/v3_paper_redraws_part3.py"
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

# Safe readable font sizes at width ~9.2 in (10.0 * 6.5 / 9.25 = 7.03 >= 7.0 pt)
FS_BODY = 10.1
FS_CARD = 10.0
FS_HEAD = 10.7
FS_FOOT = 10.0

_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)
_MATH_SPAN_RE = re.compile(r"\$[^$]*\$")
_BARE_SUB_SUP_RE = re.compile(
    r"(?:[A-Za-z\u0370-\u03ff0-9]_(?:\{[^}]+\}|[A-Za-z0-9]+)"
    r"|[A-Za-z\u0370-\u03ff0-9\)]\^(?:\{[^}]+\}|-?[A-Za-z0-9]+)"
    r"|\{[A-Za-z0-9_]+\})"
)


# ---------------------------------------------------------------------------
# Shared lightweight drawing primitives
# ---------------------------------------------------------------------------
def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _arr(lang: str) -> str:
    """Right arrow glyph safe in both PingFang SC (zh) and Helvetica Neue (en)."""
    return "→" if lang == "zh" else r"$\rightarrow$"


def _up(lang: str) -> str:
    """Up arrow glyph safe in both zh and en fonts."""
    return "↑" if lang == "zh" else r"$\uparrow$"


def _clean_ax(ax: plt.Axes, grid: bool = True) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.tick_params(labelsize=FS_BODY, colors=MUTED)
    if grid:
        ax.grid(True, linestyle="--", linewidth=0.7, color=GRID, alpha=0.85)


def _draw_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    fc: str = TINT_BLUE,
    ec: str = BLUE,
    tc: str = INK,
    lw: float = 1.25,
    fs: float = FS_CARD,
    fw: str = "normal",
    radius: float = 0.14,
    zorder: float = 4.0,
    linespacing: float = 1.20,
    ha: str = "center",
    va: str = "center",
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=zorder,
    )
    ax.add_patch(patch)
    if text:
        tx = x + w * 0.5 if ha == "center" else (x + 0.12 if ha == "left" else x + w - 0.12)
        ty = y + h * 0.5 if va == "center" else (y + h - 0.12 if va == "top" else y + 0.12)
        ax.text(
            tx,
            ty,
            text,
            ha=ha,
            va=va,
            fontsize=fs,
            fontweight=fw,
            color=tc,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )
    return patch


def _draw_container(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str = "",
    *,
    fc: str = AXES_BG,
    ec: str = BORDER,
    title_color: str = INK,
    lw: float = 1.15,
    ls: str = "-",
    radius: float = 0.18,
    zorder: float = 1.0,
    title_x_pad: float = 0.18,
    title_y_pad: float = 0.20,
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    if title:
        ax.text(
            x + title_x_pad,
            y + h - title_y_pad,
            title,
            ha="left",
            va="top",
            fontsize=FS_HEAD,
            fontweight="semibold",
            color=title_color,
            zorder=zorder + 1.0,
        )
    return patch


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.45,
    ls: str = "-",
    style: str = "-|>",
    rad: float = 0.0,
    mutation_scale: float = 11.5,
    zorder: float = 6.0,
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


def _add_attribution(fig: matplotlib.figure.Figure, text: str, y: float = 0.012) -> None:
    fig.text(
        0.5,
        y,
        text,
        ha="center",
        va="bottom",
        fontsize=FS_FOOT,
        color=MUTED,
    )


def _light_pill(edge: str = BORDER, fill: str = PAPER_BG, pad: float = 0.24) -> dict[str, Any]:
    return {
        "boxstyle": f"round,pad={pad},rounding_size=0.18",
        "facecolor": fill,
        "edgecolor": edge,
        "linewidth": 0.95,
        "alpha": 0.96,
    }


# ===========================================================================
# 1. fig283: GTCRN (70.5 KiB cache) & faster-enhancer.c pure C11 + RTF (Ch10)
# ===========================================================================
def build_fig283(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig = plt.figure(figsize=(9.25, 6.25), dpi=DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        height_ratios=[1.16, 1.0],
        width_ratios=[1.25, 1.0],
        left=0.025,
        right=0.975,
        top=0.895,
        bottom=0.135,
        hspace=0.25,
        wspace=0.21,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "端侧超轻量流式增强架构：GTCRN 70.5 KiB 状态缓存与 faster-enhancer.c 实测",
            "Ultra-Light Streaming SE: GTCRN 70.5 KiB State Cache & faster-enhancer.c Runtime",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    # --- Top full-width panel (a): GTCRN streaming tensor & explicit cache map ---
    ax_top = fig.add_subplot(gs[0, :])
    ax_top.set_xlim(0.0, 10.0)
    ax_top.set_ylim(0.0, 4.35)
    ax_top.axis("off")

    _draw_container(
        ax_top,
        0.04,
        0.06,
        9.92,
        4.22,
        _t(
            lang,
            "(a) GTCRN 严格因果逐帧数据流与三组片内显式缓存（48.2K 参数 · 33.0 MMAC/s · 16 kHz）",
            "(a) GTCRN Strictly Causal Frame Flow & 3 On-Chip Caches (48.2K Params · 33.0 MMAC/s · 16 kHz)",
        ),
        fc=AXES_BG,
        ec=BORDER,
        title_color=BLUE,
        title_y_pad=0.16,
    )

    y_main = 2.26
    h_main = 1.24
    nodes = [
        (
            0.20,
            1.42,
            _t(lang, "实数 STFT 帧\n[1, 257, 1, 2]\n2,056 B", "Real STFT\n[1, 257, 1, 2]\n2,056 B"),
            TINT_NEUTRAL,
            CHARCOAL,
        ),
        (
            1.86,
            1.50,
            _t(lang, f"ERB (257{ar}129)\n+ SFE 3 邻频\n压缩展开", f"ERB (257{ar}129)\n+ SFE 3-Bin\nUnfold"),
            TINT_BLUE,
            BLUE,
        ),
        (
            3.60,
            1.78,
            _t(lang, "因果编码器 +\nGT-Conv (TRA)\n时频分组卷积", "Causal Encoder +\nGT-Conv (TRA)\nGrouped Conv"),
            TINT_BLUE,
            BLUE,
        ),
        (
            5.62,
            1.86,
            _t(lang, "2× DPGRNN\n频轴双向 GRU +\n时轴单向 GRU", "2× DPGRNN\nBi-Freq GRU +\nUni-Time GRU"),
            TINT_PURPLE,
            PURPLE,
        ),
        (
            7.72,
            2.06,
            _t(
                lang,
                f"因果解码 + ERB$^{{-1}}$\n{ar} 复掩码 [1,257,1,2]\n宿主纯实数复乘",
                f"Causal Dec + ERB$^{{-1}}$\n{ar} CRM [1,257,1,2]\nHost Real Mul",
            ),
            TINT_GREEN,
            GREEN,
        ),
    ]
    for x, w, lbl, fc, ec in nodes:
        _draw_box(ax_top, x, y_main, w, h_main, lbl, fc=fc, ec=ec, fs=FS_CARD)

    for i in range(len(nodes) - 1):
        x0 = nodes[i][0] + nodes[i][1] + 0.02
        x1 = nodes[i + 1][0] - 0.02
        ym = y_main + h_main * 0.5
        _arrow(ax_top, (x0, ym), (x1, ym), color=CHARCOAL, lw=1.45)

    y_c = 0.26
    h_c = 1.26
    caches = [
        (
            0.24,
            2.90,
            _t(
                lang,
                "卷积移位缓存 conv-cache\n[2, 1, 16, 16, 33] · 67,584 B",
                "Conv Shift Cache (conv-cache)\n[2, 1, 16, 16, 33] · 67,584 B",
            ),
            TINT_AMBER,
            AMBER,
            4.15,
        ),
        (
            3.34,
            2.42,
            _t(
                lang,
                "注意力缓存 tra-cache\n[2, 3, 1, 1, 16] · 384 B",
                "TRA Cache (tra-cache)\n[2, 3, 1, 1, 16] · 384 B",
            ),
            TINT_AMBER,
            AMBER,
            4.82,
        ),
        (
            5.96,
            2.42,
            _t(
                lang,
                "循环缓存 inter-cache\n[2, 1, 33, 16] · 4,224 B",
                "GRU Cache (inter-cache)\n[2, 1, 33, 16] · 4,224 B",
            ),
            TINT_PURPLE,
            PURPLE,
            6.55,
        ),
    ]
    for x, w, lbl, fc, ec, target_x in caches:
        _draw_box(ax_top, x, y_c, w, h_c, lbl, fc=fc, ec=ec, fs=FS_CARD)
        cx = x + w * 0.5
        _arrow(
            ax_top,
            (cx, y_c + h_c + 0.03),
            (target_x, y_main - 0.03),
            color=ec,
            lw=1.35,
            style="<|-|>",
        )

    _draw_box(
        ax_top,
        8.56,
        0.26,
        1.24,
        1.26,
        _t(lang, "总片内状态\n72,192 B\n70.5 KiB", "Total SRAM\n72,192 B\n70.5 KiB"),
        fc=TINT_GREEN,
        ec=GREEN,
        tc=GREEN,
        fw="semibold",
        fs=FS_CARD,
    )

    # --- Bottom-left panel (b): faster-enhancer.c pure C11 architecture ---
    ax_bl = fig.add_axes([0.028, 0.125, 0.455, 0.335])
    ax_bl.set_xlim(0.0, 10.0)
    ax_bl.set_ylim(0.0, 4.4)
    ax_bl.axis("off")

    _draw_container(
        ax_bl,
        0.04,
        0.06,
        9.92,
        4.26,
        _t(
            lang,
            "(b) faster-enhancer.c 零分配纯 C11（48 kHz）",
            "(b) faster-enhancer.c Zero-Malloc C11 (48k)",
        ),
        fc=AXES_BG,
        ec=BORDER,
        title_color=GREEN,
        title_y_pad=0.18,
    )

    _draw_box(
        ax_bl,
        0.22,
        2.32,
        4.50,
        1.18,
        _t(
            lang,
            "静态权重：565,108 B\n静态上下文：432,384 B",
            "Weights: 565,108 B\nContext: 432,384 B",
        ),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fs=FS_CARD,
    )
    _draw_box(
        ax_bl,
        5.12,
        2.32,
        4.66,
        1.18,
        _t(
            lang,
            "128 帧预热 · 0 malloc\narm64 库 ~162 KiB",
            "128-Fr Warm · 0 malloc\narm64 Lib ~162 KiB",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fs=FS_CARD,
    )
    _arrow(ax_bl, (4.74, 2.91), (5.09, 2.91), color=CHARCOAL)

    _draw_box(
        ax_bl,
        0.22,
        0.34,
        4.50,
        1.38,
        _t(
            lang,
            "逐帧动态 W8A8 量化\nINT8 权 + 帧 absmax\n免 QAT / 免校准集",
            "Frame Dynamic W8A8\nINT8 W + absmax\nNo QAT / Calib Set",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fs=FS_CARD,
    )
    _draw_box(
        ax_bl,
        5.12,
        0.34,
        4.66,
        1.38,
        _t(
            lang,
            "FP16 状态防漂移\n6 档 NEON / AVX2\n融合 GRU + 反量化",
            "FP16 State Anti-Drift\n6-Tier NEON / AVX2\nFused GRU + Dequant",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fs=FS_CARD,
    )
    _arrow(ax_bl, (2.47, 2.30), (2.47, 1.74), color=AMBER)
    _arrow(ax_bl, (4.74, 1.03), (5.09, 1.03), color=BLUE)

    # --- Bottom-right panel (c): Empirical single-core CPU RTF comparison ---
    ax_br = fig.add_axes([0.700, 0.145, 0.272, 0.295])
    _clean_ax(ax_br, grid=True)
    ax_br.grid(axis="y", visible=False)

    labels = [
        _t(lang, "FastEnhancer-T (16k, M5)", "FastEnhancer-T (16k, M5)"),
        _t(lang, "FastEnhancer-M (16k, M5)", "FastEnhancer-M (16k, M5)"),
        _t(lang, "faster-enh.c (48k, M2)", "faster-enh.c (48k, M2)"),
        _t(lang, "faster-enh.c (48k, S23+)", "faster-enh.c (48k, S23+)"),
        _t(lang, "ORT FP32 (48k, M2)", "ORT FP32 (48k, M2)"),
    ]
    rtfs = [0.0058, 0.0386, 0.069, 0.096, 0.230]
    bar_colors = [BLUE, BLUE, GREEN, GREEN, RED]
    y_pos = np.arange(len(labels))

    bars = ax_br.barh(y_pos, rtfs, height=0.56, color=bar_colors, edgecolor=INK, linewidth=0.7, alpha=0.90)
    ax_br.set_yticks(y_pos)
    ax_br.set_yticklabels(labels, fontsize=FS_BODY, color=INK)
    ax_br.invert_yaxis()
    ax_br.set_xlim(0.0, 0.35)
    ax_br.set_xticks([0.0, 0.1, 0.2, 0.3])
    ax_br.set_xlabel(_t(lang, "单核 CPU RTF（越低越快）", "Single-Core RTF (Lower Better)"), fontsize=FS_BODY)
    ax_br.set_title(
        _t(lang, "(c) 单核 RTF 实测（16 / 48 kHz）", "(c) Single-Core RTF (16 / 48 kHz)"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=6,
    )

    for idx, (bar, val) in enumerate(zip(bars, rtfs)):
        suffix = " (3.3×)" if idx == 2 else ""
        fmt = f"{val:.4f}" if val < 0.05 else f"{val:.3f}{suffix}"
        ax_br.text(
            val + 0.006,
            bar.get_y() + bar.get_height() * 0.5,
            fmt,
            va="center",
            ha="left",
            fontsize=FS_BODY,
            fontweight="semibold" if idx in (0, 2) else "normal",
            color=GREEN if idx == 2 else INK,
        )

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Rong et al. (2024, 2308.15165, Fig. 1–2), Ahn et al. (2025, 2509.21867) 与 Kim (2026, 2607.25350, Fig. 1)",
            "Redrawn after Rong et al. (2024, 2308.15165, Fig. 1–2), Ahn et al. (2025, 2509.21867) & Kim (2026, 2607.25350, Fig. 1)",
        ),
    )
    return fig


# ===========================================================================
# 2. fig284: URGENT 2025 Discriminative vs Generative vs Hybrid Pareto (Ch10/11)
# ===========================================================================
def build_fig284(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    up = _up(lang)
    fig = plt.figure(figsize=(9.25, 5.65), dpi=DPI)
    gs = GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.12, 1.0],
        left=0.085,
        right=0.97,
        top=0.775,
        bottom=0.145,
        wspace=0.30,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "URGENT 2025 五语种七退化十三维评测：判别式 vs 生成式 vs 混合帕累托前沿",
            "URGENT 2025 (5 Langs, 7 Degradations, 13 Metrics): Discriminative vs Generative Pareto",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    ax1 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax1, grid=True)

    disc_x = np.array([2.55, 2.70, 2.84, 2.93])
    disc_y = np.array([84.5, 87.2, 89.4, 88.8])
    gen_x = np.array([3.12, 3.24, 3.35, 3.44])
    gen_y = np.array([77.2, 75.2, 73.2, 71.2])
    hyb_x = np.array([3.04, 3.16, 3.28, 3.36])
    hyb_y = np.array([91.2, 92.6, 91.8, 89.8])

    hall_box = FancyBboxPatch(
        (2.86, 62.8),
        0.72,
        17.2,
        boxstyle="round,pad=0.0,rounding_size=0.04",
        facecolor=TINT_RED,
        edgecolor=RED,
        linewidth=1.0,
        linestyle="--",
        alpha=0.82,
        zorder=1,
    )
    ax1.add_patch(hall_box)
    ax1.text(
        3.22,
        63.8,
        _t(lang, "音素幻觉风险区\n(DNSMOS 高但 WER 恶化)", "Hallucination Risk Zone\n(High DNSMOS, Bad WER)"),
        ha="center",
        va="bottom",
        fontsize=FS_BODY,
        color=RED,
        fontweight="semibold",
        zorder=4,
    )

    pf_x = np.array([2.84, 3.04, 3.16, 3.28, 3.36])
    pf_y = np.array([89.4, 91.2, 92.6, 91.8, 89.8])
    ax1.plot(pf_x, pf_y, color=GREEN, lw=2.2, ls="-", zorder=3, label=_t(lang, "双赢帕累托前沿", "Win-Win Pareto Front"))

    ax1.scatter(disc_x, disc_y, s=64, marker="o", color=BLUE, edgecolor=INK, lw=0.8, zorder=5, label=_t(lang, "纯判别式 (保 SI-SDR/WER)", "Discriminative (SI-SDR/WER)"))
    ax1.scatter(gen_x, gen_y, s=66, marker="s", color=RED, edgecolor=INK, lw=0.8, zorder=5, label=_t(lang, "纯生成式 (扩散/Codec LM)", "Generative (Diff/Codec LM)"))
    ax1.scatter(hyb_x, hyb_y, s=80, marker="^", color=GREEN, edgecolor=INK, lw=0.9, zorder=6, label=_t(lang, "判别+生成混合 (T2)", "Disc+Gen Hybrid (T2)"))

    ax1.annotate(
        _t(lang, f"混合最优 (T2)\nG09: SRMR 13.9{ar}18.9 dB", f"Hybrid Peak (T2)\nG09: SRMR 13.9{ar}18.9 dB"),
        xy=(3.16, 92.6),
        xytext=(2.46, 96.2),
        fontsize=FS_BODY,
        color=GREEN,
        fontweight="semibold",
        bbox=_light_pill(GREEN, TINT_GREEN, pad=0.22),
        arrowprops={"arrowstyle": "-|>", "color": GREEN, "lw": 1.35, "connectionstyle": "arc3,rad=-0.10"},
        zorder=7,
    )

    ax1.annotate(
        _t(lang, "极低 SNR/削波下\n高频偏闷", "Muffled Highs at\nSevere Clipping"),
        xy=(2.70, 87.2),
        xytext=(2.43, 73.8),
        fontsize=FS_BODY,
        color=BLUE,
        bbox=_light_pill(BLUE, TINT_BLUE, pad=0.20),
        arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 1.25, "connectionstyle": "arc3,rad=0.12"},
        zorder=7,
    )

    ax1.set_xlim(2.38, 3.62)
    ax1.set_ylim(61.5, 102.5)
    ax1.set_xlabel(_t(lang, f"无参考听感 DNSMOS OVRL (1–5, {up})", f"Non-Intrusive DNSMOS OVRL (1–5, {up})"), fontsize=FS_BODY)
    ax1.set_ylabel(_t(lang, f"保真与识别综合分（100−WER / SI-SDR, {up}）", f"Fidelity & ASR Score (100−WER / SI-SDR, {up})"), fontsize=FS_BODY)
    ax1.set_title(
        _t(lang, "(a) 听感质量 vs 语音保真帕累托前沿", "(a) Quality vs Fidelity Pareto Frontier"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.50, 0.905),
        ncol=4,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        fontsize=FS_BODY,
        columnspacing=0.85,
        handletextpad=0.35,
    )

    ax2 = fig.add_subplot(gs[0, 1])
    _clean_ax(ax2, grid=True)
    ax2.grid(axis="y", visible=False)

    dims = [
        _t(lang, "波形侵入式\nSDR/PESQ/ESTOI", "Intrusive\nSDR/PESQ/ESTOI"),
        _t(lang, "下游识别\nASR WER / SBS", "Downstream\nASR WER / SBS"),
        _t(lang, "说话人保真\nSpkSim / LPS", "Speaker\nSpkSim / LPS"),
        _t(lang, "无参考感知\nDNSMOS/UTMOS", "Non-Intrusive\nDNSMOS/UTMOS"),
    ]
    s_disc = np.array([88.0, 89.5, 86.0, 74.0])
    s_gen = np.array([62.0, 72.5, 71.0, 93.0])
    s_hyb = np.array([85.0, 91.0, 88.5, 91.5])

    y = np.arange(len(dims))
    h = 0.24
    ax2.barh(y - h, s_disc, height=h, color=BLUE, edgecolor=INK, lw=0.6, hatch="///", alpha=0.88)
    ax2.barh(y, s_gen, height=h, color=RED, edgecolor=INK, lw=0.6, hatch="...", alpha=0.88)
    ax2.barh(y + h, s_hyb, height=h, color=GREEN, edgecolor=INK, lw=0.7, alpha=0.94)

    for idx in range(len(dims)):
        ax2.text(s_disc[idx] + 1.2, y[idx] - h, f"{s_disc[idx]:.0f}", va="center", ha="left", fontsize=FS_BODY, color=BLUE)
        ax2.text(s_gen[idx] + 1.2, y[idx], f"{s_gen[idx]:.0f}", va="center", ha="left", fontsize=FS_BODY, color=RED)
        ax2.text(s_hyb[idx] + 1.2, y[idx] + h, f"{s_hyb[idx]:.0f}", va="center", ha="left", fontsize=FS_BODY, color=GREEN, fontweight="semibold")

    ax2.set_yticks(y)
    ax2.set_yticklabels(dims, fontsize=FS_BODY, color=INK)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 108.0)
    ax2.set_xlabel(_t(lang, f"十三维归一化相对表现（0–100, {up}）", f"Normalized 13-Metric Score (0–100, {up})"), fontsize=FS_BODY)
    ax2.set_title(
        _t(lang, "(b) 13 项指标四大族系对照（7 退化 × 5 语种）", "(b) 4 Metric Families (7 Degradations)"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Saijo et al. (2025, URGENT 2025 Challenge, arXiv:2505.23212, Fig. 1–2 & Table 3)",
            "Redrawn after Saijo et al. (2025, URGENT 2025 Challenge, arXiv:2505.23212, Fig. 1–2 & Table 3)",
        ),
    )
    return fig


# ===========================================================================
# 3. fig285: DAMAS-FISTA-Net Unrolled Block & SAID (DCASE 2026) Arch (Ch12)
# ===========================================================================
def build_fig285(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig, ax = plt.subplots(figsize=(9.15, 5.75), dpi=DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.895, bottom=0.065)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.20)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "神经声学成像双前沿：DAMAS-FISTA-Net 物理展开与 DCASE 2026 冠军 SAID",
            "Neural Acoustic Imaging: DAMAS-FISTA-Net Unrolling & DCASE 2026 Winner SAID",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    _draw_container(
        ax,
        0.10,
        0.16,
        4.58,
        5.90,
        _t(lang, "(a) DAMAS-FISTA-Net 物理展开迭代块", "(a) DAMAS-FISTA-Net Unrolled Block"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        title_y_pad=0.18,
    )

    _draw_box(
        ax,
        0.34,
        4.80,
        2.00,
        0.72,
        _t(lang, "DAS 脏图 $\\vec{b}$\n(CSM 二次型)", "DAS Dirty Map $\\vec{b}$\n(CSM Quadratic)"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _draw_box(
        ax,
        2.52,
        4.80,
        1.94,
        0.72,
        _t(lang, "精确物理 PSF $\\mathbf{P}$\n换阵即替换", "Exact Physics PSF $\\mathbf{P}$\nZero-Retrain Swap"),
        fc=TINT_AMBER,
        ec=AMBER,
    )

    _draw_container(
        ax,
        0.34,
        1.30,
        4.12,
        3.16,
        _t(lang, "第 $k$ 展开层（共 $K=8$–$15$ 层）", "Unrolled Layer $k$ ($K=8$–$15$ Layers)"),
        fc=PAPER_BG,
        ec=BLUE,
        ls="--",
        title_color=BLUE,
        title_y_pad=0.14,
    )

    _draw_box(
        ax,
        0.54,
        3.22,
        3.72,
        0.78,
        _t(
            lang,
            "① 物理梯度步（可学习步长 $\\rho^{(k)}$）\n$\\vec{r}^{(k)} = \\vec{y}^{(k)} - \\rho^{(k)}\\mathbf{P}^\\top(\\mathbf{P}\\vec{y}^{(k)}-\\vec{b})$",
            "1. Physics Gradient (Learned $\\rho^{(k)}$)\n$\\vec{r}^{(k)} = \\vec{y}^{(k)} - \\rho^{(k)}\\mathbf{P}^\\top(\\mathbf{P}\\vec{y}^{(k)}-\\vec{b})$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _draw_box(
        ax,
        0.54,
        2.28,
        3.72,
        0.74,
        _t(
            lang,
            "② 轻量近端 CNN + 非负投影 ReLU\n$\\vec{q}^{(k)} = \\max(0,\\;\\mathcal{F}_{\\theta_k}(\\vec{r}^{(k)}))$",
            "2. Proximal CNN + Non-Negative ReLU\n$\\vec{q}^{(k)} = \\max(0,\\;\\mathcal{F}_{\\theta_k}(\\vec{r}^{(k)}))$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _draw_box(
        ax,
        0.54,
        1.44,
        3.72,
        0.64,
        _t(lang, "③ Nesterov 动量外推 $\\vec{y}^{(k+1)}$", "3. Nesterov Momentum $\\vec{y}^{(k+1)}$"),
        fc=TINT_GREEN,
        ec=GREEN,
    )

    _arrow(ax, (1.34, 4.78), (1.34, 4.48), color=CHARCOAL)
    _arrow(ax, (3.49, 4.78), (3.49, 4.48), color=AMBER)
    _arrow(ax, (2.40, 3.20), (2.40, 3.04), color=BLUE)
    _arrow(ax, (2.40, 2.26), (2.40, 2.10), color=PURPLE)

    _draw_box(
        ax,
        0.34,
        0.34,
        4.12,
        0.74,
        _t(
            lang,
            "干净稀疏声源图 $\\hat{\\mathbf{q}} \\geq 0$\n毫秒级替代 500–5000 步 DAMAS",
            "Clean Sparse Map $\\hat{\\mathbf{q}} \\geq 0$\nms Inference vs 500–5000 DAMAS Steps",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
    )
    _arrow(ax, (2.40, 1.28), (2.40, 1.10), color=GREEN)

    # --- Right column: SAID ---
    _draw_container(
        ax,
        4.90,
        0.16,
        5.00,
        5.90,
        _t(lang, "(b) DCASE 2026 Task 3 冠军 SAID 语义成像架构", "(b) DCASE 2026 Task 3 Winner SAID Architecture"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        title_y_pad=0.18,
    )

    _draw_box(
        ax,
        5.16,
        4.82,
        4.48,
        0.68,
        _t(lang, "输入：4 麦低通道空间音频（10 FPS，STAIRS26）", "Input: 4-Mic Spatial Audio (10 FPS, STAIRS26)"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _draw_box(
        ax,
        5.16,
        3.52,
        4.48,
        1.04,
        _t(
            lang,
            f"Stage 1：Audio2Sph 球面声场编码器\n4{ar}32 麦球面能图无类标自监督预训练\n全景球面特征 [B, C, T, H, W]",
            f"Stage 1: Audio2Sph Spherical Field Encoder\nLabel-Free 4{ar}32-Mic Energy Map Pretraining\nSpherical Feature [B, C, T, H, W]",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _draw_box(
        ax,
        5.16,
        2.12,
        4.48,
        1.12,
        _t(
            lang,
            "Stage 2：Sph2Imaging 16-Query 语义解码器\n16 组可学习事件查询 + 跨球面注意力\n32 麦 Eigenmike 近端梯度真值微调 (1°/px)",
            "Stage 2: Sph2Imaging 16-Query Decoder\n16 Learnable Queries + Spherical Cross-Attn\n32-Mic Eigenmike Prox-Grad GT (1°/px)",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _draw_box(
        ax,
        5.16,
        1.16,
        4.48,
        0.72,
        _t(
            lang,
            "输出：10 FPS × 360°×180° 语义辐射热图\n13 类声音事件 + 空间多边形掩码",
            "Output: 10 FPS × 360°×180° Semantic Map\n13 Sound Event Classes + Polygon Masks",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
    )
    _draw_box(
        ax,
        5.16,
        0.34,
        4.48,
        0.62,
        _t(lang, "DCASE 2026 Track A：Macro mAP 0.1080 · r = 0.3962", "DCASE 2026 Track A: Macro mAP 0.1080 · r = 0.3962"),
        fc=TINT_AMBER,
        ec=AMBER,
        tc=INK,
        fw="semibold",
    )

    _arrow(ax, (7.40, 4.80), (7.40, 4.58), color=CHARCOAL)
    _arrow(ax, (7.40, 3.50), (7.40, 3.26), color=BLUE)
    _arrow(ax, (7.40, 2.10), (7.40, 1.90), color=PURPLE)
    _arrow(ax, (7.40, 1.14), (7.40, 0.98), color=AMBER)

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Liang et al. (2023, arXiv:2306.10772, Fig. 1–2) 与 Wang et al. (2026, SAID, arXiv:2609.31492, Fig. 2)",
            "Redrawn after Liang et al. (2023, arXiv:2306.10772, Fig. 1–2) & Wang et al. (2026, SAID, arXiv:2609.31492, Fig. 2)",
        ),
    )
    return fig


# ===========================================================================
# 4. fig286: VarArray / UniArray, FlexIO, MN-TANGO 3-Way Comparison (Ch13)
# ===========================================================================
def build_fig286(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig, ax = plt.subplots(figsize=(9.15, 5.95), dpi=DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.065)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.45)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "三类现代异构分布式协同架构：VarArray/UniArray、FlexIO 与 MN-TANGO",
            "Three Modern Ad-Hoc Distributed Architectures: VarArray/UniArray, FlexIO & MN-TANGO",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    _draw_container(
        ax,
        0.10,
        4.34,
        9.80,
        1.94,
        _t(
            lang,
            "(a) VarArray / UniArray：通道置换等变聚合（TAC）与虚拟阵定算力投影（VME + SDL）",
            "(a) VarArray / UniArray: Permutation-Equivariant TAC & Fixed-Compute Virtual Array (VME + SDL)",
        ),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        title_y_pad=0.14,
    )
    ya, ha = 4.52, 1.24
    track_a = [
        (0.26, 1.72, _t(lang, "任意 $M$ 异构设备\n$\\mathbf{H}_m$ [B, M, D, T]", "Arbitrary $M$ Mics\n$\\mathbf{H}_m$ [B, M, D, T]"), TINT_NEUTRAL, CHARCOAL),
        (2.24, 2.22, _t(lang, "共享时间 Conformer\n+ 跨麦对称均值 TAC\n$\\overline{\\mathbf{U}}=\\frac{1}{M}\\sum \\mathbf{U}_m$", "Shared Conformer\n+ Symmetric TAC\n$\\overline{\\mathbf{U}}=\\frac{1}{M}\\sum \\mathbf{U}_m$"), TINT_BLUE, BLUE),
        (4.72, 2.52, _t(lang, f"UniArray 进阶定算力\nVME 投影{ar}固定 $M_{{\\mathrm{{virt}}}}$\n+ SDL 空间原子字典", f"UniArray Fixed Compute\nVME {ar} Fixed $M_{{\\mathrm{{virt}}}}$\n+ SDL Spatial Dict"), TINT_PURPLE, PURPLE),
        (7.50, 2.22, _t(lang, "滑窗 uPIT / CSS\n输出 $S$ 路掩码/MVDR\n几何顺序无关", "Windowed uPIT / CSS\n$S$-Track Mask / MVDR\nOrder-Invariant"), TINT_GREEN, GREEN),
    ]
    for x, w, lbl, fc, ec in track_a:
        _draw_box(ax, x, ya, w, ha, lbl, fc=fc, ec=ec)
    for i in range(len(track_a) - 1):
        _arrow(ax, (track_a[i][0] + track_a[i][1] + 0.02, ya + ha * 0.5), (track_a[i + 1][0] - 0.02, ya + ha * 0.5))

    _draw_container(
        ax,
        0.10,
        2.22,
        9.80,
        1.94,
        _t(
            lang,
            "(b) FlexIO（ICASSP 2026）：变麦数 $M$ × 变人数 $S$ 双弹性统一 Prompt 路由",
            "(b) FlexIO (ICASSP 2026): Dual-Flexible Variable-Mic $M$ × Variable-Speaker $S$ Prompt Routing",
        ),
        fc=AXES_BG,
        ec=PURPLE,
        title_color=PURPLE,
        title_y_pad=0.14,
    )
    yb, hb = 2.40, 1.24
    track_b = [
        (0.26, 1.72, _t(lang, "任意 $M\\in\\{1\\dots5+\\}$\n支持无缝退化\n至 $M=1$ 单麦", "Any $M\\in\\{1\\dots5+\\}$\nSeamless Fallback\nto Single-Mic $M=1$"), TINT_NEUTRAL, CHARCOAL),
        (2.24, 2.18, _t(lang, "跨通道通信编码器\n统一压缩为固定特征\n$\\mathbf{Z}$ [B, D, F, T]", "Cross-Channel Encoder\nUnified Fixed Latent\n$\\mathbf{Z}$ [B, D, F, T]"), TINT_BLUE, BLUE),
        (4.68, 2.60, _t(lang, "可学习查询 Prompt 路由\n$\\vec{p}_1\\dots\\vec{p}_S$ ($S\\in\\{1,2,3+\\}$)\nCrossAttn($\\vec{p}_s, \\mathbf{Z}$)", "Learnable Prompt Routing\n$\\vec{p}_1\\dots\\vec{p}_S$ ($S\\in\\{1,2,3+\\}$)\nCrossAttn($\\vec{p}_s, \\mathbf{Z}$)"), TINT_PURPLE, PURPLE),
        (7.54, 2.18, _t(lang, "单一权重全场景\n按需输出 $S$ 路复谱\n随机 $(M,S)$ 自适应 uPIT", "Single Unified Weights\nExact $S$ Complex Specs\nAdaptive $(M,S)$ uPIT"), TINT_GREEN, GREEN),
    ]
    for x, w, lbl, fc, ec in track_b:
        _draw_box(ax, x, yb, w, hb, lbl, fc=fc, ec=ec)
    for i in range(len(track_b) - 1):
        _arrow(ax, (track_b[i][0] + track_b[i][1] + 0.02, yb + hb * 0.5), (track_b[i + 1][0] - 0.02, yb + hb * 0.5))

    _draw_container(
        ax,
        0.10,
        0.10,
        9.80,
        1.94,
        _t(
            lang,
            "(c) MN-TANGO / RT-Tango（2026）：8–32 kbps INT8 掩码互传 + 本地解析线性滤波",
            "(c) MN-TANGO / RT-Tango (2026): 8–32 kbps INT8 Mask Exchange + Local Linear Filtering",
        ),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        title_y_pad=0.14,
    )
    yc, hc = 0.28, 1.24
    track_c = [
        (0.26, 1.80, _t(lang, "双耳/多节点本地\n16 kHz STFT 帧\n$X_L, X_R$ 零传波形", "Binaural / Node Local\n16 kHz STFT Frames\n$X_L, X_R$ (No Raw PCM)"), TINT_NEUTRAL, CHARCOAL),
        (2.32, 2.34, _t(lang, "INT8 ERB 因果掩码网\n4.65 MMAC/s · 0.177 MB\n预测实值掩码 $m_s, m_n$", "INT8 ERB Causal Net\n4.65 MMAC/s · 0.177 MB\nReal Masks $m_s, m_n$"), TINT_AMBER, AMBER),
        (4.92, 2.26, _t(lang, "超窄带 BLE 交换\n8–32 kbps 掩码统计\n比 PCM16 省 32–128×", "Ultra-Low BLE Link\n8–32 kbps Mask Stats\n32–128× Less vs PCM"), TINT_RED, RED),
        (7.44, 2.28, _t(lang, f"本地解析 BMWF/BMVDR\n协方差时间平均吸收\nINT8 量化噪 {ar} $\\hat{{s}}_L, \\hat{{s}}_R$", f"Local BMWF / BMVDR\n2nd-Order Avg Absorbs\nINT8 Noise {ar} $\\hat{{s}}_L, \\hat{{s}}_R$"), TINT_GREEN, GREEN),
    ]
    for x, w, lbl, fc, ec in track_c:
        _draw_box(ax, x, yc, w, hc, lbl, fc=fc, ec=ec)
    for i in range(len(track_c) - 1):
        _arrow(ax, (track_c[i][0] + track_c[i][1] + 0.02, yc + hc * 0.5), (track_c[i + 1][0] - 0.02, yc + hc * 0.5))

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Yoshioka et al. (2022, 2110.05745, Fig. 1), MERL (2025, 2510.21485) 与 Benslimane et al. (2026, 2607.08645)",
            "Redrawn after Yoshioka et al. (2022, 2110.05745, Fig. 1), MERL (2025, 2510.21485) & Benslimane et al. (2026, 2607.08645)",
        ),
    )
    return fig


# ===========================================================================
# 5. fig287: Compressed BSS Dithered Quantization & RD-CRLB (Weiss 2026, Ch13)
# ===========================================================================
def build_fig287(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(9.25, 5.45), dpi=DPI)
    gs = GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.22, 1.0],
        left=0.088,
        right=0.97,
        top=0.775,
        bottom=0.145,
        wspace=0.28,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "低码率压缩域盲分离：抖动量化失真、高斯率失真 RD-CRLB 与注水比特分配",
            "Compressed BSS: Dithered Quantization Distortion, Gaussian RD-CRLB & Water-Filling",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    ax1 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax1, grid=True)

    R = np.linspace(1.0, 6.0, 200)
    R_int = np.arange(1, 7)

    # Exact Gaussian Rate-Distortion lower bound (normalized sigma_u^2 = 1):
    d_rd_db = 10.0 * np.log10(2.0 ** (-2.0 * R))
    d_rd_int = 10.0 * np.log10(2.0 ** (-2.0 * R_int))

    # Subtractive uniform dithered quantization (L=3.5*sigma headroom): sigma_q^2 = Delta^2/12
    L_clip = 3.5
    d_sub_db = 10.0 * np.log10((L_clip ** 2 / 3.0) * (2.0 ** (-2.0 * R)))
    # Non-subtractive TPDF dither (zero seed sync): sigma_q^2 = Delta^2/4 (+4.77 dB)
    d_tpdf_db = 10.0 * np.log10((L_clip ** 2 / 1.0) * (2.0 ** (-2.0 * R)))

    ax1.plot(
        R,
        d_rd_db,
        color=GREEN,
        lw=2.3,
        ls="-",
        label=_t(lang, "高斯 RD 下界 $D_u=\\sigma_u^2 2^{-2R_u}$", "Gaussian RD $D_u=\\sigma_u^2 2^{-2R_u}$"),
    )
    ax1.plot(
        R,
        d_sub_db,
        color=BLUE,
        lw=2.0,
        ls="--",
        label=_t(lang, "减法均匀抖动 ($\\Delta^2/12$)", "Subtractive Dither ($\\Delta^2/12$)"),
    )
    ax1.plot(
        R,
        d_tpdf_db,
        color=RED,
        lw=2.0,
        ls="-.",
        label=_t(lang, "非减法 TPDF 抖动 ($\\Delta^2/4$)", "TPDF Dither ($\\Delta^2/4$)"),
    )

    ax1.scatter([2.0, 4.0], [d_rd_int[1], d_rd_int[3]], s=54, color=GREEN, edgecolor=INK, zorder=6)
    ax1.annotate(
        "$R_u=2$ bit\n$-12.04$ dB",
        xy=(2.0, -12.04),
        xytext=(1.12, -23.0),
        fontsize=FS_BODY,
        color=GREEN,
        fontweight="semibold",
        bbox=_light_pill(GREEN, TINT_GREEN, pad=0.20),
        arrowprops={"arrowstyle": "-|>", "color": GREEN, "lw": 1.25},
        zorder=7,
    )
    ax1.annotate(
        "$R_u=4$ bit\n$-24.08$ dB",
        xy=(4.0, -24.08),
        xytext=(2.52, -34.5),
        fontsize=FS_BODY,
        color=GREEN,
        fontweight="semibold",
        bbox=_light_pill(GREEN, TINT_GREEN, pad=0.20),
        arrowprops={"arrowstyle": "-|>", "color": GREEN, "lw": 1.25},
        zorder=7,
    )

    ax1.text(
        4.48,
        -5.8,
        _t(
            lang,
            "斜率：每增 1 bit 降 6.02 dB\n$\\widehat{\\mathbf{R}}_{xx}=\\widehat{\\mathbf{R}}_{\\tilde{x}\\tilde{x}}-\\mathrm{diag}(\\sigma_{q,u}^2)$",
            "Slope: −6.02 dB per +1 bit\n$\\widehat{\\mathbf{R}}_{xx}=\\widehat{\\mathbf{R}}_{\\tilde{x}\\tilde{x}}-\\mathrm{diag}(\\sigma_{q,u}^2)$",
        ),
        ha="center",
        va="center",
        fontsize=FS_BODY,
        color=INK,
        bbox=_light_pill(BLUE, TINT_BLUE, pad=0.25),
        zorder=7,
    )

    ax1.set_xlim(1.0, 6.0)
    ax1.set_ylim(-38.5, 6.0)
    ax1.set_xticks(R_int)
    ax1.set_xlabel(_t(lang, "节点编码比特率 $R_u$（bit / 样点）", "Per-Node Bitrate $R_u$ (bit / sample)"), fontsize=FS_BODY)
    ax1.set_ylabel(_t(lang, "归一化编码失真 $10\\log_{10}(D_u/\\sigma_u^2)$ (dB)", "Norm. Distortion $10\\log_{10}(D_u/\\sigma_u^2)$ (dB)"), fontsize=FS_BODY)
    ax1.set_title(
        _t(lang, "(a) 抖动量化失真与高斯 RD-CRLB 曲线", "(a) Dithered Distortion & Gaussian RD-CRLB"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )

    handles, labels = ax1.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.50, 0.905),
        ncol=3,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        fontsize=FS_BODY,
        columnspacing=0.95,
        handletextpad=0.35,
    )

    ax2 = fig.add_subplot(gs[0, 1])
    _clean_ax(ax2, grid=True)
    ax2.grid(axis="x", visible=False)

    node_sirs = np.array([14.0, 8.0, 2.0, -4.0])
    w_lin = 10.0 ** (node_sirs / 10.0)
    lo, hi = 1e-6, 1e4
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        alloc = np.maximum(1.5, 0.5 * np.log2(w_lin / mid))
        if alloc.sum() > 16.0:
            lo = mid
        else:
            hi = mid
    r_wf = np.maximum(1.5, 0.5 * np.log2(w_lin / (0.5 * (lo + hi))))
    r_uni = np.full(4, 4.0)

    x_idx = np.arange(4)
    w_bar = 0.34
    ax2.bar(
        x_idx - w_bar * 0.5,
        r_uni,
        width=w_bar,
        color=TINT_NEUTRAL,
        edgecolor=CHARCOAL,
        lw=1.0,
        hatch="///",
        label=_t(lang, "均匀分配 (4.0 bit)", "Uniform (4.0 bit)"),
    )
    ax2.bar(
        x_idx + w_bar * 0.5,
        r_wf,
        width=w_bar,
        color=[GREEN, BLUE, AMBER, RED],
        edgecolor=INK,
        lw=0.9,
        alpha=0.90,
        label=_t(lang, "RD-CRLB 注水分配", "RD-CRLB Water-Fill"),
    )

    for i, val in enumerate(r_wf):
        ax2.text(
            x_idx[i] + w_bar * 0.5,
            val + 0.16,
            f"{val:.1f}",
            ha="center",
            va="bottom",
            fontsize=FS_BODY,
            fontweight="semibold",
            color=INK,
        )

    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(
        [
            _t(lang, "节点 1\n+14 dB", "Node 1\n+14 dB"),
            _t(lang, "节点 2\n+8 dB", "Node 2\n+8 dB"),
            _t(lang, "节点 3\n+2 dB", "Node 3\n+2 dB"),
            _t(lang, "节点 4\n−4 dB", "Node 4\n−4 dB"),
        ],
        fontsize=FS_BODY,
        color=INK,
    )
    ax2.set_ylim(0.0, 8.2)
    ax2.set_ylabel(_t(lang, "分配比特率 $R_u$（总预算 16 bit）", "Allocated Bitrate $R_u$ (Budget 16 bit)"), fontsize=FS_BODY)
    ax2.set_title(
        _t(lang, "(b) 高/低 SIR 节点注水分配示意", "(b) High/Low-SIR Water-Filling"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )
    ax2.legend(loc="upper right", fontsize=FS_BODY, frameon=True, facecolor=PAPER_BG, edgecolor=BORDER)

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Weiss (2026, IEEE TSP, Compressed Blind Source Separation, arXiv:2611.23024, Fig. 2–3)",
            "Redrawn after Weiss (2026, IEEE TSP, Compressed Blind Source Separation, arXiv:2611.23024, Fig. 2–3)",
        ),
    )
    return fig


# ===========================================================================
# 6. fig288: BSM-LS vs BSM-iMagLS Error Curves & SPARO Architecture (Ch14)
# ===========================================================================
def build_fig288(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(9.15, 5.75), dpi=DPI)
    gs_outer = GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.10, 1.02],
        left=0.075,
        right=0.975,
        top=0.785,
        bottom=0.135,
        wspace=0.16,
    )
    gs_left = gs_outer[0, 0].subgridspec(2, 1, hspace=0.22)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "空间双耳渲染双前沿：BSM-iMagLS 高频幅值/ILD 联合优化与 SPARO 神经算子",
            "Binaural Rendering Frontiers: BSM-iMagLS High-Freq/ILD Joint Opt & SPARO Neural Operator",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    ax_mag = fig.add_subplot(gs_left[0, 0])
    ax_ild = fig.add_subplot(gs_left[1, 0], sharex=ax_mag)
    _clean_ax(ax_mag, grid=True)
    _clean_ax(ax_ild, grid=True)

    f_khz = np.geomspace(0.2, 12.0, 240)
    sig_hi = 1.0 / (1.0 + np.exp(-4.5 * (np.log2(f_khz) - np.log2(1.5))))
    mag_ls = 0.35 + 9.2 * sig_hi * (1.0 - 0.12 * np.exp(-((f_khz - 4.0) / 2.2) ** 2)) + 0.2 * sig_hi * np.sin(0.9 * f_khz)
    mag_magls = 0.35 + 2.45 * sig_hi * (0.65 + 0.35 * (f_khz / 12.0) ** 0.7)
    mag_imagls = 0.35 + 1.65 * sig_hi * (0.60 + 0.40 * (f_khz / 12.0) ** 0.7)

    ild_ls = 0.30 + 6.4 * sig_hi * (0.78 + 0.22 * (f_khz / 12.0))
    ild_magls = 0.30 + 4.35 * sig_hi * (0.72 + 0.28 * (f_khz / 12.0))
    ild_imagls = 0.30 + 1.45 * sig_hi * (0.68 + 0.32 * (f_khz / 12.0))

    ax_mag.plot(f_khz, mag_ls, color=RED, lw=2.0, ls="--", label="BSM-LS")
    ax_mag.plot(f_khz, mag_magls, color=AMBER, lw=2.0, ls="-.", label="BSM-MagLS")
    ax_mag.plot(f_khz, mag_imagls, color=GREEN, lw=2.3, ls="-", label="BSM-iMagLS")
    ax_mag.axvline(1.5, color=BLUE, ls=":", lw=1.35)
    ax_mag.axvspan(0.2, 1.5, color=TINT_BLUE, alpha=0.55, zorder=0)
    ax_mag.text(0.54, 8.2, _t(lang, "低频 LS\n保 ITD", "Low-f LS\nITD Lock"), ha="center", va="center", fontsize=FS_BODY, color=BLUE, fontweight="semibold")
    ax_mag.text(
        4.6,
        5.5,
        _t(lang, "$f > 1.5$ kHz 空间混叠区", "$f > 1.5$ kHz Aliasing"),
        ha="center",
        va="center",
        fontsize=FS_BODY,
        color=RED,
        bbox=_light_pill(RED, TINT_RED, pad=0.20),
        zorder=7,
    )

    ax_mag.set_xscale("log")
    ax_mag.set_xlim(0.2, 12.0)
    ax_mag.set_ylim(0.0, 11.5)
    ax_mag.set_ylabel(_t(lang, "单耳幅度误差 (dB)", "Mag Error (dB)"), fontsize=FS_BODY)
    ax_mag.set_title(
        _t(lang, "(a) BSM-LS vs BSM-iMagLS 频率响应误差", "(a) BSM-LS vs BSM-iMagLS Error Curves"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=6,
    )
    plt.setp(ax_mag.get_xticklabels(), visible=False)

    ax_ild.plot(f_khz, ild_ls, color=RED, lw=2.0, ls="--")
    ax_ild.plot(f_khz, ild_magls, color=AMBER, lw=2.0, ls="-.")
    ax_ild.plot(f_khz, ild_imagls, color=GREEN, lw=2.3, ls="-")
    ax_ild.axvline(1.5, color=BLUE, ls=":", lw=1.35)
    ax_ild.axvspan(0.2, 1.5, color=TINT_BLUE, alpha=0.55, zorder=0)
    ax_ild.annotate(
        _t(lang, "联合 ILD + 谱导数\n压低头影偏置", "Joint ILD + Deriv\nFixes Shadow Bias"),
        xy=(6.4, 1.65),
        xytext=(1.78, 6.25),
        fontsize=FS_BODY,
        color=GREEN,
        fontweight="semibold",
        bbox=_light_pill(GREEN, TINT_GREEN, pad=0.20),
        arrowprops={"arrowstyle": "-|>", "color": GREEN, "lw": 1.25, "connectionstyle": "arc3,rad=-0.16"},
        zorder=7,
    )

    ax_ild.set_ylim(0.0, 7.8)
    ax_ild.set_xticks([0.2, 0.5, 1.0, 1.5, 3.0, 6.0, 12.0])
    ax_ild.get_xaxis().set_major_formatter(mticker.ScalarFormatter())
    ax_ild.set_xticklabels(["0.2", "0.5", "1", "1.5", "3", "6", "12"])
    ax_ild.set_xlabel(_t(lang, "频率 $f$ (kHz)", "Frequency $f$ (kHz)"), fontsize=FS_BODY)
    ax_ild.set_ylabel(_t(lang, "双耳 ILD 误差 (dB)", "ILD Error (dB)"), fontsize=FS_BODY)

    handles, labels = ax_mag.get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.31, 0.905),
        ncol=3,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        fontsize=FS_BODY,
        columnspacing=0.85,
    )

    # --- Right Column: SPARO ---
    ax_r = fig.add_subplot(gs_outer[0, 1])
    ax_r.set_xlim(0.0, 10.0)
    ax_r.set_ylim(0.0, 6.20)
    ax_r.axis("off")

    _draw_container(
        ax_r,
        0.04,
        0.04,
        9.92,
        6.10,
        _t(lang, "(b) SPARO 神经算子双耳渲染架构", "(b) SPARO Neural Operator Renderer"),
        fc=AXES_BG,
        ec=PURPLE,
        title_color=PURPLE,
        title_y_pad=0.16,
    )

    steps = [
        (4.78, 0.80, _t(lang, "稀疏实测 HRTF 方向集\n$Q_{\\mathrm{in}}$ 采样方向 $(\\theta_q, \\phi_q)$ + 谱幅相", "Sparse Measured HRTF Grid\n$Q_{\\mathrm{in}}$ Directions $(\\theta_q, \\phi_q)$ + Spectra"), TINT_NEUTRAL, CHARCOAL),
        (3.64, 0.86, _t(lang, "球面坐标编码 + 交叉注意力投影\n映射至紧致球面模态（免逐点 MLP）", "Spherical PosEnc + Cross-Attn\nCompact Spherical Latent Modes"), TINT_BLUE, BLUE),
        (2.48, 0.88, _t(lang, "全局球面神经算子自注意力块\n捕获跨方位耳廓凹口与头影规律", "Global Spherical Self-Attn Operator\nLearns Pinna Notches & Head Shadow"), TINT_PURPLE, PURPLE),
        (1.36, 0.84, _t(lang, "一次并行解码全向稠密 HRTF\n联合优化对数谱失真 LSD + ILD", "One-Shot Dense Full-Sphere HRTF\nJoint LSD + Binaural ILD Loss"), TINT_GREEN, GREEN),
        (0.24, 0.84, _t(lang, "SONICOM / HUTUBS：提速 15×–373×\n免逐点重跑 MLP，支撑实时 6DoF", "SONICOM / HUTUBS: 15×–373× Faster\nZero Per-Query MLP · Real-Time 6DoF"), TINT_AMBER, AMBER),
    ]
    for y, h, lbl, fc, ec in steps:
        _draw_box(ax_r, 0.34, y, 9.32, h, lbl, fc=fc, ec=ec, fw="semibold" if y < 1.0 else "normal")
    for i in range(len(steps) - 1):
        y0 = steps[i][0] - 0.02
        y1 = steps[i + 1][0] + steps[i + 1][1] + 0.02
        _arrow(ax_r, (5.0, y0), (5.0, y1), color=CHARCOAL)

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Berebi et al. (2025, arXiv:2501.18227, Fig. 3–4) 与 Krishnan et al. (2026, SPARO, arXiv:2610.20400, Fig. 1)",
            "Redrawn after Berebi et al. (2025, arXiv:2501.18227, Fig. 3–4) & Krishnan et al. (2026, SPARO, arXiv:2610.20400, Fig. 1)",
        ),
    )
    return fig


# ===========================================================================
# 7. fig289: 3-Gen Air-Bone Fusion Evolution: EBEN / TRAMBA / VibOmni (Ch14)
# ===========================================================================
def build_fig289(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig, ax = plt.subplots(figsize=(9.15, 5.95), dpi=DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.065)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.45)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            f"三代气骨融合语音增强架构演进：EBEN（2023）{ar} TRAMBA（2024）{ar} VibOmni（2025）",
            f"3-Gen Air-Bone Fusion Evolution: EBEN (2023) {ar} TRAMBA (2024) {ar} VibOmni (2025)",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    cols = [
        (0.10, 3.08, AMBER, _t(lang, "第 1 代：EBEN (2023)", "Gen 1: EBEN (2023)")),
        (3.46, 3.08, BLUE, _t(lang, "第 2 代：TRAMBA (2024)", "Gen 2: TRAMBA (2024)")),
        (6.82, 3.08, GREEN, _t(lang, "第 3 代：VibOmni (2025)", "Gen 3: VibOmni (2025)")),
    ]
    for x, w, col, title in cols:
        _draw_container(ax, x, 0.14, w, 6.14, title, fc=AXES_BG, ec=col, title_color=col, title_y_pad=0.16)

    _arrow(ax, (3.20, 5.75), (3.44, 5.75), color=CHARCOAL, lw=1.6)
    _arrow(ax, (6.56, 5.75), (6.80, 5.75), color=CHARCOAL, lw=1.6)

    c1 = [
        (4.92, 0.78, _t(lang, "单骨导 16 kHz 输入\n(Vibravox 骨振母带)", "Bone-Only 16 kHz\n(Vibravox Sensor)"), TINT_NEUTRAL, CHARCOAL),
        (3.84, 0.84, _t(lang, "4 通道 PQMF 4× 降采样\n丢弃高频 3 带纯底噪\n仅留低频 $P=1$ @ 4 kHz", "4-Band PQMF (4× Down)\nDrop 3 Noisy High Bands\nKeep Low $P=1$ @ 4 kHz"), TINT_AMBER, AMBER),
        (2.68, 0.92, _t(lang, f"轻量因果 U-Net 生成器\n生成 4 带 {ar} PQMF 合成\n16 kHz 全带语音", f"Light Causal U-Net Gen\nPredict 4 Bands {ar} Synth\n16 kHz Full-Band"), TINT_BLUE, BLUE),
        (1.52, 0.92, _t(lang, "3 高频子带 + 1 MelGAN\nHinge 对抗 + 特征匹配\n+ 重构联合损失", "3 Sub-Band + 1 MelGAN\nHinge GAN + Feat-Match\n+ Reconstruction Loss"), TINT_PURPLE, PURPLE),
        (0.32, 0.92, _t(lang, "物理边界：脱离气导\n清擦音 /s/ vs /f/ 歧义\n易误扩咬合机械爆音", "Limit: No Air-Mic Cue\n/s/ vs /f/ Ambiguity\nTeeth-Click Artifacts"), TINT_RED, RED),
    ]
    for y, h, lbl, fc, ec in c1:
        _draw_box(ax, 0.28, y, 2.72, h, lbl, fc=fc, ec=ec)
    for i in range(len(c1) - 1):
        _arrow(ax, (1.64, c1[i][0] - 0.02), (1.64, c1[i + 1][0] + c1[i + 1][1] + 0.02))

    c2 = [
        (4.92, 0.78, _t(lang, "气导退化预训练 +\n少量骨导/IMU 微调", "Air Pretrain +\nLow-Shot Bone/IMU FT"), TINT_NEUTRAL, CHARCOAL),
        (3.84, 0.84, _t(lang, "1D 因果卷积编码器\n多尺度提取帧级声学\n与体传导振动包络", "1D Causal Conv Encoder\nMulti-Scale Acoustic &\nVibration Envelopes"), TINT_BLUE, BLUE),
        (2.68, 0.92, _t(lang, "逐层纯缩放 SAFiLM\n仅保留动态尺度 $\\gamma$\n略偏置保幅值稳态", "Scale-Only SAFiLM\nDynamic Scale $\\gamma$ Only\nNo Shift Bias Drift"), TINT_PURPLE, PURPLE),
        (1.52, 0.92, _t(lang, "瓶颈层 Mamba SSM\n$O(T)$ 线性复杂度\n长程基频与谐波建模", "Bottleneck Mamba SSM\n$O(T)$ Linear Context\nLong-Range Harmonics"), TINT_BLUE, BLUE),
        (0.32, 0.92, _t(lang, "实测：模型 < 20 MB\n推理提速最高 465×\nPESQ +7.3% · STOI +1.8%", "Result: < 20 MB Model\nUp to 465× Speedup\nPESQ +7.3% · STOI +1.8%"), TINT_GREEN, GREEN),
    ]
    for y, h, lbl, fc, ec in c2:
        _draw_box(ax, 3.64, y, 2.72, h, lbl, fc=fc, ec=ec, fw="semibold" if y < 1.0 else "normal")
    for i in range(len(c2) - 1):
        _arrow(ax, (5.00, c2[i][0] - 0.02), (5.00, c2[i + 1][0] + c2[i + 1][1] + 0.02))

    c3 = [
        (4.92, 0.78, _t(lang, "商用 TWS 双模实采\n16 kHz 气导 + 低采 IMU\n(800–1600 Hz)", "Commercial TWS Dual-In\n16 kHz Air + Low-Rate\nIMU (800–1600 Hz)"), TINT_NEUTRAL, CHARCOAL),
        (3.84, 0.84, _t(lang, "双支路因果编码器 +\nOVD 自语音谐波门控\n防旁人/脚步误触发", "Dual Causal Encoders +\nOVD Harmonic Gating\nBlocks Steps/Bystanders"), TINT_BLUE, BLUE),
        (2.68, 0.92, _t(lang, "跨模态门控注意力瓶颈\n强噪靠骨振锁基音掩膜\n高频靠气导补清擦音", "Cross-Modal Gated Attn\nIMU Locks Pitch in Noise\nAir Restores Fricatives"), TINT_PURPLE, PURPLE),
        (1.52, 0.92, _t(lang, "佩戴松紧自适应加权\n复杂环境无缝回退\n因果复谱掩码重构", "Fit-Drift Adaptive Mix\nGraceful Loose-Fit Drop\nCausal Complex Mask"), TINT_AMBER, AMBER),
        (0.32, 0.92, _t(lang, "实测：PESQ +21%\nSI-SDR +26% · WER −40%\n端侧推理延迟降 31×", "Result: PESQ +21%\nSI-SDR +26% · WER −40%\nMobile Latency 31× Less"), TINT_GREEN, GREEN),
    ]
    for y, h, lbl, fc, ec in c3:
        _draw_box(ax, 7.00, y, 2.72, h, lbl, fc=fc, ec=ec, fw="semibold" if y < 1.0 else "normal")
    for i in range(len(c3) - 1):
        _arrow(ax, (8.36, c3[i][0] - 0.02), (8.36, c3[i + 1][0] + c3[i + 1][1] + 0.02))

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Hauret et al. (2023, EBEN, Fig. 1), Sui et al. (2024, TRAMBA, Fig. 2) 与 He et al. (2025, VibOmni, Fig. 3)",
            "Redrawn after Hauret et al. (2023, EBEN, Fig. 1), Sui et al. (2024, TRAMBA, Fig. 2) & He et al. (2025, VibOmni, Fig. 3)",
        ),
    )
    return fig


# ===========================================================================
# 8. fig290: Sound Bubbles (Nature Elec 2024) & Falcon (NeurIPS 2026) (Ch15)
# ===========================================================================
def build_fig290(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig, ax = plt.subplots(figsize=(9.15, 5.95), dpi=DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.065)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.40)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "条件目标提取双旗舰：Sound Bubbles 距离气泡与 Falcon 流式音视频 TSE",
            "Conditional TSE Flagships: Sound Bubbles Distance Bubble & Falcon Streaming AV-TSE",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    # --- Left Column: Sound Bubbles (x=0.08..4.84) ---
    _draw_container(
        ax,
        0.08,
        0.14,
        4.76,
        6.12,
        _t(lang, "(a) Sound Bubbles（6 麦 8 ms 距离气泡）", "(a) Sound Bubbles (6-Mic 8 ms Bubble)"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        title_y_pad=0.16,
    )

    # Top mini physical diagram inside left column (x=0.26..4.66, y=4.28..5.72)
    _draw_container(ax, 0.26, 4.28, 4.40, 1.44, "", fc=PAPER_BG, ec=BORDER, radius=0.14, zorder=2)
    bx, by = 1.06, 5.00
    bubble = Circle((bx, by), radius=0.52, facecolor=TINT_BLUE, edgecolor=BLUE, lw=1.35, ls="--", zorder=3)
    head = Circle((bx, by), radius=0.19, facecolor=AXES_BG, edgecolor=CHARCOAL, lw=1.15, zorder=4)
    ax.add_patch(bubble)
    ax.add_patch(head)
    for ang_deg in (-150, -90, -30, 30, 90, 150):
        rad = math.radians(ang_deg)
        ax.plot(bx + 0.22 * math.cos(rad), by + 0.22 * math.sin(rad), marker="o", ms=3.5, color=BLUE, zorder=5)
    ax.plot(bx + 0.30, by + 0.20, marker="^", ms=6.0, color=GREEN, zorder=6)
    ax.plot(bx + 0.72, by - 0.16, marker="X", ms=6.5, color=RED, zorder=6)

    # Clean legend markers inside diagram (zero missing glyphs, well inside x=4.66)
    ax.plot(2.12, 4.72, marker="^", ms=5.8, color=GREEN, zorder=6)
    ax.plot(2.12, 4.45, marker="X", ms=6.0, color=RED, zorder=6)
    ax.text(
        2.06,
        5.32,
        _t(lang, "跨头 6 麦 (18–22 cm)\n$r_0\\in\\{1.0,1.5,2.0\\}$ m", "6-Mic (18–22 cm)\n$r_0\\in\\{1.0,1.5,2.0\\}$ m"),
        ha="left",
        va="center",
        fontsize=FS_BODY,
        color=INK,
        zorder=5,
    )
    ax.text(
        2.28,
        4.72,
        _t(lang, "气泡内目标保真", "Inside Preserved"),
        ha="left",
        va="center",
        fontsize=FS_BODY,
        color=GREEN,
        fontweight="semibold",
        zorder=5,
    )
    ax.text(
        2.28,
        4.45,
        _t(lang, "气泡外抑 49 dB", "Outside −49 dB"),
        ha="left",
        va="center",
        fontsize=FS_BODY,
        color=RED,
        fontweight="semibold",
        zorder=5,
    )

    sb_steps = [
        (3.20, 0.80, _t(lang, "6 麦 8 ms 块 STFT (288/192)\n提取复谱 + 跨麦 IPD / ILD 梯度", "6-Mic 8 ms STFT (288/192)\nComplex Spec + IPD / ILD Grads"), TINT_NEUTRAL, CHARCOAL),
        (2.08, 0.88, _t(lang, "轻量因果 TF-GridNet 变体\nFreq-LSTM + 严格因果 Time-LSTM\n+ 半径 FiLM: $\\gamma(r_0)\\odot H+\\beta(r_0)$", "Causal Light TF-GridNet\nFreq-LSTM + Causal Time-LSTM\n+ Radius FiLM: $\\gamma(r_0)\\odot H+\\beta(r_0)$"), TINT_PURPLE, PURPLE),
        (1.06, 0.78, _t(lang, f"复掩码 [1, 2, 145, T] {ar} OLA\n静音能量地板防无目标泄漏", f"Complex Mask [1,2,145,T] {ar} OLA\nSilent Floor Blocks Empty Zone"), TINT_GREEN, GREEN),
        (0.28, 0.58, _t(lang, "嵌入式 CPU：6.36 ms / 8 ms 块", "Embedded CPU: 6.36 ms / 8 ms Block"), TINT_AMBER, AMBER),
    ]
    for y, h, lbl, fc, ec in sb_steps:
        _draw_box(ax, 0.26, y, 4.40, h, lbl, fc=fc, ec=ec, fw="semibold" if y < 0.6 else "normal")
    _arrow(ax, (2.46, 4.26), (2.46, 4.02), color=BLUE)
    for i in range(len(sb_steps) - 1):
        _arrow(ax, (2.46, sb_steps[i][0] - 0.02), (2.46, sb_steps[i + 1][0] + sb_steps[i + 1][1] + 0.02))

    # --- Right Column: Falcon AV-TSE + Occlusion Retention (x=5.02..9.92) ---
    _draw_container(
        ax,
        5.02,
        0.14,
        4.90,
        6.12,
        _t(lang, "(b) Falcon 流式 AV-TSE 与遮挡保持（~0.5M）", "(b) Falcon Streaming AV-TSE (~0.5M)"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        title_y_pad=0.16,
    )

    _draw_box(
        ax,
        5.22,
        4.94,
        2.16,
        0.78,
        _t(lang, "混合音频流 $x$\n严格因果分块 STFT", "Audio Stream $x$\nCausal Block STFT"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _draw_box(
        ax,
        7.56,
        4.94,
        2.16,
        0.78,
        _t(lang, "唇部 ROI 视频 $V$\n轻因果视觉编码器", "Lip ROI Video $V$\nLight Causal Vision"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )

    _draw_box(
        ax,
        5.22,
        3.64,
        4.50,
        0.96,
        _t(
            lang,
            "单通多尺度 T-F 编码器 + 跨模态门控融合\n（无多层循环堆叠延迟，隐空间分离目标与干扰）",
            "Single-Pass Multi-Scale T-F Enc + AV Fusion\n(Zero Multi-Layer Stack Delay)",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _arrow(ax, (6.30, 4.92), (6.30, 4.62), color=BLUE)
    _arrow(ax, (8.64, 4.92), (8.64, 4.62), color=PURPLE)

    _draw_box(
        ax,
        5.22,
        2.36,
        2.16,
        1.00,
        _t(lang, "仅训练期对比损失\n推开目标/干扰余弦\n零推理额外开销", "Train-Only Contrastive\nPushes Target/Noise\nZero Infer Overhead"),
        fc=TINT_AMBER,
        ec=AMBER,
    )
    _draw_box(
        ax,
        7.56,
        2.36,
        2.16,
        1.00,
        _t(lang, "遮挡保持 (MoMuSE)\n动量声纹记忆 $\\vec{m}_t$\n侧脸/遮挡无缝接管", "Occlusion Retention\nMomentum Emb $\\vec{m}_t$\nHolds on Lip Block"),
        fc=TINT_RED,
        ec=RED,
    )
    _arrow(ax, (6.30, 3.62), (6.30, 3.38), color=AMBER, ls="--")
    _arrow(ax, (8.64, 3.62), (8.64, 3.38), color=RED, style="<|-|>")

    _draw_box(
        ax,
        5.22,
        1.24,
        4.50,
        0.84,
        _t(
            lang,
            f"因果多尺度 T-F 解码器 {ar} 目标语音 $\\hat{{y}}$\n（RealSSA：1–5 近场 + 10–15 远场干扰验证）",
            f"Causal Multi-Scale T-F Decoder {ar} Target $\\hat{{y}}$\n(Verified on RealSSA Multi-Interferer Bench)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
    )
    _arrow(ax, (7.47, 2.34), (7.47, 2.10), color=GREEN)

    _draw_box(
        ax,
        5.22,
        0.28,
        4.50,
        0.74,
        _t(
            lang,
            "比因果 AV-TF-GridNet：参数 −91.9%\n算力暴降 20.2× · GPU 延迟 51.3 ms (11.1×)",
            "vs Causal AV-TF-GridNet: −91.9% Params\n20.2× Less MACs · 51.3 ms GPU Latency (11.1×)",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fw="semibold",
    )
    _arrow(ax, (7.47, 1.22), (7.47, 1.04), color=AMBER)

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Chen et al. (Nature Electronics 2024, Fig. 1–2) 与 Falcon (NeurIPS 2026, 2610.32749, Fig. 2)",
            "Redrawn after Chen et al. (Nature Electronics 2024, Fig. 1–2) & Falcon (NeurIPS 2026, 2610.32749, Fig. 2)",
        ),
    )
    return fig


# ===========================================================================
# 9. fig291: DiariZen-s80, Streaming Sortformer v2, SE-DiCoW (Ch15)
# ===========================================================================
def build_fig291(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig, ax = plt.subplots(figsize=(9.15, 5.95), dpi=DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.065)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.45)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "现代会议日志与转写三联架构：DiariZen-s80、Sortformer v2 与 SE-DiCoW",
            "Modern Meeting Diarization & ASR Triad: DiariZen-s80, Sortformer v2 & SE-DiCoW",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    _draw_container(
        ax,
        0.10,
        4.34,
        9.80,
        1.94,
        _t(
            lang,
            "(a) DiariZen-Large-s80（2025）：先微调后 80% 剪枝 WavLM + Conformer Powerset + VBx",
            "(a) DiariZen-Large-s80 (2025): 80%-Pruned WavLM-Large + Conformer Powerset + VBx",
        ),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        title_y_pad=0.14,
    )
    y1, h1 = 4.50, 1.26
    r1 = [
        (0.26, 2.26, _t(lang, f"80% 剪枝 WavLM-Large\n316.6M {ar} 63.3M 参数\n3.8 GMACs/s (提速 4×)", f"80% Pruned WavLM-L\n316.6M {ar} 63.3M Params\n3.8 GMACs/s (4× Faster)"), TINT_BLUE, BLUE),
        (2.78, 2.18, _t(lang, "Conformer 分割 (6.1M)\n7 类互斥 Powerset\n消灭双阈值调参", "Conformer Seg (6.1M)\n7-Class Powerset\nZero-Threshold Output"), TINT_PURPLE, PURPLE),
        (5.22, 2.08, _t(lang, "非重叠单人段提取\nWeSpeaker ResNet34\n+ 全局 VBx 聚类", "Single-Spk Segments\nWeSpeaker ResNet34\n+ Global VBx Cluster"), TINT_AMBER, AMBER),
        (7.56, 2.16, _t(lang, "0s-Collar DER SOTA\nAMI 13.9% · Ali 10.8%\nDIHARD III 14.5%", "0s-Collar DER SOTA\nAMI 13.9% · Ali 10.8%\nDIHARD III 14.5%"), TINT_GREEN, GREEN),
    ]
    for x, w, lbl, fc, ec in r1:
        _draw_box(ax, x, y1, w, h1, lbl, fc=fc, ec=ec, fw="semibold" if x > 7.0 else "normal")
    for i in range(len(r1) - 1):
        _arrow(ax, (r1[i][0] + r1[i][1] + 0.02, y1 + h1 * 0.5), (r1[i + 1][0] - 0.02, y1 + h1 * 0.5))

    _draw_container(
        ax,
        0.10,
        2.22,
        9.80,
        1.94,
        _t(
            lang,
            "(b) Streaming Sortformer v2（2025）：AOSC 到达序缓存 + FIFO 队列亚秒流式日志",
            "(b) Streaming Sortformer v2 (2025): AOSC Arrival-Order Cache + FIFO Sub-Second Streaming",
        ),
        fc=AXES_BG,
        ec=PURPLE,
        title_color=PURPLE,
        title_y_pad=0.14,
    )
    y2, h2 = 2.38, 1.24
    r2 = [
        (0.26, 2.06, _t(lang, "NEST Fast-Conformer\n109M · 8× 下采样\n1 帧 = 80 ms 流式", "NEST Fast-Conformer\n109M · 8× Subsample\n1 Frame = 80 ms"), TINT_NEUTRAL, CHARCOAL),
        (2.58, 2.66, _t(lang, "固定上限上下文拼接\n[AOSC ≤188 | FIFO ≤188 | C | R]\n高纯单讲帧回填 AOSC", f"Bounded Context Concat\n[AOSC ≤188 | FIFO ≤188 | C | R]\nTop-Pure Frames {ar} AOSC"), TINT_PURPLE, PURPLE),
        (5.50, 2.00, _t(lang, "Transformer + Sort Loss\n按首讲时间固定 4 槽\n防跨块置换翻转", "Transformer + Sort Loss\nArrival-Ordered 4 Slots\nZero Cross-Chunk Swap"), TINT_BLUE, BLUE),
        (7.76, 1.96, _t(lang, "延迟 0.32 s / 1.04 s\nRTF 0.093 · DER 14.5%\n红线：硬限 ≤4 人", "Delay 0.32 / 1.04 s\nRTF 0.093 · DER 14.5%\nLimit: ≤4 Speakers"), TINT_RED, RED),
    ]
    for x, w, lbl, fc, ec in r2:
        _draw_box(ax, x, y2, w, h2, lbl, fc=fc, ec=ec, fw="semibold" if x > 7.5 else "normal")
    for i in range(len(r2) - 1):
        _arrow(ax, (r2[i][0] + r2[i][1] + 0.02, y2 + h2 * 0.5), (r2[i + 1][0] - 0.02, y2 + h2 * 0.5))

    _draw_container(
        ax,
        0.10,
        0.10,
        9.80,
        1.94,
        _t(
            lang,
            "(c) SE-DiCoW（2025–2026）：STNO 四态概率 + FDDT 调制 Whisper 与自注册抗重叠",
            "(c) SE-DiCoW (2025–2026): STNO 4-State Mask + FDDT Whisper Modulation & Self-Enrollment",
        ),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        title_y_pad=0.14,
    )
    y3, h3 = 0.26, 1.26
    r3 = [
        (0.26, 2.24, _t(lang, f"上游帧概率 $p_{{t,j}}$ {ar} STNO\n静音 $S_t$ / 单讲 $T_t$\n重叠 $O_t$ / 非目标 $N_t$", f"Diar Prob $p_{{t,j}}$ {ar} STNO\nSilence $S_t$ / Target $T_t$\nOverlap $O_t$ / Non $N_t$"), TINT_AMBER, AMBER),
        (2.76, 2.38, _t(lang, "Whisper 各层 FDDT 仿射\n$\\Sigma_c (\\mathbf{W}_c^l \\vec{z}^l+\\vec{b}_c^l)c_t$\n初值 $\\mathbf{W}_T=\\mathbf{I}$ 零损透传", "Layerwise FDDT Affine\n$\\Sigma_c (\\mathbf{W}_c^l \\vec{z}^l+\\vec{b}_c^l)c_t$\nInit $\\mathbf{W}_T=\\mathbf{I}$ Pass-Thru"), TINT_BLUE, BLUE),
        (5.40, 2.12, _t(lang, f"SE-DiCoW 自注册\n截高纯 $T_t$ 段 {ar} $\\mathbf{{E}}_{{\\mathrm{{self}}}}$\nCrossAttn 破重度重叠", f"SE-DiCoW Self-Enroll\nPeak $T_t$ Clip {ar} $\\mathbf{{E}}_{{\\mathrm{{self}}}}$\nCrossAttn Solves Overlap"), TINT_PURPLE, PURPLE),
        (7.78, 1.94, _t(lang, "Whisper 解码 (QKb)\nAMI 18.5% tcpWER\nNOTSOFAR 26.2%", "Whisper Dec (QKb)\nAMI 18.5% tcpWER\nNOTSOFAR 26.2%"), TINT_GREEN, GREEN),
    ]
    for x, w, lbl, fc, ec in r3:
        _draw_box(ax, x, y3, w, h3, lbl, fc=fc, ec=ec, fw="semibold" if x > 7.5 else "normal")
    for i in range(len(r3) - 1):
        _arrow(ax, (r3[i][0] + r3[i][1] + 0.02, y3 + h3 * 0.5), (r3[i + 1][0] - 0.02, y3 + h3 * 0.5))

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Han et al. (2025, DiariZen, Fig. 1), Park et al. (2025, Sortformer v2, Fig. 2) 与 Polok et al. (2026, SE-DiCoW)",
            "Redrawn after Han et al. (2025, DiariZen, Fig. 1), Park et al. (2025, Sortformer v2, Fig. 2) & Polok et al. (2026, SE-DiCoW)",
        ),
    )
    return fig


# ===========================================================================
# 10. fig292: Full-Duplex & Spatial-Native Speech LLM Interface + TTFA (Ch15)
# ===========================================================================
def build_fig292(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    ar = _arr(lang)
    fig = plt.figure(figsize=(9.25, 6.25), dpi=DPI)
    gs = GridSpec(
        2,
        1,
        figure=fig,
        height_ratios=[1.22, 1.0],
        left=0.02,
        right=0.98,
        top=0.895,
        bottom=0.145,
        hspace=0.34,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全双工与空间原生语音大模型前端接口剖析及首字延迟（TTFA）分布",
            "Full-Duplex & Spatial-Native Speech LLM Front-End Interface & TTFA Breakdown",
        ),
        fontsize=FS_SUP,
        y=0.962,
    )

    ax_top = fig.add_subplot(gs[0, 0])
    ax_top.set_xlim(0.0, 10.0)
    ax_top.set_ylim(0.0, 4.55)
    ax_top.axis("off")

    _draw_container(
        ax_top,
        0.04,
        0.06,
        9.92,
        4.42,
        _t(
            lang,
            "(a) 全双工三轨前端接口（保护 Codec 词元 + 毫秒防自打断 + 空间元数据直通）",
            "(a) 3-Track Full-Duplex Front-End (Codec Protection + ms Barge-In + Spatial Metadata)",
        ),
        fc=AXES_BG,
        ec=BORDER,
        title_color=BLUE,
        title_y_pad=0.16,
    )

    _draw_box(
        ax_top,
        0.18,
        1.48,
        1.32,
        1.68,
        _t(lang, "多麦阵列 +\n扬声器参考\n同源时钟", "Mic Array +\nSpeaker Ref\nShared Clock"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _draw_box(
        ax_top,
        1.74,
        1.48,
        1.60,
        1.68,
        _t(lang, "WebRTC AEC3\n+ 轻量 RES\n严防 −20 dB\n回声自打断", "WebRTC AEC3\n+ Light RES\nBlocks −20 dB\nSelf-Echo Loop"),
        fc=TINT_RED,
        ec=RED,
    )
    _arrow(ax_top, (1.52, 2.32), (1.72, 2.32), color=CHARCOAL)

    _draw_box(
        ax_top,
        3.68,
        2.86,
        3.86,
        1.02,
        _t(
            lang,
            "① 保真音频轨：线性空间波束 + OA 0.10–0.16\n保护 Mimi / EnCodec 离散声学词元与副语言",
            "1. Fidelity Track: Linear BF + OA 0.10–0.16\nPreserves Mimi / EnCodec Tokens & Prosody",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _draw_box(
        ax_top,
        3.68,
        1.60,
        3.86,
        1.06,
        _t(
            lang,
            f"② 打断控制轨：TEN-VAD (306 KiB) + Echo Guard\nSmart Turn 判 Keep/Yield {ar} <20 ms 止音",
            f"2. Barge-In: TEN-VAD (306 KiB) + Echo Guard\nSmart Turn Keep/Yield {ar} <20 ms Flush",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
    )
    _draw_box(
        ax_top,
        3.68,
        0.32,
        3.86,
        1.08,
        _t(
            lang,
            "③ 空间元数据轨（Spatial-AST / BAT）\n同步注入方位角 $\\hat{\\theta}$、仰角 $\\hat{\\phi}$、距离 $\\hat{r}$ 与 ID",
            "3. Spatial Metadata (Spatial-AST / BAT)\nStreams Azim $\\hat{\\theta}$, Elev $\\hat{\\phi}$, Dist $\\hat{r}$, ID",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )

    _arrow(ax_top, (3.36, 2.74), (3.66, 3.36), color=BLUE)
    _arrow(ax_top, (3.36, 2.32), (3.66, 2.13), color=AMBER)
    _arrow(ax_top, (3.36, 1.90), (3.66, 0.86), color=PURPLE)

    _draw_box(
        ax_top,
        7.86,
        0.44,
        1.94,
        3.44,
        _t(
            lang,
            "原生全双工\n语音大模型\nMoshi (12.5 Hz)\nQwen3-Omni\nFreeze-Omni\nSpatial-AST\nTTFA 200–350 ms",
            "Full-Duplex\nSpeech LLM\nMoshi (12.5 Hz)\nQwen3-Omni\nFreeze-Omni\nSpatial-AST\nTTFA 200–350 ms",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
        linespacing=1.18,
    )
    _arrow(ax_top, (7.56, 3.36), (7.84, 3.05), color=BLUE)
    _arrow(ax_top, (7.56, 2.13), (7.84, 2.13), color=AMBER, style="<|-|>")
    _arrow(ax_top, (7.56, 0.86), (7.84, 1.25), color=PURPLE)

    # --- Bottom Panel (b): Stacked TTFA Latency Distribution Bar Chart ---
    ax_bot = fig.add_subplot(gs[1, 0])
    pos = ax_bot.get_position()
    ax_bot.set_position([0.235, pos.y0, 0.735, pos.height])
    _clean_ax(ax_bot, grid=True)
    ax_bot.grid(axis="y", visible=False)

    systems = [
        _t(lang, f"传统半双工级联\n(VAD{ar}ASR{ar}LLM{ar}TTS)", f"Half-Duplex Cascade\n(VAD{ar}ASR{ar}LLM{ar}TTS)"),
        _t(lang, "Freeze-Omni\n(冻结 LLM + 状态头)", "Freeze-Omni\n(Frozen LLM + State)"),
        _t(lang, "Qwen3-Omni\n(Thinker-Talker)", "Qwen3-Omni\n(Thinker-Talker)"),
        _t(lang, "Moshi 原生全双工\n(12.5 Hz Mimi 实测)", "Moshi Full-Duplex\n(12.5 Hz Mimi L4)"),
    ]
    c_fe = np.array([150.0, 65.0, 34.0, 25.0])
    c_enc = np.array([320.0, 180.0, 50.0, 45.0])
    c_llm = np.array([380.0, 390.0, 150.0, 110.0])
    c_out = np.array([250.0, 110.0, 46.0, 20.0])
    totals = c_fe + c_enc + c_llm + c_out

    y = np.arange(len(systems))
    bh = 0.56
    ax_bot.barh(y, c_fe, height=bh, color=BLUE, edgecolor=INK, lw=0.6, label=_t(lang, "前端 AEC/VAD", "Front-End AEC/VAD"))
    ax_bot.barh(y, c_enc, left=c_fe, height=bh, color=AMBER, edgecolor=INK, lw=0.6, label=_t(lang, "编码 / 识别 / 回合", "Encode / ASR / Turn"))
    ax_bot.barh(y, c_llm, left=c_fe + c_enc, height=bh, color=PURPLE, edgecolor=INK, lw=0.6, label=_t(lang, "大模型首包推理", "LLM First-Token"))
    ax_bot.barh(y, c_out, left=c_fe + c_enc + c_llm, height=bh, color=GREEN, edgecolor=INK, lw=0.6, label=_t(lang, "Codec 合成 / 播音", "Codec / Playback"))

    # Highlight 200-350 ms natural full-duplex TTFA target band (distinct soft mint tint)
    ax_bot.axvspan(200.0, 350.0, color="#CFECE1", alpha=0.85, zorder=0)

    extra_notes = [
        _t(lang, "1,100 ms (典型 1.1–4.0 s)", "1,100 ms (typical 1.1–4.0 s)"),
        _t(lang, "~745 ms (实验实测)", "~745 ms (measured)"),
        _t(lang, "~280 ms (冷启动理论 234 ms)", "~280 ms (234 ms cold theory)"),
        _t(lang, "~200 ms (理论 160 ms)", "~200 ms (160 ms theory)"),
    ]
    for i, (tot, note) in enumerate(zip(totals, extra_notes)):
        tx = max(tot + 20.0, 372.0) if i >= 2 else tot + 20.0
        ax_bot.text(
            tx,
            y[i],
            note,
            va="center",
            ha="left",
            fontsize=FS_BODY,
            fontweight="semibold" if i >= 2 else "normal",
            color=GREEN if i >= 2 else INK,
        )

    ax_bot.set_yticks(y)
    ax_bot.set_yticklabels(systems, fontsize=FS_BODY, color=INK)
    ax_bot.invert_yaxis()
    ax_bot.set_xlim(0.0, 1550.0)
    ax_bot.set_ylim(3.55, -0.58)
    ax_bot.set_xlabel(_t(lang, "端到端首字响应延迟 TTFA（ms，绿带：200–350 ms 自然目标）", "End-to-End TTFA (ms; Green Band: 200–350 ms Target)"), fontsize=FS_BODY)
    ax_bot.set_title(
        _t(lang, "(b) 主流全双工与级联架构 TTFA 延迟分解对照", "(b) TTFA Latency Breakdown: Full-Duplex vs Cascade"),
        fontsize=FS_HEAD,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=6,
    )
    ax_bot.legend(
        loc="lower right",
        ncol=2,
        fontsize=FS_BODY,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        columnspacing=0.9,
        handletextpad=0.35,
    )

    _add_attribution(
        fig,
        _t(
            lang,
            "改绘自 Moshi (2410.00037, Fig. 1), Freeze-Omni (2411.00774), Qwen3-Omni (2509.17765) 与 Spatial-AST",
            "Redrawn after Moshi (2410.00037, Fig. 1), Freeze-Omni (2411.00774), Qwen3-Omni (2509.17765) & Spatial-AST",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Registry, provenance metadata, validation & CLI
# ---------------------------------------------------------------------------
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig283_gtcrn_and_fastenhancer_arch.png": build_fig283,
    "fig284_urgent25_disc_vs_gen_pareto.png": build_fig284,
    "fig285_damas_fistanet_and_said_arch.png": build_fig285,
    "fig286_vararray_flexio_mntango_arch.png": build_fig286,
    "fig287_compressed_bss_rd_crlb.png": build_fig287,
    "fig288_bsm_imagls_and_sparo_arch.png": build_fig288,
    "fig289_eben_tramba_vibomni_arch.png": build_fig289,
    "fig290_sound_bubbles_and_falcon_arch.png": build_fig290,
    "fig291_diarizen_sortformer_dicow_arch.png": build_fig291,
    "fig292_fullduplex_speech_llm_interface.png": build_fig292,
}

FIGURE_FILENAMES: tuple[str, ...] = tuple(FIGURE_BUILDERS.keys())


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_metadata(filename: str, lang: str) -> dict[str, str]:
    self_path = Path(__file__).resolve()
    style_path = ROOT / "scripts/plot_style.py"
    inputs = {
        SOURCE_SCRIPT_REL: _sha256_file(self_path),
        "scripts/plot_style.py": _sha256_file(style_path),
    }
    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": SOURCE_SCRIPT_REL,
        "SourceScriptDigest": _sha256_file(self_path),
        "Language": lang,
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def _check_english_purity(fig: matplotlib.figure.Figure) -> list[str]:
    offenders: list[str] = []
    seen: set[int] = set()
    for artist in fig.findobj(matplotlib.text.Text, include_self=True):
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
    for artist in fig.findobj(matplotlib.text.Text, include_self=True):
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
    return offenders


def _matches_only(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_") or filename.startswith(tok):
            return True
    return False


def generate(langs: tuple[str, ...], only_tokens: list[str] | None = None) -> int:
    failures: list[str] = []
    for lang in langs:
        apply_book_style(lang=lang)
        plt.rcParams["figure.dpi"] = DPI
        plt.rcParams["savefig.dpi"] = DPI
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)

        for fname, builder in FIGURE_BUILDERS.items():
            if not _matches_only(fname, only_tokens):
                continue
            fig = builder(lang)
            fig.patch.set_facecolor(PAPER_BG)
            suptitle_obj = getattr(fig, "_suptitle", None)
            if suptitle_obj is not None and suptitle_obj.get_text():
                suptitle_obj.set_text(strip_figure_prefix(suptitle_obj.get_text()))

            issues = check_figure_text_collisions(fig, strict_gates=True)
            cjk_hits = _check_english_purity(fig) if lang == "en" else []
            hyg_hits = _check_markup_hygiene(fig, lang)

            meta = build_metadata(fname, lang)
            dest = out_dir / fname
            try:
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=True,
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=0.09,
                    facecolor=PAPER_BG,
                    close=True,
                    strict_layout=False,
                )
            except FigureLayoutError as exc:
                failures.append(f"{out_dir.name}/{fname}: {exc}")
                plt.close(fig)
                continue

            os.chmod(dest, 0o644)
            size_kib = dest.stat().st_size / 1024.0
            with Image.open(dest) as img:
                px_w, px_h = img.size
                mode = img.mode
            w_in = px_w / float(DPI)
            h_in = px_h / float(DPI)

            tags: list[str] = []
            if issues:
                tags.append(f"GATES={len(issues)}")
                for it in issues[:6]:
                    failures.append(f"{out_dir.name}/{fname} [{it.get('gate')}/{it['kind']}]: {it['detail']}")
            if cjk_hits:
                tags.append(f"CJK={len(cjk_hits)}")
                failures.append(f"{out_dir.name}/{fname} CJK leak: {cjk_hits[:3]}")
            if hyg_hits:
                tags.append(f"HYGIENE={len(hyg_hits)}")
                failures.append(f"{out_dir.name}/{fname} hygiene: {hyg_hits[:3]}")
            if not (MIN_WIDTH_IN <= w_in <= MAX_WIDTH_IN):
                tags.append(f"WIDTH={w_in:.2f}in")
                failures.append(f"{out_dir.name}/{fname} width {w_in:.2f} in outside [{MIN_WIDTH_IN}, {MAX_WIDTH_IN}]")
            if size_kib > MAX_SIZE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB>{MAX_SIZE_KIB:.0f}")
                failures.append(f"{out_dir.name}/{fname} size {size_kib:.1f} KiB > {MAX_SIZE_KIB} KiB")

            tag_str = ", ".join(tags) if tags else "OK"
            print(
                f"{out_dir.name}/{fname:46s} {size_kib:6.1f} KiB  {mode:2s}  "
                f"{px_w}x{px_h} ({w_in:.2f}x{h_in:.2f} in)  [{tag_str}]"
            )

    if failures:
        print(f"\nFAILED ({len(failures)} issue(s)):", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1
    print("\nALL FIGURES PASSED GATES A–E, CJK PURITY, SIZE <= 180 KiB & METADATA.")
    return 0


def check_existing(langs: tuple[str, ...], only_tokens: list[str] | None = None) -> int:
    """Read-only verification of all generated PNGs, dimensions, sizes, and PNG metadata."""
    failures: list[str] = []
    checked = 0
    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for fname in FIGURE_FILENAMES:
            if not _matches_only(fname, only_tokens):
                continue
            dest = out_dir / fname
            rel = f"{out_dir.name}/{fname}"
            if not dest.is_file():
                failures.append(f"{rel}: missing file")
                continue
            size_kib = dest.stat().st_size / 1024.0
            expected = build_metadata(fname, lang)
            with Image.open(dest) as img:
                px_w, px_h = img.size
                mode = img.mode
                info = dict(img.info)
            w_in = px_w / float(DPI)
            h_in = px_h / float(DPI)

            item_errs: list[str] = []
            if mode != "P":
                item_errs.append(f"mode={mode!r} (expected 256-color 'P')")
            if not (MIN_WIDTH_IN <= w_in <= MAX_WIDTH_IN):
                item_errs.append(f"width={w_in:.2f}in out of [{MIN_WIDTH_IN}, {MAX_WIDTH_IN}]")
            if size_kib > MAX_SIZE_KIB:
                item_errs.append(f"size={size_kib:.1f}KiB > {MAX_SIZE_KIB:.0f}KiB")
            for k, exp_v in expected.items():
                got_v = info.get(k)
                if got_v != exp_v:
                    item_errs.append(f"meta[{k}] mismatch")

            status = "OK" if not item_errs else "; ".join(item_errs)
            print(f"[CHECK] {rel:52s} {size_kib:6.1f} KiB  {mode:2s}  {px_w}x{px_h} ({w_in:.2f}x{h_in:.2f} in)  [{status}]")
            if item_errs:
                failures.append(f"{rel}: {status}")
            checked += 1

    if failures:
        print(f"\nCHECK FAILED ({len(failures)}/{checked}):", file=sys.stderr)
        for msg in failures:
            print(f"  - {msg}", file=sys.stderr)
        return 1
    print(f"\nCHECK PASSED ({checked} PNGs verified: 200 DPI, 256-color P, <= 180 KiB, metadata exact).")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or verify v3 Part 3 paper redraws (fig283–fig292).")
    parser.add_argument("--lang", choices=("zh", "en", "both"), default="both", help="Target language(s).")
    parser.add_argument("--only", default="", help="Comma-separated figure prefixes/filenames to process.")
    parser.add_argument("--check", action="store_true", help="Read-only verification of generated PNGs and metadata.")
    parser.add_argument("--list", action="store_true", help="List managed figure filenames and exit.")
    args = parser.parse_args(argv)

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0

    langs = ("zh", "en") if args.lang == "both" else (args.lang,)
    only_tokens = [tok.strip() for tok in args.only.split(",") if tok.strip()] or None

    if args.check:
        return check_existing(langs, only_tokens)
    return generate(langs, only_tokens)


if __name__ == "__main__":
    raise SystemExit(main())
