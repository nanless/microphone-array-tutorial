"""Zero-setup two-microphone GCC-PHAT localization and Delay-and-Sum (DSB) demo.

Pure NumPy implementation matching chapters/00a_quickstart.md:
- 2 omnidirectional microphones along the x-axis (default spacing d = 4.0 cm)
- Plane-wave arrival from angle theta (default +30.0 deg from broadside +y toward +x)
- Broadband zero-mean target source + independent Gaussian white noise per channel
- Step 1: FFT GCC-PHAT with 16x spectral zero-padding to estimate TDOA and azimuth
- Step 2: Delay-and-Sum beamforming (fractional-sample alignment) to verify ~+3.01 dB SNR gain

Never accesses network and never writes files unless --save-dir is explicitly provided.

Usage (from repository root):
    .venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
    .venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --angle 30 --spacing-cm 4 --snr-db 6
    .venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
    .venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --json
    .venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --save-dir /tmp/two_mic_demo
"""
from __future__ import annotations

if __name__ == "__main__" and not __package__:
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import argparse
import json
import math
from pathlib import Path
import sys
import unicodedata
import wave
import numpy as np

from codes.chapters.ch00.io_contracts import validate_parent_chain

DEFAULT_FS = 16000
DEFAULT_DURATION_S = 2.0
DEFAULT_SOUND_SPEED = 343.0
DEFAULT_UPSAMPLE = 16
DEFAULT_SEED = 2026
THEORETICAL_TWO_MIC_DSB_GAIN_DB = 10.0 * math.log10(2.0)


def _display_width(text: str) -> int:
    width = 0
    for ch in text:
        width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def _pad_right(text: str, width: int) -> str:
    return text + (" " * max(0, width - _display_width(text)))


def _pad_left(text: str, width: int) -> str:
    return (" " * max(0, width - _display_width(text))) + text


def _require_real_finite(name: str, value: float) -> float:
    if isinstance(value, (bool, complex, np.complexfloating)):
        raise ValueError(f"{name} must be a finite real number, got {value!r}")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return out


def fractional_delay(x: np.ndarray, tau_s: float, fs: int = DEFAULT_FS) -> np.ndarray:
    """Apply a periodic fractional-sample time delay tau_s (seconds) in the frequency domain."""
    arr = np.asarray(x, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0:
        raise ValueError("input signal must be a non-empty 1-D real array")
    m = arr.size
    freqs = np.fft.rfftfreq(m, 1.0 / float(fs))
    ph = np.exp(-2j * np.pi * freqs * float(tau_s))
    if m % 2 == 0:
        ph[-1] = ph[-1].real
    return np.fft.irfft(np.fft.rfft(arr) * ph, n=m)


def _write_pcm16_wav(path: Path, signal: np.ndarray, fs: int) -> None:
    clipped = np.clip(signal, -1.0, 1.0)
    pcm = np.round(clipped * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(int(fs))
        wf.writeframes(pcm.tobytes())


def run_two_mic_demo(
    *,
    angle_deg: float = 30.0,
    spacing_cm: float = 4.0,
    snr_db: float = 6.0,
    fs: int = DEFAULT_FS,
    duration_s: float = DEFAULT_DURATION_S,
    sound_speed_m_s: float = DEFAULT_SOUND_SPEED,
    upsample: int = DEFAULT_UPSAMPLE,
    seed: int = DEFAULT_SEED,
    save_dir: str | Path | None = None,
) -> dict:
    """Run the two-mic GCC-PHAT + DSB experiment and return finite scalar metrics."""
    angle = _require_real_finite("angle_deg", angle_deg)
    if not (-90.0 <= angle <= 90.0):
        raise ValueError(f"angle_deg must be within [-90, 90], got {angle}")

    spacing = _require_real_finite("spacing_cm", spacing_cm)
    if spacing <= 0.0:
        raise ValueError(f"spacing_cm must be > 0, got {spacing}")

    snr_target = _require_real_finite("snr_db", snr_db)
    c = _require_real_finite("sound_speed_m_s", sound_speed_m_s)
    if c <= 0.0:
        raise ValueError(f"sound_speed_m_s must be > 0, got {c}")

    dur = _require_real_finite("duration_s", duration_s)
    if dur <= 0.0:
        raise ValueError(f"duration_s must be > 0, got {dur}")

    if int(fs) <= 0 or int(upsample) < 1:
        raise ValueError("fs must be > 0 and upsample must be >= 1")

    fs = int(fs)
    up = int(upsample)
    n = int(round(fs * dur))
    if n < 64:
        raise ValueError("signal length must be at least 64 samples")

    d_m = spacing / 100.0
    rng = np.random.default_rng(int(seed))

    # Broadband zero-mean target signal with zero DC and Nyquist bins
    spectrum = np.fft.rfft(rng.standard_normal(n))
    spectrum[0] = 0.0
    if n % 2 == 0:
        spectrum[-1] = 0.0
    s = np.fft.irfft(spectrum, n=n)
    s /= np.std(s)

    noise_std = 10.0 ** (-snr_target / 20.0)
    v1 = noise_std * rng.standard_normal(n)
    v2 = noise_std * rng.standard_normal(n)

    # Positive angle means wave hits Mic 2 first and arrives at Mic 1 later by tau_12 > 0
    tau_true_s = d_m * math.sin(math.radians(angle)) / c
    s1 = fractional_delay(s, tau_true_s, fs)
    s2 = s
    x1 = s1 + v1
    x2 = s2 + v2

    # Step 1: FFT GCC-PHAT with upsampled inverse transform
    n_fft = 2 * n
    cross_spec = np.fft.rfft(x1, n_fft) * np.fft.rfft(x2, n_fft).conj()
    phat = cross_spec / (np.abs(cross_spec) + 1e-12)
    if up > 1:
        phat[-1] *= 0.5
    cc = up * np.fft.irfft(phat, n_fft * up)

    max_lag_grid = int(math.floor((d_m / c) * fs * up))
    lags = np.arange(-max_lag_grid, max_lag_grid + 1)
    peak_idx = int(np.argmax(cc[lags]))
    tau_est_s = float(lags[peak_idx]) / float(fs * up)
    sin_est = float(np.clip(c * tau_est_s / d_m, -1.0, 1.0))
    angle_est_deg = math.degrees(math.asin(sin_est))

    # Step 2: Delay-and-Sum beamforming using estimated TDOA
    correction_s = -tau_est_s
    y_sig = 0.5 * (fractional_delay(s1, correction_s, fs) + s2)
    y_noi = 0.5 * (fractional_delay(v1, correction_s, fs) + v2)
    y_out = y_sig + y_noi

    sig_in_power = float(np.mean(s2 ** 2))
    noi_in_power = float(0.5 * (np.mean(v1 ** 2) + np.mean(v2 ** 2)))
    sig_out_power = float(np.mean(y_sig ** 2))
    noi_out_power = float(np.mean(y_noi ** 2))

    snr_in_db = 10.0 * math.log10(sig_in_power / noi_in_power)
    snr_out_db = 10.0 * math.log10(sig_out_power / noi_out_power)
    snr_gain_db = snr_out_db - snr_in_db
    target_retention_ratio = sig_out_power / sig_in_power
    target_power_change_db = 10.0 * math.log10(target_retention_ratio)

    tau_grid_step_us = 1e6 / float(fs * up)
    endfire_tau_us = (d_m / c) * 1e6

    saved_files: dict[str, str] | None = None
    export_gain: float | None = None
    if save_dir is not None:
        out_dir = validate_parent_chain(Path(save_dir))
        out_dir.mkdir(parents=True, exist_ok=True)
        peak = float(max(np.max(np.abs(x1)), np.max(np.abs(y_out)), 1e-12))
        export_gain = 0.89 / peak
        mic1_path = out_dir / "mic1_noisy.wav"
        dsb_path = out_dir / "dsb_aligned.wav"
        validate_parent_chain(mic1_path)
        validate_parent_chain(dsb_path)
        _write_pcm16_wav(mic1_path, x1 * export_gain, fs)
        _write_pcm16_wav(dsb_path, y_out * export_gain, fs)
        saved_files = {
            "mic1_noisy_wav": str(mic1_path),
            "dsb_aligned_wav": str(dsb_path),
        }

    result: dict = {
        "schema_version": 1,
        "experiment": "quickstart_two_mic_gcc_phat_dsb",
        "parameters": {
            "angle_deg": angle,
            "spacing_cm": spacing,
            "snr_target_db": snr_target,
            "sample_rate_hz": fs,
            "duration_s": dur,
            "num_samples": n,
            "sound_speed_m_s": c,
            "upsample_factor": up,
            "tau_grid_step_us": round(tau_grid_step_us, 4),
            "endfire_tau_us": round(endfire_tau_us, 4),
            "seed": int(seed),
        },
        "metrics": {
            "angle_true_deg": round(angle, 4),
            "angle_est_deg": round(angle_est_deg, 4),
            "angle_error_deg": round(angle_est_deg - angle, 4),
            "tau_true_us": round(tau_true_s * 1e6, 4),
            "tau_est_us": round(tau_est_s * 1e6, 4),
            "tau_error_us": round((tau_est_s - tau_true_s) * 1e6, 4),
            "snr_in_db": round(snr_in_db, 4),
            "snr_out_db": round(snr_out_db, 4),
            "snr_gain_db": round(snr_gain_db, 4),
            "theoretical_dsb_gain_db": round(THEORETICAL_TWO_MIC_DSB_GAIN_DB, 4),
            "target_power_change_db": round(target_power_change_db, 5),
            "target_power_retention_pct": round(target_retention_ratio * 100.0, 4),
        },
    }
    if saved_files is not None:
        result["saved_audio"] = {
            **saved_files,
            "shared_export_gain": round(float(export_gain), 6),
        }
    return result


def _render_box_table(headers: list[str], rows: list[list[str]], align_right: set[int]) -> str:
    widths = [_display_width(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], _display_width(cell))

    def _fmt_row(cells: list[str]) -> str:
        parts = []
        for idx, cell in enumerate(cells):
            if idx in align_right:
                parts.append(_pad_left(cell, widths[idx]))
            else:
                parts.append(_pad_right(cell, widths[idx]))
        return "| " + " | ".join(parts) + " |"

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    lines = [sep, _fmt_row(headers), sep]
    for row in rows:
        lines.append(_fmt_row(row))
    lines.append(sep)
    return "\n".join(lines)


def format_report(result: dict, *, english: bool = False) -> str:
    """Format a beginner-friendly bilingual terminal table and one-line physical takeaway."""
    p = result["parameters"]
    m = result["metrics"]
    near_endfire = abs(p["angle_deg"]) >= 75.0

    if english:
        title = "Two-Mic Array Quickstart: GCC-PHAT Localization + Delay-and-Sum (DSB)"
        subtitle = (
            f"Array: 2 mics, d = {p['spacing_cm']:.1f} cm | "
            f"fs = {p['sample_rate_hz']} Hz | c = {p['sound_speed_m_s']:.1f} m/s | "
            f"Target angle = {p['angle_deg']:+.1f} deg | Input SNR ~ {p['snr_target_db']:.1f} dB"
        )
        headers = ["Metric", "Ground Truth / Input", "Measured Output", "Delta / Note"]
        rows = [
            [
                "Azimuth Angle",
                f"{m['angle_true_deg']:+.2f} deg",
                f"{m['angle_est_deg']:+.2f} deg",
                f"err {m['angle_error_deg']:+.2f} deg",
            ],
            [
                "Arrival Time Diff (TDOA)",
                f"{m['tau_true_us']:+.2f} us",
                f"{m['tau_est_us']:+.2f} us",
                f"err {m['tau_error_us']:+.2f} us (grid {p['tau_grid_step_us']:.2f} us)",
            ],
            [
                "Signal-to-Noise Ratio (SNR)",
                f"{m['snr_in_db']:+.2f} dB (1 mic)",
                f"{m['snr_out_db']:+.2f} dB (2-mic DSB)",
                f"gain {m['snr_gain_db']:+.2f} dB (limit +{m['theoretical_dsb_gain_db']:.2f} dB)",
            ],
            [
                "Target Signal Retention",
                "100.00% (0.000 dB)",
                f"{m['target_power_retention_pct']:.2f}% ({m['target_power_change_db']:+.4f} dB)",
                "aligned target preserved",
            ],
        ]
        if near_endfire:
            conclusion = (
                "Physical takeaway: Near endfire (|theta| >= 75 deg), discrete TDOA grid steps "
                "stretch into larger angle errors via arcsin, yet aligning the two mics still "
                f"delivers {m['snr_gain_db']:+.2f} dB SNR gain by halving uncorrelated noise power."
            )
        else:
            conclusion = (
                f"Physical takeaway: GCC-PHAT locates the source at {m['angle_est_deg']:+.1f} deg "
                f"({m['tau_est_us']:+.2f} us); aligning and averaging both mics preserves the target "
                f"while halving uncorrelated noise power, yielding {m['snr_gain_db']:+.2f} dB net SNR gain "
                f"(theoretical 2-mic limit: +{m['theoretical_dsb_gain_db']:.2f} dB)."
            )
        saved_label = "Saved WAV files (shared peak-safe gain)"
        hint = "Tip: pass --json for strict machine-readable output, or --save-dir <dir> to export WAVs."
    else:
        title = "两麦阵列 15 分钟入门实验：GCC-PHAT 声源定位 + 延迟求和（DSB）降噪"
        subtitle = (
            f"阵列配置：2 麦间距 d = {p['spacing_cm']:.1f} cm ｜ "
            f"采样率 fs = {p['sample_rate_hz']} Hz ｜ 声速 c = {p['sound_speed_m_s']:.1f} m/s ｜ "
            f"来波角度 {p['angle_deg']:+.1f}° ｜ 设定单麦 SNR {p['snr_target_db']:.1f} dB"
        )
        headers = ["观测指标", "理论值 / 单麦输入", "两麦实测输出", "偏差 / 净收益"]
        rows = [
            [
                "声源方向角 (DOA)",
                f"{m['angle_true_deg']:+.2f}°",
                f"{m['angle_est_deg']:+.2f}°",
                f"误差 {m['angle_error_deg']:+.2f}°",
            ],
            [
                "到达时间差 (TDOA)",
                f"{m['tau_true_us']:+.2f} μs",
                f"{m['tau_est_us']:+.2f} μs",
                f"误差 {m['tau_error_us']:+.2f} μs（格距 {p['tau_grid_step_us']:.2f} μs）",
            ],
            [
                "信噪比 (SNR)",
                f"{m['snr_in_db']:+.2f} dB（单麦）",
                f"{m['snr_out_db']:+.2f} dB（双麦对齐）",
                f"净增益 {m['snr_gain_db']:+.2f} dB（理论 +{m['theoretical_dsb_gain_db']:.2f} dB）",
            ],
            [
                "目标分量保留度",
                "100.00%（0.000 dB）",
                f"{m['target_power_retention_pct']:.2f}%（{m['target_power_change_db']:+.4f} dB）",
                "目标同相叠加几乎无损",
            ],
        ]
        if near_endfire:
            conclusion = (
                f"一句话物理结论：接近端射方向（|θ| >= 75°）时，离散时差格距经反正弦会放大角度误差，"
                f"但按估计时差对齐相加仍使独立白噪声功率减半，实测获得 {m['snr_gain_db']:+.2f} dB 净 SNR 增益。"
            )
        else:
            conclusion = (
                f"一句话物理结论：两麦先用 GCC-PHAT 从时差锁定 {m['angle_est_deg']:+.1f}° 方向"
                f"（{m['tau_est_us']:+.2f} μs），再对齐取平均保住目标并把独立噪声功率压成一半，"
                f"实测 SNR 净增 {m['snr_gain_db']:+.2f} dB（贴近两麦 +{m['theoretical_dsb_gain_db']:.2f} dB 理论极限）。"
            )
        saved_label = "已保存对比试听 WAV（两段共用同一安全增益，响度可直接对比）"
        hint = "提示：可加 --angle / --spacing-cm / --snr-db 自由试参，加 --save-dir <目录> 导出音频，或加 --json 获取机器数据。"

    table = _render_box_table(headers, rows, align_right={1, 2})
    parts = [title, subtitle, "", table, "", conclusion]
    if "saved_audio" in result:
        sa = result["saved_audio"]
        parts.append(f"{saved_label}:")
        parts.append(f"  - Mic 1 (noisy): {sa['mic1_noisy_wav']}")
        parts.append(f"  - DSB (aligned): {sa['dsb_aligned_wav']}")
        parts.append(f"  - Shared gain  : {sa['shared_export_gain']:.6f}")
    parts.append(hint)
    return "\n".join(parts)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-setup two-microphone GCC-PHAT localization and DSB denoising demo."
    )
    parser.add_argument(
        "--angle",
        type=float,
        default=30.0,
        help="True plane-wave arrival angle in degrees within [-90, 90] (default: 30.0).",
    )
    parser.add_argument(
        "--spacing-cm",
        type=float,
        default=4.0,
        help="Two-microphone spacing in centimeters (default: 4.0).",
    )
    parser.add_argument(
        "--snr-db",
        type=float,
        default=6.0,
        help="Target single-microphone input SNR in dB (default: 6.0).",
    )
    parser.add_argument(
        "--save-dir",
        type=str,
        default=None,
        help="Optional directory to save mic1_noisy.wav and dsb_aligned.wav (disabled by default).",
    )
    parser.add_argument(
        "--en",
        action="store_true",
        help="Print the human-readable summary table in English.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit strict finite UTF-8 JSON output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run_two_mic_demo(
            angle_deg=args.angle,
            spacing_cm=args.spacing_cm,
            snr_db=args.snr_db,
            save_dir=args.save_dir,
        )
    except ValueError as exc:
        print(f"quickstart_two_mic error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        print(format_report(result, english=args.en))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
