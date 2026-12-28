# -*- coding: utf-8 -*-
"""回声消除专题插图：fig25、fig26、fig27、fig32～fig34。

用法（仓库根目录）：
    .venv/bin/python scripts/make_aec_figures.py  # fig25、26、27、32～34 → figures/
函数与图号对照：fig_nlms→fig25、fig_delay_dtd→fig26、fig_nonlinear→fig27、
fig_haar_crossband→fig32、fig_adaptive_state_examples→fig33、
fig_pbfdaf_flow→fig34。
"""
import hashlib
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib import gridspec
from pathlib import Path

# Direct ``python scripts/make_aec_figures.py`` must see the repository package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from codes.chapters.ch02.core.conventions import finite_real_array, finite_real_scalar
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
    apply_book_style,
    check_figure_text_collisions,
    save_book_figure,
    set_clean_suptitle,
)

OUT = Path(os.environ.get("AEC_FIGURE_DIR", Path(__file__).parent.parent / "figures"))
OUT.mkdir(exist_ok=True)
C_MAIN, C_BLUE, C_RED, C_GREEN, C_ORANGE, C_PURPLE = (
    INK, BLUE, RED, GREEN, AMBER, PURPLE
)

# 统一暖纸学术风格；非刻度关键文字保持 >= 11 pt 以确保 A4 正文宽下清晰可读。
apply_book_style("zh")
FS_SUP, FS_TITLE, FS_LABEL, FS_SMALL, FS_TINY = 13.8, 12.0, 11.0, 11.0, 9.8
plt.rcParams.update({
    "axes.labelsize": FS_LABEL,
    "legend.fontsize": FS_SMALL,
    "xtick.labelsize": FS_TINY,
    "ytick.labelsize": FS_TINY,
})
FS = 16000
SOURCE_SCRIPT = "scripts/make_aec_figures.py"


def source_script_digest():
    """返回当前绘图源文件完整字节的 SHA-256，供 PNG 溯源。"""
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


def figure_metadata():
    """生成确定性的 PNG 元数据；不写入构建时间。"""
    return {
        "SourceScript": SOURCE_SCRIPT,
        "SourceScriptDigest": source_script_digest(),
    }


def _rounded_box(
    ax,
    x,
    y,
    width,
    height,
    label,
    fill,
    *,
    edge=CHARCOAL,
    lw=1.25,
    text_color=INK,
    fontsize=FS_SMALL,
    ls="-",
    hatch=None,
    rounding=0.12,
    zorder=3,
):
    """绘制暖纸风格圆角模块框并居中放置文字。"""
    patch = FancyBboxPatch(
        (x, y),
        width,
        height,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        fc=fill,
        ec=edge,
        lw=lw,
        linestyle=ls,
        hatch=hatch,
        zorder=zorder,
    )
    ax.add_patch(patch)
    ax.text(
        x + width / 2.0,
        y + height / 2.0,
        label,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=text_color,
        linespacing=1.22,
        zorder=zorder + 1,
    )
    return patch


def _flow_arrow(ax, start, end, *, color=BLUE, style="-", width=1.7, rad=0.0, zorder=4):
    """绘制流程连接箭头。"""
    patch = FancyArrowPatch(
        start,
        end,
        arrowstyle="-|>",
        mutation_scale=13.5,
        color=color,
        lw=width,
        linestyle=style,
        connectionstyle=f"arc3,rad={rad}" if rad else "arc3,rad=0.0",
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def save(fig, name):
    for ax in fig.axes:
        if ax.axison and "top" in ax.spines and "right" in ax.spines and len(ax.images) == 0:
            ax.spines["top"].set_visible(False)
            if (ax.yaxis.get_label_position() != "right"
                    and ax.yaxis.get_ticks_position() not in ("right", "both")):
                ax.spines["right"].set_visible(False)
        if not ax.axison:
            for patch in ax.patches:
                ec = patch.get_edgecolor()
                if isinstance(ec, tuple) and len(ec) == 4 and ec[:3] == (0.0, 0.0, 0.0) and ec[3] > 0.8:
                    patch.set_edgecolor(CHARCOAL)
    if fig.get_constrained_layout():
        pads = getattr(fig, "_custom_constrained_pads", None) or dict(
            w_pad=0.06, h_pad=0.09, wspace=0.06, hspace=0.07
        )
        fig.set_layout_engine("constrained", **pads)
    issues = check_figure_text_collisions(fig, min_margin_px=2.0, min_overlap_ratio=0.10)
    if issues:
        summary = "; ".join(item["detail"] for item in issues[:5])
        raise RuntimeError(
            f"Text collision / bounds check failed for {name} ({len(issues)} issue(s)): {summary}"
        )
    save_book_figure(
        fig,
        OUT / name,
        dpi=150,
        quantize=True,
        metadata={**figure_metadata(), "FigureFilename": Path(name).name},
        bbox_inches="tight",
        pad_inches=0.12,
        facecolor=PAPER_BG,
        close=True,
    )
    print("saved", name)


def synth_h(taps=256, decay=60, seed=7):
    """构造含直达、三条早期反射和随机晚期尾的可复现回声路径。"""
    r = np.random.default_rng(seed)
    h = 0.08 * np.exp(-np.arange(taps) / decay) * r.standard_normal(taps)
    h[0] += 1.0
    for index, amplitude in ((25, 0.45), (62, -0.30), (103, 0.18)):
        if index < taps:
            h[index] += amplitude
    return h


def colored_x(N, seed=3):
    r = np.random.default_rng(seed)
    return np.convolve(r.standard_normal(N), np.ones(8) / 8, mode="same")


def causal_delay(x, delay):
    """将一维信号延迟指定采样数，开头补零，不把末尾样本绕回开头。"""
    x = np.asarray(x)
    if x.ndim != 1:
        raise ValueError("x 必须是一维信号")
    if not isinstance(delay, (int, np.integer)) or delay < 0:
        raise ValueError("delay 必须是非负整数")
    y = np.zeros_like(x)
    if delay == 0:
        y[:] = x
    elif delay < len(x):
        y[delay:] = x[:-delay]
    return y


def rms_envelope(x, win=320):
    """计算居中滑窗 RMS 包络，仅用于波形概览。"""
    if win <= 0:
        raise ValueError("win 必须为正整数")
    kernel = np.ones(int(win), dtype=float) / int(win)
    return np.sqrt(np.convolve(np.asarray(x, dtype=float) ** 2, kernel, mode="same"))


def nlms_adaptation_trace(
    x, d, taps=128, mu=0.5, freeze=None, snapshot_interval=400, true_path=None
):
    """运行 NLMS 并返回更新前快照、失配及其采样位置。

    每个快照都在相应样本的更新之前记录，所以第 0 个快照严格表示
    全零初值。若提供 ``true_path``，同时返回归一化系数欧氏失配（dB）。
    """
    x = finite_real_array(x, "x")
    d = finite_real_array(d, "d")
    if x.ndim != 1 or d.ndim != 1 or x.shape != d.shape:
        raise ValueError("x 与 d 必须是同长度一维数组")
    if isinstance(taps, (bool, np.bool_)) or not isinstance(taps, (int, np.integer)) or taps <= 0:
        raise ValueError("taps 必须是正整数")
    if (isinstance(snapshot_interval, (bool, np.bool_))
            or not isinstance(snapshot_interval, (int, np.integer))
            or snapshot_interval <= 0):
        raise ValueError("snapshot_interval 必须是正整数")
    mu = finite_real_scalar(mu, "mu")
    if not 0 <= mu < 2:
        raise ValueError("mu 必须满足 0 <= mu < 2")
    if freeze is not None:
        freeze = np.asarray(freeze)
        if freeze.dtype.kind != "b" or freeze.shape != x.shape:
            raise ValueError("freeze 必须是与 x 同形的布尔数组")
    if true_path is not None:
        true_path = finite_real_array(true_path, "true_path")
        if true_path.shape != (taps,):
            raise ValueError("true_path 的长度必须等于 taps")
        path_power = float(true_path @ true_path)
        if not np.isfinite(path_power) or path_power <= 0:
            raise ValueError("true_path 的能量必须为有限正数")

    N = len(x)
    w = np.zeros(taps)
    e = np.zeros(N)
    snaps, mismatch, snapshot_samples = [], [], []
    X = np.zeros(taps)
    for n in range(N):
        X = np.roll(X, 1); X[0] = x[n]
        if n % snapshot_interval == 0:
            snaps.append(w.copy())
            snapshot_samples.append(n)
            if true_path is not None:
                mismatch.append(10 * np.log10(float((true_path - w) @ (true_path - w)) / path_power))
        with np.errstate(over="raise", invalid="raise"):
            try:
                y = float(w @ X)
                e[n] = d[n] - y
            except FloatingPointError as error:
                raise ValueError("NLMS 预测超出 float64 范围") from error
        if mu != 0 and (freeze is None or not freeze[n]):
            with np.errstate(over="raise", invalid="raise"):
                try:
                    w = w + mu * e[n] * X / (float(X @ X) + 1e-6)
                except FloatingPointError as error:
                    raise ValueError("NLMS 更新超出 float64 范围") from error
    return (
        e,
        np.asarray(snaps),
        w,
        np.asarray(mismatch),
        np.asarray(snapshot_samples, dtype=int),
    )


def nlms_run(x, d, taps=128, mu=0.5, freeze=None):
    """兼容原绘图调用的 NLMS 包装器。"""
    e, snaps, w, _, _ = nlms_adaptation_trace(x, d, taps, mu, freeze)
    return e, snaps, w


def block_erle(echo, e, blk=400):
    """按完整块计算功率比 ERLE；零功率保留其数学语义而不加绝对地板。"""
    echo = finite_real_array(echo, "echo")
    e = finite_real_array(e, "e")
    if echo.shape != e.shape or echo.ndim != 1:
        raise ValueError("echo 与 e 必须是同长度一维数组")
    if isinstance(blk, (bool, np.bool_)) or not isinstance(blk, (int, np.integer)) or blk <= 0:
        raise ValueError("blk 必须是正整数")

    def log_power(block):
        scale = float(np.max(np.abs(block)))
        if scale == 0:
            return -np.inf
        normalized = block / scale
        return 2 * np.log10(scale) + np.log10(float(np.mean(normalized * normalized)))

    starts = range(0, len(echo) - blk + 1, blk)
    tc = np.array([i / FS for i in starts])
    erle = np.empty(tc.shape)
    for index, start in enumerate(starts):
        input_log = log_power(echo[start:start + blk])
        residual_log = log_power(e[start:start + blk])
        if input_log == -np.inf and residual_log == -np.inf:
            erle[index] = np.nan
        else:
            erle[index] = 10 * (input_log - residual_log)
    return tc, erle


def mask_metric_intervals(times, values, intervals):
    """把指标定义无效的时间区间置为 NaN，保留原数组不变。"""
    times = np.asarray(times, dtype=float)
    masked = np.asarray(values, dtype=float).copy()
    if times.shape != masked.shape:
        raise ValueError("times 与 values 必须同形")
    for start, stop in intervals:
        if stop <= start:
            raise ValueError("区间终点必须大于起点")
        masked[(times >= start) & (times < stop)] = np.nan
    return masked


# ---- fig25：NLMS 路径估计 ----
def fig_nlms():
    N = int(1.6 * FS); taps = 128
    h = np.exp(-np.arange(taps) / 25) * np.random.default_rng(2801).standard_normal(taps)
    x = colored_x(N, seed=2802); d = np.convolve(x, h, mode="full")[:N]
    e, snaps, _w, mism, snapshot_samples = nlms_adaptation_trace(
        x, d, taps, 0.5, None, snapshot_interval=100, true_path=h
    )
    tc = snapshot_samples / FS
    tcc, erle = block_erle(d, e)
    fig = plt.figure(figsize=(9.4, 7.2), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.06, h_pad=0.09, wspace=0.14, hspace=0.09)
    grid = fig.add_gridspec(2, 2, height_ratios=(1.04, 1.0))
    axes = [
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, 0]),
        fig.add_subplot(grid[1, 1]),
    ]
    set_clean_suptitle(fig, "NLMS 自适应：路径估计逐步逼近真实响应", fontsize=FS_SUP)

    ax = axes[0]
    ax.set_title("(a) ŵ 逐步逼近 h（前 36 抽头）", fontsize=FS_TITLE)
    taps_view = 36
    idx = np.arange(taps_view)
    ax.axhline(0.0, color=BORDER, lw=0.95, zorder=1)
    stems = ax.stem(
        idx, h[:taps_view], linefmt=MUTED, markerfmt="o", basefmt=" ",
        label="真实路径 h",
    )
    stems.stemlines.set_linewidth(1.9)
    stems.stemlines.set_alpha(0.75)
    stems.stemlines.set_zorder(2)
    stems.markerline.set_color(CHARCOAL)
    stems.markerline.set_markersize(4.8)
    stems.markerline.set_zorder(3)
    cb_styles = [
        (AMBER, "--", "s"),
        (GREEN, "-.", "^"),
        (BLUE, "-", "o"),
    ]
    # 选取 3 个关键里程碑快照（300、1200、6000 步），避免多线缠绕。
    pick = [3, 12, 60]
    for style_index, (j, (c, ls, mk)) in enumerate(zip(pick, cb_styles)):
        mfc = AXES_BG if mk == "o" else c
        ax.plot(
            idx,
            snaps[j][:taps_view],
            color=c,
            ls=ls,
            lw=1.8,
            marker=mk,
            markerfacecolor=mfc,
            markeredgewidth=1.4,
            markevery=(style_index, 4),
            ms=5.0,
            zorder=4 + style_index,
            label=f"{snapshot_samples[j]} 步",
        )
    ax.set_xlim(-0.8, taps_view - 0.2)
    ax.set_ylim(-2.15, 1.65)
    ax.set_xlabel("抽头索引 ℓ（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("滤波器系数（无量纲）", fontsize=FS_LABEL)
    handles, labels = ax.get_legend_handles_labels()
    if labels and labels[-1] == "真实路径 h":
        handles = [handles[-1], *handles[:-1]]
        labels = [labels[-1], *labels[:-1]]
    ax.legend(handles, labels, fontsize=FS_SMALL, ncols=4, loc="upper right")
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)

    ax = axes[1]
    ax.set_title("(b) 失配下降，ERLE 上升", fontsize=FS_TITLE)
    line_mism, = ax.plot(
        tc, mism, color=RED, ls="-", lw=1.9, marker="o", markevery=20,
        ms=4.8, label="系数失配（左轴）",
    )
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.tick_params(labelsize=FS_TINY)
    ax2 = ax.twinx()
    line_erle, = ax2.plot(
        tcc, erle, color=BLUE, ls="--", lw=1.9, marker="s", markevery=6,
        ms=4.8, label="ERLE（右轴）",
    )
    ax.tick_params(axis="y", labelsize=FS_TINY, colors=RED)
    ax2.tick_params(axis="y", labelsize=FS_TINY, colors=BLUE)
    ax.set_ylabel("失配 (dB)", fontsize=FS_LABEL, color=RED)
    ax2.set_ylabel("ERLE (dB)", fontsize=FS_LABEL, color=BLUE)
    ax2.spines["right"].set_color(BORDER)
    ax2.legend(
        [line_mism, line_erle],
        ["系数失配（左轴）", "ERLE（右轴）"],
        loc="center right",
        fontsize=FS_SMALL,
    )
    ax.grid(ls="--", alpha=0.65)

    ax = axes[2]
    ax.set_title("(c) 步长 μ：收敛、含噪地板与超界发散", fontsize=FS_TITLE)
    ax.axhspan(-16.0, 0.0, color=TINT_RED, alpha=0.42, zorder=0)
    # 1) Noiseless μ=0.2 and μ=1.0
    for mu, c, ls, marker, lbl in (
        (0.2, BLUE, "-", "o", "μ=0.2（无噪）"),
        (1.0, GREEN, "-.", "^", "μ=1.0（无噪）"),
    ):
        ee, _, _ = nlms_run(x, d, taps, mu, None)
        _, er = block_erle(d, ee)
        ax.plot(
            tcc[:len(er)],
            er,
            color=c,
            ls=ls,
            lw=1.85,
            marker=marker,
            markevery=8,
            ms=4.8,
            label=lbl,
        )
    # 2) Noisy observation (SNR ~ 20 dB) with μ=1.0 showing elevated steady-state floor
    rng_noise = np.random.default_rng(2805)
    noise_std = float(np.std(d)) * 10.0 ** (-20.0 / 20.0)
    d_noisy = d + noise_std * rng_noise.standard_normal(N)
    ee_noisy, _, _ = nlms_run(x, d_noisy, taps, 1.0, None)
    _, er_noisy = block_erle(d, ee_noisy)
    ax.plot(
        tcc[:len(er_noisy)],
        er_noisy,
        color=AMBER,
        ls="--",
        lw=1.9,
        marker="s",
        markevery=8,
        ms=4.8,
        label="μ=1.0（含噪稳态地板）",
    )
    # 3) Over-limit step size μ=2.012 (> 2) demonstrating progressive instability / divergence
    w_div = np.zeros(taps)
    X_div = np.zeros(taps)
    e_div = np.zeros(N)
    for n_i in range(N):
        X_div = np.roll(X_div, 1)
        X_div[0] = x[n_i]
        e_val = d[n_i] - float(w_div @ X_div)
        e_div[n_i] = np.clip(e_val, -15.0, 15.0)
        if abs(e_val) < 15.0:
            w_div = w_div + 2.012 * e_val * X_div / (float(X_div @ X_div) + 1e-6)
    _, er_div = block_erle(d, e_div)
    er_div_view = np.clip(er_div, -14.5, 48.0)
    ax.plot(
        tcc[:len(er_div_view)],
        er_div_view,
        color=RED,
        ls="-",
        lw=1.85,
        marker="v",
        markevery=8,
        ms=4.8,
        label="μ=2.01（超界发散）",
    )
    ax.set_ylim(-16, 48)
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="center right", bbox_to_anchor=(0.99, 0.34), ncol=1, borderpad=0.28, labelspacing=0.22)
    ax.text(
        0.97,
        0.04,
        "μ>2 发散区（ERLE<0）",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=FS_SMALL,
        color=RED,
        fontweight="semibold",
    )
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig25_aec_nlms.png")


# ---- fig26：延迟对齐与合成近端测试信号时的冻结 ----
def fig_delay_dtd():
    N = int(1.6 * FS); taps = 128; delay = 300
    h = np.exp(-np.arange(taps) / 25) * np.random.default_rng(3001).standard_normal(taps)
    x = colored_x(N, seed=3002)
    xd = causal_delay(x, delay)
    echo = np.convolve(xd, h, mode="full")[:N]
    s = np.zeros(N)
    s[int(0.8 * FS):int(1.2 * FS)] = 0.7 * np.random.default_rng(3003).standard_normal(int(0.4 * FS))
    d = echo + s
    freeze = np.zeros(N, bool); freeze[int(0.8 * FS):int(1.2 * FS)] = True
    e_align, _, _ = nlms_run(xd, d, taps, 0.5, freeze)
    e_mis, _, _ = nlms_run(x, d, taps, 0.5, freeze)
    e_nof, _, _ = nlms_run(xd, d, taps, 0.5, None)
    tcc, er_align = block_erle(echo, e_align)
    _, er_mis = block_erle(echo, e_mis)
    _, er_nof = block_erle(echo, e_nof)
    invalid_intervals = [(0.8, 1.2)]
    er_align_view = mask_metric_intervals(tcc, er_align, invalid_intervals)
    er_mis_view = mask_metric_intervals(tcc, er_mis, invalid_intervals)
    er_nof_view = mask_metric_intervals(tcc, er_nof, invalid_intervals)
    pa = float(np.nanmean(er_align[(tcc > 0.45) & (tcc < 0.8)]))
    pm = float(np.nanmean(er_mis[(tcc > 0.45) & (tcc < 0.8)]))

    fig = plt.figure(figsize=(9.5, 7.8), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.06, h_pad=0.09, wspace=0.10, hspace=0.09)
    grid = fig.add_gridspec(2, 2, height_ratios=(1.04, 1.0))
    axes = [
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, 0]),
        fig.add_subplot(grid[1, 1]),
    ]
    set_clean_suptitle(fig, "延迟对齐与合成近端测试信号时的冻结", fontsize=FS_SUP)

    ax = axes[0]
    ax.set_title("(a) 参考—麦克风有符号互相关：反相负峰提醒与对齐物理含义", fontsize=FS_TITLE)
    seg = 4000
    corr = np.correlate(d[:seg], x[:seg], mode="full")
    lags = np.arange(len(corr)) - (seg - 1)
    corr = corr / np.max(np.abs(corr))
    tau_hat = int(lags[np.argmax(corr)])
    peak_value = float(corr[np.argmax(corr)])
    tau_neg = int(lags[np.argmin(corr)])
    neg_value = float(corr[np.argmin(corr)])

    ax.axhline(0.0, color=BORDER, lw=0.95, zorder=1)
    # 柔和底纹突出真实延迟与反相主负峰附近的关键搜索窗口
    ax.axvspan(delay - 6, tau_neg + 12, color=TINT_RED, alpha=0.85, zorder=1)
    ax.plot(lags, corr, color=PURPLE, lw=1.35, zorder=3)
    ax.axvline(delay, color=GREEN, ls="--", lw=1.7, zorder=4)
    ax.axvline(tau_hat, color=PURPLE, ls=":", lw=1.5, zorder=4)
    ax.plot(tau_neg, neg_value, "v", color=RED, ms=8.0, markeredgecolor=AXES_BG, markeredgewidth=0.9, zorder=6)
    ax.plot(tau_hat, peak_value, "^", color=PURPLE, ms=7.0, markeredgecolor=AXES_BG, markeredgewidth=0.8, zorder=6)

    add_callout_box(
        ax,
        f"真实纯延迟 {delay} 采样\n对齐后 128 抽头才可覆盖路径",
        xy=(delay, 0.36),
        xytext=(delay - 245, 0.45),
        color=GREEN,
        facecolor=TINT_GREEN,
        fontsize=FS_SMALL,
        rad=-0.10,
        ha="left",
        va="center",
    )
    add_callout_box(
        ax,
        f"最大正峰约 {tau_hat} 采样\n仅搜正峰会带来滞后偏置",
        xy=(tau_hat, peak_value),
        xytext=(tau_hat + 42, 0.45),
        color=PURPLE,
        facecolor=TINT_PURPLE,
        fontsize=FS_SMALL,
        rad=0.10,
        ha="left",
        va="center",
    )
    add_callout_box(
        ax,
        f"反相主负峰约 {tau_neg} 采样（{neg_value:.2f}）\n对齐应搜幅值峰值 |r|，勿漏反相",
        xy=(tau_neg, neg_value),
        xytext=(tau_neg + 42, -0.84),
        color=RED,
        facecolor=TINT_RED,
        fontsize=FS_SMALL,
        rad=-0.12,
        ha="left",
        va="center",
    )
    ax.text(
        0.02,
        0.08,
        "有色参考与多径反射会改变相关峰极性与位置",
        transform=ax.transAxes,
        fontsize=FS_SMALL,
        color=INK,
        va="bottom",
        ha="left",
        bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, lw=0.9, alpha=0.95, boxstyle="round,pad=0.30"),
    )
    ax.set_xlim(-45, delay + 235)
    ax.set_ylim(-1.18, 0.78)
    ax.set_xlabel("滞后（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("归一化有符号互相关", fontsize=FS_LABEL)
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)

    ax = axes[1]
    ax.set_title("(b) 使用真值 300 点对齐；滤波器 128 抽头", fontsize=FS_TITLE)
    ax.plot(
        tcc, er_align_view, color=BLUE, lw=1.85, marker="o", markevery=8, ms=4.8,
        label=f"真值对齐（指定窗约 {pa:.0f} dB）",
    )
    ax.plot(
        tcc, er_mis_view, color=MUTED, lw=1.6, ls="--", marker="s", markevery=8, ms=4.5,
        label=f"不对齐（单讲约 {pm:.0f} dB）",
    )
    ax.axvspan(0.8, 1.2, color=TINT_RED, alpha=0.85, zorder=0)
    ax.set_ylim(-10, 44)
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left")
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)

    ax = axes[2]
    ax.set_title("(c) 合成近端测试信号时的更新与恢复", fontsize=FS_TITLE)
    ax.plot(
        tcc, er_align_view, color=BLUE, lw=1.85, marker="o", markevery=8, ms=4.8,
        label="测试信号段冻结更新",
    )
    ax.plot(
        tcc, er_nof_view, color=RED, lw=1.7, ls="--", marker="^", markevery=8, ms=4.8,
        label="测试信号段继续更新",
    )
    ax.axvspan(0.8, 1.2, color=TINT_RED, alpha=0.90, zorder=0)
    ax.text(
        1.0,
        14.0,
        "合成近端段\n（非语音）",
        ha="center",
        va="center",
        fontsize=FS_SMALL,
        color=MUTED,
        fontweight="semibold",
    )
    ax.set_ylim(-10, 44)
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left")
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig26_aec_delay_dtd.png")
    print(f"对齐约 {pa:.1f} dB，不对齐约 {pm:.1f} dB")


# ---- fig27：非线性失配 ----
def fig_nonlinear():
    N = int(3.0 * FS); taps = 256
    r = np.random.default_rng(3101)
    h = np.exp(-np.arange(taps) / 60) * r.standard_normal(taps)
    x = colored_x(N, seed=3102); x = x / np.std(x) * 0.5
    echo_lin = np.convolve(x, h, mode="full")[:N]
    drive = 1.1
    echo_nl = np.convolve(np.tanh(drive * x) / np.tanh(drive), h, mode="full")[:N]
    e1, _, _ = nlms_run(x, echo_lin, taps, 0.3, None)
    e2, _, _ = nlms_run(x, echo_nl, taps, 0.3, None)
    t1, er1 = block_erle(echo_lin, e1, blk=800)
    t2, er2 = block_erle(echo_nl, e2, blk=800)
    p1 = float(np.nanmean(er1[t1 > 2.2])); p2 = float(np.nanmean(er2[t2 > 2.2]))

    fig = plt.figure(figsize=(9.4, 5.2), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.06, h_pad=0.08, wspace=0.08, hspace=0.06)
    set_clean_suptitle(fig, "线性路径匹配与非线性失配", fontsize=FS_SUP)
    gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.52, 1.0])

    ax = fig.add_subplot(gs[0])
    ax.set_title("(a) 线性路径与非线性路径", fontsize=FS_TITLE)
    ax.plot(
        t1, er1, color=BLUE, lw=1.9, ls="-", marker="o", markevery=8, ms=5.0,
        label=f"线性路径（后段均值 {p1:.0f} dB）",
    )
    ax.plot(
        t2, er2, color=RED, lw=2.1, ls="--", marker="s", markevery=8, ms=5.0,
        label=f"tanh 非线性路径（后段均值 {p2:.0f} dB）",
    )
    ax.set_ylim(-5, 46)
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL)
    ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left")
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(
        0.04,
        0.06,
        "参数：256 抽头，μ = 0.3，驱动系数 1.1",
        transform=ax.transAxes,
        fontsize=FS_SMALL,
        color=INK,
        bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, lw=0.9, alpha=0.95, boxstyle="round,pad=0.28"),
    )

    ax = fig.add_subplot(gs[1])
    ax.set_title("(b) tanh 非线性映射", fontsize=FS_TITLE)
    xx = np.linspace(-2, 2, 400)
    ax.plot(xx, xx, color=MUTED, ls="--", lw=1.6, label="线性割线 y = x")
    ax.plot(
        xx, np.tanh(1.1 * xx) / np.tanh(1.1), color=RED, ls="-", lw=2.1,
        marker="o", markevery=40, ms=5.0, label=r"$\tanh(1.1x)/\tanh(1.1)$",
    )
    ax.axvspan(1, 2, color=TINT_RED, alpha=0.90, zorder=0)
    ax.axvspan(-2, -1, color=TINT_RED, alpha=0.90, zorder=0)
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-2.15, 2.25)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("归一化输入幅度（无量纲）", fontsize=FS_LABEL)
    ax.set_ylabel("归一化输出幅度（无量纲）", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left", framealpha=0.96, handlelength=1.6)
    ax.grid(ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(
        0.96,
        0.05,
        "输入幅度增大后，\n输出逐渐偏离线性关系",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=FS_SMALL,
        color=RED,
        bbox=dict(fc=TINT_RED, ec=RED, lw=0.85, alpha=0.95, boxstyle="round,pad=0.26"),
    )
    save(fig, "fig27_aec_nonlinear.png")


def haar_delay_example():
    """两带正交 Haar、一拍纯延迟：返回完整与仅对角子带映射。

    分析使用相邻两点求和/差并除以 sqrt(2)，合成使用其转置。
    子带索引 m 的负时刻输入为零。仅对角映射保留精确的 G00、G11，
    丢弃 G01、G10；它不是训练后独立子带自适应器的性能结果。
    """
    x = np.array([1.0, 0.0, 0.0, 0.0])
    u = np.vstack(((x[::2] + x[1::2]) / np.sqrt(2.0),
                   (x[::2] - x[1::2]) / np.sqrt(2.0)))
    previous = np.pad(u[:, :-1], ((0, 0), (1, 0)))
    y_band = np.vstack((
        (previous[0] - previous[1] + u[0] + u[1]) / 2,
        (previous[0] - previous[1] - u[0] - u[1]) / 2,
    ))
    diagonal_band = np.vstack((
        (previous[0] + u[0]) / 2,
        -(previous[1] + u[1]) / 2,
    ))

    def synthesize(bands):
        result = np.empty(x.size)
        result[::2] = (bands[0] + bands[1]) / np.sqrt(2.0)
        result[1::2] = (bands[0] - bands[1]) / np.sqrt(2.0)
        return result

    return x, u, synthesize(y_band), synthesize(diagonal_band)


def fig_haar_crossband():
    """fig32：PR 滤波器组与一拍延迟后的交叉带项分开解释。"""
    x, _u, full, diagonal = haar_delay_example()
    fig = plt.figure(figsize=(9.4, 7.0), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.06, h_pad=0.08, wspace=0.06, hspace=0.08)
    set_clean_suptitle(fig, "两带 Haar：完美重建不等于逐带回声路径等价", fontsize=FS_SUP)
    grid = fig.add_gridspec(2, 1, height_ratios=(1.18, 1.0))

    ax = fig.add_subplot(grid[0])
    ax.set_title("(a) 真实一拍延迟在子带域展开为 2×2 交叉蝴蝶映射", fontsize=FS_TITLE)
    ax.set_xlim(0, 10.6); ax.set_ylim(0, 4.75); ax.axis("off")

    # 2x2 子带蝴蝶耦合虚线底框
    ax.add_patch(FancyBboxPatch(
        (3.45, 0.96), 3.76, 3.12,
        boxstyle="round,pad=0.0,rounding_size=0.14",
        fc=TINT_NEUTRAL, ec=BORDER, ls="--", lw=1.1, zorder=0,
    ))
    ax.text(5.33, 4.35, "2×2 交叉蝴蝶耦合", ha="center", va="center", fontsize=FS_SMALL, color=INK, fontweight="semibold")

    y_top, y_bot = 3.55, 1.45
    _rounded_box(ax, 0.08, 1.95, 1.16, 1.10, "播放参考\nx[n]", TINT_AMBER, edge=AMBER)
    _rounded_box(ax, 1.62, 1.18, 1.38, 2.64, "两带 Haar\n分析 + ↓2", TINT_BLUE, edge=BLUE)
    _flow_arrow(ax, (1.24, 2.50), (1.62, 2.50), color=BLUE, width=1.8)

    # 输入子带 u0, u1
    _flow_arrow(ax, (3.00, y_top), (4.62, y_top), color=BLUE, width=1.8)
    _flow_arrow(ax, (3.00, y_bot), (4.62, y_bot), color=BLUE, width=1.8)
    ax.plot([3.65, 3.65], [y_top, y_bot], "o", color=INK, ms=5.0, zorder=5)
    ax.text(3.30, y_top + 0.28, r"$u_0$", ha="center", va="center", fontsize=FS_SMALL, color=INK)
    ax.text(3.30, y_bot - 0.28, r"$u_1$", ha="center", va="center", fontsize=FS_SMALL, color=INK)

    # 同带支路 G00, G11
    _rounded_box(ax, 4.62, y_top - 0.27, 1.02, 0.54, r"$G_{00}$", TINT_BLUE, edge=BLUE, lw=1.5, text_color=BLUE)
    _rounded_box(ax, 4.62, y_bot - 0.27, 1.02, 0.54, r"$G_{11}$", TINT_BLUE, edge=BLUE, lw=1.5, text_color=BLUE)
    _flow_arrow(ax, (5.64, y_top), (6.58, y_top), color=BLUE, width=1.8)
    _flow_arrow(ax, (5.64, y_bot), (6.58, y_bot), color=BLUE, width=1.8)

    # 求和节点
    for y_sum in (y_top, y_bot):
        ax.add_patch(Circle((6.82, y_sum), 0.24, fc=AXES_BG, ec=CHARCOAL, lw=1.4, zorder=4))
        ax.text(6.82, y_sum, "Σ", ha="center", va="center", fontsize=FS_LABEL, color=INK, zorder=5)

    # 交叉带箭头 u0 -> v1 (G10) 与 u1 -> v0 (G01)
    _flow_arrow(ax, (3.65, y_top), (6.61, y_bot + 0.14), color=RED, width=2.2, zorder=3)
    _flow_arrow(ax, (3.65, y_bot), (6.61, y_top - 0.14), color=AMBER, width=2.2, zorder=3)
    ax.text(
        5.96, 2.02, r"$G_{10}$", ha="center", va="center", fontsize=FS_SMALL, color=RED,
        bbox=dict(fc=TINT_RED, ec=RED, lw=0.95, boxstyle="round,pad=0.18"), zorder=6,
    )
    ax.text(
        5.96, 2.98, r"$G_{01}$", ha="center", va="center", fontsize=FS_SMALL, color=AMBER,
        bbox=dict(fc=TINT_AMBER, ec=AMBER, lw=0.95, boxstyle="round,pad=0.18"), zorder=6,
    )

    # 输出轨 v0, v1 -> 合成 -> y[n]
    _flow_arrow(ax, (7.06, y_top), (7.74, y_top), color=BLUE, width=1.8)
    _flow_arrow(ax, (7.06, y_bot), (7.74, y_bot), color=BLUE, width=1.8)
    ax.text(7.40, y_top + 0.28, r"$v_0$", ha="center", va="center", fontsize=FS_SMALL, color=INK)
    ax.text(7.40, y_bot - 0.28, r"$v_1$", ha="center", va="center", fontsize=FS_SMALL, color=INK)

    _rounded_box(ax, 7.74, 1.18, 1.40, 2.64, "两带 Haar\n合成 + ↑2", TINT_BLUE, edge=BLUE)
    _rounded_box(ax, 9.52, 1.95, 1.00, 1.10, "回声\ny[n]", TINT_RED, edge=RED)
    _flow_arrow(ax, (9.14, 2.50), (9.52, 2.50), color=BLUE, width=1.8)

    ax.text(
        5.30, 0.42,
        r"同带：$G_{00}, G_{11}$   ｜   交叉带：$G_{01}=(1-z_b^{-1})/2,\ G_{10}=(z_b^{-1}-1)/2 \neq 0$",
        ha="center", va="center", fontsize=FS_SMALL, color=RED,
    )

    ax = fig.add_subplot(grid[1])
    ax.set_title("(b) 单位脉冲 x=[1,0,0,0]，真实路径 y[n]=x[n−1]", fontsize=FS_TITLE)
    positions = np.arange(x.size)
    ax.bar(
        positions - 0.17, full, width=0.31, color=CHARCOAL, edgecolor=INK,
        label="完整子带映射＝直接延迟",
    )
    ax.bar(
        positions + 0.17, diagonal, width=0.31, color=AXES_BG, edgecolor=BLUE,
        hatch="///", lw=1.4, label="仅保留精确同带项",
    )
    ax.text(1 - 0.17, 1.03, "1.0", ha="center", va="bottom", fontsize=FS_SMALL, color=INK)
    ax.text(1 + 0.17, 0.53, "0.5", ha="center", va="bottom", fontsize=FS_SMALL, color=BLUE)
    ax.text(3 + 0.17, 0.53, "0.5", ha="center", va="bottom", fontsize=FS_SMALL, color=RED)
    add_callout_box(
        ax,
        "交叉带缺失伪回声",
        xy=(3.17, 0.64),
        xytext=(2.25, 0.88),
        color=RED,
        facecolor=TINT_RED,
        fontsize=FS_SMALL,
        rad=-0.10,
        ha="center",
        va="center",
    )
    ax.set_xticks(positions)
    ax.set_xlabel("输出采样索引 n（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("输出幅度（无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(-0.06, 1.40)
    ax.legend(fontsize=FS_SMALL, ncols=2, loc="upper right")
    ax.grid(axis="y", ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig32_aec_subband.png")


def adaptive_state_example():
    """fig33 的精确小例数据；三种方法的纵轴不作为彼此性能比较。"""
    weights = np.array([0.8, 0.2])
    kappas = np.array([-1.0, 0.0, 1.0])
    gains = np.array([
        (1 - kappa) / (2 * weights.size)
        + (1 + kappa) * np.abs(weights) / (2 * np.sum(np.abs(weights)))
        for kappa in kappas
    ])
    p_initial = np.eye(2)
    p_after_first = np.diag([2 / 3, 2.0])
    p_after_second = np.array([[20, -16], [-16, 28]], dtype=float) / 19
    rls_matrices = np.stack((p_initial, p_after_first, p_after_second))
    # 标量 X=1；三组条件分别是常规、假定观测方差增大、假定先验方差增大。
    prior_variances = np.array([1.0, 1.0, 4.0])
    observation_variances = np.array([1.0, 10.0, 1.0])
    kalman_gains = prior_variances / (prior_variances + observation_variances)
    return kappas, gains, rls_matrices, kalman_gains


def fig_adaptive_state_examples():
    """fig33：1x3 对比 IPNLMS 抽头分配、RLS 白化椭圆一步直达与 Kalman 增益控制。"""
    kappas, gains, _rls_matrices, kalman_gains = adaptive_state_example()
    fig = plt.figure(figsize=(9.5, 4.70), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.05, h_pad=0.08, wspace=0.10, hspace=0.06)
    set_clean_suptitle(fig, "IPNLMS、RLS 与 Kalman：三种状态驱动的更新机制", fontsize=FS_SUP)
    grid = fig.add_gridspec(1, 3, width_ratios=(1.02, 1.32, 0.96))

    # (a) IPNLMS 抽头更新份额
    ax = fig.add_subplot(grid[0, 0])
    ax.set_title("(a) IPNLMS：κ 调节抽头份额", fontsize=FS_TITLE)
    positions = np.arange(kappas.size)
    bars0 = ax.bar(
        positions - 0.19, gains[:, 0], width=0.33, color=BLUE,
        edgecolor=INK, lw=1.0, label="抽头 0 的 g₀",
    )
    bars1 = ax.bar(
        positions + 0.19, gains[:, 1], width=0.33, color=AXES_BG,
        edgecolor=RED, hatch="///", lw=1.35, label="抽头 1 的 g₁",
    )
    for idx_k, (bar, val) in enumerate(zip(bars0, gains[:, 0])):
        dx = -0.05 if idx_k == 0 else 0.0
        ax.text(
            bar.get_x() + bar.get_width() / 2.0 + dx, val + 0.025,
            f"{val:.2f}", ha="center", va="bottom", fontsize=FS_SMALL, color=BLUE,
        )
    for idx_k, (bar, val) in enumerate(zip(bars1, gains[:, 1])):
        dx = 0.05 if idx_k == 0 else 0.0
        ax.text(
            bar.get_x() + bar.get_width() / 2.0 + dx, val + 0.025,
            f"{val:.2f}", ha="center", va="bottom", fontsize=FS_SMALL, color=RED,
        )
    ax.set_xticks(positions, ["κ=−1\n均匀", "κ=0\n混合", "κ=+1\n比例"])
    ax.set_ylabel("归一化份额 g（无量纲）", fontsize=FS_LABEL)
    ax.set_xlim(-0.58, 2.58)
    ax.set_ylim(0, 1.18)
    ax.legend(fontsize=FS_SMALL, loc="upper left", frameon=True)
    ax.grid(axis="y", ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)

    # (b) RLS 2D 误差椭圆等高线 + 白化一步直指谷底 vs NLMS 锯齿路径
    ax = fig.add_subplot(grid[0, 1])
    ax.set_title("(b) RLS 白化直指谷底 vs NLMS 锯齿", fontsize=FS_TITLE)

    # 强相关二维输入协方差（条件数约 12.3，形成狭长倾斜误差椭圆）
    R_xx = np.array([[1.0, 0.85], [0.85, 1.0]], dtype=float)
    w_star = np.array([1.0, 0.16], dtype=float)
    w0 = np.array([-0.36, 0.86], dtype=float)

    # 计算误差等高线 J(w) = (w - h)^T R (w - h)
    w0_grid = np.linspace(-0.64, 1.44, 220)
    w1_grid = np.linspace(-0.42, 2.02, 220)
    W0, W1 = np.meshgrid(w0_grid, w1_grid)
    d0 = W0 - w_star[0]
    d1 = W1 - w_star[1]
    J = R_xx[0, 0] * d0**2 + 2.0 * R_xx[0, 1] * d0 * d1 + R_xx[1, 1] * d1**2

    levels = [0.04, 0.14, 0.32, 0.60, 1.05, 1.70, 2.60]
    ax.contourf(
        W0, W1, J, levels=[0.0, *levels],
        colors=["#DCE8F2", "#E6EFF6", "#EEF4F8", "#F4F6F7", "#F8F6F2", "#FAF8F3", "#FAF9F6", "#FAF9F6"],
        alpha=0.85, zorder=1,
    )
    ax.contour(W0, W1, J, levels=levels, colors=BORDER, linewidths=0.95, zorder=2)

    # 未白化梯度 / 期望 NLMS 步进：在窄谷短轴方向剧烈锯齿往返，沿长轴缓慢蠕动
    mu_gd = 0.95
    nlms_path = [w0.copy()]
    w_cur = w0.copy()
    for _ in range(12):
        w_cur = w_cur - mu_gd * (R_xx @ (w_cur - w_star))
        nlms_path.append(w_cur.copy())
    nlms_path = np.asarray(nlms_path)

    # RLS 白化（左乘 P = R^{-1}）：非对角去相关，一步直指谷底 w_star
    P_inv = np.linalg.inv(R_xx)
    w_rls_next = w0 - P_inv @ (R_xx @ (w0 - w_star))

    ax.plot(
        nlms_path[:, 0], nlms_path[:, 1],
        color=RED, ls="--", lw=1.7, marker="o", ms=3.8,
        markerfacecolor=AXES_BG, markeredgewidth=1.2,
        zorder=4, label="NLMS 锯齿路径",
    )
    # 绿色粗箭头表示 RLS 白化一步直达
    _flow_arrow(
        ax, (w0[0], w0[1]), (w_rls_next[0], w_rls_next[1]),
        color=GREEN, width=2.4, zorder=6,
    )
    ax.plot(w0[0], w0[1], "o", color=CHARCOAL, ms=6.2, zorder=7)
    ax.plot(
        w_star[0], w_star[1], "*", color=GREEN, ms=11.5,
        markeredgecolor=INK, markeredgewidth=0.7, zorder=8,
    )

    ax.text(
        w0[0] - 0.14, w0[1] + 0.14, r"起点 $\vec{w}_0$",
        ha="left", va="bottom", fontsize=FS_SMALL, color=CHARCOAL, fontweight="semibold",
    )
    ax.text(
        w_star[0] + 0.02, w_star[1] - 0.16, r"谷底 $\vec{h}$",
        ha="center", va="top", fontsize=FS_SMALL, color=GREEN, fontweight="semibold",
    )
    ax.text(
        0.97, 0.97,
        "RLS 非对角白化（" + r"$\mathbf{P}=\mathbf{R}^{-1}$" + "）\n去相关一步直指谷底",
        transform=ax.transAxes,
        ha="right", va="top",
        fontsize=FS_SMALL, color=GREEN,
        bbox=dict(fc=TINT_GREEN, ec=GREEN, lw=0.95, alpha=0.96, boxstyle="round,pad=0.26"),
        zorder=9,
    )
    ax.text(
        0.03, 0.04,
        "NLMS 标量步长\n窄谷锯齿爬行",
        transform=ax.transAxes,
        ha="left", va="bottom",
        fontsize=FS_SMALL, color=RED,
        bbox=dict(fc=TINT_RED, ec=RED, lw=0.95, alpha=0.96, boxstyle="round,pad=0.26"),
        zorder=9,
    )

    ax.set_xlim(-0.64, 1.44)
    ax.set_ylim(-0.42, 2.02)
    ax.set_xlabel(r"抽头权重 $w_0$", fontsize=FS_LABEL)
    ax.set_ylabel(r"抽头权重 $w_1$", fontsize=FS_LABEL)
    ax.grid(ls="--", alpha=0.45)
    ax.tick_params(labelsize=FS_TINY)

    # (c) Kalman 给定方差下的标量增益
    ax = fig.add_subplot(grid[0, 2])
    ax.set_title("(c) Kalman：方差控制增益", fontsize=FS_TITLE)
    labels = [
        "基准\n" + r"$P^-\!=1$" + "\n" + r"$\Psi\!=1$",
        "双讲\n" + r"$P^-\!=1$" + "\n" + r"$\Psi\!=10$",
        "突变\n" + r"$P^-\!=4$" + "\n" + r"$\Psi\!=1$",
    ]
    bars = ax.bar(
        np.arange(3), kalman_gains, width=0.54,
        color=[BLUE, AXES_BG, GREEN],
        edgecolor=[INK, RED, INK],
        hatch=["", "///", ""], lw=1.35,
    )
    val_colors = [BLUE, RED, GREEN]
    for bar, gain, vc in zip(bars, kalman_gains, val_colors):
        ax.text(
            bar.get_x() + bar.get_width() / 2.0, gain + 0.03,
            f"{gain:.3f}", ha="center", va="bottom", fontsize=FS_SMALL, color=vc, fontweight="semibold",
        )
    ax.set_xticks(np.arange(3), labels)
    ax.set_ylabel("K，X=1（无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(0, 1.18)
    ax.grid(axis="y", ls="--", alpha=0.65)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(
        0.50, 0.95,
        r"$K = P^-/(P^-+\Psi)$",
        transform=ax.transAxes,
        ha="center", va="top",
        fontsize=FS_SMALL, color=INK,
        bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, lw=0.9, alpha=0.95, boxstyle="round,pad=0.25"),
    )
    save(fig, "fig33_aec_four_methods.png")


def fig_pbfdaf_flow():
    """fig34：PBFDAF 重叠保存拼块、前段混叠丢弃/后段有效块保留与受控权重更新。"""
    fig = plt.figure(figsize=(9.5, 9.1), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.05, h_pad=0.08, wspace=0.05, hspace=0.07)
    set_clean_suptitle(fig, "PBFDAF：重叠保存拼块、有效输出与受控权重更新", fontsize=FS_SUP)
    grid = fig.add_gridspec(2, 1, height_ratios=(1.18, 0.92))
    prediction_ax = fig.add_subplot(grid[0])
    update_ax = fig.add_subplot(grid[1])

    # ---- (a) 预测支路：重叠保存拼块 + 2N IFFT 前后半块视觉对齐 ----
    prediction_ax.set_title(
        "(a) 重叠保存预测：拼块 [旧样本 | 新样本] 经 2N 点 FFT，仅保留后 N 点有效卷积",
        fontsize=FS_TITLE, pad=8,
    )
    prediction_ax.set_xlim(0.0, 15.6)
    prediction_ax.set_ylim(0.0, 7.65)
    prediction_ax.axis("off")

    # 顶层：物理声学路径
    _rounded_box(prediction_ax, 0.20, 5.95, 1.85, 0.95, "播放参考\n$x[n],\\,b_m$", TINT_AMBER, edge=AMBER)
    _rounded_box(prediction_ax, 2.45, 5.95, 2.25, 0.95, "线性等效路径\n$h$", TINT_BLUE, edge=BLUE)
    _rounded_box(prediction_ax, 5.10, 5.95, 1.65, 0.95, "真实回声\n$y_m$", TINT_RED, edge=RED)
    _rounded_box(prediction_ax, 7.15, 5.95, 2.45, 0.95, "麦克风叠加\n$y_m+s_m+v_m$", TINT_RED, edge=RED)
    _rounded_box(prediction_ax, 10.00, 5.95, 1.55, 0.95, "麦克风\n$d_m$", TINT_RED, edge=RED)
    for start, end in [
        ((2.05, 6.425), (2.45, 6.425)),
        ((4.70, 6.425), (5.10, 6.425)),
        ((6.75, 6.425), (7.15, 6.425)),
        ((9.60, 6.425), (10.00, 6.425)),
    ]:
        _flow_arrow(prediction_ax, start, end, color=CHARCOAL, width=1.65)
    prediction_ax.text(8.375, 7.36, "近端 $s_m$、噪声 $v_m$", ha="center", va="center", fontsize=FS_SMALL, color=RED)
    _flow_arrow(prediction_ax, (8.375, 7.18), (8.375, 6.90), color=RED, width=1.6)

    # 中层：左侧 2N 重叠保存拼块数组条 [上一块旧样本 | 本块新样本]
    os_x, os_y, os_h = 0.20, 3.30, 1.05
    half_w = 1.90
    prediction_ax.add_patch(Rectangle(
        (os_x, os_y), half_w, os_h,
        fc=TINT_AMBER, ec=AMBER, lw=1.45, zorder=3,
    ))
    prediction_ax.add_patch(Rectangle(
        (os_x + half_w, os_y), half_w, os_h,
        fc=TINT_BLUE, ec=BLUE, lw=1.45, zorder=3,
    ))
    prediction_ax.text(
        os_x + half_w / 2.0, os_y + os_h / 2.0,
        "上一块旧样本\n$b_{m-1}$（$N$点）",
        ha="center", va="center", fontsize=FS_SMALL, color=INK, linespacing=1.18, zorder=4,
    )
    prediction_ax.text(
        os_x + 1.5 * half_w, os_y + os_h / 2.0,
        "本块新样本\n$b_m$（$N$点）",
        ha="center", va="center", fontsize=FS_SMALL, color=INK, linespacing=1.18, zorder=4,
    )
    prediction_ax.text(
        os_x + half_w, os_y - 0.30,
        "重叠保存输入拼块 $u_m=[b_{m-1}\\mid b_m]$（共 $2N$ 点）",
        ha="center", va="center", fontsize=FS_SMALL, color=BLUE, fontweight="semibold",
    )
    # 播放参考分出进入右半块（新样本），左半块保留上块历史
    prediction_ax.plot([1.125, 1.125, 3.05], [5.95, 4.94, 4.94], color=BLUE, lw=1.65, zorder=3)
    _flow_arrow(prediction_ax, (3.05, 4.94), (3.05, os_y + os_h), color=BLUE, width=1.65)
    prediction_ax.text(
        2.12, 5.42, "新块移入", ha="center", va="center", fontsize=FS_SMALL, color=BLUE,
        linespacing=1.12, bbox=dict(fc=PAPER_BG, ec="none", pad=1.0), zorder=5,
    )

    # 中层主链：2N FFT -> 参考谱历史 -> 分区乘积求和 -> 2N IFFT
    _rounded_box(prediction_ax, 4.35, 3.30, 1.32, 1.05, "$2N$ 点\nFFT", TINT_BLUE, edge=BLUE)
    _rounded_box(prediction_ax, 6.02, 3.30, 2.05, 1.05, "参考谱历史\n$X_m,\\ldots$", TINT_BLUE, edge=BLUE)
    _rounded_box(prediction_ax, 8.42, 3.30, 2.38, 1.05, "分区乘积求和\n$Q_m$", TINT_GREEN, edge=GREEN)
    _rounded_box(prediction_ax, 11.16, 3.30, 1.35, 1.05, "$2N$ 点\nIFFT", TINT_BLUE, edge=BLUE)
    for start, end in [
        ((os_x + 2.0 * half_w, 3.825), (4.35, 3.825)),
        ((5.67, 3.825), (6.02, 3.825)),
        ((8.07, 3.825), (8.42, 3.825)),
        ((10.80, 3.825), (11.16, 3.825)),
    ]:
        _flow_arrow(prediction_ax, start, end, color=BLUE, width=1.65)

    # 旧权重注入
    _rounded_box(prediction_ax, 8.48, 4.78, 2.26, 0.72, "旧权重 $W_p(m)$", TINT_PURPLE, edge=PURPLE)
    _flow_arrow(prediction_ax, (9.61, 4.78), (9.61, 4.35), color=PURPLE, width=1.65)

    # 底行：视觉对齐的 2N 点循环卷积输出数组条（左半丢弃混叠 / 右半保留线性卷积有效块）
    out_x, out_y, out_h, out_half_w = 6.00, 1.00, 1.12, 2.48
    prediction_ax.add_patch(Rectangle(
        (out_x, out_y), out_half_w, out_h,
        fc=TINT_RED, ec=RED, lw=1.4, ls="--", hatch="///", zorder=3,
    ))
    prediction_ax.add_patch(Rectangle(
        (out_x + out_half_w, out_y), out_half_w, out_h,
        fc=TINT_GREEN, ec=GREEN, lw=1.8, zorder=3,
    ))
    prediction_ax.text(
        out_x + out_half_w / 2.0, out_y + out_h / 2.0,
        "舍前 $N$ 点\n循环混叠（丢弃）",
        ha="center", va="center", fontsize=FS_SMALL, color=RED, linespacing=1.18,
        bbox=dict(fc=TINT_RED, ec="none", alpha=0.88, pad=1.2), zorder=5,
    )
    prediction_ax.text(
        out_x + 1.5 * out_half_w, out_y + out_h / 2.0,
        "取后 $N$ 点\n线性卷积有效块 $\\hat y_m$",
        ha="center", va="center", fontsize=FS_SMALL, color=GREEN, fontweight="semibold",
        linespacing=1.18, zorder=5,
    )
    prediction_ax.text(
        out_x + out_half_w, out_y - 0.36,
        "2N 点循环卷积输出：丢弃前段混叠，仅留后段有效预测",
        ha="center", va="center", fontsize=FS_SMALL, color=INK,
    )

    # 2N IFFT 输出折线接入输出数组条顶中点
    prediction_ax.plot([11.835, 11.835, out_x + out_half_w], [3.30, 2.62, 2.62], color=BLUE, lw=1.65, zorder=3)
    _flow_arrow(prediction_ax, (out_x + out_half_w, 2.62), (out_x + out_half_w, out_y + out_h), color=BLUE, width=1.65)

    # 求和节点 Σ 与有效误差 e_m = d_m - \hat y_m
    sum_cx, sum_cy = 12.15, 1.56
    prediction_ax.add_patch(Circle((sum_cx, sum_cy), 0.34, fc=AXES_BG, ec=CHARCOAL, lw=1.45, zorder=4))
    prediction_ax.text(sum_cx, sum_cy, "Σ", ha="center", va="center", fontsize=FS_LABEL + 1.5, color=INK, zorder=5)
    _flow_arrow(prediction_ax, (out_x + 2.0 * out_half_w, sum_cy), (sum_cx - 0.34, sum_cy), color=GREEN, width=1.9)
    prediction_ax.text(11.38, sum_cy + 0.28, "−", ha="center", va="center", fontsize=FS_LABEL, color=GREEN, fontweight="semibold")

    # 麦克风 d_m 走右侧绕行注入 Σ 顶端
    prediction_ax.plot([11.55, 13.55, 13.55, sum_cx], [6.425, 6.425, 2.38, 2.38], color=RED, lw=1.6, zorder=3)
    _flow_arrow(prediction_ax, (sum_cx, 2.38), (sum_cx, sum_cy + 0.34), color=RED, width=1.6)
    prediction_ax.text(sum_cx + 0.28, 2.10, "+", ha="center", va="center", fontsize=FS_LABEL, color=RED, fontweight="semibold")

    _flow_arrow(prediction_ax, (sum_cx + 0.34, sum_cy), (12.98, sum_cy), color=GREEN, width=1.8)
    prediction_ax.text(13.08, sum_cy, r"$e_m=d_m-\hat y_m$", ha="left", va="center", fontsize=FS_SMALL, color=INK, fontweight="semibold")

    # 左下角公式卡（收窄宽度，与右侧输出数组条说明留足安全间隔）
    prediction_ax.text(
        0.20, 0.92,
        "$Q_m=\\sum_pW_pX_{m-p}$（省频点 $k$）\n"
        "双倍块长 $2N$ 使混叠仅落前 $N$ 点；\n"
        "$h$ 含器件小信号响应。",
        fontsize=FS_SMALL, color=INK, va="bottom", ha="left", linespacing=1.38,
        bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, lw=0.9, boxstyle="round,pad=0.30"),
    )

    # ---- (b) 更新支路：误差前置补零数组条 + 梯度约束与冻结控制 ----
    update_ax.set_title("(b) 有效误差驱动下一块候选权重；冻结仅关闭权重更新", fontsize=FS_TITLE, pad=8)
    update_ax.set_xlim(0.0, 15.6)
    update_ax.set_ylim(-0.30, 6.35)
    update_ax.axis("off")

    # 顶行：有效误差 -> [0_N | e_m] 补零数组条 -> 2N FFT
    _rounded_box(update_ax, 0.20, 4.65, 1.65, 0.95, "有效误差\n$e_m$", TINT_GREEN, edge=GREEN)

    ep_x, ep_y, ep_h, ep_hw = 2.25, 4.65, 0.95, 1.78
    update_ax.add_patch(Rectangle((ep_x, ep_y), ep_hw, ep_h, fc=TINT_NEUTRAL, ec=MUTED, lw=1.3, zorder=3))
    update_ax.add_patch(Rectangle((ep_x + ep_hw, ep_y), ep_hw, ep_h, fc=TINT_GREEN, ec=GREEN, lw=1.4, zorder=3))
    update_ax.text(
        ep_x + ep_hw / 2.0, ep_y + ep_h / 2.0, "前置 $N$ 个零\n$0_N$",
        ha="center", va="center", fontsize=FS_SMALL, color=MUTED, linespacing=1.18, zorder=4,
    )
    update_ax.text(
        ep_x + 1.5 * ep_hw, ep_y + ep_h / 2.0, "有效误差\n$e_m$",
        ha="center", va="center", fontsize=FS_SMALL, color=INK, linespacing=1.18, zorder=4,
    )
    _rounded_box(update_ax, 6.22, 4.65, 1.72, 0.95, "$2N$ 点 FFT\n得到 $E_m$", TINT_BLUE, edge=BLUE)
    _flow_arrow(update_ax, (1.85, 5.125), (ep_x, 5.125), color=GREEN, width=1.65)
    _flow_arrow(update_ax, (ep_x + 2.0 * ep_hw, 5.125), (6.22, 5.125), color=GREEN, width=1.65)

    # 外部冻结控制
    _rounded_box(update_ax, 9.15, 4.65, 2.75, 0.95, "外部冻结控制\n仅关闭权重更新", TINT_AMBER, edge=PURPLE, ls="--", lw=1.4)

    # 中行：参考谱历史 -> 归一化分母 -> 候选更新量 -> 加旧权重 -> 时域投影 -> 下一块权重
    _rounded_box(update_ax, 0.20, 2.55, 2.05, 1.02, "参考谱历史\n$X_m,\\ldots$", TINT_BLUE, edge=BLUE)
    _rounded_box(update_ax, 2.65, 2.55, 2.20, 1.02, "归一化分母\n$R_m$", TINT_BLUE, edge=BLUE)
    _rounded_box(update_ax, 5.25, 2.55, 1.92, 1.02, "候选更新量\n$\\Delta W_p$", TINT_GREEN, edge=GREEN)
    _rounded_box(update_ax, 7.57, 2.55, 1.92, 1.02, "加旧权重\n$\\widetilde W_p$", TINT_GREEN, edge=GREEN)
    _rounded_box(update_ax, 9.89, 2.55, 2.65, 1.02, "若约束：时域投影\n清零后 $N$ 点", TINT_PURPLE, edge=PURPLE)
    _rounded_box(update_ax, 12.94, 2.55, 2.40, 1.02, "下一块权重\n$W_p(m+1)$", TINT_GREEN, edge=GREEN, lw=1.55)
    for start, end in [
        ((2.25, 3.06), (2.65, 3.06)),
        ((4.85, 3.06), (5.25, 3.06)),
        ((7.17, 3.06), (7.57, 3.06)),
        ((9.49, 3.06), (9.89, 3.06)),
        ((12.54, 3.06), (12.94, 3.06)),
    ]:
        _flow_arrow(update_ax, start, end, color=BLUE, width=1.65)

    # E_m 向下注入候选更新量；冻结控制（紫色虚线箭头）斜向阻断候选更新量
    _flow_arrow(update_ax, (7.08, 4.65), (6.10, 3.57), color=GREEN, width=1.7)
    _flow_arrow(update_ax, (9.80, 4.65), (6.48, 3.57), color=PURPLE, style="--", width=1.85)

    # 复参考共轭支路
    update_ax.plot([1.225, 1.225, 6.21], [2.55, 1.96, 1.96], color=BLUE, lw=1.55, zorder=3)
    _flow_arrow(update_ax, (6.21, 1.96), (6.21, 2.55), color=BLUE, width=1.55)
    update_ax.text(3.70, 1.66, r"复参考共轭 $X_{m-p}^*$", ha="center", va="center", fontsize=FS_SMALL, color=BLUE)

    # 旧权重注入（第 2 条紫色箭头）
    _rounded_box(update_ax, 7.46, 1.20, 2.14, 0.68, "旧权重 $W_p(m)$", TINT_PURPLE, edge=PURPLE)
    _flow_arrow(update_ax, (8.53, 1.88), (8.53, 2.55), color=PURPLE, width=1.7)

    # 不约束旁路
    update_ax.plot([9.49, 11.20, 14.14], [2.72, 1.68, 1.68], color=MUTED, lw=1.4, ls="--", zorder=3)
    _flow_arrow(update_ax, (14.14, 1.68), (14.14, 2.55), color=MUTED, style="--", width=1.4)
    update_ax.text(12.60, 1.32, "不约束：直接提交候选", ha="center", va="center", fontsize=FS_SMALL, color=MUTED)

    # 左下角注记
    update_ax.text(
        0.20, -0.18,
        r"$R_m=\sum_q |X_{m-q}|^2+\delta,\ \Delta W_p=\mu X_{m-p}^*E_m/R_m$" + "\n"
        "冻结时保留旧权重，参考历史仍移位；末分区的补位也清零。",
        fontsize=FS_SMALL, color=INK, va="bottom", ha="left", linespacing=1.32,
        bbox=dict(fc=TINT_NEUTRAL, ec=BORDER, lw=0.9, boxstyle="round,pad=0.28"),
    )
    save(fig, "fig34_aec_pbfdaf_flow.png")


if __name__ == "__main__":
    fig_nlms()
    fig_delay_dtd()
    fig_nonlinear()
    fig_haar_crossband()
    fig_adaptive_state_examples()
    fig_pbfdaf_flow()
    print("ALL DONE")
