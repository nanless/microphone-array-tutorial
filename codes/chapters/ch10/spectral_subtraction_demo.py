"""E10-13: power spectral subtraction, a hand calculation, and listening data.

Run with ``python -m codes.chapters.ch10.spectral_subtraction_demo``. No files are
written; WAV exports are generated separately by generate_audio_samples.py.
"""

from __future__ import annotations

# Allow the documented direct-file command as well as python -m.
if __name__ == "__main__" and not __package__:
    import sys as _chapter_entry_sys
    from pathlib import Path as _ChapterEntryPath
    _chapter_entry_sys.path.insert(0, str(_ChapterEntryPath(__file__).resolve().parents[3]))

import json

import numpy as np

from codes.chapters.ch00.cli_summary import run_chapter_cli
from codes.chapters.ch00.core.audio_samples import build_cases
from codes.chapters.ch10.core.noise_suppression import power_spectral_subtraction


def run_demo() -> dict:
    # The first column is the known noise-only frame.  The second is a
    # noisy target frame.  Both have phase zero in this tiny calculation.
    observed = np.array([[2. + 0j, 3. + 0j, 1. + 0j]])
    soft, noise = power_spectral_subtraction(observed, np.array([0]), floor_ratio=.04)
    zero, _ = power_spectral_subtraction(observed, np.array([0]), floor_ratio=0.)
    case = build_cases()['spectral_subtraction']
    signals = case['signals']
    preamble = slice(0, case['parameters']['noise_only_samples'])
    rms = lambda name: float(np.sqrt(np.mean(signals[name][preamble] ** 2)))
    return {
        'exercise_id': 'E10-13',
        'hand': {'noise_power': float(noise[0]), 'noisy_bin_powers': [9., 1.],
                 'floor_ratio': .04, 'output_powers': [float(abs(soft[0, 1]) ** 2),
                                                       float(abs(soft[0, 2]) ** 2)],
                 'output_amplitudes': [float(abs(soft[0, 1])), float(abs(soft[0, 2]))],
                 'zero_floor_low_bin_amplitude': float(abs(zero[0, 2]))},
        'audio': {'sample_rate_hz': 16000, 'samples': len(signals['spectral_clean']),
                  'noise_only_samples': case['parameters']['noise_only_samples'],
                  'noise_only_frame_count': len(case['parameters']['noise_only_stft_frame_indices']),
                  'noise_only_rms': {name: rms(name) for name in
                                     ('spectral_noisy', 'spectral_floor04', 'spectral_floor00')},
                  'interpretation': 'single deterministic synthetic example, not a speech-quality score'},
    }


EXERCISES = {
    'E10-13': (
        '功率谱减地板与前导纯噪段 RMS 对比',
        'Power Spectral Subtraction Floor & Preamble Noise RMS',
        run_demo,
    ),
}


def main(argv: list[str] | None = None) -> int:
    return run_chapter_cli(
        '第 10 章：功率谱减与地板演示',
        EXERCISES,
        lambda: {'E10-13': run_demo()},
        argv=argv,
        chapter_label_en='Chapter 10: Power Spectral Subtraction & Floor Demo',
    )


if __name__ == '__main__':
    raise SystemExit(main())
