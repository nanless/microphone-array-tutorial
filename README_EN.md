# Microphone Array Signal Processing · From Fundamentals to Industrial Practice

🌐 [简体中文](README.md) ｜ **English**

An open bilingual (English & Chinese) technical monograph and runnable engineering laboratory for beginners, researchers, and audio systems engineers. Newcomers can start with a **15-Minute Quick-Start** to hear and code four-microphone steering right away, then climb a **Four-Gate Progressive Math Ladder (Gates 1A → 1B → 2 in Chapter 0, with Gate 3 advanced tools shelved cleanly in Appendix C)** to master **DOA localization, beamforming, acoustic echo cancellation (AEC), WPE dereverberation, speech separation, and source tracking**—before bridging directly into real-time synchronization, latency/compute budgeting, system selection, and four frontier chapters on **acoustic imaging, distributed arrays, spatial/wearable arrays, and conditioned target extraction**.

**[🚀 15-Minute Quick-Start](chapters_en/00a_quickstart.md)** · **[Interactive English Course →](https://nanless.github.io/microphone-array-tutorial/site_en/)** · **[▶ 1-Click 4-Mic Browser Lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en)** · **[🔊 15-Mic Room Demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases)** · **[Monograph PDF](dist/microphone-array-tutorial-en.pdf)** · [Full Contents](chapters_en/00_overview.md)

**16 chapters · 3 appendices · 360 runnable exercises · 126 numbered figures** · **283 companion WAV files** · **129 upstream Git project source entries** (plus the [15-Minute Quick-Start](chapters_en/00a_quickstart.md) and on-demand [Appendix C: Advanced Math Toolbox](chapters_en/18_appendix-advanced-math.md))

| Curriculum Scope | Progressive Math Ladder | Visual Proofs & Figures | Runnable Code & Audio | Licensing & Releases |
| --- | --- | --- | --- | --- |
| Overview + Quick-Start + Ch 0–15 + Appendices A/B/C | **4 Gates**: 1A/1B/2 in Ch 0; advanced Gate 3 isolated in Appendix C | **126 numbered figures** (including **39 visual concept & hard-math proofs**, Figs 88–126) | **360 exercises** (pure NumPy, CPU-only) + **283 WAV clips** | Code MIT · Prose & Figures CC BY-NC-SA 4.0 · [Latest Release](https://github.com/nanless/microphone-array-tutorial/releases/latest) |

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/readme/course-cover-still-en.svg">
  <img alt="Three-stage mechanism of microphone array signal processing: top-left shows wavefront arrival time differences across a 4-mic linear array from target speaker A (−35°) and interferer B (+30°); bottom-left compares staggered raw channels against phase-aligned weighted output; right shows the polar MVDR beampattern maintaining 0 dB distortionless gain toward A while carving a deep spatial null toward B." src="assets/readme/course-cover-en.svg">
</picture>

---

## 3-Line Local Quick-Start (CPU-Only)

Core exercises rely solely on lightweight scientific Python packages (`numpy`, `matplotlib`) with zero GPU requirement. Install, run the Chapter 0 verification suite, and execute unit tests in three lines:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python -m unittest discover -s tests -p 'test_codes_ch00*.py' -v
```

To run the cross-chapter localization, beamforming, AEC, WPE, separation, and tracking baselines next:

```bash
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines
```

---

## Why Multiple Microphones? Six Core Problems at a Glance

A single microphone collapses target speech, competing talkers, room reflections, and loudspeaker echo onto one waveform. Synchronized microphones unlock microsecond inter-channel arrival delays, spatial covariance structure, and playback reference signals so each physical problem can be disentangled cleanly:

| Core Module | Practical Question Solved | Physical Clues & Representative Algorithms | Output & Direct Chapter |
| --- | --- | --- | --- |
| **DOA Localization** | Where is the talker, and why do reflections create false peaks? | Inter-mic time delays & subspace orthogonality: GCC-PHAT, SRP-PHAT, MUSIC, ESPRIT | Azimuth/elevation or 3D coordinates · [Chapter 4](chapters_en/04_doa-estimation.md) |
| **Beamforming** | How do we preserve target speech distortionlessly while suppressing side noise? | Steering-vector constraints & interference covariance inversion: DSB, Superdirective, MVDR, LCMV, GSC, MWF | Enhanced mono or binaural audio · [Chapter 5](chapters_en/05_beamforming.md) |
| **Acoustic Echo Cancellation (AEC)** | How do we remove the device's own loudspeaker playback during full-duplex calls? | Synchronized playback loopback & partitioned frequency-domain adaptation: NLMS, PBFDAF, APA, FDKF, DTD (**Core / Advanced dual-track**) | Echo-free near-end speech · [Chapter 6](chapters_en/06_aec.md) |
| **Blind Dereverberation (WPE)** | How do we strip late room reflections without a clean reference signal? | Multi-channel delayed linear prediction with guard interval $\Delta$: offline/online WPE, contrasted with known-path MINT | Dereverberated speech · [Chapter 7](chapters_en/07_wpe-dereverberation.md) |
| **Speech Separation** | How do we unmix overlapping talkers (the cocktail party problem)? | Cross-frequency source priors, activity guidance & masks: IVA, ILRMA, GSS, PIT, streaming CSS | Separated speaker streams · [Chapter 8](chapters_en/08_speech-separation.md) |
| **Source Tracking** | How do we keep adaptive beams locked when talkers move or pause? | Bayesian state-space filtering & data association: Kalman, Particle Filter, IMM, track lifecycle | Smooth angle trajectories & uncertainty · [Chapter 9](chapters_en/09_source-tracking.md) |

---

## Four Pedagogical Highlights

- **15-Minute Quick-Start + Four-Gate Progressive Math Ladder**: Warm up with a browser lab and a 25-line two-mic demo in the [Quick-Start](chapters_en/00a_quickstart.md), then step through [Chapter 0](chapters_en/00_math-foundations.md) gate by gate—**Gate 1A (3D real vectors & dB) → Gate 1B (complex phasors & STFT) → Gate 2 (covariance, eigendecomposition & optimal filtering)**—while **Gate 3** advanced machinery ($\mathrm{SO}(3)$ rotations, Khatri–Rao products, convex/MM optimization, spherical harmonics) sits on demand in [Appendix C](chapters_en/18_appendix-advanced-math.md) so newcomers are never ambushed up front.
- **39 Visual Concept & Hard-Math Proof Figures (Figs 88–126) + Zero-Jump Derivations**: All **126 numbered figures** are deterministically script-generated, including Figs 88–126 visualizing complex phasor geometry, spatial aliasing grating lobes, MVDR ellipsoid tangency, partitioned overlap-save blocks, and WPE guard intervals. Challenging proofs unpack in five steps: physical intuition → 2D hand example → step-by-step algebra → figure walkthrough → failure boundary.
- **Chapter 6 Dual-Track Navigation + 283 Audio Benchmarks Exposing Failure Modes**: Our largest chapter, [Chapter 6 (AEC)](chapters_en/06_aec.md), offers an explicit **Core Backbone vs. `[★★ Advanced]`** reading track. Across **32 manifests and 283 WAVs**, dedicated failure benchmarks reproduce grating lobes, coherent reflection false peaks, steering-mismatch cancellation, low-frequency white-noise amplification, AEC double-talk divergence, and `100 ppm` sampling-rate offset (SRO) drift.
- **360 Pure-NumPy Exercises + Hardware Deployment & Upstream Ecosystem**: Every core algorithm ships as inspectable pure-NumPy code with exact-fraction hand anchors. [Chapters 10](chapters_en/10_engineering-practice.md) and [11](chapters_en/11_selection-guide.md) budget end-to-end latency, fixed-point headroom, MACs, and Pareto acceptance specs, backed by [6 implementation manuals](codes/chapters/ch00/research_en/README.md) auditing WebRTC AEC3, SpeexDSP, `nara_wpe`, Acoular, `pyroomacoustics`, and 129 upstream repositories.

---

## Listen First: Two Zero-Install Browser Experiments

1. **[15-Mic Real Room Localization & MVDR Comparison](https://nanless.github.io/microphone-array-tutorial/site_en/#course-cases)**: Built on real multichannel room recordings from the LOCATA benchmark. Toggle between speakers A and B to inspect SRP-PHAT spatial spectra (35° estimate vs. 34.4° optical ground truth) and A/B-compare single mic, 15-mic delay-and-sum, and MVDR with postfiltering (300–3400 Hz total recorded energy **12.9 dB** below Delay-and-Sum in the B-only segment and **1.5 dB** below it in the A-only segment).
2. **[Which Side Should Four Mics Listen To? Interactive Browser Lab (EN / 中文)](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en)** (offline guide in [`assets/readme/lab/`](assets/readme/lab/README_EN.md)): Steer live between source A and source B, then flip B to a **250 Hz low tone**—hear and verify why identical sample delays suppress high-frequency B below **0.01%** yet leave **82.1% power** at 250 Hz.

---

## Complete Curriculum & Tailored Reading Routes

| Stage | Scope | Topics Covered | Direct Links |
| --- | --- | --- | --- |
| **Warm-Up & Progressive Foundations** | Overview, Quick-Start, Ch 0–3 | 15-minute two-mic warm-up, Four-Gate math ladder (Gates 1A/1B/2), SNR metrics & binaural cues, near/far-field propagation & STFT spatial covariance, linear/circular/spherical/sparse array geometry | [Overview](chapters_en/00_overview.md) · [Quick-Start](chapters_en/00a_quickstart.md) · [Ch 0 Math](chapters_en/00_math-foundations.md) · [01](chapters_en/01_problem-definition.md) · [02](chapters_en/02_basics-signal-model.md) · [03](chapters_en/03_array-geometry.md) |
| **Six Core Algorithms** | Ch 4–9 | DOA estimation, fixed/adaptive/neural beamforming, dual-track linear & hybrid AEC, WPE dereverberation, blind/guided/neural separation, Bayesian multi-speaker tracking | [04 DOA](chapters_en/04_doa-estimation.md) · [05 Beamforming](chapters_en/05_beamforming.md) · [06 AEC](chapters_en/06_aec.md) · [07 WPE](chapters_en/07_wpe-dereverberation.md) · [08 Separation](chapters_en/08_speech-separation.md) · [09 Tracking](chapters_en/09_source-tracking.md) |
| **Real-Time Systems & Selection** | Ch 10–11 | Cascade ordering & echo loopback tap points, SRO clock drift, channel calibration & dead-mic fallback, fixed-point/MACs/battery budgets, Pareto selection & testable specs | [10 Engineering](chapters_en/10_engineering-practice.md) · [11 Selection](chapters_en/11_selection-guide.md) · [Engineering Hub](https://nanless.github.io/microphone-array-tutorial/site_en/#course-engineering) |
| **Four Frontier Chapters** | Ch 12–15 | Acoustic camera deconvolution (DAMAS/CLEAN-SC), bandwidth-constrained distributed arrays (DANSE), Ambisonics & wearable/TWS arrays, conditioned target extraction & multichannel diarization | [12 Imaging](chapters_en/12_acoustic-imaging.md) · [13 Distributed](chapters_en/13_distributed-enhancement.md) · [14 Wearable](chapters_en/14_spatial-wearable-arrays.md) · [15 Target Extraction](chapters_en/15_target-extraction-diarization.md) |
| **Reference & Advanced Toolbox** | Appendices A / B / C (Ch 16–18) | Master notation & formula lookup, literature/challenge roadmap & troubleshooting trees, Gate 3 advanced math toolbox ($\mathrm{SO}(3)$ / Khatri–Rao / convex opt / spherical harmonics) | [Appendix A: Symbols](chapters_en/16_appendix-symbols-math.md) · [Appendix B: Guide](chapters_en/17_appendix-guide.md) · [Appendix C: Advanced Math](chapters_en/18_appendix-advanced-math.md) |

- **Beginners**: Start with the [15-Minute Quick-Start](chapters_en/00a_quickstart.md) and browser lab, then follow `Ch 0 Gate 1A → Ch 1 → Gate 1B → Ch 2–3 → Gate 2 → Ch 4–5` (taking the Core Backbone track on first pass through Chapter 6).
- **Algorithm & ML Researchers**: Start from [Ch 0 §0.6 Math Lookup](chapters_en/00_math-foundations.md#06-book-wide-mathematical-lookup-index-and-foundation-exercises) and Chapter 2 notation, jump into Chapters 4–9 and 12–15, and pull [Appendix C](chapters_en/18_appendix-advanced-math.md) plus [Appendix B's Challenge Roadmap](chapters_en/17_appendix-guide.md#172-field-map-textbooks-conferences-journals-and-challenges) on demand.
- **Embedded & Audio Systems Engineers**: Jump straight to [Chapter 10 Engineering](chapters_en/10_engineering-practice.md), [Chapter 11 Selection Guide](chapters_en/11_selection-guide.md), [Appendix B Troubleshooting Tree](chapters_en/17_appendix-guide.md#174-common-pitfalls-and-debugging-guide), and the [Industrial Deployment Manual](codes/chapters/ch00/research_en/03_industrial_deployment.md).

---

## Repository Map & Dual License

- **Runnable code & 283-WAV inventory by chapter**: [`codes/chapters/README_EN.md`](codes/chapters/README_EN.md)
- **Algorithm coverage matrix (equations ↔ code ↔ tests ↔ upstream)**: [`codes/chapters/ch00/COVERAGE_EN.md`](codes/chapters/ch00/COVERAGE_EN.md)
- **Upstream source & industrial deployment manuals (6 guides)**: [`codes/chapters/ch00/research_en/README.md`](codes/chapters/ch00/research_en/README.md)
- **Upstream lockfile & offline acquisition guide**: [`codes/chapters/ch00/upstream/README_EN.md`](codes/chapters/ch00/upstream/README_EN.md)
- **126-figure generation, static websites & tagged A4 PDF builds**: [`scripts/README_EN.md`](scripts/README_EN.md)
- **Third-party attributions & dataset terms**: [`codes/chapters/ch00/THIRD_PARTY_EN.md`](codes/chapters/ch00/THIRD_PARTY_EN.md)
- **Collaboration guide & Chinese edition**: [`AGENTS_EN.md`](AGENTS_EN.md) · [`README.md`](README.md) · [`chapters/`](chapters/00_overview.md) · [`dist/microphone-array-tutorial.pdf`](dist/microphone-array-tutorial.pdf)

Original software and scripts in this repository are licensed under the [MIT License](LICENSE); original textbook prose, research manuals, and pedagogical figures are licensed under [CC BY-NC-SA 4.0](LICENSE-DOCS). Third-party code adaptations and public acoustic datasets retain their respective original licenses.
