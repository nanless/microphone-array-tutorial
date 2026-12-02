"""Figure74: known covariance, target mismatch and explicit evidence thresholds.

The Chapter 11 physical case reuses the unique Chapter 5 solvers. This script
plots its pure numerical result, writes no audio and makes no device/ASR claim.
Only the current figure/report or ordinary external paths may be written.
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
from codes.chapters.ch11.core.selection_physics import beamformer_selection_case

FIGURE = ROOT/'figures/fig74_selection_evidence.png'
REPORT = ROOT/'codes/chapters/ch11/reports/figure74_selection_evidence.json'
SOURCE_PATHS = (
    'scripts/make_selection_figures.py',
    'codes/chapters/ch11/core/selection_physics.py',
    'codes/chapters/ch11/core/selection.py',
    'codes/chapters/ch03/core/geometry.py',
    'codes/chapters/ch05/core/beamforming.py',
    'codes/chapters/ch04/core/covariance.py',
    'codes/chapters/ch02/core/conventions.py',
    'codes/chapters/ch00/io_contracts.py',
)
CANDIDATES = ('ds', 'mvdr_0', 'mvdr_0_1', 'mvdr_1')


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _destination(path, official, suffix):
    path = validate_report_destination(path)
    if path.suffix != suffix or (path.resolve().is_relative_to(ROOT) and path.resolve() != official):
        raise ValueError('only the current figure/report or an ordinary external destination is allowed')
    return path


def _sources():
    result = {}
    for relative in SOURCE_PATHS:
        source = validate_parent_chain(ROOT/relative)
        if not source.is_file():
            raise ValueError('figure source must be an ordinary file: '+relative)
        result[relative] = _sha(source.read_bytes())
    return result


def generate_figure(figure_path=FIGURE, report_path=REPORT):
    # Reject bad destinations before computing or creating any output parent.
    figure_path = _destination(figure_path, FIGURE, '.png')
    report_path = _destination(report_path, REPORT, '.json')
    sources = _sources()
    case = beamformer_selection_case()
    rows = case['candidates']
    if [row['candidate_id'] for row in rows] != list(CANDIDATES):
        raise ValueError('figure requires the four declared candidates in their fixed order')
    parameters = case['parameters']
    target_power = parameters['target_power']
    values = np.array([[row[key] for key in ('actual_noise_power', 'actual_NMSE',
                                            'response_amplitude_error', 'WNG_dB', 'DI_dB')]
                       for row in rows], dtype=float)
    if values.shape != (4, 5) or not np.all(np.isfinite(values)) or target_power != 1.:
        raise ValueError('finite fixed single-frequency scores and target power 1 are required')
    if any(row['measured_latency_ms'] is not None for row in rows) or case['device_selected'] is not None:
        raise ValueError('this figure has no measured device latency or selected device')
    labels = [row['label'] for row in rows]
    plot_data = {
        'candidate_ids': list(CANDIDATES), 'labels': labels,
        'noise_power_normalized_by_target': (values[:, 0]/target_power).tolist(),
        'actual_NMSE': values[:, 1].tolist(),
        'response_amplitude_error': values[:, 2].tolist(),
        'WNG_dB': values[:, 3].tolist(),
        'DI_dB_separate_diffuse_model': values[:, 4].tolist(),
        'response_amplitude_error_upper_limit': parameters['response_amplitude_error_upper_limit'],
        'WNG_lower_limit_dB': parameters['WNG_lower_limit_dB'],
        'acoustic_verdicts': [row['acoustic_verdict'] for row in rows],
        'device_verdicts': [row['device_verdict'] for row in rows],
        'DI_scope': 'DI uses the separate 3-D isotropic diffuse coherence Gamma, not the actual R_n',
        'decision_scope': 'known nominal/actual directions; acoustic-only eligibility does not supply missing device evidence',
    }
    report = {'schema_version': 1, 'exercise_id': 'E11-20',
              'script_sha256': sources['scripts/make_selection_figures.py'],
              'source_sha256': sources, 'numerical_case': case, 'plot_data': plot_data,
              'environment': {'python': platform.python_version(), 'numpy': np.__version__,
                              'matplotlib': matplotlib.__version__},
              'limits': 'Known single-frequency ensemble statistics and prescribed 5-degree target mismatch only; '
                        'no WAV, estimated covariance/DOA, worst-case optimizer, device latency, ASR or listening test.'}
    json.dumps(report, allow_nan=False)
    plt.rcParams.update({'font.family': 'sans-serif',
        'font.sans-serif': ['PingFang SC', 'Hiragino Sans GB', 'Noto Sans CJK SC', 'Microsoft YaHei',
                           'Arial Unicode MS', 'DejaVu Sans'],
        'axes.unicode_minus': False, 'font.size': 11.2, 'axes.titlesize': 12.2,
        'axes.labelsize': 11.2, 'legend.fontsize': 11.0,
        'xtick.labelsize': 11.0, 'ytick.labelsize': 11.0,
        'text.color': '#1E242B', 'axes.labelcolor': '#1E242B', 'axes.edgecolor': '#4A5058',
        'axes.linewidth': 0.9, 'axes.spines.top': False, 'axes.spines.right': False,
        'grid.color': '#DFDCD4', 'grid.linestyle': '--', 'grid.linewidth': 0.65,
        'legend.facecolor': '#FAF9F6', 'legend.edgecolor': '#DDD8CE', 'legend.framealpha': 0.94})
    fig, axes = plt.subplots(2, 2, figsize=(9.2, 7.1), constrained_layout=True)
    x = np.arange(4)
    xtick_labels = ['DS', r'$\alpha_{\mathrm{dl}}=0$', r'$\alpha_{\mathrm{dl}}=0.1$', r'$\alpha_{\mathrm{dl}}=1$']
    colors = ['#237263' if row['acoustic_verdict'] == 'pass' else '#B84A2E' for row in rows]
    hatches = ['' if row['acoustic_verdict'] == 'pass' else '/' for row in rows]
    noise, total, error, wng, di = values.T

    # (a) Noise power & total NMSE (3 decimals)
    axes[0, 0].bar(x, noise/target_power, color='#1F5A92', alpha=0.86, width=.52,
                   edgecolor='#1E242B', linewidth=0.55, label=r'输出噪声 / $P_s$')
    axes[0, 0].plot(x, total, 'kd', markersize=6.5, zorder=4, label='总 NMSE（含 5° 失配）')
    for position, val_n, val_t in zip(x, noise, total):
        y_top = max(val_n / target_power, val_t)
        axes[0, 0].annotate(f'{val_t:.3f}', (position, y_top), xytext=(0, 7),
                            textcoords='offset points', ha='center', fontsize=11.0)
    axes[0, 0].set(title='(a) 输出噪声与失配总误差', ylabel=r'噪声 / $P_s$ 或 NMSE',
                   xticks=x, xticklabels=xtick_labels, xlim=(-0.55, 3.55), ylim=(0, 1.48))
    axes[0, 0].legend(loc='upper right')
    axes[0, 0].grid(axis='y', alpha=.22)
    axes[0, 0].set_axisbelow(True)

    # (b) 5-degree target response amplitude error (3 decimals)
    bars_b = axes[0, 1].bar(x, error, color=colors, alpha=0.86, width=.52,
                            edgecolor='#1E242B', linewidth=0.55)
    for bar, hatch in zip(bars_b, hatches):
        bar.set_hatch(hatch)
    limit = parameters['response_amplitude_error_upper_limit']
    axes[0, 1].axhline(limit, color='#1E242B', linestyle='--', linewidth=1.2, label=f'硬上限 {limit:.2f}')
    for position, value in zip(x, error):
        if position == 0:
            axes[0, 1].annotate(f'{value:.3f}', xy=(position, value), xytext=(position, 0.068),
                                ha='center', va='bottom', fontsize=11.0,
                                bbox=dict(fc='#FAF9F6', ec='none', alpha=0.90, pad=0.8),
                                arrowprops=dict(arrowstyle='->', color='#237263', lw=1.1))
        else:
            axes[0, 1].annotate(f'{value:.3f}', (position, value), xytext=(0, 6),
                                textcoords='offset points', ha='center', fontsize=11.0)
    axes[0, 1].set(title='(b) 5° 失配下的目标响应偏差', ylabel=r'$|\vec{w}^{\,H} \vec{a}_{\mathrm{true}} - 1|$',
                   xticks=x, xticklabels=xtick_labels, xlim=(-0.55, 3.55), ylim=(0, .285))
    axes[0, 1].legend(loc='upper right')
    axes[0, 1].grid(axis='y', alpha=.22)
    axes[0, 1].set_axisbelow(True)

    # (c) White noise gain WNG (kept at fig.axes[2] for index consistency)
    bars_c = axes[1, 0].bar(x, wng, color=colors, alpha=0.86, width=.52,
                            edgecolor='#1E242B', linewidth=0.55)
    for bar, hatch in zip(bars_c, hatches):
        bar.set_hatch(hatch)
    wng_limit = parameters['WNG_lower_limit_dB']
    axes[1, 0].axhline(wng_limit, color='#1E242B', linestyle='--', linewidth=1.2, label=f'硬下限 {wng_limit:g} dB')
    for position, value in zip(x, wng):
        axes[1, 0].annotate(f'{value:.2f}'.replace('-', '−'), (position, value),
                            xytext=(0, 6 if value >= 0 else -15),
                            textcoords='offset points', ha='center', fontsize=11.0)
    axes[1, 0].set(title='(c) 白噪声增益 WNG', ylabel='WNG（dB）',
                   xticks=x, xticklabels=xtick_labels, xlim=(-0.55, 3.55), ylim=(-11.5, 7.2))
    axes[1, 0].legend(loc='upper center', bbox_to_anchor=(.52, 1.0))
    axes[1, 0].grid(axis='y', alpha=.22)
    axes[1, 0].set_axisbelow(True)

    # (d) Visual diffuse DI & pass/fail acoustic constraint gating (replaces ax.table())
    bars_d = axes[1, 1].bar(x, di, color=colors, alpha=0.86, width=.52,
                            edgecolor='#1E242B', linewidth=0.55)
    for bar, hatch in zip(bars_d, hatches):
        bar.set_hatch(hatch)
    axes[1, 1].axhline(0.0, color='#4A5058', linewidth=0.95)
    for position, value, row in zip(x, di, rows):
        axes[1, 1].annotate(f'{value:.2f}'.replace('-', '−'), (position, value),
                            xytext=(0, 6 if value >= 0 else -15),
                            textcoords='offset points', ha='center', fontsize=11.0)
        passed = row['acoustic_verdict'] == 'pass'
        badge_txt = '通过' if passed else '淘汰'
        badge_col = '#237263' if passed else '#B84A2E'
        axes[1, 1].text(position, 2.55, badge_txt, ha='center', va='center', fontsize=11.0,
                        color='white', fontweight=600,
                        bbox=dict(fc=badge_col, ec='none', boxstyle='round,pad=0.28'))
    axes[1, 1].text(3.0, -2.55, 'NMSE 更低\n(仍待测延迟)', ha='center', va='center', fontsize=11.0,
                    color='#237263',
                    bbox=dict(fc='#FAF9F6', ec='#237263', lw=0.9, boxstyle='round,pad=0.25'))
    axes[1, 1].set(title='(d) 扩散场 DI 与声学硬门禁结论', ylabel='扩散场 DI（dB）',
                   xticks=x, xticklabels=xtick_labels, xlim=(-0.55, 3.55), ylim=(-6.8, 3.8))
    axes[1, 1].grid(axis='y', alpha=.22)
    axes[1, 1].set_axisbelow(True)

    fig.suptitle('图74  波束形成选型：先核硬约束，再比实际失配损失', fontsize=14.5)
    fig.get_layout_engine().set(w_pad=0.06, h_pad=0.08, wspace=0.05, hspace=0.06)
    if _sources() != sources:
        plt.close(fig)
        raise ValueError('figure sources changed during numerical preparation')
    write_json_report(report_path, report)
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    _destination(figure_path, FIGURE, '.png')
    fig.savefig(figure_path, dpi=150, bbox_inches='tight', facecolor='white', metadata={
        'FigureFilename': figure_path.name,
        'SourceScript': 'scripts/make_selection_figures.py', 'SourceScriptDigest': report['script_sha256'],
        'GeneratorInputs': json.dumps(sources, sort_keys=True),
        'NumericalReportDigest': _sha(report_path.read_bytes())})
    plt.close(fig)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-image', type=Path, default=FIGURE)
    parser.add_argument('--report', type=Path, default=REPORT)
    args = parser.parse_args()
    result = generate_figure(args.output_image, args.report)
    print(json.dumps({'figure': str(args.output_image), 'report': str(args.report),
                      'exercise_id': result['exercise_id'], 'source_sha256': result['source_sha256']}, indent=2))


if __name__ == '__main__':
    main()
