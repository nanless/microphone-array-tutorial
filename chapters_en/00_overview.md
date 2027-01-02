# Microphone Array Signal Processing Tutorial · Overview & Navigation

🌐 [简体中文](../chapters/00_overview.md) ｜ **English**

When two microphones hear the same sound, which one receives it first? Measuring that arrival-time difference lets you estimate direction and align both waveforms to cut noise. Starting from this everyday physical cue, the book builds up to simultaneous talkers, loudspeaker echo, room reverberation, and real-time hardware limits on clocks, latency, and power.

- **Start from scratch**: Try the [7 interactive browser labs](../assets/readme/lab/README_EN.md), spend 15 minutes in the [Two-Mic Boot Camp (`00a_quickstart.md`)](00a_quickstart.md), and **jump straight into [Chapter 1](01_problem-definition.md)**. Keep Chapter 0 as an on-demand math warm-up rather than a gatekeeper.
- **Jump by algorithm**: Use Section 1 to go directly to [localization](04_doa-estimation.md), [beamforming](05_beamforming.md), [echo cancellation](06_aec.md), [dereverberation](07_wpe-dereverberation.md), [speech separation](08_speech-separation.md), or [source tracking](09_source-tracking.md).
- **Ship and debug**: Head straight to [Chapter 10 Real-Time Engineering](10_engineering-practice.md#sec-10-1), the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md), and the capstone selection guide in [Chapter 11](11_selection-guide.md).

---

## 1. What Kind of Tutorial This Is

The book revolves around a familiar acoustic scene. You speak to a smart speaker from 3 meters away while wall reflections, loudspeaker playback, and a nearby television or competing talker all hit the microphones at once. Figure 181 maps this living-room sound field onto the six core front-end modules (on narrow screens, [open Figure 181 full size](../figures_en/fig181_living_room_pipeline_overview.png)):

![Figure 181: Living-room acoustic scene and overview of the six core microphone-array modules](../figures_en/fig181_living_room_pipeline_overview.png)

Take away two points from Figure 181. The upper panel separates the four acoustic waves arriving at the 4-mic array, while the lower panel lists the six modules in textbook order. Production cascade order and reference taps—such as placing AEC ahead of adaptive beamforming—are fixed in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1). The table below contrasts each module's practical job, output type, and prerequisites:

| Task | Practical Problem Solved | Output and Required Prior |
|---|---|---|
| Sound Source Localization (DOA) | Estimates which direction the speech arrives from | Bearing angle or coordinates (no audio waveform) |
| Beamforming | Focuses pickup on target speech while attenuating off-axis interference | Mono or binaural enhanced audio (needs target direction or spatial statistics) |
| Acoustic Echo Cancellation (AEC) | Subtracts the device's own playback coupled back into the microphones | Residual audio (requires a synchronized playback reference) |
| Dereverberation (WPE, Weighted Prediction Error) | Attenuates late reverberation tails caused by repeated wall reflections | Tail-reduced audio (must jointly verify speech fidelity) |
| Speech Separation | Splits simultaneous talkers into separate audio streams | Multiple tracks or target track (needs cross-block slot alignment to prevent talker swaps) |
| Source Tracking | Connects noisy, intermittent bearing detections into smooth trajectories | Continuous bearing and angular-velocity states (requires unified timestamps) |

Pay attention to column three. Localization and tracking output angles and trajectory states, whereas beamforming, AEC, WPE, and separation output audio waveforms.

Before reading Chapter 1, learn to read the three core plots used throughout this textbook. Figure 182 places the same two-syllable speech clip into three views—time, frequency, and space—so you can see what question each plot answers (on narrow screens, [open Figure 182 full size](../figures_en/fig182_beginner_three_views.png)):

![Figure 182: Three foundational views of one speech clip—waveform, spectrogram, and beampattern](../figures_en/fig182_beginner_three_views.png)

**Three steps to read every core plot** (referring to Figure 182 `(a)`–`(c)`):

1. **Waveform (`(a)`, answers "when and how loud?")**: Time runs horizontally and normalized pressure runs vertically. Two raised envelopes mark the two syllables. Taller swings mean louder sound, fuzzy edges indicate background noise, and horizontal peak shifts between mics reveal arrival-time differences.
2. **Spectrogram (`(b)`, answers "which pitches and formants?")**: Time runs horizontally, frequency runs vertically (low pitch at bottom, high pitch at top), and brightness shows energy. Clean speech forms crisp horizontal harmonic stripes. Smeared tails trailing rightward after syllables show reverberation, while an even pale floor reveals broadband noise.
3. **Beampattern (`(c)`, answers "from which direction?")**: Angle wraps around the circle and radius shows array gain. In panel `(c)`, the green mainlobe points to `+30°` (unit amplitude `1.0`), while deep dips are spatial nulls aimed at interferers. Notice the symmetric backlobe near `+150°`—a linear array cannot distinguish front from back, a geometry limit detailed in [Chapter 3](03_array-geometry.md).

---

## 2. Four-Layer Architecture, Three-Volume PDFs & All 21 Documents

To isolate timeless principles, heavy proofs, exercise answers, and fast-moving hardware specs, the book uses a **four-layer half-life architecture** paired with interactive web pages and a portable three-volume PDF set:

| Layer & Print Volume | Repository Path | Contents and How to Use It |
|---|---|---|
| **Layer 1 · Core Textbook Backbone (Vols. 1 & 2; Appendices in Vol. 3)** | `chapters_en/` (21 files) | **Vol. 1 (Foundations & Core Tasks)**: Overview, Quick-Start, on-demand Math Warm-Up (Ch. 0), and Chapters 1–9 (12 files).<br>**Vol. 2 (Real-Time Engineering, Topics & Selection)**: Chapters 10–15 in numerical order—Chapter 10 Real-Time Engineering, Chapter 11 Summary & Selection Guide, and Chapters 12–15 Special Topics (6 files; reading Chapter 11 last as a capstone is still recommended). Appendices A–C (3 files) are bound into Vol. 3 as reference sheets. |
| **Layer 2 · Deep Dives & Math First-Aid** | [`../deep-dives_en/README.md`](../deep-dives_en/README.md) | 18 chapter-indexed math cards ([`math-toolbox.md`](../deep-dives_en/math-toolbox.md#card-m01)) plus long-form manuals on AEC, DOA/beamforming, and separation/tracking. Consult on demand without stalling the main track. |
| **Layer 3 · Standalone Solutions & Triage (Vol. 3)** | [`../solutions/README_EN.md`](../solutions/README_EN.md) | Vol. 3 binds all **360 exercise solutions** (`E00-01`–`E17-13`) together with [Appendices A](16_appendix-symbols-math.md), [B](17_appendix-guide.md), and [C](18_appendix-advanced-math.md), paired online with the ear-first [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md). Chapters keep only problem statements and collapsible hints. |
| **Layer 4 · Living Ecosystem Yearbook (Web Only)** | [`../ecosystem/README_EN.md`](../ecosystem/README_EN.md) | Quarterly updates on benchmark challenges, audio chips, seven device BOMs, 2026 standards, and governance for 129 upstream repos. Excluded from print PDFs. |

Three hands-on companions reinforce the text: **7 zero-install browser labs** ([`../assets/readme/lab/README_EN.md`](../assets/readme/lab/README_EN.md), including the blind speech separation lab), **12 pure-NumPy break-and-fix micro-toys** ([`../micro_toys/README_EN.md`](../micro_toys/README_EN.md)), and the **12-group, 53-clip Real-Audio Listening Clinic** ([`../assets/real_audio_clinic/`](../assets/real_audio_clinic/)).

All chapters use one three-tier marking scheme. **Unmarked sections** form the core track for a first pass. **`[★★ Advanced]`** marks algorithmic variants you can skip initially. **`[★★★ Specialized]`** draws on [Appendix C](18_appendix-advanced-math.md) for on-demand depth. Here are all 21 documents:

| No. | File | Level & Role | Key Focus |
|---|---|---|---|
| Overview | `00_overview.md` (this page) | Introductory | Living-room map, three-view visual guide, four-layer design & master routes |
| Quick-Start | `00a_quickstart.md` | Introductory | 15-minute two-mic camp, ruler shortcut, 15-line NumPy script & `toy01` fault test |
| Chapter 0 | `00_math-foundations.md` | On-Demand | **Not a gatekeeper**: 4 mental-math warm-up cards, math index & 16 exercises |
| Chapter 1 | `01_problem-definition.md` | Introductory | Far-field tasks, dB & SNR, 4-mic `+6 dB` gain & binaural cues |
| Chapter 2 | `02_basics-signal-model.md` | Intermediate | Delays & conjugate steering inner products, RIR & STFT, covariance & beampatterns |
| Chapter 3 | `03_array-geometry.md` | Intermediate | Six geometry families, spatial aliasing grating lobes, coarrays & calibration |
| Chapter 4 | `04_doa-estimation.md` | Advanced | TDOA & spatial scanning, near-field DOA, subspaces, wideband focusing & bounds |
| Chapter 5 | `05_beamforming.md` | Advanced | DSB & superdirective, MVDR/LCMV & diagonal loading, GSC & mask beamformers |
| Chapter 6 | `06_aec.md` | Advanced | Core main track (essential) plus deep links to `deep-dives_en/aec-advanced-filters.md` |
| Chapter 7 | `07_wpe-dereverberation.md` | Intermediate | Delayed linear prediction intuition, batch & online WPE, guard-delay bounds |
| Chapter 8 | `08_speech-separation.md` | Advanced | Permutation ambiguity & BSS, guided separation (GSS), neural masks & streaming CSS |
| Chapter 9 | `09_source-tracking.md` | Advanced | Kalman & particle filters, multi-target association, circular mean & track lifecycle |
| Chapter 10 | `10_engineering-practice.md` | Intermediate | Master cascade, clock sync & SRO, fixed-point range, latency/power & evaluation |
| Chapter 11 | `11_selection-guide.md` | Capstone Selection | **Best read as a capstone**: hard-constraint funnel, Pareto trade-offs & testable specs |
| Chapter 12 | `12_acoustic-imaging.md` | Special Topic I | Acoustic cameras, CSM, PSF, DAMAS/CLEAN-SC deconvolution & metrology |
| Chapter 13 | `13_distributed-enhancement.md` | Special Topic II | Bandwidth-limited wireless arrays (DANSE), compressed broadcasts, skew & packet loss |
| Chapter 14 | `14_spatial-wearable-arrays.md` | Special Topic III | Ambisonics, wearable binaural matching, wind-robust own-voice & hear-through comb limits |
| Chapter 15 | `15_target-extraction-diarization.md` | Special Topic IV | Conditioned target extraction, near-field bubbles, meeting diarization & AV sync |
| Appendix A | `16_appendix-symbols-math.md` | Reference | Unified symbol table, bilingual glossary & numerical pitfall exercises |
| Appendix B | `17_appendix-guide.md` | Reference | Literature & challenge map, troubleshooting table, formula card & capstones |
| Appendix C | `18_appendix-advanced-math.md` | Advanced Reference | Gate 3 toolbox ($\mathrm{SO}(3)$, $z$-domain polyphase, convex/MM, EM & spherical harmonics) |

> **Why read [Chapter 11: Summary & Selection Guide](11_selection-guide.md) as your capstone?** Chapter 11 synthesizes the core algorithms (Chapters 1–9), hardware budgets (Chapter 10), and four form-factor topics (Chapters 12–15) into unified Pareto trade-offs and acceptance thresholds. Studying it last turns individual modules into a complete product spec. Product leads and architects can still skim [§11.1–§11.2](11_selection-guide.md#sec-11-1) upfront to set system boundaries, then dive into specific chapters.

---

## 3. Chapter Summaries and Learning Objectives

### [00a · Quick-Start: 15-Minute Two-Mic Boot Camp](00a_quickstart.md)

Audition the 7 browser labs and real-room recordings without installing anything. Use the "$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$" ruler shortcut and an integer coin-flip tally to understand `+3.01 dB` denoising, then run 15 lines of pure NumPy and trigger polarity cancellation in `toy01`.

### [00 · On-Demand Math Warm-Up & Book-Wide Math Index](00_math-foundations.md)

Not a prerequisite wall—beginners can skip straight to Chapter 1. This chapter keeps only 4 mental-math warm-up cards (decibels and `+3/+6 dB`, phasors and conjugate inner products, STFT and COLA, pre-whitening and diffuse coherence), routes full proofs to the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) and [Appendix C](18_appendix-advanced-math.md), and hosts all 16 foundation exercises.

### [01 · Problem Definition and Binaural Inspiration](01_problem-definition.md)

Starts from a far-field living-room scene to build intuition for power, decibels, SNR, and microphone physics. Derives by hand how four microphones cut uncorrelated noise by `6 dB`, then links human interaural time, level, and pinna cues to array processing.

### [02 · Basics: What Happens When Sound Reaches an Array](02_basics-signal-model.md)

Builds the shared physical and mathematical model: how delays turn into steering vectors (and why conjugation is essential), how wall reflections create room impulse responses (RIRs), and how STFT spatial covariance shapes beampatterns.

### [03 · Array Geometry](03_array-geometry.md)

Compares linear, circular, planar, spherical, and sparse coarrays. Explains aperture resolution, front–back mirror ambiguity, spatial-aliasing grating lobes, wideband disambiguation, and array calibration so you can match geometry to product enclosures.

### [04 · Sound Source Localization (DOA Estimation)](04_doa-estimation.md)

Covers cross-correlation TDOA, spatial grid scanning, high-resolution subspace methods, wideband focusing, data-driven DOA, and precision bounds. Prepares you to pick estimators under reverberation, multiple talkers, and compute budgets while diagnosing multipath ghosts and coherent collapse.

### [05 · Beamforming](05_beamforming.md)

Develops delay-and-sum, superdirective and differential designs, adaptive nulling (MVDR/LCMV), diagonal loading, and neural mask beamformers. Equips you to derive core weights, prevent high-SNR MPDR self-cancellation, and balance white-noise gain against directivity index.

### [06 · Acoustic Echo Cancellation (AEC)](06_aec.md)

The core track connects playback reference taps, partitioned block frequency-domain adaptive filtering, double-talk freeze, nonlinear distortion ceilings, and cascade order. Subband, APA, and frequency-domain Kalman proofs link on demand to the [AEC Advanced Filters Manual](../deep-dives_en/aec-advanced-filters.md#sec-2-1).

### [07 · Dereverberation (WPE)](07_wpe-dereverberation.md)

Explains blind dereverberation via Weighted Prediction Error (WPE): skipping a guard delay to predict and subtract late reverberation tails while preserving direct speech and early reflections. Covers batch IRLS, online RLS updates, and tuning limits against harmonic cancellation.

### [08 · Speech Separation](08_speech-separation.md)

Organizes overlapping-speech separation into statistical blind separation, activity-guided source separation (GSS), and neural streaming separation (CSS). Explains frequency permutation ambiguity and teaches how to prevent talker flips across stitched audio chunks.

### [09 · Source Tracking](09_source-tracking.md)

Builds from the Kalman predict–gate–update loop to particle filters, circular angle averaging, multi-target data association, and track-lifecycle state machines. Shows how to feed smooth trajectories from noisy frame detections into adaptive beamformers.

### [10 · Engineering Implementation, Evaluation, and Industrial Practice](10_engineering-practice.md)

Establishes the authoritative front-end cascade and audits end-to-end latency, clock synchronization and sampling-rate offset (SRO), fixed-point headroom, dead-mic fallback, and compute/power budgets alongside aligned objective and subjective evaluation.

### [11 · Summary and Selection Guide (Capstone Selection)](11_selection-guide.md)

Acts as a product decision handbook: filter infeasible options with hard latency, memory, and power bounds, then balance suppression, fidelity, and robustness along the Pareto front. Uses speaker, automotive, conference, and wearable cases to draft testable specs.

### [12 · Special Topic I: Acoustic Imaging and Noise Source Diagnostics](12_acoustic-imaging.md)

Designed for industrial noise diagnostics and aeroacoustics (best after Chapters 2, 3, and 5). Moves from cross-spectral matrices to DAMAS and CLEAN-SC deconvolved maps while clarifying sensor calibration and sound-power metrology.

### [13 · Special Topic II: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md)

Designed for bandwidth-limited wireless sensor networks (best after Chapters 2, 5, and 10). Derives when compressed node broadcasts match centralized filtering (DANSE), then analyzes alternating convergence, link quantization, clock skew, and packet-loss fallback.

### [14 · Special Topic III: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md)

Designed for Ambisonics, smart glasses, earbuds, and hearing aids (best after Chapters 1, 2, and 5). Covers first-order Ambisonic rotation, binaural matching on irregular micro-arrays, wind-robust own-voice fusion, and hear-through comb-filtering limits.

### [15 · Special Topic IV: Conditioned Target Speaker Extraction, Multichannel Diarization, and Far-Field Multimodal Front Ends](15_target-extraction-diarization.md)

Designed for personalized voice pickup and overlapping meeting transcription (best after Chapters 2, 5, and 8). Integrates voiceprints, near-field distance bubbles, speaker diarization, and visual lip cues across modular and end-to-end designs.

### [16 · Appendix A: Symbols, Terminology, and Mathematics](16_appendix-symbols-math.md)

A single desk reference unifying notation, a bilingual glossary, and 15 numerical-pitfall verification exercises for quick lookup while reading.

### [17 · Appendix B: Learning Paths, Domain Map, Frontiers, Troubleshooting, Exercises, and Reproduction](17_appendix-guide.md)

Gathers classic textbooks, benchmark challenges, a symptom-to-fix troubleshooting table, a core formula card, 13 capstone coding labs, and figure reproduction notes.

### [18 · Appendix C: Advanced Math Toolbox (Gate 3 On Demand)](18_appendix-advanced-math.md)

Collects **Gate 3** specialized math (§18.1–§18.6): four-frame 3D coordinates and $\mathrm{SO}(3)$, $z$-domain polyphase banks, tensors and Schur complements, convex/MM optimization, EM/Hungarian assignment, and spherical harmonics. Complements the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m13) for special topics.

---

## 4. Reading Pace & On-Demand Math Rhythm

After finishing the two-mic experiment in the [Quick-Start (`00a`)](00a_quickstart.md), **do not read Chapter 0 cover to cover**. Follow a brisk "stay on the acoustic track, look up math on demand" four-stage rhythm:

1. **Enter Chapter 1 directly (skim [§0.1](00_math-foundations.md#sec-0-1) as needed)**: Pair the 15-minute two-mic lab with the dB/angle warm-up card to master multi-mic gain and binaural cues in [Chapter 1](01_problem-definition.md). For system context, skim [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1).
2. **Chapters 2–3 (check [§0.2](00_math-foundations.md#sec-0-2) on demand)**: Whenever phasors, conjugate inner products, or STFT reconstruction appear, glance back at the warm-up cards and Figure 84 to clear signal modeling and array geometry smoothly.
3. **Chapters 4–10 core track (check [§0.3–§0.5](00_math-foundations.md#sec-0-3) & [Math Toolbox](../deep-dives_en/math-toolbox.md#card-m01))**: Read unmarked core sections alongside each chapter's browser lab and NumPy micro-toy. Pull cards `M-01`–`M-12` only when you want full SVD, Woodbury, Wirtinger, or Kalman proofs.
4. **Special topics & capstone (Chapters 12–15 + Chapter 11)**: Pick form-factor chapters matching your product and consult [Appendix C](18_appendix-advanced-math.md) (Gate 3 cards `M-13`–`M-18`) as needed. Finish with [Chapter 11](11_selection-guide.md) to lock in Pareto trade-offs and acceptance specs.

---

## 5. Master Study Roadmap (Three Tailored Routes)

This section and Figure 128 serve as the single source of truth for all study tracks in the book. Inspect Figure 128 to see how four on-demand math gates map onto three executable routes (on narrow screens, [open Figure 128 full size](../figures_en/fig128_book_roadmap_tracks.png)):

![Figure 128: Four on-demand math gates and three tailored study routes](../figures_en/fig128_book_roadmap_tracks.png)

Read Figure 128 by pairing top and bottom rows. Along the top, four rounded boxes list the on-demand math checkpoints from left to right: `1A` real basics, `1B` waves and STFT, `02` core engine (`2A`–`2C`), and the dashed `03` specialized box. Along the bottom, learners split cleanly into three actionable routes:

| Study Route | Audience & Time Budget | Exact Reading & Hands-On Sequence | Key Takeaway |
|---|---|---|---|
| **Route 1: Weekend Intuition Sprint** | Career switchers, PMs, interview prep<br>**~6 hours** | [Quick-Start (`00a`)](00a_quickstart.md) + [§0.1 card](00_math-foundations.md#sec-0-1) → [Chapter 1](01_problem-definition.md) → [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1) + [4-Mic Lab](../assets/readme/lab/array-lab.html?lang=en) & [`toy01`](../micro_toys/toy01_two_mic_align.py) | Build clear intuition for decibels, array gain, binaural cues, and hard product bounds without heavy matrices |
| **Route 2: Core Algorithm Engineer** | Courses, DSP & embedded audio engineers<br>**~4 weeks** | Consult [§0.1–§0.5](00_math-foundations.md#sec-0-1) on demand: [Chapters 1–3](01_problem-definition.md) → [Chapters 4–9 unmarked core](04_doa-estimation.md) → [Chapter 10](10_engineering-practice.md) → capstone [Chapter 11](11_selection-guide.md); run 7 labs, `toy01`–`toy11` & [Triage Card](../solutions_en/cheatsheets/symptom_troubleshooting.md) | Master DOA, beamforming, AEC, WPE, separation, tracking, clocks, latency budgets, and real-world debugging |
| **Route 3: Frontier Research & Full Mastery** | Research reproduction & specialist domains<br>**Extended study** | Route 2 core + [Chapters 12–15 Special Topics](12_acoustic-imaging.md) (with `toy12`) → capstone [Chapter 11](11_selection-guide.md) + [`deep-dives_en/`](../deep-dives_en/README.md) & [Appendix C](18_appendix-advanced-math.md) + [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#sec-1-1) & [Source Manuals](../codes/chapters/ch00/research_en/README.md) | Command advanced matrix/spherical tools, four frontier form factors, benchmark protocols, and upstream codebases |

### Path A: Weekend Intuition Sprint (~6 Hours)

1. Study Figures 181 and 182 on this page, complete the 15-minute [Quick-Start (`00a`)](00a_quickstart.md) and `toy01` fault test, and audition the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en).
2. Glance at the `+3/+6 dB` mental-math card in [Chapter 0 §0.1](00_math-foundations.md#sec-0-1), read [Chapter 1](01_problem-definition.md), and solve [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02) (verify against [Vol. 3 Solutions](../solutions_en/exercises/ch01.md#e01-01)).
3. Skim requirements and hard constraints in [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1), and bookmark the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md).

### Path B: Core Algorithm Engineer (~4 Weeks)

1. **Week 1 (Modeling & Geometry)**: Read [Chapters 1–3](01_problem-definition.md) and run `toy01`–`toy03`. Lock down conjugate steering inner products, STFT reconstruction, and spatial-aliasing grating lobes.
2. **Week 2 (Localization & Beamforming)**: Read the unmarked core of [Chapters 4–5](04_doa-estimation.md) with `doa-lab`, `array-lab`, and `toy04`–`toy06`. Trigger coherent-reflection collapse and high-SNR MPDR self-cancellation firsthand.
3. **Week 3 (Echo, Dereverberation, Separation & Tracking)**: Read the unmarked core of [Chapters 6–9](06_aec.md) alongside `aec-lab`, `wpe-lab`, `separation-lab`, `tracking-lab`, and `toy07`–`toy10`. Jump into [`deep-dives_en/`](../deep-dives_en/README.md) only when you want full proofs.
4. **Week 4 (Real-Time Delivery & Capstone Selection)**: Read all of [Chapter 10](10_engineering-practice.md) with `toy11` and `pipeline-lab`, practice diagnosing bugs via the [Symptom Triage Card](../solutions_en/cheatsheets/symptom_troubleshooting.md) and [Appendix B §17.4](17_appendix-guide.md#sec-17-4), and close with [Chapter 11](11_selection-guide.md). Embedded engineers can also read Chapter 6 core, Chapter 10, and Chapter 11 first, then backfill Chapters 3–5.

### Path C: Frontier Research & Full Mastery (Extended Study)

1. After completing Route 2, study [Chapters 12–15](12_acoustic-imaging.md) with `toy12`. Use the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m13) and [Appendix C](18_appendix-advanced-math.md) for $\mathrm{SO}(3)$, convex/MM optimization, EM, Hungarian matching, and spherical harmonics.
2. Before iterating on neural front ends, freeze a verified pure-NumPy analytical baseline from `codes/chapters/` and align data splits, channel layouts, and official scorers per [Chapter 10 §10.5–§10.6](10_engineering-practice.md#sec-10-5).
3. Track current challenges, open-source baselines, and hardware envelopes using the [Living Ecosystem Yearbook (`ecosystem/frontiers_EN.md`)](../ecosystem/frontiers_EN.md#sec-1-1), [Appendix B §17.2–§17.3](17_appendix-guide.md#sec-17-2), and the 6 [source research manuals](../codes/chapters/ch00/research_en/README.md).

---

## 6. Figure Map: Overview of All 220 Numbered Figures

The textbook provides **220 script-generated numbered figures**: classical numerical and conceptual figures (`Figs. 1–126`) and native bilingual pedagogical intuition figures (`Figs. 127–220`), plus 1 supplementary room-simulation figure in Appendix B.

| Document | Main Figure Ranges | Visual Themes & What to Inspect |
|---|---|---|
| Overview `00_overview.md` | Figs. 29, 128, 181–182 | Living-room six-module map, waveform/spectrogram/beampattern guide, three routes & synthetic audio |
| Quick-Start `00a_quickstart.md` | Figs. 127, 183 | Two-mic alignment comic, plane-wave TDOA geometry, GCC-PHAT peak & wideband gain |
| Chapter 0 `00_math-foundations.md` | Figs. 84, 129, 131, 133 | Decibel scales & noise averaging, delay phase/zero-padded conv/COLA, pre-whitening & diffuse coherence |
| Chapter 1 `01_problem-definition.md` | Figs. 1, 90–91, 134–135, 184–185 | Binaural ITD/ILD & head shadow, living-room map, speech bands, 4-mic `+6 dB` & cone of confusion |
| Chapter 2 `02_basics-signal-model.md` | Figs. 2–7, 45, 92, 136–137, 186–187 | Path difference, near/far mismatch, conjugate steering triad, STFT/WOLA tiles & reverb critical distance |
| Chapter 3 `03_array-geometry.md` | Figs. 8–10, 46–47, 93, 138–140, 188–191 | Six geometries, ULA beampattern anatomy, grating lobes & wideband voting, first-order DMA, sparse coarrays & mismatch |
| Chapter 4 `04_doa-estimation.md` | Figs. 11–14, 28, 48–49, 94–95, 141–144, 192–195 | DOA decision tree, GCC-PHAT whitening, Capon nulling, MUSIC spatial smoothing & resolution bounds |
| Chapter 5 `05_beamforming.md` | Figs. 15–17, 50–51, 68, 96–97, 145–146, 196–200 | DSB alignment, MVDR vs. MPDR self-cancellation, WNG–DI seesaw, GSC anatomy & beamformer family |
| Chapter 6 `06_aec.md` | Figs. 18–19, 25–27, 31–34, 52–53, 69, 98, 124, 147–148, 201–205 | Four-state room loop, PBFDAF wrap-around, double-talk divergence, dual-filter WebRTC & hybrid RES |
| Chapter 7 `07_wpe-dereverberation.md` | Figs. 20, 23, 54, 70, 99–100, 149–150, 206–208 | Three-zone RIR split, OLS vs. IRLS, MCLP stacking, online RLS-WPE, guard delay & neural lineage |
| Chapter 8 `08_speech-separation.md` | Figs. 37–38, 55, 71, 101–103, 151–154, 209–211 | Permutation ambiguity, ICA kurtosis & four locks, CGMM vs. cACGMM, GSS, CSS & neural separation |
| Chapter 9 `09_source-tracking.md` | Figs. 21, 39, 56, 72, 104–105, 125, 155–157, 212–214 | Kalman trust seesaw, particle filter comic & circular compass, PHD, multi-target association & dual clocks |
| Chapter 10 `10_engineering-practice.md` | Figs. 22, 24, 35, 40, 57–58, 73, 106–107, 158–160, 215–216, 220 | Master cascade (Fig. 22), 4-layer WOLA, 100 ppm SRO countdown, cascade disasters, RTF & fixed-point |
| Chapter 11 `11_selection-guide.md` | Figs. 41–42, 59, 74, 108, 161–162 | Selection tree, meeting WER protocols, seven-device constraint funnel, Pareto fronts & evidence checks |
| Chapter 12 `12_acoustic-imaging.md` | Figs. 62–64, 75, 109–110, 163–166, 217 | Acoustic camera pipeline, CSM anatomy, DAMAS/CLEAN-SC peeling, evanescent waves & calibration |
| Chapter 13 `13_distributed-enhancement.md` | Figs. 65–67, 111–112, 167–170 | WASN/DANSE topology, compressed broadcast, alternating convergence, 3-clock sync & packet loss |
| Chapter 14 `14_spatial-wearable-arrays.md` | Figs. 76–79, 113–114, 171–174, 218 | FOA lobes & binaural BRIR, head-tracked rotation, BSM-MagLS, wind-robust own-voice & comb limits |
| Chapter 15 `15_target-extraction-diarization.md` | Figs. 80–83, 115, 126, 175–176, 219 | Multi-talker taxonomy, voiceprints & diarization, silence protection, near-field bubbles & AV sync |
| Appendix A `16_appendix-symbols-math.md` | Figs. 43–44, 60, 177 | Multichannel STFT layouts & NumPy traps, 8-point DFT bins, linear vs. circular conv & BLUE weights |
| Appendix B `17_appendix-guide.md` | Figs. 30, 36, 61, 178 & room fig | Six-stage triage tree, classic failure counterexamples, fractional-delay roll-off, equal-DRR & room map |
| Appendix C `18_appendix-advanced-math.md` | Figs. 85–89, 116–123, 130, 132, 179–180 | Advanced geometry and optimization figure set (paired with `deep-dives_en/math-toolbox.md` & Appendix C) |

---

## 7. Ten Cross-Chapter Threads

Use these ten threads to connect concepts across chapters into a single mental model:

1. **Localization–Tracking–Beamforming Loop**: Chapter 4 estimates frame bearings, Chapter 9 rejects outliers and smooths motion, and Chapter 5 steers the beamformer (interface in [§9.4](09_source-tracking.md#sec-9-4) and Figure 22).
2. **Module Cascade & Reference Taps**: Ordering across AEC, WPE, beamforming, and separation—plus exact playback taps—is standardized in [Chapter 10 §10.1](10_engineering-practice.md#sec-10-1) and Figure 22.
3. **Steering Vectors Everywhere**: Defined from propagation delays in Chapter 2, steering vectors anchor DOA scanning (Ch. 4), beamforming (Ch. 5), guided separation (Ch. 8), and imaging (Ch. 12).
4. **Spatial Covariance & Diagonal Loading**: Introduced in Chapter 2 and inverted across Chapters 4, 5, 6, and 8. Diagonal loading stabilizes ill-conditioned inverses but cannot invent spatial dimensions missing from geometry ([Appendix A E16-03](16_appendix-symbols-math.md#e16-03)).
5. **The WNG–DI Trade-Off**: Defined in Chapters 1–2, derived in Chapter 5, turned into hardware budgets in Chapter 11, and extended to wearable wind noise and near-field bubbles in Chapters 14–15.
6. **Multi-Stage Defense Against Reverberation**: Chapter 2 models the RIR, Chapter 4 shows peak broadening, Chapter 5 bounds diffuse suppression, Chapter 6 covers long echo tails, and Chapter 7 strips late tails with WPE.
7. **Time–Frequency Masks as the Statistical Bridge**: Building on sparsity in Chapter 2, Chapters 5, 8, and 15 use neural or clustering soft masks to estimate spatial covariances for statistical beamforming.
8. **Waveform Subtraction vs. Spectral Scaling**: Chapter 6 subtracts complex echo waveforms using a playback reference, Chapter 5 post-filters scale magnitudes via real gains, and Chapter 8 complex masks adjust both magnitude and phase.
9. **Geometry Sets Algorithmic Ceilings**: Mirror ambiguities, aperture resolution, and spatial-aliasing limits from Chapter 3 bound localization, tracking, and mechanical enclosure design.
10. **Synchronization & Calibration Both Ways**: Chapter 10 designs clock trees and factory calibration forward, while the [Symptom Triage Card](../solutions_en/cheatsheets/symptom_troubleshooting.md) and [Appendix B §17.4](17_appendix-guide.md#sec-17-4) trace drift and mismatch backward from defects.

---

## 8. Hands-On Reproduction & Companion Audio

Running starter micro-toys requires only Python and `numpy`. Launch two-mic alignment and fault injection in two lines:

```bash
python3 micro_toys/toy01_two_mic_align.py
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign
```

To run all 360 standard exercises, cross-chapter baselines, or the local interactive preview server, build `.venv` using the [Quick-Start instructions](00a_quickstart.md). On Windows PowerShell, substitute `.\.venv\Scripts\python.exe` for `.venv/bin/python`. Run from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

All 38 exercise CLIs (39 bilingual `--en` entry points including `quickstart_two_mic`) accept `--list`, `--exercise <ID>`, `--en`, and `--json` across all 360 exercises (`E00-01`–`E17-13`), indexed in the [Code Directory Guide](../codes/chapters/README_EN.md). For offline reading, download the portable three-volume PDF set (Vol. 1: Foundations & Core Tasks, Vol. 2: Real-Time Engineering, Topics & Selection, Vol. 3: Solutions & Reference Cheatsheets) from [GitHub Releases · v2.1.0](https://github.com/nanless/microphone-array-tutorial/releases/tag/v2.1.0).

<a id="audio-assets"></a>

### Companion Audio & Listening Overview

The table below collects every listening and browser-lab resource. Lower playback volume before listening; per-manifest details appear in the [Code Directory Guide](../codes/chapters/README_EN.md) and the [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md):

| Listening & Interactive Resource | Scale | Contents & Direct Entry |
|---|---|---|
| **7 Zero-Install Browser Labs** | 7 interactive pages | [4-Mic Beam](../assets/readme/lab/array-lab.html?lang=en) · [DOA](../assets/readme/lab/doa-lab.html?lang=en) · [AEC](../assets/readme/lab/aec-lab.html?lang=en) · [WPE](../assets/readme/lab/wpe-lab.html?lang=en) · [Separation](../assets/readme/lab/separation-lab.html?lang=en) · [Tracking](../assets/readme/lab/tracking-lab.html?lang=en) · [Pipeline](../assets/readme/lab/pipeline-lab.html?lang=en) |
| **12 Pure-NumPy Micro-Toys** | 12 short scripts | Interactive fault-injection and fill-in scripts for 12 core mechanisms ([`micro_toys/README_EN.md`](../micro_toys/README_EN.md)) |
| **Real-Speech Clinic & Room Recordings** | 4 LOCATA + 53 clinic WAVs | 15-mic LOCATA two-talker demo ([level plot](../assets/readme/cases/locata/levels-en.svg)) and 12-group Real-Audio Clinic ([notice](../assets/real_audio_clinic/NOTICE.txt) · [folder](../assets/real_audio_clinic/)) |
| **[Main Synthetic Manifest](../codes/chapters/ch00/audio/MANIFEST.json)** | 27 groups, 109 WAVs | Covers Figure 29 alignment, AEC double-talk freeze, gated GSC, WPE, polarity inversion, and clock drift |
| **Per-Chapter Specialized Suites** | 30 suites, 170 WAVs | Covers binaural cues, sweeps, aliasing, differential beams, APA, GSS, dead-mic fallback, and Topics I–IV |
| **[DEMAND Real Outdoor Recording](../codes/chapters/ch02/real_audio/MANIFEST.json)** | 4 WAVs | 10-second 16-mic river excerpt from [DEMAND v1.0](https://zenodo.org/records/1227121) comparing 1-mic, 2-mic, and 16-mic averages |

<a id="demo-listening"></a>

#### Controlled Synthetic Listening Examples (Figure 29)

To isolate one mechanism at a time and hear before-versus-after changes directly, audition these three controlled 16 kHz examples alongside Figure 29 (on narrow screens, [open Figure 29 full size](../figures_en/fig29_audio_examples.png)):

![Figure 29 Waveforms and block RMS envelopes of representative synthetic audio examples](../figures_en/fig29_audio_examples.png)

Use one three-color rule when reading Figure 29: **solid blue** is the raw input, **dotted green** is the ideal target, and **dashed orange** is the algorithm output. Performance comes down to how closely orange hugs green. Panel `(a)` zooms into $8\ \mathrm{ms}$ to check peak-by-peak alignment, whereas panels `(b)` and `(c)` show $2\ \mathrm{s}$ loudness envelopes so interference suppression and double-talk protection stand out:

- **(a) Two-mic alignment and averaging**: Compensating the 3-sample arrival offset before averaging pulls the orange output onto the green target and trims noise spikes. Listen: [delayed reference](../codes/chapters/ch01/audio/spatial_reference.wav) | [single-mic input](../codes/chapters/ch01/audio/spatial_mic1.wav) | [aligned average output](../codes/chapters/ch01/audio/spatial_aligned.wav).
- **(b) AEC echo cancellation and double-talk freeze**: Over $0$–$1.2\ \mathrm{s}$, far-end echo drops rapidly; when near-end speech enters during the shaded $1.2$–$1.8\ \mathrm{s}$ window, adaptation freezes to protect the near-end voice. Listen: [clean near-end reference](../codes/chapters/ch06/audio/aec_near.wav) | [microphone mixture](../codes/chapters/ch06/audio/aec_microphone.wav) | [double-talk frozen residual](../codes/chapters/ch06/audio/aec_frozen.wav).
- **(c) Gated GSC adaptive beamformer**: During the $0$–$0.5\ \mathrm{s}$ interferer-only window, the auxiliary branch learns a spatial null; once target speech starts over $0.6$–$2.0\ \mathrm{s}$, weights freeze to avoid self-cancellation ([Chapter 5 §5.6](05_beamforming.md#sec-5-6)). Listen: [target reference](../codes/chapters/ch05/audio/gsc_reference.wav) | [array input with interference](../codes/chapters/ch05/audio/gsc_array.wav) | [gated GSC output](../codes/chapters/ch05/audio/gsc_gate_frozen.wav).

> **Scope & Reproduction Note**: Figure 29 clips come from deterministic models exported with a shared gain per group so each mechanism stays cleanly isolated. For real-room acoustics, compare them with the Real-Audio Clinic, the 15-mic LOCATA recordings, and the 16-mic DEMAND outdoor recording.

---

## 9. Frequently Asked Questions

**What if images do not display?**

Keep the repository folder structure intact and open Markdown files inside the workspace. Figures use relative paths, so copying a single Markdown file elsewhere breaks image links.

**Must I finish Chapter 0 before starting Chapter 1?**

No. Chapter 0 serves as an on-demand math warm-up and lookup page. Beginners can move straight from the [Quick-Start (`00a`)](00a_quickstart.md) into [Chapter 1](01_problem-definition.md), clicking back to [Chapter 0](00_math-foundations.md) or the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m01) whenever an unfamiliar tool appears.

**What if a derivation feels hard to follow?**

Start with the companion figure, browser lab, or pure-NumPy micro-toy to see the physical picture before tracing the algebra. Look up symbols in [Appendix A](16_appendix-symbols-math.md), full proofs in [`deep-dives_en/math-toolbox.md`](../deep-dives_en/math-toolbox.md#card-m01), and all 360 solutions in [`solutions/README_EN.md`](../solutions/README_EN.md).

**Can metric numbers from different experiments be compared directly?**

Not when aperture, microphone count, reverberation time, input SNR, or scoring definitions differ. Fair comparisons require the exact same test split, multichannel input, preprocessing, and evaluation script.

---

## Appendix: Next-Steps Checklist

- [ ] Study Figures 181 and 182, explore the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en), and complete the [Quick-Start (`00a`)](00a_quickstart.md) two-mic experiment.
- [ ] Run `micro_toys/toy01_two_mic_align.py` and `--break wrong_sign` in your terminal to experience `+3 dB` alignment gain versus polarity cancellation.
- [ ] Jump straight into [Chapter 1](01_problem-definition.md), checking [Chapter 0 §0.1](00_math-foundations.md#sec-0-1) as needed, and solve [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02) by hand.
- [ ] Follow your chosen Section 5 route through the core backbone of Chapters 2–10, pairing each chapter with its browser lab and micro-toy.
- [ ] Read any relevant special topics (Chapters 12–15), then finish with [Chapter 11](11_selection-guide.md) to draft a testable product specification.
- [ ] Bookmark the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md) and the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#sec-1-1) for ongoing debugging and frontier tracking.

---

> 📄 Page Info: 4 figures (Figs. 29, 128, 181, 182) | Next: [Quick-Start: 15-Minute Two-Mic Boot Camp](00a_quickstart.md) | [On-Demand Math Warm-Up (Ch. 0)](00_math-foundations.md) | [Chapter 1: Problem Definition](01_problem-definition.md)
