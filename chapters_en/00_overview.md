# Microphone Array Signal Processing Tutorial · Overview & Navigation

🌐 [简体中文](../chapters/00_overview.md) ｜ **English**

When two microphones hear the same sound, which one receives it first? Measuring that arrival-time difference lets you estimate direction and align both waveforms to cut noise. Starting from this everyday physical cue, the book progresses through simultaneous talkers, loudspeaker echo, room reverberation, modern neural speech front ends, and real-time hardware limits on clocks, latency, quantization, and power.

- **Hands-on start from scratch**: Audition the [7 offline real-audio browser labs](../assets/readme/lab/README_EN.md), spend 15 minutes in the [Two-Mic Boot Camp (`00a_quickstart.md`)](00a_quickstart.md) with real 4-mic recordings, then move into [Chapter 1](01_problem-definition.md) while keeping [Chapter 0 Core Math Warm-Up](00_math-foundations.md) at hand as an on-demand reference.
- **Jump by algorithm**: Use Section 1 to go directly to [localization](04_doa-estimation.md), [beamforming](05_beamforming.md), [echo cancellation](06_aec.md), [dereverberation](07_wpe-dereverberation.md), [speech separation](08_speech-separation.md), or [source tracking](09_source-tracking.md).
- **Deploy and debug**: Head straight to [Chapter 10 Real-Time Engineering & Edge Deployment](10_engineering-practice.md#sec-10-1), the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md), and the capstone selection guide in [Chapter 11](11_selection-guide.md).

---

## 1. What Kind of Tutorial This Is

The book follows one progressive arc: start with real multi-mic recordings to build acoustic intuition, construct the sound-field and array geometry foundation, master six core tasks across both classical DSP and modern neural tracks, and finish with real-time edge deployment, lab certification, specialized array form factors, and system selection.

```text
+-------------------------------------------------------------------------+
| Quick-Start 00a (15-Min Real-Mic Camp) <-- On-Demand --> Chapter 0 (00) |
|   LOCATA 4-Mic Clinic / toy01 --mode real / 7 Labs   4 Core Math Blocks |
+------------------------------------+------------------------------------+
                                     v
+-------------------------------------------------------------------------+
| Part I · Acoustic Field & Array Geometry Foundations (Ch. 01–03)        |
|   Ch01 Problem & Binaural -> Ch02 Sound Field/RIR/STFT -> Ch03 Geometry |
+------------------------------------+------------------------------------+
                                     v
+-------------------------------------------------------------------------+
| Part II · Classical DSP + Modern Neural Six Core Tasks (Ch. 04–09)      |
|   Ch04 DOA/3D SELD -> Ch05 Beamforming/Neural -> Ch06 AEC3/Neural AEC   |
|   Ch07 WPE/Generative Derev -> Ch08 BSS/Neural/CSS -> Ch09 Tracking     |
+------------------------------------+------------------------------------+
                                     v
+-------------------------------------------------------------------------+
| Part III · Edge Deployment, Certification & 9 Systems (Ch. 10–11)       |
|   Ch10 Clocks/SRO/Quantization/Eval -> Ch11 Industrial Selection Guide  |
+------------------------------------+------------------------------------+
                                     v
+-------------------------------------------------------------------------+
| Part IV · Specialized Arrays & Speech LLM Front Ends (Ch. 12–15)        |
|   Ch12 Imaging | Ch13 Distributed | Ch14 Spatial/Wearable | Ch15 TSE/LLM|
+------------------------------------+------------------------------------+
                                     v
+-------------------------------------------------------------------------+
| Unified Appendices & Desk Reference (Ch. 16–18)                         |
|   Ch16 App A Symbols N1–N10 -> Ch17 App B Triage -> Ch18 App C Adv Math |
+-------------------------------------------------------------------------+
```

Ground that roadmap in a familiar acoustic scene. You speak to a smart speaker from 3 meters away while wall reflections, loudspeaker playback, and a nearby television or competing talker all hit the microphones at once. Figure 181 maps this living-room sound field onto the six core front-end modules (on narrow screens, [open Figure 181 full size](../figures_en/fig181_living_room_pipeline_overview.png)):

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

To isolate timeless principles, heavy proofs, exercise answers, and fast-moving hardware specs, the book uses a **four-layer half-life architecture** paired with interactive web pages and a portable three-volume PDF set (volume contents match the PDF builder specification verbatim):

| Layer & Print Volume | Repository Path | Contents and How to Use It |
|---|---|---|
| **Layer 1 · Core Textbook Backbone (Vols. 1 & 2; Appendices in Vol. 3)** | `chapters_en/` (21 files) | **Vol. 1 (Foundations & Core Tasks)**: Overview, Quick-Start, on-demand Math Warm-Up (Ch. 0), and Chapters 1–9 (12 files).<br>**Vol. 2 (Real-Time Engineering, Topics & Selection)**: Chapters 10–15 in numerical order—Chapter 10 Real-Time Engineering, Chapter 11 Summary & Selection Guide, and Chapters 12–15 Special Topics (6 files; revisiting Chapter 11 after the special topics ties the whole system together). Appendices A–C (3 files) are bound into Vol. 3 as reference sheets. |
| **Layer 2 · Deep Dives & Math First-Aid** | [`../deep-dives_en/README.md`](../deep-dives_en/README.md) | 18 chapter-indexed math cards ([`math-toolbox.md`](../deep-dives_en/math-toolbox.md#card-m01)) plus long-form manuals on AEC, DOA/beamforming, and separation/tracking. Consult on demand without stalling the main track. |
| **Layer 3 · Standalone Solutions & Triage (Vol. 3)** | [`../solutions/README_EN.md`](../solutions/README_EN.md) | Vol. 3 binds all **360 exercise solutions** (`E00-01`–`E17-13`) together with [Appendices A](16_appendix-symbols-math.md), [B](17_appendix-guide.md), and [C](18_appendix-advanced-math.md), paired online with the ear-first [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md). Chapters keep only problem statements and collapsible hints. |
| **Layer 4 · Living Ecosystem Yearbook (Web Only)** | [`../ecosystem/README_EN.md`](../ecosystem/README_EN.md) | Quarterly updates on benchmark challenges, audio chips, industrial BOMs, current standards, and governance for upstream open-source repos. Excluded from print PDFs. |

Three **offline interactive and real-audio infrastructures** reinforce the textbook locally:

- **18 Pure-NumPy Micro-Toys** ([`../micro_toys/README_EN.md`](../micro_toys/README_EN.md), `toy01`–`toy18`): cover two-mic alignment, conjugate steering, aliasing, GCC-PHAT, MUSIC, WNG-constrained MVDR, AEC, WPE, ICA/uPIT, tracking, real-time killers, near-field bubbles, acoustic imaging CLEAN-SC, distributed DANSE+SRO, causal streaming caches, and flow-matching ODEs—all runnable on real physical WAV recordings with `--break` fault injection.
- **7 Offline Real-Audio Browser Labs** ([`../assets/readme/lab/README_EN.md`](../assets/readme/lab/README_EN.md)): zero external CDN dependencies, powered by 23 offline scenes and 27 genuine 16 kHz multichannel WAV recordings plus flagship paper official demos across beamforming, DOA, AEC, WPE, separation, tracking, and end-to-end pipelines.
- **16-Group, 66-Clip Zero-Oracle Real-Audio Listening Clinic** ([`../assets/real_audio_clinic_v3/`](../assets/real_audio_clinic_v3/)): anchored entirely to open physical recordings (LOCATA, DEMAND, STARSS23, LibriWASN, RealMAN, Vibravox, AEC-Challenge, SADIE II, Pyramic, DREGON) and 13 flagship paper demo sets, documented in the [Metric & Checksum Manifest](../assets/real_audio_clinic_v3/MANIFEST.json) and [Provenance Notice](../assets/real_audio_clinic_v3/NOTICE.txt). The earlier baseline comparison archive remains at [`assets/real_audio_clinic/`](../assets/real_audio_clinic/) for compatibility.

All chapters use one three-tier marking scheme. **Unmarked sections** form the core track for a first pass. **`[★★ Advanced]`** marks algorithmic variants you can consult as needed. **`[★★★ Specialized]`** pairs with [Appendix C](18_appendix-advanced-math.md) for on-demand depth. Here are all 21 documents:

| No. | File | Level & Role | Key Focus |
|---|---|---|---|
| Overview | `00_overview.md` (this page) | Introductory | Book roadmap, three-view guide, four-layer design, real-audio hub & three tracks |
| Quick-Start | `00a_quickstart.md` | Introductory | 15-minute real multi-mic camp, LOCATA G01 clinic, `toy01 --mode real` & `array-lab` |
| Chapter 0 | `00_math-foundations.md` | On-Demand Warm-Up | Four core multichannel math blocks (phasors, inner products/covariance, SVD/Rayleigh, DFT/STFT) & 16 exercises |
| Chapter 1 | `01_problem-definition.md` | Introductory | Far-field tasks, MEMS hardware chain, dB & SNR, 4-mic `+6 dB` gain & binaural cues |
| Chapter 2 | `02_basics-signal-model.md` | Intermediate | Delays & conjugate steering inner products, RIR & STFT, covariance & beampatterns |
| Chapter 3 | `03_array-geometry.md` | Intermediate | Six geometry families, spatial aliasing grating lobes, coarrays & hardware calibration |
| Chapter 4 | `04_doa-estimation.md` | Advanced | TDOA, spatial scanning, subspaces & bounds, bridging to neural DOA and 3D SELD |
| Chapter 5 | `05_beamforming.md` | Advanced | DSB, superdirective, MVDR/LCMV & GSC, bridging to differentiable mask and neural spatial filtering |
| Chapter 6 | `06_aec.md` | Advanced | Partitioned frequency-domain AEC, WebRTC AEC3 state machine, double-talk freeze & neural full-duplex AEC |
| Chapter 7 | `07_wpe-dereverberation.md` | Intermediate | Delayed linear prediction, batch & online WPE, guard-delay bounds & neural/generative dereverberation |
| Chapter 8 | `08_speech-separation.md` | Advanced | Permutation ambiguity & BSS, GSS, discriminative & generative neural separation & streaming CSS |
| Chapter 9 | `09_source-tracking.md` | Advanced | Kalman & particle filters, multi-target association, circular mean, track lifecycle & neural/AV tracking |
| Chapter 10 | `10_engineering-practice.md` | Intermediate | Master cascade, clock sync & SRO, fixed-point & edge neural quantization, lab certification & evaluation |
| Chapter 11 | `11_selection-guide.md` | Capstone Selection | Hard-constraint funnel, Pareto trade-offs, nine industrial terminal schemes & testable specs |
| Chapter 12 | `12_acoustic-imaging.md` | Special Topic I | Acoustic cameras, CSM, diagonal removal, DAMAS/CLEAN-SC deconvolution & metrology |
| Chapter 13 | `13_distributed-enhancement.md` | Special Topic II | Bandwidth-limited wireless arrays (DANSE), compressed broadcasts, async SRO & packet loss |
| Chapter 14 | `14_spatial-wearable-arrays.md` | Special Topic III | Ambisonics & binaural rendering, wearable micro-arrays, air+bone fusion & hear-through comb limits |
| Chapter 15 | `15_target-extraction-diarization.md` | Special Topic IV | Conditioned target extraction (TSE), near-field bubbles, diarization, AV cues & speech LLM front ends |
| Appendix A | `16_appendix-symbols-math.md` | Reference | Unified symbol charter `N1–N10`, bilingual glossary & numerical pitfall exercises |
| Appendix B | `17_appendix-guide.md` | Reference | Literature & challenge map, troubleshooting table, formula card & capstones |
| Appendix C | `18_appendix-advanced-math.md` | Advanced Reference | Gate 3 toolbox ($\mathrm{SO}(3)$, $z$-domain polyphase, tensors/Schur, convex/MM, EM & spherical harmonics) |

> **How to use [Chapter 11: Summary & Selection Guide](11_selection-guide.md)?** Chapter 11 synthesizes the core algorithms (Chapters 1–9), real-time deployment and certification (Chapter 10), and four form-factor topics (Chapters 12–15) into unified Pareto trade-offs and acceptance thresholds. Studying it as a capstone turns individual modules into a complete product spec, while architects can also skim [§11.1–§11.2](11_selection-guide.md#sec-11-1) early to frame system limits.

---

## 3. Chapter Summaries and Learning Objectives

### [00a · Quick-Start: 15-Minute Two-Mic Boot Camp](00a_quickstart.md)

Audition the 7 offline real-audio browser labs and genuine LOCATA 4-mic **G01** recordings. Use the "$3.4\ \mathrm{cm} \approx 100\ \mu\mathrm{s}$" ruler shortcut and an integer noise tally to understand alignment gain, then run 15 lines of pure NumPy and `toy01 --mode real` on physical WAV audio.

### [00 · On-Demand Math Warm-Up & Book-Wide Math Index](00_math-foundations.md)

Organized around four core mathematical warm-up blocks for multichannel arrays—complex phasors and Euler's formula, inner products/projections and Hermitian covariance, eigendecomposition/SVD and generalized Rayleigh quotients, and DFT/STFT with the convolution theorem—paired with tiny hand-calculable toy examples, a lookup table, and 16 self-contained exercises.

### [01 · Problem Definition and Binaural Inspiration](01_problem-definition.md)

Starts from a far-field living-room scene to connect MEMS microphone chains, power, decibels, SNR, and four-mic `+6 dB` gain. Links human interaural time, level, and pinna cues directly to array signal processing.

### [02 · Basics: What Happens When Sound Reaches an Array](02_basics-signal-model.md)

Builds the shared physical and mathematical model: how delays turn into steering vectors (and why conjugation is essential), how wall reflections create room impulse responses (RIRs), and how STFT spatial covariance shapes beampatterns.

### [03 · Array Geometry](03_array-geometry.md)

Compares linear, circular, planar, spherical, and sparse coarrays. Explains aperture resolution, front–back mirror ambiguity, spatial-aliasing grating lobes, wideband disambiguation, and array calibration so you can match geometry to product enclosures.

### [04 · Sound Source Localization (DOA Estimation)](04_doa-estimation.md)

Moves from cross-correlation TDOA, spatial scanning, high-resolution subspaces, wideband focusing, and precision bounds to modern neural DOA and 3D semantic acoustic event localization and detection (SELD).

### [05 · Beamforming](05_beamforming.md)

Develops delay-and-sum, superdirective and differential designs, adaptive nulling (MVDR/LCMV), diagonal loading, and GSC, then extends into differentiable mask beamformers and all-neural spatial-spectral filtering.

### [06 · Acoustic Echo Cancellation (AEC)](06_aec.md)

Connects playback reference taps, partitioned block frequency-domain adaptive filtering, WebRTC dual-filter state machines, double-talk freeze, nonlinear ceilings, and modern neural/hybrid full-duplex AEC. Subband, APA, and frequency-domain Kalman proofs link on demand to the [AEC Advanced Filters Manual](../deep-dives_en/aec-advanced-filters.md#sec-2-1).

### [07 · Dereverberation (WPE)](07_wpe-dereverberation.md)

Explains blind dereverberation via Weighted Prediction Error (WPE): skipping a guard delay to predict and subtract late reverberation tails while preserving direct speech and early reflections, contrasted with neural and generative dereverberation boundaries.

### [08 · Speech Separation](08_speech-separation.md)

Organizes overlapping-speech separation across statistical blind separation (ICA/AuxIVA/ILRMA), activity-guided source separation (GSS), discriminative and generative neural separation, and streaming long-meeting CSS.

### [09 · Source Tracking](09_source-tracking.md)

Builds from the Kalman predict–gate–update loop to particle filters, circular angle averaging, multi-target data association, track-lifecycle state machines, and neural/audiovisual tracking for adaptive beamformers.

### [10 · Engineering Implementation, Evaluation, and Industrial Practice](10_engineering-practice.md)

Establishes the authoritative front-end cascade and audits end-to-end latency, clock synchronization and sampling-rate offset (SRO), fixed-point headroom, dead-mic fallback, edge neural quantization and causal caching, plus lab certification and evaluation protocols.

### [11 · Summary and Selection Guide (Capstone Selection)](11_selection-guide.md)

Acts as a product decision handbook: filter infeasible options with hard latency, memory, and power bounds, then balance suppression, fidelity, and robustness across nine industrial terminal architectures to draft testable specs.

### [12 · Special Topic I: Acoustic Imaging and Noise Source Diagnostics](12_acoustic-imaging.md)

Designed for industrial noise diagnostics and aeroacoustics (best after Chapters 2, 3, and 5). Moves from cross-spectral matrices and diagonal removal to DAMAS and CLEAN-SC deconvolved maps while clarifying calibration and sound-power metrology.

### [13 · Special Topic II: Distributed Microphone Collaborative Enhancement](13_distributed-enhancement.md)

Designed for bandwidth-limited wireless sensor networks (best after Chapters 2, 5, and 10). Derives when compressed node broadcasts match centralized filtering (DANSE), then analyzes alternating convergence, link quantization, asynchronous clock skew, and packet-loss fallback.

### [14 · Special Topic III: Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays](14_spatial-wearable-arrays.md)

Designed for Ambisonics, smart glasses, earbuds, and hearing aids (best after Chapters 1, 2, and 5). Covers first-order Ambisonic rotation, binaural matching on irregular micro-arrays, air+bone own-voice fusion, and hear-through comb-filtering limits.

### [15 · Special Topic IV: Conditioned Target Speaker Extraction, Multichannel Diarization, and Far-Field Multimodal Front Ends](15_target-extraction-diarization.md)

Designed for personalized voice pickup, meeting transcription, and full-duplex speech LLM front ends (best after Chapters 2, 5, and 8). Integrates voiceprints, near-field distance bubbles, speaker diarization, visual lip cues, and low-latency barge-in boundaries.

### [16 · Appendix A: Symbols, Terminology, and Mathematics](16_appendix-symbols-math.md)

A single desk reference unifying the `N1–N10` symbol charter, a bilingual glossary, and 15 numerical-pitfall verification exercises for quick lookup while reading.

### [17 · Appendix B: Learning Paths, Domain Map, Frontiers, Troubleshooting, Exercises, and Reproduction](17_appendix-guide.md)

Gathers classic textbooks, benchmark challenges, a symptom-to-fix troubleshooting table, a core formula card, 13 capstone coding labs, and figure reproduction notes.

### [18 · Appendix C: Advanced Math Toolbox (Gate 3 On Demand)](18_appendix-advanced-math.md)

Collects **Gate 3** specialized math (§18.1–§18.6): four-frame 3D coordinates and $\mathrm{SO}(3)$, $z$-domain polyphase banks, tensors and Schur complements, convex/MM optimization, EM/Hungarian assignment, and spherical harmonics. Complements the [Unified Math First-Aid Toolbox](../deep-dives_en/math-toolbox.md#card-m13) for special topics.

---

## 4. Reading Pace & On-Demand Math Rhythm

After completing the real 4-mic clinic and two-mic lab in the [Quick-Start (`00a`)](00a_quickstart.md), follow a steady **"stay on the acoustic track, warm up math on demand"** rhythm, using [Chapter 0's four core math blocks](00_math-foundations.md) as a workbench right beside the main chapters:

1. **Part I · Sound Field & Geometry (Chapters 1–3, paired with [§0.1–§0.2](00_math-foundations.md#sec-0-1))**: Build multi-mic gain, MEMS hardware chain, and binaural intuition in [Chapter 1](01_problem-definition.md), checking Chapter 0's phasor, conjugate inner-product, and STFT cards whenever needed across [Chapters 2–3](02_basics-signal-model.md).
2. **Part II · Classical + Neural Core Tasks (Chapters 4–9, paired with [§0.3–§0.5](00_math-foundations.md#sec-0-3))**: Read unmarked core sections alongside each chapter's offline real-audio lab, micro-toys, and 16-group listening clinic. Pull [Math Toolbox](../deep-dives_en/math-toolbox.md#card-m01) cards `M-01`–`M-12` when you want full SVD, Woodbury, Wirtinger, or Kalman proofs.
3. **Part III · Real-Time Edge Deployment & Certification (Chapters 10–11)**: Read [Chapter 10](10_engineering-practice.md) for clocks, SRO, fixed-point quantization, and lab certification, paired with the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md).
4. **Part IV · Specialized Topics & Capstone Review (Chapters 12–15 → Revisit Chapter 11)**: Choose form-factor topics matching your target product, consult [Appendix C](18_appendix-advanced-math.md) (`M-13`–`M-18`) on demand, and finish with [Chapter 11](11_selection-guide.md) to lock in Pareto trade-offs and acceptance specs.

---

## 5. Master Study Roadmap (Three Tailored Routes)

This section and Figure 128 serve as the single source of truth for all study tracks in the book. Inspect Figure 128 to see how on-demand math checkpoints support three focused tracks (on narrow screens, [open Figure 128 full size](../figures_en/fig128_book_roadmap_tracks.png)):

![Figure 128: Four on-demand math gates and three tailored study routes](../figures_en/fig128_book_roadmap_tracks.png)

Figure 128 aligns the on-demand math checkpoints across the top with three non-overlapping learner tracks across the bottom. Use the quick chooser below to pick your track, then follow its dedicated step-by-step syllabus directly underneath:

| Study Track | Detailed Syllabus | Audience & Time Budget | Core Outcome |
|---|---|---|---|
| **Zero-Foundation Hands-On Track** | Path A | Newcomers, PMs, interview prep<br>**~6 hours** | Audition real 4-mic alignment, run two-mic scripts & fault tests, and grasp physical limits and product constraints |
| **Speech Algorithm & Deep Learning R&D Track** | Path B | Audio/ML researchers & graduate courses<br>**~4 weeks** | Master both classical DSP and modern neural/generative front ends across DOA, beamforming, AEC, dereverberation, separation, tracking, and TSE/LLM |
| **Embedded Hardware & Production Delivery Track** | Path C | Embedded DSP, acoustic-hardware & specialist engineers<br>**Project-driven / extended** | Own hardware capture chains, SRO clocks, fixed-point/edge quantization, lab certification, nine industrial designs, and specialized arrays |

### Path A: Weekend Intuition Sprint (~6 Hours)

This is the **Zero-Foundation Hands-On Track**, building physical intuition through ears and terminal code first:

1. Study Figures 181 and 182 on this page, complete the 15-minute [Quick-Start (`00a`)](00a_quickstart.md) with LOCATA 4-mic **G01** and `toy01 --mode real`, and audition the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en).
2. Review the `+3/+6 dB` and phasor warm-up cards in [Chapter 0 §0.1](00_math-foundations.md#sec-0-1), read [Chapter 1](01_problem-definition.md), and solve [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02) (check against [Vol. 3 Solutions](../solutions_en/exercises/ch01.md#e01-01)).
3. Skim requirements and hard constraints in [Chapter 11 §11.1–§11.2](11_selection-guide.md#sec-11-1), and bookmark the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md).

### Path B: Core Algorithm Engineer (~4 Weeks)

This is the **Speech Algorithm & Deep Learning R&D Track**, uniting classical array physics with modern neural and generative front ends:

1. **Week 1 (Modeling & Geometry)**: Read [Chapters 1–3](01_problem-definition.md) alongside [Chapter 0 §0.1–§0.3](00_math-foundations.md#sec-0-1), and run `toy01`–`toy03` in real-audio mode to lock down conjugate steering, STFT reconstruction, and spatial aliasing.
2. **Week 2 (Localization & Beamforming Dual Track)**: Read [Chapters 4–5](04_doa-estimation.md) across classical and neural SELD/spatial filtering with `doa-lab`, `array-lab`, clinic groups `G04-DOA`/`G04-BF`, `toy04`–`toy06`, and `toy15` (WNG-constrained MVDR).
3. **Week 3 (Echo, Dereverberation, Separation & Tracking Dual Track)**: Read [Chapters 6–9](06_aec.md) alongside `aec-lab`, `wpe-lab`, `separation-lab`, `tracking-lab`, clinic groups `G05`–`G08`, `toy07`–`toy10`, `toy16` (uPIT & silence loss), and `toy18` (flow-matching ODE). Pull [`deep-dives_en/`](../deep-dives_en/README.md) whenever you want full derivations.
4. **Week 4 (TSE, Speech LLM Front Ends & Fair Baselines)**: Read [Chapter 15](15_target-extraction-diarization.md) (with `toy12` and clinic `G12`/`G15`) plus [Chapter 10 evaluation and causal caching](10_engineering-practice.md#sec-10-5) (`toy17`). Freeze verified pure-NumPy analytical baselines in `codes/chapters/` before iterating on neural models.

### Path C: Frontier Research & Full Mastery (Extended Study)

This is the **Embedded Hardware & Production Delivery Track (plus Frontier Specialty Mastery)**, centered on real-time hardware budgets, certification, and specialized form factors:

1. **Real-Time Architecture & Hardware Limits**: Prioritize [Chapter 3 calibration](03_array-geometry.md), [Chapter 6 real-time AEC](06_aec.md), and all of [Chapter 10](10_engineering-practice.md), running `pipeline-lab`, `toy11` (three real-time killers), `toy17` (strict causal streaming cache), and clinic groups `G09`/`G14`.
2. **Nine Industrial Architectures & Triage**: Master [Chapter 11](11_selection-guide.md) across all terminal form factors, pairing the [Symptom Triage Card](../solutions_en/cheatsheets/symptom_troubleshooting.md) with [Appendix B §17.4](17_appendix-guide.md#sec-17-4) to trace audio defects back to clocks, hardware, or algorithms.
3. **Specialized Form Factors & Source Codebases**: Pick [Chapter 12 Acoustic Imaging](12_acoustic-imaging.md) (`toy13`, `G13`), [Chapter 13 Distributed Wireless](13_distributed-enhancement.md) (`toy14`, `G10`), or [Chapter 14 Spatial/Wearable Arrays](14_spatial-wearable-arrays.md) (`G11`). Consult [Appendix C](18_appendix-advanced-math.md), the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#sec-1-1), and the 6 [source research manuals](../codes/chapters/ch00/research_en/README.md) to track current challenges and open-source implementations.

---

## 6. Figure Map: Overview of All 220 Numbered Figures

The textbook provides **220 script-generated numbered figures**: classical numerical and conceptual figures (`Figs. 1–126`) and native bilingual pedagogical intuition figures (`Figs. 127–220`), plus 1 supplementary room-simulation figure in Appendix B.

| Document | Main Figure Ranges | Visual Themes & What to Inspect |
|---|---|---|
| Overview `00_overview.md` | Figs. 29, 128, 181–182 | Living-room six-module map, waveform/spectrogram/beampattern guide, three routes & synthetic audio |
| Quick-Start `00a_quickstart.md` | Figs. 127, 183 | Two-mic alignment comic, plane-wave TDOA geometry, GCC-PHAT peak & wideband gain (plus G01 real-recording plots) |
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
| Chapter 11 `11_selection-guide.md` | Figs. 41–42, 59, 74, 108, 161–162 | Selection tree, meeting WER protocols, device constraint funnel, Pareto fronts & evidence checks |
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

Running starter micro-toys requires only Python and `numpy`. Launch synthetic baseline, real physical WAV alignment, and fault injection in three lines:

```bash
python3 micro_toys/toy01_two_mic_align.py --en
python3 micro_toys/toy01_two_mic_align.py --mode real --en
python3 micro_toys/toy01_two_mic_align.py --break wrong_sign --en
```

To run all 360 standard exercises, cross-chapter baselines, or the local HTTP `206` preview server (needed for offline browser lab WAV loading and audio scrubbing), build `.venv` using the [Quick-Start instructions](00a_quickstart.md). On Windows PowerShell, substitute `.\.venv\Scripts\python.exe` for `.venv/bin/python`. Run from the repository root:

```bash
.venv/bin/python -m codes.chapters.ch00.quickstart_two_mic --en
.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines
.venv/bin/python scripts/serve_site.py --lang en --open
```

All 38 exercise CLIs (39 bilingual `--en` entry points including `quickstart_two_mic`) accept `--list`, `--exercise <ID>`, `--en`, and `--json` across all 360 exercises (`E00-01`–`E17-13`), indexed in the [Code Directory Guide](../codes/chapters/README_EN.md). For offline reading, download the portable three-volume PDF set (Vol. 1: Foundations & Core Tasks, Vol. 2: Real-Time Engineering, Topics & Selection, Vol. 3: Solutions & Reference Cheatsheets) from the pinned tag [GitHub Releases · v2.1.0](https://github.com/nanless/microphone-array-tutorial/releases/tag/v2.1.0).

<a id="audio-assets"></a>

### Companion Audio & Listening Overview

The table below collects every real-audio and browser-lab resource. Lower playback volume before listening; per-manifest details appear in the [Code Directory Guide](../codes/chapters/README_EN.md) and the [Audio Experiment Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md):

| Listening & Interactive Resource | Scale | Contents & Direct Entry |
|---|---|---|
| **7 Offline Real-Audio Browser Labs** | 7 pages, 23 scenes, 27 real WAVs | [4-Mic Beam](../assets/readme/lab/array-lab.html?lang=en) · [DOA](../assets/readme/lab/doa-lab.html?lang=en) · [AEC](../assets/readme/lab/aec-lab.html?lang=en) · [WPE](../assets/readme/lab/wpe-lab.html?lang=en) · [Separation](../assets/readme/lab/separation-lab.html?lang=en) · [Tracking](../assets/readme/lab/tracking-lab.html?lang=en) · [Pipeline](../assets/readme/lab/pipeline-lab.html?lang=en) |
| **18 Pure-NumPy Micro-Toys** | 18 scripts (all real-WAV ready) | Cover DSP, imaging, distributed SRO, WNG-MVDR, uPIT, causal caches & flow matching ([`micro_toys/README_EN.md`](../micro_toys/README_EN.md)) |
| **16-Group, 66-Clip Zero-Oracle Clinic** | 16 groups, 66 WAVs + 66 plots | Anchored to LOCATA/DEMAND/STARSS23/LibriWASN/RealMAN/Vibravox/AEC-Challenge/SADIE II/Pyramic/DREGON + 13 paper demos ([Metric Manifest](../assets/real_audio_clinic_v3/MANIFEST.json) · [Provenance Notice](../assets/real_audio_clinic_v3/NOTICE.txt) · [Folder](../assets/real_audio_clinic_v3/)) |
| **Baseline / Compatibility & LOCATA 15-Mic** | 4 LOCATA + 53 baseline WAVs | 15-mic LOCATA two-talker demo ([level plot](../assets/readme/cases/locata/levels-en.svg)) and compatibility clinic archive ([notice](../assets/real_audio_clinic/NOTICE.txt) · [folder](../assets/real_audio_clinic/)) |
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

> **Scope & Reproduction Note**: Figure 29 clips come from deterministic models exported with a shared gain per group so each mechanism stays cleanly isolated. For real-room acoustics, compare them with the 16-group zero-Oracle Real-Audio Clinic, the 15-mic LOCATA recordings, and the 16-mic DEMAND outdoor recording.

---

## 9. Frequently Asked Questions

**What if images do not display?**

Keep the repository folder structure intact and open Markdown files inside the workspace. Figures use relative paths, so copying a single Markdown file elsewhere breaks image links.

**How should I use Chapter 0?**

Treat [Chapter 0](00_math-foundations.md) as a desk workbench of four core math warm-up blocks. You can spend 20 minutes walking through its tiny hand-calculable examples upfront, or head from the [Quick-Start (`00a`)](00a_quickstart.md) into [Chapter 1](01_problem-definition.md) and consult each Chapter 0 block whenever phasors, conjugate inner products, pre-whitening, SVD, or STFT arise.

**What if a derivation feels hard to follow?**

Start with the companion figure, offline browser lab, or pure-NumPy micro-toy (with `--mode real` on physical WAV audio) to see the physical picture before tracing the algebra. Look up symbols in [Appendix A](16_appendix-symbols-math.md), full proofs in [`deep-dives_en/math-toolbox.md`](../deep-dives_en/math-toolbox.md#card-m01), and all 360 solutions in [`solutions/README_EN.md`](../solutions/README_EN.md).

**Can metric numbers from different experiments be compared directly?**

Not when aperture, microphone count, reverberation time, input SNR, or scoring definitions differ. Fair comparisons require the exact same test split, multichannel input, preprocessing, and evaluation script.

---

## Appendix: Next-Steps Checklist

- [ ] Read the book roadmap, Figures 181 and 182, explore the [4-Mic Beamforming Lab](../assets/readme/lab/array-lab.html?lang=en), and audition LOCATA 4-mic **G01** in the [Quick-Start (`00a`)](00a_quickstart.md).
- [ ] Run `micro_toys/toy01_two_mic_align.py --mode real --en` and `--break wrong_sign --en` in your terminal to compare real-audio alignment gain against polarity cancellation.
- [ ] Enter [Chapter 1](01_problem-definition.md), using [Chapter 0](00_math-foundations.md)'s four math warm-up blocks as needed, and solve [E01-01](01_problem-definition.md#e01-01) and [E01-02](01_problem-definition.md#e01-02) by hand.
- [ ] Follow your chosen Section 5 study track through the core backbone, pairing each chapter with its offline real-audio lab, 18 micro-toys, and 16-group listening clinic.
- [ ] Read any relevant special topics (Chapters 12–15), then finish with [Chapter 11](11_selection-guide.md) to draft a testable product specification.
- [ ] Bookmark the [Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md) and the [Living Ecosystem Yearbook](../ecosystem/frontiers_EN.md#sec-1-1) for ongoing debugging and frontier tracking.

---

> 📄 Page Info: 4 figures (Figs. 29, 128, 181, 182) | Next: [Quick-Start: 15-Minute Two-Mic Boot Camp](00a_quickstart.md) | [Core Math Warm-Up (Ch. 0)](00_math-foundations.md) | [Chapter 1: Problem Definition](01_problem-definition.md)
