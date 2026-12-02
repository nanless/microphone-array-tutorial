"""Figure 70: known source-time indices and actual PCM prediction controls.

This is a single real-regressor illustration, not an STFT-WPE implementation.
The last panel is an independent statistical free-decay model, not PCM scoring.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
from scripts.make_figures import plt, finalize_figure, C_BLUE, C_RED, C_GREEN
from codes.chapters.ch00.core.audio_samples import read_pcm16
from codes.chapters.ch07.examples.generate_delay_audio import DEFAULT_OUTPUT, check_assets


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
    report = {'figure': 70, 'exercise_ids': ['E07-18', 'E07-19'],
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


def main():
    _manifest, report, signals = measurements()
    report_path = ROOT/'codes/chapters/ch07/reports/figure70_prediction_delays.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    fig = plt.figure(figsize=(9.4, 5.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 0.78])
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, :])

    t = np.arange(6, 10)
    for offset, key, color, marker, label in (
            (-.16, 'reference', C_BLUE, 'o', '当前参考'),
            (0., 'common_history', C_RED, 's', '统一历史（同源时刻）'),
            (.16, 'aligned_history', C_GREEN, '^', '校正历史 q[t]=s[t−6]（隔 3 步）')):
        values = report['source_time_control'][key]
        ax_a.vlines(t+offset, 0, values, colors=color, linewidth=2.2)
        ax_a.plot(t+offset, values, marker, color=color, markersize=6.5, label=label)
    ax_a.set(title='(a) 源时刻对齐：统一历史含当前目标',
             xlabel='接收时间索引 t', ylabel='脉冲幅度',
             xticks=t, xlim=(5.45, 9.55), ylim=(-.12, 1.72))
    ax_a.legend(loc='upper right', fontsize=9.8, framealpha=0.95)
    ax_a.grid(axis='y', alpha=.22)
    ax_a.set_axisbelow(True)

    begin, end = 1536, 3072
    times = np.arange(end-begin)/16000*1000
    for key, label, color, style in (
            ('reference', '当前参考', C_BLUE, '-'),
            ('common_history', '统一历史（与参考重合）', C_RED, '--'),
            ('aligned_history', '校正历史（延后 48 ms）', C_GREEN, '-.')):
        ax_b.plot(times, signals[key][0, begin:end], style,
                  color=color, linewidth=1.35, label=label)
    ax_b.set(title='(b) 同一接收时轴波形（一个 96 ms 周期）',
             xlabel='相对时间 / ms', ylabel='波形幅度',
             xlim=(0, 96), ylim=(-.14, .24))
    ax_b.legend(loc='upper left', fontsize=9.8, framealpha=0.95)
    ax_b.grid(axis='y', alpha=.22)
    ax_b.set_axisbelow(True)

    values = [report['pcm_integer_errors'][k]['nmse']
              for k in ('common_residual', 'aligned_residual')]
    y_pos = np.array([1, 0])
    bars = ax_c.barh(y_pos, [1.0, 0.0], height=0.46, color=[C_RED, C_GREEN],
                     alpha=.42, edgecolor='#1E242B', linewidth=0.7,
                     label='解析参考误差')
    for bar, hatch in zip(bars, ('/', '.')):
        bar.set_hatch(hatch)
    ax_c.plot(values, y_pos, 'ko', markersize=7.2, zorder=4, label='实测 PCM 误差')
    ax_c.text(values[0] + 0.035, 1, f'{values[0]:.2f}', ha='left', va='center', fontsize=10.5, color=C_RED)
    ax_c.text(values[1] + 0.035, 0, f'{values[1]:.2f}', ha='left', va='center', fontsize=10.5, color=C_GREEN)
    ax_c.set(title='(c) 目标误消验证：归一化参考误差',
             yticks=[0, 1], yticklabels=['校正历史 (g = 0)', '统一历史 (g = 1)'],
             xlabel='参考归一化误差 NMSE', xlim=(-0.05, 1.24), ylim=(-0.55, 1.55))
    ax_c.legend(loc='lower right', fontsize=9.8, framealpha=0.95)
    ax_c.grid(axis='x', alpha=.22)
    ax_c.set_axisbelow(True)

    fig.suptitle('图70  预测保护延迟的源时刻对齐与目标误消验证')
    finalize_figure(fig)
    metadata = {'SourceScript': 'scripts/make_delay_figures.py',
                'SourceScriptDigest': report['source_sha256']['scripts/make_delay_figures.py'],
                'GeneratorInputs': json.dumps(report['source_sha256'], sort_keys=True),
                'AudioManifestDigest': report['audio_manifest_sha256'],
                'NumericalReportDigest': hashlib.sha256(report_path.read_bytes()).hexdigest()}
    destination = ROOT/'figures/fig70_prediction_delays.png'
    metadata['FigureFilename'] = destination.name
    fig.savefig(destination, dpi=150, bbox_inches='tight', facecolor='white', metadata=metadata)
    plt.close(fig)
    print(destination.relative_to(ROOT))


if __name__ == '__main__':
    main()
