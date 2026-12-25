"""Figure 70: source-time alignment across multi-mic propagation delays and target cancellation.

This is a single real-regressor illustration, not an STFT-WPE implementation.
The numerical report retains the independent statistical free-decay control.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

from codes.chapters.ch00.core.audio_samples import read_pcm16
from codes.chapters.ch07.examples.generate_delay_audio import DEFAULT_OUTPUT, check_assets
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
    TINT_NEUTRAL,
    TINT_PURPLE,
    TINT_RED,
    add_callout_box,
    apply_book_style,
    save_book_figure,
    set_clean_suptitle,
)


def _ex_id(ch: int, num: int) -> str:
    return f'E{ch:02d}-{num:02d}'


def measurements():
    manifest = check_assets(DEFAULT_OUTPUT)
    source_paths = (*manifest['source_sha256'], 'scripts/make_figures.py',
                    'scripts/make_delay_figures.py')
    sources = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
               for name in source_paths}
    signals = {name: read_pcm16((DEFAULT_OUTPUT/row['file']).read_bytes())[1]
               for name, row in manifest['samples'].items()}
    start, stop = 1536, 30720
    reference = np.rint(signals['reference'][0, start:stop]*32768).astype(np.int64)
    denominator = sum(int(x)*int(x) for x in reference)
    errors = {}
    for name in ('common_residual', 'aligned_residual'):
        output = np.rint(signals[name][0, start:stop]*32768).astype(np.int64)
        energy = sum((int(a)-int(b))**2 for a, b in zip(output, reference))
        errors[name] = {'E': energy, 'D': denominator, 'nmse': energy/denominator}
    hops = np.arange(76)
    # T60 is defined by POWER falling 60 dB, hence the factor 6 rather than 3.
    decay = 10.**(-6*hops*.008/.6)
    wrong_decay = 10.**(-3*hops*.008/.6)
    report = {'figure': 70, 'exercise_ids': [_ex_id(7, 18), _ex_id(7, 19)],
              'source_sha256': sources,
              'audio_manifest_sha256': hashlib.sha256((DEFAULT_OUTPUT/'MANIFEST.json').read_bytes()).hexdigest(),
              'wav_sha256': {name: row['sha256'] for name, row in manifest['files'].items()},
              'parameters': manifest['parameters'], 'pcm_integer_errors': errors,
              'scoring_interval_samples': [start, stop],
              'source_time_control': {'receiver_indices': [6, 7, 8, 9],
                  'reference': [0, 1, 0, 0], 'common_history': [0, 1, 0, 0],
                  'aligned_history': [1, 0, 0, 0]},
              'power_decay_control': {'T60_seconds': .6, 'hop_seconds': .008,
                  'hops': hops.tolist(), 'relative_power': decay.tolist(),
                  'wrong_amplitude_factor_used_as_power': wrong_decay.tolist()},
              'limits': manifest['limits'],
              'plot_scope': 'known integer arrivals and one real fixed-window regression, then applied to the full retained signal; free-decay panel is a separate statistical model; no blind delays or full WPE'}
    return manifest, report, signals


def _draw_band(ax, x0: float, x1: float, y_center: float, height: float,
               facecolor: str, edgecolor: str, label: str, text_color: str,
               *, linestyle: str = '-', fontsize: float = 9.0, zorder: int = 2) -> None:
    patch = FancyBboxPatch(
        (x0, y_center - height / 2), x1 - x0, height,
        boxstyle='round,pad=0.02,rounding_size=0.08',
        facecolor=facecolor, edgecolor=edgecolor,
        linewidth=1.15, linestyle=linestyle, zorder=zorder,
    )
    ax.add_patch(patch)
    if label:
        ax.text(0.5 * (x0 + x1), y_center, label,
                ha='center', va='center', fontsize=fontsize,
                color=text_color, fontweight='semibold', zorder=zorder + 1)


def _draw_layered_timeline(ax: plt.Axes) -> None:
    """Draw a 4-lane causal timeline: source -> propagation -> guard Delta -> prediction K."""
    lanes = [
        (3.45, '声源发声\n$s[i]$', CHARCOAL),
        (2.35, '远场参考麦\n$d_{\\mathrm{ref}} = 3$ 帧', BLUE),
        (1.25, '辅助麦（未校正）\n$d_m = 0,\\ \\Delta_m = 3$', RED),
        (0.15, '辅助麦（校正后）\n$d_m = 0,\\ \\Delta_m = 6$', GREEN),
    ]
    ax.set_xlim(-0.45, 9.55)
    ax.set_ylim(-0.48, 4.24)
    ax.set_xticks(range(10))
    ax.set_xticklabels([f'{k}\n({k*8} ms)' if k in (0, 1, 4, 7, 9) else f'{k}' for k in range(10)],
                       fontsize=9.2)
    ax.set_yticks([y for y, _, _ in lanes])
    ax.set_yticklabels([lbl for _, lbl, _ in lanes], fontsize=9.6, fontweight='semibold')
    for tick_lbl, (_, _, col) in zip(ax.get_yticklabels(), lanes):
        tick_lbl.set_color(col)

    # Subtle lane guide rails and vertical frame grid
    for t_idx in range(10):
        ax.axvline(t_idx, color=BORDER, linestyle=':', linewidth=0.65, alpha=0.65, zorder=0)
    for y, _, _ in lanes:
        ax.axhline(y, color=BORDER, linewidth=0.85, alpha=0.85, zorder=1)

    # Current processing frame t = 7 highlight line
    ax.axvline(7.0, color=BLUE, linestyle='--', linewidth=1.35, alpha=0.85, zorder=2)
    ax.text(7.14, 3.94, '当前处理帧 $t = 7$（56 ms）', ha='left', va='center',
            fontsize=9.4, color=BLUE, fontweight='semibold',
            bbox=dict(fc=TINT_BLUE, ec=BLUE, lw=0.9, boxstyle='round,pad=0.22'))

    # Lane 1 (y = 3.45): Source emissions s[0] and target s[4]
    ax.plot(0.0, 3.45, 'o', color=MUTED, markersize=7.5, zorder=5)
    ax.text(0.0, 3.78, '早先脉冲 $s[0]$', ha='center', va='bottom', fontsize=8.8, color=MUTED)
    ax.plot(4.0, 3.45, 'D', color=BLUE, markersize=9.0, markeredgecolor=INK, markeredgewidth=0.9, zorder=6)
    ax.text(4.0, 3.82, '当前目标直达声 $s[4]$', ha='center', va='bottom',
            fontsize=9.4, color=BLUE, fontweight='semibold')

    # Propagation arrows from source s[4] (t = 4) to reference (t = 7) and auxiliary (t = 4)
    arr_ref = FancyArrowPatch(
        (4.15, 3.35), (6.88, 2.48),
        connectionstyle='arc3,rad=0.14',
        arrowstyle='-|>', mutation_scale=12, linewidth=1.5, color=BLUE, zorder=5,
    )
    ax.add_patch(arr_ref)
    ax.text(5.68, 3.24, '物理传播 $+3$ 帧（$+24$ ms）', ha='center', va='bottom',
            fontsize=8.9, color=BLUE, fontweight='semibold',
            bbox=dict(fc=PAPER_BG, ec='none', pad=1.0), zorder=6)

    arr_aux = FancyArrowPatch(
        (4.0, 3.28), (4.0, 1.56),
        arrowstyle='-|>', mutation_scale=12, linewidth=1.4, linestyle='--', color=RED, zorder=4,
    )
    ax.add_patch(arr_aux)
    ax.text(3.82, 2.98, '早到 3 帧\n($d_m = 0$)', ha='right', va='center',
            fontsize=8.8, color=RED, fontweight='semibold',
            bbox=dict(fc=PAPER_BG, ec='none', pad=0.8), zorder=6)

    # Lane 2 (y = 2.35): Far-field reference mic
    _draw_band(ax, 1.10, 3.88, 2.35, 0.44, TINT_PURPLE, PURPLE,
               '晚期混响抽头窗 $K$', PURPLE, fontsize=8.8)
    _draw_band(ax, 4.12, 6.82, 2.35, 0.44, TINT_AMBER, AMBER,
               '直达与早反保护窗 $\\Delta_0 = 3$ 帧', AMBER, fontsize=8.8)
    ax.plot(7.0, 2.35, 'D', color=BLUE, markersize=9.0, markeredgecolor=INK, markeredgewidth=0.9, zorder=6)
    ax.text(7.24, 2.35, '目标到达 $s[4]$', ha='left', va='center',
            fontsize=9.1, color=BLUE, fontweight='semibold')

    # Lane 3 (y = 1.25): Uncorrected auxiliary mic (Delta_m = 3 -> b_m = 0 collision!)
    _draw_band(ax, 1.10, 3.88, 1.25, 0.44, TINT_RED, RED,
               '抽头窗 $K$（起点压在 $t = 4$）', RED, linestyle='--', fontsize=8.8)
    _draw_band(ax, 4.18, 6.86, 1.25, 0.44, TINT_RED, RED,
               '相对到达差吃空保护窗（$b_m = 0$）', RED, fontsize=8.8)
    ax.plot(4.0, 1.25, 's', color=RED, markersize=9.2, markeredgecolor=INK, markeredgewidth=0.9, zorder=7)
    ax.text(7.24, 1.25, '撞上直达声 → 误消', ha='left', va='center',
            fontsize=9.1, color=RED, fontweight='semibold',
            bbox=dict(fc=TINT_RED, ec=RED, lw=0.85, boxstyle='round,pad=0.20'))

    # Lane 4 (y = 0.15): Source-time aligned auxiliary mic (Delta_m = 6 -> b_m = 3)
    _draw_band(ax, -0.32, 0.92, 0.15, 0.44, TINT_PURPLE, PURPLE,
               '安全抽头 $K$', PURPLE, fontsize=8.6)
    _draw_band(ax, 1.12, 3.88, 0.15, 0.44, TINT_GREEN, GREEN,
               '恢复保护窗 $\\Delta_0 = 3$ 帧（$b_m = 3$）', GREEN, fontsize=8.7)
    _draw_band(ax, 4.12, 6.86, 0.15, 0.44, TINT_NEUTRAL, CHARCOAL,
               '抵消传播差 $+3$ 帧', CHARCOAL, linestyle='--', fontsize=8.7)
    ax.plot(1.0, 0.15, '^', color=GREEN, markersize=8.5, markeredgecolor=INK, markeredgewidth=0.9, zorder=6)
    ax.text(7.24, 0.15, '避开直达声 → 保留', ha='left', va='center',
            fontsize=9.1, color=GREEN, fontweight='semibold',
            bbox=dict(fc=TINT_GREEN, ec=GREEN, lw=0.85, boxstyle='round,pad=0.20'))

    ax.set_xlabel('接收时间帧索引 $t$（每帧 $H = 8$ ms）')
    ax.set_title('(a) 分层时间轴：多麦相对到达差（$d_{\\mathrm{ref}} - d_m = 3$ 帧）如何吃掉保护窗 $\\Delta_0$')
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0, pad=6)


def main():
    apply_book_style('zh')
    _manifest, report, signals = measurements()
    report_path = ROOT/'codes/chapters/ch07/reports/figure70_prediction_delays.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')

    fig = plt.figure(figsize=(9.5, 7.0), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.62, 1.0], width_ratios=[1.25, 1.0])
    ax_a = fig.add_subplot(gs[0, :])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[1, 1])

    # (a) Layered timeline diagram
    _draw_layered_timeline(ax_a)

    # (b) Shared receive-timeline waveforms (one 96 ms period)
    begin, end = 1536, 3072
    times = np.arange(end - begin) / 16000 * 1000
    for key, label, color, style, lw in (
            ('reference', '当前参考麦', BLUE, '-', 1.85),
            ('common_history', '未校正历史（Δ = 24 ms，重合）', RED, '--', 1.65),
            ('aligned_history', '校正历史（Δ = 48 ms，错开）', GREEN, '-.', 1.55)):
        ax_b.plot(times, signals[key][0, begin:end], style,
                  color=color, linewidth=lw, label=label)
    add_callout_box(
        ax_b, '脉冲重合\n→ 目标误消',
        xy=(27.5, -0.088), xytext=(2.5, -0.122),
        color=RED, fontsize=8.8, rad=0.14, ha='left', va='center',
    )
    add_callout_box(
        ax_b, '后移 24 ms\n错开直达声',
        xy=(52.0, -0.088), xytext=(39.5, -0.132),
        color=GREEN, fontsize=8.8, rad=0.14, ha='center', va='center',
    )
    ax_b.set(title='(b) 同一接收时轴波形对照（96 ms 周期）',
             xlabel='相对时间 / ms', ylabel='波形幅度',
             xlim=(0, 96), ylim=(-.192, .248))
    ax_b.legend(loc='upper left', fontsize=9.2)
    ax_b.grid(axis='y')
    ax_b.set_axisbelow(True)

    # (c) Target self-cancellation error comparison (zero PCM audit wording)
    values = [report['pcm_integer_errors'][k]['nmse']
              for k in ('common_residual', 'aligned_residual')]
    y_pos = np.array([1, 0])
    bars = ax_c.barh(y_pos, [1.0, 0.0], height=0.44, color=[RED, GREEN],
                     alpha=0.82, edgecolor=INK, linewidth=0.75,
                     label='解析参考误差')
    for bar, hatch in zip(bars, ('///', '')):
        bar.set_hatch(hatch)
    ax_c.plot(values, y_pos, 'o', color=CHARCOAL, markerfacecolor='white',
              markeredgewidth=1.9, markersize=7.2, zorder=5, label='合成波形验证')
    ax_c.text(values[0] + 0.045, 1.0, f'{values[0]:.2f}（完全误消）',
              ha='left', va='center', fontsize=9.5, color=RED, fontweight='semibold')
    ax_c.text(values[1] + 0.045, 0.0, f'{values[1]:.2f}（完好保留）',
              ha='left', va='center', fontsize=9.5, color=GREEN, fontweight='semibold')
    ax_c.set(title='(c) 目标误消验证：归一化误差 NMSE',
             yticks=[0, 1], yticklabels=['源时刻校正\n(g = 0)', '未校正统一延迟\n(g = 1)'],
             xlabel='归一化参考误差 NMSE', xlim=(-0.06, 1.66), ylim=(-0.55, 1.55))
    ax_c.legend(loc='lower right', fontsize=9.2)
    ax_c.grid(axis='x')
    ax_c.set_axisbelow(True)

    set_clean_suptitle(fig, '预测保护延迟的源时刻对齐与目标误消验证')
    fig.get_layout_engine().set(w_pad=0.06, h_pad=0.08, wspace=0.04, hspace=0.06)
    metadata = {'SourceScript': 'scripts/make_delay_figures.py',
                'SourceScriptDigest': report['source_sha256']['scripts/make_delay_figures.py'],
                'GeneratorInputs': json.dumps(report['source_sha256'], sort_keys=True),
                'AudioManifestDigest': report['audio_manifest_sha256'],
                'NumericalReportDigest': hashlib.sha256(report_path.read_bytes()).hexdigest()}
    destination = ROOT/'figures/fig70_prediction_delays.png'
    metadata['FigureFilename'] = destination.name
    save_book_figure(fig, destination, dpi=150, quantize=True, metadata=metadata, close=True)
    print(destination.relative_to(ROOT))


if __name__ == '__main__':
    main()
