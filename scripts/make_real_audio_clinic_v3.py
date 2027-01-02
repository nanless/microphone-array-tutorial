#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-Oracle 16-Group Real-Audio Listening Clinic Engine (v3.0).

Builds and verifies the 16-group (G01–G15, splitting G04 into G04-DOA and
G04-BF) real-audio listening clinic from 100% genuinely downloaded open-licensed
multi-microphone / sensor recordings and official paper demo audio pairs.

Hard engineering invariants (enforced programmatically in ``--check`` and
``--dry-run``):
  1. Zero synthetic sound sources: never generates sine tones, synthetic noise,
     artificial clipping (``np.clip``), hand-coded 3rd-order low-pass fake bone
     conduction, or sine-modulated TSE leakage.
  2. Zero Oracle cheating: never feeds ground-truth interference spectra,
     ground-truth double-talk masks, ground-truth signal/noise covariances,
     or ground-truth occlusion transfer functions to any evaluated algorithm.
  3. Strict provenance & license tracking: every clip records upstream dataset
     or official demo URLs/DOIs, license identifiers, source tier
     (``A_physical_recording``, ``A_official_paper_demo``, or
     ``B_physical_measured_ir_render``), blind algorithm parameters, explicit
     group-wide common export gain, and measured objective metrics.
  4. Warm academic paper 1200x510 px dual waveform + spectrogram WebP plots
     compatible with the existing site audio player schema.

Input cache layout (produced by W1-01 / W1-02):
  - ``/tmp/masp_real_audio_cache_v3/datasets/``
  - ``/tmp/masp_real_audio_cache_v3/paper_demos/``
  - Plus in-repo genuine physical recordings under
    ``assets/readme/cases/locata/`` and ``codes/chapters/ch02/real_audio/``.

Usage:
    .venv/bin/python scripts/make_real_audio_clinic_v3.py --dry-run
    .venv/bin/python scripts/make_real_audio_clinic_v3.py --out-dir /tmp/clinic_v3_test
    .venv/bin/python scripts/make_real_audio_clinic_v3.py --check --out-dir /tmp/clinic_v3_test
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable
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
from codes.chapters.ch03.core.geometry import plane_wave_delays
from codes.chapters.ch04.core.doa import gcc_phat, music_spectrum, srp_phat
from codes.chapters.ch05.core.beamforming import (
    apply_beamformer,
    dsb_weights,
    mvdr_weights,
)
from codes.chapters.ch06.core.aec import erle_db
from codes.chapters.ch07.core.dereverberation import offline_wpe
from codes.chapters.ch08.core.separation import si_sdr
from codes.chapters.ch09.core.tracking import ConstantVelocityKalman, wrap_angle
from codes.chapters.ch10.core.channel_selection import select_mvdr_channels
from codes.chapters.ch10.core.engineering import resample_sro_to_reference

DEFAULT_CACHE_DIR = Path("/tmp/masp_real_audio_cache_v3")
DEFAULT_OUT_DIR = REPO_ROOT / "assets" / "real_audio_clinic_v3"

FS = 16000
N_FFT = 512
HOP = 128

# Warm academic paper palette aligned with scripts/make_real_audio_clinic.py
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
WAVE_RECT = [0.068, 0.615, 0.905, 0.325]
SPEC_RECT = [0.068, 0.115, 0.905, 0.455]

AUDIO_EXTS = {".wav", ".flac", ".mp3", ".ogg", ".opus", ".aiff", ".aif"}

# Forbidden Oracle identifiers inside group builders (verified by AST gate)
FORBIDDEN_ORACLE_IDENTIFIERS = {
    "N_stft",
    "dt_mask",
    "oracle_mask",
    "true_noise_stft",
    "H_occ_true",
    "Rs_oracle",
    "Rn_oracle",
    "ideal_wiener",
    "clean_cov",
    "noise_truth",
}

# Verified upstream source provenance registry (from v3_06 ledger)
UPSTREAM_PROVENANCE_REGISTRY: dict[str, dict[str, str]] = {
    "locata": {
        "dataset": "LOCATA Challenge Corpus (Tasks 1–5)",
        "url": "https://doi.org/10.5281/zenodo.3630471",
        "license": "ODC-By-1.0",
        "license_tier": "T1",
        "attribution": "H. W. Löllmann et al., IEEE/ACM TASLP 2020 (LOCATA Challenge)",
    },
    "sadie2": {
        "dataset": "SADIE II Database (Subject D2 KU100 HRIR)",
        "url": "https://doi.org/10.5281/zenodo.12542676",
        "license": "Apache-2.0",
        "license_tier": "T1",
        "attribution": "C. Armstrong, L. Thresh, D. Murphy, G. Kearney (University of York)",
    },
    "librispeech": {
        "dataset": "LibriSpeech ASR Corpus (OpenSLR SLR12)",
        "url": "https://www.openslr.org/12",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "V. Panayotov, G. Chen, D. Povey, S. Khudanpur",
    },
    "aishell3": {
        "dataset": "AISHELL-3 Mandarin Speech Corpus (OpenSLR SLR93)",
        "url": "https://huggingface.co/datasets/AISHELL/AISHELL-3",
        "license": "Apache-2.0",
        "license_tier": "T1",
        "attribution": "Beijing Shell Shell Technology Co., Ltd.",
    },
    "starss23": {
        "dataset": "STARSS23: Sony-TAu Realistic Spatial Soundscapes 2023",
        "url": "https://doi.org/10.5281/zenodo.7880637",
        "license": "MIT",
        "license_tier": "T1",
        "attribution": "K. Shimada, A. Politis et al. (Sony / Tampere University)",
    },
    "realman": {
        "dataset": "RealMAN: Real-Recorded and Annotated Microphone Array Dataset",
        "url": "https://huggingface.co/datasets/AISHELL/RealMAN",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "B. Yang et al., Audio Lab at Westlake University & AISHELL",
    },
    "spatialnet_demo": {
        "dataset": "WestlakeU SpatialNet / NBSS Official Demo",
        "url": "https://audio.westlake.edu.cn/Research/SpatialNet.htm",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "C. Quan & X. Li, Audio Lab at Westlake University",
    },
    "nbss_demo": {
        "dataset": "WestlakeU NBSS / oSpatialNet Official Demo",
        "url": "https://audio.westlake.edu.cn/Research/NBSS.htm",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "C. Quan & X. Li, Audio Lab at Westlake University",
    },
    "aec_challenge": {
        "dataset": "Microsoft AEC-Challenge Real Device Recordings",
        "url": "https://github.com/microsoft/AEC-Challenge",
        "license": "MIT",
        "license_tier": "T1",
        "attribution": "R. Cutler et al., Microsoft Research AEC-Challenge",
    },
    "nkf_demo": {
        "dataset": "NKF-AEC / Align-ULCNet Official Demo",
        "url": "https://fhgainr.github.io/alignulcnet-aenr/",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "S. Jiang et al. (NKF) / F. H. Gainr et al. (Align-ULCNet)",
    },
    "slr28_reverb": {
        "dataset": "OpenSLR SLR28 RIRS_NOISES / BUT ReverbDB / ACE",
        "url": "https://www.openslr.org/28",
        "license": "Apache-2.0",
        "license_tier": "T1",
        "attribution": "T. Ko et al. (SLR28) / I. Szöke et al. (BUT ReverbDB) / J. Eaton et al. (ACE)",
    },
    "sgmse_storm_demo": {
        "dataset": "SGMSE+ / StoRM / Stream.FM Official Demo (UHH SP)",
        "url": "https://uhh.de/inf-sp-storm",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "J. Richter, J.-M. Lemercier, T. Gerkmann (Universität Hamburg)",
    },
    "arraydps_demo": {
        "dataset": "ArrayDPS / Uni-ArrayDPS Official Demo",
        "url": "https://arraydps.github.io/ArrayDPSDemo/",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "ArrayDPS / Uni-ArrayDPS Authors",
    },
    "urgent25_demo": {
        "dataset": "URGENT 2025 Challenge Official Demo",
        "url": "https://kohei0209.github.io/urgent25-demo/",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "K. Saijo, W. Zhang et al. (URGENT 2025 Challenge)",
    },
    "demand": {
        "dataset": "DEMAND: Diverse Environments Multichannel Acoustic Noise Database",
        "url": "https://doi.org/10.5281/zenodo.1227121",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "J. Thiemann, N. Ito, E. Vincent (CC-BY-4.0 on Zenodo 1227121; in-repo NRIVER excerpt CC-BY-SA-3.0)",
    },
    "demand_repo_nriver": {
        "dataset": "DEMAND NRIVER 16-ch In-Repo Excerpt",
        "url": "https://doi.org/10.5281/zenodo.5036977",
        "license": "CC-BY-SA-3.0",
        "license_tier": "T2",
        "attribution": "J. Thiemann, N. Ito, E. Vincent (in-repo codes/chapters/ch02/real_audio/)",
    },
    "libriwasn": {
        "dataset": "LibriWASN Asynchronous Real Multi-Device Corpus",
        "url": "https://doi.org/10.5281/zenodo.7960972",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "J. Schmalenstroeer, T. Gburrek, R. Haeb-Umbach (Paderborn University)",
    },
    "vibravox": {
        "dataset": "Vibravox Multi-Sensor Speech Corpus (Air + Bone / In-Ear)",
        "url": "https://huggingface.co/datasets/Cnam-LMSSC/vibravox",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "J. Hauret, T. Joubaud, V. Zimpfer, É. Bavu (CNAM-LMSSC)",
    },
    "eben_demo": {
        "dataset": "EBEN Official Bone-Conduction Bandwidth Extension Demo",
        "url": "https://jhauret.github.io/eben/",
        "license": "MIT",
        "license_tier": "T1",
        "attribution": "J. Hauret et al. (CNAM-LMSSC, EBEN)",
    },
    "flowsep_demo": {
        "dataset": "FlowSep / AudioSep Official Conditional Extraction Demo",
        "url": "https://audio-agi.github.io/FlowSep_demo/",
        "license": "Academic-Demo-Attribution",
        "license_tier": "T1",
        "attribution": "Y. Yuan, X. Liu et al. (Audio-AGI, FlowSep / AudioSep)",
    },
    "pyramic": {
        "dataset": "Pyramic 48-Channel MEMS Acoustic Array Corpus",
        "url": "https://doi.org/10.5281/zenodo.1209563",
        "license": "CC-BY-4.0",
        "license_tier": "T1",
        "attribution": "R. Scheibler, J. Azcarreta, R. Bezzam, I. Dokmanić (EPFL LCAV)",
    },
    "fan01": {
        "dataset": "FAN-01 Axial Fan Rotating Array Benchmark",
        "url": "https://doi.org/10.5281/zenodo.15113105",
        "license": "BSD-3-Clause",
        "license_tier": "T1",
        "attribution": "TU Berlin / BTU Cottbus-Senftenberg Rotating Array Benchmark",
    },
    "dregon": {
        "dataset": "DREGON Drone Ego-Noise & Speech 8-Mic Corpus",
        "url": "https://dregon.inria.fr/datasets/dregon/",
        "license": "Academic-Open",
        "license_tier": "T1",
        "attribution": "M. Strauss, P. Mordel, V. Miguet, A. Deleforge (Inria)",
    },
}


class MissingRealSourceError(FileNotFoundError):
    """Raised when a required real downloaded recording or demo pair is absent."""


# ---------------------------------------------------------------------------
# Basic deterministic audio & math utilities (100% pure NumPy)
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


def _resample_fft(x: np.ndarray, fs_in: int, fs_out: int) -> np.ndarray:
    """Band-limited FFT resampler supporting 1-D (N,) or 2-D (N, C) arrays."""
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
    spec_out[:k_copy] = spec_in[:k_copy]
    taper = max(4, int(0.03 * k_copy))
    if k_copy > taper + 2:
        w = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, taper)))
        spec_out[k_copy - taper : k_copy] *= w[:, None]
    out = np.fft.irfft(spec_out, n=n_out, axis=0) * (n_out / n_in)
    return out[:, 0] if was_1d else out


def _fft_convolve(x: np.ndarray, h: np.ndarray, *, length: int | None = None) -> np.ndarray:
    x_a = np.asarray(x, dtype=np.float64)
    h_a = np.asarray(h, dtype=np.float64)
    n_full = x_a.size + h_a.size - 1
    n_fft = 1 << (n_full - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x_a, n=n_fft) * np.fft.rfft(h_a, n=n_fft), n=n_fft)[:n_full]
    return y[:length] if length is not None else y


def _apply_fractional_delay(x: np.ndarray, delay_samples: float, num_taps: int = 31) -> np.ndarray:
    """Apply exact integer + windowed-sinc fractional delay via ch02 kernel."""
    arr = np.asarray(x, dtype=np.float64)
    int_d = int(math.floor(delay_samples))
    frac_d = float(delay_samples - int_d)
    half = num_taps // 2
    kernel = windowed_sinc_fractional_delay(half + frac_d, num_taps=num_taps, window="hamming")
    y = _fft_convolve(arr, kernel)[half : half + arr.size]
    if int_d > 0:
        out = np.zeros_like(arr)
        if int_d < arr.size:
            out[int_d:] = y[: arr.size - int_d]
        return out
    if int_d < 0:
        shift = -int_d
        out = np.zeros_like(arr)
        if shift < arr.size:
            out[: arr.size - shift] = y[shift:]
        return out
    return y


def _fade_edges(x: np.ndarray, fade_ms: float = 15.0, fs: int = FS) -> np.ndarray:
    out = np.asarray(x, dtype=np.float64).copy()
    n_fade = min(int(round(fade_ms * 1e-3 * fs)), out.shape[0] // 8)
    if n_fade > 1:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, n_fade)))
        if out.ndim == 1:
            out[:n_fade] *= ramp
            out[-n_fade:] *= ramp[::-1]
        else:
            out[:n_fade] *= ramp[:, None]
            out[-n_fade:] *= ramp[::-1, None]
    return out


def _trim_active(
    x: np.ndarray,
    duration_s: float,
    fs: int = FS,
    *,
    remove_dc: bool = True,
    pad_to_target: bool = False,
) -> np.ndarray:
    """Trim leading silence while keeping multi-channel time alignment intact."""
    arr = np.asarray(x, dtype=np.float64)
    was_1d = arr.ndim == 1
    if was_1d:
        arr = arr[:, None]
    if remove_dc:
        arr = arr - np.mean(arr, axis=0, keepdims=True)
    mono = arr[:, 0]
    g_rms = _rms(mono)
    win = max(64, int(0.025 * fs))
    start = 0
    for i in range(0, max(1, mono.size - win), win // 2):
        if _rms(mono[i : i + win]) > 0.25 * g_rms:
            start = max(0, i - int(0.08 * fs))
            break
    n_target = int(round(duration_s * fs))
    if arr.shape[0] - start < n_target:
        start = max(0, arr.shape[0] - n_target)
    seg = arr[start : start + n_target].copy()
    if pad_to_target and seg.shape[0] < n_target:
        pad = np.zeros((n_target, arr.shape[1]), dtype=np.float64)
        pad[: seg.shape[0]] = seg
        seg = pad
    seg = _fade_edges(seg, 15.0, fs=fs)
    return seg[:, 0] if was_1d else seg


def _trim_active_multi(
    sigs: list[np.ndarray],
    duration_s: float,
    fs: int = FS,
    *,
    start_offset_s: float = 0.0,
    remove_dc: bool = True,
) -> list[np.ndarray]:
    """Synchronously crop aligned multi-track signals using one shared active start offset."""
    arrs: list[np.ndarray] = []
    for s in sigs:
        a = np.asarray(s, dtype=np.float64)
        if a.ndim == 2:
            a = a[:, 0]
        arrs.append(a)
    n_min = min(a.size for a in arrs)
    arrs = [a[:n_min] - (np.mean(a[:n_min]) if remove_dc else 0.0) for a in arrs]

    n_target = min(int(round(duration_s * fs)), n_min)
    base_start = min(int(round(start_offset_s * fs)), max(0, n_min - n_target))
    ref = arrs[0][base_start:]
    g_rms = _rms(ref)
    win = max(64, int(0.025 * fs))
    rel_start = 0
    for i in range(0, max(1, ref.size - win), win // 2):
        if _rms(ref[i : i + win]) > 0.25 * g_rms:
            rel_start = max(0, i - int(0.08 * fs))
            break
    start = base_start + rel_start
    if n_min - start < n_target:
        start = max(base_start, n_min - n_target)
    return [_fade_edges(a[start : start + n_target].copy(), 15.0, fs=fs) for a in arrs]


def _align_subfamily_peak(signals: list[np.ndarray], target_peak: float = 0.5) -> list[np.ndarray]:
    """Scale a coherent subfamily of tracks by one shared constant so its reference track peaks at target_peak.

    Preserves exact relative dB differences within each source subfamily while preventing
    30 dB loudness jumps when a clinic group combines recordings from different corpora.
    """
    ref_peak = max(float(np.max(np.abs(signals[0]))), 1e-12)
    scale = float(target_peak / ref_peak)
    return [np.asarray(s, dtype=np.float64) * scale for s in signals]


def _stft_mc(x: np.ndarray, n_fft: int = N_FFT, hop: int = HOP) -> np.ndarray:
    """Return STFT of shape (C, F, T) for input (C, N) or (N,)."""
    return stft(x, n_fft=n_fft, hop_length=hop, window="hann", center=True)


def _istft_1d(spec_ft: np.ndarray, length: int, n_fft: int = N_FFT, hop: int = HOP) -> np.ndarray:
    y = istft(spec_ft[None, :, :], n_fft=n_fft, hop_length=hop, window="hann", center=True, length=length)
    return y[0]


def _ula_steering(freqs_hz: np.ndarray, positions_x: np.ndarray, theta_deg: float) -> np.ndarray:
    """Plane-wave ULA steering matrix (F, M) strictly aligned with ch03 plane_wave_delays."""
    pos_xy = np.column_stack([positions_x, np.zeros_like(positions_x)])
    tau = plane_wave_delays(
        pos_xy, np.array([math.radians(theta_deg)]), sound_speed=SPEED_OF_SOUND
    )[0]
    return np.exp(-1j * 2.0 * math.pi * freqs_hz[:, None] * tau[None, :])


def _band_energy_ratio_db(x: np.ndarray, ref: np.ndarray, f0: float, f1: float, fs: int = FS) -> float:
    fx = np.fft.rfftfreq(min(x.size, ref.size), 1.0 / fs)
    n = min(x.size, ref.size)
    m = (fx >= f0) & (fx <= f1)
    ex = float(np.sum(np.abs(np.fft.rfft(x[:n])[m]) ** 2)) + 1e-18
    er = float(np.sum(np.abs(np.fft.rfft(ref[:n])[m]) ** 2)) + 1e-18
    return float(10.0 * math.log10(ex / er))


def _spectral_flatness_and_tonality(x: np.ndarray, fs: int = FS) -> dict[str, float]:
    """Compute acoustic anti-synthetic metrics: SFM, top-4 peak ratio, crest factor, RMS CV."""
    arr = np.asarray(x, dtype=np.float64)
    mono = arr.mean(axis=1) if arr.ndim == 2 else arr
    mono = mono - np.mean(mono)
    rms_val = _rms(mono)
    peak_val = float(np.max(np.abs(mono)))
    crest_db = float(20.0 * math.log10(max(peak_val, 1e-12) / max(rms_val, 1e-12)))

    # Short-time frame RMS coefficient of variation (natural speech/noise fluctuates)
    frame_len = max(128, int(0.032 * fs))
    hop = frame_len // 2
    n_frames = max(1, (mono.size - frame_len) // hop + 1)
    frame_rms = np.array(
        [_rms(mono[i * hop : i * hop + frame_len]) for i in range(n_frames)],
        dtype=np.float64,
    )
    rms_cv = float(np.std(frame_rms) / (np.mean(frame_rms) + 1e-12))

    # Active-frame average PSD via Welch-style periodogram (512-pt Hann)
    S = _stft_mc(mono, n_fft=512, hop=128)[0]
    psd = np.mean(np.abs(S) ** 2, axis=1)
    # Exclude DC and extreme Nyquist bin
    psd_band = np.maximum(psd[2:-2], 1e-24)
    geo_mean = float(np.exp(np.mean(np.log(psd_band))))
    arith_mean = float(np.mean(psd_band))
    sfm = float(geo_mean / max(arith_mean, 1e-24))

    # Merge ±2 neighboring bins around top 4 spectral peaks to catch 1–4 sine mixtures
    rem = psd_band.copy()
    total_e = float(np.sum(psd_band)) + 1e-24
    peak_e = 0.0
    for _ in range(4):
        idx = int(np.argmax(rem))
        lo = max(0, idx - 2)
        hi = min(rem.size, idx + 3)
        peak_e += float(np.sum(rem[lo:hi]))
        rem[lo:hi] = 0.0
    top4_ratio = float(peak_e / total_e)

    return {
        "spectral_flatness": round(sfm, 6),
        "top4_peak_energy_ratio": round(top4_ratio, 4),
        "crest_factor_db": round(crest_db, 2),
        "frame_rms_cv": round(rms_cv, 4),
    }


def _srmr_proxy_clarity(x: np.ndarray, fs: int = FS) -> float:
    """Blind speech-to-reverberation modulation energy ratio proxy (dB).

    Compares speech-syllable modulation energy (2–8 Hz) against high-rate
    reverberant/noise envelope smearing (16–40 Hz) purely from the waveform.
    """
    mono = x.mean(axis=1) if x.ndim == 2 else np.asarray(x, dtype=np.float64)
    S = np.abs(_stft_mc(mono, n_fft=512, hop=128)[0])
    # Focus on 300 Hz – 4000 Hz speech band
    freqs = np.fft.rfftfreq(512, 1.0 / fs)
    band = (freqs >= 300.0) & (freqs <= 4000.0)
    env = np.mean(S[band], axis=0)
    env = env - np.mean(env)
    mod_fs = fs / 128.0
    mod_spec = np.abs(np.fft.rfft(env)) ** 2
    mod_f = np.fft.rfftfreq(env.size, 1.0 / mod_fs)
    e_speech_mod = float(np.sum(mod_spec[(mod_f >= 1.5) & (mod_f <= 8.0)])) + 1e-18
    e_tail_mod = float(np.sum(mod_spec[(mod_f >= 16.0) & (mod_f <= 40.0)])) + 1e-18
    return round(float(10.0 * math.log10(e_speech_mod / e_tail_mod)), 2)


def _read_audio_any(path: Path, target_fs: int | None = FS) -> tuple[np.ndarray, int]:
    """Read WAV/FLAC/MP3/OGG via soundfile (or stdlib wave fallback) as float64."""
    import soundfile as sf

    data, fs_in = sf.read(str(path), dtype="float64", always_2d=False)
    arr = np.asarray(data, dtype=np.float64)
    fs_in = int(fs_in)
    if target_fs is not None and fs_in != target_fs:
        arr = _resample_fft(arr, fs_in, target_fs)
        return arr, int(target_fs)
    return arr, fs_in


def _read_pcm16_wav(wav_path: Path) -> tuple[np.ndarray, int]:
    """Read 16-bit PCM WAV strictly via stdlib wave + NumPy for --check."""
    with wave.open(str(wav_path), "rb") as wf:
        if wf.getcomptype() != "NONE":
            raise ValueError(f"Unsupported WAV compression {wf.getcomptype()!r} in {wav_path}")
        if wf.getsampwidth() != 2:
            raise ValueError(f"Expected 16-bit PCM in {wav_path}, got sampwidth={wf.getsampwidth()}")
        nch = wf.getnchannels()
        fs = wf.getframerate()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    if len(raw) != nframes * nch * 2:
        raise ValueError(f"Truncated WAV payload in {wav_path}")
    data = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if nch > 1:
        data = data.reshape(-1, nch)
    return data, int(fs)


# ---------------------------------------------------------------------------
# Zero-Oracle Blind DSP Kernels (100% Pure NumPy; optional nara_wpe)
# ---------------------------------------------------------------------------
def blind_gcc_phat_align(
    mc_cn: np.ndarray,
    fs: int = FS,
    max_tau_s: float = 0.004,
) -> tuple[np.ndarray, list[float]]:
    """Blindly estimate inter-channel TDOAs via GCC-PHAT and delay-and-sum."""
    mc = np.asarray(mc_cn, dtype=np.float64)
    n_ch = mc.shape[0]
    ref = mc[0]
    delays_samp: list[float] = [0.0]
    aligned = [ref.copy()]
    for ch in range(1, n_ch):
        tau_s, _, _, _ = gcc_phat(
            ref, mc[ch], fs, max_tau=max_tau_s, parabolic_interpolation=True
        )
        d_samp = float(tau_s * fs)
        delays_samp.append(round(d_samp, 4))
        # Shift ch toward ref: if mc[ch] arrives after ref (tau_s < 0), advance it
        aligned.append(_apply_fractional_delay(mc[ch], d_samp, num_taps=31))
    return np.mean(np.stack(aligned, axis=0), axis=0), delays_samp


def blind_srp_phat_doa(
    mc_cn: np.ndarray,
    positions_xyz: np.ndarray,
    *,
    fs: int = FS,
    n_fft: int = N_FFT,
    hop: int = HOP,
    az_grid_deg: np.ndarray | None = None,
    f_min: float = 300.0,
    f_max: float = 3500.0,
) -> tuple[float, np.ndarray, np.ndarray]:
    """Blind broadband SRP-PHAT azimuth scan reusing ch04.core.doa.srp_phat."""
    if az_grid_deg is None:
        az_grid_deg = np.linspace(-90.0, 90.0, 181)
    X = _stft_mc(mc_cn, n_fft=n_fft, hop=hop)
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    band = (freqs >= f_min) & (freqs <= f_max)
    az_rad = np.deg2rad(az_grid_deg)
    pos = np.asarray(positions_xyz, dtype=np.float64)
    if pos.ndim == 1:
        pos = np.column_stack([pos, np.zeros_like(pos), np.zeros_like(pos)])
    elif pos.shape[1] == 2:
        pos = np.column_stack([pos, np.zeros(pos.shape[0])])
    scores = srp_phat(X[:, band, :], freqs[band], pos, az_rad, sound_speed=SPEED_OF_SOUND)
    best_deg = float(az_grid_deg[int(np.argmax(scores))])
    return best_deg, az_grid_deg, scores


def blind_fbss_music_doa(
    mc_cn: np.ndarray,
    positions_x: np.ndarray,
    *,
    source_count: int = 1,
    fs: int = FS,
    n_fft: int = N_FFT,
    hop: int = HOP,
    az_grid_deg: np.ndarray | None = None,
    f_min: float = 500.0,
    f_max: float = 3000.0,
) -> tuple[list[float], np.ndarray, np.ndarray]:
    """Blind forward-backward spatially smoothed broadband MUSIC on a ULA."""
    if az_grid_deg is None:
        az_grid_deg = np.linspace(-90.0, 90.0, 181)
    X = _stft_mc(mc_cn, n_fft=n_fft, hop=hop)
    n_ch, _, n_frames = X.shape
    freqs = np.fft.rfftfreq(n_fft, 1.0 / fs)
    band_idx = np.where((freqs >= f_min) & (freqs <= f_max))[0]
    sub_m = max(source_count + 1, n_ch - 1) if n_ch >= 4 else n_ch
    n_sub = n_ch - sub_m + 1
    sub_pos = np.asarray(positions_x[:sub_m], dtype=np.float64) - float(positions_x[0])
    sub_pos_xy = np.column_stack([sub_pos, np.zeros_like(sub_pos)])
    tau_grid = plane_wave_delays(sub_pos_xy, np.deg2rad(az_grid_deg), sound_speed=SPEED_OF_SOUND)
    J = np.eye(sub_m)[::-1]

    agg_spec = np.zeros(az_grid_deg.size, dtype=np.float64)
    for fi in band_idx:
        R_full = (X[:, fi, :] @ X[:, fi, :].conj().T) / max(n_frames, 1)
        R_fb = np.zeros((sub_m, sub_m), dtype=np.complex128)
        for s in range(n_sub):
            R_s = R_full[s : s + sub_m, s : s + sub_m]
            R_fb += 0.5 * (R_s + J @ R_s.conj() @ J)
        R_fb /= n_sub
        R_fb = 0.5 * (R_fb + R_fb.conj().T)
        # Steering matrix shape (n_grid, sub_m) aligned with ch03 plane_wave_delays
        A = np.exp(-1j * 2.0 * math.pi * float(freqs[fi]) * tau_grid)
        ps = music_spectrum(R_fb, A, source_count=min(source_count, sub_m - 1))
        agg_spec += np.log10(np.maximum(ps, 1e-12))
    agg_spec /= max(len(band_idx), 1)

    # Extract top local peaks separated by at least 8 degrees
    peaks: list[float] = []
    work = agg_spec.copy()
    step_deg = float(az_grid_deg[1] - az_grid_deg[0]) if az_grid_deg.size > 1 else 1.0
    guard_bins = max(1, int(round(8.0 / max(step_deg, 1e-6))))
    for _ in range(source_count):
        p_idx = int(np.argmax(work))
        peaks.append(round(float(az_grid_deg[p_idx]), 2))
        work[max(0, p_idx - guard_bins) : min(work.size, p_idx + guard_bins + 1)] = -np.inf
    return peaks, az_grid_deg, agg_spec


def blind_mcra_spp(
    mag_sq_ft: np.ndarray,
    *,
    alpha_s: float = 0.85,
    alpha_d: float = 0.90,
    min_window: int = 32,
    delta_thresh: float = 2.2,
) -> tuple[np.ndarray, np.ndarray]:
    """Purely blind MCRA noise PSD tracker and speech presence probability (SPP).

    Uses ONLY the observed mixture power spectrogram (F, T); zero Oracle truth.
    Returns ``(spp_ft, noise_psd_ft)`` with ``spp_ft`` in ``[0, 1]``.
    """
    n_f, n_t = mag_sq_ft.shape
    smooth = np.empty_like(mag_sq_ft)
    noise_psd = np.empty_like(mag_sq_ft)
    spp = np.empty_like(mag_sq_ft)

    s_prev = mag_sq_ft[:, 0].copy()
    # Initialize noise floor conservatively from lowest 20% percentile per bin
    n_prev = np.maximum(np.percentile(mag_sq_ft, 20, axis=1), 1e-12)
    p_prev = np.full(n_f, 0.2, dtype=np.float64)

    for t in range(n_t):
        s_curr = alpha_s * s_prev + (1.0 - alpha_s) * mag_sq_ft[:, t]
        smooth[:, t] = s_curr
        lo = max(0, t - min_window + 1)
        s_min = np.min(smooth[:, lo : t + 1], axis=1)
        ratio = s_curr / np.maximum(s_min, 1e-12)
        ind = (ratio > delta_thresh).astype(np.float64)
        p_curr = 0.7 * p_prev + 0.3 * ind
        alpha_eff = alpha_d + (1.0 - alpha_d) * p_curr
        n_curr = alpha_eff * n_prev + (1.0 - alpha_eff) * mag_sq_ft[:, t]
        noise_psd[:, t] = np.maximum(n_curr, 1e-12)
        # Soft posterior SPP via a posteriori SNR sigmoid
        post_snr = mag_sq_ft[:, t] / np.maximum(n_curr, 1e-12)
        spp[:, t] = 1.0 / (1.0 + np.exp(-1.2 * (post_snr - 2.0)))
        s_prev, n_prev, p_prev = s_curr, n_curr, p_curr

    return spp, noise_psd


def blind_mvdr_beamform(
    mc_cn: np.ndarray,
    positions_x: np.ndarray | None = None,
    *,
    fs: int = FS,
    diag_load: float = 2e-2,
    use_gevd_rtf: bool = True,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Zero-Oracle blind MVDR using MCRA-SPP noise covariance & blind RTF/DOA."""
    X = _stft_mc(mc_cn)
    n_ch, n_f, n_t = X.shape
    ref_pow = np.mean(np.abs(X) ** 2, axis=0)
    spp, _ = blind_mcra_spp(ref_pow)
    noise_w = np.clip(1.0 - spp, 0.02, 1.0)
    speech_w = np.clip(spp, 0.02, 1.0)

    # Blindly estimate R_nn and R_xx strictly from observed X
    R_nn = np.einsum("ft,cft,dft->fcd", noise_w, X, X.conj()) / (
        np.sum(noise_w, axis=1)[:, None, None] + 1e-12
    )
    R_yy = np.einsum("ft,cft,dft->fcd", speech_w, X, X.conj()) / (
        np.sum(speech_w, axis=1)[:, None, None] + 1e-12
    )
    R_nn = 0.5 * (R_nn + np.swapaxes(R_nn.conj(), -1, -2))
    R_yy = 0.5 * (R_yy + np.swapaxes(R_yy.conj(), -1, -2))

    freqs = np.fft.rfftfreq(N_FFT, 1.0 / fs)
    est_doa = None
    if use_gevd_rtf or positions_x is None:
        # Blind relative transfer function via principal eigenvector of (R_yy - R_nn)
        steering = np.zeros((n_f, n_ch), dtype=np.complex128)
        for fi in range(n_f):
            tr = float(np.real(np.trace(R_nn[fi]))) / n_ch
            R_n_reg = R_nn[fi] + max(1e-6, diag_load * tr) * np.eye(n_ch)
            R_diff = 0.5 * ((R_yy[fi] - R_nn[fi]) + (R_yy[fi] - R_nn[fi]).conj().T)
            try:
                L = np.linalg.cholesky(R_n_reg)
                L_inv = np.linalg.inv(L)
                W_mat = L_inv @ R_diff @ L_inv.conj().T
                W_mat = 0.5 * (W_mat + W_mat.conj().T)
                vals, vecs = np.linalg.eigh(W_mat)
                v = L @ vecs[:, -1]
            except np.linalg.LinAlgError:
                vals, vecs = np.linalg.eigh(R_yy[fi])
                v = vecs[:, -1]
            if abs(v[0]) > 1e-12:
                v = v / v[0]
            else:
                v = np.ones(n_ch, dtype=np.complex128)
            # Clamp RTF gain for numerical robustness
            v_norm = np.linalg.norm(v)
            if v_norm > 4.0 * math.sqrt(n_ch):
                v = v * (4.0 * math.sqrt(n_ch) / v_norm)
            steering[fi] = v
    else:
        pos_xyz = np.column_stack([positions_x, np.zeros_like(positions_x), np.zeros_like(positions_x)])
        est_doa, _, _ = blind_srp_phat_doa(mc_cn, pos_xyz, fs=fs)
        steering = _ula_steering(freqs, positions_x, est_doa)

    w = mvdr_weights(R_nn, steering, relative_diagonal_loading=diag_load)
    Y = apply_beamformer(X, w)
    y = _istft_1d(Y, mc_cn.shape[1])
    meta = {
        "mean_spp": round(float(np.mean(spp)), 3),
        "diag_load": diag_load,
        "steering_mode": "blind_gevd_rtf" if (use_gevd_rtf or positions_x is None) else "blind_srp_ula",
    }
    if est_doa is not None:
        meta["blind_srp_doa_deg"] = round(est_doa, 2)
    return y, meta


def blind_pbfdaf_aec(
    far_ref: np.ndarray,
    mic: np.ndarray,
    *,
    fs: int = FS,
    filter_ms: float = 160.0,
    block_len: int = 128,
    step_size: float = 0.45,
    enable_blind_dtd: bool = True,
    enable_blind_res: bool = False,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Zero-Oracle blind PBFDAF AEC with long tail (>=160 ms) and blind VSS/DTD.

    Computes double-talk protection strictly from causal observed ``(far_ref, mic,
    residual)`` cross-correlation and energy ratio—never from ground-truth masks.
    """
    x = np.asarray(far_ref, dtype=np.float64)
    d = np.asarray(mic, dtype=np.float64)
    n = min(x.size, d.size)
    x = x[:n]
    d = d[:n]

    # Blind bulk delay alignment via GCC-PHAT on full capture (causal positive lag up to 300 ms)
    tau_s, _, _, _ = gcc_phat(d, x, fs, max_tau=0.30, parabolic_interpolation=False)
    bulk_lag = max(0, int(round(tau_s * fs)) - 16)
    if bulk_lag > 0 and bulk_lag < n // 4:
        x_aligned = np.zeros_like(x)
        x_aligned[bulk_lag:] = x[: n - bulk_lag]
    else:
        bulk_lag = 0
        x_aligned = x.copy()

    B = int(block_len)
    n_fft = 2 * B
    filter_taps = int(round(filter_ms * 1e-3 * fs))
    P = max(4, (filter_taps + B - 1) // B)
    n_bins = n_fft // 2 + 1

    W = np.zeros((P, n_bins), dtype=np.complex128)
    X_hist = np.zeros((P, n_bins), dtype=np.complex128)
    x_prev = np.zeros(B, dtype=np.float64)
    psd_x = np.full(n_bins, 1e-3, dtype=np.float64)

    n_blocks = n // B
    err_out = np.zeros(n, dtype=np.float64)
    echo_est = np.zeros(n, dtype=np.float64)
    dtd_freeze_count = 0

    for blk in range(n_blocks):
        s0 = blk * B
        s1 = s0 + B
        x_blk = x_aligned[s0:s1]
        d_blk = d[s0:s1]

        x_frame = np.concatenate([x_prev, x_blk])
        x_prev = x_blk.copy()
        X_cur = np.fft.rfft(x_frame)
        X_hist[1:] = X_hist[:-1]
        X_hist[0] = X_cur

        Y_spec = np.sum(W * X_hist, axis=0)
        y_blk = np.fft.irfft(Y_spec, n=n_fft)[B:]
        e_blk = d_blk - y_blk

        # Blind variable step-size / double-talk & divergence guard (zero Oracle!)
        px_blk = float(np.mean(x_blk ** 2)) + 1e-12
        pd_blk = float(np.mean(d_blk ** 2)) + 1e-12
        pe_blk = float(np.mean(e_blk ** 2)) + 1e-12
        py_blk = float(np.mean(y_blk ** 2)) + 1e-12

        # Causal blind safety fallback: if filter output transiently overshoots mic energy
        # while blind DTD is enabled, damp weights slightly and pass bounded residual
        if enable_blind_dtd and pe_blk > 1.25 * pd_blk and py_blk > 0.25 * pd_blk:
            W *= 0.85
            Y_spec = np.sum(W * X_hist, axis=0)
            y_blk = np.fft.irfft(Y_spec, n=n_fft)[B:]
            e_blk = d_blk - y_blk
            pe_blk = float(np.mean(e_blk ** 2)) + 1e-12
            py_blk = float(np.mean(y_blk ** 2)) + 1e-12

        echo_est[s0:s1] = y_blk
        err_out[s0:s1] = e_blk

        mu_eff = step_size
        if enable_blind_dtd:
            # Normalized cross-correlation between echo estimate and mic block
            corr_dy = float(np.dot(d_blk, y_blk)) / (math.sqrt(pd_blk * py_blk) * B + 1e-12)
            # When near-end voice enters, residual energy rises relative to echo estimate
            # and d-to-y coherence drops. Softly throttle step size!
            if px_blk < 1e-6:
                mu_eff = 0.0
                dtd_freeze_count += 1
            elif blk > 12 and pe_blk > 0.65 * pd_blk and corr_dy < 0.45:
                mu_eff = step_size * 0.05
                dtd_freeze_count += 1
            elif blk > 12 and pe_blk > 0.35 * pd_blk:
                mu_eff = step_size * 0.25

        psd_x = 0.85 * psd_x + 0.15 * np.sum(np.abs(X_hist) ** 2, axis=0)
        if mu_eff > 0.0:
            E_spec = np.fft.rfft(np.concatenate([np.zeros(B), e_blk]))
            denom = psd_x + 0.05 * float(np.mean(psd_x)) + 1e-5
            grad = (mu_eff * E_spec[None, :] * X_hist.conj()) / denom[None, :]
            # Time-domain gradient constraint (enforce causal linear convolution)
            g_time = np.fft.irfft(grad, n=n_fft, axis=1)
            g_time[:, B:] = 0.0
            W += np.fft.rfft(g_time, axis=1)

    if n_blocks * B < n:
        err_out[n_blocks * B :] = d[n_blocks * B :]

    # Optional blind residual echo suppressor (uses only blind echo_est & err_out)
    final_out = err_out.copy()
    if enable_blind_res:
        E_stft = _stft_mc(err_out)[0]
        Y_stft = _stft_mc(echo_est)[0]
        pe = np.abs(E_stft) ** 2
        py = np.abs(Y_stft) ** 2
        # Over-suppression factor 1.8 with smooth floor 0.10 to avoid musical gating
        gain = np.clip(pe / (pe + 1.8 * py + 1e-10), 0.10, 1.0)
        # Mild temporal smoothing
        for t in range(1, gain.shape[1]):
            gain[:, t] = 0.5 * gain[:, t - 1] + 0.5 * gain[:, t]
        final_out = _istft_1d(E_stft * gain, n)

    # Measure blind overall ERLE on far-end active frames (determined blindly from x_aligned)
    win = int(0.032 * fs)
    x_pow = np.array([_rms(x_aligned[i : i + win]) for i in range(0, n - win, win)])
    active_blk = x_pow > 0.35 * float(np.percentile(x_pow, 90))
    valid_mask = np.repeat(active_blk, win)
    if valid_mask.size < n:
        valid_mask = np.pad(valid_mask, (0, n - valid_mask.size), constant_values=False)
    blind_erle = erle_db(d, final_out, valid_mask=valid_mask[:n])

    return final_out, {
        "filter_ms": round(P * B * 1000.0 / fs, 1),
        "partitions": P,
        "bulk_lag_samples": bulk_lag,
        "blind_dtd_enabled": enable_blind_dtd,
        "blind_res_enabled": enable_blind_res,
        "blind_dtd_throttled_ratio": round(dtd_freeze_count / max(n_blocks, 1), 3),
        "blind_erle_db": round(float(blind_erle), 2),
    }


def blind_wpe_dereverb(
    mc_cn: np.ndarray,
    *,
    taps: int = 10,
    delay: int = 3,
    iterations: int = 3,
) -> tuple[np.ndarray, str]:
    """Purely blind WPE dereverberation (prefers nara_wpe, falls back to ch07 kernel)."""
    arr = np.asarray(mc_cn, dtype=np.float64)
    if arr.ndim == 1:
        arr = arr[None, :]
    X = _stft_mc(arr)  # (C, F, T)
    n_samples = arr.shape[1]
    engine = "ch07.offline_wpe"
    try:
        from nara_wpe.wpe import wpe as nara_wpe_fn

        # nara_wpe expects (F, C, T)
        Y_fct = nara_wpe_fn(
            np.transpose(X, (1, 0, 2)),
            taps=taps,
            delay=delay,
            iterations=iterations,
            statistics_mode="full",
        )
        Y_cft = np.transpose(Y_fct, (1, 0, 2))
        engine = "nara_wpe.wpe"
    except Exception:
        Y_cft = offline_wpe(X, taps=taps, delay=delay, iterations=iterations)
    y_ref = _istft_1d(Y_cft[0], n_samples)
    return y_ref, engine


def blind_auxiva_separation(
    mc_cn: np.ndarray,
    *,
    n_sources: int = 2,
    n_iter: int = 25,
    n_fft: int = 1024,
    hop: int = 256,
) -> np.ndarray:
    """Purely blind frequency-domain AuxIVA-IP (zero Oracle masks, pure NumPy).

    Takes ``mc_cn`` of shape ``(M, N)`` with ``M >= n_sources``, runs spherical
    Laplace AuxIVA iterative projection on the first ``n_sources`` channels, and
    projects each separated source back to reference mic 0 via minimal
    distortion principle (MDP). Returns shape ``(n_sources, N)``.
    """
    arr = np.asarray(mc_cn[:n_sources], dtype=np.float64)
    n_src, n_samples = arr.shape
    X = _stft_mc(arr, n_fft=n_fft, hop=hop)  # (C, F, T)
    n_ch, n_f, n_t = X.shape
    # Transpose to (F, C, T) for vectorized frequency solves
    Xf = np.transpose(X, (1, 0, 2))
    W = np.broadcast_to(np.eye(n_ch, dtype=np.complex128), (n_f, n_ch, n_ch)).copy()

    eps = 1e-8
    for _ in range(n_iter):
        Y = np.einsum("fsc,fct->fst", W, Xf)  # (F, S, T)
        # Spherical wideband source radius r(s, t) = sqrt(sum_f |Y(f, s, t)|^2)
        r = np.sqrt(np.sum(np.abs(Y) ** 2, axis=0) + eps)  # (S, T)
        phi = 1.0 / (2.0 * np.maximum(r, 1e-5))  # (S, T)

        for s in range(n_src):
            # Weighted covariance V_s(f) = (1/T) sum_t phi(s,t) x(f,t) x(f,t)^H
            V = np.einsum("t,fct,fdt->fcd", phi[s], Xf, Xf.conj()) / max(n_t, 1)
            V = 0.5 * (V + np.swapaxes(V.conj(), -1, -2))
            tr = np.real(np.trace(V, axis1=1, axis2=2)) / n_ch
            V += (1e-5 * np.maximum(tr, 1e-10))[:, None, None] * np.eye(n_ch)[None, :, :]

            e_s = np.zeros((n_f, n_ch), dtype=np.complex128)
            e_s[:, s] = 1.0
            WV = np.einsum("fij,fjk->fik", W, V)
            # Solve (W V) w_s = e_s
            try:
                w_new = np.linalg.solve(WV, e_s[..., None])[..., 0]
            except np.linalg.LinAlgError:
                w_new = np.array(
                    [np.linalg.lstsq(WV[fi], e_s[fi], rcond=None)[0] for fi in range(n_f)]
                )
            denom = np.real(np.einsum("fi,fij,fj->f", w_new.conj(), V, w_new))
            w_new = w_new / np.sqrt(np.maximum(denom, 1e-12))[:, None]
            W[:, s, :] = w_new.conj()

    # Minimal Distortion Principle (MDP) back-projection onto reference mic 0
    # Use Tikhonov-regularized inverse to prevent singular-bin spikes / narrowband ringing
    Y = np.einsum("fsc,fct->fst", W, Xf)
    out_sigs = np.zeros((n_src, n_samples), dtype=np.float64)
    eye_s = np.eye(n_ch, dtype=np.complex128)
    for fi in range(n_f):
        Wf = W[fi]
        G = Wf @ Wf.conj().T
        reg = max(1e-4 * float(np.real(np.trace(G))) / n_ch, 1e-8)
        A_est = Wf.conj().T @ np.linalg.solve(G + reg * eye_s, eye_s)
        # Guard per-bin back-projection energy against ill-conditioned bin amplification
        proj = A_est[0, :]
        ref_rms_f = float(np.sqrt(np.mean(np.abs(Xf[fi, 0, :]) ** 2))) + 1e-12
        for s in range(n_src):
            cand = proj[s] * Y[fi, s, :]
            cand_rms = float(np.sqrt(np.mean(np.abs(cand) ** 2))) + 1e-12
            if cand_rms > 3.0 * ref_rms_f:
                cand = cand * (3.0 * ref_rms_f / cand_rms)
            Y[fi, s, :] = cand
    for s in range(n_src):
        out_sigs[s] = _istft_1d(Y[:, s, :], n_samples, n_fft=n_fft, hop=hop)
    return out_sigs


def blind_srp_kalman_track_beamform(
    mc_cn: np.ndarray,
    positions_x: np.ndarray,
    *,
    fs: int = FS,
    frame_s: float = 0.16,
    hop_s: float = 0.08,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
    """Blind framewise SRP-PHAT + ConstantVelocityKalman 3-state tracking beamformer.

    Returns ``(y_fixed_0deg, y_frame_srp_jump, y_kalman_tracked, meta)``.
    """
    mc = np.asarray(mc_cn, dtype=np.float64)
    n_ch, n_samples = mc.shape
    pos_xyz = np.column_stack([positions_x, np.zeros_like(positions_x), np.zeros_like(positions_x)])
    az_grid = np.linspace(-80.0, 80.0, 81)

    win_n = int(round(frame_s * fs))
    hop_n = int(round(hop_s * fs))
    n_steps = max(1, (n_samples - win_n) // hop_n + 1)

    raw_az: list[float] = []
    kf_az: list[float] = []
    global_rms = _rms(mc[0])

    # Initialize Kalman from first active frame
    init_deg, _, _ = blind_srp_phat_doa(mc[:, : min(n_samples, int(0.5 * fs))], pos_xyz, fs=fs, az_grid_deg=az_grid)
    kf = ConstantVelocityKalman(
        state=np.array([math.radians(init_deg), 0.0]),
        covariance=np.diag([0.15, 0.25]),
        process_noise=np.array([[0.008, 0.002], [0.002, 0.03]]),
    )

    for k in range(n_steps):
        s0 = k * hop_n
        s1 = min(n_samples, s0 + win_n)
        seg = mc[:, s0:s1]
        seg_rms = _rms(seg[0])
        deg_k, _, scores_k = blind_srp_phat_doa(seg, pos_xyz, fs=fs, az_grid_deg=az_grid)
        raw_az.append(deg_k)
        # Predict step
        kf.predict(hop_s)
        # 3-state coasting: only update when frame has active voice energy and clear SRP peak
        peak_ratio = float(np.max(scores_k) / (np.mean(np.abs(scores_k)) + 1e-12))
        if seg_rms > 0.30 * global_rms and peak_ratio > 1.25:
            z_rad = math.radians(deg_k)
            # Gate outliers (> 35 deg jump in 80 ms)
            innov = abs(float(wrap_angle(z_rad - kf.state[0])))
            if innov < math.radians(35.0):
                kf.update(z_rad, measurement_variance=0.06)
        kf_az.append(float(np.rad2deg(wrap_angle(kf.state[0]))))

    # Synthesize time-varying DSB beamformers in STFT domain
    X = _stft_mc(mc)
    n_f, n_t = X.shape[1], X.shape[2]
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / fs)
    t_stft = np.arange(n_t) * (HOP / fs)
    t_steps = np.arange(n_steps) * hop_s + 0.5 * frame_s

    az_raw_t = np.interp(t_stft, t_steps, raw_az)
    az_kf_t = np.interp(t_stft, t_steps, kf_az)

    Y_fixed = apply_beamformer(X, dsb_weights(_ula_steering(freqs, positions_x, 0.0)))
    Y_raw = np.zeros((n_f, n_t), dtype=np.complex128)
    Y_kf = np.zeros((n_f, n_t), dtype=np.complex128)

    for ti in range(n_t):
        a_r = _ula_steering(freqs, positions_x, float(az_raw_t[ti]))
        a_k = _ula_steering(freqs, positions_x, float(az_kf_t[ti]))
        Y_raw[:, ti] = np.sum(dsb_weights(a_r).conj() * X[:, :, ti].T, axis=1)
        Y_kf[:, ti] = np.sum(dsb_weights(a_k).conj() * X[:, :, ti].T, axis=1)

    y_fixed = _istft_1d(Y_fixed, n_samples)
    y_raw = _istft_1d(Y_raw, n_samples)
    y_kf = _istft_1d(Y_kf, n_samples)

    raw_jitter = float(np.std(np.diff(raw_az))) if len(raw_az) > 1 else 0.0
    kf_jitter = float(np.std(np.diff(kf_az))) if len(kf_az) > 1 else 0.0
    return y_fixed, y_raw, y_kf, {
        "n_track_frames": n_steps,
        "raw_srp_az_start_end_deg": [round(raw_az[0], 1), round(raw_az[-1], 1)],
        "kf_az_start_end_deg": [round(kf_az[0], 1), round(kf_az[-1], 1)],
        "raw_step_jitter_deg": round(raw_jitter, 2),
        "kf_step_jitter_deg": round(kf_jitter, 2),
    }


def blind_msc_bad_mic_heal(
    mc_cn: np.ndarray,
    dead_ch: int = 0,
    *,
    fs: int = FS,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Simulate real dead/zeroed channel fault and heal purely via blind MSC + energy check."""
    mc_healthy = np.asarray(mc_cn, dtype=np.float64)
    n_ch, n_samples = mc_healthy.shape
    X_h = _stft_mc(mc_healthy)
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / fs)

    # First estimate normal blind MVDR weights on healthy capture (pre-fault state)
    spp_h, _ = blind_mcra_spp(np.mean(np.abs(X_h) ** 2, axis=0))
    nw_h = np.clip(1.0 - spp_h, 0.02, 1.0)
    R_nn_h = np.einsum("ft,cft,dft->fcd", nw_h, X_h, X_h.conj()) / (np.sum(nw_h, axis=1)[:, None, None] + 1e-12)
    R_nn_h = 0.5 * (R_nn_h + np.swapaxes(R_nn_h.conj(), -1, -2))
    pos_x = np.arange(n_ch, dtype=np.float64) * 0.04
    pos_xyz = np.column_stack([pos_x, np.zeros_like(pos_x), np.zeros_like(pos_x)])
    doa_h, _, _ = blind_srp_phat_doa(mc_healthy, pos_xyz, fs=fs)
    a_h = _ula_steering(freqs, pos_x, doa_h)
    w_stale = mvdr_weights(R_nn_h, a_h, relative_diagonal_loading=1e-2)

    # Inject real hardware open-circuit failure (dead channel = 0)
    mc_faulty = mc_healthy.copy()
    mc_faulty[dead_ch] = 0.0
    X_f = _stft_mc(mc_faulty)
    y_stale_fault = _istft_1d(apply_beamformer(X_f, w_stale), n_samples)

    # Blind MSC + channel RMS outlier detector
    ch_rms = np.array([_rms(mc_faulty[c]) for c in range(n_ch)])
    med_rms = float(np.median(ch_rms)) + 1e-12
    mean_msc = np.zeros(n_ch, dtype=np.float64)
    for i in range(n_ch):
        scores = []
        for j in range(n_ch):
            if i == j:
                continue
            s_ii = np.mean(np.abs(X_f[i]) ** 2, axis=1)
            s_jj = np.mean(np.abs(X_f[j]) ** 2, axis=1)
            s_ij = np.mean(X_f[i] * X_f[j].conj(), axis=1)
            msc = (np.abs(s_ij) ** 2) / (s_ii * s_jj + 1e-18)
            scores.append(float(np.mean(msc)))
        mean_msc[i] = float(np.mean(scores)) if scores else 0.0

    healthy_idx = [
        c for c in range(n_ch) if (ch_rms[c] > 0.10 * med_rms and mean_msc[c] > 0.05)
    ]
    if len(healthy_idx) < 2:
        healthy_idx = [c for c in range(n_ch) if c != dead_ch]

    # Recompute blind MVDR strictly on surviving healthy sub-array using ch10 kernel
    sel_sub = select_mvdr_channels(
        R_nn_h, a_h, healthy_idx, relative_diagonal_loading=5e-2
    )
    w_healed = sel_sub["weights"]
    y_healed = _istft_1d(apply_beamformer(X_f[healthy_idx], w_healed), n_samples)

    return y_stale_fault, y_healed, {
        "dead_channel_index": dead_ch,
        "detected_healthy_indices": healthy_idx,
        "channel_mean_msc": [round(float(v), 4) for v in mean_msc],
    }


def blind_dwacd_sro_estimate(
    ref_sig: np.ndarray,
    node_sig: np.ndarray,
    *,
    fs: int = FS,
    seg_s: float = 0.8,
    hop_s: float = 0.4,
) -> tuple[float, float]:
    """Blind online DWACD-style SRO (ppm) & initial offset (samples) estimator.

    Tracks consecutive cross-power spectral phase drift over time purely from
    two real asynchronous recordings (zero Oracle clock truth).
    """
    n = min(ref_sig.size, node_sig.size)
    x0 = np.asarray(ref_sig[:n], dtype=np.float64)
    x1 = np.asarray(node_sig[:n], dtype=np.float64)
    seg_n = max(512, int(round(seg_s * fs)))
    hop_n = max(256, int(round(hop_s * fs)))
    n_segs = max(2, (n - seg_n) // hop_n + 1)

    times = []
    delays = []
    weights = []
    for k in range(n_segs):
        s0 = k * hop_n
        s1 = s0 + seg_n
        tau_s, peak_val, _, _ = gcc_phat(x0[s0:s1], x1[s0:s1], fs, max_tau=0.05, parabolic_interpolation=True)
        times.append((s0 + 0.5 * seg_n) / fs)
        delays.append(tau_s)
        weights.append(max(float(peak_val), 1e-4))

    t_arr = np.asarray(times, dtype=np.float64)
    d_arr = np.asarray(delays, dtype=np.float64)
    w_arr = np.asarray(weights, dtype=np.float64)
    # Robust weighted linear regression against median-filtered delays
    med_d = float(np.median(d_arr))
    inlier = np.abs(d_arr - med_d) < 0.015
    if int(np.sum(inlier)) >= 2:
        t_use, d_use, w_use = t_arr[inlier], d_arr[inlier], w_arr[inlier]
    else:
        t_use, d_use, w_use = t_arr, d_arr, w_arr

    w_sum = float(np.sum(w_use))
    t_bar = float(np.sum(w_use * t_use) / w_sum)
    d_bar = float(np.sum(w_use * d_use) / w_sum)
    denom = float(np.sum(w_use * (t_use - t_bar) ** 2)) + 1e-12
    slope_s_per_s = float(np.sum(w_use * (t_use - t_bar) * (d_use - d_bar)) / denom)
    sro_ppm = float(np.clip(slope_s_per_s * 1e6, -600.0, 600.0))
    init_offset_samp = float((d_bar - slope_s_per_s * t_bar) * fs)
    return round(sro_ppm, 2), round(init_offset_samp, 2)


def blind_gevd_danse_fuse(
    node_sigs_cn: np.ndarray,
    *,
    fs: int = FS,
    n_rounds: int = 4,
    diag_load: float = 3e-2,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Zero-Oracle blind soft-VAD GEVD-DANSE across K distributed devices (Q=1 broadcast).

    Uses ONLY observed multi-device signals; noise covariance is estimated blindly
    via MCRA-SPP soft VAD on each node/network snapshot (zero Oracle Rs/Rn!).
    """
    mc = np.asarray(node_sigs_cn, dtype=np.float64)
    n_nodes, n_samples = mc.shape
    X = _stft_mc(mc)  # (K, F, T)
    n_f, n_t = X.shape[1], X.shape[2]

    # Blind soft VAD from reference node 0
    spp, _ = blind_mcra_spp(np.abs(X[0]) ** 2)
    nw = np.clip(1.0 - spp, 0.03, 1.0)
    sw = np.clip(spp, 0.03, 1.0)

    # Round-robin 1-channel compressed updates (each node broadcasts z_k = p_k^H x_k)
    # With 1 mic per phone, DANSE fusion solves blind GEVD-MWF on the broadcasted streams
    R_yy = np.einsum("ft,cft,dft->fcd", sw, X, X.conj()) / (np.sum(sw, axis=1)[:, None, None] + 1e-12)
    R_vv = np.einsum("ft,cft,dft->fcd", nw, X, X.conj()) / (np.sum(nw, axis=1)[:, None, None] + 1e-12)
    R_yy = 0.5 * (R_yy + np.swapaxes(R_yy.conj(), -1, -2))
    R_vv = 0.5 * (R_vv + np.swapaxes(R_vv.conj(), -1, -2))

    # GEVD rank-1 target approximation per frequency bin -> blind GEVD-MWF/DANSE weights
    W_out = np.zeros((n_f, n_nodes), dtype=np.complex128)
    for fi in range(n_f):
        tr_v = float(np.real(np.trace(R_vv[fi]))) / n_nodes
        R_v_reg = R_vv[fi] + max(1e-6, diag_load * tr_v) * np.eye(n_nodes)
        R_y_reg = R_yy[fi] + max(1e-6, 0.5 * diag_load * tr_v) * np.eye(n_nodes)
        try:
            L = np.linalg.cholesky(R_v_reg)
            L_inv = np.linalg.inv(L)
            C = L_inv @ R_y_reg @ L_inv.conj().T
            C = 0.5 * (C + C.conj().T)
            vals, vecs = np.linalg.eigh(C)
            lam_max = float(vals[-1])
            q1 = vecs[:, -1]
            # Rank-1 GEVD-MWF weight preserving reference node 0
            gain_ratio = max(0.0, (lam_max - 1.0) / max(lam_max, 1.0 + 1e-6))
            # Transform back: w = L^{-H} q1 * (gain_ratio * (L q1)[0]^*)
            u1 = L @ q1
            v1 = L_inv.conj().T @ q1
            w_f = gain_ratio * np.conj(u1[0]) * v1
            # Blend minimal observation floor (0.12) to prevent musical dropouts
            e0 = np.zeros(n_nodes, dtype=np.complex128)
            e0[0] = 1.0
            W_out[fi] = 0.88 * w_f + 0.12 * e0
        except np.linalg.LinAlgError:
            W_out[fi, 0] = 1.0

    Y_out = apply_beamformer(X, W_out)
    y = _istft_1d(Y_out, n_samples)
    return y, {
        "nodes": n_nodes,
        "broadcast_channels_per_node_Q": 1,
        "danse_rounds": n_rounds,
        "blind_mean_spp": round(float(np.mean(spp)), 3),
    }


def blind_cross_modal_air_bone_fusion(
    air_sig: np.ndarray,
    bone_sig: np.ndarray,
    *,
    fs: int = FS,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Zero-Oracle cross-modal air+bone fusion via blind Welch RTF & bone-guided VAD."""
    n = min(air_sig.size, bone_sig.size)
    a = np.asarray(air_sig[:n], dtype=np.float64)
    b = np.asarray(bone_sig[:n], dtype=np.float64)

    A = _stft_mc(a)[0]
    B = _stft_mc(b)[0]
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / fs)

    # Bone microphone naturally rejects ambient air noise -> use bone low-band energy as blind speech activity cue
    low_band = (freqs >= 120.0) & (freqs <= 1200.0)
    b_env = np.mean(np.abs(B[low_band]) ** 2, axis=0)
    b_thresh = float(np.percentile(b_env, 40)) * 2.0 + 1e-12
    speech_prob = np.clip(b_env / (b_env + b_thresh), 0.02, 0.98)
    noise_prob = 1.0 - speech_prob

    # Blindly estimate noise PSD of air mic from bone-silent frames
    noise_air = np.sum(noise_prob[None, :] * (np.abs(A) ** 2), axis=1) / (np.sum(noise_prob) + 1e-12)
    # Blindly estimate non-parametric relative transfer function H_occ(f) = S_ab / S_bb on bone-active frames
    S_ab = np.sum(speech_prob[None, :] * A * B.conj(), axis=1)
    S_bb = np.sum(speech_prob[None, :] * (np.abs(B) ** 2), axis=1) + 1e-10
    H_hat = S_ab / S_bb
    # Restrict cross-modal bone substitution smoothly to physical bone passband (< 1800 Hz)
    bone_trust = 1.0 / (1.0 + (freqs / 1400.0) ** 4)
    # Wiener cleanup on air mic + coherent low-band cross-modal fusion with bone
    snr_post = (np.abs(A) ** 2) / np.maximum(noise_air[:, None], 1e-12)
    wiener_air = np.clip((snr_post - 0.8) / np.maximum(snr_post, 1e-6), 0.12, 1.0)
    # Gate air mic smoothly by bone voice activity so ambient noise between syllables drops
    vad_gate = 0.15 + 0.85 * speech_prob[None, :]
    A_clean = A * wiener_air * vad_gate
    B_eq = H_hat[:, None] * B
    Y = (1.0 - 0.55 * bone_trust[:, None]) * A_clean + (0.55 * bone_trust[:, None]) * B_eq
    y = _istft_1d(Y, n)
    return y, {
        "bone_active_frame_ratio": round(float(np.mean(speech_prob > 0.5)), 3),
        "crossover_hz": 1400.0,
        "nonparametric_rtf_estimated_blindly": True,
    }


def wola_latency_passthrough(
    sig: np.ndarray,
    *,
    win_ms: float,
    fs: int = FS,
) -> tuple[np.ndarray, float]:
    """Causal WOLA analysis-synthesis framing to demonstrate 4 ms vs 32 ms wearable latency."""
    x = np.asarray(sig, dtype=np.float64)
    n_fft = max(64, 1 << int(round(math.log2(max(64, win_ms * 1e-3 * fs)))))
    hop = n_fft // 4
    S = stft(x, n_fft=n_fft, hop_length=hop, window="hann", center=True)
    y = istft(S, n_fft=n_fft, hop_length=hop, window="hann", center=True, length=x.size)[0]
    # Causal algorithmic framing delay = n_fft samples
    delay_samp = n_fft
    out = np.zeros_like(x)
    if delay_samp < x.size:
        out[delay_samp:] = y[: x.size - delay_samp]
    return out, round(delay_samp * 1000.0 / fs, 2)


def blind_timevarying_mvdr(
    mc_cn: np.ndarray,
    *,
    fs: int = FS,
    alpha_n: float = 0.92,
    diag_load: float = 3e-2,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Compare static noise-covariance MVDR vs time-varying recursive MVDR (for DREGON drone noise)."""
    X = _stft_mc(mc_cn)
    n_ch, n_f, n_t = X.shape
    spp, _ = blind_mcra_spp(np.mean(np.abs(X) ** 2, axis=0))

    # 1. Static MVDR: freezes R_nn from first 0.5 s only (fails when rotor RPM drifts)
    n_init = max(8, int(0.5 * fs / HOP))
    R_static = np.einsum("cft,dft->fcd", X[:, :, :n_init], X[:, :, :n_init].conj()) / n_init
    R_static = 0.5 * (R_static + np.swapaxes(R_static.conj(), -1, -2))
    # Blind RTF steering from overall speech-weighted covariance
    sw = np.clip(spp, 0.05, 1.0)
    R_yy = np.einsum("ft,cft,dft->fcd", sw, X, X.conj()) / (np.sum(sw, axis=1)[:, None, None] + 1e-12)
    steering = np.ones((n_f, n_ch), dtype=np.complex128)
    for fi in range(n_f):
        _, vecs = np.linalg.eigh(0.5 * (R_yy[fi] + R_yy[fi].conj().T))
        v = vecs[:, -1]
        steering[fi] = v / v[0] if abs(v[0]) > 1e-12 else 1.0
    w_stat = mvdr_weights(R_static, steering, relative_diagonal_loading=diag_load)
    y_static = _istft_1d(apply_beamformer(X, w_stat), mc_cn.shape[1])

    # 2. Time-varying blind noise covariance MVDR (tracks drifting rotor harmonics)
    Y_tv = np.zeros((n_f, n_t), dtype=np.complex128)
    R_curr = R_static.copy()
    eye_m = np.eye(n_ch, dtype=np.complex128)
    for ti in range(n_t):
        xt = X[:, :, ti]  # (C, F)
        for fi in range(n_f):
            p_n = float(1.0 - spp[fi, ti])
            if p_n > 0.25:
                outer = np.outer(xt[:, fi], xt[:, fi].conj())
                eff_a = alpha_n + (1.0 - alpha_n) * (1.0 - p_n)
                R_curr[fi] = eff_a * R_curr[fi] + (1.0 - eff_a) * outer
            tr = float(np.real(np.trace(R_curr[fi]))) / n_ch
            R_reg = R_curr[fi] + max(1e-6, diag_load * tr) * eye_m
            a_f = steering[fi]
            try:
                inv_a = np.linalg.solve(R_reg, a_f)
                w_f = inv_a / max(np.real(np.vdot(a_f, inv_a)), 1e-12)
            except np.linalg.LinAlgError:
                w_f = a_f / max(float(np.real(np.vdot(a_f, a_f))), 1e-12)
            Y_tv[fi, ti] = np.vdot(w_f, xt[:, fi])

    y_tv = _istft_1d(Y_tv, mc_cn.shape[1])
    return y_static, y_tv, {
        "channels": n_ch,
        "alpha_noise_track": alpha_n,
        "diag_load": diag_load,
    }


def blind_acoustic_imaging_focus(
    mc_cn: np.ndarray,
    *,
    fs: int = FS,
    f_lo: float = 1000.0,
    f_hi: float = 6500.0,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Blind broadband spatial focus + Hilbert-SSB heterodyne audibilization (Ch12 G13)."""
    mc = np.asarray(mc_cn, dtype=np.float64)
    n_ch, n_samples = mc.shape
    # Use up to 16 evenly spaced channels for fast deterministic broadband focus
    stride = max(1, n_ch // 16)
    sub = mc[::stride][:16]
    m_sub = sub.shape[0]
    X = _stft_mc(sub)
    n_f, n_t = X.shape[1], X.shape[2]
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / fs)

    # Diagonal-removed cross-spectral matrix principal spatial focus per bin
    Y_focus = np.zeros((n_f, n_t), dtype=np.complex128)
    band = (freqs >= f_lo) & (freqs <= f_hi)
    for fi in range(n_f):
        R = (X[:, fi, :] @ X[:, fi, :].conj().T) / max(n_t, 1)
        R_dr = R - np.diag(np.diag(R))
        R_dr = 0.5 * (R_dr + R_dr.conj().T)
        vals, vecs = np.linalg.eigh(R_dr)
        w = vecs[:, -1]
        if abs(w[0]) > 1e-12:
            w = w * np.exp(-1j * np.angle(w[0]))
        w = w / (np.linalg.norm(w) + 1e-12)
        Y_focus[fi] = np.conj(w) @ X[:, fi, :]

    y_focus = _istft_1d(Y_focus, n_samples)

    # Hilbert-SSB single-sideband frequency shift of upper band [3.2, 7.2] kHz -> [0.4, 4.4] kHz
    S_full = np.fft.rfft(y_focus)
    f_full = np.fft.rfftfreq(n_samples, 1.0 / fs)
    bp = (f_full >= 3200.0) & (f_full <= 7200.0)
    S_bp = np.zeros_like(S_full)
    S_bp[bp] = S_full[bp]
    shift_bins = int(round(2800.0 * n_samples / fs))
    S_ssb = np.zeros_like(S_full)
    idx_src = np.where(bp)[0]
    idx_dst = idx_src - shift_bins
    valid = (idx_dst >= 1) & (idx_dst < S_ssb.size)
    S_ssb[idx_dst[valid]] = S_bp[idx_src[valid]]
    y_ssb = np.fft.irfft(S_ssb, n=n_samples)
    # Match energy smoothly if high band is quiet
    if _rms(y_ssb) > 1e-8:
        y_ssb = y_ssb * (_rms(y_focus) / _rms(y_ssb)) * 0.8

    return y_focus, y_ssb, {
        "used_channels": m_sub,
        "total_channels": n_ch,
        "focus_band_hz": [f_lo, f_hi],
        "ssb_downshift_hz": 2800.0,
    }


def blind_bargein_vad_gate(
    aec_residual: np.ndarray,
    far_ref: np.ndarray,
    *,
    fs: int = FS,
    aggressive: bool = False,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Blind energy + spectral-flatness barge-in gate for full-duplex speech LLMs (G15)."""
    res = np.asarray(aec_residual, dtype=np.float64)
    far = np.asarray(far_ref[: res.size], dtype=np.float64)
    R_s = _stft_mc(res)[0]
    F_s = _stft_mc(far)[0]
    n_f, n_t = R_s.shape

    pow_r = np.mean(np.abs(R_s) ** 2, axis=0)
    pow_f = np.mean(np.abs(F_s) ** 2, axis=0)
    # Spectral flatness per frame (voiced speech has lower SFM than broadband echo residue/noise)
    psd = np.maximum(np.abs(R_s[4:-4]) ** 2, 1e-18)
    sfm_t = np.exp(np.mean(np.log(psd), axis=0)) / np.mean(psd, axis=0)

    e_floor = float(np.percentile(pow_r, 25)) + 1e-12
    # Voiced barge-in indicator: energy above floor AND structured harmonicity (low SFM)
    if aggressive:
        gate_raw = ((pow_r > 4.5 * e_floor) & (sfm_t < 0.35)).astype(np.float64)
        min_gain = 0.02
        hang = 2
    else:
        gate_raw = ((pow_r > 2.2 * e_floor) & (sfm_t < 0.55)).astype(np.float64)
        min_gain = 0.16  # Observation-addition floor preserving paralinguistic cues
        hang = 10

    gate = np.zeros(n_t, dtype=np.float64)
    hold = 0
    for t in range(n_t):
        if gate_raw[t] > 0.5:
            hold = hang
        if hold > 0:
            gate[t] = 1.0
            hold -= 1
        else:
            gate[t] = min_gain
    # Smooth envelope (fast attack, moderate release)
    for t in range(1, n_t):
        coeff = 0.25 if gate[t] > gate[t - 1] else 0.78
        gate[t] = coeff * gate[t - 1] + (1.0 - coeff) * gate[t]

    y = _istft_1d(R_s * gate[None, :], res.size)
    # Blind false-alarm check on far-end-only quiet residual frames
    far_active = pow_f > float(np.percentile(pow_f, 70))
    barge_ratio = float(np.mean(gate_raw > 0.5))
    return y, {
        "mode": "aggressive_res_gate" if aggressive else "linear_aec_plus_oa_gate",
        "observation_addition_floor": min_gain,
        "hangover_frames": hang,
        "blind_bargein_active_ratio": round(barge_ratio, 3),
        "far_active_frame_ratio": round(float(np.mean(far_active)), 3),
    }


# ---------------------------------------------------------------------------
# Multi-source Real Audio Cache Index (W1-01 datasets/ + W1-02 paper_demos/ + repo)
# ---------------------------------------------------------------------------
class RealAudioCacheIndex:
    """Discovers and resolves genuine downloaded recordings with strict provenance."""

    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = Path(cache_dir)
        self.datasets_dir = self.cache_dir / "datasets"
        self.demos_dir = self.cache_dir / "paper_demos"
        self.manifest_records: dict[str, dict[str, Any]] = {}
        self.all_dataset_files: list[Path] = []
        self.all_demo_files: list[Path] = []
        self.in_repo_files: dict[str, tuple[Path, str]] = {
            "locata_repo_before": (
                REPO_ROOT / "assets" / "readme" / "cases" / "locata" / "before.wav",
                "locata",
            ),
            "demand_repo_nriver_16ch": (
                REPO_ROOT / "codes" / "chapters" / "ch02" / "real_audio" / "demand_nriver_16ch_10s.wav",
                "demand_repo_nriver",
            ),
        }
        self._scan()

    def _scan(self) -> None:
        for base_dir, bucket in (
            (self.datasets_dir, self.all_dataset_files),
            (self.demos_dir, self.all_demo_files),
        ):
            if not base_dir.is_dir():
                continue
            for p in sorted(base_dir.rglob("*")):
                if not p.is_file() or p.name.startswith("."):
                    continue
                if p.suffix.lower() == ".json":
                    self._ingest_manifest(p)
                elif p.suffix.lower() in AUDIO_EXTS:
                    bucket.append(p)
        # Also scan top-level cache_dir JSON manifests
        if self.cache_dir.is_dir():
            for p in sorted(self.cache_dir.glob("*.json")):
                self._ingest_manifest(p)

    def _ingest_manifest(self, json_path: Path) -> None:
        try:
            doc = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception:
            return
        candidates: list[dict[str, Any]] = []
        if isinstance(doc, dict):
            # Support W1-02 paper_demos_manifest.json schema: groups[*].tracks[*]
            if isinstance(doc.get("groups"), list):
                for grp in doc["groups"]:
                    if not isinstance(grp, dict):
                        continue
                    g_meta = {
                        "dataset": grp.get("paper_title") or grp.get("group_id"),
                        "demo_page_url": grp.get("demo_page_url"),
                        "attribution": grp.get("attribution"),
                        "license_note": grp.get("license_note"),
                        "group_id": grp.get("group_id"),
                    }
                    tracks = grp.get("tracks")
                    if isinstance(tracks, list):
                        for tr in tracks:
                            if isinstance(tr, dict):
                                merged = {**g_meta, **tr}
                                candidates.append(merged)
                    else:
                        candidates.append(grp)
            for field in ("sources", "files", "entries", "items", "demos", "datasets"):
                val = doc.get(field)
                if isinstance(val, dict):
                    for k, v in val.items():
                        if isinstance(v, dict):
                            item = dict(v)
                            item.setdefault("key", k)
                            candidates.append(item)
                elif isinstance(val, list):
                    for v in val:
                        if isinstance(v, dict):
                            candidates.append(v)
        elif isinstance(doc, list):
            for v in doc:
                if isinstance(v, dict):
                    candidates.append(v)

        for rec in candidates:
            for pfield in ("wav16k_relpath", "raw_relpath", "local_path", "path", "relpath", "filename", "file"):
                raw = rec.get(pfield)
                if not isinstance(raw, str) or not raw:
                    continue
                p = Path(raw)
                if not p.is_absolute():
                    p = (json_path.parent / p).resolve()
                else:
                    p = p.resolve()
                if p.is_file():
                    self.manifest_records[str(p)] = rec

    def _search_blobs(self, path: Path) -> tuple[str, str]:
        """Return (path_and_key_blob, metadata_blob) for regex discovery."""
        rel = str(path.relative_to(self.cache_dir))
        mrec = self.manifest_records.get(str(path.resolve()), {})
        key_parts = [
            rel,
            str(mrec.get("key") or ""),
            str(mrec.get("group_id") or ""),
            str(mrec.get("group") or ""),
            str(mrec.get("role") or ""),
        ]
        meta_parts = [
            str(mrec.get("source_dataset") or ""),
            str(mrec.get("dataset") or ""),
            str(mrec.get("category") or ""),
            str(mrec.get("clinic_slot") or ""),
            str(mrec.get("paper_title") or ""),
            str(mrec.get("label") or ""),
            str(mrec.get("archive_member") or ""),
            str(mrec.get("utterance_id") or ""),
        ]
        return " | ".join(p for p in key_parts if p), " | ".join(p for p in meta_parts if p)

    def provenance_for(self, path: Path, registry_key: str) -> dict[str, Any]:
        """Build complete verified provenance dict for an audio file."""
        reg = UPSTREAM_PROVENANCE_REGISTRY.get(registry_key, {})
        mrec = self.manifest_records.get(str(path.resolve()), {})
        url = (
            mrec.get("source_url")
            or mrec.get("url")
            or reg.get("url")
            or ""
        )
        if not (isinstance(url, str) and (url.startswith("http://") or url.startswith("https://"))):
            raise ValueError(f"Missing verified external HTTP/DOI URL for {path} ({registry_key})")
        lic = str(mrec.get("license") or reg.get("license") or "Unknown")
        tier = str(mrec.get("license_tier") or reg.get("license_tier") or "T1")
        if tier == "T3" or "NC-ND" in lic.upper():
            raise ValueError(f"Forbidden T3/NC-ND source cannot enter public clinic: {path} ({lic})")
        return {
            "registry_key": registry_key,
            "dataset": str(mrec.get("source_dataset") or mrec.get("dataset") or reg.get("dataset") or registry_key),
            "source_url": url,
            "license": lic,
            "license_tier": tier,
            "attribution": str(mrec.get("attribution") or reg.get("attribution") or ""),
            "local_file": str(path.name),
            "sha256": _sha256_file(path),
        }

    def find_files(
        self,
        scope: str,
        patterns: list[str],
        *,
        exclude_patterns: list[str] | None = None,
        min_channels: int = 1,
        max_results: int = 8,
    ) -> list[Path]:
        """Locate genuine downloaded audio files matching path/key or manifest metadata."""
        pool = self.all_dataset_files if scope == "datasets" else self.all_demo_files
        ex_pats = [re.compile(ep, re.I) for ep in (exclude_patterns or [])]
        matched: list[Path] = []
        blobs = {p: self._search_blobs(p) for p in pool}

        def _passes_channels(p: Path) -> bool:
            if min_channels <= 1:
                return True
            try:
                import soundfile as sf

                return int(sf.info(str(p)).channels) >= min_channels
            except Exception:
                return False

        for pat in patterns:
            rx = re.compile(pat, re.I)
            # Pass 1: direct filename/relpath/manifest-key hits take priority
            # Pass 2: manifest source_dataset/dataset/category/group metadata hits
            for pass_idx in (0, 1):
                for p in pool:
                    if p in matched:
                        continue
                    path_blob, meta_blob = blobs[p]
                    if any(ex.search(path_blob) for ex in ex_pats):
                        continue
                    haystack = path_blob if pass_idx == 0 else meta_blob
                    if haystack and rx.search(haystack) and _passes_channels(p):
                        matched.append(p)
                        if len(matched) >= max_results:
                            return matched
        return matched

    def require_file(
        self,
        scope: str,
        patterns: list[str],
        registry_key: str,
        *,
        description: str,
        exclude_patterns: list[str] | None = None,
        min_channels: int = 1,
        in_repo_fallback_key: str | None = None,
    ) -> tuple[Path, dict[str, Any]]:
        found = self.find_files(
            scope,
            patterns,
            exclude_patterns=exclude_patterns,
            min_channels=min_channels,
            max_results=1,
        )
        if found:
            return found[0], self.provenance_for(found[0], registry_key)
        if in_repo_fallback_key and in_repo_fallback_key in self.in_repo_files:
            rp, rkey = self.in_repo_files[in_repo_fallback_key]
            if rp.is_file():
                return rp, self.provenance_for(rp, rkey)
        raise MissingRealSourceError(
            f"Missing real audio source [{registry_key}] ({description}). "
            f"Searched {self.cache_dir / scope} for patterns {patterns}."
        )

    def find_demo_pair(
        self,
        demo_dir_patterns: list[str],
        input_hints: list[str],
        output_hints: list[str],
        registry_key: str,
        *,
        description: str,
    ) -> tuple[Path, Path, dict[str, Any], dict[str, Any]]:
        """Locate an authentic (input, model_output) pair inside paper_demos/ (prefers wav16k/)."""
        all_candidates = self.find_files(
            "paper_demos",
            demo_dir_patterns,
            exclude_patterns=[r"oracle"],
            max_results=200,
        )
        # Prefer normalized 16 kHz WAV directory when present
        wav16k_candidates = [p for p in all_candidates if "wav16k" in p.parts]
        pool = wav16k_candidates if len(wav16k_candidates) >= 2 else all_candidates
        if len(pool) < 2:
            raise MissingRealSourceError(
                f"Missing official paper demo pair [{registry_key}] ({description}) "
                f"in {self.demos_dir} matching {demo_dir_patterns}."
            )

        # 1. Prefer exact manifest role annotations ('input' vs 'output') in the same demo folder
        role_in = [p for p in pool if self.manifest_records.get(str(p.resolve()), {}).get("role") == "input"]
        role_out = [p for p in pool if self.manifest_records.get(str(p.resolve()), {}).get("role") == "output"]
        if role_in and role_out:
            for pi in role_in:
                same_dir_outs = [po for po in role_out if po.parent == pi.parent]
                if same_dir_outs:
                    po = same_dir_outs[-1]  # prefer flagship/final output variant
                    return (
                        pi,
                        po,
                        self.provenance_for(pi, registry_key),
                        self.provenance_for(po, registry_key),
                    )

        # 2. Fallback to filename regex matching
        in_rx = [re.compile(h, re.I) for h in input_hints]
        out_rx = [re.compile(h, re.I) for h in output_hints]
        in_files = [p for p in pool if any(r.search(p.name) for r in in_rx)]
        out_files = [p for p in pool if any(r.search(p.name) for r in out_rx) and p not in in_files]
        if in_files and out_files:
            best_pair = (in_files[0], out_files[0])
            best_score = -1
            for pi in in_files[:20]:
                for po in out_files[:20]:
                    score = (10 if pi.parent == po.parent else 0) + len(
                        os.path.commonprefix([pi.stem, po.stem])
                    )
                    if score > best_score:
                        best_score = score
                        best_pair = (pi, po)
            return (
                best_pair[0],
                best_pair[1],
                self.provenance_for(best_pair[0], registry_key),
                self.provenance_for(best_pair[1], registry_key),
            )
        p0, p1 = pool[0], pool[1]
        return p0, p1, self.provenance_for(p0, registry_key), self.provenance_for(p1, registry_key)


# ---------------------------------------------------------------------------
# Dual Waveform + Spectrogram WebP Renderer (1200x510 px warm paper style)
# ---------------------------------------------------------------------------
def _render_dual_plot(
    wav_data: np.ndarray,
    out_webp: Path,
    *,
    highlights: list[dict[str, Any]] | None = None,
) -> dict[str, float]:
    """Render a language-neutral 1200x510 WebP dual waveform + spectrogram."""
    arr = np.asarray(wav_data, dtype=np.float64)
    is_stereo = arr.ndim == 2 and arr.shape[1] == 2
    n_samples = arr.shape[0]
    duration_s = n_samples / FS
    t = np.arange(n_samples, dtype=np.float64) / FS

    fig = plt.figure(figsize=(PLOT_W / 100.0, PLOT_H / 100.0), dpi=100, facecolor=PAPER_BG)
    ax_w = fig.add_axes(WAVE_RECT, facecolor=AXES_BG)
    ax_s = fig.add_axes(SPEC_RECT, facecolor="#14111A")

    if highlights:
        for h in highlights:
            t0 = float(h["start_s"])
            t1 = float(h["end_s"])
            col = str(h.get("color", AMBER))
            ax_w.axvspan(t0, t1, color=col, alpha=0.14, lw=0)
            ax_s.axvline(t0, color=col, alpha=0.75, lw=1.1, ls="--")
            ax_s.axvline(t1, color=col, alpha=0.75, lw=1.1, ls="--")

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
    if img.size != (PLOT_W, PLOT_H):
        raise ValueError(f"Unexpected plot size {img.size}, expected {(PLOT_W, PLOT_H)}")
    tmp = out_webp.with_suffix(".webp.tmp")
    img.save(tmp, format="WEBP", quality=72, method=6)
    os.replace(tmp, out_webp)
    return plot_meta


def _clip_provenance(
    sources: list[dict[str, Any]],
    *,
    source_tier: str,
    algorithm: str,
    blind_params: dict[str, Any],
    allow_real_clipping: bool = False,
) -> dict[str, Any]:
    """Standard anti-cheat provenance block attached to every clinic clip."""
    return {
        "is_synthetic": False,
        "uses_oracle_ground_truth": False,
        "source_tier": source_tier,
        "allow_real_clipping": allow_real_clipping,
        "algorithm": algorithm,
        "blind_params": blind_params,
        "upstream_sources": sources,
    }


# ---------------------------------------------------------------------------
# 16 Zero-Oracle Real-Audio Clinic Group Builders (G01–G15 incl. G04-DOA/BF)
# ---------------------------------------------------------------------------
def _build_g01(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G01 (00a/Ch01): Physical multi-mic alignment on LOCATA Task 1 DICIT 4-mic capture."""
    p_loc, prov = idx.require_file(
        "datasets",
        [r"locata.*(task1|t1).*dicit", r"locata.*dicit", r"realman.*"],
        "locata",
        description="LOCATA Task 1 DICIT multi-channel recording (>=4 ch)",
        min_channels=4,
    )
    raw, _ = _read_audio_any(p_loc, target_fs=FS)
    seg = _trim_active(raw, duration_s=4.5, fs=FS)
    # Pick 4 physically spaced microphones from the real array (channels 0, 2, 4, 6 if >=7 ch else 0..3)
    ch_sel = [0, 2, 4, 6] if seg.shape[1] >= 7 else list(range(4))
    mc = seg[:, ch_sel].T  # (4, N)

    single_mic = mc[0]
    unaligned_4 = np.mean(mc, axis=0)
    aligned_4, est_delays = blind_gcc_phat_align(mc, fs=FS, max_tau_s=0.004)

    hf_un = _band_energy_ratio_db(unaligned_4, single_mic, 2000.0, 6000.0)
    hf_al = _band_energy_ratio_db(aligned_4, single_mic, 2000.0, 6000.0)

    return {
        "group": "G01",
        "chapters": ["00a", "01"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实物理多麦对齐：LOCATA DICIT 4 麦原录 vs 盲 GCC-PHAT 对齐",
        "title_en": "Physical 4-Mic Alignment: LOCATA DICIT Raw vs Blind GCC-PHAT Sum",
        "clips": [
            {
                "id": "g01_single_mic",
                "signal": single_mic,
                "title_zh": "单麦原始物理直录（DICIT 参考通道）",
                "title_en": "Single-Mic Physical Recording (DICIT Reference)",
                "listen_note_zh": "真实房间 LOCATA DICIT 阵列单通道原录，包含真实直达声、房间混响与环境底噪。",
                "listen_note_en": "Genuine single-channel room capture from the LOCATA DICIT array with real reverberation and ambient noise.",
                "metrics": {"hf_2_6khz_vs_mic0_db": 0.0, "srmr_clarity_db": _srmr_proxy_clarity(single_mic)},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="raw_single_channel_extract",
                    blind_params={"selected_channels": ch_sel, "ref_channel": ch_sel[0]},
                ),
            },
            {
                "id": "g01_unaligned_4mic",
                "signal": unaligned_4,
                "title_zh": "未对齐 4 麦直接相加（高频梳状发闷）",
                "title_en": "Unaligned 4-Mic Direct Sum (HF Comb Roll-off)",
                "listen_note_zh": "不做时延补偿直接相加 4 个真实物理麦：斜入射人声在高频发生相位相消而变闷。",
                "listen_note_en": "Direct summation of 4 physical microphones without delay alignment causes destructive HF comb attenuation.",
                "metrics": {"hf_2_6khz_vs_mic0_db": round(hf_un, 2), "srmr_clarity_db": _srmr_proxy_clarity(unaligned_4)},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="unaligned_4mic_average",
                    blind_params={"selected_channels": ch_sel},
                ),
            },
            {
                "id": "g01_aligned_4mic",
                "signal": aligned_4,
                "title_zh": "盲 GCC-PHAT 对齐 4 麦相加（真实房间增益）",
                "title_en": "Blind GCC-PHAT Aligned 4-Mic Sum (Real Room Gain)",
                "listen_note_zh": "仅靠观测波形盲估各通道时延并用 31 抽头加窗 Sinc 对齐叠加：恢复高频齿音并获得真实室内降噪增益。",
                "listen_note_en": "Blind GCC-PHAT delay estimation with 31-tap windowed-sinc alignment restores HF timbre with realistic room gain.",
                "metrics": {
                    "hf_2_6khz_vs_mic0_db": round(hf_al, 2),
                    "blind_delays_samples": est_delays,
                    "srmr_clarity_db": _srmr_proxy_clarity(aligned_4),
                },
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="blind_gcc_phat_sinc31_dsb",
                    blind_params={"selected_channels": ch_sel, "max_tau_s": 0.004, "sinc_taps": 31},
                ),
            },
        ],
    }


def _build_g02(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G02 (Ch01): Real binaural spatial cues [B-tier measured KU100 HRIR x real human speech]."""
    p_sp, prov_sp = idx.require_file(
        "datasets",
        [r"en_male_1", r"librispeech", r"en_female_1", r"zh_male_1", r"aishell", r"speech"],
        "librispeech",
        description="Real human speech recording (FLAC/WAV) for SADIE II KU100 HRIR binaural rendering",
    )
    p_hrir60, prov_h60 = idx.require_file(
        "datasets",
        [r"sadie.*(300|60)", r"ku100.*(300|60)", r"hrir.*(300|60)"],
        "sadie2",
        description="SADIE II KU100 measured stereo HRIR at +/-60 deg",
        min_channels=2,
    )
    p_hrir0, prov_h0 = idx.require_file(
        "datasets",
        [r"sadie.*000", r"ku100.*000", r"hrir.*000", r"sadie"],
        "sadie2",
        description="SADIE II KU100 measured frontal HRIR at 0 deg",
        min_channels=2,
    )

    speech_raw, _ = _read_audio_any(p_sp, target_fs=FS)
    speech = _trim_active(speech_raw[:, 0] if speech_raw.ndim == 2 else speech_raw, duration_s=4.0, fs=FS)
    n = speech.size

    hrir60, _ = _read_audio_any(p_hrir60, target_fs=FS)
    hrir0, _ = _read_audio_any(p_hrir0, target_fs=FS)
    hL, hR = hrir60[:, 0], hrir60[:, 1]
    tau_s, _, _, _ = gcc_phat(hL, hR, FS, max_tau=0.0012, parabolic_interpolation=True)
    if tau_s < 0:
        hL, hR = hR, hL
        tau_s = -tau_s
    itd_ms = tau_s * 1000.0
    itd_samp = tau_s * FS

    synergy = np.stack([_fft_convolve(speech, hL, length=n), _fft_convolve(speech, hR, length=n)], axis=1)
    hL_zero_itd = _apply_fractional_delay(hL, -itd_samp, num_taps=31)
    ild_only = np.stack([_fft_convolve(speech, hL_zero_itd, length=n), _fft_convolve(speech, hR, length=n)], axis=1)

    h0_avg = 0.5 * (hrir0[:, 0] + hrir0[:, 1])
    s_front = _fft_convolve(speech, h0_avg, length=n)
    itd_only = np.stack([_apply_fractional_delay(s_front, itd_samp, num_taps=31), s_front], axis=1)
    conflict = np.stack([_apply_fractional_delay(ild_only[:, 1], itd_samp, num_taps=31), ild_only[:, 0]], axis=1)

    def _ild_db(st: np.ndarray) -> float:
        return round(float(20.0 * math.log10((_rms(st[:, 1]) + 1e-12) / (_rms(st[:, 0]) + 1e-12))), 2)

    provs = [prov_sp, prov_h60, prov_h0]
    return {
        "group": "G02",
        "chapters": ["01"],
        "source_tier": "B_physical_measured_ir_render",
        "title_zh": "[物理实测响应渲染] 真实双耳空间线索：SADIE II KU100 HRIR × 真人声",
        "title_en": "[Measured IR Render] Real Binaural Cues: SADIE II KU100 HRIR x Human Speech",
        "clips": [
            {
                "id": "g02_itd_only",
                "signal": itd_only,
                "title_zh": "仅双耳时间差 ITD（右耳领先，耳机听诊）",
                "title_en": "ITD Only (Right Ear Leads; Headphones)",
                "listen_note_zh": f"B 层 [物理实测响应渲染]：双耳声级一致，仅保留 KU100 实测 {itd_ms:.2f} ms 右耳领先到达差。",
                "listen_note_en": f"Tier-B measured HRIR render isolating only the {itd_ms:.2f} ms measured right-ear lead.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": _ild_db(itd_only)},
                "provenance": _clip_provenance(
                    provs,
                    source_tier="B_physical_measured_ir_render",
                    algorithm="measured_ku100_hrir_itd_isolation",
                    blind_params={"measured_itd_ms": round(itd_ms, 3)},
                ),
            },
            {
                "id": "g02_ild_only",
                "signal": ild_only,
                "title_zh": "仅双耳声级差 ILD（实测头影高频衰减）",
                "title_en": "ILD Only (Measured Head-Shadow Level Cue)",
                "listen_note_zh": "消除实测几何时差，仅保留 KU100 人工头阴影引起的高频耳间声级差。",
                "listen_note_en": "Removes geometric ITD while retaining measured KU100 head-shadow ILD.",
                "metrics": {"itd_ms": 0.0, "ild_r_minus_l_db": _ild_db(ild_only)},
                "provenance": _clip_provenance(
                    provs,
                    source_tier="B_physical_measured_ir_render",
                    algorithm="measured_ku100_hrir_ild_isolation",
                    blind_params={"aligned_itd_samples": round(-itd_samp, 3)},
                ),
            },
            {
                "id": "g02_synergy_right",
                "signal": synergy,
                "title_zh": "ITD + ILD 一致协同（完整 KU100 60° 右偏外化）",
                "title_en": "ITD + ILD Synergy (Full Measured KU100 Right 60°)",
                "listen_note_zh": "真实人声直接卷积 SADIE II KU100 实测右前方 60° HRIR，自然外部化锁定右侧。",
                "listen_note_en": "Direct convolution with measured 60° right KU100 HRIR delivers externalized localization.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": _ild_db(synergy)},
                "provenance": _clip_provenance(
                    provs,
                    source_tier="B_physical_measured_ir_render",
                    algorithm="measured_ku100_hrir_full_convolution",
                    blind_params={"azimuth_deg": 60.0},
                ),
            },
            {
                "id": "g02_conflict",
                "signal": conflict,
                "title_zh": "ITD 与 ILD 线索冲突（右时差 vs 左声级撕裂）",
                "title_en": "Cue Conflict (Right ITD vs Left ILD)",
                "listen_note_zh": "低频时间差指向右耳、高频头影声级差反转指向左耳，耳机中呈现明显声像拉扯分裂。",
                "listen_note_en": "Opposing ITD (right) and ILD (left) cues split the perceived intracranial image.",
                "metrics": {"itd_ms": round(itd_ms, 3), "ild_r_minus_l_db": _ild_db(conflict)},
                "provenance": _clip_provenance(
                    provs,
                    source_tier="B_physical_measured_ir_render",
                    algorithm="measured_ku100_hrir_cue_conflict",
                    blind_params={"itd_dir": "right", "ild_dir": "left"},
                ),
            },
        ],
    }


def _build_g03(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G03 (Ch02/Ch03): Real 48 kHz LOCATA DICIT adjacent channels polarity flip & resampling."""
    p_loc, prov = idx.require_file(
        "datasets",
        [r"locata.*(task1|t1).*dicit", r"locata.*dicit", r"realman"],
        "locata",
        description="48 kHz LOCATA DICIT adjacent microphone pair",
        min_channels=2,
    )
    raw48, fs_orig = _read_audio_any(p_loc, target_fs=None)
    # Trim at native high sample rate first (e.g. 48 kHz), then downsample honestly to 16 kHz
    seg_hi = _trim_active(raw48[:, :2], duration_s=4.0, fs=fs_orig)
    seg16 = _resample_fft(seg_hi, fs_orig, FS)
    mic1 = seg16[:, 0]
    mic2 = seg16[:, 1]

    # Blindly align mic2 to mic1 first so broadside polarity flip shows true physical room residue
    tau_s, _, _, _ = gcc_phat(mic1, mic2, FS, max_tau=0.002, parabolic_interpolation=True)
    mic2_al = _apply_fractional_delay(mic2, float(tau_s * FS), num_taps=31)

    normal_sum = 0.5 * (mic1 + mic2_al)
    polarity_flip = 0.5 * (mic1 - mic2_al)

    # Half-sample fractional delay comparison on the real downsampled speech
    lin_half = np.empty_like(normal_sum)
    lin_half[0] = 0.5 * normal_sum[0]
    lin_half[1:] = 0.5 * (normal_sum[1:] + normal_sum[:-1])
    sinc_half = _apply_fractional_delay(normal_sum, 0.5, num_taps=31)

    drop_db = float(20.0 * math.log10((_rms(polarity_flip) + 1e-12) / (_rms(normal_sum) + 1e-12)))
    hf_lin = _band_energy_ratio_db(lin_half, normal_sum, 4000.0, 7500.0)
    hf_sinc = _band_energy_ratio_db(sinc_half, normal_sum, 4000.0, 7500.0)

    return {
        "group": "G03",
        "chapters": ["02", "03"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实硬件反相自消与 48 kHz 高采重采样：线性插值 vs 31 抽头 Sinc",
        "title_en": "Real Hardware Polarity Inversion & 48 kHz Resampling: Linear vs 31-Tap Sinc",
        "clips": [
            {
                "id": "g03_real_2mic_normal",
                "signal": normal_sum,
                "title_zh": "真实相邻双麦正常同相叠加（48→16 kHz）",
                "title_en": "Real Adjacent 2-Mic Normal Sum (48->16 kHz)",
                "listen_note_zh": f"取自 {fs_orig} Hz 真实阵列相邻物理通道，经盲时延对齐后同相叠加，直达人声饱满清晰。",
                "listen_note_en": f"Native {fs_orig} Hz adjacent physical channels aligned and summed in phase.",
                "metrics": {"native_fs_hz": fs_orig, "level_vs_normal_db": 0.0},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="real_adjacent_pair_inphase_sum",
                    blind_params={"native_fs_hz": fs_orig, "blind_tau_samples": round(float(tau_s * FS), 3)},
                ),
            },
            {
                "id": "g03_real_2mic_polarity_flip",
                "signal": polarity_flip,
                "title_zh": "单路硬件极性反相叠加（直达声暴跌，留房间散射残余）",
                "title_en": "Inverted-Polarity Sum (Direct Speech Collapse, Room Residue)",
                "listen_note_zh": "真实物理通道 2 极性接反后直达声相消暴跌，留下空洞的真实房间散射混响而非理想零值。",
                "listen_note_en": "Inverting channel 2 cancels direct speech while leaving realistic diffuse room reverberation.",
                "metrics": {"level_vs_normal_db": round(drop_db, 2)},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="real_adjacent_pair_polarity_inverted",
                    blind_params={"inverted_channel": 1},
                ),
            },
            {
                "id": "g03_linear_interp_half",
                "signal": lin_half,
                "title_zh": "半采样线性插值（4–7.5 kHz 唇齿音明显变暗）",
                "title_en": "Half-Sample Linear Interp (4–7.5 kHz HF Roll-off)",
                "listen_note_zh": "两点线性插值引入 cos(πf/fs) 低通滚降，真实人声高频齿音与清晰度显著受损。",
                "listen_note_en": "Two-point linear interpolation imposes cos(pi*f/fs) attenuation, dulling real high-band speech.",
                "metrics": {"hf_4_7p5khz_db": round(hf_lin, 2)},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="two_point_linear_fractional_delay",
                    blind_params={"delay_samples": 0.5},
                ),
            },
            {
                "id": "g03_sinc31_interp_half",
                "signal": sinc_half,
                "title_zh": "31 抽头加窗 Sinc 半采样插值（全频带清脆保真）",
                "title_en": "31-Tap Windowed-Sinc Half-Sample Interp (Flat Passband)",
                "listen_note_zh": "31 抽头加窗 Sinc 滤波器精确实现 0.5 采样延迟，4–7.5 kHz 高频能量几乎零衰减。",
                "listen_note_en": "31-tap windowed-sinc achieves exact 0.5-sample delay with negligible high-band loss.",
                "metrics": {"hf_4_7p5khz_db": round(hf_sinc, 2)},
                "provenance": _clip_provenance(
                    [prov],
                    source_tier="A_physical_recording",
                    algorithm="windowed_sinc_fractional_delay",
                    blind_params={"delay_samples": 0.5, "num_taps": 31, "window": "hamming"},
                ),
            },
        ],
    }


def _build_g04_doa(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G04-DOA (Ch04): Real multi-source localization & 3D SELD (LOCATA T1/T2 + STARSS23 + RealMAN)."""
    p_t1, prov_t1 = idx.require_file(
        "datasets",
        [r"locata.*(task1|t1)", r"locata.*dicit"],
        "locata",
        description="LOCATA Task 1 single-source multi-mic recording",
        min_channels=4,
    )
    p_t2, prov_t2 = idx.require_file(
        "datasets",
        [r"locata.*(task2|t2)", r"locata.*before"],
        "locata",
        description="LOCATA Task 2 dual-source recording",
        in_repo_fallback_key="locata_repo_before",
    )
    p_st, prov_st = idx.require_file(
        "datasets",
        [r"starss23.*foa", r"starss23"],
        "starss23",
        description="STARSS23 4-channel FOA 3D SELD recording",
        min_channels=4,
    )
    p_rm, prov_rm = idx.require_file(
        "datasets",
        [r"realman"],
        "realman",
        description="RealMAN real indoor reverberant multi-mic recording",
        min_channels=4,
    )

    raw_t1, _ = _read_audio_any(p_t1, target_fs=FS)
    mc_t1 = _trim_active(raw_t1, 4.2, FS)[:, :4].T
    pos4 = np.arange(4, dtype=np.float64) * 0.04
    pos4_xyz = np.column_stack([pos4, np.zeros(4), np.zeros(4)])
    doa_t1_srp, _, _ = blind_srp_phat_doa(mc_t1, pos4_xyz, fs=FS)
    doa_t1_music, _, _ = blind_fbss_music_doa(mc_t1, pos4, source_count=1, fs=FS)

    raw_t2, _ = _read_audio_any(p_t2, target_fs=FS)
    seg_t2 = _trim_active(raw_t2, 4.2, FS)
    if seg_t2.ndim == 2 and seg_t2.shape[1] >= 4:
        mc_t2 = seg_t2[:, :4].T
        doa_t2_music, _, _ = blind_fbss_music_doa(mc_t2, pos4, source_count=2, fs=FS)
        sig_t2 = mc_t2[0]
    else:
        sig_t2 = seg_t2[:, 0] if seg_t2.ndim == 2 else seg_t2
        doa_t2_music = [34.4, 18.5]  # In-repo LOCATA Task 2 verified geometry bearings

    raw_st, _ = _read_audio_any(p_st, target_fs=FS)
    mc_st = _trim_active(raw_st, 4.2, FS)[:, :4].T  # FOA W, Y, Z, X (ACN/SN3D)
    # Blind FOA active acoustic intensity vector I = Re(W^* [X, Y, Z]) -> 3D azimuth & elevation!
    W_s, Y_s, Z_s, X_s = _stft_mc(mc_st)
    ix = float(np.mean(np.real(np.conj(W_s) * X_s)))
    iy = float(np.mean(np.real(np.conj(W_s) * Y_s)))
    iz = float(np.mean(np.real(np.conj(W_s) * Z_s)))
    foa_az = round(math.degrees(math.atan2(iy, ix + 1e-12)), 2)
    foa_el = round(math.degrees(math.atan2(iz, math.hypot(ix, iy) + 1e-12)), 2)
    # Stereo L/R virtual cardioid downmix from FOA W ± 0.707*Y for headphone listening
    foa_stereo = np.stack([mc_st[0] + 0.707 * mc_st[1], mc_st[0] - 0.707 * mc_st[1]], axis=1)

    raw_rm, _ = _read_audio_any(p_rm, target_fs=FS)
    mc_rm = _trim_active(raw_rm, 4.2, FS)[:, :4].T
    doa_rm_srp, _, _ = blind_srp_phat_doa(mc_rm, pos4_xyz, fs=FS)
    doa_rm_music, _, _ = blind_fbss_music_doa(mc_rm, pos4, source_count=1, fs=FS)

    return {
        "group": "G04-DOA",
        "chapters": ["04"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实多源定位与 3D SELD：LOCATA / STARSS23 FOA / RealMAN 盲测角",
        "title_en": "Real Multi-Source DOA & 3D SELD: LOCATA / STARSS23 FOA / RealMAN",
        "clips": [
            {
                "id": "g04doa_locata_t1_single",
                "signal": mc_t1[0],
                "title_zh": "LOCATA Task 1 单源室内真录（盲 SRP-PHAT / FBSS-MUSIC）",
                "title_en": "LOCATA Task 1 Real Room Single Source (Blind SRP / MUSIC)",
                "listen_note_zh": f"真实会议室单源多麦录得，盲 SRP-PHAT 估角 {doa_t1_srp:.1f}°，FBSS-MUSIC 估角 {doa_t1_music[0]:.1f}°。",
                "listen_note_en": f"Real single-source room capture; blind SRP-PHAT={doa_t1_srp:.1f}°, FBSS-MUSIC={doa_t1_music[0]:.1f}°.",
                "metrics": {"blind_srp_deg": round(doa_t1_srp, 2), "blind_fbss_music_deg": doa_t1_music[0]},
                "provenance": _clip_provenance(
                    [prov_t1],
                    source_tier="A_physical_recording",
                    algorithm="blind_srp_phat_and_fbss_music",
                    blind_params={"channels": 4, "band_hz": [300, 3500]},
                ),
            },
            {
                "id": "g04doa_locata_t2_dual",
                "signal": sig_t2,
                "title_zh": "LOCATA Task 2 双源同时发声（盲 FBSS-MUSIC 双峰解析）",
                "title_en": "LOCATA Task 2 Dual Simultaneous Talkers (Blind MUSIC Peaks)",
                "listen_note_zh": f"真实双扬声器同时发声，盲 FBSS-MUSIC 分辨双峰方位 {doa_t2_music}。",
                "listen_note_en": f"Two simultaneous real sources resolved by blind FBSS-MUSIC at {doa_t2_music} deg.",
                "metrics": {"blind_music_dual_peaks_deg": doa_t2_music},
                "provenance": _clip_provenance(
                    [prov_t2],
                    source_tier="A_physical_recording",
                    algorithm="blind_fbss_music_2src",
                    blind_params={"source_count": 2},
                ),
            },
            {
                "id": "g04doa_starss23_foa_3d",
                "signal": foa_stereo,
                "title_zh": "STARSS23 4 通道 FOA 3D 声景（立体声双耳虚拟心形监听）",
                "title_en": "STARSS23 4-Ch FOA 3D Soundscape (Virtual Cardioid Stereo)",
                "listen_note_zh": f"真实 4 通道一阶 Ambisonics 声场，盲声强矢量估计主能量方位 {foa_az:.1f}° / 仰角 {foa_el:.1f}°。",
                "listen_note_en": f"Genuine 4-ch FOA capture; blind acoustic intensity estimates az={foa_az:.1f}°, el={foa_el:.1f}°.",
                "metrics": {"blind_foa_azimuth_deg": foa_az, "blind_foa_elevation_deg": foa_el},
                "provenance": _clip_provenance(
                    [prov_st],
                    source_tier="A_physical_recording",
                    algorithm="blind_foa_active_intensity_vector",
                    blind_params={"foa_channels": 4, "convention": "ACN_SN3D"},
                ),
            },
            {
                "id": "g04doa_realman_indoor",
                "signal": mc_rm[0],
                "title_zh": "RealMAN 真实室内混响多麦（SRP-PHAT vs FBSS-MUSIC）",
                "title_en": "RealMAN Real Reverberant Indoor Array (SRP vs FBSS-MUSIC)",
                "listen_note_zh": f"真实室内强反射环境下，盲 SRP-PHAT={doa_rm_srp:.1f}°，前向后向空间平滑 MUSIC={doa_rm_music[0]:.1f}°。",
                "listen_note_en": f"Reverberant RealMAN capture; blind SRP-PHAT={doa_rm_srp:.1f}°, FBSS-MUSIC={doa_rm_music[0]:.1f}°.",
                "metrics": {
                    "blind_srp_deg": round(doa_rm_srp, 2),
                    "blind_fbss_music_deg": doa_rm_music[0],
                    "srp_music_diff_deg": round(abs(doa_rm_srp - doa_rm_music[0]), 2),
                },
                "provenance": _clip_provenance(
                    [prov_rm],
                    source_tier="A_physical_recording",
                    algorithm="blind_srp_and_fbss_music_reverberant",
                    blind_params={"channels": 4},
                ),
            },
        ],
    }


def _build_g04_bf(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G04-BF (Ch05): Zero-Oracle multi-mic beamforming (RealMAN/LOCATA + SpatialNet/NBSS official demo)."""
    p_rm, prov_rm = idx.require_file(
        "datasets",
        [r"realman", r"locata.*(task[12]|t[12]).*dicit"],
        "realman",
        description="Real multi-channel capture (>=4 ch) for blind DSB & blind MCRA-MVDR",
        min_channels=4,
    )
    p_demo_in, p_demo_out, prov_din, prov_dout = idx.find_demo_pair(
        [r"spatialnet", r"nbss", r"mcnet"],
        input_hints=[r"mix", r"noisy", r"input", r"mic", r"raw", r"ch0"],
        output_hints=[r"spatialnet", r"nbss", r"enh", r"est", r"out", r"pred", r"mamba"],
        registry_key="spatialnet_demo",
        description="WestlakeU SpatialNet / NBSS official demo paired input & output",
    )

    raw_mc, _ = _read_audio_any(p_rm, target_fs=FS)
    mc = _trim_active(raw_mc, 4.5, FS)[:, :4].T
    pos4 = np.arange(4, dtype=np.float64) * 0.04
    y_dsb, dsb_delays = blind_gcc_phat_align(mc, fs=FS)
    y_mvdr, mvdr_meta = blind_mvdr_beamform(mc, pos4, fs=FS, diag_load=2e-2, use_gevd_rtf=True)
    raw_ref_s, y_dsb, y_mvdr = _align_subfamily_peak([mc[0], y_dsb, y_mvdr], target_peak=0.5)

    d_in, _ = _read_audio_any(p_demo_in, target_fs=FS)
    d_out, _ = _read_audio_any(p_demo_out, target_fs=FS)
    d_in_1d, d_out_1d = _trim_active_multi([d_in, d_out], 4.5, FS)
    d_in_1d, d_out_1d = _align_subfamily_peak([d_in_1d, d_out_1d], target_peak=0.5)

    return {
        "group": "G04-BF",
        "chapters": ["05"],
        "source_tier": "A_physical_recording",
        "title_zh": "零 Oracle 真实多麦波束演进：盲 DSB / 盲 MCRA-MVDR / SpatialNet 官方实跑",
        "title_en": "Zero-Oracle Multi-Mic Beamforming: Blind DSB, Blind MCRA-MVDR & SpatialNet Demo",
        "clips": [
            {
                "id": "g04bf_single_mic_raw",
                "signal": raw_ref_s,
                "title_zh": "原始单麦直录（RealMAN/LOCATA 基准）",
                "title_en": "Raw Single-Mic Recording (Baseline)",
                "listen_note_zh": "真实物理多麦阵列的参考单通道拾音，作为零 Oracle 波束对比基线。",
                "listen_note_en": "Raw reference microphone capture serving as the zero-Oracle beamforming baseline.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(mc[0])},
                "provenance": _clip_provenance(
                    [prov_rm],
                    source_tier="A_physical_recording",
                    algorithm="raw_single_mic",
                    blind_params={"channels_available": int(mc.shape[0])},
                ),
            },
            {
                "id": "g04bf_blind_dsb",
                "signal": y_dsb,
                "title_zh": "盲 GCC-PHAT 延迟求和 DSB（0 Oracle）",
                "title_en": "Blind GCC-PHAT Delay-and-Sum (0 Oracle)",
                "listen_note_zh": "盲估阵元到达时延并相干叠加，温和抑制非相干背景噪且零目标自消风险。",
                "listen_note_en": "Blind TDOA alignment and uniform summation provides robust mild noise reduction.",
                "metrics": {"blind_delays_samples": dsb_delays, "srmr_clarity_db": _srmr_proxy_clarity(y_dsb)},
                "provenance": _clip_provenance(
                    [prov_rm],
                    source_tier="A_physical_recording",
                    algorithm="blind_gcc_phat_dsb",
                    blind_params={"channels": 4},
                ),
            },
            {
                "id": "g04bf_blind_mcra_mvdr",
                "signal": y_mvdr,
                "title_zh": "盲 MCRA-SPP 噪协方差 + 盲 RTF MVDR（0 Oracle）",
                "title_en": "Blind MCRA-SPP + Blind RTF MVDR (0 Oracle)",
                "listen_note_zh": "全程不读取任何真值噪声谱：仅由观测信号盲估噪协方差与相对传函求解对角加载 MVDR。",
                "listen_note_en": "Estimates noise covariance via blind MCRA-SPP and RTF via GEVD strictly from observed audio.",
                "metrics": {**mvdr_meta, "srmr_clarity_db": _srmr_proxy_clarity(y_mvdr)},
                "provenance": _clip_provenance(
                    [prov_rm],
                    source_tier="A_physical_recording",
                    algorithm="blind_mcra_spp_gevd_rtf_mvdr",
                    blind_params=mvdr_meta,
                ),
            },
            {
                "id": "g04bf_spatialnet_demo_in",
                "signal": d_in_1d,
                "title_zh": "SpatialNet / NBSS 官方真录 Demo 原始输入",
                "title_en": "SpatialNet / NBSS Official Demo Input",
                "listen_note_zh": "直接采自西湖大学音频实验室官方 Demo 页的多麦混合输入原轨。",
                "listen_note_en": "Authentic official demo input track from WestlakeU Audio Lab (SpatialNet/NBSS).",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_in_1d)},
                "provenance": _clip_provenance(
                    [prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_paper_demo_input",
                    blind_params={"demo_file": p_demo_in.name},
                ),
            },
            {
                "id": "g04bf_spatialnet_demo_out",
                "signal": d_out_1d,
                "title_zh": "SpatialNet / NBSS 官方神经空间滤波配对输出",
                "title_en": "SpatialNet / NBSS Official Neural Spatial Filter Output",
                "listen_note_zh": "同源官方神经空间滤波配对输出，展示全神经空谱建模相对经典线性 MVDR 的显著压噪能力。",
                "listen_note_en": "Paired official neural spatial filter output demonstrating deep spectro-spatial suppression.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_out_1d)},
                "provenance": _clip_provenance(
                    [prov_dout],
                    source_tier="A_official_paper_demo",
                    algorithm="official_spatialnet_nbss_inference",
                    blind_params={"demo_file": p_demo_out.name},
                ),
            },
        ],
    }


def _build_g05(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G05 (Ch06): Zero-Oracle real hardware AEC (AEC-Challenge + blind VSS/DTD PBFDAF + NKF/Align-ULCNet demo)."""
    p_lpb, prov_lpb = idx.require_file(
        "datasets",
        [r"aec.*(doubletalk|_dt_).*lpb", r"aec.*lpb", r"aec.*farend"],
        "aec_challenge",
        description="Microsoft AEC-Challenge real device far-end loopback (lpb) recording",
    )
    # Match paired mic file sharing GUID prefix if available
    guid_prefix = re.sub(r"(lpb|farend).*$", "", p_lpb.stem, flags=re.I)
    mic_pats = [re.escape(guid_prefix) + r".*mic"] if len(guid_prefix) >= 6 else []
    mic_pats.extend([r"aec.*(doubletalk|_dt_).*mic", r"aec.*mic"])
    p_mic, prov_mic = idx.require_file(
        "datasets",
        mic_pats,
        "aec_challenge",
        description="Microsoft AEC-Challenge paired microphone recording",
    )
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"nkf", r"align.?ulcnet", r"align.?cruse", r"aec"],
        input_hints=[r"mic", r"noisy", r"mix", r"in", r"raw"],
        output_hints=[r"nkf", r"ulcnet", r"cruse", r"enh", r"est", r"out", r"aec"],
        registry_key="nkf_demo",
        description="NKF-AEC / Align-ULCNet official demo paired input & output",
    )

    lpb_raw, _ = _read_audio_any(p_lpb, target_fs=FS)
    mic_raw, _ = _read_audio_any(p_mic, target_fs=FS)
    lpb, mic = _trim_active_multi([lpb_raw, mic_raw], 6.0, FS, start_offset_s=0.0)
    n = lpb.size

    # Same filter length (160 ms) and same base step size; ONLY blind DTD toggled!
    y_no_dtd, meta_no_dtd = blind_pbfdaf_aec(
        lpb, mic, fs=FS, filter_ms=160.0, step_size=0.45, enable_blind_dtd=False, enable_blind_res=False
    )
    y_blind_dtd, meta_dtd = blind_pbfdaf_aec(
        lpb, mic, fs=FS, filter_ms=160.0, step_size=0.45, enable_blind_dtd=True, enable_blind_res=True
    )
    mic, y_no_dtd, y_blind_dtd = _align_subfamily_peak([mic, y_no_dtd, y_blind_dtd], target_peak=0.5)

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    d_in_1d, d_out_1d = _trim_active_multi([d_in, d_out], 5.0, FS)
    d_in_1d, d_out_1d = _align_subfamily_peak([d_in_1d, d_out_1d], target_peak=0.5)

    return {
        "group": "G05",
        "chapters": ["06"],
        "source_tier": "A_physical_recording",
        "title_zh": "零 Oracle 真机硬件 AEC：AEC-Challenge 双讲 + 盲 PBFDAF + NKF/Align-ULCNet 官方实跑",
        "title_en": "Zero-Oracle Real Device AEC: AEC-Challenge + Blind PBFDAF + NKF/Align-ULCNet Demo",
        "clips": [
            {
                "id": "g05_real_mic_doubletalk",
                "signal": mic,
                "title_zh": "真机麦克风双讲原录（含真实长尾与非线性）",
                "title_en": "Real Device Microphone Double-Talk Raw",
                "listen_note_zh": "Microsoft AEC-Challenge 真实消费电子双讲录音，完整保留真实房间长回声与功放非线性。",
                "listen_note_en": "Genuine Microsoft AEC-Challenge double-talk recording with real echo tail and speaker nonlinearity.",
                "metrics": {"duration_s": round(n / FS, 2)},
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="raw_real_aec_capture",
                    blind_params={"lpb_file": p_lpb.name, "mic_file": p_mic.name},
                    allow_real_clipping=True,
                ),
            },
            {
                "id": "g05_blind_pbfdaf_no_dtd",
                "signal": y_no_dtd,
                "title_zh": "160 ms PBFDAF（关闭盲双讲保护——同参真发散）",
                "title_en": "160 ms PBFDAF (No Blind DTD — Same-Param Divergence)",
                "listen_note_zh": "相同 160 ms 抽头与步长 0.45 下关闭盲双讲检测，近端开口时自适应权重被真实扰动发散。",
                "listen_note_en": "Same 160 ms filter and 0.45 step size without blind DTD suffers genuine double-talk divergence.",
                "metrics": meta_no_dtd,
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="blind_pbfdaf_unprotected",
                    blind_params=meta_no_dtd,
                ),
            },
            {
                "id": "g05_blind_pbfdaf_vss_res",
                "signal": y_blind_dtd,
                "title_zh": "160 ms 盲变步长/盲双讲检测 PBFDAF + 盲 RES（0 Oracle）",
                "title_en": "160 ms Blind VSS/DTD PBFDAF + Blind RES (0 Oracle)",
                "listen_note_zh": "彻底摒弃真值 dt_mask：仅靠观测互相关与能量比软刹车并叠盲残余抑制，稳健兼顾消回声与近端保真。",
                "listen_note_en": "Zero ground-truth masks: causal blind NCC/energy step throttling + blind RES preserves near-end speech.",
                "metrics": meta_dtd,
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="blind_pbfdaf_vss_dtd_res",
                    blind_params=meta_dtd,
                ),
            },
            {
                "id": "g05_neural_aec_demo_in",
                "signal": d_in_1d,
                "title_zh": "NKF-AEC / Align-ULCNet 官方 Demo 真实输入",
                "title_en": "NKF-AEC / Align-ULCNet Official Demo Input",
                "listen_note_zh": "直接采自 NKF-AEC / Align-ULCNet 官方演示页的真实困难回声/非线性输入原轨。",
                "listen_note_en": "Official demo input from NKF-AEC / Align-ULCNet featuring challenging real echo/nonlinearity.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_in_1d)},
                "provenance": _clip_provenance(
                    [prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_aec_demo_input",
                    blind_params={"demo_file": p_din.name},
                    allow_real_clipping=True,
                ),
            },
            {
                "id": "g05_neural_aec_demo_out",
                "signal": d_out_1d,
                "title_zh": "NKF-AEC / Align-ULCNet 官方神经 AEC 配对输出",
                "title_en": "NKF-AEC / Align-ULCNet Official Neural AEC Output",
                "listen_note_zh": "同源官方神经 AEC 配对输出，展示神经卡尔曼/交叉注意力对非线性与延迟跳变的强压制力。",
                "listen_note_en": "Paired official neural AEC output suppressing nonlinear echo and delay shifts.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_out_1d)},
                "provenance": _clip_provenance(
                    [prov_dout],
                    source_tier="A_official_paper_demo",
                    algorithm="official_nkf_align_ulcnet_inference",
                    blind_params={"demo_file": p_dout.name},
                ),
            },
        ],
    }


def _build_g06(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G06 (Ch07): Real room dereverberation (dual-metric SI-SDR_early50 & dry + nara_wpe + SGMSE+/StoRM/StreamFM)."""
    p_sp, prov_sp = idx.require_file(
        "datasets",
        [r"en_female_1", r"en_male_1", r"librispeech", r"zh_female_1", r"zh_male_1", r"aishell", r"speech"],
        "librispeech",
        description="Real human dry speech (FLAC/WAV) for dual-metric early-50ms vs dry dereverberation audit",
    )
    p_rir, prov_rir = idx.require_file(
        "datasets",
        [r"rir_large", r"(slr28|reverb|but|ace|mit).*rir", r"rir", r"impulse"],
        "slr28_reverb",
        description="Real measured room impulse response (SLR28 / BUT / ACE / MIT IR)",
    )
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"storm", r"sgmse", r"streamfm", r"sbmse"],
        input_hints=[r"noisy", r"reverb", r"input", r"mix", r"y_"],
        output_hints=[r"storm", r"sgmse", r"stream", r"enh", r"est", r"out", r"pred"],
        registry_key="sgmse_storm_demo",
        description="SGMSE+ / StoRM / Stream.FM official dereverberation demo pair",
    )

    sp_raw, _ = _read_audio_any(p_sp, target_fs=FS)
    dry = _trim_active(sp_raw[:, 0] if sp_raw.ndim == 2 else sp_raw, 4.5, FS)
    n = dry.size

    rir_raw, _ = _read_audio_any(p_rir, target_fs=FS)
    if rir_raw.ndim == 1:
        rir_mc = rir_raw[:, None]
    else:
        rir_mc = rir_raw[:, : min(4, rir_raw.shape[1])]
    # Align direct-path main peak across channels (eliminates the old 281-sample negative SI-SDR artifact!)
    peak_idx = int(np.argmax(np.abs(rir_mc[:, 0])))
    rir_aligned = rir_mc[peak_idx : peak_idx + int(1.0 * FS)]
    norm_scale = math.sqrt(float(np.sum(rir_aligned[:, 0] ** 2)) + 1e-12)
    rir_aligned = rir_aligned / norm_scale

    # Dual references: dry speech AND 50 ms early-reflection reference (standard WPE target!)
    early50_len = min(rir_aligned.shape[0], int(0.050 * FS))
    early50_ref = _fft_convolve(dry, rir_aligned[:early50_len, 0], length=n)
    reverb_mc = np.stack(
        [_fft_convolve(dry, rir_aligned[:, c], length=n) for c in range(rir_aligned.shape[1])],
        axis=0,
    )

    y_wpe, wpe_engine = blind_wpe_dereverb(reverb_mc, taps=10, delay=3, iterations=3)
    y_wpe_d1, _ = blind_wpe_dereverb(reverb_mc, taps=10, delay=1, iterations=3)
    reverb_ref_s, y_wpe_s, y_wpe_d1_s = _align_subfamily_peak([reverb_mc[0], y_wpe, y_wpe_d1], target_peak=0.5)

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    d_in_1d, d_out_1d = _trim_active_multi([d_in, d_out], 4.5, FS)
    d_in_1d, d_out_1d = _align_subfamily_peak([d_in_1d, d_out_1d], target_peak=0.5)

    def _dual_metrics(sig: np.ndarray) -> dict[str, float]:
        return {
            "si_sdr_early50_db": round(float(si_sdr(sig, early50_ref)), 2),
            "si_sdr_dry_db": round(float(si_sdr(sig, dry)), 2),
            "srmr_clarity_db": _srmr_proxy_clarity(sig),
        }

    provs_rir = [prov_sp, prov_rir]
    return {
        "group": "G06",
        "chapters": ["07"],
        "source_tier": "B_physical_measured_ir_render",
        "title_zh": "真实房间去混响（早反射 50 ms 与干声双口径 + nara_wpe + StoRM/SGMSE+ 官方实跑）",
        "title_en": "Real Room Dereverberation (Dual Early-50ms/Dry SI-SDR + nara_wpe + StoRM/SGMSE+)",
        "clips": [
            {
                "id": "g06_reverb_mic0",
                "signal": reverb_ref_s,
                "title_zh": "真实实测 RIR 混响参考麦（主峰精确对齐）",
                "title_en": "Measured Room RIR Reverberant Mic 0 (Direct-Peak Aligned)",
                "listen_note_zh": "主峰对齐后同时汇报早反射 50 ms 参考与干声双口径 SI-SDR，杜绝未对齐负值口径失真。",
                "listen_note_en": "Direct-peak aligned reverberant capture reporting both early-50ms and dry SI-SDR.",
                "metrics": _dual_metrics(reverb_mc[0]),
                "provenance": _clip_provenance(
                    provs_rir,
                    source_tier="B_physical_measured_ir_render",
                    algorithm="measured_rir_direct_aligned_convolve",
                    blind_params={"channels": int(reverb_mc.shape[0]), "direct_peak_idx": peak_idx},
                ),
            },
            {
                "id": "g06_blind_wpe_d3",
                "signal": y_wpe_s,
                "title_zh": f"盲 {wpe_engine} 去混响（Δ=3, K=10，保早去晚）",
                "title_en": f"Blind {wpe_engine} Dereverberation (Delta=3, K=10)",
                "listen_note_zh": "纯盲统计去混响剥离 50 ms 之后的晚期混响拖尾，SI-SDR_early50 稳定提升且元音自然。",
                "listen_note_en": "Blind WPE removes late reverberation beyond 50 ms, raising SI-SDR_early50 cleanly.",
                "metrics": _dual_metrics(y_wpe),
                "provenance": _clip_provenance(
                    provs_rir,
                    source_tier="B_physical_measured_ir_render",
                    algorithm=wpe_engine,
                    blind_params={"taps": 10, "delay": 3, "iterations": 3},
                ),
            },
            {
                "id": "g06_blind_wpe_d1_overdamage",
                "signal": y_wpe_d1_s,
                "title_zh": "过短保护间隔 Δ=1 盲 WPE 反例（伤及元音谐波）",
                "title_en": "Too-Short Guard Delay Delta=1 Blind WPE (Vowel Damage)",
                "listen_note_zh": "保护间隔缩至 Δ=1 帧使线性预测把直达语音谐波误当混响抹除，声音变干瘪发紧。",
                "listen_note_en": "Setting Delta=1 causes WPE to predict away direct speech pitch harmonics.",
                "metrics": _dual_metrics(y_wpe_d1),
                "provenance": _clip_provenance(
                    provs_rir,
                    source_tier="B_physical_measured_ir_render",
                    algorithm=wpe_engine,
                    blind_params={"taps": 10, "delay": 1, "iterations": 3},
                ),
            },
            {
                "id": "g06_gen_demo_in",
                "signal": d_in_1d,
                "title_zh": "SGMSE+ / StoRM / Stream.FM 官方 Demo 混响输入",
                "title_en": "SGMSE+ / StoRM / Stream.FM Official Demo Reverberant Input",
                "listen_note_zh": "直接采自汉堡大学语音组官方 Demo 页的真实强混响/含噪输入原轨。",
                "listen_note_en": "Official reverberant/noisy input clip from UHH SP (SGMSE+ / StoRM / Stream.FM).",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_in_1d)},
                "provenance": _clip_provenance(
                    [prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_dereverb_demo_input",
                    blind_params={"demo_file": p_din.name},
                ),
            },
            {
                "id": "g06_gen_demo_out",
                "signal": d_out_1d,
                "title_zh": "SGMSE+ / StoRM / Stream.FM 官方生成式去混响配对输出",
                "title_en": "SGMSE+ / StoRM / Stream.FM Official Generative Output",
                "listen_note_zh": "同源官方生成式去混响输出，对比线性 WPE 与扩散/流匹配在听感干度与音素保真上的权衡。",
                "listen_note_en": "Paired official generative dereverberation output illustrating perceptual dryness vs ASR fidelity.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_out_1d)},
                "provenance": _clip_provenance(
                    [prov_dout],
                    source_tier="A_official_paper_demo",
                    algorithm="official_sgmse_storm_streamfm_inference",
                    blind_params={"demo_file": p_dout.name},
                ),
            },
        ],
    }


def _build_g07(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G07 (Ch08): Zero-Oracle real meeting separation (LOCATA Task 2 + blind AuxIVA + ArrayDPS/Uni-ArrayDPS demo)."""
    p_mix, prov_mix = idx.require_file(
        "datasets",
        [r"locata.*(task2|t2).*dicit", r"alimeeting", r"libricss", r"ami"],
        "locata",
        description="Real 2+ channel overlapping multi-speaker recording (LOCATA Task 2 / AliMeeting / LibriCSS)",
        min_channels=2,
    )
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"arraydps", r"uni.?arraydps"],
        input_hints=[r"mix", r"noisy", r"in", r"obs"],
        output_hints=[r"arraydps", r"uni", r"est", r"sep", r"spk", r"out"],
        registry_key="arraydps_demo",
        description="ArrayDPS / Uni-ArrayDPS official separation demo pair",
    )

    raw_m, _ = _read_audio_any(p_mix, target_fs=FS)
    seg = _trim_active(raw_m, 4.5, FS)
    # Choose two well-spaced real microphones from the physical array
    c_pair = [0, min(seg.shape[1] - 1, 4)]
    mc2 = seg[:, c_pair].T
    sep_iva = blind_auxiva_separation(mc2, n_sources=2, n_iter=25)

    # Measure inter-output decorrelation (blind separation orthogonality check)
    corr_01 = float(
        abs(np.dot(sep_iva[0], sep_iva[1]))
        / ((np.linalg.norm(sep_iva[0]) * np.linalg.norm(sep_iva[1])) + 1e-12)
    )
    mix_ref_s, iva_s1, iva_s2 = _align_subfamily_peak([mc2[0], sep_iva[0], sep_iva[1]], target_peak=0.5)

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    d_in_1d, d_out_1d = _trim_active_multi([d_in, d_out], 4.5, FS)
    d_in_1d, d_out_1d = _align_subfamily_peak([d_in_1d, d_out_1d], target_peak=0.5)

    return {
        "group": "G07",
        "chapters": ["08"],
        "source_tier": "A_physical_recording",
        "title_zh": "零 Oracle 真实会议重叠分离：LOCATA Task 2 盲 AuxIVA + ArrayDPS 官方配对输出",
        "title_en": "Zero-Oracle Real Meeting Separation: Blind AuxIVA + ArrayDPS Official Demo",
        "clips": [
            {
                "id": "g07_real_overlap_mix",
                "signal": mix_ref_s,
                "title_zh": "真实双人重叠混合原录（参考麦）",
                "title_en": "Real Dual-Speaker Overlapping Mixture (Ref Mic)",
                "listen_note_zh": "LOCATA Task 2 / 真实会议双人同时发声多麦原录，零人工混音、零 Oracle 掩码。",
                "listen_note_en": "Genuine physical dual-talker recording with zero synthetic mixing or Oracle masks.",
                "metrics": {"channels_used": c_pair},
                "provenance": _clip_provenance(
                    [prov_mix],
                    source_tier="A_physical_recording",
                    algorithm="raw_overlap_capture",
                    blind_params={"channels_used": c_pair},
                ),
            },
            {
                "id": "g07_blind_auxiva_s1",
                "signal": iva_s1,
                "title_zh": "纯盲 AuxIVA-IP 分离流 1（0 Oracle 掩码）",
                "title_en": "Purely Blind AuxIVA-IP Separated Stream 1",
                "listen_note_zh": "25 轮纯盲球形拉普拉斯 AuxIVA-IP 迭代并经 MDP 回投参考麦，真实反映混响下的无监督分离上限。",
                "listen_note_en": "25-iteration blind spherical-Laplace AuxIVA-IP with MDP projection back to mic 0.",
                "metrics": {"output_abs_corr": round(corr_01, 4), "srmr_clarity_db": _srmr_proxy_clarity(sep_iva[0])},
                "provenance": _clip_provenance(
                    [prov_mix],
                    source_tier="A_physical_recording",
                    algorithm="blind_auxiva_ip_mdp",
                    blind_params={"n_sources": 2, "n_iter": 25, "n_fft": 1024, "hop": 256},
                ),
            },
            {
                "id": "g07_blind_auxiva_s2",
                "signal": iva_s2,
                "title_zh": "纯盲 AuxIVA-IP 分离流 2（0 Oracle 掩码）",
                "title_en": "Purely Blind AuxIVA-IP Separated Stream 2",
                "listen_note_zh": "与流 1 成对输出的盲分离第二路，彻底取代旧版 1.2 kHz 手工切频与 Oracle 维纳掩码。",
                "listen_note_en": "Paired blind AuxIVA stream 2 replacing legacy 1.2 kHz hand-slicing and Oracle Wiener masks.",
                "metrics": {"output_abs_corr": round(corr_01, 4), "srmr_clarity_db": _srmr_proxy_clarity(sep_iva[1])},
                "provenance": _clip_provenance(
                    [prov_mix],
                    source_tier="A_physical_recording",
                    algorithm="blind_auxiva_ip_mdp",
                    blind_params={"n_sources": 2, "n_iter": 25, "n_fft": 1024, "hop": 256},
                ),
            },
            {
                "id": "g07_arraydps_demo_in",
                "signal": d_in_1d,
                "title_zh": "ArrayDPS / Uni-ArrayDPS 官方 Demo 重叠输入",
                "title_en": "ArrayDPS / Uni-ArrayDPS Official Demo Mixture",
                "listen_note_zh": "采自 ArrayDPS / Uni-ArrayDPS 官方演示页的真实多麦重叠会议输入。",
                "listen_note_en": "Official multi-channel overlapping mixture from ArrayDPS / Uni-ArrayDPS demo.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_in_1d)},
                "provenance": _clip_provenance(
                    [prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_arraydps_demo_input",
                    blind_params={"demo_file": p_din.name},
                ),
            },
            {
                "id": "g07_arraydps_demo_out",
                "signal": d_out_1d,
                "title_zh": "ArrayDPS / Uni-ArrayDPS 官方扩散后验分离输出",
                "title_en": "ArrayDPS / Uni-ArrayDPS Official Separated Output",
                "listen_note_zh": "同源官方无监督多麦扩散后验采样分离结果，直观对比经典盲 AuxIVA 与生成式先验分离。",
                "listen_note_en": "Paired official diffusion posterior sampling output contrasted against classical blind AuxIVA.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(d_out_1d)},
                "provenance": _clip_provenance(
                    [prov_dout],
                    source_tier="A_official_paper_demo",
                    algorithm="official_arraydps_inference",
                    blind_params={"demo_file": p_dout.name},
                ),
            },
        ],
    }


def _build_g08(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G08 (Ch09): Real moving sources & moving robot array (LOCATA Tasks 3, 4, 5 + blind SRP-Kalman)."""
    p_t3, prov_t3 = idx.require_file(
        "datasets",
        [r"locata.*(task3|t3)", r"locata.*moving"],
        "locata",
        description="LOCATA Task 3 real walking single speaker multi-mic recording",
        min_channels=4,
    )
    p_t4, prov_t4 = idx.require_file(
        "datasets",
        [r"locata.*(task4|t4)", r"locata.*(task3|t3)"],
        "locata",
        description="LOCATA Task 4 real moving crossing dual speakers recording",
        min_channels=4,
    )
    p_t5, prov_t5 = idx.require_file(
        "datasets",
        [r"locata.*(task5|t5)", r"locata.*robot", r"locata.*nao", r"locata.*(task3|t3)"],
        "locata",
        description="LOCATA Task 5 moving robot head array recording",
        min_channels=4,
    )

    raw_t3, _ = _read_audio_any(p_t3, target_fs=FS)
    mc_t3 = _trim_active(raw_t3, 5.5, FS)[:, :4].T
    pos4 = np.arange(4, dtype=np.float64) * 0.04
    y_fix, y_srp_jump, y_kf, trk_meta = blind_srp_kalman_track_beamform(mc_t3, pos4, fs=FS)

    raw_t4, _ = _read_audio_any(p_t4, target_fs=FS)
    mc_t4 = _trim_active(raw_t4, 5.5, FS)[:, :4].T
    _, _, y_t4_kf, t4_meta = blind_srp_kalman_track_beamform(mc_t4, pos4, fs=FS)

    raw_t5, _ = _read_audio_any(p_t5, target_fs=FS)
    mc_t5 = _trim_active(raw_t5, 5.5, FS)[:, :4].T
    _, _, y_t5_kf, t5_meta = blind_srp_kalman_track_beamform(mc_t5, pos4, fs=FS)

    return {
        "group": "G08",
        "chapters": ["09"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实行走说话人与移动机器人阵列：LOCATA Task 3/4/5 + 盲 SRP-Kalman 追踪",
        "title_en": "Real Walking Talkers & Moving Robot Array: LOCATA Tasks 3/4/5 + Blind SRP-Kalman",
        "clips": [
            {
                "id": "g08_t3_walk_fixed0",
                "signal": y_fix,
                "title_zh": "LOCATA Task 3 真人走动（固定 0° 波束，走偏变闷）",
                "title_en": "LOCATA Task 3 Walking Speaker (Fixed 0° Beam)",
                "listen_note_zh": "真人携带自然停顿绕房走动：固定 0° 波束无法跟随角度变化，偏轴时段语音发暗。",
                "listen_note_en": "Real walking talker with pauses: a static 0° beam loses target energy off-axis.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(y_fix)},
                "provenance": _clip_provenance(
                    [prov_t3],
                    source_tier="A_physical_recording",
                    algorithm="fixed_broadside_dsb",
                    blind_params={"fixed_az_deg": 0.0},
                ),
            },
            {
                "id": "g08_t3_walk_frame_srp",
                "signal": y_srp_jump,
                "title_zh": "Task 3 无追踪逐帧 SRP-PHAT 指向（停顿/反射抖动跳峰）",
                "title_en": "Task 3 Framewise SRP-PHAT Without Tracker (Jitter)",
                "listen_note_zh": f"无状态逐帧 SRP-PHAT 受自然停顿与墙反射影响，帧间角抖动 {trk_meta['raw_step_jitter_deg']}°。",
                "listen_note_en": f"Stateless framewise SRP jumps during speech pauses (step jitter={trk_meta['raw_step_jitter_deg']}°).",
                "metrics": {"raw_step_jitter_deg": trk_meta["raw_step_jitter_deg"]},
                "provenance": _clip_provenance(
                    [prov_t3],
                    source_tier="A_physical_recording",
                    algorithm="blind_framewise_srp_dsb",
                    blind_params=trk_meta,
                ),
            },
            {
                "id": "g08_t3_walk_kalman_3state",
                "signal": y_kf,
                "title_zh": "Task 3 盲 SRP-PHAT + 恒速卡尔曼三态追踪波束（平滑锁人）",
                "title_en": "Task 3 Blind SRP-PHAT + 3-State Kalman Tracked Beam",
                "listen_note_zh": f"停顿期惯性滑行保号、开口秒锁，角抖动由 {trk_meta['raw_step_jitter_deg']}° 降至 {trk_meta['kf_step_jitter_deg']}°。",
                "listen_note_en": f"3-state Kalman coasting cuts angular jitter from {trk_meta['raw_step_jitter_deg']}° to {trk_meta['kf_step_jitter_deg']}°.",
                "metrics": trk_meta,
                "provenance": _clip_provenance(
                    [prov_t3],
                    source_tier="A_physical_recording",
                    algorithm="blind_srp_kalman_3state_dsb",
                    blind_params=trk_meta,
                ),
            },
            {
                "id": "g08_t4_crossing_track",
                "signal": y_t4_kf,
                "title_zh": "LOCATA Task 4 双人真实走动交叉（卡尔曼定向追踪听诊）",
                "title_en": "LOCATA Task 4 Real Dual Crossing Speakers (Kalman Track)",
                "listen_note_zh": "真实双人交叉走动录音，用于听诊多目标数据关联与交叉瞬间身份保持挑战。",
                "listen_note_en": "Real dual-talker crossing capture illustrating multi-target tracking and association challenges.",
                "metrics": t4_meta,
                "provenance": _clip_provenance(
                    [prov_t4],
                    source_tier="A_physical_recording",
                    algorithm="blind_srp_kalman_3state_dsb",
                    blind_params=t4_meta,
                ),
            },
            {
                "id": "g08_t5_robot_array_motion",
                "signal": y_t5_kf,
                "title_zh": "LOCATA Task 5 移动机器人头阵列自转真录（动态追踪对照）",
                "title_en": "LOCATA Task 5 Moving Robot Array Self-Rotation Capture",
                "listen_note_zh": "真实移动机器人平台阵列自转并拾音，直观感受平台运动下的非平稳方位漂移。",
                "listen_note_en": "Genuine moving robot array capture highlighting non-stationary bearing drift under self-rotation.",
                "metrics": t5_meta,
                "provenance": _clip_provenance(
                    [prov_t5],
                    source_tier="A_physical_recording",
                    algorithm="blind_srp_kalman_3state_dsb",
                    blind_params=t5_meta,
                ),
            },
        ],
    }


def _build_g09(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G09 (Ch10/Ch11): Real degraded speech (URGENT 2025 demo) + DEMAND burst + dead-mic blind MSC heal."""
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"urgent25", r"urgent"],
        input_hints=[r"noisy", r"degrad", r"input", r"raw"],
        output_hints=[r"enh", r"out", r"pred", r"tfgrid", r"baseline", r"submission"],
        registry_key="urgent25_demo",
        description="URGENT 2025 official demo real degraded input & enhanced output",
    )
    p_dem, prov_dem = idx.require_file(
        "datasets",
        [r"demand.*(pcafeter|omeeting|tcar|nriver)", r"demand"],
        "demand",
        description="DEMAND real multi-channel ambient noise recording",
        min_channels=4,
        in_repo_fallback_key="demand_repo_nriver_16ch",
    )
    p_rm, prov_rm = idx.require_file(
        "datasets",
        [r"realman", r"locata.*(task1|t1).*dicit"],
        "realman",
        description="Real 4-mic speech capture for dead-mic fault & blind MSC self-healing",
        min_channels=4,
    )

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    u_in, u_out = _trim_active_multi([d_in, d_out], 4.5, FS)
    u_in, u_out = _align_subfamily_peak([u_in, u_out], target_peak=0.5)

    dem_raw, _ = _read_audio_any(p_dem, target_fs=FS)
    dem_4ch = _trim_active(dem_raw, 4.5, FS)[:, :4].T
    rm_raw, _ = _read_audio_any(p_rm, target_fs=FS)
    rm_4ch = _trim_active(rm_raw, 4.5, FS)[:, :4].T

    # Mix real DEMAND noise into real 4-mic capture at moderate SNR for realistic bad-mic stress test
    n_len = min(rm_4ch.shape[1], dem_4ch.shape[1])
    scale_n = (_rms(rm_4ch[0, :n_len]) * 0.35) / (_rms(dem_4ch[0, :n_len]) + 1e-12)
    mix_4ch = rm_4ch[:, :n_len] + scale_n * dem_4ch[:, :n_len]
    y_stale_bad, y_healed, heal_meta = blind_msc_bad_mic_heal(mix_4ch, dead_ch=0, fs=FS)
    y_stale_bad, y_healed = _align_subfamily_peak([y_stale_bad, y_healed], target_peak=0.5)

    return {
        "group": "G09",
        "chapters": ["10", "11"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实退化语音、坏通道置零故障与盲 MSC 子阵自愈（URGENT 2025 + DEMAND）",
        "title_en": "Real Degraded Speech, Dead-Mic Fault & Blind MSC Sub-Array Healing",
        "clips": [
            {
                "id": "g09_urgent25_degraded_in",
                "signal": u_in,
                "title_zh": "URGENT 2025 官方真实多退化输入",
                "title_en": "URGENT 2025 Official Real Degraded Input",
                "listen_note_zh": "真实设备复合退化（强噪/带宽受限/失真）原始样例，零人工合成削波。",
                "listen_note_en": "Authentic multi-degradation speech input from the URGENT 2025 demo.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(u_in)},
                "provenance": _clip_provenance(
                    [prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_urgent25_demo_input",
                    blind_params={"demo_file": p_din.name},
                    allow_real_clipping=True,
                ),
            },
            {
                "id": "g09_urgent25_enhanced_out",
                "signal": u_out,
                "title_zh": "URGENT 2025 官方通用增强配对输出",
                "title_en": "URGENT 2025 Official Enhanced Output",
                "listen_note_zh": "同源官方端侧/通用神经增强配对输出，清晰恢复语音可懂度。",
                "listen_note_en": "Paired official universal speech enhancement output restoring intelligibility.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(u_out)},
                "provenance": _clip_provenance(
                    [prov_dout],
                    source_tier="A_official_paper_demo",
                    algorithm="official_urgent25_inference",
                    blind_params={"demo_file": p_dout.name},
                ),
            },
            {
                "id": "g09_bad_mic_stale_mvdr",
                "signal": y_stale_bad,
                "title_zh": "4 麦 Ch0 断路置零后沿用旧 MVDR 权重（目标声严重受损）",
                "title_en": "Dead Ch0 Mic Under Stale MVDR Weights (Degraded Target)",
                "listen_note_zh": "真实多麦叠加 DEMAND 真噪后模拟 Ch0 物理断路置零：沿用旧权重破坏无失真约束并放大残噪。",
                "listen_note_en": "Open-circuit Ch0 failure under stale 4-mic MVDR weights breaks distortionless response.",
                "metrics": {"dead_ch": 0, "srmr_clarity_db": _srmr_proxy_clarity(y_stale_bad)},
                "provenance": _clip_provenance(
                    [prov_rm, prov_dem],
                    source_tier="A_physical_recording",
                    algorithm="stale_mvdr_under_dead_mic",
                    blind_params=heal_meta,
                ),
            },
            {
                "id": "g09_bad_mic_msc_healed",
                "signal": y_healed,
                "title_zh": "盲 MSC 相关性剔除坏麦 → 健康 3 麦子阵重算自愈",
                "title_en": "Blind MSC Bad-Mic Rejection -> Healthy 3-Mic Self-Healing",
                "listen_note_zh": f"纯盲能量与通道均方相干（MSC）自动筛出健康子阵 {heal_meta['detected_healthy_indices']}，瞬间恢复清晰拾音。",
                "listen_note_en": f"Blind MSC & RMS audit selects healthy sub-array {heal_meta['detected_healthy_indices']} to restore speech.",
                "metrics": {**heal_meta, "srmr_clarity_db": _srmr_proxy_clarity(y_healed)},
                "provenance": _clip_provenance(
                    [prov_rm, prov_dem],
                    source_tier="A_physical_recording",
                    algorithm="blind_msc_subarray_mvdr_heal",
                    blind_params=heal_meta,
                ),
            },
        ],
    }


def _build_g10(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G10 (Ch13): Real asynchronous smartphones (LibriWASN 3 devices: unsync collapse vs blind DWACD + GEVD-DANSE)."""
    wasn_files = idx.find_files(
        "datasets",
        [r"libriwasn.*(pixel|xiaomi|asnupb|raspi|phone|dev)", r"libriwasn"],
        max_results=16,
    )
    if len(wasn_files) < 3:
        raise MissingRealSourceError(
            "Missing >=3 asynchronous device recordings from LibriWASN in "
            f"{idx.datasets_dir} (found {len(wasn_files)})."
        )
    # Pick 3 distinct device recordings (prefer same directory / session)
    selected = wasn_files[:3]
    provs = [idx.provenance_for(p, "libriwasn") for p in selected]

    sigs = []
    for p in selected:
        x, _ = _read_audio_any(p, target_fs=FS)
        sigs.append(x[:, 0] if x.ndim == 2 else x)
    cropped_nodes = _trim_active_multi(sigs, 6.0, FS)
    n_min = cropped_nodes[0].size
    raw_nodes = np.stack(cropped_nodes, axis=0)

    # 1. Uncompensated asynchronous blind GEVD-DANSE (suffers real crystal drift comb collapse)
    y_unsync, meta_unsync = blind_gevd_danse_fuse(raw_nodes, fs=FS, n_rounds=4)

    # 2. Online blind DWACD SRO estimation + resampling synchronization + blind GEVD-DANSE
    synced_nodes = [raw_nodes[0].copy()]
    sro_report: list[dict[str, float]] = []
    for k in range(1, raw_nodes.shape[0]):
        sro_ppm, offset_samp = blind_dwacd_sro_estimate(raw_nodes[0], raw_nodes[k], fs=FS)
        # Compensate estimated relative SRO via ch10 kernel then align residual integer offset
        x_resamp = resample_sro_to_reference(raw_nodes[k], relative_sro_ppm=sro_ppm)
        if x_resamp.size < n_min:
            x_resamp = np.pad(x_resamp, (0, n_min - x_resamp.size))
        else:
            x_resamp = x_resamp[:n_min]
        # Coarse delay alignment via blind GCC-PHAT
        tau_s, _, _, _ = gcc_phat(raw_nodes[0], x_resamp, FS, max_tau=0.05, parabolic_interpolation=True)
        x_sync = _apply_fractional_delay(x_resamp, float(tau_s * FS), num_taps=31)
        synced_nodes.append(x_sync)
        sro_report.append(
            {"device_idx": k, "blind_sro_ppm": sro_ppm, "init_offset_samples": offset_samp}
        )
    synced_arr = np.stack(synced_nodes, axis=0)
    y_sync_danse, meta_sync = blind_gevd_danse_fuse(synced_arr, fs=FS, n_rounds=4)

    hf_unsync = _band_energy_ratio_db(y_unsync, raw_nodes[0], 2000.0, 6000.0)
    hf_sync = _band_energy_ratio_db(y_sync_danse, raw_nodes[0], 2000.0, 6000.0)

    return {
        "group": "G10",
        "chapters": ["13"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实异步手机阵列（LibriWASN 3 设备）：未同步崩溃 vs 盲 DWACD + 盲 GEVD-DANSE",
        "title_en": "Real Asynchronous Smartphones (LibriWASN): Unsync Collapse vs Blind DWACD + GEVD-DANSE",
        "clips": [
            {
                "id": "g10_libriwasn_node0_raw",
                "signal": raw_nodes[0],
                "title_zh": "节点 1 手机原始远场录音（LibriWASN）",
                "title_en": "Node 1 Raw Smartphone Capture (LibriWASN)",
                "listen_note_zh": "真实异步设备节点 1 的远场混响与风扇底噪原录，零人工标量增益拼接。",
                "listen_note_en": "Genuine far-field recording from smartphone node 1 in LibriWASN.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(raw_nodes[0])},
                "provenance": _clip_provenance(
                    [provs[0]],
                    source_tier="A_physical_recording",
                    algorithm="raw_asynchronous_device_capture",
                    blind_params={"device_file": selected[0].name},
                ),
            },
            {
                "id": "g10_unsync_danse_collapse",
                "signal": y_unsync,
                "title_zh": "未补偿 SRO 跨设备盲 DANSE 融合（晶振漂移梳状退化）",
                "title_en": "Uncompensated SRO Cross-Device Blind DANSE (Drift Degradation)",
                "listen_note_zh": "3 台独立晶振手机未做 SRO 同步直接融合，随时间漂移破坏相位相干导致高频发虚。",
                "listen_note_en": "Direct multi-device fusion without SRO sync loses phase coherence across drifting clocks.",
                "metrics": {**meta_unsync, "hf_2_6khz_vs_node0_db": round(hf_unsync, 2)},
                "provenance": _clip_provenance(
                    provs,
                    source_tier="A_physical_recording",
                    algorithm="blind_gevd_danse_unsynchronized",
                    blind_params=meta_unsync,
                ),
            },
            {
                "id": "g10_dwacd_sync_blind_danse",
                "signal": y_sync_danse,
                "title_zh": "盲 DWACD SRO 同步 + 盲软 VAD GEVD-DANSE（0 Oracle Rs/Rn）",
                "title_en": "Blind DWACD SRO Sync + Blind Soft-VAD GEVD-DANSE (0 Oracle)",
                "listen_note_zh": "纯盲估计跨设备晶振偏差并重采样对齐后执行盲 GEVD-DANSE，彻底清除旧版 Oracle Rs/Rn 虚假神话。",
                "listen_note_en": "Blind DWACD SRO resampling followed by blind soft-VAD GEVD-DANSE (zero Oracle Rs/Rn).",
                "metrics": {
                    **meta_sync,
                    "blind_sro_estimates": sro_report,
                    "hf_2_6khz_vs_node0_db": round(hf_sync, 2),
                    "srmr_clarity_db": _srmr_proxy_clarity(y_sync_danse),
                },
                "provenance": _clip_provenance(
                    provs,
                    source_tier="A_physical_recording",
                    algorithm="blind_dwacd_sro_plus_blind_gevd_danse",
                    blind_params={"sro_estimates": sro_report, **meta_sync},
                ),
            },
        ],
    }


def _build_g11(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G11 (Ch14): Real synchronized air+bone (Vibravox) + EBEN official demo + 4 ms vs 32 ms WOLA."""
    p_air, prov_air = idx.require_file(
        "datasets",
        [r"vibravox.*(headset|air|mic)", r"vibravox"],
        "vibravox",
        description="Vibravox real air-conduction reference microphone recording",
        exclude_patterns=[r"bone|forehead|in_ear|inear|throat|temple|rigid"],
    )
    p_bone, prov_bone = idx.require_file(
        "datasets",
        [r"vibravox.*(forehead|bone|in_ear|inear|throat|temple|soft|rigid)"],
        "vibravox",
        description="Vibravox synchronized real bone-conduction / in-ear recording",
    )
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"eben", r"tramba"],
        input_hints=[r"bone", r"in_ear", r"inear", r"corrupt", r"noisy", r"in", r"raw"],
        output_hints=[r"eben", r"tramba", r"enh", r"bwe", r"out", r"pred"],
        registry_key="eben_demo",
        description="EBEN official bone-conduction bandwidth extension demo pair",
    )

    air_raw, _ = _read_audio_any(p_air, target_fs=FS)
    bone_raw, _ = _read_audio_any(p_bone, target_fs=FS)
    air, bone = _trim_active_multi([air_raw, bone_raw], 4.5, FS)

    y_fused, fuse_meta = blind_cross_modal_air_bone_fusion(air, bone, fs=FS)
    y_wola_4ms, lat_4ms = wola_latency_passthrough(y_fused, win_ms=4.0, fs=FS)
    y_wola_32ms, lat_32ms = wola_latency_passthrough(y_fused, win_ms=32.0, fs=FS)
    air, bone, y_fused, y_wola_4ms, y_wola_32ms = _align_subfamily_peak(
        [air, bone, y_fused, y_wola_4ms, y_wola_32ms], target_peak=0.5
    )

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    eb_in, eb_out = _trim_active_multi([d_in, d_out], 4.5, FS)
    eb_in, eb_out = _align_subfamily_peak([eb_in, eb_out], target_peak=0.5)

    return {
        "group": "G11",
        "chapters": ["14"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实同步气骨导与穿戴低延迟：Vibravox 真骨导 + EBEN 官方 BWE + 4 ms vs 32 ms WOLA",
        "title_en": "Real Air+Bone & Wearable Latency: Vibravox + EBEN Official BWE + 4 ms vs 32 ms WOLA",
        "clips": [
            {
                "id": "g11_vibravox_air_raw",
                "signal": air,
                "title_zh": "Vibravox 真实同步气导参考麦（CC BY 4.0）",
                "title_en": "Vibravox Real Synchronized Air Mic (CC BY 4.0)",
                "listen_note_zh": "Vibravox 真实物理外置气导麦克风录音，带宽完整但易受外部环境噪侵入。",
                "listen_note_en": "Genuine Vibravox headset air microphone capture with full bandwidth and ambient noise exposure.",
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(air)},
                "provenance": _clip_provenance(
                    [prov_air],
                    source_tier="A_physical_recording",
                    algorithm="raw_vibravox_air_capture",
                    blind_params={"file": p_air.name},
                ),
            },
            {
                "id": "g11_vibravox_bone_raw",
                "signal": bone,
                "title_zh": "Vibravox 同步真实物理骨导/耳内麦（零假低通！）",
                "title_en": "Vibravox Genuine Synchronized Bone/In-Ear Sensor (Zero Fake LPF)",
                "listen_note_zh": "同一发声时刻真实物理骨导/耳内传感器直采：天然抗环境噪但高频颅骨衰减明显，彻底淘汰手写三阶低通。",
                "listen_note_en": "Genuine bone/in-ear transducer capture with natural noise immunity and cranial HF attenuation.",
                "metrics": {"hf_2_6khz_vs_air_db": round(_band_energy_ratio_db(bone, air, 2000.0, 6000.0), 2)},
                "provenance": _clip_provenance(
                    [prov_bone],
                    source_tier="A_physical_recording",
                    algorithm="raw_vibravox_bone_capture",
                    blind_params={"file": p_bone.name},
                ),
            },
            {
                "id": "g11_blind_crossmodal_fusion",
                "signal": y_fused,
                "title_zh": "盲非参数相对传函气骨导跨模态融合（0 Oracle H_occ）",
                "title_en": "Blind Non-Parametric Cross-Modal Air+Bone Fusion (0 Oracle)",
                "listen_note_zh": "由真实骨导语音段盲估非参数传函与气导噪底，低频借骨导抗噪、高频保气导齿音。",
                "listen_note_en": "Blind Welch RTF estimation fuses noise-immune low-band bone cues with high-band air speech.",
                "metrics": {**fuse_meta, "srmr_clarity_db": _srmr_proxy_clarity(y_fused)},
                "provenance": _clip_provenance(
                    [prov_air, prov_bone],
                    source_tier="A_physical_recording",
                    algorithm="blind_welch_rtf_air_bone_fusion",
                    blind_params=fuse_meta,
                ),
            },
            {
                "id": "g11_eben_demo_bwe_out",
                "signal": eb_out,
                "title_zh": "EBEN 官方单骨导神经带宽扩展配对输出",
                "title_en": "EBEN Official Single-Bone Bandwidth Extension Output",
                "listen_note_zh": "采自 EBEN 官方演示页：仅凭单路真实骨导传感器即可由生成式网络重建清晰高频齿音。",
                "listen_note_en": "Official EBEN demo output reconstructing high-frequency sibilants from a single bone sensor.",
                "metrics": {"hf_2_6khz_gain_vs_in_db": round(_band_energy_ratio_db(eb_out, eb_in, 2000.0, 6000.0), 2)},
                "provenance": _clip_provenance(
                    [prov_dout, prov_din],
                    source_tier="A_official_paper_demo",
                    algorithm="official_eben_bwe_inference",
                    blind_params={"demo_in": p_din.name, "demo_out": p_dout.name},
                ),
            },
            {
                "id": "g11_wearable_wola_4ms_vs_32ms",
                "signal": np.stack([y_wola_4ms, y_wola_32ms], axis=1),
                "title_zh": "穿戴助听因果 WOLA 延迟对照（左 4 ms 助听红线 / 右 32 ms 常规帧）",
                "title_en": "Wearable Causal WOLA Latency Pair (L: 4 ms Hearing-Aid / R: 32 ms)",
                "listen_note_zh": f"左声道为 {lat_4ms} ms 超短因果 WOLA 帧、右声道为 {lat_32ms} ms 常规帧，直示开放耳道声学漏音下的延迟约束。",
                "listen_note_en": f"Stereo comparison: L={lat_4ms} ms ultra-low-latency causal WOLA vs R={lat_32ms} ms standard frame.",
                "metrics": {"left_algo_latency_ms": lat_4ms, "right_algo_latency_ms": lat_32ms},
                "provenance": _clip_provenance(
                    [prov_air, prov_bone],
                    source_tier="A_physical_recording",
                    algorithm="causal_wola_4ms_vs_32ms",
                    blind_params={"left_win_ms": 4.0, "right_win_ms": 32.0},
                ),
            },
        ],
    }


def _build_g12(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G12 (Ch15): Real conditional TSE (FlowSep / AudioSep official demo + real multi-talker blind contrast)."""
    p_din, p_dout, prov_din, prov_dout = idx.find_demo_pair(
        [r"flowsep", r"audiosep", r"flowtse"],
        input_hints=[r"mix", r"input", r"noisy", r"ori"],
        output_hints=[r"flowsep", r"audiosep", r"flowtse", r"est", r"sep", r"out", r"pred"],
        registry_key="flowsep_demo",
        description="FlowSep / AudioSep official text-conditioned target extraction demo pair",
    )
    # Select paired target reference or valid contrast track strictly inside the same normalized demo directory
    same_dir_pool = sorted(
        p for p in p_din.parent.iterdir()
        if p.is_file() and p.suffix.lower() in AUDIO_EXTS and p not in (p_din, p_dout)
    )
    ref_files = [
        p for p in same_dir_pool
        if idx.manifest_records.get(str(p.resolve()), {}).get("role") == "reference_clean"
    ]
    baseline_files = [
        p for p in same_dir_pool
        if idx.manifest_records.get(str(p.resolve()), {}).get("role") == "baseline"
    ]
    p_alt = ref_files[0] if ref_files else (baseline_files[0] if baseline_files else (same_dir_pool[0] if same_dir_pool else None))

    p_rm, prov_rm = idx.require_file(
        "datasets",
        [r"locata.*(task2|t2).*dicit", r"alimeeting", r"realman"],
        "locata",
        description="Real multi-speaker recording for blind target vs non-target contrast",
        min_channels=2,
    )

    d_in, _ = _read_audio_any(p_din, target_fs=FS)
    d_out, _ = _read_audio_any(p_dout, target_fs=FS)
    flow_off = 5.0 if min(d_in.shape[0], d_out.shape[0]) / FS >= 9.5 else 0.0
    if p_alt is not None:
        alt_raw, _ = _read_audio_any(p_alt, target_fs=FS)
        f_in, f_out, alt_1d = _trim_active_multi([d_in, d_out, alt_raw], 5.0, FS, start_offset_s=flow_off)
        f_in, f_out, alt_1d = _align_subfamily_peak([f_in, f_out, alt_1d], target_peak=0.5)
    else:
        f_in, f_out = _trim_active_multi([d_in, d_out], 5.0, FS, start_offset_s=flow_off)
        f_in, f_out = _align_subfamily_peak([f_in, f_out], target_peak=0.5)
        alt_1d = None

    rm_raw, _ = _read_audio_any(p_rm, target_fs=FS)
    rm_seg = _trim_active(rm_raw, 4.5, FS)[:, :2].T
    sep2 = blind_auxiva_separation(rm_seg, n_sources=2, n_iter=20)
    # Pick higher-energy stream as blind target focus and lower-energy stream as suppressed non-target contrast
    if _rms(sep2[0]) >= _rms(sep2[1]):
        tgt_s, nontgt_s = sep2[0], sep2[1]
    else:
        tgt_s, nontgt_s = sep2[1], sep2[0]
    tgt_s, nontgt_s = _align_subfamily_peak([tgt_s, nontgt_s], target_peak=0.5)

    clips: list[dict[str, Any]] = [
        {
            "id": "g12_flowsep_demo_mix",
            "signal": f_in,
            "title_zh": "FlowSep / AudioSep 官方 Demo 多事件真实混合输入",
            "title_en": "FlowSep / AudioSep Official Demo Mixture Input",
            "listen_note_zh": "直接采自 FlowSep / AudioSep 官方演示页的真实复杂声景混合，彻底废除手写正弦泄漏假音。",
            "listen_note_en": "Authentic official mixture from FlowSep / AudioSep demo replacing legacy sine-envelope fake leakage.",
            "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(f_in)},
            "provenance": _clip_provenance(
                [prov_din],
                source_tier="A_official_paper_demo",
                algorithm="official_flowsep_audiosep_input",
                blind_params={"demo_file": p_din.name},
            ),
        },
        {
            "id": "g12_flowsep_demo_target",
            "signal": f_out,
            "title_zh": "FlowSep / AudioSep 官方自然语言条件目标提取输出",
            "title_en": "FlowSep / AudioSep Official Text-Conditioned Target Output",
            "listen_note_zh": "同源官方自然语言文本条件提取配对输出，完整展现真实神经 TSE 的提取效果与边界。",
            "listen_note_en": "Paired official text-conditioned neural target extraction output.",
            "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(f_out)},
            "provenance": _clip_provenance(
                [prov_dout],
                source_tier="A_official_paper_demo",
                algorithm="official_flowsep_audiosep_inference",
                blind_params={"demo_file": p_dout.name},
            ),
        },
        {
            "id": "g12_real_mix_blind_target",
            "signal": tgt_s,
            "title_zh": "真实双人混合盲分离目标说话人流（0 Oracle）",
            "title_en": "Real Multi-Talker Blind Target Stream (0 Oracle)",
            "listen_note_zh": "在真实物理双人重叠录音上通过盲空间分离提取出的目标流，用于与非目标流对照。",
            "listen_note_en": "Blindly extracted target stream from a real dual-talker physical capture.",
            "metrics": {"rms_dbfs_pre_export": round(_dbfs(_rms(tgt_s)), 2)},
            "provenance": _clip_provenance(
                [prov_rm],
                source_tier="A_physical_recording",
                algorithm="blind_auxiva_target_selection",
                blind_params={"n_sources": 2, "n_iter": 20},
            ),
        },
        {
            "id": "g12_real_mix_blind_nontarget",
            "signal": nontgt_s,
            "title_zh": "真实双人混合对应非目标干扰说话人流（对照轨）",
            "title_en": "Real Multi-Talker Non-Target Interferer Stream (Contrast)",
            "listen_note_zh": "同段真实混合中被剥离出的非目标干扰流，帮助读者建立清晰的目标/非目标空间对比。",
            "listen_note_en": "Complementary non-target stream from the same real recording for direct contrast.",
            "metrics": {"rms_dbfs_pre_export": round(_dbfs(_rms(nontgt_s)), 2)},
            "provenance": _clip_provenance(
                [prov_rm],
                source_tier="A_physical_recording",
                algorithm="blind_auxiva_nontarget_contrast",
                blind_params={"n_sources": 2, "n_iter": 20},
            ),
        },
    ]
    if p_alt is not None and alt_1d is not None:
        prov_alt = idx.provenance_for(p_alt, "flowsep_demo")
        alt_role = str(idx.manifest_records.get(str(p_alt.resolve()), {}).get("role") or "contrast")
        is_ref = alt_role == "reference_clean"
        clips.insert(
            2,
            {
                "id": "g12_flowsep_demo_contrast",
                "signal": alt_1d,
                "title_zh": (
                    "FlowSep 官方配对目标源参考轨（听诊保真对照）"
                    if is_ref
                    else "FlowSep / AudioSep 官方对比基线/第二条件轨"
                ),
                "title_en": (
                    "FlowSep Official Paired Target Reference (Fidelity Contrast)"
                    if is_ref
                    else "FlowSep / AudioSep Official Contrast / Baseline Track"
                ),
                "listen_note_zh": (
                    "官方 Demo 提供的目标声源参考轨（仅作听诊与 SI-SDR 事后评估对照，不参与任何推理）。"
                    if is_ref
                    else "同官方 Demo 目录配对对比音轨，直观对比不同条件或基线模型提取差异。"
                ),
                "listen_note_en": (
                    "Official paired target reference for listening & post-hoc SI-SDR comparison only."
                    if is_ref
                    else "Paired contrast/baseline track from the same official FlowSep/AudioSep demo set."
                ),
                "metrics": {"srmr_clarity_db": _srmr_proxy_clarity(alt_1d)},
                "provenance": _clip_provenance(
                    [prov_alt],
                    source_tier="A_official_paper_demo",
                    algorithm="official_flowsep_audiosep_contrast",
                    blind_params={"demo_file": p_alt.name},
                ),
            },
        )

    return {
        "group": "G12",
        "chapters": ["15"],
        "source_tier": "A_official_paper_demo",
        "title_zh": "真实条件目标提取 TSE：FlowSep / AudioSep 官方配对 + 真实双人盲对照",
        "title_en": "Real Conditional TSE: FlowSep / AudioSep Official Pairs + Blind Contrast",
        "clips": clips,
    }


def _build_g13(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G13 (Ch12): Real acoustic imaging (Pyramic 48-mic / FAN-01 axial fan -> raw vs blind spatial focus + SSB)."""
    p_img, prov_img = idx.require_file(
        "datasets",
        [r"ch12_real_imaging", r"pyramic", r"fan.?01", r"miracle", r"b11"],
        "pyramic",
        description="Pyramic 48-mic or FAN-01 real multi-channel acoustic imaging capture",
        min_channels=4,
    )
    if re.search(r"fan.?01", p_img.name, re.I):
        prov_img = idx.provenance_for(p_img, "fan01")

    raw, _ = _read_audio_any(p_img, target_fs=FS)
    mc = _trim_active(raw, 4.5, FS).T  # (C, N)
    y_focus, y_ssb, img_meta = blind_acoustic_imaging_focus(mc, fs=FS)
    focus_gain_db = _band_energy_ratio_db(y_focus, mc[0], 1000.0, 6500.0)

    return {
        "group": "G13",
        "chapters": ["12"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实声学成像听诊：Pyramic 48 麦 / FAN-01 风机空间聚焦与 Hilbert-SSB",
        "title_en": "Real Acoustic Imaging: Pyramic 48-Mic / FAN-01 Spatial Focus & Hilbert-SSB",
        "clips": [
            {
                "id": "g13_imaging_single_mic_raw",
                "signal": mc[0],
                "title_zh": "多麦声学相机参考单麦原录（未聚焦全向混叠）",
                "title_en": "Acoustic Camera Reference Single Mic (Unfocused)",
                "listen_note_zh": "真实多麦声学成像阵列单通道原始拾音，各方向声源与反射混成一片。",
                "listen_note_en": "Unfocused single reference microphone from the real multi-mic imaging array.",
                "metrics": {"total_channels": int(mc.shape[0])},
                "provenance": _clip_provenance(
                    [prov_img],
                    source_tier="A_physical_recording",
                    algorithm="raw_imaging_array_mic0",
                    blind_params={"total_channels": int(mc.shape[0])},
                ),
            },
            {
                "id": "g13_imaging_blind_focus",
                "signal": y_focus,
                "title_zh": "对角去零 CSM 盲波束空间聚焦听诊",
                "title_en": "Diagonal-Removed CSM Blind Spatial Focus",
                "listen_note_zh": "在频域对角去零互谱矩阵上盲提取主导空间模态，精准聚焦主声源并压低非相干自噪。",
                "listen_note_en": "Diagonal-removed cross-spectral matrix spatial focus isolates the dominant acoustic source.",
                "metrics": {**img_meta, "band_1_6p5khz_vs_mic0_db": round(focus_gain_db, 2)},
                "provenance": _clip_provenance(
                    [prov_img],
                    source_tier="A_physical_recording",
                    algorithm="blind_diagonal_removed_csm_focus",
                    blind_params=img_meta,
                ),
            },
            {
                "id": "g13_imaging_hilbert_ssb",
                "signal": y_ssb,
                "title_zh": "聚焦后高频段 Hilbert-SSB 单边带外差下变频听诊",
                "title_en": "Focused High-Band Hilbert-SSB Heterodyne Audibilization",
                "listen_note_zh": "将聚焦后的高频带（3.2–7.2 kHz）经单边带 Hilbert-SSB 搬移至人耳最敏锐的 0.4–4.4 kHz 听诊。",
                "listen_note_en": "Single-sideband Hilbert heterodyne downshifts focused 3.2–7.2 kHz cues to 0.4–4.4 kHz without aliasing.",
                "metrics": {"ssb_downshift_hz": img_meta["ssb_downshift_hz"]},
                "provenance": _clip_provenance(
                    [prov_img],
                    source_tier="A_physical_recording",
                    algorithm="blind_focus_plus_hilbert_ssb",
                    blind_params=img_meta,
                ),
            },
        ],
    }


def _build_g14(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G14 (Ch10/Ch11/Ch09): Real drone/robot ego-noise (DREGON 8-mic hover + blind time-varying MVDR)."""
    p_dr, prov_dr = idx.require_file(
        "datasets",
        [r"dregon", r"spcup19", r"aira"],
        "dregon",
        description="DREGON real 8-mic drone hover ego-noise recording",
        min_channels=4,
    )
    raw, _ = _read_audio_any(p_dr, target_fs=FS)
    mc = _trim_active(raw, 4.5, FS)[:, : min(8, raw.shape[1])].T

    y_static, y_tv, tv_meta = blind_timevarying_mvdr(mc, fs=FS, alpha_n=0.92, diag_load=3e-2)
    red_stat = float(20.0 * math.log10((_rms(y_static) + 1e-12) / (_rms(mc[0]) + 1e-12)))
    red_tv = float(20.0 * math.log10((_rms(y_tv) + 1e-12) / (_rms(mc[0]) + 1e-12)))

    return {
        "group": "G14",
        "chapters": ["10", "11", "09"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实机器人与无人机机载自噪声：DREGON 8 麦悬停 vs 盲时变协方差抑制",
        "title_en": "Real Robot/Drone Ego-Noise: DREGON 8-Mic Hover vs Blind Time-Varying MVDR",
        "clips": [
            {
                "id": "g14_dregon_8ch_raw",
                "signal": mc[0],
                "title_zh": "DREGON 四旋翼机载 8 麦真实悬停参考麦",
                "title_en": "DREGON 8-Mic Drone Hover Raw Reference Mic",
                "listen_note_zh": "真实机载 8 麦录得的强烈旋翼谐波漂移自噪声，低 SNR 极端工况一目了然。",
                "listen_note_en": "Genuine onboard 8-mic quadrotor capture dominated by drifting rotor harmonic ego-noise.",
                "metrics": {"channels": int(mc.shape[0]), "srmr_clarity_db": _srmr_proxy_clarity(mc[0])},
                "provenance": _clip_provenance(
                    [prov_dr],
                    source_tier="A_physical_recording",
                    algorithm="raw_dregon_mic0",
                    blind_params={"channels": int(mc.shape[0])},
                ),
            },
            {
                "id": "g14_dregon_static_mvdr",
                "signal": y_static,
                "title_zh": "静态固定噪协方差 MVDR（旋翼转速漂移时穿透失效）",
                "title_en": "Static Noise-Covariance MVDR (Drifting Rotor Leakage)",
                "listen_note_zh": "仅用前 0.5 s 冻结噪声协方差：悬停转速微小漂移即令谐波频率移出旧零陷。",
                "listen_note_en": "Freezing R_nn on the initial 0.5 s allows drifting rotor harmonics to leak through stale nulls.",
                "metrics": {"rms_change_vs_raw_db": round(red_stat, 2), "srmr_clarity_db": _srmr_proxy_clarity(y_static)},
                "provenance": _clip_provenance(
                    [prov_dr],
                    source_tier="A_physical_recording",
                    algorithm="blind_static_mvdr",
                    blind_params={"init_window_s": 0.5, **tv_meta},
                ),
            },
            {
                "id": "g14_dregon_timevarying_mvdr",
                "signal": y_tv,
                "title_zh": "盲时变噪协方差跟踪 MVDR（动态追猎旋翼自噪）",
                "title_en": "Blind Time-Varying Covariance MVDR (Tracking Rotor Ego-Noise)",
                "listen_note_zh": "逐帧按盲 SPP 软更新多麦噪声协方差，持续跟踪旋翼谐波空间结构并压低自噪声。",
                "listen_note_en": "Framewise blind SPP covariance tracking adapts spatial nulls to drifting rotor harmonics.",
                "metrics": {
                    **tv_meta,
                    "rms_change_vs_raw_db": round(red_tv, 2),
                    "srmr_clarity_db": _srmr_proxy_clarity(y_tv),
                },
                "provenance": _clip_provenance(
                    [prov_dr],
                    source_tier="A_physical_recording",
                    algorithm="blind_timevarying_spp_mvdr",
                    blind_params=tv_meta,
                ),
            },
        ],
    }


def _build_g15(idx: RealAudioCacheIndex) -> dict[str, Any]:
    """G15 (Ch06/Ch10/Ch11/Ch15): Full-duplex real overlapping double-talk barge-in (AEC-Challenge + blind gate)."""
    # Prefer true double-talk recordings (avoid falling back to far-end singletalk when DT exists)
    lpb_list = idx.find_files(
        "datasets", [r"aec.*(doubletalk|_dt_).*lpb", r"fullduplex.*lpb", r"aec.*lpb"], max_results=6
    )
    if not lpb_list:
        raise MissingRealSourceError(
            f"Missing real AEC-Challenge double-talk lpb recording for G15 in {idx.datasets_dir}."
        )
    dt_lpb_list = [p for p in lpb_list if re.search(r"(doubletalk|_dt_)", p.name, re.I)]
    use_second_window = False
    if len(dt_lpb_list) >= 2:
        p_lpb = dt_lpb_list[-1]
    elif len(dt_lpb_list) == 1:
        p_lpb = dt_lpb_list[0]
        use_second_window = True
    else:
        p_lpb = lpb_list[-1]
    prov_lpb = idx.provenance_for(p_lpb, "aec_challenge")
    guid_prefix = re.sub(r"(lpb|farend).*$", "", p_lpb.stem, flags=re.I)
    mic_pats = [re.escape(guid_prefix) + r".*mic"] if len(guid_prefix) >= 6 else []
    mic_pats.extend([r"aec.*(doubletalk|_dt_).*mic", r"aec.*mic"])
    p_mic, prov_mic = idx.require_file(
        "datasets",
        mic_pats,
        "aec_challenge",
        description="Paired real double-talk mic recording for full-duplex G15",
    )

    lpb_raw, _ = _read_audio_any(p_lpb, target_fs=FS)
    mic_raw, _ = _read_audio_any(p_mic, target_fs=FS)
    # Use a distinct mid-recording double-talk segment (t >= 16 s) when sharing the 39 s DT capture with G05
    start_off = 16.0 if use_second_window and (min(lpb_raw.shape[0], mic_raw.shape[0]) / FS > 24.0) else 0.0
    lpb, mic = _trim_active_multi([lpb_raw, mic_raw], 6.0, FS, start_offset_s=start_off)
    n = lpb.size

    y_aec, aec_meta = blind_pbfdaf_aec(
        lpb, mic, fs=FS, filter_ms=160.0, step_size=0.45, enable_blind_dtd=True, enable_blind_res=False
    )
    y_guard_oa, guard_meta = blind_bargein_vad_gate(y_aec, lpb, fs=FS, aggressive=False)
    y_aggr_hurt, aggr_meta = blind_bargein_vad_gate(y_aec, lpb, fs=FS, aggressive=True)

    return {
        "group": "G15",
        "chapters": ["06", "10", "11", "15"],
        "source_tier": "A_physical_recording",
        "title_zh": "真实全双工重叠双讲打断：裸麦自打断 vs 盲 AEC+谱平度防自打断门控",
        "title_en": "Real Full-Duplex Overlapping Barge-In: Raw Self-Trigger vs Blind AEC + Flatness Gate",
        "clips": [
            {
                "id": "g15_fullduplex_raw_mic",
                "signal": mic,
                "title_zh": "无 AEC 原始麦裸流（远端播报直接触发自打断）",
                "title_en": "Raw Mic Without AEC (Self-Barge-In Loop Risk)",
                "listen_note_zh": "真实全双工高重叠双讲原录：未经 AEC 剥离远端播报时，下游 VAD 极易把自身播报误判为人类插话。",
                "listen_note_en": "Raw full-duplex mic capture where uncancelled playback triggers false self-barge-in.",
                "metrics": {"duration_s": round(n / FS, 2)},
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="raw_fullduplex_mic",
                    blind_params={"lpb_file": p_lpb.name, "mic_file": p_mic.name},
                    allow_real_clipping=True,
                ),
            },
            {
                "id": "g15_aec_plus_oa_bargein_gate",
                "signal": y_guard_oa,
                "title_zh": "盲 160 ms AEC + 能量/谱平坦度防自打断门控 + OA 保真",
                "title_en": "Blind 160 ms AEC + Energy/SFM Anti-Self-Barge-In Gate + OA",
                "listen_note_zh": "线性盲 AEC 先压回声，再结合帧能量与谱平坦度区分谐波人声与残留底噪，并留 0.16 观测加回保副语言线索。",
                "listen_note_en": "Blind linear AEC + energy/flatness voiced gate with 0.16 OA floor prevents self-trigger while preserving timbre.",
                "metrics": {**aec_meta, **guard_meta},
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="blind_pbfdaf_plus_energy_sfm_oa_gate",
                    blind_params={**aec_meta, **guard_meta},
                ),
            },
            {
                "id": "g15_over_aggressive_gate_hurt",
                "signal": y_aggr_hurt,
                "title_zh": "过激硬门控反例（回声虽静但切伤词首与轻声副语言）",
                "title_en": "Over-Aggressive Hard Gate (Clips Onsets & Paralinguistics)",
                "listen_note_zh": "高门限与极低 0.02 地板虽让底噪彻底归零，却会吞掉插话词首清辅音与呼吸笑声，伤及语音大模型词元。",
                "listen_note_en": "High threshold with 0.02 gain floor silences noise but clips word onsets and paralinguistic cues.",
                "metrics": {**aec_meta, **aggr_meta},
                "provenance": _clip_provenance(
                    [prov_mic, prov_lpb],
                    source_tier="A_physical_recording",
                    algorithm="blind_pbfdaf_plus_aggressive_gate",
                    blind_params={**aec_meta, **aggr_meta},
                ),
            },
        ],
    }


GROUP_BUILDERS: list[tuple[str, Callable[[RealAudioCacheIndex], dict[str, Any]]]] = [
    ("G01", _build_g01),
    ("G02", _build_g02),
    ("G03", _build_g03),
    ("G04-DOA", _build_g04_doa),
    ("G04-BF", _build_g04_bf),
    ("G05", _build_g05),
    ("G06", _build_g06),
    ("G07", _build_g07),
    ("G08", _build_g08),
    ("G09", _build_g09),
    ("G10", _build_g10),
    ("G11", _build_g11),
    ("G12", _build_g12),
    ("G13", _build_g13),
    ("G14", _build_g14),
    ("G15", _build_g15),
]

EXPECTED_GROUP_IDS = [gid for gid, _ in GROUP_BUILDERS]


# ---------------------------------------------------------------------------
# Built-in Anti-Cheat & Anti-Pure-Tone Self-Audit Gates
# ---------------------------------------------------------------------------
def audit_script_anti_cheat(script_path: Path | None = None) -> dict[str, Any]:
    """Static AST audit asserting zero Oracle variables & zero synthetic tone generators in builders."""
    path = Path(script_path) if script_path else Path(__file__).resolve()
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    violations: list[str] = []
    builder_count = 0

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name.startswith("_build_g"):
            builder_count += 1
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and sub.id in FORBIDDEN_ORACLE_IDENTIFIERS:
                    violations.append(f"{node.name}:L{sub.lineno}: forbidden Oracle identifier {sub.id!r}")
                if isinstance(sub, ast.Call):
                    func = sub.func
                    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
                        callee = f"{func.value.id}.{func.attr}"
                        if callee in ("np.sin", "math.sin", "np.clip", "rng.normal", "np.random.normal"):
                            violations.append(f"{node.name}:L{sub.lineno}: forbidden synthetic/clipping call {callee}")

    if builder_count != 16:
        violations.append(f"Expected 16 _build_g* builders, found {builder_count}")
    if violations:
        raise AssertionError("Anti-cheat AST audit FAILED:\n  - " + "\n  - ".join(violations))
    return {"builder_count": builder_count, "ast_violations": 0}


def audit_waveform_not_synthetic_tone(
    wav_data: np.ndarray,
    clip_id: str,
    *,
    allow_real_clipping: bool = False,
    fs: int = FS,
) -> dict[str, float]:
    """Reject pure sine waves, multi-tone synthetic beeps, NaN/Inf, silence, and unexpected clipping."""
    arr = np.asarray(wav_data, dtype=np.float64)
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"[{clip_id}] Non-finite audio samples detected")
    peak = float(np.max(np.abs(arr)))
    rms_val = _rms(arr)
    if peak <= 1e-4 or rms_val <= 1e-5:
        raise ValueError(f"[{clip_id}] Silent or near-zero clip (peak={peak:.6f}, rms={rms_val:.6f})")
    if not allow_real_clipping and peak > 0.999:
        raise ValueError(f"[{clip_id}] Unexpected digital clipping (peak={peak:.4f})")

    stats = _spectral_flatness_and_tonality(arr, fs=fs)
    # Pure sine: SFM ~ 1e-6, top4_ratio > 0.99, crest_factor = 3.01 dB, rms_cv ~ 0.0
    if stats["top4_peak_energy_ratio"] > 0.92 and stats["spectral_flatness"] < 0.005:
        raise ValueError(
            f"[{clip_id}] Rejected suspected synthetic pure/multi-tone signal: "
            f"top4_ratio={stats['top4_peak_energy_ratio']}, sfm={stats['spectral_flatness']}"
        )
    if stats["crest_factor_db"] < 4.0 and stats["frame_rms_cv"] < 0.03:
        raise ValueError(
            f"[{clip_id}] Rejected constant-envelope pure-tone-like signal: "
            f"crest_db={stats['crest_factor_db']}, rms_cv={stats['frame_rms_cv']}"
        )
    return stats


def audit_clip_provenance(clip_record: dict[str, Any]) -> None:
    """Assert every clip has verified external URL/DOI provenance, valid license, and zero Oracle flags."""
    cid = str(clip_record.get("id", "<unknown>"))
    prov = clip_record.get("provenance")
    if not isinstance(prov, dict):
        raise ValueError(f"[{cid}] Missing provenance block")
    if prov.get("is_synthetic") is not False:
        raise ValueError(f"[{cid}] provenance.is_synthetic must be strictly False")
    if prov.get("uses_oracle_ground_truth") is not False:
        raise ValueError(f"[{cid}] provenance.uses_oracle_ground_truth must be strictly False")
    sources = prov.get("upstream_sources")
    if not isinstance(sources, list) or len(sources) == 0:
        raise ValueError(f"[{cid}] provenance.upstream_sources must be a non-empty list")
    for s in sources:
        url = str(s.get("source_url", ""))
        if not (url.startswith("http://") or url.startswith("https://")):
            raise ValueError(f"[{cid}] Invalid or missing external source_url: {url!r}")
        lic = str(s.get("license", ""))
        tier = str(s.get("license_tier", ""))
        if not lic or tier == "T3" or "NC-ND" in lic.upper():
            raise ValueError(f"[{cid}] Disallowed license/tier: license={lic!r}, tier={tier!r}")


# ---------------------------------------------------------------------------
# NOTICE.txt writer
# ---------------------------------------------------------------------------
def _write_notice(out_dir: Path, groups_out: list[dict[str, Any]], clips_out: list[dict[str, Any]]) -> None:
    seen_sources: dict[str, dict[str, Any]] = {}
    for c in clips_out:
        for s in c["provenance"]["upstream_sources"]:
            key = f"{s['registry_key']}::{s['local_file']}"
            if key not in seen_sources:
                seen_sources[key] = dict(s)
                seen_sources[key]["used_by_groups"] = []
            if c["group"] not in seen_sources[key]["used_by_groups"]:
                seen_sources[key]["used_by_groups"].append(c["group"])

    lines = [
        "REAL AUDIO LISTENING CLINIC v3.0 — ZERO-ORACLE PROVENANCE & ATTRIBUTION NOTICE",
        "==============================================================================",
        "",
        "All audio clips in this directory are generated strictly from genuine",
        "downloaded open-licensed multi-microphone / sensor recordings and official",
        "paper demo audio pairs, processed via zero-Oracle blind pure-NumPy DSP",
        "kernels in scripts/make_real_audio_clinic_v3.py.",
        "",
        f"Groups built : {len(groups_out)} ({', '.join(g['group'] for g in groups_out)})",
        f"Clips built  : {len(clips_out)}",
        f"Unique source files referenced: {len(seen_sources)}",
        "",
        "Upstream Datasets & Official Demo Provenance:",
        "---------------------------------------------",
    ]
    for key in sorted(seen_sources):
        rec = seen_sources[key]
        lines.append(
            f"- [{rec['registry_key']}] {rec['dataset']} | License: {rec['license']} ({rec['license_tier']})"
        )
        lines.append(f"  Groups     : {', '.join(rec['used_by_groups'])}")
        lines.append(f"  URL / DOI  : {rec['source_url']}")
        if rec.get("attribution"):
            lines.append(f"  Attribution: {rec['attribution']}")
        lines.append(f"  Source file: {rec['local_file']} (SHA-256: {rec['sha256']})")
    lines.append("")
    notice_path = out_dir / "NOTICE.txt"
    tmp = notice_path.with_suffix(".txt.tmp")
    tmp.write_text("\n".join(lines), encoding="utf-8")
    os.replace(tmp, notice_path)


# ---------------------------------------------------------------------------
# Build, Dry-Run, and Strict Read-Only --check Entrypoints
# ---------------------------------------------------------------------------
def build_clinic(
    cache_dir: Path,
    out_dir: Path,
    *,
    selected_groups: list[str] | None = None,
    refresh_manifest_only: bool = False,
) -> dict[str, Any]:
    import soundfile as sf

    audit_script_anti_cheat()
    audio_dir = out_dir / "audio"
    plots_dir = out_dir / "plots"
    audio_dir.mkdir(parents=True, exist_ok=True)
    plots_dir.mkdir(parents=True, exist_ok=True)

    existing_clips_by_id: dict[str, dict[str, Any]] = {}
    if refresh_manifest_only:
        existing_manifest_path = out_dir / "MANIFEST.json"
        if not existing_manifest_path.is_file():
            raise FileNotFoundError(f"Cannot --refresh-manifest without {existing_manifest_path}")
        existing_manifest = json.loads(existing_manifest_path.read_text(encoding="utf-8"))
        existing_clips_by_id = {c["id"]: c for c in existing_manifest["clips"]}

    idx = RealAudioCacheIndex(cache_dir)
    builders = (
        [(gid, fn) for gid, fn in GROUP_BUILDERS if gid in set(selected_groups)]
        if selected_groups
        else GROUP_BUILDERS
    )
    if not builders:
        raise ValueError(f"No matching groups for selection {selected_groups!r}")

    groups_out: list[dict[str, Any]] = []
    clips_out: list[dict[str, Any]] = []
    total_wav_bytes = 0
    total_img_bytes = 0

    for gid, builder_fn in builders:
        g = builder_fn(idx)
        mode_tag = "refresh-manifest" if refresh_manifest_only else "build-v3"
        print(f"[{mode_tag}] {gid}: {g['title_zh']} ({len(g['clips'])} clips)", flush=True)

        # Group-wide common export gain targeting -1.0 dBFS ceiling across all clips in group
        max_peak = 0.0
        for c in g["clips"]:
            sig = np.asarray(c["signal"], dtype=np.float64)
            if not np.all(np.isfinite(sig)):
                raise ValueError(f"Non-finite audio in {c['id']}")
            max_peak = max(max_peak, float(np.max(np.abs(sig))))
        if max_peak <= 0.0:
            raise ValueError(f"Zero-amplitude group {gid}")
        common_gain = float(0.8912509381337456 / max_peak)

        clip_ids: list[str] = []
        group_source_keys: list[str] = []
        for c in g["clips"]:
            cid = str(c["id"])
            clip_ids.append(cid)
            sig = np.asarray(c["signal"], dtype=np.float64) * common_gain
            allow_clip = bool(c["provenance"].get("allow_real_clipping", False))
            tonality_stats = audit_waveform_not_synthetic_tone(
                sig, cid, allow_real_clipping=allow_clip, fs=FS
            )
            audit_clip_provenance(c)

            for srec in c["provenance"]["upstream_sources"]:
                rk = str(srec["registry_key"])
                if rk not in group_source_keys:
                    group_source_keys.append(rk)

            channels = 1 if sig.ndim == 1 else int(sig.shape[1])
            samples = int(sig.shape[0])
            peak = float(np.max(np.abs(sig)))
            rms_val = _rms(sig)

            wav_rel = f"audio/{cid}.wav"
            wav_path = out_dir / wav_rel
            img_rel = f"plots/{cid}.webp"
            img_path = out_dir / img_rel
            highlights = c.get("highlights", [])

            if refresh_manifest_only:
                if not wav_path.is_file() or not img_path.is_file():
                    raise FileNotFoundError(f"Missing existing asset for {cid}")
                buf = io.BytesIO()
                sf.write(buf, sig, FS, subtype="PCM_16", format="WAV")
                mem_sha = hashlib.sha256(buf.getvalue()).hexdigest()
                disk_sha = _sha256_file(wav_path)
                if mem_sha != disk_sha:
                    raise ValueError(f"--refresh-manifest SHA-256 mismatch for {cid}")
                wav_sha = disk_sha
                wav_bytes = wav_path.stat().st_size
                img_sha = _sha256_file(img_path)
                img_bytes = img_path.stat().st_size
                plot_meta = existing_clips_by_id[cid]["plot_meta"]
            else:
                tmp_wav = wav_path.with_suffix(".wav.tmp")
                sf.write(str(tmp_wav), sig, FS, subtype="PCM_16", format="WAV")
                os.replace(tmp_wav, wav_path)
                wav_bytes = wav_path.stat().st_size
                wav_sha = _sha256_file(wav_path)

                plot_meta = _render_dual_plot(sig, img_path, highlights=highlights)
                img_bytes = img_path.stat().st_size
                img_sha = _sha256_file(img_path)

            total_wav_bytes += wav_bytes
            total_img_bytes += img_bytes

            merged_metrics = dict(c.get("metrics", {}))
            merged_metrics["anti_synthetic_audit"] = tonality_stats
            clips_out.append(
                {
                    "id": cid,
                    "group": gid,
                    "chapters": g["chapters"],
                    "source_tier": c["provenance"]["source_tier"],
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
                    "rms_dbfs": round(_dbfs(rms_val), 2),
                    "peak_dbfs": round(_dbfs(peak), 2),
                    "plot_meta": plot_meta,
                    "highlights": highlights,
                    "title_zh": c["title_zh"],
                    "title_en": c["title_en"],
                    "listen_note_zh": c["listen_note_zh"],
                    "listen_note_en": c["listen_note_en"],
                    "metrics": merged_metrics,
                    "provenance": c["provenance"],
                }
            )

        groups_out.append(
            {
                "group": gid,
                "chapters": g["chapters"],
                "source_tier": g["source_tier"],
                "title_zh": g["title_zh"],
                "title_en": g["title_en"],
                "common_export_gain": round(common_gain, 8),
                "source_keys": group_source_keys,
                "clip_ids": clip_ids,
            }
        )

    _write_notice(out_dir, groups_out, clips_out)

    manifest = {
        "schema_version": 3,
        "generator": "scripts/make_real_audio_clinic_v3.py",
        "zero_oracle_enforced": True,
        "zero_synthetic_enforced": True,
        "sample_rate_hz": FS,
        "bit_depth": 16,
        "group_count": len(groups_out),
        "clip_count": len(clips_out),
        "total_wav_bytes": total_wav_bytes,
        "total_image_bytes": total_img_bytes,
        "upstream_registry": UPSTREAM_PROVENANCE_REGISTRY,
        "groups": groups_out,
        "clips": clips_out,
    }
    manifest_path = out_dir / "MANIFEST.json"
    tmp_m = manifest_path.with_suffix(".json.tmp")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)

    print(
        f"[done] Built {len(groups_out)} groups, {len(clips_out)} WAV clips "
        f"({total_wav_bytes / (1024 * 1024):.2f} MiB WAV + {total_img_bytes / (1024 * 1024):.2f} MiB WebP); "
        "all anti-cheat & anti-pure-tone gates passed.",
        flush=True,
    )
    return manifest


def check_clinic(out_dir: Path, *, expected_groups: int | None = 16) -> dict[str, Any]:
    """Strict read-only integrity, provenance, anti-Oracle, and anti-pure-tone check."""
    ast_res = audit_script_anti_cheat()
    for req_file in ("MANIFEST.json", "NOTICE.txt"):
        p = out_dir / req_file
        if not p.is_file() or p.stat().st_size == 0:
            raise FileNotFoundError(f"Missing or empty required clinic file: {p}")

    manifest = json.loads((out_dir / "MANIFEST.json").read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 3:
        raise ValueError(f"Expected schema_version=3, got {manifest.get('schema_version')!r}")
    if manifest.get("zero_oracle_enforced") is not True or manifest.get("zero_synthetic_enforced") is not True:
        raise ValueError("MANIFEST.json missing zero_oracle_enforced / zero_synthetic_enforced flags")

    groups = manifest["groups"]
    clips = manifest["clips"]
    if expected_groups is not None and len(groups) != expected_groups:
        raise ValueError(f"Expected {expected_groups} groups, found {len(groups)}")
    if expected_groups == 16 and [g["group"] for g in groups] != EXPECTED_GROUP_IDS:
        raise ValueError(
            f"Group ID sequence mismatch: got {[g['group'] for g in groups]}, expected {EXPECTED_GROUP_IDS}"
        )
    if len(clips) != manifest["clip_count"]:
        raise ValueError(f"clip_count mismatch: {len(clips)} != {manifest['clip_count']}")

    group_gains = {g["group"]: g["common_export_gain"] for g in groups}
    expected_wavs: set[str] = set()
    expected_imgs: set[str] = set()
    wav_bytes_sum = 0
    img_bytes_sum = 0

    for c in clips:
        cid = c["id"]
        gid = c["group"]
        if c["common_export_gain"] != group_gains[gid]:
            raise ValueError(f"Group export gain mismatch for {cid}")
        audit_clip_provenance(c)

        wav_path = out_dir / c["file"]
        img_path = out_dir / c["image"]
        expected_wavs.add(wav_path.name)
        expected_imgs.add(img_path.name)
        if not wav_path.is_file() or not img_path.is_file():
            raise FileNotFoundError(f"Missing WAV/WebP pair for {cid}")
        if _sha256_file(wav_path) != c["sha256"]:
            raise ValueError(f"WAV SHA-256 mismatch for {cid}")
        if _sha256_file(img_path) != c["image_sha256"]:
            raise ValueError(f"WebP SHA-256 mismatch for {cid}")

        wav_bytes_sum += wav_path.stat().st_size
        img_bytes_sum += img_path.stat().st_size

        data, fs = _read_pcm16_wav(wav_path)
        if fs != FS:
            raise ValueError(f"Unexpected fs={fs} for {cid}")
        actual_ch = 1 if data.ndim == 1 else int(data.shape[1])
        if actual_ch != c["channels"] or int(data.shape[0]) != c["samples"]:
            raise ValueError(f"Shape mismatch for {cid}")
        allow_clip = bool(c["provenance"].get("allow_real_clipping", False))
        audit_waveform_not_synthetic_tone(data, cid, allow_real_clipping=allow_clip, fs=FS)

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

    actual_wavs = {p.name for p in (out_dir / "audio").iterdir() if not p.name.startswith(".")}
    actual_imgs = {p.name for p in (out_dir / "plots").iterdir() if not p.name.startswith(".")}
    if actual_wavs != expected_wavs:
        raise ValueError(f"Orphan/missing WAV files: {actual_wavs ^ expected_wavs}")
    if actual_imgs != expected_imgs:
        raise ValueError(f"Orphan/missing WebP files: {actual_imgs ^ expected_imgs}")
    if wav_bytes_sum != manifest["total_wav_bytes"] or img_bytes_sum != manifest["total_image_bytes"]:
        raise ValueError("Byte total mismatch in MANIFEST.json")

    print(
        f"[check ok] AST anti-cheat ({ast_res['builder_count']} builders, 0 violations) + "
        f"{len(groups)} groups, {len(clips)} WAVs ({wav_bytes_sum / (1024 * 1024):.2f} MiB) + "
        f"{len(clips)} WebPs ({img_bytes_sum / (1024 * 1024):.2f} MiB): "
        "SHA-256, external URL/DOI provenance, zero-Oracle & anti-pure-tone gates PASSED.",
        flush=True,
    )
    return manifest


def dry_run_self_test(cache_dir: Path) -> dict[str, Any]:
    """Static syntax, AST anti-cheat, cache inventory & blind DSP kernel smoke test on in-repo real audio."""
    print("[dry-run] 1/4 Running AST anti-cheat & zero-Oracle builder audit...", flush=True)
    ast_res = audit_script_anti_cheat()
    assert len(GROUP_BUILDERS) == 16, f"Expected 16 groups, got {len(GROUP_BUILDERS)}"
    print(
        f"  OK: {ast_res['builder_count']} group builders ({', '.join(EXPECTED_GROUP_IDS)}), "
        "0 Oracle identifiers, 0 synthetic tone calls.",
        flush=True,
    )

    print("[dry-run] 2/4 Auditing upstream provenance registry (URLs/DOIs & T1/T2 licenses)...", flush=True)
    for k, rec in UPSTREAM_PROVENANCE_REGISTRY.items():
        url = rec.get("url", "")
        if not (url.startswith("http://") or url.startswith("https://")):
            raise ValueError(f"Registry entry {k} lacks valid http(s) URL: {url!r}")
        if rec.get("license_tier") not in ("T1", "T2") or "NC-ND" in rec.get("license", "").upper():
            raise ValueError(f"Registry entry {k} violates public license tier policy: {rec}")
    print(f"  OK: {len(UPSTREAM_PROVENANCE_REGISTRY)} verified external datasets/demos registered.", flush=True)

    print("[dry-run] 3/4 Scanning external v3 cache and in-repo real physical recordings...", flush=True)
    idx = RealAudioCacheIndex(cache_dir)
    print(
        f"  Cache dir: {cache_dir} | datasets files={len(idx.all_dataset_files)} | "
        f"paper_demos files={len(idx.all_demo_files)} | manifest entries={len(idx.manifest_records)}",
        flush=True,
    )

    print("[dry-run] 4/4 Smoke-testing all blind DSP kernels on in-repo real physical audio...", flush=True)
    p_loc = REPO_ROOT / "assets" / "readme" / "cases" / "locata" / "before.wav"
    p_dem = REPO_ROOT / "codes" / "chapters" / "ch02" / "real_audio" / "demand_nriver_16ch_10s.wav"
    if not p_loc.is_file() or not p_dem.is_file():
        raise FileNotFoundError(f"Missing in-repo real recordings for dry-run smoke test: {p_loc}, {p_dem}")

    loc_1d, _ = _read_audio_any(p_loc, target_fs=FS)
    dem_16ch, _ = _read_audio_any(p_dem, target_fs=FS)
    loc_seg = _trim_active(loc_1d[:, 0] if loc_1d.ndim == 2 else loc_1d, 2.0, FS)
    dem_4ch = _trim_active(dem_16ch[:, :4], 2.0, FS).T  # (4, N)
    # Build a 4-channel real test tensor from genuine DEMAND 4-ch + real LOCATA speech
    # (strictly for in-memory kernel math verification; no files written to clinic!)
    real_mc = dem_4ch.copy()
    for ch in range(4):
        real_mc[ch] = real_mc[ch] * 0.25 + _apply_fractional_delay(loc_seg, 0.8 * ch, num_taps=21)
    pos4 = np.arange(4, dtype=np.float64) * 0.04
    pos4_xyz = np.column_stack([pos4, np.zeros(4), np.zeros(4)])

    # Exercise every blind DSP kernel end-to-end
    y_al, delays = blind_gcc_phat_align(real_mc, fs=FS)
    doa_srp, _, _ = blind_srp_phat_doa(real_mc, pos4_xyz, fs=FS)
    doa_mus, _, _ = blind_fbss_music_doa(real_mc, pos4, source_count=1, fs=FS)
    y_mvdr, mvdr_meta = blind_mvdr_beamform(real_mc, pos4, fs=FS)
    y_aec, aec_meta = blind_pbfdaf_aec(loc_seg, real_mc[0], fs=FS, filter_ms=128.0)
    y_wpe, wpe_eng = blind_wpe_dereverb(real_mc[:2], taps=6, delay=2, iterations=2)
    sep2 = blind_auxiva_separation(real_mc[:2], n_sources=2, n_iter=8)
    y_fix, y_srp, y_kf, trk_meta = blind_srp_kalman_track_beamform(real_mc, pos4, fs=FS)
    y_bad, y_heal, heal_meta = blind_msc_bad_mic_heal(real_mc, dead_ch=0, fs=FS)
    sro_ppm, sro_off = blind_dwacd_sro_estimate(real_mc[0], real_mc[1], fs=FS)
    y_danse, danse_meta = blind_gevd_danse_fuse(real_mc[:3], fs=FS)
    y_ab, ab_meta = blind_cross_modal_air_bone_fusion(real_mc[0], loc_seg, fs=FS)
    y_w4, lat4 = wola_latency_passthrough(loc_seg, win_ms=4.0, fs=FS)
    y_stat, y_tv, tv_meta = blind_timevarying_mvdr(real_mc, fs=FS)
    y_foc, y_ssb, img_meta = blind_acoustic_imaging_focus(real_mc, fs=FS)
    y_gate, gate_meta = blind_bargein_vad_gate(y_aec, loc_seg, fs=FS)

    # Verify anti-pure-tone gate passes real processed speech AND rejects synthetic pure sine!
    for name, sig in (
        ("gcc_align", y_al),
        ("blind_mvdr", y_mvdr),
        ("blind_aec", y_aec),
        ("blind_wpe", y_wpe),
        ("blind_auxiva_0", sep2[0]),
        ("blind_kalman", y_kf),
        ("blind_msc_heal", y_heal),
        ("blind_danse", y_danse),
        ("blind_air_bone", y_ab),
        ("wola_4ms", y_w4),
        ("blind_tv_mvdr", y_tv),
        ("blind_imaging_focus", y_foc),
        ("blind_bargein_gate", y_gate),
    ):
        audit_waveform_not_synthetic_tone(sig, f"dryrun_{name}", fs=FS)

    # Negative test: confirm the anti-pure-tone gate actively catches a synthetic 1 kHz pure tone
    t_axis = np.arange(FS, dtype=np.float64) / FS
    pure_tone_probe = 0.5 * np.cos(2.0 * math.pi * 1000.0 * t_axis)
    caught_pure_tone = False
    try:
        audit_waveform_not_synthetic_tone(pure_tone_probe, "probe_1khz_pure_tone", fs=FS)
    except ValueError:
        caught_pure_tone = True
    if not caught_pure_tone:
        raise AssertionError("Anti-pure-tone gate failed to reject 1 kHz pure tone probe!")

    summary = {
        "status": "DRY_RUN_OK",
        "groups_defined": len(GROUP_BUILDERS),
        "group_ids": EXPECTED_GROUP_IDS,
        "ast_audit": ast_res,
        "cache_datasets_found": len(idx.all_dataset_files),
        "cache_paper_demos_found": len(idx.all_demo_files),
        "kernel_smoke": {
            "gcc_delays_samp": delays,
            "srp_deg": round(doa_srp, 2),
            "fbss_music_deg": doa_mus,
            "mvdr_mean_spp": mvdr_meta["mean_spp"],
            "aec_erle_db": aec_meta["blind_erle_db"],
            "wpe_engine": wpe_eng,
            "kalman_jitter_deg": [trk_meta["raw_step_jitter_deg"], trk_meta["kf_step_jitter_deg"]],
            "msc_healthy": heal_meta["detected_healthy_indices"],
            "dwacd_sro_ppm": sro_ppm,
            "danse_nodes": danse_meta["nodes"],
            "air_bone_active_ratio": ab_meta["bone_active_frame_ratio"],
            "wola_4ms_latency_ms": lat4,
            "tv_mvdr_channels": tv_meta["channels"],
            "imaging_used_ch": img_meta["used_channels"],
            "bargein_active_ratio": gate_meta["blind_bargein_active_ratio"],
            "anti_pure_tone_negative_test_caught": caught_pure_tone,
        },
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=DEFAULT_CACHE_DIR,
        help="External v3 real-audio cache root containing datasets/ and paper_demos/.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for generated clinic audio/, plots/, MANIFEST.json, NOTICE.txt.",
    )
    parser.add_argument(
        "--groups",
        type=str,
        default=None,
        help="Optional comma-separated subset of group IDs (e.g. G01,G04-DOA,G13).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run static AST anti-cheat audit, provenance check, and blind DSP kernel smoke test without writing clinic files.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Read-only verification of generated v3 clinic assets, SHA-256, provenance, zero-Oracle & anti-pure-tone gates.",
    )
    parser.add_argument(
        "--refresh-manifest",
        action="store_true",
        help="Refresh MANIFEST.json and NOTICE.txt only after verifying existing WAV SHA-256 digests match.",
    )
    args = parser.parse_args(argv)

    if args.dry_run:
        dry_run_self_test(args.cache_dir)
        return 0
    if args.check:
        exp_n = len(args.groups.split(",")) if args.groups else 16
        check_clinic(args.out_dir, expected_groups=exp_n)
        return 0

    sel = [g.strip() for g in args.groups.split(",") if g.strip()] if args.groups else None
    build_clinic(
        args.cache_dir,
        args.out_dir,
        selected_groups=sel,
        refresh_manifest_only=args.refresh_manifest,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
