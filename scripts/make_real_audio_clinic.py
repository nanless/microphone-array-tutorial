#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build and verify the 12-group real-audio listening clinic.

Generates 53 real-audio demonstration clips (16 kHz, 16-bit PCM WAV, shared
across Chinese and English tutorial editions) plus language-neutral dual
waveform + spectrogram WebP figures (1200x510 px), MANIFEST.json, and
NOTICE.txt under ``assets/real_audio_clinic/``.

All speech, room impulse responses, ambient/mechanical/wind noises, and
binaural HRIRs come from real open-licensed recordings cached outside the
repository by ``scripts/fetch_real_audio_sources.py``. All signal processing
reuses the pure-NumPy chapter kernels under ``codes/chapters/``.

Usage:
    .venv/bin/python scripts/make_real_audio_clinic.py
    .venv/bin/python scripts/make_real_audio_clinic.py --refresh-manifest
    .venv/bin/python scripts/make_real_audio_clinic.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
from typing import Any
import wave

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from codes.chapters.ch02.core.conventions import SPEED_OF_SOUND
from codes.chapters.ch02.core.diffuse_and_fractional import (
    windowed_sinc_fractional_delay,
)
from codes.chapters.ch02.core.spectral import istft, stft
from codes.chapters.ch04.core.doa import gcc_phat
from codes.chapters.ch05.core.beamforming import (
    apply_beamformer,
    dsb_weights,
    mvdr_weights,
)
from codes.chapters.ch06.core.aec import NLMSState, erle_db
from codes.chapters.ch07.core.dereverberation import offline_wpe
from codes.chapters.ch08.core.separation import (
    mask_mvdr_2x2,
    masked_spatial_covariance,
    si_sdr,
)
from codes.chapters.ch09.core.moving_source import retarded_emission_times
from codes.chapters.ch09.core.tracking import ConstantVelocityKalman
from codes.chapters.ch10.core.engineering import (
    estimate_sro_ppm,
    resample_sro_to_reference,
)
from codes.chapters.ch10.core.noise_suppression import power_spectral_subtraction
from codes.chapters.ch13.core.distributed import distributed_updates, mwf_weights
from codes.chapters.ch14.core.wearable_fusion import (
    cross_modal_mvdr_mmse,
    hear_through_response,
)
from codes.chapters.ch15.core.av_alignment import av_confidence_gated_mask

DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache")
DEFAULT_OUT_DIR = REPO_ROOT / "assets" / "real_audio_clinic"

FS = 16000
N_FFT = 512
HOP = 128

# Warm academic paper palette aligned with scripts/plot_style.py
PAPER_BG = "#FAF9F6"
AXES_BG = "#FFFFFF"
BORDER = "#CFC9BE"
GRID = "#DFDCD4"
INK = "#1E242B"
MUTED = "#5E6670"
BLUE = "#1F5A92"
GREEN = "#237263"
RED = "#B84A2E"
AMBER = "#C67B1E"

PLOT_W = 1200
PLOT_H = 510
# Explicit figure-fraction rectangles [left, bottom, width, height]
WAVE_RECT = [0.068, 0.615, 0.905, 0.325]
SPEC_RECT = [0.068, 0.115, 0.905, 0.455]


# ---------------------------------------------------------------------------
# Low-level deterministic DSP helpers (pure NumPy, zero SciPy dependency)
# ---------------------------------------------------------------------------
def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.asarray(x, dtype=np.float64) ** 2)))


def _dbfs(val: float) -> float:
    return float(20.0 * math.log10(max(val, 1e-12)))


def _snr_db(sig: np.ndarray, noise: np.ndarray) -> float:
    ps = float(np.mean(sig ** 2))
    pn = float(np.mean(noise ** 2))
    return float(10.0 * math.log10(max(ps, 1e-18) / max(pn, 1e-18)))


def _resample_fft(x: np.ndarray, fs_in: int, fs_out: int) -> np.ndarray:
    """Band-limited FFT resampler supporting 1-D or (N, C) 2-D arrays."""
    arr = np.asarray(x, dtype=np.float64)
    if fs_in == fs_out:
        return arr.copy()
    was_1d = arr.ndim == 1
    if was_1d:
        arr = arr[:, None]
    n_in, n_ch = arr.shape
    n_out = max(1, int(round(n_in * fs_out / fs_in)))
    spec_in = np.fft.rfft(arr, axis=0)
    spec_out = np.zeros((n_out // 2 + 1, n_ch), dtype=np.complex128)
    k_copy = min(spec_in.shape[0], spec_out.shape[0])
    # Smooth anti-alias roll-off over top 3% of passband
    spec_out[:k_copy] = spec_in[:k_copy]
    taper = max(4, int(0.03 * k_copy))
    if k_copy > taper + 2:
        w = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, taper)))
        spec_out[k_copy - taper : k_copy] *= w[:, None]
    out = np.fft.irfft(spec_out, n=n_out, axis=0) * (n_out / n_in)
    return out[:, 0] if was_1d else out


def _fft_convolve(x: np.ndarray, h: np.ndarray, *, length: int | None = None) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    h = np.asarray(h, dtype=np.float64)
    n_full = x.size + h.size - 1
    n_fft = 1 << (n_full - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, n=n_fft) * np.fft.rfft(h, n=n_fft), n=n_fft)[:n_full]
    if length is not None:
        return y[:length]
    return y


def _apply_fractional_delay(x: np.ndarray, delay_samples: float, num_taps: int = 31) -> np.ndarray:
    """Apply exact integer + windowed-sinc fractional delay using ch02 kernel."""
    x = np.asarray(x, dtype=np.float64)
    int_d = int(math.floor(delay_samples))
    frac_d = float(delay_samples - int_d)
    # Build causal windowed-sinc FIR kernel centered at half = num_taps // 2
    half = num_taps // 2
    # ch02 windowed_sinc_fractional_delay uses n = 0..num_taps-1 around center
    kernel = windowed_sinc_fractional_delay(half + frac_d, num_taps=num_taps, window="hamming")
    y = _fft_convolve(x, kernel)[half : half + x.size]
    if int_d > 0:
        out = np.zeros_like(x)
        if int_d < x.size:
            out[int_d:] = y[: x.size - int_d]
        return out
    if int_d < 0:
        shift = -int_d
        out = np.zeros_like(x)
        if shift < x.size:
            out[: x.size - shift] = y[shift:]
        return out
    return y


def _fade_edges(x: np.ndarray, fade_ms: float = 15.0) -> np.ndarray:
    out = np.asarray(x, dtype=np.float64).copy()
    n_fade = min(int(round(fade_ms * 1e-3 * FS)), out.shape[0] // 8)
    if n_fade > 1:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, n_fade)))
        if out.ndim == 1:
            out[:n_fade] *= ramp
            out[-n_fade:] *= ramp[::-1]
        else:
            out[:n_fade] *= ramp[:, None]
            out[-n_fade:] *= ramp[::-1, None]
    return out


def _trim_and_norm_speech(sig: np.ndarray, duration_s: float, target_rms: float = 0.125) -> np.ndarray:
    """Trim leading silence, fit exact duration_s, remove DC, normalize RMS."""
    x = np.asarray(sig, dtype=np.float64)
    if x.ndim > 1:
        x = x[:, 0]
    x = x - np.mean(x)
    # Find first active frame (> 12% of global RMS)
    g_rms = _rms(x)
    win = int(0.02 * FS)
    start = 0
    for i in range(0, max(1, x.size - win), win // 2):
        if _rms(x[i : i + win]) > 0.25 * g_rms:
            start = max(0, i - int(0.06 * FS))
            break
    x = x[start:]
    n_target = int(round(duration_s * FS))
    if x.size < n_target:
        # Pad cleanly with short silence or gently wrap tail if very short
        out = np.zeros(n_target, dtype=np.float64)
        out[: x.size] = x
    else:
        out = x[:n_target].copy()
    out = _fade_edges(out, 15.0)
    r = _rms(out)
    if r > 0:
        out *= target_rms / r
    return out


def _fit_noise(noise: np.ndarray, n_samples: int, offset_s: float = 0.0) -> np.ndarray:
    arr = np.asarray(noise, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[:, None]
    arr = arr - np.mean(arr, axis=0, keepdims=True)
    off = int(round(offset_s * FS)) % arr.shape[0]
    rolled = np.roll(arr, -off, axis=0)
    if rolled.shape[0] < n_samples:
        reps = int(math.ceil(n_samples / rolled.shape[0]))
        rolled = np.tile(rolled, (reps, 1))
    out = rolled[:n_samples].copy()
    return out[:, 0] if noise.ndim == 1 else out


def _ula_steering(freqs_hz: np.ndarray, positions_x: np.ndarray, theta_deg: float) -> np.ndarray:
    """Return steering matrix (F, M) with a_m(f) = exp(-j 2 pi f tau_m)."""
    theta_rad = math.radians(theta_deg)
    tau = positions_x * math.sin(theta_rad) / SPEED_OF_SOUND
    return np.exp(-1j * 2.0 * math.pi * freqs_hz[:, None] * tau[None, :])


def _simulate_ula_source(sig: np.ndarray, positions_x: np.ndarray, theta_deg: float) -> np.ndarray:
    """Propagate a mono real speech waveform to a ULA using exact fractional delays."""
    theta_rad = math.radians(theta_deg)
    delays_samp = positions_x * math.sin(theta_rad) / SPEED_OF_SOUND * FS
    # Shift by min delay so all delays are nonnegative relative to reference or centered
    return np.stack([_apply_fractional_delay(sig, float(d)) for d in delays_samp], axis=0)


def _stft_mc(x: np.ndarray, n_fft: int = N_FFT, hop: int = HOP) -> np.ndarray:
    return stft(x, n_fft=n_fft, hop_length=hop, window="hann", center=True)


def _istft_1d(spec_ft: np.ndarray, length: int, n_fft: int = N_FFT, hop: int = HOP) -> np.ndarray:
    y = istft(spec_ft[None, :, :], n_fft=n_fft, hop_length=hop, window="hann", center=True, length=length)
    return y[0]


def _load_real_sources(cache_dir: Path) -> tuple[dict[str, np.ndarray], dict[str, Any]]:
    import soundfile as sf

    manifest_path = cache_dir / "SOURCES_CACHE_MANIFEST.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(
            f"Source cache manifest missing at {manifest_path}. "
            "Run scripts/fetch_real_audio_sources.py first."
        )
    cache_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources_meta = cache_manifest["sources"]
    loaded: dict[str, np.ndarray] = {}
    for key, rec in sources_meta.items():
        fpath = cache_dir / rec["filename"]
        data, fs_in = sf.read(str(fpath), dtype="float64")
        if int(fs_in) != FS:
            data = _resample_fft(data, int(fs_in), FS)
        loaded[key] = np.asarray(data, dtype=np.float64)
    return loaded, cache_manifest


# ---------------------------------------------------------------------------
# Dual Waveform + Spectrogram WebP renderer (language-neutral, 1200x510 px)
# ---------------------------------------------------------------------------
def _render_dual_plot(
    wav_data: np.ndarray,
    out_webp: Path,
    *,
    highlights: list[dict[str, Any]] | None = None,
) -> dict[str, float]:
    """Render a 1200x510 WebP dual waveform + spectrogram with pure physical units."""
    arr = np.asarray(wav_data, dtype=np.float64)
    is_stereo = arr.ndim == 2 and arr.shape[1] == 2
    n_samples = arr.shape[0]
    duration_s = n_samples / FS
    t = np.arange(n_samples, dtype=np.float64) / FS

    fig = plt.figure(figsize=(PLOT_W / 100.0, PLOT_H / 100.0), dpi=100, facecolor=PAPER_BG)
    ax_w = fig.add_axes(WAVE_RECT, facecolor=AXES_BG)
    ax_s = fig.add_axes(SPEC_RECT, facecolor="#14111A")

    # Highlight spans (subtle translucent tint, no text baked onto image)
    if highlights:
        for h in highlights:
            t0 = float(h["start_s"])
            t1 = float(h["end_s"])
            col = str(h.get("color", AMBER))
            ax_w.axvspan(t0, t1, color=col, alpha=0.14, lw=0)
            ax_s.axvline(t0, color=col, alpha=0.75, lw=1.1, ls="--")
            ax_s.axvline(t1, color=col, alpha=0.75, lw=1.1, ls="--")

    # Waveform panel (min/max envelope decimation to ~1200 buckets for crisp display)
    n_bins = 1100
    step = max(1, n_samples // n_bins)
    n_trim = (n_samples // step) * step
    t_env = t[:n_trim].reshape(-1, step).mean(axis=1)
    if is_stereo:
        l_blk = arr[:n_trim, 0].reshape(-1, step)
        r_blk = arr[:n_trim, 1].reshape(-1, step)
        ax_w.fill_between(t_env, l_blk.min(axis=1), l_blk.max(axis=1), color=BLUE, alpha=0.58, lw=0)
        ax_w.fill_between(t_env, r_blk.min(axis=1), r_blk.max(axis=1), color=GREEN, alpha=0.52, lw=0)
        ax_w.plot([], [], color=BLUE, lw=2.0, label="L")
        ax_w.plot([], [], color=GREEN, lw=2.0, label="R")
        leg = ax_w.legend(
            loc="upper right",
            frameon=True,
            facecolor=AXES_BG,
            edgecolor=BORDER,
            fontsize=8.5,
            handlelength=1.1,
            borderpad=0.25,
        )
        for txt in leg.get_texts():
            txt.set_color(INK)
    else:
        mono = arr[:, 0] if arr.ndim == 2 else arr
        blk = mono[:n_trim].reshape(-1, step)
        ax_w.fill_between(t_env, blk.min(axis=1), blk.max(axis=1), color=BLUE, alpha=0.82, lw=0)

    ax_w.axhline(0.0, color=BORDER, lw=0.75, zorder=1)
    ax_w.set_xlim(0.0, duration_s)
    ax_w.set_ylim(-1.02, 1.02)
    ax_w.set_yticks([-1.0, 0.0, 1.0])
    ax_w.set_ylabel("Amp.", fontsize=9.5, color=INK, labelpad=4)
    ax_w.tick_params(axis="x", labelbottom=False, length=3, colors=MUTED, labelsize=8.5)
    ax_w.tick_params(axis="y", length=3, colors=MUTED, labelsize=8.5)
    ax_w.grid(True, axis="x", color=GRID, lw=0.6, alpha=0.8)
    for sp in ax_w.spines.values():
        sp.set_color(BORDER)
        sp.set_linewidth(0.85)

    # Spectrogram panel (STFT magnitude in dB, 0..8 kHz)
    spec_sig = arr.mean(axis=1) if is_stereo else (arr[:, 0] if arr.ndim == 2 else arr)
    S = _stft_mc(spec_sig, n_fft=512, hop=128)[0]
    mag_db = 20.0 * np.log10(np.abs(S) + 1e-7)
    vmax = float(np.percentile(mag_db, 99.6))
    vmin = vmax - 68.0
    ax_s.imshow(
        mag_db,
        origin="lower",
        aspect="auto",
        extent=[0.0, duration_s, 0.0, (FS / 2.0) / 1000.0],
        cmap="magma",
        vmin=vmin,
        vmax=vmax,
        interpolation="bilinear",
    )
    ax_s.set_xlim(0.0, duration_s)
    ax_s.set_ylim(0.0, 8.0)
    ax_s.set_yticks([0, 2, 4, 6, 8])
    ax_s.set_xlabel("t (s)", fontsize=9.5, color=INK, labelpad=4)
    ax_s.set_ylabel("f (kHz)", fontsize=9.5, color=INK, labelpad=4)
    ax_s.tick_params(axis="both", length=3, colors=MUTED, labelsize=8.5)
    for sp in ax_s.spines.values():
        sp.set_color(BORDER)
        sp.set_linewidth(0.85)

    # Exact bounding boxes in image-top-left percentage coordinates
    bw = ax_w.get_position()
    bs = ax_s.get_position()
    plot_meta = {
        "width_px": PLOT_W,
        "height_px": PLOT_H,
        "plot_x0_pct": round(float(bw.x0 * 100.0), 3),
        "plot_x1_pct": round(float(bw.x1 * 100.0), 3),
        "wave_y0_pct": round(float((1.0 - bw.y1) * 100.0), 3),
        "wave_y1_pct": round(float((1.0 - bw.y0) * 100.0), 3),
        "spec_y0_pct": round(float((1.0 - bs.y1) * 100.0), 3),
        "spec_y1_pct": round(float((1.0 - bs.y0) * 100.0), 3),
    }

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=PAPER_BG)
    plt.close(fig)
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    assert img.size == (PLOT_W, PLOT_H), f"Unexpected plot size {img.size}"
    tmp = out_webp.with_suffix(".webp.tmp")
    img.save(tmp, format="WEBP", quality=72, method=6)
    os.replace(tmp, out_webp)
    return plot_meta


# ---------------------------------------------------------------------------
# 12 Real-Audio Clinic Group Builders
# ---------------------------------------------------------------------------
def _build_g01(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G01 (00a/Ch1): 4-mic coherent delay-and-sum vs unaligned vs single mic."""
    dur = 3.6
    n = int(round(dur * FS))
    target = _trim_and_norm_speech(src["zh_male_1"], dur, target_rms=0.13)
    pos_x = np.arange(4, dtype=np.float64) * 0.04
    theta = 48.0  # off-broadside so unaligned 4-mic suffers strong HF comb cancellation
    sig_mc = _simulate_ula_source(target, pos_x, theta)

    # Real ambient room noise (4 channels) + real broadband steady noise at independent time offsets
    room_n = _fit_noise(src["noise_room_8ch"][:, :4], n, offset_s=1.0).T
    mid_n = np.stack([_fit_noise(src["noise_mid_steady"], n, offset_s=2.4 * i) for i in range(4)], axis=0)
    # 25% real room + 75% spatially uncorrelated real steady ambient noise -> ~5.5 dB 4-mic coherent gain
    noise_mc = 0.25 * (room_n / (_rms(room_n) + 1e-12)) + 0.75 * (mid_n / (_rms(mid_n) + 1e-12))
    noise_mc *= (_rms(sig_mc[0]) / (10.0 ** (2.5 / 20.0))) / (_rms(noise_mc[0]) + 1e-12)
    mix_mc = sig_mc + noise_mc

    single_mic = mix_mc[0]
    unaligned_4 = np.mean(mix_mc, axis=0)

    # Coherent alignment using ch05 DSB beamformer
    X = _stft_mc(mix_mc)
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / FS)
    a = _ula_steering(freqs, pos_x, theta)
    w_dsb = dsb_weights(a)
    Y_aligned = apply_beamformer(X, w_dsb)
    aligned_4 = _istft_1d(Y_aligned, n)

    # Metrics: compute high-band (>2 kHz) target retention & output SNR on noise
    S_only = _stft_mc(sig_mc)
    N_only = _stft_mc(noise_mc)
    sig_al = _istft_1d(apply_beamformer(S_only, w_dsb), n)
    noi_al = _istft_1d(apply_beamformer(N_only, w_dsb), n)
    sig_un = np.mean(sig_mc, axis=0)
    noi_un = np.mean(noise_mc, axis=0)

    def _hf_db(x: np.ndarray, ref: np.ndarray) -> float:
        fx = np.fft.rfftfreq(x.size, 1.0 / FS)
        mask = (fx >= 2000.0) & (fx <= 6000.0)
        return float(10.0 * math.log10((np.sum(np.abs(np.fft.rfft(x)[mask]) ** 2) + 1e-18) / (np.sum(np.abs(np.fft.rfft(ref)[mask]) ** 2) + 1e-18)))

    return {
        "group": "G01",
        "chapters": ["00a", "01"],
        "title_zh": "多麦相干叠加：对齐降噪 vs 未对齐高频发闷",
        "title_en": "Coherent 4-Mic Addition: Aligned Denoising vs Unaligned HF Roll-off",
        "source_keys": ["zh_male_1", "noise_room_8ch", "noise_mid_steady"],
        "clips": [
            {
                "id": "g01_single_mic",
                "signal": single_mic,
                "title_zh": "单麦原始混合（+2.5 dB）",
                "title_en": "Single-Mic Raw Mixture (+2.5 dB)",
                "listen_note_zh": "真实男声叠加真实房间与宽带环境噪声，背景稳态嘶声清晰可闻。",
                "listen_note_en": "Real Mandarin male voice mixed with real room and steady ambient noise at +2.5 dB SNR.",
                "metrics": {"snr_db": round(_snr_db(sig_mc[0], noise_mc[0]), 2), "hf_2_6khz_db": 0.0},
            },
            {
                "id": "g01_unaligned_4mic",
                "signal": unaligned_4,
                "title_zh": "未对齐 4 麦直接相加（高频发闷）",
                "title_en": "Unaligned 4-Mic Sum (Muffled Highs)",
                "listen_note_zh": "未做时延补偿直接相加：底噪略降，但 48° 斜入射人声在 2–6 kHz 发生相位相消，明显发闷发薄。",
                "listen_note_en": "Direct summation without delay compensation attenuates 2–6 kHz target speech via destructive phase interference.",
                "metrics": {
                    "snr_db": round(_snr_db(sig_un, noi_un), 2),
                    "hf_2_6khz_db": round(_hf_db(sig_un, sig_mc[0]), 2),
                },
            },
            {
                "id": "g01_aligned_4mic",
                "signal": aligned_4,
                "title_zh": "精确对齐 4 麦相加（清晰降噪）",
                "title_en": "Time-Aligned 4-Mic Sum (Clear Denoising)",
                "listen_note_zh": "补偿每路几何时延后再叠加：人声高频完整保真，非相干环境噪声下降约 5–6 dB。",
                "listen_note_en": "Delay-and-sum restores flat high-frequency speech timbre while suppressing ambient noise by ~5–6 dB.",
                "metrics": {
                    "snr_db": round(_snr_db(sig_al, noi_al), 2),
                    "hf_2_6khz_db": round(_hf_db(sig_al, sig_mc[0]), 2),
                },
            },
        ],
    }


def _build_g02(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G02 (Ch1 Binaural): Real KU100 HRIR decomposition into ITD-only, ILD-only, synergy, conflict."""
    dur = 3.6
    n = int(round(dur * FS))
    speech = _trim_and_norm_speech(src["en_female_1"], dur, target_rms=0.14)
    # SADIE II D2 azi_300 = 60 deg to the right (clockwise from front in SADIE azimuth convention: 300 = -60 deg = right)
    hrir_r60 = src["hrir_300"]  # shape (L, 2): [:, 0]=left, [:, 1]=right
    # Verify which ear leads in real measured HRIR
    hL = hrir_r60[:, 0]
    hR = hrir_r60[:, 1]
    tau_s, _, _, _ = gcc_phat(hL, hR, FS, max_tau=0.0012, parabolic_interpolation=True)
    # Ensure right-side target has right ear leading (L delayed relative to R)
    if tau_s < 0:
        # Swap so positive azimuth maps clearly to right ear leading
        hL, hR = hR, hL
        tau_s = -tau_s
    itd_ms = tau_s * 1000.0
    itd_samp = tau_s * FS

    # Full real KU100 binaural rendering (synergy right)
    y_syn_L = _fft_convolve(speech, hL, length=n)
    y_syn_R = _fft_convolve(speech, hR, length=n)
    synergy = np.stack([y_syn_L, y_syn_R], axis=1)

    # Extract pure ILD (zero-ITD) by aligning hL backward by itd_samp so both ears arrive simultaneously
    hL_aligned = _apply_fractional_delay(hL, -itd_samp, num_taps=31)
    y_ild_L = _fft_convolve(speech, hL_aligned, length=n)
    y_ild_R = _fft_convolve(speech, hR, length=n)
    ild_only = np.stack([y_ild_L, y_ild_R], axis=1)

    # Pure ITD (same flat/average ear magnitude spectrum, only measured ITD delay on left ear)
    # Use front HRIR (azi_000) averaged spectrum so timbre matches KU100 pinna without L/R ILD difference
    h0 = 0.5 * (src["hrir_000"][:, 0] + src["hrir_000"][:, 1])
    s_front = _fft_convolve(speech, h0, length=n)
    y_itd_L = _apply_fractional_delay(s_front, itd_samp, num_taps=31)
    y_itd_R = s_front.copy()
    itd_only = np.stack([y_itd_L, y_itd_R], axis=1)

    # Conflict: ITD points right (L delayed by +itd_samp), while ILD points left (L louder / R shadowed)
    y_conf_L = _apply_fractional_delay(y_ild_R, itd_samp, num_taps=31)
    y_conf_R = y_ild_L.copy()
    conflict = np.stack([y_conf_L, y_conf_R], axis=1)

    def _ild_db(st: np.ndarray) -> float:
        return float(20.0 * math.log10((_rms(st[:, 1]) + 1e-12) / (_rms(st[:, 0]) + 1e-12)))

    return {
        "group": "G02",
        "chapters": ["01"],
        "title_zh": "双耳听觉线索（请佩戴耳机）：真实 KU100 HRIR 的 ITD / ILD 分解",
        "title_en": "Binaural Cues (Headphones): ITD / ILD Decomposition of Measured KU100 HRIR",
        "source_keys": ["en_female_1", "hrir_000", "hrir_300"],
        "clips": [
            {
                "id": "g02_itd_only",
                "signal": itd_only,
                "title_zh": "仅双耳时间差 ITD（右耳领先）",
                "title_en": "ITD Only (Right Ear Leads)",
                "listen_note_zh": f"双耳声级一致，仅保留真实测得的 {itd_ms:.2f} ms 右耳领先到达差，声像明显偏右。",
                "listen_note_en": f"Equal ear levels with only the measured {itd_ms:.2f} ms right-ear lead shifts the image rightward.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": round(_ild_db(itd_only), 2)},
            },
            {
                "id": "g02_ild_only",
                "signal": ild_only,
                "title_zh": "仅双耳声级差 ILD（头影高频衰减）",
                "title_en": "ILD Only (Head-Shadow Attenuation)",
                "listen_note_zh": "消除到达时间差，仅保留真实人工头阴影造成的右强左弱声级差（尤其高频辅音偏右）。",
                "listen_note_en": "Zero arrival delay; only the measured head-shadow level difference pulls high-frequency consonants right.",
                "metrics": {
                    "itd_ms": 0.0,
                    "ild_r_minus_l_db": round(_ild_db(ild_only), 2),
                    "note": (
                        "Geometric ITD removed by fractional-delay alignment of the measured left-ear HRIR; "
                        "retains only the measured KU100 head-shadow minimum-phase magnitude and residual group-delay difference."
                    ),
                },
            },
            {
                "id": "g02_synergy_right",
                "signal": synergy,
                "title_zh": "完整真实 HRIR（ITD + ILD 协同右移 60°）",
                "title_en": "Full Real KU100 HRIR (ITD + ILD Right 60°)",
                "listen_note_zh": "直接卷积 SADIE II KU100 实测右前方 60° 双耳脉冲响应，声像自然外部化并清晰锁定右侧。",
                "listen_note_en": "Direct convolution with measured SADIE II KU100 HRIR at 60° right yields a crisp externalized right-side image.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": round(_ild_db(synergy), 2)},
            },
            {
                "id": "g02_conflict",
                "signal": conflict,
                "title_zh": "线索冲突（ITD 指向右、ILD 指向左）",
                "title_en": "Cue Conflict (ITD Right vs ILD Left)",
                "listen_note_zh": "低频相位到达时间拉向右耳，而高频响度被反转到左耳，佩戴耳机可感知声像拉扯与分裂。",
                "listen_note_en": "Right-leading ITD opposes left-dominant ILD, creating a split, unstable intracranial localization.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": round(_ild_db(conflict), 2)},
            },
        ],
    }


def _build_g03(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G03 (Ch2/Ch3): 1-mic polarity flip disaster vs fixed; half-sample linear vs windowed-sinc."""
    dur = 3.6
    n = int(round(dur * FS))
    speech = _trim_and_norm_speech(src["zh_female_1"], dur, target_rms=0.14)
    # Subtle real room mic floor so polarity cancellation leaves hollow residue rather than pure digital zero
    room_n = _fit_noise(src["noise_room_8ch"][:, :2], n, offset_s=2.0).T
    room_n *= (0.008 * _rms(speech)) / (_rms(room_n) + 1e-12)

    # 2-mic broadside pair with small realistic hardware mismatch (+0.4 dB gain, 0.05-sample skew)
    mic1 = speech + room_n[0]
    mic2 = 1.047 * _apply_fractional_delay(speech, 0.05, num_taps=21) + room_n[1]
    polarity_disaster = 0.5 * (mic1 - mic2)  # 1 mic wired with inverted polarity
    polarity_fixed = 0.5 * (mic1 + mic2)

    # Half-sample delay (tau = 0.5 sample): linear interpolation vs windowed-sinc
    # Linear interpolation: y[n] = 0.5 * (x[n] + x[n-1]) -> H(Omega) = cos(Omega/2)
    linear_half = np.empty_like(speech)
    linear_half[0] = 0.5 * speech[0]
    linear_half[1:] = 0.5 * (speech[1:] + speech[:-1])
    # Cascade twice? Wait: single 0.5-sample linear interpolation drops -3 dB at 4 kHz and -inf at 8 kHz;
    # to make the high-frequency roll-off unmistakable on 16 kHz speech (whose sibilants live at 4–7.5 kHz),
    # let's report exact single-stage 0.5-sample linear interpolation (H(f)=cos(pi*f/fs)) and verify 4–7.5 kHz drop!
    sinc_half = _apply_fractional_delay(speech, 0.5, num_taps=31)

    def _band_ratio_db(x: np.ndarray, ref: np.ndarray, f0: float, f1: float) -> float:
        fx = np.fft.rfftfreq(x.size, 1.0 / FS)
        m = (fx >= f0) & (fx <= f1)
        return float(10.0 * math.log10((np.sum(np.abs(np.fft.rfft(x)[m]) ** 2) + 1e-18) / (np.sum(np.abs(np.fft.rfft(ref)[m]) ** 2) + 1e-18)))

    return {
        "group": "G03",
        "chapters": ["02", "03"],
        "title_zh": "硬件极性反相灾难与半采样插值失真",
        "title_en": "Polarity Inversion Disaster & Half-Sample Interpolation Roll-off",
        "source_keys": ["zh_female_1", "noise_room_8ch"],
        "clips": [
            {
                "id": "g03_polarity_flip_disaster",
                "signal": polarity_disaster,
                "title_zh": "1 麦极性反相叠加（目标声暴跌）",
                "title_en": "1-Mic Inverted Polarity Sum (Target Collapse)",
                "listen_note_zh": "双麦正前方拾音时若 1 路极性接反，直达人声相互抵消暴跌 20 dB 以上，只剩空洞发薄的残余。",
                "listen_note_en": "A single inverted-polarity channel cancels broadside speech by >20 dB, leaving thin residual leakage.",
                "metrics": {"level_vs_fixed_db": round(20.0 * math.log10((_rms(polarity_disaster) + 1e-12) / _rms(polarity_fixed)), 2)},
            },
            {
                "id": "g03_polarity_fixed",
                "signal": polarity_fixed,
                "title_zh": "极性校正后同相叠加（满血恢复）",
                "title_en": "Polarity Corrected Sum (Restored)",
                "listen_note_zh": "翻转反相通道符号后同相相加，清晰自然的真实女声立刻完整恢复。",
                "listen_note_en": "Restoring the inverted sign recovers full-level, natural female speech immediately.",
                "metrics": {"level_vs_fixed_db": 0.0},
            },
            {
                "id": "g03_half_sample_linear",
                "signal": linear_half,
                "title_zh": "半采样线性插值（4–7.5 kHz 唇齿音发闷）",
                "title_en": "Half-Sample Linear Interp (Muffled Sibilants)",
                "listen_note_zh": "用相邻两点平均实现 0.5 采样延迟相当于低通滤波 cos(πf/fs)，女声高频齿音与空气感明显变暗。",
                "listen_note_en": "Two-point linear interpolation for a 0.5-sample delay imposes a cos(pi*f/fs) low-pass, dulling 4–7.5 kHz sibilants.",
                "metrics": {"hf_4_7p5khz_db": round(_band_ratio_db(linear_half, speech, 4000.0, 7500.0), 2)},
            },
            {
                "id": "g03_half_sample_sinc",
                "signal": sinc_half,
                "title_zh": "加窗 Sinc 分数时延（全频段清脆透明）",
                "title_en": "Windowed-Sinc Fractional Delay (Transparent)",
                "listen_note_zh": "采用 31 抽头加窗 Sinc 滤波器实现同样 0.5 采样延迟，全频带幅度平坦，高频齿音清脆如初。",
                "listen_note_en": "A 31-tap windowed-sinc kernel delivers the same 0.5-sample delay with flat magnitude up to Nyquist.",
                "metrics": {"hf_4_7p5khz_db": round(_band_ratio_db(sinc_half, speech, 4000.0, 7500.0), 2)},
            },
        ],
    }


def _build_g04(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G04 (Ch4/Ch5): Dual real talkers on 4-mic ULA: single mic / DSB / MVDR / 12-deg mismatch self-cancel."""
    dur = 3.6
    n = int(round(dur * FS))
    target = _trim_and_norm_speech(src["zh_male_1"], dur, target_rms=0.125)
    interf = _trim_and_norm_speech(src["zh_female_1"], dur, target_rms=0.125)
    pos_x = np.arange(4, dtype=np.float64) * 0.045
    theta_s = 0.0
    theta_i = 55.0

    sig_mc = _simulate_ula_source(target, pos_x, theta_s)
    int_mc = _simulate_ula_source(interf, pos_x, theta_i)
    room_n = _fit_noise(src["noise_room_8ch"][:, :4], n, offset_s=3.5).T
    room_n *= (0.08 * _rms(target)) / (_rms(room_n) + 1e-12)
    noise_total_mc = int_mc + room_n
    mix_mc = sig_mc + noise_total_mc

    X = _stft_mc(mix_mc)
    S_stft = _stft_mc(sig_mc)
    N_stft = _stft_mc(noise_total_mc)
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / FS)
    a_true = _ula_steering(freqs, pos_x, theta_s)
    a_mis = _ula_steering(freqs, pos_x, theta_s + 12.0)

    # 1. DSB
    w_dsb = dsb_weights(a_true)
    y_dsb = _istft_1d(apply_beamformer(X, w_dsb), n)

    # 2. Oracle/estimated interference+noise covariance MVDR (clean null at +55 deg)
    R_nn = np.einsum("cft,dft->fcd", N_stft, N_stft.conj()) / N_stft.shape[2]
    w_mvdr = mvdr_weights(R_nn, a_true, relative_diagonal_loading=2e-3)
    y_mvdr = _istft_1d(apply_beamformer(X, w_mvdr), n)

    # 3. MPDR (using observed R_xx including target) with 12-deg steering mismatch -> target self-cancellation!
    R_xx = np.einsum("cft,dft->fcd", X, X.conj()) / X.shape[2]
    w_mis = mvdr_weights(R_xx, a_mis, relative_diagonal_loading=5e-4)
    y_mis = _istft_1d(apply_beamformer(X, w_mis), n)

    # Component metrics
    def _sir_out(w: np.ndarray) -> tuple[float, float]:
        so = _istft_1d(apply_beamformer(S_stft, w), n)
        no = _istft_1d(apply_beamformer(N_stft, w), n)
        return round(_snr_db(so, no), 2), round(20.0 * math.log10((_rms(so) + 1e-12) / _rms(target)), 2)

    sir_dsb, gain_dsb = _sir_out(w_dsb)
    sir_mvdr, gain_mvdr = _sir_out(w_mvdr)
    sir_mis, gain_mis = _sir_out(w_mis)

    return {
        "group": "G04",
        "chapters": ["04", "05"],
        "title_zh": "双人声 4 麦波束形成：DSB / MVDR 与 12° 导向失配目标自消",
        "title_en": "Dual-Talker 4-Mic Beamforming: DSB, MVDR & 12° Steering-Mismatch Self-Cancellation",
        "source_keys": ["zh_male_1", "zh_female_1", "noise_room_8ch"],
        "clips": [
            {
                "id": "g04_single_mic",
                "signal": mix_mc[0],
                "title_zh": "单麦混合（0° 男声 + 55° 女声干扰）",
                "title_en": "Single-Mic Mix (0° Male + 55° Female Interferer)",
                "listen_note_zh": "目标男声与侧向 55° 干扰女声等响重叠（SIR ≈ 0 dB），难以专注听清男声。",
                "listen_note_en": "Target male speech (0°) and interfering female speech (+55°) overlap at ~0 dB SIR.",
                "metrics": {"sinr_db": round(_snr_db(sig_mc[0], noise_total_mc[0]), 2), "target_gain_db": 0.0},
            },
            {
                "id": "g04_dsb",
                "signal": y_dsb,
                "title_zh": "4 麦延迟求和 DSB（干扰略减）",
                "title_en": "4-Mic Delay-and-Sum (Moderate Suppression)",
                "listen_note_zh": "主瓣对准 0°，但 4 麦 DSB 旁瓣较宽，55° 方向女声干扰仍清晰残留。",
                "listen_note_en": "Broad DSB sidelobes attenuate the +55° female interferer only moderately.",
                "metrics": {"sinr_db": sir_dsb, "target_gain_db": gain_dsb},
            },
            {
                "id": "g04_mvdr",
                "signal": y_mvdr,
                "title_zh": "4 麦精准 MVDR（深零陷净除干扰）",
                "title_en": "4-Mic Exact MVDR (Deep Null on Interferer)",
                "listen_note_zh": "自适应权重在 55° 精准挖出深零陷，女声干扰被强力压低，目标男声干净浮现。",
                "listen_note_en": "Adaptive MVDR places a deep spatial null at +55°, isolating the target male voice cleanly.",
                "metrics": {"sinr_db": sir_mvdr, "target_gain_db": gain_mvdr},
            },
            {
                "id": "g04_mvdr_mismatch_12deg",
                "signal": y_mis,
                "title_zh": "导向失配 12° 的 MPDR/MVDR（目标自消灾难）",
                "title_en": "12° Mismatched MPDR/MVDR (Target Self-Cancellation)",
                "listen_note_zh": "导向矢量偏离真实方向 12° 且加载极小，自适应器把 0° 目标男声误当干扰压制，男声严重凹陷发虚。",
                "listen_note_en": "A 12° steering error with tiny diagonal loading makes MPDR treat the 0° target as interference and cancel it.",
                "metrics": {"sinr_db": sir_mis, "target_gain_db": gain_mis},
            },
        ],
    }


def _build_g05(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G05 (Ch6 AEC): Real far-end + real room RIR + real near-end double-talk + clipping + RES/CNG."""
    dur = 4.0
    n = int(round(dur * FS))
    far_end = _trim_and_norm_speech(src["en_male_1"], dur, target_rms=0.16)
    near_raw = _trim_and_norm_speech(src["zh_female_2"], 2.0, target_rms=0.14)

    # Place near-end speech strictly in [1.45 s, 3.15 s] for crisp double-talk contrast
    near_end = np.zeros(n, dtype=np.float64)
    dt_i0 = int(round(1.45 * FS))
    dt_i1 = int(round(3.15 * FS))
    seg = _fade_edges(near_raw[: dt_i1 - dt_i0], 25.0)
    near_end[dt_i0:dt_i1] = seg

    # Real room acoustic echo path from REVERB 2014 smallroom1 (T60 = 0.223 s), 512 taps = 32 ms
    rir = src["rir_small_8ch"][:, 0]
    peak_idx = int(np.argmax(np.abs(rir)))
    h_start = max(0, peak_idx - 16)
    h_echo = rir[h_start : h_start + 512].copy()
    h_echo /= math.sqrt(float(np.sum(h_echo ** 2)) + 1e-12) * 1.15

    echo_lin = _fft_convolve(far_end, h_echo, length=n)
    # Realistic quiet room noise floor (-40 dBFS)
    bg = _fit_noise(src["noise_room_8ch"][:, 0], n, offset_s=6.0)
    bg *= 0.008 / (_rms(bg) + 1e-12)

    mic_mixed = echo_lin + near_end + bg
    dt_mask = np.zeros(n, dtype=bool)
    dt_mask[dt_i0:dt_i1] = True

    # 1. Clean NLMS with double-talk freeze
    nlms_ok = NLMSState(512, step_size=0.45, epsilon=1e-4)
    res_frozen, _ = nlms_ok.process(far_end, mic_mixed, freeze=dt_mask)

    # 2. Unfrozen NLMS during double-talk -> diverges & leaks echo; soft-limit DSP rail so group gain stays full
    nlms_bad = NLMSState(512, step_size=0.92, epsilon=1e-4)
    res_unfrozen_raw, _ = nlms_bad.process(far_end, mic_mixed, freeze=np.zeros(n, dtype=bool))
    rail = 1.45 * float(np.max(np.abs(mic_mixed)))
    res_unfrozen = rail * np.tanh(res_unfrozen_raw / rail)

    # 3. Amplifier hard clipping nonlinearity before loudspeaker -> linear NLMS leaves raspy harmonic echo
    far_clipped = np.clip(far_end * 2.8, -0.22, 0.22) / 1.55
    echo_nl = _fft_convolve(far_clipped, h_echo, length=n)
    mic_nl = echo_nl + near_end + bg
    nlms_nl = NLMSState(512, step_size=0.45, epsilon=1e-4)
    res_clipping, _ = nlms_nl.process(far_end, mic_nl, freeze=dt_mask)

    # 4 & 5. Post-AEC Residual Echo Suppressor (RES): hard gate pumping vs smooth RES + CNG
    # Build on res_clipping so there is genuine residual echo during single-talk to suppress
    E_stft = _stft_mc(res_clipping)[0]
    F_stft = _stft_mc(far_end)[0]
    BG_stft = _stft_mc(bg)[0]
    t_frames = np.arange(E_stft.shape[1]) * HOP / FS
    dt_frames = (t_frames >= 1.42) & (t_frames <= 3.18)

    # Frame-wise residual suppression gain during far-end single-talk
    far_pow = np.mean(np.abs(F_stft) ** 2, axis=0)
    far_active = far_pow > 0.08 * np.median(far_pow[far_pow > 0])

    # Hard gate RES: binary slam to -55 dB (0.0015) whenever far-end active & not double-talk -> dead vacuum pumping!
    g_hard = np.ones(E_stft.shape[1], dtype=np.float64)
    g_hard[far_active & (~dt_frames)] = 0.0015
    res_hard_gate = _istft_1d(E_stft * g_hard[None, :], n)

    # Smooth Wiener-like RES + matched spectral Comfort Noise Generation (CNG)
    g_smooth = np.ones_like(E_stft, dtype=np.float64)
    for fi in range(E_stft.shape[1]):
        if not dt_frames[fi]:
            # Strong but smooth residual echo suppression during single-talk
            e_p = np.abs(E_stft[:, fi]) ** 2
            f_p = np.abs(F_stft[:, fi]) ** 2
            ratio = e_p / (e_p + 18.0 * f_p + 1e-12)
            g_smooth[:, fi] = np.clip(ratio, 0.025, 0.25)
    # Smooth along time (5-frame Hanning-like moving average) for artifact-free transition
    g_smooth = np.apply_along_axis(lambda v: np.convolve(v, [0.1, 0.2, 0.4, 0.2, 0.1], mode="same"), 1, g_smooth)
    # Inject stationary comfort noise matching real room floor where gain < 1
    rng = np.random.default_rng(202605)
    bg_psd = np.mean(np.abs(BG_stft) ** 2, axis=1, keepdims=True)
    rand_phase = np.exp(1j * rng.uniform(0.0, 2.0 * math.pi, size=E_stft.shape))
    cng_stft = np.sqrt(np.maximum(1.0 - g_smooth ** 2, 0.0) * bg_psd) * rand_phase
    res_cng = _istft_1d(E_stft * g_smooth + cng_stft, n)

    # Metrics: ERLE in post-convergence single-talk [0.5, 1.4] and post-DT [3.2, 3.9]
    pre_st = np.zeros(n, dtype=bool)
    pre_st[int(0.5 * FS) : dt_i0] = True
    post_st = np.zeros(n, dtype=bool)
    post_st[int(3.2 * FS) : int(3.9 * FS)] = True
    highlights = [{"start_s": 1.45, "end_s": 3.15, "color": GREEN, "label_zh": "双讲段", "label_en": "Double-talk"}]

    return {
        "group": "G05",
        "chapters": ["06"],
        "title_zh": "声学回声消除 AEC：双讲冻结、发散啃字、功放削顶与 RES+CNG",
        "title_en": "Acoustic Echo Cancellation: Double-Talk Freeze, Divergence, Clipping & RES+CNG",
        "source_keys": ["en_male_1", "zh_female_2", "rir_small_8ch", "noise_room_8ch"],
        "clips": [
            {
                "id": "g05_mic_mixed",
                "signal": mic_mixed,
                "title_zh": "麦克风原始混合（远端回声 + 中段近端双讲）",
                "title_en": "Microphone Mixture (Far-End Echo + Mid Double-Talk)",
                "listen_note_zh": "全程含经真实小房间 RIR 传播的远端英文男声回声，1.45–3.15 s 叠加近端中文女声双讲。",
                "listen_note_en": "Far-end English male echo through a real room RIR throughout, with near-end Mandarin female double-talk at 1.45–3.15 s.",
                "highlights": highlights,
                "metrics": {"erle_pre_dt_db": 0.0, "erle_post_dt_db": 0.0},
            },
            {
                "id": "g05_aec_dt_frozen",
                "signal": res_frozen,
                "title_zh": "双讲冻结 NLMS 干净输出",
                "title_en": "Double-Talk Frozen NLMS (Clean Output)",
                "listen_note_zh": "前段快速收敛消去远端回声，1.45–3.15 s 冻结权重无损放行近端女声，后段继续干净消回声。",
                "listen_note_en": "Converges rapidly, freezes weights during 1.45–3.15 s to preserve near-end speech, and keeps post-DT echo cancelled.",
                "highlights": highlights,
                "metrics": {
                    "erle_pre_dt_db": round(erle_db(mic_mixed, res_frozen, valid_mask=pre_st), 2),
                    "erle_post_dt_db": round(erle_db(mic_mixed, res_frozen, valid_mask=post_st), 2),
                },
            },
            {
                "id": "g05_aec_unfrozen_diverge",
                "signal": res_unfrozen,
                "title_zh": "未冻结双讲（滤波器发散啃字 + 后段漏回声）",
                "title_en": "Unfrozen Double-Talk (Divergence & Echo Leak)",
                "listen_note_zh": "双讲期间未冻结更新，近端女声把滤波器系数冲散，导致双讲后 3.2 s 起远端回声猛烈回涌。",
                "listen_note_en": "Updating during double-talk corrupts filter weights, causing near-end distortion and severe post-DT echo resurgence.",
                "highlights": highlights,
                "metrics": {
                    "erle_pre_dt_db": round(erle_db(mic_mixed, res_unfrozen, valid_mask=pre_st), 2),
                    "erle_post_dt_db": round(erle_db(mic_mixed, res_unfrozen, valid_mask=post_st), 2),
                },
            },
            {
                "id": "g05_aec_amp_clipping",
                "signal": res_clipping,
                "title_zh": "功放削顶非线性（线性 AEC 漏出嘶哑谐波残余）",
                "title_en": "Amplifier Clipping (Nonlinear Harmonic Residual)",
                "listen_note_zh": "扬声器功放削顶引入奇次谐波，线性 NLMS 无法拟合，0–1.45 s 与 3.2–4.0 s 清晰漏出失真回声。",
                "listen_note_en": "Loudspeaker amplifier clipping generates nonlinear harmonics that linear NLMS cannot cancel.",
                "highlights": highlights,
                "metrics": {
                    "erle_pre_dt_db": round(erle_db(mic_nl, res_clipping, valid_mask=pre_st), 2),
                    "erle_post_dt_db": round(erle_db(mic_nl, res_clipping, valid_mask=post_st), 2),
                },
            },
            {
                "id": "g05_aec_res_hard_gate",
                "signal": res_hard_gate,
                "title_zh": "硬门控 RES（无 CNG，明显真空抽吸感）",
                "title_en": "Hard-Gate RES (No CNG, Pumping Artifacts)",
                "listen_note_zh": "单讲段被硬开关一刀切成绝对死寂，1.45 s 双讲切换瞬间底噪突兀跳起，呼吸抽吸感强烈。",
                "listen_note_en": "Hard gating slams single-talk segments to digital silence, producing abrupt noise-floor pumping at speech transitions.",
                "highlights": highlights,
                "metrics": {
                    "erle_pre_dt_db": round(erle_db(mic_nl, res_hard_gate, valid_mask=pre_st), 2),
                    "erle_post_dt_db": round(erle_db(mic_nl, res_hard_gate, valid_mask=post_st), 2),
                },
            },
            {
                "id": "g05_aec_res_cng_smooth",
                "signal": res_cng,
                "title_zh": "平滑 RES + 舒适噪声 CNG（自然过渡）",
                "title_en": "Smooth RES + Comfort Noise CNG (Natural)",
                "listen_note_zh": "温和频域残余抑制配合同谱舒适噪声填充，既消去非线性回声残余，又彻底消除死寂抽吸感。",
                "listen_note_en": "Gentle frequency-domain RES paired with spectrally matched CNG removes residual echo without unnatural dropouts.",
                "highlights": highlights,
                "metrics": {
                    "erle_pre_dt_db": round(erle_db(mic_nl, res_cng, valid_mask=pre_st), 2),
                    "erle_post_dt_db": round(erle_db(mic_nl, res_cng, valid_mask=post_st), 2),
                },
            },
        ],
    }


def _build_g06(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G06 (Ch7 WPE): Real large-room 4-ch RIR (T60=0.746 s): dry / reverb / 1ch WPE / 4ch MIMO-WPE / delta=1 damage."""
    dur = 3.6
    n = int(round(dur * FS))
    dry = _trim_and_norm_speech(src["en_female_2"], dur, target_rms=0.14)
    # Real REVERB 2014 largeroom1 8-ch RIR (T60 = 0.746 s), take 4 spatially separated mics (0, 2, 4, 6)
    rir_4 = src["rir_large_8ch"][:, [0, 2, 4, 6]].copy()
    # Align direct path start to near sample 0 so dry & reverb are time-aligned for A/B comparison
    direct_idx = int(np.argmax(np.abs(rir_4[:, 0])))
    h_start = max(0, direct_idx - 8)
    rir_4 = rir_4[h_start : h_start + int(0.95 * FS), :]
    # Normalize RIR by channel-0 L2 energy so reverb level matches dry reference cleanly
    rir_4 /= math.sqrt(float(np.sum(rir_4[:, 0] ** 2)) + 1e-12)

    reverb_4 = np.stack([_fft_convolve(dry, rir_4[:, m], length=n) for m in range(4)], axis=0)
    reverb_1 = reverb_4[0]

    # STFT (512 / 128 -> hop=8 ms; delay=3 -> 24 ms protection, taps=12 -> 96 ms tail predictor)
    Y_cft = _stft_mc(reverb_4, n_fft=512, hop=128)
    Y_fct = np.transpose(Y_cft, (1, 0, 2))  # (F, C, T) for offline_wpe

    # 1. Single-channel WPE (delay=3, taps=12, iterations=4)
    Z_1ch = offline_wpe(Y_fct[:, 0, :], taps=12, delay=3, iterations=4, diagonal_loading=1e-4)
    y_wpe_1 = _istft_1d(Z_1ch, n, n_fft=512, hop=128)

    # 2. 4-channel MIMO-WPE (delay=3, taps=10, iterations=4)
    Z_4ch = offline_wpe(Y_fct, taps=10, delay=3, iterations=4, diagonal_loading=1e-4)
    y_wpe_4 = _istft_1d(Z_4ch[:, 0, :], n, n_fft=512, hop=128)

    # 3. Protection delay too small (delay=1, taps=14) -> damages short-time vowel/pitch harmonics!
    Z_d1 = offline_wpe(Y_fct[:, 0, :], taps=14, delay=1, iterations=4, diagonal_loading=1e-5)
    y_wpe_d1 = _istft_1d(Z_d1, n, n_fft=512, hop=128)

    # Align dry reference to direct-path lag (8 samples) for objective SI-SDR measurement
    dry_ref_aligned = _apply_fractional_delay(dry, float(direct_idx - h_start), num_taps=21)

    # Compute cross-correlation main-peak lag between reverb_1 and dry_ref_aligned (281 samples / 17.56 ms)
    # so we can report both the original unaligned SI-SDR and lag-aligned SI-SDR + speech-to-pause ratio
    # without altering any generated WAV samples.
    n_cc_fft = 1 << (2 * n - 1).bit_length()
    cc_rev = np.fft.irfft(
        np.fft.rfft(reverb_1, n=n_cc_fft) * np.conj(np.fft.rfft(dry_ref_aligned, n=n_cc_fft)),
        n=n_cc_fft,
    )
    max_lag = 800
    lags = np.arange(-max_lag, max_lag + 1, dtype=np.int64)
    cc_vals = np.array([cc_rev[int(lag) % n_cc_fft] for lag in lags], dtype=np.float64)
    main_peak_lag = int(lags[int(np.argmax(np.abs(cc_vals)))])
    main_peak_ms = round(main_peak_lag / FS * 1000.0, 2)

    # Frame-level active-speech vs inter-word pause masks derived solely from dry_ref_aligned
    win_p = int(0.02 * FS)
    hop_p = win_p // 2
    n_fr_p = (n - win_p) // hop_p + 1
    dry_rms_fr = np.array([_rms(dry_ref_aligned[i * hop_p : i * hop_p + win_p]) for i in range(n_fr_p)])
    thr_speech = 0.35 * float(np.max(dry_rms_fr))
    thr_pause = 0.04 * float(np.max(dry_rms_fr))
    speech_mask = np.zeros(n, dtype=bool)
    pause_mask = np.zeros(n, dtype=bool)
    for i in range(n_fr_p):
        sl = slice(i * hop_p, i * hop_p + win_p)
        if dry_rms_fr[i] >= thr_speech:
            speech_mask[sl] = True
        elif dry_rms_fr[i] <= thr_pause:
            pause_mask[sl] = True

    def _lag_aligned_si_sdr(est: np.ndarray, lag: int) -> float:
        if lag > 0:
            return float(si_sdr(est[lag:], dry_ref_aligned[: n - lag]))
        if lag < 0:
            return float(si_sdr(est[: n + lag], dry_ref_aligned[-lag:]))
        return float(si_sdr(est, dry_ref_aligned))

    def _speech_to_pause_db(sig: np.ndarray, lag: int) -> float:
        if lag > 0:
            sm = np.zeros(n, dtype=bool)
            pm = np.zeros(n, dtype=bool)
            sm[lag:] = speech_mask[: n - lag]
            pm[lag:] = pause_mask[: n - lag]
        elif lag < 0:
            sm = np.zeros(n, dtype=bool)
            pm = np.zeros(n, dtype=bool)
            sm[: n + lag] = speech_mask[-lag:]
            pm[: n + lag] = pause_mask[-lag:]
        else:
            sm, pm = speech_mask, pause_mask
        ps = float(np.mean(sig[sm] ** 2)) + 1e-18
        pp = float(np.mean(sig[pm] ** 2)) + 1e-18
        return float(10.0 * math.log10(ps / pp))

    g06_alignment_note = (
        f"Unaligned si_sdr_vs_dry_db includes a {main_peak_lag}-sample ({main_peak_ms:.2f} ms) main-peak lag "
        "in the real REVERB 2014 large-room RIR relative to dry_ref_aligned; si_sdr_lag_aligned_db aligns at "
        "that cross-correlation peak, and speech_to_pause_db reports the active-speech-to-pause energy ratio "
        "measuring late-tail suppression."
    )

    return {
        "group": "G06",
        "chapters": ["07"],
        "title_zh": "盲去混响 WPE（真实大会议室 RIR, T60 = 0.75 s）",
        "title_en": "Blind Dereverberation with WPE (Real Large Room RIR, T60 = 0.75 s)",
        "source_keys": ["en_female_2", "rir_large_8ch"],
        "clips": [
            {
                "id": "g06_dry_ref",
                "signal": dry_ref_aligned,
                "title_zh": "干声参考（无混响）",
                "title_en": "Dry Speech Reference (Anechoic)",
                "listen_note_zh": "未加房间混响的真实英文女声干声，咬字清脆、停顿处干净利落。",
                "listen_note_en": "Original dry female speech with crisp articulation and clean inter-word pauses.",
                "metrics": {
                    "si_sdr_vs_dry_db": 99.0,
                    "si_sdr_lag_aligned_db": 99.0,
                    "speech_to_pause_db": round(_speech_to_pause_db(dry_ref_aligned, 0), 2),
                    "alignment_lag_samples": 0,
                    "rir_t60_s": 0.746,
                    "alignment_note": g06_alignment_note,
                },
            },
            {
                "id": "g06_reverb_1mic",
                "signal": reverb_1,
                "title_zh": "真实大会议室单麦混响（T60 = 0.75 s）",
                "title_en": "Real Large-Room 1-Mic Reverb (T60 = 0.75 s)",
                "listen_note_zh": "经真实 REVERB 2014 大会议室 RIR 卷积后拖尾浓重，字与字之间被晚期混响糊成一片。",
                "listen_note_en": "Convolved with the real REVERB 2014 large-room RIR (T60 = 0.75 s); late reflections smear syllable tails.",
                "metrics": {
                    "si_sdr_vs_dry_db": round(si_sdr(reverb_1, dry_ref_aligned), 2),
                    "si_sdr_lag_aligned_db": round(_lag_aligned_si_sdr(reverb_1, main_peak_lag), 2),
                    "speech_to_pause_db": round(_speech_to_pause_db(reverb_1, main_peak_lag), 2),
                    "alignment_lag_samples": main_peak_lag,
                    "rir_t60_s": 0.746,
                    "alignment_note": g06_alignment_note,
                },
            },
            {
                "id": "g06_wpe_1mic",
                "signal": y_wpe_1,
                "title_zh": "单麦离线 WPE（Δ = 3 帧保护）",
                "title_en": "Single-Mic Offline WPE (Δ = 3 frames)",
                "listen_note_zh": "24 ms 保护间隔保留直达与早期反射，有效削减晚期拖尾，语谱图停顿处明显变黑变净。",
                "listen_note_en": "24 ms prediction delay preserves direct/early speech while cutting late reverberation tails.",
                "metrics": {
                    "si_sdr_vs_dry_db": round(si_sdr(y_wpe_1, dry_ref_aligned), 2),
                    "si_sdr_lag_aligned_db": round(_lag_aligned_si_sdr(y_wpe_1, main_peak_lag), 2),
                    "speech_to_pause_db": round(_speech_to_pause_db(y_wpe_1, main_peak_lag), 2),
                    "alignment_lag_samples": main_peak_lag,
                    "delay_frames": 3,
                    "alignment_note": g06_alignment_note,
                },
            },
            {
                "id": "g06_wpe_4mic_mimo",
                "signal": y_wpe_4,
                "title_zh": "4 麦 MIMO-WPE（多通道协同去混响）",
                "title_en": "4-Mic MIMO-WPE (Multichannel Joint Dereverb)",
                "listen_note_zh": "联合 4 个空间麦克风通道预测晚期混响，比单麦 WPE 拖尾压制更深、音色更饱满贴近干声。",
                "listen_note_en": "Joint 4-channel late-tail prediction yields deeper dereverberation and fuller voice timbre than 1-mic WPE.",
                "metrics": {
                    "si_sdr_vs_dry_db": round(si_sdr(y_wpe_4, dry_ref_aligned), 2),
                    "si_sdr_lag_aligned_db": round(_lag_aligned_si_sdr(y_wpe_4, main_peak_lag), 2),
                    "speech_to_pause_db": round(_speech_to_pause_db(y_wpe_4, main_peak_lag), 2),
                    "alignment_lag_samples": main_peak_lag,
                    "delay_frames": 3,
                    "alignment_note": g06_alignment_note,
                },
            },
            {
                "id": "g06_wpe_delta1_damage",
                "signal": y_wpe_d1,
                "title_zh": "保护间隔 Δ = 1 过小（元音被预测掏空损伤）",
                "title_en": "Too-Small Delay Δ = 1 (Vowel Hollowing Damage)",
                "listen_note_zh": "保护间隔缩至仅 8 ms，线性预测把元音自身的短时基音相关性一并减掉，声音发干发瘪。",
                "listen_note_en": "An 8 ms prediction delay predicts away short-time vowel/pitch correlation, thinning and hollowing the voice.",
                "metrics": {
                    "si_sdr_vs_dry_db": round(si_sdr(y_wpe_d1, dry_ref_aligned), 2),
                    "si_sdr_lag_aligned_db": round(_lag_aligned_si_sdr(y_wpe_d1, main_peak_lag), 2),
                    "speech_to_pause_db": round(_speech_to_pause_db(y_wpe_d1, main_peak_lag), 2),
                    "alignment_lag_samples": main_peak_lag,
                    "delay_frames": 1,
                    "alignment_note": g06_alignment_note,
                },
            },
        ],
    }


def _build_g07(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G07 (Ch8 Separation): Dual overlapping speech, mask-MVDR sep A/B, perm inversion, CSS polarity click."""
    dur = 3.6
    n = int(round(dur * FS))
    male_a = _trim_and_norm_speech(src["zh_male_2"], dur, target_rms=0.125)
    fem_b = _trim_and_norm_speech(src["zh_female_1"], dur, target_rms=0.125)

    # 2-mic ULA (d = 0.06 m) for exact compatibility with ch08.core.separation.mask_mvdr_2x2
    pos_x = np.array([0.0, 0.06], dtype=np.float64)
    a_mc = _simulate_ula_source(male_a, pos_x, -38.0)
    b_mc = _simulate_ula_source(fem_b, pos_x, +42.0)
    room_n = _fit_noise(src["noise_room_8ch"][:, :2], n, offset_s=8.0).T
    room_n *= (0.04 * _rms(male_a)) / (_rms(room_n) + 1e-12)
    mix_mc = a_mc + b_mc + room_n

    X_cft = _stft_mc(mix_mc)
    A_cft = _stft_mc(a_mc)
    B_cft = _stft_mc(b_mc)
    X_fmt = np.transpose(X_cft, (1, 0, 2))  # (F, M, T)

    # Soft Wiener-ratio T-F masks estimated from source powers (oracle mask ceiling for clean spatial demo)
    pa = np.abs(A_cft[0]) ** 2
    pb = np.abs(B_cft[0]) ** 2
    eps = 1e-10
    mask_a = pa / (pa + pb + eps)
    mask_b = pb / (pa + pb + eps)

    # Call ch08.core.separation.mask_mvdr_2x2 for both speakers
    Z_a_ft, _ = mask_mvdr_2x2(X_fmt, mask_a, mask_b, diagonal_loading=1e-3)
    Z_b_ft, _ = mask_mvdr_2x2(X_fmt, mask_b, mask_a, diagonal_loading=1e-3)
    sep_a = _istft_1d(Z_a_ft, n)
    sep_b = _istft_1d(Z_b_ft, n)

    # Permutation inversion: below 1.2 kHz takes Male A, >= 1.2 kHz swapped to Female B!
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / FS)
    Z_perm = np.where((freqs < 1200.0)[:, None], Z_a_ft, Z_b_ft)
    perm_inv = _istft_1d(Z_perm, n)

    # CSS block boundary polarity flip / stitch click every 0.6 s
    css_click = sep_a.copy()
    blk = int(round(0.6 * FS))
    sign = 1.0
    boundaries = []
    for start in range(0, n, blk):
        end = min(n, start + blk)
        css_click[start:end] *= sign
        if start > 0:
            boundaries.append(start / FS)
        sign *= -1.0

    css_hl = [
        {
            "start_s": round(b - 0.02, 2),
            "end_s": round(b + 0.02, 2),
            "color": RED,
            "label_zh": f"块边界咔哒 #{idx}",
            "label_en": f"Block Click #{idx}",
        }
        for idx, b in enumerate(boundaries, start=1)
    ]

    return {
        "group": "G07",
        "chapters": ["08"],
        "title_zh": "双人重叠语音分离：掩码 MVDR、频带排列反转与 CSS 块边界咔哒声",
        "title_en": "Overlapped Speech Separation: Mask-MVDR, Band Permutation Swap & CSS Boundary Clicks",
        "source_keys": ["zh_male_2", "zh_female_1", "noise_room_8ch"],
        "clips": [
            {
                "id": "g07_overlap_mix",
                "signal": mix_mc[0],
                "title_zh": "男女双人重叠混合（-38° 男 + +42° 女）",
                "title_en": "Male + Female Overlapping Mix",
                "listen_note_zh": "真实中文男声与女声全程同时说话，几乎完全重叠交织。",
                "listen_note_en": "Real Mandarin male (-38°) and female (+42°) speakers talk simultaneously throughout.",
                "metrics": {"si_sdr_male_db": round(si_sdr(mix_mc[0], male_a), 2), "si_sdr_female_db": round(si_sdr(mix_mc[0], fem_b), 2)},
            },
            {
                "id": "g07_sep_male_a",
                "signal": sep_a,
                "title_zh": "掩码 MVDR 分离输出：男声 A",
                "title_en": "Mask-MVDR Separated Output: Male A",
                "listen_note_zh": "利用空间协方差零陷分离出左侧男声，右侧女声被深度抑制。",
                "listen_note_en": "Spatial mask-MVDR isolates the male voice while nulling the overlapping female speaker.",
                "metrics": {"si_sdr_male_db": round(si_sdr(sep_a, male_a), 2)},
            },
            {
                "id": "g07_sep_female_b",
                "signal": sep_b,
                "title_zh": "掩码 MVDR 分离输出：女声 B",
                "title_en": "Mask-MVDR Separated Output: Female B",
                "listen_note_zh": "同一混合输入切换掩码角色后分离出右侧女声，男声被压低。",
                "listen_note_en": "Swapping target/interference masks extracts the female speaker cleanly from the same mix.",
                "metrics": {"si_sdr_female_db": round(si_sdr(sep_b, fem_b), 2)},
            },
            {
                "id": "g07_perm_inversion",
                "signal": perm_inv,
                "title_zh": "高低频排列反转（<1.2 kHz 男声 + ≥1.2 kHz 女声）",
                "title_en": "Frequency Permutation Inversion (<1.2 kHz Male / ≥1.2 kHz Female)",
                "listen_note_zh": "盲分离频点排列未对齐时，低频是男声基音、高频却串台成女声齿音，听感诡异撕裂。",
                "listen_note_en": "Unaligned frequency permutation stitches male fundamentals below 1.2 kHz to female harmonics above 1.2 kHz.",
                "metrics": {"crossover_hz": 1200.0, "si_sdr_male_db": round(si_sdr(perm_inv, male_a), 2)},
            },
            {
                "id": "g07_css_polarity_click",
                "signal": css_click,
                "title_zh": "CSS 块边界极性跳变（每 0.6 s 咔哒冲击）",
                "title_en": "CSS Block-Boundary Polarity Flip (0.6 s Clicks)",
                "listen_note_zh": "连续语音分离每 0.6 s 窗口输出若未统一相位极性，拼接处波形突跳产生清晰可闻的“咔哒”声。",
                "listen_note_en": "Unaligned polarity across 0.6 s CSS blocks creates sharp waveform discontinuities and audible boundary clicks.",
                "highlights": css_hl,
                "metrics": {"block_duration_s": 0.6, "boundary_count": len(boundaries)},
            },
        ],
    }


def _build_g08(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G08 (Ch9 Tracking): Real moving talker (-48 deg -> +48 deg) via retarded_emission_times + Kalman tracked beam."""
    dur = 4.0
    n = int(round(dur * FS))
    speech = _trim_and_norm_speech(src["en_male_2"], dur, target_rms=0.14)
    # 6-mic ULA along x-axis (d = 0.055 m, aperture 27.5 cm) -> crisp narrow mainlobe (~18 deg) so fixed 0 deg drops strongly off-axis
    n_mics = 6
    pos_x = (np.arange(n_mics, dtype=np.float64) - 2.5) * 0.055
    mics_xy = np.stack([pos_x, np.zeros(n_mics, dtype=np.float64)], axis=1)

    # Source walks linearly at y = 1.6 m from x = -1.8 m (-48.4 deg) to x = +1.8 m (+48.4 deg) over 4.0 s
    p0 = (-1.8, 1.6)
    vel = (0.9, 0.0)
    t_rx = np.arange(n, dtype=np.float64) / FS
    # Solve exact retarded emission times using ch09.core.moving_source
    u_emit = retarded_emission_times(t_rx, mics_xy, source_start_xy=p0, source_velocity_xy=vel, sound_speed=SPEED_OF_SOUND)
    u_rel = u_emit - float(np.min(u_emit))
    # Vectorized 9-tap windowed sinc interpolation of real speech waveform at retarded times u_rel
    idx_base = np.floor(u_rel * FS).astype(np.int64)
    frac = u_rel * FS - idx_base
    taps = np.arange(-4, 5, dtype=np.float64)
    sig_mc = np.zeros((n_mics, n), dtype=np.float64)
    for m in range(n_mics):
        src_xy = np.stack([p0[0] + u_emit[m] * vel[0], p0[1] + u_emit[m] * vel[1]], axis=1)
        dist = np.linalg.norm(src_xy - mics_xy[m][None, :], axis=1)
        amp = 1.6 / dist
        acc = np.zeros(n, dtype=np.float64)
        w_sum = np.zeros(n, dtype=np.float64)
        for k_tap in taps:
            ii = np.clip(idx_base[m] + int(k_tap), 0, n - 1)
            dt_s = frac[m] - k_tap
            w = np.sinc(dt_s) * (0.54 + 0.46 * np.cos(math.pi * dt_s / 4.5))
            acc += w * speech[ii]
            w_sum += w
        sig_mc[m] = (acc / np.maximum(w_sum, 1e-12)) * amp

    # Add real 6-ch room noise + spatially independent real steady ambient noise at +2 dB SNR
    room_n = _fit_noise(src["noise_room_8ch"][:, :n_mics], n, offset_s=10.0).T
    mid_n = np.stack([_fit_noise(src["noise_mid_steady"], n, offset_s=1.7 * i) for i in range(n_mics)], axis=0)
    noise_mc = 0.3 * (room_n / (_rms(room_n) + 1e-12)) + 0.7 * (mid_n / (_rms(mid_n) + 1e-12))
    noise_mc *= (_rms(sig_mc[0]) / (10.0 ** (2.0 / 20.0))) / (_rms(noise_mc[0]) + 1e-12)
    mix_mc = sig_mc + noise_mc

    # STFT domain: compare Fixed 0-deg MVDR vs Kalman-tracked steering MVDR
    X = _stft_mc(mix_mc)
    S_stft = _stft_mc(sig_mc)
    N_stft = _stft_mc(noise_mc)
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / FS)
    n_frames = X.shape[2]

    # Note: for a source at (x_s, y_s) with x_s > 0 (theta > 0), right mics (larger x) are CLOSER -> arrive EARLIER!
    # So relative arrival time at mic m is tau_m = -pos_x[m] * sin(theta) / c, i.e., steering vector exp(+j 2 pi f pos_x sin(theta)/c).
    def _moving_steering(th_deg: float) -> np.ndarray:
        return _ula_steering(freqs, -pos_x, th_deg)

    R_nn = np.einsum("cft,dft->fcd", N_stft, N_stft.conj()) / n_frames
    a_fixed = _moving_steering(0.0)
    w_fixed = mvdr_weights(R_nn, a_fixed, relative_diagonal_loading=0.02)
    y_fixed = _istft_1d(apply_beamformer(X, w_fixed), n)

    # Frame-by-frame GCC-PHAT DOA observation + ConstantVelocityKalman tracker
    kf = ConstantVelocityKalman(
        state=np.array([math.radians(-48.0), math.radians(22.0)], dtype=np.float64),
        covariance=np.diag([0.04, 0.04]),
        process_noise=np.diag([2e-4, 8e-4]),
    )
    frame_dt = HOP / FS
    tracked_deg = np.zeros(n_frames, dtype=np.float64)
    true_deg = np.zeros(n_frames, dtype=np.float64)
    Y_track = np.zeros((X.shape[1], n_frames), dtype=np.complex128)
    S_track = np.zeros_like(Y_track)
    N_track = np.zeros_like(Y_track)

    # Use adjacent central pair (mic 2, mic 3, d = 0.055 m) or 2-spacing pair (mic 1, mic 4, d = 0.165 m) for sharp TDOA
    d_pair = float(pos_x[4] - pos_x[1])
    max_tau = d_pair / SPEED_OF_SOUND
    win_samp = int(0.08 * FS)

    for fi in range(n_frames):
        t_c = fi * frame_dt
        x_true = p0[0] + vel[0] * t_c
        th_true = math.degrees(math.atan2(x_true, p0[1]))
        true_deg[fi] = th_true
        kf.predict(frame_dt)
        if fi % 5 == 0:
            c_idx = int(round(t_c * FS))
            i0 = max(0, c_idx - win_samp // 2)
            i1 = min(n, i0 + win_samp)
            seg_left = mix_mc[1, i0:i1]
            seg_right = mix_mc[4, i0:i1]
            if seg_left.size >= 256 and _rms(seg_left) > 0.35 * _rms(mix_mc[0]):
                # When source is at x > 0 (theta > 0), right mic receives EARLIER -> seg_left is delayed vs seg_right -> gcc_phat(seg_left, seg_right) > 0
                tau_est, _, _, _ = gcc_phat(seg_left, seg_right, FS, max_tau=max_tau, parabolic_interpolation=True)
                sin_th = float(np.clip(tau_est * SPEED_OF_SOUND / d_pair, -0.96, 0.96))
                th_meas = math.asin(sin_th)
                # Gating against outlier noise spikes (> 20 deg jump)
                if abs(th_meas - float(kf.state[0])) < math.radians(22.0):
                    kf.update(th_meas, measurement_variance=0.025)
        est_deg = math.degrees(float(kf.state[0]))
        tracked_deg[fi] = est_deg
        a_f = _moving_steering(est_deg)
        w_f = mvdr_weights(R_nn, a_f, relative_diagonal_loading=0.02)
        Y_track[:, fi] = np.einsum("fc,cf->f", w_f.conj(), X[:, :, fi])
        S_track[:, fi] = np.einsum("fc,cf->f", w_f.conj(), S_stft[:, :, fi])
        N_track[:, fi] = np.einsum("fc,cf->f", w_f.conj(), N_stft[:, :, fi])

    y_tracked = _istft_1d(Y_track, n)
    s_fixed = _istft_1d(apply_beamformer(S_stft, w_fixed), n)
    n_fixed = _istft_1d(apply_beamformer(N_stft, w_fixed), n)
    s_track = _istft_1d(S_track, n)
    n_track = _istft_1d(N_track, n)

    rmse_deg = float(np.sqrt(np.mean((tracked_deg - true_deg) ** 2)))
    edge = np.zeros(n, dtype=bool)
    edge[: int(1.1 * FS)] = True
    edge[-int(1.1 * FS) :] = True
    edge_fixed_db = float(20.0 * math.log10((_rms(s_fixed[edge]) + 1e-12) / (_rms(sig_mc[0, edge]) + 1e-12)))
    edge_track_db = float(20.0 * math.log10((_rms(s_track[edge]) + 1e-12) / (_rms(sig_mc[0, edge]) + 1e-12)))

    def _hf_2_6khz_edge_db(x: np.ndarray, ref: np.ndarray) -> float:
        fx = np.fft.rfftfreq(x[edge].size, 1.0 / FS)
        mask = (fx >= 2000.0) & (fx <= 6000.0)
        return float(
            10.0
            * math.log10(
                (float(np.sum(np.abs(np.fft.rfft(x[edge])[mask]) ** 2)) + 1e-18)
                / (float(np.sum(np.abs(np.fft.rfft(ref[edge])[mask]) ** 2)) + 1e-18)
            )
        )

    hf_fixed_edge_db = round(_hf_2_6khz_edge_db(s_fixed, sig_mc[0]), 2)
    hf_track_edge_db = round(_hf_2_6khz_edge_db(s_track, sig_mc[0]), 2)

    hl = [
        {
            "start_s": 0.0,
            "end_s": 1.1,
            "color": RED,
            "label_zh": "左偏轴漏音段",
            "label_en": "Left Off-Axis Segment",
        },
        {
            "start_s": 2.9,
            "end_s": 4.0,
            "color": RED,
            "label_zh": "右偏轴漏音段",
            "label_en": "Right Off-Axis Segment",
        },
    ]

    return {
        "group": "G08",
        "chapters": ["09"],
        "title_zh": "移动声源追踪（-48° → +48°）：固定指向漏音 vs Kalman 追踪锁定",
        "title_en": "Moving-Source Tracking (-48° → +48°): Fixed Beam Loss vs Kalman-Tracked Lock",
        "source_keys": ["en_male_2", "noise_room_8ch", "noise_mid_steady"],
        "clips": [
            {
                "id": "g08_single_mic_moving",
                "signal": mix_mc[0],
                "title_zh": "单麦移动人声 + 环境噪声",
                "title_en": "Single-Mic Moving Talker + Noise",
                "listen_note_zh": "真实英文男声在 4 秒内从左前方 -48° 匀速走到右前方 +48°，背景噪声明显。",
                "listen_note_en": "Real English male talker moves linearly from -48° to +48° over 4 s in real ambient noise.",
                "metrics": {"snr_db": round(_snr_db(sig_mc[0], noise_mc[0]), 2), "hf_2_6khz_off_axis_db": 0.0},
            },
            {
                "id": "g08_fixed_beam_0deg",
                "signal": y_fixed,
                "title_zh": "固定指向 0° 波束（首尾偏轴严重漏音发闷）",
                "title_en": "Fixed 0° Beamformer (Severe Off-Axis Drop)",
                "listen_note_zh": "仅中段 1.5–2.5 s 经过正前方时清晰，首尾偏离主瓣区人声高频和音量明显衰落。",
                "listen_note_en": "Clear only while crossing broadside near 2 s; off-axis start and end segments drop sharply in level and highs.",
                "highlights": hl,
                "metrics": {
                    "snr_db": round(_snr_db(s_fixed, n_fixed), 2),
                    "off_axis_target_db": round(edge_fixed_db, 2),
                    "hf_2_6khz_off_axis_db": hf_fixed_edge_db,
                    "band_note": (
                        f"Fullband off_axis_target_db ({edge_fixed_db:.2f} dB) is dominated by wide low-frequency "
                        f"mainlobe energy; off-axis attenuation concentrates in 2–6 kHz ({hf_fixed_edge_db:.2f} dB)."
                    ),
                },
            },
            {
                "id": "g08_tracked_kalman_beam",
                "signal": y_tracked,
                "title_zh": "GCC-PHAT + Kalman 追踪锁定波束（全程清晰平稳）",
                "title_en": "GCC-PHAT + Kalman Tracked Beam (Locked Throughout)",
                "listen_note_zh": f"Kalman 追踪器实时更新波束指向（均方根跟踪误差 {rmse_deg:.1f}°），4 秒全程人声明亮稳健。",
                "listen_note_en": f"Kalman tracking steers the beam continuously (RMSE {rmse_deg:.1f}°), keeping speech bright and steady end-to-end.",
                "highlights": hl,
                "metrics": {
                    "snr_db": round(_snr_db(s_track, n_track), 2),
                    "off_axis_target_db": round(edge_track_db, 2),
                    "hf_2_6khz_off_axis_db": hf_track_edge_db,
                    "tracking_rmse_deg": round(rmse_deg, 2),
                    "band_note": (
                        f"Kalman beam steering preserves 2–6 kHz off-axis target energy "
                        f"({hf_track_edge_db:.2f} dB vs. {hf_fixed_edge_db:.2f} dB for the fixed 0 deg beam)."
                    ),
                },
            },
        ],
    }


def _build_g09(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G09 (Ch10/Ch11): Real engineering faults: clean / musical noise / ADC clipping / 100 ppm SRO / compensated."""
    dur = 3.6
    n = int(round(dur * FS))
    clean = _trim_and_norm_speech(src["zh_male_1"], dur, target_rms=0.14)
    # Prepend 0.35 s silence prefix? Better: keep clean full speech and estimate noise from real noise prefix
    noise = _fit_noise(src["noise_mid_steady"], n, offset_s=2.5)
    noise *= (_rms(clean) / (10.0 ** (3.5 / 20.0))) / (_rms(noise) + 1e-12)
    noisy = clean + noise

    # 1. Power spectral subtraction -> musical noise ("water droplets / chirps")
    # Build noise-only estimate frames by prepending 0.4 s pure noise, running ch10 kernel, then trimming prefix
    n_pre = int(round(0.4 * FS))
    noise_pre = _fit_noise(src["noise_mid_steady"], n_pre, offset_s=0.2)
    noise_pre *= _rms(noise) / (_rms(noise_pre) + 1e-12)
    noisy_ext = np.concatenate([noise_pre, noisy])
    Y_ext = _stft_mc(noisy_ext)[0]
    n_pre_frames = max(6, int(n_pre // HOP) - 2)
    noise_idx = np.arange(1, n_pre_frames, dtype=np.int64)
    enh_stft, _ = power_spectral_subtraction(Y_ext, noise_idx, oversubtraction=2.6, floor_ratio=0.002)
    enh_ext = _istft_1d(enh_stft, noisy_ext.size)
    musical_noise = enh_ext[n_pre : n_pre + n]

    # 2. ADC hard clipping distortion (+15 dB preamp overload clipped to threshold, then scaled back to comparable RMS)
    clip_thr = 0.085
    clipped_raw = np.clip(clean * 2.2, -clip_thr, clip_thr)
    # Keep RMS comparable to clean so clipping distortion stands out as pure timbre/harmonic rasp without blowing common gain
    adc_clipped = clipped_raw * (_rms(clean) / (_rms(clipped_raw) + 1e-12))

    # 3. 100 ppm SRO drift between two microphones summed coherently -> progressive HF comb sweep & muffling
    # Wait: 100 ppm over 3.6 s = 5.76 samples = 0.36 ms; at 4 kHz that's 1.44 full cycles of phase sweep!
    mic_a = clean.copy()
    # Generate a 100 ppm drifted copy using ch10.core.engineering.resample_sro_to_reference
    # Note: resample_sro_to_reference maps a drifted stream (+ppm) back to reference; passing -100 ppm creates +100 ppm drift
    drifted_raw = resample_sro_to_reference(clean, -100.0)
    mic_b_drifted = np.zeros(n, dtype=np.float64)
    L_copy = min(n, drifted_raw.size)
    mic_b_drifted[:L_copy] = drifted_raw[:L_copy]
    sro_drifted_sum = 0.5 * (mic_a + mic_b_drifted)

    # 4. Estimate SRO via active-speech windowed GCC-PHAT + ch10.core.engineering.estimate_sro_ppm, compensate, then sum!
    times_obs, delays_obs = [], []
    win_s = int(0.40 * FS)
    for t0 in np.linspace(0.15, dur - 0.50, 11):
        i0 = int(round(t0 * FS))
        seg_a = mic_a[i0 : i0 + win_s]
        seg_b = mic_b_drifted[i0 : i0 + win_s]
        if _rms(seg_a) < 0.35 * _rms(mic_a):
            continue
        tau, _, _, _ = gcc_phat(seg_b, seg_a, FS, max_tau=0.002, parabolic_interpolation=True)
        times_obs.append(t0 + 0.20)
        delays_obs.append(tau)
    sro_est_ppm, _ = estimate_sro_ppm(np.asarray(times_obs), np.asarray(delays_obs))
    # Compensate mic_b_drifted back to mic_a clock
    mic_b_comp = resample_sro_to_reference(mic_b_drifted, sro_est_ppm)
    mic_b_aligned = np.zeros(n, dtype=np.float64)
    L2 = min(n, mic_b_comp.size)
    mic_b_aligned[:L2] = mic_b_comp[:L2]
    sro_compensated_sum = 0.5 * (mic_a + mic_b_aligned)

    # Measure late-segment (2.2–3.6 s) HF retention for SRO drift vs compensated
    late = slice(int(2.2 * FS), n)
    fx = np.fft.rfftfreq(clean[late].size, 1.0 / FS)
    hf_m = (fx >= 2500.0) & (fx <= 6500.0)
    hf_drift_db = float(10.0 * math.log10((np.sum(np.abs(np.fft.rfft(sro_drifted_sum[late])[hf_m]) ** 2) + 1e-18) / (np.sum(np.abs(np.fft.rfft(clean[late])[hf_m]) ** 2) + 1e-18)))
    hf_comp_db = float(10.0 * math.log10((np.sum(np.abs(np.fft.rfft(sro_compensated_sum[late])[hf_m]) ** 2) + 1e-18) / (np.sum(np.abs(np.fft.rfft(clean[late])[hf_m]) ** 2) + 1e-18)))

    return {
        "group": "G09",
        "chapters": ["10", "11"],
        "title_zh": "实时工程典型故障：音乐噪声、ADC 削波与 100 ppm SRO 漂移",
        "title_en": "Real-Time Engineering Faults: Musical Noise, ADC Clipping & 100 ppm SRO Drift",
        "source_keys": ["zh_male_1", "noise_mid_steady"],
        "clips": [
            {
                "id": "g09_clean_ref",
                "signal": clean,
                "title_zh": "干净真实人声参考",
                "title_en": "Clean Speech Reference",
                "listen_note_zh": "未受工程链路失真污染的原始男声，用作下面四种故障听诊的基准参照。",
                "listen_note_en": "Undistorted Mandarin male speech serving as reference for the four pipeline faults below.",
                "metrics": {"si_sdr_db": 99.0},
            },
            {
                "id": "g09_specsub_musical_noise",
                "signal": musical_noise,
                "title_zh": "过减谱减法（水滴状音乐噪声）",
                "title_en": "Over-Subtracted Spectral Subtraction (Musical Noise)",
                "listen_note_zh": "对含噪人声施以 α=2.6 谱减法，背景出现随机闪烁的孤立“叮咚/水滴”状短促音调（语谱图可见孤立亮点）。",
                "listen_note_en": "Aggressive spectral subtraction (alpha=2.6) leaves random isolated tonal 'water-drop' blips across the spectrogram.",
                "metrics": {"oversubtraction": 2.6, "si_sdr_db": round(si_sdr(musical_noise, clean), 2)},
            },
            {
                "id": "g09_adc_clipping",
                "signal": adc_clipped,
                "title_zh": "ADC 前置过载削波（刺耳破音与奇次谐波）",
                "title_en": "ADC Front-End Clipping (Harsh Harmonic Distortion)",
                "listen_note_zh": "波形顶部被削成平顶，语谱图高频段炸出成片垂直谐波毛刺，人声粗糙破音。",
                "listen_note_en": "Flat-topped waveform clipping sprays dense vertical harmonic distortion bands across high frequencies.",
                "metrics": {"si_sdr_db": round(si_sdr(adc_clipped, clean), 2)},
            },
            {
                "id": "g09_sro_100ppm_drift",
                "signal": sro_drifted_sum,
                "title_zh": "100 ppm 采样率偏移双麦相加（相位渐闷扫频）",
                "title_en": "100 ppm SRO Drift 2-Mic Sum (Progressive Phase Muffling)",
                "listen_note_zh": "两麦时钟差 100 ppm，3.6 秒内累计漂移 5.8 采样，相加后高频随时间周期性发闷凹陷。",
                "listen_note_en": "A 100 ppm clock skew accumulates 5.8 samples over 3.6 s, sweeping comb notches across high frequencies.",
                "metrics": {"sro_ppm": 100.0, "late_hf_db": round(hf_drift_db, 2)},
            },
            {
                "id": "g09_sro_compensated",
                "signal": sro_compensated_sum,
                "title_zh": "SRO 估计与重采样补偿后相加（高频稳定恢复）",
                "title_en": "SRO Estimated & Resampled Sum (Restored Clarity)",
                "listen_note_zh": f"经滑窗时延斜率估得 {sro_est_ppm:.1f} ppm 并重采样同步后，全程高频清亮稳定如初。",
                "listen_note_en": f"Estimating {sro_est_ppm:.1f} ppm from windowed delay slope and resampling restores flat broadband clarity.",
                "metrics": {"estimated_sro_ppm": round(float(sro_est_ppm), 2), "late_hf_db": round(hf_comp_db, 2)},
            },
        ],
    }


def _build_g10(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G10 (Ch13): Distributed wireless array (3 nodes x 2 mics) single-node vs DANSE cooperative MWF."""
    dur = 3.6
    n = int(round(dur * FS))
    target = _trim_and_norm_speech(src["zh_female_1"], dur, target_rms=0.125)

    # 3 wireless nodes (2 mics each = 6 mics total):
    # Node 1 (target estimation node, mics 0,1): close to strong mechanical/fan noise source (SNR = -2 dB)
    # Node 2 (mics 2,3): closer to target talker (+6 dB SNR), different spatial view of the same mechanical noise
    # Node 3 (mics 4,5): captures mostly coherent mechanical noise reference (+0 dB SNR) + second wind/room noise
    mech = _fit_noise(src["noise_fan_mech"], n, offset_s=0.4)
    room_n = _fit_noise(src["noise_room_8ch"][:, :6], n, offset_s=4.0).T
    room_n *= (0.14 * _rms(target)) / (_rms(room_n) + 1e-12)

    # Spatial delays & gains for target and coherent mechanical interferer across 6 distributed mics
    t_gains = [0.75, 0.72, 1.35, 1.28, 0.90, 0.85]
    t_delays = [0.0, 0.9, 5.2, 6.0, 9.4, 10.1]
    n_gains = [1.45, 1.38, 0.65, 0.62, 1.15, 1.10]
    n_delays = [0.0, 1.4, 8.2, 9.3, 3.6, 4.7]

    mech_norm = mech * (_rms(target) / (_rms(mech) + 1e-12))
    sig_mc = np.stack([g * _apply_fractional_delay(target, d) for g, d in zip(t_gains, t_delays)], axis=0)
    int_mc = np.stack([g * _apply_fractional_delay(mech_norm, d) for g, d in zip(n_gains, n_delays)], axis=0)
    noise_mc = int_mc + room_n
    mix_mc = sig_mc + noise_mc

    X = _stft_mc(mix_mc)
    S = _stft_mc(sig_mc)
    N = _stft_mc(noise_mc)
    n_freqs, n_frames = X.shape[1], X.shape[2]

    # Local Node-1 only (mics 0,1) MWF vs 3-node DANSE (calling ch13.core.distributed.mwf_weights & distributed_updates!)
    Y_local = np.zeros((n_freqs, n_frames), dtype=np.complex128)
    S_local = np.zeros_like(Y_local)
    N_local = np.zeros_like(Y_local)
    Y_danse = np.zeros((n_freqs, n_frames), dtype=np.complex128)
    S_danse = np.zeros_like(Y_danse)
    N_danse = np.zeros_like(Y_danse)

    nodes = [[0, 1], [2, 3], [4, 5]]
    refs = [0, 2, 4]
    init_comp = [np.array([1.0 + 0j, 0.5 + 0j]), np.array([1.0 + 0j, 0.5 + 0j]), np.array([1.0 + 0j, 0.5 + 0j])]

    for f in range(n_freqs):
        Rs = (S[:, f, :] @ S[:, f, :].conj().T) / n_frames
        Rn = (N[:, f, :] @ N[:, f, :].conj().T) / n_frames
        # Small loading for numerical conditioning
        tr_n = float(np.real(np.trace(Rn))) / 6.0
        Rn_reg = Rn + max(1e-4 * tr_n, 1e-10) * np.eye(6)
        Rs_reg = 0.5 * (Rs + Rs.conj().T)
        Rn_reg = 0.5 * (Rn_reg + Rn_reg.conj().T)

        # Local 2-mic MWF at Node 1
        w_loc = mwf_weights(Rs_reg[:2, :2], Rn_reg[:2, :2], reference=0)
        Y_local[f] = w_loc.conj() @ X[:2, f, :]
        S_local[f] = w_loc.conj() @ S[:2, f, :]
        N_local[f] = w_loc.conj() @ N[:2, f, :]

        # 3-node DANSE cooperative estimation (1 scalar compressed signal per remote node)
        res_danse = distributed_updates(
            Rs_reg,
            Rn_reg,
            nodes,
            refs,
            init_comp,
            max_updates=12,
            tolerance=1e-6,
        )
        # Extract Node 0's global equivalent weights from final cached_outputs
        w_danse_0 = res_danse["cached_outputs"][0]
        Y_danse[f] = w_danse_0.conj() @ X[:, f, :]
        S_danse[f] = w_danse_0.conj() @ S[:, f, :]
        N_danse[f] = w_danse_0.conj() @ N[:, f, :]

    y_raw = mix_mc[0]
    y_local = _istft_1d(Y_local, n)
    y_danse = _istft_1d(Y_danse, n)

    return {
        "group": "G10",
        "chapters": ["13"],
        "title_zh": "分布式无线阵列 DANSE：单节点受困机械噪声 vs 3 节点压缩协同",
        "title_en": "Distributed Wireless Array (DANSE): Single Node vs 3-Node Compressed Cooperation",
        "source_keys": ["zh_female_1", "noise_fan_mech", "noise_room_8ch"],
        "clips": [
            {
                "id": "g10_node1_raw",
                "signal": y_raw,
                "title_zh": "节点 1 单麦原始拾音（强机械/风扇噪声）",
                "title_en": "Node-1 Single-Mic Raw (Strong Mechanical Noise)",
                "listen_note_zh": "节点 1 紧邻真实风扇/机械噪声源，女声几乎被低中频轰鸣淹没。",
                "listen_note_en": "Node 1 sits close to a real mechanical/fan noise source, burying the female speaker.",
                "metrics": {"snr_db": round(_snr_db(sig_mc[0], noise_mc[0]), 2)},
            },
            {
                "id": "g10_local_node_only",
                "signal": y_local,
                "title_zh": "仅本地节点 2 麦独立 MWF",
                "title_en": "Local 2-Mic Node Only (MWF)",
                "listen_note_zh": "仅靠本地 2 麦自由度有限，虽削弱部分噪声，背景机械轰鸣仍明显残留。",
                "listen_note_en": "Local 2-mic MWF has limited spatial degrees of freedom and leaves audible mechanical rumble.",
                "metrics": {"snr_db": round(_snr_db(_istft_1d(S_local, n), _istft_1d(N_local, n)), 2)},
            },
            {
                "id": "g10_danse_coop",
                "signal": y_danse,
                "title_zh": "3 节点 DANSE 协同输出（每节点仅广播 1 路压缩信号）",
                "title_en": "3-Node DANSE Cooperative MWF (1-Ch Broadcast/Node)",
                "listen_note_zh": "远端两节点各自仅广播 1 路融合信号，联合抵消空间相关机械噪声，女声清晰度大幅跃升。",
                "listen_note_en": "Broadcasting just one compressed channel per remote node cancels correlated mechanical noise and restores clear speech.",
                "metrics": {"snr_db": round(_snr_db(_istft_1d(S_danse, n), _istft_1d(N_danse, n)), 2)},
            },
        ],
    }


def _build_g11(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G11 (Ch14 Wearable): Binaural BMVDR collapse vs beta=0.25; hear-through 2 ms vs 0.1 ms; wind air vs bone vs fusion."""
    dur = 3.6
    n = int(round(dur * FS))
    speech = _trim_and_norm_speech(src["en_female_1"], dur, target_rms=0.13)
    interf = _trim_and_norm_speech(src["en_male_1"], dur, target_rms=0.11)

    # --- Sub-demo A: Binaural BMVDR head-center collapse vs reference mixing beta=0.25 (Stereo) ---
    # 4-mic binaural hearing aid: Left front/rear + Right front/rear using real KU100 HRIRs normalized to unity average ear energy
    h_s = src["hrir_030"].copy()
    h_s /= math.sqrt(0.5 * float(np.sum(h_s ** 2)) + 1e-12)
    h_i = src["hrir_300"].copy()
    h_i /= math.sqrt(0.5 * float(np.sum(h_i ** 2)) + 1e-12)
    s_L = _fft_convolve(speech, h_s[:, 0], length=n)
    s_R = _fft_convolve(speech, h_s[:, 1], length=n)
    i_L = _fft_convolve(interf, h_i[:, 0], length=n)
    i_R = _fft_convolve(interf, h_i[:, 1], length=n)
    # Rear ear mics shifted by 1.2 cm along head axis
    tau_s_fb = 0.012 * math.cos(math.radians(30.0)) / SPEED_OF_SOUND * FS
    tau_i_fb = 0.012 * math.cos(math.radians(-60.0)) / SPEED_OF_SOUND * FS
    rn4 = _fit_noise(src["noise_room_8ch"][:, :4], n, offset_s=12.0).T
    rn4 *= (0.10 * _rms(speech)) / (_rms(rn4) + 1e-12)

    S4 = np.stack([s_L, _apply_fractional_delay(s_L, tau_s_fb), s_R, _apply_fractional_delay(s_R, tau_s_fb)], axis=0)
    N4 = np.stack([i_L, _apply_fractional_delay(i_L, tau_i_fb), i_R, _apply_fractional_delay(i_R, tau_i_fb)], axis=0) + rn4
    X4 = S4 + N4

    Xf = _stft_mc(X4)
    Sf = _stft_mc(S4)
    Nf = _stft_mc(N4)
    n_f, n_t = Xf.shape[1], Xf.shape[2]
    R_nn = np.einsum("cft,dft->fcd", Nf, Nf.conj()) / n_t
    R_ss = np.einsum("cft,dft->fcd", Sf, Sf.conj()) / n_t
    # Relative transfer vectors referenced to Left-front (ch0) and Right-front (ch2)
    a_L = np.zeros((n_f, 4), dtype=np.complex128)
    a_R = np.zeros((n_f, 4), dtype=np.complex128)
    for f in range(n_f):
        vals, vecs = np.linalg.eigh(0.5 * (R_ss[f] + R_ss[f].conj().T))
        v = vecs[:, -1]
        a_L[f] = v / (v[0] if abs(v[0]) > 1e-12 else 1.0)
        a_R[f] = v / (v[2] if abs(v[2]) > 1e-12 else 1.0)

    w_L = mvdr_weights(R_nn, a_L, relative_diagonal_loading=5e-3)
    w_R = mvdr_weights(R_nn, a_R, relative_diagonal_loading=5e-3)
    YL_bm = apply_beamformer(Xf, w_L)
    YR_bm = apply_beamformer(Xf, w_R)
    # Note: classic BMVDR projects all noise onto the target direction (rank-1 output -> ILD/ITD of residual noise collapses!)
    bmvdr_collapse = np.stack([_istft_1d(YL_bm, n), _istft_1d(YR_bm, n)], axis=1)

    # Partial noise estimation / reference mixing beta = 0.25 preserves binaural ambient spatial cues
    beta = 0.25
    YL_mix = (1.0 - beta) * YL_bm + beta * Xf[0]
    YR_mix = (1.0 - beta) * YR_bm + beta * Xf[2]
    bmvdr_beta025 = np.stack([_istft_1d(YL_mix, n), _istft_1d(YR_mix, n)], axis=1)

    # Measure residual-noise interaural coherence (BMVDR -> ~1.0 collapsed; beta=0.25 -> natural lower coherence)
    NL_bm = apply_beamformer(Nf, w_L)
    NR_bm = apply_beamformer(Nf, w_R)
    ic_collapse = float(abs(np.vdot(NL_bm, NR_bm)) / (np.linalg.norm(NL_bm) * np.linalg.norm(NR_bm) + 1e-12))
    NL_mix = (1.0 - beta) * NL_bm + beta * Nf[0]
    NR_mix = (1.0 - beta) * NR_bm + beta * Nf[2]
    ic_beta025 = float(abs(np.vdot(NL_mix, NR_mix)) / (np.linalg.norm(NL_mix) * np.linalg.norm(NR_mix) + 1e-12))

    # --- Sub-demo B: Hear-through comb filtering (2.0 ms latency vs 0.1 ms) using ch14.core.wearable_fusion ---
    S_mono = _stft_mc(speech)[0]
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / FS)
    ht_2ms = hear_through_response(freqs, tau_proc_s=2.0e-3, g_leak=0.85, g_ht=0.85)
    ht_01ms = hear_through_response(freqs, tau_proc_s=0.1e-3, g_leak=0.85, g_ht=0.85)
    y_ht_2ms = _istft_1d(S_mono * ht_2ms["transfer_function"][:, None], n) * 0.65
    y_ht_01ms = _istft_1d(S_mono * ht_01ms["transfer_function"][:, None], n) * 0.65

    # --- Sub-demo C: Strong wind outer air mic vs muffled bone/in-ear mic vs cross_modal_mvdr_mmse fusion ---
    wind = _fit_noise(src["noise_wind_low"], n, offset_s=0.8)
    # Scale strong real low-frequency wind rumble to SNR = -4 dB on outer air mic
    wind_air = wind * (_rms(speech) * (10.0 ** (4.0 / 20.0)) / (_rms(wind) + 1e-12))
    # Subtle broadband floor on outer mic + very low floor on occluded in-ear/bone sensor
    rng = np.random.default_rng(202614)
    y_air = speech + wind_air

    # Physical bone/in-ear relative transfer function H_occ(f): slight occlusion boost <400 Hz, steep -24 dB/oct rolloff >1 kHz
    H_occ = 1.15 / (1.0 + (freqs / 850.0) ** 3) * np.exp(-1j * 2.0 * math.pi * freqs * 0.2e-3)
    # Bone sensor has ~32 dB wind immunity + light thermal self-noise
    bone_wind = wind_air * 0.025
    bone_self = rng.standard_normal(n) * (0.012 * _rms(speech))
    bone_speech = _istft_1d(S_mono * H_occ[:, None], n)
    y_bone = bone_speech + bone_wind + bone_self

    # Cross-modal MVDR+MMSE fusion calling ch14.core.wearable_fusion.cross_modal_mvdr_mmse per frequency!
    Y_air_f = _stft_mc(y_air)[0]
    Y_bone_f = _stft_mc(y_bone)[0]
    N_air_f = _stft_mc(wind_air)[0]
    N_bone_f = _stft_mc(bone_wind + bone_self)[0]
    Z_fuse = np.zeros_like(Y_air_f)
    S_fuse = np.zeros_like(Y_air_f)
    N_fuse = np.zeros_like(Y_air_f)
    for f in range(n_f):
        phi_s = max(float(np.mean(np.abs(S_mono[f]) ** 2)), 1e-10)
        N_vec = np.stack([N_air_f[f], N_bone_f[f]], axis=0)
        Rnn_f = (N_vec @ N_vec.conj().T) / n_t + 1e-9 * np.eye(2)
        Rnn_f = 0.5 * (Rnn_f + Rnn_f.conj().T)
        res = cross_modal_mvdr_mmse(complex(H_occ[f]), Rnn_f, phi_s=phi_s)
        w_f = res["w_mmse"]
        obs = np.stack([Y_air_f[f], Y_bone_f[f]], axis=0)
        sig_v = np.stack([S_mono[f], S_mono[f] * H_occ[f]], axis=0)
        Z_fuse[f] = w_f.conj() @ obs
        S_fuse[f] = w_f.conj() @ sig_v
        N_fuse[f] = w_f.conj() @ N_vec

    y_fusion = _istft_1d(Z_fuse, n)
    # Match outer-mic peak scale gently so common export gain keeps all 7 clips loud & clear
    wind_peak_guard = min(1.0, 0.72 / (float(np.max(np.abs(y_air))) + 1e-12))
    if wind_peak_guard < 1.0:
        # Scale sub-demo C uniformly by wind_peak_guard to preserve exact A/B/C relative levels
        y_air = y_air * wind_peak_guard
        y_bone = y_bone * wind_peak_guard
        y_fusion = y_fusion * wind_peak_guard

    return {
        "group": "G11",
        "chapters": ["14"],
        "title_zh": "空间可穿戴耳塞：双耳坍缩、通透铁桶梳状与强风气骨融合",
        "title_en": "Spatial Wearable Earbuds: Binaural Collapse, Hear-Through Comb & Air-Bone Wind Fusion",
        "source_keys": ["en_female_1", "en_male_1", "hrir_030", "hrir_300", "noise_wind_low", "noise_room_8ch"],
        "clips": [
            {
                "id": "g11_bmvdr_collapse",
                "signal": bmvdr_collapse,
                "title_zh": "双耳 BMVDR（立体声：残余声场坍缩到头中）",
                "title_en": "Binaural BMVDR (Stereo: Noise Collapses Inside Head)",
                "listen_note_zh": f"单目标约束使左右耳残余噪声高度相干（|IC|={ic_collapse:.2f}），佩戴耳机感到环境声坍缩到头颅中央。",
                "listen_note_en": f"Single-target BMVDR collapses residual noise coherence to |IC|={ic_collapse:.2f}, pulling the scene inside the head.",
                "metrics": {"residual_noise_ic": round(ic_collapse, 3)},
            },
            {
                "id": "g11_bmvdr_mix_beta025",
                "signal": bmvdr_beta025,
                "title_zh": "BMVDR + 参考混合 β = 0.25（立体声：空间感回耳外）",
                "title_en": "BMVDR + Reference Mix β = 0.25 (Stereo: Externalized)",
                "listen_note_zh": f"混入 25% 原始双耳参考后残余相干度降至 {ic_beta025:.2f}，兼顾降噪与自然耳外空间感。",
                "listen_note_en": f"Blending 25% reference mic lowers noise coherence to {ic_beta025:.2f}, restoring natural out-of-head space.",
                "metrics": {"residual_noise_ic": round(ic_beta025, 3), "beta": 0.25},
            },
            {
                "id": "g11_hearthrough_2ms_comb",
                "signal": y_ht_2ms,
                "title_zh": "通透模式 2.0 ms 延迟（铁桶状梳状滤波）",
                "title_en": "Hear-Through 2.0 ms Latency (Metallic Comb Filter)",
                "listen_note_zh": "直达漏声与 2 ms 延迟电声叠加，每 500 Hz 出现深凹口（语谱图可见水平条纹），人声像隔着铁桶说话。",
                "listen_note_en": "Direct leak plus 2.0 ms electronic path carves 500 Hz comb notches (horizontal stripes), sounding hollow and metallic.",
                "metrics": {"latency_ms": 2.0, "notch_spacing_hz": 500.0},
            },
            {
                "id": "g11_hearthrough_01ms_transparent",
                "signal": y_ht_01ms,
                "title_zh": "通透模式 0.1 ms 超低延迟（透明自然）",
                "title_en": "Hear-Through 0.1 ms Latency (Transparent)",
                "listen_note_zh": "延迟压缩至 0.1 ms 后首个凹口推至 5 kHz 以上，语音频带内通透自然、铁桶味彻底消失。",
                "listen_note_en": "Reducing path latency to 0.1 ms pushes the first comb notch above 5 kHz, yielding transparent natural speech.",
                "metrics": {"latency_ms": 0.1, "first_notch_hz": 5000.0},
            },
            {
                "id": "g11_wind_outer_mic",
                "signal": y_air,
                "title_zh": "强风下外置气导麦（低频风噪轰鸣遮蔽）",
                "title_en": "Outer Air Mic in Strong Wind (Low-Freq Rumble)",
                "listen_note_zh": "真实强低频风噪冲击外麦，400 Hz 以下隆隆声淹没语音基音（语谱图底部通亮）。",
                "listen_note_en": "Real low-frequency wind rumble overwhelms the outer air microphone below 400 Hz.",
                "metrics": {"snr_db": round(_snr_db(speech, wind_air), 2)},
            },
            {
                "id": "g11_inner_bone_muffled",
                "signal": y_bone,
                "title_zh": "耳内/骨导传感器（抗风极强但高频发闷）",
                "title_en": "In-Ear / Bone Sensor (Wind-Immune but Muffled)",
                "listen_note_zh": "风噪几乎全消，但受颅骨与耳道组织陡峭低通衰减，1 kHz 以上齿音丢失、听起来发闷。",
                "listen_note_en": "Wind disappears, but steep tissue low-pass above 1 kHz removes consonants and leaves a muffled voice.",
                "metrics": {"snr_db": round(_snr_db(bone_speech, bone_wind + bone_self), 2)},
            },
            {
                "id": "g11_air_bone_fusion",
                "signal": y_fusion,
                "title_zh": "气骨跨模态最优融合（干净抗风 + 高频清亮）",
                "title_en": "Cross-Modal Air-Bone Fusion (Clean & Crisp)",
                "listen_note_zh": "频域跨模态 MVDR+MMSE 低频借骨导避风、高频借外麦补全齿音，同时兼得干净与清亮。",
                "listen_note_en": "Frequency-wise cross-modal MVDR+MMSE draws clean lows from bone and crisp highs from air.",
                "metrics": {"snr_db": round(_snr_db(_istft_1d(S_fuse, n), _istft_1d(N_fuse, n)), 2)},
            },
        ],
    }


def _build_g12(src: dict[str, np.ndarray]) -> dict[str, Any]:
    """G12 (Ch15 TSE/AV): Target silent for first 1.5 s; silence floor clean vs pure SI-SDR leak vs 160 ms AV lag."""
    dur = 4.0
    n = int(round(dur * FS))
    interf_male = _trim_and_norm_speech(src["zh_male_1"], dur, target_rms=0.125)
    target_raw = _trim_and_norm_speech(src["zh_female_1"], 2.5, target_rms=0.13)

    # Target female is strictly silent for [0.0 s, 1.50 s], then speaks in [1.50 s, 3.85 s]
    t_on = 1.50
    t_off = 3.85
    i_on = int(round(t_on * FS))
    i_off = int(round(t_off * FS))
    target = np.zeros(n, dtype=np.float64)
    target[i_on:i_off] = _fade_edges(target_raw[: i_off - i_on], 12.0)

    # 2-mic spatial mix (target at 0 deg, interferer at +50 deg)
    pos_x = np.array([0.0, 0.055], dtype=np.float64)
    s_mc = _simulate_ula_source(target, pos_x, 0.0)
    i_mc = _simulate_ula_source(interf_male, pos_x, 50.0)
    mix_mc = s_mc + i_mc

    X_ft = _stft_mc(mix_mc[0])[0]
    S_ft = _stft_mc(target)[0]
    I_ft = _stft_mc(interf_male)[0]
    n_f, n_t = X_ft.shape
    t_frames = np.arange(n_t) * HOP / FS

    # Ideal soft extraction mask during active speech
    ps = np.abs(S_ft) ** 2
    pi = np.abs(I_ft) ** 2
    mask_ideal = ps / (ps + pi + 1e-10)

    # 1. Dual-state silence-floor TSE: cleanly suppresses [0, 1.5 s] to -50 dB floor and extracts target cleanly
    mask_clean = np.where((t_frames >= t_on)[None, :], mask_ideal, 0.002)
    y_clean = _istft_1d(X_ft * mask_clean, n)

    # 2. Pure SI-SDR trained pathology: scale-invariant loss has zero gradient penalty on arbitrary scaled leakage during silent segments!
    # Realistic leakage (~ -13 dB intermittent male bleed-through during 0..1.5 s)
    leak_env = 0.24 * (0.65 + 0.35 * np.sin(2.0 * math.pi * 1.8 * t_frames))
    mask_leak = np.where((t_frames >= t_on)[None, :], mask_ideal, leak_env[None, :])
    y_sisdr_leak = _istft_1d(X_ft * mask_leak, n)

    # 3. AV camera/ISP lag 160 ms: lip-activity visual gate opens 160 ms late -> chops word-initial consonant!
    # Apply ch15.core.av_alignment.av_confidence_gated_mask with visual confidence alpha_v = 0.92
    lag_s = 0.160
    # Visual lip-open gate delayed by 160 ms at main speech onset and after brief mid-phrase pauses
    frame_energy = np.mean(ps, axis=0)
    audio_active = frame_energy > 0.04 * float(np.max(frame_energy))
    # Detect onset edges (transition from silent to active) and shift visual gate opening late by 160 ms
    lag_frames = int(round(lag_s / (HOP / FS)))
    vis_gate = np.zeros(n_t, dtype=np.float64)
    for fi in range(n_t):
        if fi >= lag_frames and audio_active[fi - lag_frames]:
            vis_gate[fi] = 1.0
    mask_av_lagged = mask_clean * vis_gate[None, :]
    # Combine audio mask & lagged AV mask via ch15 kernel (high visual trust alpha_v = 0.92)
    mask_fused_lag = av_confidence_gated_mask(mask_clean, mask_av_lagged, alpha_v=0.92)
    y_av_lag = _istft_1d(X_ft * mask_fused_lag, n)

    # Metrics: silence segment leakage dBFS [0.1, 1.45 s] & onset consonant retention [1.50, 1.66 s]
    sil_sl = slice(int(0.1 * FS), int(1.45 * FS))
    ons_sl = slice(i_on, int(round((t_on + lag_s) * FS)))
    ons_clean_e = float(np.sum(y_clean[ons_sl] ** 2)) + 1e-18
    ons_lag_db = float(10.0 * math.log10((float(np.sum(y_av_lag[ons_sl] ** 2)) + 1e-18) / ons_clean_e))

    hl_sil = [
        {
            "start_s": 0.0,
            "end_s": 1.5,
            "color": AMBER,
            "label_zh": "前 1.5s 目标静默",
            "label_en": "1.5s Target Silence",
        }
    ]
    hl_lag = [
        {
            "start_s": 0.0,
            "end_s": 1.5,
            "color": AMBER,
            "label_zh": "前 1.5s 目标静默",
            "label_en": "1.5s Target Silence",
        },
        {
            "start_s": 1.5,
            "end_s": 1.66,
            "color": RED,
            "label_zh": "视觉滞后切词首",
            "label_en": "160ms Lag Clip",
        },
    ]

    return {
        "group": "G12",
        "chapters": ["15"],
        "title_zh": "条件目标提取 TSE：前 1.5 s 沉默防漏与 160 ms 视觉滞后切词首",
        "title_en": "Conditional TSE: 1.5 s Target Silence Leakage & 160 ms Visual-Lag Onset Clipping",
        "source_keys": ["zh_male_1", "zh_female_1"],
        "clips": [
            {
                "id": "g12_mix_target_silent_1p5s",
                "signal": mix_mc[0],
                "title_zh": "双人混合（前 1.5 s 仅干扰男声，1.5 s 后目标女声开口）",
                "title_en": "Mix (Target Silent 0–1.5 s; Enters at 1.5 s)",
                "listen_note_zh": "0–1.5 s 仅有干扰男声说话、目标女声完全沉默；1.5 s 起目标女声加入形成双人重叠。",
                "listen_note_en": "Only the male interferer speaks during 0–1.5 s; the target female joins at 1.5 s.",
                "highlights": hl_sil,
                "metrics": {"silence_rms_dbfs": round(_dbfs(_rms(mix_mc[0, sil_sl])), 2)},
            },
            {
                "id": "g12_tse_silence_floor_clean",
                "signal": y_clean,
                "title_zh": "含沉默能量地板的双态 TSE（前段静谧、1.5 s 完整开口）",
                "title_en": "Silence-Floor Dual-State TSE (Clean Onset)",
                "listen_note_zh": "前 1.5 s 稳健保持安静不漏串音，1.5 s 准时完整提取目标女声字头与正文。",
                "listen_note_en": "Stays silent during 0–1.5 s without bleed-through and captures the full female onset at 1.5 s.",
                "highlights": hl_sil,
                "metrics": {"silence_rms_dbfs": round(_dbfs(_rms(y_clean[sil_sl])), 2), "onset_160ms_db": 0.0},
            },
            {
                "id": "g12_tse_pure_sisdr_leak",
                "signal": y_sisdr_leak,
                "title_zh": "纯 SI-SDR 病态输出（前 1.5 s 沉默段明显漏声串台）",
                "title_en": "Pure SI-SDR Pathology (Target-Silent Leakage)",
                "listen_note_zh": "仅用尺度不变损失训练时，前 1.5 s 目标沉默段无法压零，清晰漏出干扰男声残余。",
                "listen_note_en": "Scale-invariant SI-SDR fails to penalize non-zero leakage during target silence, letting male speech bleed through.",
                "highlights": hl_sil,
                "metrics": {"silence_rms_dbfs": round(_dbfs(_rms(y_sisdr_leak[sil_sl])), 2)},
            },
            {
                "id": "g12_av_lag_160ms_clipped",
                "signal": y_av_lag,
                "title_zh": "视觉唇动滞后 160 ms（1.50–1.66 s 词首辅音被生生切掉）",
                "title_en": "160 ms Visual-Lag Gate (Word-Initial Consonants Clipped)",
                "listen_note_zh": "摄像头/ISP 延迟 160 ms 使唇动门控晚开，1.50–1.66 s 词首声母与起音被硬生生吞字切除。",
                "listen_note_en": "A 160 ms camera/ISP lag delays the lip-activity gate, clipping 1.50–1.66 s word-initial consonants.",
                "highlights": hl_lag,
                "metrics": {
                    "av_lag_ms": 160.0,
                    "silence_rms_dbfs": round(_dbfs(_rms(y_av_lag[sil_sl])), 2),
                    "onset_160ms_db": round(ons_lag_db, 2),
                },
            },
        ],
    }


GROUP_BUILDERS = [
    _build_g01,
    _build_g02,
    _build_g03,
    _build_g04,
    _build_g05,
    _build_g06,
    _build_g07,
    _build_g08,
    _build_g09,
    _build_g10,
    _build_g11,
    _build_g12,
]


# ---------------------------------------------------------------------------
# NOTICE.txt writer
# ---------------------------------------------------------------------------
def _annotate_source_usage(
    cache_sources: dict[str, dict[str, Any]],
    groups_out: list[dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], list[str], list[str], str]:
    used_by_groups: dict[str, list[str]] = {k: [] for k in cache_sources}
    for g in groups_out:
        gid = str(g["group"])
        for sk in g["source_keys"]:
            if sk not in used_by_groups:
                raise KeyError(f"Group {gid} references unknown source key: {sk}")
            if gid not in used_by_groups[sk]:
                used_by_groups[sk].append(gid)

    annotated: dict[str, dict[str, Any]] = {}
    used_keys: list[str] = []
    unused_keys: list[str] = []
    for key, rec in cache_sources.items():
        g_list = used_by_groups[key]
        is_used = len(g_list) > 0
        if is_used:
            used_keys.append(key)
        else:
            unused_keys.append(key)
        item = dict(rec)
        item["used_in_clinic"] = is_used
        item["used_by_groups"] = g_list
        annotated[key] = item

    unused_sorted = sorted(unused_keys)
    note = (
        f"Of the {len(annotated)} files in the external cache manifest, {len(used_keys)} directly feed "
        f"the current {len(groups_out)}-group, 53-clip clinic (8 speech clips, 2 REVERB 2014 RIRs, "
        f"4 noise recordings, and 3 SADIE II HRIRs); the remaining {len(unused_sorted)} cached files "
        f"({', '.join(unused_sorted)}) are reserved from the same upstream fetch batch and are not "
        "referenced by the current 53 clips."
    )
    return annotated, used_keys, unused_sorted, note


def _write_notice(
    out_dir: Path,
    sources_annotated: dict[str, dict[str, Any]],
    used_keys: list[str],
    unused_keys: list[str],
    source_usage_note: str,
) -> None:
    lines = [
        "REAL AUDIO LISTENING CLINIC — THIRD-PARTY ATTRIBUTION & PROVENANCE NOTICE",
        "=========================================================================",
        "",
        "All audio clips in assets/real_audio_clinic/audio/ are derived offline from",
        "genuine open-licensed human speech recordings, measured room impulse responses",
        "(RIRs), real ambient/mechanical/wind noise recordings, and measured binaural",
        "head-related impulse responses (HRIRs), processed using the pure-NumPy array",
        "signal processing kernels in codes/chapters/ via scripts/make_real_audio_clinic.py.",
        "",
        "Licenses included in this directory:",
        "  - LICENSE-APACHE-2.0.txt : Apache License, Version 2.0",
        "  - LICENSE-CC-BY-4.0.txt  : Creative Commons Attribution 4.0 International",
        "",
        "Upstream Datasets Used:",
        "  1. AISHELL-3 (Apache-2.0) — Mandarin multi-speaker speech corpus",
        "     Copyright Beijing Shell Shell Technology Co., Ltd.",
        "     https://huggingface.co/datasets/AISHELL/AISHELL-3",
        "  2. LibriSpeech ASR Corpus, test-clean (CC BY 4.0, OpenSLR SLR12)",
        "     Vassil Panayotov, Guoguo Chen, Daniel Povey, Sanjeev Khudanpur",
        "     https://www.openslr.org/12",
        "  3. OpenSLR SLR28 RIRS_NOISES (Apache-2.0) — REVERB 2014 real room RIRs & real noises",
        "     Tom Ko, Vijayaditya Peddinti, Daniel Povey, Michael L. Seltzer, Sanjeev Khudanpur",
        "     https://www.openslr.org/28",
        "  4. SADIE II Database, Subject D2 KU100 Dummy Head (Apache-2.0)",
        "     Calum Armstrong, Lewis Thresh, Damian Murphy, Gavin Kearney (University of York)",
        "     https://zenodo.org/records/12092466",
        "",
        "External Cache Usage Accounting:",
        f"  - Cached source files listed below : {len(sources_annotated)}",
        f"  - Directly used in current 53 clips: {len(used_keys)}",
        f"  - Cached / reserved (unused)       : {len(unused_keys)} ({', '.join(unused_keys)})",
        f"  - Note: {source_usage_note}",
        "",
        "Exact Source Files & SHA-256 Digests:",
        "-------------------------------------",
    ]
    for key, rec in sources_annotated.items():
        if rec["used_in_clinic"]:
            status_line = f"  Status: USED in {', '.join(rec['used_by_groups'])}"
        else:
            status_line = "  Status: CACHED / RESERVED (upstream batch cache; not directly referenced by current 53 clips)"
        lines.append(f"- [{key}] {rec['dataset']} | ID: {rec['utterance_id']} | License: {rec['license']}")
        lines.append(status_line)
        lines.append(f"  URL: {rec['source_url']}")
        if "archive_member" in rec:
            lines.append(f"  Archive member: {rec['archive_member']}")
        lines.append(
            f"  Format: {rec['sample_rate']} Hz, {rec['channels']} ch, {rec['duration_s']} s, {rec['bytes']} bytes"
        )
        lines.append(f"  SHA-256: {rec['sha256']}")
    lines.append("")
    notice_path = out_dir / "NOTICE.txt"
    tmp = notice_path.with_suffix(".txt.tmp")
    tmp.write_text("\n".join(lines), encoding="utf-8")
    os.replace(tmp, notice_path)


# ---------------------------------------------------------------------------
# Build, Metadata Refresh & Read-Only Check Entrypoints
# ---------------------------------------------------------------------------
def _read_pcm16_wav(wav_path: Path) -> tuple[np.ndarray, int]:
    """Read a 16-bit PCM WAV file using stdlib wave + NumPy (zero soundfile dependency)."""
    with wave.open(str(wav_path), "rb") as wf:
        comp = wf.getcomptype()
        if comp != "NONE":
            raise ValueError(f"Unsupported WAV compression {comp!r} in {wav_path}")
        sampwidth = wf.getsampwidth()
        if sampwidth != 2:
            raise ValueError(f"Expected 16-bit PCM (sampwidth=2), got {sampwidth} in {wav_path}")
        nch = wf.getnchannels()
        fs = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    expected_bytes = nframes * nch * sampwidth
    if len(raw) != expected_bytes:
        raise ValueError(
            f"Truncated WAV payload in {wav_path}: got {len(raw)} bytes, expected {expected_bytes}"
        )
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch)
    return data, int(fs)


def build_clinic(cache_dir: Path, out_dir: Path, *, refresh_manifest_only: bool = False) -> dict[str, Any]:
    import soundfile as sf

    audio_dir = out_dir / "audio"
    plots_dir = out_dir / "plots"
    audio_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    # Verify license files exist
    for lic in ("LICENSE-APACHE-2.0.txt", "LICENSE-CC-BY-4.0.txt"):
        if not (out_dir / lic).is_file():
            raise FileNotFoundError(f"Missing required license text: {out_dir / lic}")

    existing_clips_by_id: dict[str, dict[str, Any]] = {}
    if refresh_manifest_only:
        existing_manifest_path = out_dir / "MANIFEST.json"
        if not existing_manifest_path.is_file():
            raise FileNotFoundError(f"Cannot --refresh-manifest without existing {existing_manifest_path}")
        existing_manifest = json.loads(existing_manifest_path.read_text(encoding="utf-8"))
        existing_clips_by_id = {c["id"]: c for c in existing_manifest["clips"]}

    src, cache_manifest = _load_real_sources(cache_dir)

    groups_out: list[dict[str, Any]] = []
    clips_out: list[dict[str, Any]] = []
    total_wav_bytes = 0
    total_img_bytes = 0

    for builder in GROUP_BUILDERS:
        g = builder(src)
        gid = g["group"]
        mode_tag = "refresh-manifest" if refresh_manifest_only else "build"
        print(f"[{mode_tag}] {gid}: {g['title_zh']} ({len(g['clips'])} clips)", flush=True)

        # Compute strict group-wide common export gain so peak across group == -1.0 dBFS (0.89125)
        max_peak = 0.0
        for c in g["clips"]:
            sig = np.asarray(c["signal"], dtype=np.float64)
            if not np.all(np.isfinite(sig)):
                raise ValueError(f"Non-finite audio generated in {c['id']}")
            max_peak = max(max_peak, float(np.max(np.abs(sig))))
        if max_peak <= 0.0:
            raise ValueError(f"Zero-amplitude group {gid}")
        common_gain = float(0.8912509381337456 / max_peak)  # -1.0 dBFS ceiling

        clip_ids = []
        for c in g["clips"]:
            cid = str(c["id"])
            clip_ids.append(cid)
            sig = np.asarray(c["signal"], dtype=np.float64) * common_gain
            if sig.ndim == 1:
                channels = 1
                samples = int(sig.shape[0])
            else:
                channels = int(sig.shape[1])
                samples = int(sig.shape[0])
            peak = float(np.max(np.abs(sig)))
            rms = _rms(sig)
            if peak > 0.999:
                raise ValueError(f"Unexpected clipping in {cid}: peak={peak}")

            wav_rel = f"audio/{cid}.wav"
            wav_path = out_dir / wav_rel
            img_rel = f"plots/{cid}.webp"
            img_path = out_dir / img_rel
            highlights = c.get("highlights", [])

            if refresh_manifest_only:
                if not wav_path.is_file() or not img_path.is_file():
                    raise FileNotFoundError(f"Missing existing asset for {cid}: {wav_path} / {img_path}")
                buf = io.BytesIO()
                sf.write(buf, sig, FS, subtype="PCM_16", format="WAV")
                mem_wav_sha = hashlib.sha256(buf.getvalue()).hexdigest()
                disk_wav_sha = _sha256_file(wav_path)
                if mem_wav_sha != disk_wav_sha:
                    raise ValueError(
                        f"--refresh-manifest aborted: regenerated WAV bytes differ for {cid} "
                        f"({mem_wav_sha} != {disk_wav_sha})"
                    )
                wav_sha = disk_wav_sha
                wav_bytes = wav_path.stat().st_size
                total_wav_bytes += wav_bytes
                img_sha = _sha256_file(img_path)
                img_bytes = img_path.stat().st_size
                total_img_bytes += img_bytes
                plot_meta = existing_clips_by_id[cid]["plot_meta"]
            else:
                tmp_wav = wav_path.with_suffix(".wav.tmp")
                sf.write(str(tmp_wav), sig, FS, subtype="PCM_16", format="WAV")
                os.replace(tmp_wav, wav_path)
                wav_bytes = wav_path.stat().st_size
                total_wav_bytes += wav_bytes
                wav_sha = _sha256_file(wav_path)

                plot_meta = _render_dual_plot(sig, img_path, highlights=highlights)
                img_bytes = img_path.stat().st_size
                total_img_bytes += img_bytes
                img_sha = _sha256_file(img_path)

            clips_out.append(
                {
                    "id": cid,
                    "group": gid,
                    "chapters": g["chapters"],
                    "file": wav_rel,
                    "image": img_rel,
                    "sha256": wav_sha,
                    "image_sha256": img_sha,
                    "wav_bytes": wav_bytes,
                    "image_bytes": img_bytes,
                    "fs": FS,
                    "channels": channels,
                    "samples": samples,
                    "duration_s": round(samples / FS, 4),
                    "common_export_gain": round(common_gain, 8),
                    "rms_dbfs": round(_dbfs(rms), 2),
                    "peak_dbfs": round(_dbfs(peak), 2),
                    "plot_meta": plot_meta,
                    "highlights": highlights,
                    "title_zh": c["title_zh"],
                    "title_en": c["title_en"],
                    "listen_note_zh": c["listen_note_zh"],
                    "listen_note_en": c["listen_note_en"],
                    "metrics": c.get("metrics", {}),
                }
            )

        groups_out.append(
            {
                "group": gid,
                "chapters": g["chapters"],
                "title_zh": g["title_zh"],
                "title_en": g["title_en"],
                "common_export_gain": round(common_gain, 8),
                "source_keys": g["source_keys"],
                "clip_ids": clip_ids,
            }
        )

    sources_annotated, used_keys, unused_keys, source_usage_note = _annotate_source_usage(
        cache_manifest["sources"], groups_out
    )
    _write_notice(out_dir, sources_annotated, used_keys, unused_keys, source_usage_note)

    manifest = {
        "schema_version": 1,
        "generator": "scripts/make_real_audio_clinic.py",
        "fetcher": "scripts/fetch_real_audio_sources.py",
        "sample_rate_hz": FS,
        "bit_depth": 16,
        "group_count": len(groups_out),
        "clip_count": len(clips_out),
        "source_cache_count": len(sources_annotated),
        "used_source_count": len(used_keys),
        "used_source_keys": used_keys,
        "unused_cached_source_keys": unused_keys,
        "source_usage_note": source_usage_note,
        "total_wav_bytes": total_wav_bytes,
        "total_image_bytes": total_img_bytes,
        "licenses": ["Apache-2.0", "CC-BY-4.0"],
        "sources": sources_annotated,
        "groups": groups_out,
        "clips": clips_out,
    }
    manifest_path = out_dir / "MANIFEST.json"
    tmp_m = manifest_path.with_suffix(".json.tmp")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)
    action_label = "Refreshed manifest/notice (53 WAV SHA-256 verified unchanged)" if refresh_manifest_only else "Generated"
    print(
        f"[done] {action_label}: {len(groups_out)} groups, {len(clips_out)} WAV clips "
        f"({total_wav_bytes / (1024 * 1024):.2f} MiB WAV + {total_img_bytes / (1024 * 1024):.2f} MiB WebP); "
        f"sources: {len(used_keys)}/{len(sources_annotated)} used, {len(unused_keys)} cached/reserved.",
        flush=True,
    )
    return manifest


def check_clinic(out_dir: Path) -> dict[str, Any]:
    """Strict read-only integrity check of all generated real-audio clinic assets."""
    manifest_path = out_dir / "MANIFEST.json"
    for req_file in ("MANIFEST.json", "NOTICE.txt", "LICENSE-APACHE-2.0.txt", "LICENSE-CC-BY-4.0.txt"):
        p = out_dir / req_file
        if not p.is_file() or p.stat().st_size == 0:
            raise FileNotFoundError(f"Missing or empty required clinic file: {p}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    groups = manifest["groups"]
    clips = manifest["clips"]
    if len(groups) != 12:
        raise ValueError(f"Expected 12 groups, found {len(groups)}")
    if len(clips) != manifest["clip_count"]:
        raise ValueError(f"clip_count mismatch: {len(clips)} != {manifest['clip_count']}")

    group_gains = {g["group"]: g["common_export_gain"] for g in groups}
    expected_wavs = set()
    expected_imgs = set()
    wav_bytes_sum = 0
    img_bytes_sum = 0

    for c in clips:
        cid = c["id"]
        gid = c["group"]
        if c["common_export_gain"] != group_gains[gid]:
            raise ValueError(f"Group export gain mismatch for {cid}")

        wav_path = out_dir / c["file"]
        img_path = out_dir / c["image"]
        expected_wavs.add(wav_path.name)
        expected_imgs.add(img_path.name)
        if not wav_path.is_file():
            raise FileNotFoundError(f"Missing WAV: {wav_path}")
        if not img_path.is_file():
            raise FileNotFoundError(f"Missing WebP plot: {img_path}")

        if _sha256_file(wav_path) != c["sha256"]:
            raise ValueError(f"WAV SHA-256 mismatch for {cid}")
        if _sha256_file(img_path) != c["image_sha256"]:
            raise ValueError(f"Image SHA-256 mismatch for {cid}")

        wav_bytes_sum += wav_path.stat().st_size
        img_bytes_sum += img_path.stat().st_size

        data, fs = _read_pcm16_wav(wav_path)
        if int(fs) != FS:
            raise ValueError(f"Unexpected fs={fs} for {cid}")
        actual_ch = 1 if data.ndim == 1 else int(data.shape[1])
        actual_n = int(data.shape[0])
        if actual_ch != c["channels"] or actual_n != c["samples"]:
            raise ValueError(f"Shape mismatch for {cid}: ({actual_n}, {actual_ch})")
        if not np.all(np.isfinite(data)):
            raise ValueError(f"Non-finite samples in {cid}")
        peak = float(np.max(np.abs(data)))
        if peak <= 1e-4 or peak > 0.995:
            raise ValueError(f"Abnormal peak {peak:.4f} in {cid}")

        with Image.open(img_path) as im:
            if im.size != (PLOT_W, PLOT_H):
                raise ValueError(f"Unexpected WebP dimensions {im.size} for {cid}")
        pm = c["plot_meta"]
        if not (
            0.0 <= pm["plot_x0_pct"] < pm["plot_x1_pct"] <= 100.0
            and 0.0 <= pm["wave_y0_pct"] < pm["wave_y1_pct"] <= 100.0
            and 0.0 <= pm["spec_y0_pct"] < pm["spec_y1_pct"] <= 100.0
        ):
            raise ValueError(f"Invalid plot_meta bounds in {cid}: {pm}")

    # Ensure zero stray/orphan files inside audio/ and plots/
    actual_wavs = {p.name for p in (out_dir / "audio").iterdir() if not p.name.startswith(".")}
    actual_imgs = {p.name for p in (out_dir / "plots").iterdir() if not p.name.startswith(".")}
    if actual_wavs != expected_wavs:
        raise ValueError(f"Orphan/missing WAV files: diff={actual_wavs ^ expected_wavs}")
    if actual_imgs != expected_imgs:
        raise ValueError(f"Orphan/missing WebP files: diff={actual_imgs ^ expected_imgs}")
    if wav_bytes_sum != manifest["total_wav_bytes"] or img_bytes_sum != manifest["total_image_bytes"]:
        raise ValueError("Byte total mismatch in MANIFEST.json")

    # Verify source-usage accounting matches group references
    sources_map = manifest["sources"]
    referenced_keys = sorted({sk for g in groups for sk in g["source_keys"]})
    unreferenced_keys = sorted(set(sources_map.keys()) - set(referenced_keys))
    if manifest.get("source_cache_count") != len(sources_map):
        raise ValueError(f"source_cache_count mismatch: {manifest.get('source_cache_count')} != {len(sources_map)}")
    if sorted(manifest.get("used_source_keys", [])) != referenced_keys:
        raise ValueError("used_source_keys mismatch against groups[*].source_keys")
    if sorted(manifest.get("unused_cached_source_keys", [])) != unreferenced_keys:
        raise ValueError("unused_cached_source_keys mismatch against unreferenced cached sources")
    for key, rec in sources_map.items():
        if bool(rec.get("used_in_clinic")) != (key in referenced_keys):
            raise ValueError(f"used_in_clinic flag mismatch for source {key}")

    print(
        f"[check ok] {len(groups)} groups, {len(clips)} WAVs "
        f"({wav_bytes_sum / (1024 * 1024):.2f} MiB) + {len(clips)} WebPs "
        f"({img_bytes_sum / (1024 * 1024):.2f} MiB), "
        f"sources {len(referenced_keys)}/{len(sources_map)} used ({len(unreferenced_keys)} reserved), "
        "all SHA-256 & DSP checks passed.",
        flush=True,
    )
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--check", action="store_true", help="Read-only verification of generated clinic assets.")
    parser.add_argument(
        "--refresh-manifest",
        action="store_true",
        help="Refresh MANIFEST.json and NOTICE.txt only after verifying all 53 WAV SHA-256 digests stay byte-identical.",
    )
    args = parser.parse_args(argv)
    if args.check:
        check_clinic(args.out_dir)
    elif args.refresh_manifest:
        build_clinic(args.cache_dir, args.out_dir, refresh_manifest_only=True)
    else:
        build_clinic(args.cache_dir, args.out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
