# Runnable Code Guide & 283-WAV Audio Inventory

🌐 [简体中文](README.md) ｜ **English**

**[← Back to Project Home](../../README_EN.md)** · **[Full Curriculum Overview](../../chapters_en/00_overview.md)** · **[Text–Code–Test Coverage Matrix (`COVERAGE_EN.md`)](ch00/COVERAGE_EN.md)** · **[18 Pure-NumPy Micro-Toys](../../micro_toys/README_EN.md)** · **[360-Exercise Solutions](../../solutions/README_EN.md)** · **[6 Upstream Research Manuals](ch00/research_en/README.md)** · **[283-WAV Inventory ↓](#audio-inventory)** · **[R01 Real-Array Guide ↓](#real-audio-r01)** · **[MacBook Latency Study ↓](#macbook-audio-latency)**

This page is the hands-on guide to **running scripts, locating chapter kernels, and verifying published audio**. For full equation–code–exercise–test mappings see [`ch00/COVERAGE_EN.md`](ch00/COVERAGE_EN.md); for upstream repository walkthroughs see [`ch00/research_en/README.md`](ch00/research_en/README.md). Within the textbook's four-layer physical architecture, each directory has a clear role:

- **Micro-toys & offline real samples ([`micro_toys/`](../../micro_toys/README_EN.md))**: Provides **18 self-contained pure-NumPy micro-toys** (`toy01`–`toy18` plus shared loader `_real_audio.py`) backed by [`micro_toys/real_samples/`](../../micro_toys/real_samples/MANIFEST.json) (8 16 kHz PCM16 real physical WAVs / 1.81 MiB) for sub-1.5 s real-recording runs, fault injection, and student verification;
- **Zero-Oracle Real-Audio Clinic v3 ([`assets/real_audio_clinic_v3/`](../../assets/real_audio_clinic_v3/MANIFEST.json)) & offline lab audio ([`assets/readme/lab/real_audio/`](../../assets/readme/lab/real_audio/MANIFEST.json))**: Houses **16 groups / 66 tracks** of real multi-mic recordings and official paper demo A/B comparisons (`13.02 MiB`, 0 Oracle / 0 synthetic / 0 pure tones, with legacy [`assets/real_audio_clinic/`](../../assets/real_audio_clinic/MANIFEST.json) 12 groups / 53 clips preserved for compatibility) and the 7-lab offline real multi-channel bundle (27 WAVs / 23 presets / 8.33 MiB);
- **Standalone solutions & deep dives ([`solutions/`](../../solutions/README_EN.md), [`deep-dives_en/`](../../deep-dives_en/README.md))**: Houses worked solutions to all 360 standard exercises (36 bilingual chapter manuals under isolated `\tag{S{c}-k}` numbering with zero cross-volume collisions), the perceptual triage cheatsheet, 18 chapter math toolboxes, and extended derivation manuals;
- **This directory (`codes/chapters/`)**: Focuses on black-box-free pure-NumPy reference kernels, 360-exercise dual-track CLI verification, pinned upstream contract audits, and sample-exact verification of the 283 controlled-boundary companion WAVs.

Under each chapter directory, `core/` holds pure, black-box-free NumPy numerical kernels, while `examples/` holds controlled audio generators and upstream interface probes. Every shared kernel is implemented once in the chapter where it is first derived and imported directly by later chapters (for example, covariance validation and relative diagonal loading shared by Chapter 4 Capon and Chapter 5 MVDR/LCMV live solely in [`ch04/core/covariance.py`](ch04/core/covariance.py)). The shared directory `ch00/` hosts the quickstart demo, the dual-track CLI helper, Chapter 0's 16 math foundation exercises, cross-chapter baselines, the main 109-clip audio manifest, and upstream lockfiles.

## Quickstart & Unified Dual-Track CLI

After creating the root `.venv` as shown in [Hands-On Reproduction](../../chapters_en/00_overview.md#8-hands-on-reproduction--companion-audio), start with the zero-setup two-microphone demo [`ch00/quickstart_two_mic.py`](ch00/quickstart_two_mic.py) (matching the [15-Minute Quick-Start Lab](../../chapters_en/00a_quickstart.md)):

```bash
# Step 1: print an aligned summary table and physical takeaway (writes no files by default)
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en

# Custom parameters, Chinese default table, strict JSON, or shared-gain WAV export
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --angle 30 --spacing-cm 4 --snr-db 6 --en
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --json
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --save-dir /tmp/two_mic_demo
```

With default parameters (2 mics at `4.0 cm`, `16 kHz`, `+30.0°`, `6.0 dB` single-mic SNR), GCC-PHAT estimates `+30.16°` (`+58.59 μs`), and two-mic Delay-and-Sum (DSB) yields `+3.02 dB` net SNR gain (matching the `+3.01 dB` two-mic limit) with `100.00%` target power retention.

### Unified Dual-Track Chapter CLI ([`ch00/cli_summary.py`](ch00/cli_summary.py))

Chapter exercise runners follow the shared dual-track CLI interface in [`ch00/cli_summary.py`](ch00/cli_summary.py) (`run_chapter_cli`), separating human terminal reading from automated regression testing without writing audio files to disk:

| Mode | Command Example (from repository root) | Output & Use Case |
|---|---|---|
| **Human summary (default)** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments` | Aligned summary table with physical units and folded array bounds (avoids flooding the terminal) |
| **List exercises** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --list` | Lists all stable exercise IDs and concise topics in the module |
| **Single exercise** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --exercise E04-12` | Runs and expands all scalar fields and array bounds for one exercise ID |
| **Strict machine JSON** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --json` | Emits strict finite UTF-8 JSON (`allow_nan=False`, full raw arrays) for unit tests and scripts |
| **English summary** | `.venv/bin/python -m codes.chapters.ch04.chapter04_experiments --en` | Uses English table headings and hints in summary, `--list`, or `--exercise` mode |

> Note: Across the repository, **38** chapter/exercise dual-track CLIs (35 calling `run_chapter_cli` directly plus 3 extended-argument runners—`ch00.chapter00_exercises`, `ch04.doa_resolution_trials`, and `ch15.chapter15_exercises`—reusing the `cli_summary` formatters) expose all five modes above; together with the quickstart runner `ch00.quickstart_two_mic`, **39** `--en` bilingual CLIs guarantee zero CJK leakage in English view. Remaining standalone scripts (such as `ch02_05_baselines` and `ch06_09_baselines`) emit strict finite JSON or text summaries directly and remain read-only module entrypoints via `.venv/bin/python -m codes.chapters.<module>`. Always match printed numbers to their units and sign conventions (e.g., `GCC-PHAT tau12 (samples): 3.0` means Mic 1 lags Mic 2 by 3 samples; very high matched noise-free AEC ERLE is an arithmetic convergence check rather than hardware performance). For local website preview and the seven browser labs, see [`scripts/serve_site.py`](../../scripts/serve_site.py) and [`assets/readme/lab/`](../../assets/readme/lab/README_EN.md).

## Chapter Kernels & Experiment Runners

All **360 stably numbered exercises** (`E00-01`–`E17-13`) are organized by chapter below. Prepend `codes.chapters.` when invoking any module from the repository root (legacy `codes.examples.*` and `codes.array_tutorial.*` paths have been retired):

| Directory | Shared Kernels & Primary Runners (prefix `codes.chapters.`) | Exercise IDs & Scope Boundaries |
|---|---|---|
| [ch00](ch00/) | `ch00.quickstart_two_mic`, `ch00.cli_summary`, `ch00.chapter00_exercises`, `ch00.core.chapter00_math`, `ch00.cross_chapter.*` | Two-mic quickstart, dual-track CLI helper, `E00-01`–`E00-16` math foundations, cross-chapter baselines (`ch02_05_baselines`, `ch06_09_baselines`, `front_end_recording`), main audio manifest, and upstream lockfiles |
| [ch01](ch01/) | `ch01.chapter01_experiments`, `ch01.core.spatial_coherence_and_dba` | `E01-04`–`E01-11`: finite-record cross-terms, Woodworth ITD, ILD/WNG, spatial noise coloring, and MEMS dBA budgeting; mathematical inputs and PCM16 readback separated |
| [ch02](ch02/) | `ch02.chapter02_experiments`, `ch02.core.{spectral,deconvolution,diffuse_and_fractional,real_recordings}` | `E02-09`–`E02-20`: wave propagation, STFT/iSTFT, sweep regularized deconvolution, diffuse coherence, and fractional delay; plus DEMAND R01 read-only checker |
| [ch03](ch03/) | `ch03.chapter03_experiments`, `ch03.coarray_covariance_exercise`, `ch03.examples.self_calibration_demo`, `ch03.core.{geometry,covariance,calibration,baseline_calibration,baffle_and_vent}` | Single-chapter `E03-08`–`E03-18`, coarray `E03-07`, and externally phase-anchored calibration; geometry, aliasing, baseline calibration, and baffle/vent physics (not blind hardware calibration) |
| [ch04](ch04/) | `ch04.chapter04_experiments`, `ch04.doa_resolution_trials`, `ch04.core.{doa,covariance,uca_cdr}` | `E04-08`, `E04-12`–`E04-24`: GCC/SRP-PHAT, Capon/MUSIC/ESPRIT, wideband focusing, coherent reflection, UCA phase modes, and blind CDR screening |
| [ch05](ch05/) | `ch05.chapter05_experiments`, `ch05.beamformer_common_input_demo`, `ch05.examples.binaural_beamforming_demo`, `ch05.core.{beamforming,gsc,dma_kronecker}` | Single-chapter `E05-05`–`E05-17`, binaural `E05-18`–`E05-20`, `E05-01`–`E05-04` in cross-chapter runners; derivative constraints, stateful GSC, DMA, and Kronecker beamforming |
| [ch06](ch06/) | `ch06.chapter06_experiments`, `ch06.aec_algorithm_minicases`, `ch06.aec_advanced_exercises`, `ch06.aec_partitioned_demo`, `ch06.aec_affine_projection_demo`, `ch06.core.*` | `E06-07`–`E06-10`, `E06-12`–`E06-32`: NLMS, PBFDAF, IPNLMS, subband/cross-band, APA, RLS, Kalman, DTD, playback-gain tail controls, and stereo nonlinear decoupling |
| [ch07](ch07/) | `ch07.chapter07_experiments`, `ch07.wpe_temporal_contract`, `ch07.examples.mint_teaching_demo`, `ch07.core.{dereverberation,mint_teaching,prediction_delays,online_and_cascade}` | Single-chapter `E07-08`–`E07-21`, `E07-01`–`E07-07` in cross-chapter runners; offline/online WPE, guard delay, MINT inverse filtering, silence pullback, and AEC+WPE cascade order |
| [ch08](ch08/) | `ch08.chapter08_experiments`, `ch08.gss_activity_error_demo`, `ch08.examples.{mask_representation_demo,gss_teaching_demo}`, `ch08.core.*` | Single-chapter `E08-10`–`E08-27`, `E08-01`–`E08-09` in cross-chapter runners; AuxIVA, cACGMM/GSS, mask representations, CSS stitching, OverIVA, and CI-SDR streaming budgets |
| [ch09](ch09/) | `ch09.chapter09_experiments`, `ch09.tracking_crossing_dropout_demo`, `ch09.core.{tracking,imm_teaching,lifecycle,spherical_tracking,echo_av_fusion}` | `E09-06`, `E09-10`–`E09-23`: circular Kalman, SIR particle filter, IMM, single-slot lifecycle, spherical vMF, JPDA/GNN, and audio-visual OOSM tracking |
| [ch10](ch10/) | `ch10.chapter10_experiments`, `ch10.spectral_subtraction_demo`, `ch10.sro_closed_loop_demo`, `ch10.core.{engineering,noise_suppression,channel_selection,pdm_and_eval}` | `E10-13`, `E10-18`–`E10-28`: ring buffer, deadline queue, SRO estimation/resampling, spectral subtraction, dead-mic subarray recovery, PDM CIC, and P.340/P.808 metrics |
| [ch11](ch11/) | `ch11.chapter11_experiments`, `ch11.examples.wideband_selection`, `ch11.core.{selection,selection_physics,automotive_selection}` | `E11-10`–`E11-22`: hard constraints, meeting WER scoring, wideband FIR selection, and automotive multi-zone/ICC budgets (illustrative scores, not product benchmarks) |
| [ch12](ch12/) | `ch12.chapter12_exercises`, `ch12.core.{imaging,functional_beamforming}` | `E12-01`–`E12-18` (Topic I): spherical CSM/PSF, DAMAS, small active-set NNLS, full-CSM CLEAN-SC, and functional beamforming |
| [ch13](ch13/) | `ch13.chapter13_exercises`, `ch13.core.{distributed,dasf_and_ptp}` | `E13-01`–`E13-21` (Topic II): task-specific MWF compression, DANSE broadcast updates, GEVD/tree aggregation, DWACD, and PTP/DASF unification |
| [ch14](ch14/) | `ch14.chapter14_exercises`, `ch14.core.{spatial_parametric,binaural_matching,wearable_fusion,ambisonic_sofa_rendering}` | `E14-01`–`E14-16` (Topic III): tetrahedral FOA, radial EQ, DirAC, BSM-MagLS, anti-wind cross-modal fusion, hear-through comb, and SOFA rendering |
| [ch15](ch15/) | `ch15.chapter15_exercises`, `ch15.core.{conditional_tse,distance_bubble,diarization_tsvad,av_alignment,eend_enrollment_robustness}` | `E15-01`–`E15-15` (Topic IV): FiLM conditioning, dual-state loss, near-field distance bubble, TS-VAD/GSS, AV lag fallback, and enrollment purification |
| [appendix_a](appendix_a/) | `appendix_a.appendix_a_experiments`, `appendix_a.core.{math_foundations,kronecker_khatri_rao}` | `E16-06`–`E16-15`: overlap-add convolution, correlated-noise GLS/whitening, EVD checks, and Kronecker/Khatri–Rao identities (`E16-01`–`E16-05` in cross-chapter runners) |
| [appendix_b](appendix_b/) | `appendix_b.appendix_b_experiments`, `appendix_b.interpolation_exercise`, `appendix_b.core.diagnostic_roadmap` | `E17-02`–`E17-13`: main-audio interpolation, room-simulation verification, TAC equivariance, equal-DRR outputs, finite-tail $T_{20}$, and 6-stage fault attribution |

### Real-Recording Scripts & Upstream Contract Audits

The scripts below run real-recording checks and bounded upstream probes. All upstream audit scripts print to `stdout` by default and write only to their respective `*_current.json` when `--report` is explicitly passed, leaving historical reports untouched:

| Category | Key Scripts (prefix `codes.chapters.`) | Scope & Boundaries |
|---|---|---|
| **Real recordings & hardware logs** | `ch02.examples.prepare_real_recordings --check`; [MacBook Air latency study](#macbook-audio-latency) | DEMAND `NRIVER` 10 s excerpts (4 WAVs, CC BY-SA 3.0; `ch02/real_audio/` locked to 8 files); MacBook Air CoreAudio latency archive (`sha256.txt` preserved verbatim) |
| **Public corpus front-end probes** | `ch05.examples.locata_estimated_steering`, `ch06.examples.aec_same_input_truth`, `ch13.examples.{clock_recovery,dwacd_recording}`, `ch15.examples.{ami_meeting_comparison,score_meeting_transcripts}` | LOCATA steering comparison, pinned AEC3 binary probe (custom builds require `--build-manifest`), LibriWASN clock recovery, and AMI/NOTSOFAR scoring |
| **Upstream interface audits** | `ch02.examples.audit_upstream_models`, `ch03.examples.audit_upstream_coarray`, `ch04.examples.{audit_upstream_doa,audit_said_compression}`, `ch07.examples.audit_upstream_wpe_contracts`, `ch08.examples.audit_upstream_separation_contracts`, `ch10.examples.audit_industrial_contracts`, `ch11.examples.audit_meeting_kernel_contracts`, `ch12.examples.{audit_upstream_imaging_contracts,audit_damas_author_contracts}`, `ch13.examples.audit_upstream_distributed_contracts`, `appendix_a.examples.audit_upstream_solver_contracts`, `appendix_b.examples.audit_tac_contracts` | Bounded runtime calls or static AST checks against pinned upstream repositories; findings are logged in `reports/*_current.json` and the [6 research manuals](ch00/research_en/README.md) |

<a id="audio-inventory" name="audio-inventory"></a>

## Complete 283-WAV Audio Inventory & Verification

Under `codes/chapters/`, the textbook distributes **283 published companion WAV files** (32 manifests total): **109** in the main manifest and **170** across the **30** standalone synthesis suites below (31 deterministic synthesis suites totaling 279 WAVs), plus **4** real synchronized/derived clips from DEMAND v1.0 (1 real-recording suite). Building the static website stages 283 byte-verified copies under `site/` (which `site_en/` reuses via relative `../site/` links). Tracked separately by role are the **[Zero-Oracle Real-Audio Listening Clinic v3 (16 groups, 66 real physical/official-paper-demo WAVs + WebPs, 13.02 MiB)](../../assets/real_audio_clinic_v3/MANIFEST.json)** (1 manifest, verified read-only via `scripts/make_real_audio_clinic_v3.py --check` with AST and anti-pure-tone gates), the backward-compatible legacy **[Real-Audio Listening Clinic (12 groups, 53 real speech/room/noise derivative WAVs + WebPs)](../../assets/real_audio_clinic/MANIFEST.json)** (1 manifest, verified read-only via `scripts/make_real_audio_clinic.py --check`), and the **[course landing-page LOCATA case study](../../assets/readme/cases/locata/NOTICE.txt)** (three homepage listening clips plus the Chapter 5 MVDR baseline, 4 WAVs total, 1 manifest). Together with these separately archived suites, the interactive website audio indexes (`site/assets/audio_index.json` and `site_en/assets/audio_index.json`) catalog **35 manifests and 406 staged tracks** (279 synthesis + 4 DEMAND + 4 LOCATA + 53 legacy clinic + 66 Zero-Oracle clinic v3); the offline browser-lab bundle [`assets/readme/lab/real_audio/`](../../assets/readme/lab/real_audio/MANIFEST.json) (27 WAVs / 23 entries / 8.33 MiB) and micro-toy bundle [`micro_toys/real_samples/`](../../micro_toys/real_samples/MANIFEST.json) (8 WAVs / 1.81 MiB) serve interactive labs and real-WAV script runs respectively. Audio inside Git-ignored `_downloads/` caches is never counted as a published asset, and file count is neither the number of independent acoustic trials nor the number of distinct algorithms.

The main 27-group manifest (109 WAVs) is generated by `codes.chapters.ch00.examples.generate_audio_samples`; its authoritative definition lives in [`ch00/audio/MANIFEST.json`](ch00/audio/MANIFEST.json) and [`scripts/code_layout.py`](../../scripts/code_layout.py) (append `--check` to recompute in memory and verify all 109 WAVs read-only). Prepend `codes.chapters.` to each module below and run from the repository root:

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

The first 29 suites run directly in `.venv`: pass `--check` for read-only verification (`binaural_beamforming_demo` replaces `--write` with `--check`), or omit it to rebuild WAVs and `MANIFEST.json`. For Appendix B's room suite, `codes.chapters.appendix_b.examples.check_room_assets` verifies all 18 published WAVs, `ROOM_RESULTS.png`, and `RESULTS.json` read-only (`--replay` requires an isolated `pyroomacoustics==0.10.0` environment), and `room_srp_exercise --run` writes fresh assets to a new directory; see the [Build Toolchain Guide](../../scripts/README_EN.md#audio-regeneration). Real environmental recordings are verified offline via `codes.chapters.ch02.examples.prepare_real_recordings --check`; provenance and CC BY-SA 3.0 terms appear in [Real-Array Exercise R01 below](#real-audio-r01).

Every comparison group applies one shared export gain without per-file peak normalization. Scoring locks the reference signal, known alignment, and half-open steady window before reporting analytic, float64 component, and readback PCM16 integer (`E`, `D`, `E/D`) metrics separately.

## Conventions, Asset Provenance, and Listening Protocol

- **Tensor layouts & scope**: Several spatial/spectral modules use `(channels, freq_bins, frames)`, whereas WPE and separation modules use `(freq_bins, channels, frames)` and require explicit axis transposition. Programs here verify equations, units, delay signs, and failure boundaries rather than replacing commercial real-time audio front ends.
- **Manifest bindings & upstream lockfiles**: Every audio manifest and key report binds relative paths and full SHA-256 digests of its generator sources; fix source files, regenerate, and run `--check` instead of hand-editing WAVs or manifests. Upstream 129 Git projects and 2 archive sources are tracked in [`ch00/SOURCES.lock.json`](ch00/SOURCES.lock.json) and [`ch00/ARCHIVE_SOURCES.lock.json`](ch00/ARCHIVE_SOURCES.lock.json), with historical lockfile snapshots under [`ch00/source_snapshots/`](ch00/source_snapshots/) verified read-only by [`ch00/core/source_history.py`](ch00/core/source_history.py); downloads stay inside Git-ignored `_downloads/`.
- **Dual licensing**: Original software, numerical kernels, scripts, and tests are under the **MIT License** ([`../../LICENSE`](../../LICENSE)); original textbook prose, research manuals, and figures are under **CC BY-NC-SA 4.0** ([`../../LICENSE-DOCS`](../../LICENSE-DOCS)). Third-party code and public datasets retain their original licenses (see [`ch00/THIRD_PARTY_EN.md`](ch00/THIRD_PARTY_EN.md)).
- **macOS minor/patch compatibility across 10 non-frozen audio generators**: Ten non-frozen synthetic audio scripts—`ch01/examples/generate_{binaural,spectral}_cues.py`, `ch02/examples/generate_{stft_convolution,sweep_audio}.py`, `ch09/examples/{chapter09_tracking_audio,moving_source_audio}.py`, `ch10/examples/generate_noise_mismatch.py`, `ch11/examples/generate_selection_audio.py`, `appendix_a/examples/generate_weighted_audio.py`, and `appendix_b/examples/generate_response_audio.py`—normalize only macOS minor/patch segments inside `environment.platform` during `--check` (e.g., matching `macOS-27.x.y-arm64-...` to major `macOS-27-arm64-...`). Python/NumPy versions, every WAV byte-level SHA-256 digest, integer PCM metrics, and all frozen assets (`ch02/real_audio/` strictly 8 files, `ch10/examples/macbook_audio_latency/sha256.txt`, and `appendix_b/room_audio/` strictly 21 files) remain strictly byte-exact.
- **Technical checks & human listening protocol**: All **283 published companion WAV files** (32 manifests) are verified deterministically via each suite's `--check`, `appendix_b.examples.check_room_assets`, `ch02.examples.prepare_real_recordings --check`, and `.venv/bin/python scripts/run_portable_ci.py`; the separately archived **16-group, 66-track Zero-Oracle Real-Audio Clinic v3** (1 manifest) is verified read-only via `.venv/bin/python scripts/make_real_audio_clinic_v3.py --check`, the lab and micro-toy offline real-audio packs via `.venv/bin/python scripts/prepare_v3_real_samples.py --check`, and the backward-compatible legacy **12-group / 53-clip clinic** (1 manifest) via `.venv/bin/python scripts/make_real_audio_clinic.py --check`; together with the **4 homepage LOCATA clips** (1 manifest), the interactive website audio indexes (`site/assets/audio_index.json` and `site_en/assets/audio_index.json`) catalog **35 manifests and 406 staged tracks** (279 synthesis + 4 DEMAND + 4 LOCATA + 53 legacy clinic + 66 Zero-Oracle clinic v3). Formal human listening sessions recorded to date: **0**. When auditioning locally, lower playback volume, disable OS loudness normalization, keep playback gain identical within each group, inspect multichannel WAVs channel by channel, separate intentional fault controls (exact-zero residuals, dead-mic zero channels, packet-loss gaps, gain steps) from unintended artifacts, and never assign speech-intelligibility or SNR-gain claims to pure tones or reference-free DEMAND excerpts.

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
