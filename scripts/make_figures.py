# -*- coding: utf-8 -*-
"""生成教程主线插图（除专用专题脚本外的 62 张核心教学图）。

用法（仓库根目录）：
    .venv/bin/python scripts/make_figures.py      # 生成 62 张主线图 → figures/
"""
from pathlib import Path
import hashlib
import json
import platform
import re
import sys

# Direct script execution starts Python's search path in scripts/; the chapter
# kernels live in the repository root and must also resolve in this entry mode.
REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch

try:
    from scripts.code_layout import MAIN_AUDIO_GROUP_CHAPTER, main_audio_manifest_path, main_audio_path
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
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )
except ModuleNotFoundError:  # direct ``python scripts/make_figures.py``
    from code_layout import MAIN_AUDIO_GROUP_CHAPTER, main_audio_manifest_path, main_audio_path
    from plot_style import (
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
        save_book_figure,
        set_clean_suptitle,
        strip_figure_prefix,
    )

# 绘图样式统一接入 scripts/plot_style.py 的暖纸学术视觉基线，不依赖外部运行时状态。
apply_book_style("zh")
plt.rcParams.update({
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "legend.fontsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
})

OUT = Path(__file__).parent.parent / "figures"
OUT.mkdir(exist_ok=True)
CODE_CHAPTERS = OUT.parent / "codes" / "chapters"


def main_audio_file(filename):
    """Resolve a flat published WAV name to its single chapter-owned source."""
    manifest = json.loads(main_audio_manifest_path(CODE_CHAPTERS).read_text(encoding="utf-8"))
    for record in manifest["files"]:
        if record["file"] == filename:
            chapter = MAIN_AUDIO_GROUP_CHAPTER[record["group"]]
            if record.get("chapter") != chapter:
                raise ValueError(f"音频章节归属不符：{filename}")
            return main_audio_path(CODE_CHAPTERS, record["group"], filename)
    raise ValueError(f"主音频清单未列出：{filename}")
C_MAIN, C_BLUE, C_RED, C_GREEN, C_ORANGE, C_PURPLE = INK, BLUE, RED, GREEN, AMBER, PURPLE
# 全局字号约定（统一全书插图）
MAX_FIGURE_WIDTH = 9.5
FS_SUP = 14      # 图题 suptitle
FS_TITLE = 12    # 子图标题
FS_LABEL = 11    # 轴标签 / 主要注释
FS_SMALL = 11    # 图例 / 次要注释
FS_TINY = 11     # 最小注释；最终尺寸下不低于 11 pt

# 每张含随机数据的图使用独立种子。调用顺序变化不会改变其他图片。
FIGURE_SEEDS = {
    "doa_spectrum": 11001,
    "gcc_phat": 12001,
    "tracking": 22001,
    "room_acoustics": 5001,
    "stft_cov": 6001,
    "aec": 18001,
    "wpe": 21001,
}


def source_script_digest():
    """返回本绘图脚本完整字节的 SHA-256，供成品追溯。"""
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def figure_png_metadata():
    """返回稳定的 PNG 文本元数据；有意不写入生成时间。"""
    return {
        "SourceScript": "scripts/make_figures.py",
        "SourceScriptDigest": source_script_digest(),
    }


def _is_continuous_heatmap(fig):
    """判断图像是否含连续伪彩热图或语谱图（保留全彩 RGB，其余走 256 色量化）。"""
    for ax in fig.axes:
        if ax.images:
            return True
        for coll in ax.collections:
            if coll.__class__.__name__ == "QuadMesh":
                return True
    return False


def finalize_figure(fig):
    """统一暖纸画布、去图号前缀、字体下限与边框克制样式。"""
    width, height = fig.get_size_inches()
    if width > MAX_FIGURE_WIDTH:
        fig.set_size_inches(MAX_FIGURE_WIDTH, height * MAX_FIGURE_WIDTH / width)
    fig.patch.set_facecolor(PAPER_BG)
    fig.patch.set_edgecolor("none")
    for ax in fig.axes:
        if ax.get_title():
            ax.set_title(strip_figure_prefix(ax.get_title()), fontsize=max(ax.title.get_fontsize(), FS_TITLE))
        ax.title.set_fontsize(max(ax.title.get_fontsize(), FS_TITLE))
        ax.xaxis.label.set_fontsize(max(ax.xaxis.label.get_fontsize(), FS_LABEL))
        ax.yaxis.label.set_fontsize(max(ax.yaxis.label.get_fontsize(), FS_LABEL))
        has_quadmesh = any(c.__class__.__name__ == "QuadMesh" for c in ax.collections)
        has_ticks = (len(ax.get_xticks()) > 0) or (len(ax.get_yticks()) > 0)
        if ax.axison and "top" in ax.spines and "right" in ax.spines and len(ax.images) == 0 and not has_quadmesh and has_ticks:
            ax.spines["top"].set_visible(False)
            if (ax.yaxis.get_label_position() != "right"
                    and ax.yaxis.get_ticks_position() not in ("right", "both")):
                ax.spines["right"].set_visible(False)
        if not ax.axison:
            ax.set_facecolor(PAPER_BG)
            for patch in ax.patches:
                ec = patch.get_edgecolor()
                if isinstance(ec, tuple) and len(ec) == 4 and ec[:3] == (0.0, 0.0, 0.0) and ec[3] > 0.8:
                    patch.set_edgecolor("#3D454F")
        for text_item in ax.texts:
            text_item.set_fontsize(max(text_item.get_fontsize(), FS_LABEL))
        for legend in ([ax.get_legend()] if ax.get_legend() is not None else []):
            for text_item in legend.get_texts():
                text_item.set_fontsize(max(text_item.get_fontsize(), FS_LABEL))
    if getattr(fig, "_suptitle", None) is not None:
        cleaned_sup = strip_figure_prefix(fig._suptitle.get_text())
        fig._suptitle.set_text(cleaned_sup)
        fig._suptitle.set_fontsize(max(fig._suptitle.get_fontsize(), FS_SUP))
        fig._suptitle.set_color(INK)
    if fig.get_constrained_layout():
        fig.get_layout_engine().set(w_pad=0.06, h_pad=0.09, wspace=0.04, hspace=0.06)
    return fig


def save(fig, name, extra_metadata=None):
    from scripts.figure_report_contracts import REPORT_BY_NUMBER
    metadata = {**figure_png_metadata(), **(extra_metadata or {}),
                "FigureFilename": Path(name).name}
    match = re.match(r"fig(\d+)", Path(name).name)
    contract = REPORT_BY_NUMBER.get(int(match.group(1))) if match else None
    if contract is not None:
        if contract.png_filename != Path(name).name:
            raise ValueError("figure filename differs from the fixed report contract")
        report_path = CODE_CHAPTERS / Path(contract.report_relative).relative_to("codes/chapters")
        digest = hashlib.sha256(report_path.read_bytes()).hexdigest()
        if "NumericalReportDigest" in metadata and metadata["NumericalReportDigest"] != digest:
            raise ValueError("figure report digest differs from the report actually written")
        metadata["NumericalReportDigest"] = digest
    finalize_figure(fig)
    is_continuous = _is_continuous_heatmap(fig)
    save_book_figure(
        fig,
        OUT / name,
        dpi=150,
        quantize=not is_continuous,
        metadata=metadata,
        bbox_inches="tight",
        facecolor=PAPER_BG,
        close=True,
    )
    print("saved", name)


def causal_delay(x, delay):
    """将一维信号延迟整数个采样；开头补零，不做循环移位。"""
    x = np.asarray(x)
    if x.ndim != 1:
        raise ValueError("x 必须是一维信号")
    if not isinstance(delay, (int, np.integer)) or delay < 0:
        raise ValueError("delay 必须是非负整数")
    delayed = np.zeros_like(x)
    if delay == 0:
        delayed[:] = x
    elif delay < len(x):
        delayed[delay:] = x[:-delay]
    return delayed


def wilson_interval(successes, trials, z=1.96):
    """二项比例的 Wilson 区间；返回 0 到 1 之间的下、上界。"""
    if not isinstance(successes, (int, np.integer)) or not isinstance(trials, (int, np.integer)):
        raise ValueError("successes 和 trials 必须为整数")
    if trials <= 0 or successes < 0 or successes > trials or z <= 0:
        raise ValueError("需要 0 <= successes <= trials 且 trials、z 为正")
    p = successes / trials
    denominator = 1 + z ** 2 / trials
    center = (p + z ** 2 / (2 * trials)) / denominator
    half = z * np.sqrt(p * (1 - p) / trials + z ** 2 / (4 * trials ** 2)) / denominator
    return center - half, center + half


def fibonacci_sphere(count):
    """在单位球面上返回确定性的 Fibonacci 近均匀布点。"""
    if not isinstance(count, (int, np.integer)) or count <= 0:
        raise ValueError("count 必须为正整数")
    index = np.arange(count, dtype=float)
    z = 1.0 - 2.0 * (index + 0.5) / count
    azimuth = np.pi * (3.0 - np.sqrt(5.0)) * index
    radius = np.sqrt(np.maximum(0.0, 1.0 - z ** 2))
    return np.column_stack((radius * np.cos(azimuth),
                            radius * np.sin(azimuth), z))


def plane_wave_steering(microphone_positions, source_direction, frequency,
                        sound_speed=343.0, reference_position=None):
    """按本书约定返回远场导向矢量。

    source_direction 从阵列指向声源，声波传播方向与其相反。采用前向傅里叶核
    exp(-j2*pi*f*t) 时，相对参考点的到达时延为 -(r_m-r_ref)^T u/c，
    所以导向相位为 exp(+j2*pi*f*(r_m-r_ref)^T u/c)。
    """
    positions = np.asarray(microphone_positions, dtype=float)
    direction = np.asarray(source_direction, dtype=float)
    if positions.ndim != 2 or direction.shape != (positions.shape[1],):
        raise ValueError("麦克风坐标须为 M×D，source_direction 须为 D 维")
    norm = np.linalg.norm(direction)
    if norm == 0 or sound_speed <= 0 or frequency < 0:
        raise ValueError("方向向量须非零，声速须为正，频率须非负")
    direction = direction / norm
    if reference_position is None:
        reference_position = np.zeros(positions.shape[1])
    relative = positions - np.asarray(reference_position, dtype=float)
    return np.exp(2j * np.pi * frequency * (relative @ direction) / sound_speed)


def ula_steering(element_positions_wavelengths, angles_deg):
    """正横为 0°、正角朝 +x 的 ULA 导向矢量，返回 M×G。"""
    positions = np.asarray(element_positions_wavelengths, dtype=float).reshape(-1)
    angles = np.atleast_1d(np.asarray(angles_deg, dtype=float))
    return np.exp(2j * np.pi * np.outer(positions, np.sin(np.deg2rad(angles))))


def random_decay_rir(t60, fs, rng, drr_db=0.0, duration_factor=1.1):
    """生成单位直达能量、指定 DRR 的随机指数尾说明模型。

    振幅包络在 t=t60 时下降 60 dB；尾长默认取 1.1*t60，
    因此截断前已低于 -60 dB。随机尾在离散采样后重新归一化，使
    sum(tail**2)=10**(-DRR/10)，从而把尾长 T60 与尾能量 DRR 分开。
    """
    if t60 <= 0 or fs <= 0 or duration_factor <= 1.0:
        raise ValueError("t60、fs 必须为正，duration_factor 必须大于 1")
    length = int(np.ceil(duration_factor * t60 * fs)) + 1
    time = np.arange(length) / fs
    if not np.isfinite(drr_db):
        raise ValueError("drr_db 必须为有限数")
    rir = rng.standard_normal(length) * np.exp(-6.91 * time / t60)
    rir[0] = 0.0
    tail_norm = np.linalg.norm(rir)
    if tail_norm == 0:
        raise RuntimeError("随机混响尾能量为零")
    rir *= 10 ** (-drr_db / 20) / tail_norm
    rir[0] = 1.0
    return rir


def fft_convolve_prefix(signal, impulse_response, output_length):
    """用零填充 FFT 计算线性卷积，并返回前 output_length 点。"""
    signal = np.asarray(signal)
    impulse_response = np.asarray(impulse_response)
    if signal.ndim != 1 or impulse_response.ndim != 1:
        raise ValueError("signal 和 impulse_response 必须是一维")
    if not isinstance(output_length, (int, np.integer)) or output_length < 0:
        raise ValueError("output_length 必须为非负整数")
    full_length = signal.size + impulse_response.size - 1
    n_fft = 1 << max(0, (full_length - 1).bit_length())
    result = np.fft.irfft(
        np.fft.rfft(signal, n_fft) * np.fft.rfft(impulse_response, n_fft),
        n_fft)[:full_length]
    return result[:output_length]


def gcc_peak_is_correct(peak_lag, true_delay_samples, tolerance_samples=1):
    """X1*conj(X2) 约定下，第二路延迟 true_delay 时真峰位于负 lag。"""
    return abs(peak_lag + true_delay_samples) <= tolerance_samples


def gcc_peak_contrast(correlation):
    """图13所用峰值对比度：max(g) / median(abs(g))。"""
    correlation = np.asarray(correlation)
    return float(np.max(correlation) /
                 (np.median(np.abs(correlation)) + 1e-12))


def distortionless_weights(covariance, steering, diagonal_loading=0.0):
    """求带对角加载的无失真最小方差权重，并返回绝对加载量。"""
    covariance = np.asarray(covariance, dtype=complex)
    steering = np.asarray(steering, dtype=complex)
    if covariance.shape != (steering.size, steering.size):
        raise ValueError("协方差矩阵尺寸必须与导向矢量一致")
    if diagonal_loading < 0:
        raise ValueError("diagonal_loading 不能为负")
    loading = diagonal_loading * np.trace(covariance).real / steering.size
    loaded = covariance + loading * np.eye(steering.size)
    whitened = np.linalg.solve(loaded, steering)
    weights = whitened / (steering.conj() @ whitened)
    return weights, float(loading)


def gcc_phat_interpolated(x1, x2, fs, interp=16, max_tau=None):
    """用零填充互谱得到插值 GCC-PHAT。

    返回时延轴（秒）、相关序列和最大峰时延。原 FFT 长度覆盖未加权
    线性相关；PHAT 加权后的逆变换仍是周期函数，不保证有限支撑。
    interp 只细化同一周期三角插值，不增加带宽或独立观测信息。
    加长实逆变换时拆分旧 Nyquist 项，并补偿逆变换长度带来的尺度。
    """
    x1 = np.asarray(x1, dtype=float)
    x2 = np.asarray(x2, dtype=float)
    if x1.ndim != 1 or x2.ndim != 1 or x1.size == 0 or x2.size == 0:
        raise ValueError("x1 和 x2 必须是非空一维信号")
    if fs <= 0 or not isinstance(interp, (int, np.integer)) or interp < 1:
        raise ValueError("fs 必须为正数，interp 必须为正整数")
    n_linear = x1.size + x2.size - 1
    n_fft = 1 << int(np.ceil(np.log2(n_linear)))
    cross = np.fft.rfft(x1, n_fft) * np.conj(np.fft.rfft(x2, n_fft))
    phat = cross / np.maximum(np.abs(cross), np.finfo(float).eps)
    n_interp = n_fft * interp
    if interp > 1 and n_fft > 1 and n_fft % 2 == 0:
        # The old self-conjugate Nyquist bin becomes a +/- frequency pair.
        # irfft supplies its negative partner, so each member gets half.
        phat[-1] *= 0.5
    correlation = interp * np.fft.fftshift(np.fft.irfft(phat, n=n_interp))
    lags = (np.arange(n_interp) - n_interp // 2) / (fs * interp)
    if max_tau is not None:
        keep = np.abs(lags) <= max_tau
        lags = lags[keep]
        correlation = correlation[keep]
    peak_tau = float(lags[np.argmax(correlation)])
    return lags, correlation, peak_tau


# ----------------------------------------------------------------------
# 图8 阵列几何形态大全
# ----------------------------------------------------------------------
def fig_geometries():
    fig, grid = plt.subplots(4, 2, figsize=(9.4, 11.4))
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.02, top=0.925, wspace=0.08, hspace=0.22)
    axes = np.array([[grid[0, 0], grid[0, 1], grid[1, 0], grid[1, 1]],
                     [grid[2, 0], grid[2, 1], grid[3, 0], grid[3, 1]]])
    titles = ["(a) 同一双麦基线：端射方向", "(b) 同一双麦基线：正横方向", "(c) 四麦均匀线阵 ULA",
              "(d) 四麦方阵/平面阵", "(e) 圆环六麦 + 中心一麦（共 7 麦）",
              "(f) Fibonacci 近均匀球阵（32 麦）", "(g) 螺旋阵/对数阵（12 麦）", "(h) 分布式/非规则阵（5 节点）"]
    tags = [
        "到达时差最大 / 测角灵敏度低",
        "时差随方位变化最快 / 前后镜像",
        "1D 测角 / 前后镜面对称",
        "360° 水平覆盖 / 阵面两侧有镜像",
        "360° 水平覆盖 / 中心麦补零陷",
        "3D 全空间覆盖 / 球谐处理",
        "多尺度孔径 / 宽带抑栅瓣",
        "大孔径 / 需时钟同步与标定",
    ]
    for ax, t, tag in zip(axes.flat, titles, tags):
        ax.set_title(t, fontsize=FS_TITLE, pad=6)
        ax.set_axis_off()
        ax.add_patch(FancyBboxPatch(
            (0.015, 0.015), 0.97, 0.97, transform=ax.transAxes,
            boxstyle="round,pad=0.012,rounding_size=0.045",
            fc="#FAF9F6", ec="#CFC9BC", lw=1.05, zorder=0, clip_on=False))
        ax.text(0.5, 0.065, tag, transform=ax.transAxes, ha="center", va="bottom",
                fontsize=FS_SMALL, color="#3A424A", zorder=8,
                bbox=dict(fc="#EFECE4", ec="#D5CFC3", boxstyle="round,pad=0.22", lw=0.7))

    # (a) endfire — 所有 2D 子图保持统一宽高比 (dx/dy ≈ 1.65)
    ax = axes[0, 0]
    ax.set_aspect("equal", adjustable="box")
    ax.scatter([-1.8, 1.8], [0.25, 0.25], s=165, c=C_BLUE, zorder=5, marker="o", edgecolors=C_MAIN)
    for x_front in [2.6, 3.3, 4.0, 4.7]:
        ax.plot([x_front, x_front], [-0.65, 1.35], color=C_ORANGE, alpha=0.72, lw=1.35)
    ax.add_patch(FancyArrowPatch(
        (5.25, 0.35), (4.25, 0.35), arrowstyle="-|>", mutation_scale=13,
        color=C_ORANGE, lw=1.5, zorder=6))
    ax.text(1.4, 2.55, "竖线为平面波波前\n沿基线向左传播", ha="center", va="center",
            fontsize=FS_SMALL, color=C_ORANGE)
    ax.set_xlim(-3.4, 5.7); ax.set_ylim(-1.6, 3.9)

    # (b) broadside
    ax = axes[0, 1]
    ax.set_aspect("equal", adjustable="box")
    ax.scatter([-1.8, 1.8], [-0.05, -0.05], s=165, c=C_BLUE, zorder=5, marker="o", edgecolors=C_MAIN)
    for y_front in [0.72, 1.22, 1.72, 2.22, 2.72]:
        ax.plot([-2.8, 2.8], [y_front, y_front], color=C_ORANGE, alpha=0.72, lw=1.35)
    ax.add_patch(FancyArrowPatch(
        (-0.9, 3.65), (-0.9, 2.88), arrowstyle="-|>", mutation_scale=13,
        color=C_ORANGE, lw=1.5, zorder=6))
    ax.text(0.2, 3.35, "横线为波前\n垂直向下传播", ha="left", va="center",
            fontsize=FS_SMALL, color=C_ORANGE)
    ax.set_xlim(-3.4, 5.7); ax.set_ylim(-1.6, 3.9)

    # (c) ULA
    ax = axes[0, 2]
    ax.set_aspect("equal", adjustable="box")
    xs = np.arange(4)
    ax.scatter(xs, np.full(4, 0.15), s=165, c=C_BLUE, zorder=5, edgecolors=C_MAIN)
    for x in xs[1:]:
        ax.annotate("", xy=(x, 0.62), xytext=(x - 1, 0.62),
                    arrowprops=dict(arrowstyle="<->", color=C_MAIN, lw=1.1))
    ax.text(1.5, 0.92, "d（阵元间距）", ha="center", fontsize=FS_SMALL)
    ax.set_xlim(-1.1, 4.1); ax.set_ylim(-1.4, 1.75)

    # (d) square
    ax = axes[0, 3]
    ax.set_aspect("equal", adjustable="box")
    sq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    ax.scatter(*zip(*sq), s=165, c=C_BLUE, zorder=5, edgecolors=C_MAIN)
    ax.add_patch(Circle((0.5, 0.5), np.sqrt(0.5), fill=False, ls="--", color="gray", lw=1.0))
    ax.set_xlim(-1.35, 2.35); ax.set_ylim(-0.78, 1.46)

    # (e) UCA 6+1
    ax = axes[1, 0]
    ax.set_aspect("equal", adjustable="box")
    th = np.linspace(0, 2 * np.pi, 7)[:-1]
    ax.scatter(np.cos(th), np.sin(th) + 0.18, s=155, c=C_BLUE, zorder=5, edgecolors=C_MAIN)
    ax.scatter([0], [0.18], s=240, c=C_RED, zorder=6, marker="*", edgecolors=C_MAIN)
    ax.add_patch(Circle((0, 0.18), 1, fill=False, ls="--", color="gray", lw=1.0))
    ax.text(2.45, 1.05, "红★为中心麦", ha="right", va="center", fontsize=FS_SMALL, color=C_RED)
    ax.set_xlim(-2.65, 2.65); ax.set_ylim(-1.72, 1.49)

    # (f) spherical — 在卡片框内叠加透明 3D 球面子轴
    card_f = axes[1, 1]
    bbox_f = card_f.get_position()
    ax3d = fig.add_axes([bbox_f.x0 + 0.06 * bbox_f.width, bbox_f.y0 + 0.18 * bbox_f.height,
                         0.88 * bbox_f.width, 0.78 * bbox_f.height], projection="3d")
    ax3d.patch.set_alpha(0.0)
    u = fibonacci_sphere(32)
    ax3d.scatter(u[:, 0], u[:, 1], u[:, 2], s=55, c=C_BLUE, edgecolors=C_MAIN, lw=0.4, depthshade=False)
    phi, theta = np.mgrid[0:np.pi:18j, 0:2 * np.pi:18j]
    ax3d.plot_wireframe(np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta),
                        np.cos(phi), color="gray", alpha=0.45, lw=0.55)
    ax3d.set_box_aspect((1, 1, 1)); ax3d.set_axis_off()

    # (g) spiral —— 真对数螺旋：r_k = r0·a^k，等角度递增
    ax = axes[1, 2]
    ax.set_aspect("equal", adjustable="box")
    k = np.arange(12)
    th_g = k * np.deg2rad(42)
    r_g = 0.13 * 1.21 ** k
    tt_g = np.linspace(0, th_g[-1], 300)
    ax.plot(0.13 * 1.21 ** (tt_g / np.deg2rad(42)) * np.cos(tt_g),
            0.13 * 1.21 ** (tt_g / np.deg2rad(42)) * np.sin(tt_g) + 0.18,
            ls="--", color="gray", lw=0.9, alpha=0.8)
    ax.scatter(r_g * np.cos(th_g), r_g * np.sin(th_g) + 0.18,
               s=np.linspace(45, 115, len(k)), c=C_BLUE, zorder=5, edgecolors=C_MAIN)
    ax.text(-2.35, 1.15, "对数螺旋\n$r_k=r_0\\,a^k$", ha="left", va="top", fontsize=FS_SMALL, color=C_MAIN)
    ax.set_xlim(-2.65, 2.65); ax.set_ylim(-1.72, 1.49)

    # (h) distributed
    ax = axes[1, 3]
    ax.set_aspect("equal", adjustable="box")
    pts = np.array([[0, 0.25], [3, 0.75], [1.2, 2.65], [-1, 1.95], [2, 2.95]])
    ax.scatter(pts[:, 0], pts[:, 1], s=155, c=C_BLUE, zorder=5, edgecolors=C_MAIN)
    conv = pts[np.argsort(np.arctan2(pts[:, 1] - pts[:, 1].mean(), pts[:, 0] - pts[:, 0].mean()))]
    ax.plot(*np.vstack([conv, conv[0]]).T, ls="--", color="gray", lw=1.0)
    ax.set_xlim(-2.5, 4.7); ax.set_ylim(-1.05, 3.31)

    fig.suptitle("常见麦克风阵列几何形态与空间覆盖特性", fontsize=FS_SUP, y=0.985)
    save(fig, "fig08_geometries.png")


# ----------------------------------------------------------------------
# 图3 近场球面波 vs 远场平面波
# ----------------------------------------------------------------------
def fig_near_far_field():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.2))
    ax = axes[0]
    # 偏轴声源使三条传播距离不同；坐标只用于几何示意，不代表米。
    src = (0.7, 3.4)
    mic_x = (-0.9, 0.0, 0.9)
    ax.scatter(*src, marker="*", s=380, c=C_RED, zorder=6, edgecolors="k")
    ax.annotate("近场点声源", xy=src, xytext=(1.05, 3.95), fontsize=FS_LABEL, color=C_RED)
    th = np.linspace(np.pi + 0.32, 2 * np.pi - 0.32, 180)
    for rr in [0.70, 1.35, 2.00, 2.65, 3.30]:
        ax.plot(src[0] + rr * np.cos(th), src[1] + rr * np.sin(th),
                color=C_BLUE, alpha=0.52, lw=1.35, zorder=1)
    ray_label_pos = [(-0.56, 1.55), (0.54, 1.32), (1.16, 1.55)]
    for i, (mx, (lx, ly)) in enumerate(zip(mic_x, ray_label_pos), start=1):
        ax.plot([src[0], mx], [src[1], 0], color=C_ORANGE,
                ls="--", lw=1.4, alpha=0.90, zorder=2)
        ax.text(lx, ly, rf"$r_{i}$", ha="center", va="center",
                fontsize=FS_SMALL, color=C_ORANGE, zorder=7,
                bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.0))
        ax.text(mx, -0.34, f"麦{i}", ha="center", va="top",
                fontsize=FS_SMALL, color=C_GREEN)
    ax.scatter(mic_x, [0, 0, 0], s=145, c=C_GREEN, zorder=6, edgecolors="k")
    ax.text(-3.25, 5.55, "$r_1 > r_2 > r_3$\n→ 幅度差 + 相位差",
            ha="left", va="top", fontsize=FS_LABEL, color=C_GREEN,
            bbox=dict(fc="white", ec="#DDD8CE", alpha=0.94, pad=2.5))
    ax.set_title("(a) 近场模型：球面波，响应依赖距离与方向", fontsize=FS_TITLE)
    ax.set_xlim(-3.5, 3.3); ax.set_ylim(-1.1, 5.9); ax.set_aspect("equal")

    ax = axes[1]
    # 斜入射平面波：传播方向 245°（声源在右上 65°，自正横起算 θ=25°）
    u = np.array([np.cos(np.deg2rad(245)), np.sin(np.deg2rad(245))])  # 传播方向
    w = np.array([-u[1], u[0]])                                       # 波前方向
    for k in range(5):
        c0 = np.array([1.95, 3.55]) + k * 0.85 * u
        p1 = c0 - (1.45 if k < 4 else 1.85) * w
        p2 = c0 + 1.65 * w
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_BLUE, alpha=0.58, lw=1.4, zorder=1)
    for off in (-0.85, 0.0, 0.85):
        base = np.array([2.05, 3.92]) + off * w
        ax.annotate("", xy=tuple(base + 0.95 * u), xytext=tuple(base),
                    arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.7), zorder=5)
    ax.scatter(mic_x, [0, 0, 0], s=145, c=C_GREEN, zorder=6, edgecolors="k")
    for i, mx in enumerate(mic_x, start=1):
        ax.text(mx, -0.34, f"麦{i}", ha="center", va="top",
                fontsize=FS_SMALL, color=C_GREEN)
    ax.text(-3.30, 5.65, "远场平面波（斜入射）", fontsize=FS_LABEL, color=C_RED,
            ha="left", va="top", zorder=7)
    ax.text(-3.30, 4.92, "波前先后到达各麦\n→ 仅有相位差（时延）", fontsize=FS_SMALL,
            color=C_GREEN, ha="left", va="top", zorder=7)
    ax.text(-3.30, 3.52, "相位曲率判据：$r > 2D^2/\\lambda$\n"
            r"且需满足 $r \gg D$（忽略幅度差）", fontsize=FS_SMALL, color=C_RED,
            ha="left", va="top", zorder=7,
            bbox=dict(fc="white", ec="#DDD8CE", alpha=0.96, pad=2.2))
    ax.set_title("(b) 远场模型：平面波近似", fontsize=FS_TITLE)
    ax.set_xlim(-3.5, 3.3); ax.set_ylim(-1.1, 5.9); ax.set_aspect("equal")
    for ax_i in axes:
        ax_i.set_xticks([]); ax_i.set_yticks([])
        for sp in ax_i.spines.values():
            sp.set_visible(True)
            sp.set_edgecolor("#D2CCC0")
            sp.set_linewidth(0.95)
    fig.suptitle("近场与远场声场模型", fontsize=FS_SUP, y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "fig03_near_far_field.png")


# ----------------------------------------------------------------------
# 图16：三条曲线使用两种阵距，图内直接标明比较条件。
# ----------------------------------------------------------------------
def beam_pattern_comparison():
    """图16的固定总体协方差；返回权重/几何，不把有限INR当硬零陷。"""
    channels = 8
    centered = np.arange(channels) - (channels - 1) / 2
    spacing = 0.5
    target = ula_steering(spacing * centered, 0)[:, 0]
    interferer = ula_steering(spacing * centered, 20)[:, 0]
    covariance = np.eye(channels) + 10 * np.outer(interferer, interferer.conj())
    mvdr, _ = distortionless_weights(covariance, target)
    sd_spacing = 0.2
    diffuse = np.sinc(2 * sd_spacing * np.abs(np.subtract.outer(centered, centered)))
    sd, _ = distortionless_weights(diffuse, target, diagonal_loading=1e-6)
    return centered, [
        ("DSB：d=0.5λ", target / channels, spacing, C_BLUE, "-"),
        ("MVDR：d=0.5λ", mvdr, spacing, C_RED, "--"),
        ("超指向：d=0.2λ", sd, sd_spacing, C_GREEN, ":"),
    ]


def fig_beampatterns():
    centered, curves = beam_pattern_comparison()
    dsb_weight = curves[0][1]
    mvdr_weight = curves[1][1]
    sd_weight = curves[2][1]
    angles = np.linspace(-90, 90, 721)
    radians = np.deg2rad(angles)
    interferer_rad = np.deg2rad(20.0)
    interferer = ula_steering(0.5 * centered, 20)[:, 0]
    rejection = 20 * np.log10(abs(np.vdot(mvdr_weight, interferer)))

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 5.1), subplot_kw={"polar": True})
    panel_specs = [
        (
            "(a) d = 0.5λ（8 麦）：DSB 与 MVDR",
            [
                ("DSB（同孔径基准）", dsb_weight, 0.5, C_BLUE, "-"),
                ("MVDR（d=0.5λ，INR=10）", mvdr_weight, 0.5, C_RED, "--"),
            ],
        ),
        (
            "(b) d = 0.2λ（8 麦）：DSB 与超指向",
            [
                ("DSB（同孔径基准）", dsb_weight, 0.2, C_BLUE, "-"),
                (r"超指向（d=0.2λ，加载 $10^{-6}$）", sd_weight, 0.2, C_GREEN, "-."),
            ],
        ),
    ]
    legend_handles = {}
    for panel, (ax, (title, panel_curves)) in enumerate(zip(axes, panel_specs)):
        for label, weight, spacing, color, style in panel_curves:
            gain = np.abs(weight.conj() @ ula_steering(spacing * centered, angles))
            gain_db = np.maximum(20 * np.log10(np.maximum(gain, 1e-12)), -40.0) + 40.0
            (line,) = ax.plot(radians, gain_db, color=color, ls=style, lw=2.1, label=label)
            legend_handles.setdefault(label, line)
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)  # +y broadside -> +x: positive angles to the right.
        ax.set_thetamin(-90)
        ax.set_thetamax(90)
        ax.set_thetagrids([-90, -60, -30, 0, 30, 60, 90])
        ax.set_rlim(0, 42)
        ax.set_rgrids([0, 20, 40], ["−40", "−20", "0 dB"], angle=-62, fontsize=11)
        ax.set_title(title, pad=22, fontsize=FS_TITLE)

    # Panel (a): mark the finite gain toward the interferer at +20 degrees.
    ax0 = axes[0]
    ax0.plot([interferer_rad, interferer_rad], [0, 42], color=C_RED, ls=":", lw=1.4, alpha=0.85)
    ax0.plot([interferer_rad], [41.0], marker="v", color=C_RED, ms=7, clip_on=False, zorder=6)
    ax0.annotate(
        f"+20° 干扰方向响应\n({rejection:.1f} dB)",
        xy=(interferer_rad, 42.0),
        xytext=(np.deg2rad(27), 48.0),
        color=C_RED,
        fontsize=FS_SMALL,
        ha="left",
        va="bottom",
        annotation_clip=False,
    )

    # Panel (b): highlight main-lobe narrowing vs equal-aperture DSB
    ax1 = axes[1]
    ax1.annotate(
        "同孔径下主瓣\n显著变窄",
        xy=(np.deg2rad(16), 34.0),
        xytext=(np.deg2rad(42), 45.5),
        color=C_GREEN,
        fontsize=FS_SMALL,
        ha="left",
        va="bottom",
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3),
        annotation_clip=False,
    )

    fig.legend(
        list(legend_handles.values()),
        list(legend_handles.keys()),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.03),
        ncol=3,
        frameon=True,
        fontsize=11,
    )
    fig.suptitle("两种阵距的 8 麦线阵方向图（dB，0° 归一化）", fontsize=FS_SUP, y=0.97)
    fig.subplots_adjust(left=0.04, right=0.96, bottom=0.14, top=0.82, wspace=0.26)
    save(fig, "fig16_beampattern.png")


# ----------------------------------------------------------------------
# 图11 DOA空间谱对比: Bartlett vs Capon vs MUSIC
# ----------------------------------------------------------------------
def bartlett_spectrum(covariance, steering_vectors):
    """计算 Bartlett 空间谱 a^H R a。

    covariance 为 M×M 复协方差矩阵，steering_vectors 为 M×G，
    返回 G 个实值。不在此函数内归一化，便于单元测试核对二次型。
    """
    covariance = np.asarray(covariance)
    steering_vectors = np.asarray(steering_vectors)
    return np.einsum(
        "mg,mn,ng->g", steering_vectors.conj(), covariance,
        steering_vectors).real


def capon_spectrum(covariance, steering_vectors, relative_loading=1e-6):
    """计算带相对对角加载的 Capon 谱，并返回实际加载量。

    加载量按 ``relative_loading * trace(R) / M`` 定义，因此协方差整体缩放时，
    归一化空间谱不变。这里用线性方程求解，避免显式求逆。
    """
    covariance = np.asarray(covariance)
    steering_vectors = np.asarray(steering_vectors)
    if covariance.ndim != 2 or covariance.shape[0] != covariance.shape[1]:
        raise ValueError("covariance 必须是方阵")
    if (steering_vectors.ndim != 2
            or steering_vectors.shape[0] != covariance.shape[0]):
        raise ValueError("steering_vectors 必须为 M×G，且 M 与 covariance 一致")
    if not np.isfinite(relative_loading) or relative_loading < 0:
        raise ValueError("relative_loading 必须是非负有限数")
    scale = float(np.trace(covariance).real / covariance.shape[0])
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("covariance 的平均对角功率必须为正且有限")
    loading = relative_loading * scale
    loaded = covariance + loading * np.eye(covariance.shape[0])
    try:
        solved = np.linalg.solve(loaded, steering_vectors)
    except np.linalg.LinAlgError as error:
        raise np.linalg.LinAlgError(
            "Capon 协方差奇异；请使用正的 relative_loading 或改进协方差估计") from error
    denominator = np.einsum(
        "mg,mg->g", steering_vectors.conj(), solved).real
    if np.any(denominator <= 0) or not np.all(np.isfinite(denominator)):
        raise ValueError("Capon 分母必须为正且有限")
    return 1.0 / denominator, loading


def fig_doa_spectrum():
    rng = np.random.default_rng(FIGURE_SEEDS["doa_spectrum"])
    M, d = 8, 0.5
    srcs = [-20, 30]
    snr_db, snaps = 20, 400
    m = np.arange(M) - (M - 1) / 2
    A = ula_steering(d * m, srcs)
    # 每个源为单位复功率；snr_db 定义为“每阵元总信号功率 / 噪声功率”。
    sig = (rng.normal(size=(2, snaps)) + 1j * rng.normal(size=(2, snaps))) / np.sqrt(2)
    signal_power_per_sensor = len(srcs)
    noise_power = signal_power_per_sensor / (10 ** (snr_db / 10))
    noise = np.sqrt(noise_power / 2) * (
        rng.normal(size=(M, snaps)) + 1j * rng.normal(size=(M, snaps)))
    X = A @ sig + noise
    R = X @ X.conj().T / snaps
    th = np.linspace(-90, 90, 1801)
    Av = ula_steering(d * m, th)  # M x grid
    bart = bartlett_spectrum(R, Av)
    bart /= bart.max()
    capon, _ = capon_spectrum(R, Av, relative_loading=1e-6)
    capon /= capon.max()
    evals, evecs = np.linalg.eigh(R)
    music_source_count = 2  # 此图把真实源数作为 MUSIC 的已知输入。
    En = evecs[:, :M - music_source_count]
    music = 1 / np.sum(np.abs(En.conj().T @ Av) ** 2, axis=0)
    music_db = 10 * np.log10(music / music.max())
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 9.0))
    axes[0].plot(th, 10 * np.log10(bart + 1e-6), color=C_BLUE, alpha=0.85, lw=1.4, label="Bartlett (常规BF)")
    axes[0].plot(th, 10 * np.log10(capon + 1e-6), color=C_RED, ls="--", lw=2.2, label="Capon/MVDR 谱")
    for s in srcs:
        axes[0].axvline(s, color="0.55", ls="--", lw=1.2, alpha=0.9)
        axes[0].plot(s, 2.2, marker=11, color="0.45", ms=10)
        tx = -44 if s < 0 else 52
        axes[0].annotate(f"真源{s}°", xy=(s, -3), xytext=(tx, -9), fontsize=FS_SMALL,
                         ha="center", bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                         arrowprops=dict(arrowstyle="->", color="k", lw=0.8))
    axes[0].set_ylim(-40, 3); axes[0].set_xlabel("角度 (°)"); axes[0].set_ylabel("归一化功率 (dB)")
    axes[0].legend(loc="upper right", fontsize=FS_SMALL); axes[0].set_title("(a) 波束扫描类空间谱", fontsize=12); axes[0].grid(ls=":", alpha=0.5)
    axes[1].plot(th, music_db, color=C_GREEN, lw=1.6, label="MUSIC")
    for s in srcs:
        axes[1].axvline(s, color="0.55", ls="--", lw=1.2, alpha=0.9)
        axes[1].plot(s, 2.2, marker=11, color="0.45", ms=10)
        tx = -44 if s < 0 else 52
        axes[1].annotate(f"真源{s}°", xy=(s, -3), xytext=(tx, -8), fontsize=FS_SMALL,
                         ha="center", bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                         arrowprops=dict(arrowstyle="->", color="k", lw=0.8))
    axes[1].set_ylim(-45, 3); axes[1].set_xlabel("角度 (°)"); axes[1].set_ylabel("按自身峰值归一的伪谱 (dB)")
    axes[1].text(0.5, 0.54, "峰高不等于源功率\n只比较峰位与谱形", transform=axes[1].transAxes,
                 fontsize=FS_SMALL, color=C_RED, ha="center",
                 bbox=dict(fc="white", ec=C_RED, lw=0.7, alpha=0.92, boxstyle="round,pad=0.3"))
    axes[1].legend(loc="upper right", fontsize=FS_SMALL); axes[1].set_title(f"(b) MUSIC（指定 K={music_source_count}）伪谱", fontsize=12); axes[1].grid(ls=":", alpha=0.5)
    fig.suptitle("两信号源（−20°, 30°）的 DOA 空间谱估计对比", fontsize=FS_SUP)
    fig.tight_layout()
    save(fig, "fig11_doa_spectrum.png")


# ----------------------------------------------------------------------
# 图12 GCC-PHAT 原理
# ----------------------------------------------------------------------
def fig_gcc_phat():
    """重新设计：d=4 cm、θ=30°（自正横起算）→ τ=d·sinθ/c≈58.3 μs≈0.93 采样点@16kHz，
    正好演示 GCC-PHAT 的亚采样（分数倍采样点）时延估计能力。"""
    rng = np.random.default_rng(FIGURE_SEEDS["gcc_phat"])
    fs = 16000
    c = 343.0
    d = 0.04
    theta_deg = 30.0
    tau_true = d * np.sin(np.deg2rad(theta_deg)) / c          # ≈ 58.3 μs
    n = 4096
    # 带限噪声源（300 Hz ~ 6 kHz）
    sig = rng.standard_normal(n)
    S0 = np.fft.rfft(sig)
    fr = np.fft.rfftfreq(n, 1 / fs)
    S0[(fr > 6000) | (fr < 300)] = 0
    sig = np.fft.irfft(S0)
    sig /= np.max(np.abs(sig))
    # 分数倍采样点延迟：频域相位斜坡
    F0 = np.fft.rfft(sig)
    x1 = np.fft.irfft(F0 * np.exp(-2j * np.pi * fr * tau_true)) + 0.05 * rng.standard_normal(n)
    x2 = sig + 0.05 * rng.standard_normal(n)
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 10.5),
                             gridspec_kw={"height_ratios": [1, 1, 0.8]})
    # (a) 两路信号：叠加 16× 频域 sinc 过采样连续波形，直观呈现 58.3 μs 亚采样延迟
    ax = axes[0]
    t0 = 2.0e-3
    m = (np.arange(n) / fs >= t0) & (np.arange(n) / fs <= t0 + 5e-4)
    tt = np.arange(n)[m] / fs * 1e3
    display_scale = max(np.max(np.abs(x1[m])), np.max(np.abs(x2[m])))
    up_vis = 16
    display_spectra = [np.fft.rfft(signal) for signal in (x2, x1)]
    # The old even-length Nyquist term becomes an interior positive-frequency
    # term; its conjugate partner supplies the other half after zero padding.
    for spectrum in display_spectra:
        spectrum[-1] *= 0.5
    x2_fine, x1_fine = [np.fft.irfft(spectrum, n=n * up_vis) * up_vis
                        for spectrum in display_spectra]
    t_fine = np.arange(n * up_vis) / (fs * up_vis)
    mf = (t_fine >= t0) & (t_fine <= t0 + 5e-4)
    ax.plot(t_fine[mf] * 1e3, x2_fine[mf] / display_scale, "-", color=C_BLUE, lw=1.5, alpha=0.85)
    ax.plot(t_fine[mf] * 1e3, x1_fine[mf] / display_scale, "--", color=C_RED, lw=1.5, alpha=0.85)
    ax.plot(tt, x2[m] / display_scale, "o", color=C_BLUE, ms=5.0, label="麦克风2（先到）")
    ax.plot(tt, x1[m] / display_scale, "s", color=C_RED, ms=5.0, label="麦克风1（晚到 τ）")
    ax.annotate("", xy=(2.20, 0.72), xytext=(2.20 - tau_true * 1e3, 0.72),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.8))
    ax.text(2.20 - tau_true * 1e3 / 2, 0.80, "τ≈58.3 μs", ha="center", fontsize=FS_SMALL,
            bbox=dict(fc="white", ec="none", alpha=0.88, pad=1.0))
    ax.set_xlim(2.0, 2.50)
    ax.set_ylim(-1.18, 1.22)
    ax.set_title("(a) 两路信号（2.0～2.5 ms 窗口；点为 16 kHz 采样，线为带限插值）", fontsize=FS_TITLE)
    ax.set_xlabel("时间 (ms)", fontsize=FS_LABEL)
    ax.set_ylabel("归一化幅度", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper right"); ax.grid(ls=":", alpha=0.5)
    # (b) 对互谱做零填充，将 GCC-PHAT 的时延网格细化 16 倍。
    ax = axes[1]
    up = 16
    # Display the wider correlation, but search only physically possible lags.
    lags, gcc, _ = gcc_phat_interpolated(x1, x2, fs, interp=up, max_tau=500e-6)
    _, _, tau_est = gcc_phat_interpolated(x1, x2, fs, interp=up, max_tau=d/c)
    lags_us = lags * 1e6
    pk = int(np.argmin(abs(lags-tau_est)))
    ax.plot(lags_us, gcc, color=C_BLUE, lw=1.4)
    ax.plot(tau_est * 1e6, gcc[pk], marker="^", color=C_RED, ls="none", ms=10, zorder=5)
    ax.axvline(tau_true * 1e6, color="k", ls="--", lw=1, alpha=0.6)
    physical_us = d/c*1e6
    ax.axvspan(-physical_us, physical_us, color=C_GREEN, alpha=.09)
    for bound in (-physical_us, physical_us):
        ax.axvline(bound, color=C_GREEN, ls="-.", lw=1.2)
    for s in np.arange(-3, 4) * 1e6 / fs:
        if abs(s) <= 500:
            ax.axvline(s, color="gray", ls=":", lw=1.2, alpha=0.8, zorder=1)
    ax.annotate(f"内插峰 = {tau_est*1e6:.1f} μs", xy=(tau_est * 1e6, gcc[pk]),
                xytext=(215, 0.72 * gcc[pk]), fontsize=FS_LABEL, zorder=6,
                bbox=dict(fc="white", ec="#DDD8CE", alpha=0.95, pad=2.0),
                arrowprops=dict(arrowstyle="->", color="k", lw=1.6))
    ax.text(0.03, 0.96, f"真值 {tau_true*1e6:.1f} μs；估计 {tau_est*1e6:.1f} μs\n"
                         f"估计位置 = {tau_est*fs:.4f} 个采样点",
            transform=ax.transAxes, fontsize=FS_SMALL, color=C_RED, va="top", zorder=6,
            bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.5))
    ax.text(0.03, 0.72, "（16×时延网格插值；\n灰点线=整数采样间隔）",
            transform=ax.transAxes, fontsize=FS_TINY + 0.5, color=C_RED, va="top", zorder=6,
            bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.2))
    ax.set_xlim(-500, 500)
    ax.set_title(f"(b) GCC-PHAT（16×网格；搜索限于 ±{physical_us:.1f} μs）", fontsize=FS_TITLE)
    ax.set_xlabel("时延 τ (μs)", fontsize=FS_LABEL); ax.set_ylabel("GCC-PHAT（保持原网格幅度）", fontsize=FS_LABEL); ax.grid(ls=":", alpha=0.5)
    # (c) 几何：θ 自正横方向（垂直于两麦连线）起算
    ax = axes[2]
    ax.scatter([0, 0.04], [0, 0], s=160, c=C_BLUE, zorder=6, edgecolors="k")
    ax.annotate("麦1", xy=(0, 0), xytext=(-0.014, -0.003), fontsize=FS_LABEL, ha="right")
    ax.annotate("麦2", xy=(0.04, 0), xytext=(0.054, -0.003), fontsize=FS_LABEL, ha="left")
    ax.annotate("", xy=(0.04, -0.012), xytext=(0, -0.012), arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(0.02, -0.025, "d = 4 cm", ha="center", fontsize=FS_LABEL)
    # 正横方向（虚线）
    ax.plot([0.02, 0.02], [0, 0.10], color="gray", ls="--", lw=1.2)
    ax.text(0.02, 0.105, "正横方向 (broadside)", ha="center", fontsize=FS_SMALL, color="gray")
    # 声源射线：自正横转 θ=30°
    th = np.deg2rad(theta_deg)
    ray = np.array([np.sin(th), np.cos(th)])
    ax.plot([0.02, 0.02 + 0.095 * ray[0]], [0, 0.095 * ray[1]], color=C_RED, lw=1.8)
    ax.annotate("", xy=(0.02 + 0.095 * ray[0], 0.095 * ray[1]),
                xytext=(0.02 + 0.075 * ray[0], 0.075 * ray[1]),
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.8))
    arc = matplotlib.patches.Arc((0.02, 0), 0.075, 0.075, theta1=90 - theta_deg, theta2=90,
                                 color="k", lw=1.2)
    ax.add_patch(arc)
    ax.annotate("θ=30°", xy=(0.030, 0.035), xytext=(0.055, 0.035),
                fontsize=FS_LABEL, style="italic", va="center",
                arrowprops=dict(arrowstyle="->", color="k", lw=0.9))
    ax.text(0.02 + 0.098 * ray[0], 0.095 * ray[1], "远场声源", fontsize=FS_LABEL, color=C_RED,
            ha="left", va="center")
    ax.set_title(r"(c) 几何换算：真值 $\theta=30^\circ$，插值峰反推 $\hat{\theta}\approx 30.16^\circ$"
                 "\n" + r"（$\theta$ 自正横方向起算）", fontsize=FS_TITLE)
    ax.set_xlim(-0.05, 0.17); ax.set_ylim(-0.034, 0.132); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle("GCC-PHAT 声源定位原理：亚采样时延估计（模拟）", fontsize=FS_SUP)
    fig.tight_layout()
    save(fig, "fig12_gcc_phat.png")


# ----------------------------------------------------------------------
# 图17 GSC 结构框图
# ----------------------------------------------------------------------
def fig_gsc():
    fig, ax = plt.subplots(figsize=(9.4, 5.7))
    ax.axis("off")
    ax.set_xlim(0, 13.0)
    ax.set_ylim(1.05, 8.2)

    def box(x, y, width, height, label, color="#E8EFF5"):
        ax.add_patch(plt.Rectangle((x, y), width, height, fc=color, ec=C_MAIN, lw=1.2, zorder=3))
        ax.text(x + width / 2, y + height / 2, label, ha="center", va="center", fontsize=11, zorder=4)

    def path(points, color=C_MAIN, dashed=False):
        if len(points) > 2:
            xx, yy = zip(*points[:-1])
            ax.plot(xx, yy, color=color, lw=1.5, ls="--" if dashed else "-", zorder=1)
        ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>",
                    mutation_scale=13, lw=1.5, color=color, linestyle="--" if dashed else "-", zorder=2))

    # 顶部几何先验框
    ax.add_patch(FancyBboxPatch(
        (0.6, 7.02), 8.2, 0.78, boxstyle="round,pad=0.06,rounding_size=0.14",
        fc="#FAF5EC", ec=C_ORANGE, lw=1.15, zorder=2))
    ax.text(4.7, 7.41, r"导向模型 $\vec{a}$ 先验：$\vec{w}_q^{\,H}\vec{a}=1$，$\mathbf{B}^H\vec{a}=\vec{0}$",
            ha="center", va="center", fontsize=FS_LABEL, color=C_MAIN, zorder=4)

    box(.15, 3.85, 1.45, .85, "阵列观测\n$\\vec{x}[\\ell]$")
    box(3.0, 5.55, 2.0, .9, "固定权重\n$\\vec{w}_q^{\\,H}$", "#F5ECE4")
    box(3.0, 3.45, 2.0, .9, "阻塞变换\n$\\mathbf{B}^H$")
    box(6.4, 3.45, 2.0, .9, "自适应权重\n$\\vec{h}^{\\,H}[\\ell]$")
    box(9.2, 4.75, 1.85, .9, "相减\n$e=d-z$", "#E8F1EE")
    box(6.0, 1.35, 2.8, .9, "由 $\\vec{u}[\\ell]$、$e[\\ell]$ 更新\n下一步 $\\vec{h}[\\ell+1]$", "#EFEBF3")

    path([(1.6, 4.275), (2.25, 4.275), (2.25, 6.0), (3.0, 6.0)])
    path([(2.25, 4.275), (2.25, 3.9), (3.0, 3.9)])
    path([(5.0, 6.0), (10.125, 6.0), (10.125, 5.65)])
    ax.text(10.40, 5.82, "+", ha="center", va="center", fontsize=12, fontweight="bold", color=C_MAIN)
    ax.text(7.55, 6.22, "$d[\\ell]$：固定支路（$s + i$）", ha="center", fontsize=11, color=C_MAIN)

    path([(5.0, 3.9), (6.4, 3.9)])
    ax.text(5.70, 4.12, "$\\vec{u}[\\ell]$", ha="center", fontsize=11)
    ax.text(5.70, 4.65, "纯 $i$（目标被阻）", ha="center", va="bottom", fontsize=FS_SMALL,
            color=C_BLUE, bbox=dict(fc="#EFF5FA", ec="#B8CDE0", boxstyle="round,pad=0.18", lw=0.7))

    path([(8.4, 3.9), (10.125, 3.9), (10.125, 4.75)])
    ax.text(10.40, 4.52, "−", ha="center", va="center", fontsize=12, fontweight="bold", color=C_RED)
    ax.text(9.60, 3.55, "$z[\\ell]$：对消分量", ha="center", fontsize=11)

    path([(11.05, 5.20), (12.65, 5.20)])
    ax.text(11.18, 5.56, "输出 $e[\\ell] \\approx s$", ha="left", fontsize=11, color=C_GREEN,
            fontweight="bold")

    path([(5.65, 3.9), (5.65, 1.80), (6.0, 1.80)], C_PURPLE, True)
    path([(11.45, 5.20), (11.45, 1.80), (8.80, 1.80)], C_PURPLE, True)
    path([(7.40, 2.25), (7.40, 3.45)], C_PURPLE, True)
    ax.text(7.65, 2.82, "更新状态", fontsize=11, color=C_PURPLE)

    path([(3.95, 7.02), (3.95, 6.45)], C_ORANGE, True)
    path([(2.65, 7.02), (2.65, 4.55), (3.55, 4.55), (3.55, 4.35)], C_ORANGE, True)
    ax.set_title("广义旁瓣对消器（GSC）的信号路径与自适应反馈", fontsize=FS_SUP, pad=10)
    save(fig, "fig17_gsc.png")


# ----------------------------------------------------------------------
# 图14 SRP-PHAT 网格搜索
# ----------------------------------------------------------------------
def srp_tdoa_score(grid_x, grid_y, mics, source, sound_speed=343.0,
                   gcc_peak_width_s=1.0 / 6000.0):
    """用理想化 GCC 峰查表计算 SRP 分数。

    每个麦对的观测 TDOA 来自 source；候选网格按同一几何计算预测 TDOA，
    再在以观测 TDOA 为中心的高斯 GCC 峰上取值并跨麦对求和。
    """
    mics = np.asarray(mics, dtype=float)
    source = np.asarray(source, dtype=float)
    score = np.zeros_like(grid_x, dtype=float)
    pair_count = 0
    true_dist = np.linalg.norm(mics - source[None, :], axis=1)
    for i in range(len(mics)):
        for j in range(i + 1, len(mics)):
            observed_tdoa = (true_dist[i] - true_dist[j]) / sound_speed
            di = np.hypot(grid_x - mics[i, 0], grid_y - mics[i, 1])
            dj = np.hypot(grid_x - mics[j, 0], grid_y - mics[j, 1])
            predicted_tdoa = (di - dj) / sound_speed
            mismatch = (predicted_tdoa - observed_tdoa) / gcc_peak_width_s
            score += np.exp(-0.5 * mismatch ** 2)
            pair_count += 1
    return score / pair_count


def candidate_distance_segments(microphones, candidate):
    """返回每个麦克风到同一候选位置的线段端点，形状为 M×2×2。"""
    microphones = np.asarray(microphones, dtype=float)
    candidate = np.asarray(candidate, dtype=float)
    if microphones.ndim != 2 or microphones.shape[1] != 2:
        raise ValueError("microphones 必须为 M×2 坐标")
    if candidate.shape != (2,):
        raise ValueError("candidate 必须是二维坐标")
    return np.stack(
        (microphones, np.broadcast_to(candidate, microphones.shape)), axis=1)


def fig_srp_grid():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 6.0))
    ax = axes[0]
    mics = np.array([[0, 0], [4, 0], [0, 3], [4, 3]])
    ax.scatter(mics[:, 0], mics[:, 1], s=160, c=C_BLUE, zorder=6, edgecolors="k", label="麦克风")
    src = (5.5, 3.8)
    ax.scatter(*src, marker="*", s=400, c=C_RED, zorder=6, edgecolors="k", label="真实声源")
    for gx in np.linspace(0.5, 6.5, 8):
        for gy in np.linspace(0.5, 4.5, 6):
            ax.plot(gx, gy, ".", color="gray", ms=3, alpha=0.6)
    candidate = np.array([2.214, 2.1])
    ax.plot(*candidate, marker="s", ms=8, mfc="none", mec=C_GREEN, mew=2, ls="none",
            label=r"候选位置 $\vec{r}$")
    for segment in candidate_distance_segments(mics, candidate):
        ax.plot(segment[:, 0], segment[:, 1], ls=":", color=C_ORANGE,
                alpha=0.6, lw=1)
    ax.legend(loc="upper left", fontsize=FS_SMALL, framealpha=0.95)
    ax.set_title("(a) 8×6 几何示意：各麦到候选点", fontsize=11)
    ax.set_xlim(-0.5, 7); ax.set_ylim(-0.5, 5.2); ax.set_aspect("equal"); ax.grid(ls=":", alpha=0.3)
    ax.set_xlabel("x (m)", fontsize=FS_LABEL); ax.set_ylabel("y (m)", fontsize=FS_LABEL)
    ax = axes[1]
    gx = np.linspace(-0.5, 7.0, 90); gy = np.linspace(-0.5, 5.2, 68)
    GX, GY = np.meshgrid(gx, gy)
    SRP = srp_tdoa_score(GX, GY, mics, src)
    im = ax.pcolormesh(GX, GY, SRP, cmap="viridis", shading="auto")
    ax.scatter(mics[:, 0], mics[:, 1], s=120, c=C_BLUE, edgecolors="k", zorder=6)
    imax = np.unravel_index(np.argmax(SRP), SRP.shape)
    ax.plot(*src, marker="o", ms=11, mfc="none", mec="white", mew=2.0,
            ls="none", zorder=7, label="真源 (5.500, 3.800) m")
    ax.plot(GX[imax], GY[imax], marker="*", color=C_RED, ls="none", ms=11, mec="k",
            zorder=8, label=f"网格峰 ({GX[imax]:.3f}, {GY[imax]:.3f}) m")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=1, fontsize=FS_SMALL,
              facecolor="#1e2238", edgecolor="#8a94a6", framealpha=0.92,
              labelcolor="white")
    ax.set_title("(b) 90×68 网格：SRP-PHAT 分数", fontsize=FS_TITLE)
    ax.set_xlim(-0.5, 7); ax.set_ylim(-0.5, 5.2); ax.set_aspect("equal")
    ax.set_xlabel("x (m)", fontsize=FS_LABEL); ax.set_ylabel("y (m)", fontsize=FS_LABEL)
    fig.colorbar(im, ax=ax, shrink=0.8, label="归一化麦对 GCC 累积分数")
    fig.suptitle("SRP-PHAT 定位过程（独立米级分布式阵列例）\n"
                 "4 m × 3 m 四麦；源(5.5, 3.8) m；c=343 m/s；高斯峰σ=166.7 μs；90×68网格",
                 fontsize=FS_SUP)
    fig.subplots_adjust(left=0.06, right=0.94, bottom=0.25, top=0.82, wspace=0.28)
    save(fig, "fig14_srp_grid.png")


# ----------------------------------------------------------------------
# 图21 声源追踪：粒子滤波 vs 直方图
# 口径说明（F12 定稿，供正文与重出核对）：
#   (a) SIR-PF：N=200 粒子；观测 = 真值 + 高斯噪声（σ=7°），另约 20% 帧替换为
#       [0,120]° 均匀野点（与第 9 章正文一致）。(b) 为独立合成的 PHD 强度示意。
#   两子图独立仿真、角度约定不同（(a) 0~120°扇区，(b) −90°~+90°，见子图标题）。
# ----------------------------------------------------------------------
def systematic_resample(weights, rng):
    """系统重采样，返回与 weights 等长的祖先索引。"""
    weights = np.asarray(weights, dtype=float)
    with np.errstate(over="ignore"):
        total = weights.sum()
    if (weights.ndim != 1 or weights.size == 0
            or not np.all(np.isfinite(weights)) or np.any(weights < 0)
            or not np.isfinite(total) or total <= 0):
        raise ValueError("weights 必须是一维、非空、有限、非负且总和为正")
    weights = weights / total
    positions = (rng.random() + np.arange(len(weights))) / len(weights)
    cumulative = np.cumsum(weights)
    cumulative[-1] = 1.0  # 避免浮点舍入使 searchsorted 返回越界索引。
    return np.searchsorted(cumulative, positions, side="right")


def reflect_interval(positions, velocities, bounds):
    """把位置镜面反射回有限区间，并在奇数次碰壁时反转速度。"""
    positions = np.asarray(positions, dtype=float)
    velocities = np.asarray(velocities, dtype=float)
    if positions.shape != velocities.shape:
        raise ValueError("positions 与 velocities 必须同形")
    lower, upper = map(float, bounds)
    if not lower < upper:
        raise ValueError("边界必须满足 lower < upper")
    width = upper - lower
    phase = np.mod(positions - lower, 2.0 * width)
    reverse = phase > width
    reflected = np.where(reverse, upper - (phase - width), lower + phase)
    reflected_velocity = np.where(reverse, -velocities, velocities)
    hit = (positions < lower) | (positions > upper)
    return reflected, reflected_velocity, hit


def particle_filter_doa(observations, rng, n_particles=200, process_std=1.0,
                        observation_std=7.0, resample_fraction=0.5,
                        angle_bounds=(0.0, 120.0), velocity_process_std=0.25,
                        clutter_probability=0.1):
    """角度—角速度粒子滤波，支持缺测和“高斯目标+均匀杂波”似然。

    NaN 表示本帧缺少观测，此时只执行运动模型预测。clutter_probability
    给均匀杂波似然的混合权重；设为 0 可退化为普通高斯似然。
    """
    observations = np.asarray(observations, dtype=float)
    if observations.ndim != 1 or observations.size == 0:
        raise ValueError("observations 必须是非空一维序列")
    if np.any(np.isinf(observations)):
        raise ValueError("observations 只允许有限值或表示缺测的 NaN")
    if not isinstance(n_particles, (int, np.integer)) or n_particles <= 0:
        raise ValueError("n_particles 必须是正整数")
    for name, value in (("process_std", process_std),
                        ("velocity_process_std", velocity_process_std)):
        if not np.isfinite(value) or value < 0:
            raise ValueError(f"{name} 必须是非负有限数")
    if not np.isfinite(observation_std) or observation_std <= 0:
        raise ValueError("observation_std 必须是正有限数")
    if not np.isfinite(resample_fraction) or not 0 <= resample_fraction <= 1:
        raise ValueError("resample_fraction 必须在 [0, 1] 内")
    if not np.isfinite(clutter_probability) or not 0 <= clutter_probability < 1:
        raise ValueError("clutter_probability 必须在 [0, 1) 内")
    lower, upper = map(float, angle_bounds)
    if not np.isfinite(lower) or not np.isfinite(upper) or not lower < upper:
        raise ValueError("angle_bounds 必须是递增的有限边界")
    # 未知初始方向时使用独立先验，不能偷看首个未来有效观测。
    velocities = rng.normal(0.0, 1.0, n_particles)
    angles = rng.uniform(lower, upper, n_particles)
    weights = np.full(n_particles, 1.0 / n_particles)
    estimates = np.empty(len(observations))
    neff_history = np.empty(len(observations))
    resampled = np.zeros(len(observations), dtype=bool)
    reflection_fraction = np.zeros(len(observations), dtype=float)
    for k, observation in enumerate(observations):
        velocities += rng.normal(0.0, velocity_process_std, n_particles)
        proposed = angles + velocities + rng.normal(0.0, process_std, n_particles)
        angles, velocities, hit_bound = reflect_interval(
            proposed, velocities, angle_bounds)
        reflection_fraction[k] = np.mean(hit_bound)
        if np.isfinite(observation):
            if clutter_probability == 0 or not lower <= observation <= upper:
                # Outside the finite clutter support its density is zero. The
                # common Gaussian factor cancels, including the mixture weight.
                # Select the reference only among particles with positive prior.
                support = weights > 0
                supported = angles[support]
                reference = supported[np.argmin(np.abs(supported - np.clip(observation, lower, upper)))]
                with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                    # Factored square difference preserves particle separation
                    # even when observation is so large that angle-z rounds to -z.
                    difference = angles - reference
                    total = (angles - observation) + (reference - observation)
                    # Form exact zero products before scale division: equal
                    # distances stay equally likely even for tiny positive σ.
                    squared_difference = difference * total
                    squared_difference[difference == 0] = 0.0
                    likelihood_log = -0.5 * (squared_difference / observation_std) / observation_std
                likelihood_log[angles == reference] = 0.0
                likelihood_log[~support] = -np.inf
            else:
                standardized = (angles - observation) / observation_std
                with np.errstate(over="ignore"):
                    gaussian_log = (-0.5 * standardized ** 2
                                    - np.log(observation_std * np.sqrt(2 * np.pi)))
                target_log = np.log1p(-clutter_probability) + gaussian_log
                clutter_log = (np.log(clutter_probability)
                               - np.log(upper - lower))
                likelihood_log = np.logaddexp(target_log, clutter_log)
            with np.errstate(divide="ignore", under="ignore"):
                posterior_log = np.log(weights) + likelihood_log
            posterior_log -= np.max(posterior_log)
            weights = np.exp(posterior_log)
            weight_sum = weights.sum()
            if not np.isfinite(weight_sum) or weight_sum <= 0:
                raise FloatingPointError("粒子权重归一化失败")
            weights /= weight_sum
        estimates[k] = np.sum(weights * angles)
        neff_history[k] = 1.0 / np.sum(weights ** 2)
        if (np.isfinite(observation)
                and neff_history[k] < resample_fraction * n_particles):
            indices = systematic_resample(weights, rng)
            angles = angles[indices]
            velocities = velocities[indices]
            weights.fill(1.0 / n_particles)
            resampled[k] = True
    return estimates, neff_history, resampled, reflection_fraction


def normalized_phd_intensity(grid, centers, stds, weights=None, background=None):
    """生成一维 PHD 示意强度，并令曲线积分等于期望目标数。"""
    grid = np.asarray(grid, dtype=float)
    centers = np.atleast_1d(np.asarray(centers, dtype=float))
    stds = np.atleast_1d(np.asarray(stds, dtype=float))
    if centers.shape != stds.shape or np.any(stds <= 0):
        raise ValueError("centers 与 stds 必须同形，且标准差为正")
    if weights is None:
        weights = np.ones_like(centers)
    weights = np.atleast_1d(np.asarray(weights, dtype=float))
    if weights.shape != centers.shape or np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("weights 必须同形、非负且总和为正")
    intensity = np.zeros_like(grid)
    for center, std, weight in zip(centers, stds, weights):
        intensity += weight * np.exp(-0.5 * ((grid - center) / std) ** 2) / (std * np.sqrt(2 * np.pi))
    if background is not None:
        background = np.asarray(background, dtype=float)
        if background.shape != grid.shape or np.any(background < 0):
            raise ValueError("background 必须与 grid 同形且非负")
        intensity += background
    integral = np.trapezoid(intensity, grid)
    return intensity * (weights.sum() / integral)


def fig_tracking():
    rng = np.random.default_rng(FIGURE_SEEDS["tracking"])
    T = 120
    t = np.arange(T)
    true = 60 + 40 * np.sin(2 * np.pi * t / T)
    obs = true + rng.normal(0, 7, T)
    is_out = rng.random(T) < 0.2
    obs = np.where(is_out, rng.uniform(0, 120, T), obs)
    missing = np.zeros(T, dtype=bool)
    missing[48:58] = True
    obs[missing] = np.nan
    N = 200
    est, n_eff, resampled, reflection_fraction = particle_filter_doa(
        obs, rng, n_particles=N)
    boundary_active = reflection_fraction >= 0.05

    # 保持随机序列与 figure21_tracking.json 契约一致（PHD 专题图拆至后续独立章节图）
    th = np.linspace(-90, 90, 400)
    I = normalized_phd_intensity(
        th, centers=[-25, 40], stds=[4, 5], weights=[1, 1],
        background=0.0005 * rng.random(th.size))

    fig, axes = plt.subplots(
        1, 2, figsize=(9.5, 4.9),
        gridspec_kw={"width_ratios": [1.42, 1.0]},
    )

    # (a) 单目标追踪轨迹：真值 vs 杂波观测 vs 粒子滤波
    ax0 = axes[0]
    ax0.axvspan(48, 57, color=C_PURPLE, alpha=0.14, label="连续 10 帧缺测")
    ax0.plot(t, obs, ".", color=MUTED, ms=4.5, alpha=0.75, label="单帧 DOA 观测（含杂波）")
    ax0.plot(t, true, color=C_MAIN, lw=2.1, label="真实方位轨迹")
    ax0.plot(t, est, color=C_RED, lw=1.8, ls="--", label="混合似然粒子滤波估计")
    ax0.plot(t[resampled], est[resampled], "|", color=C_ORANGE, ms=7, mew=1.4,
             label=r"触发重采样（$N_{\mathrm{eff}} < N/2$）")
    ax0.annotate(
        "缺测段：无观测输入\n仅靠匀速状态惯性预测",
        xy=(52.5, float(est[52])), xytext=(68, 96),
        ha="left", va="center", fontsize=FS_SMALL, color=C_PURPLE,
        bbox=dict(fc=TINT_PURPLE, ec=C_PURPLE, lw=0.9, boxstyle="round,pad=0.3"),
        arrowprops=dict(arrowstyle="-|>", color=C_PURPLE, lw=1.2, connectionstyle="arc3,rad=0.15"),
    )
    ax0.set(xlabel="帧索引", ylabel="方位角 (°)", xlim=(0, 119), ylim=(-4, 126))
    ax0.set_title("(a) 单说话人追踪：含 20% 杂波与 10 帧缺测", fontsize=FS_TITLE)
    ax0.grid(ls=":", alpha=0.5)

    # (b) 有效粒子数 ESS 与重采样阈值
    ax1 = axes[1]
    ax1.axvspan(48, 57, color=C_PURPLE, alpha=0.14)
    ax1.plot(t, n_eff, color=C_BLUE, lw=1.7, label="更新后、重采样前 ESS")
    ax1.axhline(N / 2, color=C_RED, ls="--", lw=1.5, label="重采样阈值（N/2 = 100）")
    ax1.fill_between(t, n_eff, N / 2, where=(n_eff < N / 2),
                     color=C_RED, alpha=0.14, interpolate=True)
    ax1.annotate(
        "杂波冲击令粒子退化\n跌破阈值即触发重采样",
        xy=(float(t[np.argmin(n_eff)]), float(np.min(n_eff))),
        xytext=(58, 28),
        ha="center", va="center", fontsize=FS_SMALL, color=C_RED,
        bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.9, boxstyle="round,pad=0.28"),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.2, connectionstyle="arc3,rad=-0.15"),
    )
    ax1.set(xlabel="帧索引", ylabel=r"有效粒子数 $N_{\mathrm{eff}}$（个）",
            xlim=(0, 119), ylim=(0, 248))
    ax1.set_title("(b) 重采样前有效粒子数与退化监控", fontsize=FS_TITLE)
    ax1.legend(loc="upper right", fontsize=FS_SMALL, framealpha=0.95)
    ax1.grid(ls=":", alpha=0.5)

    handles, labels = ax0.get_legend_handles_labels()
    fig.legend(handles, labels, fontsize=FS_SMALL, loc="lower center", ncol=3,
               bbox_to_anchor=(0.5, 0.01), framealpha=0.95)
    fig.suptitle("单目标声源粒子滤波追踪与有效粒子数变化（200 粒子模拟）", fontsize=FS_SUP, y=0.97)
    fig.tight_layout(rect=(0, 0.14, 1, 0.92), w_pad=2.0)

    valid = ~missing
    rmse = lambda mask, values: float(np.sqrt(np.mean((values[mask]-true[mask])**2)))
    report = {
        "schema_version": 1, "seed": FIGURE_SEEDS["tracking"],
        "generator": "NumPy default_rng / PCG64; one sequential generator",
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "environment": {"python": platform.python_version(), "numpy": np.__version__},
        "parameters": {"frames": T, "particles": N, "observation_std_deg": 7,
            "observation_replacement_probability": .2, "likelihood_clutter_probability": .1,
            "angle_bounds_deg": [0,120], "process_std_deg_per_frame": 1,
            "velocity_process_std_deg_per_frame": .25, "resample_ess_below": N/2,
            "missing_frame_interval_half_open": [48,58]},
        "counts": {"observed": int(valid.sum()), "missing": int(missing.sum()),
            "replacement_draws": int(is_out.sum()), "observed_replacements": int((is_out&valid).sum()),
            "resampling": int(resampled.sum()), "reflection_at_least_5_percent": int(boundary_active.sum())},
        "scores": {"raw_observed_rmse_deg": rmse(valid,obs),
            "pf_observed_rmse_deg": rmse(valid,est), "pf_missing_rmse_deg": rmse(missing,est),
            "minimum_ess": float(n_eff.min())},
        "frames": {"index": t.tolist(), "truth_deg": true.tolist(),
            "observation_deg": [float(x) if np.isfinite(x) else None for x in obs],
            "estimate_deg": est.tolist(), "missing": missing.tolist(),
            "replacement_draw": is_out.tolist(), "ess_before_resampling": n_eff.tolist(),
            "resampled": resampled.tolist(), "reflection_fraction": reflection_fraction.tolist()},
        "phd_illustration": {"not_a_filter_run": True, "grid_deg": th.tolist(),
            "intensity_targets_per_degree": I.tolist(), "integral_targets": float(np.trapezoid(I,th))},
        "interpretation": "Single synthetic angular sequence, not microphone/audio input; no confidence interval or general performance claim."}
    target = Path(__file__).resolve().parents[1]/"codes/chapters/ch09/reports/figure21_tracking.json"
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
    save(fig, "fig21_tracking.png")


# ----------------------------------------------------------------------
# 图15 白噪声增益/指向性 vs 频率
# ----------------------------------------------------------------------
def fig_wng_di():
    freqs = np.geomspace(100, 8000, 300)
    sound_speed = 343.0
    M, radius = 6, 0.04  # 六麦圆阵；六边形相邻弦长等于半径 4 cm
    azimuth = 2 * np.pi * np.arange(M) / M
    mic_xy = radius * np.column_stack((np.cos(azimuth), np.sin(azimuth)))
    pair_distances = np.linalg.norm(mic_xy[:, None, :] - mic_xy[None, :, :], axis=2)
    look_direction = np.array([1.0, 0.0])
    wng_dsb, di_dsb, wng_sd, di_sd = [], [], [], []
    for f in freqs:
        a0 = plane_wave_steering(mic_xy, look_direction, f, sound_speed)
        # 三维各向同性弥散场：Γ_ij=sinc(2 f d_ij/c)，距离取圆阵二维坐标的欧氏弦长。
        G = np.sinc(2 * f * pair_distances / sound_speed)
        w_ds = a0 / M
        w_sd, _ = distortionless_weights(G, a0, diagonal_loading=1e-6)
        wng_dsb.append(10 * np.log10(1 / np.sum(np.abs(w_ds) ** 2)))
        di_dsb.append(10 * np.log10(1 / np.real(w_ds.conj() @ G @ w_ds)))
        wng_sd.append(10 * np.log10(1 / np.sum(np.abs(w_sd) ** 2)))
        di_sd.append(10 * np.log10(1 / np.real(w_sd.conj() @ G @ w_sd)))
    wng_sd_arr = np.asarray(wng_sd)
    cross_idx = int(np.flatnonzero(wng_sd_arr >= 0)[0])
    f_cross = float(np.interp(0.0, wng_sd_arr[cross_idx - 1:cross_idx + 1], freqs[cross_idx - 1:cross_idx + 1]))
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.9))
    for ax, ds, sd, ylabel, title in zip(
            axes, [wng_dsb, di_dsb], [wng_sd, di_sd],
            ["白噪声增益 WNG (dB)", "指向性指数 DI (dB)"],
            ["(a) 空间白噪声", "(b) 三维各向同性弥散噪声"]):
        ax.semilogx(freqs, ds, color=C_BLUE, lw=2, label="DSB 延迟求和")
        ax.semilogx(freqs, sd, color=C_RED, ls="--", lw=2, label="对角加载超指向")
        ax.set_xlabel("频率 (Hz)")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_xticks([100, 200, 500, 1000, 2000, 4000, 8000])
        ax.set_xticklabels(["100", "200", "500", "1k", "2k", "4k", "8k"])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.grid(which="major", ls=":", alpha=.55)
        ax.grid(which="minor", ls=":", alpha=.22)
        ax.set_xlim(100, 8000)
    axes[0].axhspan(-48, 0, color=C_RED, alpha=0.07, zorder=0)
    axes[0].axhline(0, color="gray", ls="-.", lw=1, zorder=1)
    axes[0].scatter([f_cross], [0.0], color=C_RED, s=42, zorder=5)
    axes[0].annotate(f"0 dB 交点 ≈ {f_cross/1000:.2f} kHz", xy=(f_cross, 0.0),
                     xytext=(135, -7.5), ha="left", va="top", fontsize=FS_SMALL, color=C_RED,
                     bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                     arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
    axes[0].text(135, 3.6, "DSB 上限 7.8 dB", ha="left", va="center",
                 fontsize=FS_SMALL, color=C_BLUE,
                 bbox=dict(fc="white", ec="none", alpha=0.88, pad=1.0))
    axes[0].text(3000, -32.0, "WNG < 0 dB\n自噪声放大危险区", ha="center", va="center",
                 fontsize=FS_SMALL, color=C_RED,
                 bbox=dict(fc="white", ec=C_RED, lw=0.6, alpha=0.90, pad=2.0))
    axes[0].set_ylim(-48, 10.5)
    axes[1].set_ylim(-.5, 12)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center",
               bbox_to_anchor=(.5, .02), ncol=2, frameon=False, fontsize=11)
    fig.suptitle("6 麦圆阵的白噪声增益（WNG）与指向性指数（DI）", fontsize=FS_SUP, y=0.97)
    fig.subplots_adjust(left=.09, right=.98, bottom=.19, top=.84, wspace=.28)
    save(fig, "fig15_wng_di.png")


# ----------------------------------------------------------------------
# 图22 远场语音前端处理链路
# ----------------------------------------------------------------------
def pipeline_dependency_spec():
    """返回图22的信号/统计量依赖，供绘图与回归测试共用。"""
    return {
        "audio": {
            ("capture", "aec"), ("aec", "wpe"), ("wpe", "bf"),
            ("bf", "ns"), ("ns", "backend"),
            ("wpe", "neural_separator"), ("neural_separator", "ns"),
            ("far_end", "render"), ("render", "speaker"),
            ("speaker", "capture"), ("render", "render_tap"),
            ("render_tap", "aec"),
        },
        "information": {
            ("aec", "ns"), ("aec", "ssl"),
            ("wpe", "ssl"), ("ssl", "tracking"), ("tracking", "bf"),
            ("diarization", "gss_mask"), ("wpe", "gss_mask"),
            ("gss_mask", "scm"), ("wpe", "scm"), ("scm", "bf"),
        },
        "control": {
            ("activity_control", "aec"), ("activity_control", "wpe"),
            ("activity_control", "tracking"), ("activity_control", "bf"),
            ("activity_control", "backend"),
        },
    }


def fig_pipeline():
    """Two-swimlane architecture: core real-time chain + optional extension modules with failure callouts."""
    fig, (main, branches) = plt.subplots(
        2, 1, figsize=(9.35, 9.2), gridspec_kw={"height_ratios": [1.26, 1.16]})
    for ax, ymax in ((main, 5.95), (branches, 5.45)):
        ax.set_xlim(0, 16.95)
        ax.set_ylim(0, ymax)
        ax.axis("off")

    main.set_title("(a) 泳道一：核心实时主链与声学回声闭环", loc="left", pad=6, fontsize=FS_TITLE)
    branches.set_title("(b) 泳道二：按任务选配的扩展模块与协同门控", loc="left", pad=6, fontsize=FS_TITLE)

    # 泳道背景柔和卡片，视觉清晰区分两层职责
    main.add_patch(FancyBboxPatch(
        (0.05, 0.08), 16.82, 5.75, boxstyle="round,pad=0.06,rounding_size=0.18",
        fc=TINT_BLUE, ec=BORDER, lw=1.0, alpha=0.45, zorder=0))
    branches.add_patch(FancyBboxPatch(
        (0.05, 0.08), 16.82, 5.25, boxstyle="round,pad=0.06,rounding_size=0.18",
        fc=TINT_NEUTRAL, ec=BORDER, lw=1.0, alpha=0.55, zorder=0))

    rectangles, node_texts = {}, {}

    def node(ax, key, x, y, label, *, width=2.30, height=0.86, fill=TINT_BLUE, ec=C_MAIN):
        rectangle = FancyBboxPatch(
            (x, y), width, height, boxstyle="round,pad=0.02,rounding_size=0.12",
            fc=fill, ec=ec, lw=1.15, zorder=3)
        ax.add_patch(rectangle)
        artist = ax.text(x + width / 2, y + height / 2, label,
                         ha="center", va="center", fontsize=FS_SMALL, color=INK, zorder=4)
        rectangles[key] = rectangle
        node_texts[key] = artist
        return (x, y, width, height)

    def point(box, side):
        x, y, width, height = box
        return {"left": (x, y + height / 2), "right": (x + width, y + height / 2),
                "top": (x + width / 2, y + height), "bottom": (x + width / 2, y)}[side]

    def arrow(ax, start, end, color=C_MAIN, style="-", width=1.5):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                     mutation_scale=12, color=color, lw=width,
                                     linestyle=style, zorder=2))

    # --- 泳道一：顶部播放回声闭环 ---
    far = node(main, "far_end", 3.25, 4.10, "远端播放音频", width=2.25, height=0.76, fill=TINT_AMBER, ec=C_ORANGE)
    render = node(main, "render", 6.10, 4.10, "混音 / 均衡 / 音量", width=2.85, height=0.76, fill=TINT_AMBER, ec=C_ORANGE)
    speaker = node(main, "speaker", 9.60, 4.10, "功放与扬声器", width=2.55, height=0.76, fill=TINT_AMBER, ec=C_ORANGE)
    tap = node(main, "render_tap", 6.10, 2.86, "播放参考信号", width=2.85, height=0.72, fill=TINT_AMBER, ec=C_ORANGE)
    arrow(main, point(far, "right"), point(render, "left"), C_ORANGE)
    arrow(main, point(render, "right"), point(speaker, "left"), C_ORANGE)
    arrow(main, point(render, "bottom"), point(tap, "top"), C_RED, "--")

    # 关键失效红框 1：参考取点与回声非线性风险区
    main.add_patch(FancyBboxPatch(
        (2.80, 2.74), 6.32, 0.96, boxstyle="round,pad=0.04,rounding_size=0.14",
        fc="none", ec=C_RED, lw=1.6, ls="--", zorder=5))
    main.annotate(
        "失效点①：时钟漂移或扬声器失真\n→ 线性 AEC 无法对齐与抵消",
        xy=(9.18, 3.22), xytext=(16.62, 3.22),
        ha="right", va="center", fontsize=FS_SMALL, color=C_RED, zorder=6,
        bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.9, boxstyle="round,pad=0.24"),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, ls=":", lw=1.3,
                        mutation_scale=12, shrinkA=4, shrinkB=2),
    )

    # --- 泳道一：主实时音频链 ---
    specs = [
        ("capture", 0.22, 2.22, "多麦同步采集\n几何与增益标定", TINT_BLUE, C_BLUE),
        ("aec", 2.84, 2.26, "线性 AEC\n逐麦消线性回声", TINT_BLUE, C_BLUE),
        ("wpe", 5.50, 1.92, "WPE 去混响\n抑制晚期尾声", TINT_BLUE, C_BLUE),
        ("bf", 7.82, 2.28, "解析波束形成\nMVDR / GEV", TINT_GREEN, C_GREEN),
        ("ns", 10.48, 2.86, "单路后处理\n残余回声+降噪+AGC", TINT_GREEN, C_GREEN),
        ("backend", 13.74, 2.14, "唤醒与识别\nKWS / ASR", TINT_PURPLE, C_PURPLE),
    ]
    boxes = {key: node(main, key, x, 1.32, label, width=w, height=0.92, fill=fill, ec=ec)
             for key, x, w, label, fill, ec in specs}
    order = [item[0] for item in specs]
    for src, dst in zip(order[:-1], order[1:]):
        arrow(main, point(boxes[src], "right"), point(boxes[dst], "left"), C_MAIN)

    # 关键失效红框 2：波束形成目标泄露风险区
    main.add_patch(FancyBboxPatch(
        (7.70, 1.20), 2.52, 1.16, boxstyle="round,pad=0.04,rounding_size=0.14",
        fc="none", ec=C_RED, lw=1.6, ls="--", zorder=5))
    main.annotate(
        "失效点②：方向偏差或掩码出错\n→ 波束把目标语音当干扰误消",
        xy=(10.24, 1.24), xytext=(16.62, 0.58),
        ha="right", va="center", fontsize=FS_SMALL, color=C_RED, zorder=6,
        bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.9, boxstyle="round,pad=0.24"),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, ls=":", lw=1.3,
                        mutation_scale=12, shrinkA=4, shrinkB=2),
    )

    # 播放参考 -> 线性 AEC
    tap_left = point(tap, "left")
    aec_top = point(boxes["aec"], "top")
    main.plot([tap_left[0], aec_top[0]], [tap_left[1], tap_left[1]],
              color=C_RED, ls="--", lw=1.5, zorder=2)
    arrow(main, (aec_top[0], tap_left[1]), aec_top, C_RED, "--")

    # 物理声学回声闭环：扬声器 -> 房间 -> 麦克风
    spk_top = point(speaker, "top")
    cap_top = point(boxes["capture"], "top")
    loop_y = 5.30
    main.plot([spk_top[0], spk_top[0], cap_top[0]],
              [spk_top[1], loop_y, loop_y],
              color=C_RED, ls=":", lw=1.8, zorder=2)
    arrow(main, (cap_top[0], loop_y), cap_top, C_RED, ":", width=1.8)
    main.text(6.10, 5.44, "房间声学回声闭环（扬声器声波经房间与机壳返回麦克风）",
              color=C_RED, ha="center", va="bottom", fontsize=FS_SMALL, fontweight="semibold")

    # 线性 AEC -> 后处理残余回声谱旁路
    aec_bot = point(boxes["aec"], "bottom")
    ns_bot = point(boxes["ns"], "bottom")
    side_y = 0.62
    main.plot([aec_bot[0], aec_bot[0], ns_bot[0]],
              [aec_bot[1], side_y, side_y],
              color=C_PURPLE, ls="--", lw=1.5, zorder=2)
    arrow(main, (ns_bot[0], side_y), ns_bot, C_PURPLE, "--", width=1.5)
    main.text(6.15, 0.34, "残余回声谱与相干度旁路（辅助后级非线性抑制）",
              color=C_PURPLE, ha="center", va="center", fontsize=FS_SMALL)

    # --- 泳道二：三条可选扩展支路 + 协同门控 ---
    # 支路 1：声源定位与追踪
    tap_doa = node(branches, "wpe_port", 0.22, 4.18, "AEC 或 WPE 后\n多通道抽头", width=2.85, height=0.86, fill=TINT_BLUE, ec=C_BLUE)
    ssl = node(branches, "ssl", 3.55, 4.18, "声源定位\nGCC / SRP / MUSIC", width=2.75, height=0.86, fill=TINT_AMBER, ec=C_ORANGE)
    track = node(branches, "tracking", 6.78, 4.18, "连续追踪滤波\n输出方向与不确定度", width=3.10, height=0.86, fill=TINT_AMBER, ec=C_ORANGE)
    bfport = node(branches, "bf_port", 10.36, 4.18, "引导波束转向\n锁定目标方向", width=2.62, height=0.86, fill=TINT_GREEN, ec=C_GREEN)
    for left, right in ((tap_doa, ssl), (ssl, track), (track, bfport)):
        arrow(branches, point(left, "right"), point(right, "left"), C_ORANGE, "-.")
    branches.text(13.20, 4.61, "场景：移动单人\n或定向拾音", color=C_ORANGE, fontsize=FS_SMALL, va="center")

    # 支路 2：导引源分离 GSS
    diar = node(branches, "diarization", 0.22, 2.90, "说话人活动标注\n（谁在何时开口）", width=2.85, height=0.86, fill=TINT_PURPLE, ec=C_PURPLE)
    mask = node(branches, "gss_mask", 3.55, 2.90, "导引空间聚类\n估计时频掩码", width=2.75, height=0.86, fill=TINT_PURPLE, ec=C_PURPLE)
    scm = node(branches, "scm", 6.78, 2.90, "掩码加权统计\n目标/干扰空间协方差", width=3.10, height=0.86, fill=TINT_PURPLE, ec=C_PURPLE)
    gssout = node(branches, "gss_out", 10.36, 2.90, "送入解析波束\n输出逐人音轨", width=2.62, height=0.86, fill=TINT_GREEN, ec=C_GREEN)
    for left, right in ((diar, mask), (mask, scm), (scm, gssout)):
        arrow(branches, point(left, "right"), point(right, "left"), C_PURPLE, ":")
    branches.text(13.20, 3.33, "场景：多人会议\n离线/分块转写", color=C_PURPLE, fontsize=FS_SMALL, va="center")

    # 支路 3：神经/CSS 分离旁路
    neuralin = node(branches, "neural_in", 0.22, 1.62, "去混响后多通道\n时频谱特征", width=2.85, height=0.86, fill=TINT_BLUE, ec=C_BLUE)
    neural = node(branches, "neural_separator", 3.55, 1.62, "神经分离 / CSS\n直接分离多流", width=2.75, height=0.86, fill=TINT_GREEN, ec=C_GREEN)
    nsport = node(branches, "ns_port", 6.78, 1.62, "逐流轻量后处理\n按需降噪与增益", width=3.10, height=0.86, fill=TINT_GREEN, ec=C_GREEN)
    backport = node(branches, "backend_port", 10.36, 1.62, "多路并行识别\n或择优送后端", width=2.62, height=0.86, fill=TINT_PURPLE, ec=C_PURPLE)
    for left, right in ((neuralin, neural), (neural, nsport), (nsport, backport)):
        arrow(branches, point(left, "right"), point(right, "left"), C_GREEN, "-.")
    branches.text(13.20, 2.05, "场景：高重叠\n端到端分离", color=C_GREEN, fontsize=FS_SMALL, va="center")

    # 底部协同门控
    control = node(branches, "activity_control", 0.22, 0.28, "双讲与语音活动门控", width=3.20, height=0.80, fill=TINT_AMBER, ec=C_ORANGE)
    branches.text(3.98, 0.68,
                  "按实时状态协同控制线性 AEC 冻结、WPE 统计更新、追踪关联与波束协方差估计，避免双讲发散。",
                  color=INK, fontsize=FS_SMALL, va="center")
    arrow(branches, point(control, "right"), (3.88, 0.68), C_ORANGE, "--")

    fig._pipeline_node_rectangles = rectangles
    fig._pipeline_node_texts = node_texts
    fig._pipeline_panel_axes = (main, branches)
    fig.suptitle("远场语音前端架构：核心实时主链、扩展支路与关键失效点", fontsize=FS_SUP, y=0.985)
    fig.subplots_adjust(left=0.02, right=0.985, top=0.92, bottom=0.02, hspace=0.18)
    save(fig, "fig22_pipeline.png")


# ----------------------------------------------------------------------
# 图9 阵列规模的理想增益与处理量
# ----------------------------------------------------------------------
def array_scale_indicators(mic_counts):
    """返回阵列规模对应的理想 WNG、无序麦对数和完整协方差元素数。"""
    mic_counts = np.asarray(mic_counts)
    if mic_counts.ndim != 1 or np.any(mic_counts < 1) or np.any(mic_counts != mic_counts.astype(int)):
        raise ValueError("mic_counts 必须是一维正整数数组")
    mic_counts = mic_counts.astype(int)
    ideal_wng_db = 10 * np.log10(mic_counts)
    pair_counts = mic_counts * (mic_counts - 1) // 2
    covariance_entries = mic_counts ** 2
    return ideal_wng_db, pair_counts, covariance_entries


def fig_tradeoffs():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.2))
    mic_counts = np.array([2, 4, 6, 8, 16, 32])
    ideal_wng_db, pair_counts, covariance_entries = array_scale_indicators(mic_counts)

    ax = axes[0]
    ax.plot(mic_counts, ideal_wng_db, "o-", color=C_BLUE, lw=2,
            label=r"理想 $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}M$")
    for idx, (m, gain) in enumerate(zip(mic_counts, ideal_wng_db)):
        offset = (-10, 6) if idx < 4 else (0, 7)
        ax.annotate(f"{gain:.1f}", (m, gain), xytext=offset, textcoords="offset points",
                    ha="center", fontsize=FS_TINY, color=C_BLUE,
                    bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8))
    ax.set_xticks(mic_counts)
    ax.set_xlim(-0.5, 34.0)
    ax.set_ylim(2.0, 18.2)
    ax.set_xlabel("麦克风数量 M", fontsize=FS_LABEL)
    ax.set_ylabel("理想白噪声增益 WNG (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="lower right")
    ax.grid(ls=":", alpha=0.5)
    ax.set_title("(a) 理想白噪声增益（独立同方差噪声）", fontsize=FS_TITLE)
    ax.annotate("每翻倍 M 仅增 +3 dB", xy=(16, 12.04), xytext=(2.0, 15.8),
                ha="left", va="center", fontsize=FS_SMALL, color=C_BLUE,
                bbox=dict(fc="white", ec=C_BLUE, lw=0.65, alpha=0.94, pad=2.0),
                arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.2))

    ax = axes[1]
    ax.plot(mic_counts, mic_counts, "o-", color=C_GREEN, lw=1.8, label="输入通道 M")
    ax.plot(mic_counts, pair_counts, "s--", color=C_ORANGE, lw=1.8,
            label=r"无序麦对 $M(M-1)/2$")
    ax.plot(mic_counts, covariance_entries, "^:", color=C_RED, lw=2,
            label=r"完整协方差元素 $M^2$")
    ax.set_yscale("log", base=2)
    ax.set_yticks([1, 4, 16, 64, 256, 1024])
    ax.set_yticklabels(["1", "4", "16", "64", "256", "1024"])
    ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_ylim(1, 2048)
    ax.set_xticks(mic_counts)
    ax.set_xlabel("麦克风数量 M", fontsize=FS_LABEL)
    ax.set_ylabel("数据项数量（对数刻度）", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="lower right")
    ax.grid(ls=":", alpha=0.5, which="both")
    ax.set_title("(b) 通道、麦对与协方差矩阵规模", fontsize=FS_TITLE)
    ax.annotate("M=32 → 1024 项\n$O(M^3)$ 求逆剧增", xy=(32, 1024), xytext=(4.5, 580),
                ha="left", va="center", fontsize=FS_SMALL, color=C_RED,
                bbox=dict(fc="white", ec=C_RED, lw=0.65, alpha=0.94, pad=2.0),
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))

    fig.suptitle("麦克风数量增加时的理想白噪声增益与数据规模", fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, "fig09_tradeoffs.png")


# ----------------------------------------------------------------------
# 通用：合成语音信号（谐波 + 音节幅度调制），供图13/图16使用
# ----------------------------------------------------------------------
def synth_speech(fs=16000, dur=1.2, rng=None):
    if rng is None:
        rng = np.random.default_rng(0)
    t = np.arange(int(fs * dur)) / fs
    sig = np.zeros_like(t)
    syll = [(0.05, 0.30, 120), (0.38, 0.62, 140), (0.70, 0.95, 110), (1.00, 1.15, 130)]
    for t0, t1, f0 in syll:
        idx = (t >= t0) & (t < t1)
        tt = t[idx] - t0
        env = np.sin(np.pi * (t[idx] - t0) / (t1 - t0)) ** 0.7
        s = np.zeros_like(tt)
        for h in range(1, 12):
            s += (1 / h) * np.sin(2 * np.pi * f0 * h * tt)
        form = 0.6 * np.sin(2 * np.pi * 700 * tt) + 0.3 * np.sin(2 * np.pi * 1700 * tt)
        sig[idx] = env * (0.5 * s + 0.5 * form)
    sig += 0.001 * rng.standard_normal(len(t))
    return t, sig / np.max(np.abs(sig))


# ----------------------------------------------------------------------
# 图5 房间声学：RIR三段结构 / 能量衰减与T60 / DRR与临界距离
# ----------------------------------------------------------------------
def fig_room_acoustics():
    rng = np.random.default_rng(FIGURE_SEEDS["room_acoustics"])
    fs = 16000
    T60 = 0.5
    L = int(0.7 * fs)
    t = np.arange(L) / fs
    tau = int(0.012 * fs)  # 直达声到达 12 ms
    decay = np.exp(-6.907755 * np.maximum(t - tau / fs, 0.0) / T60)
    # 适当控制随机混响尾幅值，使直达峰 (=1.0) 与 4 条离散早期反射清晰高于随机尾
    tail_onset = np.clip((t - (tau / fs + 0.008)) / 0.020, 0.0, 1.0)
    tail = 0.065 * rng.standard_normal(L) * decay * tail_onset
    tail[:tau] = 0.0
    rir = tail.copy()
    rir[tau] = 1.0
    # 早期反射四条清晰离散尖峰（直达后 10, 18, 27, 36 ms）
    early_taps = [(0.010, 0.58), (0.018, -0.44), (0.027, 0.34), (0.036, -0.25)]
    for dt, a in early_taps:
        rir[tau + int(dt * fs)] = a
    rir = rir / np.max(np.abs(rir))
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 9.6))
    ax = axes[0]
    ax.plot(t * 1000, rir, color=C_BLUE, lw=0.8)
    ax.axvspan(0, 12, color="0.8", alpha=0.12)
    ax.axvspan(12, 92, color=C_ORANGE, alpha=0.14)
    ax.plot(12, rir[tau], "o", color=C_GREEN, ms=5.5, zorder=5)
    for dt, _ in early_taps:
        idx_e = tau + int(dt * fs)
        ax.plot(t[idx_e] * 1000, rir[idx_e], "s", color=C_ORANGE, ms=4.0, zorder=5)
    ax.axvspan(92, 700, color=C_RED, alpha=0.10)
    ax.axvline(12, color="gray", ls="--", lw=0.9, alpha=0.8)
    ax.axvline(92, color="gray", ls="--", lw=0.9, alpha=0.8)
    ax.set_ylim(-0.68, 1.42)
    ax.set_xlim(0, 700)
    ax.annotate("直达声脉冲\n（12 ms，峰值 1.0）", xy=(12, 1.0), xytext=(52, 1.06),
                fontsize=FS_SMALL, color=C_GREEN, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.2))
    ax.annotate("4 条离散早期反射\n（直达后 0～80 ms）", xy=(22, rir[tau + int(0.010 * fs)]),
                xytext=(195, 0.92), fontsize=FS_SMALL, color=C_ORANGE, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.2))
    ax.annotate("晚期随机混响尾\n（指数衰减包络）", xy=(240, 0.10), xytext=(360, 0.56),
                fontsize=FS_SMALL, color=C_RED, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
    ax.set_xlabel("时间 (ms)"); ax.set_ylabel("归一化幅度")
    ax.set_title("(a) 房间脉冲响应 RIR 的三段结构（按峰值归一化）", fontsize=FS_TITLE)
    ax.grid(ls=":", alpha=0.5)
    ax = axes[1]
    energy = np.cumsum(rir[::-1] ** 2)[::-1]  # Schroeder 反向积分
    edb = 10 * np.log10(energy / energy.max() + 1e-12)
    crossing = np.flatnonzero(edb <= -60)
    realized_ms = t[crossing[0]] * 1000 if crossing.size else np.nan
    ax.plot(t * 1000, edb, color=C_PURPLE, lw=1.8)
    ax.axhline(-60, color="k", ls="--", alpha=0.5)
    if np.isfinite(realized_ms):
        ax.axvline(realized_ms, color="k", ls="--", alpha=0.6)
        ax.annotate(f"EDC 首次 −60 dB：绝对时刻 {realized_ms:.0f} ms\n"
                    f"距直达 {realized_ms-tau/fs*1000:.0f} ms；包络名义衰减 {T60*1000:.0f} ms",
                    xy=(realized_ms, -60), xytext=(220, -14), fontsize=FS_SMALL,
                    bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2),
                    arrowprops=dict(arrowstyle="->", color="k"))
    ax.set_xlim(0, 700); ax.set_ylim(-75, 2); ax.set_xlabel("时间 (ms)"); ax.set_ylabel("剩余能量 (dB)")
    ax.set_title("(b) 能量衰减曲线与混响时间 $T_{60}$", fontsize=FS_TITLE)
    ax.grid(ls=":", alpha=0.5)
    ax = axes[2]
    d = np.linspace(0.2, 6, 200)
    dc = 1.0
    direct = -20 * np.log10(d / dc)
    reverb = np.zeros_like(d)
    ax.plot(d, direct, color=C_GREEN, lw=1.8, label=r"直达声：$-20\log_{10}(d/d_c)$")
    ax.plot(d, reverb, color=C_RED, ls="--", lw=1.8, label="混响声参考：本图设为 0 dB")
    ax.axvline(dc, color="k", ls="--", alpha=0.6)
    ax.annotate("本子图设定 $d_c=1.0$ m\n两条曲线在此相等", xy=(dc, 0),
                xytext=(1.7, 14), fontsize=FS_SMALL, arrowprops=dict(arrowstyle="->", color="k"))
    ax.fill_between(d, direct, reverb, where=direct > reverb, color=C_GREEN, alpha=0.08)
    ax.text(0.27, -19.5, "直达占优\n(DRR>0)", fontsize=FS_LABEL, color=C_GREEN)
    ax.text(3.6, 6, "混响占优\n(DRR<0)", fontsize=FS_LABEL, color=C_RED)
    ax.set_xlabel("声源-麦克风距离 (m)"); ax.set_ylabel("相对声级 (dB)")
    ax.set_ylim(-25, 22); ax.legend(fontsize=FS_SMALL); ax.grid(ls=":", alpha=0.5)
    ax.set_title("(c) 直达混响比 DRR 与临界距离", fontsize=FS_TITLE)
    fig.suptitle("房间脉冲响应、能量衰减与直达混响比（本书仿真）", fontsize=FS_SUP)
    fig.tight_layout()
    save(fig, "fig05_room_acoustics.png")


# ----------------------------------------------------------------------
# 图6 数据组织方式：STFT分帧 / 时频点与快拍 / 协方差矩阵 / 特征值谱
# ----------------------------------------------------------------------
def fig_stft_cov():
    rng = np.random.default_rng(FIGURE_SEEDS["stft_cov"])
    fs = 16000
    t, sig = synth_speech(fs, 1.2, rng=rng)
    n_fft, hop = 512, 128
    win = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n_fft) / n_fft)
    frames = [sig[i:i + n_fft] * win
              for i in range(0, len(sig) - n_fft + 1, hop)]
    S = np.array([np.fft.rfft(fr) for fr in frames]).T  # F x T
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 8.5))
    ax = axes[0, 0]
    tt = t[:3200] * 1000
    ax.plot(tt, sig[:3200], color="gray", lw=0.8)
    for k in (8, 9, 10):
        i0 = k * hop
        seg = np.arange(n_fft)
        ax.plot((i0 + seg) / fs * 1000, win, color=C_BLUE, lw=1.25)
        ax.add_patch(plt.Rectangle((i0 / fs * 1000, -1), n_fft / fs * 1000, 2, fill=False, ec=C_BLUE, ls="--", alpha=0.5))
    ax.text(116, 0.56, "窗长 32 ms\n帧移 8 ms\n相邻帧重叠 75%", ha="left", va="bottom",
            fontsize=FS_SMALL, color=C_BLUE, zorder=10,
            bbox=dict(fc="white", ec="#C8D6E4", lw=0.8, alpha=1.0, pad=2.5))
    ax.set_ylim(-1.12, 1.22)
    ax.set_title("(a) 分帧加窗：把时间信号切成重叠小段", fontsize=FS_TITLE)
    ax.set_xlabel("时间 (ms)", fontsize=FS_LABEL); ax.set_ylabel("幅度", fontsize=FS_LABEL)
    ax.grid(ls=":", alpha=0.4)
    ax = axes[0, 1]
    reference_amplitude = np.max(np.abs(S))
    Sdb = 20 * np.log10(np.maximum(np.abs(S) / reference_amplitude, 1e-3))
    mesh = ax.pcolormesh(np.arange(S.shape[1]) * hop / fs * 1000, np.fft.rfftfreq(n_fft, 1 / fs) / 1000,
                        Sdb, cmap="viridis", shading="auto", vmin=-60, vmax=0)
    fig.colorbar(mesh, ax=ax, shrink=0.8, label="相对全图峰值 (dB)")
    # 标出一个时频点（格子放大标出）
    f0, fb = 60, 20          # 从0计：第60帧起点480ms，频点20为625Hz
    px, py = f0 * hop / fs * 1000, np.fft.rfftfreq(n_fft, 1 / fs)[fb] / 1000
    ax.plot(px, py, "x", color="w", ms=12, mew=2.8)
    ax.annotate(r"时频点 $(f_k, \ell)$" + "\n同格 $M$ 路复谱组成快拍",
                xy=(px, py), xytext=(95, 2.25), fontsize=FS_SMALL, color="w",
                arrowprops=dict(arrowstyle="->", color="w", lw=1.5))
    ax.set_ylim(0, 3); ax.set_xlabel("帧起点时间 (ms)", fontsize=FS_LABEL)
    ax.set_ylabel("频率 (kHz)", fontsize=FS_LABEL)
    ax.set_title("(b) 单麦语谱图（0–3 kHz，周期 Hann 窗）", fontsize=FS_TITLE)
    ax = axes[1, 0]
    M = 8
    R = np.zeros((M, M), dtype=complex)
    srcs = [-20, 30]
    m = np.arange(M) - (M - 1) / 2
    A = ula_steering(0.5 * m, srcs)
    R = A @ np.diag([10, 5]) @ A.conj().T + np.eye(M)
    im = ax.imshow(np.abs(R), cmap="Blues")
    ax.set_xticks(range(M)); ax.set_yticks(range(M))
    ax.set_xticklabels([f"麦{i+1}" for i in range(M)], fontsize=FS_SMALL)
    ax.set_yticklabels([f"麦{i+1}" for i in range(M)], fontsize=FS_SMALL)
    ax.set_title(r"(c) 8 麦空间协方差矩阵 $|\mathbf{R}_{ij}|$（两源例）", fontsize=FS_TITLE)
    fig.colorbar(im, ax=ax, shrink=0.8, label=r"$|\mathbf{R}_{ij}|$")
    ax = axes[1, 1]
    evals = np.linalg.eigvalsh(R)[::-1]
    evals_db = 10 * np.log10(evals)
    colors = [C_RED if i < 2 else C_BLUE for i in range(M)]
    ax.bar(range(1, M + 1), np.maximum(evals_db, 0), bottom=np.minimum(evals_db, 0),
           color=colors, edgecolor="k")
    ax.plot(np.arange(3, M + 1), evals_db[2:], "s", color=C_BLUE, ms=5,
            markerfacecolor="white", zorder=5)
    ax.axhline(0, color=C_BLUE, ls="--", lw=1.2)
    ax.annotate("2 个大特征值\n→ 信号子空间（2 源）", xy=(2.42, evals_db[1] - 1.0),
                xytext=(3.2, 13.8), fontsize=FS_SMALL, color=C_RED,
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
    # 水平括号覆盖 3–8 号噪声特征值
    ax.plot([2.72, 2.72, 8.28, 8.28], [1.2, 2.2, 2.2, 1.2], color=C_BLUE, lw=1.35)
    ax.plot([5.5, 5.5], [2.2, 3.1], color=C_BLUE, lw=1.35)
    ax.text(5.5, 3.5, "6 个小特征值 ≈ 噪声底 (0 dB)\n→ 噪声子空间",
            ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    ax.set_xlabel("特征值序号"); ax.set_ylabel("相对噪声方差的特征值 (dB)")
    ax.set_ylim(-3.5, 21)
    ax.set_title("(d) 特征值谱：信号子空间与噪声子空间", fontsize=FS_TITLE)
    ax.grid(ls=":", alpha=0.4)
    fig.suptitle("从波形到协方差矩阵：阵列算法处理的数据形态", fontsize=FS_SUP)
    fig.tight_layout()
    save(fig, "fig06_stft_cov.png")


# ----------------------------------------------------------------------
# 图10 稀疏阵列：ULA vs 嵌套阵/互质阵 与 差分协同阵
# ----------------------------------------------------------------------
def fig_sparse_array():
    ula = np.arange(6)
    nested = np.array([0, 1, 2, 3, 7, 11])
    coprime = np.array([0, 3, 4, 6, 8, 9])
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.2))
    ax = axes[0]
    for y, (name, pos, c) in enumerate([("均匀线阵 ULA", ula, C_BLUE),
                                        ("嵌套阵 Nested", nested, C_RED),
                                        ("互质阵 Coprime", coprime, C_GREEN)]):
        ax.scatter(pos, np.full_like(pos, 2 - y, dtype=float), s=170, c=c, zorder=6, edgecolors="k")
        ax.text(-0.7, 2 - y, name, fontsize=FS_LABEL, va="center", ha="right")
        for p in pos:
            ax.plot([p, p], [2 - y - 0.16, 2 - y + 0.16], color="k", lw=0.8)
    ax.set_xlim(-5.5, 12.5); ax.set_ylim(-0.6, 2.6)
    ax.set_xticks(range(0, 13)); ax.set_yticks([])
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=FS_SMALL)
    ax.set_xlabel("阵元位置（单位 λ/2）", fontsize=FS_LABEL)
    ax.set_title("(a) 同样 6 个麦克风，三种摆法（横轴单位：半个波长 λ/2）", fontsize=FS_TITLE)
    ax = axes[1]
    def coarray(pos):
        lags = set()
        for p1 in pos:
            for p2 in pos:
                lags.add(p1 - p2)
        return sorted(lags)
    for y, (name, pos, c) in enumerate([("ULA：连续滞后 −5～5（11个）", ula, C_BLUE),
                                        ("嵌套阵：连续滞后 −11～11（23个）", nested, C_RED),
                                        ("互质阵：17个滞后；中心连续13个", coprime, C_GREEN)]):
        lags = coarray(pos)
        ax.scatter(lags, np.full(len(lags), 2 - y, dtype=float), marker="|", s=400, c=c, lw=2.5)
        ax.text(-11.5, 2 - y + 0.32, name, fontsize=FS_LABEL, va="center", color=c)
    ax.scatter([-7, 7], [0, 0], facecolors="none", edgecolors="0.35", s=65, marker="o", zorder=7)
    ax.text(0, -0.36, "空圈：缺少±7；范围−9～9", ha="center", fontsize=FS_SMALL, color="0.3")
    ax.set_xticks([-11, -9, -7, -5, 0, 5, 7, 9, 11])
    ax.set_xlim(-13, 12.5); ax.set_ylim(-0.7, 2.75)
    ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("差分滞后（单位 λ/2）")
    ax.grid(axis="x", ls=":", alpha=0.5)
    ax.set_title("(b) 差分协同阵：所有有序麦对产生有符号差分位置", fontsize=11)
    fig.suptitle("六麦几何与有符号差分位置（按坐标枚举）", fontsize=13)
    fig.tight_layout()
    save(fig, "fig10_sparse_array.png")


# ----------------------------------------------------------------------
# 图18 声学回声消除 AEC：框图 + NLMS收敛曲线(ERLE)
# ----------------------------------------------------------------------
def fig18_erle_simulation():
    """复现图18固定配置的分块 ERLE，并返回稳态窗口均值。"""
    rng = np.random.default_rng(FIGURE_SEEDS["aec"])
    fs = 16000
    sample_count = int(1.6 * fs)
    taps = 128
    h = np.exp(-np.arange(taps) / 25) * rng.standard_normal(taps)
    x = np.convolve(rng.standard_normal(sample_count), np.ones(8) / 8)[:sample_count]
    echo = np.convolve(x, h)[:sample_count]
    near = np.zeros(sample_count)
    near[int(0.8 * fs):int(1.2 * fs)] = (
        0.7 * rng.standard_normal(int(0.4 * fs)))
    microphone = echo + near
    weights = np.zeros(taps)
    step_size = 0.5
    residual = np.zeros(sample_count)
    freeze = np.zeros(sample_count, dtype=bool)
    for n in range(taps - 1, sample_count):
        # 当前样本在首位：[x[n], x[n-1], ..., x[n-L+1]]，与 np.convolve 对齐。
        reference = x[n - taps + 1:n + 1][::-1]
        estimate = weights @ reference
        residual[n] = microphone[n] - estimate
        if int(0.8 * fs) <= n < int(1.2 * fs):
            freeze[n] = True
            continue
        weights += (step_size * reference * residual[n]
                    / (reference @ reference + 1e-6))

    block_size = 400
    block_count = (sample_count - taps) // block_size
    erle, times = [], []
    for block in range(block_count):
        segment = slice(taps + block * block_size,
                        taps + (block + 1) * block_size)
        if freeze[segment].any():
            erle.append(np.nan)
        else:
            echo_power = np.mean(echo[segment] ** 2)
            residual_power = np.mean(residual[segment] ** 2)
            erle.append(10 * np.log10(
                echo_power / (residual_power + 1e-12)))
        times.append((taps + block * block_size) / fs)

    times = np.asarray(times)
    erle = np.asarray(erle, dtype=float)
    steady = (times > 0.45) & (times < 0.8) & np.isfinite(erle)
    plateau = float(np.mean(erle[steady]))
    return times, erle, plateau


def _fig18_unfrozen_erle():
    """与 fig18_erle_simulation 同参数但不冻结抽头的对照 ERLE 轨迹。"""
    rng = np.random.default_rng(FIGURE_SEEDS["aec"])
    fs = 16000
    sample_count = int(1.6 * fs)
    taps = 128
    h = np.exp(-np.arange(taps) / 25) * rng.standard_normal(taps)
    x = np.convolve(rng.standard_normal(sample_count), np.ones(8) / 8)[:sample_count]
    echo = np.convolve(x, h)[:sample_count]
    near = np.zeros(sample_count)
    near[int(0.8 * fs):int(1.2 * fs)] = (
        0.7 * rng.standard_normal(int(0.4 * fs)))
    microphone = echo + near
    weights = np.zeros(taps)
    step_size = 0.5
    residual = np.zeros(sample_count)
    dt_mask = np.zeros(sample_count, dtype=bool)
    dt_mask[int(0.8 * fs):int(1.2 * fs)] = True
    for n in range(taps - 1, sample_count):
        reference = x[n - taps + 1:n + 1][::-1]
        estimate = weights @ reference
        residual[n] = microphone[n] - estimate
        weights += (step_size * reference * residual[n]
                    / (reference @ reference + 1e-6))

    block_size = 400
    block_count = (sample_count - taps) // block_size
    erle, times = [], []
    for block in range(block_count):
        segment = slice(taps + block * block_size,
                        taps + (block + 1) * block_size)
        if dt_mask[segment].any():
            erle.append(np.nan)
        else:
            echo_power = np.mean(echo[segment] ** 2)
            residual_power = np.mean(residual[segment] ** 2)
            erle.append(10 * np.log10(
                echo_power / (residual_power + 1e-12)))
        times.append((taps + block * block_size) / fs)
    return np.asarray(times), np.asarray(erle, dtype=float)


def fig_aec():
    """图18（四联图）：线性 AEC 模型、归一化回声路径、短窗泳道波形与双讲冻结 ERLE。"""
    fig = plt.figure(figsize=(9.5, 9.6), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=(1.08, 1.0), width_ratios=(1.08, 1.0))

    # ---- (a) 线性 AEC 信号模型与声学回路框图 ----
    ax = fig.add_subplot(grid[0, 0])
    ax.axis("off"); ax.set_xlim(0, 12.25); ax.set_ylim(0, 8.2)

    def box(x, y, w, h, label, color="#E8EFF5"):
        ax.add_patch(plt.Rectangle((x, y), w, h, fc=color, ec=C_MAIN, lw=1.15, zorder=3))
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=FS_SMALL, zorder=4)

    def arrow(a, b, color=C_BLUE, style="-"):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13,
                                     color=color, lw=1.45, ls=style, zorder=2))

    # 顶行：声学回声物理回路 x[n] -> h[n] -> y[n] + s[n] -> d[n]
    box(0.10, 5.8, 2.10, 1.15, "播放参考\n$x[n]$", "#F5ECE4")
    box(2.75, 5.8, 2.50, 1.15, "回声路径\n$h[n]$", "#E8EFF5")
    ax.add_patch(Circle((6.95, 6.375), 0.38, fc="white", ec=C_MAIN, lw=1.2, zorder=3))
    ax.text(6.95, 6.375, "Σ", ha="center", va="center", fontsize=FS_LABEL, zorder=4)
    box(8.35, 5.8, 3.65, 1.15, "麦克风拾音\n$d[n]=y+s+v$", "#F4E8E5")
    arrow((2.20, 6.375), (2.75, 6.375))
    arrow((5.25, 6.375), (6.57, 6.375))
    ax.text(5.88, 6.68, "$y[n]$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    ax.text(6.36, 6.08, "+", ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)
    arrow((6.95, 7.62), (6.95, 6.76), C_GREEN)
    ax.text(7.24, 7.22, "近端 $s[n]+v[n]$", ha="left", va="center", fontsize=FS_SMALL, color=C_GREEN)
    ax.text(6.66, 6.90, "+", ha="center", va="center", fontsize=FS_SMALL, color=C_GREEN)
    arrow((7.33, 6.375), (8.35, 6.375), C_RED)

    # 中行：自适应预测与对消 x[n] -> w_hat[n] -> y_hat[n] -> d[n]-y_hat[n]=e[n]
    box(2.75, 3.25, 2.50, 1.15, "自适应滤波\n$\\hat{\\vec{w}}[n]$", "#E8EFF5")
    ax.add_patch(Circle((6.95, 3.825), 0.38, fc="white", ec=C_MAIN, lw=1.2, zorder=3))
    ax.text(6.95, 3.825, "Σ", ha="center", va="center", fontsize=FS_LABEL, zorder=4)
    box(8.35, 3.25, 3.65, 1.15, "残差输出\n$e[n]=d-\\hat{y}$", "#E8F1EE")
    ax.plot([1.15, 1.15, 2.75], [5.8, 3.825, 3.825], color=C_BLUE, lw=1.45, zorder=1)
    arrow((2.40, 3.825), (2.75, 3.825), C_BLUE)
    arrow((5.25, 3.825), (6.57, 3.825), C_BLUE)
    ax.text(5.88, 4.13, "$\\hat{y}[n]$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    ax.text(6.36, 3.53, "−", ha="center", va="center", fontsize=FS_LABEL, color=C_RED)
    ax.plot([10.175, 10.175, 6.95], [5.8, 4.95, 4.95], color=C_RED, lw=1.45, zorder=1)
    arrow((6.95, 4.95), (6.95, 4.21), C_RED)
    ax.text(7.24, 4.48, "+", ha="center", va="center", fontsize=FS_SMALL, color=C_RED)
    arrow((7.33, 3.825), (8.35, 3.825), C_GREEN)

    # 底行：NLMS 更新 + DTD 冻结开关
    box(2.75, 0.70, 2.50, 1.15, "NLMS 更新\n$\\hat{\\vec{w}}[n+1]$", "#EFEBF3")
    box(6.45, 0.70, 3.15, 1.15, "DTD 冻结开关\n(由 $x, d$ 控制)", "#F5ECE4")
    ax.plot([1.15, 1.15, 2.75], [3.825, 1.275, 1.275], color=C_BLUE, lw=1.45, zorder=1)
    arrow((2.40, 1.275), (2.75, 1.275), C_BLUE)
    ax.plot([10.85, 10.85, 4.00], [3.25, 0.22, 0.22], color=C_GREEN, lw=1.45, zorder=1)
    arrow((4.00, 0.22), (4.00, 0.70), C_GREEN)
    ax.text(11.12, 1.55, "$e$", ha="left", va="center", fontsize=FS_SMALL, color=C_GREEN)
    arrow((4.00, 1.85), (4.00, 3.25), C_PURPLE)
    ax.text(4.20, 2.55, "更新", ha="left", va="center", fontsize=FS_SMALL, color=C_PURPLE)
    arrow((6.45, 1.275), (5.25, 1.275), C_ORANGE, "--")
    ax.text(5.85, 1.50, "冻结", ha="center", va="bottom", fontsize=FS_SMALL, color=C_ORANGE)
    ax.set_title("(a) 线性 AEC 信号模型与声学回路", fontsize=FS_TITLE)

    # ---- (b) 合成房间回声路径 h[n]（归一化 ||h||_2 = 0.70，ERL ≈ +3.1 dB）----
    ax = fig.add_subplot(grid[0, 1])
    fs = 16000
    taps_h = 256
    rng_h = np.random.default_rng(7)
    n_idx = np.arange(taps_h)
    h_raw = 0.065 * np.exp(-n_idx / 55.0) * rng_h.standard_normal(taps_h)
    h_raw[0] = 1.0
    early_echo = [(25, 0.45), (62, -0.30), (103, 0.18)]
    for idx_e, amp_e in early_echo:
        h_raw[idx_e] = amp_e
    h_vis = h_raw * (0.70 / np.linalg.norm(h_raw))
    erl_db = -20.0 * np.log10(np.linalg.norm(h_vis))
    t_h_ms = n_idx / fs * 1000.0
    ax.plot(t_h_ms, h_vis, color=C_BLUE, lw=1.1, label="回声路径 $h[n]$")
    ax.plot([0.0], [h_vis[0]], "o", color=C_GREEN, ms=5.5, zorder=5, label="直达声")
    ax.plot([i / fs * 1000.0 for i, _ in early_echo],
            [h_vis[i] for i, _ in early_echo], "s", color=C_ORANGE, ms=4.5, zorder=5,
            label="早期反射")
    ax.axhline(0, color="0.5", lw=0.7)
    ax.set_xlim(-0.4, 16.2); ax.set_ylim(-0.34, 0.78)
    ax.text(15.6, 0.36, f"全路径 $\\|h\\|_2 = 0.70$\n(ERL ≈ +{erl_db:.1f} dB)",
            ha="right", va="center", fontsize=FS_SMALL, color=C_MAIN,
            bbox=dict(fc="white", ec="#DDD8CE", alpha=0.94, pad=2.5))
    ax.annotate("指数衰减尾", xy=(11.5, 0.03), xytext=(10.2, -0.24),
                fontsize=FS_SMALL, color=C_RED,
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.1))
    ax.set_xlabel("延迟时间 (ms)", fontsize=FS_LABEL)
    ax.set_ylabel("抽头幅度", fontsize=FS_LABEL)
    ax.set_title("(b) 合成回声路径 $h[n]$（256 抽头 / 16 ms）", fontsize=FS_TITLE)
    ax.legend(loc="upper right", fontsize=FS_SMALL, framealpha=0.94)
    ax.grid(ls=":", alpha=0.45)

    # ---- (c) 50 ms 短窗泳道波形对比：x[n], y[n], s[n], d[n] ----
    ax = fig.add_subplot(grid[1, 0])
    n_win = int(0.050 * fs)  # 50 ms = 800 samples
    t_w = np.arange(n_win) / fs
    t_w_ms = t_w * 1000.0
    # 构造易读的带限平滑远端脉冲语段与后半段合成近端测试信号
    env_x = np.exp(-0.5 * ((t_w_ms - 14.0) / 5.5) ** 2) + 0.75 * np.exp(-0.5 * ((t_w_ms - 34.0) / 5.0) ** 2)
    x_w = env_x * (0.65 * np.sin(2 * np.pi * 260 * t_w) + 0.35 * np.sin(2 * np.pi * 620 * t_w))
    y_w = np.convolve(x_w, h_vis)[:n_win]
    env_s = np.where(t_w_ms >= 24.0, np.sin(np.pi * np.clip((t_w_ms - 24.0) / 24.0, 0.0, 1.0)) ** 0.8, 0.0)
    s_w = 0.75 * env_s * np.sin(2 * np.pi * 430 * t_w + 0.5)
    d_w = y_w + s_w
    scale_w = max(np.max(np.abs(x_w)), np.max(np.abs(d_w))) * 1.18
    lanes = [
        (3.0, x_w / scale_w, C_BLUE, "-", "远端参考 $x[n]$"),
        (2.0, y_w / scale_w, C_ORANGE, "--", "回声 $y[n]=(x*h)[n]$"),
        (1.0, s_w / scale_w, C_GREEN, "-.", "合成近端测试信号 $s[n]$"),
        (0.0, d_w / scale_w, C_MAIN, "-", "麦克风拾音 $d[n]=y+s$"),
    ]
    ax.axvspan(24.0, 50.0, color=C_GREEN, alpha=0.09, zorder=0)
    ax.text(37.0, 3.60, "双讲段（叠加近端）", ha="center", va="center",
            fontsize=FS_SMALL, color=C_GREEN, zorder=6,
            bbox=dict(fc="white", ec=C_GREEN, lw=0.7, alpha=0.92, pad=1.6))
    for center, wave, color, style, lbl in lanes:
        ax.axhline(center, color="0.75", lw=0.6, zorder=1)
        ax.plot(t_w_ms, center + 0.38 * wave, style, color=color, lw=1.35, zorder=3)
        ax.text(0.8, center + 0.34, lbl, fontsize=FS_SMALL, color=color,
                va="bottom", ha="left", zorder=5,
                bbox=dict(fc="white", ec="none", alpha=0.82, pad=0.6))
    ax.set_xlim(0, 50.0); ax.set_ylim(-0.55, 3.95)
    ax.set_yticks([])
    ax.set_xlabel("短窗时间 (ms)", fontsize=FS_LABEL)
    ax.set_ylabel("分泳道归一化波形", fontsize=FS_LABEL)
    ax.set_title("(c) 50 ms 短窗泳道：回声拖尾与近端叠加", fontsize=FS_TITLE)
    ax.grid(axis="x", ls=":", alpha=0.45)

    # ---- (d) 双讲冻结 vs 不冻结 ERLE 对比 ----
    ax = fig.add_subplot(grid[1, 1])
    t_axis, erle_frozen, window_mean = fig18_erle_simulation()
    _, erle_unfrozen = _fig18_unfrozen_erle()
    ax.plot(t_axis, erle_frozen, color=C_BLUE, lw=1.7, ls="-",
            marker="o", markevery=5, ms=4.5, label="双讲冻结（保持收敛）")
    ax.plot(t_axis, erle_unfrozen, color=C_RED, lw=1.7, ls="--",
            marker="s", markevery=5, ms=4.5, label="双讲时继续更新")
    ax.axvspan(0.8, 1.2, color=C_ORANGE, alpha=0.14)
    ax.annotate(f"稳态均值 ≈ {window_mean:.0f} dB",
                xy=(0.62, window_mean), xytext=(0.12, 34.5),
                fontsize=FS_SMALL, color=C_BLUE,
                bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.0),
                arrowprops=dict(arrowstyle="->", color=C_BLUE, lw=1.2))
    ax.annotate("不冻结：ERLE 骤降 ~10 dB",
                xy=(1.23, 20.6), xytext=(0.56, 10.0),
                ha="center", va="center", fontsize=FS_SMALL, color=C_RED,
                bbox=dict(fc="white", ec=C_RED, lw=0.7, alpha=0.94, pad=1.8),
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.2))
    ax.text(1.0, 24.0, "合成近端\n测试信号段", fontsize=FS_SMALL,
            color=C_ORANGE, ha="center", va="center",
            bbox=dict(fc="white", ec="none", alpha=0.88, pad=1.2))
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.set_ylim(-5, 42); ax.set_xlim(0, 1.6)
    ax.set_title("(d) 16 kHz / 128 抽头 NLMS：冻结 vs 不冻结", fontsize=FS_TITLE)
    ax.legend(fontsize=FS_SMALL, loc="lower right", framealpha=0.94)
    ax.grid(ls=":", alpha=0.45)

    fig.suptitle("声学回声消除问题、路径结构与双讲冻结对比", fontsize=FS_SUP)
    save(fig, "fig18_aec.png")

# ----------------------------------------------------------------------
# 图20 WPE 去混响：混响语音 → WPE → 去混响语音（算法演示）
# ----------------------------------------------------------------------
def wpe_past_frames(Y, K, delay):
    """构造单通道 WPE 回归器。

    对第 t 帧，K 列依次是 y[t-delay], ..., y[t-delay-K+1]。
    返回 (t0, Ypast, ycur)，其中 t0=delay+K-1。
    """
    Y = np.asarray(Y)
    if Y.ndim != 2:
        raise ValueError("Y 必须是 F×T 矩阵")
    if K < 1 or delay < 1:
        raise ValueError("K 和 delay 必须为正整数")
    _, T = Y.shape
    t0 = delay + K - 1
    if T <= t0:
        return t0, np.empty((Y.shape[0], K, 0), dtype=Y.dtype), Y[:, t0:]
    past = np.stack(
        [Y[:, t0 - delay - k:T - delay - k] for k in range(K)], axis=1)
    return t0, past, Y[:, t0:]


def solve_wpe_filter(weighted_covariance, weighted_cross, relative_loading=1e-6):
    """求单频点 WPE 滤波器；加载量相对矩阵平均对角线定义。"""
    weighted_covariance = np.asarray(weighted_covariance, dtype=complex)
    weighted_cross = np.asarray(weighted_cross, dtype=complex)
    if weighted_covariance.ndim != 2 or weighted_covariance.shape[0] != weighted_covariance.shape[1]:
        raise ValueError("weighted_covariance 必须是方阵")
    if weighted_cross.shape != (weighted_covariance.shape[0],):
        raise ValueError("weighted_cross 的长度必须与方阵阶数一致")
    value = np.asarray(relative_loading)
    if value.ndim != 0 or value.dtype.kind not in "iuf" or not np.isfinite(value) or value < 0:
        raise ValueError("relative_loading 必须是有限非负实标量")
    if weighted_cross.size == 0 or not np.all(np.isfinite(weighted_covariance)) or not np.all(np.isfinite(weighted_cross)):
        raise ValueError("WPE 统计量必须非空且有限")
    magnitude = max(np.max(np.abs(weighted_covariance.real)),
                    np.max(np.abs(weighted_covariance.imag)))
    if magnitude == 0:
        if np.any(weighted_cross):
            raise ValueError("零协方差不能配非零互相关")
        return np.zeros_like(weighted_cross), 0.0
    covariance = (weighted_covariance.real / magnitude
                  + 1j * (weighted_covariance.imag / magnitude))
    if not np.allclose(covariance, covariance.conj().T, rtol=1e-12, atol=1e-14):
        raise ValueError("协方差必须是厄米矩阵")
    if np.linalg.eigvalsh(covariance)[0] < -1e-12 * weighted_cross.size:
        raise ValueError("协方差必须为半正定矩阵")
    mean_diagonal = np.mean(np.diag(covariance).real)
    if mean_diagonal <= 0:
        raise ValueError("非零协方差必须具有正的平均对角线")
    loading_scaled = float(value) * mean_diagonal
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        loading = loading_scaled * magnitude
        loaded = covariance + loading_scaled * np.eye(weighted_cross.size)
        cross = weighted_cross.real / magnitude + 1j * (weighted_cross.imag / magnitude)
    if not np.isfinite(loading) or not np.all(np.isfinite(loaded)) or not np.all(np.isfinite(cross)):
        raise ValueError("加载后的统计量不能由当前浮点类型表示")
    solve_scale = max(np.max(np.abs(loaded.real)), np.max(np.abs(loaded.imag)))
    if solve_scale > np.sqrt(np.finfo(float).max):
        loaded = loaded.real / solve_scale + 1j * (loaded.imag / solve_scale)
        cross = cross.real / solve_scale + 1j * (cross.imag / solve_scale)
    filt = np.linalg.solve(loaded, cross)
    if not np.all(np.isfinite(filt)):
        raise ValueError("WPE 滤波器不能由当前浮点类型表示")
    return filt, float(loading)


def _normalized_spectral_vector(value):
    """组件归一，非零丢失时明确拒绝当前 float64 支持范围。"""
    scale = float(max(np.max(np.abs(value.real)), np.max(np.abs(value.imag))))
    if scale == 0:
        return value.copy(), scale
    normalized = np.empty_like(value)
    normalized.real, normalized.imag = value.real / scale, value.imag / scale
    if (np.any((value.real != 0) & (normalized.real == 0)) or
            np.any((value.imag != 0) & (normalized.imag == 0))):
        raise ValueError("谱指标归一化超出当前 float64 求值支持范围")
    return normalized, scale


def _spectral_inputs(spectrum, frame_mask):
    value = np.asarray(spectrum, dtype=complex)
    mask = np.asarray(frame_mask)
    if (value.ndim != 2 or any(size == 0 for size in value.shape) or
            not np.all(np.isfinite(value)) or mask.dtype.kind != "b" or
            mask.shape != (value.shape[1],) or not np.any(mask)):
        raise ValueError("须有限非空 F×T 谱及含至少一帧的布尔评分掩码")
    return value, mask


def scale_aligned_spectral_nmse_db(reference, estimate, frame_mask):
    """单一复增益谱 NMSE；零参考未定义，零估计为 0 dB，精确匹配为 −∞。"""
    reference, frame_mask = _spectral_inputs(reference, frame_mask)
    estimate, _ = _spectral_inputs(estimate, frame_mask)
    if reference.shape != estimate.shape:
        raise ValueError("参考与估计谱矩阵须同形")
    r, reference_scale = _normalized_spectral_vector(reference[:, frame_mask].ravel())
    x, estimate_scale = _normalized_spectral_vector(estimate[:, frame_mask].ravel())
    if reference_scale == 0:
        raise ValueError("零参考能量的 NMSE 未定义")
    if estimate_scale == 0:
        return 0.0
    gain = np.vdot(x, r) / np.vdot(x, x).real
    error, error_scale = _normalized_spectral_vector(r - gain * x)
    if error_scale == 0:
        return float("-inf")
    # 先在各自归一域内求能量，再在对数域组合，避免把小误差平方成零。
    return float(10 * (np.log10(np.vdot(error, error).real) +
                        2 * np.log10(error_scale) - np.log10(np.vdot(r, r).real)))


def quiet_energy_ratio_db(spectrum, frame_mask):
    """指定帧能量/全部帧能量；真零分子为 −∞，零总能量未定义。"""
    spectrum, frame_mask = _spectral_inputs(spectrum, frame_mask)
    total, total_scale = _normalized_spectral_vector(spectrum.ravel())
    quiet, quiet_scale = _normalized_spectral_vector(spectrum[:, frame_mask].ravel())
    if total_scale == 0:
        raise ValueError("零总能量的占比未定义")
    if quiet_scale == 0:
        return float("-inf")
    return float(10 * (np.log10(np.vdot(quiet, quiet).real) +
                        2 * (np.log10(quiet_scale) - np.log10(total_scale)) -
                        np.log10(np.vdot(total, total).real)))


def smooth_power_valid(power, width=5):
    """沿最后一轴做移动平均；边缘只除以实际参与平均的样本数。"""
    power = np.asarray(power, dtype=float)
    if power.ndim != 2:
        raise ValueError("power 必须是 F×T 矩阵")
    if not isinstance(width, (int, np.integer)) or width < 1:
        raise ValueError("width 必须为正整数")
    if power.shape[1] == 0:
        return power.copy()
    effective_width = min(int(width), power.shape[1])
    kernel = np.ones(effective_width, dtype=float)
    counts = np.convolve(np.ones(power.shape[1]), kernel, mode="same")
    return np.apply_along_axis(
        lambda row: np.convolve(row, kernel, mode="same") / counts,
        1,
        power,
    )


def stft_analysis(signal, window, hop):
    """按完整窗分帧并返回 F×T 单边 STFT；恰好贴住末尾的完整帧会被保留。"""
    signal = np.asarray(signal)
    window = np.asarray(window)
    if signal.ndim != 1 or window.ndim != 1 or window.size == 0:
        raise ValueError("signal 和 window 必须是一维数组，且 window 非空")
    if not isinstance(hop, (int, np.integer)) or hop < 1:
        raise ValueError("hop 必须为正整数")
    n_fft = window.size
    if signal.size < n_fft:
        return np.empty((n_fft // 2 + 1, 0), dtype=complex)
    frames = [signal[start:start + n_fft] * window
              for start in range(0, signal.size - n_fft + 1, hop)]
    return np.asarray([np.fft.rfft(frame) for frame in frames]).T


def wpe_dereverb(Y, K=10, delay=3, iters=3):
    """单通道 WPE (Nakatani 2010)。Y: F x T 复数 STFT。"""
    Y = np.asarray(Y, dtype=complex)
    if Y.ndim != 2:
        raise ValueError("Y 必须是 F×T 矩阵")
    if isinstance(K, (bool, np.bool_)) or not isinstance(K, (int, np.integer)) or K < 0:
        raise ValueError("K 必须为非负整数")
    if isinstance(delay, (bool, np.bool_)) or not isinstance(delay, (int, np.integer)) or delay < 1:
        raise ValueError("delay 必须为正整数")
    if isinstance(iters, (bool, np.bool_)) or not isinstance(iters, (int, np.integer)) or iters < 0:
        raise ValueError("iters 必须为非负整数")
    if not np.all(np.isfinite(Y)):
        raise ValueError("Y 必须只含有限复数")
    F, T = Y.shape
    if K == 0 or iters == 0 or T == 0 or F == 0 or T <= delay + K - 1:
        return Y.copy()
    # 绘图变体仅指定居中五帧功率上下文；唯一WPE求解及边界在第7章核。
    from codes.chapters.ch07.core.dereverberation import offline_wpe
    return offline_wpe(Y, taps=K, delay=delay, iterations=iters,
                       diagonal_loading=1e-6, power_floor=1e-5, power_context=2)


def fig_wpe():
    rng = np.random.default_rng(FIGURE_SEEDS["wpe"])
    fs = 16000
    t, clean = synth_speech(fs, 1.4, rng=rng)
    T60 = 0.6
    L = int(0.8 * fs)
    tt = np.arange(L) / fs
    direct_index = int(0.01 * fs)
    drr_db = 6.0
    late_tail = rng.standard_normal(L) * np.exp(-6.91 * tt / T60)
    late_tail[:direct_index + 1] = 0
    # 令直达脉冲能量为 1，晚期尾声总能量为 10^(-DRR/10)。
    # 这样归一化不会把直达声淹没，三幅图的强弱关系也有明确口径。
    late_tail /= np.linalg.norm(late_tail)
    late_tail *= 10 ** (-drr_db / 20)
    rir = late_tail
    rir[direct_index] = 1.0
    rev = np.convolve(clean, rir)[:len(clean)]
    n_fft, hop = 512, 128
    win = np.hanning(n_fft)
    Yr = stft_analysis(rev, win, hop)
    # 参考延迟至接收时轴；麦克风及 WPE 输出不前移，传播时延仍然保留。
    clean_aligned = causal_delay(clean, direct_index)
    Yc_aligned = stft_analysis(clean_aligned, win, hop)
    prediction_order, prediction_delay = 10, 6
    Xd = wpe_dereverb(Yr, K=prediction_order, delay=prediction_delay, iters=3)
    aligned_frame_power = np.mean(np.abs(Yc_aligned) ** 2, axis=0)
    active = aligned_frame_power >= 0.10 * aligned_frame_power.max()
    quiet = aligned_frame_power <= 0.01 * aligned_frame_power.max()
    rev_quiet_db = quiet_energy_ratio_db(Yr, quiet)
    wpe_quiet_db = quiet_energy_ratio_db(Xd, quiet)
    rev_nmse_db = scale_aligned_spectral_nmse_db(Yc_aligned, Yr, active)
    wpe_nmse_db = scale_aligned_spectral_nmse_db(Yc_aligned, Xd, active)
    fig, axes = plt.subplots(3, 1, figsize=(8.8, 8.6), sharex=True, layout="constrained")
    tms = np.arange(Yc_aligned.shape[1]) * hop / fs * 1000
    fk = np.fft.rfftfreq(n_fft, 1 / fs) / 1000
    reference_amplitude = max(np.abs(S).max() for S in (Yc_aligned, Yr, Xd))
    mesh = None
    for idx, (ax, (S, title)) in enumerate(zip(axes, [
            (Yc_aligned, "(a) 干净参考（对齐 10 ms 直达时延）"),
            (Yr, f"(b) 混响输入：安静帧能量比 {rev_quiet_db:.1f} dB"),
            (Xd, f"(c) WPE 输出：安静帧能量比降至 {wpe_quiet_db:.1f} dB")])):
        # 10log10(|S|^2/ref^2) 与 20log10(|S|/ref) 等价；三图共用参考值。
        Sdb = 10 * np.log10((np.abs(S) ** 2 + 1e-16) / reference_amplitude ** 2)
        mesh = ax.pcolormesh(tms, fk, Sdb, cmap="viridis", shading="auto",
                             vmin=-55, vmax=0)
        ax.set_ylim(0, 2.5)
        ax.set_ylabel("频率 (kHz)", fontsize=FS_LABEL)
        ax.set_title(title, fontsize=FS_TITLE)
        if idx == 1:
            # 高亮两处语音停顿静音拖尾缝隙：句间缝隙 + 句末拖尾（标签置于顶部 1.9～2.4 kHz 暗区，零遮挡谐波）
            for x0, w_box in ((612, 82), (1148, 212)):
                ax.add_patch(plt.Rectangle(
                    (x0, 0.06), w_box, 2.38, fc="none", ec="#FF5252",
                    lw=1.8, ls="--", zorder=6))
            ax.text(653, 2.40, "静音缝隙被尾声填满", ha="center", va="top",
                    fontsize=FS_SMALL, color="#FFFFFF", fontweight="semibold", zorder=7,
                    bbox=dict(fc="#8B1E1E", ec="#FF8A80", lw=0.8, alpha=0.90, boxstyle="round,pad=0.18"))
            ax.text(1254, 2.40, "句末晚期混响长尾", ha="center", va="top",
                    fontsize=FS_SMALL, color="#FFFFFF", fontweight="semibold", zorder=7,
                    bbox=dict(fc="#8B1E1E", ec="#FF8A80", lw=0.8, alpha=0.90, boxstyle="round,pad=0.18"))
        elif idx == 2:
            for x0, w_box in ((612, 82), (1148, 212)):
                ax.add_patch(plt.Rectangle(
                    (x0, 0.06), w_box, 2.38, fc="none", ec="#FF5252",
                    lw=1.8, ls="--", zorder=6))
            ax.text(653, 2.40, "缝隙重现清晰暗带", ha="center", va="top",
                    fontsize=FS_SMALL, color="#FFFFFF", fontweight="semibold", zorder=7,
                    bbox=dict(fc="#164E3F", ec="#80CBC4", lw=0.8, alpha=0.92, boxstyle="round,pad=0.18"))
            ax.text(1254, 2.40, "晚期拖尾显著抑制", ha="center", va="top",
                    fontsize=FS_SMALL, color="#FFFFFF", fontweight="semibold", zorder=7,
                    bbox=dict(fc="#164E3F", ec="#80CBC4", lw=0.8, alpha=0.92, boxstyle="round,pad=0.18"))
            ax.set_xlabel("接收时轴上的帧起点 (ms)", fontsize=FS_LABEL)
    fig.suptitle("单通道 WPE 去混响语谱图对比（$T_{60}=0.6$ s，DRR = 6 dB）", fontsize=FS_SUP)
    cb = fig.colorbar(mesh, ax=axes, shrink=0.88, pad=0.015, label="相对谱能量 (dB)")
    cb.ax.tick_params(labelsize=FS_SMALL)
    cb.set_label("相对谱能量 (dB)", fontsize=FS_LABEL)
    cb.outline.set_linewidth(1.1)
    wpe_sources = {
        name: hashlib.sha256((OUT.parent / name).read_bytes()).hexdigest()
        for name in ("scripts/make_figures.py",
                     "codes/chapters/ch07/core/dereverberation.py",
                     "codes/chapters/ch02/core/conventions.py")}
    report = {
        "schema_version": 1,
        "generator": "scripts/make_figures.py::fig_wpe",
        "source_sha256": source_script_digest(),
        "generator_inputs": wpe_sources,
        "data_type": "mathematical synthetic signal and impulse response; not real speech or measured RIR",
        "parameters": {"sample_rate_hz": fs, "duration_seconds": 1.4,
            "seed": FIGURE_SEEDS["wpe"], "rir_length_samples": L,
            "direct_delay_samples": direct_index, "decay_parameter_seconds": T60,
            "drr_db": drr_db, "fft_size": n_fft, "hop_samples": hop,
            "window": "symmetric Hann (numpy.hanning)", "center": False,
            "padding": False, "taps": prediction_order, "delay_frames": prediction_delay,
            "iterations": 3, "power_smoothing": "5 frames centered, truncate and renormalize at boundaries",
            "relative_power_floor": 1e-5, "relative_loading": 1e-6},
        "time_axis": "Reference delayed 160 samples; input and output stay on receiver timeline; no propagation compensation",
        "measurement": {"frequency_bins": int(Yr.shape[0]), "frequency_range_hz": [0, fs//2],
            "display_frequency_range_hz": [0, 2500], "frame_count": int(Yr.shape[1]),
            "last_frame_start_ms": float(tms[-1]), "active_frames": int(active.sum()),
            "quiet_frames": int(quiet.sum()), "other_frames": int((~(active|quiet)).sum()),
            "active_threshold_fraction_of_reference_peak": .10,
            "quiet_threshold_fraction_of_reference_peak": .01,
            "nmse_alignment": "one complex gain over all active frame-frequency coefficients"},
        "results": {}
    }
    for name, spectrum, ratio, nmse in [("input", Yr, rev_quiet_db, rev_nmse_db),
                                      ("output", Xd, wpe_quiet_db, wpe_nmse_db)]:
        reference_active = Yc_aligned[:, active].ravel()
        estimate_active = spectrum[:, active].ravel()
        cross = np.vdot(reference_active, estimate_active)
        report["results"][name] = {
            "quiet_energy": float(np.sum(np.abs(spectrum[:, quiet])**2)),
            "total_energy": float(np.sum(np.abs(spectrum)**2)),
            "quiet_energy_ratio_db": float(ratio), "active_scale_aligned_nmse_db": float(nmse),
            "active_alignment": {
                "reference_energy": float(np.vdot(reference_active, reference_active).real),
                "estimate_energy": float(np.vdot(estimate_active, estimate_active).real),
                "reference_conjugate_dot_estimate": [float(cross.real), float(cross.imag)]}}
    destination = Path(__file__).resolve().parents[1] / "codes/chapters/ch07/reports/figure20_wpe.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    save(fig, "fig20_wpe.png", {
        "GeneratorInputs": json.dumps(wpe_sources, sort_keys=True)})


# ----------------------------------------------------------------------
# 图1 人类双耳定位线索：ITD / ILD
# ----------------------------------------------------------------------
def fig_binaural():
    fig = plt.figure(figsize=(9.4, 9.6), layout="constrained")
    gs = fig.add_gridspec(3, 1, height_ratios=[1.22, 1.0, 0.96])

    # (a) Top-down Woodworth rigid-sphere geometry
    ax = fig.add_subplot(gs[0, 0])
    ax.set_aspect("equal")
    ax.axis("off")
    a = 1.0
    bearing_deg = 30.0
    theta_rad = np.deg2rad(bearing_deg)
    th = np.deg2rad(90.0 - bearing_deg)
    u_src = np.array([np.sin(theta_rad), np.cos(theta_rad)])
    u_wf = np.array([-np.cos(theta_rad), np.sin(theta_rad)])  # perpendicular to u_src

    ax.add_patch(Circle((0, 0), a, fc="#F5ECE4", ec=C_MAIN, lw=1.6, zorder=2))
    ax.scatter([0], [0], s=26, c=C_MAIN, zorder=6)
    ax.text(0.08, -0.22, r"$O$", fontsize=FS_LABEL, color=C_MAIN, zorder=7)
    ax.scatter([-a, a], [0, 0], s=140, c=C_BLUE, zorder=6, edgecolors=C_MAIN, lw=1.0)
    ax.text(-a - 0.16, -0.22, "左耳 $L$", fontsize=FS_LABEL, ha="right", va="center")
    ax.text(a + 0.18, -0.20, "右耳 $R$", fontsize=FS_LABEL, ha="left", va="center")

    # Incoming parallel wavefront rays (kept clear of 0°..30° angle-label sector)
    for dy in (-0.36, -0.74, -1.12):
        p1 = 2.75 * u_src + dy * u_wf
        p2 = 1.18 * u_src + dy * u_wf
        ax.annotate("", xy=tuple(p2), xytext=tuple(p1),
                    arrowprops=dict(arrowstyle="->", color=C_BLUE, alpha=0.55, lw=1.25),
                    zorder=3)

    # Source bearing ray (red) and 0 deg front axis
    ax.plot([0, 0], [0.0, 2.45], color=C_MAIN, ls="--", lw=1.1, zorder=3)
    ax.annotate("", xy=tuple(2.85 * u_src), xytext=tuple(1.02 * u_src),
                arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.9), zorder=5)
    ax.text(2.85 * u_src[0] + 0.12, 2.85 * u_src[1] - 0.05, "声源方向",
            fontsize=FS_LABEL, color=C_RED, va="center")
    ax.text(2.42, 1.88, "平面波入射", fontsize=FS_SMALL, color=C_BLUE, ha="left", va="center")
    ax.text(-0.14, 2.38, "正前方 0°", fontsize=FS_SMALL, ha="right", va="center")
    ax.add_patch(Arc((0, 0), 2.9, 2.9, theta1=90.0 - bearing_deg, theta2=90.0,
                     color=C_PURPLE, lw=1.6, zorder=4))
    ax.text(0.42, 1.66, r"$\theta=+30^\circ$", fontsize=FS_SMALL, color=C_PURPLE,
            ha="center", bbox=dict(fc="white", ec="none", alpha=1.0, pad=1.0), zorder=7)

    # Woodworth extra path: straight a*sin(theta) + creeping arc a*theta
    tan_pt = a * u_wf  # (-a cos theta, a sin theta)
    right_ear = np.array([a, 0.0])
    # Wavefront through right ear and wavefront through O & tangent point
    wf_r1 = right_ear - 0.35 * u_wf
    wf_r2 = right_ear + 2.15 * u_wf
    ax.plot([wf_r1[0], wf_r2[0]], [wf_r1[1], wf_r2[1]], color=C_ORANGE, ls=":", lw=1.2, zorder=3)
    ax.plot([0.0, tan_pt[0]], [0.0, tan_pt[1]], color=C_MAIN, ls=":", lw=1.0, zorder=3)
    # Foot of tangent ray on the right-ear wavefront
    p_wf_tan = tan_pt + (a * np.sin(theta_rad)) * u_src
    ax.plot([p_wf_tan[0], tan_pt[0]], [p_wf_tan[1], tan_pt[1]],
            color=C_ORANGE, lw=2.8, zorder=5)
    # 切点 T 及 OT ⊥ 切线的微小直角记号
    ax.scatter([tan_pt[0]], [tan_pt[1]], s=34, c=C_MAIN, zorder=7)
    s_ra = 0.14
    ra_pts = np.vstack([
        tan_pt - s_ra * u_wf,
        tan_pt - s_ra * u_wf + s_ra * u_src,
        tan_pt + s_ra * u_src,
    ])
    ax.plot(ra_pts[:, 0], ra_pts[:, 1], color=C_MAIN, lw=1.05, zorder=6)
    ax.text(tan_pt[0] - 0.18, tan_pt[1] + 0.08, r"$T$", fontsize=FS_LABEL,
            color=C_MAIN, ha="right", va="center", zorder=7)
    ax.annotate(r"$a\sin\theta$", xy=tuple(0.5 * (p_wf_tan + tan_pt)),
                xytext=(-1.98, 1.18), color=C_ORANGE, fontsize=FS_LABEL,
                ha="right", va="center",
                arrowprops=dict(arrowstyle="->", color=C_ORANGE, lw=1.2))
    # Creeping arc from tangent point to left ear (angle 180-bearing to 180 deg)
    ax.add_patch(Arc((0, 0), 2.02 * a, 2.02 * a,
                     theta1=180.0 - bearing_deg, theta2=180.0,
                     color=C_PURPLE, lw=3.2, zorder=6))
    ax.annotate(r"$a\theta$", xy=(-a * np.cos(0.5 * theta_rad), a * np.sin(0.5 * theta_rad)),
                xytext=(-1.98, 0.35), color=C_PURPLE, fontsize=FS_LABEL,
                ha="right", va="center",
                arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.2))

    # Compact right-side formula & sign-convention callout (uses open horizontal space)
    ax.text(2.85, 1.15,
            "Woodworth 几何路程差：\n"
            r"$\Delta r = a\sin\theta + a\theta$" + "\n"
            r"$\mathrm{ITD} = t_L - t_R = \frac{a}{c}(\theta + \sin\theta)$" + "\n"
            "右耳先到时为正；头影同时产生 ILD",
            fontsize=FS_SMALL, ha="left", va="top", color=C_MAIN,
            bbox=dict(fc="#FAF9F6", ec="#DDD8CE", boxstyle="round,pad=0.45", lw=1.0))

    ax.set_xlim(-3.2, 7.2)
    ax.set_ylim(-1.35, 3.05)
    ax.set_title("(a) 俯视图：刚性球绕射几何（Woodworth 路径分解）", fontsize=FS_TITLE)

    # (b) ITD curve vs incidence angle
    ax = fig.add_subplot(gs[1, 0])
    az = np.linspace(-90, 90, 400)
    a_head, c = 0.0875, 343
    itd = (a_head / c) * (np.deg2rad(az) + np.sin(np.deg2rad(az))) * 1e6
    free_itd = 2 * a_head / c * np.sin(np.deg2rad(az)) * 1e6
    ax.plot(az, itd, color=C_BLUE, lw=2.1, label="刚性球绕射近似（Woodworth）")
    ax.plot(az, free_itd, color=C_ORANGE, lw=2.0, ls="--", label="无遮挡双点（间距 17.5 cm）")
    ax.legend(loc="lower right", fontsize=FS_SMALL)
    ax.axhline(0, color=C_MAIN, lw=0.7)
    max_itd_us = float(itd[-1])
    ax.axhline(max_itd_us, color="gray", ls="--", lw=0.8)
    ax.annotate(f"最大值 ≈ {max_itd_us:.0f} μs（正侧面 90°）",
                xy=(90, max_itd_us), xytext=(-2, 548), fontsize=FS_SMALL,
                arrowprops=dict(arrowstyle="->", color="gray"))
    ax.annotate("正前方偏 1° ≈ 9 μs\n（a = 8.75 cm）", xy=(1, 9), xytext=(-72, 260),
                fontsize=FS_SMALL, arrowprops=dict(arrowstyle="->", color=C_RED), color=C_RED)
    ax.set_xticks([-90, -60, -30, 0, 30, 60, 90])
    ax.set_xlabel("声源方位角 θ (°)，正前方为 0°")
    ax.set_ylabel("到达时差 ITD (μs)")
    ax.set_title("(b) 刚性球绕射近似与自由场双点 ITD 随方位角变化", fontsize=FS_TITLE)
    ax.grid(ls=":", alpha=0.5)

    # (c) Visual log-frequency Duplex Theory band diagram (100 Hz - 16 kHz)
    ax = fig.add_subplot(gs[2, 0])
    ax.set_xscale("log")
    ax.set_xlim(100, 16000)
    ax.set_ylim(-0.55, 3.92)
    # Transition zone shading (1.2 - 1.6 kHz)
    ax.axvspan(1200, 1600, color="#DDD8CE", alpha=0.45, zorder=1)
    ax.axvline(1400, color=C_BLUE, ls="--", lw=1.2, alpha=0.8, zorder=2)
    ax.text(1400, 3.56, "过渡区 ≈ 1.4–1.5 kHz", ha="center", va="center",
            fontsize=FS_SMALL, color="#4A5058",
            bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.2), zorder=5)

    # Draw crisp horizontal cue bands: (y, solid_range, fade_ranges, color, inner_label)
    bands = [
        (3.0, (100, 1400), [(1400, 1700)], C_BLUE, "细结构相位差主导（< 1.4 kHz）"),
        (2.0, (1500, 16000), [(700, 1500)], C_RED, "头影声级差主导（> 1.5 kHz）"),
        (1.0, (1500, 16000), [(900, 1500)], C_GREEN, "高频调幅包络时差辅助"),
        (0.0, (5000, 12000), [(4000, 5000), (12000, 16000)], C_PURPLE, "5–12 kHz"),
    ]
    bar_h = 0.56
    for y, (s0, s1), fades, color, desc in bands:
        for f0, f1 in fades:
            ax.barh(y, f1 - f0, left=f0, height=bar_h, color=color, alpha=0.22,
                    edgecolor="none", zorder=2)
        ax.barh(y, s1 - s0, left=s0, height=bar_h, color=color, alpha=0.80,
                edgecolor=C_MAIN, lw=0.7, zorder=3)
        center_log = float(np.sqrt(s0 * s1))
        ax.text(center_log, y, desc, ha="center", va="center",
                color="white", fontsize=FS_SMALL, fontweight="bold", zorder=4)
    ax.text(3800, 0.0, "耳廓谱凹口\n（前后 / 仰角）", ha="right", va="center",
            color=C_PURPLE, fontsize=FS_SMALL,
            bbox=dict(fc="white", ec="none", alpha=1.0, pad=1.0), zorder=5)

    ax.set_yticks([0.0, 1.0, 2.0, 3.0])
    ax.set_yticklabels(["耳廓谱线索", "包络 ITD", "双耳声级差 ILD", "细结构 ITD"])
    ticks = [100, 200, 500, 1000, 1400, 2000, 5000, 10000, 16000]
    tick_labels = ["100", "200", "500", "1k", "1.4k", "2k", "5k", "10k", "16k"]
    ax.set_xticks(ticks)
    ax.set_xticklabels(tick_labels)
    ax.minorticks_off()
    ax.set_xlabel("频率 f (Hz，对数坐标)")
    ax.set_title("(c) 双工理论（Duplex Theory）与耳廓谱线索的有效频段分布", fontsize=FS_TITLE, pad=8)
    ax.grid(axis="x", ls=":", alpha=0.45)

    fig.suptitle("人类双耳定位线索：几何 ITD 与双工理论作用频段", fontsize=FS_SUP)
    save(fig, "fig01_binaural.png")


# ----------------------------------------------------------------------
# 图13 GCC-PHAT 在混响下的退化（说明性随机指数衰减尾模型）
# ----------------------------------------------------------------------
def gcc_reverb_trial(t60, drr_db, seed, fs=16000, signal_length=16000,
                     tau_true=9, frame=1024):
    """一次 GCC-PHAT 模拟：两通道独立随机尾均按 DRR 固定总能量。"""
    rng = np.random.default_rng(seed)
    white = np.random.default_rng(seed + 1000).standard_normal(signal_length)
    spectrum = np.fft.rfft(white)
    spectrum[np.fft.rfftfreq(signal_length, 1 / fs) > 6000] = 0
    source = np.fft.irfft(spectrum)
    source /= np.max(np.abs(source))
    rir1 = random_decay_rir(t60, fs, rng, drr_db=drr_db)
    rir2 = random_decay_rir(t60, fs, rng, drr_db=drr_db)
    x1 = fft_convolve_prefix(source, rir1, signal_length)
    x2 = fft_convolve_prefix(causal_delay(source, tau_true), rir2, signal_length)
    start = int(rng.integers(0, signal_length - frame - 1))
    s12 = (np.fft.rfft(x1[start:start + frame], 4096)
           * np.conj(np.fft.rfft(x2[start:start + frame], 4096)))
    gcc = np.fft.fftshift(np.fft.irfft(s12 / (np.abs(s12) + 1e-10)))
    lags = np.arange(-2048, 2048)
    keep = np.abs(lags) <= 64
    lags, gcc = lags[keep], gcc[keep]
    peak = int(lags[np.argmax(gcc)])
    return lags, gcc, gcc_peak_is_correct(peak, tau_true), gcc_peak_contrast(gcc)


def gcc_reverb_statistics(t60_values, drr_values, trials=150):
    """返回统计量与逐次结果；任何计算异常都中止，不静默删试次。

    同一 trial 的源在九条件共用；固定 T60 改 DRR 时还共用两条随机尾
    和截帧位置。改变 T60 会改变随机数消耗，不能称两条尾及截帧均配对。
    """
    if not isinstance(trials, (int, np.integer)) or trials < 1:
        raise ValueError("trials must be a positive integer")
    t60_values = np.asarray(t60_values, dtype=float)
    drr_values = np.asarray(drr_values, dtype=float)
    shape = (drr_values.size, t60_values.size)
    rate = np.empty(shape); low = np.empty(shape); high = np.empty(shape)
    median = np.empty(shape); q1 = np.empty(shape); q3 = np.empty(shape)
    success_count = np.empty(shape, dtype=int)
    trial_correct = np.empty((*shape, trials), dtype=bool)
    trial_contrasts = np.empty((*shape, trials))
    seeds = 2000 + np.arange(trials) * 17
    for i, drr_db in enumerate(drr_values):
        for j, t60 in enumerate(t60_values):
            results = [gcc_reverb_trial(t60, drr_db, int(seed))[2:]
                       for seed in seeds]
            successes = int(sum(item[0] for item in results))
            lo, hi = wilson_interval(successes, trials)
            contrasts = np.asarray([item[1] for item in results])
            success_count[i, j] = successes
            trial_correct[i, j] = [item[0] for item in results]
            trial_contrasts[i, j] = contrasts
            rate[i, j], low[i, j], high[i, j] = successes / trials, lo, hi
            median[i, j] = np.median(contrasts)
            q1[i, j], q3[i, j] = np.percentile(contrasts, [25, 75])
    return {"rate": rate, "low": low, "high": high,
            "median": median, "q1": q1, "q3": q3,
            "successes": success_count, "failures": trials - success_count,
            "exceptions": np.zeros(shape, dtype=int), "trials": int(trials),
            "trial_correct": trial_correct, "trial_contrasts": trial_contrasts,
            "seeds": seeds}


def fig_gcc_reverb():
    fs, tau_true = 16000, 9
    t60_values = np.asarray([0.1, 0.4, 0.8])
    drr_values = np.asarray([6.0, 0.0, -6.0])
    stats = gcc_reverb_statistics(t60_values, drr_values, trials=150)

    fig = plt.figure(figsize=(9.5, 8.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.12, 1.0])
    ax_top = fig.add_subplot(gs[0, :])
    ax_bl = fig.add_subplot(gs[1, 0])
    ax_br = fig.add_subplot(gs[1, 1])

    # (a) 上排跨列：固定 T60 = 0.4 s，突出高/低 DRR 下 GCC-PHAT 峰尖锐度反差
    drr_demo_specs = [
        (6.0, C_GREEN, "-", 2.0, "高 DRR (+6 dB)：直达声主导"),
        (0.0, C_BLUE, "--", 1.5, "中 DRR (0 dB)：直达与尾声相当"),
        (-6.0, C_RED, ":", 1.9, "低 DRR (−6 dB)：混响掩蔽真峰"),
    ]
    for drr_demo, color, linestyle, lw, lbl in drr_demo_specs:
        lags, gcc, _, _ = gcc_reverb_trial(0.4, drr_demo, seed=7)
        gcc = gcc / np.max(np.abs(gcc))
        ax_top.plot(lags / fs * 1000, gcc, color=color, ls=linestyle, lw=lw, label=lbl)
    true_ms = -tau_true / fs * 1000
    ax_top.axvline(true_ms, color=C_MAIN, ls="--", lw=1.2, alpha=0.85, label="直达声真峰 (−0.56 ms)")
    ax_top.annotate(
        "高 DRR：主峰尖锐突出\n背景噪底低平",
        xy=(true_ms, 0.96), xytext=(-3.25, 0.72),
        ha="left", va="center", fontsize=FS_SMALL, color=C_GREEN,
        bbox=dict(fc=TINT_GREEN, ec=C_GREEN, lw=0.9, boxstyle="round,pad=0.28"),
        arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.2, connectionstyle="arc3,rad=-0.12"),
    )
    ax_top.annotate(
        "低 DRR：多径伪峰大幅抬高\n易与真峰竞争",
        xy=(0.12, 0.58), xytext=(1.75, 0.80),
        ha="center", va="center", fontsize=FS_SMALL, color=C_RED,
        bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.9, boxstyle="round,pad=0.28"),
        arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.2, connectionstyle="arc3,rad=0.14"),
    )
    ax_top.set(xlabel="时延 (ms)", ylabel="归一化 GCC-PHAT", xlim=(-4.0, 4.0), ylim=(-0.90, 1.20))
    ax_top.set_title("(a) 固定 $T_{60}=0.4$ s 单帧对比：高 DRR 峰尖锐 vs 低 DRR 伪峰淹没", fontsize=FS_TITLE)
    ax_top.legend(loc="lower right", ncol=2, fontsize=FS_SMALL, framealpha=0.95)
    ax_top.grid(ls=":", alpha=0.5)

    # (b) 下左：150 次定位正确率与 95% Wilson 区间
    styles = [(C_GREEN, "o", "-"), (C_BLUE, "s", "--"), (C_RED, "^", ":")]
    for i, (drr_db, (color, marker, linestyle)) in enumerate(zip(drr_values, styles)):
        y = 100 * stats["rate"][i]
        drr_lbl = "DRR = 0 dB" if drr_db == 0 else f"DRR = {drr_db:+.0f} dB"
        ax_bl.errorbar(t60_values, y,
                       yerr=[y - 100 * stats["low"][i], 100 * stats["high"][i] - y],
                       color=color, marker=marker, ls=linestyle, lw=1.8, capsize=3.5,
                       label=drr_lbl)
    ax_bl.set(xlim=(0.04, 0.86), ylim=(0, 108), xticks=t60_values,
              xlabel="$T_{60}$ (s)", ylabel="真峰 ±1 点正确率 (%)")
    ax_bl.set_title("(b) 150 次试验定位正确率（95% Wilson 区间）", fontsize=FS_TITLE)
    ax_bl.text(0.45, 58, "固定 DRR 时：\n更长 $T_{60}$ 将尾能\n摊薄至 64 ms 窗外",
               ha="center", va="center", fontsize=FS_SMALL, color=INK,
               bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, boxstyle="round,pad=0.28", lw=0.9))
    ax_bl.legend(loc="lower right", fontsize=FS_SMALL, framealpha=0.95)
    ax_bl.grid(ls=":", alpha=0.5)

    # (c) 下右：峰对比度中位数与四分位区间
    for i, (drr_db, (color, marker, linestyle)) in enumerate(zip(drr_values, styles)):
        drr_lbl = "DRR = 0 dB" if drr_db == 0 else f"DRR = {drr_db:+.0f} dB"
        ax_br.plot(t60_values, stats["median"][i], color=color, marker=marker,
                   ls=linestyle, lw=1.8, label=drr_lbl)
        ax_br.fill_between(t60_values, stats["q1"][i], stats["q3"][i],
                           color=color, alpha=0.14)
    ax_br.set(xlim=(0.04, 0.86), ylim=(2, 56), xticks=t60_values,
              xlabel="$T_{60}$ (s)", ylabel="主峰 / |GCC| 背景中位数")
    ax_br.set_title("(c) 峰对比度中位数与四分位带", fontsize=FS_TITLE)
    ax_br.legend(loc="upper left", ncol=2, fontsize=FS_SMALL, framealpha=0.95,
                 columnspacing=0.9, handlelength=2.0)
    ax_br.grid(ls=":", alpha=0.5)

    fig.suptitle("GCC-PHAT 两因素混响实验：直达混响比 DRR 与混响时长 $T_{60}$",
                 fontsize=FS_SUP, y=0.97)
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.08, top=0.89,
                        hspace=0.40, wspace=0.25)
    fig._panel_vertical_gap = ax_top.get_position().y0 - max(
        ax_bl.get_position().y1, ax_br.get_position().y1)
    write_gcc_reverb_report(stats, OUT.parent / "codes/chapters/ch04/reports/figure13_gcc_reverb.json")
    save(fig, "fig13_gcc_reverb.png")
    return stats


def write_gcc_reverb_report(stats, output):
    """保存与图13同一次计算的逐次值；仅显式生成时写入。"""
    report = {
        "schema_version": 1,
        "generator": "scripts/make_figures.py::gcc_reverb_statistics",
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "environment": {"python": platform.python_version(), "numpy": np.__version__},
        "configuration": {"sample_rate_hz": 16000, "signal_samples": 16000,
            "frame_samples": 1024, "direct_delay_samples": 9, "true_gcc_lag_samples": -9,
            "fft_samples": 4096, "search_lag_samples": [-64, 64],
            "source_lowpass_hz": 6000, "phat_additive_epsilon": 1e-10,
            "row_drr_db": [6.0, 0.0, -6.0], "column_t60_s": [0.1, 0.4, 0.8],
            "success_tolerance_samples": 1, "wilson_z": 1.96,
            "percentile_method": "numpy default linear", "additive_noise": False,
            "source_peak_normalized": True, "frame_window": "rectangular",
            "frame_start_min": 0, "frame_start_max_inclusive": 14974,
            "tail_duration_factor": 1.1, "amplitude_decay_coefficient": 6.91,
            "contrast_definition": "max(g)/(median(abs(g))+1e-12)"},
        "randomness": "Each seed uses source seed+1000 shared across conditions. At fixed T60, DRR conditions share both random tails and frame start. Changing T60 changes RNG consumption; second tail and frame start are not paired.",
        "model": "Finite 1 s zero-start source; causal full convolution then prefix crop; independent exponential random tails with direct energy 1 and prescribed total tail energy. Not a measured room or a controlled isolation of tail duration.",
        "exception_policy": "Any computation exception aborts generation; no trial is omitted.",
        "statistics": {key: value.tolist() if isinstance(value, np.ndarray) else value
                       for key, value in stats.items()},
    }
    Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")


# ----------------------------------------------------------------------
# 图4 时延 = 相位旋转：复数表示的几何直觉
# ----------------------------------------------------------------------
def fig_delay_phase():
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 9.8))
    sound_speed = 343.0
    spacing = 0.04
    tau = spacing / sound_speed  # 4 cm 端射入射的最大麦间时延
    # (a) 时域：正弦延迟
    ax = axes[0]
    f0 = 1000.0
    t = np.linspace(0, 2.2e-3, 800)
    ax.plot(t * 1e3, np.sin(2 * np.pi * f0 * t), color=C_BLUE, lw=2, label="原始信号 s(t)")
    ax.plot(t * 1e3, np.sin(2 * np.pi * f0 * (t - tau)), color=C_RED, lw=2, ls="--",
            label="延迟 τ 后 s(t−τ)")
    arrow_start = 0.625  # ms；原正弦的下降沿−1/√2，与延迟后的同相位点相连
    ax.annotate("", xy=(arrow_start + tau * 1e3, -0.707), xytext=(arrow_start, -0.707),
                arrowprops=dict(arrowstyle="->", color="k", lw=1.5))
    ax.text(arrow_start + tau * 500, -1.36, "τ≈0.117 ms", fontsize=11, ha="center",
            bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.0))
    ax.set_xlabel("时间 (ms)"); ax.set_ylabel("幅度")
    ax.set_title("(a) 1 kHz 正弦：同相位点向右平移", fontsize=11)
    ax.legend(fontsize=FS_SMALL, loc="upper right", ncol=2); ax.grid(ls=":", alpha=0.5)
    ax.set_ylim(-1.62, 1.72)
    # (b) 复平面：相位旋转
    ax = axes[1]
    ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0, 0), 1, fill=False, ec="gray", lw=1.2))
    ax.axhline(0, color="gray", lw=0.6); ax.axvline(0, color="gray", lw=0.6)
    ax.text(2.12, -0.08, "Re", fontsize=FS_LABEL, color="0.35", ha="right", va="top")
    ax.text(0.08, 1.42, "Im", fontsize=FS_LABEL, color="0.35", ha="left", va="top")
    ax.annotate("", xy=(1, 0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=C_BLUE, lw=2.5, mutation_scale=18))
    ang = -2 * np.pi * f0 * tau
    ax.annotate("", xy=(np.cos(ang), np.sin(ang)), xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=2.5, mutation_scale=18))
    angle_deg = np.rad2deg(ang)
    arc = matplotlib.patches.Arc((0, 0), 1.2, 1.2, theta1=angle_deg, theta2=0, color="k", lw=1.2)
    ax.add_patch(arc)
    ax.annotate("", xy=(0.45, -0.40), xytext=(0.58, -0.15),
                arrowprops=dict(arrowstyle="->", color="k", lw=1.3))
    ax.text(1.06, 0.12, "归一化参考 1", fontsize=FS_LABEL, color=C_BLUE)
    ax.text(0.18, -1.26, r"相对相位因子 $e^{-\mathrm{j}2\pi f\tau}$", fontsize=FS_LABEL,
            color=C_RED, ha="left")
    ax.text(1.12, -0.56, "2πfτ≈42°", fontsize=11, style="italic", ha="left", va="center")
    ax.text(-1.14, 0.90, "延迟 τ 等价于复平面上\n顺时针旋转 2πfτ", fontsize=FS_LABEL,
            color=C_MAIN, ha="right", va="top",
            bbox=dict(fc="white", ec="#DDD8CE", alpha=0.94, pad=2.0))
    ax.set_xlim(-2.90, 2.22); ax.set_ylim(-1.58, 1.52)
    ax.set_title("(b) 频域看延迟：复数相位转过一个角度", fontsize=11)
    # (c) 相位-频率直线
    ax = axes[2]
    f = np.linspace(0, 8000, 400)
    phase = -2 * np.pi * f * tau
    ax.plot(f / 1000, np.rad2deg(phase), color=C_BLUE, lw=2)
    for fk in [1000, 2000, 3000, 4000]:
        ax.plot(fk / 1000, np.rad2deg(-2 * np.pi * fk * tau), "o", color=C_RED, ms=6)
    ax.annotate("1 kHz → −42°\n2 kHz → −84°\n斜率：−360000τ（τ 单位 s）≈ −41.98 °/kHz",
                xy=(2.0, np.rad2deg(-2 * np.pi * 2000 * tau)),
                xytext=(4.15, -30), fontsize=FS_SMALL, ha="left", va="top",
                bbox=dict(fc="white", ec="#DDD8CE", alpha=0.94, pad=2.0),
                arrowprops=dict(arrowstyle="->", color="k", lw=1.1))
    ax.set_xlabel("频率 (kHz)"); ax.set_ylabel("相位 (°)")
    ax.set_title("(c) 同一延迟在不同频率：相位-频率是直线", fontsize=11)
    ax.grid(ls=":", alpha=0.5)
    fig.suptitle("时延为什么变成 $e^{-\\mathrm{j}2\\pi f\\tau}$：几何直觉\n"
                 "（4 cm 麦距；端射方向达到最大麦间时延 τ=d/c≈0.117 ms）", fontsize=12.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93), h_pad=2.0)
    save(fig, "fig04_delay_phase.png")


# ----------------------------------------------------------------------
# 图7 波束图解剖 + 栅瓣演示
# ----------------------------------------------------------------------
def fig_beampattern_anatomy():
    M = 8
    th = np.linspace(-90, 90, 3601)
    tr = np.deg2rad(th)
    m = np.arange(M) - (M - 1) / 2

    def pattern(d_over_lam, steer_deg):
        a0 = ula_steering(d_over_lam * m, steer_deg)[:, 0]
        w = a0 / M
        A = ula_steering(d_over_lam * m, th)
        B = np.abs(w.conj() @ A)
        return 20 * np.log10(np.maximum(B / B.max(), 1e-5))

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.5))
    # (a) 解剖图
    ax = axes[0]
    Bdb = pattern(0.5, 30)
    ax.plot(th, Bdb, color=C_BLUE, lw=1.8)
    half_power_db = 10 * np.log10(0.5)
    ax.axhline(half_power_db, color="gray", ls="--", lw=1)
    main_lobe = np.abs(np.sin(tr) - np.sin(np.deg2rad(30))) <= 2 / M
    right_sidelobe = ~main_lobe & (th > 30)
    sidelobe_index = np.argmax(np.where(right_sidelobe, Bdb, -np.inf))
    sidelobe_db = float(Bdb[sidelobe_index])
    ax.axhline(sidelobe_db, color=C_ORANGE, ls="--", lw=1)
    ax.set_ylim(-55, 16); ax.set_xlim(-90, 90)
    # HPBW 实测
    i0 = np.argmax(Bdb)
    left = np.where(Bdb[:i0] < half_power_db)[0][-1]
    right = i0 + np.where(Bdb[i0:] < half_power_db)[0][0]
    left_angle = np.interp(half_power_db, Bdb[left:left+2], th[left:left+2])
    right_angle = np.interp(half_power_db, Bdb[right-1:right+1][::-1], th[right-1:right+1][::-1])
    ax.annotate("", xy=(right_angle, half_power_db), xytext=(left_angle, half_power_db),
                arrowprops=dict(arrowstyle="<->", color=C_RED, lw=1.5))
    ax.text(0.03, 0.96, f"HPBW ≈ {right_angle-left_angle:.1f}°\n两侧 −3.01 dB 交点间角宽",
            transform=ax.transAxes, ha="left", va="top", fontsize=FS_LABEL, color=C_RED,
            bbox=dict(fc="white", ec=C_RED, lw=0.7, alpha=0.92, boxstyle="round,pad=0.25"))
    ax.annotate("30° 主瓣", xy=(30, 0), xytext=(20, 10.5), ha="center", fontsize=FS_LABEL,
                arrowprops=dict(arrowstyle="->", color="k"))
    ax.annotate(f"最高旁瓣 (SLL)\n≈ {sidelobe_db:.1f} dB",
                xy=(th[sidelobe_index], sidelobe_db), xytext=(89, 2.2), fontsize=FS_SMALL,
                ha="right", va="top", color=C_ORANGE,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.92),
                arrowprops=dict(arrowstyle="->", color=C_ORANGE))
    ax.annotate("旁瓣", xy=(-32, -17), xytext=(-82, -7), fontsize=FS_LABEL,
                arrowprops=dict(arrowstyle="->", color="gray"))
    first_left_null = np.rad2deg(np.arcsin(np.sin(np.deg2rad(30)) - 2 / M))
    ax.annotate("零点（相消干涉处）", xy=(first_left_null, -40), xytext=(5, -53.2),
                fontsize=FS_SMALL, ha="center", va="bottom", zorder=10,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=1.0),
                arrowprops=dict(arrowstyle="->", color="k", zorder=10))
    ax.set_xlabel("方向 (°)"); ax.set_ylabel("增益 (dB)")
    ax.set_title("(a) 波束图解剖：8 麦线阵、间距 λ/2、指向 30°", fontsize=11)
    ax.grid(ls=":", alpha=0.4)
    # (b) 栅瓣
    ax = axes[1]
    ax.plot(th, pattern(0.5, 60), color=C_BLUE, lw=1.8, ls="--", label="d = λ/2（指向 60°）")
    ax.plot(th, pattern(1.0, 60), color=C_RED, lw=2.3, label="d = λ（超半波长）")
    ax.plot([-7.7, -7.7], [-43, 2.0], color="gray", ls=":", lw=1.2, alpha=0.85, zorder=1)
    ax.set_ylim(-55, 16); ax.set_xlim(-90, 90)
    ax.text(0.03, 0.96, "栅瓣条件：sinθ = sin60° − λ/d", transform=ax.transAxes,
            fontsize=FS_LABEL, color=C_RED, va="top", ha="left", zorder=6,
            bbox=dict(fc="white", ec="0.7", alpha=0.95, boxstyle="round,pad=0.28"))
    ax.annotate("主瓣 60°", xy=(60, 0), xytext=(44, 9.5), fontsize=FS_LABEL,
                arrowprops=dict(arrowstyle="->", color="k"))
    ax.annotate("−7.7° 栅瓣 (0 dB)\n干扰当目标放大\n→ 空间混叠", xy=(-7.7, 0), xytext=(-86, 4.5),
                fontsize=FS_SMALL, color=C_RED, va="top",
                bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.85, alpha=0.96, boxstyle="round,pad=0.25"),
                arrowprops=dict(arrowstyle="-|>", color=C_RED, lw=1.2))
    ax.set_xlabel("方向 (°)"); ax.set_ylabel("增益 (dB)")
    ax.legend(fontsize=FS_SMALL, loc="lower left", ncol=1, framealpha=0.95)
    ax.set_title("(b) 指向 60°：一波长间距时出现栅瓣", fontsize=11)
    ax.grid(ls=":", alpha=0.4)
    fig.suptitle("波束图解剖：主瓣、半功率宽度、旁瓣、零点与栅瓣危害", fontsize=13)
    fig.tight_layout()
    save(fig, "fig07_beampattern_anatomy.png")


# ----------------------------------------------------------------------
# 图2 时延的几何来源与角度约定：Δτ = d·sinθ/c
# ----------------------------------------------------------------------
def fig_dsin_geometry():
    d = 4.0                    # 麦距 4 cm（图面单位即 cm）
    theta = np.deg2rad(40)     # 示意入射角（自正横起算）
    u = np.array([np.sin(theta), np.cos(theta)])     # 指向声源的单位向量
    w = np.array([-np.cos(theta), np.sin(theta)])    # 波前方向（⊥ u）
    mic1 = np.array([0.0, 0.0]); mic2 = np.array([d, 0.0])
    cen = (mic1 + mic2) / 2
    ds = d * np.sin(theta)                            # 路程差 d·sinθ
    P = mic2 - ds * u                                 # 直角三角形顶点（垂足）

    fig = plt.figure(figsize=(9.5, 8.0))
    gs = fig.add_gridspec(2, 3, width_ratios=[2.1, 1.0, 1.0], wspace=0.12, hspace=0.35)
    ax = fig.add_subplot(gs[:, :2])
    ax.set_aspect("equal"); ax.axis("off")
    # 波前（平行斜线，等间隔；间距取 d·sinθ，使相邻波前分别经过两麦）
    for k in range(3):
        c0 = k * ds * u
        half_w = 3.1 if k == 2 else 4.0
        p1, p2 = c0 - half_w * w, c0 + half_w * w
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=C_BLUE,
                alpha=0.85 if k == 0 else 0.4, lw=1.6, zorder=2)
    ax.text(5.75, 1.55, "波前（等相位面，平行等距）", fontsize=FS_SMALL, color=C_BLUE,
            ha="left", va="center")
    # 传播方向箭头（三条平行射线，避开红线与左上角说明框）
    for off in (-2.55, -0.45, 1.20):
        base = 7.1 * u + off * w
        ax.add_patch(FancyArrowPatch(base, base - 1.4 * u, arrowstyle="-|>",
                                     mutation_scale=15, color=C_ORANGE, lw=1.6, zorder=3))
    ax.text(6.65, 4.35, "平面波传播方向", fontsize=FS_SMALL,
            color=C_ORANGE, ha="left", va="center",
            bbox=dict(fc="white", ec="none", alpha=0.90, pad=1.0))
    # 正横方向虚线（自两麦连线中点起向上延伸，不穿过下方 d = 4 cm 文字）
    ax.plot([cen[0], cen[0]], [0.0, 6.8], color="gray", ls="--", lw=1.2, zorder=2)
    ax.annotate("正横方向 (broadside，θ=0°)", xy=(cen[0], 5.28), xytext=(-0.45, 5.28),
                fontsize=FS_SMALL, color="gray", ha="right", va="center",
                bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.0),
                arrowprops=dict(arrowstyle="->", color="gray", lw=0.9))
    # 声源射线（过阵列中心）
    ax.plot([cen[0], cen[0] + 8.4 * u[0]], [cen[1], cen[1] + 8.4 * u[1]],
            color=C_RED, lw=1.6, ls="-", zorder=3)
    ax.text(*(cen + 8.55 * u), "远场声源方向", fontsize=FS_LABEL, color=C_RED, ha="left", va="center")
    # 角度弧：正横 → 声源射线（θ 自正横起算）
    arc = matplotlib.patches.Arc(cen, 3.4, 3.4, theta1=90 - np.rad2deg(theta), theta2=90,
                                 color="k", lw=1.3)
    ax.add_patch(arc)
    ax.text(*(cen + 2.2 * np.array([np.sin(theta / 2), np.cos(theta / 2)]) + [0.12, 0.05]),
            "θ", fontsize=FS_SUP, style="italic")
    # 两个麦克风
    ax.scatter(*zip(mic1, mic2), s=200, c=C_BLUE, zorder=6, edgecolors="k")
    ax.annotate("麦1", xy=mic1, xytext=(-0.55, -0.55), fontsize=FS_LABEL, ha="right")
    ax.annotate("麦2", xy=mic2, xytext=(4.3, 0.3), fontsize=FS_LABEL, ha="left")
    ax.annotate("", xy=(4, -0.45), xytext=(0, -0.45), arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(2.00, -0.15, "d = 4 cm", ha="center", va="bottom", fontsize=FS_LABEL,
            bbox=dict(fc="white", ec="none", alpha=0.95, pad=0.8))
    # 直角三角形：麦1—垂足P 虚线，麦2—P 红色实线 = 路程差
    ax.plot([mic1[0], P[0]], [mic1[1], P[1]], color="gray", ls="--", lw=1.3, zorder=4)
    ax.plot([mic2[0], P[0]], [mic2[1], P[1]], color=C_RED, lw=2.4, zorder=5)
    ax.text(*((mic2 + P) / 2 + [0.5, -0.05]), "路程差\nd·sinθ", fontsize=FS_LABEL,
            color=C_RED, ha="left", va="center")
    # 直角符号
    s1, s2 = 0.42 * u, 0.42 * (mic1 - P) / np.linalg.norm(mic1 - P)
    sq = np.array([P, P + s1, P + s1 + s2, P + s2])
    ax.plot(sq[:, 0], sq[:, 1], color="k", lw=1.1, zorder=5)
    # 结论（左上角空白区）
    ax.text(-4.45, 8.45, "麦1在 x=0，麦2在 +x；正角波前先到麦2：\nτ₁₂=t₁−t₂=d·sinθ/c > 0，τ₂₁=−τ₁₂",
            fontsize=FS_LABEL, color=C_MAIN, ha="left", va="top",
            bbox=dict(fc="#FAF5ED", ec=C_ORANGE, lw=1, boxstyle="round,pad=0.4"))
    ax.set_xlim(-4.6, 10.6); ax.set_ylim(-3.2, 8.75)
    ax.set_title("(a) 斜入射平面波：时延来自路程差 d·sinθ", fontsize=FS_TITLE)

    def inset(pos, title, mode):
        a = fig.add_subplot(pos)
        a.set_aspect("equal"); a.axis("off")
        m1, m2 = np.array([0.0, 0.0]), np.array([1.6, 0.0])
        a.scatter(*zip(m1, m2), s=140, c=C_BLUE, zorder=6, edgecolors="k")
        if mode == "broadside":   # θ=0：波前平行于两麦连线，同时到达
            for y in (1.1, 2.0, 2.9):
                a.plot([-0.9, 2.5], [y, y], color=C_BLUE, alpha=0.5, lw=1.5)
            a.add_patch(FancyArrowPatch((0.8, 3.2), (0.8, 2.2), arrowstyle="-|>",
                                        mutation_scale=13, color=C_ORANGE, lw=1.5))
            a.plot([-0.9, 2.5], [0.0, 0.0], color=C_GREEN, lw=2.2, zorder=4)
            a.text(0.8, -0.60, "波前同时压到两麦", fontsize=FS_TINY, color=C_GREEN, ha="center")
            a.set_xlim(-1.1, 2.7); a.set_ylim(-1.0, 3.4)
        else:                     # θ=90：波前垂直于连线，先后到达，Δτ 最大
            for x in (2.2, 3.0, 3.8):
                a.plot([x, x], [-1.3, 1.3], color=C_BLUE, alpha=0.5, lw=1.5)
            a.add_patch(FancyArrowPatch((4.3, 0.0), (3.15, 0.0), arrowstyle="-|>",
                                        mutation_scale=13, color=C_ORANGE, lw=1.5))
            a.annotate("", xy=(1.6, -0.55), xytext=(0, -0.55),
                       arrowprops=dict(arrowstyle="<->", color=C_RED, lw=1.2))
            a.text(0.8, -0.95, "d", fontsize=FS_SMALL, color=C_RED, ha="center")
            a.set_xlim(-0.6, 4.55); a.set_ylim(-1.5, 1.7)
        a.set_title(title, fontsize=FS_SMALL + 0.5)

    inset(gs[0, 2], "(b) 正横 θ=0°：同时到达，τ₁₂=0", "broadside")
    inset(gs[1, 2], "(c) 正端射 θ=90°：τ₁₂=d/c", "endfire")
    fig.suptitle("时延的几何来源与角度约定（示意）", fontsize=FS_SUP)
    # GridSpec 中再创建子 Axes，tight_layout 会警告；手工留出标题和间距。
    fig.subplots_adjust(left=0.04, right=0.98, bottom=0.07, top=0.88,
                        wspace=0.38, hspace=0.34)
    save(fig, "fig02_dsin_geometry.png")


# ----------------------------------------------------------------------
# 图19 AEC 信号处理链：经典结构 vs 混合式结构（示意）
# ----------------------------------------------------------------------
def fig_aec_pipeline():
    """双泳道 AEC 系统结构图：彻底消除悬空短箭头，用连续路由清晰标明物理信号与控制流。"""
    fig = plt.figure(figsize=(9.5, 10.6), layout="constrained")
    grid = fig.add_gridspec(2, 1, height_ratios=(1.18, 1.06))

    def setup(axis, title, ylim=(0, 8.6)):
        axis.axis("off")
        axis.set_xlim(0, 14.6)
        axis.set_ylim(*ylim)
        axis.set_title(title, loc="left", fontsize=FS_TITLE, pad=6)

    def box(axis, x, y, w, h, label, fill=TINT_BLUE, ec=C_MAIN):
        axis.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
            fc=fill, ec=ec, lw=1.15, zorder=4))
        axis.text(x + w / 2, y + h / 2, label,
                  ha="center", va="center", fontsize=FS_SMALL, color=INK, zorder=5)

    def wire(axis, pts, color=C_BLUE, style="-", lw=1.5):
        if len(pts) > 2:
            xs, ys = zip(*pts[:-1])
            axis.plot(xs, ys, color=color, lw=lw, ls=style, zorder=2,
                      solid_joinstyle="round")
        axis.add_patch(FancyArrowPatch(
            pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=13,
            color=color, lw=lw, ls=style, shrinkA=0, shrinkB=2, zorder=3))

    # ==================== (a) 双泳道：物理声学层 vs 数字算法层 ====================
    ax = fig.add_subplot(grid[0])
    setup(ax, "(a) 经典线性 AEC 闭环：物理声学泳道与数字估计泳道", ylim=(-0.3, 8.6))

    # 泳道背景带
    ax.add_patch(FancyBboxPatch(
        (0.08, 5.72), 14.44, 2.68, boxstyle="round,pad=0.04,rounding_size=0.18",
        fc=TINT_AMBER, ec=BORDER, lw=0.95, alpha=0.52, zorder=0))
    ax.text(0.28, 8.20, "物理声学泳道（不可见真值路径）", ha="left", va="top",
            fontsize=FS_SMALL, color=C_ORANGE, fontweight="semibold", zorder=2)

    ax.add_patch(FancyBboxPatch(
        (0.08, 0.35), 14.44, 4.92, boxstyle="round,pad=0.04,rounding_size=0.18",
        fc=TINT_BLUE, ec=BORDER, lw=0.95, alpha=0.45, zorder=0))
    ax.text(2.60, 5.14, "数字算法泳道（对齐、预测、相减与双讲门控）", ha="left", va="top",
            fontsize=FS_SMALL, color=C_BLUE, fontweight="semibold", zorder=2)

    # 顶泳道：x -> h -> Σ(+ s+v) -> d
    box(ax, 0.30, 6.22, 2.35, 1.08, "播放参考 $x[n]$\n已知数字取点", TINT_AMBER, C_ORANGE)
    box(ax, 3.35, 6.22, 4.15, 1.08, "真实声学路径 $h[n]$\n器件响应 + 房间反射", AXES_BG, C_MAIN)
    ax.add_patch(Circle((8.95, 6.76), 0.34, fc=AXES_BG, ec=C_MAIN, lw=1.2, zorder=4))
    ax.text(8.95, 6.76, "Σ", ha="center", va="center", fontsize=FS_LABEL, zorder=5)
    box(ax, 10.25, 6.22, 3.95, 1.08, "麦克风拾音 $d[n]$\n$= y + s + v$", TINT_RED, C_RED)
    wire(ax, [(2.65, 6.76), (3.35, 6.76)], C_BLUE)
    wire(ax, [(7.50, 6.76), (8.61, 6.76)], C_BLUE)
    ax.text(8.05, 7.00, "回声 $y$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    wire(ax, [(8.95, 8.05), (8.95, 7.10)], C_GREEN)
    ax.text(9.18, 7.72, "近端 $s +$ 噪声 $v$", ha="left", va="center", fontsize=FS_SMALL, color=C_GREEN)
    wire(ax, [(9.29, 6.76), (10.25, 6.76)], C_RED)

    # 底泳道上排：时差对齐 -> 线性预测 -> Σ -> 线性残差 e
    box(ax, 0.30, 3.40, 2.55, 1.12, "时差估计与对齐\n输出对齐参考 $x_a$", TINT_BLUE, C_BLUE)
    box(ax, 3.95, 3.40, 3.25, 1.12, "线性回声预测\n" + r"$\hat{y}=\hat{w}*x_a$", TINT_BLUE, C_BLUE)
    ax.add_patch(Circle((8.95, 3.96), 0.34, fc=AXES_BG, ec=C_MAIN, lw=1.2, zorder=4))
    ax.text(8.95, 3.96, "Σ", ha="center", va="center", fontsize=FS_LABEL, zorder=5)
    box(ax, 10.25, 3.40, 3.95, 1.12, "线性残差 $e = d - \\hat{y}$\n送后续抑制与识别", TINT_GREEN, C_GREEN)

    # 连续连接线：x -> 时差对齐；d -> 时差对齐 & 相减器 & DTD
    wire(ax, [(1.10, 6.22), (1.10, 4.52)], C_BLUE)
    wire(ax, [(11.80, 6.22), (11.80, 5.56), (2.25, 5.56), (2.25, 4.52)], C_RED)
    wire(ax, [(11.80, 5.56), (8.95, 5.56), (8.95, 4.30)], C_RED)
    ax.text(10.45, 5.66, "麦克风观测 $d[n]$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_RED)
    ax.text(9.20, 4.46, "+", ha="left", va="center", fontsize=FS_SMALL, color=C_RED)
    ax.text(8.38, 4.22, "−", ha="center", va="center", fontsize=FS_LABEL, color=C_BLUE)

    wire(ax, [(2.85, 3.96), (3.95, 3.96)], C_BLUE)
    ax.text(3.40, 4.18, "$x_a$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    wire(ax, [(7.20, 3.96), (8.61, 3.96)], C_BLUE)
    ax.text(7.90, 4.18, "$\\hat{y}$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    wire(ax, [(9.29, 3.96), (10.25, 3.96)], C_GREEN)

    # 底泳道下排：自适应更新 + 双讲冻结控制
    box(ax, 3.95, 0.90, 3.25, 1.08, "自适应滤波器更新\n按 $x_a$ 与残差 $e$ 调权", TINT_PURPLE, C_PURPLE)
    box(ax, 9.25, 0.90, 3.85, 1.08, "双讲检测与步长门控\n比对 $x_a$、$d$、$e$", TINT_AMBER, C_ORANGE)

    # x_a 下分一路至更新与 DTD（无悬空短箭头）
    wire(ax, [(3.35, 3.96), (3.35, 1.44), (3.95, 1.44)], C_BLUE)
    wire(ax, [(3.35, 1.44), (3.35, 0.52), (10.30, 0.52), (10.30, 0.90)], C_BLUE)
    ax.text(6.85, 0.52, "对齐参考 $x_a$", ha="center", va="center", fontsize=FS_SMALL, color=C_BLUE,
            bbox=dict(fc=TINT_BLUE, ec="none", pad=1.2), zorder=5)
    # d 经右通道直连 DTD
    wire(ax, [(11.80, 5.56), (14.32, 5.56), (14.32, 1.44), (13.10, 1.44)], C_RED)
    # e 下分一路至 DTD 与更新
    wire(ax, [(12.20, 3.40), (12.20, 2.55), (11.55, 2.55), (11.55, 1.98)], C_GREEN)
    wire(ax, [(12.20, 2.55), (6.30, 2.55), (6.30, 1.98)], C_GREEN)
    ax.text(9.60, 2.66, "残差反馈 $e[n]$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_GREEN)
    # 更新 -> 预测权重；DTD -> 更新冻结
    wire(ax, [(5.10, 1.98), (5.10, 3.40)], C_PURPLE)
    ax.text(4.92, 2.74, "新权重 $\\hat{w}$", ha="right", va="center", fontsize=FS_SMALL, color=C_PURPLE)
    wire(ax, [(9.25, 1.44), (7.20, 1.44)], C_ORANGE, "--")
    ax.text(8.22, 1.62, "双讲冻结", ha="center", va="bottom", fontsize=FS_SMALL, color=C_ORANGE)

    ax.text(7.30, -0.02, "所有信号线均为完整闭环路由；$\\hat{w}$ 估计对齐后的等效路径，避免把传输延时浪费在滤波器抽头内。",
            ha="center", va="center", fontsize=FS_SMALL, color=MUTED)

    # ==================== (b) 混合式 AEC 流程 ====================
    ax = fig.add_subplot(grid[1])
    setup(ax, "(b) 混合式 AEC 架构：线性前级抵消 + 学习型残余抑制", ylim=(-0.65, 6.25))

    ax.add_patch(FancyBboxPatch(
        (0.08, 0.88), 14.44, 5.15, boxstyle="round,pad=0.04,rounding_size=0.18",
        fc=TINT_GREEN, ec=BORDER, lw=0.95, alpha=0.32, zorder=0))

    box(ax, 0.30, 4.65, 2.40, 1.05, "麦克风拾音 $d$", TINT_RED, C_RED)
    box(ax, 3.55, 4.65, 2.75, 1.05, "线性 AEC 前级\nPBFDAF / FDKF", TINT_BLUE, C_BLUE)
    box(ax, 7.25, 4.65, 3.15, 1.05, "学习型残余抑制\n消除非线性与残尾", TINT_AMBER, C_ORANGE)
    box(ax, 11.30, 4.65, 2.95, 1.05, "最终增强输出\n独立评估近端保真", TINT_GREEN, C_GREEN)
    wire(ax, [(2.70, 5.18), (3.55, 5.18)], C_RED)
    wire(ax, [(6.30, 5.18), (7.25, 5.18)], C_GREEN)
    ax.text(6.78, 5.38, "残差 $e$", ha="center", va="bottom", fontsize=FS_SMALL, color=C_GREEN)
    wire(ax, [(10.40, 5.18), (11.30, 5.18)], C_GREEN)

    box(ax, 0.30, 2.20, 2.40, 1.05, "播放参考 $x$", TINT_AMBER, C_ORANGE)
    box(ax, 3.55, 2.20, 2.75, 1.05, "时差估计与对齐\n输出 $x_a$", TINT_BLUE, C_BLUE)
    box(ax, 9.25, 2.20, 3.85, 1.05, "自适应步长与冻结控制\n监测 $x_a$、$d$、$e$", TINT_AMBER, C_ORANGE)

    # 连续布线，零悬空箭头
    wire(ax, [(2.70, 2.72), (3.55, 2.72)], C_BLUE)
    wire(ax, [(1.50, 4.65), (1.50, 3.82), (4.20, 3.82), (4.20, 3.25)], C_RED)
    wire(ax, [(4.92, 3.25), (4.92, 4.65)], C_BLUE)
    ax.text(5.12, 3.92, "$x_a$", ha="left", va="center", fontsize=FS_SMALL, color=C_BLUE)

    # 将 d、e、x_a 连续路由至控制模块
    wire(ax, [(3.12, 5.18), (3.12, 4.18), (10.30, 4.18), (10.30, 3.25)], C_RED)
    ax.text(9.65, 4.26, "$d$", ha="right", va="bottom", fontsize=FS_SMALL, color=C_RED)
    wire(ax, [(6.78, 5.18), (6.78, 3.68), (11.80, 3.68), (11.80, 3.25)], C_GREEN)
    # 冻结控制返回线性 AEC
    wire(ax, [(9.25, 2.72), (6.65, 2.72), (6.65, 4.92), (6.30, 4.92)], C_ORANGE, "--")
    ax.text(7.95, 2.90, "更新/冻结控制", ha="center", va="bottom", fontsize=FS_SMALL, color=C_ORANGE)

    # 对齐参考 x_a 可选送入学习后级与控制模块
    wire(ax, [(4.92, 2.20), (4.92, 1.38), (8.82, 1.38), (8.82, 4.65)], C_BLUE, ":")
    wire(ax, [(8.82, 1.38), (11.15, 1.38), (11.15, 2.20)], C_BLUE, ":")
    ax.text(6.85, 1.12, "可选参考线索（对齐参考 $x_a$ 或原始参考 $x$）",
            ha="center", va="center", fontsize=FS_SMALL, color=C_BLUE,
            bbox=dict(fc=PAPER_BG, ec="none", pad=1.0))

    linear_note = ax.text(7.30, 0.34, "线性前级负责抵消可建模的线性回声主能量，降低后级神经网络负担与过拟合风险。",
                          ha="center", va="center", fontsize=FS_SMALL, color=C_BLUE)
    neural_note = ax.text(7.30, -0.28, "学习后级负责抑制扬声器非线性失真与残余混响尾声，须独立核验双讲近端语音保真度。",
                          ha="center", va="center", fontsize=FS_SMALL, color=C_ORANGE)
    fig._lower_annotation_lanes = (linear_note, neural_note)
    fig.suptitle("AEC 系统双泳道架构：物理信号路由、控制闭环与混合前后端", fontsize=FS_SUP)
    save(fig, "fig19_aec_pipeline.png")

# 图19（fig_aec_landscape）已按全书精简方案移除：其(a)并入图31，(b)迁入第6章正文对照表。


# ----------------------------------------------------------------------
# 图23 WPE 的 Δ/K 延迟预测结构：只用过去帧预测当前帧（示意）
# ----------------------------------------------------------------------
def fig_wpe_frames():
    fig, (ax, support) = plt.subplots(2, 1, figsize=(9.5, 8.2),
                                     gridspec_kw={"height_ratios": [1.4, 1]})
    ax.axis("off"); ax.set_xlim(-.7, 7.7); ax.set_ylim(-1.65, 2.35)
    for index, lag in enumerate(range(7, -1, -1)):
        selected = lag >= 3
        color = C_BLUE if selected else (C_RED if lag == 0 else "0.45")
        ax.add_patch(plt.Rectangle((index-.43, .15), .86, .75,
                     fc="#E8EFF5" if selected else ("#F4E8E5" if lag == 0 else "#F2EFE9"),
                     ec=color, lw=1.4, hatch="//" if lag in (1, 2) else None))
        ax.text(index, .53, "$t$" if lag == 0 else f"$t-{lag}$",
                ha="center", va="center", fontsize=FS_TITLE, color=color,
                bbox=dict(fc="#F2EFE9", ec="none", pad=1.2) if lag in (1, 2) else None)
        if selected:
            ax.text(index, -.05, f"$q={lag-3}$", ha="center", va="top", fontsize=FS_SMALL)
    ax.annotate("", xy=(-.43, 1.2), xytext=(4.43, 1.2),
                arrowprops=dict(arrowstyle="<->", color=C_BLUE))
    ax.text(2, 1.4, "选入回归器的 K=5 帧：从最近的 q=0 向过去排列",
            ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    ax.annotate("", xy=(4, 2.0), xytext=(7, 2.0),
                arrowprops=dict(arrowstyle="<->", color="0.35"))
    ax.text(5.5, 2.12, "帧索引差 Δ=3", ha="center", va="bottom", fontsize=FS_SMALL)
    current_note = ax.text(7, -.08, "当前帧", ha="center", va="top",
                           color=C_RED, fontsize=FS_SMALL)
    ax.text(5.5, -.52, "不选 t−2、t−1", ha="center", fontsize=FS_SMALL, color="0.35")
    formula_note = ax.text(3.5, -.9,
        r"预测：$\hat r(t,f)=\sum_{q=0}^{K-1}G_q^*(f)X(t-\Delta-q,f)$；输出：$X(t,f)-\hat r(t,f)$",
        ha="center", va="center", fontsize=FS_SMALL, color=C_GREEN)
    ax.text(3.5, -1.42, "回归器只含过去帧；若用整段数据估计 G，算法仍使用未来信息。",
            ha="center", va="center", fontsize=FS_SMALL)
    ax.set_title("(a) 单通道索引示意：Δ=3，K=5", fontsize=FS_TITLE, loc="left", pad=18)
    support.barh(1, 32, left=-24, height=.28, color="#E8EFF5", edgecolor=C_BLUE)
    support.barh(0, 32, left=0, height=.28, color="#F4E8E5", edgecolor=C_RED)
    support.axvspan(0, 8, facecolor="none", edgecolor="0.4", hatch="///", lw=0)
    support.axvline(0, ls="--", color="0.4", lw=1)
    support.axvline(8, ls=":", color="0.4", lw=1)
    support.text(-8, 1, "[−24, 8) ms", ha="center", va="center", fontsize=FS_SMALL)
    support.text(17, 0, "[0, 32) ms", ha="center", va="center", fontsize=FS_SMALL)
    support.annotate("重叠 8 ms（128 点）", xy=(4, .45), xytext=(-22, .45),
                     fontsize=FS_SMALL, va="center", arrowprops=dict(arrowstyle="->"))
    support.set_yticks([0, 1], ["当前帧 t 的窗", "最近历史帧 t−3 的窗"])
    support.set_xticks([-24, -16, -8, 0, 8, 16, 24, 32])
    support.set_xlim(-26, 34); support.set_ylim(-.4, 1.4)
    support.set_xlabel("相对当前窗起点的采样时间 (ms)", fontsize=FS_LABEL)
    support.grid(axis="x", ls=":", alpha=.3)
    support.set_title("(b) 16 kHz，窗长 512 点（32 ms），帧移 128 点（8 ms）\n"
                      "窗起点相距 ΔH=384 点（24 ms），并不意味着波形时间段互不重叠",
                      loc="left", fontsize=FS_TITLE, pad=12)
    fig.suptitle("WPE 的帧索引与分析窗支撑区间", fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .94), h_pad=2)
    fig._wpe_current_note = current_note
    fig._wpe_formula_note = formula_note
    save(fig, "fig23_wpe_frames.png")


# ----------------------------------------------------------------------
# 图24 延迟分类：关键路径 vs 因果历史状态
# ----------------------------------------------------------------------
def fig_latency_budget():
    fig, (ax_dag, ax_sys) = plt.subplots(
        2, 1, figsize=(9.4, 6.2), gridspec_kw={"height_ratios": [1.15, 1.05]},
        layout="constrained")

    # (a) Parallel DAG Gantt chart matching §10.1.1 Eq. (10-1): 32 + max(4, 7) + 3 = 42 ms != 46 ms
    ax = ax_dag
    # Shared framing buffer [0, 32] on center lane y=1
    ax.barh(1.0, 32, left=0, height=0.56, color="#E8EFF5", edgecolor=C_MAIN, lw=1.0, zorder=3)
    ax.text(16, 1.0, "分帧缓冲 32 ms", ha="center", va="center", color=C_MAIN, fontsize=FS_SMALL, zorder=4)

    # Parallel Branch A [32, 36] + idle wait [36, 39] on top lane y=2
    ax.barh(2.0, 4, left=32, height=0.52, color=C_BLUE, edgecolor=C_MAIN, lw=1.0, zorder=3)
    ax.barh(2.0, 3, left=36, height=0.52, color="#E8EFF5", edgecolor=C_BLUE,
            lw=0.9, ls="--", hatch="///", alpha=0.65, zorder=2)
    ax.text(31.2, 2.0, "分支 A：4 ms", ha="right", va="center", color=C_BLUE, fontsize=FS_SMALL)
    ax.annotate("汇合等待 3 ms", xy=(37.5, 2.26), xytext=(25.5, 2.66),
                ha="right", va="center", color="#4A5058", fontsize=FS_SMALL,
                bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.0),
                arrowprops=dict(arrowstyle="->", color="#4A5058", lw=1.0))

    # Parallel Branch B [32, 39] on bottom lane y=0 (critical branch)
    ax.barh(0.0, 7, left=32, height=0.52, color=C_ORANGE, edgecolor=C_MAIN, lw=1.0, zorder=3)
    ax.text(31.2, 0.0, "分支 B：7 ms（关键分支）", ha="right", va="center", color=C_ORANGE, fontsize=FS_SMALL)

    # Merge post-processing [39, 42] on center lane y=1
    ax.barh(1.0, 3, left=39, height=0.56, color=C_GREEN, edgecolor=C_MAIN, lw=1.0, zorder=3)
    ax.annotate("汇合后处理 3 ms", xy=(40.5, 1.28), xytext=(40.5, 2.68),
                ha="center", va="center", color=C_GREEN, fontsize=FS_SMALL, zorder=6,
                bbox=dict(fc="white", ec="none", alpha=1.0, pad=1.0),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1))

    # Fork / join arrows
    for y_end in (2.0, 0.0):
        ax.add_patch(FancyArrowPatch((32.0, 1.0), (32.0, y_end), arrowstyle="-|>",
                                     mutation_scale=10, color=C_MAIN, lw=1.1, zorder=4))
        ax.add_patch(FancyArrowPatch((39.0, y_end), (39.0, 1.0), arrowstyle="-|>",
                                     mutation_scale=10, color=C_MAIN, lw=1.1, zorder=4))

    ax.axvline(42, color=C_GREEN, ls="--", lw=1.6, zorder=4)
    ax.annotate("并行完成 42 ms\n32 + max(4, 7) + 3",
                xy=(42.0, -0.35), xytext=(40.8, -0.72),
                ha="right", va="center", color=C_GREEN, fontsize=FS_SMALL,
                bbox=dict(fc="white", ec="none", alpha=0.94, pad=1.2),
                arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.1), zorder=5)
    ax.axvline(46, color=C_RED, ls=":", lw=1.5, zorder=4)
    ax.text(46.8, 1.55, "单核串行 46 ms", color=C_RED, ha="left", va="center",
            fontsize=FS_SMALL, bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.0), zorder=5)

    ax.set_xlim(0, 59)
    ax.set_ylim(-1.12, 3.04)
    ax.set_yticks([0.0, 1.0, 2.0])
    ax.set_yticklabels(["并行分支 B", "主干 / 汇合", "并行分支 A"])
    ax.set_xticks([0, 10, 20, 32, 42, 46, 55])
    ax.set_xlabel("时间 (ms)", fontsize=FS_LABEL)
    ax.set_title("(a) 并行 DAG 关键路径（式 10-1）：共享缓冲只计一次，分支取最大值", fontsize=FS_TITLE)
    ax.grid(axis="x", ls=":", alpha=0.5)

    # (b) Full system critical path vs non-blocking causal history
    ax = ax_sys
    critical_path = [
        ("采集 / 分帧", 32, "#E8EFF5", C_MAIN, "normal"),
        ("前瞻", 16, C_PURPLE, "#FFFFFF", "bold"),
        ("计算", 14, C_RED, "#FFFFFF", "bold"),
        ("调度", 6, "#8B4A38", "#FFFFFF", "bold"),
        ("判决确认", 25, C_ORANGE, "#FFFFFF", "bold"),
    ]
    left = 0
    for name, duration_ms, color, txt_color, weight in critical_path:
        ax.barh(1.0, duration_ms, left=left, height=0.54, color=color,
                edgecolor=C_MAIN, lw=1.0, zorder=3)
        if duration_ms <= 6:
            ax.annotate(f"{name} {duration_ms} ms",
                        xy=(left + duration_ms / 2, 1.27),
                        xytext=(left + 1.0, 1.66),
                        ha="right", va="bottom", color="#8B4A38", fontsize=FS_SMALL,
                        arrowprops=dict(arrowstyle="->", color="#8B4A38", lw=1.0))
        else:
            ax.text(left + duration_ms / 2, 1.0, f"{name}\n{duration_ms} ms",
                    ha="center", va="center", fontsize=FS_SMALL, color=txt_color,
                    fontweight=weight, zorder=4)
        left += duration_ms

    continuous_audio_ms = 68
    ax.axvline(continuous_audio_ms, color=C_GREEN, ls="--", lw=1.6, zorder=4)
    ax.text(continuous_audio_ms + 1.2, 1.66, f"连续音频输出 {continuous_audio_ms} ms",
            color=C_GREEN, ha="left", va="bottom", fontsize=FS_SMALL)
    ax.annotate(f"关键词决策 {left} ms",
                xy=(left, 1.27), xytext=(left + 2.0, 1.56), ha="left", va="bottom",
                color=C_MAIN, fontsize=FS_SMALL,
                arrowprops=dict(arrowstyle="->", color=C_MAIN, lw=1.1))

    # Non-blocking causal history lane (y=0)
    ax.barh(0.0, 68, left=0, height=0.46, color="#F4F2EC", edgecolor="#7A828C",
            lw=1.1, ls="--", zorder=2)
    ax.text(34, 0.0, "WPE / 协方差 / 卡尔曼因果历史（只读过去帧，不阻塞关键路径）",
            ha="center", va="center", color="#3A3F45", fontsize=FS_SMALL, zorder=4)

    ax.set_xlim(0, 114)
    ax.set_ylim(-0.52, 1.98)
    ax.set_yticks([0.0, 1.0])
    ax.set_yticklabels(["因果历史", "系统关键路径"])
    ax.set_xlabel("相对当前输入帧的端到端延迟 (ms)", fontsize=FS_LABEL)
    ax.set_title("(b) 完整系统关键路径（连续音频输出 vs 关键词决策）与因果历史", fontsize=FS_TITLE)
    ax.grid(axis="x", ls=":", alpha=0.5)

    fig.suptitle("并行 DAG 关键路径与系统端到端延迟预算", fontsize=FS_SUP)
    save(fig, "fig24_latency_budget.png")


# ----------------------------------------------------------------------
# 图28 互相关两种等价实现：时域直接求和 vs FFT
# ----------------------------------------------------------------------
def time_domain_correlation(x, y):
    """直接按 R_xy[l]=sum_n x[n] conj(y[n-l]) 计算线性互相关。"""
    x = np.asarray(x)
    y = np.asarray(y)
    dtype = np.result_type(x, y, np.complex128)
    lags = np.arange(-(len(y) - 1), len(x))
    values = np.zeros(len(lags), dtype=dtype)
    for index, lag in enumerate(lags):
        n0 = max(0, lag)
        n1 = min(len(x), len(y) + lag)
        if n1 > n0:
            values[index] = np.sum(x[n0:n1] * np.conj(y[n0 - lag:n1 - lag]))
    return lags, np.real_if_close(values)


def fft_correlation(x, y):
    """用零填充 FFT 独立计算与 time_domain_correlation 同一定义的线性互相关。"""
    x = np.asarray(x)
    y = np.asarray(y)
    linear_length = len(x) + len(y) - 1
    n_fft = 1 << (linear_length - 1).bit_length()
    circular = np.fft.ifft(
        np.fft.fft(x, n_fft) * np.conj(np.fft.fft(y, n_fft)))
    negative = circular[n_fft - (len(y) - 1):] if len(y) > 1 else circular[:0]
    values = np.concatenate((negative, circular[:len(x)]))
    lags = np.arange(-(len(y) - 1), len(x))
    return lags, np.real_if_close(values)


def fig_gcc_two_ways():
    """独立运行直接求和与 FFT 实现，并在画图前数值断言二者等价。"""
    fs = 16000
    n = 128
    delay_samples = 4
    rng = np.random.default_rng(33001)
    x_early = rng.standard_normal(n)
    # 低通只为让波形更易读；延迟采用零填充，不使用循环移位。
    spectrum = np.fft.rfft(x_early)
    spectrum[np.fft.rfftfreq(n, 1 / fs) > 3500] = 0
    x_early = np.fft.irfft(spectrum, n)
    x_early /= np.max(np.abs(x_early))
    x_late = np.zeros_like(x_early)
    x_late[delay_samples:] = x_early[:-delay_samples]

    lags_td, corr_td = time_domain_correlation(x_late, x_early)
    lags_fft, corr_fft = fft_correlation(x_late, x_early)
    if not np.array_equal(lags_td, lags_fft):
        raise AssertionError("时域与 FFT 互相关的 lag 定义不一致")
    max_error = float(np.max(np.abs(corr_td - corr_fft)))
    tolerance = 1e-10 * max(1.0, float(np.max(np.abs(corr_td))))
    if max_error > tolerance:
        raise AssertionError(
            f"时域与 FFT 互相关不一致：max error={max_error:.3e}")

    scale = float(np.max(np.abs(corr_td)))
    corr_td_n = corr_td / scale
    corr_fft_n = corr_fft / scale
    peak_lag = int(lags_td[np.argmax(corr_td_n)])
    lags_ms = lags_td / fs * 1000
    view = np.abs(lags_td) <= 18

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 8.0))
    sample_index = np.arange(36)
    axes[0, 0].plot(sample_index, x_early[:36], "o-", ms=3, lw=1.2,
                    color=C_BLUE, label="x₂[n]（先到）")
    axes[0, 0].plot(sample_index, x_late[:36], "s-", ms=3, lw=1.2,
                    color=C_RED, label=f"x₁[n]（晚 {delay_samples} 点）")
    axes[0, 0].set_title("(a) 输入：零填充整数延迟", fontsize=FS_TITLE)
    axes[0, 0].set_xlabel("采样点 n", fontsize=FS_LABEL)
    axes[0, 0].set_ylabel("归一化幅度", fontsize=FS_LABEL)
    axes[0, 0].set_ylim(-1.12, 1.08)
    axes[0, 0].legend(fontsize=FS_SMALL)
    axes[0, 0].grid(ls=":", alpha=0.5)

    axes[0, 1].stem(lags_ms[view], corr_td_n[view], linefmt=C_BLUE,
                    markerfmt="o", basefmt="0.6")
    axes[0, 1].axvline(delay_samples / fs * 1000, color=C_RED, ls="--",
                       label=f"真值 +{delay_samples} 点")
    axes[0, 1].set_title(
        "(b) 时域：逐滞后直接求和（独立实现）", fontsize=FS_TITLE)
    axes[0, 1].set_xlabel("滞后 (ms)", fontsize=FS_LABEL)
    axes[0, 1].set_ylabel("归一化互相关", fontsize=FS_LABEL)
    axes[0, 1].set_ylim(-0.50, 1.44)
    axes[0, 1].legend(loc="upper left", fontsize=FS_SMALL)
    axes[0, 1].grid(ls=":", alpha=0.5)

    linear_length = len(x_late) + len(x_early) - 1  # 本例为 255 点。
    n_fft = 1 << (linear_length - 1).bit_length()  # 与 (d) 相同的 256 点零填充 FFT。
    freq_khz = np.fft.rfftfreq(n_fft, 1 / fs) / 1000
    cross_spectrum = (np.fft.rfft(x_late, n_fft)
                      * np.conj(np.fft.rfft(x_early, n_fft)))
    cross_magnitude = np.abs(cross_spectrum)
    cross_magnitude /= np.max(cross_magnitude)
    axes[1, 0].plot(freq_khz, cross_magnitude, color=C_PURPLE, lw=1.3)
    axes[1, 0].set_title(f"(c) {n_fft} 点零填充互谱（线性长度 {linear_length} 点）", fontsize=FS_TITLE)
    axes[1, 0].set_xlabel("频率 (kHz)", fontsize=FS_LABEL)
    axes[1, 0].set_ylabel("归一化互谱幅度", fontsize=FS_LABEL)
    axes[1, 0].set_xlim(0, 4.0)
    axes[1, 0].set_ylim(-0.04, 1.12)
    axes[1, 0].grid(ls=":", alpha=0.5)

    axes[1, 1].plot(lags_ms[view], corr_fft_n[view], color=C_RED, lw=1.8,
                    label="零填充 FFT + IFFT")
    axes[1, 1].plot(peak_lag / fs * 1000, np.max(corr_fft_n), "k^", ms=8,
                    label=f"峰值 lag={peak_lag} 点")
    axes[1, 1].set_title("(d) FFT：重排循环序列后得到线性互相关", fontsize=FS_TITLE)
    axes[1, 1].set_xlabel("滞后 (ms)", fontsize=FS_LABEL)
    axes[1, 1].set_ylabel("归一化互相关", fontsize=FS_LABEL)
    axes[1, 1].set_ylim(-0.50, 1.44)
    axes[1, 1].legend(loc="upper center", ncol=2, fontsize=FS_SMALL - 0.5,
                      columnspacing=0.9, handlelength=1.4, handletextpad=0.4)
    axes[1, 1].grid(ls=":", alpha=0.5)
    mantissa, exponent = f"{max_error:.2e}".split("e")
    err_tex = rf"{mantissa}\times 10^{{{int(exponent)}}}"
    axes[1, 1].text(
        0.98, 0.04, rf"$\max |R_{{\mathrm{{td}}}}-R_{{\mathrm{{fft}}}}| = {err_tex}$",
        transform=axes[1, 1].transAxes, ha="right", va="bottom", fontsize=FS_SMALL,
        bbox=dict(fc="white", ec=C_GREEN, boxstyle="round,pad=0.25"))

    fig.suptitle(
        "互相关的两种等价实现（GCC 中 Φ(f)=1 的特例；非 PHAT 加权）",
        fontsize=FS_SUP)
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.09, top=0.90,
                        hspace=0.36, wspace=0.25)
    save(fig, "fig28_gcc_two_ways.png")


def fig_audio_examples():
    """Read the exported PCM itself, so curves and downloadable audio agree."""
    import json
    import wave
    root = Path(__file__).resolve().parents[1]
    manifest = main_audio_manifest_path(CODE_CHAPTERS)
    metadata = json.loads(manifest.read_text())
    for record in metadata["files"]:
        if hashlib.sha256(main_audio_file(record["file"]).read_bytes()).hexdigest() != record["sha256"]:
            raise ValueError("音频文件与清单不符，先重新生成并核验")

    def read(stem):
        with wave.open(str(main_audio_file(stem + '.wav')), 'rb') as wav:
            rate, channels = wav.getframerate(), wav.getnchannels()
            x = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').reshape(-1, channels).T / 32768
        return rate, x[0]

    def rms_blocks(x, size=320):
        x = x[:len(x)//size*size].reshape(-1, size)
        return np.sqrt(np.mean(x*x, axis=1))

    fig, axes = plt.subplots(3, 1, figsize=(9.4, 8.6))
    for stem, label, style, color in [('spatial_mic1', '单麦', '-', C_BLUE),
                                      ('spatial_aligned', '双麦对齐平均', '--', C_ORANGE),
                                      ('spatial_reference', '延迟参考', ':', C_GREEN)]:
        fs, x = read(stem)
        sl = slice(8048, 8176)  # 8 ms 局部放大窗，使三条波形与对齐效果清晰可辨
        axes[0].plot(np.arange(sl.start, sl.stop)/fs*1000, x[sl], style, color=color, label=label, lw=1.6)
    axes[0].set(title='(a) 双麦对齐平均（已知 3 点时延，8 ms 局部波形）', xlabel='时间 (ms)', ylabel='归一化幅度')
    for stem, label, style, color in [('aec_microphone', '回声 + 近端', '-', C_BLUE),
                                      ('aec_frozen', '冻结残差', '--', C_ORANGE),
                                      ('aec_near', '近端参考', ':', C_GREEN)]:
        fs, x = read(stem)
        values = rms_blocks(x)
        axes[1].plot((np.arange(len(values))+.5)*320/fs, values, style, color=color, label=label, lw=1.7)
    axes[1].axvspan(1.2, 1.8, color=C_ORANGE, alpha=.13, label='已知双讲时段')
    axes[1].set(title='(b) 回声消除 AEC：双讲时段冻结抽头更新', xlabel='时间 (s)', ylabel='20 ms 块 RMS')
    for stem, label, style, color in [('gsc_array', '含干扰阵元输入', '-', C_BLUE),
                                      ('gsc_gate_frozen', '门控 GSC 输出', '--', C_ORANGE),
                                      ('gsc_reference', '目标参考', ':', C_GREEN)]:
        fs, x = read(stem)
        values = rms_blocks(x)
        axes[2].plot((np.arange(len(values))+.5)*320/fs, values, style, color=color, label=label, lw=1.7)
    axes[2].axvspan(0.0, 0.5, color=C_PURPLE, alpha=.12, label='仅干扰学习段')
    axes[2].set(title='(c) 门控 GSC 自适应波束：干扰段消零、目标段保真', xlabel='时间 (s)', ylabel='20 ms 块 RMS')
    for idx, ax in enumerate(axes):
        bottom, top = ax.get_ylim()
        ax.set_ylim(bottom, top + .46 * (top - bottom))
        ax.legend(loc='upper left' if idx == 1 else 'upper right', fontsize=11, ncol=2)
        ax.grid(ls=':', alpha=.4)
    fig.suptitle('三类核心前端处理效果对比（16 kHz 合成演示音频）', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .96))
    save(fig, 'fig29_audio_examples.png', {'AudioManifestDigest': hashlib.sha256(manifest.read_bytes()).hexdigest()})


def fig_audio_counterexamples():
    """Measure exported PCM; show three separate failure mechanisms, not a ranking."""
    import json
    import wave
    manifest = main_audio_manifest_path(CODE_CHAPTERS)
    records = {item['file']: item for item in json.loads(manifest.read_text())['files']}

    def read(stem):
        path = main_audio_file(stem + '.wav')
        if hashlib.sha256(path.read_bytes()).hexdigest() != records[path.name]['sha256']:
            raise ValueError(f'音频文件与清单不符：{stem}')
        with wave.open(str(path), 'rb') as wav:
            return np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').reshape(-1, wav.getnchannels()).T / 32768

    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.8))
    reference = read('correlation_reference')
    errors = [np.sqrt(np.mean((read('correlation_' + name)-reference)**2))
              for name in ('single', 'independent', 'common')]
    for index, (value, color, hatch) in enumerate(zip(errors, [C_MAIN, C_BLUE, C_ORANGE], ['', '//', 'xx'])):
        axes[0].bar(index, value, color=color, hatch=hatch, edgecolor='white', width=.55)
        axes[0].text(index, value+.003, f'{value:.3f}', ha='center')
    axes[0].annotate(r'独立噪声：$\div\sqrt{2}$（约 −3 dB）',
                     xy=(1.0, errors[1] + .009), xytext=(1.0, max(errors) * 1.24),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_BLUE,
                     bbox=dict(fc='white', ec=C_BLUE, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=1.1))
    axes[0].set(xticks=range(3), xticklabels=['单麦', '两路独立噪声平均', '两路相同噪声平均'],
                ylim=(0, max(errors)*1.46), ylabel='误差 RMS / 满量程',
                title='(a) 相关噪声对比：两路平均是否降噪取决于噪声独立性')
    sl = slice(8000, 8160)
    for stem, label, style, color in [('polarity_reference', '目标参考', '-', C_BLUE),
                                      ('polarity_corrected', '已知极性纠正后平均', '--', C_ORANGE),
                                      ('polarity_uncorrected', '接反后直接平均', ':', C_GREEN)]:
        axes[1].plot(np.arange(sl.start, sl.stop)/16000*1000, read(stem)[0, sl], style, color=color, label=label)
    axes[1].annotate('反相抵消剩 5%', xy=(506.4, 0.006), xytext=(505.5, 0.115),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_GREEN,
                     bbox=dict(fc='white', ec=C_GREEN, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_GREEN, lw=1.1))
    axes[1].set(xlabel='时间 (ms)', ylabel='波形幅度',
                title='(b) 极性接反（增益 1 与 −0.9）：目标增益从 0.95 跌至 0.05')
    axes[1].legend(loc='upper right', ncol=3, fontsize=11)
    low, high = axes[1].get_ylim()
    axes[1].set_ylim(low, high+.6*(high-low))
    reference = read('conditioning_reference')
    max_err_c = 0.0
    for offset, case, label, color, hatch in [(-.18, 'well', 'κ₂=3', C_BLUE, '//'),
                                            (.18, 'ill', 'κ₂=199', C_ORANGE, 'xx')]:
        error = np.sqrt(np.mean((read(f'conditioning_{case}_output')-reference)**2, axis=1))
        max_err_c = max(max_err_c, float(np.max(error)))
        positions = np.arange(2) + offset
        axes[2].bar(positions, error, .36, label=label, color=color, hatch=hatch, edgecolor='white')
        for pos, val in zip(positions, error):
            axes[2].text(pos, val + 0.005, f'{val:.3f}', ha='center', va='bottom', fontsize=FS_SMALL)
    axes[2].annotate(r'$\kappa_2=199$ 放大 47×', xy=(0.36, max_err_c * 0.82),
                     xytext=(0.58, max_err_c * 0.62), ha='center', va='center',
                     fontsize=FS_SMALL, color=C_ORANGE,
                     bbox=dict(fc='white', ec=C_ORANGE, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_ORANGE, lw=1.1))
    axes[2].set(xticks=[0, 1], xticklabels=['源 1', '源 2'], ylabel='恢复误差 RMS / 满量程',
                title='(c) 病态矩阵求逆：高条件数剧烈放大输入噪声')
    axes[2].legend(loc='upper center', ncol=2)
    axes[2].set_ylim(0, max_err_c * 1.48)
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('三种合成反例：相关噪声、极性错误与病态求逆', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .96), h_pad=1.6)
    save(fig, 'fig30_audio_counterexamples.png', {'AudioManifestDigest': hashlib.sha256(manifest.read_bytes()).hexdigest()})


def nonlinear_echo_measurements():
    """Read fixed PCM files; return full-segment Fourier amplitudes and power.

    The 2 s segment has an integer number of periods, so 2*|DFT[k]|/N is
    the one-sided peak amplitude at the non-DC, non-Nyquist tone bins.
    """
    import json
    import wave
    manifest = main_audio_manifest_path(CODE_CHAPTERS)
    records = {item['file']: item for item in json.loads(manifest.read_text())['files']}
    data = {}
    for name in ('reference', 'echo', 'estimate', 'residual'):
        path = main_audio_file(f'nonlinear_{name}.wav')
        if hashlib.sha256(path.read_bytes()).hexdigest() != records[path.name]['sha256']:
            raise ValueError(f'音频文件与清单不符：{path.name}')
        with wave.open(str(path), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (16000, 1, 2, 32000):
                raise ValueError('非线性例需要 16 kHz 单声道、32000 点 PCM16')
            samples = np.frombuffer(wav.readframes(32000), dtype='<i2').astype(float) / 32768
        amplitudes = 2 * np.abs(np.fft.rfft(samples)[[1000, 3000]]) / samples.size
        data[name] = {'samples': samples, 'amplitudes': amplitudes,
                      'power': float(np.mean(samples**2))}
    return data, hashlib.sha256(manifest.read_bytes()).hexdigest()


def fig_nonlinear_echo():
    """Show the unmodelled third harmonic without changing residual gain."""
    data, digest = nonlinear_echo_measurements()
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.5))
    labels = [('echo', '非线性回声', '-', C_MAIN),
              ('estimate', '最佳标量线性估计', '--', C_BLUE),
              ('residual', '相减后的残差', ':', C_RED)]
    for name, label, style, color in labels:
        axes[0].plot(np.arange(128) / 16, data[name]['samples'][:128], style,
                     label=label, color=color, linewidth=1.7)
    axes[0].set(xlabel='时间 (ms)', ylabel='波形幅度', ylim=(-.6, .85),
                title='(a) 时域波形（前 8 ms）：线性估计后仍有明显残差')
    axes[0].legend(ncol=3, loc='upper right', fontsize=11)
    for index, (name, label, _style, color) in enumerate(labels):
        values = data[name]['amplitudes']
        positions = np.arange(2) + (index - 1) * .24
        axes[1].bar(positions, values, .23, label=label, color=color,
                    hatch=('', '//', 'xx')[index], edgecolor='white')
        for position, value in zip(positions, values):
            lbl_val = '0' if value < 1e-4 else f'{value:.3f}'
            axes[1].text(position, value + .016, lbl_val, ha='center', fontsize=11)
    axes[1].annotate('线性 AEC 无法消除三次谐波',
                     xy=(1.24, data['residual']['amplitudes'][1] + 0.06),
                     xytext=(0.76, 0.36), ha='center', va='center',
                     fontsize=FS_SMALL, color=C_RED,
                     bbox=dict(fc='white', ec=C_RED, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_RED, lw=1.2))
    axes[1].set(xticks=[0, 1], xticklabels=['500 Hz（基频）', '1500 Hz（三次谐波）'],
                ylabel='单边峰值幅度', ylim=(0, .7),
                title='(b) 频谱幅度：基频被完全抵消，三次谐波原样残留')
    axes[1].legend(ncol=3, loc='upper right', fontsize=11)
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('三次非线性失真留下线性 AEC 无法消除的谐波', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .95), h_pad=1.6)
    save(fig, 'fig31_nonlinear_echo.png', {'AudioManifestDigest': digest})


def clock_drift_measurements():
    """Measure PCM frame power; compare to a separate analytic clock model."""
    import json
    import wave
    manifest = main_audio_manifest_path(CODE_CHAPTERS)
    records = {r['file']: r for r in json.loads(manifest.read_text())['files']}
    decoded = {}
    for name in ('reference', 'index_mean', 'oracle_mean'):
        path = main_audio_file(f'clock_{name}.wav')
        if hashlib.sha256(path.read_bytes()).hexdigest() != records[path.name]['sha256']:
            raise ValueError('clock PCM does not match manifest')
        with wave.open(str(path), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (16000, 1, 2, 128000):
                raise ValueError('clock example requires 8 seconds of mono 16 kHz PCM16')
            decoded[name] = np.frombuffer(wav.readframes(128000), dtype='<i2').astype(float) / 32768
    # Interior 20 ms blocks exclude both 20 ms edge fades.
    centers = (np.arange(2, 399) + .5) * .02
    powers = {name: np.mean(x.reshape(400, 320)[2:399] ** 2, axis=1)
              for name, x in decoded.items()}
    return centers, powers, hashlib.sha256(manifest.read_bytes()).hexdigest()


def fig_clock_drift():
    centers, powers, digest = clock_drift_measurements()
    t = np.linspace(0, 8, 1601)
    delay = t * 1e-4 / 1.0001
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 8.3))
    axes[0].plot(t, delay * 16000, color=C_BLUE, lw=2)
    axes[0].set(xlabel='名义时间 (s)', ylabel='累积采样时差 (样点)',
                title='(a) 100 ppm 频偏下，累积采样时差随时间线性增长')
    for f, color, style in [(500, C_BLUE, '-'), (1500, C_RED, '--')]:
        envelope = np.abs(np.cos(np.pi * f * delay))
        axes[1].plot(t, envelope, color=color, ls=style, label=f'{f} Hz 解析包络', lw=1.8)
    axes[1].annotate('t = 3.33 s：半周期漂移\n1500 Hz 彻底反相抵消',
                     xy=(3.334, 0.015), xytext=(1.50, 0.24),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_RED,
                     bbox=dict(fc='white', ec=C_RED, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_RED, lw=1.2))
    axes[1].set(xlabel='名义时间 (s)', ylabel='单频幅度比 (无量纲)', ylim=(-.03, 1.48),
                title='(b) 相位差漂移导致两路平均周期性相消')
    axes[1].legend(loc='upper right', ncol=2, fontsize=FS_SMALL, framealpha=.94)
    axes[2].plot(centers, powers['index_mean'] / powers['reference'],
                 color=C_RED, label='未同步两麦平均')
    axes[2].plot(centers, powers['oracle_mean'] / powers['reference'],
                 color=C_GREEN, ls='--', label='理想共同时钟')
    axes[2].set(xlabel='名义时间 (s)', ylabel='相对参考功率 (无量纲)', ylim=(-.03, 1.24),
                title='(c) 双音合成（500 / 1500 Hz）的 20 ms 帧功率比')
    axes[2].text(.25, 1.07, '理想共同时钟（虚线）', color=C_GREEN)
    axes[2].text(7.85, .14, '未同步两麦平均', color=C_RED, ha='right')
    for ax in axes:
        ax.grid(ls=':', alpha=.35)
        ax.set_xlim(0, 8)
    fig.suptitle('先对齐起点仍会失步：100 ppm 采样时钟偏差的双麦反例', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .96), h_pad=1.5)
    save(fig, 'fig35_clock_drift.png', {'AudioManifestDigest': digest})


def fig_interpolation_error():
    """Fixed-delay response from algebra, markers measured from published PCM."""
    import json
    import wave
    from codes.chapters.appendix_b.interpolation_exercise import run_exercises
    run_exercises()  # Strict current-source/full-file replay before measuring PCM.
    root = Path(__file__).resolve().parents[1]
    manifest_path = main_audio_manifest_path(CODE_CHAPTERS)
    manifest = json.loads(manifest_path.read_text())
    params = manifest['groups']['interpolation']['parameters']
    fs = params['sample_rate_hz']
    start, stop = params['scoring_interval_samples']
    n = np.arange(start, stop)
    tones = np.array(params['frequencies_hz'])
    amplitudes = {}
    for label in ('ideal_half', 'linear_half', 'ideal_one', 'linear_twice'):
        with wave.open(str(main_audio_file(f'interpolation_{label}.wav')), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (fs, 1, 2):
                raise ValueError('Interpolation figure requires mono PCM16 at the declared rate')
            x = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2') / 32768
        amplitudes[label] = np.array([2 * abs(np.sum(x[start:stop] *
                                       np.exp(-2j*np.pi*f*n/fs))) / len(n) for f in tones])
    f = np.linspace(0, fs/2, 801)
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 7.2))
    axes[0].plot(f/1000, np.cos(np.pi*f/fs), color=C_BLUE, lw=2,
                 label='一次半采样：解析幅度')
    axes[0].plot(f/1000, np.cos(np.pi*f/fs)**2, color=C_RED, lw=2, ls='--',
                 label='两次半采样：解析幅度')
    ratios = []
    for label, ref, color, marker, size, z_ord, lbl_pcm in [
            ('linear_half', 'ideal_half', C_BLUE, 'o', 110, 5, '一次半采样：导出音频实测'),
            ('linear_twice', 'ideal_one', C_RED, 's', 44, 6, '两次半采样：导出音频实测')]:
        ratio = amplitudes[label] / amplitudes[ref]
        ratios.append(ratio)
        axes[0].scatter(tones/1000, ratio, edgecolors=color, marker=marker, s=size,
                        facecolors='white', linewidths=1.8, zorder=z_ord, label=lbl_pcm)
    axes[0].set(xlabel='频率 (kHz)', ylabel='幅度比 (无量纲)', xlim=(0, 8), ylim=(-.03, 1.08),
                title='(a) 理论响应曲线与导出音频的逐频幅度比')
    axes[0].legend(loc='lower left', ncol=2, fontsize=FS_SMALL)
    x = np.arange(2)
    for i, (ratio, color, hatch, label) in enumerate(zip(ratios, (C_BLUE, C_RED), ('', '//'),
                  ('一次半采样', '两次半采样'))):
        db = 20*np.log10(ratio)
        axes[1].bar(x + (i-.5)*.34, db, width=.32, color=color, hatch=hatch, alpha=.8, label=label)
        for xpos, value in zip(x+(i-.5)*.34, db):
            axes[1].text(xpos, value-.8, f'{value:.2f} dB'.replace('-', '−'), ha='center', va='top')
    axes[1].set(xticks=x, xticklabels=['500 Hz', '6000 Hz'], ylabel='相对理想延迟的幅度衰减 (dB)',
                ylim=(-20, 1), title='(b) 导出音频实测：各自与对应目标时延的理想输出比较')
    axes[1].legend(loc='lower left')
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('线性插值改变高频幅度：两次半采样不等于纯一采样延迟\n'
                 '16 kHz · 500 / 6000 Hz 双音 · 1.8 s 稳态段', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .93), h_pad=1.8)
    save(fig, 'fig36_interpolation_error.png',
         {'AudioManifestDigest': hashlib.sha256(manifest_path.read_bytes()).hexdigest()})


def fig_gss_flow():
    """通俗中文三车道框图：用三条并行泳道直观展示导引源分离（GSS）中空间方向、原始功率与外部活动如何汇合。"""
    fig, ax = plt.subplots(figsize=(9.5, 6.8), layout='constrained')
    ax.set(xlim=(0.0, 14.8), ylim=(0.0, 8.6))
    ax.axis('off')

    # 三条水平泳道底带（彻底删除内部张量维序契约，改用直观物理车道命名）
    lanes = [
        (5.75, 2.35, TINT_AMBER, C_ORANGE, "车道 1 · 外部活动导引（谁在何时说话）"),
        (3.05, 2.35, TINT_BLUE, C_BLUE, "车道 2 · 空间方向聚类（分离目标语音与干扰/噪声掩码）"),
        (0.35, 2.35, TINT_GREEN, C_GREEN, "车道 3 · 原始幅度保真与波束输出"),
    ]
    for y0, h, fc, ec, title in lanes:
        ax.add_patch(FancyBboxPatch(
            (0.15, y0), 14.50, h, boxstyle="round,pad=0.04,rounding_size=0.18",
            fc=fc, ec=BORDER, lw=1.0, alpha=0.58, zorder=0))
        ax.text(0.38, y0 + h - 0.18, title, ha="left", va="top",
                fontsize=FS_SMALL, color=ec, fontweight="semibold", zorder=2)

    def node(x, y, w, h, text, fc=AXES_BG, ec=C_MAIN):
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.14",
            fc=fc, ec=ec, lw=1.2, zorder=4))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=FS_SMALL, color=INK, zorder=5)
        return (x, y, w, h)

    def anchor(box, side):
        x, y, w, h = box
        return {"l": (x, y + h / 2), "r": (x + w, y + h / 2),
                "t": (x + w / 2, y + h), "b": (x + w / 2, y)}[side]

    def wire(pts, color=C_BLUE, ls="-", lw=1.6):
        if len(pts) > 2:
            xs, ys = zip(*pts[:-1])
            ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=2, solid_joinstyle="round")
        ax.add_patch(FancyArrowPatch(
            pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=13,
            color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=2, zorder=3))

    # 车道 1：外部活动导引
    b_diar = node(0.42, 6.08, 3.20, 1.18, "说话人日志 / 活动时间轴\n标记每位说话人开口时段", AXES_BG, C_ORANGE)
    b_bg = node(4.65, 6.08, 3.30, 1.18, "叠加常驻背景噪声类\n防止静音段强行分给说话人", AXES_BG, C_ORANGE)
    wire([anchor(b_diar, "r"), anchor(b_bg, "l")], C_ORANGE, "--")

    # 车道 2：空间方向聚类
    b_in = node(0.42, 3.38, 3.20, 1.18, "同步多麦时频谱\n（可选先经 WPE 去混响）", AXES_BG, C_BLUE)
    b_norm = node(4.65, 3.38, 3.30, 1.18, "按阵元长度单位化\n仅保留声波来向相位差", AXES_BG, C_BLUE)
    b_cacg = node(9.05, 3.38, 4.95, 1.18, "导引空间混合模型迭代（cACGMM）\n输出目标语音与干扰/噪声时频掩码", TINT_PURPLE, C_PURPLE)
    wire([anchor(b_in, "r"), anchor(b_norm, "l")], C_BLUE)
    wire([anchor(b_norm, "r"), anchor(b_cacg, "l")], C_BLUE)
    # 车道 1 -> 车道 2 导引箭头
    wire([anchor(b_bg, "r"), (11.52, 6.67), anchor(b_cacg, "t")], C_ORANGE, "--")
    ax.text(11.68, 5.50, "活动先验约束\n避免跨段换人", ha="left", va="center",
            fontsize=FS_SMALL, color=C_ORANGE)

    # 车道 3：原始幅度保真与波束输出
    b_keep = node(0.42, 0.68, 3.20, 1.18, "保留原始复谱副本\n不做单位化、保留真实能量", AXES_BG, C_GREEN)
    b_scm = node(4.65, 0.68, 3.65, 1.18, "掩码加权统计空间协方差\n分离目标与干扰/噪声统计量", AXES_BG, C_GREEN)
    b_mvdr = node(9.35, 0.68, 4.65, 1.18, "加载 MVDR 波束加权输出\n增强目标语音、抑制串扰与噪声", TINT_GREEN, C_GREEN)

    # 车道 2 输入直下车道 3 保留副本
    wire([anchor(b_in, "b"), anchor(b_keep, "t")], C_GREEN)
    wire([anchor(b_keep, "r"), anchor(b_scm, "l")], C_GREEN)
    wire([anchor(b_scm, "r"), anchor(b_mvdr, "l")], C_GREEN)
    # 空间掩码下传至协方差估计
    wire([anchor(b_cacg, "b"), (11.52, 2.75), (6.48, 2.75), anchor(b_scm, "t")], C_PURPLE, "-")
    ax.text(9.00, 2.86, "目标 / 干扰后验掩码", ha="center", va="bottom",
            fontsize=FS_SMALL, color=C_PURPLE,
            bbox=dict(fc=PAPER_BG, ec="none", pad=1.0))
    # 原始复谱经底部旁路送入 MVDR 最终滤波（避免丢失绝对幅度）
    wire([(2.02, 0.68), (2.02, 0.16), (11.68, 0.16), anchor(b_mvdr, "b")], C_GREEN, "-.")
    ax.text(6.85, 0.22, "原始未缩放多麦复谱直接参与波束滤波", ha="center", va="bottom",
            fontsize=FS_SMALL, color=C_GREEN,
            bbox=dict(fc=PAPER_BG, ec="none", pad=0.8))

    fig.suptitle("导引源分离（GSS）三车道数据流：活动导引、空间聚类与原始能量保真", fontsize=FS_SUP)
    save(fig, 'fig37_gss_flow.png')


def css_tone_amplitudes(waveform, sample_rate=16000, block_samples=1280):
    """Joint two-tone + DC regression, returning midpoint seconds and amplitudes."""
    x = np.asarray(waveform, dtype=float)
    if x.ndim != 1 or not np.all(np.isfinite(x)) or x.size < block_samples:
        raise ValueError('a finite mono waveform of at least one measurement block is required')
    times = np.arange(block_samples) / sample_rate
    basis = np.column_stack([np.cos(2*np.pi*f*times) for f in (250,625)] +
                            [np.sin(2*np.pi*f*times) for f in (250,625)] + [np.ones(block_samples)])
    count = x.size // block_samples
    coefficients = np.linalg.lstsq(basis,x[:count*block_samples].reshape(count,block_samples).T,rcond=None)[0]
    amplitudes = np.hypot(coefficients[:2],coefficients[2:4]).T
    return (np.arange(count)+.5)*block_samples/sample_rate, amplitudes


def fig_css_overlap():
    """Read published PCM for output amplitudes; keep float matching separate."""
    import wave
    root = Path(__file__).resolve().parents[1]
    manifest_path = root/'codes/chapters/ch00/audio/MANIFEST.json'
    manifest = json.loads(manifest_path.read_text())
    config = manifest['groups']['css_overlap']['parameters']
    correlation = np.asarray(config['matching']['absolute_centered_correlation'])
    fig = plt.figure(figsize=(9.5,9.0))
    grid = fig.add_gridspec(3,2,height_ratios=(1.05,1,1),width_ratios=(1,1.2))
    matrix = fig.add_subplot(grid[0,0])
    matrix.imshow(correlation,vmin=0,vmax=1,cmap='Blues')
    for i in range(2):
        for j in range(2):
            matrix.text(j,i,f'{correlation[i,j]:.2f}',ha='center',va='center',
                        color='white' if correlation[i,j]>.6 else C_MAIN,fontsize=13)
    matrix.set(xticks=[0,1],yticks=[0,1],xticklabels=['当前槽0','当前槽1'],
               yticklabels=['前块槽0','前块槽1'],xlabel='当前块的重叠信号',ylabel='前一块的重叠信号',
               title='(a) 重叠区绝对相关系数')
    note = fig.add_subplot(grid[0,1]);note.axis('off')
    identity_score, swap_score = config['matching']['candidate_mean_scores_identity_swap']
    mapping = config['matching']['current_indices_for_previous']
    note.text(0,.90,f'重叠区：0.8–1.2 s\n\n交换排列平均分：{swap_score:.2f}\n原顺序平均分：{identity_score:.2f}\n\n依重叠相关选择排列 {mapping}',
              va='top',fontsize=11,linespacing=1.45)
    for row,(stem,title) in enumerate([
            ('css_overlap_naive','(b) 未对齐：槽 0 在重叠区切换为另一声源'),
            ('css_overlap_aligned','(c) 重叠相关对齐：槽 0 保持第一声源')],start=1):
        with wave.open(str(main_audio_file(f'{stem}.wav')), 'rb') as wav:
            fs = wav.getframerate()
            if wav.getsampwidth() != 2 or wav.getnchannels() != 2:
                raise ValueError('CSS figure requires two-channel PCM16')
            waves = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(float).reshape(-1,2).T / 32768
        t,amplitudes=css_tone_amplitudes(waves[0],fs)
        ax=fig.add_subplot(grid[row,:])
        ax.axvspan(.8,1.2,color='#bdbdbd',alpha=.25,label='两块重叠区')
        for i,(frequency,color,style,marker) in enumerate([(250,C_BLUE,'-','o'),(625,C_RED,'--','s')]):
            ax.plot(t,amplitudes[:,i],color=color,ls=style,marker=marker,ms=3.5,
                    label=f'{frequency} Hz 幅度')
        ax.set(title=title,xlim=(0,2),ylim=(0,.14),xlabel='时间 (s)',ylabel='槽 0 音调幅度')
        ax.grid(ls=':',alpha=.35)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', ncol=3, fontsize=11)
    fig.suptitle('跨块重叠相关匹配消除连续语音分离（CSS）槽位交换',fontsize=FS_SUP)
    fig.tight_layout(rect=(0,.04,1,.95),h_pad=1.8)
    save(fig,'fig38_css_overlap.png',{'AudioManifestDigest':hashlib.sha256(manifest_path.read_bytes()).hexdigest()})



def fig_tracking_audio():
    """Replay-check exported PCM and its analysis before plotting manifest fields."""
    from codes.chapters.ch09.examples.chapter09_tracking_audio import generate
    manifest_path = Path(__file__).resolve().parents[1]/'codes/chapters/ch09/tracking_audio/MANIFEST.json'
    manifest = generate(manifest_path.parent, check=True)
    frames = manifest['pcm_analysis']['frames']
    t = np.asarray(frames['state_time_s'])
    valid = np.asarray(frames['observation_valid'],dtype=bool)
    values = lambda key: np.asarray([np.nan if x is None else x for x in frames[key]],dtype=float)
    fig, axes = plt.subplots(3,1,figsize=(9.5,9),sharex=True)
    axes[0].plot(t,values('truth_angle_deg'),color='black',lw=1.8,label='真实方位角')
    axes[0].plot(t,values('observation_angle_deg'),'.',color=C_BLUE,ms=3,label='单帧 GCC-PHAT 观测')
    axes[0].plot(t,values('filtered_angle_deg'),'--',color=C_RED,lw=1.6,label='卡尔曼滤波 / 缺测预测')
    axes[0].set(ylabel='方位角 (°)',ylim=(-42,42),title='(a) 方位角真值、单帧 DOA 观测与卡尔曼滤波轨迹')
    axes[0].legend(fontsize=11,loc='upper left')
    axes[1].plot(t,values('angle_variance_deg2'),color=C_PURPLE,lw=1.6)
    axes[1].annotate('缺测期仅预测：\n方差膨胀', xy=(0.98, 1.85), xytext=(0.48, 2.75),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_PURPLE,
                     bbox=dict(fc='white', ec=C_PURPLE, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_PURPLE, lw=1.2))
    axes[1].annotate('观测恢复：\n瞬间收窄', xy=(1.09, 1.35), xytext=(1.44, 2.75),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_BLUE,
                     bbox=dict(fc='white', ec=C_BLUE, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=1.2))
    axes[1].set(ylabel='角度方差 (°²)',ylim=(0,4.5),title='(b) 角度后验方差：缺测期仅预测膨胀，恢复后瞬间收窄')
    axes[2].plot(t,values('truth_tau10_samples'),color='black',lw=1.8,label='真实传播时差')
    axes[2].plot(t,values('observation_tau10_samples'),'.',color=C_BLUE,ms=3,label='GCC-PHAT 亚采样峰')
    axes[2].set(ylabel='通道1−通道0时差 (样本)',xlabel=r'接收帧中心时刻 $t_{\mathrm{state}}$ (s)',
                ylim=(-3.2,3.4),title='(c) 双麦时差观测与声源方位符号相反')
    axes[2].legend(fontsize=11,loc='lower left')
    for ax in axes:
        ax.fill_between(t,0,1,where=~valid,transform=ax.get_xaxis_transform(),
                        color='#cfcfcf',alpha=.35,step='mid')
        ax.grid(ls=':',alpha=.4)
        ax.set_xlim(t[0],t[-1])
    fig.suptitle('连续运动声源的时差观测与卡尔曼追踪（灰区为缺测段）',fontsize=FS_SUP)
    fig.tight_layout(rect=(0,0,1,.95),h_pad=1.8)
    save(fig,'fig39_tracking_audio.png',{'AudioManifestDigest':hashlib.sha256(manifest_path.read_bytes()).hexdigest()})


def fig_agc_blocks():
    """Plot exported PCM and the causal, block-available AGC state."""
    import json
    import wave
    audio = OUT.parent / 'codes' / 'chapters' / 'ch10' / 'audio'
    manifest_path = OUT.parent / 'codes' / 'chapters' / 'ch00' / 'audio' / 'MANIFEST.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    group = manifest['groups']['agc_blocks']
    records = {record['file']: record for record in manifest['files']}
    labels = (
        ('agc_blocks_input.wav', '输入', C_MAIN, '-'),
        ('agc_blocks_10ms.wav', '10 ms 正确系数', C_BLUE, '-'),
        ('agc_blocks_100ms.wav', '100 ms 正确系数', C_GREEN, '--'),
        ('agc_blocks_100ms_wrong_alpha.wav', '100 ms 错用 10 ms 系数', C_RED, ':'),
    )
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 7.4),
                             gridspec_kw={'height_ratios': [1.12, 1]})
    sample_rate = group['parameters']['sample_rate_hz']
    block = sample_rate // 100  # 10 ms measured windows, independently of AGC block size
    for name, label, color, style in labels:
        path = audio / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != records[name]['sha256']:
            raise ValueError(f'AGC PCM digest mismatch: {name}')
        with wave.open(str(path), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes()) != (sample_rate, 1, 2, 2 * sample_rate):
                raise ValueError(f'AGC PCM format mismatch: {name}')
            pcm = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(float) / 32768
        rms = np.sqrt(np.mean(pcm.reshape(-1, block) ** 2, axis=1))
        time = (np.arange(len(rms)) + .5) * block / sample_rate
        axes[0].plot(time, rms, style, color=color, lw=1.7, label=label)
    axes[0].set_xlabel('时间 (s)', fontsize=FS_LABEL)
    axes[0].set_ylabel('10 ms RMS 幅度', fontsize=FS_LABEL)
    axes[0].set_ylim(-.02, .78)
    axes[0].set_title('(a) 四种输入/输出配置下的 10 ms 分块 RMS 包络',
                      loc='left', fontsize=FS_TITLE)
    axes[0].legend(loc='upper right', ncol=2, fontsize=FS_SMALL, framealpha=.95)
    for rx, ry, rlbl in ((0.26, 0.65, '弱信号段'), (0.66, 0.65, '强突发段'),
                         (1.00, 0.44, '回落弱段'), (1.56, 0.48, '中幅稳态段')):
        axes[0].text(rx, ry, rlbl, ha='center', va='center', fontsize=FS_SMALL,
                     color='#3A424A',
                     bbox=dict(fc='#FAF9F6', ec='#D5CFC3', boxstyle='round,pad=0.18', lw=0.7))
    axes[0].annotate('错用 10 ms 系数：响应慢 10 倍',
                     xy=(1.54, 0.305), xytext=(1.54, 0.21),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_RED,
                     bbox=dict(fc='white', ec=C_RED, lw=0.65, alpha=0.94, pad=1.6),
                     arrowprops=dict(arrowstyle='->', color=C_RED, lw=1.1))
    for key, label, color, style in (
        ('10ms', '10 ms 正确系数', C_BLUE, '-'),
        ('100ms', '100 ms 正确系数', C_GREEN, '--'),
        ('100ms_wrong_alpha', '100 ms 错用 10 ms 系数', C_RED, ':'),
    ):
        blocks = group['block_records'][key]['blocks']
        available = [0.] + [item['available_time_s'] for item in blocks]
        gain = [blocks[0]['gain_before']] + [item['gain'] for item in blocks]
        axes[1].step(available, gain, where='post', label=label,
                     color=color, linestyle=style, lw=1.8)
    axes[1].set(ylabel='整块可用后的增益 (倍)', xlabel='块输出可用时间 (s)')
    axes[1].set_title('(b) 因果块级增益轨迹（块末更新）',
                      loc='left', fontsize=FS_TITLE)
    axes[1].legend(loc='upper right', fontsize=FS_SMALL, framealpha=.95)
    for at in group['parameters']['amplitude_breaks_s']:
        for ax in axes:
            ax.axvline(at, color='0.5', ls=(0, (2, 3)), lw=.8)
    for ax in axes:
        ax.set_xlim(0, 2)
        ax.grid(ls=':', alpha=.3)
    axes[1].set_ylim(.8, 9.2)
    fig.suptitle('整块自动增益控制（AGC）：块长与平滑时间常数匹配',
                 fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .95), h_pad=1.8)
    save(fig, 'fig40_agc_blocks.png',
         {'AudioManifestDigest': hashlib.sha256(manifest_path.read_bytes()).hexdigest()})


def fig_selection_pareto():
    """Convex Pareto frontier with hard bounds + non-convex Chebyshev notch (Ch. 11 §11.5)."""
    candidates = {
        'A': (80., .12, .8),
        'B': (100., .10, .8),
        'C': (90., .14, 1.),
        'D': (160., .08, .7),
    }
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.9), layout='constrained')

    # (a) Convex frontier: hard constraint + dominance elimination + linear tangent sweep
    ax = axes[0]
    ax.axvspan(150, 178, color=C_RED, alpha=.10)
    ax.axvline(150, color=C_RED, ls='--', lw=1.5, label='延迟硬红线 150 ms')
    # Linear weighted-sum tangent passing through A and B (w = 4/7)
    l_line = np.linspace(68, 132, 100)
    wer_tangent = 12.0 - 0.1 * (l_line - 80.0)
    ax.plot(l_line, wer_tangent, color=C_ORANGE, ls='-.', lw=1.6, label='线性等代价切线（$w=4/7$）')
    ax.plot([80, 100], [12, 10], color=C_BLUE, lw=2.4, zorder=3, label='凸包支撑边（候选 A、B）')
    for name, (latency, wer, power) in candidates.items():
        color = C_RED if name == 'D' else (C_GREEN if name == 'C' else C_BLUE)
        marker = 'x' if name == 'D' else ('o' if name == 'C' else 's')
        ax.scatter(latency, 100 * wer, s=95, marker=marker, color=color,
                   linewidths=2, zorder=5)
        dx, dy = {'A': (-12, -1.6), 'B': (4.5, 0.1), 'C': (4, 0.2),
                  'D': (-6.5, 1.3)}[name]
        ax.text(latency + dx, 100 * wer + dy,
                f'{name} ({power:g} W)', fontsize=FS_SMALL, color=color)
    ax.annotate('被 A 支配淘汰', xy=(90, 14.3), xytext=(72, 16.8),
                fontsize=FS_SMALL, color=C_GREEN,
                arrowprops=dict(arrowstyle='->', color=C_GREEN, lw=1.2))
    ax.set(xlim=(66, 178), ylim=(6.8, 19.6), xlabel='端到端延迟 L (ms)',
           ylabel='词错误率 WER (%)')
    ax.set_title('(a) 离散候选：硬约束与等代价支撑线', fontsize=FS_TITLE)
    ax.legend(loc='upper right', fontsize=FS_SMALL)
    ax.grid(ls=':', alpha=.35)

    # (b) Non-convex Pareto notch B = (3/5, 3/5): linear misses B, Chebyshev L-contour reaches B
    ax = axes[1]
    pts = {'A': (0.0, 1.0), 'B': (0.6, 0.6), 'C': (1.0, 0.0)}
    # Linear weighted-sum tangent u + v = 1 (w = 0.5) hits A and C, misses B
    u_lin = np.linspace(-0.04, 1.04, 100)
    ax.plot(u_lin, 1.0 - u_lin, color=C_RED, ls='--', lw=1.9,
            label='线性加权切线（跳过凹口 B）')
    # Chebyshev L-contour max(0.5 u, 0.5 v) = 0.30 hits B uniquely
    ax.fill([0.0, 0.6, 0.6, 0.0], [0.0, 0.0, 0.6, 0.6], color=C_GREEN, alpha=0.10, zorder=1)
    ax.plot([0.0, 0.6, 0.6], [0.6, 0.6, 0.0], color=C_GREEN, lw=2.4, zorder=3,
            label='加权切比雪夫 L 型等值线')
    # Outer Chebyshev contour through A & C for comparison
    ax.plot([0.0, 1.0, 1.0], [1.0, 1.0, 0.0], color=C_GREEN, ls=':', lw=1.2, alpha=0.65, zorder=2)
    # Connect non-convex Pareto front A -> B -> C lightly
    ax.plot([0.0, 0.6, 1.0], [1.0, 0.6, 0.0], color=C_BLUE, lw=1.4, alpha=0.55, zorder=2)
    # Ideal point z* = (0, 0)
    ax.scatter([0.0], [0.0], marker='*', s=130, color=C_MAIN, zorder=6)
    ax.text(0.04, 0.04, r'理想点 $z^\star(0,0)$', fontsize=FS_SMALL, color=C_MAIN)
    for name, (u, v) in pts.items():
        col = C_GREEN if name == 'B' else C_BLUE
        mk = 'D' if name == 'B' else 's'
        ax.scatter([u], [v], s=90, marker=mk, color=col, edgecolor=C_MAIN, lw=0.8, zorder=6)
    ax.text(0.05, 1.03, 'A (0, 1)', color=C_BLUE, fontsize=FS_SMALL)
    ax.text(0.64, 0.63, 'B (3/5, 3/5)\n切比雪夫命中', color=C_GREEN, fontsize=FS_SMALL)
    ax.text(0.79, 0.03, 'C (1, 0)', color=C_BLUE, fontsize=FS_SMALL, ha='center')
    ax.set(xlim=(-0.08, 1.16), ylim=(-0.08, 1.18),
           xlabel=r'归一化指标 $u = \mathrm{WER}/s_{\mathrm{WER}}$',
           ylabel=r'归一化指标 $v = L/s_L$')
    ax.set_aspect('equal', adjustable='box')
    ax.set_title('(b) 非凸凹口 B=(3/5, 3/5)：切比雪夫 L 轮廓可达', fontsize=FS_TITLE)
    ax.legend(loc='upper right', fontsize=FS_SMALL)
    ax.grid(ls=':', alpha=.35)

    fig.suptitle('多目标选型：离散候选、支撑线与切比雪夫等值线', fontsize=FS_SUP)
    save(fig, 'fig41_selection_pareto.png')


def fig_selection_audio_tradeoff():
    """Recompute the fixed-tone tradeoff from the exported PCM files."""
    import json
    import wave
    audio = OUT.parent / 'codes' / 'chapters' / 'ch11' / 'audio'
    manifest_path = OUT.parent / 'codes' / 'chapters' / 'ch00' / 'audio' / 'MANIFEST.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    group = manifest['groups']['selection_tradeoff']
    params = group['parameters']
    report = group['pcm_analysis']['candidates']
    records = {item['file']: item for item in manifest['files']}
    fs = params['sample_rate_hz']
    names = ('selection_clean', 'selection_mixture', 'selection_fir3', 'selection_fir9')
    waves = {}
    for name in names:
        path = audio / f'{name}.wav'
        if hashlib.sha256(path.read_bytes()).hexdigest() != records[path.name]['sha256']:
            raise ValueError(f'selection PCM digest mismatch: {path.name}')
        with wave.open(str(path), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes()) != (fs, 1, 2, 2 * fs):
                raise ValueError(f'selection PCM format mismatch: {path.name}')
            waves[name] = np.frombuffer(wav.readframes(wav.getnframes()),
                                        dtype='<i2').astype(float) / 32768

    source_start, source_stop = params['score_source_samples_half_open']
    def harmonic_amplitude(signal, start, stop, frequency):
        indices = np.arange(start, stop)
        segment = signal[start:stop]
        # The fixed 1.8 s scoring interval contains whole cycles at all three
        # tones, so the direct complex projection is independent of LS fitting.
        return abs(2 * np.dot(segment,
            np.exp(-2j * np.pi * frequency * indices / fs)) / len(indices))

    clean = waves['selection_clean']
    mixture = waves['selection_mixture']
    baselines = {
        500: harmonic_amplitude(clean, source_start, source_stop, 500),
        1500: harmonic_amplitude(clean, source_start, source_stop, 1500),
        3500: harmonic_amplitude(mixture, source_start, source_stop, 3500),
    }
    measurements = {}
    for name in ('selection_fir3', 'selection_fir9'):
        start, stop = params['filters'][name]['score_output_samples_half_open']
        values = waves[name]
        retention = {frequency: harmonic_amplitude(values, start, stop, frequency)
                     / baselines[frequency] for frequency in (500, 1500, 3500)}
        aligned_nmse = np.sum((values[start:stop] - clean[source_start:source_stop]) ** 2)
        aligned_nmse /= np.sum(clean[source_start:source_stop] ** 2)
        measured = report[name]
        if not (np.isclose(retention[1500], measured['target_1500_retention'], atol=2e-5)
                and np.isclose(-20*np.log10(retention[3500]),
                               measured['noise_attenuation_db'], atol=2e-3)
                and np.isclose(10*np.log10(aligned_nmse),
                               measured['aligned_total_nmse_db'], atol=2e-3)):
            raise ValueError(f'selection PCM report mismatch: {name}')
        measurements[name] = (retention, 10*np.log10(aligned_nmse))

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8),
                             gridspec_kw={'width_ratios': [1.08, 1]})
    ax = axes[0]
    xs = np.arange(3)
    for name, offset, color, hatch, label in (
        ('selection_fir3', -.19, C_BLUE, '', '3抽头，1点群延迟'),
        ('selection_fir9', .19, C_GREEN, '//', '9抽头，4点群延迟'),
    ):
        retention, _ = measurements[name]
        values = [20*np.log10(retention[f]) for f in (500, 1500, 3500)]
        ax.bar(xs + offset, values, width=.36, color=color, edgecolor='black',
               lw=.7, hatch=hatch, label=label)
        for x, value in zip(xs + offset, values):
            if value < -0.4:
                ax.text(x, value - 1.0, f'{value:.1f}'.replace('-', '−'), ha='center', va='top',
                        fontsize=FS_SMALL)
            else:
                ax.text(x, max(value, 0.0) + 0.7, '0.0', ha='center', va='bottom',
                        fontsize=FS_SMALL, color=color)
    ax.set_xticks(xs, ['500 Hz\n目标', '1500 Hz\n目标', '3500 Hz\n干扰'])
    ax.set(ylabel='相对对应参考同频幅度 (dB)', ylim=(-42.5, 5.2))
    ax.set_title('(a) 同一混合信号经两种 FIR 处理后的逐频幅度变化', fontsize=FS_TITLE)
    ax.legend(loc='lower left', fontsize=FS_SMALL)
    ax.grid(axis='y', ls=':', alpha=.32)
    ax.axhline(0, color='0.35', lw=.8)

    ax = axes[1]
    for name, color, marker, label in (
        ('selection_fir3', C_BLUE, 's', '3 抽头'),
        ('selection_fir9', C_GREEN, 'o', '9 抽头'),
    ):
        retention, nmse_db = measurements[name]
        attenuation = -20*np.log10(retention[3500])
        ax.scatter(attenuation, 100*retention[1500], color=color, marker=marker,
                   s=130, edgecolor=C_MAIN, lw=0.8, zorder=4, label=label)
        if name.endswith('fir3'):
            ax.annotate(f'{label}：高保留、弱抑噪\n对齐 NMSE {nmse_db:.2f} dB',
                        xy=(attenuation, 100*retention[1500]),
                        xytext=(attenuation + 6.5, 92),
                        fontsize=FS_SMALL, color=color, ha='left', va='center',
                        bbox=dict(fc=TINT_BLUE, ec=color, lw=0.8, boxstyle='round,pad=0.25'),
                        arrowprops=dict(arrowstyle='-|>', color=color, lw=1.1))
        else:
            ax.annotate(f'{label}：强抑噪、目标衰减\n对齐 NMSE {nmse_db:.2f} dB',
                        xy=(attenuation, 100*retention[1500]),
                        xytext=(attenuation - 4.5, 44),
                        fontsize=FS_SMALL, color=color, ha='right', va='center',
                        bbox=dict(fc=TINT_GREEN, ec=color, lw=0.8, boxstyle='round,pad=0.25'),
                        arrowprops=dict(arrowstyle='-|>', color=color, lw=1.1))
    ax.set(xlim=(0, 41), ylim=(0, 118), xlabel='3500 Hz 干扰幅度衰减 (dB，越高越好)',
           ylabel='1500 Hz 目标幅度保留 (%)')
    ax.set_title('(b) 降噪更深不必然更保留目标', fontsize=FS_TITLE)
    ax.grid(ls=':', alpha=.32)
    fig.suptitle('固定三音合成输入的 FIR 选型取舍（500 / 1500 Hz 目标与 3500 Hz 干扰）',
                 fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .94), w_pad=2.5)
    save(fig, 'fig42_selection_audio_tradeoff.png',
         {'AudioManifestDigest': hashlib.sha256(manifest_path.read_bytes()).hexdigest()})

def fig_selection_scenarios():
    """Compare two tasks using real PCM; scenario averaging is not pooled energy."""
    import json
    import struct
    import wave
    import math
    from codes.chapters.ch11.examples.generate_selection_audio import check_assets
    folder = OUT.parent / 'codes/chapters/ch11/scenario_audio'
    check_assets(folder)
    manifest_path = folder / 'MANIFEST.json'
    rates, integer_rows, analytic = {}, {}, {}
    for scene, frequencies in [('single', (500,)), ('dual', (500, 1500))]:
        def read(kind):
            path = folder / f'selection_{scene}_{kind}.wav'
            with wave.open(str(path), 'rb') as w:
                if (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) != (16000, 1, 2, 32008):
                    raise ValueError('selection scenario PCM format differs')
                return struct.unpack('<32008h', w.readframes(32008))
        target = read('target')[1600:30400]
        denominator = sum(v*v for v in target)
        rates[scene], integer_rows[scene], analytic[scene] = {}, {}, {}
        for length in (3, 9):
            kind, delay = f'fir{length}', (length-1)//2
            output = read(kind)[1600+delay:30400+delay]
            numerator = sum((a-b)**2 for a,b in zip(output, target))
            rates[scene][kind] = numerator / denominator
            integer_rows[scene][kind] = {'source_window': [1600,30400],
                'output_window': [1600+delay,30400+delay], 'scored_samples': 28800,
                'integer_error_squared_sum': numerator, 'integer_reference_squared_sum': denominator}
            def signed(frequency):
                return sum(math.cos(2*math.pi*frequency*(k-delay)/16000)
                           for k in range(length))/length
            scale = abs(signed(500))
            distortion = sum((signed(f)/scale-1)**2 for f in frequencies)
            residual = (signed(3500)/scale)**2
            analytic[scene][kind] = (distortion+residual)/len(frequencies)
    def summary(table):
        endpoints = {kind: [q*table['single'][kind]+(1-q)*table['dual'][kind]
                            for q in (.25,.75)] for kind in ('fir3','fir9')}
        crossing = ((table['dual']['fir9']-table['dual']['fir3']) /
                    (table['single']['fir3']-table['dual']['fir3']+
                     table['dual']['fir9']-table['single']['fir9']))
        return {'q_single_weight': [.25,.75], 'endpoint_costs': endpoints,
                'interval_worst': {k:max(v) for k,v in endpoints.items()},
                'scene_worst': {k:max(table[s][k] for s in ('single','dual')) for k in ('fir3','fir9')},
                'crossing_q_single': crossing}
    record = {'schema_version': 1,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'audio_manifest_sha256': hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'scope': 'mathematical tones; scenario-weighted NMSE, not pooled reference energy or mean dB',
        'integer_pcm': integer_rows, 'pcm_nmse': rates, 'analytic_nmse': analytic,
        'pcm_decision': summary(rates), 'analytic_decision': summary(analytic)}
    report_path = OUT.parent/'codes/chapters/ch11/reports/figure59_selection_scenarios.json'
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(json.dumps(record,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    fig, axes = plt.subplots(1,2,figsize=(9.5,4.9),gridspec_kw={'width_ratios':[.95,1.05]})
    for kind, offset, color, hatch in [('fir3',-.18,C_BLUE,''),('fir9',.18,C_GREEN,'//')]:
        values = [rates[scene][kind] for scene in ('single','dual')]
        xs = np.arange(2)+offset
        axes[0].bar(xs,values,width=.33,color=color,hatch=hatch,edgecolor='black',lw=.7,
                    label=f'{kind[3:]} 抽头：导出音频实测')
        ana_vals = [analytic[scene][kind] for scene in ('single','dual')]
        axes[0].scatter(xs, ana_vals,
                        marker='D',s=44,facecolors='white',edgecolors='black',zorder=4,
                        label='解析基准' if kind=='fir3' else None)
        for x, value, ana in zip(xs, values, ana_vals):
            lbl = f'{value:.3f}' if value >= 0.01 else f'{value:.1e}'
            axes[0].annotate(lbl, (x, max(value, ana)),
                             xytext=(0, 8), textcoords='offset points',
                             ha='center', fontsize=FS_SMALL)
    axes[0].set(yscale='log',ylim=(1e-4,28.0),ylabel='对齐 NMSE（无量纲，对数纵轴，越低越好）')
    axes[0].set_xticks([0,1],['单音目标\n500 Hz','双音目标\n500/1500 Hz'])
    axes[0].set_title('(a) 同一候选在不同目标下排名改变',fontsize=FS_TITLE)
    axes[0].legend(loc='upper left',fontsize=FS_SMALL)
    axes[0].grid(axis='y',ls=':',alpha=.3)
    q = np.linspace(0,1,201)
    axes[1].axvspan(.25,.75,color='0.85',alpha=.5,label='设计工作区')
    for kind,color,style,marker in [('fir3',C_BLUE,'-','s'),('fir9',C_GREEN,'--','o')]:
        loss = q*rates['single'][kind]+(1-q)*rates['dual'][kind]
        axes[1].plot(q,loss,style,color=color,lw=2,label=f'{kind[3:]} 抽头：加权误差')
        endpoints = record['pcm_decision']['endpoint_costs'][kind]
        axes[1].scatter([.25,.75],endpoints,color=color,marker=marker,s=52,zorder=5)
    crossing=record['pcm_decision']['crossing_q_single']
    value=crossing*rates['single']['fir3']+(1-crossing)*rates['dual']['fir3']
    axes[1].scatter([crossing],[value],color='black',s=36,zorder=5)
    axes[1].annotate(f'排序反转点 q ≈ {crossing:.2f}',xy=(crossing,value),xytext=(.02,.33),
        arrowprops={'arrowstyle':'->','color':'black'},fontsize=FS_SMALL)
    axes[1].set(xlim=(0,1),ylim=(0,.36),xlabel='单音目标场景权重 q（无量纲）',
               ylabel='场景加权 NMSE（无量纲，越低越好）')
    axes[1].set_title('(b) 设计工作区最坏值由两端点决定',fontsize=FS_TITLE)
    axes[1].legend(loc='lower left',fontsize=FS_SMALL)
    axes[1].grid(ls=':',alpha=.3)
    fig.suptitle('先按目标场景评分，再按部署占比排序',fontsize=FS_SUP)
    fig.tight_layout(rect=(0,0,1,.94),w_pad=2.6)
    save(fig,'fig59_selection_scenarios.png',{'AudioManifestDigest':record['audio_manifest_sha256']})


def fig_fft_signed_bins():
    """Illustrate signed full-FFT bins versus the nonnegative real FFT grid."""
    n, fs = 8, 8000
    full = np.fft.fftfreq(n, d=1 / fs) / 1000
    one_sided = np.fft.rfftfreq(n, d=1 / fs) / 1000
    assert np.array_equal(full, [0, 1, 2, 3, -4, -3, -2, -1])
    assert np.array_equal(one_sided, [0, 1, 2, 3, 4])
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.5))
    ax = axes[0]
    indices = np.arange(n)
    for k, frequency in enumerate(full):
        stem_color = C_PURPLE if k == 4 else (C_BLUE if frequency >= 0 else C_RED)
        ax.plot([k, k], [0, frequency], color=stem_color,
                lw=2, ls='-' if frequency >= 0 else '--')
    ax.scatter(indices[:4], full[:4], color=C_BLUE, marker='o', s=74,
               label='非负频点', zorder=3)
    ax.scatter(indices[5:], full[5:], color=C_RED, marker='s', s=74,
               label='负频点', zorder=3)
    ax.scatter([4], [full[4]], facecolor='white', edgecolor=C_PURPLE,
               marker='D', s=88, lw=2, label='Nyquist 点', zorder=4)
    ax.axhline(0, color='0.35', lw=.8)
    ax.set(xlim=(-.45, 7.45), ylim=(-5.0, 4.7), xticks=indices,
           xlabel='完整 FFT 数组下标 k', ylabel='有符号频率 (kHz)')
    ax.set_title('(a) 完整 FFT：高半区对应负频率', fontsize=FS_TITLE)
    ax.grid(axis='y', ls=':', alpha=.35)
    ax.legend(loc='lower left', fontsize=FS_SMALL)
    ax.annotate('k=7 对应 −1 kHz\n不是 +7 kHz', xy=(7, -1), xytext=(4.85, 2.55),
                arrowprops={'arrowstyle': '->', 'color': C_RED}, color=C_RED,
                fontsize=FS_SMALL, ha='center')
    ax.annotate('Nyquist 点\n(k=4, ±4 kHz)', xy=(4, -4), xytext=(6.15, -4.05),
                arrowprops={'arrowstyle': '->', 'color': C_PURPLE}, color=C_PURPLE,
                fontsize=FS_SMALL, ha='center', va='center')

    ax = axes[1]
    r_indices = np.arange(len(one_sided))
    for k, frequency in enumerate(one_sided):
        ax.plot([k, k], [0, frequency], color=C_PURPLE if k == 4 else C_GREEN, lw=2)
    ax.scatter(r_indices[:-1], one_sided[:-1], color=C_GREEN, marker='o',
               s=74, label='非负频点', zorder=3)
    ax.scatter([4], [one_sided[-1]], facecolor='white', edgecolor=C_PURPLE,
               marker='D', s=88, lw=2, label='Nyquist 点', zorder=4)
    ax.axhline(0, color='0.35', lw=.8)
    ax.set(xlim=(-.45, 4.45), ylim=(-.3, 4.7), xticks=r_indices,
           xlabel='实信号 rFFT 数组下标 k', ylabel='单边频率 (kHz)')
    ax.set_title('(b) rFFT：只保存非负半边', fontsize=FS_TITLE)
    ax.grid(axis='y', ls=':', alpha=.35)
    ax.legend(loc='upper left', fontsize=FS_SMALL)
    fig.suptitle('N=8（采样率 8 kHz）的完整 FFT 与 rFFT 频点下标约定', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .93), w_pad=2)
    save(fig, 'fig43_fft_frequencies.png')


def fig_fft_block_boundary():
    """Plot the actual PCM consequence of dropping overlap-add tails."""
    import wave

    root = Path(__file__).resolve().parents[1]
    manifest_path = main_audio_manifest_path(CODE_CHAPTERS)
    names = ('math_block_dry', 'math_block_linear', 'math_block_circular')
    signals = {}
    for name in names:
        with wave.open(str(main_audio_file(f'{name}.wav')), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes()) != (16000, 1, 2, 32000):
                raise ValueError(f'unexpected appendix A PCM format: {name}')
            signals[name] = np.frombuffer(wav.readframes(32000),
                                          dtype='<i2').astype(float) / 32768
    # Independent sample checks keep the diagram tied to the exported PCM.
    tolerance = 1 / 32768
    if not (abs(signals['math_block_dry'][500] - .3) <= tolerance
            and abs(signals['math_block_linear'][500] - .3) <= tolerance
            and abs(signals['math_block_linear'][620] - .18) <= tolerance
            and abs(signals['math_block_circular'][108] - .18) <= tolerance
            and abs(signals['math_block_linear'][108]) <= tolerance
            and abs(signals['math_block_circular'][620]) <= tolerance):
        raise ValueError('appendix A block PCM does not match causal impulse model')

    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.4), sharex=True, sharey=True)
    xs = np.arange(700) / 16  # samples / (16 kHz) in milliseconds
    for ax, output_name, title, color, marker in (
        (axes[0], 'math_block_linear', '(a) 线性卷积：跨块尾部保留', C_BLUE, 'o'),
        (axes[1], 'math_block_circular', '(b) 错误循环卷积：尾部回绕', C_RED, 's'),
    ):
        output = signals[output_name][:700]
        dry = signals['math_block_dry'][:700]
        for series, line_color, line_style, point, label, size, layer in (
            (dry, C_GREEN, '--', '^', '干输入脉冲', 190, 3),
            (output, color, '-', marker, '导出音频输出', 74, 4),
        ):
            nz = np.flatnonzero(abs(series) > tolerance / 2)
            ax.vlines(xs[nz], 0, series[nz], colors=line_color,
                      linestyles=line_style, linewidth=2)
            ax.scatter(xs[nz], series[nz], color=line_color, marker=point,
                       s=size, label=label, zorder=layer)
        ax.axvline(512 / 16, color=C_PURPLE, ls=':', lw=1.6,
                   label='首块末端 32 ms')
        ax.set(xlim=(0, 44), ylim=(-.025, .39),
               xlabel='相对录音起点时间 (ms)', ylabel='归一化幅度')
        ax.set_title(title, fontsize=FS_TITLE)
        ax.grid(ls=':', alpha=.3)
        ax.legend(loc='upper left', fontsize=FS_SMALL)
    axes[0].annotate('正确尾部\n38.75 ms', xy=(620 / 16, .18),
                     xytext=(38.75, .285), arrowprops={'arrowstyle': '->',
                     'color': C_BLUE}, color=C_BLUE, fontsize=FS_SMALL,
                     ha='center', va='bottom',
                     bbox=dict(fc='white', ec='none', alpha=0.88, pad=1.0))
    axes[1].annotate('错误回绕\n6.75 ms', xy=(108 / 16, .18),
                     xytext=(21.5, .135), arrowprops={'arrowstyle': '->',
                     'color': C_RED}, color=C_RED, fontsize=FS_SMALL,
                     ha='center', va='center')
    fig.suptitle('单脉冲经稀疏 121 抽头 FIR 滤波的块边界效应',
                 fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .93), w_pad=2)
    save(fig, 'fig44_fft_block_boundary.png',
         {'AudioManifestDigest': hashlib.sha256(manifest_path.read_bytes()).hexdigest()})



def fig_stft_convolution():
    """Show two independent finite-window effects, retaining all six samples."""
    source = np.array([1., 2., 3., 4., 0., 0.])
    impulse = np.array([1., 0., .5])
    window = np.array([0., .5, 1., .5])
    frame_starts = (-2, 0, 2, 4)
    denominator = np.zeros(6)
    numerators = {"identity": np.zeros(6), "fft4": np.zeros(6), "fft8_keep4": np.zeros(6)}
    for start in frame_starts:
        indices = start + np.arange(4)
        valid = (indices >= 0) & (indices < 6)
        segment = np.zeros(4)
        segment[valid] = source[indices[valid]]
        segment *= window
        filtered = {"identity": segment}
        for key, size in (("fft4", 4), ("fft8_keep4", 8)):
            filtered[key] = np.fft.irfft(np.fft.rfft(segment, n=size)
                                * np.fft.rfft(impulse, n=size), n=size)[:4]
        denominator[indices[valid]] += window[valid]**2
        for key in numerators:
            numerators[key][indices[valid]] += filtered[key][valid] * window[valid]
    if np.any(denominator <= 0):
        raise ValueError("Figure 45 needs full nonzero synthesis support")
    outputs = {key: value / denominator for key, value in numerators.items()}
    linear = np.convolve(source[:4], impulse, mode="full")
    # Hand/Fraction-derived controls; FFT roundoff is not a second evidence source.
    expected = {"identity": [1, 2, 3, 4, 0, 0], "fft4": [1, 3, 3, 4.5, 0, 1],
                "fft8_keep4": [1, 2, 3, 4.5, 0, 1]}
    for key in expected:
        if not np.allclose(outputs[key], expected[key], atol=2e-14, rtol=0):
            raise ValueError(f"Figure 45 disagrees with hand calculation: {key}")
    if not np.array_equal(linear, [1, 2, 3.5, 5, 1.5, 2]):
        raise ValueError("Figure 45 full linear convolution differs")
    report = {"schema_version": 1, "source_script": "scripts/make_figures.py",
              "source_script_sha256": source_script_digest(), "exercise": "E02-14",
              "input": source[:4].tolist(), "impulse_response": impulse.tolist(),
              "periodic_hann": window.tolist(), "hop_samples": 2,
              "frame_starts_samples": list(frame_starts), "retained_output_samples": 6,
              "synthesis_denominator": denominator.tolist(),
              "linear_full": linear.tolist(), "wola_outputs": {k: v.tolist() for k, v in outputs.items()},
              "errors_against_linear": {k: (outputs[k]-linear).tolist()
                                        for k in ("fft4", "fft8_keep4")},
              "fft8_control": "linear convolution of each windowed four-point frame; only original four-point synthesis support retained; not a complete filtering implementation",
              "randomness": "none; deterministic artificial samples",
              "amplitude_unit": "dimensionless teaching sample values, not normalized PCM"}
    report_path = CODE_CHAPTERS / "ch02/reports/figure45_stft_convolution.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+"\n")
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 7.0), sharex=True, sharey=True)
    samples = np.arange(6)
    rows = ((linear, C_BLUE, '(a) 完整线性卷积：保留六点与尾部'),
            (outputs['fft4'], C_RED, '(b) 四点逐帧乘法 + WOLA：存在圆折叠与窗有效区间误差'),
            (outputs['fft8_keep4'], C_PURPLE, '(c) 逐帧补零到8点再截回4点窗长 + WOLA'))
    for index, (ax, (values, color, title)) in enumerate(zip(axes, rows)):
        if index:
            ax.plot(samples, linear, '--', color=C_BLUE, lw=1.3,
                    marker='o', mfc='white', ms=6, label='完整线性卷积参考')
        ax.vlines(samples, 0, values, color=color, linewidth=2.5)
        ax.scatter(samples, values, color=color, marker='s' if index else 'o',
                   s=52, zorder=4, label='当前输出')
        for sample, value in zip(samples, values):
            if not index:
                offset, align = (0, 9), 'center'
            elif sample == 3:
                offset, align = (-22, -16), 'center'
            elif value == 0:
                offset, align = (10, 4), 'left'
            elif value > linear[sample]:
                offset, align = (10, 4), 'left'
            elif sample == 0:
                offset, align = (10, -12), 'left'
            elif value <= 1:
                offset, align = (10, -4), 'left'
            else:
                offset, align = (10, -14), 'left'
            ax.annotate(f'{value:g}', (sample, value), xytext=offset,
                        textcoords='offset points',
                        ha=align, color=color,
                        bbox=dict(facecolor='white', edgecolor='none', pad=.4))
        ax.set_title(title, loc='left')
        ax.axhline(0, color=C_MAIN, lw=.7)
        ax.set(xlim=(-.35, 5.45), ylim=(-.3, 7.1), ylabel='样本幅度')
        ax.set_xticks(samples)
        ax.grid(axis='y', ls=':', alpha=.3)
        if index:
            ax.legend(loc='upper left', ncol=2)
    axes[-1].set_xlabel('输出样本位置 n（六点共用同一时间原点）')
    fig.suptitle('有限窗的逐帧乘法为何不等于完整卷积', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .95), h_pad=1.3)
    save(fig, 'fig45_stft_convolution.png')


def near_planar_sensitivity():
    """Unconstrained component sensitivity for near-planar geometry, not an angular CRB."""
    heights_m = np.array([.0004, .004, .04])
    return {"heights_m": heights_m, "condition_numbers": .04 / heights_m,
            "absolute_delta_u_z": 343. * 1e-6 / heights_m,
            "mirror_delay_separation_us": 2 * heights_m * np.sqrt(.75) / 343. * 1e6}


def fig_near_planar_sensitivity():
    data = near_planar_sensitivity()
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8))
    heights_mm = data["heights_m"] * 1000
    ax = axes[0]
    ax.loglog(heights_mm, data["absolute_delta_u_z"], "o-", color=C_RED,
              lw=2, label=r"$|\Delta u_z|=c\,|\Delta\tau_z|/h$")
    for h, error, cond in zip(heights_mm, data["absolute_delta_u_z"], data["condition_numbers"]):
        if h == .4:
            offset, align, va = (8, 8), "left", "bottom"
        elif h == 4:
            offset, align, va = (10, 8), "left", "bottom"
        else:
            offset, align, va = (8, 6), "left", "bottom"
        ax.annotate(f"{error:g}\n条件数 {cond:g}", (h, error), xytext=offset,
                    textcoords="offset points", ha=align, va=va, fontsize=FS_SMALL,
                    bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.2))
    ax.set_xlim(0.25, 190)
    ax.set_ylim(.004, 6.5)
    ax.set_xticks(heights_mm, labels=["0.4", "4", "40"])
    ax.set_xlabel("第四只麦离开平面的高度 h（mm）")
    ax.set_ylabel(r"线性逆的分量变化 $|\Delta u_z|$（无量纲）")
    ax.set_title("(a) 三个几何均满秩；同为 +1 μs 扰动")
    ax.legend(loc="lower left")
    ax.grid(which="both", ls=":", alpha=.4)
    ax = axes[1]
    ax.loglog(heights_mm, data["mirror_delay_separation_us"], "o-", color=C_BLUE, lw=2)
    for h, value in zip(heights_mm, data["mirror_delay_separation_us"]):
        if h == .4:
            offset, align, va = (8, -10), "left", "top"
        elif h == 4:
            offset, align, va = (-10, 10), "right", "bottom"
        else:
            offset, align, va = (-10, 10), "right", "bottom"
        ax.annotate(f"{value:.3f} μs", (h, value), xytext=offset,
                    textcoords="offset points", ha=align, va=va, fontsize=FS_SMALL,
                    bbox=dict(fc="white", ec="none", alpha=0.92, pad=1.2))
    ax.set_xlim(0.25, 95)
    ax.set_xticks(heights_mm, labels=["0.4", "4", "40"])
    ax.set_ylim(.55, 1100)
    ax.set_xlabel("第四只麦离开平面的高度 h（mm）")
    ax.set_ylabel("上下镜像第三路 TDOA 的间隔（μs）")
    ax.set_title("(b) 镜像的时差间隔也随高度缩小")
    ax.grid(which="both", ls=":", alpha=.4)
    fig.suptitle("满秩几何的线性敏感性与镜像时差", fontsize=FS_SUP)
    fig.text(.5, .015,
             r"注：左图纵轴为法向方向余弦偏差 $|\Delta u_z|$，换算为俯仰角偏差还需乘以几何放大因子 $1/\cos\phi_{\mathrm{el}}$。",
             ha="center", fontsize=FS_SMALL)
    fig.tight_layout(rect=(0, .07, 1, .94))
    save(fig, "fig46_near_planar_sensitivity.png")


def hexagon_frequency_evidence():
    """Independently construct the hexagonal two-direction pair and profile an unknown source."""
    radius, speed = .0375, 343.
    beta = speed / (8000 * np.sqrt(3) * radius)
    x = np.sqrt(1 - beta * beta)
    directions = np.array([[x, beta], [x, -beta]])
    alpha = np.arange(6) * np.pi / 3
    positions = radius * np.column_stack([np.cos(alpha), np.sin(alpha)])
    theta = np.rad2deg(np.arctan2(directions[:, 0], directions[:, 1]))
    grid = np.linspace(0, 180, 1801)
    look = np.column_stack([np.sin(np.deg2rad(grid)), np.cos(np.deg2rad(grid))])
    baselines = positions - positions[0]
    powers, residuals, phase_ratios = {}, {}, {}
    for frequency in (4000, 8000):
        a = np.exp(2j * np.pi * frequency / speed * (baselines @ directions.T))
        scanned = np.exp(2j * np.pi * frequency / speed * (baselines @ look.T))
        powers[frequency] = np.abs(a[:, 0].conj() @ scanned / 6) ** 2
        inner = np.vdot(a[:, 1], a[:, 0])
        coefficient = inner / np.vdot(a[:, 1], a[:, 1])
        difference = a[:, 0] - coefficient * a[:, 1]
        residuals[frequency] = float(np.vdot(difference, difference).real / 6)
        phase_ratios[frequency] = a[:, 1] / a[:, 0]
    return {"positions_m": positions, "directions": directions, "angles_deg": theta,
            "grid_deg": grid, "power_coherence": powers,
            "wrong_direction_residual": residuals, "relative_ratios": phase_ratios}


def fig_hexagon_multifrequency():
    data = hexagon_frequency_evidence()
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 5.3))
    ax = axes[0]
    positions = data["positions_m"] * 1000
    ax.scatter(positions[:, 0], positions[:, 1], s=70, color=C_MAIN, zorder=4)
    for m, (x, y) in enumerate(positions):
        offset = (5, -14) if m == 5 else (-18, -14) if m == 4 else (-6, 6) if m == 2 else (5, 6)
        ha = "right" if m == 2 else "left"
        ax.annotate(f"m={m}", (x, y), xytext=offset, textcoords="offset points", ha=ha, fontsize=FS_SMALL)
    for i, (direction, color) in enumerate(zip(data["directions"], (C_BLUE, C_RED))):
        ax.annotate("", xy=55 * direction, xytext=(0, 0),
                    arrowprops={"arrowstyle": "->", "color": color, "lw": 2})
        tx = 57 * direction[0] + 4
        ty = 57 * direction[1] + (3 if i == 0 else -3)
        vec_lbl = r"$\vec{u}$" if i == 0 else r"$\vec{v}$"
        ax.text(tx, ty,
                f"{vec_lbl}\n{data['angles_deg'][i]:.2f}°",
                color=color, ha="left", va="bottom" if i == 0 else "top", fontsize=FS_SMALL)
    ax.plot([0, 0], [0, 60], ":", color=".5")
    ax.text(3, 56, "+y，θ=0°", ha="left", va="top", fontsize=FS_SMALL)
    ax.set_xlim(-50, 84)
    ax.set_ylim(-62, 72)
    ax.set_aspect("equal")
    ax.set_xlabel("x（mm）")
    ax.set_ylabel("y（mm）")
    ax.set_title("(a) 相同六麦与两个水平方向")
    ax.grid(ls=":", alpha=.3)
    ax = axes[1]
    for f, color in ((4000, C_BLUE), (8000, C_ORANGE)):
        ax.plot(data["grid_deg"], data["power_coherence"][f], color=color,
                lw=1.8, ls="-" if f == 4000 else "--", label=f"{f // 1000} kHz")
    for angle in data["angles_deg"]:
        ax.axvline(angle, ymax=0.86, color=".45", ls="--", lw=.9)
    ax.scatter(data["angles_deg"], [1, 1], color=C_ORANGE, zorder=5)
    ax.scatter(data["angles_deg"], [1, 1 / 9], color=C_BLUE, zorder=6)
    ax.set_xlim(0, 180)
    ax.set_ylim(-.03, 1.32)
    ax.set_xticks([0, 45, 90, 135, 180])
    ax.set_xlabel("候选方位角 θ（°，从 +y 向 +x）")
    ax.set_ylabel(r"归一化流形相干功率 $\rho_f^2$（无量纲）")
    ax.set_title("(b) 允许每频未知公共复幅度")
    ax.text(.5, .96, r"$\vec{v}$ 处：8 kHz = 1；4 kHz = 1/9", transform=ax.transAxes,
            ha="center", va="top", fontsize=FS_SMALL,
            bbox=dict(fc="white", ec="#DDD8CE", alpha=0.95, boxstyle="round,pad=0.25"))
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(.77, .055),
               ncol=2, frameon=False, fontsize=FS_SMALL)
    ax.grid(ls=":", alpha=.3)
    fig.suptitle("第二个频率怎样消除单频空间混叠歧义", fontsize=FS_SUP)
    fig.text(.5, .015, "半径37.5 mm、c=343 m/s、各向同性远场相位模型。错误方向残差为1−相干功率。",
             ha="center", fontsize=FS_SMALL)
    fig.tight_layout(rect=(0, .16, 1, .94))
    save(fig, "fig47_hexagon_multifrequency.png")



def focus_noise_example():
    """Independent two-sensor focused covariance oracle, not a CSSM implementation."""
    a = np.ones(2)
    matrices = (np.eye(2), np.array([[2., -1.], [-1., 2.]]))
    observation = np.outer(a, a)+np.eye(2)
    focused = sum(t@observation@t.T for t in matrices)/2
    noise = sum(t@t.T for t in matrices)/2
    axes = np.column_stack((a/np.sqrt(2), np.array([1., -1.])/np.sqrt(2)))
    powers = np.diag(axes.T@focused@axes)
    noise_powers = np.diag(axes.T@noise@axes)
    whitened_powers = powers/noise_powers
    return focused, noise, powers, noise_powers, whitened_powers


def fig_focus_noise():
    focused, noise, powers, noise_powers, white = focus_noise_example()
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.7))
    x = np.arange(2)
    axes[0].bar(x-.17, noise_powers, .34, color=C_ORANGE, hatch="//", edgecolor="#1E242B", lw=0.5, label="聚焦后噪声")
    axes[0].bar(x+.17, powers, .34, color=C_BLUE, edgecolor="#1E242B", lw=0.5, label="信号＋噪声")
    for i, (n, total) in enumerate(zip(noise_powers, powers)):
        axes[0].text(i-.17, n+.12, f"{n:g}", ha="center", fontsize=FS_SMALL)
        axes[0].text(i+.17, total+.12, f"{total:g}", ha="center", fontsize=FS_SMALL)
    axes[0].set_ylim(0, 6.4)
    axes[0].set_ylabel("单位方向上的功率（归一化单位）")
    axes[0].set_title("(a) 普通特征分解把噪声轴选成主轴")
    axes[0].legend(loc="upper left", fontsize=FS_SMALL)
    white_noise = np.ones(2)
    axes[1].bar(x-.17, white_noise, .34, color=C_ORANGE, hatch="//", edgecolor="#1E242B", lw=0.5, label="白化后噪声")
    axes[1].bar(x+.17, white, .34, color=C_BLUE, edgecolor="#1E242B", lw=0.5, label="白化后信号＋噪声")
    for i, (n, total) in enumerate(zip(white_noise, white)):
        axes[1].text(i-.17, n+.08, f"{n:g}", ha="center", fontsize=FS_SMALL)
        axes[1].text(i+.17, total+.08, f"{total:g}", ha="center", fontsize=FS_SMALL)
    axes[1].axhline(1, color=".4", ls="--", lw=1)
    axes[1].set_ylim(0, 4.2)
    axes[1].set_ylabel("白化后的功率（无量纲）")
    axes[1].set_title("(b) 用真实噪声协方差白化后恢复目标轴")
    axes[1].legend(loc="upper right", fontsize=FS_SMALL)
    for ax in axes:
        ax.set_xticks(x, ["目标轴\n" + r"$\vec{a}/\sqrt{2}$", "纯噪声轴\n" + r"$\vec{q}/\sqrt{2}$"])
        ax.grid(axis="y", ls=":", alpha=.3)
        ax.set_axisbelow(True)
    fig.suptitle("满足导向映射，也可能把白噪声变成有色噪声", fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .93))
    save(fig, "fig48_focus_noise.png")


def coherent_frequency_example():
    """Analytic population phasors with source power normalized to one per tone."""
    m = np.arange(4)
    a1 = np.exp(-.5j*np.pi*m)
    a2 = np.exp(.5j*np.pi*m)
    low = a1-1j*a2
    high_raw = -1j*low  # Includes the shared twelve-sample propagation delay.
    high_focus = high_raw[[0, 3, 2, 1]]
    outer = lambda z: np.outer(z, z.conj())
    matrices = (outer(low), outer(high_raw), (outer(low)+outer(high_raw))/2,
                (outer(low)+outer(high_focus))/2)
    return [np.linalg.eigvalsh(r) for r in matrices]


def fig_coherent_frequency_rank():
    """1×3 子空间旋转对齐去相干直观对比：单频秩 1 → 未聚焦仍秩 1 → 酉聚焦旋转恢复秩 2。"""
    spectra = [np.maximum(s[::-1], 0.0) for s in coherent_frequency_example()]
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 4.5), sharey=True, layout="constrained")
    x = np.arange(4)

    # (a) 单频协方差：1 kHz 与 3 kHz 均退化为秩 1
    ax0 = axes[0]
    ax0.bar(x - 0.17, spectra[0], 0.32, color=C_BLUE, edgecolor=C_MAIN, lw=0.6, label="1 kHz")
    ax0.bar(x + 0.17, spectra[1], 0.32, color=C_ORANGE, hatch="//", edgecolor=C_MAIN, lw=0.6, label="3 kHz")
    ax0.text(0, spectra[0][0] + 0.25, "8.0", ha="center", va="bottom", fontsize=FS_SMALL, fontweight="semibold")
    ax0.text(2.15, 5.2, "两相干源合为一维\n单频均退化为秩 1", ha="center", va="center",
             fontsize=FS_SMALL, color=C_RED,
             bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.85, boxstyle="round,pad=0.28"))
    ax0.set_title("(a) 单频协方差（秩 = 1）", fontsize=FS_TITLE)
    ax0.legend(loc="upper right", fontsize=FS_SMALL)

    # (b) 未聚焦直接跨频平均：依然为秩 1
    ax1 = axes[1]
    ax1.bar(x, spectra[2], 0.52, color=C_RED, hatch="xx", edgecolor=C_MAIN, lw=0.6, alpha=0.88)
    ax1.text(0, spectra[2][0] + 0.25, "8.0", ha="center", va="bottom", fontsize=FS_SMALL, fontweight="semibold")
    ax1.text(2.15, 5.2, "跨频相位未对齐\n直接平均仍为秩 1", ha="center", va="center",
             fontsize=FS_SMALL, color=C_RED,
             bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.85, boxstyle="round,pad=0.28"))
    ax1.set_title("(b) 未聚焦跨频平均（仍秩 1）", fontsize=FS_TITLE)

    # (c) 酉聚焦旋转对齐后跨频平均：恢复秩 2
    ax2 = axes[2]
    ax2.bar(x, spectra[3], 0.52, color=C_GREEN, edgecolor=C_MAIN, lw=0.6)
    for i in range(2):
        ax2.text(i, spectra[3][i] + 0.25, f"{spectra[3][i]:g}", ha="center", va="bottom",
                 fontsize=FS_SMALL, fontweight="semibold", color=C_GREEN)
    ax2.annotate("酉聚焦对齐 3 kHz 阵元\n双频源比正交（−j vs +j）\n→ 秩 1 恢复至秩 2",
                 xy=(1.22, 3.70), xytext=(2.20, 7.25),
                 ha="center", va="center", fontsize=FS_SMALL, color=C_GREEN,
                 bbox=dict(fc=TINT_GREEN, ec=C_GREEN, lw=0.9, boxstyle="round,pad=0.28"),
                 arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.2, connectionstyle="arc3,rad=0.14"))
    ax2.set_title("(c) 酉聚焦旋转后平均（秩 = 2）", fontsize=FS_TITLE)

    for idx, ax in enumerate(axes):
        ax.set_xticks(x, ["λ₁", "λ₂", "λ₃", "λ₄"])
        ax.set_xlabel("降序协方差特征值")
        ax.set_ylim(0, 9.8)
        ax.grid(axis="y", ls=":", alpha=0.35)
        ax.set_axisbelow(True)
        if idx == 0:
            ax.set_ylabel("按单源功率归一的特征值")

    fig.suptitle("双频相干去相干对比：子空间酉聚焦旋转使跨频平均秩由 1 升至 2", fontsize=FS_SUP)
    save(fig, "fig49_coherent_frequency_rank.png")


def fig_derivative_constraints():
    """Analytic complex responses and expected powers for derivative constraints."""
    phi = np.linspace(.001, .5, 500)
    specs = (
        ("单约束", r"[4,2,1]^\top/7", (4*np.exp(-1j*phi)+2+np.exp(1j*phi))/7, C_BLUE, "-"),
        ("零导数约束", r"[4,5,4]^\top/13", (8*np.cos(phi)+5)/13, C_ORANGE, "--"),
    )
    fig = plt.figure(figsize=(9.4, 6.8))
    grid = fig.add_gridspec(2, 2, height_ratios=(1.22, 1))
    complex_ax, error_ax, power_ax = fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1]), fig.add_subplot(grid[1, :])
    for name, lbl, response, color, style in specs:
        full_lbl = rf"{name} $\vec{{w}}={lbl}$"
        complex_ax.plot(response.real, response.imag, style, color=color, lw=2.0, label=full_lbl)
        error_ax.semilogy(phi, abs(response-1)**2, style, color=color, lw=2.0, label=name)
    complex_ax.plot([1], [0], marker="*", color=C_GREEN, ms=10, ls="none", label=r"单位复响应 $1+0\mathrm{j}$")
    for frequency, phase in ((1000, .1), (3000, .3)):
        ordinary = (4*np.exp(-1j*phase)+2+np.exp(1j*phase))/7
        constrained = (8*np.cos(phase)+5)/13
        complex_ax.scatter([ordinary.real, constrained.real], [ordinary.imag, 0],
                           c=[C_BLUE, C_ORANGE], s=32, zorder=5)
        offset = (-12, -2) if frequency == 1000 else (-10, 6)
        va = "center" if frequency == 1000 else "bottom"
        complex_ax.annotate(f"{frequency//1000} kHz", (ordinary.real, ordinary.imag),
                            xytext=offset, textcoords="offset points", ha="right", va=va,
                            color=C_BLUE, bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.8))
        complex_ax.annotate(f"{frequency//1000} kHz", (constrained.real, 0),
                            xytext=(-3 if frequency == 1000 else 0, 8),
                            textcoords="offset points", ha="center", va="bottom",
                            color=C_ORANGE, bbox=dict(fc="white", ec="none", alpha=0.88, pad=0.6))
        error_ax.axvline(phase, color=".6", ls=":", alpha=.6)
    complex_ax.set(xlabel="复响应实部", ylabel="复响应虚部", xlim=(0.885, 1.015), ylim=(-.395, .072),
                   title="(a) 幅度相近，复响应仍有差别")
    complex_ax.legend(loc="lower right", fontsize=FS_SMALL, framealpha=0.95)
    complex_ax.grid(ls=":", alpha=.3)
    error_ax.set(xlabel=r"相位步长 $\phi$（rad）", ylabel=r"复响应误差 $|B(\phi)-1|^2$",
                 title="(b) 一阶平坦是局部性质")
    error_ax.grid(ls=":", alpha=.3)
    error_ax.legend(loc="lower right")
    phases = np.array([.1, .3])
    single = (4*np.exp(-1j*phases)+2+np.exp(1j*phases))/7
    constrained = (8*np.cos(phases)+5)/13
    target_error = .08**2/2*np.array([np.sum(abs(single-1)**2), np.sum(abs(constrained-1)**2)])
    noise_expected = .02**2*np.array([4/7, 10/13])
    unit = 1e-4
    x = np.arange(2)
    power_ax.bar(x, noise_expected/unit, color=".75", edgecolor="#1E242B", lw=0.5, label="噪声期望功率")
    power_ax.bar(x, target_error/unit, bottom=noise_expected/unit,
                 color=C_PURPLE, hatch="//", edgecolor="#1E242B", lw=0.5, label="干净目标失真功率")
    for index, value in enumerate((noise_expected+target_error)/unit):
        power_ax.text(index, value+.08, f"总误差期望 {value:.2f}", ha="center")
    power_ax.annotate("失真 0.60", xy=(0.40, float((noise_expected[0]+0.5*target_error[0])/unit)),
                      xytext=(0.50, 2.05), ha="center", va="center",
                      color=C_PURPLE, fontsize=FS_SMALL,
                      bbox=dict(fc="white", ec=C_PURPLE, lw=0.65, alpha=0.94, pad=1.6),
                      arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.2))
    power_ax.annotate("失真 0.024（↓25×）",
                      xy=(0.60, float((noise_expected[1]+0.5*target_error[1])/unit)),
                      xytext=(0.66, 3.88), ha="center", va="center",
                      color=C_PURPLE, fontsize=FS_SMALL,
                      bbox=dict(fc="white", ec=C_PURPLE, lw=0.65, alpha=0.94, pad=1.6),
                      arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.2))
    power_ax.set(xticks=x, xticklabels=[r"单约束 $\vec{w}=[4,2,1]^\top/7$", r"零导数约束 $\vec{w}=[4,5,4]^\top/13$"],
                 ylabel=r"功率／$10^{-4}$", ylim=(0, 4.55), title="(c) 目标更接近参考，噪声代价仍须单算")
    power_ax.legend(loc="upper left", ncol=2)
    power_ax.grid(axis="y", ls=":", alpha=.3)
    power_ax.set_axisbelow(True)
    fig.suptitle("导数约束：复响应平坦与输出噪声的取舍", fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .94))
    save(fig, "fig50_derivative_constraints.png")


def fig_omlsa_probability():
    """Bayes posterior and given-conditional-gain combination only, §5.7.2."""
    gamma = np.linspace(0, 10, 501)
    xi, present_gain, absent_gain = 3., .8, .1
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.2))
    for q, color, style in ((.5, C_BLUE, "-"), (.2, C_ORANGE, "-.")):
        posterior = 1/(1+q/(1-q)*(1+xi)*np.exp(-gamma*xi/(1+xi)))
        gain = np.exp(posterior*np.log(present_gain)+(1-posterior)*np.log(absent_gain))
        axes[0].plot(gamma, posterior, style, color=color, lw=2.0, label=rf"无语音先验 $q_0={q}$")
        axes[1].plot(gamma, gain, style, color=color, lw=2.0, label=rf"几何组合，$q_0={q}$")
        at_four = 1/(1+q/(1-q)*(1+xi)*np.exp(-4*xi/(1+xi)))
        axes[0].scatter([4], [at_four], color=color, zorder=5)
        axes[1].scatter([4], [np.exp(at_four*np.log(.8)+(1-at_four)*np.log(.1))], color=color, zorder=5)
        if q == .5:
            arithmetic = posterior*present_gain+(1-posterior)*absent_gain
            axes[1].plot(gamma, arithmetic, color=C_BLUE, ls="--", lw=1.8, label=r"算术对照，$q_0=0.5$")
    axes[0].set(ylabel=r"后验存在概率 $p_s$", title="(a) 从似然与先验得到后验", ylim=(0, 1.05))
    axes[1].set(ylabel="幅度增益（无量纲）", title="(b) 给定条件增益的组合", ylim=(-0.06, .92))
    for ax in axes:
        ax.set_xlabel(r"后验信噪比 $\gamma=|Y|^2/\hat{\lambda}_d$（线性）")
        ax.axvline(4, color=".6", ls=":", alpha=.7)
        ax.legend(loc="lower right", handlelength=1.6, borderpad=0.32,
                  labelspacing=0.28, borderaxespad=0.35)
        ax.grid(ls=":", alpha=.3)
    fig.suptitle("语音存在概率与对数谱增益组合", fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .93))
    save(fig, "fig51_omlsa_probability.png")


def fig_affine_projection_geometry():
    """Geometry from non-collinear start w^(0)=(0, 0.45): NLMS vs APA."""
    fig, ax = plt.subplots(figsize=(7.8, 5.8), layout='constrained')
    x = np.linspace(-0.08, 0.72, 400)
    ax.plot(x, 1.25 - 2 * x, color=C_BLUE, lw=2.1, ls='-',
            label=r"当前约束：$2w_0+w_1=5/4$")
    ax.axvline(0.5, color=C_GREEN, lw=2.1, ls='--',
               label=r"上一约束：$w_0=1/2$")

    w0 = (0.0, 0.45)
    w_nlms = (0.32, 0.61)     # 1-step NLMS (K=1, delta=0): orthogonal projection
    w_apa_reg = (0.325, 0.525)  # 1-step APA (K=2, delta=1)
    h_star = (0.50, 0.25)     # 1-step APA (K=2, delta=0): exact intersection

    points = [
        (w_nlms[0], w_nlms[1], C_ORANGE, 'o', '-', r"1 步 NLMS（$K=1,\ \delta=0$）：$(0.32,\ 0.61)$"),
        (w_apa_reg[0], w_apa_reg[1], C_PURPLE, 's', '--', r"1 步 APA 正则（$K=2,\ \delta=1$）：$(0.33,\ 0.53)$"),
        (h_star[0], h_star[1], C_RED, '^', '-', r"1 步 APA（$K=2,\ \delta=0$）：$\vec{h}^\star=(0.50,\ 0.25)$"),
    ]
    for px, py, color, marker, style, label in points:
        ax.annotate('', xy=(px, py), xytext=w0,
                    arrowprops=dict(arrowstyle='-|>', color=color, lw=2.0,
                                    ls=style, shrinkA=4, shrinkB=5, mutation_scale=13))
        ax.scatter([px], [py], color=color, marker=marker, s=82,
                   edgecolor=C_MAIN, lw=0.8, zorder=6, label=label)

    # Right-angle square marker at NLMS orthogonal projection foot (0.32, 0.61)
    u_norm = np.array([-2.0, -1.0]) / np.sqrt(5.0)  # back toward w0
    u_line = np.array([1.0, -2.0]) / np.sqrt(5.0)   # down-right along 2w0+w1=5/4
    sq = 0.032
    foot = np.array(w_nlms)
    ra = np.vstack([foot + sq * u_norm, foot + sq * (u_norm + u_line), foot + sq * u_line])
    ax.plot(ra[:, 0], ra[:, 1], color=C_ORANGE, lw=1.3, zorder=5)

    ax.scatter([w0[0]], [w0[1]], color=C_MAIN, marker='D', s=58, zorder=7,
               label=r"初始权重 $\vec{w}^{(0)}=(0.00,\ 0.45)$")
    ax.text(w0[0] - 0.02, w0[1] - 0.055, r"$\vec{w}^{(0)}$", ha='right', va='top',
            color=C_MAIN, fontsize=FS_LABEL, fontweight='bold')
    ax.text(w_nlms[0] - 0.045, w_nlms[1] + 0.015, "NLMS 正交投影\n(0.32, 0.61)",
            ha='right', va='bottom', color=C_ORANGE, fontsize=FS_SMALL)
    ax.text(h_star[0] + 0.022, h_star[1] + 0.015, r"$\vec{h}^\star=(0.50,\ 0.25)$" + "\nAPA 一步直达",
            ha='left', va='bottom', color=C_RED, fontsize=FS_SMALL)
    ax.annotate(r"NLMS $\|\vec{w}-\vec{h}^\star\|_2\approx 0.40$", xy=(0.41, 0.43), xytext=(0.535, 0.46),
                ha='left', va='center', color=C_BLUE, fontsize=FS_SMALL,
                arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=1.1))

    ax.set(xlim=(-0.10, 0.78), ylim=(0.12, 0.76),
           xlabel=r"第 0 抽头 $w_0$", ylabel=r"第 1 抽头 $w_1$", aspect='equal')
    ax.grid(ls=':', alpha=.35)
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 1.02), ncol=2, fontsize=FS_SMALL)
    fig.suptitle('仿射投影几何：单约束正交投影（NLMS）与双约束直达交点（APA）', fontsize=FS_SUP)
    save(fig, 'fig52_affine_projection_geometry.png')


def fig_affine_projection_learning():
    """Plot generated same-input truth and actual PCM scores, never resimulate."""
    manifest_path = CODE_CHAPTERS / 'ch06/apa_audio/MANIFEST.json'
    manifest = json.loads(manifest_path.read_text())
    for name, digest in manifest['source_sha256'].items():
        if hashlib.sha256((Path(__file__).resolve().parents[1]/name).read_bytes()).hexdigest() != digest:
            raise ValueError('APA figure source SHA is stale: '+name)
    for name, record in manifest['files'].items():
        if hashlib.sha256((manifest_path.parent/name).read_bytes()).hexdigest() != record['sha256']:
            raise ValueError('APA figure WAV SHA is stale: '+name)
    experiment = manifest['experiment']
    p = experiment['parameters']
    if (p['training_interval_samples'] != [0, 24000] or p['holdout_interval_samples'] != [24000, 32000]
            or p['step_size'] != .2 or p['regularization'] != .001 or p['seed'] != 20261001):
        raise ValueError('APA plotted experiment differs from the declared fixed model')
    colors = {1: C_BLUE, 2: C_ORANGE, 4: C_PURPLE}
    styles = {1: '-', 2: '--', 4: '-.'}
    markers = {1: 'o', 2: 's', 4: '^'}
    names = {1: 'NLMS（K=1）', 2: 'APA（K=2）', 4: 'APA（K=4）'}
    fig = plt.figure(figsize=(9.5, 7.2))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.1, 1])
    axes = [fig.add_subplot(grid[0, 0]), fig.add_subplot(grid[0, 1])]
    for ax, condition, title in zip(axes, ('noiseless', 'noisy'), ('(a) 无观测噪声：路径辨识', '(b) 观测噪声 σ=0.003：系数噪声')):
        for order in (1, 2, 4):
            trace = experiment['conditions'][condition][str(order)]['trace']
            time = np.array([item['state_after_samples'] for item in trace])/16000
            error = np.array([item['relative_path_error'] for item in trace])
            step_mk = max(1, len(time) // 10)
            ax.semilogy(time, np.where(error > 0, error, np.nan),
                        color=colors[order], ls=styles[order], marker=markers[order],
                        markevery=step_mk, ms=4.5, lw=1.7, label=names[order])
        ax.axvline(1.5, color='.4', ls=':', lw=1.3, label='1.5 s后冻结')
        ax.set(xlabel='状态时刻（s）', ylabel=r'相对路径误差 $\|\vec{w}-\vec{h}\|_2/\|\vec{h}\|_2$', title=title,
               xlim=(0, 2.02), ylim=(1e-17, 2) if condition == 'noiseless' else (1e-3, 2))
        ax.grid(ls=':', alpha=.3)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(.5, .94),
               ncol=4, fontsize=FS_SMALL)
    ax = fig.add_subplot(grid[1, :])
    x = np.arange(3)
    methods = experiment['conditions']['noisy']
    clean = [methods[str(k)]['holdout_float']['clean_echo_prediction_error_mse'] for k in (1, 2, 4)]
    total = [methods[str(k)]['holdout_float']['total_prior_residual_mse'] for k in (1, 2, 4)]
    pcm = [manifest['pcm_measurements']['powers'][key]['mean_square'] for key in ('nlms_residual', 'apa2_residual', 'apa4_residual')]
    ax.bar(x - .17, np.asarray(clean)/1e-6, width=.32, color=C_GREEN,
           edgecolor='#1E242B', lw=0.6, label='干净回声预测误差 MSE')
    ax.bar(x + .17, np.asarray(total)/1e-6, width=.32, color=C_RED, hatch='//',
           edgecolor='#1E242B', lw=0.6, alpha=0.88, label='总先验残差 MSE')
    ax.scatter(x + .17, np.asarray(pcm)/1e-6, s=64, marker='D', facecolor='white',
               edgecolor='#1E242B', lw=1.2, zorder=5, label='导出音频实测')
    noise = methods['1']['holdout_float']['observation_noise_mse']
    ax.axhline(noise/1e-6, color='.3', ls=':', lw=1.3, label='观测噪声底 MSE')
    ax.set(xticks=x, xticklabels=[names[k] for k in (1, 2, 4)], ylabel=r'MSE／$10^{-6}$',
           title='(c) 冻结留出窗 (1.5–2.0 s)：噪声下阶数越高误差越大',
           ylim=(0, max(max(clean), max(total), max(pcm))/1e-6*1.38))
    ax.grid(axis='y', ls=':', alpha=.3)
    ax.set_axisbelow(True)
    ax.legend(fontsize=FS_SMALL, ncol=2, loc='upper left')
    fig.suptitle('有色参考下的收敛与噪声代价', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .88))
    save(fig, 'fig53_affine_projection_learning.png', {'AudioManifestDigest': hashlib.sha256(manifest_path.read_bytes()).hexdigest()})


def fig_mint_noise_tradeoff():
    """Known sparse-path inverse: analytic coefficient sweep and actual PCM."""
    from codes.chapters.ch07.core.mint_teaching import regularized_weights
    from codes.chapters.ch07.examples.mint_teaching_demo import check_assets
    asset_root = CODE_CHAPTERS / 'ch07/mint_audio'
    manifest = check_assets(asset_root, replay=True)
    differences = np.logspace(-4, 0, 241)
    exact = np.array([regularized_weights(.5, .5-d, 0) for d in differences])
    regularized = np.array([regularized_weights(.5, .5-d, .0001) for d in differences])
    fig, axes = plt.subplots(3, 1, figsize=(8.8, 10.6), layout='constrained')
    for weights, color, style, label in (
            (exact, C_BLUE, '-', r'精确逆，$\varepsilon_{\mathrm{MINT}}=0$'),
            (regularized, C_ORANGE, '--', r'直达约束正则，$\varepsilon_{\mathrm{MINT}}=10^{-4}$')):
        norm = np.sum(weights**2, axis=1)
        reflection = .5*weights[:, 0]+(.5-differences)*weights[:, 1]
        axes[0].loglog(differences, norm, color=color, ls=style, lw=2, label=label)
        axes[1].semilogx(differences, abs(reflection), color=color, ls=style, lw=2)
    for ax in axes[:2]:
        ax.axvline(.01, color=C_PURPLE, ls=':', lw=1.3)
        ax.set_xlabel('反射系数差 |a−b|（无量纲），a=0.5')
        ax.grid(ls=':', alpha=.4)
    axes[0].set_ylabel('理论噪声增益 ‖u‖²（无量纲）')
    axes[0].set_title('(a) 后路径等方差独立噪声：精确逆可放大噪声')
    axes[0].legend(loc='upper right', fontsize=FS_SMALL)
    axes[0].scatter([.01, .01], [4901, 545], c=[C_BLUE, C_ORANGE],
                    marker='o', edgecolors='white', zorder=5)
    axes[0].annotate('路径接近共零点：\n精确逆将底噪放大千万倍',
                     xy=(1.5e-4, 2.2e7), xytext=(1.5e-3, 1.0e7),
                     ha='left', va='center', fontsize=FS_SMALL, color=C_BLUE,
                     bbox=dict(fc='white', ec=C_BLUE, lw=0.65, alpha=0.94, pad=1.8),
                     arrowprops=dict(arrowstyle='->', color=C_BLUE, lw=1.2))
    axes[1].set_ylabel('剩余反射幅度 |a u₁+b u₂|')
    axes[1].set_ylim(-.025, .53)
    axes[1].set_title('(b) 正则保留部分反射；直接项系数 u₁+u₂=1')
    axes[1].scatter([.01], [.33], c=C_ORANGE, marker='o', edgecolors='white', zorder=5)
    axes[1].annotate('|a−b|=0.01：剩余反射 0.33', xy=(.01, .33),
                     xytext=(.04, .40), fontsize=FS_SMALL,
                     arrowprops=dict(arrowstyle='->', color=C_ORANGE))
    keys = ('well_exact', 'near_exact', 'near_regularized')
    expected = [manifest['parameters']['designs'][key]['population_total_reference_mse'] for key in keys]
    actual = [manifest['samples'][key]['pcm_measurements']['total_reference_mse_per_channel'][0]
              for key in keys]
    x = np.arange(3)
    axes[2].bar(x, expected, .44, color=C_BLUE, edgecolor=C_MAIN, lw=0.7, alpha=0.86,
                label='理论总误差（反射残差＋噪声）')
    axes[2].scatter(x, actual, s=78, marker='o', facecolor=C_ORANGE, edgecolor=C_MAIN,
                    lw=1.1, zorder=5, label='导出音频实测 MSE')
    axes[2].set_yscale('log')
    axes[2].set_xticks(x, ['分离系数，精确逆\n(0.5, −0.5)',
                         '接近系数，精确逆\n(0.5, 0.49)', '接近系数，正则逆\n(0.5, 0.49)'])
    axes[2].set_ylabel('相对共同参考的 MSE')
    axes[2].set_title('(c) 三种工况下的输出总均方误差对比')
    axes[2].legend(loc='upper left', fontsize=FS_SMALL)
    axes[2].set_ylim(1e-7, 3e-2)
    axes[2].grid(axis='y', ls=':', alpha=.4)
    fig.suptitle('已知两稀疏路径的逆滤波与噪声代价', fontsize=FS_SUP)
    save(fig, 'fig54_mint_noise_tradeoff.png', {
        'AudioManifestDigest': hashlib.sha256((asset_root/'MANIFEST.json').read_bytes()).hexdigest()})


def fig_mask_representation():
    """Known complex phasors and separately labelled actual PCM errors."""
    from codes.chapters.ch08.examples.mask_representation_demo import check_assets
    asset_root = CODE_CHAPTERS/'ch08/mask_audio'
    manifest = check_assets(asset_root, replay=True)
    fig = plt.figure(figsize=(8.8, 7.8), layout='constrained')
    grid = fig.add_gridspec(2, 2, height_ratios=(1.15, 1))
    axes = [fig.add_subplot(grid[0, index]) for index in range(2)]
    bottom = fig.add_subplot(grid[1, :])
    for index, ax in enumerate(axes):
        ax.axhline(0, color='#bbbbbb', lw=.8)
        ax.axvline(0, color='#bbbbbb', lw=.8)
        ax.set_aspect('equal')
        ax.set_xlim(-.025, .135); ax.set_ylim(-.025, .14)
        ax.set_xlabel('实部（数字幅度）'); ax.set_ylabel('虚部（数字幅度）')
        ax.grid(ls=':', alpha=.4)
    phasors = ((.02+0j, .1+0j, .02+0j), (.1+.1j, .1j, .05+.05j))
    for index, (ax, values) in enumerate(zip(axes, phasors)):
        mixture, target, real = values
        y_shifts = (0.008, 0.0, -0.008) if index == 0 else (0.0, 0.0, 0.0)
        for (point, color, style), dy in zip(
            ((mixture, '#777777', '--'), (target, C_BLUE, '-'), (real, C_RED, ':')),
            y_shifts,
        ):
            ax.annotate('', xy=(point.real, point.imag + dy), xytext=(0, dy),
                        arrowprops=dict(arrowstyle='->', color=color, lw=2, linestyle=style))
        ax.scatter([target.real], [target.imag], marker='o', s=70, facecolors='none', edgecolors=C_GREEN, lw=2, zorder=6)
    axes[0].set_title('(a) 500 Hz：实掩码需要增益 5')
    axes[0].text(.018, .024, '混合＝有界实输出\n0.02（微移示意）', color=C_RED, fontsize=FS_SMALL)
    axes[0].text(.098, .053, '目标＝无界实输出\n＝复数理想输出\n0.1', ha='center', color=C_BLUE, fontsize=FS_SMALL)
    axes[1].set_title('(b) 1250 Hz：还需旋转相位')
    # 从 0.1j 向混合射线上的实输出 0.05+0.05j 引垂直投影虚线与直角记号
    axes[1].plot([0.0, 0.05], [0.10, 0.05], color=C_PURPLE, ls=':', lw=1.6, zorder=4)
    sq_m = 0.009
    u_along = np.array([1.0, 1.0]) / np.sqrt(2.0)
    u_perp = np.array([-1.0, 1.0]) / np.sqrt(2.0)
    foot_m = np.array([0.05, 0.05])
    ra_m = np.vstack([foot_m + sq_m * u_along,
                      foot_m + sq_m * (u_along + u_perp),
                      foot_m + sq_m * u_perp])
    axes[1].plot(ra_m[:, 0], ra_m[:, 1], color=C_PURPLE, lw=1.1, zorder=4)
    axes[1].text(.101, .112, '混合\n' + r'$0.1+0.1\mathrm{j}$', ha='center', color='#555555', fontsize=FS_SMALL)
    axes[1].text(.066, .047, '两种实输出\n' + r'$0.05+0.05\mathrm{j}$', color=C_RED, fontsize=FS_SMALL)
    axes[1].text(.002, .112, '目标＝复数理想输出\n' + r'$0.1\mathrm{j}$', color=C_BLUE, fontsize=FS_SMALL)
    keys = ('bounded_real', 'unbounded_real', 'complex_oracle')
    theory = [manifest['parameters']['analytic_steady_mse'][key] for key in keys]
    pcm = [manifest['samples'][key]['pcm_measurements']['total_reference_mse'] for key in keys]
    x = np.arange(3)
    bottom.bar(x, theory, .46, color=C_BLUE, edgecolor=C_MAIN, lw=0.7, alpha=0.88, label='稳态均方误差（MSE）')
    bottom.set_xticks(x, ('有界实掩码', '无界实掩码', '复数理想掩码'))
    bottom.set_ylabel('相对目标的稳态 MSE')
    bottom.set_ylim(0, .0076); bottom.grid(axis='y', ls=':', alpha=.4)
    bottom.set_title('(c) 三类掩码稳态均方误差对比')
    bottom.legend(loc='upper right', fontsize=FS_SMALL)
    for index, b in enumerate(pcm):
        lbl = '0' if b < 1e-6 else f'{b:.4f}'
        bottom.text(index, b + .00025, lbl, ha='center', fontsize=FS_SMALL)
    fig.suptitle('实数与复数掩码的表示边界', fontsize=FS_SUP)
    save(fig, 'fig55_mask_representation.png', {
        'AudioManifestDigest': hashlib.sha256((asset_root/'MANIFEST.json').read_bytes()).hexdigest()})


def fig_tracking_information():
    """Two different information limits, using exact specified toy models.

    The stationary-observer example has a scaling symmetry at every time.
    The correlated measurements refer to the same scalar state, not two
    consecutive moving states. No audio or Monte Carlo results are implied.
    """
    times = np.linspace(0, 2, 101)
    positions = np.column_stack((1+times, np.full_like(times, 2)))
    bearings = np.rad2deg(np.arctan2(positions[:, 0], positions[:, 1]))
    rho = np.linspace(0, 1, 101)
    posterior_variance = (1+rho)/(3+rho)
    fig = plt.figure(figsize=(9.2, 8.6), layout='constrained')
    grid = fig.add_gridspec(2, 2, height_ratios=(1.1, 1))
    geometric, angular = [fig.add_subplot(grid[0, index]) for index in range(2)]
    uncertainty = fig.add_subplot(grid[1, :])
    geometric.plot(positions[:, 0], positions[:, 1], color=C_BLUE, lw=2,
                   label='p(t)=(1+t, 2) m')
    geometric.plot(2*positions[:, 0], 2*positions[:, 1], color=C_ORANGE,
                   lw=2, ls='--', label='2p(t)=(2+2t, 4) m')
    for index, t in ((0, 0), (50, 1), (100, 2)):
        x, y = positions[index]
        geometric.plot([0, 2*x], [0, 2*y], ':', color='#999999', lw=1)
        for scale, color in ((1, C_BLUE), (2, C_ORANGE)):
            geometric.scatter([scale*x], [scale*y], c=color, s=34, zorder=5)
            # 沿径向视线的垂向偏置，确保文字完全避开从 (0,0) 引出的虚线视线
            if scale == 1:
                dx_pt, dy_pt, ha_lbl, va_lbl = (10, -10, 'left', 'top')
            else:
                dx_pt, dy_pt, ha_lbl, va_lbl = (-6, 9, 'right', 'bottom')
            geometric.annotate(
                f'{t} s', (scale*x, scale*y), xytext=(dx_pt, dy_pt),
                textcoords='offset points', ha=ha_lbl, va=va_lbl, color=color,
                bbox=dict(fc='white', ec='none', alpha=0.92, pad=0.8),
            )
    geometric.scatter([0], [0], c='black', marker='^', s=65, label='固定阵列中心')
    geometric.set(xlabel='x (m)', ylabel='y (m)', xlim=(-.35, 6.45), ylim=(-.55, 5.45))
    geometric.set_aspect('equal')
    geometric.set_title('(a) 位置与速度一起放大2倍')
    geometric.legend(loc='lower right', fontsize=FS_SMALL)
    geometric.grid(ls=':', alpha=.4)
    angular.plot(times, bearings, color=C_BLUE, lw=2.5, label='原轨迹方位')
    angular.plot(times, np.rad2deg(np.arctan2(2*positions[:, 0], 2*positions[:, 1])),
                 color=C_ORANGE, lw=1.8, ls='--', label='放大轨迹方位（完全重合）')
    angular.set(xlabel='时间 (s)', ylabel='从+y向+x的方位角 (°)',
                xlim=(0, 2), ylim=(22, 64))
    angular.set_title('(b) 全时间方向相同，距离不同')
    angular.legend(loc='upper left', fontsize=FS_SMALL)
    angular.grid(ls=':', alpha=.4)
    naive_mse = (3 + 2 * rho) / 9
    uncertainty.plot(rho, naive_mse, color=C_ORANGE, lw=2.0, ls='-.',
                     label=r'天真估计真实 MSE：$(3+2\rho)/9$')
    uncertainty.plot(rho, posterior_variance, color=C_BLUE, lw=2,
                     label=r'按真实相关性计算：$P^+=(1+\rho)/(3+\rho)$')
    uncertainty.axhline(1/3, color=C_RED, lw=1.6, ls='--',
                        label='误把两次观测当独立：账面方差 1/3')
    uncertainty.scatter([.9], [19/39], c=C_BLUE, s=45, zorder=5)
    uncertainty.annotate('ρ=0.9：19/39 ≈ 0.49', xy=(.9, 19/39),
                         xytext=(.46, .368), ha='center', va='center',
                         arrowprops=dict(arrowstyle='->', color=C_BLUE))
    uncertainty.scatter([1], [.5], facecolors='white', edgecolors=C_BLUE,
                        s=75, linewidths=1.8, zorder=6)
    uncertainty.annotate('ρ→1：最优 → 1/2\n退化为一份证据', xy=(1, .5),
                         xytext=(.98, .395), ha='right', va='center',
                         arrowprops=dict(arrowstyle='->', color=C_BLUE))
    uncertainty.scatter([1], [5/9], facecolors='white', edgecolors=C_ORANGE,
                        s=75, linewidths=1.8, zorder=6)
    uncertainty.annotate('ρ→1：天真 MSE → 5/9 ≈ 0.56', xy=(1, 5/9),
                         xytext=(.54, .585), color=C_ORANGE,
                         arrowprops=dict(arrowstyle='->', color=C_ORANGE))
    uncertainty.set(xlabel='两次观测噪声的相关系数 ρ（无量纲）',
                    ylabel='后验方差 / 真实 MSE', xlim=(0, 1.04), ylim=(.30, .63))
    uncertainty.set_title('(c) 同一标量状态：先验方差 1，观测各方差 1')
    uncertainty.legend(loc='upper left', fontsize=FS_SMALL)
    uncertainty.grid(ls=':', alpha=.4)
    fig.suptitle('更多方向或更多窗口，不一定增加独立信息', fontsize=FS_SUP)
    report = {
        'schema_version': 1, 'script_sha256': source_script_digest(),
        'scope': 'instantaneous bearing geometry ignoring propagation delay, and Gaussian conditioning; not receiver-time audio, a benchmark or repeated sampling',
        'bearing_convention': 'atan2(x,y), zero on +y and positive toward +x',
        'stationary_observer_xy_m': [0, 0],
        'initial_position_m': [1, 2], 'velocity_m_s': [1, 0], 'comparison_scale': 2,
        'time_s': times.tolist(), 'positions_xy_m': positions.tolist(),
        'bearing_deg': bearings.tolist(),
        'jacobian_rows_without_positive_denominators': [[2, -1, 0, 0], [2, -2, 2, -2], [2, -3, 4, -6]],
        'scale_null_direction': [1, 2, 1, 0],
        'same_scalar_state': {'prior_mean': 0, 'prior_variance': 1, 'observations': [1, 1],
                              'measurement_variances': [1, 1], 'rho': rho.tolist(),
                              'posterior_mean': (2/(3+rho)).tolist(),
                              'posterior_variance': posterior_variance.tolist(),
                              'rho_0_9_exact_mean': '20/39', 'rho_0_9_exact_variance': '19/39',
                              'independent_assumption_variance': 1/3,
                              'rho_1': 'single-measurement limit; singular batch inverse not performed'},
    }
    target = CODE_CHAPTERS/'ch09/reports/figure56_tracking_information.json'
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n')
    save(fig, 'fig56_tracking_information.png')


def fig_engineering_limits():
    """Three independently reproducible engineering counterexamples, not a benchmark."""
    from fractions import Fraction
    powers = [Fraction(9)] * 3
    indicators = [1, 1, 0]
    probability, soft, ungated, hard = Fraction(0), Fraction(1), Fraction(1), Fraction(1)
    rows = []
    for power, indicator in zip(powers, indicators):
        probability = probability / 2 + Fraction(indicator, 2)
        keep = Fraction(4, 5) + probability / 5
        soft = keep * soft + (1-keep) * power
        ungated = Fraction(4, 5)*ungated + power/5
        if not indicator:
            hard = Fraction(4, 5)*hard + power/5
        rows.append({'indicator': indicator, 'speech_probability': str(probability),
                     'retention': str(keep), 'soft_noise': str(soft),
                     'ungated_noise': str(ungated), 'hard_noise': str(hard)})
    time_s = np.arange(4)/10
    finite_energy = np.array([15, 7, 3, 1], dtype=float)/8
    finite_db = 10*np.log10(finite_energy/finite_energy[0])
    infinite_db = -10*np.arange(4)*np.log10(2)
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6), layout="constrained")

    # (a) 语音存在门控下的噪声功率递推
    ax = axes[0]
    for key, label, color, marker, style in [
            ('soft_noise', '软更新（概率门控）', C_BLUE, 'o', '-'),
            ('ungated_noise', '不门控（误估语音）', C_RED, 's', '--'),
            ('hard_noise', '硬冻结（活跃停更）', C_GREEN, '^', '-.')]:
        ax.plot([0, 1, 2, 3], [1] + [float(Fraction(row[key])) for row in rows],
                color=color, ls=style, marker=marker, lw=2.0, ms=6, label=label)
    ax.annotate('语音活跃时不门控：\n噪声估计被迅速拉高',
                xy=(2.0, float(Fraction(rows[1]['ungated_noise']))),
                xytext=(3.10, 5.75),
                ha='right', va='center', fontsize=FS_SMALL, color=C_RED,
                bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.85, boxstyle='round,pad=0.26'),
                arrowprops=dict(arrowstyle='-|>', color=C_RED, lw=1.2))
    ax.set(xlabel='更新步数（活动指示：1 → 1 → 0）', ylabel='噪声功率估计',
           xticks=[0, 1, 2, 3], xlim=(-0.15, 3.20), ylim=(0.6, 6.55))
    ax.set_title('(a) 语音存在门控下的噪声功率递推', fontsize=FS_TITLE)
    ax.legend(loc='upper left', fontsize=FS_SMALL, framealpha=0.95)
    ax.grid(ls=':', alpha=.4)

    # (b) 有限截断导致的 Schroeder 逆积分失真
    ax = axes[1]
    ax.plot(time_s, infinite_db, '-', marker='o', color=C_BLUE, lw=2.0, ms=6,
            label='无限指数尾（真实线性衰减）')
    ax.plot(time_s, finite_db, '--', marker='s', color=C_RED, lw=2.0, ms=6,
            label='截断 4 点逆积分（尾部下坠）')
    ax.annotate('截断点丢弃剩余尾能\n→ 斜率变陡、低估 $T_{60}$',
                xy=(0.25, -8.5), xytext=(0.03, -10.8),
                ha='left', va='center', fontsize=FS_SMALL, color=C_RED,
                bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.85, boxstyle='round,pad=0.26'),
                arrowprops=dict(arrowstyle='-|>', color=C_RED, lw=1.2))
    ax.set(xlabel='时间 (s)', ylabel='归一化逆积分能量 (dB)', xticks=time_s, ylim=(-13.2, 1.0))
    ax.set_title(r'(b) 指数尾 $h[n]=2^{-n/2}$ 截断导致的逆积分失真', fontsize=FS_TITLE)
    ax.legend(loc='upper right', fontsize=FS_SMALL, framealpha=0.95)
    ax.grid(ls=':', alpha=.4)

    fig.suptitle('声学统计工程边界：噪声递推门控与有限尾部截断误差', fontsize=FS_SUP)
    report = {'schema_version':1, 'script_sha256':source_script_digest(),
              'scope':'deterministic teaching counterexamples; no measured speech, room or hardware performance',
              'soft_update': {'power':[9,9,9], 'initial_noise':1, 'initial_probability':0,
                              'alpha_p':'1/2', 'alpha_d':'4/5', 'rows':rows},
              'finite_tail':{'sample_rate_hz':10, 'time_s':time_s.tolist(),
                             'squared_impulse':[1,.5,.25,.125],
                             'reverse_energy':finite_energy.tolist(), 'finite_db':finite_db.tolist(),
                             'infinite_db':infinite_db.tolist(),
                             'infinite_t60_s':.6/np.log10(2),
                             'four_point_endpoint_extrapolation_s':1.8/np.log10(15),
                             'not_rt20':'four points cover only 10 log10(15) dB; no -5 to -25 dB interval'},
              'nonpreemptive':{'B_start_ms':-1,'B_finish_ms':14,'A_release_ms':0,
                               'A_deadline_ms':10,'A_start_ms':14,'A_finish_ms':16,
                               'A_response_ms':16,'blocking_supremum_plus_service_ms':17,
                               'utilization':.35}}
    target = CODE_CHAPTERS/'ch10/reports/figure57_engineering_limits.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    save(fig, 'fig57_engineering_limits.png')


def fig_noise_mismatch():
    """1+2 清晰布局：噪声阶跃剖面 + 频谱模板污染 + NMSE 失配对比（清除未量化审计词）。"""
    from codes.chapters.ch10.examples.generate_noise_mismatch import check_assets
    from codes.chapters.ch10.core.noise_mismatch import build_fixture
    directory = CODE_CHAPTERS/'ch10/noise_audio'
    manifest = check_assets(directory)
    fixture = build_fixture()
    diagnostic = fixture['spectral']

    fig = plt.figure(figsize=(9.5, 8.2), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[0.85, 1.25])
    ax_top = fig.add_subplot(gs[0, :])
    ax_bl = fig.add_subplot(gs[1, 0])
    ax_br = fig.add_subplot(gs[1, 1])

    # (a) 上排跨列：噪声强度阶跃与前后评估窗
    ax_top.step([0, 1.2, 2.0], [.03, .12, .12], where='post', color=C_BLUE, lw=2.4, label='真实噪声标准差')
    for key, label, color in [('before_step', '变化前评估段', C_GREEN), ('after_step', '变化后评估段', C_ORANGE)]:
        start, stop = manifest['parameters']['score_windows'][key]
        ax_top.axvspan(start / 16000, stop / 16000, color=color, alpha=.20,
                       label=f'{label} ({start / 16000:.1f}～{stop / 16000:.1f} s)')
    ax_top.annotate('1.2 s 处噪声功率突增 16 倍', xy=(1.2, 0.12), xytext=(0.72, 0.125),
                    ha='right', va='center', fontsize=FS_SMALL, color=C_RED,
                    bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.8, boxstyle='round,pad=0.22'),
                    arrowprops=dict(arrowstyle='-|>', color=C_RED, lw=1.2))
    ax_top.set(xlabel='时间 (s)', ylabel='噪声标准差', xlim=(0, 2.0), ylim=(0, .155))
    ax_top.set_title('(a) 噪声平稳性破坏：1.2 s 处突发 16 倍功率阶跃', fontsize=FS_TITLE)
    ax_top.legend(loc='upper left', ncol=3, fontsize=FS_SMALL, framealpha=0.95)
    ax_top.grid(ls=':', alpha=.4)

    # (b) 下左：固定噪声模板的频谱污染
    frequencies = np.arange(257) * 16000 / 512
    ax_bl.plot(frequencies, diagnostic['fixed_noise_power'], color=C_BLUE, lw=1.8,
               marker='o', markevery=28, ms=4, label='纯噪声前奏估计')
    ax_bl.plot(frequencies, diagnostic['polluted_noise_power'], color=C_RED, lw=1.8, ls='--',
               marker='s', markevery=28, ms=4, label='含目标活跃帧估计')
    for level, label, color in [(.03**2 * 192, '变化前真实方差', C_GREEN), (.12**2 * 192, '变化后真实方差', C_ORANGE)]:
        ax_bl.axhline(level, color=color, ls='-.' if color == C_GREEN else ':', lw=1.7, label=label)
    ax_bl.annotate('目标 500/1500 Hz 渗入模板\n→ 严重过减失真',
                   xy=(1520, 75), xytext=(2750, 420),
                   ha='center', va='center', fontsize=FS_SMALL, color=C_RED,
                   bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.8, boxstyle='round,pad=0.24'),
                   arrowprops=dict(arrowstyle='-|>', color=C_RED, lw=1.2))
    ax_bl.set(xlabel='频率 (Hz)', ylabel='DFT 谱功率', xlim=(0, 4000), ylim=(2e-2, 4e4), yscale='log')
    ax_bl.set_title('(b) 目标语音渗入抬高噪声模板', fontsize=FS_TITLE)
    ax_bl.legend(loc='lower right', fontsize=FS_SMALL, framealpha=0.95)
    ax_bl.grid(ls=':', alpha=.4)

    # (c) 下右：阶跃前后归一化均方误差 NMSE 对比
    roles = [('noise_mixture.wav', '共同输入', C_PURPLE),
             ('noise_fixed.wav', '纯前奏固定', C_BLUE),
             ('noise_polluted.wav', '目标污染固定', C_RED),
             ('noise_known_variance.wav', '已知方差对照', C_GREEN)]
    x = np.arange(2)
    width = .18
    for i, (filename, label, color) in enumerate(roles):
        pcm = [manifest['pcm_analysis']['score_windows'][key]['scores'][filename]['nmse']
               for key in ('before_step', 'after_step')]
        floating = [manifest['floating_point']['score_windows'][key]['scores'][filename]['nmse']
                    for key in ('before_step', 'after_step')]
        position = x + (i - 1.5) * width
        ax_br.bar(position, pcm, width=width, color=color, alpha=.84,
                  hatch=['', '//', 'xx', '..'][i], edgecolor=C_MAIN, linewidth=.55, label=label)
        ax_br.scatter(position, floating, s=36, marker='D', facecolors='white', edgecolors=C_MAIN,
                      lw=1.0, zorder=5, label='菱形：浮点参考' if i == 0 else None)
    ax_br.annotate('目标污染令误差\n暴增约 7 倍',
                   xy=(0.09, 0.67), xytext=(0.15, 1.38),
                   ha='center', va='center', fontsize=FS_SMALL, color=C_RED,
                   bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.8, boxstyle='round,pad=0.24'),
                   arrowprops=dict(arrowstyle='-|>', color=C_RED, lw=1.2))
    ax_br.set(xticks=x, xticklabels=['变化前\n(0.6～1.0 s)', '变化后\n(1.4～1.8 s)'],
              ylabel='归一化均方误差 NMSE', ylim=(0, 2.65))
    ax_br.set_title('(c) 阶跃前后各方案误差（NMSE）对比', fontsize=FS_TITLE)
    ax_br.legend(loc='upper left', ncol=2, fontsize=FS_SMALL, framealpha=0.95)
    ax_br.grid(axis='y', ls=':', alpha=.4)

    fig.suptitle('固定噪声估计的两类失配：噪声突增与目标语音污染', fontsize=FS_SUP)
    digest = hashlib.sha256((directory/'MANIFEST.json').read_bytes()).hexdigest()
    save(fig, 'fig58_noise_mismatch.png', extra_metadata={'AudioManifestDigest': digest})


def fig_weighted_noise():
    """Known weights and independently measured published PCM, not estimated SCM."""
    import struct
    import wave
    from codes.chapters.appendix_a.examples.generate_weighted_audio import check_assets

    directory = CODE_CHAPTERS / 'appendix_a/weighted_audio'
    check_assets(directory)
    waveforms = {}
    for name in ('target', 'ols', 'gls', 'reversed'):
        with wave.open(str(directory / f'weighted_{name}.wav'), 'rb') as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(),
                    wav.getnframes(), wav.getcomptype()) != (16000, 1, 2, 32000, 'NONE'):
                raise ValueError('unexpected weighted PCM format')
            raw = wav.readframes(32000)
        if len(raw) != 64000:
            raise ValueError('truncated weighted PCM')
        waveforms[name] = struct.unpack('<32000h', raw)
    lo, hi = 1600, 30400
    reference = waveforms['target'][lo:hi]
    denominator = sum(value * value for value in reference)
    if denominator == 0:
        raise ValueError('weighted reference energy is zero')
    methods = ('ols', 'gls', 'reversed')
    weights = {'ols': [.5, .5], 'gls': [.8, .2], 'reversed': [.2, .8]}
    analytic = {'ols': 9 / 16000, 'gls': 9 / 25000, 'reversed': 117 / 100000}
    integer_pcm = {}
    for method in methods:
        numerator = sum((y - r) ** 2 for y, r in zip(waveforms[method][lo:hi], reference))
        integer_pcm[f'weighted_{method}.wav'] = {
            'integer_error_squared_sum': numerator,
            'integer_reference_squared_sum': denominator,
            'scored_samples': hi - lo, 'mse': numerator / ((hi - lo) * 32768**2),
            'nmse': numerator / denominator,
        }
    report = {
        'schema_version': 1,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'audio_manifest_sha256': hashlib.sha256((directory / 'MANIFEST.json').read_bytes()).hexdigest(),
        'scope': 'known deterministic orthogonal tones; no covariance estimation or listening test',
        'score_window': [lo, hi], 'weights': weights, 'analytic_mse': analytic,
        'integer_pcm': integer_pcm,
    }
    report_path = CODE_CHAPTERS / 'appendix_a/reports/figure60_weighted_noise.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.5), layout='constrained')
    xs = np.arange(3)
    labels = ['等权 OLS', '最优 GLS', '反向权重']
    for channel, color, hatch in ((0, C_BLUE, ''), (1, C_ORANGE, '//')):
        bars = axes[0].bar(xs + (channel - .5) * .32,
                           [weights[method][channel] for method in methods], width=.32,
                           color=color, hatch=hatch, edgecolor=C_MAIN, lw=0.6,
                           label=f'通道 {channel + 1}')
        axes[0].bar_label(bars, fmt='%.1f', padding=3, fontsize=FS_SMALL)
    axes[0].set(xticks=xs, xticklabels=labels, ylim=(0, 1.08),
                ylabel='合成权重')
    axes[0].set_title('(a) 三种无失真权重方案（权重和均为 1）', fontsize=FS_TITLE)
    axes[0].legend(loc='upper left', fontsize=FS_SMALL)
    analytic_scaled = [analytic[m] * 1e4 for m in methods]
    pcm_scaled = [integer_pcm[f'weighted_{m}.wav']['mse'] * 1e4 for m in methods]
    axes[1].bar(xs, analytic_scaled, width=.48, color=C_GREEN, edgecolor=C_MAIN,
                lw=0.7, alpha=0.88, label='解析稳态 MSE')
    axes[1].scatter(xs, pcm_scaled, s=72, marker='D', facecolor='white',
                    edgecolor=C_MAIN, lw=1.2, zorder=5, label='导出音频实测')
    for idx_m, val in enumerate(pcm_scaled):
        lbl = f'{val:.2f}' if val < 10 else f'{val:.1f}'
        axes[1].text(idx_m, val + 0.55, lbl, ha='center', va='bottom', fontsize=FS_SMALL)
    axes[1].set(xticks=xs, xticklabels=labels, ylim=(0, 14.5),
                ylabel=r'稳态误差均方 ($\times 10^{-4}$)')
    axes[1].set_title('(b) 1.8 s 稳态段均方误差对比', fontsize=FS_TITLE)
    axes[1].legend(loc='upper left', fontsize=FS_SMALL)
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.3)
        ax.set_axisbelow(True)
    fig.suptitle('不等噪声方差通道下的线性加权对比（OLS vs GLS）', fontsize=FS_SUP)
    save(fig, 'fig60_weighted_noise.png',
         extra_metadata={'AudioManifestDigest': report['audio_manifest_sha256']})


def fig_equal_drr_response():
    """Equal RIR energies, different tone-weighted reflection and actual PCM."""
    import math
    import struct
    import wave
    from codes.chapters.appendix_b.examples.generate_response_audio import check_assets

    directory = CODE_CHAPTERS / 'appendix_b/response_audio'
    check_assets(directory)
    integers = {}
    for name in ('source', 'full_a', 'full_b'):
        with wave.open(str(directory / f'response_{name}.wav'), 'rb') as stream:
            if (stream.getframerate(), stream.getnchannels(), stream.getsampwidth(),
                    stream.getnframes(), stream.getcomptype()) != (16000, 1, 2, 32002, 'NONE'):
                raise ValueError('unexpected equal-DRR PCM format')
            blob = stream.readframes(32002)
        if len(blob) != 64004:
            raise ValueError('truncated equal-DRR PCM')
        integers[name] = struct.unpack('<32002h', blob)
    lo, hi = 1600, 30400
    reference = integers['source'][lo:hi]
    denominator = sum(value * value for value in reference)
    if denominator == 0:
        raise ValueError('equal-DRR reference energy is zero')
    actual = {}
    for name in ('full_a', 'full_b'):
        numerator = sum((y - r)**2 for y, r in zip(integers[name][lo:hi], reference))
        actual['response_' + name + '.wav'] = {
            'integer_error_squared_sum': numerator,
            'integer_reference_squared_sum': denominator,
            'scored_samples': hi - lo,
            'mse': numerator / ((hi - lo) * 32768**2),
            'nmse': numerator / denominator,
        }
    gains = {'a': [(2 + math.sqrt(2))/4, .5],
             'b': [(2 - math.sqrt(2))/4, .5]}
    analytic = {name: sum(values)/2 for name, values in gains.items()}
    report = {
        'schema_version': 1,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'audio_manifest_sha256': hashlib.sha256((directory/'MANIFEST.json').read_bytes()).hexdigest(),
        'scope': 'known short FIRs and equal-power tones; no real room, blind estimation or listening test',
        'score_window': [lo, hi], 'frequencies_hz': [2000, 4000],
        'rir_drr_db': 10 * math.log10(2),
        'reflection_squared_gain': gains,
        'analytic_output_reflection_nmse': analytic, 'integer_pcm': actual,
    }
    report_path = CODE_CHAPTERS / 'appendix_b/reports/figure61_equal_drr_response.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n')
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 4.2), layout='constrained')
    for offset, values, color, marker, label in (
        (-.08, [0, .5, .5], C_BLUE, 'o', '反射 A'),
        (.08, [0, .5, -.5], C_ORANGE, 's', '反射 B'),
    ):
        xs = np.arange(3) + offset
        axes[0].vlines(xs, 0, values, color=color, linewidth=2.2)
        axes[0].scatter(xs, values, color=color, marker=marker, s=50, label=label)
    axes[0].axhline(0, color='0.4', lw=.8)
    axes[0].set(xticks=[0, 1, 2], xlabel='抽头索引 n', ylabel='反射 RIR 系数', ylim=(-.7, .96))
    axes[0].set_title('(a) 反射系数（能量均 0.5）', fontsize=FS_TITLE)
    axes[0].legend(loc='upper left', fontsize=FS_SMALL)
    for offset, name, color, hatch in ((-.17, 'a', C_BLUE, ''), (.17, 'b', C_ORANGE, '//')):
        bars = axes[1].bar(np.arange(2)+offset, gains[name], width=.32,
                           color=color, hatch=hatch, edgecolor=C_MAIN, lw=0.6,
                           label='反射 '+name.upper())
        for idx_b, bar in enumerate(bars):
            axes[1].annotate(f"{bar.get_height():.2f}",
                             (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                             xytext=(0, 3), textcoords='offset points',
                             ha='center', va='bottom', fontsize=FS_SMALL)
    axes[1].set(xticks=[0, 1], xticklabels=['2000 Hz', '4000 Hz'],
                ylabel=r'反射功率增益 $|H_{\mathrm{r}}|^2$', ylim=(0, 1.08))
    axes[1].set_title('(b) 相同 DRR 的频响差异', fontsize=FS_TITLE)
    axes[1].legend(loc='upper right', fontsize=FS_SMALL)
    analytic_vals = [analytic['a'], analytic['b']]
    pcm_vals = [actual['response_full_a.wav']['nmse'], actual['response_full_b.wav']['nmse']]
    x2 = np.arange(2)
    axes[2].bar(x2, analytic_vals, width=.46, color=C_GREEN, edgecolor=C_MAIN,
                lw=0.7, alpha=0.88, label='解析反射 / 源功率')
    axes[2].scatter(x2, pcm_vals, s=72, marker='D', facecolor='white',
                    edgecolor=C_MAIN, lw=1.2, zorder=5, label='导出音频实测 NMSE')
    for idx_v, val in enumerate(pcm_vals):
        axes[2].text(idx_v, val + 0.045, f'{val:.3f}', ha='center', va='bottom', fontsize=FS_SMALL)
    axes[2].set(xticks=x2, xticklabels=['完整 A', '完整 B'],
                ylabel='归一化均方误差', ylim=(0, 1.18))
    axes[2].set_title('(c) 稳态双音输出误差', fontsize=FS_TITLE)
    axes[2].legend(loc='upper right', fontsize=FS_SMALL)
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.3)
        ax.set_axisbelow(True)
    fig.suptitle('相同 DRR（3.0 dB）下不同反射频响的双音误差对比', fontsize=FS_SUP)
    save(fig, 'fig61_equal_drr_response.png',
         extra_metadata={'AudioManifestDigest': report['audio_manifest_sha256']})


def _imaging_report(name, data):
    """Bind current teaching and drawing sources; never infer provenance."""
    from codes.chapters.ch00.io_contracts import write_json_report
    sources = ('scripts/make_figures.py', 'codes/chapters/ch12/core/imaging.py',
               'codes/chapters/ch02/core/conventions.py',
               'codes/chapters/ch00/io_contracts.py')
    def plain(value):
        if isinstance(value, np.ndarray):
            if np.iscomplexobj(value):
                return {'real': value.real.tolist(), 'imag': value.imag.tolist()}
            return value.tolist()
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, dict):
            return {key: plain(item) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [plain(item) for item in value]
        return value
    report = {'schema_version': 1, 'scope': 'deterministic teaching controls; no industrial measurement',
              'source_sha256': {path: hashlib.sha256((REPOSITORY_ROOT / path).read_bytes()).hexdigest()
                                for path in sources}, 'results': plain(data)}
    write_json_report(CODE_CHAPTERS / 'ch12' / 'reports' / name, report)


def fig_imaging_psf():
    """2×2 聚焦声学成像核心（阵列几何、两格 PSF 矩阵、强源 2D PSF、双源常规扫描）；报告保持完整契约。"""
    from codes.chapters.ch12.core.imaging import two_cell_experiment, spherical_scan_experiment
    small, spatial = two_cell_experiment(), spherical_scan_experiment()
    _imaging_report('figure62_imaging_psf.json', {'two_cell': small, 'spherical_scan': spatial})

    fig, axes = plt.subplots(2, 2, figsize=(9.4, 7.8), layout='constrained')
    axes = axes.ravel()
    mic, positions = spatial['microphones_m'], spatial['source_positions_m']

    # (a) 阵列与双点声源几何布局
    axes[0].scatter(mic[:, 0], mic[:, 1], color=C_BLUE, s=55, edgecolor=C_MAIN, lw=0.6, label='8 麦阵列（z=0）')
    axes[0].scatter(positions[:, 0], positions[:, 1], color=C_RED, s=110, marker='*', edgecolor=C_MAIN, lw=0.5, label='两源（z=0.6 m）')
    axes[0].scatter([0], [0], color=C_MAIN, marker='+', s=80, lw=1.6, label='参考原点')
    axes[0].add_patch(plt.Rectangle((-.3, -.3), .6, .6, fill=False, ls=':', ec=MUTED, lw=1.1))
    axes[0].set(xlim=(-.36, .36), ylim=(-.50, .36), xlabel='x (m)', ylabel='y (m)', aspect='equal')
    axes[0].set_title('(a) 8 麦阵列与扫描平面双声源布局', fontsize=FS_TITLE)
    axes[0].legend(loc='lower center', ncol=2, fontsize=FS_SMALL, framealpha=0.95)
    axes[0].grid(ls=':', alpha=0.35)

    # (b) 两格 PSF 矩阵
    axes[1].imshow(small['P'], vmin=0, vmax=1.1, cmap='Blues')
    for i in range(2):
        for j in range(2):
            axes[1].text(j, i, f"{small['P'][i, j]:.2f}", ha='center', va='center',
                         color='white' if i == j else C_MAIN, fontsize=15, fontweight='semibold')
    axes[1].set(xticks=[0, 1], yticks=[0, 1], xticklabels=['源格 1', '源格 2'],
                yticklabels=['扫描格 1', '扫描格 2'], xlabel='列：单位点源所在格', ylabel='行：波束扫描观测格')
    axes[1].set_title('(b) 两格 PSF 耦合矩阵（非对角项即旁瓣串扰）', fontsize=FS_TITLE)

    # (c) 强源 2D PSF 与 (d) 双源常规扫描图
    for ax, values, title in ((axes[2], spatial['psf_columns'][:, 0], '(c) 单强源二维 PSF（主峰归一化为 1）'),
                              (axes[3], spatial['b'], '(d) 双源常规扫描图（旁瓣叠加与弱源偏移）')):
        im = ax.imshow(values.reshape(21, 21), origin='lower', extent=(-.315, .315, -.315, .315),
                       vmin=0, vmax=1.1, cmap='viridis', interpolation='nearest')
        ax.scatter(positions[:, 0], positions[:, 1], marker='+', color='white', s=95, lw=1.8)
        ax.set(xlabel='x (m)', ylabel='y (m)')
        ax.set_title(title, fontsize=FS_TITLE)
        fig.colorbar(im, ax=ax, shrink=.86, label='相对源强比')

    peak = spatial['local_peaks'][1]['peak_position_m']
    axes[3].plot(peak[0], peak[1], 'x', color='#FFD54F', ms=10, mew=2.0)
    axes[3].annotate('弱源局部峰偏移 30 mm', xy=peak[:2], xytext=(-.28, -.23),
                     color='#FFFFFF', fontsize=FS_SMALL, fontweight='semibold',
                     bbox=dict(fc='#1E242B', ec='#FFD54F', lw=0.8, alpha=0.86, boxstyle='round,pad=0.22'),
                     arrowprops={'arrowstyle': '-|>', 'color': '#FFD54F', 'lw': 1.3})

    fig.suptitle('声学成像点扩散函数（PSF）与常规波束扫描图（4 kHz，21×21 网格）', fontsize=FS_SUP)
    save(fig, 'fig62_imaging_psf.png')


def fig_imaging_model_checks():
    """2×2 声学成像反演诊断：用曲线旁直接标注替代拥挤图例。"""
    from codes.chapters.ch12.core.imaging import two_cell_experiment, damas_gauss_seidel, clean_sc_full_csm
    small = two_cell_experiment(); independent = small['cases']['independent']; coherent = small['cases']['coherent']
    iterations = 8
    forward = damas_gauss_seidel(small['P'], independent['b'], iterations=iterations)
    bidirectional = damas_gauss_seidel(small['P'], independent['b'], iterations=iterations, sweep='forward_backward')
    clean = clean_sc_full_csm(2 * np.ones((2, 2)), np.full((2, 1), .5), iterations=20, damping=.6)
    allocated = np.array([step['allocated_power'] for step in clean['steps']])
    _imaging_report('figure63_imaging_model_checks.json',
                    {'two_cell': small, 'forward': forward, 'forward_backward': bidirectional,
                     'rank_one_clean_sc': clean, 'rank_one_cumulative': np.cumsum(allocated),
                     'log_plot_floor': 1e-16})

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.8), layout='constrained')

    # (a) DAMAS 单向 vs 双向收敛速率（曲线旁直接标注）
    ax = axes[0, 0]
    err_fwd = np.maximum(np.max(abs(forward['history'] - small['q']), axis=1), 1e-16)
    err_bi = np.maximum(np.max(abs(bidirectional['history'] - small['q']), axis=1), 1e-16)
    iters_x = np.arange(iterations + 1)
    ax.semilogy(iters_x, err_fwd, 'o-', color=C_BLUE, lw=2.0, ms=5.5)
    ax.semilogy(iters_x, err_bi, 's--', color=C_ORANGE, lw=2.0, ms=5.5)
    ax.annotate('单向扫描（收敛较慢）', xy=(5.0, err_fwd[5]), xytext=(5.6, 5.0e-3),
                color=C_BLUE, fontsize=FS_SMALL, ha='center',
                bbox=dict(fc=TINT_BLUE, ec=C_BLUE, lw=0.75, boxstyle='round,pad=0.22'),
                arrowprops=dict(arrowstyle='-|>', color=C_BLUE, lw=1.1))
    ax.annotate('双向扫描（约快 2 倍）', xy=(5.0, err_bi[5]), xytext=(2.6, 2.0e-13),
                color=C_ORANGE, fontsize=FS_SMALL, ha='center',
                bbox=dict(fc=TINT_AMBER, ec=C_ORANGE, lw=0.75, boxstyle='round,pad=0.22'),
                arrowprops=dict(arrowstyle='-|>', color=C_ORANGE, lw=1.1))
    ax.set(xlabel='外层迭代轮数', ylabel='最大源强误差',
           xticks=iters_x, xlim=(-0.2, 8.4), ylim=(3e-17, 2.0))
    ax.set_title('(a) DAMAS 单向 vs 双向扫描收敛速率', fontsize=FS_TITLE)

    # (b) 相干系数 γ 对非相干反演的偏差（直接标注曲线与真值虚线）
    ax = axes[0, 1]
    gamma, estimates = small['coherence_gamma'], small['coherence_inverse_q']
    ax.plot(gamma, estimates[:, 0], color=C_BLUE, ls='-', lw=2.0)
    ax.plot(gamma, estimates[:, 1], color=C_RED, ls='--', lw=2.0)
    ax.axhline(small['q'][0], ls=':', color=C_BLUE, lw=1.3, alpha=0.85)
    ax.axhline(small['q'][1], ls=':', color=C_RED, lw=1.3, alpha=0.85)
    ax.axvline(0.0, ls=':', color=MUTED, lw=1.0, alpha=0.7)
    ax.text(0.55, 1.32, '源 1 非相干估计', color=C_BLUE, fontsize=FS_SMALL, ha='center')
    ax.text(-0.56, 1.05, f"源 1 真值 ({small['q'][0]:.2f})", color=C_BLUE, fontsize=FS_SMALL, ha='center',
            bbox=dict(fc=PAPER_BG, ec='none', pad=0.6))
    ax.text(0.55, 0.56, '源 2 非相干估计', color=C_RED, fontsize=FS_SMALL, ha='center')
    ax.text(-0.56, 0.31, f"源 2 真值 ({small['q'][1]:.2f})", color=C_RED, fontsize=FS_SMALL, ha='center',
            bbox=dict(fc=PAPER_BG, ec='none', pad=0.6))
    ax.text(0.04, 0.05, 'γ=0 无偏', color=MUTED, fontsize=FS_SMALL, ha='left')
    ax.set(xlabel='源间实数相干系数 γ', ylabel='估计源强比',
           xticks=[-1.0, -0.5, 0.0, 0.5, 1.0], xlim=(-1.05, 1.05), ylim=(-0.05, 1.52))
    ax.set_title('(b) 相干源套用非相干模型时的系统偏差', fontsize=FS_TITLE)

    # (c) 完全相干（γ=1）下的源强高估（柱顶直接标值）
    ax = axes[1, 0]
    x = np.arange(2)
    b1 = ax.bar(x - .17, small['q'], .32, color=C_GREEN, edgecolor=C_MAIN, lw=.65, label='真实边际源强')
    b2 = ax.bar(x + .17, coherent['q_inverse'], .32, color=C_RED, hatch='//', edgecolor=C_MAIN, lw=.65, label='非相干逆解')
    ax.bar_label(b1, fmt='%.2f', padding=3, fontsize=FS_SMALL)
    ax.bar_label(b2, fmt='%.2f', padding=3, fontsize=FS_SMALL)
    ax.set(xticks=x, xticklabels=['源格 1', '源格 2'], ylabel='相对源强比', ylim=(0, 1.95))
    ax.set_title('(c) 完全相干（γ = 1）下的源强高估', fontsize=FS_TITLE)
    ax.text(0.02, 1.66, '完整 CSM 相对残差 = 0.39', ha='center', fontsize=FS_SMALL, color=C_RED,
            bbox=dict(fc=TINT_RED, ec=C_RED, lw=0.75, boxstyle='round,pad=0.22'))
    ax.legend(loc='upper right', fontsize=FS_SMALL, framealpha=0.95)

    # (d) CLEAN-SC 迭代剥离与能量守恒（直接标注三条曲线）
    ax = axes[1, 1]
    count = np.arange(1, len(allocated) + 1)
    cum = np.cumsum(allocated)
    rem = 2 * .4**count
    ax.plot(count, cum, color=C_BLUE, lw=2.1)
    ax.plot(count, rem, '--', color=C_ORANGE, lw=2.1)
    ax.axhline(2.0, color=C_GREEN, ls=':', lw=1.7)
    ax.text(12.5, 2.07, '单源真值 (= 2.00)', color=C_GREEN, fontsize=FS_SMALL, ha='center', va='bottom')
    ax.text(12.5, 1.72, '累计剥离功率（渐近真值）', color=C_BLUE, fontsize=FS_SMALL, ha='center', va='top')
    ax.text(9.0, 0.36, '剩余扫描功率（指数衰减）', color=C_ORANGE, fontsize=FS_SMALL, ha='center', va='bottom')
    ax.set(xlabel='CLEAN-SC 迭代轮数', ylabel='归一化参考功率',
           xlim=(1, 20), xticks=[1, 5, 10, 15, 20], ylim=(-0.05, 2.32))
    ax.set_title('(d) CLEAN-SC 迭代剥离与能量守恒', fontsize=FS_TITLE)

    for ax in axes.ravel():
        ax.grid(ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('声学成像反演诊断：收敛速率、相干偏差与 CLEAN-SC 能量守恒', fontsize=FS_SUP)
    save(fig, 'fig63_imaging_model_checks.png')


def fig_imaging_calibration():
    """2×2 声学成像校准与口径对比：补真值参考虚线并用十进制直观误差替代神秘大分数。"""
    gains = np.linspace(.4, 2.2, 61)
    uncorrected = (1 + gains)**2 / 4
    dr = np.array([1., 8 / 25, 16 / 25, 1.])
    fits = np.array([41 / 25, 41 / 21, 87 / 35])
    db = np.array([10 * np.log10(1.25), 10 * np.log10(1.5625), 10 * np.log10(.25) / 2])
    _imaging_report('figure64_imaging_calibration.json', {
        'second_channel_gain': gains, 'uncalibrated_scan': uncorrected, 'calibrated_scan': np.ones_like(gains),
        'unequal_amplitude_diagonal_controls': dr, 'different_csm_objective_optima': fits,
        'region_db_relative_to_one': db, 'intercept_prediction': -8 / 5,
        'scope': 'analytic controls; default-intercept estimate is independent mathematics, not sklearn execution'})

    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.6), layout='constrained')

    # (a) 通道增益失配
    ax = axes[0, 0]
    ax.plot(gains, uncorrected, color=C_RED, lw=2.1, label='未校准：((1+g)/2)²')
    ax.plot(gains, np.ones_like(gains), '--', color=C_GREEN, lw=2.0, label='增益校准后（恒为真值 1.00）')
    ax.axvline(1.0, color=MUTED, ls=':', lw=1.2)
    ax.scatter([1.0], [1.0], color=C_GREEN, s=55, zorder=5)
    ax.text(1.04, 0.55, '理想匹配\ng = 1.0', color=MUTED, fontsize=FS_SMALL, ha='left')
    ax.set(xlabel='第二通道幅度增益 g', ylabel='同相单位源扫描功率', ylim=(0.35, 2.75))
    ax.set_title('(a) 通道增益失配导致功率二次漂移', fontsize=FS_TITLE)
    ax.legend(loc='upper left', fontsize=FS_SMALL, framealpha=0.95)

    # (b) 非等幅导向矢量下的对角移除补偿（真值 1.00 虚线 + 十进制百分比偏差）
    ax = axes[0, 1]
    bars = ax.bar(np.arange(4), dr, width=0.56, color=[C_GREEN, C_RED, C_ORANGE, C_BLUE],
                  edgecolor=C_MAIN, lw=0.65)
    ax.axhline(1.0, color=C_GREEN, ls='--', lw=1.4, label='真值参考 = 1.00')
    ax.set(xticks=np.arange(4), xticklabels=['完整 CSM', '直接 DR', 'DR×2\n(等幅补偿)', 'DR 精确\n权重补偿'],
           ylabel='匹配扫描功率', ylim=(0, 1.32))
    ax.set_title('(b) 非等幅阵列下的对角移除（DR）补偿', fontsize=FS_TITLE)
    ax.bar_label(bars, labels=['1.00', '0.32\n(−68%)', '0.64\n(−36%)', '1.00'], padding=3, fontsize=FS_SMALL)
    ax.legend(loc='upper center', fontsize=FS_SMALL, framealpha=0.95)

    # (c) 不同 CSM 拟合目标（真值参考 1.64 虚线 + 十进制百分比偏差）
    ax = axes[1, 0]
    ref_fit = float(fits[0])
    bars = ax.bar(np.arange(3), fits, width=0.52, color=[C_GREEN, C_BLUE, C_RED],
                  edgecolor=C_MAIN, lw=0.65)
    ax.axhline(ref_fit, color=C_GREEN, ls='--', lw=1.4, label=f'完整拟合基准 = {ref_fit:.2f}')
    ax.set(xticks=np.arange(3), xticklabels=['完整\nFrobenius', '半三角\n未加权', '半三角\n＋截距项'],
           ylabel='估计单源强度系数', ylim=(0, 3.20))
    ax.set_title('(c) 不同 CSM 拟合目标引入的强度偏差', fontsize=FS_TITLE)
    fit_labels = [
        f'{fits[0]:.2f}\n(基准)',
        f'{fits[1]:.2f}\n({(fits[1]/ref_fit - 1)*100:+.0f}%)',
        f'{fits[2]:.2f}\n({(fits[2]/ref_fit - 1)*100:+.0f}%)',
    ]
    ax.bar_label(bars, labels=fit_labels, padding=3, fontsize=FS_SMALL)
    ax.legend(loc='upper left', fontsize=FS_SMALL, framealpha=0.95)

    # (d) 线性功率求和后再取 dB vs 错误平均 dB
    ax = axes[1, 1]
    bars = ax.bar(np.arange(3), db, width=0.52, color=[C_GREEN, C_BLUE, C_RED],
                  edgecolor=C_MAIN, lw=0.65)
    ax.axhline(0.0, color=C_MAIN, lw=1.0)
    ax.axhline(db[0], color=C_GREEN, ls='--', lw=1.3, label=f'正确源强和 = {db[0]:+.2f} dB')
    ax.set(xticks=np.arange(3), xticklabels=['源强线性求和\n再取 dB', '扫描图求和\n再取 dB', '错误直接\n平均两源 dB'],
           ylabel='相对参考量 1 的声级 (dB)', ylim=(-4.2, 3.2))
    ax.set_title('(d) 线性求和后再取 dB vs 错误直接平均 dB', fontsize=FS_TITLE)
    for bar, val in zip(bars, db):
        lbl = f'{val:+.2f} dB'.replace('-', '−')
        if val >= 0:
            ax.text(bar.get_x() + bar.get_width() / 2, val + 0.16, lbl,
                    ha='center', va='bottom', fontsize=FS_SMALL)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, val - 0.18, lbl,
                    ha='center', va='top', fontsize=FS_SMALL, color=C_RED)
    ax.legend(loc='lower left', fontsize=FS_SMALL, framealpha=0.95)

    for ax in axes.ravel():
        ax.grid(axis='y', ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('声学成像定量陷阱：增益校准、对角移除、拟合口径与 dB 汇总', fontsize=FS_SUP)
    save(fig, 'fig64_imaging_calibration.png')


def fig_imaging_objectives():
    """Same nonnegative two-cell domain; decimal residual labels with zero contour overlap."""
    from codes.chapters.ch12.core.imaging import damas_csm_objective_experiment
    experiment = damas_csm_objective_experiment()
    q1 = np.linspace(.8, 1.1, 151)
    q2 = np.linspace(0., .2, 101)
    first, second = np.meshgrid(q1, q2)
    powers = np.stack([first, second], axis=-1)
    scan_residual = powers @ experiment['P'].T - experiment['b']
    scan_squared = np.sum(scan_residual**2, axis=-1)
    dictionary = experiment['csm_dictionary_real']
    csm_residual = powers @ dictionary.T - experiment['csm_target_real']
    csm_squared = np.sum(csm_residual**2, axis=-1)
    report_name = 'figure75_imaging_objectives.json'
    _imaging_report(report_name, {'experiment': experiment,
        'plotted': {'q1': q1, 'q2': q2, 'scan_squared': scan_squared,
                    'csm_squared': csm_squared, 'axis_range': [[.8, 1.1], [0., .2]],
                    'view': 'local nonnegative domain; not full domain'}})
    report_digest = hashlib.sha256((CODE_CHAPTERS/'ch12/reports'/report_name).read_bytes()).hexdigest()

    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.8), layout='constrained')
    q_scan = experiment['q_scan']
    q_csm = experiment['q_CSM']
    configurations = (
        (axes[0], scan_squared, [0.065, 0.085, 0.12, 0.17, 0.22],
         [0.085, 0.17], [(0.845, 0.035), (1.065, 0.165)],
         '(a) 扫描域非负目标 ‖Pq − b‖²',
         'NNLS 最优 (0.94, 0)\n残差 = 0.059（最优）',
         'CSM 解 (1.00, 0)\n残差 = 0.063（+0.004）',
         (0.808, 0.158), (1.092, 0.095), C_BLUE),
        (axes[1], csm_squared, [3.13, 3.20, 3.40, 3.65, 3.90],
         [3.20, 3.65], [(0.845, 0.032), (1.058, 0.168)],
         '(b) 完整 CSM 矩阵 Frobenius 残差',
         'NNLS 解 (0.94, 0)\n残差 = 3.125（+0.014）',
         'CSM 最优 (1.00, 0)\n残差 = 3.111（最优）',
         (0.808, 0.158), (1.092, 0.095), C_GREEN),
    )
    for (ax, objective, levels, label_levels, manual_pts, title,
         lbl_scan, lbl_csm, pos_scan, pos_csm, color) in configurations:
        contours = ax.contour(first, second, objective, levels=levels, colors=color, linewidths=1.2, alpha=0.88)
        ax.clabel(contours, levels=label_levels, manual=manual_pts, inline=True, fontsize=12, fmt='%.2f')
        ax.scatter(*q_scan, marker='o', color=C_BLUE, edgecolor=C_MAIN, lw=0.7, s=78, zorder=6, clip_on=False)
        ax.scatter(*q_csm, marker='s', color=C_GREEN, edgecolor=C_MAIN, lw=0.7, s=72, zorder=6, clip_on=False)
        ax.annotate(lbl_scan,
                    xy=q_scan, xytext=pos_scan, fontsize=12,
                    ha='left', va='center', color=INK, zorder=7,
                    bbox={'facecolor': TINT_BLUE, 'edgecolor': C_BLUE, 'lw': 0.85,
                          'boxstyle': 'round,pad=0.26', 'alpha': 0.96},
                    arrowprops={'arrowstyle': '-|>', 'color': C_BLUE, 'lw': 1.25,
                                'connectionstyle': 'arc3,rad=0.18'})
        ax.annotate(lbl_csm,
                    xy=q_csm, xytext=pos_csm, fontsize=12,
                    ha='right', va='center', color=INK, zorder=7,
                    bbox={'facecolor': TINT_GREEN, 'edgecolor': C_GREEN, 'lw': 0.85,
                          'boxstyle': 'round,pad=0.26', 'alpha': 0.96},
                    arrowprops={'arrowstyle': '-|>', 'color': C_GREEN, 'lw': 1.25,
                                'connectionstyle': 'arc3,rad=-0.16'})
        ax.set(xlim=(0.8, 1.1), ylim=(0.0, 0.2),
               xlabel='非负格源系数 q₁', ylabel='非负格源系数 q₂',
               xticks=[0.8, 0.9, 1.0, 1.1], yticks=[0.0, 0.1, 0.2])
        ax.xaxis.label.set_fontsize(12)
        ax.yaxis.label.set_fontsize(12)
        ax.tick_params(labelsize=12)
        ax.set_title(title, fontsize=12.5, pad=8)
        ax.grid(ls=':', alpha=0.30)
    fig.suptitle('同一输入数据下，扫描域 NNLS 与完整 CSM 拟合的最优点不同', fontsize=FS_SUP)
    save(fig, 'fig75_imaging_objectives.png',
         extra_metadata={'NumericalReportDigest': report_digest})


def _distributed_audio_control():
    """Replay the frozen fixture and independently read its real PCM integers."""
    import wave
    from codes.chapters.ch13.examples.generate_distributed_audio import check_assets
    folder = CODE_CHAPTERS / 'ch13/distributed_audio'
    check_assets(folder)
    manifest = json.loads((folder / 'MANIFEST.json').read_text())
    pcm = {}
    for key, record in manifest['samples'].items():
        if not record['pcm_measurements'].get('reference_key'):
            continue
        reference_key = record['pcm_measurements']['reference_key']
        def read(name):
            with wave.open(str(folder / (name+'.wav')), 'rb') as wav:
                if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (16000, 1, 2, 32000):
                    raise ValueError('distributed PCM format differs')
                return np.frombuffer(wav.readframes(32000), dtype='<i2').astype(np.int64)
        y, d = read(key), read(reference_key)
        pcm[key] = {}
        for window, (start, stop) in manifest['parameters']['scoring_windows_samples'].items():
            error = y[start:stop]-d[start:stop]
            e = sum(int(v)*int(v) for v in error)
            denominator = sum(int(v)*int(v) for v in d[start:stop])
            expected = record['pcm_measurements']['windows'][window]
            if (e != expected['integer_error_squared_sum_E'] or denominator != expected['integer_reference_squared_sum_D']):
                raise ValueError('independent PCM E/D differs')
            pcm[key][window] = {'E': e, 'D': denominator, 'samples': stop-start, 'nmse': e/denominator}
    return manifest, pcm


def _distributed_report(name, data, manifest=None):
    from codes.chapters.ch00.io_contracts import write_json_report
    from codes.chapters.ch13.examples.generate_distributed_audio import SOURCE_PATHS
    sources = (('scripts/make_figures.py', *SOURCE_PATHS) if manifest is not None else
               ('scripts/make_figures.py', 'codes/chapters/ch13/core/distributed.py',
                'codes/chapters/ch02/core/conventions.py', 'codes/chapters/ch04/core/covariance.py',
                'codes/chapters/ch00/io_contracts.py'))
    def plain(value):
        if isinstance(value, np.ndarray):
            return {'real': value.real.tolist(), 'imag': value.imag.tolist()} if np.iscomplexobj(value) else value.tolist()
        if isinstance(value, np.generic):
            return value.item()
        if isinstance(value, dict):
            return {k: plain(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [plain(v) for v in value]
        return value
    report = {'schema_version': 1, 'scope': 'known-statistics finite teaching controls; not blind DANSE or industrial performance',
              'source_sha256': {p: hashlib.sha256((REPOSITORY_ROOT/p).read_bytes()).hexdigest() for p in sources},
              'results': plain(data)}
    if manifest is not None:
        report['audio_manifest_sha256'] = hashlib.sha256((CODE_CHAPTERS/'ch13/distributed_audio/MANIFEST.json').read_bytes()).hexdigest()
    write_json_report(CODE_CHAPTERS/'ch13/reports'/name, report)
    return report


def fig_distributed_compression():
    manifest, pcm = _distributed_audio_control()
    scenes = [('white', ['local_node1', 'central_white', 'compressed_white'], ['仅本地', '集中式', '正确压缩']),
              ('correlated', ['central_correlated', 'stale_correlated', 'compressed_correlated'], ['集中式', '旧方向', '适配方向'])]
    rows = {}
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.8), sharey=True)
    for ax, (scene, keys, labels) in zip(axes, scenes):
        target, noise, values = [], [], []
        for key in keys:
            analytic = manifest['samples'][key]['finite_window_analytic_expected']['steady']
            power = analytic['reference_target_power']
            target.append(analytic['target_distortion']/power)
            noise.append(analytic['noise_power']/power)
            values.append(pcm[key]['steady']['nmse'])
            rows[key] = {'analytic': analytic, 'float': manifest['samples'][key]['float_components']['steady'], 'pcm': pcm[key]['steady']}
        x = np.arange(len(keys))
        ax.bar(x, target, color=C_ORANGE, edgecolor='black', lw=.5, label='解析：目标失真')
        ax.bar(x, noise, bottom=target, color=C_BLUE, hatch='//', edgecolor='black', lw=.5, label='解析：噪声残留')
        ax.scatter(x, values, s=64, marker='D', facecolor='white', edgecolor='black', zorder=4, label='导出音频实测 NMSE')
        for i, value in enumerate(values):
            ax.text(i, value+.022, f'{value:.3f}', ha='center', fontsize=FS_SMALL)
        ax.set_xticks(x, labels)
        ax.set(ylim=(0, .58))
        if scene == 'white':
            ax.set_ylabel('误差 / 同窗目标功率（无量纲）')
        ax.grid(axis='y', ls=':', alpha=.3)
        ax.set_title('(a) 空间不相关噪声' if scene=='white' else '(b) 相关噪声：方向须适配', fontsize=FS_TITLE)
    axes[0].legend(loc='upper right', fontsize=FS_SMALL)
    fig.suptitle('固定压缩是否保留指定目标的最优方向', fontsize=FS_SUP)
    fig.tight_layout(rect=(0, 0, 1, .94), w_pad=2)
    report = _distributed_report('figure65_distributed_compression.json', {'window': [1600,30400], 'rows': rows,
                                 'comparison_scope': 'same inputs within each panel; two noise covariance models differ'}, manifest)
    save(fig, 'fig65_distributed_compression.png', {'AudioManifestDigest': report['audio_manifest_sha256']})


def fig_distributed_updates():
    from codes.chapters.ch13.core.distributed import run_covariance_experiments
    result = run_covariance_experiments()
    names = [('round_robin', '轮转', C_BLUE, '-', 'o'), ('simultaneous', '同时', C_RED, '--', 's'),
             ('simultaneous_half', '同时 + 0.5混合', C_GREEN, '-.', '^')]
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 6.8), sharex=True)
    traces = {}
    optimum = result['cases']['correlated']['central_components']['normalized_mse']
    for name, label, color, style, mk in names:
        run = result[name]; history = run['history']
        budgets = [h['total_solve_count'] for h in history]
        actual = [[c['normalized_mse'] for c in h['cached_components']] for h in history]
        worst = [max(values) for values in actual]
        residuals = [max(h['normal_equation_relative_residuals']) for h in history]
        axes[0].plot(budgets, worst, style, color=color, lw=2, label=f'{label}：共{run["total_solve_count"]}次')
        axes[1].semilogy(budgets, residuals, style, color=color, lw=2)
        axes[0].scatter(budgets[-1], worst[-1], color=color, marker=mk, s=46, zorder=5)
        axes[1].scatter(budgets[-1], residuals[-1], color=color, marker=mk, s=46, zorder=5)
        traces[name] = run
    axes[0].axhline(optimum, color='black', ls=':', lw=1.5, label='集中式最优 NMSE')
    axes[0].set(ylabel='两节点较大 NMSE', ylim=(.10,.49))
    axes[0].set_title('(a) 三种分布式更新策略的输出 NMSE 收敛轨迹', fontsize=FS_TITLE)
    axes[0].legend(loc='upper right', fontsize=FS_SMALL)
    axes[1].axhline(1e-8, color='black', ls=':', lw=1.3)
    axes[1].text(3.2, 2.2e-8, r'收敛阈值 $10^{-8}$', ha='left', va='bottom',
                 fontsize=FS_SMALL, color=C_MAIN,
                 bbox=dict(fc='white', ec='none', alpha=0.88, pad=1.0))
    axes[1].set(xlabel='累计节点求解数（对数刻度，含 2 次初始本地求解）',
                ylabel='两节点较大相对正规方程残差', ylim=(1e-9, 3))
    axes[1].set_title('(b) 全局正规方程相对残差收敛轨迹', fontsize=FS_TITLE)
    for ax in axes:
        ax.set_xscale('log')
        ax.set_xlim(2.5, 92)
        ax.set_xticks([3, 4, 6, 10, 16, 28, 50, 80])
        ax.set_xticklabels(['3', '4', '6', '10', '16', '28', '50', '80'])
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.grid(ls=':', alpha=.3, which='major')
    fig.suptitle('相关噪声下的分布式迭代更新轨迹', fontsize=FS_SUP)
    fig.tight_layout(rect=(0,0,1,.95), h_pad=1.4)
    _distributed_report('figure66_distributed_updates.json', {'model': result['model'], 'trajectories': traces,
        'central_node1': result['cases']['correlated']['central_components'], 'central_node2': result['cases']['correlated']['node2_components'],
        'plotted': 'current-broadcast worst normalized MSE and worst global normal-equation relative residual; not old solve snapshots'})
    save(fig, 'fig66_distributed_updates.png')


def fig_distributed_transport():
    """明确纵轴总误差构成，消除 0.136 < 0.154 的误导，清除样本点数与 PCM 审计词。"""
    manifest, pcm = _distributed_audio_control()
    fig, axes = plt.subplots(2, 1, figsize=(9.5, 7.0), layout='constrained')
    rows = {}
    keys = ['compressed_white', 'clock_misaligned_white', 'clock_linear_corrected_white']
    x = np.arange(3)
    for field, label, color, hatch in [('target_distortion_power', '浮点分解：目标失真', C_ORANGE, ''),
                                       ('noise_power', '浮点分解：噪声残留', C_BLUE, '//')]:
        vals = [manifest['samples'][k]['float_components']['steady'][field] /
                manifest['samples'][k]['float_components']['steady']['reference_power'] for k in keys]
        bottom = (np.zeros(3) if field == 'target_distortion_power'
                  else np.array([manifest['samples'][k]['float_components']['steady']['target_distortion_power'] /
                                 manifest['samples'][k]['float_components']['steady']['reference_power'] for k in keys]))
        axes[0].bar(x, vals, bottom=bottom, width=0.46, color=color, hatch=hatch,
                    edgecolor=C_MAIN, lw=.6, label=label)
    for key in keys:
        c = manifest['samples'][key]['float_components']['steady']
        rows[key] = {'float_components': c, 'pcm': pcm[key]['steady']}
    values = [pcm[k]['steady']['nmse'] for k in keys]
    axes[0].scatter(x, values, marker='D', facecolor='white', edgecolor=C_MAIN, s=68, zorder=5,
                    label='导出音频实测总 NMSE')
    for i, value in enumerate(values):
        axes[0].text(i, value + 0.022, f'{value:.3f}', ha='center', va='bottom',
                     fontsize=FS_SMALL, fontweight='semibold')
    axes[0].annotate('0.136 < 0.154 并非更优：\n线性插值低通顺带衰减了高频噪声\n（噪声 0.130→0.110，目标失真仍略增）',
                     xy=(1.82, values[2] + 0.005), xytext=(1.60, 0.47),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_BLUE,
                     bbox=dict(fc=TINT_BLUE, ec=C_BLUE, lw=0.85, boxstyle='round,pad=0.28'),
                     arrowprops=dict(arrowstyle='-|>', color=C_BLUE, lw=1.2, connectionstyle='arc3,rad=0.14'))
    axes[0].set_xticks(x, ['同步固定压缩', '远端快 100 ppm\n（未校正）', '已知速率\n线性插值校正'])
    axes[0].set(ylabel='1.8 s 稳态段总误差 NMSE\n（目标失真 + 噪声残留）', ylim=(0, .62))
    axes[0].set_title('(a) 采样率偏移（100 ppm）与线性插值校正的误差构成', fontsize=FS_TITLE)
    axes[0].legend(loc='upper left', fontsize=FS_SMALL, framealpha=0.95)

    # Retain exact signed cross-term computation for figure67_distributed_transport.json.
    signed = []
    for key in keys:
        c = rows[key]['float_components']; power = c['reference_power']
        signed.append([c['other_error_power'] / power,
                       (c['target_noise_cross_power'] + c['target_other_cross_power'] + c['noise_other_cross_power']) / power])

    packet_keys = ['packet_zerofill_white', 'packet_local_fallback_white']
    for key in packet_keys:
        rows[key] = {'float_components': manifest['samples'][key]['float_components'], 'pcm': pcm[key]}
    for window, label, offset, color, hatch in [('steady', '整段稳态（1.8 s 均值）', -.17, C_BLUE, ''),
                                                ('packet', '仅 50 ms 丢包缺口内', .17, C_ORANGE, '//')]:
        vals = [pcm[k][window]['nmse'] for k in packet_keys]
        positions = np.arange(2) + offset
        axes[1].bar(positions, vals, width=.32, color=color, hatch=hatch,
                    edgecolor=C_MAIN, lw=.6, label=label)
        for pos, value in zip(positions, vals):
            axes[1].text(pos, value + .022, f'{value:.3f}', ha='center', va='bottom',
                         fontsize=FS_SMALL, fontweight='semibold')
    axes[1].annotate('仅看整段易被稀释；\n缺口内本地回退立降约 35% 瞬时失真',
                     xy=(1.02, pcm['packet_local_fallback_white']['packet']['nmse'] - 0.02),
                     xytext=(0.56, 0.80),
                     ha='center', va='center', fontsize=FS_SMALL, color=C_GREEN,
                     bbox=dict(fc=TINT_GREEN, ec=C_GREEN, lw=0.85, boxstyle='round,pad=0.26'),
                     arrowprops=dict(arrowstyle='-|>', color=C_GREEN, lw=1.2, connectionstyle='arc3,rad=0.10'))
    axes[1].set_xticks([0, 1], ['远端补零（保留原多节点权重）', '显式回退至本地单节点 MWF'])
    axes[1].set(ylabel='归一化均方误差 NMSE', ylim=(0, .98))
    axes[1].set_title('(b) 5 包丢包缺口（50 ms）：整段均值与缺口内瞬时误差对比', fontsize=FS_TITLE)
    axes[1].legend(loc='upper right', fontsize=FS_SMALL, framealpha=0.95)
    for ax in axes:
        ax.grid(axis='y', ls=':', alpha=.35)
        ax.set_axisbelow(True)
    fig.suptitle('时钟频偏与丢包缺口对分布式麦克风阵列增强的影响', fontsize=FS_SUP)
    report = _distributed_report('figure67_distributed_transport.json', {'rows': rows, 'clock': manifest['float_clock_control'],
        'parameters': manifest['parameters'], 'cross_terms': signed, 'scope': 'known-rate SRC and two fixed missing-packet policies; not blind synchronization or network measurements'}, manifest)
    save(fig, 'fig67_distributed_transport.png', {'AudioManifestDigest': report['audio_manifest_sha256']})


def main():
    """生成本脚本负责的全部图片。"""
    fig_geometries()
    fig_near_far_field()
    fig_beampatterns()
    fig_doa_spectrum()
    fig_gcc_phat()
    fig_gsc()
    fig_srp_grid()
    fig_tracking()
    fig_wng_di()
    fig_pipeline()
    fig_tradeoffs()
    fig_room_acoustics()
    fig_stft_cov()
    fig_sparse_array()
    fig_aec()
    fig_aec_pipeline()
    fig_wpe()
    fig_binaural()
    fig_gcc_reverb()
    fig_delay_phase()
    fig_beampattern_anatomy()
    fig_dsin_geometry()
    fig_wpe_frames()
    fig_latency_budget()
    fig_gcc_two_ways()
    fig_audio_examples()
    fig_audio_counterexamples()
    fig_nonlinear_echo()
    fig_clock_drift()
    fig_interpolation_error()
    fig_gss_flow()
    fig_css_overlap()
    fig_tracking_audio()
    fig_agc_blocks()
    fig_selection_pareto()
    fig_selection_audio_tradeoff()
    fig_selection_scenarios()
    fig_fft_signed_bins()
    fig_fft_block_boundary()
    fig_stft_convolution()
    fig_near_planar_sensitivity()
    fig_hexagon_multifrequency()
    fig_focus_noise()
    fig_coherent_frequency_rank()
    fig_derivative_constraints()
    fig_omlsa_probability()
    fig_affine_projection_geometry()
    fig_affine_projection_learning()
    fig_mint_noise_tradeoff()
    fig_mask_representation()
    fig_tracking_information()
    fig_engineering_limits()
    fig_noise_mismatch()
    fig_weighted_noise()
    fig_equal_drr_response()
    fig_imaging_psf()
    fig_imaging_model_checks()
    fig_imaging_calibration()
    fig_imaging_objectives()
    fig_distributed_compression()
    fig_distributed_updates()
    fig_distributed_transport()
    print("ALL DONE")


if __name__ == "__main__":
    main()
