# Microphone Array Signal Processing · From Fundamentals to Industrial Practice

🌐 [简体中文](README.md) ｜ **English**

An open bilingual (English & Chinese) textbook and runnable laboratory for beginners, algorithm researchers, and audio systems engineers. Newcomers can start by listening to a four-microphone array steer in the browser, then run a two-microphone localization and denoising experiment in 15 minutes. Chapter 0 supplies five interleaved math stations, leading into **DOA localization, beamforming, acoustic echo cancellation (AEC), WPE dereverberation, speech separation, and source tracking**, followed by real-time synchronization, latency/compute budgeting, system selection, and four frontier chapters on **acoustic imaging, distributed wireless arrays, spatial/wearable arrays, and conditioned target extraction**.

**[🚀 15-Minute Quick-Start](chapters_en/00a_quickstart.md)** ｜ **[🌐 Interactive Online Course →](https://nanless.github.io/microphone-array-tutorial/site_en/)** ｜ **[📄 Monograph PDF (39.5 MiB · 1,706 pages)](dist/microphone-array-tutorial-en.pdf)**

**16 chapters · 3 appendices · 360 runnable exercises · 180 numbered figures** · **283 published companion WAVs + 12-group / 53-clip Real-Audio Listening Clinic** · **129 indexed upstream Git sources** (plus the [Full Overview](chapters_en/00_overview.md), [15-Minute Quick-Start](chapters_en/00a_quickstart.md), and on-demand [Appendix C: Advanced Math Toolbox](chapters_en/18_appendix-advanced-math.md))

Original code is licensed under the [MIT License](LICENSE); original prose and figures are licensed under [CC BY-NC-SA 4.0](LICENSE-DOCS). The [latest release](https://github.com/nanless/microphone-array-tutorial/releases/latest) provides offline website ZIPs, monograph PDFs, and source archives. After cloning locally, run `scripts/serve_site.py --lang en` to preview the site with full audio seeking support.

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still-en.svg">
  <img alt="Three-stage mechanism of microphone array signal processing: top-left shows wavefront arrival time differences across a 4-mic linear array from target speaker A (−35°) and interferer B (+30°); bottom-left compares staggered raw channels against phase-aligned weighted output; right shows the polar MVDR beampattern maintaining 0 dB distortionless gain toward A while carving a deep spatial null toward B." src="assets/readme/course-cover-en.svg">
</picture>

---

## 3-Line Local Quick-Start (CPU-Only)

Check that `python3 --version` reports 3.12 or newer (otherwise substitute a newer installed interpreter such as `python3.13` in line 1; Windows PowerShell commands are in the [Quick-Start](chapters_en/00a_quickstart.md)). Run from the repository root containing `requirements.txt`:

```bash
python3 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
```

- **Line 2** runs the two-mic starter demo and prints a readable comparison table: GCC-PHAT estimates an arrival angle of `+30.16°` (truth `+30.00°`) and delay of `+58.59 μs` (truth `+58.31 μs`), while aligned averaging delivers `+3.02 dB` net SNR gain (matching the `+3.01 dB` two-mic limit). Pass `--angle`, `--spacing-cm`, or `--snr-db` to vary parameters, `--save-dir <dir>` to export WAVs, or `--json` for strict JSON.
- **Line 3** prints concise Chapter 2–5 STFT, localization, and beamforming baseline metrics. To browse Chapter 0 exercises, run Chapter 6–9 baselines, or launch the local HTTP `206` preview server:

```bash
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises --list
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

---

## Listen First: Six Browser Labs & Real-Audio Listening Clinic

Every interactive lab runs directly in the browser with no Python install and no microphone permission required (offline files live under [`assets/readme/lab/`](assets/readme/lab/README_EN.md)):

| Browser Lab | What You Can Experiment With Live | Online | Local File |
| --- | --- | --- | --- |
| **4-Mic Beamforming Lab** | Switch between single mic, source A, and source B, then flip B to a 250 Hz tone to hear low-frequency breakdown (`< 0.01%` vs. `82.1%` residual energy) | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) | [`array-lab.html`](assets/readme/lab/array-lab.html) |
| **DOA Spectrum Sandbox** | Compare GCC-PHAT, SRP-PHAT, and MUSIC spatial spectra and observe multipath false peaks and coherent-source collapse | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/doa-lab.html?lang=en) | [`doa-lab.html`](assets/readme/lab/doa-lab.html) |
| **AEC Interactive Lab** | Toggle double-talk weight freeze and loudspeaker clipping to hear echo leakage, double-talk speech clipping, and residual tails | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/aec-lab.html?lang=en) | [`aec-lab.html`](assets/readme/lab/aec-lab.html) |
| **WPE Dereverberation Lab** | Sweep room $T_{60}$, guard delay $\Delta$, and prediction order $K$ to see how setting $\Delta$ too small cancels target speech | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/wpe-lab.html?lang=en) | [`wpe-lab.html`](assets/readme/lab/wpe-lab.html) |
| **Multi-Source Tracking Sandbox** | Drag moving talkers across 2D space to inspect Kalman/particle updates, Mahalanobis gating, and crossing-track identity swaps | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/tracking-lab.html?lang=en) | [`tracking-lab.html`](assets/readme/lab/tracking-lab.html) |
| **End-to-End Pipeline Lab** | Budget cascade latency and real-time factor (RTF), and audition the 2 ms hear-through comb-filtering coloration | [Launch](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/pipeline-lab.html?lang=en) | [`pipeline-lab.html`](assets/readme/lab/pipeline-lab.html) |

**Real-Audio Listening Clinic**:

- **[LOCATA 15-Mic Real Room Demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases)** (level chart in [`levels-en.svg`](assets/readme/cases/locata/levels-en.svg)): On real reverberant room recordings of two talkers, SRP-PHAT estimates `35°` for speaker A (optical truth `34.4°`) and `16°` for speaker B (truth `18.5°`). Over 300–3400 Hz, total recorded energy with MVDR plus postfiltering is **12.9 dB** lower than delay-and-sum during the B-only segment and **1.5 dB** lower during the A-only segment.
- **[DEMAND 16-Mic Real Outdoor Recording](codes/chapters/ch02/real_audio/MANIFEST.json)**: A 10-second 16-channel synchronized river recording comparing 1-mic, 2-mic, and 16-mic averaging to show how spatial correlation caps averaging gain.
- **[Real-Audio Listening Clinic (12 groups, 53 real speech/room/noise derivative clips)](assets/real_audio_clinic/) & 283 Published Companion WAVs**: Real-world clinic clips anchor perceptual listening, while the 283 published companion WAVs (31 deterministic synthesis suites totaling 279 WAVs + 1 DEMAND real-recording suite of 4 WAVs; 32 manifests indexed in [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md)) isolate exact failure modes such as grating lobes, polarity inversion, double-talk divergence, and `100 ppm` clock drift.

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
| **Warm-Up & Math Foundations** | Overview, Quick-Start, Ch 0–3 | 15-minute two-mic starter, five interleaved math stations (Gates 1A/1B/2A/2B/2C), SNR & binaural cues, propagation & STFT covariance, six geometry families & aliasing | [Overview](chapters_en/00_overview.md) · [Quick-Start](chapters_en/00a_quickstart.md) · [Ch 0 Math](chapters_en/00_math-foundations.md) · [01](chapters_en/01_problem-definition.md) · [02](chapters_en/02_basics-signal-model.md) · [03](chapters_en/03_array-geometry.md) |
| **Six Core Algorithms** | Ch 4–9 | DOA estimation, fixed/adaptive/mask beamforming, dual-track AEC, WPE dereverberation, blind/guided/streaming separation, Bayesian multi-source tracking | [04 DOA](chapters_en/04_doa-estimation.md) · [05 Beamforming](chapters_en/05_beamforming.md) · [06 AEC](chapters_en/06_aec.md) · [07 WPE](chapters_en/07_wpe-dereverberation.md) · [08 Separation](chapters_en/08_speech-separation.md) · [09 Tracking](chapters_en/09_source-tracking.md) |
| **Real-Time Systems & Selection** | Ch 10–11 | Master cascade & loopback taps, SRO clock sync & fixed-point range, dead-mic fallback, latency/compute/power budgets, Pareto selection & testable specs | [10 Engineering](chapters_en/10_engineering-practice.md) · [11 Selection](chapters_en/11_selection-guide.md) |
| **Four Frontier Chapters** | Ch 12–15 | Acoustic camera deconvolution, bandwidth-limited distributed arrays (DANSE), Ambisonics & wearable micro-arrays, conditioned target extraction & diarization | [12 Imaging](chapters_en/12_acoustic-imaging.md) · [13 Distributed](chapters_en/13_distributed-enhancement.md) · [14 Wearable](chapters_en/14_spatial-wearable-arrays.md) · [15 Target Extraction](chapters_en/15_target-extraction-diarization.md) |
| **Reference & Toolbox** | Appendices A / B / C (Ch 16–18) | Master notation & bilingual glossary, literature/challenge map & troubleshooting tree, Gate 3 advanced math toolbox ($\mathrm{SO}(3)$ / Khatri–Rao / convex opt / spherical harmonics) | [Appendix A: Symbols](chapters_en/16_appendix-symbols-math.md) · [Appendix B: Guide](chapters_en/17_appendix-guide.md) · [Appendix C: Advanced Math](chapters_en/18_appendix-advanced-math.md) |

- **Beginners**: Try the [4-Mic Beamforming Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) and [Quick-Start](chapters_en/00a_quickstart.md), then progress through [Gate 1A (§0.1)](chapters_en/00_math-foundations.md#sec-0-1) → [Chapter 1](chapters_en/01_problem-definition.md) → [Gate 1B (§0.2)](chapters_en/00_math-foundations.md#sec-0-2) → [Chapters 2–3](chapters_en/02_basics-signal-model.md) → [Gate 2 (§0.3–§0.5)](chapters_en/00_math-foundations.md#sec-0-3) → the core backbone of [Chapters 4–9](chapters_en/04_doa-estimation.md).
- **Algorithm & ML Researchers**: Start from [Ch 0 §0.6 Math Lookup](chapters_en/00_math-foundations.md#sec-0-6) and [Chapter 2](chapters_en/02_basics-signal-model.md), study Chapters 4–9 in full plus Chapters 12–15, and pull [Appendix C](chapters_en/18_appendix-advanced-math.md) and [Appendix B's Field Map](chapters_en/17_appendix-guide.md#sec-17-2) on demand.
- **Embedded & Audio Systems Engineers**: Jump to the [Chapter 6 Core Track](chapters_en/06_aec.md), [Chapter 10 Engineering](chapters_en/10_engineering-practice.md), the [Appendix B Troubleshooting Table](chapters_en/17_appendix-guide.md#sec-17-4), and the [Industrial Deployment Manual](codes/chapters/ch00/research_en/03_industrial_deployment.md).
- **System Architects & Product Leads**: Begin with [Chapter 11 Selection & Specs](chapters_en/11_selection-guide.md) to set latency, aperture, compute, and certification bounds, then cross-check [Chapter 3](chapters_en/03_array-geometry.md), [Chapter 5](chapters_en/05_beamforming.md), and form-factor chapters (Ch 12–15).

---

## Repository Map & Dual License

- **Lightweight Course Overview & Figure Map**: [`chapters_en/00_overview.md`](chapters_en/00_overview.md)
- **Runnable Code & 283-WAV Inventory by Chapter**: [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md)
- **Real-Audio Listening Clinic (12 groups / 53 WAVs + WebPs)**: [`assets/real_audio_clinic/`](assets/real_audio_clinic/) ([`MANIFEST.json`](assets/real_audio_clinic/MANIFEST.json) · [`NOTICE.txt`](assets/real_audio_clinic/NOTICE.txt))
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

# 2. Verify bilingual top bars, editorial lint, and release quality gates
.venv/bin/python scripts/language_bars.py --check
.venv/bin/python scripts/style_lint.py
.venv/bin/python scripts/style_lint.py --en
.venv/bin/python scripts/quality_check.py
.venv/bin/python scripts/quality_check_en.py

# 3. Rebuild Chinese/English static websites and tagged A4 monograph PDFs
.venv/bin/python scripts/build_site.py && .venv/bin/python scripts/build_site_en.py
.venv/bin/python scripts/build_pdf.py && .venv/bin/python scripts/build_pdf_en.py
```

</details>
