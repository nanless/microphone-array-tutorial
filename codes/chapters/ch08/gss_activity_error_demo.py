"""Show exact E-step consequences of missing and false speaker activity labels.

The spatial likelihoods are fixed numbers. This script does not estimate cACG
shape matrices, run EM, form spatial covariances, beamform, or score speech.
"""

from __future__ import annotations

# Allow the documented direct-file command as well as python -m.
if __name__ == "__main__" and not __package__:
    import sys as _chapter_entry_sys
    from pathlib import Path as _ChapterEntryPath
    _chapter_entry_sys.path.insert(0, str(_ChapterEntryPath(__file__).resolve().parents[3]))

import json
import numpy as np

from codes.chapters.ch08.core.separation import guided_activity_posterior


def run_experiment() -> dict:
    weights = np.array([0.4, 0.4, 0.2])  # speaker 1, speaker 2, background
    likelihoods = np.array([[8.0, 1.0, 1.0],
                            [1.0, 8.0, 1.0],
                            [1.0, 1.0, 1.0]])
    correct = np.array([[1, 0], [0, 1], [0, 0]])
    missing_first = correct.copy()
    missing_first[0, 0] = 0
    false_on_silence = correct.copy()
    false_on_silence[2, 0] = 1
    posteriors = {
        "correct": guided_activity_posterior(weights, likelihoods, correct),
        "missed_speaker_1_first_frame": guided_activity_posterior(weights, likelihoods, missing_first),
        "false_speaker_1_on_silent_frame": guided_activity_posterior(weights, likelihoods, false_on_silence),
    }
    return {
        "scope": "one frequency, fixed likelihoods and priors; E step only, no fitted cACGMM or audio separation",
        "class_order": ["speaker_1", "speaker_2", "always_active_background"],
        "frame_truth": ["speaker_1_only", "speaker_2_only", "all_speakers_silent"],
        "mixture_weights": weights.tolist(),
        "relative_spatial_likelihoods": likelihoods.tolist(),
        "speaker_activity": {"correct": correct.tolist(),
                             "missed_speaker_1_first_frame": missing_first.tolist(),
                             "false_speaker_1_on_silent_frame": false_on_silence.tolist()},
        "posteriors": {name: value.tolist() for name, value in posteriors.items()},
        "speaker_1_first_frame_posterior_correct": float(posteriors["correct"][0, 0]),
        "speaker_1_first_frame_posterior_when_missed": float(posteriors["missed_speaker_1_first_frame"][0, 0]),
        "speaker_1_silent_frame_posterior_correct": float(posteriors["correct"][2, 0]),
        "speaker_1_silent_frame_posterior_when_falsely_active": float(posteriors["false_speaker_1_on_silent_frame"][2, 0]),
    }


DEMO_CASES = {
    "gss_activity_error": (
        "GSS 引导活动标注漏检与虚警对后验概率的影响",
        "GSS Missing & False Activity Label Impact on Posteriors",
        run_experiment,
    ),
}


def main(argv: list[str] | None = None) -> int:
    from codes.chapters.ch00.cli_summary import run_chapter_cli
    import sys

    if argv is None:
        argv = sys.argv[1:]
    if "--json" in argv and "--list" not in argv and "--exercise" not in argv:
        print(json.dumps(run_experiment(), ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    return run_chapter_cli(
        "第 8 章（GSS 说话人活动误差灵敏度演示）",
        DEMO_CASES,
        lambda: {"gss_activity_error": run_experiment()},
        argv,
        chapter_label_en="Chapter 8 (GSS Speaker Activity Error Sensitivity Demo)",
    )


if __name__ == "__main__":
    raise SystemExit(main())
