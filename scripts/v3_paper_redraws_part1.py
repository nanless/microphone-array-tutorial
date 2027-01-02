# -*- coding: utf-8 -*-
"""v3.0 Faithful Bilingual Paper Redraws — Part 1 (Ch01–Ch05: fig263–fig272).

Standalone generator & read-only verifier for 10 publication-grade bilingual
figures redrawn from foundational and SOTA microphone-array papers (Ch01–Ch05):
  - fig263_kuhn_woodworth_itd_dispersion.png     (Ch01, Kuhn 1977 JASA)
  - fig264_ess_harmonics_and_ctf_error.png       (Ch02, Farina 2000; Talmon 2009)
  - fig265_rigid_sphere_bn_and_supernested.png   (Ch03, Rafaely 2005; Pal/Liu 2010/2016)
  - fig266_seldnet_multi_accdoa_salsa_arch.png   (Ch04, Adavanne 2019; Nguyen 2022; Shimada 2022)
  - fig267_cst_former_triaxis_arch.png           (Ch04, Shul & Choi 2024)
  - fig268_ipdnet_ipdnet2_streaming_arch.png     (Ch04, Wang et al. 2024/2025)
  - fig269_fasnet_tac_architecture.png           (Ch05, Luo et al. 2020)
  - fig270_ftjnf_eabnet_taylorbf_arch.png        (Ch05, Tesch 2023; Li et al. 2022)
  - fig271_spatialnet_ospatialnet_mamba_arch.png (Ch05, Quan & Li 2024)
  - fig272_diff_wng_mvdr_and_realman_gap.png     (Ch05, Deng et al. 2026; Yang et al. 2024)

Visual & Publication Contract:
  - Warm paper palette (#FAF9F6), 6 semantic colors & grayscale-safe cues via
    ``scripts/plot_style.py``.
  - Canvas width 8.8–9.4 in, 200 DPI, 256-color indexed PNG ('P'), <= 180 KiB.
  - Strict Gate A–E layout validation, zero CJK/fullwidth leaks in English,
    zero ASCII '->' or bare markup outside math spans, zero missing-glyph warnings.
  - Standard PngInfo metadata: ``SourceScript``, ``FigureFilename``,
    ``SourceScriptDigest``, ``GeneratorInputs``, ``Language``.

Usage (from repository root):
    .venv/bin/python scripts/v3_paper_redraws_part1.py --lang both
    .venv/bin/python scripts/v3_paper_redraws_part1.py --only fig263,fig271 --lang zh
    .venv/bin/python scripts/v3_paper_redraws_part1.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure
from matplotlib.gridspec import GridSpec
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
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
        FS_TICK,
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
        _build_pnginfo,
        add_panel_label,
        apply_book_style,
        check_figure_text_collisions,
        place_top_legend,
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
        FS_TICK,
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
        _build_pnginfo,
        add_panel_label,
        apply_book_style,
        check_figure_text_collisions,
        place_top_legend,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# ---------------------------------------------------------------------------
# Global constants & typography guards
# ---------------------------------------------------------------------------
OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"
SOURCE_SCRIPT_REL = "scripts/v3_paper_redraws_part1.py"
DPI = 200
MAX_SIZE_KIB = 180.0
MIN_WIDTH_IN = 8.8
MAX_WIDTH_IN = 9.45  # Strictly <= 9.50 in (MAX_FIGURE_WIDTH)

# At fig width = 9.05 in, A4 scale is 6.5 / 9.05 = 0.7182 -> 9.8 pt maps to 7.04 pt >= 7.0 pt.
FIG_W = 9.05
FS_SAFE = 9.8
FS_BOX = 9.8
FS_FOOT = 9.8
FS_SUB = 11.2
C_SOUND = 343.0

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


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _clean_ax(ax: plt.Axes, grid: bool = True) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=FS_TICK)
    if grid:
        ax.grid(True, linestyle="--", linewidth=0.7, color=GRID, alpha=0.85)


def _setup_canvas_ax(
    ax: plt.Axes,
    xlim: tuple[float, float] = (0.0, 100.0),
    ylim: tuple[float, float] = (0.0, 100.0),
) -> None:
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_facecolor(PAPER_BG)
    ax.axis("off")


def _light_bbox(edge: str = BORDER, fill: str = PAPER_BG, pad: float = 0.20) -> dict[str, Any]:
    return {
        "boxstyle": f"round,pad={pad},rounding_size=0.18",
        "facecolor": fill,
        "edgecolor": edge,
        "linewidth": 0.9,
        "alpha": 0.97,
    }


def _box(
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
    ls: str = "-",
    fs: float = FS_BOX,
    fw: str = "normal",
    rounding: float = 1.3,
    zorder: float = 4.0,
    linespacing: float = 1.18,
) -> FancyBboxPatch:
    """Draw a crisp rounded block with centered text."""
    patch = FancyBboxPatch(
        (x, y),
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
    if text:
        ax.text(
            x + w * 0.5,
            y + h * 0.5,
            text,
            ha="center",
            va="center",
            fontsize=fs,
            fontweight=fw,
            color=tc,
            linespacing=linespacing,
            zorder=zorder + 1.0,
        )
    return patch


def _group_box(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    *,
    fc: str = AXES_BG,
    ec: str = BORDER,
    title_color: str = INK,
    lw: float = 1.15,
    ls: str = "--",
    rounding: float = 1.8,
    zorder: float = 1.5,
    title_x_pad: float = 1.4,
    title_y_pad: float = 1.4,
    title_fs: float = FS_SAFE,
) -> FancyBboxPatch:
    """Draw a dashed/solid grouping container with a top-left header label."""
    patch = FancyBboxPatch(
        (x, y),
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
    if title:
        ax.text(
            x + title_x_pad,
            y + h - title_y_pad,
            title,
            ha="left",
            va="top",
            fontsize=title_fs,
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
    ms: float = 11.5,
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
        mutation_scale=ms,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _add_footnote(fig: matplotlib.figure.Figure, text: str, y: float = 0.012) -> None:
    fig.text(
        0.5,
        y,
        text,
        ha="center",
        va="bottom",
        fontsize=FS_FOOT,
        color=MUTED,
        style="italic",
    )


# ---------------------------------------------------------------------------
# Pure-NumPy Exact Special Functions & Physics Solvers
# ---------------------------------------------------------------------------
def _spherical_jn_yn(l_max: int, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute exact spherical Bessel j_l(x) and Neumann y_l(x) for l=0..l_max."""
    x_arr = np.asarray(x, dtype=np.float64)
    n_pts = x_arr.size

    y = np.zeros((l_max + 1, n_pts), dtype=np.float64)
    y[0] = -np.cos(x_arr) / x_arr
    if l_max >= 1:
        y[1] = -np.cos(x_arr) / (x_arr * x_arr) - np.sin(x_arr) / x_arr
        for l_idx in range(1, l_max):
            y[l_idx + 1] = ((2 * l_idx + 1) / x_arr) * y[l_idx] - y[l_idx - 1]

    l_start = max(l_max + 35, int(np.ceil(np.max(x_arr))) + 40)
    u_next = np.zeros(n_pts, dtype=np.float64)
    u_curr = np.ones(n_pts, dtype=np.float64)
    saved = np.zeros((l_max + 1, n_pts), dtype=np.float64)
    for l_idx in range(l_start, 0, -1):
        u_prev = ((2 * l_idx + 1) / x_arr) * u_curr - u_next
        if l_idx - 1 <= l_max:
            saved[l_idx - 1] = u_prev
        u_next = u_curr
        u_curr = u_prev
        mag = np.abs(u_curr)
        mask = mag > 1e100
        if np.any(mask):
            inv_m = np.where(mask, 1.0 / np.maximum(mag, 1.0), 1.0)
            u_curr *= inv_m
            u_next *= inv_m
            if l_idx - 1 <= l_max:
                saved[l_idx - 1 :] *= inv_m[None, :]
    if l_start <= l_max:
        saved[l_start] = 1.0

    j0_exact = np.sin(x_arr) / x_arr
    j = saved * (j0_exact / saved[0])[None, :]
    return j, y


def _legendre_all(l_max: int, mu: float) -> np.ndarray:
    P = np.zeros(l_max + 1, dtype=np.float64)
    P[0] = 1.0
    if l_max >= 1:
        P[1] = mu
        for l_idx in range(1, l_max):
            P[l_idx + 1] = ((2 * l_idx + 1) * mu * P[l_idx] - l_idx * P[l_idx - 1]) / (l_idx + 1)
    return P


def _rigid_sphere_surface_pressure(ka: np.ndarray, cos_psi: float, l_max: int = 38) -> np.ndarray:
    """Exact total acoustic pressure on a rigid sphere surface r=a (Kuhn 1977)."""
    j, y = _spherical_jn_yn(l_max + 1, ka)
    h2 = j - 1j * y
    l_vec = np.arange(l_max + 1, dtype=np.float64)[:, None]
    h2_prime = (l_vec / ka[None, :]) * h2[: l_max + 1] - h2[1 : l_max + 2]
    P = _legendre_all(l_max, cos_psi)[:, None]
    l_int = np.arange(l_max + 1)
    coeff = (1j) ** (l_int - 1) * (2 * l_int + 1)
    terms = (coeff[:, None] * P) / h2_prime
    return np.sum(terms, axis=0) / (ka * ka)


# ===========================================================================
# fig263: Kuhn (1977) Rigid-Sphere ITD Dispersion vs Woodworth Ray Limit
# ===========================================================================
def build_fig263(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    a = 0.0875
    freqs = np.geomspace(100.0, 8000.0, 320)
    ka = 2.0 * math.pi * freqs * a / C_SOUND

    angles_deg = [15.0, 45.0, 75.0]
    norm_itd: dict[float, np.ndarray] = {}
    for deg in angles_deg:
        rad = math.radians(deg)
        sin_t = math.sin(rad)
        p_l = _rigid_sphere_surface_pressure(ka, +sin_t, l_max=40)
        p_r = _rigid_sphere_surface_pressure(ka, -sin_t, l_max=40)
        dphi = np.unwrap(np.angle(p_l / p_r))
        if dphi[0] < 0.0:
            dphi = -dphi
        tau_p = dphi / (2.0 * math.pi * freqs)
        norm_itd[deg] = tau_p / ((a / C_SOUND) * sin_t)

    theta_grid = np.linspace(0.0, 90.0, 181)
    th_rad = np.deg2rad(theta_grid)
    itd_kuhn_lf = (3.0 * a / C_SOUND) * np.sin(th_rad) * 1e6
    itd_woodworth = (a / C_SOUND) * (th_rad + np.sin(th_rad)) * 1e6
    itd_free = (2.0 * a / C_SOUND) * np.sin(th_rad) * 1e6

    th60 = math.radians(60.0)
    itd60_lf = (3.0 * a / C_SOUND) * math.sin(th60) * 1e6
    itd60_hf = (a / C_SOUND) * (th60 + math.sin(th60)) * 1e6

    fig = plt.figure(figsize=(FIG_W, 4.95), facecolor=PAPER_BG)
    gs = GridSpec(
        1, 2, figure=fig, width_ratios=[1.20, 1.0], wspace=0.28,
        left=0.078, right=0.975, top=0.75, bottom=0.18,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "刚性球人头散射 ITD 频率色散：低频 Kuhn 极限与高频 Woodworth 渐近",
            "Rigid-Sphere Head ITD Frequency Dispersion: Kuhn Low-Freq vs Woodworth High-Freq",
        ),
        y=0.968,
    )

    # --- Panel (a) ---
    _clean_ax(ax1)
    f_ka1 = C_SOUND / (2.0 * math.pi * a)
    ax1.axvspan(500.0, 2000.0, color=TINT_AMBER, alpha=0.65, zorder=0.5)
    ax1.axvline(f_ka1, color=AMBER, ls=":", lw=1.35, zorder=2.0)
    ax1.axhline(3.0, color=RED, ls="--", lw=1.25, zorder=2.0)
    ax1.axhline(2.0, color=CHARCOAL, ls="-.", lw=1.15, zorder=2.0)

    for deg, col, ls, mk in ((15.0, BLUE, "-", "o"), (45.0, GREEN, "--", "s"), (75.0, PURPLE, "-.", "^")):
        ax1.semilogx(
            freqs,
            norm_itd[deg],
            color=col,
            ls=ls,
            lw=2.0,
            marker=mk,
            markevery=48,
            markersize=4.5,
            label=rf"$\theta = {int(deg)}^\circ$",
            zorder=4.0,
        )

    ax1.set_xlim(100.0, 8000.0)
    ax1.set_ylim(1.78, 3.30)
    ax1.set_xticks([100, 200, 500, 1000, 2000, 4000, 8000])
    ax1.get_xaxis().set_major_formatter(mticker.ScalarFormatter())
    ax1.set_xticklabels(["100", "200", "500", "1k", "2k", "4k", "8k"])
    ax1.set_xlabel(_t(lang, "频率 $f$ (Hz)（$a = 8.75\\,\\mathrm{cm}$）", "Frequency $f$ (Hz) ($a = 8.75\\,\\mathrm{cm}$)"))
    ax1.set_ylabel(r"$\tau_p(f,\theta)\,/\,\left(\frac{a}{c}\sin\theta\right)$")
    ax1.set_title(_t(lang, "归一化相延迟 ITD 色散曲线", "Normalized Phase-Delay ITD Dispersion"), fontsize=FS_SUB, pad=10)
    place_top_legend(ax1, ncol=3, fontsize=FS_SAFE, handlelength=2.0)
    add_panel_label(ax1, "a", x=-0.12, y=1.15)

    ax1.text(
        112.0,
        3.07,
        _t(lang, "Kuhn 低频刚球极限 = 3.0", "Kuhn rigid-sphere LF limit = 3.0"),
        color=RED,
        fontsize=FS_SAFE,
        fontweight="semibold",
        va="bottom",
        bbox=_light_bbox(RED, TINT_RED, pad=0.15),
        zorder=7,
    )
    ax1.text(
        112.0,
        1.83,
        _t(lang, "Woodworth 高频极限 $\\to 2.0$ ($\\theta\\to 0^\\circ$)", "Woodworth HF limit $\\to 2.0$ ($\\theta\\to 0^\\circ$)"),
        color=CHARCOAL,
        fontsize=FS_SAFE,
        va="bottom",
        bbox=_light_bbox(BORDER, PAPER_BG, pad=0.15),
        zorder=7,
    )
    ax1.text(
        700.0,
        2.79,
        _t(lang, "过渡带\n$\\kappa a \\approx 1$\n(624 Hz)", "Transition\n$\\kappa a \\approx 1$\n(624 Hz)"),
        color=AMBER,
        fontsize=FS_SAFE,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=_light_bbox(AMBER, TINT_AMBER, pad=0.16),
        zorder=7,
    )

    # --- Panel (b) ---
    _clean_ax(ax2)
    ax2.plot(theta_grid, itd_kuhn_lf, color=RED, ls="-", lw=2.1, label=_t(lang, "Kuhn 低频 ($3a/c\\sin\\theta$)", "Kuhn LF ($3a/c\\sin\\theta$)"))
    ax2.plot(theta_grid, itd_woodworth, color=BLUE, ls="--", lw=2.1, label=_t(lang, "Woodworth 高频", "Woodworth HF"))
    ax2.plot(theta_grid, itd_free, color=CHARCOAL, ls=":", lw=1.7, label=_t(lang, "无头模 ($2a/c\\sin\\theta$)", "Free-field ($2a/c\\sin\\theta$)"))

    ax2.scatter([60.0, 60.0], [itd60_lf, itd60_hf], color=[RED, BLUE], s=36, zorder=6)
    ax2.annotate(
        "",
        xy=(60.0, itd60_hf + 14.0),
        xytext=(60.0, itd60_lf - 14.0),
        arrowprops=dict(arrowstyle="<->", color=AMBER, lw=1.6),
        zorder=6,
    )
    ax2.text(
        35.0,
        735.0,
        _t(lang, "$60^\\circ$ 色散落差\n$663 \\to 488\\,\\mu\\mathrm{s}$", "$60^\\circ$ dispersion drop\n$663 \\to 488\\,\\mu\\mathrm{s}$"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=INK,
        bbox=_light_bbox(AMBER, TINT_AMBER, pad=0.16),
        zorder=7,
    )
    _arrow(ax2, (50.0, 690.0), (58.6, 666.0), color=AMBER, lw=1.2, ms=9.5)

    ax2.set_xlim(0.0, 90.0)
    ax2.set_ylim(0.0, 845.0)
    ax2.set_xticks([0, 15, 30, 45, 60, 75, 90])
    ax2.set_xlabel(_t(lang, "水平方位角 $\\theta$ (度)", "Azimuth $\\theta$ (deg)"))
    ax2.set_ylabel(_t(lang, "双耳时间差 ITD ($\\mu\\mathrm{s}$)", "Interaural Time Difference ($\\mu\\mathrm{s}$)"))
    ax2.set_title(_t(lang, "不同频率极限下的 ITD 方位曲线", "Absolute ITD vs Azimuth"), fontsize=FS_SUB, pad=10)
    add_panel_label(ax2, "b", x=-0.14, y=1.04)
    ax2.legend(loc="lower right", frameon=True, fontsize=FS_SAFE)

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Kuhn (1977), JASA, Figs. 4–5（纯 NumPy 刚性球精确球谐散射级数复算，$a = 8.75\\,\\mathrm{cm}, c = 343\\,\\mathrm{m/s}$）",
            "Redrawn after Kuhn (1977), JASA, Figs. 4–5 (exact rigid-sphere spherical-harmonic series, a = 8.75 cm, c = 343 m/s)",
        ),
    )
    return fig


# ===========================================================================
# fig264: Farina (2000) ESS Harmonics Separation & Talmon (2009) MTF vs CTF
# ===========================================================================
def _simulate_ess_and_ctf() -> dict[str, Any]:
    rng = np.random.default_rng(202604)

    fs = 16000
    f1, f2, T_s = 50.0, 7500.0, 4.5
    N_s = int(round(T_s * fs))
    t = np.arange(N_s, dtype=np.float64) / fs
    L_s = T_s / math.log(f2 / f1)
    phase = 2.0 * math.pi * f1 * L_s * (np.exp(t / L_s) - 1.0)
    s = np.sin(phase)
    fade = int(0.02 * fs)
    win_fade = 0.5 * (1.0 - np.cos(math.pi * np.arange(fade) / fade))
    s[:fade] *= win_fade
    s[-fade:] *= win_fade[::-1]

    n_rir = int(0.45 * fs)
    t_r = np.arange(n_rir, dtype=np.float64) / fs
    h_room = rng.standard_normal(n_rir) * np.exp(-6.9078 * t_r / 0.32) * 0.12
    h_room[0] = 1.0
    h_room[int(0.012 * fs)] += 0.42
    h_room[int(0.028 * fs)] -= 0.28
    h_room[int(0.052 * fs)] += 0.18

    s_nl = s + 0.055 * (s ** 2) + 0.024 * (s ** 3)
    n_conv = 1 << int(math.ceil(math.log2(len(s_nl) + n_rir + N_s)))
    y_rec = np.fft.irfft(np.fft.rfft(s_nl, n_conv) * np.fft.rfft(h_room, n_conv), n_conv)[: N_s + n_rir]

    f_inv = s[::-1] * np.exp(-t / L_s)
    loop_ir = np.fft.irfft(np.fft.rfft(s, n_conv) * np.fft.rfft(f_inv, n_conv), n_conv)
    f_inv /= np.max(np.abs(loop_ir))
    ir_full = np.fft.irfft(np.fft.rfft(y_rec, n_conv) * np.fft.rfft(f_inv, n_conv), n_conv)

    idx0 = N_s - 1
    i_lo = max(0, idx0 - int(1.30 * fs))
    i_hi = min(len(ir_full), idx0 + int(0.55 * fs))
    seg = np.abs(ir_full[i_lo:i_hi]) / max(np.abs(ir_full[idx0]), 1e-12)
    n_bins = 480
    step = max(1, len(seg) // n_bins)
    trim = (len(seg) // step) * step
    env = np.max(seg[:trim].reshape(-1, step), axis=1)
    env_db = 20.0 * np.log10(np.maximum(env, 1e-4))
    t_rel = (np.arange(len(env)) * step + i_lo - idx0) / float(fs)

    t60_ms_list = np.array([100, 200, 300, 400, 500, 600, 700, 800], dtype=np.float64)
    N_w = 512
    H_hop = 128
    def make_colored(n_len: int) -> np.ndarray:
        w = rng.standard_normal(n_len)
        x = np.zeros(n_len, dtype=np.float64)
        for idx in range(1, n_len):
            x[idx] = 0.82 * x[idx - 1] + w[idx]
        return x / np.std(x)

    # Separate identification & held-out evaluation signals (no in-sample overfitting)
    sig_tr = make_colored(int(4.0 * fs))
    sig_te = make_colored(int(1.6 * fs))

    w_a = np.hanning(N_w + 1)[:-1]
    cola = np.zeros(N_w, dtype=np.float64)
    for sh in range(0, N_w, H_hop):
        cola += np.roll(w_a * w_a, sh)
    w_s = w_a / np.mean(cola)

    def stft_1d(x_in: np.ndarray) -> np.ndarray:
        n_fr = 1 + (len(x_in) - N_w) // H_hop
        frames = np.lib.stride_tricks.as_strided(
            x_in,
            shape=(n_fr, N_w),
            strides=(x_in.strides[0] * H_hop, x_in.strides[0]),
        )
        return np.fft.rfft(frames * w_a[None, :], axis=1).T

    S_tr = stft_1d(sig_tr)
    S_te = stft_1d(sig_te)
    F_bins, T_te = S_te.shape
    T_tr = S_tr.shape[1]

    deltas = np.arange(-(N_w - 1), N_w)
    q_grid = np.arange(N_w)
    phi_base: dict[int, np.ndarray] = {}
    for dk in (-1, 0, 1):
        mod_wa = w_a * np.exp(-1j * 2.0 * math.pi * dk * q_grid / N_w)
        phi_base[dk] = np.correlate(mod_wa, w_s, mode="full") / float(N_w)

    nmse_mtf_db = np.zeros_like(t60_ms_list)
    nmse_ctf_3b_db = np.zeros_like(t60_ms_list)
    nmse_ctf_ls_db = np.zeros_like(t60_ms_list)
    k_eval = np.linspace(10, F_bins - 11, 24, dtype=int)

    for idx_t, t60_ms in enumerate(t60_ms_list):
        t60_s = t60_ms * 1e-3
        L_h = int(min(1.1 * t60_s, 0.9) * fs)
        tt = np.arange(L_h, dtype=np.float64) / fs
        h = rng.standard_normal(L_h) * np.exp(-6.9078 * tt / t60_s)
        h[0] += 1.5
        h /= np.linalg.norm(h)

        X_tr = stft_1d(np.convolve(sig_tr, h, mode="full")[: len(sig_tr)])
        X_te = stft_1d(np.convolve(sig_te, h, mode="full")[: len(sig_te)])

        H_mtf = np.fft.rfft(h[:N_w], n=N_w)
        X_mtf = H_mtf[k_eval, None] * S_te[k_eval, :]

        p_min = -int(math.ceil((N_w - 1) / H_hop))
        p_max = int(math.ceil((L_h + N_w - 1) / H_hop))
        p_grid = np.arange(p_min, p_max + 1)
        p_ls = np.arange(-1, int(math.ceil(L_h / H_hop)) + 2)
        t_tr0, t_tr1 = max(12, int(p_ls[-1]) + 2), T_tr - 4
        t_te0, t_te1 = max(12, p_max + 2), T_te - 4
        t_sl = slice(t_te0, t_te1)

        X_ctf_3b = np.zeros((len(k_eval), T_te), dtype=np.complex128)
        X_ctf_ls = np.zeros((len(k_eval), T_te), dtype=np.complex128)

        for ik, k in enumerate(k_eval):
            # 1) Held-out LS-CTF identification (Talmon et al. 2009)
            S_m_tr = np.column_stack([S_tr[k, t_tr0 - pv : t_tr1 - pv] for pv in p_ls])
            S_m_te = np.column_stack([S_te[k, t_te0 - pv : t_te1 - pv] for pv in p_ls])
            gram = S_m_tr.conj().T @ S_m_tr + 1e-4 * np.eye(len(p_ls))
            h_ls = np.linalg.solve(gram, S_m_tr.conj().T @ X_tr[k, t_tr0:t_tr1])
            X_ctf_ls[ik, t_sl] = S_m_te @ h_ls

            # 2) Analytical 3-band cross-band CTF (|k' - k| <= 1)
            for dk in (-1, 0, 1):
                kp = k - dk
                phi_d = phi_base[dk] * np.exp(-1j * 2.0 * math.pi * kp * deltas / N_w)
                conv_full = np.convolve(h, phi_d[::-1], mode="full")
                pos = p_grid * H_hop + (N_w - 1)
                valid = (pos >= 0) & (pos < len(conv_full))
                h_p = np.zeros(len(p_grid), dtype=np.complex128)
                h_p[valid] = conv_full[pos[valid]]
                contrib = np.zeros(T_te, dtype=np.complex128)
                s_row = S_te[kp]
                for p_val, tap in zip(p_grid, h_p):
                    if abs(tap) < 1e-12:
                        continue
                    if p_val == 0:
                        contrib += tap * s_row
                    elif p_val > 0 and p_val < T_te:
                        contrib[p_val:] += tap * s_row[:-p_val]
                    elif p_val < 0 and (-p_val) < T_te:
                        contrib[:p_val] += tap * s_row[-p_val:]
                X_ctf_3b[ik] += contrib

        ref = X_te[k_eval, t_sl]
        ref_e = float(np.sum(np.abs(ref) ** 2)) + 1e-12
        nmse_mtf_db[idx_t] = 10.0 * math.log10(float(np.sum(np.abs(ref - X_mtf[:, t_sl]) ** 2)) / ref_e + 1e-12)
        nmse_ctf_3b_db[idx_t] = 10.0 * math.log10(float(np.sum(np.abs(ref - X_ctf_3b[:, t_sl]) ** 2)) / ref_e + 1e-12)
        nmse_ctf_ls_db[idx_t] = 10.0 * math.log10(float(np.sum(np.abs(ref - X_ctf_ls[:, t_sl]) ** 2)) / ref_e + 1e-12)

    return {
        "t_rel": t_rel,
        "env_db": env_db,
        "dt_h2": -L_s * math.log(2.0),
        "dt_h3": -L_s * math.log(3.0),
        "t60_ms": t60_ms_list,
        "nmse_mtf_db": nmse_mtf_db,
        "nmse_ctf_3b_db": nmse_ctf_3b_db,
        "nmse_ctf_ls_db": nmse_ctf_ls_db,
    }


def build_fig264(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    sim = _simulate_ess_and_ctf()

    fig = plt.figure(figsize=(FIG_W, 5.0), facecolor=PAPER_BG)
    gs = GridSpec(
        1, 2, figure=fig, width_ratios=[1.10, 1.0], wspace=0.27,
        left=0.078, right=0.975, top=0.72, bottom=0.18,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "ESS 指数扫频谐波分离与长混响下 MTF/CTF 重建误差对比",
            "ESS Deconvolution Harmonic Separation & MTF vs CTF Error Across T60",
        ),
        y=0.968,
    )

    # --- Panel (a): ESS deconvolution ---
    _clean_ax(ax1)
    ax1.axvspan(-0.02, 0.42, color=TINT_GREEN, alpha=0.72, zorder=0.5)
    ax1.plot(sim["t_rel"], sim["env_db"], color=BLUE, lw=1.35, zorder=3.0)
    ax1.axvline(0.0, color=GREEN, ls="--", lw=1.3, zorder=4.0)
    ax1.axvline(sim["dt_h2"], color=RED, ls=":", lw=1.3, zorder=4.0)
    ax1.axvline(sim["dt_h3"], color=PURPLE, ls=":", lw=1.3, zorder=4.0)

    ax1.text(
        sim["dt_h3"] - 0.02,
        -2.0,
        _t(lang, "3 阶谐波\n$-L_s\\ln 3$", "3rd harm.\n$-L_s\\ln 3$"),
        ha="center",
        va="top",
        fontsize=FS_SAFE,
        color=PURPLE,
        bbox=_light_bbox(PURPLE, TINT_PURPLE, pad=0.15),
        zorder=7,
    )
    ax1.text(
        sim["dt_h2"] + 0.03,
        -2.0,
        _t(lang, "2 阶谐波\n$-L_s\\ln 2$", "2nd harm.\n$-L_s\\ln 2$"),
        ha="center",
        va="top",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.15),
        zorder=7,
    )
    ax1.text(
        0.22,
        -2.0,
        _t(lang, "线性 RIR 窗\n($t \\geq 0$)", "Linear RIR\n($t \\geq 0$)"),
        ha="center",
        va="top",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.15),
        zorder=7,
    )
    ax1.set_xlim(-1.32, 0.52)
    ax1.set_ylim(-76.0, 5.0)
    ax1.set_xlabel(_t(lang, "相对时间 $t'$ (s)（主峰归零）", "Relative Time $t'$ (s) (Main Peak at 0)"))
    ax1.set_ylabel(_t(lang, "反卷积包络幅度 (dB)", "Deconvolved Magnitude (dB)"))
    ax1.set_title(_t(lang, "ESS 线性反卷积：谐波左移剥离", "ESS Linear Deconvolution"), fontsize=FS_SUB, pad=10)
    add_panel_label(ax1, "a", x=-0.13, y=1.04)

    # --- Panel (b): MTF vs CTF NMSE across T60 ---
    _clean_ax(ax2)
    t60 = sim["t60_ms"]
    ax2.plot(
        t60,
        sim["nmse_mtf_db"],
        color=RED,
        ls="-",
        marker="o",
        markersize=5.0,
        lw=2.1,
        label=_t(lang, "MTF 窄带乘性", "MTF (mult.)"),
    )
    ax2.plot(
        t60,
        sim["nmse_ctf_3b_db"],
        color=BLUE,
        ls="--",
        marker="s",
        markersize=4.8,
        lw=2.1,
        label=_t(lang, "3 带解析 CTF", "3-band CTF"),
    )
    ax2.plot(
        t60,
        sim["nmse_ctf_ls_db"],
        color=GREEN,
        ls="-.",
        marker="^",
        markersize=5.2,
        lw=2.1,
        label=_t(lang, "辨识同带 LS-CTF", "ID Same-band CTF"),
    )
    ax2.axhline(-15.0, color=MUTED, ls=":", lw=1.0)
    ax2.annotate(
        _t(lang, "$T_{60} \\gg 32\\,\\mathrm{ms}$ 截断失效", "Truncation fails ($T_{60} \\gg 32\\,\\mathrm{ms}$)"),
        xy=(500.0, sim["nmse_mtf_db"][4] - 0.7),
        xytext=(485.0, -8.8),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.14),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3),
        zorder=7,
    )
    ax2.set_xlim(80.0, 825.0)
    ax2.set_ylim(-36.0, 4.5)
    ax2.set_xticks([100, 200, 300, 400, 500, 600, 700, 800])
    ax2.set_xlabel(_t(lang, "房间混响时间 $T_{60}$ (ms)", "Reverberation Time $T_{60}$ (ms)"))
    ax2.set_ylabel(_t(lang, "STFT 重建误差 NMSE (dB，越低越好)", "STFT Recon. NMSE (dB, lower is better)"))
    ax2.set_title(_t(lang, "MTF 崩塌 vs CTF 低误差 ($N_w=512$)", "MTF Collapse vs CTF ($N_w=512$)"), fontsize=FS_SUB, pad=10)
    place_top_legend(ax2, ncol=2, fontsize=FS_SAFE, handlelength=1.8, columnspacing=0.8)
    add_panel_label(ax2, "b", x=-0.14, y=1.22)

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Farina (2000), 108th AES Conv. 与 Talmon 等 (2009), IEEE TASLP（纯 NumPy 实算，$f_s=16\\,\\mathrm{kHz}$）",
            "Redrawn after Farina (2000), 108th AES Conv. & Talmon et al. (2009), IEEE TASLP (NumPy simulation, fs = 16 kHz)",
        ),
    )
    return fig


# ===========================================================================
# fig265: Rigid Sphere |b_n(kR)| (Rafaely 2005) & 6-Mic Super-Nested Array
# ===========================================================================
def build_fig265(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)

    kr = np.linspace(0.18, 6.8, 360)
    j, y = _spherical_jn_yn(5, kr)
    h2 = j - 1j * y
    b_open_db = {}
    b_rigid_db = {}
    for n in range(4):
        h2_p = (n / kr) * h2[n] - h2[n + 1]
        b_open = np.abs(j[n])
        b_rigid = 1.0 / ((kr * kr) * np.abs(h2_p))
        b_open_db[n] = 20.0 * np.log10(np.maximum(b_open, 1e-4))
        b_rigid_db[n] = 20.0 * np.log10(np.maximum(b_rigid, 1e-4))

    arrays = [
        ("Nested", _t(lang, "Nested ($L_u=11, w(1)=3$)", "Nested ($L_u=11, w(1)=3$)"), [1, 2, 3, 4, 8, 12], RED),
        ("Coprime", _t(lang, "Coprime ($L_u=7$, 孔 $\\ell=8$)", "Coprime ($L_u=7$, hole $\\ell=8$)"), [1, 3, 4, 5, 7, 10], AMBER),
        ("Super", _t(lang, "Super-Nested ($L_u=11, w(1)=1$)", "Super-Nested ($L_u=11, w(1)=1$)"), [1, 3, 5, 8, 11, 12], GREEN),
    ]
    lags = np.arange(1, 12)
    weights = {}
    for key, _, pos, _ in arrays:
        w_arr = np.zeros_like(lags)
        for a_p in pos:
            for b_p in pos:
                d = a_p - b_p
                if 1 <= d <= 11:
                    w_arr[d - 1] += 1
        weights[key] = w_arr

    fig = plt.figure(figsize=(FIG_W, 5.45), facecolor=PAPER_BG)
    gs = GridSpec(
        2, 2, figure=fig, width_ratios=[1.08, 1.05], height_ratios=[0.88, 1.12],
        wspace=0.28, hspace=0.68, left=0.078, right=0.975, top=0.76, bottom=0.16,
    )
    ax1 = fig.add_subplot(gs[:, 0])
    ax2 = fig.add_subplot(gs[0, 1])
    ax3 = fig.add_subplot(gs[1, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "刚性球径向模态响应 $|b_n(\\kappa R)|$ 与 6 麦超级嵌套阵抗互耦机理",
            "Rigid-Sphere Modal Gain $|b_n(\\kappa R)|$ & 6-Mic Super-Nested Coarray",
        ),
        y=0.968,
    )

    # --- Panel (a): |b_n(kR)| ---
    _clean_ax(ax1)
    ax1.axvspan(0.18, 1.90, color=TINT_PURPLE, alpha=0.50, zorder=0.5)
    cols = [BLUE, GREEN, AMBER, RED]
    for n in range(4):
        ax1.plot(kr, b_rigid_db[n], color=cols[n], ls="-", lw=2.0, label=f"$n={n}$", zorder=4)
        ax1.plot(kr, b_open_db[n], color=cols[n], ls="--", lw=1.25, alpha=0.85, zorder=3)

    ax1.annotate(
        _t(lang, "开放球 $j_0(\\pi)=0$\n深渊零点（白噪炸毁）", "Open sphere $j_0(\\pi)=0$\ndeep null (noise blows up)"),
        xy=(math.pi, -42.0),
        xytext=(4.10, -43.5),
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.15),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3),
        zorder=7,
    )
    ax1.text(
        1.04,
        -25.0,
        _t(lang, "低频滚降\n$(\\kappa R)^n$", "LF roll-off\n$(\\kappa R)^n$"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=PURPLE,
        fontweight="semibold",
        bbox=_light_bbox(PURPLE, TINT_PURPLE, pad=0.14),
        zorder=7,
    )
    ax1.text(
        4.65,
        4.5,
        _t(lang, "实线：刚性球（无零点）\n虚线：开放球 $|j_n|$", "Solid: rigid (no nulls)\nDashed: open $|j_n|$"),
        ha="center",
        va="top",
        fontsize=FS_SAFE,
        color=INK,
        bbox=_light_bbox(BORDER, PAPER_BG, pad=0.15),
        zorder=7,
    )
    ax1.set_xlim(0.18, 6.8)
    ax1.set_ylim(-50.0, 8.0)
    ax1.set_xlabel(r"$\kappa R = 2\pi f R / c$")
    ax1.set_ylabel(r"$20\log_{10}(|b_n(\kappa R)| / 4\pi)$ (dB)")
    ax1.set_title(_t(lang, "开放球 vs 刚性球径向模态幅值", "Open vs Rigid Sphere Modal Amplitude"), fontsize=FS_SUB, pad=10)
    place_top_legend(ax1, ncol=4, fontsize=FS_SAFE, handlelength=1.4, columnspacing=0.8)
    add_panel_label(ax1, "a", x=-0.13, y=1.13)

    # --- Panel (b-top): 6-mic physical sensor positions ---
    _clean_ax(ax2, grid=False)
    ax2.spines["left"].set_visible(False)
    ax2.set_yticks([])
    y_rows = [2.2, 1.2, 0.2]
    for y_r, (key, lbl, pos, col) in zip(y_rows, arrays):
        ax2.plot([1, 12], [y_r, y_r], color=GRID, lw=1.0, zorder=1)
        for i_p in range(len(pos) - 1):
            if pos[i_p + 1] - pos[i_p] == 1:
                ax2.plot([pos[i_p], pos[i_p + 1]], [y_r, y_r], color=RED, lw=3.8, alpha=0.65, zorder=2.5)
        ax2.scatter(pos, [y_r] * len(pos), color=col, s=54, edgecolor=INK, linewidth=0.7, zorder=4)
        ax2.text(1.0, y_r + 0.30, lbl, fontsize=FS_SAFE, color=INK, ha="left", va="bottom", fontweight="semibold")
    ax2.set_xlim(0.4, 12.6)
    ax2.set_ylim(-0.2, 3.15)
    ax2.set_xticks(range(1, 13))
    ax2.set_xlabel(_t(lang, "物理阵元坐标（单位 $d_0=\\lambda/2$，红条为紧邻对）", "Physical Positions (unit $d_0=\\lambda/2$; red = adjacent)"), fontsize=FS_SAFE)
    ax2.set_title(_t(lang, "6 麦稀疏阵物理布局对比", "6-Mic Sparse Array Layouts"), fontsize=FS_SUB, pad=8)
    add_panel_label(ax2, "b", x=-0.06, y=1.08)

    # --- Panel (b-bottom): difference coarray weight w(l) ---
    _clean_ax(ax3)
    bw = 0.26
    ax3.bar(lags - bw, weights["Nested"], width=bw, color=RED, alpha=0.88, label="Nested", zorder=3)
    ax3.bar(lags, weights["Coprime"], width=bw, color=AMBER, alpha=0.88, label="Coprime", zorder=3)
    ax3.bar(lags + bw, weights["Super"], width=bw, color=GREEN, alpha=0.90, label="Super-Nested", zorder=3)
    ax3.annotate(
        _t(lang, "$w(1): 3\\to 1$\n互耦骤降", "$w(1): 3\\to 1$\nless coupling"),
        xy=(1.26, 1.08),
        xytext=(3.9, 2.85),
        ha="center",
        fontsize=FS_SAFE,
        color=GREEN,
        fontweight="semibold",
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.14),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.3),
        zorder=7,
    )
    ax3.annotate(
        _t(lang, "Coprime 孔洞", "Coprime hole"),
        xy=(8.0, 0.08),
        xytext=(8.6, 2.55),
        ha="center",
        fontsize=FS_SAFE,
        color=AMBER,
        bbox=_light_bbox(AMBER, TINT_AMBER, pad=0.14),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.3),
        zorder=7,
    )
    ax3.set_xlim(0.3, 11.7)
    ax3.set_ylim(0.0, 4.15)
    ax3.set_xticks(lags)
    ax3.set_yticks([0, 1, 2, 3])
    ax3.set_xlabel(_t(lang, "差分共阵正向滞后 $\\ell$", "Positive Coarray Lag $\\ell$"))
    ax3.set_ylabel(r"$w(\ell)$")
    ax3.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.20),
        ncol=3,
        frameon=True,
        fontsize=FS_SAFE,
        handlelength=1.1,
        columnspacing=0.7,
    )

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Rafaely (2005), IEEE TSAP; Pal & Vaidyanathan (2010) 与 Liu & Vaidyanathan (2016), IEEE TSP",
            "Redrawn after Rafaely (2005), IEEE TSAP; Pal & Vaidyanathan (2010) & Liu & Vaidyanathan (2016), IEEE TSP",
        ),
    )
    return fig


# ===========================================================================
# fig266: SALSA-Lite + SELDnet -> Multi-ACCDOA 3-Track + ADPIT Architecture
# ===========================================================================
def build_fig266(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.35), facecolor=PAPER_BG)
    ax = fig.add_axes([0.015, 0.062, 0.97, 0.86])
    _setup_canvas_ax(ax, (0, 100), (0, 100))

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "SALSA-Lite 对齐特征与 SELDnet $\\to$ Multi-ACCDOA + ADPIT 架构演进",
            "SALSA-Lite Aligned Features & SELDnet $\\to$ Multi-ACCDOA + ADPIT",
        ),
        y=0.968,
    )

    # --- Top Band: SALSA-Lite feature pipeline ---
    _group_box(
        ax,
        1.0,
        62.5,
        98.0,
        35.5,
        _t(
            lang,
            "(a) SALSA-Lite 物理时频对齐特征（Nguyen 等, 2022）：同像素融合谱语义与路程差",
            "(a) SALSA-Lite Time-Frequency Aligned Feature (Nguyen et al., 2022)",
        ),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="--",
    )
    _box(
        ax,
        2.6,
        71.0,
        15.2,
        17.5,
        _t(lang, "4 麦 STFT\n$X_1 \\dots X_4$\n24 kHz", "4-Mic STFT\n$X_1 \\dots X_4$\n24 kHz"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fw="semibold",
    )
    _box(
        ax,
        22.2,
        80.5,
        24.2,
        10.5,
        _t(lang, "4 通道对数线性谱\n$[B, 4, T, F]$", "4-ch Log-Linear Spec\n$[B, 4, T, F]$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        22.2,
        64.8,
        24.2,
        13.5,
        _t(lang, "3 路 NIPD 空间相位差\n$-\\frac{c}{2\\pi f}\\arg(X_1^* X_{2:4})$", "3-ch NIPD Spatial Cue\n$-\\frac{c}{2\\pi f}\\arg(X_1^* X_{2:4})$"),
        fc=TINT_GREEN,
        ec=GREEN,
    )
    _box(
        ax,
        50.6,
        64.8,
        20.8,
        13.5,
        _t(lang, "混叠硬截断掩码\n$f > c/(2d_{\\max}) \\Rightarrow 0$", "Aliasing Zero Mask\n$f > c/(2d_{\\max}) \\Rightarrow 0$"),
        fc=TINT_AMBER,
        ec=AMBER,
    )
    _box(
        ax,
        75.6,
        69.8,
        21.8,
        18.5,
        _t(
            lang,
            "SALSA-Lite 拼接\n$[B, 7, T, F]$\n(零跨帧分解 · 提速 30×)",
            "SALSA-Lite Concat\n$[B, 7, T, F]$\n(Frame-wise · 30× faster)",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        lw=1.6,
        fw="semibold",
    )
    _arrow(ax, (17.8, 82.0), (22.2, 85.5), color=BLUE)
    _arrow(ax, (17.8, 75.0), (22.2, 71.5), color=GREEN)
    _arrow(ax, (46.4, 71.5), (50.6, 71.5), color=AMBER)
    _arrow(ax, (46.4, 85.5), (75.6, 82.5), color=BLUE)
    _arrow(ax, (71.4, 71.5), (75.6, 74.8), color=GREEN)

    # --- Bottom Band: SELDnet vs Multi-ACCDOA + ADPIT ---
    _group_box(
        ax,
        1.0,
        2.0,
        98.0,
        56.5,
        _t(
            lang,
            "(b) 后端演进：SELDnet 双头 (2019) $\\to$ Multi-ACCDOA 3 轨 + ADPIT (2022)",
            "(b) Backend: SELDnet Dual-Head (2019) $\\to$ Multi-ACCDOA 3-Track + ADPIT (2022)",
        ),
        fc=AXES_BG,
        ec=CHARCOAL,
        title_color=INK,
        ls="--",
        title_x_pad=3.2,
    )
    _box(
        ax,
        4.2,
        21.5,
        15.6,
        19.5,
        _t(lang, "3× Conv2D(3×3)\n+ BN + ReLU\n仅压频轴\n$[B, 64, T, F']$", "3× Conv2D(3×3)\n+ BN + ReLU\nFreq-Pool Only\n$[B, 64, T, F']$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        22.6,
        21.5,
        17.6,
        19.5,
        _t(lang, "2× BiGRU /\nConformer 编码\n$[B, T, 128]$", "2× BiGRU /\nConformer Enc.\n$[B, T, 128]$"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    # Route dashed bus cleanly along left margin (x=2.2) below the (b) header
    ax.plot([86.5, 86.5, 2.2, 2.2], [69.8, 60.4, 60.4, 31.2], color=BLUE, ls="--", lw=1.25, zorder=5)
    _arrow(ax, (2.2, 31.2), (4.2, 31.2), color=BLUE, ls="--", lw=1.25, ms=9.5)
    _arrow(ax, (19.8, 31.2), (22.6, 31.2), color=CHARCOAL)

    # Upper branch: SELDnet legacy dual heads
    _group_box(
        ax,
        43.4,
        35.0,
        54.0,
        16.8,
        _t(lang, "经典 SELDnet 双头（权重 $\\beta$ 敏感 · 同类重叠坍缩）", "Legacy SELDnet ($\\beta$ Tuning · Same-Class Collapse)"),
        fc=TINT_RED,
        ec=RED,
        title_color=RED,
        ls="-",
        title_y_pad=1.0,
    )
    _box(
        ax,
        45.0,
        37.0,
        23.0,
        9.0,
        "SED: FC+Sigmoid $[B,T,C]$",
        fc=AXES_BG,
        ec=RED,
        lw=1.0,
    )
    _box(
        ax,
        70.6,
        37.0,
        25.0,
        9.0,
        "DOA: FC+Tanh $[B,T,3C]$",
        fc=AXES_BG,
        ec=RED,
        lw=1.0,
    )

    # Lower branch: Multi-ACCDOA 3-Track + ADPIT
    _group_box(
        ax,
        43.4,
        4.0,
        54.0,
        28.2,
        _t(lang, "现代 Multi-ACCDOA ($N=3$ 轨) + ADPIT 排列不变训练", "Modern Multi-ACCDOA ($N=3$ Tracks) + ADPIT"),
        fc=TINT_GREEN,
        ec=GREEN,
        title_color=GREEN,
        ls="-",
        title_y_pad=1.0,
    )
    _box(
        ax,
        45.0,
        6.5,
        23.2,
        18.8,
        _t(
            lang,
            "耦合向量头\n$[B, T, N=3, C, 3]$\n$\\mathbf{P}_{c,n}=a\\,\\mathbf{R}$\n活跃 $\\|\\mathbf{P}\\|_2 > 0.5$",
            "Coupled Vector Head\n$[B, T, N=3, C, 3]$\n$\\mathbf{P}_{c,n}=a\\,\\mathbf{R}$\nActive $\\|\\mathbf{P}\\|_2 > 0.5$",
        ),
        fc=AXES_BG,
        ec=GREEN,
        lw=1.2,
        fw="semibold",
    )
    _box(
        ax,
        71.4,
        6.5,
        24.2,
        18.8,
        _t(
            lang,
            "ADPIT 辅助复制\n单源复制填满空轨\n$\\min_{\\pi}\\Sigma_n\\|\\hat{\\mathbf{y}}_n-\\mathbf{y}_{\\pi(n)}\\|_2^2$\n消除空轨虚警",
            "ADPIT Aux Duplication\nFill empty tracks w/ target\n$\\min_{\\pi}\\Sigma_n\\|\\hat{\\mathbf{y}}_n-\\mathbf{y}_{\\pi(n)}\\|_2^2$\nNo empty-track false alarm",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        lw=1.2,
    )
    _arrow(ax, (40.2, 35.5), (43.4, 42.8), color=RED)
    _arrow(ax, (40.2, 26.5), (43.4, 18.0), color=GREEN, lw=1.7)
    _arrow(ax, (68.2, 16.0), (71.4, 16.0), color=AMBER, lw=1.5)

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Adavanne 等 (2019), IEEE JSTSP; Nguyen 等 (2022), ICASSP; Shimada 等 (2022), ICASSP",
            "Redrawn after Adavanne et al. (2019), IEEE JSTSP; Nguyen et al. (2022), ICASSP; Shimada et al. (2022), ICASSP",
        ),
    )
    return fig


# ===========================================================================
# fig267: CST-former Tri-Axis Decoupled Attention Architecture (Shul 2024)
# ===========================================================================
def build_fig267(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.25), facecolor=PAPER_BG)
    ax = fig.add_axes([0.015, 0.062, 0.97, 0.86])
    _setup_canvas_ax(ax, (0, 100), (0, 100))

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "CST-former 通道-频谱-时间三轴解耦自注意力架构与张量流",
            "CST-former Channel-Spectro-Temporal Tri-Axis Attention Architecture",
        ),
        y=0.968,
    )

    # --- Top row: End-to-end macro pipeline ---
    _group_box(
        ax,
        1.0,
        70.5,
        98.0,
        27.5,
        _t(lang, "(a) 整网张量流（24 kHz 5 s 切片 $\\to$ 10 Hz Multi-ACCDOA 3 轨）", "(a) End-to-End Tensor Flow (5 s @ 24 kHz $\\to$ 10 Hz Multi-ACCDOA)"),
        fc=AXES_BG,
        ec=BORDER,
        title_color=INK,
        ls="--",
    )
    _box(
        ax,
        2.4,
        73.8,
        18.2,
        15.8,
        _t(lang, "Log-Mel + FOA IV\n或 SALSA-Lite\n$[B, C_{\\mathrm{in}}, 250, 64]$", "Log-Mel + FOA IV\nor SALSA-Lite\n$[B, C_{\\mathrm{in}}, 250, 64]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _box(
        ax,
        23.8,
        73.8,
        18.4,
        15.8,
        _t(lang, "3× 2D CNN 前端\n频时下采样 (64ch)\n$[B, 64, T'=50, F'=8]$", "3× 2D CNN Stem\nDownsample (64ch)\n$[B, 64, T'=50, F'=8]$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        45.4,
        73.8,
        25.8,
        15.8,
        _t(lang, "2× CST 三轴编码器块\nLPU / CA+ULE / SA / TA / IRFFN\n$[B, 64, 50, 8]$", "2× CST Encoder Blocks\nLPU / CA+ULE / SA / TA / IRFFN\n$[B, 64, 50, 8]$"),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.7,
        fw="semibold",
    )
    _box(
        ax,
        74.4,
        73.8,
        23.2,
        15.8,
        _t(lang, "线性头 + ADPIT 监督\nMulti-ACCDOA 输出\n$[B, 50, N=3, C=13, 3]$", "Linear + ADPIT Loss\nMulti-ACCDOA Output\n$[B, 50, N=3, C=13, 3]$"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _arrow(ax, (20.6, 81.7), (23.8, 81.7))
    _arrow(ax, (42.2, 81.7), (45.4, 81.7))
    _arrow(ax, (71.2, 81.7), (74.4, 81.7))

    ax.plot([45.4, 1.8], [73.8, 65.5], color=GREEN, ls=":", lw=1.2)
    ax.plot([71.2, 98.2], [73.8, 65.5], color=GREEN, ls=":", lw=1.2)

    # --- Bottom zoomed panel: Single CST Block internals ---
    _group_box(
        ax,
        1.0,
        2.5,
        98.0,
        63.0,
        _t(lang, "(b) 单个 CST 块内部逐层张量变换：解耦通道、频率与时间三轴注意力（均含残差与 LayerNorm）", "(b) Inside One CST Block: Decoupled Channel, Spectral & Temporal Attention (Residual + LN)"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        ls="-",
        lw=1.4,
    )

    stages = [
        (
            2.6,
            15.6,
            TINT_NEUTRAL,
            CHARCOAL,
            _t(lang, "1. LPU\n3×3 深度卷积\n局部时频偏置\n$[B, 64, 50, 8]$", "1. LPU\n3×3 DW-Conv\nLocal TF Bias\n$[B, 64, 50, 8]$"),
        ),
        (
            20.9,
            18.8,
            TINT_BLUE,
            BLUE,
            _t(lang, "2. CA + ULE\n滑动窗展开局部邻域\n跨通道注意力 (C 轴)\n保留麦间声强/相位", "2. CA + ULE\nUnfolded Local Emb.\nChannel Attn (C-axis)\nKeeps Inter-Mic Cues"),
        ),
        (
            42.4,
            17.6,
            TINT_GREEN,
            GREEN,
            _t(lang, "3. SA 频谱注意\n沿 $F'=8$ 8 头 MHSA\n$[B\\cdot 50, 8, 64]$\n对齐谐波与空谱", "3. Spectral Attn\n8-Head MHSA ($F'=8$)\n$[B\\cdot 50, 8, 64]$\nHarmonic Alignment"),
        ),
        (
            62.7,
            17.6,
            TINT_AMBER,
            AMBER,
            _t(lang, "4. TA 时间注意\n沿 $T'=50$ 8 头 MHSA\n$[B\\cdot 8, 50, 64]$\n起止与轨迹建模", "4. Temporal Attn\n8-Head MHSA ($T'=50$)\n$[B\\cdot 8, 50, 64]$\nOnset & Trajectory"),
        ),
        (
            83.0,
            14.4,
            TINT_PURPLE,
            PURPLE,
            _t(lang, "5. IRFFN\n4× 倒残差\n+ 深度卷积\n$[B, 64, 50, 8]$", "5. IRFFN\n4× Inverted Res\n+ DW-Conv\n$[B, 64, 50, 8]$"),
        ),
    ]
    y_b, h_b = 25.5, 31.0
    for idx_s, (sx, sw, sfc, sec, stxt) in enumerate(stages):
        _box(ax, sx, y_b, sw, h_b, stxt, fc=sfc, ec=sec, lw=1.35, fw="semibold" if idx_s in (1, 2, 3) else "normal")
        if idx_s < len(stages) - 1:
            nx = stages[idx_s + 1][0]
            _arrow(ax, (sx + sw, y_b + h_b * 0.5), (nx, y_b + h_b * 0.5), color=CHARCOAL, lw=1.45)

    _box(
        ax,
        2.6,
        5.5,
        46.4,
        15.8,
        _t(
            lang,
            "为何优于 Conformer：展平通道与频率会抹掉跨麦相位；\nULE+CA 保留局部 $(t,f)$ 邻域并直接做跨通道交互",
            "Advantage over Conformer: flattening C & F loses phase;\nULE+CA keeps local $(t,f)$ context for channel attention",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        lw=1.0,
    )
    _box(
        ax,
        51.0,
        5.5,
        46.4,
        15.8,
        _t(
            lang,
            "流式瓶颈：CA/SA 低延迟，瓶颈在 TA 的 5 s 双向注意；\n流式改造须将 TA 换为因果滑窗 KV-Cache 注意力",
            "Streaming limit: CA/SA are local, but TA spans 5 s;\nstreaming requires causal sliding KV-Cache in TA",
        ),
        fc=TINT_RED,
        ec=RED,
        lw=1.0,
    )

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Shul & Choi (2024), ICASSP, arXiv:2312.12821, Figs. 1–2",
            "Redrawn after Shul & Choi (2024), ICASSP, arXiv:2312.12821, Figs. 1–2",
        ),
    )
    return fig


# ===========================================================================
# fig268: FN-SSL -> IPDnet -> IPDnet2 Streaming Architecture & Compute Drop
# ===========================================================================
def build_fig268(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.25), facecolor=PAPER_BG)
    gs = GridSpec(
        1, 2, figure=fig, width_ratios=[1.58, 1.0], wspace=0.18,
        left=0.015, right=0.975, top=0.82, bottom=0.18,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "FN-SSL $\\to$ IPDnet $\\to$ IPDnet2：因果 DP-IPD 跨阵列定位与 98% 算力压缩",
            "FN-SSL $\\to$ IPDnet $\\to$ IPDnet2: Causal DP-IPD & >98% Compute Drop",
        ),
        y=0.968,
    )

    # --- Left panel: IPDnet2 causal streaming architecture ---
    _setup_canvas_ax(ax1, (0, 100), (0, 100))
    _group_box(
        ax1,
        0.8,
        1.5,
        98.4,
        96.0,
        _t(lang, "(a) IPDnet2 严格因果流式架构（16 ms 移 · 零前瞻）", "(a) IPDnet2 Strictly Causal Streaming (16 ms Hop)"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="--",
    )
    _box(
        ax1,
        3.0,
        70.5,
        43.0,
        18.5,
        _t(lang, "任意 $M$ 麦 STFT\n$[B, 2M, 257, T]$\n32 ms 窗 / 16 ms 移", "Arbitrary $M$-Mic STFT\n$[B, 2M, 257, T]$\n32 ms win / 16 ms hop"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _box(
        ax1,
        54.0,
        70.5,
        43.0,
        18.5,
        _t(lang, "频时池化降采样\n$(F, T) \\to (F', T')$\n压降窄带算力", "Freq-Time Pooling\n$(F, T) \\to (F', T')$\nCuts narrow-band FLOPs"),
        fc=TINT_AMBER,
        ec=AMBER,
        fw="semibold",
    )
    _arrow(ax1, (46.0, 79.8), (54.0, 79.8))

    _box(
        ax1,
        3.0,
        41.0,
        94.0,
        22.5,
        _t(
            lang,
            "8 层因果 oSpatialNet（Tiny $H=48$ / Small $H=96$ / Large $H=256$）\nCross-Band (零前瞻) $\\leftrightarrow$ 因果 Narrow-Band\n$\\to$ 逆频率恢复还原全频分辨率 $F$",
            "8× Causal oSpatialNet (T $H=48$ / S $H=96$ / L $H=256$)\nCross-Band (0-look) $\\leftrightarrow$ Causal Narrow-Band\n$\\to$ Inverse Freq. Recovery back to full $F$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        lw=1.5,
        fw="semibold",
    )
    _arrow(ax1, (75.5, 70.5), (75.5, 63.5), color=AMBER)

    _box(
        ax1,
        3.0,
        8.0,
        44.0,
        25.5,
        _t(
            lang,
            "多轨干净 DP-IPD\n$[B, K, 2P, F, T]$\n($\\cos\\Delta\\phi, \\sin\\Delta\\phi$)\nPIT 排列不变训练",
            "Multi-Track DP-IPD\n$[B, K, 2P, F, T]$\n($\\cos\\Delta\\phi, \\sin\\Delta\\phi$)\nPIT trained (0=silent)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
    )
    _box(
        ax1,
        53.0,
        8.0,
        44.0,
        25.5,
        _t(
            lang,
            "几何导向字典内积\n(神经净化版 SRP)\n$\\to$ 任意阵列零样本\n高精度 DOA 寻峰",
            "Steering Inner Product\n(Denoised SRP Peak)\n$\\to$ Zero-Shot DOA on\nArbitrary Array Geometry",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        lw=1.5,
        fw="semibold",
    )
    _arrow(ax1, (25.0, 41.0), (25.0, 33.5), color=GREEN)
    _arrow(ax1, (47.0, 20.8), (53.0, 20.8), color=PURPLE, lw=1.7)

    # --- Right panel: Compute evolution bar chart (log scale) ---
    _clean_ax(ax2)
    models = [
        "IPDnet\n(LSTM)",
        "IPDnet2\nLarge",
        "IPDnet2\nSmall",
        "IPDnet2\nTiny",
    ]
    gflops = [54.4, 5.8, 1.05, 0.35]
    bar_cols = [RED, AMBER, GREEN, BLUE]
    x_pos = np.arange(len(models))
    bars = ax2.bar(x_pos, gflops, width=0.54, color=bar_cols, edgecolor=INK, linewidth=0.9, zorder=3)
    ax2.set_yscale("log")
    ax2.set_ylim(0.15, 260.0)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(models, fontsize=FS_SAFE)
    ax2.set_ylabel(_t(lang, "流式计算量 (GFLOPs/s，对数)", "Compute (GFLOPs/s, log)"))
    ax2.set_title(_t(lang, "算力压缩 > 98%", "> 98% Compute Saved"), fontsize=FS_SUB, pad=10)
    add_panel_label(ax2, "b", x=-0.18, y=1.04)

    val_labels = ["54.4", "~5.8", "<1.1", "~0.35"]
    for bar, vtxt in zip(bars, val_labels):
        ax2.text(
            bar.get_x() + bar.get_width() * 0.5,
            bar.get_height() * 1.18,
            vtxt,
            ha="center",
            va="bottom",
            fontsize=FS_SAFE,
            fontweight="semibold",
            color=INK,
        )

    ax2.annotate(
        _t(lang, "精度持平原 IPDnet\n算力降至 < 2%", "Matches IPDnet\nat < 2% FLOPs"),
        xy=(2.0, 2.0),
        xytext=(2.15, 58.0),
        ha="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.16),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.45),
        zorder=7,
    )

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Wang, Yang & Li (2024/2025), IEEE/ACM TASLP (arXiv:2405.07021) 与 arXiv:2509.21900（S/T/L 含池化缩放口径）",
            "Redrawn after Wang, Yang & Li (2024/2025), IEEE/ACM TASLP & arXiv:2509.21900 (pooling compute scale)",
        ),
    )
    return fig


# ===========================================================================
# fig269: FaSNet-TAC Time-Domain Low-Latency Architecture (Luo 2020)
# ===========================================================================
def build_fig269(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.35), facecolor=PAPER_BG)
    ax = fig.add_axes([0.015, 0.062, 0.97, 0.86])
    _setup_canvas_ax(ax, (0, 100), (0, 100))

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "FaSNet-TAC：4 ms 时域 NCC 滤波求和与置换等变 TAC 三步模块",
            "FaSNet-TAC: 4 ms Time-Domain Filter-and-Sum & Permutation-Equivariant TAC",
        ),
        y=0.968,
    )

    # --- Top Band: End-to-End FaSNet-TAC Flow ---
    _group_box(
        ax,
        1.0,
        56.5,
        98.0,
        41.5,
        _t(lang, "(a) 两阶段时域滤波求和主链路（任意 $M$ 麦，总算法延迟可压至 2–8 ms）", "(a) Time-Domain Filter-and-Sum Pipeline (Arbitrary $M$ Mics, 2–8 ms Latency)"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="--",
    )
    top_blocks = [
        (2.4, 15.2, TINT_NEUTRAL, CHARCOAL, _t(lang, "任意 $M$ 麦波形\n$[B, M, L]$\n4 ms 分帧\n$[B, M, T, W]$", "Arbitrary $M$ Wave\n$[B, M, L]$\n4 ms Framing\n$[B, M, T, W]$")),
        (20.4, 15.8, TINT_AMBER, AMBER, _t(lang, "通道间 NCC\n归一化互相关\n+ 共享 1D Conv\n$[B, M, N, T]$", "Cross-Mic NCC\nNorm. Corr.\n+ Shared Conv1d\n$[B, M, N, T]$")),
        (39.0, 19.5, TINT_GREEN, GREEN, _t(lang, "$B$ 层循环主干\n共享通道 DPRNN\n+ TAC 跨麦交互\n$[B, M, N, T]$", "$B\\times$ Backbone\nShared DPRNN\n+ TAC Module\n$[B, M, N, T]$")),
        (61.3, 16.5, TINT_PURPLE, PURPLE, _t(lang, "FIR 滤波器头\n预测时域核 $h_{s,m,t}$\n$[B, S, M, T, L_f]$", "FIR Filter Head\nTime Kernel $h_{s,m,t}$\n$[B, S, M, T, L_f]$")),
        (80.6, 17.0, TINT_BLUE, BLUE, _t(lang, "Filter-and-Sum\n$\\Sigma_m (x_m * h_{s,m})$\n+ OLA 输出\n$[B, S, L]$", "Filter-and-Sum\n$\\Sigma_m (x_m * h_{s,m})$\n+ OLA Output\n$[B, S, L]$")),
    ]
    for i_b, (bx, bw, bfc, bec, btxt) in enumerate(top_blocks):
        _box(ax, bx, 63.5, bw, 25.0, btxt, fc=bfc, ec=bec, lw=1.45 if i_b == 2 else 1.25, fw="semibold" if i_b in (2, 4) else "normal")
        if i_b < len(top_blocks) - 1:
            nx = top_blocks[i_b + 1][0]
            _arrow(ax, (bx + bw, 76.0), (nx, 76.0), color=CHARCOAL)

    ax.plot([10.0, 10.0], [63.5, 59.0], color=BLUE, ls=":", lw=1.35)
    ax.plot([10.0, 89.1], [59.0, 59.0], color=BLUE, ls=":", lw=1.35)
    _arrow(ax, (89.1, 59.0), (89.1, 63.5), color=BLUE, ls=":", lw=1.35, ms=10.0)
    ax.text(
        49.5,
        59.6,
        _t(lang, "原始分帧波形直通时域线性卷积（保留相位保真）", "Raw framed waveform bypassed to linear FIR convolution"),
        ha="center",
        va="bottom",
        fontsize=FS_SAFE,
        color=BLUE,
        bbox=_light_bbox(BORDER, AXES_BG, pad=0.10),
    )

    ax.plot([39.0, 2.0], [56.5, 52.0], color=GREEN, ls=":", lw=1.25)
    ax.plot([58.5, 98.0], [56.5, 52.0], color=GREEN, ls=":", lw=1.25)

    # --- Bottom Band: TAC 3-Step Permutation-Equivariant Zoom ---
    _group_box(
        ax,
        1.0,
        2.0,
        98.0,
        50.0,
        _t(lang, "(b) TAC 模块三步代数结构：从结构上保证对麦数 $M$ 与麦序置换双不变", "(b) TAC 3-Step Operator: Exact Mic-Number & Permutation Equivariance"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        ls="-",
        lw=1.4,
    )

    mic_ys = [31.5, 19.8, 8.2]
    mic_lbls = ["$m=1$", "$m=2$", "$m=M$"]
    for y_m, ml in zip(mic_ys, mic_lbls):
        _box(ax, 3.0, y_m, 10.0, 8.2, ml, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.1, fw="semibold")
        _box(ax, 17.0, y_m, 17.8, 8.2, _t(lang, "共享 FC+PReLU", "Shared FC+PReLU"), fc=TINT_BLUE, ec=BLUE, lw=1.1)
        _arrow(ax, (13.0, y_m + 4.1), (17.0, y_m + 4.1), color=CHARCOAL, ms=9.5)

    ax.text(
        25.9,
        42.8,
        "(1) Transform $[B, M, N', T]$",
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=BLUE,
    )

    _box(
        ax,
        40.6,
        15.0,
        20.2,
        21.2,
        _t(
            lang,
            "(2) Cross-Mic Mean\n跨麦对称均值\n$\\bar{\\mathbf{f}}=\\frac{1}{M}\\Sigma_m\\mathbf{f}_m$\n$[B, 1, N', T]$",
            "(2) Cross-Mic Mean\nSymmetric Pool\n$\\bar{\\mathbf{f}}=\\frac{1}{M}\\Sigma_m\\mathbf{f}_m$\n$[B, 1, N', T]$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.6,
        fw="semibold",
    )
    for y_m in mic_ys:
        _arrow(ax, (34.8, y_m + 4.1), (40.6, 25.6), color=GREEN, lw=1.25, ms=9.5)

    _box(
        ax,
        66.2,
        15.0,
        30.6,
        21.2,
        _t(
            lang,
            "(3) Concat + 共享融合\n广播拼接 $[\\mathbf{f}_m; \\bar{\\mathbf{f}}]$\n$[B, M, 2N', T]$\n$\\to$ FC+LN + 残差 $\\to$ $[B,M,N,T]$",
            "(3) Concat + Shared Fuse\nBroadcast $[\\mathbf{f}_m; \\bar{\\mathbf{f}}]$\n$[B, M, 2N', T]$\n$\\to$ FC+LN + Res $\\to$ $[B,M,N,T]$",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        lw=1.5,
        fw="semibold",
    )
    _arrow(ax, (60.8, 25.6), (66.2, 25.6), color=AMBER, lw=1.6)
    _arrow(ax, (34.8, 37.8), (66.2, 33.8), color=BLUE, ls="--", lw=1.25, rad=-0.16, ms=10.0)

    ax.text(
        68.5,
        6.5,
        _t(
            lang,
            "失效边界：等权均值在远距坏麦 SNR 极低时会拉低全局表征",
            "Failure boundary: uniform mean degrades with one very low-SNR mic",
        ),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.14),
    )

    _add_footnote(
        fig,
        _t(
            lang,
            "依据 Luo 等 (2020), ICASSP, arXiv:1910.14104, Fig. 1 独立重绘（参数 0.7–2.6M，1–5 GMACs/s）",
            "Redrawn independently after Luo et al. (2020), ICASSP, arXiv:1910.14104, Fig. 1 (0.7–2.6M params)",
        ),
    )
    return fig


# ===========================================================================
# fig270: FT-JNF/McNet & EaBNet + TaylorBeamformer Dual-Column Architecture
# ===========================================================================
def build_fig270(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.75), facecolor=PAPER_BG)
    ax = fig.add_axes([0.015, 0.058, 0.97, 0.865])
    _setup_canvas_ax(ax, (0, 100), (0, 100))

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全神经空谱滤波两路线：FT-JNF/McNet 联滤 vs EaBNet 与 TaylorBeamformer",
            "All-Neural Spatial Filtering: FT-JNF/McNet vs EaBNet & TaylorBeamformer",
        ),
        y=0.968,
    )

    # ================= LEFT COLUMN: FT-JNF & McNet =================
    _group_box(
        ax,
        1.0,
        2.0,
        46.8,
        96.0,
        _t(lang, "(a) FT-JNF 极简双层 LSTM $\\to$ McNet 四线索级联", "(a) FT-JNF 2-Layer LSTM $\\to$ McNet 4-Cue Cascade"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="--",
    )
    _box(
        ax,
        3.6,
        79.5,
        41.6,
        11.2,
        _t(lang, "多麦 STFT 实虚部 $X$: $[B, T, 257, 2M]$\nReshape $\\to$ $[B\\cdot T, F, 2M]$", "Multi-Mic STFT $X$: $[B, T, 257, 2M]$\nReshape $\\to$ $[B\\cdot T, F, 2M]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _box(
        ax,
        3.6,
        62.5,
        41.6,
        13.2,
        _t(lang, "Layer 1: F-LSTM（BiLSTM 256 跨频）\n逐帧独立 · 天然零时间前瞻\nPermute $\\to$ $[B\\cdot F, T, 512]$", "Layer 1: F-LSTM (BiLSTM 256 along F)\nFrame-local · Zero temporal lookahead\nPermute $\\to$ $[B\\cdot F, T, 512]$"),
        fc=TINT_BLUE,
        ec=BLUE,
        lw=1.45,
        fw="semibold",
    )
    _box(
        ax,
        3.6,
        45.5,
        41.6,
        13.2,
        _t(lang, "Layer 2: T-LSTM（沿时间 $T$ 扫描）\n单向 Uni-LSTM 128 即严格因果（32 ms）\n状态缓存仅 257 KiB", "Layer 2: T-LSTM (along time $T$)\nUni-LSTM 128 = strict causal (32 ms)\nState cache only 257 KiB"),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.45,
        fw="semibold",
    )
    _box(
        ax,
        3.6,
        28.8,
        41.6,
        12.8,
        _t(lang, "Linear + Tanh $\\to$ 参考麦复掩码 cIRM\n$[B, F, T, 2]$ · 复乘参考谱 $\\to$ iSTFT\n（1.2M 参数 · CHiME-3 SDR 16.9 dB）", "Linear + Tanh $\\to$ Ref-Mic cIRM\n$[B, F, T, 2]$ · Multiply & iSTFT\n(1.2M params · CHiME-3 SDR 16.9 dB)"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _arrow(ax, (24.4, 79.5), (24.4, 75.7))
    _arrow(ax, (24.4, 62.5), (24.4, 58.7))
    _arrow(ax, (24.4, 45.5), (24.4, 41.6))

    _box(
        ax,
        3.6,
        4.5,
        41.6,
        20.2,
        _t(
            lang,
            "McNet 四线索级联扩展（Yang 等, 2023）\n全带空间(F) $\\to$ 窄带空间(T)\n$\\to$ 子带谱($\\pm N,T$) $\\to$ 全带谱(F)\n因果版 1.9M · CHiME-3 SDR 19.0 dB",
            "McNet 4-Cue Cascade (Yang et al., 2023)\nFull-Spatial(F) $\\to$ Narrow-Spatial(T)\n$\\to$ Sub-Spec($\\pm N,T$) $\\to$ Full-Spec(F)\nCausal 1.9M · CHiME-3 SDR 19.0 dB",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        lw=1.3,
    )
    _arrow(ax, (24.4, 28.8), (24.4, 24.7), color=AMBER, ls="--")

    # ================= RIGHT COLUMN: EaBNet & TaylorBeamformer =================
    _group_box(
        ax,
        50.0,
        51.0,
        49.0,
        47.0,
        _t(lang, "(b) EaBNet：3D 复嵌入替代 SCM（Li 等, 2022）", "(b) EaBNet: 3D Complex Embedding (Li et al., 2022)"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        ls="--",
    )
    _box(
        ax,
        52.2,
        78.5,
        44.6,
        12.5,
        _t(lang, "EM 模块（5 级因果 2D-GLU U-Net + 3×6 S-TCM）\n$[B, 2P, T, 257]$ $\\to$ 3D 复嵌入 $\\tilde{\\mathbf{E}}\\in\\mathbb{C}^{F\\times T\\times 64}$", "EM Module (5-Stage Causal 2D-GLU + S-TCM)\n$[B, 2P, T, 257]$ $\\to$ 3D $\\tilde{\\mathbf{E}}\\in\\mathbb{C}^{F\\times T\\times 64}$"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        52.2,
        61.5,
        22.6,
        13.2,
        _t(lang, "BM 波束模块\n2× 单向 LSTM-64\n$[B, F, T, P, 2]$", "BM Beamformer\n2× Uni-LSTM-64\n$[B, F, T, P, 2]$"),
        fc=TINT_GREEN,
        ec=GREEN,
        fw="semibold",
    )
    _box(
        ax,
        77.8,
        61.5,
        19.0,
        13.2,
        _t(lang, "线性波束求和\n$\\Sigma_p \\tilde{M}_p^* X_p$\n+ PostNet", "Filter-and-Sum\n$\\Sigma_p \\tilde{M}_p^* X_p$\n+ PostNet"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _arrow(ax, (63.5, 78.5), (63.5, 74.7), color=GREEN)
    _arrow(ax, (74.8, 68.1), (77.8, 68.1), color=PURPLE)
    ax.text(
        74.5,
        55.4,
        _t(lang, "2.84M · 7.42 GMACs/s · Core i5 实测 RTF = 0.59", "2.84M · 7.42 GMACs/s · Core i5 RTF = 0.59"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.14),
    )

    # Bottom right: TaylorBeamformer (Li et al. Interspeech 2022)
    _group_box(
        ax,
        50.0,
        2.0,
        49.0,
        46.5,
        _t(lang, "(c) TaylorBeamformer：0 阶空滤 + 高阶泰勒残差", "(c) TaylorBeamformer: 0th Spatial + Residual"),
        fc=AXES_BG,
        ec=PURPLE,
        title_color=PURPLE,
        ls="--",
    )
    _box(
        ax,
        52.2,
        28.8,
        21.0,
        13.2,
        _t(lang, "0 阶空间滤波支路\n神经线性复权重\n$\\tilde{S}_0 = \\mathbf{W}_0^H \\mathbf{Y}$", "0th-Order Spatial\nNeural BF Weights\n$\\tilde{S}_0 = \\mathbf{W}_0^H \\mathbf{Y}$"),
        fc=TINT_BLUE,
        ec=BLUE,
        fw="semibold",
    )
    _box(
        ax,
        76.2,
        28.8,
        20.6,
        13.2,
        _t(lang, "高阶单通道精修\n$q=1\\dots Q$ 阶残差\n$\\Delta\\tilde{S}_q = \\mathcal{F}_q(\\tilde{S}_{q-1})$", "Higher-Order Refine\n$q=1\\dots Q$ Residual\n$\\Delta\\tilde{S}_q = \\mathcal{F}_q(\\tilde{S}_{q-1})$"),
        fc=TINT_AMBER,
        ec=AMBER,
        fw="semibold",
    )
    _box(
        ax,
        52.2,
        11.2,
        44.6,
        13.0,
        _t(
            lang,
            "泰勒复谱重构：$\\hat{S} = \\tilde{S}_0 + \\Sigma_{q=1}^{Q}\\frac{1}{q!}\\Delta\\tilde{S}_q$（$Q=3$）\n解耦“0 阶线性空滤”与“高阶非线性残噪压制”",
            "Taylor Recon.: $\\hat{S} = \\tilde{S}_0 + \\Sigma_{q=1}^{Q}\\frac{1}{q!}\\Delta\\tilde{S}_q$ ($Q=3$)\nDecouples linear spatial filtering from residual ref.",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        lw=1.35,
    )
    _arrow(ax, (73.2, 35.4), (76.2, 35.4), color=AMBER)
    _arrow(ax, (62.7, 28.8), (62.7, 24.2), color=BLUE)
    _arrow(ax, (86.5, 28.8), (86.5, 24.2), color=AMBER)

    ax.text(
        74.5,
        5.8,
        _t(lang, "以泰勒展开约束黑盒映射，保相位抑过抑制", "Physics-guided Taylor split curbs phase distortion"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=MUTED,
    )

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Tesch & Gerkmann (2023), IEEE/ACM TASLP; Li 等 (2022), ICASSP (EaBNet) & Interspeech (arXiv:2203.07195)",
            "Redrawn after Tesch & Gerkmann (2023), IEEE/ACM TASLP; Li et al. (2022), ICASSP & Interspeech (arXiv:2203.07195)",
        ),
    )
    return fig


# ===========================================================================
# fig271: SpatialNet & Streaming oSpatialNet-Mamba (Quan & Li 2024)
# ===========================================================================
def build_fig271(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.45), facecolor=PAPER_BG)
    ax = fig.add_axes([0.015, 0.060, 0.97, 0.862])
    _setup_canvas_ax(ax, (0, 100), (0, 100))

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "SpatialNet 与流式因果 oSpatialNet-Mamba 交替架构及 32 ms 状态缓存",
            "SpatialNet & Causal oSpatialNet-Mamba Architecture with 32 ms $O(1)$ Cache",
        ),
        y=0.968,
    )

    # --- Left Column: Macro Trunk ---
    _group_box(
        ax,
        1.0,
        2.5,
        31.5,
        95.0,
        _t(lang, "(a) 主干流水线", "(a) Backbone Flow"),
        fc=AXES_BG,
        ec=CHARCOAL,
        title_color=INK,
        ls="--",
    )
    _box(
        ax,
        3.2,
        79.0,
        27.0,
        11.2,
        _t(lang, "M 麦 STFT 复谱实虚部\n$[B, F, T, 2M]$", "M-Mic STFT Re/Im\n$[B, F, T, 2M]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
    )
    _box(
        ax,
        3.2,
        63.0,
        27.0,
        11.2,
        _t(lang, "因果左填 Conv1d ($k=5$)\n$2M \\to H$ ($[B,F,T,H]$)", "Causal Left-Pad Conv1d\n$2M \\to H$ ($[B,F,T,H]$)"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        3.2,
        38.5,
        27.0,
        19.5,
        _t(
            lang,
            "堆叠 $L$ 层交替空谱块\nCross-Band $\\to$ Narrow-Band\n(Small: $L=8, H=96$\nLarge: $L=12, H=192$)",
            "$L\\times$ Alternating Blocks\nCross-Band $\\to$ Narrow-Band\n(Small: $L=8, H=96$\nLarge: $L=12, H=192$)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.6,
        fw="semibold",
    )
    _box(
        ax,
        3.2,
        22.5,
        27.0,
        11.2,
        _t(lang, "Linear ($H \\to 2S$) + iSTFT\n输出目标波形 $[B, S, L]$", "Linear ($H \\to 2S$) + iSTFT\nTarget Wave $[B, S, L]$"),
        fc=TINT_PURPLE,
        ec=PURPLE,
    )
    _box(
        ax,
        3.2,
        5.0,
        27.0,
        13.5,
        _t(
            lang,
            "oSpatialNet-Mamba 实测\n1.4M · 18.4 GFLOPs/s\n静态 15.2 / 移动 12.2 dB",
            "oSpatialNet-Mamba\n1.4M · 18.4 GFLOPs/s\nStatic 15.2 / Move 12.2 dB",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        lw=1.1,
    )
    _arrow(ax, (16.7, 79.0), (16.7, 74.2))
    _arrow(ax, (16.7, 63.0), (16.7, 58.0))
    _arrow(ax, (16.7, 38.5), (16.7, 33.7))

    _arrow(ax, (30.2, 53.0), (35.5, 76.5), color=BLUE, ls=":", lw=1.35)
    _arrow(ax, (30.2, 43.0), (35.5, 34.0), color=GREEN, ls=":", lw=1.35)

    # --- Top Right: Cross-Band Block ---
    _group_box(
        ax,
        35.5,
        59.5,
        63.5,
        38.0,
        _t(lang, "(b) Cross-Band 跨带块：逐帧 $[B\\cdot T, F, H]$ 天然零前瞻", "(b) Cross-Band Block: Frame-Local $[B\\cdot T, F, H]$ (Zero Lookahead)"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="-",
        lw=1.35,
    )
    _box(
        ax,
        37.5,
        68.0,
        16.5,
        20.8,
        _t(lang, "F-Conv1d #1\n($k=3$) + SiLU\n+ 残差\n邻频 IPD 差分", "F-Conv1d #1\n($k=3$) + SiLU\n+ Residual\nLocal IPD Diff"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _box(
        ax,
        56.8,
        68.0,
        22.0,
        20.8,
        _t(lang, "Full-Band Linear\n$H \\to C''$ $\\to$ 沿 $F$ 全连\n$\\to$ $C'' \\to H$ + 残差\n对齐跨频相位斜率", "Full-Band Linear\n$H \\to C''$ $\\to$ $F\\times F$ FC\n$\\to$ $C'' \\to H$ + Res\nGlobal Phase Slope"),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fw="semibold",
    )
    _box(
        ax,
        81.6,
        68.0,
        15.6,
        20.8,
        _t(lang, "F-Conv1d #2\n($k=3$) + SiLU\n+ 残差\n频轴平滑融合", "F-Conv1d #2\n($k=3$) + SiLU\n+ Residual\nSpectral Fuse"),
        fc=TINT_BLUE,
        ec=BLUE,
    )
    _arrow(ax, (54.0, 78.4), (56.8, 78.4), color=BLUE)
    _arrow(ax, (78.8, 78.4), (81.6, 78.4), color=PURPLE)
    ax.text(
        67.2,
        62.8,
        _t(lang, "仅沿频率 $F$ 计算：离线与流式结构一致、0 帧额外延迟", "Operates strictly along F: identical in offline & streaming (0 lookahead)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=MUTED,
    )

    # --- Bottom Right: Narrow-Band Block + 32 ms O(1) State Cache ---
    _group_box(
        ax,
        35.5,
        2.5,
        63.5,
        54.0,
        _t(lang, "(c) Narrow-Band 因果窄带块 $[B\\cdot F, T, H]$ 与 32 ms $O(1)$ 状态缓存", "(c) Causal Narrow-Band $[B\\cdot F, T, H]$ & 32 ms $O(1)$ State Cache"),
        fc=AXES_BG,
        ec=GREEN,
        title_color=GREEN,
        ls="-",
        lw=1.35,
    )
    _box(
        ax,
        37.5,
        24.5,
        29.2,
        23.5,
        _t(
            lang,
            "因果选择性 Mamba SSM\n输入动态生成 $\\Delta_t, B_t, C_t$\n静止锁死长程空域统计\n移动瞬时遗忘旧方位\n(离线版为全句 MHSA)",
            "Causal Selective Mamba SSM\nInput-driven $\\Delta_t, B_t, C_t$\nLocks static spatial stats;\nforgets fast on moving src\n(Offline uses full MHSA)",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.5,
        fw="semibold",
    )
    _box(
        ax,
        37.5,
        5.0,
        29.2,
        15.2,
        _t(
            lang,
            "因果 T-ConvFFN\nLN $\\to$ Linear($H\\to C'$) $\\to$ SiLU\n$\\to$ 左填 DW-Conv($k=5$) $\\to$ FC",
            "Causal T-ConvFFN\nLN $\\to$ Linear($H\\to C'$) $\\to$ SiLU\n$\\to$ Left-Pad DW-Conv($k=5$) $\\to$ FC",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
    )
    _arrow(ax, (52.1, 24.5), (52.1, 20.2), color=CHARCOAL)

    # Compact O(1) State Cache card safely below (c) title (top=48.0 < 56.5 - 6.5)
    _box(
        ax,
        70.0,
        5.0,
        27.2,
        43.0,
        _t(
            lang,
            "32 ms $O(1)$ 流式缓存\n(16 ms 移 · 0 前瞻)\n(1) SSM 隐状态:\n$[F, E_d, d_{\\mathrm{state}}]$\n(2) 短卷积缓存:\n$[F, E_d, d_{\\mathrm{conv}}-1]$\n(3) T-ConvFFN 窗:\n$[F, C', 4]$\n恒定显存 · 无关时长",
            "32 ms $O(1)$ Cache\n(16 ms hop · 0 look)\n(1) SSM State:\n$[F, E_d, d_{\\mathrm{state}}]$\n(2) Short Conv:\n$[F, E_d, d_{\\mathrm{conv}}-1]$\n(3) T-ConvFFN:\n$[F, C', 4]$\nConstant RAM!",
        ),
        fc=TINT_RED,
        ec=RED,
        lw=1.35,
        linespacing=1.12,
    )
    _arrow(ax, (66.7, 36.0), (70.0, 36.0), color=RED, ls="--", style="<->", ms=9.5)
    _arrow(ax, (66.7, 12.6), (70.0, 12.6), color=RED, ls="--", style="<->", ms=9.5)

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Quan & Li (2024), IEEE/ACM TASLP (arXiv:2307.16516) 与 IEEE SPL (arXiv:2403.07675), Figs. 1–2",
            "Redrawn after Quan & Li (2024), IEEE/ACM TASLP & IEEE SPL (arXiv:2403.07675), Figs. 1–2",
        ),
    )
    return fig


# ===========================================================================
# fig272: Differentiable WNG-MVDR (Deng 2026) & RealMAN Sim-to-Real Gap (2024)
# ===========================================================================
def build_fig272(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    fig = plt.figure(figsize=(FIG_W, 5.35), facecolor=PAPER_BG)
    gs = GridSpec(
        1, 2, figure=fig, width_ratios=[1.25, 1.0], wspace=0.22,
        left=0.015, right=0.975, top=0.81, bottom=0.20,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "可微稳健 WNG-MVDR 双分支架构与 RealMAN 实录 Sim-to-Real 反噬实证",
            "Differentiable WNG-MVDR Architecture & RealMAN Sim-to-Real Gap",
        ),
        y=0.968,
    )

    # --- Left panel (a): Differentiable WNG-MVDR (Deng et al. 2026) ---
    _setup_canvas_ax(ax1, (0, 100), (0, 100))
    _group_box(
        ax1,
        1.0,
        1.5,
        98.0,
        96.5,
        _t(lang, "(a) 可微稳健 WNG-MVDR 双分支（Deng 等, 2026）", "(a) Differentiable WNG-MVDR (Deng et al., 2026)"),
        fc=AXES_BG,
        ec=BLUE,
        title_color=BLUE,
        ls="--",
    )
    _box(
        ax1,
        16.0,
        79.0,
        68.0,
        10.8,
        _t(lang, "多通道 STFT 复谱 $Y$: $[B, M, F, T]$", "Multi-Channel STFT $Y$: $[B, M, F, T]$"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fw="semibold",
    )
    _box(
        ax1,
        3.5,
        49.2,
        44.0,
        24.2,
        _t(
            lang,
            "分支 1：噪声掩码网\n预测 $M_n(t,f)$\n$\\to$ 估计 $\\hat{\\mathbf{R}}_{nn}(f)$\n$[B, F, M, M]$",
            "Branch 1: Noise Mask\nPredicts $M_n(t,f)$\n$\\to$ $\\hat{\\mathbf{R}}_{nn}(f)$\n$[B, F, M, M]$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        linespacing=1.12,
    )
    _box(
        ax1,
        52.5,
        49.2,
        44.0,
        24.2,
        _t(
            lang,
            "分支 2：频变 WNG 头\n预测增益下限 $\\gamma(f)$\n$[B, F, 1]$\n取代静态对角加载",
            "Branch 2: Freq WNG\nPredicts floor $\\gamma(f)$\n$[B, F, 1]$\nReplaces static load",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fw="semibold",
        linespacing=1.12,
    )
    _arrow(ax1, (34.0, 79.0), (25.5, 73.4), color=BLUE)
    _arrow(ax1, (66.0, 79.0), (74.5, 73.4), color=AMBER)

    _box(
        ax1,
        6.0,
        22.5,
        88.0,
        21.2,
        _t(
            lang,
            "可微稳健 WNG-MVDR 解析层\n隐式解 $\\mathbf{w}^H\\mathbf{w} \\leq 1/\\gamma(f)$ 求自适应加载 $\\varepsilon(f)$\n$\\mathbf{w}(f) = (\\hat{\\mathbf{R}}_{nn} + \\varepsilon\\mathbf{I})^{-1}\\mathbf{d} / (\\cdots)$",
            "Differentiable Robust WNG-MVDR Layer\nImplicitly solves $\\mathbf{w}^H\\mathbf{w} \\leq 1/\\gamma(f)$ for $\\varepsilon(f)$\n$\\mathbf{w}(f) = (\\hat{\\mathbf{R}}_{nn} + \\varepsilon\\mathbf{I})^{-1}\\mathbf{d} / (\\cdots)$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        lw=1.6,
        fw="semibold",
    )
    _arrow(ax1, (25.5, 49.2), (32.0, 43.7), color=BLUE)
    _arrow(ax1, (74.5, 49.2), (68.0, 43.7), color=AMBER)

    _box(
        ax1,
        10.0,
        4.5,
        80.0,
        13.2,
        _t(
            lang,
            "线性滤波 $\\hat{S} = \\mathbf{w}^H \\mathbf{Y}$ $\\to$ 端到端损失反传\n（无需 $\\gamma(f)$ 真值标签 · 严格线性无失真）",
            "Linear $\\hat{S} = \\mathbf{w}^H \\mathbf{Y}$ $\\to$ End-to-End Backprop\n(No $\\gamma(f)$ label · Distortionless linear constraint)",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        lw=1.3,
    )
    _arrow(ax1, (50.0, 22.5), (50.0, 17.7), color=PURPLE)
    _arrow(ax1, (90.0, 11.1), (96.8, 61.5), color=RED, ls="--", lw=1.25, rad=0.16, ms=9.5)

    # --- Right panel (b): RealMAN Table 4 Sim-to-Real CER empirical bar chart ---
    _clean_ax(ax2)
    cats = [
        _t(lang, "未处理原录\n(基线)", "Unprocessed\n(Baseline)"),
        _t(lang, "纯仿真训练\nSpatialNet\n(SI-SDR -2.6)", "Sim-Trained\nSpatialNet\n(SI-SDR -2.6)"),
        _t(lang, "实录训练\nRealMAN\n(SI-SDR +6.1)", "RealMAN-\nTrained\n(SI-SDR +6.1)"),
    ]
    cer_vals = [19.9, 26.5, 16.0]
    cols = [CHARCOAL, RED, GREEN]
    x_pos = np.arange(len(cats))
    bars = ax2.bar(x_pos, cer_vals, width=0.52, color=cols, alpha=0.90, edgecolor=INK, linewidth=1.0, zorder=3)

    ax2.axhline(19.9, color=CHARCOAL, ls=":", lw=1.15, zorder=2)
    for idx_c, (bar, val) in enumerate(zip(bars, cer_vals)):
        cx = bar.get_x() + bar.get_width() * 0.5
        ax2.text(
            cx,
            val + 0.65,
            f"{val:.1f}%",
            ha="center",
            va="bottom",
            fontsize=FS_SUB,
            fontweight="semibold",
            color=cols[idx_c],
        )

    ax2.annotate(
        _t(lang, "+6.6 pp\nSim-to-Real 反噬！", "+6.6 pp\nSim-to-Real backfire!"),
        xy=(1.0, 30.2),
        xytext=(0.55, 36.2),
        ha="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.15),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.4),
        zorder=7,
    )
    ax2.annotate(
        _t(lang, "-3.9 pp 相对原录\n(-10.5 pp 相对纯仿)", "-3.9 pp vs raw\n(-10.5 pp vs sim)"),
        xy=(2.0, 19.8),
        xytext=(1.95, 29.5),
        ha="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.15),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.4),
        zorder=7,
    )

    ax2.set_xlim(-0.55, 2.55)
    ax2.set_ylim(0.0, 41.5)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(cats, fontsize=FS_SAFE)
    ax2.set_ylabel(_t(lang, "中文 ASR 字符错误率 CER (%，越低越好)", "Mandarin ASR CER (%, lower is better)"))
    ax2.set_title(_t(lang, "RealMAN 32 麦实录：纯仿真训反噬实证", "RealMAN 32-Mic: Sim-to-Real Gap"), fontsize=FS_SUB, pad=10)
    add_panel_label(ax2, "b", x=-0.16, y=1.04)

    _add_footnote(
        fig,
        _t(
            lang,
            "改绘自 Deng 等 (2026), Interspeech (arXiv:2606.24137) 与 Yang 等 (2024), NeurIPS RealMAN (arXiv:2406.19959) Table 4",
            "Redrawn after Deng et al. (2026), Interspeech (arXiv:2606.24137) & Yang et al. (2024), NeurIPS RealMAN Table 4",
        ),
    )
    return fig


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig263_kuhn_woodworth_itd_dispersion.png": build_fig263,
    "fig264_ess_harmonics_and_ctf_error.png": build_fig264,
    "fig265_rigid_sphere_bn_and_supernested.png": build_fig265,
    "fig266_seldnet_multi_accdoa_salsa_arch.png": build_fig266,
    "fig267_cst_former_triaxis_arch.png": build_fig267,
    "fig268_ipdnet_ipdnet2_streaming_arch.png": build_fig268,
    "fig269_fasnet_tac_architecture.png": build_fig269,
    "fig270_ftjnf_eabnet_taylorbf_arch.png": build_fig270,
    "fig271_spatialnet_ospatialnet_mamba_arch.png": build_fig271,
    "fig272_diff_wng_mvdr_and_realman_gap.png": build_fig272,
}
FIGURE_FILENAMES: tuple[str, ...] = tuple(FIGURE_BUILDERS.keys())


# ---------------------------------------------------------------------------
# Provenance, hygiene, saving (200 DPI + 256-color PNG <= 180 KiB) & --check
# ---------------------------------------------------------------------------
def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_metadata(filename: str, lang: str) -> dict[str, str]:
    script_path = Path(__file__).resolve()
    plot_style_path = ROOT / "scripts/plot_style.py"
    inputs = {
        SOURCE_SCRIPT_REL: _sha256_file(script_path),
        "scripts/plot_style.py": _sha256_file(plot_style_path),
    }
    return {
        "FigureFilename": Path(filename).name,
        "SourceScript": SOURCE_SCRIPT_REL,
        "SourceScriptDigest": _sha256_file(script_path),
        "Language": lang,
        "GeneratorInputs": json.dumps(inputs, sort_keys=True),
    }


def _check_english_cjk(fig: matplotlib.figure.Figure) -> list[str]:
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


def _check_hygiene(fig: matplotlib.figure.Figure, lang: str) -> list[str]:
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
        bare_hits = _BARE_SUB_SUP_RE.findall(plain)
        if bare_hits:
            offenders.append(f"bare sub/sup {bare_hits} in {compact!r}")
        if "->" in txt:
            offenders.append(f"ASCII arrow in {compact!r}")
        if lang == "zh" and _ZH_MATH_SIM_RANGE_RE.search(txt):
            offenders.append(f"numeric \\sim range in {compact!r}")
    return offenders


def _save_png_200dpi_256c(
    fig: matplotlib.figure.Figure,
    dest: Path,
    metadata: dict[str, str],
) -> tuple[int, int, int]:
    """Render at 200 DPI, quantize to 256-color 'P' PNG (adaptively <= 180 KiB)."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(
        buf,
        format="png",
        dpi=DPI,
        facecolor=PAPER_BG,
        edgecolor="none",
        bbox_inches="tight",
        pad_inches=0.08,
    )
    buf.seek(0)
    pnginfo = _build_pnginfo(metadata)

    with Image.open(buf) as raw_img:
        rgb_img = raw_img.convert("RGB")
        px_w, px_h = rgb_img.size
        best_bytes: bytes | None = None
        for n_colors in (256, 128, 96, 64):
            pal_img = rgb_img.quantize(
                colors=n_colors,
                method=Image.Quantize.FASTOCTREE,
                dither=Image.Dither.NONE,
            )
            out_buf = io.BytesIO()
            pal_img.save(
                out_buf,
                format="PNG",
                pnginfo=pnginfo,
                dpi=(DPI, DPI),
                optimize=True,
                compress_level=9,
            )
            payload = out_buf.getvalue()
            best_bytes = payload
            if len(payload) <= int(MAX_SIZE_KIB * 1024):
                break

    assert best_bytes is not None
    tmp_fd, tmp_name = tempfile.mkstemp(prefix=f".{dest.name}.", suffix=".tmp", dir=str(dest.parent))
    os.close(tmp_fd)
    try:
        with open(tmp_name, "wb") as f_out:
            f_out.write(best_bytes)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, dest)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    finally:
        plt.close(fig)

    return px_w, px_h, len(best_bytes)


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


def generate(langs: tuple[str, ...], only_tokens: list[str] | None = None, strict: bool = True) -> int:
    gate_failures: list[tuple[str, list[dict[str, Any]]]] = []
    cjk_failures: list[tuple[str, list[str]]] = []
    hygiene_failures: list[tuple[str, list[str]]] = []
    spec_failures: list[str] = []
    total_files = 0
    total_bytes = 0

    for lang in langs:
        apply_book_style(lang=lang)
        plt.rcParams["xtick.labelsize"] = FS_SAFE
        plt.rcParams["ytick.labelsize"] = FS_SAFE
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN

        for filename, builder in FIGURE_BUILDERS.items():
            if not _matches_only(filename, only_tokens):
                continue
            fig = builder(lang)
            fig.patch.set_facecolor(PAPER_BG)
            sup = getattr(fig, "_suptitle", None)
            if sup is not None and sup.get_text():
                sup.set_text(strip_figure_prefix(sup.get_text()))

            issues = check_figure_text_collisions(fig, strict_gates=True)
            if issues:
                gate_failures.append((f"{out_dir.name}/{filename}", issues))
            if lang == "en":
                cjk_hits = _check_english_cjk(fig)
                if cjk_hits:
                    cjk_failures.append((f"{out_dir.name}/{filename}", cjk_hits))
            hyg_hits = _check_hygiene(fig, lang)
            if hyg_hits:
                hygiene_failures.append((f"{out_dir.name}/{filename}", hyg_hits))

            meta = build_metadata(filename, lang)
            dest = out_dir / filename
            px_w, px_h, n_bytes = _save_png_200dpi_256c(fig, dest, meta)
            total_files += 1
            total_bytes += n_bytes

            w_in = px_w / float(DPI)
            h_in = px_h / float(DPI)
            size_kib = n_bytes / 1024.0
            tags: list[str] = []
            if issues:
                tags.append(f"GATES={len(issues)}")
            if w_in < MIN_WIDTH_IN - 1e-6 or w_in > MAX_WIDTH_IN:
                tags.append(f"W={w_in:.2f}in")
                spec_failures.append(f"{out_dir.name}/{filename}: width {w_in:.2f} in out of [{MIN_WIDTH_IN}, {MAX_WIDTH_IN}]")
            if size_kib > MAX_SIZE_KIB:
                tags.append(f"SIZE={size_kib:.1f}KiB")
                spec_failures.append(f"{out_dir.name}/{filename}: size {size_kib:.1f} KiB > {MAX_SIZE_KIB:.0f} KiB")
            status = f"  [{', '.join(tags)}]" if tags else "  [OK]"
            print(
                f"{out_dir.name}/{filename:46s} {size_kib:6.1f} KiB  P  "
                f"{px_w}x{px_h} ({w_in:.2f}x{h_in:.2f}in){status}"
            )

    if gate_failures:
        print("\n[GATE A–E FAILURES]")
        for fname, items in gate_failures:
            print(f"  - {fname} ({len(items)}):")
            for it in items:
                print(f"      * [{it.get('gate', 'BASE')}/{it['kind']}] {it['detail']}")
    if cjk_failures:
        print("\n[ENGLISH CJK FAILURES]")
        for fname, hits in cjk_failures:
            print(f"  - {fname}: {hits}")
    if hygiene_failures:
        print("\n[HYGIENE FAILURES]")
        for fname, hits in hygiene_failures:
            print(f"  - {fname}: {hits}")
    if spec_failures:
        print("\n[SPEC FAILURES]")
        for msg in spec_failures:
            print(f"  - {msg}")

    print(
        f"\n[v3_paper_redraws_part1] Generated {total_files} PNG(s), "
        f"total {total_bytes / 1024.0:.1f} KiB, gates={sum(len(v) for _, v in gate_failures)}, "
        f"cjk={len(cjk_failures)}, hygiene={len(hygiene_failures)}, spec={len(spec_failures)}."
    )
    if strict and (gate_failures or cjk_failures or hygiene_failures or spec_failures):
        return 1
    return 0


def verify(langs: tuple[str, ...], only_tokens: list[str] | None = None) -> int:
    script_sha = _sha256_file(Path(__file__).resolve())
    plot_sha = _sha256_file(ROOT / "scripts/plot_style.py")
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
            if size_kib > MAX_SIZE_KIB:
                errors.append(f"{rel}: size {size_kib:.1f} KiB exceeds {MAX_SIZE_KIB:.0f} KiB")

            with Image.open(dest) as img:
                mode = img.mode
                px_w, px_h = img.size
                info = dict(img.info)
                dpi_val = info.get("dpi")

            if mode != "P":
                errors.append(f"{rel}: expected 256-color mode 'P', got {mode!r}")
            if not dpi_val or abs(float(dpi_val[0]) - DPI) > 1.5:
                errors.append(f"{rel}: expected DPI={DPI}, got {dpi_val!r}")
            else:
                w_in = px_w / float(dpi_val[0])
                if w_in < MIN_WIDTH_IN - 0.05 or w_in > MAX_FIGURE_WIDTH + 1e-6:
                    errors.append(f"{rel}: width {w_in:.2f} in out of allowed range")

            if info.get("SourceScript") != SOURCE_SCRIPT_REL:
                errors.append(f"{rel}: SourceScript mismatch ({info.get('SourceScript')!r})")
            if info.get("FigureFilename") != filename:
                errors.append(f"{rel}: FigureFilename mismatch ({info.get('FigureFilename')!r})")
            if info.get("SourceScriptDigest") != script_sha:
                errors.append(f"{rel}: SourceScriptDigest stale or missing")
            if info.get("Language") != lang:
                errors.append(f"{rel}: Language metadata mismatch ({info.get('Language')!r})")

            gen_raw = info.get("GeneratorInputs")
            if not gen_raw:
                errors.append(f"{rel}: GeneratorInputs missing")
            else:
                try:
                    gen = json.loads(gen_raw)
                    if gen.get(SOURCE_SCRIPT_REL) != script_sha:
                        errors.append(f"{rel}: GeneratorInputs[{SOURCE_SCRIPT_REL}] stale")
                    if gen.get("scripts/plot_style.py") != plot_sha:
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
        description="Generate and verify v3.0 bilingual paper redraws Part 1 (fig263–fig272)."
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
        help="Filter by figure prefix or filename (e.g. --only fig263,fig271).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification of existing PNG mode, DPI, width, size, and metadata.",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 10 registered figures and exit.",
    )
    parser.add_argument(
        "--no-strict",
        action="store_true",
        help="Save PNGs even if Gate A–E or hygiene checks report warnings.",
    )
    args = parser.parse_args(argv)

    langs = ("zh", "en") if args.lang == "both" else (args.lang,)
    only_tokens: list[str] | None = None
    if args.only:
        only_tokens = []
        for item in args.only:
            for tok in str(item).split(","):
                if tok.strip():
                    only_tokens.append(tok.strip())

    if args.list:
        for fn in FIGURE_FILENAMES:
            print(fn)
        return 0
    if args.check:
        return verify(langs=langs, only_tokens=only_tokens)
    return generate(langs=langs, only_tokens=only_tokens, strict=not args.no_strict)


if __name__ == "__main__":
    raise SystemExit(main())
