# -*- coding: utf-8 -*-
"""Pedagogical tutorial figures — Part 1 (fig127–fig140, native bilingual).

Self-contained publication-grade Matplotlib builders for Quickstart (`00a`)
and Chapters 00–03. Each builder accepts ``lang: str = "zh"`` (``"zh"`` or
``"en"``) and returns a Matplotlib ``Figure`` styled via ``scripts/plot_style.py``
that passes strict Gate A–E layout validation (A4-equivalent font >= 7.0 pt,
raw font >= 8.5 pt, zero text/artist collisions, zero clipping, zero markup
hygiene or CJK-leak defects).

Exports:
    - ``FIGURE_FILENAMES``: ordered tuple of the 14 canonical PNG filenames.
    - ``FIGURE_BUILDERS``: ``dict[str, Callable[[str], matplotlib.figure.Figure]]``.
    - ``build_all(lang="both", ...)``: renders zh / en / both sets into
      ``figures/`` and/or ``figures_en/`` with full PNG provenance metadata
      and automated strict Gate A–E & language checks.

Usage (from repository root):
    .venv/bin/python scripts/pedagogy_figures_part1.py --lang both
    .venv/bin/python scripts/pedagogy_figures_part1.py --lang zh --only fig127,fig140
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
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        build_figure_metadata,
        check_figure_text_collisions,
        connect_nodes,
        draw_auto_box,
        place_top_legend,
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
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        build_figure_metadata,
        check_figure_text_collisions,
        connect_nodes,
        draw_auto_box,
        place_top_legend,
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

# Typography floor for W <= 9.0 in (at W=9.0 in, 7.0 * 9.0 / 6.5 = 9.692 pt)
FS_MIN = 9.8
FS_NOTE = 9.8
FS_AX_TITLE = 10.8
FS_SUP_MAIN = 13.5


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
    fontsize: float = FS_NOTE,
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
    """Orthographic 3D-to-2D projection with crisp vector geometry."""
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


def _frac_delay(sig: np.ndarray, tau_s: float, fs: float) -> np.ndarray:
    """Periodic fractional-sample delay matching quickstart_two_mic.py."""
    m = len(sig)
    f_axis = np.fft.rfftfreq(m, 1.0 / fs)
    ph = np.exp(-2j * np.pi * f_axis * tau_s)
    if m % 2 == 0:
        ph[-1] = ph[-1].real
    return np.fft.irfft(np.fft.rfft(sig) * ph, n=m)


def _light_tag_bbox(ec: str = BORDER, fc: str = AXES_BG, pad: float = 0.22) -> dict:
    """High-luminance opaque backing box so labels stay legible and Gate B clean."""
    return dict(
        boxstyle=f"round,pad={pad},rounding_size=0.18",
        facecolor=fc,
        edgecolor=ec,
        linewidth=0.85,
        alpha=0.96,
    )


# ---------------------------------------------------------------------------
# fig127: Two-mic quickstart intuition (1+2 layout)
# ---------------------------------------------------------------------------
def build_fig127(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.0, 5.45), dpi=DEFAULT_DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.08, 1.0],
        height_ratios=[1.0, 1.0],
        left=0.04,
        right=0.97,
        top=0.79,
        bottom=0.10,
        wspace=0.28,
        hspace=0.72,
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
        y=0.97,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a): Two-mic geometry ---
    ax_geo.set_xlim(-1.55, 1.72)
    ax_geo.set_ylim(-0.85, 2.20)
    ax_geo.set_aspect("equal")
    ax_geo.axis("off")
    ax_geo.set_title(
        _t(lang, "(a) 两麦平面波几何与路程差", "(a) Two-Mic Plane-Wave Geometry"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )

    # Coordinate axes
    _draw_arrow(ax_geo, (-1.35, 0.0), (1.35, 0.0), color=CHARCOAL, lw=1.2)
    _draw_arrow(ax_geo, (0.0, -0.18), (0.0, 1.88), color=CHARCOAL, lw=1.2, ls="--")
    ax_geo.text(1.42, 0.0, "$+x$", fontsize=10.0, fontweight="semibold", color=CHARCOAL, ha="left", va="center")
    ax_geo.text(
        0.0,
        1.96,
        _t(lang, "$+y$（正前方 $0^\\circ$）", "$+y$ (Broadside $0^\\circ$)"),
        fontsize=10.0,
        fontweight="semibold",
        color=CHARCOAL,
        ha="center",
        va="bottom",
    )

    # M1 and M2 positions
    m1 = np.array([-0.72, 0.0])
    m2 = np.array([+0.72, 0.0])
    for pt, lbl, sub in (
        (m1, "$M_1$", "$(-2\\ \\mathrm{cm})$"),
        (m2, "$M_2$", "$(+2\\ \\mathrm{cm})$"),
    ):
        ax_geo.add_patch(Circle(pt, 0.08, facecolor=BLUE, edgecolor=INK, lw=1.2, zorder=7))
        ax_geo.text(pt[0], -0.16, lbl, fontsize=10.2, fontweight="bold", color=BLUE, ha="center", va="top")
        ax_geo.text(pt[0], -0.36, sub, fontsize=FS_MIN, color=MUTED, ha="center", va="top")

    # Spacing bracket d = 4 cm
    ax_geo.plot([m1[0], m1[0]], [-0.58, -0.66], color=MUTED, lw=1.0)
    ax_geo.plot([m2[0], m2[0]], [-0.58, -0.66], color=MUTED, lw=1.0)
    _draw_arrow(ax_geo, (m1[0], -0.62), (m2[0], -0.62), color=MUTED, lw=1.0, arrowstyle="<->", mutation_scale=9)
    ax_geo.text(0.0, -0.71, "$d = 4\\ \\mathrm{cm}$", fontsize=FS_MIN, color=INK, ha="center", va="top")

    # Plane-wave incidence at theta = +30 deg from +y toward +x
    theta_rad = math.radians(30.0)
    u_vec = np.array([math.sin(theta_rad), math.cos(theta_rad)])
    t_vec = np.array([math.cos(theta_rad), -math.sin(theta_rad)])

    ray_end = 1.62 * u_vec
    _draw_arrow(ax_geo, (0.0, 0.0), tuple(ray_end), color=RED, lw=1.8, mutation_scale=13, zorder=6)
    ax_geo.text(
        ray_end[0] + 0.08,
        ray_end[1] - 0.05,
        _t(lang, "声源方向\n$\\theta = +30^\\circ$", "Source\n$\\theta = +30^\\circ$"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="center",
        bbox=_light_tag_bbox(RED, TINT_RED, pad=0.22),
        zorder=8,
    )

    # Angle arc from +y to ray
    arc = Arc((0.0, 0.0), 0.78, 0.78, angle=0.0, theta1=60.0, theta2=90.0, color=RED, lw=1.4, zorder=5)
    ax_geo.add_patch(arc)
    ax_geo.text(0.20, 0.50, "$\\theta$", fontsize=10.8, fontweight="semibold", color=RED, ha="center", va="center")

    # Parallel wavefront lines passing M2 and further out
    for s_off, alpha_wf, lw_wf in ((0.0, 0.95, 1.8), (0.45, 0.65, 1.3), (0.90, 0.45, 1.1)):
        center = m2 + s_off * u_vec
        p_a = center - 1.32 * t_vec
        p_b = center + 0.52 * t_vec
        ax_geo.plot([p_a[0], p_b[0]], [p_a[1], p_b[1]], color=BLUE, lw=lw_wf, alpha=alpha_wf, ls="-", zorder=3)

    # Extra path segment from M1 perpendicularly to wavefront passing M2
    proj_len = float(np.dot(m2 - m1, u_vec))
    foot_h = m1 + proj_len * u_vec
    ax_geo.plot([m1[0], foot_h[0]], [m1[1], foot_h[1]], color=AMBER, lw=2.8, zorder=6)
    ax_geo.scatter([foot_h[0]], [foot_h[1]], color=AMBER, edgecolor=INK, s=30, zorder=8)

    ra = 0.09
    ra_p1 = foot_h - ra * u_vec
    ra_p2 = ra_p1 + ra * t_vec
    ra_p3 = foot_h + ra * t_vec
    ax_geo.plot([ra_p1[0], ra_p2[0], ra_p3[0]], [ra_p1[1], ra_p2[1], ra_p3[1]], color=CHARCOAL, lw=1.0, zorder=6)

    draw_auto_box(
        ax_geo,
        -0.88,
        1.64,
        _t(lang, "入射平面波前", "Plane wavefronts"),
        fontsize=FS_MIN,
        facecolor=TINT_BLUE,
        edgecolor=BLUE,
        text_color=BLUE,
        lw=0.95,
        pad_px=(6.0, 4.0),
        zorder=8,
    )

    mid_path = 0.5 * (m1 + foot_h)
    add_callout_box(
        ax_geo,
        _t(
            lang,
            "多走路程 $d\\sin\\theta = 2.0\\ \\mathrm{cm}$\n时差 $\\tau_{12} = +58.3\\ \\mu\\mathrm{s}$",
            "Extra path $d\\sin\\theta = 2.0\\ \\mathrm{cm}$\nTDOA $\\tau_{12} = +58.3\\ \\mu\\mathrm{s}$",
        ),
        xy=(float(mid_path[0]), float(mid_path[1])),
        xytext=(-1.50, 0.96),
        color=AMBER,
        fontsize=FS_MIN,
        rad=-0.16,
        ha="left",
        facecolor=TINT_AMBER,
    )

    # --- Simulation 1 (Panel b): speech-colored spectrum showing GCC-PHAT sharpening ---
    fs = 16000.0
    c_spd = 343.0
    d_m = 0.04
    tau_true = d_m * math.sin(theta_rad) / c_spd  # +58.309 us
    n_sig = 32000

    rng_cc = np.random.default_rng(2025)
    raw_sp = rng_cc.standard_normal(n_sig)
    freqs = np.fft.rfftfreq(n_sig, 1.0 / fs)
    spec_sp = np.fft.rfft(raw_sp)
    tilt = np.where(freqs >= 120.0, 1.0 / (1.0 + (freqs / 650.0) ** 1.35), 0.0)
    s_col = np.fft.irfft(spec_sp * tilt, n=n_sig)
    s_col /= np.std(s_col)
    sigma_v = 10.0 ** (-6.0 / 20.0)
    x1_col = _frac_delay(s_col, tau_true, fs) + rng_cc.standard_normal(n_sig) * sigma_v
    x2_col = s_col + rng_cc.standard_normal(n_sig) * sigma_v

    n_fft = 2 * n_sig
    up = 16
    G12 = np.fft.rfft(x1_col, n_fft) * np.conj(np.fft.rfft(x2_col, n_fft))
    cc_phat = np.fft.irfft(G12 / (np.abs(G12) + 1e-12), n_fft * up)
    cc_raw = np.fft.irfft(G12, n_fft * up)

    max_lag_us = 150.0
    k_max = int(round((max_lag_us * 1e-6) * fs * up))
    lags = np.arange(-k_max, k_max + 1)
    lags_us = lags / (fs * up) * 1e6
    phat_norm = cc_phat[lags] / np.max(np.abs(cc_phat[lags]))
    raw_norm = cc_raw[lags] / np.max(np.abs(cc_raw[lags]))

    tau_phys = (d_m / c_spd) * 1e6
    k_phys = int(math.floor((d_m / c_spd) * fs * up))
    lags_phys = np.arange(-k_phys, k_phys + 1)
    tau_hat_s = lags_phys[int(np.argmax(cc_phat[lags_phys]))] / (fs * up)
    tau_hat_us = tau_hat_s * 1e6

    # --- Panel (b): GCC-PHAT peak ---
    _style_axis_clean(ax_gcc)
    ax_gcc.set_title(
        _t(lang, "(b) GCC-PHAT 时差搜峰", "(b) GCC-PHAT TDOA Peak"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    ax_gcc.fill_between([-tau_phys, tau_phys], -0.34, 1.24, facecolor=TINT_BLUE, edgecolor="none", alpha=0.48, zorder=0)
    ax_gcc.plot(
        lags_us,
        raw_norm,
        color=MUTED,
        ls="--",
        lw=1.45,
        label=_t(lang, "普通互相关", "Standard CC"),
        zorder=2,
    )
    ax_gcc.plot(
        lags_us,
        phat_norm,
        color=BLUE,
        ls="-",
        lw=1.9,
        label="GCC-PHAT",
        zorder=3,
    )
    ax_gcc.axvline(tau_hat_us, color=RED, ls=":", lw=1.25, zorder=4)
    ax_gcc.scatter([tau_hat_us], [1.0], color=RED, s=38, zorder=6)
    ax_gcc.annotate(
        _t(lang, f"峰值 {tau_hat_us:+.1f} μs", f"Peak {tau_hat_us:+.1f} μs"),
        xy=(tau_hat_us, 1.0),
        xytext=(-140.0, 0.36),
        fontsize=FS_MIN,
        color=RED,
        fontweight="semibold",
        bbox=_light_tag_bbox(RED, TINT_RED, pad=0.22),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=-0.16"),
        zorder=7,
    )
    ax_gcc.set_xlim(-max_lag_us, max_lag_us)
    ax_gcc.set_ylim(-0.34, 1.24)
    ax_gcc.set_xlabel(_t(lang, "候选时差 $\\tau_{12}$ (μs)", "Candidate lag $\\tau_{12}$ (μs)"), fontsize=10.0)
    ax_gcc.set_ylabel(_t(lang, "归一化相关", "Norm. corr."), fontsize=10.0)
    place_top_legend(ax_gcc, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Simulation 2 (Panel c): exact quickstart_two_mic.py broadband source (seed=2026) ---
    rng_bb = np.random.default_rng(2026)
    spec_bb = np.fft.rfft(rng_bb.standard_normal(n_sig))
    spec_bb[0] = 0.0
    spec_bb[-1] = 0.0
    s_bb = np.fft.irfft(spec_bb, n=n_sig)
    s_bb /= np.std(s_bb)
    v1_bb = sigma_v * rng_bb.standard_normal(n_sig)
    v2_bb = sigma_v * rng_bb.standard_normal(n_sig)
    s1_bb = _frac_delay(s_bb, tau_true, fs)
    s2_bb = s_bb
    x1_bb = s1_bb + v1_bb
    x2_bb = s2_bb + v2_bb

    # Estimate TDOA on broadband demo signal
    G_bb = np.fft.rfft(x1_bb, n_fft) * np.conj(np.fft.rfft(x2_bb, n_fft))
    phat_bb = G_bb / (np.abs(G_bb) + 1e-12)
    phat_bb[-1] *= 0.5
    cc_bb = up * np.fft.irfft(phat_bb, n_fft * up)
    tau_est_bb = float(lags_phys[int(np.argmax(cc_bb[lags_phys]))]) / (fs * up)

    s1_al = _frac_delay(s1_bb, -tau_est_bb, fs)
    v1_al = _frac_delay(v1_bb, -tau_est_bb, fs)
    snr_m1 = 10.0 * math.log10(float(np.mean(s1_bb**2)) / float(np.mean(v1_bb**2)))
    snr_m2 = 10.0 * math.log10(float(np.mean(s2_bb**2)) / float(np.mean(v2_bb**2)))
    snr_unaligned = 10.0 * math.log10(
        float(np.mean((0.5 * (s1_bb + s2_bb)) ** 2)) / float(np.mean((0.5 * (v1_bb + v2_bb)) ** 2))
    )
    snr_dsb = 10.0 * math.log10(
        float(np.mean((0.5 * (s1_al + s2_bb)) ** 2)) / float(np.mean((0.5 * (v1_al + v2_bb)) ** 2))
    )
    ideal_top = 0.5 * (snr_m1 + snr_m2) + 10.0 * math.log10(2.0)

    # --- Panel (c): Clear contrast between Unaligned comb-loss vs DSB Aligned +3.0 dB ---
    _style_axis_clean(ax_snr)
    ax_snr.set_title(
        _t(lang, "(c) 宽带实测：未对齐失真 vs DSB 对齐收益", "(c) Broadband SNR: Unaligned vs. DSB Aligned"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )
    cats = [
        _t(lang, "单麦 $M_1$", "Mic $M_1$"),
        _t(lang, "单麦 $M_2$", "Mic $M_2$"),
        _t(lang, "未对齐平均", "Unaligned"),
        _t(lang, "DSB 对齐", "DSB Aligned"),
    ]
    vals = [snr_m1, snr_m2, snr_unaligned, snr_dsb]
    bar_colors = [MUTED, MUTED, RED, GREEN]
    x_pos = np.arange(len(cats))
    bars = ax_snr.bar(x_pos, vals, width=0.52, color=bar_colors, edgecolor=INK, lw=0.95, zorder=3)
    for bar, v in zip(bars, vals):
        ax_snr.text(
            bar.get_x() + bar.get_width() / 2.0,
            v + 0.35,
            f"{v:.2f} dB",
            ha="center",
            va="bottom",
            fontsize=FS_MIN,
            fontweight="semibold",
            color=INK,
        )

    ax_snr.axhline(ideal_top, color=GREEN, ls="--", lw=1.25, alpha=0.85, zorder=2)
    ax_snr.text(
        -0.36,
        ideal_top + 0.55,
        _t(lang, "理论上限 +3.01 dB", "Ideal +3.01 dB"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="bottom",
    )
    ax_snr.set_xticks(x_pos)
    ax_snr.set_xticklabels(cats, fontsize=FS_MIN)
    ax_snr.set_ylim(0.0, 12.6)
    ax_snr.set_yticks([0, 3, 6, 9, 12])
    ax_snr.set_ylabel(_t(lang, "输出 SNR (dB)", "Output SNR (dB)"), fontsize=10.0)
    return fig


# ---------------------------------------------------------------------------
# fig128: Book roadmap (4 intuitive gates + 3 tracks matching 00a_quickstart)
# ---------------------------------------------------------------------------
def build_fig128(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, ax = plt.subplots(figsize=(9.0, 5.85), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.015, right=0.985, top=0.895, bottom=0.025)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 6.7)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全书四道前置关卡与三条定制学习路线",
            "Four Prerequisite Gates and Three Curated Study Tracks",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    # Section 1 banner
    ax.text(
        0.15,
        6.42,
        _t(lang, "一、四道前置关卡与核心任务解锁链（先直觉、后推导、专题按需查）", "1. Four Prerequisite Gates & Core Tasks (Intuition First, Topics On-Demand)"),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="center",
    )

    # Four Gate cards across top band (y = 3.65 .. 6.12)
    gates = [
        (
            0.15,
            2.12,
            "1A",
            BLUE,
            TINT_BLUE,
            _t(lang, "实数与直觉", "Real Basics"),
            _t(lang, "方向角 · 分贝标尺\n多麦噪声平均", "Angles · dB Scale\nNoise Averaging"),
            _t(lang, "解锁：第 1 章\n与第 11 章选型概览", "Unlocks: Ch. 1 &\nCh. 11 Selection"),
            False,
        ),
        (
            2.49,
            2.12,
            "1B",
            GREEN,
            TINT_GREEN,
            _t(lang, "波形与时频", "Waves & STFT"),
            _t(lang, "球面波 · 相位差\n滑窗时频分析", "Spherical · Phase\nTime–Freq Framing"),
            _t(lang, "解锁：第 2～3 章\n声学模型与布局", "Unlocks: Ch. 2–3\nModel & Geometry"),
            False,
        ),
        (
            4.83,
            2.78,
            "2",
            AMBER,
            TINT_AMBER,
            _t(lang, "核心算法底座 (2A–2C)", "Core Engine (2A–2C)"),
            _t(
                lang,
                "空间定位投影 · 方向滤波\n回声抵消 · 去混响估计",
                "Spatial Projection · Filtering\nEcho Cancel · Dereverb",
            ),
            _t(
                lang,
                "解锁：第 4～11 章\n定位·波束·AEC·WPE·分离·实时",
                "Unlocks: Ch. 4–11\nDOA·BF·AEC·WPE·Sep·DSP",
            ),
            False,
        ),
        (
            7.83,
            2.02,
            "3",
            PURPLE,
            TINT_PURPLE,
            _t(lang, "按需专题箱", "On-Demand"),
            _t(lang, "四坐标系 · 三维旋转\n球面声场与优化", "4-Coords · 3D Rot.\nSpherical & Opt."),
            _t(lang, "解锁：附录 C 与\n第 12～15 章专题", "Unlocks: App. C &\nCh. 12–15 Topics"),
            True,
        ),
    ]

    for gx, gw, code, col, tint, title, task_txt, unlock_txt, dashed in gates:
        ls = "--" if dashed else "-"
        _draw_card(ax, gx, 3.62, gw, 2.52, "", fc=tint, ec=col, lw=1.4, ls=ls, radius=0.10, zorder=2)
        add_step_badge(ax, gx + 0.28, 5.84, code, color=col, fontsize=FS_MIN, zorder=6)
        ax.text(
            gx + 0.56,
            5.84,
            title,
            fontsize=FS_MIN,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
            zorder=6,
        )
        _draw_card(
            ax,
            gx + 0.08,
            4.64,
            gw - 0.16,
            0.90,
            task_txt,
            fc=AXES_BG,
            ec=BORDER,
            lw=0.9,
            radius=0.06,
            fontsize=FS_MIN,
            tc=INK,
            linespacing=1.24,
            zorder=4,
        )
        ax.text(
            gx + gw / 2.0,
            4.10,
            unlock_txt,
            fontsize=FS_MIN,
            color=INK,
            ha="center",
            va="center",
            linespacing=1.22,
            zorder=5,
        )

    # Dependency arrows between gates
    _draw_arrow(ax, (2.28, 5.08), (2.48, 5.08), color=INK, lw=1.6, mutation_scale=11)
    _draw_arrow(ax, (4.62, 5.08), (4.82, 5.08), color=INK, lw=1.6, mutation_scale=11)
    _draw_arrow(ax, (7.62, 5.08), (7.82, 5.08), color=PURPLE, lw=1.5, ls="--", mutation_scale=11)

    # Divider
    ax.plot([0.15, 9.85], [3.34, 3.34], color=BORDER, lw=1.0, ls=":")

    # Section 2 banner: Three Reader Tracks strictly aligned with 00a_quickstart.md
    ax.text(
        0.15,
        3.05,
        _t(lang, "二、三条定制学习路线（与入门前哨路线表 100% 同步）", "2. Three Curated Study Tracks (Aligned with Quickstart Guide)"),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="center",
    )

    # Three spacious rows: y = 2.05, 1.10, 0.15, height = 0.78
    tracks = [
        (
            2.02,
            BLUE,
            TINT_BLUE,
            _t(lang, "路线 1：周末直觉速通\n约 6 小时", "Track 1: Weekend\n~6 hours"),
            [
                (2.68, 2.38, _t(lang, "前哨 + 1A $\\to$ 第 1 / 11 章", "Quickstart + 1A $\\to$ Ch. 1/11"), False),
            ],
            _t(lang, "跳过大矩阵推导，建立分贝、多麦降噪与产品选型直觉", "Skip heavy matrices; build dB, averaging & spec intuition"),
        ),
        (
            1.08,
            GREEN,
            TINT_GREEN,
            _t(lang, "路线 2：核心算法工程师\n约 4 周", "Track 2: Core Engineer\n~4 weeks"),
            [
                (2.68, 4.45, _t(lang, "1A $\\to$ 1B $\\to$ 2A–2C：第 1～11 章核心主干", "1A $\\to$ 1B $\\to$ 2A–2C: Ch. 1–11 Core Pipeline"), False),
            ],
            _t(lang, "定位·波束·AEC·WPE·实时", "DOA · BF · AEC · WPE"),
        ),
        (
            0.14,
            PURPLE,
            TINT_PURPLE,
            _t(lang, "路线 3：前沿研究与通读\n长期精读", "Track 3: Frontier & Full\nLong-term"),
            [
                (2.68, 4.90, _t(lang, "核心主线（第 1～11 章）", "Core Pipeline (Ch. 1–11)"), False),
                (7.72, 2.04, _t(lang, "+ 关卡 3 与 12～15 章", "+ Gate 3 & Ch. 12–15"), True),
            ],
            "",
        ),
    ]

    row_h = 0.76
    for row_y, col, tint, role_txt, segs, note in tracks:
        _draw_card(
            ax,
            0.15,
            row_y,
            2.35,
            row_h,
            role_txt,
            fc=tint,
            ec=col,
            tc=INK,
            lw=1.2,
            radius=0.08,
            fontsize=FS_MIN,
            fontweight="semibold",
            linespacing=1.22,
            zorder=3,
        )
        _draw_card(
            ax,
            2.60,
            row_y,
            7.25,
            row_h,
            "",
            fc=AXES_BG,
            ec=GRID,
            lw=0.9,
            radius=0.08,
            zorder=2,
        )
        for bx, bw, stxt, is_opt in segs:
            _draw_card(
                ax,
                bx,
                row_y + 0.08,
                bw,
                row_h - 0.16,
                stxt,
                fc=tint if is_opt else col,
                ec=col,
                tc=col if is_opt else "#FFFFFF",
                lw=1.1,
                ls="--" if is_opt else "-",
                radius=0.07,
                fontsize=FS_MIN,
                fontweight="semibold",
                zorder=4,
            )
        if note:
            last_x = segs[-1][0] + segs[-1][1]
            ax.text(
                last_x + 0.14,
                row_y + row_h / 2.0,
                note,
                fontsize=FS_MIN,
                color=MUTED,
                ha="left",
                va="center",
                zorder=5,
            )

    return fig


# ---------------------------------------------------------------------------
# fig129: dB power/amplitude dual scale + 20 log10(M) vs 10 log10(M) SNR gap
# ---------------------------------------------------------------------------
def build_fig129(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.75), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.77, bottom=0.14, wspace=0.28)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分贝功率与幅度双刻度对照及多麦同相叠加增益",
            "Power vs. Amplitude dB Scales and Coherent Array SNR Gain",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a): 10 log10 vs 20 log10 dual ruler ---
    _style_axis_clean(ax1)
    ax1.set_title(
        _t(lang, "(a) 功率比 $10\\log_{10}$ 与幅度比 $20\\log_{10}$", "(a) Power $10\\log_{10}$ vs. Amp. $20\\log_{10}$"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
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
        label=_t(lang, "幅度比 $20\\log_{10}(A/A_0)$", "Amp. $20\\log_{10}(A/A_0)$"),
        zorder=3,
    )
    ax1.semilogx(
        ratios,
        db_pow,
        color=BLUE,
        ls="-",
        lw=2.1,
        label=_t(lang, "功率比 $10\\log_{10}(P/P_0)$", "Power $10\\log_{10}(P/P_0)$"),
        zorder=4,
    )

    key_r = np.array([0.5, 2.0, 10.0])
    ax1.scatter(key_r, 10.0 * np.log10(key_r), color=BLUE, s=38, zorder=6)
    ax1.scatter(key_r, 20.0 * np.log10(key_r), color=RED, marker="s", s=36, zorder=6)
    ax1.plot([0.5, 0.5], [-6.02, -3.01], color=AMBER, lw=1.7, zorder=5)
    ax1.plot([2.0, 2.0], [3.01, 6.02], color=AMBER, lw=1.7, zorder=5)
    ax1.plot([10.0, 10.0], [10.0, 20.0], color=AMBER, lw=1.7, zorder=5)

    add_callout_box(
        ax1,
        _t(lang, "$2\\times$：功率 $+3.0\\ \\mathrm{dB}$\n幅度 $+6.0\\ \\mathrm{dB}$", "$2\\times$: $+3.0\\ \\mathrm{dB}$ pow\n$+6.0\\ \\mathrm{dB}$ amp"),
        xy=(2.0, 6.02),
        xytext=(0.125, 22.0),
        color=AMBER,
        fontsize=FS_MIN,
        rad=-0.16,
    )
    add_callout_box(
        ax1,
        _t(lang, "$10\\times$：功率 $+10\\ \\mathrm{dB}$\n幅度 $+20\\ \\mathrm{dB}$", "$10\\times$: $+10\\ \\mathrm{dB}$ pow\n$+20\\ \\mathrm{dB}$ amp"),
        xy=(10.0, 10.0),
        xytext=(3.2, -16.5),
        color=BLUE,
        fontsize=FS_MIN,
        rad=0.14,
    )

    ax1.set_xlim(0.1, 100.0)
    ax1.set_ylim(-26.0, 44.0)
    ax1.set_xticks([0.1, 0.5, 1.0, 2.0, 10.0, 100.0])
    ax1.set_xticklabels(["0.1", "0.5", "1", "2", "10", "100"], fontsize=FS_MIN)
    ax1.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax1.set_xlabel(_t(lang, "线性比值 ($P/P_0$ 或 $A/A_0$)", "Linear ratio ($P/P_0$ or $A/A_0$)"), fontsize=10.2)
    ax1.set_ylabel(_t(lang, "分贝值 (dB)", "Level (dB)"), fontsize=10.2)
    place_top_legend(ax1, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (b): 20 log10(M) coherent signal vs 10 log10(M) uncorrelated noise ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) 同相信号 $20\\log_{10}M$ 与噪声 $10\\log_{10}M$", "(b) Coherent $20\\log_{10}M$ vs. Noise $10\\log_{10}M$"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    m_cont = np.logspace(0.0, np.log10(16.0), 300)
    sig_db = 20.0 * np.log10(m_cont)
    noi_db = 10.0 * np.log10(m_cont)
    m_pts = np.array([1.0, 2.0, 4.0, 8.0, 16.0])
    sig_pts = 20.0 * np.log10(m_pts)
    noi_pts = 10.0 * np.log10(m_pts)

    ax2.fill_between(m_cont, noi_db, sig_db, color=TINT_GREEN, alpha=0.65, zorder=1)
    ax2.semilogx(
        m_cont,
        sig_db,
        color=BLUE,
        ls="-",
        lw=2.2,
        label=_t(lang, "同相目标 $20\\log_{10}M$", "Target $20\\log_{10}M$"),
        zorder=4,
    )
    ax2.semilogx(
        m_cont,
        noi_db,
        color=RED,
        ls="--",
        lw=2.1,
        label=_t(lang, "独立白噪 $10\\log_{10}M$", "Noise $10\\log_{10}M$"),
        zorder=4,
    )
    ax2.scatter(m_pts, sig_pts, color=BLUE, s=42, zorder=6)
    ax2.scatter(m_pts, noi_pts, color=RED, marker="s", s=38, zorder=6)

    # Vertical double arrows showing the exact net SNR gain 10 log10(M)
    gap_specs = [
        (2.0, 3.01, 6.02, "+3.0 dB", 0.0, -3.3),
        (4.0, 6.02, 12.04, "+6.0 dB", 0.0, 0.0),
        (8.0, 9.03, 18.06, "+9.0 dB", 0.0, 0.0),
        (16.0, 12.04, 24.08, "+12.0 dB", -0.34, 0.0),
    ]
    for mv, y_lo, y_hi, txt, dx_log, dy_off in gap_specs:
        _draw_arrow(
            ax2,
            (mv, y_lo + 0.5),
            (mv, y_hi - 0.5),
            color=GREEN,
            lw=1.7,
            arrowstyle="<->",
            mutation_scale=9.5,
            zorder=5,
        )
        if mv == 2.0:
            ax2.text(
                2.05,
                1.35,
                "+3.0 dB",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=GREEN,
                ha="left",
                va="center",
                bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.16),
                zorder=7,
            )
        elif mv == 16.0:
            ax2.text(
                14.9,
                18.0,
                "+12.0 dB",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=GREEN,
                ha="right",
                va="center",
                bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.18),
                zorder=7,
            )
        elif mv == 4.0:
            ax2.text(
                3.7,
                9.2,
                "+6.0",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=GREEN,
                ha="right",
                va="center",
                bbox=_light_tag_bbox(GREEN, PAPER_BG, pad=0.14),
                zorder=7,
            )
        else:
            ax2.text(
                7.4,
                13.6,
                "+9.0",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=GREEN,
                ha="right",
                va="center",
                bbox=_light_tag_bbox(GREEN, PAPER_BG, pad=0.14),
                zorder=7,
            )

    ax2.text(
        1.04,
        22.5,
        _t(lang, "竖直落差 = 净 SNR 增益\n$10\\log_{10}M$（每翻倍 $+3.01\\ \\mathrm{dB}$）", "Vertical gap = Net SNR gain\n$10\\log_{10}M$ ($+3.01\\ \\mathrm{dB}$ / double)"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.22),
        zorder=8,
    )

    ax2.set_xlim(0.92, 18.5)
    ax2.set_ylim(-1.0, 27.5)
    ax2.set_xticks([1, 2, 4, 8, 16])
    ax2.set_xticklabels(["1", "2", "4", "8", "16"], fontsize=FS_MIN)
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "麦克风数量 $M$（对数等倍距）", "Number of microphones $M$ (log scale)"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "相对单麦功率增益 (dB)", "Power gain rel. to 1 mic (dB)"), fontsize=10.2)
    place_top_legend(ax2, ncol=2, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig130: STFT sliding window COLA + Window mainlobe/sidelobe tradeoff
# ---------------------------------------------------------------------------
def build_fig130(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.75), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.74, bottom=0.14, wspace=0.26)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "STFT 滑窗重叠相加（COLA）与窗函数主瓣—旁瓣权衡",
            "STFT Overlap-Add (COLA) and Window Mainlobe–Sidelobe Trade-off",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a): 50% overlap Hann COLA ---
    _style_axis_clean(ax1)
    ax1.set_title(
        _t(lang, "(a) 50% 重叠 Hann 窗满足 COLA", "(a) 50%-Overlap Hann Satisfying COLA"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    N = 64
    H = N // 2
    n_frames = 5
    total_len = (n_frames - 1) * H + N
    t_idx = np.arange(total_len)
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
            label=_t(lang, "各帧 Hann 窗", "Hann frames") if l_idx == 0 else None,
            zorder=3,
        )

    ax1.plot(
        t_idx,
        w_sum,
        color=GREEN,
        lw=2.3,
        label=_t(lang, "重叠总和 $\\sum w[n-\\ell H]=1$", "Sum $\\sum w[n-\\ell H]=1$"),
        zorder=5,
    )
    ax1.axvspan(H, total_len - H, facecolor=TINT_GREEN, edgecolor="none", lw=0.0, alpha=0.32, zorder=0)

    _draw_arrow(ax1, (H, 1.13), (H + N, 1.13), color=BLUE, lw=1.3, arrowstyle="<->", mutation_scale=9)
    ax1.text(H + N / 2.0, 1.18, _t(lang, "窗长 $N$", "Frame $N$"), fontsize=FS_MIN, color=BLUE, fontweight="semibold", ha="center", va="bottom")

    _draw_arrow(ax1, (2 * H, 0.55), (3 * H, 0.55), color=RED, lw=1.35, arrowstyle="<->", mutation_scale=9)
    ax1.text(
        2.5 * H,
        0.62,
        _t(lang, "帧移 $H=N/2$", "Hop $H=N/2$"),
        fontsize=FS_MIN,
        color=RED,
        fontweight="semibold",
        ha="center",
        va="bottom",
        bbox=_light_tag_bbox(RED, PAPER_BG, pad=0.18),
        zorder=6,
    )

    ax1.text(
        total_len / 2.0,
        0.16,
        _t(lang, "稳态重构区（零幅值波动）", "Exact COLA interior (flat = 1.0)"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=_light_tag_bbox(GREEN, PAPER_BG, pad=0.22),
        zorder=7,
    )
    ax1.set_xlim(0, total_len - 1)
    ax1.set_ylim(0.0, 1.40)
    ax1.set_xticks([0, H, 2 * H, 3 * H, 4 * H, 5 * H])
    ax1.set_xticklabels(["0", "$H$", "$2H$", "$3H$", "$4H$", "$5H$"], fontsize=FS_MIN)
    ax1.set_xlabel(_t(lang, "时间轴（以帧移 $H$ 为步进）", "Time index (in hops $H$)"), fontsize=10.2)
    ax1.set_ylabel(_t(lang, "窗权重幅度", "Window amplitude"), fontsize=10.2)
    place_top_legend(ax1, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (b): Frequency responses of 4 windows ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) 四类窗函数频谱主瓣与旁瓣", "(b) Window Mainlobe & Sidelobe Spectra"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    n_win = 64
    n_fft = 4096
    n_arr = np.arange(n_win)
    windows = [
        (_t(lang, "矩形 (−13 dB)", "Rect (−13 dB)"), np.ones(n_win), RED, ":"),
        ("Hann (−31 dB)", 0.5 - 0.5 * np.cos(2.0 * np.pi * n_arr / n_win), BLUE, "-"),
        ("Hamming (−43 dB)", 0.54 - 0.46 * np.cos(2.0 * np.pi * n_arr / n_win), AMBER, "--"),
        ("Blackman (−58 dB)", 0.42 - 0.5 * np.cos(2.0 * np.pi * n_arr / n_win) + 0.08 * np.cos(4.0 * np.pi * n_arr / n_win), PURPLE, "-."),
    ]
    bin_axis = np.fft.rfftfreq(n_fft, d=1.0) * n_win
    keep = bin_axis <= 10.0

    for label, win, col, ls in windows:
        W = np.abs(np.fft.rfft(win, n_fft))
        W_db = 20.0 * np.log10(np.maximum(W / W[0], 1e-6))
        ax2.plot(bin_axis[keep], W_db[keep], color=col, ls=ls, lw=1.8, label=label)

    add_callout_box(
        ax2,
        _t(lang, "主瓣窄 $\\to$ 频率分辨高\n旁瓣高 $\\to$ 频谱泄漏重", "Narrow mainlobe: sharp\nHigh sidelobe: leakage"),
        xy=(1.45, -13.3),
        xytext=(3.6, -3.5),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )
    ax2.set_xlim(0.0, 10.0)
    ax2.set_ylim(-86.0, 16.0)
    ax2.set_xlabel(_t(lang, "归一化频偏（频点间隔 $\\Delta f = f_s/N$）", "Norm. freq. offset (bins $\\Delta f = f_s/N$)"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "归一化幅度响应 (dB)", "Norm. magnitude (dB)"), fontsize=10.2)
    place_top_legend(ax2, ncol=2, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig131: Hermitian covariance ellipse -> R^{-1/2} pre-whitening 3-step flow
# ---------------------------------------------------------------------------
def build_fig131(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(1, 3, figsize=(9.0, 4.35), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.075, right=0.975, top=0.74, bottom=0.155, wspace=0.36)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "厄米协方差椭圆与对称预白化 $\\mathbf{R}^{-1/2}$ 三步几何流",
            "Hermitian Covariance Ellipse & 3-Step $\\mathbf{R}^{-1/2}$ Pre-Whitening",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    phi = math.radians(34.0)
    U = np.array([[math.cos(phi), -math.sin(phi)], [math.sin(phi), math.cos(phi)]])
    lam = np.array([3.6, 0.45])
    sqrt_lam = np.sqrt(lam)
    R_half = U @ np.diag(sqrt_lam) @ U.T
    R_inv_half = U @ np.diag(1.0 / sqrt_lam) @ U.T

    rng = np.random.default_rng(7)
    z_white = rng.standard_normal((2, 240))
    x_corr = R_half @ z_white
    x_rot = U.T @ x_corr
    x_wh = R_inv_half @ x_corr

    ang = np.linspace(0.0, 2.0 * np.pi, 240)
    circ = np.vstack([np.cos(ang), np.sin(ang)])

    a_orig = np.array([1.25, 1.35])
    a_rot = U.T @ a_orig
    a_wh = R_inv_half @ a_orig

    titles = [
        _t(lang, "01 倾斜椭圆噪声云", "01 Tilted Noise Cloud"),
        _t(lang, "02 主轴对齐 $\\mathbf{U}^H\\vec{x}$", "02 Align $\\mathbf{U}^H\\vec{x}$"),
        _t(lang, "03 各向同性圆 $\\mathbf{R}^{-1/2}\\vec{x}$", "03 Isotropic $\\mathbf{R}^{-1/2}\\vec{x}$"),
    ]
    xlabels = [
        _t(lang, "通道 1 ($x_1$)", "Ch. 1 ($x_1$)"),
        _t(lang, "主轴 1 ($\\vec{u}_1^H\\vec{x}$)", "Axis 1 ($\\vec{u}_1^H\\vec{x}$)"),
        _t(lang, "白化轴 1 ($\\tilde{x}_1$)", "White 1 ($\\tilde{x}_1$)"),
    ]
    ylabels = [
        _t(lang, "通道 2 ($x_2$)", "Ch. 2 ($x_2$)"),
        _t(lang, "主轴 2 ($\\vec{u}_2^H\\vec{x}$)", "Axis 2 ($\\vec{u}_2^H\\vec{x}$)"),
        _t(lang, "白化轴 2 ($\\tilde{x}_2$)", "White 2 ($\\tilde{x}_2$)"),
    ]
    clouds = [x_corr, x_rot, x_wh]
    ell_mats = [R_half, np.diag(sqrt_lam), np.eye(2)]
    a_vecs = [a_orig, a_rot, a_wh]
    badge_cols = [RED, AMBER, GREEN]

    for idx, ax in enumerate(axes):
        _style_axis_clean(ax)
        ax.set_aspect("equal")
        ax.set_xlim(-4.5, 4.5)
        ax.set_ylim(-4.5, 4.5)
        ax.axhline(0.0, color=BORDER, lw=0.9, zorder=1)
        ax.axvline(0.0, color=BORDER, lw=0.9, zorder=1)

        pts = clouds[idx]
        ax.scatter(pts[0], pts[1], s=8, color=BLUE, alpha=0.28, edgecolors="none", zorder=2)

        M_e = ell_mats[idx]
        for scale, ls_e, lw_e in ((1.0, "-", 1.9), (2.0, "--", 1.25)):
            e_xy = M_e @ (scale * circ)
            ax.plot(e_xy[0], e_xy[1], color=BLUE if idx < 2 else GREEN, ls=ls_e, lw=lw_e, zorder=4)

        if idx == 0:
            v1 = sqrt_lam[0] * U[:, 0]
            v2 = sqrt_lam[1] * U[:, 1]
            _draw_arrow(ax, (0.0, 0.0), (float(v1[0]), float(v1[1])), color=RED, lw=1.9, mutation_scale=11, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (float(v2[0]), float(v2[1])), color=PURPLE, lw=1.9, mutation_scale=11, zorder=6)
            ax.text(
                2.25,
                -0.85,
                "$\\sqrt{\\lambda_1}\\vec{u}_1$",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=RED,
                ha="center",
                va="top",
                bbox=_light_tag_bbox(RED, PAPER_BG, pad=0.15),
                zorder=8,
            )
            ax.text(
                -2.05,
                2.55,
                "$\\sqrt{\\lambda_2}\\vec{u}_2$",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=PURPLE,
                ha="center",
                va="bottom",
                bbox=_light_tag_bbox(PURPLE, PAPER_BG, pad=0.15),
                zorder=8,
            )
        elif idx == 1:
            _draw_arrow(ax, (0.0, 0.0), (float(sqrt_lam[0]), 0.0), color=RED, lw=1.9, mutation_scale=11, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (0.0, float(sqrt_lam[1])), color=PURPLE, lw=1.9, mutation_scale=11, zorder=6)
            ax.text(
                2.85,
                -1.35,
                "$\\sqrt{\\lambda_1}$",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=RED,
                ha="center",
                va="top",
                bbox=_light_tag_bbox(RED, PAPER_BG, pad=0.14),
                zorder=8,
            )
            ax.text(
                -2.35,
                2.35,
                "$\\sqrt{\\lambda_2}$",
                fontsize=FS_MIN,
                fontweight="semibold",
                color=PURPLE,
                ha="center",
                va="bottom",
                bbox=_light_tag_bbox(PURPLE, PAPER_BG, pad=0.14),
                zorder=8,
            )
        else:
            _draw_arrow(ax, (0.0, 0.0), (1.0, 0.0), color=GREEN, lw=1.8, mutation_scale=10, zorder=6)
            _draw_arrow(ax, (0.0, 0.0), (0.0, 1.0), color=GREEN, lw=1.8, mutation_scale=10, zorder=6)
            ax.text(
                0.0,
                -3.40,
                _t(lang, "单位圆 $\\tilde{\\mathbf{R}} = \\mathbf{I}$", "Unit circle $\\tilde{\\mathbf{R}} = \\mathbf{I}$"),
                fontsize=FS_MIN,
                color=GREEN,
                fontweight="semibold",
                ha="center",
                va="center",
                bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.22),
                zorder=8,
            )

        av = a_vecs[idx]
        av_draw = av if idx < 2 else av * 1.45
        _draw_arrow(ax, (0.0, 0.0), (float(av_draw[0]), float(av_draw[1])), color=AMBER, lw=2.0, mutation_scale=12, zorder=7)
        lbl_a = "$\\vec{a}$" if idx == 0 else ("$\\mathbf{U}^H\\vec{a}$" if idx == 1 else "$\\mathbf{R}^{-1/2}\\vec{a}$")
        lbl_pos = (
            (1.95, 3.15)
            if idx == 0
            else ((2.35, 3.05) if idx == 1 else (0.15, 3.40))
        )
        ax.text(
            lbl_pos[0],
            lbl_pos[1],
            lbl_a,
            fontsize=FS_MIN,
            fontweight="bold",
            color=AMBER,
            ha="center",
            va="center",
            bbox=_light_tag_bbox(AMBER, TINT_AMBER, pad=0.16),
            zorder=8,
        )

        ax.set_title(titles[idx], fontsize=10.4, fontweight="semibold", color=badge_cols[idx], pad=10)
        ax.set_xlabel(xlabels[idx], fontsize=FS_MIN)
        ax.set_ylabel(ylabels[idx], fontsize=FS_MIN, labelpad=2.0)
        ax.set_xticks([-4, -2, 0, 2, 4])
        ax.set_yticks([-4, -2, 0, 2, 4])

    # Inter-panel transform badges placed cleanly above subplot titles
    for x_mid, lbl in ((0.365, "$\\mathbf{U}^H \\to$"), (0.688, "$\\mathbf{\\Lambda}^{-1/2} \\to$")):
        fig.text(
            x_mid,
            0.848,
            lbl,
            fontsize=FS_MIN,
            fontweight="semibold",
            color=CHARCOAL,
            ha="center",
            va="center",
            bbox=_light_tag_bbox(BORDER, TINT_NEUTRAL, pad=0.22),
        )

    return fig


# ---------------------------------------------------------------------------
# fig132: Gauss-Newton overshoot vs Levenberg-Marquardt damping trajectory
# ---------------------------------------------------------------------------
def build_fig132(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.75), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.76, bottom=0.14, wspace=0.28)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "非线性最小二乘：高斯–牛顿过冲与 LM 阻尼轨迹",
            "Nonlinear Least Squares: Gauss–Newton Overshoot vs. LM Damping",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    beta = 2.8

    def _res_jac(pt: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        x, y = float(pt[0]), float(pt[1])
        r = np.array([1.0 - x, beta * (y - x * x)])
        J = np.array([[-1.0, 0.0], [-2.0 * beta * x, beta]])
        return r, J

    def _cost(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
        return 0.5 * ((1.0 - X) ** 2 + (beta * (Y - X * X)) ** 2)

    # --- Panel (a): Contour map + GN vs LM trajectories ---
    _style_axis_clean(ax1, grid=False)
    ax1.set_title(
        _t(lang, "(a) 弯曲谷地中的迭代轨迹对比", "(a) Trajectories on Curved Valley"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    gx = np.linspace(-1.05, 1.50, 220)
    gy = np.linspace(-1.40, 1.90, 220)
    XX, YY = np.meshgrid(gx, gy)
    ZZ = _cost(XX, YY)
    levels = [0.03, 0.12, 0.35, 0.9, 2.2, 5.0, 10.0, 22.0]
    ax1.contour(XX, YY, ZZ, levels=levels, colors=BORDER, linewidths=0.95, zorder=1)
    ax1.contourf(XX, YY, np.log10(ZZ + 0.02), levels=10, cmap="Greys", alpha=0.14, zorder=0)

    p0 = np.array([-0.42, 0.80])

    gn_pts = [p0.copy()]
    p = p0.copy()
    for _ in range(2):
        r, J = _res_jac(p)
        p = p - np.linalg.solve(J.T @ J, J.T @ r)
        gn_pts.append(p.copy())
    gn_pts = np.array(gn_pts)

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

    ax1.plot(
        gn_pts[:2, 0],
        gn_pts[:2, 1],
        color=RED,
        ls="--",
        lw=2.0,
        marker="x",
        markersize=7,
        label=_t(lang, "高斯–牛顿 ($\\lambda=0$)", "Gauss–Newton ($\\lambda=0$)"),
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
        label=_t(lang, "LM 阻尼 ($\\lambda>0$)", "LM damped ($\\lambda>0$)"),
        zorder=6,
    )
    ax1.scatter([p0[0]], [p0[1]], color=CHARCOAL, s=46, zorder=7)
    ax1.scatter([1.0], [1.0], color=BLUE, marker="*", s=120, edgecolor=INK, lw=0.7, zorder=8)

    ax1.add_patch(
        Circle(
            (float(p0[0]), float(p0[1])),
            0.40,
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            ls=":",
            lw=1.3,
            alpha=0.55,
            zorder=2,
        )
    )
    ax1.text(
        -0.96,
        1.52,
        _t(lang, "起点 $x_0$ 与信任域", "Start $x_0$ & trust"),
        fontsize=FS_MIN,
        color=CHARCOAL,
        ha="left",
        va="center",
        bbox=_light_tag_bbox(BORDER, PAPER_BG, pad=0.16),
        zorder=8,
    )
    ax1.text(
        0.94,
        1.52,
        _t(lang, "最优点 $x^*$", "Opt. $x^*$"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=BLUE,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(BLUE, TINT_BLUE, pad=0.16),
        zorder=8,
    )

    add_callout_box(
        ax1,
        _t(lang, "纯线性化过冲\n代价不降反升", "Linear step jumps\nout of valley"),
        xy=(float(gn_pts[1, 0]), float(gn_pts[1, 1])),
        xytext=(-0.94, -0.95),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )

    ax1.set_xlim(-1.05, 1.50)
    ax1.set_ylim(-1.40, 1.90)
    ax1.set_xlabel(_t(lang, "参数 $\\theta_1$", "Parameter $\\theta_1$"), fontsize=10.2)
    ax1.set_ylabel(_t(lang, "参数 $\\theta_2$", "Parameter $\\theta_2$"), fontsize=10.2)
    place_top_legend(ax1, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (b): LM step interpolation curve as lambda varies ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) 阻尼 $\\lambda$ 插值：牛顿步 $\\to$ 负梯度", "(b) Damping $\\lambda$: GN $\\to$ Steepest Descent"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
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
        label=_t(lang, "LM 步长轨迹 $\\Delta\\theta(\\lambda)$", "LM step locus $\\Delta\\theta(\\lambda)$"),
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
        _t(lang, "$\\lambda = 0$（牛顿步）", "$\\lambda = 0$ (GN step)"),
        xy=(float(gn_step[0]), float(gn_step[1])),
        xytext=(0.56, -2.28),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )
    add_callout_box(
        ax2,
        _t(lang, "$\\lambda \\to \\infty$\n（负梯度 $-\\vec{g}$）", "$\\lambda \\to \\infty$\n(Steepest $-\\vec{g}$)"),
        xy=(float(sd_vis[0]), float(sd_vis[1])),
        xytext=(-0.92, -1.78),
        color=PURPLE,
        fontsize=FS_MIN,
        rad=-0.16,
    )
    add_callout_box(
        ax2,
        _t(lang, "适中 $\\lambda$\n信任域平滑折中", "Moderate $\\lambda$\nin trust region"),
        xy=(float(s_mid[0]), float(s_mid[1])),
        xytext=(0.55, -0.45),
        color=GREEN,
        fontsize=FS_MIN,
        rad=0.14,
    )

    ax2.axhline(0.0, color=BORDER, lw=0.8, zorder=1)
    ax2.axvline(0.0, color=BORDER, lw=0.8, zorder=1)
    ax2.set_xlim(-1.02, 1.98)
    ax2.set_ylim(-2.65, 0.55)
    ax2.set_xlabel(_t(lang, "参数更新步 $\\Delta\\theta_1$", "Update step $\\Delta\\theta_1$"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "参数更新步 $\\Delta\\theta_2$", "Update step $\\Delta\\theta_2$"), fontsize=10.2)
    place_top_legend(ax2, ncol=1, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig133: 3D spherical sinc vs 2D cylindrical J0 diffuse coherence (dual x-axis)
# ---------------------------------------------------------------------------
def build_fig133(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 5.05), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.72, bottom=0.19, wspace=0.28)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "三维球面 $\\mathrm{sinc}$ 与二维圆柱 $J_0$ 弥散场空间相干对比",
            "3D Spherical $\\mathrm{sinc}$ vs. 2D Cylindrical $J_0$ Diffuse Coherence",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    c_spd = 343.0
    d_m = 0.04
    f0_3d = c_spd / (2.0 * d_m)  # 4287.5 Hz
    f0_2d = 2.4048255577 * c_spd / (2.0 * np.pi * d_m)  # ~3282.1 Hz

    # --- Panel (a): Coherence curves with bottom f (kHz) and top 2fd/c = 2d/lambda ---
    _style_axis_clean(ax1)
    f_hz = np.linspace(0.0, 8000.0, 600)
    kd = 2.0 * np.pi * f_hz * d_m / c_spd
    gamma_3d = np.sinc(2.0 * f_hz * d_m / c_spd)
    gamma_2d = _bessel_j0(kd)

    ax1.fill_between([0.0, 1.8], -0.62, 1.14, facecolor=TINT_AMBER, edgecolor="none", alpha=0.48, zorder=0)
    ax1.axhline(0.0, color=CHARCOAL, lw=0.95, zorder=1)
    l1, = ax1.plot(
        f_hz / 1000.0,
        gamma_3d,
        color=BLUE,
        lw=2.2,
        ls="-",
        label=_t(lang, "3D 球面 $\\mathrm{sinc}(2fd/c)$", "3D $\\mathrm{sinc}(2fd/c)$"),
        zorder=4,
    )
    l2, = ax1.plot(
        f_hz / 1000.0,
        gamma_2d,
        color=RED,
        lw=2.0,
        ls="--",
        label=_t(lang, "2D 圆柱 $J_0(2\\pi fd/c)$", "2D $J_0(2\\pi fd/c)$"),
        zorder=4,
    )

    ax1.scatter([f0_3d / 1000.0], [0.0], color=BLUE, s=46, zorder=6)
    ax1.scatter([f0_2d / 1000.0], [0.0], color=RED, marker="s", s=40, zorder=6)

    ax1.text(
        1.15,
        0.22,
        _t(lang, "低频强相关\nDSB 受限", "Low-freq. high\ncoherence"),
        fontsize=FS_MIN,
        color=AMBER,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=_light_tag_bbox(AMBER, PAPER_BG, pad=0.18),
        zorder=7,
    )
    add_callout_box(
        ax1,
        _t(lang, "3D 首零点 $2d/\\lambda = 1$\n$f_0 = 4.29\\ \\mathrm{kHz}$", "3D zero $2d/\\lambda = 1$\n$f_0 = 4.29\\ \\mathrm{kHz}$"),
        xy=(f0_3d / 1000.0, 0.0),
        xytext=(3.95, 0.62),
        color=BLUE,
        fontsize=FS_MIN,
        rad=-0.16,
    )
    add_callout_box(
        ax1,
        _t(lang, "2D 首零 $3.28\\ \\mathrm{kHz}$", "2D zero $3.28\\ \\mathrm{kHz}$"),
        xy=(f0_2d / 1000.0, 0.0),
        xytext=(0.45, -0.45),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )

    ax1.set_xlim(0.0, 8.0)
    ax1.set_ylim(-0.62, 1.14)
    ax1.set_xticks([0, 2, 4, 6, 8])
    ax1.set_xlabel(_t(lang, "物理频率 $f$ (kHz)（$d=4\\ \\mathrm{cm}$）", "Frequency $f$ (kHz) ($d=4\\ \\mathrm{cm}$)"), fontsize=10.0)
    ax1.set_ylabel(_t(lang, "空间相干系数 $\\Gamma(f)$", "Spatial coherence $\\Gamma(f)$"), fontsize=10.0)

    # Top secondary x-axis: dimensionless 2fd/c = 2d/lambda
    ax1_top = ax1.twiny()
    ax1_top.spines["right"].set_visible(False)
    ax1_top.spines["top"].set_visible(True)
    ax1_top.spines["top"].set_color(BORDER)
    ax1_top.set_xlim(0.0, 2.0 * 8000.0 * d_m / c_spd)
    ax1_top.set_xticks([0.0, 0.5, 1.0, 1.5])
    ax1_top.set_xticklabels(["0", "0.5", "1.0", "1.5"], fontsize=FS_MIN)
    ax1_top.set_xlabel(_t(lang, "无量纲尺度 $2fd/c = 2d/\\lambda$", "Dimensionless $2fd/c = 2d/\\lambda$"), fontsize=FS_MIN, labelpad=5)
    ax1_top.set_title(
        _t(lang, "(a) 空间相干曲线", "(a) Spatial Coherence"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=26,
    )

    # --- Panel (b): Delay distribution p(tau) with top cos(alpha) axis ---
    _style_axis_clean(ax2)
    u = np.linspace(-0.985, 0.985, 400)
    pdf_3d = np.full_like(u, 0.5)
    pdf_2d = 1.0 / (np.pi * np.sqrt(1.0 - u * u))

    ax2.fill_between(u, 0.0, pdf_3d, color=TINT_BLUE, alpha=0.58, zorder=1)
    l3, = ax2.plot(
        [-1.0, -1.0, 1.0, 1.0],
        [0.0, 0.5, 0.5, 0.0],
        color=BLUE,
        lw=2.2,
        label=_t(lang, "3D 均匀盒 $\\to \\mathrm{sinc}$", "3D box $\\to \\mathrm{sinc}$"),
        zorder=4,
    )
    l4, = ax2.plot(
        u,
        pdf_2d,
        color=RED,
        ls="--",
        lw=2.0,
        label=_t(lang, "2D U 形 $\\to J_0$", "2D U-PDF $\\to J_0$"),
        zorder=4,
    )

    add_callout_box(
        ax2,
        _t(lang, "2D 声波集中在平面\n端射大时延权重更高\n$\\to$ 更早去相关", "2D lies in-plane:\nmore endfire lags\n$\\to$ faster decorr."),
        xy=(0.90, 0.73),
        xytext=(-0.82, 1.48),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.16,
    )

    ax2.set_xlim(-1.12, 1.12)
    ax2.set_ylim(0.0, 2.08)
    ax2.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax2.set_xticklabels(["$-d/c$", "$-d/2c$", "0", "$+d/2c$", "$+d/c$"], fontsize=FS_MIN)
    ax2.set_xlabel(_t(lang, "投影到达时差 $\\tau$", "Projected inter-mic delay $\\tau$"), fontsize=10.0)
    ax2.set_ylabel(_t(lang, "归一化概率密度 $p(\\tau)$", "Normalized PDF $p(\\tau)$"), fontsize=10.0)

    ax2_top = ax2.twiny()
    ax2_top.spines["right"].set_visible(False)
    ax2_top.spines["top"].set_visible(True)
    ax2_top.spines["top"].set_color(BORDER)
    ax2_top.set_xlim(-1.12, 1.12)
    ax2_top.set_xticks([-1.0, 0.0, 1.0])
    ax2_top.set_xticklabels(["−1", "0", "+1"], fontsize=FS_MIN)
    ax2_top.set_xlabel(_t(lang, "归一化方向余弦 $c\\tau/d$", "Norm. cosine $c\\tau/d$"), fontsize=FS_MIN, labelpad=5)
    ax2_top.set_title(
        _t(lang, "(b) 到达时延分布（解释 FT 形态）", "(b) Projected Delay PDF (Why sinc vs. J0)"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=26,
    )

    # Bottom shared figure legend so top dual axes remain 100% unobstructed
    fig.legend(
        [l1, l2, l3, l4],
        [l1.get_label(), l2.get_label(), l3.get_label(), l4.get_label()],
        loc="lower center",
        bbox_to_anchor=(0.52, 0.012),
        ncol=4,
        fontsize=FS_MIN,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        columnspacing=1.1,
    )
    return fig


# ---------------------------------------------------------------------------
# fig134: Speech bands (physically realistic roll-off <80 Hz!), MEMS 1/f, A-wt
# ---------------------------------------------------------------------------
def build_fig134(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.95), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.73, bottom=0.14, wspace=0.26)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "人声语音频带、硅麦 $1/f$ 底噪谱与 A 计权低频盲区",
            "Speech Bands, MEMS $1/f$ Self-Noise & A-Weighting Blind Zone",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    f = np.logspace(np.log10(20.0), np.log10(16000.0), 500)
    a_db = _a_weighting_db(f)

    # --- Panel (a): Speech LTASS (natural steep roll-off below 85 Hz) & MEMS PSD ---
    _style_axis_clean(ax1)
    ax1.set_title(
        _t(lang, "(a) 语音频带与硅麦自噪声功率谱", "(a) Speech Bands & MEMS Self-Noise PSD"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    ax1.fill_between([85.0, 255.0], -48.0, 66.0, facecolor=TINT_AMBER, edgecolor="none", alpha=0.55, zorder=0)
    ax1.fill_between([300.0, 3400.0], -48.0, 66.0, facecolor=TINT_BLUE, edgecolor="none", alpha=0.42, zorder=0)
    ax1.fill_between([3400.0, 6500.0], -48.0, 66.0, facecolor=TINT_PURPLE, edgecolor="none", alpha=0.28, zorder=0)

    # Physically accurate Long-Term Average Speech Spectrum (LTASS):
    # Steep 4th-order high-pass below F0 (~85-115 Hz) so 20-80 Hz rolls off cleanly
    # (20 Hz is ~ -55 dB below the 450 Hz peak, zero infrasonic upturn!)
    hp_speech = 1.0 / np.sqrt(1.0 + (125.0 / f) ** 8)
    lp_speech = 1.0 / np.sqrt(1.0 + (f / 520.0) ** 3.2)
    ltass = 52.0 + 20.0 * np.log10(hp_speech * lp_speech)

    # MEMS self-noise: 1/f flicker corner at 500 Hz + broadband thermal floor
    f_corner = 500.0
    mems_psd = -10.0 + 10.0 * np.log10(1.0 + f_corner / f)
    mems_a_psd = mems_psd + a_db

    ax1.semilogx(f, ltass, color=BLUE, lw=2.2, label=_t(lang, "人声长时谱 (LTASS)", "Speech LTASS"), zorder=4)
    ax1.semilogx(f, mems_psd, color=RED, lw=2.1, ls="-", label=_t(lang, "硅麦未计权 ($1/f$+热噪)", "Unweighted MEMS"), zorder=5)
    ax1.semilogx(f, mems_a_psd, color=GREEN, lw=1.9, ls="--", label=_t(lang, "A 计权表观底噪", "A-weighted MEMS"), zorder=5)

    # Band tags along the clean top strip (y = 58)
    ax1.text(148.0, 56.5, _t(lang, "基频 $F_0$", "$F_0$"), fontsize=FS_MIN, fontweight="semibold", color=AMBER, ha="center", va="center", bbox=_light_tag_bbox(AMBER, TINT_AMBER, pad=0.14), zorder=7)
    ax1.text(1020.0, 56.5, _t(lang, "元音共振峰", "Formants"), fontsize=FS_MIN, fontweight="semibold", color=BLUE, ha="center", va="center", bbox=_light_tag_bbox(BLUE, TINT_BLUE, pad=0.14), zorder=7)
    ax1.text(6800.0, 56.5, _t(lang, "清辅音", "Fricatives"), fontsize=FS_MIN, fontweight="semibold", color=PURPLE, ha="center", va="center", bbox=_light_tag_bbox(PURPLE, TINT_PURPLE, pad=0.14), zorder=7)

    ax1.fill_between(f, mems_a_psd, mems_psd, where=(f < 600.0), color=TINT_RED, alpha=0.80, zorder=2)
    add_callout_box(
        ax1,
        _t(lang, "被 dBA 掩盖的\n低频 $1/f$ 底噪", "Low-freq $1/f$\nhidden by dBA"),
        xy=(70.0, -14.0),
        xytext=(520.0, -33.0),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.16,
    )

    ax1.set_xlim(20.0, 16000.0)
    ax1.set_ylim(-48.0, 66.0)
    ax1.set_xticks([20, 50, 100, 300, 1000, 3000, 8000, 16000])
    ax1.set_xticklabels(["20", "50", "100", "300", "1k", "3k", "8k", "16k"], fontsize=FS_MIN)
    ax1.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax1.set_xlabel(_t(lang, "频率 $f$ (Hz)", "Frequency $f$ (Hz)"), fontsize=10.2)
    ax1.set_ylabel(_t(lang, "相对功率谱密度 (dB/Hz)", "Relative PSD (dB/Hz)"), fontsize=10.2)
    place_top_legend(ax1, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (b): IEC 61672-1 A-weighting curve ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) IEC 61672-1 A 计权曲线与低频盲区", "(b) IEC 61672-1 A-Weighting Blind Zone"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    ax2.axvspan(20.0, 200.0, facecolor=TINT_RED, edgecolor="none", lw=0.0, alpha=0.32, zorder=0)
    ax2.axhline(0.0, color=CHARCOAL, lw=0.9, ls=":", zorder=1)
    ax2.semilogx(f, a_db, color=GREEN, lw=2.3, label=_t(lang, "A 计权响应 $A(f)$", "A-weighting $A(f)$"), zorder=4)

    pts_f = np.array([50.0, 100.0, 200.0, 1000.0, 2500.0])
    pts_a = _a_weighting_db(pts_f)
    ax2.scatter(pts_f, pts_a, color=RED, s=44, zorder=6)

    add_callout_box(
        ax2,
        "50 Hz: −30.3 dB",
        xy=(50.0, float(pts_a[0])),
        xytext=(360.0, -43.5),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )
    add_callout_box(
        ax2,
        "100 Hz: −19.1 dB\n" + _t(lang, "（仅计入 1.2% 功率）", "(only 1.2% power)"),
        xy=(100.0, float(pts_a[1])),
        xytext=(540.0, -21.5),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.12,
    )
    ax2.text(
        1050.0,
        5.5,
        _t(lang, "1 kHz 基准 (0 dB)", "1 kHz ref (0 dB)"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.16),
        zorder=7,
    )

    ax2.set_xlim(20.0, 16000.0)
    ax2.set_ylim(-50.0, 12.0)
    ax2.set_xticks([20, 50, 100, 200, 1000, 4000, 16000])
    ax2.set_xticklabels(["20", "50", "100", "200", "1k", "4k", "16k"], fontsize=FS_MIN)
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "频率 $f$ (Hz)", "Frequency $f$ (Hz)"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "A 计权相对增益 $A(f)$ (dB)", "A-weighting gain $A(f)$ (dB)"), fontsize=10.2)
    place_top_legend(ax2, ncol=1, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig135: Left = 4-channel aligned waveform vs indep noise cancellation;
#         Right = Power & +6.02 dB gain ledger + 3-pillar correspondence bar
# ---------------------------------------------------------------------------
def build_fig135(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.0, 5.25), dpi=DEFAULT_DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.05, 1.0],
        height_ratios=[1.0, 1.0],
        left=0.085,
        right=0.97,
        top=0.80,
        bottom=0.165,
        wspace=0.28,
        hspace=0.42,
    )
    ax_sig = fig.add_subplot(gs[0, 0])
    ax_noi = fig.add_subplot(gs[1, 0])
    ax_pow = fig.add_subplot(gs[:, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "四麦对齐波形叠加、独立底噪互抵与 +6.02 dB 功率账本",
            "Four-Mic Aligned Waveforms, Noise Cancellation & +6.02 dB Ledger",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    # Synthesize clean speech-like pulse + 4 independent Gaussian noise tracks
    rng = np.random.default_rng(135)
    t_ms = np.linspace(0.0, 12.0, 360)
    # Voiced speech-like damped glottal waveform
    s_clean = (
        0.82 * np.sin(2.0 * np.pi * 0.28 * t_ms)
        + 0.34 * np.sin(2.0 * np.pi * 0.62 * t_ms + 0.4)
    ) * np.exp(-((t_ms - 6.0) / 4.2) ** 2)
    s_clean /= np.max(np.abs(s_clean))

    # 4 channels with slight visual spread on signal (all aligned) and independent noise
    noises = rng.standard_normal((4, len(t_ms))) * 0.42
    # Normalize each noise track to exact RMS = 0.40 for textbook precision
    for ch in range(4):
        noises[ch] = noises[ch] / np.std(noises[ch]) * 0.40
    noise_avg = np.mean(noises, axis=0)
    rms_single = float(np.std(noises[0]))
    rms_avg = float(np.std(noise_avg))

    # --- Panel (a-top): 4 aligned target waveforms ---
    _style_axis_clean(ax_sig)
    ax_sig.set_title(
        _t(lang, "(a) 四通道对齐语音重合 vs 独立底噪互抵", "(a) Aligned Target Sum vs. Indep. Noise Cancel"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    for ch, off in enumerate((-0.04, -0.015, 0.015, 0.04)):
        ax_sig.plot(
            t_ms,
            s_clean + off,
            color=BLUE,
            lw=1.0,
            alpha=0.35,
            label=_t(lang, "4 路对齐目标 $s_m$", "4 aligned $s_m$") if ch == 0 else None,
            zorder=2,
        )
    ax_sig.plot(
        t_ms,
        s_clean,
        color=GREEN,
        lw=2.2,
        label=_t(lang, "等权平均 $y_s$（幅值 $1\\times$）", "Avg. $y_s$ ($1\\times$ amp)"),
        zorder=4,
    )
    ax_sig.set_xlim(0.0, 12.0)
    ax_sig.set_ylim(-1.35, 1.45)
    ax_sig.set_yticks([-1.0, 0.0, 1.0])
    ax_sig.set_xticklabels([])
    ax_sig.set_ylabel(_t(lang, "目标语音", "Target"), fontsize=FS_MIN, color=BLUE)
    place_top_legend(ax_sig, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (a-bottom): 4 independent noise tracks cancelling on average ---
    _style_axis_clean(ax_noi)
    for ch in range(4):
        ax_noi.plot(
            t_ms,
            noises[ch],
            color=MUTED,
            lw=0.85,
            alpha=0.40,
            label=_t(lang, "4 路独立底噪 $v_m$", "4 indep. $v_m$") if ch == 0 else None,
            zorder=2,
        )
    ax_noi.plot(
        t_ms,
        noise_avg,
        color=RED,
        lw=2.0,
        label=_t(lang, "平均底噪 $y_v$（RMS 减半）", "Avg. $y_v$ (RMS $\\div 2$)"),
        zorder=4,
    )
    ax_noi.axhline(rms_single, color=MUTED, ls=":", lw=1.0, zorder=1)
    ax_noi.axhline(-rms_single, color=MUTED, ls=":", lw=1.0, zorder=1)
    ax_noi.axhline(rms_avg, color=RED, ls="--", lw=1.0, zorder=3)
    ax_noi.axhline(-rms_avg, color=RED, ls="--", lw=1.0, zorder=3)

    ax_noi.text(
        11.7,
        -1.08,
        _t(lang, "功率降为 $1/4$（$-6.02\\ \\mathrm{dB}$）", "Power $\\to 1/4$ ($-6.02\\ \\mathrm{dB}$)"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="right",
        va="center",
        bbox=_light_tag_bbox(RED, TINT_RED, pad=0.16),
        zorder=7,
    )
    ax_noi.set_xlim(0.0, 12.0)
    ax_noi.set_ylim(-1.45, 1.45)
    ax_noi.set_yticks([-1.0, 0.0, 1.0])
    ax_noi.set_xlabel(_t(lang, "时间 $t$ (ms)", "Time $t$ (ms)"), fontsize=10.0)
    ax_noi.set_ylabel(_t(lang, "独立底噪", "Indep. noise"), fontsize=FS_MIN, color=RED)
    place_top_legend(ax_noi, ncol=2, fontsize=FS_MIN, pad_title=1.02)

    # --- Panel (b): Power & +6.02 dB gain ledger ---
    _style_axis_clean(ax_pow)
    ax_pow.set_title(
        _t(lang, "(b) 功率与 +6.02 dB 净收益账本", "(b) Power & +6.02 dB SNR Gain Ledger"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    stages = [
        _t(lang, "单麦基准\n($M=1$)", "1 Mic\n($M=1$)"),
        _t(lang, "直接求和\n$z=\\sum x_m$", "Direct Sum\n$z=\\sum x_m$"),
        _t(lang, "等权平均\n$y=z/4$", "Equal Avg.\n$y=z/4$"),
    ]
    sig_pow = [1.0, 16.0, 1.0]
    noi_pow = [1.0, 4.0, 0.25]
    x = np.arange(len(stages))
    w = 0.34

    b_sig = ax_pow.bar(
        x - w / 2.0,
        sig_pow,
        width=w,
        color=BLUE,
        edgecolor=INK,
        lw=0.95,
        label=_t(lang, "目标语音功率", "Target power"),
        zorder=3,
    )
    b_noi = ax_pow.bar(
        x + w / 2.0,
        noi_pow,
        width=w,
        color=RED,
        edgecolor=INK,
        lw=0.95,
        hatch="//",
        label=_t(lang, "独立噪声功率", "Noise power"),
        zorder=3,
    )

    for bar, lbl in zip(b_sig, ["$1\\times$", "$16\\times$", "$1\\times$"]):
        ax_pow.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.45,
            lbl,
            ha="center",
            va="bottom",
            fontsize=FS_MIN,
            fontweight="bold",
            color=BLUE,
        )
    for bar, lbl in zip(b_noi, ["$1\\times$", "$4\\times$", "$0.25\\times$"]):
        ax_pow.text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 0.45,
            lbl,
            ha="center",
            va="bottom",
            fontsize=FS_MIN,
            fontweight="bold",
            color=RED,
        )

    add_callout_box(
        ax_pow,
        "SNR $= 16/4 = 4$\n($+6.02\\ \\mathrm{dB}$)",
        xy=(1.0, 16.5),
        xytext=(1.42, 16.8),
        color=GREEN,
        fontsize=FS_MIN,
        rad=-0.12,
    )
    ax_pow.text(
        1.98,
        8.2,
        _t(lang, "目标原幅值保留\n净赚 $+6.02\\ \\mathrm{dB}$", "Unit target gain\nNet $+6.02\\ \\mathrm{dB}$"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.22),
        zorder=7,
    )

    ax_pow.set_xticks(x)
    ax_pow.set_xticklabels(stages, fontsize=FS_MIN)
    ax_pow.set_ylim(0.0, 22.0)
    ax_pow.set_ylabel(_t(lang, "相对线性功率（单麦 = 1）", "Rel. linear power (1 mic = 1)"), fontsize=10.0)
    place_top_legend(ax_pow, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # Bottom concise 3-pillar correspondence strip linking to Ch. 1 text
    fig.text(
        0.52,
        0.038,
        _t(
            lang,
            "三类空间收益分工：WNG 压独立底噪（上图 $+6.02\\ \\mathrm{dB}$）｜ DI 压弥散混响 ｜ 零陷消定向干扰",
            "Spatial Pillars: WNG vs. White Noise ($+6.02\\ \\mathrm{dB}$) | DI vs. Diffuse Reverb | Nulls vs. Interferers",
        ),
        fontsize=FS_MIN,
        color=CHARCOAL,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(BORDER, TINT_NEUTRAL, pad=0.24),
    )
    return fig


# ---------------------------------------------------------------------------
# fig136: RIR envelope + Schroeder T20/T60 + Critical Distance d_c (using Q_dir)
# ---------------------------------------------------------------------------
def build_fig136(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 4.95), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.72, bottom=0.14, wspace=0.26)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "房间脉冲响应 Schroeder 衰减曲线与临界距离 $d_c$",
            "Room Impulse Schroeder Decay ($T_{60}$) and Critical Distance $d_c$",
        ),
        y=0.965,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a): Synthetic RIR + Schroeder EDC + T20 extrapolation ---
    _style_axis_clean(ax1)
    ax1.set_title(
        _t(lang, "(a) RIR、Schroeder 曲线与 $T_{20}$ 外推", "(a) RIR, Schroeder EDC & $T_{20}$ Fit"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    rng = np.random.default_rng(136)
    fs = 4000.0
    t_s = np.arange(int(0.65 * fs)) / fs
    t0 = 0.015
    t60_true = 0.50
    tau_decay = t60_true / (6.0 * math.log(10.0))

    h = np.zeros_like(t_s)
    idx0 = int(round(t0 * fs))
    h[idx0] = 1.0
    for er_ms, amp in ((24.0, 0.42), (35.0, -0.31), (48.0, 0.24), (62.0, -0.18)):
        h[int(round(er_ms * 1e-3 * fs))] += amp
    late_mask = t_s >= 0.030
    env = np.exp(-(t_s[late_mask] - t0) / (2.0 * tau_decay))
    h[late_mask] += 0.17 * env * rng.standard_normal(int(np.sum(late_mask)))
    h += 0.00095 * rng.standard_normal(len(t_s))

    h2 = h * h
    edc_raw = np.cumsum(h2[::-1])[::-1]
    edc_db = 10.0 * np.log10(np.maximum(edc_raw / edc_raw[idx0], 1e-10))
    rir_db = 10.0 * np.log10(np.maximum(h2 / h2[idx0], 1e-8))

    ax1.plot(t_s * 1000.0, rir_db, color=BLUE, alpha=0.22, lw=0.7, label=_t(lang, "RIR 能量", "RIR energy"), zorder=1)
    ax1.plot(t_s[idx0:] * 1000.0, edc_db[idx0:], color=BLUE, lw=2.2, label=_t(lang, "Schroeder 逆积分", "Schroeder EDC"), zorder=4)

    seg = (t_s >= t0) & (edc_db <= -5.0) & (edc_db >= -25.0)
    slope, intercept = np.polyfit(t_s[seg], edc_db[seg], 1)
    t_fit = np.linspace(t0, 0.54, 100)
    y_fit = slope * t_fit + intercept
    t60_est = -60.0 / slope

    ax1.plot(
        t_fit * 1000.0,
        y_fit,
        color=RED,
        ls="--",
        lw=1.9,
        label=_t(lang, f"$T_{{20}}$ 外推 ($T_{{60}}\\approx${t60_est:.2f} s)", f"$T_{{20}}$ fit ($T_{{60}}\\approx${t60_est:.2f} s)"),
        zorder=5,
    )
    ax1.axhspan(-25.0, -5.0, facecolor=TINT_GREEN, edgecolor="none", lw=0.0, alpha=0.32, zorder=0)
    ax1.axhline(-60.0, color=MUTED, ls=":", lw=1.0, zorder=2)

    ax1.text(
        445.0,
        -15.0,
        _t(lang, "$T_{20}$ 拟合段\n(−5～−25 dB)", "$T_{20}$ fit band\n(−5 to −25 dB)"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=_light_tag_bbox(GREEN, PAPER_BG, pad=0.20),
        zorder=7,
    )
    add_callout_box(
        ax1,
        _t(lang, "底噪拐点\n不可直读 −60 dB", "Noise-floor knee\nblocks −60 dB"),
        xy=(480.0, float(edc_db[int(0.480 * fs)])),
        xytext=(80.0, -55.5),
        color=AMBER,
        fontsize=FS_MIN,
        rad=0.14,
    )

    ax1.set_xlim(0.0, 620.0)
    ax1.set_ylim(-68.0, 6.0)
    ax1.set_xlabel(_t(lang, "时间 $t$ (ms)", "Time $t$ (ms)"), fontsize=10.2)
    ax1.set_ylabel(_t(lang, "相对声能电平 (dB)", "Relative energy (dB)"), fontsize=10.2)
    place_top_legend(ax1, ncol=2, fontsize=FS_MIN, pad_title=1.06)

    # --- Panel (b): Direct 1/r^2 vs Reverb plateau using book symbol Q_dir ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) 直达声 $1/r^2$ 与混响坪交汇：$d_c$", "(b) Direct $1/r^2$ vs. Reverb Floor: $d_c$"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    r = np.logspace(np.log10(0.15), np.log10(5.0), 300)
    dc_q1 = 0.60
    dc_q4 = 1.20

    direct_q1 = -20.0 * np.log10(r / dc_q1)
    direct_q4 = -20.0 * np.log10(r / dc_q4)
    total_q1 = 10.0 * np.log10(1.0 + (dc_q1 / r) ** 2)

    ax2.fill_between([0.15, dc_q1], -21.0, 22.0, facecolor=TINT_BLUE, edgecolor="none", alpha=0.45, zorder=0)
    ax2.fill_between([dc_q1, 5.0], -21.0, 22.0, facecolor=TINT_RED, edgecolor="none", alpha=0.36, zorder=0)
    ax2.axhline(0.0, color=RED, ls="--", lw=1.9, label=_t(lang, "稳态混响坪 $E_r$", "Reverb floor $E_r$"), zorder=3)
    ax2.semilogx(r, direct_q1, color=BLUE, lw=2.1, label=_t(lang, "直达声 ($Q_{\\mathrm{dir}}=1$)", "Direct ($Q_{\\mathrm{dir}}=1$)"), zorder=4)
    ax2.semilogx(r, direct_q4, color=GREEN, ls="-.", lw=1.9, label=_t(lang, "指向源 ($Q_{\\mathrm{dir}}=4$)", "Directional ($Q_{\\mathrm{dir}}=4$)"), zorder=4)
    ax2.semilogx(r, total_q1, color=CHARCOAL, ls=":", lw=1.6, label=_t(lang, "总声能 $E_d+E_r$", "Total $E_d+E_r$"), zorder=3)

    ax2.scatter([dc_q1, dc_q4], [0.0, 0.0], color=[BLUE, GREEN], s=48, edgecolor=INK, lw=0.8, zorder=6)
    add_callout_box(
        ax2,
        "$Q_{\\mathrm{dir}}=1: d_c=0.60\\ \\mathrm{m}$",
        xy=(dc_q1, 0.0),
        xytext=(0.17, -11.5),
        color=BLUE,
        fontsize=FS_MIN,
        rad=0.14,
    )
    add_callout_box(
        ax2,
        "$Q_{\\mathrm{dir}}=4: d_c=1.20\\ \\mathrm{m}$",
        xy=(dc_q4, 0.0),
        xytext=(1.12, 11.2),
        color=GREEN,
        fontsize=FS_MIN,
        rad=-0.16,
    )

    ax2.text(
        0.29,
        16.5,
        _t(lang, "直达主导\nDRR > 0", "Direct\nDRR > 0"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=BLUE,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(BLUE, PAPER_BG, pad=0.15),
        zorder=7,
    )
    ax2.text(
        2.35,
        -16.2,
        _t(lang, "混响主导 (DRR < 0)", "Reverb-dom. (DRR < 0)"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(RED, PAPER_BG, pad=0.15),
        zorder=7,
    )

    ax2.set_xlim(0.15, 5.0)
    ax2.set_ylim(-21.0, 22.0)
    ax2.set_xticks([0.2, 0.5, 1.0, 2.0, 5.0])
    ax2.set_xticklabels(["0.2", "0.5", "1.0", "2.0", "5.0"], fontsize=FS_MIN)
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "声源到麦克风距离 $r$ (m)", "Source-to-mic distance $r$ (m)"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "相对混响坪电平 (dB)", "Level rel. to reverb (dB)"), fontsize=10.2)
    place_top_legend(ax2, ncol=2, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig137: Near-field spherical wavefront mismatch (Broadside 0° vs Endfire 90°)
# ---------------------------------------------------------------------------
def build_fig137(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.0, 5.25), dpi=DEFAULT_DPI)
    gs = GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.02, 1.08],
        height_ratios=[1.22, 0.85],
        left=0.04,
        right=0.97,
        top=0.735,
        bottom=0.125,
        wspace=0.28,
        hspace=0.20,
    )
    ax_bs = fig.add_subplot(gs[0, 0])
    ax_ef = fig.add_subplot(gs[1, 0])
    ax2 = fig.add_subplot(gs[:, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "近场球面波前曲率、$1/r_m$ 衰减与正横 / 端射对照",
            "Near-Field Curvature, $1/r_m$ Decay & Broadside vs. Endfire",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a-top): Broadside (0 deg) spherical vs plane wavefront ---
    ax_bs.set_xlim(-0.40, 0.40)
    ax_bs.set_ylim(-0.15, 0.48)
    ax_bs.set_aspect("equal")
    ax_bs.axis("off")
    _draw_card(ax_bs, -0.39, -0.14, 0.78, 0.61, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.025, zorder=0)
    ax_bs.set_title(
        _t(lang, "(a) 近场几何：正横 $0^\\circ$ vs 端射 $90^\\circ$", "(a) Near-Field: Broadside $0^\\circ$ vs. Endfire $90^\\circ$"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )

    src = np.array([0.0, 0.38])
    mics_x = np.linspace(-0.20, 0.20, 5)
    ax_bs.plot([-0.26, 0.26], [0.0, 0.0], color=BLUE, ls="--", lw=1.7, zorder=3)

    for rad_arc, lw_a, alpha_a in ((0.14, 1.1, 0.45), (0.26, 1.3, 0.65), (0.38, 2.0, 0.95)):
        ang_deg = np.linspace(-130.0, -50.0, 140)
        xs = src[0] + rad_arc * np.cos(np.deg2rad(ang_deg))
        ys = src[1] + rad_arc * np.sin(np.deg2rad(ang_deg))
        ax_bs.plot(xs, ys, color=RED, lw=lw_a, alpha=alpha_a, zorder=4)

    ax_bs.scatter([src[0]], [src[1]], color=RED, marker="*", s=135, edgecolor=INK, lw=0.7, zorder=8)
    ax_bs.text(
        0.04,
        0.40,
        _t(lang, "正横 $0^\\circ$ 点源", "Broadside $0^\\circ$"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="center",
    )

    ax_bs.plot([0.0, 0.0], [0.38, 0.0], color=CHARCOAL, ls=":", lw=1.1, zorder=2)
    edge_x = mics_x[-1]
    r_edge = math.hypot(edge_x, 0.38)
    ax_bs.plot([0.0, edge_x], [0.38, 0.0], color=AMBER, lw=1.45, zorder=3)
    pt_arc = src + (0.38 / r_edge) * (np.array([edge_x, 0.0]) - src)
    ax_bs.plot([pt_arc[0], edge_x], [pt_arc[1], 0.0], color=RED, lw=3.0, zorder=6)

    for mx in mics_x:
        ax_bs.add_patch(Circle((float(mx), 0.0), 0.015, facecolor=GREEN, edgecolor=INK, lw=1.0, zorder=7))

    # Aperture bracket placed cleanly well below plane-wave line
    ax_bs.plot([mics_x[0], mics_x[0]], [-0.04, -0.068], color=MUTED, lw=1.0)
    ax_bs.plot([mics_x[-1], mics_x[-1]], [-0.04, -0.068], color=MUTED, lw=1.0)
    _draw_arrow(ax_bs, (float(mics_x[0]), -0.055), (float(mics_x[-1]), -0.055), color=MUTED, lw=1.0, arrowstyle="<->", mutation_scale=8)
    ax_bs.text(0.0, -0.105, _t(lang, "孔径 $D$", "Aperture $D$"), fontsize=FS_MIN, color=INK, ha="center", va="center")

    ax_bs.text(
        -0.23,
        0.24,
        _t(lang, "平面波参考\n(虚线)", "Plane-wave\napprox."),
        fontsize=FS_MIN,
        color=BLUE,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(BLUE, TINT_BLUE, pad=0.18),
        zorder=8,
    )
    add_callout_box(
        ax_bs,
        "$\\Delta r \\approx D^2/(8r)$",
        xy=(float(0.5 * (pt_arc[0] + edge_x)), float(0.5 * pt_arc[1])),
        xytext=(0.04, 0.23),
        color=RED,
        fontsize=FS_MIN,
        rad=0.16,
    )

    # --- Panel (a-bottom): Endfire (90 deg) zero phase curvature, strong 1/r_m ---
    ax_ef.set_xlim(-0.40, 0.40)
    ax_ef.set_ylim(-0.18, 0.22)
    ax_ef.set_aspect("equal")
    ax_ef.axis("off")
    _draw_card(ax_ef, -0.39, -0.17, 0.78, 0.38, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.025, zorder=0)

    ax_ef.text(
        0.0,
        0.165,
        _t(lang, "端射 $90^\\circ$：曲率 $0^\\circ$，$1/r_m$ 强衰减", "Endfire $90^\\circ$: $0^\\circ$ curv., strong $1/r_m$"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=AMBER,
        ha="center",
        va="center",
    )

    # Source on the left collinear with 5 mics
    src_ef = (-0.25, -0.02)
    mics_ef = np.linspace(-0.08, 0.24, 5)
    ax_ef.plot([src_ef[0], 0.26], [-0.02, -0.02], color=CHARCOAL, ls=":", lw=1.2, zorder=2)
    ax_ef.scatter([src_ef[0]], [src_ef[1]], color=RED, marker="*", s=130, edgecolor=INK, lw=0.7, zorder=8)
    for idx_m, mx in enumerate(mics_ef):
        # Marker size visually hints 1/r_m amplitude drop
        rad_m = 0.017 - 0.0018 * idx_m
        ax_ef.add_patch(Circle((float(mx), -0.02), rad_m, facecolor=AMBER if idx_m == 0 else GREEN, edgecolor=INK, lw=0.95, zorder=7))
    ax_ef.text(mics_ef[0], -0.11, _t(lang, "近端 $2\\times$", "Near $2\\times$"), fontsize=FS_MIN, fontweight="semibold", color=AMBER, ha="center", va="center")
    ax_ef.text(mics_ef[-1], -0.11, _t(lang, "远端 $1\\times$", "Far $1\\times$"), fontsize=FS_MIN, fontweight="semibold", color=GREEN, ha="center", va="center")
    _draw_arrow(ax_ef, (float(mics_ef[0] + 0.02), 0.05), (float(mics_ef[-1] - 0.02), 0.05), color=AMBER, lw=1.4, mutation_scale=10, zorder=6)
    ax_ef.text(0.08, 0.085, "$1/r_m$", fontsize=FS_MIN, fontweight="semibold", color=AMBER, ha="center", va="center")

    # --- Panel (b): Max phase mismatch vs distance & Fraunhofer boundary ---
    _style_axis_clean(ax2)
    ax2.set_title(
        _t(lang, "(b) 正横相位误差、端射对照与夫琅禾费边界", "(b) Phase Error & Fraunhofer Limit ($f = 4\\ \\mathrm{kHz}$)"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    c_spd = 343.0
    f_hz = 4000.0
    lam = c_spd / f_hz
    r_grid = np.logspace(np.log10(0.18), np.log10(5.0), 300)

    specs = [
        (0.10, GREEN, "-.", "$D=10\\ \\mathrm{cm}$"),
        (0.20, BLUE, "-", "$D=20\\ \\mathrm{cm}$"),
        (0.30, RED, "--", "$D=30\\ \\mathrm{cm}$"),
    ]
    for D_val, col, ls, lbl in specs:
        dr = np.sqrt(r_grid**2 + (0.5 * D_val) ** 2) - r_grid
        dphi_deg = (360.0 / lam) * dr
        r_f = 2.0 * (D_val**2) / lam
        ax2.loglog(r_grid, dphi_deg, color=col, ls=ls, lw=2.0, label=f"{lbl} ($r_F$={r_f:.2f} m)", zorder=4)
        ax2.scatter([r_f], [22.5], color=col, s=46, edgecolor=INK, lw=0.75, zorder=6)

    # Endfire 90 deg reference strip near bottom (true phase curvature = 0 deg)
    ax2.axhline(22.5, color=CHARCOAL, ls=":", lw=1.35, zorder=3)
    ax2.axhspan(22.5, 280.0, facecolor=TINT_RED, edgecolor="none", lw=0.0, alpha=0.30, zorder=0)

    # Place 22.5 deg Fraunhofer limit box in clean right-hand whitespace (no curve crossing!)
    add_callout_box(
        ax2,
        _t(lang, "$\\pi/8 = 22.5^\\circ$ 容限\n$r_F = 2D^2/\\lambda$", "$\\pi/8 = 22.5^\\circ$ limit\n$r_F = 2D^2/\\lambda$"),
        xy=(3.55, 22.5),
        xytext=(1.70, 92.0),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.12,
        facecolor=PAPER_BG,
    )

    ax2.text(
        0.21,
        2.5,
        _t(lang, "远场区 ($r \\geq 2D^2/\\lambda$)\n端射 $90^\\circ$ 曲率 $0^\\circ$，查 $1/r_m$", "Far-field ($r \\geq 2D^2/\\lambda$)\nEndfire $90^\\circ$: $0^\\circ$, check $1/r_m$"),
        fontsize=FS_MIN,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="bottom",
        bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.20),
        zorder=8,
    )

    ax2.set_xlim(0.18, 5.0)
    ax2.set_ylim(1.5, 280.0)
    ax2.set_xticks([0.2, 0.5, 1.0, 2.0, 5.0])
    ax2.set_xticklabels(["0.2", "0.5", "1.0", "2.0", "5.0"], fontsize=FS_MIN)
    ax2.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_yticks([2, 5, 10, 22.5, 50, 100, 200])
    ax2.set_yticklabels(["2°", "5°", "10°", "22.5°", "50°", "100°", "200°"], fontsize=FS_MIN)
    ax2.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax2.set_xlabel(_t(lang, "声源距离 $r$ (m)", "Source distance $r$ (m)"), fontsize=10.2)
    ax2.set_ylabel(_t(lang, "最大相位误差 $\\Delta\\varphi_{\\max}$ (°)", "Max phase error $\\Delta\\varphi_{\\max}$ (°)"), fontsize=10.2)
    place_top_legend(ax2, ncol=2, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig138: Unified 3D Coordinates Reference (2x2 authoritative figure!)
#   - (a) 1-based M1..M4 and tau_{m1}
#   - (b) theta (CW) and u cleanly separated from red arrow & dashed circle
#   - (c) colatitude vartheta strictly used throughout (never collides with theta)
#   - (d) SOFA/local head elevation beta = 90 - vartheta, clean non-overlapping tags
# ---------------------------------------------------------------------------
def build_fig138(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(2, 2, figsize=(9.0, 7.65), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.025, right=0.975, top=0.91, bottom=0.025, wspace=0.09, hspace=0.12)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "全书四套统一坐标系对照、单位指向矢量与时差符号口诀",
            "Unified Four Coordinate Systems, Unit Vector $\\vec{u}$ & TDOA Sign Rule",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    ax_a, ax_b = axes[0, 0], axes[0, 1]
    ax_c, ax_d = axes[1, 0], axes[1, 1]

    for ax in (ax_a, ax_b, ax_c, ax_d):
        ax.set_aspect("equal")
        ax.axis("off")

    # ==================================================================
    # (a) 1D ULA Broadside angle theta in [-90, +90] (1-based M1..M4)
    # ==================================================================
    ax_a.set_xlim(-1.62, 1.62)
    ax_a.set_ylim(-1.12, 1.80)
    _draw_card(ax_a, -1.58, -1.08, 3.16, 2.84, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    ax_a.text(
        -1.48,
        1.64,
        _t(lang, "(a) 1D 线阵法向角 $\\theta \\in [-90^\\circ, +90^\\circ]$", "(a) 1D ULA Broadside $\\theta \\in [-90^\\circ, +90^\\circ]$"),
        fontsize=10.4,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="top",
    )

    ang_semi = np.linspace(0.0, np.pi, 120)
    ax_a.plot(1.00 * np.cos(ang_semi), 1.00 * np.sin(ang_semi), color=GRID, lw=1.2, ls="--", zorder=1)
    _draw_arrow(ax_a, (-1.22, 0.0), (1.24, 0.0), color=CHARCOAL, lw=1.25, zorder=3)
    _draw_arrow(ax_a, (0.0, -0.10), (0.0, 1.15), color=CHARCOAL, lw=1.25, ls="--", zorder=3)
    ax_a.text(1.30, 0.0, "$+x$", fontsize=FS_MIN, fontweight="semibold", color=CHARCOAL, ha="left", va="center")
    ax_a.text(0.0, 1.24, _t(lang, "$+y$ ($0^\\circ$ 法向)", "$+y$ ($0^\\circ$ broadside)"), fontsize=FS_MIN, color=CHARCOAL, ha="center", va="bottom")
    ax_a.text(-1.26, 0.16, "$-90^\\circ$", fontsize=FS_MIN, color=MUTED, ha="center", va="center")
    ax_a.text(1.26, 0.16, "$+90^\\circ$", fontsize=FS_MIN, color=MUTED, ha="center", va="center")

    # 1-based ULA mics M1..M4 (strict N1 compliance)
    for xm, lbl in ((-0.75, "$M_1$"), (-0.25, "$M_2$"), (0.25, "$M_3$"), (0.75, "$M_4$")):
        ax_a.add_patch(Circle((xm, 0.0), 0.055, facecolor=BLUE, edgecolor=INK, lw=1.0, zorder=6))
        ax_a.text(xm, -0.12, lbl, fontsize=FS_MIN, color=BLUE, fontweight="semibold", ha="center", va="top")

    th = math.radians(35.0)
    ux, uy = math.sin(th), math.cos(th)
    _draw_arrow(ax_a, (0.0, 0.0), (0.94 * ux, 0.94 * uy), color=RED, lw=2.1, mutation_scale=13, zorder=7)
    ax_a.add_patch(Arc((0.0, 0.0), 0.56, 0.56, angle=0, theta1=55, theta2=90, color=RED, lw=1.4, zorder=5))
    ax_a.text(0.16, 0.42, "$+\\theta$", fontsize=10.2, fontweight="bold", color=RED, ha="center", va="center")

    # Cleanly positioned labels outside the dashed semicircle (zero line crossing!)
    ax_a.text(
        0.74,
        1.06,
        "$\\vec{u}=[\\sin\\theta,\\cos\\theta,0]^\\top$",
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(RED, TINT_RED, pad=0.16),
        zorder=8,
    )
    ax_a.text(-0.98, 0.72, _t(lang, "左负 $\\theta<0$", "Left $\\theta<0$"), fontsize=FS_MIN, color=MUTED, ha="center", va="center", bbox=_light_tag_bbox(BORDER, PAPER_BG, pad=0.14), zorder=8)
    ax_a.text(1.16, 0.56, _t(lang, "右正 $\\theta>0$", "Right $\\theta>0$"), fontsize=FS_MIN, color=RED, ha="center", va="center", bbox=_light_tag_bbox(RED, PAPER_BG, pad=0.14), zorder=8)

    draw_auto_box(
        ax_a,
        0.0,
        -0.68,
        _t(
            lang,
            "口诀：$\\theta>0$ 先到 $+x$ 麦；$\\tau_{12} = +(d/c)\\sin\\theta$\n$\\tau_{m1} = -(\\vec{r}_m - \\vec{r}_1)^\\top \\vec{u} / c$",
            "Rule: $\\theta>0$ hits $+x$ first; $\\tau_{12} = +(d/c)\\sin\\theta$\n$\\tau_{m1} = -(\\vec{r}_m - \\vec{r}_1)^\\top \\vec{u} / c$",
        ),
        min_w=2.92,
        min_h=0.60,
        fontsize=FS_MIN,
        facecolor=TINT_AMBER,
        edgecolor=AMBER,
        text_color=INK,
        pad_px=(6.0, 4.0),
        zorder=7,
    )

    # ==================================================================
    # (b) 2D Horizontal Azimuth (Book CW theta vs Math CCW varphi)
    # ==================================================================
    ax_b.set_xlim(-1.62, 1.62)
    ax_b.set_ylim(-1.12, 1.80)
    _draw_card(ax_b, -1.58, -1.08, 3.16, 2.84, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    ax_b.text(
        -1.48,
        1.64,
        _t(lang, "(b) 2D 水平方位（本书 $\\theta$ vs 数学 $\\varphi$）", "(b) 2D Azimuth (Book $\\theta$ vs. Math $\\varphi$)"),
        fontsize=10.4,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="top",
    )

    c_b = np.array([0.0, 0.36])
    r_uca = 0.68
    ax_b.add_patch(Circle(tuple(c_b), r_uca, facecolor="none", edgecolor=GRID, ls="--", lw=1.2, zorder=1))
    _draw_arrow(ax_b, (-1.12, c_b[1]), (1.16, c_b[1]), color=CHARCOAL, lw=1.2, zorder=3)
    _draw_arrow(ax_b, (0.0, c_b[1] - 0.56), (0.0, c_b[1] + 0.88), color=CHARCOAL, lw=1.2, zorder=3)
    ax_b.text(1.22, c_b[1], "$+x$", fontsize=FS_MIN, fontweight="semibold", color=CHARCOAL, ha="left", va="center")
    ax_b.text(0.0, c_b[1] + 0.94, "$+y$", fontsize=FS_MIN, fontweight="semibold", color=CHARCOAL, ha="center", va="bottom")

    for m in range(6):
        am = m * math.pi / 3.0
        ax_b.add_patch(
            Circle((c_b[0] + 0.35 * math.cos(am), c_b[1] + 0.35 * math.sin(am)), 0.042, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5)
        )

    phi_m = math.radians(52.0)  # theta = +38 deg, gives ample room for both arcs
    ux_b, uy_b = math.cos(phi_m), math.sin(phi_m)
    _draw_arrow(ax_b, tuple(c_b), (c_b[0] + 0.84 * ux_b, c_b[1] + 0.84 * uy_b), color=RED, lw=2.1, mutation_scale=13, zorder=7)
    ax_b.add_patch(Arc(tuple(c_b), 1.06, 1.06, angle=0, theta1=0, theta2=52, color=GREEN, lw=1.5, zorder=5))
    ax_b.add_patch(Arc(tuple(c_b), 0.90, 0.90, angle=0, theta1=52, theta2=90, color=RED, lw=1.5, zorder=5))

    # Placed cleanly outside the dashed UCA circle & away from red vector arrow!
    ax_b.text(
        1.06,
        c_b[1] + 0.30,
        "$\\varphi$ (CCW)",
        fontsize=FS_MIN,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(GREEN, TINT_GREEN, pad=0.15),
        zorder=8,
    )
    ax_b.text(
        -0.78,
        c_b[1] + 0.72,
        "$\\theta$ (CW)",
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        bbox=_light_tag_bbox(RED, TINT_RED, pad=0.15),
        zorder=8,
    )
    _draw_arrow(ax_b, (-0.36, c_b[1] + 0.68), (0.14, c_b[1] + 0.48), color=RED, lw=1.0, rad=-0.12, mutation_scale=8, zorder=6)
    ax_b.text(
        c_b[0] + 0.94 * ux_b + 0.14,
        c_b[1] + 0.94 * uy_b + 0.08,
        "$\\vec{u}$",
        fontsize=10.6,
        fontweight="bold",
        color=RED,
        ha="center",
        va="center",
    )

    draw_auto_box(
        ax_b,
        0.0,
        -0.68,
        _t(
            lang,
            "互补：$\\varphi = 90^\\circ - \\theta\\ (\\mathrm{mod}\\ 360^\\circ)$\n$\\vec{u} = [\\sin\\theta,\\cos\\theta,0]^\\top = [\\cos\\varphi,\\sin\\varphi,0]^\\top$",
            "Relation: $\\varphi = 90^\\circ - \\theta\\ (\\mathrm{mod}\\ 360^\\circ)$\n$\\vec{u} = [\\sin\\theta,\\cos\\theta,0]^\\top = [\\cos\\varphi,\\sin\\varphi,0]^\\top$",
        ),
        min_w=2.92,
        min_h=0.60,
        fontsize=FS_MIN,
        facecolor=TINT_GREEN,
        edgecolor=GREEN,
        text_color=INK,
        pad_px=(6.0, 4.0),
        zorder=7,
    )

    # ==================================================================
    # (c) 3D Physics Spherical Coordinates (r, vartheta, varphi)
    # ==================================================================
    ax_c.set_xlim(-1.62, 1.62)
    ax_c.set_ylim(-1.12, 1.80)
    _draw_card(ax_c, -1.58, -1.08, 3.16, 2.84, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    ax_c.text(
        -1.48,
        1.64,
        _t(lang, "(c) 3D 球坐标 $(r, \\vartheta, \\varphi)$（余纬角 $\\vartheta$）", "(c) 3D Spherical $(r, \\vartheta, \\varphi)$ (Colatitude $\\vartheta$)"),
        fontsize=10.4,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="top",
    )

    def _p3(x, y, z):
        px, py = _iso_project(x, y, z, azim_deg=-35.0, elev_deg=22.0)
        return px, py + 0.34

    ox, oy = _p3(0, 0, 0)
    for vec, lbl, off in (
        ((1.10, 0, 0), "$+x$", (0.14, -0.06)),
        ((0, 1.10, 0), "$+y$", (0.14, 0.0)),
        ((0, 0, 0.96), "$+z$", (0.0, 0.11)),
    ):
        ex, ey = _p3(*vec)
        _draw_arrow(ax_c, (ox, oy), (ex, ey), color=CHARCOAL, lw=1.2, mutation_scale=10, zorder=3)
        ax_c.text(ex + off[0], ey + off[1], lbl, fontsize=FS_MIN, fontweight="semibold", color=CHARCOAL, ha="center", va="center")

    tt = np.linspace(0, 2 * math.pi, 120)
    eq_x, eq_y = _p3(0.80 * np.cos(tt), 0.80 * np.sin(tt), np.zeros_like(tt))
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
    ax_c.scatter([p_end[0]], [p_end[1]], color=BLUE, s=38, zorder=7)
    ax_c.text(p_end[0] + 0.16, p_end[1] + 0.08, "$r\\vec{u}$", fontsize=10.2, fontweight="bold", color=BLUE, ha="left", va="center")

    a_vth = np.linspace(0.0, vth, 40)
    ax_v, ay_v = _p3(0.46 * np.sin(a_vth) * math.cos(vph), 0.46 * np.sin(a_vth) * math.sin(vph), 0.46 * np.cos(a_vth))
    ax_c.plot(ax_v, ay_v, color=RED, lw=1.7, zorder=5)
    ax_c.text(ax_v[20] + 0.22, ay_v[20] + 0.14, "$\\vartheta$", fontsize=10.6, fontweight="bold", color=RED, ha="center", va="center")

    a_vph = np.linspace(0.0, vph, 30)
    ax_p, ay_p = _p3(0.46 * np.cos(a_vph), 0.46 * np.sin(a_vph), np.zeros_like(a_vph))
    ax_c.plot(ax_p, ay_p, color=GREEN, lw=1.7, zorder=5)
    ax_c.text(
        ax_p[14] + 0.14,
        ay_p[14] - 0.26,
        "$\\varphi$",
        fontsize=10.2,
        fontweight="bold",
        color=GREEN,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.08", facecolor=AXES_BG, edgecolor="none", alpha=0.92),
        zorder=8,
    )

    # Strictly uses \vartheta everywhere in bottom blue box (never \theta!)
    draw_auto_box(
        ax_c,
        0.0,
        -0.68,
        _t(
            lang,
            "球谐 / 物理：天顶 $\\vartheta=0^\\circ$，赤道 $\\vartheta=90^\\circ$\n$\\vec{u}=[\\sin\\vartheta\\cos\\varphi,\\sin\\vartheta\\sin\\varphi,\\cos\\vartheta]^\\top$",
            "Physics / SH: zenith $\\vartheta=0^\\circ$, equator $\\vartheta=90^\\circ$\n$\\vec{u}=[\\sin\\vartheta\\cos\\varphi,\\sin\\vartheta\\sin\\varphi,\\cos\\vartheta]^\\top$",
        ),
        min_w=2.92,
        min_h=0.60,
        fontsize=FS_MIN,
        facecolor=TINT_BLUE,
        edgecolor=BLUE,
        text_color=INK,
        pad_px=(6.0, 4.0),
        zorder=7,
    )

    # ==================================================================
    # (d) Elevation beta = 90 - vartheta & Local Head (SOFA / AES69)
    # ==================================================================
    ax_d.set_xlim(-1.62, 1.62)
    ax_d.set_ylim(-1.12, 1.80)
    _draw_card(ax_d, -1.58, -1.08, 3.16, 2.84, "", fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.08, zorder=0)
    ax_d.text(
        -1.48,
        1.64,
        _t(lang, "(d) 俯仰角 $\\beta = 90^\\circ - \\vartheta$ 与 SOFA 头坐标", "(d) Elevation $\\beta = 90^\\circ - \\vartheta$ & SOFA Head"),
        fontsize=10.4,
        fontweight="semibold",
        color=INK,
        ha="left",
        va="top",
    )

    oxd, oyd = _p3(0, 0, 0)
    head_axes = [
        ((1.05, 0, 0), _t(lang, "$+x_H$ (前)", "$+x_H$ (Front)"), (-0.06, -0.18)),
        ((0, 1.05, 0), _t(lang, "$+y_H$ (左)", "$+y_H$ (Left)"), (0.28, -0.06)),
        ((0, 0, 0.94), _t(lang, "$+z_H$ (顶)", "$+z_H$ (Up)"), (0.0, 0.12)),
    ]
    for vec, lbl, off in head_axes:
        ex, ey = _p3(*vec)
        _draw_arrow(ax_d, (oxd, oyd), (ex, ey), color=CHARCOAL, lw=1.2, mutation_scale=10, zorder=3)
        ax_d.text(ex + off[0], ey + off[1], lbl, fontsize=FS_MIN, fontweight="semibold", color=CHARCOAL, ha="center", va="center")

    ax_d.add_patch(Circle((oxd, oyd), 0.12, facecolor=TINT_PURPLE, edgecolor=PURPLE, lw=1.2, zorder=4))
    eqx, eqy = _p3(0.80 * np.cos(tt), 0.80 * np.sin(tt), np.zeros_like(tt))
    ax_d.plot(eqx, eqy, color=GRID, lw=1.1, ls="--", zorder=1)

    beta_rad = math.radians(36.0)
    phi_s = math.radians(36.0)
    hx = math.cos(beta_rad) * math.cos(phi_s)
    hy = math.cos(beta_rad) * math.sin(phi_s)
    hz = math.sin(beta_rad)
    h_end = _p3(hx, hy, hz)
    h_xy = _p3(hx, hy, 0.0)

    ax_d.plot([h_end[0], h_xy[0]], [h_end[1], h_xy[1]], color=MUTED, ls=":", lw=1.2, zorder=2)
    ax_d.plot([oxd, h_xy[0]], [oyd, h_xy[1]], color=GREEN, ls="--", lw=1.35, zorder=3)
    _draw_arrow(ax_d, (oxd, oyd), h_end, color=PURPLE, lw=2.1, mutation_scale=13, zorder=6)
    ax_d.scatter([h_end[0]], [h_end[1]], color=PURPLE, s=38, zorder=7)
    ax_d.text(h_end[0] + 0.16, h_end[1] + 0.08, "$\\vec{u}_H$", fontsize=10.2, fontweight="bold", color=PURPLE, ha="left", va="center")

    a_el = np.linspace(0.0, beta_rad, 35)
    ex_a, ey_a = _p3(0.54 * np.cos(a_el) * math.cos(phi_s), 0.54 * np.cos(a_el) * math.sin(phi_s), 0.54 * np.sin(a_el))
    ax_d.plot(ex_a, ey_a, color=RED, lw=1.7, zorder=5)
    ax_d.text(
        ex_a[16] + 0.25,
        ey_a[16] - 0.04,
        "$\\beta$",
        fontsize=10.6,
        fontweight="bold",
        color=RED,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.08", facecolor=AXES_BG, edgecolor="none", alpha=0.92),
        zorder=8,
    )

    a_ps = np.linspace(0.0, phi_s, 30)
    px_a, py_a = _p3(0.46 * np.cos(a_ps), 0.46 * np.sin(a_ps), np.zeros_like(a_ps))
    ax_d.plot(px_a, py_a, color=GREEN, lw=1.7, zorder=5)
    ax_d.text(
        px_a[15] + 0.16,
        py_a[15] - 0.20,
        "$\\varphi_H$",
        fontsize=FS_MIN,
        fontweight="bold",
        color=GREEN,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.08", facecolor=AXES_BG, edgecolor="none", alpha=0.92),
        zorder=8,
    )

    draw_auto_box(
        ax_d,
        0.0,
        -0.68,
        _t(
            lang,
            "SOFA 头坐标：$\\beta = 90^\\circ - \\vartheta$，$\\varphi_H = -\\theta$\n$\\vec{u}_H = [u_y, -u_x, u_z]^\\top$",
            "SOFA head: $\\beta = 90^\\circ - \\vartheta$, $\\varphi_H = -\\theta$\n$\\vec{u}_H = [u_y, -u_x, u_z]^\\top$",
        ),
        min_w=2.92,
        min_h=0.60,
        fontsize=FS_MIN,
        facecolor=TINT_PURPLE,
        edgecolor=PURPLE,
        text_color=INK,
        pad_px=(6.0, 4.0),
        zorder=7,
    )

    return fig


# ---------------------------------------------------------------------------
# fig139: Rank 1 / 2 / 3 disambiguation + Endfire 1/cos(theta) & out-of-domain
#         clipping aligned 100% with Worked Example 3-2 (d=4 cm, delta_tau=10 us)
# ---------------------------------------------------------------------------
def build_fig139(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.0, 5.75), dpi=DEFAULT_DPI)
    gs = GridSpec(
        3,
        2,
        figure=fig,
        width_ratios=[1.02, 1.08],
        height_ratios=[1.0, 1.0, 1.0],
        left=0.03,
        right=0.97,
        top=0.745,
        bottom=0.105,
        wspace=0.25,
        hspace=0.14,
    )
    ax_r1 = fig.add_subplot(gs[0, 0])
    ax_r2 = fig.add_subplot(gs[1, 0])
    ax_r3 = fig.add_subplot(gs[2, 0])
    ax_end = fig.add_subplot(gs[:, 1])

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "基线秩三维模糊消除（rank 1/2/3）与端射 $1/\\cos\\theta$ 越界恶化",
            "Baseline-Rank Ambiguity (rank 1/2/3) & Endfire $1/\\cos\\theta$ Clipping",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    # --- Panel (a1): rank(G) = 1 (1D ULA cone of confusion) ---
    ax_r1.set_xlim(-1.55, 1.85)
    ax_r1.set_ylim(-0.62, 0.72)
    ax_r1.set_aspect("equal")
    ax_r1.axis("off")
    _draw_card(ax_r1, -1.52, -0.59, 3.34, 1.28, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.07, zorder=0)
    ax_r1.text(
        -1.42,
        0.59,
        _t(lang, "(a) $\\mathrm{rank}(\\mathbf{G})=1$：1D 线阵锥面模糊", "(a) $\\mathrm{rank}(\\mathbf{G})=1$: 1D Cone Ambiguity"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="top",
    )

    ax_r1.plot([-1.32, 0.52], [-0.10, -0.10], color=CHARCOAL, lw=1.25, zorder=2)
    for xm in (-1.08, -0.76, -0.44):
        ax_r1.add_patch(Circle((xm, -0.10), 0.048, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5))

    apex = (-0.44, -0.10)
    cx_b, cy_b = 0.36, -0.10
    rx_b, ry_b = 0.14, 0.36
    ax_r1.add_patch(Polygon([apex, (cx_b, cy_b + ry_b), (cx_b, cy_b - ry_b)], closed=True, facecolor=TINT_RED, edgecolor="none", alpha=0.72, zorder=1))
    ax_r1.plot([apex[0], cx_b], [apex[1], cy_b + ry_b], color=RED, lw=1.5, zorder=4)
    ax_r1.plot([apex[0], cx_b], [apex[1], cy_b - ry_b], color=RED, lw=1.5, zorder=4)
    ax_r1.add_patch(Ellipse((cx_b, cy_b), 2 * rx_b, 2 * ry_b, facecolor=TINT_RED, edgecolor=RED, lw=1.45, alpha=0.85, zorder=4))
    ax_r1.scatter([cx_b, cx_b], [cy_b + ry_b, cy_b - ry_b], color=RED, s=28, zorder=6)
    ax_r1.text(0.62, -0.04, _t(lang, "同锥面等时差\n仅锁 $u_x$", "Equal TDOA\nfixes $u_x$ only"), fontsize=FS_MIN, color=RED, ha="left", va="center")

    # --- Panel (a2): rank(G) = 2 (2D Planar mirror ambiguity) ---
    ax_r2.set_xlim(-1.55, 1.85)
    ax_r2.set_ylim(-0.62, 0.72)
    ax_r2.set_aspect("equal")
    ax_r2.axis("off")
    _draw_card(ax_r2, -1.52, -0.59, 3.34, 1.28, "", fc=AXES_BG, ec=BORDER, lw=0.95, radius=0.07, zorder=0)
    ax_r2.text(
        -1.42,
        0.59,
        _t(lang, "$\\mathrm{rank}(\\mathbf{G})=2$：2D 平面阵上下镜像", "$\\mathrm{rank}(\\mathbf{G})=2$: 2D Planar Mirror"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=AMBER,
        ha="left",
        va="top",
    )

    plane_pts = [(-1.32, -0.22), (-0.12, -0.22), (0.20, 0.06), (-1.00, 0.06)]
    ax_r2.add_patch(Polygon(plane_pts, closed=True, facecolor=TINT_BLUE, edgecolor=BLUE, lw=1.15, alpha=0.85, zorder=2))
    for pm in ((-0.92, -0.14), (-0.36, -0.14), (-0.18, -0.02), (-0.74, -0.02)):
        ax_r2.add_patch(Circle(pm, 0.042, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5))

    orig_m = (-0.54, -0.08)
    up_pt = (0.04, 0.32)
    dn_pt = (0.04, -0.46)
    _draw_arrow(ax_r2, orig_m, up_pt, color=GREEN, lw=1.8, mutation_scale=10, zorder=6)
    _draw_arrow(ax_r2, orig_m, dn_pt, color=AMBER, lw=1.8, ls="--", mutation_scale=10, zorder=6)
    ax_r2.plot([up_pt[0], dn_pt[0]], [up_pt[1], dn_pt[1]], color=MUTED, ls=":", lw=1.0, zorder=3)
    ax_r2.text(0.18, 0.25, _t(lang, "上半球 $+u_z$", "Upper $+u_z$"), fontsize=FS_MIN, fontweight="semibold", color=GREEN, ha="left", va="center")
    ax_r2.text(0.18, -0.38, _t(lang, "镜像 $-u_z$", "Mirror $-u_z$"), fontsize=FS_MIN, fontweight="semibold", color=AMBER, ha="left", va="center")

    # --- Panel (a3): rank(G) = 3 (3D non-coplanar unique lock) ---
    ax_r3.set_xlim(-1.55, 1.85)
    ax_r3.set_ylim(-0.62, 0.72)
    ax_r3.set_aspect("equal")
    ax_r3.axis("off")
    _draw_card(ax_r3, -1.52, -0.59, 3.34, 1.28, "", fc=TINT_GREEN, ec=GREEN, lw=1.15, radius=0.07, zorder=0)
    ax_r3.text(
        -1.42,
        0.59,
        _t(lang, "$\\mathrm{rank}(\\mathbf{G})=3$：垫高离面阵元唯一锁定", "$\\mathrm{rank}(\\mathbf{G})=3$: 3D Non-Coplanar Lock"),
        fontsize=FS_MIN,
        fontweight="semibold",
        color=GREEN,
        ha="left",
        va="top",
    )

    ax_r3.add_patch(Polygon(plane_pts, closed=True, facecolor=AXES_BG, edgecolor=BLUE, lw=1.1, alpha=0.92, zorder=2))
    base_mics = [(-0.92, -0.14), (-0.36, -0.14), (-0.18, -0.02)]
    for pm in base_mics:
        ax_r3.add_patch(Circle(pm, 0.042, facecolor=BLUE, edgecolor=INK, lw=0.9, zorder=5))
    # Out-of-plane elevated 4th mic (height h > 0 breaks +/- u_z mirror!)
    top_mic = (-0.54, 0.28)
    ax_r3.plot([-0.54, -0.54], [-0.08, 0.28], color=GREEN, lw=1.5, ls="--", zorder=4)
    for pm in base_mics:
        ax_r3.plot([pm[0], top_mic[0]], [pm[1], top_mic[1]], color=BORDER, lw=0.9, ls=":", zorder=3)
    ax_r3.add_patch(Circle(top_mic, 0.052, facecolor=GREEN, edgecolor=INK, lw=1.0, zorder=6))
    _draw_arrow(ax_r3, (-0.54, -0.08), (0.08, 0.30), color=GREEN, lw=2.0, mutation_scale=11, zorder=7)
    ax_r3.text(0.32, 0.02, _t(lang, "离面高度 $h>0$\n消除镜像，唯一\n锁定三维 $\\vec{u}$", "Height $h>0$\nbreaks mirror:\nunique 3D $\\vec{u}$"), fontsize=FS_MIN, fontweight="semibold", color=GREEN, ha="left", va="center")

    # --- Panel (b): Endfire 1/cos(theta) & Example 3-2 (d=4 cm, delta_tau=10 us) ---
    _style_axis_clean(ax_end)
    ax_end.set_title(
        _t(lang, "(b) 端射 $1/\\cos\\theta$ 放大与越界截断（算例 3-2）", "(b) Endfire $1/\\cos\\theta$ & Out-of-Domain (Ex. 3-2)"),
        fontsize=FS_AX_TITLE,
        fontweight="semibold",
        color=INK,
        loc="left",
    )
    c_spd = 343.0
    d_m = 0.04
    tau_max = d_m / c_spd  # 116.618 us
    dt_10 = 10e-6
    dt_2 = 2e-6

    theta_deg = np.linspace(0.0, 86.5, 450)
    theta_r = np.deg2rad(theta_deg)
    sin_th = np.sin(theta_r)

    # First-order approximation for 10 us & 2 us
    err_lin_10 = np.rad2deg(c_spd * dt_10 / (d_m * np.cos(theta_r)))
    err_lin_2 = np.rad2deg(c_spd * dt_2 / (d_m * np.cos(theta_r)))

    # Exact negative-bias arcsin error for -10 us: |theta - arcsin(sin(theta) - c*dt/d)|
    sin_minus = np.clip(sin_th - c_spd * dt_10 / d_m, -1.0, 1.0)
    err_exact_minus_10 = np.abs(theta_deg - np.rad2deg(np.arcsin(sin_minus)))

    # Out-of-domain threshold where sin(theta) + c*dt_10/d > 1
    theta_clip_deg = math.degrees(math.asin(1.0 - c_spd * dt_10 / d_m))  # ~66.1 deg

    ax_end.axvspan(theta_clip_deg, 88.0, facecolor=TINT_RED, edgecolor="none", lw=0.0, alpha=0.30, zorder=0)
    ax_end.axvline(theta_clip_deg, color=RED, ls=":", lw=1.35, zorder=2)

    ax_end.plot(
        theta_deg,
        err_lin_10,
        color=RED,
        ls="--",
        lw=1.9,
        label=_t(lang, "$\\delta\\tau=10\\ \\mu\\mathrm{s}$ 一阶近似", "$\\delta\\tau=10\\ \\mu\\mathrm{s}$ 1st-order"),
        zorder=4,
    )
    ax_end.plot(
        theta_deg,
        err_exact_minus_10,
        color=BLUE,
        ls="-",
        lw=2.2,
        label=_t(lang, "$\\delta\\tau=-10\\ \\mu\\mathrm{s}$ 精确反演", "$\\delta\\tau=-10\\ \\mu\\mathrm{s}$ exact"),
        zorder=5,
    )
    ax_end.plot(
        theta_deg,
        err_lin_2,
        color=GREEN,
        ls="-.",
        lw=1.8,
        label=_t(lang, "$\\delta\\tau=2\\ \\mu\\mathrm{s}$ 参考", "$\\delta\\tau=2\\ \\mu\\mathrm{s}$ ref."),
        zorder=4,
    )

    # Exact Example 3-2 anchor markers: 0 deg (4.92 deg) and 85 deg (-10 us => 19.43 deg)
    e0_exact = math.degrees(math.asin(c_spd * dt_10 / d_m))  # 4.92 deg
    e85_minus = 85.0 - math.degrees(math.asin(math.sin(math.radians(85.0)) - c_spd * dt_10 / d_m))  # 19.43 deg
    ax_end.scatter([0.0, 85.0], [e0_exact, e85_minus], color=BLUE, s=48, edgecolor=INK, lw=0.8, zorder=7)

    add_callout_box(
        ax_end,
        _t(lang, "正横 $0^\\circ$：$4.9^\\circ$", "Broadside $0^\\circ$: $4.9^\\circ$"),
        xy=(0.0, e0_exact),
        xytext=(12.0, 12.2),
        color=BLUE,
        fontsize=FS_MIN,
        rad=-0.16,
    )
    add_callout_box(
        ax_end,
        _t(lang, "$85^\\circ$ 负偏 $-10\\ \\mu\\mathrm{s}$：\n精确偏差 $19.4^\\circ$", "$85^\\circ$ ($-10\\ \\mu\\mathrm{s}$):\nexact $19.4^\\circ$ err"),
        xy=(85.0, e85_minus),
        xytext=(24.0, 22.8),
        color=BLUE,
        fontsize=FS_MIN,
        rad=0.14,
    )
    add_callout_box(
        ax_end,
        _t(lang, "$+10\\ \\mu\\mathrm{s}$ 越界区\n$|\\hat{\\tau}| > \\tau_{\\max}$ 跳出实数域", "$+10\\ \\mu\\mathrm{s}$ clip zone\n$|\\hat{\\tau}| > \\tau_{\\max}$ (no real $\\arcsin$)"),
        xy=(74.5, 36.0),
        xytext=(6.0, 35.5),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.08,
        facecolor=PAPER_BG,
    )

    ax_end.set_xlim(-2.0, 88.0)
    ax_end.set_ylim(0.0, 44.0)
    ax_end.set_xticks([0, 20, 40, 60, 70, 85])
    ax_end.set_xticklabels(["0°", "20°", "40°", "60°", "70°", "85°"], fontsize=FS_MIN)
    ax_end.set_xlabel(_t(lang, "入射角 $|\\theta|$ (°)（$d=4\\ \\mathrm{cm},\\ \\tau_{\\max}=116.6\\ \\mu\\mathrm{s}$）", "Incidence $|\\theta|$ (°) ($d=4\\ \\mathrm{cm},\\ \\tau_{\\max}=116.6\\ \\mu\\mathrm{s}$)"), fontsize=10.0)
    ax_end.set_ylabel(_t(lang, "测角误差 $|\\delta\\theta|$ (°)", "Bearing error $|\\delta\\theta|$ (°)"), fontsize=10.2)
    place_top_legend(ax_end, ncol=2, fontsize=FS_MIN, pad_title=1.06)
    return fig


# ---------------------------------------------------------------------------
# fig140: Three array hardware mismatches on steering phase & basic DSB pattern
#         (ZERO forward spoiler of Ch. 5 MVDR or diagonal loading!)
# ---------------------------------------------------------------------------
def build_fig140(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(1, 3, figsize=(9.0, 4.85), dpi=DEFAULT_DPI)
    fig.subplots_adjust(left=0.08, right=0.975, top=0.73, bottom=0.145, wspace=0.18)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "阵列三大硬件失配对导向矢量与基础 DSB 方向图的直接破坏",
            "Three Hardware Mismatches on Steering Phase & Basic DSB Pattern",
        ),
        y=0.968,
        fontsize=FS_SUP_MAIN,
    )

    M = 6
    d = 0.04
    c_spd = 343.0
    pos_nom = np.arange(M, dtype=np.float64) * d
    theta_deg = np.linspace(-90.0, 90.0, 721)
    theta_rad = np.deg2rad(theta_deg)

    def _steer(freq: float, pos: np.ndarray, ang_rad: np.ndarray | float) -> np.ndarray:
        k = 2.0 * np.pi * freq / c_spd
        ang_arr = np.atleast_1d(ang_rad)
        return np.exp(1j * k * np.outer(pos, np.sin(ang_arr)))

    def _dsb_pattern_db(a_look_nom: np.ndarray, A_true: np.ndarray) -> np.ndarray:
        # Basic Delay-and-Sum weights: w_DSB = a_nom(theta_0) / M
        w_dsb = a_look_nom / float(len(a_look_nom))
        resp = np.abs(w_dsb.conj() @ A_true)
        return 20.0 * np.log10(np.maximum(resp, 1e-4))

    # ==================================================================
    # (a) Gain / Phase Mismatch (f = 2.5 kHz, look = 0 deg)
    # ==================================================================
    f_a = 2500.0
    A_nom_a = _steer(f_a, pos_nom, theta_rad)
    a0_a = _steer(f_a, pos_nom, 0.0)[:, 0]

    # Realistic uncalibrated MEMS gain/phase spread (±2 dB, ±20 deg)
    g_amp = np.array([1.00, 1.24, 0.79, 1.22, 0.80, 1.18])
    g_ph = np.deg2rad(np.array([0.0, 22.0, -19.0, 18.0, -21.0, 16.0]))
    g_vec = g_amp * np.exp(1j * g_ph)
    A_true_a = g_vec[:, None] * A_nom_a

    p_id_a = _dsb_pattern_db(a0_a, A_nom_a)
    p_mis_a = _dsb_pattern_db(a0_a, A_true_a)

    ax = axes[0]
    _style_axis_clean(ax)
    ax.set_title(
        _t(lang, "(a) 幅相失配 (±2 dB, ±20°)", "(a) Gain/Phase (±2 dB, ±20°)"),
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )
    l_id, = ax.plot(theta_deg, p_id_a, color=BLUE, lw=1.8, ls="-", label=_t(lang, "理想 DSB 方向图", "Ideal DSB"), zorder=3)
    l_mis, = ax.plot(theta_deg, p_mis_a, color=RED, lw=1.9, ls="--", label=_t(lang, "失配后 DSB 方向图", "Mismatched DSB"), zorder=4)
    l_lk = ax.axvline(0.0, color=CHARCOAL, ls=":", lw=1.1, label=_t(lang, "名义指向 $\\theta_0$", "Nominal look $\\theta_0$"), zorder=2)

    # First ideal null around ~ +35 deg gets filled up sharply
    null_region = (theta_deg > 20.0) & (theta_deg < 48.0)
    idx_null = int(np.argmin(p_id_a[null_region])) + int(np.argmax(null_region))
    th_null = float(theta_deg[idx_null])
    val_fill = float(p_mis_a[idx_null])
    add_callout_box(
        ax,
        _t(lang, f"零陷填平\n({val_fill:.0f} dB)", f"Null filled\n({val_fill:.0f} dB)"),
        xy=(th_null, val_fill),
        xytext=(-84.0, -34.5),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )
    ax.set_ylabel(_t(lang, "DSB 波束响应 (dB)", "DSB response (dB)"), fontsize=10.2)

    # ==================================================================
    # (b) Element Position Tolerance (±4 mm @ 4.0 kHz, look = +30 deg)
    # ==================================================================
    f_b = 4000.0
    th0_b = math.radians(30.0)
    pos_err = np.array([0.0, 0.0042, -0.0045, 0.0040, -0.0038, 0.0044])
    pos_true_b = pos_nom + pos_err

    A_nom_b = _steer(f_b, pos_nom, theta_rad)
    A_true_b = _steer(f_b, pos_true_b, theta_rad)
    a0_b = _steer(f_b, pos_nom, th0_b)[:, 0]

    p_id_b = _dsb_pattern_db(a0_b, A_nom_b)
    p_mis_b = _dsb_pattern_db(a0_b, A_true_b)

    ax = axes[1]
    _style_axis_clean(ax)
    ax.set_title(
        _t(lang, "(b) 位置公差 (±4 mm @ 4 kHz)", "(b) Position Error (±4 mm @ 4 kHz)"),
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )
    ax.axvline(30.0, color=CHARCOAL, ls=":", lw=1.1, zorder=2)
    ax.plot(theta_deg, p_id_b, color=BLUE, lw=1.8, ls="-", zorder=3)
    ax.plot(theta_deg, p_mis_b, color=RED, lw=1.9, ls="--", zorder=4)

    # Highlight sidelobe elevation & null fill in the left half-plane cleanly inside bounds
    sl_mask = (theta_deg > -65.0) & (theta_deg < -10.0)
    idx_sl = int(np.argmin(p_id_b[sl_mask])) + int(np.argmax(sl_mask))
    add_callout_box(
        ax,
        _t(lang, "高频相位散裂\n旁瓣抬升", "HF phase scatter\nraises sidelobes"),
        xy=(float(theta_deg[idx_sl]), float(p_mis_b[idx_sl])),
        xytext=(-82.0, -34.5),
        color=RED,
        fontsize=FS_MIN,
        rad=0.14,
    )

    # ==================================================================
    # (c) Clock / Sampling Skew (progressive 45 us/mic @ 3.0 kHz, look = 0 deg)
    # ==================================================================
    f_c = 3000.0
    dt_step = 45e-6  # progressive ADC / link delay skew per channel
    skew_phase = np.exp(-2j * np.pi * f_c * (np.arange(M) * dt_step))
    A_nom_c = _steer(f_c, pos_nom, theta_rad)
    A_true_c = skew_phase[:, None] * A_nom_c
    a0_c = _steer(f_c, pos_nom, 0.0)[:, 0]

    p_id_c = _dsb_pattern_db(a0_c, A_nom_c)
    p_mis_c = _dsb_pattern_db(a0_c, A_true_c)

    idx_pk_c = int(np.argmax(p_mis_c))
    th_pk_c = float(theta_deg[idx_pk_c])  # ~ +22.7 deg squint!
    idx_0 = int(np.argmin(np.abs(theta_deg - 0.0)))
    drop_0 = float(p_mis_c[idx_0])

    ax = axes[2]
    _style_axis_clean(ax)
    ax.set_title(
        _t(lang, "(c) 时钟偏移 (45 μs/麦 @ 3 kHz)", "(c) Clock Skew (45 μs/ch @ 3 kHz)"),
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
        loc="left",
        pad=8,
    )
    ax.axvline(0.0, color=CHARCOAL, ls=":", lw=1.1, zorder=2)
    ax.plot(theta_deg, p_id_c, color=BLUE, lw=1.8, ls="-", zorder=3)
    ax.plot(theta_deg, p_mis_c, color=RED, lw=1.9, ls="--", zorder=4)
    ax.scatter([th_pk_c], [float(p_mis_c[idx_pk_c])], color=RED, s=40, zorder=6)

    add_callout_box(
        ax,
        _t(lang, f"主瓣偏斜 {th_pk_c:+.0f}°\n目标跌 {drop_0:.1f} dB", f"Squint {th_pk_c:+.0f}°\nLoss {drop_0:.1f} dB"),
        xy=(0.0, drop_0),
        xytext=(-84.0, -34.5),
        color=RED,
        fontsize=FS_MIN,
        rad=-0.12,
    )

    for idx_ax, ax in enumerate(axes):
        ax.set_xlim(-90.0, 90.0)
        ax.set_ylim(-44.0, 6.5)  # ample headroom above 0 dB so peaks never clip!
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.set_xticklabels(["−90°", "−45°", "0°", "+45°", "+90°"], fontsize=FS_MIN)
        ax.set_xlabel(_t(lang, "方位角 $\\theta$ (°)", "Azimuth $\\theta$ (°)"), fontsize=10.0)
        if idx_ax > 0:
            ax.set_yticklabels([])

    fig.legend(
        [l_id, l_mis, l_lk],
        [l_id.get_label(), l_mis.get_label(), l_lk.get_label()],
        loc="upper center",
        bbox_to_anchor=(0.52, 0.895),
        ncol=3,
        fontsize=FS_MIN,
        frameon=True,
        facecolor=PAPER_BG,
        edgecolor=BORDER,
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

            w_in, _ = fig.get_size_inches()
            if w_in > MAX_FIGURE_WIDTH + 1e-6:
                raise RuntimeError(f"{fname} ({cur_lang}) width {w_in:.2f} in > {MAX_FIGURE_WIDTH} in")

            if check_collisions:
                issues = check_figure_text_collisions(fig, strict_gates=True)
                if issues:
                    for item in issues:
                        gate = item.get("gate", "BASE")
                        all_issues.append(f"[{cur_lang}] {fname} [{gate}/{item['kind']}]: {item['detail']}")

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
        description="Build bilingual pedagogical figures Part 1 (fig127-fig140)."
    )
    parser.add_argument("--lang", default="both", choices=("zh", "en", "both"))
    parser.add_argument("--only", nargs="+", default=None)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--no-collision-check", action="store_true")
    args = parser.parse_args(argv)

    if args.list:
        for fname in FIGURE_FILENAMES:
            print(fname)
        return 0

    build_all(
        lang=args.lang,
        only=_parse_only(args.only),
        check_collisions=not args.no_collision_check,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
