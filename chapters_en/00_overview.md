# Microphone Array Signal Processing Tutorial · Overview & Navigation

🌐 [简体中文](../chapters/00_overview.md) ｜ **English**

Welcome to this tutorial. This book guides you from the ground up—starting from how sound waves reach multiple microphones—through localization, beamforming, echo cancellation, dereverberation, speech separation, and source tracking, all the way to real-time hardware budgets for clocks, latency, and power. Whether you are a newcomer, an audio front-end engineer, or a researcher building reproducible baselines, you will find clear derivations, runnable pure-NumPy code, and listening comparisons here.

**Quick-Start Entry Points**:

- **Systematic study from scratch**: Listen to the [everyday scenario and demos](#demo-listening) below, spend 15 minutes in the [Quick-Start (`00a`)](00a_quickstart.md) browser lab and two-mic starter script, review real vectors, decibels, and variance in [Chapter 0 Gate 1A (§0.1)](00_math-foundations.md#sec-0-1), and step straight into [Chapter 1](01_problem-definition.md).
- **Direct lookup by algorithmic task**: Jump to [Chapter 4: Localization](04_doa-estimation.md), [Chapter 5: Beamforming](05_beamforming.md), [Chapter 6: Acoustic Echo Cancellation](06_aec.md), [Chapter 7: Dereverberation](07_wpe-dereverberation.md), [Chapter 8: Speech Separation](08_speech-separation.md), or [Chapter 9: Source Tracking](09_source-tracking.md).
- **Hardware deployment & troubleshooting**: Go straight to [Chapter 10: Engineering Practice](10_engineering-practice.md), [Chapter 11: Selection Guide](11_selection-guide.md), and the [Appendix B Troubleshooting Table](17_appendix-guide.md#sec-17-4); every chapter header provides quick navigation links.

**Math Prerequisites Reassurance**: This tutorial assumes only standard undergraduate calculus, real linear algebra, and elementary probability—no prior background in complex analysis, $z$-transforms, complex matrix calculus, or statistical filtering is required. All core prerequisites (**Gates 1A → 1B → 2**) flow linearly inside [Chapter 0](00_math-foundations.md) with zero forward jumps, while specialized **Gate 3** tools live in [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md) for on-demand lookup.

---

## 1. What Kind of Tutorial This Is

The main storyline begins with an everyday living-room scene: you speak to a smart speaker from 3 meters away while an air conditioner hums, walls reflect your voice, a television plays nearby, and the speaker plays music. How does a synchronized microphone array extract clear speech—and follow moving or overlapping talkers? The table below separates these six core front-end tasks by responsibility and delivered output:

| Task | What It Solves in the Scene | Output and Required Information |
|---|---|---|
| Sound Source Localization (DOA) | Estimates which direction the speech arrives from | Bearing angle or coordinates; does not output enhanced audio |
| Beamforming | Steers sensitivity toward the target and suppresses off-axis interference | Single-channel or binaural audio; requires target bearing or spatial statistics |
| Acoustic Echo Cancellation (AEC) | Subtracts the device's own loudspeaker playback from the mics | Residual audio; requires a synchronized playback reference signal |
| Dereverberation (WPE) | Attenuates late room reverberation tails caused by wall reflections | Tail-reduced audio; must also check target speech fidelity |
| Speech Separation | Splits overlapping talkers into separate audio streams | Multiple tracks or a target track; requires cross-chunk slot alignment |
| Source Tracking | Connects noisy, intermittent bearing detections into smooth trajectories | Continuous angle and angular-velocity state with clear timestamps |

Notice the third column: localization and tracking deliver angles and trajectory states, whereas beamforming, AEC, WPE, and separation deliver audio waveforms. Real products rarely need all six stages at once; module activation rules and cascade ordering are consolidated in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1).

<a id="demo-listening"></a>

Before opening any equations, listen to what multichannel processing achieves. The homepage embeds a 15-mic real-room listening comparison (see the [LOCATA 15-mic level plot](../assets/readme/cases/locata/levels-en.svg) and [dataset notice](../assets/readme/cases/locata/NOTICE.txt)), plus a zero-install [four-mic interactive browser lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en). Figure 29 below illustrates three signature behaviors using controlled 16 kHz synthetic audio (on narrow screens, [open Figure 29 full resolution](../figures_en/fig29_audio_examples.png)):

![Figure 29 Waveforms and block RMS envelopes of representative synthetic audio examples](../figures_en/fig29_audio_examples.png)

When reading Figure 29, note the axis switch between panel `(a)` and panels `(b)`–`(c)`: panel `(a)` zooms into an $8\ \mathrm{ms}$ window showing instantaneous waveforms so you can inspect alignment accuracy cycle by cycle, whereas panels `(b)` and `(c)` span $2\ \mathrm{s}$ using $20\ \mathrm{ms}$ block root-mean-square (RMS) envelopes to make convergence and tail decay easy to read at a glance.

- **(a) Two-mic delay alignment and averaging**: After compensating the 3-sample arrival offset and averaging equally, the dashed orange curve closely tracks the green clean reference while visibly shrinking the random noise spikes seen on the single-mic blue curve. Listen: [delayed reference](../codes/chapters/ch01/audio/spatial_reference.wav) | [single-mic input](../codes/chapters/ch01/audio/spatial_mic1.wav) | [aligned average output](../codes/chapters/ch01/audio/spatial_aligned.wav).
- **(b) AEC convergence and double-talk weight freeze**: During the first $1.2\ \mathrm{s}$ of far-end single talk, the filter rapidly drives residual echo near zero; once the shaded $1.2$–$1.8\ \mathrm{s}$ double-talk window begins, freezing adaptation keeps the orange residual aligned with the green near-end reference instead of canceling the near-end talker. Listen: [clean near-end reference](../codes/chapters/ch06/audio/aec_near.wav) | [microphone mixture](../codes/chapters/ch06/audio/aec_microphone.wav) | [double-talk frozen residual](../codes/chapters/ch06/audio/aec_frozen.wav).
- **(c) Gated GSC adaptive beamforming**: During the shaded $0$–$0.5\ \mathrm{s}$ interference-only learning interval, the adaptive canceller rapidly drives off-axis interference near zero; once the target arrives over $0.6$–$2.0\ \mathrm{s}$, freezing adaptation keeps the dashed orange output closely aligned with the green target reference (derived in [Chapter 5 §5.6](05_beamforming.md#sec-5-6)). Listen: [target reference](../codes/chapters/ch05/audio/gsc_reference.wav) | [array input with interference](../codes/chapters/ch05/audio/gsc_array.wav) | [gated GSC output](../codes/chapters/ch05/audio/gsc_gate_frozen.wav).

> **Scope & Reproduction Note**: The audio clips in Figure 29 are synthesized from deterministic models with a shared export gain so amplitude changes remain directly comparable; for real-room acoustics, listen to the homepage [LOCATA 15-mic room demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-real-audio-title) and the DEMAND 16-mic outdoor river excerpt in Section 8. Full parameters for every audio set appear in the [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

---

## 2. All 21 Documents at a Glance

The tutorial comprises **21 documents** (Overview, Quick-Start, Chapters 0–15, and Appendices A–C), **360 runnable pure-NumPy exercises**, **283 companion audio clips**, **126 numbered figures** (plus 1 room-simulation figure in Appendix B), and **7 [Source Research Manuals](../codes/chapters/ch00/research_en/README.md)** (including the new [Numerical Verification Traps and Frontier Topics Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md)). The table below summarizes all 21 documents and suggested study units:

| No. | File | Figures | Difficulty | Suggested Study Units |
|---|---|---|---|---|
| Overview | `00_overview.md` (this page) | Fig. 29 (1) | Introductory | Everyday hook, listening demos, and reading routes |
| Quick-Start | `00a_quickstart.md` | 0 | Introductory | Zero-install browser lab, short 2-mic GCC-PHAT & DSB starter, 3 study tracks & cheat sheet |
| Chapter 0 | `00_math-foundations.md` | Figs. 84–88, 116, 118, 120, 123 (9 total) | Introductory–Intermediate | Strictly linear (zero jumps): Gates 1A → 1B → 2, 16 runnable exercises & §0.6 lookup index |
| Chapter 1 | `01_problem-definition.md` | Figs. 1, 90–91 (3 total) | Introductory | Far-field tasks, dB & SNR, 4-mic gain, binaural cues |
| Chapter 2 | `02_basics-signal-model.md` | Figs. 2–7, 45, 92 (8 total) | Intermediate | Delays & manifolds; room reverb & STFT; covariance & beam metrics |
| Chapter 3 | `03_array-geometry.md` | Figs. 8–10, 46–47, 93 (6 total) | Intermediate | Six geometry families; spatial aliasing; sparse coarrays & calibration |
| Chapter 4 | `04_doa-estimation.md` | Figs. 11–14, 28, 48–49, 94–95 (9 total) | Advanced | TDOA & spatial scanning; near-field DOA; subspaces, wideband focusing & bounds |
| Chapter 5 | `05_beamforming.md` | Figs. 15–17, 50–51, 68, 96–97 (8 total) | Advanced | Delay-and-sum & superdirective; MVDR & robustness; LCMV, spherical harmonics & mask bridging |
| Chapter 6 | `06_aec.md` | Figs. 18–19, 25–27, 31–34, 52–53, 69, 98, 124 (14 total; cites Fig. 22) | Advanced | Dual-track layout: Core Main Track (essential) + Advanced Track (subband/APA/FDKF/stereo) |
| Chapter 7 | `07_wpe-dereverberation.md` | Figs. 20, 23, 54, 70, 99–100 (6 total) | Intermediate | Delayed linear prediction intuition; batch & online WPE; multi-mic timing bounds |
| Chapter 8 | `08_speech-separation.md` | Figs. 37–38, 55, 71, 101–103 (7 total; cites Fig. 22) | Intermediate | Permutation & blind separation; activity-guided GSS; neural masks & streaming stitching |
| Chapter 9 | `09_source-tracking.md` | Figs. 21, 39, 56, 72, 104–105, 125 (7 total; cites Fig. 22) | Intermediate | Bayesian filtering (Kalman & particle); multi-target association & track lifecycle |
| Chapter 10 | `10_engineering-practice.md` | Figs. 22, 24, 35, 40, 57–58, 73, 106–107 (9 total) | Intermediate | Master cascade; clock sync & fixed-point audio; latency, compute & evaluation |
| Chapter 11 | `11_selection-guide.md` | Figs. 41–42, 59, 74, 108 (5 total) | Introductory | Requirements, hard screening, Pareto trade-offs & testable specs |
| Chapter 12 (Special Topic I) | `12_acoustic-imaging.md` | Figs. 62–64, 75, 109–110 (6 total) | Advanced | Cross-spectral matrix, PSF, deconvolved source maps & acoustic calibration |
| Chapter 13 (Special Topic II) | `13_distributed-enhancement.md` | Figs. 65–67, 111–112 (5 total) | Advanced | Node compression broadcast, distributed updates, clock skew & packet loss |
| Chapter 14 (Special Topic III) | `14_spatial-wearable-arrays.md` | Figs. 76–79, 113–114 (6 total) | Advanced | Ambisonics, binaural matching, wind-robust own-voice fusion & hear-through latency |
| Chapter 15 (Special Topic IV) | `15_target-extraction-diarization.md` | Figs. 80–83, 115, 126 (6 total) | Advanced | Conditioned extraction, near-field distance bubbles, meeting diarization & AV alignment |
| Appendix A | `16_appendix-symbols-math.md` | Figs. 43–44, 60 (3 total) | Reference | Master notation table, bilingual glossary & numerical pitfall exercises |
| Appendix B | `17_appendix-guide.md` | Figs. 30, 36, 61 (3 total + 1 room fig) | Reference | Four-Gate study schedules, literature map, troubleshooting & capstone labs |
| Appendix C | `18_appendix-advanced-math.md` | Figs. 89, 117, 119, 121–122 (5 total) | Advanced Reference | Gate 3 toolbox (§18.1–§18.6): four frames & $\mathrm{SO}(3)$, $z$-domain polyphase, tensors, convex/MM, EM & spherical harmonics |

Longer chapters (Chapters 0, 2, 6, and 10) are best studied across multiple sessions. Chapter 0 now flows strictly linearly through Gates 1A → 1B → 2 with Gate 3 moved cleanly to Appendix C, and Chapter 6 separates its core main track from optional advanced subsections.

---

## 3. Chapter Summaries and Learning Objectives

### [00a · Quick-Start: 15-Minute Hands-On Lab and Study Roadmap](00a_quickstart.md)

Written for newcomers and engineers starting on audio front ends, this 15-minute warm-up gets you hearing and running arrays before opening heavy derivations. It pairs the zero-install 4-mic browser lab with a five-minute pure-NumPy setup, a short two-mic GCC-PHAT and delay-and-sum starter script, three tailored study tracks, and a one-page audio safety and command cheat sheet.

### [00 · Mathematical Foundations and Signal Analysis Preliminaries](00_math-foundations.md)

This chapter arranges all core prerequisite mathematics strictly linearly across **Gates 1A → 1B → 2** (§0.1–§0.5, 9 figures, zero forward jumps), progressing from real vectors, decibels, and elementary variance to complex phasors, STFT, SVD/Woodbury/GEV, Wirtinger derivatives, and Bayesian filtering. Paired with 16 runnable exercises and the [§0.6 book-wide lookup table](00_math-foundations.md#sec-0-6), it lets you read straight through without stalling on derivations later.

### [01 · Problem Definition and Binaural Inspiration](01_problem-definition.md)

Written for complete newcomers, this chapter starts from a living-room voice interaction scene, establishes power, decibels, SNR, and microphone physics first, and then walks through how four microphones reduce uncorrelated noise by 6 dB. It then connects human binaural timing, level, and outer-ear spectral cues to the physical principles of machine arrays.

### [02 · Basics: What Happens When Sound Reaches an Array](02_basics-signal-model.md)

This chapter builds the shared physical and mathematical model used throughout the book: how propagation delays turn into frequency-domain phase shifts (steering vectors), how wall reflections create room impulse responses and reverberation, and how short-time Fourier analysis yields spatial covariance matrices and beampattern metrics. After reading it, you can write down array signal models from geometry and read standard beampattern plots accurately.

### [03 · Array Geometry](03_array-geometry.md)

This chapter answers *how microphones are arranged and what physical ceilings each layout imposes*. Comparing linear, circular, planar, spherical, and sparse coarrays, it explains aperture-to-wavelength resolution, front–back mirror ambiguities, spatial aliasing grating lobes, and array calibration—equipping you to select geometries matched to industrial form factors.

### [04 · Sound Source Localization (DOA Estimation)](04_doa-estimation.md)

This chapter explains how synchronized multichannel audio reveals source direction and near-field position, progressing through cross-correlation time-delay estimation, spatial grid scanning, high-resolution subspace methods, wideband focusing, and data-driven localization alongside theoretical accuracy bounds. After reading it, you can match localization methods to room reverberation, source count, and compute budgets.

### [05 · Beamforming](05_beamforming.md)

This chapter shows how linear multichannel weighting preserves target speech while suppressing ambient noise and off-axis interferers. It covers delay-and-sum, compact superdirective and differential arrays, adaptive null steering (MVDR and multi-constraint LCMV), diagonal-loading robustness, spherical-harmonic processing, and neural mask-guided beamforming—enabling you to derive core weights and balance noise reduction against self-noise boost.

### [06 · Acoustic Echo Cancellation (AEC)](06_aec.md)

This chapter tackles full-duplex echo cancellation when a device plays music while listening, organized into a **Core Main Track** and an **Advanced Track**. The main track covers playback reference taps, partitioned frequency-domain adaptive filtering, double-talk freezing, nonlinearity limits, and array cascade ordering; the advanced track adds subband, affine-projection, and frequency-domain Kalman filters. You will learn to plan reference paths, diagnose divergence, and write complete AEC acceptance criteria.

### [07 · WPE Dereverberation](07_wpe-dereverberation.md)

This chapter addresses blind dereverberation without any clean reference using Weighted Prediction Error (WPE). By skipping a short guard delay of recent frames and predicting late reverberation solely from older history, WPE attenuates room tails while protecting direct speech and early reflections. You will master batch and online recursive updates, multi-mic guard windows, and tuning limits for periodic harmonic voices.

### [08 · Speech Separation](08_speech-separation.md)

Focusing on overlapping multi-speaker conversations, this chapter organizes separation into three families: statistical blind source separation, activity-guided source separation, and deep neural mask-based streaming separation. You will learn which priors each family assumes, why output-slot permutation ambiguity arises, and how to align slots and polarity smoothly across streaming chunks.

### [09 · Source Tracking](09_source-tracking.md)

This chapter turns noisy, intermittent frame-by-frame direction estimates into smooth trajectories when talkers walk, pause, or cross paths. Moving from the Kalman predict–gate–update loop to particle filters and multi-target track lifecycles, it shows how to extract per-frame bearings from audio and safely feed tracked angles back to adaptive beamformers.

### [10 · Engineering Implementation, Evaluation, and Industrial Practice](10_engineering-practice.md)

This chapter brings array algorithms onto real embedded hardware and live audio streams. It defines the book's authoritative front-end cascade, breaks down end-to-end latency, clock synchronization, sampling-rate drift, fixed-point headroom, dead-channel fallback, and compute/power budgets—helping you assemble rigorous engineering budget tables and consistent objective/subjective evaluation protocols.

### [11 · Summary and Selection Guide](11_selection-guide.md)

Serving as the capstone engineering decision handbook, this chapter teaches you to translate product requirements into hard latency, memory, and power cutoffs, then navigate trade-offs across fidelity, suppression, and robustness. Illustrated with smart-speaker, automotive, conference-room, and wearable cases, it prepares you to draft testable acceptance specifications.

### [12 · Special Topic I: Acoustic Imaging and Noise Source Diagnostics](12_acoustic-imaging.md)

Intended for industrial noise troubleshooting and aeroacoustic testing (recommended after Chapters 2, 3, and 5), this special topic moves from cross-spectral matrices to deconvolved spatial power maps that strip away array sidelobe artifacts, while distinguishing calibration errors and physical pressure vs. radiated sound-power units.

### [13 · Special Topic II: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md)

Targeting wireless sensor networks and multi-device conferencing under tight link bandwidth (recommended after Chapters 2, 5, and 10), this topic derives when compressed inter-node broadcasts match centralized filtering, analyzes distributed alternating updates, and handles quantization, crystal clock skew, and packet-loss fallback.

### [14 · Special Topic III: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md)

Targeting Ambisonics, smart glasses, wireless earbuds, and hearing aids (recommended after Chapters 1, 2, and 5), this topic covers first-order Ambisonic encoding and head-tracked rotation, binaural signal matching on irregular micro-arrays, wind-robust air/in-ear own-voice fusion, and sub-millisecond hear-through comb-filtering limits.

### [15 · Special Topic IV: Conditioned Target Speaker Extraction, Multichannel Diarization, and Far-Field Multimodal Front Ends](15_target-extraction-diarization.md)

Targeting personalized voice extraction and overlapping meeting transcription (recommended after Chapters 2, 5, and 8), this topic shows how voiceprint cues, near-field spherical-wave distance bubbles, speaker activity detection, and visual lip motion anchor target identity, comparing modular cascades against joint multi-talker recognition architectures.

### [16 · Appendix A: Symbols, Terminology, and Mathematics](16_appendix-symbols-math.md)

This appendix is the book's single desk reference for unified scalar, vector, matrix, frequency, and covariance notation, a themed bilingual glossary, and common numerical pitfalls with 15 verification exercises—designed for quick lookup rather than cover-to-cover reading.

### [17 · Appendix B: Learning Paths, Domain Map, Frontiers, Troubleshooting, Exercises, and Reproduction](17_appendix-guide.md)

This appendix gathers advanced study and debugging tools: staged reading schedules aligned with the Four-Gate Ladder, classic textbooks and benchmark challenges, a symptom-to-fix troubleshooting guide, a one-page core formula card, 17 cross-chapter analytical problems, 13 coding labs, and full figure reproduction instructions.

### [18 · Appendix C: Advanced Math Toolbox (Gate 3 On Demand)](18_appendix-advanced-math.md)

This appendix gathers all **Gate 3** specialized mathematics (§18.1–§18.6, 5 figures): four-frame 3D coordinates and $\mathrm{SO}(3)$/quaternions, $z$-domain polyphase filterbanks, low-rank/Schur/tensor identities, matrix Wirtinger calculus and convex/MM optimization, EM/particle filtering/Hungarian assignment, and Bessel and spherical-harmonic functions. Skip it on your first pass and consult individual sections on demand for Chapters 12–15 or optional `[★★]` subsections.

---

## 4. Recommended Reading Order

The curriculum follows a **Four-Gate Progressive Map**. After completing the [Quick-Start (`00a`)](00a_quickstart.md), you can read **Chapter 0** strictly linearly from §0.1 to §0.5 without jumping over Gate 3 walls, and open [Appendix C](18_appendix-advanced-math.md) strictly on demand:

1. **Gate 1A (Foundations) → Chapter 1**: Complete the 15-minute warm-up in [Quick-Start](00a_quickstart.md), read [Chapter 0 §0.1](00_math-foundations.md#sec-0-1) ([§0.1.1](00_math-foundations.md#sec-0-1-1)–[§0.1.2](00_math-foundations.md#sec-0-1-2) covering real vectors, bearings, decibels, and elementary variance), and move directly into [Chapter 1](01_problem-definition.md) (optionally skimming [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) for the system-level big picture).
2. **Gate 1B (Time-Frequency & Complex Vectors) → Chapters 2–3**: Read [Chapter 0 §0.2](00_math-foundations.md#sec-0-2) ([§0.2.1](00_math-foundations.md#sec-0-2-1)–[§0.2.5](00_math-foundations.md#sec-0-2-5) covering spherical approximation, complex phasors, DFT/STFT with COLA, complex inner products, and Hermitian eigendecomposition), then study the signal model in Chapter 2 and array geometry in Chapter 3.
3. **Gate 2 (Core Algorithm Foundations) → Chapters 4–11**: Work linearly through [Chapter 0 §0.3](00_math-foundations.md#sec-0-3) (projections, Cholesky pre-whitening, SVD, Woodbury, Toeplitz, and GEV), [§0.4](00_math-foundations.md#sec-0-4) (Wirtinger derivatives, MVDR/LCMV/Frost, and GN–LM), and [§0.5](00_math-foundations.md#sec-0-5) (complex Gaussians, CRLB, Wiener–Kalman filtering, and 3D diffuse $\operatorname{sinc}$), then progress through Chapters 4–9 and real-time design in Chapters 10–11.
4. **Gate 3 (On-Demand Advanced Toolbox) → Special Topics (Chapters 12–15)**: Four-frame coordinates & $\mathrm{SO}(3)$/quaternions ([§18.1](18_appendix-advanced-math.md#sec-18-1)), $z$-domain polyphase structures ([§18.2](18_appendix-advanced-math.md#sec-18-2)), low-rank/Schur/tensor identities ([§18.3](18_appendix-advanced-math.md#sec-18-3)), matrix Wirtinger & convex/MM optimization ([§18.4](18_appendix-advanced-math.md#sec-18-4)), EM/particle filtering/Hungarian assignment ([§18.5](18_appendix-advanced-math.md#sec-18-5)), and Bessel/spherical harmonics ([§18.6](18_appendix-advanced-math.md#sec-18-6)) all live in [Appendix C](18_appendix-advanced-math.md). Skip them on your first pass and look up exact entries via [Chapter 0 §0.6.1](00_math-foundations.md#sec-0-6-1) whenever branching into Chapters 12–15 or optional subsections.

---

## 5. Three Tailored Reading Routes

### Route A: Beginner Track (From Scratch to Running Demos)

1. Listen to Figure 29 and the homepage room demo, complete the 15-minute two-mic lab in [Quick-Start (`00a`)](00a_quickstart.md), and start along **Gate 1A ([§0.1](00_math-foundations.md#sec-0-1)) → Chapter 1**, working through [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02) to see how noise correlation and volume scaling affect SNR.
2. Clear **Gate 1B ([§0.2](00_math-foundations.md#sec-0-2))** and read Chapter 2 alongside the geometry tables in Chapter 3; focus on Figures 2–10 for geometric intuition on your first pass before retracing every algebraic step.
3. Clear **Gate 2 ([§0.3–§0.5](00_math-foundations.md#sec-0-3))** and read the core sections of Chapters 4–9: [§4.2–§4.3](04_doa-estimation.md#sec-4-2) with [E04-01](04_doa-estimation.md#e04-01) and [E04-07](04_doa-estimation.md#e04-07), [§5.1–§5.4](05_beamforming.md#sec-5-1) with [E05-04](05_beamforming.md#e05-04), Chapter 6's Core Main Track, and the opening two sections of Chapters 7–9.
4. Read [§10.1](10_engineering-practice.md#sec-10-1), [§10.4](10_engineering-practice.md#sec-10-4), and Chapter 11, run the three quick-start commands in Section 8, and try the starter capstone exercises in [Appendix B §17.6](17_appendix-guide.md#sec-17-6).

### Route B: Engineering Track (Building a Verifiable Front-End Architecture)

1. Use [Chapter 11 §11.1–§11.5](11_selection-guide.md#sec-11-1) to pin down acoustic scenarios, hardware limits, and acceptance specs, then pair Chapters 3 and 5 to choose array geometry and robust beamforming (checking condition numbers and loading in [Chapter 0 §0.3](00_math-foundations.md#sec-0-3)).
2. Study Chapter 6's Core Main Track (reference taps, double-talk freezing, cascade order) and all of Chapter 10 to draft latency, clock-synchronization, and calibration budget tables, pairing with the [Appendix B §17.4](17_appendix-guide.md#sec-17-4) troubleshooting guide.
3. Add domain-matched special topics with [Appendix C](18_appendix-advanced-math.md) on hand: [Chapter 12](12_acoustic-imaging.md) for acoustic cameras, [Chapter 13](13_distributed-enhancement.md) for multi-device collaboration, [Chapter 14](14_spatial-wearable-arrays.md) for glasses and earbuds, or [Chapter 15](15_target-extraction-diarization.md) for meeting transcription and target extraction.

### Route C: Research Reproduction & Public Benchmarks (Long-Term)

1. Build **Gate 2 (Chapter 0) and Gate 3 ([Appendix C](18_appendix-advanced-math.md))** depth around your focus area: geometry bounds and subspace/wideband DOA (Ch. 3–4), constrained optimization and online recursion (Ch. 5–7), or separation, tracking, diarization, and multimodal fusion (Ch. 8–9, 15).
2. Before modifying neural architectures, lock down a numerically verified analytical DSP baseline and fix dataset splits, channel configs, and official scorers per [§10.5–§10.6](10_engineering-practice.md#sec-10-5) (e.g., [CHiME-8 Task 1](https://www.chimechallenge.org/challenges/chime8/task1/), [LibriCSS](https://github.com/chenzhuo1011/libri_css), and [STARSS23](https://zenodo.org/records/7880637)).
3. Use [Appendix B §17.2–§17.3](17_appendix-guide.md#sec-17-2) for literature surveys and frontier topics, cross-checking upstream open-source implementations across all 7 [Source Research Manuals](../codes/chapters/ch00/research_en/README.md) (including the [Frontier Topics & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md)).

---

## 6. Figure Map: Overview of Numbered Figures

The book includes **126 script-generated numbered figures** (including 39 conceptual and hard-math diagrams `Figs. 88–126`; 9 core diagrams live in Chapter 0 and 5 specialized diagrams live in Appendix C), plus 1 supplementary room-simulation figure in Appendix B. The table below maps figures across all 21 documents:

| Document | Figure Numbers & Count | Visual Themes and Inspection Focus |
|---|---|---|
| Overview `00_overview.md` | Fig. 29 (1) | Three 16 kHz synthetic waveform & block-RMS demos (delay alignment, AEC double-talk freeze, gated GSC beamforming) |
| Quick-Start `00a_quickstart.md` | 0 (code & ASCII geometry) | Zero-install browser lab and short two-mic starter experiment; no numbered static figures |
| Chapter 0 `00_math-foundations.md` | Figs. 84–88, 116, 118, 120, 123 (9) | 3D spherical coords preview (Fig. 88), Euler rotating phasors (Fig. 116), phasors & STFT/COLA (Fig. 84), SVD geometry & damping (Fig. 118), projection/SVD/Woodbury (Fig. 85), Rayleigh & GEV (Fig. 86), Wirtinger/MVDR/Frost geometry (Fig. 120), Fisher curvature & Schur CRLB (Fig. 123), complex Gaussians & Kalman Joseph update (Fig. 87) |
| Chapter 1 `01_problem-definition.md` | Figs. 1, 90–91 (3) | Binaural ITD curves & Duplex Theory band diagram (Fig. 1); concept diagrams: living-room tasks (Fig. 90), cone of confusion & pinna notches (Fig. 91) |
| Chapter 2 `02_basics-signal-model.md` | Figs. 2–7, 45, 92 (8) | Path difference, near/far field, delay–phase, room reverb, STFT covariance, beampattern anatomy & per-frame convolution limit (Fig. 45); concept diagram: ISM & RIR anatomy (Fig. 92) |
| Chapter 3 `03_array-geometry.md` | Figs. 8–10, 46–47, 93 (6) | Six geometries, WNG & scaling curves, sparse coarray, near-planar sensitivity (Fig. 46) & multi-frequency disambiguation (Fig. 47); concept diagram: spatial aliasing & grating lobes (Fig. 93) |
| Chapter 4 `04_doa-estimation.md` | Figs. 11–14, 28, 48–49, 94–95 (9) | Spatial spectra, GCC-PHAT subsample & reverb stats, SRP grid, FFT equivalence & wideband focusing; concept diagrams: TDOA hyperbolas & GDOP (Fig. 94), MUSIC subspace & coherent collapse (Fig. 95) |
| Chapter 5 `05_beamforming.md` | Figs. 15–17, 50–51, 68, 96–97 (8) | WNG–DI trade-off, matched-aperture patterns, GSC, derivative mainlobes, OM-LSA & inter-bin phase; concept diagrams: MVDR whitening & loading (Fig. 96), mask-guided beamforming bridge (Fig. 97) |
| Chapter 6 `06_aec.md` | Figs. 18–19, 25–27, 31–34, 52–53, 69, 98, 124 (14; cites Fig. 22) | Linear & hybrid AEC, NLMS/APA/IPNLMS/RLS/Kalman, reference alignment, nonlinear harmonics (Fig. 31), subband coupling & PBFDAF; reference tap anatomy (Fig. 98), MSE condition-number valley & cascade/stereo non-uniqueness (Fig. 124) |
| Chapter 7 `07_wpe-dereverberation.md` | Figs. 20, 23, 54, 70, 99–100 (6) | WPE spectrograms, prediction frames, regularized MINT (Fig. 54) & multi-mic guard windows (Fig. 70); concept diagrams: batch IRLS WPE loop (Fig. 99), online causal RLS-WPE (Fig. 100) |
| Chapter 8 `08_speech-separation.md` | Figs. 37–38, 55, 71, 101–103 (7; cites Fig. 22) | GSS dataflow, mask representation bounds (Fig. 55), CSS overlap stitching (Fig. 38) & polarity/gain alignment (Fig. 71); concept diagrams: permutation & PIT (Fig. 101), BSS taxonomy (Fig. 102), CSS sliding windows (Fig. 103) |
| Chapter 9 `09_source-tracking.md` | Figs. 21, 39, 56, 72, 104–105, 125 (7; cites Fig. 22) | Particle filter & PHD, moving-source stereo tracking, bearings-only observability, lifecycle & dual clocks; KF vs. PF (Fig. 104), multi-target association (Fig. 105), EKF/UKF & IMM mixing (Fig. 125) |
| Chapter 10 `10_engineering-practice.md` | Figs. 22, 24, 35, 40, 57–58, 73, 106–107 (9) | Master cascade diagram (Fig. 22), parallel latency Gantt (Fig. 24), clock skew, block AGC, noise mismatch & dead-mic fallback; concept diagrams: lock-free DMA pipeline (Fig. 106), clock topology & fixed-point range (Fig. 107) |
| Chapter 11 `11_selection-guide.md` | Figs. 41–42, 59, 74, 108 (5) | Pareto & Chebyshev frontiers, FIR order trade-off (Fig. 42), cross-scenario scoring (Fig. 59) & evidence checks (Fig. 74); concept diagram: architecture decision tree (Fig. 108) |
| Chapter 12 `12_acoustic-imaging.md` | Figs. 62–64, 75, 109–110 (6) | PSF dirty maps, deconvolution checks, metrological calibration & full-CSM objective contours (Fig. 75); concept diagrams: acoustic camera pipeline (Fig. 109), DAMAS vs. CLEAN-SC (Fig. 110) |
| Chapter 13 `13_distributed-enhancement.md` | Figs. 65–67, 111–112 (5) | Node compression comparisons, distributed update trajectories, clock skew & packet loss; concept diagrams: WASN & DANSE topology (Fig. 111), three-clock timeline & fallback (Fig. 112) |
| Chapter 14 `14_spatial-wearable-arrays.md` | Figs. 76–79, 113–114 (6) | FOA intensity & diffuseness, BSM-LS vs. MagLS, wind-robust own-voice fusion, hear-through comb notches; concept diagrams: wearable acoustic anatomy (Fig. 113), dual-path leakage model (Fig. 114) |
| Chapter 15 `15_target-extraction-diarization.md` | Figs. 80–83, 115, 126 (6) | Conditioned modulation & silence protection, near-field distance bubbles, TS-VAD/GSS loop & AV alignment; multi-talker architecture comparison (Fig. 115), near-field curvature & distance-bubble geometry (Fig. 126) |
| Appendix A `16_appendix-symbols-math.md` | Figs. 43–44, 60 (3) | 8-point DFT frequency bins, zero-padded linear vs. circular block convolution, inverse-variance BLUE weighting |
| Appendix B `17_appendix-guide.md` | Figs. 30, 36, 61 (+ 1 room fig) | Failure counterexamples (Fig. 30), linear fractional-delay roll-off (Fig. 36), equal-DRR comb spectra (Fig. 61) & six-position room localization plot |
| Appendix C `18_appendix-advanced-math.md` | Figs. 89, 117, 119, 121–122 (5) | $\mathrm{SO}(3)$ gimbal lock & quaternion SLERP (Fig. 119), $z$-plane poles/zeros & Noble identities (Fig. 117), NNLS KKT & MagLS/shrinkage (Fig. 121), MM/IRLS vs. EM ELBO duality (Fig. 122), spherical harmonics & rigid-sphere no-nulls (Fig. 89) |

Reading tip: on geometric diagrams, verify coordinate axes and sign conventions first; on simulation curves, inspect axis units, knee points, and caption parameters; on block diagrams, trace every input, reference tap, and feedback arrow to its origin.

---

## 7. Ten Cross-Chapter Threads

Keep these ten threads in mind to connect concepts across chapters into one cohesive picture:

1. **Localization–Tracking–Beamforming Loop**: Chapter 4 estimates frame bearings, Chapter 9 rejects outliers and smooths motion, and Chapter 5 steers the beamformer—closed-loop interface in [§9.4](09_source-tracking.md#sec-9-4) and Figure 22.
2. **Module Cascade & Reference Taps**: Ordering across AEC, WPE, beamforming, and separation—plus exact reference tap points—is standardized in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1) and Figure 22.
3. **Steering Vectors Everywhere**: Defined from propagation delays in Chapter 2, steering vectors anchor DOA scanning (Ch. 4), constrained beamforming (Ch. 5), guided separation (Ch. 8), and acoustic imaging (Ch. 12).
4. **Spatial Covariance & Diagonal Loading**: Introduced in Chapter 2 and inverted repeatedly across Chapters 4–8; positive diagonal loading stabilizes ill-conditioned inverses but cannot create directional observability missing from geometry ([Appendix A E16-03](16_appendix-symbols-math.md#e16-03)).
5. **The WNG–DI Trade-Off**: Defined in Chapters 1–2, derived quantitatively in Chapter 5, translated into hardware budgets in Chapter 11, and extended to wearable wind noise and near-field distance bubbles in Chapters 14–15.
6. **Multi-Stage Defense Against Reverberation**: Chapter 2 models the RIR, Chapter 4 diagnoses multipath peak broadening, Chapter 5 bounds diffuse suppression, Chapter 6 covers long echo tails, and Chapter 7 strips late tails via WPE.
7. **Time-Frequency Masks as the Statistical Bridge**: Building on speech sparsity in Chapter 2, Chapters 5, 8, and 15 use neural or clustering soft masks to estimate target and noise covariances for statistical beamforming.
8. **Waveform Subtraction vs. Spectral Scaling**: Chapter 6 subtracts complex echo waveforms using a known playback reference, Chapter 5 post-filters scale magnitudes via real gains from power statistics, and Chapter 8 complex masks adjust both magnitude and phase.
9. **Geometry Sets Algorithmic Ceilings**: Mirror ambiguities, aperture resolution, and spatial-aliasing cutoffs from Chapter 3 directly bound localization (Ch. 4), 3D tracking (Ch. 9), and enclosure design (Ch. 10).
10. **Synchronization & Calibration Both Ways**: Chapter 10 designs clock trees and factory calibration forward, while [Appendix B §17.4](17_appendix-guide.md#sec-17-4) works backward from symptoms to diagnose drift and mismatch.

---

## 8. Hands-On Reproduction

Every chapter includes pure-NumPy educational code and checkable numerical baselines. Newcomers can start with the short two-mic script in [Quick-Start (`00a`)](00a_quickstart.md); from the repository root, three commands set up the environment, verify Chapter 0 math exercises, and run core spatial baselines (on Windows, replace `.venv/bin/python` with `.venv\Scripts\python`):

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m codes.chapters.ch00.chapter00_exercises
.venv/bin/python codes/chapters/ch00/cross_chapter/ch02_05_baselines.py
```

Next, you can run `ch06_09_baselines.py`, `ch10_engineering_baselines.py`, or follow the [Chapter 9 §9.4 two-microphone front-end experiment](09_source-tracking.md#sec-9-4) comparing AEC, WPE, separation, and tracking on one recording. All 360 exercises (`E00-01`–`E17-13`), unit-test commands, and module maps appear in the [Code Directory Guide](../codes/chapters/README_EN.md), and full reproduction steps for all 126 figures appear in [Appendix B §17.7](17_appendix-guide.md#sec-17-7).

<a id="audio-assets"></a>

### Companion Audio & Listening Index

The table below summarizes all audio resources in the repository. Please lower playback volume before listening; full details and read-only verification commands for all 32 manifests appear in the [Code Directory Guide](../codes/chapters/README_EN.md) and [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md):

| Listening Resource | Scope | Content and Entry Links |
|---|---|---|
| Homepage Real Room & Browser Lab | 15-mic room clip + browser lab | Real-room two-talker delay-and-sum vs. MVDR comparison (see [LOCATA level plot](../assets/readme/cases/locata/levels-en.svg)) plus zero-install [4-mic interactive lab](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) |
| [Main Synthetic Manifest](../codes/chapters/ch00/audio/MANIFEST.json) | 27 groups, 109 WAVs | Covers Figure 29 alignment, AEC double-talk freeze, gated GSC, WPE, polarity inversion, and clock drift |
| Per-Chapter Specialized Synthetic Suites | 30 suites, 170 WAVs | Organized per chapter across binaural cues, sweeps, aliasing, derivative beams, APA, GSS, dead-mic fallback, and Special Topics I–IV |
| [DEMAND Real Outdoor Recording](../codes/chapters/ch02/real_audio/MANIFEST.json) | 4 WAVs | 10-second 16-channel synchronized river excerpt from [DEMAND v1.0](https://zenodo.org/records/1227121) plus 1-mic, 2-mic, and 16-mic average comparisons |

For upstream open-source implementations, pinned version lockfiles, and license boundaries, see the [Algorithm Coverage Matrix](../codes/chapters/ch00/COVERAGE_EN.md), [Third-Party Attributions](../codes/chapters/ch00/THIRD_PARTY_EN.md), and all 7 [Source Research Manuals](../codes/chapters/ch00/research_en/README.md) (including [Guide 06](../codes/chapters/ch00/research_en/06_frontier_and_verification.md) covering Chapter 0 numerical verification traps and Special Topics Ch. 12–15 upstream contracts).

---

## 9. Frequently Asked Questions

**What if images fail to display?**

Keep the repository directory tree intact and open Markdown files inside the workspace; figures use relative paths, so copying a standalone `.md` file elsewhere breaks image links.

**Where is the easiest place to start?**

If you are new to the field, listen to Figure 29 and the homepage room demo first, spend 15 minutes in [Quick-Start (`00a`)](00a_quickstart.md), and follow **Gate 1A (§0.1) → Chapter 1** in Section 4—skipping [Appendix C](18_appendix-advanced-math.md) on your first pass.

**What if a derivation feels hard to follow?**

Use [Chapter 0 §0.6.1](00_math-foundations.md#sec-0-6-1) to jump straight to the prerequisite derivation (core tools in §0.1–§0.5, specialized tools in [Appendix C](18_appendix-advanced-math.md)) and check notation in [Appendix A](16_appendix-symbols-math.md). Look at the companion figure for geometric intuition first, then verify the small hand-worked example line by line.

**How do I start running experiments right away?**

Start with the short two-mic starter in [Quick-Start (`00a`)](00a_quickstart.md) or run the three quick-start commands in Section 8 to confirm your local environment, then work through the exercises at the end of any chapter of interest; full figure and room-simulation reproduction details live in [Appendix B §17.7](17_appendix-guide.md#sec-17-7).

**Can raw metrics from different experiments be compared directly?**

Not when array aperture, sensor count, room reverberation, input SNR, or metric definitions differ. Compare algorithms head-to-head only on the exact same dataset split, multichannel input, preprocessing, and scoring script.

---

## Appendix: Next-Steps Checklist

- [ ] Listen to the homepage room demo and Figure 29, complete the 15-minute lab in [Quick-Start (`00a`)](00a_quickstart.md), and choose a reading route in Section 5.
- [ ] Complete Chapter 0 Gate 1A ([§0.1](00_math-foundations.md#sec-0-1)) and Chapter 1, working through [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02).
- [ ] Clear Gate 1B ([§0.2](00_math-foundations.md#sec-0-2)) and read Chapters 2–3, practicing beampattern and spatial-aliasing readout on Figures 7 and 93.
- [ ] Finish Gate 2 ([§0.3–§0.5](00_math-foundations.md#sec-0-3)) linearly and progress unit by unit through Chapters 4–9, verifying each small hand example before running the Python script.
- [ ] Run the three quick-start commands in Section 8 and browse all 126 numbered figures in `figures_en/` via Section 6.
- [ ] Finish Chapters 10–11 with the [Appendix B §17.4](17_appendix-guide.md#sec-17-4) troubleshooting table, and draft a latency and calibration budget sheet for your target device.
- [ ] Explore Special Topics I–IV (Chapters 12–15) alongside [Appendix C](18_appendix-advanced-math.md) as needed, or tackle the cross-chapter capstones in [Appendix B §17.6](17_appendix-guide.md#sec-17-6).

---

> 📄 Page Info: 1 figure (Fig. 29) | Next: [Quick-Start: 15-Minute Hands-On Lab](00a_quickstart.md) | [Chapter 0: Mathematical Foundations](00_math-foundations.md) | [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)
