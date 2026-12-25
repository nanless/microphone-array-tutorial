# Microphone Array Signal Processing · From Fundamentals to Industrial Practice

🌐 [简体中文](README.md) ｜ **English**

An open bilingual textbook and runnable laboratory for beginners, algorithm researchers, and audio systems engineers. Starting from a hands-on two-microphone warm-up and interleaved math stations (Chapter 0), it builds up **DOA localization, beamforming, acoustic echo cancellation (AEC), WPE dereverberation, speech separation, and source tracking**, then extends to real-time systems engineering, product selection, and four frontier chapters on **acoustic imaging, distributed wireless arrays, spatial/wearable arrays, and conditioned target extraction**.

**[🌐 Interactive Online Course](https://nanless.github.io/microphone-array-tutorial/site_en/)** | **[🎧 6 Zero-Install Interactive Labs](https://nanless.github.io/microphone-array-tutorial/site_en/#course-labs)** | **[🚀 15-Minute Quick-Start](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html)** ([Markdown](chapters_en/00a_quickstart.md)) | **[📄 Read PDF Online (35.30 MiB · 1,889 pages)](https://nanless.github.io/microphone-array-tutorial/dist/microphone-array-tutorial-en.pdf)**

**16 chapters · 3 appendices · 360 runnable exercises · 180 numbered figures** · **340 listenable audio tracks (including a 12-group real-voice clinic) · 6 browser labs · 129 open-source reference links**

License: [MIT (code)](LICENSE) · [CC BY-NC-SA 4.0 (text & figures)](LICENSE-DOCS) | Offline: [Latest Release ZIP & PDFs](https://github.com/nanless/microphone-array-tutorial/releases/latest) · [Portable Intro Page](assets/readme/course-intro-en.html)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still-en.svg">
  <img alt="Three-stage mechanism of microphone array signal processing: top-left shows wavefront arrival time differences across a 4-mic linear array from target speaker A (−35°) and interferer B (+30°); bottom-left compares staggered raw channels against phase-aligned weighted output; right shows the polar MVDR beampattern maintaining 0 dB distortionless gain toward A while carving a deep spatial null toward B." src="assets/readme/course-cover-en.svg">
</picture>

### First Visit? Try It in 3 Steps (10 Minutes)

1. **Listen First (2 min, zero install)**: Open the [4-Mic Beamforming Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en), switch between single mic, source A, and source B, then switch the interferer to a 250 Hz tone to hear why small apertures lose suppression at low frequencies.
2. **Audition Real Speech & Room Recordings (3 min, zero install)**: Switch A/B tracks in the [Real-Audio Listening Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html#audio-real-audio-clinic) and the [LOCATA 15-Mic Real Room Demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases) to build perceptual intuition for localization, beamforming, AEC, and dereverberation.
3. **Run the Two-Mic Starter Code (5 min, CPU-only)**: Run the three commands below to reproduce the two-mic localization and SNR gain experiment, or follow the [15-Minute Quick-Start](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html) step by step.

---

## 3-Line Local Quick-Start (CPU-Only)

Check that `python3 --version` reports 3.12 or newer (otherwise substitute a newer installed interpreter such as `python3.13` in line 1; Windows PowerShell commands are in the [Quick-Start](chapters_en/00a_quickstart.md)). Run from the repository root:

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
```

Line 2 prints a two-mic comparison table where GCC-PHAT estimates an arrival angle of `+30.16°` (truth `+30.00°`) and delay of `+58.59 μs` (truth `+58.31 μs`), while aligned averaging delivers `+3.02 dB` net SNR gain (matching the `+3.01 dB` two-mic limit); line 3 prints concise Chapter 2–5 STFT, localization, and beamforming baseline metrics.

- **Explore Further (Exercises, Advanced Baselines & Local Preview)**: List Chapter 0 exercises, run Chapter 6–9 baselines, or launch the local preview server with full audio seeking:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

- **Unified CLI Options**: Chapter exercise CLIs share `--list`, `--exercise <ID>`, `--en`, and `--json`; the two-mic starter also accepts `--angle`, `--spacing-cm`, `--snr-db`, and `--save-dir <dir>` to export WAVs (see [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md) for the complete entrypoint index).
- **Interactive Website (Online & Local)**: Bundles offline MathJax 3.2.2 math rendering, `⌘K` / `Ctrl+K` full-site search, Core/Full reading-track toggles, inline symbol tooltips, and synchronized A/B playback across 340 audio tracks.

---

## Listen First: 6 Zero-Install Browser Labs

Every lab runs directly in the browser with no Python install and no microphone permission required. After cloning, you can double-click the local HTML files to run offline and switch languages in-page or via `?lang=en` (parameter details in [`assets/readme/lab/README_EN.md`](assets/readme/lab/README_EN.md)):

| Browser Lab | What You Can Experiment With Live | Online | Local Offline (Clone & Open) |
| --- | --- | --- | --- |
| **4-Mic Beamforming Lab** | Switch between single mic, source A, and source B, then flip B to a 250 Hz tone to hear low-frequency breakdown (`< 0.01%` vs. `82.1%` residual energy) | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | `assets/readme/lab/array-lab.html` |
| **DOA Spectrum Sandbox** | Compare GCC-PHAT, Bartlett/SRP, and MUSIC spatial spectra, and observe multipath false peaks and coherent-source collapse | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | `assets/readme/lab/doa-lab.html` |
| **AEC Interactive Lab** | Toggle double-talk weight freeze and loudspeaker clipping to hear echo leakage, double-talk speech clipping, and residual tails | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | `assets/readme/lab/aec-lab.html` |
| **WPE Dereverberation Lab** | Sweep room $T_{60}$, guard delay $\Delta$, and prediction order $K$ to see how setting $\Delta$ too small cancels target speech | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | `assets/readme/lab/wpe-lab.html` |
| **Multi-Source Tracking Sandbox** | Switch between CV Kalman, Langevin, and IMM motion models plus GNN and JPDA data association, click the canvas to inject reflection outliers, and observe Mahalanobis gating and crossing identity swaps | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | `assets/readme/lab/tracking-lab.html` |
| **End-to-End Pipeline Lab** | Budget cascade latency and real-time factor (RTF), and audition the 2 ms hear-through comb-filtering coloration | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | `assets/readme/lab/pipeline-lab.html` |

---

## Real-Audio Listening Clinic & Real Recordings

### Real-Audio Listening Clinic (12 Groups · 53 Real-Voice & Acoustic Clips)

Built from four public corpora—AISHELL-3, LibriSpeech, OpenSLR SLR28, and SADIE II—so you can directly compare before/after audio in the browser (local files and licenses in [`assets/real_audio_clinic/`](assets/real_audio_clinic/) and [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt)):

- **Direct Online Listening**: [Quick-Start Localization & Denoising Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/00a_quickstart.html#audio-real-audio-clinic) · [AEC Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/06_aec.html#audio-real-audio-clinic) · [WPE Dereverberation Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/07_wpe-dereverberation.html#audio-real-audio-clinic) · [Engineering Pipeline Clinic](https://nanless.github.io/microphone-array-tutorial/site_en/10_engineering-practice.html#audio-real-audio-clinic) · [All 340 Site Audio Tracks](https://nanless.github.io/microphone-array-tutorial/site_en/#audio-assets)

### Real Multi-Mic Recording Comparisons

- **[LOCATA 15-Mic Real Room Demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases)** (level chart in [`levels-en.svg`](assets/readme/cases/locata/levels-en.svg)): On real reverberant room recordings of two talkers, SRP-PHAT estimates `35°` for speaker A (optical truth `34.4°`) and `16°` for speaker B (truth `18.5°`). Over 300–3400 Hz, total recorded energy with MVDR plus postfiltering is **12.9 dB** lower than delay-and-sum during the B-only segment and **1.5 dB** lower during the A-only segment.
- **[DEMAND 16-Mic Real Outdoor Recording](https://nanless.github.io/microphone-array-tutorial/site_en/02_basics-signal-model.html#audio-real-demand)** (notes in [`codes/chapters/ch02/real_audio/README.md`](codes/chapters/ch02/real_audio/README.md)): A 10-second 16-channel synchronized river recording comparing 1-mic, 2-mic, and 16-mic averaging to show how spatial correlation caps averaging gain.
- **Controlled Failure-Mode Synthetic Suite**: An additional 279 reproducible synthetic WAV clips isolate exact failure boundaries—including grating lobes, polarity inversion, double-talk divergence, and `100 ppm` clock drift—all playable in the [Site Audio Index](https://nanless.github.io/microphone-array-tutorial/site_en/#audio-assets) and cataloged by chapter in [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md).

---

## Why Multiple Microphones? Six Core Problems at a Glance

A single microphone collapses target speech, competing talkers, room reflections, and loudspeaker playback onto one waveform. Synchronized microphones capture inter-channel time and phase differences for localization and directional pickup; acoustic echo cancellation additionally requires a synchronized reference tapped from the playback chain.

| Core Module | Practical Question Solved | Physical Clues & Representative Algorithms | Output & Direct Chapter |
| --- | --- | --- | --- |
| **DOA Localization** | Where is the talker, and why do reflections mislead estimates? | Inter-mic delays & subspace orthogonality: GCC-PHAT, SRP-PHAT, MUSIC, ESPRIT | Bearing or spatial coordinates (no audio output) · [Chapter 4](chapters_en/04_doa-estimation.md) |
| **Beamforming** | How can we preserve target speech while attenuating off-axis interference? | Delay alignment (DSB), noise-optimal weights (MVDR/LCMV), distortion–noise trade-off (MWF) | Enhanced mono or binaural audio · [Chapter 5](chapters_en/05_beamforming.md) |
| **Acoustic Echo Cancellation (AEC)** | How do we suppress playback echo during full-duplex calls? | Synchronized playback loopback & partitioned frequency-domain filters: NLMS, PBFDAF, APA, FDKF, DTD | Near-end speech with reduced echo · [Chapter 6](chapters_en/06_aec.md) |
| **Blind Dereverberation (WPE)** | How do we shorten late room tails without a clean reference? | Multi-channel delayed linear prediction past guard interval $\Delta$: batch & online WPE | Dereverberated speech · [Chapter 7](chapters_en/07_wpe-dereverberation.md) |
| **Speech Separation** | How do we unmix simultaneous talkers into separate streams? | Cross-frequency source priors, activity guidance & masks: IVA, ILRMA, GSS, PIT, CSS | Separated speaker audio tracks · [Chapter 8](chapters_en/08_speech-separation.md) |
| **Source Tracking** | How do we hold a steady beam when talkers move or pause? | Bayesian state-space filtering & data association: Kalman, Particle Filter, IMM, track lifecycle | Smooth angle trajectories & uncertainty · [Chapter 9](chapters_en/09_source-tracking.md) |

---

## Curriculum, Three-Tier Reading System & Four Reader Routes

Chapters follow one consistent three-tier marking system so first-time readers stay on the main track: **unmarked sections** form the essential core backbone; **`[★★ Advanced]`** marks algorithmic variants and deeper derivations you can skip on a first pass; **`[★★★ Specialized]`** marks derivations relying on the Gate 3 toolbox in [Appendix C](chapters_en/18_appendix-advanced-math.md).

| Stage | Scope | Topics Covered | Direct Links |
| --- | --- | --- | --- |
| **Warm-Up & Math Foundations** | Overview, Quick-Start, Ch 0–3 | 15-minute two-mic starter, five interleaved math stations (Gates 1A/1B/2A/2B/2C), SNR & binaural cues, propagation & STFT covariance, six geometry families & aliasing | [Overview](chapters_en/00_overview.md) · [Quick-Start](chapters_en/00a_quickstart.md) · [Ch 0 Math](chapters_en/00_math-foundations.md) · [01 Problem](chapters_en/01_problem-definition.md) · [02 Signal Model](chapters_en/02_basics-signal-model.md) · [03 Geometry](chapters_en/03_array-geometry.md) |
| **Six Core Algorithms** | Ch 4–9 | DOA estimation, fixed/adaptive/mask beamforming, dual-track AEC, WPE dereverberation, blind/guided/streaming separation, Bayesian multi-source tracking | [04 DOA](chapters_en/04_doa-estimation.md) · [05 Beamforming](chapters_en/05_beamforming.md) · [06 AEC](chapters_en/06_aec.md) · [07 WPE](chapters_en/07_wpe-dereverberation.md) · [08 Separation](chapters_en/08_speech-separation.md) · [09 Tracking](chapters_en/09_source-tracking.md) |
| **Real-Time Systems & Selection** | Ch 10–11 | Master cascade & loopback taps, SRO clock sync & fixed-point range, dead-mic fallback, latency/compute/power budgets, Pareto selection & testable specs | [10 Engineering](chapters_en/10_engineering-practice.md) · [11 Selection](chapters_en/11_selection-guide.md) |
| **Four Frontier Chapters** | Ch 12–15 | Acoustic camera deconvolution, bandwidth-limited distributed arrays (DANSE), Ambisonics & wearable micro-arrays, conditioned target extraction & diarization | [12 Imaging](chapters_en/12_acoustic-imaging.md) · [13 Distributed](chapters_en/13_distributed-enhancement.md) · [14 Wearable](chapters_en/14_spatial-wearable-arrays.md) · [15 Target Extraction](chapters_en/15_target-extraction-diarization.md) |
| **Reference & Toolbox** | Appendices A / B / C (Ch 16–18) | Master notation & bilingual glossary, literature/challenge map & troubleshooting tree, Gate 3 advanced math toolbox ($\mathrm{SO}(3)$ / Khatri–Rao / convex opt / spherical harmonics) | [Appendix A: Symbols](chapters_en/16_appendix-symbols-math.md) · [Appendix B: Guide](chapters_en/17_appendix-guide.md) · [Appendix C: Advanced Math](chapters_en/18_appendix-advanced-math.md) |

- **Beginners**: Try the [4-Mic Beamforming Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) and [Quick-Start](chapters_en/00a_quickstart.md), then progress through [Gate 1A (§0.1)](chapters_en/00_math-foundations.md#sec-0-1) → [Chapter 1](chapters_en/01_problem-definition.md) → [Gate 1B (§0.2)](chapters_en/00_math-foundations.md#sec-0-2) → [Chapters 2–3](chapters_en/02_basics-signal-model.md) → [Gate 2 (§0.3–§0.5)](chapters_en/00_math-foundations.md#sec-0-3) → the core backbone of [Chapters 4–9](chapters_en/04_doa-estimation.md).
- **Algorithm & ML Researchers**: Start from [Ch 0 §0.6 Math Lookup](chapters_en/00_math-foundations.md#sec-0-6) and [Chapter 2](chapters_en/02_basics-signal-model.md), study Chapters 4–9 in full plus Chapters 12–15, and pull [Appendix C](chapters_en/18_appendix-advanced-math.md) and [Appendix B's Field Map](chapters_en/17_appendix-guide.md#sec-17-2) on demand.
- **Embedded & Audio Systems Engineers**: Start with the [Online Engineering Overview](https://nanless.github.io/microphone-array-tutorial/site_en/#course-engineering), then jump to the [Chapter 6 Core Track](chapters_en/06_aec.md), [Chapter 10 Engineering](chapters_en/10_engineering-practice.md), the [Appendix B Troubleshooting Table](chapters_en/17_appendix-guide.md#sec-17-4), and the [Industrial Deployment Manual](codes/chapters/ch00/research_en/03_industrial_deployment.md).
- **System Architects & Product Leads**: Begin with [Chapter 11 Selection & Specs](chapters_en/11_selection-guide.md) to set latency, aperture, compute, and certification bounds, then cross-check [Chapter 3](chapters_en/03_array-geometry.md), [Chapter 5](chapters_en/05_beamforming.md), and form-factor chapters (Ch 12–15).

---

## Repository Map & Dual License

- **Lightweight Course Overview & Figure Map**: [`chapters_en/00_overview.md`](chapters_en/00_overview.md)
- **Runnable Code & Companion Audio Inventory by Chapter**: [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md)
- **Real-Audio Listening Clinic (12 groups / 53 real-audio clips)**: [`assets/real_audio_clinic/`](assets/real_audio_clinic/) ([`MANIFEST.json`](assets/real_audio_clinic/MANIFEST.json) · [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt))
- **Algorithm Coverage Matrix (Equations ↔ Code ↔ Tests ↔ Upstream)**: [`codes/chapters/ch00/COVERAGE_EN.md`](codes/chapters/ch00/COVERAGE_EN.md)
- **Upstream Source & Industrial Deployment Manuals (6 Guides)**: [`codes/chapters/ch00/research_en/README.md`](codes/chapters/ch00/research_en/README.md)
- **Upstream Lockfile & Offline Acquisition Guide**: [`codes/chapters/ch00/upstream/README_EN.md`](codes/chapters/ch00/upstream/README_EN.md)
- **Figure Generation, Static Site & Tagged A4 PDF Build Guide**: [`scripts/README_EN.md`](scripts/README_EN.md)
- **Third-Party Attributions & Dataset Terms**: [`codes/chapters/ch00/THIRD_PARTY_EN.md`](codes/chapters/ch00/THIRD_PARTY_EN.md)
- **Collaboration Guide & Chinese Edition**: [`AGENTS_EN.md`](AGENTS_EN.md) · [`README.md`](README.md) · [`chapters/`](chapters/00_overview.md) · [`dist/microphone-array-tutorial.pdf`](dist/microphone-array-tutorial.pdf)

Original software and scripts in this repository are licensed under the [MIT License](LICENSE); original textbook prose, research manuals, and pedagogical figures are licensed under [CC BY-NC-SA 4.0](LICENSE-DOCS). Third-party code adaptations and public acoustic datasets retain their respective original licenses.

---

<details>
<summary><strong>Developer Verification & Builds (Unit Tests, Quality Gates, Site & PDF)</strong></summary>

Run these commands from the repository root with `.venv` (see [`scripts/README_EN.md`](scripts/README_EN.md#optional-verification) for cross-platform and optional verification requirements):

```bash
# 1. Run Chapter 0 and full repository unit tests
.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v
.venv/bin/python -m unittest discover -s tests -p 'test_codes*.py' -v

# 2. Verify bilingual top bars, frontend/lab/clinic checks, editorial lint, and release quality gates
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/frontend_check.py --ci --require-all
.venv/bin/python scripts/labs/build_labs.py --check
.venv/bin/python scripts/make_real_audio_clinic.py --check
.venv/bin/python scripts/style_lint.py --strict --layer1-audit
.venv/bin/python scripts/style_lint.py --en --strict --layer1-audit
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py

# 3. Rebuild Chinese/English static websites and tagged A4 monograph PDFs
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
.venv/bin/python scripts/build_pdf.py && .venv/bin/python scripts/build_pdf_en.py
```

</details>
