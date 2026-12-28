# -*- coding: utf-8 -*-
"""New bilingual pedagogical figures — Part 3 (fig155–fig168).

Self-contained publication-grade Matplotlib builders for Chapters 09–13
(14 native bilingual figures × 2 languages = 28 indexed-color PNGs).

Usage (from repository root):
    .venv/bin/python scripts/pedagogy_figures_part3.py --lang both
"""
from __future__ import annotations

import argparse
import math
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
from matplotlib.patches import (
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    Polygon,
    Rectangle,
)
import matplotlib.pyplot as plt
import numpy as np

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        DEFAULT_DPI,
        FS_BADGE,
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
        connect_nodes,
        draw_auto_box,
        place_top_legend,
        save_book_figure,
        set_clean_suptitle,
    )
except ModuleNotFoundError:
    from plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        DEFAULT_DPI,
        FS_BADGE,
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
        connect_nodes,
        draw_auto_box,
        place_top_legend,
        save_book_figure,
        set_clean_suptitle,
    )

FIG_DIR_ZH = ROOT / "figures"
FIG_DIR_EN = ROOT / "figures_en"
SOURCE_SCRIPT_REL = "scripts/pedagogy_figures_part3.py"
SOURCE_SCRIPT_PATH = Path(__file__).resolve()

# CJK and full-width punctuation detector for English figure verification.
_CJK_FULLWIDTH_RE = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


def _norm_lang(lang: str) -> str:
    val = lang.strip().lower()
    if val not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return val


def _t(lang: str, zh: str, en: str) -> str:
    return zh if _norm_lang(lang) == "zh" else en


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
    fontsize: float = 9.6,
    fontweight: str = "medium",
    rounding: float = 0.08,
    zorder: int = 3,
    ls: str = "-",
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.015,rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2.0,
        y + h / 2.0,
        text,
        ha="center",
        va="center",
        color=tc,
        fontsize=fontsize,
        fontweight=fontweight,
        linespacing=1.22,
        zorder=zorder + 1,
    )
    return patch


def _draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.4,
    ls: str = "-",
    rad: float = 0.0,
    zorder: int = 4,
    mutation_scale: float = 11.0,
) -> FancyArrowPatch:
    arr = FancyArrowPatch(
        p0,
        p1,
        arrowstyle="-|>",
        color=color,
        linewidth=lw,
        linestyle=ls,
        connectionstyle=f"arc3,rad={rad}",
        mutation_scale=mutation_scale,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _edit_distance(seq_a: list[str], seq_b: list[str]) -> int:
    m, n = len(seq_a), len(seq_b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            cur = dp[j]
            cost = 0 if seq_a[i - 1] == seq_b[j - 1] else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[n]


# ===========================================================================
# fig155: Kalman 1D precision addition & 2D chi-square innovation gate
# ===========================================================================
def fig155_kalman_precision_chi2_gate(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.8, 5.15))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.125, top=0.73, wspace=0.28)

    # --- (a) 1D Gaussian product: precision addition ---
    mu_pred, sig_pred = 18.0, 6.0
    mu_meas, sig_meas = 30.0, 3.0
    var_pred, var_meas = sig_pred**2, sig_meas**2
    k_gain = var_pred / (var_pred + var_meas)  # 0.80
    var_post = 1.0 / (1.0 / var_pred + 1.0 / var_meas)  # 7.2
    sig_post = math.sqrt(var_post)  # 2.683
    mu_post = mu_pred + k_gain * (mu_meas - mu_pred)  # 27.6

    theta = np.linspace(0.0, 44.0, 500)
    gauss = lambda x, m, s: np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2.0 * math.pi))
    p_pred = gauss(theta, mu_pred, sig_pred)
    p_meas = gauss(theta, mu_meas, sig_meas)
    p_post = gauss(theta, mu_post, sig_post)

    ax0.plot(
        theta, p_pred, color=BLUE, ls="--", lw=2.0,
        label=_t(lang, r"先验预测 ($\sigma=6.0^\circ$)", r"Prior ($\sigma=6.0^\circ$)"),
    )
    ax0.plot(
        theta, p_meas, color=AMBER, ls="-.", lw=2.0,
        label=_t(lang, r"当前观测 ($\sigma=3.0^\circ$)", r"Obs. ($\sigma=3.0^\circ$)"),
    )
    ax0.plot(
        theta, p_post, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, r"融合后验 ($\sigma=2.68^\circ$)", r"Posterior ($\sigma=2.68^\circ$)"),
    )
    ax0.fill_between(theta, 0.0, p_post, color=GREEN, alpha=0.16)

    for m_val, peak_val, col in (
        (mu_pred, float(gauss(mu_pred, mu_pred, sig_pred)), BLUE),
        (mu_meas, float(gauss(mu_meas, mu_meas, sig_meas)), AMBER),
        (mu_post, float(gauss(mu_post, mu_post, sig_post)), GREEN),
    ):
        ax0.vlines(m_val, 0.0, peak_val, color=col, ls=":", lw=1.15, alpha=0.85)

    ax0.text(
        1.2, 0.232,
        _t(
            lang,
            r"$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}$"
            + "\n"
            + "精度相加：0.028 + 0.111 = 0.139\n"
            + r"增益 $K=0.80$（偏向高精观测）",
            r"$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}$"
            + "\n"
            + "Precision: 0.028 + 0.111 = 0.139\n"
            + r"Gain $K=0.80$ (leans to obs.)",
        ),
        fontsize=9.5,
        color=INK,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.32", fc=TINT_GREEN, ec=GREEN, lw=1.0),
    )

    ax0.set_xlim(0.0, 44.0)
    ax0.set_ylim(0.0, 0.248)
    ax0.set_xlabel(_t(lang, "方位角 (°)", "Azimuth angle (deg)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "概率密度", "Probability density"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 一维高斯乘积与精度相加", "(a) 1D Gaussian Product & Precision"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=2, fontsize=9.5)

    # --- (b) 2D Innovation ellipse & chi-square Mahalanobis gate ---
    S = np.array([[9.0, 2.4], [2.4, 2.5]], dtype=float)
    eigvals, eigvecs = np.linalg.eigh(S)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    angle_deg = math.degrees(math.atan2(eigvecs[1, 0], eigvecs[0, 0]))
    S_inv = np.linalg.inv(S)

    for chi2_val, col, ls, fill_alpha, lbl in (
        (9.21, RED, "--", 0.0, _t(lang, r"99% ($\chi^2_2=9.21$)", r"99% ($\chi^2_2=9.21$)")),
        (5.99, GREEN, "-", 0.14, _t(lang, r"95% ($\chi^2_2=5.99$)", r"95% ($\chi^2_2=5.99$)")),
    ):
        w_e = 2.0 * math.sqrt(chi2_val * eigvals[0])
        h_e = 2.0 * math.sqrt(chi2_val * eigvals[1])
        ell = Ellipse(
            (0.0, 0.0), w_e, h_e, angle=angle_deg,
            facecolor="none",
            edgecolor=col, linestyle=ls, linewidth=1.9,
            alpha=1.0 if fill_alpha == 0 else 0.95,
            zorder=2,
        )
        if fill_alpha > 0:
            ell_fill = Ellipse(
                (0.0, 0.0), w_e, h_e, angle=angle_deg,
                facecolor=GREEN, edgecolor="none", alpha=fill_alpha, zorder=1,
            )
            ax1.add_patch(ell_fill)
        ax1.add_patch(ell)
        ax1.plot([], [], color=col, ls=ls, lw=1.9, label=lbl)

    rng = np.random.default_rng(155)
    L = np.linalg.cholesky(S)
    inliers = (L @ rng.normal(size=(2, 26))).T
    d2_in = np.einsum("ij,jk,ik->i", inliers, S_inv, inliers)
    inliers = inliers[d2_in < 5.6][:18]
    outliers = np.array([[9.6, -2.5], [-8.4, 3.8], [7.8, 4.9]])
    d2_out0 = float(outliers[0] @ S_inv @ outliers[0])

    ax1.scatter(
        inliers[:, 0], inliers[:, 1], s=32, color=BLUE, edgecolor="#FFFFFF",
        lw=0.6, zorder=5, label=_t(lang, "正常量测", "Valid obs."),
    )
    ax1.scatter(
        outliers[:, 0], outliers[:, 1], s=58, marker="X", color=RED,
        edgecolor="#FFFFFF", lw=0.5, zorder=6, label=_t(lang, "反射野点", "Outlier"),
    )
    ax1.axhline(0.0, color=MUTED, lw=0.7, ls=":")
    ax1.axvline(0.0, color=MUTED, lw=0.7, ls=":")

    add_callout_box(
        ax1,
        _t(
            lang,
            f"野点拒识\n$d_M^2 = {d2_out0:.1f} > 9.21$",
            f"Rejected outlier\n$d_M^2 = {d2_out0:.1f} > 9.21$",
        ),
        xy=(float(outliers[0, 0]), float(outliers[0, 1])),
        xytext=(0.8, -6.2),
        color=RED,
        fontsize=9.5,
        rad=-0.16,
        ha="left",
    )

    ax1.set_xlim(-12.2, 12.2)
    ax1.set_ylim(-8.5, 8.6)
    ax1.set_xlabel(_t(lang, r"方位新息 $\nu_\theta$ (°)", r"Azimuth innov. $\nu_\theta$ (deg)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, r"角速度新息 $\nu_{\dot{\theta}}$ (°/s)", r"Rate innov. $\nu_{\dot{\theta}}$ (deg/s)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, r"(b) 二维新息椭圆与 $\chi^2$ 门控", r"(b) 2D Innovation Ellipse & $\chi^2$ Gate"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=2, fontsize=9.5)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "卡尔曼滤波“精度相加”更新直觉与二维马氏距离门控",
            "Kalman Filter Precision Addition and 2D Mahalanobis Gating",
        ),
        y=0.965,
    )
    return fig


# ===========================================================================
# fig156: GM-PHD intensity evolution & OSPA / GOSPA decomposition
# ===========================================================================
def fig156_gmphd_intensity_ospa_gospa(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.4))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.145, top=0.72, wspace=0.28)

    # --- (a) GM-PHD intensity evolution (aligned with Ch 09: 1.083 + 0.994 = 2.08) ---
    theta = np.linspace(-60.0, 60.0, 600)
    g = lambda x, m, s: np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2.0 * math.pi))

    # Surviving prior peak (integral ~ 0.95) & birth intensity (integral ~ 0.30)
    d_pred = 0.95 * g(theta, -16.0, 10.5)
    d_birth = 0.30 * g(theta, 24.0, 11.5)
    # Exact updated weights from Ch 09 worked example: w1 = 1.083 (-20 deg), w2 = 0.994 (+26 deg), sum = 2.077 ≈ 2.08
    d_post = 1.083 * g(theta, -20.0, 4.2) + 0.994 * g(theta, 26.0, 4.8)
    # Missed-detection decay illustration (vanishing old target at -46 deg: w = 0.095 < 0.5 -> pruned)
    d_decay = 0.14 * g(theta, -46.0, 4.5)

    n_pred = float(np.trapezoid(d_pred, theta))
    n_post = float(np.trapezoid(d_post, theta))

    ax0.plot(
        theta, d_pred, color=BLUE, ls="--", lw=1.9,
        label=_t(lang, f"预测（积分≈{n_pred:.2f}）", f"Pred. (area≈{n_pred:.2f})"),
    )
    ax0.plot(
        theta, d_birth, color=AMBER, ls=":", lw=2.0,
        label=_t(lang, "新生（积分≈0.30）", "Birth (area≈0.30)"),
    )
    ax0.plot(
        theta, d_post, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, f"更新后（积分={n_post:.2f}）", f"Updated (area={n_post:.2f})"),
    )
    ax0.plot(
        theta, d_decay, color=MUTED, ls="-.", lw=1.6,
        label=_t(lang, "失联衰减（消亡）", "Missed decay (pruned)"),
    )
    ax0.fill_between(theta, 0.0, d_post, color=GREEN, alpha=0.16)
    ax0.fill_between(theta, 0.0, d_decay, color=MUTED, alpha=0.14)

    # Mark two detections
    ax0.scatter([-20.0, 26.0], [0.003, 0.003], marker="^", s=65, color=RED, zorder=6)
    ax0.text(
        -20.0, 0.107,
        _t(lang, "目标 1\n$-20^\\circ$ ($w=1.08$)", "Target 1\n$-20^\\circ$ ($w=1.08$)"),
        ha="center", va="bottom", fontsize=9.6, color=GREEN, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.16", fc=PAPER_BG, ec="none", alpha=0.90),
    )
    ax0.text(
        26.0, 0.088,
        _t(lang, "新生目标 2\n$+26^\\circ$ ($w=0.99$)", "New target 2\n$+26^\\circ$ ($w=0.99$)"),
        ha="center", va="bottom", fontsize=9.6, color=GREEN, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.16", fc=PAPER_BG, ec="none", alpha=0.90),
    )

    add_callout_box(
        ax0,
        _t(lang, "无观测→权<0.5\n剪枝消亡", r"No obs. $\to$ w<0.5" + "\npruned (death)"),
        xy=(-46.0, float(np.max(d_decay))),
        xytext=(-57.5, 0.056),
        color=MUTED,
        fontsize=9.6,
        rad=0.15,
        ha="left",
    )

    ax0.text(
        -57.5, 0.168,
        _t(
            lang,
            r"$\int D(\theta)\,\mathrm{d}\theta = \mathbb{E}[|X|] \approx 2.08$",
            r"$\int D(\theta)\,\mathrm{d}\theta = \mathbb{E}[|X|] \approx 2.08$",
        ),
        fontsize=9.6,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_BLUE, ec=BLUE, lw=0.95),
    )

    ax0.set_xlim(-60.0, 60.0)
    ax0.set_ylim(0.0, 0.178)
    ax0.set_xlabel(_t(lang, "方位角 (°)", "Azimuth angle (deg)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, r"强度密度 $D(\theta)$（人/度）", r"Intensity $D(\theta)$ (targets/deg)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) GM-PHD 生灭与强度演化", "(a) GM-PHD Birth/Death & Intensity"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=2, fontsize=9.6)

    # --- (b) OSPA vs GOSPA three-term decomposition ---
    scenarios = [
        _t(lang, "仅定位偏\n(2中)", "Loc. err\n(2 hit)"),
        _t(lang, "漏检1人\n(1中1漏)", "1 Miss\n(1h/1m)"),
        _t(lang, "虚警1人\n(2中1虚)", "1 FA\n(2h/1fa)"),
        _t(lang, "1漏+1虚\n(人数等)", "1m+1fa\n(eq. cnt)"),
    ]
    loc_err = np.array([4.0, 2.0, 4.0, 2.0])
    miss_pen = np.array([0.0, 5.0, 0.0, 5.0])
    fa_pen = np.array([0.0, 0.0, 5.0, 5.0])
    gospa_tot = loc_err + miss_pen + fa_pen
    ospa_vals = np.array([2.0, 6.0, 14.0 / 3.0, 6.0])

    x = np.arange(len(scenarios))
    w = 0.42
    ax1.bar(x - 0.15, loc_err, width=w, color=BLUE, edgecolor=INK, lw=0.6,
            label=_t(lang, "GOSPA 定位误差", "GOSPA loc."))
    ax1.bar(x - 0.15, miss_pen, width=w, bottom=loc_err, color=AMBER, edgecolor=INK, lw=0.6,
            hatch="//", label=_t(lang, "GOSPA 漏检 (c/2)", "GOSPA miss (c/2)"))
    ax1.bar(x - 0.15, fa_pen, width=w, bottom=loc_err + miss_pen, color=RED, edgecolor=INK, lw=0.6,
            hatch="..", label=_t(lang, "GOSPA 虚警 (c/2)", "GOSPA FA (c/2)"))

    ax1.plot(
        x + 0.22, ospa_vals, color=PURPLE, marker="D", ms=7.2, ls="none",
        markeredgecolor="#FFFFFF", markeredgewidth=0.9, zorder=6,
        label=_t(lang, "OSPA 归一化均值", "OSPA avg."),
    )
    for idx in range(len(x)):
        ax1.text(x[idx] - 0.15, gospa_tot[idx] + 0.45, f"{gospa_tot[idx]:.0f}",
                 ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=INK)
        ax1.text(x[idx] + 0.22, ospa_vals[idx] + 0.60, f"{ospa_vals[idx]:.1f}",
                 ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=PURPLE)

    add_callout_box(
        ax1,
        _t(lang, "GOSPA 拆出漏检+虚警双罚", "GOSPA splits miss + FA"),
        xy=(3 - 0.15, 13.8),
        xytext=(0.15, 17.5),
        color=RED,
        fontsize=9.6,
        rad=-0.10,
        ha="left",
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, fontsize=9.6)
    ax1.set_xlim(-0.55, 3.65)
    ax1.set_ylim(0.0, 20.5)
    ax1.set_ylabel(_t(lang, "误差度量（截断 c=10°, p=1）", "Metric (cutoff c=10 deg, p=1)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) OSPA 与 GOSPA 三项分解", "(b) OSPA vs. GOSPA Breakdown"), fontsize=FS_TITLE)
    ax1.grid(axis="y", ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=2, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多目标 GM-PHD 强度函数演化与 OSPA/GOSPA 误差分解",
            "Multi-Target GM-PHD Intensity Evolution and OSPA/GOSPA Breakdown",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig157: DOA-track-beam dual-clock loop & track state machine / slew limit
# ===========================================================================
def fig157_doa_track_beam_dual_clock(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(8.9, 5.55))
    gs = fig.add_gridspec(
        2, 2, width_ratios=[1.08, 1.0], height_ratios=[0.35, 0.65],
        left=0.035, right=0.975, bottom=0.105, top=0.835, wspace=0.22, hspace=0.40,
    )
    ax_arch = fig.add_subplot(gs[:, 0])
    ax_fsm = fig.add_subplot(gs[0, 1])
    ax_curv = fig.add_subplot(gs[1, 1])

    # --- (a) Dual-clock closed-loop architecture ---
    ax_arch.set_xlim(0.0, 10.0)
    ax_arch.set_ylim(0.0, 10.0)
    ax_arch.axis("off")
    ax_arch.set_title(
        _t(lang, "(a) 定位—追踪—波束双时钟闭环架构", "(a) Dual-Clock DOA–Track–Beam Loop"),
        fontsize=FS_TITLE, pad=8,
    )

    # Fast clock lane background
    ax_arch.add_patch(
        FancyBboxPatch(
            (0.15, 5.75), 9.7, 3.85, boxstyle="round,pad=0.05,rounding_size=0.25",
            fc=TINT_BLUE, ec=BLUE, lw=1.0, ls="--", zorder=1,
        )
    )
    add_step_badge(
        ax_arch, 0.40, 9.10, "100 Hz", BLUE,
        label=_t(lang, "快时钟音频帧 (10 ms)", "Fast audio (10 ms)"),
        fontsize=9.6, ha="left",
    )

    # Slow clock lane background
    ax_arch.add_patch(
        FancyBboxPatch(
            (0.15, 0.40), 9.7, 4.45, boxstyle="round,pad=0.05,rounding_size=0.25",
            fc=TINT_AMBER, ec=AMBER, lw=1.0, ls="--", zorder=1,
        )
    )
    add_step_badge(
        ax_arch, 0.40, 4.35, "10 Hz", AMBER,
        label=_t(lang, "慢时钟定位块 (100 ms)", "Slow DOA (100 ms)"),
        fontsize=9.6, ha="left",
    )

    # Fast lane blocks
    _draw_box(
        ax_arch, 0.40, 6.20, 2.45, 2.05,
        _t(lang, "多麦音频帧\nSTFT 快拍", "Multi-mic\nSTFT frame"),
        fc="#FFFFFF", ec=BLUE, fontsize=9.6,
    )
    _draw_box(
        ax_arch, 3.65, 6.20, 2.95, 2.05,
        _t(lang, "波束形成器\n权重平滑切换", "Beamformer\nSmooth wts"),
        fc="#FFFFFF", ec=BLUE, fontsize=9.6, fontweight="semibold",
    )
    _draw_box(
        ax_arch, 7.35, 6.20, 2.25, 2.05,
        _t(lang, "增强语音\n输出流", "Enhanced\nspeech"),
        fc=TINT_GREEN, ec=GREEN, fontsize=9.6, fontweight="semibold",
    )
    _draw_arrow(ax_arch, (2.88, 7.22), (3.62, 7.22), color=BLUE, lw=1.6)
    _draw_arrow(ax_arch, (6.63, 7.22), (7.32, 7.22), color=GREEN, lw=1.6)

    # Slow lane blocks
    _draw_box(
        ax_arch, 0.40, 0.85, 2.55, 2.45,
        _t(lang, "DOA 定位\nGCC/SRP", "DOA est.\nGCC/SRP"),
        fc="#FFFFFF", ec=AMBER, fontsize=9.6,
    )
    _draw_box(
        ax_arch, 3.65, 0.85, 2.85, 2.45,
        _t(lang, "门控追踪器\nKF / 状态机", "Gate & KF\nLifecycle"),
        fc="#FFFFFF", ec=AMBER, fontsize=9.6, fontweight="semibold",
    )
    _draw_box(
        ax_arch, 7.20, 0.85, 2.45, 2.45,
        _t(lang, "角速限幅\n快帧插值", "Slew limit\nInterp."),
        fc=TINT_PURPLE, ec=PURPLE, fontsize=9.6, fontweight="semibold",
    )
    _draw_arrow(ax_arch, (2.98, 2.08), (3.62, 2.08), color=AMBER, lw=1.5)
    _draw_arrow(ax_arch, (6.53, 2.08), (7.17, 2.08), color=PURPLE, lw=1.5)

    # Cross-clock connectors
    _draw_arrow(ax_arch, (1.62, 6.16), (1.62, 3.35), color=CHARCOAL, lw=1.35)
    ax_arch.text(
        1.85, 5.26,
        _t(lang, "分块累积", "Block buf"),
        fontsize=9.6, color=MUTED, va="center", ha="left",
    )
    _draw_arrow(ax_arch, (8.40, 3.35), (5.55, 6.16), color=PURPLE, lw=1.65, rad=0.18)
    ax_arch.text(
        7.65, 5.28,
        _t(lang, r"平滑 $\hat{\theta}(t)$", r"Smooth $\hat{\theta}(t)$"),
        fontsize=9.6, color=PURPLE, fontweight="semibold", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none"),
    )

    # --- (b) Top: Track lifecycle state machine (pure Chinese in zh mode!) ---
    ax_fsm.set_xlim(0.0, 10.0)
    ax_fsm.set_ylim(0.0, 3.6)
    ax_fsm.axis("off")
    ax_fsm.set_title(
        _t(lang, "(b) 轨迹状态机与角速度限速防跳变", "(b) Track Lifecycle & Slew Protection"),
        fontsize=FS_TITLE, pad=8,
    )

    states = [
        (0.05, 0.95, 1.95, 1.55, _t(lang, "候选", "Tentative"), TINT_NEUTRAL, CHARCOAL),
        (2.65, 0.95, 2.15, 1.55, _t(lang, "确认锁定", "Confirmed"), TINT_GREEN, GREEN),
        (5.45, 0.95, 2.05, 1.55, _t(lang, "滑行保持", "Coasting"), TINT_AMBER, AMBER),
        (8.15, 0.95, 1.80, 1.55, _t(lang, "终止", "Deleted"), TINT_RED, RED),
    ]
    for sx, sy, sw, sh, stxt, sfc, sec in states:
        _draw_box(ax_fsm, sx, sy, sw, sh, stxt, fc=sfc, ec=sec, fontsize=9.6, fontweight="semibold", rounding=0.14)

    _draw_arrow(ax_fsm, (2.03, 1.72), (2.62, 1.72), color=GREEN, lw=1.35)
    _draw_arrow(ax_fsm, (4.83, 1.96), (5.42, 1.96), color=AMBER, lw=1.35)
    _draw_arrow(ax_fsm, (5.42, 1.44), (4.83, 1.44), color=GREEN, lw=1.25, ls="--")
    _draw_arrow(ax_fsm, (7.53, 1.72), (8.12, 1.72), color=RED, lw=1.35)

    ax_fsm.text(2.32, 3.02, _t(lang, "连中", "Hits"), ha="center", va="center", fontsize=9.6, color=GREEN)
    ax_fsm.text(5.12, 3.02, _t(lang, "缺测", "Miss"), ha="center", va="center", fontsize=9.6, color=AMBER)
    ax_fsm.text(5.12, 0.30, _t(lang, "重获观测", "Re-acq."), ha="center", va="center", fontsize=9.6, color=GREEN)
    ax_fsm.text(7.82, 3.02, _t(lang, "超时", "Time"), ha="center", va="center", fontsize=9.6, color=RED)

    # --- (b) Bottom: Slew-rate limited steering curve (separate true vs tracked visually) ---
    t = np.linspace(0.0, 6.0, 181)
    dt = t[1] - t[0]
    true_az = -15.0 + 5.0 * t
    raw_doa = true_az.copy()
    spike_mask = (t >= 2.2) & (t <= 3.0)
    raw_doa[spike_mask] = 48.0

    # Slew-limited tracker with realistic 0.15 s smoothing lag + coasting during burst
    omega_max = 12.0  # deg/s
    tracked = np.zeros_like(t)
    tracked[0] = true_az[0] - 1.5
    for i in range(1, len(t)):
        if abs(raw_doa[i] - tracked[i - 1]) > 20.0:
            target = tracked[i - 1] + 4.4 * dt
        else:
            target = tracked[i - 1] + 0.35 * (raw_doa[i] - tracked[i - 1])
        step = np.clip(target - tracked[i - 1], -omega_max * dt, omega_max * dt)
        tracked[i] = tracked[i - 1] + step

    ax_curv.fill_between([2.2, 3.0], -24.0, 66.0, color=RED, alpha=0.11, zorder=1)
    ax_curv.plot(t, true_az, color=CHARCOAL, ls="--", lw=2.2, zorder=4,
                 label=_t(lang, "真实声源", "True source"))
    ax_curv.plot(t, raw_doa, color=RED, ls=":", lw=1.8, zorder=3,
                 label=_t(lang, "无限速跳变", "Raw jump"))
    ax_curv.plot(t, tracked, color=GREEN, ls="-", lw=2.1, zorder=5,
                 label=_t(lang, r"限速+滑行 ($\omega_{\max}$)", r"Slew-limited"))

    ax_curv.text(
        2.6, 52.0,
        _t(lang, "瞬态干扰脉冲", "Interferer burst"),
        ha="center", va="bottom", fontsize=9.6, color=RED, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.92),
    )
    ax_curv.set_xlim(0.0, 6.0)
    ax_curv.set_ylim(-24.0, 66.0)
    ax_curv.set_xlabel(_t(lang, "时间 (s)", "Time (s)"), fontsize=FS_LABEL)
    ax_curv.set_ylabel(_t(lang, "波束指向 (°)", "Beam steer (deg)"), fontsize=FS_LABEL)
    ax_curv.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax_curv, ncol=3, fontsize=9.6, pad_title=1.02)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "双时钟定位—追踪—波束闭环与轨迹限速保护",
            "Dual-Clock DOA–Tracking–Beamforming Loop and Slew-Rate Protection",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig158: ASRC ring buffer PI control & 4-point Farrow fractional delay
# ===========================================================================
def fig158_asrc_ring_buffer_farrow(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.25))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.125, top=0.73, wspace=0.28)

    # --- (a) Ring buffer water level with PI rate control ---
    t_min = np.linspace(0.0, 12.0, 360)
    drift_open = 512.0 + 96.0 * t_min
    drift_open_clipped = np.minimum(drift_open, 1024.0)

    dt_s = (t_min[1] - t_min[0]) * 60.0
    level = np.zeros_like(t_min)
    level[0] = 512.0
    integ = 0.0
    kp, ki = 0.035, 0.0045
    rate_in = 16001.6
    rate_out_nom = 16000.0
    for i in range(1, len(t_min)):
        err = level[i - 1] - 512.0
        integ += err * dt_s
        ratio_corr = kp * err + ki * integ
        jitter = 4.0 * math.sin(0.9 * t_min[i])
        level[i] = level[i - 1] + (rate_in - rate_out_nom - ratio_corr) * dt_s + 0.06 * jitter

    ax0.axhspan(920.0, 1080.0, facecolor=RED, edgecolor="none", lw=0.0, alpha=0.13)
    ax0.axhspan(-40.0, 104.0, facecolor=RED, edgecolor="none", lw=0.0, alpha=0.13)
    ax0.axhline(1024.0, color=RED, ls=":", lw=1.2)
    ax0.axhline(0.0, color=RED, ls=":", lw=1.2)
    ax0.axhline(512.0, color=MUTED, ls="--", lw=1.1, label=_t(lang, "目标水线 (50%)", "Target (50%)"))

    ax0.plot(
        t_min, drift_open_clipped, color=RED, ls="--", lw=2.0,
        label=_t(lang, "无 ASRC（+100 ppm）", "No ASRC (+100 ppm)"),
    )
    ax0.plot(
        t_min, level, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, "PI 闭环 ASRC 稳态", "PI closed-loop ASRC"),
    )

    ax0.text(
        11.7, 985.0,
        _t(lang, "上溢爆音区", "Overflow glitch"),
        ha="right", va="center", fontsize=9.6, color=RED, fontweight="semibold",
    )
    ax0.text(
        11.7, 45.0,
        _t(lang, "下溢断流区", "Underflow dropout"),
        ha="right", va="center", fontsize=9.6, color=RED, fontweight="semibold",
    )

    ax0.text(
        0.35, 295.0,
        _t(
            lang,
            "PI 速率闭环：\n水位偏高 → 调快步进\n水位偏低 → 调慢步进",
            "PI rate loop:\nHigh fill $\\to$ faster step\nLow fill $\\to$ slower step",
        ),
        fontsize=9.6,
        va="center",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.30", fc=TINT_GREEN, ec=GREEN, lw=0.95),
    )

    ax0.set_xlim(0.0, 12.0)
    ax0.set_ylim(-40.0, 1090.0)
    ax0.set_xlabel(_t(lang, "运行时间 (min)", "Elapsed time (min)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "环形缓冲水位（样本数）", "Ring buffer fill (samples)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 环形缓冲区水位 PI 闭环", "(a) Ring Buffer PI Control"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=2, fontsize=9.6)

    # --- (b) 4-point Farrow cubic Lagrange polynomial (aligned with Eq. 10-9: q_k, eta_k, v_p[q_k]) ---
    n_idx = np.array([-1.0, 0.0, 1.0, 2.0])
    sig_fn = lambda u: 0.72 * np.sin(0.95 * u + 0.35) + 0.25 * np.cos(1.85 * u - 0.4)
    y_nodes = sig_fn(n_idx)
    u_dense = np.linspace(-1.15, 2.15, 300)
    y_true = sig_fn(u_dense)

    def lagrange4(u_val: np.ndarray, ys: np.ndarray) -> np.ndarray:
        v0 = ys[1]
        v1 = (-ys[0] / 3.0) - 0.5 * ys[1] + ys[2] - ys[3] / 6.0
        v2 = 0.5 * ys[0] - ys[1] + 0.5 * ys[2]
        v3 = (-ys[0] / 6.0) + 0.5 * ys[1] - 0.5 * ys[2] + ys[3] / 6.0
        return ((v3 * u_val + v2) * u_val + v1) * u_val + v0

    y_farrow = lagrange4(u_dense, y_nodes)

    ax1.plot(u_dense, y_true, color=MUTED, ls=":", lw=1.5, label=_t(lang, "连续底层波形", "Continuous wave"))
    ax1.plot(u_dense, y_farrow, color=BLUE, ls="-", lw=2.1, label=_t(lang, "4 点 Farrow 三次核", "4-pt Farrow cubic"))
    ax1.scatter(n_idx, y_nodes, s=55, color=CHARCOAL, zorder=5, label=_t(lang, "输入整数采样点", "Integer samples"))

    etas = np.array([0.18, 0.46, 0.74])
    y_q = lagrange4(etas, y_nodes)
    ax1.scatter(etas, y_q, s=64, marker="D", color=AMBER, edgecolor="#FFFFFF", lw=0.7, zorder=6,
                label=_t(lang, r"分数相位点 $\eta_k$", r"Fractional $\eta_k$"))
    for mk, yk in zip(etas, y_q):
        ax1.vlines(mk, -0.78, yk, color=AMBER, ls="--", lw=1.0, alpha=0.8)
    ax1.annotate(
        "", xy=(0.76, -0.78), xytext=(0.16, -0.78),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.5),
    )
    ax1.text(
        0.50, -0.94,
        _t(lang, r"100 ppm 漂移：$\eta_k$ 逐帧平滑递增", r"100 ppm drift: $\eta_k$ creeps smoothly"),
        ha="center", va="top", fontsize=9.6, color=AMBER, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.96),
        zorder=7,
    )

    ax1.text(
        -1.14, 1.56,
        r"$y[k]=\sum_{p=0}^{3} v_p[q_k]\,\eta_k^p$",
        fontsize=9.6, color=BLUE, fontweight="semibold", va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_BLUE, ec=BLUE, lw=0.9),
    )

    ax1.set_xlim(-1.25, 2.25)
    ax1.set_ylim(-1.32, 1.66)
    ax1.set_xticks([-1, 0, 1, 2])
    ax1.set_xticklabels([r"$q_k-1$", r"$q_k$", r"$q_k+1$", r"$q_k+2$"], fontsize=9.8)
    ax1.set_xlabel(_t(lang, "局部采样时刻（输入时钟格点）", "Local index (input clock grid)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "归一化幅度", "Normalized amplitude"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 4 点 Farrow 分数延迟内插", "(b) 4-Point Farrow Interpolator"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=2, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "有状态异步重采样（ASRC）：环形缓冲 PI 闭环与 Farrow 分数内插",
            "Stateful ASRC: Ring-Buffer PI Control and 4-Point Farrow Interpolation",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig159: Power spectral subtraction & musical noise suppression
# ===========================================================================
def fig159_spectral_sub_musical_noise(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    rng = np.random.default_rng(159)
    n_bins = 257
    freqs_khz = np.linspace(0.0, 8.0, n_bins)

    speech_pow = np.zeros(n_bins)
    for f0, amp, bw in (
        (0.45, 22.0, 0.08),
        (0.90, 32.0, 0.09),
        (1.35, 18.0, 0.10),
        (1.80, 12.0, 0.11),
        (2.25, 6.5, 0.12),
    ):
        speech_pow += amp * np.exp(-0.5 * ((freqs_khz - f0) / bw) ** 2)

    noise_mean = 0.85 * (1.0 + 0.35 * np.exp(-freqs_khz / 1.8))
    noise_inst = rng.exponential(scale=noise_mean)
    noisy_pow = speech_pow + noise_inst

    eps = 1e-4
    to_db = lambda p: 10.0 * np.log10(np.maximum(p, eps))

    hard_sub = np.maximum(noisy_pow - noise_mean, 0.0)
    alpha, beta = 2.4, 0.06
    soft_sub = np.maximum(noisy_pow - alpha * noise_mean, beta * noise_mean)

    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(8.9, 6.25), sharex=True)
    fig.subplots_adjust(left=0.09, right=0.975, bottom=0.09, top=0.81, hspace=0.50)

    # --- (a) Noisy observation vs noise mean D_f = lambda_d(f) & oversubtraction ---
    ax0.plot(freqs_khz, to_db(noisy_pow), color=BLUE, lw=1.55,
             label=_t(lang, r"单帧含噪谱 $|Y(f)|^2$", r"Noisy frame $|Y(f)|^2$"))
    ax0.plot(freqs_khz, to_db(noise_mean), color=RED, ls="--", lw=1.8,
             label=_t(lang, r"噪声均值 $D_f=\hat{\lambda}_d(f)$", r"Noise mean $D_f=\hat{\lambda}_d(f)$"))
    ax0.plot(freqs_khz, to_db(alpha * noise_mean), color=AMBER, ls="-.", lw=1.8,
             label=_t(lang, r"过减门槛 $\alpha D_f$ ($\alpha=2.4$)", r"Oversub. $\alpha D_f$ ($\alpha=2.4$)"))

    ax0.axvspan(0.25, 2.6, facecolor=GREEN, edgecolor="none", lw=0.0, alpha=0.09)
    ax0.text(
        1.42, 18.2,
        _t(lang, "语音谐波区", "Speech harmonics"),
        ha="center", va="top", fontsize=9.6, color=GREEN, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.16", fc=PAPER_BG, ec="none", alpha=0.88),
    )
    ax0.text(
        5.55, 17.5,
        _t(lang, "高频纯噪区：瞬时谱随机冲高", "Noise-only band: random spikes exceed mean"),
        ha="center", va="top", fontsize=9.6, color=RED,
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_RED, ec=RED, lw=0.85),
    )

    ax0.set_ylim(-22.0, 21.0)
    ax0.set_ylabel(_t(lang, "功率谱 (dB)", "Power (dB)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 单帧含噪功率谱与过减门槛对比", "(a) Noisy Frame Spectrum vs. Subtraction Thresholds"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=3, fontsize=9.6)

    # --- (b) Hard rectification musical noise vs alpha+beta suppression ---
    ax1.plot(freqs_khz, to_db(hard_sub), color=RED, lw=1.35, alpha=0.9,
             label=_t(lang, r"硬半波 $\max(|Y|^2-D_f,0)$", r"Hard $\max(|Y|^2-D_f,0)$"))
    ax1.plot(freqs_khz, to_db(soft_sub), color=GREEN, lw=2.0,
             label=_t(lang, r"过减+下限 ($\alpha=2.4,\beta=0.06$)", r"Oversub.+floor ($\alpha=2.4,\beta=0.06$)"))
    ax1.plot(freqs_khz, to_db(beta * noise_mean), color=MUTED, ls=":", lw=1.4,
             label=_t(lang, r"谱下限 $\beta\hat{\lambda}_d(f)$", r"Floor $\beta\hat{\lambda}_d(f)$"))

    hi_mask = freqs_khz >= 3.5
    hi_idx = np.where(hi_mask)[0]
    peak_i = int(hi_idx[np.argmax(hard_sub[hi_idx])])
    peak_f = float(freqs_khz[peak_i])
    peak_y = float(to_db(hard_sub[peak_i]))

    add_callout_box(
        ax1,
        _t(
            lang,
            "孤立随机窄带残峰\n（水滴状音乐噪声）",
            "Isolated random spikes\n('musical noise' warble)",
        ),
        xy=(peak_f, peak_y),
        xytext=(max(3.3, peak_f - 2.0), 11.5),
        color=RED,
        fontsize=9.6,
        rad=0.14,
        ha="center",
    )

    ax1.set_xlim(0.0, 8.0)
    ax1.set_ylim(-36.0, 21.0)
    ax1.set_xlabel(_t(lang, "频率 (kHz)", "Frequency (kHz)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "输出功率谱 (dB)", "Output power (dB)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 硬半波整流孤立毛刺峰与过减/谱下限协同抑制", "(b) Musical-Noise Spikes vs. Oversubtraction + Spectral Floor"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=3, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "功率谱减法的“音乐噪声”成因与过减因子/谱下限协同抑制",
            "Power Spectral Subtraction: Musical Noise Origin and Floor Suppression",
        ),
        y=0.972,
    )
    return fig


# ===========================================================================
# fig160: Real-time frame hop RTF trap & preemptive vs non-preemptive Gantt
# ===========================================================================
def fig160_realtime_frame_rtf_gantt(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.55), gridspec_kw={"width_ratios": [0.95, 1.15]})
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.125, top=0.69, wspace=0.28)

    # --- (a) RTF = T_proc / (H/fs) vs wrong T_proc / (N/fs) ---
    cases = [
        _t(lang, "轻载帧\n($T_{\\mathrm{proc}}=8\\,\\mathrm{ms}$)", "Nominal\n($T_{\\mathrm{proc}}=8\\,\\mathrm{ms}$)"),
        _t(lang, "重载帧\n($T_{\\mathrm{proc}}=12\\,\\mathrm{ms}$)", "Heavy\n($T_{\\mathrm{proc}}=12\\,\\mathrm{ms}$)"),
    ]
    rtf_true = np.array([0.80, 1.20])
    rtf_wrong = np.array([0.20, 0.30])
    x = np.arange(len(cases))
    w = 0.33

    b1 = ax0.bar(
        x - w / 2, rtf_true, width=w, color=[BLUE, RED], edgecolor=INK, lw=0.7,
        label=_t(lang, r"正确 $T_{\mathrm{proc}}/(H/f_s)$", r"Correct $T_{\mathrm{proc}}/(H/f_s)$"),
    )
    b2 = ax0.bar(
        x + w / 2, rtf_wrong, width=w, color=TINT_AMBER, edgecolor=AMBER, lw=1.2, hatch="//",
        label=_t(lang, r"误用窗长 $T_{\mathrm{proc}}/(N/f_s)$", r"Wrong $T_{\mathrm{proc}}/(N/f_s)$"),
    )
    ax0.axhline(1.0, color=RED, ls="--", lw=1.6, label=_t(lang, r"实时红线 ($\mathrm{RTF}_{\mathrm{cpu}}=1$)", r"Limit ($\mathrm{RTF}_{\mathrm{cpu}}=1$)"))

    for bars, col in ((b1, INK), (b2, AMBER)):
        for bar in bars:
            h_v = bar.get_height()
            ax0.text(
                bar.get_x() + bar.get_width() / 2.0, h_v + 0.04,
                f"{h_v:.2f}", ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=col,
            )

    ax0.text(
        0.52, 2.24,
        _t(lang, "75% 重叠误除窗长：\n低估 4 倍掩盖掉帧！", "Dividing by 40 ms win.:\n4x bias hides XRUN!"),
        ha="center", va="center", fontsize=9.6, color=INK,
        bbox=dict(boxstyle="round,pad=0.34,rounding_size=0.16", fc=TINT_RED, ec=RED, lw=1.05),
        zorder=7,
    )
    _draw_arrow(ax0, (1.28, 1.92), (1.20, 0.56), color=RED, lw=1.35, rad=-0.22, zorder=7)

    ax0.set_xticks(x)
    ax0.set_xticklabels(cases, fontsize=9.6)
    ax0.set_xlim(-0.55, 1.65)
    ax0.set_ylim(0.0, 2.75)
    ax0.set_ylabel(_t(lang, r"实时因子 $\mathrm{RTF}_{\mathrm{cpu}}$（无量纲）", r"Real-Time Factor ($\mathrm{RTF}_{\mathrm{cpu}}$)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, r"(a) 帧移口径 $\mathrm{RTF}_{\mathrm{cpu}}$ 与 4 倍陷阱", r"(a) Hop-Based $\mathrm{RTF}_{\mathrm{cpu}}$ vs. 4x Trap"), fontsize=FS_TITLE)
    ax0.grid(axis="y", ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=1, fontsize=9.6)

    # --- (b) Preemptive vs Non-preemptive Gantt chart (using FancyBboxPatch to avoid Gate B bar false-positives) ---
    y_pre, y_non = 2.05, 0.55
    bh = 0.64

    def gantt_block(x0: float, width: float, yc: float, fc: str, ec: str, label: str = "", tc: str = INK, hatch: str | None = None) -> None:
        patch = FancyBboxPatch(
            (x0, yc - bh / 2.0), width, bh,
            boxstyle="round,pad=0.0,rounding_size=0.08",
            facecolor=fc, edgecolor=ec, linewidth=1.0, hatch=hatch, zorder=3,
        )
        ax1.add_patch(patch)
        if label:
            ax1.text(
                x0 + width / 2.0, yc, label,
                ha="center", va="center", color=tc, fontsize=9.6, fontweight="semibold",
                bbox=dict(boxstyle="round,pad=0.10", fc=fc, ec="none", alpha=0.95) if hatch else None,
                zorder=5,
            )

    # Release and deadline vertical markers behind Gantt blocks
    for t_mark, lbl_zh, lbl_en, col in (
        (0.0, "释放 0", "Rel. 0", BLUE),
        (10.0, "截止 10 ms", "Due 10 ms", RED),
    ):
        ax1.axvline(t_mark, color=col, ls="--", lw=1.35, zorder=2)
        ax1.text(t_mark + 0.28, 2.95, _t(lang, lbl_zh, lbl_en), color=col, fontsize=9.6, fontweight="semibold", va="top")

    # Preemptive lane
    gantt_block(-1.0, 1.0, y_pre, TINT_NEUTRAL, CHARCOAL)
    gantt_block(0.0, 2.0, y_pre, GREEN, INK, "A1", tc="#FFFFFF")
    gantt_block(2.0, 8.0, y_pre, TINT_NEUTRAL, CHARCOAL, _t(lang, "任务 B 分片", "Task B split"))
    gantt_block(10.0, 2.0, y_pre, GREEN, INK, "A2", tc="#FFFFFF")
    gantt_block(12.0, 6.0, y_pre, TINT_NEUTRAL, CHARCOAL, "B")

    # Non-preemptive lane
    gantt_block(-1.0, 15.0, y_non, TINT_AMBER, AMBER, _t(lang, "非抢占任务 B (15 ms)", "Non-preempt B (15 ms)"), tc=INK, hatch="//")
    gantt_block(14.0, 2.0, y_non, RED, INK, "A1", tc="#FFFFFF")

    add_callout_box(
        ax1,
        _t(lang, "错过 10 ms 截止期\n音频掉帧 (XRUN)", "Missed 10 ms due\nAudio XRUN!"),
        xy=(14.4, y_non + 0.32),
        xytext=(10.5, 1.38),
        color=RED,
        fontsize=9.6,
        rad=-0.12,
        ha="left",
    )

    ax1.set_yticks([y_non, y_pre])
    ax1.set_yticklabels([
        _t(lang, "非抢占\n调度", "Non-\npreempt"),
        _t(lang, "抢占式\n实时线程", "Preempt\nRT"),
    ], fontsize=9.6)
    ax1.set_xlim(-1.5, 19.5)
    ax1.set_ylim(-0.05, 3.12)
    ax1.set_xlabel(_t(lang, "时间轴 (ms)（帧移 H/fs = 10 ms）", "Timeline (ms) (hop H/fs = 10 ms)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 抢占交付 vs 阻塞掉帧甘特图", "(b) Preemptive vs. Blocking XRUN"), fontsize=FS_TITLE)
    ax1.grid(axis="x", ls=":", alpha=0.5)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            r"实时音频帧移截止期、$\mathrm{RTF}_{\mathrm{cpu}}$ 误算陷阱与线程调度甘特图",
            r"Real-Time Hop Deadlines, $\mathrm{RTF}_{\mathrm{cpu}}$ Pitfall, and Thread-Scheduling Gantt",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig161: 10-word 2-speaker ledger comparing ORC-WER, cpWER, and sa-WER
# ===========================================================================
def fig161_multitalker_wer_metrics(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    ref_a = ["A1", "A2", "A3", "A4", "A5"]
    ref_b = ["B1", "B2", "B3", "B4", "B5"]
    hyp_1 = ["A1", "A2", "A3", "B3", "B4", "B5"]
    hyp_2 = ["B1", "B2", "A4", "A5"]

    d_p1 = _edit_distance(ref_a, hyp_1) + _edit_distance(ref_b, hyp_2)
    d_p2 = _edit_distance(ref_b, hyp_1) + _edit_distance(ref_a, hyp_2)
    assert d_p1 == 6 and d_p2 == 6, f"Expected symmetric 6 errors, got {d_p1}, {d_p2}"

    orc_wer = 0.0
    cp_wer = 100.0 * min(d_p1, d_p2) / 10.0  # 60.0%
    sa_wer_base = 100.0 * d_p1 / 10.0        # 60.0%
    sa_wer_worst = 100.0

    fig = plt.figure(figsize=(8.9, 5.45))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.30, 0.96],
        left=0.045, right=0.975, bottom=0.145, top=0.77, wspace=0.25,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) 10-word color-block ledger ---
    ax0.set_xlim(-0.15, 10.35)
    ax0.set_ylim(-0.75, 5.30)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 同一 10 词账本（字全对，后段错槽）", "(a) Same 10-Word Ledger (Swapped Late)"),
        fontsize=FS_TITLE, pad=8,
    )

    def draw_row(y_row: float, row_label: str, tokens: list[tuple[str, str, str, bool]], label_col: str) -> None:
        ax0.text(-0.10, y_row + 0.34, row_label, ha="left", va="center", fontsize=9.6, fontweight="semibold", color=label_col)
        x_cur = 2.38
        for tok, fc, ec, is_err in tokens:
            bw = 1.18
            patch = FancyBboxPatch(
                (x_cur, y_row + 0.04), bw, 0.62,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                fc=fc, ec=ec, lw=1.6 if is_err else 1.0, ls="--" if is_err else "-",
            )
            ax0.add_patch(patch)
            ax0.text(
                x_cur + bw / 2.0, y_row + 0.35, tok,
                ha="center", va="center", fontsize=9.6, fontweight="semibold",
                color=RED if is_err else INK,
            )
            x_cur += bw + 0.14

    ax0.text(2.38, 4.92, _t(lang, "真实参考轨（10 词）", "Reference (10 words)"),
             ha="left", va="center", fontsize=9.6, fontweight="semibold", color=CHARCOAL)
    draw_row(
        3.90, _t(lang, "参考 甲 (5)", "Ref A (5)"),
        [(w, TINT_BLUE, BLUE, False) for w in ref_a], BLUE,
    )
    draw_row(
        3.00, _t(lang, "参考 乙 (5)", "Ref B (5)"),
        [(w, TINT_GREEN, GREEN, False) for w in ref_b], GREEN,
    )

    ax0.plot([0.0, 10.15], [2.66, 2.66], color=BORDER, ls="--", lw=1.0)
    ax0.text(2.38, 2.34, _t(lang, "系统输出轨（后两段跨槽错贴）", "Output (Late Segments Swapped)"),
             ha="left", va="center", fontsize=9.6, fontweight="semibold", color=RED)

    draw_row(
        1.32, _t(lang, "输出槽 1 (6)", "Slot 1 (6)"),
        [(w, TINT_BLUE, BLUE, False) for w in ["A1", "A2", "A3"]]
        + [(w, TINT_RED, RED, True) for w in ["B3", "B4", "B5"]],
        CHARCOAL,
    )
    draw_row(
        0.42, _t(lang, "输出槽 2 (4)", "Slot 2 (4)"),
        [(w, TINT_GREEN, GREEN, False) for w in ["B1", "B2"]]
        + [(w, TINT_RED, RED, True) for w in ["A4", "A5"]],
        CHARCOAL,
    )

    # Wrapped bottom red note aligned with exact cpWER = 60% (6/10)
    ax0.text(
        5.10, -0.32,
        _t(
            lang,
            "虚线红框：5 词字全对但错贴至对方槽位\n"
            "拼接编辑距离共 6 错（替/删/插），cpWER = 60% (6/10)",
            "Dashed red: 5 words right but in wrong slots\n"
            r"Concat. edit distance = 6 errors $\to$ cpWER = 60% (6/10)",
        ),
        ha="center", va="center", fontsize=9.6, color=RED, fontweight="medium", linespacing=1.25,
    )

    # --- (b) Metric bar comparison ---
    names = [
        _t(lang, "ORC-WER\n(允许重排)", "ORC-WER\n(free)"),
        _t(lang, "cpWER\n(全局排列)", "cpWER\n(perm.)"),
        _t(lang, "sa-WER\n(固定实名)", "sa-WER\n(fixed ID)"),
    ]
    vals = [orc_wer, cp_wer, sa_wer_base]
    cols = [GREEN, AMBER, RED]
    xs = np.arange(3)

    ax1.bar(xs, vals, width=0.50, color=cols, edgecolor=INK, lw=0.8)
    ax1.bar(
        [2], [sa_wer_worst - sa_wer_base], bottom=[sa_wer_base], width=0.50,
        color=TINT_RED, edgecolor=RED, lw=1.2, ls="--", hatch="///",
        label=_t(lang, r"叠加实名反绑（甲$\leftrightarrow$乙）", r"Named-ID swap (A$\leftrightarrow$B)"),
    )

    ax1.text(0, 3.0, "0%\n(0/10)", ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=GREEN)
    ax1.text(1, 63.0, "60%\n(6/10)", ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=AMBER)
    ax1.text(2, 102.5, _t(lang, "60%～100%", "60%–100%"), ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=RED)

    # Blue boundary callout shifted safely right of y-axis spine
    ax1.text(
        -0.30, 96.0,
        _t(
            lang,
            "口径区分：\nsa-WER 仅核实名\n时间容差归 tcpWER",
            "Metric boundary:\nsa-WER = fixed ID\n" + r"Time collar $\to$ tcpWER",
        ),
        ha="left", va="center", fontsize=9.6, color=INK,
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_BLUE, ec=BLUE, lw=0.9, alpha=0.96),
        zorder=6,
    )

    ax1.set_xticks(xs)
    ax1.set_xticklabels(names, fontsize=9.6)
    ax1.set_xlim(-0.55, 2.55)
    ax1.set_ylim(0.0, 126.0)
    ax1.set_ylabel(_t(lang, "词错误率 (%)", "Word Error Rate (%)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 三种多人评测口径对比", "(b) Multi-Talker WER Divergence"), fontsize=FS_TITLE)
    ax1.grid(axis="y", ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=1, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多人会议评分口径对比：ORC-WER、cpWER 与 sa-WER 的约束递进",
            "Multi-Talker WER Comparison: ORC-WER, cpWER, and sa-WER",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig162: Six product forms in 4D constraint envelope + selection funnel
# ===========================================================================
def fig162_product_envelope_funnel(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.25), gridspec_kw={"width_ratios": [1.20, 0.92]})
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.125, top=0.83, wspace=0.16)

    # --- (a) 4D hardware envelope scatter (bubble size strictly monotone in power_mw) ---
    # Strictly monotone power: IoT 0.1 mW < Hearing Aid 2 mW < TWS 25 mW < Smartphone 120 mW < Speaker 3000 mW < Cabin 5000 mW < Meeting 15000 mW
    # Cabin ICC standard fixed to ITU-T P.1150; Meeting Bar uses neutral Enterprise/G.122
    products = [
        ("工业 IoT 节点", "Industrial IoT", 4.5, 115.0, 0.1, CHARCOAL, "IEC 61000\nμW 常开", "IEC 61000\nμW on", -64, 42),
        ("助听器 (OTC)", "Hearing Aid", 1.0, 7.5, 2.0, PURPLE, "IEC 60601\n约 2 mW", "IEC 60601\n≈2 mW", 66, -4),
        ("TWS / 眼镜", "TWS & Glasses", 2.2, 35.0, 25.0, BLUE, "BT HFP\n约 25 mW", "BT HFP\n≈25 mW", -4, 42),
        ("智能手机多麦", "Smartphone", 15.0, 40.0, 120.0, "#0E7490", "3GPP/VoNR\n约 120 mW", "3GPP/VoNR\n≈120 mW", -36, -48),
        ("智能音箱", "Smart Speaker", 8.5, 210.0, 3000.0, AMBER, "远场唤醒\n约 3 W", "EMC/KWS\n≈3 W", 66, 26),
        ("智能座舱", "Smart Cabin", 110.0, 10.0, 5000.0, RED, "ITU-T P.1150\n约 5 W", "ITU-T P.1150\n≈5 W", 10, 36),
        ("会议条形机", "Meeting Bar", 36.0, 34.0, 15000.0, GREEN, "企业会议/G.122\n约 15 W", "Enterprise/G.122\n≈15 W", 36, 52),
    ]

    for zh_n, en_n, ap, lat, pwr, col, cz, ce, dx, dy in products:
        size = 65.0 + 75.0 * (math.log10(pwr) + 1.5)
        ax0.scatter(ap, lat, s=size, color=col, alpha=0.82, edgecolor=INK, lw=1.0, zorder=5)
        lbl = f"{_t(lang, zh_n, en_n)}\n({_t(lang, cz, ce)})"
        ax0.annotate(
            lbl,
            xy=(ap, lat),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=9.6,
            color=INK,
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.20", fc=PAPER_BG, ec=col, lw=0.85, alpha=0.95),
            arrowprops=dict(arrowstyle="-", color=col, lw=0.95, shrinkA=2, shrinkB=6),
            zorder=6,
        )

    ax0.set_xscale("log")
    ax0.set_yscale("log")
    ax0.set_xlim(0.45, 320.0)
    ax0.set_ylim(3.5, 620.0)
    ax0.set_xticks([1, 3, 10, 30, 100])
    ax0.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax0.set_yticks([5, 10, 30, 100, 300])
    ax0.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax0.set_xlabel(_t(lang, "有效阵列孔径 (cm，对数)", "Effective aperture (cm, log)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "系统延迟红线 (ms，对数)", "Latency budget (ms, log)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 七类形态约束分布（气泡=功耗）", "(a) Seven Envelopes (Bubble = Power)"), fontsize=FS_TITLE)
    ax0.grid(True, which="major", ls="--", alpha=0.45)

    # --- (b) Four-stage engineering selection funnel ---
    ax1.set_xlim(0.0, 10.0)
    ax1.set_ylim(0.0, 10.0)
    ax1.axis("off")
    ax1.set_title(_t(lang, "(b) 四维硬约束选型漏斗", "(b) Four-Gate Selection Funnel"), fontsize=FS_TITLE, pad=8)

    stages = [
        (0.15, 7.80, 9.7, 1.75, BLUE, TINT_BLUE, "01",
         _t(lang, "物理孔径与空间可辨识", "Aperture & Identifiability"),
         _t(lang, "剔除低频超指向失控方案", "Drops low-f unstable schemes")),
        (0.65, 5.65, 8.7, 1.75, AMBER, TINT_AMBER, "02",
         _t(lang, "端到端延迟与帧移红线", "Latency & Hop Budget"),
         _t(lang, "剔除非因果长前瞻批处理", "Drops non-causal lookahead")),
        (1.15, 3.50, 7.7, 1.75, PURPLE, TINT_PURPLE, "03",
         _t(lang, "算力、功耗与热预算", "Compute & Power"),
         _t(lang, "剔除超功耗重型神经网络", "Drops heavy neural stacks")),
        (1.65, 1.35, 6.7, 1.75, RED, TINT_RED, "04",
         _t(lang, "行业法规与量产认证", "Compliance Gates"),
         _t(lang, "锁定抗噪与环境鲁棒红线", "Locks certification bounds")),
    ]
    for sx, sy, sw, sh, ec, fc, num, title, sub in stages:
        poly = Polygon(
            [(sx, sy + sh), (sx + sw, sy + sh), (sx + sw - 0.34, sy), (sx + 0.34, sy)],
            closed=True, facecolor=fc, edgecolor=ec, lw=1.25, zorder=2,
        )
        ax1.add_patch(poly)
        ax1.text(5.0, sy + sh * 0.67, f"{num} · {title}", ha="center", va="center",
                 fontsize=9.6, fontweight="semibold", color=ec, zorder=4)
        ax1.text(5.0, sy + sh * 0.27, sub, ha="center", va="center",
                 fontsize=9.6, color=INK, zorder=4)

    _draw_arrow(ax1, (5.0, 1.30), (5.0, 0.90), color=GREEN, lw=1.8)
    _draw_box(
        ax1, 1.45, 0.05, 7.1, 0.82,
        _t(lang, "可行阵列 + 前端算法架构", "Feasible Array + Front-End"),
        fc=TINT_GREEN, ec=GREEN, tc=GREEN, fontsize=9.6, fontweight="semibold", rounding=0.14,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "七类硬件产品形态的四维硬约束包络与工程选型漏斗",
            "Seven Product Envelopes: Four-Dimensional Constraints & Selection Funnel",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig163: CSM Welch outer-product averaging & diagonal anatomy heatmap
# ===========================================================================
def fig163_csm_welch_diagonal_anatomy(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.0, 5.25))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.16, 1.0],
        left=0.03, right=0.94, bottom=0.12, top=0.83, wspace=0.16,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) Welch segmented outer-product averaging via draw_auto_box ---
    ax0.set_xlim(0.0, 10.2)
    ax0.set_ylim(0.0, 10.0)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 互谱矩阵（CSM）Welch 分段外积平均", "(a) Welch Segmented Outer-Product CSM"),
        fontsize=FS_TITLE, pad=8,
    )

    p_in, _ = draw_auto_box(
        ax0, 1.55, 8.20,
        _t(lang, "M 路时域录音\n$x_1[n],\\dots,x_M[n]$", "M-ch time signal\n$x_1[n],\\dots,x_M[n]$"),
        min_w=2.75, min_h=1.95, max_w=2.95,
        pad_px=(7.0, 6.0), fontsize=9.7, fontweight="semibold",
        facecolor=TINT_BLUE, edgecolor=BLUE, linewidth=1.25,
    )

    frame_specs = (
        (5.55, _t(lang, "第 1 帧加窗 FFT", "Block 1 Hann FFT")),
        (3.70, _t(lang, "第 2 帧 (50%重叠)", "Block 2\n(50% overlap)")),
        (1.85, _t(lang, "第 L 帧加窗 FFT", "Block L Hann FFT")),
    )
    frame_patches = []
    for fy, lbl in frame_specs:
        fp, _ = draw_auto_box(
            ax0, 1.55, fy, lbl,
            min_w=2.85, min_h=1.22, max_w=3.15,
            pad_px=(6.0, 5.0), fontsize=9.7,
            facecolor="#FFFFFF", edgecolor=CHARCOAL, linewidth=1.15,
        )
        frame_patches.append(fp)

    _draw_arrow(
        ax0,
        (1.55, p_in.get_y() - 0.06),
        (1.55, frame_patches[0].get_y() + frame_patches[0].get_height() + 0.06),
        color=BLUE, lw=1.45,
    )

    p_snap, _ = draw_auto_box(
        ax0, 4.92, 6.15,
        _t(
            lang,
            "频域快拍 $\\mathbf{x}[k,\\ell]$\n外积 $\\mathbf{x}[k,\\ell]\\mathbf{x}[k,\\ell]^H$",
            "Snapshot $\\mathbf{x}[k,\\ell]$\nOuter $\\mathbf{x}[k,\\ell]\\mathbf{x}[k,\\ell]^H$",
        ),
        min_w=2.55, min_h=2.35, max_w=2.85,
        pad_px=(7.0, 6.0), fontsize=9.7, fontweight="semibold",
        facecolor=TINT_AMBER, edgecolor=AMBER, linewidth=1.25,
    )
    snap_l = p_snap.get_x()
    for fp, ty in zip(frame_patches, (6.55, 6.10, 5.65)):
        fx_r = fp.get_x() + fp.get_width() + 0.05
        fy_c = fp.get_y() + fp.get_height() / 2.0
        _draw_arrow(ax0, (fx_r, fy_c), (snap_l - 0.06, ty), color=AMBER, lw=1.3)

    p_avg, _ = draw_auto_box(
        ax0, 8.35, 6.15,
        _t(
            lang,
            "L 帧统计平均\n$\\hat{\\mathbf{R}}[k]=\\frac{1}{L}\\sum_{\\ell=1}^{L}\\mathbf{x}\\mathbf{x}^H$\n压低随机交叉项",
            "L-block average\n$\\hat{\\mathbf{R}}[k]=\\frac{1}{L}\\sum_{\\ell=1}^{L}\\mathbf{x}\\mathbf{x}^H$\nSuppresses cross-noise",
        ),
        min_w=3.05, min_h=3.05, max_w=3.55,
        pad_px=(7.0, 8.5), fontsize=9.7, fontweight="semibold",
        linespacing=1.55,
        facecolor=TINT_GREEN, edgecolor=GREEN, linewidth=1.25,
    )
    _draw_arrow(
        ax0,
        (p_snap.get_x() + p_snap.get_width() + 0.06, 6.15),
        (p_avg.get_x() - 0.06, 6.15),
        color=GREEN, lw=1.6,
    )

    # Bottom physical split card sized strictly by draw_auto_box
    p_bot, _ = draw_auto_box(
        ax0, 6.68, 2.05,
        _t(
            lang,
            "分解：$\\hat{\\mathbf{R}}[k] \\approx \\sum_s q_s\\mathbf{a}_s\\mathbf{a}_s^H + \\sigma_v^2\\mathbf{I}$\n"
            "• 通道独立自噪声仅落主对角 $m=n$\n"
            "• 阵元空间相位差位于非对角 $m\\neq n$",
            "Split: $\\hat{\\mathbf{R}}[k] \\approx \\sum_s q_s\\mathbf{a}_s\\mathbf{a}_s^H + \\sigma_v^2\\mathbf{I}$\n"
            "• Self-noise piles on diagonal $m=n$\n"
            "• Inter-mic phase lives off-diag $m\\neq n$",
        ),
        min_w=6.20, min_h=2.70, max_w=6.80,
        pad_px=(8.0, 7.0), fontsize=9.7, linespacing=1.30,
        facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, linewidth=1.2,
    )
    _draw_arrow(
        ax0,
        (8.35, p_avg.get_y() - 0.06),
        (8.35, p_bot.get_y() + p_bot.get_height() + 0.06),
        color=CHARCOAL, lw=1.4,
    )

    # --- (b) 8x8 Hermitian CSM heatmap with symmetric conjugate pairs annotated ---
    M = 8
    angles = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    a_vec = np.exp(-1j * 2.5 * np.cos(angles - 0.5))
    rng = np.random.default_rng(163)
    L_blk = 60
    s_k = (rng.normal(size=L_blk) + 1j * rng.normal(size=L_blk)) / math.sqrt(2.0)
    n_k = math.sqrt(1.6 / 2.0) * (rng.normal(size=(M, L_blk)) + 1j * rng.normal(size=(M, L_blk)))
    X = a_vec[:, None] * s_k[None, :] + n_k
    R_hat = (X @ X.conj().T) / L_blk
    R_mag = np.abs(R_hat)

    im = ax1.imshow(R_mag, cmap="Blues", vmin=0.0, vmax=float(np.max(R_mag)) * 1.05, origin="upper")
    for m in range(M):
        ax1.add_patch(
            Rectangle((m - 0.5, m - 0.5), 1.0, 1.0, facecolor=RED, edgecolor="#FFFFFF", lw=1.2, alpha=0.88, zorder=3)
        )
        ax1.text(m, m, f"{R_mag[m, m]:.1f}", ha="center", va="center", color="#FFFFFF", fontsize=9.7, fontweight="semibold", zorder=4)

    # Annotate symmetric off-diagonal pairs (m,n) & (n,m) in clear zones away from callouts
    sym_pairs = ((5, 2), (7, 4))
    for r_i, c_i in sym_pairs:
        for rr, cc in ((r_i, c_i), (c_i, r_i)):
            ax1.add_patch(
                Rectangle((cc - 0.5, rr - 0.5), 1.0, 1.0, facecolor="none", edgecolor=BLUE, lw=1.1, ls="--", zorder=3)
            )
            ax1.text(cc, rr, f"{R_mag[rr, cc]:.1f}", ha="center", va="center", color=INK, fontsize=9.7, fontweight="semibold", zorder=4)

    cbar = fig.colorbar(im, ax=ax1, shrink=0.82, pad=0.03)
    cbar.set_label(_t(lang, r"互谱幅值 $|\hat{R}_{mn}|$", r"CSM magnitude $|\hat{R}_{mn}|$"), fontsize=9.8)
    cbar.ax.tick_params(labelsize=9.8)

    add_callout_box(
        ax1,
        _t(lang, "红色主对角：含自噪\n对角去零 (DR) 置零", "Red diag.: self-noise\nZeroed by DR"),
        xy=(1.50, 1.15),
        xytext=(3.45, 0.25),
        color=RED,
        fontsize=9.7,
        rad=0.14,
        ha="left",
    )
    add_callout_box(
        ax1,
        _t(
            lang,
            "厄米对称非对角项\n$|\\hat{R}_{mn}|=|\\hat{R}_{nm}|$",
            "Hermitian off-diag.\n$|\\hat{R}_{mn}|=|\\hat{R}_{nm}|$",
        ),
        xy=(1.95, 5.45),
        xytext=(-0.35, 6.78),
        color=BLUE,
        fontsize=9.7,
        rad=-0.12,
        ha="left",
    )

    ax1.set_xticks(range(M))
    ax1.set_yticks(range(M))
    ax1.set_xticklabels([str(i + 1) for i in range(M)], fontsize=9.8)
    ax1.set_yticklabels([str(i + 1) for i in range(M)], fontsize=9.8)
    ax1.set_xlabel(_t(lang, "阵元列索引 n", "Mic column index n"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "阵元行索引 m", "Mic row index m"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 8×8 厄米互谱矩阵对称解剖", "(b) 8x8 Hermitian CSM Anatomy"), fontsize=FS_TITLE)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "声学成像互谱矩阵（CSM）估计流程与对角去零（DR）物理机制",
            "Acoustic Imaging CSM Estimation and Diagonal Removal (DR) Mechanism",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig164: Acoustic imaging propagation model mismatch
# ===========================================================================
def fig164_imaging_model_mismatch(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    from codes.chapters.ch12.core.imaging import (
        conventional_weights,
        scan_power,
        source_power_csm,
        spherical_steering,
        two_cell_experiment,
    )

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.25))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.135, top=0.72, wspace=0.28)

    angles = 2.0 * np.pi * np.arange(8) / 8.0
    mics_true = np.column_stack([0.2 * np.cos(angles), 0.2 * np.sin(angles), np.zeros(8)])
    x_scan = np.linspace(-0.30, 0.30, 121)
    z_plane = 0.35
    grid = np.column_stack([x_scan, np.zeros_like(x_scan), np.full_like(x_scan, z_plane)])
    freq_hz = 5000.0
    c0 = 343.0

    src_pos = np.array([[-0.15, 0.0, z_plane], [0.15, 0.0, z_plane]])
    q_true_scan = np.array([1.0, 0.35])
    A_src = spherical_steering(mics_true, src_pos, freq_hz, sound_speed=c0)
    R_true = source_power_csm(A_src, q_true_scan)

    A_sph = spherical_steering(mics_true, grid, freq_hz, sound_speed=c0)
    b_sph = scan_power(R_true, conventional_weights(A_sph))

    dirs = grid / np.linalg.norm(grid, axis=1)[:, None]
    A_plane = np.exp(2j * np.pi * freq_hz / c0 * (mics_true @ dirs.T))
    b_plane = scan_power(R_true, conventional_weights(A_plane))

    rng = np.random.default_rng(164)
    mics_err = mics_true + np.column_stack([rng.uniform(-0.012, 0.012, size=(8, 2)), np.zeros(8)])
    A_pos_err = spherical_steering(mics_err, grid, freq_hz, sound_speed=c0)
    b_pos_err = scan_power(R_true, conventional_weights(A_pos_err))

    ax0.plot(x_scan * 100.0, b_sph, color=BLUE, ls="-", lw=2.2,
             label=_t(lang, "精确球面模型", "Matched model"))
    ax0.plot(x_scan * 100.0, b_plane, color=RED, ls="--", lw=1.9,
             label=_t(lang, "远场平面失配", "Plane mismatch"))
    ax0.plot(x_scan * 100.0, b_pos_err, color=AMBER, ls="-.", lw=1.9,
             label=_t(lang, "阵元偏 (±12 mm)", "Pos. err (±12 mm)"))

    for sx_cm in (-15.0, 15.0):
        ax0.axvline(sx_cm, color=MUTED, ls=":", lw=1.1)
    ax0.scatter([-15.0, 15.0], [1.0, 0.35], s=48, color=GREEN, edgecolor=INK, zorder=6,
                label=_t(lang, "真实源强", "True sources"))

    peak_plane_idx = int(np.argmax(b_plane[:60]))
    add_callout_box(
        ax0,
        _t(lang, "远场失配：主瓣\n峰值暴跌且偏移", "Far-field mismatch:\npeak drops & shifts"),
        xy=(float(x_scan[peak_plane_idx] * 100.0), float(b_plane[peak_plane_idx])),
        xytext=(-28.5, 1.18),
        color=RED,
        fontsize=9.6,
        rad=-0.14,
        ha="left",
    )

    ax0.set_xlim(-30.0, 30.0)
    ax0.set_ylim(0.0, 1.44)
    ax0.set_xlabel(_t(lang, "扫描坐标 x (cm)（z=35 cm）", "Scan x (cm) (z=35 cm)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "常规波束扫描源强", "Conventional scan power"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 传播与阵元失配退化", "(a) Scan Degradation"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=2, fontsize=9.6)

    # --- (b) Two-cell nonnegative inversion error under mismatch ---
    small = two_cell_experiment()
    W_nom = small["W"]
    P_nom = small["P"]
    q_gt = small["q"]

    q_match = small["cases"]["independent"]["gs"]["q"]
    A_mis = np.array([[1.0, 1.0], [np.exp(-1j * np.deg2rad(22.0)), np.exp(-2j * np.pi / 3.0 - 1j * np.deg2rad(22.0))]])
    R_mis = source_power_csm(A_mis, q_gt)
    b_mis = scan_power(R_mis, W_nom)
    q_phase = np.maximum(np.linalg.solve(P_nom, b_mis), 0.0)
    q_coh = small["cases"]["coherent"]["gs"]["q"]

    labels = [
        _t(lang, "真值", "Truth"),
        _t(lang, "匹配\n(独立)", "Match\n(indep.)"),
        _t(lang, "相位偏\n(22°)", "Phase\n(22°)"),
        _t(lang, "相干源\n失配", "Coher.\nmism."),
    ]
    q1_vals = [float(q_gt[0]), float(q_match[0]), float(q_phase[0]), float(q_coh[0])]
    q2_vals = [float(q_gt[1]), float(q_match[1]), float(q_phase[1]), float(q_coh[1])]

    x2 = np.arange(len(labels))
    w = 0.34
    bars1 = ax1.bar(x2 - w / 2, q1_vals, width=w, color=BLUE, edgecolor=INK, lw=0.7,
                    label=_t(lang, r"强源 $\hat{q}_1$（1.00）", r"Strong $\hat{q}_1$ (1.00)"))
    bars2 = ax1.bar(x2 + w / 2, q2_vals, width=w, color=AMBER, edgecolor=INK, lw=0.7, hatch="//",
                    label=_t(lang, r"弱源 $\hat{q}_2$（0.25）", r"Weak $\hat{q}_2$ (0.25)"))

    for bars in (bars1, bars2):
        for bar in bars:
            hv = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2.0, hv + 0.04, f"{hv:.2f}",
                     ha="center", va="bottom", fontsize=9.6, fontweight="semibold", color=INK,
                     bbox=dict(boxstyle="round,pad=0.06", fc=AXES_BG, ec="none", alpha=0.92))

    ax1.axhline(1.0, color=BLUE, ls=":", lw=1.0, alpha=0.7)
    ax1.axhline(0.25, color=AMBER, ls=":", lw=1.0, alpha=0.7)
    ax1.set_xticks(x2)
    ax1.set_xticklabels(labels, fontsize=9.6)
    ax1.set_ylim(0.0, 2.00)
    ax1.set_ylabel(_t(lang, "反演估计源强", "Inverted source power"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 两格非负反演源强偏差", "(b) Two-Cell Inversion Bias"), fontsize=FS_TITLE)
    ax1.grid(axis="y", ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=2, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "声学成像传播模型失配：扫描主瓣退化与非负反演源强误差",
            "Acoustic Imaging Model Mismatch: Scan Degradation and Inversion Bias",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig165: DAMAS Gauss-Seidel convergence & DR negative sidelobes
# ===========================================================================
def fig165_damas_convergence_dr_lobes(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    from codes.chapters.ch12.core.imaging import (
        conventional_weights,
        damas_gauss_seidel,
        point_spread_function,
        scan_power,
        source_power_csm,
    )

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.25))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.125, top=0.72, wspace=0.28)

    # --- (a) DAMAS Gauss-Seidel 1D convergence (explicit DAS dirty map input label!) ---
    M = 12
    d_m = 0.045
    f_hz = 3200.0
    c0 = 343.0
    mics_x = (np.arange(M) - (M - 1) / 2.0) * d_m
    thetas = np.linspace(-48.0, 48.0, 33)
    A = np.exp(-2j * np.pi * f_hz / c0 * np.outer(mics_x, np.sin(np.deg2rad(thetas))))
    W = conventional_weights(A)
    P = point_spread_function(W, A)

    idx1 = int(np.argmin(np.abs(thetas - (-12.0))))
    idx2 = int(np.argmin(np.abs(thetas - 9.0)))
    R_two = source_power_csm(A[:, [idx1, idx2]], np.array([1.0, 0.72]))
    b_dirty = scan_power(R_two, W)

    res10 = damas_gauss_seidel(P, b_dirty, iterations=10)
    res200 = damas_gauss_seidel(P, b_dirty, iterations=200)

    ax0.plot(thetas, b_dirty, color=MUTED, ls="--", lw=1.8,
             label=_t(lang, "DAS 脏图（输入观测）", "DAS dirty map (input)"))
    ax0.plot(thetas, res10["q"], color=AMBER, ls="-.", lw=1.9,
             label=_t(lang, "DAMAS 10 轮", "DAMAS 10 iters"))
    ax0.plot(thetas, res200["q"], color=GREEN, ls="-", lw=2.2,
             label=_t(lang, "DAMAS 200 轮", "DAMAS 200 iters"))
    ax0.scatter([float(thetas[idx1]), float(thetas[idx2])], [1.0, 0.72], s=52, marker="o",
                color=BLUE, edgecolor="#FFFFFF", lw=0.7, zorder=6,
                label=_t(lang, "真实源强", "True power"))

    ax0.set_xlim(-48.0, 48.0)
    ax0.set_ylim(-0.04, 1.32)
    ax0.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "估计源强（相对值）", "Estimated source power"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) DAMAS 非负反卷积迭代收敛", "(a) DAMAS Iterative Convergence"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=2, fontsize=9.6)

    # --- (b) Diagonal Removal (DR) negative sidelobes ---
    M2 = 8
    mics2 = (np.arange(M2) - (M2 - 1) / 2.0) * 0.05
    th2 = np.linspace(-60.0, 60.0, 241)
    A2 = np.exp(-2j * np.pi * 3000.0 / c0 * np.outer(mics2, np.sin(np.deg2rad(th2))))
    W2 = conventional_weights(A2)
    a_s0 = A2[:, int(np.argmin(np.abs(th2 - 0.0)))]
    a_ref = A2[:, int(np.argmin(np.abs(th2 - 28.0)))]
    v_coh = a_s0 + 0.45 * np.exp(1j * 0.6) * a_ref
    R_full = np.outer(v_coh, v_coh.conj()) + 1.2 * np.eye(M2)
    R_dr = R_full.copy()
    np.fill_diagonal(R_dr, 0.0)

    b_full = scan_power(R_full, W2)
    b_dr = scan_power(R_dr, W2) / (1.0 - 1.0 / M2)

    ax1.axhline(0.0, color=CHARCOAL, lw=1.1, ls="-")
    ax1.plot(th2, b_full, color=BLUE, ls="--", lw=1.8,
             label=_t(lang, "完整 CSM（含自噪底）", "Full CSM (noise floor)"))
    ax1.plot(th2, b_dr, color=RED, ls="-", lw=2.1,
             label=_t(lang, "对角去零 DR（负旁瓣）", "DR (negative lobes)"))
    ax1.fill_between(th2, b_dr, 0.0, where=(b_dr < 0.0), color=RED, alpha=0.22, interpolate=True)

    min_i = int(np.argmin(b_dr))
    add_callout_box(
        ax1,
        _t(
            lang,
            "去对角后矩阵不定\n→ 旁瓣二次型跌破 0！",
            "Zeroing diag breaks PSD\n" + r"$\to$ quadratic form < 0!",
        ),
        xy=(float(th2[min_i]), float(b_dr[min_i])),
        xytext=(-57.0, -0.44),
        color=RED,
        fontsize=9.6,
        rad=-0.12,
        ha="left",
    )

    ax1.set_xlim(-60.0, 60.0)
    ax1.set_ylim(-0.68, 1.85)
    ax1.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "波束扫描功率（线性）", "Beamformed power (linear)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 对角去零（DR）负旁瓣成因", "(b) DR Negative Sidelobes"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=1, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "DAMAS 反卷积迭代收敛与对角去零（DR）负旁瓣物理机制",
            "DAMAS Iterative Deconvolution and Diagonal-Removal Negative Sidelobes",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig166: 2x2 Industrial acoustic imaging panorama
# ===========================================================================
def fig166_spiral_shear_parallax_funcbf(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(2, 2, figsize=(8.9, 7.85))
    fig.subplots_adjust(left=0.085, right=0.975, bottom=0.075, top=0.88, wspace=0.26, hspace=0.42)
    ax_a, ax_b, ax_c, ax_d = axes.ravel()

    # --- (a) Golden-angle logarithmic spiral array (64 mics) ---
    M_sp = 64
    golden_angle = 2.0 * np.pi * (1.0 - 1.0 / ((1.0 + math.sqrt(5.0)) / 2.0))
    idx_m = np.arange(1, M_sp + 1)
    r_m = 0.25 * np.sqrt(idx_m / M_sp)
    phi_m = idx_m * golden_angle
    xs_m = r_m * np.cos(phi_m) * 100.0
    ys_m = r_m * np.sin(phi_m) * 100.0

    for gx in np.linspace(-20, 20, 5):
        ax_a.plot([gx, gx], [-20, 20], color=GRID, lw=0.7, ls=":")
        ax_a.plot([-20, 20], [gx, gx], color=GRID, lw=0.7, ls=":")
    ax_a.add_patch(Circle((0.0, 0.0), 26.0, fill=False, ec=BORDER, ls="--", lw=1.0))
    ax_a.scatter(xs_m, ys_m, s=28, color=BLUE, edgecolor="#FFFFFF", lw=0.5, zorder=5)
    ax_a.text(
        0.0, -36.5,
        _t(lang, "黄金角 137.5° 打破周期对称压低栅瓣", "137.5° golden angle suppresses grating lobes"),
        fontsize=9.6, color=BLUE, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_BLUE, ec=BLUE, lw=0.85),
    )
    ax_a.set_xlim(-35.0, 35.0)
    ax_a.set_ylim(-44.0, 30.0)
    ax_a.set_yticks([-20, 0, 20])
    ax_a.set_aspect("equal")
    ax_a.set_xlabel("x (cm)", fontsize=FS_LABEL)
    ax_a.set_ylabel("y (cm)", fontsize=FS_LABEL)
    ax_a.set_title(_t(lang, "(a) 64 麦黄金角螺旋阵", "(a) 64-Mic Golden-Angle Spiral"), fontsize=FS_TITLE)

    # --- (b) Wind-tunnel shear-layer refraction & Amiet correction ---
    ax_b.set_xlim(0.0, 10.0)
    ax_b.set_ylim(0.0, 6.4)
    ax_b.axis("off")
    ax_b.set_title(_t(lang, "(b) 风洞剪切层折射与 Amiet 校正", "(b) Shear-Layer Refraction & Amiet"), fontsize=FS_TITLE, pad=6)

    ax_b.add_patch(Rectangle((0.2, 0.25), 9.6, 2.75, facecolor=TINT_BLUE, edgecolor="none", zorder=1))
    ax_b.add_patch(Rectangle((0.2, 3.00), 9.6, 2.95, facecolor=AXES_BG, edgecolor="none", zorder=1))
    ax_b.axhline(3.00, xmin=0.02, xmax=0.98, color=AMBER, ls="-", lw=2.2, zorder=3)
    ax_b.text(0.4, 3.22, _t(lang, "剪切层界面", "Shear layer"), fontsize=9.6, color=AMBER, fontweight="semibold", va="bottom")
    ax_b.text(0.4, 2.50, _t(lang, r"主流区 ($U_0 \rightarrow$)", r"Main flow ($U_0 \rightarrow$)"), fontsize=9.6, color=BLUE, fontweight="semibold", va="center")
    ax_b.text(0.4, 5.45, _t(lang, "静止空气区", "Quiescent air"), fontsize=9.6, color=MUTED)

    for fy in (1.25, 1.92):
        _draw_arrow(ax_b, (0.45, fy), (1.85, fy), color=BLUE, lw=1.2, mutation_scale=9)

    p_src = (2.6, 1.15)
    p_cross = (5.8, 3.00)
    p_mic = (7.0, 5.20)
    slope = (p_cross[0] - p_mic[0]) / (p_cross[1] - p_mic[1])
    x_app = p_cross[0] + slope * (p_src[1] - p_cross[1])
    p_app = (x_app, p_src[1])

    ax_b.plot([p_src[0], p_cross[0], p_mic[0]], [p_src[1], p_cross[1], p_mic[1]],
              color=BLUE, lw=2.1, zorder=5)
    ax_b.plot([p_cross[0], p_app[0]], [p_cross[1], p_app[1]], color=RED, ls="--", lw=1.6, zorder=4)
    ax_b.scatter([p_src[0]], [p_src[1]], s=75, color=GREEN, edgecolor=INK, zorder=6)
    ax_b.scatter([p_app[0]], [p_app[1]], s=65, marker="X", color=RED, zorder=6)
    ax_b.plot([5.6, 8.4], [5.25, 5.25], color=CHARCOAL, lw=3.0, zorder=5)
    ax_b.scatter(np.linspace(5.8, 8.2, 6), np.full(6, 5.25), s=22, color=BLUE, zorder=6)

    ax_b.text(p_src[0], 0.55, _t(lang, "真实源", "True src"), ha="center", va="center", fontsize=9.6, color=GREEN, fontweight="semibold")
    ax_b.text(p_app[0] + 0.15, 0.55, _t(lang, "表观偏移源", "Apparent src"), ha="left", va="center", fontsize=9.6, color=RED, fontweight="semibold")
    _draw_arrow(ax_b, (p_src[0] + 0.25, 1.15), (p_app[0] - 0.22, 1.15), color=RED, lw=1.4)
    ax_b.text(
        (p_src[0] + p_app[0]) / 2.0 + 0.10, 1.68,
        _t(lang, "偏移 Δx", "Shift Δx"),
        ha="center", va="bottom", fontsize=9.6, color=RED, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.14", fc=TINT_BLUE, ec="none", alpha=0.95),
        zorder=7,
    )
    ax_b.text(7.0, 5.55, _t(lang, "麦克风阵列", "Mic array"), ha="center", va="bottom", fontsize=9.6, color=INK, fontweight="semibold")

    # --- (c) Optical camera vs acoustic array parallax geometry ---
    ax_c.set_xlim(0.0, 10.2)
    ax_c.set_ylim(0.0, 6.4)
    ax_c.axis("off")
    ax_c.set_title(_t(lang, "(c) 光学镜头与声学阵视差几何", "(c) Camera vs. Array Parallax"), fontsize=FS_TITLE, pad=6)

    p_arr = (1.5, 2.2)
    p_cam = (1.5, 4.4)
    ax_c.plot([1.5, 1.5], [1.1, 5.2], color=CHARCOAL, lw=2.6)
    ax_c.scatter([p_arr[0]], [p_arr[1]], s=65, color=BLUE, edgecolor=INK, zorder=6)
    ax_c.scatter([p_cam[0]], [p_cam[1]], s=65, marker="s", color=AMBER, edgecolor=INK, zorder=6)
    ax_c.text(1.25, 2.2, _t(lang, "阵心", "Array"), ha="right", va="center", fontsize=9.6, color=BLUE, fontweight="semibold")
    ax_c.text(1.25, 4.4, _t(lang, "镜头", "Cam"), ha="right", va="center", fontsize=9.6, color=AMBER, fontweight="semibold")
    ax_c.text(1.25, 3.3, _t(lang, "基线 b", "Base b"), ha="right", va="center", fontsize=9.6, color=CHARCOAL)

    p_near = (4.6, 2.2)
    p_far = (8.8, 2.2)
    ax_c.plot([4.6, 4.6], [1.35, 4.65], color=RED, ls=":", lw=1.2)
    ax_c.plot([8.8, 8.8], [1.35, 4.65], color=GREEN, ls=":", lw=1.2)
    ax_c.scatter([p_near[0]], [p_near[1]], s=65, color=RED, zorder=6)
    ax_c.scatter([p_far[0]], [p_far[1]], s=65, color=GREEN, zorder=6)

    ax_c.plot([p_arr[0], p_far[0]], [p_arr[1], p_far[1]], color=BLUE, lw=1.7)
    ax_c.plot([p_cam[0], p_near[0]], [p_cam[1], p_near[1]], color=RED, ls="--", lw=1.6)
    ax_c.plot([p_cam[0], p_far[0]], [p_cam[1], p_far[1]], color=GREEN, ls="-.", lw=1.6)

    ax_c.text(4.6, 5.95, _t(lang, "近距 $z_1$\n大视差角", "Near $z_1$\nLarge angle"),
              ha="center", va="top", fontsize=9.6, color=RED, fontweight="semibold")
    ax_c.text(8.8, 5.95, _t(lang, "远距 $z_2$\n视差趋小", "Far $z_2$\nSmall angle"),
              ha="center", va="top", fontsize=9.6, color=GREEN, fontweight="semibold")
    ax_c.text(
        5.2, 0.55,
        _t(lang, r"视差 $\Delta\alpha \approx \arctan(b/z)$：近场按 $z$ 标定",
           r"$\Delta\alpha \approx \arctan(b/z)$: calibrate with $z$"),
        ha="center", va="center", fontsize=9.6, color=INK,
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_NEUTRAL, ec=BORDER, lw=0.85),
    )

    # --- (d) Functional beamforming R^(1/nu) sidelobe suppression ---
    from codes.chapters.ch12.core.imaging import conventional_weights
    M_f = 16
    mics_f = (np.arange(M_f) - (M_f - 1) / 2.0) * 0.04
    th_f = np.linspace(-50.0, 50.0, 401)
    A_f = np.exp(-2j * np.pi * 3500.0 / 343.0 * np.outer(mics_f, np.sin(np.deg2rad(th_f))))
    W_f = conventional_weights(A_f)
    a0 = A_f[:, int(np.argmin(np.abs(th_f)))]
    R_f = np.outer(a0, a0.conj()) + 1e-6 * np.eye(M_f)
    eigvals, eigvecs = np.linalg.eigh(R_f)
    eigvals = np.maximum(eigvals, 1e-12)

    for nu, col, ls in ((1, BLUE, "--"), (4, AMBER, "-."), (16, GREEN, "-")):
        R_pow = (eigvecs * (eigvals ** (1.0 / nu))) @ eigvecs.conj().T
        p_raw = np.real(np.einsum("mg,mn,ng->g", W_f.conj(), R_pow, W_f))
        p_func = np.maximum(p_raw, 1e-12) ** nu
        p_db = 10.0 * np.log10(p_func / np.max(p_func))
        ax_d.plot(
            th_f, p_db, color=col, ls=ls, lw=2.0,
            label=_t(lang, f"$\\nu={nu}$" + ("（常规）" if nu == 1 else ""), f"$\\nu={nu}$" + (" (conv.)" if nu == 1 else "")),
        )

    ax_d.set_xlim(-50.0, 50.0)
    ax_d.set_ylim(-65.0, 4.0)
    ax_d.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"), fontsize=FS_LABEL)
    ax_d.set_ylabel(_t(lang, "归一化响应 (dB)", "Normalized (dB)"), fontsize=FS_LABEL)
    ax_d.set_title(_t(lang, r"(d) 函数波束形成 $\mathbf{R}^{1/\nu}$", r"(d) Functional BF $\mathbf{R}^{1/\nu}$"), fontsize=FS_TITLE)
    ax_d.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax_d, ncol=3, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "工业声学成像物理全景：螺旋阵、风洞折射、视差与函数波束形成",
            "Industrial Acoustic Imaging: Spiral Array, Shear Layer, Parallax & Functional BF",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig167: 3-node DANSE compression broadcast topology & bandwidth savings
# ===========================================================================
def fig167_danse_compression_broadcast(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(8.9, 5.75))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.26, 0.92],
        left=0.03, right=0.975, bottom=0.115, top=0.69, wspace=0.22,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) 3-node DANSE topology & effective global weight (no undefined h_11, no zh 'ch') ---
    ax0.set_xlim(0.0, 10.2)
    ax0.set_ylim(0.0, 10.2)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 3 节点压缩广播与有效全局权重", "(a) 3-Node Compression & Global Weight"),
        fontsize=FS_TITLE, pad=8,
    )

    p_n1, _ = draw_auto_box(
        ax0, 5.10, 8.20,
        _t(
            lang,
            "节点 1（本地 $M_1$ 麦 $\\mathbf{x}_1$）\n"
            "局部融合 $\\tilde{\\mathbf{x}}_1=[\\mathbf{x}_1^\\top, z_2, z_3]^\\top$\n"
            "输出 $\\hat{d}_1=\\mathbf{h}_1^H\\tilde{\\mathbf{x}}_1=(\\mathbf{T}_1\\mathbf{h}_1)^H\\mathbf{x}$",
            "Node 1 (local $M_1$ mics $\\mathbf{x}_1$)\n"
            "Fuses $\\tilde{\\mathbf{x}}_1=[\\mathbf{x}_1^\\top, z_2, z_3]^\\top$\n"
            "Out $\\hat{d}_1=\\mathbf{h}_1^H\\tilde{\\mathbf{x}}_1=(\\mathbf{T}_1\\mathbf{h}_1)^H\\mathbf{x}$",
        ),
        min_w=6.20, min_h=2.75, max_w=7.40,
        pad_px=(7.0, 6.0), fontsize=9.6, fontweight="semibold",
        facecolor=TINT_GREEN, edgecolor=GREEN, linewidth=1.25,
    )

    p_n2, _ = draw_auto_box(
        ax0, 2.30, 3.65,
        _t(
            lang,
            "节点 2（$M_2$ 麦 $\\mathbf{x}_2$）\n"
            "压缩 $M_2 \\to 1$ 路\n"
            "广播 $z_2 = \\mathbf{f}_2^H \\mathbf{x}_2$",
            "Node 2 ($M_2$ mics $\\mathbf{x}_2$)\n"
            "Compresses $M_2 \\to 1$ ch\n"
            "TX $z_2 = \\mathbf{f}_2^H \\mathbf{x}_2$",
        ),
        min_w=3.85, min_h=2.45, max_w=4.35,
        pad_px=(6.0, 6.0), fontsize=9.6,
        facecolor=TINT_BLUE, edgecolor=BLUE, linewidth=1.25,
    )

    p_n3, _ = draw_auto_box(
        ax0, 7.90, 3.65,
        _t(
            lang,
            "节点 3（$M_3$ 麦 $\\mathbf{x}_3$）\n"
            "压缩 $M_3 \\to 1$ 路\n"
            "广播 $z_3 = \\mathbf{f}_3^H \\mathbf{x}_3$",
            "Node 3 ($M_3$ mics $\\mathbf{x}_3$)\n"
            "Compresses $M_3 \\to 1$ ch\n"
            "TX $z_3 = \\mathbf{f}_3^H \\mathbf{x}_3$",
        ),
        min_w=3.85, min_h=2.45, max_w=4.35,
        pad_px=(6.0, 6.0), fontsize=9.6,
        facecolor=TINT_PURPLE, edgecolor=PURPLE, linewidth=1.25,
    )

    n1_b = p_n1.get_y() - 0.06
    n2_t = p_n2.get_y() + p_n2.get_height() + 0.06
    n3_t = p_n3.get_y() + p_n3.get_height() + 0.06
    _draw_arrow(ax0, (2.65, n2_t), (3.85, n1_b), color=BLUE, lw=1.7)
    _draw_arrow(ax0, (7.55, n3_t), (6.35, n1_b), color=PURPLE, lw=1.7)

    n2_r = p_n2.get_x() + p_n2.get_width() + 0.06
    n3_l = p_n3.get_x() - 0.06
    _draw_arrow(ax0, (n2_r, 3.85), (n3_l, 3.85), color=MUTED, lw=1.2, ls="--")
    _draw_arrow(ax0, (n3_l, 3.45), (n2_r, 3.45), color=MUTED, lw=1.2, ls="--")

    ax0.text(2.15, 5.85, _t(lang, r"$z_2$（1 路）", r"$z_2$ (1 ch)"), fontsize=9.6, color=BLUE, fontweight="semibold", ha="center")
    ax0.text(8.05, 5.85, _t(lang, r"$z_3$（1 路）", r"$z_3$ (1 ch)"), fontsize=9.6, color=PURPLE, fontweight="semibold", ha="center")
    ax0.text(5.10, 4.35, _t(lang, "互发 1 路", "1-ch"), fontsize=9.6, color=MUTED, ha="center")

    # Aligned with Ch 13 Eq. (13-12): local block f_1 + remote g_12 f_2, g_13 f_3 (no undefined h_11!)
    draw_auto_box(
        ax0, 5.10, 0.95,
        _t(
            lang,
            r"等效全局权重：$\mathbf{w}_{1,\mathrm{eff}}=\mathbf{T}_1\mathbf{h}_1=[\mathbf{f}_1^\top,\,g_{12}\mathbf{f}_2^\top,\,g_{13}\mathbf{f}_3^\top]^\top$",
            r"Global weight: $\mathbf{w}_{1,\mathrm{eff}}=\mathbf{T}_1\mathbf{h}_1=[\mathbf{f}_1^\top,\,g_{12}\mathbf{f}_2^\top,\,g_{13}\mathbf{f}_3^\top]^\top$",
        ),
        min_w=9.40, min_h=1.25, max_w=9.95,
        pad_px=(7.0, 6.0), fontsize=9.6, fontweight="semibold",
        facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, linewidth=1.2,
    )

    # --- (b) Total network broadcast channels: Centralized vs DANSE ---
    m_per_node = np.array([2, 4, 6, 8, 10, 12])
    u_nodes = 3
    ch_central = u_nodes * m_per_node
    ch_danse_q1 = np.full_like(m_per_node, u_nodes * 1)
    ch_danse_q2 = np.full_like(m_per_node, u_nodes * 2)

    ax1.plot(m_per_node, ch_central, color=RED, ls="--", marker="s", ms=6.0, lw=2.1,
             label=_t(lang, "集中式全通道 ($UM_u$)", "Centralized ($UM_u$)"))
    ax1.plot(m_per_node, ch_danse_q2, color=AMBER, ls="-.", marker="^", ms=6.0, lw=1.9,
             label=_t(lang, "DANSE ($Q=2$ 路/节点)", "DANSE ($Q=2$/node)"))
    ax1.plot(m_per_node, ch_danse_q1, color=GREEN, ls="-", marker="o", ms=6.5, lw=2.3,
             label=_t(lang, "DANSE 单路 ($Q=1$)", "DANSE scalar ($Q=1$)"))

    ax1.fill_between(m_per_node, ch_danse_q1, ch_central, color=GREEN, alpha=0.10)

    add_callout_box(
        ax1,
        _t(lang, "$M_u=8$ 仅发 3 路\n带宽直降 87.5%", "$M_u=8$: 3 vs 24 ch\n87.5% saved"),
        xy=(8.0, 23.4),
        xytext=(5.2, 14.5),
        color=GREEN,
        fontsize=9.6,
        rad=0.14,
        ha="left",
    )

    ax1.set_xticks(m_per_node)
    ax1.set_xlim(1.5, 12.6)
    ax1.set_ylim(0.0, 40.5)
    ax1.set_xlabel(_t(lang, "每节点麦克风数 $M_u$ ($U=3$)", "Mics/node $M_u$ ($U=3$)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "每帧广播总路数", "Total broadcast ch/frame"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 全网无线带宽对比", "(b) Network Broadcast Cost"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=1, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式协同增强（DANSE）：节点压缩广播拓扑与带宽节省",
            "Distributed Enhancement (DANSE): Compression Topology & Bandwidth Savings",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# fig168: Distributed compression dimension boundary (white vs Q-interferers)
# ===========================================================================
def fig168_distributed_dim_boundary(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    M_u = 4
    M = 2 * M_u
    pos1 = np.column_stack([np.arange(M_u) * 0.04, np.zeros(M_u)])
    pos2 = np.column_stack([np.arange(M_u) * 0.04 + 0.60, np.full(M_u, 0.25)])
    pos = np.vstack([pos1, pos2])

    def steer(deg: float, f_hz: float = 2000.0) -> np.ndarray:
        th = math.radians(deg)
        u = np.array([math.cos(th), math.sin(th)])
        return np.exp(-2j * np.pi * f_hz / 343.0 * (pos @ u))

    a_s = steer(25.0)

    def mwf_out_sinr_db(R_ss: np.ndarray, R_nn: np.ndarray, T_mat: np.ndarray) -> float:
        R_xx = R_ss + R_nn
        R_tilde = T_mat.conj().T @ R_xx @ T_mat
        r_tilde = T_mat.conj().T @ (R_ss[:, 0])
        h = np.linalg.solve(R_tilde, r_tilde)
        w_eff = T_mat @ h
        p_sig = float(np.real(w_eff.conj().T @ R_ss @ w_eff))
        p_noi = float(np.real(w_eff.conj().T @ R_nn @ w_eff))
        return 10.0 * math.log10(max(p_sig, 1e-15) / max(p_noi, 1e-15))

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.9, 5.35))
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.14, top=0.71, wspace=0.28)

    # --- (a) Uncorrelated white sensor noise: Q=1 scalar broadcast is lossless ---
    snr_in_db = np.linspace(-5.0, 20.0, 11)
    sinr_cent = []
    sinr_danse1 = []
    sinr_local = []

    T_cent = np.eye(M, dtype=complex)
    T_loc = np.vstack([np.eye(M_u, dtype=complex), np.zeros((M_u, M_u), dtype=complex)])
    f2_white = a_s[M_u:].reshape(M_u, 1)
    T_danse1 = np.zeros((M, M_u + 1), dtype=complex)
    T_danse1[:M_u, :M_u] = np.eye(M_u)
    T_danse1[M_u:, M_u:] = f2_white

    for s_db in snr_in_db:
        sig_p = 10.0 ** (s_db / 10.0)
        R_ss = sig_p * np.outer(a_s, a_s.conj())
        R_nn = np.eye(M, dtype=complex)
        sinr_cent.append(mwf_out_sinr_db(R_ss, R_nn, T_cent))
        sinr_danse1.append(mwf_out_sinr_db(R_ss, R_nn, T_danse1))
        sinr_local.append(mwf_out_sinr_db(R_ss, R_nn, T_loc))

    assert np.max(np.abs(np.array(sinr_cent) - np.array(sinr_danse1))) < 1e-9

    ax0.plot(snr_in_db, sinr_cent, color=BLUE, ls="-", lw=2.6,
             label=_t(lang, "集中式 8 麦 MWF", "Centralized 8-mic"))
    ax0.plot(snr_in_db, sinr_danse1, color=GREEN, ls="--", marker="o", ms=5.8, lw=1.8,
             markerfacecolor="#FFFFFF", markeredgewidth=1.4,
             label=_t(lang, "DANSE 单路 ($Q=1$，重合)", "DANSE $Q=1$ (exact)"))
    ax0.plot(snr_in_db, sinr_local, color=MUTED, ls="-.", marker="s", ms=4.8, lw=1.7,
             label=_t(lang, "仅本地 4 麦 MWF", "Local 4-mic only"))

    add_callout_box(
        ax0,
        _t(lang, "无损重合\n误差 = 0.00 dB", "Lossless match\nGap = 0.00 dB"),
        xy=(10.0, sinr_cent[6]),
        xytext=(-4.0, 24.5),
        color=GREEN,
        fontsize=9.6,
        rad=-0.12,
        ha="left",
    )

    ax0.set_xlim(-5.5, 20.5)
    ax0.set_ylim(-1.0, 31.5)
    ax0.set_xlabel(_t(lang, "单麦输入 SNR (dB)", "Input per-mic SNR (dB)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "输出 SINR (dB)", "Output SINR (dB)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 白噪声：单路 $Q=1$ 无损", "(a) White Noise: $Q=1$ Lossless"), fontsize=FS_TITLE)
    ax0.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax0, ncol=1, fontsize=9.6)

    # --- (b) Fixed subspace basis (non-adaptive): Q = 1 + K_int = 3 vs adaptive DANSE Q=1 ---
    M1_b, M2_b = 1, 4
    M_b = M1_b + M2_b
    pos2_x = np.arange(M2_b) * 0.04
    f_b, c_b = 4287.5, 343.0
    steer_n2 = lambda sin_th: np.exp(-2j * np.pi * f_b / c_b * pos2_x * sin_th)

    a_sb = np.concatenate([[1.0], 0.25 * steer_n2(0.0)])
    a_i1b = np.concatenate([[1.0], 1.2 * steer_n2(0.5)])
    a_i2b = np.concatenate([[1.0], 1.2 * steer_n2(-0.5)])
    R_ss_b = 1.0 * np.outer(a_sb, a_sb.conj())
    R_nn_b = (
        0.08 * np.eye(M_b, dtype=complex)
        + 25.0 * np.outer(a_i1b, a_i1b.conj())
        + 25.0 * np.outer(a_i2b, a_i2b.conj())
    )

    T_cent_b = np.eye(M_b, dtype=complex)
    opt_sinr = mwf_out_sinr_db(R_ss_b, R_nn_b, T_cent_b)

    B_raw = np.column_stack([a_sb[M1_b:], a_i1b[M1_b:], a_i2b[M1_b:], steer_n2(1.0)])
    Q_basis, _ = np.linalg.qr(B_raw)

    dims = [1, 2, 3, 4]
    sinr_by_dim = []
    for q_dim in dims:
        T_q = np.zeros((M_b, M1_b + q_dim), dtype=complex)
        T_q[:M1_b, :M1_b] = np.eye(M1_b)
        T_q[M1_b:, M1_b:] = Q_basis[:, :q_dim]
        sinr_by_dim.append(mwf_out_sinr_db(R_ss_b, R_nn_b, T_q))

    ax1.axhline(opt_sinr, color=BLUE, ls="--", lw=1.7,
                label=_t(lang, f"集中式/自适应 DANSE ($Q=1$): {opt_sinr:.1f} dB", f"Cent./Adapt. DANSE ($Q=1$): {opt_sinr:.1f} dB"))
    ax1.plot(dims, sinr_by_dim, color=RED, ls="-", marker="D", ms=7.0, lw=2.3,
             markerfacecolor="#FFFFFF", markeredgewidth=1.6,
             label=_t(lang, "固定子空间基（非自适应）", "Fixed subspace basis (non-adapt.)"))
    ax1.scatter([3], [sinr_by_dim[2]], s=95, color=GREEN, edgecolor=INK, lw=1.0, zorder=6)

    for d_i, val in zip(dims, sinr_by_dim):
        if d_i == 3:
            ax1.text(d_i + 0.08, val - 0.85, f"{val:.1f} dB", ha="center", va="top",
                     fontsize=9.6, fontweight="semibold", color=GREEN)
        elif d_i == 2:
            ax1.text(d_i - 0.12, val + 0.95, f"{val:.1f} dB", ha="center", va="bottom",
                     fontsize=9.6, fontweight="semibold", color=INK,
                     bbox=dict(boxstyle="round,pad=0.08", fc=AXES_BG, ec="none", alpha=0.92))
        else:
            ax1.text(d_i, val + 0.72, f"{val:.1f} dB", ha="center", va="bottom",
                     fontsize=9.6, fontweight="semibold", color=INK,
                     bbox=dict(boxstyle="round,pad=0.08", fc=AXES_BG, ec="none", alpha=0.92))

    add_callout_box(
        ax1,
        _t(
            lang,
            "固定基须 $Q=1+K_{\\mathrm{int}}=3$\n方包住目标+2干扰；\n在线 DANSE 仅需 $Q=1$",
            "Fixed basis needs $Q=1+K_{\\mathrm{int}}=3$\nfor target + 2 interferers;\nadaptive DANSE needs $Q=1$",
        ),
        xy=(2.94, sinr_by_dim[2] + 0.35),
        xytext=(0.75, 14.3),
        color=GREEN,
        fontsize=9.6,
        rad=-0.12,
        ha="left",
    )

    ax1.set_xticks(dims)
    ax1.set_xticklabels([
        _t(lang, "1\n(目标)", "1\n(tgt)"),
        _t(lang, "2\n(+1干)", "2\n(+1 int)"),
        _t(lang, "3\n($1+K_{\\mathrm{int}}$)", "3\n($1+K_{\\mathrm{int}}$)"),
        _t(lang, "4\n(全路)", "4\n(raw)"),
    ], fontsize=9.6)
    ax1.set_xlim(0.60, 4.45)
    ax1.set_ylim(2.2, 17.5)
    ax1.set_xlabel(_t(lang, "固定基广播维数 $Q$ ($K_{\\mathrm{int}}=2$)", "Fixed-basis dim $Q$ ($K_{\\mathrm{int}}=2$)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "输出 SINR (dB)", "Output SINR (dB)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 强相关干扰：$Q$ 维数口径对比", "(b) Correlated Interferers: $Q$ Bound"), fontsize=FS_TITLE)
    ax1.grid(True, ls="--", alpha=0.45)
    place_top_legend(ax1, ncol=1, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式音频压缩的维数边界：白噪声无损等价与强相关干扰受限",
            "Distributed Compression Dimension Boundary: White Noise vs. Correlated Interferers",
        ),
        y=0.968,
    )
    return fig


# ===========================================================================
# Registry, verification, and CLI runner
# ===========================================================================
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig155_kalman_precision_chi2_gate.png": fig155_kalman_precision_chi2_gate,
    "fig156_gmphd_intensity_ospa_gospa.png": fig156_gmphd_intensity_ospa_gospa,
    "fig157_doa_track_beam_dual_clock.png": fig157_doa_track_beam_dual_clock,
    "fig158_asrc_ring_buffer_farrow.png": fig158_asrc_ring_buffer_farrow,
    "fig159_spectral_sub_musical_noise.png": fig159_spectral_sub_musical_noise,
    "fig160_realtime_frame_rtf_gantt.png": fig160_realtime_frame_rtf_gantt,
    "fig161_multitalker_wer_metrics.png": fig161_multitalker_wer_metrics,
    "fig162_product_envelope_funnel.png": fig162_product_envelope_funnel,
    "fig163_csm_welch_diagonal_anatomy.png": fig163_csm_welch_diagonal_anatomy,
    "fig164_imaging_model_mismatch.png": fig164_imaging_model_mismatch,
    "fig165_damas_convergence_dr_lobes.png": fig165_damas_convergence_dr_lobes,
    "fig166_spiral_shear_parallax_funcbf.png": fig166_spiral_shear_parallax_funcbf,
    "fig167_danse_compression_broadcast.png": fig167_danse_compression_broadcast,
    "fig168_distributed_dim_boundary.png": fig168_distributed_dim_boundary,
}


def _check_english_cjk(fig: matplotlib.figure.Figure) -> list[str]:
    bad: list[str] = []
    for artist in fig.findobj(matplotlib.text.Text, include_self=True):
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if txt and _CJK_FULLWIDTH_RE.search(txt):
            bad.append(txt)
    return bad


def build_all(
    lang: str = "both",
    *,
    only: list[str] | None = None,
    check_collisions: bool = True,
) -> dict[str, Any]:
    """Generate all (or selected) Part 3 bilingual figures and return a report."""
    lang_norm = lang.strip().lower()
    if lang_norm == "both":
        langs = ["zh", "en"]
    elif lang_norm in ("zh", "en"):
        langs = [lang_norm]
    else:
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh', 'en', or 'both'.")

    selected: list[tuple[str, Callable[[str], matplotlib.figure.Figure]]] = []
    for fname, builder in FIGURE_BUILDERS.items():
        if only:
            if not any(tok in fname for tok in only):
                continue
        selected.append((fname, builder))

    summary: dict[str, Any] = {
        "generated": [],
        "collision_issues": {},
        "cjk_issues": {},
        "total_bytes": 0,
    }

    for cur_lang in langs:
        out_dir = FIG_DIR_ZH if cur_lang == "zh" else FIG_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)
        for fname, builder in selected:
            fig = builder(lang=cur_lang)
            w_in, h_in = fig.get_size_inches()
            if w_in > MAX_FIGURE_WIDTH + 1e-6:
                raise RuntimeError(f"{fname} ({cur_lang}) width {w_in:.2f} in exceeds {MAX_FIGURE_WIDTH} in")

            key = f"{cur_lang}/{fname}"
            if check_collisions:
                issues = check_figure_text_collisions(fig, strict_gates=True)
                if issues:
                    summary["collision_issues"][key] = issues

            if cur_lang == "en":
                cjk_hits = _check_english_cjk(fig)
                if cjk_hits:
                    summary["cjk_issues"][key] = cjk_hits

            meta = build_figure_metadata(
                SOURCE_SCRIPT_REL,
                fname,
                source_script_path=SOURCE_SCRIPT_PATH,
                extra={"Language": cur_lang},
            )
            dest = out_dir / fname
            save_book_figure(
                fig,
                dest,
                dpi=DEFAULT_DPI,
                quantize=True,
                metadata=meta,
                close=True,
            )
            size_b = dest.stat().st_size
            summary["total_bytes"] += size_b
            summary["generated"].append(
                {
                    "lang": cur_lang,
                    "filename": fname,
                    "path": str(dest),
                    "bytes": size_b,
                    "width_in": round(float(w_in), 2),
                    "height_in": round(float(h_in), 2),
                }
            )

    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Part 3 bilingual pedagogical figures (fig155-fig168).")
    parser.add_argument("--lang", choices=["zh", "en", "both"], default="both", help="Target language(s).")
    parser.add_argument("--only", nargs="*", default=None, help="Optional filename substrings to build.")
    parser.add_argument("--no-check", action="store_true", help="Skip collision self-check.")
    args = parser.parse_args(argv)

    report = build_all(lang=args.lang, only=args.only, check_collisions=not args.no_check)
    print(f"Generated {len(report['generated'])} PNG(s), total {report['total_bytes'] / 1024.0:.1f} KiB.")
    for item in report["generated"]:
        print(f"  [{item['lang']}] {item['filename']}  ({item['bytes'] / 1024.0:5.1f} KiB, {item['width_in']}x{item['height_in']} in)")

    has_err = False
    if report["collision_issues"]:
        has_err = True
        print("\n[FAIL] Text collision / Gate A-E issues:")
        for key, issues in report["collision_issues"].items():
            print(f"  {key}: {len(issues)} issue(s)")
            for iss in issues:
                print(f"    - {iss['detail']}")

    if report["cjk_issues"]:
        has_err = True
        print("\n[FAIL] CJK / full-width residual in English figures:")
        for key, hits in report["cjk_issues"].items():
            print(f"  {key}: {hits}")

    if not has_err:
        print("\n[PASS] 0 strict Gate A-E issues, 0 English CJK/full-width residuals.")
    return 1 if has_err else 0


if __name__ == "__main__":
    raise SystemExit(main())
