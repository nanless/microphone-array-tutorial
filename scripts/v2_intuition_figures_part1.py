# -*- coding: utf-8 -*-
"""v2.0 Native Bilingual High-Impact Intuition Figures — Part 1 (fig181–fig200).

Covers Overview, Quickstart, and Chapters 01–05 with 20 publication-grade
bilingual figures whose numerical computation and Matplotlib rendering are
cleanly decoupled. Every figure obeys:
- Warm academic paper palette & helpers from ``scripts/plot_style.py``;
- Strict Gate A–E layout compliance (canvas width <= 8.8 in -> saved <= 9.5 in,
  every visible font >= 9.6 pt so A4-scaled >= 7.0 pt, zero text/artist overlap,
  zero ASCII '->', zero CJK leaks in English);
- Unified N1–N10 notation (1-based default or explicitly declared 0-based,
  v_m[n] noise, R_vv vs R_nn, [k, \\ell] STFT indices, \\varepsilon / \\alpha_dl,
  \\mathrm{j}, ^\\top, ^H).

Exports:
    - ``FIGURE_FILENAMES``: ordered tuple of 20 canonical PNG filenames.
    - ``FIGURE_BUILDERS``: ``dict[str, Callable[[str], matplotlib.figure.Figure]]``.
    - ``QUANTIZE_MAP``: per-figure 256-color quantization flag (False for
      continuous spectrograms).
"""
from __future__ import annotations

import math
from pathlib import Path
import sys
from typing import Any, Callable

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
import matplotlib.ticker as mticker
import numpy as np

try:
    from scripts.plot_style import (
        AMBER,
        AXES_BG,
        BLUE,
        BORDER,
        CHARCOAL,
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
        connect_nodes,
        draw_auto_box,
        place_top_legend,
        set_clean_suptitle,
    )

# Global minimum safe font size for 8.6–8.8 in figures (9.6 * 6.5 / 8.8 = 7.09 >= 7.0 pt)
FS_SAFE = 9.6
FS_SUBTITLE = 11.0
C_SOUND = 343.0

# ---------------------------------------------------------------------------
# Shared lightweight helpers
# ---------------------------------------------------------------------------
def _norm_lang(lang: str) -> str:
    norm = str(lang).strip().lower()
    if norm not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'.")
    return norm


def _t(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _light_bbox(edge: str = BORDER, fill: str = PAPER_BG, pad: float = 0.24) -> dict[str, Any]:
    """Opaque light backing box that keeps text crisp and prevents curve bleed-through."""
    return {
        "boxstyle": f"round,pad={pad},rounding_size=0.18",
        "facecolor": fill,
        "edgecolor": edge,
        "linewidth": 0.9,
        "alpha": 0.96,
    }


def _clean_ax(ax: plt.Axes, grid: bool = True) -> None:
    ax.set_facecolor(AXES_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=FS_TICK)
    if grid:
        ax.grid(True, linestyle="--", linewidth=0.7, color=GRID, alpha=0.85)


def _draw_arrow(
    ax: plt.Axes,
    p0: tuple[float, float],
    p1: tuple[float, float],
    *,
    color: str = CHARCOAL,
    lw: float = 1.5,
    ls: str = "-",
    style: str = "-|>",
    rad: float = 0.0,
    mutation_scale: float = 12.0,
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
        mutation_scale=mutation_scale,
        shrinkA=0.0,
        shrinkB=0.0,
        zorder=zorder,
    )
    ax.add_patch(arr)
    return arr


def _draw_phasor_dial(
    ax: plt.Axes,
    vectors: list[tuple[complex, str, str, str]],
    *,
    resultant: complex | None = None,
    resultant_label: str = "",
    resultant_color: str | None = None,
    radius: float = 1.15,
    show_unit_circle: bool = True,
) -> None:
    """Draw a clean clock/phasor dial centered at (0, 0) with zero-overlap labels."""
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlim(-radius * 1.42, radius * 1.42)
    ax.set_ylim(-radius * 1.38, radius * 1.38)
    ax.axis("off")

    if show_unit_circle:
        circ = Circle((0.0, 0.0), radius=1.0, facecolor=AXES_BG, edgecolor=BORDER, lw=1.2, zorder=1)
        ax.add_patch(circ)
    else:
        circ = Circle((0.0, 0.0), radius=radius, facecolor=AXES_BG, edgecolor=BORDER, lw=1.2, zorder=1)
        ax.add_patch(circ)

    # Crosshair axes (Re / Im)
    ax.plot([-radius * 1.06, radius * 1.06], [0.0, 0.0], color=GRID, lw=0.9, ls="--", zorder=1.5)
    ax.plot([0.0, 0.0], [-radius * 1.06, radius * 1.06], color=GRID, lw=0.9, ls="--", zorder=1.5)

    # 12/3/6/9 o'clock ticks
    r_tick = 1.0 if show_unit_circle else radius
    for ang_deg in range(0, 360, 30):
        ang = math.radians(ang_deg)
        inner = 0.92 if ang_deg % 90 == 0 else 0.95
        ax.plot(
            [r_tick * inner * math.cos(ang), r_tick * math.cos(ang)],
            [r_tick * inner * math.sin(ang), r_tick * math.sin(ang)],
            color=BORDER,
            lw=1.1 if ang_deg % 90 == 0 else 0.7,
            zorder=2,
        )

    for vec, color, ls, _lbl in vectors:
        arr = FancyArrowPatch(
            (0.0, 0.0),
            (float(np.real(vec)), float(np.imag(vec))),
            arrowstyle="-|>",
            color=color,
            linewidth=2.0,
            linestyle=ls,
            mutation_scale=13.0,
            shrinkA=0.0,
            shrinkB=0.0,
            zorder=5,
        )
        ax.add_patch(arr)

    if resultant is not None:
        mag = abs(resultant)
        r_col = resultant_color if resultant_color is not None else (GREEN if mag > 0.5 else RED)
        r_tint = TINT_GREEN if r_col == GREEN else TINT_RED
        if mag > 0.05:
            arr = FancyArrowPatch(
                (0.0, 0.0),
                (float(np.real(resultant)), float(np.imag(resultant))),
                arrowstyle="-|>",
                color=r_col,
                linewidth=3.0,
                mutation_scale=15.0,
                shrinkA=0.0,
                shrinkB=0.0,
                zorder=6,
            )
            ax.add_patch(arr)
        else:
            ax.plot(0.0, 0.0, marker="o", ms=8.5, mfc=r_tint, mec=r_col, mew=2.0, zorder=7)
        if resultant_label:
            ax.text(
                0.0,
                -radius * 1.24,
                resultant_label,
                ha="center",
                va="center",
                fontsize=FS_SAFE,
                fontweight="semibold",
                color=r_col,
                bbox=_light_bbox(r_col, r_tint, pad=0.26),
                zorder=8,
            )


# ===========================================================================
# fig181: Living room acoustic field + 6-module pipeline overview (Overview)
# ===========================================================================
def _compute_fig181() -> dict[str, Any]:
    return {
        "mics_x": np.array([4.35, 4.78, 5.22, 5.65]),
        "mic_y": 5.35,
        "speaker_xy": (1.45, 7.60),
        "tv_xy": (8.55, 7.60),
        "loudspeaker_xy": (5.00, 8.20),
    }


def build_fig181(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    data = _compute_fig181()

    fig, ax = plt.subplots(figsize=(8.8, 5.35), dpi=150)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.03)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 9.6)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "客厅复杂声场与麦克风阵列六大核心功能全景",
            "Living-Room Acoustic Field and Six Core Microphone Array Functions",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    # Top half: Living-room acoustic scene container (visual frame, no colliding center text)
    room = FancyBboxPatch(
        (0.25, 4.55),
        9.50,
        4.75,
        boxstyle="round,pad=0.0,rounding_size=0.22",
        facecolor=AXES_BG,
        edgecolor=BORDER,
        linewidth=1.2,
        zorder=1,
    )
    ax.add_patch(room)
    ax.text(
        0.50,
        9.00,
        _t(lang, "真实客厅多源混叠声场（四大声学难题同时到达阵列）", "Real Living-Room Acoustic Scene (Four Simultaneous Acoustic Challenges)"),
        ha="left",
        va="center",
        fontsize=FS_SUBTITLE,
        fontweight="semibold",
        color=INK,
        zorder=4,
    )

    # Acoustic source nodes (circles) + labels
    sx, sy = data["speaker_xy"]
    tx, ty = data["tv_xy"]
    lx, ly = data["loudspeaker_xy"]

    draw_auto_box(
        ax,
        sx,
        sy,
        _t(lang, "目标说话人\n直达语音", "Target Speaker\nDirect Speech"),
        min_w=1.85,
        min_h=0.95,
        fontsize=FS_SAFE,
        fontweight="semibold",
        facecolor=TINT_BLUE,
        edgecolor=BLUE,
        text_color=BLUE,
        zorder=5,
    )
    draw_auto_box(
        ax,
        lx,
        ly,
        _t(lang, "设备扬声器\n自播回声", "Device Speaker\nAcoustic Echo"),
        min_w=1.95,
        min_h=0.90,
        fontsize=FS_SAFE,
        fontweight="semibold",
        facecolor=TINT_AMBER,
        edgecolor=AMBER,
        text_color=AMBER,
        zorder=5,
    )
    draw_auto_box(
        ax,
        tx,
        ty,
        _t(lang, "电视 / 旁人\n定向强干扰", "TV / Talker\nInterference"),
        min_w=1.85,
        min_h=0.95,
        fontsize=FS_SAFE,
        fontweight="semibold",
        facecolor=TINT_RED,
        edgecolor=RED,
        text_color=RED,
        zorder=5,
    )

    # 4-mic array bar at bottom center of room
    array_bar = FancyBboxPatch(
        (3.85, 4.90),
        2.30,
        0.85,
        boxstyle="round,pad=0.0,rounding_size=0.14",
        facecolor=TINT_NEUTRAL,
        edgecolor=CHARCOAL,
        linewidth=1.35,
        zorder=4,
    )
    ax.add_patch(array_bar)
    for mx in data["mics_x"]:
        ax.add_patch(Circle((float(mx), 5.45), radius=0.11, facecolor=CHARCOAL, edgecolor=AXES_BG, lw=0.8, zorder=6))
    ax.text(
        5.00,
        5.10,
        _t(lang, "4 麦阵列拾音", "4-Mic Array"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=INK,
        zorder=6,
    )

    # Direct, echo, interference, and wall-reflection paths
    _draw_arrow(ax, (sx + 0.55, sy - 0.52), (4.15, 5.78), color=BLUE, lw=2.0, rad=0.08, zorder=5)
    _draw_arrow(ax, (lx, ly - 0.50), (5.00, 5.78), color=AMBER, lw=1.9, ls="--", rad=0.0, zorder=5)
    _draw_arrow(ax, (tx - 0.55, ty - 0.52), (5.85, 5.78), color=RED, lw=1.9, ls="-.", rad=-0.08, zorder=5)

    # Wall reflection bounce (purple dashed) on left wall
    wall_pts = [(sx - 0.55, sy - 0.52), (0.62, 5.95), (3.82, 5.45)]
    ax.plot(
        [wall_pts[0][0], wall_pts[1][0]],
        [wall_pts[0][1], wall_pts[1][1]],
        color=PURPLE,
        lw=1.5,
        ls=":",
        zorder=4,
    )
    _draw_arrow(ax, wall_pts[1], wall_pts[2], color=PURPLE, lw=1.6, ls=":", zorder=5)
    ax.text(
        1.78,
        5.12,
        _t(lang, "墙壁反射与混响", "Wall Reverb"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=PURPLE,
        fontweight="semibold",
        bbox=_light_bbox(PURPLE, TINT_PURPLE, pad=0.22),
        zorder=6,
    )

    # Downward feed arrow from array to functional module container
    _draw_arrow(ax, (5.00, 4.88), (5.00, 4.30), color=CHARCOAL, lw=2.0, zorder=6)

    # Bottom half: container + 6 side-by-side functional cards (no misleading serial audio chain)
    mod_frame = FancyBboxPatch(
        (0.25, 0.25),
        9.50,
        4.02,
        boxstyle="round,pad=0.0,rounding_size=0.20",
        facecolor=PAPER_BG,
        edgecolor=BORDER,
        linewidth=1.15,
        linestyle="--",
        zorder=1,
    )
    ax.add_patch(mod_frame)
    ax.text(
        0.50,
        3.98,
        _t(
            lang,
            "六大核心功能模块（感知估计与波形增强按声学难题协同配合）",
            "Six Core Functional Modules (Spatial Sensing & Waveform Enhancement Working Together)",
        ),
        ha="left",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=MUTED,
        zorder=4,
    )

    modules = [
        (1, _t(lang, "01 声源定位 DOA", "01 DOA Localization"), _t(lang, "估计说话人方位角\n为波束与追踪提供指向", "Estimates talker angle\nGuides beam & tracking"), BLUE, TINT_BLUE),
        (2, _t(lang, "02 波束形成 BF", "02 Beamforming"), _t(lang, "空域对准目标人声\n定向压制电视与旁噪", "Steers toward target\nSuppresses TV & noise"), BLUE, TINT_BLUE),
        (3, _t(lang, "03 回声消除 AEC", "03 Echo Cancel (AEC)"), _t(lang, "借参考信号抵消自播\n守住双讲近端人声", "Cancels device playback\nProtects double-talk"), AMBER, TINT_AMBER),
        (4, _t(lang, "04 去混响 WPE", "04 WPE Dereverb"), _t(lang, "线性剥离墙壁晚混响\n保留直达声与早反射", "Strips late room tail\nKeeps direct & early"), PURPLE, TINT_PURPLE),
        (5, _t(lang, "05 语音分离", "05 Speech Separation"), _t(lang, "拆开多人同时重叠\n输出独立清晰音轨", "Splits overlapped voices\nOutputs clean streams"), RED, TINT_RED),
        (6, _t(lang, "06 声源追踪", "06 Source Tracking"), _t(lang, "平滑关联走动轨迹\n门控剔除反射野点", "Tracks moving talkers\nGates reflection spikes"), GREEN, TINT_GREEN),
    ]

    xs_row = [1.82, 5.00, 8.18]
    y_row1 = 2.92
    y_row2 = 1.15

    for idx in range(3):
        _, title_m, sub_m, ec, fc = modules[idx]
        draw_auto_box(
            ax,
            xs_row[idx],
            y_row1,
            f"{title_m}\n{sub_m}",
            min_w=2.82,
            min_h=1.34,
            max_w=2.92,
            fontsize=FS_SAFE,
            facecolor=fc,
            edgecolor=ec,
            text_color=INK,
            linewidth=1.35,
            zorder=5,
        )

    for idx in range(3):
        _, title_m, sub_m, ec, fc = modules[idx + 3]
        draw_auto_box(
            ax,
            xs_row[idx],
            y_row2,
            f"{title_m}\n{sub_m}",
            min_w=2.82,
            min_h=1.34,
            max_w=2.92,
            fontsize=FS_SAFE,
            facecolor=fc,
            edgecolor=ec,
            text_color=INK,
            linewidth=1.35,
            zorder=5,
        )

    return fig


# ===========================================================================
# fig182: Three views of the same speech utterance (Waveform / Spectrogram / Beampattern)
# ===========================================================================
def _compute_fig182() -> dict[str, Any]:
    fs = 16000
    dur = 0.80
    n = int(fs * dur)
    t = np.arange(n) / fs

    # Two syllable bursts with formant-like harmonic structure (F0 ~ 180 Hz)
    env1 = np.exp(-0.5 * ((t - 0.22) / 0.075) ** 2)
    env2 = 0.85 * np.exp(-0.5 * ((t - 0.56) / 0.090) ** 2)
    env = env1 + env2

    f0 = 180.0 + 20.0 * np.sin(2.0 * np.pi * 1.8 * t)
    phase = 2.0 * np.pi * np.cumsum(f0) / fs
    sig = np.zeros(n, dtype=np.float64)
    formants = [(700.0, 1.0, 220.0), (1800.0, 0.72, 280.0), (2900.0, 0.42, 340.0)]
    for h in range(1, 22):
        fh = 180.0 * h
        w_h = sum(amp * np.exp(-0.5 * ((fh - fc) / bw) ** 2) for fc, amp, bw in formants)
        sig += w_h * np.sin(h * phase + 0.3 * h)

    rng = np.random.default_rng(182)
    sig = env * sig
    sig /= np.max(np.abs(sig)) + 1e-12
    sig = 0.92 * sig + 0.03 * rng.standard_normal(n)

    # STFT magnitude spectrogram (pure NumPy)
    nfft = 512
    hop = 128
    win = np.hanning(nfft)
    frames = []
    times = []
    for start in range(0, n - nfft + 1, hop):
        seg = sig[start : start + nfft] * win
        spec = np.abs(np.fft.rfft(seg))
        frames.append(20.0 * np.log10(np.maximum(spec, 1e-5)))
        times.append((start + nfft * 0.5) / fs)
    S_db = np.asarray(frames).T
    S_db -= np.max(S_db)
    S_db = np.clip(S_db, -45.0, 0.0)
    freqs_khz = np.fft.rfftfreq(nfft, 1.0 / fs) / 1000.0

    # 4-mic ULA beampattern steered to +30 deg at f=2.5 kHz, d=4 cm
    m_idx = np.arange(4)
    theta_rad = np.linspace(-np.pi, np.pi, 721)
    d_m = 0.04
    f_bp = 2500.0
    theta0 = math.radians(30.0)
    psi = 2.0 * np.pi * f_bp * d_m / C_SOUND * (np.sin(theta_rad) - math.sin(theta0))
    resp = np.abs(np.mean(np.exp(-1j * m_idx[:, None] * psi[None, :]), axis=0))

    return {
        "t": t,
        "sig": sig,
        "times": np.asarray(times),
        "freqs_khz": freqs_khz,
        "S_db": S_db,
        "theta_rad": theta_rad,
        "resp": resp,
    }


def build_fig182(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig182()

    fig = plt.figure(figsize=(8.8, 3.85), dpi=150)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.15, 1.25, 1.05], wspace=0.34)
    fig.subplots_adjust(left=0.07, right=0.935, top=0.77, bottom=0.17)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "同一句人声的三张“透视卡”：时域、频域与空域",
            "Three Views of One Utterance: Time, Frequency, and Space",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) Waveform
    ax0 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax0)
    ax0.plot(d["t"] * 1000.0, d["sig"], color=BLUE, lw=1.0)
    ax0.set_xlim(0.0, 800.0)
    ax0.set_ylim(-1.18, 1.38)
    ax0.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "归一化幅值", "Amplitude"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "波形图：何时响、多大声", "Waveform: When & How Loud"), fontsize=FS_SUBTITLE, pad=10)
    add_panel_label(ax0, "a", x=-0.16, y=1.05, fontsize=FS_PANEL)
    ax0.text(
        400.0,
        1.16,
        _t(lang, "两个清晰音节包络", "Two syllable bursts"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=BLUE,
        bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.20),
    )

    # (b) Spectrogram
    ax1 = fig.add_subplot(gs[0, 1])
    ax1.set_facecolor(AXES_BG)
    mask_f = d["freqs_khz"] <= 4.5
    ax1.pcolormesh(
        d["times"] * 1000.0,
        d["freqs_khz"][mask_f],
        d["S_db"][mask_f, :],
        shading="auto",
        cmap="YlGnBu_r",
        vmin=-45.0,
        vmax=0.0,
    )
    ax1.set_xlim(0.0, 800.0)
    ax1.set_ylim(0.0, 4.5)
    ax1.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "频率 (kHz)", "Frequency (kHz)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "语谱图：有哪些音高与共振峰", "Spectrogram: Pitch & Formants"), fontsize=FS_SUBTITLE, pad=10)
    ax1.tick_params(labelsize=FS_TICK)
    add_panel_label(ax1, "b", x=-0.16, y=1.05, fontsize=FS_PANEL)
    ax1.text(
        400.0,
        3.95,
        _t(lang, "横条 = 共振峰能量带", "Bands = speech formants"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=INK,
        bbox=_light_bbox(AMBER, TINT_AMBER, pad=0.20),
    )

    # (c) Polar beampattern
    ax2 = fig.add_subplot(gs[0, 2], projection="polar")
    ax2.set_facecolor(AXES_BG)
    ax2.set_theta_zero_location("N")
    ax2.set_theta_direction(-1)
    ax2.plot(d["theta_rad"], d["resp"], color=GREEN, lw=2.0)
    ax2.fill(d["theta_rad"], d["resp"], color=TINT_GREEN, alpha=0.65)
    ax2.plot([math.radians(30.0), math.radians(30.0)], [0.0, 1.05], color=RED, lw=1.6, ls="--")
    ax2.set_ylim(0.0, 1.18)
    ax2.set_rticks([0.5, 1.0])
    ax2.set_yticklabels(["0.5", "1.0"], fontsize=FS_SAFE)
    ax2.set_thetagrids([0, 30, 90, 180, 270], ["0°", "+30°", "+90°", "180°", "−90°"], fontsize=FS_SAFE)
    ax2.set_title(_t(lang, "方向图：从哪边传来", "Beampattern: Which Direction"), fontsize=FS_SUBTITLE, pad=16)
    add_panel_label(ax2, "c", x=-0.12, y=1.08, fontsize=FS_PANEL)

    return fig


# ===========================================================================
# fig183: Two-mic delay-and-sum 3-step comic (Quickstart)
# ===========================================================================
def _compute_fig183() -> dict[str, Any]:
    fs = 16000
    n = 16000
    delay = 4  # 0.25 ms
    rng = np.random.default_rng(2026)
    t = np.arange(n) / fs
    target = np.sin(2.0 * np.pi * 1000.0 * t) + 0.6 * np.sin(2.0 * np.pi * 3000.0 * t)
    target /= np.sqrt(np.mean(target**2))
    s1 = target
    s2 = np.roll(target, delay)
    v1 = rng.standard_normal(n)
    v2 = rng.standard_normal(n)
    v1 *= 0.42 / np.std(v1)
    v2 *= 0.42 / np.std(v2)
    x1 = s1 + v1
    x2 = s2 + v2
    x2_aligned = np.roll(x2, -delay)
    y_avg = 0.5 * (x1 + x2_aligned)

    sl = slice(80, 150)  # 4.375 ms window
    t_ms = (np.arange(sl.start, sl.stop) - sl.start) / fs * 1000.0
    p_s_in = float(np.mean(s1[16:-16] ** 2))
    p_v_in = float(np.mean(v1[16:-16] ** 2))
    y_s = 0.5 * (s1 + np.roll(s2, -delay))
    y_v = 0.5 * (v1 + np.roll(v2, -delay))
    gain_db = 10.0 * np.log10((np.mean(y_s[16:-16] ** 2) / np.mean(y_v[16:-16] ** 2)) / (p_s_in / p_v_in))
    return {
        "t_ms": t_ms,
        "x1": x1[sl],
        "x2": x2[sl],
        "x2_aligned": x2_aligned[sl],
        "y_avg": y_avg[sl],
        "s1": s1[sl],
        "gain_db": float(gain_db),
    }


def build_fig183(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig183()

    fig, axes = plt.subplots(1, 3, figsize=(8.8, 4.45), dpi=150, sharey=True)
    fig.subplots_adjust(left=0.075, right=0.98, top=0.66, bottom=0.14, wspace=0.14)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "两麦延迟对齐降噪三步漫画：对齐人声、抵消噪声",
            "Two-Mic Delay-and-Sum in Three Steps: Align Speech, Halve Noise",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    ylim = (-2.65, 2.85)
    for ax in axes:
        _clean_ax(ax)
        ax.set_xlim(0.0, float(d["t_ms"][-1]))
        ax.set_ylim(*ylim)
        ax.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    axes[0].set_ylabel(_t(lang, "信号幅值", "Amplitude"), fontsize=FS_LABEL)

    # Step 1: Misaligned arrival
    ax = axes[0]
    ax.plot(d["t_ms"], d["x1"], color=BLUE, lw=1.7, label=_t(lang, "麦 1", "Mic 1"))
    ax.plot(d["t_ms"], d["x2"], color=AMBER, lw=1.6, ls="--", label=_t(lang, "麦 2（晚 0.25 ms）", "Mic 2 (+0.25 ms)"))
    ax.set_title(_t(lang, "① 错位到达", "1. Staggered Arrival"), fontsize=FS_SUBTITLE)
    place_top_legend(ax, ncol=1, fontsize=FS_SAFE)
    ax.text(
        2.15,
        -2.22,
        _t(lang, "波峰错开 0.25 ms\n直接相加会削弱人声", "Peaks lag by 0.25 ms\nRaw sum smears voice"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=AMBER,
        bbox=_light_bbox(AMBER, TINT_AMBER, pad=0.22),
    )

    # Step 2: Shift Mic 2 back by 0.25 ms
    ax = axes[1]
    ax.plot(d["t_ms"], d["x1"], color=BLUE, lw=1.7, label=_t(lang, "麦 1（基准）", "Mic 1 (ref)"))
    ax.plot(d["t_ms"], d["x2_aligned"], color=PURPLE, lw=1.6, ls="-.", label=_t(lang, "麦 2 左移对齐", "Mic 2 shifted"))
    ax.set_title(_t(lang, "② 补齐时差", "2. Compensate Delay"), fontsize=FS_SUBTITLE)
    place_top_legend(ax, ncol=1, fontsize=FS_SAFE)
    ax.text(
        2.15,
        -2.22,
        _t(lang, "人声波峰严丝合缝\n各自底噪依旧随机", "Voice peaks lock in\nNoise stays random"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=PURPLE,
        bbox=_light_bbox(PURPLE, TINT_PURPLE, pad=0.22),
    )

    # Step 3: Average both channels
    ax = axes[2]
    ax.plot(d["t_ms"], d["s1"], color=CHARCOAL, lw=1.2, ls=":", label=_t(lang, "纯净原声", "Clean target"))
    ax.plot(d["t_ms"], d["y_avg"], color=GREEN, lw=2.0, label=_t(lang, "对齐平均输出", "Aligned average"))
    ax.set_title(_t(lang, "③ 相加提噪", "3. Average Output"), fontsize=FS_SUBTITLE)
    place_top_legend(ax, ncol=1, fontsize=FS_SAFE)
    ax.text(
        2.15,
        -2.22,
        _t(lang, f"人声同相保 1×\n噪声功率减半 (+{d['gain_db']:.2f} dB)", f"Speech kept 1x\nNoise halved (+{d['gain_db']:.2f} dB)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.22),
    )

    return fig


# ===========================================================================
# fig184: Four-mic coherent signal (4x amp) vs independent noise (2x amp) -> +6 dB
# ===========================================================================
def _compute_fig184() -> dict[str, Any]:
    rng = np.random.default_rng(184)
    n = 320
    t_ms = np.linspace(0.0, 20.0, n)
    s_unit = np.sin(2.0 * np.pi * 0.16 * t_ms) * np.exp(-0.5 * ((t_ms - 10.0) / 5.2) ** 2)
    s_unit /= np.max(np.abs(s_unit))

    # 4 identical aligned speech channels vs 4 independent unit-std noise channels
    s_ch = np.tile(s_unit, (4, 1))
    s_sum = np.sum(s_ch, axis=0)  # peak = 4.0

    v_ch = rng.standard_normal((4, n))
    for i in range(4):
        v_ch[i] /= np.std(v_ch[i])
    v_ch *= 0.45
    v_sum = np.sum(v_ch, axis=0)  # std = 2 * 0.45 = 0.90
    return {
        "t_ms": t_ms,
        "s_ch": s_ch,
        "s_sum": s_sum,
        "v_ch": v_ch,
        "v_sum": v_sum,
        "ratio_std": float(np.std(v_sum) / np.std(v_ch[0])),
    }


def build_fig184(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig184()

    fig = plt.figure(figsize=(8.8, 5.25), dpi=150)
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.15, 1.0], hspace=0.40, wspace=0.22)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.86, bottom=0.11)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "为什么 4 麦叠加能赚 +6 dB：同相人声 4× 幅值 vs 独立底噪仅 2× 幅值",
            "Why 4 Mics Gain +6 dB: Coherent Speech (4x) vs Independent Noise (2x)",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # Top-left: 4 coherent speech channels stacked vertically
    ax00 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax00)
    offsets = [3.6, 2.4, 1.2, 0.0]
    for idx, off in enumerate(offsets):
        ax00.plot(d["t_ms"], d["s_ch"][idx] * 0.42 + off, color=BLUE, lw=1.4)
    ax00.set_xlim(0.0, 20.0)
    ax00.set_ylim(-0.65, 4.35)
    ax00.set_yticks(offsets)
    ax00.set_yticklabels([f"Mic {i + 1}" for i in range(4)], fontsize=FS_SAFE, color=BLUE)
    ax00.set_title(_t(lang, "4 路对齐人声：步调完全一致", "4 Aligned Speech Channels: In Phase"), fontsize=FS_SUBTITLE)
    add_panel_label(ax00, "a", x=-0.14, y=1.05, fontsize=FS_PANEL)

    # Top-right: 4 independent noise channels stacked vertically
    ax01 = fig.add_subplot(gs[0, 1])
    _clean_ax(ax01)
    for idx, off in enumerate(offsets):
        ax01.plot(d["t_ms"], d["v_ch"][idx] * 0.34 + off, color=RED, lw=1.05)
    ax01.set_xlim(0.0, 20.0)
    ax01.set_ylim(-0.65, 4.35)
    ax01.set_yticks(offsets)
    ax01.set_yticklabels([f"Mic {i + 1}" for i in range(4)], fontsize=FS_SAFE, color=RED)
    ax01.set_title(_t(lang, "4 路独立底噪：正负随机打架", "4 Independent Noises: Random Signs"), fontsize=FS_SUBTITLE)
    add_panel_label(ax01, "b", x=-0.14, y=1.05, fontsize=FS_PANEL)

    # Bottom-left: Sum of 4 speech channels -> 4x amplitude (16x power)
    ax10 = fig.add_subplot(gs[1, 0])
    _clean_ax(ax10)
    ax10.plot(d["t_ms"], d["s_ch"][0], color=MUTED, lw=1.2, ls="--", label=_t(lang, "单麦幅值 (1×)", "1-mic (1x)"))
    ax10.plot(d["t_ms"], d["s_sum"], color=GREEN, lw=2.1, label=_t(lang, "4 麦相加 (4×)", "4-mic sum (4x)"))
    ax10.set_xlim(0.0, 20.0)
    ax10.set_ylim(-6.4, 5.2)
    ax10.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    ax10.set_ylabel(_t(lang, "合成幅值", "Summed Amp."), fontsize=FS_LABEL)
    place_top_legend(ax10, ncol=2, fontsize=FS_SAFE)
    add_panel_label(ax10, "c", x=-0.12, y=1.08, fontsize=FS_PANEL)
    ax10.text(
        10.0,
        -5.30,
        _t(lang, "幅值 ×4 → 信号功率 ×16", "Amplitude 4x $\\rightarrow$ Power 16x"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.22),
    )

    # Bottom-right: Sum of 4 noise channels -> 2x std (4x power)
    ax11 = fig.add_subplot(gs[1, 1])
    _clean_ax(ax11)
    ax11.plot(d["t_ms"], d["v_ch"][0], color=MUTED, lw=1.1, ls="--", label=_t(lang, "单麦底噪 (1×)", "1-mic (1x)"))
    ax11.plot(d["t_ms"], d["v_sum"], color=RED, lw=1.5, label=_t(lang, "4 麦相加 (≈2×)", "4-mic sum (~2x)"))
    ax11.set_xlim(0.0, 20.0)
    ax11.set_ylim(-6.4, 5.2)
    ax11.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    place_top_legend(ax11, ncol=2, fontsize=FS_SAFE)
    add_panel_label(ax11, "d", x=-0.08, y=1.08, fontsize=FS_PANEL)
    ax11.text(
        10.0,
        -5.30,
        _t(lang, "均方根 ×2 → 噪声功率仅 ×4（净赚 +6.02 dB）", "RMS 2x $\\rightarrow$ Power 4x (Net SNR +6.02 dB)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.22),
    )

    return fig


# ===========================================================================
# fig185: Binaural ITD (low freq) & ILD (high freq head shadow) — 17 cm head
# ===========================================================================
def _compute_fig185() -> dict[str, Any]:
    freqs = np.geomspace(200.0, 8000.0, 260)
    head_d = 0.17  # 17 cm human head diameter
    a_rad = head_d * 0.5
    theta = math.radians(45.0)
    # Woodworth formula for ITD around a rigid sphere: (a/c)*(sin(theta) + theta)
    itd_ms = (a_rad / C_SOUND) * (math.sin(theta) + theta) * 1000.0
    # Smooth physical approximation of rigid-sphere head-shadow ILD at 45 deg
    ka = 2.0 * np.pi * freqs * a_rad / C_SOUND
    ild_db = 16.5 * (ka**1.65) / (1.8**1.65 + ka**1.65) * math.sin(theta)
    # Phase ambiguity threshold where lambda / 2 ~ head_d -> ~1.5 kHz
    itd_rel = 1.0 / (1.0 + (freqs / 1500.0) ** 3.2)
    return {
        "freqs_khz": freqs / 1000.0,
        "itd_ms": float(itd_ms),
        "ild_db": ild_db,
        "itd_rel": itd_rel,
    }


def build_fig185(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig185()

    fig = plt.figure(figsize=(8.8, 4.55), dpi=150)
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.02, 1.25], wspace=0.24)
    fig.subplots_adjust(left=0.03, right=0.895, top=0.70, bottom=0.14)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "人头 17 cm 双耳听觉分工：低频靠时间差 ITD，高频靠头影声强差 ILD",
            "17 cm Human Head Duplex Theory: Low-Freq ITD vs High-Freq Head-Shadow ILD",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) Overhead head geometry diagram
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.set_aspect("equal", adjustable="box")
    ax0.set_xlim(-2.3, 2.5)
    ax0.set_ylim(-2.05, 2.25)
    ax0.axis("off")
    ax0.set_title(_t(lang, "(a) 俯视头影与绕射物理直觉", "(a) Top-Down Diffraction vs Shadow"), fontsize=FS_SUBTITLE, pad=8)

    # Head circle + nose + ears
    head = Circle((0.0, 0.0), radius=0.82, facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.6, zorder=4)
    ax0.add_patch(head)
    nose = Polygon([(-0.14, 0.78), (0.0, 1.02), (0.14, 0.78)], closed=True, facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, lw=1.3, zorder=3.5)
    ax0.add_patch(nose)
    # Left & Right ears
    ax0.add_patch(Ellipse((-0.86, 0.0), 0.22, 0.40, facecolor=TINT_BLUE, edgecolor=BLUE, lw=1.3, zorder=5))
    ax0.add_patch(Ellipse((0.86, 0.0), 0.22, 0.40, facecolor=TINT_RED, edgecolor=RED, lw=1.3, zorder=5))
    ax0.text(0.0, 0.05, _t(lang, "人头\n17 cm", "Head\n17 cm"), ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=INK, zorder=6)

    # Sound source at +45 deg (upper right)
    src_xy = (1.85, 1.55)
    ax0.add_patch(Circle(src_xy, radius=0.22, facecolor=TINT_AMBER, edgecolor=AMBER, lw=1.5, zorder=6))
    ax0.text(src_xy[0], src_xy[1], _t(lang, "声", "S"), ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=AMBER, zorder=7)

    # High-freq direct blocked shadow on left side
    shadow = Wedge((0.0, 0.0), 1.95, 165, 255, facecolor=TINT_RED, edgecolor="none", alpha=0.55, zorder=1)
    ax0.add_patch(shadow)
    ax0.text(-1.28, -1.42, _t(lang, "高频头影区\n左耳明显变轻 (ILD)", "High-freq shadow\nLeft ear quieter (ILD)"), ha="center", va="center", fontsize=FS_SAFE, color=RED, bbox=_light_bbox(RED, TINT_RED, pad=0.20), zorder=7)

    # Direct ray to right ear
    _draw_arrow(ax0, (1.65, 1.35), (0.98, 0.22), color=RED, lw=1.8, zorder=6)
    # Low-frequency diffraction curved ray around front of head to left ear
    _draw_arrow(ax0, (1.60, 1.48), (-0.86, 0.28), color=BLUE, lw=1.9, ls="--", rad=0.48, zorder=6)
    ax0.text(
        -0.45,
        1.78,
        _t(lang, f"低频绕射：晚到 ≈ {d['itd_ms']:.2f} ms (ITD)", f"Low-freq bends: +{d['itd_ms']:.2f} ms (ITD)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=BLUE,
        bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.20),
        zorder=7,
    )

    # (b) Quantitative Duplex Theory crossover plot with secondary dimensionless right axis
    ax1 = fig.add_subplot(gs[0, 1])
    _clean_ax(ax1)
    ax1.axvspan(0.2, 1.5, color=TINT_BLUE, alpha=0.30, zorder=0)
    ax1.axvspan(1.5, 8.0, color=TINT_RED, alpha=0.30, zorder=0)
    ax1.axvline(1.5, color=CHARCOAL, lw=1.3, ls=":", zorder=3)

    ax1.plot(d["freqs_khz"], d["ild_db"], color=RED, lw=2.3, label=_t(lang, "头影声强差 ILD (dB，左轴)", "Head-shadow ILD (dB, left)"))
    ax1.plot([], [], color=BLUE, lw=2.1, ls="--", label=_t(lang, "ITD 相位清晰度（归一化，右轴）", "ITD phase clarity (norm., right)"))
    ax1.set_xscale("log")
    ax1.set_xlim(0.2, 8.0)
    ax1.set_xticks([0.2, 0.5, 1.0, 1.5, 3.0, 6.0])
    ax1.set_xticklabels(["0.2", "0.5", "1.0", "1.5", "3.0", "6.0"])
    ax1.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax1.set_ylim(-0.5, 16.5)
    ax1.set_xlabel(_t(lang, "频率 (kHz)", "Frequency (kHz)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "双耳强度差 ILD (dB)", "Interaural Level Diff. (dB)"), fontsize=FS_LABEL, color=RED)
    ax1.tick_params(axis="y", colors=RED, labelsize=FS_TICK)
    ax1.set_title(_t(lang, "(b) 双工理论：1.5 kHz 接力分工", "(b) Duplex Theory: 1.5 kHz Split"), fontsize=FS_SUBTITLE)
    place_top_legend(ax1, ncol=1, fontsize=FS_SAFE)

    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["right"].set_color(BLUE)
    ax1_r.plot(d["freqs_khz"], d["itd_rel"], color=BLUE, lw=2.1, ls="--", zorder=4)
    ax1_r.set_ylim(-0.04, 1.32)
    ax1_r.set_yticks([0.0, 0.25, 0.50, 0.75, 1.00])
    ax1_r.set_ylabel(_t(lang, "ITD 归一化清晰度（无量纲）", "ITD Clarity (dimensionless)"), fontsize=FS_LABEL, color=BLUE)
    ax1_r.tick_params(axis="y", colors=BLUE, labelsize=FS_TICK)
    ax1_r.grid(False)

    ax1.text(0.50, 6.4, _t(lang, "ITD 主导区\n相位无模糊", "ITD zone\nNo phase wrap"), ha="center", va="center", fontsize=FS_SAFE, color=BLUE, bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.20), zorder=6)
    ax1.text(4.1, 4.4, _t(lang, "ILD 主导区\n头影拉大声差", "ILD zone\nStrong shadow"), ha="center", va="center", fontsize=FS_SAFE, color=RED, bbox=_light_bbox(RED, TINT_RED, pad=0.20), zorder=6)

    return fig


# ===========================================================================
# fig186 (SOUL 1): Steering Vector Conjugate Triplet — w^H a = 1 vs w^T a = 0 vs 90-deg warp
# ===========================================================================
def _compute_fig186() -> dict[str, Any]:
    # Exact 2-mic steering vector a = [1, j], w = 0.5 * a
    a = np.array([1.0 + 0.0j, 0.0 + 1.0j])
    w = 0.5 * a
    # (a) Correct Hermitian inner product w^H a = 0.5*1 + (-0.5j)*(j) = 0.5 + 0.5 = 1
    terms_ok = [w[0].conj() * a[0], w[1].conj() * a[1]]
    res_ok = complex(np.sum(terms_ok))
    # (b) Broken transpose inner product w^T a = 0.5*1 + (0.5j)*(j) = 0.5 - 0.5 = 0
    terms_bad = [w[0] * a[0], w[1] * a[1]]
    res_bad = complex(np.sum(terms_bad))

    # (c) Broadband 4-harmonic speech pulse: original vs constant +90 deg phase warp (magnitude identical!)
    t_ms = np.linspace(0.0, 4.0, 600)
    t_s = t_ms / 1000.0
    s_orig = sum((1.0 / k) * np.cos(2.0 * np.pi * (500.0 * k) * t_s) for k in (1, 2, 3, 5))
    s_warp = sum((1.0 / k) * np.cos(2.0 * np.pi * (500.0 * k) * t_s + 0.5 * np.pi) for k in (1, 2, 3, 5))
    scale = float(np.max(np.abs(s_orig)))
    s_orig /= scale
    s_warp /= scale
    return {
        "terms_ok": terms_ok,
        "res_ok": res_ok,
        "terms_bad": terms_bad,
        "res_bad": res_bad,
        "t_ms": t_ms,
        "s_orig": s_orig,
        "s_warp": s_warp,
    }


def build_fig186(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig186()

    fig = plt.figure(figsize=(8.8, 4.45), dpi=150)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.0, 1.0, 1.38], wspace=0.22)
    fig.subplots_adjust(left=0.03, right=0.98, top=0.73, bottom=0.14)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "导向矢量为什么要取共轭 $\\mathbf{w}^H\\mathbf{a}$？三联相量表盘对照",
            "Why Conjugate $\\mathbf{w}^H\\mathbf{a}$? Three-Panel Phasor & Waveform Proof",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) Correct w^H a = 1 + 0j (two 0.5 arrows aligned right, tip-to-tail -> 1.0)
    ax0 = fig.add_subplot(gs[0, 0])
    _draw_phasor_dial(
        ax0,
        vectors=[],
        resultant=None,
        radius=1.08,
        show_unit_circle=True,
    )
    # Draw tip-to-tail two arrows along +Re axis
    _draw_arrow(ax0, (0.0, 0.08), (0.50, 0.08), color=BLUE, lw=2.6, mutation_scale=14, zorder=6)
    _draw_arrow(ax0, (0.50, 0.08), (1.00, 0.08), color=GREEN, lw=2.6, mutation_scale=14, zorder=6)
    ax0.plot([1.0], [0.0], marker="o", ms=7.0, color=GREEN, zorder=7)
    ax0.text(0.25, 0.34, "$w_1^* a_1 = 0.5$", ha="center", va="center", fontsize=FS_SAFE, color=BLUE, bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.16), zorder=8)
    ax0.text(0.65, -0.34, "$w_2^* a_2 = (-\\frac{\\mathrm{j}}{2})(\\mathrm{j}) = +0.5$", ha="center", va="center", fontsize=FS_SAFE, color=GREEN, bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.16), zorder=8)
    ax0.text(0.0, -1.26, _t(lang, "同向叠加：$\\mathbf{w}^H\\mathbf{a} = 1 + 0\\mathrm{j}$", "Aligned: $\\mathbf{w}^H\\mathbf{a} = 1 + 0\\mathrm{j}$"), ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=GREEN, bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.22), zorder=8)
    ax0.set_title(_t(lang, "(a) 正确共轭：精准保真", "(a) Correct Conjugate: 0 dB"), fontsize=FS_SUBTITLE, pad=10)

    # (b) Broken w^T a = 0 (missing conjugate -> 0.5 right + 0.5 left = 0!)
    ax1 = fig.add_subplot(gs[0, 1])
    _draw_phasor_dial(
        ax1,
        vectors=[],
        resultant=0.0 + 0.0j,
        resultant_label=_t(lang, "反相归零：$\\mathbf{w}^\\top\\mathbf{a} = 0$（反相自消）", "Canceled: $\\mathbf{w}^\\top\\mathbf{a} = 0$ (Null)"),
        radius=1.08,
        show_unit_circle=True,
    )
    _draw_arrow(ax1, (0.0, 0.0), (0.52, 0.0), color=BLUE, lw=2.6, mutation_scale=14, zorder=6)
    _draw_arrow(ax1, (0.0, 0.0), (-0.52, 0.0), color=RED, lw=2.6, mutation_scale=14, zorder=6)
    ax1.text(0.55, 0.36, "$w_1 a_1 = +0.5$", ha="center", va="center", fontsize=FS_SAFE, color=BLUE, bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.16), zorder=8)
    ax1.text(-0.45, -0.38, "$w_2 a_2 = (\\frac{\\mathrm{j}}{2})(\\mathrm{j}) = -0.5$", ha="center", va="center", fontsize=FS_SAFE, color=RED, bbox=_light_bbox(RED, TINT_RED, pad=0.16), zorder=8)
    ax1.set_title(_t(lang, "(b) 漏共轭 $\\mathbf{a}=[1,\\mathrm{j}]^\\top$：反相自消", "(b) No Conj. $\\mathbf{a}=[1,\\mathrm{j}]^\\top$: Null"), fontsize=FS_SUBTITLE, pad=10)

    # (c) Magnitude-preserving +90 deg phase warp destroys speech pulse waveform
    ax2 = fig.add_subplot(gs[0, 2])
    _clean_ax(ax2)
    ax2.plot(d["t_ms"], d["s_orig"], color=BLUE, lw=2.0, label=_t(lang, "原人声脉冲（0°）", "Original (0°)"))
    ax2.plot(d["t_ms"], d["s_warp"], color=RED, lw=1.8, ls="--", label=_t(lang, "等模歪相 +90°", "Same |H|, +90°"))
    ax2.set_xlim(0.0, 4.0)
    ax2.set_ylim(-1.35, 1.38)
    ax2.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    ax2.set_ylabel(_t(lang, "归一化幅值", "Amplitude"), fontsize=FS_LABEL)
    ax2.set_title(_t(lang, "(c) 只保模长歪相 90°：畸变", "(c) Same |H|, 90° Warp: Distorted"), fontsize=FS_SUBTITLE)
    place_top_legend(ax2, ncol=2, fontsize=FS_SAFE)
    ax2.text(
        2.0,
        -1.08,
        _t(lang, "频谱模长全相同，但尖峰彻底崩塌", "Identical |X(f)|, yet sharp pulse collapses"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.20),
    )

    return fig


# ===========================================================================
# fig187: STFT WOLA Hann tiles (50% / 75%) and [k, \ell] TF grid blocks
# ===========================================================================
def _compute_fig187() -> dict[str, Any]:
    n_win = 128
    win = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(n_win) / n_win))  # periodic Hann (COLA)
    n_total = 384
    x = np.arange(n_total)

    frames_50 = []
    sum_50 = np.zeros(n_total)
    for hop_idx in range(5):
        start = hop_idx * 64
        w_buf = np.zeros(n_total)
        end = min(start + n_win, n_total)
        w_buf[start:end] = win[: end - start]
        frames_50.append(w_buf)
        sum_50 += w_buf

    frames_75 = []
    sum_75 = np.zeros(n_total)
    for hop_idx in range(9):
        start = hop_idx * 32
        w_buf = np.zeros(n_total)
        end = min(start + n_win, n_total)
        w_buf[start:end] = win[: end - start]
        frames_75.append(w_buf)
        sum_75 += w_buf

    # Synthetic TF brick energy matrix (8 freq bins x 6 frames)
    rng = np.random.default_rng(187)
    tf_grid = np.array(
        [
            [0.15, 0.25, 0.20, 0.18, 0.22, 0.14],
            [0.30, 0.88, 0.92, 0.85, 0.42, 0.22],
            [0.24, 0.55, 0.60, 0.52, 0.35, 0.18],
            [0.18, 0.35, 0.78, 0.86, 0.68, 0.25],
            [0.12, 0.28, 0.48, 0.54, 0.42, 0.20],
            [0.10, 0.20, 0.32, 0.65, 0.58, 0.18],
            [0.08, 0.14, 0.18, 0.26, 0.22, 0.12],
        ]
    ) + 0.03 * rng.random((7, 6))
    return {
        "x": x,
        "frames_50": frames_50,
        "sum_50": sum_50,
        "frames_75": frames_75,
        "sum_75": sum_75,
        "tf_grid": tf_grid,
    }


def build_fig187(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig187()

    fig = plt.figure(figsize=(8.8, 5.15), dpi=150)
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.22, 1.0], height_ratios=[1.0, 1.0], hspace=0.62, wspace=0.28)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.76, bottom=0.11)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "STFT 分帧叠瓦（COLA 常数相加）与时频格点 $[k, \\ell]$ 积木直觉",
            "STFT Hann Window Overlap (COLA) and Time-Frequency Grid $[k, \\ell]$",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # Top-left: 50% overlap Hann tiles
    ax0 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax0)
    cols = [BLUE, GREEN, AMBER, PURPLE, BLUE]
    for i, wf in enumerate(d["frames_50"]):
        ax0.plot(d["x"], wf, color=cols[i], lw=1.4, alpha=0.88)
        ax0.fill_between(d["x"], 0.0, wf, color=cols[i], alpha=0.10)
    ax0.plot(d["x"][64:320], d["sum_50"][64:320], color=RED, lw=2.3, ls="--", label=_t(lang, "叠瓦总和 = 1.00", "Overlap sum = 1.00"))
    ax0.set_xlim(0, 384)
    ax0.set_ylim(-0.08, 1.35)
    ax0.tick_params(labelbottom=False)
    ax0.set_ylabel(_t(lang, "窗权重", "Weight"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 50% 重叠 Hann 窗（跨半窗）", "(a) 50% Overlap Hann (Hop = N/2)"), fontsize=FS_SUBTITLE)
    place_top_legend(ax0, ncol=1, fontsize=FS_SAFE)

    # Bottom-left: 75% overlap Hann tiles
    ax1 = fig.add_subplot(gs[1, 0])
    _clean_ax(ax1)
    for i, wf in enumerate(d["frames_75"]):
        ax1.plot(d["x"], wf, color=BLUE if i % 2 == 0 else GREEN, lw=1.15, alpha=0.75)
    ax1.plot(d["x"][96:288], d["sum_75"][96:288], color=RED, lw=2.3, ls="--", label=_t(lang, "叠瓦总和 = 2.00（恒定）", "Overlap sum = 2.00 (flat)"))
    ax1.set_xlim(0, 384)
    ax1.set_ylim(-0.1, 2.45)
    ax1.set_xlabel(_t(lang, "采样点索引 $n$", "Sample index $n$"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "窗权重", "Weight"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 75% 重叠（帧移更密更平滑）", "(b) 75% Overlap (Hop = N/4)"), fontsize=FS_SUBTITLE)
    place_top_legend(ax1, ncol=1, fontsize=FS_SAFE)

    # Right column spanning both rows: TF grid bricks [k, \ell]
    ax2 = fig.add_subplot(gs[:, 1])
    ax2.set_facecolor(AXES_BG)
    grid = d["tf_grid"]
    ax2.imshow(grid, origin="lower", aspect="auto", cmap="YlGnBu", vmin=0.0, vmax=1.0)
    # Grid borders to look like crisp LEGO tiles
    ax2.set_xticks(np.arange(grid.shape[1]))
    ax2.set_xticklabels([f"$\\ell={i}$" for i in range(grid.shape[1])], fontsize=FS_SAFE)
    ax2.set_yticks(np.arange(grid.shape[0]))
    ax2.set_yticklabels([f"$k={i}$" for i in range(grid.shape[0])], fontsize=FS_SAFE)
    ax2.set_xticks(np.arange(-0.5, grid.shape[1], 1), minor=True)
    ax2.set_yticks(np.arange(-0.5, grid.shape[0], 1), minor=True)
    ax2.grid(which="minor", color=PAPER_BG, linestyle="-", linewidth=1.6)
    ax2.tick_params(which="minor", length=0)

    # Highlight one single tile (k=3, ell=3)
    hl = Rectangle((2.5, 2.5), 1.0, 1.0, facecolor="none", edgecolor=RED, linewidth=2.6, zorder=6)
    ax2.add_patch(hl)
    add_callout_box(
        ax2,
        _t(lang, "单块积木 $X_m[k,\\ell]$\n= 幅度 + 相位复数", "One tile $X_m[k,\\ell]$\n= Amp. + Phase"),
        xy=(3.0, 3.52),
        xytext=(2.6, 5.55),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.10,
    )
    ax2.set_xlabel(_t(lang, "时间帧号 $\\ell$", "Frame index $\\ell$"), fontsize=FS_LABEL)
    ax2.set_ylabel(_t(lang, "频点序号 $k$", "Frequency bin $k$"), fontsize=FS_LABEL)
    ax2.set_title(_t(lang, "(c) 每帧 FFT 拼成 $[k, \\ell]$ 积木墙", "(c) FFT Columns Form $[k, \\ell]$ Grid"), fontsize=FS_SUBTITLE, pad=10)

    return fig


# ===========================================================================
# fig188: 1D ULA Beampattern Anatomy (Mainlobe, HPBW, SLL, Nulls)
# ===========================================================================
def _compute_fig188() -> dict[str, Any]:
    m_cnt = 8
    theta = np.linspace(-90.0, 90.0, 1801)
    u = np.sin(np.deg2rad(theta))
    # Half-wavelength spacing d = lambda/2 -> psi = pi * u
    m_idx = np.arange(m_cnt)
    resp = np.abs(np.mean(np.exp(-1j * np.pi * m_idx[:, None] * u[None, :]), axis=0))
    resp_db = 20.0 * np.log10(np.maximum(resp, 1e-4))

    # Exact HPBW (-3 dB crossing)
    pos_mask = theta >= 0.0
    idx_3db = int(np.argmin(np.abs(resp_db[pos_mask] - (-3.0))))
    half_bw = float(theta[pos_mask][idx_3db])
    hpbw_deg = 2.0 * half_bw

    # First null: sin(theta) = 2/M = 0.25 -> 14.478 deg
    null1_deg = math.degrees(math.asin(2.0 / m_cnt))
    null2_deg = math.degrees(math.asin(4.0 / m_cnt))

    # First sidelobe peak between null1 and null2
    sl_mask = (theta > null1_deg) & (theta < null2_deg)
    idx_sl = int(np.argmax(resp_db[sl_mask]))
    sll_deg = float(theta[sl_mask][idx_sl])
    sll_db = float(resp_db[sl_mask][idx_sl])

    return {
        "theta": theta,
        "resp_db": resp_db,
        "half_bw": half_bw,
        "hpbw_deg": hpbw_deg,
        "null1_deg": null1_deg,
        "null2_deg": null2_deg,
        "sll_deg": sll_deg,
        "sll_db": sll_db,
    }


def build_fig188(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig188()

    fig, ax = plt.subplots(figsize=(8.8, 4.55), dpi=150)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.84, bottom=0.14)
    _clean_ax(ax)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "均匀线阵波束方向图全景解剖（8 麦，$d=\\lambda/2$，瞄准 $0^\\circ$）",
            "Anatomy of a 1D ULA Beampattern (8 Mics, $d=\\lambda/2$, Steered to $0^\\circ$)",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # Shaded mainlobe zone
    ax.axvspan(-d["null1_deg"], d["null1_deg"], color=TINT_GREEN, alpha=0.55, zorder=0)
    ax.axhline(-3.0, color=AMBER, lw=1.2, ls="--", zorder=2)
    ax.axhline(d["sll_db"], color=RED, lw=1.1, ls=":", zorder=2)

    ax.plot(d["theta"], d["resp_db"], color=BLUE, lw=2.3, zorder=4)
    ax.set_xlim(-90.0, 90.0)
    ax.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax.set_ylim(-42.0, 4.5)
    ax.set_xlabel(_t(lang, "入射角 $\\theta$ (度)", "Arrival angle $\\theta$ (deg)"), fontsize=FS_LABEL)
    ax.set_ylabel(_t(lang, "方向图增益 (dB)", "Beampattern Gain (dB)"), fontsize=FS_LABEL)

    # 1. Mainlobe peak callout
    add_callout_box(
        ax,
        _t(lang, "主瓣峰值 (0 dB)\n对准目标说话人", "Mainlobe (0 dB)\nAimed at target"),
        xy=(0.0, 0.0),
        xytext=(-58.0, -2.5),
        color=GREEN,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.10,
    )

    # 2. HPBW (-3 dB width) double arrow + callout
    ax.annotate(
        "",
        xy=(d["half_bw"], -3.0),
        xytext=(-d["half_bw"], -3.0),
        arrowprops={"arrowstyle": "<->", "color": AMBER, "lw": 1.9, "mutation_scale": 11},
        zorder=6,
    )
    add_callout_box(
        ax,
        _t(lang, f"半功率波束宽 HPBW\n−3 dB 处宽 {d['hpbw_deg']:.1f}°", f"HPBW (−3 dB width)\n{d['hpbw_deg']:.1f}° resolution"),
        xy=(d["half_bw"] + 0.8, -3.0),
        xytext=(55.0, -3.0),
        color=AMBER,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.06,
    )

    # 3. First Sidelobe Level (SLL)
    ax.plot(d["sll_deg"], d["sll_db"], marker="o", ms=6.5, color=RED, zorder=6)
    add_callout_box(
        ax,
        _t(lang, f"第一旁瓣 SLL ≈ {d['sll_db']:.1f} dB\n干扰仍会从此漏入", f"First Sidelobe ≈ {d['sll_db']:.1f} dB\nInterference leaks here"),
        xy=(d["sll_deg"], d["sll_db"]),
        xytext=(56.0, -14.5),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.10,
    )

    # 4. Nulls
    ax.plot([-d["null1_deg"], -d["null2_deg"]], [-38.0, -38.0], marker="v", ms=6.5, ls="none", color=PURPLE, zorder=6)
    add_callout_box(
        ax,
        _t(lang, f"零陷 (±{d['null1_deg']:.1f}°, ±{d['null2_deg']:.0f}°)\n天然完全消音死角", f"Nulls (±{d['null1_deg']:.1f}°, ±{d['null2_deg']:.0f}°)\nNatural deaf directions"),
        xy=(-d["null2_deg"], -38.0),
        xytext=(-60.0, -31.0),
        color=PURPLE,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.14,
    )

    return fig


# ===========================================================================
# fig189 (SOUL 2): Wideband "True Peak Stays, Ghost Lobes Scatter" Grating-Lobe Debunking
# ===========================================================================
def _compute_fig189() -> dict[str, Any]:
    m_cnt = 8
    d_m = 0.04  # 4 cm spacing -> f_{lambda/2} = 4287.5 Hz
    true_deg = 30.0
    freqs = (5000.0, 6000.0, 7000.0, 8000.0)
    theta = np.linspace(-90.0, 90.0, 1801)
    m_idx = np.arange(m_cnt)
    sin_grid = np.sin(np.deg2rad(theta))
    sin_true = math.sin(math.radians(true_deg))

    per_freq_db: dict[float, np.ndarray] = {}
    power_sum = np.zeros_like(theta)
    ghost_degs: dict[float, float | None] = {}

    for f in freqs:
        psi = 2.0 * np.pi * f * d_m / C_SOUND * (sin_grid - sin_true)
        resp_p = np.abs(np.mean(np.exp(-1j * m_idx[:, None] * psi[None, :]), axis=0)) ** 2
        per_freq_db[f] = 10.0 * np.log10(np.maximum(resp_p, 1e-4))
        power_sum += resp_p
        # Exact grating lobe angle: sin(theta_g) = sin(30) - c / (f * d)
        sin_g = sin_true - C_SOUND / (f * d_m)
        ghost_degs[f] = math.degrees(math.asin(sin_g)) if -1.0 <= sin_g <= 1.0 else None

    avg_db = 10.0 * np.log10(np.maximum(power_sum / len(freqs), 1e-4))
    # Strongest false peak away from +30 deg (> 15 deg away)
    false_mask = np.abs(theta - true_deg) > 15.0
    idx_false = int(np.argmax(avg_db[false_mask]))
    max_false_deg = float(theta[false_mask][idx_false])
    max_false_db = float(avg_db[false_mask][idx_false])

    return {
        "theta": theta,
        "freqs": freqs,
        "true_deg": true_deg,
        "per_freq_db": per_freq_db,
        "ghost_degs": ghost_degs,
        "avg_db": avg_db,
        "max_false_deg": max_false_deg,
        "max_false_db": max_false_db,
    }


def build_fig189(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig189()

    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(8.8, 5.40), dpi=150, sharex=True)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.76, bottom=0.10, hspace=0.38)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "宽带“真身不动、假影乱跑”叠加打假（8 麦，$d=4\\,\\mathrm{cm}$，真声源 $+30^\\circ$）",
            "Wideband Grating-Lobe Debunking: True Peak Locks, Ghosts Scatter ($d=4\\,\\mathrm{cm}$)",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    # Top panel: 4 single frequencies (5, 6, 7, 8 kHz)
    _clean_ax(ax0)
    styles = [
        (5000.0, PURPLE, ":", "5 kHz"),
        (6000.0, BLUE, "-.", "6 kHz"),
        (7000.0, AMBER, "--", "7 kHz"),
        (8000.0, RED, "-", "8 kHz"),
    ]
    for f, col, ls, lbl in styles:
        ax0.plot(d["theta"], d["per_freq_db"][f], color=col, ls=ls, lw=1.7, label=lbl, alpha=0.92)

    ax0.axvline(30.0, color=GREEN, lw=1.4, ls="--", zorder=2)
    ax0.set_ylim(-26.0, 4.5)
    ax0.set_ylabel(_t(lang, "单频响应 (dB)", "Single-Freq (dB)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 单频各自看世界：6/7/8 kHz 各冒出 0 dB 等高栅瓣假影", "(a) Single Frequencies: 6/7/8 kHz Spawn Full-Height 0 dB Ghosts"), fontsize=FS_SUBTITLE)
    place_top_legend(ax0, ncol=4, fontsize=FS_SAFE)

    # Mark scattered ghost peaks at 6, 7, 8 kHz
    for f, col, y_txt in [(6000.0, BLUE, -7.2), (7000.0, AMBER, -13.5), (8000.0, RED, -7.2)]:
        gd = d["ghost_degs"][f]
        if gd is not None:
            ax0.plot(gd, 0.0, marker="o", ms=6.0, color=col, zorder=6)

    add_callout_box(
        ax0,
        _t(lang, "假影随频四散：\n−68.3° / −46.5° / −34.9°", "Ghosts scatter:\n−68.3° / −46.5° / −34.9°"),
        xy=(d["ghost_degs"][7000.0], -0.4),
        xytext=(-56.0, -19.0),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.14,
    )
    add_callout_box(
        ax0,
        _t(lang, "真身四频钉死 +30°", "True source locks +30°"),
        xy=(30.0, 0.0),
        xytext=(64.0, -7.5),
        color=GREEN,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.12,
    )

    # Bottom panel: 4-frequency broadband power average
    _clean_ax(ax1)
    ax1.axvline(30.0, color=GREEN, lw=1.4, ls="--", zorder=2)
    ax1.plot(d["theta"], d["avg_db"], color=GREEN, lw=2.5, label=_t(lang, "5/6/7/8 kHz 四频功率平均", "4-Freq Broadband Average"))
    ax1.fill_between(d["theta"], -26.0, d["avg_db"], color=TINT_GREEN, alpha=0.55)
    ax1.plot(30.0, 0.0, marker="o", ms=7.0, color=GREEN, zorder=6)
    ax1.plot(d["max_false_deg"], d["max_false_db"], marker="s", ms=6.5, color=RED, zorder=6)
    ax1.set_xlim(-90.0, 90.0)
    ax1.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax1.set_ylim(-26.0, 4.5)
    ax1.set_xlabel(_t(lang, "扫描角度 $\\theta$ (度)", "Scan angle $\\theta$ (deg)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "宽带平均 (dB)", "Broadband (dB)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 多频投票平均：真峰纹丝不动，假峰互相拆台集体被踩扁", "(b) Broadband Average: True Peak Holds 0 dB, Scattered Ghosts Collapse"), fontsize=FS_SUBTITLE)

    add_callout_box(
        ax1,
        _t(lang, f"最强假影被踩扁至 {d['max_false_db']:.1f} dB\n（仅剩 1/4 能量）", f"Strongest ghost crushed to {d['max_false_db']:.1f} dB\n(only ~1/4 energy)"),
        xy=(d["max_false_deg"], d["max_false_db"]),
        xytext=(-44.0, -18.5),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.12,
    )
    add_callout_box(
        ax1,
        _t(lang, "真峰独秀 0.0 dB", "True peak stays 0.0 dB"),
        xy=(30.0, 0.0),
        xytext=(64.0, -7.5),
        color=GREEN,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.10,
    )

    return fig


# ===========================================================================
# fig190: First-Order DMA Unit-Circle Chord Geometry & 4 Polar Patterns
# ===========================================================================
def _compute_fig190() -> dict[str, Any]:
    theta = np.linspace(0.0, 2.0 * np.pi, 721)
    # First-order DMA canonical pattern: B(theta) = alpha + (1 - alpha) * cos(theta)
    patterns = [
        ("omni", 1.00, BLUE, TINT_BLUE),
        ("fig8", 0.00, RED, TINT_RED),
        ("cardioid", 0.50, GREEN, TINT_GREEN),
        ("hyper", 0.25, PURPLE, TINT_PURPLE),
    ]
    curves = {}
    for key, alpha, _, _ in patterns:
        curves[key] = np.abs(alpha + (1.0 - alpha) * np.cos(theta))
    return {"theta": theta, "patterns": patterns, "curves": curves}


def build_fig190(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig190()

    fig = plt.figure(figsize=(8.8, 5.10), dpi=150)
    gs = GridSpec(2, 3, figure=fig, width_ratios=[1.32, 1.0, 1.0], wspace=0.28, hspace=0.66)
    fig.subplots_adjust(left=0.04, right=0.97, top=0.77, bottom=0.07)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "一阶差分麦（DMA）单位圆弦长几何与四种经典指向图对照",
            "First-Order DMA Unit-Circle Chord Geometry and Four Classic Polar Patterns",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # Left spanning panel: Unit-circle chord |1 - e^{j psi}| geometry
    ax_geo = fig.add_subplot(gs[:, 0])
    ax_geo.set_aspect("equal", adjustable="box")
    ax_geo.set_xlim(-1.42, 1.42)
    ax_geo.set_ylim(-1.55, 1.48)
    ax_geo.axis("off")
    ax_geo.set_title(_t(lang, "单位圆弦长 = 差分灵敏度", "Chord Length = DMA Gain"), fontsize=FS_SUBTITLE, pad=8)
    add_panel_label(ax_geo, "a", x=-0.02, y=1.03, fontsize=FS_PANEL)

    ax_geo.add_patch(Circle((0.0, 0.0), 1.0, facecolor=AXES_BG, edgecolor=BORDER, lw=1.3, zorder=1))
    ax_geo.plot([-1.15, 1.15], [0.0, 0.0], color=GRID, lw=0.9, ls="--", zorder=1.5)
    ax_geo.plot([0.0, 0.0], [-1.15, 1.15], color=GRID, lw=0.9, ls="--", zorder=1.5)

    # Point z = 1 (null when phase diff = 0) and point e^{j psi} at 110 deg
    psi = math.radians(115.0)
    px, py = math.cos(psi), math.sin(psi)
    ax_geo.plot([1.0, px], [0.0, py], color=GREEN, lw=2.6, zorder=5)
    ax_geo.plot([0.0, px], [0.0, py], color=BLUE, lw=1.5, ls="--", zorder=4)
    ax_geo.plot([1.0], [0.0], marker="o", ms=7.5, color=RED, zorder=6)
    ax_geo.plot([px], [py], marker="o", ms=7.5, color=BLUE, zorder=6)
    ax_geo.add_patch(Arc((0.0, 0.0), 0.56, 0.56, angle=0, theta1=0, theta2=115, color=AMBER, lw=1.5, zorder=5))

    ax_geo.text(0.24, 0.38, "$\\psi$", fontsize=FS_LABEL, color=AMBER, fontweight="semibold", ha="center", va="center", zorder=6)
    ax_geo.text(1.06, -0.22, _t(lang, "零点 $(1,0)$", "Null $(1,0)$"), fontsize=FS_SAFE, color=RED, ha="center", va="center", bbox=_light_bbox(RED, TINT_RED, pad=0.16), zorder=7)
    ax_geo.text(px - 0.15, py + 0.24, "$\\mathrm{e}^{\\mathrm{j}\\psi}$", fontsize=FS_LABEL, color=BLUE, ha="center", va="center", zorder=7)
    ax_geo.text(0.18, 0.80, _t(lang, "弦长 $|1-\\mathrm{e}^{\\mathrm{j}\\psi}|$", "Chord $|1-\\mathrm{e}^{\\mathrm{j}\\psi}|$"), fontsize=FS_SAFE, color=GREEN, fontweight="semibold", ha="center", va="center", bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.16), zorder=7)
    ax_geo.text(
        0.0,
        -1.32,
        _t(lang, "$B(\\theta)=\\alpha+(1-\\alpha)\\cos\\theta$\n改 $\\alpha$ 即拨动零陷角度", "$B(\\theta)=\\alpha+(1-\\alpha)\\cos\\theta$\nTuning $\\alpha$ steers the null"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=INK,
        bbox=_light_bbox(BORDER, TINT_NEUTRAL, pad=0.22),
        zorder=7,
    )

    # Right 2x2 polar subplots
    titles_map = {
        "omni": _t(lang, "全向 ($\\alpha=1$)", "Omni ($\\alpha=1$)"),
        "fig8": _t(lang, "8 字型 ($\\alpha=0$)", "Figure-8 ($\\alpha=0$)"),
        "cardioid": _t(lang, "心形 ($\\alpha=0.5$)", "Cardioid ($\\alpha=0.5$)"),
        "hyper": _t(lang, "超心形 ($\\alpha=0.25$)", "Hypercardioid ($\\alpha=0.25$)"),
    }
    slots = [(0, 1, "omni"), (0, 2, "fig8"), (1, 1, "cardioid"), (1, 2, "hyper")]
    color_lookup = {k: (c, t) for k, _, c, t in d["patterns"]}

    for r_i, c_i, key in slots:
        col, tint = color_lookup[key]
        pax = fig.add_subplot(gs[r_i, c_i], projection="polar")
        pax.set_facecolor(AXES_BG)
        pax.set_theta_zero_location("E")
        pax.plot(d["theta"], d["curves"][key], color=col, lw=2.1)
        pax.fill(d["theta"], d["curves"][key], color=tint, alpha=0.68)
        pax.set_ylim(0.0, 1.12)
        pax.set_rticks([0.5, 1.0])
        pax.set_yticklabels(["", ""])
        pax.set_thetagrids([0, 90, 180, 270], ["0°", "90°", "180°", "−90°"], fontsize=FS_SAFE)
        pax.set_title(titles_map[key], fontsize=FS_SAFE + 0.6, fontweight="semibold", color=col, pad=10)

    return fig


# ===========================================================================
# fig191: Sparse Ruler {0,1,4,6} -> 7-Mic Continuous Virtual Coarray (No Complex Math)
# ===========================================================================
def _compute_fig191() -> dict[str, Any]:
    phys = np.array([0, 1, 4, 6], dtype=int)
    diff_mat = phys[:, None] - phys[None, :]
    unique_diffs = np.unique(diff_mat)  # -6 .. +6 (13 contiguous lags!)
    return {
        "phys": phys,
        "diff_mat": diff_mat,
        "unique_diffs": unique_diffs,
    }


def build_fig191(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig191()

    fig = plt.figure(figsize=(8.8, 5.15), dpi=150)
    gs = GridSpec(3, 1, figure=fig, height_ratios=[0.90, 1.55, 1.05], hspace=0.44)
    fig.subplots_adjust(left=0.05, right=0.96, top=0.86, bottom=0.06)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "稀疏阵列“四棋拼七麦”：用两两做差搬运出连续虚拟孔径",
            "Sparse Ruler {0,1,4,6}: Pairwise Differences Build a 7-Mic Virtual Coarray",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # Row 1: Physical 4-mic ruler {0, 1, 4, 6} on 0..6 grid
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.set_xlim(-0.8, 7.6)
    ax0.set_ylim(-0.75, 1.05)
    ax0.axis("off")
    ax0.set_title(_t(lang, "① 物理棋盘：只放 4 颗真实麦克风 {0, 1, 4, 6}（省下 3 颗）", "1. Physical Array: Only 4 Real Mics at {0, 1, 4, 6} (3 Saved)"), fontsize=FS_SUBTITLE, pad=6)

    # Draw short gap connectors between neighboring boxes (never piercing text centers)
    for pos in range(6):
        ax0.plot([pos + 0.30, pos + 0.70], [0.10, 0.10], color=BORDER, lw=2.0, zorder=1)
    phys_set = set(int(v) for v in d["phys"])
    for pos in range(7):
        if pos in phys_set:
            draw_auto_box(
                ax0,
                float(pos),
                0.10,
                f"{pos}",
                min_w=0.58,
                min_h=0.58,
                fontsize=FS_LABEL,
                fontweight="semibold",
                facecolor=TINT_BLUE,
                edgecolor=BLUE,
                text_color=BLUE,
                linewidth=1.8,
                zorder=4,
            )
        else:
            rect = FancyBboxPatch(
                (pos - 0.27, -0.17),
                0.54,
                0.54,
                boxstyle="round,pad=0.0,rounding_size=0.10",
                facecolor=PAPER_BG,
                edgecolor=MUTED,
                linewidth=1.1,
                linestyle="--",
                zorder=2,
            )
            ax0.add_patch(rect)
            ax0.text(pos, -0.45, _t(lang, f"空({pos})", f"gap({pos})"), ha="center", va="center", fontsize=FS_SAFE, color=MUTED)
    ax0.text(6.95, 0.10, _t(lang, "实放 4 麦", "4 real\nmics"), ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=BLUE, bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.22))

    # Row 2: Pairwise difference table (4x4 color-coded subtraction tiles + key gap fillers)
    ax1 = fig.add_subplot(gs[1, 0])
    ax1.set_xlim(-0.5, 10.5)
    ax1.set_ylim(-0.4, 4.35)
    ax1.axis("off")
    ax1.set_title(_t(lang, "② 两两做差 $p_i - p_j$：把空缺的间距 2、3、5 全部凑齐", "2. Pairwise Differences $p_i - p_j$: Missing Lags 2, 3, 5 All Appear"), fontsize=FS_SUBTITLE, pad=6)

    phys = d["phys"]
    # Draw compact 4x4 grid on left (x in 0.4..4.4, y in 0.0..3.6)
    cell_w, cell_h = 0.88, 0.72
    x_orig, y_orig = 0.90, 0.15
    for c_i, pv in enumerate(phys):
        ax1.text(x_orig + (c_i + 0.5) * cell_w, y_orig + 4.0 * cell_h + 0.30, f"$p_j={pv}$", ha="center", va="center", fontsize=FS_SAFE, color=MUTED, fontweight="semibold")
    for r_i, pv in enumerate(phys):
        yy = y_orig + (3 - r_i + 0.5) * cell_h
        ax1.text(x_orig - 0.55, yy, f"$p_i={pv}$", ha="center", va="center", fontsize=FS_SAFE, color=MUTED, fontweight="semibold")
        for c_i in range(4):
            val = int(d["diff_mat"][r_i, c_i])
            xx = x_orig + (c_i + 0.5) * cell_w
            if val in (2, 3, 5):
                fc, ec, tc = TINT_GREEN, GREEN, GREEN
            elif val > 0:
                fc, ec, tc = TINT_BLUE, BLUE, BLUE
            elif val == 0:
                fc, ec, tc = TINT_NEUTRAL, BORDER, CHARCOAL
            else:
                fc, ec, tc = TINT_AMBER, AMBER, AMBER
            draw_auto_box(
                ax1,
                xx,
                yy,
                f"{val:+d}" if val != 0 else "0",
                min_w=cell_w - 0.08,
                min_h=cell_h - 0.08,
                fontsize=FS_SAFE,
                fontweight="semibold" if val in (2, 3, 5) else "normal",
                facecolor=fc,
                edgecolor=ec,
                text_color=tc,
                linewidth=1.3 if val in (2, 3, 5) else 0.9,
                zorder=4,
            )

    # Right explanation box highlighting how the missing lags 2, 3, 5 are synthesized
    draw_auto_box(
        ax1,
        7.55,
        1.85,
        _t(
            lang,
            "免复数直觉：相关性只看两麦间距！\n"
            "• 补齐空位 2：由 $6 - 4 = +2$ 搬运\n"
            "• 补齐空位 3：由 $4 - 1 = +3$ 搬运\n"
            "• 补齐空位 5：由 $6 - 1 = +5$ 搬运\n"
            "结果：$-6$ 到 $+6$ 一个不落全连续！",
            "No-complex intuition: lags live in pairs!\n"
            "• Missing lag 2: filled by $6 - 4 = +2$\n"
            "• Missing lag 3: filled by $4 - 1 = +3$\n"
            "• Missing lag 5: filled by $6 - 1 = +5$\n"
            "Result: every lag from $-6$ to $+6$ exists!",
        ),
        min_w=4.90,
        min_h=2.75,
        fontsize=FS_SAFE,
        facecolor=TINT_GREEN,
        edgecolor=GREEN,
        text_color=INK,
        linewidth=1.35,
        text_kwargs={"ha": "center"},
        zorder=4,
    )

    # Row 3: Resulting 13-element contiguous virtual difference coarray (-6..+6)
    ax2 = fig.add_subplot(gs[2, 0])
    ax2.set_xlim(-7.1, 7.1)
    ax2.set_ylim(-0.95, 1.05)
    ax2.axis("off")
    ax2.set_title(_t(lang, "③ 合成虚拟差分阵：−6 到 +6 零断层（等价 7 麦连续孔径，最多辨识 6 源）", "3. Virtual Difference Coarray: Zero Gaps Across −6..+6 (7-Mic Equivalent)"), fontsize=FS_SUBTITLE, pad=6)

    # Draw short gap connectors between adjacent virtual lag boxes (zero text-line piercing)
    for lag in range(-6, 6):
        ax2.plot([lag + 0.42, lag + 0.58], [0.18, 0.18], color=GREEN, lw=2.0, zorder=1)
    for lag in range(-6, 7):
        if lag >= 0 and lag in (2, 3, 5):
            fc, ec, tc = TINT_GREEN, GREEN, GREEN
        elif lag >= 0:
            fc, ec, tc = TINT_BLUE, BLUE, BLUE
        else:
            fc, ec, tc = TINT_AMBER, AMBER, AMBER
        draw_auto_box(
            ax2,
            float(lag),
            0.18,
            f"{lag:+d}" if lag != 0 else "0",
            min_w=0.82,
            min_h=0.58,
            fontsize=FS_SAFE,
            fontweight="semibold",
            facecolor=fc,
            edgecolor=ec,
            text_color=tc,
            linewidth=1.25,
            zorder=4,
        )
    ax2.text(
        0.0,
        -0.62,
        _t(
            lang,
            "蓝 = 物理已有间距   绿 = 差集凭空补齐的新间距   橙 = 共轭对称负间距",
            "Blue = physical lags | Green = newly filled lags | Amber = symmetric negative lags",
        ).replace("   ", " | "),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=MUTED,
    )

    return fig


# ===========================================================================
# fig192: DOA Algorithm Decision Tree (GCC-PHAT / SRP-PHAT / Capon / MUSIC / ESPRIT)
# ===========================================================================
def _compute_fig192() -> dict[str, Any]:
    return {}


def build_fig192(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    _compute_fig192()

    fig, ax = plt.subplots(figsize=(8.8, 5.45), dpi=150)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.89, bottom=0.03)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 9.8)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "DOA 声源定位算法一键选型决策树（按麦数、混响与分辨率）",
            "One-Click DOA Algorithm Decision Tree (By Mics, Reverb, and Resolution)",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    # Root decision
    root_p, _ = draw_auto_box(
        ax,
        5.0,
        8.95,
        _t(lang, "你的麦克风数量与场景需求？", "Array Size & Scene Requirements?"),
        min_w=4.2,
        min_h=0.82,
        fontsize=FS_LABEL,
        fontweight="semibold",
        facecolor=TINT_NEUTRAL,
        edgecolor=CHARCOAL,
        text_color=INK,
        linewidth=1.5,
        zorder=5,
    )

    # Level 2 left: 2 mics -> GCC-PHAT
    l2_left_p, _ = draw_auto_box(
        ax,
        1.55,
        6.85,
        _t(lang, "仅 2 麦 / 极低算力\n单声源求时延", "2 Mics / Ultra-Low CPU\nSingle Source TDOA"),
        min_w=2.45,
        min_h=0.96,
        fontsize=FS_SAFE,
        facecolor=TINT_BLUE,
        edgecolor=BLUE,
        text_color=INK,
        zorder=5,
    )
    # Level 2 right: Multi-mic >= 4
    l2_right_p, _ = draw_auto_box(
        ax,
        6.45,
        6.85,
        _t(lang, "多麦（$M \\geq 4$）：首要瓶颈是混响还是分辨近源？", "Multi-Mic ($M \\geq 4$): Heavy Reverb or Close Sources?"),
        min_w=5.10,
        min_h=0.88,
        fontsize=FS_SAFE,
        fontweight="semibold",
        facecolor=TINT_NEUTRAL,
        edgecolor=CHARCOAL,
        text_color=INK,
        zorder=5,
    )

    # Level 3 branches under Multi-mic
    l3_srp_p, _ = draw_auto_box(
        ax,
        3.55,
        4.60,
        _t(lang, "强混响宽带人声\n稳健优先、不怕相干", "Strong Reverb Speech\nRobust, Coherent-Safe"),
        min_w=2.35,
        min_h=0.96,
        fontsize=FS_SAFE,
        facecolor=TINT_GREEN,
        edgecolor=GREEN,
        text_color=INK,
        zorder=5,
    )
    l3_capon_p, _ = draw_auto_box(
        ax,
        6.20,
        4.60,
        _t(lang, "有强旁瓣干扰\n需实时平衡分辨与稳健", "Strong Jammer\nBalanced Real-Time"),
        min_w=2.40,
        min_h=0.96,
        fontsize=FS_SAFE,
        facecolor=TINT_AMBER,
        edgecolor=AMBER,
        text_color=INK,
        zorder=5,
    )
    l3_sub_p, _ = draw_auto_box(
        ax,
        8.65,
        4.60,
        _t(lang, "极近双源超分辨\n（窄带 / 高信噪比）", "Super-Resolution\nClose Sources"),
        min_w=2.15,
        min_h=0.96,
        fontsize=FS_SAFE,
        facecolor=TINT_PURPLE,
        edgecolor=PURPLE,
        text_color=INK,
        zorder=5,
    )

    # Bottom Leaf Row: 5 Algorithms cleanly spaced along x
    leaves_spec = [
        (1.05, _t(lang, "GCC-PHAT\n极速 FFT\n单对时延", "GCC-PHAT\nFast FFT\n1-Pair TDOA"), BLUE, TINT_BLUE),
        (3.05, _t(lang, "SRP-PHAT\n多对投票\n最抗混响", "SRP-PHAT\nMulti-Pair\nReverb-Proof"), GREEN, TINT_GREEN),
        (5.05, _t(lang, "Capon\n自适应零陷\n压强干扰", "Capon\nAdaptive Null\nMutes Jammer"), AMBER, TINT_AMBER),
        (7.05, _t(lang, "MUSIC\n子空间锐峰\n相干需平滑", "MUSIC\nSubspace Peak\nSmooth Coherent"), PURPLE, TINT_PURPLE),
        (9.00, _t(lang, "ESPRIT\n闭式免扫描\n需平移子阵", "ESPRIT\nGrid-Free\nShift-Invariant"), RED, TINT_RED),
    ]
    leaf_patches = []
    for lx, ltxt, ec, fc in leaves_spec:
        lp, _ = draw_auto_box(
            ax,
            lx,
            1.55,
            ltxt,
            min_w=1.72,
            min_h=1.65,
            fontsize=FS_SAFE,
            fontweight="semibold",
            facecolor=fc,
            edgecolor=ec,
            text_color=ec,
            linewidth=1.7,
            zorder=5,
        )
        leaf_patches.append(lp)

    def _bottom_center(p: FancyBboxPatch) -> tuple[float, float]:
        return (p.get_x() + 0.5 * p.get_width(), p.get_y() - 0.04)

    def _top_center(p: FancyBboxPatch) -> tuple[float, float]:
        return (p.get_x() + 0.5 * p.get_width(), p.get_y() + p.get_height() + 0.04)

    def _ortho_connect(p_from: FancyBboxPatch, p_to: FancyBboxPatch, y_elbow: float, col: str = CHARCOAL) -> None:
        x0, y0 = _bottom_center(p_from)
        x1, y1 = _top_center(p_to)
        ax.plot([x0, x0], [y0, y_elbow], color=col, lw=1.45, zorder=4)
        ax.plot([x0, x1], [y_elbow, y_elbow], color=col, lw=1.45, zorder=4)
        _draw_arrow(ax, (x1, y_elbow), (x1, y1), color=col, lw=1.55, zorder=5)

    # Root -> Level 2
    _ortho_connect(root_p, l2_left_p, 7.95, BLUE)
    _ortho_connect(root_p, l2_right_p, 7.95, CHARCOAL)

    # Level 2 -> Level 3 & Leaf 1
    _ortho_connect(l2_left_p, leaf_patches[0], 3.35, BLUE)
    _ortho_connect(l2_right_p, l3_srp_p, 5.75, GREEN)
    _ortho_connect(l2_right_p, l3_capon_p, 5.75, AMBER)
    _ortho_connect(l2_right_p, l3_sub_p, 5.75, PURPLE)

    # Level 3 -> Leaves 2..5
    _ortho_connect(l3_srp_p, leaf_patches[1], 3.35, GREEN)
    _ortho_connect(l3_capon_p, leaf_patches[2], 3.35, AMBER)
    _ortho_connect(l3_sub_p, leaf_patches[3], 3.45, PURPLE)
    _ortho_connect(l3_sub_p, leaf_patches[4], 3.10, RED)

    # Small distinguishing tags on MUSIC vs ESPRIT split
    ax.text(
        7.05,
        2.85,
        _t(lang, "任意几何", "Any array"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=PURPLE,
        bbox=_light_bbox(PURPLE, TINT_PURPLE, pad=0.14),
        zorder=7,
    )
    ax.text(
        9.00,
        2.85,
        _t(lang, "规则子阵", "Shift array"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.14),
        zorder=7,
    )

    return fig


# ===========================================================================
# fig193 (SOUL 3): GCC-PHAT Clock Phasors Whitening Mechanism
# ===========================================================================
def _compute_fig193() -> dict[str, Any]:
    # 10 frequency components from 0.5 kHz to 5.0 kHz
    freqs_10 = np.linspace(500.0, 5000.0, 10)
    # Plain CC amplitudes: first 2 low-freq arrows huge (10), other 8 short (1)
    amps_cc = np.array([10.0, 10.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
    amps_phat = np.ones_like(freqs_10)

    # At small lag offset delta_tau = 0.20 ms:
    # phase_k = 2 * pi * f_k * delta_tau
    dt_demo = 0.00020  # 0.20 ms
    phases_demo = 2.0 * np.pi * freqs_10 * dt_demo

    vecs_cc = (amps_cc / np.max(amps_cc)) * np.exp(1j * phases_demo)
    res_cc = np.sum(amps_cc * np.exp(1j * phases_demo)) / np.sum(amps_cc)

    vecs_phat = amps_phat * np.exp(1j * phases_demo)
    res_phat = np.sum(amps_phat * np.exp(1j * phases_demo)) / np.sum(amps_phat)

    # Bottom numerical curves over lag [-0.8 ms, +0.8 ms]
    tau_ms = np.linspace(-0.80, 0.80, 641)
    tau_s = tau_ms / 1000.0

    # 2-tone explicit numerical contrast: 1 kHz (amp 10) + 4 kHz (amp 1)
    cc_2tone = (10.0 * np.cos(2.0 * np.pi * 1000.0 * tau_s) + 1.0 * np.cos(2.0 * np.pi * 4000.0 * tau_s)) / 11.0
    phat_2tone = 0.5 * (np.cos(2.0 * np.pi * 1000.0 * tau_s) + np.cos(2.0 * np.pi * 4000.0 * tau_s))

    # 10-band contrast
    cc_10 = (amps_cc[:, None] * np.cos(2.0 * np.pi * freqs_10[:, None] * tau_s[None, :])).sum(axis=0) / np.sum(amps_cc)
    phat_10 = np.mean(np.cos(2.0 * np.pi * freqs_10[:, None] * tau_s[None, :]), axis=0)

    return {
        "vecs_cc": vecs_cc,
        "res_cc": complex(res_cc),
        "vecs_phat": vecs_phat,
        "res_phat": complex(res_phat),
        "tau_ms": tau_ms,
        "cc_2tone": cc_2tone,
        "phat_2tone": phat_2tone,
        "cc_10": cc_10,
        "phat_10": phat_10,
    }


def build_fig193(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig193()

    fig = plt.figure(figsize=(8.8, 5.65), dpi=150)
    gs = GridSpec(2, 2, figure=fig, height_ratios=[1.12, 1.0], hspace=0.58, wspace=0.26)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.83, bottom=0.10)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "GCC-PHAT “时钟指针”白化削峰机制：消除低频绑架，偏一点即相消",
            "GCC-PHAT Clock-Phasor Whitening: Equal Arrows Cancel Fast Off-Peak",
        ),
        fontsize=FS_SUP,
        y=0.965,
    )

    # (a) Plain CC dial at delta_tau = 0.20 ms (2 giant low-freq arrows hijack the sum!)
    ax0 = fig.add_subplot(gs[0, 0])
    vecs_cc_list = []
    for i, v in enumerate(d["vecs_cc"]):
        col = RED if i < 2 else MUTED
        ls = "-" if i < 2 else "--"
        vecs_cc_list.append((complex(v), col, ls, ""))
    _draw_phasor_dial(
        ax0,
        vecs_cc_list,
        resultant=d["res_cc"],
        resultant_label=_t(
            lang,
            f"合矢量模长 {abs(d['res_cc']) * 100:.0f}%（实部 {d['res_cc'].real * 100:.1f}%）",
            f"|Sum| = {abs(d['res_cc']) * 100:.0f}% (Re = {d['res_cc'].real * 100:.1f}%)",
        ),
        resultant_color=RED,
        radius=1.08,
        show_unit_circle=True,
    )
    ax0.set_xlim(-2.05, 1.55)
    ax0.set_ylim(-1.46, 1.38)
    ax0.text(
        -1.98,
        1.04,
        _t(lang, "2 根低频巨箭\n绑架总和", "2 huge low-f\narrows hijack"),
        ha="left",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.16),
        zorder=8,
    )
    ax0.set_title(_t(lang, "(a) 普通 CC（偏离 $\\Delta\\tau=0.2\\,\\mathrm{ms}$）", "(a) Plain CC ($\\Delta\\tau=0.2\\,\\mathrm{ms}$ off)"), fontsize=FS_SUBTITLE, pad=6)

    # (b) PHAT dial at delta_tau = 0.20 ms (10 equal arrows fan out and cancel!)
    ax1 = fig.add_subplot(gs[0, 1])
    vecs_phat_list = [(complex(v), BLUE, "-", "") for v in d["vecs_phat"]]
    _draw_phasor_dial(
        ax1,
        vecs_phat_list,
        resultant=d["res_phat"],
        resultant_label=_t(
            lang,
            f"偏 0.2 ms 扇形相消仅剩 {abs(d['res_phat']) * 100:.0f}%（细针）",
            f"At 0.2 ms: fan cancels to {abs(d['res_phat']) * 100:.0f}% (needle)",
        ),
        resultant_color=GREEN,
        radius=1.08,
        show_unit_circle=True,
    )
    ax1.set_xlim(-2.05, 1.55)
    ax1.set_ylim(-1.46, 1.38)
    ax1.text(
        -1.98,
        1.04,
        _t(lang, "10 根等长箭\n均匀散开互抵", "10 equal arrows\nfan out & cancel"),
        ha="left",
        va="center",
        fontsize=FS_SAFE,
        color=BLUE,
        bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.16),
        zorder=8,
    )
    ax1.set_title(_t(lang, "(b) PHAT 白化（偏离 $\\Delta\\tau=0.2\\,\\mathrm{ms}$）", "(b) PHAT Whitened ($\\Delta\\tau=0.2\\,\\mathrm{ms}$ off)"), fontsize=FS_SUBTITLE, pad=6)

    # (c) Bottom-left: Exact 1 kHz(10) + 4 kHz(1) numerical contrast
    ax2 = fig.add_subplot(gs[1, 0])
    _clean_ax(ax2)
    ax2.plot(d["tau_ms"], d["cc_2tone"], color=RED, lw=2.0, ls="--", label=_t(lang, "普通 CC (10:1)", "Plain CC (10:1)"))
    ax2.plot(d["tau_ms"], d["phat_2tone"], color=GREEN, lw=2.2, label=_t(lang, "PHAT 白化 (1:1)", "PHAT (1:1)"))
    ax2.axhline(0.5, color=MUTED, lw=0.9, ls=":")
    ax2.set_xlim(-0.55, 0.55)
    ax2.set_ylim(-1.15, 1.18)
    ax2.set_xlabel(_t(lang, "时延偏差 $\\Delta\\tau$ (ms)", "Lag error $\\Delta\\tau$ (ms)"), fontsize=FS_LABEL)
    ax2.set_ylabel(_t(lang, "归一化相关峰", "Norm. Corr."), fontsize=FS_LABEL)
    ax2.set_title(_t(lang, "(c) 双频算例：1 kHz(10) + 4 kHz(1)", "(c) 2-Tone: 1 kHz(10) + 4 kHz(1)"), fontsize=FS_SUBTITLE)
    place_top_legend(ax2, ncol=2, fontsize=FS_SAFE)

    # (d) Bottom-right: 10-band broadband needle vs loaf
    ax3 = fig.add_subplot(gs[1, 1])
    _clean_ax(ax3)
    ax3.plot(d["tau_ms"], d["cc_10"], color=RED, lw=2.0, ls="--", label=_t(lang, "普通 CC（宽馒头）", "Plain CC (loaf)"))
    ax3.plot(d["tau_ms"], d["phat_10"], color=GREEN, lw=2.2, label=_t(lang, "PHAT（10 频细针）", "PHAT (needle)"))
    ax3.axvline(0.20, color=AMBER, lw=1.2, ls=":")
    ax3.set_xlim(-0.55, 0.55)
    ax3.set_ylim(-0.45, 1.18)
    ax3.set_xlabel(_t(lang, "时延偏差 $\\Delta\\tau$ (ms)", "Lag error $\\Delta\\tau$ (ms)"), fontsize=FS_LABEL)
    ax3.set_title(_t(lang, "(d) 10 频宽带：白化把馒头削成细针", "(d) 10-Band: Loaf Sharpened to Needle"), fontsize=FS_SUBTITLE)
    place_top_legend(ax3, ncol=2, fontsize=FS_SAFE)

    return fig


# ===========================================================================
# fig194: Bartlett vs Capon ("Scan While Muting the Jammer") Spatial Spectrum
# ===========================================================================
def _compute_fig194() -> dict[str, Any]:
    m_cnt = 8
    m_idx = np.arange(m_cnt)
    theta = np.linspace(-60.0, 60.0, 1201)
    deg_target = -10.0
    deg_jam = 15.0

    def steer(deg: float | np.ndarray) -> np.ndarray:
        if np.ndim(deg) == 0:
            return np.exp(-1j * np.pi * m_idx * math.sin(math.radians(float(deg))))
        return np.exp(-1j * np.pi * m_idx[:, None] * np.sin(np.deg2rad(deg))[None, :])

    a_t = steer(deg_target)
    a_j = steer(deg_jam)
    # Weak target (0 dB), strong jammer (+15 dB => power = 31.62), sensor noise 0.35
    # keeps deep Capon null cleanly visible around -42 dB inside the plot window
    R = 1.0 * np.outer(a_t, a_t.conj()) + 31.62 * np.outer(a_j, a_j.conj()) + 0.35 * np.eye(m_cnt)
    R_inv = np.linalg.inv(R)
    A_grid = steer(theta)

    # Bartlett spectrum: (a^H R a) / M^2
    p_bart = np.real(np.sum(A_grid.conj() * (R @ A_grid), axis=0)) / (m_cnt**2)
    p_bart_db = 10.0 * np.log10(np.maximum(p_bart / np.max(p_bart), 1e-6))

    # Capon spectrum: 1 / (a^H R^{-1} a)
    p_capon = 1.0 / np.maximum(np.real(np.sum(A_grid.conj() * (R_inv @ A_grid), axis=0)), 1e-12)
    p_capon_db = 10.0 * np.log10(np.maximum(p_capon / np.max(p_capon), 1e-6))

    # Instantaneous beampatterns when scanning at target = -10 deg
    w_bart = a_t / m_cnt
    u_cap = R_inv @ a_t
    w_cap = u_cap / (a_t.conj() @ u_cap)
    bp_bart_db = 20.0 * np.log10(np.maximum(np.abs(w_bart.conj() @ A_grid), 1e-4))
    bp_cap_db = 20.0 * np.log10(np.maximum(np.abs(w_cap.conj() @ A_grid), 1e-4))
    cap_at_jam = float(bp_cap_db[np.argmin(np.abs(theta - deg_jam))])

    return {
        "theta": theta,
        "deg_target": deg_target,
        "deg_jam": deg_jam,
        "p_bart_db": p_bart_db,
        "p_capon_db": p_capon_db,
        "bp_bart_db": bp_bart_db,
        "bp_cap_db": bp_cap_db,
        "cap_at_jam": cap_at_jam,
    }


def build_fig194(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig194()

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.8, 4.65), dpi=150)
    fig.subplots_adjust(left=0.085, right=0.97, top=0.71, bottom=0.14, wspace=0.26)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "Bartlett vs Capon：为什么 Capon 能“边扫边捂住干扰嘴”",
            "Bartlett vs Capon: Adaptive Scanning That Mutes the Jammer",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) Spatial spectrum comparison
    _clean_ax(ax0)
    ax0.axvline(d["deg_target"], color=GREEN, lw=1.2, ls=":")
    ax0.axvline(d["deg_jam"], color=RED, lw=1.2, ls=":")
    ax0.plot(d["theta"], d["p_bart_db"], color=MUTED, lw=2.0, ls="--", label=_t(lang, "Bartlett（固定波束）", "Bartlett (fixed)"))
    ax0.plot(d["theta"], d["p_capon_db"], color=BLUE, lw=2.2, label=_t(lang, "Capon（自适应谱）", "Capon (adaptive)"))
    ax0.set_xlim(-55.0, 55.0)
    ax0.set_ylim(-36.0, 4.0)
    ax0.set_xlabel(_t(lang, "扫描角度 $\\theta$ (度)", "Scan angle $\\theta$ (deg)"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "归一化空间谱 (dB)", "Norm. Spectrum (dB)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 空间谱：弱目标 −10° vs 强干扰 +15°", "(a) Spectrum: Weak −10° vs Strong +15°"), fontsize=FS_SUBTITLE)
    place_top_legend(ax0, ncol=2, fontsize=FS_SAFE)

    add_callout_box(
        ax0,
        _t(lang, "Capon 清晰捞出\n−10° 弱目标", "Capon resolves\nweak −10° peak"),
        xy=(-10.0, -14.5),
        xytext=(-35.0, -5.0),
        color=BLUE,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.14,
    )
    ax0.text(
        18.0,
        -29.5,
        _t(lang, "Bartlett 旁瓣\n吞掉弱目标", "Bartlett sidelobe\nburies target"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=MUTED,
        bbox=_light_bbox(BORDER, TINT_NEUTRAL, pad=0.18),
    )

    # (b) Beampattern when aimed at -10 deg
    _clean_ax(ax1)
    ax1.axvline(d["deg_target"], color=GREEN, lw=1.2, ls=":")
    ax1.axvline(d["deg_jam"], color=RED, lw=1.2, ls=":")
    ax1.plot(d["theta"], d["bp_bart_db"], color=MUTED, lw=1.9, ls="--", label=_t(lang, "Bartlett 波束", "Bartlett beam"))
    ax1.plot(d["theta"], d["bp_cap_db"], color=GREEN, lw=2.3, label=_t(lang, "Capon 扫描波束", "Capon beam"))
    ax1.plot(d["deg_jam"], d["cap_at_jam"], marker="o", ms=7.0, color=RED, zorder=6)
    ax1.set_xlim(-55.0, 55.0)
    ax1.set_ylim(-82.0, 6.0)
    ax1.set_xlabel(_t(lang, "入射角 $\\theta$ (度)", "Arrival angle $\\theta$ (deg)"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "瞄准 −10° 时增益 (dB)", "Beam Gain at −10° (dB)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 瞄准 −10° 时顺手掐死 +15°", "(b) Under the Hood: Null on +15°"), fontsize=FS_SUBTITLE)
    place_top_legend(ax1, ncol=2, fontsize=FS_SAFE)

    add_callout_box(
        ax1,
        _t(lang, f"在干扰 +15° 砸出\n{d['cap_at_jam']:.1f} dB 深零陷", f"Carves {d['cap_at_jam']:.1f} dB\nnull at +15° jammer"),
        xy=(d["deg_jam"], d["cap_at_jam"]),
        xytext=(34.0, -56.0),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.12,
    )

    return fig


# ===========================================================================
# fig195 (SOUL 4): MUSIC Spatial Smoothing — "Two Faces Expose the Merged Monster"
# ===========================================================================
def _compute_fig195() -> dict[str, Any]:
    # Exact 4-mic coherent sources at -30 deg and +30 deg (half-wavelength ULA):
    # a(-30) = [1, +j, -1, -j], a(+30) = [1, -j, -1, +j]
    # Sum = [2, 0, -2, 0] -> rank-1 frozen stick!
    m_cnt = 4
    theta = np.linspace(-75.0, 75.0, 751)
    true_doas = (-30.0, 30.0)

    def steer(m_n: int, deg: float | np.ndarray) -> np.ndarray:
        idx = np.arange(m_n)
        if np.ndim(deg) == 0:
            return np.exp(-1j * np.pi * idx * math.sin(math.radians(float(deg))))
        return np.exp(-1j * np.pi * idx[:, None] * np.sin(np.deg2rad(deg))[None, :])

    # Coherent sum vector v = a(-30) + a(+30) = [2, 0, -2, 0]
    v_monster = np.real(steer(4, -30.0) + steer(4, 30.0))  # [2, 0, -2, 0]
    u1 = v_monster[:3]   # [2, 0, -2]
    u2 = v_monster[1:4]  # [0, -2, 0]
    inner_prod = float(np.dot(u1, u2))  # 0.0 (exact 90 deg!)

    # Exact coherent covariance R = v v^H + sigma^2 I
    R = np.outer(v_monster, v_monster.conj()) + 0.01 * np.eye(m_cnt)
    # Unsmoothed 4-mic MUSIC assuming K=2 sources
    _, ev_raw = np.linalg.eigh(R)
    En_raw = ev_raw[:, : m_cnt - 2]
    A4 = steer(4, theta)
    den_raw = np.real(np.sum(A4.conj() * ((En_raw @ En_raw.conj().T) @ A4), axis=0))
    sp_raw = 1.0 / np.maximum(den_raw, 1e-12)
    sp_raw_db = 10.0 * np.log10(sp_raw / np.max(sp_raw))

    # Forward spatial smoothing: P=3, L=2 -> Rm = 0.5 * (R[:3,:3] + R[1:4,1:4])
    Rm = 0.5 * (R[:3, :3] + R[1:4, 1:4])
    _, ev_fss = np.linalg.eigh(Rm)
    En_fss = ev_fss[:, : 3 - 2]  # P - K = 1 noise eigenvector
    A3 = steer(3, theta)
    den_fss = np.real(np.sum(A3.conj() * ((En_fss @ En_fss.conj().T) @ A3), axis=0))
    # Add small realistic finite-snapshot regularization floor (1e-3) so the classic MUSIC skirt is smoothly visible
    sp_fss = 1.0 / (den_fss + 1.2e-3)
    sp_fss_db = 10.0 * np.log10(sp_fss / np.max(sp_fss))

    return {
        "v_monster": v_monster,
        "u1": u1,
        "u2": u2,
        "inner_prod": inner_prod,
        "theta": theta,
        "true_doas": true_doas,
        "sp_raw_db": sp_raw_db,
        "sp_fss_db": sp_fss_db,
    }


def build_fig195(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig195()

    fig = plt.figure(figsize=(8.8, 4.80), dpi=150)
    gs = GridSpec(1, 3, figure=fig, width_ratios=[1.02, 1.08, 1.32], wspace=0.26)
    fig.subplots_adjust(left=0.04, right=0.98, top=0.70, bottom=0.13)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "空间平滑“两张脸拆穿合体怪兽”：秩 1 死棍如何撑回二维地板",
            "Spatial Smoothing: Two Subarrays Unmask the Rank-1 Coherent Monster",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) 4-mic rank-1 frozen stick [2, 0, -2, 0]
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.set_xlim(0.0, 4.6)
    ax0.set_ylim(-0.4, 5.2)
    ax0.axis("off")
    ax0.set_title(_t(lang, "(a) 4 麦合体：锁成秩 1 死棍", "(a) 4-Mic Merged: Rank-1 Stick"), fontsize=FS_SUBTITLE, pad=10)

    # Show 4 mic cells [2, 0, -2, 0] with subarray brackets
    vals = [2, 0, -2, 0]
    xs = [0.75, 1.75, 2.75, 3.75]
    for i, (xv, val) in enumerate(zip(xs, vals)):
        col = RED if val != 0 else MUTED
        fc = TINT_RED if val != 0 else TINT_NEUTRAL
        draw_auto_box(
            ax0,
            xv,
            3.35,
            f"{val:+d}" if val != 0 else "0",
            min_w=0.76,
            min_h=0.76,
            fontsize=FS_LABEL,
            fontweight="semibold",
            facecolor=fc,
            edgecolor=col,
            text_color=col,
            linewidth=1.5,
            zorder=5,
        )
        ax0.text(xv, 4.18, f"M{i + 1}", ha="center", va="center", fontsize=FS_SAFE, color=MUTED)

    # Subarray 1 bracket (M1..M3) and Subarray 2 bracket (M2..M4)
    ax0.plot([0.38, 3.12], [2.52, 2.52], color=BLUE, lw=2.2)
    ax0.plot([0.38, 0.38], [2.52, 2.76], color=BLUE, lw=2.2)
    ax0.plot([3.12, 3.12], [2.52, 2.76], color=BLUE, lw=2.2)
    ax0.text(1.75, 2.08, _t(lang, "前 3 麦 $\\mathbf{u}_1=[2,0,-2]^\\top$", "Sub 1: $[2,0,-2]^\\top$"), ha="center", va="center", fontsize=FS_SAFE, color=BLUE, fontweight="semibold")

    ax0.plot([1.38, 4.12], [1.32, 1.32], color=GREEN, lw=2.2)
    ax0.plot([1.38, 1.38], [1.32, 1.56], color=GREEN, lw=2.2)
    ax0.plot([4.12, 4.12], [1.32, 1.56], color=GREEN, lw=2.2)
    ax0.text(2.75, 0.88, _t(lang, "后 3 麦 $\\mathbf{u}_2=[0,-2,0]^\\top$", "Sub 2: $[0,-2,0]^\\top$"), ha="center", va="center", fontsize=FS_SAFE, color=GREEN, fontweight="semibold")

    ax0.text(
        2.30,
        0.02,
        _t(lang, "合体矢量 $[2,0,-2,0]^\\top$ 仅秩 1", "Single vector $[2,0,-2,0]^\\top$ (Rank 1)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        color=RED,
        bbox=_light_bbox(RED, TINT_RED, pad=0.20),
    )

    # (b) Two orthogonal subarray vectors spanning a 2D signal floor
    ax1 = fig.add_subplot(gs[0, 1])
    ax1.set_aspect("equal", adjustable="box")
    ax1.set_xlim(-1.45, 1.65)
    ax1.set_ylim(-1.45, 1.55)
    ax1.axis("off")
    ax1.set_title(_t(lang, "(b) 两张脸正交：撑回二维地板", "(b) Orthogonal: Rank-2 Floor"), fontsize=FS_SUBTITLE, pad=10)

    # 2D spanned parallelogram floor
    floor = Polygon([(-0.95, -0.55), (1.25, -0.55), (1.05, 1.05), (-1.15, 1.05)], closed=True, facecolor=TINT_GREEN, edgecolor=GREEN, lw=1.2, ls="--", alpha=0.65, zorder=1)
    ax1.add_patch(floor)

    # Orthogonal axes u1 (right) and u2 (up) from (-0.65, -0.30)
    ox, oy = -0.65, -0.30
    _draw_arrow(ax1, (ox, oy), (ox + 1.45, oy), color=BLUE, lw=2.8, mutation_scale=15, zorder=5)
    _draw_arrow(ax1, (ox, oy), (ox, oy + 1.18), color=GREEN, lw=2.8, mutation_scale=15, zorder=5)
    # Right-angle square marker
    ax1.plot([ox + 0.22, ox + 0.22, ox], [oy, oy + 0.22, oy + 0.22], color=CHARCOAL, lw=1.3, zorder=5)

    ax1.text(ox + 0.92, oy - 0.34, "$\\mathbf{u}_1 = [2,0,-2]^\\top$", ha="center", va="center", fontsize=FS_SAFE, color=BLUE, fontweight="semibold", bbox=_light_bbox(BLUE, TINT_BLUE, pad=0.16), zorder=7)
    ax1.text(ox + 0.98, oy + 0.80, "$\\mathbf{u}_2 = [0,-2,0]^\\top$", ha="center", va="center", fontsize=FS_SAFE, color=GREEN, fontweight="semibold", bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.16), zorder=7)
    ax1.text(
        0.10,
        -1.20,
        _t(lang, "$\\mathbf{u}_1^\\top \\mathbf{u}_2 = 0$（垂直 90°，秩 1 → 秩 2）", "$\\mathbf{u}_1^\\top \\mathbf{u}_2 = 0$ (90° apart, Rank 1 $\\rightarrow$ 2)"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.20),
        zorder=7,
    )

    # (c) Real MUSIC spectrum before vs after spatial smoothing
    ax2 = fig.add_subplot(gs[0, 2])
    _clean_ax(ax2)
    ax2.axvline(-30.0, color=MUTED, lw=1.1, ls=":")
    ax2.axvline(30.0, color=MUTED, lw=1.1, ls=":")
    ax2.plot(d["theta"], d["sp_raw_db"], color=RED, lw=1.9, ls="--", label=_t(lang, "未平滑（秩 1 崩盘）", "Raw (Rank-1 fail)"))
    ax2.plot(d["theta"], d["sp_fss_db"], color=GREEN, lw=2.3, label=_t(lang, "空间平滑（双峰复活）", "Smoothed (Revived)"))
    ax2.set_xlim(-70.0, 70.0)
    ax2.set_xticks([-60, -30, 0, 30, 60])
    ax2.set_ylim(-38.0, 4.5)
    ax2.set_xlabel(_t(lang, "扫描角度 $\\theta$ (度)", "Scan angle $\\theta$ (deg)"), fontsize=FS_LABEL)
    ax2.set_ylabel(_t(lang, "MUSIC 伪谱 (dB)", "MUSIC Spectrum (dB)"), fontsize=FS_LABEL)
    ax2.set_title(_t(lang, "(c) MUSIC 谱：±30° 双峰复活", "(c) MUSIC: ±30° Peaks Revived"), fontsize=FS_SUBTITLE)
    place_top_legend(ax2, ncol=1, fontsize=FS_SAFE)

    return fig


# ===========================================================================
# fig196: DSB Time-Domain Alignment vs Frequency-Domain "Clock Dial" Phase Zeroing
# ===========================================================================
def _compute_fig196() -> dict[str, Any]:
    t_ms = np.linspace(0.0, 3.0, 360)
    f_hz = 1000.0
    # 4 channels delayed by 0, 1/6, 2/6, 3/6 cycles => phases 0, -60, -120, -180 deg
    lags_deg = np.array([0.0, -60.0, -120.0, -180.0])
    waves_raw = [np.cos(2.0 * np.pi * f_hz * (t_ms / 1000.0) + math.radians(p)) for p in lags_deg]
    waves_aligned = [np.cos(2.0 * np.pi * f_hz * (t_ms / 1000.0)) for _ in lags_deg]
    phasors_raw = [np.exp(1j * math.radians(p)) for p in lags_deg]
    phasors_aligned = [1.0 + 0.0j for _ in lags_deg]
    return {
        "t_ms": t_ms,
        "lags_deg": lags_deg,
        "waves_raw": waves_raw,
        "waves_aligned": waves_aligned,
        "phasors_raw": phasors_raw,
        "phasors_aligned": phasors_aligned,
    }


def build_fig196(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig196()

    fig = plt.figure(figsize=(8.8, 4.75), dpi=150)
    gs = GridSpec(2, 2, figure=fig, width_ratios=[1.25, 1.0], hspace=0.42, wspace=0.26)
    fig.subplots_adjust(left=0.07, right=0.97, top=0.84, bottom=0.11)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "延迟求和波束（DSB）双重视角：时域“拉齐波峰” = 频域“拨正表针”",
            "Delay-and-Sum (DSB): Time-Domain Peak Alignment = Freq-Domain Dial Zeroing",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    cols = [BLUE, GREEN, AMBER, PURPLE]

    # Top-left: Raw staggered time waves
    ax00 = fig.add_subplot(gs[0, 0])
    _clean_ax(ax00)
    y_offs = [(3 - i) * 2.4 for i in range(4)]
    for i in range(4):
        off = y_offs[i]
        ax00.plot(d["t_ms"], d["waves_raw"][i] * 0.72 + off, color=cols[i], lw=1.6)
        pk_t = -d["lags_deg"][i] / 360.0
        ax00.plot(pk_t, off + 0.72, marker="o", ms=5.0, color=RED, zorder=6)
    ax00.set_xlim(0.0, 3.0)
    ax00.set_ylim(-1.1, 8.6)
    ax00.set_yticks(y_offs)
    ax00.set_yticklabels([f"M{i + 1}" for i in range(4)], fontsize=FS_SAFE)
    ax00.set_title(_t(lang, "(a) 对齐前（时域）：4 路波峰错开", "(a) Before (Time): Staggered Peaks"), fontsize=FS_SUBTITLE)

    # Bottom-left: Aligned time waves
    ax10 = fig.add_subplot(gs[1, 0])
    _clean_ax(ax10)
    ax10.axvline(1.0, color=GREEN, lw=1.4, ls="--", zorder=2)
    for i in range(4):
        off = y_offs[i]
        ax10.plot(d["t_ms"], d["waves_aligned"][i] * 0.72 + off, color=cols[i], lw=1.6)
        ax10.plot(1.0, off + 0.72, marker="o", ms=5.2, color=GREEN, zorder=6)
    ax10.set_xlim(0.0, 3.0)
    ax10.set_ylim(-1.1, 8.6)
    ax10.set_yticks(y_offs)
    ax10.set_yticklabels([f"M{i + 1}" for i in range(4)], fontsize=FS_SAFE)
    ax10.set_xlabel(_t(lang, "时间 (ms)", "Time (ms)"), fontsize=FS_LABEL)
    ax10.set_title(_t(lang, "(c) 对齐后（时域）：延迟线拉齐", "(c) After (Time): Peaks Locked"), fontsize=FS_SUBTITLE)

    # Top-right: Raw frequency-domain scattered phasors
    ax01 = fig.add_subplot(gs[0, 1])
    _draw_phasor_dial(
        ax01,
        [(v, cols[i], "-", "") for i, v in enumerate(d["phasors_raw"])],
        resultant=sum(d["phasors_raw"]) / 4.0,
        resultant_label=_t(lang, "指针散开：直接相加严重互抵", "Scattered dials cancel out"),
        radius=1.08,
    )
    ax01.set_title(_t(lang, "(b) 对齐前（频域）：表针散开", "(b) Before (Freq): Scattered"), fontsize=FS_SUBTITLE, pad=6)

    # Bottom-right: Aligned frequency-domain phasors rotated to 0 deg
    ax11 = fig.add_subplot(gs[1, 1])
    _draw_phasor_dial(
        ax11,
        [],
        resultant=None,
        radius=1.08,
    )
    # 4 stacked segments along +Re axis showing coherent 4x sum (normalized to 1.0)
    for i in range(4):
        _draw_arrow(ax11, (0.25 * i, 0.0), (0.25 * (i + 1), 0.0), color=cols[i], lw=2.8, mutation_scale=12, zorder=6)
    ax11.text(
        0.0,
        -1.26,
        _t(lang, "乘 $\\mathrm{e}^{+\\mathrm{j}m\\Delta\\phi}$ 拨回 0° → 满格 4× 叠加", "Multiply $\\mathrm{e}^{+\\mathrm{j}m\\Delta\\phi}$ $\\rightarrow$ Full 4x Sum"),
        ha="center",
        va="center",
        fontsize=FS_SAFE,
        fontweight="semibold",
        color=GREEN,
        bbox=_light_bbox(GREEN, TINT_GREEN, pad=0.20),
        zorder=8,
    )
    ax11.set_title(_t(lang, "(d) 对齐后（频域）：拨回 3 点方向", "(d) After (Freq): Zeroed to 3 O'Clock"), fontsize=FS_SUBTITLE, pad=6)

    return fig


# ===========================================================================
# fig197 (SOUL 5): MVDR vs MPDR 3-deg Mismatch Self-Cancellation (-23.25 dB!)
# ===========================================================================
def _compute_fig197() -> dict[str, Any]:
    # Exact Toy 06 & Ch.05 §5.3.2 physics:
    # 2-mic half-wavelength ULA, nominal steer 0 deg, true speaker at +3 deg, SNR = 30 dB (phi_s = 1000)
    mismatch_deg = 3.0
    phi_s = 1000.0
    theta = np.linspace(-15.0, 15.0, 601)

    def steer(deg: float | np.ndarray) -> np.ndarray:
        if np.ndim(deg) == 0:
            return np.array([1.0, np.exp(1j * np.pi * math.sin(math.radians(float(deg))))], dtype=complex)
        return np.vstack([np.ones_like(deg), np.exp(1j * np.pi * np.sin(np.deg2rad(deg)))])

    a_nom = steer(0.0)
    a_true = steer(mismatch_deg)
    A_grid = steer(theta)
    Rnn = np.eye(2, dtype=complex)
    Rxx = phi_s * np.outer(a_true, a_true.conj()) + Rnn

    def solve_w(R: np.ndarray, loading: float = 0.0) -> np.ndarray:
        u = np.linalg.solve(R + loading * np.eye(2, dtype=complex), a_nom)
        return u / (a_nom.conj() @ u)

    w_mvdr = solve_w(Rnn, loading=0.0)
    w_mpdr = solve_w(Rxx, loading=0.0)
    w_load = solve_w(Rxx, loading=100.0)

    def bp_db(w: np.ndarray) -> np.ndarray:
        return 20.0 * np.log10(np.maximum(np.abs(w.conj() @ A_grid), 1e-4))

    db_mvdr = bp_db(w_mvdr)
    db_mpdr = bp_db(w_mpdr)
    db_load = bp_db(w_load)

    val_mvdr = float(20.0 * np.log10(abs(complex(w_mvdr.conj() @ a_true))))
    val_mpdr = float(20.0 * np.log10(abs(complex(w_mpdr.conj() @ a_true))))
    val_load = float(20.0 * np.log10(abs(complex(w_load.conj() @ a_true))))

    return {
        "theta": theta,
        "mismatch_deg": mismatch_deg,
        "db_mvdr": db_mvdr,
        "db_mpdr": db_mpdr,
        "db_load": db_load,
        "val_mvdr": val_mvdr,
        "val_mpdr": val_mpdr,
        "val_load": val_load,
    }


def build_fig197(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig197()

    fig, ax = plt.subplots(figsize=(8.8, 4.95), dpi=150)
    fig.subplots_adjust(left=0.095, right=0.97, top=0.72, bottom=0.13)
    _clean_ax(ax)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "MVDR vs MPDR 仅偏 $3^\\circ$ 冰火对照：30 dB 含目标自消与对角加载救场",
            "MVDR vs MPDR Under $3^\\circ$ Mismatch: −23.25 dB Self-Null & Loading Rescue",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    ax.axvline(0.0, color=CHARCOAL, lw=1.2, ls=":", zorder=2)
    ax.axvline(3.0, color=RED, lw=1.3, ls="--", zorder=2)
    ax.axvspan(0.0, 3.0, color=TINT_RED, alpha=0.40, zorder=0)

    ax.plot(d["theta"], d["db_mvdr"], color=BLUE, lw=2.3, label=_t(lang, f"纯噪 MVDR（+3° 仅 {d['val_mvdr']:.2f} dB）", f"Noise-only MVDR ({d['val_mvdr']:.2f} dB at +3°)"))
    ax.plot(d["theta"], d["db_mpdr"], color=RED, lw=2.5, label=_t(lang, f"30 dB 含目标 MPDR（+3° 暴跌 {d['val_mpdr']:.2f} dB）", f"30 dB MPDR ({d['val_mpdr']:.2f} dB bayonet!)"))
    ax.plot(d["theta"], d["db_load"], color=GREEN, lw=2.2, ls="--", label=_t(lang, f"MPDR + 对角加载 $\\varepsilon=100$（拉回 {d['val_load']:.2f} dB）", f"MPDR + Loading $\\varepsilon=100$ ({d['val_load']:.2f} dB)"))

    # Highlight exact +3 deg points
    ax.plot(3.0, d["val_mvdr"], marker="o", ms=6.8, color=BLUE, zorder=6)
    ax.plot(3.0, d["val_load"], marker="s", ms=6.5, color=GREEN, zorder=6)
    ax.plot(3.0, d["val_mpdr"], marker="D", ms=7.8, color=RED, zorder=7)
    ax.plot(0.0, 0.0, marker="o", ms=6.0, color=CHARCOAL, zorder=6)

    ax.set_xlim(-15.0, 15.0)
    ax.set_xticks([-15, -10, -5, 0, 3, 5, 10, 15])
    ax.set_ylim(-29.0, 5.5)
    ax.set_xlabel(_t(lang, "入射角 $\\theta$ (度)（名义瞄准 $0^\\circ$，真说话人 $+3^\\circ$）", "Arrival angle $\\theta$ (deg) (Nominal $0^\\circ$, True Talker $+3^\\circ$)"), fontsize=FS_LABEL)
    ax.set_ylabel(_t(lang, "波束响应增益 (dB)", "Beampattern Gain (dB)"), fontsize=FS_LABEL)
    place_top_legend(ax, ncol=1, fontsize=FS_SAFE)

    # Callout 1: Nominal 0 deg constraint pinned at 0 dB
    add_callout_box(
        ax,
        _t(lang, "名义方向 0° 被强钉在 0 dB\n$\\mathbf{w}^H\\mathbf{a}(0^\\circ)=1$", "Nominal 0° pinned at 0 dB\n$\\mathbf{w}^H\\mathbf{a}(0^\\circ)=1$"),
        xy=(0.0, 0.0),
        xytext=(-9.2, -9.5),
        color=CHARCOAL,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.14,
    )

    # Callout 2: Bayonet -23.25 dB pit at +3 deg
    add_callout_box(
        ax,
        _t(lang, f"刺刀深坑：{d['val_mpdr']:.2f} dB！\nMPDR 误把真说话人当强干扰杀掉", f"Bayonet pit: {d['val_mpdr']:.2f} dB!\nMPDR mistakes speaker for jammer"),
        xy=(3.0, d["val_mpdr"]),
        xytext=(9.4, -23.0),
        color=RED,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.10,
    )

    # Callout 3: Diagonal loading rescue (shifted below green dashed curve with opaque alpha=0.98)
    ann_load = add_callout_box(
        ax,
        _t(lang, f"对角加载救场：{d['val_load']:.2f} dB\n（牺牲少许抑噪换回稳健）", f"Loading rescue: {d['val_load']:.2f} dB\n(safe against steering drift)"),
        xy=(3.0, d["val_load"]),
        xytext=(10.0, -13.2),
        color=GREEN,
        ha="center",
        fontsize=FS_SAFE,
        rad=0.16,
    )
    if ann_load.get_bbox_patch() is not None:
        ann_load.get_bbox_patch().set_alpha(0.98)

    return fig


# ===========================================================================
# fig198: WNG vs DI Seesaw Trade-off (DSB -> Loaded MVDR -> Superdirective Explosion)
# ===========================================================================
def _compute_fig198() -> dict[str, Any]:
    # 4-mic compact endfire ULA: d = 2 cm, f = 1000 Hz, steered to endfire (theta = 90 deg)
    m_cnt = 4
    d_m = 0.02
    f_hz = 1000.0
    m_idx = np.arange(m_cnt)
    kd = 2.0 * np.pi * f_hz * d_m / C_SOUND

    # Steering vector along endfire (cos(0) = 1 => phase = -j * kd * m)
    a = np.exp(-1j * kd * m_idx)
    # 3D isotropic diffuse noise coherence matrix: Gamma_{pq} = sinc(2 * f * d * |p-q| / c)
    dist_idx = np.abs(m_idx[:, None] - m_idx[None, :])
    Gamma = np.sinc(2.0 * f_hz * d_m * dist_idx / C_SOUND)

    alphas = np.geomspace(1e-6, 1e2, 220)
    wng_db = np.zeros_like(alphas)
    di_db = np.zeros_like(alphas)

    for i, alpha in enumerate(alphas):
        R_load = Gamma + alpha * np.eye(m_cnt)
        u = np.linalg.solve(R_load, a)
        w = u / (a.conj() @ u)
        w_norm2 = float(np.real(w.conj() @ w))
        w_gam_w = float(np.real(w.conj() @ Gamma @ w))
        wng_db[i] = 10.0 * np.log10(1.0 / max(w_norm2, 1e-15))
        di_db[i] = 10.0 * np.log10(1.0 / max(w_gam_w, 1e-15))

    # Pick 3 landmark operating points:
    # 1. Superdirective (alpha ~ 1e-5)
    idx_sup = int(np.argmin(np.abs(alphas - 1e-5)))
    # 2. Sweet-spot loaded MVDR (alpha ~ 2e-2)
    idx_sweet = int(np.argmin(np.abs(alphas - 2e-2)))
    # 3. DSB limit (alpha = 1e2)
    idx_dsb = len(alphas) - 1

    return {
        "alphas": alphas,
        "wng_db": wng_db,
        "di_db": di_db,
        "idx_sup": idx_sup,
        "idx_sweet": idx_sweet,
        "idx_dsb": idx_dsb,
    }


def build_fig198(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig198()

    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(8.8, 4.65), dpi=150)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.70, bottom=0.14, wspace=0.28)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "白噪声增益（WNG）与指向性指数（DI）“跷跷板”权衡（4 麦紧凑阵 $d=2\\,\\mathrm{cm}$）",
            "The WNG vs DI Seesaw Trade-Off (Compact 4-Mic Array, $d=2\\,\\mathrm{cm}, f=1\\,\\mathrm{kHz}$)",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) WNG and DI vs diagonal loading alpha_dl
    _clean_ax(ax0)
    ax0.axvspan(1e-6, 2e-4, facecolor=TINT_RED, edgecolor="none", linewidth=0.0, alpha=0.30, zorder=0)
    ax0.axvspan(5e-3, 1e-1, facecolor=TINT_GREEN, edgecolor="none", linewidth=0.0, alpha=0.30, zorder=0)
    ax0.plot(d["alphas"], d["di_db"], color=BLUE, lw=2.3, label=_t(lang, "指向性指数 DI (dB)", "Directivity DI (dB)"))
    ax0.plot(d["alphas"], d["wng_db"], color=RED, lw=2.3, ls="--", label=_t(lang, "白噪声增益 WNG (dB)", "White Noise Gain WNG"))
    ax0.axhline(0.0, color=CHARCOAL, lw=1.0, ls=":")
    ax0.set_xscale("log")
    ax0.set_xlim(1e-6, 1e2)
    ax0.set_xticks([1e-6, 1e-4, 1e-2, 1e0, 1e2])
    ax0.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax0.set_ylim(-38.0, 16.0)
    ax0.set_xlabel(_t(lang, "相对对角加载 $\\alpha_{\\mathrm{dl}}$", "Diagonal loading $\\alpha_{\\mathrm{dl}}$"), fontsize=FS_LABEL)
    ax0.set_ylabel(_t(lang, "增益 / 指数 (dB)", "Gain / Index (dB)"), fontsize=FS_LABEL)
    ax0.set_title(_t(lang, "(a) 随对角加载变化的双指标", "(a) DI & WNG vs Loading"), fontsize=FS_SUBTITLE)
    place_top_legend(ax0, ncol=1, fontsize=FS_SAFE)

    ax0.text(1.5e-5, -24.0, _t(lang, "超指向区\n底噪爆炸", "Superdirective\nNoise blowup"), ha="center", va="center", fontsize=FS_SAFE, color=RED, bbox=_light_bbox(RED, TINT_RED, pad=0.18))
    add_callout_box(
        ax0,
        _t(lang, "工程甜点区", "Sweet spot"),
        xy=(2.2e-2, -4.5),
        xytext=(2.5e0, -24.0),
        color=GREEN,
        ha="center",
        fontsize=FS_SAFE,
        rad=-0.16,
    )

    # (b) Pareto seesaw frontier: WNG (x) vs DI (y)
    _clean_ax(ax1)
    ax1.plot(d["wng_db"], d["di_db"], color=CHARCOAL, lw=2.4, zorder=4)

    pts = [
        (d["idx_sup"], RED, "D", _t(lang, "超指向\nDI 高但底噪炸", "Superdirective\nHigh DI, huge noise"), (-15.0, 8.6)),
        (d["idx_sweet"], GREEN, "*", _t(lang, "加载 MVDR 甜点\nDI 与稳健双赢", "Loaded MVDR\nBalanced sweet spot"), (-17.0, 4.4)),
        (d["idx_dsb"], BLUE, "o", _t(lang, "DSB 端\n最抗噪但波束胖", "DSB limit\nMax WNG, fat beam"), (-15.0, 1.3)),
    ]
    for idx_p, col, mk, lbl, xytext in pts:
        xp, yp = float(d["wng_db"][idx_p]), float(d["di_db"][idx_p])
        ms = 11.5 if mk == "*" else 7.5
        ax1.plot(xp, yp, marker=mk, ms=ms, color=col, zorder=6)
        add_callout_box(
            ax1,
            lbl,
            xy=(xp, yp),
            xytext=xytext,
            color=col,
            ha="center",
            fontsize=FS_SAFE,
            rad=0.10,
        )

    ax1.set_xlim(-38.0, 9.0)
    ax1.set_ylim(0.0, 13.5)
    ax1.set_xlabel(_t(lang, "白噪声增益 WNG (dB)（越右越稳）", "WNG (dB) — Robustness $\\rightarrow$"), fontsize=FS_LABEL)
    ax1.set_ylabel(_t(lang, "指向性指数 DI (dB)（越上越尖）", "DI (dB) — Sharpness $\\rightarrow$"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) WNG 与 DI 的帕累托跷跷板", "(b) Pareto Seesaw Frontier"), fontsize=FS_SUBTITLE, pad=12)

    return fig


# ===========================================================================
# fig199: GSC 2-Mic X-Ray & Target-Leakage Self-Cancellation Contrast
# ===========================================================================
def _compute_fig199() -> dict[str, Any]:
    # Exact 2-mic GSC simulation:
    # Target speech s(t) arrives at 0 deg (matched) OR 15 deg (mismatched, tau != 0);
    # Interference i(t) arrives at +45 deg; small white sensor noise v_m(t).
    rng = np.random.default_rng(199)
    fs = 16000
    n = 2048
    t = np.arange(n) / fs
    d_m = 0.04

    # Speech-like signal + distinct interference
    s = np.sin(2.0 * np.pi * 600.0 * t) + 0.65 * np.sin(2.0 * np.pi * 1500.0 * t)
    s /= np.std(s)
    interf = 1.4 * np.sin(2.0 * np.pi * 1100.0 * t + 0.7) + 0.8 * rng.standard_normal(n)
    interf /= np.std(interf)
    interf *= 1.5  # Strong jammer

    freqs = np.fft.rfftfreq(n, 1.0 / fs)

    def shift_sig(sig: np.ndarray, deg: float) -> np.ndarray:
        tau = d_m * math.sin(math.radians(deg)) / C_SOUND
        return np.fft.irfft(np.fft.rfft(sig) * np.exp(-1j * 2.0 * np.pi * freqs * tau), n=n)

    def run_gsc(target_deg: float) -> dict[str, float]:
        s1 = s
        s2 = shift_sig(s, target_deg)
        i1 = interf
        i2 = shift_sig(interf, 45.0)
        v1 = 0.05 * rng.standard_normal(n)
        v2 = 0.05 * rng.standard_normal(n)

        # Upper fixed beam w_q = [0.5, 0.5] -> y_q
        yq_s = 0.5 * (s1 + s2)
        yq_i = 0.5 * (i1 + i2)
        yq_v = 0.5 * (v1 + v2)
        yq = yq_s + yq_i + yq_v

        # Lower blocking branch B = [1, -1] -> z
        z_s = s1 - s2
        z_i = i1 - i2
        z_v = v1 - v2
        z = z_s + z_i + z_v

        # Optimal 9-tap Wiener adaptive filter w_a minimizing E[(yq - w_a^T z)^2]
        L = 9
        Z = np.column_stack([np.roll(z, k) for k in range(L)])
        Zs = np.column_stack([np.roll(z_s, k) for k in range(L)])
        Zi = np.column_stack([np.roll(z_i, k) for k in range(L)])
        sl = slice(32, n - 32)
        Rzz = (Z[sl].T @ Z[sl]) / len(Z[sl]) + 1e-4 * np.eye(L)
        r_zy = (Z[sl].T @ yq[sl]) / len(Z[sl])
        wa = np.linalg.solve(Rzz, r_zy)

        out_s = yq_s[sl] - Zs[sl] @ wa
        out_i = yq_i[sl] - Zi[sl] @ wa
        target_keep_db = 10.0 * np.log10(max(float(np.mean(out_s**2)), 1e-12) / float(np.mean(s1[sl] ** 2)))
        jam_supp_db = 10.0 * np.log10(max(float(np.mean(out_i**2)), 1e-12) / float(np.mean(i1[sl] ** 2)))
        leak_ratio_db = 10.0 * np.log10(max(float(np.mean(z_s[sl] ** 2)), 1e-12) / float(np.mean(s1[sl] ** 2)))
        return {
            "target_keep_db": float(target_keep_db),
            "jam_supp_db": float(jam_supp_db),
            "leak_ratio_db": float(leak_ratio_db),
        }

    return {
        "matched": run_gsc(0.0),
        "mismatched": run_gsc(15.0),
    }


def build_fig199(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    d = _compute_fig199()

    fig = plt.figure(figsize=(8.8, 4.90), dpi=150)
    gs = GridSpec(1, 2, figure=fig, width_ratios=[1.35, 1.0], wspace=0.26)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.71, bottom=0.13)

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "GSC 广义旁瓣抵消器 2 麦透视：正常堵死人声 vs 失配漏进引发自消",
            "2-Mic GSC X-Ray: Clean Blocking vs Target-Leakage Self-Cancellation",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    # (a) Left: Clean 2-mic GSC block diagram X-ray
    ax0 = fig.add_subplot(gs[0, 0])
    ax0.set_xlim(0.0, 10.0)
    ax0.set_ylim(0.0, 6.6)
    ax0.axis("off")
    ax0.set_title(_t(lang, "2 麦 GSC 内部信号流透视", "2-Mic GSC Internal Signal X-Ray"), fontsize=FS_SUBTITLE, pad=8)
    add_panel_label(ax0, "a", x=0.0, y=1.04, fontsize=FS_PANEL)

    # Input node
    in_p, _ = draw_auto_box(ax0, 1.15, 3.65, _t(lang, "双麦输入\n$x_1, x_2$", "2-Mic In\n$x_1, x_2$"), min_w=1.85, min_h=1.15, fontsize=FS_SAFE, fontweight="semibold", facecolor=TINT_NEUTRAL, edgecolor=CHARCOAL, text_color=INK)
    # Upper branch: fixed beamformer w_q
    up_p, _ = draw_auto_box(ax0, 4.45, 5.20, _t(lang, "上路固定波束 $\\vec{w}_q$\n$\\frac{1}{2}(x_1+x_2) = s + i'$", "Upper Fixed $\\vec{w}_q$\n$\\frac{1}{2}(x_1+x_2) = s + i'$"), min_w=3.20, min_h=1.15, fontsize=FS_SAFE, facecolor=TINT_BLUE, edgecolor=BLUE, text_color=INK)
    # Lower branch: Blocking matrix B = [1, -1]^T -> output u
    blk_p, _ = draw_auto_box(ax0, 4.15, 2.25, _t(lang, "阻塞矩阵 $\\mathbf{B}$\n$u = x_1 - x_2$", "Blocking $\\mathbf{B}$\n$u = x_1 - x_2$"), min_w=2.45, min_h=1.15, fontsize=FS_SAFE, facecolor=TINT_AMBER, edgecolor=AMBER, text_color=INK)
    # Adaptive filter h
    ada_p, _ = draw_auto_box(ax0, 7.15, 2.25, _t(lang, "自适应\n$\\vec{h}$", "Adaptive\n$\\vec{h}$"), min_w=1.60, min_h=1.15, fontsize=FS_SAFE, facecolor=TINT_PURPLE, edgecolor=PURPLE, text_color=INK)
    # Subtractor circle + output
    sum_xy = (8.95, 5.20)
    ax0.add_patch(Circle(sum_xy, radius=0.40, facecolor=TINT_GREEN, edgecolor=GREEN, lw=1.6, zorder=5))
    ax0.text(sum_xy[0], sum_xy[1], "−", ha="center", va="center", fontsize=14.0, fontweight="semibold", color=GREEN, zorder=6)
    ax0.text(8.95, 6.08, _t(lang, "输出 $y$", "Output $y$"), ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=GREEN)

    # Wiring
    in_r = in_p.get_x() + in_p.get_width() + 0.05
    ax0.plot([in_r, 2.42], [3.65, 3.65], color=CHARCOAL, lw=1.5)
    ax0.plot([2.42, 2.42], [2.25, 5.20], color=CHARCOAL, lw=1.5)
    _draw_arrow(ax0, (2.42, 5.20), (up_p.get_x() - 0.05, 5.20), color=BLUE, lw=1.6)
    _draw_arrow(ax0, (2.42, 2.25), (blk_p.get_x() - 0.05, 2.25), color=AMBER, lw=1.6)
    _draw_arrow(ax0, (up_p.get_x() + up_p.get_width() + 0.05, 5.20), (sum_xy[0] - 0.44, 5.20), color=BLUE, lw=1.6)
    _draw_arrow(ax0, (blk_p.get_x() + blk_p.get_width() + 0.05, 2.25), (ada_p.get_x() - 0.05, 2.25), color=AMBER, lw=1.6)
    # Adaptive output up to subtractor
    ada_r = ada_p.get_x() + ada_p.get_width() + 0.05
    ax0.plot([ada_r, sum_xy[0]], [2.25, 2.25], color=PURPLE, lw=1.5)
    _draw_arrow(ax0, (sum_xy[0], 2.25), (sum_xy[0], sum_xy[1] - 0.44), color=PURPLE, lw=1.6)

    # Bottom contrast callout inside panel (a): Matched vs Mismatched leak
    draw_auto_box(
        ax0,
        5.00,
        0.72,
        _t(
            lang,
            "准星 0°：$s_1=s_2 \\Rightarrow u$ 零人声（纯消干扰）\n偏 15°：$s_1 \\neq s_2 \\Rightarrow$ 人声漏进下路被 $\\vec{h}$ 当干扰减掉！",
            "0° match: $s_1=s_2 \\Rightarrow$ zero speech in $u$ (safe)\n15° drift: $s_1 \\neq s_2 \\Rightarrow$ leaked speech gets canceled by $\\vec{h}$!",
        ),
        min_w=9.2,
        min_h=1.10,
        fontsize=FS_SAFE,
        facecolor=TINT_RED,
        edgecolor=RED,
        text_color=INK,
        linewidth=1.25,
        zorder=5,
    )

    # (b) Right: Quantitative grouped bars (0 deg match vs 15 deg mismatch)
    ax1 = fig.add_subplot(gs[0, 1])
    _clean_ax(ax1)
    cats = [_t(lang, "目标语音保留", "Target Kept"), _t(lang, "强干扰压制", "Jammer Muted")]
    x = np.arange(len(cats))
    w_bar = 0.34
    v_ok = [d["matched"]["target_keep_db"], d["matched"]["jam_supp_db"]]
    v_bad = [d["mismatched"]["target_keep_db"], d["mismatched"]["jam_supp_db"]]

    b1 = ax1.bar(x - w_bar / 2, v_ok, width=w_bar, color=GREEN, edgecolor=CHARCOAL, lw=0.9, label=_t(lang, "准星 0°（无泄漏）", "0° Match (No Leak)"))
    b2 = ax1.bar(x + w_bar / 2, v_bad, width=w_bar, color=RED, edgecolor=CHARCOAL, lw=0.9, hatch="//", label=_t(lang, "偏 15°（目标泄漏）", "15° Drift (Leakage)"))
    ax1.axhline(0.0, color=CHARCOAL, lw=1.0)
    ax1.set_xticks(x)
    ax1.set_xticklabels(cats, fontsize=FS_LABEL)
    ax1.set_ylim(-44.0, 7.0)
    ax1.set_ylabel(_t(lang, "相对输入增益 (dB)", "Gain vs Input (dB)"), fontsize=FS_LABEL)
    ax1.set_title(_t(lang, "(b) 实算后果：失配触发目标自消", "(b) Impact: Target Self-Cancel"), fontsize=FS_SUBTITLE)
    place_top_legend(ax1, ncol=1, fontsize=FS_SAFE)

    # Value labels cleanly positioned below negative bars / above near-zero bars
    for bar, val in zip(b1, v_ok):
        y_pos = val + 2.2 if val > -3.0 else val - 3.6
        ax1.text(bar.get_x() + bar.get_width() / 2, y_pos, f"{val:+.1f}", ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=GREEN)
    for bar, val in zip(b2, v_bad):
        y_pos = val - 3.6
        ax1.text(bar.get_x() + bar.get_width() / 2, y_pos, f"{val:+.1f}", ha="center", va="center", fontsize=FS_SAFE, fontweight="semibold", color=RED)

    return fig


# ===========================================================================
# fig200: Ch.05 Five Beamforming Algorithms Evolution Roadmap
# ===========================================================================
def _compute_fig200() -> dict[str, Any]:
    return {}


def build_fig200(lang: str = "zh") -> matplotlib.figure.Figure:
    lang = _norm_lang(lang)
    _compute_fig200()

    fig, ax = plt.subplots(figsize=(8.8, 5.15), dpi=150)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.04)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 8.8)
    ax.axis("off")

    set_clean_suptitle(
        fig,
        _t(
            lang,
            "五大波束形成算法演进全景：每一步都在修补上一代的痛点",
            "Beamforming Family Roadmap: Each Stage Fixes the Previous Bottleneck",
        ),
        fontsize=FS_SUP,
        y=0.96,
    )

    stages = [
        (
            1,
            1.15,
            1.85,
            _t(lang, "01 DSB\n延迟求和", "01 DSB\nDelay-Sum"),
            _t(lang, "只对齐目标\n不看干扰", "Aligns target\nIgnores jammer"),
            BLUE,
            TINT_BLUE,
        ),
        (
            2,
            3.08,
            3.05,
            _t(lang, "02 MVDR\n+ 对角加载", "02 MVDR\n+ Loading"),
            _t(lang, "干扰处挖深坑\n加载防自消", "Nulls jammer\nLoading guards"),
            GREEN,
            TINT_GREEN,
        ),
        (
            3,
            5.00,
            4.25,
            _t(lang, "03 LCMV\n/ GSC 架构", "03 LCMV\n/ GSC Form"),
            _t(lang, "多约束定消音\n变无约束自适应", "Multi-nulls\nUnconstrained"),
            AMBER,
            TINT_AMBER,
        ),
        (
            4,
            6.92,
            5.45,
            _t(lang, "04 MWF /\nSDW-MWF", "04 MWF /\nSDW-MWF"),
            _t(lang, "放宽 0 dB 硬约\n参数 $\\mu$ 权衡失真", "Soft distortion\n$\\mu$ trade-off"),
            PURPLE,
            TINT_PURPLE,
        ),
        (
            5,
            8.85,
            6.65,
            _t(lang, "05 神经掩码\nMVDR", "05 Mask-\nGuided MVDR"),
            _t(lang, "DNN 估 $\\hat{\\mathbf{R}}_{nn}$\n保线性无失真", "DNN $\\hat{\\mathbf{R}}_{nn}$\nLinear fidelity"),
            RED,
            TINT_RED,
        ),
    ]

    boxes = []
    for num, cx, cy, title_s, sub_s, ec, fc in stages:
        p, _ = draw_auto_box(
            ax,
            cx,
            cy,
            f"{title_s}\n{sub_s}",
            min_w=1.72,
            min_h=1.72,
            fontsize=FS_SAFE,
            facecolor=fc,
            edgecolor=ec,
            text_color=INK,
            linewidth=1.6,
            zorder=5,
        )
        boxes.append((p, cx, cy, ec))

    # Connect stepped arrows cleanly from right edge of stage i to bottom edge of stage i+1
    upgrade_tags = [
        _t(lang, "看干扰", "Adapt"),
        _t(lang, "多约束", "Multi-C"),
        _t(lang, "可调 $\\mu$", "Tune $\\mu$"),
        _t(lang, "引 AI", "+DNN"),
    ]
    for i in range(4):
        p0, cx0, cy0, _ = boxes[i]
        p1, cx1, cy1, ec1 = boxes[i + 1]
        x_start = p0.get_x() + p0.get_width() + 0.04
        y_start = cy0
        x_end = cx1
        y_end = p1.get_y() - 0.05
        # Crisp elbow arrow (right then up)
        ax.plot([x_start, x_end], [y_start, y_start], color=ec1, lw=1.7, zorder=4)
        _draw_arrow(ax, (x_end, y_start), (x_end, y_end), color=ec1, lw=1.8, zorder=5)
        ax.text(
            x_end + 0.08,
            0.5 * (y_start + y_end) - 0.12,
            upgrade_tags[i],
            ha="left",
            va="center",
            fontsize=FS_SAFE,
            fontweight="semibold",
            color=ec1,
            bbox=_light_bbox(ec1, PAPER_BG, pad=0.14),
            zorder=7,
        )

    # Bottom-right summary legend bar & top-left evolution axis note
    draw_auto_box(
        ax,
        2.65,
        7.35,
        _t(
            lang,
            "演进主线（从左到右）：\n从固定几何对齐 → 统计自适应抑噪 → 深度学习协同物理波束",
            "Evolution Trend (Left to Right):\nFixed Geometry $\\rightarrow$ Adaptive Statistics $\\rightarrow$ Neural-Guided Physics",
        ),
        min_w=4.85,
        min_h=1.18,
        fontsize=FS_SAFE,
        fontweight="semibold",
        facecolor=TINT_NEUTRAL,
        edgecolor=CHARCOAL,
        text_color=INK,
        linewidth=1.25,
        zorder=5,
    )

    draw_auto_box(
        ax,
        6.55,
        0.95,
        _t(
            lang,
            "工程选型口诀：极低算力用 DSB｜单目标稳健用加载 MVDR\n复杂会议 ASR 前端首选神经掩码 MVDR",
            "Rule of Thumb: Tiny CPU $\\rightarrow$ DSB | Single target $\\rightarrow$ Loaded MVDR\nMeeting ASR front-end $\\rightarrow$ Mask-Guided MVDR",
        ),
        min_w=5.80,
        min_h=1.02,
        fontsize=FS_SAFE,
        facecolor=TINT_GREEN,
        edgecolor=GREEN,
        text_color=GREEN,
        linewidth=1.3,
        zorder=5,
    )

    return fig


# ===========================================================================
# Registry exports for scripts/make_v2_intuition_figures.py
# ===========================================================================
FIGURE_BUILDERS: dict[str, Callable[[str], matplotlib.figure.Figure]] = {
    "fig181_living_room_pipeline_overview.png": build_fig181,
    "fig182_beginner_three_views.png": build_fig182,
    "fig183_two_mic_align_comic.png": build_fig183,
    "fig184_four_mic_snr_intuition.png": build_fig184,
    "fig185_binaural_itd_ild_head.png": build_fig185,
    "fig186_steering_conjugate_phasors.png": build_fig186,
    "fig187_stft_wola_tiles.png": build_fig187,
    "fig188_ula_beampattern_anatomy.png": build_fig188,
    "fig189_wideband_grating_lobe_voting.png": build_fig189,
    "fig190_dma_cardioid_figure8.png": build_fig190,
    "fig191_sparse_ruler_virtual_coarray.png": build_fig191,
    "fig192_doa_algorithm_decision_tree.png": build_fig192,
    "fig193_gcc_phat_clock_phasors.png": build_fig193,
    "fig194_capon_scan_and_mute.png": build_fig194,
    "fig195_music_spatial_smoothing_monster.png": build_fig195,
    "fig196_dsb_clock_dial_alignment.png": build_fig196,
    "fig197_mvdr_vs_mpdr_3deg_self_cancel.png": build_fig197,
    "fig198_wng_di_seesaw.png": build_fig198,
    "fig199_gsc_two_mic_xray.png": build_fig199,
    "fig200_beamforming_family_roadmap.png": build_fig200,
}

FIGURE_FILENAMES: tuple[str, ...] = tuple(FIGURE_BUILDERS.keys())

# Continuous spectrogram in fig182 stays lossless RGB; all other diagrams use 256-color indexed PNG
QUANTIZE_MAP: dict[str, bool] = {
    "fig182_beginner_three_views.png": False,
}
