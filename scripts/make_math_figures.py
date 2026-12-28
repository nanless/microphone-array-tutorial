"""Generate Chapter 0 figures (fig84..fig87) and numerical JSON reports.

Run from the repository root:
    .venv/bin/python scripts/make_math_figures.py
"""
from __future__ import annotations

import hashlib
import json
import math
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

from codes.chapters.ch00.core.chapter00_math import (
    dft_parseval_and_zero_padded_conv_example,
    dft_real_white_noise_pseudo_covariance,
    kalman_joseph_step,
    orthogonal_projection_and_four_subspaces_example,
    periodic_hann_window,
    phasor_delay_and_decibel_budget_example,
    proper_complex_gaussian_and_crlb_example,
    rayleigh_quotient_and_gev_diagonalization_example,
    stft_cola_window_reconstruction_example,
    stft_wola_roundtrip,
    svd_condition_and_tikhonov_loading_example,
    tikhonov_svd_solve,
    vec_kronecker_and_khatri_rao_example,
    wiener_orthogonality_and_kalman_joseph_example,
    wirtinger_lagrange_mvdr_and_lcmv_example,
    woodbury_and_schur_complement_example,
)
from codes.chapters.ch00.io_contracts import (
    validate_parent_chain,
    validate_report_destination,
    write_json_report,
)
from scripts.plot_style import (
    AMBER,
    BLUE,
    BORDER,
    CHARCOAL,
    FS_CALLOUT,
    FS_LEGEND,
    GREEN,
    INK,
    MUTED,
    PAPER_BG,
    PURPLE,
    RED,
    TINT_NEUTRAL,
    add_callout_box,
    apply_book_style,
    check_figure_text_collisions,
    save_book_figure,
    set_clean_suptitle,
)

apply_book_style("zh")

REPORT_DIR = ROOT / "codes/chapters/ch00/reports"
FIG_DIR = ROOT / "figures"

SCRIPT_INPUT_PATHS = (
    "codes/chapters/ch00/core/chapter00_math.py",
    "codes/chapters/ch00/io_contracts.py",
    "codes/chapters/ch02/core/conventions.py",
    "scripts/make_figures.py",
    "scripts/make_math_figures.py",
)

FIGURE_SEED_GAUSSIAN = 20260089


def _exercise_ids(chapter: int, numbers: tuple[int, ...]) -> list[str]:
    """Build Layer-3 JSON exercise identifiers without embedding IDs in figure prose."""
    return [f"E{chapter:02d}-{num:02d}" for num in numbers]


def _sha_file(rel_path: str) -> str:
    source = validate_parent_chain(ROOT / rel_path)
    if not source.is_file():
        raise ValueError(f"missing ordinary figure source: {rel_path}")
    return hashlib.sha256(source.read_bytes()).hexdigest()


def _input_digests() -> dict[str, str]:
    return {path: _sha_file(path) for path in SCRIPT_INPUT_PATHS}


def _save_report_and_png(
    fig,
    fig_filename: str,
    report_filename: str,
    report_payload: dict,
) -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    report_path = validate_report_destination(REPORT_DIR / report_filename)
    dest = validate_report_destination(FIG_DIR / fig_filename)

    write_json_report(report_path, report_payload)
    os.chmod(report_path, 0o644)
    report_sha = hashlib.sha256(validate_parent_chain(report_path).read_bytes()).hexdigest()

    if fig.get_constrained_layout():
        fig.get_layout_engine().set(w_pad=0.07, h_pad=0.09, wspace=0.05, hspace=0.07)
    issues = check_figure_text_collisions(fig, min_margin_px=2.0, min_overlap_ratio=0.10)
    if issues:
        summary = "; ".join(item["detail"] for item in issues[:5])
        raise RuntimeError(
            f"Text collision / bounds check failed for {fig_filename} ({len(issues)} issue(s)): {summary}"
        )
    metadata = {
        "FigureFilename": dest.name,
        "SourceScript": "scripts/make_math_figures.py",
        "SourceScriptDigest": report_payload["source_sha256"]["scripts/make_math_figures.py"],
        "GeneratorInputs": json.dumps(report_payload["source_sha256"], sort_keys=True),
        "NumericalReportDigest": report_sha,
    }
    validate_report_destination(dest)
    save_book_figure(
        fig,
        dest,
        dpi=150,
        quantize=True,
        metadata=metadata,
        bbox_inches="tight",
        pad_inches=0.12,
        facecolor=PAPER_BG,
        close=True,
    )
    print(dest.relative_to(ROOT))


def _build_fig89(sources: dict[str, str]) -> None:
    ex03 = phasor_delay_and_decibel_budget_example()
    ex04 = dft_parseval_and_zero_padded_conv_example()
    ex05 = stft_cola_window_reconstruction_example()

    # Refactored 1x3 layout: removes the phasor panel duplicated by fig116.
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 4.15), constrained_layout=True)

    # (a) Linear phase delay slope across frequencies
    ax = axes[0]
    f_khz = np.linspace(0.0, 4.0, 161)
    f_hz = f_khz * 1000.0
    for tau_us, color, ls, lbl in (
        (62.5, GREEN, "-.", r"$\tau_0 = 62.5\ \mu\mathrm{s}$（1 点）"),
        (125.0, BLUE, "-", r"$\tau_0 = 125\ \mu\mathrm{s}$（2 点）"),
        (250.0, RED, "--", r"$\tau_0 = 250\ \mu\mathrm{s}$（4 点）"),
    ):
        phase_rad = -2.0 * np.pi * f_hz * (tau_us * 1e-6)
        ax.plot(f_khz, phase_rad, color=color, linestyle=ls, linewidth=2.0, label=lbl)
    ax.scatter(
        [0.5, 1.5, 2.5],
        ex03["unwrapped_phases_rad"],
        color=BLUE,
        s=36,
        zorder=4,
        label="三频点采样核验",
    )
    ax.set_title(r"(a) 纯时延相位斜率（$f_s=16\ \mathrm{kHz}$）", fontsize=10.8)
    ax.set(
        xlabel=r"频率 $f$ / kHz",
        ylabel=r"解缠绕相位 $\phi(f)$ / rad",
        xlim=(0.0, 4.0),
        ylim=(-7.65, 0.45),
    )
    ax.legend(loc="lower left", fontsize=8.6, handlelength=1.7, borderpad=0.35)

    # (b) Circular aliasing vs zero-padded linear convolution (offset discrete stem plots)
    ax = axes[1]
    y_lin = ex04["linear_convolution"]
    y_zp = ex04["zero_padded_fft_convolution"]
    y_circ = ex04["circular_convolution_no_pad"]
    n_idx = np.arange(y_lin.size, dtype=float)
    n_circ = np.arange(4, dtype=float)
    ax.axhline(0.0, color=BORDER, linewidth=1.0, zorder=1)
    ax.vlines(n_idx - 0.16, 0.0, y_lin, color=BLUE, linewidth=2.0, zorder=3)
    ax.plot(
        n_idx - 0.16,
        y_lin,
        "o",
        color=BLUE,
        markerfacecolor="white",
        markeredgewidth=1.9,
        markersize=6.6,
        zorder=4,
        label="时域线性卷积（6 点）",
    )
    ax.vlines(n_idx, 0.0, y_zp, color=GREEN, linestyles="--", linewidth=1.8, zorder=3)
    ax.plot(
        n_idx,
        y_zp,
        "s",
        color=GREEN,
        markersize=5.2,
        zorder=4,
        label=r"补零 FFT（$N_{\mathrm{pad}}=8$）",
    )
    ax.vlines(n_circ + 0.16, 0.0, y_circ[:4], color=RED, linestyles="-", linewidth=2.0, zorder=4)
    ax.plot(
        n_circ + 0.16,
        y_circ[:4],
        "^",
        color=RED,
        markersize=5.8,
        zorder=5,
        label=r"未补零循环（$N=4$）",
    )
    add_callout_box(
        ax,
        "尾部 y[4]=0.5\n折回至 n=0",
        xy=(0.16, 1.56),
        xytext=(-0.44, 3.35),
        color=RED,
        fontsize=8.6,
        rad=0.10,
        ha="left",
        va="center",
    )
    ax.set_title("(b) 循环卷积缠绕与补零卷积", fontsize=10.8)
    ax.set(
        xlabel=r"离散采样索引 $n$",
        ylabel=r"序列幅值 $y[n]$",
        xticks=np.arange(6),
        xlim=(-0.58, 5.58),
        ylim=(-2.25, 4.35),
    )
    ax.legend(loc="upper right", fontsize=8.6, handlelength=1.4, borderpad=0.35)

    # (c) COLA / WOLA steady-state denominator comparison
    ax = axes[2]
    n_win = 32
    sig = np.ones(128, dtype=np.float64)
    w_hann = periodic_hann_window(n_win)
    w_sqrt = np.sqrt(w_hann)
    w_rect = np.ones(n_win, dtype=np.float64)
    ola_50 = stft_wola_roundtrip(sig, w_hann, w_rect, n_win // 2)["cola_denominator"][32:96]
    wola_50 = stft_wola_roundtrip(sig, w_sqrt, w_sqrt, n_win // 2)["cola_denominator"][32:96]
    sq_50 = stft_wola_roundtrip(sig, w_hann, w_hann, n_win // 2)["cola_denominator"][32:96]
    sq_75 = stft_wola_roundtrip(sig, w_hann, w_hann, n_win // 4)["cola_denominator"][32:96]
    sample_axis = np.arange(64)
    ax.plot(
        sample_axis,
        ola_50,
        color=BLUE,
        linewidth=2.1,
        marker="o",
        markevery=(0, 10),
        markerfacecolor="none",
        markersize=5.6,
        label="50% 周期汉宁 OLA（1.0）",
    )
    ax.plot(
        sample_axis,
        wola_50,
        color=GREEN,
        linestyle="--",
        linewidth=1.9,
        marker="x",
        markevery=(5, 10),
        markersize=5.6,
        label="50% 开方汉宁 WOLA（1.0）",
    )
    ax.plot(
        sample_axis,
        sq_50,
        color=RED,
        linestyle="-.",
        linewidth=1.9,
        label="50% 平方汉宁（0.50～1.00）",
    )
    ax.plot(
        sample_axis,
        sq_75,
        color=PURPLE,
        linestyle=":",
        linewidth=2.0,
        label="75% 平方汉宁（恒为 1.5）",
    )
    ax.set_title(r"(c) STFT 合成窗分母（$N=32$）", fontsize=10.8)
    ax.set(
        xlabel=r"稳态局部采样索引 $n$",
        ylabel=r"叠加分母增益 $g[n]$",
        xlim=(0, 63),
        ylim=(0.35, 2.88),
    )
    ax.legend(loc="upper center", fontsize=8.6, handlelength=1.6, borderpad=0.35)

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(fig, "时延线性相位斜率、补零线性卷积与 COLA 重叠相加重建")

    report = {
        "figure": 84,
        "exercise_ids": _exercise_ids(0, (3, 4, 5)),
        "source_sha256": sources,
        "anchors": {
            "quadrature_phasor_magnitude": ex03["quadrature_magnitude"],
            "quadrature_phasor_phase_deg": ex03["quadrature_phase_deg"],
            "recovered_group_delay_us": ex03["recovered_group_delay_us"],
            "parseval_energy": ex04["time_energy"],
            "circular_aliasing_l2_error": ex04["circular_aliasing_l2_error"],
            "zero_padded_max_abs_error": ex04["zero_padded_max_abs_error"],
            "hann_50pct_max_abs_error": ex05["hann_ola_50pct"]["steady_max_abs_error"],
            "squared_hann_50pct_ripple": ex05["unnormalized_squared_hann_50pct_counterexample"]["steady_cola_ripple"],
        },
        "scope": "Chapter 0 complex phasor, linear-phase delay, zero-padded FFT convolution, and COLA/WOLA curves",
    }
    _save_report_and_png(
        fig,
        "fig84_complex_phasor_fourier.png",
        "figure84_complex_phasor_fourier.json",
        report,
    )


def _build_fig90(sources: dict[str, str]) -> None:
    ex06 = orthogonal_projection_and_four_subspaces_example()
    ex07 = svd_condition_and_tikhonov_loading_example()
    ex08 = woodbury_and_schur_complement_example()

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.6), constrained_layout=True)

    # (a) Column-space orthogonal decomposition & Pythagoras check
    ax = axes[0, 0]
    u_dir = np.array([2.0, 1.0], dtype=np.float64) / math.sqrt(5.0)
    u_perp = np.array([-u_dir[1], u_dir[0]], dtype=np.float64)
    len_par = math.sqrt(ex06["norm_sq_parallel"])
    len_perp = math.sqrt(ex06["norm_sq_orthogonal"])
    b_par_2d = len_par * u_dir
    b_perp_2d = len_perp * u_perp
    b_2d = b_par_2d + b_perp_2d
    t_line = np.linspace(-0.28, 1.65, 50)
    ax.plot(
        t_line * u_dir[0],
        t_line * u_dir[1],
        color=BLUE,
        linestyle="--",
        linewidth=1.6,
        label=r"列空间 $\mathcal{R}(\mathbf{A})$",
    )
    ax.annotate("", xy=b_2d, xytext=(0.0, 0.0), arrowprops=dict(arrowstyle="->", color=CHARCOAL, lw=2.3))
    ax.annotate("", xy=b_par_2d, xytext=(0.0, 0.0), arrowprops=dict(arrowstyle="->", color=GREEN, lw=2.3))
    ax.annotate("", xy=b_2d, xytext=b_par_2d, arrowprops=dict(arrowstyle="->", color=RED, lw=2.2))
    sq_sz = 0.085
    ra_pts = np.array(
        [
            b_par_2d - sq_sz * u_dir,
            b_par_2d - sq_sz * u_dir + sq_sz * u_perp,
            b_par_2d + sq_sz * u_perp,
        ]
    )
    ax.plot(ra_pts[:, 0], ra_pts[:, 1], color=CHARCOAL, linewidth=1.2)
    ax.text(0.18, 0.82, r"$\vec{b}$", color=CHARCOAL)
    ax.text(0.55, 0.14, r"$\vec{b}_\parallel = \mathbf{P}_{\mathcal{R}(\mathbf{A})}\vec{b}$", color=GREEN)
    ax.text(0.95, 0.96, r"$\vec{b}_\perp \in \mathcal{N}(\mathbf{A}^H)$", color=RED)
    ax.text(
        -0.24,
        1.78,
        f"正交分解能量守恒（$\\|\\vec{{b}}\\|_2^2={ex06['norm_sq_b']:.3f}$）：\n"
        f"$\\|\\vec{{b}}_\\parallel\\|_2^2={ex06['norm_sq_parallel']:.3f},\\ "
        f"\\|\\vec{{b}}_\\perp\\|_2^2={ex06['norm_sq_orthogonal']:.3f}$",
        color=INK,
        fontsize=8.6,
        ha="left",
        va="top",
        bbox=dict(
            boxstyle="round,pad=0.34,rounding_size=0.16",
            fc=TINT_NEUTRAL,
            ec=BORDER,
            linewidth=0.9,
            alpha=0.96,
        ),
    )
    ax.set_aspect("equal", adjustable="box")
    ax.set(
        title="(a) 列空间正交投影与左零空间正交分解",
        xlabel="第一正交基坐标",
        ylabel="第二正交基坐标",
        xlim=(-0.32, 2.02),
        ylim=(-0.22, 1.90),
    )
    ax.legend(loc="lower right")

    # (b) Tikhonov spectral shrinkage factor sigma^2 / (sigma^2 + eps)
    ax = axes[0, 1]
    sig_grid = np.logspace(np.log10(5e-4), np.log10(4e2), 260)
    for eps_val, color, ls in (
        (1e-4, BLUE, "-"),
        (1e-2, GREEN, "--"),
        (1e-1, AMBER, "-."),
        (1.0, RED, ":"),
    ):
        shrink = (sig_grid ** 2) / (sig_grid ** 2 + eps_val)
        ax.semilogx(sig_grid, shrink, color=color, linestyle=ls, linewidth=2.0, label=rf"$\varepsilon = {eps_val:g}$")
    ax.axvline(0.01, color=PURPLE, linestyle=":", linewidth=1.4)
    ax.axvline(10.0, color=CHARCOAL, linestyle=":", linewidth=1.4)
    ax.text(
        7.8e-3,
        0.85,
        r"$\sigma_2=0.01$",
        color=PURPLE,
        ha="right",
        bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8),
    )
    ax.text(
        8.0,
        0.16,
        r"$\sigma_1=10$",
        color=CHARCOAL,
        ha="right",
        bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8),
    )
    ax.set(
        title=r"(b) Tikhonov 谱收缩因子 $\sigma^2/(\sigma^2+\varepsilon)$",
        xlabel=r"奇异值 $\sigma$（对数坐标）",
        ylabel="模态保留权重",
        xlim=(5e-4, 4e2),
        ylim=(-0.03, 1.06),
    )
    ax.legend(loc="center right")

    # (c) Fixed perturbation and shrinkage error under ill-conditioned inversion
    ax = axes[1, 0]
    g_mat = ex07["g_matrix"]
    x_true = np.array([1.0, 0.0], dtype=np.float64)
    y_clean = g_mat @ x_true
    u_mat, _, _ = np.linalg.svd(g_mat)
    delta_y = 0.10 * u_mat[:, 1]
    eps_grid = np.logspace(-6, 2, 161)
    bias_norms, noise_norms, tot_norms = [], [], []
    for eps_v in eps_grid:
        x_clean_est = tikhonov_svd_solve(g_mat, y_clean, float(eps_v))["solution"].real
        x_noisy_est = tikhonov_svd_solve(g_mat, y_clean + delta_y, float(eps_v))["solution"].real
        bias_norms.append(float(np.linalg.norm(x_clean_est - x_true)))
        noise_norms.append(float(np.linalg.norm(x_noisy_est - x_clean_est)))
        tot_norms.append(float(np.linalg.norm(x_noisy_est - x_true)))

    ax.loglog(eps_grid, tot_norms, color=CHARCOAL, linewidth=2.3, label="总估计误差范数")
    ax.loglog(eps_grid, noise_norms, color=RED, linestyle="--", linewidth=1.9, label="固定扰动放大项")
    ax.loglog(eps_grid, bias_norms, color=BLUE, linestyle="-.", linewidth=1.9, label="正则化收缩误差项")
    ax.scatter([0.1], [ex07["tikhonov_error_norm"]], color=GREEN, s=50, zorder=5, label=r"$\varepsilon=0.1$ 选点")
    ax.set(
        title=r"(c) 病态逆（$\kappa_2=1000$）固定扰动与收缩误差",
        xlabel=r"对角加载参数 $\varepsilon$（对数坐标）",
        ylabel="二范数误差",
        xlim=(1e-6, 1e2),
        ylim=(5e-4, 2e1),
    )
    ax.legend(loc="lower left")

    # (d) Woodbury rank-1 interference nulling vs INR
    ax = axes[1, 1]
    inr_db = np.linspace(-10.0, 30.0, 81)
    inr_lin = 10.0 ** (inr_db / 10.0)
    analytic_atten_db = -20.0 * np.log10(1.0 + inr_lin)
    sample_idx = np.linspace(0, 80, 11, dtype=int)
    u_int = np.array([1.0, 1.0j, -1.0], dtype=np.complex128)
    direct_atten_db = []
    for idx in sample_idx:
        sigma_i2 = inr_lin[idx] / 3.0
        r_m = np.eye(3, dtype=np.complex128) + sigma_i2 * np.outer(u_int, u_int.conj())
        ratio = float(np.linalg.norm(np.linalg.solve(r_m, u_int)) / np.linalg.norm(u_int))
        direct_atten_db.append(20.0 * math.log10(ratio))

    ax.plot(
        inr_db,
        analytic_atten_db,
        color=BLUE,
        linewidth=2.1,
        label=r"Woodbury 解析式 $-20\log_{10}(1+\mathrm{INR})$",
    )
    ax.plot(inr_db[sample_idx], direct_atten_db, "o", color=RED, markersize=5, label="直接矩阵求逆采样核验")
    anchor_inr_db = 10.0 * math.log10(6.0)
    anchor_att_db = 20.0 * math.log10(ex08["interferer_attenuation_ratio"])
    ax.scatter([anchor_inr_db], [anchor_att_db], color=GREEN, marker="D", s=56, zorder=5)
    add_callout_box(
        ax,
        "代表算例点\nINR = 7.78 dB → −16.90 dB",
        xy=(anchor_inr_db, anchor_att_db),
        xytext=(9.0, -7.5),
        color=GREEN,
        fontsize=9.0,
        rad=-0.12,
        ha="left",
        va="center",
    )
    ax.set(
        title=r"(d) Woodbury 秩一更新干扰抑制深度（$\sigma_n^2=1$）",
        xlabel="干扰噪声功率比 INR / dB",
        ylabel=r"$\|\mathbf{R}^{-1}\vec{u}\|_2 / \|\mathbf{R}_0^{-1}\vec{u}\|_2$ / dB",
        xlim=(-10.0, 30.0),
        ylim=(-62.0, 6.0),
    )
    ax.legend(loc="lower left")

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(fig, "列空间正交投影分解、奇异值谱、Tikhonov 对角加载与 Woodbury 秩一更新")

    report = {
        "figure": 85,
        "exercise_ids": _exercise_ids(0, (6, 7, 8)),
        "source_sha256": sources,
        "anchors": {
            "norm_sq_b": ex06["norm_sq_b"],
            "norm_sq_parallel": ex06["norm_sq_parallel"],
            "norm_sq_orthogonal": ex06["norm_sq_orthogonal"],
            "condition_number_2": ex07["condition_number_2"],
            "unregularized_error_norm": ex07["unregularized_error_norm"],
            "tikhonov_eps0p1_error_norm": ex07["tikhonov_error_norm"],
            "woodbury_interferer_attenuation_ratio": ex08["interferer_attenuation_ratio"],
            "schur_determinant": ex08["det_via_schur"],
        },
        "scope": "Chapter 0 column-space projection, Tikhonov SVD spectral filtering, and Woodbury rank-1 update",
    }
    _save_report_and_png(
        fig,
        "fig85_subspace_projection_svd.png",
        "figure85_subspace_projection_svd.json",
        report,
    )


def _build_fig91(sources: dict[str, str]) -> None:
    ex09 = rayleigh_quotient_and_gev_diagonalization_example()
    ex10 = vec_kronecker_and_khatri_rao_example()

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.6), constrained_layout=True)

    # (a) Standard Hermitian Rayleigh quotient over 2D unit vectors
    ax = axes[0, 0]
    psi_deg = np.linspace(-90.0, 90.0, 241)
    psi_rad = np.deg2rad(psi_deg)
    rq_std = 2.0 + np.sin(2.0 * psi_rad)
    ax.plot(psi_deg, rq_std, color=BLUE, linewidth=2.2, label=r"瑞利商 $\vec{w}^H\mathbf{R}_{nn}\vec{w}/\vec{w}^H\vec{w}$")
    ax.axhline(3.0, color=RED, linestyle="--", linewidth=1.6, label=r"$\lambda_{\max}=3.0$（$\psi=+45^\circ$）")
    ax.axhline(1.0, color=GREEN, linestyle="-.", linewidth=1.6, label=r"$\lambda_{\min}=1.0$（$\psi=-45^\circ$）")
    ax.scatter([-45.0, 45.0], [1.0, 3.0], color=[GREEN, RED], zorder=5, s=46)
    ax.set(
        title="(a) 厄米矩阵标准瑞利商的极值夹逼轨迹",
        xlabel="实单位权重角 ψ / °",
        ylabel="瑞利商数值",
        xlim=(-90.0, 90.0),
        ylim=(0.65, 4.65),
    )
    ax.legend(loc="upper left")

    # (b) Generalized Rayleigh quotient (GEV SINR) vs complex weight phase/amplitude ratio
    ax = axes[0, 1]
    r_nn = ex09["r_nn"]
    r_ss = ex09["r_ss"]
    phi_deg = np.linspace(-180.0, 180.0, 361)
    gev_eq_amp = []
    for deg in phi_deg:
        w_ph = np.array([1.0, np.exp(1j * math.radians(deg))], dtype=np.complex128)
        num = float(np.vdot(w_ph, r_ss @ w_ph).real)
        den = float(np.vdot(w_ph, r_nn @ w_ph).real)
        gev_eq_amp.append(num / den)
    ax.plot(phi_deg, gev_eq_amp, color=PURPLE, linewidth=2.1, label=r"等幅相位扫描 $[1,\ e^{\mathrm{j}\phi}]^\top$")
    ax.axhline(ex09["max_gev_sinr"], color=RED, linestyle="--", linewidth=1.8, label=r"GEV 全局最优 $\lambda_{\max}=4/3$")
    w_gev_opt = ex09["principal_gev_weight"]
    phi_opt_deg = math.degrees(math.atan2((w_gev_opt[1] / w_gev_opt[0]).imag, (w_gev_opt[1] / w_gev_opt[0]).real))
    ax.scatter(
        [90.0],
        [ex09["unwhitened_matched_sinr"]],
        color=BLUE,
        s=52,
        zorder=5,
        label=r"未白化匹配滤波（$\phi=90^\circ,\ 1.00$）",
    )
    ax.scatter(
        [phi_opt_deg],
        [ex09["max_gev_sinr"]],
        color=RED,
        marker="*",
        s=140,
        zorder=6,
        label=rf"GEV 最优相角（$\phi^\star\approx {phi_opt_deg:.1f}^\circ,\ 4/3$）",
    )
    ax.set(
        title="(b) 广义瑞利商极值与未白化匹配滤波差距",
        xlabel="第二阵元相对相位 φ / °",
        ylabel="广义瑞利商 SINR",
        xlim=(-180.0, 180.0),
        ylim=(-0.05, 2.38),
    )
    ax.legend(loc="upper left")

    # (c) Cholesky whitening geometric ellipse -> unit circle
    ax = axes[1, 0]
    ang = np.linspace(0.0, 2.0 * np.pi, 240)
    unit_circle = np.vstack([np.cos(ang), np.sin(ang)])
    eig_v, eig_q = np.linalg.eigh(r_nn.real)
    r_inv_sqrt = eig_q @ np.diag(1.0 / np.sqrt(eig_v)) @ eig_q.T
    ellipse_pts = r_inv_sqrt @ unit_circle
    ax.plot(
        ellipse_pts[0],
        ellipse_pts[1],
        color=AMBER,
        linewidth=2.1,
        label=r"原权重空间等噪声功率椭圆 $\vec{w}^\top\mathbf{R}_{nn}\vec{w}=1$",
    )
    ax.plot(
        unit_circle[0],
        unit_circle[1],
        color=BLUE,
        linestyle="--",
        linewidth=2.0,
        label=r"白化权重空间单位圆 $\|\tilde{\vec{w}}\|_2=1$（$\tilde{\vec{w}}=\mathbf{L}^\top\vec{w}$）",
    )
    e_plus = np.array([1.0, 1.0], dtype=np.float64) / math.sqrt(2.0)
    e_minus = np.array([-1.0, 1.0], dtype=np.float64) / math.sqrt(2.0)
    tip_plus = (1.0 / math.sqrt(3.0)) * e_plus
    tip_minus = 1.0 * e_minus
    ax.annotate("", xy=tip_plus, xytext=(0.0, 0.0), arrowprops=dict(arrowstyle="->", color=RED, lw=2.1))
    ax.annotate("", xy=tip_minus, xytext=(0.0, 0.0), arrowprops=dict(arrowstyle="->", color=GREEN, lw=2.1))
    add_callout_box(
        ax,
        r"强相关轴 $+45^\circ$" + "\n" + r"半轴 $1/\sqrt{3}\approx 0.58$",
        xy=(tip_plus[0] + 0.04, tip_plus[1] + 0.03),
        xytext=(1.12, 0.72),
        color=RED,
        fontsize=8.5,
        rad=-0.10,
        ha="left",
        va="center",
    )
    add_callout_box(
        ax,
        r"弱相关轴 $-45^\circ$" + "\n" + r"半轴 $1.00$",
        xy=(tip_minus[0] - 0.05, tip_minus[1] + 0.03),
        xytext=(-2.48, 0.80),
        color=GREEN,
        fontsize=8.5,
        rad=0.10,
        ha="left",
        va="center",
    )
    ax.set_aspect("equal", adjustable="box")
    ax.set(
        title="(c) 白化合同变换：权重等噪声功率椭圆化为单位圆",
        xlabel=r"第一通道权重坐标 $w_1$ / $\tilde{w}_1$",
        ylabel=r"第二通道权重坐标 $w_2$ / $\tilde{w}_2$",
        xlim=(-2.62, 2.75),
        ylim=(-2.28, 1.40),
    )
    ax.legend(loc="lower center", fontsize=8.8)

    # (d) Khatri-Rao difference coarray virtual lag multiplicity
    ax = axes[1, 1]
    lags_grid = np.arange(-3, 4)
    sparse_pos = np.array([0, 1, 3])
    ula_pos = np.array([0, 1, 2])
    sparse_counts = [sum(1 for m in sparse_pos for n in sparse_pos if m - n == lg) for lg in lags_grid]
    ula_counts = [sum(1 for m in ula_pos for n in ula_pos if m - n == lg) for lg in lags_grid]
    width = 0.36
    ax.bar(
        lags_grid - 0.5 * width,
        sparse_counts,
        width=width,
        color=BLUE,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        label="稀疏阵 {0,1,3}d（7 个连续滞后）",
    )
    ax.bar(
        lags_grid + 0.5 * width,
        ula_counts,
        width=width,
        color=AMBER,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        hatch="//",
        alpha=0.90,
        label="等距阵 {0,1,2}d（仅 5 个滞后）",
    )
    ax.set(
        title=r"(d) $\mathbf{A}^*\diamond\mathbf{A}$ 差分协同阵虚拟孔径对比",
        xlabel=r"归一化整数空间滞后 $(x_m - x_n) / d$",
        ylabel="协方差元素重数",
        xticks=lags_grid,
        ylim=(0, 4.35),
    )
    ax.legend(loc="upper right")

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(fig, "厄米瑞利商极值轨迹、广义特征值联合对角化与 Khatri–Rao 虚拟孔径展开")

    report = {
        "figure": 86,
        "exercise_ids": _exercise_ids(0, (9, 10)),
        "source_sha256": sources,
        "anchors": {
            "r_nn_eigenvalues": ex09["r_nn_eigenvalues"].tolist(),
            "max_gev_sinr": ex09["max_gev_sinr"],
            "unwhitened_matched_sinr": ex09["unwhitened_matched_sinr"],
            "whitening_sinr_gain_db": ex09["whitening_sinr_gain_db"],
            "sparse_unique_virtual_lags": ex10["num_unique_virtual_lags"],
            "khatri_rao_vec_max_abs_error": ex10["khatri_rao_vec_max_abs_error"],
        },
        "scope": "Chapter 0 Hermitian Rayleigh bounds, GEV Cholesky whitening, and Khatri-Rao difference coarray",
    }
    _save_report_and_png(
        fig,
        "fig86_hermitian_rayleigh_gev.png",
        "figure86_hermitian_rayleigh_gev.json",
        report,
    )


def _build_fig92(sources: dict[str, str]) -> None:
    ex11 = wirtinger_lagrange_mvdr_and_lcmv_example()
    ex13 = proper_complex_gaussian_and_crlb_example()
    ex14 = wiener_orthogonality_and_kalman_joseph_example()

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.8), constrained_layout=True)

    # (a) Wirtinger projected conjugate-gradient descent to MVDR optimum (Frost / PGD)
    ax = axes[0, 0]
    a_tar = np.array([1.0, 1.0, 1.0], dtype=np.complex128)
    a_int = np.array([1.0, 1.0j, -1.0], dtype=np.complex128)
    r_cov = np.eye(3, dtype=np.complex128) + 2.0 * np.outer(a_int, a_int.conj())
    p_perp = np.eye(3, dtype=np.complex128) - np.outer(a_tar, a_tar.conj()) / 3.0
    w_dsb = a_tar / 3.0
    for mu_step, color, ls, mk, lbl in (
        (0.04, AMBER, "-.", "^", r"步长 $\mu = 0.04$"),
        (0.08, BLUE, "-", "o", r"步长 $\mu = 0.08$"),
        (0.16, GREEN, "--", "s", r"步长 $\mu = 0.16$"),
    ):
        w_cur = w_dsb.copy()
        powers = [float(np.vdot(w_cur, r_cov @ w_cur).real)]
        for _ in range(5):
            w_cur = p_perp @ (w_cur - mu_step * (r_cov @ w_cur)) + w_dsb
            powers.append(float(np.vdot(w_cur, r_cov @ w_cur).real))
        ax.plot(np.arange(6), powers, color=color, linestyle=ls, marker=mk, markersize=4.8, linewidth=2.0, label=lbl)

    ax.axhline(ex11["mvdr_output_power"], color=RED, linestyle=":", linewidth=2.0, label="MVDR 闭式下界 7/19 ≈ 0.368")
    ax.axhline(ex11["lcmv_output_power"], color=PURPLE, linestyle="-.", linewidth=1.6, label="LCMV 硬零陷功率 3/8 = 0.375")
    ax.set(
        title=r"(a) Frost 投影 Wirtinger 梯度下降轨迹",
        xlabel=r"迭代步数 $t$",
        ylabel=r"输出功率 $\vec{w}^H\mathbf{R}\vec{w}$",
        xticks=range(0, 6),
        xlim=(0, 5),
        ylim=(0.34, 0.65),
    )
    ax.legend(loc="upper right")

    # (b) Proper circular vs Improper elliptical complex Gaussian scatter & 2-sigma contour
    ax = axes[0, 1]
    rng = np.random.default_rng(FIGURE_SEED_GAUSSIAN)
    n_pts = 260
    z_prop = rng.normal(0.0, math.sqrt(0.5), size=(n_pts, 2))
    cov_imp = np.array([[0.8, 0.2], [0.2, 0.2]], dtype=np.float64)
    chol_imp = np.linalg.cholesky(cov_imp)
    z_imp = (chol_imp @ rng.normal(0.0, 1.0, size=(2, n_pts))).T

    ax.scatter(
        z_prop[:, 0],
        z_prop[:, 1],
        s=12,
        alpha=0.38,
        color=BLUE,
        label=r"圆对称 Proper（$|C_{zz}|=0$，实线 $2\sigma$ 圆）",
    )
    ax.scatter(
        z_imp[:, 0],
        z_imp[:, 1],
        s=12,
        alpha=0.42,
        color=RED,
        marker="^",
        label=r"非圆对称（$|C_{zz}|=0.721$，虚线 $2\sigma$ 椭圆）",
    )
    ang = np.linspace(0.0, 2.0 * np.pi, 200)
    unit_c = np.vstack([np.cos(ang), np.sin(ang)])
    c_prop = 2.0 * math.sqrt(0.5) * unit_c
    c_imp = 2.0 * (chol_imp @ unit_c)
    ax.plot(c_prop[0], c_prop[1], color=BLUE, linewidth=2.0)
    ax.plot(c_imp[0], c_imp[1], color=RED, linestyle="--", linewidth=2.0)
    ax.text(
        0.0,
        -2.42,
        r"$2\sigma$ 等值线（覆盖 $1-e^{-2}\approx 86.5\%$）",
        ha="center",
        va="center",
        fontsize=8.8,
        color=INK,
        bbox=dict(
            boxstyle="round,pad=0.28,rounding_size=0.14",
            fc=TINT_NEUTRAL,
            ec=BORDER,
            linewidth=0.85,
            alpha=0.95,
        ),
    )
    ax.set_aspect("equal", adjustable="box")
    ax.set(
        title=r"(b) 圆对称与非圆对称复高斯分布（含 $2\sigma$ 等值线）",
        xlabel=r"实部 $\mathrm{Re}\{z\}$",
        ylabel=r"虚部 $\mathrm{Im}\{z\}$",
        xlim=(-2.95, 2.95),
        ylim=(-2.88, 3.65),
    )
    ax.legend(loc="upper center", fontsize=8.8, handletextpad=0.35, borderpad=0.35)

    # (c) 8-point real white-noise DFT variance vs pseudo-variance (DC & Nyquist exception)
    ax = axes[1, 0]
    dft_prop = dft_real_white_noise_pseudo_covariance(n_fft=8, sigma2=1.0)
    bins = np.arange(8)
    w_bar = 0.36
    ax.bar(
        bins - 0.5 * w_bar,
        dft_prop["variance_per_bin"],
        width=w_bar,
        color=BLUE,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        label=r"方差 $\mathbb{E}[|X[k]|^2]$",
    )
    ax.bar(
        bins + 0.5 * w_bar,
        np.abs(dft_prop["pseudo_variance_per_bin"]),
        width=w_bar,
        color=AMBER,
        edgecolor=CHARCOAL,
        linewidth=0.75,
        hatch="//",
        label=r"伪协方差模 $|\mathbb{E}[X[k]^2]|$",
    )
    ax.annotate(
        "DC 实频点",
        xy=(0.18, 1.01),
        xytext=(0.45, 1.28),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.3),
        color=AMBER,
        fontsize=9.2,
    )
    ax.annotate(
        "Nyquist 实频点",
        xy=(4.18, 1.01),
        xytext=(4.45, 1.18),
        arrowprops=dict(arrowstyle="-|>", color=AMBER, lw=1.3),
        color=AMBER,
        fontsize=9.2,
    )
    ax.set(
        title="(c) 实白噪声 8 点酉 DFT 的实频点非圆对称性",
        xlabel=r"DFT 频点索引 $k$",
        ylabel="二阶统计矩幅值",
        xticks=bins,
        ylim=(0.0, 1.98),
    )
    ax.legend(loc="upper right")

    # (d) Multi-step Kalman predict vs Joseph posterior variance contraction
    ax = axes[1, 1]
    f_mat = np.array([[1.0, 1.0], [0.0, 1.0]], dtype=np.float64)
    h_mat = np.array([[1.0, 0.0]], dtype=np.float64)
    q_cov = np.diag([0.0, 1.0])
    r_cov_kf = np.array([[3.0]], dtype=np.float64)
    s_cur = np.array([10.0, 2.0], dtype=np.float64)
    p_cur = np.diag([4.0, 1.0])
    obs_seq = [13.5, 14.2, 16.4, 18.1, 20.3, 22.0, 24.1, 26.2]
    pred_vars, post_vars = [], []
    for z_val in obs_seq:
        step_res = kalman_joseph_step(f_mat, h_mat, q_cov, r_cov_kf, s_cur, p_cur, np.array([z_val]))
        pred_vars.append(float(step_res["predicted_cov"][0, 0]))
        post_vars.append(float(step_res["posterior_cov_joseph"][0, 0]))
        s_cur = step_res["posterior_state"]
        p_cur = step_res["posterior_cov_joseph"]

    steps_x = np.arange(1, len(obs_seq) + 1)
    ax.plot(
        steps_x,
        pred_vars,
        "s--",
        color=AMBER,
        linewidth=2.0,
        markersize=5,
        label=r"先验预测方差 $(\mathbf{P}_{t|t-1})_{11}$",
    )
    ax.plot(
        steps_x,
        post_vars,
        "o-",
        color=GREEN,
        linewidth=2.2,
        markersize=6,
        label=r"Joseph 后验方差 $(\mathbf{P}_{t|t})_{11}$",
    )
    ax.axhline(3.0, color=BLUE, linestyle=":", linewidth=1.7, label=r"单帧观测噪声方差 $R = 3.0$")
    add_callout_box(
        ax,
        "第 1 步后验收缩\n5.000 → 1.875",
        xy=(1.05, 1.90),
        xytext=(3.2, 3.85),
        color=GREEN,
        fontsize=9.0,
        rad=0.14,
        ha="left",
        va="center",
    )
    ax.set(
        title="(d) 卡尔曼预测—新息—Joseph 协方差递推",
        xlabel=r"递推帧步 $t$",
        ylabel="位置状态误差方差",
        xticks=steps_x,
        ylim=(0.45, 9.40),
    )
    ax.legend(loc="upper left")

    for ax_i in axes.flat:
        ax_i.grid(True)
        ax_i.set_axisbelow(True)
    set_clean_suptitle(
        fig,
        "Wirtinger 投影梯度下降与复高斯圆对称性\n实频点非圆性与卡尔曼 Joseph 协方差递推",
    )

    report = {
        "figure": 87,
        "exercise_ids": _exercise_ids(0, (11, 13, 14)),
        "source_sha256": sources,
        "seed": FIGURE_SEED_GAUSSIAN,
        "anchors": {
            "mvdr_output_power": ex11["mvdr_output_power"],
            "lcmv_output_power": ex11["lcmv_output_power"],
            "improper_pseudo_variance_abs": ex13["improper_elliptical_case"]["pseudo_variance_abs"],
            "dft_dc_pseudo_variance": ex13["real_dft_8pt_propriety"]["dc_pseudo_variance"],
            "dft_nyquist_pseudo_variance": ex13["real_dft_8pt_propriety"]["nyquist_pseudo_variance"],
            "wiener_mmse": ex14["wiener"]["mmse"],
            "kalman_step1_pred_var0": float(ex14["kalman"]["predicted_cov"][0, 0]),
            "kalman_step1_post_var0": float(ex14["kalman"]["posterior_cov_joseph"][0, 0]),
        },
        "scope": "Chapter 0 Wirtinger projected gradient, proper/improper complex Gaussian & DFT propriety, and Kalman Joseph covariance",
    }
    _save_report_and_png(
        fig,
        "fig87_wirtinger_probability_bayesian.png",
        "figure87_wirtinger_probability_bayesian.json",
        report,
    )


def main() -> int:
    sources = _input_digests()
    _build_fig89(sources)
    _build_fig90(sources)
    _build_fig91(sources)
    _build_fig92(sources)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
