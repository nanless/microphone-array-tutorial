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
    Arc,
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
    fontsize: float = 9.0,
    fontweight: str = "medium",
    rounding: float = 0.08,
    zorder: int = 3,
) -> FancyBboxPatch:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.015,rounding_size={rounding}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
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

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.45))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.14, top=0.82, wspace=0.28)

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
        label=_t(lang, r"先验预测 ($\sigma=6.0^\circ$)", r"Prior prediction ($\sigma=6.0^\circ$)"),
    )
    ax0.plot(
        theta, p_meas, color=AMBER, ls="-.", lw=2.0,
        label=_t(lang, r"当前观测 ($\sigma=3.0^\circ$)", r"Measurement ($\sigma=3.0^\circ$)"),
    )
    ax0.plot(
        theta, p_post, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, r"融合后验 ($\sigma=2.68^\circ$)", r"Fused posterior ($\sigma=2.68^\circ$)"),
    )
    ax0.fill_between(theta, 0.0, p_post, color=GREEN, alpha=0.16)

    for m_val, peak_val, col in (
        (mu_pred, float(gauss(mu_pred, mu_pred, sig_pred)), BLUE),
        (mu_meas, float(gauss(mu_meas, mu_meas, sig_meas)), AMBER),
        (mu_post, float(gauss(mu_post, mu_post, sig_post)), GREEN),
    ):
        ax0.vlines(m_val, 0.0, peak_val, color=col, ls=":", lw=1.15, alpha=0.85)

    ax0.text(
        1.2, 0.212,
        _t(
            lang,
            r"$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}$"
            + "\n"
            + "精度相加：0.028 + 0.111 = 0.139\n"
            + r"卡尔曼增益 $K=0.80$（偏向高精观测）",
            r"$\frac{1}{\sigma_{\mathrm{post}}^2}=\frac{1}{\sigma_{\mathrm{pred}}^2}+\frac{1}{\sigma_{\mathrm{meas}}^2}$"
            + "\n"
            + "Precision: 0.028 + 0.111 = 0.139\n"
            + r"Gain $K=0.80$ (leans to sharper obs.)",
        ),
        fontsize=8.0,
        color=INK,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.32", fc=TINT_GREEN, ec=GREEN, lw=1.0),
    )

    ax0.set_xlim(0.0, 44.0)
    ax0.set_ylim(0.0, 0.228)
    ax0.set_xlabel(_t(lang, "方位角 (°)", "Azimuth angle (deg)"))
    ax0.set_ylabel(_t(lang, "概率密度", "Probability density"))
    ax0.set_title(_t(lang, "(a) 一维高斯乘积与精度相加", "(a) 1D Gaussian Product & Precision Addition"), fontsize=FS_TITLE)
    ax0.legend(loc="upper right", fontsize=8.0, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) 2D Innovation ellipse & chi-square Mahalanobis gate ---
    S = np.array([[9.0, 2.4], [2.4, 2.5]], dtype=float)
    eigvals, eigvecs = np.linalg.eigh(S)
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    angle_deg = math.degrees(math.atan2(eigvecs[1, 0], eigvecs[0, 0]))
    S_inv = np.linalg.inv(S)

    for chi2_val, col, ls, fill_alpha, lbl in (
        (9.21, RED, "--", 0.0, _t(lang, r"99% 门限 ($\chi^2_{2}=9.21$)", r"99% gate ($\chi^2_2=9.21$)")),
        (5.99, GREEN, "-", 0.14, _t(lang, r"95% 椭圆 ($\chi^2_{2}=5.99$)", r"95% ellipse ($\chi^2_2=5.99$)")),
    ):
        w_e = 2.0 * math.sqrt(chi2_val * eigvals[0])
        h_e = 2.0 * math.sqrt(chi2_val * eigvals[1])
        ell = Ellipse(
            (0.0, 0.0), w_e, h_e, angle=angle_deg,
            facecolor=GREEN if fill_alpha > 0 else "none",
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
            ell.set_facecolor("none")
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
        lw=0.6, zorder=5, label=_t(lang, "正常量测（接收）", "Valid obs. (accepted)"),
    )
    ax1.scatter(
        outliers[:, 0], outliers[:, 1], s=58, marker="X", color=RED,
        edgecolor="#FFFFFF", lw=0.5, zorder=6, label=_t(lang, "反射野点（拒识）", "Outlier (rejected)"),
    )
    ax1.axhline(0.0, color=MUTED, lw=0.7, ls=":")
    ax1.axvline(0.0, color=MUTED, lw=0.7, ls=":")

    add_callout_box(
        ax1,
        _t(
            lang,
            f"反射野点拒识\n$d_M^2 = {d2_out0:.1f} > 9.21$",
            f"Outlier rejected\n$d_M^2 = {d2_out0:.1f} > 9.21$",
        ),
        xy=(float(outliers[0, 0]), float(outliers[0, 1])),
        xytext=(3.2, -5.6),
        color=RED,
        fontsize=8.3,
        rad=-0.16,
        ha="left",
    )

    ax1.set_xlim(-12.2, 12.2)
    ax1.set_ylim(-7.8, 8.6)
    ax1.set_xlabel(_t(lang, r"方位新息 $\nu_\theta$ (°)", r"Azimuth innovation $\nu_\theta$ (deg)"))
    ax1.set_ylabel(_t(lang, r"角速度新息 $\nu_{\dot{\theta}}$ (°/s)", r"Rate innovation $\nu_{\dot{\theta}}$ (deg/s)"))
    ax1.set_title(_t(lang, r"(b) 二维新息椭圆与 $\chi^2$ 门控", r"(b) 2D Innovation Ellipse & $\chi^2$ Gate"), fontsize=FS_TITLE)
    ax1.legend(loc="upper left", fontsize=7.9, ncol=1, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "卡尔曼滤波“精度相加”更新直觉与二维马氏距离门控",
            "Kalman Filter Precision Addition and 2D Mahalanobis Gating",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig156: GM-PHD intensity evolution & OSPA / GOSPA decomposition
# ===========================================================================
def fig156_gmphd_intensity_ospa_gospa(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.55))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.28)

    # --- (a) GM-PHD intensity evolution ---
    theta = np.linspace(-60.0, 60.0, 600)
    g = lambda x, m, s: np.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2.0 * math.pi))

    # Prior surviving peak (integral ~ 0.95)
    d_pred = 0.95 * g(theta, -16.0, 11.0)
    # Birth intensity around right sector (integral ~ 0.30)
    d_birth = 0.30 * g(theta, 24.0, 12.0)
    # Posterior after 2 detections near -20 deg and +26 deg (integral = 2.00)
    d_post = 1.00 * g(theta, -20.0, 4.2) + 1.00 * g(theta, 26.0, 4.8)

    n_pred = float(np.trapezoid(d_pred, theta))
    n_post = float(np.trapezoid(d_post, theta))

    ax0.plot(
        theta, d_pred, color=BLUE, ls="--", lw=1.9,
        label=_t(lang, f"预测强度（积分≈{n_pred:.2f}）", f"Predicted (area≈{n_pred:.2f})"),
    )
    ax0.plot(
        theta, d_birth, color=AMBER, ls=":", lw=2.0,
        label=_t(lang, "新生强度（积分≈0.30）", "Birth intensity (area≈0.30)"),
    )
    ax0.plot(
        theta, d_post, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, f"更新后强度（积分={n_post:.2f}）", f"Updated PHD (area={n_post:.2f})"),
    )
    ax0.fill_between(theta, 0.0, d_post, color=GREEN, alpha=0.16)

    # Mark two detections
    ax0.scatter([-20.0, 26.0], [0.002, 0.002], marker="^", s=65, color=RED, zorder=6)
    ax0.text(
        -20.0, 0.098,
        _t(lang, "目标 1\n$-20^\\circ$", "Target 1\n$-20^\\circ$"),
        ha="center", va="bottom", fontsize=8.4, color=GREEN, fontweight="semibold",
    )
    ax0.text(
        26.0, 0.086,
        _t(lang, "新生目标 2\n$+26^\\circ$", "New target 2\n$+26^\\circ$"),
        ha="center", va="bottom", fontsize=8.4, color=GREEN, fontweight="semibold",
    )

    ax0.text(
        -57.0, 0.156,
        _t(
            lang,
            r"$\int D(\theta)\,\mathrm{d}\theta = \mathbb{E}[|X|]$"
            + "\n积分即期望目标数\n（并非归一化为 1）",
            r"$\int D(\theta)\,\mathrm{d}\theta = \mathbb{E}[|X|]$"
            + "\nArea = expected count\n(not normalized to 1)",
        ),
        fontsize=7.8,
        va="top",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.28", fc=TINT_BLUE, ec=BLUE, lw=0.95),
    )

    ax0.set_xlim(-60.0, 60.0)
    ax0.set_ylim(0.0, 0.164)
    ax0.set_xlabel(_t(lang, "方位角 (°)", "Azimuth angle (deg)"))
    ax0.set_ylabel(_t(lang, r"强度密度 $D(\theta)$（人/度）", r"Intensity $D(\theta)$ (targets/deg)"))
    ax0.set_title(_t(lang, "(a) GM-PHD 多目标强度函数演化", "(a) GM-PHD Intensity Function Evolution"), fontsize=FS_TITLE)
    ax0.legend(loc="upper right", fontsize=7.9, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) OSPA vs GOSPA three-term decomposition ---
    # 2 true targets, cutoff c = 10 deg, p = 1, alpha = 2 (standard GOSPA: penalty c/2 = 5 per miss/FA)
    # 4 scenarios:
    # S1: 2 matched, loc err = 2 + 2 = 4 deg -> GOSPA = 4, OSPA = 4/2 = 2
    # S2: 1 matched (err 2), 1 missed -> GOSPA = 2 + 5(miss) = 7, OSPA = (2+10)/2 = 6
    # S3: 2 matched (err 2+2), 1 false alarm -> GOSPA = 4 + 5(FA) = 9, OSPA = (4+10)/3 = 4.67
    # S4: 1 matched (err 2), 1 missed, 1 false alarm -> GOSPA = 2 + 5(miss) + 5(FA) = 12, OSPA = (2+10)/2 = 6
    scenarios = [
        _t(lang, "仅定位偏差\n(2中/0漏/0虚)", "Loc. error only\n(2 hit)"),
        _t(lang, "漏检 1 人\n(1中/1漏/0虚)", "1 Missed\n(1 hit, 1 miss)"),
        _t(lang, "虚警 1 人\n(2中/0漏/1虚)", "1 False alarm\n(2 hit, 1 FA)"),
        _t(lang, "1 漏 + 1 虚\n(人数恰相等)", "1 Miss + 1 FA\n(same count)"),
    ]
    loc_err = np.array([4.0, 2.0, 4.0, 2.0])
    miss_pen = np.array([0.0, 5.0, 0.0, 5.0])
    fa_pen = np.array([0.0, 0.0, 5.0, 5.0])
    gospa_tot = loc_err + miss_pen + fa_pen
    ospa_vals = np.array([2.0, 6.0, 14.0 / 3.0, 6.0])

    x = np.arange(len(scenarios))
    w = 0.44
    ax1.bar(x - 0.14, loc_err, width=w, color=BLUE, edgecolor=INK, lw=0.6,
            label=_t(lang, "GOSPA 定位误差", "GOSPA localization"))
    ax1.bar(x - 0.14, miss_pen, width=w, bottom=loc_err, color=AMBER, edgecolor=INK, lw=0.6,
            hatch="//", label=_t(lang, "GOSPA 漏检罚项 (c/2)", "GOSPA missed (c/2)"))
    ax1.bar(x - 0.14, fa_pen, width=w, bottom=loc_err + miss_pen, color=RED, edgecolor=INK, lw=0.6,
            hatch="..", label=_t(lang, "GOSPA 虚警罚项 (c/2)", "GOSPA false alarm (c/2)"))

    ax1.plot(
        x + 0.22, ospa_vals, color=PURPLE, marker="D", ms=7.0, ls="none",
        markeredgecolor="#FFFFFF", markeredgewidth=0.9, zorder=6,
        label=_t(lang, "OSPA 归一化均值", "OSPA normalized avg."),
    )
    for idx in range(len(x)):
        ax1.text(x[idx] - 0.14, gospa_tot[idx] + 0.35, f"{gospa_tot[idx]:.0f}",
                 ha="center", va="bottom", fontsize=8.4, fontweight="semibold", color=INK)
        ax1.text(x[idx] + 0.22, ospa_vals[idx] + 0.45, f"{ospa_vals[idx]:.1f}",
                 ha="center", va="bottom", fontsize=8.1, fontweight="semibold", color=PURPLE)

    add_callout_box(
        ax1,
        _t(lang, "GOSPA 清晰拆出\n漏检 + 虚警双罚", "GOSPA separates\nmiss + FA penalties"),
        xy=(3 - 0.14, 13.7),
        xytext=(2.35, 18.4),
        color=RED,
        fontsize=7.9,
        rad=-0.12,
        ha="center",
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(scenarios, fontsize=8.2)
    ax1.set_xlim(-0.55, 3.65)
    ax1.set_ylim(0.0, 21.2)
    ax1.set_ylabel(_t(lang, "误差度量（截断 c=10°, p=1）", "Error metric (cutoff c=10 deg, p=1)"))
    ax1.set_title(_t(lang, "(b) OSPA 与 GOSPA 三项直观分解", "(b) OSPA vs. GOSPA Three-Term Breakdown"), fontsize=FS_TITLE)
    ax1.legend(loc="upper left", fontsize=7.6, ncol=1, framealpha=0.95)
    ax1.grid(axis="y", ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多目标 GM-PHD 强度函数演化与 OSPA/GOSPA 误差分解",
            "Multi-Target GM-PHD Intensity Evolution and OSPA/GOSPA Breakdown",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig157: DOA-track-beam dual-clock loop & track state machine / slew limit
# ===========================================================================
def fig157_doa_track_beam_dual_clock(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.4, 4.7))
    gs = fig.add_gridspec(
        2, 2, width_ratios=[1.08, 1.0], height_ratios=[0.36, 0.64],
        left=0.04, right=0.975, bottom=0.12, top=0.84, wspace=0.20, hspace=0.22,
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
        fontsize=FS_TITLE, pad=6,
    )

    # Fast clock lane background
    ax_arch.add_patch(
        FancyBboxPatch(
            (0.2, 5.7), 9.6, 3.6, boxstyle="round,pad=0.05,rounding_size=0.25",
            fc=TINT_BLUE, ec=BLUE, lw=1.0, ls="--", zorder=1,
        )
    )
    add_step_badge(
        ax_arch, 0.45, 8.85, "100 Hz", BLUE,
        label=_t(lang, "快时钟音频帧 (10 ms)", "Fast audio frame (10 ms)"),
        fontsize=8.0, ha="left",
    )

    # Slow clock lane background
    ax_arch.add_patch(
        FancyBboxPatch(
            (0.2, 0.5), 9.6, 4.4, boxstyle="round,pad=0.05,rounding_size=0.25",
            fc=TINT_AMBER, ec=AMBER, lw=1.0, ls="--", zorder=1,
        )
    )
    add_step_badge(
        ax_arch, 0.45, 4.42, "10 Hz", AMBER,
        label=_t(lang, "慢时钟定位块 (100 ms)", "Slow DOA block (100 ms)"),
        fontsize=8.0, ha="left",
    )

    # Fast lane blocks
    _draw_box(
        ax_arch, 0.5, 6.25, 2.35, 1.85,
        _t(lang, "多麦音频帧\nSTFT 快拍", "Multi-mic\nSTFT frame"),
        fc="#FFFFFF", ec=BLUE, fontsize=8.4,
    )
    _draw_box(
        ax_arch, 3.85, 6.25, 2.75, 1.85,
        _t(lang, "波束形成器\n权重平滑切换", "Beamformer\nSmooth weights"),
        fc="#FFFFFF", ec=BLUE, fontsize=8.4, fontweight="semibold",
    )
    _draw_box(
        ax_arch, 7.5, 6.25, 2.0, 1.85,
        _t(lang, "增强语音\n输出流", "Enhanced\nspeech out"),
        fc=TINT_GREEN, ec=GREEN, fontsize=8.4, fontweight="semibold",
    )
    _draw_arrow(ax_arch, (2.88, 7.18), (3.82, 7.18), color=BLUE, lw=1.6)
    _draw_arrow(ax_arch, (6.63, 7.18), (7.47, 7.18), color=GREEN, lw=1.6)

    # Slow lane blocks
    _draw_box(
        ax_arch, 0.5, 1.05, 2.35, 2.15,
        _t(lang, "DOA 粗定位\nGCC/SRP-PHAT", "DOA estimator\nGCC/SRP-PHAT"),
        fc="#FFFFFF", ec=AMBER, fontsize=8.2,
    )
    _draw_box(
        ax_arch, 3.7, 1.05, 2.8, 2.15,
        _t(lang, "门控与追踪器\nKF / 状态机", "Gate & tracker\nKF / lifecycle"),
        fc="#FFFFFF", ec=AMBER, fontsize=8.2, fontweight="semibold",
    )
    _draw_box(
        ax_arch, 7.25, 1.05, 2.25, 2.15,
        _t(lang, "角速度限幅\n快帧插值器", "Slew limiter &\ninterpolator"),
        fc=TINT_PURPLE, ec=PURPLE, fontsize=8.2, fontweight="semibold",
    )
    _draw_arrow(ax_arch, (2.88, 2.12), (3.67, 2.12), color=AMBER, lw=1.5)
    _draw_arrow(ax_arch, (6.53, 2.12), (7.22, 2.12), color=PURPLE, lw=1.5)

    # Cross-clock connectors
    _draw_arrow(ax_arch, (1.65, 6.22), (1.65, 3.24), color=CHARCOAL, lw=1.35)
    ax_arch.text(
        1.82, 5.22,
        _t(lang, "分块累积", "Block buffer"),
        fontsize=7.8, color=MUTED, va="center", ha="left",
    )
    _draw_arrow(ax_arch, (8.35, 3.24), (5.55, 6.22), color=PURPLE, lw=1.65, rad=0.18)
    ax_arch.text(
        7.55, 5.28,
        _t(lang, r"平滑指向 $\hat{\theta}(t)$", r"Smooth $\hat{\theta}(t)$"),
        fontsize=8.2, color=PURPLE, fontweight="semibold", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none"),
    )

    # --- (b) Top: Track lifecycle state machine ---
    ax_fsm.set_xlim(0.0, 10.0)
    ax_fsm.set_ylim(0.0, 3.4)
    ax_fsm.axis("off")
    ax_fsm.set_title(
        _t(lang, "(b) 轨迹状态机与角速度限速防跳变", "(b) Track Lifecycle & Slew-Rate Protection"),
        fontsize=FS_TITLE, pad=6,
    )

    states = [
        (0.15, 0.95, 1.95, 1.65, _t(lang, "候选\nTentative", "Tentative"), TINT_NEUTRAL, CHARCOAL),
        (2.75, 0.95, 2.15, 1.65, _t(lang, "确认锁定\nConfirmed", "Confirmed"), TINT_GREEN, GREEN),
        (5.55, 0.95, 2.0, 1.65, _t(lang, "滑行保持\nCoasting", "Coasting"), TINT_AMBER, AMBER),
        (8.15, 0.95, 1.75, 1.65, _t(lang, "终止\nDeleted", "Deleted"), TINT_RED, RED),
    ]
    for sx, sy, sw, sh, stxt, sfc, sec in states:
        _draw_box(ax_fsm, sx, sy, sw, sh, stxt, fc=sfc, ec=sec, fontsize=8.0, fontweight="semibold", rounding=0.14)

    _draw_arrow(ax_fsm, (2.13, 1.78), (2.72, 1.78), color=GREEN, lw=1.35)
    _draw_arrow(ax_fsm, (4.93, 2.02), (5.52, 2.02), color=AMBER, lw=1.35)
    _draw_arrow(ax_fsm, (5.52, 1.48), (4.93, 1.48), color=GREEN, lw=1.25, ls="--")
    _draw_arrow(ax_fsm, (7.58, 1.78), (8.12, 1.78), color=RED, lw=1.35)

    ax_fsm.text(2.42, 2.90, _t(lang, "连续命中", "M/N hits"), ha="center", va="center", fontsize=7.5, color=GREEN)
    ax_fsm.text(5.22, 2.90, _t(lang, "短暂缺测", "Short miss"), ha="center", va="center", fontsize=7.5, color=AMBER)
    ax_fsm.text(5.22, 0.35, _t(lang, "重获观测", "Re-acquired"), ha="center", va="center", fontsize=7.5, color=GREEN)
    ax_fsm.text(7.85, 2.90, _t(lang, "超时", "Timeout"), ha="center", va="center", fontsize=7.5, color=RED)

    # --- (b) Bottom: Slew-rate limited steering curve ---
    t = np.linspace(0.0, 6.0, 181)
    dt = t[1] - t[0]
    true_az = -15.0 + 5.0 * t
    raw_doa = true_az.copy()
    # Transient interferer spike at t in [2.2, 3.0] s
    spike_mask = (t >= 2.2) & (t <= 3.0)
    raw_doa[spike_mask] = 48.0

    # Slew-limited tracker with coasting + omega_max = 12 deg/s
    omega_max = 12.0  # deg/s
    tracked = np.zeros_like(t)
    tracked[0] = true_az[0]
    for i in range(1, len(t)):
        # Gate rejects > 20 deg sudden jump and coasts with velocity estimate
        if abs(raw_doa[i] - tracked[i - 1]) > 20.0:
            target = tracked[i - 1] + 4.8 * dt
        else:
            target = raw_doa[i]
        step = np.clip(target - tracked[i - 1], -omega_max * dt, omega_max * dt)
        tracked[i] = tracked[i - 1] + step

    ax_curv.axvspan(2.2, 3.0, color=RED, alpha=0.11)
    ax_curv.plot(t, true_az, color=CHARCOAL, ls=":", lw=1.6, label=_t(lang, "真实声源", "True source"))
    ax_curv.plot(t, raw_doa, color=RED, ls="--", lw=1.5, label=_t(lang, "无限速跳变", "Unclamped jump"))
    ax_curv.plot(t, tracked, color=GREEN, ls="-", lw=2.2, label=_t(lang, r"限速+滑行 ($\omega_{\max}$)", r"Slew-limited ($\omega_{\max}$)"))

    ax_curv.text(
        2.6, 51.5,
        _t(lang, "瞬态干扰脉冲", "Interferer burst"),
        ha="center", va="bottom", fontsize=7.9, color=RED, fontweight="semibold",
    )
    ax_curv.set_xlim(0.0, 6.0)
    ax_curv.set_ylim(-22.0, 62.0)
    ax_curv.set_xlabel(_t(lang, "时间 (s)", "Time (s)"))
    ax_curv.set_ylabel(_t(lang, "波束指向 (°)", "Beam steer (deg)"))
    ax_curv.legend(loc="lower right", fontsize=7.6, framealpha=0.95)
    ax_curv.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "双时钟定位—追踪—波束闭环与轨迹限速保护",
            "Dual-Clock DOA–Tracking–Beamforming Loop and Slew-Rate Protection",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig158: ASRC ring buffer PI control & 4-point Farrow fractional delay
# ===========================================================================
def fig158_asrc_ring_buffer_farrow(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.45))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.28)

    # --- (a) Ring buffer water level with PI rate control ---
    t_min = np.linspace(0.0, 12.0, 360)  # minutes
    # 100 ppm drift at 16 kHz = 1.6 samples/s = 96 samples/min
    # Buffer capacity = 1024 samples, target = 512 samples
    drift_open = 512.0 + 96.0 * t_min
    drift_open_clipped = np.minimum(drift_open, 1024.0)

    # Discrete PI simulation for closed-loop water level
    dt_s = (t_min[1] - t_min[0]) * 60.0
    level = np.zeros_like(t_min)
    level[0] = 512.0
    integ = 0.0
    kp, ki = 0.035, 0.0045
    rate_in = 16001.6  # +100 ppm
    rate_out_nom = 16000.0
    for i in range(1, len(t_min)):
        err = level[i - 1] - 512.0
        integ += err * dt_s
        ratio_corr = kp * err + ki * integ
        # Add small realistic jitter perturbation
        jitter = 4.0 * math.sin(0.9 * t_min[i])
        level[i] = level[i - 1] + (rate_in - rate_out_nom - ratio_corr) * dt_s + 0.06 * jitter

    ax0.axhspan(920.0, 1060.0, color=RED, alpha=0.14)
    ax0.axhspan(-40.0, 104.0, color=RED, alpha=0.14)
    ax0.axhline(1024.0, color=RED, ls=":", lw=1.2)
    ax0.axhline(0.0, color=RED, ls=":", lw=1.2)
    ax0.axhline(512.0, color=MUTED, ls="--", lw=1.1, label=_t(lang, "目标水线 (50%)", "Target level (50%)"))

    ax0.plot(
        t_min, drift_open_clipped, color=RED, ls="--", lw=2.0,
        label=_t(lang, "无 ASRC（+100 ppm 上溢）", "No ASRC (+100 ppm overflow)"),
    )
    ax0.plot(
        t_min, level, color=GREEN, ls="-", lw=2.3,
        label=_t(lang, "PI 闭环 ASRC 稳态控制", "PI closed-loop ASRC"),
    )

    ax0.text(
        11.7, 985.0,
        _t(lang, "上溢爆音区", "Overflow glitch zone"),
        ha="right", va="center", fontsize=8.1, color=RED, fontweight="semibold",
    )
    ax0.text(
        11.7, 45.0,
        _t(lang, "下溢断流区", "Underflow dropout zone"),
        ha="right", va="center", fontsize=8.1, color=RED, fontweight="semibold",
    )

    ax0.text(
        0.35, 255.0,
        _t(
            lang,
            "PI 速率闭环：\n水位偏高 → 调快步进 Δ\n水位偏低 → 调慢步进 Δ",
            "PI rate loop:\nHigh fill $\\to$ faster step $\\Delta$\nLow fill $\\to$ slower step $\\Delta$",
        ),
        fontsize=8.0,
        va="center",
        ha="left",
        bbox=dict(boxstyle="round,pad=0.30", fc=TINT_GREEN, ec=GREEN, lw=0.95),
    )

    ax0.set_xlim(0.0, 12.0)
    ax0.set_ylim(-40.0, 1080.0)
    ax0.set_xlabel(_t(lang, "运行时间 (min)", "Elapsed time (min)"))
    ax0.set_ylabel(_t(lang, "环形缓冲水位（样本数）", "Ring buffer fill (samples)"))
    ax0.set_title(_t(lang, "(a) 环形缓冲区水位 PI 闭环控制", "(a) Ring Buffer Fill PI Control"), fontsize=FS_TITLE)
    ax0.legend(loc="center right", bbox_to_anchor=(0.99, 0.34), fontsize=7.8, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) 4-point Farrow cubic Lagrange polynomial interpolation ---
    n_idx = np.array([-1.0, 0.0, 1.0, 2.0])
    # Smooth bandlimited waveform sampled at integer grid
    sig_fn = lambda u: 0.72 * np.sin(0.95 * u + 0.35) + 0.25 * np.cos(1.85 * u - 0.4)
    y_nodes = sig_fn(n_idx)

    u_dense = np.linspace(-1.15, 2.15, 300)
    y_true = sig_fn(u_dense)

    # Cubic Lagrange (4-point Farrow polynomial) evaluated on u_dense
    def lagrange4(u_val: np.ndarray, ys: np.ndarray) -> np.ndarray:
        c0 = ys[1]
        c1 = (-ys[0] / 3.0) - 0.5 * ys[1] + ys[2] - ys[3] / 6.0
        c2 = 0.5 * ys[0] - ys[1] + 0.5 * ys[2]
        c3 = (-ys[0] / 6.0) + 0.5 * ys[1] - 0.5 * ys[2] + ys[3] / 6.0
        return ((c3 * u_val + c2) * u_val + c1) * u_val + c0

    y_farrow = lagrange4(u_dense, y_nodes)

    ax1.plot(u_dense, y_true, color=MUTED, ls=":", lw=1.4, label=_t(lang, "连续底层波形", "Underlying continuous wave"))
    ax1.plot(u_dense, y_farrow, color=BLUE, ls="-", lw=2.1, label=_t(lang, "4 点 Farrow 三次多项式", "4-pt Farrow cubic curve"))
    ax1.scatter(n_idx, y_nodes, s=55, color=CHARCOAL, zorder=5, label=_t(lang, "输入整数采样点", "Input integer samples"))

    # Show fractional query points drifting smoothly across [0, 1)
    mus = np.array([0.18, 0.46, 0.74])
    y_q = lagrange4(mus, y_nodes)
    ax1.scatter(mus, y_q, s=64, marker="D", color=AMBER, edgecolor="#FFFFFF", lw=0.7, zorder=6,
                label=_t(lang, r"分数相位重采样点 $\mu_k$", r"Fractional resampled $\mu_k$"))
    for k_i, (mk, yk) in enumerate(zip(mus, y_q)):
        ax1.vlines(mk, -0.82, yk, color=AMBER, ls="--", lw=1.0, alpha=0.8)
    ax1.annotate(
        "", xy=(0.76, -0.82), xytext=(0.16, -0.82),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.5),
    )
    ax1.text(
        0.46, -0.96,
        _t(lang, r"100 ppm 漂移：$\mu$ 逐帧平滑递增", r"100 ppm drift: $\mu$ creeps smoothly"),
        ha="center", va="top", fontsize=8.0, color=AMBER, fontweight="semibold",
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.96),
        zorder=7,
    )

    ax1.text(
        -1.14, 1.48,
        r"$y(n+\mu)=\sum_{p=0}^{3} c_p[n]\,\mu^p$",
        fontsize=8.5, color=BLUE, fontweight="semibold", va="top", ha="left",
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_BLUE, ec=BLUE, lw=0.9),
    )

    ax1.set_xlim(-1.25, 2.25)
    ax1.set_ylim(-1.28, 1.62)
    ax1.set_xticks([-1, 0, 1, 2])
    ax1.set_xticklabels([r"$n-1$", r"$n$", r"$n+1$", r"$n+2$"])
    ax1.set_xlabel(_t(lang, "局部采样时刻（以输入帧格点为单位）", "Local sample index (input clock grid)"))
    ax1.set_ylabel(_t(lang, "归一化幅度", "Normalized amplitude"))
    ax1.set_title(_t(lang, "(b) 4 点 Farrow 分数延迟内插核", "(b) 4-Point Farrow Fractional Interpolator"), fontsize=FS_TITLE)
    ax1.legend(loc="upper right", fontsize=7.2, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "有状态异步重采样（ASRC）：环形缓冲 PI 闭环与 Farrow 分数内插",
            "Stateful ASRC: Ring-Buffer PI Control and 4-Point Farrow Interpolation",
        ),
        y=0.96,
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

    # Smooth speech harmonic spectrum concentrated in 0.3–2.8 kHz
    speech_pow = np.zeros(n_bins)
    for f0, amp, bw in (
        (0.45, 22.0, 0.08),
        (0.90, 32.0, 0.09),
        (1.35, 18.0, 0.10),
        (1.80, 12.0, 0.11),
        (2.25, 6.5, 0.12),
    ):
        speech_pow += amp * np.exp(-0.5 * ((freqs_khz - f0) / bw) ** 2)

    # Stationary background noise mean power (slightly pink)
    noise_mean = 0.85 * (1.0 + 0.35 * np.exp(-freqs_khz / 1.8))
    # Single STFT frame complex Gaussian noise -> Exponential(mean=noise_mean) power fluctuation
    noise_inst = rng.exponential(scale=noise_mean)
    noisy_pow = speech_pow + noise_inst

    eps = 1e-4
    to_db = lambda p: 10.0 * np.log10(np.maximum(p, eps))

    # 1. Classic hard half-wave rectification: max(|Y|^2 - lambda_d, 0)
    hard_sub = np.maximum(noisy_pow - noise_mean, 0.0)
    # 2. Oversubtraction alpha=2.4 + spectral floor beta=0.06
    alpha, beta = 2.4, 0.06
    soft_sub = np.maximum(noisy_pow - alpha * noise_mean, beta * noise_mean)

    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(9.4, 5.2), sharex=True)
    fig.subplots_adjust(left=0.085, right=0.975, bottom=0.11, top=0.84, hspace=0.26)

    # --- (a) Noisy observation vs noise mean & oversubtraction threshold ---
    ax0.plot(freqs_khz, to_db(noisy_pow), color=BLUE, lw=1.55,
             label=_t(lang, r"单帧含噪观测功率谱 $|Y(f)|^2$", r"Single-frame noisy power $|Y(f)|^2$"))
    ax0.plot(freqs_khz, to_db(noise_mean), color=RED, ls="--", lw=1.8,
             label=_t(lang, r"估计噪声均值谱 $\hat{\lambda}_d(f)$", r"Estimated noise mean $\hat{\lambda}_d(f)$"))
    ax0.plot(freqs_khz, to_db(alpha * noise_mean), color=AMBER, ls="-.", lw=1.8,
             label=_t(lang, r"过减门槛 $\alpha\hat{\lambda}_d(f)$ ($\alpha=2.4$)", r"Oversubtraction $\alpha\hat{\lambda}_d(f)$ ($\alpha=2.4$)"))

    ax0.axvspan(0.25, 2.6, color=GREEN, alpha=0.08)
    ax0.text(
        1.42, 17.5,
        _t(lang, "语音谐波区", "Speech harmonics"),
        ha="center", va="top", fontsize=8.4, color=GREEN, fontweight="semibold",
    )
    ax0.text(
        5.55, 16.5,
        _t(lang, "高频纯噪区：瞬时谱随机冲高", "Noise-only band: random spikes exceed mean"),
        ha="center", va="top", fontsize=8.3, color=RED,
        bbox=dict(boxstyle="round,pad=0.25", fc=TINT_RED, ec=RED, lw=0.85),
    )

    ax0.set_ylim(-22.0, 20.0)
    ax0.set_ylabel(_t(lang, "功率谱 (dB)", "Power spectrum (dB)"))
    ax0.set_title(_t(lang, "(a) 单帧含噪功率谱与过减门槛对比", "(a) Noisy Frame Spectrum vs. Subtraction Thresholds"), fontsize=FS_TITLE)
    ax0.legend(loc="lower left", fontsize=8.0, ncol=3, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) Hard rectification musical noise vs alpha+beta suppression ---
    ax1.plot(freqs_khz, to_db(hard_sub), color=RED, lw=1.35, alpha=0.9,
             label=_t(lang, r"传统硬半波整流 $\max(|Y|^2-\hat{\lambda}_d,0)$", r"Hard half-wave $\max(|Y|^2-\hat{\lambda}_d,0)$"))
    ax1.plot(freqs_khz, to_db(soft_sub), color=GREEN, lw=2.0,
             label=_t(lang, r"过减 + 谱下限 ($\alpha=2.4,\ \beta=0.06$)", r"Oversubtraction + floor ($\alpha=2.4,\ \beta=0.06$)"))
    ax1.plot(freqs_khz, to_db(beta * noise_mean), color=MUTED, ls=":", lw=1.3,
             label=_t(lang, r"谱下限 $\beta\hat{\lambda}_d(f)$", r"Spectral floor $\beta\hat{\lambda}_d(f)$"))

    # Locate the tallest isolated noise spike above 3.5 kHz
    hi_mask = freqs_khz >= 3.5
    hi_idx = np.where(hi_mask)[0]
    peak_i = int(hi_idx[np.argmax(hard_sub[hi_idx])])
    peak_f = float(freqs_khz[peak_i])
    peak_y = float(to_db(hard_sub[peak_i]))

    add_callout_box(
        ax1,
        _t(
            lang,
            "孤立随机窄带残峰\n（听感似“水滴状音乐噪声”）",
            "Isolated narrowband spikes\n('musical noise' tonal warble)",
        ),
        xy=(peak_f, peak_y),
        xytext=(max(3.2, peak_f - 1.9), 11.5),
        color=RED,
        fontsize=8.2,
        rad=0.14,
        ha="center",
    )

    ax1.set_xlim(0.0, 8.0)
    ax1.set_ylim(-36.0, 20.0)
    ax1.set_xlabel(_t(lang, "频率 (kHz)", "Frequency (kHz)"))
    ax1.set_ylabel(_t(lang, "输出功率谱 (dB)", "Output power (dB)"))
    ax1.set_title(_t(lang, "(b) 硬半波整流孤立毛刺峰与过减/谱下限协同抑制", "(b) Musical-Noise Spikes vs. Oversubtraction + Spectral Floor"), fontsize=FS_TITLE)
    ax1.legend(loc="lower left", fontsize=8.0, ncol=3, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "功率谱减法的“音乐噪声”成因与过减因子/谱下限协同抑制",
            "Power Spectral Subtraction: Musical Noise Origin and Floor Suppression",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig160: Real-time frame hop RTF trap & preemptive vs non-preemptive Gantt
# ===========================================================================
def fig160_realtime_frame_rtf_gantt(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.55), gridspec_kw={"width_ratios": [0.95, 1.15]})
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.25)

    # --- (a) RTF = T_proc / (H/fs) vs wrong T_proc / (N/fs) (4x underestimation) ---
    # H/fs = 10 ms, N/fs = 40 ms (75% overlap)
    cases = [
        _t(lang, "轻载帧\n($T_{\\mathrm{proc}}=8\\,\\mathrm{ms}$)", "Nominal frame\n($T_{\\mathrm{proc}}=8\\,\\mathrm{ms}$)"),
        _t(lang, "重载帧\n($T_{\\mathrm{proc}}=12\\,\\mathrm{ms}$)", "Heavy frame\n($T_{\\mathrm{proc}}=12\\,\\mathrm{ms}$)"),
    ]
    rtf_true = np.array([0.80, 1.20])
    rtf_wrong = np.array([0.20, 0.30])
    x = np.arange(len(cases))
    w = 0.33

    b1 = ax0.bar(
        x - w / 2, rtf_true, width=w, color=[BLUE, RED], edgecolor=INK, lw=0.7,
        label=_t(lang, r"正确口径 $T_{\mathrm{proc}}/(H/f_s)$", r"Correct $T_{\mathrm{proc}}/(H/f_s)$"),
    )
    b2 = ax0.bar(
        x + w / 2, rtf_wrong, width=w, color=TINT_AMBER, edgecolor=AMBER, lw=1.2, hatch="//",
        label=_t(lang, r"误除以窗长 $T_{\mathrm{proc}}/(N/f_s)$", r"Wrong window $T_{\mathrm{proc}}/(N/f_s)$"),
    )
    ax0.axhline(1.0, color=RED, ls="--", lw=1.6, label=_t(lang, "实时红线 (RTF = 1.0)", "Real-time limit (RTF = 1.0)"))

    for bars, col in ((b1, INK), (b2, AMBER)):
        for bar in bars:
            h_v = bar.get_height()
            ax0.text(
                bar.get_x() + bar.get_width() / 2.0, h_v + 0.035,
                f"{h_v:.2f}", ha="center", va="bottom", fontsize=8.8, fontweight="semibold", color=col,
            )

    ax0.text(
        1.04, 1.88,
        _t(lang, "75% 重叠误除以窗长：\n低估 4 倍掩盖掉帧！", "Dividing by 40 ms win.:\n4x bias hides XRUN!"),
        ha="center", va="center", fontsize=7.5, color=INK,
        bbox=dict(boxstyle="round,pad=0.34,rounding_size=0.16", fc=TINT_RED, ec=RED, lw=1.05),
        zorder=7,
    )
    _draw_arrow(ax0, (1.22, 1.62), (1.17, 0.54), color=RED, lw=1.35, rad=-0.16, zorder=7)

    ax0.set_xticks(x)
    ax0.set_xticklabels(cases, fontsize=8.6)
    ax0.set_xlim(-0.55, 1.65)
    ax0.set_ylim(0.0, 2.38)
    ax0.set_ylabel(_t(lang, "实时因子 RTF（无量纲）", "Real-Time Factor (RTF)"))
    ax0.set_title(_t(lang, "(a) 帧移口径 RTF 与 4 倍低估陷阱", "(a) Hop-Based RTF vs. 4x Window Trap"), fontsize=FS_TITLE)
    ax0.legend(loc="upper left", fontsize=7.0, framealpha=0.95)
    ax0.grid(axis="y", ls="--", alpha=0.45)

    # --- (b) Preemptive vs Non-preemptive Gantt chart ---
    # Task A: audio callback, released at t=0 & t=10 ms, exec=2 ms, deadline=10 ms & 20 ms
    # Task B: background heavy job, starts t=-1 ms, total exec=15 ms
    # Lane y=2.1 (top): Preemptive
    # Lane y=0.6 (bottom): Non-preemptive
    y_pre, y_non = 2.05, 0.55
    bh = 0.62

    # Preemptive lane
    ax1.barh(y_pre, 1.0, left=-1.0, height=bh, color=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.0)
    ax1.barh(y_pre, 2.0, left=0.0, height=bh, color=GREEN, edgecolor=INK, lw=1.0)
    ax1.barh(y_pre, 8.0, left=2.0, height=bh, color=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.0)
    ax1.barh(y_pre, 2.0, left=10.0, height=bh, color=GREEN, edgecolor=INK, lw=1.0)
    ax1.barh(y_pre, 6.0, left=12.0, height=bh, color=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.0)

    ax1.text(1.0, y_pre, "A1", ha="center", va="center", color="#FFFFFF", fontsize=8.2, fontweight="semibold")
    ax1.text(6.0, y_pre, _t(lang, "后台任务 B (分片)", "Task B (preempted)"), ha="center", va="center", color=INK, fontsize=7.8)
    ax1.text(11.0, y_pre, "A2", ha="center", va="center", color="#FFFFFF", fontsize=8.2, fontweight="semibold")
    ax1.text(15.0, y_pre, "B", ha="center", va="center", color=INK, fontsize=8.0)

    # Non-preemptive lane
    ax1.barh(y_non, 15.0, left=-1.0, height=bh, color=TINT_AMBER, edgecolor=AMBER, lw=1.1, hatch="//")
    ax1.barh(y_non, 2.0, left=14.0, height=bh, color=RED, edgecolor=INK, lw=1.0)
    ax1.text(6.5, y_non, _t(lang, "非抢占任务 B 独占 (15 ms)", "Non-preemptive B blocks (15 ms)"),
             ha="center", va="center", color=INK, fontsize=8.0, fontweight="semibold")
    ax1.text(15.0, y_non, "A1", ha="center", va="center", color="#FFFFFF", fontsize=8.2, fontweight="semibold")

    # Release and deadline vertical markers
    for t_mark, lbl_zh, lbl_en, col in (
        (0.0, "释放 t=0", "Release 0", BLUE),
        (10.0, "截止期 10 ms", "Deadline 10 ms", RED),
    ):
        ax1.axvline(t_mark, color=col, ls="--", lw=1.35, zorder=5)
        ax1.text(t_mark + 0.25, 2.86, _t(lang, lbl_zh, lbl_en), color=col, fontsize=7.9, fontweight="semibold", va="top")

    # Mark XRUN miss on bottom lane
    add_callout_box(
        ax1,
        _t(lang, "错过 10 ms 截止期\n发生音频掉帧 (XRUN)", "Missed 10 ms deadline\nAudio dropout (XRUN)"),
        xy=(14.0, y_non + 0.28),
        xytext=(12.2, 1.32),
        color=RED,
        fontsize=7.9,
        rad=-0.12,
        ha="center",
    )

    ax1.set_yticks([y_non, y_pre])
    ax1.set_yticklabels([
        _t(lang, "非抢占\n调度", "Non-\npreemptive"),
        _t(lang, "抢占式\n实时线程", "Preemptive\nRT thread"),
    ], fontsize=8.6)
    ax1.set_xlim(-1.5, 19.5)
    ax1.set_ylim(-0.05, 3.05)
    ax1.set_xlabel(_t(lang, "时间轴 (ms)（帧移 H/fs = 10 ms）", "Timeline (ms) (frame hop H/fs = 10 ms)"))
    ax1.set_title(_t(lang, "(b) 抢占按时交付 vs 阻塞掉帧甘特图", "(b) Preemptive On-Time vs. Blocking XRUN"), fontsize=FS_TITLE)
    ax1.grid(axis="x", ls=":", alpha=0.5)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "实时音频帧移截止期、RTF 误算陷阱与线程调度甘特图",
            "Real-Time Hop Deadlines, RTF Pitfall, and Thread-Scheduling Gantt",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig161: 10-word 2-speaker ledger comparing ORC-WER, cpWER, and sa-WER
# ===========================================================================
def fig161_multitalker_wer_metrics(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    # Exact 10-word two-speaker ledger (all 10 words recognized 100% accurately):
    # Ref Spk A (5 words): U1 [A1, A2, A3] + U3 [A4, A5]
    # Ref Spk B (5 words): U2 [B1, B2]     + U4 [B3, B4, B5]
    # System output slots (swapped after midpoint):
    # Slot 1: U1 [A1, A2, A3] + U4 [B3, B4, B5] (6 words)
    # Slot 2: U2 [B1, B2]     + U3 [A4, A5]     (4 words)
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
    # If named profiles are also swapped / time-misaligned on remaining words, sa-WER reaches up to 100%
    sa_wer_worst = 100.0

    fig = plt.figure(figsize=(9.4, 4.85))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.35, 0.92],
        left=0.055, right=0.975, bottom=0.14, top=0.83, wspace=0.22,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) 10-word color-block ledger ---
    ax0.set_xlim(-0.2, 10.4)
    ax0.set_ylim(-0.35, 5.25)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 同一 10 词双人账本（字全对，后半段错槽）", "(a) Same 10-Word Ledger (100% Words Right, Swapped Late)"),
        fontsize=FS_TITLE, pad=6,
    )

    def draw_row(y_row: float, row_label: str, tokens: list[tuple[str, str, str, bool]], label_col: str) -> None:
        ax0.text(-0.1, y_row + 0.34, row_label, ha="left", va="center", fontsize=8.4, fontweight="semibold", color=label_col)
        x_cur = 2.05
        for tok, fc, ec, is_err in tokens:
            bw = 1.16
            patch = FancyBboxPatch(
                (x_cur, y_row + 0.04), bw, 0.62,
                boxstyle="round,pad=0.02,rounding_size=0.08",
                fc=fc, ec=ec, lw=1.6 if is_err else 1.0, ls="--" if is_err else "-",
            )
            ax0.add_patch(patch)
            ax0.text(
                x_cur + bw / 2.0, y_row + 0.35, tok,
                ha="center", va="center", fontsize=8.2, fontweight="semibold",
                color=RED if is_err else INK,
            )
            x_cur += bw + 0.14

    # Reference rows
    ax0.text(2.05, 4.86, _t(lang, "真实参考轨（10 词）", "Ground-Truth Reference (10 words)"),
             ha="left", va="center", fontsize=8.4, fontweight="semibold", color=CHARCOAL)
    draw_row(
        3.82, _t(lang, "参考 甲 (5词)", "Ref Spk A (5)"),
        [(w, TINT_BLUE, BLUE, False) for w in ref_a], BLUE,
    )
    draw_row(
        2.92, _t(lang, "参考 乙 (5词)", "Ref Spk B (5)"),
        [(w, TINT_GREEN, GREEN, False) for w in ref_b], GREEN,
    )

    # Divider
    ax0.plot([0.0, 10.1], [2.56, 2.56], color=BORDER, ls="--", lw=1.0)
    ax0.text(2.05, 2.26, _t(lang, "系统输出轨（后两段跨槽贴错标签）", "System Output (Late Segments Swapped Across Slots)"),
             ha="left", va="center", fontsize=8.4, fontweight="semibold", color=RED)

    draw_row(
        1.22, _t(lang, "输出槽 1 (6词)", "Hyp Slot 1 (6)"),
        [(w, TINT_BLUE, BLUE, False) for w in ["A1", "A2", "A3"]]
        + [(w, TINT_RED, RED, True) for w in ["B3", "B4", "B5"]],
        CHARCOAL,
    )
    draw_row(
        0.32, _t(lang, "输出槽 2 (4词)", "Hyp Slot 2 (4)"),
        [(w, TINT_GREEN, GREEN, False) for w in ["B1", "B2"]]
        + [(w, TINT_RED, RED, True) for w in ["A4", "A5"]],
        CHARCOAL,
    )

    # Bracket note on mismatch
    ax0.text(
        6.0, -0.22,
        _t(
            lang,
            "虚线红框：识别字完全正确，但错贴入对方槽位 → 每次错贴产生“原轨漏删 + 错轨多插”双倍惩罚",
            r"Dashed red: words recognized cleanly, but wrong speaker slot $\to$ deletion + insertion penalty",
        ),
        ha="center", va="center", fontsize=7.8, color=RED, fontweight="medium",
    )

    # --- (b) Metric bar comparison ---
    names = [
        _t(lang, "ORC-WER\n(允许跨槽重排)", "ORC-WER\n(free slot assign)"),
        _t(lang, "cpWER\n(全局最优排列)", "cpWER\n(global perm.)"),
        _t(lang, "sa-WER\n(固定实名档案\n无时间容差)", "sa-WER\n(fixed named ID,\nno time collar)"),
    ]
    vals = [orc_wer, cp_wer, sa_wer_base]
    cols = [GREEN, AMBER, RED]
    xs = np.arange(3)

    bars = ax1.bar(xs, vals, width=0.52, color=cols, edgecolor=INK, lw=0.8)
    # Dashed extension cap on sa-WER showing extra penalty if named speaker profiles are also swapped
    ax1.bar(
        [2], [sa_wer_worst - sa_wer_base], bottom=[sa_wer_base], width=0.52,
        color=TINT_RED, edgecolor=RED, lw=1.2, ls="--", hatch="///",
        label=_t(lang, r"叠加实名反绑（如甲$\leftrightarrow$乙）", r"Extra named-ID swap (A$\leftrightarrow$B)"),
    )

    ax1.text(0, 3.0, "0%\n(0/10)", ha="center", va="bottom", fontsize=8.8, fontweight="semibold", color=GREEN)
    ax1.text(1, 63.0, "60%\n(6/10)", ha="center", va="bottom", fontsize=8.8, fontweight="semibold", color=AMBER)
    ax1.text(2, 54.0, "60%", ha="center", va="top", fontsize=8.6, fontweight="semibold", color="#FFFFFF")
    ax1.text(2, 102.5, _t(lang, "最高 100%", "up to 100%"), ha="center", va="bottom", fontsize=8.2, fontweight="semibold", color=RED)

    ax1.text(
        -0.36, 84.5,
        _t(
            lang,
            "口径区分：\nsa-WER 仅核实名归属\n时间容差错配归 tcpWER",
            "Metric boundary:\nsa-WER = fixed ID only\nTime collar $\\to$ tcpWER",
        ),
        ha="left", va="center", fontsize=7.3, color=INK,
        bbox=dict(boxstyle="round,pad=0.26", fc=TINT_BLUE, ec=BLUE, lw=0.85, alpha=0.95),
        zorder=6,
    )

    ax1.set_xticks(xs)
    ax1.set_xticklabels(names, fontsize=8.0)
    ax1.set_ylim(0.0, 122.0)
    ax1.set_ylabel(_t(lang, "词错误率 (%)", "Word Error Rate (%)"))
    ax1.set_title(_t(lang, "(b) 三种多人评测口径得分暴涨对比", "(b) Multi-Talker WER Divergence"), fontsize=FS_TITLE)
    ax1.legend(loc="upper left", fontsize=7.5, framealpha=0.95)
    ax1.grid(axis="y", ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多人会议评分口径对比：ORC-WER、cpWER 与 sa-WER 的约束递进",
            "Multi-Talker WER Comparison: ORC-WER, cpWER, and sa-WER",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig162: Six product forms in 4D constraint envelope + selection funnel
# ===========================================================================
def fig162_product_envelope_funnel(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.75), gridspec_kw={"width_ratios": [1.18, 0.92]})
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.18)

    # --- (a) 4D hardware envelope scatter (aperture x latency x power x cert) ---
    # Strictly aligned with Ch 11 §11.4 six-morphology table:
    # (name_zh, name_en, aperture_cm, latency_ms, power_mw_vis, color, cert_zh, cert_en, dx_pt, dy_pt)
    products = [
        ("医疗/OTC 助听器", "Hearing Aid (OTC)", 1.0, 7.5, 2.0, PURPLE, "IEC 60601/FDA\n约 2 mW", "IEC 60601/FDA\n≈2 mW", 66, 2),
        ("TWS 与智能眼镜", "TWS & Glasses", 2.2, 35.0, 25.0, BLUE, "BT HFP/SAR\n约 10～40 mW", "BT HFP/SAR\n≈10–40 mW", 62, 6),
        ("工业 IoT 边缘节点", "Industrial IoT Node", 4.5, 115.0, 10.0, CHARCOAL, "IEC 61000/ATEX\n常开 μW 级", "IEC 61000/ATEX\nμW always-on", -46, 36),
        ("智能音箱", "Smart Speaker", 8.5, 210.0, 3000.0, AMBER, "EMC/远场唤醒\n约 3 W", "EMC/KWS\n≈3 W", 68, 4),
        ("会议条形机/吸顶阵", "Meeting Bar/Ceiling", 36.0, 30.0, 15000.0, GREEN, "Teams/G.122\n约 15 W", "Teams/G.122\n≈15 W", 16, 46),
        ("智能座舱", "Smart Cabin", 110.0, 10.0, 5000.0, RED, "P.1100/AEC-Q100\n约 5 W", "P.1100/AEC-Q100\n≈5 W", -74, 4),
    ]

    for zh_n, en_n, ap, lat, pwr, col, cz, ce, dx, dy in products:
        size = 78.0 + 78.0 * max(0.0, math.log10(max(pwr, 1.0)))
        ax0.scatter(ap, lat, s=size, color=col, alpha=0.82, edgecolor=INK, lw=1.0, zorder=5)
        lbl = f"{_t(lang, zh_n, en_n)}\n({_t(lang, cz, ce)})"
        ax0.annotate(
            lbl,
            xy=(ap, lat),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.3,
            color=INK,
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.20", fc=PAPER_BG, ec=col, lw=0.85, alpha=0.95),
            arrowprops=dict(arrowstyle="-", color=col, lw=0.9, shrinkA=2, shrinkB=5),
            zorder=6,
        )

    ax0.set_xscale("log")
    ax0.set_yscale("log")
    ax0.set_xlim(0.55, 280.0)
    ax0.set_ylim(4.0, 460.0)
    ax0.set_xticks([1, 3, 10, 30, 100])
    ax0.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax0.set_yticks([5, 10, 30, 100, 300])
    ax0.get_yaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax0.set_xlabel(_t(lang, "有效阵列孔径 (cm，对数)", "Effective aperture (cm, log)"))
    ax0.set_ylabel(_t(lang, "系统延迟红线 (ms，对数)", "Latency budget (ms, log)"))
    ax0.set_title(_t(lang, "(a) 六类形态四维约束分布（气泡大小=功耗）", "(a) Six Product Envelopes (Bubble Size = Power)"), fontsize=FS_TITLE)
    ax0.grid(True, which="major", ls="--", alpha=0.45)

    # --- (b) Four-stage engineering selection funnel ---
    ax1.set_xlim(0.0, 10.0)
    ax1.set_ylim(0.0, 10.0)
    ax1.axis("off")
    ax1.set_title(_t(lang, "(b) 四维硬约束选型收口漏斗", "(b) Four-Gate Selection Funnel"), fontsize=FS_TITLE, pad=6)

    stages = [
        (0.35, 7.85, 9.3, 1.55, BLUE, TINT_BLUE, "01",
         _t(lang, "物理孔径与空间可辨识性", "Aperture & Spatial Identifiability"),
         _t(lang, "剔除超孔径超指向与低频失控方案", "Drops low-freq superdirective instability")),
        (0.85, 5.75, 8.3, 1.55, AMBER, TINT_AMBER, "02",
         _t(lang, "端到端延迟与实时帧移红线", "End-to-End Latency & Hop Budget"),
         _t(lang, "剔除非因果长前瞻与大块批处理", "Drops non-causal lookahead & large blocks")),
        (1.35, 3.65, 7.3, 1.55, PURPLE, TINT_PURPLE, "03",
         _t(lang, "芯片算力、功耗与热预算", "Compute, Power & Thermal Envelope"),
         _t(lang, "剔除超毫瓦/超温升重型神经网络", "Drops oversized neural stacks")),
        (1.85, 1.55, 6.3, 1.55, RED, TINT_RED, "04",
         _t(lang, "行业法规与量产认证门槛", "Compliance & Certification Gates"),
         _t(lang, "锁定抗噪、失真与环境鲁棒红线", "Locks certification & robustness bounds")),
    ]
    for sx, sy, sw, sh, ec, fc, num, title, sub in stages:
        poly = Polygon(
            [(sx, sy + sh), (sx + sw, sy + sh), (sx + sw - 0.36, sy), (sx + 0.36, sy)],
            closed=True, facecolor=fc, edgecolor=ec, lw=1.25, zorder=2,
        )
        ax1.add_patch(poly)
        ax1.text(5.0, sy + sh * 0.66, f"{num} · {title}", ha="center", va="center",
                 fontsize=8.0, fontweight="semibold", color=ec, zorder=4)
        ax1.text(5.0, sy + sh * 0.28, sub, ha="center", va="center",
                 fontsize=7.2, color=INK, zorder=4)

    _draw_arrow(ax1, (5.0, 1.50), (5.0, 0.92), color=GREEN, lw=1.8)
    _draw_box(
        ax1, 2.35, 0.12, 5.3, 0.78,
        _t(lang, "可行阵列 + 前端算法架构", "Feasible Array + Front-End"),
        fc=TINT_GREEN, ec=GREEN, tc=GREEN, fontsize=8.4, fontweight="semibold", rounding=0.14,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "六类硬件产品形态的四维硬约束包络与工程选型漏斗",
            "Four-Dimensional Product Constraints and Engineering Selection Funnel",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig163: CSM Welch outer-product averaging & diagonal anatomy heatmap
# ===========================================================================
def fig163_csm_welch_diagonal_anatomy(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.4, 4.55))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.12, 1.0],
        left=0.04, right=0.95, bottom=0.13, top=0.82, wspace=0.18,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) Welch segmented outer-product averaging schematic ---
    ax0.set_xlim(0.0, 10.0)
    ax0.set_ylim(0.0, 10.0)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 互谱矩阵（CSM）Welch 分段外积平均", "(a) Welch Segmented Outer-Product CSM"),
        fontsize=FS_TITLE, pad=6,
    )

    # Input waveforms icon box
    _draw_box(
        ax0, 0.25, 6.8, 2.55, 2.3,
        _t(lang, "M 路时域录音\n$x_1[n],\\dots,x_M[n]$", "M-ch time signal\n$x_1[n],\\dots,x_M[n]$"),
        fc=TINT_BLUE, ec=BLUE, fontsize=8.2, fontweight="semibold",
    )
    # 3 overlapping frames
    for idx, (fy, lbl) in enumerate((
        (4.5, _t(lang, "第 1 帧加窗 FFT", "Block 1 Hann FFT")),
        (2.8, _t(lang, "第 2 帧 (50%重叠)", "Block 2 (50% ovlp)")),
        (1.1, _t(lang, "第 K 帧加窗 FFT", "Block K Hann FFT")),
    )):
        _draw_box(ax0, 0.25, fy, 2.55, 1.25, lbl, fc="#FFFFFF", ec=CHARCOAL, fontsize=7.8)
    _draw_arrow(ax0, (1.52, 6.76), (1.52, 5.82), color=BLUE, lw=1.4)

    # Outer product stage
    _draw_box(
        ax0, 3.6, 4.45, 2.55, 2.45,
        _t(lang, "单帧频域快拍\n$\\mathbf{x}_k(f)\\in\\mathbb{C}^M$\n外积 $\\mathbf{x}_k\\mathbf{x}_k^H$",
           "Freq snapshot\n$\\mathbf{x}_k(f)\\in\\mathbb{C}^M$\nOuter $\\mathbf{x}_k\\mathbf{x}_k^H$"),
        fc=TINT_AMBER, ec=AMBER, fontsize=8.0, fontweight="semibold",
    )
    _draw_arrow(ax0, (2.84, 5.12), (3.56, 5.50), color=AMBER, lw=1.3)
    _draw_arrow(ax0, (2.84, 3.42), (3.56, 5.15), color=AMBER, lw=1.3)
    _draw_arrow(ax0, (2.84, 1.72), (3.56, 4.75), color=AMBER, lw=1.3)

    # Average stage
    _draw_box(
        ax0, 6.85, 4.45, 2.95, 2.45,
        _t(lang, "K 帧统计平均\n$\\hat{\\mathbf{R}}=\\frac{1}{K}\\sum_{k=1}^K\\mathbf{x}_k\\mathbf{x}_k^H$\n抑制随机交叉项",
           "K-block average\n$\\hat{\\mathbf{R}}=\\frac{1}{K}\\sum_{k=1}^K\\mathbf{x}_k\\mathbf{x}_k^H$\nSuppresses cross-noise"),
        fc=TINT_GREEN, ec=GREEN, fontsize=8.0, fontweight="semibold",
    )
    _draw_arrow(ax0, (6.18, 5.68), (6.82, 5.68), color=GREEN, lw=1.6)

    # Bottom takeaway card
    _draw_box(
        ax0, 3.6, 1.0, 6.2, 2.45,
        _t(
            lang,
            "物理分解：$\\hat{\\mathbf{R}} \\approx \\sum_s q_s \\mathbf{a}_s\\mathbf{a}_s^H + \\sigma_v^2\\mathbf{I}$\n"
            "• 通道独立自噪声只累加在主对角线 $m=n$\n"
            "• 声源空间相位差完整保留在非对角项 $m\\neq n$",
            "Physical split: $\\hat{\\mathbf{R}} \\approx \\sum_s q_s \\mathbf{a}_s\\mathbf{a}_s^H + \\sigma_v^2\\mathbf{I}$\n"
            "• Uncorrelated sensor noise piles on diagonal $m=n$\n"
            "• Inter-mic phase differences live off-diagonal $m\\neq n$",
        ),
        fc=TINT_NEUTRAL, ec=CHARCOAL, fontsize=7.9,
    )
    _draw_arrow(ax0, (8.32, 4.42), (8.32, 3.50), color=CHARCOAL, lw=1.4)

    # --- (b) 8x8 CSM structure anatomy heatmap ---
    M = 8
    angles = np.linspace(0.0, 2.0 * np.pi, M, endpoint=False)
    a_vec = np.exp(-1j * 2.5 * np.cos(angles - 0.5))
    rng = np.random.default_rng(163)
    # 60 Welch snapshots: unit source + strong channel-independent white noise (sigma_v^2 = 1.6)
    K = 60
    s_k = (rng.normal(size=K) + 1j * rng.normal(size=K)) / math.sqrt(2.0)
    n_k = math.sqrt(1.6 / 2.0) * (rng.normal(size=(M, K)) + 1j * rng.normal(size=(M, K)))
    X = a_vec[:, None] * s_k[None, :] + n_k
    R_hat = (X @ X.conj().T) / K
    R_mag = np.abs(R_hat)

    im = ax1.imshow(R_mag, cmap="Blues", vmin=0.0, vmax=float(np.max(R_mag)) * 1.05, origin="upper")
    # Highlight main diagonal cells in crisp red frames
    for m in range(M):
        ax1.add_patch(
            Rectangle((m - 0.5, m - 0.5), 1.0, 1.0, facecolor=RED, edgecolor="#FFFFFF", lw=1.2, alpha=0.86, zorder=3)
        )
        ax1.text(m, m, f"{R_mag[m, m]:.1f}", ha="center", va="center", color="#FFFFFF", fontsize=7.6, fontweight="semibold", zorder=4)

    # Show representative off-diagonal magnitudes away from callout boxes
    for (r_i, c_i) in ((4, 0), (5, 2), (2, 6), (3, 7)):
        ax1.text(c_i, r_i, f"{R_mag[r_i, c_i]:.1f}", ha="center", va="center", color=INK, fontsize=7.4, zorder=4)

    cbar = fig.colorbar(im, ax=ax1, shrink=0.84, pad=0.03)
    cbar.set_label(_t(lang, r"互谱幅值 $|\hat{R}_{mn}|$", r"CSM magnitude $|\hat{R}_{mn}|$"), fontsize=8.6)
    cbar.ax.tick_params(labelsize=8.0)

    add_callout_box(
        ax1,
        _t(lang, "红色主对角线：含自噪声\n对角移除 (DR) 将其置零", "Red diagonal: self-noise\nZeroed by Diagonal Removal"),
        xy=(2.35, 1.75),
        xytext=(3.2, 0.45),
        color=RED,
        fontsize=7.4,
        rad=0.14,
        ha="left",
    )
    add_callout_box(
        ax1,
        _t(lang, "蓝色非对角块：\n保留全部阵元相位差", "Blue off-diagonals:\nkeep all phase cues"),
        xy=(1.5, 5.5),
        xytext=(0.1, 6.78),
        color=BLUE,
        fontsize=7.4,
        rad=-0.12,
        ha="left",
    )

    ax1.set_xticks(range(M))
    ax1.set_yticks(range(M))
    ax1.set_xticklabels([str(i + 1) for i in range(M)], fontsize=8.4)
    ax1.set_yticklabels([str(i + 1) for i in range(M)], fontsize=8.4)
    ax1.set_xlabel(_t(lang, "阵元列索引 n", "Mic column index n"))
    ax1.set_ylabel(_t(lang, "阵元行索引 m", "Mic row index m"))
    ax1.set_title(_t(lang, "(b) 8×8 互谱矩阵结构解剖（对角 vs 非对角）", "(b) 8x8 CSM Anatomy (Diagonal vs. Off-Diagonal)"), fontsize=FS_TITLE)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "声学成像互谱矩阵（CSM）估计流程与对角移除（DR）物理机制",
            "Acoustic Imaging CSM Estimation and Diagonal Removal (DR) Mechanism",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig164: Acoustic imaging propagation model mismatch (split wide figure)
# ===========================================================================
def fig164_imaging_model_mismatch(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    from codes.chapters.ch12.core.imaging import (
        conventional_weights,
        point_spread_function,
        scan_power,
        source_power_csm,
        spherical_steering,
        two_cell_experiment,
    )

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.55))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.27)

    # --- (a) 1D scan profile along y=0 under exact spherical vs plane-wave vs mic-position mismatch ---
    angles = 2.0 * np.pi * np.arange(8) / 8.0
    mics_true = np.column_stack([0.2 * np.cos(angles), 0.2 * np.sin(angles), np.zeros(8)])
    x_scan = np.linspace(-0.30, 0.30, 121)
    z_plane = 0.35
    grid = np.column_stack([x_scan, np.zeros_like(x_scan), np.full_like(x_scan, z_plane)])
    freq_hz = 5000.0
    c0 = 343.0

    # Two true point sources at x = -0.15 m (q=1.0) and x = +0.15 m (q=0.35)
    src_pos = np.array([[-0.15, 0.0, z_plane], [0.15, 0.0, z_plane]])
    q_true_scan = np.array([1.0, 0.35])
    A_src = spherical_steering(mics_true, src_pos, freq_hz, sound_speed=c0)
    R_true = source_power_csm(A_src, q_true_scan)

    # 1. Matched spherical scan
    A_sph = spherical_steering(mics_true, grid, freq_hz, sound_speed=c0)
    b_sph = scan_power(R_true, conventional_weights(A_sph))

    # 2. Far-field plane-wave model mismatch
    dirs = grid / np.linalg.norm(grid, axis=1)[:, None]
    A_plane = np.exp(2j * np.pi * freq_hz / c0 * (mics_true @ dirs.T))
    b_plane = scan_power(R_true, conventional_weights(A_plane))

    # 3. Mic position perturbation mismatch (+-12 mm deterministic perturbation)
    rng = np.random.default_rng(164)
    mics_err = mics_true + np.column_stack([rng.uniform(-0.012, 0.012, size=(8, 2)), np.zeros(8)])
    A_pos_err = spherical_steering(mics_err, grid, freq_hz, sound_speed=c0)
    b_pos_err = scan_power(R_true, conventional_weights(A_pos_err))

    ax0.plot(x_scan * 100.0, b_sph, color=BLUE, ls="-", lw=2.2,
             label=_t(lang, "精确近场球面模型", "Matched near-field model"))
    ax0.plot(x_scan * 100.0, b_plane, color=RED, ls="--", lw=1.9,
             label=_t(lang, "远场平面波失配", "Plane-wave mismatch"))
    ax0.plot(x_scan * 100.0, b_pos_err, color=AMBER, ls="-.", lw=1.9,
             label=_t(lang, "阵元位置偏差 (±12 mm)", "Mic position error (±12 mm)"))

    for sx_cm in (-15.0, 15.0):
        ax0.axvline(sx_cm, color=MUTED, ls=":", lw=1.1)
    ax0.scatter([-15.0, 15.0], [1.0, 0.35], s=48, color=GREEN, edgecolor=INK, zorder=6,
                label=_t(lang, "真实源位置与源强", "True source locations"))

    peak_plane_idx = int(np.argmax(b_plane[:60]))
    add_callout_box(
        ax0,
        _t(lang, "远场失配导致主瓣\n峰值暴跌与位置偏移", "Far-field mismatch drops\npeak & shifts main lobe"),
        xy=(float(x_scan[peak_plane_idx] * 100.0), float(b_plane[peak_plane_idx])),
        xytext=(-29.0, 1.18),
        color=RED,
        fontsize=7.8,
        rad=-0.14,
        ha="left",
    )

    ax0.set_xlim(-30.0, 30.0)
    ax0.set_ylim(0.0, 1.40)
    ax0.set_xlabel(_t(lang, "扫描平面横向坐标 x (cm)（z=35 cm）", "Scan coordinate x (cm) (z=35 cm)"))
    ax0.set_ylabel(_t(lang, "常规波束扫描源强估计", "Conventional scan power"))
    ax0.set_title(_t(lang, "(a) 传播与阵元失配对常规扫描的影响", "(a) Scan Degradation Under Model Mismatch"), fontsize=FS_TITLE)
    ax0.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) Two-cell nonnegative inversion error under mismatch ---
    small = two_cell_experiment()
    A_nom = small["A"]
    W_nom = small["W"]
    P_nom = small["P"]
    q_gt = small["q"]  # [1.0, 0.25]

    # Case 1: Matched independent
    q_match = small["cases"]["independent"]["gs"]["q"]
    # Case 2: Phase mismatch (+22 deg steering phase error on mic 2)
    A_mis = np.array([[1.0, 1.0], [np.exp(-1j * np.deg2rad(22.0)), np.exp(-2j * np.pi / 3.0 - 1j * np.deg2rad(22.0))]])
    R_mis = source_power_csm(A_mis, q_gt)
    b_mis = scan_power(R_mis, W_nom)
    q_phase = np.maximum(np.linalg.solve(P_nom, b_mis), 0.0)
    # Case 3: Fully coherent two sources (violates independent assumption)
    q_coh = small["cases"]["coherent"]["gs"]["q"]

    labels = [
        _t(lang, "真值", "Truth"),
        _t(lang, "模型匹配\n(独立源)", "Matched\n(indep.)"),
        _t(lang, "相位失配\n(22° 偏差)", "Phase err.\n(22 deg)"),
        _t(lang, "相干源\n失配", "Coherent\nmismatch"),
    ]
    q1_vals = [float(q_gt[0]), float(q_match[0]), float(q_phase[0]), float(q_coh[0])]
    q2_vals = [float(q_gt[1]), float(q_match[1]), float(q_phase[1]), float(q_coh[1])]

    x2 = np.arange(len(labels))
    w = 0.34
    bars1 = ax1.bar(x2 - w / 2, q1_vals, width=w, color=BLUE, edgecolor=INK, lw=0.7,
                    label=_t(lang, r"强源 $\hat{q}_1$（真值 1.00）", r"Strong $\hat{q}_1$ (true 1.00)"))
    bars2 = ax1.bar(x2 + w / 2, q2_vals, width=w, color=AMBER, edgecolor=INK, lw=0.7, hatch="//",
                    label=_t(lang, r"弱源 $\hat{q}_2$（真值 0.25）", r"Weak $\hat{q}_2$ (true 0.25)"))

    for bars in (bars1, bars2):
        for bar in bars:
            hv = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2.0, hv + 0.035, f"{hv:.2f}",
                     ha="center", va="bottom", fontsize=8.0, fontweight="semibold", color=INK)

    ax1.axhline(1.0, color=BLUE, ls=":", lw=1.0, alpha=0.7)
    ax1.axhline(0.25, color=AMBER, ls=":", lw=1.0, alpha=0.7)
    ax1.set_xticks(x2)
    ax1.set_xticklabels(labels, fontsize=8.2)
    ax1.set_ylim(0.0, 1.95)
    ax1.set_ylabel(_t(lang, "反演估计源强", "Inverted source power"))
    ax1.set_title(_t(lang, "(b) 两格非负反演在失配下的源强偏差", "(b) Two-Cell Inversion Error Under Mismatch"), fontsize=FS_TITLE)
    ax1.legend(loc="upper left", fontsize=7.9, framealpha=0.95)
    ax1.grid(axis="y", ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "声学成像传播模型失配：扫描主瓣退化与非负反演源强误差",
            "Acoustic Imaging Model Mismatch: Scan Degradation and Inversion Bias",
        ),
        y=0.96,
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

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.55))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.27)

    # --- (a) DAMAS Gauss-Seidel 1D convergence (0 -> 10 -> 200 iters) ---
    M = 12
    d_m = 0.045
    f_hz = 3200.0
    c0 = 343.0
    mics_x = (np.arange(M) - (M - 1) / 2.0) * d_m
    thetas = np.linspace(-48.0, 48.0, 33)  # 3-deg grid for crisp single-bin convergence
    A = np.exp(-2j * np.pi * f_hz / c0 * np.outer(mics_x, np.sin(np.deg2rad(thetas))))
    W = conventional_weights(A)
    P = point_spread_function(W, A)

    # Two closely spaced sources at -12 deg (q=1.0) and +9 deg (q=0.72)
    idx1 = int(np.argmin(np.abs(thetas - (-12.0))))
    idx2 = int(np.argmin(np.abs(thetas - 9.0)))
    R_two = source_power_csm(A[:, [idx1, idx2]], np.array([1.0, 0.72]))
    b_dirty = scan_power(R_two, W)

    res10 = damas_gauss_seidel(P, b_dirty, iterations=10)
    res200 = damas_gauss_seidel(P, b_dirty, iterations=200)

    ax0.plot(thetas, b_dirty, color=MUTED, ls="--", lw=1.7,
             label=_t(lang, "0 轮（原始宽 PSF 糊斑）", "0 iter (raw blurred PSF)"))
    ax0.plot(thetas, res10["q"], color=AMBER, ls="-.", lw=1.9,
             label=_t(lang, "10 轮高斯–赛德尔", "10 GS iterations"))
    ax0.plot(thetas, res200["q"], color=GREEN, ls="-", lw=2.2,
             label=_t(lang, "200 轮聚焦双锐峰", "200 iters (sharp peaks)"))
    ax0.scatter([float(thetas[idx1]), float(thetas[idx2])], [1.0, 0.72], s=50, marker="o", color=BLUE, edgecolor="#FFFFFF", lw=0.7, zorder=6,
                label=_t(lang, "真实源强", "True source power"))

    ax0.set_xlim(-48.0, 48.0)
    ax0.set_ylim(-0.04, 1.32)
    ax0.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"))
    ax0.set_ylabel(_t(lang, "估计源强（相对值）", "Estimated source power"))
    ax0.set_title(_t(lang, "(a) DAMAS 非负反卷积迭代收敛过程", "(a) DAMAS Nonnegative Iterative Convergence"), fontsize=FS_TITLE)
    ax0.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) Diagonal Removal (DR) negative sidelobes ---
    M2 = 8
    mics2 = (np.arange(M2) - (M2 - 1) / 2.0) * 0.05
    th2 = np.linspace(-60.0, 60.0, 241)
    A2 = np.exp(-2j * np.pi * 3000.0 / c0 * np.outer(mics2, np.sin(np.deg2rad(th2))))
    W2 = conventional_weights(A2)
    # Single source at 0 deg + coherent reflection at 28 deg (amp 0.45) + white noise (var 1.2)
    a_s0 = A2[:, int(np.argmin(np.abs(th2 - 0.0)))]
    a_ref = A2[:, int(np.argmin(np.abs(th2 - 28.0)))]
    v_coh = a_s0 + 0.45 * np.exp(1j * 0.6) * a_ref
    R_full = np.outer(v_coh, v_coh.conj()) + 1.2 * np.eye(M2)
    R_dr = R_full.copy()
    np.fill_diagonal(R_dr, 0.0)

    # Normalized DR scan (divide by 1 - 1/M so main-lobe unit response is comparable)
    b_full = scan_power(R_full, W2)
    b_dr = scan_power(R_dr, W2) / (1.0 - 1.0 / M2)

    ax1.axhline(0.0, color=CHARCOAL, lw=1.1, ls="-")
    ax1.plot(th2, b_full, color=BLUE, ls="--", lw=1.8,
             label=_t(lang, "完整 CSM（含自噪声底座）", "Full CSM (noise floor > 0)"))
    ax1.plot(th2, b_dr, color=RED, ls="-", lw=2.1,
             label=_t(lang, "对角移除 DR（出现负旁瓣）", "Diagonal Removal (neg. lobes)"))
    ax1.fill_between(th2, b_dr, 0.0, where=(b_dr < 0.0), color=RED, alpha=0.22, interpolate=True)

    min_i = int(np.argmin(b_dr))
    add_callout_box(
        ax1,
        _t(
            lang,
            "DR 去掉对角正项后矩阵不定\n→ 旁瓣处二次型跌破零线！",
            "Zeroing diagonal breaks PSD\n-> quadratic form drops < 0!",
        ),
        xy=(float(th2[min_i]), float(b_dr[min_i])),
        xytext=(-56.0, -0.45),
        color=RED,
        fontsize=7.9,
        rad=-0.12,
        ha="left",
    )

    ax1.set_xlim(-60.0, 60.0)
    ax1.set_ylim(-0.62, 1.85)
    ax1.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"))
    ax1.set_ylabel(_t(lang, "波束扫描功率（线性刻度）", "Beamformed power (linear)"))
    ax1.set_title(_t(lang, "(b) 对角移除（DR）产生负旁瓣的成因", "(b) Negative Sidelobes Under Diagonal Removal"), fontsize=FS_TITLE)
    ax1.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "DAMAS 反卷积迭代收敛与对角移除（DR）负旁瓣物理机制",
            "DAMAS Iterative Deconvolution and Diagonal-Removal Negative Sidelobes",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig166: 2x2 Industrial acoustic imaging panorama
# ===========================================================================
def fig166_spiral_shear_parallax_funcbf(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 7.35))
    fig.subplots_adjust(left=0.075, right=0.975, bottom=0.08, top=0.89, wspace=0.25, hspace=0.34)
    ax_a, ax_b, ax_c, ax_d = axes.ravel()

    # --- (a) Golden-angle logarithmic spiral array (64 mics) ---
    M_sp = 64
    golden_angle = 2.0 * np.pi * (1.0 - 1.0 / ((1.0 + math.sqrt(5.0)) / 2.0))
    idx_m = np.arange(1, M_sp + 1)
    r_m = 0.25 * np.sqrt(idx_m / M_sp)
    phi_m = idx_m * golden_angle
    xs_m = r_m * np.cos(phi_m) * 100.0
    ys_m = r_m * np.sin(phi_m) * 100.0

    # Faint periodic grid outline for contrast
    for gx in np.linspace(-20, 20, 5):
        ax_a.plot([gx, gx], [-20, 20], color=GRID, lw=0.7, ls=":")
        ax_a.plot([-20, 20], [gx, gx], color=GRID, lw=0.7, ls=":")
    ax_a.add_patch(Circle((0.0, 0.0), 26.0, fill=False, ec=BORDER, ls="--", lw=1.0))
    ax_a.scatter(xs_m, ys_m, s=28, color=BLUE, edgecolor="#FFFFFF", lw=0.5, zorder=5)
    ax_a.text(
        0.0, -34.0,
        _t(lang, "黄金角 137.5° 打破周期对称，有效压低高频栅瓣", "137.5° golden angle breaks periodicity & suppresses grating lobes"),
        fontsize=7.5, color=BLUE, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_BLUE, ec=BLUE, lw=0.85),
    )
    ax_a.set_xlim(-32.0, 32.0)
    ax_a.set_ylim(-39.0, 29.0)
    ax_a.set_aspect("equal")
    ax_a.set_xlabel("x (cm)")
    ax_a.set_ylabel("y (cm)")
    ax_a.set_title(_t(lang, "(a) 64 麦黄金角螺旋阵（无周期栅瓣）", "(a) 64-Mic Golden-Angle Spiral Array"), fontsize=FS_TITLE)

    # --- (b) Wind-tunnel shear-layer refraction & Amiet correction ---
    ax_b.set_xlim(0.0, 10.0)
    ax_b.set_ylim(0.0, 6.2)
    ax_b.axis("off")
    ax_b.set_title(_t(lang, "(b) 风洞剪切层声波折射与 Amiet 校正", "(b) Shear-Layer Refraction & Amiet Correction"), fontsize=FS_TITLE, pad=6)

    # Flow region (bottom) & quiescent air (top)
    ax_b.add_patch(Rectangle((0.2, 0.35), 9.6, 2.55, facecolor=TINT_BLUE, edgecolor="none", zorder=1))
    ax_b.add_patch(Rectangle((0.2, 2.90), 9.6, 2.85, facecolor=AXES_BG, edgecolor="none", zorder=1))
    # Shear layer band
    ax_b.axhline(2.90, xmin=0.02, xmax=0.98, color=AMBER, ls="-", lw=2.2, zorder=3)
    ax_b.text(0.4, 3.08, _t(lang, "剪切层界面", "Shear layer"), fontsize=8.0, color=AMBER, fontweight="semibold", va="bottom")
    ax_b.text(0.4, 2.48, _t(lang, r"主流区（来流 $U_0 \rightarrow$）", r"Main flow ($U_0 \rightarrow$)"), fontsize=7.9, color=BLUE, fontweight="semibold", va="center")
    ax_b.text(0.4, 5.25, _t(lang, "静止空气区（阵列室）", "Quiescent air (array)"), fontsize=8.0, color=MUTED)

    # Flow arrows
    for fy in (1.15, 1.85):
        _draw_arrow(ax_b, (0.5, fy), (2.0, fy), color=BLUE, lw=1.2, mutation_scale=9)

    # True source, shear-layer crossing point, mic array (clear refraction bend)
    p_src = (2.6, 1.05)
    p_cross = (5.8, 2.90)
    p_mic = (7.0, 5.10)
    # Apparent source by backward straight extrapolation from p_mic -> p_cross
    slope = (p_cross[0] - p_mic[0]) / (p_cross[1] - p_mic[1])
    x_app = p_cross[0] + slope * (p_src[1] - p_cross[1])
    p_app = (x_app, p_src[1])

    ax_b.plot([p_src[0], p_cross[0], p_mic[0]], [p_src[1], p_cross[1], p_mic[1]],
              color=BLUE, lw=2.1, zorder=5)
    ax_b.plot([p_cross[0], p_app[0]], [p_cross[1], p_app[1]], color=RED, ls="--", lw=1.6, zorder=4)
    ax_b.scatter([p_src[0]], [p_src[1]], s=75, color=GREEN, edgecolor=INK, zorder=6)
    ax_b.scatter([p_app[0]], [p_app[1]], s=65, marker="X", color=RED, zorder=6)
    # Array bar at top
    ax_b.plot([5.6, 8.4], [5.15, 5.15], color=CHARCOAL, lw=3.0, zorder=5)
    ax_b.scatter(np.linspace(5.8, 8.2, 6), np.full(6, 5.15), s=22, color=BLUE, zorder=6)

    ax_b.text(p_src[0], 0.55, _t(lang, "真实源", "True src"), ha="center", va="center", fontsize=8.0, color=GREEN, fontweight="semibold")
    ax_b.text(p_app[0] + 0.15, 0.55, _t(lang, "表观偏移源", "Apparent src"), ha="left", va="center", fontsize=8.0, color=RED, fontweight="semibold")
    _draw_arrow(ax_b, (p_src[0] + 0.25, 1.05), (p_app[0] - 0.22, 1.05), color=RED, lw=1.4)
    ax_b.text((p_src[0] + p_app[0]) / 2.0 + 0.25, 1.38, _t(lang, "对流偏移 Δx", "Shift Δx"),
              ha="center", va="bottom", fontsize=7.8, color=RED, fontweight="semibold")
    ax_b.text(7.0, 5.45, _t(lang, "麦克风阵列", "Mic array"), ha="center", va="bottom", fontsize=8.0, color=INK, fontweight="semibold")

    # --- (c) Optical camera vs acoustic array parallax geometry ---
    ax_c.set_xlim(0.0, 10.0)
    ax_c.set_ylim(0.0, 6.2)
    ax_c.axis("off")
    ax_c.set_title(_t(lang, "(c) 光学镜头与声学阵平面视差几何", "(c) Optical Camera vs. Array Parallax"), fontsize=FS_TITLE, pad=6)

    # Left vertical plane: array center & offset camera
    p_arr = (1.1, 2.2)
    p_cam = (1.1, 4.4)
    ax_c.plot([1.1, 1.1], [1.0, 5.2], color=CHARCOAL, lw=2.6)
    ax_c.scatter([p_arr[0]], [p_arr[1]], s=65, color=BLUE, edgecolor=INK, zorder=6)
    ax_c.scatter([p_cam[0]], [p_cam[1]], s=65, marker="s", color=AMBER, edgecolor=INK, zorder=6)
    ax_c.text(0.95, 2.2, _t(lang, "阵心", "Array"), ha="right", va="center", fontsize=8.0, color=BLUE, fontweight="semibold")
    ax_c.text(0.95, 4.4, _t(lang, "镜头", "Cam"), ha="right", va="center", fontsize=8.0, color=AMBER, fontweight="semibold")
    ax_c.text(1.32, 3.3, _t(lang, "基线 b", "Baseline b"), ha="left", va="center", fontsize=7.9, color=CHARCOAL)

    # Near target plane (x=4.4) & far target plane (x=8.8)
    p_near = (4.4, 2.2)
    p_far = (8.8, 2.2)
    ax_c.axvline(4.4, ymin=0.12, ymax=0.88, color=RED, ls=":", lw=1.2)
    ax_c.axvline(8.8, ymin=0.12, ymax=0.88, color=GREEN, ls=":", lw=1.2)
    ax_c.scatter([p_near[0]], [p_near[1]], s=65, color=RED, zorder=6)
    ax_c.scatter([p_far[0]], [p_far[1]], s=65, color=GREEN, zorder=6)

    # Sight lines
    ax_c.plot([p_arr[0], p_far[0]], [p_arr[1], p_far[1]], color=BLUE, lw=1.7)
    ax_c.plot([p_cam[0], p_near[0]], [p_cam[1], p_near[1]], color=RED, ls="--", lw=1.6)
    ax_c.plot([p_cam[0], p_far[0]], [p_cam[1], p_far[1]], color=GREEN, ls="-.", lw=1.6)

    ax_c.text(4.4, 5.55, _t(lang, "近距平面 $z_1$\n大视差角", "Near plane $z_1$\nLarge parallax"),
              ha="center", va="top", fontsize=7.9, color=RED, fontweight="semibold")
    ax_c.text(8.8, 5.55, _t(lang, "远距平面 $z_2$\n视差趋小", "Far plane $z_2$\nSmall parallax"),
              ha="center", va="top", fontsize=7.9, color=GREEN, fontweight="semibold")
    ax_c.text(
        5.5, 0.72,
        _t(lang, r"视差角 $\Delta\alpha \approx \arctan(b/z)$：近场必须按测距 $z$ 标定映射",
           r"Parallax $\Delta\alpha \approx \arctan(b/z)$: calibrate with depth $z$"),
        ha="center", va="center", fontsize=7.8, color=INK,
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
    # Rank-1 source + tiny regularization so fractional power is well-defined
    R_f = np.outer(a0, a0.conj()) + 1e-6 * np.eye(M_f)
    eigvals, eigvecs = np.linalg.eigh(R_f)
    eigvals = np.maximum(eigvals, 1e-12)

    for nu, col, ls in ((1, BLUE, "--"), (4, AMBER, "-."), (16, GREEN, "-")):
        R_pow = (eigvecs * (eigvals ** (1.0 / nu))) @ eigvecs.conj().T
        # Functional beamformer: (w^H R^(1/nu) w)^nu
        p_raw = np.real(np.einsum("mg,mn,ng->g", W_f.conj(), R_pow, W_f))
        p_func = np.maximum(p_raw, 1e-12) ** nu
        p_db = 10.0 * np.log10(p_func / np.max(p_func))
        ax_d.plot(
            th_f, p_db, color=col, ls=ls, lw=2.0,
            label=_t(lang, f"$\\nu={nu}$" + ("（常规）" if nu == 1 else ""), f"$\\nu={nu}$" + (" (conv.)" if nu == 1 else "")),
        )

    ax_d.set_xlim(-50.0, 50.0)
    ax_d.set_ylim(-65.0, 4.0)
    ax_d.set_xlabel(_t(lang, "扫描方位角 (°)", "Scan angle (deg)"))
    ax_d.set_ylabel(_t(lang, "归一化响应 (dB)", "Normalized response (dB)"))
    ax_d.set_title(_t(lang, r"(d) 函数波束形成 $\mathbf{R}^{1/\nu}$ 压制旁瓣", r"(d) Functional Beamforming $\mathbf{R}^{1/\nu}$"), fontsize=FS_TITLE)
    ax_d.legend(loc="lower center", ncol=3, fontsize=7.8, framealpha=0.95)
    ax_d.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "工业声学成像物理全景：螺旋阵、风洞折射、视差与函数波束形成",
            "Industrial Acoustic Imaging: Spiral Array, Shear Layer, Parallax & Functional BF",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig167: 3-node DANSE compression broadcast topology & bandwidth savings
# ===========================================================================
def fig167_danse_compression_broadcast(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    fig = plt.figure(figsize=(9.4, 4.65))
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.22, 0.92],
        left=0.035, right=0.975, bottom=0.14, top=0.82, wspace=0.18,
    )
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])

    # --- (a) 3-node DANSE topology & effective global weight ---
    ax0.set_xlim(0.0, 10.0)
    ax0.set_ylim(0.0, 10.0)
    ax0.axis("off")
    ax0.set_title(
        _t(lang, "(a) 3 节点本地压缩广播与有效全局权重", "(a) 3-Node Local Compression & Effective Weight"),
        fontsize=FS_TITLE, pad=6,
    )

    # Node 1 (top-center, focal receiver)
    _draw_box(
        ax0, 2.3, 6.45, 5.4, 2.95,
        _t(
            lang,
            "节点 1（本地 $M_1$ 麦 $\\mathbf{x}_1$）\n"
            "局部融合 $\\tilde{\\mathbf{x}}_1=[\\mathbf{x}_1^\\top, z_2, z_3]^\\top$\n"
            "输出 $\\hat{d}_1=\\mathbf{h}_1^H\\tilde{\\mathbf{x}}_1=(\\mathbf{T}_1\\mathbf{h}_1)^H\\mathbf{x}$",
            "Node 1 (local $M_1$ mics $\\mathbf{x}_1$)\n"
            "Fuses $\\tilde{\\mathbf{x}}_1=[\\mathbf{x}_1^\\top, z_2, z_3]^\\top$\n"
            "Out $\\hat{d}_1=\\mathbf{h}_1^H\\tilde{\\mathbf{x}}_1=(\\mathbf{T}_1\\mathbf{h}_1)^H\\mathbf{x}$",
        ),
        fc=TINT_GREEN, ec=GREEN, fontsize=8.0, fontweight="semibold", rounding=0.14,
    )

    # Node 2 (bottom-left)
    _draw_box(
        ax0, 0.25, 2.15, 4.15, 2.55,
        _t(
            lang,
            "节点 2（本地 $M_2$ 麦 $\\mathbf{x}_2$）\n"
            "本地压缩 $M_2 \\to 1$ 路\n"
            "广播标量 $z_2 = \\mathbf{f}_2^H \\mathbf{x}_2$",
            "Node 2 (local $M_2$ mics $\\mathbf{x}_2$)\n"
            "Compresses $M_2 \\to 1$ ch\n"
            "Broadcasts $z_2 = \\mathbf{f}_2^H \\mathbf{x}_2$",
        ),
        fc=TINT_BLUE, ec=BLUE, fontsize=7.9, rounding=0.14,
    )

    # Node 3 (bottom-right)
    _draw_box(
        ax0, 5.6, 2.15, 4.15, 2.55,
        _t(
            lang,
            "节点 3（本地 $M_3$ 麦 $\\mathbf{x}_3$）\n"
            "本地压缩 $M_3 \\to 1$ 路\n"
            "广播标量 $z_3 = \\mathbf{f}_3^H \\mathbf{x}_3$",
            "Node 3 (local $M_3$ mics $\\mathbf{x}_3$)\n"
            "Compresses $M_3 \\to 1$ ch\n"
            "Broadcasts $z_3 = \\mathbf{f}_3^H \\mathbf{x}_3$",
        ),
        fc=TINT_PURPLE, ec=PURPLE, fontsize=7.9, rounding=0.14,
    )

    # Broadcast arrows
    _draw_arrow(ax0, (2.55, 4.75), (3.85, 6.40), color=BLUE, lw=1.7)
    _draw_arrow(ax0, (7.45, 4.75), (6.15, 6.40), color=PURPLE, lw=1.7)
    _draw_arrow(ax0, (4.45, 3.45), (5.55, 3.45), color=MUTED, lw=1.2, ls="--")
    _draw_arrow(ax0, (5.55, 3.15), (4.45, 3.15), color=MUTED, lw=1.2, ls="--")

    ax0.text(2.45, 5.75, r"$z_2$ (1 ch)", fontsize=8.2, color=BLUE, fontweight="semibold", ha="center")
    ax0.text(7.55, 5.75, r"$z_3$ (1 ch)", fontsize=8.2, color=PURPLE, fontweight="semibold", ha="center")
    ax0.text(5.0, 3.82, _t(lang, "互发 1 路", "1-ch link"), fontsize=7.4, color=MUTED, ha="center")

    # Bottom equivalence bar
    _draw_box(
        ax0, 0.25, 0.2, 9.5, 1.38,
        _t(
            lang,
            r"等效全局权重分解：$\mathbf{w}_{1,\mathrm{eff}}=\mathbf{T}_1\mathbf{h}_1 = [\mathbf{h}_{11}^\top,\; g_{12}\mathbf{f}_2^\top,\; g_{13}\mathbf{f}_3^\top]^\top$",
            r"Effective global weight: $\mathbf{w}_{1,\mathrm{eff}}=\mathbf{T}_1\mathbf{h}_1 = [\mathbf{h}_{11}^\top,\; g_{12}\mathbf{f}_2^\top,\; g_{13}\mathbf{f}_3^\top]^\top$",
        ),
        fc=TINT_NEUTRAL, ec=CHARCOAL, fontsize=8.0, fontweight="semibold", rounding=0.10,
    )

    # --- (b) Total network broadcast channels: Centralized vs DANSE ---
    m_per_node = np.array([2, 4, 6, 8, 10, 12])
    u_nodes = 3
    ch_central = u_nodes * m_per_node          # All nodes transmit all M_u raw mics
    ch_danse_q1 = np.full_like(m_per_node, u_nodes * 1)  # Each node broadcasts 1 scalar stream
    ch_danse_q2 = np.full_like(m_per_node, u_nodes * 2)  # Each node broadcasts 2 streams

    ax1.plot(m_per_node, ch_central, color=RED, ls="--", marker="s", ms=6.0, lw=2.1,
             label=_t(lang, "集中式全通道传输 ($U M_u$)", "Centralized raw ($U M_u$)"))
    ax1.plot(m_per_node, ch_danse_q2, color=AMBER, ls="-.", marker="^", ms=6.0, lw=1.9,
             label=_t(lang, "DANSE 广播 ($Q=2$ 路/节点)", "DANSE ($Q=2$ ch/node)"))
    ax1.plot(m_per_node, ch_danse_q1, color=GREEN, ls="-", marker="o", ms=6.5, lw=2.3,
             label=_t(lang, "DANSE 单路广播 ($Q=1$)", "DANSE scalar ($Q=1$)"))

    ax1.fill_between(m_per_node, ch_danse_q1, ch_central, color=GREEN, alpha=0.10)

    add_callout_box(
        ax1,
        _t(lang, "$M_u=8$ 时仅发 3 路\n通信带宽直降 87.5%", "At $M_u=8$: 3 vs. 24 ch\n87.5% bandwidth saved"),
        xy=(8.0, 23.4),
        xytext=(8.6, 13.5),
        color=GREEN,
        fontsize=7.9,
        rad=0.14,
        ha="center",
    )

    ax1.set_xticks(m_per_node)
    ax1.set_xlim(1.5, 12.6)
    ax1.set_ylim(0.0, 40.5)
    ax1.set_xlabel(_t(lang, "每节点本地麦克风数 $M_u$（共 $U=3$ 节点）", "Mics per node $M_u$ ($U=3$ nodes)"))
    ax1.set_ylabel(_t(lang, "全网每帧无线广播总路数", "Total broadcast channels / frame"))
    ax1.set_title(_t(lang, "(b) 全网无线通信带宽开销对比", "(b) Network Broadcast Bandwidth Cost"), fontsize=FS_TITLE)
    ax1.legend(loc="upper left", fontsize=7.7, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式协同增强（DANSE）：节点压缩广播拓扑与带宽节省",
            "Distributed Enhancement (DANSE): Compression Topology & Bandwidth Savings",
        ),
        y=0.96,
    )
    return fig


# ===========================================================================
# fig168: Distributed compression dimension boundary (white vs Q-interferers)
# ===========================================================================
def fig168_distributed_dim_boundary(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    apply_book_style(lang)

    # Exact 2-node, 4 mics per node (M=8 total) complex array steering
    M_u = 4
    M = 2 * M_u
    rng = np.random.default_rng(168)
    # Two separated 4-mic subarrays
    pos1 = np.column_stack([np.arange(M_u) * 0.04, np.zeros(M_u)])
    pos2 = np.column_stack([np.arange(M_u) * 0.04 + 0.60, np.full(M_u, 0.25)])
    pos = np.vstack([pos1, pos2])

    def steer(deg: float, f_hz: float = 2000.0) -> np.ndarray:
        th = math.radians(deg)
        u = np.array([math.cos(th), math.sin(th)])
        return np.exp(-2j * np.pi * f_hz / 343.0 * (pos @ u))

    a_s = steer(25.0)
    a_i1 = steer(-35.0)
    a_i2 = steer(72.0)

    def mwf_out_sinr_db(R_ss: np.ndarray, R_nn: np.ndarray, T_mat: np.ndarray) -> float:
        R_xx = R_ss + R_nn
        R_tilde = T_mat.conj().T @ R_xx @ T_mat
        r_tilde = T_mat.conj().T @ (R_ss[:, 0])
        h = np.linalg.solve(R_tilde, r_tilde)
        w_eff = T_mat @ h
        p_sig = float(np.real(w_eff.conj().T @ R_ss @ w_eff))
        p_noi = float(np.real(w_eff.conj().T @ R_nn @ w_eff))
        return 10.0 * math.log10(max(p_sig, 1e-15) / max(p_noi, 1e-15))

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(9.4, 4.5))
    fig.subplots_adjust(left=0.075, right=0.98, bottom=0.145, top=0.82, wspace=0.27)

    # --- (a) Uncorrelated white sensor noise: Q=1 scalar broadcast is lossless ---
    snr_in_db = np.linspace(-5.0, 20.0, 11)
    sinr_cent = []
    sinr_danse1 = []
    sinr_local = []

    T_cent = np.eye(M, dtype=complex)
    T_loc = np.vstack([np.eye(M_u, dtype=complex), np.zeros((M_u, M_u), dtype=complex)])
    # Node 2 matched scalar compressor f_2 = a_{s,2}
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
             label=_t(lang, "集中式全网 8 麦 MWF", "Centralized 8-mic MWF"))
    ax0.plot(snr_in_db, sinr_danse1, color=GREEN, ls="--", marker="o", ms=5.8, lw=1.8,
             markerfacecolor="#FFFFFF", markeredgewidth=1.4,
             label=_t(lang, "DANSE 单路压缩（$Q=1$，重合）", "DANSE 1-ch ($Q=1$, exact match)"))
    ax0.plot(snr_in_db, sinr_local, color=MUTED, ls="-.", marker="s", ms=4.8, lw=1.7,
             label=_t(lang, "仅用本地 4 麦 MWF", "Local-only 4-mic MWF"))

    add_callout_box(
        ax0,
        _t(lang, "完全无损重合\n误差 = 0.00 dB", "Exact lossless match\nGap = 0.00 dB"),
        xy=(10.0, sinr_cent[6]),
        xytext=(0.5, 25.0),
        color=GREEN,
        fontsize=8.2,
        rad=-0.12,
        ha="left",
    )

    ax0.set_xlim(-5.5, 20.5)
    ax0.set_ylim(-1.0, 31.5)
    ax0.set_xlabel(_t(lang, "单麦输入 SNR (dB)", "Input per-mic SNR (dB)"))
    ax0.set_ylabel(_t(lang, "输出 SINR (dB)", "Output SINR (dB)"))
    ax0.set_title(_t(lang, "(a) 不相关白噪声：单路标量压缩无损等价", "(a) Uncorrelated White Noise: 1-ch Lossless"), fontsize=FS_TITLE)
    ax0.legend(loc="lower right", fontsize=7.6, framealpha=0.95)
    ax0.grid(True, ls="--", alpha=0.45)

    # --- (b) K_int=2 strong spatially correlated interferers (fixed non-adaptive basis):
    #         need Q = 1 + K_int = 3 broadcast streams ---
    # Node 1 (1 mic near target) + Node 2 (4-mic half-wavelength ULA near 2 strong interferers)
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
                label=_t(lang, f"集中式最优上限 ({opt_sinr:.1f} dB)", f"Centralized opt. ({opt_sinr:.1f} dB)"))
    ax1.plot(dims, sinr_by_dim, color=RED, ls="-", marker="D", ms=7.0, lw=2.3,
             markerfacecolor="#FFFFFF", markeredgewidth=1.6,
             label=_t(lang, "固定子空间基广播（非自适应）", "Fixed-basis TX (non-adaptive)"))
    # Highlight the recovery knee Q = 1 + K_int = 3
    ax1.scatter([3], [sinr_by_dim[2]], s=95, color=GREEN, edgecolor=INK, lw=1.0, zorder=6)

    for d_i, val in zip(dims, sinr_by_dim):
        if d_i == 3:
            ax1.text(d_i + 0.10, val - 0.78, f"{val:.1f} dB", ha="center", va="top",
                     fontsize=8.2, fontweight="semibold", color=GREEN)
        elif d_i == 2:
            ax1.text(d_i - 0.10, val + 0.62, f"{val:.1f} dB", ha="center", va="bottom",
                     fontsize=8.2, fontweight="semibold", color=INK)
        else:
            ax1.text(d_i, val + 0.55, f"{val:.1f} dB", ha="center", va="bottom",
                     fontsize=8.2, fontweight="semibold", color=INK)

    ax1.text(
        0.78, 14.35,
        _t(lang, "固定子空间基（非自适应）：\n增至 $Q=1+K_{\\mathrm{int}}=3$ 路\n覆盖目标+2干扰，恢复最优",
           "Fixed subspace basis (non-adaptive):\n$Q=1+K_{\\mathrm{int}}=3$ spans target\n+ 2 interferers, restores opt."),
        ha="left", va="center", fontsize=7.5, color=INK,
        bbox=dict(boxstyle="round,pad=0.34,rounding_size=0.16", fc=TINT_GREEN, ec=GREEN, lw=1.05),
        zorder=7,
    )
    arrow_start_x = 2.28 if lang == "zh" else 2.54
    _draw_arrow(ax1, (arrow_start_x, 13.55), (2.94, sinr_by_dim[2] + 0.35), color=GREEN, lw=1.35, rad=-0.14, zorder=7)

    ax1.set_xticks(dims)
    ax1.set_xticklabels([
        _t(lang, "1\n(仅目标)", "1\n(target)"),
        _t(lang, "2\n(+1干扰)", "2\n(+1 int.)"),
        _t(lang, "$3=1+K_{\\mathrm{int}}$\n(全覆盖)", "$3=1+K_{\\mathrm{int}}$\n(full)"),
        _t(lang, "4\n(全通道)", "4\n(raw)"),
    ], fontsize=8.2)
    ax1.set_xlim(0.65, 4.42)
    ax1.set_ylim(2.2, 16.5)
    ax1.set_xlabel(_t(lang, "远端广播路数 $Q$（$K_{\\mathrm{int}}=2$ 个强相关干扰）", "Remote broadcast streams $Q$ ($K_{\\mathrm{int}}=2$ interferers)"))
    ax1.set_ylabel(_t(lang, "输出 SINR (dB)", "Output SINR (dB)"))
    ax1.set_title(_t(lang, "(b) 固定子空间基（非自适应）：强相关干扰", "(b) Fixed Subspace Basis (Non-Adaptive)"), fontsize=FS_TITLE)
    ax1.legend(loc="lower right", fontsize=7.6, framealpha=0.95)
    ax1.grid(True, ls="--", alpha=0.45)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式音频压缩的维数边界：白噪声无损等价与强相关干扰受限",
            "Distributed Compression Dimension Boundary: White Noise vs. Correlated Interferers",
        ),
        y=0.96,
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
                issues = check_figure_text_collisions(fig)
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
        print("\n[FAIL] Text collision / out-of-bounds issues:")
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
        print("\n[PASS] 0 text collisions, 0 out-of-bounds, 0 English CJK/full-width residuals.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
