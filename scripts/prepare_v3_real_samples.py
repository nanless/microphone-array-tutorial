#!/usr/bin/env python3
"""Curate and verify v3.0 offline real-audio bundles for interactive labs and micro_toys.

Builds two compact, self-contained 16 kHz PCM16 WAV packs strictly from verified
physical recordings and official academic paper demos cached under
``/tmp/masp_real_audio_cache_v3/{datasets,paper_demos}/``:

1. ``assets/readme/lab/real_audio/`` (total <= 10 MiB, 27 WAVs + MANIFEST.json + NOTICE.txt)
   Shared across all 7 interactive browser labs (``array``, ``doa``, ``aec``,
   ``wpe``, ``separation``, ``tracking``, ``pipeline``).
2. ``micro_toys/real_samples/`` (total <= 3 MiB, 8 WAVs + MANIFEST.json + NOTICE.txt)
   Directly discovered by the 18 standalone NumPy micro-toys under ``--mode real``
   or ``--real-wav``.

Zero synthetic speech and zero pure sine waves are permitted. Every exported WAV
passes non-pure-tone spectral-spread assertions, finite/RMS/headroom checks, and
SHA-256 verification.

Usage (from repository root):
    .venv/bin/python scripts/prepare_v3_real_samples.py
    .venv/bin/python scripts/prepare_v3_real_samples.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any
import wave

import numpy as np
import soundfile as sf

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache_v3")
LAB_OUT_DIR = REPO_ROOT / "assets" / "readme" / "lab" / "real_audio"
TOY_OUT_DIR = REPO_ROOT / "micro_toys" / "real_samples"

TARGET_SR = 16000
LAB_BUDGET_BYTES = 10 * 1024 * 1024  # 10 MiB
TOY_BUDGET_BYTES = 3 * 1024 * 1024   # 3 MiB

MIN_RMS_LINEAR = 0.004       # ~ -48 dBFS
MIN_CH_RMS_LINEAR = 0.001    # ~ -60 dBFS per channel
MIN_PEAK_LINEAR = 0.025
MAX_TOP3_BIN_RATIO = 0.70    # Pure sine is > 0.95; real speech/room audio is well below 0.70
MAX_SHARED_GAIN = 40.0       # +32.04 dB ceiling to lift quiet 24-bit-headroom recordings safely

KNOWN_LAB_IDS = ("array", "doa", "aec", "wpe", "separation", "tracking", "pipeline")
EXPECTED_LAB_WAVS = frozenset({
    "locata_t1_4ch.wav",
    "locata_t2_4ch.wav",
    "locata_t3_moving_4ch.wav",
    "locata_t4_crossing_4ch.wav",
    "locata_t5_robot_4ch.wav",
    "realman_static_4ch.wav",
    "starss23_foa_4ch.wav",
    "demand_omeeting_4ch.wav",
    "demand_tcar_4ch.wav",
    "aec_dt_lpb.wav",
    "aec_dt_mic.wav",
    "aec_stfe_lpb.wav",
    "aec_stfe_mic.wav",
    "nkf_aec_lpb.wav",
    "nkf_aec_mic.wav",
    "nkf_aec_out.wav",
    "wpe_reverb_real.wav",
    "wpe_storm_out.wav",
    "wpe_clean_ref.wav",
    "wpe_slr28_4ch.wav",
    "sep_mix_real.wav",
    "sep_iva_s1.wav",
    "sep_iva_s2.wav",
    "sep_arraydps_s1.wav",
    "sep_arraydps_s2.wav",
    "libriwasn_3phones_3ch.wav",
    "vibravox_air_bone_2ch.wav",
})
EXTERNAL_AUDIO_URL_RE = re.compile(
    r"""(?:https?:|)//[^\s'"`<>)]+\.(?:wav|flac|mp3|ogg|opus|m4a|aac|webm)(?:[?#][^\s'"`<>)]*)?""",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Strict I/O & cryptographic helpers
# ---------------------------------------------------------------------------
def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _strict_load_json(path: Path) -> Any:
    def _reject_dup(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for k, v in pairs:
            if k in out:
                raise ValueError(f"Duplicate JSON key {k!r} in {path}")
            out[k] = v
        return out

    def _finite_float(s: str) -> float:
        val = float(s)
        if not math.isfinite(val):
            raise ValueError(f"Non-finite float {s!r} in {path}")
        return val

    def _reject_const(s: str) -> Any:
        raise ValueError(f"Non-finite JSON constant {s!r} in {path}")

    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=_reject_dup,
        parse_float=_finite_float,
        parse_constant=_reject_const,
    )


def _atomic_write_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    try:
        tmp.write_bytes(payload)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def _atomic_write_text(path: Path, text: str) -> None:
    _atomic_write_bytes(path, text.encode("utf-8"))


def _write_pcm16_wav(path: Path, audio: np.ndarray, sr: int = TARGET_SR) -> None:
    """Write canonical 44-byte-header RIFF/WAVE PCM16 file atomically."""
    arr = np.asarray(audio, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[:, None]
    if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[1] == 0:
        raise ValueError(f"Invalid audio shape for {path.name}: {arr.shape}")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"Non-finite samples in {path.name}")

    clipped = np.clip(arr, -1.0, 32767.0 / 32768.0)
    pcm = np.rint(clipped * 32768.0).astype(np.int32)
    pcm = np.clip(pcm, -32768, 32767).astype("<i2")

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.tmp.{os.getpid()}")
    try:
        with wave.open(str(tmp), "wb") as wf:
            wf.setnchannels(int(arr.shape[1]))
            wf.setsampwidth(2)
            wf.setframerate(int(sr))
            wf.writeframes(pcm.tobytes(order="C"))
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink(missing_ok=True)


def _read_pcm16_wav(path: Path) -> tuple[int, int, int, np.ndarray]:
    """Read PCM16 WAV using stdlib wave; returns (sr, n_ch, n_frames, float64[N, C])."""
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        n_ch = wf.getnchannels()
        sw = wf.getsampwidth()
        n_frames = wf.getnframes()
        comp = wf.getcomptype()
        raw = wf.readframes(n_frames)
    if comp != "NONE" or sw != 2:
        raise ValueError(f"{path.name}: expected uncompressed PCM16 (sw=2), got comp={comp}, sw={sw}")
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if data.size != n_frames * n_ch:
        raise ValueError(f"{path.name}: frame count mismatch ({data.size} vs {n_frames * n_ch})")
    return int(sr), int(n_ch), int(n_frames), data.reshape(n_frames, n_ch)


# ---------------------------------------------------------------------------
# Pure-NumPy zero-phase bandlimited resampling, window selection, & metrics
# ---------------------------------------------------------------------------
def _resample_zero_phase(x_2d: np.ndarray, src_sr: int, dst_sr: int, dst_frames: int) -> np.ndarray:
    """Zero-phase FFT bandlimited resampling preserving inter-channel phase exactly."""
    arr = np.asarray(x_2d, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[:, None]
    n_in, n_ch = arr.shape
    if src_sr == dst_sr and n_in == dst_frames:
        return arr.copy()
    if src_sr == dst_sr:
        if n_in >= dst_frames:
            return arr[:dst_frames].copy()
        out = np.zeros((dst_frames, n_ch), dtype=np.float64)
        out[:n_in] = arr
        return out

    # Subtract tiny DC offset before FFT to suppress edge jump
    dc = np.mean(arr, axis=0, keepdims=True)
    work = arr - dc

    n_spec_in = n_in // 2 + 1
    n_spec_out = dst_frames // 2 + 1
    spec_in = np.fft.rfft(work, axis=0)
    spec_out = np.zeros((n_spec_out, n_ch), dtype=np.complex128)

    k_copy = min(n_spec_in, n_spec_out)
    spec_out[:k_copy] = spec_in[:k_copy]

    # Smooth raised-cosine anti-aliasing taper near output Nyquist (0.94..1.00 * fn_out)
    if dst_sr < src_sr and k_copy > 16:
        k_start = int(round(0.94 * (k_copy - 1)))
        k_end = k_copy - 1
        if k_end > k_start:
            u = np.linspace(0.0, 1.0, k_end - k_start + 1)
            taper = 0.5 * (1.0 + np.cos(np.pi * u))
            spec_out[k_start:k_copy] *= taper[:, None]
        if dst_frames % 2 == 0:
            spec_out[-1] = np.real(spec_out[-1])

    out = np.fft.irfft(spec_out, n=dst_frames, axis=0) * (float(dst_frames) / float(n_in))
    return out


def _extract_resampled_window(
    arr_2d: np.ndarray,
    src_sr: int,
    start_s: float,
    dur_s: float,
    dst_sr: int = TARGET_SR,
) -> np.ndarray:
    """Extract [start_s, start_s + dur_s] and resample with real-audio edge padding."""
    n_total, n_ch = arr_2d.shape
    dst_frames = int(round(dur_s * dst_sr))
    if src_sr == dst_sr:
        i0 = int(round(start_s * src_sr))
        i0 = max(0, min(i0, max(0, n_total - dst_frames)))
        seg = arr_2d[i0 : i0 + dst_frames].copy()
        if seg.shape[0] < dst_frames:
            padded = np.zeros((dst_frames, n_ch), dtype=np.float64)
            padded[: seg.shape[0]] = seg
            seg = padded
        seg -= np.mean(seg, axis=0, keepdims=True)
        return seg

    # Guard pad of up to 0.25 s on each side to eliminate periodic FFT edge ringing
    pad_s = 0.25
    req_start_in = int(round(start_s * src_sr))
    req_len_in = int(round(dur_s * src_sr))
    req_end_in = min(n_total, req_start_in + req_len_in)
    req_start_in = max(0, req_end_in - req_len_in)

    pad_left_in = min(req_start_in, int(round(pad_s * src_sr)))
    pad_right_in = min(n_total - req_end_in, int(round(pad_s * src_sr)))
    ext_seg = arr_2d[req_start_in - pad_left_in : req_end_in + pad_right_in]

    ext_dst_frames = int(round(ext_seg.shape[0] * dst_sr / float(src_sr)))
    ext_res = _resample_zero_phase(ext_seg, src_sr, dst_sr, ext_dst_frames)

    crop_left = int(round(pad_left_in * dst_sr / float(src_sr)))
    crop_left = max(0, min(crop_left, max(0, ext_res.shape[0] - dst_frames)))
    seg = ext_res[crop_left : crop_left + dst_frames].copy()
    if seg.shape[0] < dst_frames:
        padded = np.zeros((dst_frames, n_ch), dtype=np.float64)
        padded[: seg.shape[0]] = seg
        seg = padded
    seg -= np.mean(seg, axis=0, keepdims=True)
    return seg


def _find_active_window_start(
    arrays: list[np.ndarray],
    sr: int,
    dur_s: float,
    *,
    joint_geom: bool = True,
    step_s: float = 0.25,
) -> float:
    """Find the most active time window [start_s, start_s + dur_s] shared across tracks."""
    min_n = min(a.shape[0] for a in arrays)
    win = min(min_n, int(round(dur_s * sr)))
    if min_n <= win:
        return 0.0
    step = max(1, int(round(step_s * sr)))
    best_i = 0
    best_score = -1.0
    for i in range(0, min_n - win + 1, step):
        rms_vals = [float(np.sqrt(np.mean(a[i : i + win] ** 2))) for a in arrays]
        if joint_geom and len(rms_vals) > 1:
            score = float(np.prod([max(r, 1e-12) for r in rms_vals]) ** (1.0 / len(rms_vals)))
        else:
            score = float(sum(rms_vals))
        if score > best_score:
            best_score = score
            best_i = i
    return round(best_i / float(sr), 4)


def _compute_shared_group_gain(arrays: list[np.ndarray]) -> float:
    """Compute one scalar gain shared across all channels/tracks in a physical group."""
    peak = max(float(np.max(np.abs(a))) for a in arrays)
    if peak <= 1e-12:
        raise ValueError("Encountered silent audio group (peak <= 1e-12)")
    if peak < 0.70:
        return min(0.85 / peak, MAX_SHARED_GAIN)
    if peak > 0.92:
        return 0.88 / peak
    return 1.0


def _convolve_1d_fft(sig: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n_out = len(sig) + len(ir) - 1
    n_fft = 1 << (n_out - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(sig, n=n_fft) * np.fft.rfft(ir, n=n_fft), n=n_fft)
    return y[:n_out]


def _analyze_audio_authenticity(arr_2d: np.ndarray, sr: int) -> dict[str, Any]:
    """Compute RMS, peak, per-channel energy, and non-pure-tone spectral spread metrics."""
    if not np.all(np.isfinite(arr_2d)):
        raise ValueError("Non-finite sample values detected")
    n_frames, n_ch = arr_2d.shape
    rms = float(np.sqrt(np.mean(arr_2d ** 2)))
    peak = float(np.max(np.abs(arr_2d)))
    ch_rms = [float(np.sqrt(np.mean(arr_2d[:, c] ** 2))) for c in range(n_ch)]

    # Evaluate spectral concentration on channel 0 (and verify worst-case across channels)
    worst_top3 = 0.0
    for c in range(n_ch):
        x = arr_2d[:, c] - float(np.mean(arr_2d[:, c]))
        win = np.hanning(len(x))
        power = np.abs(np.fft.rfft(x * win)) ** 2
        freqs = np.fft.rfftfreq(len(x), 1.0 / sr)
        band = power[freqs >= 20.0]
        total_p = float(np.sum(band))
        if total_p <= 1e-18:
            top3 = 1.0
        else:
            top3 = float(np.sum(np.sort(band)[-3:]) / total_p)
        if top3 > worst_top3:
            worst_top3 = top3

    non_pure_tone = worst_top3 < MAX_TOP3_BIN_RATIO
    return {
        "sample_rate": int(sr),
        "num_channels": int(n_ch),
        "num_frames": int(n_frames),
        "duration_sec": round(n_frames / float(sr), 4),
        "rms_linear": round(rms, 6),
        "rms_dbfs": round(20.0 * math.log10(max(rms, 1e-12)), 2),
        "peak_linear": round(peak, 6),
        "peak_dbfs": round(20.0 * math.log10(max(peak, 1e-12)), 2),
        "min_channel_rms_linear": round(min(ch_rms), 6),
        "top3_fft_bin_power_ratio": round(worst_top3, 4),
        "non_pure_tone": bool(non_pure_tone),
    }


def _assert_audio_metrics(label: str, metrics: dict[str, Any], expected_ch: int) -> None:
    if metrics["sample_rate"] != TARGET_SR:
        raise AssertionError(f"{label}: sample_rate={metrics['sample_rate']} != {TARGET_SR}")
    if metrics["num_channels"] != expected_ch:
        raise AssertionError(f"{label}: num_channels={metrics['num_channels']} != {expected_ch}")
    if metrics["rms_linear"] < MIN_RMS_LINEAR:
        raise AssertionError(f"{label}: RMS too low ({metrics['rms_linear']} < {MIN_RMS_LINEAR})")
    if metrics["min_channel_rms_linear"] < MIN_CH_RMS_LINEAR:
        raise AssertionError(
            f"{label}: quiet/dead channel detected ({metrics['min_channel_rms_linear']} < {MIN_CH_RMS_LINEAR})"
        )
    if metrics["peak_linear"] < MIN_PEAK_LINEAR or metrics["peak_linear"] > 1.0001:
        raise AssertionError(f"{label}: peak out of bounds ({metrics['peak_linear']})")
    if not metrics["non_pure_tone"]:
        raise AssertionError(
            f"{label}: failed non-pure-tone assertion (top3_ratio={metrics['top3_fft_bin_power_ratio']})"
        )


def _read_source_2d(path: Path) -> tuple[np.ndarray, int]:
    if not path.is_file():
        raise FileNotFoundError(f"Required cached source audio not found: {path}")
    data, sr = sf.read(str(path), dtype="float64", always_2d=True)
    return data, int(sr)


# ---------------------------------------------------------------------------
# Curated build routines
# ---------------------------------------------------------------------------
def build_lab_real_audio(cache_dir: Path, out_dir: Path) -> dict[str, Any]:
    ds_dir = cache_dir / "datasets"
    pd_dir = cache_dir / "paper_demos" / "wav16k"

    ds_manifest = _strict_load_json(ds_dir / "dataset_cache_manifest.json")
    pd_manifest = _strict_load_json(cache_dir / "paper_demos" / "paper_demos_manifest.json")
    pd_groups = {g["group_id"]: g for g in pd_manifest["groups"]}

    out_dir.mkdir(parents=True, exist_ok=True)
    generated_files: dict[str, dict[str, Any]] = {}

    def _export_single(
        out_name: str,
        src_path: Path,
        dur_s: float,
        *,
        channels: list[int] | None = None,
        fixed_start_s: float | None = None,
        source_note: str,
        source_url_page: str,
        raw_source_url: str,
        dataset_name: str,
        license_str: str,
        attribution: str,
        render_class: str = "A_real_physical_recording",
    ) -> dict[str, Any]:
        raw, src_sr = _read_source_2d(src_path)
        if channels is not None:
            raw = raw[:, channels]
        actual_dur = min(dur_s, raw.shape[0] / float(src_sr))
        start_s = (
            fixed_start_s
            if fixed_start_s is not None
            else _find_active_window_start([raw], src_sr, actual_dur, joint_geom=False)
        )
        seg = _extract_resampled_window(raw, src_sr, start_s, actual_dur, TARGET_SR)
        gain = _compute_shared_group_gain([seg])
        seg = seg * gain

        dest = out_dir / out_name
        _write_pcm16_wav(dest, seg, TARGET_SR)
        sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(dest)
        metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
        _assert_audio_metrics(out_name, metrics, expected_ch=raw.shape[1])

        sha = _sha256_file(dest)
        size = dest.stat().st_size
        info = {
            "file": out_name,
            "sha256": sha,
            "bytes": size,
            "sample_rate": sr_rb,
            "num_channels": ch_rb,
            "duration_sec": metrics["duration_sec"],
            "source_start_sec": start_s,
            "source_sample_rate": src_sr,
            "shared_export_gain_linear": round(gain, 6),
            "shared_export_gain_db": round(20.0 * math.log10(gain), 2),
            "rms_dbfs": metrics["rms_dbfs"],
            "peak_dbfs": metrics["peak_dbfs"],
            "top3_fft_bin_power_ratio": metrics["top3_fft_bin_power_ratio"],
            "non_pure_tone": metrics["non_pure_tone"],
            "render_class": render_class,
            "dataset": dataset_name,
            "license": license_str,
            "attribution": attribution,
            "source_url": source_url_page,
            "raw_source_url": raw_source_url,
            "source_note": source_note,
        }
        generated_files[out_name] = info
        return info

    def _export_paired(
        role_specs: list[tuple[str, str, Path]],
        dur_s: float,
        *,
        fixed_start_s: float | None = None,
        source_note: str,
        source_url_page: str,
        raw_source_urls: list[str],
        dataset_name: str,
        license_str: str,
        attribution: str,
        render_class: str = "A_real_physical_recording",
    ) -> dict[str, dict[str, Any]]:
        raws: list[np.ndarray] = []
        srs: list[int] = []
        for _role, _out_name, src_path in role_specs:
            d, sr = _read_source_2d(src_path)
            raws.append(d)
            srs.append(sr)
        if len(set(srs)) != 1:
            raise ValueError(f"Mismatched sample rates across paired tracks: {srs}")
        src_sr = srs[0]
        min_dur = min(a.shape[0] / float(src_sr) for a in raws)
        actual_dur = min(dur_s, min_dur)
        start_s = (
            fixed_start_s
            if fixed_start_s is not None
            else _find_active_window_start(raws, src_sr, actual_dur, joint_geom=True)
        )
        segs = [_extract_resampled_window(a, src_sr, start_s, actual_dur, TARGET_SR) for a in raws]
        gain = _compute_shared_group_gain(segs)
        segs = [s * gain for s in segs]

        out_map: dict[str, dict[str, Any]] = {}
        for idx, ((role, out_name, _src_path), seg) in enumerate(zip(role_specs, segs)):
            dest = out_dir / out_name
            _write_pcm16_wav(dest, seg, TARGET_SR)
            sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(dest)
            metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
            _assert_audio_metrics(out_name, metrics, expected_ch=seg.shape[1])
            sha = _sha256_file(dest)
            size = dest.stat().st_size
            raw_url = raw_source_urls[idx] if idx < len(raw_source_urls) else source_url_page
            info = {
                "file": out_name,
                "role": role,
                "sha256": sha,
                "bytes": size,
                "sample_rate": sr_rb,
                "num_channels": ch_rb,
                "duration_sec": metrics["duration_sec"],
                "source_start_sec": start_s,
                "source_sample_rate": src_sr,
                "shared_export_gain_linear": round(gain, 6),
                "shared_export_gain_db": round(20.0 * math.log10(gain), 2),
                "rms_dbfs": metrics["rms_dbfs"],
                "peak_dbfs": metrics["peak_dbfs"],
                "top3_fft_bin_power_ratio": metrics["top3_fft_bin_power_ratio"],
                "non_pure_tone": metrics["non_pure_tone"],
                "render_class": render_class,
                "dataset": dataset_name,
                "license": license_str,
                "attribution": attribution,
                "source_url": source_url_page,
                "raw_source_url": raw_url,
                "source_note": source_note,
            }
            generated_files[out_name] = info
            out_map[role] = info
        return out_map

    # 1-5: LOCATA Tasks 1..5 (ODC-By-1.0)
    locata_page = "https://zenodo.org/records/3630471"
    locata_attr = "H. W. Lollmann et al., LOCATA Challenge Corpus (IEEE/ACM TASLP 2020, Zenodo 3630471)"
    f_locata_t1 = _export_single(
        "locata_t1_4ch.wav",
        ds_dir / "locata_t1_dicit_4ch.wav",
        3.2,
        source_note="LOCATA Task 1 DICIT 4-ch static single talker (dev/task1/recording1/dicit)",
        source_url_page=locata_page,
        raw_source_url=ds_manifest["datasets"]["locata_t1_dicit_4ch"]["source_url"],
        dataset_name="LOCATA Corpus Task 1 (Single Static Source, DICIT 4-ch)",
        license_str="ODC-By-1.0",
        attribution=locata_attr,
    )
    f_locata_t2 = _export_single(
        "locata_t2_4ch.wav",
        ds_dir / "locata_t2_dicit_4ch.wav",
        4.5,
        source_note="LOCATA Task 2 DICIT 4-ch dual static overlapping talkers",
        source_url_page=locata_page,
        raw_source_url=ds_manifest["datasets"]["locata_t2_dicit_4ch"]["source_url"],
        dataset_name="LOCATA Corpus Task 2 (Dual Static Overlapping, DICIT 4-ch)",
        license_str="ODC-By-1.0",
        attribution=locata_attr,
    )
    f_locata_t3 = _export_single(
        "locata_t3_moving_4ch.wav",
        ds_dir / "locata_t3_moving_4ch.wav",
        5.0,
        source_note="LOCATA Task 3 Benchmark2 4-ch single moving walking talker",
        source_url_page=locata_page,
        raw_source_url=ds_manifest["datasets"]["locata_t3_moving_4ch"]["source_url"],
        dataset_name="LOCATA Corpus Task 3 (Single Moving Talker, Benchmark2 4-ch)",
        license_str="ODC-By-1.0",
        attribution=locata_attr,
    )
    f_locata_t4 = _export_single(
        "locata_t4_crossing_4ch.wav",
        ds_dir / "locata_t4_crossing_4ch.wav",
        5.0,
        source_note="LOCATA Task 4 Dummy-Head 4-ch dual moving crossing talkers",
        source_url_page=locata_page,
        raw_source_url=ds_manifest["datasets"]["locata_t4_crossing_4ch"]["source_url"],
        dataset_name="LOCATA Corpus Task 4 (Dual Moving Crossing Talkers, 4-ch)",
        license_str="ODC-By-1.0",
        attribution=locata_attr,
    )
    f_locata_t5 = _export_single(
        "locata_t5_robot_4ch.wav",
        ds_dir / "locata_t5_robot_4ch.wav",
        5.0,
        source_note="LOCATA Task 5 Benchmark2 4-ch moving robot head self-rotation",
        source_url_page=locata_page,
        raw_source_url=ds_manifest["datasets"]["locata_t5_robot_4ch"]["source_url"],
        dataset_name="LOCATA Corpus Task 5 (Moving Robot Head Self-Rotation, 4-ch)",
        license_str="ODC-By-1.0",
        attribution=locata_attr,
    )

    # 6: RealMAN static 4-ch Mandarin (CC-BY-4.0)
    f_realman = _export_single(
        "realman_static_4ch.wav",
        ds_dir / "realman_static_4ch.wav",
        3.7,
        source_note="RealMAN static multichannel Mandarin (Car-Electric CH0..CH3, TEST_S_CARE_P0002_P0002W0001)",
        source_url_page="https://huggingface.co/datasets/AISHELL/RealMAN",
        raw_source_url=ds_manifest["datasets"]["realman_static_4ch"]["source_url"],
        dataset_name="RealMAN Static Multichannel Mandarin (Car-Electric 4-ch)",
        license_str="CC-BY-4.0",
        attribution="Westlake University Audio Lab & AISHELL — RealMAN Multichannel Corpus (CC-BY-4.0)",
    )

    # 7: STARSS23 FOA 4-ch (MIT)
    f_starss23 = _export_single(
        "starss23_foa_4ch.wav",
        ds_dir / "starss23_foa_4ch.wav",
        4.5,
        source_note="STARSS23 DCASE2023/24 real 4-ch First-Order Ambisonics (fold4_room16_mix008)",
        source_url_page="https://zenodo.org/records/7880637",
        raw_source_url=ds_manifest["datasets"]["starss23_foa_4ch"]["source_url"],
        dataset_name="STARSS23 Real 4-ch FOA Multi-Event Spatial Recording",
        license_str="MIT",
        attribution="K. Shimada, A. Politis et al. — STARSS23 (Sony & Tampere University, MIT License)",
    )

    # 8-9: DEMAND OMEETING & TCAR 4-ch (CC-BY-4.0)
    demand_page = "https://zenodo.org/records/1227121"
    demand_attr = "J. Thiemann, N. Ito, E. Vincent — DEMAND 16-ch Environmental Noise Database (CC-BY-4.0)"
    f_demand_om = _export_single(
        "demand_omeeting_4ch.wav",
        ds_dir / "demand_omeeting_4ch.wav",
        4.0,
        source_note="DEMAND 16k OMEETING real meeting-room noise field (ch01..ch04)",
        source_url_page=demand_page,
        raw_source_url=ds_manifest["datasets"]["demand_omeeting_4ch"]["source_url"],
        dataset_name="DEMAND OMEETING (Real Meeting Room Ambient Field, 4-ch)",
        license_str="CC-BY-4.0",
        attribution=demand_attr,
    )
    f_demand_car = _export_single(
        "demand_tcar_4ch.wav",
        ds_dir / "demand_tcar_4ch.wav",
        4.0,
        source_note="DEMAND 16k TCAR real moving vehicle cabin noise (ch01..ch04)",
        source_url_page=demand_page,
        raw_source_url=ds_manifest["datasets"]["demand_tcar_4ch"]["source_url"],
        dataset_name="DEMAND TCAR (Real Moving Vehicle Cabin Noise, 4-ch)",
        license_str="CC-BY-4.0",
        attribution=demand_attr,
    )

    # 10: Microsoft AEC-Challenge ICASSP 2022 Real Doubletalk (MIT/AS-IS)
    aec_page = "https://github.com/microsoft/AEC-Challenge"
    aec_attr = "Microsoft AEC-Challenge ICASSP 2022 Blind Real Test Set (MIT/AS-IS)"
    f_aec_dt = _export_paired(
        [
            ("lpb", "aec_dt_lpb.wav", ds_dir / "aec_real_dt_lpb.wav"),
            ("mic", "aec_dt_mic.wav", ds_dir / "aec_real_dt_mic.wav"),
        ],
        5.0,
        source_note="Aligned active double-talk window from ICASSP2022 blind real doubletalk lpb+mic",
        source_url_page=aec_page,
        raw_source_urls=[
            ds_manifest["datasets"]["aec_real_dt_lpb"]["source_url"],
            ds_manifest["datasets"]["aec_real_dt_mic"]["source_url"],
        ],
        dataset_name="Microsoft AEC-Challenge ICASSP 2022 Real Doubletalk",
        license_str="MIT/AS-IS",
        attribution=aec_attr,
    )

    # 11: Microsoft AEC-Challenge ICASSP 2022 Real Far-End Singletalk (MIT/AS-IS)
    f_aec_stfe = _export_paired(
        [
            ("lpb", "aec_stfe_lpb.wav", ds_dir / "aec_real_stfe_lpb.wav"),
            ("mic", "aec_stfe_mic.wav", ds_dir / "aec_real_stfe_mic.wav"),
        ],
        5.0,
        source_note="Aligned active far-end singletalk window from ICASSP2022 blind real farend-singletalk lpb+mic",
        source_url_page=aec_page,
        raw_source_urls=[
            ds_manifest["datasets"]["aec_real_stfe_lpb"]["source_url"],
            ds_manifest["datasets"]["aec_real_stfe_mic"]["source_url"],
        ],
        dataset_name="Microsoft AEC-Challenge ICASSP 2022 Real Far-End Singletalk",
        license_str="MIT/AS-IS",
        attribution=aec_attr,
    )

    # 12: NKF-AEC official paper real moving double-talk demo
    nkf_grp = pd_groups["03_nkf_aec"]
    nkf_tracks_by_key = {t["key"]: t for t in nkf_grp["tracks"]}
    f_nkf = _export_paired(
        [
            ("lpb", "nkf_aec_lpb.wav", pd_dir / "03_nkf_aec" / "input_lpb.wav"),
            ("mic", "nkf_aec_mic.wav", pd_dir / "03_nkf_aec" / "input_mic.wav"),
            ("out", "nkf_aec_out.wav", pd_dir / "03_nkf_aec" / "output_nkf.wav"),
        ],
        5.0,
        source_note="Aligned active moving double-talk window from NKF-AEC (ICASSP 2023) official paper demo",
        source_url_page=nkf_grp["resolved_demo_page_url"],
        raw_source_urls=[
            nkf_tracks_by_key["input_lpb"]["source_url"],
            nkf_tracks_by_key["input_mic"]["source_url"],
            nkf_tracks_by_key["output_nkf"]["source_url"],
        ],
        dataset_name="NKF-AEC Official Real Moving Double-Talk Demo (ICASSP 2023)",
        license_str="Academic-Demo-Attribution",
        attribution=nkf_grp["attribution"],
    )

    # 13: StoRM / SGMSE+ official dereverberation pair
    storm_grp = pd_groups["05_storm_sgmse_dereverb"]
    storm_tracks_by_key = {t["key"]: t for t in storm_grp["tracks"]}
    f_storm = _export_paired(
        [
            ("input", "wpe_reverb_real.wav", pd_dir / "05_storm_sgmse_dereverb" / "input_reverb.wav"),
            ("out", "wpe_storm_out.wav", pd_dir / "05_storm_sgmse_dereverb" / "output_storm.wav"),
            ("clean", "wpe_clean_ref.wav", pd_dir / "05_storm_sgmse_dereverb" / "ref_clean.wav"),
        ],
        5.0,
        source_note="Aligned active dereverberation window from StoRM / SGMSE+ (SP-UHH, TASLP 2023) official demo",
        source_url_page=storm_grp["resolved_demo_page_url"],
        raw_source_urls=[
            storm_tracks_by_key["input_reverb"]["source_url"],
            storm_tracks_by_key["output_storm"]["source_url"],
            storm_tracks_by_key["ref_clean"]["source_url"],
        ],
        dataset_name="StoRM / SGMSE+ Official Dereverberation Demo (SP-UHH)",
        license_str="Academic-Demo-Attribution",
        attribution=storm_grp["attribution"],
    )

    # 14: OpenSLR SLR28 physical 4-ch large-room RIR convolved with AISHELL-3 dry female speech
    dry_raw, dry_sr = _read_source_2d(ds_dir / "zh_female_1_SSB00050353.wav")
    rir_raw, rir_sr = _read_source_2d(ds_dir / "rir_large_8ch_RVB2014_largeroom1_far_angla.wav")
    if rir_sr != TARGET_SR:
        raise ValueError(f"Expected 16 kHz SLR28 RIR, got {rir_sr}")
    dry_16k = _extract_resampled_window(dry_raw, dry_sr, 0.0, dry_raw.shape[0] / float(dry_sr), TARGET_SR)[:, 0]
    rir_4ch = rir_raw[:, :4]
    conv_cols = [_convolve_1d_fft(dry_16k, rir_4ch[:, ch]) for ch in range(4)]
    conv_4ch = np.column_stack(conv_cols)
    slr_dur = 4.5
    slr_start_s = _find_active_window_start([conv_4ch], TARGET_SR, slr_dur, joint_geom=False)
    slr_seg = _extract_resampled_window(conv_4ch, TARGET_SR, slr_start_s, slr_dur, TARGET_SR)
    slr_gain = _compute_shared_group_gain([slr_seg])
    slr_seg = slr_seg * slr_gain
    slr_dest = out_dir / "wpe_slr28_4ch.wav"
    _write_pcm16_wav(slr_dest, slr_seg, TARGET_SR)
    sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(slr_dest)
    slr_metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
    _assert_audio_metrics("wpe_slr28_4ch.wav", slr_metrics, expected_ch=4)
    f_wpe_slr28 = {
        "file": "wpe_slr28_4ch.wav",
        "sha256": _sha256_file(slr_dest),
        "bytes": slr_dest.stat().st_size,
        "sample_rate": sr_rb,
        "num_channels": ch_rb,
        "duration_sec": slr_metrics["duration_sec"],
        "source_start_sec": slr_start_s,
        "source_sample_rate": TARGET_SR,
        "shared_export_gain_linear": round(slr_gain, 6),
        "shared_export_gain_db": round(20.0 * math.log10(slr_gain), 2),
        "rms_dbfs": slr_metrics["rms_dbfs"],
        "peak_dbfs": slr_metrics["peak_dbfs"],
        "top3_fft_bin_power_ratio": slr_metrics["top3_fft_bin_power_ratio"],
        "non_pure_tone": slr_metrics["non_pure_tone"],
        "render_class": "B_physical_measured_ir_render",
        "dataset": "OpenSLR SLR28 Large Room 4-ch Measured RIR x AISHELL-3 Mandarin Dry Speech",
        "license": "Apache-2.0",
        "attribution": (
            "OpenSLR SLR28 RIRS_NOISES (REVERB 2014 Largeroom1 Far Angla, Apache-2.0) "
            "+ AISHELL-3 SSB00050353 (Apache-2.0)"
        ),
        "source_url": "https://www.openslr.org/28/",
        "raw_source_url": (
            f"{ds_manifest['datasets']['rir_large_8ch']['source_url']} ; "
            f"{ds_manifest['datasets']['zh_female_1']['source_url']}"
        ),
        "source_note": (
            "Physical measured 4-ch RIR (SLR28 RVB2014_largeroom1_far_angla ch0..3) "
            "convolved with real AISHELL-3 dry Mandarin female speech (SSB00050353)"
        ),
    }
    generated_files["wpe_slr28_4ch.wav"] = f_wpe_slr28

    # 15: ArrayDPS official separation pair
    adps_grp = pd_groups["08_arraydps_sep"]
    adps_tracks_by_key = {t["key"]: t for t in adps_grp["tracks"]}
    f_sep = _export_paired(
        [
            ("mix", "sep_mix_real.wav", pd_dir / "08_arraydps_sep" / "input_mixture.wav"),
            ("iva_s1", "sep_iva_s1.wav", pd_dir / "08_arraydps_sep" / "baseline_iva_s1.wav"),
            ("iva_s2", "sep_iva_s2.wav", pd_dir / "08_arraydps_sep" / "baseline_iva_s2.wav"),
            ("arraydps_s1", "sep_arraydps_s1.wav", pd_dir / "08_arraydps_sep" / "output_arraydps_s1.wav"),
            ("arraydps_s2", "sep_arraydps_s2.wav", pd_dir / "08_arraydps_sep" / "output_arraydps_s2.wav"),
        ],
        4.5,
        source_note="Aligned active overlapping window from ArrayDPS official 3-ch SMS-WSJ separation demo",
        source_url_page=adps_grp["resolved_demo_page_url"],
        raw_source_urls=[
            adps_tracks_by_key["input_mixture"]["source_url"],
            adps_tracks_by_key["baseline_iva_s1"]["source_url"],
            adps_tracks_by_key["baseline_iva_s2"]["source_url"],
            adps_tracks_by_key["output_arraydps_s1"]["source_url"],
            adps_tracks_by_key["output_arraydps_s2"]["source_url"],
        ],
        dataset_name="ArrayDPS Official 3-ch SMS-WSJ Separation Demo (IVA vs ArrayDPS)",
        license_str="Academic-Demo-Attribution",
        attribution=adps_grp["attribution"],
    )

    # 16: LibriWASN 3 asynchronous smartphones (strictly preserving raw cross-phone SRO drift!)
    p1, sr1 = _read_source_2d(ds_dir / "libriwasn_phone1.wav")
    p2, sr2 = _read_source_2d(ds_dir / "libriwasn_phone2.wav")
    p3, sr3 = _read_source_2d(ds_dir / "libriwasn_phone3.wav")
    if (sr1, sr2, sr3) != (TARGET_SR, TARGET_SR, TARGET_SR):
        raise ValueError(f"Expected 16 kHz LibriWASN clips, got {(sr1, sr2, sr3)}")
    n_libri = int(round(5.0 * TARGET_SR))
    # Exact identical sample index [0 : n_libri] with ZERO individual clock correction -> raw SRO preserved
    libri_3ch = np.column_stack([p1[:n_libri, 0], p2[:n_libri, 0], p3[:n_libri, 0]])
    libri_3ch -= np.mean(libri_3ch, axis=0, keepdims=True)
    libri_gain = _compute_shared_group_gain([libri_3ch])
    libri_3ch = libri_3ch * libri_gain
    libri_dest = out_dir / "libriwasn_3phones_3ch.wav"
    _write_pcm16_wav(libri_dest, libri_3ch, TARGET_SR)
    sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(libri_dest)
    libri_metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
    _assert_audio_metrics("libriwasn_3phones_3ch.wav", libri_metrics, expected_ch=3)
    f_libriwasn = {
        "file": "libriwasn_3phones_3ch.wav",
        "sha256": _sha256_file(libri_dest),
        "bytes": libri_dest.stat().st_size,
        "sample_rate": sr_rb,
        "num_channels": ch_rb,
        "duration_sec": libri_metrics["duration_sec"],
        "source_start_sec": 0.0,
        "source_sample_rate": TARGET_SR,
        "shared_export_gain_linear": round(libri_gain, 6),
        "shared_export_gain_db": round(20.0 * math.log10(libri_gain), 2),
        "rms_dbfs": libri_metrics["rms_dbfs"],
        "peak_dbfs": libri_metrics["peak_dbfs"],
        "top3_fft_bin_power_ratio": libri_metrics["top3_fft_bin_power_ratio"],
        "non_pure_tone": libri_metrics["non_pure_tone"],
        "render_class": "A_real_physical_recording",
        "sro_preserved": True,
        "dataset": "LibriWASN_200_0L session8 (3 Real Asynchronous Smartphones: Pixel7 / Xiaomi / Pixel6a)",
        "license": "CC-BY-4.0",
        "attribution": "J. Schmalenstroeer et al. — LibriWASN Asynchronous Smartphone Corpus (Zenodo 7960972, CC-BY-4.0)",
        "source_url": "https://zenodo.org/records/7960972",
        "raw_source_url": ds_manifest["datasets"]["libriwasn_phone1"]["source_url"],
        "source_note": "First 5.0 s active segment merged across Pixel7/Xiaomi/Pixel6a with exact sample indices (raw SRO preserved)",
    }
    generated_files["libriwasn_3phones_3ch.wav"] = f_libriwasn

    # 17: Vibravox frame-synchronized air + forehead bone 2-ch (CC-BY-4.0)
    vb_air, sr_air = _read_source_2d(ds_dir / "vibravox_air.wav")
    vb_bone, sr_bone = _read_source_2d(ds_dir / "vibravox_bone.wav")
    if sr_air != sr_bone:
        raise ValueError(f"Vibravox SR mismatch: {sr_air} vs {sr_bone}")
    min_vb = min(vb_air.shape[0], vb_bone.shape[0])
    vb_pair = np.column_stack([vb_air[:min_vb, 0], vb_bone[:min_vb, 0]])
    vb_seg = _extract_resampled_window(vb_pair, sr_air, 0.0, 5.0, TARGET_SR)
    vb_gain = _compute_shared_group_gain([vb_seg])
    vb_seg = vb_seg * vb_gain
    vb_dest = out_dir / "vibravox_air_bone_2ch.wav"
    _write_pcm16_wav(vb_dest, vb_seg, TARGET_SR)
    sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(vb_dest)
    vb_metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
    _assert_audio_metrics("vibravox_air_bone_2ch.wav", vb_metrics, expected_ch=2)
    f_vibravox = {
        "file": "vibravox_air_bone_2ch.wav",
        "sha256": _sha256_file(vb_dest),
        "bytes": vb_dest.stat().st_size,
        "sample_rate": sr_rb,
        "num_channels": ch_rb,
        "duration_sec": vb_metrics["duration_sec"],
        "source_start_sec": 0.0,
        "source_sample_rate": sr_air,
        "shared_export_gain_linear": round(vb_gain, 6),
        "shared_export_gain_db": round(20.0 * math.log10(vb_gain), 2),
        "rms_dbfs": vb_metrics["rms_dbfs"],
        "peak_dbfs": vb_metrics["peak_dbfs"],
        "top3_fft_bin_power_ratio": vb_metrics["top3_fft_bin_power_ratio"],
        "non_pure_tone": vb_metrics["non_pure_tone"],
        "render_class": "A_real_physical_recording",
        "dataset": "Vibravox Synchronized Air Headset + Forehead Bone Accelerometer (2-ch)",
        "license": "CC-BY-4.0",
        "attribution": "J. Hauret et al. (CNAM-LMSSC) — Vibravox Multimodal Body-Conducted Speech Corpus (CC-BY-4.0)",
        "source_url": "https://huggingface.co/datasets/Cnam-LMSSC/vibravox",
        "raw_source_url": ds_manifest["datasets"]["vibravox_air"]["source_url"],
        "source_note": "Frame-synchronized headset air mic (ch0) + forehead bone accelerometer (ch1), 5.0 s",
    }
    generated_files["vibravox_air_bone_2ch.wav"] = f_vibravox

    # Helper builders for MANIFEST.json entries
    def _single_entry(entry_id: str, label_zh: str, label_en: str, info: dict[str, Any]) -> dict[str, Any]:
        entry: dict[str, Any] = {
            "id": entry_id,
            "label_zh": label_zh,
            "label_en": label_en,
            "dataset": info["dataset"],
            "license": info["license"],
            "attribution": info["attribution"],
            "source_url": info["source_url"],
            "render_class": info["render_class"],
            "is_synthetic": False,
            "sample_rate": info["sample_rate"],
            "num_channels": info["num_channels"],
            "duration_sec": info["duration_sec"],
            "file": info["file"],
            "sha256": info["sha256"],
            "bytes": info["bytes"],
            "shared_export_gain_db": info["shared_export_gain_db"],
            "rms_dbfs": info["rms_dbfs"],
        }
        if info.get("sro_preserved"):
            entry["sro_preserved"] = True
        return entry

    def _paired_entry(
        entry_id: str,
        label_zh: str,
        label_en: str,
        role_map: dict[str, dict[str, Any]],
    ) -> dict[str, Any]:
        first = next(iter(role_map.values()))
        return {
            "id": entry_id,
            "label_zh": label_zh,
            "label_en": label_en,
            "dataset": first["dataset"],
            "license": first["license"],
            "attribution": first["attribution"],
            "source_url": first["source_url"],
            "render_class": first["render_class"],
            "is_synthetic": False,
            "sample_rate": first["sample_rate"],
            "num_channels": first["num_channels"],
            "duration_sec": first["duration_sec"],
            "files": {role: meta["file"] for role, meta in role_map.items()},
            "file_sha256": {role: meta["sha256"] for role, meta in role_map.items()},
            "file_bytes": {role: meta["bytes"] for role, meta in role_map.items()},
            "shared_export_gain_db": first["shared_export_gain_db"],
        }

    # Build 7-lab catalog (2-4 entries per lab; all 26 WAVs registered)
    labs_catalog: dict[str, list[dict[str, Any]]] = {
        "array": [
            _single_entry(
                "locata_t1_4ch",
                "LOCATA Task 1 静态单源（DICIT 4 麦实录）",
                "LOCATA Task 1 Static Single Talker (DICIT 4-ch Real)",
                f_locata_t1,
            ),
            _single_entry(
                "realman_static_4ch",
                "RealMAN 车载静态中文（4 麦实录）",
                "RealMAN Static Mandarin in Car (4-ch Real)",
                f_realman,
            ),
            _single_entry(
                "demand_omeeting_4ch",
                "DEMAND 会议室真实扩散噪声场（4 麦实录）",
                "DEMAND Real Meeting Room Ambient Field (4-ch Real)",
                f_demand_om,
            ),
            _single_entry(
                "demand_tcar_4ch",
                "DEMAND 移动车舱强低频噪声场（4 麦实录）",
                "DEMAND Real Moving Car Cabin Noise (4-ch Real)",
                f_demand_car,
            ),
        ],
        "doa": [
            _single_entry(
                "locata_t1_4ch",
                "LOCATA Task 1 静态单源定位（DICIT 4 麦）",
                "LOCATA Task 1 Single Static Source (DICIT 4-ch)",
                f_locata_t1,
            ),
            _single_entry(
                "locata_t2_4ch",
                "LOCATA Task 2 双静源重叠定位（DICIT 4 麦）",
                "LOCATA Task 2 Dual Static Overlapping Sources (DICIT 4-ch)",
                f_locata_t2,
            ),
            _single_entry(
                "starss23_foa_4ch",
                "STARSS23 真实多事件空间声景（FOA 4 通道）",
                "STARSS23 Real Multi-Event Spatial Scene (FOA 4-ch)",
                f_starss23,
            ),
            _single_entry(
                "realman_static_4ch",
                "RealMAN 静态中文实录定位（4 麦）",
                "RealMAN Static Mandarin Recording (4-ch)",
                f_realman,
            ),
        ],
        "aec": [
            _paired_entry(
                "aec_dt",
                "AEC-Challenge 真实双讲配对（远端回环 + 近端麦）",
                "AEC-Challenge Real Doubletalk Pair (Far-End Loopback + Mic)",
                f_aec_dt,
            ),
            _paired_entry(
                "aec_stfe",
                "AEC-Challenge 真实远端单讲配对（回声收敛基线）",
                "AEC-Challenge Real Far-End Singletalk Pair (Echo Convergence)",
                f_aec_stfe,
            ),
            _paired_entry(
                "nkf_aec",
                "NKF-AEC 官方真实移动双讲对比（含 5.3K 神经卡尔曼输出）",
                "NKF-AEC Official Real Moving Doubletalk Demo (lpb + mic + NKF out)",
                f_nkf,
            ),
        ],
        "wpe": [
            _paired_entry(
                "wpe_storm",
                "StoRM / SGMSE+ 官方去混响对比（混响输入 + StoRM 输出 + 干声参考）",
                "StoRM / SGMSE+ Official Dereverberation Triplet (Reverb + StoRM + Clean)",
                f_storm,
            ),
            _single_entry(
                "wpe_slr28_4ch",
                "OpenSLR SLR28 实测大房间 4 麦 RIR × AISHELL-3 中文女声",
                "OpenSLR SLR28 Measured Large-Room 4-ch RIR x AISHELL-3 Mandarin",
                f_wpe_slr28,
            ),
        ],
        "separation": [
            _paired_entry(
                "sep_arraydps",
                "ArrayDPS 官方 3 麦双人分离对比（混合 + IVA + ArrayDPS）",
                "ArrayDPS Official 3-ch Two-Speaker Separation (Mix + IVA + ArrayDPS)",
                f_sep,
            ),
            _single_entry(
                "locata_t2_4ch",
                "LOCATA Task 2 真实双静源重叠 4 麦录音",
                "LOCATA Task 2 Real Dual-Talker Overlapping 4-ch Recording",
                f_locata_t2,
            ),
            _single_entry(
                "starss23_foa_4ch",
                "STARSS23 真实多声源重叠 FOA 4 通道录音",
                "STARSS23 Real Overlapping Multi-Source FOA 4-ch Recording",
                f_starss23,
            ),
        ],
        "tracking": [
            _single_entry(
                "locata_t3_moving_4ch",
                "LOCATA Task 3 单说话人行走追踪（4 麦实录）",
                "LOCATA Task 3 Single Moving Walking Talker (4-ch Real)",
                f_locata_t3,
            ),
            _single_entry(
                "locata_t4_crossing_4ch",
                "LOCATA Task 4 双说话人交叉轨迹（4 麦实录）",
                "LOCATA Task 4 Dual Moving Crossing Talkers (4-ch Real)",
                f_locata_t4,
            ),
            _single_entry(
                "locata_t5_robot_4ch",
                "LOCATA Task 5 移动机器人头部自转阵列（4 麦实录）",
                "LOCATA Task 5 Moving Robot Head Self-Rotation Array (4-ch Real)",
                f_locata_t5,
            ),
        ],
        "pipeline": [
            _single_entry(
                "realman_static_4ch",
                "RealMAN 车载 4 麦中文实录（端到端前端输入）",
                "RealMAN In-Car 4-ch Mandarin Real Recording",
                f_realman,
            ),
            _single_entry(
                "libriwasn_3phones_3ch",
                "LibriWASN 3 部异步手机实录（完整保留原始跨设备 SRO 漂移）",
                "LibriWASN 3 Asynchronous Smartphones (Raw Cross-Device SRO Preserved)",
                f_libriwasn,
            ),
            _single_entry(
                "vibravox_air_bone_2ch",
                "Vibravox 同步气导麦克风 + 前额骨导传感器（2 通道实录）",
                "Vibravox Synchronized Air Mic + Forehead Bone Sensor (2-ch Real)",
                f_vibravox,
            ),
            _single_entry(
                "demand_tcar_4ch",
                "DEMAND 移动车舱 4 麦真实噪声场（高噪鲁棒性压测）",
                "DEMAND Moving Vehicle Cabin 4-ch Real Noise Field",
                f_demand_car,
            ),
        ],
    }

    # Remove any stale WAV files not part of this canonical set
    for existing in sorted(out_dir.glob("*.wav")):
        if existing.name not in generated_files:
            existing.unlink()

    files_index = {
        fname: {
            "sha256": meta["sha256"],
            "bytes": meta["bytes"],
            "sample_rate": meta["sample_rate"],
            "num_channels": meta["num_channels"],
            "duration_sec": meta["duration_sec"],
            "rms_dbfs": meta["rms_dbfs"],
            "peak_dbfs": meta["peak_dbfs"],
            "top3_fft_bin_power_ratio": meta["top3_fft_bin_power_ratio"],
            "non_pure_tone": meta["non_pure_tone"],
            "shared_export_gain_db": meta["shared_export_gain_db"],
            "render_class": meta["render_class"],
            "dataset": meta["dataset"],
            "license": meta["license"],
        }
        for fname, meta in sorted(generated_files.items())
    }

    manifest_obj = {
        "schema_version": "3.0",
        "generated_by": "scripts/prepare_v3_real_samples.py",
        "bundle_id": "masp_v3_lab_real_audio",
        "sample_rate": TARGET_SR,
        "format": "WAV_PCM_16",
        "file_count": len(files_index),
        "total_wav_bytes": sum(m["bytes"] for m in files_index.values()),
        "budget_bytes": LAB_BUDGET_BYTES,
        "labs": labs_catalog,
        "files_index": files_index,
    }
    manifest_text = json.dumps(manifest_obj, ensure_ascii=False, indent=2) + "\n"
    _atomic_write_text(out_dir / "MANIFEST.json", manifest_text)

    notice_lines = [
        "THIRD-PARTY REAL AUDIO PROVENANCE & LICENSING NOTICE",
        "Bundle: assets/readme/lab/real_audio/ (v3.0 Offline Interactive Lab Pack)",
        "Generated by: scripts/prepare_v3_real_samples.py",
        "Format: 16 kHz, 16-bit signed linear PCM WAV (zero synthetic speech, zero pure tones)",
        "",
        "All files below are curated excerpts from real physical acoustic recordings or",
        "official academic paper demonstration pages (with wpe_slr28_4ch.wav explicitly",
        "marked Class B: physical measured OpenSLR SLR28 4-ch RIR convolved with real",
        "AISHELL-3 dry speech). Multi-channel arrays and paired tracks apply one shared",
        "scalar export gain per physical group to preserve inter-channel phase/level ratios.",
        "",
    ]
    for idx, (fname, meta) in enumerate(sorted(generated_files.items()), start=1):
        notice_lines.extend([
            f"{idx:02d}. {fname}",
            f"    Dataset     : {meta['dataset']}",
            f"    Render Class: {meta['render_class']}",
            f"    License     : {meta['license']}",
            f"    Attribution : {meta['attribution']}",
            f"    Landing URL : {meta['source_url']}",
            f"    Source URL  : {meta['raw_source_url']}",
            f"    Excerpt     : {meta['num_channels']} ch, {meta['sample_rate']} Hz, {meta['duration_sec']} s "
            f"(start={meta['source_start_sec']} s, gain={meta['shared_export_gain_db']:+.2f} dB, rms={meta['rms_dbfs']} dBFS)",
            f"    SHA-256     : {meta['sha256']}",
            f"    Notes       : {meta['source_note']}",
            "",
        ])
    _atomic_write_text(out_dir / "NOTICE.txt", "\n".join(notice_lines))
    return manifest_obj


def build_toy_real_samples(cache_dir: Path, out_dir: Path) -> dict[str, Any]:
    ds_dir = cache_dir / "datasets"
    pd_dir = cache_dir / "paper_demos" / "wav16k"
    ds_manifest = _strict_load_json(ds_dir / "dataset_cache_manifest.json")
    pd_manifest = _strict_load_json(cache_dir / "paper_demos" / "paper_demos_manifest.json")
    pd_groups = {g["group_id"]: g for g in pd_manifest["groups"]}

    out_dir.mkdir(parents=True, exist_ok=True)
    generated_files: dict[str, dict[str, Any]] = {}

    def _export_toy_clip(
        out_name: str,
        src_paths: list[Path],
        dur_s: float,
        *,
        channels: list[int] | None = None,
        fixed_start_s: float | None = None,
        merge_mono_channels: bool = False,
        sro_preserved: bool = False,
        dataset_name: str,
        license_str: str,
        attribution: str,
        source_url_page: str,
        raw_source_url: str,
        source_note: str,
    ) -> dict[str, Any]:
        if merge_mono_channels:
            parts = []
            srs = []
            for p in src_paths:
                d, sr = _read_source_2d(p)
                parts.append(d[:, 0])
                srs.append(sr)
            if len(set(srs)) != 1:
                raise ValueError(f"SR mismatch merging {out_name}: {srs}")
            src_sr = srs[0]
            min_n = min(len(a) for a in parts)
            raw = np.column_stack([a[:min_n] for a in parts])
        else:
            raw, src_sr = _read_source_2d(src_paths[0])
            if channels is not None:
                raw = raw[:, channels]

        actual_dur = min(dur_s, raw.shape[0] / float(src_sr))
        start_s = (
            fixed_start_s
            if fixed_start_s is not None
            else _find_active_window_start([raw], src_sr, actual_dur, joint_geom=False)
        )
        seg = _extract_resampled_window(raw, src_sr, start_s, actual_dur, TARGET_SR)
        gain = _compute_shared_group_gain([seg])
        seg = seg * gain

        dest = out_dir / out_name
        _write_pcm16_wav(dest, seg, TARGET_SR)
        sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(dest)
        metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
        _assert_audio_metrics(out_name, metrics, expected_ch=raw.shape[1])

        info: dict[str, Any] = {
            "file": out_name,
            "sha256": _sha256_file(dest),
            "bytes": dest.stat().st_size,
            "sample_rate": sr_rb,
            "num_channels": ch_rb,
            "duration_sec": metrics["duration_sec"],
            "source_start_sec": start_s,
            "source_sample_rate": src_sr,
            "shared_export_gain_linear": round(gain, 6),
            "shared_export_gain_db": round(20.0 * math.log10(gain), 2),
            "rms_dbfs": metrics["rms_dbfs"],
            "peak_dbfs": metrics["peak_dbfs"],
            "top3_fft_bin_power_ratio": metrics["top3_fft_bin_power_ratio"],
            "non_pure_tone": metrics["non_pure_tone"],
            "is_synthetic": False,
            "render_class": "A_real_physical_recording",
            "dataset": dataset_name,
            "license": license_str,
            "attribution": attribution,
            "source_url": source_url_page,
            "raw_source_url": raw_source_url,
            "source_note": source_note,
        }
        if sro_preserved:
            info["sro_preserved"] = True
        generated_files[out_name] = info
        return info

    # 1. locata_t1_4ch.wav (4ch, 2.5 s)
    _export_toy_clip(
        "locata_t1_4ch.wav",
        [ds_dir / "locata_t1_dicit_4ch.wav"],
        2.5,
        dataset_name="LOCATA Corpus Task 1 (Single Static Source, DICIT 4-ch)",
        license_str="ODC-By-1.0",
        attribution="H. W. Lollmann et al., LOCATA Challenge Corpus (Zenodo 3630471)",
        source_url_page="https://zenodo.org/records/3630471",
        raw_source_url=ds_manifest["datasets"]["locata_t1_dicit_4ch"]["source_url"],
        source_note="2.5 s active excerpt from LOCATA Task 1 DICIT 4-ch static talker",
    )

    # 2. demand_omeeting_4ch.wav (4ch, 2.5 s)
    _export_toy_clip(
        "demand_omeeting_4ch.wav",
        [ds_dir / "demand_omeeting_4ch.wav"],
        2.5,
        dataset_name="DEMAND OMEETING (Real Meeting Room Ambient Field, 4-ch)",
        license_str="CC-BY-4.0",
        attribution="J. Thiemann, N. Ito, E. Vincent — DEMAND 16-ch Database (Zenodo 1227121)",
        source_url_page="https://zenodo.org/records/1227121",
        raw_source_url=ds_manifest["datasets"]["demand_omeeting_4ch"]["source_url"],
        source_note="2.5 s active excerpt from DEMAND OMEETING ch01..ch04",
    )

    # 3 & 4. aec_dt_lpb.wav & aec_dt_mic.wav (each 1ch, 2.5 s, aligned active doubletalk window!)
    lpb_raw, lpb_sr = _read_source_2d(ds_dir / "aec_real_dt_lpb.wav")
    mic_raw, mic_sr = _read_source_2d(ds_dir / "aec_real_dt_mic.wav")
    if lpb_sr != mic_sr:
        raise ValueError(f"AEC DT SR mismatch: {lpb_sr} vs {mic_sr}")
    aec_start_s = _find_active_window_start([lpb_raw, mic_raw], lpb_sr, 2.5, joint_geom=True)
    lpb_seg = _extract_resampled_window(lpb_raw, lpb_sr, aec_start_s, 2.5, TARGET_SR)
    mic_seg = _extract_resampled_window(mic_raw, mic_sr, aec_start_s, 2.5, TARGET_SR)
    aec_gain = _compute_shared_group_gain([lpb_seg, mic_seg])
    for name, seg, ds_key, note in (
        ("aec_dt_lpb.wav", lpb_seg * aec_gain, "aec_real_dt_lpb", "Aligned 2.5 s active doubletalk far-end loopback"),
        ("aec_dt_mic.wav", mic_seg * aec_gain, "aec_real_dt_mic", "Aligned 2.5 s active doubletalk near-end microphone"),
    ):
        dest = out_dir / name
        _write_pcm16_wav(dest, seg, TARGET_SR)
        sr_rb, ch_rb, _nf_rb, rb_arr = _read_pcm16_wav(dest)
        metrics = _analyze_audio_authenticity(rb_arr, sr_rb)
        _assert_audio_metrics(name, metrics, expected_ch=1)
        generated_files[name] = {
            "file": name,
            "sha256": _sha256_file(dest),
            "bytes": dest.stat().st_size,
            "sample_rate": sr_rb,
            "num_channels": ch_rb,
            "duration_sec": metrics["duration_sec"],
            "source_start_sec": aec_start_s,
            "source_sample_rate": lpb_sr,
            "shared_export_gain_linear": round(aec_gain, 6),
            "shared_export_gain_db": round(20.0 * math.log10(aec_gain), 2),
            "rms_dbfs": metrics["rms_dbfs"],
            "peak_dbfs": metrics["peak_dbfs"],
            "top3_fft_bin_power_ratio": metrics["top3_fft_bin_power_ratio"],
            "non_pure_tone": metrics["non_pure_tone"],
            "is_synthetic": False,
            "render_class": "A_real_physical_recording",
            "dataset": ds_manifest["datasets"][ds_key]["dataset"],
            "license": "MIT/AS-IS",
            "attribution": "Microsoft AEC-Challenge ICASSP 2022 Blind Real Test Set (MIT/AS-IS)",
            "source_url": "https://github.com/microsoft/AEC-Challenge",
            "raw_source_url": ds_manifest["datasets"][ds_key]["source_url"],
            "source_note": note,
        }

    # 5. wpe_reverb_real.wav (1ch, 2.5 s)
    storm_grp = pd_groups["05_storm_sgmse_dereverb"]
    storm_input_url = next(t["source_url"] for t in storm_grp["tracks"] if t["key"] == "input_reverb")
    _export_toy_clip(
        "wpe_reverb_real.wav",
        [pd_dir / "05_storm_sgmse_dereverb" / "input_reverb.wav"],
        2.5,
        dataset_name="StoRM / SGMSE+ Official Reverberant Speech Input (SP-UHH)",
        license_str="Academic-Demo-Attribution",
        attribution=storm_grp["attribution"],
        source_url_page=storm_grp["resolved_demo_page_url"],
        raw_source_url=storm_input_url,
        source_note="2.5 s active reverberant speech excerpt from StoRM official demo page",
    )

    # 6. libriwasn_3phones_3ch.wav (3ch, 2.5 s, raw SRO preserved!)
    _export_toy_clip(
        "libriwasn_3phones_3ch.wav",
        [
            ds_dir / "libriwasn_phone1.wav",
            ds_dir / "libriwasn_phone2.wav",
            ds_dir / "libriwasn_phone3.wav",
        ],
        2.5,
        fixed_start_s=0.0,
        merge_mono_channels=True,
        sro_preserved=True,
        dataset_name="LibriWASN_200_0L session8 (3 Real Asynchronous Smartphones)",
        license_str="CC-BY-4.0",
        attribution="J. Schmalenstroeer et al. — LibriWASN Corpus (Zenodo 7960972, CC-BY-4.0)",
        source_url_page="https://zenodo.org/records/7960972",
        raw_source_url=ds_manifest["datasets"]["libriwasn_phone1"]["source_url"],
        source_note="First 2.5 s merged across Pixel7/Xiaomi/Pixel6a with exact sample indices (raw SRO preserved)",
    )

    # 7. ch12_pyramic_8ch.wav (uniform 8 channels from 48-ch Pyramic, 2.0 s, CC-BY-4.0)
    uniform_8ch = list(range(0, 48, 6))  # [0, 6, 12, 18, 24, 30, 36, 42]
    _export_toy_clip(
        "ch12_pyramic_8ch.wav",
        [ds_dir / "ch12_real_imaging.wav"],
        2.0,
        channels=uniform_8ch,
        dataset_name="Pyramic 48-ch MEMS Array Real Acoustic Imaging Recording (Uniform 8-ch Subset)",
        license_str="CC-BY-4.0",
        attribution="R. Scheibler et al. (EPFL LCAV) — Pyramic 48-ch Acoustic Array Dataset (Zenodo 1209563, CC-BY-4.0)",
        source_url_page="https://zenodo.org/records/1209563",
        raw_source_url=ds_manifest["datasets"]["ch12_real_imaging"]["source_url"],
        source_note=f"2.0 s active excerpt, uniformly decimated channels {uniform_8ch} from 48-ch Pyramic recording",
    )

    # 8. dregon_egonoise_4ch.wav (first 4 channels of 8-ch DREGON, 2.0 s, Inria-Academic-Open)
    _export_toy_clip(
        "dregon_egonoise_4ch.wav",
        [ds_dir / "dregon_robot_egonoise.wav"],
        2.0,
        channels=[0, 1, 2, 3],
        dataset_name="DREGON Free-Flight Quadcopter Ego-Noise + Speech (First 4-ch Subset)",
        license_str="Inria-Academic-Open",
        attribution="M. Strauss, P. Mordel, V. Miguet, A. Deleforge (Inria) — DREGON Dataset",
        source_url_page="https://dregon.inria.fr/",
        raw_source_url=ds_manifest["datasets"]["dregon_robot_egonoise"]["source_url"],
        source_note="2.0 s active excerpt, channels [0, 1, 2, 3] resampled from 44.1 kHz to 16 kHz",
    )

    # Remove stale WAVs not in canonical list
    for existing in sorted(out_dir.glob("*.wav")):
        if existing.name not in generated_files:
            existing.unlink()

    samples_list = [
        {k: v for k, v in meta.items() if k != "raw_source_url"}
        for _, meta in sorted(generated_files.items())
    ]

    manifest_obj = {
        "schema_version": "3.0",
        "generated_by": "scripts/prepare_v3_real_samples.py",
        "bundle_id": "masp_v3_micro_toys_real_samples",
        "sample_rate": TARGET_SR,
        "format": "WAV_PCM_16",
        "file_count": len(samples_list),
        "total_wav_bytes": sum(m["bytes"] for m in samples_list),
        "budget_bytes": TOY_BUDGET_BYTES,
        "samples": samples_list,
    }
    _atomic_write_text(out_dir / "MANIFEST.json", json.dumps(manifest_obj, ensure_ascii=False, indent=2) + "\n")

    notice_lines = [
        "THIRD-PARTY REAL AUDIO PROVENANCE & LICENSING NOTICE",
        "Bundle: micro_toys/real_samples/ (v3.0 Offline Micro-Toys Pack)",
        "Generated by: scripts/prepare_v3_real_samples.py",
        "Format: 16 kHz, 16-bit signed linear PCM WAV (zero synthetic speech, zero pure tones)",
        "",
    ]
    for idx, (fname, meta) in enumerate(sorted(generated_files.items()), start=1):
        notice_lines.extend([
            f"{idx:02d}. {fname}",
            f"    Dataset     : {meta['dataset']}",
            f"    License     : {meta['license']}",
            f"    Attribution : {meta['attribution']}",
            f"    Landing URL : {meta['source_url']}",
            f"    Source URL  : {meta['raw_source_url']}",
            f"    Excerpt     : {meta['num_channels']} ch, {meta['sample_rate']} Hz, {meta['duration_sec']} s "
            f"(start={meta['source_start_sec']} s, gain={meta['shared_export_gain_db']:+.2f} dB, rms={meta['rms_dbfs']} dBFS)",
            f"    SHA-256     : {meta['sha256']}",
            f"    Notes       : {meta['source_note']}",
            "",
        ])
    _atomic_write_text(out_dir / "NOTICE.txt", "\n".join(notice_lines))
    return manifest_obj


# ---------------------------------------------------------------------------
# Read-only idempotent verification (--check)
# ---------------------------------------------------------------------------
def _dir_total_bytes(directory: Path) -> int:
    total = 0
    for p in directory.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Forbidden symlink found under {directory}: {p}")
        if p.is_file():
            total += p.stat().st_size
    return total


def check_lab_bundle(out_dir: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = out_dir / "MANIFEST.json"
    notice_path = out_dir / "NOTICE.txt"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        return [f"Missing or invalid {manifest_path}"]
    if not notice_path.is_file() or notice_path.is_symlink():
        errors.append(f"Missing or invalid {notice_path}")

    raw_text = manifest_path.read_text(encoding="utf-8")
    if EXTERNAL_AUDIO_URL_RE.search(raw_text):
        errors.append(f"Forbidden external audio file URL detected inside {manifest_path}")

    try:
        manifest = _strict_load_json(manifest_path)
    except Exception as exc:
        return [f"Invalid JSON in {manifest_path}: {exc}"]

    if manifest.get("schema_version") != "3.0":
        errors.append(f"Unexpected schema_version in lab MANIFEST.json: {manifest.get('schema_version')!r}")
    if manifest.get("generated_by") != "scripts/prepare_v3_real_samples.py":
        errors.append(f"Unexpected generated_by in lab MANIFEST.json: {manifest.get('generated_by')!r}")

    labs = manifest.get("labs")
    if not isinstance(labs, dict) or set(labs.keys()) != set(KNOWN_LAB_IDS):
        errors.append(f"lab MANIFEST.json labs keys mismatch: got {sorted(labs.keys()) if isinstance(labs, dict) else type(labs)}")
    else:
        for lid, items in labs.items():
            if not isinstance(items, list) or not (2 <= len(items) <= 4):
                errors.append(f"labs.{lid} must contain 2..4 entries, got {len(items) if isinstance(items, list) else type(items)}")

    files_index = manifest.get("files_index")
    if not isinstance(files_index, dict) or set(files_index.keys()) != EXPECTED_LAB_WAVS:
        errors.append(
            f"lab MANIFEST.json files_index mismatch: expected {len(EXPECTED_LAB_WAVS)} exact WAVs, "
            f"got {len(files_index) if isinstance(files_index, dict) else 0}"
        )
        if not isinstance(files_index, dict):
            files_index = {}

    # Verify every file in labs entries matches files_index and disk SHA-256
    referenced_wavs: set[str] = set()
    if isinstance(labs, dict):
        for lid, items in labs.items():
            if not isinstance(items, list):
                continue
            for idx, item in enumerate(items):
                if item.get("is_synthetic") is not False:
                    errors.append(f"labs.{lid}[{idx}] must have is_synthetic=false")
                if "file" in item:
                    fn = item["file"]
                    referenced_wavs.add(fn)
                    if fn in files_index and item.get("sha256") != files_index[fn]["sha256"]:
                        errors.append(f"labs.{lid}[{idx}] sha256 mismatch vs files_index for {fn}")
                if isinstance(item.get("files"), dict):
                    sha_map = item.get("file_sha256") or {}
                    for role, fn in item["files"].items():
                        referenced_wavs.add(fn)
                        if fn in files_index and sha_map.get(role) != files_index[fn]["sha256"]:
                            errors.append(f"labs.{lid}[{idx}].file_sha256.{role} mismatch vs files_index for {fn}")

    disk_wavs = {p.name for p in out_dir.glob("*.wav")}
    if disk_wavs != set(files_index.keys()):
        errors.append(f"Disk WAVs mismatch files_index: disk-only={sorted(disk_wavs - set(files_index))}, index-only={sorted(set(files_index) - disk_wavs)}")
    if referenced_wavs != set(files_index.keys()):
        errors.append(f"Unreferenced WAVs in lab labs map: {sorted(set(files_index) - referenced_wavs)}")

    # Verify each WAV on disk
    for fname, meta in sorted(files_index.items()):
        p = out_dir / fname
        if not p.is_file() or p.is_symlink():
            errors.append(f"Missing or symlinked WAV: {p}")
            continue
        actual_sha = _sha256_file(p)
        if actual_sha != meta["sha256"]:
            errors.append(f"SHA-256 mismatch for {fname}: expected {meta['sha256']}, got {actual_sha}")
        if p.stat().st_size != meta["bytes"]:
            errors.append(f"Byte size mismatch for {fname}: expected {meta['bytes']}, got {p.stat().st_size}")
        try:
            sr, ch, _nf, arr = _read_pcm16_wav(p)
            metrics = _analyze_audio_authenticity(arr, sr)
            _assert_audio_metrics(f"lab/{fname}", metrics, expected_ch=int(meta["num_channels"]))
        except Exception as exc:
            errors.append(f"Audio verification failed for lab/{fname}: {exc}")

    try:
        total_bytes = _dir_total_bytes(out_dir)
        if total_bytes > LAB_BUDGET_BYTES:
            errors.append(f"Lab real_audio/ exceeds 10 MiB budget: {total_bytes:,} > {LAB_BUDGET_BYTES:,}")
    except Exception as exc:
        errors.append(str(exc))

    # Cross-check directly with scripts/labs/build_labs.py validator
    sys.path.insert(0, str(REPO_ROOT / "scripts" / "labs"))
    try:
        import build_labs  # type: ignore

        bl_errors, bl_wavs, bl_entries = build_labs._validate_real_audio_manifest(
            real_audio_dir=out_dir,
            out_dir=out_dir.parent,
        )
        errors.extend(bl_errors)
        if len(bl_wavs) != len(EXPECTED_LAB_WAVS):
            errors.append(f"build_labs validator saw {len(bl_wavs)} WAVs, expected {len(EXPECTED_LAB_WAVS)}")
        if bl_entries < 14:
            errors.append(f"build_labs validator saw only {bl_entries} entries")
    except Exception as exc:
        errors.append(f"Failed running build_labs._validate_real_audio_manifest: {exc}")

    return errors


def check_toy_bundle(out_dir: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = out_dir / "MANIFEST.json"
    notice_path = out_dir / "NOTICE.txt"
    if not manifest_path.is_file() or manifest_path.is_symlink():
        return [f"Missing or invalid {manifest_path}"]
    if not notice_path.is_file() or notice_path.is_symlink():
        errors.append(f"Missing or invalid {notice_path}")

    raw_text = manifest_path.read_text(encoding="utf-8")
    if EXTERNAL_AUDIO_URL_RE.search(raw_text):
        errors.append(f"Forbidden external audio file URL detected inside {manifest_path}")

    try:
        manifest = _strict_load_json(manifest_path)
    except Exception as exc:
        return [f"Invalid JSON in {manifest_path}: {exc}"]

    samples = manifest.get("samples")
    if not isinstance(samples, list) or len(samples) != 8:
        errors.append(f"micro_toys MANIFEST.json expected 8 samples, got {len(samples) if isinstance(samples, list) else 0}")
        samples = []

    expected_names = {
        "locata_t1_4ch.wav",
        "demand_omeeting_4ch.wav",
        "aec_dt_lpb.wav",
        "aec_dt_mic.wav",
        "wpe_reverb_real.wav",
        "libriwasn_3phones_3ch.wav",
        "ch12_pyramic_8ch.wav",
        "dregon_egonoise_4ch.wav",
    }
    listed_names = {s["file"] for s in samples if isinstance(s, dict) and "file" in s}
    disk_names = {p.name for p in out_dir.glob("*.wav")}
    if listed_names != expected_names:
        errors.append(f"micro_toys listed WAVs mismatch: {sorted(listed_names)} vs {sorted(expected_names)}")
    if disk_names != expected_names:
        errors.append(f"micro_toys disk WAVs mismatch: {sorted(disk_names)} vs {sorted(expected_names)}")

    for item in samples:
        fname = item["file"]
        if item.get("is_synthetic") is not False:
            errors.append(f"micro_toys/{fname}: is_synthetic must be false")
        p = out_dir / fname
        if not p.is_file() or p.is_symlink():
            errors.append(f"Missing or symlinked WAV: {p}")
            continue
        actual_sha = _sha256_file(p)
        if actual_sha != item["sha256"]:
            errors.append(f"SHA-256 mismatch for micro_toys/{fname}: expected {item['sha256']}, got {actual_sha}")
        if p.stat().st_size != item["bytes"]:
            errors.append(f"Byte size mismatch for micro_toys/{fname}: expected {item['bytes']}, got {p.stat().st_size}")
        try:
            sr, ch, _nf, arr = _read_pcm16_wav(p)
            metrics = _analyze_audio_authenticity(arr, sr)
            _assert_audio_metrics(f"micro_toys/{fname}", metrics, expected_ch=int(item["num_channels"]))
        except Exception as exc:
            errors.append(f"Audio verification failed for micro_toys/{fname}: {exc}")

    try:
        total_bytes = _dir_total_bytes(out_dir)
        if total_bytes > TOY_BUDGET_BYTES:
            errors.append(f"micro_toys/real_samples/ exceeds 3 MiB budget: {total_bytes:,} > {TOY_BUDGET_BYTES:,}")
    except Exception as exc:
        errors.append(str(exc))

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help=f"Path to v3 real-audio cache directory (default: {DEFAULT_CACHE_DIR})",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only idempotent verification of both real-audio bundles without writing files.",
    )
    args = parser.parse_args()

    if not args.check:
        lab_manifest = build_lab_real_audio(args.cache_dir, LAB_OUT_DIR)
        toy_manifest = build_toy_real_samples(args.cache_dir, TOY_OUT_DIR)
        print(
            f"Built lab real_audio/: {lab_manifest['file_count']} WAVs "
            f"({lab_manifest['total_wav_bytes'] / (1024 * 1024):.2f} MiB WAVs, "
            f"{_dir_total_bytes(LAB_OUT_DIR) / (1024 * 1024):.2f} MiB total)"
        )
        print(
            f"Built micro_toys/real_samples/: {toy_manifest['file_count']} WAVs "
            f"({toy_manifest['total_wav_bytes'] / (1024 * 1024):.2f} MiB WAVs, "
            f"{_dir_total_bytes(TOY_OUT_DIR) / (1024 * 1024):.2f} MiB total)"
        )

    errors = check_lab_bundle(LAB_OUT_DIR) + check_toy_bundle(TOY_OUT_DIR)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    lab_total = _dir_total_bytes(LAB_OUT_DIR)
    toy_total = _dir_total_bytes(TOY_OUT_DIR)
    print(
        f"CHECK PASSED: assets/readme/lab/real_audio/ ({len(EXPECTED_LAB_WAVS)} WAVs, {lab_total:,} bytes = "
        f"{lab_total / (1024 * 1024):.2f} MiB <= 10.00 MiB) & "
        f"micro_toys/real_samples/ (8 WAVs, {toy_total:,} bytes = "
        f"{toy_total / (1024 * 1024):.2f} MiB <= 3.00 MiB)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
