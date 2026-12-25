"""Chapter 1: finite records, alignment error, binaural cues, and dBA self-noise budget.

Run ``.venv/bin/python -m codes.chapters.ch01.chapter01_experiments``. E01-04--11
use deterministic mathematical inputs and actual published mathematical WAVs,
not device or listener measurements.
No files are written. Powers are dimensionless digital mean squares, without
subtracting sample means; dB values are relative levels, never dB SPL.
"""
from __future__ import annotations

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import json
import hashlib
from pathlib import Path
import sys
import numpy as np

from codes.chapters.ch00.cli_summary import (
    ExerciseEntry,
    format_exercise_summary,
    run_chapter_cli,
    serialize_strict_json,
)
from codes.chapters.ch00.core.audio_samples import alignment_error_case, read_pcm16
from codes.chapters.ch01.core.spatial_coherence_and_dba import (
    iec61672_a_weighting,
    sensor_dba_trap_and_sofa_coordinates,
)
from codes.chapters.ch01.examples.generate_binaural_cues import check_assets, wav_metadata

ROOT = Path(__file__).resolve().parents[3]


def _tone_amplitudes(signal: np.ndarray, fs: int, frequencies: tuple[int, ...]) -> list[float]:
    """Real sine/cosine least squares on the published integer-period window."""
    index = np.arange(1600, 30400)
    basis = np.column_stack([function(2 * np.pi * frequency * index / fs)
                             for frequency in frequencies for function in (np.sin, np.cos)])
    coefficients = np.linalg.lstsq(basis, signal[index], rcond=None)[0]
    return [float(np.hypot(coefficients[i], coefficients[i + 1]))
            for i in range(0, len(coefficients), 2)]


def published_alignment_measurements() -> dict:
    """Validate and measure the four committed alignment WAVs, without writing."""
    manifest_path = ROOT / "codes/chapters/ch00/audio/MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    records = [row for row in manifest["files"] if row["group"] == "alignment_error"]
    stems = {"alignment_reference", "alignment_array", "alignment_unaligned", "alignment_aligned"}
    if {Path(row["file"]).stem for row in records} != stems or len(records) != 4:
        raise ValueError("Alignment manifest must contain exactly the four expected WAVs")
    if manifest["groups"]["alignment_error"]["common_export_gain"] != 1.:
        raise ValueError("Alignment fixtures require the published common export gain 1")
    for path, recorded_hash in manifest["generator_inputs"].items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != recorded_hash:
            raise ValueError(f"Alignment generating source is stale: {path}")
    decoded_signals, assets = {}, {}
    for row in records:
        relative_path = f"codes/chapters/{row['chapter']}/audio/{row['file']}"
        payload = (ROOT / relative_path).read_bytes()
        actual_hash = hashlib.sha256(payload).hexdigest()
        metadata = wav_metadata(payload)
        channels = 2 if row["file"] == "alignment_array.wav" else 1
        required = {"sample_rate_hz": 16000, "channels": channels, "samples_per_channel": 32000,
                    "sample_width_bytes": 2, "compression": "NONE"}
        if actual_hash != row["sha256"] or metadata != required:
            raise ValueError(f"Published alignment SHA/PCM format mismatch: {relative_path}")
        if (row["sample_rate_hz"], row["channels"], row["samples"], row["common_export_gain"]) != (16000, channels, 32000, 1.):
            raise ValueError(f"Alignment manifest format/gain mismatch: {relative_path}")
        fs, decoded = read_pcm16(payload)
        stem = Path(row["file"]).stem
        decoded_signals[stem] = decoded
        assets[stem] = {"path": relative_path, "sha256": actual_hash, **metadata,
                        "tone_amplitudes_by_channel": [_tone_amplitudes(channel, fs, (1000, 4000))
                                                        for channel in decoded]}
    if not np.array_equal(decoded_signals["alignment_reference"], decoded_signals["alignment_aligned"]):
        raise ValueError("Published alignment reference and aligned output differ")
    floats = alignment_error_case()["signals"]
    scores = {}
    for domain, signals in (("float", floats), ("pcm", decoded_signals)):
        amplitudes = {stem: _tone_amplitudes(signals[stem][0] if signals[stem].ndim == 2 else signals[stem],
                                           16000, (1000, 4000))
                      for stem in ("alignment_reference", "alignment_unaligned", "alignment_aligned")}
        reference = amplitudes["alignment_reference"]
        scores[domain] = {"cases": [
            {"frequency_hz": frequency, "reference_amplitude": reference[i],
             "unaligned_amplitude": amplitudes["alignment_unaligned"][i],
             "aligned_amplitude": amplitudes["alignment_aligned"][i],
             "unaligned_amplitude_ratio": amplitudes["alignment_unaligned"][i] / reference[i],
             "unaligned_level_change_db": float(20 * np.log10(amplitudes["alignment_unaligned"][i] / reference[i])),
             "aligned_amplitude_ratio": amplitudes["alignment_aligned"][i] / reference[i]}
            for i, frequency in enumerate((1000, 4000))]}
    return {"manifest_path": str(manifest_path.relative_to(ROOT)),
            "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
            "source_sha256": manifest["generator_inputs"], "assets": assets,
            "scoring_interval_samples": [1600, 30400], "scoring_samples": 28800,
            "measurement": "Real sine/cosine least squares, unchanged common export gain 1; no mean removal",
            "float_measurements": scores["float"], "pcm_measurements": scores["pcm"]}


def finite_record_cross_terms() -> dict:
    """E01-04: expand the square before interpreting a short-record gain."""
    noise = np.array([[1., 1., -1., -1.], [1., -1., 1., -1.]])
    rows = []
    for count in (4, 3):
        first, second = noise[:, :count]
        mean = (first + second) / 2
        p1, p2 = float(np.mean(first**2)), float(np.mean(second**2))
        cross = float(np.mean(first * second))
        power = float(np.mean(mean**2))
        rows.append({
            "samples": count, "noise_1": first.tolist(), "noise_2": second.tolist(),
            "products": (first * second).tolist(), "average": mean.tolist(),
            "average_squared": (mean**2).tolist(),
            "input_mean_squares": [p1, p2], "cross_second_moment": cross,
            "diagonal_contribution": (p1 + p2) / 4,
            "cross_contribution": cross / 2, "output_mean_square": power,
            "gain_relative_to_channel_1_db": float(10 * np.log10(p1 / power)),
        })
    return {"cases": rows,
            "measurement": "Uncentered finite-record mean square; no sample-mean removal",
            "limits": "Fixed sequences demonstrate the identity, not statistical independence. "
                      "Cropping shares samples, so these are not independent trials."}


def residual_sample_delay() -> dict:
    """E01-05: target-only loss when two equal channels differ by one sample.

    Compare sinusoidal amplitudes, not pointwise error against an unmatched
    time reference. Integer-period projection is independent of the analytic
    cosine identity. After alignment both channels equal s[n-1].
    """
    fs = 16000
    index = np.arange(16000)
    rows = []
    for frequency in (1000, 4000):
        phase = 2 * np.pi * frequency * index / fs
        first = np.sin(phase)
        second = np.sin(phase - 2 * np.pi * frequency / fs)
        averaged = (first + second) / 2
        amplitude = float(2 * abs(np.mean(averaged * np.exp(-1j * phase))))
        ratio = float(np.cos(np.pi * frequency / fs))
        rows.append({"frequency_hz": frequency,
                     "interchannel_phase_rad": float(2 * np.pi * frequency / fs),
                     "target_amplitude_ratio": ratio,
                     "projected_target_amplitude_ratio": amplitude,
                     "target_power_ratio": ratio**2,
                     "target_level_change_db": float(20 * np.log10(ratio)),
                     "aligned_target_amplitude_ratio": 1.0})
    return {"sample_rate_hz": fs, "residual_delay_samples": 1,
            "residual_delay_seconds": 1 / fs, "cases": rows,
            "unaligned_common_delay_samples": .5,
            "aligned_common_delay_samples": 1,
            "published_audio": published_alignment_measurements(),
            "limits": "No noise is present: these are target level changes, not SNR gains. "
                      "Exact alignment is known, not estimated."}


def woodworth_comparison() -> dict:
    """E01-06: compare a ray model around a sphere with unobstructed points.

    Woodworth: Aaronson & Hartmann (2014), JASA 135, 817--823,
    DOI 10.1121/1.4861243. Antipodal ears, distant source, frontal hemisphere;
    the signed formula extends the unsigned ray length by left/right symmetry.
    It is a high-frequency approximation, not a listener threshold or HRTF.
    """
    radius, speed, fs = .0875, 343., 16000
    rows = []
    for angle in (-90, -30, -1, 0, 1, 30, 90):
        theta = np.deg2rad(angle)
        sphere = float(radius * (theta + np.sin(theta)) / speed)
        free = float(2 * radius * np.sin(theta) / speed)
        rows.append({"azimuth_deg": angle, "azimuth_rad": float(theta),
                     "sphere_itd_us": sphere * 1e6,
                     "free_point_itd_us": free * 1e6,
                     "sphere_itd_samples": sphere * fs,
                     "free_point_itd_samples": free * fs})
    return {"head_radius_m": radius, "sound_speed_m_s": speed,
            "sample_rate_hz": fs, "cases": rows,
            "angle_convention": "Zero is front; positive angles point right",
            "itd_convention": "left arrival minus right arrival; positive means right arrives first",
            "limits": "The sphere and free points are different physical models; "
                      "neither predicts a universal human discrimination threshold."}


def mixture_power_and_identifiability() -> dict:
    """E01-07: finite-record cross terms and nonunique signal/noise decomposition."""
    def measure(signal, noise):
        signal, noise = np.asarray(signal, dtype=float), np.asarray(noise, dtype=float)
        ps, pv = float(np.mean(signal**2)), float(np.mean(noise**2))
        cross = float(np.mean(signal * noise))
        mixture = signal + noise
        return {"signal": signal.tolist(), "noise": noise.tolist(), "mixture": mixture.tolist(),
                "signal_mean_square": ps, "noise_mean_square": pv,
                "cross_second_moment": cross, "mixture_mean_square": float(np.mean(mixture**2)),
                "sum_of_component_mean_squares": ps + pv, "cross_contribution": 2 * cross,
                "snr_db": float(10 * np.log10(ps / pv))}
    signal = [1, -1, 1, -1]
    return {"illustrative_cross_terms": [measure(signal, noise) for noise in
                                          ([1, 1, -1, -1], signal, [-1, 1, -1, 1])],
            "cases": [measure([1, 0, -1, 0], [1, 0, -1, 0]),
                      measure([1.5, 0, -1.5, 0], [.5, 0, -.5, 0])],
            "limits": "Uncentered finite-record identity. Observing x alone does not specify which decomposition is true; "
                      "these constructed noise components are not assumed independent of the target."}


def binaural_level_and_delay() -> dict:
    """E01-08: read actual stereo PCM and report amplitude and delay separately."""
    manifest = check_assets()
    return {"sample_rate_hz": manifest["sample_rate_hz"],
            "common_export_gain": manifest["common_export_gain"],
            "channel_order": manifest["channel_order"], "conventions": manifest["conventions"],
            "samples": manifest["samples"], "files": manifest["files"],
            "source_sha256": manifest["source_sha256"], "limits": manifest["limits"]}


def white_noise_gain() -> dict:
    """E01-09: target preservation alone does not bound weight noise amplification."""
    noise = np.array([[1., 1., -1., -1.], [1., -1., 1., -1.]])
    rows = []
    for values in ((.5, .5), (2., -1.)):
        weights = np.array(values)
        target_gain = float(np.sum(weights))
        noise_power = float(np.mean((weights @ noise)**2))
        gain = target_gain**2 / float(np.sum(weights**2))
        rows.append({"weights": list(values), "target_amplitude_gain": target_gain,
                     "squared_weight_norm": float(np.sum(weights**2)),
                     "output_noise_mean_square": noise_power,
                     "white_noise_gain_linear": gain, "white_noise_gain_db": float(10 * np.log10(gain))})
    return {"noise_channels": noise.tolist(), "input_noise_mean_squares": [1., 1.], "cases": rows,
            "limits": "The finite sequences have zero cross moment and equal unit mean square. "
                      "White-noise gain concerns the equal-variance uncorrelated-noise model, not arbitrary noise or directivity."}


def spectral_response_and_source_spectrum() -> dict:
    """E01-10: artificial FIRs, source-weighted ILD and nonzero support.

The four published WAVs are verified and reread by the strict read-only
generator check. They are mathematical controls, not measured HRIRs.
"""
    from codes.chapters.ch01.examples.generate_spectral_cues import check_assets as check_spectral_assets
    from codes.chapters.ch01.core.spectral_cues import (
        build_cases, measure_response, FREQUENCIES, SAMPLE_RATE,
    )
    manifest = check_spectral_assets()
    analytic = []
    for frequency in FREQUENCIES:
        omega = 2 * np.pi * frequency / SAMPLE_RATE
        left = 1 + .5 * np.exp(-1j * omega)
        right = 1 - .5 * np.exp(-1j * omega)
        ratio = right / left
        analytic.append({
            "frequency_hz": frequency,
            "left_power_gain": float(1.25 + np.cos(omega)),
            "right_power_gain": float(1.25 - np.cos(omega)),
            "ild_right_minus_left_db": float(20 * np.log10(abs(ratio))),
            "ipd_right_minus_left_rad": float(np.angle(ratio)),
            "ipd_right_minus_left_deg": float(np.rad2deg(np.angle(ratio))),
        })
    signals = build_cases()
    controls = []
    zero_right = signals['flat_stereo'].copy()
    zero_right[1] = 0
    for name, source, stereo in (
            ('zero_source_and_outputs', signals['flat_source'] * 0, signals['flat_stereo'] * 0),
            ('zero_right_channel', signals['flat_source'], zero_right)):
        try:
            measure_response(source, stereo)
        except ValueError as error:
            controls.append({"case": name, "finite_metrics_rejected": True, "reason": str(error)})
        else:
            raise AssertionError(f"Expected undefined finite cue metrics for {name}")
    return {"published_audio": manifest, "analytic_spectral": analytic,
            "zero_support_controls": controls,
            "limits": "Known-frequency artificial FIR controls. Zero-channel controls are outside the two-FIR fixture. "
                      "No measured HRTF/HRIR, calibrated sound pressure or direction truth. "
                      "Source cancellation needs nonzero support; total-band ILD remains source-weighted. "
                      "Quantized PCM response ratios need not equal analytic ratios exactly."}


def sensor_dba_noise_budget() -> dict:
    """E01-11: IEC 61672-1 A-weighting vs 1/f differential self-noise budget."""
    full = sensor_dba_trap_and_sofa_coordinates()
    grid_full_audio = np.arange(20.0, 20000.0 + 1.0, 10.0, dtype=np.float64)
    w_full = np.asarray(iec61672_a_weighting(grid_full_audio)["power_weight"], dtype=np.float64)
    psd_a_full = np.ones_like(grid_full_audio)
    psd_b_full = 0.5 * (1.0 + 1000.0 / grid_full_audio)
    ratio_full = float(np.sum(psd_b_full * w_full) / np.sum(psd_a_full * w_full))
    return {
        "iec61672_spot_table": full["iec61672_spot_table"],
        "r_a_1000": full["r_a_1000"],
        "mic_b_over_a_unweighted_100hz": full["mic_b_over_a_unweighted_100hz"],
        "mic_b_over_a_unweighted_100hz_db": full["mic_b_over_a_unweighted_100hz_db"],
        "dba_band_50_8000_hz": full["dba_band_50_8000_hz"],
        "dba_band_20_20000_hz": {
            "num_points": int(grid_full_audio.size),
            "a_weighted_ratio_b_over_a": ratio_full,
            "apparent_dba_advantage_b_db": float(-10.0 * np.log10(ratio_full)),
        },
        "endfire_differential_1cm": full["endfire_differential_1cm"],
        "limits": (
            "Analytical parametric self-noise PSD model under IEC 61672-1 A-weighting and "
            "first-order endfire differential equalization; not anechoic chamber MEMS characterization."
        ),
    }


def run_exercises() -> dict:
    """Stable exercise IDs; metadata lives inside each individual result."""
    return {"E01-04": finite_record_cross_terms(),
            "E01-05": residual_sample_delay(), "E01-06": woodworth_comparison(),
            "E01-07": mixture_power_and_identifiability(),
            "E01-08": binaural_level_and_delay(), "E01-09": white_noise_gain(),
            "E01-10": spectral_response_and_source_spectrum(),
            "E01-11": sensor_dba_noise_budget()}


CHAPTER_EXERCISES = {
    "E01-04": ("有限记录二次展开交叉项", "Finite-Record Cross Terms", finite_record_cross_terms),
    "E01-05": ("单采样残余延迟与已发布对齐 WAV", "Residual 1-Sample Delay & Alignment WAVs", residual_sample_delay),
    "E01-06": ("刚球头 Woodworth ITD vs 自由点模型", "Woodworth Sphere vs Free-Point ITD", woodworth_comparison),
    "E01-07": ("有限记录混合功率与可辨识性", "Mixture Power & Identifiability", mixture_power_and_identifiability),
    "E01-08": ("双耳电平差与时延（PCM16 读回）", "Binaural ILD & Delay (PCM16 Readback)", binaural_level_and_delay),
    "E01-09": ("目标保真与白噪声增益（WNG）边界", "Target Preservation & White Noise Gain", white_noise_gain),
    "E01-10": ("频率相关方向谱响应与零支撑反例", "Frequency-Dependent Spectral Cues & Zero Support", spectral_response_and_source_spectrum),
    "E01-11": ("IEC 61672 A 计权与 1/f 硅麦自噪预算", "IEC 61672 A-Weighting & 1/f Self-Noise Budget", sensor_dba_noise_budget),
}


def main(argv: list[str] | None = None) -> int:
    """Dual-track CLI preserving direct-subprocess bare JSON compatibility."""
    parser = argparse.ArgumentParser(
        description="第 1 章（多麦直觉与基础物理）— dual-track human summary & strict JSON CLI."
    )
    parser.add_argument("--list", action="store_true", help="List exercise IDs and concise topics for this chapter.")
    parser.add_argument("--exercise", type=str, default=None, metavar="ID", help="Run and display a single exercise by ID (e.g., E01-05).")
    parser.add_argument("--json", action="store_true", help="Emit strict finite UTF-8 JSON.")
    parser.add_argument("--en", action="store_true", help="Use English table headings and hints in human summary mode.")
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
        return run_chapter_cli("第 1 章（多麦直觉与基础物理）", CHAPTER_EXERCISES, run_exercises, forward)

    raw_all = serialize_strict_json(run_exercises())
    want_human = args.summary or args.en or (not args.json and sys.stdout.isatty())
    if args.json or not want_human:
        print(json.dumps(raw_all, ensure_ascii=False, indent=2, allow_nan=False))
        return 0

    entries = [ExerciseEntry(ex_id, spec[0], spec[1], spec[2]) for ex_id, spec in CHAPTER_EXERCISES.items()]
    print(format_exercise_summary("第 1 章（多麦直觉与基础物理）", entries, raw_all, english=args.en))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
