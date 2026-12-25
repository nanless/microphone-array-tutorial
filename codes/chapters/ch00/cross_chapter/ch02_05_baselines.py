"""Run the book's small Chapter 2--5 NumPy baselines.

Execute from the repository root:

    .venv/bin/python codes/chapters/ch00/cross_chapter/ch02_05_baselines.py

The script creates no files.  Its printed values are checks, not performance
benchmarks or claims about real recordings.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from codes.chapters.ch00.cli_summary import serialize_strict_json  # noqa: E402
from codes.chapters.ch05.core.beamforming import (  # noqa: E402
    blocking_matrix,
    dsb_weights,
    lcmv_weights,
    mvdr_weights,
    wiener_gain,
)
from codes.chapters.ch03.core.covariance import spatial_covariance  # noqa: E402
from codes.chapters.ch04.core.doa import (  # noqa: E402
    bartlett_spectrum,
    capon_spectrum,
    gcc_phat,
    music_spectrum,
)
from codes.chapters.ch03.core.geometry import plane_wave_steering  # noqa: E402
from codes.chapters.ch02.core.spectral import istft, stft  # noqa: E402


def run_baselines() -> dict:
    rng = np.random.default_rng(20260922)

    waveform = rng.standard_normal((2, 1000))
    spectra = stft(waveform, n_fft=128, hop_length=32)
    reconstructed = istft(spectra, n_fft=128, hop_length=32, length=1000)
    covariance = spatial_covariance(spectra)
    stft_max_error = float(np.max(np.abs(waveform - reconstructed)))

    sample_rate = 16_000
    x2 = np.zeros(64)
    x1 = np.zeros(64)
    x2[20] = 1.0
    x1[23] = 1.0
    tau, _, _, _ = gcc_phat(x1, x2, sample_rate)
    tau_samples = float(tau * sample_rate)

    scan_covariance = np.array([[1.25, 1.0], [1.0, 1.25]], dtype=complex)
    scan_vectors = np.array([[1.0, 1.0], [1.0, 1.0j]])
    bartlett = bartlett_spectrum(scan_covariance, scan_vectors)
    capon = capon_spectrum(scan_covariance, scan_vectors)
    music = music_spectrum(scan_covariance, scan_vectors, source_count=1)

    positions = np.array([[0.0, 0.0], [0.04, 0.0]])
    steering = plane_wave_steering(positions, [1000.0], np.deg2rad(30.0))[0]
    fixed = dsb_weights(steering)
    dsb_resp = np.vdot(fixed, steering)

    target = np.array([1.0, 1.0], dtype=complex)
    interference = np.array([1.0, 1.0j], dtype=complex)
    noise_covariance = 10.0 * np.outer(interference, interference.conj()) + np.eye(2)
    adaptive = mvdr_weights(noise_covariance, target)
    mvdr_resp = np.vdot(adaptive, target)

    constraints = np.column_stack((target, interference))
    constrained = lcmv_weights(np.eye(2), constraints, np.array([1.0, 0.0]))
    blocker = blocking_matrix(target)
    lcmv_resp = constraints.conj().T @ constrained
    gsc_residual = blocker.conj().T @ target
    wiener = float(wiener_gain(4.0, 0.7))

    return {
        "schema_version": 1,
        "scope": "Chapter 2-5 deterministic NumPy baseline checks",
        "stft_shape": list(spectra.shape),
        "stft_round_trip_max_error": stft_max_error,
        "scm_shape": list(covariance.shape),
        "gcc_phat_tau12_samples": tau_samples,
        "bartlett_spectrum_0_30_deg": bartlett,
        "capon_spectrum_0_30_deg": capon,
        "music_spectrum_0_30_deg": music,
        "dsb_target_response": dsb_resp,
        "mvdr_weights": adaptive,
        "mvdr_target_response": mvdr_resp,
        "lcmv_responses_target_interference": lcmv_resp,
        "gsc_blocking_residual": gsc_residual,
        "wiener_gain_power4_noise0p7": wiener,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Chapter 2-5 NumPy baselines (human text by default, strict JSON with --json)."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit strict finite UTF-8 JSON.",
    )
    args = parser.parse_args(argv)
    res = run_baselines()
    if args.json:
        print(json.dumps(serialize_strict_json(res), ensure_ascii=False, indent=2, allow_nan=False))
        return 0

    print("STFT shape (channels, frequency, frames):", tuple(res["stft_shape"]))
    print("STFT round-trip maximum error:", res["stft_round_trip_max_error"])
    print("SCM shape (frequency, channels, channels):", tuple(res["scm_shape"]))
    print("GCC-PHAT tau12 (samples):", res["gcc_phat_tau12_samples"])
    print("Bartlett [0 deg, 30 deg]:", res["bartlett_spectrum_0_30_deg"])
    print("Capon [0 deg, 30 deg]:", res["capon_spectrum_0_30_deg"])
    print("MUSIC [0 deg, 30 deg]:", res["music_spectrum_0_30_deg"])
    print("DSB target response:", res["dsb_target_response"])
    print("MVDR weights:", res["mvdr_weights"])
    print("MVDR target response:", res["mvdr_target_response"])
    print("LCMV responses [target, interference]:", res["lcmv_responses_target_interference"])
    print("GSC blocking residual:", res["gsc_blocking_residual"])
    print("Wiener gain for output power 4 and noise power 0.7:", res["wiener_gain_power4_noise0p7"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
