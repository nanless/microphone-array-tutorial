"""Run compact chapter 6--9 NumPy baselines from the repository root.

The AEC input is noiseless and exactly matched, so its very high ERLE only
checks arithmetic convergence; it is not a real-recording performance claim.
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
from codes.chapters.ch06.core.aec import erle_db, nlms  # noqa: E402
from codes.chapters.ch07.core.dereverberation import offline_wpe  # noqa: E402
from codes.chapters.ch08.core.separation import pit_permutation, si_sdr  # noqa: E402
from codes.chapters.ch09.core.tracking import CircularParticleFilter, ConstantVelocityKalman  # noqa: E402


def run_baselines() -> dict:
    rng = np.random.default_rng(7)

    reference = rng.normal(size=3000)
    path = np.array([0.8, -0.25, 0.1])
    microphone = np.convolve(reference, path, mode="full")[: reference.size]
    residual, _, weights = nlms(reference, microphone, 3, step_size=0.5)
    aec_erle_db = float(erle_db(microphone[1000:], residual[1000:]))

    predictor = 0.5 + 0.25j
    spectrum = np.empty((1, 30), dtype=np.complex128)
    spectrum[0, 0] = 1.0 + 0.3j
    for frame in range(1, spectrum.shape[-1]):
        spectrum[0, frame] = np.conj(predictor) * spectrum[0, frame - 1]
    dereverberated = offline_wpe(spectrum, taps=1, delay=1, iterations=1, power_floor=1e-8)
    before_power = float(np.mean(np.abs(spectrum[0, 1:]) ** 2))
    after_power = float(np.mean(np.abs(dereverberated[0, 1:]) ** 2))

    references = rng.normal(size=(2, 400))
    estimates = references[::-1] + 0.01 * rng.normal(size=references.shape)
    permutation, score = pit_permutation(estimates, references)
    single_si_sdr_db = float(si_sdr(estimates[0], references[1]))

    kalman = ConstantVelocityKalman([179.0, 2.0], np.eye(2), np.diag([0.1, 0.01]))
    kalman.predict(1.0)
    kalman.update(-178.0, 4.0)

    particle_filter = CircularParticleFilter(np.linspace(-180.0, 180.0, 200, endpoint=False))
    particle_filter.predict(2.0, 1.0, 1.0, rng)
    particle_filter.update(-178.0, 5.0, clutter_probability=0.1)
    particle_filter.resample_if_needed(rng)
    pf_angle_deg = float(particle_filter.estimate())

    return {
        "schema_version": 1,
        "scope": "Chapter 6-9 deterministic NumPy baseline checks",
        "aec_weights": weights,
        "aec_matched_noiseless_erle_db": aec_erle_db,
        "wpe_known_predictor": predictor,
        "wpe_before_power": before_power,
        "wpe_after_power": after_power,
        "pit_permutation": list(permutation),
        "pit_mean_si_sdr_db": float(score),
        "single_source_si_sdr_db": single_si_sdr_db,
        "kalman_state": kalman.state.copy(),
        "particle_filter_angle_deg": pf_angle_deg,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Chapter 6-9 NumPy baselines (human text by default, strict JSON with --json)."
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

    print(
        "AEC weights:",
        np.round(res["aec_weights"], 3),
        "matched-noiseless ERLE:",
        round(res["aec_matched_noiseless_erle_db"], 1),
        "dB (arithmetic check only)",
    )
    print(
        "WPE known one-tap predictor:",
        res["wpe_known_predictor"],
        "valid-frame power",
        f"{res['wpe_before_power']:.3e} -> {res['wpe_after_power']:.3e}",
    )
    print("PIT permutation:", tuple(res["pit_permutation"]), "mean SI-SDR:", round(res["pit_mean_si_sdr_db"], 1), "dB")
    print("single-source SI-SDR:", round(res["single_source_si_sdr_db"], 1), "dB")
    print("Kalman state:", np.round(res["kalman_state"], 2))
    print("PF angle:", round(res["particle_filter_angle_deg"], 1), "degrees")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
