# -*- coding: utf-8 -*-
"""Phase 3 golden pedagogical diagrams — Part 2 (fig141–fig154, native bilingual).

Self-contained publication-grade Matplotlib builders for Chapters 04–08:
  - fig141_root_music_esprit_geometry.png  (ch04: root-MUSIC unit circle & ESPRIT shift-invariance)
  - fig142_dpd_reverb_aic_mdl.png          (ch04: DPD time-frequency test & AIC/MDL source counting)
  - fig143_sparse_gridless_seld_accdoa.png (ch04: off-grid basis mismatch vs gridless & SELD ACCDOA)
  - fig144_resolution_threshold_crlb.png   (ch04: Rayleigh vs MUSIC resolution & narrow/wideband CRLB)
  - fig145_dma_patterns_eq_cost.png        (ch05: 1st/2nd-order DMA polar patterns & WNG rolloff cost)
  - fig146_sdw_mwf_decomposition.png       (ch05: SDW-MWF = MVDR + Wiener postfilter & Pareto curve)
  - fig147_amp_clipping_smartpa_tap.png    (ch06: PA clipping harmonics & Pre-PA vs Post-PA IV-sense)
  - fig148_pbfdkf_step_reconvergence.png   (ch06: PBFDKF dual-uncertainty step control vs NLMS)
  - fig149_rir_wpe_delay_taps.png          (ch07: RIR three-zone segmentation & WPE delay/taps)
  - fig150_wpe_mvdr_vs_wpd.png             (ch07: Cascaded WPE->MVDR vs joint WPD architecture & gains)
  - fig151_auxiva_ilrma_overiva_models.png (ch08: AuxIVA, ILRMA, and OverIVA mechanism triptych)
  - fig152_fastmnmf_joint_diag.png         (ch08: Full-rank MNMF vs FastMNMF joint diagonalization)
  - fig153_cacgmm_sphere_gss_error.png     (ch08: cACGMM unit-sphere clustering & GSS boundary failure)
  - fig154_sisdr_orthogonal_projection.png (ch08: SI-SDR orthogonal projection & scale/silence traps)

Visual styling delegates to ``scripts/plot_style.py``. Every builder accepts
``lang: str = "zh"`` (``"zh"`` or ``"en"``), outputs clean native bilingual
figures with zero text collisions and zero canvas-bounds clipping, and writes
256-color indexed PNGs (``quantize=True``; continuous heatmap ``fig142`` uses
``quantize=False``) with full provenance metadata.

Usage (from repository root):
    .venv/bin/python scripts/pedagogy_figures_part2.py --lang both
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import (
    Arc,
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)
import matplotlib.pyplot as plt
import matplotlib.text as mtext
import matplotlib.ticker as mticker
import numpy as np

try:
    from scripts import plot_style
except ModuleNotFoundError:
    import plot_style  # type: ignore[no-redef]

# ---------------------------------------------------------------------------
# Unified warm academic visual tokens from scripts/plot_style.py
# ---------------------------------------------------------------------------
PAPER_BG = plot_style.PAPER_BG
AXES_BG = plot_style.AXES_BG
BORDER = plot_style.BORDER
GRID = plot_style.GRID
INK = plot_style.INK
MUTED = plot_style.MUTED

BLUE = plot_style.BLUE
RED = plot_style.RED
GREEN = plot_style.GREEN
AMBER = plot_style.AMBER
PURPLE = plot_style.PURPLE
CHARCOAL = plot_style.CHARCOAL

TINT_BLUE = plot_style.TINT_BLUE
TINT_RED = plot_style.TINT_RED
TINT_GREEN = plot_style.TINT_GREEN
TINT_AMBER = plot_style.TINT_AMBER
TINT_PURPLE = plot_style.TINT_PURPLE
TINT_NEUTRAL = plot_style.TINT_NEUTRAL

FS_SUP = plot_style.FS_SUP
FS_TITLE = plot_style.FS_TITLE
FS_LABEL = plot_style.FS_LABEL
FS_LEGEND = plot_style.FS_LEGEND
FS_TICK = plot_style.FS_TICK
FS_CALLOUT = plot_style.FS_CALLOUT
FS_PANEL = plot_style.FS_PANEL

SOURCE_SCRIPT_REL = "scripts/pedagogy_figures_part2.py"

# Strict English purity check: zero CJK ideographs, CJK punctuation, or fullwidth chars
_EN_FORBIDDEN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")


def _norm_lang(lang: str) -> str:
    norm = lang.strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if _norm_lang(lang) == "zh" else en


def _prep_fig(
    lang: str,
    figsize: tuple[float, float],
) -> tuple[str, plt.Figure]:
    norm = _norm_lang(lang)
    plot_style.apply_book_style(lang=norm)
    fig = plt.figure(figsize=figsize, dpi=plot_style.DEFAULT_DPI, facecolor=PAPER_BG)
    return norm, fig


def _card(
    ax: plt.Axes,
    cx: float,
    cy: float,
    w: float,
    h: float,
    text: str = "",
    *,
    fc: str = PAPER_BG,
    ec: str = BLUE,
    tc: str = INK,
    fontsize: float = 9.6,
    lw: float = 1.2,
    ls: str = "-",
    radius: float = 0.08,
    fontweight: str = "normal",
    linespacing: float = 1.24,
    zorder: int = 3,
    alpha: float = 1.0,
) -> FancyBboxPatch:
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
            fontsize=fontsize,
            color=tc,
            fontweight=fontweight,
            linespacing=linespacing,
            zorder=zorder + 1,
        )
    return patch


def _auto_card(
    ax: plt.Axes,
    cx: float,
    cy: float,
    text: str,
    *,
    min_w: float = 0.0,
    min_h: float = 0.0,
    max_w: float | None = None,
    fc: str = PAPER_BG,
    ec: str = BLUE,
    tc: str = INK,
    fontsize: float = 9.6,
    lw: float = 1.2,
    ls: str = "-",
    pad_px: tuple[float, float] = (8.0, 5.5),
    fontweight: str = "normal",
    linespacing: float = 1.24,
    zorder: int = 4,
    alpha: float = 1.0,
) -> tuple[FancyBboxPatch, mtext.Text]:
    return plot_style.draw_auto_box(
        ax,
        cx,
        cy,
        text,
        min_w=min_w,
        min_h=min_h,
        max_w=max_w,
        pad_px=pad_px,
        fontsize=fontsize,
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        text_color=tc,
        fontweight=fontweight,
        linespacing=linespacing,
        zorder=zorder,
    )


def _patch_bounds(patch: FancyBboxPatch) -> tuple[float, float, float, float]:
    """Return (x0, y0, x1, y1) in data coordinates for a FancyBboxPatch."""
    x0, y0 = patch.get_x(), patch.get_y()
    return (x0, y0, x0 + patch.get_width(), y0 + patch.get_height())


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.35,
    ls: str = "-",
    ms: float = 10.5,
    rad: float = 0.0,
    style: str = "-|>",
    zorder: int = 5,
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        p0,
        p1,
        arrowstyle=style,
        mutation_scale=ms,
        linewidth=lw,
        linestyle=ls,
        color=color,
        connectionstyle=f"arc3,rad={rad}",
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _style_data_ax(ax: plt.Axes) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.7, alpha=0.85)


def _setup_canvas_ax(
    ax: plt.Axes,
    xlim: tuple[float, float],
    ylim: tuple[float, float],
) -> None:
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_facecolor(PAPER_BG)
    ax.axis("off")


# ===========================================================================
# fig141: root-MUSIC unit circle & ESPRIT shift-invariance
# ===========================================================================
def fig141_root_music_esprit_geometry(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.8, 5.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.08], wspace=0.14)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Exact root-MUSIC polynomial root simulation (book +j lead convention) ----
    rng = np.random.default_rng(141)
    M = 8
    d_lam = 0.5
    thetas_deg = np.array([-26.0, 34.0])
    K = len(thetas_deg)
    L = 220
    snr_db = 12.0
    snr_lin = 10.0 ** (snr_db / 10.0)

    m_idx = np.arange(M)[:, None]
    # Unified book positive-exponent steering convention: a_m(theta) = exp(+j 2 pi d/lam m sin(theta))
    A = np.exp(+1j * 2.0 * np.pi * d_lam * m_idx * np.sin(np.deg2rad(thetas_deg))[None, :])
    S = (rng.standard_normal((K, L)) + 1j * rng.standard_normal((K, L))) / np.sqrt(2.0)
    V = (rng.standard_normal((M, L)) + 1j * rng.standard_normal((M, L))) / np.sqrt(2.0 * snr_lin)
    X = A @ S + V
    R_hat = (X @ X.conj().T) / L

    eigvals, eigvecs = np.linalg.eigh(R_hat)
    U_n = eigvecs[:, : M - K]
    C = U_n @ U_n.conj().T

    # Polynomial P(z) = z^{M-1} sum_{r=-(M-1)}^{M-1} c_r z^r = 0, c_r = sum_{q-p=r} C_{p,q}
    # For z = exp(+j 2 pi d/lam sin(theta)), upper half-circle -> theta > 0, lower -> theta < 0
    coeffs = np.array([np.sum(np.diag(C, k=r)) for r in range(M - 1, -M, -1)])
    roots = np.roots(coeffs)
    inside = roots[np.abs(roots) <= 1.0 + 1e-6]
    outside = roots[np.abs(roots) > 1.0 + 1e-6]

    dist_to_uc = np.abs(1.0 - np.abs(inside))
    sig_order = np.argsort(dist_to_uc)
    sig_roots = inside[sig_order[:K]]
    spurious_in = inside[sig_order[K:]]
    # Sort signal roots by angle ascending: index 0 -> -26 deg (lower), index 1 -> +34 deg (upper)
    sig_roots = sig_roots[np.argsort(np.angle(sig_roots))]
    sig_recip = 1.0 / np.conj(sig_roots)

    _style_data_ax(ax_l)
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.set_xlim(-1.45, 1.85)
    ax_l.set_ylim(-1.42, 1.44)
    ax_l.axhline(0.0, color=BORDER, lw=0.9, zorder=1)
    ax_l.axvline(0.0, color=BORDER, lw=0.9, zorder=1)

    phi = np.linspace(0.0, 2.0 * np.pi, 360)
    ax_l.plot(np.cos(phi), np.sin(phi), color=CHARCOAL, lw=1.4, ls="--", zorder=2)
    ax_l.fill(np.cos(phi), np.sin(phi), color=TINT_BLUE, alpha=0.30, zorder=0)

    ax_l.scatter(
        spurious_in.real,
        spurious_in.imag,
        s=44,
        facecolors="none",
        edgecolors=RED,
        linewidths=1.35,
        marker="o",
        zorder=4,
        label=_t(norm, "杂散根（远离单位圆）", "Spurious roots"),
    )

    ax_l.scatter(
        sig_roots.real,
        sig_roots.imag,
        s=115,
        color=GREEN,
        edgecolors=INK,
        linewidths=0.8,
        marker="*",
        zorder=6,
        label=_t(norm, "信号根（圆内贴近 |z|=1）", "Signal roots (inside |z|=1)"),
    )
    ax_l.scatter(
        sig_recip.real,
        sig_recip.imag,
        s=48,
        facecolors=TINT_GREEN,
        edgecolors=GREEN,
        linewidths=1.1,
        marker="^",
        zorder=5,
        label=_t(norm, "共轭倒数成对根 $1/z^*$", "Reciprocal pair $1/z^*$"),
    )

    for idx_r, r in enumerate(sig_roots):
        ang = np.angle(r)
        ax_l.plot([0.0, r.real], [0.0, r.imag], color=GREEN, lw=1.35, ls="-", zorder=4)
        theta_est = np.rad2deg(np.arcsin(np.clip(+ang / (2.0 * np.pi * d_lam), -1.0, 1.0)))
        if idx_r == 0:
            # Lower half-circle -> negative angle (-26 deg)
            ax_l.annotate(
                f"$z_1$: $\\hat{{\\theta}}_1={theta_est:+.1f}^\\circ$\n$|z_1|={abs(r):.3f}$",
                xy=(r.real, r.imag),
                xytext=(0.48, -1.05),
                fontsize=9.6,
                color=INK,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=1.0),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=5),
                zorder=7,
            )
        else:
            # Upper half-circle -> positive angle (+34 deg)
            ax_l.annotate(
                f"$z_2$: $\\hat{{\\theta}}_2={theta_est:+.1f}^\\circ$\n$|z_2|={abs(r):.3f}$",
                xy=(r.real, r.imag),
                xytext=(0.48, 0.96),
                fontsize=9.6,
                color=INK,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=1.0),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=5),
                zorder=7,
            )

    ax_l.text(
        -1.36,
        -1.30,
        _t(norm, "$|z|=1$ 免网格求根", "$|z|=1$ grid-free"),
        fontsize=9.6,
        color=MUTED,
        ha="left",
        va="bottom",
        bbox=dict(boxstyle="round,pad=0.16", fc=AXES_BG, ec="none", alpha=0.92),
        zorder=6,
    )
    ax_l.set_xlabel(_t(norm, "实部 $\\mathrm{Re}(z)$", "Real part $\\mathrm{Re}(z)$"), fontsize=10.2)
    ax_l.set_ylabel(_t(norm, "虚部 $\\mathrm{Im}(z)$", "Imaginary part $\\mathrm{Im}(z)$"), fontsize=10.2)
    ax_l.set_title(
        _t(norm, "root-MUSIC 复平面多项式求根", "root-MUSIC Complex-Plane Rooting"),
        fontsize=11.0,
        pad=8,
    )
    ax_l.tick_params(labelsize=9.6)
    plot_style.place_top_legend(ax_l, ncol=1, fontsize=9.5, pad_title=1.08)
    plot_style.add_panel_label(ax_l, "a", x=-0.12, y=1.22)

    # ---- (b) ESPRIT shift-invariance subarray schematic ----
    fig.subplots_adjust(left=0.075, right=0.985, top=0.78, bottom=0.10)
    _setup_canvas_ax(ax_r, (0.0, 10.0), (0.0, 10.0))
    ax_r.set_title(
        _t(norm, "ESPRIT 平移不变双子阵与旋转算子", "ESPRIT Shift-Invariant Subarrays & Rotation"),
        fontsize=11.0,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_r, "b", x=-0.02, y=1.04)

    # Incoming plane wave from upper-right (theta > 0 reaches higher-index right mics first -> +j phase lead)
    mic_xs = np.linspace(1.25, 8.75, 6)
    mic_y = 6.45
    theta_rad = np.deg2rad(14.0)

    # Compute exact visual perpendicular wavefront slope using true axes physical aspect ratio
    pos_r = ax_r.get_position()
    fig_w_in, fig_h_in = fig.get_size_inches()
    r_px = (pos_r.height * fig_h_in / 10.0) / (pos_r.width * fig_w_in / 10.0)
    dx_ray = +0.92 * np.sin(theta_rad)
    dy_ray = +0.92 * np.cos(theta_rad)
    m_wf = -(dx_ray / dy_ray) / (r_px ** 2)

    # Place wavefront line strictly perpendicular to incoming rays in display pixels, clear of top text
    x_wf_mid, y_wf_mid = 5.20, 8.48
    wf_x0, wf_x1 = 1.15, 9.25
    wf_y0 = y_wf_mid + m_wf * (wf_x0 - x_wf_mid)
    wf_y1 = y_wf_mid + m_wf * (wf_x1 - x_wf_mid)
    ax_r.plot([wf_x0, wf_x1], [wf_y0, wf_y1], color=AMBER, lw=1.6, ls="--", zorder=2)

    for mx in mic_xs:
        # Start each ray ON the perpendicular wavefront so all 6 rays have equal length & exact 90 deg angle
        x_start = mx + dx_ray
        y_start = y_wf_mid + m_wf * (x_start - x_wf_mid)
        _arrow(
            ax_r,
            (x_start, y_start),
            (x_start - dx_ray, y_start - dy_ray),
            color=AMBER,
            lw=1.2,
            ms=8.5,
            zorder=2,
        )
    ax_r.text(
        5.00,
        9.68,
        _t(
            norm,
            "正角 $\\theta>0$ 来波：右侧阵元相位超前",
            "Plane wave $\\theta>0$: right mics lead in phase",
        ),
        ha="center",
        va="center",
        fontsize=9.6,
        color=AMBER,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.92),
        zorder=7,
    )

    # Subarray 1 (mics 1..5)
    sa1_x0 = mic_xs[0] - 0.52
    sa1_w = (mic_xs[4] - mic_xs[0]) + 1.04
    ax_r.add_patch(
        FancyBboxPatch(
            (sa1_x0, mic_y - 0.44),
            sa1_w,
            0.94,
            boxstyle="round,pad=0.0,rounding_size=0.16",
            facecolor=TINT_BLUE,
            edgecolor=BLUE,
            linewidth=1.35,
            alpha=0.72,
            zorder=1,
        )
    )
    ax_r.text(
        sa1_x0 + 0.08,
        mic_y + 0.84,
        _t(norm, "子阵 1 (1～5): $\\mathbf{A}_1$", "Subarray 1 (1–5): $\\mathbf{A}_1$"),
        ha="left",
        va="center",
        fontsize=9.6,
        color=BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.12", fc=PAPER_BG, ec="none", alpha=0.95),
        zorder=7,
    )

    # Subarray 2 (mics 2..6)
    sa2_x0 = mic_xs[1] - 0.52
    sa2_w = (mic_xs[5] - mic_xs[1]) + 1.04
    ax_r.add_patch(
        FancyBboxPatch(
            (sa2_x0, mic_y - 0.74),
            sa2_w,
            0.96,
            boxstyle="round,pad=0.0,rounding_size=0.16",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.35,
            ls="--",
            alpha=0.52,
            zorder=2,
        )
    )
    ax_r.text(
        sa2_x0 + sa2_w - 0.05,
        mic_y - 1.15,
        _t(
            norm,
            "子阵 2 (2～6): $\\mathbf{A}_2 = \\mathbf{A}_1\\mathbf{\\Phi}$",
            "Subarray 2 (2–6): $\\mathbf{A}_2 = \\mathbf{A}_1\\mathbf{\\Phi}$",
        ),
        ha="right",
        va="center",
        fontsize=9.6,
        color=GREEN,
        fontweight="semibold",
    )

    for i, mx in enumerate(mic_xs, start=1):
        c_edge = BLUE if i == 1 else (GREEN if i == 6 else CHARCOAL)
        ax_r.add_patch(Circle((mx, mic_y), 0.27, fc="#FFFFFF", ec=c_edge, lw=1.6, zorder=5))
        ax_r.text(mx, mic_y, str(i), ha="center", va="center", fontsize=9.6, fontweight="semibold", color=INK, zorder=6)

    _arrow(ax_r, (mic_xs[0] + 0.06, mic_y - 1.06), (mic_xs[1] - 0.06, mic_y - 1.06), color=RED, lw=1.6, ms=9.5, style="<|-|>", zorder=6)
    ax_r.text(
        0.5 * (mic_xs[0] + mic_xs[1]),
        mic_y - 1.48,
        _t(norm, "平移 $\\Delta$", "Shift $\\Delta$"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=RED,
        fontweight="semibold",
    )

    # Bottom 3-step algebraic pipeline using draw_auto_box (strictly inside boxes, +j lead convention)
    y_box = 3.55
    p1, _ = _auto_card(
        ax_r,
        1.58,
        y_box,
        _t(
            norm,
            "1. 子空间切片\n$\\mathbf{E}_{s1},\\;\\mathbf{E}_{s2}$\n存在可逆 $\\mathbf{T}$",
            "1. Subspace Slice\n$\\mathbf{E}_{s1},\\;\\mathbf{E}_{s2}$\nvia nonsing. $\\mathbf{T}$",
        ),
        min_w=2.65,
        min_h=1.80,
        max_w=2.95,
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=9.5,
        pad_px=(6.5, 5.0),
    )
    p2, _ = _auto_card(
        ax_r,
        5.00,
        y_box,
        _t(
            norm,
            "2. 旋转不变\n$\\mathbf{E}_{s2}=\\mathbf{E}_{s1}\\mathbf{\\Psi}$\n$\\mathbf{\\Psi}=\\mathbf{T}^{-1}\\mathbf{\\Phi}\\mathbf{T}$",
            "2. Shift Invariance\n$\\mathbf{E}_{s2}=\\mathbf{E}_{s1}\\mathbf{\\Psi}$\n$\\mathbf{\\Psi}=\\mathbf{T}^{-1}\\mathbf{\\Phi}\\mathbf{T}$",
        ),
        min_w=2.70,
        min_h=1.80,
        max_w=3.05,
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=9.5,
        pad_px=(6.5, 5.0),
    )
    p3, _ = _auto_card(
        ax_r,
        8.42,
        y_box,
        _t(
            norm,
            "3. 特征值 → DOA\n$\\phi_k = e^{+\\mathrm{j}\\frac{2\\pi\\Delta}{\\lambda}\\sin\\theta_k}$\n闭式免网格",
            "3. Eig. $\\to$ DOA\n$\\phi_k = e^{+\\mathrm{j}\\frac{2\\pi\\Delta}{\\lambda}\\sin\\theta_k}$\nClosed-form",
        ),
        min_w=2.65,
        min_h=1.80,
        max_w=3.05,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.5,
        pad_px=(6.5, 5.0),
    )
    b1 = _patch_bounds(p1)
    b2 = _patch_bounds(p2)
    b3 = _patch_bounds(p3)
    _arrow(ax_r, (b1[2] + 0.04, y_box), (b2[0] - 0.04, y_box), color=CHARCOAL, lw=1.4, ms=9.5)
    _arrow(ax_r, (b2[2] + 0.04, y_box), (b3[0] - 0.04, y_box), color=CHARCOAL, lw=1.4, ms=9.5)

    # Bottom takeaway strip via draw_auto_box
    _auto_card(
        ax_r,
        5.0,
        1.05,
        _t(
            norm,
            "核心差异：root-MUSIC 依赖 ULA 多项式求根；ESPRIT 仅需平移 $\\Delta$ 的\n两相同子阵，经特征分解直接求得相位旋转对角阵 $\\mathbf{\\Phi}$。",
            "Contrast: root-MUSIC needs a ULA for polynomial rooting;\nESPRIT uses two $\\Delta$-shifted subarrays to get $\\mathbf{\\Phi}$ directly.",
        ),
        min_w=9.55,
        min_h=1.35,
        max_w=9.85,
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=9.5,
        lw=1.0,
        pad_px=(7.0, 5.0),
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "免网格高分辨 DOA：root-MUSIC 单位圆求根与 ESPRIT 平移不变子阵",
            "Grid-Free High-Resolution DOA: root-MUSIC Rooting & ESPRIT Shift-Invariance",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig142: DPD reverberation TF test & AIC/MDL source counting
# ===========================================================================
def fig142_dpd_reverb_aic_mdl(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.8, 5.65))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[1.10, 1.0],
        height_ratios=[0.95, 1.18],
        wspace=0.30,
        hspace=0.56,
    )
    ax_dpd = fig.add_subplot(gs[:, 0])
    ax_eig = fig.add_subplot(gs[0, 1])
    ax_ic = fig.add_subplot(gs[1, 1])

    # ---- (a) DPD singular-value ratio sigma_1 / sigma_2 on TF grid ----
    rng = np.random.default_rng(142)
    n_frames = 24
    n_freqs = 14
    ratio_grid = 1.45 + 0.95 * rng.random((n_freqs, n_frames))

    onset_patches = [
        (slice(2, 8), slice(2, 5), 6.2),
        (slice(5, 11), slice(9, 12), 7.0),
        (slice(3, 10), slice(17, 20), 6.5),
    ]
    for f_sl, t_sl, peak_val in onset_patches:
        sub_shape = ratio_grid[f_sl, t_sl].shape
        decay = np.linspace(1.0, 0.55, sub_shape[1])[None, :]
        ratio_grid[f_sl, t_sl] = peak_val * decay + 1.2 * rng.random(sub_shape)
        t_tail_start = t_sl.stop
        t_tail_end = min(n_frames, t_tail_start + 4)
        tail_shape = ratio_grid[f_sl, t_tail_start:t_tail_end].shape
        ratio_grid[f_sl, t_tail_start:t_tail_end] = 1.6 + 1.1 * rng.random(tail_shape)

    gamma_dpd = 4.5
    cmap_dpd = LinearSegmentedColormap.from_list(
        "warm_dpd",
        ["#F4F1EA", "#D9E4EE", "#7BA4C7", "#1F5A92", "#16426B"],
    )

    im = ax_dpd.imshow(
        ratio_grid,
        origin="lower",
        aspect="auto",
        cmap=cmap_dpd,
        vmin=1.0,
        vmax=8.5,
        interpolation="nearest",
    )
    pass_mask = ratio_grid >= gamma_dpd
    for fi in range(n_freqs):
        for ti in range(n_frames):
            if pass_mask[fi, ti]:
                ax_dpd.add_patch(
                    Rectangle(
                        (ti - 0.48, fi - 0.48),
                        0.96,
                        0.96,
                        fill=False,
                        edgecolor=GREEN,
                        linewidth=1.35,
                        zorder=4,
                    )
                )

    ax_dpd.set_xticks([0, 6, 12, 18, 23])
    ax_dpd.set_xticklabels(["0.0", "0.2", "0.4", "0.6", "0.8"])
    ax_dpd.set_yticks([0, 4, 8, 12])
    ax_dpd.set_yticklabels(["0.5", "1.5", "2.5", "3.5"])
    ax_dpd.tick_params(labelsize=9.6)
    ax_dpd.set_xlabel(_t(norm, "时间 (s)", "Time (s)"), fontsize=10.2)
    ax_dpd.set_ylabel(_t(norm, "频率 (kHz)", "Frequency (kHz)"), fontsize=10.2)
    ax_dpd.set_title(
        _t(norm, "强混响时频格的直达声主导测试 (DPD)", "Direct-Path Dominance (DPD) TF Test"),
        fontsize=10.8,
        pad=8,
    )

    ax_dpd.annotate(
        _t(norm, "绿框：$\\sigma_1/\\sigma_2 \\geq 4.5$\n直达声起振（保留）", "Green: $\\sigma_1/\\sigma_2 \\geq 4.5$\nDirect onset (kept)"),
        xy=(10.0, 9.5),
        xytext=(0.8, 12.1),
        fontsize=9.5,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=1.05, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.25, shrinkB=4),
        zorder=6,
    )
    ax_dpd.annotate(
        _t(norm, "浅色格：混响尾音\n高秩多反射（剔除）", "Light: diffuse tail\nHigh rank (rejected)"),
        xy=(14.0, 5.5),
        xytext=(9.0, 1.3),
        fontsize=9.5,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_RED, ec=RED, lw=1.05, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.25, shrinkB=4),
        zorder=6,
    )

    cbar = fig.colorbar(im, ax=ax_dpd, fraction=0.048, pad=0.03)
    cbar.set_label(_t(norm, "局部奇异值比 $\\sigma_1/\\sigma_2$", "Local ratio $\\sigma_1/\\sigma_2$"), fontsize=9.8)
    cbar.ax.axhline(gamma_dpd, color=GREEN, lw=2.0)
    cbar.ax.tick_params(labelsize=9.5)
    plot_style.add_panel_label(ax_dpd, "a", x=-0.12, y=1.03)

    # ---- (b) Real eigenvalue spectrum + Wax-Kailath AIC/MDL ----
    M = 8
    K_true = 2
    L = 160
    snr_lin = 10.0 ** (10.0 / 10.0)
    thetas = np.deg2rad([-22.0, 30.0])
    A = np.exp(+1j * np.pi * np.arange(M)[:, None] * np.sin(thetas)[None, :])
    S = (rng.standard_normal((K_true, L)) + 1j * rng.standard_normal((K_true, L))) / np.sqrt(2.0)
    V = (rng.standard_normal((M, L)) + 1j * rng.standard_normal((M, L))) / np.sqrt(2.0 * snr_lin)
    X = A @ S + V
    R_hat = (X @ X.conj().T) / L
    eigvals = np.sort(np.real(np.linalg.eigvalsh(R_hat)))[::-1]

    # Top right: Eigenvalue spectrum (dB)
    _style_data_ax(ax_eig)
    idx_m = np.arange(1, M + 1)
    eig_db = 10.0 * np.log10(np.maximum(eigvals, 1e-12))
    bar_colors = [BLUE if m <= K_true else MUTED for m in idx_m]
    ax_eig.bar(idx_m, eig_db - eig_db.min() + 3.0, bottom=eig_db.min() - 3.0, width=0.58, color=bar_colors, edgecolor=INK, linewidth=0.7, zorder=3)
    ax_eig.axvline(K_true + 0.5, color=RED, lw=1.35, ls="--", zorder=4)
    ax_eig.text(
        K_true + 0.72,
        eig_db[0] - 1.5,
        _t(norm, "信号 / 噪声边界\n（真源数 $K=2$）", "Signal / noise gap\n(True $K=2$)"),
        fontsize=9.5,
        color=RED,
        ha="left",
        va="top",
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=AXES_BG, ec="none", alpha=0.90),
        zorder=6,
    )
    ax_eig.set_xticks(idx_m)
    ax_eig.set_xlim(0.4, M + 0.6)
    ax_eig.set_ylim(eig_db.min() - 3.0, eig_db.max() + 4.0)
    ax_eig.tick_params(labelsize=9.5)
    ax_eig.set_ylabel(_t(norm, "特征值 (dB)", "Eigenvalue (dB)"), fontsize=9.8)
    ax_eig.set_title(_t(norm, "样本协方差特征值谱", "Sample Covariance Eigenvalues"), fontsize=10.6, pad=6)
    plot_style.add_panel_label(ax_eig, "b", x=-0.16, y=1.08)

    # Bottom right: AIC(k)/2 and MDL(k) on log scale so valley inflection at K=2 is unmistakable
    _style_data_ax(ax_ic)
    ks = np.arange(0, M)
    aic_vals = np.zeros(M)
    mdl_vals = np.zeros(M)
    for k in ks:
        tail = eigvals[k:]
        p = M - k
        if p == 0:
            log_ratio = 0.0
        else:
            g_mean = np.exp(np.mean(np.log(np.maximum(tail, 1e-12))))
            a_mean = np.mean(tail)
            log_ratio = np.log(max(g_mean / max(a_mean, 1e-12), 1e-12))
        n_params = k * (2 * M - k)
        aic_vals[k] = -2.0 * L * p * log_ratio + 2.0 * n_params
        mdl_vals[k] = -1.0 * L * p * log_ratio + 0.5 * n_params * np.log(L)

    aic_half = 0.5 * aic_vals
    k_opt = int(np.argmin(mdl_vals))
    ax_ic.axvline(k_opt, color=GREEN, lw=1.2, ls=":", alpha=0.85, zorder=2)
    ax_ic.plot(ks, aic_half, color=AMBER, lw=2.0, ls="--", marker="s", ms=5.2, label=_t(norm, "AIC(k)/2", "AIC(k)/2"), zorder=4)
    ax_ic.plot(ks, mdl_vals, color=BLUE, lw=2.2, ls="-", marker="o", ms=5.4, label=_t(norm, "MDL(k)", "MDL(k)"), zorder=5)

    ax_ic.scatter([k_opt], [mdl_vals[k_opt]], s=120, color=GREEN, edgecolors=INK, marker="*", zorder=6)
    ax_ic.annotate(
        _t(norm, f"谷底 $\\hat{{K}}={k_opt}$", f"Valley $\\hat{{K}}={k_opt}$"),
        xy=(k_opt, mdl_vals[k_opt]),
        xytext=(k_opt + 1.55, mdl_vals[k_opt] * 4.4),
        fontsize=9.6,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_GREEN, ec=GREEN, lw=1.0, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.25, shrinkB=5),
        zorder=7,
    )

    ax_ic.set_yscale("log")
    ax_ic.set_xticks(ks)
    ax_ic.set_xlim(-0.3, M - 0.7)
    ax_ic.set_ylim(20.0, max(aic_half.max(), mdl_vals.max()) * 2.2)
    ax_ic.set_yticks([30, 100, 300, 1000])
    ax_ic.set_yticklabels(["30", "100", "300", "1000"])
    ax_ic.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax_ic.tick_params(labelsize=9.5)
    ax_ic.set_xlabel(_t(norm, "候选源数 $k$", "Candidate source count $k$"), fontsize=10.0)
    ax_ic.set_ylabel(_t(norm, "准则值 (对数)", "Criterion (log)"), fontsize=9.8)
    ax_ic.set_title(_t(norm, "AIC / MDL 源数拐点 (对数纵轴)", "AIC / MDL Inflection (Log Scale)"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_ic, ncol=2, fontsize=9.5, pad_title=1.06)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "强混响筛帧与源数估计：DPD 直达声测试与 AIC/MDL 准则",
            "Reverberation Screening & Enumeration: DPD Test and AIC/MDL Criteria",
        ),
        y=0.978,
    )
    fig.subplots_adjust(left=0.075, right=0.975, top=0.86, bottom=0.095)
    return fig


# ===========================================================================
# fig143: Off-grid sparse basis mismatch vs gridless & SELD ACCDOA
# ===========================================================================
def fig143_sparse_gridless_seld_accdoa(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.8, 5.35))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.10, 0.98], wspace=0.20)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Exact off-grid basis mismatch vs gridless continuous spike ----
    M = 8
    d_lam = 0.5
    theta_true = 14.3
    grid_deg = np.arange(-30.0, 35.0, 10.0)
    m_idx = np.arange(M)[:, None]
    a_true = np.exp(+1j * 2.0 * np.pi * d_lam * m_idx[:, 0] * np.sin(np.deg2rad(theta_true)))
    D = np.exp(+1j * 2.0 * np.pi * d_lam * m_idx * np.sin(np.deg2rad(grid_deg))[None, :])

    L_lip = float(np.linalg.norm(D, 2) ** 2)
    x_sparse = np.zeros(len(grid_deg), dtype=complex)
    lam = 0.35
    for _ in range(400):
        grad = D.conj().T @ (D @ x_sparse - a_true)
        z = x_sparse - grad / L_lip
        mag = np.abs(z)
        x_sparse = np.where(mag > lam / L_lip, z * (1.0 - (lam / L_lip) / np.maximum(mag, 1e-12)), 0.0)
    amp_grid = np.abs(x_sparse)
    amp_grid = amp_grid / np.max(amp_grid) * 0.62

    _style_data_ax(ax_l)
    for g in grid_deg:
        ax_l.axvline(g, color=GRID, lw=0.8, ls=":", zorder=1)

    markerline, stemlines, _ = ax_l.stem(
        grid_deg,
        amp_grid,
        linefmt="-",
        markerfmt="s",
        basefmt=" ",
        label=_t(norm, "粗网格稀疏（基失配劈裂）", "On-grid sparse (mismatch split)"),
    )
    plt.setp(stemlines, color=RED, linewidth=2.2, zorder=4)
    plt.setp(markerline, color=RED, markersize=6.5, zorder=5)

    ax_l.vlines(theta_true, 0.0, 1.0, colors=GREEN, linewidth=2.6, zorder=6, label=_t(norm, "无网格原子范数（单尖峰）", "Gridless atomic-norm spike"))
    ax_l.scatter([theta_true], [1.0], s=88, color=GREEN, edgecolors=INK, marker="^", zorder=7)
    ax_l.axvline(theta_true, color=GREEN, lw=1.0, ls="--", alpha=0.55, zorder=2)

    ax_l.annotate(
        _t(norm, "真源 $\\theta=14.3^\\circ$\n落于 $10^\\circ$～$20^\\circ$ 间", "True $\\theta=14.3^\\circ$\nbetween $10^\\circ$ & $20^\\circ$"),
        xy=(theta_true, 1.0),
        xytext=(-31.5, 0.96),
        fontsize=9.6,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_GREEN, ec=GREEN, lw=1.0, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, connectionstyle="arc3,rad=-0.08", shrinkB=5),
        zorder=8,
    )
    ax_l.annotate(
        _t(norm, "能量劈裂为双峰\n并向旁瓣泄漏", "Splits across two\nadjacent grid atoms"),
        xy=(10.0, amp_grid[grid_deg == 10.0][0]),
        xytext=(-31.5, 0.42),
        fontsize=9.6,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_RED, ec=RED, lw=1.0, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=0.12", shrinkB=5),
        zorder=8,
    )

    ax_l.set_xlim(-34.0, 34.0)
    ax_l.set_ylim(0.0, 1.24)
    ax_l.set_xticks(grid_deg)
    ax_l.tick_params(labelsize=9.6)
    ax_l.set_xlabel(_t(norm, "方位角 $\\theta$ (度)", "Azimuth $\\theta$ (deg)"), fontsize=10.2)
    ax_l.set_ylabel(_t(norm, "归一化幅度", "Normalized amplitude"), fontsize=10.2)
    ax_l.set_title(_t(norm, "离网格基失配 vs 无网格连续重构", "Off-Grid Basis Mismatch vs Gridless"), fontsize=10.8, pad=8)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.75, bottom=0.105)
    plot_style.place_top_legend(ax_l, ncol=1, fontsize=9.5, pad_title=1.06)
    plot_style.add_panel_label(ax_l, "a", x=-0.12, y=1.18)

    # ---- (b) Neural SELD ACCDOA vector representation ----
    _setup_canvas_ax(ax_r, (-1.52, 1.52), (-1.75, 1.40))
    ax_r.set_aspect("equal", adjustable="box")
    ax_r.set_title(
        _t(norm, "神经 SELD 的 ACCDOA 向量编码", "Neural SELD: ACCDOA Vector Encoding"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_r, "b", x=-0.02, y=1.04)

    cx, cy = 0.0, 0.08
    r_unit = 0.94
    r_tau = 0.46

    ax_r.plot([-1.22, 1.22], [cy, cy], color=BORDER, lw=0.9, zorder=1)
    ax_r.plot([cx, cx], [cy - 1.02, cy + 1.08], color=BORDER, lw=0.9, zorder=1)
    ax_r.text(1.26, cy, "$x$", ha="left", va="center", fontsize=9.8, color=MUTED)
    ax_r.text(cx + 0.08, cy + 1.06, "$y$", ha="left", va="center", fontsize=9.8, color=MUTED)

    ax_r.add_patch(Circle((cx, cy), r_unit, fc=TINT_BLUE, ec=CHARCOAL, lw=1.2, ls="--", alpha=0.32, zorder=1))
    ax_r.add_patch(Circle((cx, cy), r_tau, fc=TINT_RED, ec=RED, lw=1.25, ls=":", alpha=0.55, zorder=2))
    ax_r.text(
        -0.02,
        cy - r_tau - 0.14,
        _t(norm, "活性门限 $\\|\\vec{r}\\|=\\tau$", "Threshold $\\|\\vec{r}\\|=\\tau$"),
        ha="center",
        va="top",
        fontsize=9.5,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.95),
        zorder=6,
    )
    ax_r.text(
        -0.84,
        cy + 0.84,
        "$\\|\\vec{r}\\|=1$",
        ha="center",
        va="center",
        fontsize=9.5,
        color=MUTED,
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.92),
        zorder=6,
    )

    th1 = np.deg2rad(34.0)
    v1 = (cx + 0.92 * r_unit * np.cos(th1), cy + 0.92 * r_unit * np.sin(th1))
    _arrow(ax_r, (cx, cy), v1, color=BLUE, lw=2.3, ms=12.0, zorder=5)
    ax_r.text(
        v1[0] + 0.04,
        v1[1] + 0.14,
        _t(norm, "语音 $\\vec{r}_1$\n活性: 是", "Speech $\\vec{r}_1$\nActive"),
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_BLUE, ec=BLUE, lw=0.9, alpha=0.96),
        zorder=7,
    )

    th2 = np.deg2rad(-40.0)
    v2 = (cx + 0.85 * r_unit * np.cos(th2), cy + 0.85 * r_unit * np.sin(th2))
    _arrow(ax_r, (cx, cy), v2, color=GREEN, lw=2.3, ms=12.0, zorder=5)
    ax_r.text(
        v2[0] + 0.12,
        v2[1] - 0.06,
        _t(norm, "警报 $\\vec{r}_2$\n活性: 是", "Alarm $\\vec{r}_2$\nActive"),
        ha="left",
        va="top",
        fontsize=9.5,
        color=GREEN,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_GREEN, ec=GREEN, lw=0.9, alpha=0.96),
        zorder=7,
    )

    th3 = np.deg2rad(155.0)
    v3 = (cx + 0.26 * r_unit * np.cos(th3), cy + 0.26 * r_unit * np.sin(th3))
    _arrow(ax_r, (cx, cy), v3, color=RED, lw=2.0, ms=10.5, zorder=5)
    ax_r.annotate(
        _t(norm, "敲门 $\\vec{r}_3$\n未发声", "Knock $\\vec{r}_3$\nInactive"),
        xy=v3,
        xytext=(-1.46, 0.26),
        ha="left",
        va="center",
        fontsize=9.5,
        color=RED,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_RED, ec=RED, lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, shrinkB=4),
        zorder=7,
    )

    _auto_card(
        ax_r,
        0.0,
        -1.36,
        _t(
            norm,
            "统一回归目标 $\\vec{r}_c = a_c\\vec{u}_c$\n模长判活性，方向 $\\vec{r}_c/\\|\\vec{r}_c\\|$ 得 DOA",
            "Unified target $\\vec{r}_c = a_c\\vec{u}_c$\nNorm gives SED, direction gives DOA",
        ),
        min_w=2.82,
        min_h=0.58,
        max_w=2.98,
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=9.5,
        lw=1.0,
        pad_px=(7.0, 5.0),
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "现代定位范式：无网格稀疏重构与神经 SELD 的 ACCDOA 表示",
            "Modern Localization: Gridless Sparse Recovery & Neural SELD ACCDOA",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig144: Rayleigh vs MUSIC resolution threshold & narrow/wideband CRLB
# ===========================================================================
def fig144_resolution_threshold_crlb(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.8, 5.45))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.26)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Resolution threshold vs SNR (Rayleigh vs MUSIC, M=4 & M=8) ----
    _style_data_ax(ax_l)
    snr_db = np.linspace(-4.0, 24.0, 160)
    snr_lin = 10.0 ** (snr_db / 10.0)
    L_snap = 100.0

    ray_4 = np.rad2deg(np.arcsin(2.0 / 4.0))   # 30.0 deg
    ray_8 = np.rad2deg(np.arcsin(2.0 / 8.0))   # 14.48 deg

    def music_res_deg(M: int, snr_l: np.ndarray) -> np.ndarray:
        # Kaveh-Barabell (1986) asymptotic two-source resolution scaling relative to Rayleigh beamwidth 2/M,
        # showing the low-SNR breakdown cliff above Rayleigh and high-SNR super-resolution below Rayleigh.
        scale = L_snap / 25.0
        ratio = (2.2 / (snr_l * np.sqrt(scale)) + 9.0 / (M * (snr_l ** 2) * scale)) ** 0.25
        delta_sin = np.clip((2.0 / M) * ratio, 0.0, 0.94)
        return np.rad2deg(np.arcsin(delta_sin))

    res_m4 = music_res_deg(4, snr_lin)
    res_m8 = music_res_deg(8, snr_lin)

    ax_l.axhline(ray_4, color=RED, lw=1.4, ls="--", label=_t(norm, f"瑞利限 $M=4$ ({ray_4:.0f}°)", f"Rayleigh $M=4$ ({ray_4:.0f}°)"))
    ax_l.axhline(ray_8, color=BLUE, lw=1.4, ls="--", label=_t(norm, f"瑞利限 $M=8$ ({ray_8:.1f}°)", f"Rayleigh $M=8$ ({ray_8:.1f}°)"))
    ax_l.plot(snr_db, res_m4, color=RED, lw=2.3, ls="-", label=_t(norm, "MUSIC ($M=4,L=100$)", "MUSIC ($M=4,L=100$)"))
    ax_l.plot(snr_db, res_m8, color=BLUE, lw=2.3, ls="-", label=_t(norm, "MUSIC ($M=8,L=100$)", "MUSIC ($M=8,L=100$)"))

    super_mask = res_m8 < ray_8
    ax_l.fill_between(snr_db[super_mask], res_m8[super_mask], ray_8, color=TINT_BLUE, alpha=0.55, zorder=1)
    ax_l.text(
        17.5,
        8.6,
        _t(norm, "高 SNR\n超分辨区", "High-SNR\nsuper-res"),
        fontsize=9.6,
        color=BLUE,
        ha="center",
        va="center",
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=TINT_BLUE, ec="none", alpha=0.88),
        zorder=5,
    )
    ax_l.annotate(
        _t(norm, "低 SNR 门限悬崖\n（突破瑞利限）", "Low-SNR cliff\n(exceeds Rayleigh)"),
        xy=(-2.0, float(music_res_deg(4, np.array([10 ** (-0.2)]))[0])),
        xytext=(5.5, 52.0),
        fontsize=9.5,
        color=RED,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_RED, ec=RED, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, shrinkB=4),
        zorder=6,
    )

    ax_l.set_yscale("log")
    ax_l.set_xlim(-4.0, 24.0)
    ax_l.set_ylim(1.5, 82.0)
    ax_l.set_yticks([2, 5, 10, 20, 30, 50])
    ax_l.set_yticklabels(["2", "5", "10", "20", "30", "50"])
    ax_l.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax_l.tick_params(labelsize=9.6)
    ax_l.set_xlabel("SNR (dB)", fontsize=10.2)
    ax_l.set_ylabel(_t(norm, "最小可分辨角间距 $\\Delta\\theta_{\\min}$ (度)", "Min resolvable $\\Delta\\theta_{\\min}$ (deg)"), fontsize=10.0)
    ax_l.set_title(_t(norm, "双源分辨门限：瑞利限 vs MUSIC", "Resolution: Rayleigh vs MUSIC"), fontsize=10.8, pad=8)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.73, bottom=0.11)
    plot_style.place_top_legend(ax_l, ncol=2, fontsize=9.5, columnspacing=0.8, handlelength=1.6, pad_title=1.08)
    plot_style.add_panel_label(ax_l, "a", x=-0.14, y=1.18)

    # ---- (b) Narrowband ULA vs Wideband CRLB vs azimuth theta ----
    _style_data_ax(ax_r)
    theta_deg = np.linspace(0.0, 82.0, 200)
    theta_rad = np.deg2rad(theta_deg)
    c_spd = 343.0
    d_m = 0.04
    M_crlb = 8
    L_crlb = 50.0

    def nb_crlb_deg(freq_hz: float, snr_db_val: float) -> np.ndarray:
        snr_l = 10.0 ** (snr_db_val / 10.0)
        kd = 2.0 * np.pi * freq_hz * d_m / c_spd
        fisher = L_crlb * snr_l * M_crlb * (M_crlb ** 2 - 1) / 6.0 * (kd * np.cos(theta_rad)) ** 2
        return np.rad2deg(1.0 / np.sqrt(fisher))

    def wb_crlb_deg(freqs_hz: np.ndarray, snr_db_val: float) -> np.ndarray:
        snr_l = 10.0 ** (snr_db_val / 10.0)
        fisher_sum = np.zeros_like(theta_rad)
        for f in freqs_hz:
            kd = 2.0 * np.pi * f * d_m / c_spd
            fisher_sum += L_crlb * snr_l * M_crlb * (M_crlb ** 2 - 1) / 6.0 * (kd * np.cos(theta_rad)) ** 2
        return np.rad2deg(1.0 / np.sqrt(fisher_sum))

    wb_freqs = np.linspace(1000.0, 4000.0, 8)
    sig_nb_0 = nb_crlb_deg(1500.0, 0.0)
    sig_nb_10 = nb_crlb_deg(1500.0, 10.0)
    sig_wb_10 = wb_crlb_deg(wb_freqs, 10.0)

    ax_r.axvspan(65.0, 82.0, facecolor=TINT_AMBER, edgecolor="none", linewidth=0.0, alpha=0.32, zorder=0)
    ax_r.plot(theta_deg, sig_nb_0, color=RED, lw=2.1, ls="--", label=_t(norm, "窄带 1.5 kHz, 0 dB", "NB 1.5 kHz, 0 dB"))
    ax_r.plot(theta_deg, sig_nb_10, color=BLUE, lw=2.2, ls="-", label=_t(norm, "窄带 1.5 kHz, 10 dB", "NB 1.5 kHz, 10 dB"))
    ax_r.plot(theta_deg, sig_wb_10, color=GREEN, lw=2.4, ls="-.", label=_t(norm, "宽带 1～4 kHz (8频), 10 dB", "WB 1–4 kHz (8 bins), 10 dB"))

    ax_r.text(
        73.5,
        0.022,
        _t(norm, "端射区\n恶化", "Endfire\nloss"),
        ha="center",
        va="bottom",
        fontsize=9.5,
        color=AMBER,
        fontweight="semibold",
    )
    # Place green callout box cleanly below all curves in lower-left empty space
    ax_r.annotate(
        _t(norm, "$\\sigma \\propto (\\cos\\theta)^{-1}$\n宽带累加 Fisher 信息", "$\\sigma \\propto (\\cos\\theta)^{-1}$\nWB sums Fisher info"),
        xy=(42.0, float(sig_wb_10[np.argmin(np.abs(theta_deg - 42.0))])),
        xytext=(3.5, 0.028),
        fontsize=9.5,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=5),
        zorder=6,
    )

    ax_r.set_yscale("log")
    ax_r.set_xlim(0.0, 82.0)
    ax_r.set_ylim(0.015, 12.0)
    ax_r.set_yticks([0.02, 0.05, 0.1, 0.5, 1.0, 5.0, 10.0])
    ax_r.set_yticklabels(["0.02", "0.05", "0.1", "0.5", "1", "5", "10"])
    ax_r.yaxis.set_minor_formatter(mticker.NullFormatter())
    ax_r.tick_params(labelsize=9.6)
    ax_r.set_xlabel(_t(norm, "方位角 $\\theta$ (度，0° 为正横)", "Azimuth $\\theta$ (deg, 0° = broadside)"), fontsize=10.0)
    ax_r.set_ylabel(_t(norm, "CRLB 标准差 $\\sigma_{\\mathrm{CRLB}}$ (度)", "CRLB std $\\sigma_{\\mathrm{CRLB}}$ (deg)"), fontsize=10.0)
    ax_r.set_title(_t(norm, "窄/宽带 CRLB ($M=8, d=4\\,\\mathrm{cm}$)", "NB vs WB CRLB ($M=8, d=4\\,\\mathrm{cm}$)"), fontsize=10.8, pad=8)
    plot_style.place_top_legend(ax_r, ncol=2, fontsize=9.5, columnspacing=0.8, handlelength=1.6, pad_title=1.08)
    plot_style.add_panel_label(ax_r, "b", x=-0.15, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "阵列定位物理极限：双源分辨门限与窄/宽带 CRLB 下界",
            "Localization Physical Limits: Resolution Threshold & Narrow/Wideband CRLB",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig145: DMA polar patterns & low-frequency WNG collapse cost
# ===========================================================================
def fig145_dma_patterns_eq_cost(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.94, 1.16], wspace=0.28)
    ax_p = fig.add_subplot(gs[0, 0], projection="polar")
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) First-order DMA family + 2nd-order cardioid polar patterns ----
    theta = np.linspace(0.0, 2.0 * np.pi, 720)
    b_dipole = np.abs(np.cos(theta))
    b_card = np.abs(0.5 + 0.5 * np.cos(theta))
    b_super = np.abs(0.366 + 0.634 * np.cos(theta))
    b_hyper = np.abs(0.25 + 0.75 * np.cos(theta))
    b_card2 = np.abs((0.5 + 0.5 * np.cos(theta)) ** 2)

    ax_p.set_facecolor(AXES_BG)
    ax_p.set_theta_zero_location("E")
    ax_p.set_theta_direction(1)
    ax_p.plot(theta, b_dipole, color=CHARCOAL, lw=1.6, ls="--", label=_t(norm, "一阶偶极 ($\\alpha_1=0$)", "1st dipole ($\\alpha_1=0$)"))
    ax_p.plot(theta, b_card, color=BLUE, lw=2.1, ls="-", label=_t(norm, "一阶心形 ($\\alpha_1=0.5$)", "1st cardioid ($\\alpha_1=0.5$)"))
    ax_p.plot(theta, b_super, color=AMBER, lw=1.8, ls="-.", label=_t(norm, "一阶超级心形", "1st supercardioid"))
    ax_p.plot(theta, b_hyper, color=RED, lw=1.7, ls=":", label=_t(norm, "一阶超心形", "1st hypercardioid"))
    ax_p.plot(theta, b_card2, color=GREEN, lw=2.3, ls="-", label=_t(norm, "二阶心形", "2nd cardioid"))

    ax_p.set_ylim(0.0, 1.08)
    ax_p.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax_p.set_yticklabels(["0.25", "0.5", "0.75", "1.0"], fontsize=9.6, color=MUTED)
    ax_p.set_rlabel_position(116)
    ax_p.yaxis.set_zorder(10)
    for rlbl in ax_p.get_yticklabels():
        rlbl.set_bbox(dict(boxstyle="round,pad=0.10", fc=AXES_BG, ec="none", alpha=0.92))
        rlbl.set_zorder(11)
    ax_p.set_thetagrids(
        [0, 45, 90, 135, 180, 225, 270, 315],
        ["0°", "45°", "90°", "135°", "180°", "-135°", "-90°", "-45°"],
        fontsize=9.6,
    )
    ax_p.grid(True, color=GRID, linestyle="--", linewidth=0.7)
    ax_p.set_title(_t(norm, "一阶与二阶差分麦方向图", "1st- & 2nd-Order DMA Polar Patterns"), fontsize=10.8, pad=14)
    ax_p.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.14),
        ncol=2,
        fontsize=9.6,
        framealpha=0.95,
        columnspacing=0.8,
        handlelength=1.6,
    )
    plot_style.add_panel_label(ax_p, "a", x=-0.16, y=1.08)

    # ---- (b) Low-freq -6 dB/oct rolloff & equalized WNG collapse (d = 1.5 cm) ----
    _style_data_ax(ax_r)
    f = np.geomspace(100.0, 8000.0, 400)
    d_m = 0.015
    c_spd = 343.0
    sin_term = np.abs(np.sin(2.0 * np.pi * f * d_m / c_spd))
    raw_1st_db = 20.0 * np.log10(np.maximum(2.0 * sin_term, 1e-6)) - 6.02
    wng_1st_db = 10.0 * np.log10(np.maximum(2.0 * (sin_term ** 2), 1e-8))
    wng_2nd_db = 10.0 * np.log10(np.maximum((16.0 / 6.0) * (sin_term ** 4), 1e-10))
    wng_ds_db = np.full_like(f, 10.0 * np.log10(2.0))

    ax_r.axhspan(-58.0, -10.0, facecolor=TINT_RED, edgecolor="none", linewidth=0.0, alpha=0.32, zorder=0)
    ax_r.axhline(-10.0, color=RED, lw=0.95, ls=":", zorder=1)
    ax_r.plot(f, wng_ds_db, color=GREEN, lw=1.9, ls=":", label=_t(norm, "2 麦 DS WNG (+3 dB)", "2-mic DS WNG (+3 dB)"))
    ax_r.plot(f, raw_1st_db, color=AMBER, lw=1.8, ls="-.", label=_t(norm, "一阶均衡前 (-6 dB/oct)", "1st raw (-6 dB/oct)"))
    ax_r.plot(f, wng_1st_db, color=BLUE, lw=2.3, ls="-", label=_t(norm, "一阶 EQ WNG (-6 dB/oct)", "1st EQ WNG (-6 dB/oct)"))
    ax_r.plot(f, wng_2nd_db, color=RED, lw=2.2, ls="--", label=_t(norm, "二阶 EQ WNG (-12 dB/oct)", "2nd EQ WNG (-12 dB/oct)"))

    ax_r.annotate(
        _t(norm, "200 Hz: 一阶 -22.8 dB\n二阶跌至 -47.4 dB", "200 Hz: 1st -22.8 dB\n2nd drops to -47.4 dB"),
        xy=(200.0, -22.8),
        xytext=(550.0, -48.0),
        fontsize=9.6,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=PAPER_BG, ec=RED, lw=1.0, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=-0.16", shrinkB=5),
        zorder=7,
    )
    ax_r.text(
        7400.0,
        -13.0,
        _t(norm, "自噪危险区 (WNG < -10 dB)", "Self-noise zone (WNG < -10 dB)"),
        ha="right",
        va="top",
        fontsize=9.6,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=TINT_RED, ec="none", alpha=0.90),
        zorder=6,
    )

    ax_r.set_xscale("log")
    ax_r.set_xlim(100.0, 8000.0)
    ax_r.set_ylim(-58.0, 12.0)
    ax_r.set_xticks([100, 200, 500, 1000, 2000, 4000, 8000])
    ax_r.set_xticklabels(["100", "200", "500", "1k", "2k", "4k", "8k"])
    ax_r.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax_r.tick_params(labelsize=9.6)
    ax_r.set_xlabel(_t(norm, "频率 $f$ (Hz)", "Frequency $f$ (Hz)"), fontsize=10.2)
    ax_r.set_ylabel(_t(norm, "幅频响应 / WNG (dB)", "Response / WNG (dB)"), fontsize=10.0)
    ax_r.set_title(_t(norm, "小间距 ($d=1.5\\,\\mathrm{cm}$) 低频滚降与 WNG 代价", "Compact ($d=1.5\\,\\mathrm{cm}$) Rolloff & WNG Cost"), fontsize=10.8, pad=8)
    fig.subplots_adjust(left=0.055, right=0.98, top=0.73, bottom=0.22)
    plot_style.place_top_legend(ax_r, ncol=2, fontsize=9.6, columnspacing=0.8, handlelength=1.6, pad_title=1.08)
    plot_style.add_panel_label(ax_r, "b", x=-0.14, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "差分麦克风阵列 (DMA)：方向图族与低频均衡白噪增益代价",
            "Differential Microphone Arrays (DMA): Polar Family & Low-Freq WNG Cost",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig146: SDW-MWF decomposition & Pareto trade-off curve
# ===========================================================================
def fig146_sdw_mwf_decomposition(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.65))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.14, 0.96], wspace=0.24)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) SDW-MWF exact decomposition schematic ----
    fig.subplots_adjust(left=0.035, right=0.98, top=0.75, bottom=0.11)
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.set_title(
        _t(norm, "SDW-MWF 数学等价拆解结构", "SDW-MWF Exact Equivalent Decomposition"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.02, y=1.04)

    # Top equation banner (single spaces only -> Gate E clean)
    _auto_card(
        ax_l,
        5.0,
        8.60,
        _t(
            norm,
            "$\\vec{w}_{\\mathrm{SDW}}(\\mu) = \\vec{w}_{\\mathrm{MVDR}} \\cdot G_\\mu = \\frac{\\mathbf{R}_{nn}^{-1}\\vec{a}}{\\vec{a}^H\\mathbf{R}_{nn}^{-1}\\vec{a}} \\cdot \\frac{\\xi_{\\mathrm{out}}}{\\mu + \\xi_{\\mathrm{out}}}$\n空域无失真波束形成 × 单通道标量维纳后置",
            "$\\vec{w}_{\\mathrm{SDW}}(\\mu) = \\vec{w}_{\\mathrm{MVDR}} \\cdot G_\\mu = \\frac{\\mathbf{R}_{nn}^{-1}\\vec{a}}{\\vec{a}^H\\mathbf{R}_{nn}^{-1}\\vec{a}} \\cdot \\frac{\\xi_{\\mathrm{out}}}{\\mu + \\xi_{\\mathrm{out}}}$\nDistortionless MVDR × Scalar Wiener Postfilter",
        ),
        min_w=9.55,
        min_h=1.95,
        max_w=9.85,
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=9.6,
        linespacing=1.18,
        lw=1.05,
        pad_px=(7.0, 5.5),
    )

    # Signal flow row via draw_auto_box + exact edge connections
    y_flow = 5.35
    p_in, _ = _auto_card(
        ax_l,
        1.05,
        y_flow,
        _t(norm, "多麦输入\n$\\vec{x}[k,\\ell]$", "Multi-mic\n$\\vec{x}[k,\\ell]$"),
        min_w=1.85,
        min_h=1.75,
        max_w=2.05,
        fc="#FFFFFF",
        ec=CHARCOAL,
        fontsize=9.6,
        pad_px=(5.5, 5.0),
    )
    p_s1, _ = _auto_card(
        ax_l,
        4.10,
        y_flow,
        _t(
            norm,
            "级 1：MVDR\n$\\vec{w}_{\\mathrm{MVDR}}^H\\vec{x}$\n$\\vec{w}^H\\vec{a}=1$",
            "Stage 1: MVDR\n$\\vec{w}_{\\mathrm{MVDR}}^H\\vec{x}$\n$\\vec{w}^H\\vec{a}=1$",
        ),
        min_w=2.75,
        min_h=2.05,
        max_w=3.05,
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=9.6,
        pad_px=(6.0, 5.0),
    )
    p_s2, _ = _auto_card(
        ax_l,
        7.55,
        y_flow,
        _t(
            norm,
            "级 2：维纳后置\n$G_\\mu=\\frac{\\xi_{\\mathrm{out}}}{\\mu+\\xi_{\\mathrm{out}}}$\n调节残噪/失真",
            "Stage 2: Wiener\n$G_\\mu=\\frac{\\xi_{\\mathrm{out}}}{\\mu+\\xi_{\\mathrm{out}}}$\nNoise vs dist.",
        ),
        min_w=2.75,
        min_h=2.05,
        max_w=3.05,
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=9.6,
        pad_px=(6.0, 5.0),
    )
    bi = _patch_bounds(p_in)
    b1 = _patch_bounds(p_s1)
    b2 = _patch_bounds(p_s2)
    _arrow(ax_l, (bi[2] + 0.04, y_flow), (b1[0] - 0.04, y_flow), color=CHARCOAL, lw=1.45, ms=9.5)
    _arrow(ax_l, (b1[2] + 0.04, y_flow), (b2[0] - 0.04, y_flow), color=BLUE, lw=1.45, ms=9.5)
    _arrow(ax_l, (b2[2] + 0.04, y_flow), (9.88, y_flow), color=GREEN, lw=1.55, ms=9.5)
    ax_l.text(9.58, y_flow + 0.55, "$\\hat{S}$", ha="center", va="bottom", fontsize=10.2, fontweight="semibold", color=GREEN)

    # Bottom 3 regime cards via draw_auto_box
    y_bot = 1.75
    _auto_card(
        ax_l,
        1.65,
        y_bot,
        _t(
            norm,
            "$\\mu \\to 0$\n纯 MVDR\n语音零失真\n仅空域降噪",
            "$\\mu \\to 0$\nPure MVDR\nZero distortion\nSpatial only",
        ),
        min_w=2.95,
        min_h=2.35,
        max_w=3.15,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.6,
        pad_px=(5.5, 5.0),
    )
    _auto_card(
        ax_l,
        5.00,
        y_bot,
        _t(
            norm,
            "$\\mu = 1$\n标准 MWF\nMMSE 均衡\n常用默认起点",
            "$\\mu = 1$\nStandard MWF\nMMSE balance\nDefault choice",
        ),
        min_w=2.95,
        min_h=2.35,
        max_w=3.15,
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=9.6,
        pad_px=(5.5, 5.0),
    )
    _auto_card(
        ax_l,
        8.35,
        y_bot,
        _t(
            norm,
            "$\\mu \\gg 1$\n强激进压噪\n残噪更低\n语音失真上升",
            "$\\mu \\gg 1$\nAggressive NR\nDeeper denoise\nMore distortion",
        ),
        min_w=2.95,
        min_h=2.35,
        max_w=3.15,
        fc=TINT_RED,
        ec=RED,
        fontsize=9.6,
        pad_px=(5.5, 5.0),
    )

    # ---- (b) Pareto trade-off curve for mu in {0.1, 1, 10} ----
    _style_data_ax(ax_r)
    mus = np.geomspace(0.02, 25.0, 260)

    def pareto_xy(xi_db: float, mvdr_gain_db: float, mu_arr: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        xi = 10.0 ** (xi_db / 10.0)
        w_post = xi / (xi + mu_arr)
        v_sd_pct = 100.0 * ((1.0 - w_post) ** 2)
        nr_tot_db = mvdr_gain_db - 20.0 * np.log10(np.maximum(w_post, 1e-8))
        return v_sd_pct, nr_tot_db

    sd_4, nr_4 = pareto_xy(3.0, 6.0, mus)
    sd_8, nr_8 = pareto_xy(8.0, 11.0, mus)

    ax_r.plot(sd_4, nr_4, color=BLUE, lw=2.3, ls="-", label=_t(norm, "4 麦 (MVDR +6 dB, $\\xi=3\\,\\mathrm{dB}$)", "4-mic (MVDR +6 dB, $\\xi=3\\,\\mathrm{dB}$)"))
    ax_r.plot(sd_8, nr_8, color=GREEN, lw=2.3, ls="--", label=_t(norm, "8 麦 (MVDR +11 dB, $\\xi=8\\,\\mathrm{dB}$)", "8-mic (MVDR +11 dB, $\\xi=8\\,\\mathrm{dB}$)"))

    ax_r.scatter([0.0], [6.0], s=68, color=CHARCOAL, marker="D", zorder=6)
    ax_r.annotate(
        _t(norm, "$\\mu=0$ (MVDR)", "$\\mu=0$ (MVDR)"),
        xy=(0.0, 6.0),
        xytext=(24.0, 4.2),
        fontsize=9.6,
        color=CHARCOAL,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=AXES_BG, ec="none", alpha=0.92),
        arrowprops=dict(arrowstyle="-|>", color=CHARCOAL, lw=1.1, shrinkB=4),
        zorder=7,
    )

    key_mus = [0.1, 1.0, 10.0]
    offsets_mu = [(-1.8, 12.5), (26.0, 2.5), (-34.0, 4.5)]
    colors_mu = [GREEN, AMBER, RED]
    for m_val, (dx, dy), col in zip(key_mus, offsets_mu, colors_mu):
        px, py = pareto_xy(3.0, 6.0, np.array([m_val]))
        ax_r.scatter(px, py, s=78, color=col, edgecolors=INK, linewidths=0.8, zorder=7)
        ax_r.annotate(
            f"$\\mu={m_val:g}$",
            xy=(px[0], py[0]),
            xytext=(px[0] + dx, py[0] + dy),
            fontsize=9.6,
            fontweight="semibold",
            color=col,
            bbox=dict(boxstyle="round,pad=0.22", fc=plot_style.COLOR_TO_TINT.get(col, TINT_NEUTRAL), ec=col, lw=0.95, alpha=0.96),
            arrowprops=dict(arrowstyle="-|>", color=col, lw=1.15, shrinkB=4),
            zorder=8,
        )
    for m_val, col in zip([1.0, 10.0], [AMBER, RED]):
        px, py = pareto_xy(8.0, 11.0, np.array([m_val]))
        ax_r.scatter(px, py, s=50, facecolors="#FFFFFF", edgecolors=col, linewidths=1.5, zorder=6)

    ax_r.set_xlim(-3.0, 90.0)
    ax_r.set_ylim(2.0, 34.0)
    ax_r.tick_params(labelsize=9.6)
    ax_r.set_xlabel(_t(norm, "语音失真指数 $v_{\\mathrm{sd}} = |1-G_\\mu|^2$ (%)", "Speech distortion $v_{\\mathrm{sd}} = |1-G_\\mu|^2$ (%)"), fontsize=9.8)
    ax_r.set_ylabel(_t(norm, "总噪声抑制量 (dB)", "Total noise reduction (dB)"), fontsize=10.0)
    ax_r.set_title(_t(norm, "参数 $\\mu$ 的失真—降噪帕累托权衡", "Distortion vs NR Pareto Curve"), fontsize=10.8, pad=8)
    plot_style.place_top_legend(ax_r, ncol=1, fontsize=9.6, pad_title=1.06)
    plot_style.add_panel_label(ax_r, "b", x=-0.16, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "语音失真加权多通道维纳滤波 (SDW-MWF)：结构拆解与权衡曲线",
            "Speech-Distortion-Weighted MWF (SDW-MWF): Decomposition & Pareto Trade-Off",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig147: Amplifier clipping harmonics & Smart PA reference tap position
# ===========================================================================
def fig147_amp_clipping_smartpa_tap(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 6.45))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[0.96, 1.14],
        height_ratios=[1.0, 1.06],
        wspace=0.25,
        hspace=0.64,
    )
    ax_nl = fig.add_subplot(gs[0, 0])
    ax_sp = fig.add_subplot(gs[1, 0])
    ax_sch = fig.add_subplot(gs[0, 1])
    ax_erle = fig.add_subplot(gs[1, 1])

    # ---- (a1) Static clipping curves ----
    _style_data_ax(ax_nl)
    x = np.linspace(-1.5, 1.5, 300)
    y_lin = x
    y_soft = 0.85 * np.tanh(x / 0.85)
    y_hard = np.clip(x, -0.80, 0.80)

    ax_nl.plot(x, y_lin, color=CHARCOAL, lw=1.4, ls=":", label=_t(norm, "线性", "Linear"))
    ax_nl.plot(x, y_soft, color=AMBER, lw=2.0, ls="--", label=_t(norm, "软削波", "Soft clip"))
    ax_nl.plot(x, y_hard, color=RED, lw=2.2, ls="-", label=_t(norm, "硬削波 (±0.8)", "Hard (±0.8)"))
    ax_nl.axhline(0.80, color=RED, lw=0.8, ls=":", alpha=0.6)
    ax_nl.axhline(-0.80, color=RED, lw=0.8, ls=":", alpha=0.6)
    ax_nl.set_xlim(-1.5, 1.5)
    ax_nl.set_ylim(-1.35, 1.35)
    ax_nl.tick_params(labelsize=9.6)
    ax_nl.set_xlabel(_t(norm, "功放输入 $x$", "PA input $x$"), fontsize=10.0)
    ax_nl.set_ylabel(_t(norm, "输出 $y$", "Output $y$"), fontsize=10.0)
    ax_nl.set_title(_t(norm, "功放静态非线性削波曲线", "Amplifier Static Clipping"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_nl, ncol=3, fontsize=9.6, columnspacing=0.65, handlelength=1.35, pad_title=1.06)
    plot_style.add_panel_label(ax_nl, "a", x=-0.16, y=1.34)

    # ---- (a2) Harmonic distortion spectrum of 1 kHz tone ----
    _style_data_ax(ax_sp)
    fs = 16000.0
    N = 4096
    t = np.arange(N) / fs
    f0 = 1000.0
    sig = 1.25 * np.sin(2.0 * np.pi * f0 * t)
    sig_hard = np.clip(sig, -0.80, 0.80)
    win = np.hanning(N)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs) / 1000.0
    spec_lin = 20.0 * np.log10(np.maximum(np.abs(np.fft.rfft(sig * win)), 1e-9))
    spec_hard = 20.0 * np.log10(np.maximum(np.abs(np.fft.rfft(sig_hard * win)), 1e-9))
    peak_ref = spec_lin.max()
    spec_lin -= peak_ref
    spec_hard -= peak_ref

    ax_sp.plot(freqs, spec_lin, color=CHARCOAL, lw=1.4, ls="--", label=_t(norm, "线性 (仅 $f_0$)", "Linear ($f_0$ only)"), zorder=3)
    ax_sp.plot(freqs, spec_hard, color=RED, lw=1.9, ls="-", label=_t(norm, "硬削波 (奇次谐波)", "Clipped (odd harm.)"), zorder=4)
    for fk, lbl in [(3.0, "$3f_0$"), (5.0, "$5f_0$"), (7.0, "$7f_0$")]:
        idx_f = int(np.argmin(np.abs(freqs - fk)))
        ax_sp.scatter([fk], [spec_hard[idx_f]], s=38, color=RED, zorder=5)
        ax_sp.text(
            fk,
            spec_hard[idx_f] + 3.0,
            lbl,
            ha="center",
            va="bottom",
            fontsize=9.6,
            color=RED,
            fontweight="semibold",
            bbox=dict(boxstyle="round,pad=0.10", fc=AXES_BG, ec="none", alpha=0.88),
            zorder=6,
        )

    # Place red warning box cleanly in upper whitespace above all harmonic peaks (zero red-line crossing)
    ax_sp.text(
        4.65,
        13.5,
        _t(norm, "线性 AEC 无法由基频生成谐波", "Linear AEC cannot synthesize harmonics"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=RED,
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_RED, ec=RED, lw=0.95, alpha=0.98),
        zorder=8,
    )
    ax_sp.set_xlim(0.2, 7.8)
    ax_sp.set_ylim(-60.0, 24.0)
    ax_sp.set_yticks([-60, -40, -20, 0, 20])
    ax_sp.tick_params(labelsize=9.6)
    ax_sp.set_xlabel(_t(norm, "频率 (kHz)", "Frequency (kHz)"), fontsize=10.0)
    ax_sp.set_ylabel(_t(norm, "幅度 (dB)", "Mag. (dB)"), fontsize=10.0)
    ax_sp.set_title(_t(norm, "削波高次谐波（线性拟合壁垒）", "Clipping Harmonics (Linear Wall)"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_sp, ncol=2, fontsize=9.6, columnspacing=0.8, handlelength=1.4, pad_title=1.06)

    # ---- (b1) Smart PA reference tap diagram via draw_auto_box ----
    fig.subplots_adjust(left=0.08, right=0.98, top=0.825, bottom=0.085)
    _setup_canvas_ax(ax_sch, (0.0, 10.0), (0.0, 6.2))
    ax_sch.set_title(
        _t(norm, "Smart PA 参考信号取点位置对比", "Smart PA Reference Tap Comparison"),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_sch, "b", x=-0.03, y=1.08)

    y_mid = 4.35
    p_dsp, _ = _auto_card(
        ax_sch,
        0.98,
        y_mid,
        _t(norm, "远端 DSP\n$x[n]$", "Far DSP\n$x[n]$"),
        min_w=1.55,
        min_h=1.45,
        max_w=1.80,
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=9.6,
        pad_px=(5.0, 4.5),
    )
    p_pa, _ = _auto_card(
        ax_sch,
        4.22,
        y_mid,
        _t(norm, "Smart PA + 功放\n限幅 / 削波 / 热控", "Smart PA + Amp\nClip / Limit / Heat"),
        min_w=2.75,
        min_h=1.60,
        max_w=3.20,
        fc=TINT_RED,
        ec=RED,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )
    p_spk, _ = _auto_card(
        ax_sch,
        7.35,
        y_mid,
        _t(norm, "扬声器\n声学路径", "Speaker\n& Room"),
        min_w=1.55,
        min_h=1.45,
        max_w=1.85,
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=9.6,
        pad_px=(5.0, 4.5),
    )
    p_mic, _ = _auto_card(
        ax_sch,
        9.28,
        y_mid,
        _t(norm, "麦克风\n$d[n]$", "Mic\n$d[n]$"),
        min_w=1.18,
        min_h=1.45,
        max_w=1.35,
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        fontsize=9.6,
        pad_px=(4.5, 4.5),
    )

    bd = _patch_bounds(p_dsp)
    bp = _patch_bounds(p_pa)
    bs = _patch_bounds(p_spk)
    bm = _patch_bounds(p_mic)

    _arrow(ax_sch, (bd[2] + 0.03, y_mid), (bp[0] - 0.03, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_sch, (bp[2] + 0.03, y_mid), (bs[0] - 0.03, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_sch, (bs[2] + 0.03, y_mid), (bm[0] - 0.03, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)

    tap_a_x = 0.5 * (bd[2] + bp[0])
    tap_b_x = 0.5 * (bp[2] + bs[0])

    # Tap A (Pre-PA) — Unicode → / MathTeX \to only
    p_ta, _ = _auto_card(
        ax_sch,
        2.42,
        1.15,
        _t(norm, "取点 A：功放前纯数字参考\n漏削波非线性 → ERLE 暴跌", "Tap A: Pre-PA digital ref\nMisses clip $\\to$ ERLE drops"),
        min_w=4.45,
        min_h=1.55,
        max_w=4.85,
        fc=TINT_RED,
        ec=RED,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )
    bta = _patch_bounds(p_ta)
    ax_sch.scatter([tap_a_x], [y_mid], s=44, color=RED, zorder=6)
    _arrow(ax_sch, (tap_a_x, y_mid), (tap_a_x, bta[3] + 0.05), color=RED, lw=1.45, ls="--", ms=9.0)

    # Tap B (Post-PA IV-sense) — Unicode → only
    p_tb, _ = _auto_card(
        ax_sch,
        7.52,
        1.15,
        _t(norm, "取点 B：功放后 IV-sense\n含削波非线性 → 高 ERLE", "Tap B: Post-PA IV-sense\nCaptures clip $\\to$ high ERLE"),
        min_w=4.45,
        min_h=1.55,
        max_w=4.85,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )
    btb = _patch_bounds(p_tb)
    ax_sch.scatter([tap_b_x], [y_mid], s=44, color=GREEN, zorder=6)
    _arrow(ax_sch, (tap_b_x, y_mid), (tap_b_x, btb[3] + 0.05), color=GREEN, lw=1.5, ms=9.0)

    # ---- (b2) Simulated Linear AEC ERLE ceiling vs PA drive level ----
    _style_data_ax(ax_erle)
    rng = np.random.default_rng(147)
    n_sig = 8000
    base_speech = rng.standard_normal(n_sig)
    kernel = np.array([0.2, 0.3, 0.3, 0.2])
    base_speech = np.convolve(base_speech, kernel, mode="same")
    base_speech /= np.std(base_speech)

    drive_dbs = np.linspace(-12.0, 0.0, 19)
    erle_pre = []
    erle_post = []
    for g_db in drive_dbs:
        gain = 10.0 ** (g_db / 20.0) * 1.45
        x_in = gain * base_speech
        y_pa = np.clip(1.08 * np.tanh(x_in / 1.08), -0.98, 0.98)
        y_mic = y_pa - 0.035 * (y_pa ** 3) + 0.022 * np.std(y_pa) * rng.standard_normal(n_sig)

        c_pre = np.dot(x_in, y_mic) / np.dot(x_in, x_in)
        res_pre = y_mic - c_pre * x_in
        erle_pre.append(10.0 * np.log10(np.var(y_mic) / np.var(res_pre)))

        c_post = np.dot(y_pa, y_mic) / np.dot(y_pa, y_pa)
        res_post = y_mic - c_post * y_pa
        erle_post.append(10.0 * np.log10(np.var(y_mic) / np.var(res_post)))

    ax_erle.plot(drive_dbs, erle_post, color=GREEN, lw=2.3, marker="o", ms=4.5, label=_t(norm, "取点 B：功放后 IV-sense", "Tap B: Post-PA IV-sense"))
    ax_erle.plot(drive_dbs, erle_pre, color=RED, lw=2.2, ls="--", marker="s", ms=4.5, label=_t(norm, "取点 A：功放前数字参考", "Tap A: Pre-PA digital"))
    ax_erle.fill_between(drive_dbs, erle_pre, erle_post, color=TINT_GREEN, alpha=0.45, zorder=1)

    # Precisely measure vertical gap between Tap B and Tap A at 0 dBFS
    gap_0 = erle_post[-1] - erle_pre[-1]
    _arrow(
        ax_erle,
        (0.0, erle_pre[-1]),
        (0.0, erle_post[-1]),
        color=GREEN,
        lw=2.1,
        ms=10.0,
        style="<|-|>",
        zorder=7,
    )
    ax_erle.annotate(
        _t(norm, f"0 dBFS 过驱增益\n+{gap_0:.1f} dB ERLE", f"0 dBFS full-drive\n+{gap_0:.1f} dB ERLE"),
        xy=(0.0, 0.5 * (erle_post[-1] + erle_pre[-1])),
        xytext=(-5.8, 22.8),
        fontsize=9.6,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.25, shrinkB=4),
        zorder=8,
    )

    ax_erle.set_xlim(-12.4, 0.85)
    ax_erle.set_ylim(5.0, 36.0)
    ax_erle.tick_params(labelsize=9.6)
    ax_erle.set_xlabel(_t(norm, "功放驱动电平 (dBFS，右侧削波)", "PA drive level (dBFS, clipping right)"), fontsize=10.0)
    ax_erle.set_ylabel(_t(norm, "线性 ERLE 天花板 (dB)", "Linear ERLE ceiling (dB)"), fontsize=10.0)
    ax_erle.set_title(_t(norm, "不同参考取点的线性 ERLE 上限仿真对比", "Simulated Linear ERLE Ceiling by Tap"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_erle, ncol=2, fontsize=9.6, columnspacing=0.8, handlelength=1.4, pad_title=1.06)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "回声链非线性壁垒：功放削波谐波与 Smart PA 参考信号取点",
            "Echo-Path Nonlinearity: PA Clipping Harmonics & Smart PA Tap Selection",
        ),
        y=0.98,
    )
    return fig


# ===========================================================================
# fig148: PBFDKF dual-uncertainty self-regulating step vs NLMS
# ===========================================================================
def fig148_pbfdkf_step_reconvergence(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 6.25))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.08], hspace=0.58)
    ax_top = fig.add_subplot(gs[0, 0])
    ax_bot = fig.add_subplot(gs[1, 0], sharex=ax_top)

    rng = np.random.default_rng(148)
    n_frames = 360
    t_sec = np.linspace(0.0, 12.0, n_frames)
    f_change = 120   # t = 4.0 s
    dt_start = 225   # t = 7.5 s
    dt_end = 285     # t = 9.5 s
    n_taps = 8

    h1 = np.array([0.82, -0.45, 0.28, -0.17, 0.10, -0.06, 0.04, -0.02])
    h2 = np.array([-0.55, 0.68, -0.35, 0.22, -0.12, 0.08, -0.05, 0.03])

    n_bins = 24
    mu_kf_acc = np.zeros(n_frames)
    sd_kf_acc = np.zeros(n_frames)
    sd_nlms_hi_acc = np.zeros(n_frames)
    sd_nlms_lo_acc = np.zeros(n_frames)

    for _ in range(n_bins):
        w_kf = np.zeros(n_taps, dtype=complex)
        w_hi = np.zeros(n_taps, dtype=complex)
        w_lo = np.zeros(n_taps, dtype=complex)
        P_kf = np.ones(n_taps) * 0.45
        psi_s_hat = 0.008
        Q_proc = 2.0e-5
        psi_v = 0.004

        for n in range(n_frames):
            h_true = h1 if n < f_change else h2
            x_vec = (rng.standard_normal(n_taps) + 1j * rng.standard_normal(n_taps)) / np.sqrt(2.0)
            echo = np.vdot(h_true, x_vec)
            near_amp = 1.45 if (dt_start <= n <= dt_end) else 0.0
            near_sig = near_amp * (rng.standard_normal() + 1j * rng.standard_normal()) / np.sqrt(2.0)
            noise = np.sqrt(psi_v) * (rng.standard_normal() + 1j * rng.standard_normal()) / np.sqrt(2.0)
            d = echo + near_sig + noise

            e_kf = d - np.vdot(w_kf, x_vec)
            x_pow = np.abs(x_vec) ** 2
            if dt_start <= n <= dt_end:
                psi_s_hat = 0.45 * psi_s_hat + 0.55 * (abs(e_kf) ** 2)
            else:
                psi_s_hat = 0.85 * psi_s_hat + 0.15 * min(abs(e_kf) ** 2, 0.025)
            q_eff = 0.14 if (f_change <= n <= f_change + 4) else Q_proc
            P_pred = 0.996 * P_kf + q_eff
            denom = np.sum(P_pred * x_pow) + psi_s_hat + psi_v
            K_gain = (P_pred * x_vec) / denom
            mu_eff = float(np.sum(P_pred * x_pow) / denom)
            w_kf = w_kf + np.conj(e_kf) * K_gain
            P_kf = np.maximum((1.0 - np.real(K_gain * np.conj(x_vec))) * P_pred, 8e-5)

            e_hi = d - np.vdot(w_hi, x_vec)
            w_hi = w_hi + 0.50 * np.conj(e_hi) * x_vec / (np.sum(x_pow) + 1e-3)

            e_lo = d - np.vdot(w_lo, x_vec)
            w_lo = w_lo + 0.06 * np.conj(e_lo) * x_vec / (np.sum(x_pow) + 1e-3)

            h_norm2 = float(np.sum(np.abs(h_true) ** 2))
            mu_kf_acc[n] += mu_eff
            sd_kf_acc[n] += np.sum(np.abs(h_true - w_kf) ** 2) / h_norm2
            sd_nlms_hi_acc[n] += np.sum(np.abs(h_true - w_hi) ** 2) / h_norm2
            sd_nlms_lo_acc[n] += np.sum(np.abs(h_true - w_lo) ** 2) / h_norm2

    mu_kf = mu_kf_acc / n_bins
    erle_kf = -10.0 * np.log10(np.maximum(sd_kf_acc / n_bins, 1e-5))
    erle_hi = -10.0 * np.log10(np.maximum(sd_nlms_hi_acc / n_bins, 1e-5))
    erle_lo = -10.0 * np.log10(np.maximum(sd_nlms_lo_acc / n_bins, 1e-5))

    # ---- Top panel: Effective step size mu_eff(t) ----
    _style_data_ax(ax_top)
    ax_top.axvspan(t_sec[dt_start], t_sec[dt_end], facecolor=TINT_RED, edgecolor="none", linewidth=0.0, alpha=0.32, zorder=0)
    ax_top.axvline(t_sec[f_change], color=RED, lw=1.4, ls="--", zorder=2)

    ax_top.plot(t_sec, mu_kf, color=BLUE, lw=2.3, label=_t(norm, "PBFDKF 有效步长 $\\mu_{\\mathrm{eff}}(t)$", "PBFDKF $\\mu_{\\mathrm{eff}}(t)$"), zorder=4)
    ax_top.axhline(0.50, color=RED, lw=1.4, ls="--", alpha=0.85, label=_t(norm, "大步长 NLMS ($\\mu=0.50$)", "Large NLMS ($\\mu=0.50$)"))
    ax_top.axhline(0.06, color=AMBER, lw=1.4, ls="-.", alpha=0.90, label=_t(norm, "小步长 NLMS ($\\mu=0.06$)", "Small NLMS ($\\mu=0.06$)"))

    # Unified chapter-6 notation: path/process uncertainty P^- (driven by Q) & obs. interference variance Psi
    ax_top.annotate(
        _t(norm, "路径突变 ($t=4\\,\\mathrm{s}$)\n过程方差增 → $P^-\\uparrow,\\;\\mu_{\\mathrm{eff}}$ 骤升", "Path change ($t=4\\,\\mathrm{s}$)\nProcess var. $\\to P^-\\uparrow,\\;\\mu_{\\mathrm{eff}}$ surges"),
        xy=(4.12, float(mu_kf[f_change + 2])),
        xytext=(5.45, 0.92),
        fontsize=9.6,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_BLUE, ec=BLUE, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.2, shrinkB=4),
        zorder=6,
    )
    ax_top.annotate(
        _t(norm, "双讲 (7.5～9.5 s)\n观测方差 $\\Psi\\uparrow$ → 软冻结", "Double-talk (7.5–9.5 s)\nObs. var. $\\Psi\\uparrow \\to$ soft freeze"),
        xy=(8.45, float(np.mean(mu_kf[dt_start + 10 : dt_end - 10]))),
        xytext=(11.82, 0.86),
        fontsize=9.6,
        color=INK,
        ha="right",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_RED, ec=RED, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=0.14", shrinkB=4),
        zorder=6,
    )

    ax_top.set_xlim(0.0, 12.0)
    ax_top.set_ylim(-0.05, 1.18)
    ax_top.set_yticks([0.0, 0.25, 0.50, 0.75, 1.0])
    ax_top.tick_params(labelsize=9.6)
    ax_top.set_ylabel(_t(norm, "有效步长 $\\mu_{\\mathrm{eff}}$", "Effective step $\\mu_{\\mathrm{eff}}$"), fontsize=10.0)
    ax_top.set_title(_t(norm, "双不确定度自控卡尔曼增益：路径突变加速、双讲软冻结", "Dual-Uncertainty Kalman Gain: Boost on Path Change & Freeze in DT"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_top, ncol=3, fontsize=9.6, columnspacing=1.0, handlelength=1.6, pad_title=1.06)
    plt.setp(ax_top.get_xticklabels(), visible=False)
    plot_style.add_panel_label(ax_top, "a", x=-0.095, y=1.30)

    # ---- Bottom panel: Misalignment / ERLE tracking comparison ----
    _style_data_ax(ax_bot)
    ax_bot.axvspan(t_sec[dt_start], t_sec[dt_end], facecolor=TINT_RED, edgecolor="none", linewidth=0.0, alpha=0.32, zorder=0)
    ax_bot.axvline(t_sec[f_change], color=RED, lw=1.4, ls="--", zorder=2)

    ax_bot.plot(t_sec, erle_kf, color=GREEN, lw=2.4, ls="-", label=_t(norm, "PBFDKF（快收敛+双讲稳态）", "PBFDKF (fast + DT safe)"), zorder=5)
    ax_bot.plot(t_sec, erle_hi, color=RED, lw=1.9, ls="--", label=_t(norm, "大步长 NLMS（双讲发散）", "Large NLMS (diverges in DT)"), zorder=4)
    ax_bot.plot(t_sec, erle_lo, color=AMBER, lw=1.9, ls="-.", label=_t(norm, "小步长 NLMS（重收敛慢）", "Small NLMS (slow reconv.)"), zorder=3)

    # Place green box cleanly above curves in upper-middle band
    ax_bot.annotate(
        _t(norm, "无硬 DTD 亦稳锁 >20 dB", "Stays >20 dB without hard DTD"),
        xy=(8.45, float(erle_kf[255])),
        xytext=(4.35, 32.5),
        fontsize=9.6,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=4),
        zorder=7,
    )
    ax_bot.annotate(
        _t(norm, "大步长 NLMS 发散", "Large NLMS diverges"),
        xy=(8.6, float(erle_hi[258])),
        xytext=(9.75, 1.5),
        fontsize=9.6,
        color=RED,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_RED, ec=RED, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.15, shrinkB=4),
        zorder=7,
    )

    ax_bot.set_xlim(0.0, 12.0)
    ax_bot.set_ylim(-5.5, 38.0)
    ax_bot.tick_params(labelsize=9.6)
    ax_bot.set_xlabel(_t(norm, "时间 (s)", "Time (s)"), fontsize=10.2)
    ax_bot.set_ylabel(_t(norm, "收敛度 / ERLE (dB)", "ERLE / -Misalign (dB)"), fontsize=10.0)
    ax_bot.set_title(_t(norm, "回声路径重收敛速度与双讲鲁棒性对比", "Echo-Path Reconvergence & Double-Talk Robustness"), fontsize=10.6, pad=6)
    plot_style.place_top_legend(ax_bot, ncol=3, fontsize=9.6, columnspacing=0.9, handlelength=1.6, pad_title=1.06)
    plot_style.add_panel_label(ax_bot, "b", x=-0.095, y=1.30)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "频域卡尔曼滤波 (PBFDKF)：双不确定度自控步长与重收敛追踪",
            "Frequency-Domain Kalman Filter (PBFDKF): Self-Regulating Step & Tracking",
        ),
        y=0.98,
    )
    fig.subplots_adjust(left=0.09, right=0.98, top=0.81, bottom=0.085)
    return fig


# ===========================================================================
# fig149: RIR three-zone segmentation & WPE delay/taps with small-Delta warning
# ===========================================================================
def fig149_rir_wpe_delay_taps(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.85))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.35, 1.15], hspace=0.42)
    ax_rir = fig.add_subplot(gs[0, 0])
    ax_tap = fig.add_subplot(gs[1, 0])

    # ---- (a) RIR three-zone physical segmentation (lag time 0 -> 250 ms) ----
    rng = np.random.default_rng(149)
    fs = 16000
    t_ms_max = 250.0
    n_samp = int(fs * t_ms_max / 1000.0)
    t_ms = np.arange(n_samp) / fs * 1000.0
    rir = np.zeros(n_samp)

    i_dir = int(0.012 * fs)
    rir[i_dir] = 1.0
    early_specs = [(18.5, -0.44), (24.0, 0.36), (31.2, -0.29), (38.8, 0.23), (46.5, -0.18)]
    for tm, amp in early_specs:
        idx = int(tm / 1000.0 * fs)
        rir[idx] += amp

    t_late_start = 52.0
    tau_decay = 0.65 / (3.0 * np.log(10.0))
    late_mask = t_ms >= t_late_start
    t_rel = (t_ms[late_mask] - 12.0) / 1000.0
    env = 0.24 * np.exp(-t_rel / tau_decay)
    rir[late_mask] += env * rng.standard_normal(np.sum(late_mask))

    _style_data_ax(ax_rir)
    # Soft background zone spans strictly over waveform band (ymin=0.18, ymax=0.80) so top/bottom labels sit in clean white margins
    ax_rir.axvspan(8.0, 16.0, ymin=0.22, ymax=0.82, facecolor=TINT_GREEN, edgecolor="none", linewidth=0.0, alpha=0.34, zorder=0)
    ax_rir.axvspan(16.0, 52.0, ymin=0.22, ymax=0.82, facecolor=TINT_AMBER, edgecolor="none", linewidth=0.0, alpha=0.34, zorder=0)
    ax_rir.axvspan(52.0, 212.0, ymin=0.22, ymax=0.82, facecolor=TINT_BLUE, edgecolor="none", linewidth=0.0, alpha=0.32, zorder=0)
    ax_rir.axvline(16.0, color=AMBER, lw=1.2, ls="--", zorder=2)
    ax_rir.axvline(52.0, color=BLUE, lw=1.35, ls="--", zorder=2)
    ax_rir.axvline(212.0, color=BLUE, lw=1.1, ls=":", zorder=2)

    ax_rir.plot(t_ms[late_mask], rir[late_mask], color=BLUE, lw=0.75, alpha=0.90, zorder=3)
    ax_rir.axhline(0.0, color=BORDER, lw=0.8, zorder=1)
    for tm, amp in early_specs:
        ax_rir.vlines(tm, 0.0, amp, colors=AMBER, linewidth=1.9, zorder=4)
        ax_rir.scatter([tm], [amp], s=22, color=AMBER, zorder=5)
    ax_rir.vlines(12.0, 0.0, 1.0, colors=GREEN, linewidth=2.6, zorder=5)
    ax_rir.scatter([12.0], [1.0], s=44, color=GREEN, edgecolors=INK, linewidths=0.7, zorder=6)

    t_env = np.linspace(52.0, 245.0, 200)
    y_env = 0.56 * np.exp(-(t_env - 12.0) / 1000.0 / tau_decay)
    ax_rir.plot(t_env, y_env, color=PURPLE, lw=1.35, ls="--", zorder=4)
    ax_rir.plot(t_env, -y_env, color=PURPLE, lw=1.35, ls="--", zorder=4)

    # Zone header pills cleanly positioned above RIR
    ax_rir.text(
        10.5,
        1.20,
        _t(norm, "直达声", "Direct"),
        ha="center",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=GREEN,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96),
        zorder=6,
    )
    ax_rir.text(
        35.5,
        1.20,
        _t(norm, "早反射", "Early"),
        ha="center",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=AMBER,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_AMBER, ec=AMBER, lw=0.95, alpha=0.96),
        zorder=6,
    )
    ax_rir.text(
        142.0,
        1.20,
        _t(norm, "晚期混响线性预测窗 $K$（WPE 剥离目标）", "Late Reverberation Window $K$ (WPE Target)"),
        ha="center",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=BLUE,
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_BLUE, ec=BLUE, lw=0.95, alpha=0.96),
        zorder=6,
    )

    # Late reverberation callout with unified [k, l-tau] and X notation
    ax_rir.text(
        148.0,
        0.64,
        _t(
            norm,
            "密集指数衰减尾音 ($T_{60}=0.65\\,\\mathrm{s}$)\n由过去帧 $\\sum_{\\tau=\\Delta}^{\\Delta+K-1}\\mathbf{G}_{\\tau}^H[k]\\vec{X}[k,\\ell-\\tau]$ 预测减去",
            "Dense exponential tail ($T_{60}=0.65\\,\\mathrm{s}$)\nPredicted via $\\sum_{\\tau=\\Delta}^{\\Delta+K-1}\\mathbf{G}_{\\tau}^H[k]\\vec{X}[k,\\ell-\\tau]$ & subtracted",
        ),
        ha="center",
        va="center",
        fontsize=9.6,
        color=INK,
        bbox=dict(boxstyle="round,pad=0.28", fc="#FFFFFF", ec=BLUE, lw=0.95, alpha=0.96),
        zorder=6,
    )
    # Early reflection annotation anchored cleanly below early zone (outside axvspan & late zone)
    ax_rir.annotate(
        _t(norm, "保留早反射助清晰度", "Keep early refl. (clarity)"),
        xy=(34.0, -0.34),
        xytext=(3.5, -0.84),
        ha="left",
        va="center",
        fontsize=9.6,
        color=AMBER,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.20", fc=TINT_AMBER, ec=AMBER, lw=0.9, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.15, shrinkB=4),
        zorder=6,
    )

    ax_rir.set_xlim(0.0, 250.0)
    ax_rir.set_ylim(-1.08, 1.48)
    ax_rir.tick_params(labelsize=9.6)
    ax_rir.set_xlabel(_t(norm, "物理滞后时间 $t$ (ms)", "Physical lag time $t$ (ms)"), fontsize=10.0)
    ax_rir.set_ylabel(_t(norm, "归一化 $h(t)$", "Norm. $h(t)$"), fontsize=10.0)
    ax_rir.set_title(_t(norm, "房间脉冲响应 (RIR) 三段物理切分", "Room Impulse Response (RIR) Three-Zone Segmentation"), fontsize=10.6, pad=6)
    plot_style.add_panel_label(ax_rir, "a", x=-0.085, y=1.06)

    # ---- (b) Causal STFT time axis: past frames on LEFT, guard (Delta-1=3) in MIDDLE, current frame l on RIGHT ----
    fig.subplots_adjust(left=0.09, right=0.98, top=0.865, bottom=0.04)
    _setup_canvas_ax(ax_tap, (-0.7, 24.4), (0.0, 5.8))
    ax_tap.set_title(
        _t(
            norm,
            "STFT 因果帧时序映射（$\\Delta=4$ 帧：保护间隔 $\\Delta-1=3$ 帧，首抽头落于 $\\ell-4$）",
            "Causal STFT Frame Timeline ($\\Delta=4$: Guard $= \\Delta-1 = 3$ Frames, First Tap at $\\ell-4$)",
        ),
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
        pad=6,
    )
    plot_style.add_panel_label(ax_tap, "b", x=-0.085, y=1.06)

    # 24 discrete frames left->right: x=0 is l-23 (l-Delta-K+1), x=19 is l-4 (l-Delta),
    # x=20,21,22 are guard frames (l-3, l-2, l-1: exactly Delta-1 = 3 frames), x=23 is current frame l.
    y_box_b = 3.35
    h_box = 0.96
    for x_idx in range(24):
        lag = 23 - x_idx
        if lag == 0:
            fc_col, ec_col = TINT_GREEN, GREEN
        elif 1 <= lag <= 3:
            fc_col, ec_col = TINT_AMBER, AMBER
        else:
            fc_col, ec_col = TINT_BLUE, BLUE
        ax_tap.add_patch(
            FancyBboxPatch(
                (x_idx - 0.38, y_box_b),
                0.76,
                h_box,
                boxstyle="round,pad=0.0,rounding_size=0.14",
                facecolor=fc_col,
                edgecolor=ec_col,
                linewidth=1.25,
                zorder=3,
            )
        )

    # Key frame labels below boxes — cleanly spaced horizontally and vertically
    ax_tap.text(0.0, 2.84, "$\\ell-23$", ha="center", va="center", fontsize=9.6, color=BLUE, fontweight="semibold")
    ax_tap.text(9.5, 2.84, "$\\cdots$", ha="center", va="center", fontsize=10.5, color=BLUE, fontweight="semibold")
    ax_tap.text(19.0, 2.84, "$\\ell-4$", ha="center", va="center", fontsize=9.6, color=BLUE, fontweight="semibold")
    ax_tap.text(23.0, 3.83, "$\\ell$", ha="center", va="center", fontsize=10.2, fontweight="semibold", color=GREEN, zorder=5)
    ax_tap.text(23.2, 2.84, _t(norm, "当前", "Now"), ha="center", va="center", fontsize=9.6, color=GREEN, fontweight="semibold")

    # Top span brackets for prediction taps (K=20) and guard interval (Delta-1=3: l-3, l-2, l-1)
    ax_tap.plot([0.0, 0.0, 19.0, 19.0], [4.52, 4.74, 4.74, 4.52], color=BLUE, lw=1.35, zorder=4)
    ax_tap.text(
        8.6,
        5.24,
        _t(norm, "过去预测抽头窗 $K=20$ 帧（$\\ell-\\Delta-K+1 \\cdots \\ell-\\Delta$）", "Past Prediction Taps $K=20$ ($\\ell-\\Delta-K+1 \\cdots \\ell-\\Delta$)"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=BLUE,
        fontweight="semibold",
    )
    ax_tap.plot([19.85, 19.85, 22.15, 22.15], [4.52, 4.74, 4.74, 4.52], color=AMBER, lw=1.35, zorder=4)
    ax_tap.text(
        21.0,
        5.24,
        _t(norm, "保护 3 帧 ($\\ell-3,\\ell-2,\\ell-1$)", "Guard 3 ($\\ell-3,\\ell-2,\\ell-1$)"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=AMBER,
        fontweight="semibold",
    )

    # Red warning frame highlighting l-1 (x=22): if Delta=1, first tap hits l-1!
    ax_tap.add_patch(
        Rectangle((21.56, y_box_b - 0.08), 0.88, h_box + 0.16, fill=False, edgecolor=RED, linewidth=1.8, ls="--", zorder=6)
    )
    # Use independent _auto_card + curved arrow below labels so bbox never swallows middle labels
    p_warn, _ = _auto_card(
        ax_tap,
        7.5,
        1.05,
        _t(
            norm,
            "警示：若 $\\Delta=1$（8 ms），首抽头侵入 $\\ell-1$\n元音自相关区，误消直达语音致音色发干。",
            "Warning: if $\\Delta=1$ (8 ms), tap 1 enters $\\ell-1$\nvowel span and cancels direct speech.",
        ),
        min_w=13.5,
        min_h=1.45,
        max_w=15.2,
        fc=TINT_RED,
        ec=RED,
        fontsize=9.6,
        lw=1.1,
        pad_px=(7.0, 5.0),
    )
    bw = _patch_bounds(p_warn)
    _arrow(
        ax_tap,
        (bw[2] + 0.08, 1.35),
        (22.0, y_box_b - 0.12),
        color=RED,
        lw=1.4,
        ms=10.0,
        rad=0.28,
        zorder=7,
    )

    # Causal forward time arrow along bottom right (clear of warning box)
    _arrow(ax_tap, (17.2, 0.32), (23.8, 0.32), color=CHARCOAL, lw=1.35, ms=9.5, zorder=5)
    ax_tap.text(
        20.5,
        0.66,
        _t(norm, "时间递增 ($H=8\\,\\mathrm{ms}$)", "Forward ($H=8\\,\\mathrm{ms}$)"),
        ha="center",
        va="bottom",
        fontsize=9.6,
        color=MUTED,
        fontweight="semibold",
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "房间脉冲响应 (RIR) 三段切分与 WPE 保护延迟 $\\Delta$、预测抽头 $K$",
            "Room Impulse Response (RIR) Three-Zone Cut & WPE Guard Delay $\\Delta$ / Taps $K$",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig150: Cascaded WPE -> MVDR vs Joint WPD architecture & gains
# ===========================================================================
def fig150_wpe_mvdr_vs_wpd(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.16, 0.94], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Block diagram comparing Cascaded WPE -> MVDR vs Joint WPD ----
    fig.subplots_adjust(left=0.03, right=0.98, top=0.73, bottom=0.115)
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.set_title(
        _t(norm, "级联 WPE → MVDR 与联合 WPD 结构对比", r"Cascaded WPE $\to$ MVDR vs Joint WPD"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.02, y=1.04)

    # Top container: Cascaded WPE -> MVDR
    ax_l.add_patch(
        FancyBboxPatch(
            (0.12, 5.15),
            9.76,
            4.55,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_AMBER,
            edgecolor=AMBER,
            linewidth=1.2,
            alpha=0.30,
            zorder=0,
        )
    )
    ax_l.text(
        0.38,
        9.32,
        _t(norm, "方案一：两步级联 WPE → MVDR（分步估计）", "Option 1: Cascaded WPE $\\to$ MVDR (2-Stage)"),
        ha="left",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=AMBER,
    )

    y1 = 7.45
    p_y, _ = _auto_card(
        ax_l,
        1.00,
        y1,
        _t(norm, "多麦\n$\\vec{X}[k,\\ell]$", "Mics\n$\\vec{X}[k,\\ell]$"),
        min_w=1.45,
        min_h=1.55,
        max_w=1.65,
        fc="#FFFFFF",
        ec=CHARCOAL,
        fontsize=9.6,
        pad_px=(4.5, 4.5),
    )
    p_wpe, _ = _auto_card(
        ax_l,
        3.55,
        y1,
        _t(norm, "1. 多通道 WPE\n估 $\\mathbf{G}[k]$ 去混响\n均功更新 $\\sigma^2[k,\\ell]$", "1. Multi-ch WPE\nEst. $\\mathbf{G}[k]$\nAvg $\\sigma^2[k,\\ell]$"),
        min_w=2.45,
        min_h=1.95,
        max_w=2.90,
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )
    p_mv, _ = _auto_card(
        ax_l,
        6.72,
        y1,
        _t(norm, "2. MVDR 波束\n$\\vec{w}^H[k]\\vec{E}[k,\\ell]$\n抑制定向干扰", "2. MVDR Beam.\n$\\vec{w}^H[k]\\vec{E}[k,\\ell]$\nSpatial nulling"),
        min_w=2.45,
        min_h=1.95,
        max_w=2.85,
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )
    p_sc, _ = _auto_card(
        ax_l,
        9.12,
        y1,
        "$\\hat{S}_{\\mathrm{cas}}$",
        min_w=1.05,
        min_h=1.20,
        max_w=1.30,
        fc="#FFFFFF",
        ec=AMBER,
        fontsize=9.8,
        fontweight="semibold",
        pad_px=(4.5, 4.5),
    )
    by = _patch_bounds(p_y)
    bw = _patch_bounds(p_wpe)
    bm = _patch_bounds(p_mv)
    bs = _patch_bounds(p_sc)
    _arrow(ax_l, (by[2] + 0.03, y1), (bw[0] - 0.03, y1), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_l, (bw[2] + 0.03, y1), (bm[0] - 0.03, y1), color=PURPLE, lw=1.35, ms=9.0)
    _arrow(ax_l, (bm[2] + 0.03, y1), (bs[0] - 0.03, y1), color=BLUE, lw=1.35, ms=9.0)

    ax_l.text(
        5.0,
        5.68,
        _t(
            norm,
            "多轮差异：WPE 用多路均值估 $\\sigma^2[k,\\ell]$，易受定向干扰污染",
            "Gap: Stage-1 averages mics for $\\sigma^2[k,\\ell]$, biased by noise",
        ),
        ha="center",
        va="center",
        fontsize=9.6,
        color=RED,
    )

    # Bottom container: Joint WPD
    ax_l.add_patch(
        FancyBboxPatch(
            (0.12, 0.18),
            9.76,
            4.72,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.3,
            alpha=0.30,
            zorder=0,
        )
    )
    ax_l.text(
        0.38,
        4.52,
        _t(norm, "方案二：联合卷积波束 WPD（增广空时单步求解）", "Option 2: Joint Convolutional WPD (Single-Step)"),
        ha="left",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=GREEN,
    )

    y2 = 2.86
    p_st, _ = _auto_card(
        ax_l,
        1.85,
        y2,
        _t(
            norm,
            "空时超向量 $\\bar{\\vec{X}}[k,\\ell]$\n$[\\vec{X}[k,\\ell];\\;\\vec{X}[k,\\ell-\\tau]]$\n维数 $M(K+1)$",
            "Stacked $\\bar{\\vec{X}}[k,\\ell]$\n$[\\vec{X}[k,\\ell];\\;\\vec{X}[k,\\ell-\\tau]]$\nDim $M(K+1)$",
        ),
        min_w=2.85,
        min_h=2.05,
        max_w=3.20,
        fc="#FFFFFF",
        ec=CHARCOAL,
        fontsize=9.6,
        pad_px=(5.0, 4.5),
    )
    p_wpd, _ = _auto_card(
        ax_l,
        5.96,
        y2,
        _t(
            norm,
            "联合权重 $\\bar{\\vec{w}}[k]$（IRLS $\\sigma^2$）\n$\\min\\;\\bar{\\vec{w}}^H\\mathbf{R}_{\\bar{X}\\bar{X}}\\bar{\\vec{w}},\\;\\vec{w}_0^H\\vec{a}=1$\n同步实现空域置零 + 去混响",
            "Joint $\\bar{\\vec{w}}[k]$ (IRLS $\\sigma^2$)\n$\\min\\;\\bar{\\vec{w}}^H\\mathbf{R}_{\\bar{X}\\bar{X}}\\bar{\\vec{w}},\\;\\vec{w}_0^H\\vec{a}=1$\nSpatial nulling + dereverb",
        ),
        min_w=3.95,
        min_h=2.15,
        max_w=4.65,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.6,
        linespacing=1.24,
        pad_px=(5.5, 4.5),
    )
    p_sw, _ = _auto_card(
        ax_l,
        9.14,
        y2,
        "$\\hat{S}_{\\mathrm{WPD}}$",
        min_w=1.05,
        min_h=1.20,
        max_w=1.30,
        fc="#FFFFFF",
        ec=GREEN,
        fontsize=9.8,
        fontweight="semibold",
        pad_px=(4.5, 4.5),
    )
    bst = _patch_bounds(p_st)
    bwp = _patch_bounds(p_wpd)
    bsw = _patch_bounds(p_sw)
    _arrow(ax_l, (bst[2] + 0.03, y2), (bwp[0] - 0.03, y2), color=CHARCOAL, lw=1.4, ms=9.5)
    _arrow(ax_l, (bwp[2] + 0.03, y2), (bsw[0] - 0.03, y2), color=GREEN, lw=1.5, ms=9.5)

    ax_l.text(
        5.0,
        0.92,
        _t(
            norm,
            "舒尔补边界：单步等价于 WPE → 加权 MPDR；\n多轮以单路波束输出更新 $\\sigma^2[k,\\ell]$，抗干扰更强",
            "Schur limit: 1-step = WPE $\\to$ weighted MPDR;\nmulti-iter updates $\\sigma^2[k,\\ell]$ from beam output",
        ),
        ha="center",
        va="center",
        fontsize=9.6,
        color=GREEN,
        fontweight="semibold",
        linespacing=1.24,
    )

    # ---- (b) Quantitative 4-mic controlled synthetic gain comparison ----
    rng = np.random.default_rng(150)
    M = 4
    K_taps = 6
    T = 2400
    d_vec = np.exp(+1j * np.pi * np.arange(M) * np.sin(np.deg2rad(15.0)))
    d_int = np.exp(+1j * np.pi * np.arange(M) * np.sin(np.deg2rad(-40.0)))

    env_s = np.exp(1.1 * rng.standard_normal(T))
    s = np.sqrt(env_s) * (rng.standard_normal(T) + 1j * rng.standard_normal(T)) / np.sqrt(2.0)
    s /= np.std(s)

    delta = 2
    rev = np.zeros((M, T), dtype=complex)
    for idx_t in range(K_taps):
        tau = delta + idx_t
        h_tau = (0.68 * (0.82 ** idx_t)) * (rng.standard_normal(M) + 1j * rng.standard_normal(M)) / np.sqrt(2.0)
        rev[:, tau:] += h_tau[:, None] * s[None, : T - tau]

    n_dir = 0.55 * (rng.standard_normal(T) + 1j * rng.standard_normal(T)) / np.sqrt(2.0)
    n_diff = 0.22 * (rng.standard_normal((M, T)) + 1j * rng.standard_normal((M, T))) / np.sqrt(2.0)
    noise = d_int[:, None] * n_dir[None, :] + n_diff
    direct = d_vec[:, None] * s[None, :]
    Y = direct + rev + noise

    def _make_past(X_comp: np.ndarray) -> np.ndarray:
        Xp = np.zeros((M * K_taps, T), dtype=complex)
        for idx_t in range(K_taps):
            tau = delta + idx_t
            Xp[idx_t * M : (idx_t + 1) * M, tau:] = X_comp[:, : T - tau]
        return Xp

    Y_past = _make_past(Y)
    direct_past = _make_past(direct)
    rev_past = _make_past(rev)
    noise_past = _make_past(noise)

    def eval_components(y_out: np.ndarray, s_out: np.ndarray, r_out: np.ndarray, n_out: np.ndarray) -> tuple[float, float, float]:
        sl = slice(delta + K_taps, T)
        ps = float(np.mean(np.abs(s_out[sl]) ** 2))
        pr = float(np.mean(np.abs(r_out[sl]) ** 2))
        pn = float(np.mean(np.abs(n_out[sl]) ** 2))
        srr = 10.0 * np.log10(ps / max(pr, 1e-12))
        snr = 10.0 * np.log10(ps / max(pn, 1e-12))
        tot = 10.0 * np.log10(ps / max(pr + pn, 1e-12))
        return srr, snr, tot

    srr0, snr0, tot0 = eval_components(Y[0], direct[0], rev[0], noise[0])

    R_yy = (Y @ Y.conj().T) / T + 1e-3 * np.eye(M)
    w_mvdr = np.linalg.solve(R_yy, d_vec)
    w_mvdr /= np.vdot(d_vec, w_mvdr)
    srr_mv, snr_mv, tot_mv = eval_components(
        w_mvdr.conj() @ Y, w_mvdr.conj() @ direct, w_mvdr.conj() @ rev, w_mvdr.conj() @ noise
    )

    y_pow_mean = float(np.mean(np.abs(Y) ** 2))
    lam_floor = 0.05 * y_pow_mean
    lam_wpe = np.maximum(np.mean(np.abs(Y) ** 2, axis=0), lam_floor)
    G = np.zeros((M * K_taps, M), dtype=complex)
    for _ in range(6):
        inv_l = 1.0 / lam_wpe
        R_pp = (Y_past * inv_l[None, :]) @ Y_past.conj().T / T + 1e-4 * np.eye(M * K_taps)
        P_py = (Y_past * inv_l[None, :]) @ Y.conj().T / T
        G = np.linalg.solve(R_pp, P_py)
        Y_wpe = Y - G.conj().T @ Y_past
        lam_wpe = np.maximum(np.mean(np.abs(Y_wpe) ** 2, axis=0), lam_floor)

    # Exact linear component split: direct speech at current frame stays intact,
    # while delayed prediction G^H(direct_past + rev_past) cancels late reverb rev.
    d_wpe = direct
    r_wpe = rev - G.conj().T @ (direct_past + rev_past)
    n_wpe = noise - G.conj().T @ noise_past
    srr_wpe, snr_wpe, tot_wpe = eval_components(Y_wpe[0], d_wpe[0], r_wpe[0], n_wpe[0])

    R_yy_wpe = (Y_wpe @ Y_wpe.conj().T) / T + 1e-4 * np.eye(M)
    w_cas = np.linalg.solve(R_yy_wpe, d_vec)
    w_cas /= np.vdot(d_vec, w_cas)
    srr_cas, snr_cas, tot_cas = eval_components(
        w_cas.conj() @ Y_wpe, w_cas.conj() @ d_wpe, w_cas.conj() @ r_wpe, w_cas.conj() @ n_wpe
    )

    Y_bar = np.vstack([Y, Y_past])
    d_bar = np.zeros(M * (K_taps + 1), dtype=complex)
    d_bar[:M] = d_vec
    lam_wpd = np.maximum(np.mean(np.abs(Y) ** 2, axis=0), lam_floor)
    w_wpd = d_bar / np.vdot(d_vec, d_vec)
    for _ in range(6):
        inv_l = 1.0 / lam_wpd
        R_bar = (Y_bar * inv_l[None, :]) @ Y_bar.conj().T / T + 1e-4 * np.eye(M * (K_taps + 1))
        w_tmp = np.linalg.solve(R_bar, d_bar)
        w_wpd = w_tmp / np.vdot(d_bar, w_tmp)
        y_wpd = w_wpd.conj() @ Y_bar
        lam_wpd = np.maximum(np.abs(y_wpd) ** 2, 0.15 * float(np.mean(np.abs(y_wpd) ** 2)))

    w0_wpd = w_wpd[:M]
    wp_wpd = w_wpd[M:]
    srr_wpd, snr_wpd, tot_wpd = eval_components(
        w_wpd.conj() @ Y_bar,
        w0_wpd.conj() @ direct,
        w0_wpd.conj() @ rev + wp_wpd.conj() @ (direct_past + rev_past),
        w0_wpd.conj() @ noise + wp_wpd.conj() @ noise_past,
    )

    # Plot grouped bar chart of gains over raw input (stagger close bar labels cleanly -> 0 overlap)
    _style_data_ax(ax_r)
    metrics = [
        _t(norm, "去混响\n$\\Delta$SRR", "Dereverb\n$\\Delta$SRR"),
        _t(norm, "降噪\n$\\Delta$SNR", "Denoise\n$\\Delta$SNR"),
        _t(norm, "综合\n$\\Delta$SINRR", "Combined\n$\\Delta$SINRR"),
    ]
    x_pos = np.arange(len(metrics)) * 1.15
    w_bar = 0.21

    gains_wpe = [srr_wpe - srr0, snr_wpe - snr0, tot_wpe - tot0]
    gains_mv = [srr_mv - srr0, snr_mv - snr0, tot_mv - tot0]
    gains_cas = [srr_cas - srr0, snr_cas - snr0, tot_cas - tot0]
    gains_wpd = [srr_wpd - srr0, snr_wpd - snr0, tot_wpd - tot0]

    series = [
        (gains_wpe, PURPLE, _t(norm, "仅 WPE", "WPE only"), -1.5, 0.6),
        (gains_mv, BLUE, _t(norm, "仅 MVDR", "MVDR only"), -0.5, 0.6),
        (gains_cas, AMBER, _t(norm, "级联 WPE→MVDR", "WPE $\\to$ MVDR"), 0.5, 0.6),
        (gains_wpd, GREEN, _t(norm, "联合 WPD", "Joint WPD"), 1.5, 0.6),
    ]
    for vals, col, lbl, offset, extra_dy in series:
        bars = ax_r.bar(x_pos + offset * w_bar, vals, width=w_bar * 0.88, color=col, edgecolor=INK, linewidth=0.65, label=lbl, zorder=3)
        for b, v in zip(bars, vals):
            y_txt = v + extra_dy if v >= 0 else v - 0.8
            ax_r.text(
                b.get_x() + b.get_width() / 2.0,
                y_txt,
                f"{v:+.1f}",
                ha="center",
                va="bottom" if v >= 0 else "top",
                fontsize=9.6,
                color=INK,
                fontweight="semibold" if col == GREEN else "normal",
                rotation=90,
            )

    ax_r.axhline(0.0, color=CHARCOAL, lw=0.9, zorder=2)
    y_max = max(max(gains_wpe), max(gains_mv), max(gains_cas), max(gains_wpd))
    y_min = min(min(gains_wpe), min(gains_mv), min(gains_cas), min(gains_wpd), 0.0)
    ax_r.set_xticks(x_pos)
    ax_r.set_xticklabels(metrics, fontsize=9.8)
    ax_r.set_ylim(y_min - 4.8, y_max + 7.2)
    ax_r.tick_params(axis="y", labelsize=9.6)
    ax_r.set_ylabel(_t(norm, "相对原始参考麦增益 (dB)", "Gain over raw ref mic (dB)"), fontsize=10.0)
    ax_r.set_title(_t(norm, "4 麦混响含噪仿真增益对比", "4-Mic Reverb + Noise Gain"), fontsize=10.8, pad=8)
    plot_style.place_top_legend(ax_r, ncol=2, fontsize=9.6, columnspacing=0.8, handlelength=1.4, pad_title=1.08)
    plot_style.add_panel_label(ax_r, "b", x=-0.16, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "联合去混响与波束形成：级联 WPE→MVDR 与单步联合 WPD",
            r"Joint Dereverberation & Beamforming: Cascaded WPE $\to$ MVDR vs WPD",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig151: AuxIVA, ILRMA, and OverIVA core mechanisms triptych
# ===========================================================================
def fig151_auxiva_ilrma_overiva_models(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.0, 5.85))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.04], wspace=0.10)
    axes = [fig.add_subplot(gs[0, i]) for i in range(3)]
    fig.subplots_adjust(left=0.015, right=0.985, top=0.84, bottom=0.03)

    for ax in axes:
        _setup_canvas_ax(ax, (0.0, 10.0), (0.0, 10.0))
        ax.add_patch(
            FancyBboxPatch(
                (0.18, 0.18),
                9.64,
                9.60,
                boxstyle="round,pad=0.0,rounding_size=0.20",
                facecolor=AXES_BG,
                edgecolor=BORDER,
                linewidth=1.05,
                zorder=0,
            )
        )

    # ---- (a) AuxIVA: Spherical cross-frequency envelope coupling ----
    ax0 = axes[0]
    plot_style.add_panel_label(ax0, "a", x=0.02, y=1.02)
    ax0.set_title(_t(norm, "AuxIVA：跨频包络耦合", "AuxIVA: Cross-Freq Coupling"), fontsize=10.6, fontweight="semibold", color=BLUE, pad=8)

    ax0.text(2.45, 9.05, _t(norm, "逐频 ICA\n频带置换乱", "Bin ICA\nPermuted"), ha="center", va="center", fontsize=9.8, color=RED, fontweight="semibold")
    ica_colors = [BLUE, RED, RED, BLUE, RED]
    for i, c_bin in enumerate(ica_colors):
        yb = 5.05 + i * 0.68
        ax0.add_patch(FancyBboxPatch((1.25, yb), 2.35, 0.48, boxstyle="round,pad=0.0,rounding_size=0.08", fc=plot_style.COLOR_TO_TINT[c_bin], ec=c_bin, lw=1.1, zorder=2))
        ax0.text(2.42, yb + 0.24, f"$k_{i+1}$", ha="center", va="center", fontsize=9.8, color=c_bin, fontweight="semibold")

    ax0.text(6.95, 9.05, _t(norm, "AuxIVA\n全频一致锁", "AuxIVA\nLocked bins"), ha="center", va="center", fontsize=9.8, color=GREEN, fontweight="semibold")
    for i in range(5):
        yb = 5.05 + i * 0.68
        ax0.add_patch(FancyBboxPatch((5.55, yb), 2.35, 0.48, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.1, zorder=2))
        ax0.text(6.72, yb + 0.24, f"$k_{i+1}$", ha="center", va="center", fontsize=9.8, color=BLUE, fontweight="semibold")

    ax0.plot([8.42, 8.42], [5.29, 8.01], color=GREEN, lw=2.4, zorder=4)
    for i in range(5):
        yb = 5.29 + i * 0.68
        ax0.plot([7.95, 8.42], [yb, yb], color=GREEN, lw=1.2, zorder=4)
    ax0.text(9.08, 6.65, "$r_c[\\ell]$", ha="center", va="center", fontsize=10.0, color=GREEN, fontweight="semibold", rotation=90)

    _arrow(ax0, (3.78, 6.65), (5.38, 6.65), color=GREEN, lw=1.5, ms=10.0)

    _auto_card(
        ax0,
        5.0,
        3.25,
        _t(
            norm,
            "球对称超高斯先验\n$r_c[\\ell] = (\\sum_k |y_c[k,\\ell]|^2)^{1/2}$\n跨频共用同源宽带包络",
            "Spherical prior\n$r_c[\\ell] = (\\sum_k |y_c[k,\\ell]|^2)^{1/2}$\nShared broadband envelope",
        ),
        min_w=8.85,
        min_h=2.25,
        max_w=9.20,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.8,
        linespacing=1.60,
        pad_px=(5.5, 5.5),
    )
    ax0.text(
        5.0,
        1.15,
        _t(norm, "优势：自然消除频带置换\n局限：同步开口时易混淆", "Pro: removes permutation\nLimit: simultaneous onsets"),
        ha="center",
        va="center",
        fontsize=9.8,
        color=MUTED,
        linespacing=1.28,
    )

    # ---- (b) ILRMA: Low-rank NMF spectral modeling ----
    ax1 = axes[1]
    plot_style.add_panel_label(ax1, "b", x=0.02, y=1.02)
    ax1.set_title(_t(norm, "ILRMA：低秩 NMF 音色建模", "ILRMA: Low-Rank NMF Model"), fontsize=10.6, fontweight="semibold", color=AMBER, pad=8)

    ax1.add_patch(Rectangle((0.65, 5.75), 2.55, 2.50, fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=2))
    for yi in [6.25, 6.95, 7.65]:
        ax1.plot([0.85, 3.00], [yi, yi], color=BLUE, lw=1.3, alpha=0.55, zorder=3)
    ax1.text(1.92, 8.70, "$\\mathbf{P}_c \\in \\mathbb{R}_+^{F\\times T}$", ha="center", va="center", fontsize=9.8, color=BLUE, fontweight="semibold")
    ax1.text(1.92, 5.25, _t(norm, "源 $c$ 功率谱", "Source $c$"), ha="center", va="center", fontsize=9.8, color=MUTED)

    ax1.text(3.68, 7.00, "$\\approx$", ha="center", va="center", fontsize=12.5, color=INK)

    ax1.add_patch(Rectangle((4.18, 5.75), 1.25, 2.50, fc=TINT_AMBER, ec=AMBER, lw=1.3, zorder=2))
    ax1.plot([4.80, 4.80], [5.75, 8.25], color=AMBER, lw=0.9, ls="--", zorder=3)
    ax1.text(4.80, 8.70, "$\\mathbf{T}_c$", ha="center", va="center", fontsize=9.8, color=AMBER, fontweight="semibold")
    ax1.text(4.80, 5.25, "$F\\times R$", ha="center", va="center", fontsize=9.8, color=AMBER)

    ax1.text(5.85, 7.00, "$\\times$", ha="center", va="center", fontsize=11.5, color=INK)

    ax1.add_patch(Rectangle((6.30, 6.45), 3.05, 1.10, fc=TINT_GREEN, ec=GREEN, lw=1.3, zorder=2))
    ax1.plot([6.30, 9.35], [7.00, 7.00], color=GREEN, lw=0.9, ls="--", zorder=3)
    ax1.text(7.82, 8.02, "$\\mathbf{H}_c$", ha="center", va="center", fontsize=9.8, color=GREEN, fontweight="semibold")
    ax1.text(7.82, 5.98, "$R\\times T$", ha="center", va="center", fontsize=9.8, color=GREEN)

    _auto_card(
        ax1,
        5.0,
        3.25,
        _t(
            norm,
            "低秩谱方差模型\n$\\lambda_c[k,\\ell] = [\\mathbf{T}_c \\mathbf{H}_c]_{k,\\ell}$\n谐波基 $\\mathbf{T}_c$ 区分音色",
            "Low-rank spectral model\n$\\lambda_c[k,\\ell] = [\\mathbf{T}_c \\mathbf{H}_c]_{k,\\ell}$\nBases $\\mathbf{T}_c$ split timbres",
        ),
        min_w=8.85,
        min_h=2.05,
        max_w=9.20,
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=9.8,
        linespacing=1.28,
        pad_px=(5.5, 5.0),
    )
    ax1.text(
        5.0,
        1.15,
        _t(norm, "优势：破解同步开口重叠\n前提：确定性 $M=K$ 混合", "Pro: simultaneous onsets\nNeeds: determined $M=K$"),
        ha="center",
        va="center",
        fontsize=9.8,
        color=MUTED,
        linespacing=1.28,
    )

    # ---- (c) OverIVA: Overdetermined background subspace & projection ----
    ax2 = axes[2]
    plot_style.add_panel_label(ax2, "c", x=0.02, y=1.02)
    ax2.set_title(_t(norm, "OverIVA：超定背景子空间", "OverIVA: Background Subspace"), fontsize=10.6, fontweight="semibold", color=PURPLE, pad=8)

    ax2.text(3.35, 9.05, _t(norm, "超定阵 $\\mathbf{W}[k]$ ($M>K$)", "$\\mathbf{W}[k]$ ($M>K$)"), ha="center", va="center", fontsize=9.8, color=INK, fontweight="semibold")

    p_wt, _ = _auto_card(
        ax2,
        3.35,
        7.82,
        _t(norm, "目标块 $\\mathbf{W}_{\\mathrm{tar}}[k]$", "Target $\\mathbf{W}_{\\mathrm{tar}}[k]$"),
        min_w=4.80,
        min_h=1.20,
        max_w=5.15,
        fc=TINT_BLUE,
        ec=BLUE,
        tc=BLUE,
        fontsize=9.8,
        fontweight="semibold",
        pad_px=(4.5, 4.0),
    )
    p_jf, _ = _auto_card(
        ax2,
        2.02,
        6.10,
        "$\\mathbf{J}[k]$",
        min_w=2.10,
        min_h=1.30,
        max_w=2.35,
        fc=TINT_PURPLE,
        ec=PURPLE,
        tc=PURPLE,
        fontsize=9.8,
        fontweight="semibold",
        pad_px=(4.0, 4.0),
    )
    p_id, _ = _auto_card(
        ax2,
        4.55,
        6.10,
        "$-\\mathbf{I}_{M-K}$",
        min_w=2.45,
        min_h=1.30,
        max_w=2.70,
        fc=TINT_NEUTRAL,
        ec=CHARCOAL,
        tc=CHARCOAL,
        ls="--",
        fontsize=9.8,
        fontweight="semibold",
        pad_px=(4.0, 4.0),
    )

    p_ot, _ = _auto_card(
        ax2,
        8.25,
        7.82,
        _t(norm, "$K$ 目标\nIVA 更新", "$K$ targets\nIVA step"),
        min_w=2.45,
        min_h=1.30,
        max_w=2.75,
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=9.8,
        pad_px=(4.5, 4.0),
    )
    p_ob, _ = _auto_card(
        ax2,
        8.25,
        6.10,
        _t(norm, "$M-K$ 背景\n闭式投影", "$M-K$ bg\nClosed\nform"),
        min_w=2.45,
        min_h=1.35,
        max_w=2.85,
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=9.8,
        pad_px=(4.5, 4.0),
    )
    bwt = _patch_bounds(p_wt)
    bid = _patch_bounds(p_id)
    bot = _patch_bounds(p_ot)
    bob = _patch_bounds(p_ob)
    _arrow(ax2, (bwt[2] + 0.04, 7.82), (bot[0] - 0.04, 7.82), color=BLUE, lw=1.45, ms=9.5)
    _arrow(ax2, (bid[2] + 0.04, 6.10), (bob[0] - 0.04, 6.10), color=PURPLE, lw=1.35, ms=9.5)

    _auto_card(
        ax2,
        5.0,
        3.25,
        _t(
            norm,
            "背景子空间降维\n仅 $K$ 目标做非高斯迭代\n复杂度 $O(M^3)\\to O(K^2M)$",
            "Background projection\nIVA on $K$ targets only\n$O(M^3)\\to O(K^2M)$ ops",
        ),
        min_w=8.85,
        min_h=2.05,
        max_w=9.20,
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=9.8,
        linespacing=1.28,
        pad_px=(5.5, 5.0),
    )
    ax2.text(
        5.0,
        1.15,
        _t(norm, "适用：麦克风数 $M>K$\n吸收弥散混响与环境噪", "Best for: $M>K$ arrays\nAbsorbs diffuse noise"),
        ha="center",
        va="center",
        fontsize=9.8,
        color=MUTED,
        linespacing=1.28,
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "三大统计盲源分离核心机理：AuxIVA、ILRMA 与 OverIVA",
            "Three Statistical Blind Source Separation Models: AuxIVA, ILRMA & OverIVA",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig152: Full-rank MNMF vs FastMNMF joint diagonalization & complexity
# ===========================================================================
def fig152_fastmnmf_joint_diag(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.65))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.16, 0.94], wspace=0.24)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Matrix structure reduction diagram ----
    fig.subplots_adjust(left=0.03, right=0.98, top=0.75, bottom=0.11)
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.set_title(
        _t(norm, "满秩 MNMF 到 FastMNMF 联合对角化降维", "Full-Rank MNMF to FastMNMF Joint Diag."),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.02, y=1.04)

    def draw_matrix_grid(
        ax: plt.Axes,
        x0: float,
        y0: float,
        size: float,
        n_dim: int,
        color: str,
        *,
        diag_only: bool = False,
        label: str = "",
    ) -> None:
        cell = size / n_dim
        for r in range(n_dim):
            for c in range(n_dim):
                cx = x0 + c * cell
                cy = y0 + (n_dim - 1 - r) * cell
                if diag_only:
                    fc = color if r == c else "#FFFFFF"
                    alpha = 0.88 if r == c else 1.0
                else:
                    fc = color
                    alpha = 0.88 if r == c else 0.30
                ax.add_patch(
                    Rectangle((cx, cy), cell, cell, facecolor=fc, edgecolor=BORDER, linewidth=0.75, alpha=alpha, zorder=3)
                )
        ax.add_patch(Rectangle((x0, y0), size, size, fill=False, edgecolor=color, linewidth=1.35, zorder=4))
        if label:
            ax.text(x0 + size / 2.0, y0 - 0.28, label, ha="center", va="top", fontsize=9.6, color=color, fontweight="semibold")

    # Top half: Full-Rank MNMF (N5: G_n[k] in C^{M x M})
    ax_l.add_patch(
        FancyBboxPatch(
            (0.15, 5.55),
            9.70,
            4.10,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_RED,
            edgecolor=RED,
            linewidth=1.15,
            alpha=0.28,
            zorder=0,
        )
    )
    ax_l.text(
        0.42,
        9.28,
        _t(norm, "满秩 MNMF：每频每源满秩协方差 $\\mathbf{G}_c[k]\\in\\mathbb{C}^{M\\times M}$", "Full-Rank MNMF: Dense $\\mathbf{G}_c[k]\\in\\mathbb{C}^{M\\times M}$"),
        ha="left",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=RED,
    )
    src_cols = [BLUE, GREEN, AMBER]
    for idx_s, col in enumerate(src_cols):
        draw_matrix_grid(ax_l, 0.55 + idx_s * 2.05, 6.70, 1.42, 4, col, diag_only=False, label=f"$\\mathbf{{G}}_{idx_s+1}[k]$")

    _auto_card(
        ax_l,
        8.25,
        7.35,
        _t(
            norm,
            "逐 $(k,\\ell)$ 求逆\n$O(KFTM^3)$\n参数 $KFM^2$",
            "Per-$(k,\\ell)$ inv.\n$O(KFTM^3)$\nParam $KFM^2$",
        ),
        min_w=2.45,
        min_h=2.00,
        max_w=2.85,
        fc="#FFFFFF",
        ec=RED,
        fontsize=9.6,
        pad_px=(5.5, 4.5),
    )

    _arrow(ax_l, (1.10, 5.48), (1.10, 4.52), color=PURPLE, lw=2.2, ms=13.0, zorder=5)
    ax_l.text(
        1.45,
        5.00,
        _t(
            norm,
            "共享 $\\mathbf{Q}[k]$：$\\mathbf{Q}[k]\\mathbf{G}_c[k]\\mathbf{Q}^H[k]=\\mathrm{diag}(\\vec{g}_c[k])$",
            "Shared $\\mathbf{Q}[k]$: $\\mathbf{Q}[k]\\mathbf{G}_c[k]\\mathbf{Q}^H[k]=\\mathrm{diag}(\\vec{g}_c[k])$",
        ),
        ha="left",
        va="center",
        fontsize=9.6,
        color=PURPLE,
        fontweight="semibold",
    )

    # Bottom half: FastMNMF
    ax_l.add_patch(
        FancyBboxPatch(
            (0.15, 0.25),
            9.70,
            4.20,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.25,
            alpha=0.28,
            zorder=0,
        )
    )
    ax_l.text(
        0.42,
        4.08,
        _t(norm, "FastMNMF：共享 $\\mathbf{Q}[k]$ + 对角向量 $\\vec{g}_c[k]\\in\\mathbb{R}_+^M$", "FastMNMF: Shared $\\mathbf{Q}[k]$ + Diagonal $\\vec{g}_c[k]\\in\\mathbb{R}_+^M$"),
        ha="left",
        va="center",
        fontsize=9.6,
        fontweight="semibold",
        color=GREEN,
    )

    draw_matrix_grid(ax_l, 0.48, 1.55, 1.38, 4, PURPLE, diag_only=False, label="$\\mathbf{Q}[k]$")
    ax_l.text(2.20, 2.25, "$\\Rightarrow$", ha="center", va="center", fontsize=12.0, color=PURPLE, fontweight="semibold")

    for idx_s, col in enumerate(src_cols):
        draw_matrix_grid(ax_l, 2.60 + idx_s * 1.56, 1.62, 1.24, 4, col, diag_only=True, label=f"$\\mathrm{{diag}}(\\vec{{g}}_{idx_s+1})$")

    _auto_card(
        ax_l,
        8.58,
        2.22,
        _t(
            norm,
            "逐元素除法\n免 $M^3$ 求逆\n快 10～100×",
            "Elementwise\nNo $M^3$ inv.\n10–100× fast",
        ),
        min_w=2.10,
        min_h=2.00,
        max_w=2.45,
        fc="#FFFFFF",
        ec=GREEN,
        fontsize=9.6,
        pad_px=(5.0, 4.5),
    )

    # ---- (b) Complexity & speedup scaling vs microphone count M ----
    _style_data_ax(ax_r)
    Ms = np.arange(2, 17)
    N_src = 3.0
    ops_mnmf = 2.0 * N_src * (Ms ** 3)
    ops_fast = (Ms ** 2) + 2.0 * N_src * Ms + (Ms ** 3) / 40.0

    ax_r.plot(Ms, ops_mnmf, color=RED, lw=2.3, ls="--", marker="s", ms=4.8, label=_t(norm, "满秩 MNMF: $O(KM^3)$", "Full MNMF: $O(KM^3)$"))
    ax_r.plot(Ms, ops_fast, color=GREEN, lw=2.4, ls="-", marker="o", ms=5.0, label=_t(norm, "FastMNMF: $O(M^2+KM)$", "FastMNMF: $O(M^2+KM)$"))
    ax_r.fill_between(Ms, ops_fast, ops_mnmf, color=TINT_GREEN, alpha=0.45, zorder=1)

    for m_mark, x_txt, y_txt in [(8, 4.6, 8500.0), (16, 10.2, 2200.0)]:
        idx = int(m_mark - 2)
        spd = ops_mnmf[idx] / ops_fast[idx]
        ax_r.vlines(m_mark, ops_fast[idx], ops_mnmf[idx], colors=BLUE, linewidth=1.4, ls=":", zorder=4)
        ax_r.annotate(
            _t(norm, f"$M={m_mark}$: 省 {spd:.0f}×", f"$M={m_mark}$: {spd:.0f}× less"),
            xy=(m_mark, np.sqrt(ops_fast[idx] * ops_mnmf[idx])),
            xytext=(x_txt, y_txt),
            fontsize=9.6,
            color=BLUE,
            fontweight="semibold",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.24", fc=TINT_BLUE, ec=BLUE, lw=0.95, alpha=0.96),
            arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.15, shrinkB=4),
            zorder=6,
        )

    ax_r.set_yscale("log")
    ax_r.set_xlim(1.6, 16.5)
    ax_r.set_ylim(8.0, 50000.0)
    ax_r.set_xticks([2, 4, 6, 8, 10, 12, 14, 16])
    ax_r.tick_params(labelsize=9.6)
    ax_r.set_xlabel(_t(norm, "麦克风阵元数 $M$ ($K=3$ 声源)", "Microphone count $M$ ($K=3$)"), fontsize=10.0)
    ax_r.set_ylabel(_t(norm, "每时频格相对计算量 (对数)", "Relative ops / TF bin (log)"), fontsize=9.8)
    ax_r.set_title(_t(norm, "阵元规模扩展下的复杂度阶数对比", "Complexity Scaling with $M$"), fontsize=10.8, pad=8)
    plot_style.place_top_legend(ax_r, ncol=1, fontsize=9.6, pad_title=1.06)
    plot_style.add_panel_label(ax_r, "b", x=-0.16, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "从 MNMF 到 FastMNMF：共享联合对角化降维与计算复杂度飞跃",
            "From MNMF to FastMNMF: Joint Diagonalization & Complexity Reduction",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig153: cACGMM unit-sphere clustering & GSS diarization boundary error
# ===========================================================================
def fig153_cacgmm_sphere_gss_error(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.96, 1.14], wspace=0.18)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) cACGMM normalization onto complex unit sphere ----
    fig.subplots_adjust(left=0.025, right=0.985, top=0.84, bottom=0.04)
    _setup_canvas_ax(ax_l, (-1.68, 1.68), (-1.92, 1.56))
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.set_anchor("N")
    ax_l.set_title(
        _t(norm, "cACGMM 单位球面归一化方向聚类", "cACGMM Unit-Sphere Clustering"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.02, y=1.04)

    ax_l.plot([-1.48, 1.48], [0.0, 0.0], color=BORDER, lw=0.85, zorder=1)
    ax_l.plot([0.0, 0.0], [-1.22, 1.25], color=BORDER, lw=0.85, zorder=1)
    ax_l.add_patch(Circle((0.0, 0.0), 1.0, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.4, ls="--", alpha=0.45, zorder=1))

    rng = np.random.default_rng(153)
    ang_a = np.deg2rad(38.0 + rng.normal(0.0, 7.5, 14))
    rad_a = rng.uniform(0.32, 1.48, 14)
    ang_b = np.deg2rad(142.0 + rng.normal(0.0, 7.5, 14))
    rad_b = rng.uniform(0.32, 1.48, 14)
    ang_n = np.deg2rad(rng.uniform(-155.0, -25.0, 10))
    rad_n = rng.uniform(0.45, 1.25, 10)

    for angs, rads, col in [(ang_a, rad_a, BLUE), (ang_b, rad_b, GREEN)]:
        ax_l.scatter(rads * np.cos(angs), rads * np.sin(angs), s=28, facecolors="none", edgecolors=col, linewidths=1.1, alpha=0.65, zorder=3)
        ax_l.scatter(np.cos(angs), np.sin(angs), s=38, color=col, edgecolors=INK, linewidths=0.5, zorder=5)
        for a_i, r_i in zip(angs[::2], rads[::2]):
            _arrow(ax_l, (r_i * np.cos(a_i), r_i * np.sin(a_i)), (1.02 * np.cos(a_i), 1.02 * np.sin(a_i)), color=col, lw=0.85, ms=6.5, zorder=4)

    ax_l.scatter(np.cos(ang_n), np.sin(ang_n), s=28, color=MUTED, alpha=0.75, marker="x", zorder=4)

    ax_l.add_patch(Arc((0.0, 0.0), 2.0, 2.0, angle=0, theta1=20, theta2=56, color=BLUE, lw=3.8, alpha=0.55, zorder=4))
    ax_l.add_patch(Arc((0.0, 0.0), 2.0, 2.0, angle=0, theta1=124, theta2=160, color=GREEN, lw=3.8, alpha=0.55, zorder=4))

    ax_l.text(1.12, 1.12, _t(norm, "说话人 A\n方向簇", "Speaker A\ncluster"), ha="center", va="center", fontsize=9.6, color=BLUE, fontweight="semibold", bbox=dict(boxstyle="round,pad=0.22", fc=TINT_BLUE, ec=BLUE, lw=0.9, alpha=0.96), zorder=6)
    ax_l.text(-1.12, 1.12, _t(norm, "说话人 B\n方向簇", "Speaker B\ncluster"), ha="center", va="center", fontsize=9.6, color=GREEN, fontweight="semibold", bbox=dict(boxstyle="round,pad=0.22", fc=TINT_GREEN, ec=GREEN, lw=0.9, alpha=0.96), zorder=6)
    ax_l.text(
        0.0,
        -0.58,
        _t(norm, "扩散噪声（各向同性）", "Diffuse noise (isotropic)"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=MUTED,
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.95),
        zorder=6,
    )

    _auto_card(
        ax_l,
        0.0,
        -1.52,
        _t(
            norm,
            "径向投影 $\\vec{z}[k,\\ell]=\\vec{y}[k,\\ell]/\\|\\vec{y}[k,\\ell]\\|_2$\n完全消除语音强弱幅度波动",
            "Radial norm $\\vec{z}[k,\\ell]=\\vec{y}[k,\\ell]/\\|\\vec{y}[k,\\ell]\\|_2$\nInvariant to speech loudness",
        ),
        min_w=3.20,
        min_h=0.64,
        max_w=3.32,
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=9.6,
        lw=1.0,
        pad_px=(6.5, 5.0),
    )

    # ---- (b) GSS diarization boundary error -> crosstalk failure ----
    _setup_canvas_ax(ax_r, (0.0, 10.0), (0.0, 9.85))
    ax_r.set_title(
        _t(norm, "GSS 引导分离：日志边界漏标串台反例", "GSS Failure: Diarization Miss $\\to$ Crosstalk"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_r, "b", x=-0.02, y=1.04)

    def tx(sec: float) -> float:
        return 1.90 + (sec / 8.0) * 7.80

    # Background vertical timestamp guide lines as LineCollection (zorder=0 behind opaque track cards)
    grid_segs = [[(tx(sec), 2.55), (tx(sec), 8.95)] for sec in [0, 2, 3, 4.2, 5, 8]]
    ax_r.add_collection(
        LineCollection(grid_segs, colors=GRID, linewidths=0.85, linestyles=":", zorder=0)
    )

    # Missed-onset window shaded gently behind tracks (no edgecolor/alpha<=0.35 -> clean Gate A)
    ax_r.add_patch(
        Rectangle((tx(3.0), 2.55), tx(4.2) - tx(3.0), 6.20, fc=TINT_RED, ec="none", lw=0.0, alpha=0.35, zorder=1)
    )
    # Dashed red border lines for missed window using LineCollection
    mw_x0, mw_x1 = tx(3.0), tx(4.2)
    mw_segs = [[(mw_x0, 2.55), (mw_x0, 8.75)], [(mw_x1, 2.55), (mw_x1, 8.75)]]
    ax_r.add_collection(
        LineCollection(mw_segs, colors=RED, linewidths=1.15, linestyles="--", zorder=2)
    )
    ax_r.text(
        0.5 * (tx(3.0) + tx(4.2)),
        9.18,
        _t(norm, "漏标区间 (3.0～4.2 s)", "Missed (3.0–4.2 s)"),
        ha="center",
        va="center",
        fontsize=9.6,
        color=RED,
        fontweight="semibold",
    )

    # Track 1: True speaker activity
    y_t1 = 7.90
    ax_r.text(1.72, y_t1, _t(norm, "真实\n发声", "Ground\ntruth"), ha="right", va="center", fontsize=9.6, fontweight="semibold", color=INK)
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t1 + 0.08), tx(4.8) - tx(0.4), 0.56, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t1 + 0.36, _t(norm, "说话人 A", "Spk A"), ha="center", va="center", fontsize=9.6, color=BLUE, fontweight="semibold", zorder=4)
    ax_r.add_patch(FancyBboxPatch((tx(3.0), y_t1 - 0.62), tx(7.6) - tx(3.0), 0.56, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.8), y_t1 - 0.34, _t(norm, "说话人 B (3.0 s 起)", "Spk B (from 3.0 s)"), ha="center", va="center", fontsize=9.6, color=GREEN, fontweight="semibold", zorder=4)

    # Track 2: Faulty diarization prior
    y_t2 = 5.75
    ax_r.text(1.72, y_t2, _t(norm, "日志门控\n(漏标)", "Activity\n(err)"), ha="right", va="center", fontsize=9.6, fontweight="semibold", color=RED)
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t2 + 0.08), tx(4.8) - tx(0.4), 0.56, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t2 + 0.36, "$a_A(t)=1$", ha="center", va="center", fontsize=9.6, color=BLUE, fontweight="semibold", zorder=4)
    ax_r.add_patch(Rectangle((tx(3.0), y_t2 - 0.62), tx(4.2) - tx(3.0), 0.56, fc="#FFFFFF", ec=RED, lw=1.3, ls="--", hatch="///", zorder=3))
    ax_r.text(
        0.5 * (tx(3.0) + tx(4.2)),
        y_t2 - 0.34,
        "$a_B=0$",
        ha="center",
        va="center",
        fontsize=9.6,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.10", fc=PAPER_BG, ec="none", alpha=0.98),
        zorder=6,
    )
    ax_r.add_patch(FancyBboxPatch((tx(4.2), y_t2 - 0.62), tx(7.6) - tx(4.2), 0.56, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.9), y_t2 - 0.34, "$a_B(t)=1$", ha="center", va="center", fontsize=9.6, color=GREEN, fontweight="semibold", zorder=4)

    # Track 3: Resulting GSS Output
    y_t3 = 3.55
    ax_r.text(1.72, y_t3, _t(norm, "GSS\n输出", "GSS\noutput"), ha="right", va="center", fontsize=9.6, fontweight="semibold", color=INK)
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t3 + 0.12), tx(2.98) - tx(0.4), 0.58, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t3 + 0.41, _t(norm, "A 干净", "A clean"), ha="center", va="center", fontsize=9.6, color=BLUE, zorder=4)
    ax_r.add_patch(FancyBboxPatch((tx(3.0), y_t3 + 0.12), tx(4.2) - tx(3.0), 0.58, boxstyle="round,pad=0.0,rounding_size=0.06", fc=RED, ec=INK, lw=1.0, alpha=0.88, zorder=4))
    ax_r.text(0.5 * (tx(3.0) + tx(4.2)), y_t3 + 0.41, _t(norm, "B→A", "B$\\to$A"), ha="center", va="center", fontsize=9.6, color="#FFFFFF", fontweight="semibold", zorder=5)
    ax_r.add_patch(FancyBboxPatch((tx(4.22), y_t3 + 0.12), tx(4.8) - tx(4.22), 0.58, boxstyle="round,pad=0.0,rounding_size=0.06", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))

    ax_r.add_patch(Rectangle((tx(3.0), y_t3 - 0.64), tx(4.2) - tx(3.0), 0.58, fc="#FFFFFF", ec=RED, lw=1.2, ls=":", zorder=3))
    ax_r.text(0.5 * (tx(3.0) + tx(4.2)), y_t3 - 0.35, _t(norm, "截断", "Cut"), ha="center", va="center", fontsize=9.6, color=RED, fontweight="semibold", zorder=5)
    ax_r.add_patch(FancyBboxPatch((tx(4.2), y_t3 - 0.64), tx(7.6) - tx(4.2), 0.58, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.9), y_t3 - 0.35, _t(norm, "B 通道正常", "Ch B normal"), ha="center", va="center", fontsize=9.6, color=GREEN, zorder=4)

    # Time axis bar
    ax_r.plot([tx(0.0), tx(8.0)], [2.55, 2.55], color=CHARCOAL, lw=1.0, zorder=3)
    for sec in [0, 2, 4, 6, 8]:
        ax_r.plot([tx(sec), tx(sec)], [2.44, 2.55], color=CHARCOAL, lw=1.0)
        ax_r.text(tx(sec), 2.24, f"{sec} s", ha="center", va="top", fontsize=9.6, color=MUTED)

    _auto_card(
        ax_r,
        5.0,
        0.92,
        _t(
            norm,
            "机理：硬门控 $a_B=0$ 令 B 掩码归零，B 语音串入 A。\n对策：日志边界外扩 $\\pm 1$～$2\\,\\mathrm{s}$ 或留软先验下限。",
            "Cause: hard $a_B=0$ zeroes B's mask, leaking B into A.\nFix: pad boundaries $\\pm 1$–$2\\,\\mathrm{s}$ or keep a soft floor.",
        ),
        min_w=9.55,
        min_h=1.40,
        max_w=9.85,
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=9.6,
        lw=1.0,
        pad_px=(6.5, 5.0),
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "空间聚类与引导分离：cACGMM 球面归一化与 GSS 边界错配反例",
            "Spatial Clustering & Guided Separation: cACGMM Sphere & GSS Boundary Error",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# fig154: SI-SDR orthogonal projection & scale / silent-segment trap
# ===========================================================================
def fig154_sisdr_orthogonal_projection(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (8.9, 5.55))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1.02], wspace=0.24)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) SI-SDR orthogonal projection geometry ----
    fig.subplots_adjust(left=0.03, right=0.98, top=0.75, bottom=0.11)
    _setup_canvas_ax(ax_l, (-0.3, 10.6), (-0.7, 9.0))
    ax_l.set_title(
        _t(norm, "SI-SDR 信号空间正交投影几何", "SI-SDR Orthogonal Projection Geometry"),
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
        pad=10,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.02, y=1.04)

    ox, oy = 0.65, 3.05
    ax_l.plot([ox, 9.85], [oy, oy], color=BORDER, lw=1.2, ls="--", zorder=1)
    sx = 4.55
    _arrow(ax_l, (ox, oy), (sx, oy), color=BLUE, lw=2.6, ms=13.0, zorder=4)
    ax_l.text(0.5 * (ox + sx), oy - 0.55, _t(norm, "目标 $\\vec{s}$", "Target $\\vec{s}$"), ha="center", va="top", fontsize=9.8, color=BLUE, fontweight="semibold")

    px = 6.35
    _arrow(ax_l, (ox, oy + 0.05), (px, oy + 0.05), color=GREEN, lw=3.0, ms=13.0, zorder=5)
    ax_l.text(
        5.55,
        oy - 0.55,
        "$\\vec{s}_{\\mathrm{tar}} = \\alpha\\vec{s}$",
        ha="left",
        va="top",
        fontsize=9.8,
        color=GREEN,
        fontweight="semibold",
    )

    hx, hy = px, 6.20
    _arrow(ax_l, (ox, oy), (hx, hy), color=CHARCOAL, lw=2.5, ms=13.0, zorder=5)
    ax_l.text(
        3.25,
        5.10,
        _t(norm, "估计 $\\hat{\\vec{s}}$", "Est. $\\hat{\\vec{s}}$"),
        ha="right",
        va="bottom",
        fontsize=9.8,
        color=CHARCOAL,
        fontweight="semibold",
    )

    # Scaled estimate c * s_hat further right so drop-line stays far right of orthogonal error text
    scale_c = 1.48
    cx_end = ox + scale_c * (hx - ox)
    cy_end = oy + scale_c * (hy - oy)
    ax_l.plot([hx, cx_end], [hy, cy_end], color=MUTED, lw=1.5, ls="--", zorder=3)
    ax_l.scatter([cx_end], [cy_end], s=38, color=MUTED, zorder=4)
    ax_l.plot([cx_end, cx_end], [oy, cy_end], color=MUTED, lw=1.0, ls=":", zorder=2)
    ax_l.text(
        cx_end - 0.05,
        cy_end + 0.30,
        _t(norm, "缩放 $c\\hat{\\vec{s}}$ (同 $\\phi$)", "Scaled $c\\hat{\\vec{s}}$ (same $\\phi$)"),
        ha="right",
        va="bottom",
        fontsize=9.6,
        color=MUTED,
    )

    # Orthogonal error vector & label placed cleanly between px and cx_end (zero intersection with drop-line)
    _arrow(ax_l, (px, oy), (hx, hy), color=RED, lw=2.3, ms=12.0, zorder=6)
    ax_l.text(
        px + 0.22,
        0.5 * (oy + hy) - 0.15,
        _t(norm, "正交误差\n$\\vec{e}=\\hat{\\vec{s}}-\\alpha\\vec{s}$", "Orth. error\n$\\vec{e}=\\hat{\\vec{s}}-\\alpha\\vec{s}$"),
        ha="left",
        va="center",
        fontsize=9.6,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.92),
        zorder=7,
    )

    sq = 0.34
    ax_l.plot([px - sq, px - sq, px], [oy, oy + sq, oy + sq], color=RED, lw=1.25, zorder=6)

    ang_deg = np.rad2deg(np.arctan2(hy - oy, hx - ox))
    ax_l.add_patch(Arc((ox, oy), 2.1, 2.1, angle=0.0, theta1=0.0, theta2=ang_deg, color=AMBER, lw=1.8, zorder=4))
    ax_l.text(ox + 1.38, oy + 0.38, "$\\phi$", ha="center", va="center", fontsize=10.2, color=AMBER, fontweight="semibold")

    _auto_card(
        ax_l,
        5.15,
        0.68,
        _t(
            norm,
            "$\\alpha = \\frac{\\langle\\hat{\\vec{s}},\\vec{s}\\rangle}{\\|\\vec{s}\\|^2},\\; \\mathrm{SI\\text{-}SDR} = 10\\log_{10}(\\cot^2\\phi)$\n任意正数增益 $c\\hat{\\vec{s}}$ 均保持夹角 $\\phi$ 不变",
            "$\\alpha = \\frac{\\langle\\hat{\\vec{s}},\\vec{s}\\rangle}{\\|\\vec{s}\\|^2},\\; \\mathrm{SI\\text{-}SDR} = 10\\log_{10}(\\cot^2\\phi)$\nAny positive gain $c\\hat{\\vec{s}}$ preserves angle $\\phi$",
        ),
        min_w=10.1,
        min_h=1.95,
        max_w=10.5,
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=9.6,
        lw=1.0,
        pad_px=(6.5, 5.0),
    )

    # ---- (b) Raw SDR collapse under gain scaling vs constant SI-SDR + silence trap ----
    _style_data_ax(ax_r)
    gain_db = np.linspace(-18.0, 10.0, 320)
    g = 10.0 ** (gain_db / 20.0)
    true_snr_db = 15.0
    noise_pow = 10.0 ** (-true_snr_db / 10.0)

    sdr_raw = 10.0 * np.log10(1.0 / np.maximum((g - 1.0) ** 2 + (g ** 2) * noise_pow, 1e-12))
    sisdr_const = np.full_like(gain_db, true_snr_db)

    ax_r.axvline(0.0, color=BORDER, lw=1.1, ls=":", zorder=1)
    ax_r.plot(gain_db, sisdr_const, color=GREEN, lw=2.5, ls="-", label=_t(norm, "SI-SDR（恒定 15 dB，尺度不变）", "SI-SDR (15 dB, gain-invariant)"), zorder=5)
    ax_r.plot(gain_db, sdr_raw, color=RED, lw=2.2, ls="--", label=_t(norm, "未对齐 SDR（增益偏移即暴跌）", "Raw SDR (collapses on gain)"), zorder=4)
    ax_r.fill_between(gain_db, sdr_raw, sisdr_const, color=TINT_RED, alpha=0.35, zorder=1)

    idx_6 = int(np.argmin(np.abs(gain_db - 6.0)))
    ax_r.scatter([6.0], [sdr_raw[idx_6]], s=60, color=RED, edgecolors=INK, zorder=6)
    ax_r.annotate(
        _t(norm, "仅放大 2× (+6 dB)\nSDR 跌至 %.1f dB" % sdr_raw[idx_6], "2× gain (+6 dB)\nSDR drops to %.1f dB" % sdr_raw[idx_6]),
        xy=(6.0, float(sdr_raw[idx_6])),
        xytext=(-16.8, 8.8),
        fontsize=9.6,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_RED, ec=RED, lw=0.95, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.15, connectionstyle="arc3,rad=0.18", shrinkB=5),
        zorder=7,
    )

    ax_r.text(
        -17.2,
        -13.2,
        _t(
            norm,
            "静音陷阱：$\\|\\vec{s}\\|\\to 0$ 时投影退化\n无定义，静音帧须改测残余噪平",
            "Silence trap: $\\|\\vec{s}\\|\\to 0$ makes $0/0$\nundefined; measure noise floor instead",
        ),
        ha="left",
        va="bottom",
        fontsize=9.6,
        color=INK,
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_AMBER, ec=AMBER, lw=1.05, alpha=0.96),
        zorder=7,
    )

    ax_r.set_xlim(-18.0, 10.0)
    ax_r.set_ylim(-14.5, 20.5)
    ax_r.tick_params(labelsize=9.6)
    ax_r.set_xlabel(_t(norm, "输出缩放增益 $20\\log_{10} g$ (dB)", "Output scaling gain $20\\log_{10} g$ (dB)"), fontsize=10.0)
    ax_r.set_ylabel(_t(norm, "评测分数 (dB)", "Metric score (dB)"), fontsize=10.0)
    ax_r.set_title(_t(norm, "纯增益偏移对比与静音段陷阱", "Gain Offset & Silence-Axis Trap"), fontsize=10.8, pad=8)
    plot_style.place_top_legend(ax_r, ncol=1, fontsize=9.6, pad_title=1.06)
    plot_style.add_panel_label(ax_r, "b", x=-0.16, y=1.18)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "尺度不变信噪比 (SI-SDR)：正交投影机理、增益鲁棒性与静音陷阱",
            "Scale-Invariant SDR (SI-SDR): Projection Geometry, Gain Robustness & Silence Trap",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# Registry, strict self-check, and CLI entry point
# ===========================================================================
FIGURE_BUILDERS: list[tuple[str, Callable[..., plt.Figure]]] = [
    ("fig141_root_music_esprit_geometry.png", fig141_root_music_esprit_geometry),
    ("fig142_dpd_reverb_aic_mdl.png", fig142_dpd_reverb_aic_mdl),
    ("fig143_sparse_gridless_seld_accdoa.png", fig143_sparse_gridless_seld_accdoa),
    ("fig144_resolution_threshold_crlb.png", fig144_resolution_threshold_crlb),
    ("fig145_dma_patterns_eq_cost.png", fig145_dma_patterns_eq_cost),
    ("fig146_sdw_mwf_decomposition.png", fig146_sdw_mwf_decomposition),
    ("fig147_amp_clipping_smartpa_tap.png", fig147_amp_clipping_smartpa_tap),
    ("fig148_pbfdkf_step_reconvergence.png", fig148_pbfdkf_step_reconvergence),
    ("fig149_rir_wpe_delay_taps.png", fig149_rir_wpe_delay_taps),
    ("fig150_wpe_mvdr_vs_wpd.png", fig150_wpe_mvdr_vs_wpd),
    ("fig151_auxiva_ilrma_overiva_models.png", fig151_auxiva_ilrma_overiva_models),
    ("fig152_fastmnmf_joint_diag.png", fig152_fastmnmf_joint_diag),
    ("fig153_cacgmm_sphere_gss_error.png", fig153_cacgmm_sphere_gss_error),
    ("fig154_sisdr_orthogonal_projection.png", fig154_sisdr_orthogonal_projection),
]

# Continuous heatmap figure uses lossless RGB; all other 13 use 256-color indexed PNG
QUANTIZE_MAP: dict[str, bool] = {
    "fig142_dpd_reverb_aic_mdl.png": False,
}


def check_en_purity(fig: plt.Figure) -> list[str]:
    """Verify zero CJK / fullwidth characters across all visible text artists."""
    violations: list[str] = []
    for artist in fig.findobj(mtext.Text, include_self=True):
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if not txt or not txt.strip():
            continue
        if _EN_FORBIDDEN_RE.search(txt):
            violations.append(" ".join(txt.split()))
    return violations


def build_all(
    lang: str = "both",
    *,
    out_dir_zh: Path | None = None,
    out_dir_en: Path | None = None,
    dpi: int = plot_style.DEFAULT_DPI,
    only: str | None = None,
    strict_checks: bool = True,
) -> list[Path]:
    """Render, verify, and save all Part 2 bilingual figures."""
    req = lang.strip().lower()
    if req == "both":
        langs = ("zh", "en")
    elif req in ("zh", "en"):
        langs = (req,)
    else:
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh', 'en', or 'both'.")

    dir_zh = Path(out_dir_zh) if out_dir_zh is not None else ROOT / "figures"
    dir_en = Path(out_dir_en) if out_dir_en is not None else ROOT / "figures_en"

    script_path = Path(__file__).resolve()
    saved_paths: list[Path] = []
    failures: list[str] = []

    for cur_lang in langs:
        target_dir = dir_zh if cur_lang == "zh" else dir_en
        target_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n[pedagogy_figures_part2] Building lang={cur_lang} -> {target_dir}")

        for filename, builder in FIGURE_BUILDERS:
            if only and only not in filename:
                continue
            fig = builder(lang=cur_lang)
            issues = plot_style.check_figure_text_collisions(fig, strict_gates=True)
            en_bad = check_en_purity(fig) if cur_lang == "en" else []

            quantize = QUANTIZE_MAP.get(filename, True)
            metadata = plot_style.build_figure_metadata(
                SOURCE_SCRIPT_REL,
                filename,
                source_script_path=script_path,
                extra={"Language": cur_lang},
            )
            dest = target_dir / filename
            plot_style.save_book_figure(
                fig,
                dest,
                dpi=dpi,
                quantize=quantize,
                metadata=metadata,
                facecolor=PAPER_BG,
                close=True,
            )
            size_kib = dest.stat().st_size / 1024.0
            mode_tag = "P-256" if quantize else "RGB  "
            status = "OK" if (not issues and not en_bad) else f"WARN(col={len(issues)}, cjk={len(en_bad)})"
            print(f"  [{cur_lang}] {filename:42s} {size_kib:6.1f} KiB  {mode_tag}  {status}")
            if issues:
                for iss in issues:
                    msg = f"{cur_lang}/{filename}: {iss['detail']}"
                    print(f"       -> {msg}")
                    failures.append(msg)
            if en_bad:
                for bad in en_bad:
                    msg = f"{cur_lang}/{filename}: EN CJK/fullwidth residual: {bad!r}"
                    print(f"       -> {msg}")
                    failures.append(msg)
            saved_paths.append(dest)

    if strict_checks and failures:
        raise RuntimeError(
            f"{len(failures)} verification issue(s) found across generated figures:\n"
            + "\n".join(f"  - {m}" for m in failures)
        )
    return saved_paths


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Phase 3 pedagogy figures Part 2 (fig141–fig154).")
    parser.add_argument("--lang", choices=("zh", "en", "both"), default="both", help="Language(s) to generate.")
    parser.add_argument("--only", default=None, help="Optional filename substring filter.")
    parser.add_argument("--dpi", type=int, default=plot_style.DEFAULT_DPI, help="Output DPI (default 150).")
    parser.add_argument("--no-strict", action="store_true", help="Report issues without non-zero exit.")
    args = parser.parse_args(argv)
    build_all(lang=args.lang, dpi=args.dpi, only=args.only, strict_checks=not args.no_strict)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
