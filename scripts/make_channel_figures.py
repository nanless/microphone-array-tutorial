"""Figure73: prescribed channel failure, known covariance and actual PCM.

Only the explicit current figure/report or ordinary external paths are written.
This is a fixed time-domain teaching control, not fault diagnosis or a
frequency-wise covariance estimate. Asset checks and scores read actual WAVs.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from codes.chapters.ch00.io_contracts import validate_parent_chain, validate_report_destination, write_json_report
from codes.chapters.ch10.examples.generate_channel_audio import (
    DEFAULT_OUTPUT, FILE_NAMES, SOURCE_PATHS as AUDIO_SOURCES, check_assets, integer_measurements, _codes)

FIGURE = ROOT/'figures/fig73_channel_failure.png'
REPORT = ROOT/'codes/chapters/ch10/reports/figure73_channel_failure.json'
SOURCE_PATHS = ('scripts/make_channel_figures.py', *AUDIO_SOURCES)
OUTPUT_ROLES = ('healthy_output', 'stale_output', 'recomputed_output')
LABELS = ('健康全阵', '故障后旧权重', '故障后子阵重算')
COLORS = ('#1F5A92', '#B84A2E', '#237263')


def _sha(blob):
    return hashlib.sha256(blob).hexdigest()


def _destination(path, official, suffix):
    path = validate_report_destination(path)
    resolved = path.resolve()
    if path.suffix != suffix or (resolved.is_relative_to(ROOT) and resolved != official):
        raise ValueError('only the current figure/report or ordinary external destination is allowed')
    return path


def generate_figure(figure_path=FIGURE, report_path=REPORT, *, audio_directory=DEFAULT_OUTPUT):
    # Both destinations are checked before reading inputs or producing anything.
    figure_path = _destination(figure_path, FIGURE, '.png')
    report_path = _destination(report_path, REPORT, '.json')
    for destination in (figure_path, report_path):
        validate_report_destination(destination, forbidden_roots=(audio_directory,))
    sources = {}
    for name in SOURCE_PATHS:
        source = validate_parent_chain(ROOT/name)
        if not source.is_file():
            raise ValueError('missing ordinary figure source: '+name)
        sources[name] = _sha(source.read_bytes())
    data = check_assets(audio_directory)
    directory = validate_parent_chain(audio_directory)
    blobs = {filename: (directory/filename).read_bytes() for filename in FILE_NAMES.values()}
    input_sha = {filename: _sha(blob) for filename, blob in blobs.items()}
    input_sha['MANIFEST.json'] = _sha((directory/'MANIFEST.json').read_bytes())
    codes = {name: _codes(blobs[file], 3 if name.endswith('_array') else 1) for name, file in FILE_NAMES.items()}
    # Re-read and score all directory PCM, preserving the exact integer units.
    integers = {name: integer_measurements(blobs[file], blobs[FILE_NAMES['reference']], len(codes[name]))
                for name, file in FILE_NAMES.items()}
    for name, row in integers.items():
        if row != data['samples'][name]['pcm_integer_measurements']:
            raise ValueError('actual figure PCM scores differ from the checked manifest')
    lo, hi = 2400, 2528
    target_gain = [data['analytic'][name]['target_gain'] for name in OUTPUT_ROLES]
    diagnostic = [integers[name]['projection_gain_per_channel'][0] for name in OUTPUT_ROLES]
    nmse_analytic = [data['analytic'][name]['reference_NMSE'] for name in OUTPUT_ROLES]
    nmse_pcm = [integers[name]['reference_NMSE_per_channel'][0] for name in OUTPUT_ROLES]
    report = {'schema_version': 1, 'exercise_id': 'E10-26', 'script_sha256': sources['scripts/make_channel_figures.py'],
        'source_sha256': sources, 'input_sha256': input_sha,
        'parameters': data['parameters'], 'model': data['model'], 'analytic': data['analytic'],
        'samples': data['samples'], 'files': data['files'], 'limits': data['limits'],
        'environment': {'python': platform.python_version(), 'numpy': np.__version__, 'matplotlib': matplotlib.__version__},
        'plot_data': {'output_roles': list(OUTPUT_ROLES), 'effective_weights_after_prescribed_fault':
            [[1., -.5, .5], [0., -.5, .5], [0., .5, .5]],
            'target_gain_analytic': target_gain, 'projection_gain_pcm_diagnostic': diagnostic,
            'projection_scope': 'same-window actual PCM reference projection diagnostic; no gain compensation',
            'reference_NMSE_analytic': nmse_analytic, 'reference_NMSE_pcm': nmse_pcm,
            'waveform_interval_samples': [lo, hi], 'waveform_time_ms': (np.arange(lo, hi)*1000/16000).tolist(),
            'waveform_pcm': {name: (codes[name][0, lo:hi]/32768).tolist() for name in ('reference', *OUTPUT_ROLES)},
            'scoring_interval_samples': [2400, 29600], 'samples_per_channel': 27200,
            'known_covariance_units': 'waveform amplitude squared; broadband time-window covariance, not per-frequency SCM'}}
    json.dumps(report, allow_nan=False)
    plt.rcParams.update({'font.family': 'sans-serif',
        'font.sans-serif': ['PingFang SC', 'Hiragino Sans GB', 'Noto Sans CJK SC', 'Microsoft YaHei',
                           'Arial Unicode MS', 'DejaVu Sans'],
        'axes.unicode_minus': False, 'font.size': 11, 'axes.titlesize': 12, 'axes.labelsize': 11,
        'legend.fontsize': 10, 'xtick.labelsize': 10, 'ytick.labelsize': 10,
        'text.color': '#1E242B', 'axes.labelcolor': '#1E242B', 'axes.edgecolor': '#4A5058',
        'axes.linewidth': 0.9, 'axes.spines.top': False, 'axes.spines.right': False,
        'grid.color': '#DFDCD4', 'grid.linestyle': '--', 'grid.linewidth': 0.65,
        'legend.facecolor': '#FAF9F6', 'legend.edgecolor': '#DDD8CE', 'legend.framealpha': 0.92})
    fig = plt.figure(figsize=(9.2, 7.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0])
    ax_w = fig.add_subplot(gs[0, 0])
    ax_m = fig.add_subplot(gs[0, 1])
    ax_wav = fig.add_subplot(gs[1, :])

    # (a) Visual 3-channel effective weight status schematic (replaces raster table)
    eff_w = np.asarray(report['plot_data']['effective_weights_after_prescribed_fault'])
    ch_x = np.arange(3)
    w_bar = 0.24
    ax_w.axvspan(-0.45, 0.45, color='#B84A2E', alpha=0.10, zorder=0)
    ax_w.axhline(0.0, color='#4A5058', linewidth=0.9, zorder=1)
    hatches_w = ('', '/', '.')
    for idx_s, (label, color, hatch) in enumerate(zip(LABELS, COLORS, hatches_w)):
        bars_w = ax_w.bar(ch_x + (idx_s - 1) * w_bar, eff_w[idx_s], width=w_bar,
                          color=color, alpha=0.86, hatch=hatch,
                          edgecolor='#1E242B', linewidth=0.55, label=label, zorder=3)
        for ch_i, bar in enumerate(bars_w):
            val = eff_w[idx_s, ch_i]
            if abs(val) > 1e-9:
                dy = 0.08 if val > 0 else -0.15
                dx = -0.04 if (ch_i == 1 and idx_s == 0) else (0.04 if (ch_i == 1 and idx_s == 1) else 0.0)
                ax_w.text(bar.get_x() + bar.get_width()/2 + dx, val + dy,
                          f'{val:+.1f}'.replace('-', '−'), ha='center', va='center', fontsize=8.5)
    ax_w.text(0.0, -0.78, '故障通道\n输入置零', ha='center', va='center',
              fontsize=9.2, color='#B84A2E',
              bbox=dict(fc='#FAF9F6', ec='#B84A2E', lw=0.8, alpha=0.92, boxstyle='round,pad=0.25'))
    ax_w.set(title='(a) 通道 0 失效后的有效通道权重',
             xticks=ch_x, xticklabels=['通道 0 (失效)', '通道 1', '通道 2'],
             ylabel='有效权重系数', xlim=(-0.52, 2.52), ylim=(-1.05, 1.55))
    ax_w.grid(axis='y', alpha=.25)
    ax_w.set_axisbelow(True)
    ax_w.legend(loc='upper right', fontsize=9.2, framealpha=0.95)

    # (b) Target preservation vs total NMSE (rounded to 2 decimals)
    x = np.arange(3)
    width = .32
    bars1 = ax_m.bar(x - width/2, diagnostic, width, color='#1F5A92', alpha=0.86,
                     edgecolor='#1E242B', linewidth=0.55, label='目标保留（投影增益）')
    bars2 = ax_m.bar(x + width/2, nmse_pcm, width, color='#B84A2E', alpha=0.86, hatch='/',
                     edgecolor='#1E242B', linewidth=0.55, label='总参考误差 NMSE')
    ax_m.plot(x - width/2, target_gain, 'k_', markersize=14, markeredgewidth=2.0, zorder=4,
              label='解析基准')
    ax_m.plot(x + width/2, nmse_analytic, 'k_', markersize=14, markeredgewidth=2.0, zorder=4)
    for bars in (bars1, bars2):
        for bar in bars:
            h = bar.get_height()
            ax_m.text(bar.get_x() + bar.get_width()/2, h + 0.05, f'{h:.2f}',
                      ha='center', va='bottom', fontsize=10.0)
    ax_m.set(title='(b) 目标保留与总误差对比',
             xticks=x, xticklabels=['健康全阵', '旧权重', '子阵重算'],
             ylabel='无量纲比值', xlim=(-0.55, 2.55), ylim=(0.0, 2.15))
    ax_m.grid(axis='y', alpha=.25)
    ax_m.set_axisbelow(True)
    ax_m.legend(loc='upper left', fontsize=9.2, framealpha=0.95)

    # (c) Clean 2-cycle (4.0 ms = 64 samples) waveform comparison
    n_plot = 64
    time_rel = np.arange(n_plot) * 1000.0 / 16000.0
    ax_wav.plot(time_rel, report['plot_data']['waveform_pcm']['reference'][:n_plot],
                color='#1E242B', linewidth=2.2, zorder=4, label='目标参考 (500 Hz)')
    for name, label, color, style in zip(OUTPUT_ROLES, LABELS, COLORS, ('-', '--', '-.')):
        ax_wav.plot(time_rel, report['plot_data']['waveform_pcm'][name][:n_plot],
                    style, color=color, linewidth=1.45, alpha=.90, label=label)
    ax_wav.set(title='(c) 两个 500 Hz 周期波形对比（4 ms 片段）',
               xlabel='相对时间 / ms', ylabel='归一化幅度',
               xlim=(0.0, time_rel[-1]), ylim=(-.23, .31))
    ax_wav.grid(True, alpha=.28)
    ax_wav.set_axisbelow(True)
    ax_wav.legend(ncol=4, loc='upper center', fontsize=9.5, framealpha=0.95,
                  handlelength=1.5, columnspacing=0.9)

    fig.suptitle('图73  通道 0 失效后：旧权重失效与子阵重算对比', fontsize=14.5)
    fig.get_layout_engine().set(w_pad=0.06, h_pad=0.08, wspace=0.05, hspace=0.06)
    # All numerical/metadata work succeeds before either output is touched.
    write_json_report(report_path, report, forbidden_roots=(audio_directory,))
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    _destination(figure_path, FIGURE, '.png')
    fig.savefig(figure_path, dpi=150, bbox_inches='tight', facecolor='white', metadata={
        'FigureFilename': figure_path.name,
        'SourceScript': 'scripts/make_channel_figures.py', 'SourceScriptDigest': report['script_sha256'],
        'GeneratorInputs': json.dumps(sources, sort_keys=True),
        'AudioManifestDigest': input_sha['MANIFEST.json'], 'NumericalReportDigest': _sha(report_path.read_bytes())})
    plt.close(fig)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-image', type=Path, default=FIGURE)
    parser.add_argument('--report', type=Path, default=REPORT)
    parser.add_argument('--audio-directory', type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    data = generate_figure(args.output_image, args.report, audio_directory=args.audio_directory)
    print(json.dumps({'figure': str(args.output_image), 'report': str(args.report),
                      'exercise_id': data['exercise_id'], 'input_sha256': data['input_sha256']}, indent=2))


if __name__ == '__main__':
    main()
