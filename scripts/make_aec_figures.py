# -*- coding: utf-8 -*-
"""回声消除专题插图：图 25、26、27、32～34。

用法（仓库根目录）：
    .venv/bin/python scripts/make_aec_figures.py  # 图 25、26、27、32～34 → figures/
函数与图号对照：fig_nlms→图25、fig_delay_dtd→图26、fig_nonlinear→图27、
fig_haar_crossband→图32、fig_adaptive_state_examples→图33、
fig_pbfdaf_flow→图34。
"""
import hashlib
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from matplotlib import gridspec
from pathlib import Path

# Direct ``python scripts/make_aec_figures.py`` must see the repository package.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from codes.chapters.ch02.core.conventions import finite_real_array, finite_real_scalar

OUT = Path(os.environ.get("AEC_FIGURE_DIR", Path(__file__).parent.parent / "figures"))
OUT.mkdir(exist_ok=True)
C_MAIN, C_BLUE, C_RED, C_GREEN, C_ORANGE, C_PURPLE = "#1E242B", "#1F5A92", "#B84A2E", "#237263", "#C67B1E", "#764B84"
# 9.8 in 宽图缩放到 A4 正文约 165 mm 后，11 pt 约为 7.3 pt。
# FS_TINY 只用于刻度；轴名、图例、框字和承担结论的注释不得低于 FS_SMALL。
FS_SUP, FS_TITLE, FS_LABEL, FS_SMALL, FS_TINY = 15, 13, 11, 11, 10
plt.rcParams.update({
    "font.sans-serif": ["PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Arial Unicode MS"],
    "axes.unicode_minus": False,
    "text.color": "#1E242B",
    "axes.labelcolor": "#1E242B",
    "axes.edgecolor": "#4A5058",
    "axes.linewidth": 0.9,
    "axes.axisbelow": True,
    "xtick.color": "#3A3F45",
    "ytick.color": "#3A3F45",
    "grid.color": "#DFDCD4",
    "grid.linestyle": "--",
    "grid.linewidth": 0.65,
    "grid.alpha": 0.65,
    "legend.facecolor": "#FAF9F6",
    "legend.edgecolor": "#DDD8CE",
    "legend.framealpha": 0.92,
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
                    patch.set_edgecolor("#3D454F")
    if fig.get_constrained_layout():
        pads = getattr(fig, "_custom_constrained_pads", None) or dict(
            w_pad=0.06, h_pad=0.09, wspace=0.05, hspace=0.06
        )
        fig.set_layout_engine("constrained", **pads)
    fig.savefig(
        OUT / name,
        dpi=150,
        bbox_inches="tight",
        facecolor="white",
        metadata={**figure_metadata(), "FigureFilename": Path(name).name},
    )
    plt.close(fig)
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
        input_log = log_power(echo[start:start+blk])
        residual_log = log_power(e[start:start+blk])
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

# ---- 图25：NLMS 路径估计 ----
def fig_nlms():
    N = int(1.6 * FS); taps = 128
    h = np.exp(-np.arange(taps) / 25) * np.random.default_rng(2801).standard_normal(taps)
    x = colored_x(N, seed=2802); d = np.convolve(x, h, mode="full")[:N]
    e, snaps, _w, mism, snapshot_samples = nlms_adaptation_trace(
        x, d, taps, 0.5, None, snapshot_interval=100, true_path=h
    )
    tc = snapshot_samples / FS
    tcc, erle = block_erle(d, e)
    fig = plt.figure(figsize=(9.4, 7.6), layout="constrained")
    fig._custom_constrained_pads = dict(w_pad=0.06, h_pad=0.09, wspace=0.12, hspace=0.08)
    grid = fig.add_gridspec(2, 2, height_ratios=(1.05, 1.0))
    axes = [
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, 0]),
        fig.add_subplot(grid[1, 1]),
    ]
    fig.suptitle("图25 NLMS 自适应：路径估计逐步逼近真实响应", fontsize=FS_SUP)
    ax = axes[0]; ax.set_title("(a) ŵ 逐步逼近 h（前 36 抽头）", fontsize=FS_TITLE)
    taps_view = 36
    idx = np.arange(taps_view)
    ax.axhline(0.0, color="#C8C2B8", lw=0.9, zorder=1)
    stems = ax.stem(
        idx, h[:taps_view], linefmt="#8C929A", markerfmt="o", basefmt=" ",
        label="真实路径 h",
    )
    stems.stemlines.set_linewidth(2.0)
    stems.stemlines.set_alpha(0.85)
    stems.stemlines.set_zorder(2)
    stems.markerline.set_color("#5B626B")
    stems.markerline.set_markersize(5.0)
    stems.markerline.set_zorder(3)
    cb_styles = [
        (C_ORANGE, "--", "s"),
        (C_GREEN, "-.", "^"),
        (C_BLUE, "-", "o"),
    ]
    # 选取 3 个关键里程碑快照（300、1200、6000 步），避免多线缠绕。
    pick = [3, 12, 60]
    for style_index, (j, (c, ls, mk)) in enumerate(zip(pick, cb_styles)):
        mfc = "white" if mk == "o" else c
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
    ax.set_ylim(-2.15, 1.55)
    ax.set_xlabel("抽头索引 ℓ（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("滤波器系数（无量纲）", fontsize=FS_LABEL)
    handles, labels = ax.get_legend_handles_labels()
    # Keep true path first in legend order: h, 300, 1200, 6000 steps.
    if labels and labels[-1] == "真实路径 h":
        handles = [handles[-1], *handles[:-1]]
        labels = [labels[-1], *labels[:-1]]
    ax.legend(handles, labels, fontsize=FS_SMALL, ncols=4, loc="upper right")
    ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    ax = axes[1]; ax.set_title("(b) 失配下降，ERLE 上升", fontsize=FS_TITLE)
    line_mism, = ax.plot(
        tc, mism, color=C_RED, ls="-", lw=1.8, marker="o", markevery=20,
        ms=4.8, label="系数失配（左轴）",
    )
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL); ax.tick_params(labelsize=FS_TINY)
    ax2 = ax.twinx()
    line_erle, = ax2.plot(
        tcc, erle, color=C_BLUE, ls="--", lw=1.8, marker="s", markevery=6,
        ms=4.8, label="ERLE（右轴）",
    )
    ax.tick_params(axis="y", labelsize=FS_TINY, colors=C_RED)
    ax2.tick_params(axis="y", labelsize=FS_TINY, colors=C_BLUE)
    ax.set_ylabel("失配 (dB)", fontsize=FS_LABEL, color=C_RED)
    ax2.set_ylabel("ERLE (dB)", fontsize=FS_LABEL, color=C_BLUE)
    ax2.legend(
        [line_mism, line_erle],
        ["系数失配（左轴）", "ERLE（右轴）"],
        loc="center right",
        fontsize=FS_SMALL,
    )
    ax.grid(ls=":", alpha=0.5)
    ax = axes[2]; ax.set_title("(c) 步长 μ 对收敛速度的影响", fontsize=FS_TITLE)
    step_styles = [(0.2, C_BLUE, "-", "o"), (0.5, C_ORANGE, "--", "s"),
                   (1.0, C_RED, "-.", "^")]
    for mu, c, ls, marker in step_styles:
        ee, _, _ = nlms_run(x, d, taps, mu, None)
        _, er = block_erle(d, ee)
        ax.plot(tcc[:len(er)], er, color=c, ls=ls, marker=marker,
                markevery=8, label=f"μ={mu}")
    ax.set_ylim(2, 47)
    ax.set_xlabel("时间 (s)", fontsize=FS_LABEL); ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left")
    ax.text(
        0.97,
        0.06,
        "无噪下 μ=1 最快；有噪需降步长",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=FS_SMALL,
        color=C_MAIN,
        bbox=dict(fc="#FAF9F6", ec="#DDD8CE", lw=0.8, alpha=0.94, boxstyle="round,pad=0.28"),
    )
    ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig25_aec_nlms.png")

# ---- 图26：延迟对齐与合成近端测试信号时的冻结 ----
def fig_delay_dtd():
    N = int(1.6 * FS); taps = 128; delay = 300
    h = np.exp(-np.arange(taps) / 25) * np.random.default_rng(3001).standard_normal(taps)
    x = colored_x(N, seed=3002)
    xd = causal_delay(x, delay)
    echo = np.convolve(xd, h, mode="full")[:N]
    s = np.zeros(N); s[int(0.8*FS):int(1.2*FS)] = 0.7 * np.random.default_rng(3003).standard_normal(int(0.4*FS))
    d = echo + s
    freeze = np.zeros(N, bool); freeze[int(0.8*FS):int(1.2*FS)] = True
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
    fig = plt.figure(figsize=(9.8, 8.0), layout="constrained")
    grid = fig.add_gridspec(2, 2, height_ratios=(0.94, 1.06))
    axes = [
        fig.add_subplot(grid[0, :]),
        fig.add_subplot(grid[1, 0]),
        fig.add_subplot(grid[1, 1]),
    ]
    fig.suptitle("图26 延迟对齐与合成近端测试信号时的冻结", fontsize=FS_SUP)
    ax = axes[0]; ax.set_title("(a) 参考—麦克风有符号互相关", fontsize=FS_TITLE)
    seg = 4000
    corr = np.correlate(d[:seg], x[:seg], mode="full")
    lags = np.arange(len(corr)) - (seg - 1)
    corr = corr / np.max(np.abs(corr))
    tau_hat = int(lags[np.argmax(corr)])
    peak_value = float(corr[np.argmax(corr)])
    tau_neg = int(lags[np.argmin(corr)])
    neg_value = float(corr[np.argmin(corr)])
    ax.plot(lags, corr, color=C_PURPLE, lw=1.1)
    ax.axvline(delay, color=C_GREEN, ls="--", lw=1.5)
    ax.axvline(tau_hat, color=C_PURPLE, ls=":", lw=1.4)
    ax.plot(tau_neg, neg_value, "v", color=C_RED, ms=6.5, zorder=5)
    ax.annotate(
        f"真实延迟 {delay} 采样",
        xy=(delay, 0.34),
        xytext=(delay - 155, 0.38),
        fontsize=FS_SMALL,
        color=C_GREEN,
        arrowprops=dict(arrowstyle="->", color=C_GREEN, lw=1.3),
    )
    ax.annotate(
        f"最大正峰约 {tau_hat} 采样",
        xy=(tau_hat, peak_value),
        xytext=(tau_hat + 42, 0.38),
        fontsize=FS_SMALL,
        color=C_PURPLE,
        arrowprops=dict(arrowstyle="->", color=C_PURPLE, lw=1.3),
    )
    ax.annotate(
        f"主负峰约 {tau_neg} 采样（{neg_value:.2f}）",
        xy=(tau_neg, neg_value),
        xytext=(tau_neg + 48, -0.92),
        fontsize=FS_SMALL,
        color=C_RED,
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.3),
    )
    ax.text(0.03, 0.07, "设置的纯延迟为 300 采样；\n有色参考与多径会移动相关峰",
            transform=ax.transAxes, fontsize=FS_SMALL, color="0.25",
            bbox=dict(fc="white", ec="0.7", alpha=0.92))
    ax.set_xlim(-50, delay + 200); ax.set_ylim(-1.12, 0.65)
    ax.set_xlabel("滞后（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("归一化有符号互相关", fontsize=FS_LABEL)
    ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    ax = axes[1]; ax.set_title("(b) 使用真值 300 点对齐；滤波器 128 抽头", fontsize=FS_TITLE)
    ax.plot(tcc, er_align_view, color=C_BLUE, lw=1.6, marker="o", markevery=8, ms=4.8,
            label=f"真值对齐（指定窗约 {pa:.0f} dB）")
    ax.plot(tcc, er_mis_view, color="0.55", lw=1.5, ls="--", marker="s", markevery=8, ms=4.5,
            label=f"不对齐（单讲约 {pm:.0f} dB）")
    ax.axvspan(0.8, 1.2, color=C_RED, alpha=0.08)
    ax.set_ylim(-10, 42); ax.set_xlabel("时间 (s)", fontsize=FS_LABEL); ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left"); ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    ax = axes[2]; ax.set_title("(c) 合成近端测试信号时的更新与恢复", fontsize=FS_TITLE)
    ax.plot(tcc, er_align_view, color=C_BLUE, lw=1.6, marker="o", markevery=8, ms=4.8,
            label="测试信号段冻结更新")
    ax.plot(tcc, er_nof_view, color=C_RED, lw=1.5, ls="--", marker="^", markevery=8, ms=4.8,
            label="测试信号段继续更新")
    ax.axvspan(0.8, 1.2, color=C_RED, alpha=0.10)
    ax.text(1.0, -5.5, "合成近端测试信号段（非语音）\nERLE 不用于评估回声", ha="center", fontsize=FS_SMALL, color=C_RED)
    ax.set_ylim(-10, 42); ax.set_xlabel("时间 (s)", fontsize=FS_LABEL); ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left"); ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig26_aec_delay_dtd.png")
    print(f"对齐约 {pa:.1f} dB，不对齐约 {pm:.1f} dB")

# ---- 图27：非线性失配 ----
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
    fig = plt.figure(figsize=(9.8, 5.5), layout="constrained")
    fig.suptitle("图27 线性路径匹配与非线性失配", fontsize=FS_SUP)
    gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.55, 1.0])
    ax = fig.add_subplot(gs[0]); ax.set_title("(a) 线性路径与非线性路径", fontsize=FS_TITLE)
    ax.plot(t1, er1, color=C_BLUE, ls="-", marker="o", markevery=8,
            label=f"线性路径（后段均值 {p1:.0f} dB）")
    ax.plot(t2, er2, color=C_RED, lw=2.2, ls="--", marker="s", markevery=8,
            label=f"tanh 非线性路径（后段均值 {p2:.0f} dB）")
    ax.set_ylim(-5, 45); ax.set_xlabel("时间 (s)", fontsize=FS_LABEL); ax.set_ylabel("ERLE (dB)", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left"); ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    ax.text(0.04, 0.06, "参数：256 抽头，μ = 0.3，驱动系数 1.1",
            transform=ax.transAxes, fontsize=FS_SMALL, color="0.25",
            bbox=dict(fc="white", ec="0.7", alpha=0.92))
    ax = fig.add_subplot(gs[1]); ax.set_title("(b) tanh 非线性映射", fontsize=FS_TITLE)
    xx = np.linspace(-2, 2, 400)
    ax.plot(xx, xx, color="0.55", ls="--", lw=1.6, label="线性割线 y = x")
    ax.plot(xx, np.tanh(1.1*xx)/np.tanh(1.1), color=C_RED, ls="-", lw=2.0,
            marker="o", markevery=40, ms=5.0, label=r"$\tanh(1.1x)/\tanh(1.1)$")
    ax.axvspan(1, 2, color=C_RED, alpha=0.08); ax.axvspan(-2, -1, color=C_RED, alpha=0.08)
    ax.set_xlim(-2.1, 2.1); ax.set_ylim(-2.15, 2.25)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("归一化输入幅度（无量纲）", fontsize=FS_LABEL)
    ax.set_ylabel("归一化输出幅度（无量纲）", fontsize=FS_LABEL)
    ax.legend(fontsize=FS_SMALL, loc="upper left", framealpha=0.96, handlelength=1.6)
    ax.grid(ls=":", alpha=0.5); ax.tick_params(labelsize=FS_TINY)
    ax.text(
        0.96,
        0.04,
        "输入幅度增大后，\n输出逐渐偏离线性关系",
        transform=ax.transAxes,
        ha="right",
        va="bottom",
        fontsize=FS_SMALL,
        color=C_RED,
        bbox=dict(fc="white", ec="#E5C7C0", lw=0.7, alpha=0.94, boxstyle="round,pad=0.25"),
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
    """图32：PR 滤波器组与一拍延迟后的交叉带项分开解释。"""
    x, _u, full, diagonal = haar_delay_example()
    fig = plt.figure(figsize=(9.4, 7.2), layout="constrained")
    fig.suptitle("图32 两带 Haar：完美重建不等于逐带回声路径等价", fontsize=FS_SUP)
    grid = fig.add_gridspec(2, 1, height_ratios=(1.18, 1.0))

    ax = fig.add_subplot(grid[0])
    ax.set_title("(a) 真实一拍延迟在子带域展开为 2×2 交叉蝴蝶映射", fontsize=FS_TITLE)
    ax.set_xlim(0, 10.6); ax.set_ylim(0, 4.75); ax.axis("off")

    def box(left, bottom, width, height, label, fill, *, edge=C_MAIN, lw=1.4, text_color=C_MAIN):
        ax.add_patch(Rectangle((left, bottom), width, height,
                               fc=fill, ec=edge, lw=lw, zorder=3))
        ax.text(left + width / 2, bottom + height / 2, label,
                ha="center", va="center", fontsize=FS_SMALL, color=text_color, zorder=4)

    def arrow(start, end, *, color=C_BLUE, lw=1.8, zorder=3):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                     mutation_scale=14, color=color, lw=lw, zorder=zorder))

    # Subtle framing box around the 2x2 subband butterfly
    ax.add_patch(Rectangle((3.45, 0.96), 3.76, 3.12,
                           fc="#FAF9F6", ec="#C8C2B8", ls="--", lw=1.0, zorder=0))
    ax.text(5.33, 4.32, "2×2 交叉蝴蝶耦合",
            ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)

    y_top, y_bot = 3.55, 1.45
    box(0.08, 1.95, 1.12, 1.10, "播放参考\nx[n]", "#F5ECE4")
    box(1.60, 1.18, 1.40, 2.64, "两带 Haar\n分析 + ↓2", "#E8EFF5")
    arrow((1.20, 2.50), (1.60, 2.50))

    # Input branch taps u0, u1
    arrow((3.00, y_top), (4.62, y_top), color=C_BLUE, lw=1.8)
    arrow((3.00, y_bot), (4.62, y_bot), color=C_BLUE, lw=1.8)
    ax.plot([3.65, 3.65], [y_top, y_bot], "o", color=C_MAIN, ms=5.0, zorder=5)
    ax.text(3.30, y_top + 0.28, r"$u_0$", ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)
    ax.text(3.30, y_bot - 0.28, r"$u_1$", ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)

    # Same-band (direct) transfer blocks G00, G11
    box(4.62, y_top - 0.27, 1.02, 0.54, r"$G_{00}$", "#E8EFF5", edge=C_BLUE, lw=1.5, text_color=C_BLUE)
    box(4.62, y_bot - 0.27, 1.02, 0.54, r"$G_{11}$", "#E8EFF5", edge=C_BLUE, lw=1.5, text_color=C_BLUE)
    arrow((5.64, y_top), (6.58, y_top), color=C_BLUE, lw=1.8)
    arrow((5.64, y_bot), (6.58, y_bot), color=C_BLUE, lw=1.8)

    # Summation nodes
    for y_sum in (y_top, y_bot):
        ax.add_patch(Circle((6.82, y_sum), 0.24, fc="white", ec=C_MAIN, lw=1.4, zorder=4))
        ax.text(6.82, y_sum, "Σ", ha="center", va="center", fontsize=FS_LABEL, color=C_MAIN, zorder=5)

    # Cross-band X-arrows u0 -> v1 (G10) and u1 -> v0 (G01) highlighted in warm coral/orange
    arrow((3.65, y_top), (6.61, y_bot + 0.14), color=C_RED, lw=2.3, zorder=3)
    arrow((3.65, y_bot), (6.61, y_top - 0.14), color=C_ORANGE, lw=2.3, zorder=3)
    ax.text(5.96, 2.02, r"$G_{10}$", ha="center", va="center", fontsize=FS_SMALL, color=C_RED,
            bbox=dict(fc="#FFF4EE", ec=C_RED, lw=0.95, boxstyle="round,pad=0.18"), zorder=6)
    ax.text(5.96, 2.98, r"$G_{01}$", ha="center", va="center", fontsize=FS_SMALL, color=C_ORANGE,
            bbox=dict(fc="#FFF8EE", ec=C_ORANGE, lw=0.95, boxstyle="round,pad=0.18"), zorder=6)

    # Output rails v0, v1 -> Synthesis -> y[n]
    arrow((7.06, y_top), (7.74, y_top), color=C_BLUE, lw=1.8)
    arrow((7.06, y_bot), (7.74, y_bot), color=C_BLUE, lw=1.8)
    ax.text(7.40, y_top + 0.28, r"$v_0$", ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)
    ax.text(7.40, y_bot - 0.28, r"$v_1$", ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)

    box(7.74, 1.18, 1.40, 2.64, "两带 Haar\n合成 + ↑2", "#E8EFF5")
    box(9.52, 1.95, 1.00, 1.10, "回声\ny[n]", "#F4E8E5")
    arrow((9.14, 2.50), (9.52, 2.50))

    ax.text(5.30, 0.42,
            r"同带：$G_{00}, G_{11}$   ｜   交叉带：$G_{01}=(1-z_b^{-1})/2,\ G_{10}=(z_b^{-1}-1)/2 \neq 0$",
            ha="center", va="center", fontsize=FS_SMALL, color=C_RED)

    ax = fig.add_subplot(grid[1])
    ax.set_title("(b) 单位脉冲 x=[1,0,0,0]，真实路径 y[n]=x[n−1]", fontsize=FS_TITLE)
    positions = np.arange(x.size)
    ax.bar(positions - 0.17, full, width=0.31, color="0.28", edgecolor="black",
           label="完整子带映射＝直接延迟")
    ax.bar(positions + 0.17, diagonal, width=0.31, color="white", edgecolor=C_BLUE,
           hatch="///", lw=1.4, label="仅保留精确同带项")
    ax.text(1 - 0.17, 1.03, "1.0", ha="center", va="bottom", fontsize=FS_SMALL, color=C_MAIN)
    ax.text(1 + 0.17, 0.53, "0.5", ha="center", va="bottom", fontsize=FS_SMALL, color=C_BLUE)
    ax.text(3 + 0.17, 0.53, "0.5", ha="center", va="bottom", fontsize=FS_SMALL, color=C_RED)
    ax.annotate(
        "交叉带缺失伪回声",
        xy=(3.17, 0.64),
        xytext=(2.30, 0.88),
        ha="center",
        va="center",
        fontsize=FS_SMALL,
        color=C_RED,
        bbox=dict(fc="#FFF7F4", ec=C_RED, lw=0.95, alpha=0.96, boxstyle="round,pad=0.26"),
        arrowprops=dict(arrowstyle="->", color=C_RED, lw=1.6),
    )
    ax.set_xticks(positions)
    ax.set_xlabel("输出采样索引 n（采样）", fontsize=FS_LABEL)
    ax.set_ylabel("输出幅度（无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(-0.06, 1.38)
    ax.legend(fontsize=FS_SMALL, ncols=2, loc="upper right")
    ax.grid(axis="y", ls=":", alpha=0.5)
    ax.tick_params(labelsize=FS_TINY)
    save(fig, "fig32_aec_subband.png")


def adaptive_state_example():
    """图33 的精确小例数据；三种方法的纵轴不作为彼此性能比较。"""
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
    """图33：抽头分配、逆相关状态及假设统计量如何改变更新。"""
    kappas, gains, rls_matrices, kalman_gains = adaptive_state_example()
    fig = plt.figure(figsize=(9.8, 8.2), layout="constrained")
    fig.suptitle("图33 IPNLMS、RLS 与 Kalman：三种不同的更新状态", fontsize=FS_SUP)
    grid = fig.add_gridspec(2, 2, height_ratios=(1.0, 1.15))

    ax = fig.add_subplot(grid[0, :])
    ax.set_title("(a) IPNLMS：同一权重 ŵ=[0.8,0.2]，κ 改变两个抽头的更新份额", fontsize=FS_TITLE)
    positions = np.arange(kappas.size)
    ax.bar(positions - 0.18, gains[:, 0], width=0.34, color=C_BLUE,
           edgecolor="black", label="抽头 0 的 g₀")
    ax.bar(positions + 0.18, gains[:, 1], width=0.34, color="white",
           edgecolor=C_RED, hatch="///", lw=1.4, label="抽头 1 的 g₁")
    ax.set_xticks(positions, ["κ=−1（均匀）", "κ=0（混合）", "κ=1（纯比例）"])
    ax.set_ylabel("归一化份额 g（无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(0, 1.0)
    ax.legend(fontsize=FS_SMALL, ncols=2)
    ax.grid(axis="y", ls=":", alpha=0.5)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(0.99, 0.91, r"$\varepsilon_g \to 0$ 下的单步抽头更新份额",
            transform=ax.transAxes, fontsize=FS_SMALL, ha="right", va="top",
            bbox=dict(fc="white", ec="0.7", alpha=0.95))

    ax = fig.add_subplot(grid[1, 0])
    ax.set_title("(b) RLS：P 是逆参考相关矩阵", fontsize=FS_TITLE)
    steps = np.arange(3)
    for row, col, label, color, style, marker in [
        (0, 0, "P₀₀", C_BLUE, "-", "o"),
        (1, 1, "P₁₁", C_RED, "--", "s"),
        (0, 1, "P₀₁", C_GREEN, "-.", "^"),
    ]:
        ax.plot(steps, rls_matrices[:, row, col], color=color,
                ls=style, marker=marker, lw=1.8, ms=7, label=label)
    ax.set_xticks(steps, ["初始", "第 0 步后", "第 1 步后"])
    ax.set_ylabel("P 元素（本例无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(-1.05, 2.6)
    ax.legend(fontsize=FS_SMALL, ncols=3, loc="upper right")
    ax.grid(ls=":", alpha=0.5)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(0.03, 0.05,
            r"$\lambda=1/2,\ \mathbf{P}_{-1}=\mathbf{I}_2$" + "\n"
            + r"$\vec{x}_0=[1,0]^\top,\ \vec{x}_1=[1,1]^\top$",
            transform=ax.transAxes, fontsize=FS_SMALL, va="bottom",
            bbox=dict(fc="white", ec="0.7", alpha=0.95))

    ax = fig.add_subplot(grid[1, 1])
    ax.set_title("(c) Kalman：已给定方差时的增益", fontsize=FS_TITLE)
    labels = ["基准\n" + r"$P^-=1,\ \Psi=1$",
              "假定双讲\n" + r"$P^-=1,\ \Psi=10$",
              "假定突变\n" + r"$P^-=4,\ \Psi=1$"]
    bars = ax.bar(np.arange(3), kalman_gains, width=0.58,
                  color=["0.35", "white", "white"], edgecolor="black",
                  hatch=["", "///", "xxx"], lw=1.4)
    for bar, gain in zip(bars, kalman_gains):
        ax.text(bar.get_x() + bar.get_width() / 2, gain + 0.035,
                f"{gain:.3f}", ha="center", fontsize=FS_SMALL)
    ax.set_xticks(np.arange(3), labels)
    ax.set_ylabel("K，X=1（无量纲）", fontsize=FS_LABEL)
    ax.set_ylim(0, 1.08)
    ax.grid(axis="y", ls=":", alpha=0.5)
    ax.tick_params(labelsize=FS_TINY)
    ax.text(0.03, 0.95, "给定方差下的标量增益 " + r"$K = P^-/(P^-+\Psi)$",
            transform=ax.transAxes, fontsize=FS_SMALL, va="top",
            bbox=dict(fc="white", ec="0.7", alpha=0.95))
    save(fig, "fig33_aec_four_methods.png")


def fig_pbfdaf_flow():
    """图34：一块 PBFDAF 的先验预测与更新；两种半块操作分开画。"""
    # 保持流程图纵横比，使 A4 等宽嵌入后的框字和注记更大。
    fig = plt.figure(figsize=(8.2, 8.54), layout="constrained")
    fig.suptitle("图34 PBFDAF：参考历史、有效输出与受控权重更新", fontsize=FS_SUP)
    grid = fig.add_gridspec(2, 1, height_ratios=(1.02, 1.0))
    prediction_ax = fig.add_subplot(grid[0])
    update_ax = fig.add_subplot(grid[1])

    def setup(axis, title):
        axis.set_title(title, fontsize=FS_TITLE, pad=11)
        axis.set_xlim(0, 14)
        axis.set_ylim(0, 6.6)
        axis.axis("off")

    def box(axis, x, y, width, height, label, fill, *, edge=C_MAIN):
        axis.add_patch(Rectangle((x, y), width, height, fc=fill, ec=edge, lw=1.25))
        axis.text(x + width / 2, y + height / 2, label,
                  ha="center", va="center", fontsize=FS_SMALL, color=C_MAIN)

    def arrow(axis, start, end, *, color=C_BLUE, style="-", width=1.7):
        axis.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>",
                                        mutation_scale=14, color=color,
                                        lw=width, linestyle=style))

    setup(prediction_ax, "(a) 旧权重先预测；仅循环卷积的后 N 点是本块有效输出")
    box(prediction_ax, 0.2, 4.8, 1.7, 0.95,
        "播放参考\n$x[n],\\,b_m$", "#F5ECE4")
    box(prediction_ax, 2.25, 4.8, 2.4, 0.95,
        "线性等效路径\n$h$", "#E8EFF5")
    box(prediction_ax, 5.0, 4.8, 1.55, 0.95, "真实回声\n$y_m$", "#F4E8E5")
    box(prediction_ax, 6.9, 4.8, 2.05, 0.95,
        "麦克风叠加\n$y_m+s_m+v_m$", "#F4E8E5")
    box(prediction_ax, 9.3, 4.8, 1.35, 0.95, "麦克风\n$d_m$", "#F4E8E5")
    for start, end in [((1.9, 5.275), (2.25, 5.275)),
                       ((4.65, 5.275), (5.0, 5.275)),
                       ((6.55, 5.275), (6.9, 5.275)),
                       ((8.95, 5.275), (9.3, 5.275))]:
        arrow(prediction_ax, start, end)
    prediction_ax.text(7.925, 6.18, "近端 $s_m$、噪声 $v_m$",
                       ha="center", fontsize=FS_SMALL, color=C_RED)
    arrow(prediction_ax, (7.925, 6.08), (7.925, 5.75), color=C_RED)

    box(prediction_ax, 0.2, 2.35, 2.05, 0.96,
        "两块参考\n$u_m$", "#F5ECE4")
    box(prediction_ax, 2.47, 2.35, 1.1, 0.96,
        "$2N$ 点\nFFT", "#E8EFF5")
    box(prediction_ax, 3.75, 2.35, 2.25, 0.96,
        "参考谱历史\n" r"$X_m,\ldots$", "#E8EFF5")
    box(prediction_ax, 6.35, 2.35, 2.68, 0.96,
        "分区乘积求和\n" r"$Q_m$", "#E8F1EE")
    box(prediction_ax, 9.35, 2.35, 1.1, 0.96,
        "$2N$ 点\nIFFT", "#E8EFF5")
    box(prediction_ax, 10.78, 2.35, 2.1, 0.96,
        "舍前 $N$ 点\n取后 $N$ 点", "#E8F1EE")
    for start, end in [((2.25, 2.83), (2.47, 2.83)),
                       ((3.57, 2.83), (3.75, 2.83)),
                       ((6.0, 2.83), (6.35, 2.83)),
                       ((9.03, 2.83), (9.35, 2.83)),
                       ((10.45, 2.83), (10.78, 2.83))]:
        arrow(prediction_ax, start, end)
    # 同一个播放参考分出声学回路和算法参考；移位历史不受冻结控制。
    arrow(prediction_ax, (1.05, 4.8), (1.05, 3.31))
    box(prediction_ax, 6.6, 3.72, 2.18, 0.67,
        "旧权重 $W_p(m)$", "#F1EEF5")
    arrow(prediction_ax, (7.69, 3.72), (7.69, 3.31), color=C_PURPLE)
    prediction_ax.add_patch(Circle((11.2, 0.98), 0.30,
                                   fc="white", ec=C_MAIN, lw=1.35))
    prediction_ax.text(11.2, 0.98, "Σ", ha="center", va="center",
                       fontsize=FS_LABEL + 2, color=C_MAIN)
    prediction_ax.text(12.05, 0.98, r"$e_m=d_m-\hat y_m$",
                       va="center", fontsize=FS_SMALL, color=C_MAIN)
    arrow(prediction_ax, (11.8, 2.35), (11.35, 1.25), color=C_GREEN)
    prediction_ax.text(11.72, 1.56, "−", ha="center", va="center", fontsize=FS_SMALL, color=C_GREEN, fontweight="bold")
    prediction_ax.plot([10.65, 13.45, 13.45, 11.2],
                       [5.275, 5.275, 1.68, 1.68], color=C_RED, lw=1.45)
    arrow(prediction_ax, (11.2, 1.68), (11.2, 1.29), color=C_RED)
    prediction_ax.text(10.88, 1.48, "+", ha="center", va="center", fontsize=FS_SMALL, color=C_RED, fontweight="bold")
    arrow(prediction_ax, (11.5, 0.98), (11.95, 0.98), color=C_GREEN)
    prediction_ax.text(0.2, 0.28,
                       "$u_m=[b_{m-1},b_m]$；$Q_m=\\sum_pW_pX_{m-p}$；后 $N$ 点为 $\\hat y_m$。\n"
                       "频点 $k$ 省略；取本块后 $N$ 点。$h$ 含器件的小信号响应。",
                       fontsize=FS_SMALL, color="0.28", va="bottom")

    setup(update_ax, "(b) 有效误差驱动下一块的候选权重；冻结只阻止更新")
    box(update_ax, 0.2, 4.72, 1.55, 0.88,
        "有效误差\n$e_m$", "#E8F1EE")
    box(update_ax, 2.12, 4.72, 2.0, 0.88,
        "前置 $N$ 个零\n$[0_N,e_m]$", "#E8EFF5")
    box(update_ax, 4.48, 4.72, 1.58, 0.88,
        "$2N$ 点 FFT\n得到 $E_m$", "#E8EFF5")
    arrow(update_ax, (1.75, 5.16), (2.12, 5.16), color=C_GREEN)
    arrow(update_ax, (4.12, 5.16), (4.48, 5.16), color=C_GREEN)

    box(update_ax, 0.2, 2.7, 1.92, 0.99,
        "参考谱历史\n" r"$X_m,\ldots$", "#E8EFF5")
    box(update_ax, 2.5, 2.7, 2.43, 0.99,
        "归一化分母\n$R_m$", "#E8EFF5")
    box(update_ax, 5.28, 2.7, 1.57, 0.99,
        "候选更新量\n$\\Delta W_p$", "#E8F1EE")
    box(update_ax, 7.2, 2.7, 1.78, 0.99,
        "加旧权重\n" r"$\widetilde W_p$", "#E8F1EE")
    box(update_ax, 9.36, 2.7, 2.30, 0.99,
        "若约束：时域投影\n清零后 $N$ 点", "#F1EEF5")
    box(update_ax, 12.0, 2.7, 1.65, 0.99,
        "下一块权重\n$W_p(m+1)$", "#E8F1EE")
    for start, end in [((2.12, 3.195), (2.5, 3.195)),
                       ((4.93, 3.195), (5.28, 3.195)),
                       ((6.85, 3.195), (7.2, 3.195)),
                       ((8.98, 3.195), (9.36, 3.195)),
                       ((11.66, 3.195), (12.0, 3.195))]:
        arrow(update_ax, start, end)
    arrow(update_ax, (5.27, 4.72), (5.75, 3.69), color=C_GREEN)
    # R_m 只保留功率；更新还需要带相位的复参考共轭。
    update_ax.plot([1.16, 1.16, 6.06], [2.7, 2.10, 2.10], color=C_BLUE, lw=1.5)
    arrow(update_ax, (6.06, 2.10), (6.06, 2.7))
    update_ax.text(3.4, 1.78, r"复参考共轭 $X_{m-p}^*$",
                   ha="center", fontsize=FS_SMALL, color=C_BLUE)
    box(update_ax, 7.12, 1.20, 1.95, 0.67,
        "旧权重 $W_p(m)$", "#F1EEF5")
    arrow(update_ax, (8.095, 1.87), (8.095, 2.7), color=C_PURPLE)
    box(update_ax, 7.45, 4.72, 2.20, 0.88,
        "外部冻结控制\n仅关闭权重更新", "#F5ECE4")
    arrow(update_ax, (8.05, 4.72), (6.13, 3.69),
          color=C_PURPLE, style="--", width=1.8)
    # 不执行投影时直接提交候选；冻结时保留旧权重，均不停止参考历史移位。
    update_ax.plot([8.98, 10.52, 12.83], [2.88, 1.86, 1.86],
                   color="0.35", lw=1.3, linestyle="--")
    arrow(update_ax, (12.83, 1.86), (12.83, 2.7),
          color="0.35", style="--", width=1.3)
    update_ax.text(11.68, 1.46, "不约束：直接提交候选",
                   ha="center", fontsize=FS_SMALL, color="0.28")
    update_ax.text(0.2, 0.55,
                   "$R_m=\\sum_q|X_{m-q}|^2+\\delta$，$\\Delta W_p=\\mu X_{m-p}^*E_m/R_m$。\n"
                   "冻结时保留旧权重，参考历史仍移位；末分区的补位也清零。",
                   fontsize=FS_SMALL, color="0.28")
    save(fig, "fig34_aec_pbfdaf_flow.png")

if __name__ == "__main__":
    fig_nlms(); fig_delay_dtd(); fig_nonlinear()
    fig_haar_crossband(); fig_adaptive_state_examples(); fig_pbfdaf_flow()
    print("ALL DONE")
