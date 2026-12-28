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
        FS_LABEL,
        FS_TITLE,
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
        connect_nodes,
        draw_auto_box,
        place_top_legend,
        set_clean_suptitle,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        FS_LABEL,
        FS_TITLE,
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
        connect_nodes,
        draw_auto_box,
        place_top_legend,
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
    fig = plt.figure(figsize=(8.9, 5.45))
    gs = GridSpec(1, 2, width_ratios=[1.36, 1.04], wspace=0.14)
    ax_plot = fig.add_subplot(gs[0, 0])
    ax_card = fig.add_subplot(gs[0, 1])

    c = 0.62
    R = np.array([[1.0, c, c], [c, 1.0, c], [c, c, 1.0]], dtype=float)
    r_xs = np.array([1.2, 0.85, 0.55], dtype=float)
    w_star = np.linalg.solve(R, r_xs)

    def excess_mse(w: np.ndarray) -> float:
        diff = w - w_star
        return max(float(diff @ R @ diff), 1e-12)

    n_rounds = 24
    rounds = np.arange(n_rounds + 1)
    w0 = np.array([0.05, 0.05, 0.05], dtype=float)

    # 1. Sequential DANSE
    w_seq = w0.copy()
    err_seq = [excess_mse(w_seq)]
    for _ in range(n_rounds):
        for u in range(3):
            other = sum(R[u, v] * w_seq[v] for v in range(3) if v != u)
            w_seq[u] = (r_xs[u] - other) / R[u, u]
        err_seq.append(excess_mse(w_seq))

    # 2. Simultaneous Jacobi DANSE (diverges)
    w_jac = w0.copy()
    err_jac = [excess_mse(w_jac)]
    for _ in range(n_rounds):
        w_new = np.zeros(3)
        for u in range(3):
            other = sum(R[u, v] * w_jac[v] for v in range(3) if v != u)
            w_new[u] = (r_xs[u] - other) / R[u, u]
        w_jac = w_new
        err_jac.append(excess_mse(w_jac))

    # 3. Relaxed / damped simultaneous rS-DANSE+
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

    # 4. Asynchronous rA-DANSE+
    rng = np.random.default_rng(1310)
    w_asy = w0.copy()
    err_asy = [excess_mse(w_asy)]
    for k in range(n_rounds):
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
        rounds, err_seq, color=BLUE, ls="-", marker="o", markersize=4.4, markevery=3, lw=2.0,
        label=_t(lang, "顺序轮询 (Seq.)", "Sequential"),
    )
    ax_plot.plot(
        rounds, err_jac, color=RED, ls="--", marker="s", markersize=4.4, markevery=3, lw=1.9,
        label=_t(lang, "同时更新 (Jacobi)", "Simul. Jacobi"),
    )
    ax_plot.plot(
        rounds, err_rel, color=GREEN, ls="-.", marker="^", markersize=4.8, markevery=3, lw=1.9,
        label=_t(lang, "松弛阻尼 (rS+)", "Relaxed (rS+)"),
    )
    ax_plot.plot(
        rounds, err_asy, color=AMBER, ls=":", marker="D", markersize=4.2, markevery=3, lw=2.0,
        label=_t(lang, "异步更新 (rA+)", "Async (rA+)"),
    )

    ax_plot.axhline(1e-6, color=MUTED, ls=":", lw=0.9, alpha=0.8)
    ax_plot.text(
        23.5, 2.4e-6,
        _t(lang, "集中式最优区", "Centralized opt."),
        fontsize=9.6, color=MUTED, va="bottom", ha="right",
    )

    add_callout_box(
        ax_plot,
        _t(lang, "双向同时切换\n过冲振荡发散", "Simultaneous switch\novershoots & diverges"),
        xy=(14, err_jac[14]),
        xytext=(0.8, 3.0e2),
        color=RED,
        fontsize=9.6,
        rad=-0.16,
    )
    add_callout_box(
        ax_plot,
        _t(lang, "单调逼近全局最优", "Monotone descent\nto global opt."),
        xy=(6, err_seq[6]),
        xytext=(10.5, 1.5e-4),
        color=BLUE,
        fontsize=9.6,
        rad=0.16,
    )

    ax_plot.set_xlim(-0.5, n_rounds + 0.5)
    ax_plot.set_ylim(2e-8, 3e4)
    ax_plot.set_xlabel(_t(lang, "全局迭代轮次 i", "Global iteration round i"), fontsize=FS_LABEL)
    ax_plot.set_ylabel(_t(lang, "超额均方误差 J(w) - J*", "Excess MSE J(w) - J*"), fontsize=FS_LABEL)
    ax_plot.set_title(_t(lang, "(a) 四类协议超额 MSE 收敛曲线", "(a) Excess MSE Convergence"), fontsize=FS_TITLE)
    place_top_legend(ax_plot, ncol=2, fontsize=9.6)

    # Panel (b): Protocol mechanism comparison cards
    ax_card.axis("off")
    ax_card.set_xlim(0.0, 1.0)
    ax_card.set_ylim(0.0, 1.0)
    ax_card.set_title(_t(lang, "(b) 更新机制与稳定性条件", "(b) Update Mechanism & Stability"), fontsize=FS_TITLE, pad=10)

    cards = [
        (
            "01", BLUE, TINT_BLUE,
            _t(lang, "顺序轮询（Sequential）", "Sequential (Token)"),
            _t(lang, "单节点轮流更新；严格单调不增\n无震荡风险，节点多时轮转偏慢",
               "1 node/step; strictly monotone\nNo oscillation; slower for large U"),
        ),
        (
            "02", RED, TINT_RED,
            _t(lang, "同时更新（Jacobi）", "Simultaneous (Jacobi)"),
            _t(lang, "全网并行求解但远端输入同步跳变\n强耦合谱半径 >1，易过冲发散",
               "All nodes switch; stale remote input\nStrong coupling (ρ > 1) diverges"),
        ),
        (
            "03", GREEN, TINT_GREEN,
            _t(lang, "松弛阻尼（rS-DANSE+）", "Relaxed (rS-DANSE+)"),
            _t(lang, "先对齐基底再按 $\\alpha_i$ 凸混合\n需 $\\alpha_i\\to 0$ 且 $\\sum\\alpha_i=\\infty$",
               "Align subspace then damp by $\\alpha_i$\nNeeds $\\alpha_i\\to 0$ & $\\sum\\alpha_i=\\infty$"),
        ),
        (
            "04", AMBER, TINT_AMBER,
            _t(lang, "异步更新（rA-DANSE+）", "Async (rA-DANSE+)"),
            _t(lang, "参数错峰更新，音频时钟须同步\n更新过稀疏会导致步长和停滞",
               "Staggered weights; sync sample clk\nToo sparse updates stall if $\\sum\\alpha_i<\\infty$"),
        ),
    ]

    top_y = 0.98
    card_h = 0.222
    gap = 0.030
    for idx, (num, col, tint, title, body) in enumerate(cards):
        y0 = top_y - (idx + 1) * card_h - idx * gap
        _card(ax_card, 0.01, y0, 0.98, card_h, fc=tint, ec=col, lw=1.15, radius=0.025)
        add_step_badge(ax_card, 0.095, y0 + card_h * 0.74, num, color=col, fontsize=9.6)
        ax_card.text(
            0.185, y0 + card_h * 0.74, title,
            fontsize=9.8, fontweight="semibold", color=col, va="center", ha="left",
        )
        ax_card.text(
            0.05, y0 + card_h * 0.28, body,
            fontsize=9.6, color=INK, va="center", ha="left", linespacing=1.22,
        )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "分布式 DANSE 四种更新协议的收敛行为与稳定性条件",
            "Convergence & Stability of Four Distributed DANSE Update Protocols",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.085, right=0.985, top=0.75, bottom=0.11)
    return fig


# ===========================================================================
# 2. fig170_wasn_topology_comm_latency.png
# ===========================================================================
def build_fig170_wasn_topology_comm_latency(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three WASN topologies: fully connected, star (exact boundary arrows), and tree TI-DANSE."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 5.75))
    gs = GridSpec(2, 3, height_ratios=[1.48, 1.08], wspace=0.10, hspace=0.08)

    # Helper to draw clean circle-boundary-to-circle-boundary segment (never crosses node text!)
    def connect_line(ax: plt.Axes, p1: tuple[float, float], r1: float, p2: tuple[float, float], r2: float, **kw) -> None:
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        d = math.hypot(dx, dy)
        if d <= r1 + r2 + 1e-6:
            return
        ux, uy = dx / d, dy / d
        ax.plot([p1[0] + ux * r1, p2[0] - ux * r2], [p1[1] + uy * r1, p2[1] - uy * r2], **kw)

    # --- Panel (a): Fully connected (equal aspect, u1 safely inside outer card) ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    ax_a.set_aspect("equal")
    _card(ax_a, 0.02, 0.02, 0.96, 0.96, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    angles = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, 6, endpoint=False)
    r_hex = 0.285
    r_node = 0.078
    hex_pts = [(0.50 + r_hex * np.cos(a), 0.55 + r_hex * np.sin(a)) for a in angles]
    for i in range(6):
        for j in range(i + 1, 6):
            is_u1 = i == 0
            connect_line(
                ax_a, hex_pts[i], r_node + 0.006, hex_pts[j], r_node + 0.006,
                color=BLUE if is_u1 else BORDER,
                lw=1.45 if is_u1 else 0.95,
                alpha=0.92 if is_u1 else 0.70,
                zorder=2,
            )
    for idx, (px, py) in enumerate(hex_pts):
        fc = BLUE if idx == 0 else TINT_BLUE
        tc = "#FFFFFF" if idx == 0 else BLUE
        ax_a.add_patch(Circle((px, py), r_node, fc=fc, ec=BLUE, lw=1.35, zorder=4))
        ax_a.text(px, py, f"$u_{idx + 1}$", fontsize=9.8, fontweight="semibold", color=tc, ha="center", va="center", zorder=5)

    ax_a.text(
        0.50, 0.085,
        _t(lang, "所有节点两两直连广播", "All-to-all direct broadcast"),
        fontsize=9.7, color=MUTED, ha="center", va="center",
    )
    ax_a.set_title(_t(lang, "(a) 全连接完全图", "(a) Fully Connected"), fontsize=FS_TITLE, pad=6)

    # --- Panel (b): Star / Fusion Center (strictly equal aspect + plot_style.connect_nodes!) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    ax_b.set_aspect("equal")
    _card(ax_b, 0.02, 0.02, 0.96, 0.96, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    center = (0.50, 0.54)
    r_fc = 0.125
    r_out = 0.075
    r_star = 0.315
    outer_ang = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, 5, endpoint=False)
    outer_pts = [(center[0] + r_star * np.cos(a), center[1] + r_star * np.sin(a)) for a in outer_ang]

    for px, py in outer_pts:
        connect_nodes(
            ax_b,
            (px, py),
            r_out,
            center,
            r_fc,
            style="<|-|>",
            gap=0.012,
            color=AMBER,
            lw=1.55,
            mutation_scale=11.0,
            zorder=3,
        )

    ax_b.add_patch(Circle(center, r_fc, fc=TINT_RED, ec=RED, lw=1.8, zorder=4))
    ax_b.text(
        center[0], center[1],
        _t(lang, "中心\nFC", "Fusion\nFC"),
        fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center", zorder=5,
    )
    for idx, (px, py) in enumerate(outer_pts, start=1):
        ax_b.add_patch(Circle((px, py), r_out, fc=TINT_AMBER, ec=AMBER, lw=1.35, zorder=4))
        ax_b.text(px, py, f"$u_{idx}$", fontsize=9.8, fontweight="semibold", color=INK, ha="center", va="center", zorder=5)

    ax_b.text(
        0.50, 0.085,
        _t(lang, "中心负载集中 · 单点瓶颈", "Central load & bottleneck"),
        fontsize=9.7, color=RED, ha="center", va="center",
    )
    ax_b.set_title(_t(lang, "(b) 星形中心汇聚", "(b) Star / Fusion Center"), fontsize=FS_TITLE, pad=6)

    # --- Panel (c): Tree TI-DANSE (equal aspect + connect_nodes) ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(0.0, 1.0)
    ax_c.set_ylim(0.0, 1.0)
    ax_c.set_aspect("equal")
    _card(ax_c, 0.02, 0.02, 0.96, 0.96, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    r_tree = 0.075
    tree_pos = {
        "r": (0.50, 0.82),
        "m1": (0.27, 0.54),
        "m2": (0.73, 0.54),
        "l1": (0.15, 0.25),
        "l2": (0.41, 0.25),
        "l3": (0.73, 0.25),
    }
    edges = [("l1", "m1"), ("l2", "m1"), ("l3", "m2"), ("m1", "r"), ("m2", "r")]
    for ch, pa in edges:
        p_ch, p_pa = tree_pos[ch], tree_pos[pa]
        connect_nodes(
            ax_c, p_ch, r_tree, p_pa, r_tree,
            style="-|>", gap=0.010, color=BLUE, lw=1.4,
            connectionstyle="arc3,rad=0.18", mutation_scale=10.0, zorder=3,
        )
        connect_nodes(
            ax_c, p_pa, r_tree, p_ch, r_tree,
            style="-|>", gap=0.010, color=GREEN, lw=1.3, ls="--",
            connectionstyle="arc3,rad=0.18", mutation_scale=9.5, zorder=3,
        )

    node_labels = {"r": "$u_1$", "m1": "$u_2$", "m2": "$u_3$", "l1": "$u_4$", "l2": "$u_5$", "l3": "$u_6$"}
    for key, (px, py) in tree_pos.items():
        is_root = key == "r"
        ax_c.add_patch(
            Circle((px, py), r_tree, fc=GREEN if is_root else TINT_GREEN, ec=GREEN, lw=1.35, zorder=4)
        )
        ax_c.text(
            px, py, node_labels[key],
            fontsize=9.8, fontweight="semibold", color="#FFFFFF" if is_root else GREEN,
            ha="center", va="center", zorder=5,
        )
    ax_c.text(
        0.50, 0.085,
        _t(lang, "实线累加 $\\sum z_v$ · 虚线回传", "Solid: up $\\sum z_v$ | Dash: down"),
        fontsize=9.7, color=GREEN, ha="center", va="center",
    )
    ax_c.set_title(_t(lang, "(c) 树形 TI-DANSE", "(c) Tree TI-DANSE"), fontsize=FS_TITLE, pad=6)

    # --- Bottom row: Metrics comparison cards (no double spaces, 'Send normalized') ---
    metric_specs = [
        (
            BLUE, TINT_BLUE,
            _t(lang, "全连接通信与延迟", "Fully Connected Metrics"),
            [
                _t(lang, r"链路数：$O(U^2)=U(U-1)/2$", r"Links: $O(U^2)=U(U-1)/2$"),
                _t(lang, "跳数：1 跳（最低延迟）", "Hops: 1 hop (lowest)"),
                _t(lang, r"局部维数：$M_u+(U-1)Q$", r"Local dim: $M_u+(U-1)Q$"),
                _t(lang, "短板：节点多时带宽暴涨", "Limit: bandwidth blows up"),
            ],
        ),
        (
            AMBER, TINT_AMBER,
            _t(lang, "星形中心通信与延迟", "Star Topology Metrics"),
            [
                _t(lang, r"链路数：$O(U)=U-1$", r"Links: $O(U)=U-1$"),
                _t(lang, "跳数：2 跳（中心中转）", "Hops: 2 hops (via hub)"),
                _t(lang, "中心负载：汇聚 (U-1) 路", "Hub load: all (U-1) flows"),
                _t(lang, "短板：单点故障与拥塞", "Limit: single bottleneck"),
            ],
        ),
        (
            GREEN, TINT_GREEN,
            _t(lang, "树形求和通信与延迟", "Tree TI-DANSE Metrics"),
            [
                _t(lang, r"消息数：$2(U-1)$ ($O(U)$)", r"Msgs: $2(U-1)$ ($O(U)$)"),
                _t(lang, "跳数：多跳 2h（需对齐）", "Hops: 2h (frame sync)"),
                _t(lang, r"局部维数：$M_u+Q$（恒定）", r"Local dim: $M_u+Q$ (const)"),
                _t(lang, r"关键：发 $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$", r"Send normalized $\mathbf{P}_u=\mathbf{F}_u\mathbf{G}_u^{-1}$"),
            ],
        ),
    ]

    for col_idx, (col, tint, heading, rows) in enumerate(metric_specs):
        ax_m = fig.add_subplot(gs[1, col_idx])
        ax_m.axis("off")
        ax_m.set_xlim(0.0, 1.0)
        ax_m.set_ylim(0.0, 1.0)
        _card(ax_m, 0.015, 0.02, 0.97, 0.96, fc=tint, ec=col, lw=1.15, radius=0.03)
        ax_m.text(0.06, 0.85, heading, fontsize=10.0, fontweight="semibold", color=col, ha="left", va="center")
        ax_m.plot([0.05, 0.95], [0.74, 0.74], color=col, lw=0.75, alpha=0.45)
        for line_txt, yp in zip(rows, (0.60, 0.44, 0.28, 0.12)):
            ax_m.text(0.06, yp, line_txt, fontsize=9.7, color=INK, ha="left", va="center")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "无线声学传感器网络（WASN）三种拓扑的带宽、跳数与局部维数对照",
            "WASN Topologies: Bandwidth, Hop Latency, and Local Covariance Dimension",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02)
    return fig


# ===========================================================================
# 3. fig171_tetrahedron_foa_open_rigid_eq.png
# ===========================================================================
def build_fig171_tetrahedron_foa_open_rigid_eq(lang: str = "zh") -> matplotlib.figure.Figure:
    """Tetrahedral A->B-format geometry (exact Eq. 14-5) & open vs rigid sphere radial EQ."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 5.75))
    gs = GridSpec(1, 2, width_ratios=[1.02, 1.24], wspace=0.18)
    ax_geo = fig.add_subplot(gs[0, 0])
    ax_eq = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Isometric cube + alternating-corner regular tetrahedron ---
    ax_geo.axis("off")
    ax_geo.set_xlim(-1.55, 1.60)
    ax_geo.set_ylim(-1.75, 1.65)
    ax_geo.set_aspect("equal")

    def proj(x: float, y: float, z: float) -> tuple[float, float]:
        u = 0.78 * x - 0.72 * y
        v = -0.34 * x - 0.34 * y + 0.86 * z
        return (u * 0.70, v * 0.70 + 0.24)

    cube_verts = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    for v1 in cube_verts:
        for v2 in cube_verts:
            if sum(a != b for a, b in zip(v1, v2)) == 1 and v1 < v2:
                p1, p2 = proj(*v1), proj(*v2)
                ax_geo.plot([p1[0], p2[0]], [p1[1], p2[1]], color=BORDER, ls="--", lw=1.0, zorder=1)

    # 4 alternating corners: FLU, FRD, BLD, BRU with clean offsets strictly away from all blue edges
    tet = [
        ("FLU", (1, 1, 1), "(+,+,+)", BLUE, (0.64, 0.24), "left"),
        ("FRD", (1, -1, -1), "(+,-,-)", GREEN, (0.14, -0.10), "left"),
        ("BLD", (-1, 1, -1), "(-,+,-)", AMBER, (-0.14, -0.10), "right"),
        ("BRU", (-1, -1, 1), "(-,-,+)", PURPLE, (0.22, -0.02), "left"),
    ]
    tet_pts = [proj(*c[1]) for c in tet]
    for i in range(4):
        for j in range(i + 1, 4):
            p1, p2 = tet_pts[i], tet_pts[j]
            ax_geo.plot([p1[0], p2[0]], [p1[1], p2[1]], color=BLUE, lw=1.8, alpha=0.85, zorder=3)

    # Origin & axes placed with clean backing pills away from edges
    o2 = proj(0, 0, 0)
    ax_geo.scatter([o2[0]], [o2[1]], color=CHARCOAL, s=20, zorder=4)
    axis_specs = [
        ((1.15, 0, 0), "+x", (0.12, -0.14)),
        ((0, 1.15, 0), "+y", (-0.14, -0.14)),
        ((0, 0, 1.15), "+z", (-0.18, 0.04)),
    ]
    for axis_vec, lbl, (ox, oy) in axis_specs:
        ep = proj(*axis_vec)
        _arrow(ax_geo, o2, ep, color=MUTED, lw=1.0, ms=8.5, zorder=2)
        ax_geo.text(
            ep[0] + ox, ep[1] + oy, lbl,
            fontsize=9.7, color=MUTED, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.10", fc=PAPER_BG, ec="none", alpha=0.92),
            zorder=7,
        )

    for (name, _, signs, col, (dx, dy), ha), (px, py) in zip(tet, tet_pts):
        ax_geo.scatter([px], [py], color=col, s=70, edgecolor="#FFFFFF", linewidth=1.2, zorder=6)
        if name == "FLU":
            _arrow(ax_geo, (px + dx - 0.04, py + dy - 0.02), (px + 0.05, py + 0.02), color=BLUE, lw=1.0, ls=":", ms=8.0, zorder=5)
        ax_geo.text(
            px + dx, py + dy, f"{name}\n{signs}",
            fontsize=9.7, fontweight="semibold", color=col, ha=ha, va="center", linespacing=1.08,
            bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.92),
            zorder=7,
        )

    # Exact Eq. (14-5) A->B transform card via draw_auto_box
    eq_text = _t(
        lang,
        "式(14-5) A→B 编码\n"
        "$W = g_W(\\mathrm{FLU}+\\mathrm{FRD}+\\mathrm{BLD}+\\mathrm{BRU})$\n"
        "$X,Y,Z = g_1(\\pm\\mathrm{FLU}\\pm\\mathrm{FRD}\\pm\\mathrm{BLD}\\pm\\mathrm{BRU})$\n"
        "$g_W=\\frac{1}{4(1-\\alpha)},\\ g_1=\\frac{\\sqrt{3}}{4\\alpha}$ ($\\alpha=\\frac{1}{2}$: $\\frac{1}{2},\\frac{\\sqrt{3}}{2}$)",
        "Eq. (14-5) A$\\to$B Encoding\n"
        "$W = g_W(\\mathrm{FLU}+\\mathrm{FRD}+\\mathrm{BLD}+\\mathrm{BRU})$\n"
        "$X,Y,Z = g_1(\\pm\\mathrm{FLU}\\pm\\mathrm{FRD}\\pm\\mathrm{BLD}\\pm\\mathrm{BRU})$\n"
        "$g_W=\\frac{1}{4(1-\\alpha)},\\ g_1=\\frac{\\sqrt{3}}{4\\alpha}$ ($\\alpha=\\frac{1}{2}$: $\\frac{1}{2},\\frac{\\sqrt{3}}{2}$)",
    )
    draw_auto_box(
        ax_geo, 0.02, -1.26, eq_text,
        min_w=2.95, min_h=0.82, max_w=3.08,
        pad_px=(7.0, 6.0), fontsize=9.7, linespacing=1.26,
        facecolor=TINT_NEUTRAL, edgecolor=BORDER, linewidth=1.05, zorder=6,
    )
    ax_geo.set_title(_t(lang, "(a) 正四面体 FOA 编码", "(a) Tetrahedral FOA Encoding"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b): Open vs Rigid Sphere Radial Response & Tikhonov EQ ---
    kr = np.linspace(0.08, 6.2, 500)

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

    def rigid_bl(order: int, x: np.ndarray) -> np.ndarray:
        jp = sph_jn(order, x, derivative=True)
        yp = sph_yn(order, x, derivative=True)
        h2p = jp - 1j * yp
        return (1j ** (order - 1)) / ((x ** 2) * h2p)

    b0_rigid = np.abs(rigid_bl(0, kr))
    b1_rigid = np.abs(rigid_bl(1, kr))

    eps_reg = 0.05
    d1_tik = b1_rigid / (b1_rigid ** 2 + eps_reg ** 2)
    d1_inv = 1.0 / np.maximum(b1_rigid, 1e-6)
    to_db = lambda arr: 20.0 * np.log10(np.maximum(arr, 1e-5))

    _style_axis(ax_eq)
    ax_eq.plot(kr, to_db(b0_open), color=RED, ls="--", lw=1.85,
               label=_t(lang, r"开球 $|b_0^{\mathrm{open}}|$（零陷）", r"Open $|b_0^{\mathrm{open}}|$ (nulls)"))
    ax_eq.plot(kr, to_db(b0_rigid), color=BLUE, ls="-", lw=2.0,
               label=_t(lang, r"刚性球 $|b_0^{\mathrm{rigid}}|$", r"Rigid $|b_0^{\mathrm{rigid}}|$"))
    ax_eq.plot(kr, to_db(b1_rigid), color=PURPLE, ls="-.", lw=1.85,
               label=_t(lang, r"刚性一阶 $|b_1^{\mathrm{rigid}}|$", r"Rigid 1st $|b_1^{\mathrm{rigid}}|$"))
    ax_eq.plot(kr, to_db(d1_tik), color=GREEN, ls="-", lw=2.1,
               label=_t(lang, r"Tikhonov EQ ($\varepsilon_{\mathrm{reg}}=0.05$)", r"Tikhonov EQ ($\varepsilon_{\mathrm{reg}}=0.05$)"))
    ax_eq.plot(kr, np.clip(to_db(d1_inv), -40, 32), color=MUTED, ls=":", lw=1.45,
               label=_t(lang, r"无正则 $1/|b_1|$", r"Unreg. $1/|b_1|$"))

    ax_eq.axvline(np.pi, color=RED, ls=":", lw=1.0, alpha=0.75)
    add_callout_box(
        ax_eq,
        _t(lang, "κR = π 开球零陷\n刚性球彻底消除", "κR = π open null\nremoved by rigid ball"),
        xy=(np.pi, -31.5),
        xytext=(0.25, -28.0),
        color=RED,
        fontsize=9.7,
        rad=0.14,
    )
    add_callout_box(
        ax_eq,
        _t(lang, "均衡封顶 +20 dB\n防低频噪爆", "EQ capped +20 dB\n(low-f noise limit)"),
        xy=(0.14, float(to_db(d1_tik)[4])),
        xytext=(1.15, 22.8),
        color=GREEN,
        fontsize=9.7,
        rad=0.14,
    )

    ax_eq.set_xlim(0.0, 6.2)
    ax_eq.set_ylim(-38.0, 31.0)
    ax_eq.set_xticks([0, 1, 2, np.pi, 4, 5, 6])
    ax_eq.set_xticklabels(["0", "1", "2", r"$\pi$", "4", "5", "6"])
    ax_eq.set_xlabel(_t(lang, "无量纲波数半径 κR = 2πfR / c", "Dimensionless wavenumber κR = 2πfR / c"), fontsize=FS_LABEL)
    ax_eq.set_ylabel(_t(lang, "幅值 / 均衡增益 (dB)", "Response / EQ gain (dB)"), fontsize=FS_LABEL)
    ax_eq.set_title(_t(lang, "(b) 开球零陷 vs 刚性球与径向均衡", "(b) Open Null vs Rigid Sphere & EQ"), fontsize=FS_TITLE)
    place_top_legend(ax_eq, ncol=2, fontsize=9.7)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "正四面体一阶 Ambisonics 编码与球面阵列径向均衡机制",
            "Tetrahedral FOA Encoding & Open vs. Rigid Sphere Radial Equalization",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.985, top=0.71, bottom=0.105)
    return fig


# ===========================================================================
# 4. fig172_ambisonic_head_tracking_rt.png
# ===========================================================================
def build_fig172_ambisonic_head_tracking_rt(lang: str = "zh") -> matplotlib.figure.Figure:
    """Head-tracked FOA rendering: inverse rotation R^T vs buggy R (no zh English leaks)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 5.25))
    gs = GridSpec(2, 3, height_ratios=[3.6, 0.88], wspace=0.10, hspace=0.10)

    def draw_head(ax: plt.Axes, cx: float, cy: float, angle_deg: float, alpha: float = 1.0, ls: str = "-", ec: str = INK, fc: str = TINT_NEUTRAL):
        rad = math.radians(angle_deg)
        c, s = math.cos(rad), math.sin(rad)

        def rot(px: float, py: float) -> tuple[float, float]:
            return (cx + c * px - s * py, cy + s * px + c * py)

        ax.add_patch(Circle((cx, cy), 0.20, fc=fc, ec=ec, lw=1.5, ls=ls, alpha=alpha, zorder=4))
        nose = [rot(-0.052, 0.19), rot(0.052, 0.19), rot(0.0, 0.29)]
        ax.add_patch(Polygon(nose, closed=True, fc=fc, ec=ec, lw=1.35, ls=ls, alpha=alpha, zorder=4))
        for sx in (-0.21, 0.21):
            ep = rot(sx, 0.0)
            ax.add_patch(
                Ellipse(ep, width=0.062, height=0.125, angle=angle_deg, fc=fc, ec=ec, lw=1.2, ls=ls, alpha=alpha, zorder=3)
            )
        if alpha > 0.7:
            # Place L/R well clear of ear ellipses and rotation arrows
            lp = rot(-0.34, -0.02)
            rp = rot(0.34, -0.02)
            ax.text(
                lp[0], lp[1], "L", fontsize=9.7, fontweight="semibold", color=MUTED,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.08", fc=AXES_BG, ec="none", alpha=0.88),
                zorder=8,
            )
            ax.text(
                rp[0], rp[1], "R", fontsize=9.7, fontweight="semibold", color=MUTED,
                ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.08", fc=AXES_BG, ec="none", alpha=0.88),
                zorder=8,
            )

    def draw_tv_source(ax: plt.Axes, sx: float, sy: float, col: str, wave_dir_deg: float, label: str):
        tint = TINT_BLUE if col == BLUE else (TINT_GREEN if col == GREEN else TINT_RED)
        draw_auto_box(
            ax, sx, sy, label,
            min_w=0.40, min_h=0.16, pad_px=(5.0, 4.0),
            fontsize=9.7, fontweight="semibold", text_color=col,
            facecolor=tint, edgecolor=col, linewidth=1.45, zorder=6,
        )
        for r in (0.18, 0.25):
            ax.add_patch(
                Arc((sx, sy), 2 * r, 2 * r, angle=wave_dir_deg, theta1=-28, theta2=28,
                    color=col, lw=1.3, alpha=0.85, zorder=4)
            )

    # --- Panel (a): World frame ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(-1.08, 1.08)
    ax_a.set_ylim(-1.02, 1.08)
    ax_a.set_aspect("equal")
    _card(ax_a, -1.03, -0.96, 2.06, 1.98, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.06)

    _arrow(ax_a, (0, -0.08), (0, 0.56), color=GRID, lw=1.0, ms=8, zorder=1)
    _arrow(ax_a, (0, -0.08), (-0.70, -0.08), color=GRID, lw=1.0, ms=8, zorder=1)
    ax_a.text(0.18, 0.48, "$+x_w$", fontsize=9.7, color=MUTED)
    ax_a.text(-0.78, 0.06, "$+y_w$", fontsize=9.7, color=MUTED)

    draw_head(ax_a, 0.0, -0.08, 0.0, alpha=0.28, ls="--", ec=MUTED, fc=TINT_NEUTRAL)
    draw_head(ax_a, 0.0, -0.08, 90.0, alpha=1.0, ls="-", ec=INK, fc=TINT_BLUE)
    draw_tv_source(ax_a, 0.0, 0.80, BLUE, -90.0, _t(lang, "电视声源", "TV Source"))

    # Rotation arrow placed high on the left arc, well clear of R ear label
    _arrow(ax_a, (-0.12, 0.42), (-0.42, 0.14), color=AMBER, lw=1.7, rad=0.32, ms=11, zorder=7)
    ax_a.text(
        -0.56, 0.50,
        _t(lang, "左转 +90°", "Yaw +90°"),
        fontsize=9.7, fontweight="semibold", color=AMBER, ha="center", va="center",
    )
    ax_a.text(
        0.0, -0.74,
        _t(lang, "物理真相：声源不动\n相对头部处于正右方", "Ground truth: source\nstays at right ear"),
        fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.20,
    )
    ax_a.set_title(_t(lang, "(a) 世界坐标系（真相）", "(a) World Frame (Truth)"), fontsize=FS_TITLE, pad=6)

    # --- Panel (b): Correct Head-Frame Rendering (R^T, -90 deg) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(-1.08, 1.08)
    ax_b.set_ylim(-1.02, 1.08)
    ax_b.set_aspect("equal")
    _card(ax_b, -1.03, -0.96, 2.06, 1.98, fc=TINT_GREEN, ec=GREEN, lw=1.25, radius=0.06)

    draw_head(ax_b, 0.0, -0.06, 0.0, alpha=1.0, ec=INK, fc=AXES_BG)
    draw_auto_box(
        ax_b, 0.0, 0.78, _t(lang, "原电视", "TV"),
        min_w=0.34, min_h=0.14, pad_px=(4.0, 3.0),
        fontsize=9.7, text_color=MUTED, facecolor=AXES_BG, edgecolor=MUTED,
        linewidth=1.0, linestyle="--", alpha=0.80, zorder=5,
    )
    draw_tv_source(ax_b, 0.68, -0.06, GREEN, 180.0, _t(lang, "右耳", "R ear"))

    _arrow(ax_b, (0.24, 0.72), (0.64, 0.14), color=GREEN, lw=1.8, rad=-0.20, ms=12, zorder=7)
    ax_b.text(
        0.72, 0.76,
        _t(lang, "施 $\\mathbf{R}^\\top$\n(-90°)", "Apply $\\mathbf{R}^\\top$\n(-90°)"),
        fontsize=9.7, fontweight="semibold", color=GREEN, ha="center", va="center", linespacing=1.18,
    )
    ax_b.text(
        0.0, -0.74,
        _t(lang, "正确：声像稳留右耳\n实现自然世界锁定", "Correct: stays at right\near (world-locked)"),
        fontsize=9.7, fontweight="semibold", color=GREEN, ha="center", va="center", linespacing=1.20,
    )
    ax_b.set_title(_t(lang, r"(b) 正确逆旋转 $\mathbf{R}^\top$", r"(b) Correct Inverse $\mathbf{R}^\top$"), fontsize=FS_TITLE, pad=6)

    # --- Panel (c): Buggy Forward Rotation (R, +90 deg) (no English 'Bug'/'TV' in zh!) ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(-1.08, 1.08)
    ax_c.set_ylim(-1.02, 1.08)
    ax_c.set_aspect("equal")
    _card(ax_c, -1.03, -0.96, 2.06, 1.98, fc=TINT_RED, ec=RED, lw=1.25, radius=0.06)

    draw_head(ax_c, 0.0, -0.06, 0.0, alpha=1.0, ec=INK, fc=AXES_BG)
    draw_auto_box(
        ax_c, 0.0, 0.78, _t(lang, "原电视", "TV"),
        min_w=0.34, min_h=0.14, pad_px=(4.0, 3.0),
        fontsize=9.7, text_color=MUTED, facecolor=AXES_BG, edgecolor=MUTED,
        linewidth=1.0, linestyle="--", alpha=0.80, zorder=5,
    )
    draw_tv_source(ax_c, -0.68, -0.06, RED, 0.0, _t(lang, "错至左", "Wrong L"))

    _arrow(ax_c, (-0.24, 0.72), (-0.64, 0.14), color=RED, lw=1.8, rad=0.20, ms=12, zorder=7)
    ax_c.text(
        -0.72, 0.76,
        _t(lang, "误用 R\n(+90°)", "Buggy R\n(+90°)"),
        fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center", linespacing=1.18,
    )
    ax_c.text(
        0.0, -0.74,
        _t(lang, "常见错误：漏转置符\n左右声像反跑 180°", "Common bug: no transpose\nImage flips 180° to L"),
        fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center", linespacing=1.20,
    )
    ax_c.set_title(_t(lang, "(c) 漏转置错用 R", "(c) Buggy Forward R"), fontsize=FS_TITLE, pad=6)

    # --- Bottom algebraic verification banner (single spaces only!) ---
    ax_bot = fig.add_subplot(gs[1, :])
    ax_bot.axis("off")
    ax_bot.set_xlim(0.0, 1.0)
    ax_bot.set_ylim(0.0, 1.0)
    _card(ax_bot, 0.005, 0.06, 0.99, 0.88, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.03)
    ax_bot.text(
        0.50, 0.50,
        _t(
            lang,
            r"坐标核验：$\mathbf{n}_{\mathrm{w}}=[1,0,0]^\top$，头左转 $+90^\circ$ $\Longrightarrow$ "
            r"正确 $\mathbf{R}_z^\top\mathbf{n}_{\mathrm{w}}=[0,-1,0]^\top$（右耳）" + "\n"
            + r"误用 $\mathbf{R}_z\mathbf{n}_{\mathrm{w}}=[0,+1,0]^\top$（错至左耳）",
            r"Check: $\mathbf{n}_{\mathrm{w}}=[1,0,0]^\top$, yaw $+90^\circ$ $\Longrightarrow$ "
            r"Correct $\mathbf{R}_z^\top\mathbf{n}_{\mathrm{w}}=[0,-1,0]^\top$ (right)" + "\n"
            + r"Buggy $\mathbf{R}_z\mathbf{n}_{\mathrm{w}}=[0,+1,0]^\top$ (left)",
        ),
        fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.28,
    )

    set_clean_suptitle(
        fig,
        _t(
            lang,
            r"Ambisonics 头部追踪稳定渲染：为何必须施加逆旋转矩阵 $\mathbf{R}^\top$",
            r"Head-Tracked Ambisonic Rendering: Why Inverse Rotation $\mathbf{R}^\top$ Is Required",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.02)
    return fig


# ===========================================================================
# 5. fig173_wearable_bsm_phase_collapse.png
# ===========================================================================
def build_fig173_wearable_bsm_phase_collapse(lang: str = "zh") -> matplotlib.figure.Figure:
    """Smart-glasses irregular array & complex-plane BSM-LS collapse vs BSM-MagLS."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(8.9, 5.45))
    gs = GridSpec(1, 2, width_ratios=[0.96, 1.24], wspace=0.18)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Smart glasses irregular micro-array & head shadow ---
    ax_a.axis("off")
    ax_a.set_xlim(-1.35, 1.35)
    ax_a.set_ylim(-1.32, 1.30)
    ax_a.set_aspect("equal")
    _card(ax_a, -1.29, -1.25, 2.58, 2.48, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.06)

    shadow = Polygon(
        [(0.32, 0.56), (1.20, 0.72), (1.20, -0.72), (0.32, -0.56)],
        closed=True, fc=TINT_RED, ec="none", alpha=0.72, zorder=1,
    )
    ax_a.add_patch(shadow)
    ax_a.text(
        0.84, -0.52,
        _t(lang, "高频头影\n(-10～20 dB)", "Head shadow\n(-10–20 dB)"),
        fontsize=9.6, color=RED, ha="center", va="center", linespacing=1.15,
    )

    ax_a.add_patch(Ellipse((0.0, -0.05), 0.98, 1.18, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.5, zorder=3))
    nose = Polygon([(-0.10, 0.52), (0.10, 0.52), (0.0, 0.68)], closed=True, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.3, zorder=3)
    ax_a.add_patch(nose)

    ax_a.plot([-0.58, 0.58], [0.67, 0.67], color=BLUE, lw=3.0, solid_capstyle="round", zorder=5)
    ax_a.plot([-0.58, -0.56], [0.67, -0.08], color=BLUE, lw=2.4, solid_capstyle="round", zorder=5)
    ax_a.plot([0.58, 0.56], [0.67, -0.08], color=BLUE, lw=2.4, solid_capstyle="round", zorder=5)

    for mx, my in [(-0.45, 0.67), (-0.15, 0.67), (0.15, 0.67), (0.57, 0.25)]:
        ax_a.scatter([mx], [my], color=BLUE, s=56, edgecolor="#FFFFFF", lw=1.1, zorder=7)
    ax_a.text(
        0.0, 0.94,
        _t(lang, "机身不规则微阵（M 麦）", "Irregular frame mics (M)"),
        fontsize=9.6, fontweight="semibold", color=BLUE, ha="center", va="center",
    )

    ax_a.scatter([-0.50], [-0.08], color=GREEN, marker="D", s=64, edgecolor="#FFFFFF", lw=1.0, zorder=7)
    ax_a.scatter([0.50], [-0.08], color=RED, marker="D", s=64, edgecolor="#FFFFFF", lw=1.0, zorder=7)
    ax_a.text(-0.74, -0.24, r"$p_{\mathrm{L}}$", fontsize=9.8, fontweight="semibold", color=GREEN, ha="center")
    ax_a.text(0.74, -0.24, r"$p_{\mathrm{R}}$", fontsize=9.8, fontweight="semibold", color=RED, ha="center")

    for xw in (-1.16, -1.02, -0.88):
        ax_a.plot([xw, xw], [-0.34, 0.34], color=PURPLE, lw=1.45, alpha=0.85, zorder=2)
    _arrow(ax_a, (-1.18, 0.0), (-0.70, 0.0), color=PURPLE, lw=1.7, ms=11, zorder=6)
    ax_a.text(
        -0.96, 0.56,
        _t(lang, "高频波\nf>1.5k", "High-f\nf>1.5k"),
        fontsize=9.6, fontweight="semibold", color=PURPLE, ha="center", va="center", linespacing=1.15,
    )

    ax_a.text(
        0.0, -0.97,
        _t(lang, "机身麦 ≠ 耳道口\n高频跨方向相位急剧缠绕", "Mics offset from ear canals\nHigh-f phase wraps fast"),
        fontsize=9.6, color=INK, ha="center", va="center", linespacing=1.20,
    )
    ax_a.set_title(_t(lang, "(a) 智能眼镜非规则微阵与头影", "(a) Smart-Glasses Array & Shadow"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b): Complex plane geometric contrast (red text clear of y-axis, no dangling green arrow) ---
    _style_axis(ax_b)
    ax_b.set_aspect("equal")
    ax_b.set_xlim(-1.48, 1.58)
    ax_b.set_ylim(-1.38, 1.38)

    ax_b.axhline(0, color=CHARCOAL, lw=0.95, zorder=1)
    ax_b.axvline(0, color=CHARCOAL, lw=0.95, zorder=1)

    th = np.linspace(0, 2 * np.pi, 360)
    ax_b.plot(np.cos(th), np.sin(th), color=GREEN, ls="--", lw=1.9, zorder=2,
              label=_t(lang, r"目标幅度圆 $|z|=m_{e,q}$", r"Target circle $|z|=m_{e,q}$"))

    ax_b.plot([0.0, 1.38], [0.0, 0.0], color=BLUE, lw=4.2, alpha=0.28, solid_capstyle="round", zorder=2,
              label=_t(lang, "阵列可达子空间", "Array feasible set"))
    ax_b.plot([0.0, 1.38], [0.0, 0.0], color=BLUE, lw=1.6, zorder=3)

    ax_b.scatter([-1.0], [0.0], color=RED, s=90, marker="X", zorder=6)
    ax_b.scatter([0.0], [0.0], color=RED, s=82, edgecolor="#FFFFFF", lw=1.2, zorder=7)
    ax_b.scatter([1.0], [0.0], color=GREEN, s=92, edgecolor="#FFFFFF", lw=1.2, zorder=7)

    # Clear curved shrinkage arrow from +1 to 0, with red text safely in right quadrant clear of y-axis
    _arrow(ax_b, (0.94, 0.08), (0.06, 0.08), color=RED, lw=1.7, rad=0.26, ms=11, zorder=6)
    ax_b.text(
        0.78, 0.42,
        _t(lang, "LS 压幅至 0\n$|0-(-1)|^2=1<4$", "LS shrinks to 0\n$|0-(-1)|^2=1<4$"),
        fontsize=9.6, fontweight="semibold", color=RED, ha="center", va="center", linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.18", fc=PAPER_BG, ec="none", alpha=0.92),
        zorder=7,
    )

    add_callout_box(
        ax_b,
        _t(lang, "复目标 $p_e=-1$\n(反相 180°)", "Target $p_e=-1$\n(180° off)"),
        xy=(-1.0, 0.05),
        xytext=(-1.42, 0.96),
        color=RED,
        fontsize=9.6,
        rad=-0.12,
    )
    add_callout_box(
        ax_b,
        _t(lang, "BSM-LS 坍缩点 0\n高频凹陷", "BSM-LS collapse 0\n(deep notch)"),
        xy=(-0.04, -0.05),
        xytext=(-1.42, -0.96),
        color=RED,
        fontsize=9.6,
        rad=0.14,
    )
    add_callout_box(
        ax_b,
        _t(lang, "MagLS 释相位\n投影至 +1 复响度", "MagLS frees phase\nProjects to +1"),
        xy=(1.0, -0.05),
        xytext=(0.18, -1.00),
        color=GREEN,
        fontsize=9.6,
        rad=0.14,
    )

    ax_b.set_xlabel(_t(lang, r"实部 $\mathrm{Re}(\hat{p})$", r"Real part $\mathrm{Re}(\hat{p})$"), fontsize=FS_LABEL)
    ax_b.set_ylabel(_t(lang, r"虚部 $\mathrm{Im}(\hat{p})$", r"Imag part $\mathrm{Im}(\hat{p})$"), fontsize=FS_LABEL)
    ax_b.set_title(_t(lang, "(b) 复平面：LS 坍缩 vs MagLS 投影", "(b) Complex Plane: LS vs. MagLS"), fontsize=FS_TITLE)
    place_top_legend(ax_b, ncol=2, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "可穿戴双耳信号匹配：高频相位失配诱发的幅值坍缩与 MagLS 恢复几何",
            "Wearable BSM: High-Frequency Phase Collapse in LS vs. MagLS Magnitude Recovery",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.77, bottom=0.11)
    return fig


# ===========================================================================
# 6. fig174_binaural_mvdr_collapse_beta.png
# ===========================================================================
def build_fig174_binaural_mvdr_collapse_beta(lang: str = "zh") -> matplotlib.figure.Figure:
    """Binaural MVDR collapse + beta reference-mixing tradeoff (explicit 4-mic 1.2 kHz example)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(8.9, 5.45))
    gs = GridSpec(1, 2, width_ratios=[1.02, 1.18], wspace=0.22)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Spatial perception intuition ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)

    _card(ax_a, 0.01, 0.53, 0.98, 0.45, fc=TINT_RED, ec=RED, lw=1.2, radius=0.03)
    ax_a.text(
        0.04, 0.92,
        _t(lang, "纯 BMVDR (β=0)：秩一共线坍缩", "Pure BMVDR (β=0): Rank-1 Collapse"),
        fontsize=9.7, fontweight="semibold", color=RED, ha="left", va="center",
    )
    ax_a.add_patch(Circle((0.23, 0.68), 0.075, fc=AXES_BG, ec=INK, lw=1.3, zorder=4))
    ax_a.add_patch(Polygon([(0.208, 0.752), (0.252, 0.752), (0.23, 0.798)], closed=True, fc=AXES_BG, ec=INK, lw=1.2, zorder=4))
    ax_a.scatter([0.23], [0.68], color=RED, s=55, zorder=6)
    ax_a.scatter([0.23], [0.84], color=BLUE, s=46, marker="^", zorder=6)
    for nx, ny in [(0.06, 0.75), (0.06, 0.60), (0.40, 0.75), (0.40, 0.60)]:
        ax_a.scatter([nx], [ny], color=MUTED, s=16, alpha=0.65, zorder=3)
        _arrow(ax_a, (nx, ny), (0.23, 0.68), color=RED, lw=1.1, ms=8.5, shrink_a=4, shrink_b=9, zorder=5)
    ax_a.text(
        0.44, 0.70,
        _t(
            lang,
            r"$\mathbf{w}_{\mathrm{R}}=\eta\mathbf{w}_{\mathrm{L}}$ 共线" + "\n"
            + r"$\mathrm{IC}_{\mathrm{out}}\equiv 1.0$" + "\n"
            + "目标与噪声挤进头中",
            r"$\mathbf{w}_{\mathrm{R}}=\eta\mathbf{w}_{\mathrm{L}}$" + "\n"
            + r"$\mathrm{IC}_{\mathrm{out}}\equiv 1.0$" + "\n"
            + "Collapses inside head",
        ),
        fontsize=9.6, color=INK, ha="left", va="center", linespacing=1.22,
    )

    _card(ax_a, 0.01, 0.02, 0.98, 0.45, fc=TINT_GREEN, ec=GREEN, lw=1.2, radius=0.03)
    ax_a.text(
        0.04, 0.41,
        _t(lang, "参考混合 (β=0.25)：恢复耳外感", "Ref. Mixing (β=0.25): Externalized"),
        fontsize=9.7, fontweight="semibold", color=GREEN, ha="left", va="center",
    )
    ax_a.add_patch(Circle((0.23, 0.17), 0.075, fc=AXES_BG, ec=INK, lw=1.3, zorder=4))
    ax_a.add_patch(Polygon([(0.208, 0.242), (0.252, 0.242), (0.23, 0.288)], closed=True, fc=AXES_BG, ec=INK, lw=1.2, zorder=4))
    ax_a.scatter([0.23], [0.33], color=BLUE, s=46, marker="^", zorder=6)
    for r in (0.125, 0.170):
        ax_a.add_patch(Arc((0.23, 0.17), 2 * r, 1.55 * r, angle=0, theta1=135, theta2=225, color=GREEN, lw=1.6, ls="--", zorder=5))
        ax_a.add_patch(Arc((0.23, 0.17), 2 * r, 1.55 * r, angle=0, theta1=-45, theta2=45, color=GREEN, lw=1.6, ls="--", zorder=5))
    for nx, ny in [(0.06, 0.24), (0.06, 0.10), (0.40, 0.24), (0.40, 0.10)]:
        ax_a.scatter([nx], [ny], color=GREEN, s=18, alpha=0.75, zorder=5)
    ax_a.text(
        0.44, 0.19,
        _t(
            lang,
            r"$(1-\beta)\mathbf{w}_{\mathrm{MVDR}}+\beta\mathbf{e}_r$" + "\n"
            + "目标 ITD/ILD 无失真\n背景退回耳外空间",
            r"$(1-\beta)\mathbf{w}_{\mathrm{MVDR}}+\beta\mathbf{e}_r$" + "\n"
            + "Target cues intact\nAmbience restored",
        ),
        fontsize=9.6, color=INK, ha="left", va="center", linespacing=1.22,
    )
    ax_a.set_title(_t(lang, "(a) 头中坍缩与耳外恢复", "(a) Collapse vs. Externalization"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b): Independent 4-mic 1.2 kHz quantitative tradeoff (distinct from fig77d) ---
    c_spd = 343.0
    freq = 1200.0
    pos = np.array([[-0.09, 0.0075], [-0.09, -0.0075], [0.09, 0.0075], [0.09, -0.0075]], dtype=float)
    dist = np.linalg.norm(pos[:, None, :] - pos[None, :, :], axis=-1)
    R_nn = np.sinc(2.0 * freq * dist / c_spd) + 0.04 * np.eye(4)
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

    ax_b.fill_between([0.18, 0.35], 0.0, 1.08, color=GREEN, alpha=0.12, zorder=1)
    ax_b.text(
        0.265, 0.08,
        _t(lang, "推荐区", "Sweet\nspot"),
        fontsize=9.6, fontweight="semibold", color=GREEN, ha="center", va="bottom",
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.90),
    )

    l1, = ax_b.plot(betas, ic_vals, color=BLUE, ls="-", lw=2.2, zorder=4,
                    label=_t(lang, r"耳间相干度 $\mathrm{IC}_{\mathrm{out}}$", r"Coherence $\mathrm{IC}_{\mathrm{out}}$"))
    l2, = ax_r.plot(betas, snr_gain_db, color=AMBER, ls="--", lw=2.1, zorder=4,
                    label=_t(lang, "单耳 SNR 增益 (dB)", "SNR gain (dB)"))

    i25 = int(np.argmin(np.abs(betas - 0.25)))
    ax_b.scatter([0.25], [ic_vals[i25]], color=BLUE, s=62, marker="o", edgecolor="#FFFFFF", lw=1.1, zorder=6)
    ax_r.scatter([0.25], [snr_gain_db[i25]], color=AMBER, s=62, marker="s", edgecolor="#FFFFFF", lw=1.1, zorder=6)
    ax_b.axvline(0.25, color=GREEN, ls=":", lw=1.15, zorder=3)

    snr_loss = snr_gain_db[0] - snr_gain_db[i25]
    add_callout_box(
        ax_b,
        _t(
            lang,
            f"β=0.25 (4麦 1.2 kHz)\nIC={ic_vals[i25]:.2f}, ΔSNR=-{snr_loss:.2f} dB",
            f"β=0.25 (4-mic 1.2 kHz)\nIC={ic_vals[i25]:.2f}, ΔSNR=-{snr_loss:.2f} dB",
        ),
        xy=(0.25, ic_vals[i25]),
        xytext=(0.40, 0.80),
        color=GREEN,
        fontsize=9.6,
        rad=-0.15,
    )

    ax_b.set_xlim(-0.02, 1.02)
    ax_b.set_ylim(0.0, 1.08)
    ax_r.set_ylim(-0.3, snr_gain_db[0] * 1.18)
    ax_b.set_xlabel(_t(lang, r"参考混合比例 $\beta \in [0, 1]$（独立 4 麦算例）", r"Mixing factor $\beta \in [0, 1]$ (4-mic example)"), fontsize=FS_LABEL)
    ax_b.set_ylabel(_t(lang, r"残余噪声相干度 $\mathrm{IC}_{\mathrm{out}}(\beta)$", r"Residual coherence $\mathrm{IC}_{\mathrm{out}}(\beta)$"), color=BLUE, fontsize=FS_LABEL)
    ax_b.tick_params(axis="y", colors=BLUE)
    ax_r.set_ylabel(_t(lang, "单耳 SNR 增益 (dB)", "Monaural SNR gain (dB)"), color=AMBER, fontsize=FS_LABEL)
    ax_b.set_title(_t(lang, "(b) 参考混合折中（独立 1.2 kHz 算例）", "(b) β Tradeoff (Indep. 1.2 kHz Ex.)"), fontsize=FS_TITLE)

    lines = [l1, l2]
    place_top_legend(ax_b, lines, [ln.get_label() for ln in lines], ncol=2, fontsize=9.6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "双耳 MVDR 空间坍缩机理与参考混合因子 β 的包围感—降噪权衡",
            "Binaural MVDR Spatial Collapse & Ambience-SNR Tradeoff via Reference Mixing β",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.915, top=0.77, bottom=0.11)
    return fig


# ===========================================================================
# 7. fig175_tse_concat_film_crossattn.png
# ===========================================================================
def build_fig175_tse_concat_film_crossattn(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three conditioning mechanisms for TSE: Concat, FiLM (with output arrow), Cross-Attn (consistent dims)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 5.65))
    gs = GridSpec(1, 3, wspace=0.09)

    # --- Panel (a): Concatenation ---
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    _card(ax_a, 0.05, 0.77, 0.40, 0.14, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_a.text(0.25, 0.84, r"$\mathbf{H}\in\mathbb{R}^{C\times T}$", fontsize=9.7, color=BLUE, fontweight="semibold", ha="center", va="center")
    _card(ax_a, 0.53, 0.77, 0.42, 0.14, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_a.text(0.74, 0.84, r"$\mathbf{e}\mathbf{1}_T^\top\ (D\times T)$", fontsize=9.7, color=PURPLE, fontweight="semibold", ha="center", va="center")

    _card(ax_a, 0.14, 0.53, 0.72, 0.13, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.2, radius=0.025)
    ax_a.text(0.50, 0.595, _t(lang, "通道拼接 (C+D)×T", "Concat (C+D)×T"), fontsize=9.7, fontweight="semibold", color=INK, ha="center", va="center")
    _arrow(ax_a, (0.25, 0.77), (0.38, 0.66), color=BLUE, lw=1.3, ms=9.5)
    _arrow(ax_a, (0.74, 0.77), (0.62, 0.66), color=PURPLE, lw=1.3, ms=9.5)

    _card(ax_a, 0.08, 0.30, 0.84, 0.14, fc=TINT_AMBER, ec=AMBER, lw=1.2, radius=0.025)
    ax_a.text(0.50, 0.37, r"$\mathbf{Z}=\mathbf{W}_H\mathbf{H}+\mathbf{W}_e\mathbf{e}\mathbf{1}_T^\top$" + "\n" + r"$\in\mathbb{R}^{C\times T}$", fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.15)
    _arrow(ax_a, (0.50, 0.53), (0.50, 0.44), color=CHARCOAL, lw=1.3, ms=9.5)

    _card(ax_a, 0.04, 0.04, 0.92, 0.18, fc=TINT_RED, ec=RED, lw=1.0, radius=0.025)
    ax_a.text(
        0.50, 0.13,
        _t(lang, "调音直觉：仅加常值偏置\n单层无乘性通道缩放", "Mixer view: additive bias\nNo direct channel scaling"),
        fontsize=9.7, color=RED, ha="center", va="center", linespacing=1.20,
    )
    ax_a.set_title(_t(lang, "(a) 通道拼接 Concat", "(a) Channel Concat"), fontsize=FS_TITLE, pad=6)

    # --- Panel (b): FiLM Affine Modulation (output arrow + collision-free Z box) ---
    ax_b = fig.add_subplot(gs[0, 1])
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    _card(ax_b, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    _card(ax_b, 0.05, 0.78, 0.40, 0.13, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_b.text(0.25, 0.845, r"$\mathbf{H}\in\mathbb{R}^{C\times T}$", fontsize=9.7, color=BLUE, fontweight="semibold", ha="center", va="center")

    _card(ax_b, 0.56, 0.78, 0.38, 0.13, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_b.text(0.75, 0.845, r"$\mathbf{e}\in\mathbb{R}^{D}$", fontsize=9.7, color=PURPLE, fontweight="semibold", ha="center", va="center")

    _card(ax_b, 0.49, 0.58, 0.22, 0.11, fc=TINT_GREEN, ec=GREEN, lw=1.15, radius=0.025)
    ax_b.text(0.60, 0.635, r"$\gamma(\mathbf{e})$", fontsize=9.7, color=GREEN, fontweight="semibold", ha="center", va="center")
    _card(ax_b, 0.74, 0.58, 0.22, 0.11, fc=TINT_AMBER, ec=AMBER, lw=1.15, radius=0.025)
    ax_b.text(0.85, 0.635, r"$\beta(\mathbf{e})$", fontsize=9.7, color=AMBER, fontweight="semibold", ha="center", va="center")
    _arrow(ax_b, (0.70, 0.78), (0.61, 0.69), color=PURPLE, lw=1.25, ms=9)
    _arrow(ax_b, (0.80, 0.78), (0.84, 0.69), color=PURPLE, lw=1.25, ms=9)

    # Multiply & Add operators
    ax_b.add_patch(Circle((0.25, 0.62), 0.048, fc=TINT_GREEN, ec=GREEN, lw=1.4, zorder=4))
    ax_b.text(0.25, 0.62, r"$\odot$", fontsize=11.0, color=GREEN, fontweight="semibold", ha="center", va="center", zorder=5)
    ax_b.add_patch(Circle((0.25, 0.46), 0.048, fc=TINT_AMBER, ec=AMBER, lw=1.4, zorder=4))
    ax_b.text(0.25, 0.46, "+", fontsize=11.5, color=AMBER, fontweight="semibold", ha="center", va="center", zorder=5)

    _arrow(ax_b, (0.25, 0.78), (0.25, 0.668), color=BLUE, lw=1.35, ms=9.5)
    _arrow(ax_b, (0.49, 0.625), (0.298, 0.62), color=GREEN, lw=1.3, ms=9.5)
    _arrow(ax_b, (0.25, 0.572), (0.25, 0.508), color=GREEN, lw=1.35, ms=9.5)
    _arrow(ax_b, (0.84, 0.58), (0.298, 0.465), color=AMBER, lw=1.3, rad=-0.16, ms=9.5)

    # Explicit output arrow down into clean output formula box (zero arrow-text crossing!)
    _arrow(ax_b, (0.25, 0.412), (0.25, 0.355), color=GREEN, lw=1.45, ms=9.5)
    _card(ax_b, 0.08, 0.25, 0.84, 0.105, fc=TINT_GREEN, ec=GREEN, lw=1.15, radius=0.022)
    ax_b.text(0.50, 0.302, r"$\mathbf{Z}=\gamma\odot\mathbf{H}+\beta\in\mathbb{R}^{C\times T}$", fontsize=9.7, color=INK, fontweight="semibold", ha="center", va="center")

    _card(ax_b, 0.04, 0.04, 0.92, 0.18, fc=TINT_GREEN, ec=GREEN, lw=1.0, radius=0.025)
    ax_b.text(
        0.50, 0.13,
        _t(lang, "调音直觉：可编程均衡器\n轻量高效 · 适配静态线索", "Mixer view: programmable EQ\nLightweight for static cues"),
        fontsize=9.7, color=GREEN, ha="center", va="center", linespacing=1.20,
    )
    ax_b.set_title(_t(lang, "(b) 仿射调制 FiLM", "(b) Affine FiLM"), fontsize=FS_TITLE, pad=6)

    # --- Panel (c): Cross-Attention (strictly consistent dimensions Q:d_k×T, K:d_k×T_v, V:C×T_v -> Z:C×T) ---
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axis("off")
    ax_c.set_xlim(0.0, 1.0)
    ax_c.set_ylim(0.0, 1.0)
    _card(ax_c, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.05, radius=0.03)

    _card(ax_c, 0.05, 0.76, 0.38, 0.16, fc=TINT_BLUE, ec=BLUE, lw=1.2, radius=0.025)
    ax_c.text(0.24, 0.84, r"$\mathbf{H}\to\mathbf{Q}$" + "\n" + r"$(d_k\times T)$", fontsize=9.7, color=BLUE, fontweight="semibold", ha="center", va="center", linespacing=1.12)

    _card(ax_c, 0.49, 0.76, 0.46, 0.16, fc=TINT_PURPLE, ec=PURPLE, lw=1.2, radius=0.025)
    ax_c.text(0.72, 0.84, r"$\mathbf{E}_{\mathrm{lip}}\to\mathbf{K},\mathbf{V}$" + "\n" + r"$(d_k,C)\times T_{\mathrm{v}}$", fontsize=9.7, color=PURPLE, fontweight="semibold", ha="center", va="center", linespacing=1.12)

    # Attention alignment matrix (T_v x T)
    gx0, gy0, gw, gh = 0.21, 0.47, 0.30, 0.19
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
                    cw - 0.008, ch - 0.008, fc=BLUE, alpha=alpha_v, ec="none", zorder=4,
                )
            )
    ax_c.text(
        0.76, 0.565,
        _t(lang, "软对齐矩阵\n$T_{\\mathrm{v}}\\times T$", "Align mat.\n$T_{\\mathrm{v}}\\times T$"),
        fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.18,
    )

    _arrow(ax_c, (0.24, 0.76), (0.31, 0.68), color=BLUE, lw=1.3, ms=9.5)
    _arrow(ax_c, (0.68, 0.76), (0.45, 0.68), color=PURPLE, lw=1.3, ms=9.5)

    _card(ax_c, 0.12, 0.25, 0.82, 0.13, fc=TINT_BLUE, ec=BLUE, lw=1.15, radius=0.025)
    ax_c.text(0.53, 0.315, r"$\mathbf{Z}=\mathbf{H}+\mathbf{V}\mathbf{A}\in\mathbb{R}^{C\times T}$" + "\n" + r"$\mathbf{A}=\mathrm{softmax}(\mathbf{K}^\top\mathbf{Q}/\sqrt{d_k})$", fontsize=9.7, color=INK, fontweight="semibold", ha="center", va="center", linespacing=1.15)
    _arrow(ax_c, (0.36, 0.45), (0.44, 0.38), color=CHARCOAL, lw=1.25, ms=9)
    _arrow(ax_c, (0.09, 0.76), (0.12, 0.315), color=BLUE, lw=1.15, ls="--", rad=0.18, ms=9)

    _card(ax_c, 0.04, 0.04, 0.92, 0.18, fc=TINT_PURPLE, ec=PURPLE, lw=1.0, radius=0.025)
    ax_c.text(
        0.50, 0.13,
        _t(lang, "对齐时变唇动/免池化注册\n开销 $O(TT_{\\mathrm{v}})$，防视听失步", "Aligns lip/unpooled cues\n$O(TT_{\\mathrm{v}})$; sensitive to AV lag"),
        fontsize=9.7, color=PURPLE, ha="center", va="center", linespacing=1.20,
    )
    ax_c.set_title(_t(lang, "(c) 交叉注意力 Cross-Attn", "(c) Cross-Attention"), fontsize=FS_TITLE, pad=6)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "条件目标提取的三种特征注入机制：维度流与调制直觉对比",
            "Conditioning Mechanisms in Target Speaker Extraction: Concat, FiLM, and Cross-Attention",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.015, right=0.985, top=0.88, bottom=0.02)
    return fig


# ===========================================================================
# 8. fig176_der_overlap_eend_attractors.png
# ===========================================================================
def build_fig176_der_overlap_eend_attractors(lang: str = "zh") -> matplotlib.figure.Figure:
    """DER decomposition (row 3 prints predicted speaker labels, NOT SC/FA!) + EEND-EDA."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 5.95))
    gs = GridSpec(2, 2, width_ratios=[1.12, 1.0], height_ratios=[0.95, 1.30], wspace=0.20, hspace=0.52)

    # --- Panel (a): Timeline + DER breakdown ---
    ax_a = fig.add_subplot(gs[:, 0])
    ax_a.set_facecolor(AXES_BG)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)
    ax_a.spines["left"].set_color(BORDER)
    ax_a.spines["bottom"].set_color(BORDER)

    # Overlap highlight via fill_between (never triggers Gate A rectangle containment)
    ax_a.fill_between([3.2, 5.2], -1.05, 4.15, color=RED, alpha=0.10, zorder=0)
    ax_a.text(
        4.2, 3.76,
        _t(lang, "双人重叠区 (2.0 s)", "Overlap (2.0 s)"),
        fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.14", fc=PAPER_BG, ec="none", alpha=0.92),
    )

    def bar(ax, y, x0, x1, fc, ec, lbl="", tc="#FFFFFF", hatch=None, ls="-"):
        ax.add_patch(
            FancyBboxPatch(
                (x0, y - 0.24), x1 - x0, 0.48,
                boxstyle="round,pad=0.0,rounding_size=0.08",
                facecolor=fc, edgecolor=ec, linewidth=1.25, linestyle=ls, hatch=hatch, zorder=3,
            )
        )
        if lbl:
            ax.text(
                (x0 + x1) / 2, y, lbl,
                fontsize=9.7, fontweight="semibold", color=tc, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.08", fc=fc, ec="none", alpha=0.92) if hatch else None,
                zorder=5,
            )

    # Reference tracks
    bar(ax_a, 3.15, 0.5, 5.2, BLUE, BLUE, "Spk A")
    bar(ax_a, 3.15, 7.8, 9.5, BLUE, BLUE, "Spk A")
    bar(ax_a, 2.30, 3.2, 7.2, GREEN, GREEN, "Spk B")

    # Single-label prediction track: ALWAYS prints predicted speaker labels (A / B), NEVER SC/FA!
    # [6.2, 7.2] mispredicts Ref B as speaker A (hatched blue/amber); [7.2, 7.8] falsely predicts speaker B in silence
    bar(ax_a, 1.25, 0.5, 5.2, BLUE, BLUE, "A")
    bar(ax_a, 1.25, 5.2, 6.2, GREEN, GREEN, "B")
    bar(ax_a, 1.25, 6.2, 7.2, TINT_AMBER, AMBER, "A", tc=AMBER, hatch="///", ls="--")
    bar(ax_a, 1.25, 7.2, 7.8, TINT_PURPLE, PURPLE, "B", tc=PURPLE, hatch="///", ls="--")
    bar(ax_a, 1.25, 7.8, 9.5, BLUE, BLUE, "A")

    # Error breakdown strip (MS / SC / FA strictly live ONLY on this error row!)
    bar(ax_a, 0.35, 3.2, 5.2, TINT_RED, RED, _t(lang, "MS 漏检", "MS"), tc=RED)
    bar(ax_a, 0.35, 6.2, 7.2, TINT_AMBER, AMBER, "SC", tc=AMBER)
    bar(ax_a, 0.35, 7.2, 7.8, TINT_PURPLE, PURPLE, "FA", tc=PURPLE)

    ax_a.set_yticks([0.35, 1.25, 2.30, 3.15])
    ax_a.set_yticklabels(
        [
            _t(lang, "误差分解", "DER Error"),
            _t(lang, "单标签预测", "Pred. Spk"),
            _t(lang, "参考 Spk B", "Ref Spk B"),
            _t(lang, "参考 Spk A", "Ref Spk A"),
        ],
        fontsize=9.7,
    )
    ax_a.set_xlim(0.0, 10.0)
    ax_a.set_ylim(-1.12, 4.10)
    ax_a.set_xlabel(_t(lang, "时间 (s)（斜线=系统错标/误报说话人）", "Time (s) (hatched = wrong/false spk label)"), fontsize=FS_LABEL)
    ax_a.grid(axis="x", linestyle="--", lw=0.65, color=GRID)

    draw_auto_box(
        ax_a, 5.0, -0.58,
        _t(
            lang,
            r"$\mathrm{DER}=(\mathrm{MS}+\mathrm{FA}+\mathrm{SC})/T_{\mathrm{ref}}$" + "\n"
            + r"单标签下界：$T_{\mathrm{ovl}}/T_{\mathrm{ref}}=2.0/10.4=19.2\%$",
            r"$\mathrm{DER}=(\mathrm{MS}+\mathrm{FA}+\mathrm{SC})/T_{\mathrm{ref}}$" + "\n"
            + r"Single-label floor: $2.0/10.4=19.2\%$",
        ),
        min_w=9.2, min_h=0.78, max_w=9.6,
        pad_px=(6.0, 5.0), fontsize=9.7, linespacing=1.25,
        facecolor=TINT_NEUTRAL, edgecolor=BORDER, linewidth=1.0, zorder=6,
    )
    ax_a.set_title(_t(lang, "(a) DER 三项分解与单标签下界", "(a) DER Breakdown & Overlap Floor"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b1): EEND-EDA Dynamic Attractor Decoding flow ---
    ax_b1 = fig.add_subplot(gs[0, 1])
    ax_b1.axis("off")
    ax_b1.set_xlim(0.0, 1.0)
    ax_b1.set_ylim(0.0, 1.0)
    _card(ax_b1, 0.01, 0.02, 0.98, 0.96, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    _card(ax_b1, 0.03, 0.50, 0.24, 0.38, fc=TINT_BLUE, ec=BLUE, lw=1.15, radius=0.025)
    ax_b1.text(0.15, 0.69, _t(lang, "帧嵌入\n$\\{\\mathbf{e}_t\\}$", "Emb.\n$\\{\\mathbf{e}_t\\}$"), fontsize=9.7, color=BLUE, fontweight="semibold", ha="center", va="center", linespacing=1.12)

    _card(ax_b1, 0.32, 0.50, 0.21, 0.38, fc=TINT_PURPLE, ec=PURPLE, lw=1.15, radius=0.025)
    ax_b1.text(0.425, 0.69, _t(lang, "LSTM\n解码", "LSTM\nDec."), fontsize=9.7, color=PURPLE, fontweight="semibold", ha="center", va="center", linespacing=1.12)
    _arrow(ax_b1, (0.27, 0.69), (0.32, 0.69), color=CHARCOAL, lw=1.3, ms=9)

    attr_items = [
        (0.60, 0.80, r"$\mathbf{a}_1$ ($q_1=0.94$)", BLUE, TINT_BLUE),
        (0.60, 0.50, r"$\mathbf{a}_2$ ($q_2=0.89$)", GREEN, TINT_GREEN),
        (0.60, 0.20, r"$\mathbf{a}_3$ ($q_3=0.12$)", RED, TINT_RED),
    ]
    for ax_x, ax_y, txt, col, tint in attr_items:
        _card(ax_b1, ax_x, ax_y - 0.11, 0.36, 0.22, fc=tint, ec=col, lw=1.1, radius=0.025)
        ax_b1.text(ax_x + 0.18, ax_y, txt, fontsize=9.7, fontweight="semibold", color=col, ha="center", va="center")
        _arrow(ax_b1, (0.53, 0.66), (ax_x, ax_y), color=col, lw=1.15, ms=8.5)

    ax_b1.text(
        0.28, 0.22,
        _t(lang, "$q_s<0.5$ 停机\n免预设人数", "$q_s<0.5$ stops\nUnknown $K$"),
        fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.18,
    )
    ax_b1.set_title(_t(lang, "(b) EEND-EDA 动态吸引子", "(b) EEND-EDA Attractors"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b2): Multi-label posterior probability curves (top legend + clean safe zone above curves!) ---
    ax_b2 = fig.add_subplot(gs[1, 1])
    _style_axis(ax_b2)
    t = np.linspace(0.0, 10.0, 300)
    sig = lambda x: 1.0 / (1.0 + np.exp(-x))
    p_a = np.maximum(
        sig(5.5 * (t - 0.5)) * sig(5.5 * (5.2 - t)),
        sig(5.5 * (t - 7.8)) * sig(5.5 * (9.5 - t)),
    ) * 0.90 + 0.04
    p_b = sig(5.5 * (t - 3.2)) * sig(5.5 * (7.2 - t)) * 0.88 + 0.05

    ax_b2.fill_between([3.2, 5.2], 0.0, 1.38, color=GREEN, alpha=0.13, zorder=0)
    ax_b2.plot(t, p_a, color=BLUE, lw=2.0, ls="-", label=r"$\hat{y}_{t,1}=\sigma(\mathbf{e}_t^\top\mathbf{a}_1)$")
    ax_b2.plot(t, p_b, color=GREEN, lw=2.0, ls="--", label=r"$\hat{y}_{t,2}=\sigma(\mathbf{e}_t^\top\mathbf{a}_2)$")
    ax_b2.axhline(0.5, color=RED, ls=":", lw=1.2)
    ax_b2.text(
        1.85, 0.50, r"$\tau=0.5$",
        fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.16", fc="#FFFFFF", ec=RED, lw=0.85, alpha=0.98),
        zorder=7,
    )

    # Placed safely in open space ABOVE the curves (y=1.18 > max curve 0.94): zero curve crossing!
    ax_b2.text(
        4.2, 1.17,
        _t(lang, "重叠区两轨均 > 0.5（打破下界）", "Both > 0.5 in overlap (breaks floor)"),
        fontsize=9.7, fontweight="semibold", color=GREEN, ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.22", fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96),
        zorder=7,
    )

    ax_b2.set_xlim(0.0, 10.0)
    ax_b2.set_ylim(0.0, 1.36)
    ax_b2.set_yticks([0.0, 0.5, 1.0])
    ax_b2.set_xlabel(_t(lang, "时间 (s)", "Time (s)"), fontsize=FS_LABEL)
    ax_b2.set_ylabel(_t(lang, "活动后验概率", "Activity prob."), fontsize=FS_LABEL)
    place_top_legend(ax_b2, ncol=2, fontsize=9.7, pad_title=1.02)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多人重叠语音的 DER 误差下界与 EEND-EDA 动态吸引子多标签解码",
            "DER Overlap Lower Bound in Hard Clustering vs. EEND-EDA Multi-Label Attractors",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.115, right=0.98, top=0.87, bottom=0.095)
    return fig


# ===========================================================================
# 9. fig177_stft_tensor_numpy_traps.png
# ===========================================================================
def build_fig177_stft_tensor_numpy_traps(lang: str = "zh") -> matplotlib.figure.Figure:
    """Multi-channel STFT 3D tensor axis layouts + 4 NumPy/SciPy numerical traps (all >= 9.7 pt, pure zh)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 6.45))
    gs = GridSpec(1, 2, width_ratios=[0.74, 1.36], wspace=0.09)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): 3D STFT tensor slices (C, F, T) vs (F, T, C) with clean spacing ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.03)

    def draw_prism_slices(ax, x0, y0, w, h, dx, dy, n_slices, fc, ec, title, ax_lbls, note):
        ax.text(0.50, y0 + h + n_slices * dy + 0.036, title, fontsize=10.2, fontweight="semibold", color=ec, ha="center", va="center")
        for k in range(n_slices - 1, -1, -1):
            sx, sy = x0 + k * dx, y0 + k * dy
            is_front = k == 0
            ax.add_patch(
                Rectangle(
                    (sx, sy), w, h,
                    fc=fc if is_front else AXES_BG, ec=ec,
                    lw=1.35 if is_front else 1.0, alpha=0.95 if is_front else 0.85,
                    zorder=3 + (n_slices - k),
                )
            )
        # 3D depth connector edges on front-to-back corners
        bx, by = x0 + (n_slices - 1) * dx, y0 + (n_slices - 1) * dy
        for cx, cy in ((x0, y0 + h), (x0 + w, y0 + h), (x0 + w, y0)):
            ax.plot([cx, cx + (n_slices - 1) * dx], [cy, cy + (n_slices - 1) * dy], color=ec, lw=0.9, ls=":", zorder=2)
        for r in range(1, 3):
            ax.plot([x0, x0 + w], [y0 + r * h / 3, y0 + r * h / 3], color=ec, lw=0.6, alpha=0.45, zorder=10)
        for c_i in range(1, 4):
            ax.plot([x0 + c_i * w / 4, x0 + c_i * w / 4], [y0, y0 + h], color=ec, lw=0.6, alpha=0.45, zorder=10)
        ax.text(x0 + w / 2, y0 - 0.018, ax_lbls[0], fontsize=9.7, color=INK, ha="center", va="top")
        ax.text(x0 - 0.025, y0 + h / 2, ax_lbls[1], fontsize=9.7, color=INK, ha="right", va="center")
        ax.text(bx + w + 0.025, y0 + h / 2 + (n_slices - 1) * dy * 0.5, ax_lbls[2], fontsize=9.8, fontweight="semibold", color=ec, ha="left", va="center")
        ax.text(0.50, y0 - 0.088, note, fontsize=9.7, color=MUTED, ha="center", va="center")

    draw_prism_slices(
        ax_a, x0=0.16, y0=0.67, w=0.48, h=0.14, dx=0.042, dy=0.020, n_slices=4,
        fc=TINT_BLUE, ec=BLUE, title="(C, F, T)", ax_lbls=("T", "F", "C"),
        note=_t(lang, "每层：单麦 F×T 语谱", "Slice: F×T spec"),
    )

    _arrow(ax_a, (0.14, 0.545), (0.14, 0.455), color=AMBER, lw=1.6, style="<|-|>", ms=10)
    ax_a.text(
        0.20, 0.500,
        "transpose((1,2,0))",
        fontsize=9.7, fontweight="semibold", color=AMBER, ha="left", va="center",
    )

    draw_prism_slices(
        ax_a, x0=0.16, y0=0.14, w=0.48, h=0.14, dx=0.042, dy=0.020, n_slices=4,
        fc=TINT_GREEN, ec=GREEN, title="(F, T, C)", ax_lbls=("C", "T", "F"),
        note=_t(lang, r"每格：快拍 $\mathbf{x}[k,\ell]$", r"Cell: $\mathbf{x}[k,\ell]$"),
    )
    ax_a.set_title(_t(lang, "(a) 多通道 STFT 轴序", "(a) STFT Tensor Layouts"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b): 2x2 NumPy / SciPy Traps (zero zh English comments, all >= 9.7 pt, Card 04 aligned!) ---
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)

    traps = [
        (
            "01", RED,
            _t(lang, "复矩阵转置漏共轭", "Missing Conjugate .T"),
            "A.T",
            "A.conj().T",
            _t(lang, "漏共轭令导向相位反号、协方差出错", r"Flips steering phase & $\mathbf{R}_{xx}$"),
        ),
        (
            "02", AMBER,
            _t(lang, "rfft 单边谱漏乘 2", "rfft One-Sided Energy"),
            "sum(abs(X)**2)/N",
            "(w*abs(X)**2).sum()/N",
            _t(lang, "DC/偶 Nyquist 权 1，其余频点权 2", "Weight 1 at DC/Nyq, 2 inside"),
        ),
        (
            "03", PURPLE,
            _t(lang, "对角加载量纲失配", "Unscaled Diag. Loading"),
            "R + 1e-3*I",
            "R + α*(tr(R)/M)*I",
            _t(lang, "迹相对加载随电平缩放（静音配底限）", "Trace-relative (+ silence floor)"),
        ),
        (
            "04", BLUE,
            _t(lang, "np.cov 去均值与二阶矩", "np.cov vs 2nd-Order Mat."),
            "np.cov(X)",
            "(X @ X.conj().T) / L",
            _t(lang, "np.cov 默认减均值除 L-1；二阶矩不减", "np.cov demeans /(L-1); use 2nd-order"),
        ),
    ]

    coords = [(0.008, 0.51), (0.508, 0.51), (0.008, 0.015), (0.508, 0.015)]
    cw, ch = 0.484, 0.465
    badge_w = 0.056 if lang == "zh" else 0.088
    bad_lbl = _t(lang, "错", "Bad")
    good_lbl = _t(lang, "对", "Good")

    for (num, col, title, bad_code, good_code, note), (x0, y0) in zip(traps, coords):
        _card(ax_b, x0, y0, cw, ch, fc=AXES_BG, ec=col, lw=1.2, radius=0.025)
        add_step_badge(ax_b, x0 + 0.055, y0 + ch - 0.068, num, color=col, fontsize=9.7)
        ax_b.text(
            x0 + 0.115, y0 + ch - 0.068, title,
            fontsize=10.0, fontweight="semibold", color=col, ha="left", va="center",
        )

        # Wrong snippet pill
        _card(ax_b, x0 + 0.022, y0 + ch * 0.50, cw - 0.044, ch * 0.22, fc=TINT_RED, ec=RED, lw=0.85, radius=0.015)
        _card(ax_b, x0 + 0.032, y0 + ch * 0.535, badge_w, ch * 0.15, fc=RED, ec=RED, lw=0.6, radius=0.010, zorder=4)
        ax_b.text(
            x0 + 0.032 + badge_w / 2.0, y0 + ch * 0.61, bad_lbl,
            fontsize=9.7, fontweight="semibold", color="#FFFFFF", ha="center", va="center", zorder=5,
        )
        ax_b.text(
            x0 + 0.044 + badge_w, y0 + ch * 0.61, bad_code,
            fontsize=9.7, family="monospace", color=RED, ha="left", va="center",
        )

        # Right snippet pill
        _card(ax_b, x0 + 0.022, y0 + ch * 0.23, cw - 0.044, ch * 0.22, fc=TINT_GREEN, ec=GREEN, lw=0.85, radius=0.015)
        _card(ax_b, x0 + 0.032, y0 + ch * 0.265, badge_w, ch * 0.15, fc=GREEN, ec=GREEN, lw=0.6, radius=0.010, zorder=4)
        ax_b.text(
            x0 + 0.032 + badge_w / 2.0, y0 + ch * 0.34, good_lbl,
            fontsize=9.7, fontweight="semibold", color="#FFFFFF", ha="center", va="center", zorder=5,
        )
        ax_b.text(
            x0 + 0.044 + badge_w, y0 + ch * 0.34, good_code,
            fontsize=9.7, family="monospace", color=GREEN, ha="left", va="center",
        )

        ax_b.text(
            x0 + 0.028, y0 + ch * 0.105, note,
            fontsize=9.7, color=MUTED, ha="left", va="center",
        )

    ax_b.set_title(_t(lang, "(b) NumPy / SciPy 四大高频数值陷阱", "(b) Four NumPy / SciPy Array Traps"), fontsize=FS_TITLE, pad=8)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "多通道 STFT 张量轴序与 NumPy / SciPy 数值实现速查",
            "Multi-Channel STFT Tensor Layouts & NumPy / SciPy Numerical Traps",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.015, right=0.985, top=0.89, bottom=0.02)
    return fig


# ===========================================================================
# 10. fig178_upstream_first_troubleshooting.png
# ===========================================================================
def build_fig178_upstream_first_troubleshooting(lang: str = "zh") -> matplotlib.figure.Figure:
    """Authoritative 6-stage upstream-first troubleshooting decision tree (RTF-vec + smoothing)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 7.65))
    ax = fig.add_axes([0.012, 0.015, 0.976, 0.91])
    ax.axis("off")
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)

    _card(ax, 0.01, 0.922, 0.98, 0.068, fc=TINT_AMBER, ec=AMBER, lw=1.2, radius=0.016)
    ax.text(
        0.50, 0.956,
        _t(
            lang,
            "上游优先排障铁律：先根治硬件削波、极性与时钟失步，再调下游算法参数",
            "Upstream-First Rule: Fix hardware clipping, polarity, and clock drift before tuning downstream algorithms",
        ),
        fontsize=9.8, fontweight="semibold", color=INK, ha="center", va="center",
    )

    stages = [
        (
            "01", RED, TINT_RED,
            _t(lang, "硬件 / ADC 削波与极性反相", "Hardware / ADC Clipping & Polarity"),
            _t(lang, "查：峰值 <-1 dBFS、零滞后极性、垫圈密封", "Check: peak <-1 dBFS, polarity, gasket seal"),
            _t(lang, "降 PGA 增益 / 校 TDM 极性\n排查声学漏气", "Lower PGA / fix TDM polarity\nSeal acoustic leak"),
        ),
        (
            "02", AMBER, TINT_AMBER,
            _t(lang, "采样率漂移 SRO 与参考时延", "Clock Drift (SRO) & Ref. Delay"),
            _t(lang, "查：麦间相位斜率、驱动丢块、参考滞后", "Check: phase drift, xruns, ref bulk delay"),
            _t(lang, "切统一主时钟 / 启分数重采样\n对齐参考缓冲", "Shared clock / frac resampler\nAlign ref buffer"),
        ),
        (
            "03", PURPLE, TINT_PURPLE,
            _t(lang, "AEC 线性收敛与非线性残余", "AEC Convergence & Nonlinear Tail"),
            _t(lang, "查：单讲 ERLE、双讲发散、功放谐波", "Check: ERLE, DT divergence, amp harmonics"),
            _t(lang, "扩抽头盖回声尾 / 校参考取点\n启用非线性 RES", "Extend taps / fix ref tap\nTune nonlinear RES"),
        ),
        (
            "04", BLUE, TINT_BLUE,
            _t(lang, "WPE 保护间隔与早反保护", "WPE Delay & Early Reflections"),
            _t(lang, "查：直达声发闷、辅音损失、静音底噪", "Check: muffled direct, consonant loss, floor"),
            _t(lang, "增大保护间隔 Δ 保早反\n设功率下界 ε 防病态求逆", "Increase Δ for early refl.\nFloor variance ε in silence"),
        ),
        (
            "05", GREEN, TINT_GREEN,
            _t(lang, "DOA 标定与导向失配", "DOA Calibration & Steering"),
            _t(lang, "查：镜像假峰、通道幅相、阵元公差", "Check: mirror peaks, gain-phase, pos tol."),
            _t(lang, "重测幅相标定 / 分辨镜像混叠\n核对相对传递函数 RTF-vec", "Recalibrate / mirror vs alias\nVerify RTF-vec constraint"),
        ),
        (
            "06", CHARCOAL, TINT_NEUTRAL,
            _t(lang, "波束对角加载与后置降噪", "Beamformer Loading & Post-Filter"),
            _t(lang, "查：目标相消、低频 WNG 跌落、音乐噪", "Check: target cancel, WNG drop, musical noise"),
            _t(lang, r"改用迹相对加载 $\alpha_{\mathrm{dl}}$ / 净 $\mathbf{R}_{nn}$" + "\n调后置谱平滑系数",
               r"Trace-relative $\alpha_{\mathrm{dl}}$ / clean $\mathbf{R}_{nn}$" + "\nTune post-filter smoothing"),
        ),
    ]

    ax.text(0.26, 0.892, _t(lang, "主干诊断关卡（正常则向下推进）", r"Main Diagnostic Gate (Pass $\to$ Next)"), fontsize=9.8, fontweight="semibold", color=BLUE, ha="center", va="center")
    ax.text(0.79, 0.892, _t(lang, "异常分支 → 优先处置动作", r"Anomaly Branch $\to$ Action"), fontsize=9.8, fontweight="semibold", color=RED, ha="center", va="center")

    top_y = 0.865
    row_h = 0.118
    gap = 0.025

    for idx, (num, col, tint, title, metric, action) in enumerate(stages):
        y0 = top_y - (idx + 1) * row_h - idx * gap
        ym = y0 + row_h * 0.50

        _card(ax, 0.01, y0, 0.51, row_h, fc=AXES_BG, ec=col, lw=1.3, radius=0.016)
        add_step_badge(ax, 0.048, y0 + row_h * 0.68, num, color=col, fontsize=9.7)
        ax.text(0.095, y0 + row_h * 0.68, title, fontsize=10.0, fontweight="semibold", color=col, ha="left", va="center")
        ax.text(0.026, y0 + row_h * 0.25, metric, fontsize=9.7, color=INK, ha="left", va="center")

        _arrow(ax, (0.522, ym), (0.608, ym), color=RED, lw=1.35, ms=10.5)
        ax.text(0.565, ym + 0.026, _t(lang, "异常", "Fail"), fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center")

        _card(ax, 0.612, y0, 0.378, row_h, fc=tint, ec=col, lw=1.1, radius=0.016)
        ax.text(0.630, ym, action, fontsize=9.7, color=INK, ha="left", va="center", linespacing=1.22)

        if idx < len(stages) - 1:
            y_next_top = y0 - gap
            _arrow(ax, (0.26, y0), (0.26, y_next_top), color=GREEN, lw=1.45, ms=10.5)
            ax.text(0.288, y0 - gap * 0.5, _t(lang, "正常", "Pass"), fontsize=9.7, fontweight="semibold", color=GREEN, ha="left", va="center")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "麦克风阵列系统六级上游优先排障决策树",
            "Six-Stage Upstream-First Troubleshooting Decision Tree for Microphone Arrays",
        ),
        y=0.978,
    )
    return fig


# ===========================================================================
# 11. fig179_matrix_products_schur.png
# ===========================================================================
def build_fig179_matrix_products_schur(lang: str = "zh") -> matplotlib.figure.Figure:
    """Three matrix products (Hadamard/Kronecker/Khatri-Rao) + coarray + Schur complement (all >= 9.6 pt)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(8.9, 6.25))
    gs = GridSpec(1, 2, width_ratios=[1.14, 1.02], wspace=0.09)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # --- Panel (a): Matrix products color grids + 3-mic sparse -> 7-elem coarray ---
    ax_a.axis("off")
    ax_a.set_xlim(0.0, 1.0)
    ax_a.set_ylim(0.0, 1.0)
    _card(ax_a, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    def draw_mat(ax, x0, y0, cell_w, cell_h, mat, colors_2d, title, dim_str):
        nrows, ncols = len(mat), len(mat[0])
        w, h = ncols * cell_w, nrows * cell_h
        ax.text(x0 + w / 2, y0 + h + 0.032, title, fontsize=9.8, fontweight="semibold", color=INK, ha="center", va="center")
        for r in range(nrows):
            for c_i in range(ncols):
                rx = x0 + c_i * cell_w
                ry = y0 + (nrows - 1 - r) * cell_h
                ax.add_patch(Rectangle((rx, ry), cell_w, cell_h, fc=colors_2d[r][c_i], ec=BORDER, lw=0.8, zorder=3))
                ax.text(rx + cell_w / 2, ry + cell_h / 2, str(mat[r][c_i]), fontsize=9.6, color=INK, ha="center", va="center", zorder=4)
        ax.text(x0 + w / 2, y0 - 0.028, dim_str, fontsize=9.6, color=MUTED, ha="center", va="center")

    P_mat = [[1, 2], [0, 3]]
    Q_mat = [[4, 5], [6, 7]]
    draw_mat(ax_a, 0.04, 0.77, 0.072, 0.062, P_mat, [[TINT_BLUE, TINT_PURPLE], [TINT_BLUE, TINT_PURPLE]], r"$\mathbf{P}$", "2×2")
    draw_mat(ax_a, 0.23, 0.77, 0.072, 0.062, Q_mat, [[TINT_GREEN, TINT_AMBER], [TINT_GREEN, TINT_AMBER]], r"$\mathbf{Q}$", "2×2")

    H_mat = [[4, 10], [0, 21]]
    draw_mat(ax_a, 0.44, 0.77, 0.076, 0.062, H_mat, [[TINT_BLUE, TINT_AMBER], [TINT_BLUE, TINT_AMBER]], r"$\mathbf{P}\odot\mathbf{Q}$", _t(lang, "逐元素", "Hadamard"))

    KR_mat = [[4, 10], [6, 14], [0, 15], [0, 21]]
    KR_col = [[TINT_BLUE, TINT_PURPLE]] * 4
    draw_mat(ax_a, 0.70, 0.56, 0.095, 0.062, KR_mat, KR_col, r"$\mathbf{P}\diamond\mathbf{Q}$", _t(lang, "按列 4×2", "Khatri 4×2"))

    K_mat = [[4, 5, 8, 10], [6, 7, 12, 14], [0, 0, 12, 15], [0, 0, 18, 21]]
    K_col = [
        [TINT_BLUE, TINT_BLUE, TINT_PURPLE, TINT_PURPLE],
        [TINT_BLUE, TINT_BLUE, TINT_PURPLE, TINT_PURPLE],
        [TINT_GREEN, TINT_GREEN, TINT_AMBER, TINT_AMBER],
        [TINT_GREEN, TINT_GREEN, TINT_AMBER, TINT_AMBER],
    ]
    draw_mat(ax_a, 0.06, 0.40, 0.088, 0.060, K_mat, K_col, r"$\mathbf{P}\otimes\mathbf{Q}$", _t(lang, "分块 4×4", "Kron 4×4"))

    # Bottom sub-card: Sparse coarray
    _card(ax_a, 0.03, 0.03, 0.94, 0.285, fc=TINT_GREEN, ec=GREEN, lw=1.1, radius=0.025)
    ax_a.text(
        0.50, 0.270,
        _t(
            lang,
            r"虚拟协同阵：$\mathrm{vec}(\mathbf{R}_{xx})=(\mathbf{A}^*\diamond\mathbf{A})\mathbf{p}+\sigma^2\mathrm{vec}(\mathbf{I})$",
            r"Coarray: $\mathrm{vec}(\mathbf{R}_{xx})=(\mathbf{A}^*\diamond\mathbf{A})\mathbf{p}+\sigma^2\mathrm{vec}(\mathbf{I})$",
        ),
        fontsize=9.6, fontweight="semibold", color=GREEN, ha="center", va="center",
    )
    ax_a.text(0.055, 0.190, _t(lang, "3 物理麦", "3 phys"), fontsize=9.6, color=BLUE, ha="left", va="center")
    for k in range(-3, 4):
        px = 0.34 + (k + 3) * 0.095
        if k in (0, 1, 3):
            ax_a.scatter([px], [0.190], color=BLUE, s=48, zorder=5)
        else:
            ax_a.scatter([px], [0.190], facecolors="none", edgecolors=BORDER, s=32, ls="--", zorder=4)
    ax_a.text(0.055, 0.115, _t(lang, "7 虚拟阵", "7 virt"), fontsize=9.6, color=GREEN, fontweight="semibold", ha="left", va="center")
    for k in range(-3, 4):
        px = 0.34 + (k + 3) * 0.095
        ax_a.scatter([px], [0.115], color=GREEN, marker="s", s=46, zorder=5)
        ax_a.text(px, 0.062, f"{k:+d}" if k != 0 else "0", fontsize=9.6, color=INK, ha="center", va="center")
    ax_a.set_title(_t(lang, "(a) 三大矩阵积与稀疏协同阵", "(a) Matrix Products & Coarray"), fontsize=FS_TITLE, pad=8)

    # --- Panel (b): 2x2 Block Gaussian Elimination -> Schur Complement ---
    ax_b.axis("off")
    ax_b.set_xlim(0.0, 1.0)
    ax_b.set_ylim(0.0, 1.0)
    _card(ax_b, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    def draw_block2x2(ax, x0, y0, bw, bh, labels, fills, ecs, header):
        ax.text(x0 + bw, y0 + 2 * bh + 0.032, header, fontsize=9.7, fontweight="semibold", color=INK, ha="center", va="center")
        pos_list = [(x0, y0 + bh), (x0 + bw, y0 + bh), (x0, y0), (x0 + bw, y0)]
        for (px, py), lbl, fc, ec in zip(pos_list, labels, fills, ecs):
            ax.add_patch(Rectangle((px, py), bw, bh, fc=fc, ec=ec, lw=1.25, zorder=3))
            ax.text(px + bw / 2, py + bh / 2, lbl, fontsize=9.6, fontweight="semibold", color=INK, ha="center", va="center", zorder=4)

    add_step_badge(ax_b, 0.085, 0.85, "01", color=BLUE, fontsize=9.6)
    draw_block2x2(
        ax_b, 0.16, 0.74, 0.16, 0.088,
        [r"$\mathbf{A}$", r"$\mathbf{B}$", r"$\mathbf{C}$", r"$\mathbf{D}$"],
        [TINT_BLUE, TINT_PURPLE, TINT_AMBER, TINT_NEUTRAL],
        [BLUE, PURPLE, AMBER, CHARCOAL],
        _t(lang, "原分块阵 M", "Block M"),
    )
    ax_b.text(0.52, 0.83, _t(lang, "目标：消左下块 C\n解耦两子块依赖", "Goal: zero out C\nto decouple blocks"), fontsize=9.6, color=MUTED, ha="left", va="center", linespacing=1.22)

    _arrow(ax_b, (0.32, 0.735), (0.32, 0.675), color=CHARCOAL, lw=1.35, ms=9.5)
    add_step_badge(ax_b, 0.085, 0.58, "02", color=AMBER, fontsize=9.6)
    _card(ax_b, 0.15, 0.485, 0.81, 0.185, fc=TINT_AMBER, ec=AMBER, lw=1.15, radius=0.022)
    ax_b.text(0.175, 0.625, _t(lang, "左乘消元阵：", "Left-mul L:"), fontsize=9.6, fontweight="semibold", color=AMBER, ha="left", va="center")
    ex0, ey0, ebw, ebh = 0.54, 0.505, 0.19, 0.072
    for (px, py), lbl in zip(
        [(ex0, ey0 + ebh), (ex0 + ebw, ey0 + ebh), (ex0, ey0), (ex0 + ebw, ey0)],
        [r"$\mathbf{I}$", r"$\mathbf{0}$", r"$-\mathbf{C}\mathbf{A}^{-1}$", r"$\mathbf{I}$"],
    ):
        ax_b.add_patch(Rectangle((px, py), ebw, ebh, fc=AXES_BG, ec=AMBER, lw=1.0, zorder=4))
        ax_b.text(px + ebw / 2, py + ebh / 2, lbl, fontsize=9.6, color=INK, ha="center", va="center", zorder=5)
    ax_b.text(0.175, 0.540, _t(lang, r"行2$\leftarrow$行2$-$" + "\n" + r"$\mathbf{C}\mathbf{A}^{-1}$行1", r"R2$\leftarrow$R2$-$" + "\n" + r"$\mathbf{C}\mathbf{A}^{-1}$R1"), fontsize=9.6, color=INK, ha="left", va="center", linespacing=1.15)

    _arrow(ax_b, (0.32, 0.482), (0.32, 0.430), color=GREEN, lw=1.45, ms=10.0)
    add_step_badge(ax_b, 0.085, 0.30, "03", color=GREEN, fontsize=9.6)
    draw_block2x2(
        ax_b, 0.15, 0.21, 0.29, 0.088,
        [r"$\mathbf{A}$", r"$\mathbf{B}$", r"$\mathbf{0}$", r"$\mathbf{S}=\mathbf{D}-\mathbf{C}\mathbf{A}^{-1}\mathbf{B}$"],
        [TINT_BLUE, TINT_PURPLE, AXES_BG, TINT_GREEN],
        [BLUE, PURPLE, BORDER, GREEN],
        _t(lang, "消元结果（右下即舒尔补）", "Eliminated (Schur S)"),
    )
    ax_b.text(0.755, 0.295, _t(lang, "精确消零！\nS 聚耦合", "Zeroed!\nSchur S"), fontsize=9.6, fontweight="semibold", color=GREEN, ha="left", va="center", linespacing=1.20)

    _card(ax_b, 0.03, 0.03, 0.94, 0.145, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, radius=0.02)
    ax_b.text(
        0.50, 0.102,
        _t(
            lang,
            r"$\det\mathbf{M}=\det\mathbf{A}\det\mathbf{S}$" + "\n"
            + r"$\mathbf{A}\succ\mathbf{0}$ 时 $\mathbf{M}\succeq\mathbf{0}\Leftrightarrow\mathbf{S}\succeq\mathbf{0}$",
            r"$\det\mathbf{M}=\det\mathbf{A}\det\mathbf{S}$" + "\n"
            + r"For $\mathbf{A}\succ\mathbf{0}$: $\mathbf{M}\succeq\mathbf{0}\Leftrightarrow\mathbf{S}\succeq\mathbf{0}$",
        ),
        fontsize=9.6, color=INK, ha="center", va="center", linespacing=1.22,
    )
    ax_b.set_title(_t(lang, "(b) 分块高斯消元导出舒尔补", r"(b) Block Elimination $\to$ Schur"), fontsize=FS_TITLE, pad=8)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "阵列矩阵三大乘积（Hadamard / Kronecker / Khatri-Rao）与舒尔补导出",
            "Matrix Products (Hadamard, Kronecker, Khatri-Rao) & Schur Complement",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.015, right=0.985, top=0.89, bottom=0.02)
    return fig


# ===========================================================================
# 12. fig180_is_div_heavy_tail_hungarian.png
# ===========================================================================
def build_fig180_is_div_heavy_tail_hungarian(lang: str = "zh") -> matplotlib.figure.Figure:
    """2x2 panorama: IS/KL/L2 divergences, heavy-tail PDFs, EKF/UKF/PF (full legend), Hungarian (aligned with App C)."""
    apply_book_style(lang)
    fig = plt.figure(figsize=(9.0, 8.20))
    gs = GridSpec(2, 2, wspace=0.24, hspace=0.64)

    # --- (a) Euclidean vs KL vs Itakura-Saito divergence ---
    ax_a = fig.add_subplot(gs[0, 0])
    _style_axis(ax_a)
    v = 1.0
    v_hat = np.linspace(0.22, 2.8, 300)
    d_euc = 0.5 * (v - v_hat) ** 2
    d_kl = v * np.log(v / v_hat) - v + v_hat
    d_is = (v / v_hat) - np.log(v / v_hat) - 1.0

    ax_a.plot(v_hat, d_is, color=BLUE, ls="-", lw=2.1, label=_t(lang, "IS 散度", "IS div."))
    ax_a.plot(v_hat, d_kl, color=AMBER, ls="-.", lw=1.9, label=_t(lang, "广义 KL", "Gen. KL"))
    ax_a.plot(v_hat, d_euc, color=MUTED, ls="--", lw=1.8, label=_t(lang, "欧氏 L2", "L2 norm"))
    ax_a.axvline(1.0, color=GREEN, ls=":", lw=1.1)
    ax_a.scatter([1.0], [0.0], color=GREEN, s=42, zorder=5)

    add_callout_box(
        ax_a,
        _t(lang, "低估惩罚极陡\n护弱高频成分", "Steep under-est.\npreserves highs"),
        xy=(0.35, (1 / 0.35) - math.log(1 / 0.35) - 1),
        xytext=(1.12, 1.92),
        color=BLUE,
        fontsize=9.7,
        rad=-0.16,
    )
    ax_a.set_xlim(0.2, 2.8)
    ax_a.set_ylim(-0.08, 2.75)
    ax_a.set_xlabel(_t(lang, r"模型功率估计 $\hat{v}$（真值 $v=1$）", r"Power estimate $\hat{v}$ (true $v=1$)"), fontsize=FS_LABEL)
    ax_a.set_ylabel(_t(lang, r"散度 $D(v \parallel \hat{v})$", r"Divergence $D(v \parallel \hat{v})$"), fontsize=FS_LABEL)
    ax_a.set_title(_t(lang, "(a) 欧氏 / KL / IS 散度", "(a) L2 vs. KL vs. IS Div."), fontsize=FS_TITLE)
    place_top_legend(ax_a, ncol=3, fontsize=9.7)

    # --- (b) Gaussian vs heavy-tailed Laplace & GGD ---
    ax_b = fig.add_subplot(gs[0, 1])
    _style_axis(ax_b)
    x = np.linspace(-4.2, 4.2, 500)

    def ggd_unit_var(vals: np.ndarray, beta: float) -> np.ndarray:
        alpha = math.sqrt(math.gamma(1.0 / beta) / math.gamma(3.0 / beta))
        return (beta / (2.0 * alpha * math.gamma(1.0 / beta))) * np.exp(-((np.abs(vals) / alpha) ** beta))

    p_gauss = ggd_unit_var(x, 2.0)
    p_lap = ggd_unit_var(x, 1.0)
    p_super = ggd_unit_var(x, 0.65)

    ax_b.plot(x, p_gauss, color=MUTED, ls="--", lw=1.8, label=_t(lang, "高斯 (β=2)", "Gauss (β=2)"))
    ax_b.plot(x, p_lap, color=BLUE, ls="-", lw=2.0, label=_t(lang, "拉普拉斯 (β=1)", "Laplace (β=1)"))
    ax_b.plot(x, p_super, color=PURPLE, ls="-.", lw=1.9, label=_t(lang, "超高斯 (0.65)", "GGD (0.65)"))

    ax_b.fill_between(x, p_gauss, p_lap, where=(np.abs(x) > 2.2), color=TINT_PURPLE, alpha=0.85, zorder=1)
    add_callout_box(
        ax_b,
        _t(lang, "尖峰 + 重尾\n破旋转模糊", "Sharp peak + tail\nbreaks ambiguity"),
        xy=(2.75, float(ggd_unit_var(np.array([2.75]), 1.0)[0])),
        xytext=(0.95, 0.92),
        color=PURPLE,
        fontsize=9.7,
        rad=-0.16,
    )
    ax_b.set_xlim(-4.2, 4.2)
    ax_b.set_ylim(0.0, 1.54)
    ax_b.set_xlabel(_t(lang, "标准化幅度 x（σ²=1）", "Normalized amp. x (σ²=1)"), fontsize=FS_LABEL)
    ax_b.set_ylabel(_t(lang, "概率密度 p(x)", "Density p(x)"), fontsize=FS_LABEL)
    ax_b.set_title(_t(lang, "(b) 高斯 vs 语音重尾分布", "(b) Gaussian vs. Heavy-Tailed"), fontsize=FS_TITLE)
    place_top_legend(ax_b, ncol=3, fontsize=9.7)

    # --- (c) Nonlinear polar->Cartesian propagation: EKF vs UKF vs PF (COMPLETE LEGEND!) ---
    ax_c = fig.add_subplot(gs[1, 0])
    _style_axis(ax_c)
    rng = np.random.default_rng(1805)
    r_mu, th_mu = 2.2, math.radians(52.0)
    r_std, th_std = 0.08, math.radians(24.0)

    n_mc = 420
    r_s = rng.normal(r_mu, r_std, n_mc)
    th_s = rng.normal(th_mu, th_std, n_mc)
    xs = r_s * np.cos(th_s)
    ys = r_s * np.sin(th_s)
    pf_mean = np.array([xs.mean(), ys.mean()])

    ekf_mean = np.array([r_mu * math.cos(th_mu), r_mu * math.sin(th_mu)])
    J_mat = np.array([
        [math.cos(th_mu), -r_mu * math.sin(th_mu)],
        [math.sin(th_mu), r_mu * math.cos(th_mu)],
    ])
    P_pol = np.diag([r_std ** 2, th_std ** 2])
    P_ekf = J_mat @ P_pol @ J_mat.T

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

    ax_c.scatter(xs, ys, s=9, color=BLUE, alpha=0.28, edgecolors="none", zorder=2, label=_t(lang, "PF 粒子云", "PF cloud"))
    plot_cov_ellipse(ax_c, ekf_mean, P_ekf, RED, "--", _t(lang, "EKF 椭圆", "EKF ell."))
    plot_cov_ellipse(ax_c, ukf_mean, P_ukf, GREEN, "-", _t(lang, "UKF 椭圆", "UKF ell."))
    ax_c.scatter(sig_xy[:, 0], sig_xy[:, 1], color=GREEN, marker="D", s=36, edgecolor="#FFFFFF", lw=0.7, zorder=6,
                 label=_t(lang, "UKF Sigma 点", "UKF sigma"))
    ax_c.scatter([ekf_mean[0]], [ekf_mean[1]], color=RED, marker="x", s=54, lw=1.8, zorder=7,
                 label=_t(lang, "EKF 均值", "EKF mean"))
    ax_c.scatter([pf_mean[0]], [pf_mean[1]], color=BLUE, marker="o", s=40, edgecolor="#FFFFFF", lw=0.8, zorder=7,
                 label=_t(lang, "PF 均值", "PF mean"))

    ax_c.set_xlim(-1.05, 2.85)
    ax_c.set_ylim(-0.65, 2.95)
    ax_c.set_xlabel(_t(lang, "笛卡尔 x = r cos θ (m)", "Cartesian x = r cos θ (m)"), fontsize=FS_LABEL)
    ax_c.set_ylabel(_t(lang, "y = r sin θ (m)", "y = r sin θ (m)"), fontsize=FS_LABEL)
    ax_c.set_title(_t(lang, "(c) 非线性传播：EKF / UKF / PF", "(c) Nonlinear: EKF / UKF / PF"), fontsize=FS_TITLE)
    place_top_legend(ax_c, ncol=3, fontsize=9.7)

    # --- (d) 3x3 Cost Matrix Hungarian Optimal Assignment (STRICTLY ALIGNED WITH APP C §18.5.3!) ---
    ax_d = fig.add_subplot(gs[1, 1])
    ax_d.axis("off")
    ax_d.set_xlim(0.0, 1.0)
    ax_d.set_ylim(0.0, 1.0)
    _card(ax_d, 0.01, 0.01, 0.98, 0.97, fc=AXES_BG, ec=BORDER, lw=1.0, radius=0.025)

    # Exact App C §18.5.3 worked example matrix:
    # [[2, 4, 7], [3, 9, 8], [8, 4, 5]]
    # Hungarian optimal: (0,1)=4, (1,0)=3, (2,2)=5 -> sum = 12
    # Greedy picks global min (0,0)=2, then (2,1)=4, forced into (1,2)=8 -> sum = 14
    C = np.array([[2, 4, 7], [3, 9, 8], [8, 4, 5]], dtype=int)
    best_perm = min(itertools.permutations(range(3)), key=lambda p: sum(int(C[r, p[r]]) for r in range(3)))
    opt_set = {(r, best_perm[r]) for r in range(3)}
    opt_cost = sum(int(C[r, c_i]) for r, c_i in opt_set)
    greedy_set = {(0, 0), (2, 1), (1, 2)}
    greedy_cost = sum(int(C[r, c_i]) for r, c_i in greedy_set)
    assert opt_cost == 12 and greedy_cost == 14

    gx0, gy0 = 0.21, 0.30
    cw, ch = 0.185, 0.185
    row_lbls = [_t(lang, "参考 1", "Ref 1"), _t(lang, "参考 2", "Ref 2"), _t(lang, "参考 3", "Ref 3")]
    col_lbls = [_t(lang, "槽 1", "Hyp 1"), _t(lang, "槽 2", "Hyp 2"), _t(lang, "槽 3", "Hyp 3")]

    for j in range(3):
        ax_d.text(gx0 + (j + 0.5) * cw, gy0 + 3 * ch + 0.048, col_lbls[j], fontsize=9.7, fontweight="semibold", color=MUTED, ha="center", va="center")
    for i in range(3):
        ax_d.text(gx0 - 0.030, gy0 + (2 - i + 0.5) * ch, row_lbls[i], fontsize=9.7, fontweight="semibold", color=MUTED, ha="right", va="center")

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
                rx + cw / 2, ry + ch / 2, str(C[i, j]),
                fontsize=11.0, fontweight="semibold" if (in_opt or in_greedy) else "normal",
                color=GREEN if in_opt else (RED if in_greedy else INK),
                ha="center", va="center", zorder=4,
            )

    _card(ax_d, 0.785, 0.60, 0.185, 0.23, fc=TINT_GREEN, ec=GREEN, lw=1.4, radius=0.02)
    ax_d.text(0.878, 0.715, _t(lang, f"匈牙利\n最优\n={opt_cost}", f"Hung.\nOpt\n={opt_cost}"), fontsize=9.7, fontweight="semibold", color=GREEN, ha="center", va="center", linespacing=1.15)

    _card(ax_d, 0.785, 0.32, 0.185, 0.23, fc=TINT_RED, ec=RED, lw=1.2, ls="--", radius=0.02)
    ax_d.text(0.878, 0.435, _t(lang, f"贪心\n陷阱\n={greedy_cost}", f"Greedy\nTrap\n={greedy_cost}"), fontsize=9.7, fontweight="semibold", color=RED, ha="center", va="center", linespacing=1.15)

    _card(ax_d, 0.03, 0.04, 0.94, 0.21, fc=TINT_NEUTRAL, ec=BORDER, lw=0.95, radius=0.02)
    ax_d.text(
        0.50, 0.145,
        _t(
            lang,
            f"匈牙利 (1→2, 2→1, 3→3)：4+3+5 = {opt_cost}\n贪心 (1→1, 3→2, 2→3)：2+4+8 = {greedy_cost}",
            f"Hungarian (1$\\to$2, 2$\\to$1, 3$\\to$3): 4+3+5 = {opt_cost}\nGreedy (1$\\to$1, 3$\\to$2, 2$\\to$3): 2+4+8 = {greedy_cost}",
        ),
        fontsize=9.7, color=INK, ha="center", va="center", linespacing=1.25,
    )
    ax_d.set_title(_t(lang, "(d) 3×3 匈牙利最优指派（同正文）", "(d) 3×3 Hungarian Assignment"), fontsize=FS_TITLE, pad=8)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "高阶统计与指派全景：散度、重尾先验、非线性滤波与匈牙利匹配",
            "Advanced Statistics & Assignment: Divergences, Heavy Tails, Filtering, and Matching",
        ),
        y=0.975,
    )
    fig.subplots_adjust(left=0.08, right=0.98, top=0.835, bottom=0.065)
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
