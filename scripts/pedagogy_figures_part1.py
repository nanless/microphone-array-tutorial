# -*- coding: utf-8 -*-
"""Pedagogical tutorial figures — Part 1 (fig127–fig140, native bilingual).

Self-contained publication-grade Matplotlib builders for Quickstart (`00a`)
and Chapters 00–03. Each builder accepts ``lang: str = "zh"`` (``"zh"`` or
``"en"``) and returns a Matplotlib ``Figure`` styled via ``scripts/plot_style.py``.

Exports:
    - ``FIGURE_FILENAMES``: ordered tuple of the 14 canonical PNG filenames.
    - ``FIGURE_BUILDERS``: ``dict[str, Callable[[str], matplotlib.figure.Figure]]``.
    - ``build_all(lang="both", ...)``: renders zh / en / both sets into
      ``figures/`` and/or ``figures_en/`` with full PNG provenance metadata
      and automated collision & language checks.

Usage (from repository root):
    .venv/bin/python scripts/pedagogy_figures_part1.py --lang both
    .venv/bin/python scripts/pedagogy_figures_part1.py --lang zh --only fig127,fig138
    .venv/bin/python scripts/pedagogy_figures_part1.py --list
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
import re
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.figure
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
import matplotlib.text as mtext
import matplotlib.ticker as mticker
import numpy as np

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        DEFAULT_DPI,
        FS_CALLOUT,
        FS_LABEL,
        FS_LEGEND,
        FS_PANEL,
        FS_SUP,
        FS_TICK,
        FS_TITLE,
        GREEN,
        GRID,
        INK,
        LINESTYLES,
        MARKERS,
        MAX_FIGURE_WIDTH,
        MUTED,
        PALETTE,
        PAPER_BG,
        PURPLE,
        RED,
        TINT_AMBER,
        TINT_BLUE,
        TINT_GREEN,
        TINT_NEUTRAL,
        TINT_PURPLE,
        TINT_RED,
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        build_figure_metadata,
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        COLOR_TO_TINT,
        DEFAULT_DPI,
        FS_CALLOUT,
        FS_LABEL,
        FS_LEGEND,
        FS_PANEL,
        FS_SUP,
        FS_TICK,
        FS_TITLE,
        GREEN,
        GRID,
        INK,
        LINESTYLES,
        MARKERS,
        MAX_FIGURE_WIDTH,
        MUTED,
        PALETTE,
        PAPER_BG,
        PURPLE,
        RED,
        TINT_AMBER,
        TINT_BLUE,
        TINT_GREEN,
        TINT_NEUTRAL,
        TINT_PURPLE,
        TINT_RED,
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        build_figure_metadata,
        check_figure_text_collisions,
        save_book_figure,
        set_clean_suptitle,
    )

SOURCE_SCRIPT_REL = "scripts/pedagogy_figures_part1.py"
SOURCE_SCRIPT_PATH = Path(__file__).resolve()

FIGURE_FILENAMES: tuple[str, ...] = (
    "fig127_two_mic_quickstart_intuition.png",
    "fig128_book_roadmap_tracks.png",
    "fig129_db_scale_noise_averaging.png",
    "fig130_stft_window_tradeoff.png",
    "fig131_hermitian_whitening_geometry.png",
    "fig132_gauss_newton_lm_step.png",
    "fig133_diffuse_coherence_sinc_j0.png",
    "fig134_speech_band_mems_aweight.png",
    "fig135_four_mic_coherent_6db.png",
    "fig136_schroeder_t60_critical_dist.png",
    "fig137_nearfield_wavefront_mismatch.png",
    "fig138_unified_3d_coordinates.png",
    "fig139_rank_ambiguity_endfire_error.png",
    "fig140_array_hardware_mismatch.png",
)

# Regex detecting CJK or fullwidth characters (forbidden in English figures)
_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)


# ---------------------------------------------------------------------------
# Shared math & drawing primitives (pure NumPy + Matplotlib)
# ---------------------------------------------------------------------------
def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _bessel_j0(x: np.ndarray) -> np.ndarray:
    """Accurate pure-NumPy Bessel function J_0(x) via periodic trapezoidal rule."""
    arr = np.asarray(x, dtype=np.float64)
    theta = np.linspace(0.0, np.pi, 256, endpoint=False)
    return np.mean(np.cos(arr[..., None] * np.cos(theta)), axis=-1)


def _a_weighting_db(freq_hz: np.ndarray) -> np.ndarray:
    """Exact IEC 61672-1 A-weighting curve A(f) in dB, normalized to 0 dB at 1 kHz."""
    f = np.asarray(freq_hz, dtype=np.float64)

    def _ra(fv: np.ndarray) -> np.ndarray:
        f2 = fv * fv
        num = (12194.0**2) * (f2**2)
        den = (
            (f2 + 20.6**2)
            * np.sqrt((f2 + 107.7**2) * (f2 + 737.9**2))
            * (f2 + 12194.0**2)
        )
        return num / den

    r_f = _ra(f)
    r_1k = float(_ra(np.array([1000.0]))[0])
    return 20.0 * np.log10(np.maximum(r_f, 1e-30) / r_1k)


def _draw_card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str = "",
    *,
    fc: str = PAPER_BG,
    ec: str = BLUE,
    tc: str = INK,
    lw: float = 1.25,
    ls: str = "-",
    radius: float = 0.06,
    fontsize: float = 9.5,
    fontweight: str = "normal",
    ha: str = "center",
    va: str = "center",
    linespacing: float = 1.24,
    zorder: int = 3,
    alpha: float = 1.0,
) -> FancyBboxPatch:
    """Draw a rounded card from bottom-left (x, y) with width w, height h."""
    patch = FancyBboxPatch(
        (x, y),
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
        tx = x + 0.5 * w if ha == "center" else (x + 0.05 * w if ha == "left" else x + 0.95 * w)
        ty = y + 0.5 * h if va == "center" else (y + 0.86 * h if va == "top" else y + 0.14 * h)
        ax.text(
            tx,
            ty,
            text,
            ha=ha,
            va=va,
            fontsize=fontsize,
            color=tc,
            fontweight=fontweight,
            linespacing=linespacing,
            zorder=zorder + 1,
        )
    return patch


def _draw_arrow(
    ax: plt.Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    color: str = INK,
    lw: float = 1.4,
    ls: str = "-",
    rad: float = 0.0,
    arrowstyle: str = "-|>",
    mutation_scale: float = 12.0,
    shrink_a: float = 2.0,
    shrink_b: float = 2.0,
    zorder: int = 5,
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        start,
        end,
        arrowstyle=arrowstyle,
        mutation_scale=mutation_scale,
        linewidth=lw,
        linestyle=ls,
        color=color,
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=shrink_a,
        shrinkB=shrink_b,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _iso_project(
    x: np.ndarray | float,
    y: np.ndarray | float,
    z: np.ndarray | float,
    *,
    azim_deg: float = -40.0,
    elev_deg: float = 23.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Orthographic 3D-to-2D projection with crisp vector geometry.

    Standard camera looking toward the origin from spherical direction
    (azim_deg, elev_deg): screen-right is ``(-sin(a), cos(a), 0)`` and
    screen-up is ``(-sin(e)*cos(a), -sin(e)*sin(a), cos(e))``.
    """
    xa = np.asarray(x, dtype=np.float64)
    ya = np.asarray(y, dtype=np.float64)
    za = np.asarray(z, dtype=np.float64)
    az = math.radians(azim_deg)
    el = math.radians(elev_deg)
    sx = -math.sin(az) * xa + math.cos(az) * ya
    sy = -math.sin(el) * math.cos(az) * xa - math.sin(el) * math.sin(az) * ya + math.cos(el) * za
    return sx, sy


def _style_axis_clean(ax: plt.Axes, grid: bool = True) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    if grid:
        ax.grid(True, color=GRID, linestyle="--", linewidth=0.7, alpha=0.85)


# ---------------------------------------------------------------------------
# fig127: Two-mic quickstart intuition (1+2 layout)
# ---------------------------------------------------------------------------
def build_fig127(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.3, 4.9), dpi=DEFAULT_DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.12, 1.0],
        height_ratios=[1.0, 1.0],
        left=0.055,
        right=0.965,
        top=0.86,
        bottom=0.105,
        wspace=0.25,
        hspace=0.56,
    )

    ax_geo = fig.add_subplot(gs[:, 0])
    ax_gcc = fig.add_subplot(gs[0, 1])
    ax_snr = fig.add_subplot(gs[1, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "两麦平面波到达时差、GCC-PHAT 搜峰与延迟求和降噪",
            "Two-Mic Plane-Wave TDOA, GCC-PHAT Peak, and DSB SNR Gain",
        ),
        y=0.965,
    )

    # --- Panel (a): Two-mic geometry ---
    ax_geo.set_xlim(-1.45, 1.65)
    ax_geo.set_ylim(-0.62, 2.05)
    ax_geo.set_aspect("equal")
    ax_geo.axis("off")
    add_panel_label(
        ax_geo,
        _t(lang, "(a) 两麦平面波几何与路程差", "(a) Two-Mic Plane-Wave Geometry"),
        x=0.0,
        y=1.01,
    )

    # Coordinate axes
    _draw_arrow(ax_geo, (-1.28, 0.0), (1.42, 0.0), color=CHARCOAL, lw=1.2)
    _draw_arrow(ax_geo, (0.0, -0.20), (0.0, 1.82), color=CHARCOAL, lw=1.2, ls="--")
    ax_geo.text(1.46, -0.02, "+x", fontsize=9.8, fontweight="semibold", color=CHARCOAL, va="center")
    ax_geo.text(
        0.0,
        1.88,
        _t(lang, "+y（正前方 0°）", "+y (Broadside 0°)"),
        fontsize=9.2,
        fontweight="semibold",
        color=CHARCOAL,
        ha="center",
        va="bottom",
    )

    # M1 and M2 positions (centered at origin, spacing visual = 1.4)
    m1 = np.array([-0.70, 0.0])
    m2 = np.array([+0.70, 0.0])
    for pt, lbl, sub in (
        (m1, "M1", "(x₁ = -2 cm)"),
        (m2, "M2", "(x₂ = +2 cm)"),
    ):
        ax_geo.add_patch(Circle(pt, 0.075, facecolor=BLUE, edgecolor=INK, lw=1.2, zorder=7))
        ax_geo.text(pt[0], -0.17, lbl, fontsize=9.8, fontweight="bold", color=BLUE, ha="center", va="top")
        ax_geo.text(pt[0], -0.32, sub, fontsize=8.5, color=MUTED, ha="center", va="top")

    # Spacing bracket d = 4 cm
    ax_geo.plot([m1[0], m1[0]], [-0.46, -0.52], color=MUTED, lw=1.0)
    ax_geo.plot([m2[0], m2[0]], [-0.46, -0.52], color=MUTED, lw=1.0)
    _draw_arrow(ax_geo, (m1[0], -0.49), (m2[0], -0.49), color=MUTED, lw=1.0, arrowstyle="<->", mutation_scale=9)
    ax_geo.text(0.0, -0.56, "d = 4 cm", fontsize=9.0, color=INK, ha="center", va="top")

    # Plane-wave incidence at theta = +30 deg from +y toward +x
    theta_rad = math.radians(30.0)
    u_vec = np.array([math.sin(theta_rad), math.cos(theta_rad)])  # pointing to source
    w_dir = -u_vec  # propagation direction
    t_vec = np.array([math.cos(theta_rad), -math.sin(theta_rad)])  # parallel to wavefront

    # Source direction ray from origin
    ray_end = 1.65 * u_vec
    _draw_arrow(ax_geo, (0.0, 0.0), tuple(ray_end), color=RED, lw=1.8, mutation_scale=13, zorder=6)
    ax_geo.text(
        ray_end[0] + 0.05,
        ray_end[1] + 0.04,
        _t(lang, "声源方向\nθ = +30°", "Source\nθ = +30°"),
        fontsize=9.2,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="center",
    )

    # Angle arc from +y to ray
    arc = Arc((0.0, 0.0), 0.72, 0.72, angle=0.0, theta1=60.0, theta2=90.0, color=RED, lw=1.35, zorder=5)
    ax_geo.add_patch(arc)
    ax_geo.text(0.16, 0.44, "θ", fontsize=10.5, fontweight="semibold", color=RED, ha="center")

    # Parallel wavefront lines passing M2 and further out
    for s_off, alpha_wf, lw_wf in ((0.0, 0.95, 1.8), (0.45, 0.65, 1.3), (0.90, 0.45, 1.1)):
        center = m2 + s_off * u_vec
        p_a = center - 1.35 * t_vec
        p_b = center + 0.65 * t_vec
        ax_geo.plot([p_a[0], p_b[0]], [p_a[1], p_b[1]], color=BLUE, lw=lw_wf, alpha=alpha_wf, ls="-", zorder=3)

    # Extra path segment from M1 perpendicularly to wavefront passing M2
    # Foot H on wavefront through M2: H = M1 + ((M2 - M1)·u) * u
    proj_len = float(np.dot(m2 - m1, u_vec))
    foot_h = m1 + proj_len * u_vec
    ax_geo.plot([m1[0], foot_h[0]], [m1[1], foot_h[1]], color=AMBER, lw=2.6, zorder=6)
    ax_geo.scatter([foot_h[0]], [foot_h[1]], color=AMBER, edgecolor=INK, s=26, zorder=8)

    # Right-angle marker at foot_h
    ra = 0.09
    ra_p1 = foot_h - ra * u_vec
    ra_p2 = ra_p1 + ra * t_vec
    ra_p3 = foot_h + ra * t_vec
    ax_geo.plot([ra_p1[0], ra_p2[0], ra_p3[0]], [ra_p1[1], ra_p2[1], ra_p3[1]], color=CHARCOAL, lw=0.95, zorder=6)

    # Wavefront label & path-difference callout
    ax_geo.text(
        -0.96,
        1.52,
        _t(lang, "入射平面波前", "Plane wavefronts"),
        fontsize=8.8,
        color=BLUE,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor=TINT_BLUE, edgecolor=BLUE, lw=0.8),
    )

    mid_path = 0.5 * (m1 + foot_h)
    add_callout_box(
        ax_geo,
        _t(
            lang,
            "多走路程 d sinθ = 2.0 cm\n时差 τ₁₂ = +58.3 μs",
            "Extra path d sinθ = 2.0 cm\nTDOA τ₁₂ = +58.3 μs",
        ),
        xy=(float(mid_path[0]), float(mid_path[1])),
        xytext=(-1.42, 0.96),
        color=AMBER,
        fontsize=8.6,
        rad=-0.16,
        ha="left",
    )

    # --- Real NumPy two-mic simulation for panels (b) & (c) ---
    rng = np.random.default_rng(2025)
    fs = 16000.0
    c_spd = 343.0
    d_m = 0.04
    tau_true = d_m * math.sin(theta_rad) / c_spd  # +58.309 us
    n_sig = 32000  # 2.0 s matching Quickstart experiment
    raw = rng.standard_normal(n_sig)
    # Realistic speech-like colored spectrum (strong low-mid energy, rolling off at high freq)
    # so Standard CC is broad while GCC-PHAT whitens all bands into a sharp spike!
    freqs = np.fft.rfftfreq(n_sig, 1.0 / fs)
    spec = np.fft.rfft(raw)
    tilt = np.where(freqs >= 120.0, 1.0 / (1.0 + (freqs / 650.0) ** 1.35), 0.0)
    spec *= tilt
    s = np.fft.irfft(spec, n=n_sig)
    s /= np.std(s)

    def _frac_delay(sig: np.ndarray, tau_s: float) -> np.ndarray:
        f_axis = np.fft.rfftfreq(len(sig), 1.0 / fs)
        return np.fft.irfft(np.fft.rfft(sig) * np.exp(-2j * np.pi * f_axis * tau_s), n=len(sig))

    s_m2 = s
    s_m1 = _frac_delay(s, tau_true)  # M1 arrives later by tau_true
    snr_in_db = 6.0
    sigma_v = 10.0 ** (-snr_in_db / 20.0)
    v1 = rng.standard_normal(n_sig) * sigma_v
    v2 = rng.standard_normal(n_sig) * sigma_v
    x1 = s_m1 + v1
    x2 = s_m2 + v2

    # GCC-PHAT vs raw cross-correlation (band-whitened up to 7.5 kHz)
    n_fft = 2 * n_sig
    up = 16
    X1 = np.fft.rfft(x1, n_fft)
    X2 = np.fft.rfft(x2, n_fft)
    G12 = X1 * np.conj(X2)
    cc_phat = np.fft.irfft(G12 / (np.abs(G12) + 1e-12), n_fft * up)
    cc_raw = np.fft.irfft(G12, n_fft * up)

    max_lag_us = 150.0
    k_max = int(round((max_lag_us * 1e-6) * fs * up))
    lags = np.arange(-k_max, k_max + 1)
    lags_us = lags / (fs * up) * 1e6
    phat_norm = cc_phat[lags] / np.max(np.abs(cc_phat[lags]))
    raw_norm = cc_raw[lags] / np.max(np.abs(cc_raw[lags]))

    # Physical range |tau| <= d/c = 116.6 us
    tau_phys = (d_m / c_spd) * 1e6
    k_phys = int(math.floor((d_m / c_spd) * fs * up))
    lags_phys = np.arange(-k_phys, k_phys + 1)
    tau_hat_s = lags_phys[int(np.argmax(cc_phat[lags_phys]))] / (fs * up)
    tau_hat_us = tau_hat_s * 1e6

    # --- Panel (b): GCC-PHAT peak ---
    _style_axis_clean(ax_gcc)
    add_panel_label(
        ax_gcc,
        _t(lang, "(b) GCC-PHAT 时差搜峰", "(b) GCC-PHAT TDOA Peak"),
        x=0.0,
        y=1.04,
    )
    ax_gcc.axvspan(-tau_phys, tau_phys, color=TINT_BLUE, alpha=0.55, zorder=0)
    ax_gcc.plot(
        lags_us,
        raw_norm,
        color=MUTED,
        ls="--",
        lw=1.35,
        label=_t(lang, "普通互相关", "Standard CC"),
        zorder=2,
    )
    ax_gcc.plot(
        lags_us,
        phat_norm,
        color=BLUE,
        ls="-",
        lw=1.85,
        label="GCC-PHAT",
        zorder=3,
    )
    ax_gcc.axvline(tau_hat_us, color=RED, ls=":", lw=1.25, zorder=4)
    ax_gcc.scatter([tau_hat_us], [1.0], color=RED, s=34, zorder=6)
    ax_gcc.annotate(
        _t(lang, f"峰值 {tau_hat_us:+.1f} μs", f"Peak {tau_hat_us:+.1f} μs"),
        xy=(tau_hat_us, 1.0),
        xytext=(tau_hat_us - 122.0, 0.72),
        fontsize=8.6,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.22", facecolor=TINT_RED, edgecolor=RED, lw=0.85),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, connectionstyle="arc3,rad=-0.12"),
        zorder=7,
    )
    ax_gcc.set_xlim(-max_lag_us, max_lag_us)
    ax_gcc.set_ylim(-0.32, 1.18)
    ax_gcc.set_xlabel(_t(lang, "候选时差 τ₁₂ (μs)", "Candidate lag τ₁₂ (μs)"), fontsize=9.6)
    ax_gcc.set_ylabel(_t(lang, "归一化相关", "Norm. corr."), fontsize=9.6)
    ax_gcc.legend(loc="lower left", fontsize=8.4, frameon=True)

    # --- Panel (c): DSB alignment & +3 dB SNR comparison ---
    _style_axis_clean(ax_snr)
    add_panel_label(
        ax_snr,
        _t(lang, "(c) 对齐平均与 +3 dB 信噪比收益", "(c) DSB Alignment & +3 dB SNR Gain"),
        x=0.0,
        y=1.04,
    )
    # Compute actual SNR of x1, x2, and DSB output
    x1_al = _frac_delay(x1, -tau_hat_s)
    s1_al = _frac_delay(s_m1, -tau_hat_s)
    v1_al = _frac_delay(v1, -tau_hat_s)
    s_dsb = 0.5 * (s1_al + s_m2)
    v_dsb = 0.5 * (v1_al + v2)
    snr_m1 = 10.0 * math.log10(np.mean(s_m1**2) / np.mean(v1**2))
    snr_m2 = 10.0 * math.log10(np.mean(s_m2**2) / np.mean(v2**2))
    snr_dsb = 10.0 * math.log10(np.mean(s_dsb**2) / np.mean(v_dsb**2))
    snr_unaligned = 10.0 * math.log10(
        np.mean((0.5 * (s_m1 + s_m2)) ** 2) / np.mean((0.5 * (v1 + v2)) ** 2)
    )

    cats = [
        _t(lang, "单麦 M1", "Mic M1"),
        _t(lang, "单麦 M2", "Mic M2"),
        _t(lang, "未对齐平均", "Unaligned"),
        _t(lang, "DSB 对齐", "DSB Aligned"),
    ]
    vals = [snr_m1, snr_m2, snr_unaligned, snr_dsb]
    bar_colors = [MUTED, MUTED, AMBER, GREEN]
    x_pos = np.arange(len(cats))
    bars = ax_snr.bar(x_pos, vals, width=0.56, color=bar_colors, edgecolor=INK, lw=0.9, zorder=3)
    for bar, v in zip(bars, vals):
        ax_snr.text(
            bar.get_x() + bar.get_width() / 2.0,
            v + 0.35,
            f"{v:.2f} dB",
            ha="center",
            va="bottom",
            fontsize=8.6,
            fontweight="semibold",
            color=INK,
        )

    ax_snr.axhline(snr_m1 + 3.01, color=GREEN, ls="--", lw=1.1, alpha=0.8, zorder=2)
    ax_snr.text(
        0.02,
        snr_m1 + 3.45,
        _t(lang, "理论上限 +3.01 dB", "Ideal +3.01 dB"),
        fontsize=8.4,
        color=GREEN,
        fontweight="semibold",
        ha="left",
    )
    ax_snr.set_xticks(x_pos)
    ax_snr.set_xticklabels(cats, fontsize=8.8)
    ax_snr.set_ylim(0.0, 11.8)
    ax_snr.set_ylabel(_t(lang, "输出信噪比 (dB)", "Output SNR (dB)"), fontsize=9.6)
    return fig


# ---------------------------------------------------------------------------
# fig128: Book roadmap (4 math gates + 4 reader tracks)
# ---------------------------------------------------------------------------
def build_fig128(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, ax = plt.subplots(figsize=(9.4, 5.4), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.03)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.2)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全书四关卡数学依赖与四类读者定制学习路线",
            "Four-Gate Math Dependencies and Four Reader Study Tracks",
        ),
        y=0.96,
    )

    # Section 1 banner: Math Gates -> Book Modules
    ax.text(
        0.18,
        5.92,
        _t(lang, "一、四道数学关卡与核心内容解锁链", "1. Four Math Gates & Topic Dependencies"),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="center",
    )

    # Gate cards across top band (y = 3.42 .. 5.66)
    gates = [
        (
            0.18,
            1.78,
            "1A",
            BLUE,
            TINT_BLUE,
            _t(lang, "实数入门", "Basics"),
            _t(lang, "实向量 · 方向角\n分贝 · 期望方差", "Vectors · Angles\ndB · Variance"),
            _t(lang, "解锁：问题定义\n与需求选型入门", "Unlocks: Problem Def.\n& Selection Basics"),
            False,
        ),
        (
            2.18,
            1.88,
            "1B",
            GREEN,
            TINT_GREEN,
            _t(lang, "复变与时频", "Phasors & STFT"),
            _t(lang, "球面波 · 复相量\nSTFT · 厄米谱", "Spherical · Phasors\nSTFT · Hermitian"),
            _t(lang, "解锁：声学信号模型\n与阵列几何设计", "Unlocks: Signal Model\n& Array Geometry"),
            False,
        ),
        (
            4.28,
            3.34,
            "2",
            AMBER,
            TINT_AMBER,
            _t(lang, "核心算法底座 (2A / 2B / 2C)", "Core Engine (2A / 2B / 2C)"),
            _t(
                lang,
                "2A 矩阵/SVD/GEV  |  2B 复微积分/LM\n2C 复高斯/CRLB/维纳/弥散场",
                "2A SVD/GEV  |  2B Wirtinger/LM\n2C Gauss/CRLB/Wiener/Diffuse",
            ),
            _t(
                lang,
                "解锁：DOA · 波束 · AEC · WPE\n语音分离 · 追踪 · 实时工程",
                "Unlocks: DOA · BF · AEC · WPE\nSeparation · Tracking · Realtime",
            ),
            False,
        ),
        (
            7.86,
            1.96,
            "3",
            PURPLE,
            TINT_PURPLE,
            _t(lang, "按需进阶", "On-Demand"),
            _t(lang, "四坐标系 · SO(3)\n凸优化 · EM · 球谐", "4-Coords · SO(3)\nConvex · EM · SH"),
            _t(lang, "解锁：成像 · 分布式\n可穿戴 · 目标提取", "Unlocks: Imaging · WASN\nWearables · TSE"),
            True,
        ),
    ]

    for gx, gw, code, col, tint, title, math_txt, unlock_txt, dashed in gates:
        ls = "--" if dashed else "-"
        _draw_card(ax, gx, 3.42, gw, 2.24, "", fc=tint, ec=col, lw=1.4, ls=ls, radius=0.10, zorder=2)
        # Top pill
        add_step_badge(ax, gx + 0.30, 5.42, code, color=col, fontsize=8.4, zorder=6)
        ax.text(
            gx + 0.62,
            5.42,
            title,
            fontsize=9.2,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
            zorder=6,
        )
        # Inner white box for math tools
        _draw_card(
            ax,
            gx + 0.08,
            4.32,
            gw - 0.16,
            0.86,
            math_txt,
            fc=AXES_BG,
            ec=BORDER,
            lw=0.9,
            radius=0.06,
            fontsize=8.4,
            tc=INK,
            zorder=4,
        )
        # Bottom unlock strip
        ax.text(
            gx + gw / 2.0,
            3.84,
            unlock_txt,
            fontsize=8.3,
            color=INK,
            ha="center",
            va="center",
            linespacing=1.22,
            zorder=5,
        )

    # Dependency arrows between gates
    _draw_arrow(ax, (1.96, 4.74), (2.18, 4.74), color=INK, lw=1.6, mutation_scale=11)
    _draw_arrow(ax, (4.06, 4.74), (4.28, 4.74), color=INK, lw=1.6, mutation_scale=11)
    _draw_arrow(ax, (7.62, 4.74), (7.86, 4.74), color=PURPLE, lw=1.5, ls="--", mutation_scale=11)

    # Divider line
    ax.plot([0.18, 9.82], [3.14, 3.14], color=BORDER, lw=1.0, ls=":")

    # Section 2 banner: Four Reader Tracks
    ax.text(
        0.18,
        2.88,
        _t(lang, "二、四类读者的推荐学习路线（对齐上方关卡）", "2. Recommended Study Tracks for Four Reader Profiles"),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="center",
    )

    tracks = [
        (
            2.16,
            BLUE,
            TINT_BLUE,
            _t(lang, "零基础 / 周末速通", "Beginner / Weekend"),
            _t(lang, "约 6 小时", "~6 hours"),
            [(0.18, 1.78, _t(lang, "前哨 + 1A $\\to$ 场景与直觉", "Quickstart + 1A $\\to$ Intuition"))],
            _t(lang, "跳过矩阵推导，建立多麦物理直觉", "Skip heavy matrices; build clear intuition"),
        ),
        (
            1.48,
            GREEN,
            TINT_GREEN,
            _t(lang, "算法研读主线", "Algorithm Researcher"),
            _t(lang, "4–8 周", "4–8 weeks"),
            [
                (0.18, 7.12, _t(lang, "1A $\\to$ 1B $\\to$ 2A/2B/2C 全主干精读", "1A $\\to$ 1B $\\to$ 2A/2B/2C Core Pipeline")),
                (7.86, 1.96, _t(lang, "按课题查关卡 3", "Gate 3 on demand")),
            ],
            "",
        ),
        (
            0.80,
            AMBER,
            TINT_AMBER,
            _t(lang, "嵌入式 / 音频工程", "Embedded / DSP Eng."),
            _t(lang, "3–4 周", "3–4 weeks"),
            [
                (0.18, 5.75, _t(lang, "前哨 + 1A/1B + 2A/2B $\\to$ DOA · 波束 · AEC · 校准 · 实时流", "Quickstart + 1A/1B + 2A/2B $\\to$ DOA · BF · AEC · Calib · DSP")),
            ],
            _t(lang, "直奔定点、低延迟与排障表", "Focus on latency, fixed-point & debug"),
        ),
        (
            0.12,
            PURPLE,
            TINT_PURPLE,
            _t(lang, "系统架构 / 选型决策", "System Architect"),
            _t(lang, "1–2 周", "1–2 weeks"),
            [
                (0.18, 3.88, _t(lang, "前哨 + 1A/1B $\\to$ 架构边界与选型指标", "Quickstart + 1A/1B $\\to$ Specs & Selection")),
                (7.86, 1.96, _t(lang, "分布式 / 可穿戴专题", "WASN / Wearables")),
            ],
            _t(lang, "抓系统验收与多端协同", "System KPIs & multi-device"),
        ),
    ]

    # Left label column occupies x=0.18..2.22; timeline occupies x=2.35..9.82
    for row_y, col, tint, role, dur, segs, note in tracks:
        row_h = 0.56
        # Left profile tag
        _draw_card(
            ax,
            0.18,
            row_y,
            2.12,
            row_h,
            f"{role}\n({dur})",
            fc=tint,
            ec=col,
            tc=INK,
            lw=1.15,
            radius=0.07,
            fontsize=8.3,
            fontweight="semibold",
            linespacing=1.18,
            zorder=3,
        )
        # Right track lane background
        _draw_card(
            ax,
            2.42,
            row_y,
            7.40,
            row_h,
            "",
            fc=AXES_BG,
            ec=GRID,
            lw=0.85,
            radius=0.07,
            zorder=2,
        )
        # Map relative gate spans into x = [2.48, 9.76]
        lane_x0, lane_w = 2.48, 7.28
        for idx_s, (sx, sw, stxt) in enumerate(segs):
            # Transform gate x in [0.18, 9.82] -> lane x in [2.48, 9.76]
            frac0 = (sx - 0.18) / (9.82 - 0.18)
            frac1 = (sx + sw - 0.18) / (9.82 - 0.18)
            bx = lane_x0 + frac0 * lane_w
            bw = max((frac1 - frac0) * lane_w, 1.80)
            if bx + bw > lane_x0 + lane_w:
                bx = lane_x0 + lane_w - bw
            is_opt = idx_s > 0
            _draw_card(
                ax,
                bx,
                row_y + 0.06,
                bw,
                row_h - 0.12,
                stxt,
                fc=col if not is_opt else tint,
                ec=col,
                tc="#FFFFFF" if not is_opt else col,
                lw=1.05,
                ls="--" if is_opt else "-",
                radius=0.06,
                fontsize=8.3,
                fontweight="semibold",
                zorder=4,
            )
        if note:
            # Place note in the open right gap of that lane
            last_sx, last_sw, _ = segs[0]
            frac_end = (last_sx + last_sw - 0.18) / (9.82 - 0.18)
            nx = lane_x0 + max(frac_end * lane_w, 1.85) + 0.14
            if len(segs) == 1:
                ax.text(
                    nx,
                    row_y + row_h / 2.0,
                    note,
                    fontsize=8.3,
                    color=MUTED,
                    ha="left",
                    va="center",
                    zorder=5,
                )
            else:
                # Middle gap between seg 0 and seg 1
                mid_x = 0.5 * (
                    (lane_x0 + frac_end * lane_w)
                    + (lane_x0 + ((segs[1][0] - 0.18) / (9.82 - 0.18)) * lane_w)
                )
                ax.text(
                    mid_x,
                    row_y + row_h / 2.0,
                    note,
                    fontsize=8.1,
                    color=MUTED,
                    ha="center",
                    va="center",
                    zorder=5,
                )

    return fig


# ---------------------------------------------------------------------------
# fig129: dB power/amplitude dual scale + 1/sqrt(M) noise averaging
# ---------------------------------------------------------------------------
def build_fig129(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.35), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.91, top=0.82, bottom=0.145, wspace=0.32)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分贝功率与幅度双刻度对照及多麦独立噪声收敛",
            "Power vs. Amplitude dB Scales and Uncorrelated Noise Averaging",
        ),
        y=0.96,
    )

    # --- Panel (a): 10 log10 vs 20 log10 dual ruler ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) 功率比 10 log₁₀ 与幅度比 20 log₁₀", "(a) Power 10 log₁₀ vs. Amplitude 20 log₁₀"),
        x=0.0,
        y=1.04,
    )
    ratios = np.logspace(-1, 2, 400)
    db_pow = 10.0 * np.log10(ratios)
    db_amp = 20.0 * np.log10(ratios)

    ax1.axhline(0.0, color=CHARCOAL, lw=0.9, ls=":", zorder=1)
    ax1.axvline(1.0, color=CHARCOAL, lw=0.9, ls=":", zorder=1)
    ax1.semilogx(
        ratios,
        db_amp,
        color=RED,
        ls="--",
        lw=2.0,
        label=_t(lang, "幅度比 20 log₁₀(A/A₀)", "Amplitude 20 log₁₀(A/A₀)"),
        zorder=3,
    )
    ax1.semilogx(
        ratios,
        db_pow,
        color=BLUE,
        ls="-",
        lw=2.1,
        label=_t(lang, "功率比 10 log₁₀(P/P₀)", "Power 10 log₁₀(P/P₀)"),
        zorder=4,
    )

    # Key benchmark markers at ratio = 0.5, 2, 10
    key_r = np.array([0.5, 2.0, 10.0])
    ax1.scatter(key_r, 10.0 * np.log10(key_r), color=BLUE, s=36, zorder=6)
    ax1.scatter(key_r, 20.0 * np.log10(key_r), color=RED, marker="s", s=34, zorder=6)

    # Vertical connector at ratio = 2 and ratio = 10
    ax1.plot([2.0, 2.0], [3.01, 6.02], color=AMBER, lw=1.6, zorder=5)
    ax1.plot([10.0, 10.0], [10.0, 20.0], color=AMBER, lw=1.6, zorder=5)

    add_callout_box(
        ax1,
        _t(lang, "2× 倍率：\n功率 +3.01 dB\n幅度 +6.02 dB", "2× ratio:\nPower +3.01 dB\nAmp. +6.02 dB"),
        xy=(2.0, 6.02),
        xytext=(0.14, 12.5),
        color=AMBER,
        fontsize=8.5,
        rad=-0.16,
    )
    add_callout_box(
        ax1,
        _t(lang, "10× 倍率：\n功率 +10 dB / 幅度 +20 dB", "10× ratio:\n+10 dB pow / +20 dB amp"),
        xy=(10.0, 10.0),
        xytext=(3.2, -15.5),
        color=BLUE,
        fontsize=8.4,
        rad=0.14,
    )

    ax1.set_xlim(0.1, 100.0)
    ax1.set_ylim(-24.0, 44.0)
    ax1.set_xticks([0.1, 0.5, 1.0, 2.0, 10.0, 100.0])
    ax1.set_xticklabels(["0.1", "0.5", "1", "2", "10", "100"])
    ax1.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax1.set_xlabel(_t(lang, "线性比值 (P/P₀ 或 A/A₀)", "Linear ratio (P/P₀ or A/A₀)"))
    ax1.set_ylabel(_t(lang, "分贝值 (dB)", "Level (dB)"))
    ax1.legend(loc="upper left", fontsize=8.4, frameon=True)

    # --- Panel (b): 1/sqrt(M) noise RMS convergence & +3/+6/+9/+12 dB ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 独立噪声 1/√M 收敛与 SNR 增益", "(b) Noise 1/√M Decay & SNR Gain"),
        x=0.0,
        y=1.04,
    )
    m_cont = np.linspace(1.0, 16.0, 300)
    rms_cont = 1.0 / np.sqrt(m_cont)
    snr_cont = 10.0 * np.log10(m_cont)

    m_pts = np.array([1, 2, 4, 8, 16], dtype=np.float64)
    rms_pts = 1.0 / np.sqrt(m_pts)
    snr_pts = 10.0 * np.log10(m_pts)

    l1 = ax2.plot(
        m_cont,
        rms_cont,
        color=BLUE,
        lw=2.1,
        label=_t(lang, "输出噪声 RMS (1/√M)", "Noise RMS (1/√M)"),
        zorder=4,
    )
    ax2.scatter(m_pts, rms_pts, color=BLUE, s=40, zorder=6)

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["right"].set_color(GREEN)
    l2 = ax2_r.plot(
        m_cont,
        snr_cont,
        color=GREEN,
        ls="--",
        lw=2.0,
        label=_t(lang, "SNR 增益 10 log₁₀ M", "SNR gain 10 log₁₀ M"),
        zorder=3,
    )
    ax2_r.scatter(m_pts, snr_pts, color=GREEN, marker="s", s=36, zorder=6)

    # Annotate M = 2, 4, 8, 16 clearly without overlap
    offsets = {
        2: (0.4, -1.65),
        4: (0.4, -1.75),
        8: (-0.3, -1.85),
        16: (-2.7, -1.95),
    }
    for mv, sv in zip(m_pts[1:], snr_pts[1:]):
        dx, dy = offsets[int(mv)]
        ax2_r.text(
            mv + dx,
            sv + dy,
            f"M={int(mv)}\n+{sv:.0f} dB",
            fontsize=8.3,
            fontweight="semibold",
            color=GREEN,
            ha="left" if mv < 16 else "center",
            va="top",
            bbox=dict(boxstyle="round,pad=0.16", facecolor=TINT_GREEN, edgecolor=GREEN, lw=0.7),
            zorder=7,
        )

    ax2.set_xlim(0.6, 16.8)
    ax2.set_ylim(0.0, 1.12)
    ax2_r.set_ylim(0.0, 14.0)
    ax2.set_xticks([1, 2, 4, 8, 12, 16])
    ax2.set_xlabel(_t(lang, "麦克风数量 M", "Number of microphones M"))
    ax2.set_ylabel(_t(lang, "归一化噪声均方根 (RMS)", "Normalized noise RMS"), color=BLUE)
    ax2_r.set_ylabel(_t(lang, "理想 SNR 增益 (dB)", "Ideal SNR gain (dB)"), color=GREEN)
    ax2.tick_params(axis="y", colors=BLUE)
    ax2_r.tick_params(axis="y", colors=GREEN)

    lines = l1 + l2
    labels = [ln.get_label() for ln in lines]
    ax2.legend(lines, labels, loc="upper center", bbox_to_anchor=(0.54, 0.99), fontsize=8.4, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig130: STFT sliding window COLA + Window mainlobe/sidelobe tradeoff
# ---------------------------------------------------------------------------
def build_fig130(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.35), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.145, wspace=0.25)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "STFT 滑窗重叠相加（COLA）与窗函数主瓣—旁瓣权衡",
            "STFT Overlap-Add (COLA) and Window Mainlobe–Sidelobe Trade-off",
        ),
        y=0.96,
    )

    # --- Panel (a): 50% overlap Hann COLA ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) 50% 重叠 Hann 窗满足 COLA", "(a) 50%-Overlap Hann Satisfying COLA"),
        x=0.0,
        y=1.04,
    )
    N = 64
    H = N // 2
    n_frames = 5
    total_len = (n_frames - 1) * H + N
    t_idx = np.arange(total_len)
    # Periodic Hann window satisfies exact COLA at H = N/2
    w_hann = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(N) / N))
    w_sum = np.zeros(total_len)

    frame_colors = [BLUE, AMBER, PURPLE, BLUE, AMBER]
    for l_idx in range(n_frames):
        s0 = l_idx * H
        frame_sig = np.zeros(total_len)
        frame_sig[s0 : s0 + N] = w_hann
        w_sum += frame_sig
        ax1.fill_between(
            t_idx[s0 : s0 + N],
            0.0,
            w_hann,
            color=frame_colors[l_idx],
            alpha=0.12,
            zorder=2,
        )
        ax1.plot(
            t_idx[s0 : s0 + N],
            w_hann,
            color=frame_colors[l_idx],
            lw=1.45,
            ls="-" if l_idx % 2 == 0 else "--",
            zorder=3,
        )

    ax1.plot(
        t_idx,
        w_sum,
        color=GREEN,
        lw=2.3,
        label=_t(lang, "重叠总和 ∑w[n−ℓH] = 1", "Overlap sum ∑w[n−ℓH] = 1"),
        zorder=5,
    )
    ax1.axvspan(H, total_len - H, color=TINT_GREEN, alpha=0.45, zorder=0)

    # Frame N and hop H brackets
    _draw_arrow(ax1, (H, 1.15), (H + N, 1.15), color=BLUE, lw=1.2, arrowstyle="<->", mutation_scale=9)
    ax1.text(H + N / 2.0, 1.19, _t(lang, "窗长 N", "Frame N"), fontsize=8.8, color=BLUE, ha="center", va="bottom")
    _draw_arrow(ax1, (2 * H, 0.56), (3 * H, 0.56), color=RED, lw=1.3, arrowstyle="<->", mutation_scale=9)
    ax1.text(
        2.5 * H,
        0.61,
        _t(lang, "帧移 H=N/2", "Hop H=N/2"),
        fontsize=8.6,
        color=RED,
        ha="center",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.16", facecolor=PAPER_BG, edgecolor="none", alpha=0.94),
        zorder=6,
    )

    ax1.text(
        total_len / 2.0,
        0.13,
        _t(lang, "稳态重构区（零幅值波动）", "Exact COLA interior (flat = 1.0)"),
        fontsize=8.5,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor=PAPER_BG, edgecolor=GREEN, lw=0.8),
        zorder=6,
    )
    ax1.set_xlim(0, total_len - 1)
    ax1.set_ylim(0.0, 1.36)
    ax1.set_xticks([0, H, 2 * H, 3 * H, 4 * H, 5 * H])
    ax1.set_xticklabels(["0", "H", "2H", "3H", "4H", "5H"])
    ax1.set_xlabel(_t(lang, "时间轴（以帧移 H 为步进）", "Time index (in hops H)"))
    ax1.set_ylabel(_t(lang, "窗权重幅度", "Window amplitude"))
    ax1.legend(loc="upper right", fontsize=8.3, frameon=True)

    # --- Panel (b): Frequency responses of 4 windows ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 四类窗函数频谱主瓣与旁瓣", "(b) Window Mainlobe & Sidelobe Spectra"),
        x=0.0,
        y=1.04,
    )
    n_win = 64
    n_fft = 4096
    n_arr = np.arange(n_win)
    windows = [
        (_t(lang, "矩形窗 (-13 dB)", "Rect (-13 dB)"), np.ones(n_win), RED, ":"),
        ("Hann (-31 dB)", 0.5 - 0.5 * np.cos(2.0 * np.pi * n_arr / n_win), BLUE, "-"),
        ("Hamming (-43 dB)", 0.54 - 0.46 * np.cos(2.0 * np.pi * n_arr / n_win), AMBER, "--"),
        ("Blackman (-58 dB)", 0.42 - 0.5 * np.cos(2.0 * np.pi * n_arr / n_win) + 0.08 * np.cos(4.0 * np.pi * n_arr / n_win), PURPLE, "-."),
    ]
    bin_axis = np.fft.rfftfreq(n_fft, d=1.0) * n_win  # in DFT bins (cycles / window)
    keep = bin_axis <= 10.0

    for label, win, col, ls in windows:
        W = np.abs(np.fft.rfft(win, n_fft))
        W_db = 20.0 * np.log10(np.maximum(W / W[0], 1e-6))
        ax2.plot(bin_axis[keep], W_db[keep], color=col, ls=ls, lw=1.75, label=label)

    add_callout_box(
        ax2,
        _t(lang, "主瓣窄 → 频率分辨高\n旁瓣高 → 频谱泄漏重", "Narrow mainlobe: sharp freq.\nHigh sidelobe: strong leakage"),
        xy=(1.45, -13.3),
        xytext=(2.35, 11.5),
        color=RED,
        fontsize=8.2,
        rad=0.16,
    )
    ax2.set_xlim(0.0, 10.0)
    ax2.set_ylim(-86.0, 26.0)
    ax2.set_xlabel(_t(lang, "归一化频偏（DFT 频点间隔 Δf = fs/N）", "Normalized freq. offset (bins Δf = fs/N)"))
    ax2.set_ylabel(_t(lang, "归一化幅度响应 (dB)", "Normalized magnitude (dB)"))
    ax2.legend(loc="upper right", fontsize=8.0, frameon=True, framealpha=0.96)
    return fig


# ---------------------------------------------------------------------------
# fig131: Hermitian covariance ellipse & pre-whitening geometry
# ---------------------------------------------------------------------------
def build_fig131(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.95), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.065, right=0.98, top=0.77, bottom=0.155, wspace=0.33)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "厄米协方差椭圆与 Cholesky / $\\mathbf{R}^{-1/2}$ 预白化几何变换",
            "Hermitian Covariance Ellipse and $\\mathbf{R}^{-1/2}$ Pre-Whitening Geometry",
        ),
        y=0.96,
    )

    # Construct 2D covariance R = U Lambda U^T
    phi = math.radians(34.0)
    U = np.array([[math.cos(phi), -math.sin(phi)], [math.sin(phi), math.cos(phi)]])
    lam = np.array([3.6, 0.45])
    sqrt_lam = np.sqrt(lam)
    R_half = U @ np.diag(sqrt_lam) @ U.T
    R_inv_half = U @ np.diag(1.0 / sqrt_lam) @ U.T

    rng = np.random.default_rng(7)
    z_white = rng.standard_normal((2, 240))
    x_corr = R_half @ z_white
    x_rot = U.T @ x_corr  # aligned with eigen-axes
    x_wh = R_inv_half @ x_corr  # isotropic unit circle

    # Unit circle contour
    ang = np.linspace(0.0, 2.0 * np.pi, 240)
    circ = np.vstack([np.cos(ang), np.sin(ang)])

    # Steering / target vector a in original space
    a_orig = np.array([1.25, 1.35])
    a_rot = U.T @ a_orig
    a_wh = R_inv_half @ a_orig

    titles = [
        _t(lang, "01 原始相关噪声场", "01 Correlated Field"),
        _t(lang, "02 特征旋转 $\\mathbf{U}^H\\vec{x}$", "02 Eigen-Rotation $\\mathbf{U}^H\\vec{x}$"),
        _t(lang, "03 预白化 $\\mathbf{R}^{-1/2}\\vec{x}$", "03 Whitened $\\mathbf{R}^{-1/2}\\vec{x}$"),
    ]
    xlabels = [
        _t(lang, "通道 1 ($x_1$)", "Channel 1 ($x_1$)"),
        _t(lang, "主轴 1 ($\\vec{u}_1^H\\vec{x}$)", "Axis 1 ($\\vec{u}_1^H\\vec{x}$)"),
        _t(lang, "白化轴 1 ($\\tilde{x}_1$)", "Whitened 1 ($\\tilde{x}_1$)"),
    ]
    ylabels = [
        _t(lang, "通道 2 ($x_2$)", "Channel 2 ($x_2$)"),
        _t(lang, "主轴 2 ($\\vec{u}_2^H\\vec{x}$)", "Axis 2 ($\\vec{u}_2^H\\vec{x}$)"),
        _t(lang, "白化轴 2 ($\\tilde{x}_2$)", "Whitened 2 ($\\tilde{x}_2$)"),
    ]
    clouds = [x_corr, x_rot, x_wh]
    ell_mats = [R_half, np.diag(sqrt_lam), np.eye(2)]
    a_vecs = [a_orig, a_rot, a_wh]
    badge_cols = [RED, AMBER, GREEN]

    for idx, ax in enumerate(axes):
        _style_axis_clean(ax)
        ax.set_aspect("equal")
        ax.set_xlim(-4.3, 4.3)
        ax.set_ylim(-4.3, 4.3)
        ax.axhline(0.0, color=BORDER, lw=0.9, zorder=1)
        ax.axvline(0.0, color=BORDER, lw=0.9, zorder=1)

        pts = clouds[idx]
        ax.scatter(pts[0], pts[1], s=8, color=BLUE, alpha=0.28, edgecolors="none", zorder=2)

        M_e = ell_mats[idx]
        for scale, ls_e, lw_e in ((1.0, "-", 1.9), (2.0, "--", 1.2)):
            e_xy = M_e @ (scale * circ)
            ax.plot(e_xy[0], e_xy[1], color=BLUE if idx < 2 else GREEN, ls=ls_e, lw=lw_e, zorder=4)

        # Principal axis arrows
        if idx == 0:
            v1 = sqrt_lam[0] * U[:, 0]
            v2 = sqrt_lam[1] * U[:, 1]
            _draw_arrow(ax, (0.0, 0.0), (float(v1[0]), float(v1[1])), color=RED, lw=1.9, mutation_scale=11, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (float(v2[0]), float(v2[1])), color=PURPLE, lw=1.9, mutation_scale=11, zorder=6)
            ax.text(v1[0] + 0.12, v1[1] - 0.15, "√λ₁ u₁", fontsize=8.8, fontweight="semibold", color=RED, ha="left", va="top")
            ax.text(v2[0] - 0.10, v2[1] + 0.15, "√λ₂ u₂", fontsize=8.8, fontweight="semibold", color=PURPLE, ha="right", va="bottom")
        elif idx == 1:
            _draw_arrow(ax, (0.0, 0.0), (float(sqrt_lam[0]), 0.0), color=RED, lw=1.9, mutation_scale=11, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (0.0, float(sqrt_lam[1])), color=PURPLE, lw=1.9, mutation_scale=11, zorder=6)
            ax.text(sqrt_lam[0] + 0.10, -0.45, "√λ₁", fontsize=8.8, fontweight="semibold", color=RED, ha="left", va="top")
            ax.text(-0.22, sqrt_lam[1] + 0.15, "√λ₂", fontsize=8.8, fontweight="semibold", color=PURPLE, ha="right", va="bottom")
        else:
            _draw_arrow(ax, (0.0, 0.0), (1.0, 0.0), color=GREEN, lw=1.8, mutation_scale=10, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (0.0, 1.0), color=GREEN, lw=1.8, mutation_scale=10, zorder=6)
            ax.text(
                0.0,
                -3.55,
                _t(lang, "协方差变为单位圆 $\\tilde{\\mathbf{R}} = \\mathbf{I}$", "Unit circle: $\\tilde{\\mathbf{R}} = \\mathbf{I}$"),
                fontsize=8.4,
                fontweight="semibold",
                color=GREEN,
                ha="center",
                bbox=dict(boxstyle="round,pad=0.2", facecolor=TINT_GREEN, edgecolor=GREEN, lw=0.8),
                zorder=7,
            )

        # Target vector a
        av = a_vecs[idx]
        # Scale target arrow gently for panel 2 so it fits cleanly inside [-4, 4]
        av_draw = av if idx < 2 else av * 1.4
        _draw_arrow(ax, (0.0, 0.0), (float(av_draw[0]), float(av_draw[1])), color=AMBER, lw=2.0, mutation_scale=12, zorder=7)
        lbl_a = "$\\vec{a}$" if idx == 0 else ("$\\mathbf{U}^H\\vec{a}$" if idx == 1 else "$\\mathbf{R}^{-1/2}\\vec{a}$")
        ax.text(
            av_draw[0] + 0.10,
            av_draw[1] + 0.15,
            lbl_a,
            fontsize=8.8,
            fontweight="bold",
            color=AMBER,
            ha="left" if av_draw[0] >= 0 else "right",
            va="bottom",
            zorder=8,
        )

        ax.set_title(titles[idx], fontsize=10.2, fontweight="semibold", color=badge_cols[idx], pad=10)
        ax.set_xlabel(xlabels[idx], fontsize=9.3)
        ax.set_ylabel(ylabels[idx], fontsize=9.3, labelpad=2.0)
        ax.set_xticks([-4, -2, 0, 2, 4])
        ax.set_yticks([-4, -2, 0, 2, 4])

    # Inter-panel transform badges placed cleanly above the gutter between panel titles
    for x_mid, lbl in ((0.352, "$\\mathbf{U}^H \\to$"), (0.678, "$\\mathbf{\\Lambda}^{-1/2} \\to$")):
        fig.text(
            x_mid,
            0.845,
            lbl,
            fontsize=9.2,
            fontweight="semibold",
            color=CHARCOAL,
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.20", facecolor=TINT_NEUTRAL, edgecolor=BORDER, lw=0.85),
        )

    return fig


# ---------------------------------------------------------------------------
# fig132: Gauss-Newton overshoot vs Levenberg-Marquardt damping trajectory
# ---------------------------------------------------------------------------
def build_fig132(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.4), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.145, wspace=0.28)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "非线性最小二乘：高斯–牛顿过冲与 Levenberg–Marquardt 阻尼轨迹",
            "Nonlinear Least Squares: Gauss–Newton Overshoot vs. LM Damping",
        ),
        y=0.96,
    )

    # Rosenbrock-type curved residual: r1 = 1 - x, r2 = 2.8 * (y - x^2)
    beta = 2.8

    def _res_jac(pt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        x, y = float(pt[0]), float(pt[1])
        r = np.array([1.0 - x, beta * (y - x * x)])
        J = np.array([[-1.0, 0.0], [-2.0 * beta * x, beta]])
        return r, J

    def _cost(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        return 0.5 * ((1.0 - X) ** 2 + (beta * (Y - X * X)) ** 2)

    # Panel (a): Contour map + GN vs LM trajectories
    _style_axis_clean(ax1, grid=False)
    add_panel_label(
        ax1,
        _t(lang, "(a) 弯曲谷地中的迭代轨迹对比", "(a) Trajectories on Curved Valley"),
        x=0.0,
        y=1.04,
    )
    gx = np.linspace(-1.05, 1.45, 220)
    gy = np.linspace(-1.35, 1.85, 220)
    XX, YY = np.meshgrid(gx, gy)
    ZZ = _cost(XX, YY)
    levels = [0.03, 0.12, 0.35, 0.9, 2.2, 5.0, 10.0, 22.0]
    ax1.contour(XX, YY, ZZ, levels=levels, colors=BORDER, linewidths=0.95, zorder=1)
    ax1.contourf(XX, YY, np.log10(ZZ + 0.02), levels=10, cmap="Greys", alpha=0.14, zorder=0)

    # Start point p0 = (-0.42, 0.80) so GN overshoot lands cleanly inside y = -1.03!
    p0 = np.array([-0.42, 0.80])

    # Pure Gauss-Newton step (showing large overshoot into high-cost region)
    gn_pts = [p0.copy()]
    p = p0.copy()
    for _ in range(2):
        r, J = _res_jac(p)
        step = -np.linalg.solve(J.T @ J, J.T @ r)
        p = p + step
        gn_pts.append(p.copy())
    gn_pts = np.array(gn_pts)

    # Levenberg-Marquardt adaptive damping trajectory
    lm_pts = [p0.copy()]
    p = p0.copy()
    lam = 6.0
    for _ in range(18):
        r, J = _res_jac(p)
        c_cur = 0.5 * float(r @ r)
        for _try in range(12):
            step = -np.linalg.solve(J.T @ J + lam * np.eye(2), J.T @ r)
            p_new = p + step
            r_new, _ = _res_jac(p_new)
            c_new = 0.5 * float(r_new @ r_new)
            if c_new < c_cur:
                p = p_new
                lam = max(lam * 0.45, 1e-3)
                break
            lam *= 2.5
        lm_pts.append(p.copy())
        if np.linalg.norm(p - np.array([1.0, 1.0])) < 0.02:
            break
    lm_pts = np.array(lm_pts)

    # Plot trajectories
    ax1.plot(
        gn_pts[:2, 0],
        gn_pts[:2, 1],
        color=RED,
        ls="--",
        lw=2.0,
        marker="x",
        markersize=7,
        label=_t(lang, "高斯–牛顿 (λ=0，首步过冲)", "Gauss–Newton (λ=0, overshoot)"),
        zorder=5,
    )
    ax1.plot(
        lm_pts[:, 0],
        lm_pts[:, 1],
        color=GREEN,
        ls="-",
        lw=2.1,
        marker="o",
        markersize=4.2,
        label=_t(lang, "LM 阻尼迭代 (λ>0)", "LM damped path (λ>0)"),
        zorder=6,
    )
    ax1.scatter([p0[0]], [p0[1]], color=CHARCOAL, s=46, zorder=7)
    ax1.scatter([1.0], [1.0], color=BLUE, marker="*", s=110, edgecolor=INK, lw=0.7, zorder=8)

    # Trust region circle around p0
    tr_r = 0.42
    ax1.add_patch(
        Circle(
            (float(p0[0]), float(p0[1])),
            tr_r,
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            ls=":",
            lw=1.3,
            alpha=0.55,
            zorder=2,
        )
    )
    ax1.text(p0[0] - 0.54, p0[1] + 0.47, _t(lang, "起点 x₀ 与信任域", "Start x₀ & trust region"), fontsize=8.3, color=CHARCOAL, ha="left")
    ax1.text(1.04, 1.12, _t(lang, "最优点 x*", "Optimum x*"), fontsize=8.6, fontweight="semibold", color=BLUE, ha="left")

    add_callout_box(
        ax1,
        _t(lang, "纯线性化跳过弯谷\n代价不降反升", "Linear step jumps\nout of valley"),
        xy=(float(gn_pts[1, 0]), float(gn_pts[1, 1])),
        xytext=(-0.88, -1.02),
        color=RED,
        fontsize=8.2,
        rad=0.14,
    )

    ax1.set_xlim(-1.05, 1.45)
    ax1.set_ylim(-1.35, 1.85)
    ax1.set_xlabel(_t(lang, "参数 θ₁", "Parameter θ₁"))
    ax1.set_ylabel(_t(lang, "参数 θ₂", "Parameter θ₂"))
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True)

    # --- Panel (b): LM step interpolation curve as lambda varies at p0 ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 阻尼 $\\lambda$ 插值：牛顿步 $\\to$ 最速下降", "(b) Damping $\\lambda$ Path: GN $\\to$ Steepest Descent"),
        x=0.0,
        y=1.04,
    )
    # Pick a clean illustrative point where GN and steepest descent differ clearly in angle
    p_demo = np.array([-0.55, 0.72])
    r0, J0 = _res_jac(p_demo)
    H0 = J0.T @ J0
    g0 = J0.T @ r0
    lam_grid = np.concatenate(([0.0], np.logspace(-2, 3.0, 200)))
    steps = np.array([-np.linalg.solve(H0 + lv * np.eye(2), g0) for lv in lam_grid])

    gn_step = steps[0]
    sd_dir = -g0 / np.linalg.norm(g0)

    for r_tr in (0.75, 1.35):
        ax2.add_patch(
            Circle((0.0, 0.0), r_tr, facecolor="none", edgecolor=BORDER, ls=":", lw=1.0, zorder=1)
        )

    ax2.plot(
        steps[:, 0],
        steps[:, 1],
        color=BLUE,
        lw=2.3,
        label=_t(lang, "LM 步长轨迹 Δθ(λ)", "LM step locus Δθ(λ)"),
        zorder=4,
    )
    sample_lams = [0.0, 0.6, 3.0, 18.0]
    sample_cols = [RED, AMBER, GREEN, PURPLE]
    for lv, sc in zip(sample_lams, sample_cols):
        sv = -np.linalg.solve(H0 + lv * np.eye(2), g0)
        ax2.scatter([sv[0]], [sv[1]], color=sc, s=46, edgecolor=INK, lw=0.7, zorder=6)

    _draw_arrow(ax2, (0.0, 0.0), (float(gn_step[0]), float(gn_step[1])), color=RED, lw=1.6, ls="--", mutation_scale=11, zorder=5)
    sd_vis = sd_dir * 0.90
    _draw_arrow(ax2, (0.0, 0.0), (float(sd_vis[0]), float(sd_vis[1])), color=PURPLE, lw=1.6, ls="-.", mutation_scale=11, zorder=5)
    s_mid = -np.linalg.solve(H0 + 1.2 * np.eye(2), g0)
    _draw_arrow(ax2, (0.0, 0.0), (float(s_mid[0]), float(s_mid[1])), color=GREEN, lw=1.8, mutation_scale=11, zorder=5)

    add_callout_box(
        ax2,
        _t(lang, "λ = 0 (高斯–牛顿步)", "λ = 0 (GN step)"),
        xy=(float(gn_step[0]), float(gn_step[1])),
        xytext=(0.55, -2.18),
        color=RED,
        fontsize=8.2,
        rad=0.14,
    )
    add_callout_box(
        ax2,
        _t(lang, "$\\lambda \\to \\infty$\n(最速下降方向 −g)", "$\\lambda \\to \\infty$\n(Steepest descent −g)"),
        xy=(float(sd_vis[0]), float(sd_vis[1])),
        xytext=(-0.86, -1.55),
        color=PURPLE,
        fontsize=8.1,
        rad=-0.16,
    )
    add_callout_box(
        ax2,
        _t(lang, "适中 λ\n(信任域内平滑折中)", "Moderate λ\n(inside trust region)"),
        xy=(float(s_mid[0]), float(s_mid[1])),
        xytext=(0.48, -0.55),
        color=GREEN,
        fontsize=8.1,
        rad=0.14,
    )

    ax2.axhline(0.0, color=BORDER, lw=0.8, zorder=1)
    ax2.axvline(0.0, color=BORDER, lw=0.8, zorder=1)
    ax2.set_xlim(-0.95, 1.85)
    ax2.set_ylim(-2.45, 0.45)
    ax2.set_xlabel(_t(lang, "参数更新步 Δθ₁", "Update step Δθ₁"))
    ax2.set_ylabel(_t(lang, "参数更新步 Δθ₂", "Update step Δθ₂"))
    ax2.legend(loc="upper right", fontsize=8.2, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig133: 3D spherical sinc vs 2D cylindrical J0 diffuse coherence
# ---------------------------------------------------------------------------
def build_fig133(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.35), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.145, wspace=0.26)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "三维球面 sinc 与二维圆柱 J₀ 弥散场空间相干对比",
            "3D Spherical sinc vs. 2D Cylindrical J₀ Diffuse Spatial Coherence",
        ),
        y=0.96,
    )

    c_spd = 343.0
    d_m = 0.04
    f0_3d = c_spd / (2.0 * d_m)  # 4287.5 Hz
    f0_2d = 2.4048255577 * c_spd / (2.0 * np.pi * d_m)  # ~3282.1 Hz

    # --- Panel (a): Coherence curves ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) 空间相干曲线（d = 4 cm, c = 343 m/s）", "(a) Spatial Coherence (d = 4 cm, c = 343 m/s)"),
        x=0.0,
        y=1.04,
    )
    f_hz = np.linspace(0.0, 8000.0, 600)
    kd = 2.0 * np.pi * f_hz * d_m / c_spd
    gamma_3d = np.sinc(2.0 * f_hz * d_m / c_spd)  # numpy sinc(x) = sin(pi x)/(pi x)
    gamma_2d = _bessel_j0(kd)

    # Low-frequency strongly correlated region (f <= 1800 Hz where sinc > 0.7)
    ax1.axvspan(0.0, 1800.0, color=TINT_AMBER, alpha=0.65, zorder=0)
    ax1.axhline(0.0, color=CHARCOAL, lw=0.9, zorder=1)
    ax1.plot(
        f_hz / 1000.0,
        gamma_3d,
        color=BLUE,
        lw=2.2,
        ls="-",
        label=_t(lang, "3D 球面弥散场 sinc(2fd/c)", "3D Spherical sinc(2fd/c)"),
        zorder=4,
    )
    ax1.plot(
        f_hz / 1000.0,
        gamma_2d,
        color=RED,
        lw=2.0,
        ls="--",
        label=_t(lang, "2D 圆柱弥散场 J₀(2πfd/c)", "2D Cylindrical J₀(2πfd/c)"),
        zorder=4,
    )

    ax1.scatter([f0_3d / 1000.0], [0.0], color=BLUE, s=46, zorder=6)
    ax1.scatter([f0_2d / 1000.0], [0.0], color=RED, marker="s", s=40, zorder=6)

    ax1.text(
        0.92,
        0.22,
        _t(lang, "低频强相关区\n(DSB 降噪受限)", "Low-freq. high\ncoherence zone"),
        fontsize=8.3,
        fontweight="semibold",
        color=AMBER,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.2", facecolor=PAPER_BG, edgecolor=AMBER, lw=0.8),
        zorder=6,
    )
    add_callout_box(
        ax1,
        _t(lang, "3D 首过零点\nf₀ = c/(2d) = 4288 Hz", "3D 1st zero\nf₀ = c/(2d) = 4288 Hz"),
        xy=(f0_3d / 1000.0, 0.0),
        xytext=(4.65, 0.42),
        color=BLUE,
        fontsize=8.4,
        rad=-0.16,
    )
    add_callout_box(
        ax1,
        _t(lang, "2D 首过零 ≈ 3282 Hz", "2D 1st zero ≈ 3282 Hz"),
        xy=(f0_2d / 1000.0, 0.0),
        xytext=(1.75, -0.46),
        color=RED,
        fontsize=8.3,
        rad=0.14,
    )

    ax1.set_xlim(0.0, 8.0)
    ax1.set_ylim(-0.56, 1.12)
    ax1.set_xlabel(_t(lang, "频率 f (kHz)", "Frequency f (kHz)"))
    ax1.set_ylabel(_t(lang, "空间相干系数 Γ(f)", "Spatial coherence Γ(f)"))
    ax1.legend(loc="upper right", fontsize=8.3, frameon=True)

    # --- Panel (b): Delay distribution p(tau) explaining why FT gives sinc vs J0 ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 为什么是 sinc 与 J₀？到达时延分布对比", "(b) Why sinc vs. J₀? Projected Delay PDF"),
        x=0.0,
        y=1.04,
    )
    u = np.linspace(-0.985, 0.985, 400)  # normalized delay tau / (d/c) = cos(alpha)
    pdf_3d = np.full_like(u, 0.5)
    pdf_2d = 1.0 / (np.pi * np.sqrt(1.0 - u * u))

    ax2.fill_between(u, 0.0, pdf_3d, color=TINT_BLUE, alpha=0.65, zorder=1)
    ax2.plot(
        [-1.0, -1.0, 1.0, 1.0],
        [0.0, 0.5, 0.5, 0.0],
        color=BLUE,
        lw=2.2,
        label=_t(lang, "3D 球面：均匀盒函数 $\\to$ FT 为 sinc", "3D Sphere: Uniform box $\\to$ FT is sinc"),
        zorder=4,
    )
    ax2.plot(
        u,
        pdf_2d,
        color=RED,
        ls="--",
        lw=2.0,
        label=_t(lang, "2D 平面：U 形分布 $\\to$ FT 为 J₀", "2D Plane: U-shaped PDF $\\to$ FT is J₀"),
        zorder=4,
    )

    add_callout_box(
        ax2,
        _t(lang, "2D 声波集中在平面内\n端射大时延权重更高\n$\\to$ 更早去相关", "2D energy lies in-plane:\nmore endfire large lags\n$\\to$ faster decorrelation"),
        xy=(0.90, 0.73),
        xytext=(-0.86, 1.30),
        color=RED,
        fontsize=8.3,
        rad=-0.16,
    )

    ax2.set_xlim(-1.12, 1.12)
    ax2.set_ylim(0.0, 2.05)
    ax2.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax2.set_xticklabels(["−d/c", "−d/2c", "0", "+d/2c", "+d/c"])
    ax2.set_xlabel(_t(lang, "两麦投影到达时差 τ", "Projected inter-mic delay τ"))
    ax2.set_ylabel(_t(lang, "归一化概率密度 p(τ)", "Normalized PDF p(τ)"))
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, 0.99), fontsize=8.1, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig134: Speech bands, MEMS 1/f+thermal noise PSD, and A-weighting blind zone
# ---------------------------------------------------------------------------
def build_fig134(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.4), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.145, wspace=0.25)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "人声语音频带、硅麦 1/f 底噪谱与 A 计权低频衰减盲区",
            "Speech Bands, MEMS 1/f Self-Noise, and A-Weighting Low-Freq Blind Zone",
        ),
        y=0.96,
    )

    f = np.logspace(np.log10(20.0), np.log10(16000.0), 500)
    a_db = _a_weighting_db(f)

    # --- Panel (a): Speech bands & MEMS self-noise PSD ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) 语音频带与硅麦自噪声功率谱", "(a) Speech Bands & MEMS Self-Noise PSD"),
        x=0.0,
        y=1.04,
    )
    # Shaded speech regions
    ax1.axvspan(85.0, 255.0, color=TINT_AMBER, alpha=0.80, zorder=0)
    ax1.axvspan(300.0, 3400.0, color=TINT_BLUE, alpha=0.65, zorder=0)
    ax1.axvspan(2000.0, 6000.0, color=TINT_PURPLE, alpha=0.35, zorder=0)

    # Stylized long-term average speech spectrum (LTASS, dB SPL/Hz relative)
    ltass = (
        42.0
        - 18.0 * np.exp(-((np.log10(f) - np.log10(60.0)) / 0.25) ** 2)
        + 10.0 * np.exp(-((np.log10(f) - np.log10(480.0)) / 0.35) ** 2)
        - 16.0 * np.maximum(0.0, np.log10(f / 600.0)) ** 1.35
    )
    # Typical MEMS self-noise: 1/f flicker corner at 350 Hz + broadband thermal floor
    f_corner = 350.0
    mems_psd = -8.0 + 10.0 * np.log10(1.0 + f_corner / f)
    mems_a_psd = mems_psd + a_db

    ax1.semilogx(f, ltass, color=BLUE, lw=2.0, label=_t(lang, "人声长时平均谱", "Speech envelope"), zorder=4)
    ax1.semilogx(f, mems_psd, color=RED, lw=2.1, ls="-", label=_t(lang, "硅麦未计权底噪 (1/f+热噪)", "Unweighted MEMS (1/f+thermal)"), zorder=5)
    ax1.semilogx(f, mems_a_psd, color=GREEN, lw=1.85, ls="--", label=_t(lang, "A 计权后表观底噪", "A-weighted apparent noise"), zorder=5)

    # Band labels at top
    ax1.text(145.0, 56.0, _t(lang, "基频 F₀", "F₀"), fontsize=8.3, fontweight="semibold", color=AMBER, ha="center")
    ax1.text(850.0, 56.0, _t(lang, "元音共振峰", "Formants"), fontsize=8.3, fontweight="semibold", color=BLUE, ha="center")
    ax1.text(4400.0, 56.0, _t(lang, "清辅音\n2–6 kHz", "Fricatives\n2–6 kHz"), fontsize=8.1, fontweight="semibold", color=PURPLE, ha="center", va="top")

    ax1.fill_between(f, mems_a_psd, mems_psd, where=(f < 500.0), color=TINT_RED, alpha=0.8, zorder=2)
    ax1.text(
        48.0,
        -25.0,
        _t(lang, "被 dBA 掩盖的\n低频底噪", "Low-freq noise\nhidden by dBA"),
        fontsize=8.1,
        color=RED,
        fontweight="semibold",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.18", facecolor=PAPER_BG, edgecolor=RED, lw=0.75),
        zorder=6,
    )

    ax1.set_xlim(20.0, 16000.0)
    ax1.set_ylim(-42.0, 64.0)
    ax1.set_xticks([20, 50, 100, 300, 1000, 3000, 8000, 16000])
    ax1.set_xticklabels(["20", "50", "100", "300", "1k", "3k", "8k", "16k"])
    ax1.set_xlabel(_t(lang, "频率 f (Hz)", "Frequency f (Hz)"))
    ax1.set_ylabel(_t(lang, "相对功率谱密度 (dB/Hz)", "Relative PSD (dB/Hz)"))
    ax1.legend(loc="lower right", fontsize=7.9, frameon=True)

    # --- Panel (b): IEC 61672-1 A-weighting curve & low-freq attenuation blind zone ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) IEC 61672-1 A 计权曲线与低频盲区", "(b) IEC 61672-1 A-Weighting Blind Zone"),
        x=0.0,
        y=1.04,
    )
    ax2.axvspan(20.0, 200.0, color=TINT_RED, alpha=0.65, zorder=0)
    ax2.axhline(0.0, color=CHARCOAL, lw=0.9, ls=":", zorder=1)
    ax2.semilogx(f, a_db, color=GREEN, lw=2.3, label=_t(lang, "A 计权响应 A(f)", "A-weighting A(f)"), zorder=4)

    # Reference frequency points from ch01 table
    pts_f = np.array([50.0, 100.0, 200.0, 1000.0, 2500.0])
    pts_a = _a_weighting_db(pts_f)
    ax2.scatter(pts_f, pts_a, color=RED, s=42, zorder=6)

    ax2.annotate(
        "50 Hz: −30.3 dB",
        xy=(50.0, float(pts_a[0])),
        xytext=(150.0, -37.5),
        fontsize=8.4,
        fontweight="semibold",
        color=RED,
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, connectionstyle="arc3,rad=0.12"),
    )
    ax2.annotate(
        "100 Hz: −19.1 dB\n" + _t(lang, "(仅计入 1.2% 功率)", "(only 1.2% power)"),
        xy=(100.0, float(pts_a[1])),
        xytext=(420.0, -25.0),
        fontsize=8.3,
        fontweight="semibold",
        color=INK,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=TINT_RED, edgecolor=RED, lw=0.8),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, connectionstyle="arc3,rad=-0.12"),
    )
    ax2.text(
        1000.0,
        4.0,
        _t(lang, "1 kHz 基准 (0 dB)", "1 kHz ref (0 dB)"),
        fontsize=8.3,
        color=GREEN,
        fontweight="semibold",
        ha="center",
    )

    ax2.set_xlim(20.0, 16000.0)
    ax2.set_ylim(-48.0, 10.0)
    ax2.set_xticks([20, 50, 100, 200, 1000, 4000, 16000])
    ax2.set_xticklabels(["20", "50", "100", "200", "1k", "4k", "16k"])
    ax2.set_xlabel(_t(lang, "频率 f (Hz)", "Frequency f (Hz)"))
    ax2.set_ylabel(_t(lang, "A 计权相对增益 A(f) (dB)", "A-weighting gain A(f) (dB)"))
    ax2.legend(loc="lower right", fontsize=8.3, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig135: 4-mic coherent +6.02 dB gain + 3-way spatial gain taxonomy
# ---------------------------------------------------------------------------
def build_fig135(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.4, 4.45), dpi=DEFAULT_DPI)
    gs = GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.12, 1.0],
        left=0.075,
        right=0.975,
        top=0.82,
        bottom=0.14,
        wspace=0.24,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "四麦同相叠加的 +6.02 dB 机理与空间收益三分流",
            "Four-Mic Coherent +6.02 dB Mechanism and Three Spatial Gain Pillars",
        ),
        y=0.96,
    )

    # --- Panel (a): 4-mic coherent vs independent noise power accounting ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) 四麦求和与等权平均的功率账本", "(a) Four-Mic Sum vs. Average Power Budget"),
        x=0.0,
        y=1.04,
    )
    stages = [
        _t(lang, "单麦基准\n(M = 1)", "Single Mic\n(M = 1)"),
        _t(lang, "四路直接求和\n$z = \\sum x_m$", "Direct Sum\n$z = \\sum x_m$"),
        _t(lang, "四路等权平均\n$y = z / 4$", "Equal Avg.\n$y = z / 4$"),
    ]
    sig_pow = [1.0, 16.0, 1.0]
    noi_pow = [1.0, 4.0, 0.25]
    x = np.arange(len(stages))
    w = 0.34

    b_sig = ax1.bar(
        x - w / 2.0,
        sig_pow,
        width=w,
        color=BLUE,
        edgecolor=INK,
        lw=0.9,
        label=_t(lang, "目标语音功率（同相 4× 幅度）", "Target power (4× coherent amp)"),
        zorder=3,
    )
    b_noi = ax1.bar(
        x + w / 2.0,
        noi_pow,
        width=w,
        color=RED,
        edgecolor=INK,
        lw=0.9,
        hatch="//",
        label=_t(lang, "独立噪声功率（非相干 2× RMS）", "Noise power (2× indep. RMS)"),
        zorder=3,
    )

    sig_lbls = ["1×", "16×", "1×"]
    noi_lbls = ["1×", "4×", "0.25×"]
    for bar, lbl in zip(b_sig, sig_lbls):
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.4,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="bold",
            color=BLUE,
        )
    for bar, lbl in zip(b_noi, noi_lbls):
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.4,
            lbl,
            ha="center",
            va="bottom",
            fontsize=8.8,
            fontweight="bold",
            color=RED,
        )

    # SNR ratio callouts positioned cleanly with zero legend collision
    add_callout_box(
        ax1,
        "SNR = 16/4 = 4\n(+6.02 dB)",
        xy=(1.0, 16.2),
        xytext=(1.60, 14.5),
        color=GREEN,
        fontsize=8.3,
        rad=-0.14,
    )
    ax1.text(
        2.0,
        5.8,
        _t(lang, "目标原幅值保留\nSNR = +6.02 dB", "Unit target scale\nSNR = +6.02 dB"),
        fontsize=8.2,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        bbox=dict(boxstyle="round,pad=0.22", facecolor=TINT_GREEN, edgecolor=GREEN, lw=0.85),
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(stages, fontsize=8.8)
    ax1.set_ylim(0.0, 24.5)
    ax1.set_ylabel(_t(lang, "相对线性功率（以单麦 = 1 为基准）", "Relative linear power (1 mic = 1)"))
    ax1.legend(loc="upper left", fontsize=8.0, frameon=True)

    # --- Panel (b): Three-way spatial gain taxonomy ---
    ax2.set_xlim(0.0, 10.0)
    ax2.set_ylim(0.0, 10.0)
    ax2.axis("off")
    add_panel_label(
        ax2,
        _t(lang, "(b) 多麦克风空间收益三分流", "(b) Three Pillars of Spatial Array Gain"),
        x=0.0,
        y=1.04,
    )

    # Left root node
    _draw_card(
        ax2,
        0.15,
        3.55,
        2.15,
        2.9,
        _t(lang, "多通道\n空间观测\n(M 麦)", "Multi-Mic\nSpatial\nArray (M)"),
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        tc=INK,
        lw=1.4,
        radius=0.22,
        fontsize=9.2,
        fontweight="bold",
    )

    pillars = [
        (
            6.95,
            BLUE,
            TINT_BLUE,
            "01",
            _t(lang, "相干平均增益（WNG）", "Coherent Gain (WNG)"),
            _t(
                lang,
                "对抗跨通道独立底噪，上限 10 log₁₀ M\n代表：延迟求和（DSB）",
                "Fights spatial white noise; cap 10 log₁₀ M\nExample: Delay-and-Sum (DSB)",
            ),
        ),
        (
            3.60,
            GREEN,
            TINT_GREEN,
            "02",
            _t(lang, "定向零陷压制（DI / Null）", "Directional Nulling (DI)"),
            _t(
                lang,
                "主瓣保目标、零陷抵消定向干扰与混响\n代表：MVDR / LCMV / 超指向",
                "Deep nulls on interferers & diffuse reverb\nExample: MVDR / LCMV / Superdirective",
            ),
        ),
        (
            0.25,
            PURPLE,
            TINT_PURPLE,
            "03",
            _t(lang, "非线性空间信息（分离/定位）", "Nonlinear Spatial Cues"),
            _t(
                lang,
                "利用 TDOA/ILD/IPD 区分多说话人\n代表：DOA 估计 · 时频掩码 · BSS/TSE",
                "Uses TDOA/ILD/IPD to separate talkers\nExample: DOA · TF-Mask · BSS / TSE",
            ),
        ),
    ]

    for py, col, tint, code, ptitle, pbody in pillars:
        _draw_card(ax2, 3.05, py, 6.80, 2.75, "", fc=tint, ec=col, lw=1.35, radius=0.22, zorder=3)
        add_step_badge(ax2, 3.55, py + 2.15, code, color=col, fontsize=8.3, zorder=6)
        ax2.text(
            4.10,
            py + 2.15,
            ptitle,
            fontsize=9.2,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
            zorder=6,
        )
        ax2.text(
            3.30,
            py + 0.92,
            pbody,
            fontsize=8.3,
            color=INK,
            ha="left",
            va="center",
            linespacing=1.3,
            zorder=6,
        )
        _draw_arrow(
            ax2,
            (2.32, 5.0),
            (3.03, py + 1.38),
            color=col,
            lw=1.5,
            rad=0.10 if py > 5 else (-0.10 if py < 2 else 0.0),
            mutation_scale=11,
        )

    return fig


# ---------------------------------------------------------------------------
# fig136: RIR envelope + Schroeder T20/T60 + Critical Distance d_c
# ---------------------------------------------------------------------------
def build_fig136(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.3, 4.4), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.145, wspace=0.25)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "房间脉冲响应 Schroeder 衰减曲线与临界距离 $d_c$",
            "Room Impulse Schroeder Decay Curve ($T_{60}$) and Critical Distance $d_c$",
        ),
        y=0.96,
    )

    # --- Panel (a): Synthetic RIR + Schroeder EDC + T20 extrapolation ---
    _style_axis_clean(ax1)
    add_panel_label(
        ax1,
        _t(lang, "(a) RIR 包络、Schroeder 曲线与 T₂₀ 外推", "(a) RIR Envelope, Schroeder EDC & T₂₀ Fit"),
        x=0.0,
        y=1.04,
    )
    rng = np.random.default_rng(136)
    fs = 4000.0
    t_s = np.arange(int(0.65 * fs)) / fs
    t0 = 0.015  # direct arrival 15 ms
    t60_true = 0.50
    tau_decay = t60_true / (6.0 * math.log(10.0))  # energy decay time constant

    # Construct RIR: direct peak + 4 early reflections + stochastic late tail + noise floor
    h = np.zeros_like(t_s)
    idx0 = int(round(t0 * fs))
    h[idx0] = 1.0
    for er_ms, amp in ((24.0, 0.42), (35.0, -0.31), (48.0, 0.24), (62.0, -0.18)):
        h[int(round(er_ms * 1e-3 * fs))] += amp
    late_mask = t_s >= 0.030
    env = np.exp(-(t_s[late_mask] - t0) / (2.0 * tau_decay))
    h[late_mask] += 0.17 * env * rng.standard_normal(int(np.sum(late_mask)))
    # Ambient measurement noise floor causing knee around -38 dB
    h += 0.00095 * rng.standard_normal(len(t_s))

    # Instantaneous energy (smoothed short-window envelope in dB)
    h2 = h * h
    edc_raw = np.cumsum(h2[::-1])[::-1]
    edc_db = 10.0 * np.log10(np.maximum(edc_raw / edc_raw[idx0], 1e-10))

    # Plot smoothed RIR energy points
    rir_db = 10.0 * np.log10(np.maximum(h2 / h2[idx0], 1e-8))
    ax1.plot(t_s * 1000.0, rir_db, color=BLUE, alpha=0.22, lw=0.7, label=_t(lang, "RIR 能量包络", "RIR energy"), zorder=1)
    ax1.plot(t_s[idx0:] * 1000.0, edc_db[idx0:], color=BLUE, lw=2.2, label=_t(lang, "Schroeder 逆向积分", "Schroeder EDC"), zorder=4)

    # Fit T20 linear segment on [-5, -25] dB
    seg = (t_s >= t0) & (edc_db <= -5.0) & (edc_db >= -25.0)
    slope, intercept = np.polyfit(t_s[seg], edc_db[seg], 1)
    t_fit = np.linspace(t0, 0.54, 100)
    y_fit = slope * t_fit + intercept
    t60_est = -60.0 / slope

    ax1.plot(t_fit * 1000.0, y_fit, color=RED, ls="--", lw=1.8, label=_t(lang, f"$T_{{20}}$ 线性外推 ($T_{{60}}\\approx${t60_est:.2f} s)", f"$T_{{20}}$ fit ($T_{{60}}\\approx${t60_est:.2f} s)"), zorder=5)
    ax1.axhspan(-25.0, -5.0, color=TINT_GREEN, alpha=0.55, zorder=0)
    ax1.axhline(-60.0, color=MUTED, ls=":", lw=1.0, zorder=2)

    ax1.text(295.0, -22.5, _t(lang, "$T_{20}$ 拟合段\n(−5～−25 dB)", "$T_{20}$ fit window\n(−5 to −25 dB)"), fontsize=8.1, color=GREEN, fontweight="semibold", ha="left", va="center")
    add_callout_box(
        ax1,
        _t(lang, "底噪平台拐点\n(不可直接读 −60 dB)", "Noise-floor knee\n(blocks direct −60 dB)"),
        xy=(480.0, float(edc_db[int(0.480 * fs)])),
        xytext=(195.0, -57.5),
        color=AMBER,
        fontsize=8.2,
        rad=0.14,
    )

    ax1.set_xlim(0.0, 620.0)
    ax1.set_ylim(-68.0, 5.0)
    ax1.set_xlabel(_t(lang, "时间 t (ms)", "Time t (ms)"))
    ax1.set_ylabel(_t(lang, "相对声能电平 (dB)", "Relative energy (dB)"))
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True)

    # --- Panel (b): Direct 1/r^2 vs Reverberant plateau & Critical Distance d_c ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 直达声 $1/r^2$ 与混响坪交汇：临界距离 $d_c$", "(b) Direct $1/r^2$ vs. Reverb Floor: Critical Distance"),
        x=0.0,
        y=1.04,
    )
    r = np.logspace(np.log10(0.15), np.log10(5.0), 300)
    dc_q1 = 0.60  # matches ch02 room example (5x4x2.8 m, T60=0.50 s)
    dc_q4 = 1.20  # directional talker Q=4

    # Normalize so reverberant plateau = 0 dB
    direct_q1 = -20.0 * np.log10(r / dc_q1)
    direct_q4 = -20.0 * np.log10(r / dc_q4)
    total_q1 = 10.0 * np.log10(1.0 + (dc_q1 / r) ** 2)

    ax2.axvspan(0.15, dc_q1, color=TINT_BLUE, alpha=0.55, zorder=0)
    ax2.axvspan(dc_q1, 5.0, color=TINT_RED, alpha=0.45, zorder=0)
    ax2.axhline(0.0, color=RED, ls="--", lw=1.9, label=_t(lang, "稳态混响坪 ($E_r$)", "Diffuse reverb plateau ($E_r$)"), zorder=3)
    ax2.semilogx(r, direct_q1, color=BLUE, lw=2.1, label=_t(lang, "直达声 $1/r^2$ (Q=1, −6 dB/倍距)", "Direct $1/r^2$ (Q=1, −6 dB/dbl)"), zorder=4)
    ax2.semilogx(r, direct_q4, color=GREEN, ls="-.", lw=1.85, label=_t(lang, "指向声源直达声 (Q=4)", "Directional direct (Q=4)"), zorder=4)
    ax2.semilogx(r, total_q1, color=CHARCOAL, ls=":", lw=1.5, label=_t(lang, "总声能 $E_d + E_r$ (Q=1)", "Total $E_d + E_r$ (Q=1)"), zorder=3)

    ax2.scatter([dc_q1, dc_q4], [0.0, 0.0], color=[BLUE, GREEN], s=48, edgecolor=INK, lw=0.8, zorder=6)
    ax2.annotate(
        _t(lang, "$d_c = 0.60$ m\n(DRR = 0 dB)", "$d_c = 0.60$ m\n(DRR = 0 dB)"),
        xy=(dc_q1, 0.0),
        xytext=(0.17, -11.8),
        fontsize=8.3,
        fontweight="semibold",
        color=BLUE,
        bbox=dict(boxstyle="round,pad=0.2", facecolor=PAPER_BG, edgecolor=BLUE, lw=0.8),
        arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.1, connectionstyle="arc3,rad=0.14"),
    )
    ax2.annotate(
        "Q=4: $d_c = 1.20$ m",
        xy=(dc_q4, 0.0),
        xytext=(1.85, 5.2),
        fontsize=8.2,
        fontweight="semibold",
        color=GREEN,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=PAPER_BG, edgecolor=GREEN, lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.15, connectionstyle="arc3,rad=0.16"),
        zorder=6,
    )

    ax2.text(0.28, 15.0, _t(lang, "直达主导\nDRR > 0", "Direct\nDRR > 0"), fontsize=8.2, color=BLUE, ha="center")
    ax2.text(1.35, -17.0, _t(lang, "混响主导 (DRR < 0)", "Reverb-dominated (DRR < 0)"), fontsize=8.1, color=RED, ha="center")

    ax2.set_xlim(0.15, 5.0)
    ax2.set_ylim(-20.0, 21.0)
    ax2.set_xticks([0.2, 0.5, 1.0, 2.0, 5.0])
    ax2.set_xticklabels(["0.2", "0.5", "1.0", "2.0", "5.0"])
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "声源到麦克风距离 r (m)", "Source-to-mic distance r (m)"))
    ax2.set_ylabel(_t(lang, "相对混响坪电平 (dB)", "Level rel. to reverb floor (dB)"))
    ax2.legend(loc="upper right", fontsize=7.8, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig137: Near-field spherical wavefront mismatch & Fraunhofer boundary
# ---------------------------------------------------------------------------
def build_fig137(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.3, 4.4), dpi=DEFAULT_DPI)
    gs = GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.02, 1.08],
        left=0.05,
        right=0.965,
        top=0.82,
        bottom=0.145,
        wspace=0.26,
    )
    ax1 = fig.add_subplot(gs[0, 0])
    ax2 = fig.add_subplot(gs[0, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "近场球面波前曲率失配、$1/r_m$ 幅度差与夫琅禾费边界",
            "Near-Field Spherical Wavefront Curvature, $1/r_m$ Decay & Fraunhofer Limit",
        ),
        y=0.96,
    )

    # --- Panel (a): Geometric near-field spherical vs plane wavefront ---
    ax1.set_xlim(-0.32, 0.32)
    ax1.set_ylim(-0.11, 0.50)
    ax1.set_aspect("equal")
    ax1.axis("off")
    add_panel_label(
        ax1,
        _t(lang, "(a) 近场球面波前 vs 远场平面波（r = 0.40 m）", "(a) Spherical vs. Plane Wavefront (r = 0.40 m)"),
        x=0.0,
        y=1.04,
    )

    # Array along y = 0, aperture D = 0.36 m visual (exaggerated gently for clear curvature)
    src = np.array([0.0, 0.40])
    mics_x = np.linspace(-0.20, 0.20, 5)
    # Plane-wave reference line tangent to center mic (y = 0)
    ax1.plot([-0.26, 0.26], [0.0, 0.0], color=BLUE, ls="--", lw=1.7, zorder=3)
    ax1.text(-0.25, -0.028, _t(lang, "远场平面波假设", "Plane-wave approx."), fontsize=8.2, color=BLUE, ha="left", va="top")

    # Spherical wavefront arcs centered at src
    for rad_arc, col_a, lw_a, alpha_a in (
        (0.14, RED, 1.1, 0.45),
        (0.27, RED, 1.3, 0.65),
        (0.40, RED, 2.0, 0.95),
    ):
        ang_deg = np.linspace(-132.0, -48.0, 140)
        xs = src[0] + rad_arc * np.cos(np.deg2rad(ang_deg))
        ys = src[1] + rad_arc * np.sin(np.deg2rad(ang_deg))
        ax1.plot(xs, ys, color=col_a, lw=lw_a, alpha=alpha_a, zorder=4)

    # Source star
    ax1.scatter([src[0]], [src[1]], color=RED, marker="*", s=140, edgecolor=INK, lw=0.7, zorder=8)
    ax1.text(0.03, 0.425, _t(lang, "近场点源 (r = 0.40 m)", "Near-field source (r = 0.40 m)"), fontsize=8.7, fontweight="semibold", color=RED, ha="left")

    # Rays to center mic and rightmost edge mic
    ax1.plot([0.0, 0.0], [0.40, 0.0], color=CHARCOAL, ls=":", lw=1.2, zorder=2)
    edge_x = mics_x[-1]
    r_edge = math.hypot(edge_x, 0.40)
    ax1.plot([0.0, edge_x], [0.40, 0.0], color=AMBER, lw=1.5, zorder=3)

    # Highlight extra path segment Delta r from spherical arc (radius 0.40) to edge mic
    pt_arc = src + (0.40 / r_edge) * (np.array([edge_x, 0.0]) - src)
    ax1.plot([pt_arc[0], edge_x], [pt_arc[1], 0.0], color=RED, lw=3.0, zorder=6)

    # Mic dots
    for mx in mics_x:
        ax1.add_patch(Circle((float(mx), 0.0), 0.014, facecolor=GREEN, edgecolor=INK, lw=1.0, zorder=7))

    # Aperture bracket D
    ax1.plot([mics_x[0], mics_x[0]], [-0.04, -0.065], color=MUTED, lw=1.0)
    ax1.plot([mics_x[-1], mics_x[-1]], [-0.04, -0.065], color=MUTED, lw=1.0)
    _draw_arrow(ax1, (float(mics_x[0]), -0.052), (float(mics_x[-1]), -0.052), color=MUTED, lw=1.0, arrowstyle="<->", mutation_scale=8)
    ax1.text(0.0, -0.088, _t(lang, "阵列孔径 D", "Array aperture D"), fontsize=8.8, color=INK, ha="center")

    # Callouts for curvature Delta r and 1/r_m amplitude drop
    add_callout_box(
        ax1,
        _t(lang, "曲率路程差 $\\Delta r$\n$\\approx D^2 / (8r)$", "Curvature $\\Delta r$\n$\\approx D^2 / (8r)$"),
        xy=(float(0.5 * (pt_arc[0] + edge_x)), float(0.5 * pt_arc[1])),
        xytext=(0.11, 0.26),
        color=RED,
        fontsize=8.2,
        rad=0.18,
    )
    add_callout_box(
        ax1,
        _t(lang, "各麦距离 $r_m$ 不同\n幅度按 $1/r_m$ 衰减", "Unequal $r_m$:\n$1/r_m$ amp. spread"),
        xy=(float(mics_x[0]), 0.01),
        xytext=(-0.31, 0.25),
        color=AMBER,
        fontsize=8.2,
        rad=-0.16,
    )

    # --- Panel (b): Max phase mismatch vs distance & Fraunhofer boundary ---
    _style_axis_clean(ax2)
    add_panel_label(
        ax2,
        _t(lang, "(b) 最大相位失配曲线与夫琅禾费边界（f = 4 kHz）", "(b) Max Phase Error & Fraunhofer Limit (f = 4 kHz)"),
        x=0.0,
        y=1.04,
    )
    c_spd = 343.0
    f_hz = 4000.0
    lam = c_spd / f_hz  # 0.08575 m
    r_grid = np.logspace(np.log10(0.18), np.log10(5.0), 300)

    specs = [
        (0.10, GREEN, "-.", "D = 10 cm"),
        (0.20, BLUE, "-", "D = 20 cm"),
        (0.30, RED, "--", "D = 30 cm"),
    ]
    for D_val, col, ls, lbl in specs:
        dr = np.sqrt(r_grid**2 + (0.5 * D_val) ** 2) - r_grid
        dphi_deg = (360.0 / lam) * dr
        r_f = 2.0 * (D_val**2) / lam
        ax2.loglog(r_grid, dphi_deg, color=col, ls=ls, lw=2.0, label=f"{lbl} ($r_F$={r_f:.2f} m)", zorder=4)
        ax2.scatter([r_f], [22.5], color=col, s=44, edgecolor=INK, lw=0.7, zorder=6)

    ax2.axhline(22.5, color=CHARCOAL, ls=":", lw=1.3, zorder=3)
    ax2.axhspan(22.5, 260.0, color=TINT_RED, alpha=0.45, zorder=0)
    ax2.text(
        0.20,
        25.5,
        _t(lang, r"$\pi/8 = 22.5^\circ$ 容限 ($\Delta r = \lambda/16,\; r_F = 2D^2/\lambda$)", r"$\pi/8 = 22.5^\circ$ limit ($\Delta r = \lambda/16,\; r_F = 2D^2/\lambda$)"),
        fontsize=8.2,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="bottom",
    )
    ax2.text(
        0.20,
        2.3,
        _t(lang, "远场近似区 ($r \\geq 2D^2/\\lambda$ 且 $r \\gg D$)", "Far-field zone ($r \\geq 2D^2/\\lambda$ & $r \\gg D$)"),
        fontsize=8.1,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.18", facecolor=TINT_GREEN, edgecolor=GREEN, lw=0.75),
    )

    ax2.set_xlim(0.18, 5.0)
    ax2.set_ylim(1.5, 260.0)
    ax2.set_xticks([0.2, 0.5, 1.0, 2.0, 5.0])
    ax2.set_xticklabels(["0.2", "0.5", "1.0", "2.0", "5.0"])
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_yticks([2, 5, 10, 22.5, 50, 100, 200])
    ax2.set_yticklabels(["2°", "5°", "10°", "22.5°", "50°", "100°", "200°"])
    ax2.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "声源距离 r (m)", "Source distance r (m)"))
    ax2.set_ylabel(_t(lang, r"最大相位误差 $\Delta\varphi_{\max}$ (°)", r"Max phase error $\Delta\varphi_{\max}$ (°)"))
    ax2.legend(loc="upper right", fontsize=8.0, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig138: Unified 3D Coordinates Reference (2x2 authoritative figure!)
# ---------------------------------------------------------------------------
def build_fig138(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 7.1), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.04, right=0.96, top=0.895, bottom=0.045, wspace=0.14, hspace=0.22)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全书四套统一坐标系对照、单位指向矢量与时差符号口诀",
            "Unified Four Coordinate Systems, Unit Vector u, and TDOA Sign Rule",
        ),
        y=0.965,
    )

    ax_a, ax_b = axes[0, 0], axes[0, 1]
    ax_c, ax_d = axes[1, 0], axes[1, 1]

    for ax in (ax_a, ax_b, ax_c, ax_d):
        ax.set_aspect("equal")
        ax.axis("off")

    # ==================================================================
    # (a) 1D ULA Broadside angle theta in [-90, +90] (left -, right +)
    # ==================================================================
    ax_a.set_xlim(-1.55, 1.55)
    ax_a.set_ylim(-0.90, 1.72)
    _draw_card(ax_a, -1.52, -0.87, 3.04, 2.56, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    add_panel_label(
        ax_a,
        _t(lang, "(a) 1D 线阵法向角 $\\theta \\in [-90^\\circ, +90^\\circ]$", "(a) 1D ULA Broadside $\\theta \\in [-90^\\circ, +90^\\circ]$"),
        x=0.03,
        y=0.96,
        inside=False,
        va="top",
        fontsize=10.0,
    )

    # Semicircle arc for [-90, +90]
    ang_semi = np.linspace(0.0, np.pi, 120)
    ax_a.plot(1.02 * np.cos(ang_semi), 1.02 * np.sin(ang_semi), color=GRID, lw=1.2, ls="--", zorder=1)
    # Axes
    _draw_arrow(ax_a, (-1.28, 0.0), (1.30, 0.0), color=CHARCOAL, lw=1.25, zorder=3)
    _draw_arrow(ax_a, (0.0, -0.15), (0.0, 1.15), color=CHARCOAL, lw=1.25, ls="--", zorder=3)
    ax_a.text(1.33, 0.0, "+x", fontsize=9.2, fontweight="semibold", color=CHARCOAL, va="center")
    ax_a.text(0.0, 1.20, _t(lang, "+y (0° 法向)", "+y (0° broadside)"), fontsize=8.4, color=CHARCOAL, ha="center")
    ax_a.text(-1.12, 0.14, "−90°", fontsize=8.4, color=MUTED, ha="center")
    ax_a.text(1.12, 0.14, "+90°", fontsize=8.4, color=MUTED, ha="center")

    # 4 ULA mics
    for xm, lbl in ((-0.75, "$M_0$"), (-0.25, "$M_1$"), (0.25, "$M_2$"), (0.75, "$M_3$")):
        ax_a.add_patch(Circle((xm, 0.0), 0.055, facecolor=BLUE, edgecolor=INK, lw=1.0, zorder=6))
        ax_a.text(xm, -0.11, lbl, fontsize=8.3, color=BLUE, fontweight="semibold", ha="center", va="top")

    # Unit vector u at theta = +35 deg
    th = math.radians(35.0)
    ux, uy = math.sin(th), math.cos(th)
    _draw_arrow(ax_a, (0.0, 0.0), (0.98 * ux, 0.98 * uy), color=RED, lw=2.1, mutation_scale=13, zorder=7)
    ax_a.add_patch(Arc((0.0, 0.0), 0.58, 0.58, angle=0, theta1=55, theta2=90, color=RED, lw=1.35, zorder=5))
    ax_a.text(0.15, 0.36, "$+\\theta$", fontsize=9.8, fontweight="bold", color=RED, ha="center")
    ax_a.text(0.98 * ux + 0.02, 0.98 * uy + 0.14, "$\\vec{u}=[\\sin\\theta,\\cos\\theta,0]^\\top$", fontsize=8.2, fontweight="semibold", color=RED, ha="center")
    ax_a.text(-0.62, 0.54, _t(lang, "左负 ($\\theta < 0$)", "Left ($\\theta < 0$)"), fontsize=8.3, color=MUTED, ha="center")
    ax_a.text(0.92, 0.46, _t(lang, "右正 ($\\theta > 0$)", "Right ($\\theta > 0$)"), fontsize=8.3, color=RED, ha="center")

    # Sign mnemonic card at bottom
    _draw_card(
        ax_a,
        -1.40,
        -0.80,
        2.80,
        0.52,
        _t(
            lang,
            "符号口诀：$\\theta > 0$ 时声波先到 $+x$ 侧麦\n$\\tau_{12} = t_1-t_2 = +(d/c)\\sin\\theta > 0$；$\\tau_{m0} = -(\\vec{r}_m-\\vec{r}_0)^\\top\\vec{u}/c$",
            "Sign rule: $\\theta > 0$ hits $+x$ mic first\n$\\tau_{12} = t_1-t_2 = +(d/c)\\sin\\theta > 0$; $\\tau_{m0} = -(\\vec{r}_m-\\vec{r}_0)^\\top\\vec{u}/c$",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        tc=INK,
        lw=1.0,
        radius=0.06,
        fontsize=7.9,
        linespacing=1.22,
        zorder=5,
    )

    # ==================================================================
    # (b) 2D Horizontal Azimuth (Book CW theta vs Math CCW varphi/alpha)
    # ==================================================================
    ax_b.set_xlim(-1.55, 1.55)
    ax_b.set_ylim(-0.90, 1.72)
    _draw_card(ax_b, -1.52, -0.87, 3.04, 2.56, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    add_panel_label(
        ax_b,
        _t(lang, "(b) 2D 水平方位角（本书 $\\theta$ 与数学角 $\\varphi$）", "(b) 2D Horizontal Azimuth (Book $\\theta$ vs. Math $\\varphi$)"),
        x=0.03,
        y=0.96,
        inside=False,
        va="top",
        fontsize=10.0,
    )

    # UCA circle centered at (0, 0.34)
    c_b = np.array([0.0, 0.34])
    r_uca = 0.72
    ax_b.add_patch(Circle(tuple(c_b), r_uca, facecolor="none", edgecolor=GRID, ls="--", lw=1.2, zorder=1))
    _draw_arrow(ax_b, (-1.12, c_b[1]), (1.15, c_b[1]), color=CHARCOAL, lw=1.2, zorder=3)
    _draw_arrow(ax_b, (0.0, c_b[1] - 0.62), (0.0, c_b[1] + 0.84), color=CHARCOAL, lw=1.2, zorder=3)
    ax_b.text(1.19, c_b[1], "+x", fontsize=9.2, fontweight="semibold", color=CHARCOAL, va="center")
    ax_b.text(0.0, c_b[1] + 0.89, "+y", fontsize=9.2, fontweight="semibold", color=CHARCOAL, ha="center")

    # 6 UCA mics
    for m in range(6):
        am = m * math.pi / 3.0
        ax_b.add_patch(
            Circle((c_b[0] + 0.38 * math.cos(am), c_b[1] + 0.38 * math.sin(am)), 0.040, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5)
        )

    # Direction vector at theta = +32 deg => varphi = 58 deg
    phi_m = math.radians(58.0)
    ux_b, uy_b = math.cos(phi_m), math.sin(phi_m)
    _draw_arrow(ax_b, tuple(c_b), (c_b[0] + 0.80 * ux_b, c_b[1] + 0.80 * uy_b), color=RED, lw=2.1, mutation_scale=13, zorder=7)
    ax_b.add_patch(Arc(tuple(c_b), 1.12, 1.12, angle=0, theta1=0, theta2=58, color=GREEN, lw=1.45, zorder=5))
    ax_b.text(0.64, c_b[1] + 0.24, "$\\varphi$ (CCW)", fontsize=8.5, fontweight="semibold", color=GREEN, ha="left")
    ax_b.add_patch(Arc(tuple(c_b), 0.96, 0.96, angle=0, theta1=58, theta2=90, color=RED, lw=1.45, zorder=5))
    ax_b.text(0.06, c_b[1] + 0.58, "$\\theta$ (CW)", fontsize=8.3, fontweight="semibold", color=RED, ha="left")
    ax_b.text(c_b[0] + 0.80 * ux_b + 0.05, c_b[1] + 0.80 * uy_b + 0.02, "$\\vec{u}$", fontsize=9.6, fontweight="bold", color=RED)

    _draw_card(
        ax_b,
        -1.40,
        -0.80,
        2.80,
        0.52,
        _t(
            lang,
            "互补关系：$\\varphi = 90^\\circ - \\theta\\ (\\mathrm{mod}\\ 360^\\circ)$\n$\\vec{u} = [\\sin\\theta,\\cos\\theta,0]^\\top = [\\cos\\varphi,\\sin\\varphi,0]^\\top$",
            "Relation: $\\varphi = 90^\\circ - \\theta\\ (\\mathrm{mod}\\ 360^\\circ)$\n$\\vec{u} = [\\sin\\theta,\\cos\\theta,0]^\\top = [\\cos\\varphi,\\sin\\varphi,0]^\\top$",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        tc=INK,
        lw=1.0,
        radius=0.06,
        fontsize=8.0,
        linespacing=1.22,
        zorder=5,
    )

    # ==================================================================
    # (c) 3D Physics Spherical Coordinates (r, vartheta, varphi)
    # ==================================================================
    ax_c.set_xlim(-1.55, 1.55)
    ax_c.set_ylim(-0.92, 1.70)
    _draw_card(ax_c, -1.52, -0.89, 3.04, 2.56, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    add_panel_label(
        ax_c,
        _t(lang, "(c) 3D 物理球坐标 $(r, \\vartheta, \\varphi)$（天顶角 $\\vartheta$）", "(c) 3D Spherical $(r, \\vartheta, \\varphi)$ (Colatitude $\\vartheta$)"),
        x=0.03,
        y=0.96,
        inside=False,
        va="top",
        fontsize=10.0,
    )

    def _p3(x, y, z):
        px, py = _iso_project(x, y, z, azim_deg=-35.0, elev_deg=22.0)
        return px, py + 0.25

    ox, oy = _p3(0, 0, 0)
    for vec, lbl, off in (
        ((1.10, 0, 0), "+x", (0.06, -0.05)),
        ((0, 1.10, 0), "+y", (0.05, -0.02)),
        ((0, 0, 0.96), "+z", (0.0, 0.07)),
    ):
        ex, ey = _p3(*vec)
        _draw_arrow(ax_c, (ox, oy), (ex, ey), color=CHARCOAL, lw=1.2, mutation_scale=10, zorder=3)
        ax_c.text(ex + off[0], ey + off[1], lbl, fontsize=9.0, fontweight="semibold", color=CHARCOAL, ha="center", va="center")

    tt = np.linspace(0, 2 * math.pi, 120)
    eq_x, eq_y = _p3(0.82 * np.cos(tt), 0.82 * np.sin(tt), np.zeros_like(tt))
    ax_c.plot(eq_x, eq_y, color=GRID, lw=1.1, ls="--", zorder=1)

    vth = math.radians(48.0)
    vph = math.radians(38.0)
    px3 = math.sin(vth) * math.cos(vph)
    py3 = math.sin(vth) * math.sin(vph)
    pz3 = math.cos(vth)
    p_end = _p3(px3, py3, pz3)
    p_xy = _p3(px3, py3, 0.0)

    ax_c.plot([p_end[0], p_xy[0]], [p_end[1], p_xy[1]], color=MUTED, ls=":", lw=1.2, zorder=2)
    ax_c.plot([ox, p_xy[0]], [oy, p_xy[1]], color=GREEN, ls="--", lw=1.35, zorder=3)
    _draw_arrow(ax_c, (ox, oy), p_end, color=BLUE, lw=2.1, mutation_scale=13, zorder=6)
    ax_c.scatter([p_end[0]], [p_end[1]], color=BLUE, s=36, zorder=7)
    ax_c.text(p_end[0] + 0.08, p_end[1] + 0.04, "$r\\vec{u}$", fontsize=9.4, fontweight="bold", color=BLUE)

    a_vth = np.linspace(0.0, vth, 40)
    ax_v, ay_v = _p3(0.44 * np.sin(a_vth) * math.cos(vph), 0.44 * np.sin(a_vth) * math.sin(vph), 0.44 * np.cos(a_vth))
    ax_c.plot(ax_v, ay_v, color=RED, lw=1.6, zorder=5)
    ax_c.text(ax_v[20] + 0.14, ay_v[20] + 0.05, "$\\vartheta$", fontsize=10.2, fontweight="bold", color=RED)

    a_vph = np.linspace(0.0, vph, 30)
    ax_p, ay_p = _p3(0.44 * np.cos(a_vph), 0.44 * np.sin(a_vph), np.zeros_like(a_vph))
    ax_c.plot(ax_p, ay_p, color=GREEN, lw=1.6, zorder=5)
    ax_c.text(ax_p[14] + 0.06, ay_p[14] - 0.10, "$\\varphi$", fontsize=9.8, fontweight="bold", color=GREEN)

    _draw_card(
        ax_c,
        -1.40,
        -0.82,
        2.80,
        0.52,
        _t(
            lang,
            "球谐 / 物理惯例：天顶 $\\vartheta = 0^\\circ$，赤道 $\\vartheta = 90^\\circ$\n$\\vec{u} = [\\sin\\vartheta\\cos\\varphi,\\sin\\vartheta\\sin\\varphi,\\cos\\vartheta]^\\top$",
            "Physics / SH: zenith $\\vartheta = 0^\\circ$, equator $\\vartheta = 90^\\circ$\n$\\vec{u} = [\\sin\\vartheta\\cos\\varphi,\\sin\\vartheta\\sin\\varphi,\\cos\\vartheta]^\\top$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        tc=INK,
        lw=1.0,
        radius=0.06,
        fontsize=7.9,
        linespacing=1.22,
        zorder=5,
    )

    # ==================================================================
    # (d) Acoustic / Wearable Elevation beta = 90 - vartheta & Local Head (SOFA/AmbiX)
    # ==================================================================
    ax_d.set_xlim(-1.55, 1.55)
    ax_d.set_ylim(-0.92, 1.70)
    _draw_card(ax_d, -1.52, -0.89, 3.04, 2.56, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    add_panel_label(
        ax_d,
        _t(lang, "(d) 俯仰角 $\\beta = 90^\\circ - \\vartheta$ 与局部头坐标 (SOFA)", "(d) Elevation $\\beta = 90^\\circ - \\vartheta$ & Local Head (SOFA)"),
        x=0.03,
        y=0.96,
        inside=False,
        va="top",
        fontsize=10.0,
    )

    def _p3d(x, y, z):
        px, py = _iso_project(x, y, z, azim_deg=-35.0, elev_deg=22.0)
        return px, py + 0.25

    oxd, oyd = _p3d(0, 0, 0)
    head_axes = [
        ((1.08, 0, 0), _t(lang, "$+x_H$ (正前)", "$+x_H$ (Front)"), (-0.02, -0.11)),
        ((0, 1.08, 0), _t(lang, "$+y_H$ (正左)", "$+y_H$ (Left)"), (0.28, -0.05)),
        ((0, 0, 0.94), _t(lang, "$+z_H$ (头顶)", "$+z_H$ (Up)"), (0.0, 0.08)),
    ]
    for vec, lbl, off in head_axes:
        ex, ey = _p3d(*vec)
        _draw_arrow(ax_d, (oxd, oyd), (ex, ey), color=CHARCOAL, lw=1.2, mutation_scale=10, zorder=3)
        ax_d.text(ex + off[0], ey + off[1], lbl, fontsize=8.2, fontweight="semibold", color=CHARCOAL, ha="center", va="center")

    ax_d.add_patch(Circle((oxd, oyd), 0.13, facecolor=TINT_PURPLE, edgecolor=PURPLE, lw=1.2, zorder=4))
    eqx, eqy = _p3d(0.82 * np.cos(tt), 0.82 * np.sin(tt), np.zeros_like(tt))
    ax_d.plot(eqx, eqy, color=GRID, lw=1.1, ls="--", zorder=1)

    beta_rad = math.radians(35.0)
    phi_s = math.radians(36.0)
    hx = math.cos(beta_rad) * math.cos(phi_s)
    hy = math.cos(beta_rad) * math.sin(phi_s)
    hz = math.sin(beta_rad)
    h_end = _p3d(hx, hy, hz)
    h_xy = _p3d(hx, hy, 0.0)

    ax_d.plot([h_end[0], h_xy[0]], [h_end[1], h_xy[1]], color=MUTED, ls=":", lw=1.2, zorder=2)
    ax_d.plot([oxd, h_xy[0]], [oyd, h_xy[1]], color=GREEN, ls="--", lw=1.35, zorder=3)
    _draw_arrow(ax_d, (oxd, oyd), h_end, color=PURPLE, lw=2.1, mutation_scale=13, zorder=6)
    ax_d.scatter([h_end[0]], [h_end[1]], color=PURPLE, s=36, zorder=7)
    ax_d.text(h_end[0] + 0.08, h_end[1] + 0.04, "$\\vec{u}_H$", fontsize=9.4, fontweight="bold", color=PURPLE)

    a_el = np.linspace(0.0, beta_rad, 35)
    ex_a, ey_a = _p3d(0.54 * np.cos(a_el) * math.cos(phi_s), 0.54 * np.cos(a_el) * math.sin(phi_s), 0.54 * np.sin(a_el))
    ax_d.plot(ex_a, ey_a, color=RED, lw=1.6, zorder=5)
    ax_d.text(ex_a[17] + 0.09, ey_a[17] - 0.02, "$\\beta$", fontsize=10.2, fontweight="bold", color=RED)

    a_ps = np.linspace(0.0, phi_s, 30)
    px_a, py_a = _p3d(0.44 * np.cos(a_ps), 0.44 * np.sin(a_ps), np.zeros_like(a_ps))
    ax_d.plot(px_a, py_a, color=GREEN, lw=1.6, zorder=5)
    ax_d.text(px_a[15] + 0.06, py_a[15] - 0.10, "$\\varphi_H$", fontsize=9.0, fontweight="bold", color=GREEN)

    _draw_card(
        ax_d,
        -1.40,
        -0.82,
        2.80,
        0.52,
        _t(
            lang,
            "局部头 / SOFA：$\\beta = 90^\\circ-\\vartheta$，$\\varphi_H = -\\theta$\n$\\vec{u}_H = [\\cos\\beta\\cos\\varphi_H,\\cos\\beta\\sin\\varphi_H,\\sin\\beta]^\\top = [u_y,-u_x,u_z]^\\top$",
            "Head / SOFA: $\\beta = 90^\\circ-\\vartheta$, $\\varphi_H = -\\theta$\n$\\vec{u}_H = [\\cos\\beta\\cos\\varphi_H,\\cos\\beta\\sin\\varphi_H,\\sin\\beta]^\\top = [u_y,-u_x,u_z]^\\top$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        tc=INK,
        lw=1.0,
        radius=0.06,
        fontsize=7.6,
        linespacing=1.22,
        zorder=5,
    )

    return fig


# ---------------------------------------------------------------------------
# fig139: Baseline rank ambiguity (1D cone / 2D mirror) & endfire 1/cos(theta)
# ---------------------------------------------------------------------------
def build_fig139(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.4, 4.6), dpi=DEFAULT_DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.05, 1.05],
        height_ratios=[1.0, 1.0],
        left=0.04,
        right=0.965,
        top=0.835,
        bottom=0.13,
        wspace=0.26,
        hspace=0.22,
    )
    ax_cone = fig.add_subplot(gs[0, 0])
    ax_mir = fig.add_subplot(gs[1, 0])
    ax_end = fig.add_subplot(gs[:, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "基线秩与三维空间模糊（锥面 / 镜像）及端射 1/cosθ 测角恶化",
            "Baseline-Rank Ambiguity (Cone / Mirror) and Endfire 1/cosθ Degradation",
        ),
        y=0.96,
    )

    # --- Panel (a-top): 1D ULA cone of confusion (rank = 1) ---
    ax_cone.set_xlim(-1.45, 1.55)
    ax_cone.set_ylim(-0.68, 0.72)
    ax_cone.set_aspect("equal")
    ax_cone.axis("off")
    _draw_card(ax_cone, -1.42, -0.65, 2.94, 1.32, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.07, zorder=0)
    add_panel_label(
        ax_cone,
        _t(lang, "(a) 1D 线阵锥面模糊（rank G = 1）", "(a) 1D ULA Cone of Confusion (rank G = 1)"),
        x=0.02,
        y=0.95,
        inside=False,
        va="top",
        fontsize=9.6,
    )

    # Axis along x
    ax_cone.plot([-1.20, 1.25], [-0.08, -0.08], color=CHARCOAL, lw=1.3, zorder=2)
    for xm in (-0.90, -0.55, -0.20):
        ax_cone.add_patch(Circle((xm, -0.08), 0.048, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5))

    # Cone apex at (-0.20, -0.08), opening right to x = +0.72 with elliptical base
    apex = (-0.20, -0.08)
    cx_b, cy_b = 0.72, -0.08
    rx_b, ry_b = 0.16, 0.44
    ax_cone.add_patch(
        Polygon(
            [apex, (cx_b, cy_b + ry_b), (cx_b, cy_b - ry_b)],
            closed=True,
            facecolor=TINT_RED,
            edgecolor="none",
            alpha=0.7,
            zorder=1,
        )
    )
    ax_cone.plot([apex[0], cx_b], [apex[1], cy_b + ry_b], color=RED, lw=1.6, zorder=4)
    ax_cone.plot([apex[0], cx_b], [apex[1], cy_b - ry_b], color=RED, lw=1.6, zorder=4)
    ax_cone.add_patch(Ellipse((cx_b, cy_b), 2 * rx_b, 2 * ry_b, facecolor=TINT_RED, edgecolor=RED, lw=1.5, alpha=0.85, zorder=4))
    # Highlight two ambiguous points on cone rim
    ax_cone.scatter([cx_b, cx_b], [cy_b + ry_b, cy_b - ry_b], color=RED, s=30, zorder=6)
    ax_cone.text(0.95, 0.18, _t(lang, "同锥面方向\n时差完全相同", "Identical TDOA\naround cone"), fontsize=8.2, color=RED, ha="left", va="center")
    ax_cone.text(-0.62, -0.44, _t(lang, "仅锁住 $u_x$", "Fixes $u_x$ only"), fontsize=8.2, color=BLUE, ha="center")

    # --- Panel (a-bottom): 2D Planar array mirror ambiguity (rank = 2) ---
    ax_mir.set_xlim(-1.45, 1.55)
    ax_mir.set_ylim(-0.68, 0.72)
    ax_mir.set_aspect("equal")
    ax_mir.axis("off")
    _draw_card(ax_mir, -1.42, -0.65, 2.94, 1.32, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.07, zorder=0)
    add_panel_label(
        ax_mir,
        _t(lang, "    2D 平面阵上下镜像（rank G = 2）", "    2D Planar Mirror Ambiguity (rank G = 2)"),
        x=0.02,
        y=0.95,
        inside=False,
        va="top",
        fontsize=9.6,
    )

    # Tilted parallelogram representing xy array plane
    plane_pts = [(-1.05, -0.18), (0.35, -0.18), (0.75, 0.14), (-0.65, 0.14)]
    ax_mir.add_patch(Polygon(plane_pts, closed=True, facecolor=TINT_BLUE, edgecolor=BLUE, lw=1.2, alpha=0.85, zorder=2))
    # 4 planar mics
    for pm in ((-0.55, -0.08), (0.05, -0.08), (0.25, 0.05), (-0.35, 0.05)):
        ax_mir.add_patch(Circle(pm, 0.042, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5))

    # Upper (+u_z) and lower (-u_z) mirror rays
    orig_m = (-0.15, -0.02)
    up_pt = (0.35, 0.48)
    dn_pt = (0.35, -0.52)
    _draw_arrow(ax_mir, orig_m, up_pt, color=GREEN, lw=1.9, mutation_scale=11, zorder=6)
    _draw_arrow(ax_mir, orig_m, dn_pt, color=AMBER, lw=1.9, ls="--", mutation_scale=11, zorder=6)
    ax_mir.plot([up_pt[0], dn_pt[0]], [up_pt[1], dn_pt[1]], color=MUTED, ls=":", lw=1.1, zorder=3)
    ax_mir.text(0.42, 0.44, _t(lang, "上半球 ($+u_z$)", "Upper ($+u_z$)"), fontsize=8.3, fontweight="semibold", color=GREEN, ha="left", va="center")
    ax_mir.text(0.42, -0.48, _t(lang, "镜像 ($-u_z$)", "Mirror ($-u_z$)"), fontsize=8.3, fontweight="semibold", color=AMBER, ha="left", va="center")
    ax_mir.text(-0.98, -0.45, _t(lang, "锁住 $(u_x, u_y)$，$u_z$ 正负对称", "Fixes $(u_x, u_y)$; $\\pm u_z$ mirror"), fontsize=8.0, color=INK, ha="left")

    # --- Panel (b): Endfire 1/cos(theta) angular error amplification ---
    _style_axis_clean(ax_end)
    add_panel_label(
        ax_end,
        _t(lang, "(b) 端射区 1/cosθ 测角误差放大（d = 4 cm）", "(b) Endfire 1/cosθ Bearing Error Blow-Up (d = 4 cm)"),
        x=0.0,
        y=1.03,
    )
    theta_deg = np.linspace(0.0, 85.5, 400)
    theta_r = np.deg2rad(theta_deg)
    c_spd = 343.0
    d_m = 0.04

    # |delta theta| (deg) = rad2deg(c * delta_tau / (d * cos(theta)))
    err_2us = np.rad2deg(c_spd * 2e-6 / (d_m * np.cos(theta_r)))
    err_5us = np.rad2deg(c_spd * 5e-6 / (d_m * np.cos(theta_r)))
    amp_factor = 1.0 / np.cos(theta_r)

    ax_end.axvspan(70.0, 86.0, color=TINT_RED, alpha=0.65, zorder=0)
    ax_end.plot(
        theta_deg,
        err_5us,
        color=RED,
        ls="--",
        lw=2.0,
        label=_t(lang, "固定时差误差 δτ = 5 μs", "Fixed TDOA jitter δτ = 5 μs"),
        zorder=4,
    )
    ax_end.plot(
        theta_deg,
        err_2us,
        color=BLUE,
        ls="-",
        lw=2.2,
        label=_t(lang, "固定时差误差 δτ = 2 μs", "Fixed TDOA jitter δτ = 2 μs"),
        zorder=4,
    )

    # Mark 0 deg vs 80 deg on 2 us curve
    e0 = float(np.rad2deg(c_spd * 2e-6 / d_m))  # 0.983 deg
    e80 = float(np.rad2deg(c_spd * 2e-6 / (d_m * math.cos(math.radians(80.0)))))  # 5.659 deg
    ax_end.scatter([0.0, 80.0], [e0, e80], color=BLUE, s=46, edgecolor=INK, lw=0.8, zorder=6)

    add_callout_box(
        ax_end,
        _t(lang, "法向 0°：1.0×\nδθ ≈ 0.98°", "Broadside 0°: 1.0×\nδθ ≈ 0.98°"),
        xy=(0.0, e0),
        xytext=(12.0, 5.2),
        color=GREEN,
        fontsize=8.3,
        rad=-0.16,
    )
    add_callout_box(
        ax_end,
        _t(lang, "端射 80°：放大 5.76×\nδθ ≈ 5.66°", "Endfire 80°: 5.76×\nδθ ≈ 5.66°"),
        xy=(80.0, e80),
        xytext=(34.0, 14.5),
        color=RED,
        fontsize=8.3,
        rad=0.14,
    )
    ax_end.text(
        78.0,
        21.8,
        _t(lang, "端射\n敏感区", "Endfire\nzone"),
        fontsize=8.2,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="top",
    )

    ax_end.set_xlim(-2.0, 86.0)
    ax_end.set_ylim(0.0, 24.5)
    ax_end.set_xticks([0, 20, 40, 60, 70, 80])
    ax_end.set_xticklabels(["0°", "20°", "40°", "60°", "70°", "80°"])
    ax_end.set_xlabel(_t(lang, "入射法向角 |θ| (°)", "Incidence angle |θ| (°)"))
    ax_end.set_ylabel(_t(lang, "测角误差 |δθ| ≈ (c / d cosθ)|δτ| (°)", "Bearing error |δθ| ≈ (c / d cosθ)|δτ| (°)"))
    ax_end.legend(loc="upper left", fontsize=8.3, frameon=True)
    return fig


# ---------------------------------------------------------------------------
# fig140: Three array hardware mismatches & diagonal-loading protection (1x3)
# ---------------------------------------------------------------------------
def build_fig140(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(1, 3, figsize=(9.5, 4.35), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.07, right=0.98, top=0.745, bottom=0.15, wspace=0.22)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "阵列三大硬件失配对 MVDR 波束的破坏与对角加载保护",
            "Three Hardware Mismatches on MVDR Beamforming & Diagonal Loading",
        ),
        y=0.968,
    )

    # Shared 6-mic ULA setup
    M = 6
    d = 0.04
    c_spd = 343.0
    pos_nom = np.arange(M, dtype=np.float64) * d
    theta_deg = np.linspace(-90.0, 90.0, 361)
    theta_rad = np.deg2rad(theta_deg)
    th_tar = 0.0
    th_int = math.radians(35.0)

    def _steer(freq: float, pos: np.ndarray, ang_rad: np.ndarray | float) -> np.ndarray:
        k = 2.0 * np.pi * freq / c_spd
        ang_arr = np.atleast_1d(ang_rad)
        # a_m = exp(+j k x_m sin(theta)) matching ch03 eq (3-1)
        return np.exp(1j * k * np.outer(pos, np.sin(ang_arr)))

    def _mvdr_weights(R: np.ndarray, a0: np.ndarray, dl: float = 0.0) -> np.ndarray:
        R_reg = R + dl * np.eye(len(a0))
        inv_a = np.linalg.solve(R_reg, a0)
        return inv_a / np.vdot(a0, inv_a)

    def _pattern_db(w: np.ndarray, A_true: np.ndarray) -> np.ndarray:
        resp = np.abs(w.conj() @ A_true)
        return 20.0 * np.log10(np.maximum(resp, 1e-4))

    snr_tar = 10.0  # +10 dB target in training covariance (causes self-cancellation on mismatch!)
    inr = 300.0     # strong interferer at +35 deg

    # ==================================================================
    # (a) Gain / Phase Mismatch (f = 2.5 kHz)
    # ==================================================================
    f_a = 2500.0
    A_nom_a = _steer(f_a, pos_nom, theta_rad)
    a0_a = _steer(f_a, pos_nom, th_tar)[:, 0]
    ai_a = _steer(f_a, pos_nom, th_int)[:, 0]

    # True mismatched gains & phases (~ ±1.2 dB, ±10 deg)
    g_amp = np.array([1.0, 1.14, 0.89, 1.12, 0.88, 1.09])
    g_ph = np.deg2rad(np.array([0.0, 11.0, -9.5, 10.0, -11.0, 8.5]))
    g_vec = g_amp * np.exp(1j * g_ph)
    A_true_a = g_vec[:, None] * A_nom_a
    a0_true_a = g_vec * a0_a
    ai_true_a = g_vec * ai_a

    # Covariance with target + interferer + white noise
    R_ideal_a = snr_tar * np.outer(a0_a, a0_a.conj()) + inr * np.outer(ai_a, ai_a.conj()) + np.eye(M)
    R_mis_a = snr_tar * np.outer(a0_true_a, a0_true_a.conj()) + inr * np.outer(ai_true_a, ai_true_a.conj()) + np.eye(M)

    w_id_a = _mvdr_weights(R_ideal_a, a0_a, dl=0.0)
    w_mis_a = _mvdr_weights(R_mis_a, a0_a, dl=0.0)
    w_dl_a = _mvdr_weights(R_mis_a, a0_a, dl=8.0)

    p_id_a = _pattern_db(w_id_a, A_nom_a)
    p_mis_a = _pattern_db(w_mis_a, A_true_a)
    p_dl_a = _pattern_db(w_dl_a, A_true_a)

    ax = axes[0]
    _style_axis_clean(ax)
    add_panel_label(ax, _t(lang, "(a) 幅相失配 (±1 dB, ±10°)", "(a) Gain/Phase Mismatch"), x=0.0, y=1.05, fontsize=10.2)
    ax.axvline(0.0, color=BLUE, ls=":", lw=1.0, zorder=1)
    ax.axvline(35.0, color=RED, ls=":", lw=1.0, zorder=1)
    ax.plot(theta_deg, p_id_a, color=BLUE, lw=1.7, ls="-", label=_t(lang, "理想无失配", "Ideal"), zorder=3)
    ax.plot(theta_deg, p_mis_a, color=RED, lw=1.85, ls="--", label=_t(lang, "失配无加载", "No loading"), zorder=4)
    ax.plot(theta_deg, p_dl_a, color=GREEN, lw=1.85, ls="-.", label=_t(lang, "对角加载保护", "Diag. loading"), zorder=5)

    # Annotate target self-cancellation dip at 0 deg
    dip_a = float(p_mis_a[180])
    ax.annotate(
        _t(lang, f"目标自消\n({dip_a:.1f} dB)", f"Target cancel\n({dip_a:.1f} dB)"),
        xy=(0.0, dip_a),
        xytext=(-82.0, -34.0),
        fontsize=8.0,
        fontweight="semibold",
        color=RED,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=TINT_RED, edgecolor=RED, lw=0.75),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.0, connectionstyle="arc3,rad=0.15"),
    )
    ax.set_ylabel(_t(lang, "波束响应 (dB)", "Beampattern (dB)"))

    # ==================================================================
    # (b) Mutual Coupling / Enclosure Scattering (f = 2.5 kHz)
    # ==================================================================
    idx_m = np.arange(M)
    dist_idx = np.abs(idx_m[:, None] - idx_m[None, :])
    C_mat = np.eye(M, dtype=np.complex128)
    C_mat[dist_idx == 1] = 0.24 * np.exp(1j * math.radians(48.0))
    C_mat[dist_idx == 2] = 0.08 * np.exp(1j * math.radians(-30.0))

    A_true_b = C_mat @ A_nom_a
    a0_true_b = C_mat @ a0_a
    ai_true_b = C_mat @ ai_a
    R_mis_b = snr_tar * np.outer(a0_true_b, a0_true_b.conj()) + inr * np.outer(ai_true_b, ai_true_b.conj()) + np.eye(M)

    # Compare naive MVDR (ignoring C), diagonally loaded MVDR, and ideal
    w_mis_b = _mvdr_weights(R_mis_b, a0_a, dl=0.0)
    w_dl_b = _mvdr_weights(R_mis_b, a0_a, dl=8.0)

    p_mis_b = _pattern_db(w_mis_b, A_true_b)
    p_dl_b = _pattern_db(w_dl_b, A_true_b)

    ax = axes[1]
    _style_axis_clean(ax)
    add_panel_label(ax, _t(lang, "(b) 互耦与外壳散射", "(b) Mutual Coupling"), x=0.0, y=1.05, fontsize=10.2)
    ax.axvline(0.0, color=BLUE, ls=":", lw=1.0, zorder=1)
    ax.axvline(35.0, color=RED, ls=":", lw=1.0, zorder=1)
    ax.plot(theta_deg, p_id_a, color=BLUE, lw=1.7, ls="-", zorder=3)
    ax.plot(theta_deg, p_mis_b, color=RED, lw=1.85, ls="--", zorder=4)
    ax.plot(theta_deg, p_dl_b, color=GREEN, lw=1.85, ls="-.", zorder=5)

    dip_b = float(p_mis_b[180])
    ax.annotate(
        _t(lang, "流形畸变致\n主瓣塌陷", "Manifold skew\ncollapses mainlobe"),
        xy=(0.0, dip_b),
        xytext=(-84.0, -34.0),
        fontsize=8.0,
        fontweight="semibold",
        color=RED,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=TINT_RED, edgecolor=RED, lw=0.75),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.0, connectionstyle="arc3,rad=0.15"),
    )

    # ==================================================================
    # (c) Element Position Tolerance at High Frequency (f = 4.0 kHz)
    # ==================================================================
    f_c = 4000.0
    pos_err = np.array([0.0, 0.0032, -0.0036, 0.0034, -0.0030, 0.0028])  # ~3 mm tolerance
    pos_true_c = pos_nom + pos_err

    A_nom_c = _steer(f_c, pos_nom, theta_rad)
    A_true_c = _steer(f_c, pos_true_c, theta_rad)
    a0_c = _steer(f_c, pos_nom, th_tar)[:, 0]
    ai_c = _steer(f_c, pos_nom, th_int)[:, 0]
    a0_true_c = _steer(f_c, pos_true_c, th_tar)[:, 0]
    ai_true_c = _steer(f_c, pos_true_c, th_int)[:, 0]
    # Note: for broadside target 0 deg, x-axis error doesn't shift phase at 0 deg;
    # place target at +20 deg and interferer at -35 deg so x-position error hits target phase!
    th_tar_c = math.radians(20.0)
    th_int_c = math.radians(-35.0)
    a0_c = _steer(f_c, pos_nom, th_tar_c)[:, 0]
    ai_c = _steer(f_c, pos_nom, th_int_c)[:, 0]
    a0_true_c = _steer(f_c, pos_true_c, th_tar_c)[:, 0]
    ai_true_c = _steer(f_c, pos_true_c, th_int_c)[:, 0]

    R_ideal_c = snr_tar * np.outer(a0_c, a0_c.conj()) + inr * np.outer(ai_c, ai_c.conj()) + np.eye(M)
    R_mis_c = snr_tar * np.outer(a0_true_c, a0_true_c.conj()) + inr * np.outer(ai_true_c, ai_true_c.conj()) + np.eye(M)

    w_id_c = _mvdr_weights(R_ideal_c, a0_c, dl=0.0)
    w_mis_c = _mvdr_weights(R_mis_c, a0_c, dl=0.0)
    w_dl_c = _mvdr_weights(R_mis_c, a0_c, dl=8.0)

    p_id_c = _pattern_db(w_id_c, A_nom_c)
    p_mis_c = _pattern_db(w_mis_c, A_true_c)
    p_dl_c = _pattern_db(w_dl_c, A_true_c)

    ax = axes[2]
    _style_axis_clean(ax)
    add_panel_label(ax, _t(lang, "(c) 位置公差 (±3 mm @ 4 kHz)", "(c) Position Error (±3 mm @ 4 kHz)"), x=0.0, y=1.05, fontsize=10.2)
    ax.axvline(20.0, color=BLUE, ls=":", lw=1.0, zorder=1)
    ax.axvline(-35.0, color=RED, ls=":", lw=1.0, zorder=1)
    ax.plot(theta_deg, p_id_c, color=BLUE, lw=1.7, ls="-", zorder=3)
    ax.plot(theta_deg, p_mis_c, color=RED, lw=1.85, ls="--", zorder=4)
    ax.plot(theta_deg, p_dl_c, color=GREEN, lw=1.85, ls="-.", zorder=5)

    idx_t20 = int(np.argmin(np.abs(theta_deg - 20.0)))
    dip_c = float(p_mis_c[idx_t20])
    ax.annotate(
        _t(lang, "加载恢复主瓣", "Loading restores\nmainlobe"),
        xy=(20.0, float(p_dl_c[idx_t20])),
        xytext=(-22.0, 5.5),
        fontsize=8.0,
        fontweight="semibold",
        color=GREEN,
        bbox=dict(boxstyle="round,pad=0.16", facecolor=TINT_GREEN, edgecolor=GREEN, lw=0.75),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.0, connectionstyle="arc3,rad=-0.12"),
    )

    for idx_ax, ax in enumerate(axes):
        ax.set_xlim(-90.0, 90.0)
        ax.set_ylim(-48.0, 12.0)
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.set_xticklabels(["−90°", "−45°", "0°", "+45°", "+90°"])
        ax.set_xlabel(_t(lang, "方位角 θ (°)", "Azimuth θ (°)"))
        if idx_ax > 0:
            ax.set_yticklabels([])

    # Shared compact legend under suptitle
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.52, 0.905),
        ncol=3,
        fontsize=8.6,
        frameon=True,
    )
    return fig


# ---------------------------------------------------------------------------
# Public registry, validation helpers, and CLI runner
# ---------------------------------------------------------------------------
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig127_two_mic_quickstart_intuition.png": build_fig127,
    "fig128_book_roadmap_tracks.png": build_fig128,
    "fig129_db_scale_noise_averaging.png": build_fig129,
    "fig130_stft_window_tradeoff.png": build_fig130,
    "fig131_hermitian_whitening_geometry.png": build_fig131,
    "fig132_gauss_newton_lm_step.png": build_fig132,
    "fig133_diffuse_coherence_sinc_j0.png": build_fig133,
    "fig134_speech_band_mems_aweight.png": build_fig134,
    "fig135_four_mic_coherent_6db.png": build_fig135,
    "fig136_schroeder_t60_critical_dist.png": build_fig136,
    "fig137_nearfield_wavefront_mismatch.png": build_fig137,
    "fig138_unified_3d_coordinates.png": build_fig138,
    "fig139_rank_ambiguity_endfire_error.png": build_fig139,
    "fig140_array_hardware_mismatch.png": build_fig140,
}


def check_english_no_cjk(fig: matplotlib.figure.Figure) -> list[str]:
    """Return any visible text strings containing CJK or fullwidth characters."""
    hits: list[str] = []
    for artist in fig.findobj(mtext.Text, include_self=True):
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if txt and _CJK_OR_FULLWIDTH_RE.search(txt):
            hits.append(txt.strip())
    return hits


def _matches_only(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_"):
            return True
    return False


def build_all(
    lang: str = "both",
    *,
    out_dir_zh: Path = ROOT / "figures",
    out_dir_en: Path = ROOT / "figures_en",
    only: list[str] | None = None,
    check_collisions: bool = True,
) -> dict[str, list[Path]]:
    """Build all (or filtered) figures in ``zh``, ``en``, or ``both``."""
    mode = str(lang).strip().lower()
    if mode == "both":
        langs = ("zh", "en")
    elif mode in ("zh", "en"):
        langs = (mode,)
    else:
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh', 'en', or 'both'.")

    results: dict[str, list[Path]] = {l: [] for l in langs}
    all_issues: list[str] = []

    for cur_lang in langs:
        out_dir = Path(out_dir_zh if cur_lang == "zh" else out_dir_en)
        out_dir.mkdir(parents=True, exist_ok=True)
        for fname in FIGURE_FILENAMES:
            if not _matches_only(fname, only):
                continue
            builder = FIGURE_BUILDERS[fname]
            fig = builder(cur_lang)

            # Enforce width cap
            w_in, h_in = fig.get_size_inches()
            if w_in > MAX_FIGURE_WIDTH + 1e-6:
                raise RuntimeError(f"{fname} ({cur_lang}) width {w_in:.2f} in > {MAX_FIGURE_WIDTH} in")

            if check_collisions:
                issues = check_figure_text_collisions(fig)
                if issues:
                    for item in issues:
                        all_issues.append(f"[{cur_lang}] {fname}: {item['detail']}")

            if cur_lang == "en":
                cjk_hits = check_english_no_cjk(fig)
                if cjk_hits:
                    all_issues.append(f"[en] {fname}: CJK/fullwidth residual: {cjk_hits}")

            meta = build_figure_metadata(
                SOURCE_SCRIPT_REL,
                fname,
                source_script_path=SOURCE_SCRIPT_PATH,
            )
            dest = save_book_figure(
                fig,
                out_dir / fname,
                dpi=DEFAULT_DPI,
                quantize=True,
                metadata=meta,
                bbox_inches="tight",
                pad_inches=0.12,
                facecolor=PAPER_BG,
                close=True,
            )
            results[cur_lang].append(dest)
            size_kib = dest.stat().st_size / 1024.0
            print(f"[{cur_lang}] {dest.relative_to(ROOT).as_posix()} ({size_kib:.1f} KiB)")

    if all_issues:
        summary = "\n".join(all_issues)
        raise RuntimeError(f"Figure verification failed ({len(all_issues)} issue(s)):\n{summary}")

    return results


def _parse_only(raw_only: list[str] | None) -> list[str] | None:
    if not raw_only:
        return None
    tokens: list[str] = []
    for item in raw_only:
        for part in item.split(","):
            tok = part.strip()
            if tok:
                tokens.append(tok)
    return tokens or None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build the 14 bilingual pedagogical tutorial figures (fig127–fig140)."
    )
    parser.add_argument(
        "--lang",
        choices=("zh", "en", "both"),
        default="both",
        help="Language version(s) to generate (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Filter by figure prefix or filename (e.g. --only fig127,fig138).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 14 canonical figure filenames and exit.",
    )
    parser.add_argument(
        "--no-check",
        action="store_true",
        help="Skip collision and CJK verification checks.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for idx, name in enumerate(FIGURE_FILENAMES, 127):
            print(f"{idx:3d}  {name}")
        return 0

    only_tokens = _parse_only(args.only)
    built = build_all(
        lang=args.lang,
        only=only_tokens,
        check_collisions=not args.no_check,
    )
    total = sum(len(v) for v in built.values())
    print(f"[pedagogy_figures_part1] Generated and verified {total} PNG file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
