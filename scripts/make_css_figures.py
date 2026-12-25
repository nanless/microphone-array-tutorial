"""Figure 71: fixed source-slot polarity/gain stitching and overlap error comparison.

The signed-amplitude curves are prescribed model coefficients. Scores use
one common reference and explicit windows, without reference gain alignment.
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
import numpy as np

from codes.chapters.ch00.core.audio_samples import read_pcm16
from codes.chapters.ch08.examples.generate_css_audio import DEFAULT_OUTPUT, check_assets
from scripts.plot_style import (
    BLUE,
    GREEN,
    INK,
    MUTED,
    RED,
    add_callout_box,
    apply_book_style,
    save_book_figure,
    set_clean_suptitle,
)


def _ex_id(ch: int, num: int) -> str:
    return f'E{ch:02d}-{num:02d}'


def measurements():
    manifest = check_assets(DEFAULT_OUTPUT)
    paths = (*manifest['source_sha256'], 'scripts/make_figures.py', 'scripts/make_css_figures.py')
    sources = {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in paths}
    signals = {key: read_pcm16((DEFAULT_OUTPUT/row['file']).read_bytes())[1]
               for key, row in manifest['samples'].items()}
    report = {'figure': 71, 'exercise_ids': [_ex_id(8, 24)], 'source_sha256': sources,
        'audio_manifest_sha256': hashlib.sha256((DEFAULT_OUTPUT/'MANIFEST.json').read_bytes()).hexdigest(),
        'wav_sha256': {n: r['sha256'] for n, r in manifest['files'].items()},
        'parameters': manifest['parameters'], 'overlap_fit': manifest['overlap_fit'],
        'pcm_integer_measurements': {k: r['pcm_integer_measurements'] for k, r in manifest['samples'].items()},
        'waveform_display_interval_samples': [14800, 15120],
        'plot_scope': 'signed model coefficient and actual PCM of fixed, already correctly ordered source slots; two explicit uncompensated scoring windows; not a blind CSS or speaker-identity result',
        'limits': manifest['limits']}
    return manifest, report, signals


def main():
    apply_book_style('zh')
    manifest, report, signals = measurements()
    report_path = ROOT/'codes/chapters/ch08/reports/figure71_css_polarity_gain.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 7.4), constrained_layout=True)
    index = np.arange(12800, 19200)
    r = np.linspace(0, 1, 6400)
    for values, label, color, style in (
            (1 - 3*r, '不校正：1−3r', RED, '--'),
            (1 + r, '仅翻极性：1+r', GREEN, '-.'),
            (np.ones(6400), '完整校正：1', BLUE, '-')):
        axes[0, 0].plot(index/16000, values, style, color=color, lw=1.9, label=label)
    axes[0, 0].axhline(0, color=MUTED, linewidth=0.9)
    axes[0, 0].set(
        title='(a) 重叠区的有符号幅度系数',
        xlabel='共同接收时轴 t / s（重叠进度 r = (t−0.8)/0.4 ∈ [0, 1]）',
        ylabel='相对同槽参考的倍率',
        xlim=(.8, 1.2), ylim=(-2.3, 2.7),
    )
    axes[0, 0].legend(fontsize=9.8)

    begin, end = report['waveform_display_interval_samples']
    for key, label, color, style in (
            ('reference', '参考＝完整校正', BLUE, '-'),
            ('naive', '不校正', RED, ':'),
            ('polarity', '仅翻极性', GREEN, '--')):
        axes[0, 1].plot(np.arange(begin, end)/16000, signals[key][0, begin:end],
                        style, color=color, linewidth=1.45, label=label)
    t_zero = 0.8 + 0.4 / 3.0
    axes[0, 1].axvline(t_zero, color=RED, linestyle='--', linewidth=1.35, alpha=0.85, zorder=2)
    add_callout_box(
        axes[0, 1], 'r = 1/3：相消零点',
        xy=(t_zero, 0.015), xytext=(0.9255, 0.235),
        color=RED, fontsize=9.8, rad=-0.12, ha='left', va='center',
    )
    axes[0, 1].set(title='(b) 第一槽波形：经过相消零点',
                   xlabel='共同接收时轴 / s', ylabel='归一化幅度', ylim=(-.17, .31))
    axes[0, 1].set_xticks([.925, .930, .935, .940, .945])
    axes[0, 1].legend(fontsize=9.6, loc='upper right')

    for ax, window, title, xlabel, ylim in (
        (axes[1, 0], 'primary', '(c) 主评分窗：含 400 ms 渐变', '主评分窗（含 400 ms 渐变）', (-.12, 5.2)),
        (axes[1, 1], 'post_overlap', '(d) 后评分窗：渐变结束之后', '渐变后稳态窗', (-.2, 10.8)),
    ):
        keys = ('naive', 'polarity', 'corrected')
        values = []
        for key in keys:
            stats = report['pcm_integer_measurements'][key][window]
            values.append(
                sum(stats['integer_reference_error_squared_sum_per_channel'])
                / sum(stats['integer_reference_squared_sum_per_channel'])
            )
        bars = ax.bar(range(3), values, color=[RED, GREEN, BLUE], width=.55,
                      alpha=.85, edgecolor=INK, linewidth=0.65)
        for bar, hatch in zip(bars, ('///', '..', '')):
            bar.set_hatch(hatch)
        for i, value in enumerate(values):
            ax.text(i, value + 0.14, f'{value:.2f}', ha='center', fontsize=10.2, color=INK)
        ax.set(title=title, xlabel=xlabel, ylabel='归一化均方误差（NMSE）',
               xticks=range(3), xticklabels=['不校正', '仅翻极性', '完整校正'], ylim=ylim)

    for ax in axes.flat:
        ax.grid(axis='y')
        ax.set_axisbelow(True)
    set_clean_suptitle(fig, '槽位排列正确后，仍须检查极性与增益')
    fig.get_layout_engine().set(w_pad=0.06, h_pad=0.08, wspace=0.04, hspace=0.06)
    metadata = {
        'SourceScript': 'scripts/make_css_figures.py',
        'SourceScriptDigest': report['source_sha256']['scripts/make_css_figures.py'],
        'GeneratorInputs': json.dumps(report['source_sha256'], sort_keys=True),
        'AudioManifestDigest': report['audio_manifest_sha256'],
        'NumericalReportDigest': hashlib.sha256(report_path.read_bytes()).hexdigest(),
    }
    destination = ROOT/'figures/fig71_css_polarity_gain.png'
    metadata['FigureFilename'] = destination.name
    save_book_figure(fig, destination, dpi=150, quantize=True, metadata=metadata, close=True)
    print(destination.relative_to(ROOT))


if __name__ == '__main__':
    main()
