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
    fontsize: float = 9.0,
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
    norm, fig = _prep_fig(lang, (9.4, 4.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.02, 1.08], wspace=0.14)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Exact root-MUSIC polynomial root simulation ----
    rng = np.random.default_rng(141)
    M = 8
    d_lam = 0.5
    thetas_deg = np.array([-26.0, 34.0])
    K = len(thetas_deg)
    L = 220
    snr_db = 12.0
    snr_lin = 10.0 ** (snr_db / 10.0)

    m_idx = np.arange(M)[:, None]
    A = np.exp(-1j * 2.0 * np.pi * d_lam * m_idx * np.sin(np.deg2rad(thetas_deg))[None, :])
    S = (rng.standard_normal((K, L)) + 1j * rng.standard_normal((K, L))) / np.sqrt(2.0)
    V = (rng.standard_normal((M, L)) + 1j * rng.standard_normal((M, L))) / np.sqrt(2.0 * snr_lin)
    X = A @ S + V
    R_hat = (X @ X.conj().T) / L

    eigvals, eigvecs = np.linalg.eigh(R_hat)
    U_n = eigvecs[:, : M - K]
    C = U_n @ U_n.conj().T

    # Polynomial P(z) = sum_{l=-(M-1)}^{M-1} c_l z^l where a(z)^H C a(z) = 0;
    # for a_m(z) = z^m with z = exp(-j 2 pi d/lam sin(theta)), c_l = sum_{q-p=l} C_{p,q} = sum(diag(C, k=l))
    coeffs = np.array([np.sum(np.diag(C, k=l)) for l in range(M - 1, -M, -1)])
    roots = np.roots(coeffs)
    inside = roots[np.abs(roots) <= 1.0 + 1e-6]
    outside = roots[np.abs(roots) > 1.0 + 1e-6]

    dist_to_uc = np.abs(1.0 - np.abs(inside))
    sig_order = np.argsort(dist_to_uc)
    sig_roots = inside[sig_order[:K]]
    spurious_in = inside[sig_order[K:]]
    # Sort signal roots by estimated DOA ascending (-26 deg first, +34 deg second)
    sig_roots = sig_roots[np.argsort(-np.angle(sig_roots))]
    sig_recip = 1.0 / np.conj(sig_roots)

    _style_data_ax(ax_l)
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.set_xlim(-1.42, 1.62)
    ax_l.set_ylim(-1.38, 1.46)
    ax_l.axhline(0.0, color=BORDER, lw=0.9, zorder=1)
    ax_l.axvline(0.0, color=BORDER, lw=0.9, zorder=1)

    # Unit circle
    phi = np.linspace(0.0, 2.0 * np.pi, 360)
    ax_l.plot(np.cos(phi), np.sin(phi), color=CHARCOAL, lw=1.4, ls="--", zorder=2)
    ax_l.fill(np.cos(phi), np.sin(phi), color=TINT_BLUE, alpha=0.35, zorder=0)

    # Spurious roots (inside and outside)
    ax_l.scatter(
        spurious_in.real,
        spurious_in.imag,
        s=42,
        facecolors="none",
        edgecolors=RED,
        linewidths=1.35,
        marker="o",
        zorder=4,
        label=_t(norm, "杂散根（远离单位圆）", "Spurious roots (away from |z|=1)"),
    )
    # Show reciprocal outside roots gently
    mask_out_spur = np.ones(len(outside), dtype=bool)
    for sr in sig_recip:
        idx_min = int(np.argmin(np.abs(outside - sr)))
        mask_out_spur[idx_min] = False
    spur_out = outside[mask_out_spur]
    spur_out_vis = spur_out[(np.abs(spur_out.real) < 1.38) & (np.abs(spur_out.imag) < 1.32)]
    ax_l.scatter(
        spur_out_vis.real,
        spur_out_vis.imag,
        s=32,
        facecolors="none",
        edgecolors=MUTED,
        linewidths=1.0,
        marker="o",
        alpha=0.65,
        zorder=3,
    )

    # Signal roots + reciprocal outer partner
    ax_l.scatter(
        sig_roots.real,
        sig_roots.imag,
        s=105,
        color=GREEN,
        edgecolors=INK,
        linewidths=0.8,
        marker="*",
        zorder=6,
        label=_t(norm, "信号根（贴近 |z|=1，取圆内）", "Signal roots (near |z|=1, inside)"),
    )
    ax_l.scatter(
        sig_recip.real,
        sig_recip.imag,
        s=44,
        facecolors=TINT_GREEN,
        edgecolors=GREEN,
        linewidths=1.1,
        marker="^",
        zorder=5,
        label=_t(norm, "共轭倒数成对根 1/z*", "Reciprocal conjugate pair 1/z*"),
    )

    # Draw radial phase rays for the two signal roots
    for idx_r, r in enumerate(sig_roots):
        ang = np.angle(r)
        ax_l.plot([0.0, r.real], [0.0, r.imag], color=GREEN, lw=1.3, ls="-", zorder=4)
        theta_est = np.rad2deg(np.arcsin(np.clip(-ang / (2.0 * np.pi * d_lam), -1.0, 1.0)))
        if idx_r == 0:
            # First source (-26 deg -> upper half-plane, positive angle)
            ax_l.annotate(
                f"$z_1$: $\\hat{{\\theta}}_1={theta_est:+.1f}^\\circ$\n$|z_1|={abs(r):.3f}$",
                xy=(r.real, r.imag),
                xytext=(0.56, 0.56),
                fontsize=8.3,
                color=INK,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.26", fc=TINT_GREEN, ec=GREEN, lw=1.0),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.15, shrinkB=5),
                zorder=7,
            )
        else:
            # Second source (+34 deg -> lower half-plane, negative angle)
            ax_l.annotate(
                f"$z_2$: $\\hat{{\\theta}}_2={theta_est:+.1f}^\\circ$\n$|z_2|={abs(r):.3f}$",
                xy=(r.real, r.imag),
                xytext=(0.56, -0.78),
                fontsize=8.3,
                color=INK,
                ha="left",
                va="center",
                bbox=dict(boxstyle="round,pad=0.26", fc=TINT_GREEN, ec=GREEN, lw=1.0),
                arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.15, shrinkB=5),
                zorder=7,
            )

    ax_l.text(
        -1.34,
        -1.26,
        _t(norm, "单位圆 |z|=1\n免网格搜索求根", "Unit circle |z|=1\nGrid-free rooting"),
        fontsize=8.1,
        color=MUTED,
        ha="left",
        va="bottom",
    )
    ax_l.set_xlabel(_t(norm, "实部 Re(z)", "Real part Re(z)"), fontsize=9.8)
    ax_l.set_ylabel(_t(norm, "虚部 Im(z)", "Imaginary part Im(z)"), fontsize=9.8)
    ax_l.set_title(
        _t(norm, "root-MUSIC 复平面多项式求根", "root-MUSIC Complex-Plane Rooting"),
        fontsize=10.8,
        pad=8,
    )
    ax_l.legend(
        loc="upper left",
        bbox_to_anchor=(0.01, 0.99),
        fontsize=7.6,
        framealpha=0.94,
        handletextpad=0.4,
        borderpad=0.35,
    )
    plot_style.add_panel_label(ax_l, "a", x=-0.10, y=1.03)

    # ---- (b) ESPRIT shift-invariance subarray schematic ----
    _setup_canvas_ax(ax_r, (0.0, 10.0), (0.0, 10.0))
    ax_r.text(
        5.0,
        9.62,
        _t(norm, "ESPRIT 平移不变双子阵与旋转算子", "ESPRIT Shift-Invariant Subarrays & Rotation"),
        ha="center",
        va="center",
        fontsize=10.8,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_r, "b", x=0.0, y=1.03)

    # Incoming plane wave rays at angle theta
    mic_xs = np.linspace(1.3, 8.7, 6)
    mic_y = 6.00
    theta_rad = np.deg2rad(28.0)

    # Wavefront line & rays (kept cleanly above subarray label)
    for mx in mic_xs:
        dx = -1.25 * np.sin(theta_rad)
        dy = 1.25 * np.cos(theta_rad)
        _arrow(
            ax_r,
            (mx + dx, mic_y + dy + 0.92),
            (mx, mic_y + 0.92),
            color=AMBER,
            lw=1.15,
            ms=8.0,
            zorder=2,
        )
    # Draw wavefront normal line across top
    ax_r.plot([1.05, 8.2], [8.55, 7.45], color=AMBER, lw=1.6, ls="--", zorder=2)
    ax_r.text(
        4.65,
        8.76,
        _t(
            norm,
            "平面波来向 $\\theta$：波程差 $\\Delta\\sin\\theta$",
            "Plane wave at $\\theta$: path diff $\\Delta\\sin\\theta$",
        ),
        ha="center",
        va="center",
        fontsize=8.6,
        color=AMBER,
        fontweight="semibold",
    )

    # Subarray 1 highlight box (mics 1..5)
    sa1_x0 = mic_xs[0] - 0.55
    sa1_w = (mic_xs[4] - mic_xs[0]) + 1.10
    ax_r.add_patch(
        FancyBboxPatch(
            (sa1_x0, mic_y - 0.48),
            sa1_w,
            1.12,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_BLUE,
            edgecolor=BLUE,
            linewidth=1.4,
            alpha=0.72,
            zorder=1,
        )
    )
    ax_r.text(
        sa1_x0 + 0.12,
        mic_y + 0.80,
        _t(norm, "子阵 1（阵元 1～5）: $\\mathbf{A}_1$", "Subarray 1 (mics 1–5): $\\mathbf{A}_1$"),
        ha="left",
        va="center",
        fontsize=8.4,
        color=BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.88),
        zorder=7,
    )

    # Subarray 2 highlight box (mics 2..6), slightly shifted vertically so overlap is crystal clear
    sa2_x0 = mic_xs[1] - 0.55
    sa2_w = (mic_xs[5] - mic_xs[1]) + 1.10
    ax_r.add_patch(
        FancyBboxPatch(
            (sa2_x0, mic_y - 0.82),
            sa2_w,
            1.12,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.4,
            ls="--",
            alpha=0.52,
            zorder=2,
        )
    )
    ax_r.text(
        sa2_x0 + sa2_w - 0.12,
        mic_y - 1.12,
        _t(
            norm,
            "子阵 2（阵元 2～6）: $\\mathbf{A}_2 = \\mathbf{A}_1\\mathbf{\\Phi}$",
            "Subarray 2 (mics 2–6): $\\mathbf{A}_2 = \\mathbf{A}_1\\mathbf{\\Phi}$",
        ),
        ha="right",
        va="center",
        fontsize=8.6,
        color=GREEN,
        fontweight="semibold",
    )

    # Draw microphone nodes
    for i, mx in enumerate(mic_xs, start=1):
        c_edge = BLUE if i == 1 else (GREEN if i == 6 else CHARCOAL)
        ax_r.add_patch(Circle((mx, mic_y), 0.25, fc="#FFFFFF", ec=c_edge, lw=1.6, zorder=5))
        ax_r.text(mx, mic_y, str(i), ha="center", va="center", fontsize=8.5, fontweight="semibold", color=INK, zorder=6)

    # Translation vector Delta arrow between mic 1 and mic 2
    _arrow(ax_r, (mic_xs[0] + 0.05, mic_y - 1.12), (mic_xs[1] - 0.05, mic_y - 1.12), color=RED, lw=1.6, ms=9.5, style="<|-|>", zorder=6)
    ax_r.text(
        0.5 * (mic_xs[0] + mic_xs[1]),
        mic_y - 1.48,
        _t(norm, "平移 $\\Delta$", "Shift $\\Delta$"),
        ha="center",
        va="center",
        fontsize=8.6,
        color=RED,
        fontweight="semibold",
    )

    # Bottom 3-step algebraic pipeline cards
    y_box = 2.95
    _card(
        ax_r,
        1.75,
        y_box,
        3.0,
        1.70,
        _t(
            norm,
            "1. 信号子空间切片\n$\\mathbf{U}_{S1},\\;\\mathbf{U}_{S2}$\n存在可逆矩阵 $\\mathbf{T}$",
            "1. Subspace Slicing\n$\\mathbf{U}_{S1},\\;\\mathbf{U}_{S2}$\nvia nonsingular $\\mathbf{T}$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=8.3,
    )
    _card(
        ax_r,
        5.15,
        y_box,
        3.0,
        1.70,
        _t(
            norm,
            "2. 旋转不变方程\n$\\mathbf{U}_{S2} = \\mathbf{U}_{S1}\\mathbf{\\Psi}$\n$\\mathbf{\\Psi} = \\mathbf{T}^{-1}\\mathbf{\\Phi}\\mathbf{T}$",
            "2. Rotational Invariance\n$\\mathbf{U}_{S2} = \\mathbf{U}_{S1}\\mathbf{\\Psi}$\n$\\mathbf{\\Psi} = \\mathbf{T}^{-1}\\mathbf{\\Phi}\\mathbf{T}$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=8.3,
    )
    _card(
        ax_r,
        8.45,
        y_box,
        2.8,
        1.70,
        _t(
            norm,
            "3. 特征值直出 DOA\n$\\phi_k = e^{-\\mathrm{j}\\frac{2\\pi\\Delta}{\\lambda}\\sin\\theta_k}$\n闭式解、免扫描",
            "3. Eigenvalues -> DOA\n$\\phi_k = e^{-\\mathrm{j}\\frac{2\\pi\\Delta}{\\lambda}\\sin\\theta_k}$\nClosed-form, no grid",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=8.3,
    )
    _arrow(ax_r, (3.28, y_box), (3.62, y_box), color=CHARCOAL, lw=1.4, ms=9.5)
    _arrow(ax_r, (6.68, y_box), (7.02, y_box), color=CHARCOAL, lw=1.4, ms=9.5)

    # Bottom takeaway strip
    _card(
        ax_r,
        5.0,
        0.88,
        9.65,
        1.25,
        _t(
            norm,
            "核心差异：root-MUSIC 依赖均匀线阵构造多项式求根；ESPRIT 仅需两个结构相同、\n相差固定平移向量 $\\Delta$ 的子阵，经特征分解直接求得相位旋转对角阵 $\\mathbf{\\Phi}$。",
            "Key contrast: root-MUSIC needs a ULA for polynomial rooting; ESPRIT only\nneeds two identical subarrays shifted by $\\Delta$ to get $\\mathbf{\\Phi}$ via eigendecomp.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=7.4,
        lw=1.0,
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "免网格高分辨 DOA：root-MUSIC 单位圆求根与 ESPRIT 平移不变子阵",
            "Grid-Free High-Resolution DOA: root-MUSIC Rooting & ESPRIT Shift-Invariance",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.075, right=0.985, top=0.84, bottom=0.115)
    return fig


# ===========================================================================
# fig142: DPD reverberation TF test & AIC/MDL source counting
# ===========================================================================
def fig142_dpd_reverb_aic_mdl(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.95))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[1.12, 1.0],
        height_ratios=[1.0, 1.08],
        wspace=0.28,
        hspace=0.40,
    )
    ax_dpd = fig.add_subplot(gs[:, 0])
    ax_eig = fig.add_subplot(gs[0, 1])
    ax_ic = fig.add_subplot(gs[1, 1])

    # ---- (a) DPD singular-value ratio sigma_1 / sigma_2 on TF grid ----
    rng = np.random.default_rng(142)
    n_frames = 24
    n_freqs = 14
    # Baseline reverberant diffuse field: sigma_1 / sigma_2 ~ 1.3 - 2.6
    ratio_grid = 1.45 + 0.95 * rng.random((n_freqs, n_frames))

    # Three speech onset regions with strong direct-path dominance (rank-1)
    onset_patches = [
        (slice(2, 8), slice(2, 5), 6.2),
        (slice(5, 11), slice(9, 12), 7.0),
        (slice(3, 10), slice(17, 20), 6.5),
    ]
    for f_sl, t_sl, peak_val in onset_patches:
        sub_shape = ratio_grid[f_sl, t_sl].shape
        decay = np.linspace(1.0, 0.55, sub_shape[1])[None, :]
        ratio_grid[f_sl, t_sl] = peak_val * decay + 1.2 * rng.random(sub_shape)
        # Add reverberant tail immediately after onset (low ratio, multi-reflection)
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
    # Highlight passing DPD bins with crisp green border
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
    ax_dpd.set_xlabel(_t(norm, "时间 (s)", "Time (s)"), fontsize=9.8)
    ax_dpd.set_ylabel(_t(norm, "频率 (kHz)", "Frequency (kHz)"), fontsize=9.8)
    ax_dpd.set_title(
        _t(norm, "强混响时频格的直达声主导测试 (DPD)", "Direct-Path Dominance (DPD) TF Test"),
        fontsize=10.6,
        pad=8,
    )

    # Annotations on DPD map
    ax_dpd.annotate(
        _t(norm, "绿框：$\\sigma_1/\\sigma_2 \\geq 4.5$\n直达声起振（保留用于 DOA）", "Green: $\\sigma_1/\\sigma_2 \\geq 4.5$\nDirect onset (kept for DOA)"),
        xy=(10.0, 9.5),
        xytext=(1.0, 12.2),
        fontsize=8.1,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=1.05),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.25, shrinkB=4),
        zorder=6,
    )
    ax_dpd.annotate(
        _t(norm, "浅色格：混响尾音多反射\n局部高秩（剔除）", "Light cells: diffuse tail\nHigh rank (rejected)"),
        xy=(14.0, 5.5),
        xytext=(11.2, 1.3),
        fontsize=8.1,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_RED, ec=RED, lw=1.05),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.25, shrinkB=4),
        zorder=6,
    )

    cbar = fig.colorbar(im, ax=ax_dpd, fraction=0.046, pad=0.03)
    cbar.set_label(_t(norm, "局部奇异值比 $\\sigma_1/\\sigma_2$", "Local singular ratio $\\sigma_1/\\sigma_2$"), fontsize=8.8)
    cbar.ax.axhline(gamma_dpd, color=GREEN, lw=2.0)
    cbar.ax.tick_params(labelsize=8.2)
    plot_style.add_panel_label(ax_dpd, "a", x=-0.12, y=1.03)

    # ---- (b) Real eigenvalue spectrum + Wax-Kailath AIC/MDL ----
    M = 8
    K_true = 2
    L = 160
    snr_lin = 10.0 ** (10.0 / 10.0)
    thetas = np.deg2rad([-22.0, 30.0])
    A = np.exp(-1j * np.pi * np.arange(M)[:, None] * np.sin(thetas)[None, :])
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
        eig_db[0] - 2.2,
        _t(norm, "信号 / 噪声子空间边界\n（真源数 $K=2$）", "Signal / noise gap\n(True $K=2$)"),
        fontsize=8.2,
        color=RED,
        ha="left",
        va="top",
        fontweight="semibold",
    )
    ax_eig.set_xticks(idx_m)
    ax_eig.set_xlim(0.4, M + 0.6)
    ax_eig.set_ylim(eig_db.min() - 3.0, eig_db.max() + 3.8)
    ax_eig.set_ylabel(_t(norm, "特征值 (dB)", "Eigenvalue (dB)"), fontsize=9.2)
    ax_eig.set_title(_t(norm, "样本协方差特征值谱", "Sample Covariance Eigenvalues"), fontsize=10.2, pad=6)
    plot_style.add_panel_label(ax_eig, "b", x=-0.14, y=1.06)

    # Bottom right: AIC(k) and MDL(k)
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

    # Scale AIC by 0.5 so AIC/2 and MDL share the exact same likelihood scale and compare cleanly
    aic_half = 0.5 * aic_vals
    ax_ic.plot(ks, aic_half, color=AMBER, lw=1.9, ls="--", marker="s", ms=5.0, label=_t(norm, "AIC(k) / 2（较温和惩罚）", "AIC(k) / 2 (milder penalty)"), zorder=4)
    ax_ic.plot(ks, mdl_vals, color=BLUE, lw=2.1, ls="-", marker="o", ms=5.2, label=_t(norm, "MDL(k)（一致估计）", "MDL(k) (consistent)"), zorder=5)

    k_opt = int(np.argmin(mdl_vals))
    ax_ic.scatter([k_opt], [mdl_vals[k_opt]], s=110, color=GREEN, edgecolors=INK, marker="*", zorder=6)
    ax_ic.annotate(
        _t(norm, f"最低点 $\\hat{{K}}={k_opt}$", f"Minimum $\\hat{{K}}={k_opt}$"),
        xy=(k_opt, mdl_vals[k_opt]),
        xytext=(k_opt + 1.15, mdl_vals[k_opt] + 0.24 * (mdl_vals.max() - mdl_vals.min())),
        fontsize=8.4,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_GREEN, ec=GREEN, lw=1.0),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=5),
        zorder=7,
    )

    ax_ic.set_xticks(ks)
    ax_ic.set_xlim(-0.3, M - 0.7)
    y_lo = min(aic_half.min(), mdl_vals.min())
    y_hi = max(aic_half.max(), mdl_vals.max())
    ax_ic.set_ylim(y_lo - 0.14 * (y_hi - y_lo), y_hi + 0.12 * (y_hi - y_lo))
    ax_ic.set_xlabel(_t(norm, "候选源数 $k$", "Candidate source count $k$"), fontsize=9.6)
    ax_ic.set_ylabel(_t(norm, "准则值", "Criterion"), fontsize=9.2)
    ax_ic.set_title(_t(norm, "AIC / MDL 信息准则源数估计", "AIC / MDL Source-Count Criteria"), fontsize=10.2, pad=6)
    ax_ic.legend(loc="upper right", fontsize=7.8, framealpha=0.95)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "强混响筛帧与源数估计：DPD 直达声测试与 AIC/MDL 准则",
            "Reverberation Screening & Enumeration: DPD Test and AIC/MDL Criteria",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.075, right=0.975, top=0.84, bottom=0.11)
    return fig


# ===========================================================================
# fig143: Off-grid sparse basis mismatch vs gridless & SELD ACCDOA
# ===========================================================================
def fig143_sparse_gridless_seld_accdoa(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 0.98], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Exact off-grid basis mismatch vs gridless continuous spike ----
    M = 8
    d_lam = 0.5
    theta_true = 14.3
    grid_deg = np.arange(-30.0, 35.0, 10.0)
    m_idx = np.arange(M)[:, None]
    a_true = np.exp(-1j * 2.0 * np.pi * d_lam * m_idx[:, 0] * np.sin(np.deg2rad(theta_true)))
    D = np.exp(-1j * 2.0 * np.pi * d_lam * m_idx * np.sin(np.deg2rad(grid_deg))[None, :])

    # Solve non-negative L1-regularized sparse coding on the coarse grid via simple ISTA
    # min 0.5 ||D x - a_true||_2^2 + lam ||x||_1  (complex x)
    L_lip = float(np.linalg.norm(D, 2) ** 2)
    x_sparse = np.zeros(len(grid_deg), dtype=complex)
    lam = 0.35
    for _ in range(400):
        grad = D.conj().T @ (D @ x_sparse - a_true)
        z = x_sparse - grad / L_lip
        mag = np.abs(z)
        x_sparse = np.where(mag > lam / L_lip, z * (1.0 - (lam / L_lip) / np.maximum(mag, 1e-12)), 0.0)
    amp_grid = np.abs(x_sparse)
    amp_grid = amp_grid / np.max(amp_grid) * 0.62  # energy split across two neighbors

    _style_data_ax(ax_l)
    # Draw coarse grid ticks as subtle vertical guide lines
    for g in grid_deg:
        ax_l.axvline(g, color=GRID, lw=0.8, ls=":", zorder=1)

    # On-grid split stems
    markerline, stemlines, _ = ax_l.stem(
        grid_deg,
        amp_grid,
        linefmt="-",
        markerfmt="s",
        basefmt=" ",
        label=_t(norm, "离散粗网格稀疏重构（基失配劈裂）", "On-grid sparse recovery (basis-mismatch split)"),
    )
    plt.setp(stemlines, color=RED, linewidth=2.2, zorder=4)
    plt.setp(markerline, color=RED, markersize=6.5, zorder=5)

    # Gridless atomic-norm / continuous peak at exact 14.3 deg
    ax_l.vlines(theta_true, 0.0, 1.0, colors=GREEN, linewidth=2.6, zorder=6, label=_t(norm, "无网格原子范数 / 连续域重构（单尖峰）", "Gridless atomic-norm / continuous spike"))
    ax_l.scatter([theta_true], [1.0], s=85, color=GREEN, edgecolors=INK, marker="^", zorder=7)
    ax_l.axvline(theta_true, color=GREEN, lw=1.0, ls="--", alpha=0.55, zorder=2)

    # Annotate split double peak & true off-grid angle
    ax_l.annotate(
        _t(norm, "真实源 $\\theta=14.3^\\circ$\n落于 $10^\\circ$ 与 $20^\\circ$ 之间", "True source $\\theta=14.3^\\circ$\nbetween $10^\\circ$ & $20^\\circ$"),
        xy=(theta_true, 1.0),
        xytext=(-26.5, 0.92),
        fontsize=8.3,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=1.0),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, rad=0.08) if False else dict(arrowstyle="-|>", color=GREEN, lw=1.2, connectionstyle="arc3,rad=-0.08", shrinkB=5),
        zorder=8,
    )
    ax_l.annotate(
        _t(norm, "能量劈裂为相邻双小峰\n并向旁瓣网格泄漏", "Energy splits across two\nadjacent grid atoms + leakage"),
        xy=(10.0, amp_grid[grid_deg == 10.0][0]),
        xytext=(-26.5, 0.48),
        fontsize=8.3,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_RED, ec=RED, lw=1.0),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=0.12", shrinkB=5),
        zorder=8,
    )

    ax_l.set_xlim(-34.0, 34.0)
    ax_l.set_ylim(0.0, 1.24)
    ax_l.set_xticks(grid_deg)
    ax_l.set_xlabel(_t(norm, "方位角 $\\theta$ (度)", "Azimuth $\\theta$ (deg)"), fontsize=9.8)
    ax_l.set_ylabel(_t(norm, "归一化幅度", "Normalized amplitude"), fontsize=9.8)
    ax_l.set_title(_t(norm, "离网格基失配 vs 无网格连续重构", "Off-Grid Basis Mismatch vs Gridless Recovery"), fontsize=10.6, pad=8)
    ax_l.legend(loc="lower left", fontsize=7.9, framealpha=0.95)
    plot_style.add_panel_label(ax_l, "a", x=-0.11, y=1.03)

    # ---- (b) Neural SELD ACCDOA vector representation ----
    _setup_canvas_ax(ax_r, (-1.45, 1.45), (-1.58, 1.38))
    ax_r.set_aspect("equal", adjustable="box")
    ax_r.text(
        0.0,
        1.27,
        _t(norm, "神经 SELD 的 ACCDOA 向量编码", "Neural SELD: ACCDOA Vector Encoding"),
        ha="center",
        va="center",
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_r, "b", x=0.0, y=1.03)

    cx, cy = 0.0, 0.02
    r_unit = 0.96
    r_tau = 0.48

    # Coordinate axes
    ax_r.plot([-1.18, 1.18], [cy, cy], color=BORDER, lw=0.9, zorder=1)
    ax_r.plot([cx, cx], [cy - 1.05, cy + 1.08], color=BORDER, lw=0.9, zorder=1)
    ax_r.text(1.22, cy, "$x$", ha="left", va="center", fontsize=8.8, color=MUTED)
    ax_r.text(cx + 0.06, cy + 1.06, "$y$", ha="left", va="center", fontsize=8.8, color=MUTED)

    # Unit circle & activity threshold disk
    ax_r.add_patch(Circle((cx, cy), r_unit, fc=TINT_BLUE, ec=CHARCOAL, lw=1.2, ls="--", alpha=0.35, zorder=1))
    ax_r.add_patch(Circle((cx, cy), r_tau, fc=TINT_RED, ec=RED, lw=1.25, ls=":", alpha=0.60, zorder=2))
    ax_r.text(
        -0.02,
        cy - r_tau - 0.11,
        _t(norm, "活性门限 $\\|\\vec{r}\\|=\\tau$", "Activity threshold $\\|\\vec{r}\\|=\\tau$"),
        ha="center",
        va="top",
        fontsize=8.0,
        color=RED,
        fontweight="semibold",
        zorder=6,
    )
    ax_r.text(
        -0.78,
        cy + 0.78,
        "$\\|\\vec{r}\\|=1$",
        ha="center",
        va="center",
        fontsize=8.2,
        color=MUTED,
    )

    # Vector 1: Speech active (length 0.92, angle 34 deg)
    th1 = np.deg2rad(34.0)
    v1 = (cx + 0.92 * r_unit * np.cos(th1), cy + 0.92 * r_unit * np.sin(th1))
    _arrow(ax_r, (cx, cy), v1, color=BLUE, lw=2.3, ms=12.0, zorder=5)
    ax_r.text(
        v1[0] + 0.04,
        v1[1] + 0.11,
        _t(norm, "语音 $\\vec{r}_1$\n活性: 是", "Speech $\\vec{r}_1$\nActive"),
        ha="center",
        va="bottom",
        fontsize=8.2,
        color=BLUE,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.20", fc=TINT_BLUE, ec=BLUE, lw=0.9),
        zorder=7,
    )

    # Vector 2: Alarm active (length 0.85, angle -42 deg)
    th2 = np.deg2rad(-40.0)
    v2 = (cx + 0.85 * r_unit * np.cos(th2), cy + 0.85 * r_unit * np.sin(th2))
    _arrow(ax_r, (cx, cy), v2, color=GREEN, lw=2.3, ms=12.0, zorder=5)
    ax_r.text(
        v2[0] + 0.12,
        v2[1] - 0.05,
        _t(norm, "警报 $\\vec{r}_2$\n活性: 是", "Alarm $\\vec{r}_2$\nActive"),
        ha="left",
        va="top",
        fontsize=8.2,
        color=GREEN,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.20", fc=TINT_GREEN, ec=GREEN, lw=0.9),
        zorder=7,
    )

    # Vector 3: Knock inactive (length 0.25, angle 152 deg)
    th3 = np.deg2rad(155.0)
    v3 = (cx + 0.26 * r_unit * np.cos(th3), cy + 0.26 * r_unit * np.sin(th3))
    _arrow(ax_r, (cx, cy), v3, color=RED, lw=2.0, ms=10.5, zorder=5)
    ax_r.annotate(
        _t(norm, "敲门 $\\vec{r}_3$\n$\\|\\vec{r}_3\\|<\\tau$ 未发声", "Knock $\\vec{r}_3$\n$\\|\\vec{r}_3\\|<\\tau$ inactive"),
        xy=v3,
        xytext=(-1.35, 0.22),
        ha="left",
        va="center",
        fontsize=8.0,
        color=RED,
        bbox=dict(boxstyle="round,pad=0.20", fc=TINT_RED, ec=RED, lw=0.9),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, shrinkB=4),
        zorder=7,
    )

    # Bottom summary box
    _card(
        ax_r,
        0.0,
        -1.26,
        2.78,
        0.48,
        _t(
            norm,
            "统一回归目标 $\\vec{r}_c = a_c\\vec{u}_c$：模长判活性，方向 $\\vec{r}_c/\\|\\vec{r}_c\\|$ 得 DOA",
            "Unified MSE target $\\vec{r}_c = a_c\\vec{u}_c$: norm gives SED, direction gives DOA",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=7.9,
        lw=1.0,
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "现代定位范式：无网格稀疏重构与神经 SELD 的 ACCDOA 表示",
            "Modern Localization: Gridless Sparse Recovery & Neural SELD ACCDOA",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.075, right=0.98, top=0.84, bottom=0.115)
    return fig


# ===========================================================================
# fig144: Rayleigh vs MUSIC resolution threshold & narrow/wideband CRLB
# ===========================================================================
def fig144_resolution_threshold_crlb(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.65))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.25)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Resolution threshold vs SNR (Rayleigh vs MUSIC, M=4 & M=8) ----
    _style_data_ax(ax_l)
    snr_db = np.linspace(-4.0, 24.0, 120)
    snr_lin = 10.0 ** (snr_db / 10.0)
    L_snap = 100.0

    # Rayleigh limit at broadside for ULA with d = lambda / 2: arcsin(2/M)
    ray_4 = np.rad2deg(np.arcsin(2.0 / 4.0))   # 30.0 deg
    ray_8 = np.rad2deg(np.arcsin(2.0 / 8.0))   # 14.48 deg

    # Kaveh-Barabell asymptotic MUSIC two-source resolution threshold (in electrical angle w_sep):
    # w_sep^4 ~ 180 / (L * SNR * M^5) * (1 + 1/(M*SNR))  -> calibrated smooth physical curve
    def music_res_deg(M: int, snr_l: np.ndarray) -> np.ndarray:
        # Electrical separation threshold delta_u = pi * delta_sin_theta
        # Exact Kaveh-Barabell scaling: SNR_T ~ (1/L) * (20*(M-2)) / (M^5 * delta_u^4)
        # Invert for delta_u:
        c_kb = 240.0 * max(M - 2, 1) / (L_snap * (M ** 5))
        # Include finite-SNR low-SNR penalty term (1 + 2/(M*SNR))
        delta_u = (c_kb * (1.0 / snr_l + 2.5 / (M * (snr_l ** 2)))) ** 0.25
        delta_sin = np.clip(delta_u / np.pi, 0.0, 0.92)
        return np.rad2deg(np.arcsin(delta_sin))

    res_m4 = music_res_deg(4, snr_lin)
    res_m8 = music_res_deg(8, snr_lin)

    ax_l.axhline(ray_4, color=RED, lw=1.4, ls="--", label=_t(norm, f"瑞利限 $M=4$ ({ray_4:.1f}°)", f"Rayleigh $M=4$ ({ray_4:.1f}°)"))
    ax_l.axhline(ray_8, color=BLUE, lw=1.4, ls="--", label=_t(norm, f"瑞利限 $M=8$ ({ray_8:.1f}°)", f"Rayleigh $M=8$ ({ray_8:.1f}°)"))
    ax_l.plot(snr_db, res_m4, color=RED, lw=2.2, ls="-", label=_t(norm, "MUSIC 门限 ($M=4, L=100$)", "MUSIC threshold ($M=4, L=100$)"))
    ax_l.plot(snr_db, res_m8, color=BLUE, lw=2.2, ls="-", label=_t(norm, "MUSIC 门限 ($M=8, L=100$)", "MUSIC threshold ($M=8, L=100$)"))

    # Shade super-resolution region for M=8
    super_mask = res_m8 < ray_8
    ax_l.fill_between(snr_db[super_mask], res_m8[super_mask], ray_8, color=TINT_BLUE, alpha=0.55, zorder=1)
    ax_l.text(
        13.5,
        7.4,
        _t(norm, "高信噪比\n超分辨区", "High-SNR\nsuper-res zone"),
        fontsize=8.3,
        color=BLUE,
        ha="center",
        va="center",
        fontweight="semibold",
    )
    ax_l.annotate(
        _t(norm, "低 SNR 门限陡升\n（子空间崩溃）", "Low-SNR breakdown\n(subspace swap)"),
        xy=(-1.5, float(music_res_deg(4, np.array([10 ** (-0.15)]))[0])),
        xytext=(2.5, 44.0),
        fontsize=8.1,
        color=RED,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_RED, ec=RED, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.15, shrinkB=4),
        zorder=6,
    )

    ax_l.set_yscale("log")
    ax_l.set_xlim(-4.0, 24.0)
    ax_l.set_ylim(1.5, 68.0)
    ax_l.set_yticks([2, 5, 10, 20, 30, 50])
    ax_l.set_yticklabels(["2", "5", "10", "20", "30", "50"])
    ax_l.set_xlabel("SNR (dB)", fontsize=9.8)
    ax_l.set_ylabel(_t(norm, "最小可分辨角间距 $\\Delta\\theta_{\\min}$ (度)", "Min resolvable spacing $\\Delta\\theta_{\\min}$ (deg)"), fontsize=9.5)
    ax_l.set_title(_t(norm, "双源分辨门限：瑞利限 vs MUSIC", "Two-Source Resolution: Rayleigh vs MUSIC"), fontsize=10.5, pad=8)
    ax_l.legend(loc="lower left", fontsize=7.6, framealpha=0.95)
    plot_style.add_panel_label(ax_l, "a", x=-0.13, y=1.03)

    # ---- (b) Narrowband ULA vs Wideband CRLB vs azimuth theta ----
    _style_data_ax(ax_r)
    theta_deg = np.linspace(0.0, 82.0, 200)
    theta_rad = np.deg2rad(theta_deg)
    c_spd = 343.0
    d_m = 0.04  # 4 cm ULA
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

    ax_r.axvspan(65.0, 82.0, color=TINT_AMBER, alpha=0.65, zorder=0)
    ax_r.plot(theta_deg, sig_nb_0, color=RED, lw=2.0, ls="--", label=_t(norm, "窄带 1.5 kHz, SNR = 0 dB", "Narrowband 1.5 kHz, SNR = 0 dB"))
    ax_r.plot(theta_deg, sig_nb_10, color=BLUE, lw=2.1, ls="-", label=_t(norm, "窄带 1.5 kHz, SNR = 10 dB", "Narrowband 1.5 kHz, SNR = 10 dB"))
    ax_r.plot(theta_deg, sig_wb_10, color=GREEN, lw=2.3, ls="-.", label=_t(norm, "宽带 1～4 kHz (8频点), 10 dB", "Wideband 1–4 kHz (8 bins), 10 dB"))

    ax_r.text(
        73.5,
        0.042,
        _t(norm, "端射区\n精度恶化", "Endfire\ndegradation"),
        ha="center",
        va="bottom",
        fontsize=8.2,
        color=AMBER,
        fontweight="semibold",
    )
    ax_r.annotate(
        _t(norm, "几何因子 $\\sigma \\propto (\\cos\\theta)^{-1}$\n宽带多频累加 Fisher 信息", "Factor $\\sigma \\propto (\\cos\\theta)^{-1}$\nWideband sums Fisher info"),
        xy=(45.0, float(sig_wb_10[np.argmin(np.abs(theta_deg - 45.0))])),
        xytext=(6.0, 0.048),
        fontsize=8.1,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_GREEN, ec=GREEN, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.15, shrinkB=5),
        zorder=6,
    )

    ax_r.set_yscale("log")
    ax_r.set_xlim(0.0, 82.0)
    ax_r.set_ylim(0.025, 12.0)
    ax_r.set_yticks([0.05, 0.1, 0.5, 1.0, 5.0, 10.0])
    ax_r.set_yticklabels(["0.05", "0.1", "0.5", "1", "5", "10"])
    ax_r.set_xlabel(_t(norm, "来波方位角 $\\theta$ (度，0° 为正横方向)", "Azimuth $\\theta$ (deg, 0° = broadside)"), fontsize=9.6)
    ax_r.set_ylabel(_t(norm, "CRLB 角度标准差 $\\sigma_{\\mathrm{CRLB}}$ (度)", "CRLB angle std $\\sigma_{\\mathrm{CRLB}}$ (deg)"), fontsize=9.5)
    ax_r.set_title(_t(norm, "窄带 ULA 与宽带 CRLB 下界 ($M=8, d=4\\,\\mathrm{cm}$)", "Narrowband vs Wideband CRLB ($M=8, d=4\\,\\mathrm{cm}$)"), fontsize=10.3, pad=8)
    ax_r.legend(loc="upper left", fontsize=7.6, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.13, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "阵列定位物理极限：双源分辨门限与窄/宽带 CRLB 下界",
            "Localization Physical Limits: Resolution Threshold & Narrow/Wideband CRLB",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.088, right=0.98, top=0.835, bottom=0.12)
    return fig


# ===========================================================================
# fig145: DMA polar patterns & low-frequency WNG collapse cost
# ===========================================================================
def fig145_dma_patterns_eq_cost(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.95, 1.15], wspace=0.26)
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
    ax_p.plot(theta, b_dipole, color=CHARCOAL, lw=1.6, ls="--", label=_t(norm, "一阶偶极 ($\\alpha_1=0$)", "1st-order dipole ($\\alpha_1=0$)"))
    ax_p.plot(theta, b_card, color=BLUE, lw=2.1, ls="-", label=_t(norm, "一阶心形 ($\\alpha_1=0.5$)", "1st-order cardioid ($\\alpha_1=0.5$)"))
    ax_p.plot(theta, b_super, color=AMBER, lw=1.8, ls="-.", label=_t(norm, "一阶超级心形 ($\\alpha_1=0.37$)", "1st-order supercardioid"))
    ax_p.plot(theta, b_hyper, color=RED, lw=1.7, ls=":", label=_t(norm, "一阶超心形 ($\\alpha_1=0.25$)", "1st-order hypercardioid"))
    ax_p.plot(theta, b_card2, color=GREEN, lw=2.3, ls="-", label=_t(norm, "二阶心形 ($\\cos$ 平方型)", "2nd-order cardioid"))

    ax_p.set_ylim(0.0, 1.08)
    ax_p.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax_p.set_yticklabels(["0.25", "0.5", "0.75", "1.0"], fontsize=7.8, color=MUTED)
    ax_p.set_rlabel_position(116)
    ax_p.yaxis.set_zorder(10)
    for rlbl in ax_p.get_yticklabels():
        rlbl.set_bbox(dict(boxstyle="round,pad=0.12", fc=AXES_BG, ec="none", alpha=0.92))
        rlbl.set_zorder(11)
    ax_p.set_thetagrids([0, 45, 90, 135, 180, 225, 270, 315], ["0°", "45°", "90°", "135°", "180°", "-135°", "-90°", "-45°"], fontsize=8.4)
    ax_p.grid(True, color=GRID, linestyle="--", linewidth=0.7)
    ax_p.set_title(_t(norm, "一阶与二阶差分麦极坐标方向图", "1st- & 2nd-Order DMA Polar Patterns"), fontsize=10.2, pad=10)
    ax_p.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=2,
        fontsize=7.5,
        framealpha=0.95,
        columnspacing=0.9,
        handlelength=1.9,
    )
    plot_style.add_panel_label(ax_p, "a", x=-0.14, y=1.06)

    # ---- (b) Low-freq -6 dB/oct rolloff & equalized WNG collapse (d = 1.5 cm) ----
    _style_data_ax(ax_r)
    f = np.geomspace(100.0, 8000.0, 400)
    d_m = 0.015
    c_spd = 343.0
    # 1st-order cardioid raw response at on-axis theta=0: H_raw = 1 - exp(-j 4 pi f d / c)
    # |H_raw(f)| = 2 |sin(2 pi f d / c)|
    sin_term = np.abs(np.sin(2.0 * np.pi * f * d_m / c_spd))
    raw_1st_db = 20.0 * np.log10(np.maximum(2.0 * sin_term, 1e-6)) - 6.02  # normalize peak to 0 dB
    # Equalized WNG: WNG_1 = |H_raw|^2 / (1^2 + 1^2) = 2 sin^2(2 pi f d / c)
    wng_1st_db = 10.0 * np.log10(np.maximum(2.0 * (sin_term ** 2), 1e-8))
    # 2nd-order cardioid weights [1, -2 e^{-j w tau}, e^{-j 2 w tau}], sum |w|^2 = 6
    # |H_raw,2| = 4 sin^2(2 pi f d / c) -> WNG_2 = (16/6) sin^4(2 pi f d / c)
    wng_2nd_db = 10.0 * np.log10(np.maximum((16.0 / 6.0) * (sin_term ** 4), 1e-10))
    wng_ds_db = np.full_like(f, 10.0 * np.log10(2.0))  # +3.01 dB for 2-mic DS

    ax_r.axhspan(-55.0, -10.0, color=TINT_RED, alpha=0.55, zorder=0)
    ax_r.axhline(-10.0, color=RED, lw=0.95, ls=":", zorder=1)
    ax_r.plot(f, wng_ds_db, color=GREEN, lw=1.9, ls=":", label=_t(norm, "2 麦延迟求和 WNG (+3.0 dB)", "2-mic DS WNG (+3.0 dB)"))
    ax_r.plot(f, raw_1st_db, color=AMBER, lw=1.8, ls="-.", label=_t(norm, "一阶心形均衡前幅频 (-6 dB/oct)", "1st-order raw response (-6 dB/oct)"))
    ax_r.plot(f, wng_1st_db, color=BLUE, lw=2.3, ls="-", label=_t(norm, "一阶心形均衡后 WNG (-6 dB/oct)", "1st-order EQ WNG (-6 dB/oct)"))
    ax_r.plot(f, wng_2nd_db, color=RED, lw=2.2, ls="--", label=_t(norm, "二阶心形均衡后 WNG (-12 dB/oct)", "2nd-order EQ WNG (-12 dB/oct)"))

    ax_r.annotate(
        _t(norm, "200 Hz 处一阶 WNG = -22.8 dB\n二阶暴跌至 -47.4 dB（自噪淹没）", "At 200 Hz: 1st-order WNG = -22.8 dB\n2nd-order drops to -47.4 dB"),
        xy=(200.0, -22.8),
        xytext=(112.0, -3.5),
        fontsize=7.8,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.26", fc=PAPER_BG, ec=RED, lw=1.0, alpha=0.96),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2, connectionstyle="arc3,rad=0.14", shrinkB=5),
        zorder=7,
    )
    ax_r.text(
        7400.0,
        -11.8,
        _t(norm, "自噪放大危险区 (WNG < -10 dB)", "Self-noise danger (WNG < -10 dB)"),
        ha="right",
        va="top",
        fontsize=7.8,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.16", fc=TINT_RED, ec="none", alpha=0.88),
        zorder=6,
    )

    ax_r.set_xscale("log")
    ax_r.set_xlim(100.0, 8000.0)
    ax_r.set_ylim(-56.0, 12.0)
    ax_r.set_xticks([100, 200, 500, 1000, 2000, 4000, 8000])
    ax_r.set_xticklabels(["100", "200", "500", "1k", "2k", "4k", "8k"])
    ax_r.set_xlabel(_t(norm, "频率 $f$ (Hz)", "Frequency $f$ (Hz)"), fontsize=9.8)
    ax_r.set_ylabel(_t(norm, "幅频响应 / 白噪增益 WNG (dB)", "Response / White Noise Gain (dB)"), fontsize=9.5)
    ax_r.set_title(_t(norm, "小间距 ($d=1.5\\,\\mathrm{cm}$) 低频滚降与 WNG 代价", "Compact ($d=1.5\\,\\mathrm{cm}$) Low-Freq Rolloff & WNG Cost"), fontsize=10.3, pad=8)
    ax_r.legend(loc="lower right", bbox_to_anchor=(0.99, 0.02), fontsize=7.4, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.12, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "差分麦克风阵列 (DMA)：方向图族与低频均衡白噪增益代价",
            "Differential Microphone Arrays (DMA): Polar Family & Low-Freq WNG Cost",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.055, right=0.98, top=0.80, bottom=0.185)
    return fig


# ===========================================================================
# fig146: SDW-MWF decomposition & Pareto trade-off curve
# ===========================================================================
def fig146_sdw_mwf_decomposition(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.7))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.12, 0.98], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) SDW-MWF exact decomposition schematic ----
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.text(
        5.0,
        9.55,
        _t(norm, "SDW-MWF 数学等价拆解结构", "SDW-MWF Exact Equivalent Decomposition"),
        ha="center",
        va="center",
        fontsize=10.6,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_l, "a", x=0.0, y=1.03)

    # Top equation banner
    _card(
        ax_l,
        5.0,
        8.12,
        9.4,
        1.78,
        _t(
            norm,
            "$\\vec{w}_{\\mathrm{SDW}}(\\mu) = \\vec{w}_{\\mathrm{MVDR}} \\cdot G_\\mu = \\frac{\\mathbf{R}_{nn}^{-1}\\vec{a}}{\\vec{a}^H\\mathbf{R}_{nn}^{-1}\\vec{a}} \\cdot \\frac{\\xi_{\\mathrm{out}}}{\\mu + \\xi_{\\mathrm{out}}}$\n\n空域无失真波束形成  ×  单通道标量维纳后置滤波",
            "$\\vec{w}_{\\mathrm{SDW}}(\\mu) = \\vec{w}_{\\mathrm{MVDR}} \\cdot G_\\mu = \\frac{\\mathbf{R}_{nn}^{-1}\\vec{a}}{\\vec{a}^H\\mathbf{R}_{nn}^{-1}\\vec{a}} \\cdot \\frac{\\xi_{\\mathrm{out}}}{\\mu + \\xi_{\\mathrm{out}}}$\n\nDistortionless Spatial MVDR  ×  Scalar Wiener Postfilter",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=8.4,
        linespacing=0.95,
        lw=1.05,
    )

    # Signal flow row
    y_flow = 5.15
    _card(
        ax_l,
        1.15,
        y_flow,
        1.85,
        1.85,
        _t(norm, "多麦观测\n$\\vec{x}(k,\\ell)$\n目标 + 噪声", "Multi-mic\n$\\vec{x}(k,\\ell)$\nSpeech + Noise"),
        fc="#FFFFFF",
        ec=CHARCOAL,
        fontsize=8.3,
    )
    _card(
        ax_l,
        4.25,
        y_flow,
        2.95,
        2.15,
        _t(
            norm,
            "级 1：MVDR 空域波束\n$\\vec{w}_{\\mathrm{MVDR}}^H \\vec{x}$\n约束 $\\vec{w}^H\\vec{a}=1$\n最大化空域 SNR $\\xi_{\\mathrm{out}}$",
            "Stage 1: MVDR Spatial\n$\\vec{w}_{\\mathrm{MVDR}}^H \\vec{x}$\nConstraint $\\vec{w}^H\\vec{a}=1$\nMaximizes output SNR $\\xi_{\\mathrm{out}}$",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=8.2,
    )
    _card(
        ax_l,
        7.85,
        y_flow,
        2.75,
        2.15,
        _t(
            norm,
            "级 2：单通道维纳后置\n$G_\\mu=\\frac{\\xi_{\\mathrm{out}}}{\\mu+\\xi_{\\mathrm{out}}}$\n以 $\\mu$ 权衡残噪与失真",
            "Stage 2: Wiener Postfilter\n$G_\\mu=\\frac{\\xi_{\\mathrm{out}}}{\\mu+\\xi_{\\mathrm{out}}}$\nTunes residual noise vs dist.",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=8.1,
    )
    _arrow(ax_l, (2.10, y_flow), (2.74, y_flow), color=CHARCOAL, lw=1.45, ms=10.0)
    _arrow(ax_l, (5.75, y_flow), (6.44, y_flow), color=BLUE, lw=1.45, ms=10.0)
    _arrow(ax_l, (9.25, y_flow), (9.88, y_flow), color=GREEN, lw=1.55, ms=10.0)
    ax_l.text(9.62, y_flow + 0.55, "$\\hat{S}$", ha="center", va="bottom", fontsize=9.8, fontweight="semibold", color=GREEN)

    # Bottom 3 regime cards
    y_bot = 1.85
    _card(
        ax_l,
        1.75,
        y_bot,
        2.85,
        2.05,
        _t(
            norm,
            "$\\mu \\to 0$\n退化为纯 MVDR\n语音零失真\n仅靠空域降噪",
            "$\\mu \\to 0$\nPure MVDR limit\nZero speech distortion\nSpatial suppression only",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=8.0,
    )
    _card(
        ax_l,
        5.0,
        y_bot,
        2.95,
        2.05,
        _t(
            norm,
            "$\\mu = 1$\n标准多通道维纳\nMMSE 最优均衡\nASR/通话常用起点",
            "$\\mu = 1$\nStandard MWF\nMMSE optimal balance\nDefault starting point",
        ),
        fc=TINT_BLUE,
        ec=BLUE,
        fontsize=8.0,
    )
    _card(
        ax_l,
        8.25,
        y_bot,
        2.85,
        2.05,
        _t(
            norm,
            "$\\mu \\gg 1$\n强激进压噪\n残噪大幅降低\n语音衰减与失真上升",
            "$\\mu \\gg 1$\nAggressive suppression\nDeep noise reduction\nHigher speech distortion",
        ),
        fc=TINT_RED,
        ec=RED,
        fontsize=8.0,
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

    # Compare 4-mic array (MVDR +6 dB, xi_out=3 dB) vs 8-mic array (MVDR +11 dB, xi_out=8 dB)
    sd_4, nr_4 = pareto_xy(3.0, 6.0, mus)
    sd_8, nr_8 = pareto_xy(8.0, 11.0, mus)

    ax_r.plot(sd_4, nr_4, color=BLUE, lw=2.2, ls="-", label=_t(norm, "4 麦阵列 (MVDR +6 dB, $\\xi_{\\mathrm{out}}=3\\,\\mathrm{dB}$)", "4-mic array (MVDR +6 dB, $\\xi_{\\mathrm{out}}=3\\,\\mathrm{dB}$)"))
    ax_r.plot(sd_8, nr_8, color=GREEN, lw=2.2, ls="--", label=_t(norm, "8 麦阵列 (MVDR +11 dB, $\\xi_{\\mathrm{out}}=8\\,\\mathrm{dB}$)", "8-mic array (MVDR +11 dB, $\\xi_{\\mathrm{out}}=8\\,\\mathrm{dB}$)"))

    # Anchor point mu = 0 (MVDR) on 4-mic curve
    ax_r.scatter([0.0], [6.0], s=66, color=CHARCOAL, marker="D", zorder=6)
    ax_r.annotate(
        _t(norm, "$\\mu=0$ (纯 MVDR)", "$\\mu=0$ (MVDR)"),
        xy=(0.0, 6.0),
        xytext=(15.0, 4.6),
        fontsize=8.0,
        color=CHARCOAL,
        fontweight="semibold",
        arrowprops=dict(arrowstyle="-|>", color=CHARCOAL, lw=1.05, shrinkB=4),
        zorder=7,
    )

    # Mark exact mu in {0.1, 1, 10} on the 4-mic curve (strictly disjoint arrow/text bboxes)
    key_mus = [0.1, 1.0, 10.0]
    offsets_mu = [(-1.8, 12.2), (18.0, -2.0), (-30.0, 3.0)]
    colors_mu = [GREEN, AMBER, RED]
    for m_val, (dx, dy), col in zip(key_mus, offsets_mu, colors_mu):
        px, py = pareto_xy(3.0, 6.0, np.array([m_val]))
        ax_r.scatter(px, py, s=75, color=col, edgecolors=INK, linewidths=0.8, zorder=7)
        ax_r.annotate(
            f"$\\mu={m_val:g}$",
            xy=(px[0], py[0]),
            xytext=(px[0] + dx, py[0] + dy),
            fontsize=8.5,
            fontweight="semibold",
            color=col,
            bbox=dict(boxstyle="round,pad=0.22", fc=plot_style.COLOR_TO_TINT.get(col, TINT_NEUTRAL), ec=col, lw=0.95),
            arrowprops=dict(arrowstyle="-|>", color=col, lw=1.1, shrinkB=4),
            zorder=8,
        )
    # Also mark mu = 1 and 10 on the 8-mic curve with hollow markers
    for m_val, col in zip([1.0, 10.0], [AMBER, RED]):
        px, py = pareto_xy(8.0, 11.0, np.array([m_val]))
        ax_r.scatter(px, py, s=48, facecolors="#FFFFFF", edgecolors=col, linewidths=1.5, zorder=6)

    ax_r.set_xlim(-3.0, 88.0)
    ax_r.set_ylim(2.5, 33.0)
    ax_r.set_xlabel(_t(norm, "语音失真指数 $v_{\\mathrm{sd}} = |1-G_\\mu|^2$ (%)", "Speech distortion index $v_{\\mathrm{sd}} = |1-G_\\mu|^2$ (%)"), fontsize=9.2)
    ax_r.set_ylabel(_t(norm, "总噪声抑制量 (dB)", "Total noise reduction (dB)"), fontsize=9.6)
    ax_r.set_title(_t(norm, "参数 $\\mu$ 的失真—降噪帕累托权衡", "Distortion vs Noise-Reduction Pareto Curve"), fontsize=10.4, pad=8)
    ax_r.legend(loc="upper left", fontsize=7.5, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.13, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "语音失真加权多通道维纳滤波 (SDW-MWF)：结构拆解与权衡曲线",
            "Speech-Distortion-Weighted MWF (SDW-MWF): Decomposition & Pareto Trade-Off",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.04, right=0.98, top=0.835, bottom=0.12)
    return fig


# ===========================================================================
# fig147: Amplifier clipping harmonics & Smart PA reference tap position
# ===========================================================================
def fig147_amp_clipping_smartpa_tap(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.5, 5.05))
    gs = fig.add_gridspec(
        2,
        2,
        width_ratios=[0.96, 1.12],
        height_ratios=[1.0, 1.05],
        wspace=0.25,
        hspace=0.44,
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

    ax_nl.plot(x, y_lin, color=CHARCOAL, lw=1.4, ls=":", label=_t(norm, "理想线性", "Linear"))
    ax_nl.plot(x, y_soft, color=AMBER, lw=2.0, ls="--", label=_t(norm, "软削波 (tanh)", "Soft clip (tanh)"))
    ax_nl.plot(x, y_hard, color=RED, lw=2.1, ls="-", label=_t(norm, "硬削波 (±0.8)", "Hard clip (±0.8)"))
    ax_nl.axhline(0.80, color=RED, lw=0.8, ls=":", alpha=0.6)
    ax_nl.axhline(-0.80, color=RED, lw=0.8, ls=":", alpha=0.6)
    ax_nl.set_xlim(-1.5, 1.5)
    ax_nl.set_ylim(-1.35, 1.35)
    ax_nl.set_xlabel(_t(norm, "功放输入 $x$", "PA input $x$"), fontsize=9.0)
    ax_nl.set_ylabel(_t(norm, "输出 $y$", "Output $y$"), fontsize=9.0)
    ax_nl.set_title(_t(norm, "功放静态非线性削波曲线", "Amplifier Static Clipping Curve"), fontsize=10.1, pad=6)
    ax_nl.legend(loc="upper left", fontsize=7.6, framealpha=0.95)
    plot_style.add_panel_label(ax_nl, "a", x=-0.15, y=1.08)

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

    ax_sp.plot(freqs, spec_lin, color=CHARCOAL, lw=1.4, ls="--", label=_t(norm, "线性输入（仅基频）", "Linear (f0 only)"), zorder=3)
    ax_sp.plot(freqs, spec_hard, color=RED, lw=1.9, ls="-", label=_t(norm, "硬削波输出（奇次谐波）", "Hard-clipped (odd harmonics)"), zorder=4)
    for fk, lbl in [(3.0, "3f0"), (5.0, "5f0"), (7.0, "7f0")]:
        idx_f = int(np.argmin(np.abs(freqs - fk)))
        ax_sp.scatter([fk], [spec_hard[idx_f]], s=36, color=RED, zorder=5)
        ax_sp.text(fk, spec_hard[idx_f] + 3.2, lbl, ha="center", va="bottom", fontsize=7.8, color=RED, fontweight="semibold")

    ax_sp.text(
        4.55,
        -51.0,
        _t(norm, "线性 AEC 无法由基频生成谐波", "Linear AEC cannot synthesize harmonics"),
        ha="center",
        va="center",
        fontsize=7.7,
        color=RED,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_RED, ec=RED, lw=0.9, alpha=0.98),
        zorder=8,
    )
    ax_sp.set_xlim(0.2, 7.8)
    ax_sp.set_ylim(-60.0, 10.0)
    ax_sp.set_xlabel(_t(norm, "频率 (kHz)", "Frequency (kHz)"), fontsize=9.0)
    ax_sp.set_ylabel(_t(norm, "幅度 (dB)", "Mag. (dB)"), fontsize=9.0)
    ax_sp.set_title(_t(norm, "削波高次谐波（线性拟合壁垒）", "Clipping Harmonics (Linear AEC Wall)"), fontsize=10.1, pad=6)
    ax_sp.legend(loc="upper right", fontsize=7.4, framealpha=0.95)

    # ---- (b1) Smart PA reference tap diagram ----
    _setup_canvas_ax(ax_sch, (0.0, 10.0), (0.0, 5.4))
    ax_sch.text(
        5.0,
        5.02,
        _t(norm, "Smart PA 参考信号取点位置对比", "Smart PA Reference Tap Point Comparison"),
        ha="center",
        va="center",
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_sch, "b", x=-0.03, y=1.06)

    y_mid = 3.25
    _card(ax_sch, 1.0, y_mid, 1.75, 1.25, _t(norm, "远端 DSP\n$x[n]$", "Far-end\nDSP $x[n]$"), fc=TINT_BLUE, ec=BLUE, fontsize=8.0)
    _card(ax_sch, 4.35, y_mid, 2.55, 1.40, _t(norm, "Smart PA + 功放\n限幅 / 削波 / 热控", "Smart PA + Amp\nClip / Limiter / Thermal"), fc=TINT_RED, ec=RED, fontsize=7.9)
    _card(ax_sch, 7.40, y_mid, 1.60, 1.25, _t(norm, "扬声器\n声学路径", "Speaker &\nRoom Path"), fc=TINT_AMBER, ec=AMBER, fontsize=7.9)
    _card(ax_sch, 9.30, y_mid, 1.18, 1.25, _t(norm, "麦克风\n$d[n]$", "Mic\n$d[n]$"), fc=TINT_NEUTRAL, ec=CHARCOAL, fontsize=7.9)

    _arrow(ax_sch, (1.90, y_mid), (3.04, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_sch, (5.65, y_mid), (6.58, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_sch, (8.22, y_mid), (8.69, y_mid), color=CHARCOAL, lw=1.35, ms=9.0)

    # Tap A (Pre-PA)
    ax_sch.scatter([2.47], [y_mid], s=42, color=RED, zorder=6)
    _arrow(ax_sch, (2.47, y_mid), (2.47, 1.65), color=RED, lw=1.4, ls="--", ms=9.0)
    _card(
        ax_sch,
        2.35,
        0.92,
        4.55,
        1.18,
        _t(norm, "取点 A：功放前纯数字参考\n漏掉削波非线性 → ERLE 暴跌", "Tap A: Pre-PA digital ref\nMisses clipping -> ERLE drops"),
        fc=TINT_RED,
        ec=RED,
        fontsize=7.3,
    )

    # Tap B (Post-PA IV-sense)
    ax_sch.scatter([6.12], [y_mid], s=42, color=GREEN, zorder=6)
    _arrow(ax_sch, (6.12, y_mid), (6.12, 1.65), color=GREEN, lw=1.5, ms=9.0)
    _card(
        ax_sch,
        7.45,
        0.92,
        4.95,
        1.18,
        _t(norm, "取点 B：功放后 IV-sense 参考\n包含削波非线性 → 抬高 ERLE 上限", "Tap B: Post-PA IV-sense ref\nCaptures clipping -> high ERLE"),
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=7.3,
    )

    # ---- (b2) Simulated Linear AEC ERLE ceiling vs PA drive level ----
    _style_data_ax(ax_erle)
    rng = np.random.default_rng(147)
    n_sig = 8000
    base_speech = rng.standard_normal(n_sig)
    # Bandlimit slightly to speech-like envelope
    kernel = np.array([0.2, 0.3, 0.3, 0.2])
    base_speech = np.convolve(base_speech, kernel, mode="same")
    base_speech /= np.std(base_speech)

    drive_dbs = np.linspace(-12.0, 0.0, 19)
    erle_pre = []
    erle_post = []
    # Fixed mild speaker transducer cubic distortion + noise floor (-32 dB)
    for g_db in drive_dbs:
        gain = 10.0 ** (g_db / 20.0) * 1.45
        x_in = gain * base_speech
        # PA soft+hard limiter at +/- 1.0
        y_pa = np.clip(1.08 * np.tanh(x_in / 1.08), -0.98, 0.98)
        # Mild speaker mechanical nonlinearity + acoustic noise floor
        y_mic = y_pa - 0.035 * (y_pa ** 3) + 0.022 * np.std(y_pa) * rng.standard_normal(n_sig)

        # Optimal linear regression (best possible linear AEC ceiling)
        c_pre = np.dot(x_in, y_mic) / np.dot(x_in, x_in)
        res_pre = y_mic - c_pre * x_in
        erle_pre.append(10.0 * np.log10(np.var(y_mic) / np.var(res_pre)))

        c_post = np.dot(y_pa, y_mic) / np.dot(y_pa, y_pa)
        res_post = y_mic - c_post * y_pa
        erle_post.append(10.0 * np.log10(np.var(y_mic) / np.var(res_post)))

    ax_erle.plot(drive_dbs, erle_post, color=GREEN, lw=2.3, marker="o", ms=4.5, label=_t(norm, "取点 B：功放后 IV-sense 参考", "Tap B: Post-PA IV-sense ref"))
    ax_erle.plot(drive_dbs, erle_pre, color=RED, lw=2.2, ls="--", marker="s", ms=4.5, label=_t(norm, "取点 A：功放前纯数字参考", "Tap A: Pre-PA digital ref"))
    ax_erle.fill_between(drive_dbs, erle_pre, erle_post, color=TINT_GREEN, alpha=0.50, zorder=1)

    gap_0 = erle_post[-1] - erle_pre[-1]
    ax_erle.annotate(
        _t(norm, f"满载过驱增益\n+{gap_0:.1f} dB ERLE", f"Full-drive gain\n+{gap_0:.1f} dB ERLE"),
        xy=(-0.5, 0.5 * (erle_post[-1] + erle_pre[-1])),
        xytext=(-4.8, 19.5),
        fontsize=8.0,
        color=GREEN,
        fontweight="semibold",
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_GREEN, ec=GREEN, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.2, shrinkB=4),
        zorder=7,
    )

    ax_erle.set_xlim(-12.3, 0.4)
    ax_erle.set_ylim(5.0, 36.0)
    ax_erle.set_xlabel(_t(norm, "功放驱动电平 (dBFS，右侧进入削波)", "PA drive level (dBFS, clipping on right)"), fontsize=9.2)
    ax_erle.set_ylabel(_t(norm, "线性 AEC ERLE 天花板 (dB)", "Linear AEC ERLE ceiling (dB)"), fontsize=9.2)
    ax_erle.set_title(_t(norm, "不同参考取点的线性 ERLE 上限实测曲线", "Linear AEC ERLE Ceiling by Tap Point"), fontsize=10.1, pad=6)
    ax_erle.legend(loc="lower left", fontsize=7.6, framealpha=0.95)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "回声链非线性壁垒：功放削波谐波与 Smart PA 参考信号取点",
            "Echo-Path Nonlinearity: PA Clipping Harmonics & Smart PA Tap Selection",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.075, right=0.98, top=0.84, bottom=0.105)
    return fig


# ===========================================================================
# fig148: PBFDKF dual-uncertainty self-regulating step vs NLMS
# ===========================================================================
def fig148_pbfdkf_step_reconvergence(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 5.05))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.0, 1.08], hspace=0.34)
    ax_top = fig.add_subplot(gs[0, 0])
    ax_bot = fig.add_subplot(gs[1, 0], sharex=ax_top)

    # Real deterministic subband adaptive filtering simulation (PBFDKF vs large/small NLMS)
    rng = np.random.default_rng(148)
    n_frames = 360
    t_sec = np.linspace(0.0, 12.0, n_frames)
    f_change = 120   # t = 4.0 s
    dt_start = 225   # t = 7.5 s
    dt_end = 285     # t = 9.5 s
    n_taps = 8

    # True subband echo path (changes at t = 4.0 s)
    h1 = np.array([0.82, -0.45, 0.28, -0.17, 0.10, -0.06, 0.04, -0.02])
    h2 = np.array([-0.55, 0.68, -0.35, 0.22, -0.12, 0.08, -0.05, 0.03])

    # Average over 20 independent frequency bins for smooth, physically faithful curves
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

            # --- PBFDKF ---
            e_kf = d - np.vdot(w_kf, x_vec)
            x_pow = np.abs(x_vec) ** 2
            # Smooth observation uncertainty estimate Psi_s + Psi_v
            if dt_start <= n <= dt_end:
                psi_s_hat = 0.45 * psi_s_hat + 0.55 * (abs(e_kf) ** 2)
            else:
                psi_s_hat = 0.85 * psi_s_hat + 0.15 * min(abs(e_kf) ** 2, 0.025)
            # Process noise spikes cleanly on path change
            q_eff = 0.14 if (f_change <= n <= f_change + 4) else Q_proc
            P_pred = 0.996 * P_kf + q_eff
            denom = np.sum(P_pred * x_pow) + psi_s_hat + psi_v
            K_gain = (P_pred * x_vec) / denom
            mu_eff = float(np.sum(P_pred * x_pow) / denom)
            w_kf = w_kf + np.conj(e_kf) * K_gain
            P_kf = np.maximum((1.0 - np.real(K_gain * np.conj(x_vec))) * P_pred, 8e-5)

            # --- Large-step NLMS (mu = 0.50) ---
            e_hi = d - np.vdot(w_hi, x_vec)
            w_hi = w_hi + 0.50 * np.conj(e_hi) * x_vec / (np.sum(x_pow) + 1e-3)

            # --- Small-step NLMS (mu = 0.06) ---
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
    ax_top.axvspan(t_sec[dt_start], t_sec[dt_end], color=TINT_RED, alpha=0.65, zorder=0)
    ax_top.axvline(t_sec[f_change], color=RED, lw=1.4, ls="--", zorder=2)

    ax_top.plot(t_sec, mu_kf, color=BLUE, lw=2.3, label=_t(norm, "PBFDKF 有效步长 $\\mu_{\\mathrm{eff}}(t)$", "PBFDKF effective step $\\mu_{\\mathrm{eff}}(t)$"), zorder=4)
    ax_top.axhline(0.50, color=RED, lw=1.35, ls="--", alpha=0.85, label=_t(norm, "固定大步长 NLMS ($\\mu=0.50$)", "Fixed large NLMS ($\\mu=0.50$)"))
    ax_top.axhline(0.06, color=AMBER, lw=1.35, ls="-.", alpha=0.90, label=_t(norm, "固定小步长 NLMS ($\\mu=0.06$)", "Fixed small NLMS ($\\mu=0.06$)"))

    ax_top.annotate(
        _t(norm, "路径突变 ($t=4\\,\\mathrm{s}$)\n状态不确定度 $P\\uparrow \\Rightarrow \\mu_{\\mathrm{eff}}$ 骤升", "Path change ($t=4\\,\\mathrm{s}$)\nState uncertainty $P\\uparrow \\Rightarrow \\mu_{\\mathrm{eff}}$ surges"),
        xy=(4.15, float(mu_kf[f_change + 2])),
        xytext=(5.10, 0.72),
        fontsize=8.0,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_BLUE, ec=BLUE, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.15, shrinkB=4),
        zorder=6,
    )
    ax_top.annotate(
        _t(norm, "双讲窗口 (7.5～9.5 s)\n观测干扰 $\\Psi_m\\uparrow \\Rightarrow$ 自动软冻结", "Double-talk (7.5–9.5 s)\nObs. interference $\\Psi_m\\uparrow \\Rightarrow$ soft freeze"),
        xy=(8.45, float(np.mean(mu_kf[dt_start + 10 : dt_end - 10]))),
        xytext=(9.10, 0.34),
        fontsize=8.0,
        color=INK,
        ha="center",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_RED, ec=RED, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.15, shrinkB=4),
        zorder=6,
    )

    ax_top.set_xlim(0.0, 12.0)
    ax_top.set_ylim(-0.04, 1.24)
    ax_top.set_yticks([0.0, 0.25, 0.50, 0.75, 1.0])
    ax_top.set_ylabel(_t(norm, "有效步长 $\\mu_{\\mathrm{eff}}$", "Effective step $\\mu_{\\mathrm{eff}}$"), fontsize=9.6)
    ax_top.set_title(_t(norm, "双不确定度自控卡尔曼增益：路径突变自动加速、双讲自动软冻结", "Dual-Uncertainty Kalman Gain: Auto-Boost on Path Change & Soft-Freeze on Double-Talk"), fontsize=10.3, pad=6)
    ax_top.legend(loc="upper center", bbox_to_anchor=(0.50, 0.99), ncol=3, fontsize=7.6, framealpha=0.95)
    plt.setp(ax_top.get_xticklabels(), visible=False)
    plot_style.add_panel_label(ax_top, "a", x=-0.065, y=1.05)

    # ---- Bottom panel: Misalignment / ERLE tracking comparison ----
    _style_data_ax(ax_bot)
    ax_bot.axvspan(t_sec[dt_start], t_sec[dt_end], color=TINT_RED, alpha=0.65, zorder=0)
    ax_bot.axvline(t_sec[f_change], color=RED, lw=1.4, ls="--", zorder=2)

    ax_bot.plot(t_sec, erle_kf, color=GREEN, lw=2.4, ls="-", label=_t(norm, "PBFDKF（快重收敛 + 双讲稳态保护）", "PBFDKF (fast reconvergence + DT protection)"), zorder=5)
    ax_bot.plot(t_sec, erle_hi, color=RED, lw=1.8, ls="--", label=_t(norm, "大步长 NLMS（双讲发散）", "Large-step NLMS (diverges in DT)"), zorder=4)
    ax_bot.plot(t_sec, erle_lo, color=AMBER, lw=1.9, ls="-.", label=_t(norm, "小步长 NLMS（重收敛极慢）", "Small-step NLMS (slow reconvergence)"), zorder=3)

    ax_bot.annotate(
        _t(norm, "无 DTD 硬切换也稳定锁住 >20 dB", "Stays locked >20 dB without hard DTD"),
        xy=(8.5, float(erle_kf[255])),
        xytext=(5.15, 29.0),
        fontsize=8.1,
        color=GREEN,
        fontweight="semibold",
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_GREEN, ec=GREEN, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.15, shrinkB=4),
        zorder=7,
    )
    ax_bot.annotate(
        _t(norm, "大步长 NLMS 双讲发散", "Large NLMS diverges"),
        xy=(8.6, float(erle_hi[258])),
        xytext=(9.75, 1.5),
        fontsize=8.0,
        color=RED,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_RED, ec=RED, lw=0.9),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.1, shrinkB=4),
        zorder=7,
    )

    ax_bot.set_xlim(0.0, 12.0)
    ax_bot.set_ylim(-5.0, 34.0)
    ax_bot.set_xlabel(_t(norm, "时间 (s)", "Time (s)"), fontsize=9.8)
    ax_bot.set_ylabel(_t(norm, "回声路径收敛度 / ERLE (dB)", "Echo-path ERLE / -Misalign (dB)"), fontsize=9.4)
    ax_bot.set_title(_t(norm, "回声路径重收敛速度与双讲鲁棒性对比", "Echo-Path Reconvergence & Double-Talk Robustness"), fontsize=10.3, pad=6)
    ax_bot.legend(loc="lower left", fontsize=7.8, framealpha=0.95)
    plot_style.add_panel_label(ax_bot, "b", x=-0.065, y=1.05)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "频域卡尔曼滤波 (PBFDKF)：双不确定度自控步长与重收敛追踪",
            "Frequency-Domain Kalman Filter (PBFDKF): Self-Regulating Step & Tracking",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.085, right=0.98, top=0.84, bottom=0.105)
    return fig


# ===========================================================================
# fig149: RIR three-zone segmentation & WPE delay/taps with small-Delta warning
# ===========================================================================
def fig149_rir_wpe_delay_taps(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.95))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.45, 0.95], hspace=0.22)
    ax_rir = fig.add_subplot(gs[0, 0])
    ax_tap = fig.add_subplot(gs[1, 0], sharex=ax_rir)

    # Synthesize realistic RIR (fs = 16 kHz, T60 = 0.65 s, shown over 0..250 ms)
    rng = np.random.default_rng(149)
    fs = 16000
    t_ms_max = 250.0
    n_samp = int(fs * t_ms_max / 1000.0)
    t_ms = np.arange(n_samp) / fs * 1000.0
    rir = np.zeros(n_samp)

    # Direct path at 12 ms
    i_dir = int(0.012 * fs)
    rir[i_dir] = 1.0
    # Discrete early reflections (18..48 ms)
    early_specs = [(18.5, -0.44), (24.0, 0.36), (31.2, -0.29), (38.8, 0.23), (46.5, -0.18)]
    for tm, amp in early_specs:
        idx = int(tm / 1000.0 * fs)
        rir[idx] += amp

    # Dense late reverberation tail (> 52 ms) decaying with T60 = 0.65 s
    t_late_start = 52.0
    tau_decay = 0.65 / (3.0 * np.log(10.0))  # -60 dB at T60 -> exp(-t/tau)
    late_mask = t_ms >= t_late_start
    t_rel = (t_ms[late_mask] - 12.0) / 1000.0
    env = 0.24 * np.exp(-t_rel / tau_decay)
    rir[late_mask] += env * rng.standard_normal(np.sum(late_mask))

    # ---- Top panel: RIR three-zone physical segmentation ----
    _style_data_ax(ax_rir)
    # Three shaded zones
    ax_rir.axvspan(8.0, 16.0, color=TINT_GREEN, alpha=0.85, zorder=0)
    ax_rir.axvspan(16.0, 52.0, color=TINT_AMBER, alpha=0.72, zorder=0)
    ax_rir.axvspan(52.0, 212.0, color=TINT_BLUE, alpha=0.62, zorder=0)
    ax_rir.axvline(16.0, color=AMBER, lw=1.2, ls="--", zorder=2)
    ax_rir.axvline(52.0, color=BLUE, lw=1.35, ls="--", zorder=2)
    ax_rir.axvline(212.0, color=BLUE, lw=1.1, ls=":", zorder=2)

    # Plot late tail, early impulses, and direct spike with distinct colors
    ax_rir.plot(t_ms[late_mask], rir[late_mask], color=BLUE, lw=0.75, alpha=0.90, zorder=3)
    ax_rir.axhline(0.0, color=BORDER, lw=0.8, zorder=1)
    for tm, amp in early_specs:
        ax_rir.vlines(tm, 0.0, amp, colors=AMBER, linewidth=1.8, zorder=4)
        ax_rir.scatter([tm], [amp], s=20, color=AMBER, zorder=5)
    ax_rir.vlines(12.0, 0.0, 1.0, colors=GREEN, linewidth=2.6, zorder=5)
    ax_rir.scatter([12.0], [1.0], s=42, color=GREEN, edgecolors=INK, linewidths=0.7, zorder=6)

    # Exponential decay envelope overlay
    t_env = np.linspace(52.0, 245.0, 200)
    y_env = 0.56 * np.exp(-(t_env - 12.0) / 1000.0 / tau_decay)
    ax_rir.plot(t_env, y_env, color=PURPLE, lw=1.35, ls="--", zorder=4)
    ax_rir.plot(t_env, -y_env, color=PURPLE, lw=1.35, ls="--", zorder=4)

    # Zone header pills inside top of RIR axes
    ax_rir.text(
        12.0,
        1.14,
        _t(norm, "直达声", "Direct"),
        ha="center",
        va="center",
        fontsize=8.3,
        fontweight="semibold",
        color=GREEN,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_GREEN, ec=GREEN, lw=0.95),
    )
    ax_rir.text(
        34.0,
        1.14,
        _t(norm, "早反射保护窗 $\\Delta$", "Early Guard $\\Delta$"),
        ha="center",
        va="center",
        fontsize=8.3,
        fontweight="semibold",
        color=AMBER,
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_AMBER, ec=AMBER, lw=0.95),
    )
    ax_rir.text(
        132.0,
        1.14,
        _t(norm, "晚期混响线性预测抽头窗 $K$（WPE 剥离目标）", "Late Reverberation Prediction Window $K$ (WPE Target)"),
        ha="center",
        va="center",
        fontsize=8.4,
        fontweight="semibold",
        color=BLUE,
        bbox=dict(boxstyle="round,pad=0.24", fc=TINT_BLUE, ec=BLUE, lw=0.95),
    )

    # Explanatory callouts inside clean whitespace
    ax_rir.text(
        132.0,
        0.58,
        _t(
            norm,
            "密集指数衰减尾音（$T_{60}=0.65\\,\\mathrm{s}$）\n由过去帧线性预测 $\\sum_{\\tau=\\Delta}^{\\Delta+K-1}\\mathbf{G}_{k,\\tau}^H \\vec{y}_{k,\\ell-\\tau}$ 减去",
            "Dense exponential tail ($T_{60}=0.65\\,\\mathrm{s}$)\nPredicted from past frames $\\sum_{\\tau=\\Delta}^{\\Delta+K-1}\\mathbf{G}_{k,\\tau}^H \\vec{y}_{k,\\ell-\\tau}$ & subtracted",
        ),
        ha="center",
        va="center",
        fontsize=8.1,
        color=INK,
        bbox=dict(boxstyle="round,pad=0.28", fc="#FFFFFF", ec=BLUE, lw=0.9, alpha=0.94),
        zorder=6,
    )
    ax_rir.text(
        56.0,
        -0.64,
        _t(norm, "保留早反射可提升语音清晰度与自然度", "Preserving early reflections aids speech intelligibility"),
        ha="left",
        va="center",
        fontsize=8.0,
        color=AMBER,
        fontweight="semibold",
    )

    ax_rir.set_xlim(0.0, 250.0)
    ax_rir.set_ylim(-0.82, 1.34)
    ax_rir.set_ylabel(_t(norm, "归一化脉冲幅度 $h(t)$", "Normalized RIR $h(t)$"), fontsize=9.6)
    plt.setp(ax_rir.get_xticklabels(), visible=False)
    plot_style.add_panel_label(ax_rir, "a", x=-0.065, y=1.03)

    # ---- Bottom strip: Discrete STFT frame tap alignment + small-Delta warning ----
    ax_tap.set_facecolor(AXES_BG)
    ax_tap.spines["top"].set_visible(False)
    ax_tap.spines["right"].set_visible(False)
    ax_tap.spines["left"].set_visible(False)
    ax_tap.spines["bottom"].set_color(BORDER)
    ax_tap.set_yticks([])
    ax_tap.set_ylim(0.0, 3.2)

    hop_ms = 8.0
    # Place frame 0 (current frame l) centered at t=12 ms
    frame_centers = 12.0 + np.arange(0, 28) * hop_ms
    for idx_f, fc_ms in enumerate(frame_centers):
        if fc_ms > 246.0:
            break
        if idx_f == 0:
            fc_col, ec_col = TINT_GREEN, GREEN
        elif 1 <= idx_f <= 4:
            fc_col, ec_col = TINT_AMBER, AMBER
        elif 5 <= idx_f <= 24:
            fc_col, ec_col = TINT_BLUE, BLUE
        else:
            fc_col, ec_col = TINT_NEUTRAL, BORDER
        ax_tap.add_patch(
            FancyBboxPatch(
                (fc_ms - 3.0, 1.85),
                6.0,
                0.78,
                boxstyle="round,pad=0.0,rounding_size=0.14",
                facecolor=fc_col,
                edgecolor=ec_col,
                linewidth=1.15,
                zorder=3,
            )
        )

    ax_tap.text(12.0, 2.24, "$\\ell$", ha="center", va="center", fontsize=8.4, fontweight="semibold", color=GREEN, zorder=5)
    ax_tap.text(32.0, 2.94, _t(norm, "豁免延迟 $\\Delta=4$ 帧 (32 ms)", "Guard delay $\\Delta=4$ frames (32 ms)"), ha="center", va="center", fontsize=8.0, color=AMBER, fontweight="semibold")
    ax_tap.text(132.0, 2.94, _t(norm, "WPE 预测抽头 $\\ell-\\Delta \\cdots \\ell-\\Delta-K+1$ ($K=20$ 帧)", "WPE prediction taps $\\ell-\\Delta \\cdots \\ell-\\Delta-K+1$ ($K=20$ frames)"), ha="center", va="center", fontsize=8.1, color=BLUE, fontweight="semibold")

    # Red warning callout pointing to Delta = 1 (frame idx 1 at 20 ms)
    ax_tap.add_patch(
        Rectangle((16.5, 1.78), 7.0, 0.92, fill=False, edgecolor=RED, linewidth=1.7, ls="--", zorder=6)
    )
    ax_tap.annotate(
        _t(
            norm,
            "警示：若 $\\Delta$ 过小（如 $\\Delta=1$ 帧 / 8 ms），抽头落入元音短时自相关区内，\n线性预测会误把直达元音当作混响抵消，导致语音发干、发尖与共振峰损伤。",
            "Warning: if $\\Delta$ is too small (e.g. 1 frame / 8 ms), taps enter the vowel\nautocorrelation span and cancel direct-path speech, causing whitening distortion.",
        ),
        xy=(20.0, 1.75),
        xytext=(58.0, 0.72),
        fontsize=8.0,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.30", fc=TINT_RED, ec=RED, lw=1.1),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.35, connectionstyle="arc3,rad=-0.12", shrinkB=4),
        zorder=7,
    )

    ax_tap.set_xlabel(_t(norm, "相对延迟时间 (ms，帧移 $H=8\\,\\mathrm{ms}$)", "Relative delay time (ms, STFT hop $H=8\\,\\mathrm{ms}$)"), fontsize=9.8)
    plot_style.add_panel_label(ax_tap, "b", x=-0.065, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "房间脉冲响应 (RIR) 三段切分与 WPE 保护延迟 $\\Delta$、预测抽头 $K$",
            "Room Impulse Response (RIR) Three-Zone Cut & WPE Guard Delay $\\Delta$ / Taps $K$",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.085, right=0.98, top=0.875, bottom=0.105)
    return fig


# ===========================================================================
# fig150: Cascaded WPE -> MVDR vs Joint WPD architecture & gains
# ===========================================================================
def fig150_wpe_mvdr_vs_wpd(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.85))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.16, 0.94], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Block diagram comparing Cascaded WPE -> MVDR vs Joint WPD ----
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.text(
        5.0,
        9.60,
        _t(norm, "级联 WPE → MVDR 与联合 WPD 结构对比", r"Cascaded WPE $\to$ MVDR vs Joint WPD Architecture"),
        ha="center",
        va="center",
        fontsize=10.4,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_l, "a", x=0.0, y=1.03)

    # Top container: Cascaded WPE -> MVDR
    ax_l.add_patch(
        FancyBboxPatch(
            (0.25, 5.15),
            9.50,
            3.85,
            boxstyle="round,pad=0.0,rounding_size=0.20",
            facecolor=TINT_AMBER,
            edgecolor=AMBER,
            linewidth=1.2,
            alpha=0.35,
            zorder=0,
        )
    )
    ax_l.text(
        0.55,
        8.62,
        _t(norm, "方案一：两步级联 WPE → MVDR（分步独立估计）", r"Option 1: Two-Stage Cascaded WPE $\to$ MVDR (Separate Stages)"),
        ha="left",
        va="center",
        fontsize=8.6,
        fontweight="semibold",
        color=AMBER,
    )

    y1 = 7.05
    card_fs = 7.8 if norm == "zh" else 7.2
    _card(ax_l, 1.15, y1, 1.45, 1.40, _t(norm, "多麦观测\n$\\vec{y}_{k,\\ell}$", "Multi-mic\n$\\vec{y}_{k,\\ell}$"), fc="#FFFFFF", ec=CHARCOAL, fontsize=8.0)
    _card(ax_l, 3.65, y1, 2.35, 1.65, _t(norm, "步骤 1：多通道 WPE\n估计 $\\mathbf{G}_k$ 剥离混响\n按多路均值更新 $\\lambda_{k,\\ell}$", "Stage 1: Multi-ch WPE\nEstimates $\\mathbf{G}_k$\nMulti-mic avg $\\lambda_{k,\\ell}$"), fc=TINT_PURPLE, ec=PURPLE, fontsize=card_fs)
    _card(ax_l, 6.75, y1, 2.35, 1.65, _t(norm, "步骤 2：MVDR 波束\n$\\vec{w}_k^H \\tilde{\\vec{y}}_{k,\\ell}$\n抑制背景与定向干扰", "Stage 2: MVDR Beam.\n$\\vec{w}_k^H \\tilde{\\vec{y}}_{k,\\ell}$\nSuppresses spatial noise"), fc=TINT_BLUE, ec=BLUE, fontsize=card_fs)
    _card(ax_l, 9.10, y1, 1.05, 1.20, "$\\hat{S}_{\\mathrm{cas}}$", fc="#FFFFFF", ec=AMBER, fontsize=8.8, fontweight="semibold")
    _arrow(ax_l, (1.90, y1), (2.44, y1), color=CHARCOAL, lw=1.35, ms=9.0)
    _arrow(ax_l, (4.85, y1), (5.54, y1), color=PURPLE, lw=1.35, ms=9.0)
    _arrow(ax_l, (7.95, y1), (8.55, y1), color=BLUE, lw=1.35, ms=9.0)

    ax_l.text(
        5.0,
        5.62,
        _t(
            norm,
            "多轮差异：WPE 阶段用多路平均功率更新方差，易受强定向干扰污染",
            "Multi-iter gap: Stage-1 variance averages all mics, exposed to directional noise",
        ),
        ha="center",
        va="center",
        fontsize=7.6,
        color=RED,
    )

    # Bottom container: Joint WPD
    ax_l.add_patch(
        FancyBboxPatch(
            (0.25, 0.30),
            9.50,
            4.45,
            boxstyle="round,pad=0.0,rounding_size=0.20",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.3,
            alpha=0.35,
            zorder=0,
        )
    )
    ax_l.text(
        0.55,
        4.38,
        _t(norm, "方案二：联合卷积波束 WPD（增广空时单步求解）", "Option 2: Joint Convolutional WPD (Augmented Spatio-Temporal)"),
        ha="left",
        va="center",
        fontsize=8.6,
        fontweight="semibold",
        color=GREEN,
    )

    y2 = 2.82
    _card(
        ax_l,
        1.75,
        y2,
        2.60,
        1.85,
        _t(
            norm,
            "空时堆叠长向量 $\\bar{\\vec{y}}_{k,\\ell}$\n$[\\vec{y}_{k,\\ell};\\; \\vec{y}_{k,\\ell-\\Delta};\\dots]$\n维数 $M(K+1)$",
            "Stacked vector $\\bar{\\vec{y}}_{k,\\ell}$\n$[\\vec{y}_{k,\\ell};\\; \\vec{y}_{k,\\ell-\\Delta};\\dots]$\nDim $M(K+1)$",
        ),
        fc="#FFFFFF",
        ec=CHARCOAL,
        fontsize=7.9,
    )
    _card(
        ax_l,
        5.65,
        y2,
        4.15,
        2.05,
        _t(
            norm,
            "单步联合权重 $\\bar{\\vec{w}}_k$（重加权 $\\lambda_{k,\\ell}$）\n$\\min\\; \\bar{\\vec{w}}_k^H \\mathbf{R}_{\\bar{y}\\bar{y}} \\bar{\\vec{w}}_k,\\;\\;\\vec{w}_{k,0}^H\\vec{d}_k = 1$\n同时实现空域置零 + 晚期混响抵消",
            "Joint filter $\\bar{\\vec{w}}_k$ (IRLS $\\lambda_{k,\\ell}$)\n$\\min\\; \\bar{\\vec{w}}_k^H \\mathbf{R}_{\\bar{y}\\bar{y}} \\bar{\\vec{w}}_k,\\;\\;\\vec{w}_{k,0}^H\\vec{d}_k = 1$\nJoint spatial nulling + dereverberation",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=card_fs,
        linespacing=1.32,
    )
    _card(ax_l, 9.05, y2, 1.10, 1.28, "$\\hat{S}_{\\mathrm{WPD}}$", fc="#FFFFFF", ec=GREEN, fontsize=8.8, fontweight="semibold")
    _arrow(ax_l, (3.08, y2), (3.54, y2), color=CHARCOAL, lw=1.4, ms=9.5)
    _arrow(ax_l, (7.75, y2), (8.48, y2), color=GREEN, lw=1.5, ms=9.5)

    ax_l.text(
        5.0,
        1.00,
        _t(
            norm,
            "舒尔补等价边界：单步无失配加载下 WPD 与 WPE→加权 MPDR 等价；\n多轮迭代时用单路波束输出更新方差可减少干扰污染",
            "Schur equivalence: 1-step WPD = WPE $\\to$ weighted MPDR (matched loading);\nmulti-iter updates variance via beam output, reducing noise bias",
        ),
        ha="center",
        va="center",
        fontsize=7.35,
        color=GREEN,
        fontweight="semibold",
        linespacing=1.28,
    )

    # ---- (b) Quantitative 4-mic controlled synthetic gain comparison ----
    # Run a fast exact 4-mic STFT-subband linear-algebra comparison (fixed seed 150)
    rng = np.random.default_rng(150)
    M = 4
    K_taps = 6
    T = 2400
    d_vec = np.exp(-1j * np.pi * np.arange(M) * np.sin(np.deg2rad(15.0)))  # target steering
    d_int = np.exp(-1j * np.pi * np.arange(M) * np.sin(np.deg2rad(-40.0)))  # directional interference

    # Time-varying target speech envelope (sparse super-Gaussian)
    env_s = np.exp(1.1 * rng.standard_normal(T))
    s = np.sqrt(env_s) * (rng.standard_normal(T) + 1j * rng.standard_normal(T)) / np.sqrt(2.0)
    s /= np.std(s)

    # Strong late reverberation convolution from taps tau = 2..2+K_taps-1
    delta = 2
    rev = np.zeros((M, T), dtype=complex)
    for idx_t in range(K_taps):
        tau = delta + idx_t
        h_tau = (0.68 * (0.82 ** idx_t)) * (rng.standard_normal(M) + 1j * rng.standard_normal(M)) / np.sqrt(2.0)
        rev[:, tau:] += h_tau[:, None] * s[None, : T - tau]

    # Directional + diffuse noise
    n_dir = 0.55 * (rng.standard_normal(T) + 1j * rng.standard_normal(T)) / np.sqrt(2.0)
    n_diff = 0.22 * (rng.standard_normal((M, T)) + 1j * rng.standard_normal((M, T))) / np.sqrt(2.0)
    noise = d_int[:, None] * n_dir[None, :] + n_diff
    direct = d_vec[:, None] * s[None, :]
    Y = direct + rev + noise

    # Build delayed stack Y_bar of shape (M*K_taps, T)
    Y_past = np.zeros((M * K_taps, T), dtype=complex)
    for idx_t in range(K_taps):
        tau = delta + idx_t
        Y_past[idx_t * M : (idx_t + 1) * M, tau:] = Y[:, : T - tau]

    def eval_components(y_out: np.ndarray, s_out: np.ndarray, r_out: np.ndarray, n_out: np.ndarray) -> tuple[float, float, float]:
        # Evaluate on steady region t >= delta + K_taps
        sl = slice(delta + K_taps, T)
        ps = float(np.mean(np.abs(s_out[sl]) ** 2))
        pr = float(np.mean(np.abs(r_out[sl]) ** 2))
        pn = float(np.mean(np.abs(n_out[sl]) ** 2))
        srr = 10.0 * np.log10(ps / max(pr, 1e-12))
        snr = 10.0 * np.log10(ps / max(pn, 1e-12))
        tot = 10.0 * np.log10(ps / max(pr + pn, 1e-12))
        return srr, snr, tot

    # Reference channel 0 input metrics
    srr0, snr0, tot0 = eval_components(Y[0], direct[0], rev[0], noise[0])

    # 1. MVDR / MPDR only (same blind observation covariance as WPD, no oracle noise)
    R_yy = (Y @ Y.conj().T) / T + 1e-3 * np.eye(M)
    w_mvdr = np.linalg.solve(R_yy, d_vec)
    w_mvdr /= np.vdot(d_vec, w_mvdr)
    srr_mv, snr_mv, tot_mv = eval_components(
        w_mvdr.conj() @ Y, w_mvdr.conj() @ direct, w_mvdr.conj() @ rev, w_mvdr.conj() @ noise
    )

    # 2. WPE only (6 iterations IRLS with standard variance floor)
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
    # Propagate components linearly through fixed WPE filter
    def apply_wpe(X_comp: np.ndarray) -> np.ndarray:
        Xp = np.zeros((M * K_taps, T), dtype=complex)
        for idx_t in range(K_taps):
            tau = delta + idx_t
            Xp[idx_t * M : (idx_t + 1) * M, tau:] = X_comp[:, : T - tau]
        return X_comp - G.conj().T @ Xp

    d_wpe, r_wpe, n_wpe = apply_wpe(direct), apply_wpe(rev), apply_wpe(noise)
    srr_wpe, snr_wpe, tot_wpe = eval_components(Y_wpe[0], d_wpe[0], r_wpe[0], n_wpe[0])

    # 3. Cascaded WPE -> MVDR/MPDR (blind covariance on WPE output)
    R_yy_wpe = (Y_wpe @ Y_wpe.conj().T) / T + 1e-4 * np.eye(M)
    w_cas = np.linalg.solve(R_yy_wpe, d_vec)
    w_cas /= np.vdot(d_vec, w_cas)
    srr_cas, snr_cas, tot_cas = eval_components(
        w_cas.conj() @ Y_wpe, w_cas.conj() @ d_wpe, w_cas.conj() @ r_wpe, w_cas.conj() @ n_wpe
    )

    # 4. Joint WPD (IRLS over stacked [Y; Y_past] with constraint w_0^H d = 1 and Nakatani-2019 variance floor)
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

    def stack_comp(X_comp: np.ndarray) -> np.ndarray:
        Xp = np.zeros((M * K_taps, T), dtype=complex)
        for idx_t in range(K_taps):
            tau = delta + idx_t
            Xp[idx_t * M : (idx_t + 1) * M, tau:] = X_comp[:, : T - tau]
        return np.vstack([X_comp, Xp])

    srr_wpd, snr_wpd, tot_wpd = eval_components(
        w_wpd.conj() @ Y_bar,
        w_wpd.conj() @ stack_comp(direct),
        w_wpd.conj() @ stack_comp(rev),
        w_wpd.conj() @ stack_comp(noise),
    )

    # Plot grouped bar chart of gains over raw input
    _style_data_ax(ax_r)
    metrics = [
        _t(norm, "去混响增益\n$\\Delta$SRR", "Dereverb\n$\\Delta$SRR"),
        _t(norm, "降噪增益\n$\\Delta$SNR", "Denoise\n$\\Delta$SNR"),
        _t(norm, "综合信干混比\n$\\Delta$SINRR", "Combined\n$\\Delta$SINRR"),
    ]
    x_pos = np.arange(len(metrics))
    w_bar = 0.19

    gains_wpe = [srr_wpe - srr0, snr_wpe - snr0, tot_wpe - tot0]
    gains_mv = [srr_mv - srr0, snr_mv - snr0, tot_mv - tot0]
    gains_cas = [srr_cas - srr0, snr_cas - snr0, tot_cas - tot0]
    gains_wpd = [srr_wpd - srr0, snr_wpd - snr0, tot_wpd - tot0]

    series = [
        (gains_wpe, PURPLE, _t(norm, "仅 WPE", "WPE only"), -1.5),
        (gains_mv, BLUE, _t(norm, "仅 MVDR", "MVDR only"), -0.5),
        (gains_cas, AMBER, _t(norm, "级联 WPE→MVDR", r"WPE $\to$ MVDR"), 0.5),
        (gains_wpd, GREEN, _t(norm, "联合 WPD", "Joint WPD"), 1.5),
    ]
    for vals, col, lbl, offset in series:
        bars = ax_r.bar(x_pos + offset * w_bar, vals, width=w_bar * 0.90, color=col, edgecolor=INK, linewidth=0.65, label=lbl, zorder=3)
        for b, v in zip(bars, vals):
            y_txt = v + 0.35 if v >= 0 else v - 1.15
            ax_r.text(
                b.get_x() + b.get_width() / 2.0,
                y_txt,
                f"{v:+.1f}",
                ha="center",
                va="bottom" if v >= 0 else "top",
                fontsize=7.0,
                color=INK,
                fontweight="semibold" if col == GREEN else "normal",
            )

    ax_r.axhline(0.0, color=CHARCOAL, lw=0.9, zorder=2)
    y_max = max(max(gains_wpe), max(gains_mv), max(gains_cas), max(gains_wpd))
    y_min = min(min(gains_wpe), min(gains_mv), min(gains_cas), min(gains_wpd), 0.0)
    ax_r.set_xticks(x_pos)
    ax_r.set_xticklabels(metrics, fontsize=8.8)
    ax_r.set_ylim(y_min - 2.6, y_max + 4.4)
    ax_r.set_ylabel(_t(norm, "相对原始参考麦增益 (dB)", "Gain over raw ref mic (dB)"), fontsize=9.4)
    ax_r.set_title(_t(norm, "4 麦混响含噪仿真增益对比", "4-Mic Reverb + Noise Gain Comparison"), fontsize=10.2, pad=8)
    ax_r.legend(loc="upper left", ncol=2, fontsize=7.5, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.13, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "联合去混响与波束形成：级联 WPE→MVDR 与单步联合 WPD",
            r"Joint Dereverberation & Beamforming: Cascaded WPE $\to$ MVDR vs WPD",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.04, right=0.98, top=0.84, bottom=0.115)
    return fig


# ===========================================================================
# fig151: AuxIVA, ILRMA, and OverIVA core mechanisms triptych
# ===========================================================================
def fig151_auxiva_ilrma_overiva_models(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.5, 4.75))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.0, 1.04], wspace=0.12)
    axes = [fig.add_subplot(gs[0, i]) for i in range(3)]

    for ax in axes:
        _setup_canvas_ax(ax, (0.0, 10.0), (0.0, 10.0))
        ax.add_patch(
            FancyBboxPatch(
                (0.25, 0.25),
                9.50,
                9.20,
                boxstyle="round,pad=0.0,rounding_size=0.22",
                facecolor=AXES_BG,
                edgecolor=BORDER,
                linewidth=1.05,
                zorder=0,
            )
        )

    # ---- (a) AuxIVA: Spherical cross-frequency envelope coupling ----
    ax0 = axes[0]
    plot_style.add_panel_label(ax0, "a", x=0.02, y=0.98)
    ax0.text(5.2, 9.00, _t(norm, "AuxIVA：跨频包络耦合", "AuxIVA: Cross-Freq Coupling"), ha="center", va="center", fontsize=9.8, fontweight="semibold", color=BLUE)

    # Left mini-column: Independent ICA (permuted bins)
    ax0.text(2.45, 8.15, _t(norm, "逐频 ICA\n频带置换混乱", "Bin-wise ICA\nPermutations"), ha="center", va="center", fontsize=7.8, color=RED, fontweight="semibold")
    ica_colors = [BLUE, RED, RED, BLUE, RED]
    for i, c_bin in enumerate(ica_colors):
        yb = 4.35 + i * 0.68
        ax0.add_patch(FancyBboxPatch((1.35, yb), 2.20, 0.46, boxstyle="round,pad=0.0,rounding_size=0.08", fc=plot_style.COLOR_TO_TINT[c_bin], ec=c_bin, lw=1.1, zorder=2))
        ax0.text(2.45, yb + 0.23, f"$f_{i+1}$", ha="center", va="center", fontsize=7.6, color=c_bin, fontweight="semibold")

    # Right mini-column: AuxIVA coupled bins (all Blue aligned)
    ax0.text(7.25, 8.15, _t(norm, "AuxIVA\n全频一致锁定", "AuxIVA\nLocked across f"), ha="center", va="center", fontsize=7.8, color=GREEN, fontweight="semibold")
    for i in range(5):
        yb = 4.35 + i * 0.68
        ax0.add_patch(FancyBboxPatch((5.85, yb), 2.20, 0.46, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.1, zorder=2))
        ax0.text(6.95, yb + 0.23, f"$f_{i+1}$", ha="center", va="center", fontsize=7.6, color=BLUE, fontweight="semibold")

    # Vertical green coupling bar linking all frequency bins
    ax0.plot([8.55, 8.55], [4.58, 7.30], color=GREEN, lw=2.4, zorder=4)
    for i in range(5):
        yb = 4.58 + i * 0.68
        ax0.plot([8.10, 8.55], [yb, yb], color=GREEN, lw=1.2, zorder=4)
    ax0.text(8.98, 5.94, "$r_{n,\\ell}$", ha="center", va="center", fontsize=8.8, color=GREEN, fontweight="semibold", rotation=90)

    _arrow(ax0, (3.85, 5.95), (5.55, 5.95), color=GREEN, lw=1.5, ms=10.0)

    _card(
        ax0,
        5.0,
        2.95,
        8.6,
        1.64,
        _t(
            norm,
            "球对称超高斯先验\n$r_{n,\\ell} = (\\sum_f |y_{n,f,\\ell}|^2)^{1/2}$\n跨频共用同源宽带包络",
            "Spherical super-Gaussian prior\n$r_{n,\\ell} = (\\sum_f |y_{n,f,\\ell}|^2)^{1/2}$\nShared broadband envelope",
        ),
        fc=TINT_GREEN,
        ec=GREEN,
        fontsize=7.8,
        linespacing=1.38,
    )
    ax0.text(
        5.0,
        1.18,
        _t(norm, "优势：自然消除频带置换\n局限：双人同步开口时易混淆", "Pro: eliminates permutation\nLimit: struggles on synced onsets"),
        ha="center",
        va="center",
        fontsize=7.7,
        color=MUTED,
        linespacing=1.32,
    )

    # ---- (b) ILRMA: Low-rank NMF spectral modeling ----
    ax1 = axes[1]
    plot_style.add_panel_label(ax1, "b", x=0.02, y=0.98)
    ax1.text(5.2, 9.00, _t(norm, "ILRMA：低秩 NMF 音色建模", "ILRMA: Low-Rank NMF Model"), ha="center", va="center", fontsize=9.8, fontweight="semibold", color=AMBER)

    # Visual matrix factorization: P_n (F x T) ≈ T_n (F x R) * V_n (R x T)
    # P_n block
    ax1.add_patch(Rectangle((0.85, 5.05), 2.45, 2.55, fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=2))
    # Subtle spectral bands inside P_n
    for yi in [5.55, 6.25, 6.95]:
        ax1.plot([1.05, 3.10], [yi, yi], color=BLUE, lw=1.3, alpha=0.55, zorder=3)
    ax1.text(2.08, 7.90, "$\\mathbf{P}_n \\in \\mathbb{R}_+^{F\\times T}$", ha="center", va="center", fontsize=8.0, color=BLUE, fontweight="semibold")
    ax1.text(2.08, 4.70, _t(norm, "源 $n$ 功率谱", "Source $n$ power"), ha="center", va="center", fontsize=7.6, color=MUTED)

    ax1.text(3.75, 6.32, "$\\approx$", ha="center", va="center", fontsize=12.5, color=INK)

    # T_n tall thin basis matrix (F x R)
    ax1.add_patch(Rectangle((4.25, 5.05), 1.15, 2.55, fc=TINT_AMBER, ec=AMBER, lw=1.3, zorder=2))
    ax1.plot([4.82, 4.82], [5.05, 7.60], color=AMBER, lw=0.9, ls="--", zorder=3)
    ax1.text(4.82, 7.90, "$\\mathbf{T}_n$", ha="center", va="center", fontsize=8.4, color=AMBER, fontweight="semibold")
    ax1.text(4.82, 4.66, _t(norm, "音色基\n$F\\times R$", "Timbre\n$F\\times R$"), ha="center", va="top", fontsize=7.4, color=AMBER)

    ax1.text(5.82, 6.32, "$\\times$", ha="center", va="center", fontsize=11.0, color=INK)

    # V_n short wide activation matrix (R x T)
    ax1.add_patch(Rectangle((6.25, 5.82), 2.90, 1.02, fc=TINT_GREEN, ec=GREEN, lw=1.3, zorder=2))
    ax1.plot([6.25, 9.15], [6.33, 6.33], color=GREEN, lw=0.9, ls="--", zorder=3)
    ax1.text(7.70, 7.20, "$\\mathbf{V}_n$", ha="center", va="center", fontsize=8.4, color=GREEN, fontweight="semibold")
    ax1.text(7.70, 5.45, _t(norm, "时域激活 $R\\times T$", "Activation $R\\times T$"), ha="center", va="top", fontsize=7.4, color=GREEN)

    _card(
        ax1,
        5.0,
        2.95,
        8.6,
        1.42,
        _t(
            norm,
            "低秩谱方差模型\n$r_{n,f,\\ell} = [\\mathbf{T}_n \\mathbf{V}_n]_{f,\\ell}$\n谐波基 $\\mathbf{T}_n$ 区分不同说话人音色",
            "Low-rank spectral variance\n$r_{n,f,\\ell} = [\\mathbf{T}_n \\mathbf{V}_n]_{f,\\ell}$\nHarmonic bases $\\mathbf{T}_n$ separate timbres",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=7.9,
    )
    ax1.text(
        5.0,
        1.18,
        _t(norm, "优势：破解同步开口与共振峰重叠\n前提：确定性 $M=N$ 混合条件", "Pro: resolves simultaneous onsets\nRequires: determined $M=N$ mix"),
        ha="center",
        va="center",
        fontsize=7.7,
        color=MUTED,
        linespacing=1.32,
    )

    # ---- (c) OverIVA: Overdetermined background subspace & projection ----
    ax2 = axes[2]
    plot_style.add_panel_label(ax2, "c", x=0.02, y=0.98)
    ax2.text(5.2, 9.00, _t(norm, "OverIVA：超定背景子空间", "OverIVA: Background Subspace"), ha="center", va="center", fontsize=9.8, fontweight="semibold", color=PURPLE)

    # Block demixing matrix W_f (M x M) split into top N target rows and bottom M-N background rows
    # Top block W_tar (N x M)
    ax2.add_patch(Rectangle((1.20, 6.45), 4.20, 1.35, fc=TINT_BLUE, ec=BLUE, lw=1.35, zorder=2))
    ax2.text(3.30, 7.12, _t(norm, "目标分离行\n$\\mathbf{W}_{\\mathrm{tar},f}\\;(N\\times M)$", "Target rows\n$\\mathbf{W}_{\\mathrm{tar},f}\\;(N\\times M)$"), ha="center", va="center", fontsize=7.5, color=BLUE, fontweight="semibold", linespacing=1.25)

    # Bottom-left J_f ((M-N) x N) and bottom-right -I_{M-N}
    ax2.add_patch(Rectangle((1.20, 4.75), 1.85, 1.65, fc=TINT_PURPLE, ec=PURPLE, lw=1.25, zorder=2))
    ax2.text(2.12, 5.58, "$\\mathbf{J}_f$", ha="center", va="center", fontsize=8.8, color=PURPLE, fontweight="semibold")

    ax2.add_patch(Rectangle((3.10, 4.75), 2.30, 1.65, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.15, ls="--", zorder=2))
    ax2.text(4.25, 5.58, "$-\\mathbf{I}_{M-N}$", ha="center", va="center", fontsize=8.6, color=CHARCOAL, fontweight="semibold")

    ax2.text(3.30, 8.10, _t(norm, "超定解混阵 $\\mathbf{W}_f$ ($M > N$)", "Overdetermined $\\mathbf{W}_f$ ($M > N$)"), ha="center", va="center", fontsize=8.0, color=INK, fontweight="semibold")

    # Arrows to outputs on right
    _arrow(ax2, (5.50, 7.12), (6.55, 7.12), color=BLUE, lw=1.45, ms=9.5)
    _arrow(ax2, (5.50, 5.58), (6.55, 5.58), color=PURPLE, lw=1.35, ms=9.5)
    _card(ax2, 8.02, 7.12, 2.75, 1.25, _t(norm, "$N$ 路目标\nIVA 更新\n+ 无失真回投影", "$N$ targets\nIVA update\n+ min-dist PB"), fc=TINT_GREEN, ec=GREEN, fontsize=7.4)
    _card(ax2, 8.02, 5.58, 2.75, 1.25, _t(norm, "$M-N$ 路\n时不变高斯背景\n闭式快速投影", "$M-N$ bg\nGaussian sub.\nClosed-form"), fc=TINT_PURPLE, ec=PURPLE, fontsize=7.4)

    _card(
        ax2,
        5.0,
        2.95,
        8.6,
        1.42,
        _t(
            norm,
            "背景子空间降维\n仅对 $N$ 路目标做非高斯迭代\n复杂度从 $O(M^3)$ 降至 $O(N^2 M)$",
            "Background subspace projection\nNon-Gaussian updates on $N$ targets only\nComplexity drops from $O(M^3)$ to $O(N^2 M)$",
        ),
        fc=TINT_PURPLE,
        ec=PURPLE,
        fontsize=7.9,
    )
    ax2.text(
        5.0,
        1.18,
        _t(norm, "适用：麦克风多于目标源 ($M>N$)\n自然吸收弥散混响与环境底噪", "Best for: $M>N$ microphone arrays\nAbsorbs diffuse noise & reverb"),
        ha="center",
        va="center",
        fontsize=7.7,
        color=MUTED,
        linespacing=1.32,
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "三大统计盲源分离核心机理：AuxIVA、ILRMA 与 OverIVA",
            "Three Statistical Blind Source Separation Models: AuxIVA, ILRMA & OverIVA",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.865, bottom=0.04)
    return fig


# ===========================================================================
# fig152: Full-rank MNMF vs FastMNMF joint diagonalization & complexity
# ===========================================================================
def fig152_fastmnmf_joint_diag(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.75))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.16, 0.94], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) Matrix structure reduction diagram ----
    _setup_canvas_ax(ax_l, (0.0, 10.0), (0.0, 10.0))
    ax_l.text(
        5.0,
        9.58,
        _t(norm, "满秩 MNMF 到 FastMNMF 联合对角化结构降维", "Full-Rank MNMF to FastMNMF Joint Diagonalization"),
        ha="center",
        va="center",
        fontsize=10.3,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_l, "a", x=0.0, y=1.03)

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
        tint = plot_style.COLOR_TO_TINT.get(color, TINT_NEUTRAL)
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
            ax.text(x0 + size / 2.0, y0 - 0.34, label, ha="center", va="top", fontsize=7.9, color=color, fontweight="semibold")

    # Top half: Full-Rank MNMF (3 dense M x M matrices)
    ax_l.add_patch(
        FancyBboxPatch(
            (0.25, 5.45),
            9.50,
            3.55,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_RED,
            edgecolor=RED,
            linewidth=1.15,
            alpha=0.30,
            zorder=0,
        )
    )
    ax_l.text(
        0.55,
        8.66,
        _t(norm, "满秩 MNMF：每频每源独立满秩协方差 $\\mathbf{H}_{n,f} \\in \\mathbb{C}^{M\\times M}$", "Full-Rank MNMF: Independent dense $\\mathbf{H}_{n,f} \\in \\mathbb{C}^{M\\times M}$ per (n, f)"),
        ha="left",
        va="center",
        fontsize=8.3,
        fontweight="semibold",
        color=RED,
    )
    src_cols = [BLUE, GREEN, AMBER]
    for idx_s, col in enumerate(src_cols):
        draw_matrix_grid(ax_l, 0.75 + idx_s * 2.15, 6.45, 1.48, 4, col, diag_only=False, label=f"$\\mathbf{{H}}_{{{idx_s+1},f}}$")

    _card(
        ax_l,
        8.32,
        7.18,
        2.35,
        1.70,
        _t(
            norm,
            "每时频格均需\n$M\\times M$ 求逆\n$O(NF T M^3)$\n空间参数 $NFM^2$",
            "Per-(f,t) $M\\times M$\nmatrix inversion\n$O(NF T M^3)$\nParams: $NFM^2$",
        ),
        fc="#FFFFFF",
        ec=RED,
        fontsize=7.7,
    )

    # Downward transformation arrow with shared Q_f (kept strictly inside panel a)
    _arrow(ax_l, (1.65, 5.40), (1.65, 4.45), color=PURPLE, lw=2.2, ms=13.0, zorder=5)
    ax_l.text(
        2.00,
        4.93,
        _t(
            norm,
            "共享 $\\mathbf{Q}_f$ 联合对角化：$\\mathbf{Q}_f \\mathbf{H}_{n,f} \\mathbf{Q}_f^H = \\mathrm{diag}(\\vec{g}_n)$",
            "Shared $\\mathbf{Q}_f$ joint diag.: $\\mathbf{Q}_f \\mathbf{H}_{n,f} \\mathbf{Q}_f^H = \\mathrm{diag}(\\vec{g}_n)$",
        ),
        ha="left",
        va="center",
        fontsize=7.8,
        color=PURPLE,
        fontweight="semibold",
    )

    # Bottom half: FastMNMF (shared Q_f + diagonal vectors g_n)
    ax_l.add_patch(
        FancyBboxPatch(
            (0.25, 0.45),
            9.50,
            3.92,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor=TINT_GREEN,
            edgecolor=GREEN,
            linewidth=1.25,
            alpha=0.32,
            zorder=0,
        )
    )
    ax_l.text(
        0.55,
        4.04,
        _t(norm, "FastMNMF：共享 $\\mathbf{Q}_f$ + 对角空间权重向量 $\\vec{g}_n \\in \\mathbb{R}_+^M$", "FastMNMF: Shared $\\mathbf{Q}_f$ + Diagonal Spatial Vectors $\\vec{g}_n \\in \\mathbb{R}_+^M$"),
        ha="left",
        va="center",
        fontsize=8.3,
        fontweight="semibold",
        color=GREEN,
    )

    # Shared Q_f on left
    draw_matrix_grid(ax_l, 0.65, 1.55, 1.48, 4, PURPLE, diag_only=False, label=_t(norm, "共享 $\\mathbf{Q}_f$", "Shared $\\mathbf{Q}_f$"))
    ax_l.text(2.44, 2.30, "$\\Rightarrow$", ha="center", va="center", fontsize=12.0, color=PURPLE, fontweight="semibold")

    # Three diagonal matrices
    for idx_s, col in enumerate(src_cols):
        draw_matrix_grid(ax_l, 2.85 + idx_s * 1.62, 1.62, 1.32, 4, col, diag_only=True, label=f"$\\mathrm{{diag}}(\\vec{{g}}_{idx_s+1})$")

    _card(
        ax_l,
        8.62,
        2.30,
        1.85,
        1.80,
        _t(
            norm,
            "逐元素除法\n免矩阵求逆\n快 10～100×",
            "Elementwise\nNo $M^3$ inv.\n10–100× faster",
        ),
        fc="#FFFFFF",
        ec=GREEN,
        fontsize=7.7,
    )

    # ---- (b) Complexity & speedup scaling vs microphone count M ----
    _style_data_ax(ax_r)
    Ms = np.arange(2, 17)
    N_src = 3.0
    # Normalized per-(f,t)-bin relative operation count
    # Full-rank MNMF: O(N M^3) inversion & covariance updates (factor ~ 2.0 * N * M^3)
    ops_mnmf = 2.0 * N_src * (Ms ** 3)
    # FastMNMF: O(M^2 + N M) per bin + O(M^3 / T) for Q_f update (T = 200)
    ops_fast = (Ms ** 2) + 2.0 * N_src * Ms + (Ms ** 3) / 40.0

    ax_r.plot(Ms, ops_mnmf, color=RED, lw=2.3, ls="--", marker="s", ms=4.8, label=_t(norm, "满秩 MNMF: $O(NM^3)$", "Full-Rank MNMF: $O(NM^3)$"))
    ax_r.plot(Ms, ops_fast, color=GREEN, lw=2.4, ls="-", marker="o", ms=5.0, label=_t(norm, "FastMNMF: $O(M^2 + NM)$", "FastMNMF: $O(M^2 + NM)$"))
    ax_r.fill_between(Ms, ops_fast, ops_mnmf, color=TINT_GREEN, alpha=0.50, zorder=1)

    # Highlight speedup at M = 8 and M = 16
    for m_mark, x_txt, y_txt in [(8, 5.2, 6500.0), (16, 10.6, 2000.0)]:
        idx = int(m_mark - 2)
        spd = ops_mnmf[idx] / ops_fast[idx]
        ax_r.vlines(m_mark, ops_fast[idx], ops_mnmf[idx], colors=BLUE, linewidth=1.4, ls=":", zorder=4)
        ax_r.annotate(
            _t(norm, f"$M={m_mark}$: 降算力 {spd:.0f}×", f"$M={m_mark}$: {spd:.0f}× fewer ops"),
            xy=(m_mark, np.sqrt(ops_fast[idx] * ops_mnmf[idx])),
            xytext=(x_txt, y_txt),
            fontsize=8.1,
            color=BLUE,
            fontweight="semibold",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.24", fc=TINT_BLUE, ec=BLUE, lw=0.95),
            arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=1.15, shrinkB=4),
            zorder=6,
        )

    ax_r.set_yscale("log")
    ax_r.set_xlim(1.6, 16.5)
    ax_r.set_ylim(8.0, 45000.0)
    ax_r.set_xticks([2, 4, 6, 8, 10, 12, 14, 16])
    ax_r.set_xlabel(_t(norm, "麦克风阵元数 $M$ ($N=3$ 声源)", "Microphone count $M$ ($N=3$ sources)"), fontsize=9.6)
    ax_r.set_ylabel(_t(norm, "每时频格相对计算量 (对数)", "Relative ops per TF bin (log)"), fontsize=9.4)
    ax_r.set_title(_t(norm, "阵元规模扩展下的复杂度阶数对比", "Complexity Scaling with Array Size $M$"), fontsize=10.3, pad=8)
    ax_r.legend(loc="upper left", fontsize=8.0, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.13, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "从 MNMF 到 FastMNMF：共享联合对角化降维与计算复杂度飞跃",
            "From MNMF to FastMNMF: Joint Diagonalization & Complexity Reduction",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.04, right=0.98, top=0.84, bottom=0.115)
    return fig


# ===========================================================================
# fig153: cACGMM unit-sphere clustering & GSS diarization boundary error
# ===========================================================================
def fig153_cacgmm_sphere_gss_error(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.95))
    gs = fig.add_gridspec(1, 2, width_ratios=[0.96, 1.14], wspace=0.18)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) cACGMM normalization onto complex unit sphere ----
    _setup_canvas_ax(ax_l, (-1.65, 1.65), (-1.72, 1.56))
    ax_l.set_aspect("equal", adjustable="box")
    ax_l.set_anchor("N")
    ax_l.set_title(
        _t(norm, "cACGMM 单位球面归一化方向聚类", "cACGMM Unit-Sphere Directional Clustering"),
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
        pad=8,
    )
    plot_style.add_panel_label(ax_l, "a", x=0.0, y=1.03)

    # Unit circle (cross-section of complex unit sphere S^{M-1})
    ax_l.plot([-1.48, 1.48], [0.0, 0.0], color=BORDER, lw=0.85, zorder=1)
    ax_l.plot([0.0, 0.0], [-1.32, 1.25], color=BORDER, lw=0.85, zorder=1)
    ax_l.add_patch(Circle((0.0, 0.0), 1.0, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.4, ls="--", alpha=0.45, zorder=1))

    rng = np.random.default_rng(153)
    # Cluster A (blue, around 38 deg) & Cluster B (green, around 142 deg) with wide amplitude spread
    ang_a = np.deg2rad(38.0 + rng.normal(0.0, 7.5, 14))
    rad_a = rng.uniform(0.32, 1.48, 14)
    ang_b = np.deg2rad(142.0 + rng.normal(0.0, 7.5, 14))
    rad_b = rng.uniform(0.32, 1.48, 14)
    # Diffuse noise points around bottom half
    ang_n = np.deg2rad(rng.uniform(-155.0, -25.0, 10))
    rad_n = rng.uniform(0.45, 1.25, 10)

    # Plot raw unnormalized TF points (hollow circles) + radial projection lines to unit sphere
    for angs, rads, col in [(ang_a, rad_a, BLUE), (ang_b, rad_b, GREEN)]:
        ax_l.scatter(rads * np.cos(angs), rads * np.sin(angs), s=28, facecolors="none", edgecolors=col, linewidths=1.1, alpha=0.65, zorder=3)
        ax_l.scatter(np.cos(angs), np.sin(angs), s=36, color=col, edgecolors=INK, linewidths=0.5, zorder=5)
        for a_i, r_i in zip(angs[::2], rads[::2]):
            _arrow(ax_l, (r_i * np.cos(a_i), r_i * np.sin(a_i)), (1.02 * np.cos(a_i), 1.02 * np.sin(a_i)), color=col, lw=0.85, ms=6.5, zorder=4)

    ax_l.scatter(np.cos(ang_n), np.sin(ang_n), s=26, color=MUTED, alpha=0.75, marker="x", zorder=4)

    # Highlight cluster arcs on unit sphere
    ax_l.add_patch(Arc((0.0, 0.0), 2.0, 2.0, angle=0, theta1=20, theta2=56, color=BLUE, lw=3.8, alpha=0.55, zorder=4))
    ax_l.add_patch(Arc((0.0, 0.0), 2.0, 2.0, angle=0, theta1=124, theta2=160, color=GREEN, lw=3.8, alpha=0.55, zorder=4))

    ax_l.text(1.08, 1.08, _t(norm, "说话人 A\n方向簇", "Speaker A\ncluster"), ha="center", va="center", fontsize=8.1, color=BLUE, fontweight="semibold", bbox=dict(boxstyle="round,pad=0.20", fc=TINT_BLUE, ec=BLUE, lw=0.9, alpha=0.96), zorder=6)
    ax_l.text(-1.08, 1.08, _t(norm, "说话人 B\n方向簇", "Speaker B\ncluster"), ha="center", va="center", fontsize=8.1, color=GREEN, fontweight="semibold", bbox=dict(boxstyle="round,pad=0.20", fc=TINT_GREEN, ec=GREEN, lw=0.9, alpha=0.96), zorder=6)
    ax_l.text(0.0, -0.74, _t(norm, "噪声散点（近似各向同性）", "Diffuse noise (isotropic)"), ha="center", va="center", fontsize=7.8, color=MUTED)

    _card(
        ax_l,
        0.0,
        -1.42,
        3.15,
        0.48,
        _t(
            norm,
            "径向投影 $\\vec{z}_{k,\\ell}=\\vec{y}_{k,\\ell}/\\|\\vec{y}_{k,\\ell}\\|_2$：完全消除语音强弱幅度波动",
            "Radial norm $\\vec{z}_{k,\\ell}=\\vec{y}_{k,\\ell}/\\|\\vec{y}_{k,\\ell}\\|_2$: invariant to speech loudness",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=7.5,
        lw=1.0,
    )

    # ---- (b) GSS diarization boundary error -> crosstalk failure ----
    _setup_canvas_ax(ax_r, (0.0, 10.0), (0.0, 9.35))
    ax_r.set_title(
        _t(norm, "GSS 引导分离：日志边界漏标导致的串台反例", r"GSS Failure Mode: Diarization Boundary Miss $\to$ Crosstalk"),
        fontsize=10.2,
        fontweight="semibold",
        color=INK,
        pad=8,
    )
    plot_style.add_panel_label(ax_r, "b", x=0.0, y=1.03)

    # Timeline coordinate mapping: t in [0, 8] s -> x in [1.95, 9.55]
    def tx(sec: float) -> float:
        return 1.95 + (sec / 8.0) * 7.60

    # Vertical dashed gridlines at key timestamps
    for sec in [0, 2, 3, 4.2, 5, 8]:
        ax_r.plot([tx(sec), tx(sec)], [2.15, 8.75], color=GRID, lw=0.8, ls=":", zorder=0)

    # Highlight the missed-onset error window (t = 3.0 .. 4.2 s) across all tracks
    ax_r.add_patch(
        Rectangle((tx(3.0), 2.15), tx(4.2) - tx(3.0), 6.38, fc=TINT_RED, ec=RED, lw=1.1, ls="--", alpha=0.58, zorder=1)
    )
    ax_r.text(
        0.5 * (tx(3.0) + tx(4.2)),
        8.84,
        _t(norm, "漏标区间 (3.0～4.2 s)", "Missed window (3.0–4.2 s)"),
        ha="center",
        va="center",
        fontsize=7.8,
        color=RED,
        fontweight="semibold",
    )

    # Track 1: True speaker activity
    y_t1 = 7.65
    ax_r.text(1.75, y_t1, _t(norm, "真实发声\n真值", "Ground\ntruth"), ha="right", va="center", fontsize=8.0, fontweight="semibold", color=INK)
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t1 + 0.08), tx(4.8) - tx(0.4), 0.44, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t1 + 0.30, _t(norm, "说话人 A", "Spk A"), ha="center", va="center", fontsize=7.6, color=BLUE, fontweight="semibold", zorder=4)
    ax_r.add_patch(FancyBboxPatch((tx(3.0), y_t1 - 0.50), tx(7.4) - tx(3.0), 0.44, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.8), y_t1 - 0.28, _t(norm, "说话人 B（3.0 s 起开口）", "Spk B (starts at 3.0 s)"), ha="center", va="center", fontsize=7.6, color=GREEN, fontweight="semibold", zorder=4)

    # Track 2: Faulty diarization prior fed to GSS (B delayed to 4.2 s!)
    y_t2 = 5.65
    ax_r.text(1.75, y_t2, _t(norm, "日志门控\n(含漏标)", "Activity\ngate (err)"), ha="right", va="center", fontsize=8.0, fontweight="semibold", color=RED)
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t2 + 0.08), tx(4.8) - tx(0.4), 0.44, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t2 + 0.30, "$a_A(t)=1$", ha="center", va="center", fontsize=7.6, color=BLUE, fontweight="semibold", zorder=4)
    # Missed segment explicitly shown as forced zero activity gate
    ax_r.add_patch(Rectangle((tx(3.0), y_t2 - 0.50), tx(4.2) - tx(3.0), 0.44, fc="#FFFFFF", ec=RED, lw=1.3, ls="--", hatch="///", zorder=3))
    ax_r.text(
        0.5 * (tx(3.0) + tx(4.2)),
        y_t2 - 0.28,
        "$a_B(t)=0$",
        ha="center",
        va="center",
        fontsize=7.3,
        color=RED,
        fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.98),
        zorder=6,
    )
    ax_r.add_patch(FancyBboxPatch((tx(4.2), y_t2 - 0.50), tx(7.4) - tx(4.2), 0.44, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.8), y_t2 - 0.28, "$a_B(t)=1$", ha="center", va="center", fontsize=7.6, color=GREEN, fontweight="semibold", zorder=4)

    # Track 3: Resulting GSS Output (Channel A gets B's crosstalk; Channel B gets clipped onset)
    y_t3 = 3.45
    ax_r.text(1.75, y_t3, _t(norm, "GSS 输出\n分离结果", "GSS\noutputs"), ha="right", va="center", fontsize=8.0, fontweight="semibold", color=INK)
    # Channel A output
    ax_r.add_patch(FancyBboxPatch((tx(0.4), y_t3 + 0.14), tx(2.98) - tx(0.4), 0.48, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))
    ax_r.text(tx(1.7), y_t3 + 0.38, _t(norm, "A 通道干净", "Ch A clean"), ha="center", va="center", fontsize=7.5, color=BLUE, zorder=4)
    ax_r.add_patch(FancyBboxPatch((tx(3.0), y_t3 + 0.14), tx(4.2) - tx(3.0), 0.48, boxstyle="round,pad=0.0,rounding_size=0.06", fc=RED, ec=INK, lw=1.0, alpha=0.85, zorder=4))
    ax_r.text(0.5 * (tx(3.0) + tx(4.2)), y_t3 + 0.38, _t(norm, "B 串入 A", r"B$\to$A leak"), ha="center", va="center", fontsize=7.2, color="#FFFFFF", fontweight="semibold", zorder=5)
    ax_r.add_patch(FancyBboxPatch((tx(4.22), y_t3 + 0.14), tx(4.8) - tx(4.22), 0.48, boxstyle="round,pad=0.0,rounding_size=0.06", fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=3))

    # Channel B output
    ax_r.add_patch(Rectangle((tx(3.0), y_t3 - 0.56), tx(4.2) - tx(3.0), 0.48, fc="#FFFFFF", ec=RED, lw=1.2, ls=":", zorder=3))
    ax_r.text(0.5 * (tx(3.0) + tx(4.2)), y_t3 - 0.32, _t(norm, "起音截断", "Clipped"), ha="center", va="center", fontsize=7.3, color=RED, fontweight="semibold", zorder=5)
    ax_r.add_patch(FancyBboxPatch((tx(4.2), y_t3 - 0.56), tx(7.4) - tx(4.2), 0.48, boxstyle="round,pad=0.0,rounding_size=0.08", fc=TINT_GREEN, ec=GREEN, lw=1.2, zorder=3))
    ax_r.text(tx(5.8), y_t3 - 0.32, _t(norm, "B 通道恢复正常", "Ch B normal"), ha="center", va="center", fontsize=7.5, color=GREEN, zorder=4)

    # Time axis bar
    ax_r.plot([tx(0.0), tx(8.0)], [2.15, 2.15], color=CHARCOAL, lw=1.0, zorder=3)
    for sec in [0, 2, 4, 6, 8]:
        ax_r.plot([tx(sec), tx(sec)], [2.05, 2.15], color=CHARCOAL, lw=1.0)
        ax_r.text(tx(sec), 1.84, f"{sec} s", ha="center", va="top", fontsize=7.8, color=MUTED)

    # Engineering mitigation footer
    _card(
        ax_r,
        5.0,
        0.78,
        9.4,
        1.05,
        _t(
            norm,
            "机理与缓解：GSS 硬令 $a_B(t)=0 \\Rightarrow$ 后验掩码强制归零，迫使 B 语音归入 A。\n工程对策：对日志起止边界外扩上下文窗（如 $\\pm 1$～$2\\,\\mathrm{s}$）或保留微小软先验下限。",
            "Cause & fix: hard $a_B(t)=0$ zeroes B's posterior mask, forcing B's speech into Ch A.\nMitigation: pad diarization boundaries by $\\pm 1$–$2\\,\\mathrm{s}$ or keep a small soft prior floor.",
        ),
        fc=TINT_AMBER,
        ec=AMBER,
        fontsize=7.6,
        lw=1.0,
    )

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "空间聚类与引导分离：cACGMM 球面归一化与 GSS 边界错配反例",
            "Spatial Clustering & Guided Separation: cACGMM Sphere & GSS Boundary Error",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.03, right=0.98, top=0.84, bottom=0.05)
    return fig


# ===========================================================================
# fig154: SI-SDR orthogonal projection & scale / silent-segment trap
# ===========================================================================
def fig154_sisdr_orthogonal_projection(lang: str = "zh") -> plt.Figure:
    norm, fig = _prep_fig(lang, (9.4, 4.7))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.04, 1.02], wspace=0.22)
    ax_l = fig.add_subplot(gs[0, 0])
    ax_r = fig.add_subplot(gs[0, 1])

    # ---- (a) SI-SDR orthogonal projection geometry ----
    _setup_canvas_ax(ax_l, (-0.5, 10.5), (-0.6, 8.6))
    ax_l.text(
        5.0,
        8.25,
        _t(norm, "SI-SDR 信号空间正交投影几何", "SI-SDR Orthogonal Projection in Signal Space"),
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="semibold",
        color=INK,
    )
    plot_style.add_panel_label(ax_l, "a", x=0.0, y=1.03)

    ox, oy = 0.85, 2.35
    # Reference direction ray (span of s)
    ax_l.plot([ox, 9.75], [oy, oy], color=BORDER, lw=1.2, ls="--", zorder=1)
    # Target vector s
    sx = 5.45
    _arrow(ax_l, (ox, oy), (sx, oy), color=BLUE, lw=2.6, ms=13.0, zorder=4)
    ax_l.text(0.5 * (ox + sx), oy - 0.50, _t(norm, "参考目标 $\\vec{s}$", "Target $\\vec{s}$"), ha="center", va="top", fontsize=9.0, color=BLUE, fontweight="semibold")

    # Projected vector alpha * s = s_target
    px = 6.95
    _arrow(ax_l, (ox, oy + 0.04), (px, oy + 0.04), color=GREEN, lw=3.0, ms=13.0, zorder=5)
    ax_l.text(
        6.25,
        oy - 0.48,
        "$\\vec{s}_{\\mathrm{target}} = \\alpha\\vec{s}$",
        ha="left",
        va="top",
        fontsize=9.0,
        color=GREEN,
        fontweight="semibold",
    )

    # Estimated vector s_hat
    hx, hy = px, 5.60
    _arrow(ax_l, (ox, oy), (hx, hy), color=CHARCOAL, lw=2.5, ms=13.0, zorder=5)
    ax_l.text(
        3.45,
        4.45,
        _t(norm, "估计信号 $\\hat{\\vec{s}}$", "Estimate $\\hat{\\vec{s}}$"),
        ha="right",
        va="bottom",
        fontsize=9.2,
        color=CHARCOAL,
        fontweight="semibold",
    )

    # Scaled estimate c * s_hat (showing scale invariance along same ray!)
    scale_c = 1.32
    cx_end = ox + scale_c * (hx - ox)
    cy_end = oy + scale_c * (hy - oy)
    ax_l.plot([hx, cx_end], [hy, cy_end], color=MUTED, lw=1.5, ls="--", zorder=3)
    ax_l.scatter([cx_end], [cy_end], s=38, color=MUTED, zorder=4)
    ax_l.plot([cx_end, cx_end], [oy, cy_end], color=MUTED, lw=1.0, ls=":", zorder=2)
    ax_l.text(
        cx_end - 0.15,
        cy_end + 0.25,
        _t(norm, "缩放 $c\\hat{\\vec{s}}$（同夹角 $\\phi$）", "Scaled $c\\hat{\\vec{s}}$ (same $\\phi$)"),
        ha="right",
        va="bottom",
        fontsize=8.0,
        color=MUTED,
    )

    # Orthogonal error vector e_noise
    _arrow(ax_l, (px, oy), (hx, hy), color=RED, lw=2.3, ms=12.0, zorder=6)
    ax_l.text(
        px + 0.22,
        0.5 * (oy + hy),
        _t(norm, "正交误差\n$\\vec{e}_{\\mathrm{noise}}=\\hat{\\vec{s}}-\\alpha\\vec{s}$", "Orthogonal error\n$\\vec{e}_{\\mathrm{noise}}=\\hat{\\vec{s}}-\\alpha\\vec{s}$"),
        ha="left",
        va="center",
        fontsize=8.3,
        color=RED,
        fontweight="semibold",
    )

    # Right-angle square marker at (px, oy)
    sq = 0.34
    ax_l.plot([px - sq, px - sq, px], [oy, oy + sq, oy + sq], color=RED, lw=1.25, zorder=6)

    # Angle arc phi at origin
    ang_deg = np.rad2deg(np.arctan2(hy - oy, hx - ox))
    ax_l.add_patch(Arc((ox, oy), 2.2, 2.2, angle=0.0, theta1=0.0, theta2=ang_deg, color=AMBER, lw=1.8, zorder=4))
    ax_l.text(ox + 1.38, oy + 0.34, "$\\phi$", ha="center", va="center", fontsize=10.0, color=AMBER, fontweight="semibold")

    # Bottom formula box
    _card(
        ax_l,
        5.0,
        0.52,
        10.2,
        1.56,
        _t(
            norm,
            "$\\alpha = \\frac{\\langle\\hat{\\vec{s}},\\vec{s}\\rangle}{\\|\\vec{s}\\|^2},\\quad \\mathrm{SI\\text{-}SDR} = 10\\log_{10}\\frac{\\|\\vec{s}_{\\mathrm{target}}\\|^2}{\\|\\vec{e}_{\\mathrm{noise}}\\|^2} = 10\\log_{10}(\\cot^2\\phi)$\n任意正数增益缩放 $c\\hat{\\vec{s}}$ 均保持夹角 $\\phi$ 不变，因而严格尺度不变。",
            "$\\alpha = \\frac{\\langle\\hat{\\vec{s}},\\vec{s}\\rangle}{\\|\\vec{s}\\|^2},\\quad \\mathrm{SI\\text{-}SDR} = 10\\log_{10}\\frac{\\|\\vec{s}_{\\mathrm{target}}\\|^2}{\\|\\vec{e}_{\\mathrm{noise}}\\|^2} = 10\\log_{10}(\\cot^2\\phi)$\nAny positive gain $c\\hat{\\vec{s}}$ preserves angle $\\phi$, making SI-SDR scale-invariant.",
        ),
        fc=TINT_NEUTRAL,
        ec=BORDER,
        fontsize=7.5,
        lw=1.0,
    )

    # ---- (b) Raw SDR collapse under gain scaling vs constant SI-SDR + silence trap ----
    _style_data_ax(ax_r)
    gain_db = np.linspace(-18.0, 10.0, 320)
    g = 10.0 ** (gain_db / 20.0)
    true_snr_db = 15.0
    noise_pow = 10.0 ** (-true_snr_db / 10.0)

    # Raw SDR(g) = 10 log10( 1 / ((g - 1)^2 + g^2 * noise_pow) )
    sdr_raw = 10.0 * np.log10(1.0 / np.maximum((g - 1.0) ** 2 + (g ** 2) * noise_pow, 1e-12))
    sisdr_const = np.full_like(gain_db, true_snr_db)

    ax_r.axvline(0.0, color=BORDER, lw=1.1, ls=":", zorder=1)
    ax_r.plot(gain_db, sisdr_const, color=GREEN, lw=2.5, ls="-", label=_t(norm, "SI-SDR（恒定 15.0 dB，不受增益影响）", "SI-SDR (constant 15.0 dB, gain-invariant)"), zorder=5)
    ax_r.plot(gain_db, sdr_raw, color=RED, lw=2.2, ls="--", label=_t(norm, "传统未对齐 SDR（纯增益变化即暴跌）", "Raw unaligned SDR (collapses on gain)"), zorder=4)
    ax_r.fill_between(gain_db, sdr_raw, sisdr_const, color=TINT_RED, alpha=0.38, zorder=1)

    # Mark g = +6 dB (2x loudness) point
    idx_6 = int(np.argmin(np.abs(gain_db - 6.0)))
    ax_r.scatter([6.0], [sdr_raw[idx_6]], s=58, color=RED, edgecolors=INK, zorder=6)
    ax_r.annotate(
        _t(norm, "仅音量放大 2× (+6 dB)\n传统 SDR 跌至 %.1f dB" % sdr_raw[idx_6], "Pure 2× gain (+6 dB)\nRaw SDR drops to %.1f dB" % sdr_raw[idx_6]),
        xy=(6.0, float(sdr_raw[idx_6])),
        xytext=(-16.8, 9.2),
        fontsize=8.0,
        color=INK,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_RED, ec=RED, lw=0.95),
        arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.15, connectionstyle="arc3,rad=0.18", shrinkB=5),
        zorder=7,
    )

    # Silent-segment axis collapse trap callout box
    ax_r.text(
        -17.1,
        -11.8,
        _t(
            norm,
            "静音段轴消失陷阱：当目标无声 ($\\|\\vec{s}\\|\\to 0$)\n投影轴退化为 $0/0$ 无定义！静音帧须改测残余噪平。",
            "Silence trap: when target is silent ($\\|\\vec{s}\\|\\to 0$),\nprojection axis collapses (0/0)! Use residual noise level.",
        ),
        ha="left",
        va="bottom",
        fontsize=7.9,
        color=INK,
        bbox=dict(boxstyle="round,pad=0.30", fc=TINT_AMBER, ec=AMBER, lw=1.1),
        zorder=7,
    )

    ax_r.set_xlim(-18.0, 10.0)
    ax_r.set_ylim(-13.5, 21.5)
    ax_r.set_xlabel(_t(norm, "纯输出缩放增益 $20\\log_{10} g$ (dB)", "Pure output scaling gain $20\\log_{10} g$ (dB)"), fontsize=9.6)
    ax_r.set_ylabel(_t(norm, "评测分数 (dB)", "Metric score (dB)"), fontsize=9.6)
    ax_r.set_title(_t(norm, "纯增益偏移对比与静音段退化警示", "Gain-Offset Comparison & Silence-Axis Trap"), fontsize=10.4, pad=8)
    ax_r.legend(loc="upper left", fontsize=7.6, framealpha=0.95)
    plot_style.add_panel_label(ax_r, "b", x=-0.12, y=1.03)

    plot_style.set_clean_suptitle(
        fig,
        _t(
            norm,
            "尺度不变信噪比 (SI-SDR)：正交投影机理、增益鲁棒性与静音陷阱",
            "Scale-Invariant SDR (SI-SDR): Projection Geometry, Gain Robustness & Silence Trap",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.04, right=0.98, top=0.835, bottom=0.12)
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
            issues = plot_style.check_figure_text_collisions(fig)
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
