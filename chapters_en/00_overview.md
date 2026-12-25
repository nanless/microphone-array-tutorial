# Microphone Array Signal Processing Tutorial · Overview & Navigation

🌐 [简体中文](../chapters/00_overview.md) ｜ **English**

When two microphones pick up the same sound, which one hears it first? Measuring that arrival-time difference lets you estimate direction and align both waveforms before summing to lower noise. From that intuition, the book builds toward overlapping talkers, loudspeaker echo, room reverberation, and real-time clock, latency, and power bounds.

- **First-time reader**: Try the four-mic browser lab [online](https://nanless.github.io/microphone-array-tutorial/assets/readme/lab/array-lab.html?lang=en) or [locally](../assets/readme/lab/array-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally), complete the 15-minute [two-mic Quick-Start](00a_quickstart.md), then clear [Gate 1A](00_math-foundations.md#sec-0-1) into [Chapter 1](01_problem-definition.md).
- **Looking up an algorithm**: Use the task table below to jump to [localization](04_doa-estimation.md), [beamforming](05_beamforming.md), [echo cancellation](06_aec.md), [dereverberation](07_wpe-dereverberation.md), [separation](08_speech-separation.md), or [tracking](09_source-tracking.md).
- **Deployment and troubleshooting**: Go straight to the [Chapter 10 signal chain](10_engineering-practice.md#sec-10-1), [Chapter 11 selection specs](11_selection-guide.md), and the [Appendix B troubleshooting table](17_appendix-guide.md#sec-17-4).

---

## 1. What Kind of Tutorial This Is

The core storyline starts in a familiar living room: you speak to a smart speaker from 3 meters away amid air-conditioner hum, wall reflections, television sound, and the speaker's own music. The table below divides the six front-end tasks by job and delivered output:

| Task | Practical Problem Solved | Output and Required Information |
|---|---|---|
| Sound Source Localization (DOA) | Estimates which direction the speech arrives from | Bearing angle or coordinates (no audio output) |
| Beamforming | Focuses pickup on the target while suppressing off-axis interference | Mono or binaural enhanced audio (needs bearing or spatial statistics) |
| Acoustic Echo Cancellation (AEC) | Subtracts the device's own playback from the microphones | Residual audio (requires a synchronized playback reference) |
| Dereverberation (WPE, Weighted Prediction Error) | Attenuates late reverberation tails from repeated wall reflections | Tail-reduced audio (must also verify target speech fidelity) |
| Speech Separation | Unmixes simultaneous talkers into separate audio streams | Multiple tracks or target track (requires cross-chunk output-slot alignment so a talker does not swap channels mid-utterance) |
| Source Tracking | Links noisy, intermittent detections into smooth motion trajectories | Continuous angle and angular-velocity state with timestamps |

Notice column three: localization and tracking output angles and trajectory states, whereas beamforming, AEC, WPE, and separation output audio waveforms. Products enable only the stages they need; cascade ordering and reference taps are standardized in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1).

<a id="demo-listening"></a>

Before diving into equations, listen to what multichannel processing achieves. The homepage embeds a 15-mic real-room comparison (see the [LOCATA level plot](../assets/readme/cases/locata/levels-en.svg) and [dataset notice](../assets/readme/cases/locata/NOTICE.txt)) alongside zero-install browser labs. Figure 29 below illustrates three core behaviors on controlled 16 kHz clips (on narrow screens, [open Figure 29 full resolution](../figures_en/fig29_audio_examples.png)):

![Figure 29 Waveforms and block RMS envelopes of representative synthetic audio examples](../figures_en/fig29_audio_examples.png)

Start with one three-color rule for Figure 29: the **solid blue line** is the raw input before processing, the **dotted green line** is the ideal target, and the **dashed orange line** is the algorithm output—simply check whether the orange curve locks back onto the green target. Also note the axis scale: panel `(a)` zooms into an $8\ \mathrm{ms}$ instantaneous waveform to inspect alignment peak by peak, whereas panels `(b)` and `(c)` span $2\ \mathrm{s}$ as $20\ \mathrm{ms}$ loudness envelopes (block RMS) so convergence and protection stand out immediately.

- **(a) Two-mic alignment and averaging (delay compensation)**: Before processing, random noise spikes roughen the single-mic blue waveform; the array compensates the 3-sample arrival offset and averages both channels. After processing, the dashed orange curve closely hugs the green target with visibly narrower noise spikes. Listen: [delayed reference](../codes/chapters/ch01/audio/spatial_reference.wav) | [single-mic input](../codes/chapters/ch01/audio/spatial_mic1.wav) | [aligned average output](../codes/chapters/ch01/audio/spatial_aligned.wav).
- **(b) Echo cancellation and double-talk protection (AEC weight freeze)**: Before double talk ($0$–$1.2\ \mathrm{s}$), only far-end playback is present and the filter drives blue echo energy near zero; once the near-end speaker enters during the shaded $1.2$–$1.8\ \mathrm{s}$ window, adaptation freezes. After processing, the orange residual stays right on the green near-end target without canceling near-end speech. Listen: [clean near-end reference](../codes/chapters/ch06/audio/aec_near.wav) | [microphone mixture](../codes/chapters/ch06/audio/aec_microphone.wav) | [double-talk frozen residual](../codes/chapters/ch06/audio/aec_frozen.wav).
- **(c) Adaptive directional pickup (gated Generalized Sidelobe Canceller, GSC)**: This structure first blocks target speech from an auxiliary branch so an adaptive filter can focus on canceling off-axis interference. Before the target speaks ($0$–$0.5\ \mathrm{s}$ shaded zone), only off-axis interference is active and the adaptive branch rapidly cancels it; once target speech starts over $0.6$–$2.0\ \mathrm{s}$, updates freeze to avoid self-cancellation. After processing, the dashed orange output tracks the green target with low distortion (derived in [Chapter 5 §5.6](05_beamforming.md#sec-5-6)). Listen: [target reference](../codes/chapters/ch05/audio/gsc_reference.wav) | [array input with interference](../codes/chapters/ch05/audio/gsc_array.wav) | [gated GSC output](../codes/chapters/ch05/audio/gsc_gate_frozen.wav).

> **Scope & Reproduction Note**: Figure 29 clips come from deterministic models with a shared export gain so each mechanism is isolated cleanly; for real-room acoustics, listen to the homepage [LOCATA 15-mic demo](https://nanless.github.io/microphone-array-tutorial/site_en/#course-real-audio-title) and the DEMAND 16-mic outdoor excerpt in Section 8. Full parameters live in the [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

**Three Steps to Read Waveforms, Spectrograms, and Beampatterns** (beginner quick guide):

1. **Time-domain waveforms** (like panel `(a)` above): Horizontal axis is time; vertical axis is instantaneous pressure. Taller swings mean louder sound, fuzzy edges mean high-frequency noise, and horizontal shifts between peaks show arrival-time differences.
2. **Time–frequency spectrograms** (Chapters 2, 7, and 8): Horizontal axis is time, vertical axis is frequency (low pitch at bottom, high pitch at top), and color brightness shows energy. Clear speech forms crisp horizontal harmonic stripes (parallel bright bands at the fundamental pitch and its integer multiples); smeared tails after syllables reveal reverberation, while an even floor indicates broadband noise.
3. **Beampatterns** (Chapters 2, 3, and 5): Angle runs around the circle or across the horizontal axis, and gain in dB runs radially or vertically. The main peak aimed at the target is the mainlobe (usually `0 dB`), deep narrow dips are spatial nulls carved against interferers, and extra full-height peaks elsewhere are spatial-aliasing grating lobes (directional ghost peaks appearing when mic spacing exceeds half a wavelength so another angle produces the same phase offset).

---

## 2. All 21 Documents at a Glance

The tutorial includes **21 documents** (Overview, Quick-Start, Chapters 0–15, and Appendices A–C), **360 runnable pure-NumPy exercises**, **283 teaching synthetic and DEMAND ambient clips** (279 synthetic + 4 DEMAND), supplemented by 4 LOCATA real-room recordings and 53 real-speech clinic WAVs across 12 groups (**340 WAV clips total**), **180 numbered figures** (including 39 conceptual diagrams `Figs. 88–126` and 54 pedagogical intuition figures `Figs. 127–180`, plus 1 room-simulation figure in Appendix B), and **7 [source research pages](../codes/chapters/ch00/research_en/README.md)**.

All chapters follow a unified three-tier reading system: **unmarked sections** form the essential core backbone for a first pass; **`[★★ Advanced]`** marks deeper variants you can skip initially; **`[★★★ Specialized]`** marks derivations drawing on [Appendix C](18_appendix-advanced-math.md). The table below lists all 21 documents with calibrated difficulty levels:

| No. | File | Figures | Difficulty | Suggested Study Units |
|---|---|---|---|---|
| Overview | `00_overview.md` (this page) | Fig. 29 (1) | Introductory | Task roles, Fig. 29 demo, plot reading guide & routes |
| Quick-Start | `00a_quickstart.md` | Figs. 127–128 (2 total) | Introductory | Four-mic browser lab, two-mic starter script & setup fixes |
| Chapter 0 | `00_math-foundations.md` | Figs. 84–88, 116, 118, 120, 123, 129–133 (14 total) | Introductory–Intermediate | Five interleaved math stations (Gates 1A/1B/2A/2B/2C) & §0.6 index |
| Chapter 1 | `01_problem-definition.md` | Figs. 1, 90–91, 134–135 (5 total) | Introductory | Far-field tasks, dB & SNR, 4-mic 6 dB gain & binaural cues |
| Chapter 2 | `02_basics-signal-model.md` | Figs. 2–7, 45, 92, 136–137 (10 total) | Intermediate | Delays & steering vectors; room reverb & STFT; covariance & patterns |
| Chapter 3 | `03_array-geometry.md` | Figs. 8–10, 46–47, 93, 138–140 (9 total) | Intermediate | Six geometry families; grating lobes; sparse coarrays & calibration |
| Chapter 4 | `04_doa-estimation.md` | Figs. 11–14, 28, 48–49, 94–95, 141–144 (13 total) | Advanced | TDOA & spatial scanning; near-field DOA; subspaces & resolution bounds |
| Chapter 5 | `05_beamforming.md` | Figs. 15–17, 50–51, 68, 96–97, 145–146 (10 total) | Advanced | DSB & superdirective; MVDR/LCMV & diagonal loading; spherical & mask beams |
| Chapter 6 | `06_aec.md` | Figs. 18–19, 25–27, 31–34, 52–53, 69, 98, 124, 147–148 (16 total; cites Fig. 22) | Advanced | Core Main Track (essential) + `[★★ Advanced]` (subband/APA/FDKF/stereo) |
| Chapter 7 | `07_wpe-dereverberation.md` | Figs. 20, 23, 54, 70, 99–100, 149–150 (8 total; cites Fig. 22) | Intermediate | Delayed linear prediction intuition; batch & online WPE; guard bounds |
| Chapter 8 | `08_speech-separation.md` | Figs. 37–38, 55, 71, 101–103, 151–154 (11 total; cites Fig. 22) | Advanced | Permutation & blind separation; guided GSS; neural masks & streaming CSS |
| Chapter 9 | `09_source-tracking.md` | Figs. 21, 39, 56, 72, 104–105, 125, 155–157 (10 total; cites Fig. 22) | Advanced | Kalman & particle filtering; multi-target association & track lifecycle |
| Chapter 10 | `10_engineering-practice.md` | Figs. 22, 24, 35, 40, 57–58, 73, 106–107, 158–160 (12 total) | Intermediate | Master cascade; clock sync & fixed-point range; latency/compute & scoring |
| Chapter 11 | `11_selection-guide.md` | Figs. 41–42, 59, 74, 108, 161–162 (7 total; cites Fig. 22) | Introductory | Requirements, hard screening, Pareto trade-offs & testable specs |
| Chapter 12 (Special Topic I) | `12_acoustic-imaging.md` | Figs. 62–64, 75, 109–110, 163–166 (10 total) | Advanced | Cross-spectral matrix, PSF, deconvolved source maps & calibration |
| Chapter 13 (Special Topic II) | `13_distributed-enhancement.md` | Figs. 65–67, 111–112, 167–170 (9 total) | Advanced | Node compression broadcast, distributed updates, clock skew & packet loss |
| Chapter 14 (Special Topic III) | `14_spatial-wearable-arrays.md` | Figs. 76–79, 113–114, 171–174 (10 total) | Advanced | Ambisonics, binaural matching, wind-robust own-voice fusion & hear-through |
| Chapter 15 (Special Topic IV) | `15_target-extraction-diarization.md` | Figs. 80–83, 115, 126, 175–176 (8 total) | Advanced | Conditioned extraction, near-field distance bubbles, diarization & AV sync |
| Appendix A | `16_appendix-symbols-math.md` | Figs. 43–44, 60, 177 (4 total) | Reference | Master notation table, bilingual glossary & numerical pitfall exercises |
| Appendix B | `17_appendix-guide.md` | Figs. 30, 36, 61, 178 (4 total + 1 room fig) | Reference | Extended schedules, field map, troubleshooting tree & capstone labs |
| Appendix C | `18_appendix-advanced-math.md` | Figs. 89, 117, 119, 121–122, 179–180 (7 total) | Advanced Reference | Gate 3 toolbox (§18.1–§18.6), consulted on demand for frontier topics |

Longer chapters (Chapters 0, 2, 6, and 10) work well across multiple study sessions. Follow unmarked core sections on your first pass and revisit advanced or specialized derivations when needed.

---

## 3. Chapter Summaries and Learning Objectives

### [00a · Quick-Start: 15-Minute Hands-On Lab and Study Roadmap](00a_quickstart.md)

Audition the four-mic browser lab, set up Python in minutes, and run a two-mic GCC-PHAT localization and delay-and-sum experiment. You will confirm theoretical delay and `+3 dB` gain directly from terminal output and pick your track.

### [00 · Mathematical Foundations and Signal Analysis Preliminaries](00_math-foundations.md)

Organizes core prerequisite math into five interleaved stations (§0.1–§0.5, 14 figures, 16 exercises) covering vectors, decibels, phasors, STFT, SVD/Woodbury/GEV, Wirtinger calculus, and complex Gaussian filtering. Clear one station and jump straight into its paired acoustic chapters; look up any topic via [§0.6](00_math-foundations.md#sec-0-6).

### [01 · Problem Definition and Binaural Inspiration](01_problem-definition.md)

Starts from a living-room far-field voice scene to build intuition for power, decibels, SNR, and microphone physics, deriving how four mics cut uncorrelated noise by `6 dB`. Connects human interaural timing, level, and pinna cues to array processing.

### [02 · Basics: What Happens When Sound Reaches an Array](02_basics-signal-model.md)

Builds the shared physical and mathematical model across the book: how arrival delays become steering vectors, how reflections produce room impulse responses (RIRs), and how STFT spatial covariance maps to beampattern metrics.

### [03 · Array Geometry](03_array-geometry.md)

Compares linear, circular, planar, spherical, and sparse coarrays, explaining aperture resolution, mirror ambiguity, spatial-aliasing grating lobes, and array calibration so you can match geometry to physical enclosures.

### [04 · Sound Source Localization (DOA Estimation)](04_doa-estimation.md)

Progresses through cross-correlation delay estimation, spatial scanning, subspace methods, wideband focusing, data-driven DOA, and theoretical accuracy bounds. Prepares you to match estimators to reverberation, source count, and compute limits.

### [05 · Beamforming](05_beamforming.md)

Covers delay-and-sum, superdirective and differential arrays, adaptive nulling (MVDR/LCMV), diagonal-loading robustness, spherical-harmonic processing, and neural mask-guided beamforming, quantifying the WNG versus DI trade-off.

### [06 · Acoustic Echo Cancellation (AEC)](06_aec.md)

The core track covers playback reference taps, partitioned frequency-domain adaptive filtering, double-talk freezing, nonlinearity ceilings, and cascade order; `[★★ Advanced]` adds subband, APA, and frequency-domain Kalman filters.

### [07 · WPE Dereverberation](07_wpe-dereverberation.md)

Explains blind dereverberation via Weighted Prediction Error (WPE): skipping a short guard delay to predict and subtract late reverberation while preserving direct speech and early reflections, across batch and online updates.

### [08 · Speech Separation](08_speech-separation.md)

Organizes overlapping-speech separation into statistical blind separation, activity-guided source separation (GSS), and neural mask-based streaming separation (CSS), addressing permutation ambiguity and chunk-stitching glitches.

### [09 · Source Tracking](09_source-tracking.md)

Extends the Kalman predict–gate–update loop to particle filters, multi-target data association, and track-lifecycle state machines so adaptive beamformers receive smooth bearings despite pauses and movement.

### [10 · Engineering Implementation, Evaluation, and Industrial Practice](10_engineering-practice.md)

Defines the authoritative front-end cascade and quantifies end-to-end latency, clock synchronization and sampling-rate offset (SRO), fixed-point headroom, dead-mic fallback, compute/power budgets, and objective/subjective evaluation.

### [11 · Summary and Selection Guide](11_selection-guide.md)

Translates product requirements into hard latency, memory, and power cutoffs, then navigates fidelity–suppression–robustness trade-offs across smart-speaker, automotive, conference-room, and wearable designs to draft testable specs.

### [12 · Special Topic I: Acoustic Imaging and Noise Source Diagnostics](12_acoustic-imaging.md)

Targeted at industrial noise diagnostics and aeroacoustics (recommended after Chapters 2, 3, and 5), moving from cross-spectral matrices to DAMAS and CLEAN-SC deconvolved maps alongside metrological sound-power calibration.

### [13 · Special Topic II: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md)

Targeted at bandwidth-constrained wireless sensor networks (recommended after Chapters 2, 5, and 10), deriving when compressed node broadcasts match centralized filtering (DANSE) alongside quantization, clock skew, and packet loss.

### [14 · Special Topic III: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md)

Targeted at Ambisonics, smart glasses, earbuds, and hearing aids (recommended after Chapters 1, 2, and 5), covering first-order Ambisonic rotation, binaural matching on micro-arrays, wind-robust own-voice fusion, and hear-through comb limits.

### [15 · Special Topic IV: Conditioned Target Speaker Extraction, Multichannel Diarization, and Far-Field Multimodal Front Ends](15_target-extraction-diarization.md)

Targeted at personalized extraction and overlapping meeting transcription (recommended after Chapters 2, 5, and 8), combining voiceprints, near-field distance bubbles, diarization, and visual lip cues across modular and joint architectures.

### [16 · Appendix A: Symbols, Terminology, and Mathematics](16_appendix-symbols-math.md)

Single desk reference unifying scalar, vector, matrix, frequency, and covariance notation, a themed bilingual glossary, and 15 numerical-pitfall verification exercises for quick lookup.

### [17 · Appendix B: Learning Paths, Domain Map, Frontiers, Troubleshooting, Exercises, and Reproduction](17_appendix-guide.md)

Gathers extended schedules, textbooks and benchmark challenges, a symptom-to-fix engineering troubleshooting table, a core formula card, 30 capstone/coding problems, and figure reproduction notes.

### [18 · Appendix C: Advanced Math Toolbox (Gate 3 On Demand)](18_appendix-advanced-math.md)

Collects all **Gate 3** specialized math (§18.1–§18.6, 7 figures): four-frame 3D coordinates and $\mathrm{SO}(3)$, $z$-domain polyphase banks, Schur complements and tensors, convex/MM optimization, EM/Hungarian assignment, and spherical harmonics.

---

## 4. Recommended Reading Order

The curriculum uses **five interleaved math stations plus on-demand Gate 3**. After the [Quick-Start (`00a`)](00a_quickstart.md), clear one compact station in [Chapter 0](00_math-foundations.md) and move immediately into its paired acoustic chapters:

1. **Gate 1A ([§0.1](00_math-foundations.md#sec-0-1) vectors, decibels & variance) → Chapter 1**: After the 15-minute lab and real-vector warmup, read [Chapter 1](01_problem-definition.md) (optionally skimming [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) for system context).
2. **Gate 1B ([§0.2](00_math-foundations.md#sec-0-2) phasors, STFT & Hermitian decomposition) → Chapters 2–3**: Build complex time–frequency intuition before studying [Chapter 2](02_basics-signal-model.md) and [Chapter 3](03_array-geometry.md).
3. **Gate 2A ([§0.3](00_math-foundations.md#sec-0-3) projections, whitening, SVD, Woodbury & GEV) → Chapter 4**: Master subspace and matrix-inversion tools right before [Chapter 4 DOA](04_doa-estimation.md).
4. **Gate 2B ([§0.4](00_math-foundations.md#sec-0-4) Wirtinger calculus, constrained optimization & GN–LM) → Chapters 5–6**: Apply complex optimization directly to [Chapter 5 Beamforming](05_beamforming.md) and the [Chapter 6 AEC Core Track](06_aec.md).
5. **Gate 2C ([§0.5](00_math-foundations.md#sec-0-5) complex Gaussians, CRLB, Wiener–Kalman & diffuse fields) → Chapters 7–11**: Clear statistical filtering tools to work through dereverberation, separation, tracking, real-time engineering, and selection.
6. **Gate 3 ([Appendix C](18_appendix-advanced-math.md) §18.1–§18.6) → Chapters 12–15 & `[★★★ Specialized]`**: Skip on your first pass and jump straight to exact sections via [Chapter 0 §0.6.1](00_math-foundations.md#sec-0-6-1) when needed.

---

## 5. Three Tailored Reading Routes

Before diving into the detailed checklists below, match your role to one of the **four tailored reader routes** (both embedded engineers and system architects follow Route B):

| Reader Profile | Recommended Sequence | What to Skip / Pull On Demand |
|---|---|---|
| **Beginner** | Browser labs → `00a` → Gates 1A/1B → Ch 1–3 → Gates 2A/2B/2C → Ch 4–9 unmarked core | Skip `[★★]`, `[★★★]`, and Appendix C on pass one; run scripts early |
| **Algorithm Researcher** | Ch 0 §0.6 lookup → Ch 2 notation → Ch 4–9 full tracks → Ch 12–15 | Consult Appendix C on demand and cross-check upstream source manuals |
| **Embedded Engineer** | Ch 6 Core Track → Ch 10 full (clocks/DMA/latency/fixed-point) → App B §17.4 triage | Reference Ch 3 & 5 physical ceilings plus the industrial deployment manual |
| **System Architect** | Ch 11 selection & specs → Ch 3, 5, 10 hardware & cascade limits → target Ch 12–15 | Prioritize budget tables, trade-off frontiers, and acceptance tests |

### Route A: Beginner Track (From Scratch to Running Demos)

1. Listen to Figure 29 and the homepage demo, finish the 15-minute lab in [Quick-Start (`00a`)](00a_quickstart.md), then clear **Gate 1A ([§0.1](00_math-foundations.md#sec-0-1)) → Chapter 1** and work [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02).
2. Clear **Gate 1B ([§0.2](00_math-foundations.md#sec-0-2))** for Chapters 2–3, leaning on Figures 2–10 and Figure 93 for geometric intuition before checking every algebraic line.
3. Follow **Gates 2A/2B/2C ([§0.3–§0.5](00_math-foundations.md#sec-0-3))** through unmarked core sections of Chapters 4–9, pairing each chapter with the 6 interactive browser labs and 12 real-audio clinic groups: [§4.2–§4.3](04_doa-estimation.md#sec-4-2) ([E04-01](04_doa-estimation.md#e04-01), [E04-07](04_doa-estimation.md#e04-07)), [§5.1–§5.4](05_beamforming.md#sec-5-1) ([E05-04](05_beamforming.md#e05-04)), Chapter 6 Core Track, and opening sections of Chapters 7–9.
4. Read [§10.1](10_engineering-practice.md#sec-10-1), [§10.4](10_engineering-practice.md#sec-10-4), and Chapter 11, run the Section 8 starter commands, and try starter capstones in [Appendix B §17.6](17_appendix-guide.md#sec-17-6).

### Route B: Engineering Track (Building a Verifiable Front-End Architecture)

1. **System Architecture & Selection**: Use [Chapter 11 §11.1–§11.5](11_selection-guide.md#sec-11-1) to pin down hard constraints and acceptance specs, then pair Chapters 3 and 5 for array geometry and robust beamforming (checking loading in [Chapter 0 §0.3](00_math-foundations.md#sec-0-3)).
2. **Embedded Real-Time Delivery**: Study Chapter 6's Core Track (reference taps, double-talk freeze, cascade order) and all of Chapter 10 while verifying boundary behaviors in the 6 browser labs and 12 real-audio clinic groups, then draft latency, clock-sync, and calibration budgets alongside [Appendix B §17.4](17_appendix-guide.md#sec-17-4) and the [Industrial Deployment Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md).
3. **Form-Factor Special Topics** (with [Appendix C](18_appendix-advanced-math.md) on hand): [Chapter 12](12_acoustic-imaging.md) for acoustic cameras, [Chapter 13](13_distributed-enhancement.md) for wireless multi-device pickup, [Chapter 14](14_spatial-wearable-arrays.md) for glasses/earbuds, or [Chapter 15](15_target-extraction-diarization.md) for meeting transcription.

### Route C: Research Reproduction & Public Benchmarks (Long-Term)

1. Build **Gate 2 (Chapter 0) and Gate 3 ([Appendix C](18_appendix-advanced-math.md))** depth around your focus: geometry bounds and subspaces (Ch 3–4), constrained optimization (Ch 5–7), or separation, tracking, and multimodal diarization (Ch 8–9, 15).
2. Lock down a verified analytical DSP baseline before modifying neural models, fixing splits, channel layouts, and official scorers per [§10.5–§10.6](10_engineering-practice.md#sec-10-5) (e.g., [CHiME-8 Task 1](https://www.chimechallenge.org/challenges/chime8/task1/), [LibriCSS](https://github.com/chenzhuo1011/libri_css), and [STARSS23](https://zenodo.org/records/7880637)).
3. Use [Appendix B §17.2–§17.3](17_appendix-guide.md#sec-17-2) for literature and challenges, and cross-check upstream details across all 6 [source research guides](../codes/chapters/ch00/research_en/README.md).

---

## 6. Figure Map: Overview of Numbered Figures

The book includes **180 script-generated numbered figures** (including 39 conceptual diagrams `Figs. 88–126` and 54 pedagogical intuition figures `Figs. 127–180`), plus 1 supplementary room-simulation figure in Appendix B. The table below maps figures across all 21 documents:

| Document | Figure Numbers & Count | Visual Themes and Inspection Focus |
|---|---|---|
| Overview `00_overview.md` | Fig. 29 (1) | Three 16 kHz synthetic waveform & block-RMS demos (alignment, AEC freeze, gated GSC) |
| Quick-Start `00a_quickstart.md` | Figs. 127–128 (2) | Two-mic plane-wave TDOA/GCC-PHAT/DSB intuition and four-gate book roadmap |
| Chapter 0 `00_math-foundations.md` | Figs. 84–88, 116, 118, 120, 123, 129–133 (14) | 3D coords, Euler phasors, dB scales, STFT window trade-offs, whitening & SVD, Rayleigh/GEV, Wirtinger/MVDR, GN–LM, CRLB & diffuse coherence |
| Chapter 1 `01_problem-definition.md` | Figs. 1, 90–91, 134–135 (5) | Binaural ITD & Duplex bands, living-room task map, speech bands & A-weighting, 4-mic +6 dB summation, cone of confusion & pinna notches |
| Chapter 2 `02_basics-signal-model.md` | Figs. 2–7, 45, 92, 136–137 (10) | Path difference, near/far field & curvature mismatch, delay–phase, room reverb & Schroeder/critical distance, STFT covariance & beampatterns |
| Chapter 3 `03_array-geometry.md` | Figs. 8–10, 46–47, 93, 138–140 (9) | Six geometries & unified 3D frames, rank ambiguity & endfire scaling, multi-frequency disambiguation, grating lobes, WNG, coarrays & hardware mismatch |
| Chapter 4 `04_doa-estimation.md` | Figs. 11–14, 28, 48–49, 94–95, 141–144 (13) | Spatial spectra, GCC-PHAT reverb stats, SRP grid, TDOA hyperbolas, MUSIC/root-MUSIC/ESPRIT, wideband focusing, DPD/MDL, SELD & CRLB |
| Chapter 5 `05_beamforming.md` | Figs. 15–17, 50–51, 68, 96–97, 145–146 (10) | WNG–DI trade-off, DMA patterns & EQ cost, matched-aperture patterns, MVDR whitening, derivative constraints, SDW-MWF, GSC, OM-LSA & mask beams |
| Chapter 6 `06_aec.md` | Figs. 18–19, 25–27, 31–34, 52–53, 69, 98, 124, 147–148 (16; cites Fig. 22) | Linear & hybrid AEC, adaptive filters, amp clipping & Smart PA taps, reference timing, PBFDAF, PBFDKF reconvergence & stereo non-uniqueness |
| Chapter 7 `07_wpe-dereverberation.md` | Figs. 20, 23, 54, 70, 99–100, 149–150 (8; cites Fig. 22) | RIR three-zone cut & WPE taps, spectrograms, batch IRLS, online RLS-WPE, regularized MINT, joint WPD & multi-mic guard windows |
| Chapter 8 `08_speech-separation.md` | Figs. 37–38, 55, 71, 101–103, 151–154 (11; cites Fig. 22) | Permutation & BSS taxonomy, AuxIVA/ILRMA/OverIVA, FastMNMF, GSS & cACGMM, SI-SDR geometry, mask bounds & CSS stitching |
| Chapter 9 `09_source-tracking.md` | Figs. 21, 39, 56, 72, 104–105, 125, 155–157 (10; cites Fig. 22) | Kalman precision & chi-squared gating, EKF/UKF/IMM & particle filters, multi-target association, GM-PHD/OSPA, dual-clock loop & lifecycle |
| Chapter 10 `10_engineering-practice.md` | Figs. 22, 24, 35, 40, 57–58, 73, 106–107, 158–160 (12) | Master cascade (Fig. 22), latency & RTF Gantt, lock-free DMA, clock skew & ASRC, musical noise, AGC, dead-mic fallback & fixed-point range |
| Chapter 11 `11_selection-guide.md` | Figs. 41–42, 59, 74, 108, 161–162 (7; cites Fig. 22) | Architecture decision tree, multi-talker WER protocols, hard-constraint funnel, Pareto frontiers, FIR order trade-off, scoring & evidence checks |
| Chapter 12 `12_acoustic-imaging.md` | Figs. 62–64, 75, 109–110, 163–166 (10) | Acoustic camera flow, CSM Welch anatomy, PSF & model mismatch, DAMAS/CLEAN-SC & DR, calibration, spiral/shear-layer & functional beamforming |
| Chapter 13 `13_distributed-enhancement.md` | Figs. 65–67, 111–112, 167–170 (9) | WASN/DANSE topology, compressed broadcast & dimension bounds, convergence protocols, mesh/star/tree latency, clock skew & packet-loss fallback |
| Chapter 14 `14_spatial-wearable-arrays.md` | Figs. 76–79, 113–114, 171–174 (10) | Tetrahedral FOA & head-tracked inverse rotation, diffuseness, BSM phase collapse & MagLS, binaural MVDR collapse, own-voice fusion & hear-through |
| Chapter 15 `15_target-extraction-diarization.md` | Figs. 80–83, 115, 126, 175–176 (8) | Multi-talker architectures, Concat/FiLM/Cross-Attention, silence protection, near-field bubbles, overlap DER & EEND, TS-VAD & AV sync |
| Appendix A `16_appendix-symbols-math.md` | Figs. 43–44, 60, 177 (4) | Multichannel STFT tensor layouts & NumPy traps, 8-point DFT bins, linear vs. circular block convolution & BLUE weighting |
| Appendix B `17_appendix-guide.md` | Figs. 30, 36, 61, 178 (4 + 1 room fig) | Six-stage upstream-first troubleshooting tree, failure counterexamples, fractional-delay roll-off, equal-DRR spectra & six-position room plot |
| Appendix C `18_appendix-advanced-math.md` | Figs. 89, 117, 119, 121–122, 179–180 (7) | Quaternions & gimbal lock, $z$-plane & polyphase, matrix products & Schur complement, NNLS/shrinkage, MM/EM, divergences/Hungarian & spherical harmonics |

Pair this table with the three-step visual guide in Section 1: verify axes and sign conventions on geometry plots, units and knees on simulation curves, and every reference arrow on block diagrams.

---

## 7. Ten Cross-Chapter Threads

Keep these ten threads in mind to connect concepts across chapters into one cohesive picture:

1. **Localization–Tracking–Beamforming Loop**: Chapter 4 estimates frame bearings, Chapter 9 rejects outliers and smooths motion, and Chapter 5 steers the beamformer (closed-loop interface in [§9.4](09_source-tracking.md#sec-9-4) and Figure 22).
2. **Module Cascade & Reference Taps**: Ordering across AEC, WPE, beamforming, and separation—plus exact reference taps—is unified in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1) and Figure 22.
3. **Steering Vectors Everywhere**: Defined from delays in Chapter 2, steering vectors anchor DOA scanning (Ch 4), constrained beamforming (Ch 5), guided separation (Ch 8), and imaging (Ch 12).
4. **Spatial Covariance & Diagonal Loading**: Introduced in Chapter 2 and inverted across Chapters 4–8; diagonal loading stabilizes ill-conditioned inverses but cannot invent observability missing from geometry ([Appendix A E16-03](16_appendix-symbols-math.md#e16-03)).
5. **The WNG–DI Trade-Off**: Defined in Chapters 1–2, derived in Chapter 5, translated into hardware budgets in Chapter 11, and extended to wearable wind noise and near-field bubbles in Chapters 14–15.
6. **Multi-Stage Defense Against Reverberation**: Chapter 2 models the RIR, Chapter 4 diagnoses peak broadening, Chapter 5 bounds diffuse suppression, Chapter 6 covers long echo tails, and Chapter 7 strips late tails via WPE.
7. **Time–Frequency Masks as the Statistical Bridge**: Building on sparsity in Chapter 2, Chapters 5, 8, and 15 use neural or clustering soft masks to estimate covariances for statistical beamforming.
8. **Waveform Subtraction vs. Spectral Scaling**: Chapter 6 subtracts complex echo waveforms with a known reference, Chapter 5 post-filters scale magnitudes via real gains, and Chapter 8 complex masks adjust both magnitude and phase.
9. **Geometry Sets Algorithmic Ceilings**: Mirror ambiguities, aperture resolution, and spatial-aliasing cutoffs from Chapter 3 bound localization, 3D tracking, and enclosure design.
10. **Synchronization & Calibration Both Ways**: Chapter 10 designs clock trees and calibration forward, while [Appendix B §17.4](17_appendix-guide.md#sec-17-4) diagnoses drift and mismatch backward from symptoms.

---

## 8. Hands-On Reproduction

Set up the virtual environment via the [Quick-Start instructions](00a_quickstart.md) (Python 3.12+ on macOS/Linux; use `.\.venv\Scripts\python.exe` on Windows PowerShell). Run the three commands below from the repository root to view the readable two-mic table, cross-chapter baselines, and local HTTP `206` preview site:

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

Next, list Chapter 0 exercises (`chapter00_exercises --list --en`), run the Chapter 6–9 cross-chapter baselines (`ch06_09_baselines`) and Chapter 10 engineering baselines (`codes.chapters.ch10.examples.ch10_engineering_baselines`), or follow the [Chapter 9 §9.4](09_source-tracking.md#sec-9-4) two-mic experiment. All 38 full five-mode exercise CLIs (39 bilingual `--en` entry points including `quickstart_two_mic`) uniformly support `--list`, `--exercise <ID>`, `--en`, and `--json` across all 360 exercises (`E00-01`–`E17-13`), indexed in the [Code Directory Guide](../codes/chapters/README_EN.md), while reproduction steps for all 180 numbered figures live in [Appendix B §17.7](17_appendix-guide.md#sec-17-7). For offline reading, open the [English PDF Handbook](../dist/microphone-array-tutorial-en.pdf) or download release bundles from [GitHub Releases](https://github.com/nanless/microphone-array-tutorial/releases/latest).

<a id="audio-assets"></a>

### Companion Audio & Listening Index

The table below gathers all listening and interactive browser resources. Lower playback volume before listening; full manifest parameters appear in the [Code Directory Guide](../codes/chapters/README_EN.md) and [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md):

| Listening & Interactive Resource | Scope | Content and Direct Entry |
|---|---|---|
| Six Zero-Install Browser Labs | 6 interactive pages | [4-Mic Beam](../assets/readme/lab/array-lab.html) · [DOA](../assets/readme/lab/doa-lab.html) · [AEC](../assets/readme/lab/aec-lab.html) · [WPE](../assets/readme/lab/wpe-lab.html) · [Tracking](../assets/readme/lab/tracking-lab.html) · [Pipeline](../assets/readme/lab/pipeline-lab.html) (English website links append `?lang=en` automatically; switch language at top-right when opening locally) |
| Homepage Real Room & Clinic Assets | 4 LOCATA + 53 real-speech clinic WAVs | 15-mic LOCATA real-room delay-and-sum vs. MVDR comparison (see [LOCATA level plot](../assets/readme/cases/locata/levels-en.svg)) and 12-group Real-Audio Clinic (see [clinic notice](../assets/real_audio_clinic/NOTICE.txt) and [directory](../assets/real_audio_clinic/)) |
| [Main Synthetic Manifest](../codes/chapters/ch00/audio/MANIFEST.json) | 27 groups, 109 WAVs | Covers Figure 29 alignment, AEC double-talk freeze, gated GSC, WPE, polarity inversion, and clock drift |
| Per-Chapter Specialized Suites | 30 suites, 170 WAVs | Covers binaural cues, sweeps, aliasing, derivative beams, APA, GSS, dead-mic fallback, and Special Topics I–IV |
| [DEMAND Real Outdoor Recording](../codes/chapters/ch02/real_audio/MANIFEST.json) | 4 WAVs | 10-second 16-channel synchronized river excerpt from [DEMAND v1.0](https://zenodo.org/records/1227121) comparing 1-mic, 2-mic, and 16-mic averages |

For upstream implementations, pinned version lockfiles, and license boundaries, consult the [Algorithm Coverage Matrix](../codes/chapters/ch00/COVERAGE_EN.md), [Third-Party Attributions](../codes/chapters/ch00/THIRD_PARTY_EN.md), and all 6 [source research guides](../codes/chapters/ch00/research_en/README.md).

---

## 9. Frequently Asked Questions

**What if images fail to display?**

Keep the repository directory tree intact and open Markdown files inside the workspace; figures use relative paths, so copying a standalone file elsewhere breaks links.

**Where is the easiest place to start?**

Listen to Figure 29, try the four-mic browser lab, complete the 15-minute [Quick-Start (`00a`)](00a_quickstart.md), and follow **Gate 1A (§0.1) → Chapter 1** in Section 4—skipping `[★★]`, `[★★★]`, and [Appendix C](18_appendix-advanced-math.md) on your first pass.

**What if a derivation feels hard to follow?**

Use [Chapter 0 §0.6.1](00_math-foundations.md#sec-0-6-1) to jump straight to the prerequisite math station and check symbols in [Appendix A](16_appendix-symbols-math.md). Read the companion figure and small numerical example first before tracing the full algebra.

**How do I start running experiments right away?**

After creating `.venv`, run the two-mic starter command in Section 8 for an immediate physical comparison table, then explore chapter exercises or open the six browser labs for live parameter sweeps.

**Can raw metrics from different experiments be compared directly?**

Not when aperture, microphone count, reverberation time, input SNR, or scoring definitions differ. Compare algorithms head-to-head only on the exact same dataset split, multichannel input, preprocessing, and scorer.

---

## Appendix: Next-Steps Checklist

- [ ] Audition the homepage room demo and Figure 29, explore the four-mic browser lab, and complete [Quick-Start (`00a`)](00a_quickstart.md).
- [ ] Clear Gate 1A ([§0.1](00_math-foundations.md#sec-0-1)) and Chapter 1, verifying [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02).
- [ ] Clear Gate 1B ([§0.2](00_math-foundations.md#sec-0-2)) and Chapters 2–3, practicing beampattern and aliasing readout on Figures 7 and 93.
- [ ] Step through Gates 2A/2B/2C ([§0.3–§0.5](00_math-foundations.md#sec-0-3)) alongside the unmarked core sections of Chapters 4–9.
- [ ] Run the Section 8 starter commands and local preview server, browsing all 180 numbered figures via Section 6.
- [ ] Finish Chapters 10–11 with [Appendix B §17.4](17_appendix-guide.md#sec-17-4) and draft a latency and calibration budget for your target device.
- [ ] Explore Special Topics I–IV (Chapters 12–15) with [Appendix C](18_appendix-advanced-math.md) on demand, or tackle capstones in [Appendix B §17.6](17_appendix-guide.md#sec-17-6).

---

> 📄 Page Info: 1 figure (Fig. 29) | Next: [Quick-Start: 15-Minute Hands-On Lab](00a_quickstart.md) | [Chapter 0: Mathematical Foundations](00_math-foundations.md) | [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)
