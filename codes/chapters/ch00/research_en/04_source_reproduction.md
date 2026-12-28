# Reproducing Upstream Code After Fetching

🌐 [简体中文](../research/04_source_reproduction.md) ｜ **English**

This manual explains how to set up environments, reproduce all 220 numbered figures, 32 published audio manifests, the 12-group 53-clip Real-Audio Clinic, 7 browser labs, and 12 pure-NumPy micro-toys, fetch pinned revisions of all 129 third-party reference repositories, and run bounded upstream contract audits and native C/C++ reproductions in textbook chapter order. All third-party checkouts remain in a git-ignored local directory; this repository tracks only fetch tools, lockfiles, and verifiable read-only audit reports.

## 1. Quickstart: Environments & 3-Command Verification

Before reproducing an algorithm, pin the exact verification layer and acceptance criterion so formula-level checks are never extrapolated into full-system or hardware benchmarks:

| Reproduction Layer | Required Inputs | Core Acceptance Goal | Conclusions Excluded at This Layer |
|---|---|---|---|
| Formula | Small matrices, vectors, deterministic sequences | Matches hand derivations or closed-form expressions | End-to-end paper or real-room effectiveness |
| Module | Synthetic/real audio, sample rate, cross-frame state | I/O contracts, axis order, and fault boundaries hold | Real-time hardware budget or perceptual quality |
| Paper Experiment | Dataset splits, checkpoints, configs, scorer versions | Matches original protocol and explains discrepancies | Equal performance across rooms, arrays, or devices |
| Device Pipeline | Hardware, drivers, firmware, reference tap, clocks | Continuous streaming, tail latency, distortion, recovery | Coverage of every production acoustic scenario |

**Tensor axis & interface alignment.** Throughout this book, STFT, localization, and general covariance kernels use `C × F × T` (channels, frequency bins, frames), whereas WPE and speech separation kernels use `F × C × T`; convert explicitly via `spectrum.transpose(1, 0, 2)`. External libraries also commonly use `T × F × C`. Always test adapter layers with mutually distinct dimension lengths so square axes cannot silently mask transposition bugs, and follow the verification order: conventions first, objective functions second, waveforms or metrics last:

| Interface Aspect | Conventions to Pin First | Minimal Sanity Check |
|---|---|---|
| Time-Domain Input | Channel order, numerical scale, sample rate, start timestamp | Inject a unit impulse into one channel and silence into all others to catch channel swaps |
| STFT Transform | Window function, window/FFT length, hop size, center padding, one-sided rule | Run unmodified analysis–synthesis round-trip and inspect interior vs. boundary error |
| Delay & Phase | Cross-correlation sign, FFT sign, azimuth orientation, steering vector | Delay one channel by a known integer sample count and verify sign and phase slope |
| Covariance & Beamforming | Conjugation placement, frame weighting, diagonal loading, reference mic | Check Hermitian symmetry, PSD, distortionless target gain, and interferer null depth |
| Separation & Online State | Source count, permutation, projection-back scale, filter history & fractional phase | Swap two source estimates to test permutation-invariant scoring; compare batch vs. chunked streaming |

**Designing minimal independent checks by algorithm family.**

- **Localization & beamforming**: Start with a noiseless 2-mic single plane wave, flipping arrival angle and channel order to verify geometry conventions. For eigendecomposition-based external solvers, compare projection matrices, constraint residuals, or output noise powers rather than element-wise eigenvectors (which carry arbitrary unit-modulus complex phase).
- **AEC & WPE**: Begin AEC with a short FIR path separating convergence from far-end single-talk scoring, then add near-end speech, bulk delay, path change, and nonlinearity one at a time; silent current playback can still coexist with an acoustic echo tail (see [Chapter 6 E06-27](../../../../chapters_en/06_aec.md#e06-27)). For WPE, verify delayed regressors and conjugation first; batch and frame-recursive variants observe different frame supports and need not match sample-for-sample.
- **Blind separation & neural models**: Verify scale restoration and permutation alignment on a known $2 \times 2$ mixture first; decreasing a surrogate objective never guarantees higher SI-SDR. Neural reproductions must pin exact `checkpoint` revisions, feature normalization, chunk length, and device—shipping training scripts alone never certifies paper reproduction.
- **Tracking & real-time engineering**: Test constant velocity, angle wrap-around, consecutive misses, crossing trajectories, and clutter separately, reporting ID accuracy apart from angular RMSE. Audio callbacks must be tested under silence, overload, dropouts, sample-rate switches, and queue backlog; offline file tests never substitute for real-time callback tests.

**Python environments.** All 360 teaching exercises, 12 pure-NumPy micro-toys, 220 numbered figures, and 30 main-environment synthetic audio manifests (plus offline read-only checks for DEMAND and room audio) run inside the repository's default `.venv` (Python + NumPy + Matplotlib). Optional reproductions requiring `pyroomacoustics==0.10.0`, `SciPy`, or `nara-wpe` run inside a separate isolated virtual environment referenced via a portable shell variable `$PRA_VENV/bin/python` (e.g., `export PRA_VENV=/path/to/pra-venv`), keeping the primary `.venv` clean.

Run these three commands from the repository root to verify core code, the main audio manifest, and local upstream checkouts in read-only mode:

```bash
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v
.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py --check
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --verify
```

The saved verification record includes 22 sparse-selection mismatches and one modified checkout among 129 projects. When these states are present, the last command exits with a nonzero status. To save a diagnostic report, add `--report` with an explicit destination as shown in section 4.

## 2. Shared Contract & Verification Conventions

All chapter upstream contract runners and audio generators share one read-only safety model implemented in [`io_contracts.py`](../io_contracts.py), summarized once below instead of repeated in every chapter entry.

> **Shared Reproduction & Read-Only Audit Conventions**
>
> 1. **Read-only by default**: Running an audit runner without `--report` / `--output` prints strict JSON to `stdout` without touching disk. Passing `--report` writes atomically only to the current report path designated by that tool (see section 5, including Chapter 2's `upstream_model_contracts.json`) or an ordinary file path outside the repository, keeping archival historical reports byte-identical.
> 2. **Local pre-write guards**: Before writing reports or audio directories, tools verify regular parent chains, reject lexical `..`, symlinks, hardlinks, and non-regular destinations, and disallow duplicate JSON keys, non-finite floats, or booleans masquerading as numeric parameters. These bounded local checks do not claim immunity against concurrent OS filesystem races or power-loss durability.
> 3. **Direct-source execution & split provenance**: Python upstream audits compile and execute verified raw source bytes directly in memory (bypassing pre-existing `.pyc` caches without mutating `_downloads/`). Reports log full sparse-selection status separately from the exact source and license files actually loaded, and `execution: not_run` in fetch reports strictly reflects that the fetcher itself never runs upstream code.
> 4. **Honest negative findings**: Upstream exceptions, silent integer truncation, unidentifiable all-zero peaks, C portability bugs, and missing optional dependencies are logged verbatim rather than patched away to manufacture synthetic passes.

<a id="historical-source-bindings"></a>

### 2.1 Historical Lockfile Snapshots & Continuity Verification

As extended chapters were added, [`SOURCES.lock.json`](../SOURCES.lock.json) grew from 100 entries to the current **129 entries**. Overwriting archival reports with the latest lockfile digest would falsify their original execution conditions, whereas requiring historical reports to match the live 129-item digest would falsely flag unrelated catalog additions as source mutations.

Accordingly, [`source_snapshots/`](../source_snapshots/) archives exact raw-byte lockfile and acquisition-status snapshots prior to each milestone, and [`source_history.py`](../core/source_history.py) performs read-only continuity checks: validating snapshot digests first, then confirming field-by-field that every upstream project referenced by a historical report retains identical URL, commit, license, entry points, and acquisition policy.

| Historical Lockfile Milestone | Archived Snapshot Location | Historical / Milestone Reports Bound |
|---|---|---|
| 100-item lockfile & status | [`source_snapshots/`](../source_snapshots/) | Early historical contract reports across Ch 01–09 & App A/B |
| 105-item lockfile & status | [`source_snapshots/`](../source_snapshots/) | Historical Ch 13 distributed helper report |
| 106–114-item chapter milestones | [`source_snapshots/`](../source_snapshots/) | Snapshots across WASN/LibriCSS, coarray, DOA, WPE, separation, and LOCATA additions |
| 115-item lockfile & status | [`source_snapshots/`](../source_snapshots/) | 16 `*_current.json` reports generated after adding Chardon `DAMAS` |
| 116-item lockfile & status | [`source_snapshots/`](../source_snapshots/) | Four Ch 04/09/12 `*_current.json` reports after `openMHA` and before the 13-item expansion |

## 3. Reproducing All 220 Figures, Audio Manifests & Interactive Labs

All **220 numbered figures** (`fig01`–`fig220`) are deterministically generated by **15** non-interactive Python scripts that embed source-script, numerical-report, and audio-manifest digests into PNG metadata. English editions of `fig01`–`fig126` are generated via [`scripts/make_figures_en.py`](../../../../scripts/make_figures_en.py) using [`figure_en_translations.json`](../../../../scripts/figure_en_translations.json), whereas `fig127`–`fig180` (54 pedagogical intuition figures) and `fig181`–`fig220` (40 v2.0 intuition/mechanism figures) are generated natively in both Chinese and English by [`scripts/make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py) and [`scripts/make_v2_intuition_figures.py`](../../../../scripts/make_v2_intuition_figures.py). Appendix B's `ROOM_RESULTS.png` (and bilingual redraws `fig_room_results_{zh,en}.png`) live separately inside the isolated room-simulation and figure directories.

| Generator Script | Figure Range | Count | Chapters & Coverage |
|---|---|---:|---|
| [`scripts/make_figures.py`](../../../../scripts/make_figures.py) | `fig01`–`fig24`, `fig28`–`fig31`, `fig35`–`fig67`, `fig75` | 62 | Core numerical & experimental figures across Ch 01–13 and App A/B |
| [`scripts/make_aec_figures.py`](../../../../scripts/make_aec_figures.py) | `fig25`–`fig27`, `fig32`–`fig34` | 6 | Ch 06 AEC convergence, subband, and PBFDAF diagrams |
| [`scripts/make_beamforming_figures.py`](../../../../scripts/make_beamforming_figures.py) | `fig68` | 1 | Ch 05 per-frequency phase reference & readback PCM plot |
| [`scripts/make_reference_figures.py`](../../../../scripts/make_reference_figures.py) | `fig69` | 1 | Ch 06 playback-gain tap point & pure-echo tail timeline |
| [`scripts/make_delay_figures.py`](../../../../scripts/make_delay_figures.py) | `fig70` | 1 | Ch 07 arrival-offset & prediction-history 3-panel figure |
| [`scripts/make_css_figures.py`](../../../../scripts/make_css_figures.py) | `fig71` | 1 | Ch 08 CSS slot-stitching polarity & scalar gain plot |
| [`scripts/make_tracking_figures.py`](../../../../scripts/make_tracking_figures.py) | `fig72` | 1 | Ch 09 stereo PCM track lifecycle & aging conventions |
| [`scripts/make_channel_figures.py`](../../../../scripts/make_channel_figures.py) | `fig73` | 1 | Ch 10 known microphone failure & recomputed MVDR constraints |
| [`scripts/make_selection_figures.py`](../../../../scripts/make_selection_figures.py) | `fig74` | 1 | Ch 11 selection bounds, missing coverage & physical constraints |
| [`scripts/make_wearable_figures.py`](../../../../scripts/make_wearable_figures.py) | `fig76`–`fig79` | 4 | Ch 14 FOA, BSM-MagLS, own-voice fusion & hear-through comb plots |
| [`scripts/make_tse_figures.py`](../../../../scripts/make_tse_figures.py) | `fig80`–`fig83` | 4 | Ch 15 conditional extraction, distance bubble & AV asynchrony plots |
| [`scripts/make_math_figures.py`](../../../../scripts/make_math_figures.py) | `fig84`–`fig87` | 4 | Ch 00 phasors, STFT, SVD/GEV & Bayesian estimation figures |
| [`scripts/make_concept_figures.py`](../../../../scripts/make_concept_figures.py) | `fig88`–`fig126` | 39 | Delegates to `concept_figures_part1.py` (`88`–`101`), `part2.py` (`102`–`115`), and `part3.py` (`116`–`126`) for conceptual & geometric diagrams |
| [`scripts/make_pedagogy_figures.py`](../../../../scripts/make_pedagogy_figures.py) | `fig127`–`fig180` | 54 | Delegates to `pedagogy_figures_part1.py` (`127`–`140`), `part2.py` (`141`–`154`), `part3.py` (`155`–`168`), and `part4.py` (`169`–`180`) for native bilingual pedagogical intuition figures |
| [`scripts/make_v2_intuition_figures.py`](../../../../scripts/make_v2_intuition_figures.py) | `fig181`–`fig220` | 40 | Delegates to `v2_intuition_figures_part1.py` (`181`–`200`) and `part2.py` (`201`–`220`) for native bilingual v2.0 intuition & mechanism figures |

```bash
# Regenerate conceptual figures, pedagogical figures (supports --part and --only), v2.0 intuition figures, and English fig01–fig126
.venv/bin/python scripts/make_concept_figures.py
.venv/bin/python scripts/make_figures_en.py
.venv/bin/python scripts/make_pedagogy_figures.py --part 1,2,3,4 --lang both
.venv/bin/python scripts/make_v2_intuition_figures.py --lang both

# Read-only verification of the 12-group 53-clip Real-Audio Clinic, 7 browser labs, and 12 micro-toys
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/labs/build_labs.py --check
node assets/readme/lab/export-lab.mjs --check
.venv/bin/python -m unittest discover -s tests -p 'test_micro_toys*.py' -v
```

**Structure of all 32 published audio manifests (283 WAV files) plus clinic & interactive assets:**

- **Main audio manifest (1 manifest, 109 WAVs)**: [`ch00/audio/MANIFEST.json`](../audio/MANIFEST.json), indexing 27 synthetic groups stored by chapter and verified via [`generate_audio_samples.py --check`](../examples/generate_audio_samples.py).
- **Standalone chapter synthetic manifests (29 manifests, 152 WAVs)**: Dedicated suites across Ch 01–15 and App A/B (binaural & spectral cues, STFT convolution, sweep deconvolution, multi-frequency geometry, baseline calibration, coherent reflection, wideband focusing, derivative/phase/binaural beamforming, APA, playback-gain tails, MINT, arrival delays, masks/CSS/GSS, moving/tracking audio, noise mismatch, faulty-channel recovery, scenario selection, imaging snapshots, distributed 17-WAV suite, wearable 6-WAV suite, and near-field bubble 6-WAV suite), each supporting `--check` read-only in-memory replay.
- **Real synchronized recording (1 manifest, 4 WAVs)**: [`ch02/real_audio/MANIFEST.json`](../../ch02/real_audio/MANIFEST.json) (DEMAND v1.0 NRIVER, CC BY-SA 3.0), verified offline via [`prepare_real_recordings.py --check`](../../ch02/examples/prepare_real_recordings.py).
- **Isolated room-acoustics simulation (1 manifest, 18 WAVs + `ROOM_RESULTS.png`)**: [`appendix_b/room_audio/MANIFEST.json`](../../appendix_b/room_audio/MANIFEST.json), generated in `$PRA_VENV` and verified read-only via [`check_room_assets.py`](../../appendix_b/examples/check_room_assets.py).
- **Real-Audio Listening Clinic (12 groups, 53 WAVs + 53 waveform/spectrogram WebPs)**: [`assets/real_audio_clinic/MANIFEST.json`](../../../../assets/real_audio_clinic/MANIFEST.json) (Apache-2.0 / CC-BY-4.0 real speech, RIR/HRIR, and noise sources processed by the book's pure-NumPy chapter kernels), managed and verified read-only via [`scripts/make_real_audio_clinic.py`](../../../../scripts/make_real_audio_clinic.py) `--check`.
- **Seven zero-install browser interactive labs**: [`assets/readme/lab/README_EN.md`](../../../../assets/readme/lab/README_EN.md) (`array-lab.html`, `doa-lab.html`, `aec-lab.html`, `wpe-lab.html`, `separation-lab.html`, `tracking-lab.html`, `pipeline-lab.html`, plus 3 shared baseline WAVs), verified byte-for-byte via [`scripts/labs/build_labs.py`](../../../../scripts/labs/build_labs.py) `--check` and `node assets/readme/lab/export-lab.mjs --check`.
- **Twelve pure-NumPy teaching micro-toys (Layer 3)**: [`micro_toys/README_EN.md`](../../../../micro_toys/README_EN.md) (`toy01`–`toy12`, supporting `--mode` / `--break` / `--student` / `--verify` / `--en`), verified via `test_micro_toys*.py`.

Full playback controls, per-chapter explanations, and `--check` commands for all 283 published WAVs live in [Chapter Code Exercises and Audio Experiments](05_exercises_and_audio.md).

## 4. Upstream Source Acquisition (129 Pinned Projects in SOURCES.lock.json)

Official URLs, exact pinned commit revisions, license metadata, and sparse-checkout rules for all **129 Git projects** are maintained in [`SOURCES.lock.json`](../SOURCES.lock.json); two non-Git official archives (HARKTOOL5 3.5.0 and Vo RFS tracking) live in [`ARCHIVE_SOURCES.lock.json`](../ARCHIVE_SOURCES.lock.json). See [`upstream/README_EN.md`](../upstream/README_EN.md) for fetch flags and omission filters, and [`THIRD_PARTY_EN.md`](../THIRD_PARTY_EN.md) for complete third-party notices.

```bash
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --list
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --all --report tmp/source-acquisition.json
.venv/bin/python codes/chapters/ch00/upstream/fetch_upstreams.py --verify --report tmp/source-verification.json
.venv/bin/python codes/chapters/ch00/upstream/fetch_archives.py --verify --report tmp/archive-verification.json
```

The saved offline `--verify` results across all 129 Git entries (archived in [`SOURCE_STATUS.json`](../SOURCE_STATUS.json)) are **89 `source_verified`**, **22 legacy `source_selection_mismatch`**, **17 `index_only`** (missing explicit open-source license or non-commercial restrictions), and **1 locally modified worktree failure** (AEC Challenge checkout); [Chapter 0](../../../../chapters_en/00_math-foundations.md) is 100% pure-NumPy with zero external lock entries.

<a id="overview-source-entrypoints"></a>

### 4.1 Two Book-Overview Source Entry Points: WASN and LibriCSS

- **WASN ([`CN-UPB/WASN`](https://github.com/CN-UPB/WASN), Apache-2.0, 11 plain-text files)**: Separates clock-drift estimation (`DXCP-PhaT`) from known-rate resampling (`STFTResampler`). Static reading uncovers a critical unit trap: `STFTResampler.__init__(sro=...)` accepts **ppm** and divides by $10^6$ internally (positive values simulate drift, so compensating requires `-x`), whereas with constructor `sro=None`, `__call__(..., sro)` expects a **dimensionless fractional offset** directly (`80e-6` for 80 ppm, never `80`); `sim_sro.py` also lacks an explicit end-of-stream flush. No SciPy/Pyro4 execution or hardware capture was run.
- **LibriCSS ([`chenzhuo1011/libri_css`](https://github.com/chenzhuo1011/libri_css), MIT scripts, 27 plain-text files)**: Distinguishes continuous unsegmented meeting evaluation from pre-segmented utterance-wise evaluation. Both `asclite_libricss.py` and `report.py` aggregate **pooled micro-WER** weighted by reference word count (e.g., 2 errors in 10 words plus 10 in 100 yields $12/110 \approx 10.91\%$, never the unweighted mean $15\%$). This selection contains preparation and scoring scripts only—no CSS neural models, SCTK/PyKaldi binaries, or audio corpora.

### 4.2 openMHA and the 13 Plain-Text Reference Selections Added on 2026-11-17

All 14 entries below are plain-text sparse selections (zero binary weights, audio corpora, or compiled libraries; no training or hardware runs) supporting spatial acoustics, array simulation, evaluation metrics, and lightweight neural references:

| Chapter | Lockfile Project ID | License | Pinned Scope & Reading Boundary |
|---|---|---|---|
| Ch 01 / 14 | `sofar` | MIT | AES69 SOFA coordinate/metadata rules and NetCDF4 I/O helpers (no SOFA corpora) |
| Ch 02 | `anf-generator` | MIT | Arbitrary spatial noise-field synthesis via frequency-dependent coherence & EVD/Cholesky |
| Ch 02 | `rir-generator` | MIT | Allen–Berkley image-source C++ core with fractional-delay sinc interpolation (no CFFI build) |
| Ch 03 / 14 | `spharpy` | MIT | Spherical harmonic transforms, spherical array modal weights, beamforming & rotations |
| Ch 05 / 14 | `openmha` | AGPL-3.0 | 4-in/2-out hearing-aid beamformer config, bundled numeric filter table & `acSteer`/`steerbf` source (read-only; not redistributed) |
| Ch 08 | `ci-sdr` | MIT | Convolutive transfer-function invariant SDR (`CI-SDR`) finite-FIR Toeplitz projection loss |
| Ch 09 | `py-motmetrics` | MIT | CLEAR MOT multi-object tracking metrics (`MOTA`, `MOTP`, misses, false positives, ID switches) |
| Ch 10 | `oboe` | Apache-2.0 | Low-latency Android C++ audio callbacks, full-duplex echo glitch harness & multi-channel input |
| Ch 10 / 11 | `p808` | MIT | ITU-T P.808 crowdsourced listening-test parser, gold/trapping-clip filtering & ANOVA aggregation |
| Ch 13 | `dasf-toolbox` | BSD-3-Clause | Distributed Adaptive Signal Fusion (`DASF`) solvers for MMSE, LCMV, GEVD & QCQP |
| Ch 14 | `spaudiopy` | MIT | Ambisonics ACN/SN3D spherical harmonics, AllRAD/EPAD decoding, MagLS binaural & DirAC |
| Ch 14 | `sc-wind-noise-generator` | MIT | Parametric single-channel and wearable-mic wind-buffeting turbulence synthesis reference |
| Ch 15 | `wesep` | Apache-2.0 | Target speaker extraction cue builders (enrollment/spatial/visual) & C++ streaming runtime headers |
| Ch 10 / 14 | `gtcrn` | MIT | Ultra-lightweight grouped temporal convolutional recurrent enhancement & causal cache reference |

## 5. Chapter-Ordered Upstream Contract Audit Runners (Ch 01–15, App A/B)

Every re-runnable upstream interface and method-contract runner is ordered below by textbook chapter. Following Section 2, omitting `--report` / `--output` prints strict JSON to `stdout` without touching disk.

| Chapter | Upstream Libraries | CLI Command (from repo root) | Current Report Path | Preserved Upstream Quirks & Unexecuted Boundaries |
|---|---|---|---|---|
| Ch 01 | `libmysofa` | `.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation --report ...`; `audit_libmysofa_loudness --report ...` | `ch01/reports/libmysofa_interpolation.json`; `libmysofa_loudness_current.json` | Preserves common-delay midpoint attenuation & synthetic probes; no full SOFA query or rendering |
| Ch 02 | `pyroomacoustics`, `Acoular`, `doatools`, `pyfar` | `$PRA_VENV/bin/python -m codes.chapters.ch02.examples.audit_upstream_models --report ...` | `ch02/reports/upstream_model_contracts.json` | Speed-of-sound repo indexed as LabVIEW VI selection only; full-selection mismatches kept separate |
| Ch 03 | `doatools` | `.venv/bin/python -m codes.chapters.ch03.examples.audit_upstream_coarray --report ...` | `ch03/reports/upstream_coarray_contracts.json` | Audits DA/SS coarray methods across 7 source files; preserves upstream input exceptions without full import |
| Ch 04 | `pyroomacoustics`, `doatools`, SAID | `$PRA_VENV/bin/python -m codes.chapters.ch04.examples.audit_upstream_doa --report ...`; `audit_said_compression --report ...` | `ch04/reports/upstream_doa_contracts.json`; `said_compression_contracts.json` | Preserves PRA TOPS `49°` peak (independent truth `30°`) and `root-MUSIC` `dtype` error; SAID checks 4 compression helpers only (no Torch/MATLAB) |
| Ch 05 | `pb_bss`, MERL, `pyroomacoustics`, SOF | `$PRA_VENV/bin/python -m codes.chapters.ch05.examples.audit_upstream_beamformers --report ...` (plus `audit_beamformer_reference`, `audit_sof_tdfb_design`) | `ch05/reports/upstream_beamformers_current.json` (plus `beamformer_reference_current.json`, `sof_tdfb_design_current.json`) | Preserves 5 `pb_bss` exceptions, MERL eigenvector mis-selection, PRA float-slice failure & SOF `sinc`/final-angle quirks; see §5.1 |
| Ch 06 | `pyaec`, Echo, DTLN-aec | `.venv/bin/python -m codes.chapters.ch06.examples.audit_aec_upstream_interfaces --report ...`; `audit_upstream_apa --report ...` | `ch06/reports/aec_upstream_interfaces_current.json`; `upstream_apa_current.json` | Preserves `pyaec` tail truncation, `np.complex` failure & complex-buffer warnings; DTLN uses an in-memory mock interpreter without TensorFlow |
| Ch 07 | `nara-wpe`, NeMo, MetaAF, ESPnet | `$PRA_VENV/bin/python -m codes.chapters.ch07.examples.audit_upstream_wpe_contracts --report ...` (plus `audit_wpe_upstream_interfaces`, `wpe_silence_boundary`) | `ch07/reports/upstream_wpe_contracts_current.json` (plus `wpe_upstream_interfaces_current.json`, `chapter07_online_wpe_silence_current.json`) | Preserves online WPE inverse-covariance non-finite overflow under silence; NeMo/ESPnet/MetaAF/`rir-encoder` are static checks only |
| Ch 08 | `ssspy`, OverIVA, MeCo, StreamFM, TF-Locoformer | `.venv/bin/python -m codes.chapters.ch08.examples.audit_upstream_separation_contracts --report ...` (plus `audit_separation_upstream_interfaces`) | `ch08/reports/upstream_separation_contracts_current.json` (plus `separation_upstream_interfaces_current.json`) | OverIVA/MeCo plain-text selections & StreamFM/TF-Locoformer standalone static audits; zero GPU training or neural inference |
| Ch 09 | ODAS, SAF, FilterPy, Stone Soup, LOCATA | `.venv/bin/python -m codes.chapters.ch09.examples.audit_upstream_tracking_contracts --report ...`; `audit_tracking_upstream_interfaces --output ...` | `ch09/reports/upstream_tracking_contracts_current.json`; `tracking_upstream_interfaces_current.json` | Preserves FilterPy `EKF.update(None)` `TypeError` & partial `K`/`S` mutation; LOCATA is static-only without MATLAB scoring |
| Ch 10 | CMSIS-DSP, Speex, WebRTC VAD, RNNoise, FastEnhancer, `pystoi` | `.venv/bin/python -m codes.chapters.ch10.examples.audit_industrial_contracts --report ...`; `audit_industrial_upstream_interfaces --report ...` | `ch10/reports/industrial_contracts_current.json`; `industrial_upstream_interfaces_current.json` | VAD/RNNoise/FastEnhancer stub inference to audit frame routing & RTF denominators (`0.125` vs `0.16`); `pystoi` probed in isolated venv, ViSQOL unrun |
| Ch 11 | MeetEval (native C++ word-edit kernels & Python wrapper) | `.venv/bin/python -B -m codes.chapters.ch11.examples.audit_meeting_kernel_contracts --report ...`; `audit_meeting_scoring_interfaces --output ...` | `ch11/reports/meeting_kernel_contracts_current.json`; `meeting_scoring_interfaces_current.json` | Natively compiles both C++ headers on 13 cases (incl. 4 zero-duration point-time probes); retains Python missing-extension failure, no ASR |
| Ch 12 | `Acoular`, Chardon `DAMAS` | `.venv/bin/python -B -m codes.chapters.ch12.examples.audit_upstream_imaging_contracts --report ...`; `$PRA_VENV/bin/python -B -m codes.chapters.ch12.examples.audit_damas_author_contracts --report ...` | `ch12/reports/upstream_imaging_contracts_current.json`; `damas_author_contracts_current.json` | Preserves Acoular full CLEAN-SC over-allocation & Chardon zero-CSM `NameError`; no Traits/JIT/MATLAB/MEX, see §5.1 |
| Ch 13 | Bertrand `WOLA_DANSE1.m`, `paderwasn` | `.venv/bin/python -B -m codes.chapters.ch13.examples.audit_upstream_distributed_contracts --report ...` | `ch13/reports/upstream_distributed_contracts_current.json` | 3 `paderwasn` helpers across 16 cases (13 match, 1 short-input diff, 2 all-zero unobserved); MATLAB unrun, see §5.2 |
| Ch 14–15 | `spharpy`, `spaudiopy`, `openMHA`, `wesep`, `gtcrn`, etc. | Chapter pure-NumPy exercises & audio `--check` (no upstream method-execution scripts) | See `ch14/reports/`, `ch15/reports/` (figure reports) | Upstreams audited as plain-text selections only; AMI multi-talker comparison noted in §6 |
| App A | `pb_bss` (`solve.py::stable_solve`) | `.venv/bin/python -B -m codes.chapters.appendix_a.examples.audit_upstream_solver_contracts --report ...` | `appendix_a/reports/upstream_solver_contracts_current.json` | Preserves silent integer all-zero truncation, complex-batch imaginary drop & shape exceptions; see §5.3 |
| App B | `yluo42/TAC` | `.venv/bin/python -B -m codes.chapters.appendix_b.examples.audit_tac_contracts --report ...` | `appendix_b/reports/tac_contracts_current.json` | 10 static AST structural checks (`0` runtime neural calls, `CC-BY-NC-SA-3.0-US`); see §5.3 |

> Note: Archival reports across Ch 04–13 (without `_current`) preserve original bytes and historical dependency digests; see [Section 2.1](#historical-source-bindings) and the four topic studies ([Spatial & Tracking](01_spatial_and_tracking.md), [AEC/WPE/Separation](02_aec_wpe_separation.md), [Industrial Deployment](03_industrial_deployment.md), [Numerical Verification & Frontier Topics](06_frontier_and_verification.md)).

<a id="beamforming-current-contracts"></a>

<a id="imaging-author-source"></a>

### 5.1 Chapter 5 Beamforming & Chapter 12 Acoustic Imaging Contracts

- **Chapter 5 three beamforming contracts**: `audit_upstream_beamformers` audits 13 unmodified `pb_bss` AST functions across 33 deterministic cases (preserving 5 exceptions and 2D/3D phase-axis sign differences); `audit_beamformer_reference` checks MERL's single function plus 85 installed `pyroomacoustics` source files (preserving missing `paderbox`, MERL eigenvector mis-selection, and PRA float-slice indexing errors); `audit_sof_tdfb_design` statically audits 7 pinned SOF MATLAB/license files with 3 scalar checks. Meanwhile, [Exercise E05-15's phase audio](05_exercises_and_audio.md#phase-reference-audio) and E05-12 pre-filtering matrices rely purely on independent analytical models.
- **Chapter 12 Acoular & Chardon DAMAS contracts**: `audit_upstream_imaging_contracts` logs 21 Acoular numerical checks (13 exact matches, 8 documented objective/endpoint differences), 1 unexecuted `sklearn`-dependent CMF estimator, and a Base/PSF/DAMAS cross-stage bridge on one valid CSM. Separately, 21 plain-text files from [`gilleschardon/DAMAS`](https://github.com/gilleschardon/DAMAS) (GPLv3; upstream README marks it unmaintained in favor of `acosolo`) run in `audit_damas_author_contracts` across 9 cases: 8 numerical matches plus the expected `NameError` on an all-zero CSM (unbound `Gram` inside `lawson_hanson`), noting that `unique=True` checks only the active support rather than global uniqueness (see the 4-column counterexample in [E12-16](../../../../chapters_en/12_acoustic-imaging.md#e12-16)):

| Upstream File & Entry Point | Algorithmic Role | Distinctions Required During Reproduction |
|---|---|---|
| `damas.py::proddamastranspose`, `proddamas`, `proddamasdr` | Evaluates forward/adjoint PSF operators via sensor matrices without materializing the full grid matrix; `dr` zeros the sensor diagonal | Takes unnormalized propagation matrices matching our unit-steered PSF via row scaling; DR alters the forward operator rather than reusing full PSF |
| `cmf_nnls.m`, `cmf_nnls_dr.m` & Python equivalents | Fits non-negative grid powers to full or diagonal-removed CSM observations | Observations, steering templates, noise dictionary, and budgets must match; author `CMF-NNLS` differs from Yardibi's sparsity-constrained `CMF-C` |
| `damas_nnls.m`, `damas_nnls_dr.m` & Python equivalents | Minimizes squared residual on the beamformed dirty map | Normal equations square the PSF Gram matrix, solving a distinct objective from CSM fitting despite sharing the NNLS name |
| `damas.c`, `damas_rand.c` | C MEX cyclic and randomized coordinate-descent updates | Fetching `.c` source neither compiles MEX binaries, launches MATLAB, nor reproduces paper experiments (none executed here) |
| `figures/FIGS_2D_EXP.m`, `FIGS_3D_EXP.m`, `FIGS_2D_SIM.m` | Author experimental and simulation plotting scripts | Require omitted `.mat` data and MATLAB; upstream README notes randomized draws, so single realizations never establish universal rankings |

<a id="distributed-reproduction"></a>

### 5.2 Chapter 13 Distributed Source Audit & Helper Contracts

Chapter 13's [`audit_upstream_distributed_contracts.py`](../../ch13/examples/audit_upstream_distributed_contracts.py) verifies two isolated upstream worktrees (see [Industrial Deployment](03_industrial_deployment.md#distributed-network-deployment) for network clock and payload analysis):

1. **[`fgnt/paderwasn`](https://github.com/fgnt/paderwasn) (MIT, 3 extracted pure-NumPy helpers)**:

    - Across 16 top-level cases, 13 match analytical expectations, 1 exposes a short-buffer bug (`coarse_sync` subtracts `len_sync - 1` when `len_sync = 8` exceeds a 4-sample impulse, returning `-4` and empty slices), and 2 return finite values on all-zero flat objectives (showing why callers must gate on energy and peak sharpness).
    - Static inspection of `sro_estimation.py` line 349 (`DynamicWACD`) finds a `16384`-sample delayed-mic activity slice vs. `8192` samples on the other three segments, verified by an independent array-gating check; full `paderwasn` requires `paderbox`/SciPy and remains unexecuted.

2. **[`AlexanderBertrandLab/Old_Code`](https://github.com/AlexanderBertrandLab/Old_Code) (`WOLA_DANSE1.m`, registered as `LicenseRef-Bertrand-DANSE-3-Conditions` due to missing root license and BSD warranty disclaimer)**: Archives 14 line-referenced static observations (oracle frame-start VAD, broadcast-then-smooth-then-update order, unregularized `inv()`, `eig()` largest-real-then-`abs()`, trailing loop termination) plus 5 independent NumPy numerical checks; no MATLAB/Octave binary was probed or run.
3. **Unexecuted distributed candidates**: [`p-didier/danse`](https://github.com/p-didier/danse) lacks an explicit license (`index_only`); [`p-didier/tidanseplus_batch`](https://github.com/p-didier/tidanseplus_batch) carries an upstream license conflict between root `LICENSE` (MIT) and `README.md` (GPL-3.0-or-later), preserved honestly without execution.

<a id="appendix-solver-contracts"></a>

<a id="appendix-b-reproduction"></a>

<a id="tac-contracts"></a>

### 5.3 Appendix A Solver Contracts, Appendix B Research Alignment & TAC Static Audit

- **Appendix A: [`pb_bss`](https://github.com/fgnt/pb_bss) `stable_solve` & numerical rank boundaries**. A solver returning finite numbers guarantees neither physical optimality nor intact `dtype` (see [E16-03](../../../../chapters_en/16_appendix-symbols-math.md#e16-03) and [E16-05](../../../../chapters_en/16_appendix-symbols-math.md#e16-05)). Inside `stable_solve`'s singular fallback, allocating the result via `np.zeros_like(B)` causes an integer RHS `B` to silently truncate fractional least-squares solutions into an all-zero integer matrix without warning; stacking a singular block alongside a nonsingular complex block even strips imaginary parts from the nonsingular block (`ComplexWarning`). Moreover, `stable_solve` requires square matrices and rejects 1D RHS vectors, and on singular noise covariance $\operatorname{diag}(0, 1)$, its least-squares vector $[0, 1]^\top$ has unit noise power `1` rather than the zero-noise MVDR optimum $[1, 0]^\top$. Two separate `numpy.linalg.lstsq` checks illustrate explicit `rcond` rank changes and empty `residuals` on square matrices.
- **Appendix B: Research-task alignment & TAC static AST audit**. Before comparing or reproducing frontier directions from [Appendix B §17.3](../../../../chapters_en/17_appendix-guide.md#sec-17-3), pin the exact output modality and auxiliary asset requirements:

| Research Direction | Output Modality & Reference Repos | Mandatory Preconditions & Scope Boundaries |
|---|---|---|
| CHiME-7/8/9 & DiCoW | Diarized enhancement stream (ECHI) or target text (DiCoW) | Pin front end, checkpoint, tokenizer, and scorer; DiCoW `example.py` (v1) vs. `app.py` (v2) model cards and gated Pyannote dependencies are distinct |
| Target Speaker Extraction | Single-speaker waveform (TEA-PSE 3.0, CIENet, SonicSieve, `wesep`) | Distinguish enrollment clips, directional cues, and physical attachments; SonicSieve requires its aligned 3D microstructure and is not software-only |
| Generative Enhancement & Separation | Conditional diffusion / flow waveforms (SGMSE+, StoRM, FlowSep, ArrayDPS/-Refine) | Pin active sampler dispatch (SGMSE+ uses `self.sde.sampler_type`; StoRM uses its argument), NFE, zero-peak guards, reference mic, and blind budgets; FlowSep is `index_only` (no license), ArrayDPS-Refine is literature-index only |
| Time-Frequency & Geometry-Agnostic | Complex spectrum (TF-GridNet) or variable-mic stacks (Kamo et al., [`yluo42/TAC`](https://github.com/yluo42/TAC)) | Separate single- vs. two-stage variants and tensor axes; `audit_tac_contracts.py` runs 10 static AST checks on 4 plain-text TAC files (`CC-BY-NC-SA-3.0-US`, `0` Torch calls), confirming internal permutation equivariance does not make outer `FaSNet_TAC` (which fixes Channel 0 as reference) permutation-invariant |

## 6. External Real-Recording & Native C/C++ Reproductions

The reproductions below interface with public real recordings or compile pinned C/C++ libraries locally; verify that CMake, `clang`/`gcc`, or external dataset caches are present before running:

| Target Component | Entry-Point Script & Command | Key Verified Boundaries & Caveats |
|---|---|---|
| **DEMAND (R01)** 16-mic river clip | `.venv/bin/python codes/chapters/ch02/examples/prepare_real_recordings.py --check` | CC BY-SA 3.0; verifies cross-channel spatial terms in 2- and 16-mic zero-delay averages (`+0.73 / +4.21 dB` above diagonal prediction); no speech ground truth, never SNR gain |
| **LOCATA** real array & **AMI** meeting clips | `ch05/examples/locata_estimated_steering.py`; `ch15/examples/ami_meeting_comparison.py`, `run_ami_sot.py` | LOCATA contrasts audio-estimated vs. optical steering on Dev Task 2; AMI runners compare shared far-field excerpts offline once external corpora/checkpoints are staged |
| **Native C audio utilities** (`libsoxr`, `libebur128`, `libsndfile`, `libsamplerate`, `STK DelayL`) | `.venv/bin/python codes/chapters/ch10/examples/run_industrial_interfaces.py --report ...`; `run_libsamplerate_sro.py`; `run_stk_delay_probe.py --report ...` | Builds scalar single-threaded static libraries in temp dirs: confirms explicit HQ alignment & EOF drain on 48→16 kHz resampling (mid-stream reset drops output to `15566` frames), `-6.0206 LU` half-amplitude drop / `null` silence, PCM16 `3/3/1/0` short-reads, and `DelayL` `0.1519` reset transient |
| **`libmysofa`** interpolation & loudness | `.venv/bin/python -m codes.chapters.ch01.examples.audit_libmysofa_interpolation --report ...`; `audit_libmysofa_loudness --report ...` | Compiles pinned C routines locally on 5 artificial HRTF structures; does not benchmark full SOFA lookup or binaural rendering |
| **`pyroomacoustics==0.10.0`** room simulation | `$PRA_VENV/bin/python codes/chapters/appendix_b/examples/room_srp_exercise.py --run --plot ... --audio-dir ... --results ...` | Offline read-only verification runs via `.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py`; produces 18 synthetic white-noise WAVs + `ROOM_RESULTS.png` (noting the ~40-sample offset from PRA's 81-tap fractional-delay filter) |
| **`ssspy` AuxIVA**, **SBL**, **SMP-PHAT**, **SpeexDSP/AEC3**, **`nara-wpe`** | `ch08/examples/reproduce_auxiva_reference.py`; `ch04/examples/reproduce_sbl_reference.py --output /path/to/out.json`; `reproduce_smpphat_reference.py` / `_portable_overlay.py`; `ch06/examples/aec_real_pair_experiment.py`, `aec3_offline_compare.py`; `ch07/examples/compare_wpe_reference.py` | Preserves unmodified SMP-PHAT arm64 float-to-`unsigned int` UB failure (isolated 2-line signed-cast overlay matches independent DFT within `<2e-4`); retains unconverged SBL stress trials; Speex/AEC3 real-pair runs report total power change only (no clean truth for double-talk ERLE or rankings) |

**Representative native and isolated-environment commands:**

```bash
# Build and probe scalar static libraries for libsoxr / libebur128 / libsndfile
.venv/bin/python codes/chapters/ch10/examples/run_industrial_interfaces.py --report codes/chapters/ch10/reports/industrial_interfaces_current.json
# Verify sealed room-simulation assets and run Ch 05 upstream beamformer audit in isolated PRA venv
.venv/bin/python codes/chapters/appendix_b/examples/check_room_assets.py
$PRA_VENV/bin/python -m codes.chapters.ch05.examples.audit_upstream_beamformers --report codes/chapters/ch05/reports/upstream_beamformers_current.json
# Re-run unmodified author SBL reference (writing outside tracked paths) and ssspy AuxIVA check
.venv/bin/python codes/chapters/ch04/examples/reproduce_sbl_reference.py --output tmp/sbl-rerun.json
.venv/bin/python -m codes.chapters.ch08.examples.reproduce_auxiva_reference
```

**Result-logging schema & hardware comparison readiness.** Record every new reproduction using structured fields—serializing unpopulated entries as `null` rather than `0`, and archiving both passes and failures:

```json
{
  "algorithm": "method and variant",
  "source_revision": "pinned Git revision in SOURCES.lock.json",
  "configuration": "path and content digest",
  "input": {"sample_rate_hz": null, "channels": null, "dataset_split": null},
  "environment": {"python": null, "dependencies": null, "hardware": null},
  "alignment": {"delay_samples": null, "reference_channel": null, "gain_rule": null},
  "random_seed": null,
  "evaluation": {"metric": null, "regions": null, "aggregation": null},
  "status": "not_run",
  "measurements": null
}
```

Candidates enter head-to-head comparison only under identical inputs, scoring intervals, and algorithmic-latency definitions. Hardware evaluations must profile cold start, steady state, P99.9 and observed maximum frame time, peak memory, and thermal/power state separately—an average RTF below `1.0` can still suffer consecutive callback deadline misses. See [Industrial Deployment and Evaluation](03_industrial_deployment.md) for detailed hardware measurement protocols.
