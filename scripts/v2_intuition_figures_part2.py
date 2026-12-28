# -*- coding: utf-8 -*-
"""v2.0 native bilingual high-impact intuition figures — Part 2 (fig201..fig220).

Twenty publication-grade, native bilingual intuition figures covering Chapters 6–15
(AEC, WPE, Speech Separation, Tracking, Real-Time Engineering, Acoustic Imaging,
Spatial/Wearable Arrays, Speaker Diarization, and Frontend Cascade Architecture):

  1. fig201_aec_room_loop_four_states.png
  2. fig202_pbfdaf_circular_snake.png
  3. fig203_aec_doubletalk_kickoff.png
  4. fig204_webrtc_dual_filter_flow.png
  5. fig205_aec_hybrid_cascade_res.png
  6. fig206_wpe_ols_vs_irls_seesaw.png
  7. fig207_wpe_mclp_stacking.png
  8. fig208_neural_dereverb_taxonomy.png
  9. fig209_ica_spire_bell_and_four_locks.png
 10. fig210_cgmm_vs_cacgmm_sphere.png
 11. fig211_neural_separation_architectures.png
 12. fig212_kf_trust_seesaw.png
 13. fig213_pf_comic_and_circular_compass.png
 14. fig214_phd_area_cake_intuition.png
 15. fig215_wola_four_layer_hann.png
 16. fig216_sro_100ppm_countdown.png
 17. fig217_nah_evanescent_and_clean_onion.png
 18. fig218_foa_petals_and_binaural_brir.png
 19. fig219_speaker_embedding_and_diarization_pipe.png
 20. fig220_cascade_order_disaster.png

Standalone CLI usage (from repository root):
    .venv/bin/python scripts/v2_intuition_figures_part2.py --lang both
    .venv/bin/python scripts/v2_intuition_figures_part2.py --lang zh --only fig202,fig206
"""
from __future__ import annotations

import argparse
import hashlib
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
import numpy as np
from PIL import Image

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        DEFAULT_DPI,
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
        strip_figure_prefix,
    )
except ModuleNotFoundError:
    from plot_style import (  # type: ignore[no-redef]
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
        DEFAULT_DPI,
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
        strip_figure_prefix,
    )

OUT_DIR_ZH = ROOT / "figures"
OUT_DIR_EN = ROOT / "figures_en"

# Canvas width kept <= 8.9 in so raw font >= 9.8 pt always satisfies
# Gate D: A4-scaled equivalent >= 7.0 pt at 6.5 in (9.8 * 6.5 / 8.9 = 7.16 pt).
FIG_W = 8.9
FS_BODY = 9.8
FS_NOTE = 9.8
FS_AXIS_T = 11.0
FS_SUP_V2 = 13.4

_CJK_OR_FULLWIDTH_RE = re.compile(
    r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]"
)


# ---------------------------------------------------------------------------
# Shared lightweight drawing helpers
# ---------------------------------------------------------------------------
def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _prep(lang: str, figsize: tuple[float, float]) -> matplotlib.figure.Figure:
    apply_book_style(lang=lang)
    plt.rcParams.update(
        {
            "font.size": 10.2,
            "axes.titlesize": FS_AXIS_T,
            "axes.labelsize": 10.2,
            "xtick.labelsize": 9.8,
            "ytick.labelsize": 9.8,
            "legend.fontsize": 9.8,
        }
    )
    return plt.figure(figsize=figsize, facecolor=PAPER_BG)


def _setup_canvas(ax: plt.Axes, xlim: tuple[float, float] = (0.0, 1.0), ylim: tuple[float, float] = (0.0, 1.0)) -> None:
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")


def _pill_label(
    ax: plt.Axes,
    x: float,
    y: float,
    text: str,
    *,
    color: str = INK,
    fc: str = PAPER_BG,
    ec: str = "none",
    lw: float = 0.0,
    fontsize: float = FS_NOTE,
    fontweight: str = "normal",
    ha: str = "center",
    va: str = "center",
    pad: float = 0.22,
    zorder: int = 8,
    transform: object | None = None,
) -> mtext.Text:
    kw: dict = {
        "fontsize": fontsize,
        "fontweight": fontweight,
        "color": color,
        "ha": ha,
        "va": va,
        "zorder": zorder,
        "bbox": {
            "boxstyle": f"round,pad={pad},rounding_size=0.18",
            "facecolor": fc,
            "edgecolor": ec,
            "linewidth": lw,
            "alpha": 0.96,
        },
    }
    if transform is not None:
        kw["transform"] = transform
    return ax.text(x, y, text, **kw)


def _arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.5,
    ls: str = "-",
    rad: float = 0.0,
    style: str = "-|>",
    ms: float = 11.5,
    zorder: int = 4,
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
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _panel_frame(
    ax: plt.Axes,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str = AXES_BG,
    ec: str = BORDER,
    lw: float = 1.1,
    ls: str = "-",
    r: float = 0.025,
    zorder: int = 1,
) -> FancyBboxPatch:
    p = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        linestyle=ls,
        zorder=zorder,
    )
    ax.add_patch(p)
    return p


def _edge_arrow(
    ax: plt.Axes,
    box_a: FancyBboxPatch,
    box_b: FancyBboxPatch,
    side_a: str,
    side_b: str,
    *,
    color: str = CHARCOAL,
    lw: float = 1.5,
    ls: str = "-",
    rad: float = 0.0,
    gap: float = 0.008,
    ms: float = 11.5,
    zorder: int = 4,
) -> FancyArrowPatch:
    """Connect two FancyBboxPatch objects cleanly from edge midpoint to edge midpoint."""
    def _pt(box: FancyBboxPatch, side: str) -> tuple[float, float]:
        x0, y0 = box.get_x(), box.get_y()
        w, h = box.get_width(), box.get_height()
        if side == "right":
            return (x0 + w + gap, y0 + 0.5 * h)
        if side == "left":
            return (x0 - gap, y0 + 0.5 * h)
        if side == "top":
            return (x0 + 0.5 * w, y0 + h + gap)
        if side == "bottom":
            return (x0 + 0.5 * w, y0 - gap)
        raise ValueError(f"Unknown side {side!r}")

    return _arrow(ax, _pt(box_a, side_a), _pt(box_b, side_b), color=color, lw=lw, ls=ls, rad=rad, ms=ms, zorder=zorder)


# ===========================================================================
# 1. fig201_aec_room_loop_four_states (Ch.06)
# ===========================================================================
def build_fig201_aec_room_loop_four_states(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.0))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.12, 1.0], height_ratios=[1.05, 1.0], wspace=0.22, hspace=0.52)

    # (a) Cross-end physical echo loop
    ax_a = fig.add_subplot(gs[:, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    # Background zones
    _panel_frame(ax_a, 0.02, 0.72, 0.96, 0.25, fc=TINT_BLUE, ec=BLUE, lw=1.0, ls="--", r=0.02, zorder=1)
    ax_a.text(0.50, 0.938, _t(lang, "远端 (通话对方)", "Far-end (Remote Side)"), fontsize=10.0, fontweight="semibold", color=BLUE, ha="center", va="center", zorder=3)

    _panel_frame(ax_a, 0.02, 0.03, 0.96, 0.65, fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, ls="-", r=0.02, zorder=1)
    ax_a.text(0.58, 0.648, _t(lang, "本端房间与设备", "Near-end Room & Device"), fontsize=10.0, fontweight="semibold", color=INK, ha="center", va="center", zorder=3)

    b_far, _ = draw_auto_box(
        ax_a, 0.50, 0.82,
        _t(lang, "远端说话人\n发出参考信号 x[n]", "Far-end Talker\nReference x[n]"),
        min_w=0.56, min_h=0.12, fontsize=9.8, fc=AXES_BG, ec=BLUE, lw=1.3, text_color=INK,
    )
    b_spk, _ = draw_auto_box(
        ax_a, 0.24, 0.52,
        _t(lang, "扬声器播放\nx[n]", "Loudspeaker\nx[n]"),
        min_w=0.32, min_h=0.11, fontsize=9.8, fc=TINT_RED, ec=RED, lw=1.3,
    )
    b_room, _ = draw_auto_box(
        ax_a, 0.75, 0.52,
        _t(lang, "房间回声路径\nh[n] (反射/延迟)", "Room Echo Path\nh[n] (Delay/Reverb)"),
        min_w=0.38, min_h=0.11, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.3,
    )
    b_mic, _ = draw_auto_box(
        ax_a, 0.75, 0.30,
        _t(lang, "麦克风拾音 d[n]\n= x*h + s[n] + v[n]", "Mic Capture d[n]\n= x*h + s[n] + v[n]"),
        min_w=0.40, min_h=0.12, fontsize=9.8, fc=AXES_BG, ec=CHARCOAL, lw=1.3,
    )
    b_aec, _ = draw_auto_box(
        ax_a, 0.26, 0.30,
        _t(lang, "自适应滤波器\n估计回声 ŷ[n] = ĥ*x", "Adaptive Filter\nEst. Echo ŷ[n] = ĥ*x"),
        min_w=0.38, min_h=0.12, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.3,
    )
    b_out, _ = draw_auto_box(
        ax_a, 0.50, 0.11,
        _t(lang, "相减输出 e[n] = d[n] − ŷ[n]\n(理想仅留近端人声 s[n])", "Residual e[n] = d[n] − ŷ[n]\n(Target: Near-end s[n] Only)"),
        min_w=0.66, min_h=0.11, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.4, text_color=INK,
    )

    _arrow(ax_a, (0.30, 0.755), (0.24, 0.585), color=BLUE, lw=1.6)
    _edge_arrow(ax_a, b_spk, b_room, "right", "left", color=RED, lw=1.6)
    _edge_arrow(ax_a, b_room, b_mic, "bottom", "top", color=RED, lw=1.6)
    _edge_arrow(ax_a, b_spk, b_aec, "bottom", "top", color=BLUE, lw=1.5, ls="--")
    _arrow(ax_a, (0.26, 0.235), (0.38, 0.17), color=BLUE, lw=1.5)
    _arrow(ax_a, (0.75, 0.235), (0.62, 0.17), color=CHARCOAL, lw=1.5)
    # Return arrow from output back to far-end on left edge
    _arrow(ax_a, (0.16, 0.11), (0.14, 0.82), color=GREEN, lw=1.5, rad=-0.22)
    _pill_label(ax_a, 0.085, 0.41, _t(lang, "回传\ne[n]", "Send\ne[n]"), color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.8, fontsize=9.8)

    add_panel_label(ax_a, _t(lang, "(a) 跨端声学回声闭环", "(a) Cross-End Acoustic Echo Loop"), x=0.0, y=1.01, fontsize=FS_AXIS_T)

    # (b) Direct subtraction fails above 60 deg / 1.4 cm @ 4 kHz
    ax_b = fig.add_subplot(gs[0, 1])
    phi_deg = np.linspace(2.0, 180.0, 360)
    phi_rad = np.deg2rad(phi_deg)
    gain_db = 20.0 * np.log10(np.abs(1.0 - np.exp(-1j * phi_rad)))

    ax_b.axvspan(0.0, 60.0, color=TINT_GREEN, alpha=0.85, zorder=0)
    ax_b.axvspan(60.0, 180.0, color=TINT_RED, alpha=0.75, zorder=0)
    ax_b.axhline(0.0, color=CHARCOAL, ls="--", lw=1.1, zorder=2)
    ax_b.axvline(60.0, color=RED, ls=":", lw=1.4, zorder=2)
    ax_b.plot(phi_deg, gain_db, color=BLUE, lw=2.2, zorder=4)
    ax_b.scatter([60.0, 180.0], [0.0, 6.02], color=[RED, RED], s=42, zorder=5)

    ax_b.set_xlim(0.0, 180.0)
    ax_b.set_ylim(-24.0, 10.0)
    ax_b.set_xticks([0, 60, 120, 180])
    ax_b.set_xticklabels(["0°", "60°\n(1.4 cm)", "120°\n(2.9 cm)", "180°\n(4.3 cm)"])
    ax_b.set_ylabel(_t(lang, "直接相减残差 (dB)", "Direct Sub. Gain (dB)"))
    ax_b.set_xlabel(_t(lang, "相位误差 (括号为 4 kHz 路径差)", "Phase Error (4 kHz Path Offset)"))
    ax_b.grid(True, alpha=0.7)

    _pill_label(ax_b, 28.0, -17.5, _t(lang, "有效抵消", "Cancels"), color=GREEN, fc=AXES_BG, ec=GREEN, lw=0.9, fontsize=9.8)
    _pill_label(ax_b, 126.0, -14.5, _t(lang, "> 60° (1.4 cm)\n直接相减反增!", "> 60° (1.4 cm)\nAmplifies (+6 dB)!"), color=RED, fc=AXES_BG, ec=RED, lw=1.0, fontsize=9.8)
    add_panel_label(ax_b, _t(lang, "(b) 为什么不能直接相减?", "(b) Why Direct Subtraction Fails"), x=0.0, y=1.03, fontsize=FS_AXIS_T)

    # (c) Four-state operating table
    ax_c = fig.add_subplot(gs[1, 1])
    _setup_canvas(ax_c, (0.0, 1.0), (0.0, 1.0))

    cards = [
        (0.25, 0.74, TINT_NEUTRAL, MUTED, _t(lang, "① 静音态\nx≈0, s≈0\n保持权重不动", "1. Silence\nx≈0, s≈0\nHold Weights")),
        (0.75, 0.74, TINT_GREEN, GREEN, _t(lang, "② 远端单讲\nx≠0, s=0\n安全更新 ĥ", "2. Far-end Only\nx≠0, s=0\nUpdate ĥ Safely")),
        (0.25, 0.24, TINT_BLUE, BLUE, _t(lang, "③ 近端单讲\nx=0, s≠0\n冻结 ĥ, 传人声", "3. Near-end Only\nx=0, s≠0\nFreeze ĥ, Pass s")),
        (0.75, 0.24, TINT_RED, RED, _t(lang, "④ 双讲态 (危!)\nx≠0, s≠0\n必须冻结 ĥ!", "4. Double-Talk!\nx≠0, s≠0\nMUST Freeze ĥ!")),
    ]
    for cx, cy, fc, ec, txt in cards:
        draw_auto_box(
            ax_c, cx, cy, txt,
            min_w=0.45, min_h=0.42, max_w=0.47, fontsize=9.8,
            fc=fc, ec=ec, lw=1.4, text_color=INK, fontweight="semibold" if ec == RED else "normal",
        )
    add_panel_label(ax_c, _t(lang, "(c) AEC 四态控制铁律", "(c) Four-State Control Rules"), x=0.0, y=1.03, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "声学回声闭环、60° 相位反增陷阱与四态控制", "Acoustic Echo Loop, 60° Phase-Amplification Trap & Four States"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.975, top=0.90, bottom=0.06)
    return fig


# ===========================================================================
# 2. fig202_pbfdaf_circular_snake (Ch.06, Soul Threshold 6)
# ===========================================================================
def build_fig202_pbfdaf_circular_snake(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.2))
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.0, 1.25, 1.0], wspace=0.14)

    # Exact convolution computation
    x_blk = np.array([1, 2, 3, 4], dtype=int)
    h_ir = np.array([1, 2], dtype=int)
    y_lin = np.convolve(x_blk, h_ir)  # [1, 4, 7, 10, 8]
    y_circ = np.fft.ifft(np.fft.fft(x_blk, 4) * np.fft.fft(h_ir, 4)).real.round().astype(int)  # [9, 4, 7, 10]
    assert list(y_lin) == [1, 4, 7, 10, 8]
    assert list(y_circ) == [9, 4, 7, 10]

    # (a) Linear convolution overflowing 4-slot window
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    draw_auto_box(
        ax_a, 0.50, 0.86,
        _t(lang, "输入 x = [1, 2, 3, 4]\n脉冲 h = [1, 2]", "Input x = [1, 2, 3, 4]\nFilter h = [1, 2]"),
        min_w=0.82, min_h=0.14, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.2,
    )

    # Draw 5 cells of linear convolution: 4 inside window + 1 spilled outside wall
    cell_w = 0.165
    x_start = 0.07
    y_cell = 0.44
    h_cell = 0.17
    for idx, val in enumerate(y_lin):
        cx = x_start + idx * (cell_w + 0.015)
        is_tail = idx == 4
        fc = TINT_RED if is_tail else (TINT_GREEN if idx >= 2 else TINT_NEUTRAL)
        ec = RED if is_tail else (GREEN if idx >= 2 else CHARCOAL)
        _panel_frame(ax_a, cx, y_cell, cell_w, h_cell, fc=fc, ec=ec, lw=1.5 if is_tail else 1.1, r=0.018, zorder=3)
        ax_a.text(cx + cell_w / 2, y_cell + h_cell / 2, str(val), fontsize=11.5, fontweight="semibold", color=RED if is_tail else INK, ha="center", va="center", zorder=4)
        ax_a.text(cx + cell_w / 2, y_cell - 0.045, f"[{idx}]", fontsize=9.8, color=MUTED, ha="center", va="top")

    # Vertical dashed wall at N=4
    wall_x = x_start + 4 * (cell_w + 0.015) - 0.008
    ax_a.plot([wall_x, wall_x], [0.32, 0.70], color=RED, ls="--", lw=1.8, zorder=5)
    _pill_label(ax_a, wall_x - 0.03, 0.70, _t(lang, "N=4 边界", "N=4 Wall"), color=RED, fc=TINT_RED, ec=RED, lw=0.8, fontsize=9.8, ha="right")

    draw_auto_box(
        ax_a, 0.50, 0.16,
        _t(lang, "线性卷积结果 5 格:\n[1, 4, 7, 10 | 8]\n尾部 8 冲出 4 点 FFT!", "Linear Conv. (5 slots):\n[1, 4, 7, 10 | 8]\nTail 8 spills past N=4!"),
        min_w=0.86, min_h=0.20, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.2,
    )
    add_panel_label(ax_a, _t(lang, "(a) 线性卷积冲出墙", "(a) Linear Conv. Spills"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) 4-slot circular disc "Greedy Snake" wrap-around
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (-1.35, 1.35), (-1.45, 1.48))
    ax_b.set_aspect("equal", anchor="N")

    # 4 wedges on clock disc (shifted slightly down so red wrap banner sits cleanly above curved arrow)
    cy_disc = -0.10
    slot_specs = [
        (0, 90, 0, TINT_RED, RED, "0", "1+8=9"),
        (1, 0, -90, TINT_AMBER, AMBER, "1", "4"),
        (2, -90, -180, TINT_GREEN, GREEN, "2", "7"),
        (3, 180, 90, TINT_GREEN, GREEN, "3", "10"),
    ]
    r_out, r_in = 0.84, 0.30
    for idx, t1, t2, fc, ec, s_idx, s_val in slot_specs:
        wedge = Wedge((0.0, cy_disc), r_out, t2, t1, width=r_out - r_in, facecolor=fc, edgecolor=ec, linewidth=1.8, zorder=2)
        ax_b.add_patch(wedge)
        mid_ang = math.radians(0.5 * (t1 + t2))
        r_txt = 0.57
        tx, ty = r_txt * math.cos(mid_ang), cy_disc + r_txt * math.sin(mid_ang)
        ax_b.text(tx, ty + 0.07, s_val, fontsize=11.0, fontweight="semibold", color=RED if idx == 0 else INK, ha="center", va="center", zorder=4)
        ax_b.text(tx, ty - 0.13, _t(lang, f"槽{s_idx}", f"#{s_idx}"), fontsize=9.8, color=MUTED, ha="center", va="center", zorder=4)

    # Center hub
    hub = Circle((0.0, cy_disc), r_in, facecolor=PAPER_BG, edgecolor=BORDER, linewidth=1.2, zorder=3)
    ax_b.add_patch(hub)
    ax_b.text(0.0, cy_disc, _t(lang, "4 点\nFFT", "4-pt\nFFT"), fontsize=10.0, fontweight="semibold", color=INK, ha="center", va="center", zorder=5)

    # Greedy snake red wrap arrow from slot 3 outer rim across top wall into slot 0
    snake_arc = FancyArrowPatch(
        (-0.50, cy_disc + 0.80), (0.48, cy_disc + 0.80),
        arrowstyle="-|>", mutation_scale=16, lw=2.8, color=RED,
        connectionstyle="arc3,rad=-0.50", zorder=6,
    )
    ax_b.add_patch(snake_arc)
    _pill_label(
        ax_b, 0.0, 1.30,
        _t(lang, "尾部 +8 穿墙绕环砸毁 0 号格!", "Tail +8 wraps & smashes Slot #0!"),
        color=RED, fc=TINT_RED, ec=RED, lw=1.1, fontsize=9.8, fontweight="semibold",
    )
    _pill_label(
        ax_b, 0.0, -1.24,
        _t(lang, "后 2 格 [7, 10] 原封未动!", "Last 2 slots [7, 10] untouched!"),
        color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=1.1, fontsize=9.8, fontweight="semibold",
    )
    add_panel_label(ax_b, _t(lang, "(b) 4 格圆盘“贪吃蛇”卷绕", "(b) 4-Slot Circular Wrap-Around"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (c) Overlap-Save (OLS) discard front half, keep back half
    ax_c = fig.add_subplot(gs[0, 2])
    _setup_canvas(ax_c, (-0.04, 1.04), (0.0, 1.0))

    draw_auto_box(
        ax_c, 0.50, 0.86,
        _t(lang, "IFFT 输出 4 点圆周卷积:\n[9, 4, 7, 10]", "4-pt IFFT Circular Output:\n[9, 4, 7, 10]"),
        min_w=0.86, min_h=0.14, fontsize=9.8, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.2,
    )

    # 4 cells split into discard (slot 0 aliased, slot 1 dropped by 50% L<=3 rule) vs keep
    cw = 0.19
    xs = [0.05, 0.26, 0.55, 0.76]
    for i, (cx, val) in enumerate(zip(xs, y_circ)):
        if i == 0:
            fc, ec, tag = TINT_RED, RED, _t(lang, "污染", "Bad")
        elif i == 1:
            fc, ec, tag = TINT_AMBER, AMBER, _t(lang, "舍弃", "Drop")
        else:
            fc, ec, tag = TINT_GREEN, GREEN, _t(lang, "保留", "Keep")
        _panel_frame(ax_c, cx, 0.51, cw, 0.16, fc=fc, ec=ec, lw=1.5, ls="--" if i < 2 else "-", r=0.018, zorder=3)
        ax_c.text(cx + cw / 2, 0.59, str(val), fontsize=11.5, fontweight="semibold", color=ec, ha="center", va="center", zorder=4)
        ax_c.text(cx + cw / 2, 0.70, tag, fontsize=9.8, fontweight="semibold", color=ec, ha="center", va="bottom", zorder=5)

    # Vertical cut line
    ax_c.plot([0.50, 0.50], [0.43, 0.73], color=CHARCOAL, ls="--", lw=1.4, zorder=4)

    draw_auto_box(
        ax_c, 0.50, 0.30,
        _t(
            lang,
            "槽 0 已被尾部 +8 污染；\n50% 重叠按上限 $L=3$ 统一舍弃前半块 [9, 4]",
            "Slot #0 aliased by +8 tail;\n50% OLS ($L\\leq 3$ limit) discards front [9, 4]",
        ),
        min_w=0.96, min_h=0.18, max_w=1.02, fontsize=9.8, fc=TINT_RED, ec=RED, lw=1.2, text_color=INK,
    )
    draw_auto_box(
        ax_c, 0.50, 0.10,
        _t(lang, "保留后半块 [7, 10]：与线性卷积完全一致！", "Keep back half [7, 10]: exact linear conv.!"),
        min_w=0.96, min_h=0.12, max_w=1.02, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.3, text_color=GREEN, fontweight="semibold",
    )
    add_panel_label(ax_c, _t(lang, "(c) 重叠保存 (OLS) 裁切法则", "(c) Overlap-Save Trim Rule"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "4 格圆盘“贪吃蛇穿墙”：3 秒看懂重叠保存为何扔前半块", "4-Slot Circular Wrap-Around: Why Overlap-Save Discards the First Half"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.025, right=0.975, top=0.88, bottom=0.04)
    return fig


# ===========================================================================
# 3. fig203_aec_doubletalk_kickoff (Ch.06, Soul Threshold 6)
# ===========================================================================
def build_fig203_aec_doubletalk_kickoff(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.4))
    gs = GridSpec(3, 1, figure=fig, height_ratios=[1.0, 1.05, 1.0], hspace=0.58)

    # Exact deterministic 1-tap NLMS kickoff simulation
    N = 28
    n = np.arange(N)
    w_true = 0.5
    x = np.ones(N) * 1.0
    x[12:] = np.where(np.arange(N - 12) % 2 == 0, 1.0, -1.0)
    s = np.zeros(N)
    s[10] = 5.0  # Single-beat double-talk burst!
    d = w_true * x + s

    # Run NLMS without DTD (mu=1.0 at kickoff, then slower mu=0.14 to show lingering damage)
    w_no_dtd = np.zeros(N)
    e_no_dtd = np.zeros(N)
    w = 0.5
    for k in range(N):
        y_hat = w * x[k]
        e = d[k] - y_hat
        w_no_dtd[k] = w
        e_no_dtd[k] = e
        mu = 1.0 if k == 10 else 0.14
        w = w + mu * e * x[k] / (x[k] ** 2 + 1e-12)

    # Run NLMS with DTD freeze at k==10
    w_dtd = np.full(N, 0.5)
    e_dtd = d - w_dtd * x

    assert abs(w_no_dtd[10] - 0.5) < 1e-9
    assert abs(w_no_dtd[11] - 5.5) < 1e-9

    # (a) Inputs x[n] and near-end burst s[n]
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axvspan(9.4, 10.6, color=TINT_RED, alpha=0.9, zorder=0)
    ax_a.plot(n, x, color=BLUE, lw=1.7, ls="--", marker="o", ms=3.5, label=_t(lang, "远端参考 x[n]", "Far-end x[n]"))
    ax_a.stem([10], [5.0], linefmt=RED, markerfmt="o", basefmt=" ")
    ax_a.plot([], [], color=RED, lw=2.0, marker="o", ms=5, label=_t(lang, "近端突发人声 s[10] = 5.0", "Near-end Burst s[10] = 5.0"))
    ax_a.set_xlim(-0.5, N - 0.5)
    ax_a.set_ylim(-1.6, 6.2)
    ax_a.set_xticklabels([])
    ax_a.set_ylabel(_t(lang, "信号幅值", "Amplitude"))
    ax_a.grid(True, alpha=0.7)
    _pill_label(ax_a, 14.2, 4.7, _t(lang, "双讲仅 1 拍 (n = 10)", "1-Beat Double-Talk (n = 10)"), color=RED, fc=AXES_BG, ec=RED, lw=0.95, fontsize=9.8, ha="left")
    ax_a.set_title(_t(lang, "(a) 远端持续播放 + 近端突发 1 拍", "(a) Far-End Playback + 1-Beat Near-End Burst"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=2, pad_title=1.06)

    # (b) Filter weight kickoff: 0.5 -> 5.5
    ax_b = fig.add_subplot(gs[1, 0])
    ax_b.axvspan(9.4, 10.6, color=TINT_RED, alpha=0.9, zorder=0)
    ax_b.axhline(0.5, color=CHARCOAL, ls=":", lw=1.2, zorder=1)
    ax_b.plot(n, w_no_dtd, color=RED, lw=2.3, marker="s", ms=4.2, label=_t(lang, "无 DTD：1 拍踢飞至 w = 5.5", "No DTD: Kicked to w = 5.5"))
    ax_b.plot(n, w_dtd, color=GREEN, lw=2.1, ls="-.", marker="^", ms=4.0, label=_t(lang, "有 DTD 冻结：锁死 w = 0.5", "With DTD Freeze: Locked at w = 0.5"))
    ax_b.set_xlim(-0.5, N - 0.5)
    ax_b.set_ylim(-0.3, 6.6)
    ax_b.set_xticklabels([])
    ax_b.set_ylabel(_t(lang, "权重 w[n]", "Weight w[n]"))
    ax_b.grid(True, alpha=0.7)
    add_callout_box(
        ax_b,
        _t(lang, "1 拍踢飞 11 倍!\n0.5 $\\to$ 5.5", "11x Kickoff in 1 Step!\n0.5 $\\to$ 5.5"),
        xy=(11.0, 5.5), xytext=(15.5, 4.9), color=RED, fontsize=9.8, rad=-0.12,
    )
    _pill_label(
        ax_b, 0.2, 4.75,
        _t(lang, "步长口径：$n=10$ 处 $\\mu=1.0$ 冲击\n$n\\geq 11$ 按工程步长 $\\mu=0.14$ 慢恢复", "Step schedule: $\\mu=1.0$ shock at $n=10$\nengineering step $\\mu=0.14$ for $n\\geq 11$"),
        color=INK, fc=TINT_AMBER, ec=AMBER, lw=0.9, fontsize=9.8, ha="left",
    )
    ax_b.set_title(_t(lang, "(b) 自适应权重轨迹前后剧烈反差", "(b) Adaptive Filter Weight Trajectory"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_b, ncol=2, pad_title=1.06)

    # (c) Residual echo explosion after double-talk ends
    ax_c = fig.add_subplot(gs[2, 0])
    ax_c.axvspan(9.4, 10.6, color=TINT_RED, alpha=0.9, zorder=0)
    ax_c.axhline(0.0, color=CHARCOAL, ls=":", lw=1.0)
    ax_c.plot(n, e_no_dtd, color=RED, lw=2.1, label=_t(lang, "无 DTD 残差 (双讲后巨响回声爆发!)", "No DTD Residual (Loud Echo Burst After!)"))
    ax_c.plot(n, e_dtd, color=GREEN, lw=2.0, ls="--", label=_t(lang, "有 DTD 残差 (双讲后瞬间归零)", "With DTD Residual (Clean Zero After)"))
    ax_c.set_xlim(-0.5, N - 0.5)
    ax_c.set_ylim(-6.0, 6.2)
    ax_c.set_xlabel(_t(lang, "采样拍索引 n", "Sample Index n"))
    ax_c.set_ylabel(_t(lang, "残差 e[n]", "Residual e[n]"))
    ax_c.grid(True, alpha=0.7)
    _pill_label(ax_c, 19.5, -4.3, _t(lang, "近端已闭嘴，仍炸出 10× 回声!", "Near-end silent, yet 10x echo leaks!"), color=RED, fc=AXES_BG, ec=RED, lw=0.95, fontsize=9.8)
    ax_c.set_title(_t(lang, "(c) 输出残差对比：为什么双讲必须冻结", "(c) Output Residual: Why Double-Talk Must Freeze"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_c, ncol=2, pad_title=1.06)

    set_clean_suptitle(
        fig,
        _t(lang, "双讲踢飞效应：仅 1 拍把完美权重 w = 0.5 踢飞到 5.5", "Double-Talk Kickoff: One Beat Kicks Converged Weight 0.5 to 5.5"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.09, right=0.975, top=0.845, bottom=0.09)
    return fig


# ===========================================================================
# 4. fig204_webrtc_dual_filter_flow (Ch.06)
# ===========================================================================
def build_fig204_webrtc_dual_filter_flow(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.1))
    ax = fig.add_subplot(111)
    _setup_canvas(ax, (0.0, 1.0), (0.0, 1.0))

    # Background lane frames
    _panel_frame(ax, 0.21, 0.57, 0.51, 0.36, fc=TINT_AMBER, ec=AMBER, lw=1.1, ls="--", r=0.02, zorder=1)
    ax.text(0.23, 0.895, _t(lang, "阴影支路：激进试错追踪", "Shadow Branch: Aggressive Tracker"), fontsize=10.0, fontweight="semibold", color=AMBER, ha="left", va="center", zorder=3)

    _panel_frame(ax, 0.21, 0.14, 0.51, 0.35, fc=TINT_BLUE, ec=BLUE, lw=1.1, ls="-", r=0.02, zorder=1)
    ax.text(0.705, 0.455, _t(lang, "主滤波支路：稳健保底输出", "Foreground Branch: Safe Output"), fontsize=10.0, fontweight="semibold", color=BLUE, ha="right", va="center", zorder=3)

    # Nodes
    b_in, _ = draw_auto_box(
        ax, 0.10, 0.53,
        _t(lang, "输入信号\n远端 $x[n]$\n麦克风 $d[n]$", "Inputs\nFar $x[n]$\nMic $d[n]$"),
        min_w=0.16, min_h=0.22, fontsize=9.8, fc=TINT_NEUTRAL, ec=CHARCOAL, lw=1.3,
    )
    b_sh, _ = draw_auto_box(
        ax, 0.39, 0.72,
        _t(lang, "阴影滤波器 $W_{\\mathrm{sh}}$\n大步长 $\\mu_{\\mathrm{sh}}$，持续激进更新\n(容忍被双讲暂时踢飞)", "Shadow Filter $W_{\\mathrm{sh}}$\nLarge $\\mu_{\\mathrm{sh}}$, always adapts\n(tolerates brief kickoff)"),
        min_w=0.31, min_h=0.19, fontsize=9.8, fc=AXES_BG, ec=AMBER, lw=1.4,
    )
    b_esh, _ = draw_auto_box(
        ax, 0.63, 0.72,
        _t(lang, "阴影残差\n$e_{\\mathrm{sh}}[n]$", "Shadow Res.\n$e_{\\mathrm{sh}}[n]$"),
        min_w=0.14, min_h=0.14, fontsize=9.8, fc=AXES_BG, ec=AMBER, lw=1.2,
    )
    b_fg, _ = draw_auto_box(
        ax, 0.39, 0.29,
        _t(lang, "主滤波器 $W_{\\mathrm{fg}}$\n不直接盲改，只做前向滤波\n(路径突变前绝不被踢飞)", "Foreground Filter $W_{\\mathrm{fg}}$\nNo blind updates; filters only\n(immune to double-talk)"),
        min_w=0.31, min_h=0.19, fontsize=9.8, fc=AXES_BG, ec=BLUE, lw=1.5,
    )
    b_efg, _ = draw_auto_box(
        ax, 0.63, 0.29,
        _t(lang, "主输出残差\n$e_{\\mathrm{fg}}[n]$", "Main Output\n$e_{\\mathrm{fg}}[n]$"),
        min_w=0.14, min_h=0.14, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.4, text_color=GREEN, fontweight="semibold",
    )
    b_judge, _ = draw_auto_box(
        ax, 0.87, 0.53,
        _t(lang, "残差与相干裁判\n比 $E_{\\mathrm{sh}}$ vs $E_{\\mathrm{fg}}$\n单讲门控 $c_{xd}\\geq\\tau_c$", "Energy & Coherence\n$E_{\\mathrm{sh}}$ vs $E_{\\mathrm{fg}}$\nGate $c_{xd}\\geq\\tau_c$"),
        min_w=0.22, min_h=0.24, fontsize=9.8, fc=TINT_PURPLE, ec=PURPLE, lw=1.4,
    )

    # Arrows from inputs to both filters
    _arrow(ax, (0.185, 0.59), (0.232, 0.71), color=CHARCOAL, lw=1.5)
    _arrow(ax, (0.185, 0.47), (0.232, 0.31), color=CHARCOAL, lw=1.5)
    _edge_arrow(ax, b_sh, b_esh, "right", "left", color=AMBER, lw=1.5)
    _edge_arrow(ax, b_fg, b_efg, "right", "left", color=BLUE, lw=1.6)
    _arrow(ax, (0.705, 0.72), (0.76, 0.60), color=AMBER, lw=1.5)
    _arrow(ax, (0.705, 0.29), (0.76, 0.46), color=BLUE, lw=1.5)

    # Decision feedback 1: Safe copy W_sh -> W_fg (vertical green arrow between filters)
    _arrow(ax, (0.33, 0.62), (0.33, 0.39), color=GREEN, lw=2.3)
    _pill_label(
        ax, 0.33, 0.535,
        _t(lang, "$E_{\\mathrm{sh}}$ 更低且 $c_{xd}\\geq\\tau_c$:\n安全拷贝 $W_{\\mathrm{sh}} \\to W_{\\mathrm{fg}}$", "$E_{\\mathrm{sh}}$ lower & $c_{xd}\\geq\\tau_c$:\nCopy $W_{\\mathrm{sh}} \\to W_{\\mathrm{fg}}$"),
        color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=1.0, fontsize=9.8, fontweight="semibold",
    )

    # Decision feedback 2: Kickoff reset W_fg -> W_sh (right-side red guard arrow)
    _arrow(ax, (0.87, 0.66), (0.50, 0.855), color=RED, lw=1.6, ls="--", rad=0.24)
    _pill_label(
        ax, 0.77, 0.875,
        _t(lang, "双讲踢飞 $E_{\\mathrm{sh}} \\gg E_{\\mathrm{fg}}$: 拒拷并重置 $W_{\\mathrm{sh}}$", "Kickoff $E_{\\mathrm{sh}} \\gg E_{\\mathrm{fg}}$: Reject & Reset $W_{\\mathrm{sh}}$"),
        color=RED, fc=TINT_RED, ec=RED, lw=0.95, fontsize=9.8,
    )

    # Bottom takeaway strip
    draw_auto_box(
        ax, 0.50, 0.055,
        _t(lang, "核心思想：用阴影滤波器“替死探路”，主滤波器只在确认更优后拷贝权重，无需脆弱的硬阈值 DTD!", "Core Idea: Shadow filter takes risks; Foreground copies weights only after verified gain — no brittle hard DTD!"),
        min_w=0.92, min_h=0.075, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.1, text_color=INK,
    )

    set_clean_suptitle(
        fig,
        _t(lang, "WebRTC 主/阴影双滤波器 (Foreground / Shadow) 决策流程", "WebRTC Dual-Filter (Foreground / Shadow) Decision Flow"),
        fontsize=FS_SUP_V2,
        y=0.975,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.91, bottom=0.02)
    return fig


# ===========================================================================
# 5. fig205_aec_hybrid_cascade_res (Ch.06)
# ===========================================================================
def build_fig205_aec_hybrid_cascade_res(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.7))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[0.85, 1.25], hspace=0.46)

    # (a) 4-stage hybrid AEC cascade
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    stages = [
        (0.125, BLUE, TINT_BLUE, 1, _t(lang, "多路线性 PBFDAF\n去 20～30 dB 线性回声\n完整保留多麦相位", "Multi-Ch PBFDAF\n20–30 dB linear echo\nPreserves phase")),
        (0.375, PURPLE, TINT_PURPLE, 2, _t(lang, "多麦波束形成\n空间零陷压残余回声\n与房间环境噪声", "Beamforming\nSpatial null on residual\necho & room noise")),
        (0.625, AMBER, TINT_AMBER, 3, _t(lang, "神经残余抑制 RES\n清除扬声器非线性失真\n与未覆盖长尾回声", "Neural RES\nClears speaker distortion\n& unmodeled tail")),
        (0.875, GREEN, TINT_GREEN, 4, _t(lang, "舒适噪声 CNG\n注入匹配底噪谱\n消除静音抽吸黑洞", "Comfort Noise CNG\nInjects matched floor\nFixes pumping gaps")),
    ]
    boxes = []
    for cx, ec, fc, num, txt in stages:
        b, _ = draw_auto_box(ax_a, cx, 0.42, txt, min_w=0.215, min_h=0.56, max_w=0.225, fontsize=9.8, fc=fc, ec=ec, lw=1.35)
        add_step_badge(ax_a, cx, 0.82, num, color=ec, fontsize=9.8)
        boxes.append(b)
    for i in range(3):
        _edge_arrow(ax_a, boxes[i], boxes[i + 1], "right", "left", color=CHARCOAL, lw=1.6, gap=0.004)
    add_panel_label(ax_a, _t(lang, "(a) 工业级混合回声消除四级流水线", "(a) Four-Stage Hybrid AEC Cascade"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Level profile showing linear removal, RES pumping hole, and CNG fill
    ax_b = fig.add_subplot(gs[1, 0])
    t = np.linspace(0.0, 4.0, 400)
    # Near-end speech active in [0.4, 1.3] and [2.7, 3.6]; far-end echo active in [1.4, 2.6]
    near_env = np.exp(-0.5 * ((t - 0.85) / 0.28) ** 4) + np.exp(-0.5 * ((t - 3.15) / 0.28) ** 4)
    far_env = np.exp(-0.5 * ((t - 2.0) / 0.42) ** 4)
    floor_db = -55.0

    raw_db = floor_db + 36.0 * np.clip(near_env + 0.85 * far_env, 0.0, 1.1)
    lin_db = floor_db + 36.0 * np.clip(near_env, 0.0, 1.0) + 14.0 * far_env
    res_only_db = floor_db + 36.0 * np.clip(near_env, 0.0, 1.0) - 24.0 * far_env  # Pumping hole down to -79 dB
    cng_db = floor_db + 36.0 * np.clip(near_env, 0.0, 1.0) + 0.8 * np.sin(14.0 * t) * far_env

    ax_b.axvspan(1.45, 2.55, color=TINT_RED, alpha=0.55, zorder=0)
    ax_b.plot(t, raw_db, color=RED, ls="--", lw=1.7, label=_t(lang, "原始混合 d[n]", "Raw Mic d[n]"))
    ax_b.plot(t, lin_db, color=BLUE, ls="-.", lw=1.8, label=_t(lang, "线性 PBFDAF 后", "After Linear PBFDAF"))
    ax_b.plot(t, res_only_db, color=PURPLE, ls=":", lw=2.2, label=_t(lang, "仅 RES (静音黑洞!)", "RES Only (Pumping Hole!)"))
    ax_b.plot(t, cng_db, color=GREEN, ls="-", lw=2.3, label=_t(lang, "RES + CNG (自然平顺)", "RES + CNG (Natural Floor)"))

    ax_b.set_xlim(0.0, 4.0)
    ax_b.set_ylim(-86.0, -8.0)
    ax_b.set_xlabel(_t(lang, "时间 (s)", "Time (s)"))
    ax_b.set_ylabel(_t(lang, "短时能量 (dBFS)", "Short-Time Level (dBFS)"))
    ax_b.grid(True, alpha=0.7)

    add_callout_box(
        ax_b,
        _t(lang, "RES 硬压造成抽吸黑洞\nCNG 填回 −55 dBFS 底噪", "RES over-cuts into dead silence\nCNG restores −55 dBFS floor"),
        xy=(2.0, -78.0), xytext=(2.48, -77.5), color=PURPLE, fontsize=9.8, rad=0.12,
    )
    ax_b.set_title(_t(lang, "(b) 各级处理后的能量剖面与 CNG 填补抽吸效应", "(b) Stage-by-Stage Level Profile & CNG Gap Filling"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_b, ncol=2, pad_title=1.06)

    set_clean_suptitle(
        fig,
        _t(lang, "混合回声消除全景：线性 PBFDAF + 波束 + 神经 RES + 舒适噪声 CNG", "Hybrid AEC Cascade: Linear PBFDAF + Beamforming + Neural RES + CNG"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.095, right=0.975, top=0.90, bottom=0.105)
    return fig


# ===========================================================================
# 6. fig206_wpe_ols_vs_irls_seesaw (Ch.07, Soul Threshold 7)
# ===========================================================================
def build_fig206_wpe_ols_vs_irls_seesaw(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.7))
    gs_top = GridSpec(1, 2, figure=fig, left=0.03, right=0.97, top=0.895, bottom=0.48, wspace=0.12)
    gs_bot = GridSpec(1, 1, figure=fig, left=0.22, right=0.97, top=0.365, bottom=0.095)

    # Exact 2-frame numerical verification
    g_true = 0.5
    x1, x2 = 1.0, 1.0
    y1, y2 = 0.5, 10.0  # Frame 1: quiet tail (s1=0), Frame 2: loud vowel (s2=9.5)
    v1, v2 = 0.01, 100.0
    g_ols = (x1 * y1 + x2 * y2) / (x1**2 + x2**2)  # 5.25
    w1, w2 = 1.0 / v1, 1.0 / v2  # 100, 0.01
    g_wpe = (w1 * x1 * y1 + w2 * x2 * y2) / (w1 * x1**2 + w2 * x2**2)  # 0.5009499...
    assert abs(g_ols - 5.25) < 1e-9
    assert abs(g_wpe - 0.50095) < 1e-4

    # Helper to draw a seesaw diagram with generous margins and balanced round weights
    def _draw_seesaw(ax: plt.Axes, tilt_deg: float, left_r: float, right_r: float,
                     left_txt: str, right_txt: str, badge_txt: str, badge_c: str, badge_fc: str) -> None:
        _setup_canvas(ax, (-0.08, 1.08), (0.0, 1.0))
        piv = (0.50, 0.34)
        # Fulcrum triangle
        tri = Polygon([(0.43, 0.20), (0.57, 0.20), piv], closed=True, facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.4, zorder=2)
        ax.add_patch(tri)
        # Plank endpoints
        rad = math.radians(tilt_deg)
        L = 0.30
        pL = (piv[0] - L * math.cos(rad), piv[1] - L * math.sin(rad))
        pR = (piv[0] + L * math.cos(rad), piv[1] + L * math.sin(rad))
        ax.plot([pL[0], pR[0]], [pL[1], pR[1]], color=CHARCOAL, lw=4.2, solid_capstyle="round", zorder=3)
        # Weight disks (slightly compensated aspect so they look cleanly circular on wide panel)
        cL = (pL[0], pL[1] + left_r + 0.025)
        cR = (pR[0], pR[1] + right_r + 0.025)
        ax.add_patch(Ellipse(cL, left_r * 1.45, left_r * 2.0, facecolor=TINT_GREEN, edgecolor=GREEN, lw=1.8, zorder=4))
        ax.add_patch(Ellipse(cR, right_r * 1.45, right_r * 2.0, facecolor=TINT_RED, edgecolor=RED, lw=1.8, zorder=4))
        ax.text(cL[0], cL[1], _t(lang, "静音\n拖尾", "Quiet\nTail"), fontsize=9.8, fontweight="semibold", color=GREEN, ha="center", va="center", zorder=5)
        ax.text(cR[0], cR[1], _t(lang, "强元音\n大象", "Loud\nVowel"), fontsize=9.8, fontweight="semibold", color=RED, ha="center", va="center", zorder=5)

        _pill_label(ax, 0.20, 0.87, left_txt, color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.95, fontsize=9.8)
        _pill_label(ax, 0.80, 0.87, right_txt, color=RED, fc=TINT_RED, ec=RED, lw=0.95, fontsize=9.8)
        draw_auto_box(ax, 0.50, 0.085, badge_txt, min_w=0.96, min_h=0.11, fontsize=9.8, fc=badge_fc, ec=badge_c, lw=1.3, text_color=badge_c, fontweight="semibold")

    # (a) OLS seesaw hijacked by loud vowel elephant
    ax_a = fig.add_subplot(gs_top[0, 0])
    _draw_seesaw(
        ax_a,
        tilt_deg=-15.0,
        left_r=0.112,
        right_r=0.162,
        left_txt=_t(lang, "帧 1: y=0.5\n等权 w₁ = 1", "Fr 1: y=0.5\nEqual w₁ = 1"),
        right_txt=_t(lang, "帧 2: y=10.0\n等权 w₂ = 1", "Fr 2: y=10.0\nEqual w₂ = 1"),
        badge_txt=_t(lang, "OLS 遭大象绑架: ĝ = 5.25 (毁灭元音!)", "OLS Hijacked: ĝ = 5.25 (Destroys Vowel!)"),
        badge_c=RED,
        badge_fc=TINT_RED,
    )
    add_panel_label(ax_a, _t(lang, "(a) 等权 OLS：强元音大象压垮天平", "(a) Unweighted OLS: Loud Vowel Hijacks"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) WPE inverse-variance seesaw
    ax_b = fig.add_subplot(gs_top[0, 1])
    _draw_seesaw(
        ax_b,
        tilt_deg=1.5,
        left_r=0.162,
        right_r=0.112,
        left_txt=_t(lang, "帧 1: σ₁² = 0.01\n逆方差 w₁ = 100", "Fr 1: σ₁² = 0.01\nInv-Var w₁ = 100"),
        right_txt=_t(lang, "帧 2: σ₂² = 100\n逆方差 w₂ = 0.01", "Fr 2: σ₂² = 100\nInv-Var w₂ = 0.01"),
        badge_txt=_t(lang, "WPE 逆方差翻盘: ĝ = 0.5009 (锁死真值!)", "WPE Inv-Var Win: ĝ = 0.5009 (Locked!)"),
        badge_c=GREEN,
        badge_fc=TINT_GREEN,
    )
    add_panel_label(ax_b, _t(lang, "(b) WPE IRLS：除以 σ²[k,ℓ] 让静音帧掌权", "(b) WPE IRLS: Divide by σ²[k,ℓ] to Rebalance"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (c) Quantitative bar comparison
    ax_c = fig.add_subplot(gs_bot[0, 0])
    labels = [
        _t(lang, "真实混响系数 g", "True Reverb Coeff. g"),
        _t(lang, "WPE (IRLS 逆方差)", "WPE (IRLS Inv-Var)"),
        _t(lang, "OLS (等权最小二乘)", "OLS (Unweighted LS)"),
    ]
    vals = [g_true, g_wpe, g_ols]
    colors = [BLUE, GREEN, RED]
    y_pos = np.arange(len(labels))
    bars = ax_c.barh(y_pos, vals, height=0.52, color=[TINT_BLUE, TINT_GREEN, TINT_RED], edgecolor=colors, linewidth=1.8, zorder=3)
    ax_c.axvline(g_true, color=BLUE, ls="--", lw=1.3, zorder=2)
    ax_c.set_yticks(y_pos)
    ax_c.set_yticklabels(labels)
    ax_c.invert_yaxis()
    ax_c.set_xlim(0.0, 8.2)
    ax_c.set_xlabel(_t(lang, "估计预测系数 ĝ", "Estimated Prediction Coefficient ĝ"))
    ax_c.grid(True, axis="x", alpha=0.7)

    bar_notes = [
        "0.5000",
        _t(lang, "0.5009 (误差 0.19%，保元音)", "0.5009 (0.19% err, intact)"),
        _t(lang, "5.2500 (10.5× 过冲，\n毁灭直达元音!)", "5.2500 (10.5x overshoot,\ndestroys speech!)"),
    ]
    for bar, note, c in zip(bars, bar_notes, colors):
        ax_c.text(bar.get_width() + 0.12, bar.get_y() + bar.get_height() / 2.0, note, fontsize=9.8, fontweight="semibold", color=c, va="center", ha="left")
    add_panel_label(ax_c, _t(lang, "(c) 2 帧实算对比：10,000 倍权重翻转带来的天壤之别", "(c) Exact 2-Frame Comparison: 10,000x Weight Flip"), x=0.0, y=1.05, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "2 帧拔河：大象元音绑架 OLS vs WPE 逆方差翻盘天平", "2-Frame Tug-of-War: Loud Vowel Hijacks OLS vs WPE Inverse-Variance"),
        fontsize=FS_SUP_V2,
        y=0.98,
    )
    return fig


# ===========================================================================
# 7. fig207_wpe_mclp_stacking (Ch.07)
# ===========================================================================
def build_fig207_wpe_mclp_stacking(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.1))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.12, 1.12], wspace=0.14)

    # (a) Multi-channel STFT tap grid at frequency bin k
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    # Draw M=4 rows x 6 time frames: l-5, l-4, l-3 (K=3 taps) | l-2, l-1 (Delta=2 guard) | l (target)
    n_mics = 4
    n_cols = 6
    col_labels = [r"$\ell-5$", r"$\ell-4$", r"$\ell-3$", r"$\ell-2$", r"$\ell-1$", r"$\ell$"]
    x0, y0 = 0.14, 0.28
    cw, ch = 0.125, 0.11
    gx, gy = 0.012, 0.018

    for r in range(n_mics):
        ry = y0 + (n_mics - 1 - r) * (ch + gy)
        ax_a.text(x0 - 0.02, ry + ch / 2, f"Mic {r+1}", fontsize=9.8, color=INK, ha="right", va="center")
        for c in range(n_cols):
            cx = x0 + c * (cw + gx)
            if c <= 2:
                fc, ec = TINT_AMBER, AMBER
            elif c <= 4:
                fc, ec = TINT_NEUTRAL, MUTED
            else:
                fc, ec = TINT_BLUE, BLUE
            _panel_frame(ax_a, cx, ry, cw, ch, fc=fc, ec=ec, lw=1.35, r=0.012, zorder=3)
            if r == 0:
                ax_a.text(cx + cw / 2, ry + ch + 0.035, col_labels[c], fontsize=9.8, color=INK, ha="center", va="bottom")

    # Top brackets / pills for K taps, Delta guard, Target frame
    _pill_label(ax_a, x0 + 1.5 * (cw + gx) - gx / 2, 0.90, _t(lang, "预测抽头窗口 $K$ 帧", "Prediction Taps ($K$)"), color=AMBER, fc=TINT_AMBER, ec=AMBER, lw=0.95, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_a, x0 + 4.0 * (cw + gx) - gx / 2, 0.90, _t(lang, "保护间隔 $\\Delta$", "Guard $\\Delta$"), color=MUTED, fc=TINT_NEUTRAL, ec=MUTED, lw=0.95, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_a, x0 + 5.5 * (cw + gx) - gx / 2, 0.90, _t(lang, "当前帧", "Target"), color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.95, fontsize=9.8, fontweight="semibold")

    draw_auto_box(
        ax_a, 0.52, 0.12,
        _t(lang, "为什么留保护间隔 $\\Delta$ (约 2～3 帧)？\n避免把直达声与有益早反射误当混响一起减掉！", "Why leave Prediction Delay $\\Delta$ (2–3 frames)?\nProtects direct speech & early reflections from cancellation!"),
        min_w=0.90, min_h=0.16, max_w=0.96, fontsize=9.8, fc=TINT_NEUTRAL, ec=BORDER, lw=1.1,
    )
    add_panel_label(ax_a, _t(lang, "(a) 频点 $k$ 的多通道空时抽头布局 $[k, \\ell]$", "(a) Multi-Channel Tap Grid at Bin $k$: $[k, \\ell]$"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Stacking into MK x 1 supervector and subtraction (strictly within [0.02, 0.98])
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    b_vec, _ = draw_auto_box(
        ax_b, 0.24, 0.70,
        _t(lang, "空时拉直堆叠\n$\\tilde{\\vec{X}}[k,\\ell-\\Delta]$\n维度 $MK \\times 1$", "Stacked Vector\n$\\tilde{\\vec{X}}[k,\\ell-\\Delta]$\nShape $MK \\times 1$"),
        min_w=0.38, min_h=0.22, max_w=0.43, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.4,
    )
    b_filt, _ = draw_auto_box(
        ax_b, 0.74, 0.70,
        _t(lang, "滤波器矩阵 $\\mathbf{G}_k^H$\n维度 $M \\times MK$\n跨麦借力估拖尾", "Filter Matrix $\\mathbf{G}_k^H$\nShape $M \\times MK$\nCross-mic pred."),
        min_w=0.40, min_h=0.22, max_w=0.46, fontsize=9.8, fc=TINT_PURPLE, ec=PURPLE, lw=1.4,
    )
    b_rev, _ = draw_auto_box(
        ax_b, 0.73, 0.39,
        _t(lang, "晚期混响估计\n$\\hat{\\vec{r}}[k,\\ell]=\\mathbf{G}_k^H\\tilde{\\vec{X}}[k,\\ell-\\Delta]$", "Late Reverb Est.\n$\\hat{\\vec{r}}[k,\\ell]=\\mathbf{G}_k^H\\tilde{\\vec{X}}[k,\\ell-\\Delta]$"),
        min_w=0.42, min_h=0.15, max_w=0.49, fontsize=9.8, fc=TINT_RED, ec=RED, lw=1.3,
    )
    b_cur, _ = draw_auto_box(
        ax_b, 0.23, 0.39,
        _t(lang, "当前多麦观测\n$\\vec{X}[k,\\ell]$ ($M \\times 1$)", "Current Obs.\n$\\vec{X}[k,\\ell]$ ($M \\times 1$)"),
        min_w=0.36, min_h=0.15, max_w=0.42, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.3,
    )
    b_clean, _ = draw_auto_box(
        ax_b, 0.50, 0.12,
        _t(lang, "去混响输出 $\\vec{E}[k,\\ell] = \\vec{X}[k,\\ell] - \\hat{\\vec{r}}[k,\\ell]$\n(完整保留空间相位，可直接接波束形成！)", "Dereverbed $\\vec{E}[k,\\ell] = \\vec{X}[k,\\ell] - \\hat{\\vec{r}}[k,\\ell]$\n(Preserves spatial phase for downstream BF!)"),
        min_w=0.92, min_h=0.16, max_w=0.96, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.5, text_color=INK, fontweight="semibold",
    )

    _edge_arrow(ax_b, b_vec, b_filt, "right", "left", color=AMBER, lw=1.6)
    _edge_arrow(ax_b, b_filt, b_rev, "bottom", "top", color=PURPLE, lw=1.6)
    _arrow(ax_b, (0.23, 0.31), (0.38, 0.21), color=BLUE, lw=1.6)
    _arrow(ax_b, (0.73, 0.31), (0.62, 0.21), color=RED, lw=1.6)
    _pill_label(ax_b, 0.50, 0.265, "−", color=RED, fc=TINT_RED, ec=RED, lw=1.0, fontsize=11.0, fontweight="semibold")

    add_panel_label(ax_b, _t(lang, "(b) MCLP 积木堆叠与线性去混响减法", "(b) MCLP Vector Stacking & Linear Subtraction"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "MCLP 多通道延迟线性预测：空时抽头堆叠与保护间隔积木图", "MCLP Multi-Channel Delayed Linear Prediction: Space-Time Tap Stacking"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.025, right=0.975, top=0.885, bottom=0.04)
    return fig


# ===========================================================================
# 8. fig208_neural_dereverb_taxonomy (Ch.07)
# ===========================================================================
def build_fig208_neural_dereverb_taxonomy(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.5))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.05, 1.05], hspace=0.34)

    # (a) 4-paradigm evolution cards
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    cards = [
        (0.125, BLUE, TINT_BLUE, 1, _t(lang, "掩码增强\nIRM / CRM\n轻快低延迟\n受限相位瓶颈", "Masking\nIRM / CRM\nLight & fast\nPhase-limited")),
        (0.375, PURPLE, TINT_PURPLE, 2, _t(lang, "复谱直接映射\nTF-GridNet\n实虚直出高分\n偶有过平滑", "Complex Map\nTF-GridNet\nHigh PESQ/SDR\nMay oversmooth")),
        (0.625, GREEN, TINT_GREEN, 3, _t(lang, "神经 WPE 联合\nDNN 估 σ² + WPE\n物理保相位\nASR 识别最稳", "Neural WPE\nDNN σ² + WPE\nPhase-preserving\nBest for ASR")),
        (0.875, AMBER, TINT_AMBER, 4, _t(lang, "生成式扩散/流\nSGMSE+ / Flow\n极高 T₆₀ 最自然\n算力大防幻觉", "Diffusion/Flow\nSGMSE+ / Flow\nBest at high T₆₀\nHeavy; halluci.")),
    ]
    boxes = []
    for cx, ec, fc, num, txt in cards:
        b, _ = draw_auto_box(ax_a, cx, 0.42, txt, min_w=0.215, min_h=0.66, max_w=0.228, fontsize=9.8, fc=fc, ec=ec, lw=1.4)
        add_step_badge(ax_a, cx, 0.86, num, color=ec, fontsize=9.8)
        boxes.append(b)
    for i in range(3):
        _edge_arrow(ax_a, boxes[i], boxes[i + 1], "right", "left", color=MUTED, lw=1.4, gap=0.004)
    add_panel_label(ax_a, _t(lang, "(a) 神经去混响四大技术范式演进", "(a) Evolution of Four Neural Dereverberation Paradigms"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Grouped capability profile across 4 engineering dimensions
    ax_b = fig.add_subplot(gs[1, 0])
    dims = [
        _t(lang, "ASR 保真与抗失真", "ASR Fidelity"),
        _t(lang, "极高 T₆₀ 听感", "High-T₆₀ Quality"),
        _t(lang, "低延迟端侧部署", "Low-Latency Edge"),
        _t(lang, "无幻觉可控性", "No-Hallucination"),
    ]
    scores = {
        _t(lang, "① 掩码增强", "1. Masking"): [3.2, 2.5, 4.8, 4.3],
        _t(lang, "② 复谱映射", "2. Complex Map"): [3.8, 4.2, 3.2, 3.8],
        _t(lang, "③ 神经 WPE 联合", "3. Neural WPE"): [4.9, 3.7, 3.9, 4.9],
        _t(lang, "④ 扩散/流匹配", "4. Diffusion/Flow"): [3.0, 4.9, 1.4, 2.1],
    }
    colors = [BLUE, PURPLE, GREEN, AMBER]
    x = np.arange(len(dims))
    w = 0.19
    for idx, ((lbl, vals), c) in enumerate(zip(scores.items(), colors)):
        offset = (idx - 1.5) * w
        ax_b.bar(x + offset, vals, width=w * 0.92, color=c, alpha=0.88, edgecolor=INK, linewidth=0.6, label=lbl, zorder=3)

    ax_b.set_xticks(x)
    ax_b.set_xticklabels(dims)
    ax_b.set_ylim(0.0, 5.6)
    ax_b.set_yticks([1, 2, 3, 4, 5])
    ax_b.set_ylabel(_t(lang, "工程适配评分 (1～5)", "Engineering Score (1–5)"))
    ax_b.grid(True, axis="y", alpha=0.7)
    place_top_legend(ax_b, ncol=4, pad_title=1.06)
    add_panel_label(ax_b, _t(lang, "(b) 四维选型对比：没有全能冠军，按后端目标选型", "(b) Four-Axis Trade-Off: Match Paradigm to Downstream Goal"), x=0.0, y=1.22, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "神经去混响四大范式演进图谱与工程选型对比", "Four Neural Dereverberation Paradigms & Engineering Trade-Offs"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.08, right=0.975, top=0.90, bottom=0.085)
    return fig


# ===========================================================================
# 9. fig209_ica_spire_bell_and_four_locks (Ch.08, Soul Threshold 8)
# ===========================================================================
def build_fig209_ica_spire_bell_and_four_locks(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.2))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.0, 1.18], height_ratios=[1.0, 1.0], wspace=0.22, hspace=0.46)

    # (a) Spire (super-Gaussian speech) + Spire -> Fat Bell (mixture)
    ax_a = fig.add_subplot(gs[0, 0])
    u = np.linspace(-3.6, 3.6, 400)
    # Unit-variance Laplace ("Spire", excess kurtosis = +3) vs Gaussian ("Fat Bell", kurtosis = 0)
    p_spire = (1.0 / math.sqrt(2.0)) * np.exp(-math.sqrt(2.0) * np.abs(u))
    p_bell = (1.0 / math.sqrt(2.0 * math.pi)) * np.exp(-0.5 * u**2)

    ax_a.fill_between(u, 0.0, p_spire, color=TINT_BLUE, alpha=0.75, zorder=1)
    ax_a.plot(u, p_spire, color=BLUE, lw=2.2, label=_t(lang, "纯净语音 (尖塔 κ > 0)", "Clean Speech (Spire κ > 0)"), zorder=3)
    ax_a.plot(u, p_bell, color=RED, lw=2.1, ls="--", label=_t(lang, "两路混合 (胖钟 κ $\\to$ 0)", "Mixture (Fat Bell κ $\\to$ 0)"), zorder=4)
    ax_a.set_xlim(-3.5, 3.5)
    ax_a.set_ylim(0.0, 0.86)
    ax_a.set_xlabel(_t(lang, "归一化幅值", "Normalized Amplitude"))
    ax_a.set_ylabel(_t(lang, "概率密度", "PDF"))
    ax_a.grid(True, alpha=0.7)
    ax_a.set_title(_t(lang, "(a) 尖塔相加变胖钟 (中心极限定理)", "(a) Two Spires Mix into a Fat Bell"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=1, pad_title=1.05)

    # (b) Kurtosis scan vs unmixing angle theta
    ax_b = fig.add_subplot(gs[1, 0])
    th = np.linspace(0.0, 180.0, 360)
    # Theoretical kurtosis of cos(th - th0)*s1 + sin(th - th0)*s2 for i.i.d. Laplace sources:
    # kappa(th) = 3 * (cos^4 + sin^4)
    th0 = 35.0
    ang = np.deg2rad(th - th0)
    kurt = 3.0 * (np.cos(ang)**4 + np.sin(ang)**4)
    ax_b.plot(th, kurt, color=GREEN, lw=2.3, zorder=3)
    ax_b.scatter([35.0, 125.0], [3.0, 3.0], color=BLUE, s=46, zorder=5)
    ax_b.scatter([80.0], [1.5], color=RED, s=46, marker="X", zorder=5)
    ax_b.set_xlim(0.0, 180.0)
    ax_b.set_ylim(1.0, 3.65)
    ax_b.set_xticks([0, 35, 80, 125, 180])
    ax_b.set_xlabel(_t(lang, "解混旋转角 θ (°)", "Unmixing Angle θ (°)"))
    ax_b.set_ylabel(_t(lang, "峰度 κ(θ)", "Kurtosis κ(θ)"))
    ax_b.grid(True, alpha=0.7)
    _pill_label(ax_b, 35.0, 3.35, _t(lang, "挤回尖塔 s₁", "Spire s₁"), color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.85, fontsize=9.8)
    _pill_label(ax_b, 125.0, 3.35, _t(lang, "挤回尖塔 s₂", "Spire s₂"), color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.85, fontsize=9.8)
    _pill_label(ax_b, 80.0, 1.22, _t(lang, "最胖混合谷", "Fattest Mix"), color=RED, fc=TINT_RED, ec=RED, lw=0.85, fontsize=9.8)
    add_panel_label(ax_b, _t(lang, "(b) ICA 扫角找最大峰度", "(b) ICA Scans Angle for Peak Kurtosis"), x=0.0, y=1.06, fontsize=FS_AXIS_T)

    # (c) Right full column: FD-ICA permutation chaos -> 4 locks -> clean dual tracks
    ax_c = fig.add_subplot(gs[:, 1])
    _setup_canvas(ax_c, (0.0, 1.0), (0.0, 1.0))

    # Top scrambled frequency bins (2 rows x 8 bins)
    ax_c.text(0.50, 0.965, _t(lang, "FD-ICA 逐频解混：红/蓝说话人在频带间乱跳", "FD-ICA Per-Bin: Speakers Scramble Across Freq."), fontsize=9.8, fontweight="semibold", color=RED, ha="center", va="center")
    perm = [0, 1, 0, 0, 1, 0, 1, 1]
    bw = 0.095
    x_left = 0.09
    for idx, p in enumerate(perm):
        bx = x_left + idx * (bw + 0.008)
        c_top = BLUE if p == 0 else RED
        c_bot = RED if p == 0 else BLUE
        _panel_frame(ax_c, bx, 0.875, bw, 0.05, fc=c_top, ec=PAPER_BG, lw=0.8, r=0.008, zorder=3)
        _panel_frame(ax_c, bx, 0.815, bw, 0.05, fc=c_bot, ec=PAPER_BG, lw=0.8, r=0.008, zorder=3)
    ax_c.text(0.04, 0.90, "Ch1", fontsize=9.8, color=INK, ha="center", va="center")
    ax_c.text(0.04, 0.84, "Ch2", fontsize=9.8, color=INK, ha="center", va="center")

    # Arrow down into 4 locks
    _arrow(ax_c, (0.50, 0.805), (0.50, 0.745), color=CHARCOAL, lw=1.8)

    # 4 permutation locks (2x2 grid)
    locks = [
        (0.26, 0.62, BLUE, TINT_BLUE, _t(lang, "① 包络绳 (AuxIVA)\n共享多频球形先验\n按发声起伏串频带", "1. Envelope Rope\n(AuxIVA)\nLinks co-modulation")),
        (0.74, 0.62, PURPLE, TINT_PURPLE, _t(lang, "② 音色拉链 (ILRMA)\n低秩 NMF 谐波谱\n按同一音色拉合", "2. Timbre Zipper\n(ILRMA)\nNMF harmonic basis")),
        (0.26, 0.36, GREEN, TINT_GREEN, _t(lang, "③ 日程表钉子 (GSS)\n说话人活跃时间轴\n逐帧钉死归属", "3. Schedule Nails\n(GSS)\nActivity timeline")),
        (0.74, 0.36, AMBER, TINT_AMBER, _t(lang, "④ 空间路标 (DOA)\n跨频导向矢量聚类\n按方位统一标号", "4. DOA Signpost\n(Spatial Cluster)\nAligns by direction")),
    ]
    for cx, cy, ec, fc, txt in locks:
        draw_auto_box(ax_c, cx, cy, txt, min_w=0.44, min_h=0.20, max_w=0.46, fontsize=9.8, fc=fc, ec=ec, lw=1.35)

    _arrow(ax_c, (0.50, 0.245), (0.50, 0.185), color=GREEN, lw=1.8)

    # Bottom aligned dual tracks
    for idx in range(8):
        bx = x_left + idx * (bw + 0.008)
        _panel_frame(ax_c, bx, 0.115, bw, 0.05, fc=BLUE, ec=PAPER_BG, lw=0.8, r=0.008, zorder=3)
        _panel_frame(ax_c, bx, 0.055, bw, 0.05, fc=RED, ec=PAPER_BG, lw=0.8, r=0.008, zorder=3)
    ax_c.text(0.04, 0.14, "s₁", fontsize=10.2, fontweight="semibold", color=BLUE, ha="center", va="center")
    ax_c.text(0.04, 0.08, "s₂", fontsize=10.2, fontweight="semibold", color=RED, ha="center", va="center")
    ax_c.text(0.50, 0.018, _t(lang, "全频带整齐对齐：干净分离双轨!", "Cleanly Aligned Across All Frequencies!"), fontsize=9.8, fontweight="semibold", color=GREEN, ha="center", va="center")

    add_panel_label(ax_c, _t(lang, "(c) 四把排列锁：把碎频带串回整齐双轨", "(c) Four Permutation Locks Align All Bins"), x=0.0, y=1.01, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "“尖塔变胖钟”与四把排列锁：看穿盲源分离两大核心", "Spire-to-Bell Unmixing & Four Permutation Locks in Blind Separation"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.08, right=0.975, top=0.785, bottom=0.105)
    return fig


# ===========================================================================
# 10. fig210_cgmm_vs_cacgmm_sphere (Ch.08)
# ===========================================================================
def build_fig210_cgmm_vs_cacgmm_sphere(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 4.9))
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.1, 0.88, 1.1], wspace=0.28)

    rng = np.random.default_rng(210)
    n_pts = 55
    # Two speakers at angles 28 deg and 125 deg with huge speech-volume spread (log-normal radii)
    r1 = np.exp(rng.normal(-0.3, 0.72, n_pts))
    r2 = np.exp(rng.normal(-0.3, 0.72, n_pts))
    r1 = np.clip(r1, 0.18, 2.35)
    r2 = np.clip(r2, 0.18, 2.35)
    a1 = np.deg2rad(28.0 + rng.normal(0.0, 6.5, n_pts))
    a2 = np.deg2rad(125.0 + rng.normal(0.0, 6.5, n_pts))
    p1 = np.column_stack([r1 * np.cos(a1), r1 * np.sin(a1)])
    p2 = np.column_stack([r2 * np.cos(a2), r2 * np.sin(a2)])

    # (a) CGMM stretched rays due to speech loudness dynamics
    ax_a = fig.add_subplot(gs[0, 0])
    ax_a.axhline(0.0, color=GRID, lw=0.9, zorder=0)
    ax_a.axvline(0.0, color=GRID, lw=0.9, zorder=0)
    ax_a.scatter(p1[:, 0], p1[:, 1], color=BLUE, s=22, alpha=0.78, label=_t(lang, "说话人 1", "Speaker 1"), zorder=3)
    ax_a.scatter(p2[:, 0], p2[:, 1], color=RED, s=22, alpha=0.78, marker="^", label=_t(lang, "说话人 2", "Speaker 2"), zorder=3)

    # Illustrative Gaussian covariance ellipses stretched along rays
    e1 = Ellipse((0.85, 0.45), 2.1, 0.48, angle=28, facecolor=TINT_BLUE, edgecolor=BLUE, lw=1.4, ls="--", alpha=0.55, zorder=2)
    e2 = Ellipse((-0.55, 0.80), 2.1, 0.48, angle=125, facecolor=TINT_RED, edgecolor=RED, lw=1.4, ls="--", alpha=0.55, zorder=2)
    ax_a.add_patch(e1)
    ax_a.add_patch(e2)

    ax_a.set_xlim(-2.4, 2.5)
    ax_a.set_ylim(-0.7, 2.55)
    ax_a.set_aspect("equal", anchor="N")
    ax_a.set_xlabel(r"$\mathrm{Re}(Y_1)$")
    ax_a.set_ylabel(r"$\mathrm{Re}(Y_2)$")
    _pill_label(ax_a, 0.05, -0.45, _t(lang, "音量起伏把同向点拉成长射线", "Volume swings stretch into long rays"), color=RED, fc=TINT_RED, ec=RED, lw=0.85, fontsize=9.8)
    ax_a.legend(loc="upper right", frameon=True, fontsize=9.8, borderpad=0.28, handletextpad=0.35)
    ax_a.set_title(_t(lang, "(a) CGMM：音量拉长射线", "(a) CGMM: Stretched Rays"), loc="left", fontsize=FS_AXIS_T, pad=10.0)

    # (b) Unit-sphere normalization bridge
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    draw_auto_box(
        ax_b, 0.50, 0.72,
        _t(lang, "单位球归一化\n去掉幅值起伏!", "Unit-Sphere Norm.\nStrip Loudness!"),
        min_w=0.86, min_h=0.20, fontsize=10.2, fc=TINT_PURPLE, ec=PURPLE, lw=1.5, fontweight="semibold", text_color=PURPLE,
    )
    draw_auto_box(
        ax_b, 0.50, 0.45,
        r"$\vec{z}[k,\ell] = \frac{\vec{Y}[k,\ell]}{\|\vec{Y}[k,\ell]\|_2}$",
        min_w=0.82, min_h=0.18, fontsize=11.5, fc=AXES_BG, ec=CHARCOAL, lw=1.2,
    )
    _arrow(ax_b, (0.10, 0.24), (0.90, 0.24), color=GREEN, lw=2.6, ms=15)
    _pill_label(ax_b, 0.50, 0.14, _t(lang, "径向压实至单位球壳", "Project onto unit sphere"), color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.9, fontsize=9.8)
    ax_b.set_title(_t(lang, "(b) 关键一步：归一化", "(b) Key Bridge: Normalize"), loc="left", fontsize=FS_AXIS_T, pad=10.0)

    # (c) cACGMM tight directional caps on unit sphere
    ax_c = fig.add_subplot(gs[0, 2])
    ax_c.axhline(0.0, color=GRID, lw=0.9, zorder=0)
    ax_c.axvline(0.0, color=GRID, lw=0.9, zorder=0)
    u_circ = Circle((0.0, 0.0), 1.0, facecolor="none", edgecolor=CHARCOAL, lw=1.4, ls="--", zorder=1)
    ax_c.add_patch(u_circ)

    # Normalized points on unit circle
    u1 = p1 / np.linalg.norm(p1, axis=1, keepdims=True)
    u2 = p2 / np.linalg.norm(p2, axis=1, keepdims=True)
    ax_c.scatter(u1[:, 0], u1[:, 1], color=BLUE, s=26, alpha=0.85, zorder=4)
    ax_c.scatter(u2[:, 0], u2[:, 1], color=RED, s=26, alpha=0.85, marker="^", zorder=4)

    # Highlight directional caps with arcs
    ax_c.add_patch(Arc((0.0, 0.0), 2.18, 2.18, theta1=14, theta2=42, color=BLUE, lw=3.0, zorder=5))
    ax_c.add_patch(Arc((0.0, 0.0), 2.18, 2.18, theta1=111, theta2=139, color=RED, lw=3.0, zorder=5))

    ax_c.set_xlim(-1.45, 1.45)
    ax_c.set_ylim(-0.55, 1.45)
    ax_c.set_aspect("equal", anchor="N")
    ax_c.set_xlabel(r"$\mathrm{Re}(z_1)$")
    ax_c.set_ylabel(r"$\mathrm{Re}(z_2)$")
    _pill_label(ax_c, 0.0, -0.34, _t(lang, "纯方向聚团，彻底免疫音量波动!", "Pure direction caps; loudness-invariant!"), color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.9, fontsize=9.8, fontweight="semibold")
    ax_c.set_title(_t(lang, "(c) cACGMM：单位球方向聚团", "(c) cACGMM: Spherical Caps"), loc="left", fontsize=FS_AXIS_T, pad=10.0)

    set_clean_suptitle(
        fig,
        _t(lang, "从 CGMM 到 cACGMM：单位球归一化如何剥离音量只留空间方向", "From CGMM to cACGMM: Unit-Sphere Normalization Isolates Spatial Direction"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.075, right=0.975, top=0.84, bottom=0.10)
    return fig


# ===========================================================================
# 11. fig211_neural_separation_architectures (Ch.08)
# ===========================================================================
def build_fig211_neural_separation_architectures(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.6))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[0.95, 1.15], hspace=0.34)

    # (a) Conv-TasNet (Time-domain Encoder - TCN - Decoder)
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    _panel_frame(ax_a, 0.01, 0.06, 0.98, 0.88, fc=TINT_BLUE, ec=BLUE, lw=1.0, ls="--", r=0.02, zorder=1)
    ct_nodes = [
        (0.11, 0.56, TINT_NEUTRAL, CHARCOAL, _t(lang, "混合波形\n$x[n]$", "Mixed Wave\n$x[n]$")),
        (0.29, 0.56, AXES_BG, BLUE, _t(lang, "1D 编码器\n极短 2 ms 窗", "1D Encoder\nShort 2 ms")),
        (0.51, 0.56, TINT_AMBER, AMBER, _t(lang, "空洞 1D-TCN\n指数扩张感受野\n预测各路掩码", "Dilated 1D-TCN\nExp. Receptive Field\nPredicts Masks")),
        (0.73, 0.56, TINT_PURPLE, PURPLE, _t(lang, "逐元素相乘\n特征 $\\odot$ 掩码", "Mask Multiply\nFeat. $\\odot$ Mask")),
        (0.90, 0.56, TINT_GREEN, GREEN, _t(lang, "1D 解码器\n输出 $\\hat{s}_1, \\hat{s}_2$", "1D Decoder\nOut $\\hat{s}_1, \\hat{s}_2$")),
    ]
    ct_boxes = []
    for cx, cy, fc, ec, txt in ct_nodes:
        b, _ = draw_auto_box(ax_a, cx, cy, txt, min_w=0.145, min_h=0.36, max_w=0.22, fontsize=9.8, fc=fc, ec=ec, lw=1.3)
        ct_boxes.append(b)
    for i in range(len(ct_boxes) - 1):
        _edge_arrow(ax_a, ct_boxes[i], ct_boxes[i + 1], "right", "left", color=CHARCOAL, lw=1.5, gap=0.004)
    # Skip connection from encoder to mask multiply
    _arrow(ax_a, (0.29, 0.76), (0.73, 0.76), color=BLUE, lw=1.35, ls="--", rad=-0.12)
    _pill_label(ax_a, 0.51, 0.16, _t(lang, "核心优势：绕过 STFT 相位限制、极低端到端延迟；短板：长混响/多麦空间扩展较弱", "Strength: No STFT phase bottleneck, ultra-low latency; Limit: Weaker in long reverb & multi-mic"), color=BLUE, fc=AXES_BG, ec=BLUE, lw=0.85, fontsize=9.8)
    add_panel_label(ax_a, _t(lang, "(a) Conv-TasNet：时域端到端经典架构 (编码器 $\\to$ 膨胀 TCN $\\to$ 解码器)", "(a) Conv-TasNet: Time-Domain Architecture (Encoder $\\to$ Dilated TCN $\\to$ Decoder)"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) TF-GridNet (Multi-channel Time-Frequency Alternating Architecture)
    ax_b = fig.add_subplot(gs[1, 0])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    _panel_frame(ax_b, 0.01, 0.05, 0.98, 0.89, fc=TINT_GREEN, ec=GREEN, lw=1.0, ls="-", r=0.02, zorder=1)
    # Inner repeating block frame
    _panel_frame(ax_b, 0.225, 0.24, 0.57, 0.64, fc=PAPER_BG, ec=PURPLE, lw=1.25, ls=":", r=0.02, zorder=2)
    ax_b.text(0.51, 0.845, _t(lang, "重复 B 层的三联交替模块 (TF-GridNet Core × B)", "Repeat B × Three-Stage Alternating Block (TF-GridNet Core)"), fontsize=9.8, fontweight="semibold", color=PURPLE, ha="center", va="center", zorder=4)

    tf_in, _ = draw_auto_box(
        ax_b, 0.11, 0.53,
        _t(lang, "M 麦 STFT\n实+虚堆叠\n(2M 通道)", "M-Ch STFT\nReal + Imag\n(2M ch.)"),
        min_w=0.16, min_h=0.42, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.35,
    )
    tf_1, _ = draw_auto_box(
        ax_b, 0.32, 0.53,
        _t(lang, "① 跨频 BiLSTM\n沿频率轴扫频\n捕谐波与空间差", "1. Intra-Frame\nFreq BiLSTM\nHarmonics/Spatial"),
        min_w=0.165, min_h=0.42, max_w=0.178, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.35,
    )
    tf_2, _ = draw_auto_box(
        ax_b, 0.51, 0.53,
        _t(lang, "② 跨时 BiLSTM\n沿时间轴扫描\n捕长时语音语境", "2. Sub-Band\nTime BiLSTM\nTemporal Context"),
        min_w=0.165, min_h=0.42, max_w=0.178, fontsize=9.8, fc=TINT_PURPLE, ec=PURPLE, lw=1.35,
    )
    tf_3, _ = draw_auto_box(
        ax_b, 0.70, 0.53,
        _t(lang, "③ 全频自注意力\n全局帧间对齐\n稳固说话人身份", "3. Full-Band\nSelf-Attention\nGlobal Speaker ID"),
        min_w=0.165, min_h=0.42, max_w=0.178, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.35,
    )
    tf_out, _ = draw_auto_box(
        ax_b, 0.90, 0.53,
        _t(lang, "复谱预测\n+ iSTFT\n输出 $\\hat{s}_1, \\hat{s}_2$", "Complex Out\n+ iSTFT\nEmit $\\hat{s}_1, \\hat{s}_2$"),
        min_w=0.15, min_h=0.42, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.4,
    )

    for a_b, b_b in [(tf_in, tf_1), (tf_1, tf_2), (tf_2, tf_3), (tf_3, tf_out)]:
        _edge_arrow(ax_b, a_b, b_b, "right", "left", color=CHARCOAL, lw=1.5, gap=0.004)

    _pill_label(ax_b, 0.51, 0.135, _t(lang, "核心优势：天然兼容多通道复谱相位 + 跨频/跨时/全局交替建模，是现代强混响分离主力架构", "Strength: Native multi-channel complex phase + freq/time/global modeling — modern reverberant SOTA"), color=GREEN, fc=AXES_BG, ec=GREEN, lw=0.85, fontsize=9.8)
    add_panel_label(ax_b, _t(lang, "(b) TF-GridNet：多通道时频交替架构 (跨频 $\\to$ 跨时 $\\to$ 全频注意力)", "(b) TF-GridNet: Multi-Channel TF Architecture (Freq $\\to$ Time $\\to$ Full-Band Attn.)"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "现代神经语音分离双主力：时域 Conv-TasNet vs 多通道时频 TF-GridNet", "Modern Neural Separation Pillars: Time-Domain Conv-TasNet vs TF-GridNet"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.905, bottom=0.03)
    return fig


# ===========================================================================
# 12. fig212_kf_trust_seesaw (Ch.09, Soul Threshold 9)
# ===========================================================================
def build_fig212_kf_trust_seesaw(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.9))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.25, 0.85], hspace=0.44)

    # Exact Kalman 1D fusion calculation
    x_pred, P_pred = 2.0, 4.0
    z_obs, R_obs = 7.0, 1.0
    K = P_pred / (P_pred + R_obs)  # 0.80
    x_post = x_pred + K * (z_obs - x_pred)  # 6.0
    P_post = (1.0 - K) * P_pred  # 0.80
    assert abs(K - 0.80) < 1e-9
    assert abs(x_post - 6.0) < 1e-9

    # (a) Prior, Likelihood, and Posterior Gaussians
    ax_a = fig.add_subplot(gs[0, 0])
    x = np.linspace(-3.5, 10.8, 500)
    g_pred = np.exp(-0.5 * (x - x_pred) ** 2 / P_pred) / math.sqrt(2.0 * math.pi * P_pred)
    g_obs = np.exp(-0.5 * (x - z_obs) ** 2 / R_obs) / math.sqrt(2.0 * math.pi * R_obs)
    g_post = np.exp(-0.5 * (x - x_post) ** 2 / P_post) / math.sqrt(2.0 * math.pi * P_post)

    ax_a.fill_between(x, 0.0, g_pred, color=TINT_AMBER, alpha=0.65, zorder=1)
    ax_a.fill_between(x, 0.0, g_obs, color=TINT_BLUE, alpha=0.55, zorder=2)
    ax_a.fill_between(x, 0.0, g_post, color=TINT_GREEN, alpha=0.65, zorder=3)

    ax_a.plot(x, g_pred, color=AMBER, lw=2.1, ls="--", label=_t(lang, "预测先验 ($P = 4.0$, 较模糊)", "Prediction Prior ($P = 4.0$, Wide)"), zorder=4)
    ax_a.plot(x, g_obs, color=BLUE, lw=2.1, ls="-.", label=_t(lang, "传感器观测 ($R_{\\mathrm{obs}} = 1.0$, 很精准)", "Measurement ($R_{\\mathrm{obs}} = 1.0$, Sharp)"), zorder=4)
    ax_a.plot(x, g_post, color=GREEN, lw=2.5, ls="-", label=_t(lang, "融合后验 ($\\hat{x} = 6.0$, $P = 0.8$)", "Fused Posterior ($\\hat{x} = 6.0$, $P = 0.8$)"), zorder=5)

    # Shift arrow from x_pred=2.0 to x_post=6.0
    _arrow(ax_a, (2.0, 0.25), (5.92, 0.25), color=GREEN, lw=2.2, ms=13, zorder=6)
    _pill_label(ax_a, 3.95, 0.33, _t(lang, "右移 80% 距离 (K = 0.80)", "Shift 80% toward obs (K = 0.80)"), color=GREEN, fc=AXES_BG, ec=GREEN, lw=0.95, fontsize=9.8, fontweight="semibold")

    ax_a.set_xlim(-3.2, 10.5)
    ax_a.set_ylim(0.0, 0.56)
    ax_a.set_xlabel(_t(lang, "声源位置 / 角度状态 x", "Source Position / Angle State x"))
    ax_a.set_ylabel(_t(lang, "概率密度", "PDF"))
    ax_a.grid(True, alpha=0.7)
    ax_a.set_title(_t(lang, "(a) 高斯融合直觉：谁方差小 (更确定)，融合结果就向谁靠拢", "(a) Gaussian Fusion: Smaller Variance Pulls the Posterior Closer"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=2, pad_title=1.05)

    # (b) Kalman Gain Trust Seesaw & Numerical Scale [0, 1]
    ax_b = fig.add_subplot(gs[1, 0])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    # Draw scale bar from x=0.10 to x=0.90 at y=0.52
    xL, xR, y_bar = 0.10, 0.90, 0.52
    bar_w = xR - xL
    # Colored gradient segments
    ax_b.add_patch(Rectangle((xL, y_bar - 0.055), bar_w * 0.35, 0.11, fc=TINT_AMBER, ec=AMBER, lw=1.2, zorder=2))
    ax_b.add_patch(Rectangle((xL + bar_w * 0.35, y_bar - 0.055), bar_w * 0.30, 0.11, fc=TINT_NEUTRAL, ec=BORDER, lw=1.2, zorder=2))
    ax_b.add_patch(Rectangle((xL + bar_w * 0.65, y_bar - 0.055), bar_w * 0.35, 0.11, fc=TINT_BLUE, ec=BLUE, lw=1.2, zorder=2))

    # Ticks 0, 0.25, 0.50, 0.80, 1.0
    for val in [0.0, 0.25, 0.50, 0.75, 1.0]:
        tx = xL + val * bar_w
        ax_b.plot([tx, tx], [y_bar - 0.08, y_bar + 0.08], color=CHARCOAL, lw=1.3, zorder=3)
        ax_b.text(tx, y_bar - 0.14, f"{val:.2f}", fontsize=9.8, color=INK, ha="center", va="top")

    # Highlight K = 0.80 diamond marker
    xk = xL + K * bar_w
    ax_b.scatter([xk], [y_bar], color=GREEN, s=130, marker="D", edgecolor=INK, lw=1.2, zorder=6)
    _pill_label(
        ax_b, xk, 0.84,
        _t(lang, "本例 K = 4/(4+1) = 0.80 (80% 听观测)", "Example K = 4/(4+1) = 0.80 (80% Obs)"),
        color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=1.1, fontsize=9.8, fontweight="semibold",
    )
    _arrow(ax_b, (xk, 0.73), (xk, 0.60), color=GREEN, lw=1.6, ms=10)

    # Left & right pole explanations
    draw_auto_box(
        ax_b, 0.22, 0.14,
        _t(lang, "$K \\to 0$ ($R_{\\mathrm{obs}} \\gg P$): 传感器太噪，死守预测", "$K \\to 0$ ($R_{\\mathrm{obs}} \\gg P$): Noisy sensor, trust prior"),
        min_w=0.38, min_h=0.16, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.1,
    )
    draw_auto_box(
        ax_b, 0.78, 0.14,
        _t(lang, "$K \\to 1$ ($P \\gg R_{\\mathrm{obs}}$): 观测极准，紧跟新量测", "$K \\to 1$ ($P \\gg R_{\\mathrm{obs}}$): Sharp sensor, follow obs"),
        min_w=0.38, min_h=0.16, fontsize=9.8, fc=TINT_BLUE, ec=BLUE, lw=1.1,
    )
    _pill_label(ax_b, 0.26, 0.84, r"$K_t = \frac{P_{t|t-1}}{P_{t|t-1} + R_{\mathrm{obs}}}$", color=INK, fc=AXES_BG, ec=BORDER, lw=1.0, fontsize=11.0)
    add_panel_label(ax_b, _t(lang, "(b) 卡尔曼增益 K 信任标尺：自动按方差比例决定听谁的", "(b) Kalman Gain Trust Scale: Variance Ratio Sets the Balance"), x=0.0, y=1.04, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "卡尔曼增益“信任跷跷板”：预测方差 vs 观测方差决定听谁的", "Kalman Gain Trust Seesaw: Prediction vs Observation Variance"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.085, right=0.975, top=0.79, bottom=0.05)
    return fig


# ===========================================================================
# 13. fig213_pf_comic_and_circular_compass (Ch.09, Soul Threshold 9)
# ===========================================================================
def build_fig213_pf_comic_and_circular_compass(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.5))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.25, 1.0], wspace=0.16)

    # (a) 2x2 Comic Strip for Particle Filter
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    # Sub-panels coordinates inside ax_a
    panels = [
        (0.02, 0.52, 0.46, 0.44, 1, BLUE, _t(lang, "撒豆子 (先验采样)", "Scatter Beans (Prior)")),
        (0.52, 0.52, 0.46, 0.44, 2, AMBER, _t(lang, "打分吹胖瘪 (权重)", "Score & Weight")),
        (0.02, 0.04, 0.46, 0.44, 3, GREEN, _t(lang, "等距梳子复制淘汰", "Comb Resample")),
        (0.52, 0.04, 0.46, 0.44, 4, PURPLE, _t(lang, "加抖动散开（防贫化）", "Add Jitter (Anti-Impov.)")),
    ]
    for px, py, pw, ph, num, ec, title in panels:
        _panel_frame(ax_a, px, py, pw, ph, fc=AXES_BG, ec=ec, lw=1.25, r=0.02, zorder=1)
        add_step_badge(ax_a, px + 0.06, py + ph - 0.06, num, color=ec, fontsize=9.8)
        ax_a.text(px + 0.125, py + ph - 0.06, title, fontsize=9.8, fontweight="semibold", color=INK, ha="left", va="center", zorder=4)

    # Panel 1: uniform beans
    xs1 = np.linspace(0.08, 0.42, 7)
    ax_a.plot([0.06, 0.44], [0.69, 0.69], color=GRID, lw=1.4, zorder=2)
    ax_a.scatter(xs1, np.full_like(xs1, 0.69), s=55, color=BLUE, edgecolor=INK, lw=0.8, zorder=4)
    ax_a.text(0.25, 0.58, _t(lang, "等权探索全空间", "Equal-weight prior"), fontsize=9.8, color=MUTED, ha="center", va="center")

    # Panel 2: likelihood weighting (center near x=0.78)
    xs2 = np.linspace(0.58, 0.92, 7)
    sizes2 = np.array([16, 22, 48, 170, 230, 75, 20])
    cols2 = [MUTED, MUTED, AMBER, RED, RED, AMBER, MUTED]
    ax_a.plot([0.56, 0.94], [0.71, 0.71], color=GRID, lw=1.4, zorder=2)
    ax_a.scatter(xs2, np.full_like(xs2, 0.71), s=sizes2, color=cols2, edgecolor=INK, lw=0.8, zorder=4)
    ax_a.plot([0.79, 0.79], [0.64, 0.80], color=RED, ls=":", lw=1.3, zorder=3)
    ax_a.text(0.75, 0.575, _t(lang, "近真值吹胖，远者压瘪", "Near obs big; far tiny"), fontsize=9.8, color=RED, ha="center", va="center")

    # Panel 3: systematic comb resampling (horizontal comb bars)
    ax_a.plot([0.06, 0.44], [0.24, 0.24], color=GRID, lw=1.4, zorder=2)
    # Show cumulative weight bars & comb teeth
    ax_a.add_patch(Rectangle((0.08, 0.21), 0.05, 0.06, fc=TINT_NEUTRAL, ec=MUTED, lw=0.9, zorder=3))
    ax_a.add_patch(Rectangle((0.13, 0.21), 0.14, 0.06, fc=TINT_GREEN, ec=GREEN, lw=1.1, zorder=3))
    ax_a.add_patch(Rectangle((0.27, 0.21), 0.14, 0.06, fc=TINT_GREEN, ec=GREEN, lw=1.1, zorder=3))
    for tx in np.linspace(0.11, 0.39, 5):
        _arrow(ax_a, (tx, 0.34), (tx, 0.275), color=GREEN, lw=1.3, ms=8)
    ax_a.text(0.25, 0.11, _t(lang, "胖球复制多份，瘪豆淘汰", "Big cloned; tiny dropped"), fontsize=9.8, color=GREEN, ha="center", va="center")

    # Panel 4: jitter spread around survivor cluster
    xs4 = np.array([0.70, 0.74, 0.77, 0.80, 0.83, 0.86, 0.89])
    ys4 = np.array([0.23, 0.26, 0.21, 0.25, 0.22, 0.26, 0.23])
    ax_a.plot([0.56, 0.94], [0.24, 0.24], color=GRID, lw=1.4, zorder=2)
    ax_a.scatter(xs4, ys4, s=55, color=PURPLE, edgecolor=INK, lw=0.8, zorder=4)
    ax_a.text(0.75, 0.11, _t(lang, "微扰散开，重归等权", "Jittered, equal weights"), fontsize=9.8, color=PURPLE, ha="center", va="center")

    add_panel_label(ax_a, _t(lang, "(a) 粒子滤波四格漫画：零公式秒懂", "(a) Particle Filter 4-Panel Comic"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Circular compass pitfall: +179 deg & -179 deg
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (-1.68, 1.68), (-1.52, 1.52))
    ax_b.set_aspect("equal")

    # Compass circle & axes
    ax_b.add_patch(Circle((0.0, 0.0), 0.92, facecolor=AXES_BG, edgecolor=CHARCOAL, lw=1.5, zorder=1))
    ax_b.plot([-0.98, 0.98], [0.0, 0.0], color=GRID, lw=1.0, ls="--", zorder=2)
    ax_b.plot([0.0, 0.0], [-0.98, 0.98], color=GRID, lw=1.0, ls="--", zorder=2)

    # Angle labels around compass
    ax_b.text(1.06, 0.0, "0°", fontsize=10.2, fontweight="semibold", color=INK, ha="left", va="center")
    ax_b.text(-1.05, 0.0, "±180°", fontsize=10.2, fontweight="semibold", color=INK, ha="right", va="center")
    ax_b.text(0.0, 1.04, "+90°", fontsize=9.8, color=MUTED, ha="center", va="bottom")
    ax_b.text(0.0, -1.04, "−90°", fontsize=9.8, color=MUTED, ha="center", va="top")

    # Two particles at +175 deg and -175 deg visually (labeled +179 deg / -179 deg so dots are distinct)
    r = 0.92
    p_pos = (r * math.cos(math.radians(173)), r * math.sin(math.radians(173)))
    p_neg = (r * math.cos(math.radians(-173)), r * math.sin(math.radians(-173)))
    ax_b.scatter([p_pos[0], p_neg[0]], [p_pos[1], p_neg[1]], s=95, color=BLUE, edgecolor=INK, lw=1.1, zorder=6)
    _pill_label(ax_b, -0.78, 0.42, "+179°", color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.85, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_b, -0.78, -0.42, "−179°", color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.85, fontsize=9.8, fontweight="semibold")

    # Wrong arithmetic mean -> 0 deg (red dashed arrow stops cleanly before X marker)
    _arrow(ax_b, (0.04, 0.0), (0.72, 0.0), color=RED, lw=2.5, ls="--", ms=14, zorder=5)
    ax_b.scatter([0.86], [0.0], color=RED, s=110, marker="X", zorder=7)

    # Correct unit-circle resultant -> 180 deg (thick green arrow)
    _arrow(ax_b, (-0.04, 0.0), (-0.86, 0.0), color=GREEN, lw=2.8, ls="-", ms=15, zorder=5)

    # Top & bottom callout boxes (comfortably inside xlim=(-1.68, 1.68))
    draw_auto_box(
        ax_b, 0.0, 1.34,
        _t(lang, "算术平均 (+179°−179°)/2 = 0° (红叉反指!)", "Mean (+179°−179°)/2 = 0° (WRONG!)"),
        min_w=2.85, min_h=0.25, fontsize=9.8, fc=TINT_RED, ec=RED, lw=1.25, text_color=RED, fontweight="semibold",
    )
    draw_auto_box(
        ax_b, 0.0, -1.34,
        _t(lang, "单位圆合向量 atan2 = 180° (精准!)", "Circular atan2(Σsin, Σcos) = 180° (OK!)"),
        min_w=2.85, min_h=0.25, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.25, text_color=GREEN, fontweight="semibold",
    )
    add_panel_label(ax_b, _t(lang, "(b) ±179° $\\to$ 0° 圆周平均避坑罗盘", "(b) Circular Mean Compass Pitfall"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "粒子滤波四格漫画与 ±179° 圆周罗盘避坑图", "Particle Filter 4-Panel Comic & ±179° Circular Mean Compass"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.025, right=0.975, top=0.89, bottom=0.04)
    return fig


# ===========================================================================
# 14. fig214_phd_area_cake_intuition (Ch.09)
# ===========================================================================
def build_fig214_phd_area_cake_intuition(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.1))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.12, 1.0], wspace=0.20)

    # (a) PHD intensity function D(theta): integral = expected speaker count
    ax_a = fig.add_subplot(gs[0, 0])
    th = np.linspace(-90.0, 90.0, 500)
    # Two normalized Gaussian components -> integral = 1.0 + 1.0 = 2.0 speakers
    s1, s2 = 10.5, 11.5
    p1 = np.exp(-0.5 * ((th + 35.0) / s1) ** 2) / (s1 * math.sqrt(2.0 * math.pi))
    p2 = np.exp(-0.5 * ((th - 40.0) / s2) ** 2) / (s2 * math.sqrt(2.0 * math.pi))
    D = p1 + p2
    total_area = float(np.trapezoid(D, th)) if hasattr(np, "trapezoid") else float(np.trapz(D, th))
    assert abs(total_area - 2.0) < 0.01

    ax_a.fill_between(th, 0.0, p1, color=TINT_BLUE, alpha=0.85, zorder=1)
    ax_a.fill_between(th, 0.0, p2, color=TINT_GREEN, alpha=0.85, zorder=1)
    ax_a.plot(th, D, color=INK, lw=2.3, zorder=3, label=r"$D(\theta)$")
    ax_a.set_xlim(-90.0, 90.0)
    ax_a.set_ylim(0.0, 0.056)
    ax_a.set_xticks([-90, -45, 0, 45, 90])
    ax_a.set_xlabel(_t(lang, "方位角 θ (°)", "Azimuth θ (°)"))
    ax_a.set_ylabel(_t(lang, "PHD 强度 D(θ) (人/度)", "PHD Intensity D(θ) (src/deg)"))
    ax_a.grid(True, alpha=0.7)

    _pill_label(ax_a, -35.0, 0.044, _t(lang, "峰 1 面积 ≈ 1.0", "Peak 1 Area ≈ 1.0"), color=BLUE, fc=AXES_BG, ec=BLUE, lw=0.95, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_a, 40.0, 0.041, _t(lang, "峰 2 面积 ≈ 1.0", "Peak 2 Area ≈ 1.0"), color=GREEN, fc=AXES_BG, ec=GREEN, lw=0.95, fontsize=9.8, fontweight="semibold")
    draw_auto_box(
        ax_a, 0.0, 0.0505,
        _t(lang, "曲线下总面积 ∫D(θ)dθ = 2.0 位说话人", "Total Area ∫D(θ)dθ = 2.0 Speakers"),
        min_w=135.0, min_h=0.006, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.2, text_color=INK, fontweight="semibold",
    )
    add_panel_label(ax_a, _t(lang, "(a) 强度函数：曲线下面积 = 期望人数", "(a) PHD Intensity: Area Under Curve = Count"), x=0.0, y=1.03, fontsize=FS_AXIS_T)

    # (b) "Observation Divides the Cake" update intuition
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    b_cake, _ = draw_auto_box(
        ax_b, 0.50, 0.86,
        _t(lang, "新到达 1 个 DOA 观测 z = −32°\n(“1 份观测蛋糕”，按似然切分!)", "New DOA Measurement z = −32°\n(1 Observation Cake to Split!)"),
        min_w=0.88, min_h=0.16, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.4, fontweight="semibold",
    )

    # 3 slices receiving pieces of the cake
    slices = [
        (0.18, 0.44, BLUE, TINT_BLUE, _t(lang, "近邻峰 1\n(−35°)\n分得 82%\n质量大涨!", "Peak 1\n(−35°)\nGets 82%\nConfirmed!")),
        (0.50, 0.44, GREEN, TINT_GREEN, _t(lang, "远端峰 2\n(+40°)\n仅分 8%\n几无变化", "Peak 2\n(+40°)\nGets 8%\nUnchanged")),
        (0.82, 0.44, MUTED, TINT_NEUTRAL, _t(lang, "虚警杂波\nκ(z)\n兜底 10%\n吸收误检", "Clutter\nκ(z)\nGets 10%\nAbsorbs FA")),
    ]
    for cx, cy, ec, fc, txt in slices:
        b, _ = draw_auto_box(ax_b, cx, cy, txt, min_w=0.28, min_h=0.34, max_w=0.30, fontsize=9.8, fc=fc, ec=ec, lw=1.35)
        _arrow(ax_b, (0.50, 0.775), (cx, 0.625), color=ec, lw=2.2 if ec == BLUE else 1.4)

    draw_auto_box(
        ax_b, 0.50, 0.12,
        _t(lang, "免去“谁配谁”的 N! 组合关联爆炸!\n每来一个量测，所有候选峰按距离软分蛋糕", "Zero N! Combinatorial Association!\nEvery measurement splits softly by likelihood"),
        min_w=0.90, min_h=0.16, fontsize=9.8, fc=TINT_PURPLE, ec=PURPLE, lw=1.25, text_color=INK,
    )
    add_panel_label(ax_b, _t(lang, "(b) “观测分蛋糕”多目标软更新", "(b) Observation Cake-Splitting Update"), x=0.0, y=1.03, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "PHD 多目标追踪直觉：曲线下面积数人数 + 观测分蛋糕免关联", "PHD Multi-Target Tracking: Area Counts Speakers + Cake-Splitting Update"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.095, right=0.975, top=0.86, bottom=0.10)
    return fig


# ===========================================================================
# 15. fig215_wola_four_layer_hann (Ch.10, Soul Threshold 10)
# ===========================================================================
def build_fig215_wola_four_layer_hann(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.1))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[1.22, 0.90], hspace=0.44)

    # Exact sqrt-Hann analysis x sqrt-Hann synthesis = 0.5 * Hann[n] (N=512, H=128, fs=16 kHz)
    N, H, fs = 512, 128, 16000.0
    n_grid = np.arange(0, 896)  # 0..56 ms
    t_ms = n_grid / fs * 1000.0
    w_frame = 0.5 * np.sin(np.pi * np.arange(N) / N) ** 2  # COLA sum = 1.0 exactly

    # Verify exact cumulative weights at leading edge n=1 of block [0, 128) across 4 staggered frames
    c1 = float(w_frame[1])
    c2 = c1 + float(w_frame[1 + H])
    c3 = c2 + float(w_frame[1 + 2 * H])
    c4 = c3 + float(w_frame[1 + 3 * H])
    assert abs(c1 - 0.000019) < 1e-5
    assert abs(c2 - 0.253) < 0.002
    assert abs(c3 - 0.753) < 0.002
    assert abs(c4 - 1.000) < 1e-6

    # (a) Four overlapping translucent Hann^2 (sqrt-Hann^2) ribbons
    ax_a = fig.add_subplot(gs[0, 0])
    # Focus on steady-state 8 ms output block [24, 32) ms = 128 samples (highlight up to y=1.03, leaving clean headroom for pill)
    ax_a.axvspan(24.0, 32.0, ymin=0.0, ymax=1.03 / 1.46, color=TINT_AMBER, alpha=0.85, zorder=0)

    ribbon_colors = [BLUE, PURPLE, AMBER, GREEN]
    ribbon_labels = [
        _t(lang, "帧 0 (0～32 ms)", "Frame 0 (0–32 ms)"),
        _t(lang, "帧 1 (8～40 ms)", "Frame 1 (8–40 ms)"),
        _t(lang, "帧 2 (16～48 ms)", "Frame 2 (16–48 ms)"),
        _t(lang, "帧 3 (24～56 ms)", "Frame 3 (24–56 ms)"),
    ]
    total_w = np.zeros_like(t_ms)
    for k in range(4):
        start_n = k * H
        y_k = np.zeros_like(t_ms)
        y_k[start_n:start_n + N] = w_frame
        total_w += y_k
        ax_a.fill_between(t_ms, 0.0, y_k, color=ribbon_colors[k], alpha=0.22, zorder=2)
        ax_a.plot(t_ms, y_k, color=ribbon_colors[k], lw=1.9, label=ribbon_labels[k], zorder=3)

    ax_a.plot(t_ms, total_w, color=INK, lw=2.3, ls="--", label=_t(lang, "4 层叠加总权 = 1.000", "4-Layer Sum = 1.000"), zorder=5)
    ax_a.set_xlim(0.0, 56.0)
    ax_a.set_ylim(0.0, 1.46)
    ax_a.set_xticks([0, 8, 16, 24, 32, 40, 48, 56])
    ax_a.set_xlabel(_t(lang, "时间 (ms) [每帧 32 ms = 512 点，错开 8 ms = 128 点]", "Time (ms) [Frame 32 ms = 512, Hop 8 ms = 128]"))
    ax_a.set_ylabel(_t(lang, "综合窗权重", "Synthesis Weight"))
    ax_a.grid(True, alpha=0.7)

    _pill_label(
        ax_a, 28.0, 1.25,
        _t(lang, "稳态输出块 (24～32 ms, 128 点)\n4 层叠满 = 1.000！", "Steady Block (24–32 ms, 128 pts)\n4 Layers = 1.000!"),
        color=RED, fc=AXES_BG, ec=RED, lw=1.0, fontsize=9.8, fontweight="semibold",
    )
    ax_a.set_title(_t(lang, "(a) WOLA 四层半透明 Hann² 彩带叠罗汉 (75% 重叠)", "(a) WOLA 4-Layer Hann² Overlapping Ribbons (75% Overlap)"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=3, pad_title=1.05)

    # (b) Step-by-step cumulative weight for trailing edge (latest converging sample) across 4 arrivals
    ax_b = fig.add_subplot(gs[1, 0])
    steps = [
        _t(lang, "第 1 帧到达\n(8 ms)", "After Fr 1\n(8 ms)"),
        _t(lang, "第 2 帧到达\n(16 ms)", "After Fr 2\n(16 ms)"),
        _t(lang, "第 3 帧到达\n(24 ms)", "After Fr 3\n(24 ms)"),
        _t(lang, "第 4 帧到达\n(32 ms = N!)", "After Fr 4\n(32 ms = N!)"),
    ]
    cums = [c1, c2, c3, c4]
    fcs = [TINT_RED, TINT_AMBER, TINT_BLUE, TINT_GREEN]
    ecs = [RED, AMBER, BLUE, GREEN]
    xs = np.arange(4)
    bars = ax_b.bar(xs, cums, width=0.52, color=fcs, edgecolor=ecs, lw=1.8, zorder=3)
    ax_b.axhline(1.0, color=GREEN, ls="--", lw=1.3, zorder=2)
    ax_b.set_xticks(xs)
    ax_b.set_xticklabels(steps)
    ax_b.set_ylim(0.0, 1.32)
    ax_b.set_ylabel(_t(lang, "块后沿累计权", "Trailing Cumul. Wt."))
    ax_b.grid(True, axis="y", alpha=0.7)

    val_txts = [
        _t(lang, "0.00002 (禁放行)", "0.00002 (Hold)"),
        _t(lang, "0.253 (禁放行)", "0.253 (Hold)"),
        _t(lang, "0.753 (禁放行)", "0.753 (Hold)"),
        _t(lang, "1.000 (准放行!)", "1.000 (Emit!)"),
    ]
    for bar, txt, c in zip(bars, val_txts, ecs):
        ax_b.text(bar.get_x() + bar.get_width() / 2.0, bar.get_height() + 0.05, txt, fontsize=9.8, fontweight="semibold", color=c, ha="center", va="bottom")
    add_panel_label(ax_b, _t(lang, "(b) 块后沿（最晚收敛点）4 步累计权：凑满 32 ms = N 才准放行！", "(b) Block Trailing-Edge (Latest Sample) 4-Step Weight: Ready at 32 ms = N!"), x=0.0, y=1.06, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "WOLA 四层 Hann² 彩带叠罗汉：为何 32 ms = N 才准放行输出", "WOLA Four-Layer Hann² Overlap: Why Output Must Wait 32 ms = N"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.09, right=0.975, top=0.775, bottom=0.085)
    return fig


# ===========================================================================
# 16. fig216_sro_100ppm_countdown (Ch.10, Soul Threshold 10)
# ===========================================================================
def build_fig216_sro_100ppm_countdown(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.5))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.05, 1.0], wspace=0.22)

    rho_100 = 100e-6
    rho_10 = 10e-6

    # (a) 4 kHz array sum gain vs time at 100 ppm SRO
    ax_a = fig.add_subplot(gs[0, 0])
    t = np.linspace(0.0, 2.8, 700)
    f0 = 4000.0
    t_null_4k = 1.0 / (2.0 * f0 * rho_100)  # 1.25 s exact
    assert abs(t_null_4k - 1.25) < 1e-9

    gain_db = 20.0 * np.log10(np.maximum(np.abs(np.cos(np.pi * f0 * rho_100 * t)), 1e-3))
    ax_a.axvspan(1.05, 1.45, color=TINT_RED, alpha=0.75, zorder=0)
    ax_a.plot(t, gain_db, color=BLUE, lw=2.3, zorder=3)
    ax_a.axvline(t_null_4k, color=RED, ls="--", lw=1.5, zorder=2)
    ax_a.scatter([t_null_4k], [-40.0], color=RED, s=55, zorder=5)

    ax_a.set_xlim(0.0, 2.8)
    ax_a.set_ylim(-44.0, 5.0)
    ax_a.set_xlabel(_t(lang, "持续录音时间 t (s)", "Recording Time t (s)"))
    ax_a.set_ylabel(_t(lang, "两麦同相叠加增益 (dB)", "2-Mic Sum Gain (dB)"))
    ax_a.grid(True, alpha=0.7)

    _pill_label(ax_a, 0.35, -8.0, _t(lang, "Δφ = 0°\n同相", "Δφ = 0°\nIn-Phase"), color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.9, fontsize=9.8)
    _pill_label(ax_a, 2.08, -28.0, _t(lang, "t = 1.25 s\nΔφ = 180° 反相归零!", "t = 1.25 s\nΔφ = 180° Dead Null!"), color=RED, fc=AXES_BG, ec=RED, lw=1.0, fontsize=9.8, fontweight="semibold")
    ax_a.set_title(_t(lang, "(a) 4 kHz @ 100 ppm：1.25 s 坠入静音死谷", "(a) 4 kHz @ 100 ppm: Dead Null in 1.25 s"), loc="left", fontsize=FS_AXIS_T, pad=10.0)

    # (b) Countdown curve t_null = 1 / (2 f rho_sro)
    ax_b = fig.add_subplot(gs[0, 1])
    freqs = np.linspace(250.0, 8000.0, 400)
    t_100 = 1.0 / (2.0 * freqs * rho_100)
    t_10 = 1.0 / (2.0 * freqs * rho_10)

    ax_b.semilogy(freqs / 1000.0, t_100, color=RED, lw=2.4, label=_t(lang, "100 ppm (廉价独立晶振)", "100 ppm (Unsynced Xtal)"), zorder=4)
    ax_b.semilogy(freqs / 1000.0, t_10, color=BLUE, lw=2.0, ls="--", label=_t(lang, "10 ppm (高精度晶振)", "10 ppm (Precision Xtal)"), zorder=3)
    ax_b.scatter([4.0, 8.0], [1.25, 0.625], color=RED, s=55, zorder=5)

    ax_b.set_xlim(0.2, 8.2)
    ax_b.set_ylim(0.18, 320.0)
    ax_b.set_xticks([1, 2, 4, 6, 8])
    ax_b.set_xlabel(_t(lang, "信号频率 $f$ (kHz)", "Signal Frequency $f$ (kHz)"))
    ax_b.set_ylabel(_t(lang, "反相静音倒计时 $t_{\\mathrm{null}}$ (s)", "Null Countdown $t_{\\mathrm{null}}$ (s)"))
    ax_b.grid(True, which="both", alpha=0.6)

    _pill_label(ax_b, 5.2, 0.30, _t(lang, "4 kHz $\\to$ 1.25 s\n8 kHz $\\to$ 0.625 s", "4 kHz $\\to$ 1.25 s\n8 kHz $\\to$ 0.625 s"), color=RED, fc=TINT_RED, ec=RED, lw=0.95, fontsize=9.8, fontweight="semibold", ha="center")
    _pill_label(ax_b, 4.9, 34.0, r"$t_{\mathrm{null}} = \frac{1}{2 f \rho_{\mathrm{sro}}}$", color=INK, fc=AXES_BG, ec=BORDER, lw=0.95, fontsize=11.0, ha="center")
    ax_b.set_title(_t(lang, "(b) 频率越高死得越快：死亡倒计时曲线", "(b) Higher Frequency Fails Faster: Countdown"), loc="left", fontsize=FS_AXIS_T, pad=10.0)
    ax_b.legend(loc="upper right", frameon=True, fontsize=9.8, borderpad=0.35)

    set_clean_suptitle(
        fig,
        _t(lang, "采样率偏移 (SRO 100 ppm) 相位滑移与反相静音死亡倒计时", "Sampling Rate Offset (100 ppm SRO): Phase Drift & Anti-Phase Null Countdown"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.085, right=0.975, top=0.84, bottom=0.115)
    return fig


# ===========================================================================
# 17. fig217_nah_evanescent_and_clean_onion (Ch.11 / old Ch.12)
# ===========================================================================
def build_fig217_nah_evanescent_and_clean_onion(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.0))
    gs = GridSpec(3, 2, figure=fig, width_ratios=[1.05, 1.05], wspace=0.22, hspace=0.42)

    # (a) Left full column: NAH Evanescent wave exponential decay vs distance z/lambda
    ax_a = fig.add_subplot(gs[:, 0])
    z_lam = np.linspace(0.0, 1.4, 300)
    # Propagating wave |kx| < k0: constant amplitude 0 dB
    prop_db = np.zeros_like(z_lam)
    # Evanescent waves |kx| = 1.15 k0 and 1.6 k0: exp(-2 pi sqrt((kx/k0)^2 - 1) * z/lambda)
    ev1_db = 20.0 * np.log10(np.exp(-2.0 * np.pi * math.sqrt(1.15**2 - 1.0) * z_lam))
    ev2_db = 20.0 * np.log10(np.exp(-2.0 * np.pi * math.sqrt(1.60**2 - 1.0) * z_lam))

    ax_a.axvspan(0.0, 0.5, color=TINT_GREEN, alpha=0.8, zorder=0)
    ax_a.axvspan(0.5, 1.4, color=TINT_RED, alpha=0.45, zorder=0)
    ax_a.axvline(0.5, color=RED, ls="--", lw=1.4, zorder=2)

    ax_a.plot(z_lam, prop_db, color=BLUE, lw=2.3, label=_t(lang, "传播波 ($|k_x| < \\kappa$，远场不衰)", "Propagating ($|k_x| < \\kappa$)"), zorder=4)
    ax_a.plot(z_lam, ev1_db, color=AMBER, lw=2.2, ls="-.", label=_t(lang, "倏逝波 ($|k_x| = 1.15\\kappa$)", "Evanescent ($|k_x| = 1.15\\kappa$)"), zorder=4)
    ax_a.plot(z_lam, ev2_db, color=RED, lw=2.2, ls=":", label=_t(lang, "高细节倏逝波 ($|k_x| = 1.6\\kappa$)", "Fine Detail ($|k_x| = 1.6\\kappa$)"), zorder=4)

    ax_a.set_xlim(0.0, 1.4)
    ax_a.set_ylim(-55.0, 6.0)
    ax_a.set_xlabel(_t(lang, "阵列测量距离 $z / \\lambda$", "Measurement Distance $z / \\lambda$"))
    ax_a.set_ylabel(_t(lang, "相对幅值 (dB)", "Relative Amplitude (dB)"))
    ax_a.grid(True, alpha=0.7)

    _pill_label(ax_a, 0.25, -47.0, _t(lang, "$z < \\lambda/2$\n近场黄金区", "$z < \\lambda/2$\nNAH Window"), color=GREEN, fc=AXES_BG, ec=GREEN, lw=0.95, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_a, 0.97, -14.0, _t(lang, "远场失明区：\n亚波长细节淹没!", "Far-Field Blind:\nFine detail lost!"), color=RED, fc=AXES_BG, ec=RED, lw=0.95, fontsize=9.8)
    ax_a.set_title(_t(lang, "(a) NAH 近场声全息：倏逝波指数衰减", "(a) NAH Physics: Evanescent Wave Decay"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=1, pad_title=1.05)

    # (b) Right 3 stacked panels: DAMAS / CLEAN-SC "Peeling the Onion" 3-step demo
    # Exact 8-mic ULA PSF (d = lambda/2) with two true sources: -20 deg (amp 1.0) and +26 deg (amp 0.52)
    th = np.linspace(-75.0, 75.0, 601)
    M = 8
    def _psf(th_deg: np.ndarray, th0_deg: float) -> np.ndarray:
        u = np.pi * (np.sin(np.deg2rad(th_deg)) - np.sin(np.deg2rad(th0_deg)))
        # Dirichlet kernel |sin(M u / 2) / (M sin(u / 2))|^2
        num = np.sin(0.5 * M * u)
        den = M * np.sin(0.5 * u)
        val = np.divide(num, den, out=np.ones_like(u), where=np.abs(den) >= 1e-12)
        return val**2

    psf1 = _psf(th, -20.0)
    psf2 = _psf(th, 26.0)
    dirty_map = 1.0 * psf1 + 0.52 * psf2
    step2_res = np.maximum(0.0, dirty_map - 1.0 * psf1)  # Peeled strongest coherent PSF!
    clean_spikes = 1.0 * np.exp(-0.5 * ((th + 20.0) / 1.4) ** 2) + 0.52 * np.exp(-0.5 * ((th - 26.0) / 1.4) ** 2)

    step_specs = [
        (0, dirty_map, RED, TINT_RED, _t(lang, "① 脏声图 (DAS)：胖主瓣 + 满地虚假旁瓣", "1. Dirty Map (DAS): Wide lobe + Sidelobes")),
        (1, step2_res, AMBER, TINT_AMBER, _t(lang, "② 剥去最强源整套 PSF：弱源 (+26°) 现形!", "2. Peel Peak 1 PSF: Weak Src (+26°) Revealed!")),
        (2, clean_spikes, GREEN, TINT_GREEN, _t(lang, "③ 剥洋葱收敛 (CLEAN-SC/DAMAS)：零旁瓣净图", "3. Converged Clean Map: Zero Sidelobe Ghosts")),
    ]
    for r_idx, curve, c, fc, lbl in step_specs:
        ax_r = fig.add_subplot(gs[r_idx, 1])
        ax_r.fill_between(th, 0.0, curve, color=fc, alpha=0.85, zorder=1)
        ax_r.plot(th, curve, color=c, lw=2.0, zorder=3)
        ax_r.set_xlim(-75.0, 75.0)
        ax_r.set_ylim(0.0, 1.32)
        ax_r.set_yticks([0.0, 0.5, 1.0])
        ax_r.grid(True, alpha=0.65)
        ax_r.set_title(lbl, fontsize=10.2, color=INK, pad=4.0, loc="left")
        if r_idx == 2:
            ax_r.set_xlabel(_t(lang, "方位角 θ (°)", "Azimuth θ (°)"))
        else:
            ax_r.set_xticklabels([])
        if r_idx == 0:
            add_panel_label(ax_r, _t(lang, "(b) DAMAS / CLEAN-SC “剥洋葱去脏点”三步法", "(b) DAMAS / CLEAN-SC 'Peeling the Onion'"), x=0.0, y=1.36, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "声学成像双核：NAH 近场倏逝波衰减与 CLEAN-SC 剥洋葱去脏点", "Acoustic Imaging: NAH Evanescent Decay & CLEAN-SC Deconvolution"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.085, right=0.975, top=0.73, bottom=0.095)
    return fig


# ===========================================================================
# 18. fig218_foa_petals_and_binaural_brir (Ch.13 / old Ch.14)
# ===========================================================================
def build_fig218_foa_petals_and_binaural_brir(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 6.0))
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.02, 1.08], height_ratios=[1.12, 0.92], wspace=0.22, hspace=0.42)

    # (a) Left full column: FOA W/X/Y/(Z) petals + virtual steerable cardioid at 45 deg
    ax_a = fig.add_subplot(gs[:, 0])
    _setup_canvas(ax_a, (-1.38, 1.38), (-1.48, 1.48))
    ax_a.set_aspect("equal")

    ang = np.linspace(0.0, 2.0 * np.pi, 400)
    # Reference circle
    ax_a.add_patch(Circle((0.0, 0.0), 1.0, fc="none", ec=GRID, lw=0.9, ls=":", zorder=0))
    ax_a.plot([-1.12, 1.12], [0.0, 0.0], color=GRID, lw=0.9, zorder=0)
    ax_a.plot([0.0, 0.0], [-1.12, 1.12], color=GRID, lw=0.9, zorder=0)

    # W (omni circle r=0.50)
    r_w = np.full_like(ang, 0.50)
    ax_a.plot(r_w * np.cos(ang), r_w * np.sin(ang), color=CHARCOAL, lw=1.7, ls="--", label=_t(lang, "W（全向）", "W (Omni)"), zorder=2)

    # X = cos(ang) figure-8 (horizontal)
    r_x = 0.72 * np.abs(np.cos(ang))
    ax_a.plot(r_x * np.cos(ang), r_x * np.sin(ang), color=BLUE, lw=1.8, ls="-.", label="X (cos θ)", zorder=3)

    # Y = sin(ang) figure-8 (vertical)
    r_y = 0.72 * np.abs(np.sin(ang))
    ax_a.plot(r_y * np.cos(ang), r_y * np.sin(ang), color=AMBER, lw=1.8, ls=":", label="Y (sin θ)", zorder=3)

    # Steered virtual cardioid at theta0 = 45 deg: 0.5*(1 + cos(ang - 45 deg))
    th0 = math.radians(45.0)
    r_card = 0.52 * (1.0 + np.cos(ang - th0))
    ax_a.fill(r_card * np.cos(ang), r_card * np.sin(ang), color=TINT_GREEN, alpha=0.68, zorder=1)
    ax_a.plot(r_card * np.cos(ang), r_card * np.sin(ang), color=GREEN, lw=2.5, label=_t(lang, "合成 45° 虚拟心形麦", "Virtual 45° Cardioid"), zorder=4)

    # Steering direction arrow
    _arrow(ax_a, (0.0, 0.0), (1.05 * math.cos(th0), 1.05 * math.sin(th0)), color=GREEN, lw=2.0, ms=12, zorder=5)
    _pill_label(ax_a, 0.88, 0.92, "45°", color=GREEN, fc=TINT_GREEN, ec=GREEN, lw=0.9, fontsize=9.8, fontweight="semibold")
    _pill_label(ax_a, -0.82, -0.88, _t(lang, "Z 瓣垂直纸面\n(上下 8 字)", "Z Lobe Out-of-Plane\n(Up/Down Fig-8)"), color=PURPLE, fc=TINT_PURPLE, ec=PURPLE, lw=0.9, fontsize=9.8)

    draw_auto_box(
        ax_a, 0.0, -1.32,
        _t(lang, "不转硬件，只改 W/X/Y/Z 权重即可任意转向!", "Rotate beam purely via W/X/Y/Z weights!"),
        min_w=2.58, min_h=0.22, fontsize=9.8, fc=TINT_GREEN, ec=GREEN, lw=1.15, text_color=INK,
    )
    ax_a.set_title(_t(lang, "(a) FOA 四瓣形与任意角虚拟心形麦", "(a) FOA W/X/Y/Z Petals & Virtual Cardioid"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_a, ncol=2, pad_title=1.04)

    # (b) Top right: BRIR binaural room impulse response anatomy
    ax_b = fig.add_subplot(gs[0, 1])
    t_ms = np.linspace(0.0, 95.0, 500)
    rng = np.random.default_rng(218)
    # Direct pulse (L slightly earlier than R -> ITD) + Early reflections + Late diffuse tail
    h_l = np.zeros_like(t_ms)
    h_r = np.zeros_like(t_ms)
    h_l += 0.95 * np.exp(-0.5 * ((t_ms - 5.0) / 0.7) ** 2)
    h_r += 0.72 * np.exp(-0.5 * ((t_ms - 6.8) / 0.7) ** 2)
    for t_e, a_l, a_r in [(16, 0.52, 0.38), (24, -0.40, 0.44), (33, 0.34, -0.28), (42, -0.26, 0.29)]:
        h_l += a_l * np.exp(-0.5 * ((t_ms - t_e) / 0.8) ** 2)
        h_r += a_r * np.exp(-0.5 * ((t_ms - (t_e + 1.1)) / 0.8) ** 2)
    mask_late = t_ms > 46.0
    decay = np.exp(-(t_ms[mask_late] - 46.0) / 22.0)
    h_l[mask_late] += 0.16 * decay * rng.normal(size=mask_late.sum())
    h_r[mask_late] += 0.16 * decay * rng.normal(size=mask_late.sum())

    ymax_band = (1.02 - (-0.65)) / (1.54 - (-0.65))
    ax_b.axvspan(0.0, 12.0, ymin=0.0, ymax=ymax_band, color=TINT_BLUE, alpha=0.75, zorder=0)
    ax_b.axvspan(12.0, 46.0, ymin=0.0, ymax=ymax_band, color=TINT_AMBER, alpha=0.65, zorder=0)
    ax_b.axvspan(46.0, 95.0, ymin=0.0, ymax=ymax_band, color=TINT_PURPLE, alpha=0.55, zorder=0)
    ax_b.plot(t_ms, h_l, color=BLUE, lw=1.45, label=_t(lang, "左耳 $\\mathrm{BRIR}_{\\mathrm{L}}$", "Left $\\mathrm{BRIR}_{\\mathrm{L}}$"), zorder=3)
    ax_b.plot(t_ms, h_r, color=RED, lw=1.35, ls="--", label=_t(lang, "右耳 $\\mathrm{BRIR}_{\\mathrm{R}}$", "Right $\\mathrm{BRIR}_{\\mathrm{R}}$"), zorder=4)
    ax_b.set_xlim(0.0, 95.0)
    ax_b.set_ylim(-0.65, 1.54)
    ax_b.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"))
    ax_b.set_ylabel(_t(lang, "双耳幅值", "Amplitude"))
    ax_b.grid(True, alpha=0.65)
    _pill_label(ax_b, 8.0, 1.29, _t(lang, "直达\nITD/ILD", "Direct\nITD/ILD"), color=BLUE, fc=AXES_BG, ec=BLUE, lw=0.8, fontsize=9.8)
    _pill_label(ax_b, 32.0, 1.29, _t(lang, "早反射 (外化)", "Early (Ext.)"), color=AMBER, fc=AXES_BG, ec=AMBER, lw=0.8, fontsize=9.8)
    _pill_label(ax_b, 73.0, 1.29, _t(lang, "晚混响 (去相关)", "Late Diffuse"), color=PURPLE, fc=AXES_BG, ec=PURPLE, lw=0.8, fontsize=9.8)
    ax_b.set_title(_t(lang, "(b) BRIR 双耳房间脉冲响应解剖", "(b) BRIR Anatomy (Left vs Right Ear)"), loc="left", fontsize=FS_AXIS_T)
    place_top_legend(ax_b, ncol=2, pad_title=1.05)

    # (c) Bottom right: 4-tier spatialization realism ladder
    ax_c = fig.add_subplot(gs[1, 1])
    _setup_canvas(ax_c, (0.0, 1.0), (0.0, 1.0))

    tiers = [
        (0.118, TINT_RED, RED, _t(lang, "① 单声道\n声音挤在\n脑门正中", "1. Mono\nIn-head\ncollapse")),
        (0.372, TINT_AMBER, AMBER, _t(lang, "② 干 HRTF\n有方向感\n仍显干扁", "2. Dry HRTF\nDirection\nStill dry")),
        (0.626, TINT_BLUE, BLUE, _t(lang, "③ 静态 BRIR\n真实外化\n转头跟着跑", "3. BRIR\nExternal\nFixed")),
        (0.880, TINT_GREEN, GREEN, _t(lang, "④ 头部追踪\n声场锁死\n身临其境！", "4. Tracked\nLocked\nRealism!")),
    ]
    t_boxes = []
    for cx, fc, ec, txt in tiers:
        b, _ = draw_auto_box(ax_c, cx, 0.48, txt, min_w=0.222, min_h=0.76, max_w=0.242, pad_px=(3.5, 4.5), fontsize=9.8, fc=fc, ec=ec, lw=1.3)
        t_boxes.append(b)
    for i in range(3):
        _edge_arrow(ax_c, t_boxes[i], t_boxes[i + 1], "right", "left", color=CHARCOAL, lw=1.35, gap=0.002, ms=9.5)
    add_panel_label(ax_c, _t(lang, "(c) 四态双耳空间感演进对比", "(c) Four-Tier Spatialization Realism"), x=0.0, y=1.04, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "一阶 Ambisonics 四瓣转向与 BRIR 双耳空间感四态演进", "FOA W/X/Y/Z Virtual Steering & Binaural BRIR Spatial Realism"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.03, right=0.975, top=0.77, bottom=0.055)
    return fig


# ===========================================================================
# 19. fig219_speaker_embedding_and_diarization_pipe (Ch.14 / old Ch.15)
# ===========================================================================
def build_fig219_speaker_embedding_and_diarization_pipe(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.5))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.02, 1.15], wspace=0.16)

    # (a) Unit-sphere speaker embedding cosine similarity + silence-collapse trade-off
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (-1.28, 1.28), (-1.45, 1.25))
    ax_a.set_aspect("equal")

    # Pseudo-3D sphere with equator & meridian
    ax_a.add_patch(Circle((0.0, 0.12), 0.92, facecolor=AXES_BG, edgecolor=CHARCOAL, lw=1.4, zorder=1))
    ax_a.add_patch(Ellipse((0.0, 0.12), 1.84, 0.44, facecolor="none", edgecolor=GRID, lw=1.0, ls="--", zorder=2))
    ax_a.add_patch(Ellipse((0.0, 0.12), 0.48, 1.84, facecolor="none", edgecolor=GRID, lw=1.0, ls="--", zorder=2))

    # Speaker A cluster (46 deg) & Speaker B cluster (130 deg) -> separation 84 deg, cos(84 deg) = 0.105 ≈ 0.1
    rng = np.random.default_rng(219)
    a_ang = np.deg2rad(46 + rng.normal(0, 7.0, 10))
    b_ang = np.deg2rad(130 + rng.normal(0, 7.5, 10))
    ax_a.scatter(0.66 * np.cos(a_ang), 0.12 + 0.66 * np.sin(a_ang), s=42, color=BLUE, edgecolor=INK, lw=0.6, zorder=4)
    ax_a.scatter(0.66 * np.cos(b_ang), 0.12 + 0.66 * np.sin(b_ang), s=42, color=RED, marker="^", edgecolor=INK, lw=0.6, zorder=4)

    # Representative vectors from origin (0, 0.12)
    o = (0.0, 0.12)
    vA = (0.76 * math.cos(math.radians(46)), 0.12 + 0.76 * math.sin(math.radians(46)))
    vB = (0.76 * math.cos(math.radians(130)), 0.12 + 0.76 * math.sin(math.radians(130)))
    _arrow(ax_a, o, vA, color=BLUE, lw=2.0, ms=11, zorder=5)
    _arrow(ax_a, o, vB, color=RED, lw=2.0, ms=11, zorder=5)
    ax_a.add_patch(Arc(o, 0.54, 0.54, theta1=46, theta2=130, color=AMBER, lw=1.8, zorder=5))

    _pill_label(ax_a, 0.66, 0.88, _t(lang, "同人 A 聚团\ncos≈0.85", "Spk A Cluster\ncos≈0.85"), color=BLUE, fc=TINT_BLUE, ec=BLUE, lw=0.9, fontsize=9.8)
    _pill_label(ax_a, -0.68, 0.88, _t(lang, "异人 B 聚团", "Spk B Cluster"), color=RED, fc=TINT_RED, ec=RED, lw=0.9, fontsize=9.8)
    _pill_label(ax_a, 0.02, 0.56, _t(lang, "夹角≈84°\ncos≈0.1", "θ≈84°\ncos≈0.1"), color=AMBER, fc=TINT_AMBER, ec=AMBER, lw=0.85, fontsize=9.8)

    # Bottom trade-off card: Fidelity vs Silence Collapse
    draw_auto_box(
        ax_a, 0.0, -1.16,
        _t(lang, "目标提取双态权衡：\n过严阈值 $\\to$ 静音塌缩 (误杀目标)\n过松阈值 $\\to$ 串入干扰说话人", "TSE Dual-State Trade-Off:\nToo strict $\\to$ Silence collapse (drops target)\nToo loose $\\to$ Interferer speech leaks in"),
        min_w=2.45, min_h=0.46, fontsize=9.8, fc=TINT_AMBER, ec=AMBER, lw=1.25, text_color=INK,
    )
    add_panel_label(ax_a, _t(lang, "(a) 单位球声纹余弦几何与静音塌缩权衡", "(a) Unit-Sphere Cosine Geometry & Collapse"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Traditional 4-step diarization pipeline + RTTM timeline
    ax_b = fig.add_subplot(gs[0, 1])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    steps = [
        (0.84, BLUE, TINT_BLUE, 1, _t(lang, "VAD 语音活动检测\n切除静音段，定位有声边界", "VAD Segmentation\nDrop silence, mark active speech")),
        (0.65, PURPLE, TINT_PURPLE, 2, _t(lang, "滑窗提取声纹嵌入 (ECAPA / ReDimNet)\n每 1.5 s 窗映成单位球固定维向量", "Sliding-Window Speaker Embedding\n1.5 s window $\\to$ unit-sphere vector")),
        (0.46, AMBER, TINT_AMBER, 3, _t(lang, "无监督聚类 (AHC / 谱聚类 / VBx)\n按余弦相似度把同人向量归为一簇", "Clustering (AHC / Spectral / VBx)\nGroup vectors by cosine similarity")),
        (0.27, GREEN, TINT_GREEN, 4, _t(lang, "边界平滑与重叠检测后处理\n修补短毛刺，补标双人重叠区间", "Smoothing & Overlap Post-Processing\nFix jitter, recover overlapped turns")),
    ]
    s_boxes = []
    for cy, ec, fc, num, txt in steps:
        b, _ = draw_auto_box(ax_b, 0.56, cy, txt, min_w=0.80, min_h=0.135, max_w=0.84, fontsize=9.8, fc=fc, ec=ec, lw=1.3)
        add_step_badge(ax_b, 0.08, cy, num, color=ec, fontsize=9.8)
        s_boxes.append(b)
    for i in range(3):
        _edge_arrow(ax_b, s_boxes[i], s_boxes[i + 1], "bottom", "top", color=CHARCOAL, lw=1.5, gap=0.004)

    # Bottom RTTM output bar
    _panel_frame(ax_b, 0.04, 0.03, 0.92, 0.14, fc=TINT_NEUTRAL, ec=BORDER, lw=1.1, r=0.018, zorder=2)
    ax_b.text(0.07, 0.135, _t(lang, "RTTM 日志输出时间轴：", "RTTM Diarization Timeline:"), fontsize=9.8, fontweight="semibold", color=INK, ha="left", va="center", zorder=4)
    # Segments: 说话人 A (blue), Overlap (purple), 说话人 B (red), Silence, 说话人 A
    segs = [
        (0.08, 0.24, BLUE, _t(lang, "说话人 A", "Spk A")),
        (0.32, 0.11, PURPLE, "A+B"),
        (0.43, 0.26, RED, _t(lang, "说话人 B", "Spk B")),
        (0.74, 0.18, BLUE, _t(lang, "说话人 A", "Spk A")),
    ]
    for sx, sw, c, lbl in segs:
        _panel_frame(ax_b, sx, 0.048, sw, 0.06, fc=c, ec=PAPER_BG, lw=0.8, r=0.01, zorder=3)
        ax_b.text(sx + sw / 2, 0.078, lbl, fontsize=9.8, fontweight="semibold", color="#FFFFFF", ha="center", va="center", zorder=4)

    add_panel_label(ax_b, _t(lang, "(b) 传统说话人日志四步流水线", "(b) Classic Four-Step Diarization Pipeline"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "声纹单位球余弦几何、静音塌缩权衡与四步说话人日志流水线", "Speaker Embedding Geometry, Silence Collapse & Four-Step Diarization"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.025, right=0.975, top=0.865, bottom=0.04)
    return fig


# ===========================================================================
# 20. fig220_cascade_order_disaster (Ch.15 / old Ch.11, Soul Threshold 10)
# ===========================================================================
def build_fig220_cascade_order_disaster(lang: str = "zh") -> matplotlib.figure.Figure:
    fig = _prep(lang, (FIG_W, 5.6))
    gs = GridSpec(2, 1, figure=fig, height_ratios=[0.95, 1.15], hspace=0.26)

    # (a) Golden linear-first frontend cascade order
    ax_a = fig.add_subplot(gs[0, 0])
    _setup_canvas(ax_a, (0.0, 1.0), (0.0, 1.0))

    # Zone frames: Stage 1-4 strict linear phase-preserving vs Stage 5 nonlinear single-ch
    _panel_frame(ax_a, 0.01, 0.08, 0.79, 0.84, fc=TINT_GREEN, ec=GREEN, lw=1.25, ls="-", r=0.02, zorder=1)
    ax_a.text(0.405, 0.865, _t(lang, "前 4 级黄金铁律：严格线性 / 保多麦空间相位区", "Stages 1–4 Golden Law: Strictly Linear & Phase-Preserving Zone"), fontsize=10.0, fontweight="semibold", color=GREEN, ha="center", va="center", zorder=3)

    _panel_frame(ax_a, 0.815, 0.08, 0.175, 0.84, fc=TINT_PURPLE, ec=PURPLE, lw=1.25, ls="--", r=0.02, zorder=1)
    ax_a.text(0.902, 0.865, _t(lang, "非线性收尾", "Nonlinear End"), fontsize=10.0, fontweight="semibold", color=PURPLE, ha="center", va="center", zorder=3)

    golden = [
        (0.095, BLUE, TINT_BLUE, 1, _t(lang, "同步 / ASRC\n消除 SRO 漂移", "Sync / ASRC\nKill SRO drift")),
        (0.295, BLUE, TINT_BLUE, 2, _t(lang, "多路线性 AEC\n先清参考回声", "Multi-Ch AEC\nLinear echo first")),
        (0.495, GREEN, TINT_GREEN, 3, _t(lang, "WPE 去混响\n剥离晚期拖尾", "WPE Dereverb\nStrip late tail")),
        (0.695, AMBER, TINT_AMBER, 4, _t(lang, "DOA / 波束\n多麦空间选声", "DOA / Beamform\nSpatial focus")),
        (0.902, PURPLE, TINT_PURPLE, 5, _t(lang, "RES / 神经 NS\n单路压残余噪", "RES / Neural NS\nSingle-ch finish")),
    ]
    g_boxes = []
    for cx, ec, fc, num, txt in golden:
        b, _ = draw_auto_box(ax_a, cx, 0.36, txt, min_w=0.155, min_h=0.38, max_w=0.165, fontsize=9.8, fc=AXES_BG, ec=ec, lw=1.4)
        add_step_badge(ax_a, cx, 0.68, num, color=ec, fontsize=9.8)
        g_boxes.append(b)
    for i in range(4):
        _edge_arrow(ax_a, g_boxes[i], g_boxes[i + 1], "right", "left", color=CHARCOAL, lw=1.6, gap=0.004)

    add_panel_label(ax_a, _t(lang, "(a) 经典麦克风阵列前端级联顺序铁律", "(a) Golden Order of Classic Multi-Mic Frontend Cascade"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    # (b) Three wiring disaster cards
    ax_b = fig.add_subplot(gs[1, 0])
    _setup_canvas(ax_b, (0.0, 1.0), (0.0, 1.0))

    disasters = [
        (
            0.165,
            _t(lang, "灾难 A：先 NS 再 AEC/BF", "Disaster A: NS Before AEC/BF"),
            _t(lang, "错接：NS $\\to$ AEC $\\to$ 波束形成\n\n物理破坏：\n时变非线性增益撕碎多麦相位\n并破坏线性回声卷积假设\n\n实测后果：\nAEC 彻底失锁，波束零陷全毁!", "Wrong: NS $\\to$ AEC $\\to$ Beamform\n\nPhysics Failure:\nTime-varying nonlinear gain breaks\narray phase & linear echo model\n\nResult:\nAEC unlocks; beam nulls collapse!"),
        ),
        (
            0.500,
            _t(lang, "灾难 B：先波束再单路 AEC", "Disaster B: BF Before AEC"),
            _t(lang, "错接：波束形成 $\\to$ 单路 AEC\n\n物理破坏：\n说话人一转头，波束权重切换\n导致等效回声路径瞬间剧变\n\n实测后果：\nAEC 反复重收敛，回声连环爆冲!", "Wrong: Beamform $\\to$ Single AEC\n\nPhysics Failure:\nAny beam steering switch abruptly\nchanges the equivalent echo path\n\nResult:\nAEC reconverges nonstop; echo bursts!"),
        ),
        (
            0.835,
            _t(lang, "灾难 C：漏同步直连 AEC/BF", "Disaster C: Skip Sync / ASRC"),
            _t(lang, "错接：异步麦直接进 AEC / BF\n\n物理破坏：\n100 ppm 晶振偏移令 4 kHz\n每 1.25 s 滑移整整 180° 反相\n\n实测后果：\n滤波器永远追不上漂移，高频归零!", "Wrong: Unsynced Mics $\\to$ AEC/BF\n\nPhysics Failure:\n100 ppm SRO drifts 4 kHz by 180°\nevery 1.25 s into anti-phase\n\nResult:\nFilters chase drift forever; highs null!"),
        ),
    ]
    for cx, head, body in disasters:
        _panel_frame(ax_b, cx - 0.155, 0.04, 0.31, 0.88, fc=TINT_RED, ec=RED, lw=1.4, r=0.022, zorder=1)
        draw_auto_box(ax_b, cx, 0.825, head, min_w=0.285, min_h=0.11, max_w=0.295, fontsize=9.8, fc=RED, ec=RED, lw=0.8, text_color="#FFFFFF", fontweight="semibold", zorder=3)
        ax_b.text(cx, 0.39, body, fontsize=9.8, color=INK, ha="center", va="center", linespacing=1.28, zorder=4)

    add_panel_label(ax_b, _t(lang, "(b) 三种常见错接灾难：颠倒一步，整条链崩盘", "(b) Three Wiring Disasters: Swap One Stage and the Chain Fails"), x=0.0, y=1.02, fontsize=FS_AXIS_T)

    set_clean_suptitle(
        fig,
        _t(lang, "前端级联顺序铁律 (同步$\\to$AEC$\\to$WPE$\\to$BF$\\to$NS) 与三种错接灾难", "Frontend Cascade Order Law (Sync$\\to$AEC$\\to$WPE$\\to$BF$\\to$NS) & Three Disasters"),
        fontsize=FS_SUP_V2,
        y=0.985,
    )
    fig.subplots_adjust(left=0.02, right=0.98, top=0.905, bottom=0.03)
    return fig


# ===========================================================================
# Canonical Part-2 Registry (BUILDERS dict + list aliases for auto-discovery)
# ===========================================================================
BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig201_aec_room_loop_four_states.png": build_fig201_aec_room_loop_four_states,
    "fig202_pbfdaf_circular_snake.png": build_fig202_pbfdaf_circular_snake,
    "fig203_aec_doubletalk_kickoff.png": build_fig203_aec_doubletalk_kickoff,
    "fig204_webrtc_dual_filter_flow.png": build_fig204_webrtc_dual_filter_flow,
    "fig205_aec_hybrid_cascade_res.png": build_fig205_aec_hybrid_cascade_res,
    "fig206_wpe_ols_vs_irls_seesaw.png": build_fig206_wpe_ols_vs_irls_seesaw,
    "fig207_wpe_mclp_stacking.png": build_fig207_wpe_mclp_stacking,
    "fig208_neural_dereverb_taxonomy.png": build_fig208_neural_dereverb_taxonomy,
    "fig209_ica_spire_bell_and_four_locks.png": build_fig209_ica_spire_bell_and_four_locks,
    "fig210_cgmm_vs_cacgmm_sphere.png": build_fig210_cgmm_vs_cacgmm_sphere,
    "fig211_neural_separation_architectures.png": build_fig211_neural_separation_architectures,
    "fig212_kf_trust_seesaw.png": build_fig212_kf_trust_seesaw,
    "fig213_pf_comic_and_circular_compass.png": build_fig213_pf_comic_and_circular_compass,
    "fig214_phd_area_cake_intuition.png": build_fig214_phd_area_cake_intuition,
    "fig215_wola_four_layer_hann.png": build_fig215_wola_four_layer_hann,
    "fig216_sro_100ppm_countdown.png": build_fig216_sro_100ppm_countdown,
    "fig217_nah_evanescent_and_clean_onion.png": build_fig217_nah_evanescent_and_clean_onion,
    "fig218_foa_petals_and_binaural_brir.png": build_fig218_foa_petals_and_binaural_brir,
    "fig219_speaker_embedding_and_diarization_pipe.png": build_fig219_speaker_embedding_and_diarization_pipe,
    "fig220_cascade_order_disaster.png": build_fig220_cascade_order_disaster,
}

FIGURE_FUNCS: list[tuple[str, Callable[[str], matplotlib.figure.Figure]]] = list(BUILDERS.items())
FIGURE_BUILDERS = FIGURE_FUNCS


# ===========================================================================
# Standalone CLI runner with strict Gate A-E & English CJK purity checks
# ===========================================================================
def _check_en_cjk(fig: matplotlib.figure.Figure) -> list[str]:
    offenders: list[str] = []
    for artist in fig.findobj(mtext.Text, include_self=True):
        if not artist.get_visible():
            continue
        txt = artist.get_text()
        if txt and _CJK_OR_FULLWIDTH_RE.search(txt):
            offenders.append(" ".join(txt.split()))
    return offenders


def _matches_only(filename: str, only_tokens: list[str] | None) -> bool:
    if not only_tokens:
        return True
    stem = Path(filename).stem
    for tok in only_tokens:
        if filename == tok or stem == tok or filename.startswith(tok + "_") or filename.startswith(tok):
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate v2.0 bilingual intuition figures Part 2 (fig201..fig220)."
    )
    parser.add_argument(
        "--lang",
        default="both",
        choices=("zh", "en", "both"),
        help="Language variant(s) to generate (default: both).",
    )
    parser.add_argument(
        "--only",
        nargs="+",
        default=None,
        help="Optional prefix or filename filters (e.g. --only fig202,fig206).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all 20 figure filenames and exit.",
    )
    args = parser.parse_args(argv)

    if args.list:
        for fname in BUILDERS:
            print(fname)
        print(f"Total: {len(BUILDERS)}")
        return 0

    langs = ("zh", "en") if args.lang == "both" else (args.lang,)
    only_tokens: list[str] | None = None
    if args.only:
        only_tokens = [tok.strip() for item in args.only for tok in item.split(",") if tok.strip()]

    script_path = Path(__file__).resolve()
    script_rel = script_path.relative_to(ROOT).as_posix()

    total = 0
    failed = 0
    for lang in langs:
        out_dir = OUT_DIR_ZH if lang == "zh" else OUT_DIR_EN
        out_dir.mkdir(parents=True, exist_ok=True)
        for fname, builder in BUILDERS.items():
            if not _matches_only(fname, only_tokens):
                continue
            total += 1
            dest = out_dir / fname
            fig = builder(lang)

            issues = check_figure_text_collisions(fig, strict_gates=True)
            cjk_off = _check_en_cjk(fig) if lang == "en" else []

            meta = build_figure_metadata(
                source_script=script_rel,
                figure_filename=fname,
                source_script_path=script_path,
            )
            save_book_figure(
                fig,
                dest,
                dpi=DEFAULT_DPI,
                quantize=True,
                metadata=meta,
                bbox_inches="tight",
                pad_inches=0.10,
                close=True,
                strict_layout=False,
            )

            with Image.open(dest) as img:
                px_w, px_h = img.size
                w_in = px_w / float(DEFAULT_DPI)
                mode = img.mode
            size_kib = dest.stat().st_size / 1024.0

            tags: list[str] = []
            if issues:
                tags.append(f"GATES={len(issues)}")
            if cjk_off:
                tags.append(f"CJK={len(cjk_off)}")
            if w_in > MAX_FIGURE_WIDTH + 1e-6:
                tags.append(f"WIDTH={w_in:.2f}in>{MAX_FIGURE_WIDTH}")
            status = "OK" if not tags else ", ".join(tags)
            rel = dest.relative_to(ROOT).as_posix()
            print(f"{rel:58s} {size_kib:6.1f} KiB  {mode:2s}  {px_w}x{px_h} ({w_in:.2f}in) [{status}]")

            if tags:
                failed += 1
                for item in issues:
                    print(f"    ! [{item.get('gate', 'BASE')}/{item['kind']}] {item['detail']}")
                for off in cjk_off:
                    print(f"    ! [EN_CJK] {off!r}")

    print(f"\n[v2_intuition_figures_part2] Total={total}, Passed={total - failed}, Failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
