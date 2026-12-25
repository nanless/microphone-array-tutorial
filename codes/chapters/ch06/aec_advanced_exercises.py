"""Exact, dimensionless answer key for E06-08..E06-10.

The cases are deliberately tiny. They verify algebra and model boundaries,
not speech quality, detector performance, or industrial AEC throughput.
Importing this module performs no experiment or file access.
"""
from __future__ import annotations

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import json
import sys


CHAPTER_EXERCISES = {
    "E06-08": ("IPNLMS 纯比例（κ=1）零初值死锁反例", "IPNLMS Pure-Proportionate Zero-Start Deadlock", None),
    "E06-09": ("RLS 指数遗忘权重与采样率/块率时间换算", "RLS Exponential Forgetting Weight vs Physical Time", None),
    "E06-10": ("两带 Haar 子带块抽头数与交叉带配对延迟", "Two-Band Haar Block Taps & Crossband Pairing Wait", None),
}


def main(argv: list[str] | None = None) -> int:
    from codes.chapters.ch00.cli_summary import (
        ExerciseEntry,
        format_exercise_summary,
        run_chapter_cli,
        serialize_strict_json,
    )

    parser = argparse.ArgumentParser(
        description="第 6 章（进阶 AEC 手算 E06-08..10）— dual-track human summary & strict JSON CLI."
    )
    parser.add_argument("--list", action="store_true", help="List exercise IDs and concise topics.")
    parser.add_argument("--exercise", type=str, default=None, metavar="ID", help="Run a single exercise by ID (e.g., E06-09).")
    parser.add_argument("--json", action="store_true", help="Emit strict finite UTF-8 JSON.")
    parser.add_argument("--en", action="store_true", help="Use English headings in human summary mode.")
    parser.add_argument("--summary", action="store_true", help="Force human-readable summary table even when stdout is redirected.")
    args = parser.parse_args(argv)

    if args.list or args.exercise is not None:
        forward: list[str] = []
        if args.list:
            forward.append("--list")
        if args.exercise is not None:
            forward.extend(["--exercise", args.exercise])
        if args.json:
            forward.append("--json")
        if args.en:
            forward.append("--en")
        return run_chapter_cli("第 6 章（进阶 AEC 手算 E06-08..10）", CHAPTER_EXERCISES, run_exercises, forward)

    raw_all = serialize_strict_json(run_exercises())
    want_human = args.summary or args.en or (not args.json and sys.stdout.isatty())
    if args.json or not want_human:
        print(json.dumps(raw_all, ensure_ascii=False, indent=2, allow_nan=False))
        return 0

    entries = [ExerciseEntry(ex_id, spec[0], spec[1], spec[2]) for ex_id, spec in CHAPTER_EXERCISES.items()]
    print(format_exercise_summary("第 6 章（进阶 AEC 手算 E06-08..10）", entries, raw_all, english=args.en))
    return 0


def run_exercises() -> dict:
    # E06-08: IPNLMS pure-proportionate zero-start deadlock at kappa=1.
    # E06-09: exponential forgetting measures UPDATE count, not physical seconds.
    old_weight = 0.99 ** 100
    # E06-10: the fourth physical tap may reach the block two steps back.
    physical_taps = 4
    block_taps = physical_taps // 2 + 1

    return {
        "E06-08": {
            "pure_proportionate_zero_start_update": [0.0, 0.0],
            "reason": "all g_l vanish at kappa=1 and zero weights",
        },
        "E06-09": {
            "old_observation_weight_after_100_updates": old_weight,
            "elapsed_seconds_if_16khz_sample_updates": 100 / 16000,
            "elapsed_seconds_if_10ms_block_updates": 100 * .01,
        },
        "E06-10": {
            "physical_taps": physical_taps,
            "minimum_block_taps": block_taps,
            "unconstrained_crossband_weights": 4 * block_taps,
            "minimum_pairing_wait_samples": 1,
            "scope": "two-band Haar block FIR, not an industrial cost benchmark",
        },
    }


if __name__ == "__main__":
    raise SystemExit(main())
