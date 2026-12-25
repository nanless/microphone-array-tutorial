# -*- coding: utf-8 -*-
"""Phase 3 native bilingual pedagogical figures — Part 4 (fig169..fig180).

Twelve high-clarity, publication-grade bilingual figures covering Ch 13, Ch 14,
Ch 15, and Appendices A, B, C:
  1. fig169_danse_update_convergence.png      (Ch 13: DANSE update protocols)
  2. fig170_wasn_topology_comm_latency.png    (Ch 13: WASN topologies & latency)
  3. fig171_tetrahedron_foa_open_rigid_eq.png (Ch 14: FOA tetrahedron & EQ)
  4. fig172_ambisonic_head_tracking_rt.png    (Ch 14: Head-tracking R^T vs R)
  5. fig173_wearable_bsm_phase_collapse.png   (Ch 14: BSM-LS collapse vs MagLS)
  6. fig174_binaural_mvdr_collapse_beta.png   (Ch 14: BMVDR collapse & beta mix)
  7. fig175_tse_concat_film_crossattn.png     (Ch 15: Concat / FiLM / Cross-Attn)
  8. fig176_der_overlap_eend_attractors.png   (Ch 15: DER overlap & EEND-EDA)
  9. fig177_stft_tensor_numpy_traps.png       (App A: STFT tensor & NumPy traps)
 10. fig178_upstream_first_troubleshooting.png(App B: 6-stage upstream-first tree)
 11. fig179_matrix_products_schur.png         (App C: Matrix products & Schur)
 12. fig180_is_div_heavy_tail_hungarian.png   (App C: IS / Heavy-tail / PF / Assign)
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path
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
import numpy as np

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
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
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        set_clean_suptitle,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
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
        add_callout_box,
        add_panel_label,
        add_step_badge,
        apply_book_style,
        set_clean_suptitle,
    )


# ---------------------------------------------------------------------------
# Shared lightweight bilingual & schematic drawing helpers
# ---------------------------------------------------------------------------
def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _card(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str = AXES_BG,
    ec: str = BORDER,
    lw: float = 1.15,
    radius: float = 0.025,
    ls: str = "-",
    alpha: float = 1.0,
    zorder: int = 2,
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
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = INK,
    lw: float = 1.35,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    ms: float = 11.0,
    shrink_a: float = 2.0,
    shrink_b: float = 2.0,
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
        shrinkA=shrink_a,
        shrinkB=shrink_b,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _style_axis(ax: plt.Axes) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)
    ax.grid(True, linestyle="--", linewidth=0.65, color=GRID, alpha=0.85)


# ===========================================================================
# 1. fig169_danse_update_convergence.png
# ===========================================================================
def build_fig169_danse_update_convergence(lang: str = "zh") -> matplotlib.figure.Figure:
    """Four distributed DANSE update protocols: excess MSE convergence comparison."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.2, 4.55))
    gs = GridSpec(1, 2, width_ratios=[1.48, 1.0], wspace=0.14)
    ax_plot = fig.add_subplot(gs[0, 0])
    ax_card = fig.add_subplot(gs[0, 1])

    # 3-node coupled SPD system where simultaneous Jacobi (rho > 1) diverges
    # R = [[1, c, c], [c, 1, c], [c, c, 1]] with c = 0.62 -> eigenvalues (2.24, 0.38, 0.38) > 0
    # Jacobi iteration matrix B = -D^-1(L+U) has eigenvalues (-1.24, +0.62, +0.62) -> |lambda_max|=1.24 > 1
    c = 0.62
    R = np.array([[1.0, c, c], [c, 1.0, c], [c, c, 1.0]], dtype=float)
    r_xs = np.array([1.2, 0.85, 0.55], dtype=float)
    w_star = np.linalg.solve(R, r_xs)
    J_star = 2.0 - float(w_star @ R @ w_star)

    def excess_mse(w: np.ndarray) -> float:
        diff = w - w_star
        return max(float(diff @ R @ diff), 1e-12)

    n_rounds = 24
    rounds = np.arange(n_rounds + 1)
    w0 = np.array([0.05, 0.05, 0.05], dtype=float)

    # 1. Sequential DANSE (exact block coordinate descent / Gauss-Seidel)
    w_seq = w0.copy()
    err_seq = [excess_mse(w_seq)]
    for _ in range(n_rounds):
        for u in range(3):
            other = sum(R[u, v] * w_seq[v] for v in range(3) if v != u)
            w_seq[u] = (r_xs[u] - other) / R[u, u]
        err_seq.append(excess_mse(w_seq))

    # 2. Simultaneous Jacobi DANSE (alpha=1 -> overshoot & oscillation divergence)
    w_jac = w0.copy()
    err_jac = [excess_mse(w_jac)]
    for _ in range(n_rounds):
        w_new = np.zeros(3)
        for u in range(3):
            other = sum(R[u, v] * w_jac[v] for v in range(3) if v != u)
            w_new[u] = (r_xs[u] - other) / R[u, u]
        w_jac = w_new
        err_jac.append(excess_mse(w_jac))

    # 3. Relaxed / damped simultaneous rS-DANSE+ (step alpha = 0.42)
    w_rel = w0.copy()
    err_rel = [excess_mse(w_rel)]
    for k in range(n_rounds):
        alpha = 0.44 / (1.0 + 0.015 * k)
        w_new = np.zeros(3)
        for u in range(3):
            other = sum(R[u, v] * w_rel[v] for v in range(3) if v != u)
            w_new[u] = (r_xs[u] - other) / R[u, u]
        w_rel = (1.0 - alpha) * w_rel + alpha * w_new
        err_rel.append(excess_mse(w_rel))

    # 4. Asynchronous rA-DANSE+ (deterministic staggered schedule with damping)
    rng = np.random.default_rng(1310)
    w_asy = w0.copy()
    err_asy = [excess_mse(w_asy)]
    for k in range(n_rounds):
        # 1 or 2 nodes wake up asynchronously each round
        active = rng.choice(3, size=2 if (k % 3 != 0) else 1, replace=False)
        w_next = w_asy.copy()
        alpha = 0.50 / (1.0 + 0.02 * k)
        for u in active:
            other = sum(R[u, v] * w_asy[v] for v in range(3) if v != u)
            w_loc = (r_xs[u] - other) / R[u, u]
            w_next[u] = (1.0 - alpha) * w_asy[u] + alpha * w_loc
        w_asy = w_next
        err_asy.append(excess_mse(w_asy))

    _style_axis(ax_plot)
    ax_plot.set_yscale("log")
    ax_plot.plot(
        rounds,
        err_seq,
        color=BLUE,
        ls="-",
        marker="o",
        markersize=4.2,
        markevery=3,
        lw=2.0,
        label=_t(lang, "顺序轮询（Sequential）", "Sequential (round-robin)"),
    )
    ax_plot.plot(
        rounds,
        err_jac,
        color=RED,
        ls="--",
        marker="s",
        markersize=4.2,
        markevery=3,
        lw=1.9,
        label=_t(lang, "同时更新（Jacobi, α=1）", "Simultaneous Jacobi (α=1)"),
    )
    ax_plot.plot(
        rounds,
        err_rel,
        color=GREEN,
        ls="-.",
        marker="^",
        markersize=4.6,
        markevery=3,
        lw=1.9,
        label=_t(lang, "松弛阻尼（rS-DANSE+）", "Relaxed damped (rS-DANSE+)"),
    )
    ax_plot.plot(
        rounds,
        err_asy,
        color=AMBER,
        ls=":",
        marker="D",
        markersize=4.0,
        markevery=3,
        lw=2.0,
        label=_t(lang, "异步更新（rA-DANSE+）", "Asynchronous (rA-DANSE+)"),
    )

    ax_plot.axhline(1e-6, color=MUTED, ls=":", lw=0.9, alpha=0.8)
    ax_plot.text(
        23.5,
        2.2e-6,
        _t(lang, "集中式最优基准区", "Centralized optimum"),
        fontsize=8.4,
        color=MUTED,
        va="bottom",
        ha="right",
    )

    add_callout_box(
        ax_plot,
        _t(lang, "双向同时切换\n过冲振荡发散", "Simultaneous switch\novershoots & diverges"),
        xy=(14, err_jac[14]),
        xytext=(3.2, 2.2e2),
        color=RED,
        fontsize=8.6,
        rad=-0.16,
    )
    add_callout_box(
        ax_plot,
        _t(lang, "单调逼近全局最优", "Monotone descent\nto global optimum"),
        xy=(6, err_seq[6]),
        xytext=(12.2, 2.6e-4),
        color=BLUE,
        fontsize=8.6,
        rad=0.16,
    )

    ax_plot.set_xlim(-0.5, n_rounds + 0.5)
    ax_plot.set_ylim(2e-8, 3e4)
    ax_plot.set_xlabel(_t(lang, "全局迭代轮次 i", "Global iteration round i"))
    ax_plot.set_ylabel(_t(lang, "超额均方误差  J(w) - J*", "Excess MSE  J(w) - J*"))
    ax_plot.legend(loc="lower left", frameon=True, fontsize=8.5, borderpad=0.4)
    add_panel_label(ax_plot, "(a)")

    # Panel (b): Protocol mechanism comparison cards
    ax_card.axis("off")
    ax_card.set_xlim(0.0, 1.0)
    ax_card.set_ylim(0.0, 1.0)
    add_panel_label(ax_card, "(b)")

    cards = [
        (
            "01",
            BLUE,
            TINT_BLUE,
            _t(lang, "顺序轮询（Sequential）", "Sequential (Token)"),
            _t(
                lang,
                "每次仅 1 节点更新；严格单调不增\n无震荡风险，但节点多时收敛轮转慢",
                "1 active node/step; strictly monotone\nNo oscillation, slower sweep for large U",
            ),
        ),
        (
            "02",
            RED,
            TINT_RED,
            _t(lang, "同时更新（Simultaneous）", "Simultaneous (Jacobi)"),
            _t(
                lang,
                "全网并行求解但远端输入同步跳变\n强耦合时谱半径 >1，易过冲发散",
                "All nodes switch together; stale inputs\nStrong coupling (>1 spectral radius) diverges",
            ),
        ),
        (
            "03",
            GREEN,
            TINT_GREEN,
            _t(lang, "基底对齐松弛（rS-DANSE+）", "Relaxed Basis-Aligned"),
            _t(
                lang,
                "先对齐子空间再按 $\\alpha_i$ 凸混合\n需 $\\alpha_i\\to 0$ 且 $\\sum\\alpha_i=\\infty$，防反相抵消",
                "Align subspace first, then damp by $\\alpha_i$\nNeeds $\\alpha_i\\to 0$ & $\\sum\\alpha_i=\\infty$; avoids cancel",
            ),
        ),
        (
            "04",
            AMBER,
            TINT_AMBER,
            _t(lang, "异步更新（rA-DANSE+）", "Asynchronous Update"),
            _t(
                lang,
                "允许参数错峰更新，但样本时钟须同步\n过稀疏更新易致步长和有限而停滞",
                "Staggered weight updates; sync audio clock\nToo sparse updates stall if $\\sum\\alpha_i < \\infty$",
            ),
        ),
    ]

    top_y = 0.96
    card_h = 0.215
    gap = 0.032
    for idx, (num, col, tint, title, body) in enumerate(cards):
        y0 = top_y - (idx + 1) * card_h - idx * gap
        _card(ax_card, 0.02, y0, 0.96, card_h, fc=tint, ec=col, lw=1.15, radius=0.025)
        add_step_badge(ax_card, 0.10, y0 + card_h * 0.72, num, color=col, fontsize=8.3)
        ax_card.text(
            0.19,
            y0 + card_h * 0.72,
            title,
            fontsize=9.3,
            fontweight="semibold",
            color=col,
            va="center",
            ha="left",
        )
        ax_card.text(
            0.06,
            y0 + card_h * 0.29,
            body,
            fontsize=8.3,
            color=INK,
            va="center",
            ha="left",
            linespacing=1.25,
        )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式 DANSE 四种更新协议的收敛行为与稳定性条件",
            "Convergence & Stability of Four Distributed DANSE Update Protocols",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.085, right=0.985, top=0.87, bottom=0.125)
    return fig


# ===========================================================================
# 2. fig170_wasn_topology_comm_latency.png
# ===========================================================================
def build_fig170_wasn_topology_comm_latency(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three WASN topologies: fully connected, star, and tree TI-DANSE."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.3, 4.75))
    gs = GridSpec(2, 3, height_ratios=[1.55, 1.0], wspace=0.12, hspace=0.08)

    # Node coordinates for U=6 nodes (lifted slightly to leave clean bottom margin)
    angles = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, 6, endpoint=False)
    hex_pts = [(0.50 + 0.32 * np.cos(a), 0.54 + 0.32 * np.sin(a)) for a in angles]

    # --- Panel (a): Fully connected ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)
    for i in range(6):
        for j in range(i + 1, 6):
            p1, p2 = hex_pts[i], hex_pts[j]
            is_u1 = i == 0
            ax_a.plot(
                [p1[0], p2[0]],
                [p1[1], p2[1]],
                color=BLUE if is_u1 else BORDER,
                lw=1.45 if is_u1 else 0.9,
                alpha=0.9 if is_u1 else 0.65,
                zorder=2,
            )
    for idx, (px, py) in enumerate(hex_pts):
        fc = BLUE if idx == 0 else TINT_BLUE
        tc = "#FFFFFF" if idx == 0 else BLUE
        ax_a.add_patch(Circle((px, py), 0.078, fc=fc, ec=BLUE, lw=1.35, zorder=4))
        ax_a.text(
            px,
            py,
            f"$u_{idx + 1}$",
            fontsize=8.8,
            fontweight="semibold",
            color=tc,
            ha="center",
            va="center",
            zorder=5,
        )
    ax_a.text(
        0.50,
        0.075,
        _t(lang, "所有节点两两直连广播", "All-to-all direct broadcast"),
        fontsize=8.4,
        color=MUTED,
        ha="center",
        va="center",
    )
    add_panel_label(
        ax_a,
        _t(lang, "(a) 全连接完全图", "(a) Fully Connected"),
        x=0.02,
        y=0.99,
        fontsize=10.4,
    )

    # --- Panel (b): Star / Fusion Center ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    _card(ax_b, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)
    center = (0.50, 0.52)
    outer_ang = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, 5, endpoint=False)
    outer_pts = [(0.50 + 0.35 * np.cos(a), 0.52 + 0.33 * np.sin(a)) for a in outer_ang]
    for px, py in outer_pts:
        _arrow(
            ax_b,
            (px, py),
            center,
            color=AMBER,
            lw=1.35,
            style="<|-|>",
            ms=9.5,
            shrink_a=12,
            shrink_b=15,
            zorder=3,
        )
    # Central bottleneck node
    ax_b.add_patch(Circle(center, 0.11, fc=TINT_RED, ec=RED, lw=1.8, zorder=4))
    ax_b.text(
        center[0],
        center[1],
        _t(lang, "中心\nFC", "Fusion\nFC"),
        fontsize=8.4,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        zorder=5,
    )
    for idx, (px, py) in enumerate(outer_pts, start=1):
        ax_b.add_patch(Circle((px, py), 0.072, fc=TINT_AMBER, ec=AMBER, lw=1.3, zorder=4))
        ax_b.text(
            px,
            py,
            f"$u_{idx}$",
            fontsize=8.6,
            fontweight="semibold",
            color=INK,
            ha="center",
            va="center",
            zorder=5,
        )
    ax_b.text(
        0.50,
        0.075,
        _t(lang, "中心负载集中 · 单点瓶颈", "Central load & single bottleneck"),
        fontsize=8.4,
        color=RED,
        ha="center",
        va="center",
    )
    add_panel_label(
        ax_b,
        _t(lang, "(b) 星形中心汇聚", "(b) Star / Fusion Center"),
        x=0.02,
        y=0.99,
        fontsize=10.4,
    )

    # --- Panel (c): Tree TI-DANSE ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(0.0, 1.0)
    ax_c.set_ylim(0.0, 1.0)
    _card(ax_c, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)
    tree_pos = {
        "r": (0.50, 0.80),
        "m1": (0.27, 0.52),
        "m2": (0.73, 0.52),
        "l1": (0.14, 0.24),
        "l2": (0.40, 0.24),
        "l3": (0.73, 0.24),
    }
    edges = [("l1", "m1"), ("l2", "m1"), ("l3", "m2"), ("m1", "r"), ("m2", "r")]
    for ch, pa in edges:
        p_ch, p_pa = tree_pos[ch], tree_pos[pa]
        # Up-cast (sum) solid blue, Down-cast (broadcast) dashed green
        _arrow(
            ax_c,
            p_ch,
            p_pa,
            color=BLUE,
            lw=1.35,
            rad=0.14,
            ms=9.5,
            shrink_a=12,
            shrink_b=12,
            zorder=3,
        )
        _arrow(
            ax_c,
            p_pa,
            p_ch,
            color=GREEN,
            lw=1.25,
            ls="--",
            rad=0.14,
            ms=9.0,
            shrink_a=12,
            shrink_b=12,
            zorder=3,
        )
    node_labels = {"r": "$u_1$", "m1": "$u_2$", "m2": "$u_3$", "l1": "$u_4$", "l2": "$u_5$", "l3": "$u_6$"}
    for key, (px, py) in tree_pos.items():
        is_root = key == "r"
        ax_c.add_patch(
            Circle(
                (px, py),
                0.075,
                fc=GREEN if is_root else TINT_GREEN,
                ec=GREEN,
                lw=1.35,
                zorder=4,
            )
        )
        ax_c.text(
            px,
            py,
            node_labels[key],
            fontsize=8.6,
            fontweight="semibold",
            color="#FFFFFF" if is_root else GREEN,
            ha="center",
            va="center",
            zorder=5,
        )
    ax_c.text(
        0.50,
        0.075,
        _t(lang, "实线累加 $\\sum z_v$ · 虚线回传减 $z_u$", "Solid: up-cast $\\sum z_v$ | Dashed: down-cast"),
        fontsize=8.0,
        color=GREEN,
        ha="center",
        va="center",
    )
    add_panel_label(
        ax_c,
        _t(lang, "(c) 树形 TI-DANSE", "(c) Tree TI-DANSE"),
        x=0.02,
        y=0.99,
        fontsize=10.4,
    )

    # --- Bottom row: Metrics comparison cards ---
    metric_specs = [
        (
            BLUE,
            TINT_BLUE,
            _t(lang, "全连接通信与延迟", "Fully Connected Metrics"),
            [
                (_t(lang, "链路总数：", "Total links: "), r"$O(U^2) = U(U-1)/2$"),
                (_t(lang, "传输跳数：", "Hop count: "), _t(lang, "1 跳（最低延迟）", "1 hop (lowest latency)")),
                (_t(lang, "局部维数：", "Local dim: "), r"$M_u + (U-1)Q$"),
                (_t(lang, "主要短板：", "Bottleneck: "), _t(lang, "节点数大时带宽暴涨", "Bandwidth explodes with U")),
            ],
        ),
        (
            AMBER,
            TINT_AMBER,
            _t(lang, "星形中心通信与延迟", "Star Topology Metrics"),
            [
                (_t(lang, "链路总数：", "Total links: "), r"$O(U) = U - 1$"),
                (_t(lang, "传输跳数：", "Hop count: "), _t(lang, "2 跳（经中心中转）", "2 hops (via hub)")),
                (_t(lang, "中心负载：", "Hub load: "), _t(lang, "聚合全部 (U-1) 路流", "Aggregates all (U-1) flows")),
                (_t(lang, "主要短板：", "Bottleneck: "), _t(lang, "单点故障与汇聚拥塞", "Single point of failure")),
            ],
        ),
        (
            GREEN,
            TINT_GREEN,
            _t(lang, "树形求和通信与延迟", "Tree TI-DANSE Metrics"),
            [
                (_t(lang, "总消息数：", "Messages: "), r"$2(U-1)$  ($O(U)$)"),
                (_t(lang, "传输跳数：", "Hop count: "), _t(lang, "多跳 2h（需帧对齐）", "Multi-hop 2h (frame sync)")),
                (_t(lang, "局部维数：", "Local dim: "), r"$M_u + Q$  " + _t(lang, "（恒定）", "(constant)")),
                (_t(lang, "核心机制：", "Key trick: "), _t(lang, r"发送逆归一化 $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$", r"Send norm $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$")),
            ],
        ),
    ]

    for col_idx, (col, tint, heading, rows) in enumerate(metric_specs):
        ax_m = fig.add_subplot(gs[1, col_idx])
        ax_m.axis("off")
        ax_m.set_xlim(0.0, 1.0)
        ax_m.set_ylim(0.0, 1.0)
        _card(ax_m, 0.02, 0.03, 0.96, 0.94, fc=tint, ec=col, lw=1.15, radius=0.03)
        ax_m.text(
            0.07,
            0.84,
            heading,
            fontsize=9.2,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
        )
        ax_m.plot([0.06, 0.94], [0.73, 0.73], color=col, lw=0.7, alpha=0.45)
        y_positions = [0.60, 0.44, 0.28, 0.13]
        for (k_txt, v_txt), yp in zip(rows, y_positions):
            ax_m.text(
                0.07,
                yp,
                f"{k_txt}{v_txt}",
                fontsize=8.2,
                color=INK,
                ha="left",
                va="center",
            )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "无线声学传感器网络（WASN）三种拓扑的带宽、跳数与局部维数对照",
            "WASN Topologies: Bandwidth, Hop Latency, and Local Covariance Dimension",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.97, top=0.875, bottom=0.03)
    return fig


# ===========================================================================
# 3. fig171_tetrahedron_foa_open_rigid_eq.png
# ===========================================================================
def build_fig171_tetrahedron_foa_open_rigid_eq(lang: str = "zh") -> matplotlib.figure.Figure:
    """Tetrahedral A->B-format geometry & open vs rigid sphere radial EQ."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.3, 4.6))
    gs = GridSpec(1, 2, width_ratios=[0.95, 1.30], wspace=0.18)
    ax_geo = fig.add_subplot(gs[0, 0])
    ax_eq = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Isometric cube + alternating-corner regular tetrahedron ---
    ax_geo.axis("off")
    ax_geo.set_xlim(-1.45, 1.52)
    ax_geo.set_ylim(-1.62, 1.52)
    ax_geo.set_aspect("equal")

    # Clean isometric projection of 3D point (x, y, z)
    def proj(x: float, y: float, z: float) -> tuple[float, float]:
        # x forward-left, y left-up, z up -> standard crisp iso
        u = 0.78 * x - 0.72 * y
        v = -0.34 * x - 0.34 * y + 0.86 * z
        return (u * 0.74, v * 0.74 + 0.08)

    # Cube edges
    cube_verts = [
        (sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)
    ]
    for v1 in cube_verts:
        for v2 in cube_verts:
            if sum(a != b for a, b in zip(v1, v2)) == 1 and v1 < v2:
                p1, p2 = proj(*v1), proj(*v2)
                ax_geo.plot([p1[0], p2[0]], [p1[1], p2[1]], color=BORDER, ls="--", lw=1.0, zorder=1)

    # 4 alternating corners (regular tetrahedron): FLU, FRD, BLD, BRU
    tet = [
        ("FLU", (1, 1, 1), "(+,+,+)", BLUE, (0.12, 0.10)),
        ("FRD", (1, -1, -1), "(+,-,-)", GREEN, (0.14, -0.06)),
        ("BLD", (-1, 1, -1), "(-,+,-)", AMBER, (-0.14, -0.08)),
        ("BRU", (-1, -1, 1), "(-,-,+)", PURPLE, (0.14, 0.02)),
    ]
    tet_pts = [proj(*c[1]) for c in tet]
    # Tetrahedron edges
    for i in range(4):
        for j in range(i + 1, 4):
            p1, p2 = tet_pts[i], tet_pts[j]
            ax_geo.plot([p1[0], p2[0]], [p1[1], p2[1]], color=BLUE, lw=1.8, alpha=0.85, zorder=3)

    # Origin & subtle axes
    o2 = proj(0, 0, 0)
    ax_geo.scatter([o2[0]], [o2[1]], color=CHARCOAL, s=18, zorder=4)
    for axis_vec, lbl in [((1.22, 0, 0), "+x"), ((0, 1.22, 0), "+y"), ((0, 0, 1.22), "+z")]:
        ep = proj(*axis_vec)
        _arrow(ax_geo, o2, ep, color=MUTED, lw=0.95, ms=8.5, zorder=2)
        ax_geo.text(ep[0] * 1.07, ep[1] * 1.07, lbl, fontsize=8.4, color=MUTED, ha="center", va="center")

    for (name, _, signs, col, (dx, dy)), (px, py) in zip(tet, tet_pts):
        ax_geo.scatter([px], [py], color=col, s=68, edgecolor="#FFFFFF", linewidth=1.2, zorder=6)
        ha = "left" if dx >= 0 else "right"
        ax_geo.text(
            px + dx,
            py + dy,
            f"{name}\n{signs}",
            fontsize=8.2,
            fontweight="semibold",
            color=col,
            ha=ha,
            va="center",
            linespacing=1.1,
            zorder=7,
        )

    # Compact A->B format decoding card at bottom of panel (a)
    _card(ax_geo, -1.38, -1.56, 2.80, 0.62, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.05)
    ax_geo.text(
        0.02,
        -1.08,
        _t(lang, "A-format → B-format 加减正交解耦", r"A-format $\to$ B-format Sum/Diff Matrix"),
        fontsize=8.7,
        fontweight="semibold",
        color=INK,
        ha="center",
        va="center",
    )
    ax_geo.text(
        0.02,
        -1.34,
        "W = (FLU+FRD+BLD+BRU)/4     X = (FLU+FRD-BLD-BRU)/4\n"
        "Y = (FLU-FRD+BLD-BRU)/4     Z = (FLU-FRD-BLD+BRU)/4",
        fontsize=7.7,
        color=CHARCOAL,
        ha="center",
        va="center",
        linespacing=1.35,
    )
    add_panel_label(
        ax_geo,
        _t(lang, "(a) 立方体隔角正四面体编码", "(a) Tetrahedral FOA Encoding"),
        x=0.0,
        y=1.02,
        fontsize=10.5,
    )

    # --- Panel (b): Open vs Rigid Sphere Radial Response & Tikhonov EQ ---
    kr = np.linspace(0.08, 6.2, 500)
    # Open sphere b_l^{open}(kr) = j^l * j_l(kr) -> |b_l| = |j_l(kr)|
    def sph_jn(order: int, x: np.ndarray, derivative: bool = False) -> np.ndarray:
        if order == 0:
            return (x * np.cos(x) - np.sin(x)) / (x ** 2) if derivative else np.sin(x) / x
        if order == 1:
            if derivative:
                return ((x ** 2 - 2.0) * np.sin(x) + 2.0 * x * np.cos(x)) / (x ** 3)
            return np.sin(x) / (x ** 2) - np.cos(x) / x
        raise ValueError(order)

    def sph_yn(order: int, x: np.ndarray, derivative: bool = False) -> np.ndarray:
        if order == 0:
            return (x * np.sin(x) + np.cos(x)) / (x ** 2) if derivative else -np.cos(x) / x
        if order == 1:
            if derivative:
                return ((2.0 - x ** 2) * np.cos(x) + 2.0 * x * np.sin(x)) / (x ** 3)
            return -np.cos(x) / (x ** 2) - np.sin(x) / x
        raise ValueError(order)

    b0_open = np.abs(sph_jn(0, kr))

    # Rigid sphere b_l^{rigid}(kr) = j^{l-1} / ((kr)^2 * h_l^{(2)}'(kr))
    def rigid_bl(order: int, x: np.ndarray) -> np.ndarray:
        jp = sph_jn(order, x, derivative=True)
        yp = sph_yn(order, x, derivative=True)
        h2p = jp - 1j * yp
        return (1j ** (order - 1)) / ((x ** 2) * h2p)

    b0_rigid = np.abs(rigid_bl(0, kr))
    b1_rigid = np.abs(rigid_bl(1, kr))
    b1_open = np.abs(sph_jn(1, kr))

    lam_reg = 0.05
    d1_tik = b1_rigid / (b1_rigid ** 2 + lam_reg ** 2)
    d1_inv = 1.0 / np.maximum(b1_rigid, 1e-6)

    to_db = lambda arr: 20.0 * np.log10(np.maximum(arr, 1e-5))

    _style_axis(ax_eq)
    ax_eq.plot(
        kr,
        to_db(b0_open),
        color=RED,
        ls="--",
        lw=1.85,
        label=_t(lang, r"开球零阶 $|b_0^{\mathrm{open}}|$（含零陷）", r"Open sphere $|b_0^{\mathrm{open}}|$ (nulls)"),
    )
    ax_eq.plot(
        kr,
        to_db(b0_rigid),
        color=BLUE,
        ls="-",
        lw=2.0,
        label=_t(lang, r"刚性球零阶 $|b_0^{\mathrm{rigid}}|$（消零）", r"Rigid sphere $|b_0^{\mathrm{rigid}}|$ (no null)"),
    )
    ax_eq.plot(
        kr,
        to_db(b1_rigid),
        color=PURPLE,
        ls="-.",
        lw=1.8,
        label=_t(lang, r"刚性球一阶 $|b_1^{\mathrm{rigid}}|$（+3.5 dB）", r"Rigid 1st-order $|b_1^{\mathrm{rigid}}|$"),
    )
    ax_eq.plot(
        kr,
        to_db(d1_tik),
        color=GREEN,
        ls="-",
        lw=2.0,
        label=_t(lang, r"Tikhonov 均衡 $|d_1|$ ($\lambda=0.05$)", r"Tikhonov EQ $|d_1|$ ($\lambda=0.05$)"),
    )
    ax_eq.plot(
        kr,
        np.clip(to_db(d1_inv), -40, 32),
        color=MUTED,
        ls=":",
        lw=1.4,
        label=_t(lang, r"无正则逆 $1/|b_1|$（低频噪爆）", r"Unreg. $1/|b_1|$ (noise blow-up)"),
    )

    ax_eq.axvline(np.pi, color=RED, ls=":", lw=1.0, alpha=0.75)
    add_callout_box(
        ax_eq,
        _t(lang, "κR = π 开球零陷\n刚性散射彻底消除", "κR = π open-sphere null\neliminated by rigid baffle"),
        xy=(np.pi, -31.5),
        xytext=(0.45, -28.0),
        color=RED,
        fontsize=8.3,
        rad=0.14,
    )
    add_callout_box(
        ax_eq,
        _t(lang, "均衡增益封顶\n+20 dB 防底噪放大", "EQ gain capped\nat +20 dB (low-f)"),
        xy=(0.14, to_db(d1_tik)[4]),
        xytext=(0.78, 22.8),
        color=GREEN,
        fontsize=8.3,
        rad=0.14,
    )

    ax_eq.set_xlim(0.0, 6.2)
    ax_eq.set_ylim(-38.0, 31.0)
    ax_eq.set_xticks([0, 1, 2, np.pi, 4, 5, 6])
    ax_eq.set_xticklabels(["0", "1", "2", r"$\pi$", "4", "5", "6"])
    ax_eq.set_xlabel(_t(lang, "无量纲波数半径  κR = 2πfR / c", "Dimensionless wavenumber  κR = 2πfR / c"))
    ax_eq.set_ylabel(_t(lang, "幅值 / 均衡增益 (dB)", "Response / EQ gain (dB)"))
    ax_eq.legend(loc="upper right", frameon=True, fontsize=7.9, borderpad=0.35, ncol=1)
    add_panel_label(
        ax_eq,
        _t(lang, "(b) 开球零陷 vs 刚性球消零与径向均衡", "(b) Open Null vs Rigid Sphere & EQ"),
        x=0.0,
        y=1.03,
        fontsize=10.5,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "正四面体一阶 Ambisonics 编码与球面阵列径向均衡机制",
            "Tetrahedral FOA Encoding & Open vs. Rigid Sphere Radial Equalization",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.985, top=0.86, bottom=0.13)
    return fig


# ===========================================================================
# 4. fig172_ambisonic_head_tracking_rt.png
# ===========================================================================
def build_fig172_ambisonic_head_tracking_rt(lang: str = "zh") -> matplotlib.figure.Figure:
    """Head-tracked FOA rendering: inverse rotation R^T vs buggy R."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.3, 4.55))
    gs = GridSpec(2, 3, height_ratios=[3.6, 0.72], wspace=0.12, hspace=0.10)

    def draw_head(ax: plt.Axes, cx: float, cy: float, angle_deg: float, alpha: float = 1.0, ls: str = "-", ec: str = INK, fc: str = TINT_NEUTRAL):
        """Draw top-down head centered at (cx, cy); angle_deg=0 faces +y (up)."""
        rad = math.radians(angle_deg)
        c, s = math.cos(rad), math.sin(rad)

        def rot(px: float, py: float) -> tuple[float, float]:
            return (cx + c * px - s * py, cy + s * px + c * py)

        # Head circle
        ax.add_patch(Circle((cx, cy), 0.21, fc=fc, ec=ec, lw=1.5, ls=ls, alpha=alpha, zorder=4))
        # Nose triangle facing local +y
        nose = [rot(-0.055, 0.20), rot(0.055, 0.20), rot(0.0, 0.30)]
        ax.add_patch(Polygon(nose, closed=True, fc=fc, ec=ec, lw=1.35, ls=ls, alpha=alpha, zorder=4))
        # Ears at local -x (left) and +x (right)
        for sx in (-0.22, 0.22):
            ep = rot(sx, 0.0)
            ax.add_patch(
                Ellipse(
                    ep,
                    width=0.065,
                    height=0.13,
                    angle=angle_deg,
                    fc=fc,
                    ec=ec,
                    lw=1.2,
                    ls=ls,
                    alpha=alpha,
                    zorder=3,
                )
            )
        if alpha > 0.7:
            lp = rot(-0.29, -0.02)
            rp = rot(0.29, -0.02)
            ax.text(lp[0], lp[1], "L", fontsize=8.5, fontweight="semibold", color=MUTED, ha="center", va="center", zorder=6)
            ax.text(rp[0], rp[1], "R", fontsize=8.5, fontweight="semibold", color=MUTED, ha="center", va="center", zorder=6)

    def draw_tv_source(ax: plt.Axes, sx: float, sy: float, col: str, wave_dir_deg: float, label: str):
        _card(ax, sx - 0.19, sy - 0.072, 0.38, 0.144, fc=TINT_BLUE if col == BLUE else (TINT_GREEN if col == GREEN else TINT_RED), ec=col, lw=1.45, radius=0.035, zorder=5)
        ax.text(sx, sy, label, fontsize=8.2, fontweight="semibold", color=col, ha="center", va="center", zorder=6)
        # Sound wave arcs
        for r in (0.16, 0.23):
            ax.add_patch(
                Arc(
                    (sx, sy),
                    2 * r,
                    2 * r,
                    angle=wave_dir_deg,
                    theta1=-30,
                    theta2=30,
                    color=col,
                    lw=1.3,
                    alpha=0.85,
                    zorder=4,
                )
            )

    # --- Panel (a): World frame (ground truth) ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(-1.05, 1.05)
    ax_a.set_ylim(-0.98, 1.08)
    ax_a.set_aspect("equal")
    _card(ax_a, -1.00, -0.92, 2.00, 1.94, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.06)

    # Faint world axes
    _arrow(ax_a, (0, -0.05), (0, 0.62), color=GRID, lw=1.0, ms=8, zorder=1)
    _arrow(ax_a, (0, -0.05), (-0.72, -0.05), color=GRID, lw=1.0, ms=8, zorder=1)
    ax_a.text(0.16, 0.56, "$+x_w$", fontsize=8.2, color=MUTED)
    ax_a.text(-0.76, 0.06, "$+y_w$", fontsize=8.2, color=MUTED)

    # Initial ghost head facing +x_w (up), then rotated +90 deg CCW (left)
    draw_head(ax_a, 0.0, -0.08, 0.0, alpha=0.30, ls="--", ec=MUTED, fc=TINT_NEUTRAL)
    draw_head(ax_a, 0.0, -0.08, 90.0, alpha=1.0, ls="-", ec=INK, fc=TINT_BLUE)
    draw_tv_source(ax_a, 0.0, 0.80, BLUE, -90.0, _t(lang, "电视声源", "TV Source"))

    # Turn arc from up to left (+90 deg CCW)
    _arrow(ax_a, (0.04, 0.29), (-0.36, -0.04), color=AMBER, lw=1.7, rad=0.38, ms=11, zorder=7)
    ax_a.text(
        -0.54,
        0.38,
        _t(lang, "头左转 +90°\n(右耳正对电视)", "Head yaw +90°\n(right ear faces TV)"),
        fontsize=8.3,
        fontweight="semibold",
        color=AMBER,
        ha="center",
        va="center",
        linespacing=1.2,
    )
    ax_a.text(
        0.0,
        -0.72,
        _t(lang, "物理真相：声源不动\n相对头部处于正右方", "Ground truth: source fixed\nin world $\\to$ at right ear"),
        fontsize=8.4,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_a, _t(lang, "(a) 世界坐标系（物理真相）", "(a) World Frame (Truth)"), x=0.0, y=1.02, fontsize=10.0)

    # --- Panel (b): Correct Head-Frame Rendering (R^T, -90 deg) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(-1.05, 1.05)
    ax_b.set_ylim(-0.98, 1.08)
    ax_b.set_aspect("equal")
    _card(ax_b, -1.00, -0.92, 2.00, 1.94, fc=TINT_GREEN, ec=GREEN, lw=1.25, radius=0.06)

    draw_head(ax_b, 0.0, -0.06, 0.0, alpha=1.0, ec=INK, fc=AXES_BG)
    # Ghost TV at front (+x_h), rotated -90 deg CW to right ear (-y_h)
    _card(ax_b, -0.13, 0.72, 0.26, 0.12, fc=AXES_BG, ec=MUTED, lw=1.0, ls="--", radius=0.03, alpha=0.55)
    ax_b.text(0.0, 0.78, "TV", fontsize=8.0, color=MUTED, ha="center", va="center", alpha=0.7)
    draw_tv_source(ax_b, 0.68, -0.06, GREEN, 180.0, _t(lang, "右耳声像", "At R ear"))

    _arrow(ax_b, (0.16, 0.72), (0.64, 0.14), color=GREEN, lw=1.8, rad=-0.30, ms=12, zorder=7)
    ax_b.text(
        0.65,
        0.72,
        _t(lang, "施加 $\\mathbf{R}^\\top$\n(右转 -90°)", "Apply $\\mathbf{R}^\\top$\n(-90° CW)"),
        fontsize=8.5,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
        linespacing=1.2,
    )
    ax_b.text(
        0.0,
        -0.72,
        _t(lang, "正确：声像稳稳留在右耳\n实现自然世界锁定", "Correct: sound stays at\nright ear (world-locked)"),
        fontsize=8.4,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_b, _t(lang, r"(b) 正确逆旋转：施用 $\mathbf{R}^\top$", r"(b) Correct Inverse: $\mathbf{R}^\top$"), x=0.0, y=1.02, fontsize=10.0)

    # --- Panel (c): Buggy Forward Rotation (R, +90 deg) ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(-1.05, 1.05)
    ax_c.set_ylim(-0.98, 1.08)
    ax_c.set_aspect("equal")
    _card(ax_c, -1.00, -0.92, 2.00, 1.94, fc=TINT_RED, ec=RED, lw=1.25, radius=0.06)

    draw_head(ax_c, 0.0, -0.06, 0.0, alpha=1.0, ec=INK, fc=AXES_BG)
    _card(ax_c, -0.13, 0.72, 0.26, 0.12, fc=AXES_BG, ec=MUTED, lw=1.0, ls="--", radius=0.03, alpha=0.55)
    ax_c.text(0.0, 0.78, "TV", fontsize=8.0, color=MUTED, ha="center", va="center", alpha=0.7)
    draw_tv_source(ax_c, -0.68, -0.06, RED, 0.0, _t(lang, "错至左耳!", "Wrong: L!"))

    _arrow(ax_c, (-0.16, 0.72), (-0.64, 0.14), color=RED, lw=1.8, rad=0.30, ms=12, zorder=7)
    ax_c.text(
        -0.65,
        0.72,
        _t(lang, "误用 R\n(再左转 +90°)", "Buggy R\n(+90° CCW)"),
        fontsize=8.5,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        linespacing=1.2,
    )
    ax_c.text(
        0.0,
        -0.72,
        _t(lang, "常见 Bug：漏掉转置符号\n左右声像反跑 180°", "Common bug: missing transpose\nImage flips 180° to left ear"),
        fontsize=8.4,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_c, _t(lang, "(c) 漏转置 Bug：误用 R", "(c) Common Bug: Forward R"), x=0.0, y=1.02, fontsize=10.0)

    # --- Bottom algebraic verification banner ---
    ax_bot = fig.add_subplot(gs[1, :])
    ax_bot.axis("off")
    ax_bot.set_xlim(0.0, 1.0)
    ax_bot.set_ylim(0.0, 1.0)
    _card(ax_bot, 0.005, 0.08, 0.99, 0.84, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.03)
    ax_bot.text(
        0.50,
        0.50,
        _t(
            lang,
            r"坐标核验：$\mathbf{n}_{\mathrm{world}}=[1,0,0]^\top$，头左转 $\phi_z=+90^\circ$  $\Longrightarrow$  "
            r"正确 $\mathbf{R}_z^\top\mathbf{n}_{\mathrm{world}}=[0,-1,0]^\top$（右耳）  vs  "
            r"误用 $\mathbf{R}_z\mathbf{n}_{\mathrm{world}}=[0,+1,0]^\top$（错至左耳）",
            r"Vector check: $\mathbf{n}_{\mathrm{world}}=[1,0,0]^\top$, yaw $\phi_z=+90^\circ$  $\Longrightarrow$  "
            r"Correct $\mathbf{R}_z^\top\mathbf{n}_{\mathrm{world}}=[0,-1,0]^\top$ (right)  vs  "
            r"Buggy $\mathbf{R}_z\mathbf{n}_{\mathrm{world}}=[0,+1,0]^\top$ (left)",
        ),
        fontsize=9.1,
        color=INK,
        ha="center",
        va="center",
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            r"Ambisonics 头部追踪稳定渲染：为何必须施加逆旋转矩阵 $\mathbf{R}^\top$",
            r"Head-Tracked Ambisonic Rendering: Why Inverse Rotation $\mathbf{R}^\top$ Is Required",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.025, right=0.975, top=0.87, bottom=0.025)
    return fig


# ===========================================================================
# 5. fig173_wearable_bsm_phase_collapse.png
# ===========================================================================
def build_fig173_wearable_bsm_phase_collapse(lang: str = "zh") -> matplotlib.figure.Figure:
    """Smart-glasses irregular array & complex-plane BSM-LS collapse vs BSM-MagLS."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.3, 4.65))
    gs = GridSpec(1, 2, width_ratios=[0.95, 1.25], wspace=0.18)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Smart glasses irregular micro-array & head shadow ---
    ax_a.axis("off")
    ax_a.set_xlim(-1.32, 1.32)
    ax_a.set_ylim(-1.26, 1.26)
    ax_a.set_aspect("equal")
    _card(ax_a, -1.26, -1.20, 2.52, 2.40, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.06)

    # Head shadow region on right side (from left incoming wave)
    shadow = Polygon(
        [(0.32, 0.56), (1.18, 0.72), (1.18, -0.72), (0.32, -0.56)],
        closed=True,
        fc=TINT_RED,
        ec="none",
        alpha=0.72,
        zorder=1,
    )
    ax_a.add_patch(shadow)
    ax_a.text(
        0.84,
        -0.52,
        _t(lang, "高频头影区\n（衰减 10～20 dB）", "Head shadow\n(attenuation 10–20 dB)"),
        fontsize=7.9,
        color=RED,
        ha="center",
        va="center",
        linespacing=1.18,
    )

    # Head ellipse (top-down, nose up)
    ax_a.add_patch(Ellipse((0.0, -0.05), 1.02, 1.22, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.5, zorder=3))
    nose = Polygon([(-0.10, 0.54), (0.10, 0.54), (0.0, 0.70)], closed=True, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.3, zorder=3)
    ax_a.add_patch(nose)

    # Smart glasses front frame & temples
    ax_a.plot([-0.60, 0.60], [0.68, 0.68], color=BLUE, lw=3.0, solid_capstyle="round", zorder=5)
    ax_a.plot([-0.60, -0.58], [0.68, -0.08], color=BLUE, lw=2.4, solid_capstyle="round", zorder=5)
    ax_a.plot([0.60, 0.58], [0.68, -0.08], color=BLUE, lw=2.4, solid_capstyle="round", zorder=5)

    # 4 frame/temple microphones
    mics = [(-0.46, 0.68), (-0.15, 0.68), (0.15, 0.68), (0.59, 0.25)]
    for mx, my in mics:
        ax_a.scatter([mx], [my], color=BLUE, s=56, edgecolor="#FFFFFF", lw=1.1, zorder=7)
    ax_a.text(
        0.0,
        0.92,
        _t(lang, "机身不规则微阵（M 麦）", "Irregular frame mics (M)"),
        fontsize=8.6,
        fontweight="semibold",
        color=BLUE,
        ha="center",
        va="center",
    )

    # Ear canal reference points p_L and p_R
    ax_a.scatter([-0.52], [-0.08], color=GREEN, marker="D", s=64, edgecolor="#FFFFFF", lw=1.0, zorder=7)
    ax_a.scatter([0.52], [-0.08], color=RED, marker="D", s=64, edgecolor="#FFFFFF", lw=1.0, zorder=7)
    ax_a.text(-0.74, -0.22, "$p_\\mathrm{L}$", fontsize=9.2, fontweight="semibold", color=GREEN, ha="center")
    ax_a.text(0.74, -0.22, "$p_\\mathrm{R}$", fontsize=9.2, fontweight="semibold", color=RED, ha="center")

    # Incoming high-frequency plane wave from left
    for xw in (-1.14, -1.00, -0.86):
        ax_a.plot([xw, xw], [-0.36, 0.36], color=PURPLE, lw=1.45, alpha=0.85, zorder=2)
    _arrow(ax_a, (-1.16, 0.0), (-0.70, 0.0), color=PURPLE, lw=1.7, ms=11, zorder=6)
    ax_a.text(
        -0.96,
        0.52,
        _t(lang, "高频入射波\nf > 1.5 kHz", "High-f wave\nf > 1.5 kHz"),
        fontsize=8.2,
        fontweight="semibold",
        color=PURPLE,
        ha="center",
        va="center",
        linespacing=1.18,
    )

    ax_a.text(
        0.0,
        -0.96,
        _t(
            lang,
            "机身麦 ≠ 耳道口（间距数厘米）\n高频跨方向相位急剧缠绕",
            "Mics offset from ear canals\nHigh-f phase wraps rapidly",
        ),
        fontsize=8.3,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_a, _t(lang, "(a) 智能眼镜非规则微阵与头影", "(a) Smart-Glasses Array & Head Shadow"), x=0.0, y=1.02, fontsize=10.2)

    # --- Panel (b): Complex plane geometric contrast (BSM-LS vs BSM-MagLS) ---
    _style_axis(ax_b)
    ax_b.set_aspect("equal")
    ax_b.set_xlim(-1.42, 1.55)
    ax_b.set_ylim(-1.28, 1.32)

    # Coordinate axes through origin
    ax_b.axhline(0, color=CHARCOAL, lw=0.95, zorder=1)
    ax_b.axvline(0, color=CHARCOAL, lw=0.95, zorder=1)

    # Target magnitude circle |z| = m_{e,q} = 1.0
    th = np.linspace(0, 2 * np.pi, 360)
    ax_b.plot(np.cos(th), np.sin(th), color=GREEN, ls="--", lw=1.9, zorder=2, label=_t(lang, r"目标幅度圆 $|z|=m_{e,q}$", r"Target mag circle $|z|=m_{e,q}$"))

    # Feasible low-dim array subspace segment (e.g., constrained to positive real ray / tilted line)
    # Using anchor example 14-2 style: target p_e = -1, feasible positive real segment [0, +1.25]
    ax_b.plot(
        [0.0, 1.35],
        [0.0, 0.0],
        color=BLUE,
        lw=4.2,
        alpha=0.28,
        solid_capstyle="round",
        zorder=2,
        label=_t(lang, "低维阵列可达输出子空间", "Low-dim array feasible set"),
    )
    ax_b.plot([0.0, 1.35], [0.0, 0.0], color=BLUE, lw=1.6, zorder=3)

    # Key points: target p_e = -1, BSM-LS collapsed output = 0, BSM-MagLS output = +1
    ax_b.scatter([-1.0], [0.0], color=RED, s=90, marker="X", zorder=6)
    ax_b.scatter([0.0], [0.0], color=RED, s=82, edgecolor="#FFFFFF", lw=1.2, zorder=7)
    ax_b.scatter([1.0], [0.0], color=GREEN, s=92, edgecolor="#FFFFFF", lw=1.2, zorder=7)

    # Show distance arrows: |0 - (-1)|^2 = 1 vs |1 - (-1)|^2 = 4
    _arrow(ax_b, (0.94, 0.08), (0.06, 0.08), color=RED, lw=1.7, rad=0.28, ms=11, zorder=6)
    ax_b.text(
        0.44,
        0.34,
        _t(lang, "LS 宁压幅值至 0\n|0-(-1)|²=1 < |1-(-1)|²=4", "LS shrinks toward 0\n|0-(-1)|²=1 < 4"),
        fontsize=8.1,
        fontweight="semibold",
        color=RED,
        ha="center",
        va="center",
        linespacing=1.18,
    )

    # MagLS phase-relaxed radial projection from target circle onto +1
    _arrow(ax_b, (0.28, -0.58), (0.94, -0.08), color=GREEN, lw=1.7, rad=0.22, ms=11, zorder=6)

    add_callout_box(
        ax_b,
        _t(lang, "固定复目标 $p_e = -1$\n（相位失配 180°）", "Fixed complex target\n$p_e = -1$ (180° mismatch)"),
        xy=(-1.0, 0.0),
        xytext=(-1.36, 0.88),
        color=RED,
        fontsize=8.3,
        rad=-0.12,
    )
    add_callout_box(
        ax_b,
        _t(lang, "BSM-LS 幅值坍缩点 (0)\n高频空洞凹陷", "BSM-LS collapse at 0\n(deep spectral notch)"),
        xy=(0.0, -0.04),
        xytext=(-1.34, -0.88),
        color=RED,
        fontsize=8.3,
        rad=0.14,
    )
    add_callout_box(
        ax_b,
        _t(lang, "BSM-MagLS 放宽相位\n投影至圆周 +1 恢复响度", "BSM-MagLS frees phase\nProjects to +1 (full level)"),
        xy=(1.0, -0.04),
        xytext=(0.14, -0.94),
        color=GREEN,
        fontsize=8.3,
        rad=0.14,
    )

    ax_b.set_xlabel(_t(lang, r"实部  $\mathrm{Re}(\hat{p})$", r"Real part  $\mathrm{Re}(\hat{p})$"))
    ax_b.set_ylabel(_t(lang, r"虚部  $\mathrm{Im}(\hat{p})$", r"Imag part  $\mathrm{Im}(\hat{p})$"))
    ax_b.legend(loc="upper right", frameon=True, fontsize=8.0, borderpad=0.35)
    add_panel_label(ax_b, _t(lang, "(b) 复平面：LS 坍缩 vs MagLS 圆周投影", "(b) Complex Plane: LS Collapse vs. MagLS"), x=0.0, y=1.03, fontsize=10.2)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "可穿戴双耳信号匹配：高频相位失配诱发的幅值坍缩与 MagLS 恢复几何",
            "Wearable BSM: High-Frequency Phase Collapse in LS vs. MagLS Magnitude Recovery",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.98, top=0.86, bottom=0.13)
    return fig


# ===========================================================================
# 6. fig174_binaural_mvdr_collapse_beta.png
# ===========================================================================
def build_fig174_binaural_mvdr_collapse_beta(lang: str = "zh") -> matplotlib.figure.Figure:
    """Authoritative binaural MVDR collapse figure + beta reference-mixing tradeoff."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.3, 4.6))
    gs = GridSpec(1, 2, width_ratios=[0.96, 1.24], wspace=0.22)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Spatial perception intuition (top: beta=0 collapse, bottom: beta=0.25 restored) ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)

    # Top box: Pure BMVDR (beta = 0)
    _card(ax_a, 0.02, 0.53, 0.96, 0.44, fc=TINT_RED, ec=RED, lw=1.2, radius=0.03)
    ax_a.text(
        0.06,
        0.91,
        _t(lang, "标准 BMVDR（β = 0）：秩一共线坍缩", "Standard BMVDR (β = 0): Rank-1 Collapse"),
        fontsize=8.9,
        fontweight="semibold",
        color=RED,
        ha="left",
        va="center",
    )
    # Head at (0.26, 0.67)
    ax_a.add_patch(Circle((0.26, 0.67), 0.082, fc=AXES_BG, ec=INK, lw=1.3, zorder=4))
    ax_a.add_patch(Polygon([(0.236, 0.748), (0.284, 0.748), (0.26, 0.798)], closed=True, fc=AXES_BG, ec=INK, lw=1.2, zorder=4))
    ax_a.scatter([0.26], [0.67], color=RED, s=55, zorder=6)
    ax_a.scatter([0.26], [0.845], color=BLUE, s=46, marker="^", zorder=6)
    for nx, ny in [(0.08, 0.75), (0.08, 0.59), (0.44, 0.75), (0.44, 0.59)]:
        ax_a.scatter([nx], [ny], color=MUTED, s=16, alpha=0.65, zorder=3)
        _arrow(ax_a, (nx, ny), (0.26, 0.67), color=RED, lw=1.1, ms=8.5, shrink_a=4, shrink_b=9, zorder=5)
    ax_a.text(
        0.49,
        0.70,
        _t(
            lang,
            r"$\mathbf{w}_{\mathrm{R}}=\eta\mathbf{w}_{\mathrm{L}}$ 严格共线" + "\n"
            + r"残余噪声 $\mathrm{IC}_{\mathrm{out}}\equiv 1.0$" + "\n"
            + "目标与噪声挤进头中单点",
            r"$\mathbf{w}_{\mathrm{R}}=\eta\mathbf{w}_{\mathrm{L}}$ (rank-1)" + "\n"
            + r"Residual $\mathrm{IC}_{\mathrm{out}}\equiv 1.0$" + "\n"
            + "Noise collapses inside head",
        ),
        fontsize=8.0,
        color=INK,
        ha="left",
        va="center",
        linespacing=1.28,
    )

    # Bottom box: Reference mixing (beta = 0.25)
    _card(ax_a, 0.02, 0.03, 0.96, 0.44, fc=TINT_GREEN, ec=GREEN, lw=1.2, radius=0.03)
    ax_a.text(
        0.06,
        0.41,
        _t(lang, "参考混合（β = 0.25）：恢复自然耳外感", "Reference Mixing (β = 0.25): Externalized"),
        fontsize=8.9,
        fontweight="semibold",
        color=GREEN,
        ha="left",
        va="center",
    )
    ax_a.add_patch(Circle((0.26, 0.17), 0.082, fc=AXES_BG, ec=INK, lw=1.3, zorder=4))
    ax_a.add_patch(Polygon([(0.236, 0.248), (0.284, 0.248), (0.26, 0.298)], closed=True, fc=AXES_BG, ec=INK, lw=1.2, zorder=4))
    ax_a.scatter([0.26], [0.345], color=BLUE, s=46, marker="^", zorder=6)
    # Wide enveloping diffuse arcs around head (explicit high zorder!)
    for r in (0.135, 0.185):
        ax_a.add_patch(Arc((0.26, 0.17), 2 * r, 1.55 * r, angle=0, theta1=135, theta2=225, color=GREEN, lw=1.6, ls="--", zorder=5))
        ax_a.add_patch(Arc((0.26, 0.17), 2 * r, 1.55 * r, angle=0, theta1=-45, theta2=45, color=GREEN, lw=1.6, ls="--", zorder=5))
    for nx, ny in [(0.08, 0.24), (0.08, 0.10), (0.44, 0.24), (0.44, 0.10)]:
        ax_a.scatter([nx], [ny], color=GREEN, s=18, alpha=0.75, zorder=5)
    ax_a.text(
        0.49,
        0.20,
        _t(
            lang,
            r"$\tilde{\mathbf{w}}_e=(1-\beta)\mathbf{w}_{\mathrm{MVDR}}+\beta\mathbf{e}_r$" + "\n"
            + "目标 ITD/ILD 严格无失真\n背景噪声重回宽松耳外声场",
            r"$\tilde{\mathbf{w}}_e=(1-\beta)\mathbf{w}_{\mathrm{MVDR}}+\beta\mathbf{e}_r$" + "\n"
            + "Target ITD/ILD distortionless\nDiffuse ambience restored",
        ),
        fontsize=7.9,
        color=INK,
        ha="left",
        va="center",
        linespacing=1.28,
    )
    add_panel_label(ax_a, _t(lang, "(a) 头中单点坍缩与耳外恢复", "(a) In-Head Collapse vs. Externalization"), x=0.0, y=1.02, fontsize=10.2)

    # --- Panel (b): Exact quantitative tradeoff curve (4-mic binaural hearing-aid model) ---
    # 4 mics: L front/rear (-0.09, ±0.0075), R front/rear (+0.09, ±0.0075); f=1200 Hz, diffuse sinc noise
    c_spd = 343.0
    freq = 1200.0
    pos = np.array(
        [
            [-0.09, 0.0075],
            [-0.09, -0.0075],
            [0.09, 0.0075],
            [0.09, -0.0075],
        ],
        dtype=float,
    )
    dist = np.linalg.norm(pos[:, None, :] - pos[None, :, :], axis=-1)
    R_nn = np.sinc(2.0 * freq * dist / c_spd) + 0.04 * np.eye(4)
    # Broadside target arriving from +y -> slight phase lag between front and rear
    tau = -pos[:, 1] / c_spd
    a_vec = np.exp(-1j * 2.0 * np.pi * freq * tau)
    rL, rR = 0, 2

    R_inv_a = np.linalg.solve(R_nn, a_vec)
    denom = complex(np.vdot(a_vec, R_inv_a))
    wL_mvdr = (R_inv_a / denom) * np.conj(a_vec[rL])
    wR_mvdr = (R_inv_a / denom) * np.conj(a_vec[rR])
    eL = np.zeros(4, dtype=complex)
    eL[rL] = 1.0
    eR = np.zeros(4, dtype=complex)
    eR[rR] = 1.0

    betas = np.linspace(0.0, 1.0, 201)
    ic_vals = np.zeros_like(betas)
    snr_gain_db = np.zeros_like(betas)
    in_var = float(np.real(R_nn[rL, rL]))

    for idx, b in enumerate(betas):
        wL = (1.0 - b) * wL_mvdr + b * eL
        wR = (1.0 - b) * wR_mvdr + b * eR
        vL = float(np.real(np.vdot(wL, R_nn @ wL)))
        vR = float(np.real(np.vdot(wR, R_nn @ wR)))
        rLR = complex(np.vdot(wL, R_nn @ wR))
        ic_vals[idx] = abs(rLR) / math.sqrt(vL * vR)
        snr_gain_db[idx] = 10.0 * math.log10(in_var / vL)

    _style_axis(ax_b)
    ax_r = ax_b.twinx()
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_color(AMBER)
    ax_r.tick_params(axis="y", colors=AMBER)

    # Sweet-spot shaded zone around beta=0.25
    ax_b.axvspan(0.18, 0.35, color=TINT_GREEN, alpha=0.85, zorder=1)
    ax_b.text(
        0.265,
        0.99,
        _t(lang, "推荐工作区", "Sweet spot"),
        fontsize=8.2,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
    )

    l1, = ax_b.plot(betas, ic_vals, color=BLUE, ls="-", lw=2.2, zorder=4, label=_t(lang, r"输出耳间相干度 $\mathrm{IC}_{\mathrm{out}}$", r"Output coherence $\mathrm{IC}_{\mathrm{out}}$"))
    l2, = ax_r.plot(betas, snr_gain_db, color=AMBER, ls="--", lw=2.1, zorder=4, label=_t(lang, "单耳 SNR 增益 (dB)", "SNR gain (dB)"))

    # Highlight beta = 0.25 operating point
    i25 = int(np.argmin(np.abs(betas - 0.25)))
    ax_b.scatter([0.25], [ic_vals[i25]], color=BLUE, s=62, marker="o", edgecolor="#FFFFFF", lw=1.1, zorder=6)
    ax_r.scatter([0.25], [snr_gain_db[i25]], color=AMBER, s=62, marker="s", edgecolor="#FFFFFF", lw=1.1, zorder=6)
    ax_b.axvline(0.25, color=GREEN, ls=":", lw=1.15, zorder=3)

    snr_loss = snr_gain_db[0] - snr_gain_db[i25]
    add_callout_box(
        ax_b,
        _t(
            lang,
            f"β=0.25 折中点\nIC 降至 {ic_vals[i25]:.2f}\nSNR 仅损 {snr_loss:.2f} dB",
            f"β = 0.25 tradeoff\nIC drops to {ic_vals[i25]:.2f}\nSNR loss only {snr_loss:.2f} dB",
        ),
        xy=(0.25, ic_vals[i25]),
        xytext=(0.43, 0.72),
        color=GREEN,
        fontsize=8.3,
        rad=-0.15,
    )

    ax_b.set_xlim(-0.02, 1.02)
    ax_b.set_ylim(0.0, 1.08)
    ax_r.set_ylim(-0.3, snr_gain_db[0] * 1.18)
    ax_b.set_xlabel(_t(lang, r"参考麦克风混合比例  $\beta \in [0, 1]$", r"Reference mixing factor  $\beta \in [0, 1]$"))
    ax_b.set_ylabel(_t(lang, r"残余噪声耳间相干度  $\mathrm{IC}_{\mathrm{out}}(\beta)$", r"Residual noise coherence  $\mathrm{IC}_{\mathrm{out}}(\beta)$"), color=BLUE)
    ax_b.tick_params(axis="y", colors=BLUE)
    ax_r.set_ylabel(_t(lang, "单耳 SNR 增益 (dB)", "Monaural SNR gain (dB)"), color=AMBER)

    lines = [l1, l2]
    ax_b.legend(lines, [ln.get_label() for ln in lines], loc="lower left", frameon=True, fontsize=8.1, borderpad=0.35)
    add_panel_label(ax_b, _t(lang, "(b) 参考混合系数 β 的定量折中曲线", "(b) Quantitative Tradeoff vs. Mixing β"), x=0.0, y=1.03, fontsize=10.2)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "双耳 MVDR 空间坍缩机理与参考混合因子 β 的包围感—降噪权衡",
            "Binaural MVDR Spatial Collapse & Ambience-SNR Tradeoff via Reference Mixing β",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.925, top=0.86, bottom=0.13)
    return fig


# ===========================================================================
# 7. fig175_tse_concat_film_crossattn.png
# ===========================================================================
def build_fig175_tse_concat_film_crossattn(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three conditioning mechanisms for TSE: Concat, FiLM, Cross-Attention."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.4, 4.85))
    gs = GridSpec(1, 3, wspace=0.10)

    # --- Panel (a): Concatenation ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    # Audio feature H and repeated clue e
    _card(ax_a, 0.08, 0.72, 0.36, 0.14, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_a.text(0.26, 0.79, r"$\mathbf{H}\in\mathbb{R}^{C\times T}$", fontsize=8.8, color=BLUE, fontweight="semibold", ha="center", va="center")
    _card(ax_a, 0.56, 0.72, 0.36, 0.14, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_a.text(0.74, 0.79, r"$\mathbf{e}\mathbf{1}_T^\top\in\mathbb{R}^{D\times T}$", fontsize=8.4, color=PURPLE, fontweight="semibold", ha="center", va="center")

    # Stacked Concat tensor
    _card(ax_a, 0.22, 0.48, 0.56, 0.14, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.2, radius=0.025)
    ax_a.text(0.50, 0.55, _t(lang, "通道拼接  (C+D)×T", "Concat  (C+D)×T"), fontsize=8.7, fontweight="semibold", color=INK, ha="center", va="center")
    _arrow(ax_a, (0.26, 0.72), (0.38, 0.62), color=BLUE, lw=1.3, ms=9.5)
    _arrow(ax_a, (0.74, 0.72), (0.62, 0.62), color=PURPLE, lw=1.3, ms=9.5)

    # Linear projection
    _card(ax_a, 0.20, 0.28, 0.60, 0.12, fc=TINT_AMBER, ec=AMBER, lw=1.2, radius=0.025)
    ax_a.text(0.50, 0.34, r"$\mathbf{W}_H\mathbf{H} + \mathbf{W}_e\mathbf{e}\mathbf{1}_T^\top + \mathbf{b}$", fontsize=8.5, color=INK, ha="center", va="center")
    _arrow(ax_a, (0.50, 0.48), (0.50, 0.40), color=CHARCOAL, lw=1.3, ms=9.5)

    # Bottom intuition box
    _card(ax_a, 0.06, 0.06, 0.88, 0.16, fc=TINT_RED, ec=RED, lw=1.0, radius=0.025)
    ax_a.text(
        0.50,
        0.14,
        _t(
            lang,
            "调音直觉：仅加常值偏置\n单层无法直接乘性缩放通道增益",
            "Mixer view: additive bias only\nNo direct channel gain scaling",
        ),
        fontsize=8.0,
        color=RED,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_a, _t(lang, "(a) 通道拼接 Concat", "(a) Channel Concat"), x=0.02, y=0.985, fontsize=10.2)

    # --- Panel (b): FiLM Affine Modulation ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    _card(ax_b, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    _card(ax_b, 0.07, 0.74, 0.34, 0.13, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_b.text(0.24, 0.805, r"$\mathbf{H}\in\mathbb{R}^{C\times T}$", fontsize=8.8, color=BLUE, fontweight="semibold", ha="center", va="center")

    _card(ax_b, 0.56, 0.74, 0.36, 0.13, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_b.text(0.74, 0.805, r"$\mathbf{e}\in\mathbb{R}^{D}$", fontsize=8.8, color=PURPLE, fontweight="semibold", ha="center", va="center")

    # gamma and beta heads
    _card(ax_b, 0.49, 0.52, 0.21, 0.12, fc=TINT_GREEN, ec=GREEN, lw=1.15, radius=0.025)
    ax_b.text(0.595, 0.58, r"$\gamma(\mathbf{e})$", fontsize=8.8, color=GREEN, fontweight="semibold", ha="center", va="center")
    _card(ax_b, 0.74, 0.52, 0.21, 0.12, fc=TINT_AMBER, ec=AMBER, lw=1.15, radius=0.025)
    ax_b.text(0.845, 0.58, r"$\beta(\mathbf{e})$", fontsize=8.8, color=AMBER, fontweight="semibold", ha="center", va="center")
    _arrow(ax_b, (0.70, 0.74), (0.60, 0.64), color=PURPLE, lw=1.25, ms=9)
    _arrow(ax_b, (0.78, 0.74), (0.84, 0.64), color=PURPLE, lw=1.25, ms=9)

    # Multiply & Add operators on audio stream
    ax_b.add_patch(Circle((0.24, 0.54), 0.055, fc=TINT_GREEN, ec=GREEN, lw=1.4, zorder=4))
    ax_b.text(0.24, 0.54, r"$\odot$", fontsize=11.0, color=GREEN, fontweight="semibold", ha="center", va="center", zorder=5)
    ax_b.add_patch(Circle((0.24, 0.36), 0.055, fc=TINT_AMBER, ec=AMBER, lw=1.4, zorder=4))
    ax_b.text(0.24, 0.36, "+", fontsize=11.5, color=AMBER, fontweight="semibold", ha="center", va="center", zorder=5)

    _arrow(ax_b, (0.24, 0.74), (0.24, 0.595), color=BLUE, lw=1.35, ms=9.5)
    _arrow(ax_b, (0.49, 0.56), (0.295, 0.54), color=GREEN, lw=1.3, ms=9.5)
    _arrow(ax_b, (0.24, 0.485), (0.24, 0.415), color=GREEN, lw=1.35, ms=9.5)
    _arrow(ax_b, (0.84, 0.52), (0.295, 0.36), color=AMBER, lw=1.3, rad=-0.22, ms=9.5)

    # Miniature mixer-fader visual next to output
    ax_b.text(0.66, 0.36, r"$\mathbf{Z}=\gamma(\mathbf{e})\odot\mathbf{H}+\beta(\mathbf{e})$", fontsize=8.4, color=INK, fontweight="semibold", ha="center", va="center")
    # Small 4-channel EQ fader bars
    for k, bar_h in enumerate([0.08, 0.03, 0.095, 0.045]):
        bx = 0.50 + k * 0.085
        ax_b.plot([bx, bx], [0.24, 0.31], color=BORDER, lw=1.5, zorder=2)
        ax_b.add_patch(Rectangle((bx - 0.018, 0.24 + bar_h * 0.62), 0.036, 0.016, fc=GREEN, ec=INK, lw=0.7, zorder=4))

    _card(ax_b, 0.06, 0.06, 0.88, 0.16, fc=TINT_GREEN, ec=GREEN, lw=1.0, radius=0.025)
    ax_b.text(
        0.50,
        0.14,
        _t(
            lang,
            "调音直觉：可编程通道均衡器\n轻量高效 · 适配静态声纹/角度",
            "Mixer view: programmable EQ\nLightweight; ideal for static cues",
        ),
        fontsize=8.0,
        color=GREEN,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_b, _t(lang, "(b) 仿射调制 FiLM", "(b) Affine FiLM"), x=0.02, y=0.985, fontsize=10.2)

    # --- Panel (c): Cross-Attention ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(0.0, 1.0)
    ax_c.set_ylim(0.0, 1.0)
    _card(ax_c, 0.02, 0.02, 0.96, 0.94, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    _card(ax_c, 0.07, 0.74, 0.35, 0.13, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_c.text(0.245, 0.805, r"$\mathbf{H}\to\mathbf{Q}$" + "\n" + r"$(d_k\times T)$", fontsize=8.0, color=BLUE, fontweight="semibold", ha="center", va="center", linespacing=1.05)

    _card(ax_c, 0.54, 0.74, 0.39, 0.13, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_c.text(0.735, 0.805, r"$\mathbf{E}_{\mathrm{lip}}\to\mathbf{K},\mathbf{V}$" + "\n" + r"$(D\times T_{\mathrm{v}})$", fontsize=8.0, color=PURPLE, fontweight="semibold", ha="center", va="center", linespacing=1.05)

    # Mini attention alignment grid (4x5 diagonal highlight)
    gx0, gy0, gw, gh = 0.24, 0.44, 0.34, 0.20
    _card(ax_c, gx0 - 0.02, gy0 - 0.02, gw + 0.04, gh + 0.04, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.0, radius=0.02)
    rows_n, cols_n = 4, 5
    cw, ch = gw / cols_n, gh / rows_n
    for r in range(rows_n):
        for c_i in range(cols_n):
            diag_dist = abs((r / (rows_n - 1)) - (c_i / (cols_n - 1)))
            alpha_v = max(0.10, 0.88 - 1.35 * diag_dist)
            ax_c.add_patch(
                Rectangle(
                    (gx0 + c_i * cw + 0.004, gy0 + (rows_n - 1 - r) * ch + 0.004),
                    cw - 0.008,
                    ch - 0.008,
                    fc=BLUE,
                    alpha=alpha_v,
                    ec="none",
                    zorder=4,
                )
            )
    ax_c.text(
        0.76,
        0.54,
        _t(
            lang,
            "帧级软对齐\n$\\mathrm{softmax}$\n$(\\mathbf{K}^\\top\\mathbf{Q}/\\sqrt{d_k})$",
            "Frame align\n$\\mathrm{softmax}$\n$(\\mathbf{K}^\\top\\mathbf{Q}/\\sqrt{d_k})$",
        ),
        fontsize=7.9,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.18,
    )

    _arrow(ax_c, (0.245, 0.74), (0.33, 0.66), color=BLUE, lw=1.3, ms=9.5)
    _arrow(ax_c, (0.68, 0.74), (0.50, 0.66), color=PURPLE, lw=1.3, ms=9.5)

    # Weighted sum + residual
    _card(ax_c, 0.14, 0.26, 0.72, 0.11, fc=TINT_BLUE, ec=BLUE, lw=1.15, radius=0.025)
    ax_c.text(0.50, 0.315, r"$\mathbf{Z}=\mathbf{H}+\mathbf{V}\,\mathrm{softmax}(\mathbf{K}^\top\mathbf{Q}/\sqrt{d_k})$", fontsize=8.0, color=INK, fontweight="semibold", ha="center", va="center")
    _arrow(ax_c, (0.41, 0.42), (0.46, 0.37), color=CHARCOAL, lw=1.25, ms=9)
    # Residual bypass arrow on left
    _arrow(ax_c, (0.10, 0.74), (0.14, 0.315), color=BLUE, lw=1.15, ls="--", rad=0.22, ms=9)

    _card(ax_c, 0.06, 0.06, 0.88, 0.16, fc=TINT_PURPLE, ec=PURPLE, lw=1.0, radius=0.025)
    ax_c.text(
        0.50,
        0.14,
        _t(
            lang,
            "动态对齐时变唇动/免池化注册\n计算开销 $O(T\\cdot T_{\\mathrm{v}})$，须防视听失步",
            "Dynamic alignment for lip/unpooled cues\nCost $O(T\\cdot T_{\\mathrm{v}})$; sensitive to AV lag",
        ),
        fontsize=8.0,
        color=PURPLE,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_c, _t(lang, "(c) 时序交叉注意力 Cross-Attn", "(c) Cross-Attention"), x=0.02, y=0.985, fontsize=10.2)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "条件目标提取的三种特征注入机制：维度流与调制直觉对比",
            "Conditioning Mechanisms in Target Speaker Extraction: Concat, FiLM, and Cross-Attention",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.87, bottom=0.03)
    return fig


# ===========================================================================
# 8. fig176_der_overlap_eend_attractors.png
# ===========================================================================
def build_fig176_der_overlap_eend_attractors(lang: str = "zh") -> matplotlib.figure.Figure:
    """DER decomposition with single-label overlap lower bound vs EEND-EDA attractors."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.35, 4.8))
    gs = GridSpec(2, 2, width_ratios=[1.12, 1.0], height_ratios=[1.05, 1.2], wspace=0.20, hspace=0.34)

    # --- Panel (a): Spans both rows on the left for crisp timeline + DER breakdown ---
    ax_a = fig.add_subplot(gs[:, 0])
    ax_a.set_facecolor(AXES_BG)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)
    ax_a.spines["left"].set_color(BORDER)
    ax_a.spines["bottom"].set_color(BORDER)

    # Timeline 0..10 s
    # Ref A: [0.5, 5.2], [7.8, 9.5]; Ref B: [3.2, 7.2] -> overlap [3.2, 5.2] (2.0 s)
    ax_a.axvspan(3.2, 5.2, color=TINT_RED, alpha=0.85, zorder=0)
    ax_a.text(4.2, 3.68, _t(lang, "双人重叠区 (2.0 s)", "Overlap (2.0 s)"), fontsize=8.3, fontweight="semibold", color=RED, ha="center", va="center")

    def bar(ax, y, x0, x1, fc, ec, lbl="", tc="#FFFFFF", hatch=None):
        ax.add_patch(
            FancyBboxPatch(
                (x0, y - 0.24),
                x1 - x0,
                0.48,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor=fc,
                edgecolor=ec,
                linewidth=1.1,
                hatch=hatch,
                zorder=3,
            )
        )
        if lbl:
            ax.text((x0 + x1) / 2, y, lbl, fontsize=8.0, fontweight="semibold", color=tc, ha="center", va="center", zorder=4)

    # Track 3: Ref Spk A
    bar(ax_a, 3.1, 0.5, 5.2, BLUE, BLUE, "Spk A")
    bar(ax_a, 3.1, 7.8, 9.5, BLUE, BLUE, "Spk A")
    # Track 2: Ref Spk B
    bar(ax_a, 2.25, 3.2, 7.2, GREEN, GREEN, "Spk B")

    # Track 1: Hard single-label hypothesis
    # [0.5, 5.2] predicts A (misses B on [3.2, 5.2] -> MS!)
    # [5.2, 6.2] predicts B (correct)
    # [6.2, 7.2] mislabels B as A (SC!)
    # [7.2, 7.8] silence false alarm (FA!)
    # [7.8, 9.5] predicts A (correct)
    bar(ax_a, 1.15, 0.5, 5.2, BLUE, BLUE, "A")
    bar(ax_a, 1.15, 5.2, 6.2, GREEN, GREEN, "B")
    bar(ax_a, 1.15, 6.2, 7.2, TINT_AMBER, AMBER, "SC", tc=AMBER)
    bar(ax_a, 1.15, 7.2, 7.8, TINT_PURPLE, PURPLE, "FA", tc=PURPLE)
    bar(ax_a, 1.15, 7.8, 9.5, BLUE, BLUE, "A")

    # Error breakdown strip at y = 0.32 (clean readable badges without cluttering hatch)
    bar(ax_a, 0.32, 3.2, 5.2, TINT_RED, RED, _t(lang, "MS 漏检", "MS (miss)"), tc=RED)
    bar(ax_a, 0.32, 6.2, 7.2, TINT_AMBER, AMBER, "SC", tc=AMBER)
    bar(ax_a, 0.32, 7.2, 7.8, TINT_PURPLE, PURPLE, "FA", tc=PURPLE)

    ax_a.set_yticks([0.32, 1.15, 2.25, 3.10])
    ax_a.set_yticklabels(
        [
            _t(lang, "误差分解", "DER Error"),
            _t(lang, "单标签预测", "Single-Label"),
            _t(lang, "参考 Spk B", "Ref Spk B"),
            _t(lang, "参考 Spk A", "Ref Spk A"),
        ],
        fontsize=8.6,
    )
    ax_a.set_xlim(0.0, 10.0)
    ax_a.set_ylim(-0.92, 4.00)
    ax_a.set_xlabel(_t(lang, "时间 (s)", "Time (s)"))
    ax_a.grid(axis="x", linestyle="--", lw=0.65, color=GRID)

    # Formula & lower bound card inside bottom space of panel (a)
    _card(ax_a, 0.25, -0.82, 9.50, 0.72, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.10, zorder=5)
    ax_a.text(
        5.0,
        -0.46,
        _t(
            lang,
            r"$\mathrm{DER} = (\mathrm{MS}+\mathrm{FA}+\mathrm{SC})/T_{\mathrm{ref}}$"
            "\n"
            r"硬单标签下界：$\mathrm{DER}_{\min}^{\mathrm{single}} = T_{\mathrm{ovl}}/T_{\mathrm{ref}} = 2.0/10.4 = 19.2\%$",
            r"$\mathrm{DER} = (\mathrm{MS}+\mathrm{FA}+\mathrm{SC})/T_{\mathrm{ref}}$"
            "\n"
            r"Hard single-label floor: $\mathrm{DER}_{\min}^{\mathrm{single}} = 2.0/10.4 = 19.2\%$",
        ),
        fontsize=8.3,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.32,
        zorder=6,
    )
    add_panel_label(ax_a, _t(lang, "(a) 重叠语音上的 DER 三项分解与单标签下界", "(a) DER Breakdown & Single-Label Floor"), x=0.0, y=1.02, fontsize=10.1)

    # --- Panel (b1): EEND-EDA Dynamic Attractor Decoding flow ---
    ax_b1 = fig.add_subplot(gs[0, 1])
    ax_b1.axis("off")
    ax_b1.set_xlim(0.0, 1.0)
    ax_b1.set_ylim(0.0, 1.0)
    _card(ax_b1, 0.01, 0.03, 0.98, 0.94, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    _card(ax_b1, 0.04, 0.56, 0.23, 0.30, fc=TINT_BLUE, ec=BLUE, lw=1.15, radius=0.025)
    ax_b1.text(0.155, 0.71, _t(lang, "帧嵌入\n$\\{\\mathbf{e}_t\\}$\nLSTM Enc", "Frame emb\n$\\{\\mathbf{e}_t\\}$\nLSTM Enc"), fontsize=7.9, color=BLUE, fontweight="semibold", ha="center", va="center", linespacing=1.12)

    _card(ax_b1, 0.34, 0.56, 0.21, 0.30, fc=TINT_PURPLE, ec=PURPLE, lw=1.15, radius=0.025)
    ax_b1.text(0.445, 0.71, _t(lang, "LSTM\n解码器\n逐槽吐出", "LSTM\nDecoder\n(dynamic)"), fontsize=7.9, color=PURPLE, fontweight="semibold", ha="center", va="center", linespacing=1.12)
    _arrow(ax_b1, (0.27, 0.71), (0.34, 0.71), color=CHARCOAL, lw=1.3, ms=9)

    # Three attractor pills: a1 (keep), a2 (keep), a3 (stop)
    attr_items = [
        (0.64, 0.80, r"$\mathbf{a}_1$ ($q_1=0.94$)", BLUE, TINT_BLUE),
        (0.64, 0.52, r"$\mathbf{a}_2$ ($q_2=0.89$)", GREEN, TINT_GREEN),
        (0.64, 0.24, r"$\mathbf{a}_3$ ($q_3=0.12<0.5$)", RED, TINT_RED),
    ]
    for ax_x, ax_y, txt, col, tint in attr_items:
        _card(ax_b1, ax_x, ax_y - 0.10, 0.32, 0.20, fc=tint, ec=col, lw=1.1, radius=0.025)
        ax_b1.text(ax_x + 0.16, ax_y, txt, fontsize=7.9, fontweight="semibold", color=col, ha="center", va="center")
        _arrow(ax_b1, (0.55, 0.68), (ax_x, ax_y), color=col, lw=1.15, ms=8.5)

    ax_b1.text(
        0.29,
        0.24,
        _t(lang, "$q_s < 0.5$ 自动停机\n无需预设人数 $K$", "Stops when $q_s < 0.5$\nUnknown speaker count"),
        fontsize=8.0,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.22,
    )
    add_panel_label(ax_b1, _t(lang, "(b) EEND-EDA 动态吸引子按需生成", "(b) EEND-EDA Dynamic Attractors"), x=0.0, y=1.03, fontsize=10.1)

    # --- Panel (b2): Multi-label posterior probability curves ---
    ax_b2 = fig.add_subplot(gs[1, 1])
    _style_axis(ax_b2)
    t = np.linspace(0.0, 10.0, 300)
    sig = lambda x: 1.0 / (1.0 + np.exp(-x))
    p_a = np.maximum(
        sig(5.5 * (t - 0.5)) * sig(5.5 * (5.2 - t)),
        sig(5.5 * (t - 7.8)) * sig(5.5 * (9.5 - t)),
    ) * 0.90 + 0.04
    p_b = sig(5.5 * (t - 3.2)) * sig(5.5 * (7.2 - t)) * 0.88 + 0.05

    ax_b2.axvspan(3.2, 5.2, color=TINT_GREEN, alpha=0.80, zorder=0)
    ax_b2.plot(t, p_a, color=BLUE, lw=2.0, ls="-", label=r"$\hat{y}_{t,1}=\sigma(\mathbf{e}_t^\top\mathbf{a}_1)$")
    ax_b2.plot(t, p_b, color=GREEN, lw=2.0, ls="--", label=r"$\hat{y}_{t,2}=\sigma(\mathbf{e}_t^\top\mathbf{a}_2)$")
    ax_b2.axhline(0.5, color=RED, ls=":", lw=1.2)
    ax_b2.text(8.8, 0.53, "τ = 0.5", fontsize=8.0, color=RED, ha="center")
    ax_b2.text(
        4.2,
        0.20,
        _t(lang, "两轨同时 > 0.5\n打破单标签下界", "Both tracks > 0.5\nBreaks overlap floor"),
        fontsize=7.9,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
        linespacing=1.18,
    )

    ax_b2.set_xlim(0.0, 10.0)
    ax_b2.set_ylim(0.0, 1.08)
    ax_b2.set_xlabel(_t(lang, "时间 (s)", "Time (s)"))
    ax_b2.set_ylabel(_t(lang, "活动后验概率", "Activity prob."))
    ax_b2.legend(loc="upper right", frameon=True, fontsize=7.6, borderpad=0.3)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多人重叠语音的 DER 误差下界与 EEND-EDA 动态吸引子多标签解码",
            "DER Overlap Lower Bound in Hard Clustering vs. EEND-EDA Multi-Label Attractors",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.105, right=0.98, top=0.87, bottom=0.12)
    return fig


# ===========================================================================
# 9. fig177_stft_tensor_numpy_traps.png
# ===========================================================================
def build_fig177_stft_tensor_numpy_traps(lang: str = "zh") -> matplotlib.figure.Figure:
    """Multi-channel STFT 3D tensor axis layouts + 4 NumPy/SciPy numerical traps."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.4, 5.05))
    gs = GridSpec(1, 2, width_ratios=[0.78, 1.32], wspace=0.10)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Isometric 3D STFT tensor slices (C, F, T) vs (F, T, C) ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.01, 0.02, 0.98, 0.95, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    def draw_prism_slices(ax, x0, y0, w, h, dx, dy, n_slices, fc, ec, title, ax_lbls, note):
        ax.text(0.50, y0 + h + n_slices * dy + 0.045, title, fontsize=9.1, fontweight="semibold", color=ec, ha="center", va="center")
        for k in range(n_slices - 1, -1, -1):
            sx, sy = x0 + k * dx, y0 + k * dy
            is_front = k == 0
            ax.add_patch(
                Rectangle(
                    (sx, sy),
                    w,
                    h,
                    fc=fc if is_front else AXES_BG,
                    ec=ec,
                    lw=1.35 if is_front else 1.0,
                    alpha=0.95 if is_front else 0.85,
                    zorder=3 + (n_slices - k),
                )
            )
        # Subtle grid on front slice
        for r in range(1, 3):
            ax.plot([x0, x0 + w], [y0 + r * h / 3, y0 + r * h / 3], color=ec, lw=0.6, alpha=0.45, zorder=10)
        for c_i in range(1, 4):
            ax.plot([x0 + c_i * w / 4, x0 + c_i * w / 4], [y0, y0 + h], color=ec, lw=0.6, alpha=0.45, zorder=10)
        # Axis dimension annotations
        ax.text(x0 + w / 2, y0 - 0.035, ax_lbls[0], fontsize=8.0, color=INK, ha="center", va="top")
        ax.text(x0 - 0.03, y0 + h / 2, ax_lbls[1], fontsize=8.0, color=INK, ha="right", va="center")
        ax.text(x0 + w + (n_slices - 1) * dx + 0.03, y0 + h / 2 + (n_slices - 1) * dy * 0.5, ax_lbls[2], fontsize=8.0, fontweight="semibold", color=ec, ha="left", va="center")
        ax.text(0.50, y0 - 0.080, note, fontsize=7.9, color=MUTED, ha="center", va="center")

    draw_prism_slices(
        ax_a,
        x0=0.18,
        y0=0.625,
        w=0.48,
        h=0.155,
        dx=0.042,
        dy=0.022,
        n_slices=4,
        fc=TINT_BLUE,
        ec=BLUE,
        title="(C, F, T)",
        ax_lbls=("T", "F", "C"),
        note=_t(lang, "每层为单麦 F×T 语谱图", "Slice = single-mic F×T spec"),
    )

    # Bidirectional transpose arrow in the middle
    _arrow(ax_a, (0.20, 0.505), (0.20, 0.415), color=AMBER, lw=1.6, style="<|-|>", ms=10)
    ax_a.text(
        0.25,
        0.460,
        "np.transpose(X, (1, 2, 0))",
        fontsize=7.9,
        fontweight="semibold",
        color=AMBER,
        ha="left",
        va="center",
    )

    draw_prism_slices(
        ax_a,
        x0=0.18,
        y0=0.138,
        w=0.48,
        h=0.155,
        dx=0.042,
        dy=0.022,
        n_slices=4,
        fc=TINT_GREEN,
        ec=GREEN,
        title="(F, T, C)",
        ax_lbls=("C", "T", "F"),
        note=_t(lang, "每格为 C 维空间快拍 x[k,l]", "Cell = C-dim snapshot x[k,l]"),
    )
    add_panel_label(ax_a, _t(lang, "(a) 多通道 STFT 轴序切块", "(a) Multi-Channel STFT Layouts"), x=0.01, y=0.99, fontsize=10.2)

    # --- Panel (b): 2x2 NumPy / SciPy Numerical Traps Cheat Cards ---
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)

    traps = [
        (
            "01",
            RED,
            _t(lang, "复矩阵转置漏共轭", "Missing Conjugate on .T"),
            "A.T   # no conjugate",
            "A.conj().T   # Hermitian",
            _t(lang, "漏共轭导致导向相位反号、协方差出错", r"Flips steering phase & $\mathbf{R}_{xx}$"),
        ),
        (
            "02",
            AMBER,
            _t(lang, "rfft 单边谱能量漏乘 2", "rfft One-Sided Energy"),
            "np.sum(np.abs(X)**2) / N",
            "w=[1,2,...,2,1]; sum(w*|X|²)/N",
            _t(lang, "DC 与偶长 Nyquist 乘 1，其余频点乘 2", "Weight 1 at DC/Nyq, 2 inside"),
        ),
        (
            "03",
            PURPLE,
            _t(lang, "对角加载绝对量纲失配", "Unscaled Diagonal Loading"),
            "R + 1e-3 * np.eye(M)",
            "R + alpha * (np.trace(R)/M) * I",
            _t(lang, "迹相对加载随电平缩放（静音帧配底限）", "Trace-relative (+ silence floor)"),
        ),
        (
            "04",
            BLUE,
            _t(lang, "np.cov 默认去均值与轴序", "np.cov Defaults & Centering"),
            "np.cov(X)   # demeans, /(L-1)",
            "(X @ X.conj().T) / L  # 2nd mom",
            _t(lang, "区分零均值二阶矩与中心化样本协方差", "Explicit axis & zero-mean check"),
        ),
    ]

    coords = [(0.01, 0.51), (0.51, 0.51), (0.01, 0.02), (0.51, 0.02)]
    cw, ch = 0.48, 0.455
    badge_w = 0.044 if lang == "zh" else 0.064
    bad_lbl = _t(lang, "错", "Bad")
    good_lbl = _t(lang, "对", "Good")
    for (num, col, title, bad_code, good_code, note), (x0, y0) in zip(traps, coords):
        _card(ax_b, x0, y0, cw, ch, fc=AXES_BG, ec=col, lw=1.2, radius=0.025)
        add_step_badge(ax_b, x0 + 0.055, y0 + ch - 0.065, num, color=col, fontsize=8.0)
        ax_b.text(
            x0 + 0.115,
            y0 + ch - 0.065,
            title,
            fontsize=8.9,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
        )
        # Wrong snippet pill with clear status badge
        _card(ax_b, x0 + 0.026, y0 + ch * 0.48, cw - 0.052, ch * 0.24, fc=TINT_RED, ec=RED, lw=0.8, radius=0.015)
        _card(ax_b, x0 + 0.036, y0 + ch * 0.525, badge_w, ch * 0.15, fc=RED, ec=RED, lw=0.6, radius=0.010, zorder=4)
        ax_b.text(
            x0 + 0.036 + badge_w / 2.0,
            y0 + ch * 0.60,
            bad_lbl,
            fontsize=6.8,
            fontweight="semibold",
            color="#FFFFFF",
            ha="center",
            va="center",
            zorder=5,
        )
        ax_b.text(
            x0 + 0.048 + badge_w,
            y0 + ch * 0.60,
            bad_code,
            fontsize=6.55,
            family="monospace",
            color=RED,
            ha="left",
            va="center",
        )
        # Right snippet pill with clear status badge
        _card(ax_b, x0 + 0.026, y0 + ch * 0.20, cw - 0.052, ch * 0.24, fc=TINT_GREEN, ec=GREEN, lw=0.8, radius=0.015)
        _card(ax_b, x0 + 0.036, y0 + ch * 0.245, badge_w, ch * 0.15, fc=GREEN, ec=GREEN, lw=0.6, radius=0.010, zorder=4)
        ax_b.text(
            x0 + 0.036 + badge_w / 2.0,
            y0 + ch * 0.32,
            good_lbl,
            fontsize=6.8,
            fontweight="semibold",
            color="#FFFFFF",
            ha="center",
            va="center",
            zorder=5,
        )
        ax_b.text(
            x0 + 0.048 + badge_w,
            y0 + ch * 0.32,
            good_code,
            fontsize=6.55,
            family="monospace",
            color=GREEN,
            ha="left",
            va="center",
        )
        ax_b.text(
            x0 + 0.035,
            y0 + ch * 0.09,
            note,
            fontsize=7.8,
            color=MUTED,
            ha="left",
            va="center",
        )

    add_panel_label(ax_b, _t(lang, "(b) NumPy / SciPy 阵列信号处理四大高频数值陷阱", "(b) Four Frequent NumPy / SciPy Array Traps"), x=0.01, y=0.99, fontsize=10.2)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多通道 STFT 张量轴序与 NumPy / SciPy 数值实现速查",
            "Multi-Channel STFT Tensor Layouts & NumPy / SciPy Numerical Traps",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.03)
    return fig


# ===========================================================================
# 10. fig178_upstream_first_troubleshooting.png
# ===========================================================================
def build_fig178_upstream_first_troubleshooting(lang: str = "zh") -> matplotlib.figure.Figure:
    """Authoritative 6-stage upstream-first troubleshooting decision tree."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.4, 6.25))
    ax = fig.add_axes([0.015, 0.02, 0.97, 0.89])
    ax.axis("off")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)

    # Top golden rule banner
    _card(ax, 0.015, 0.925, 0.97, 0.062, fc=TINT_AMBER, ec=AMBER, lw=1.2, radius=0.018)
    ax.text(
        0.50,
        0.956,
        _t(
            lang,
            "上游优先排障铁律：先根治硬件削波、极性与时钟失步，再调下游算法参数（下游算子无法挽救上游物理失真）",
            "Upstream-First Rule: Fix hardware clipping, polarity, and clock drift before tuning downstream algorithms",
        ),
        fontsize=8.9,
        fontweight="semibold",
        color=INK,
        ha="center",
        va="center",
    )

    stages = [
        (
            "01",
            RED,
            TINT_RED,
            _t(lang, "硬件 / ADC 削波与极性反相", "Hardware / ADC Clipping & Polarity"),
            _t(lang, "核查：峰值 <-1 dBFS、麦间零滞后互相关极性、MEMS 密封垫圈", "Check: peak < -1 dBFS, zero-lag polarity, MEMS gasket seal"),
            _t(lang, "降 PGA 增益 / 校正 TDM 时隙与极性 / 排查声学漏气", "Lower PGA gain / fix TDM slot & polarity / seal acoustic leak"),
        ),
        (
            "02",
            AMBER,
            TINT_AMBER,
            _t(lang, "采样率漂移 SRO 与参考时延对齐", "Clock Drift (SRO) & Reference Delay"),
            _t(lang, "核查：跨麦相位斜率漂移、驱动 xrun 丢块、远端参考固定滞后", "Check: inter-mic phase drift, driver xruns, ref bulk delay"),
            _t(lang, "切统一硬件主时钟 / 启分数重采样 / 对齐采集参考缓冲", "Use shared master clock / frac resampler / align ref buffer"),
        ),
        (
            "03",
            PURPLE,
            TINT_PURPLE,
            _t(lang, "AEC 线性收敛与非线性残余", "AEC Linear Convergence & Nonlinear Tail"),
            _t(lang, "核查：单讲 ERLE 深度、双讲发散、扬声器饱和谐波与取点遗漏", "Check: single-talk ERLE, DT divergence, speaker harmonics"),
            _t(lang, "扩抽头盖住回声尾 / 校准参考取点 / 启用非线性 RES", "Extend taps over echo tail / fix ref tap / tune nonlinear RES"),
        ),
        (
            "04",
            BLUE,
            TINT_BLUE,
            _t(lang, "WPE 保护间隔与早反保护", "WPE Prediction Delay & Early Reflections"),
            _t(lang, "核查：直达声发闷、清辅音能量损失、静音段底噪突然抬升", "Check: muffled direct speech, consonant loss, silence boost"),
            _t(lang, "增大保护间隔 Δ 保早反 / 设时变功率下界 ε 防病态求逆", "Increase delay Δ for early refl. / floor variance ε in silence"),
        ),
        (
            "05",
            GREEN,
            TINT_GREEN,
            _t(lang, "DOA / 阵元标定与导向失配", "DOA / Array Calibration & Steering Mismatch"),
            _t(lang, "核查：空间谱镜像假峰、通道幅相一致性、阵元位置毫米公差", "Check: mirror/grating peaks, gain-phase match, position tol."),
            _t(lang, "重测通道幅相标定 / 区分对称歧义与混叠 / 核对 RTF 约束", "Recalibrate gain-phase / separate mirror vs alias / verify RTF"),
        ),
        (
            "06",
            CHARCOAL,
            TINT_NEUTRAL,
            _t(lang, "波束对角加载与后置降噪", "Beamformer Loading & Post-Filtering"),
            _t(lang, "核查：目标相消失真、低频白噪声放大 (WNG)、音乐噪声残留", "Check: target cancellation, low-f WNG drop, musical noise"),
            _t(lang, r"改用迹相对加载 $\alpha_{\mathrm{dl}}$ / 净化噪声协方差 / 调谱平滑系数", r"Use trace-relative $\alpha_{\mathrm{dl}}$ / clean $\mathbf{R}_{nn}$ / tune post-filter smooth"),
        ),
    ]

    # Column headers
    ax.text(0.24, 0.892, _t(lang, "主干诊断关卡（正常则向下推进）", r"Main Diagnostic Gate (Pass $\to$ Next)"), fontsize=8.8, fontweight="semibold", color=BLUE, ha="center", va="center")
    ax.text(0.76, 0.892, _t(lang, "异常分支 → 优先处置动作", r"Anomaly Branch $\to$ Action"), fontsize=8.8, fontweight="semibold", color=RED, ha="center", va="center")

    top_y = 0.865
    row_h = 0.118
    gap = 0.025

    for idx, (num, col, tint, title, metric, action) in enumerate(stages):
        y0 = top_y - (idx + 1) * row_h - idx * gap
        ym = y0 + row_h * 0.50

        # Left main diagnostic node
        _card(ax, 0.015, y0, 0.485, row_h, fc=AXES_BG, ec=col, lw=1.3, radius=0.018)
        add_step_badge(ax, 0.052, y0 + row_h * 0.68, num, color=col, fontsize=8.2)
        ax.text(
            0.095,
            y0 + row_h * 0.68,
            title,
            fontsize=9.1,
            fontweight="semibold",
            color=col,
            ha="left",
            va="center",
        )
        ax.text(
            0.032,
            y0 + row_h * 0.27,
            metric,
            fontsize=8.0,
            color=INK,
            ha="left",
            va="center",
        )

        # Horizontal anomaly arrow -> right action box
        _arrow(ax, (0.50, ym), (0.585, ym), color=RED, lw=1.35, ms=10.5)
        ax.text(
            0.542,
            ym + 0.024,
            _t(lang, "异常", "Fail"),
            fontsize=7.8,
            fontweight="semibold",
            color=RED,
            ha="center",
            va="center",
        )

        # Right action card
        _card(ax, 0.588, y0, 0.397, row_h, fc=tint, ec=col, lw=1.1, radius=0.018)
        ax.text(
            0.608,
            ym,
            action,
            fontsize=8.1,
            color=INK,
            ha="left",
            va="center",
        )

        # Vertical pass arrow to next stage
        if idx < len(stages) - 1:
            y_next_top = y0 - gap
            _arrow(ax, (0.24, y0), (0.24, y_next_top), color=GREEN, lw=1.45, ms=10.5)
            ax.text(
                0.285,
                y0 - gap * 0.5,
                _t(lang, "正常 ↓", "Pass"),
                fontsize=7.6,
                fontweight="semibold",
                color=GREEN,
                ha="left",
                va="center",
            )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "麦克风阵列系统六级上游优先排障决策树",
            "Six-Stage Upstream-First Troubleshooting Decision Tree for Microphone Arrays",
        ),
        y=0.975,
    )
    return fig


# ===========================================================================
# 11. fig179_matrix_products_schur.png
# ===========================================================================
def build_fig179_matrix_products_schur(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three matrix products (Hadamard/Kronecker/Khatri-Rao) + coarray + Schur complement."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.4, 5.15))
    gs = GridSpec(1, 2, width_ratios=[1.16, 1.0], wspace=0.10)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Matrix products color grids + 3-mic sparse -> 7-elem coarray ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.01, 0.02, 0.98, 0.95, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    def draw_mat(ax, x0, y0, cell, mat, colors_2d, title, dim_str):
        nrows, ncols = len(mat), len(mat[0])
        w, h = ncols * cell, nrows * cell
        ax.text(x0 + w / 2, y0 + h + 0.04, title, fontsize=8.6, fontweight="semibold", color=INK, ha="center", va="center")
        for r in range(nrows):
            for c_i in range(ncols):
                rx = x0 + c_i * cell
                ry = y0 + (nrows - 1 - r) * cell
                ax.add_patch(Rectangle((rx, ry), cell, cell, fc=colors_2d[r][c_i], ec=BORDER, lw=0.8, zorder=3))
                ax.text(rx + cell / 2, ry + cell / 2, str(mat[r][c_i]), fontsize=7.6, color=INK, ha="center", va="center", zorder=4)
        ax.text(x0 + w / 2, y0 - 0.032, dim_str, fontsize=7.6, color=MUTED, ha="center", va="center")

    # Inputs P and Q (2x2)
    P_mat = [[1, 2], [0, 3]]
    Q_mat = [[4, 5], [6, 7]]
    draw_mat(ax_a, 0.05, 0.74, 0.066, P_mat, [[TINT_BLUE, TINT_PURPLE], [TINT_BLUE, TINT_PURPLE]], r"$\mathbf{P}$", "2×2")
    draw_mat(ax_a, 0.24, 0.74, 0.066, Q_mat, [[TINT_GREEN, TINT_AMBER], [TINT_GREEN, TINT_AMBER]], r"$\mathbf{Q}$", "2×2")

    # Hadamard 2x2
    H_mat = [[4, 10], [0, 21]]
    draw_mat(ax_a, 0.45, 0.74, 0.066, H_mat, [[TINT_BLUE, TINT_AMBER], [TINT_BLUE, TINT_AMBER]], r"$\mathbf{P}\odot\mathbf{Q}$", _t(lang, "逐元素 2×2", "Hadamard 2×2"))

    # Khatri-Rao 4x2 (column-wise Kronecker)
    KR_mat = [[4, 10], [6, 14], [0, 15], [0, 21]]
    KR_col = [[TINT_BLUE, TINT_PURPLE]] * 4
    draw_mat(ax_a, 0.68, 0.60, 0.060, KR_mat, KR_col, r"$\mathbf{P}\diamond\mathbf{Q}$", _t(lang, "按列 4×2", "Khatri-Rao 4×2"))

    # Kronecker 4x4 (below P & Q on left)
    K_mat = [[4, 5, 8, 10], [6, 7, 12, 14], [0, 0, 12, 15], [0, 0, 18, 21]]
    K_col = [
        [TINT_BLUE, TINT_BLUE, TINT_PURPLE, TINT_PURPLE],
        [TINT_BLUE, TINT_BLUE, TINT_PURPLE, TINT_PURPLE],
        [TINT_GREEN, TINT_GREEN, TINT_AMBER, TINT_AMBER],
        [TINT_GREEN, TINT_GREEN, TINT_AMBER, TINT_AMBER],
    ]
    draw_mat(ax_a, 0.08, 0.39, 0.055, K_mat, K_col, r"$\mathbf{P}\otimes\mathbf{Q}$", _t(lang, "分块 Kronecker 4×4", "Kronecker 4×4"))

    # Bottom sub-card: Sparse coarray via vec(R_xx) = (A* diamond A) p + sigma^2 vec(I)
    _card(ax_a, 0.04, 0.05, 0.92, 0.27, fc=TINT_GREEN, ec=GREEN, lw=1.1, radius=0.025)
    ax_a.text(
        0.50,
        0.275,
        _t(
            lang,
            r"按列 Khatri-Rao 驱动虚拟协同阵：$\mathrm{vec}(\mathbf{R}_{xx})=(\mathbf{A}^*\diamond\mathbf{A})\mathbf{p}+\sigma^2\mathrm{vec}(\mathbf{I})$",
            r"Khatri-Rao Coarray: $\mathrm{vec}(\mathbf{R}_{xx})=(\mathbf{A}^*\diamond\mathbf{A})\mathbf{p}+\sigma^2\mathrm{vec}(\mathbf{I})$",
        ),
        fontsize=7.7,
        fontweight="semibold",
        color=GREEN,
        ha="center",
        va="center",
    )
    # Physical 3-mic sparse array {0, 1, 3}d
    ax_a.text(0.07, 0.195, _t(lang, "3 物理阵元", "3 phys mics"), fontsize=7.6, color=BLUE, ha="left", va="center")
    for k in range(-3, 4):
        px = 0.36 + (k + 3) * 0.092
        if k in (0, 1, 3):
            ax_a.scatter([px], [0.195], color=BLUE, s=46, zorder=5)
        else:
            ax_a.scatter([px], [0.195], facecolors="none", edgecolors=BORDER, s=30, ls="--", zorder=4)
    # Virtual 7-element contiguous ULA {-3..+3}d
    ax_a.text(0.07, 0.11, _t(lang, "7 连续虚拟阵", "7 virtual ULA"), fontsize=7.6, color=GREEN, fontweight="semibold", ha="left", va="center")
    for k in range(-3, 4):
        px = 0.36 + (k + 3) * 0.092
        ax_a.scatter([px], [0.11], color=GREEN, marker="s", s=44, zorder=5)
        ax_a.text(px, 0.068, f"{k:+d}d" if k != 0 else "0", fontsize=7.2, color=INK, ha="center", va="center")
    add_panel_label(ax_a, _t(lang, "(a) 三大矩阵积映射与稀疏虚拟协同阵", "(a) Matrix Products & Sparse Coarray"), x=0.01, y=0.99, fontsize=10.1)

    # --- Panel (b): 2x2 Block Gaussian Elimination -> Schur Complement ---
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    _card(ax_b, 0.01, 0.02, 0.98, 0.95, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    def draw_block2x2(ax, x0, y0, bw, bh, labels, fills, ecs, header):
        ax.text(x0 + bw, y0 + 2 * bh + 0.036, header, fontsize=8.6, fontweight="semibold", color=INK, ha="center", va="center")
        pos_list = [(x0, y0 + bh), (x0 + bw, y0 + bh), (x0, y0), (x0 + bw, y0)]
        for (px, py), lbl, fc, ec in zip(pos_list, labels, fills, ecs):
            ax.add_patch(Rectangle((px, py), bw, bh, fc=fc, ec=ec, lw=1.25, zorder=3))
            ax.text(px + bw / 2, py + bh / 2, lbl, fontsize=8.4, fontweight="semibold", color=INK, ha="center", va="center", zorder=4)

    # Step 1: Original block matrix M
    add_step_badge(ax_b, 0.09, 0.85, "01", color=BLUE, fontsize=8.0)
    draw_block2x2(
        ax_b,
        0.18,
        0.72,
        0.16,
        0.095,
        [r"$\mathbf{A}$", r"$\mathbf{B}$", r"$\mathbf{C}$", r"$\mathbf{D}$"],
        [TINT_BLUE, TINT_PURPLE, TINT_AMBER, TINT_NEUTRAL],
        [BLUE, PURPLE, AMBER, CHARCOAL],
        _t(lang, "原 2×2 分块阵 M", "Original 2×2 Block M"),
    )
    ax_b.text(0.55, 0.82, _t(lang, "目标：消去左下块 C\n解耦两子块依赖", "Goal: eliminate C\nto decouple blocks"), fontsize=8.2, color=MUTED, ha="left", va="center", linespacing=1.25)

    # Step 2: Left-multiply elimination matrix (drawn cleanly with block cells)
    _arrow(ax_b, (0.34, 0.715), (0.34, 0.648), color=CHARCOAL, lw=1.35, ms=9.5)
    add_step_badge(ax_b, 0.09, 0.555, "02", color=AMBER, fontsize=8.0)
    _card(ax_b, 0.16, 0.465, 0.78, 0.175, fc=TINT_AMBER, ec=AMBER, lw=1.15, radius=0.022)
    ax_b.text(
        0.19,
        0.595,
        _t(lang, "左乘下三角消元阵：", "Left-multiply L:"),
        fontsize=8.3,
        fontweight="semibold",
        color=AMBER,
        ha="left",
        va="center",
    )
    # Mini 2x2 elimination matrix on the right of Step 2
    ex0, ey0, ebw, ebh = 0.56, 0.485, 0.165, 0.068
    for (px, py), lbl in zip(
        [(ex0, ey0 + ebh), (ex0 + ebw, ey0 + ebh), (ex0, ey0), (ex0 + ebw, ey0)],
        [r"$\mathbf{I}$", r"$\mathbf{0}$", r"$-\mathbf{C}\mathbf{A}^{-1}$", r"$\mathbf{I}$"],
    ):
        ax_b.add_patch(Rectangle((px, py), ebw, ebh, fc=AXES_BG, ec=AMBER, lw=1.0, zorder=4))
        ax_b.text(px + ebw / 2, py + ebh / 2, lbl, fontsize=8.0, color=INK, ha="center", va="center", zorder=5)
    ax_b.text(
        0.19,
        0.522,
        _t(lang, r"行2 $\leftarrow$ 行2 − $\mathbf{C}\mathbf{A}^{-1}$ · 行1", r"Row2 $\leftarrow$ Row2 − $\mathbf{C}\mathbf{A}^{-1}$ Row1"),
        fontsize=8.0,
        color=INK,
        ha="left",
        va="center",
    )

    # Step 3: Upper block-triangular result exposing Schur complement S
    _arrow(ax_b, (0.34, 0.462), (0.34, 0.415), color=GREEN, lw=1.45, ms=10.0)
    add_step_badge(ax_b, 0.09, 0.285, "03", color=GREEN, fontsize=8.0)
    draw_block2x2(
        ax_b,
        0.16,
        0.185,
        0.24,
        0.090,
        [r"$\mathbf{A}$", r"$\mathbf{B}$", r"$\mathbf{0}$", r"$\mathbf{S}=\mathbf{D}-\mathbf{C}\mathbf{A}^{-1}\mathbf{B}$"],
        [TINT_BLUE, TINT_PURPLE, AXES_BG, TINT_GREEN],
        [BLUE, PURPLE, BORDER, GREEN],
        _t(lang, "消元结果（右下角即舒尔补 S）", "Eliminated Form (Schur S)"),
    )
    ax_b.text(
        0.68,
        0.28,
        _t(lang, "精确消零！\nS 凝聚全部耦合效应", "Exact zero block!\nS captures coupling"),
        fontsize=8.0,
        fontweight="semibold",
        color=GREEN,
        ha="left",
        va="center",
        linespacing=1.22,
    )

    # Bottom corollaries strip
    _card(ax_b, 0.04, 0.045, 0.92, 0.115, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.02)
    ax_b.text(
        0.50,
        0.102,
        _t(
            lang,
            r"核心推论：$\det\mathbf{M}=\det\mathbf{A}\det\mathbf{S}$； $\mathbf{A}\succ\mathbf{0}$ 时 $\mathbf{M}\succeq\mathbf{0}\Leftrightarrow\mathbf{S}\succeq\mathbf{0}$（CRLB / LMI）",
            r"Results: $\det\mathbf{M}=\det\mathbf{A}\det\mathbf{S}$; for $\mathbf{A}\succ\mathbf{0}$, $\mathbf{M}\succeq\mathbf{0}\Leftrightarrow\mathbf{S}\succeq\mathbf{0}$ (CRLB/LMI)",
        ),
        fontsize=7.7,
        color=INK,
        ha="center",
        va="center",
    )
    add_panel_label(ax_b, _t(lang, "(b) 2×2 分块高斯消元导出舒尔补", r"(b) Block Elimination $\to$ Schur Complement"), x=0.01, y=0.99, fontsize=10.1)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "阵列矩阵三大乘积（Hadamard / Kronecker / Khatri-Rao）与舒尔补导出",
            "Matrix Products (Hadamard, Kronecker, Khatri-Rao) & Schur Complement",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.875, bottom=0.03)
    return fig


# ===========================================================================
# 12. fig180_is_div_heavy_tail_hungarian.png
# ===========================================================================
def build_fig180_is_div_heavy_tail_hungarian(lang: str = "zh") -> matplotlib.figure.Figure:
    """2x2 panorama: IS/KL/L2 divergences, heavy-tail speech PDFs, EKF/UKF/PF, Hungarian."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.4, 6.25))
    gs = GridSpec(2, 2, wspace=0.22, hspace=0.34)

    # --- (a) Euclidean vs KL vs Itakura-Saito divergence ---
    ax_a = fig.add_subplot(gs[0, 0])
    _style_axis(ax_a)
    v = 1.0
    v_hat = np.linspace(0.22, 2.8, 300)
    d_euc = 0.5 * (v - v_hat) ** 2
    d_kl = v * np.log(v / v_hat) - v + v_hat
    d_is = (v / v_hat) - np.log(v / v_hat) - 1.0

    ax_a.plot(v_hat, d_is, color=BLUE, ls="-", lw=2.1, label=_t(lang, "IS 散度（尺度不变）", "IS div (scale-inv.)"))
    ax_a.plot(v_hat, d_kl, color=AMBER, ls="-.", lw=1.9, label=_t(lang, "广义 KL 散度", "Generalized KL"))
    ax_a.plot(v_hat, d_euc, color=MUTED, ls="--", lw=1.8, label=_t(lang, r"欧氏距离 $\frac{1}{2}(v-\hat{v})^2$", r"Euclidean $\frac{1}{2}(v-\hat{v})^2$"))
    ax_a.axvline(1.0, color=GREEN, ls=":", lw=1.1)
    ax_a.scatter([1.0], [0.0], color=GREEN, s=42, zorder=5)

    add_callout_box(
        ax_a,
        _t(lang, "低估惩罚极陡\n保护弱高频成分", "Steep under-est. penalty\npreserves weak bins"),
        xy=(0.35, (1 / 0.35) - math.log(1 / 0.35) - 1),
        xytext=(1.18, 1.88),
        color=BLUE,
        fontsize=8.0,
        rad=-0.16,
    )
    ax_a.set_xlim(0.2, 2.8)
    ax_a.set_ylim(-0.08, 2.75)
    ax_a.set_xlabel(_t(lang, r"模型功率谱估计  $\hat{v}$  （真值 $v = 1$）", r"Model power estimate  $\hat{v}$  (true $v = 1$)"))
    ax_a.set_ylabel(_t(lang, r"散度值  $D(v \parallel \hat{v})$", r"Divergence  $D(v \parallel \hat{v})$"))
    ax_a.legend(loc="upper right", frameon=True, fontsize=7.9, borderpad=0.3)
    add_panel_label(ax_a, _t(lang, "(a) 欧氏 / KL / Itakura-Saito 散度", "(a) L2 vs. KL vs. Itakura-Saito"), x=0.0, y=1.03, fontsize=10.0)

    # --- (b) Gaussian vs heavy-tailed Laplace & Generalized Gaussian (unit variance) ---
    ax_b = fig.add_subplot(gs[0, 1])
    _style_axis(ax_b)
    x = np.linspace(-4.2, 4.2, 500)

    def ggd_unit_var(vals: np.ndarray, beta: float) -> np.ndarray:
        alpha = math.sqrt(math.gamma(1.0 / beta) / math.gamma(3.0 / beta))
        return (beta / (2.0 * alpha * math.gamma(1.0 / beta))) * np.exp(-((np.abs(vals) / alpha) ** beta))

    p_gauss = ggd_unit_var(x, 2.0)
    p_lap = ggd_unit_var(x, 1.0)
    p_super = ggd_unit_var(x, 0.65)

    ax_b.plot(x, p_gauss, color=MUTED, ls="--", lw=1.8, label=_t(lang, "高斯分布 (β=2)", "Gaussian (β=2)"))
    ax_b.plot(x, p_lap, color=BLUE, ls="-", lw=2.0, label=_t(lang, "拉普拉斯 (β=1, 语音)", "Laplace (β=1, speech)"))
    ax_b.plot(x, p_super, color=PURPLE, ls="-.", lw=1.9, label=_t(lang, "超高斯 GGD (β=0.65)", "Super-Gaussian (β=0.65)"))

    ax_b.fill_between(x, p_gauss, p_lap, where=(np.abs(x) > 2.2), color=TINT_PURPLE, alpha=0.85, zorder=1)
    add_callout_box(
        ax_b,
        _t(lang, "零点尖峰 + 重尾\n打破高斯旋转模糊", "Sharp peak & heavy tail\nBreaks Gaussian ambiguity"),
        xy=(2.75, float(ggd_unit_var(np.array([2.75]), 1.0)[0])),
        xytext=(1.15, 0.86),
        color=PURPLE,
        fontsize=8.0,
        rad=-0.16,
    )
    ax_b.set_xlim(-4.2, 4.2)
    ax_b.set_ylim(0.0, 1.54)
    ax_b.set_xlabel(_t(lang, "标准化幅度  x  （等方差 σ² = 1）", "Normalized amplitude  x  (unit var σ² = 1)"))
    ax_b.set_ylabel(_t(lang, "概率密度  p(x)", "Density  p(x)"))
    ax_b.legend(loc="upper left", frameon=True, fontsize=7.9, borderpad=0.3)
    add_panel_label(ax_b, _t(lang, "(b) 高斯 vs 语音重尾分布", "(b) Gaussian vs. Heavy-Tailed Speech"), x=0.0, y=1.03, fontsize=10.0)

    # --- (c) Nonlinear polar->Cartesian propagation: EKF vs UKF vs PF ---
    ax_c = fig.add_subplot(gs[1, 0])
    _style_axis(ax_c)
    rng = np.random.default_rng(1805)
    r_mu, th_mu = 2.2, math.radians(52.0)
    r_std, th_std = 0.08, math.radians(24.0)

    # True Monte Carlo / PF particles
    n_mc = 420
    r_s = rng.normal(r_mu, r_std, n_mc)
    th_s = rng.normal(th_mu, th_std, n_mc)
    xs = r_s * np.cos(th_s)
    ys = r_s * np.sin(th_s)
    pf_mean = np.array([xs.mean(), ys.mean()])

    # EKF linearized mean & covariance
    ekf_mean = np.array([r_mu * math.cos(th_mu), r_mu * math.sin(th_mu)])
    J_mat = np.array(
        [
            [math.cos(th_mu), -r_mu * math.sin(th_mu)],
            [math.sin(th_mu), r_mu * math.cos(th_mu)],
        ]
    )
    P_pol = np.diag([r_std ** 2, th_std ** 2])
    P_ekf = J_mat @ P_pol @ J_mat.T

    # UKF 5 sigma points (n=2, kappa=1 -> lambda=1, scale=sqrt(3))
    n_dim, lam_u = 2, 1.0
    scale = math.sqrt(n_dim + lam_u)
    L_pol = np.linalg.cholesky(P_pol)
    sig_pol = [np.array([r_mu, th_mu])]
    for i in range(n_dim):
        sig_pol.append(np.array([r_mu, th_mu]) + scale * L_pol[:, i])
        sig_pol.append(np.array([r_mu, th_mu]) - scale * L_pol[:, i])
    w_u = np.array([lam_u / (n_dim + lam_u)] + [0.5 / (n_dim + lam_u)] * (2 * n_dim))
    sig_xy = np.array([[p[0] * math.cos(p[1]), p[0] * math.sin(p[1])] for p in sig_pol])
    ukf_mean = w_u @ sig_xy
    diffs = sig_xy - ukf_mean
    P_ukf = (diffs * w_u[:, None]).T @ diffs

    def plot_cov_ellipse(ax, mean, cov, col, ls, label, n_std=1.8):
        eigvals, eigvecs = np.linalg.eigh(cov)
        order = eigvals.argsort()[::-1]
        eigvals, eigvecs = eigvals[order], eigvecs[:, order]
        ang = math.degrees(math.atan2(eigvecs[1, 0], eigvecs[0, 0]))
        w_e = 2 * n_std * math.sqrt(max(eigvals[0], 1e-9))
        h_e = 2 * n_std * math.sqrt(max(eigvals[1], 1e-9))
        ax.add_patch(Ellipse(mean, w_e, h_e, angle=ang, fc="none", ec=col, lw=1.85, ls=ls, zorder=5, label=label))

    ax_c.scatter(xs, ys, s=9, color=BLUE, alpha=0.28, edgecolors="none", zorder=2, label=_t(lang, "PF 粒子集（真弯月）", "PF particles (true arc)"))
    plot_cov_ellipse(ax_c, ekf_mean, P_ekf, RED, "--", _t(lang, "EKF 一阶线性化椭圆", "EKF linearized ellipse"))
    plot_cov_ellipse(ax_c, ukf_mean, P_ukf, GREEN, "-", _t(lang, "UKF Sigma 点椭圆", "UKF sigma-point ellipse"))
    ax_c.scatter(sig_xy[:, 0], sig_xy[:, 1], color=GREEN, marker="D", s=34, edgecolor="#FFFFFF", lw=0.7, zorder=6)
    ax_c.scatter([ekf_mean[0]], [ekf_mean[1]], color=RED, marker="x", s=50, lw=1.8, zorder=7)
    ax_c.scatter([pf_mean[0]], [pf_mean[1]], color=BLUE, marker="o", s=36, edgecolor="#FFFFFF", lw=0.8, zorder=7)

    ax_c.set_xlim(-1.05, 2.85)
    ax_c.set_ylim(-0.85, 2.95)
    ax_c.set_xlabel(_t(lang, "笛卡尔坐标  x = r cos θ (m)", "Cartesian  x = r cos θ (m)"))
    ax_c.set_ylabel(_t(lang, "y = r sin θ (m)", "y = r sin θ (m)"))
    ax_c.legend(loc="lower left", frameon=True, fontsize=7.6, borderpad=0.28)
    add_panel_label(ax_c, _t(lang, "(c) 非线性变换：EKF vs UKF vs PF", "(c) Nonlinear Propagation: EKF / UKF / PF"), x=0.0, y=1.03, fontsize=10.0)

    # --- (d) 3x3 Cost Matrix Hungarian Optimal Assignment vs Greedy Trap ---
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.axis("off")
    ax_d.set_xlim(0.0, 1.0)
    ax_d.set_ylim(0.0, 1.0)
    _card(ax_d, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    C = np.array([[1, 2, 9], [2, 8, 5], [7, 6, 3]], dtype=int)
    best_perm = min(itertools.permutations(range(3)), key=lambda p: sum(int(C[r, p[r]]) for r in range(3)))
    opt_set = {(r, best_perm[r]) for r in range(3)}  # (0,1)=2, (1,0)=2, (2,2)=3 -> sum = 7
    opt_cost = sum(int(C[r, c_i]) for r, c_i in opt_set)
    # Greedy picks global min (0,0)=1, then (2,2)=3, forced into (1,1)=8 -> sum = 12
    greedy_set = {(0, 0), (1, 1), (2, 2)}
    greedy_cost = sum(int(C[r, c_i]) for r, c_i in greedy_set)

    gx0, gy0 = 0.21, 0.30
    cw, ch = 0.195, 0.185
    row_lbls = [_t(lang, "参考 1", "Ref 1"), _t(lang, "参考 2", "Ref 2"), _t(lang, "参考 3", "Ref 3")]
    col_lbls = [_t(lang, "槽 1", "Hyp 1"), _t(lang, "槽 2", "Hyp 2"), _t(lang, "槽 3", "Hyp 3")]

    for j in range(3):
        ax_d.text(gx0 + (j + 0.5) * cw, gy0 + 3 * ch + 0.048, col_lbls[j], fontsize=8.4, fontweight="semibold", color=MUTED, ha="center", va="center")
    for i in range(3):
        ax_d.text(gx0 - 0.035, gy0 + (2 - i + 0.5) * ch, row_lbls[i], fontsize=8.4, fontweight="semibold", color=MUTED, ha="right", va="center")

    for i in range(3):
        for j in range(3):
            rx = gx0 + j * cw
            ry = gy0 + (2 - i) * ch
            in_opt = (i, j) in opt_set
            in_greedy = (i, j) in greedy_set
            fc = TINT_GREEN if in_opt else (TINT_RED if in_greedy else TINT_NEUTRAL)
            ec = GREEN if in_opt else (RED if in_greedy else BORDER)
            lw = 2.0 if in_opt else (1.35 if in_greedy else 0.9)
            ls = "-" if in_opt else ("--" if in_greedy else "-")
            ax_d.add_patch(Rectangle((rx + 0.008, ry + 0.008), cw - 0.016, ch - 0.016, fc=fc, ec=ec, lw=lw, ls=ls, zorder=3))
            ax_d.text(
                rx + cw / 2,
                ry + ch / 2,
                str(C[i, j]),
                fontsize=11.0,
                fontweight="semibold" if (in_opt or in_greedy) else "normal",
                color=GREEN if in_opt else (RED if in_greedy else INK),
                ha="center",
                va="center",
                zorder=4,
            )

    # Right legend badges inside panel (d)
    _card(ax_d, 0.815, 0.62, 0.15, 0.21, fc=TINT_GREEN, ec=GREEN, lw=1.4, radius=0.02)
    ax_d.text(0.89, 0.725, _t(lang, f"匈牙利\n最优\n={opt_cost}", f"Hung.\nOpt\n={opt_cost}"), fontsize=7.9, fontweight="semibold", color=GREEN, ha="center", va="center", linespacing=1.18)

    _card(ax_d, 0.815, 0.34, 0.15, 0.21, fc=TINT_RED, ec=RED, lw=1.2, ls="--", radius=0.02)
    ax_d.text(0.89, 0.445, _t(lang, f"贪心\n陷阱\n={greedy_cost}", f"Greedy\nTrap\n={greedy_cost}"), fontsize=7.9, fontweight="semibold", color=RED, ha="center", va="center", linespacing=1.18)

    # Bottom explanation strip
    _card(ax_d, 0.04, 0.05, 0.92, 0.19, fc=TINT_NEUTRAL, ec=BORDER, lw=0.95, radius=0.02)
    ax_d.text(
        0.50,
        0.145,
        _t(
            lang,
            f"匈牙利选 (1→2, 2→1, 3→3) 总代价 2+2+3={opt_cost}；\n贪心先抢 (1→1)=1 被迫承受 (2→2)=8，总代价={greedy_cost}",
            f"Hungarian picks (1$\\to$2, 2$\\to$1, 3$\\to$3): cost 2+2+3 = {opt_cost};\nGreedy grabs (1$\\to$1)=1, forced into (2$\\to$2)=8: cost = {greedy_cost}",
        ),
        fontsize=7.9,
        color=INK,
        ha="center",
        va="center",
        linespacing=1.28,
    )
    add_panel_label(ax_d, _t(lang, "(d) 3×3 代价矩阵匈牙利最优指派", "(d) 3×3 Hungarian Optimal Assignment"), x=0.0, y=1.02, fontsize=10.0)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "高阶统计与指派全景：散度、重尾先验、非线性滤波与匈牙利匹配",
            "Advanced Statistics & Assignment: Divergences, Heavy Tails, Filtering, and Matching",
        ),
        y=0.985,
    )
    fig.subplots_adjust(left=0.075, right=0.98, top=0.895, bottom=0.085)
    return fig


# ===========================================================================
# Canonical Part-4 Figure Registry
# ===========================================================================
FIGURE_FUNCS: list[tuple[str, Callable[[str], matplotlib.figure.Figure]]] = [
    ("fig169_danse_update_convergence.png", build_fig169_danse_update_convergence),
    ("fig170_wasn_topology_comm_latency.png", build_fig170_wasn_topology_comm_latency),
    ("fig171_tetrahedron_foa_open_rigid_eq.png", build_fig171_tetrahedron_foa_open_rigid_eq),
    ("fig172_ambisonic_head_tracking_rt.png", build_fig172_ambisonic_head_tracking_rt),
    ("fig173_wearable_bsm_phase_collapse.png", build_fig173_wearable_bsm_phase_collapse),
    ("fig174_binaural_mvdr_collapse_beta.png", build_fig174_binaural_mvdr_collapse_beta),
    ("fig175_tse_concat_film_crossattn.png", build_fig175_tse_concat_film_crossattn),
    ("fig176_der_overlap_eend_attractors.png", build_fig176_der_overlap_eend_attractors),
    ("fig177_stft_tensor_numpy_traps.png", build_fig177_stft_tensor_numpy_traps),
    ("fig178_upstream_first_troubleshooting.png", build_fig178_upstream_first_troubleshooting),
    ("fig179_matrix_products_schur.png", build_fig179_matrix_products_schur),
    ("fig180_is_div_heavy_tail_hungarian.png", build_fig180_is_div_heavy_tail_hungarian),
]
FIGURE_BUILDERS = FIGURE_FUNCS
