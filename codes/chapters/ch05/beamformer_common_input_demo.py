"""One controlled DSB/MVDR/LCMV comparison for Chapter 5.

All numbers use an exact, single-frequency covariance and deterministic
steering vectors. They are not speech scores, sample estimates, or an
industrial beamformer benchmark.
"""

from __future__ import annotations

# Allow the documented direct-file command as well as python -m.
if __name__ == "__main__" and not __package__:
    import sys as _chapter_entry_sys
    from pathlib import Path as _ChapterEntryPath
    _chapter_entry_sys.path.insert(0, str(_ChapterEntryPath(__file__).resolve().parents[3]))

import json

import numpy as np

from codes.chapters.ch05.core.beamforming import dsb_weights, lcmv_weights, mvdr_weights
from codes.chapters.ch03.core.geometry import plane_wave_steering


def run_experiment() -> dict:
    sound_speed_m_s = 343.0
    frequency_hz = 2000.0
    microphone_spacing_m = 0.04
    interferer_power = 10.0
    white_noise_power_per_mic = 1.0
    target_power = 1.0
    design_target_deg = 0.0
    true_target_deg = 10.0
    interferer_deg = 40.0
    relative_loading = 1.0

    positions_m = np.column_stack(
        (np.arange(4, dtype=float) * microphone_spacing_m, np.zeros(4))
    )

    def steering(angle_deg: float) -> np.ndarray:
        return plane_wave_steering(
            positions_m, [frequency_hz], np.deg2rad(angle_deg),
            sound_speed=sound_speed_m_s,
        )[0]

    design_target = steering(design_target_deg)
    true_target = steering(true_target_deg)
    interferer = steering(interferer_deg)
    interference_plus_noise = (
        interferer_power * np.outer(interferer, interferer.conj())
        + white_noise_power_per_mic * np.eye(4)
    )
    methods = {
        "DSB": dsb_weights(design_target),
        "MVDR": mvdr_weights(interference_plus_noise, design_target),
        "MVDR_loaded": mvdr_weights(
            interference_plus_noise, design_target,
            relative_diagonal_loading=relative_loading,
        ),
        "LCMV": lcmv_weights(
            interference_plus_noise,
            np.column_stack((design_target, interferer)),
            np.array([1.0, 0.0]),
        ),
    }
    rows = []
    for name, weights in methods.items():
        nominal_response = np.vdot(weights, design_target)
        true_response = np.vdot(weights, true_target)
        interferer_response = np.vdot(weights, interferer)
        noise_power = float(np.vdot(weights, interference_plus_noise @ weights).real)
        norm_squared = float(np.vdot(weights, weights).real)
        rows.append({
            "method": name,
            "nominal_target_response_abs": float(abs(nominal_response)),
            "true_target_response_abs": float(abs(true_response)),
            "true_target_gain_db": float(20 * np.log10(abs(true_response))),
            "interferer_response_abs": float(abs(interferer_response)),
            "white_noise_gain_db": float(
                10 * np.log10(1.0 / norm_squared)
            ),
            "white_noise_gain_reference": "nominal design steering at 0 degrees",
            "true_target_white_noise_gain_db": float(10*np.log10(abs(true_response)**2/norm_squared)),
            "interference_plus_noise_output_power": noise_power,
            "true_target_output_sinr_db": float(
                10 * np.log10(target_power * abs(true_response) ** 2 / noise_power)
            ),
        })

    return {
        "model": {
            "geometry": "four-element ULA, x=0,0.04,0.08,0.12 m; broadside +y",
            "frequency_hz": frequency_hz,
            "sound_speed_m_s": sound_speed_m_s,
            "design_target_deg": design_target_deg,
            "true_target_deg": true_target_deg,
            "white_noise_gain_direction_deg": design_target_deg,
            "interferer_deg": interferer_deg,
            "target_power": target_power,
            "interferer_power": interferer_power,
            "white_noise_power_per_mic": white_noise_power_per_mic,
            "relative_diagonal_loading": relative_loading,
            "absolute_diagonal_loading": relative_loading
            * float(np.trace(interference_plus_noise).real / 4),
            "covariance_source": "exact interference plus white noise, no target leakage",
            "statistics": "deterministic analytic powers; no random trials or confidence interval",
        },
        "reference_mic_sinr_db": float(
            10 * np.log10(target_power / (interferer_power + white_noise_power_per_mic))
        ),
        "results": rows,
    }


def _summary_payload() -> dict:
    raw = run_experiment()
    return {
        row["method"]: {
            "true_target_gain_db": row["true_target_gain_db"],
            "interferer_response_abs": row["interferer_response_abs"],
            "white_noise_gain_db": row["white_noise_gain_db"],
            "true_target_output_sinr_db": row["true_target_output_sinr_db"],
        }
        for row in raw["results"]
    }


DEMO_CASES = {
    "DSB": ("延迟求和波束形成（DSB）", "Delay-and-Sum Beamformer (DSB)", lambda: _summary_payload()["DSB"]),
    "MVDR": ("无加载最小方差无失真响应（MVDR）", "Unloaded MVDR Beamformer", lambda: _summary_payload()["MVDR"]),
    "MVDR_loaded": ("对角加载 MVDR（α_dl=1.0）", "Diagonally Loaded MVDR (alpha_dl=1.0)", lambda: _summary_payload()["MVDR_loaded"]),
    "LCMV": ("线性约束最小方差（LCMV 零陷干扰）", "LCMV Beamformer with Interferer Null", lambda: _summary_payload()["LCMV"]),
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
        "第 5 章（同输入 DSB/MVDR/LCMV 对比演示）",
        DEMO_CASES,
        _summary_payload,
        argv,
        chapter_label_en="Chapter 5 (Common-Input DSB/MVDR/LCMV Demo)",
    )


if __name__ == "__main__":
    raise SystemExit(main())
