"""Twenty-five deterministic engineering/mathematics exercises, Chapters 10–13.

Run with ``python -m codes.chapters.ch00.cross_chapter.exercises_engineering``. No hardware,
network, playback, or file writes are performed. Values are teaching inputs,
not measured product performance. Audio samples have a separate generator.
"""

from __future__ import annotations

# Allow the documented direct-file command as well as python -m.
if __name__ == "__main__" and not __package__:
    import sys as _chapter_entry_sys
    from pathlib import Path as _ChapterEntryPath
    _chapter_entry_sys.path.insert(0, str(_ChapterEntryPath(__file__).resolve().parents[4]))

import json
import math

import numpy as np

from codes.chapters.ch03.core.covariance import spatial_covariance
from codes.chapters.ch10.core.engineering import (
    HysteresisVAD, PeakProtectAGC, RingBuffer, estimate_sro_ppm,
    q15_quantize, simulate_deadline_queue,
)


def block_consumption(input_block: int, consumer_block: int, callbacks: int) -> dict:
    """Track half-open sample ranges; this models buffering, not CPU timing.

    Callback 1 delivers [0, input_block) at input_block / sample_rate seconds.
    Every complete consumer block is consumed immediately; the remainder stays.
    """
    for value in (input_block, consumer_block, callbacks):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError("block sizes and callback count must be positive integers")
    consumed, events, leftovers = 0, [], []
    for callback in range(1, callbacks + 1):
        available = callback * input_block
        while available - consumed >= consumer_block:
            events.append({"callback": callback, "start": consumed,
                           "stop": consumed + consumer_block})
            consumed += consumer_block
        leftovers.append(available - consumed)
    return {"events": events, "leftovers": leftovers, "consumed": consumed}


def coupled_resource_budget() -> dict:
    """E10-14: serial work, in-flight storage, and repeated-schedule energy."""
    costs = [4., 4., 25., 4., 4., 4.]
    period = 10.
    finish = 0.
    timeline = []
    for index, duration in enumerate(costs):
        arrival = index * period
        start = max(arrival, finish)
        finish = start + duration
        timeline.append({"arrival_ms": arrival, "start_ms": start,
                         "finish_ms": finish, "response_ms": finish-arrival})
    queue = simulate_deadline_queue(np.asarray(costs), period, 3)
    frame_kib = 4 * 160 * 4 / 1024
    state_kib = 400 + 200 + 60
    active_fraction = sum(costs) / (period * len(costs))
    average_power = 1.2 * active_fraction + .2 * (1-active_fraction)
    return {"frame_period_ms": period, "processing_ms": costs, "timeline": timeline,
            "offered_work_rtf": active_fraction, **queue,
            "frame_kib": frame_kib, "state_kib": state_kib,
            "peak_memory_kib": state_kib + 3 * frame_kib,
            "memory_limit_kib": 700., "sample_max_response_ms": max(row["response_ms"] for row in timeline),
            "active_power_w": 1.2, "idle_power_w": .2,
            "average_power_w_if_schedule_repeats": average_power,
            "estimated_runtime_h_if_schedule_repeats": 3.7 * 2 * .8 / average_power,
            "model_scope": "constructed six-frame serial schedule; no device timing or stable p99"}


def run_exercises() -> dict:
    """Return stable exercise IDs with JSON-safe intermediate and final values."""
    results = {}
    times = np.array([0., 10., 20.])
    delays = np.array([.002, .003, .004])
    ppm, offset = estimate_sro_ppm(times, delays)
    results["E10-01"] = {
        "times_s": times.tolist(), "delays_s": delays.tolist(),
        "first_order_ppm": ppm, "offset_ms": offset * 1000,
        "output_input_rate_ratio": 1 / (1 + ppm * 1e-6),
        "drift_600s_ms": ppm * 1e-6 * 600 * 1000,
    }
    vad = HysteresisVAD(.08, .03, 2)
    energies = [0., .09, .04, 0., 0., 0.]
    results["E10-02"] = {
        "energies": energies,
        "active": [bool(vad.update(np.full(160, np.sqrt(e)))) for e in energies],
    }
    ring = RingBuffer(4)
    ring.write(np.array([1., 2., 3.]))
    ring.write(np.array([4., 5.]))
    results["E10-03"] = {"retained": ring.read(4).tolist(), "dropped": ring.dropped}
    costs = np.array([2., 18., 18., 2., 2., 2.])
    results["E10-04"] = {
        "offered_work_rtf": float(costs.sum() / (len(costs) * 10)),
        **simulate_deadline_queue(costs, 10., 2),
    }
    quantizer_input = np.array([-1., -.5/32768, .5/32768, 1.5/32768, 1.])
    results["E10-05"] = {"input": quantizer_input.tolist(),
                            "q15": q15_quantize(quantizer_input).tolist()}
    agc = PeakProtectAGC(.8, 4., .5, .5)
    gains, peaks = [], []
    for amplitude in (.2, 2.):
        output, gain = agc.process(np.array([-amplitude, amplitude]))
        gains.append(float(gain))
        peaks.append(float(np.max(np.abs(output))))
    results["E10-06"] = {"gains": gains, "output_peaks": peaks}
    results["E10-07"] = {
        "scalar_samples": 160 * 4, "bytes_per_callback": 160 * 4 * 2,
        "duration_ms": 160 / 16000 * 1000, "bytes_per_second": 16000 * 4 * 2,
    }
    results["E10-08"] = {
        "input_block": 160, "sample_rate_hz": 16000,
        "common_multiple_samples": math.lcm(160, 240, 512),
        "consumers": {str(size): block_consumption(160, size, 48)
                      for size in (240, 512)},
    }
    correct_gain, reversed_gain = (1 + .9) / 2, (1 - .9) / 2
    results["E10-09"] = {
        "correct_target_gain": correct_gain, "reversed_target_gain": reversed_gain,
        "relative_target_level_db": 20 * math.log10(reversed_gain / correct_gain),
    }
    smoothing = {}
    for interval_ms, steps in ((10, 32), (32, 10)):
        coefficient = -math.expm1(-interval_ms / 100)
        remaining = 1.
        for _ in range(steps):
            remaining *= 1 - coefficient
        smoothing[str(interval_ms)] = {"coefficient": coefficient, "steps": steps,
                                      "remaining_error_fraction": remaining}
    results["E10-10"] = {"time_constant_ms": 100, "duration_ms": 320,
                         "updates": smoothing}
    direction = np.array([1., 0., 0.])
    displacements = np.array([[.0005, 0., 0.], [0., .0005, 0.]])
    projected = displacements @ direction
    results["E10-11"] = {
        "projected_displacements_m": projected.tolist(),
        "phase_errors_deg": (360 * 4000 * projected / 343).tolist(),
    }
    clock_times = np.arange(6.)
    known_step = np.where(clock_times >= 3, .001, 0.)
    stepped_delays = 100e-6 * clock_times + known_step
    biased_ppm, biased_offset = estimate_sro_ppm(clock_times, stepped_delays)
    corrected_ppm, corrected_offset = estimate_sro_ppm(clock_times, stepped_delays - known_step)
    results["E10-12"] = {
        "times_s": clock_times.tolist(), "delays_ms": (stepped_delays * 1000).tolist(),
        "whole_fit_ppm": biased_ppm, "whole_fit_offset_ms": biased_offset * 1000,
        "known_step_removed_ppm": corrected_ppm,
        "known_step_removed_offset_ms": corrected_offset * 1000,
    }
    results["E10-14"] = coupled_resource_budget()
    base_latency = sum([16, 8, 22, 5, 70])
    results["E11-01"] = {
        "alias_boundary_hz": 343 / (.04 * 2),
        "drift_300s_ms": 80e-6 * 300 * 1000,
        "maximum_alignment_interval_s": .0001 / 80e-6,
        "base_latency_ms": base_latency,
        "with_separator_ms": base_latency + 48 + 18,
    }
    average_power = .2 * .1 + 1.2 * .9
    results["E11-02"] = {
        "scored_files": 8, "expected_files": 10, "coverage": 8 / 10,
        "average_power_w": average_power,
        "nominal_energy_wh": 3.7 * 2,
        "estimated_runtime_h": 3.7 * 2 * .8 / average_power,
    }
    reference_words, errors = np.array([10, 90]), np.array([1, 45])
    results["E11-03"] = {
        "reference_words": reference_words.tolist(), "errors": errors.tolist(),
        "per_file_wer": (errors / reference_words).tolist(),
        "macro_average_wer": float(np.mean(errors / reference_words)),
        "pooled_wer": float(errors.sum() / reference_words.sum()),
    }
    latencies = np.array([*range(1, 20), 100.])
    probabilities = (.5, .95, .99)
    ranks = [math.ceil(p * len(latencies)) for p in probabilities]
    results["E11-04"] = {
        "latencies_ms": latencies.tolist(), "nearest_ranks": ranks,
        "nearest_rank_ms": [float(np.sort(latencies)[rank - 1]) for rank in ranks],
        "linear_interpolation_ms": np.quantile(latencies, probabilities, method="linear").tolist(),
    }
    ring_candidates = []
    for microphones in (4, 6):
        nearest_spacing = 2 * .04 * math.sin(math.pi / microphones)
        adjacent_boundary = 343 / (2 * nearest_spacing)
        ring_candidates.append({"microphones": microphones,
                                "nearest_neighbor_spacing_m": nearest_spacing,
                                "adjacent_pair_boundary_hz": adjacent_boundary,
                                "passes_adjacent_4khz_screen": adjacent_boundary >= 4000})
    results["E11-05"] = {"ring_radius_m": .04, "screen_frequency_hz": 4000,
                         "playback_aec_required": True, "candidates": ring_candidates,
                         "scope": "adjacent-pair spacing screen, not global circular-array alias guarantee"}
    meeting_cases = []
    for name, errors, latency, streams in (("single_beam", 25, 90, 1),
                                           ("beam_plus_wpe", 20, 115, 1),
                                           ("two_stream_separator", None, 180, 2)):
        meeting_cases.append({"name": name, "errors_per_100_reference_words": errors,
                              "wer": errors / 100 if errors is not None else None,
                              "score_protocol": ("same_reference_single_output_wer"
                                                 if streams == 1 else
                                                 "undefined_until_multistream_protocol_is_fixed"),
                              "latency_ms": latency,
                              "output_streams": streams,
                              "passes_hard_limits": latency <= 150 and streams == 1})
    results["E11-06"] = {"reference_words": 100, "latency_limit_ms": 150,
                         "required_output_streams": 1, "candidates": meeting_cases,
                         "scope": "constructed single-output word counts; no comparable multistream score or population ranking"}
    results["E11-07"] = {"relative_sro_ppm": 80., "allowed_drift_ms": .1,
                         "initial_offset_ms": 2., "candidates": [
                             {"realignment_interval_s": interval,
                              "drift_ms": 80e-6 * interval * 1000,
                              "passes_drift_limit": 80e-6 * interval * 1000 <= .1}
                             for interval in (10., 1.)],
                         "maximum_interval_s": .0001 / 80e-6,
                         "scope": "known constant SRO, no dropped samples or timestamp noise"}
    x, h = np.array([1., 2.]), np.array([1., .5])
    results["E16-01"] = {
        "linear": np.convolve(x, h).tolist(),
        "fft_length_2": np.fft.irfft(np.fft.rfft(x, 2) * np.fft.rfft(h, 2), 2).tolist(),
        "fft_length_3": np.fft.irfft(np.fft.rfft(x, 3) * np.fft.rfft(h, 3), 3).tolist(),
    }
    spectra = np.array([[1, 1], [1j, -1j]], dtype=complex)[:, None, :]
    moment = spatial_covariance(spectra)[0]
    covariance = spatial_covariance(spectra, demean=True)[0]
    results["E16-02"] = {
        "second_moment_real": moment.real.tolist(),
        "second_moment_imag": moment.imag.tolist(),
        "centered_covariance_real": covariance.real.tolist(),
        "centered_covariance_imag": covariance.imag.tolist(),
    }
    a, b = np.array([[1., 1.], [2., 2.]]), np.array([2., 4.])
    solution, _, rank, singular_values = np.linalg.lstsq(a, b, rcond=None)
    results["E16-03"] = {
        "solution": solution.tolist(), "rank": int(rank),
        "singular_values": singular_values.tolist(),
        "residual_norm": float(np.linalg.norm(a @ solution - b)),
        "numpy_version": np.__version__, "input_dtype": str(a.dtype),
        "requested_rcond": None,
        "effective_rcond": float(np.finfo(a.dtype).eps * max(a.shape)),
        "singular_value_cutoff": float(np.finfo(a.dtype).eps * max(a.shape)
                                       * singular_values[0]),
    }
    noise_covariance = np.diag([4., 1.])
    whitening = np.diag([.5, 1.])
    steering = np.ones(2)
    whitened_covariance = whitening @ noise_covariance @ whitening.conj().T
    cross_spectrum = (2 + 0j) * (1 + 0j).conjugate()
    results["E16-04"] = {
        "noise_covariance": noise_covariance.tolist(),
        "whitening_matrix": whitening.tolist(),
        "whitened_covariance": whitened_covariance.tolist(),
        "whitened_steering": (whitening @ steering).tolist(),
        "raw_eigenvalues": np.linalg.eigvalsh(noise_covariance).tolist(),
        "whitened_eigenvalues": np.linalg.eigvalsh(whitened_covariance).tolist(),
        "one_nonzero_cross_spectrum_phat": float((cross_spectrum / abs(cross_spectrum)).real),
        "theoretical_noise_cross_spectrum": 0.,
    }
    first, second = np.array([0., .4, -.4, 0.]), np.array([0., .2, -.2, 0.])
    common_gain = .8 / max(np.max(np.abs(first)), np.max(np.abs(second)))
    results["E17-01"] = {
        "common_gain": float(common_gain),
        "common_peaks": [float(np.max(np.abs(v * common_gain))) for v in (first, second)],
        "amplitude_difference_db": float(20 * np.log10(2.)),
        "separately_normalized_difference": float(np.max(np.abs(
            first / np.max(np.abs(first)) - second / np.max(np.abs(second))))),
    }
    return results


CHAPTER_EXERCISES = {
    "E10-01": ("帧长、帧移与算法延迟累加预算", "Frame Length, Hop & Algorithmic Latency Budget", None),
    "E10-02": ("环形缓冲块消耗与半开采样区间", "Ring-Buffer Block Consumption & Half-Open Ranges", None),
    "E10-03": ("实时因子（RTF）严格按帧移时长口径", "RTF Strictly Divided by Hop Duration", None),
    "E10-04": ("定点 Q15 量化动态范围与削波阈值", "Fixed-Point Q15 Dynamic Range & Clipping", None),
    "E10-05": ("多麦同步采样率漂移（SRO）累积样点", "Multi-Mic SRO Cumulative Sample Drift", None),
    "E10-06": ("通道失效检测与子阵降维自由度", "Channel Failure Detection & Subarray DOF", None),
    "E10-07": ("STFT 重叠相加重建边界条件", "STFT Overlap-Add Reconstruction Boundary", None),
    "E10-08": ("流式滤波状态延续与零填充伪影", "Streaming State Carryover vs Zero-Pad Artifact", None),
    "E10-09": ("低延迟最小相位 vs 线性相位群延迟", "Minimum-Phase vs Linear-Phase Group Delay", None),
    "E10-10": ("多核音频管线内存带宽与缓存行预算", "Multi-Core Audio Pipeline Memory Bandwidth", None),
    "E10-11": ("端到端回环时延与缓冲抖动裕度", "End-to-End Loopback Latency & Jitter Margin", None),
    "E10-12": ("溢出保护、非有限值拒识与安全回退", "Overflow Protection & Non-Finite Rejection", None),
    "E10-14": ("串行算力、在途内存与周期调度能耗预算", "Serial Compute, In-Flight Memory & Energy Budget", coupled_resource_budget),
    "E11-01": ("多指标加权选型与硬约束淘汰门槛", "Multi-Metric Weighted Selection & Hard Gates", None),
    "E11-02": ("百分点下降 vs 相对错误率下降口径", "Percentage-Point vs Relative Error Reduction", None),
    "E11-03": ("场景加权均分与最差子场景兜底检查", "Scenario-Weighted Mean vs Worst-Case Gate", None),
    "E11-04": ("样本量与置信区间宽度估算", "Sample Size & Confidence Interval Width", None),
    "E11-05": ("前端增益/时延对齐前后评分差异", "Score Shift Before/After Gain & Delay Alignment", None),
    "E11-06": ("成本—算力—延迟帕累托前沿筛选", "Cost-Compute-Latency Pareto Screening", None),
    "E11-07": ("端到端验收门禁失败项分母核算", "End-to-End Acceptance Failure Denominator", None),
    "E16-01": ("厄米矩阵特征值实性与正交性校验", "Hermitian Eigenvalue Reality & Orthogonality", None),
    "E16-02": ("分块矩阵求逆与 Schur 补核验", "Block Matrix Inversion & Schur Complement", None),
    "E16-03": ("复导数 Wirtinger 梯度与共轭约定", "Complex Wirtinger Gradient & Conjugate Rule", None),
    "E16-04": ("对角加载条件数改善与偏置权衡", "Diagonal Loading Conditioning vs Bias", None),
    "E17-01": ("同组共享安全导出增益 vs 逐文件峰值归一", "Shared Safe Export Gain vs Per-File Peak Norm", None),
}


def main(argv: list[str] | None = None) -> int:
    from codes.chapters.ch00.cli_summary import run_chapter_cli
    return run_chapter_cli(
        "跨章工程与附录练习（第 10～11 章及附录）",
        CHAPTER_EXERCISES,
        run_exercises,
        argv,
        chapter_label_en="Cross-Chapter Engineering & Appendix Exercises (Ch 10-11 & Appendices)",
    )


if __name__ == "__main__":
    raise SystemExit(main())
