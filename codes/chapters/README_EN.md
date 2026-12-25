# Master Index of Pedagogical Code and 283 Audio Experiments (By Chapter)

🌐 [简体中文](README.md) ｜ **English**

**[← Back to Project Home](../../README_EN.md)** · **[Full Curriculum Overview](../../chapters_en/00_overview.md)** · **[Algorithm Coverage Matrix (`COVERAGE_EN.md`)](ch00/COVERAGE_EN.md)** · **[6 Upstream Research Manuals](ch00/research_en/README.md)** · **[Complete Audio Inventory ↓](#audio-inventory)** · **[R01 Real-Array Guide ↓](#real-audio-r01)** · **[MacBook Latency Study ↓](#macbook-audio-latency)**

This directory houses the single source of truth for all **360 stably numbered exercises** and **283 publication-grade WAV audio assets** across the textbook. Under each chapter directory, `core/` contains pure, black-box-free NumPy numerical kernels, while `examples/` contains controlled audio generators and upstream open-source interface probes.

Every shared numerical kernel is implemented exactly once in the chapter where it is first derived and imported directly by later chapters (for example, spatial covariance validation and relative diagonal loading shared by Chapter 4 Capon and Chapter 5 MVDR/LCMV reside solely in [`ch04/core/covariance.py`](ch04/core/covariance.py)). The shared directory `ch00/` hosts the Chapter 0 mathematical foundation kernels and 16 exercises, cross-chapter baseline suites, the main 109-clip audio manifest, repository-wide source lockfiles, and upstream acquisition tools.

## Chapter Runners at a Glance

| Directory | Primary Experiment Modules (Unified Prefix `codes.chapters.`) | Reproduction Scope and Boundaries |
|---|---|---|
| [ch00](ch00/) | `ch00.chapter00_exercises`, `ch00.core.chapter00_math`, `ch00.cross_chapter.*` | `E00-01`–`E00-16`: spherical geometry, $\mathrm{SO}(3)$ rotations, complex phasors/COLA, subspace projections/SVD/Woodbury, Rayleigh quotient/GEV/Khatri–Rao, Wirtinger calculus/NNLS/MM, circular complex Gaussians/CRLB/Wiener/Kalman, Hungarian assignment, and Bessel/Legendre/spherical harmonics; plus cross-chapter exercises, main audio manifest, and upstream lockfiles |
| [ch01](ch01/) | `ch01.chapter01_experiments` | `E01-04`–`E01-11`: finite-record cross-terms, residual delay misalignment, rigid-sphere Woodworth ITD, mixture power, ILD/WNG, frequency-dependent responses, and MEMS dBA noise-floor budgeting; mathematical inputs and actual PCM16 readback separated |
| [ch02](ch02/) | `ch02.chapter02_experiments` | `E02-09`–`E02-20`: wave propagation, DFT/STFT spectra, spatial covariance, sampling, known-excitation sweep deconvolution, and STFT consistency (not anechoic chamber hardware measurements) |
| [ch03](ch03/) | `ch03.chapter03_experiments`, `ch03.coarray_covariance_exercise`, `ch03.examples.self_calibration_demo` | Single-chapter entrypoint `E03-08`–`E03-18`, coarray entrypoint `E03-07`, and standalone externally phase-anchored calibration demo; array geometry, aliasing, baseline calibration, and virtual lag statistics (not fully blind hardware calibration) |
| [ch04](ch04/) | `ch04.chapter04_experiments`, `ch04.doa_resolution_trials` | `E04-08`, `E04-12`–`E04-24`: correlated-error GLS, non-unitary focusing noise coloring, two-frequency unitary focusing rank, analytic root-MUSIC, coherent specular reflection, UCA phase modes, and off-grid $\ell_1$ sparse DOA / SELD $F_{20^\circ}$ coupling; resolution trials retain per-outcome counts and denominators |
| [ch05](ch05/) | `ch05.chapter05_experiments`, `ch05.beamformer_common_input_demo` | Single-chapter entrypoint `E05-05`–`E05-17`; binaural `E05-18`–`E05-20` in `ch05.examples.binaural_beamforming_demo`; `E05-01`–`E05-04` in cross-chapter runners; derivative constraints, per-bin phase, and binaural beamforming verified independently under stated assumptions |
| [ch06](ch06/) | `ch06.chapter06_experiments`, `ch06.aec_algorithm_minicases`, `ch06.aec_partitioned_demo`, `ch06.aec_affine_projection_demo`, `ch06.examples.generate_apa_audio`, `ch06.examples.generate_reference_audio` | `E06-07`–`E06-10`, `E06-12`–`E06-32` plus AEC minicases: known playback gain/tail-echo 6-WAV controls, APA train/holdout separation, PBFDKF double-talk variance inflation, and RES/CNG level matching |
| [ch07](ch07/) | `ch07.chapter07_experiments`, `ch07.wpe_temporal_contract`, `ch07.examples.mint_teaching_demo`, `ch07.examples.generate_delay_audio`, `ch07.examples.audit_upstream_wpe_contracts` | Single-chapter entrypoint `E07-08`–`E07-21`, `E07-01`–`E07-07` in cross-chapter runners; online WPE temporal/tap ordering, design-matrix conditioning, known-arrival/history regression controls, and MINT inverse noise trade-offs |
| [ch08](ch08/) | `ch08.chapter08_experiments`, `ch08.gss_activity_error_demo`, `ch08.examples.mask_representation_demo`, `ch08.examples.generate_css_audio`, `ch08.examples.audit_upstream_separation_contracts` | Single-chapter entrypoint `E08-10`–`E08-27` (including inversion-free rank-1 AuxIVA ISS vs. IP convergence), `E08-01`–`E08-09` in cross-chapter runners; plus activity-annotation sensitivity under fixed density (not the official GPU/CHiME pipeline) |
| [ch09](ch09/) | `ch09.chapter09_experiments`, `ch09.tracking_crossing_dropout_demo` | `E09-06`, `E09-10`–`E09-23`: crossing trajectories (JPDA vs. hard GNN), consecutive dropouts, IMM mode densities, dual-clock track lifecycle, and unit-sphere directional probability updates |
| [ch10](ch10/) | `ch10.chapter10_experiments`, `ch10.spectral_subtraction_demo`, `ch10.sro_closed_loop_demo` | `E10-13`, `E10-18`–`E10-28`: synthetic timestamps, stateful interpolation, noise-PSD mismatch, and reduced-subarray dead-mic recovery (not live soundcard measurements; see MacBook study below) |
| [ch11](ch11/) | `ch11.chapter11_experiments` | `E11-10`–`E11-22`: hard constraints, meeting WER scoring, and FIR tap-length trade-offs (illustrative scores, not commercial product benchmarks) |
| [ch12](ch12/) | `ch12.chapter12_exercises`, `ch12.examples.generate_imaging_audio`, `ch12.examples.audit_upstream_imaging_contracts` | `E12-01`–`E12-18` (Topic I): spherical CSM/PSF, forward vs. bidirectional DAMAS, small active-set NNLS, author full-CSM CLEAN-SC, and objective mismatch |
| [ch13](ch13/) | `ch13.chapter13_exercises`, `ch13.examples.generate_distributed_audio`, `ch13.examples.audit_upstream_distributed_contracts` | `E13-01`–`E13-21` (Topic II): task-specific MWF linear compression, post-broadcast receiver state, GEVD/tree message passing, and DWACD blind SRO activity gating |
| [ch14](ch14/) | `ch14.chapter14_exercises`, `ch14.examples.generate_wearable_audio` | `E14-01`–`E14-16` (Topic III): tetrahedral FOA and rigid-sphere 2nd-order HOA radial boost, active-intensity DirAC, BSM-MagLS, BMVDR reference mixing, cross-modal anti-wind fusion, and hear-through comb filtering |
| [ch15](ch15/) | `ch15.chapter15_exercises`, `ch15.examples.generate_tse_audio` | `E15-01`–`E15-15` (Topic IV): FiLM conditioning, dual-state energy-floor loss, zero-overlap bypass, near-field spherical-wave distance bubble, spatial-spectral TS-VAD/GSS gating, positive AV lag with lip-occlusion fallback, and speaker-embedding crosstalk gating |
| [appendix_a](appendix_a/) | `appendix_a.appendix_a_experiments` | `E16-06`–`E16-15`: complex projection, known-noise GLS weighting, truncation vs. regularization, correlation conjugation, EVD prerequisites, actual PCM readback, and full correlated-noise GLS / simultaneous whitening (`E16-01`–`E16-05` in cross-chapter runners) |
| [appendix_b](appendix_b/) | `appendix_b.appendix_b_experiments`, `appendix_b.interpolation_exercise` | `E17-02`–`E17-13`: main-manifest interpolation PCM, room simulation outputs and provenance bindings, TAC shared channel equivariance, safe energy scales, equal-DRR responses, $T_{20}$ time conditioning with finite-tail EDC, and 6-stage cascade fault attribution |

Execute chapter modules from the repository root using Python's `-m` module runner and the root `.venv` virtual environment:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m codes.chapters.ch04.chapter04_experiments
.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments
```

On a fresh clone, follow [Hands-On Reproduction in the Overview](../../chapters_en/00_overview.md#8-hands-on-reproduction) to set up `.venv`, then run the 16 Chapter 0 mathematical foundation exercises and the three cross-chapter baseline suites. Those scripts print verification metrics to `stdout` without modifying audio files on disk. Always match each printed value to its input convention and unit: `GCC-PHAT tau12 (samples): 3.0` indicates that channel 1 arrives 3 samples later than channel 2 (`187.5 μs` at `16 kHz`); `DSB target response` and `MVDR target response` approach `1`; STFT round-trip reconstruction error sits near floating-point rounding precision. Extremely high matched noise-free AEC ERLE verifies arithmetic convergence, while queue deadline misses reflect synthetic burst workloads rather than live OS audio callbacks.

Legacy `codes.examples.*` and `codes.array_tutorial.*` import paths have been retired from internal interfaces; always use the chapter modules above. `ch00/cross_chapter/` hosts shared baselines (`ch02_05_baselines.py`, `ch06_09_baselines.py`, `front_end_recording.py`) and cross-chapter exercises whose stable IDs are mapped one-to-one in the [Exercises & Audio Manual](ch00/research_en/05_exercises_and_audio.md), preserving a single authoritative implementation per ID.

<a id="audio-inventory" name="audio-inventory"></a>

## Complete 283-WAV Audio Inventory and Execution Modes

The textbook distributes **283 published source WAV files**: **109** in the main manifest, **170** across the **30** standalone mathematical synthesis suites below, and **4** real synchronized/derived clips from DEMAND v1.0. Building the static website stages 283 byte-verified copies under `site/`. Separately, the [course landing-page LOCATA case study](../../assets/readme/cases/locata/NOTICE.txt) provides three homepage listening clips plus the Chapter 5 MVDR baseline (four WAVs total), tracked independently. Audio inside Git-ignored `_downloads/` caches is never counted as a published asset, and file count is neither the number of independent acoustic trials nor the number of distinct algorithms.

The main 109-clip manifest is generated by `codes.chapters.ch00.examples.generate_audio_samples` across 27 chapter-partitioned groups; its authoritative definition lives in [`ch00/audio/MANIFEST.json`](ch00/audio/MANIFEST.json) and [`scripts/code_layout.py`](../../scripts/code_layout.py) (append `--check` to recompute in memory and verify all 109 WAVs read-only). Prepend `codes.chapters.` to each module below and run from the repository root:

| Standalone Directory & Manifest | WAVs | Generator / Experiment Module | Signal Model & Interpretation Boundary |
|---|---:|---|---|
| [ch01/binaural_audio](ch01/binaural_audio/MANIFEST.json) | 5 | `ch01.examples.generate_binaural_cues` | Pure ITD / ILD stereo lateralization cues; synthetic panning, not measured HRTFs |
| [ch01/spectral_audio](ch01/spectral_audio/MANIFEST.json) | 4 | `ch01.examples.generate_spectral_cues` | Known 2-tap directional FIR across flat vs. tilted 2-tone spectra; not blind DOA |
| [ch02/stft_audio](ch02/stft_audio/MANIFEST.json) | 3 | `ch02.examples.generate_stft_convolution` | Exact linear convolution vs. framewise MTF approximation; full filter tail preserved |
| [ch02/sweep_audio](ch02/sweep_audio/MANIFEST.json) | 4 | `ch02.examples.generate_sweep_audio` | Known digital exponential-sweep deconvolution; full 65,536-pt IR vs. 161-pt support separated |
| [ch03/geometry_audio](ch03/geometry_audio/MANIFEST.json) | 3 | `ch03.examples.generate_geometry_audio` | Dual-frequency 6-mic planar geometry disambiguation; steady-window per-bin phase fit |
| [ch03/baseline_audio](ch03/baseline_audio/MANIFEST.json) | 6 | `ch03.examples.generate_baseline_audio` | Known-direction / principal-phase-range 3D baseline calibration; train vs. held-out separated |
| [ch04/reflection_audio](ch04/reflection_audio/MANIFEST.json) | 4 | `ch04.examples.generate_reflection_audio` | Coherent specular reflection false DOA peak; does not execute blind DP-RTF |
| [ch04/focus_audio](ch04/focus_audio/MANIFEST.json) | 4 | `ch04.examples.generate_focus_audio` | Known unitary focusing permutation across two frequencies; not blind full CSSM |
| [ch05/derivative_audio](ch05/derivative_audio/MANIFEST.json) | 4 | `ch05.examples.generate_derivative_audio` | 3-mic point vs. derivative mainlobe constraints; target distortion vs. noise amplification separated |
| [ch05/binaural_beamforming_audio](ch05/binaural_beamforming_audio/MANIFEST.json) | 4 | `ch05.examples.binaural_beamforming_demo --write` | Known target/interferer components, L/R complex transfer ratios & diffuse coherence (`--check` read-only) |
| [ch05/phase_audio](ch05/phase_audio/MANIFEST.json) | 3 | `ch05.examples.generate_phase_audio` | Known per-bin phase distortion; equal output power does not imply small waveform error |
| [ch06/apa_audio](ch06/apa_audio/MANIFEST.json) | 6 | `ch06.examples.generate_apa_audio` | Colored-reference NLMS vs. APA frozen after training; 8,000-sample holdout & 13-pt tail separated |
| [ch06/reference_audio](ch06/reference_audio/MANIFEST.json) | 6 | `ch06.examples.generate_reference_audio` | Known playback gain step & post-stop tail history; properly ordered residual cancels to exact zero |
| [ch07/delay_audio](ch07/delay_audio/MANIFEST.json) | 6 | `ch07.examples.generate_delay_audio` | Known integer arrival delays & single-tap real prediction; mis-indexed guard delay cancels direct path |
| [ch07/mint_audio](ch07/mint_audio/MANIFEST.json) | 6 | `ch07.examples.mint_teaching_demo` | Known sparse 2-channel FIR exact vs. Tikhonov-regularized MINT inverse under post-path noise |
| [ch08/mask_audio](ch08/mask_audio/MANIFEST.json) | 6 | `ch08.examples.mask_representation_demo` | Oracle bounded/unbounded real vs. complex T-F masks; constructed from known components, not blind |
| [ch08/css_audio](ch08/css_audio/MANIFEST.json) | 4 | `ch08.examples.generate_css_audio` | Prescribed 2-slot block polarity flip & gain jump; overlap LS scalar alignment, not blind CSS |
| [ch08/gss_audio](ch08/gss_audio/MANIFEST.json) | 5 | `ch08.examples.gss_teaching_demo` | Controlled `cACGMM → SCM → MVDR` teaching chain (plus `STATE.npz`); not the full GPU/CHiME pipeline |
| [ch09/moving_audio](ch09/moving_audio/MANIFEST.json) | 3 | `ch09.examples.moving_source_audio` | Continuous free-field moving source with exact sample-level trajectory ground truth; synthetic |
| [ch09/tracking_audio](ch09/tracking_audio/MANIFEST.json) | 2 | `ch09.examples.chapter09_tracking_audio` | Readback PCM → GCC-PHAT → gating → Kalman filter; `state_time` vs. availability time separated |
| [ch10/noise_audio](ch10/noise_audio/MANIFEST.json) | 6 | `ch10.examples.generate_noise_mismatch` | Fixed-preamble, target-polluted, and oracle-variance noise PSD controls; not blind adaptive tracking |
| [ch10/channel_audio](ch10/channel_audio/MANIFEST.json) | 6 | `ch10.examples.generate_channel_audio` | Known dead mic 0 (exact zero samples) vs. stale weights vs. reduced-subarray MVDR recomputation |
| [ch11/scenario_audio](ch11/scenario_audio/MANIFEST.json) | 8 | `ch11.examples.generate_selection_audio` | Two acoustic scenarios × 3-tap/9-tap FIR candidates; scenario-weighted vs. worst-case NMSE separated |
| [ch12/imaging_audio](ch12/imaging_audio/MANIFEST.json) | 5 | `ch12.examples.generate_imaging_audio` | Orthogonal phase-coded vs. coherent snapshot synthesis & CSM; power maps are not separated audio |
| [ch13/distributed_audio](ch13/distributed_audio/MANIFEST.json) | 17 | `ch13.examples.generate_distributed_audio` | Known-statistics DANSE compression, stale broadcast, PCM16 transport, 100 ppm SRO & packet-drop controls |
| [ch14/wearable_audio](ch14/wearable_audio/MANIFEST.json) | 6 | `ch14.examples.generate_wearable_audio` | Two-tone air-conduction wind noise + occluded in-ear cross-modal MVDR fusion & 2 ms hear-through comb |
| [ch15/tse_audio](ch15/tse_audio/MANIFEST.json) | 6 | `ch15.examples.generate_tse_audio` | Same-azimuth (0°) near-field spherical-wave target vs. far-field interferer 2-tap causal distance bubble |
| [appendix_a/weighted_audio](appendix_a/weighted_audio/MANIFEST.json) | 5 | `appendix_a.examples.generate_weighted_audio` | Known unequal-variance noise channels: OLS vs. GLS vs. reversed weights (orthogonal tones ≠ independence) |
| [appendix_b/response_audio](appendix_b/response_audio/MANIFEST.json) | 5 | `appendix_b.examples.generate_response_audio` | Two short FIR RIRs with identical RIR DRR producing opposite output errors under a 2-tone source |
| [appendix_b/room_audio](appendix_b/room_audio/MANIFEST.json) | 18 | `appendix_b.examples.room_srp_exercise` | Pinned `pyroomacoustics==0.10.0` 6-position white-noise image-source room simulation (isolated env) |

The first 29 suites run directly in `.venv`: pass `--check` for read-only verification (`binaural_beamforming_demo` replaces `--write` with `--check`), or omit it to rebuild WAVs and `MANIFEST.json`. For Appendix B's room suite, `room_srp_exercise --check` checks fixed geometry inputs only, `codes.chapters.appendix_b.examples.check_room_assets` verifies all 18 published WAVs, `ROOM_RESULTS.png`, and `RESULTS.json` read-only (`--replay` requires an isolated `pyroomacoustics==0.10.0` environment), and `room_srp_exercise --run` generates fresh assets into a new directory; see the [Build Toolchain Guide](../../scripts/README_EN.md#audio-regeneration). Real environmental recordings are verified offline via `codes.chapters.ch02.examples.prepare_real_recordings --check`; full provenance and CC BY-SA 3.0 terms appear in [Real-Array Exercise R01 below](#real-audio-r01).

Every comparison group applies a single shared export gain without per-file peak normalization. Scoring fixes the reference signal, known sample alignment, and half-open steady evaluation window before reporting analytic, float64 component, and readback PCM16 integer (`E`, `D`, `E/D`) metrics separately. Because multichannel playback may downmix automatically, ear listening never replaces per-channel phase or CSM checks; exact-zero cancellation residuals and dead-mic zero channels are intentional controls.

## Chapter-by-Chapter Audio Suites, Upstream Audits, and Recording Benchmarks

This section summarizes each chapter's real-recording comparisons, standalone audio highlights, and upstream source probes in strict chapter order. All upstream audit scripts print to `stdout` by default and write only to their respective `*_current.json` when `--report` is explicitly passed, leaving historical reports untouched.

- **Cross-Chapter & Chapter 1**: [`ch00/cross_chapter/front_end_recording.py`](ch00/cross_chapter/front_end_recording.py) compares AEC, WPE, separation, and tracking on the same two-microphone synthetic recording. Chapter 1's `examples/` provides binaural and directional spectral-cue generators plus `libmysofa` loudness normalization and HRIR interpolation probes.
- **Chapter 2**: `E02-14`–`E02-18` audit finite-window STFT convolution, source-noise cross-terms, window normalization, known exponential-sweep FIR identification (`32,000`-sample excitation, three `32,160`-sample responses, scoring the full `65,536`-point IR separately from `161`-tap ground-truth support), and three-frame STFT consistency. `generate_stft_convolution --check` and `generate_sweep_audio --check` verify standalone WAVs; [`audit_upstream_models.py`](ch02/examples/audit_upstream_models.py) invokes bounded `pyroomacoustics`, `acoular`, `doatools`, and `pyfar` methods while logging whole-worktree selection status separately.
- **Chapter 3**: `E03-16` recovers a 3D baseline and fixed relative delay from four known directions under `500 Hz` single-tone phase unwrapping (`[2400, 29600)` steady window, $|\tau| < 1\text{ ms}$), reporting training fit and held-out 5th-direction error separately. `generate_geometry_audio --check` and `generate_baseline_audio --check` verify both audio suites; `ch03.examples.audit_upstream_coarray` audits bounded `doatools` methods and preserves upstream input errors honestly.
- **Chapter 4**: `E04-14` and `E04-17`–`E04-21` cover correlated-error GLS, non-unitary and two-frequency unitary focusing, analytic root-MUSIC, coherent specular reflection false peaks, and exact $Q=2$ CTF prefix ratios. `generate_reflection_audio --check` and `generate_focus_audio --check` verify both suites; `audit_upstream_doa` and `audit_said_compression` probe pinned `pyroomacoustics`/`doatools`/SAID interfaces (see [direct-path screening and ESP-SR](ch00/research_en/01_spatial_and_tracking.md#dp-rtf-espsr) and [SAID](ch00/research_en/01_spatial_and_tracking.md#said-semantic-imaging)).
- **Chapter 5**: [`locata_estimated_steering.py`](ch05/examples/locata_estimated_steering.py) estimates DOA on an official LOCATA development recording and compares against optical-motion-capture steering. `generate_derivative_audio --check`, `binaural_beamforming_demo --check`, and `generate_phase_audio --check` verify the three audio suites; `examples/` also provides upstream beamformer and Intel SOF TDFB audits.
- **Chapter 6**: [`aec_same_input_truth.py`](ch06/examples/aec_same_input_truth.py) defaults to two pinned historical binaries; custom builds require `--build-manifest` with actual SHA-256 digests and build flags so results stay separate from historical numbers (see [AEC Research Notes](ch00/research_en/02_aec_wpe_separation.md#aec)). Local Microsoft AEC Challenge paired recordings stay inside Git-ignored caches and serve solely as fixed-clip interface observations.
- **Chapter 7**: `mint_teaching_demo --check` and `generate_delay_audio --check` verify inverse-filter and arrival-delay suites; `examples/` provides online/offline WPE external comparisons, long-silence recovery boundaries, and pinned NeMo AST static checks.
- **Chapter 8**: `E08-17`–`E08-24` cover whitening vs. independence, joint congruence diagonalization limits, FastMNMF Jacobians, STFT/mixture consistency orderings (reusing Chapter 2's STFT kernel), OverIVA orthogonal background constraints, and shared-clock overlap scalar alignment. `mask_representation_demo --check`, `generate_css_audio --check`, and `gss_teaching_demo --check` (verifying 7 regular assets and `STATE.npz`) run read-only; pinned OverIVA and MeCo boundaries appear in the [Separation Research Manual](ch00/research_en/02_aec_wpe_separation.md).
- **Chapter 9**: 23 exercises, with `E09-18`–`E09-23` covering IMM mode densities across dropouts, PCM single-slot lifecycle, known-pose vMF spherical updates, and JPDA vs. hard GNN on crossing tracks; [`tracking.py`](ch09/core/tracking.py) is the single implementation of continuous white angular-acceleration $Q$. The [Chapter 9 LOCATA front-end recording](../../chapters_en/09_source-tracking.md#locata-dicit-front-end) exercises the 15-microphone pipeline; external audits appear in [`upstream_tracking_contracts_current.json`](ch09/reports/upstream_tracking_contracts_current.json) and [Spatial & Tracking Study](ch00/research_en/01_spatial_and_tracking.md#tracking-contract-audit).
- **Chapter 10**: 28 exercises. Variable-size callback timing in `E10-17` runs inside [`ch00/cross_chapter/engineering_boundary_exercises.py`](ch00/cross_chapter/engineering_boundary_exercises.py), while the [MacBook Air single-mic hardware latency study](#macbook-audio-latency) (Chinese source: [`ch10/examples/macbook_audio_latency/README.md`](ch10/examples/macbook_audio_latency/README.md)) archives a native CoreAudio probe and callback logs. `E10-26`'s [`channel_selection.py`](ch10/core/channel_selection.py) reuses Chapter 5 MVDR for known dead mics; `generate_noise_mismatch --check`, `generate_channel_audio --check`, and [`audit_industrial_contracts.py`](ch10/examples/audit_industrial_contracts.py) keep audio and bounded native probes separate.
- **Chapter 11**: Among `E11-10`–`E11-22`, `E11-11` reports late deliveries, undelivered utterances, and per-scenario denominators side by side (paired with [R01 below](#real-audio-r01) to contrast whole-take vs. worst-1-second blocks), and `E11-20` causal wideband FIR selection runs via `.venv/bin/python -m codes.chapters.ch11.examples.wideband_selection` (see [Chapter 11 E11-20](../../chapters_en/11_selection-guide.md#e11-20-wideband)). `generate_selection_audio --check` verifies 8 dual-scenario WAVs; `audit_meeting_kernel_contracts` executes two pinned MeetEval C++ kernels (13 cases), while `audit_meeting_scoring_interfaces` audits 32 upstream Python modules.
- **Chapter 12 (Topic I)**: 18 read-only exercises, with `E12-15`/`E12-16` contrasting full-CSM Gram vs. scan-domain objectives (Figure 75 evaluates the $151\times 101$ grid). `generate_imaging_audio --check` verifies 5 `24 kHz` WAVs; `audit_upstream_imaging_contracts` and [`audit_damas_author_contracts.py`](ch12/examples/audit_damas_author_contracts.py) (9 small cases: 8 matches, 1 preserved `NameError` on zero CSM) audit pinned Acoular and GPLv3 Python sources without running MATLAB/MEX or wind-tunnel data.
- **Chapter 13 (Topic II)**: 21 read-only exercises. The 17 `16 kHz` WAVs separate `[1600, 30400)` steady and `[16000, 16800)` packet-drop windows across 9 bound sources (`generate_distributed_audio --check` verifies 18 regular members); known `100 ppm` linear SRC changes response and noise statistics rather than performing blind SRO estimation. Real-recording comparisons include the [phone clock experiment](ch13/examples/clock_recovery.py) (`--libriwasn` for public recordings), [original DWACD](ch13/examples/dwacd_recording.py), and [packet-trace example](ch13/examples/network_clock_trace.py); upstream audits run 3 `paderwasn` AST helpers plus static MATLAB inspection.
- **Chapter 14 (Topic III)**: 16 read-only exercises; `generate_wearable_audio --check` verifies 7 regular members and 6 bound sources across 6 `16 kHz` WAVs scored separately in analytic, float, and integer PCM domains over `[1600, 30400)`.
- **Chapter 15 (Topic IV)**: 15 read-only exercises; `generate_tse_audio --check` verifies 7 regular members and 6 bound sources. Meeting-recording benchmarks run via [`ami_meeting_comparison.py`](ch15/examples/ami_meeting_comparison.py) and [`run_ami_sot.py`](ch15/examples/run_ami_sot.py) (comparing two-mic GSS, single-mic control, `dicow`, and SOT over matched cuts, archived in [`ami_meeting_comparison.json`](ch15/reports/ami_meeting_comparison.json)), plus [`score_meeting_transcripts.py`](ch15/examples/score_meeting_transcripts.py) for rescoring published NOTSOFAR transcripts.
- **Appendix A (Chapter 16)**: 15 exercises. `E16-07` runs `appendix_a.examples.check_main_math_audio` across all 20 main-manifest sources before reading 3 impulse WAVs; `E16-14`'s 5 known-noise-weight WAVs are verified via `generate_weighted_audio --check`; `E16-15` uses a full off-diagonal noise covariance to verify negative GLS weights and simultaneous whitening. `audit_upstream_solver_contracts` executes the pinned `pb_bss` module from verified bytes (4 original cases, 4 complex/batch controls, 2 NumPy controls).
- **Appendix B (Chapter 17)**: 13 exercises spanning main interpolation PCM, TAC channel permutation equivariance, safe dB energy scales, `E17-11` equal-DRR 5-WAV controls (`generate_response_audio --check`), `E17-12` $T_{20}$ time conditioning and finite-tail truncation, and `E17-13` 6-stage cascade attribution. `check_room_assets` audits all 21 regular room members and 18 PCM WAVs; `audit_tac_contracts` verifies 10 AST interface invariants read-only without importing PyTorch.

## Code Conventions, Asset Provenance, and Dual Licensing

The programs here turn textbook equations into minimal, inspectable experiments for verifying tensor shapes, units, delay signs, and failure boundaries—they are not drop-in commercial audio front ends (real-time threads, OS drivers, fixed-point DSP, pretrained weights, and field calibration require the engineering layers of Chapter 10). Before comparing numbers, confirm tensor layouts and phase signs: several spatial/spectral modules use `(channels, freq_bins, frames)`, whereas WPE and separation modules use `(freq_bins, channels, frames)` and require explicit axis transposition.

All audio manifests and key reports bind both the **relative paths and full SHA-256 digests** of every participating generator source; fix generator source files, regenerate, run `--check`, and rebuild affected figures/pages rather than hand-editing generated files. Upstream projects are tracked in [`ch00/SOURCES.lock.json`](ch00/SOURCES.lock.json) and [`ch00/ARCHIVE_SOURCES.lock.json`](ch00/ARCHIVE_SOURCES.lock.json), with historical lockfile bytes preserved under [`ch00/source_snapshots/`](ch00/source_snapshots/) and audited read-only by [`ch00/core/source_history.py`](ch00/core/source_history.py) (see [Historical Source Bindings](ch00/research_en/04_source_reproduction.md#historical-source-bindings)). As of 2026-11-17, 112 of 129 Git projects have `fetch_enabled` checkouts, with [`ch00/SOURCE_STATUS.json`](ch00/SOURCE_STATUS.json) recording 89 passing, 22 legacy 20-rule sparse checkouts preserved untouched, 17 `index_only`, and 1 local-modification failure; HARKTOOL5 and Vo RFS are tracked separately in the archive lockfile. Downloaded trees remain inside Git-ignored `_downloads/` and are never committed.

**Dual-License Notice**: Original software, numerical cores, scripts, and tests in this repository are licensed under the **MIT License** ([`../../LICENSE`](../../LICENSE)), while original textbook prose, upstream research manuals, and pedagogical figures are licensed under **CC BY-NC-SA 4.0** ([`../../LICENSE-DOCS`](../../LICENSE-DOCS)). Third-party code (`NumpyOnlineWPE011`, vendored MathJax/SRE), public acoustic datasets (DEMAND NRIVER under CC BY-SA 3.0; LOCATA excerpts under ODC-By 1.0), and local upstream checkouts under `_downloads/` are **not relicensed** and retain their original licenses (see [`THIRD_PARTY_EN.md`](ch00/THIRD_PARTY_EN.md)).

## Technical Audio Verification and Human Listening Protocol

All **283 published WAV files** are guarded by live deterministic verification gates: running each suite's `--check` mode, `appendix_b.examples.check_room_assets`, `ch02.examples.prepare_real_recordings --check`, and `.venv/bin/python scripts/run_portable_ci.py` verifies PCM16 format, frame counts, channel counts, shared export gains, per-file SHA-256 digests, and integer steady-window metrics (`E`, `D`, `E/D`). Note that zero full-scale endpoint samples (`±32767`/`-32768`) do not guarantee absence of clipping: the main-manifest clipping fault exercise deliberately hard-clips at a lower fixed digital threshold.

Human subjective listening is tracked strictly separately from automated technical checks. Currently **0** formal human listening sessions have been recorded; the internal QA guidelines below support self-study and future auditioning without claiming compliance with ITU-R BS.1534 (MUSHRA) or other formal subjective standards:

1. Turn playback volume down before starting, disable OS loudness normalization, keep playback gain identical within each comparison group, and audition attack, steady state, transitions, and release tails in full.
2. Inspect multichannel files channel by channel rather than relying on player downmixing; comparison groups may be blinded in a fixed randomized order before revealing labels.
3. Distinguish intentional controls (exact-zero residuals, dead-mic zero channels, packet-loss gaps, gain steps, polarity flips) from unintended synthesis artifacts; when in doubt, inspect readback PCM waveforms and signal equations before modifying generator source.
4. Pure mathematical tones and synthetic noise never receive natural-speech intelligibility scores, and DEMAND environmental excerpts lacking clean speech references cannot be used to claim SNR gains from level drops.

---

<a id="real-audio-r01"></a>

## Real-Array Recording Exercise R01: Correlated Noise and Zero-Delay Averaging (`ch02/real_audio/`)

> Complete English translation of [`ch02/real_audio/README.md`](ch02/real_audio/README.md) (included here so `codes/chapters/ch02/real_audio/` preserves its exact 8-file directory membership enforced by `prepare_real_recordings.py --check` and `build_site.py`).

These files are excerpted from the `NRIVER` scene of DEMAND 1.0—real flowing stream water recorded outdoors by a synchronized 16-microphone array, rather than synthetic speech, room-impulse-response convolution, or stitched single-microphone takes. Exercise `R01` compares the digital power of 2-channel and 16-channel zero-delay equal-weight averaging to test the textbook simplifying assumption that noise is **mutually uncorrelated across channels**.

There is no clean speech reference, no ground-truth source coordinate, and no target talker. This exercise does **not** compute SNR, SI-SDR, DOA error, or speech intelligibility, nor does it describe the drop in averaged digital power as a speech enhancement gain.

### Provenance, License, and Acquisition Conditions

The upstream dataset is *DEMAND: a collection of multi-channel recordings of acoustic noise in diverse environments* by Joachim Thiemann, Nobutaka Ito, and Emmanuel Vincent (Version 1.0, released June 9, 2013). Both the [official Zenodo record](https://zenodo.org/records/1227121) and Section 5 of the [official documentation (`DEMAND.pdf`)](https://zenodo.org/records/1227121/files/DEMAND.pdf?download=1) explicitly license the audio recordings, documentation, and MATLAB scripts under **CC BY-SA 3.0**; the excerpted and averaged WAV files in `codes/chapters/ch02/real_audio/` retain that exact dataset license. Full author attribution, provenance, and modification details are preserved in [`ch02/real_audio/ATTRIBUTION.txt`](ch02/real_audio/ATTRIBUTION.txt), and the license pointer is in [`ch02/real_audio/LICENSE.txt`](ch02/real_audio/LICENSE.txt). This dataset license does not alter the MIT / CC BY-NC-SA 4.0 dual license governing this repository's independent original code and prose.

Section 3 of the official documentation records that 16 omnidirectional Sony ECM-C10 electret microphones were connected to a single Inrevium / Tokyo Electron Device TD-BD-16ADUSB capture unit with the array plane parallel to the ground. Captured originally at `48 kHz`, this exercise uses the upstream `16 kHz` version resampled by the authors with MATLAB R2012a `resample`. Every upstream `16 kHz` WAV has an exact length of **4,800,064** sample frames (`300.004 s`); do not treat the prose approximation "~300 seconds" as the exact frame count.

`arraypos.m` inside the official `scripts.zip` specifies the nominal 4-row staggered planar coordinates. Letting $h = \sqrt{0.05^2 - 0.025^2}\,\mathrm{m}$, the coordinates of each row are given below, where the four $y$ values in each row correspond sequentially to the four channel indices:

| Channels | $x$ (m) | $y$ (m) |
|---|---:|---|
| 1–4 | $0$ | `0`, `0.05`, `0.10`, `0.15` |
| 5–8 | $h$ | `0.025`, `0.075`, `0.125`, `0.175` |
| 9–12 | $2h$ | `0`, `0.05`, `0.10`, `0.15` |
| 13–16 | $3h$ | `0.025`, `0.075`, `0.125`, `0.175` |

These are upstream local array coordinates with the origin at Channel 1; they are not used to define the far-field source azimuth convention of this textbook. Official documentation notes mounting tolerances of roughly `±2 mm` relative to nominal coordinates and explicitly states that channel gains were **not** mutually calibrated. This exercise preserves the raw channel gain differences without estimating gain or phase calibration factors.

### Files and Preprocessing

We deterministically extract the half-open sample interval **`[0, 160000)`** across every channel—the first `10 s` at `16 kHz`—rather than searching across windows to cherry-pick a favorable segment. All four files share a common export gain of **`1`**, with no DC removal, no time shifting, no per-file peak normalization, and no dithering. Averaged waveforms undergo a single round-to-nearest-even step back to signed 16-bit PCM (`PCM16`).

| File | Channels | Contents |
|---|---:|---|
| [`demand_nriver_16ch_10s.wav`](ch02/real_audio/demand_nriver_16ch_10s.wav) | 16 | Synchronized excerpt of raw channels 1–16, sample-identical to upstream; for programmatic analysis |
| [`demand_nriver_ch01_10s.wav`](ch02/real_audio/demand_nriver_ch01_10s.wav) | 1 | Raw channel 1; mono listening baseline |
| [`demand_nriver_mean02_10s.wav`](ch02/real_audio/demand_nriver_mean02_10s.wav) | 1 | Zero-delay equal-weight average of raw channels 1 and 2 |
| [`demand_nriver_mean16_10s.wav`](ch02/real_audio/demand_nriver_mean16_10s.wav) | 1 | Zero-delay equal-weight average of raw channels 1–16 |

Turn your device volume down before listening. Multichannel verification never relies on browser downmixing; audition the three mono files while keeping player and hardware volume settings identical. This repository performs deterministic file readback and numerical checks rather than standardized subjective listening tests, and the environmental scene label does not constitute a manual human-listening guarantee of zero speech or privacy-sensitive content across the full recording.

### R01 Problem Statement, Calculation, and Solution

Divide signed 16-bit PCM integers by `32768` to obtain digital amplitudes $x_m[n]$. Over $T = 160000$ samples, compute the **uncentered second-order moment** $R_{ij} = T^{-1}\sum_n x_i[n]x_j[n]$ rather than the mean-centered sample covariance. Evaluate the digital power of the first-$M$-channel sample mean and compare two expressions:

- **Retaining all cross-terms**: $P_{\mathrm{mean}} = M^{-2}\sum_{i,j=1}^{M} R_{ij}$.
- **Omitting cross-terms (diagonal-only prediction)**: $P_{\mathrm{diag}} = M^{-2}\sum_{i=1}^{M} R_{ii}$.

Notice that $P_{\mathrm{diag}}$ still retains each channel's actual power $R_{ii}$ without assuming equal channel gains; it matches the true mean power only when off-diagonal cross-terms are negligible. For signals with non-zero mean, statistical independence alone does not eliminate off-diagonal terms in an uncentered second-order moment matrix.

**Problem requirements**: Reproduce all quantities above for $M = 2$ and $M = 16$, read back the exported WAVs to compute $P_{\mathrm{PCM}} = T^{-1}\sum_n y_{\mathrm{PCM}}[n]^2$, and evaluate $10\log_{10}(P_{\mathrm{PCM}} / P_{\mathrm{diag}})$. Explain both the pre- vs. post-quantization difference and why these numbers cannot be interpreted as SNR gain.

| Quantity | 2 Channels ($M=2$) | 16 Channels ($M=16$) |
|---|---:|---:|
| Mean channel second moment $M^{-1}\sum_i R_{ii}$ | $1.1306449302\times 10^{-5}$ | $1.0971965890\times 10^{-5}$ |
| Diagonal-only prediction $P_{\mathrm{diag}}$ | $5.6532246512\times 10^{-6}$ | $6.8574786810\times 10^{-7}$ |
| Cross-term contribution $M^{-2}\sum_{i\ne j} R_{ij}$ | $1.0304891010\times 10^{-6}$ | $1.1240677806\times 10^{-6}$ |
| Pre-quantization mean power $P_{\mathrm{mean}}$ | $6.6837137521\times 10^{-6}$ | $1.8098156487\times 10^{-6}$ |
| Exported WAV readback power $P_{\mathrm{PCM}}$ | $6.6837332095\times 10^{-6}$ | $1.8098752073\times 10^{-6}$ |
| Readback power vs. diagonal prediction (dB) | `0.7272` | `4.2148` |
| Readback power vs. Channel 1 (dB) | `−2.2566` | `−7.9303` |

Power is measured in squared digital full-scale amplitude ($\mathrm{FS}^2$), not $\mathrm{Pa}^2$ or $\mathrm{dB\ SPL}$. For instance, at $M = 2$, $5.6532246512\times 10^{-6} + 1.0304891010\times 10^{-6} \approx 6.6837137521\times 10^{-6}$; values in the table are rounded only at the final step, with full precision stored in [`ch02/real_audio/MANIFEST.json`](ch02/real_audio/MANIFEST.json). Because sample-mean rounding introduces at most **0.5 PCM integer LSB** of error, readback power $P_{\mathrm{PCM}}$ differs slightly from pre-quantization power $P_{\mathrm{mean}}$.

In this excerpt, omitting cross-terms underestimates the averaged digital power—and as the channel count grows from 2 to 16, that discrepancy widens rather than disappearing. Nevertheless, because this recording contains neither separate target/noise components nor channel calibration, a drop in digital level cannot prove target preservation, speech quality improvement, or theoretical white-noise gain.

Splitting the exact same 10-second excerpt into ten consecutive non-overlapping 1-second blocks yields the following per-block values of $10\log_{10}(P_{\mathrm{PCM}} / P_{\mathrm{diag}})$:

| Time Interval (s) | 2 Channels (dB) | 16 Channels (dB) |
|---|---:|---:|
| `[0, 1)` | `2.3554` | `9.4000` |
| `[1, 2)` | `2.1631` | `8.9257` |
| `[2, 3)` | `1.9303` | `8.8156` |
| `[3, 4)` | `0.7846` | `4.8776` |
| `[4, 5)` | `1.2306` | `5.4636` |
| `[5, 6)` | `1.1798` | `2.2286` |
| `[6, 7)` | `0.3278` | `2.7152` |
| `[7, 8)` | `0.2521` | `3.4738` |
| `[8, 9)` | `0.4841` | `3.3094` |
| `[9, 10)` | `1.3646` | `5.3188` |

These are observations from ten adjacent 1-second blocks of one continuous take—not ten independent trials, not a confidence interval, and not a characterization of all river recordings. Full-excerpt dB ratios must always be computed by pooling linear power across the entire `160,000`-sample window before taking $10\log_{10}$, never by averaging the ten per-block dB figures.

### Steps to Preserve When Recomputing R01

1. Decode the 16-channel interleaved `PCM16` data into a `(160000, 16)` integer array and cast to `float64` **before** squaring or matrix multiplication to avoid 16-bit integer overflow. Divide by `32768` to form the uncentered second-order moment; do not subtract channel means while comparing against the numbers above.
2. Average the first 2 or first 16 channels sample by sample, evaluating the diagonal-only prediction, theoretical pre-quantization mean power (with cross-terms), and exported readback `PCM16` power separately. Cross-check the off-diagonal sum via $P_{\mathrm{mean}} - P_{\mathrm{diag}}$.
3. Compute both numerator and denominator linear powers over the full `160,000`-sample record before applying $10\log_{10}$. Score the ten adjacent 1-second blocks individually rather than averaging block dB values into a full-excerpt metric.
4. Keep playback gain constant across the three mono listening files; never use automatic browser downmixing of the 16-channel file as a stand-in for 2-channel or 16-channel equal-weight averaging.

All figures here describe this fixed 10-second excerpt rather than clean speech/noise component ground truth. Published real environmental audio inside `codes/chapters/` consists solely of these four WAVs in `ch02/real_audio/` (paired AEC recordings in the ignored `_downloads/` cache belong to a separate local interface check and are not distributed on the website).

### Offline Verification and Re-Extraction

Because all four compact WAVs (`6,080,176` bytes total) are included in the repository, routine verification runs completely offline without modifying assets:

```bash
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check
.venv/bin/python -m unittest discover -s tests -p 'test_codes_real_recordings.py' -v
```

Running `prepare_real_recordings.py` with no flags likewise executes read-only verification: checking pinned raw PCM SHA-256 digests, recomputing derived PCM waveforms, verifying WAV headers, and auditing every metric in `MANIFEST.json` (plus sample-for-sample verification against the upstream ZIP whenever present in the local cache). Explicitly downloading the upstream archive (`~98.7 MB`, stored in a Git-ignored cache) and re-extracting uses:

```bash
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --download
# Re-extract offline when the pinned upstream archive is already cached locally:
.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --prepare
```

The pinned URL is `https://zenodo.org/records/1227121/files/NRIVER_16k.zip?download=1`, with upstream-published MD5 `54264db61d3fe073fb81f2e40e0d19b5` and locally verified SHA-256 `98e3a3f05a7234ea07619d965bafeea68a100bbce5c9269b7487393e3b559660`. Implementation details live in [`ch02/core/real_recordings.py`](ch02/core/real_recordings.py) and [`ch02/examples/prepare_real_recordings.py`](ch02/examples/prepare_real_recordings.py); pinned inputs, raw coordinates, processing parameters, per-file SHA-256 digests, and full 10-block metrics live in [`ch02/real_audio/MANIFEST.json`](ch02/real_audio/MANIFEST.json).

---

<a id="macbook-audio-latency"></a>

## MacBook Air Built-In Audio Latency Measurement (`ch10/examples/macbook_audio_latency/`)

> Complete English translation of [`ch10/examples/macbook_audio_latency/README.md`](ch10/examples/macbook_audio_latency/README.md) (placed here so `ch10/examples/macbook_audio_latency/sha256.txt` preserves every archived file byte-for-byte without modification).

Recorded on 2026-11-12 (`Asia/Shanghai`) on a MacBook Air (`Mac17,3`) running macOS 26.6.1 (`25G76`) with Core Audio / PortAudio `19.7.0-devel` using a `48 kHz` full-duplex stream. The probe captures one input channel from the built-in microphone endpoint and sends the same low-amplitude probe signal to both output channels of the built-in speaker endpoint (application-layer channel counts). System playback volume read `26%` before the session and `64%` afterward without per-trial logging, so results should not be interpreted as fixed-SPL measurements. No external audio interface was attached, and placement, room distance, and SPL were not separately calibrated.

### Acoustic Loopback

The probe emits a `20 ms`, `900–4500 Hz` chirp and locates its normalized cross-correlation peak in the recorded microphone stream. Offset is measured from the submitted output sample index to the captured input sample index, spanning playback, acoustic propagation, capture, and host buffering. Each callback block size opens a fresh duplex stream.

| Callback Block Size | Active Trials | Median Loopback Offset | Within-Stream Range |
|---:|---:|---:|---:|
| 128 samples | 20 | 106.31 ms | 106.31–106.31 ms |
| 480 samples | 20 | 115.73 ms | 115.73–115.73 ms |

Across 8 silent-output control windows, the maximum absolute normalized correlation peak was `0.109`; across active trials, the minimum first-return correlation peak was `0.659`. A separate 128-sample duplex stream measured a `105.60 ms` first-peak offset, showing tight stability within one stream while stream re-opening can land on a different initial buffer pairing (not attributed to a single buffer stage here). See [Android Acoustic Loopback & Normalized Correlation Methodology](https://source.android.com/docs/core/audio/latency/measure#technique).

### Within-Stream Forwarding Control

Inside a single 128-sample duplex stream, the captured probe segment was alternately forwarded back to the speaker after programmed buffers of `60 ms` and `100 ms` (16 trials per setting). Verification confirmed that every forwarded sample originated from the scheduled capture slot with no clipping. Normalized cross-correlation against the actual submitted `2,700`-sample forwarded waveform locates the second acoustic return; adding the programmed buffer yields the interval between corresponding segments across the two captures (correlation peaks identify best window matches rather than separately surveyed direct-path arrival instants).

| Programmed Buffer | Median Two-Capture Segment Interval | Median Same-Tag ADC→DAC Callback Timestamp Estimate |
|---:|---:|---:|
| 60 ms | 165.60 ms | 73.58 ms |
| 100 ms | 205.60 ms | 113.58 ms |

Across the 16 paired trials, the acoustic interval difference is `40.00–40.02 ms` and the paired timestamp difference is approximately `40.00 ms`. Because the acoustic interval includes a second speaker-to-microphone pass whereas the timestamp estimate uses driver-reported first-sample timestamps plus intra-block offsets, their absolute values refer to different measurement points and are not directly interchangeable (no independent two-channel recorder calibrated absolute ADC→DAC time). Across 15,314 callbacks in the four formal streams, PortAudio reported zero status flags (see [PortAudio `PaStreamCallbackTimeInfo` Documentation](https://files.portaudio.com/docs/v19-doxydocs/structPaStreamCallbackTimeInfo.html)).

These measurements apply solely to this machine's single-mic path under short-duration load; multi-mic sync, DOA, beamforming, production stress tail latency, and power consumption are not extrapolated from these figures. Measurement source, per-trial metrics, and callback logs are archived verbatim in [`ch10/examples/macbook_audio_latency/`](ch10/examples/macbook_audio_latency/) (raw recorded waveforms are excluded from the repository).

### Verifying Archived Logs and Re-Running

From `codes/chapters/ch10/examples/macbook_audio_latency/`, verify archived file digests and recompute the 32 ADC→DAC tag pairings and acoustic peak conversions:

```sh
shasum -a 256 -c sha256.txt
python3 verify_timestamps.py
```

Each forwarded trial's buffer length is governed by its per-trial `programmed_delay_ms` field (the outer group field stores the initial setting only). Re-running live measurements requires a Mac with PortAudio headers/libraries and NumPy, writing new data into an isolated temporary directory (confirm the first arrival falls inside your gate before running `paired`; on the archived machine the gate starts at sample `4100` with length `2700` and searches `75–150 ms` post-forward):

```sh
src="$(pwd)"
work="$(mktemp -d)"
cd "$work"
cc -O2 -Wall -Wextra -I/opt/homebrew/include "$src/bench.c" \
  -L/opt/homebrew/lib -lportaudio -o bench
./bench null 128 8 1 0 0 0 >null.device.txt
./bench base128 128 20 0 0 0 0 >base128.device.txt
./bench base480 480 20 0 0 0 0 >base480.device.txt
./bench paired 128 32 0 -2880 4100 2700 >paired.device.txt
python3 "$src/analyze.py" .
```
