# Chapter Code Exercises and Audio Experiments

🌐 [简体中文](../research/05_exercises_and_audio.md) ｜ **English**

This manual organizes all **360 numbered pure-NumPy code exercises** (`E00-01`–`E17-13`), **1 open real-recording exercise** (`R01`), **32 published audio manifests (283 WAV files total)**, and the 17 end-to-end capstone problems in Appendix B in strict textbook chapter order, while cross-referencing the companion **12-group, 53-clip Real-Audio Clinic**, **7 browser interactive labs**, and **12 pure-NumPy teaching micro-toys**. The recommended workflow is: **derive on paper first → verify numerically with the script → listen side by side at fixed gain**.

## 1. Five-Minute Quickstart: Safe Listening and Verification Guide

Before playing any audio clip or reproducing numerical tables, keep these three conventions in mind:

1. **Safe volume and fixed gain**: Every audio group shares a single export gain (`common_export_gain`, keeping peaks at or below 0.8) with no per-file peak normalization or loudness matching, and autoplay is disabled on all web players. **Lower your device volume before listening** and hold it constant across files within a group; avoid boosting volume just to hear quiet residuals. Multi-channel WAVs (3/4/6/16 channels) may be downmixed by browsers, so inspect raw multi-channel files in Python when analyzing individual channels.
2. **Evidence boundaries across three audio classes**: The 283 WAV files fall into three distinct categories—① **261 mathematically synthetic control clips** (109 in the main manifest plus 152 across 29 chapter manifests) designed to isolate single algorithmic mechanisms rather than measure natural-speech intelligibility or subjective listening quality; ② **4 real synchronized recordings** (`R01`, DEMAND NRIVER, CC BY-SA 3.0) without clean speech truth, intended solely to verify real-field off-diagonal channel cross-terms; and ③ **18 isolated room-simulation white-noise clips** (Appendix B, `pyroomacoustics==0.10.0`) for paired DRR, $T_{20}$, and SRP-PHAT localization analysis.
3. **Three-layer numerical reconciliation**: Every manifest separates pre-quantization **analytical expectations**, **unquantized floating-point components**, and **read-back PCM16 metrics** (round-to-nearest-even without dithering or clipping, decoded by dividing by 32768). Exact 64-bit integer energy numerators $E$, denominators $D$, and full source hashes live in each `MANIFEST.json`; tables here report 3–4 significant digits for readability.

> **Audio Scope & Read-Only Verification Note**
>
> All audio generators share the read-only guard in [`io_contracts.py`](../io_contracts.py): passing `--check` recomputes every waveform in memory and verifies byte-for-byte hashes against disk manifests without modifying or overwriting existing assets. Problem statements and collapsible hints live under `#eXX-YY` in `chapters_en/*.md`, while complete step-by-step solutions for all 360 standard exercises live in the Layer 3 [standalone solution book](../../../../solutions/README_EN.md); this manual focuses on CLI entrypoints, key physical metrics, audio players, and reproduction boundaries.

Run these three starter commands from the repository root to execute the Chapter 0 math exercises, verify the main audio manifest in read-only mode, and run the full code-exercise unit suite:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
```

## 2. Master Index of All 360 Code Exercises (E00-01–E17-13) and 32 Audio Manifests

### 2.1 Exercise Entrypoint Index (Strict Textbook Chapter Order)

All 360 code exercises are distributed across 18 chapter scripts and 9 shared cross-chapter/topic modules (with stable IDs separate from Appendix B's Capstone Problems 1–17):

| Textbook Chapter | Exercise IDs (Count) | Primary CLI Entrypoints | Manual Section |
|---|---|---|---|
| Chapter 0: Mathematical Foundations | `E00-01`–`E00-16` (16) | [`chapter00_exercises.py`](../chapter00_exercises.py) | [§3](#3-chapter-0-mathematical-and-signal-analysis-foundations-e00-01e00-16-figs-8487-8889-116123) |
| Chapter 1: Problem Definition & Binaural Cues | `E01-01`–`E01-11` (11) | [`exercises_spatial.py`](../cross_chapter/exercises_spatial.py) (01–03); [`chapter01_experiments.py`](../../ch01/chapter01_experiments.py) (04–11) | [§4](#4-chapter-1-problem-definition-and-binaural-cues-e01-01e01-11-figs-1-9091) |
| Chapter 2: Acoustic Propagation & Signal Models | `E02-01`–`E02-20` (20) + `R01` | Cross-chapter spatial (01–08); [`chapter02_experiments.py`](../../ch02/chapter02_experiments.py) (09–20) | [§5](#chapter-02-exercises) |
| Chapter 3: Microphone Array Geometry | `E03-01`–`E03-18` (18) | Cross-chapter spatial (01–06); [`coarray_covariance_exercise.py`](../../ch03/coarray_covariance_exercise.py) (07); [`chapter03_experiments.py`](../../ch03/chapter03_experiments.py) (08–18) | [§6](#6-chapter-3-microphone-array-geometry-and-calibration-e03-01e03-18-figs-810-4647-93) |
| Chapter 4: Direction-of-Arrival (DOA) Estimation | `E04-01`–`E04-24` (24) | Cross-chapter spatial (01–07, 09–11); [`doa_resolution_trials.py`](../../ch04/doa_resolution_trials.py) (08); [`chapter04_experiments.py`](../../ch04/chapter04_experiments.py) (12–24) | [§7](#7-chapter-4-direction-of-arrival-doa-estimation-e04-01e04-24-figs-1114-28-4849-9495) |
| Chapter 5: Beamforming | `E05-01`–`E05-20` (20) | Cross-chapter spatial (01–04); [`chapter05_experiments.py`](../../ch05/chapter05_experiments.py) (05–17); [`binaural_beamforming_demo.py`](../../ch05/examples/binaural_beamforming_demo.py) (18–20) | [§8](#8-chapter-5-beamforming-e05-01e05-20-figs-1517-5051-68-9697) |
| Chapter 6: Acoustic Echo Cancellation (AEC) | `E06-01`–`E06-32` (32) | Cross-chapter enhancement (01–06, 11); [`aec_algorithm_minicases.py`](../../ch06/aec_algorithm_minicases.py) (07); [`aec_advanced_exercises.py`](../../ch06/aec_advanced_exercises.py) (08–10); [`aec_affine_projection_demo.py`](../../ch06/aec_affine_projection_demo.py) (21–24); [`chapter06_experiments.py`](../../ch06/chapter06_experiments.py) (12–20, 26–27, 29–32); APA/reference audio cores (25, 28) | [§9](#9-chapter-6-acoustic-echo-cancellation-aec-e06-01e06-32-figs-1819-2527-3134-5253-69-98-124) |
| Chapter 7: Dereverberation & WPE | `E07-01`–`E07-21` (21) | Cross-chapter enhancement (01–07); [`chapter07_experiments.py`](../../ch07/chapter07_experiments.py) (08–21) | [§10](#10-chapter-7-dereverberation-and-wpe-e07-01e07-21-figs-20-23-54-70-99100) |
| Chapter 8: Multi-Channel Speech Separation | `E08-01`–`E08-27` (27) | Cross-chapter enhancement (01–09); [`chapter08_experiments.py`](../../ch08/chapter08_experiments.py) (10–27) | [§11](#11-chapter-8-multi-channel-speech-separation-e08-01e08-27-figs-3738-55-71-101103) |
| Chapter 9: Acoustic Source Tracking | `E09-01`–`E09-23` (23) | Cross-chapter enhancement/time (01–05, 07–09); [`tracking_crossing_dropout_demo.py`](../../ch09/tracking_crossing_dropout_demo.py) (06); [`chapter09_experiments.py`](../../ch09/chapter09_experiments.py) (10–23) | [§12](#12-chapter-9-acoustic-source-tracking-e09-01e09-23-figs-21-39-56-72-104105-125) |
| Chapter 10: Real-Time Engineering & Recovery | `E10-01`–`E10-28` (28) | Cross-chapter engineering/time (01–12, 14–17); [`spectral_subtraction_demo.py`](../../ch10/spectral_subtraction_demo.py) (13); [`chapter10_experiments.py`](../../ch10/chapter10_experiments.py) (18–28) | [§13](#13-chapter-10-real-time-engineering-and-fault-recovery-e10-01e10-28-figs-22-24-35-40-5758-73-106107) |
| Chapter 11: System Integration & Selection | `E11-01`–`E11-22` (22) | Cross-chapter engineering/time (01–09); [`chapter11_experiments.py`](../../ch11/chapter11_experiments.py) (10–22) | [§14](#14-chapter-11-system-integration-and-selection-decisions-e11-01e11-22-figs-4142-59-74-108) |
| Chapter 12: Acoustic Imaging & Diagnosis | `E12-01`–`E12-18` (18) | [`chapter12_exercises.py`](../../ch12/chapter12_exercises.py) | [§15](#15-chapter-12-acoustic-imaging-and-noise-diagnosis-e12-01e12-18-figs-6264-75-109110) |
| Chapter 13: Distributed Wireless Arrays | `E13-01`–`E13-21` (21) | [`chapter13_exercises.py`](../../ch13/chapter13_exercises.py) | [§16](#16-chapter-13-distributed-wireless-microphone-arrays-e13-01e13-21-figs-6567-111112) |
| Chapter 14: Spatial & Wearable Arrays | `E14-01`–`E14-16` (16) | [`chapter14_exercises.py`](../../ch14/chapter14_exercises.py) | [§17](#17-chapter-14-spatial-sound-fields-and-wearable-arrays-e14-01e14-16-figs-7679-113114) |
| Chapter 15: Target Extraction & Diarization | `E15-01`–`E15-15` (15) | [`chapter15_exercises.py`](../../ch15/chapter15_exercises.py) | [§18](#18-chapter-15-conditioned-target-extraction-and-diarization-e15-01e15-15-figs-8083-115-126) |
| Appendix A: Symbols, Pitfalls & WLS | `E16-01`–`E16-15` (15) | Cross-chapter engineering/spatial (01–05); [`appendix_a_experiments.py`](../../appendix_a/appendix_a_experiments.py) (06–15) | [§19](#19-appendix-a-notation-numerical-pitfalls-and-weighted-least-squares-e16-01e16-15-figs-4344-60) |
| Appendix B: Room Sim, Aggregation & Capstone | `E17-01`–`E17-13` (13) + Capstone 1–17 | Cross-chapter engineering (01); [`interpolation_exercise.py`](../../appendix_b/interpolation_exercise.py) (02); [`appendix_b_experiments.py`](../../appendix_b/appendix_b_experiments.py) (03–13) | [§20](#appendix-b-exercises) |

> Shared cross-chapter entrypoints: [`spatial_precision_exercises.py`](../cross_chapter/spatial_precision_exercises.py) (`E02-07`, `E04-10`, `E05-03`), [`spatial_model_exercises.py`](../cross_chapter/spatial_model_exercises.py) (`E02-08`, `E04-11`, `E05-04`, `E16-05`), [`exercises_enhancement.py`](../cross_chapter/exercises_enhancement.py), [`enhancement_step_exercises.py`](../cross_chapter/enhancement_step_exercises.py) (`E06-11`, `E07-06`, `E08-07`, `E08-08`), [`enhancement_structure_exercises.py`](../cross_chapter/enhancement_structure_exercises.py) (`E07-07`, `E08-09`, `E09-09`), [`tracking_time_exercises.py`](../cross_chapter/tracking_time_exercises.py) (`E09-07`, `E09-08`, `E10-15`, `E11-08`), [`exercises_engineering.py`](../cross_chapter/exercises_engineering.py), and [`engineering_boundary_exercises.py`](../cross_chapter/engineering_boundary_exercises.py) (`E10-16`, `E10-17`, `E11-09`). For the script index covering all **220 numbered figures** (including `Fig 29` and `Fig 181`–`Fig 182` in `00_overview.md`, `Fig 127`–`Fig 128` and `Fig 183` in `00a_quickstart.md`, 54 pedagogical intuition figures `fig127`–`fig180`, and 40 v2.0 intuition/mechanism figures `fig181`–`fig220`), see [Source Reproduction §3](04_source_reproduction.md).

### 2.2 Master Index of 32 Audio Manifests and 283 WAV Files

| Manifest Group | Manifests | WAVs | Read-Only Verification Command |
|---|---:|---:|---|
| Main manifest ([`ch00/audio/MANIFEST.json`](../audio/MANIFEST.json), 27 chapter-filed groups) | 1 | 109 | `.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check` |
| Chapters 1–5 dedicated manifests (`binaural`, `spectral`, `stft`, `sweep`, `baseline`, `geometry`, `focus`, `reflection`, `binaural_beamforming`, `derivative`, `phase`) | 11 | 44 | Per-chapter `generate_*` / `binaural_beamforming_demo` with `--check` |
| Chapters 6–11 dedicated manifests (`apa`, `reference`, `delay`, `mint`, `css`, `gss`, `mask`, `moving`, `tracking`, `channel`, `noise`, `scenario`) | 12 | 64 | Per-chapter `generate_*` / `mint_teaching_demo` / `gss_teaching_demo` / `mask_representation_demo` / `chapter09_tracking_audio` / `moving_source_audio` with `--check` |
| Chapters 12–15 & Appendix A/B synthetic manifests (`imaging`, `distributed`, `wearable`, `tse`, `weighted`, `response`) | 6 | 44 | Per-chapter `generate_*` with `--check` |
| Real synchronized recording `R01` ([`ch02/real_audio/MANIFEST.json`](../../ch02/real_audio/MANIFEST.json)) | 1 | 4 | `.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check` |
| Isolated room simulation ([`appendix_b/room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json)) | 1 | 18 | `.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py` |
| **Total** | **32** | **283** | — |

> **Companion Real-Audio Clinic, 7 Browser Labs & 12 Micro-Toys**: Alongside the 32 published manifests (283 WAVs) above, [`assets/real_audio_clinic/MANIFEST.json`](../../../../assets/real_audio_clinic/MANIFEST.json) maintains **12 groups of 53 real-audio diagnostic WAVs** (plus 53 waveform/spectrogram WebPs; read-only check `.venv/bin/python scripts/make_real_audio_clinic.py --check`), [`assets/readme/lab/README_EN.md`](../../../../assets/readme/lab/README_EN.md) hosts **7 zero-install browser interactive labs** (`array-lab`, `doa-lab`, `aec-lab`, `wpe-lab`, `separation-lab`, `tracking-lab`, `pipeline-lab`; read-only checks `.venv/bin/python scripts/labs/build_labs.py --check` and `node assets/readme/lab/export-lab.mjs --check`), and [`micro_toys/README_EN.md`](../../../../micro_toys/README_EN.md) provides **12 pure-NumPy teaching micro-toys** (`toy01`–`toy12`; unit suite `.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v`).

<a id="math-foundations-exercises"></a>

## 3. Chapter 0: Mathematical and Signal Analysis Foundations (E00-01–E00-16, Figs 84–87, 88–89, 116–123)

[Chapter 0](../../../../chapters_en/00_math-foundations.md) consolidates the geometry, complex phasors, time–frequency transforms, subspace linear algebra, complex constrained optimization, statistical estimation, and acoustic special functions used throughout the book into 16 pure-NumPy exercises (no WAVs, no external dependencies), backed by numerical figures `Fig 84`–`Fig 87` ([`make_math_figures.py`](../../../../scripts/make_math_figures.py)), conceptual diagrams `Fig 88`–`Fig 89`, `Fig 116`–`Fig 123` ([`make_concept_figures.py`](../../../../scripts/make_concept_figures.py)), and pedagogical intuition figures `Fig 129`–`Fig 133` ([`make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py); `Figs 89, 117, 119, 121–122` and pedagogical intuition figures `Fig 179`–`Fig 180` appear in [Appendix C](../../../../chapters_en/18_appendix-advanced-math.md)).

| Exercise ID | Core Function ([`chapter00_math.py`](../core/chapter00_math.py)) | Verified Mathematical Property |
|---|---|---|
| `E00-01` | `spherical_and_fresnel_geometry_example` | Spherical/AES69 coordinate conversions, direction cosines, and second-order Fresnel range approximation |
| `E00-02` | `so3_rotation_matrix_composition_example` | 3D orthogonal $\mathrm{SO}(3)$ rotation composition, norm-preserving inverse, and rigid-body mapping |
| `E00-03` | `phasor_delay_and_decibel_budget_example` | Complex phasor superposition, microsecond delay phase slope, and amplitude/power dB conversions |
| `E00-04` | `dft_parseval_and_zero_padded_conv_example` | Unitary DFT Parseval energy identity, circular wraparound aliasing, and zero-padded linear convolution |
| `E00-05` | `stft_cola_window_reconstruction_example` | Periodic Hann and square-root Hann COLA/WOLA exact synthesis reconstruction |
| `E00-06` | `orthogonal_projection_and_four_subspaces_example` | Complex column-space orthogonal projection, Hermitian idempotence, and four fundamental subspaces |
| `E00-07` | `svd_condition_and_tikhonov_loading_example` | SVD 2-norm condition number, ill-conditioned noise amplification, and Tikhonov diagonal loading |
| `E00-08` | `woodbury_and_schur_complement_example` | Sherman–Morrison–Woodbury identity, rank-1 RLS update, and block Schur complement |
| `E00-09` | `rayleigh_quotient_and_gev_diagonalization_example` | Hermitian Rayleigh quotient bounds, generalized eigenvalues (GEV), and whitening congruence |
| `E00-10` | `vec_kronecker_and_khatri_rao_example` | Column-major `vec` identity, Kronecker spectrum, and Khatri–Rao diagonal covariance identity |
| `E00-11` | `wirtinger_lagrange_mvdr_and_lcmv_example` | Wirtinger conjugate-calculus verification and closed-form complex MVDR / LCMV Lagrange solutions |
| `E00-12` | `nnls_kkt_and_mm_reweighted_l1_example` | Active-set NNLS KKT complementarity and monotone majorization–minimization (MM) upper-bound descent |
| `E00-13` | `proper_complex_gaussian_and_crlb_example` | Circularly symmetric proper complex Gaussian pseudo-covariance, real-bin exception, and scalar TDOA CRLB |
| `E00-14` | `wiener_orthogonality_and_kalman_joseph_example` | Linear MMSE Wiener orthogonality principle and numerically symmetric Joseph-form Kalman update |
| `E00-15` | `hungarian_bipartite_assignment_example` | Permutation-invariant cost matrices, greedy counterexample, and globally optimal Hungarian assignment |
| `E00-16` | `bessel_legendre_and_spherical_harmonics_example` | Cylindrical/spherical Bessel recurrence, odd-order Legendre orthogonality, and spherical-harmonic addition theorem |

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python scripts/make_math_figures.py
```

## 4. Chapter 1: Problem Definition and Binaural Cues (E01-01–E01-11, Figs 1, 90–91)

[Chapter 1](../../../../chapters_en/01_problem-definition.md) provides 11 exercises and 3 audio groups (14 WAVs): `E01-01` correlated noise and array averaging gain, `E01-02` amplitude vs. power scaling, `E01-03` unequal-variance optimal weighting, `E01-04` finite-record signal–noise cross-term, `E01-05` one-sample alignment mismatch (audio in [this manual, §5.2](#fractional-delay-audio)), `E01-06` rigid-sphere Woodworth ITD, `E01-07` second-order mixture decomposition, `E01-08` binaural ITD/ILD cues, `E01-09` fixed-response white-noise gain (WNG), `E01-10` direction-dependent spectral weighting, and `E01-11` MEMS dBA SNR pitfalls and differential low-frequency self-noise budget. Accompanied by `Fig 1`, conceptual diagrams `Fig 90`–`Fig 91`, and pedagogical intuition figures `Fig 134`–`Fig 135`, `Fig 184`–`Fig 185`.

### 4.1 Delay Alignment and Equal-Weight Averaging (Main Manifest 5 WAVs; E01-01, E01-05, E04-01)

Two channels receive the same amplitude-modulated harmonic tone with channel 1 delayed by 3 samples ($187.5\,\mu\mathrm{s}$) relative to channel 2 plus independent noise ($\sigma = 0.07$). Delaying channel 2 by 3 samples before averaging restores the coherent target; scoring excludes the 3-sample startup transient.

- [Delayed Target Reference](../../ch01/audio/spatial_reference.wav)
- [Two-Channel Array Input](../../ch01/audio/spatial_array.wav)
- [Single-Microphone Input](../../ch01/audio/spatial_mic1.wav)
- [Unaligned Average](../../ch01/audio/spatial_unaligned.wav)
- [Aligned Average](../../ch01/audio/spatial_aligned.wav)

### 4.2 Binaural ITD, ILD, and Conflicting Cues (Dedicated Manifest 5 WAVs; E01-08)

Five 16 kHz stereo four-tone clips (500/800/1300/2400 Hz, left channel first, common gain 1) combine an 8-sample left delay ($+500\,\mu\mathrm{s}$) and `0.5` amplitude scaling ($\pm 6.02\,\mathrm{dB}$) to isolate single, reinforcing, and conflicting cues; listen on headphones preserving left/right separation. Full cross-correlation curves and PCM metrics live in [`binaural_audio/MANIFEST.json`](../../ch01/binaural_audio/MANIFEST.json).

| File | Left Delay | L/R Gains | Analytical ITD / ILD | Read-Back PCM ITD / ILD |
|---|---:|---|---|---|
| [In-Phase Equal Reference](../../ch01/binaural_audio/reference.wav) | 0 samples | `1, 1` | `0 μs` / `0 dB` | `0 samples` / `0.00 dB` |
| [ITD Only](../../ch01/binaural_audio/itd_only.wav) | 8 samples | `1, 1` | `+500 μs` / `0 dB` | `8 samples` / `0.00 dB` |
| [ILD Only](../../ch01/binaural_audio/ild_only.wav) | 0 samples | `0.5, 1` | `0 μs` / `+6.02 dB` | `0 samples` / `+6.02 dB` |
| [Reinforcing ITD + ILD](../../ch01/binaural_audio/consistent.wav) | 8 samples | `0.5, 1` | `+500 μs` / `+6.02 dB` | `8 samples` / `+6.02 dB` |
| [Conflicting ITD vs. ILD](../../ch01/binaural_audio/conflicting.wav) | 8 samples | `1, 0.5` | `+500 μs` / `−6.02 dB` | `8 samples` / `−6.02 dB` |

### 4.3 Direction-Dependent Spectral Shaping and Source-Spectrum Weighting (Dedicated Manifest 4 WAVs; E01-10)

Two synthetic short FIRs $h_L=[1,0.5]$ and $h_R=[1,-0.5]$ produce per-frequency ILDs of $-8.24\,\mathrm{dB}$ at 1 kHz and $+8.24\,\mathrm{dB}$ at 7 kHz (both with IPD $+27.0^\circ$).

Driven by an equal-amplitude 1/7 kHz source, the wideband ILD is `0.00 dB`; switching to a low-frequency-tilted source `(0.12, 0.04)` shifts wideband PCM ILD to **`−5.90 dB`** (left mean square `0.0159` vs. right `0.00409`). Per-bin complex ratios cancel the source spectrum, whereas wideband ILD depends strongly on spectral weighting; see [`spectral_audio/MANIFEST.json`](../../ch01/spectral_audio/MANIFEST.json).

| Condition | Mono Source | Stereo Synthetic Response Output |
|---|---|---|
| Equal-amplitude two-tone | [flat_source.wav](../../ch01/spectral_audio/flat_source.wav) | [flat_stereo.wav](../../ch01/spectral_audio/flat_stereo.wav) |
| Tilted source spectrum | [tilted_source.wav](../../ch01/spectral_audio/tilted_source.wav) | [tilted_stereo.wav](../../ch01/spectral_audio/tilted_stereo.wav) |

```bash
.venv/bin/python -m codes.chapters.ch01.chapter01_experiments
.venv/bin/python -m codes.chapters.ch01.examples.generate_binaural_cues --check
.venv/bin/python -m codes.chapters.ch01.examples.generate_spectral_cues --check
```

<a id="chapter-02-exercises"></a>

## 5. Chapter 2: Acoustic Propagation and Array Signal Models (E02-01–E02-20 & R01, Figs 2–7, 45, 92)

[Chapter 2](../../../../chapters_en/02_basics-signal-model.md) contains 20 code exercises and 5 audio groups (19 WAVs), paired with `Fig 2`–`Fig 7`, `Fig 45`, conceptual diagram `Fig 92`, and pedagogical intuition figures `Fig 136`–`Fig 137`, `Fig 186`–`Fig 187`:

- **Fundamentals & cross-chapter exercises**: `E02-01` STFT frame count, `E02-02` Hermitian covariance symmetry, `E02-03` boundary reconstruction, `E02-04` effective recursive weights, `E02-05` recursive startup bias, `E02-06` global weight scaling, `E02-07` forgetting-factor physical time constant, `E02-08` one-sided power spectrum scaling.
- **Acoustic model step-by-step exercises**: `E02-09` spherical vs. plane-wave response, `E02-10` 3D directivity index DI, `E02-11` EDC and time axis (decay audio in [this manual, §10.2](#decay-drr-audio)), `E02-12` 4-point STFT, `E02-13` single-reflection convolution, `E02-14` finite-window convolution vs. multiplicative transfer approximation, `E02-15` spatially white noise still requires signal–noise uncorrelatedness, `E02-16` periodic Hann coherent amplitude gain $G=1/2$ and power gain $U=3/8$, `E02-17` known-excitation sweep deconvolution, `E02-18` endpoint-valid yet inconsistent one-sided STFT spectrum (WOLA projection relative residual `1/2`), `E02-19` 3D spherical vs. 2D cylindrical diffuse coherence zeros, `E02-20` windowed-sinc fractional delay vs. linear interpolation.

### 5.1 R01: Spatial Channel Cross-Terms in Real 16-Mic River Recordings (Dedicated Manifest 4 WAVs)

This exercise extracts the first 10 s (`[0, 160000)`) of the 16 kHz [DEMAND v1.0](https://zenodo.org/records/1227121) NRIVER scene (16-microphone 5 cm staggered array, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)). Attribution, license, and hashes live in [`ATTRIBUTION.txt`](../../ch02/real_audio/ATTRIBUTION.txt), [`LICENSE.txt`](../../ch02/real_audio/LICENSE.txt), and [`MANIFEST.json`](../../ch02/real_audio/MANIFEST.json).

Zero-delay equal-weight averaging across uncalibrated channels 1–2 and 1–16 yields actual digital powers $P_{\mathrm{PCM}}$ that exceed the diagonal-only prediction $P_{\mathrm{diag}}$ by **`+0.727 dB`** and **`+4.215 dB`** (spanning `0.25–2.36 dB` and `2.23–9.40 dB` across ten consecutive 1 s blocks). Off-diagonal spatial cross-terms are clearly non-negligible in real sound fields; because no clean speech reference exists, lower power does not imply SNR gain.

| Statistic (Full-Scale Digital Squared Amplitude) | 2-Channel Mean | 16-Channel Mean |
|---|---:|---:|
| Diagonal prediction $P_{\mathrm{diag}}$ | $5.65\times 10^{-6}$ | $6.86\times 10^{-7}$ |
| Cross-term contribution | $1.03\times 10^{-6}$ | $1.12\times 10^{-6}$ |
| Read-back WAV power $P_{\mathrm{PCM}}$ | $6.68\times 10^{-6}$ | $1.81\times 10^{-6}$ |
| $10\log_{10}(P_{\mathrm{PCM}}/P_{\mathrm{diag}})$ (dB) | `+0.727` | `+4.215` |

- [16-Channel Synchronized Input (download for Python analysis)](../../ch02/real_audio/demand_nriver_16ch_10s.wav)
- [Channel 1 Baseline](../../ch02/real_audio/demand_nriver_ch01_10s.wav)
- [2-Channel Zero-Delay Mean](../../ch02/real_audio/demand_nriver_mean02_10s.wav)
- [16-Channel Zero-Delay Mean](../../ch02/real_audio/demand_nriver_mean16_10s.wav)

<a id="fractional-delay-audio"></a>

### 5.2 One-Sample Alignment Error and Linear Fractional-Delay Distortion (Main Manifest 8 WAVs; E01-05, E02-20, E17-02)

**One-sample target misalignment (`E01-05`).** Averaging a 1 kHz / 4 kHz two-tone when channel 2 lags by 1 sample ($62.5\,\mu\mathrm{s}$) reduces amplitudes to `0.981` (`-0.169 dB`) at 1 kHz and `0.707` (`-3.01 dB`) at 4 kHz, illustrating sharper high-frequency sensitivity to delay errors:

- [One-Sample Delayed Target Reference](../../ch02/audio/alignment_reference.wav)
- [Channel-2 One-Sample Lagged Input](../../ch02/audio/alignment_array.wav)
- [Unaligned Average](../../ch02/audio/alignment_unaligned.wav)
- [Aligned Average](../../ch02/audio/alignment_aligned.wav)

**Two-point linear fractional-delay roll-off (`E17-02`, `E02-20`, `Fig 36`).** Applying `[0.5, 0.5]` linear interpolation once and twice to a 500/6000 Hz two-tone drops the 6 kHz amplitude ratio to `0.383` and `0.146` (vs. `0.995` and `0.990` at 500 Hz); compare signals paired at equal delay rather than subtracting half-sample and one-sample outputs directly:

- [Ideal Half-Sample Delay](../../ch02/audio/interpolation_ideal_half.wav)
- [Single Linear Half-Sample Interpolation](../../ch02/audio/interpolation_linear_half.wav)
- [Ideal One-Sample Delay](../../ch02/audio/interpolation_ideal_one.wav)
- [Double Linear Half-Sample Interpolation](../../ch02/audio/interpolation_linear_twice.wav)

<a id="finite-window-stft-audio"></a>

### 5.3 Finite-Window STFT Convolution Approximation (Dedicated Manifest 3 WAVs; E02-14, Fig 45)

![Fig 45 Six-point comparison between finite-window framewise STFT multiplication and exact linear convolution](../../../../figures_en/fig45_stft_convolution.png)

Passing an intermittent four-tone source (440/997/1733/2819 Hz) through a 20 ms sparse reflection FIR under 512-point Hann / 128-hop WOLA achieves a float unmodified roundtrip max error of $8.3\times 10^{-17}$, yet framewise multiplicative transfer leaves a PCM relative error energy of **`0.179`** against exact linear convolution (unmodified control `0.201`), showing cross-frame/cross-band coupling ignored by the narrowband model. See [`stft_audio/MANIFEST.json`](../../ch02/stft_audio/MANIFEST.json).

- [Unmodified STFT Roundtrip](../../ch02/stft_audio/stft_roundtrip.wav)
- [Exact Time-Domain Convolution Reference](../../ch02/stft_audio/full_convolution.wav)
- [Framewise Multiplicative Approximation](../../ch02/stft_audio/framewise_mtf.wav)

<a id="sweep-deconvolution-audio"></a>

### 5.4 Known Exponential Sweep Deconvolution with Tail Truncation and Quantization (Dedicated Manifest 4 WAVs; E02-17)

A 100–6000 Hz exponential sweep through a two-tap path ($h[0]=0.8,\,h[160]=0.25$) generates complete 32160-sample, noisy, and zero-truncated observations inverted at 65536 points ($\varepsilon=\rho\max|U|^2$). Noise-free unregularized float inversion reaches $1.4\times 10^{-23}$ error, yet independent PCM16 quantization jumps error to **`0.423`** (with 99% energy outside the 161-sample true support), and tail truncation jumps to `301`; raising $\rho$ suppresses noise amplification at the cost of bias. Full 24-row metrics live in [`sweep_audio/MANIFEST.json`](../../ch02/sweep_audio/MANIFEST.json).

| Observation Condition | $\rho=0$ (Float / PCM) | $\rho=10^{-8}$ (Float / PCM) | $\rho=10^{-6}$ (Float / PCM) | $\rho=10^{-4}$ (Float / PCM) |
|---|---:|---:|---:|---:|
| Complete observation | `1.37e-23` / `0.423` | `0.131` / `0.133` | `0.218` / `0.218` | `0.247` / `0.247` |
| Additive output noise | `1.07e+5` / `6.60e+4` | `62.9` / `66.4` | `0.413` / `0.414` | `0.249` / `0.249` |
| Zero-truncated tail | `290` / `301` | `1.15` / `1.16` | `0.264` / `0.264` | `0.253` / `0.253` |

- [Known Sweep Excitation](../../ch02/sweep_audio/sweep_source.wav)
- [Complete Propagation Output](../../ch02/sweep_audio/sweep_complete.wav)
- [Post-Propagation Noisy Output](../../ch02/sweep_audio/sweep_noisy.wav)
- [Zero-Truncated Tail Output](../../ch02/sweep_audio/sweep_cut.wav)

```bash
.venv/bin/python -m codes.chapters.ch02.chapter02_experiments
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_stft_convolution --check
.venv/bin/python -m codes.chapters.ch02.examples.generate_sweep_audio --check
```

## 6. Chapter 3: Microphone Array Geometry and Calibration (E03-01–E03-18, Figs 8–10, 46–47, 93)

[Chapter 3](../../../../chapters_en/03_array-geometry.md) contains 18 exercises and 4 audio groups (17 WAVs), paired with `Fig 8`–`Fig 10`, `Fig 46`–`Fig 47`, conceptual diagram `Fig 93`, and pedagogical intuition figures `Fig 138`–`Fig 140`, `Fig 188`–`Fig 191`:

- **Geometry & coarray exercises**: `E03-01` difference-set redundancy, `E03-02` endfire angular error sensitivity, `E03-03` 3D direction cosines, `E03-04` near-/far-field boundary, `E03-05` complex channel-gain calibration, `E03-06` two-direction gain recovery vs. single-direction non-identifiability, `E03-07` 3-mic `{0,1,3}` to 4×4 virtual Toeplitz coarray (and single-snapshot PSD counterexample), `E03-08` full-phase spatial aliasing, `E03-09` mutual-coupling noise amplification, `E03-10` complex gain least squares, `E03-11` coprime array holes, `E03-17` rigid-sphere baffle scattering aperture bias, `E03-18` MEMS gasket acoustic leak high-pass pole mismatch.
- **Calibration & identifiability topics**: `E03-12` two-mic differential gain mismatch, `E03-13` noisy-reference least-squares attenuation bias (`1.6` vs. true `2.0`), `E03-14` near-coplanar full-rank conditioning blow-up ($h=0.4\,\mathrm{mm}$ turns a $1\,\mu\mathrm{s}$ delay perturbation into $\hat u_z = 0.00853$, violating the unit-sphere norm), `E03-15` 6-mic UCA multi-frequency disambiguation, `E03-16` four-direction joint baseline and electronic-delay calibration.

<a id="polarity-calibration-audio"></a>

### 6.1 Inverted Polarity and First-Order Differential Gain Mismatch (Main Manifest 8 WAVs; E03-12, E10-09)

**Polarity inversion cancellation (`E10-09`).** Directly averaging $x_1=s$ and $x_2=-0.9s$ leaves only $0.05s$, dropping **`−25.58 dB`** below the polarity-corrected average $0.95s$:

- [Polarity Target Reference](../../ch03/audio/polarity_reference.wav)
- [Inverted-Channel Two-Mic Input](../../ch03/audio/polarity_array.wav)
- [Uncorrected Average](../../ch03/audio/polarity_uncorrected.wav)
- [Polarity-Corrected Average](../../ch03/audio/polarity_corrected.wav)

**Two-mic first-order differential 1% gain mismatch (`E03-12`).** With 1 cm spacing and rear-mic gain `1.01`, the front 1 kHz target barely shifts (`0.0916` vs. ideal `0.0911`), yet the rear 1.6 kHz null degrades from `0` to `0.0025` (`-40 dB` relative to a single mic)—demonstrating that a 1% gain mismatch caps null depth even when the target sounds unchanged:

- [Two-Channel Input (Rear Gain 1.01)](../../ch03/audio/dma_calibration_array.wav)
- [Ideal Differential Target Reference](../../ch03/audio/dma_calibration_target.wav)
- [Uncalibrated Differential Output](../../ch03/audio/dma_calibration_mismatch.wav)
- [True-Gain Calibrated Differential Output](../../ch03/audio/dma_calibration_corrected.wav)

### 6.2 Multi-Frequency Phase Disambiguation and Known-Direction Baseline Calibration (Dedicated Manifests 9 WAVs; E03-15, E03-16)

**6-mic UCA 4/8 kHz multi-frequency disambiguation (`E03-15`, `Fig 47`).** Synthesized at 32 kHz continuous propagation, directions $\vec u$ and $\vec v$ share identical relative steering at 8 kHz (residual $\approx 3.9\times 10^{-9}$), while 4 kHz elevates the wrong direction's normalized residual to **`0.889`** (theoretical `8/9`), uniquely identifying the source after canceling the common amplitude; see [`geometry_audio/MANIFEST.json`](../../ch03/geometry_audio/MANIFEST.json):

- [Array-Center Two-Tone Reference](../../ch03/geometry_audio/geometry_reference.wav)
- [Direction u Six-Channel Observation](../../ch03/geometry_audio/geometry_u.wav)
- [Direction v Six-Channel Observation](../../ch03/geometry_audio/geometry_v.wav)

**Four-direction joint baseline and electronic-delay calibration (`E03-16`).** A 500 Hz source with baseline `(4, 3, 2) cm` and fixed `+20 μs` electronic delay on channel 1 is calibrated along `+x, -x, +y, +z` and validated on a fifth held-out direction (ideal delay `-119.94 μs`); four co-elevation directions cause rank deficiency. See [`baseline_audio/MANIFEST.json`](../../ch03/baseline_audio/MANIFEST.json):

- [500 Hz Source](../../ch03/baseline_audio/baseline_source.wav)
- [+x Training Observation](../../ch03/baseline_audio/baseline_train_px.wav)
- [−x Training Observation](../../ch03/baseline_audio/baseline_train_nx.wav)
- [+y Training Observation](../../ch03/baseline_audio/baseline_train_py.wav)
- [+z Training Observation](../../ch03/baseline_audio/baseline_train_pz.wav)
- [Held-Out Direction Observation](../../ch03/baseline_audio/baseline_heldout.wav)

```bash
.venv/bin/python -m codes.chapters.ch03.chapter03_experiments
.venv/bin/python -m codes.chapters.ch03.coarray_covariance_exercise
.venv/bin/python -m codes.chapters.ch03.examples.generate_geometry_audio --check
.venv/bin/python -m codes.chapters.ch03.examples.generate_baseline_audio --check
```

## 7. Chapter 4: Direction-of-Arrival (DOA) Estimation (E04-01–E04-24, Figs 11–14, 28, 48–49, 94–95)

[Chapter 4](../../../../chapters_en/04_doa-estimation.md) contains 24 exercises and 4 audio groups (14 WAVs), paired with `Fig 11`–`Fig 14`, `Fig 28`, `Fig 48`–`Fig 49`, conceptual diagrams `Fig 94`–`Fig 95`, and pedagogical intuition figures `Fig 141`–`Fig 144`, `Fig 192`–`Fig 195`:

- **Localization fundamentals & resolution**: `E04-01` delay sign convention, `E04-02` coherent-source rank drop, `E04-03` grating-lobe aliasing, `E04-04` spatial smoothing, `E04-05` MDL source-count estimation, `E04-06` 200-trial narrowband MDL boundary study (snapshot count, coherent sources, and colored noise), `E04-07` four-mic fractional-sample alignment, `E04-08` 200-trial Bartlett/Capon/MUSIC two-source resolution with Wilson intervals, `E04-09` LS-ESPRIT (ideal `30°` vs. perturbed `28.90°`), `E04-10` TDOA cycle closure and shared-reference error propagation, `E04-11` colored-noise whitened MUSIC.
- **Subspace, near-field & direct-path topics**: `E04-12` direct-sum SRP and near-field grid, `E04-13` ESPRIT basis invariance and branch sign, `E04-14` correlated-TDOA one-step GLS update, `E04-15` local delay CRLB, `E04-16` pure-tone phase aliasing vs. broadband constraint, `E04-17` non-unitary focusing noise coloring (`Fig 48`), `E04-18` unitary permutation broadband focusing restoring rank 2 (`Fig 49`), `E04-19` 3-mic analytical root-MUSIC double roots, `E04-20` coherent reflection rank-1 finite false peak, `E04-21` first-CTF ratio vs. full-path transfer ratio, `E04-22` UCA Bessel phase-mode ESPRIT, `E04-23` blind dual-mic coherent-to-diffuse ratio (CDR) gating, `E04-24` $\ell_1$ off-grid sparse mismatch and SELD $F_{20^\circ}$ coupling.

### 7.1 Four-Mic Fractional Alignment and Pure-Tone vs. Broadband Disambiguation (Main Manifest 6 WAVs; E04-07, E04-16)

**Four-mic fractional-sample alignment (`E04-07`).** For a 4 cm ULA receiving a $30^\circ$ wavefront (`-0.933`-sample inter-mic lag), geometric alignment reduces steady-state MSE from **`4.22×10⁻³`** to **`8.22×10⁻⁵`**:

- [Noise-Free Mic-1 Reference](../../ch04/audio/fractional_reference.wav)
- [Four-Mic Array Input](../../ch04/audio/fractional_array.wav)
- [Unaligned Average](../../ch04/audio/fractional_unaligned.wav)
- [Geometrically Aligned Average](../../ch04/audio/fractional_aligned.wav)

**2 kHz pure-tone alias vs. 365-bin broadband disambiguation (`E04-16`).** At 20 cm spacing with true lag `+2` samples ($+12.4^\circ$), a 2 kHz pure tone also scores `1.000` at the aliased lag `-6` samples ($-40.0^\circ$), whereas a 312.5–6000 Hz broadband multisine suppresses the wrong candidate to **`−0.0443`**:

- [Pure 2 kHz Two-Channel Audio](../../ch04/audio/doa_ambiguity_tone.wav)
- [Broadband Multisine Two-Channel Audio](../../ch04/audio/doa_ambiguity_broadband.wav)

### 7.2 Known Unitary Focusing and Coherent-Reflection Finite False Peak (Dedicated Manifests 8 WAVs; E04-18, E04-20)

**1/3 kHz known unitary focusing restoring rank 2 (`E04-18`, `Fig 49`).** Two coherent sources yield rank-1 PCM covariances at single frequencies and under unfocused pooling (eigenvalues `[0, 0, 0, 8.00]`); focusing 3 kHz via the known element permutation `[0, 3, 2, 1]` restores rank 2 (`[0, 0, 4.00, 4.00]`). See [`focus_audio/MANIFEST.json`](../../ch04/focus_audio/MANIFEST.json):

- [Mono Source Reference](../../ch04/focus_audio/focus_reference.wav)
- [4-Sample Delayed Source 2](../../ch04/focus_audio/focus_delayed_source.wav)
- [Unfocused Four-Channel Observation](../../ch04/focus_audio/focus_array.wav)
- [Known Unitary Focused Observation](../../ch04/focus_audio/focus_known_focused.wav)

**4 kHz coherent reflection finite false peak (`E04-20`).** Superposing a $0^\circ$ direct arrival (`[1, 1]`) with a coherent $30^\circ$ reflection (`[1, j]`) forms phasor `[2, 1+j]`: the normalized ratio phase yields a false angle of **`14.48°`** (neither $0^\circ$ nor $30^\circ$), MUSIC peaks finitely at **`17.49`** at $14.48^\circ$ (vs. `3.00` at $0^\circ$ and $30^\circ$), and signal rank stays 1—proving high coherence and rank 1 are insufficient to confirm direct-path dominance. See [`reflection_audio/MANIFEST.json`](../../ch04/reflection_audio/MANIFEST.json):

- [4 kHz Source Reference](../../ch04/reflection_audio/reflection_reference.wav)
- [Two-Mic Direct Component](../../ch04/reflection_audio/reflection_direct.wav)
- [Reflection Component](../../ch04/reflection_audio/reflection_component.wav)
- [Direct + Reflection Observation](../../ch04/reflection_audio/reflection_mixed.wav)

```bash
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.ch04.doa_resolution_trials
.venv/bin/python -m codes.chapters.ch04.examples.generate_focus_audio --check
.venv/bin/python -m codes.chapters.ch04.examples.generate_reflection_audio --check
```

## 8. Chapter 5: Beamforming (E05-01–E05-20, Figs 15–17, 50–51, 68, 96–97)

[Chapter 5](../../../../chapters_en/05_beamforming.md) contains 20 exercises and 5 audio groups (19 WAVs, including binaural beamforming `E05-18`–`E05-20` and its 4 WAVs now consolidated in Chapter 5), paired with `Fig 15`–`Fig 17`, `Fig 50`–`Fig 51`, `Fig 68`, conceptual diagrams `Fig 96`–`Fig 97`, and pedagogical intuition figures `Fig 145`–`Fig 146`, `Fig 196`–`Fig 200`:

- **Constrained & robust beamformers**: `E05-01` complex response constraint, `E05-02` finite interference suppression, `E05-03` WNG worst-case mismatch bound, `E05-04` diagonal loading from target WNG, `E05-05` GSC blocking nullspace and coherent cancellation, `E05-06` Frost time-domain projection, `E05-07` Zelinski non-negativity and McCowan diffuse coherence, `E05-08` MPDR mismatch self-cancellation, `E05-09` four-mic spherical-harmonic rank, `E05-10` GSC leakage and update freezing, `E05-11` Souden/MWF reference-channel image (with postfilter prior $q$, posterior $p_s$, and OM-LSA geometric gain in `Fig 51`), `E05-12` per-channel premasking covariance rank jump, `E05-13` norm-ball worst-case amplitude constraint (retaining squared non-unit nominal response in WNG), `E05-14` first-order derivative flatness vs. noise penalty (`Fig 50`), `E05-15` per-bin phase anchoring (`Fig 68`), `E05-16` first-order differential beampattern, `E05-17` Kronecker-separable planar beamforming, `E05-18`–`E05-20` binaural MVDR / LCMV cue preservation.

### 8.1 Correlated-Noise Averaging and GSC Target-Leakage Freezing (Main Manifest 8 WAVs; E01-03, E05-10)

**Independent vs. identical noise averaging.** Equal-weight two-mic averaging achieves **`+3.01 dB`** noise reduction on independent noise, but **`0.00 dB`** on identical noise (sample-for-sample identical to one mic):

- [Aligned Target Reference](../../ch05/audio/correlation_reference.wav)
- [Single-Mic Target + Noise](../../ch05/audio/correlation_single.wav)
- [Independent-Noise Two-Mic Average](../../ch05/audio/correlation_independent.wav)
- [Identical-Noise Two-Mic Average](../../ch05/audio/correlation_common.wav)

**GSC 4% gain mismatch target leakage (`E05-10`).** A 4% gain mismatch leaks `0.02s` into the blocking branch: continuing adaptation during target activity collapses projected target gain to **`0.000`** (normalized error `1.000`), whereas freezing weights on known target intervals retains **`0.920`** (normalized error `0.080`):

- [Target Reference](../../ch05/audio/gsc_reference.wav)
- [Two-Channel Input](../../ch05/audio/gsc_array.wav)
- [Always-Adapting GSC Output](../../ch05/audio/gsc_always_adapt.wav)
- [Oracle-Frozen GSC Output](../../ch05/audio/gsc_gate_frozen.wav)

### 8.2 First-Order Derivative Constraint Three-Mic PCM Reconciliation (Dedicated Manifest 4 WAVs; E05-14, Fig 50)

A symmetric 3-mic array (noise variance ratio `1:2:4`, incidence $7.84^\circ$, 1/3 kHz two-tone) compares single-constraint weights `[4, 2, 1]/7` against zero-derivative weights `[4, 5, 4]/13`: the derivative constraint cuts clean-target distortion by ~**25×** (`6.05×10⁻⁵ → 2.45×10⁻⁶`), while raising output noise power from `2.26×10⁻⁴` to `3.05×10⁻⁴` and total PCM MSE slightly (`2.86×10⁻⁴ → 3.07×10⁻⁴`, normalized error `0.211 → 0.219`). See [`derivative_audio/MANIFEST.json`](../../ch05/derivative_audio/MANIFEST.json).

- [Causal Target Reference](../../ch05/derivative_audio/derivative_reference.wav)
- [Three-Mic Noisy Observation](../../ch05/derivative_audio/derivative_array.wav)
- [Single-Constraint Output](../../ch05/derivative_audio/derivative_single.wav)
- [Zero-Derivative Constrained Output](../../ch05/derivative_audio/derivative_constrained.wav)

<a id="phase-reference-audio"></a>

### 8.3 Per-Bin Unit-Modulus Phase Transformations and Waveform Distortion (Dedicated Manifest 3 WAVs; E05-15, Fig 68)

![Fig 68 Effect of per-frequency phase transformations on read-back PCM power and reference error](../../../../figures_en/fig68_phase_reference.png)

Changing only the 1500 Hz phase (sign flip or $90^\circ$ quadrature rotation) of an equal-amplitude 500/1500 Hz two-tone preserves analytical total power at `0.0100` (read-back PCM ≈ `0.0100`), yet drives read-back PCM NMSE against the reference to **`2.000`** and **`1.000`**—showing that unanchored per-bin complex degrees of freedom leave bin power untouched while severely altering time-domain waveforms. See [`phase_audio/MANIFEST.json`](../../ch05/phase_audio/MANIFEST.json).

- [Co-Clocked Reference](../../ch05/phase_audio/phase_reference.wav)
- [High-Frequency Sign-Flipped Output](../../ch05/phase_audio/phase_flip.wav)
- [High-Frequency Quadrature Output](../../ch05/phase_audio/phase_quadrature.wav)

### 8.4 Binaural MVDR and LCMV Interaural Cue Preservation (Dedicated Manifest 4 WAVs; E05-18–E05-20)

`E05-18` compares left/right complex-ratio fidelity under matched directional interference suppression (`BMVDR` vs. `BLCMV`), `E05-19` tracks diffuse-background interaural coherence separately, and `E05-20` verifies undefined phase at spatial nulls and conjugate complex constraints. Four 16 kHz stereo synthetic clips (steady window `[2400, 29600)`, common gain 1) and full metrics live in [`binaural_beamforming_audio/MANIFEST.json`](../../ch05/binaural_beamforming_audio/MANIFEST.json):

- [Stereo Reference Input](../../ch05/binaural_beamforming_audio/binaural_input.wav)
- [Binaural MVDR Output](../../ch05/binaural_beamforming_audio/binaural_bmvdr.wav)
- [Binaural LCMV Cue-Constrained Output](../../ch05/binaural_beamforming_audio/binaural_blcmv.wav)
- [Interference-Null Output](../../ch05/binaural_beamforming_audio/binaural_null.wav)

```bash
.venv/bin/python -m codes.chapters.ch05.chapter05_experiments
.venv/bin/python -m codes.chapters.ch05.examples.generate_derivative_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.generate_phase_audio --check
.venv/bin/python -m codes.chapters.ch05.examples.binaural_beamforming_demo --check
```

## 9. Chapter 6: Acoustic Echo Cancellation (AEC) (E06-01–E06-32, Figs 18–19, 25–27, 31–34, 52–53, 69, 98, 124)

[Chapter 6](../../../../chapters_en/06_aec.md) has the largest suite in the book—32 exercises and 7 audio groups (36 WAVs)—paired with `Fig 18`–`Fig 19`, `Fig 25`–`Fig 27`, `Fig 31`–`Fig 34`, `Fig 52`–`Fig 53`, `Fig 69`, conceptual diagrams `Fig 98`, `Fig 124`, and pedagogical intuition figures `Fig 147`–`Fig 148`, `Fig 201`–`Fig 205`:

- **Adaptive core & nonlinearities**: `E06-01` single-step NLMS, `E06-02` double-talk freezing, `E06-03` residual sign convention, `E06-04` steady-state misadjustment and noise floor, `E06-05` step-size stability bound, `E06-06` cubic harmonic residual, `E06-07` inverted-polarity delay peak, `E06-08` IPNLMS regularized startup, `E06-09` RLS forgetting memory length, `E06-10` two-band Haar delay taps, `E06-11` batch vs. online perturbation.
- **Multi-channel, reference dropout & evaluation pitfalls**: `E06-12` multi-reference shared denominator, `E06-13` stereo non-uniqueness, `E06-14` causal delay alignment, `E06-15` sampling-rate drift, `E06-16` reference dropout and contaminated history tail, `E06-17` a priori vs. a posteriori residual scoring, `E06-18` block-averaged dB ERLE bias, `E06-19` NLMS normalization bias, `E06-20` semi-synthetic injection incremental decomposition.
- **Affine projection (APA), playback gain & extended modules**: `E06-21` 2D parameter-space APA geometry (`Fig 52`), `E06-22` recomputing window errors with the same prior weight, `E06-23` collinear input Gram rank deficiency and regularization scale, `E06-24` held-out validation against external path priors, `E06-25` colored-reference frozen held-out 6 WAVs (`Fig 53`), `E06-26` non-commutativity of playback gain and convolution, `E06-27` silent current reference with active echo tail, `E06-28` playback-gain tap-point 6 WAVs (`Fig 69`), `E06-29` odd-power vs. orthogonal Legendre Hammerstein AEC, `E06-30` stereo time-varying all-pass decorrelation and dual-filter switching, `E06-31` PBFDKF double-talk observation-variance inflation vs. state forgetting, `E06-32` residual echo Wiener floor and comfort-noise (CNG) level matching.

<a name="sec-9-1"></a>

### 9.1 Linear AEC Freezing, Cubic Nonlinearity, and Four-Algorithm Short-Path Comparison (Main Manifest 20 WAVs)

- **Oracle double-talk freezing (`E06-01`–`E06-03`)**: A 32-tap NLMS filter ($\mu=0.4$) converges during 0.6–1.1 s far-end single-talk before near-end speech enters at 1.2–1.8 s, contrasting oracle freezing with unfrozen double-talk divergence:
    - [Playback Reference](../../ch06/audio/aec_far.wav)
    - [Near-End Reference](../../ch06/audio/aec_near.wav)
    - [Microphone Mixture](../../ch06/audio/aec_microphone.wav)
    - [Double-Talk Frozen Residual](../../ch06/audio/aec_frozen.wav)
    - [Unfrozen Residual](../../ch06/audio/aec_unfrozen.wav)
- **Cubic nonlinear harmonic residual (`E06-06`, `Fig 31`)**: A 500 Hz sinusoid through $d=x+2x^3$ generates a 1500 Hz third harmonic; optimal linear gain `1.24` caps ERLE at **`23.82 dB`**:
    - [500 Hz Playback Reference](../../ch06/audio/nonlinear_reference.wav)
    - [Cubic Nonlinear Echo](../../ch06/audio/nonlinear_echo.wav)
    - [Best Linear Estimate](../../ch06/audio/nonlinear_estimate.wav)
    - [Third-Harmonic Residual](../../ch06/audio/nonlinear_residual.wav)
- **Four-algorithm short path with abrupt change**: A 4-tap path jumps at 0.375 s; RLS and Kalman achieve lower steady-state error (`1.9×10⁻⁷` / `3.5×10⁻⁷` vs. NLMS `1.15×10⁻⁵`), yet recover more slowly over the 200-sample post-jump transient (`5.23×10⁻³` / `3.75×10⁻³` vs. `4.84×10⁻⁴`):
    - [Playback Reference](../../ch06/audio/aec_methods_reference.wav)
    - [True Echo](../../ch06/audio/aec_methods_true_echo.wav)
    - [Microphone Input](../../ch06/audio/aec_methods_microphone.wav)
    - [NLMS Residual](../../ch06/audio/aec_methods_nlms_residual.wav)
    - [IPNLMS Residual](../../ch06/audio/aec_methods_ipnlms_residual.wav)
    - [RLS Residual](../../ch06/audio/aec_methods_rls_residual.wav)
    - [Kalman Residual](../../ch06/audio/aec_methods_kalman_residual.wav)
- **Two-band Haar missing subband cross-terms (`Fig 32`)**: Dropping off-diagonal subband cross-terms for $h=[0,1]$ yields error mean square `0.00893` (true echo mean square `0.0177`):
    - [Playback Reference](../../ch06/audio/aec_subband_reference.wav)
    - [True One-Tap Echo](../../ch06/audio/aec_subband_true_echo.wav)
    - [Diagonal-Only Subband Model](../../ch06/audio/aec_subband_diagonal_model.wav)
    - [Missing Cross-Term Error](../../ch06/audio/aec_subband_missing_cross_terms.wav)

<a id="apa-reference-dropout"></a>

### 9.2 Reference Dropout Tail and Colored-Reference APA (Main Manifest 4 WAVs + Dedicated Manifest 6 WAVs)

- **Reference dropout and 240-sample contaminated history tail (`E06-16`)**: The algorithm reference drops to zero over `[0.75, 1.00) s` while playback continues; even with exact 256-tap true weights, recovery requires an extra `240`-sample (`15 ms`) contaminated history tail (error `0.0648`, dropout interval `0.774`) before returning to zero:
    - [Synthetic Near-End Target](../../ch06/audio/aec_dropout_target.wav)
    - [Microphone Mixture](../../ch06/audio/aec_dropout_microphone.wav)
    - [Complete-Reference Residual](../../ch06/audio/aec_dropout_complete_reference_residual.wav)
    - [Missing-Reference Residual](../../ch06/audio/aec_dropout_missing_reference_residual.wav)
- **NLMS / APA2 / APA4 on colored AR(1) reference (`E06-25`, `Fig 53`)**: $x[n]=0.98x[n-1]+\eta[n]$ trains for 1.5 s and freezes on a 0.5 s held-out window. Higher-order APA converges dramatically faster without noise, whereas under noise `K=4` coefficient-noise amplification lowers the held-out PCM power ratio from `22.05 dB` (NLMS) to `20.63 dB` (APA2: `21.66 dB`). See [`apa_audio/MANIFEST.json`](../../ch06/apa_audio/MANIFEST.json):
    - [Colored Reference](../../ch06/apa_audio/apa_reference.wav)
    - [True Model Echo](../../ch06/apa_audio/apa_true_echo.wav)
    - [Noisy Microphone](../../ch06/apa_audio/apa_microphone.wav)
    - [NLMS Residual](../../ch06/apa_audio/apa_nlms_residual.wav)
    - [APA2 Residual](../../ch06/apa_audio/apa_apa2_residual.wav)
    - [APA4 Residual](../../ch06/apa_audio/apa_apa4_residual.wav)

### 9.3 Playback-Gain Tap Point and Pure Echo Tail (Dedicated Manifest 6 WAVs; E06-26–E06-28, Fig 69)

A two-tone playback signal doubles volume at `t=1.0 s` ($g:1\to 2$) before passing through an acoustic path with a 100 ms reflection ($h[0]=0.7,\,h[1600]=0.35$). During the step window `[1.0, 1.1) s`, multiplying the current gain onto the early-reference prediction still leaves residual mean square `6.13×10⁻⁴` because the delayed tap misapplies the new gain (uncompensated early reference: `2.45×10⁻³`); during the 100 ms post-stop tail `[2.0, 2.1) s`, ten late-reference frames are silent while echo RMS still exceeds threshold, causing naive two-channel activity logic to mislabel echo as `near_only`. Full three-window integer accounting lives in [`reference_audio/MANIFEST.json`](../../ch06/reference_audio/MANIFEST.json).

| File | Tap Point or Output | Key Diagnostic Focus |
|---|---|---|
| [Early Reference](../../ch06/reference_audio/reference_early.wav) | Before playback gain | Source stops at sample 32000 (steady mean square `5.00×10⁻³`) |
| [Late Reference](../../ch06/reference_audio/reference_late.wav) | After playback gain, before acoustic path | Doubles from sample 16000 onward (steady mean square `2.00×10⁻²`) |
| [True Mathematical Echo](../../ch06/reference_audio/reference_echo.wav) | Late reference through fixed path | 100 ms pure echo tail persists after stop (tail mean square `2.16×10⁻³`) |
| [Early-Reference Fixed-Path Residual](../../ch06/reference_audio/reference_early_residual.wav) | Echo minus frozen early prediction | Step `2.45×10⁻³`, steady `5.51×10⁻³`, tail `5.41×10⁻⁴` |
| [Post-Gain Wrong-Order Residual](../../ch06/reference_audio/reference_wrong_gain_residual.wav) | Echo minus current gain × early prediction | Zero in steady/tail windows, yet step mismatch `6.13×10⁻⁴` remains |
| [Late-Reference Fixed-Path Residual](../../ch06/reference_audio/reference_late_residual.wav) | Echo minus frozen late prediction | Zero PCM residual across all three windows (oracle baseline) |

```bash
.venv/bin/python -m codes.chapters.ch06.chapter06_experiments
.venv/bin/python -m codes.chapters.ch06.aec_affine_projection_demo
.venv/bin/python -m codes.chapters.ch06.examples.generate_apa_audio --check
.venv/bin/python -m codes.chapters.ch06.examples.generate_reference_audio --check
```

## 10. Chapter 7: Dereverberation and WPE (E07-01–E07-21, Figs 20, 23, 54, 70, 99–100)

[Chapter 7](../../../../chapters_en/07_wpe-dereverberation.md) contains 21 exercises and 5 audio groups (23 WAVs), paired with `Fig 20`, `Fig 23`, `Fig 54`, `Fig 70`, conceptual diagrams `Fig 99`–`Fig 100`, and pedagogical intuition figures `Fig 149`–`Fig 150`, `Fig 206`–`Fig 208`:

- **WPE core & ill-conditioned inversion**: `E07-01` effective regression frames, `E07-02` complex weighted normal equations, `E07-03` rank-deficient loading, `E07-04` offline non-causality, `E07-05` joint dereverberation-beamforming WPD, `E07-06` shared-power WPE weighting, `E07-07` WPD block elimination, `E07-08` complex regression fit, `E07-09` power constraint, `E07-10` history permutation, `E07-11` recursive a priori error, `E07-12` full-block loading, `E07-13` predictable periodic target self-cancellation, `E07-14` minimum- vs. non-minimum-phase identical real cepstra, `E07-15` normal-equation squared condition number losing weak directions, `E07-16` constrained regularized MINT tradeoff, `E07-17` sparse MINT 6 WAVs, `E07-18` $T_{60}$ power-decay units, `E07-19` distributed arrival-delay and prediction-history alignment, `E07-20` online RLS-WPE long-silence inverse-covariance blow-up and convex diagonal pull-back, `E07-21` AEC+WPE cascade identifiability and subband tap-order budget.

### 10.1 Offline WPE on Sparse Echoes and Predictable-Target Counterexample (Main Manifest 7 WAVs; E07-01–E07-03, E07-13)

- **Sparse-echo WPE demo (`E07-01`–`E07-03`)**: 40/80 ms dual-echo input processed by 4-tap offline WPE with 3-frame prediction delay; listen first to shortened silence tails, then inspect harmonic distortion on active tones:
    - [Echo-Free Synthetic Reference](../../ch07/audio/wpe_dry.wav)
    - [Sparse-Echo Input](../../ch07/audio/wpe_reverberant.wav)
    - [Offline WPE Output](../../ch07/audio/wpe_output.wav)
- **Predictable periodic target self-cancellation (`E07-13`)**: A 1 kHz periodic target with 32 ms feedback echo; oracle path inversion recovers the target exactly (PCM error `0`), whereas blind offline WPE suppresses the tail by **`11.66 dB`** while mistakenly compressing steady target gain to **`0.528`** (reference error `0.223`):
    - [Predictable Periodic Target](../../ch07/audio/wpe_predictable_target.wav)
    - [Feedback-Delayed Observation](../../ch07/audio/wpe_predictable_reverberant.wav)
    - [Known-Path Oracle Inverse](../../ch07/audio/wpe_predictable_oracle_inverse.wav)
    - [Offline WPE Output](../../ch07/audio/wpe_predictable_output.wav)

<a id="decay-drr-audio"></a>

### 10.2 Separating Decay Time from DRR (Main Manifest 4 WAVs; E02-11)

A fixed Gaussian burst passes through three responses ("short 0.2 s / 0 dB DRR", "long 0.6 s / 0 dB DRR", "long 0.6 s / 6 dB DRR"): the first two share identical RIR DRR yet reach `-60 dB` total EDC at `221.8 ms` vs. `599.6 ms`; the last two share identical tail-normalized curves (`600.6 ms`) while a stronger direct path pulls total-EDC threshold forward to `562.2 ms`:

- [Delay-Aligned Dry Reference](../../ch07/audio/room_decay_dry.wav)
- [Short Decay, 0 dB DRR](../../ch07/audio/room_decay_short_drr0.wav)
- [Long Decay, 0 dB DRR](../../ch07/audio/room_decay_long_drr0.wav)
- [Long Decay, 6 dB DRR](../../ch07/audio/room_decay_long_drr6.wav)

<a name="sec-10-3"></a>

### 10.3 Known Sparse-Path MINT Noise Amplification and Regularization Tradeoff (Dedicated Manifest 6 WAVs; E07-16–E07-17, Fig 54)

Two sparse FIR channel pairs (`0.5 / -0.5` well-separated vs. `0.5 / 0.49` near-common zeros) share post-path noise: under near-common zeros, exact inverse weights `[-49, 50]` amplify noise power by **`4901×`**, whereas constrained regularized weights `[-16, 17]` pull noise gain down to `545×` at the cost of `0.33` residual reflection. See [`mint_audio/MANIFEST.json`](../../ch07/mint_audio/MANIFEST.json).

- [Common Source Reference](../../ch07/mint_audio/mint_reference.wav)
- [Well-Separated Two-Channel Observation](../../ch07/mint_audio/mint_well_array.wav)
- [Near-Common-Zero Two-Channel Observation](../../ch07/mint_audio/mint_near_array.wav)
- [Well-Separated Exact Inverse](../../ch07/mint_audio/mint_well_exact.wav)
- [Near-Common-Zero Exact Inverse](../../ch07/mint_audio/mint_near_exact.wav)
- [Near-Common-Zero Regularized Inverse](../../ch07/mint_audio/mint_near_regularized.wav)

<a id="known-arrival-audio"></a>

### 10.4 Arrival-Delay Offset, Prediction-History Alignment, and $T_{60}$ Power Units (Dedicated Manifest 6 WAVs; E07-18–E07-19, Fig 70)

![Fig 70 Three-panel experiment on arrival-delay offset and prediction-history alignment](../../../../figures_en/fig70_prediction_delays.png)

When the reference channel arrives 384 samples (`24 ms`) later than the auxiliary channel, shifting the auxiliary channel by a uniform 384-sample guard delay feeds the current reference source event directly into the regressor (fitting $g=1$, causing **100% target self-cancellation** with NMSE `1.00`); padding auxiliary history by the arrival offset to 768 samples reads only earlier events ($g=0$, preserving the target with NMSE `0.00`).

In `E07-18`, for $T_{60}=0.6\,\mathrm{s}$ and hop $8\,\mathrm{ms}$, the per-step **power** decay factor is $10^{-6\times 0.008/0.6}\approx 0.8318$ (misapplying the amplitude factor $0.9120$ to variance decays only `30 dB` over 75 steps). Note that **Figure 70 has only three panels `(a)–(c)`**; the $T_{60}$ power-decay unit verification data are stored in [`figure70_prediction_delays.json`](../../ch07/reports/figure70_prediction_delays.json) and [`delay_audio/MANIFEST.json`](../../ch07/delay_audio/MANIFEST.json).

- [Late-Arriving Reference](../../ch07/delay_audio/delay_reference.wav)
- [Two-Channel Observation](../../ch07/delay_audio/delay_array.wav)
- [Uniform History (384-Sample Shift)](../../ch07/delay_audio/delay_common_history.wav)
- [Aligned History (768-Sample Shift)](../../ch07/delay_audio/delay_aligned_history.wav)
- [Uniform-History Residual (Target Cancelled)](../../ch07/delay_audio/delay_common_residual.wav)
- [Aligned-History Residual (Target Preserved)](../../ch07/delay_audio/delay_aligned_residual.wav)

```bash
.venv/bin/python -m codes.chapters.ch07.chapter07_experiments
.venv/bin/python -m codes.chapters.ch07.examples.mint_teaching_demo --check
.venv/bin/python -m codes.chapters.ch07.examples.generate_delay_audio --check
```

## 11. Chapter 8: Multi-Channel Speech Separation (E08-01–E08-27, Figs 37–38, 55, 71, 101–103)

[Chapter 8](../../../../chapters_en/08_speech-separation.md) contains 27 exercises and 5 audio groups (24 WAVs), paired with `Fig 37`–`Fig 38`, `Fig 55`, `Fig 71`, conceptual diagrams `Fig 101`–`Fig 103`, and pedagogical intuition figures `Fig 151`–`Fig 154`, `Fig 209`–`Fig 211`:

- **Separation metrics & classical BSS**: `E08-01` SI-SDR scale invariance, `E08-02` permutation-invariant scoring, `E08-03` known mixing-matrix inversion and ill-conditioned noise, `E08-04` minimal-distortion projection back, `E08-05` mask floor, `E08-06` cross-block identity association, `E08-07` AuxIVA single-step iterative projection (IP), `E08-08` ILRMA non-negative spectral model, `E08-09` cACGMM spatial-shape update, `E08-10` complex row-wise IP, `E08-11` joint projection back, `E08-12` silence-gated prior counterexample, `E08-13` ILRMA joint step update, `E08-14` underdetermined MNMF identifiability, `E08-15` congruence diagonalization reconstruction.
- **CSS, mask representation & advanced optimization**: `E08-16` cross-block overlap permutation stitching, `E08-17` whitening counterexample, `E08-18` three-matrix joint-diagonalization boundary, `E08-19` FastMNMF Jacobian, `E08-20` weighted mixture consistency, `E08-21` bounded real / unbounded real / complex oracle mask expressiveness (`Fig 55`), `E08-22` non-commutativity of mixture consistency and STFT consistency (max waveform gap `1/8`), `E08-23` Top-2 PCA dropping weak targets vs. OverIVA orthogonal background constraint, `E08-24` CSS polarity and scalar-gain jumps under correct permutation (`Fig 71`), `E08-25` convolutive CI-SDR overfitting boundary, `E08-26` streaming compute budget and single-speaker bypass gating, `E08-27` inversion-free rank-1 AuxIVA ISS vs. IP convergence (both within $10^{-14}$ after 5 sweeps).

### 11.1 Known-Matrix Unmixing and CSS Overlap Permutation Alignment (Main Manifest 9 WAVs; E08-02–E08-03, E08-16)

- **Known-matrix instantaneous unmixing (`E08-02`–`E08-03`)**: Two sources mixed instantaneously by $\mathbf A=\begin{bmatrix}1 & 0.5\\ 0.2 & 1\end{bmatrix}$ and directly inverted to verify permutation and scaling conventions:
    - [Source 1](../../ch08/audio/separation_source1.wav)
    - [Source 2](../../ch08/audio/separation_source2.wav)
    - [Two-Channel Mixture](../../ch08/audio/separation_mixture.wav)
    - [Recovered Source 1](../../ch08/audio/separation_recovered1.wav)
    - [Recovered Source 2](../../ch08/audio/separation_recovered2.wav)
- **CSS overlap-zone slot permutation alignment (`E08-16`)**: Two simulated blocks swap slots across a 0.4 s overlap; matching absolute overlap correlations (`1.000` vs. mismatched `20/101 ≈ 0.198`) and crossfading restores two-slot PCM SI-SDR from **`−3.34 dB`** to **`+20.00 dB`** (returning `None` on low-energy or ambiguous overlaps rather than guessing):
    - [Two Reference Sources](../../ch08/audio/css_overlap_reference.wav)
    - [Mono Mixture](../../ch08/audio/css_overlap_mixture.wav)
    - [Unaligned Direct Stitch](../../ch08/audio/css_overlap_naive.wav)
    - [Overlap-Aligned Stitch](../../ch08/audio/css_overlap_aligned.wav)

<a name="sec-11-2"></a>

### 11.2 Activity-Guided GSS Teaching Pipeline (Dedicated Manifest 5 WAVs + STATE.npz; §8.4.5)

A fixed-seed two-mic, two-source synthetic model lifts zero-mean reference-mic SI-SDR from **`1.28 dB`** to **`13.76 dB`** under correct activity labels, while bypassing to the reference mic if target activity is completely missed. Full parameters and intermediate mask/covariance states are stored in [`gss_audio/MANIFEST.json`](../../ch08/gss_audio/MANIFEST.json) and [`STATE.npz`](../../ch08/gss_audio/STATE.npz):

- [Source 1](../../ch08/gss_audio/source_1.wav)
- [Source 2](../../ch08/gss_audio/source_2.wav)
- [Two-Mic Mixture](../../ch08/gss_audio/mixture.wav)
- [Correct-Activity Output](../../ch08/gss_audio/enhanced_correct.wav)
- [Missed-Target Output](../../ch08/gss_audio/enhanced_missed.wav)

### 11.3 Bounded Real, Unbounded Real, and Complex Oracle Mask Expressiveness (Dedicated Manifest 6 WAVs; E08-21, Fig 55)

A two-tone mixture suffers destructive cancellation at 500 Hz (requiring gain `5`) and phase rotation at 1250 Hz (requiring complex mask $(1+\mathrm j)/2$). Steady-window read-back PCM errors show bounded real mask `[1, 0.5]` gives NMSE **`0.570`**, unbounded real mask `[5, 0.5]` still leaves phase NMSE **`0.250`**, and only the complex oracle reaches **`0.000`**. See [`mask_audio/MANIFEST.json`](../../ch08/mask_audio/MANIFEST.json).

- [Target Source](../../ch08/mask_audio/mask_target.wav)
- [Interfering Source](../../ch08/mask_audio/mask_other.wav)
- [Two-Source Mixture](../../ch08/mask_audio/mask_mixture.wav)
- [Bounded Real Mask](../../ch08/mask_audio/mask_bounded_real.wav)
- [Unbounded Real Mask](../../ch08/mask_audio/mask_unbounded_real.wav)
- [Complex Oracle Mask](../../ch08/mask_audio/mask_complex_oracle.wav)

<a name="sec-11-4"></a>

### 11.4 Cross-Block Polarity and Scalar-Gain Continuity After Correct Permutation (Dedicated Manifest 4 WAVs; E08-24, Fig 71)

Both blocks share identical slot ordering, but block 2 carries a `−2×` scalar gain; least-squares fitting on the observed overlap alone recovers the exact `−1/2` calibration factor. On the trailing steady window, naive stitching, sign-flip-only, and full scalar calibration give analytical NMSEs of **`9.00`**, **`1.00`**, and **`0.00`** (SI-SDR is scale-invariant per block and cannot alone verify gain continuity). See [`css_audio/MANIFEST.json`](../../ch08/css_audio/MANIFEST.json).

- [Common Two-Slot Reference](../../ch08/css_audio/css_reference.wav)
- [Uncalibrated Stitch](../../ch08/css_audio/css_naive.wav)
- [Polarity-Only Correction](../../ch08/css_audio/css_polarity.wav)
- [Full Scalar-Calibrated Stitch](../../ch08/css_audio/css_corrected.wav)

```bash
.venv/bin/python -m codes.chapters.ch08.chapter08_experiments
.venv/bin/python -m codes.chapters.ch08.examples.gss_teaching_demo --check
.venv/bin/python -m codes.chapters.ch08.examples.mask_representation_demo --check
.venv/bin/python -m codes.chapters.ch08.examples.generate_css_audio --check
```

## 12. Chapter 9: Acoustic Source Tracking (E09-01–E09-23, Figs 21, 39, 56, 72, 104–105, 125)

[Chapter 9](../../../../chapters_en/09_source-tracking.md) contains **23 code exercises** (`E09-01`–`E09-23`) and 3 audio groups (6 WAVs), paired with `Fig 21`, `Fig 39`, `Fig 56`, `Fig 72`, conceptual diagrams `Fig 104`–`Fig 105`, `Fig 125`, and pedagogical intuition figures `Fig 155`–`Fig 157`, `Fig 212`–`Fig 214`:

- **Core filtering & multi-target association**: `E09-01` missed-detection pure prediction, `E09-02` wrapped angular difference, `E09-03` particle weight normalization, `E09-04` two process-noise discretizations, `E09-05` Mahalanobis innovation gating, `E09-06` crossing-track identity swaps (unfiltered OSPA is zero despite two ID switches), `E09-07` two-frame particle prior support, `E09-08` observation-time extrapolation, `E09-09` IMM interaction mixing and spread-of-means, `E09-10` single-step EKF, `E09-11` unscented-transform moments, `E09-12` circular ambiguity and log-domain particle weights, `E09-13` PHD cardinality variance and Bernoulli empty-measurement update (existence probability `2/7` vs. `18/23`), `E09-14` OSPA/GOSPA bounds, `E09-15` fixed-lag RTS smoothing and out-of-sequence measurement fusion, `E09-16` broadband moving two-mic PCM tracking, `E09-17` correlated-observation gain attenuation and bearings-only scale unobservability (`Fig 56`).
- **Lifecycle, spherical direction & complex scenes**: `E09-18` two-mode IMM consecutive-dropout recursion (retaining cross-mode spread-of-means; first fused mean `1.95°`, variance `0.897 deg²`), `E09-19` two-mic PCM track lifecycle and two coasting-age protocols (`Fig 72`), `E09-20` known rigid-body rotation and conjugate $\mathbb S^2$ von Mises–Fisher update (posterior concentration $\kappa=5$, direction `[0.8, 0.6, 0]`, mean resultant length `0.800 < 1`), `E09-21` self-loudspeaker residual-echo clutter sector gating, `E09-22` heterogeneous audio-visual lag rollback and FOV blind-zone miss, `E09-23` symmetric crossing-track JPDA marginal association weights and spread-of-means inflation ($\tilde P_1=+0.0396\ \mathrm{deg}^2$) vs. hard GNN assignment.

### 12.1 Panning Counterexample and Free-Field Uniformly Moving Source (Main Manifest 1 WAV + Dedicated Manifest 3 WAVs)

- **Equal-power stereo panning (non-physical wavefront)**: Changes only $\cos\phi / \sin\phi$ left/right gains without propagation TDOA or HRTF, so it cannot validate DOA tracking error:
    - [Stereo Equal-Power Panning](../../ch09/audio/tracking_pan.wav)
- **Free-field static vs. uniformly moving two-mic capture (`moving_audio`)**: A 220/320 Hz source moves from `(-0.8, 1.5) m` at `0.8 m/s`, solving retarded emission time and $1/r$ attenuation at every receive sample; 10 ms ground-truth trajectories live in [`moving_audio/MANIFEST.json`](../../ch09/moving_audio/MANIFEST.json):
    - [Source-Time Reference](../../ch09/moving_audio/source.wav)
    - [Static-Source Two-Mic Capture](../../ch09/moving_audio/static_array.wav)
    - [Moving-Source Two-Mic Capture](../../ch09/moving_audio/moving_array.wav)

<a id="tracking-model-lifecycle-sphere-exercises"></a>

### 12.2 Broadband Moving-Source Dropout Tracking and Two-Mic PCM Track Lifecycle (Dedicated Manifest 2 WAVs; E09-16, E09-19, Fig 72)

A 32-tone broadband source (300–3400 Hz, equal amplitude $1/\sqrt{32}$) mutes over emission times `[0.82, 1.08] s` to create genuine missed detections with independent sensor noise (full model in [`tracking_audio/MANIFEST.json`](../../ch09/tracking_audio/MANIFEST.json)). Across 197 frames (512-sample window, 160-sample hop; frame-center state time precedes window availability by `16.03 ms`), Kalman filtering lowers raw read-back PCM GCC-PHAT RMSE from **`2.82°`** to **`1.15°`** on the 173 detected frames and achieves **`0.353°`** pure-prediction RMSE across the 24 dropout frames.

Feeding the same two-mic PCM stream into a single-target lifecycle manager (3-frame confirmation, retirement when age strictly exceeds `0.20 s`) produces distinct confirmed-frame counts under two timestamp protocols:

| Protocol | First Confirmation Availability (s) | Retirement Frame & Availability | Re-Confirmation Availability (s) | Confirmed Frames / Total |
|---|---:|---|---:|---|
| Availability time minus last measurement | 0.052 | Frame 100, 1.032 s, age 6593 ticks | 1.112 | 187/197 |
| State time minus last measurement | 0.052 | Frame 102, 1.052 s, age 6720 ticks | 1.112 | 189/197 |

- [Source Reference](../../ch09/tracking_audio/source.wav)
- [Noisy Two-Mic Observation](../../ch09/tracking_audio/array_noisy.wav)

```bash
.venv/bin/python -m codes.chapters.ch09.chapter09_experiments
.venv/bin/python -m codes.chapters.ch09.examples.moving_source_audio --check
.venv/bin/python -m codes.chapters.ch09.examples.chapter09_tracking_audio --check
.venv/bin/python -m codes.chapters.ch09.examples.tracking_lifecycle_demo
```

## 13. Chapter 10: Real-Time Engineering and Fault Recovery (E10-01–E10-28, Figs 22, 24, 35, 40, 57–58, 73, 106–107)

[Chapter 10](../../../../chapters_en/10_engineering-practice.md) contains 28 exercises and 6 audio groups (29 WAVs), paired with `Fig 22`, `Fig 24`, `Fig 35`, `Fig 40`, `Fig 57`–`Fig 58`, `Fig 73`, conceptual diagrams `Fig 106`–`Fig 107`, and pedagogical intuition figures `Fig 158`–`Fig 160`, `Fig 215`–`Fig 216`:

- **Real-time pipelines, fixed-point & event boundaries**: `E10-01` accumulated clock drift, `E10-02` two-frame VAD hangover, `E10-03` ring-buffer sizing, `E10-04` frame deadline check, `E10-05` clipping and low-level quantization, `E10-06` AGC gain update, `E10-07` frame/byte conversion, `E10-08` block-size adaptation, `E10-09` inverted polarity (audio in [this manual, §6.1](#polarity-calibration-audio)), `E10-10` fixed-point Q-format range, `E10-11` multi-stage pipeline latency, `E10-12` packet-loss statistics, `E10-13` power spectral subtraction and floor, `E10-14` six-frame budget (mean RTF `0.75` still misses three deadlines; peak memory `667.5 KiB`), `E10-15` VAD pre-roll/hangover half-open intervals, `E10-16` zero-drop integer-tick boundary when service time equals arrival period, `E10-17` variable callback sizes and ADC–DAC timestamp mapping, `E10-18` spectral-subtraction truncation bias, `E10-19` decimation aliasing without anti-alias filtering, `E10-20` block-peak AGC, `E10-21` MCRA soft-update recursion, `E10-22` finite-RIR tail backward integration, `E10-23` non-preemptive blocking response (`16 ms` vs. `17 ms` bound), `E10-24` single-device external clock-scale unidentifiability (`Fig 57`), `E10-25` noise-jump statistical mismatch (`Fig 58`), `E10-26` synchronized MVDR constraint rebuild after mic failure (`Fig 73`), `E10-27` PDM CIC decimation bit-width roll-off and edge skew, `E10-28` ITU-T P.340 full-duplex grading and P.808 crowd-test screening.

### 13.1 Clipping/Dropouts, Spectral-Floor Artifacts, 100 ppm Clock Drift, and Block AGC (Main Manifest 17 WAVs)

- **Common hardware & link distortions (`E10-05`–`E10-06`)**: ±0.3 hard clipping rescaled, 0.02 low-level quantization, and a 100 ms zeroed dropout:
    - [Original Synthetic Tone](../../ch10/audio/engineering_reference.wav)
    - [Clipped Distortion](../../ch10/audio/engineering_clipped.wav)
    - [Low-Level Quantization](../../ch10/audio/engineering_low_level.wav)
    - [100 ms Frame Dropout](../../ch10/audio/engineering_dropout.wav)
- **Power spectral subtraction and spectral floor (`E10-13`)**: Fixed noise PSD estimated from the first 0.4 s; preamble read-back RMS drops from noisy `0.0697` to `0.0404` (4% floor) and `0.0381` (zero floor, accompanied by sparse granular "musical noise"):
    - [Clean Target](../../ch10/audio/spectral_clean.wav)
    - [Independent Noise](../../ch10/audio/spectral_noise.wav)
    - [Noisy Input](../../ch10/audio/spectral_noisy.wav)
    - [4% Spectral Floor Output](../../ch10/audio/spectral_floor04.wav)
    - [Zero Spectral Floor Output](../../ch10/audio/spectral_floor00.wav)
- **100 ppm sampling-clock drift (`Fig 35`)**: Channel 2 samples a 500/1500 Hz two-tone at `16001.6 Hz`; same-index averaging triggers the first complete 1500 Hz cancellation null at `t ≈ 3.334 s`:
    - [Shared-Clock Reference](../../ch10/audio/clock_reference.wav)
    - [Dual-Clock Input](../../ch10/audio/clock_array.wav)
    - [Same-Index Average](../../ch10/audio/clock_index_mean.wav)
    - [Ideal Shared-Clock Target](../../ch10/audio/clock_oracle_mean.wav)
- **Block-length dependence in block-peak AGC (`E10-20`)**: With identical `20/200 ms` attack/release constants, a 100 ms block's block-wide peak lookahead preemptively attenuates the quiet lead-in before `0.525 s` (0.5–0.52 s output/input RMS ratio `0.933` vs. `7.47` for 10 ms), while reusing 10 ms coefficients on 100 ms blocks stalls release during 1.0–1.1 s (`1.95` vs. `6.41`):
    - [Common Input](../../ch10/audio/agc_blocks_input.wav)
    - [10 ms Correct Coefficients](../../ch10/audio/agc_blocks_10ms.wav)
    - [100 ms Correct Coefficients](../../ch10/audio/agc_blocks_100ms.wav)
    - [100 ms Reusing 10 ms Coefficients](../../ch10/audio/agc_blocks_100ms_wrong_alpha.wav)

### 13.2 Sudden Noise-Jump Statistical Mismatch (Dedicated Manifest 6 WAVs; E10-25, Fig 58)

A 500/1500 Hz target is embedded in noise whose standard deviation jumps from `0.03` to `0.12` (16× power) at `1.2 s`, contrasting fixed preamble estimation, target-polluted estimation, and an offline known-variance oracle; two-window float decompositions and PCM metrics live in [`noise_audio/MANIFEST.json`](../../ch10/noise_audio/MANIFEST.json).

- [Target Reference](../../ch10/noise_audio/noise_reference.wav)
- [Noise Realization](../../ch10/noise_audio/noise_component.wav)
- [Target + Noise Mixture](../../ch10/noise_audio/noise_mixture.wav)
- [Fixed Preamble-Estimate Output](../../ch10/noise_audio/noise_fixed.wav)
- [Target-Polluted Estimate Output](../../ch10/noise_audio/noise_polluted.wav)
- [Known-Variance Offline Oracle](../../ch10/noise_audio/noise_known_variance.wav)

<a id="known-channel-failure-exercise"></a>

### 13.3 Synchronized MVDR Constraint Rebuild After Known Mic Failure (Dedicated Manifest 6 WAVs; E10-26, Fig 73)

Three channels observe target steering $\vec d=[1,1,1]^\top$ under triangular-mixed noise $\mathbf B$, giving healthy MVDR weights $[1,-1/2,1/2]^\top$. When channel 0 fails to zero, keeping stale weights reduces the effective filter to $[-1/2,1/2]^\top$ and **completely cancels the target** (target gain `0`).

Applying the channel-selection matrix consistently to observations, steering vector, and covariance produces $[0,1/2,1/2]^\top$ (restoring target gain `1`). Both post-fault outputs share the exact same total NMSE (**`1.500`**), showing that identical aggregate MSE can mask opposite target-survival states; full integer accounting lives in [`channel_audio/MANIFEST.json`](../../ch10/channel_audio/MANIFEST.json).

| Configuration | Target Gain | Target Distortion Power | Residual Noise Power | Analytical NMSE | Read-Back PCM NMSE |
|---|---:|---:|---:|---:|---:|
| Healthy MVDR weights | `1` | `0` | `0.0025` | `0.500` | `0.500` |
| Stale weights after mic fault | `0` | `0.0050` | `0.0025` | `1.500` | `1.500` |
| Rebuilt constraints after mic fault | `1` | `0` | `0.0075` | `1.500` | `1.500` |

- [Target Reference](../../ch10/channel_audio/channel_reference.wav)
- [Healthy Three-Channel Observation](../../ch10/channel_audio/channel_healthy_array.wav)
- [Channel-0 Zeroed Observation](../../ch10/channel_audio/channel_faulty_array.wav)
- [Healthy-Weights Output](../../ch10/channel_audio/channel_healthy_output.wav)
- [Stale-Weights Output After Fault](../../ch10/channel_audio/channel_stale_output.wav)
- [Rebuilt-Constraint Output](../../ch10/channel_audio/channel_recomputed_output.wav)

```bash
.venv/bin/python -m codes.chapters.ch10.chapter10_experiments
.venv/bin/python -m codes.chapters.ch10.examples.generate_noise_mismatch --check
.venv/bin/python -m codes.chapters.ch10.examples.generate_channel_audio --check
```

<a id="selection-audio"></a>

## 14. Chapter 11: System Integration and Selection Decisions (E11-01–E11-22, Figs 41–42, 59, 74, 108)

[Chapter 11](../../../../chapters_en/11_selection-guide.md) contains 22 exercises and 2 audio groups (12 WAVs), paired with `Fig 41`–`Fig 42`, `Fig 59`, `Fig 74`, conceptual diagram `Fig 108`, and pedagogical intuition figures `Fig 161`–`Fig 162`, `Fig 220`:

- **Constraint filtering & statistical gates**: `E11-01` resource constraints, `E11-02` failure-rate statistics, `E11-03` pooled micro-average WER, `E11-04` latency quantiles, `E11-05` circular-array spacing selection, `E11-06` conference one-way latency selection, `E11-07` automotive clock-offset selection, `E11-08` zero-failure one-sided risk bound, `E11-09` six-session paired one-sided sign test ($p=0.1875$), `E11-10` hard-constrained Pareto frontier, `E11-11` simultaneous risk bounds and violation denominators, `E11-12` cascaded module interaction, `E11-13` single-scenario FIR denoising vs. target-distortion tradeoff, `E11-14` interval dominance and three-state hard thresholds, `E11-15` two-hour zero-false-alarm Poisson 95% upper rate bound (`1.50 / hour`), `E11-16` ORC-WER utterance-split sensitivity, `E11-17` time-windowed edit error exceeding 100%, `E11-18` two-scenario FIR weight crossover, `E11-19` missing-score coverage and undefined pooled WER, `E11-20` three-state WNG / response-error / latency acceptance (`Fig 74`), `E11-21` automotive multi-zone bus drift and double-talk protection, `E11-22` in-car communication (ICC) howling margin and 3QUEST criteria.

### 14.1 Interference Suppression vs. High-Frequency Target Distortion (Main Manifest 4 WAVs; E11-13)

On a 500/1500 Hz target plus 3500 Hz interferer, symmetric 3-tap and 9-tap FIRs normalized to unity at 500 Hz (group delays `1` and `4` samples) illustrate why quieter filters can hurt overall fidelity: the 9-tap filter adds `27.6 dB` more 3500 Hz rejection but attenuates the 1500 Hz target to `0.206`, yielding worse group-delay-aligned NMSE than the 3-tap filter.

| Candidate | 1500 Hz Amplitude Retention (Float / PCM) | 3500 Hz Attenuation (Float / PCM, dB) |
|---|---:|---:|
| 3-tap FIR | `0.899 / 0.899` | `6.57 / 6.57` |
| 9-tap FIR | `0.206 / 0.206` | `34.16 / 34.16` |

| Candidate | Aligned Overall NMSE, Float (dB) | Aligned Overall NMSE, PCM (dB) |
|---|---:|---:|
| 3-tap FIR | `−9.38` | `−9.38` |
| 9-tap FIR | `−5.01` | `−5.01` |

- [Two-Tone Target Reference](../../ch11/audio/selection_clean.wav)
- [Common Mixture Input](../../ch11/audio/selection_mixture.wav)
- [3-Tap FIR Output](../../ch11/audio/selection_fir3.wav)
- [9-Tap FIR Output](../../ch11/audio/selection_fir9.wav)

### 14.2 Two-Scenario Selection Crossover and Weight-Interval Minimax (Dedicated Manifest 8 WAVs; E11-18, Fig 59)

Running the same two filters across a single-tone 500 Hz scenario (9-tap analytical NMSE **`0.000384`** vs. 3-tap `0.220`) and a two-tone 500/1500 Hz scenario (3-tap **`0.115`** vs. 9-tap `0.315`) flips the winner across scenario-weight crossover $q=0.477$; when $q\in[0.25, 0.75]$ is uncertain, minimax worst-case NMSE picks the 3-tap filter (`0.194` vs. `0.237`). Full PCM tables live in [`scenario_audio/MANIFEST.json`](../../ch11/scenario_audio/MANIFEST.json).

- Single-tone scenario:
    - [Single-Tone Reference](../../ch11/scenario_audio/selection_single_target.wav)
    - [Single-Tone Mixture](../../ch11/scenario_audio/selection_single_mixture.wav)
    - [Single-Tone 3-Tap](../../ch11/scenario_audio/selection_single_fir3.wav)
    - [Single-Tone 9-Tap](../../ch11/scenario_audio/selection_single_fir9.wav)
- Two-tone scenario:
    - [Two-Tone Reference](../../ch11/scenario_audio/selection_dual_target.wav)
    - [Two-Tone Mixture](../../ch11/scenario_audio/selection_dual_mixture.wav)
    - [Two-Tone 3-Tap](../../ch11/scenario_audio/selection_dual_fir3.wav)
    - [Two-Tone 9-Tap](../../ch11/scenario_audio/selection_dual_fir9.wav)

```bash
.venv/bin/python -m codes.chapters.ch11.chapter11_experiments
.venv/bin/python -m codes.chapters.ch11.examples.generate_selection_audio --check
```

## 15. Chapter 12: Acoustic Imaging and Noise Diagnosis (E12-01–E12-18, Figs 62–64, 75, 109–110)

[Chapter 12](../../../../chapters_en/12_acoustic-imaging.md) contains 18 exercises and 1 set of 24 kHz snapshot audio (5 WAVs), paired with `Fig 62`–`Fig 64`, `Fig 75`, conceptual diagrams `Fig 109`–`Fig 110`, and pedagogical intuition figures `Fig 163`–`Fig 166`, `Fig 217`. For upstream Acoular and Chardon DAMAS contracts, see [Source Reproduction §5.1](04_source_reproduction.md#imaging-author-source).

<a id="imaging-exercises-audio"></a>

### 15.1 Verification Summary of All 18 Acoustic Imaging Exercises (E12-01–E12-18)

| Exercise ID | Independent Verification Scope | Key Numbers & Boundaries |
|---|---|---|
| `E12-01` | Positive-frequency complex amplitude, peak amplitude & mean-square CSM | `0.2 cos` gives complex amplitude `0.2`, mean square `0.02`; doubling amplitude quadruples CSM |
| `E12-02` | DAMAS sequential sweeps & stopping criterion | First two hand-computed iterations, forward vs. bidirectional sweeps, slow convergence on near-duplicate columns |
| `E12-03` | Cross-snapshot balanced phase code vs. time orthogonality | 20-snapshot phase code cancels cross-terms; same-frequency cos/sin stays spectrally coherent |
| `E12-04` | False success of incoherent inversion under coherent sources | True `(1, 0.25)` mis-inverted to `(1.2, 0.45)` with zero map residual yet nonzero full-CSM residual |
| `E12-05` | Duplicate columns, off-grid mismatch & 441-point 2D leakage | Spherical propagation shifts weak-source peak by `30 mm`; raw map sum gives `72.17` vs. true total `1.25` |
| `E12-06` | Diagonal removal (DR) changes the observation operator | Target auto-spectra are stripped too, yielding indefinite matrices and negative map values |
| `E12-07` | Known gain-matrix calibration | Calibrate in sensor-data domain rather than normalizing each scan map by its peak |
| `E12-08` | Single-frequency region integration & 5-WAV reconciliation | Source sum `1.25` vs. beamformer sum `1.5625`; always sum linearly before converting to dB |
| `E12-09` | Full-CSM CLEAN-SC component subtraction | Term-by-term check of `B, h, G, D` and cumulative clean power allocation |
| `E12-10` | Full Frobenius vs. half-triangle CMF objectives | Off-diagonal real/imaginary parts require $\sqrt{2}$ weighting; optima `41/25` vs. `41/21` |
| `E12-11` | Window energy & one-sided DC/Nyquist endpoints | Endpoints are not doubled; normalize by actual complete frame count |
| `E12-12` | Changing source reference coordinates | Propagation columns and per-source powers co-transform while sensor CSM stays invariant |
| `E12-13` | Band integration & point-source power vs. areal density | Discrete point sources do not multiply by cell area; areal densities do |
| `E12-14` | Joint identifiability of white noise and source power | Two mics jointly identify `q=2, σ²=0.5`; one mic cannot separate them |
| `E12-15` | Two NNLS objectives on the same valid CSM (`Fig 75`) | Full-CSM fit gives `(1, 0)`, whereas scan-map LS gives `(16/17, 0)` |
| `E12-16` | Four distinct columns with rank-3 non-identifiability | Three distinct nonnegative source allocations generate the exact same `2I` CSM |
| `E12-17` | Functional beamforming eigenspectrum power compression | $1/\nu$ matrix power and $\nu$-th back-power preserve single-source level while suppressing sidelobes |
| `E12-18` | 2×2 Hermitian square root, non-conserved integral & weak-source bias | Closed-form root; high exponent $\nu$ alters global map sum and underestimates nearby weak sources |

### 15.2 Five 24 kHz Known-Propagation Snapshot WAVs (Dedicated Manifest 5 WAVs)

Twenty 2400-sample snapshots (2 kHz, keeping the full 4-sample causal propagation tail for 48004 samples) extract the single-frequency mean-square CSM over steady window `[252, 2160)` (159 cycles). Read-back PCM maps give `(1.062, 0.500)` under balanced phase coding and `(1.312, 0.750)` under in-phase coherence (where an incoherent solver mis-estimates `(1.200, 0.450)`). Full complex amplitudes live in [`imaging_audio/MANIFEST.json`](../../ch12/imaging_audio/MANIFEST.json).

| File | Channels | Description |
|---|---:|---|
| [source_1.wav](../../ch12/imaging_audio/source_1.wav) | 1 | Common first source, 2 kHz, constant inter-snapshot phase |
| [source_2_phase_code.wav](../../ch12/imaging_audio/source_2_phase_code.wav) | 1 | Second source modulated by balanced ±1 phase code over 20 snapshots |
| [source_2_coherent.wav](../../ch12/imaging_audio/source_2_coherent.wav) | 1 | Second source permanently in phase with source 1 |
| [array_phase_code.wav](../../ch12/imaging_audio/array_phase_code.wav) | 2 | Read-back two-channel PCM mixture (phase-coded, mic 1 first) |
| [array_coherent.wav](../../ch12/imaging_audio/array_coherent.wav) | 2 | Read-back two-channel PCM mixture (coherent, mic 1 first) |

```bash
.venv/bin/python -m codes.chapters.ch12.chapter12_exercises
.venv/bin/python -m codes.chapters.ch12.examples.generate_imaging_audio --check
```

<a id="distributed-exercises-audio"></a>

## 16. Chapter 13: Distributed Wireless Microphone Arrays (E13-01–E13-21, Figs 65–67, 111–112)

[Chapter 13](../../../../chapters_en/13_distributed-enhancement.md) contains 21 exercises and 1 set of 17 WAVs, paired with `Fig 65`–`Fig 67`, conceptual diagrams `Fig 111`–`Fig 112`, and pedagogical intuition figures `Fig 167`–`Fig 170`. Upstream source contracts are documented in [Source Reproduction §5.2](04_source_reproduction.md#distributed-reproduction).

The baseline uses two nodes (four mics) with target steering $[1, 1/2, 2, -1/2]^\top$ (node 1 estimates $s$; node 2 estimates $2s$): centralized optimal NMSE is $2/13\approx 0.154$ in white noise (local-only `4/9 ≈ 0.444`), falling to $8/69\approx 0.116$ in correlated noise.

### 16.1 Verification Summary of All 21 Distributed Exercises (E13-01–E13-21)

| Exercise ID | Verification Topic & Core Takeaway |
|---|---|
| `E13-01` | Complex target conjugation: steering and broadcast vectors must co-conjugate to preserve cross-covariance |
| `E13-02` | Complex broadcast scale invariance: scaling a broadcast and transforming receive statistics leaves global weights and NMSE (`2/13`) invariant |
| `E13-03` | Single-step sequential compression update: closed-form node update moves monotonically toward centralized MMSE |
| `E13-04` | Round-robin sequential updates: converges to centralized optimal NMSE in 14 updates (`Fig 66`) |
| `E13-05` | Simultaneous and half-step relaxed updates: converge in 26 and 76 updates; distinguishes cached receive-coefficient recombination from stale snapshots |
| `E13-06` | Multi-target 1D broadcast rank deficiency: transmitting 1 scalar for 2 targets raises second-target MSE to `1/2` until broadcast rank increases |
| `E13-07` | Zero-broadcast column-drop fallback: rejects zero peer broadcasts by default; explicit column deletion falls back cleanly to local optimal (`4/9`) |
| `E13-08` | Non-PSD rejection & diagonal-loading bias: rejects non-PSD statistics and quantifies target-gain shift under loading |
| `E13-09` | Communication bandwidth budget: mono PCM16 broadcast needs `256 kbit/s` vs. `1.028 Mbit/s` for uncompressed complex STFT frames |
| `E13-10` | Per-node covariance memory: `400 B` compressed local state per node vs. `1024 B` centralized full-array covariance |
| `E13-11` | 100 ppm SRO compensation: direct fusion degrades NMSE to `0.351`; known-rate stateful linear SRC restores `0.136` |
| `E13-12` | 5-packet (800-sample) dropout gap: remote zero-fill spikes gap NMSE to `0.682`, whereas local MWF fallback holds `0.444` (`Fig 67`) |
| `E13-13` | Remote PCM16 transport quantization: perturbs broadcasts within the derived quantization bound and reconciles all 17 WAVs across three numerical layers |
| `E13-14` | Three-variable Jacobi divergence: unrelaxed simultaneous updates diverge, whereas 0.5-relaxed iteration converges stably in 40 steps |
| `E13-15` | Robbins–Monro online step-size conditions: verifies $\sum \mu_t=\infty$ and $\sum \mu_t^2<\infty$ for online tracking convergence |
| `E13-16` | Three-node tree aggregation protocol: checks total message counts and leave-one-out self-subtraction sums |
| `E13-17` | Rank-1 GEVD compression subspace: verifies generalized eigenvalues (`5, 1`) and principal eigenvector compression |
| `E13-18` | Post-scaling broadcast statistic remapping: doubling broadcast coordinates without remapping keeps matrices positive definite yet yields wrong weights |
| `E13-19` | AES67/PTPv2 vs. free-running crystal phase budget: compares `±1 μs` locked sync against 100 ppm free-running drift at high frequency |
| `E13-20` | DASF unified subspace & dual-constraint LCMV: insufficient compression rank locks dual linear constraints until broadcast dimension expands |
| `E13-21` | DWACD two-window cross-spectrum slope & joint activity gating: excludes silent or single-active frames from SRO slope regression |

### 16.2 Seventeen 16 kHz Distributed Control WAVs (Dedicated Manifest 17 WAVs, Figs 65–67)

Steady scoring window `[1600, 30400)` (28800 samples) and packet-gap window `[16000, 16800)` (800 samples); exact integer denominators and float decompositions live in [`distributed_audio/MANIFEST.json`](../../ch13/distributed_audio/MANIFEST.json).

| Audio File | Ch | Experimental Setup & Steady PCM NMSE |
|---|---:|---|
| [reference_node1.wav](../../ch13/distributed_audio/reference_node1.wav) | 1 | Node-1 dry target reference $s$ |
| [reference_node2.wav](../../ch13/distributed_audio/reference_node2.wav) | 1 | Node-2 dry target reference $2s$ |
| [array_white.wav](../../ch13/distributed_audio/array_white.wav) | 4 | Four-channel observation, spatially white interference |
| [array_correlated.wav](../../ch13/distributed_audio/array_correlated.wav) | 4 | Four-channel observation, spatially correlated interference |
| [local_node1.wav](../../ch13/distributed_audio/local_node1.wav) | 1 | Node-1 local MWF only (steady NMSE `0.444`) |
| [remote_scalar_white.wav](../../ch13/distributed_audio/remote_scalar_white.wav) | 1 | Remote compressed scalar broadcast $2x_3-x_4/2$ (not an enhanced output) |
| [central_white.wav](../../ch13/distributed_audio/central_white.wav) | 1 | Centralized white-noise reference (`0.154`) |
| [compressed_white.wav](../../ch13/distributed_audio/compressed_white.wav) | 1 | Equivalent fixed compressed broadcast in white noise (`0.154`, matches centralized) |
| [central_correlated.wav](../../ch13/distributed_audio/central_correlated.wav) | 1 | Centralized correlated-noise reference (`0.116`) |
| [compressed_correlated.wav](../../ch13/distributed_audio/compressed_correlated.wav) | 1 | Adapted compressed broadcast in correlated noise (`0.116`, matches centralized) |
| [stale_correlated.wav](../../ch13/distributed_audio/stale_correlated.wav) | 1 | Stale white-noise broadcast reused in correlated noise (degrades to `0.154`) |
| [central_node2_correlated.wav](../../ch13/distributed_audio/central_node2_correlated.wav) | 1 | Node-2 centralized output in correlated noise (`0.116`) |
| [transport_pcm16_white.wav](../../ch13/distributed_audio/transport_pcm16_white.wav) | 1 | Remote broadcast quantized via PCM16 before fusion (`0.154`) |
| [clock_misaligned_white.wav](../../ch13/distributed_audio/clock_misaligned_white.wav) | 1 | Remote +100 ppm faster fused directly (degrades to `0.351`) |
| [clock_linear_corrected_white.wav](../../ch13/distributed_audio/clock_linear_corrected_white.wav) | 1 | Known-rate linear SRC compensated fusion (`0.136`) |
| [packet_zerofill_white.wav](../../ch13/distributed_audio/packet_zerofill_white.wav) | 1 | 800-sample gap with remote zero-fill (steady `0.169`, in-gap `0.682`) |
| [packet_local_fallback_white.wav](../../ch13/distributed_audio/packet_local_fallback_white.wav) | 1 | 800-sample gap switching explicitly to local MWF (steady `0.162`, in-gap `0.444`) |

```bash
.venv/bin/python -m codes.chapters.ch13.chapter13_exercises
.venv/bin/python -m codes.chapters.ch13.examples.generate_distributed_audio --check
```

<a id="wearable-exercises-audio"></a>

## 17. Chapter 14: Spatial Sound Fields and Wearable Arrays (E14-01–E14-16, Figs 76–79, 113–114)

[Chapter 14](../../../../chapters_en/14_spatial-wearable-arrays.md) pairs 16 pure-NumPy exercises with 6 WAV clips, `Fig 76`–`Fig 79`, conceptual diagrams `Fig 113`–`Fig 114`, and pedagogical intuition figures `Fig 171`–`Fig 174`, `Fig 218`:

- **Spherical harmonics, DirAC & rendering**: `E14-01` tetrahedral FOA encoding, `E14-02` open-sphere radial modal nulls, `E14-03` 3D Euler rotation duality, `E14-04` active intensity and diffuseness, `E14-05` DirAC direct/diffuse energy split, `E14-14` FOA `max-rE` loudspeaker decoding, `E14-15` SOFA `SimpleFreeFieldHRIR` coordinates and head-tracking latency tolerance, `E14-16` rigid-sphere 2nd-order HOA vs. FOA low-frequency WNG drop (`22.22 dB`).
- **Wearable binaural matching, wind noise & hear-through**: `E14-06` BSM-MagLS alternating phase projection and objective monotonicity, `E14-07` BSM directional weighting and Tikhonov tradeoff, `E14-08` BMVDR reference-mic mixing $\beta$ tradeoff, `E14-09` Corcos turbulent wind-noise coherence length, `E14-10` cross-modal air + in-ear MVDR/MMSE fusion and naive EQ noise boost, `E14-11` TWS hear-through comb-filter delay, `E14-12` wearable SoC compute/SRAM/latency budget, `E14-13` six-WAV three-layer audit.

Six 16 kHz, 2.0 s synthetic clips (250/4000 Hz own-voice target, steady window `[1600, 30400)`, common gain 1): outer air mics face severe uncorrelated wind noise at 125/375 Hz while the occluded in-ear mic attenuates 4000 Hz to `0.1×`; naive single-channel equalization boosts 5000 Hz self-noise power by **`100×`**, whereas subband cross-modal MVDR fusion lowers steady MSE to **`2.97×10⁻⁴`**; a `2.0 ms` (32-sample) hear-through delay cancels 250 Hz in half-wave antiphase while doubling 4000 Hz in phase. See [`wearable_audio/MANIFEST.json`](../../ch14/wearable_audio/MANIFEST.json).

- [Clean Two-Tone Own-Voice Reference](../../ch14/wearable_audio/wearable_clean_ref.wav)
- [Wind-Corrupted Dual Air-Mic Observation](../../ch14/wearable_audio/wearable_air_wind_2ch.wav)
- [Occluded In-Ear Mic Observation](../../ch14/wearable_audio/wearable_inear_occluded.wav)
- [Naive Single-Channel In-Ear Equalization](../../ch14/wearable_audio/wearable_inear_equalized.wav)
- [Cross-Modal Air + In-Ear MVDR Fusion](../../ch14/wearable_audio/wearable_fused_output.wav)
- [Direct Leak + 2 ms Hear-Through Comb](../../ch14/wearable_audio/wearable_hearthrough_comb.wav)

```bash
.venv/bin/python -m codes.chapters.ch14.chapter14_exercises
.venv/bin/python -m codes.chapters.ch14.examples.generate_wearable_audio --check
.venv/bin/python scripts/make_wearable_figures.py
```

<a id="tse-exercises-audio"></a>

## 18. Chapter 15: Conditioned Target Extraction and Diarization (E15-01–E15-15, Figs 80–83, 115, 126)

[Chapter 15](../../../../chapters_en/15_target-extraction-diarization.md) pairs 15 pure-NumPy exercises with 6 WAV clips, `Fig 80`–`Fig 83`, conceptual diagrams `Fig 115`, `Fig 126`, and pedagogical intuition figures `Fig 175`–`Fig 176`, `Fig 219`:

- **Conditioned TSE & distance bubbles**: `E15-01` target-present/silent dual-state floor loss, `E15-02` single-speaker fricative zero-overlap bypass gate, `E15-03` spherical-wave same-DOA distance-bubble LCMV, `E15-04` pure-phase vs. spherical $1/r$ attenuation distance-bubble mismatch, `E15-05` small-aperture ($d = 2\ \mathrm{cm}$) Tikhonov regularization tradeoff, `E15-12` two-tap distance-bubble three-layer PCM audit, `E15-14` enrollment crosstalk contamination and exclusive gated pooling, `E15-15` FiLM affine conditioning and occluded-lip visual-confidence fallback (critical threshold $c_v^\star=0.55$).
- **Multi-speaker diarization & AV sync**: `E15-06` 6-frame DER decomposition and permutation invariance, `E15-07` hard single-label clustering DER theoretical lower bound, `E15-08` legal >100% over-triggering DER construction, `E15-09` spatio-spectral TS-VAD Bayesian log-odds fusion, `E15-10` exclusive soft-gated GSS mask driving MVDR, `E15-11` positive camera-lag onset truncation (0/40/80/120 ms clip 1/4/6/8 frames; before the first video frame arrives, `valid_video_mask=False` without indexing `-1`), `E15-13` EEND-EDA attractor existence gating and fixed 2-slot PIT lower bound.

Six 16 kHz near-field spherical-wave distance-bubble clips (broadside $0^\circ$ placing a `0.40 m`, 3200 Hz target and a `4.00 m`, 2500 Hz interferer on the same ray, common gain 1): far-field plane-wave DSB cannot distinguish range along identical DOA (normalized PCM error **`1.223`**); a `10 cm`-spaced two-tap causal distance bubble rejects the far interferer by >**`21.7 dB`** (normalized error **`0.0246`**); shrinking spacing to `2 cm` makes near/far steering nearly collinear, inflating noise to normalized error **`2.276`**. See [`tse_audio/MANIFEST.json`](../../ch15/tse_audio/MANIFEST.json).

- [0.4 m Near-Field Target Reference](../../ch15/tse_audio/tse_near_target_ref.wav)
- [4.0 m Same-DOA Far Interferer Reference](../../ch15/tse_audio/tse_far_interferer_ref.wav)
- [10 cm Three-Mic ULA Mixture](../../ch15/tse_audio/tse_array_3ch.wav)
- [Far-Field Plane-Wave DSB Output](../../ch15/tse_audio/tse_farfield_dsb.wav)
- [10 cm Distance-Bubble Output](../../ch15/tse_audio/tse_bubble_d10cm.wav)
- [2 cm Ill-Conditioned Distance-Bubble Output](../../ch15/tse_audio/tse_bubble_d2cm_illcond.wav)

```bash
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.examples.generate_tse_audio --check
.venv/bin/python scripts/make_tse_figures.py
```

<a id="weighted-noise-exercises"></a>

## 19. Appendix A: Notation, Numerical Pitfalls, and Weighted Least Squares (E16-01–E16-15, Figs 43–44, 60)

[Appendix A](../../../../chapters_en/16_appendix-symbols-math.md) contains 15 numerical-pitfall exercises and 3 audio groups (13 WAVs), paired with `Fig 43`–`Fig 44`, `Fig 60`, and pedagogical intuition figure `Fig 177`:

- **Foundational pitfalls & linear solvers**: `E16-01` convolution length and support, `E16-02` complex second moments, `E16-03` zero residual in rank-deficient LS does not imply uniqueness, `E16-04` spatial matrix whitening vs. GCC-PHAT scalar phase normalization, `E16-05` pseudoinverse of singular covariance is not zero-noise MVDR, `E16-06` signed FFT bin indices, `E16-07` block FFT overlap-add vs. circular wraparound, `E16-08` SDW-MWF noise-nullspace limit, `E16-09` absolute vs. trace-relative diagonal loading scaling, `E16-10` complex LS Hermitian normal equations $A^H r=0$, `E16-11` explicit `rcond` singular-value truncation vs. ridge loading and empty square `residuals`, `E16-12` complex cross-correlation conjugate reversal $R_{21}[q]=R_{12}^*[-q]$, `E16-13` `eigh` reading only one triangle and ignoring diagonal imaginary parts, `E16-14` known diagonal-variance WLS and 5-WAV audit, `E16-15` correlated-noise full GLS negative weight (`5/4, -1/4`) and joint whitening. For upstream `pb_bss` `stable_solve` silent integer all-zero truncation via `zeros_like(B)`, see [Source Reproduction §5.3](04_source_reproduction.md#appendix-solver-contracts).

### 19.1 Ill-Conditioned Noise Amplification and Block-FFT Circular Wraparound (Main Manifest 8 WAVs; E16-03, E16-07)

- **Condition number 3 vs. 199 noise amplification (`E16-03`, `E08-03`)**: Two sources mixed via $\mathbf A_1=\begin{bmatrix}1 & 0.5\\ 0.5 & 1\end{bmatrix}$ ($\kappa_2=3$) and $\mathbf A_2=\begin{bmatrix}1 & 0.99\\ 0.99 & 1\end{bmatrix}$ ($\kappa_2=199$) with identical tiny noise illustrate how invertible yet ill-conditioned matrices severely amplify noise:
    - [Two-Source Reference](../../appendix_a/audio/conditioning_reference.wav)
    - [Condition-3 Noisy Mixture](../../appendix_a/audio/conditioning_well_input.wav)
    - [Condition-199 Noisy Mixture](../../appendix_a/audio/conditioning_ill_input.wav)
    - [Condition-3 Recovery](../../appendix_a/audio/conditioning_well_output.wav)
    - [Condition-199 Recovery](../../appendix_a/audio/conditioning_ill_output.wav)
- **Block-FFT missing-tail circular wraparound (`E16-07`)**: A 512-sample block with a 121-tap sparse FIR ($h[0]=1, h[120]=0.6$) places the true delayed response of an impulse at $n=500$ at $n=620$; unpadded per-block circular convolution wraps it mod 512 backwards to $n=108$ (PCM amplitude `0.180`), which is wraparound rather than acoustic pre-echo:
    - [Common Dry Impulse](../../appendix_a/audio/math_block_dry.wav)
    - [Correct Overlap-Add Linear Convolution](../../appendix_a/audio/math_block_linear.wav)
    - [Erroneous Per-Block Circular Convolution](../../appendix_a/audio/math_block_circular.wav)

### 19.2 Weighted Least Squares Under Known 1:4 Noise-Variance Ratio (Dedicated Manifest 5 WAVs; E16-14, Fig 60)

A 700 Hz target (power `0.02`) is observed with known 3500/4000 Hz noise (power ratio `1:4`). Across three unit-sum distortionless weights on steady window `[1600, 30400)`, inverse-variance GLS `(0.8, 0.2)` minimizes residual MSE; exact integer energy accounting lives in [`weighted_audio/MANIFEST.json`](../../appendix_a/weighted_audio/MANIFEST.json) and [`figure60_weighted_noise.json`](../../appendix_a/reports/figure60_weighted_noise.json).

| Weighting Scheme | Analytical MSE | Read-Back PCM MSE | Analytical NMSE | Read-Back PCM NMSE |
|---|---:|---:|---:|---:|
| Equal-weight OLS `(0.5, 0.5)` | `5.625×10⁻⁴` | `5.625×10⁻⁴` | `0.0281` | `0.0281` |
| Inverse-variance GLS `(0.8, 0.2)` | `3.600×10⁻⁴` | `3.600×10⁻⁴` | `0.0180` | `0.0180` |
| Reversed weights `(0.2, 0.8)` | `1.170×10⁻³` | `1.170×10⁻³` | `0.0585` | `0.0585` |

- [Common Target Reference](../../appendix_a/weighted_audio/weighted_target.wav)
- [Two-Channel Input](../../appendix_a/weighted_audio/weighted_array.wav)
- [OLS Output](../../appendix_a/weighted_audio/weighted_ols.wav)
- [GLS Output](../../appendix_a/weighted_audio/weighted_gls.wav)
- [Reversed-Weight Output](../../appendix_a/weighted_audio/weighted_reversed.wav)

```bash
.venv/bin/python -m codes.chapters.appendix_a.appendix_a_experiments
.venv/bin/python -m codes.chapters.appendix_a.examples.generate_weighted_audio --check
```

<a id="appendix-b-exercises"></a>

## 20. Appendix B: Room Simulation, Channel Aggregation, and Capstone (E17-01–E17-13 and Capstone 1–17, Figs 30, 36, 61, ROOM_RESULTS)

[Appendix B](../../../../chapters_en/17_appendix-guide.md) brings together study roadmaps, debugging checklists, 13 code exercises (`E17-01`–`E17-13`), 17 end-to-end capstone problems (**Capstone 1–17**, numbered independently from `E17-*`), and 2 dedicated audio sets (23 WAVs), paired with `Fig 30`, `Fig 36`, `Fig 61`, pedagogical intuition figure `Fig 178`, and `ROOM_RESULTS.png`:

- **Exercise coverage**: `E17-01` group common export gain vs. per-file normalization, `E17-02` two-point linear fractional-delay amplitude error (audio in [this manual, §5.2](#fractional-delay-audio), `Fig 36`), `E17-03` six-position near/far pairing (far DRR lower by `7.868 dB` and absolute DOA error up `1°`, yet two seeded counterexamples show six points cannot prove monotone causality), `E17-04` per-mic median DRR vs. energy-pooled DRR, `E17-05` two-mic SRP phase sign, `E17-06` near-left read-back PCM peak delay `87` samples including ~`40`-sample offset from PRA's 81-tap filter, `E17-07` evidence tiers A/B/C, `E17-08` first-1 s vs. full 38497-sample SRP window difference, `E17-09` TAC permutation invariance and per-channel equivariance (static AST contract in [Source Reproduction §5.3](04_source_reproduction.md#tac-contracts)), `E17-10` DRR/EDC shared-scale invariance and overflow-safe log, `E17-11` equal-DRR short-RIR source-spectrum weighting (`Fig 61`), `E17-12` $T_{20}$ time-origin conditioning and truncated-tail bias, `E17-13` full-pipeline cascade (echo + reverb + noise) fault attribution.

### 20.1 Six-Position Image-Source Room Simulation and SRP-PHAT (Dedicated Manifest 18 WAVs; E17-03–E17-08, Capstone 16)

This suite simulates a 4-mic square array inside a `12 m × 10 m × 6 m` room driven by 16 kHz white noise at image order 40 (generated in an isolated `pyroomacoustics==0.10.0` environment; all 18 WAVs share gain `0.1517`).

Complete per-mic $T_{20}$-extrapolated $T_{60}$, DRR, first-1 s SRP-PHAT azimuths, and the three-panel summary figure live in [`room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json), [`RESULTS.json`](../../appendix_b/room_audio/RESULTS.json), and [`ROOM_RESULTS.png`](../../appendix_b/room_audio/ROOM_RESULTS.png).

| Source Position | Source (1 ch) | Direct Only (4 ch) | Full Room (4 ch) |
|---|---|---|---|
| Near left, 1 m, −30° | [Source](../../appendix_b/room_audio/fixed_near_left_source.wav) | [Direct](../../appendix_b/room_audio/fixed_near_left_direct.wav) | [Full](../../appendix_b/room_audio/fixed_near_left_full.wav) |
| Near right, 1 m, +30° | [Source](../../appendix_b/room_audio/fixed_near_right_source.wav) | [Direct](../../appendix_b/room_audio/fixed_near_right_direct.wav) | [Full](../../appendix_b/room_audio/fixed_near_right_full.wav) |
| Far left, 2.5 m, −30° | [Source](../../appendix_b/room_audio/fixed_far_left_source.wav) | [Direct](../../appendix_b/room_audio/fixed_far_left_direct.wav) | [Full](../../appendix_b/room_audio/fixed_far_left_full.wav) |
| Far right, 2.5 m, +30° | [Source](../../appendix_b/room_audio/fixed_far_right_source.wav) | [Direct](../../appendix_b/room_audio/fixed_far_right_direct.wav) | [Full](../../appendix_b/room_audio/fixed_far_right_full.wav) |
| Seeded pos. 1, 1.10 m, −41.2° | [Source](../../appendix_b/room_audio/seeded_1_source.wav) | [Direct](../../appendix_b/room_audio/seeded_1_direct.wav) | [Full](../../appendix_b/room_audio/seeded_1_full.wav) |
| Seeded pos. 2, 1.97 m, +2.4° | [Source](../../appendix_b/room_audio/seeded_2_source.wav) | [Direct](../../appendix_b/room_audio/seeded_2_direct.wav) | [Full](../../appendix_b/room_audio/seeded_2_full.wav) |

<a id="equal-drr-audio"></a>

### 20.2 Equal-DRR Spectral Weighting and $T_{20}$ Extrapolation Definitions (Dedicated Manifest 5 WAVs; E17-11–E17-12, Fig 61)

- **Equal-DRR short RIRs producing different output errors (`E17-11`, `Fig 61`)**: Two short FIRs sharing direct tap `[1, 0, 0]` and equal-energy reflections `[0, 1/2, 1/2]` (Path A) vs. `[0, 1/2, -1/2]` (Path B) have identical RIR DRR (`3.01 dB`), yet on a 2000/4000 Hz two-tone source Path A passes 2 kHz (analytical/PCM NMSE **`0.677`**) while Path B suppresses 2 kHz (NMSE **`0.323`**)—proving RIR DRR alone cannot uniquely predict output distortion without the source spectrum. See [`response_audio/MANIFEST.json`](../../appendix_b/response_audio/MANIFEST.json):
    - [Common Source Reference](../../appendix_b/response_audio/response_source.wav)
    - [Path A Reflection](../../appendix_b/response_audio/response_reflection_a.wav)
    - [Path B Reflection](../../appendix_b/response_audio/response_reflection_b.wav)
    - [Path A Full Output](../../appendix_b/response_audio/response_full_a.wav)
    - [Path B Full Output](../../appendix_b/response_audio/response_full_b.wav)
- **$T_{20}$ time-origin conditioning and truncated-tail bias (`E17-12`)**: Subtract the start time and normalize before fitting large absolute timestamps $[10^{16}, 10^{16}+2, 10^{16}+4]\,\mathrm{s}$ to avoid ill-conditioned design matrices. Distinguish two quantities cleanly: the **fitted 20 dB drop duration** is $\Delta t_{20\,\mathrm{dB}}=-20/\beta$ (`4 s` here), whereas the standard **ISO 3382 extrapolated reverberation time** $T_{20}=-60/\beta=3\Delta t_{20\,\mathrm{dB}}$ (`12 s` here) already scales to 60 dB and must **not** be multiplied by 3 again. Furthermore, truncating an exponential decay with true $T_{60}=0.600\,\mathrm{s}$ at `0.20 s` still crosses the `-25 dB` bracket yet missing tail energy biases extrapolated $T_{20}$ severely downward to **`0.461 s`** (`0.60 s` and `2.00 s` windows recover `0.600 s`).

### 20.3 Appendix B End-to-End Capstone Problems 1–17 Summary (§17.6)

Alongside the 13 standalone code exercises (`E17-01`–`E17-13`), [Appendix B §17.6](../../../../chapters_en/17_appendix-guide.md#sec-17-6) provides **17 cross-chapter end-to-end capstone problems (Problems 1–17)** integrating the entire tutorial:

| Topic Group (Appendix B Section) | Capstone Problems | Integrated Chapters & Verification Tasks |
|---|---|---|
| Fundamentals & Geometry (§17.6.1) | Problems 1–4 | Chapters 1–3: array gain bounds, near-/far-field criteria, ULA/UCA grating lobes, and aperture budgets |
| Localization & Beamforming (§17.6.2) | Problems 5–8 | Chapters 4–5: GCC-PHAT/MUSIC resolution, DSB/MVDR robustness, derivative constraints, and diagonal loading |
| Enhancement, Separation & Tracking (§17.6.3) | Problems 9–13 | Chapters 6–9: AEC delay & double-talk, WPE guard delay, BSS projection back, and multi-target association |
| Engineering Budgets & Selection (§17.6.4) | Problems 14–15 | Chapters 10–11: real-time frame budgets, fixed-point dynamic range, hard constraints, and statistical gates |
| Room Simulation End-to-End Audit (§17.6.5) | Problem 16 | Appendix B `room_audio/` six-position image simulation: jointly verify $T_{20}$, DRR, and SRP-PHAT error |
| Open-Source System Audit (§17.6.6) | Problem 17 | Cross-check upstream interfaces, licenses, and metric boundaries via [Source Reproduction](04_source_reproduction.md) |

```bash
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise
.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py
.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check
```
