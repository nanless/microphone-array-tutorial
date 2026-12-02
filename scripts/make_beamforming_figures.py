"""Generate figure 68 from the actual E05-15 PCM and its checked manifest.

Run from the repository root: .venv/bin/python scripts/make_beamforming_figures.py
Existing figure generators retain their independent source identities.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.make_figures import plt, finalize_figure, C_BLUE, C_RED, C_GREEN
from codes.chapters.ch00.core.audio_samples import read_pcm16
from codes.chapters.ch05.examples.generate_phase_audio import DEFAULT_OUTPUT, check_assets
import numpy as np


def measurements():
    manifest = check_assets(DEFAULT_OUTPUT)
    inputs = {path: hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
              for path in (*manifest['source_sha256'], 'scripts/make_figures.py',
                           'scripts/make_beamforming_figures.py')}
    manifest_sha = hashlib.sha256((DEFAULT_OUTPUT/'MANIFEST.json').read_bytes()).hexdigest()
    report = {'figure': 68, 'exercise_id': 'E05-15', 'source_sha256': inputs,
              'audio_manifest_sha256': manifest_sha,
              'wav_sha256': {name: record['sha256'] for name, record in manifest['files'].items()},
              'parameters': manifest['parameters'], 'samples': manifest['samples'],
              'limits': manifest['limits'],
              'plot_scope': 'actual PCM excerpt, known-frequency projections, actual PCM power and total reference error; no noise or SNR experiment'}
    signals = {name: read_pcm16((DEFAULT_OUTPUT/sample['file']).read_bytes())[1][0]
               for name, sample in manifest['samples'].items()}
    return manifest, report, signals


def main():
    manifest, report, signals = measurements()
    report_path = ROOT/'codes/chapters/ch05/reports/figure68_phase_reference.json'
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    names, labels, colors = ('reference', 'flip', 'quadrature'), ('参考', '高频反号', '高频正交'), (C_BLUE, C_RED, C_GREEN)
    styles, markers = ('-', '--', '-.'), ('o', 's', '^')
    fig = plt.figure(figsize=(9.2, 6.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 0.95])
    ax_wav = fig.add_subplot(gs[0, 0])
    ax_phs = fig.add_subplot(gs[0, 1])
    ax_bar = fig.add_subplot(gs[1, :])

    # (a) One clean fundamental 500 Hz cycle (2.0 ms = 33 samples)
    fs, start, count = 16000, 2400, 33
    time = np.arange(count)/fs*1000
    for name, label, color, style in zip(names, labels, colors, styles):
        ax_wav.plot(time, signals[name][start:start+count], style, label=label, color=color, linewidth=1.9)
    ax_wav.set(title='(a) 双音时域波形对比（1 个 500 Hz 周期）',
               xlabel='相对时间 / ms', ylabel='波形幅度',
               xlim=(0.0, 2.0), ylim=(-.23, .31))
    ax_wav.legend(ncol=3, loc='upper center', fontsize=9.8, handlelength=1.4,
                  columnspacing=0.8, handletextpad=0.4)

    # (b) Relative phase per frequency with generous horizontal margins
    x = np.arange(2)
    for i, (name, label, color, marker) in enumerate(zip(names, labels, colors, markers)):
        pair = np.asarray(manifest['samples'][name]['pcm_measurements']['response_real_imag'])
        phase = np.angle(pair[:, 0]+1j*pair[:, 1])*180/np.pi
        # The signed half-turn is the same phase class; choose +180 for clarity.
        phase[np.isclose(abs(phase), 180)] = 180
        ax_phs.plot(x+(i-1)*.08, phase, marker, color=color, label=label, markersize=7.5, zorder=4)
    ax_phs.axhline(0, color='#9AA0A6', linestyle=':', linewidth=0.9, zorder=1)
    ax_phs.annotate('+180°', (1.0, 180), xytext=(12, 0), textcoords='offset points',
                    va='center', color=C_RED, fontsize=9.5)
    ax_phs.annotate('0°', (0.92, 0), xytext=(-22, 10), textcoords='offset points',
                    va='center', color=C_BLUE, fontsize=9.5)
    ax_phs.annotate('−90°', (1.08, -90), xytext=(10, 0), textcoords='offset points',
                    va='center', color=C_GREEN, fontsize=9.5)
    ax_phs.set(title='(b) 各频点输出相对参考的相位',
               xticks=x, xticklabels=['500 Hz（低频）', '1500 Hz（高频）'],
               xlim=(-0.48, 1.52), yticks=[-90, 0, 90, 180], ylim=(-125, 220),
               ylabel='相对相位 / °')
    ax_phs.legend(loc='upper left', framealpha=0.95)

    # (c) Merged grouped bar chart: average power vs total reference MSE (3 decimals)
    power = [manifest['samples'][n]['pcm_integer_measurements']['mean_square_all_channels'] for n in names]
    error = [manifest['samples'][n]['pcm_integer_measurements']['total_reference_mse_per_channel'][0] for n in names]
    xb = np.arange(3)
    width = 0.30
    bars_p = ax_bar.bar(xb - width/2, power, width, color=C_BLUE, alpha=0.86,
                        edgecolor='#1E242B', linewidth=0.6, label='稳窗平均功率')
    bars_e = ax_bar.bar(xb + width/2, error, width, color=C_RED, alpha=0.86, hatch='/',
                        edgecolor='#1E242B', linewidth=0.6, label='参考总误差 MSE')
    ax_bar.axhline(0.01, color='#1E242B', linestyle='--', linewidth=1.2, zorder=3,
                   label='解析等功率基准 0.010')
    for bar, val in zip(bars_p, power):
        ax_bar.text(bar.get_x() + bar.get_width()/2, val + 0.0008, f'{val:.3f}',
                    ha='center', va='bottom', fontsize=10.5)
    for bar, val in zip(bars_e, error):
        ax_bar.text(bar.get_x() + bar.get_width()/2, val + 0.0008, f'{val:.3f}',
                    ha='center', va='bottom', fontsize=10.5)
    ax_bar.set(title='(c) 稳窗平均功率与参考总误差对比（同功率、异波形）',
               xticks=xb, xticklabels=labels, ylabel='功率 / MSE',
               xlim=(-0.55, 2.55), ylim=(0.0, 0.0295))
    ax_bar.legend(ncol=3, loc='upper center', framealpha=0.95)

    for ax in (ax_wav, ax_phs, ax_bar):
        ax.grid(axis='y', alpha=.22)
        ax.set_axisbelow(True)
    fig.suptitle('图68  逐频相位对照：等功率输出仍对应不同波形')
    finalize_figure(fig)
    fig.get_layout_engine().set(w_pad=0.06, h_pad=0.08, wspace=0.04, hspace=0.06)
    metadata = {'SourceScript': 'scripts/make_beamforming_figures.py',
                'SourceScriptDigest': report['source_sha256']['scripts/make_beamforming_figures.py'],
                'GeneratorInputs': json.dumps(report['source_sha256'], sort_keys=True),
                'AudioManifestDigest': report['audio_manifest_sha256'],
                'NumericalReportDigest': hashlib.sha256(report_path.read_bytes()).hexdigest()}
    destination = ROOT/'figures/fig68_phase_reference.png'
    metadata['FigureFilename'] = destination.name
    fig.savefig(destination, dpi=150, bbox_inches='tight', facecolor='white', metadata=metadata)
    plt.close(fig)
    print(destination.relative_to(ROOT))


if __name__ == '__main__':
    main()
