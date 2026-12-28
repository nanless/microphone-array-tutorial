#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Redraw Appendix B ROOM_RESULTS figure from read-only RESULTS.json.

Reads the sealed ``codes/chapters/appendix_b/room_audio/RESULTS.json`` without
touching the 18 sealed WAV files or requiring ``pyroomacoustics``. Renders a
2x2 warm-paper pedagogical figure (top-down room geometry + DRR + T20 RT +
SRP-PHAT azimuth error) in Chinese (``--lang zh``) or English (``--lang en``),
enforcing rendered-text collision checks and the repository >=1200x1000 px gate.

By default this script writes to a caller-supplied ``--output`` path (or a
non-sealed preview path) and NEVER mutates ``codes/chapters/appendix_b/room_audio/``.
Only when ``--apply-sealed`` is explicitly passed does it replace
``room_audio/ROOM_RESULTS.png`` and update ONLY ``assets.figure.sha256`` inside
``room_audio/RESULTS.json`` while keeping all 18 WAVs and ``MANIFEST.json`` intact.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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
    RED,
    TINT_AMBER,
    TINT_BLUE,
    TINT_GREEN,
    TINT_NEUTRAL,
    TINT_RED,
    add_callout_box,
    add_panel_label,
    apply_book_style,
    build_figure_metadata,
    check_figure_text_collisions,
    save_book_figure,
    set_clean_suptitle,
)

ROOM_DIR = ROOT / "codes" / "chapters" / "appendix_b" / "room_audio"
DEFAULT_RESULTS_PATH = ROOM_DIR / "RESULTS.json"
SEALED_PNG_PATH = ROOM_DIR / "ROOM_RESULTS.png"
DEFAULT_ZH_FIG_PATH = ROOT / "figures" / "fig_room_results_zh.png"
DEFAULT_EN_FIG_PATH = ROOT / "figures_en" / "fig_room_results_en.png"
MIN_WIDTH_PX = 1200
MIN_HEIGHT_PX = 1000
RENDER_DPI = 150

CASE_ORDER = (
    "fixed_near_left",
    "fixed_near_right",
    "fixed_far_left",
    "fixed_far_right",
    "seeded_1",
    "seeded_2",
)

CASE_META: dict[str, dict[str, Any]] = {
    "fixed_near_left": {
        "idx": 1,
        "zh": "近左",
        "en": "Near L",
        "color": BLUE,
        "hatch": "",
        "marker": "o",
        "group": "near",
    },
    "fixed_near_right": {
        "idx": 2,
        "zh": "近右",
        "en": "Near R",
        "color": BLUE,
        "hatch": "///",
        "marker": "o",
        "group": "near",
    },
    "fixed_far_left": {
        "idx": 3,
        "zh": "远左",
        "en": "Far L",
        "color": RED,
        "hatch": "",
        "marker": "s",
        "group": "far",
    },
    "fixed_far_right": {
        "idx": 4,
        "zh": "远右",
        "en": "Far R",
        "color": RED,
        "hatch": "\\\\\\",
        "marker": "s",
        "group": "far",
    },
    "seeded_1": {
        "idx": 5,
        "zh": "种子1",
        "en": "Seed 1",
        "color": GREEN,
        "hatch": "...",
        "marker": "^",
        "group": "seed1",
    },
    "seeded_2": {
        "idx": 6,
        "zh": "种子2",
        "en": "Seed 2",
        "color": AMBER,
        "hatch": "xx",
        "marker": "D",
        "group": "seed2",
    },
}


def load_results_strict(path: Path) -> tuple[dict[str, Any], bytes]:
    """Read and validate the sealed six-position RESULTS.json strictly read-only."""
    raw = path.read_bytes()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"RESULTS.json must be a JSON object: {path}")
    if data.get("schema_version") != 1:
        raise ValueError(f"Unsupported schema_version: {data.get('schema_version')!r}")
    if data.get("status") != "pyroomacoustics_simulation_executed":
        raise ValueError(f"Unexpected status: {data.get('status')!r}")
    rows = data.get("results")
    if not isinstance(rows, list) or [r.get("name") for r in rows] != list(CASE_ORDER):
        raise ValueError("RESULTS.json must contain the six canonical positions in order")
    for row in rows:
        for key in ("distance_m", "true_azimuth_deg", "drr_db_median",
                    "t60_s_median", "estimated_azimuth_deg", "absolute_doa_error_deg"):
            val = row.get(key)
            if not isinstance(val, (int, float)) or not math.isfinite(val):
                raise ValueError(f"Invalid numeric field {key!r} in {row.get('name')!r}")
        for key in ("drr_db_per_mic", "t60_s_per_mic"):
            vals = row.get(key)
            if not isinstance(vals, list) or len(vals) != 4 or not all(
                isinstance(v, (int, float)) and math.isfinite(v) for v in vals
            ):
                raise ValueError(f"Invalid per-mic list {key!r} in {row.get('name')!r}")
    return data, raw


def _signed_deg(value: float, decimals: int = 1) -> str:
    if decimals == 0:
        iv = int(round(value))
        return f"+{iv}°" if iv > 0 else (f"−{abs(iv)}°" if iv < 0 else "0°")
    fmt = f"{abs(value):.{decimals}f}°"
    if value > 0:
        return f"+{fmt}"
    if value < 0:
        return f"−{fmt}"
    return fmt


def _signed_db(value: float) -> str:
    if abs(value) < 0.05:
        return f"−{abs(value):.3f}" if value < 0 else f"+{value:.3f}"
    return f"+{value:.2f}" if value > 0 else f"−{abs(value):.2f}"


def build_room_results_figure(report: dict[str, Any], lang: str = "zh") -> plt.Figure:
    """Build the 2x2 warm-paper room simulation figure from RESULTS.json."""
    lang = lang.strip().lower()
    if lang not in ("zh", "en"):
        raise ValueError(f"Unsupported lang={lang!r}; expected 'zh' or 'en'")
    is_zh = lang == "zh"
    apply_book_style(lang=lang)

    rows = report["results"]
    room_dim = report["room_dimensions_m"]
    center = report["array_center_m"]
    target_t60 = float(report["target_t60_s"])

    fig = plt.figure(figsize=(9.4, 7.35), dpi=RENDER_DPI)
    gs = fig.add_gridspec(
        2, 2,
        left=0.078, right=0.975, top=0.848, bottom=0.100,
        wspace=0.25, hspace=0.45,
    )
    ax_geo = fig.add_subplot(gs[0, 0])
    ax_drr = fig.add_subplot(gs[0, 1])
    ax_t60 = fig.add_subplot(gs[1, 0])
    ax_err = fig.add_subplot(gs[1, 1])

    suptitle = (
        "固定鞋盒房间六位置声学仿真：俯视几何、DRR、实测混响与 SRP-PHAT 误差"
        if is_zh
        else "Six-Position Shoebox Room Simulation: Geometry, DRR, T20 RT & SRP-PHAT Error"
    )
    set_clean_suptitle(fig, suptitle, y=0.966, fontsize=13.0)

    sub_text = (
        f"房间 {room_dim[0]:.0f}×{room_dim[1]:.0f}×{room_dim[2]:.0f} m · 4 麦方阵 (6×6 cm) 中心 ({center[0]:.0f}, {center[1]:.0f}, {center[2]:.0f}) m · "
        f"40 阶 ISM · 目标 T60 = {target_t60:.1f} s · SRP-PHAT (300–2000 Hz, 1°)"
        if is_zh
        else f"Room {room_dim[0]:.0f}×{room_dim[1]:.0f}×{room_dim[2]:.0f} m · 4-mic square (6×6 cm) at ({center[0]:.0f}, {center[1]:.0f}, {center[2]:.0f}) m · "
             f"40th-order ISM · Target T60 = {target_t60:.1f} s · SRP-PHAT (1° grid)"
    )
    fig.text(0.52, 0.922, sub_text, ha="center", va="center", fontsize=8.9, color=MUTED)

    # ------------------------------------------------------------------
    # Panel (a): Top-down 2D room geometry (true 1:1 metric scale focus)
    # ------------------------------------------------------------------
    cx, cy = float(center[0]), float(center[1])
    ax_geo.set_facecolor(AXES_BG)
    ax_geo.set_aspect("equal", adjustable="box")
    ax_geo.set_xlim(1.95, 10.05)
    ax_geo.set_ylim(4.05, 8.85)
    ax_geo.grid(True, linestyle="--", linewidth=0.65, color=GRID, alpha=0.8)

    # Reference range arcs (1.0 m and 2.5 m) across [-68°, +68°]
    arc_deg = np.linspace(-68.0, 68.0, 200)
    arc_rad = np.deg2rad(arc_deg)
    for radius, color_arc, ls, alpha_arc in (
        (1.0, BLUE, ":", 0.55),
        (2.5, RED, "--", 0.50),
    ):
        ax_geo.plot(
            cx + radius * np.sin(arc_rad),
            cy + radius * np.cos(arc_rad),
            color=color_arc,
            linestyle=ls,
            linewidth=1.2,
            alpha=alpha_arc,
            zorder=2,
        )

    # Broadside 0° reference line and ±30° guide rays
    ax_geo.plot([cx, cx], [cy, 8.48], color=MUTED, linestyle="-.", linewidth=1.05, alpha=0.75, zorder=2)
    for ang_deg in (-30.0, 30.0):
        ang_rad = math.radians(ang_deg)
        ax_geo.plot(
            [cx, cx + 2.65 * math.sin(ang_rad)],
            [cy, cy + 2.65 * math.cos(ang_rad)],
            color=BORDER,
            linestyle=":",
            linewidth=1.0,
            zorder=1,
        )

    # Arc radius & broadside labels placed in open regions
    ax_geo.text(cx - 0.10, 8.42, "0° 法线" if is_zh else "0° broadside",
                fontsize=8.6, color=MUTED, ha="right", va="bottom")
    ax_geo.text(cx + 1.0 * math.sin(math.radians(8)) + 0.08,
                cy + 1.0 * math.cos(math.radians(8)) + 0.06,
                "r = 1.0 m", fontsize=8.6, color=BLUE, ha="left", va="bottom")
    ax_geo.text(cx + 2.5 * math.sin(math.radians(-16)),
                cy + 2.5 * math.cos(math.radians(-16)) + 0.08,
                "r = 2.5 m", fontsize=8.6, color=RED, ha="center", va="bottom")

    # 4-mic square array schematic icon at (6.0, 5.0) (exaggerated visibly for clarity)
    half_box = 0.14
    array_patch = mpatches.FancyBboxPatch(
        (cx - half_box, cy - half_box),
        2 * half_box,
        2 * half_box,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=CHARCOAL,
        edgecolor=INK,
        linewidth=1.1,
        zorder=5,
    )
    ax_geo.add_patch(array_patch)
    for dx in (-0.075, 0.075):
        for dy in (-0.075, 0.075):
            ax_geo.scatter([cx + dx], [cy + dy], s=14, color=PAPER_BG,
                           edgecolors=BLUE, linewidths=0.8, zorder=6)
    ax_geo.text(
        cx, cy - 0.30,
        "4 麦方阵中心 (6.0, 5.0) m\n（外墙 12×10 m，z = 3.0 m）"
        if is_zh
        else "4-mic center (6.0, 5.0) m\n(walls 12×10 m, z = 3.0 m)",
        ha="center", va="top", fontsize=8.6, color=INK, linespacing=1.18,
        bbox=dict(boxstyle="round,pad=0.22,rounding_size=0.14",
                  facecolor=TINT_NEUTRAL, edgecolor=BORDER, linewidth=0.8),
        zorder=6,
    )

    # Label placements carefully separated from every source marker & arc
    geo_label_pos = {
        "fixed_near_left":  (4.25, 4.95, "right", "center"),
        "fixed_near_right": (7.75, 5.55, "left", "center"),
        "fixed_far_left":   (4.10, 7.68, "right", "center"),
        "fixed_far_right":  (7.95, 6.82, "left", "center"),
        "seeded_1":         (4.10, 6.28, "right", "center"),
        "seeded_2":         (6.50, 8.15, "left", "center"),
    }

    for row in rows:
        name = row["name"]
        meta = CASE_META[name]
        sx, sy = float(row["source_m"][0]), float(row["source_m"][1])
        ax_geo.scatter(
            [sx], [sy],
            s=95,
            marker=meta["marker"],
            color=meta["color"],
            edgecolors="#FFFFFF",
            linewidths=1.4,
            zorder=7,
        )
        lx, ly, ha, va = geo_label_pos[name]
        short = meta["zh"] if is_zh else meta["en"]
        lbl = f"{meta['idx']} {short}\n{row['distance_m']:.2f} m, {_signed_deg(row['true_azimuth_deg'], 1)}"
        ax_geo.annotate(
            lbl,
            xy=(sx, sy),
            xytext=(lx, ly),
            ha=ha,
            va=va,
            fontsize=8.5,
            color=INK,
            linespacing=1.14,
            bbox=dict(
                boxstyle="round,pad=0.18,rounding_size=0.14",
                facecolor=PAPER_BG,
                edgecolor=meta["color"],
                linewidth=0.9,
                alpha=0.96,
            ),
            arrowprops=dict(
                arrowstyle="-",
                color=meta["color"],
                linewidth=1.0,
                shrinkA=2,
                shrinkB=6,
            ),
            zorder=8,
        )

    ax_geo.set_xlabel("房间 x 坐标 (m)" if is_zh else "Room x coordinate (m)")
    ax_geo.set_ylabel("房间 y 坐标 (m)" if is_zh else "Room y coordinate (m)")
    ax_geo.set_title(
        "俯视声场几何（1:1 比例局部放大）" if is_zh else "Top-Down Sound-Field Geometry (1:1 Scale)",
        pad=8, fontsize=11.0,
    )
    add_panel_label(ax_geo, "a")

    # ------------------------------------------------------------------
    # Shared x-axis setup for panels (b), (c), (d)
    # ------------------------------------------------------------------
    x = np.arange(len(rows), dtype=float)
    bar_colors = [CASE_META[r["name"]]["color"] for r in rows]
    bar_hatches = [CASE_META[r["name"]]["hatch"] for r in rows]

    def _xticklabels() -> list[str]:
        out = []
        for r in rows:
            m = CASE_META[r["name"]]
            short = m["zh"] if is_zh else m["en"]
            ang_str = _signed_deg(
                r["true_azimuth_deg"],
                0 if abs(r["true_azimuth_deg"] - round(r["true_azimuth_deg"])) < 1e-6 else 1,
            )
            out.append(f"{m['idx']} {short}\n{r['distance_m']:.2f}m\n{ang_str}")
        return out

    xlabels = _xticklabels()

    def _draw_bars_with_range(ax: plt.Axes, medians: list[float], per_mic: list[list[float]]):
        bars = ax.bar(
            x, medians, width=0.58,
            color=bar_colors, edgecolor=INK, linewidth=0.95, alpha=0.88, zorder=3,
        )
        for bar, hatch in zip(bars, bar_hatches):
            if hatch:
                bar.set_hatch(hatch)
        # 4-mic [min, max] range whiskers
        lo = [med - min(vals) for med, vals in zip(medians, per_mic)]
        hi = [max(vals) - med for med, vals in zip(medians, per_mic)]
        ax.errorbar(
            x, medians, yerr=[lo, hi],
            fmt="none", ecolor=INK, elinewidth=1.15, capsize=3.2, capthick=1.0, zorder=5,
        )
        return bars

    # ------------------------------------------------------------------
    # Panel (b): DRR (median + 4-mic range)
    # ------------------------------------------------------------------
    drr_med = [float(r["drr_db_median"]) for r in rows]
    drr_mic = [list(r["drr_db_per_mic"]) for r in rows]
    _draw_bars_with_range(ax_drr, drr_med, drr_mic)
    ax_drr.axhline(0.0, color=CHARCOAL, linewidth=1.1, zorder=4)
    ax_drr.grid(axis="y", linestyle="--", linewidth=0.65, color=GRID, alpha=0.85)
    ax_drr.set_xlim(-0.55, 5.55)
    ax_drr.set_ylim(-3.8, 7.6)
    ax_drr.set_xticks(x, xlabels, fontsize=8.5)
    ax_drr.set_ylabel("四麦中位数 DRR (dB)" if is_zh else "4-Mic Median DRR (dB)")
    ax_drr.set_title(
        "直达混响比 DRR（含四麦极差细须）" if is_zh else "Direct-to-Reverberant Ratio (4-Mic Range)",
        pad=8, fontsize=11.0,
    )
    for idx_i, (val, vals) in enumerate(zip(drr_med, drr_mic)):
        if val >= 0.2:
            y_pos = max(vals) + 0.28
            va = "bottom"
        elif val <= -0.2:
            y_pos = min(vals) - 0.28
            va = "top"
        else:
            y_pos = min(vals) - 0.34
            va = "top"
        ax_drr.text(
            idx_i, y_pos, _signed_db(val),
            ha="center", va=va, fontsize=8.6, fontweight="semibold", color=INK, zorder=6,
        )

    add_callout_box(
        ax_drr,
        "1.97 m 处 DRR ≈ 0 dB\n直达与混响能量持平"
        if is_zh
        else "DRR ≈ 0 dB at 1.97 m\ndirect ≈ reverb energy",
        xy=(4.88, 0.25),
        xytext=(2.55, 2.75),
        color=AMBER,
        facecolor=TINT_AMBER,
        fontsize=8.6,
        rad=0.14,
        ha="center",
        va="center",
    )
    add_panel_label(ax_drr, "b")

    # ------------------------------------------------------------------
    # Panel (c): Measured T20-extrapolated RT60 vs 0.6 s Sabine target
    # ------------------------------------------------------------------
    t60_med = [float(r["t60_s_median"]) for r in rows]
    t60_mic = [list(r["t60_s_per_mic"]) for r in rows]
    _draw_bars_with_range(ax_t60, t60_med, t60_mic)
    ax_t60.axhline(
        target_t60, color=RED, linestyle="--", linewidth=1.6, zorder=5,
        label=(f"赛宾建模目标 {target_t60:.1f} s" if is_zh else f"Sabine target {target_t60:.1f} s"),
    )
    ax_t60.axhspan(min(t60_med), target_t60, color=TINT_RED, alpha=0.45, zorder=1)
    ax_t60.grid(axis="y", linestyle="--", linewidth=0.65, color=GRID, alpha=0.85)
    ax_t60.set_xlim(-0.55, 5.55)
    ax_t60.set_ylim(0.0, 0.86)
    ax_t60.set_xticks(x, xlabels, fontsize=8.5)
    ax_t60.set_ylabel("T20 外推混响时间 (s)" if is_zh else "T20-Extrapolated RT (s)")
    ax_t60.set_title(
        "波形实测混响时间 vs 0.6 s 赛宾输入" if is_zh else "Measured T20 Decay vs 0.6 s Sabine Input",
        pad=8, fontsize=11.0,
    )
    for idx_i, (val, vals) in enumerate(zip(t60_med, t60_mic)):
        ax_t60.text(
            idx_i, 0.445, f"{val:.3f}",
            ha="center", va="center", fontsize=8.5, fontweight="semibold", color=INK,
            bbox=dict(boxstyle="round,pad=0.14,rounding_size=0.10",
                      facecolor=PAPER_BG, edgecolor=BORDER, linewidth=0.7, alpha=0.94),
            zorder=6,
        )
    ax_t60.legend(loc="upper left", fontsize=8.7, frameon=True)
    ax_t60.text(
        5.42, 0.755,
        "六点实测 0.546–0.563 s\n均低于 0.60 s 赛宾输入"
        if is_zh
        else "All 6 points: 0.546–0.563 s\nconsistently below 0.60 s",
        ha="right", va="center", fontsize=8.6, color=RED,
        bbox=dict(boxstyle="round,pad=0.22,rounding_size=0.14",
                  facecolor=TINT_RED, edgecolor=RED, linewidth=0.9),
        zorder=6,
    )
    add_panel_label(ax_t60, "c")

    # ------------------------------------------------------------------
    # Panel (d): Absolute SRP-PHAT azimuth error (1° grid)
    # ------------------------------------------------------------------
    err_vals = [float(r["absolute_doa_error_deg"]) for r in rows]
    est_vals = [float(r["estimated_azimuth_deg"]) for r in rows]
    bars_err = ax_err.bar(
        x, err_vals, width=0.58,
        color=bar_colors, edgecolor=INK, linewidth=0.95, alpha=0.88, zorder=3,
    )
    for bar, hatch in zip(bars_err, bar_hatches):
        if hatch:
            bar.set_hatch(hatch)
    ax_err.grid(axis="y", linestyle="--", linewidth=0.65, color=GRID, alpha=0.85)
    ax_err.set_xlim(-0.55, 5.55)
    ax_err.set_ylim(0.0, 3.35)
    ax_err.set_xticks(x, xlabels, fontsize=8.5)
    ax_err.set_ylabel("SRP-PHAT 方位绝对误差 (°)" if is_zh else "Absolute SRP-PHAT Error (°)")
    ax_err.set_title(
        "前 1 s 窗口 SRP-PHAT 定位误差（1° 网格）" if is_zh else "First-1 s SRP-PHAT DOA Error (1° Grid)",
        pad=8, fontsize=11.0,
    )
    for idx_i, (err, est) in enumerate(zip(err_vals, est_vals)):
        est_txt = f"估 {_signed_deg(est, 0)}" if is_zh else f"est {_signed_deg(est, 0)}"
        ax_err.text(
            idx_i, err + 0.08, f"{err:.2f}°\n({est_txt})",
            ha="center", va="bottom", fontsize=8.5, color=INK, linespacing=1.12, zorder=6,
        )

    ax_err.text(
        5.42, 2.86,
        "反例：1.97 m 误差仅 0.60°\n近法线且网格取整偏置小"
        if is_zh
        else "Counterexample: 0.60° at 1.97 m\nnear broadside, small grid rounding",
        ha="right", va="center", fontsize=8.6, color=INK, linespacing=1.22,
        bbox=dict(
            boxstyle="round,pad=0.28,rounding_size=0.16",
            facecolor=TINT_GREEN, edgecolor=GREEN, linewidth=1.05, alpha=0.96,
        ),
        zorder=7,
    )
    ax_err.annotate(
        "",
        xy=(5.0, 1.38),
        xytext=(4.95, 2.38),
        arrowprops=dict(
            arrowstyle="-|>", color=GREEN, linewidth=1.3,
            connectionstyle="arc3,rad=-0.10", shrinkA=2, shrinkB=2, mutation_scale=11,
        ),
        zorder=7,
    )
    add_panel_label(ax_err, "d")

    return fig


def verify_png_dimensions(path: Path) -> tuple[int, int]:
    """Verify saved PNG meets the repository >=1200x1000 px gate."""
    raw = path.read_bytes()
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Not a valid PNG file: {path}")
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    if width < MIN_WIDTH_PX or height < MIN_HEIGHT_PX:
        raise ValueError(
            f"PNG {path} dimensions {width}x{height} below required {MIN_WIDTH_PX}x{MIN_HEIGHT_PX}"
        )
    return width, height


def render_and_save(
    results_path: Path,
    output_path: Path,
    *,
    lang: str = "zh",
    strict_collisions: bool = True,
) -> dict[str, Any]:
    """Render figure, enforce text-collision check, and save 256-color indexed PNG."""
    report, raw_results = load_results_strict(results_path)
    fig = build_room_results_figure(report, lang=lang)
    try:
        issues = check_figure_text_collisions(fig, min_margin_px=2.0, min_overlap_ratio=0.10)
        if issues and strict_collisions:
            summary = "\n".join(f"  - {item['detail']}" for item in issues)
            raise RuntimeError(f"Text collision / bounds check failed ({len(issues)} issues):\n{summary}")

        meta = build_figure_metadata(
            "scripts/redraw_room_results.py",
            output_path.name,
            source_script_path=Path(__file__).resolve(),
            numerical_report_path=results_path,
            extra={
                "Language": lang,
                "ResultsDataSHA256": hashlib.sha256(raw_results).hexdigest(),
            },
        )
        save_book_figure(
            fig,
            output_path,
            dpi=RENDER_DPI,
            quantize=True,
            metadata=meta,
            bbox_inches=None,
            close=False,
        )
    finally:
        plt.close(fig)

    width, height = verify_png_dimensions(output_path)
    digest = hashlib.sha256(output_path.read_bytes()).hexdigest()
    return {
        "output": str(output_path),
        "lang": lang,
        "width_px": width,
        "height_px": height,
        "size_bytes": output_path.stat().st_size,
        "sha256": digest,
        "text_collision_issues": len(issues),
    }


def check_existing_output(results_path: Path, output_path: Path, *, lang: str) -> dict[str, Any]:
    """Read-only check verifying an existing output PNG against current script & RESULTS.json."""
    if not output_path.is_file():
        raise FileNotFoundError(f"Output PNG does not exist: {output_path}")
    width, height = verify_png_dimensions(output_path)
    with Image.open(output_path) as img:
        img.load()
        info = dict(img.info)
    script_sha = hashlib.sha256(Path(__file__).resolve().read_bytes()).hexdigest()
    expected = {
        "SourceScript": "scripts/redraw_room_results.py",
        "SourceScriptDigest": script_sha,
        "Language": lang,
    }
    for key, val in expected.items():
        if info.get(key) != val:
            raise ValueError(f"{output_path}: metadata {key!r} mismatch ({info.get(key)!r} != {val!r})")
    # Also ensure RESULTS.json is readable and valid without modifying anything
    load_results_strict(results_path)
    return {
        "checked": str(output_path),
        "lang": lang,
        "width_px": width,
        "height_px": height,
        "size_bytes": output_path.stat().st_size,
        "sha256": hashlib.sha256(output_path.read_bytes()).hexdigest(),
    }


def update_results_figure_digest_only(results_path: Path, figure_path: Path) -> str:
    """Update ONLY assets.figure.sha256 in RESULTS.json, leaving all simulation data identical."""
    report, _ = load_results_strict(results_path)
    new_sha = hashlib.sha256(figure_path.read_bytes()).hexdigest()
    report["assets"]["figure"]["sha256"] = new_sha
    results_path.write_text(
        json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return new_sha


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("zh", "en"), default="zh", help="figure language (default: zh)")
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS_PATH,
                        help="read-only RESULTS.json path")
    parser.add_argument("--output", type=Path,
                        help="destination PNG path (required unless --apply-sealed is used)")
    parser.add_argument("--check", action="store_true",
                        help="read-only verification of --output metadata, dimensions, and RESULTS.json")
    parser.add_argument("--export-bilingual", action="store_true",
                        help="export both figures/fig_room_results_zh.png and "
                             "figures_en/fig_room_results_en.png read-only from RESULTS.json "
                             "without touching sealed room_audio/ROOM_RESULTS.png")
    parser.add_argument("--apply-sealed", action="store_true",
                        help="EXPLICIT OPT-IN: overwrite sealed room_audio/ROOM_RESULTS.png and "
                             "update ONLY assets.figure.sha256 in room_audio/RESULTS.json")
    args = parser.parse_args()

    if args.apply_sealed and args.check:
        parser.error("--apply-sealed and --check are mutually exclusive")
    if args.export_bilingual and args.apply_sealed:
        parser.error("--export-bilingual and --apply-sealed are mutually exclusive")

    if args.export_bilingual:
        if args.check:
            summaries = {
                "zh": check_existing_output(args.results, DEFAULT_ZH_FIG_PATH, lang="zh"),
                "en": check_existing_output(args.results, DEFAULT_EN_FIG_PATH, lang="en"),
            }
        else:
            summaries = {
                "zh": render_and_save(args.results, DEFAULT_ZH_FIG_PATH, lang="zh"),
                "en": render_and_save(args.results, DEFAULT_EN_FIG_PATH, lang="en"),
            }
        print(json.dumps(summaries, ensure_ascii=False, indent=2))
        return

    if args.apply_sealed:
        output_path = args.output or SEALED_PNG_PATH
        summary = render_and_save(args.results, output_path, lang=args.lang)
        if output_path.resolve() == SEALED_PNG_PATH.resolve():
            summary["results_figure_sha256_updated"] = update_results_figure_digest_only(
                args.results, output_path
            )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return

    if args.output is None:
        parser.error("Please specify --output PATH (or explicit --apply-sealed)")

    if args.output.resolve() == SEALED_PNG_PATH.resolve() and not args.check:
        parser.error(
            "Refusing to overwrite sealed room_audio/ROOM_RESULTS.png without explicit --apply-sealed "
            "(because RESULTS.json binds assets.figure.sha256)."
        )

    if args.check:
        summary = check_existing_output(args.results, args.output, lang=args.lang)
    else:
        summary = render_and_save(args.results, args.output, lang=args.lang)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
