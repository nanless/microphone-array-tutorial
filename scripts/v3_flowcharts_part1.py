# -*- coding: utf-8 -*-
"""v3.0 Native Bilingual Vector Flowcharts — Part 1 (Ch01–Ch05: fig221–fig231).

Generates 11 publication-grade native bilingual vector flowcharts (22 PNGs total:
11 Chinese under ``figures/`` and 11 English under ``figures_en/``) for Chapters
01–05 of *Microphone Array Signal Processing: From Foundations to Industrial
Practice*.

Visual & Quality Contract:
- Reuses warm academic paper palette (``#FAF9F6``), six-color semantic tokens,
  bilingual font stacks, pixel-exact text wrapping, strict Gate A–E collision
  checker, and atomic 256-color indexed PNG saver from ``scripts/plot_style.py``.
- Canvas width 9.2 in (saved <= 9.4 in <= MAX_FIGURE_WIDTH=9.5 in), 200 DPI,
  256-color indexed PNG, target <= 180 KiB per file (hard check <= 250 KiB).
- Every visible text element >= 10.7 pt on the 9.2 in canvas, ensuring >= 7.56 pt
  (>= 7.5 pt) at A4 text width (6.5 in).
- Enforces zero CJK / fullwidth leaks in English figures (``_assert_zero_cjk``),
  zero ASCII ``->`` arrows, zero double spaces, and zero text overlap / clipping.
- Embeds canonical ``PngInfo`` provenance metadata compatible with
  ``scripts/quality_check{,_en}.py``:
    - ``SourceScript="scripts/v3_flowcharts_part1.py"``
    - ``FigureFilename=<name>``
    - ``SourceScriptDigest=<sha256>``
    - ``GeneratorInputs=json.dumps({"scripts/v3_flowcharts_part1.py": ..., "scripts/plot_style.py": ...})``

Usage (from repository root):
    .venv/bin/python scripts/v3_flowcharts_part1.py --lang both
    .venv/bin/python scripts/v3_flowcharts_part1.py --lang zh --only fig221,fig229
    .venv/bin/python scripts/v3_flowcharts_part1.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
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
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
import matplotlib.pyplot as plt
import matplotlib.text as mtext
from PIL import Image

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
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
        _measure_text_px,
        _wrap_text_to_px,
        apply_book_style,
        build_figure_metadata,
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
        COLOR_TO_TINT,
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
        _measure_text_px,
        _wrap_text_to_px,
        apply_book_style,
        build_figure_metadata,
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Constants & Typography Hierarchy (all visible text >= 10.7 pt -> >= 7.56 pt A4)
# ---------------------------------------------------------------------------
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"
SOURCE_SCRIPT_REL = "scripts/v3_flowcharts_part1.py"
PLOT_STYLE_REL = "scripts/plot_style.py"

DPI = 200
FIG_W = 9.2
MIN_W_PX = 800
MIN_H_PX = 300
MAX_FILE_KIB = 250.0
TARGET_FILE_KIB = 180.0

FS_SUP_FLOW = 13.2
FS_ZONE = 11.2
FS_CARD_TITLE = 11.0
FS_CARD_BODY = 10.7
FS_EDGE = 10.7
FS_FOOTER = 10.7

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
# Bilingual & Validation Helpers
# ---------------------------------------------------------------------------
def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _safe_arrows(text: str) -> str:
    """Replace Unicode right-arrow outside math spans with mathtext $\\rightarrow$."""
    if "\u2192" not in text:
        return text
    parts = _MATH_SPAN_RE.split(text)
    maths = _MATH_SPAN_RE.findall(text)
    out: list[str] = []
    for idx, seg in enumerate(parts):
        out.append(seg.replace("\u2192", "$\\rightarrow$"))
        if idx < len(maths):
            out.append(maths[idx])
    return "".join(out)


def _assert_zero_cjk(fig: matplotlib.figure.Figure, label: str = "") -> None:
    """Raise ValueError if any visible Text artist in ``fig`` contains CJK/fullwidth."""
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
    if offenders:
        raise ValueError(
            f"English figure {label!r} contains CJK/fullwidth leaks: {offenders}"
        )


def _assert_markup_hygiene(fig: matplotlib.figure.Figure, lang: str, label: str = "") -> None:
    """Check for bare TeX sub/sup, raw ASCII '->', or ASCII '~' in zh figures."""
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
        if lang == "zh" and "~" in plain:
            offenders.append(f"ASCII tilde in zh text {compact!r}")
    if offenders:
        raise ValueError(f"Markup hygiene failure in {label!r} ({lang}): {offenders}")


# ---------------------------------------------------------------------------
# Vector Flowchart Drawing Primitives (Pixel-Aware Auto-Wrap)
# ---------------------------------------------------------------------------
def _get_renderer(ax: plt.Axes) -> Any:
    fig = ax.figure
    if getattr(fig.canvas, "_last_renderer", None) is None:
        fig.canvas.draw()
        fig.canvas._last_renderer = fig.canvas.get_renderer()
    return fig.canvas._last_renderer


def _data_w_to_px(ax: plt.Axes, w: float) -> float:
    p0 = ax.transData.transform((0.0, 0.0))
    p1 = ax.transData.transform((w, 0.0))
    return abs(float(p1[0]) - float(p0[0]))


def _data_h_to_px(ax: plt.Axes, h: float) -> float:
    p0 = ax.transData.transform((0.0, 0.0))
    p1 = ax.transData.transform((0.0, h))
    return abs(float(p1[1]) - float(p0[1]))


def _make_canvas(
    title: str,
    *,
    fig_h: float = 5.7,
    y_max: float = 100.0,
    top_margin: float = 0.905,
) -> tuple[matplotlib.figure.Figure, plt.Axes]:
    """Create a warm-paper single-axes vector diagram canvas with safe margins."""
    fig = plt.figure(figsize=(FIG_W, fig_h), dpi=DPI, facecolor=PAPER_BG)
    ax = fig.add_axes([0.014, 0.018, 0.972, top_margin - 0.018])
    ax.set_facecolor(PAPER_BG)
    ax.set_xlim(0.0, 100.0)
    ax.set_ylim(0.0, y_max)
    ax.axis("off")
    clean_title = _safe_arrows(title)
    set_clean_suptitle(fig, clean_title, fontsize=FS_SUP_FLOW, y=0.962)
    fig.canvas.draw()
    fig.canvas._last_renderer = fig.canvas.get_renderer()
    return fig, ax


def _draw_zone(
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
    header_h: float = 5.8,
    label_x_offset: float = 1.6,
    zorder: float = 1.0,
) -> FancyBboxPatch:
    """Draw a rounded grouping container with an enclosed header label."""
    bg = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    zone = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=1.2",
        facecolor=bg,
        edgecolor=color,
        linewidth=lw,
        linestyle=ls,
        alpha=0.55,
        zorder=zorder,
    )
    ax.add_patch(zone)
    if label:
        renderer = _get_renderer(ax)
        avail_w_px = max(40.0, _data_w_to_px(ax, w - label_x_offset - 1.5) - 10.0)
        wrapped = _wrap_text_to_px(
            ax,
            _safe_arrows(label),
            avail_w_px,
            renderer,
            fontsize=FS_ZONE,
            fontweight="semibold",
            linespacing=1.12,
        )
        ax.text(
            x + label_x_offset,
            y + h - header_h * 0.52,
            wrapped,
            ha="left",
            va="center",
            fontsize=FS_ZONE,
            fontweight="semibold",
            color=color,
            linespacing=1.12,
            zorder=zorder + 1.0,
        )
    return zone


def _draw_card(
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
    title_fs: float = FS_CARD_TITLE,
    body_fs: float = FS_CARD_BODY,
    lw: float = 1.35,
    ls: str = "-",
    title_ratio: float | None = None,
    pad_x_px: float = 12.0,
    zorder: float = 3.0,
) -> dict[str, float]:
    """Draw a clean rounded node card with pixel-exact wrapping inside its bounds."""
    fc = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    card = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=1.0",
        facecolor=fc,
        edgecolor=color,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(card)

    renderer = _get_renderer(ax)
    max_text_w_px = max(24.0, _data_w_to_px(ax, w) - 2.0 * pad_x_px)
    box_h_px = _data_h_to_px(ax, h)
    cx = x + 0.5 * w

    wrapped_title = _wrap_text_to_px(
        ax,
        _safe_arrows(title),
        max_text_w_px,
        renderer,
        fontsize=title_fs,
        fontweight="semibold",
        linespacing=1.12,
    )

    if body:
        wrapped_body = _wrap_text_to_px(
            ax,
            _safe_arrows(body),
            max_text_w_px,
            renderer,
            fontsize=body_fs,
            linespacing=1.20,
        )
        _, th_px = _measure_text_px(
            ax, wrapped_title, renderer, fontsize=title_fs, fontweight="semibold", linespacing=1.12
        )
        if title_ratio is None:
            # Give title exact breathing band (+14 px) bounded cleanly in [0.22, 0.48]
            eff_ratio = min(0.48, max(0.22, (th_px + 14.0) / max(box_h_px, 1.0)))
        else:
            min_needed = (th_px + 12.0) / max(box_h_px, 1.0)
            eff_ratio = min(0.50, max(title_ratio, min_needed))

        split_y = y + h * (1.0 - eff_ratio)
        title_cy = y + h * (1.0 - 0.5 * eff_ratio)
        body_cy = y + 0.5 * (split_y - y)
        ax.plot(
            [x + 1.0, x + w - 1.0],
            [split_y, split_y],
            color=color,
            linewidth=0.7,
            alpha=0.35,
            zorder=zorder + 0.3,
        )
        ax.text(
            cx,
            title_cy,
            wrapped_title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="semibold",
            color=color,
            linespacing=1.12,
            zorder=zorder + 0.6,
        )
        ax.text(
            cx,
            body_cy,
            wrapped_body,
            ha="center",
            va="center",
            fontsize=body_fs,
            color=INK,
            linespacing=1.20,
            zorder=zorder + 0.6,
        )
    else:
        ax.text(
            cx,
            y + 0.5 * h,
            wrapped_title,
            ha="center",
            va="center",
            fontsize=title_fs,
            fontweight="semibold",
            color=color if fc != color else "#FFFFFF",
            linespacing=1.18,
            zorder=zorder + 0.6,
        )

    return {
        "x0": x,
        "x1": x + w,
        "y0": y,
        "y1": y + h,
        "cx": cx,
        "cy": y + 0.5 * h,
        "w": w,
        "h": h,
    }


def _draw_footer_bar(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    color: str = CHARCOAL,
    *,
    fill: str | None = None,
    fontsize: float = FS_FOOTER,
    pad_x_px: float = 16.0,
    zorder: float = 3.0,
) -> dict[str, float]:
    """Draw a bottom takeaway / boundary note strip with pixel-exact wrapping."""
    fc = fill if fill is not None else COLOR_TO_TINT.get(color, TINT_NEUTRAL)
    bar = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.0,rounding_size=0.8",
        facecolor=fc,
        edgecolor=color,
        linewidth=1.1,
        zorder=zorder,
    )
    ax.add_patch(bar)
    renderer = _get_renderer(ax)
    max_text_w_px = max(40.0, _data_w_to_px(ax, w) - 2.0 * pad_x_px)
    wrapped = _wrap_text_to_px(
        ax,
        _safe_arrows(text),
        max_text_w_px,
        renderer,
        fontsize=fontsize,
        linespacing=1.20,
    )
    ax.text(
        x + 0.5 * w,
        y + 0.5 * h,
        wrapped,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=INK,
        linespacing=1.20,
        zorder=zorder + 0.5,
    )
    return {"x0": x, "x1": x + w, "y0": y, "y1": y + h, "cx": x + 0.5 * w, "cy": y + 0.5 * h}


def _draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.65,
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


def _draw_ortho_arrow(
    ax: plt.Axes,
    pts: list[tuple[float, float]],
    *,
    color: str = CHARCOAL,
    lw: float = 1.65,
    ls: str = "-",
    mutation_scale: float = 13.0,
    zorder: float = 5.0,
) -> None:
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
            solid_joinstyle="round",
            solid_capstyle="round",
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
    color: str = CHARCOAL,
    *,
    fill: str = PAPER_BG,
    fontsize: float = FS_EDGE,
    ha: str = "center",
    va: str = "center",
    zorder: float = 7.0,
) -> mtext.Text:
    return ax.text(
        x,
        y,
        _safe_arrows(text),
        ha=ha,
        va=va,
        fontsize=fontsize,
        fontweight="semibold",
        color=color,
        zorder=zorder,
        bbox={
            "boxstyle": "round,pad=0.20,rounding_size=0.25",
            "facecolor": fill,
            "edgecolor": color,
            "linewidth": 0.8,
            "alpha": 0.98,
        },
    )


# ---------------------------------------------------------------------------
# Figure 221 (Ch01): MEMS Acoustic-Electric-Digital Chain & Level Budget
# ---------------------------------------------------------------------------
def build_fig221(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "MEMS 硅麦声-电-数完整链路与电平预算",
        "MEMS Microphone Acoustic-Electric-Digital Chain & Level Budget",
    )
    fig, ax = _make_canvas(title, fig_h=5.5, y_max=104.0)

    # Top row (left -> right): Acoustic & Analog Front-End
    c1 = _draw_card(
        ax, 2.0, 69.5, 28.5, 30.0,
        _t(lang, "01 声压输入 $p(t)$", "01 Acoustic Pressure $p(t)$"),
        _t(
            lang,
            "听阈 $p_0=20\\,\\mu\\mathrm{Pa}$ (0 dB SPL)\n校准点 94 dB SPL = 1 Pa\n工作窗 29 EIN ～ 120 AOP",
            "Ref $p_0=20\\,\\mu\\mathrm{Pa}$ (0 dB SPL)\nCalib: 94 dB SPL = 1 Pa\nRange: 29 EIN to 120 AOP",
        ),
        BLUE,
    )
    c2 = _draw_card(
        ax, 35.8, 69.5, 28.5, 30.0,
        _t(lang, "02 MEMS 振膜与声学腔体", "02 MEMS Diaphragm & Cavity"),
        _t(
            lang,
            "全向声压感测 $\\Delta C(t)$\n声孔/背腔二阶声学谐振\n静压平衡孔决定低频滚降",
            "Omni pressure sensing $\\Delta C(t)$\nPort/back-cavity resonance\nVent sets LF roll-off",
        ),
        BLUE,
    )
    c3 = _draw_card(
        ax, 69.5, 69.5, 28.5, 30.0,
        _t(lang, "03 ASIC 模拟前端与 $\\Sigma\\Delta$", "03 ASIC AFE & $\\Sigma\\Delta$ Mod."),
        _t(
            lang,
            "电荷放大 (热噪 + $1/f$ 噪)\n四阶 $\\Sigma\\Delta$ 噪声整形\n输出 1-bit PDM @ 3.072 MHz",
            "Charge amp (thermal + $1/f$)\n4th-order $\\Sigma\\Delta$ noise shaping\n1-bit PDM @ 3.072 MHz",
        ),
        AMBER,
    )

    # Bottom row (right -> left): Digital Decimation & PCM Output
    c4 = _draw_card(
        ax, 69.5, 35.0, 28.5, 28.5,
        _t(lang, "04 $N$ 阶 CIC 抽取滤波", "04 $N$-Stage CIC Decimator"),
        _t(
            lang,
            "无乘法器高倍率降采 ($\\div R$)\n3.072 MHz $\\rightarrow$ 48 / 16 kHz\n滤除高频 $\\Sigma\\Delta$ 量化噪声",
            "Multiplier-free decimation ($\\div R$)\n3.072 MHz $\\rightarrow$ 48 / 16 kHz\nRejects HF shaped quant. noise",
        ),
        PURPLE,
    )
    c5 = _draw_card(
        ax, 35.8, 35.0, 28.5, 28.5,
        _t(lang, "05 下垂补偿 FIR + 高通", "05 Droop Comp. FIR + HPF"),
        _t(
            lang,
            "补偿 CIC 通带高频下垂\n一阶/二阶高通消除直流偏移\n典型 $f_{\\mathrm{hp}}=50$～$80\\,\\mathrm{Hz}$",
            "Compensates CIC passband droop\nHPF removes DC offset\nTypical $f_{\\mathrm{hp}}=50\\text{–}80\\,\\mathrm{Hz}$",
        ),
        PURPLE,
    )
    c6 = _draw_card(
        ax, 2.0, 35.0, 28.5, 28.5,
        _t(lang, "06 I2S / TDM 24-bit PCM", "06 I2S / TDM 24-bit PCM"),
        _t(
            lang,
            "同步帧时钟送入 DSP 阵列\n归一化 float32 $[-1, +1]$\n94 dB SPL $\\rightarrow$ $-26$ dBFS",
            "Sync frame clock to DSP array\nNormalized float32 $[-1, +1]$\n94 dB SPL $\\rightarrow$ $-26$ dBFS",
        ),
        GREEN,
    )

    # S-chain arrows
    _draw_arrow(ax, (c1["x1"], c1["cy"]), (c2["x0"], c2["cy"]), color=BLUE)
    _draw_arrow(ax, (c2["x1"], c2["cy"]), (c3["x0"], c3["cy"]), color=AMBER)
    _draw_arrow(ax, (c3["cx"], c3["y0"]), (c4["cx"], c4["y1"]), color=PURPLE)
    _draw_arrow(ax, (c4["x0"], c4["cy"]), (c5["x1"], c5["cy"]), color=PURPLE)
    _draw_arrow(ax, (c5["x0"], c5["cy"]), (c6["x1"], c6["cy"]), color=GREEN)

    # Bottom Level Budget Ruler Bar (ample bottom padding so tick labels stay strictly inside)
    _draw_zone(
        ax, 2.0, 2.0, 96.0, 28.0,
        _t(
            lang,
            "典型数字硅麦电平预算标尺（标称灵敏度 $S_{\\mathrm{dig}}=-26\\,\\mathrm{dBFS}$ @ 94 dB SPL，$\\mathrm{SNR}_{\\mathrm{mic}}=65\\,\\mathrm{dB}$）",
            "Typical Digital MEMS Level Budget ($S_{\\mathrm{dig}}=-26\\,\\mathrm{dBFS}$ @ 94 dB SPL, $\\mathrm{SNR}_{\\mathrm{mic}}=65\\,\\mathrm{dB}$)",
        ),
        CHARCOAL, fill=TINT_NEUTRAL, ls="-", lw=1.1, header_h=5.5,
    )

    bar_y, bar_h = 15.6, 5.4
    segs = [
        (4.5, 22.0, RED, TINT_RED),
        (26.5, 45.0, GREEN, TINT_GREEN),
        (71.5, 24.0, AMBER, TINT_AMBER),
    ]
    for sx, sw, ec, fc in segs:
        ax.add_patch(
            Rectangle((sx, bar_y), sw, bar_h, facecolor=fc, edgecolor=ec, linewidth=1.1, zorder=3.0)
        )

    ax.text(
        15.5, bar_y + bar_h * 0.5,
        _t(lang, "自噪底区", "Self-Noise"),
        ha="center", va="center", fontsize=FS_CARD_BODY, fontweight="semibold", color=RED, zorder=4.0,
    )
    ax.text(
        49.0, bar_y + bar_h * 0.5,
        _t(lang, "可用线性动态范围 (SNR 65 dB)", "Linear Dynamic Range (SNR 65 dB)"),
        ha="center", va="center", fontsize=FS_CARD_BODY, fontweight="semibold", color=GREEN, zorder=4.0,
    )
    ax.text(
        83.5, bar_y + bar_h * 0.5,
        _t(lang, "峰值余量 26 dB", "26 dB Headroom"),
        ha="center", va="center", fontsize=FS_CARD_BODY, fontweight="semibold", color=AMBER, zorder=4.0,
    )

    ticks = [
        (4.5, _t(lang, "0 dB SPL\n听阈参考", "0 dB SPL\nThreshold"), "left", MUTED),
        (26.5, _t(lang, "29 dB EIN\n$-91$ dBFS", "29 dB EIN\n$-91$ dBFS"), "center", RED),
        (49.0, _t(lang, "60 dB 交谈\n$-60$ dBFS", "60 dB Speech\n$-60$ dBFS"), "center", INK),
        (71.5, _t(lang, "94 dB 校准\n$-26$ dBFS", "94 dB Calib\n$-26$ dBFS"), "center", BLUE),
        (95.5, _t(lang, "120 dB AOP\n0 dBFS (10% THD)", "120 dB AOP\n0 dBFS (10% THD)"), "right", RED),
    ]
    for tx, tlbl, ha, tc in ticks:
        ax.plot([tx, tx], [bar_y - 1.4, bar_y], color=tc, linewidth=1.2, zorder=4.0)
        ax.text(
            tx, bar_y - 2.2, tlbl,
            ha=ha, va="top", fontsize=FS_CARD_BODY, color=tc, linespacing=1.15, zorder=4.0,
        )

    return fig


# ---------------------------------------------------------------------------
# Figure 222 (Ch01): HRTF Decomposition (CTF vs DTF) & Min-Phase + ITD Flow
# ---------------------------------------------------------------------------
def build_fig222(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "HRTF 测量分解（CTF vs DTF）与最小相位 Hilbert + 纯延时 ITD 合成流程",
        "HRTF Decomposition (CTF vs DTF) & Min-Phase Hilbert + Pure-Delay ITD",
    )
    fig, ax = _make_canvas(title, fig_h=5.6, y_max=104.0)

    # Left Zone: Measurement & CTF/DTF Decomposition
    _draw_zone(
        ax, 1.5, 19.5, 43.0, 81.5,
        _t(lang, "阶段 1 · 全方位 HRTF 测量与共模剥离", "Stage 1 · HRTF & Common-Mode Split"),
        BLUE, fill=TINT_BLUE, header_h=6.2,
    )

    c_hrir = _draw_card(
        ax, 3.3, 68.0, 39.4, 24.5,
        _t(lang, "实测双耳 HRIR（SADIE II / HUTUBS）", "Measured Binaural HRIR (SADIE II / HUTUBS)"),
        _t(
            lang,
            "全方向 $\\Omega=(\\theta,\\phi)$ 人工头/真人脉冲响应\nFFT 得复频谱 $H_L(f,\\Omega),\\,H_R(f,\\Omega)$",
            "Full-sphere $\\Omega=(\\theta,\\phi)$ dummy-head/human IRs\nFFT spectra $H_L(f,\\Omega),\\,H_R(f,\\Omega)$",
        ),
        BLUE, fill=AXES_BG,
    )

    c_ctf = _draw_card(
        ax, 3.3, 44.5, 39.4, 18.5,
        _t(lang, "公共传递函数 CTF（方向无关）", "Common Transfer Function CTF (Dir-Free)"),
        _t(
            lang,
            "跨全方向对数幅度均值：含耳道与麦染色",
            "Spherical mean log-mag: ear-canal & mic tint",
        ),
        PURPLE, fill=TINT_PURPLE,
    )

    c_dtf = _draw_card(
        ax, 3.3, 21.8, 39.4, 18.5,
        _t(lang, "方向传递函数 DTF（$H / \\mathrm{CTF}$）", "Directional Transfer Function DTF ($H / \\mathrm{CTF}$)"),
        _t(
            lang,
            "纯方位线索：头部 ILD + 6～10 kHz 耳廓凹口",
            "Pure spatial cues: ILD + 6–10 kHz pinna notches",
        ),
        GREEN, fill=TINT_GREEN,
    )

    _draw_arrow(ax, (c_hrir["cx"], c_hrir["y0"]), (c_ctf["cx"], c_ctf["y1"]), color=PURPLE)
    _draw_arrow(ax, (c_ctf["cx"], c_ctf["y0"]), (c_dtf["cx"], c_dtf["y1"]), color=GREEN)

    # Right Zone: Min-Phase Hilbert + Excess-Phase ITD Synthesis
    _draw_zone(
        ax, 48.0, 19.5, 50.5, 81.5,
        _t(lang, "阶段 2 · 最小相位 + 纯延时解耦与双耳合成", "Stage 2 · Min-Phase + ITD Decoupling & Synthesis"),
        GREEN, fill=TINT_GREEN, header_h=6.2,
    )

    c_minp = _draw_card(
        ax, 50.0, 62.0, 23.5, 30.5,
        _t(lang, "最小相位分支", "Min-Phase Branch"),
        _t(
            lang,
            "对数幅谱 Hilbert 变换\n$\\phi_{\\min}=-\\mathcal{H}\\{\\ln|H|\\}$\n保留 ILD 与耳廓谱凹口",
            "Hilbert on log-mag\n$\\phi_{\\min}=-\\mathcal{H}\\{\\ln|H|\\}$\nKeeps ILD & notches",
        ),
        GREEN, fill=AXES_BG,
    )

    c_itd = _draw_card(
        ax, 50.0, 22.5, 23.5, 33.0,
        _t(lang, "超额相位 ITD 分支", "Excess-Phase ITD"),
        _t(
            lang,
            "超额谱 $H_{\\mathrm{ex}}=H/H_{\\min}$\n$16\\times$ 过采样互相关\n提取 $\\tau_L,\\,\\tau_R$ 与\n$\\mathrm{ITD}=\\tau_R-\\tau_L$",
            "Excess $H_{\\mathrm{ex}}=H/H_{\\min}$\n$16\\times$ oversampled XCorr\nExtracts $\\tau_L,\\,\\tau_R$ &\n$\\mathrm{ITD}=\\tau_R-\\tau_L$",
        ),
        AMBER, fill=TINT_AMBER,
    )

    c_out = _draw_card(
        ax, 76.5, 33.0, 20.2, 48.0,
        _t(lang, "双耳可调合成", "Binaural Synth."),
        _t(
            lang,
            "干声卷积 $H_{\\min,L/R}$\n叠加纯分数延时\n$z^{-\\tau_L},\\,z^{-\\tau_R}$\n支持 ITD / ILD\n协同与冲突听诊",
            "Convolve dry with $H_{\\min,L/R}$\nApply fractional delay\n$z^{-\\tau_L},\\,z^{-\\tau_R}$\nSupports ITD / ILD\ncue conflict tests",
        ),
        BLUE, fill=AXES_BG,
    )

    _draw_ortho_arrow(
        ax,
        [(c_dtf["x1"], c_dtf["cy"] + 3.0), (46.2, c_dtf["cy"] + 3.0), (46.2, c_minp["cy"]), (c_minp["x0"], c_minp["cy"])],
        color=GREEN,
    )
    _draw_ortho_arrow(
        ax,
        [(c_dtf["x1"], c_dtf["cy"] - 3.0), (46.2, c_dtf["cy"] - 3.0), (46.2, c_itd["cy"]), (c_itd["x0"], c_itd["cy"])],
        color=AMBER,
    )
    _draw_ortho_arrow(
        ax,
        [(c_minp["x1"], c_minp["cy"]), (75.0, c_minp["cy"]), (75.0, c_out["cy"] + 9.0), (c_out["x0"], c_out["cy"] + 9.0)],
        color=GREEN,
    )
    _draw_ortho_arrow(
        ax,
        [(c_itd["x1"], c_itd["cy"]), (75.0, c_itd["cy"]), (75.0, c_out["cy"] - 9.0), (c_out["x0"], c_out["cy"] - 9.0)],
        color=AMBER,
    )

    _draw_footer_bar(
        ax, 1.5, 2.2, 97.0, 14.0,
        _t(
            lang,
            "物理失效边界：单一纯音仅占单根谱线无法观测耳廓凹口；谷深 $>20\\,\\mathrm{dB}$ 的极深凹口含单位圆外非最小相位零点，超额相位略偏离严格纯延时。",
            "Failure Boundary: Pure tones occupy one spectral line and hide pinna notches; deep notches ($>20\\,\\mathrm{dB}$) contain non-min-phase zeros outside the unit circle.",
        ),
        RED, fill=TINT_RED,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 223 (Ch02): Dual-Track Room RIR Acquisition (ISM vs Farina ESS)
# ---------------------------------------------------------------------------
def build_fig223(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "双轨房间 RIR 获取流程：镜像源法（ISM）仿真 vs Farina ESS 硬件实测",
        "Dual-Track Room RIR Acquisition: Allen–Berkley ISM vs Farina ESS",
    )
    fig, ax = _make_canvas(title, fig_h=5.8, y_max=108.0)

    # Left Track: Allen-Berkley ISM
    _draw_zone(
        ax, 1.5, 19.0, 47.2, 86.0,
        _t(lang, "左轨 · 声学仿真：Allen–Berkley 镜像源法（ISM）", "Left Track · Simulation: Allen–Berkley ISM"),
        BLUE, fill=TINT_BLUE, header_h=6.0,
    )
    l1 = _draw_card(
        ax, 3.6, 80.0, 43.0, 17.5,
        _t(lang, "1. 房间几何与吸声截断", "1. Room Geometry & Truncation"),
        _t(
            lang,
            "鞋盒 $\\vec L$, $\\vec r_s, \\vec r_m$, 六墙 $\\beta_i=\\sqrt{1-\\alpha_i}$, $d_{\\max}=cT_{\\mathrm{rir}}$",
            "Shoebox $\\vec L$, $\\vec r_s, \\vec r_m$, walls $\\beta_i=\\sqrt{1-\\alpha_i}$, $d_{\\max}=cT_{\\mathrm{rir}}$",
        ),
        BLUE, fill=AXES_BG,
    )
    l2 = _draw_card(
        ax, 3.6, 59.5, 43.0, 17.0,
        _t(lang, "2. 三维晶格八镜像枚举", "2. 3D Lattice 8-Image Enumeration"),
        _t(
            lang,
            "遍历 $(p,q,r)$ 与 $\\vec\\xi\\in\\{0,1\\}^3$；算 $d$ 与 $1/(4\\pi d)$ 衰减",
            "Sweep $(p,q,r)$ & $\\vec\\xi\\in\\{0,1\\}^3$; compute $d$ & $1/(4\\pi d)$",
        ),
        BLUE, fill=AXES_BG,
    )
    l3 = _draw_card(
        ax, 3.6, 39.0, 43.0, 17.0,
        _t(lang, "3. 扫帚回声微扰 + 分数延迟 Sinc", "3. Jitter + Fractional-Delay Sinc"),
        _t(
            lang,
            "非直达镜像加微扰 $\\vec\\delta$；加窗 Sinc 注入 $\\tau=f_s d/c$",
            "Jitter non-direct images $\\vec\\delta$; windowed Sinc at $\\tau=f_s d/c$",
        ),
        AMBER, fill=TINT_AMBER,
    )
    l4 = _draw_card(
        ax, 3.6, 21.0, 43.0, 14.8,
        _t(lang, "4. 20 Hz 高通去直流 → $h_{\\mathrm{ISM}}[n]$", "4. 20 Hz HPF DC Removal → $h_{\\mathrm{ISM}}[n]$"),
        _t(
            lang,
            "消除全正反射累积直流偏移，输出仿真多麦 RIR",
            "Removes all-positive DC drift; outputs simulated RIR",
        ),
        BLUE, fill=AXES_BG,
    )
    _draw_arrow(ax, (l1["cx"], l1["y0"]), (l2["cx"], l2["y1"]), color=BLUE)
    _draw_arrow(ax, (l2["cx"], l2["y0"]), (l3["cx"], l3["y1"]), color=AMBER)
    _draw_arrow(ax, (l3["cx"], l3["y0"]), (l4["cx"], l4["y1"]), color=BLUE)

    # Right Track: Farina ESS
    _draw_zone(
        ax, 51.3, 19.0, 47.2, 86.0,
        _t(lang, "右轨 · 硬件实测：Farina 指数扫频（ESS）", "Right Track · Hardware: Farina ESS Deconv."),
        GREEN, fill=TINT_GREEN, header_h=6.0,
    )
    r1 = _draw_card(
        ax, 53.4, 80.0, 43.0, 17.5,
        _t(lang, "1. 生成对数指数扫频激励", "1. Generate Exponential Sine Sweep"),
        _t(
            lang,
            "$x(t)=\\sin[\\omega_1 L_s(e^{t/L_s}-1)]$, $L_s=T/\\ln(f_2/f_1)$",
            "$x(t)=\\sin[\\omega_1 L_s(e^{t/L_s}-1)]$, $L_s=T/\\ln(f_2/f_1)$",
        ),
        GREEN, fill=AXES_BG,
    )
    r2 = _draw_card(
        ax, 53.4, 59.5, 43.0, 17.0,
        _t(lang, "2. 真实房间回放与多麦录音", "2. Room Playback & Multi-Mic Capture"),
        _t(
            lang,
            "同步采集真实建筑反射 + 扬声器 $k$ 阶非线性谐波",
            "Captures real reflections + $k$-th harmonic distortion",
        ),
        GREEN, fill=AXES_BG,
    )
    r3 = _draw_card(
        ax, 53.4, 39.0, 43.0, 17.0,
        _t(lang, "3. 匹配逆滤波线性反卷积", "3. Matched Inverse-Filter Deconv."),
        _t(
            lang,
            "时间反转并乘 $-6\\,\\mathrm{dB/oct}$ 包络；零填 FFT 线性卷积",
            "Time-reverse with $-6\\,\\mathrm{dB/oct}$ decay; zero-pad FFT",
        ),
        PURPLE, fill=TINT_PURPLE,
    )
    r4 = _draw_card(
        ax, 53.4, 21.0, 43.0, 14.8,
        _t(lang, "4. 负时间轴剥离谐波 → $h_{\\mathrm{ESS}}[n]$", "4. Negative-Time Harmonic Split → $h_{\\mathrm{ESS}}[n]$"),
        _t(
            lang,
            "$t\\geq 0$ 为线性 RIR；$t=-L_s\\ln k<0$ 自动分离 $k$ 阶谐波",
            "$t\\geq 0$: linear RIR; $t=-L_s\\ln k<0$: $k$-th harmonics",
        ),
        GREEN, fill=AXES_BG,
    )
    _draw_arrow(ax, (r1["cx"], r1["y0"]), (r2["cx"], r2["y1"]), color=GREEN)
    _draw_arrow(ax, (r2["cx"], r2["y0"]), (r3["cx"], r3["y1"]), color=PURPLE)
    _draw_arrow(ax, (r3["cx"], r3["y0"]), (r4["cx"], r4["y1"]), color=GREEN)

    fb = _draw_footer_bar(
        ax, 1.5, 2.0, 97.0, 13.5,
        _t(
            lang,
            "统一物理验收：Schroeder 反向积分核验 $T_{60}$ / EDT / DRR（ISM 忽略边缘衍射与散射，ESS 须确保多麦共时钟零采样率频偏）",
            "Unified Audit: Schroeder backward integration verifies $T_{60}$ / EDT / DRR (ISM omits diffraction; ESS requires shared clock without SRO)",
        ),
        CHARCOAL, fill=TINT_NEUTRAL,
    )
    _draw_arrow(ax, (l4["cx"], l4["y0"]), (l4["cx"], fb["y1"]), color=BLUE)
    _draw_arrow(ax, (r4["cx"], r4["y0"]), (r4["cx"], fb["y1"]), color=GREEN)

    return fig


# ---------------------------------------------------------------------------
# Figure 224 (Ch02): WOLA-STFT -> CTF -> Diffuse Coherence & LW/OAS Shrinkage
# ---------------------------------------------------------------------------
def build_fig224(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "WOLA-STFT（COLA 对偶窗）→ 跨带 CTF 模型 → 弥散相干与 LW/OAS 协方差收缩",
        "WOLA-STFT (COLA Dual) → Cross-Band CTF → Diffuse Coherence & LW/OAS Shrinkage",
    )
    fig, ax = _make_canvas(title, fig_h=5.9, y_max=108.0)

    # Top Zone: WOLA-STFT & CTF Loop
    _draw_zone(
        ax, 1.5, 57.0, 97.0, 48.0,
        _t(lang, "上路 · WOLA-STFT 精确重构与长混响跨带 CTF 卷积模型", "Top · WOLA-STFT Perfect Reconstruction & Cross-Band CTF Model"),
        BLUE, fill=TINT_BLUE, header_h=5.8,
    )

    u1 = _draw_card(
        ax, 3.0, 62.0, 20.5, 35.0,
        _t(lang, "01 分析 WOLA", "01 Analysis WOLA"),
        _t(
            lang,
            "多麦波形 $x_m[n]$\n分析窗 $w_a[q]$ + rFFT\n75% 重叠 ($H=N/4$)\n输出 $\\vec x[k,\\ell]$",
            "Multi-mic $x_m[n]$\nWindow $w_a[q]$ + rFFT\n75% overlap ($H=N/4$)\nOutputs $\\vec x[k,\\ell]$",
        ),
        BLUE, fill=AXES_BG,
    )

    u2 = _draw_card(
        ax, 26.5, 62.0, 32.0, 35.0,
        _t(lang, "02 跨带 CTF 精确卷积模型", "02 Exact Cross-Band CTF Model"),
        _t(
            lang,
            "互模糊核 $\\phi_{k,k'}[n]$ 卷积 RIR 按 $H$ 抽取\n同带 $\\sum_p H[k,k,p]S[k,\\ell-p]$ + 跨带泄漏\n长混响 $L_{\\mathrm{RIR}}\\gg N_w$ 破除单帧 MTF",
            "Ambiguity kernel $\\phi_{k,k'}[n]*h$ decimated by $H$\nSame-band $\\sum_p H[k,k,p]S[k,\\ell-p]$ + leak\nBreaks narrowband MTF when $L_{\\mathrm{RIR}}\\gg N_w$",
        ),
        PURPLE, fill=TINT_PURPLE,
    )

    u3 = _draw_card(
        ax, 61.5, 62.0, 16.0, 35.0,
        _t(lang, "03 空频滤波", "03 Spatial Filt."),
        _t(
            lang,
            "调用稳健\n协方差 $\\hat{\\mathbf{R}}$\n执行波束/\n去混响/掩蔽",
            "Applies\nrobust $\\hat{\\mathbf{R}}$\nfor BF / WPE\n/ masking",
        ),
        GREEN, fill=TINT_GREEN,
    )

    u4 = _draw_card(
        ax, 80.5, 62.0, 16.5, 35.0,
        _t(lang, "04 综合 OLA", "04 Synth. OLA"),
        _t(
            lang,
            "irFFT + 乘\n规范对偶窗\n$w_s^\\star$ (COLA)\n$\\sum w_s w_a\\equiv 1$",
            "irFFT + dual\nwindow $w_s^\\star$\nCOLA exact:\n$\\sum w_s w_a\\equiv 1$",
        ),
        BLUE, fill=AXES_BG,
    )

    _draw_arrow(ax, (u1["x1"], u1["cy"]), (u2["x0"], u2["cy"]), color=BLUE)
    _draw_arrow(ax, (u2["x1"], u2["cy"]), (u3["x0"], u3["cy"]), color=PURPLE)
    _draw_arrow(ax, (u3["x1"], u3["cy"]), (u4["x0"], u4["cy"]), color=GREEN)

    # Bottom Zone: offset header_x past the left vertical arrow (x=7.0) to guarantee 0 Gate-B hit
    _draw_zone(
        ax, 1.5, 2.5, 97.0, 50.5,
        _t(lang, "下路 · 有限快拍协方差、弥散相干与 LW / 复高斯 OAS 收缩", "Bottom · Finite-Snapshot Cov., Diffuse Model & LW / Complex OAS"),
        AMBER, fill=TINT_AMBER, header_h=5.8, label_x_offset=10.5,
    )

    b1 = _draw_card(
        ax, 3.0, 6.5, 25.5, 38.5,
        _t(lang, "05 样本协方差与弥散相干", "05 Sample Cov. & Diffuse"),
        _t(
            lang,
            "$\\mathbf{S}=\\frac{1}{L}\\sum \\vec x_\\ell\\vec x_\\ell^H$\nRMB 门槛 $L\\geq 2M-3$ (3 dB)\n3D 球面 $\\operatorname{sinc}(2fd/c)$\n2D 柱面 $J_0(2\\pi fd/c)$",
            "$\\mathbf{S}=\\frac{1}{L}\\sum \\vec x_\\ell\\vec x_\\ell^H$\nRMB floor: $L\\geq 2M-3$ (3 dB)\n3D spherical $\\operatorname{sinc}(2fd/c)$\n2D cylindrical $J_0(2\\pi fd/c)$",
        ),
        AMBER, fill=AXES_BG,
    )

    b2a = _draw_card(
        ax, 32.5, 27.5, 30.0, 17.5,
        _t(lang, "无分布 Ledoit–Wolf $\\hat\\rho_{\\mathrm{LW}}$", "Distribution-Free LW $\\hat\\rho_{\\mathrm{LW}}$"),
        _t(
            lang,
            "四阶矩 $\\sum\\|\\vec x_\\ell\\|^4$ 闭式最小化 MSE",
            "4th-moment $\\sum\\|\\vec x_\\ell\\|^4$ closed-form MSE",
        ),
        CHARCOAL, fill=AXES_BG,
    )

    b2b = _draw_card(
        ax, 32.5, 6.5, 30.0, 17.5,
        _t(lang, "复高斯 OAS $\\hat\\rho_{\\mathrm{OAS}}^{\\mathbb{C}}$", "Complex-Gaussian OAS $\\hat\\rho_{\\mathrm{OAS}}^{\\mathbb{C}}$"),
        _t(
            lang,
            "小快拍 $L\\lesssim M$ 方差减半，防秩亏",
            "Lower variance for $L\\lesssim M$; avoids rank loss",
        ),
        RED, fill=TINT_RED,
    )

    b3 = _draw_card(
        ax, 66.5, 6.5, 30.5, 38.5,
        _t(lang, "06 凸收缩 + 双掩码 EMA", "06 Shrink + Dual EMA"),
        _t(
            lang,
            "$\\hat{\\mathbf{R}}=(1-\\rho)\\mathbf{S}+\\rho\\frac{\\operatorname{tr}(\\mathbf{S})}{M}\\mathbf{I}$\n结合语音概率 $p_s[k,\\ell]$ 做 EMA\n等效快拍 $L_{\\mathrm{ema}}=(1+\\alpha)/(1-\\alpha)$\n回馈上路实时波束/定位求解",
            "$\\hat{\\mathbf{R}}=(1-\\rho)\\mathbf{S}+\\rho\\frac{\\operatorname{tr}(\\mathbf{S})}{M}\\mathbf{I}$\nSPP-weighted online EMA update\nEff. snapshots $L_{\\mathrm{ema}}=(1+\\alpha)/(1-\\alpha)$\nFeeds top spatial filter online",
        ),
        GREEN, fill=AXES_BG,
    )

    # Vertical arrow at x=6.8 (strictly left of bottom zone label starting at x=12.0!)
    _draw_arrow(ax, (6.8, u1["y0"]), (6.8, b1["y1"]), color=AMBER)
    _draw_ortho_arrow(
        ax,
        [(b1["x1"], b1["cy"] + 7.5), (30.5, b1["cy"] + 7.5), (30.5, b2a["cy"]), (b2a["x0"], b2a["cy"])],
        color=CHARCOAL,
    )
    _draw_ortho_arrow(
        ax,
        [(b1["x1"], b1["cy"] - 7.5), (30.5, b1["cy"] - 7.5), (30.5, b2b["cy"]), (b2b["x0"], b2b["cy"])],
        color=RED,
    )
    _draw_ortho_arrow(
        ax,
        [(b2a["x1"], b2a["cy"]), (64.5, b2a["cy"]), (64.5, b3["cy"] + 7.5), (b3["x0"], b3["cy"] + 7.5)],
        color=CHARCOAL,
    )
    _draw_ortho_arrow(
        ax,
        [(b2b["x1"], b2b["cy"]), (64.5, b2b["cy"]), (64.5, b3["cy"] - 7.5), (b3["x0"], b3["cy"] - 7.5)],
        color=RED,
    )
    # Feedback arrow from b3 right-side (x=94.0, strictly clear of bottom header!) up to u3 via corridor y=55.0
    _draw_ortho_arrow(
        ax,
        [(94.2, b3["y1"]), (94.2, 55.0), (u3["cx"], 55.0), (u3["cx"], u3["y0"])],
        color=GREEN,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 225 (Ch03): Anchor-Free Diffuse-Field MDS Self-Calibration Loop
# ---------------------------------------------------------------------------
def build_fig225(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "无锚阵列位置自标定闭环（弥散场 $\\operatorname{sinc}$ 测距 + Classical MDS）",
        "Anchor-Free Array Self-Calibration (Diffuse $\\operatorname{sinc}$ + Classical MDS)",
    )
    fig, ax = _make_canvas(title, fig_h=5.5, y_max=104.0)

    s1 = _draw_card(
        ax, 2.0, 62.5, 28.5, 36.0,
        _t(lang, "01 弥散噪声多麦录音", "01 Diffuse Multi-Mic Audio"),
        _t(
            lang,
            "采集未知几何 $M$ 麦环境噪\n张量形状 $(M, T_{\\mathrm{wav}})$\n无需已知声源位置或锚点\n需共时钟同步采样",
            "Capture ambient diffuse noise\nShape $(M, T_{\\mathrm{wav}})$\nNo known source / anchor\nRequires shared clock sync",
        ),
        BLUE,
    )

    s2 = _draw_card(
        ax, 35.8, 62.5, 28.5, 36.0,
        _t(lang, "02 Welch 互谱与实部相干", "02 Welch CSD & Coherence"),
        _t(
            lang,
            "频带 $\\mathcal{F}_{\\mathrm{sel}}$ (200～4000 Hz)\n算归一互谱 $\\hat{\\mathbf{S}}_{xx}(f)$\n取实部相干 $\\operatorname{Re}\\{\\hat\\Gamma_{ij}(f)\\}$\n幅值裁剪至 $[-1, +1]$",
            "Band $\\mathcal{F}_{\\mathrm{sel}}$ (200–4000 Hz)\nCompute Welch CSD $\\hat{\\mathbf{S}}_{xx}(f)$\nReal coherence $\\operatorname{Re}\\{\\hat\\Gamma_{ij}(f)\\}$\nClipped within $[-1, +1]$",
        ),
        PURPLE,
    )

    s3 = _draw_card(
        ax, 69.5, 62.5, 28.5, 36.0,
        _t(lang, "03 跨麦 $\\operatorname{sinc}$ 盲测距", "03 Pairwise $\\operatorname{sinc}$ Ranging"),
        _t(
            lang,
            "3D 弥散理论 $\\operatorname{sinc}(2fd/c)$\n逐对粗网格 + 细网格寻优\n$\\min_d\\sum w(f)[\\operatorname{Re}\\hat\\Gamma_{ij}-\\operatorname{sinc}]^2$\n组装欧氏距离矩阵 $\\hat{\\mathbf{D}}$",
            "3D model $\\operatorname{sinc}(2fd/c)$\nCoarse-to-fine grid fit per pair\n$\\min_d\\sum w(f)[\\operatorname{Re}\\hat\\Gamma_{ij}-\\operatorname{sinc}]^2$\nForms distance matrix $\\hat{\\mathbf{D}}$",
        ),
        AMBER,
    )

    s4 = _draw_card(
        ax, 69.5, 21.0, 28.5, 34.5,
        _t(lang, "04 平方距离与双中心化", "04 Double-Centering Gram"),
        _t(
            lang,
            "平方距离阵 $\\mathbf{D}^{(2)}=[\\hat d_{ij}^2]$\n中心化阵 $\\mathbf{J}=\\mathbf{I}_M-\\frac{1}{M}\\vec 1\\vec 1^\\top$\n格拉姆阵 $\\mathbf{B}=-\\frac{1}{2}\\mathbf{J}\\mathbf{D}^{(2)}\\mathbf{J}$",
            "Squared dist. $\\mathbf{D}^{(2)}=[\\hat d_{ij}^2]$\nCentering $\\mathbf{J}=\\mathbf{I}_M-\\frac{1}{M}\\vec 1\\vec 1^\\top$\nGram $\\mathbf{B}=-\\frac{1}{2}\\mathbf{J}\\mathbf{D}^{(2)}\\mathbf{J}$",
        ),
        AMBER,
    )

    s5 = _draw_card(
        ax, 35.8, 21.0, 28.5, 34.5,
        _t(lang, "05 Classical MDS 特征分解", "05 Classical MDS Eigendecomp."),
        _t(
            lang,
            "对称化 $\\mathbf{B}\\leftarrow\\frac{1}{2}(\\mathbf{B}+\\mathbf{B}^\\top)$\n取前 $D\\in\\{2,3\\}$ 大正特征对\n还原 $\\hat{\\mathbf{X}}=\\mathbf{V}_D\\boldsymbol{\\Lambda}_D^{1/2}$",
            "Symmetrize $\\mathbf{B}\\leftarrow\\frac{1}{2}(\\mathbf{B}+\\mathbf{B}^\\top)$\nTop $D\\in\\{2,3\\}$ positive eigenpairs\nRecover $\\hat{\\mathbf{X}}=\\mathbf{V}_D\\boldsymbol{\\Lambda}_D^{1/2}$",
        ),
        GREEN,
    )

    s6 = _draw_card(
        ax, 2.0, 21.0, 28.5, 34.5,
        _t(lang, "06 2D/3D 相对坐标与对齐", "06 2D/3D Coords & Alignment"),
        _t(
            lang,
            "输出质心归零相对几何 $(M,D)$\n可选 Procrustes 刚体旋转对齐\n直接注入下游 DOA/波束流形",
            "Zero-centroid geometry $(M,D)$\nOptional Procrustes rigid align\nFeeds DOA/beamformer manifold",
        ),
        GREEN,
    )

    _draw_arrow(ax, (s1["x1"], s1["cy"]), (s2["x0"], s2["cy"]), color=BLUE)
    _draw_arrow(ax, (s2["x1"], s2["cy"]), (s3["x0"], s3["cy"]), color=PURPLE)
    _draw_arrow(ax, (s3["cx"], s3["y0"]), (s4["cx"], s4["y1"]), color=AMBER)
    _draw_arrow(ax, (s4["x0"], s4["cy"]), (s5["x1"], s5["cy"]), color=AMBER)
    _draw_arrow(ax, (s5["x0"], s5["cy"]), (s6["x1"], s6["cy"]), color=GREEN)

    _draw_footer_bar(
        ax, 2.0, 2.0, 96.0, 14.5,
        _t(
            lang,
            "物理前提与边界：须处于近似各向同性弥散场（强定向干扰会偏置 $\\hat d_{ij}$）；水平 2D 厅堂噪改用 $J_0(2\\pi fd/c)$；MDS 存在全局旋转/镜像自由度。",
            "Boundary: Assumes near-isotropic diffuse field (directional noise biases $\\hat d_{ij}$); use $J_0(2\\pi fd/c)$ for 2D fields; MDS recovers coords up to rigid rotation/mirror.",
        ),
        RED, fill=TINT_RED,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 226 (Ch03): Factory Three-Gate Hardware Self-Test SOP
# ---------------------------------------------------------------------------
def build_fig226(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "产线三关硬件自检 SOP（极性反相 → 灵敏度/相位匹配 → 100 Hz 垫圈漏气）",
        "Factory 3-Gate Hardware QC SOP (Polarity → Sens./Phase → 100 Hz Gasket Leak)",
    )
    fig, ax = _make_canvas(title, fig_h=5.7, y_max=106.0)

    g0 = _draw_card(
        ax, 1.5, 53.0, 15.5, 45.0,
        _t(lang, "工装正轴激励", "Fixture Input"),
        _t(
            lang,
            "等距正轴回放\n宽带 ESS 或\n100 Hz + 1 kHz\n双音激励\n同步录 $(M,T)$",
            "Axial playback\nBroadband ESS\nor 100 Hz + 1 kHz\ndual-tone\nCapture $(M,T)$",
        ),
        CHARCOAL, fill=TINT_NEUTRAL,
    )

    g1 = _draw_card(
        ax, 19.8, 53.0, 20.5, 45.0,
        _t(lang, "关 1 · 极性反相", "Gate 1 · Polarity"),
        _t(
            lang,
            "闭环 G03 灾难\n(反相暴跌 $-8.41$ dB)\n核验互相关与低频相\n$\\rho_{m1}<-0.75$ 且\n$|\\phi_{\\mathrm{LF}}\\pm 180^\\circ|<25^\\circ$",
            "Catches G03 fault\n(drop $-8.41$ dB)\nXCorr & LF phase\n$\\rho_{m1}<-0.75$ &\n$|\\phi_{\\mathrm{LF}}\\pm 180^\\circ|<25^\\circ$",
        ),
        BLUE, fill=TINT_BLUE,
    )

    g2 = _draw_card(
        ax, 43.0, 53.0, 20.5, 45.0,
        _t(lang, "关 2 · 敏度与相位", "Gate 2 · Sens./Phase"),
        _t(
            lang,
            "1 kHz 通道一致性\n严控 $\\pm 1\\,\\mathrm{dB} / \\pm 5^\\circ$\n产线拦截红线:\n$|\\Delta L_{1\\mathrm{k}}|>1.5\\,\\mathrm{dB}$\n判敏度超差/堵塞",
            "1 kHz ch. matching\nSpec $\\pm 1\\,\\mathrm{dB} / \\pm 5^\\circ$\nReject threshold:\n$|\\Delta L_{1\\mathrm{k}}|>1.5\\,\\mathrm{dB}$\nFlags clogged port",
        ),
        AMBER, fill=TINT_AMBER,
    )

    g3 = _draw_card(
        ax, 66.2, 53.0, 20.5, 45.0,
        _t(lang, "关 3 · 100 Hz 漏气", "Gate 3 · 100 Hz Leak"),
        _t(
            lang,
            "拦截密封垫圈微缝\n1 kHz 仅差 $-0.025$ dB\n100 Hz 相偏 $24.6^\\circ$\n$|\\Delta L_{100}-\\Delta L_{1\\mathrm{k}}|>1.5$\n或 $|\\Delta\\phi_{100}|>8^\\circ$",
            "Catches gasket gap\n1 kHz: $-0.025$ dB\n100 Hz: $24.6^\\circ$ lead!\n$|\\Delta L_{100}-\\Delta L_{1\\mathrm{k}}|>1.5$\nor $|\\Delta\\phi_{100}|>8^\\circ$",
        ),
        PURPLE, fill=TINT_PURPLE,
    )

    g4 = _draw_card(
        ax, 89.2, 53.0, 9.3, 45.0,
        _t(lang, "PASS", "PASS"),
        _t(
            lang,
            "写入\nOTP\n$H_{\\mathrm{cal}}$\n微相偏\nIIR 补",
            "Write\n$H_{\\mathrm{cal}}$\nto OTP\nBiquad\ncomp.",
        ),
        GREEN, fill=TINT_GREEN, pad_x_px=6.0,
    )

    _draw_arrow(ax, (g0["x1"], g0["cy"]), (g1["x0"], g1["cy"]), color=CHARCOAL)
    _draw_arrow(ax, (g1["x1"], g1["cy"]), (g2["x0"], g2["cy"]), color=GREEN)
    _draw_arrow(ax, (g2["x1"], g2["cy"]), (g3["x0"], g3["cy"]), color=GREEN)
    _draw_arrow(ax, (g3["x1"], g3["cy"]), (g4["x0"], g4["cy"]), color=GREEN)

    f1 = _draw_card(
        ax, 19.8, 20.5, 20.5, 21.5,
        _t(lang, "拦截 · 极性反接", "FAIL · Polarity"),
        _t(lang, "PDM 时钟沿或\n差分线焊反返工", "PDM edge or diff.\npair swapped"),
        RED, fill=TINT_RED,
    )
    f2 = _draw_card(
        ax, 43.0, 20.5, 20.5, 21.5,
        _t(lang, "拦截 · 器件超差", "FAIL · Out of Spec"),
        _t(lang, "声孔胶堵/防尘网\n破损或坏麦更换", "Blocked port, mesh\nissue, or bad MEMS"),
        RED, fill=TINT_RED,
    )
    f3 = _draw_card(
        ax, 66.2, 20.5, 20.5, 21.5,
        _t(lang, "拦截 · 垫圈漏气", "FAIL · Gasket Leak"),
        _t(lang, "高通极点飘至 80 Hz\n翻转心形，重贴垫圈", "HPF shifts to 80 Hz\nInverts cardioid!"),
        RED, fill=TINT_RED,
    )

    _draw_arrow(ax, (g1["cx"], g1["y0"]), (f1["cx"], f1["y1"]), color=RED)
    _draw_arrow(ax, (g2["cx"], g2["y0"]), (f2["cx"], f2["y1"]), color=RED)
    _draw_arrow(ax, (g3["cx"], g3["y0"]), (f3["cx"], f3["y1"]), color=RED)

    _draw_edge_tag(ax, g1["cx"], 47.5, _t(lang, "触发", "Hit"), RED, fill=PAPER_BG)
    _draw_edge_tag(ax, g2["cx"], 47.5, _t(lang, "超限", "Fail"), RED, fill=PAPER_BG)
    _draw_edge_tag(ax, g3["cx"], 47.5, _t(lang, "漏气", "Leak"), RED, fill=PAPER_BG)

    _draw_footer_bar(
        ax, 1.5, 2.0, 97.0, 14.8,
        _t(
            lang,
            "为何必须加测 100 Hz？常规 1 kHz 单频抽检下，漏气硅麦幅差仅 $-0.025\\,\\mathrm{dB}$ 极易放行，却在 100 Hz 引发 $24.6^\\circ$ 超前相偏（达 2 cm 麦距物理相移的 11.7 倍）。",
            "Why 100 Hz matters: A leaking gasket shifts 1 kHz gain by only $-0.025\\,\\mathrm{dB}$ (passes routine QC), yet creates a $24.6^\\circ$ phase lead at 100 Hz ($11.7\\times$ the 2 cm acoustic phase).",
        ),
        CHARCOAL, fill=TINT_NEUTRAL,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 227 (Ch04): Classic Two-Stage Geometric Localization (GCC -> WLS -> LM)
# ---------------------------------------------------------------------------
def build_fig227(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "经典两阶段几何定位闭环（VAD GCC-PHAT → 闭式 SX / Chan-Ho → 阻尼 GLS-LM）",
        "Two-Stage Geometric Localization (VAD GCC-PHAT → SX / Chan-Ho → GLS-LM)",
    )
    fig, ax = _make_canvas(title, fig_h=6.0, y_max=110.0)

    b1 = _draw_card(
        ax, 1.5, 67.5, 20.5, 36.5,
        _t(lang, "01 宽带多麦输入", "01 Wideband Input"),
        _t(
            lang,
            "$M$ 麦短时复谱\n$X_m[k,\\ell]$\n构成 $M(M-1)/2$ 对\n或参考麦对 $(m,1)$",
            "$M$-mic STFT\n$X_m[k,\\ell]$\n$M(M-1)/2$ pairs\nor ref pairs $(m,1)$",
        ),
        BLUE,
    )

    b2 = _draw_card(
        ax, 25.0, 67.5, 27.5, 36.5,
        _t(lang, "02 VAD 门控 GCC-PHAT", "02 VAD-Gated GCC-PHAT"),
        _t(
            lang,
            "多帧 VAD 筛选直达活跃帧\nPHAT 相位白化互谱 + IFFT\n抛物线/零填亚采样插值\n输出 $\\hat\\tau_{ij}$ 与协方差 $\\mathbf{Q}$",
            "Multi-frame VAD selects speech\nPHAT whitened CSD + IFFT\nParabolic/zero-pad subsample\nOutputs $\\hat\\tau_{ij}$ & cov. $\\mathbf{Q}$",
        ),
        PURPLE,
    )

    b3 = _draw_card(
        ax, 55.5, 67.5, 43.0, 36.5,
        _t(lang, "03 闭式线性初值（SX / Chan–Ho WLS）", "03 Closed-Form Init (SX / Chan–Ho WLS)"),
        _t(
            lang,
            "路径 A · 球面插值 SX：最小化球面残差直解 $\\vec p_0$\n路径 B · Chan–Ho 两步 WLS：线性解 $[x,y,z,r_1]^\\top$ 后再加权约束 $r_1^2=\\|\\vec p-\\vec r_1\\|^2$\n无迭代输出高质量 3D 初值，避开局部极小",
            "Path A · Spherical Interp. (SX): closed-form spherical fit $\\vec p_0$\nPath B · Chan–Ho 2-Step WLS: linear $[x,y,z,r_1]^\\top$ then second WLS enforcing $r_1^2=\\|\\vec p-\\vec r_1\\|^2$\nIteration-free 3D init avoiding local minima",
        ),
        AMBER,
    )

    _draw_arrow(ax, (b1["x1"], b1["cy"]), (b2["x0"], b2["cy"]), color=BLUE)
    _draw_arrow(ax, (b2["x1"], b2["cy"]), (b3["x0"], b3["cy"]), color=PURPLE)

    # Bottom Zone: offset label_x to right of incoming arrow (x=5.0)
    _draw_zone(
        ax, 1.5, 19.0, 72.5, 43.0,
        _t(lang, "04 阶段 2 · Nielsen 增益比阻尼 GLS-LM 迭代闭环", "04 Stage 2 · Nielsen Damped GLS-LM 3D Loop"),
        GREEN, fill=TINT_GREEN, header_h=5.8, label_x_offset=8.5,
    )

    lm1 = _draw_card(
        ax, 3.2, 24.5, 20.5, 30.5,
        _t(lang, "残差与雅可比", "Residual & Jac."),
        _t(
            lang,
            "$\\vec e=\\Delta\\vec r_{\\mathrm{obs}}-\\Delta\\vec r(\\vec p)$\n视线差雅可比 $\\mathbf{J}$\n$\\mathbf{H}=\\mathbf{J}^\\top\\mathbf{Q}^{-1}\\mathbf{J}$\n$\\vec g=\\mathbf{J}^\\top\\mathbf{Q}^{-1}\\vec e$",
            "$\\vec e=\\Delta\\vec r_{\\mathrm{obs}}-\\Delta\\vec r(\\vec p)$\nLOS Jacobian $\\mathbf{J}$\n$\\mathbf{H}=\\mathbf{J}^\\top\\mathbf{Q}^{-1}\\mathbf{J}$\n$\\vec g=\\mathbf{J}^\\top\\mathbf{Q}^{-1}\\vec e$",
        ),
        GREEN, fill=AXES_BG,
    )

    lm2 = _draw_card(
        ax, 26.8, 24.5, 20.5, 30.5,
        _t(lang, "阻尼步长求解", "Damped Step"),
        _t(
            lang,
            "求解线性方程组:\n$(\\mathbf{H}+\\mu\\mathbf{I})\\Delta\\vec p=\\vec g$\n试探更新:\n$\\vec p_{\\mathrm{try}}=\\vec p+\\Delta\\vec p$",
            "Solve linear system:\n$(\\mathbf{H}+\\mu\\mathbf{I})\\Delta\\vec p=\\vec g$\nTrial update:\n$\\vec p_{\\mathrm{try}}=\\vec p+\\Delta\\vec p$",
        ),
        GREEN, fill=AXES_BG,
    )

    lm3 = _draw_card(
        ax, 50.3, 24.5, 22.0, 30.5,
        _t(lang, "Nielsen 增益比 $\\rho$", "Nielsen Ratio $\\rho$"),
        _t(
            lang,
            "$\\rho>0$：接受并缩 $\\mu$\n$\\mu\\leftarrow\\mu\\max(\\frac{1}{3},1-(2\\rho-1)^3)$\n$\\rho\\leq 0$：拒绝并加倍\n$\\mu\\leftarrow\\mu\\nu,\\ \\nu\\leftarrow 2\\nu$",
            "$\\rho>0$: accept, shrink $\\mu$\n$\\mu\\leftarrow\\mu\\max(\\frac{1}{3},1-(2\\rho-1)^3)$\n$\\rho\\leq 0$: reject & grow\n$\\mu\\leftarrow\\mu\\nu,\\ \\nu\\leftarrow 2\\nu$",
        ),
        BLUE, fill=TINT_BLUE,
    )

    out = _draw_card(
        ax, 77.0, 19.0, 21.5, 43.0,
        _t(lang, "05 3D 精确定位输出", "05 3D Output"),
        _t(
            lang,
            "收敛判据:\n$\\|\\Delta\\vec p\\|<10^{-8}$ 或\n$\\|\\vec g\\|_\\infty<10^{-9}$\n输出 $(x,y,z)$ 或\n逆距离 $(\\theta,\\rho=1/r)$\n4 步逼近 CRLB",
            "Convergence:\n$\\|\\Delta\\vec p\\|<10^{-8}$ or\n$\\|\\vec g\\|_\\infty<10^{-9}$\nOutputs $(x,y,z)$ or\ninv-range $(\\theta,\\rho=1/r)$\nHits CRLB in ~4 iters",
        ),
        GREEN, fill=AXES_BG,
    )

    # Connect b3 -> lm1 cleanly at x=5.6 (strictly left of zone label starting at x=10.0!)
    _draw_ortho_arrow(
        ax,
        [(b3["cx"], b3["y0"]), (b3["cx"], 64.6), (5.6, 64.6), (5.6, lm1["y1"])],
        color=AMBER,
    )
    _draw_arrow(ax, (lm1["x1"], lm1["cy"]), (lm2["x0"], lm2["cy"]), color=GREEN)
    _draw_arrow(ax, (lm2["x1"], lm2["cy"]), (lm3["x0"], lm3["cy"]), color=GREEN)
    _draw_ortho_arrow(
        ax,
        [(lm3["cx"], lm3["y0"]), (lm3["cx"], 21.0), (lm1["cx"], 21.0), (lm1["cx"], lm1["y0"])],
        color=BLUE, ls="--",
    )
    _draw_arrow(ax, (lm3["x1"], lm3["cy"]), (out["x0"], lm3["cy"]), color=GREEN)

    _draw_footer_bar(
        ax, 1.5, 2.0, 97.0, 14.0,
        _t(
            lang,
            "误差边界（GDOP / VDOP）：端射区误差按 $1/|\\cos\\theta|$ 剧烈放大；纯水平面阵在零仰角附近测高发散；多人同讲时 TDOA 峰难以配对，须切入空间谱/子空间引擎。",
            "GDOP / VDOP Boundary: Endfire error scales as $1/|\\cos\\theta|$; planar arrays suffer VDOP near $0^\\circ$ elevation; simultaneous speakers break TDOA pairing (use SRP/subspace).",
        ),
        RED, fill=TINT_RED,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 228 (Ch04): Wideband Localization Dual Engines (SRP-PHAT & Subspace)
# ---------------------------------------------------------------------------
def build_fig228(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "宽带声源定位双引擎：SRP-PHAT 四大加速 vs 直达筛选与子空间超分辨",
        "Wideband Localization Dual Engines: Accelerated SRP-PHAT vs Subspace",
    )
    fig, ax = _make_canvas(title, fig_h=6.0, y_max=110.0)

    inp = _draw_card(
        ax, 1.5, 31.0, 13.5, 48.0,
        _t(lang, "宽带输入", "Wideband Input"),
        _t(
            lang,
            "$M$ 麦 STFT\n$X[k,\\ell]$\n跨频 $f_1\\dots f_J$\n$M(M-1)/2$ 对",
            "$M$-mic STFT\n$X[k,\\ell]$\nBins $f_1\\dots f_J$\n$M(M-1)/2$ pairs",
        ),
        CHARCOAL, fill=TINT_NEUTRAL, pad_x_px=8.0,
    )

    # TOP ENGINE: SRP-PHAT 4 Accelerations
    _draw_zone(
        ax, 17.8, 56.5, 80.7, 50.5,
        _t(lang, "上路引擎 · SRP-PHAT 跨麦对空间响应累积与四大工业加速路线", "Top Engine · SRP-PHAT Spatial Response & Four Acceleration Routes"),
        BLUE, fill=TINT_BLUE, header_h=5.8,
    )

    srp0 = _draw_card(
        ax, 19.2, 61.0, 14.5, 38.0,
        _t(lang, "平滑 PHAT", "Smoothed PHAT"),
        _t(
            lang,
            "逐对白化\n互谱 $\\bar{\\vec g}$\n形状 $(BF,)$\n去幅保相",
            "Whitened\nCSD $\\bar{\\vec g}$\nShape $(BF,)$\nPhase-only",
        ),
        BLUE, fill=AXES_BG, pad_x_px=8.0,
    )

    # 2x2 Grid of 4 parallel SRP Acceleration Routes inside an outer option frame
    _draw_zone(
        ax, 36.2, 59.0, 45.8, 41.2,
        "",
        BLUE, fill=PAPER_BG, ls=":", lw=1.0, header_h=0.0, zorder=1.5,
    )
    a1 = _draw_card(
        ax, 37.2, 80.8, 21.3, 18.0,
        _t(lang, "1. SRC 随机区域收缩", "1. SRC Region Shrink"),
        _t(lang, "撒点取 Top 缩包围盒\n免存大表、轻量快速", "Top-N bbox shrink\nNo LUT; lightweight"),
        BLUE, fill=AXES_BG, pad_x_px=7.0,
    )
    a2 = _draw_card(
        ax, 59.6, 80.8, 21.3, 18.0,
        _t(lang, "2. H-SRP 八叉树定界", "2. H-SRP Octree BnB"),
        _t(lang, "按上界 $U(V)$ 无损剪枝\n提速 10～50$\\times$", "Exact upper bound $U(V)$\n10–50$\\times$ speedup"),
        GREEN, fill=TINT_GREEN, pad_x_px=7.0,
    )
    a3 = _draw_card(
        ax, 37.2, 60.4, 21.3, 18.0,
        _t(lang, "3. SVD-PHAT 低秩投影", "3. SVD-PHAT Low-Rank"),
        _t(lang, "$\\mathbf{W}\\approx\\mathbf{U}_r\\boldsymbol{\\Sigma}_r\\mathbf{V}_r^H$\n提速 15～100$\\times$", "$\\mathbf{W}\\approx\\mathbf{U}_r\\boldsymbol{\\Sigma}_r\\mathbf{V}_r^H$\n15–100$\\times$ speedup"),
        PURPLE, fill=TINT_PURPLE, pad_x_px=7.0,
    )
    a4 = _draw_card(
        ax, 59.6, 60.4, 21.3, 18.0,
        _t(lang, "4. SMP-PHAT 共享基线", "4. SMP-PHAT Baselines"),
        _t(lang, "同/反基线先合并再 IFFT\n远场提速约 5$\\times$", "Merge equal baselines\n~5$\\times$ far-field speedup"),
        AMBER, fill=TINT_AMBER, pad_x_px=7.0,
    )

    srp_out = _draw_card(
        ax, 84.8, 61.0, 12.4, 38.0,
        _t(lang, "全局寻峰", "Global Peak"),
        _t(
            lang,
            "输出\n3D DOA\n抗混响\n免 $K$ 先验",
            "Outputs\n3D DOA\nRobust\nNo $K$ prior",
        ),
        BLUE, fill=AXES_BG, pad_x_px=6.0,
    )

    _draw_ortho_arrow(ax, [(inp["x1"], 64.0), (16.4, 64.0), (16.4, srp0["cy"]), (srp0["x0"], srp0["cy"])], color=BLUE)
    _draw_arrow(ax, (srp0["x1"], srp0["cy"]), (36.2, srp0["cy"]), color=BLUE)
    _draw_arrow(ax, (82.0, srp0["cy"]), (srp_out["x0"], srp0["cy"]), color=BLUE)

    # BOTTOM ENGINE: DPD/CDR -> FBSS -> Subspace Super-Resolution
    _draw_zone(
        ax, 17.8, 2.5, 80.7, 50.5,
        _t(lang, "下路引擎 · 直达起振筛选 → 前后向空间平滑 → 高分辨子空间解算", "Bottom Engine · Direct-Path Selection → FBSS → Super-Res Subspace"),
        GREEN, fill=TINT_GREEN, header_h=5.8,
    )

    sub1 = _draw_card(
        ax, 19.2, 7.0, 19.2, 38.5,
        _t(lang, "1. DPD / 盲 CDR", "1. DPD / Blind CDR"),
        _t(
            lang,
            "直达主导测试 DPD\n$\\lambda_1/\\lambda_2>\\tau_{\\mathrm{dpd}}$\n或盲直达混响比 CDR\n筛除强反射污染格点",
            "Direct-path test DPD\n$\\lambda_1/\\lambda_2>\\tau_{\\mathrm{dpd}}$\nor blind CDR gating\nDrops reverb bins",
        ),
        AMBER, fill=TINT_AMBER, pad_x_px=8.0,
    )

    sub2 = _draw_card(
        ax, 41.2, 7.0, 19.2, 38.5,
        _t(lang, "2. FBSS 空间平滑", "2. FBSS Smoothing"),
        _t(
            lang,
            "前后向子阵平均\n恢复相干反射秩\n配 AIC / MDL / SORTE\n估计活跃声源数 $\\hat K$",
            "Fwd-bwd subarray avg.\nRestores coherent rank\nAIC / MDL / SORTE\nestimates count $\\hat K$",
        ),
        PURPLE, fill=TINT_PURPLE, pad_x_px=8.0,
    )

    sub3 = _draw_card(
        ax, 63.2, 7.0, 19.6, 38.5,
        _t(lang, "3. 子空间超分辨", "3. Subspace Solver"),
        _t(
            lang,
            "• Root-MUSIC 单位圆根\n• TLS-ESPRIT (约 30$\\times$)\n• TOPS / RSS 宽带聚焦\n跨频对齐破多径",
            "• Root-MUSIC roots\n• TLS-ESPRIT (~30$\\times$)\n• TOPS / RSS focusing\nCross-band alignment",
        ),
        GREEN, fill=AXES_BG, pad_x_px=8.0,
    )

    sub_out = _draw_card(
        ax, 85.2, 7.0, 12.0, 38.5,
        _t(lang, "多源 DOA", "Multi-DOA"),
        _t(
            lang,
            "突破瑞利\n分辨极限\n分离邻近\n多声源",
            "Beats\nRayleigh\nlimit for\nclose srcs",
        ),
        GREEN, fill=AXES_BG, pad_x_px=6.0,
    )

    _draw_ortho_arrow(ax, [(inp["x1"], 45.0), (16.4, 45.0), (16.4, sub1["cy"]), (sub1["x0"], sub1["cy"])], color=GREEN)
    _draw_arrow(ax, (sub1["x1"], sub1["cy"]), (sub2["x0"], sub2["cy"]), color=AMBER)
    _draw_arrow(ax, (sub2["x1"], sub2["cy"]), (sub3["x0"], sub3["cy"]), color=PURPLE)
    _draw_arrow(ax, (sub3["x1"], sub3["cy"]), (sub_out["x0"], sub_out["cy"]), color=GREEN)

    return fig


# ---------------------------------------------------------------------------
# Figure 229 (Ch04): Modern 3D SELD Multi-ACCDOA Train & Inference Pipeline
# ---------------------------------------------------------------------------
def build_fig229(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "现代 3D SELD 训练与推理流水线（SALSA-Lite + ACS + Multi-ACCDOA / ADPIT）",
        "Modern 3D SELD Train & Inference (SALSA-Lite + ACS + Multi-ACCDOA / ADPIT)",
    )
    fig, ax = _make_canvas(title, fig_h=6.0, y_max=110.0)

    # Top Training-Only Augmentation Zone (widened to 72.5 so both title and body fit generously)
    _draw_zone(
        ax, 1.5, 76.5, 73.0, 30.5,
        _t(lang, "仅训练期 · 物理等效空间增强（无损 8× 样本扩增）", "Train-Only · Physics-Consistent Spatial Augmentation (8× Lossless)"),
        AMBER, fill=TINT_AMBER, header_h=5.8,
    )
    aug = _draw_card(
        ax, 3.2, 79.2, 69.6, 20.5,
        _t(lang, "ACS 8 组空间通道交换与旋转（FOA / 正四面体 MIC）", "ACS 8-Fold Audio Channel Swapping (FOA / Tetra MIC)"),
        _t(
            lang,
            "通道置换与翻号 ($0^\\circ, \\pm 90^\\circ, 180^\\circ \\times$ 上下镜像) + 同步旋转 3D 标签 $(x,y,z)$，免重算 RIR",
            "Channel swap/sign-flip ($0^\\circ, \\pm 90^\\circ, 180^\\circ \\times$ flip) + rotate 3D labels $(x,y,z)$; no RIR re-sim",
        ),
        AMBER, fill=AXES_BG,
    )

    # Core Shared Backbone Row (middle, y in [32.5, 70.0])
    fe = _draw_card(
        ax, 1.5, 32.5, 22.8, 37.5,
        _t(lang, "01 SALSA-Lite 前端", "01 SALSA-Lite Front"),
        _t(
            lang,
            "FOA / 4-mic STFT\n对数幅谱 + 归一化\n相位差 NIPD ($2M-1$)\n$f>f_{\\mathrm{alias}}$ 硬置零\n防相位卷绕污染",
            "FOA / 4-mic STFT\nLog-mag + normalized\nIPD ($2M-1$ ch.)\nZero above $f_{\\mathrm{alias}}$\nPrevents aliasing",
        ),
        BLUE,
    )

    bb = _draw_card(
        ax, 27.3, 32.5, 26.8, 37.5,
        _t(lang, "02 时频空深度骨干", "02 Spatial-TF Backbone"),
        _t(
            lang,
            "2D CNN 下采样至 10 Hz\nCST-former 三轴注意\n(通道 CA → 频 SA → 时 TA)\n或线性 SELD-Mamba\n输出特征 $[B, T, D]$",
            "2D CNN pool to 10 Hz\nCST-former decoupled\n(CA → SA → TA attn.)\nor linear SELD-Mamba\nOutputs $[B, T, D]$",
        ),
        BLUE,
    )

    head = _draw_card(
        ax, 57.0, 32.5, 17.5, 37.5,
        _t(lang, "03 多轨输出头", "03 Multi-Track"),
        _t(
            lang,
            "Multi-ACCDOA\n每类 $N=3$ 轨\n$[B,T,3,C,3/4]$\n模长=活跃度\n方向=3D DOA\n+ 可选距离 $d$",
            "Multi-ACCDOA\n$N=3$ tracks/cls\n$[B,T,3,C,3/4]$\nNorm = activity\nDir = 3D DOA\n+ optional dist $d$",
        ),
        PURPLE, pad_x_px=8.0,
    )

    # Right Upper: Training Loss (ADPIT)
    tr_loss = _draw_card(
        ax, 78.2, 60.5, 20.3, 46.5,
        _t(lang, "训练 · ADPIT 损失", "Train · ADPIT Loss"),
        _t(
            lang,
            "辅助复制排列不变训练\n将活跃真值复制到空轨\n消除空轨虚警歧义\n枚举排列 $\\pi\\in\\mathcal{P}$\n取最小张量 MSE 反传\n解同类多源重叠坍缩",
            "Aux. Duplicating PIT\nDuplicates active target\ninto idle slots\nMin-MSE over perms $\\pi$\nResolves same-class\noverlap collapse",
        ),
        PURPLE, fill=TINT_PURPLE, pad_x_px=8.0,
    )

    # Right Lower: Inference Track Unification
    inf_post = _draw_card(
        ax, 78.2, 16.5, 20.3, 40.0,
        _t(lang, "推理 · 轨统一去重", "Infer · Unification"),
        _t(
            lang,
            "1. 滤出活跃轨\n$\\|\\hat{y}_{c,n}\\|_2>0.5$\n2. 合并同类夹角\n$<15^\\circ$ 重复预测\n输出 3D 方位+距离\n+ 声事件类别",
            "1. Keep active tracks\n$\\|\\hat{y}_{c,n}\\|_2>0.5$\n2. Merge same-class\npairs within $<15^\\circ$\nOutputs 3D DOA +\ndistance + event",
        ),
        GREEN, fill=TINT_GREEN, pad_x_px=8.0,
    )

    _draw_arrow(ax, (fe["cx"], aug["y0"]), (fe["cx"], fe["y1"]), color=AMBER, ls="--")
    _draw_arrow(ax, (fe["x1"], fe["cy"]), (bb["x0"], bb["cy"]), color=BLUE)
    _draw_arrow(ax, (bb["x1"], bb["cy"]), (head["x0"], head["cy"]), color=BLUE)
    _draw_ortho_arrow(
        ax,
        [(head["x1"], head["cy"] + 8.0), (76.4, head["cy"] + 8.0), (76.4, tr_loss["cy"]), (tr_loss["x0"], tr_loss["cy"])],
        color=PURPLE, ls="--",
    )
    _draw_ortho_arrow(
        ax,
        [(head["x1"], head["cy"] - 8.0), (76.4, head["cy"] - 8.0), (76.4, inf_post["cy"]), (inf_post["x0"], inf_post["cy"])],
        color=GREEN,
    )

    _draw_card(
        ax, 1.5, 2.0, 73.0, 26.5,
        _t(lang, "关键工程口径对比", "Key Engineering Takeaways"),
        _t(
            lang,
            "• 相比分头 SELDnet（BCE + $\\beta\\cdot$MSE 梯度打架、同类双源坍缩），Multi-ACCDOA 单一 MSE 免调 $\\beta$\n• 轨统一去重零状态缓存、零额外延迟；DCASE 2024+ 扩展第 4 维输出绝对物理距离（3D SELD）",
            "• Unlike split-head SELDnet (BCE + $\\beta\\cdot$MSE clash & same-class collapse), Multi-ACCDOA uses single MSE\n• Track Unification adds zero delay/state; DCASE 2024+ appends a 4th scalar for absolute distance",
        ),
        CHARCOAL, fill=TINT_NEUTRAL, title_ratio=0.28,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 230 (Ch05): Classic Beamforming Unified Architecture
# ---------------------------------------------------------------------------
def build_fig230(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "经典波束形成统一架构（MVDR-WNG / GSC-ABM / Frost / SDW-MWF + 盲后滤）",
        "Classic Beamforming Unified Architecture (MVDR / GSC / Frost / SDW-MWF + SPP)",
    )
    fig, ax = _make_canvas(title, fig_h=6.1, y_max=112.0)

    inp = _draw_card(
        ax, 1.5, 27.0, 14.5, 62.0,
        _t(lang, "多麦输入", "Array Input"),
        _t(
            lang,
            "STFT 复谱\n$\\vec x[k,\\ell]$\n\n导向 $\\vec a_0$\n或约束 $\\mathbf{C}$\n\n协方差估计\n$\\hat{\\mathbf{R}}_{nn},\\hat{\\mathbf{R}}_{ss}$",
            "STFT vector\n$\\vec x[k,\\ell]$\n\nSteering $\\vec a_0$\nor constr. $\\mathbf{C}$\n\nCovariances\n$\\hat{\\mathbf{R}}_{nn},\\hat{\\mathbf{R}}_{ss}$",
        ),
        CHARCOAL, fill=TINT_NEUTRAL, pad_x_px=8.0,
    )

    r1 = _draw_card(
        ax, 19.6, 86.0, 49.0, 21.5,
        _t(lang, "1. MVDR + 特征域 $O(M)$ WNG 二分加载", "1. MVDR + $O(M)$ Eigendomain WNG Bisection"),
        _t(
            lang,
            "一次 EVD $\\hat{\\mathbf{R}}_{nn}=\\mathbf{U}\\boldsymbol{\\Lambda}\\mathbf{U}^H$，标量二分 60 步锁定 $\\delta^\\star$ 守 $G_{\\mathrm{WNG}}\\geq G_{\\min}$",
            "One EVD $\\hat{\\mathbf{R}}_{nn}=\\mathbf{U}\\boldsymbol{\\Lambda}\\mathbf{U}^H$; 60-step $O(M)$ bisection finds $\\delta^\\star$ for $G_{\\mathrm{WNG}}\\geq G_{\\min}$",
        ),
        BLUE, fill=TINT_BLUE,
    )

    r2 = _draw_card(
        ax, 19.6, 62.5, 49.0, 20.5,
        _t(lang, "2. GSC 阻塞矩阵 / ABM + TJR 双讲冻结", "2. GSC Blocking Matrix / ABM + TJR Freeze"),
        _t(
            lang,
            "上路 $\\vec w_q$ 保目标；下路 $\\mathbf{B}$/ABM 挡目标抽干扰；高 TJR 冻结 $\\vec w_a$ 防自消",
            "Upper $\\vec w_q$ keeps target; lower $\\mathbf{B}$/ABM cancels jammer; high-TJR freezes $\\vec w_a$",
        ),
        AMBER, fill=TINT_AMBER,
    )

    r3 = _draw_card(
        ax, 19.6, 39.5, 49.0, 20.0,
        _t(lang, "3. LCMV / Frost 线性约束投影", "3. LCMV / Frost Constrained Projection"),
        _t(
            lang,
            "多零陷或一阶导数平顶约束 $\\mathbf{C}^H\\vec w=\\vec f$（质心为原点防 WNG 塌陷）",
            "Multi-null or derivative flat-top $\\mathbf{C}^H\\vec w=\\vec f$ (centroid origin protects WNG)",
        ),
        PURPLE, fill=TINT_PURPLE,
    )

    r4 = _draw_card(
        ax, 19.6, 16.5, 49.0, 20.0,
        _t(lang, "4. SDW-MWF 失真加权（$\\mu\\to 0^+$ 退化 MVDR）", "4. SDW-MWF Trade-off ($\\mu\\to 0^+$ MVDR)"),
        _t(
            lang,
            "$\\vec w=(\\mathbf{R}_{ss}+\\mu\\mathbf{R}_{nn})^{-1}\\mathbf{R}_{ss}\\vec e_r$；秩一时分解为 MVDR $\\times$ 维纳标量 $G_\\mu$",
            "$\\vec w=(\\mathbf{R}_{ss}+\\mu\\mathbf{R}_{nn})^{-1}\\mathbf{R}_{ss}\\vec e_r$; rank-1 splits into MVDR $\\times$ scalar $G_\\mu$",
        ),
        GREEN, fill=TINT_GREEN,
    )

    uni = _draw_card(
        ax, 72.5, 59.5, 26.0, 48.0,
        _t(lang, "秩一代数统一", "Rank-1 Unification"),
        _t(
            lang,
            "所有经典解共线于\n$\\vec w\\propto\\mathbf{R}_{nn}^{-1}\\vec b$\n同享最大窄带 SNR\n仅差逐频实标量增益\n\n工程首选 Souden /\nCW-RTF 保跨频相位",
            "All solutions collinear\n$\\vec w\\propto\\mathbf{R}_{nn}^{-1}\\vec b$\nSame max narrowband SNR\nDiffer only by scalar gain\n\nSouden / CW-RTF\npreserves ref-mic phase",
        ),
        BLUE, fill=AXES_BG,
    )

    pf = _draw_card(
        ax, 72.5, 16.5, 26.0, 38.0,
        _t(lang, "盲 MCRA-SPP 后置滤波", "Blind MCRA-SPP Post"),
        _t(
            lang,
            "零 Oracle 跟踪残余弥散噪\nOM-LSA 对数谱增益 $G[k,\\ell]$\n消除低频漏噪与水滴音乐噪\n→ 输出增强单/双耳波形",
            "Zero-Oracle diffuse tracking\nOM-LSA log-spec gain $G[k,\\ell]$\nSuppresses diffuse & musical\n→ Enhanced mono/binaural",
        ),
        GREEN, fill=TINT_GREEN,
    )

    bus_x_l = 17.8
    ax.plot([bus_x_l, bus_x_l], [r4["cy"], r1["cy"]], color=CHARCOAL, lw=1.65, zorder=4.5)
    ax.plot([inp["x1"], bus_x_l], [inp["cy"], inp["cy"]], color=CHARCOAL, lw=1.65, zorder=4.5)
    for row, col in ((r1, BLUE), (r2, AMBER), (r3, PURPLE), (r4, GREEN)):
        _draw_arrow(ax, (bus_x_l, row["cy"]), (row["x0"], row["cy"]), color=col)

    bus_x_r = 70.4
    ax.plot([bus_x_r, bus_x_r], [r4["cy"], r1["cy"]], color=BLUE, lw=1.65, zorder=4.5)
    for row in (r1, r2, r3, r4):
        ax.plot([row["x1"], bus_x_r], [row["cy"], row["cy"]], color=BLUE, lw=1.5, zorder=4.5)
    _draw_arrow(ax, (bus_x_r, uni["cy"]), (uni["x0"], uni["cy"]), color=BLUE)
    _draw_arrow(ax, (uni["cx"], uni["y0"]), (pf["cx"], pf["y1"]), color=GREEN)

    _draw_footer_bar(
        ax, 1.5, 1.8, 97.0, 12.2,
        _t(
            lang,
            "选型边界：强混响下 $\\mathbf{R}_{ss}$ 满秩时不可套用秩一分解；裸 GEV-BAN 保留任意逐频相位须做参考麦对齐；双耳穿戴须用 BLCMV 守住 ITD/ILD。",
            "Boundaries: Full-rank $\\mathbf{R}_{ss}$ in strong reverb breaks rank-1 split; raw GEV-BAN requires ref-mic phase alignment; wearables need BLCMV to preserve ITD/ILD.",
        ),
        RED, fill=TINT_RED,
    )

    return fig


# ---------------------------------------------------------------------------
# Figure 231 (Ch05): Differentiable Hybrid MVDR & Full-Neural oSpatialNet Flow
# ---------------------------------------------------------------------------
def build_fig231(lang: str) -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    title = _t(
        lang,
        "现代可微混合波束（WNG-MVDR）与全神经因果空谱滤波（oSpatialNet）流水线",
        "Differentiable Hybrid MVDR (WNG-MVDR) vs Causal oSpatialNet-Mamba Pipeline",
    )
    fig, ax = _make_canvas(title, fig_h=6.3, y_max=116.0)

    top_in = _draw_footer_bar(
        ax, 1.5, 100.5, 97.0, 13.0,
        _t(
            lang,
            "共享数据入口：在线多麦动态 RIR 混音（随机房型/运动轨迹）+ 真实噪声（RealMAN / LibriSpeech） → 多麦 STFT $\\vec X: [B, M, F, T]$",
            "Shared Input: Online Multi-Mic Dynamic RIR Mixing (Random Room/Motion) + Real Noise (RealMAN / LibriSpeech) → STFT $\\vec X: [B, M, F, T]$",
        ),
        CHARCOAL, fill=TINT_NEUTRAL,
    )

    # TRACK A (Upper): Differentiable Hybrid WNG-MVDR + Wirtinger Adjoint
    _draw_zone(
        ax, 4.2, 51.5, 76.2, 45.5,
        _t(lang, "路线 A · 可微混合波束（WNG-MVDR + Wirtinger 伴随反传）", "Route A · Differentiable Hybrid Beamformer (WNG-MVDR + Adjoint)"),
        BLUE, fill=TINT_BLUE, header_h=5.6,
    )

    a1 = _draw_card(
        ax, 5.8, 65.5, 20.8, 25.0,
        _t(lang, "双分支神经估计", "Dual-Branch Net"),
        _t(
            lang,
            "分支 1：掩码 $M_s, M_n$\n统计 $\\hat{\\mathbf{R}}_{ss}, \\hat{\\mathbf{R}}_{nn}$\n分支 2：频变下限 $\\gamma[k]$",
            "Br. 1: Masks $M_s, M_n$\nStats $\\hat{\\mathbf{R}}_{ss}, \\hat{\\mathbf{R}}_{nn}$\nBr. 2: Freq-wise $\\gamma[k]$",
        ),
        BLUE, fill=AXES_BG, pad_x_px=7.0,
    )

    a2 = _draw_card(
        ax, 29.0, 65.5, 28.0, 25.0,
        _t(lang, "FP32/C64 可微线性求解", "FP32/C64 Diff. Solve"),
        _t(
            lang,
            "相对对角加载 + Cholesky 求解\n特征域二分隐式锁定 $\\delta^\\star(\\gamma[k])$\n强制 Complex64 防 FP16 NaN",
            "Rel. diag. load + Cholesky solve\nEigendomain $\\delta^\\star(\\gamma[k])$ WNG\nComplex64 prevents FP16 NaN",
        ),
        PURPLE, fill=TINT_PURPLE, pad_x_px=7.0,
    )

    a3 = _draw_card(
        ax, 59.4, 65.5, 19.6, 25.0,
        _t(lang, "线性滤波保真输出", "Linear Filtering"),
        _t(
            lang,
            "$\\hat S=\\vec w^H\\vec x$ → iSTFT\n严守线性无畸变\n极低 ASR 词错率",
            "$\\hat S=\\vec w^H\\vec x$ → iSTFT\nStrict linear sum\nLow ASR WER",
        ),
        GREEN, fill=TINT_GREEN, pad_x_px=7.0,
    )

    _draw_footer_bar(
        ax, 5.8, 53.0, 73.2, 10.5,
        _t(
            lang,
            "伴随反传：$\\partial\\mathcal{L}/\\partial\\mathbf{R}^*=-\\mathbf{R}^{-1}\\bar{\\vec u}\\vec u^H$ + 隐函数梯度穿过 $\\delta^\\star$（防 $1/\\lambda_{\\min}^2$ 梯度爆炸，clip=5.0）",
            "Adjoint Backprop: $\\partial\\mathcal{L}/\\partial\\mathbf{R}^*=-\\mathbf{R}^{-1}\\bar{\\vec u}\\vec u^H$ + implicit $\\delta^\\star$ grad (guard $1/\\lambda_{\\min}^2$ explosion, clip=5.0)",
        ),
        RED, fill=TINT_RED, pad_x_px=10.0,
    )

    _draw_arrow(ax, (a1["x1"], a1["cy"]), (a2["x0"], a2["cy"]), color=BLUE)
    _draw_arrow(ax, (a2["x1"], a2["cy"]), (a3["x0"], a3["cy"]), color=PURPLE)

    # TRACK B (Lower): Full-Neural Causal oSpatialNet-Mamba
    _draw_zone(
        ax, 4.2, 2.0, 76.2, 46.5,
        _t(lang, "路线 B · 全神经空谱滤波与因果逐帧 $O(1)$ 缓存（oSpatialNet-Mamba）", "Route B · Full-Neural Spatial Filtering with Causal $O(1)$ Cache (oSpatialNet)"),
        GREEN, fill=TINT_GREEN, header_h=5.6,
    )

    b1 = _draw_card(
        ax, 5.8, 16.5, 17.8, 25.5,
        _t(lang, "因果左填充输入", "Causal Left-Pad"),
        _t(
            lang,
            "单帧 $[1,F,1,2M]$\n拼 4 帧历史缓冲\nConv1d ($k=5$)",
            "Frame $[1,F,1,2M]$\n4-frame left pad\nConv1d ($k=5$)",
        ),
        GREEN, fill=AXES_BG, pad_x_px=6.0,
    )

    b2 = _draw_card(
        ax, 25.8, 16.5, 35.6, 25.5,
        _t(lang, "$L$ 层交替空谱块（8 层）", "$L$ Alternating Blocks ($L=8$)"),
        _t(
            lang,
            "1. Cross-Band：当前帧沿 $F$ 交互（零状态）\n2. Narrow-Band：因果 Mamba（$\\Delta_t$ 瞬忘旧位）\n3. T-ConvFFN：深度左填充时序卷积（$k=5$）",
            "1. Cross-Band: intra-frame $F$ (stateless)\n2. Narrow-Band: causal Mamba ($\\Delta_t$)\n3. T-ConvFFN: left-pad conv ($k=5$)",
        ),
        GREEN, fill=AXES_BG, pad_x_px=7.0,
    )

    b3 = _draw_card(
        ax, 63.6, 16.5, 15.4, 25.5,
        _t(lang, "目标复谱合成", "Complex Synth."),
        _t(
            lang,
            "线性头出复谱\n$[1,F,1,2S]$\nWOLA iSTFT\n延迟 32 ms",
            "Linear head\n$[1,F,1,2S]$\nWOLA iSTFT\nDelay 32 ms",
        ),
        AMBER, fill=TINT_AMBER, pad_x_px=6.0,
    )

    _draw_footer_bar(
        ax, 5.8, 3.6, 73.2, 10.8,
        _t(
            lang,
            "显式 $O(1)$ 流式缓存（与流时长无关，FP32 共 34.7 MiB / FP16 17.4 MiB）：SSM 状态 + Conv 缓冲 + T-ConvFFN 缓冲须显式导出 ONNX 端口",
            "Explicit $O(1)$ State Cache (length-invariant, 34.7 MiB FP32 / 17.4 MiB FP16): SSM state + Conv state + T-ConvFFN buf as explicit ONNX I/O",
        ),
        AMBER, fill=TINT_AMBER, pad_x_px=10.0,
    )

    _draw_arrow(ax, (b1["x1"], b1["cy"]), (b2["x0"], b2["cy"]), color=GREEN)
    _draw_arrow(ax, (b2["x1"], b2["cy"]), (b3["x0"], b3["cy"]), color=GREEN)

    # Right Shared Loss & Deployment Box
    loss_box = _draw_card(
        ax, 84.0, 18.0, 14.5, 68.0,
        _t(lang, "端到端损失\n与部署验收", "E2E Loss &\nDeployment"),
        _t(
            lang,
            "训练联合损失:\n波形 SI-SDR\n+ 复谱 $L_1$\n\n推理对照:\n路线 A 低失真\n路线 B 强抑噪\n(移动 SDR\n12.2 dB)",
            "Joint Loss:\nWave SI-SDR\n+ Spec $L_1$\n\nTrade-off:\nA: low WER\nB: high SDR\n(moving SDR\n12.2 dB)",
        ),
        PURPLE, fill=TINT_PURPLE, pad_x_px=6.0,
    )

    # Left shared input bus feeding BOTH Route A and Route B cleanly
    bus_x = 2.4
    ax.plot([bus_x, bus_x], [b1["cy"], top_in["y0"]], color=CHARCOAL, lw=1.7, zorder=4.5)
    _draw_arrow(ax, (bus_x, a1["cy"]), (a1["x0"], a1["cy"]), color=BLUE)
    _draw_arrow(ax, (bus_x, b1["cy"]), (b1["x0"], b1["cy"]), color=GREEN)
    _draw_ortho_arrow(ax, [(91.2, top_in["y0"]), (91.2, loss_box["y1"])], color=CHARCOAL, ls=":")

    # Clean output arrows from Route A and Route B into Loss/Deployment box
    _draw_ortho_arrow(
        ax,
        [(a3["x1"], a3["cy"]), (81.6, a3["cy"]), (81.6, 65.0), (loss_box["x0"], 65.0)],
        color=BLUE,
    )
    _draw_ortho_arrow(
        ax,
        [(b3["x1"], b3["cy"]), (81.6, b3["cy"]), (81.6, 36.0), (loss_box["x0"], 36.0)],
        color=GREEN,
    )

    return fig


# ---------------------------------------------------------------------------
# Registry (Canonical 11 Filenames & Builders)
# ---------------------------------------------------------------------------
FIGURE_SPECS: tuple[tuple[str, Callable[[str], matplotlib.figure.Figure]], ...] = (
    ("fig221_mems_level_budget_flow.png", build_fig221),
    ("fig222_hrtf_ctf_dtf_minphase_flow.png", build_fig222),
    ("fig223_ism_and_farina_ess_flow.png", build_fig223),
    ("fig224_wola_ctf_oas_covariance_flow.png", build_fig224),
    ("fig225_diffuse_mds_self_calibration_flow.png", build_fig225),
    ("fig226_factory_three_gate_selftest_flow.png", build_fig226),
    ("fig227_gcc_two_stage_wls_lm_flow.png", build_fig227),
    ("fig228_srp_accel_and_subspace_flow.png", build_fig228),
    ("fig229_seld_multi_accdoa_train_infer_flow.png", build_fig229),
    ("fig230_mvdr_wng_gsc_sdwmwf_unified_flow.png", build_fig230),
    ("fig231_diff_mvdr_and_neural_spatial_flow.png", build_fig231),
)

FIGURE_FILENAMES: tuple[str, ...] = tuple(name for name, _ in FIGURE_SPECS)
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = dict(FIGURE_SPECS)


# ---------------------------------------------------------------------------
# Metadata, Generation & Read-Only Check
# ---------------------------------------------------------------------------
def build_flow_metadata(filename: str) -> dict[str, str]:
    """Build canonical PNG provenance metadata matching quality_check{,_en}.py."""
    script_path = ROOT / SOURCE_SCRIPT_REL
    style_path = ROOT / PLOT_STYLE_REL
    script_digest = _sha256_file(script_path)
    style_digest = _sha256_file(style_path)
    gen_inputs = json.dumps(
        {
            SOURCE_SCRIPT_REL: script_digest,
            PLOT_STYLE_REL: style_digest,
        },
        sort_keys=True,
    )
    return build_figure_metadata(
        SOURCE_SCRIPT_REL,
        filename,
        source_script_path=script_path,
        extra={"GeneratorInputs": gen_inputs},
    )


def _matches_only(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_") or filename.startswith(tok):
            return True
    return False


def generate_all(langs: tuple[str, ...], only_tokens: list[str] | None = None) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    errors: list[str] = []

    for lang in langs:
        apply_book_style(lang=lang)
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)

        for filename, builder in FIGURE_SPECS:
            if not _matches_only(filename, only_tokens):
                continue
            dest = out_dir / filename
            fig = builder(lang)
            try:
                sup = getattr(fig, "_suptitle", None)
                if sup is not None and sup.get_text():
                    sup.set_text(strip_figure_prefix(sup.get_text()))

                if lang == "en":
                    _assert_zero_cjk(fig, f"{out_dir.name}/{filename}")

                _assert_markup_hygiene(fig, lang, f"{out_dir.name}/{filename}")

                issues = check_figure_text_collisions(
                    fig,
                    strict_gates=True,
                    min_a4_pt=7.5,
                    min_font_pt=10.0,
                )
                if issues:
                    detail = "; ".join(f"[{it.get('gate', 'BASE')}/{it['kind']}] {it['detail']}" for it in issues[:6])
                    errors.append(f"{out_dir.name}/{filename}: {len(issues)} layout issue(s): {detail}")
                    continue

                meta = build_flow_metadata(filename)
                save_book_figure(
                    fig,
                    dest,
                    dpi=DPI,
                    quantize=True,
                    metadata=meta,
                    bbox_inches="tight",
                    pad_inches=0.06,
                    facecolor=PAPER_BG,
                    close=False,
                    strict_layout=True,
                )
                with Image.open(dest) as img:
                    w_px, h_px = img.size
                size_kib = dest.stat().st_size / 1024.0
                records.append(
                    {
                        "path": f"{out_dir.name}/{filename}",
                        "lang": lang,
                        "width_px": w_px,
                        "height_px": h_px,
                        "size_kib": round(size_kib, 2),
                    }
                )
            finally:
                plt.close(fig)

    if errors:
        raise RuntimeError("Generation failed with validation errors:\n  - " + "\n  - ".join(errors))
    return records


def check_all(langs: tuple[str, ...] = ("zh", "en")) -> tuple[bool, list[dict[str, Any]], list[str]]:
    """Read-only verification of all 22 generated PNGs (existence, size, volume, metadata)."""
    expected_script_digest = _sha256_file(ROOT / SOURCE_SCRIPT_REL)
    expected_style_digest = _sha256_file(ROOT / PLOT_STYLE_REL)
    expected_inputs = {
        SOURCE_SCRIPT_REL: expected_script_digest,
        PLOT_STYLE_REL: expected_style_digest,
    }

    rows: list[dict[str, Any]] = []
    failures: list[str] = []

    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        for filename in FIGURE_FILENAMES:
            dest = out_dir / filename
            rel = f"{out_dir.name}/{filename}"
            if not dest.is_file():
                failures.append(f"MISSING: {rel}")
                continue
            size_kib = dest.stat().st_size / 1024.0
            with Image.open(dest) as img:
                w_px, h_px = img.size
                info = dict(img.info)
                mode = img.mode

            row = {
                "file": rel,
                "width_px": w_px,
                "height_px": h_px,
                "size_kib": round(size_kib, 2),
                "mode": mode,
            }
            rows.append(row)

            if w_px < MIN_W_PX or h_px < MIN_H_PX:
                failures.append(f"DIM_TOO_SMALL: {rel} is {w_px}x{h_px} (< {MIN_W_PX}x{MIN_H_PX})")
            if w_px / float(DPI) > MAX_FIGURE_WIDTH + 1e-6:
                failures.append(f"WIDTH_OVER_MAX: {rel} is {w_px / DPI:.2f} in (> {MAX_FIGURE_WIDTH} in)")
            if size_kib > MAX_FILE_KIB:
                failures.append(f"SIZE_OVER_LIMIT: {rel} is {size_kib:.1f} KiB (> {MAX_FILE_KIB:.0f} KiB)")

            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                failures.append(f"BAD_SOURCE_SCRIPT: {rel} has {info.get('SourceScript')!r}")
            if info.get("FigureFilename") != filename:
                failures.append(f"BAD_FIG_FILENAME: {rel} has {info.get('FigureFilename')!r}")
            if info.get("SourceScriptDigest") != expected_script_digest:
                failures.append(f"STALE_SCRIPT_DIGEST: {rel}")
            raw_inputs = info.get("GeneratorInputs")
            if not raw_inputs:
                failures.append(f"MISSING_GEN_INPUTS: {rel}")
            else:
                try:
                    parsed = json.loads(raw_inputs)
                except Exception as exc:
                    failures.append(f"INVALID_GEN_INPUTS: {rel} ({exc})")
                else:
                    if parsed != expected_inputs:
                        failures.append(f"STALE_GEN_INPUTS: {rel} has {parsed!r}")

    return (len(failures) == 0, rows, failures)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build or verify v3.0 native bilingual vector flowcharts Part 1 (fig221–fig231)."
    )
    parser.add_argument(
        "--lang",
        choices=("zh", "en", "both"),
        default="both",
        help="Language(s) to generate or check (default: both).",
    )
    parser.add_argument(
        "--only",
        default=None,
        help="Comma-separated figure prefixes/names to build (e.g. fig221,fig229).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only audit of generated PNG existence, dimensions, file sizes, and metadata.",
    )
    args = parser.parse_args(argv)
    langs = ("zh", "en") if args.lang == "both" else (args.lang,)

    if args.check:
        ok, rows, failures = check_all(langs)
        for r in rows:
            flag = "" if r["size_kib"] <= TARGET_FILE_KIB else " [>180KiB]"
            print(
                f"OK  {r['file']:<56} {r['width_px']}x{r['height_px']}  "
                f"{r['size_kib']:6.2f} KiB  mode={r['mode']}{flag}"
            )
        if not ok:
            print(f"\nCHECK FAILED ({len(failures)} issue(s)):", file=sys.stderr)
            for msg in failures:
                print(f"  - {msg}", file=sys.stderr)
            return 1
        print(f"\nCHECK PASSED: {len(rows)} figure(s) verified cleanly.")
        return 0

    only_tokens = [tok.strip() for tok in args.only.split(",") if tok.strip()] if args.only else None
    records = generate_all(langs, only_tokens=only_tokens)
    for rec in records:
        print(
            f"GEN {rec['path']:<56} {rec['width_px']}x{rec['height_px']}  "
            f"{rec['size_kib']:6.2f} KiB"
        )
    print(f"\nGenerated {len(records)} figure(s) with strict Gate A–E + zero-CJK verification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
