"""Generate Chapter 15 figures (fig80..fig83) and numerical JSON reports.

Run from the repository root after generating tse_audio:
    .venv/bin/python scripts/make_tse_figures.py
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from codes.chapters.ch00.core.audio_samples import read_pcm16
from codes.chapters.ch00.io_contracts import (
    validate_parent_chain,
    validate_report_destination,
    write_json_report,
)
from codes.chapters.ch15.core.av_alignment import (
    av_confidence_gated_mask,
    map_video_to_audio_frames,
)
from codes.chapters.ch15.core.conditional_tse import (
    film_conditioning,
    tse_dual_state_loss,
    zero_overlap_bypass_decision,
)
from codes.chapters.ch15.core.diarization_tsvad import (
    compute_der_components,
    single_label_overlap_der_bound,
    tsvad_spatial_spectral_posterior,
)
from codes.chapters.ch15.core.distance_bubble import (
    broadside_distance_bubble_weights,
    fresnel_distance,
    spherical_ula_steering,
)
from codes.chapters.ch15.examples.generate_tse_audio import DEFAULT_OUTPUT, check_assets
from scripts.plot_style import (
    AMBER,
    BLUE,
    BORDER,
    CHARCOAL,
    GREEN,
    INK,
    MUTED,
    PAPER_BG,
    PURPLE,
    RED,
    TINT_AMBER,
    TINT_BLUE,
    TINT_GREEN,
    TINT_RED,
    add_callout_box,
    apply_book_style,
    check_figure_text_collisions,
    place_top_legend,
    save_book_figure,
    set_clean_suptitle,
)

apply_book_style("zh")

REPORT_DIR = ROOT / "codes/chapters/ch15/reports"
FIG_DIR = ROOT / "figures"

SCRIPT_INPUT_PATHS = (
    "codes/chapters/ch15/core/conditional_tse.py",
    "codes/chapters/ch15/core/distance_bubble.py",
    "codes/chapters/ch15/core/diarization_tsvad.py",
    "codes/chapters/ch15/core/av_alignment.py",
    "codes/chapters/ch15/core/tse_audio.py",
    "codes/chapters/ch15/examples/generate_tse_audio.py",
    "codes/chapters/ch02/core/conventions.py",
    "codes/chapters/ch00/core/audio_samples.py",
    "codes/chapters/ch00/io_contracts.py",
    "scripts/make_figures.py",
    "scripts/make_tse_figures.py",
)


def _exercise_ids(chapter: int, numbers: tuple[int, ...]) -> list[str]:
    """Build Layer-3 JSON exercise identifiers without embedding IDs in figure prose."""
    return [f"E{chapter:02d}-{num:02d}" for num in numbers]


def _sha_file(rel_path: str) -> str:
    source = validate_parent_chain(ROOT / rel_path)
    if not source.is_file():
        raise ValueError(f"missing ordinary figure source: {rel_path}")
    return hashlib.sha256(source.read_bytes()).hexdigest()


def _save_report_and_png(
    fig,
    fig_name: str,
    report_name: str,
    report_payload: dict,
    manifest_sha: str,
) -> None:
    report_path = validate_report_destination(
        REPORT_DIR / report_name, forbidden_roots=(DEFAULT_OUTPUT,)
    )
    destination = validate_report_destination(
        FIG_DIR / fig_name, forbidden_roots=(DEFAULT_OUTPUT,)
    )
    write_json_report(report_path, report_payload, forbidden_roots=(DEFAULT_OUTPUT,))
    os.chmod(report_path, 0o644)
    report_sha = hashlib.sha256(report_path.read_bytes()).hexdigest()

    if fig.get_constrained_layout():
        fig.get_layout_engine().set(w_pad=0.07, h_pad=0.09, wspace=0.05, hspace=0.08)
    issues = check_figure_text_collisions(fig, min_margin_px=2.0, min_overlap_ratio=0.10)
    if issues:
        summary = "; ".join(item["detail"] for item in issues[:5])
        raise RuntimeError(
            f"Text collision / bounds check failed for {fig_name} ({len(issues)} issue(s)): {summary}"
        )
    metadata = {
        "FigureFilename": destination.name,
        "SourceScript": "scripts/make_tse_figures.py",
        "SourceScriptDigest": report_payload["source_sha256"]["scripts/make_tse_figures.py"],
        "GeneratorInputs": json.dumps(report_payload["source_sha256"], sort_keys=True),
        "AudioManifestDigest": manifest_sha,
        "NumericalReportDigest": report_sha,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    validate_report_destination(destination, forbidden_roots=(DEFAULT_OUTPUT,))
    save_book_figure(
        fig,
        destination,
        dpi=150,
        quantize=True,
        metadata=metadata,
        bbox_inches="tight",
        pad_inches=0.12,
        facecolor=PAPER_BG,
        close=True,
    )
    print(destination.relative_to(ROOT))


def _build_fig85(sources: dict[str, str], manifest_sha: str) -> None:
    h_feat = np.array([[1.0, -0.5, 2.0], [0.5, 1.5, -1.0]], dtype=np.float64)
    z_mod = film_conditioning(h_feat, [2.0, 0.5], [-0.5, 0.25])

    v_int = np.array([1.0, -1.0, 1.0, -1.0], dtype=np.float64)
    s_zero = np.zeros(4, dtype=np.float64)
    leak_db_grid = np.linspace(-45.0, 0.0, 91, dtype=np.float64)
    absent_curves = {}
    for tau in (1e-4, 1e-3, 1e-2):
        losses = []
        for l_db in leak_db_grid:
            amp = float(10.0 ** (l_db / 20.0))
            res = tse_dual_state_loss(amp * v_int, s_zero, v_int, tau_floor=tau)
            losses.append(res["loss_db"])
        absent_curves[str(tau)] = losses

    s_ref = np.array([1.0, 1.0, -1.0, -1.0], dtype=np.float64)
    x_mix = s_ref + v_int
    s_base = s_ref + 0.1 * v_int
    alphas = np.linspace(0.2, 2.2, 41, dtype=np.float64)
    neg_sisdr_vals = [
        tse_dual_state_loss(float(a) * s_base, s_ref, x_mix)["loss_db"] for a in alphas
    ]
    waveform_err_db = [
        float(10.0 * np.log10(np.sum((a * s_base - s_ref) ** 2) / np.sum(s_ref ** 2)))
        for a in alphas
    ]

    y_pri = np.array([1.0, 0.0, -1.0, 0.0], dtype=np.float64)
    bypass_single = zero_overlap_bypass_decision(
        y_pri, np.array([0.0, 0.1, 0.0, -0.1]), threshold_db=-18.0
    )
    keep_overlap = zero_overlap_bypass_decision(
        y_pri, np.array([0.0, 0.5, 0.0, -0.5]), threshold_db=-18.0
    )

    report = {
        "figure": 80,
        "exercise_ids": _exercise_ids(15, (1, 2)),
        "source_sha256": sources,
        "audio_manifest_sha256": manifest_sha,
        "film_input": h_feat.tolist(),
        "film_output": z_mod.tolist(),
        "leak_ratio_db_grid": leak_db_grid.tolist(),
        "absent_loss_curves_db": absent_curves,
        "scale_alphas": alphas.tolist(),
        "present_neg_sisdr_db": neg_sisdr_vals,
        "present_waveform_nmse_db": waveform_err_db,
        "bypass_examples": {
            "single_fricative_ratio_db": bypass_single["energy_ratio_db"],
            "single_fricative_bypass": bypass_single["bypass_separation"],
            "dual_overlap_ratio_db": keep_overlap["energy_ratio_db"],
            "dual_overlap_bypass": keep_overlap["bypass_separation"],
        },
        "plot_scope": "deterministic FiLM modulation, dual-state TSE loss curves, scale-invariance check, and single-speaker fricative bypass boundary",
    }

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.8), constrained_layout=True)

    # (a) FiLM affine feature modulation with top-outside legend and compact y-range
    ax = axes[0, 0]
    frames = np.arange(3)
    ax.plot(frames, h_feat[0], "o--", color=BLUE, markersize=6.2, linewidth=1.8, label="原始通道 1")
    ax.plot(frames, z_mod[0], "s-", color=RED, markersize=6.2, linewidth=2.0, label="调制后通道 1")
    ax.plot(frames, h_feat[1], "^:", color=GREEN, markersize=6.8, linewidth=1.8, label="原始通道 2")
    ax.plot(
        frames,
        z_mod[1],
        "d-.",
        color=PURPLE,
        markersize=5.8,
        markerfacecolor="white",
        markeredgewidth=1.6,
        linewidth=1.9,
        label="调制后通道 2",
    )
    ax.set_title("(a) FiLM 通道仿射调制前后特征", pad=46)
    ax.set(
        xlabel="特征帧索引 t",
        ylabel="特征激活值（无量纲）",
        xticks=frames,
        yticks=[-2, -1, 0, 1, 2, 3, 4],
        xlim=(-0.22, 2.22),
        ylim=(-1.95, 3.95),
    )
    ax.legend(
        ncol=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        fontsize=9.2,
        handlelength=1.8,
        columnspacing=1.1,
    )

    # (b) Silent-state energy floor penalty with direct right-margin labels (zero legend overlap)
    ax = axes[0, 1]
    curve_specs = (
        ("0.0001", r"$\tau_{\mathrm{floor}}=10^{-4}$", RED, "-", "o", -40.0),
        ("0.001", r"$\tau_{\mathrm{floor}}=10^{-3}$", BLUE, "--", "s", -30.0),
        ("0.01", r"$\tau_{\mathrm{floor}}=10^{-2}$", GREEN, "-.", "^", -20.0),
    )
    for idx_t, (tau_str, label, color, style, mk, knee_db) in enumerate(curve_specs):
        y_vals = absent_curves[tau_str]
        ax.plot(
            leak_db_grid,
            y_vals,
            style,
            color=color,
            marker=mk,
            markevery=(idx_t * 5, 16),
            markersize=4.5,
            linewidth=1.9,
        )
        ax.plot(knee_db, 10.0 * np.log10(2.0), "o", color=color, markerfacecolor="white", markeredgewidth=1.5, markersize=5.2, zorder=5)
        ax.text(
            1.1,
            y_vals[-1],
            label,
            color=color,
            fontsize=9.2,
            fontweight="semibold",
            ha="left",
            va="center",
        )
    ax.axhline(0.0, color=BORDER, linestyle=":", linewidth=1.1)
    add_callout_box(
        ax,
        "地板拐点 (+3 dB)\n低于地板斜率趋零",
        xy=(-30.0, 3.01),
        xytext=(-44.2, 24.0),
        color=BLUE,
        fontsize=8.8,
        rad=-0.16,
        ha="left",
        va="center",
    )
    ax.set_title("(b) 目标沉默段双态能量地板惩罚", pad=12)
    ax.set(
        xlabel="残余泄漏相对混合能量比 / dB",
        ylabel="沉默态损失 / dB",
        xticks=[-40, -30, -20, -10, 0],
        yticks=[0, 10, 20, 30, 40],
        xlim=(-46.0, 14.5),
        ylim=(-2.0, 43.0),
    )

    # (c) Target-present amplitude scale invariance with compact y-range & outside top legend
    ax = axes[1, 0]
    ax.plot(
        alphas,
        neg_sisdr_vals,
        "-",
        color=BLUE,
        marker="o",
        markevery=8,
        markersize=4.6,
        linewidth=2.0,
        label="尺度不变 −SI-SDR",
    )
    ax.plot(
        alphas,
        waveform_err_db,
        "--",
        color=AMBER,
        marker="s",
        markevery=(4, 8),
        markersize=4.6,
        linewidth=1.9,
        label="逐点波形相对误差（NMSE）",
    )
    ax.axvline(1.0, color=MUTED, linestyle=":", linewidth=1.1, zorder=1)
    ax.text(1.03, 2.8, "无缩放 (α = 1)", color=MUTED, fontsize=8.8, ha="left", va="center")
    ax.set_title("(c) 目标存在段：幅度缩放不变性对比", pad=32)
    ax.set(
        xlabel="输出幅度缩放系数 α",
        ylabel="损失或相对误差 / dB",
        yticks=[-20, -15, -10, -5, 0, 5],
        ylim=(-23.0, 5.2),
    )
    ax.legend(
        ncol=2,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.02),
        fontsize=9.0,
        handlelength=1.7,
        columnspacing=0.9,
    )

    # (d) Zero-overlap bypass threshold with compact [0, 1] y-range & direct labels
    ax = axes[1, 1]
    ratio_grid = np.linspace(-30.0, 0.0, 121, dtype=np.float64)
    sec_gate = (ratio_grid >= -18.0).astype(np.float64)
    ax.axvspan(-30.0, -18.0, color=TINT_GREEN, alpha=0.70, zorder=0)
    ax.axvspan(-18.0, 0.0, color=TINT_BLUE, alpha=0.55, zorder=0)
    ax.step(ratio_grid, sec_gate, where="post", color=CHARCOAL, linewidth=2.2, zorder=3)
    ax.axvline(-18.0, color=RED, linestyle="--", linewidth=1.7, zorder=2)
    ax.plot([-20.0], [0.0], "o", color=GREEN, markeredgecolor="white", markeredgewidth=1.0, markersize=8.5, zorder=5)
    ax.plot(
        [keep_overlap["energy_ratio_db"]],
        [1.0],
        "s",
        color=BLUE,
        markeredgecolor="white",
        markeredgewidth=1.0,
        markersize=8.2,
        zorder=5,
    )
    ax.text(
        -17.2,
        0.52,
        "旁路门限\n−18 dB",
        color=RED,
        fontsize=9.2,
        fontweight="semibold",
        ha="left",
        va="center",
    )
    add_callout_box(
        ax,
        "单人擦音合并\n(−20 dB)",
        xy=(-20.0, 0.04),
        xytext=(-29.2, 0.66),
        color=GREEN,
        fontsize=8.8,
        rad=0.14,
        ha="left",
        va="center",
    )
    add_callout_box(
        ax,
        f"双人重叠保留\n(−{abs(keep_overlap['energy_ratio_db']):.2f} dB)",
        xy=(keep_overlap["energy_ratio_db"], 0.95),
        xytext=(-10.8, 0.34),
        color=BLUE,
        fontsize=8.8,
        rad=-0.14,
        ha="left",
        va="center",
    )
    ax.set_title("(d) 零重叠旁路门限与擦音保护", pad=12)
    ax.set(
        xlabel="次槽对主槽能量比 / dB",
        ylabel="次槽激活状态",
        yticks=[0, 1],
        yticklabels=["0 (合并)", "1 (分离)"],
        xlim=(-30.0, 0.5),
        ylim=(-0.18, 1.28),
    )

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(fig, "条件目标说话人提取：特征调制、沉默态损失与单人旁路保护")
    _save_report_and_png(
        fig,
        "fig80_tse_conditioning_modes.png",
        "figure80_tse_conditioning_modes.json",
        report,
        manifest_sha,
    )


def _build_fig86(manifest: dict, sources: dict[str, str], manifest_sha: str) -> None:
    audio_dir = validate_parent_chain(DEFAULT_OUTPUT)
    radii = np.linspace(0.15, 5.00, 195, dtype=np.float64)
    bub_10 = broadside_distance_bubble_weights(0.10, 0.40, 3430.0, c=343.0, radii_m=radii)
    bub_02_reg = broadside_distance_bubble_weights(0.02, 0.40, 3430.0, c=343.0, reg=5e-4, radii_m=radii)

    w_dsb = np.full(3, 1.0 / 3.0, dtype=np.complex128)
    dsb_rad = [
        float(abs(np.vdot(w_dsb, spherical_ula_steering([-0.10, 0.0, 0.10], float(r), 0.0, 3430.0, c=343.0))) ** 2)
        for r in radii
    ]

    spacings = np.linspace(0.01, 0.15, 29, dtype=np.float64)
    wng_curve = [
        broadside_distance_bubble_weights(float(d), 0.40, 3430.0, c=343.0)["wng_db"]
        for d in spacings
    ]
    fresnel_curve = [fresnel_distance(float(2.0 * d), 3430.0, c=343.0) for d in spacings]

    _ = {
        key: read_pcm16((audio_dir / row["file"]).read_bytes())[1][0]
        for key, row in manifest["samples"].items()
        if row["file"] in ("tse_near_target_ref.wav", "tse_farfield_dsb.wav", "tse_bubble_d10cm.wav", "tse_bubble_d2cm_illcond.wav")
    }
    pcm_nmse = {
        key: manifest["samples"][key]["pcm_measurements"]["pcm_integer_measurements"]["integer_reference_nmse"]
        for key in ("farfield_dsb", "bubble_d10cm", "bubble_d2cm_illcond")
    }

    report = {
        "figure": 81,
        "exercise_ids": _exercise_ids(15, (3, 4, 5, 12)),
        "source_sha256": sources,
        "audio_manifest_sha256": manifest_sha,
        "wav_sha256": {name: rec["sha256"] for name, rec in manifest["files"].items()},
        "exercise_parameters": {"frequency_hz": 3430.0, "small_aperture_regularization": 5e-4},
        "radii_m": radii.tolist(),
        "radial_gain_db": {
            "dsb_d10cm": [float(10.0 * np.log10(max(v, 1e-6))) for v in dsb_rad],
            "bubble_d10cm": [float(10.0 * np.log10(max(v, 1e-6))) for v in bub_10["radial_power_response"]],
            "bubble_d2cm_reg5e4": [float(10.0 * np.log10(max(v, 1e-6))) for v in bub_02_reg["radial_power_response"]],
        },
        "spacings_m": spacings.tolist(),
        "wng_db_vs_spacing": wng_curve,
        "fresnel_m_vs_spacing": fresnel_curve,
        "pcm_integer_nmse": pcm_nmse,
        "limits": manifest["limits"],
    }

    # Plot the companion-audio parameters alongside the 3430 Hz exercise series retained above.
    bub_10_plot = broadside_distance_bubble_weights(0.10, 0.40, 3200.0, c=343.0, radii_m=radii)
    bub_02_plot = broadside_distance_bubble_weights(0.02, 0.40, 3200.0, c=343.0, reg=2e-4, radii_m=radii)
    dsb_db_plot = [
        float(10.0 * np.log10(max(
            abs(np.vdot(w_dsb, spherical_ula_steering([-0.10, 0.0, 0.10], float(r), 0.0, 3200.0, c=343.0))) ** 2,
            1e-6,
        )))
        for r in radii
    ]
    b10_db_plot = [float(10.0 * np.log10(max(v, 1e-6))) for v in bub_10_plot["radial_power_response"]]
    b02_db_plot = [float(10.0 * np.log10(max(v, 1e-6))) for v in bub_02_plot["radial_power_response"]]
    wng_curve_plot = [
        broadside_distance_bubble_weights(float(d), 0.40, 3200.0, c=343.0)["wng_db"]
        for d in spacings
    ]

    bar_keys = ("farfield_dsb", "bubble_d10cm", "bubble_d2cm_illcond")
    bar_labels = ["远场 DSB\n(d=10 cm)", "距离气泡\n(d=10 cm)", "小孔径气泡\n(d=2 cm)"]
    tar_mags, int_mags = [], []
    for k in bar_keys:
        pm = manifest["samples"][k]["pcm_measurements"]
        tp = pm["target_phasor_real_imag"][0]
        ip = pm["interferer_phasor_real_imag"][0]
        tar_mags.append(float(np.hypot(tp[0], tp[1])))
        int_mags.append(float(np.hypot(ip[0], ip[1])))

    report["plotted_data"] = {
        "frequency_hz": 3200.0,
        "interferer_frequency_hz": 2500.0,
        "small_aperture_regularization": 2e-4,
        "radial_gain_db": {
            "dsb_d10cm": dsb_db_plot,
            "bubble_d10cm": b10_db_plot,
            "bubble_d2cm_regularized": b02_db_plot,
        },
        "wng_db_vs_spacing": wng_curve_plot,
        "pcm_tone_peak_amplitude": {
            key: {"target": target, "interferer": interferer}
            for key, target, interferer in zip(bar_keys, tar_mags, int_mags)
        },
    }

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.6), constrained_layout=True)

    # (a) Radial distance response
    ax = axes[0, 0]
    ax.plot(radii, dsb_db_plot, "--", color=RED, marker="s", markevery=(10, 30), markersize=4.5, linewidth=1.8, label="远场 DSB (10 cm)")
    ax.plot(radii, b10_db_plot, "-", color=BLUE, marker="o", markevery=(0, 30), markersize=4.5, linewidth=2.0, label="距离气泡 (10 cm)")
    ax.plot(radii, b02_db_plot, "-.", color=AMBER, marker="^", markevery=(20, 30), markersize=4.8, linewidth=1.8, label=r"正则气泡 (2 cm, $\delta=2\times 10^{-4}$)")
    ax.axvline(0.40, color=GREEN, linestyle=":", linewidth=1.4, zorder=1, label="目标 0.4 m")
    ax.axvline(4.00, color=PURPLE, linestyle=":", linewidth=1.4, zorder=1, label="干扰 4.0 m")
    ax.plot(radii[0], dsb_db_plot[0], "s", color=RED, markersize=5.5, zorder=5)
    add_callout_box(
        ax,
        f"r = 0.15 m: {dsb_db_plot[0]:.1f} dB",
        xy=(radii[0], dsb_db_plot[0]),
        xytext=(0.82, -18.8),
        color=RED,
        fontsize=8.8,
        rad=-0.16,
        ha="left",
        va="center",
    )
    ax.set_title(r"(a) 径向距离响应（3200 Hz，$\delta=2\times 10^{-4}$）")
    ax.set(
        xlabel="声源径向距离 r / m",
        ylabel="功率增益 / dB",
        xlim=(0.05, 5.10),
        ylim=(-24.5, 22.0),
        yticks=[-20, -10, 0, 10, 20],
    )
    ax.legend(
        ncol=2,
        loc="upper right",
        fontsize=8.6,
        handlelength=1.3,
        handletextpad=0.35,
        columnspacing=0.6,
    )

    # (b) Sensor spacing vs WNG
    ax = axes[0, 1]
    wng_10 = broadside_distance_bubble_weights(0.10, 0.40, 3200.0, c=343.0)["wng_db"]
    wng_02 = broadside_distance_bubble_weights(0.02, 0.40, 3200.0, c=343.0)["wng_db"]
    ax.plot(spacings * 100.0, wng_curve_plot, "o-", color=BLUE, markersize=4, linewidth=1.8, label="无正则 WNG")
    ax.plot([10.0, 10.0], [-46.5, wng_10], color=GREEN, linestyle="--", linewidth=1.6, label=f"d=10 cm ({wng_10:.1f} dB)")
    ax.plot([2.0, 2.0], [-46.5, wng_02], color=RED, linestyle="-.", linewidth=1.6, label=f"d=2 cm ({wng_02:.1f} dB)")
    ax.plot([10.0, 2.0], [wng_10, wng_02], "D", color=CHARCOAL, markerfacecolor="white", markeredgewidth=1.5, markersize=6, zorder=5)
    ax.axhline(-10.0, color=MUTED, linestyle=":", linewidth=1.1, zorder=1)
    ax.text(15.2, -11.6, "−10 dB 参考线", ha="right", va="top", color=MUTED, fontsize=9.0)
    ax.set(
        title="(b) 阵元间距与白噪声增益（3200 Hz）",
        xlabel="相邻阵元间距 d / cm",
        ylabel="白噪声增益 WNG / dB",
        xlim=(0.4, 15.6),
        ylim=(-46.5, 10.5),
    )
    ax.legend(loc="lower right")

    # (c) Dual-tone output peak amplitude (physical textbook wording, no Layer-3 PCM jargon)
    ax = axes[1, 0]
    xc = np.arange(3)
    wc = 0.34
    bars_t = ax.bar(
        xc - wc / 2,
        tar_mags,
        width=wc,
        color=BLUE,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        alpha=0.88,
        label="近场目标 (3200 Hz)",
    )
    bars_i = ax.bar(
        xc + wc / 2,
        int_mags,
        width=wc,
        color=RED,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        hatch="//",
        alpha=0.88,
        label="远场干扰 (2500 Hz)",
    )
    ax.axhline(0.16, color=CHARCOAL, linestyle="--", linewidth=1.1, zorder=3, label="输入幅度 0.16")
    for bar, val in zip(bars_t, tar_mags):
        y_txt = max(val, 0.16) + 0.006 if abs(val - 0.16) < 0.015 else val + 0.006
        ax.text(bar.get_x() + bar.get_width() / 2, y_txt, f"{val:.2f}", ha="center", va="bottom", fontsize=9.5)
    for bar, val in zip(bars_i, int_mags):
        y_txt = max(val, 0.16) + 0.006 if abs(val - 0.16) < 0.015 else val + 0.006
        ax.text(bar.get_x() + bar.get_width() / 2, y_txt, f"{val:.2f}", ha="center", va="bottom", fontsize=9.5)
    ax.set(
        title="(c) 近场目标与远场干扰输出峰值幅度",
        xlabel="波束形成方案",
        ylabel="输出正弦峰值幅度",
        xticks=xc,
        xticklabels=bar_labels,
        xlim=(-0.55, 2.55),
        ylim=(0.0, 0.258),
    )
    ax.legend(ncol=2, loc="upper right", fontsize=8.8)

    # (d) Normalized MSE against clean near-field reference (physical textbook wording)
    ax = axes[1, 1]
    bar_vals = [pcm_nmse[k] for k in bar_keys]
    bar_colors = [RED, BLUE, AMBER]
    bar_hatches = ["//", "", "xx"]
    for idx, (val, color, hatch) in enumerate(zip(bar_vals, bar_colors, bar_hatches)):
        ax.bar(idx, val, color=color, edgecolor=CHARCOAL, linewidth=0.85, hatch=hatch, width=0.52, alpha=0.88)
        ax.text(idx, val + 0.07, f"{val:.2f}", ha="center", va="bottom", fontsize=10.2)
    ax.set(
        title="(d) 相对参考波形的归一化均方误差",
        xlabel="波束形成方案",
        ylabel=r"归一化均方误差 $\mathrm{NMSE}$（无量纲）",
        xticks=np.arange(3),
        xticklabels=bar_labels,
        xlim=(-0.55, 2.55),
        ylim=(0.0, 2.75),
    )

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(fig, "近场球面波距离气泡：同向远场抑制与小孔径底噪边界")
    _save_report_and_png(
        fig,
        "fig81_nearfield_distance_bubble.png",
        "figure81_nearfield_distance_bubble.json",
        report,
        manifest_sha,
    )


def _build_fig87(sources: dict[str, str], manifest_sha: str) -> None:
    ref_act = np.array([[1, 1, 1, 1, 0, 0], [0, 0, 1, 1, 1, 0]], dtype=np.int64)
    hyp_oracle_single = np.array([[1, 1, 1, 1, 0, 0], [0, 0, 0, 0, 1, 0]], dtype=np.int64)
    hyp_imperfect = np.array([[1, 1, 1, 0, 1, 0], [0, 0, 0, 1, 0, 1]], dtype=np.int64)
    hyp_over100 = np.array(
        [[0, 0, 0, 0, 1, 1], [0, 0, 1, 0, 1, 1], [1, 1, 0, 0, 1, 1]], dtype=np.int64
    )

    obs_ipd_cos = np.array(
        [[0.95, 0.92, 0.82, 0.80, -0.40, 0.00], [-0.45, -0.40, 0.78, 0.81, 0.94, -0.05]],
        dtype=np.float64,
    )
    emb_sim = np.array(
        [[0.88, 0.86, 0.48, 0.47, 0.12, 0.08], [0.10, 0.14, 0.46, 0.49, 0.89, 0.06]],
        dtype=np.float64,
    )
    post_spec = tsvad_spatial_spectral_posterior(
        obs_ipd_cos, emb_sim, prior=0.5, kappa_sp=0.0, kappa_emb=4.0, tau_emb=0.45
    )
    post_joint = tsvad_spatial_spectral_posterior(
        obs_ipd_cos, emb_sim, prior=0.5, kappa_sp=3.0, tau_sp=0.25, kappa_emb=4.0, tau_emb=0.45
    )

    der_cases = {
        "single_bound": compute_der_components(ref_act, hyp_oracle_single, 0.5),
        "imperfect_2c": compute_der_components(ref_act, hyp_imperfect, 0.5),
        "over_100": compute_der_components(ref_act, hyp_over100, 0.5),
        "tsvad_joint": compute_der_components(ref_act, (post_joint >= 0.5).astype(np.int64), 0.5),
    }
    bound_check = single_label_overlap_der_bound(ref_act, 0.5)

    m_tar_excl = post_joint[0] * (1.0 - post_joint[1])
    m_interf = 1.0 - post_joint[0]

    report = {
        "figure": 82,
        "exercise_ids": _exercise_ids(15, (6, 7, 8, 9, 10)),
        "source_sha256": sources,
        "audio_manifest_sha256": manifest_sha,
        "ref_activity": ref_act.tolist(),
        "single_label_bound": bound_check,
        "der_cases": der_cases,
        "posteriors_spectral_only": post_spec.tolist(),
        "posteriors_joint": post_joint.tolist(),
        "gss_target_exclusive_mask": m_tar_excl.tolist(),
        "gss_interference_mask": m_interf.tolist(),
    }

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.6), constrained_layout=True)

    # Panel (a): 2-lane horizontal RTTM speech-activity Gantt timeline
    ax = axes[0, 0]
    ax.axvspan(1.0, 2.0, color=TINT_RED, alpha=0.85, zorder=0, label="双讲重叠区 (1.0 s)")
    for xv in (0.5, 1.0, 1.5, 2.0, 2.5):
        ax.axvline(xv, color=BORDER, linestyle=":", linewidth=0.9, zorder=1)
    ax.barh(1.0, 2.0, left=0.0, height=0.42, color=BLUE, edgecolor=CHARCOAL, linewidth=0.85, alpha=0.90, zorder=3, label="说话人 1")
    ax.barh(0.0, 1.5, left=1.0, height=0.42, color=AMBER, edgecolor=CHARCOAL, linewidth=0.85, hatch="//", alpha=0.90, zorder=3, label="说话人 2")
    ax.text(0.50, 1.0, "2.0 s", ha="center", va="center", color="white", fontweight=600, fontsize=9.8, zorder=4)
    ax.text(
        2.25,
        0.0,
        "1.5 s",
        ha="center",
        va="center",
        color=INK,
        fontweight=600,
        fontsize=9.5,
        zorder=4,
        bbox=dict(fc=PAPER_BG, ec="none", alpha=0.88, pad=1.2),
    )
    ax.text(1.50, 1.44, "双讲必漏 1.0 s", ha="center", va="center", color=RED, fontsize=9.5, fontweight=600)
    ax.set(
        title="(a) RTTM 双泳道真值活动（总参考 3.5 s）",
        xlabel="会议时间 / s（每帧 0.5 s）",
        yticks=[0.0, 1.0],
        yticklabels=["说话人 2", "说话人 1"],
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
        xlim=(0.0, 3.0),
        ylim=(-0.55, 2.12),
    )
    ax.legend(
        ncol=3,
        loc="upper center",
        fontsize=8.6,
        handlelength=1.15,
        columnspacing=0.65,
        handletextpad=0.35,
    )

    # Panel (b): DER component decomposition
    ax = axes[0, 1]
    case_keys = ("single_bound", "imperfect_2c", "over_100", "tsvad_joint")
    x_pos = np.arange(4)
    miss_pct = [100.0 * der_cases[k]["miss_s"] / 3.5 for k in case_keys]
    fa_pct = [100.0 * der_cases[k]["false_alarm_s"] / 3.5 for k in case_keys]
    conf_pct = [100.0 * der_cases[k]["speaker_confusion_s"] / 3.5 for k in case_keys]
    ax.bar(x_pos, miss_pct, width=0.52, color=BLUE, edgecolor=CHARCOAL, linewidth=0.75, label="漏检 Miss")
    ax.bar(x_pos, fa_pct, width=0.52, bottom=miss_pct, color=RED, edgecolor=CHARCOAL, linewidth=0.75, hatch="///", label="虚警 FA")
    bottom_conf = [m + f for m, f in zip(miss_pct, fa_pct)]
    ax.bar(x_pos, conf_pct, width=0.52, bottom=bottom_conf, color=AMBER, edgecolor=CHARCOAL, linewidth=0.75, hatch="xxx", label="混淆 Conf")
    ax.axhline(100.0, color=CHARCOAL, linestyle="--", linewidth=1.1, label="100% 基准线")
    for idx, k in enumerate(case_keys):
        tot = 100.0 * der_cases[k]["der"]
        ax.text(idx, tot + 3.5, f"{tot:.1f}%", ha="center", fontsize=9.6)
    ax.set(
        title="(b) 四种输出假设的 DER 三分量分解",
        xlabel="日志假设类型",
        ylabel="DER 分量占比 / %",
        xticks=x_pos,
        xticklabels=["单标签\n下界", "含混淆\n双簇", "过触发\n(>100%)", "空谱联合\nTS-VAD"],
        ylim=(0.0, 178.0),
    )
    ax.legend(ncol=2, loc="upper left", fontsize=8.8)

    # Panel (c): TS-VAD posterior recovery
    ax = axes[1, 0]
    frames = np.arange(6)
    ax.plot(frames, post_spec[0], "o--", color=RED, linewidth=1.7, label="仅声纹（说话人 1）")
    ax.plot(frames, post_joint[0], "s-", color=BLUE, linewidth=2.0, label="空谱联合（说话人 1）")
    ax.plot(frames, post_joint[1], "^-.", color=GREEN, linewidth=1.9, label="空谱联合（说话人 2）")
    ax.axhline(0.5, color=MUTED, linestyle=":", linewidth=1.0)
    ax.set_title("(c) 重叠帧上 TS-VAD 后验概率恢复")
    ax.set(
        xlabel=r"帧索引 $\ell$",
        ylabel=r"活动后验概率 $\gamma$",
        xticks=frames,
        yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
        xlim=(-0.25, 5.25),
        ylim=(-0.05, 1.06),
    )
    place_top_legend(
        ax,
        ncol=2,
        pad_title=1.24,
        fontsize=9.2,
        handlelength=1.6,
        columnspacing=0.9,
    )

    # Panel (d): GSS covariance gating weights
    ax = axes[1, 1]
    ax.plot(frames, m_tar_excl, "s-", color=BLUE, linewidth=2.0, label=r"目标独占 $m_{\mathrm{tar}}$")
    ax.plot(frames, m_interf, "o--", color=RED, linewidth=1.8, label=r"干扰加噪 $m_{\mathrm{int}}$")
    ax.plot(frames, post_joint[0], "^:", color=PURPLE, linewidth=1.6, label=r"未排他 $\gamma_1$")
    ax.set_title("(d) GSS 协方差门控权重（提取说话人 1）")
    ax.set(
        xlabel=r"帧索引 $\ell$",
        ylabel="协方差累加帧权重",
        xticks=frames,
        yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
        xlim=(-0.25, 5.25),
        ylim=(-0.05, 1.06),
    )
    place_top_legend(
        ax,
        ncol=2,
        pad_title=1.24,
        fontsize=9.2,
        handlelength=1.6,
        columnspacing=0.9,
    )

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    axes[0, 0].grid(axis="y", visible=False)
    set_clean_suptitle(fig, "多人重叠会议日志：DER 下界、空谱 TS-VAD 与 GSS 掩码")
    _save_report_and_png(
        fig,
        "fig82_diarization_tsvad_gss.png",
        "figure82_diarization_tsvad_gss.json",
        report,
        manifest_sha,
    )


def _build_fig88(sources: dict[str, str], manifest_sha: str) -> None:
    sync_map = map_video_to_audio_frames(15, audio_hop_s=0.016, video_fps=25.0, av_offset_s=0.0)
    lag_map = map_video_to_audio_frames(15, audio_hop_s=0.016, video_fps=25.0, av_offset_s=0.120)

    lags_ms = np.linspace(0.0, 160.0, 33, dtype=np.float64)
    loss_pct = []
    for lag_ms in lags_ms:
        res = map_video_to_audio_frames(
            30,
            audio_hop_s=0.016,
            video_fps=25.0,
            av_offset_s=float(lag_ms / 1000.0),
            onset_frame=10,
            consonant_frames=8,
        )
        loss_pct.append(100.0 * res["onset_audit"]["consonant_loss_fraction"])

    t_frames = np.arange(12)
    alpha_traj = np.array([0.92, 0.90, 0.88, 0.85, 0.55, 0.35, 0.12, 0.05, 0.05, 0.08, 0.65, 0.88])
    m_aud_traj = np.full(12, 0.82, dtype=np.float64)
    m_av_traj = np.array([0.96, 0.95, 0.94, 0.93, 0.72, 0.58, 0.15, 0.04, 0.05, 0.10, 0.78, 0.94])
    m_fused_traj = av_confidence_gated_mask(m_aud_traj, m_av_traj, alpha_traj)

    arch_latency_s = [0.032, 1.20, 4.50]

    report = {
        "figure": 83,
        "exercise_ids": _exercise_ids(15, (11,)),
        "source_sha256": sources,
        "audio_manifest_sha256": manifest_sha,
        "sync_video_indices": sync_map["video_frame_indices"].tolist(),
        "lag120ms_video_indices": lag_map["video_frame_indices"].tolist(),
        "alignment_mode": sync_map["alignment_mode"],
        "audio_decision_times_s": sync_map["audio_decision_times_s"].tolist(),
        "sync_valid_video_mask": sync_map["valid_video_mask"].tolist(),
        "lag120ms_valid_video_mask": lag_map["valid_video_mask"].tolist(),
        "sync_video_arrival_times_s": sync_map["mapped_video_arrival_times_s"].tolist(),
        "lag120ms_video_arrival_times_s": lag_map["mapped_video_arrival_times_s"].tolist(),
        "lags_ms": lags_ms.tolist(),
        "consonant_loss_percent": loss_pct,
        "occlusion_alpha_v": alpha_traj.tolist(),
        "occlusion_mask_av": m_av_traj.tolist(),
        "occlusion_mask_fused": m_fused_traj.tolist(),
        "architecture_chunk_latency_s": dict(zip(["streaming_tse", "chunked_joint", "offline_gss"], arch_latency_s)),
        "architecture_latency_scope": "Assigned teaching budgets; not measured model latency or universal minimum context.",
    }

    fig = plt.figure(figsize=(9.5, 6.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05])
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, :])

    aud_idx = np.arange(15)
    ax_a.step(
        aud_idx,
        np.where(sync_map["valid_video_mask"], sync_map["video_frame_indices"], np.nan),
        where="mid",
        marker="o",
        markersize=4.5,
        color=BLUE,
        linewidth=2.0,
        label="零滞后 (0 ms)",
    )
    ax_a.step(
        aud_idx,
        np.where(lag_map["valid_video_mask"], lag_map["video_frame_indices"], np.nan),
        where="mid",
        marker="s",
        markersize=4.5,
        linestyle="--",
        color=RED,
        linewidth=1.8,
        label="相机滞后 (+120 ms)",
    )
    ax_a.set(
        title="(a) 音频决策时刻关联最近已到达的视频帧",
        xlabel=r"音频 STFT 帧索引 $\ell$",
        ylabel="关联视频曝光帧索引 $m$",
        yticks=range(6),
        ylim=(-0.4, 5.8),
    )
    ax_a.legend(loc="upper left")

    ax_b.plot(lags_ms, loss_pct, "o-", color=RED, markersize=4, linewidth=1.8, label="词首辅音截断率")
    ax_b.axvline(120.0, color=BLUE, linestyle="--", linewidth=1.5, label="+120 ms 滞后 (100%)")
    ax_b.set(
        title="(b) 视觉正滞后引起的词首辅音丢失",
        xlabel=r"视频相对音频滞后 $\Delta t_{\mathrm{av}}$ / ms",
        ylabel="128 ms 词首辅音被抑制比例 / %",
        yticks=[0, 20, 40, 60, 80, 100],
        ylim=(-5.0, 134.0),
    )
    ax_b.legend(loc="upper left")

    ax_c.plot(t_frames, alpha_traj, "^:", color=PURPLE, linewidth=1.7, label=r"视觉置信度 $\alpha_\ell$")
    ax_c.plot(t_frames, m_av_traj, "o--", color=RED, linewidth=1.8, label=r"未门控 $M_{\mathrm{av}}$")
    ax_c.plot(t_frames, m_aud_traj, "-.", color=GREEN, linewidth=1.8, label=r"纯音频基线 $M_{\mathrm{audio}}$")
    ax_c.plot(t_frames, m_fused_traj, "s-", color=BLUE, linewidth=2.1, label=r"门控融合 $M_{\mathrm{fused}}$")
    ax_c.axvspan(6.0, 9.0, color=TINT_AMBER, alpha=0.85, zorder=0, label="手部遮挡嘴唇区")
    ax_c.set_title("(c) 唇部遮挡下的置信度门控平滑回退")
    ax_c.set(
        xlabel=r"时间块索引 $\ell$",
        ylabel="掩码增益或置信度",
        yticks=[0.0, 0.25, 0.5, 0.75, 1.0],
        ylim=(-0.04, 1.08),
    )
    place_top_legend(
        ax_c,
        ncol=3,
        pad_title=1.28,
        fontsize=9.2,
        handlelength=1.5,
        handletextpad=0.4,
        columnspacing=1.0,
    )

    for ax in (ax_a, ax_b, ax_c):
        ax.grid(True)
        ax.set_axisbelow(True)
    set_clean_suptitle(fig, "远场视听多模态对齐：异构帧率、滞后截断与遮挡回退")
    _save_report_and_png(
        fig,
        "fig83_av_asynchrony_occlusion.png",
        "figure83_av_asynchrony_occlusion.json",
        report,
        manifest_sha,
    )


def main() -> int:
    audio_dir = validate_parent_chain(DEFAULT_OUTPUT)
    manifest = check_assets(audio_dir)
    sources = {path: _sha_file(path) for path in SCRIPT_INPUT_PATHS}
    manifest_sha = hashlib.sha256((audio_dir / "MANIFEST.json").read_bytes()).hexdigest()

    _build_fig85(sources, manifest_sha)
    _build_fig86(manifest, sources, manifest_sha)
    _build_fig87(sources, manifest_sha)
    _build_fig88(sources, manifest_sha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
