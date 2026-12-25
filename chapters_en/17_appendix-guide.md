🌐 [简体中文](../chapters/17_appendix-guide.md) ｜ **English**

> **Appendix B (Chapter 17) · Study Roadmap, Triage & Exercises** | [Overview](00_overview.md) | Previous: [Appendix A](16_appendix-symbols-math.md) | Next: [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## Chapter 17 · Appendix B: Learning Roadmap, Field Map, Debugging, Exercises, and Reproducibility

<a name="sec-17-1"></a>

### 17.1 Graduate Study Roadmap

If you are preparing for systematic research or engineering R&D in microphone array signal processing, there is no need to read every mathematical prerequisite up front. Start with the [15-Minute Quickstart Guide](00a_quickstart.md) for rapid hands-on intuition, then unlock **Gates 1A–2** on demand in [Chapter 0: Core Mathematical Foundations](00_math-foundations.md) to support the Chapters 1–11 core track.

Once you reach Extended Topics I–IV (Chapters 12–15) or advanced subsections, consult [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md) (**Gate 3**: coordinate frames, $z$-domain, $\mathrm{SO}(3)$, Khatri–Rao products, convex optimization, and spherical harmonics) on demand before moving to open-source baselines, public benchmarks, and real multi-channel hardware experiments.

Once comfortable with the main track, deepen your background with the classic literature and progressive experiments below:

1. **Foundational tutorials**: Van Veen & Buckley, [*Beamforming: A Versatile Approach to Spatial Filtering*](https://doi.org/10.1109/53.665), *IEEE ASSP Magazine* (1988); Krim & Viberg, [*Two Decades of Array Signal Processing Research: The Parametric Approach*](https://doi.org/10.1109/79.526899), *IEEE Signal Processing Magazine* (1996).
2. **Speech-focused surveys**: Kumatani, McDonough & Raj, [*Microphone Array Processing for Distant Speech Recognition: From Close-Talking Microphones to Far-Field Sensors*](https://doi.org/10.1109/MSP.2012.2205285), *IEEE Signal Processing Magazine* 29(6):127–140 (2012); Gannot et al., *A Consolidated Perspective on Multimicrophone Speech Enhancement and Source Separation*, *IEEE/ACM TASLP* (2017). Note that Kumatani et al. published a separate article sharing the same main title with the subtitle *Towards Real-World Deployment*; verify the subtitle when retrieving citations.
3. **Seminal papers**: Capon (1969), [Griffiths & Jim's GSC](https://doi.org/10.1109/TAP.1982.1142739) (1982), [Schmidt's MUSIC](https://doi.org/10.1109/TAP.1986.1143830) (1986), Roy & Kailath's ESPRIT (1989), Allen & Berkley's Image-Source Method (1979), [Nakatani et al.'s WPE](https://doi.org/10.1109/TASL.2010.2052251) (2010), and [Pal & Vaidyanathan's Nested Arrays](https://doi.org/10.1109/TSP.2010.2049264) (2010). Cross-check Fourier kernel signs, steering-vector conjugation, and normalization conventions against the corresponding chapters.
4. **Acoustic echo cancellation**: Hänsler & Schmidt, *Acoustic Echo and Noise Control* (Wiley, 2004); pair with recent ICASSP AEC Challenge overview papers.
5. **Deep learning approaches**: Chakrabarty & Habets, [*Multi-Speaker DOA Estimation Using Deep Convolutional Networks Trained With Noise Signals*](https://doi.org/10.1109/JSTSP.2019.2901664), *IEEE JSTSP* 13(1):8–21 (2019); Gu et al., *Towards Unified All-Neural Beamforming for Time and Frequency Domain Speech Separation*, *IEEE/ACM TASLP* 31:849–862 (2023, DOI `10.1109/TASLP.2022.3229261`).
6. **Progressive experimental sequence**: Introduce only one new factor at a time, retaining the deterministic output of each step as the control reference for the next.

    1. Run the NumPy-only pedagogical implementations under `codes/` (including `E00-01`–`E00-16` in [Chapter 0 §0.6.3](00_math-foundations.md#sec-0-6-3)), checking hand-worked examples, tensor shapes, and degenerate boundaries.
    2. Validate DSB, MVDR, MUSIC, and SRP-PHAT baselines using `pyroomacoustics` inside an isolated environment, logging room dimensions, coordinates, and random seeds.
    3. Reproduce the synthetic audio fixtures and numbered figures per §17.7 and check each figure's validity conditions against the text.
    4. Select a public corpus and version-pinned reference baseline for your task, auditing source-code licenses, model-checkpoint licenses, dataset terms, and scoring protocols separately.
    5. Measure processing latency, clock synchronization, and gain/phase calibration directly on multi-channel capture hardware; simulation metrics do not replace physical measurements.

The four extended special topics target specialized domains and can be studied selectively after their prerequisites: [Extended Topic I: Acoustic Imaging](12_acoustic-imaging.md) after Chapters 2, 3, and 5; [Extended Topic II: Distributed Enhancement](13_distributed-enhancement.md) after Chapters 2, 5, and 10; [Extended Topic III: Spatial Capture and Wearable Arrays](14_spatial-wearable-arrays.md) after Chapters 1, 2, and 5; and [Extended Topic IV: Conditional Target Extraction and Multi-Channel Diarization](15_target-extraction-diarization.md) after Chapters 5, 8, 9, and 10.

<a name="sec-17-2"></a>

### 17.2 Field Map: Textbooks, Conferences, Journals, and Challenges

This section surveys classic textbooks and monographs, public datasets and benchmarks, core open-source software libraries, core conferences, archival journals, public challenges, and key historical milestones across the field for rapid reference.

**Textbooks, monographs, and authoritative surveys**. Textbooks and monographs are ordered from accessible entry to advanced mathematical rigor, followed by two core surveys in the final row:

| Title and Authors | Scope and Reading Guidance |
|---|---|
| Benesty, Chen & Huang, *Microphone Array Signal Processing* (Springer, 2008) | Concise monograph systematically covering array signal models, DOA estimation, beamforming, and multi-channel speech enhancement |
| Loizou, *Speech Enhancement: Theory and Practice* (2nd ed., CRC Press, 2013) | Classic textbook on speech enhancement systematically covering spectral subtraction, statistical estimation, speech intelligibility, and objective evaluation metrics |
| Vary & Martin, *Digital Speech Transmission: Enhancement, Coding and Error Concealment* (Wiley, 2006) | Classic monograph on digital speech transmission and acoustic front-ends detailing noise PSD estimation, speech enhancement, and speech-coding co-design |
| Brandstein & Ward (eds.), *Microphone Arrays: Signal Processing Techniques and Applications* (Springer, 2001) | Classic edited volume with chapters authored by foundational researchers across each sub-topic |
| Tashev, *Sound Capture and Processing: Practical Approaches* (Wiley, 2009) | Engineering-oriented treatment of acoustic capture chains, transducer non-idealities, and real-time implementation trade-offs |
| Naylor & Gaubitch (eds.), *Speech Dereverberation* (Springer, 2010) | Foundational dereverberation monograph systematically covering room acoustic inverse filtering, MINT, spectral enhancement, and linear-prediction dereverberation; pairs with Chapter 7 |
| Doclo, Gannot, Moonen & Spriet, *Acoustic Beamforming for Hearing Aid Applications* (in *Handbook on Array Processing and Sensor Networks*, Wiley-IEEE Press, 2010, Ch. 9, pp. 269–302) | Classic chapter on hearing-aid and binaural Multichannel Wiener Filtering (MWF/SDW-MWF) and spatial cue preservation; pairs with [§5.5.1](05_beamforming.md#sec-5-5-1) and [Extended Topic III §14.7](14_spatial-wearable-arrays.md#sec-14-7) |
| Johnson & Dudgeon, *Array Signal Processing: Concepts and Techniques* (Prentice Hall, 1993) | Classic general array processing textbook unifying radar, sonar, and acoustic array fundamentals |
| Van Trees, *Optimum Array Processing: Part IV of Detection, Estimation, and Modulation Theory* (Wiley, 2002) | Exhaustive statistical derivation of optimum array processing and performance bounds; ideal for deep mathematical reference |
| Vincent, Virtanen & Gannot (eds.), *Audio Source Separation and Speech Enhancement* (Wiley, 2018) | Comprehensive modern synthesis of audio source separation and multi-channel speech enhancement |
| Rafaely, *Fundamentals of Spherical Array Processing* (Springer, 1st ed. 2015, DOI 10.1007/978-3-662-45664-4; 2nd ed. online 2018 / copyright 2019, DOI 10.1007/978-3-319-99561-8) | Definitive text on spherical arrays and spherical-harmonic beamforming; pairs directly with §5.8 and [Extended Topic III §14.2](14_spatial-wearable-arrays.md#sec-14-2) |
| Zotter & Frank, *Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality* (Springer, 2019, Open Access, DOI 10.1007/978-3-030-17207-7) | Thorough coverage of ACN/SN3D encoding, $\max\text{-}r_E$ energy-vector loudspeaker decoding, 3D rotations, and binaural rendering; pairs with [Extended Topic III](14_spatial-wearable-arrays.md) |
| Core surveys: Park et al., *A Review of Speaker Diarization: Recent Advances with Deep Learning* (*Computer Speech & Language* 72:101317, 2022, DOI 10.1016/j.csl.2021.101317); Žmolíková et al., *Neural Target Speech Extraction: An Overview* (*IEEE Signal Processing Magazine* 40(3):8–29, 2023, DOI 10.1109/MSP.2023.3240008) | Authoritative journal surveys on speaker diarization (clustering, EEND, TS-VAD, DER scoring) and neural target speaker extraction (voiceprint, spatial, and audio–visual conditioning); pair with [Chapter 8 §8.6](08_speech-separation.md#sec-8-6) and [Extended Topic IV](15_target-extraction-diarization.md) |

**Representative public datasets and benchmarks**. Always audit each subset's latest license agreement and official scoring scripts independently before experimental use:

| Dataset / Benchmark | Channels & Array Geometry | Data Source (Real / Simulated) | Core Tasks | Licensing & Evaluation Notes |
|---|---|---|---|---|
| **WHAM! / WHAMR!** | Mono / 2-channel | WSJ0 dry speech + real ambient noise (WHAMR! adds simulated reverberation) | Noisy and reverberant two-talker speech separation | Noise and mixing scripts mostly CC BY-NC 4.0; underlying WSJ0 requires separate LDC licensing |
| **LibriMix** | Mono / multi-channel extensions | LibriSpeech + WHAM! noise mixtures | General multi-speaker separation and enhancement | Open-source friendly (CC BY 4.0 / CC BY-NC 4.0); convenient for rapid baseline reproduction |
| **DNS Challenge (ICASSP)** | Primarily mono (some multichannel tracks) | Multilingual speech, environmental noise, and room responses | Real-time speech enhancement and personalized denoising | MIT code, original licenses for each corpus. Report development and blind test results separately. [Official licensing](https://github.com/microsoft/DNS-Challenge#dataset-licenses) |
| **DEMAND** | 16 synchronized microphone channels | Recorded environmental noise | Compare spatial denoising and microphone combinations | CC BY-SA 3.0. [Tutorial excerpt and attribution](../codes/chapters/ch02/real_audio/README.md) |
| **AEC Challenge (ICASSP)** | Mono microphone and far-end playback reference | Large-scale crowdsourced real-device captures + synthetic echo | Full-duplex acoustic echo cancellation and double-talk fidelity | MIT code. See the original terms for each data source. Three-input AECMOS works without a clean near-end reference. [Official licensing](https://github.com/microsoft/AEC-Challenge#dataset-licenses) |
| **AMI Meeting Corpus** | 8-mic tabletop UCA + close-talking headset mics + AV | Real conference-room natural multi-party discussions | Far-field multi-channel ASR, separation, and speaker diarization | CC BY 4.0; canonical real-overlap meeting benchmark reporting sa-WER / cpWER / DER |
| **AliMeeting / AISHELL-4** | 8-mic circular array (Mandarin meeting rooms) | Real multi-speaker Mandarin meeting recordings | Far-field multi-channel Mandarin ASR, overlap separation, and diarization | CC BY-SA 4.0 (baseline code mostly Apache-2.0; OpenSLR SLR111 / SLR119); high overlap ratios |
| **CHiME-3–8** | Tablet arrays, Kinects, and heterogeneous devices | Noisy environments, dinner parties and meetings, with simulated subsets on some tracks | Distant multichannel ASR | Protocols vary by edition. [CHiME-8 Task 1 DASR](https://www.chimechallenge.org/challenges/chime8/task1/submission) pools word counts within each scenario and averages tcpWER equally across four scenarios |
| **NOTSOFAR-1 (CHiME-8 Task 2)** | Multiple devices record each meeting, including single-channel devices, seven-channel arrays and close-talk references | Real meeting rooms | Each inference session uses one device: its single stream (SC) or the seven channels of the same array (MC). Close-talk recordings support annotation | CC BY 4.0. Average session tcpWER with equal weights; one session is one device recording one meeting. [Task rules](https://www.chimechallenge.org/challenges/chime8/task2/rules) |
| **CHiME-9 MCoRec / ECHI** | Panoramic audiovisual input for MCoRec; one multichannel wearable for ECHI | Recorded conversations | Conversation transcription and clustering / low-latency hearing enhancement | [MCoRec](https://www.chimechallenge.org/challenges/chime9/task1/rules) averages $(\mathrm{WER}+1-F_1)/2$ over speakers, using each speaker’s conversation-clustering $F_1$. [ECHI](https://www.chimechallenge.org/challenges/chime9/task2/rules) ranks systems by listening tests on the sum of three enhanced streams |
| **LibriCSS** | 7-mic circular tabletop array | Real conference-room re-recordings of LibriSpeech | Continuous Speech Separation (CSS, 0–40% overlap) | Official eval scripts MIT; audio re-recorded from CC BY 4.0 LibriSpeech (verify download bundle data terms separately); standard CSS benchmark in §8.6 and VarArray |
| **SMS-WSJ** | 6-mic circular array (8 kHz) | WSJ0/WSJ1 + simulated RIR and white noise | Multi-channel reverberant separation and enhancement | Simulation scripts MIT; WSJ0/WSJ1 require LDC license (evaluated by ArrayDPS in §17.3) |
| **REVERB Challenge** | 1 / 2 / 8-mic circular array | Measured meeting-room RIR simulations + real room captures | Single- / multi-channel dereverberation and far-field ASR | Observe licensing boundaries of underlying WSJCAM0 speech material |
| **SPEAR / EasyCom** | 6-mic AR glasses array + head pose & video | Real noisy restaurant conversations | Wearable head-mounted array speech enhancement and multimodal target extraction | CC BY-NC 4.0; original EasyCom multimodal corpus open-sourced by Meta |
| **Clarity Challenge (CEC / CPC)** | Multi-mic binaural hearing-aid arrays | Simulated domestic noise scenes + hearing-loss models | Hearing-aid enhancement and speech intelligibility prediction | Official challenge terms; aligns with [Extended Topic III](14_spatial-wearable-arrays.md) wearable arrays |
| **LOCATA** | 4/12/15/32-mic hearing-aid, tabletop, spherical, and robot arrays | Real reverberant indoor static and moving talker recordings | Multi-geometry DOA estimation and dynamic source tracking | ODC-By v1.0; accompanied by high-precision optical motion-capture ground truth |
| **Spatial-LibriSpeech** | 19-mic spherical array & FOA (650+ hours) | Realistic multi-room architectural acoustic rendering | Spatial DOA, $T_{60}$/DRR estimation, and spatial enhancement | Custom Apple dataset `LICENSE` in `ml-spatial-librispeech` (base LibriSpeech is CC BY 4.0); includes geometry and acoustic ground truth |
| **SonicSet** | Dynamic binaural and multi-mic array rendering | Moving-source simulation on Matterport3D / Habitat-sim | Moving-source 3D spatial audio understanding and separation | Open research terms via SonicSim; real architectural layouts |
| **Ego4D / Project Aria** | Multi-mic head-worn glasses array + synchronized egocentric video & IMU | Real everyday egocentric multimodal recordings | Egocentric source localization, target extraction, and interaction understanding | Requires signing official research data license agreements; includes natural head turns and own-voice speech |
| **STARSS23 (DCASE SELD)** | Four-channel FOA or MIC from the same 32-channel Eigenmike, plus 360° video | Real indoor scenes with multiple active events | Sound event localization, detection and distance estimation | FOA contains encoded spherical-harmonic components. MIC contains signals from four physical sensors in a nearly tetrahedral geometry. MIT license. [DCASE 2024 Task 3](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) |
| **URGENT Challenge** | Primarily mono (multi-rate, multi-degradation) | Multi-corpus real & synthetic degradations (reverb, clipping, bandwidth) | Universal Speech Enhancement (NeurIPS 2024 / Interspeech 2025 / ICASSP 2026) | Inherits component corpus licenses; included as a CHiME-10 track |

**Core open-source software and libraries**. Verify current source licenses and pretrained model checkpoint terms independently before deployment:

| Library | License | Core Capabilities & Chapters | Release & Maintenance Notes |
|---|---|---|---|
| `pyroomacoustics` | MIT | Image-source / ray-tracing room simulation & baseline DOA/BF (§2.4, §4, Problem 16) | PyPI `v0.10.1`; repo frozen room assets pinned to `v0.10.0` |
| `Acoular` | BSD-3-Clause | Acoustic imaging CSM, DAS, CLEAN-SC, DAMAS & calibration ([Topic I](12_acoustic-imaging.md)) | PyPI `v26.08` (calendar-versioned releases) |
| `doatools` | MIT | Array manifolds, difference coarrays (DA/SS), MUSIC/ESPRIT & sparse DOA (§3.3, §4) | Active Python library; verify input validation checks |
| `nara_wpe` | MIT | Reference NumPy/PyTorch multi-channel WPE blind dereverberation (§7) | Paderborn Univ. open-source reference |
| `pyfar` | MIT | Exponential sweeps, regularized deconvolution, filters & SOFA ecosystem (§2.4) | PyPI `v0.8.1` |
| `pb_bss` | MIT | Statistical spatial mixture tools: cACGMM, MVDR, GEV, BAN (§5.9, §8.4) | Paderborn Univ. open-source toolkit |
| `ESPnet` | Apache-2.0 | End-to-end ASR & `espnet_enh` multi-channel separation/CSS/GSS (§8, §17.3) | Hosts TF-GridNet & CHiME baselines; verify weights separately |
| `SpeechBrain` | Apache-2.0 | PyTorch toolkit for enhancement, separation, speaker & ASR (§8, §15) | Active community; verify pretrained model terms |
| `pyannote.audio` | MIT (code) | Neural speaker diarization, VAD & embedding pipelines ([Topic IV](15_target-extraction-diarization.md), §17.3) | `v4.1.0`; HF weights mostly CC BY 4.0 or gated commercial |
| `libmysofa` | BSD-3-Clause | Lightweight C reader & interpolator for AES69 SOFA HRTFs (§1.2.3, [Topic III](14_spatial-wearable-arrays.md)) | `v1.3.5`; interpolation contract audited in repo |
| WebRTC AEC3 | BSD-3-Clause + patent grant | Production real-time AEC3, NS & AGC C++ pipeline (§6.8) | Active `webrtc-audio-processing` v1.x/v2.x; distinct from unmaintained `py-webrtcvad` (use `Silero VAD` MIT for modern lightweight VAD) |

**Core conferences**: ICASSP (flagship annual IEEE Signal Processing conference), Interspeech (flagship annual speech science conference), WASPAA—the biennial IEEE Workshop on Applications of Signal Processing to Audio and Acoustics—IWAENC (International Workshop on Acoustic Signal Enhancement), HSCMA (Hands-free Speech Communications and Microphone Arrays), and DCASE Workshop (Detection and Classification of Acoustic Scenes and Events).

**Archival journals**: [IEEE Transactions on Audio, Speech and Language Processing](https://signalprocessingsociety.org/publications-resources/ieee-transactions-audio-speech-and-language-processing) (now abbreviated TASLPRO, the core journal of our discipline), *IEEE JSTSP* (special issues in signal processing), *JASA* (Journal of the Acoustical Society of America), and *Speech Communication*.

**Public benchmark challenges** offer an indispensable window into real-world acoustic edge cases and standardized evaluation protocols.

The CHiME series has long anchored far-field, multi-speaker, multi-channel speech research. [CHiME-9](https://www.chimechallenge.org/challenges/chime9/) featured two tracks: MCoRec (*Multi-Modal Context-aware Recognition*), covering multimodal context-aware multi-conversation transcription and conversation clustering, and ECHI (low-latency conversational hearing-aid enhancement).

The [CHiME-10 official task page](https://www.chimechallenge.org/challenges/chime10/index) announced three tracks—ECHI-2, URGENT, and SG-TSE (*Smart-Glasses Target Speech Extraction*)—with the [official schedule page](https://www.chimechallenge.org/challenges/chime10/dates) targeting February 4, 2027 for data/baseline release and August–September 2027 for submissions (verified November 11, 2026; check official announcements before entering).

DCASE 2026 closed submissions on June 15 and published results on July 1; Task 3 pivoted to Semantic Acoustic Imaging SELD, distinct from the 3D source distance estimation setup of DCASE 2024 Task 3. Verified October 5, 2026; see the [DCASE 2026 homepage](https://dcase.community/challenge2026/), [submission rules](https://dcase.community/challenge2026/submission), and [results announcement](https://dcase.community/articles/dcase2026-challenge-results-published).

Note specifically that [DCASE 2026 Task 3](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) requires jointly predicting sound-event class labels and spatial power maps scored by official image-matching and correlation metrics. Although DAS, DAMAS, and CMF in Chapter 12 produce spatial power maps under a specified propagation model, they include neither an acoustic event classifier nor challenge output formatting; if used as a front-end comparison baseline, report physical imaging residuals separately from downstream semantic challenge scores rather than equating a spatial power map or Chapter 12 internal residual to official leaderboard metrics.

Other landmark evaluations include the REVERB Dereverberation Challenge, the ICASSP DNS and AEC Challenges, and the concluded [SPEAR Challenge 2023](https://signalprocessingsociety.org/publications-resources/data-challenges/speech-enhancement-augmented-reality-spear-challenge-2023). SPEAR utilized a 6-microphone head-worn array to study speech enhancement in Augmented Reality (AR) scenes; see [Extended Topic III §14.5–§14.7](14_spatial-wearable-arrays.md#sec-14-5) for head-worn BSM/MagLS and interaural coherence preservation. Cite its specific edition year, mounting geometry, and evaluation rules rather than treating it as an ongoing general leaderboard.

**Historical timeline**. Microphone array processing largely traces the migration of narrowband radar, sonar, and seismic array theory into wideband reverberant rooms, progressively fusing with statistical learning:

| Era | Representative Milestone |
|---|---|
| 1940s–1960s | Foundations of radar and sonar array processing (Bartlett conventional beam scanning) |
| 1969 | Capon introduces Minimum Variance Distortionless spectral estimation (originally for seismic arrays) |
| 1972 | Frost formulates time-domain linearly constrained adaptive beamforming |
| 1979–1982 | Allen & Berkley introduce the rectangular room Image-Source Method; Griffiths & Jim formulate the Generalized Sidelobe Canceller (GSC) |
| 1985 | Flanagan et al. build digitally steerable large-aperture auditorium/teleconferencing microphone arrays |
| 1986–1989 | MUSIC (1986) and ESPRIT (1989) exploit subspace orthogonality for DOA estimation; practical resolution remains bounded by aperture, SNR, snapshots, and manifold mismatch |
| 1990s | Elko systematizes differential microphone arrays, entering directional hearing aids and desktop speakerphones |
| 2001–2008 | Monographs by Brandstein & Ward and Benesty et al. consolidate speech microphone array signal processing as a unified discipline |
| 2010 | Nakatani et al. introduce WPE blind dereverberation; Pal & Vaidyanathan formulate Nested Arrays |
| 2011 | First CHiME Challenge establishes open benchmarks for distant speech recognition and enhancement |
| 2014 | Smart speakers such as Amazon Echo popularize consumer far-field multi-microphone voice interaction (array counts and geometries evolve across hardware generations) |
| 2015–2018 | CHiME-3/4/5 establish TF-mask-guided statistical beamforming and Guided Source Separation (GSS) as dominant baselines |
| 2019–2024 | Deep DOA/SELD tracking (e.g., Shimada et al. ICASSP 2021 ACCDOA joint activity-direction vectors) and all-neural multi-channel front-ends flourish; CHiME-7/8 adopt foundation ASR back-ends; DCASE 2024 Task 3 benchmarks source distance estimation on STARSS23 |
| 2025–2026 | CHiME-9 tackles multi-session MCoRec and low-latency hearing-aid ECHI, followed in July 2026 by CHiME-10's three tasks; DCASE 2026 Task 3 pivots to semantic acoustic imaging and publishes results |

When searching literature, note that the [DCASE 2024 Task 3 specification](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) retains the dataset name STARSS23—the corpus year suffix does not increment with the challenge edition year.

<a name="sec-17-3"></a>

### 17.3 Snapshot of Research Frontiers (2024–)

This section connects the classical array models developed in earlier chapters to representative research directions from 2024 onward. Every citation links to the primary publication and public repository; for external neural systems, this monograph audits algorithmic assumptions and static API contracts only, without downloading model checkpoints or running deep neural inference locally, while exact pinned commits are recorded in [`SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json). Reported benchmark scores remain conditioned on each paper's exact corpus, implementation details, and scoring scripts.

The table below gives a quick overview of all nine research directions—their core problems, key ideas, and representative methods—before diving into each subsection:

| Research Direction | Core Problem | Key Idea | Representative Methods / Benchmarks |
|---|---|---|---|
| **Direction 1: Foundation ASR Back-Ends** | Single ASR decoders degrade in far-field reverb & overlap | Pair classical statistical beamforming/GSS front-ends with large pretrained ASR | Whisper, WavLM + GSS (CHiME-7/8) |
| **Direction 2: Array-Agnostic Systems** | Deployment across heterogeneous devices and unknown layouts | Unified multi-device diarization, enhancement, and ASR pipelines tested cross-device | CHiME-8 DASR (ESPnet / NeMo) |
| **Direction 3: Target Speaker Extraction** | Isolate one designated talker from mixtures | Condition on voiceprints, cross-attention, distance bubbles, or passive microstructures | TEA-PSE, CIENet, SonicSieve |
| **Direction 4: Generative Enhancement** | Discriminative filters sound muffled or noisy at low SNR | Sample complex-STFT or latent diffusion/flow priors with accelerated reverse steps | SGMSE+, StoRM, FlowSep |
| **Direction 5: Complex Spectral Backbones** | Linear blind separation hits static independence limits | Alternate frequency, subband-time, and full-band attention to regress complex spectra | TF-GridNet, TF-Locoformer |
| **Direction 6: Geometry-Agnostic Pipelines** | Real meetings lack hardcoded 3D mic coordinates | Cascade diarization + clustering + TS-VAD with EV/$C_{50}$ pruning and WPE/GSS/SP-MWF | Kamo et al. (*CSL* 2026) |
| **Direction 7: CHiME-9 & Conditioned LLMs** | Multi-conversation transcription & 20 ms streaming hearing aids | Inject diarization masks directly into Whisper encoders for end-to-end target text | MCoRec, ECHI, DiCoW |
| **Direction 8: Diffusion Blind Separation** | Unsupervised multi-mic separation with no geometry or clean pairs | Run posterior sampling under a single-talker diffusion prior while estimating relative RIRs | ArrayDPS (ICML 2025) |
| **Direction 9: Audio/Spatial-LLM Front-Ends** | Discrete audio tokens for full-duplex and spatial dialogue models | Match linear AEC, near-field separation, and phase preservation to downstream task needs | Moshi, Qwen2-Audio, Mimi / DAC |

#### Direction 1: Pretrained Foundation Models as Distant ASR Back-Ends

Across the CHiME-7/8 (2023/2024) distant multi-speaker ASR evaluations, many teams paired large pretrained foundation back-ends such as Whisper and WavLM with classical GSS (§8.4) and analytical statistical beamforming in the front-end. These systems demonstrate synergy between pretrained back-ends and physics-based spatial front-ends under those evaluation conditions rather than a collapse into one monolithic model (see [arXiv:2507.18161](https://arxiv.org/abs/2507.18161)).

#### Direction 2: Array-Agnostic Systems

Cornell et al.'s [CHiME-8 DASR task paper](https://www.isca-archive.org/chime_2024/cornell24_chime.pdf) defines distant multi-speaker transcription across heterogeneous recording devices and provides official ESPnet and NeMo baselines. Rather than proposing a single channel-aggregation layer, §§5–6 of that report detail distinct diarization, multi-channel enhancement, and ASR configurations across the two baselines, whose cross-device generalization remains bounded by the task's training corpora, test hardware, and scoring protocol.

#### Direction 3: Target Speaker Extraction

Target Speaker Extraction (TSE) characterizes a designated speaker via pre-enrolled utterances, visual lip motion, or spatial directional prompts to isolate a single target voice stream from mixtures. Head-worn AR eyeglass arrays and passive acoustic microstructures attached to low-cost wired earphones broaden spatial conditioning cues; complete derivations of FiLM, dual-state silent energy-floor losses, and near-field distance bubbles appear in [Extended Topic IV §15.1–§15.3](15_target-extraction-diarization.md#sec-15-1).

Track model revisions carefully: the original ICASSP 2022 [TEA-PSE architecture](https://doi.org/10.1109/ICASSP43922.2022.9747765) and later challenge iteration [TEA-PSE 3.0](https://arxiv.org/abs/2303.07704) differ in topology and training recipes. ICASSP 2024's [CIENet](https://cmsworkshops.com/ICASSP2024/view_paper.php?PaperNum=3147) ([preprint](https://arxiv.org/abs/2402.17146)) feeds time–frequency features of enrollment and mixture speech into cross-attention blocks to compute frame-varying target relevance weights rather than concatenating one static enrollment vector.

SonicSieve (CHI 2026; [project page](https://www.witechlab.com/sonicsieve.html) and [preprint v3](https://arxiv.org/abs/2504.10793v3)) illustrates a complementary physical-assist design: eschewing device-specific phone cases, it attaches a **3D-printed passive acoustic microstructure onto the inline microphone of a wired earphone**, pairing it with the smartphone's built-in microphone so a neural network extracts target speech from directional spectral cues rather than an enrolled voiceprint.

This capability relies on the physical microstructure plus matched training data and cannot be replicated by software alone on ordinary earphones. Personalized AEC (§6.5) also conditions on a target talker alongside a loudspeaker reference branch and double-talk objectives, requiring dedicated loss and interface design.

#### Direction 4: Generative Speech Enhancement and Sampling Acceleration

Generative enhancement frameworks such as SGMSE+ (Richter et al., *IEEE/ACM TASLP* 2023; [repo](https://github.com/sp-uhh/sgmse)) and StoRM (Lemercier et al., *IEEE/ACM TASLP* 2023; [repo](https://github.com/sp-uhh/storm)) build SDE diffusion priors in the complex STFT domain; StoRM prepends a discriminative predictor for a coarse estimate refined by fewer diffusion steps. Flow Matching, distillation, and consistency models further reduce sampling steps.

Compared with discriminative masks, generative models often improve perceptual naturalness at low SNR yet carry a **hallucination risk**—synthesizing plausible phonetic details absent from the ground truth—so evaluations should jointly check perceptual quality, content faithfulness, and downstream ASR WER. FlowSep (ICASSP 2025; [paper](https://doi.org/10.1109/ICASSP49660.2025.10890129), [repo](https://github.com/Audio-AGI/FlowSep)), for instance, applies Rectified Flow in a VAE latent space for text-queried general audio separation; neither its single-channel latent synthesis nor its redistribution license posture extends directly to phase-preserving multi-channel speech front-ends.

Extending generative priors to multi-channel arrays against §5.9's "TF mask + analytical beamformer" requires matching lookahead, sampling steps, and compute while checking inter-channel phase consistency. When testing open-source diffusion baselines, also verify the configured reverse sampler and guard against peak normalization dividing by zero on all-zero silent inputs (implementation audit details in [Source Reproduction Research](../codes/chapters/ch00/research_en/04_source_reproduction.md#appendix-b-reproduction)).

#### Direction 5: TF-GridNet and Complex Spectral Mapping Backbones

Whereas analytical blind separation in Chapter 8 relies on statistical independence and linear convolutive mixing, TF-GridNet ([journal preprint](https://arxiv.org/abs/2211.12433)) performs end-to-end complex spectral mapping directly in the STFT domain, stacking real and imaginary mixture spectra to regress real and imaginary target spectra before inverse STFT. Each block alternates intra-frame frequency modeling, subband temporal modeling, and cross-frame full-band self-attention.

Distinguish its two published editions: Wang et al.'s [ICASSP 2023 conference paper](https://doi.org/10.1109/ICASSP49357.2023.10094992) focused on anechoic monaural separation, whereas the [*IEEE/ACM TASLP* 2023 journal article](https://doi.org/10.1109/TASLP.2023.3304482) expanded to noisy reverberant multi-channel separation and enhancement. Pin exact edition, channel count, source count, and STFT parameters before benchmarking; in [ESPnet's](https://github.com/espnet/espnet) `TFGridNet` separator, check mixture and reference variance-normalization switches so SI-SDRi numbers stay comparable.

Advancing the same dual-path complex spectral mapping paradigm, **TF-Locoformer** (Saijo et al., MERL, [IWAENC 2024](https://arxiv.org/abs/2408.03440)) replaces TF-GridNet's bidirectional LSTMs with multi-head self-attention and convolutional feed-forward blocks (SwiGLU / Conv-FFN), forming an RNN-free backbone that improves parallelizability while capturing local and global context (see [the TF-Locoformer study in the Speech Separation Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#tflocoformer)).

#### Direction 6: Journal Studies on Geometry-Agnostic Front-Ends

Kamo et al. (*Computer Speech & Language* 95:101820, 2026; [journal page](https://www.sciencedirect.com/science/article/pii/S0885230825000452), [author full text](https://arxiv.org/html/2502.09859v2)) present a geometry-agnostic multi-speaker distant ASR pipeline for real meetings. Rather than relying on one monolithic separator, local diarization feeds preliminary GSS outputs into speaker-embedding extraction, cross-block global clustering estimates speaker count, and Target-Speaker VAD (TS-VAD; [§15.5](15_target-extraction-diarization.md#sec-15-5)) refines per-speaker activity boundaries.

During multi-channel enhancement, channels are pruned via maximum spatial covariance eigenvalue (EV) and early-to-late ratio ($C_{50}$), followed by cascaded WPE, GSS, and Spatially Pre-processed MWF (SP-MWF), then SNR-based reference selection and Blind Analytic Normalization (BAN) ahead of ASR. Here "geometry-agnostic" means no hardcoded 3D coordinates are needed, yet fused channels still require sample-level clock synchronization and remain exposed to clock drift or severe domain shift.

#### Direction 7: CHiME-9 and Conditioned Foundation Back-Ends

The [CHiME-9 task specification](https://www.chimechallenge.org/challenges/chime9/index) defines two tracks with distinct modalities and latency budgets: MCoRec uses a central 360° audio–visual rig for multi-party transcription and conversation clustering, whereas ECHI targets causal hearing-aid enhancement under a [$\le 20\ \mathrm{ms}$ total algorithmic latency cap](https://www.chimechallenge.org/challenges/chime9/task2/rules). Scores across the two tracks should not be merged into one speech-enhancement table.

For transcribing a designated speaker directly out of overlapping speech, DiCoW (Polok et al., *CSL* 2026, [DOI](https://doi.org/10.1016/j.csl.2025.101841)) injects diarization activity masks directly into Whisper encoder blocks to emit target-speaker text end-to-end without intermediate waveform separation (comparison with cascaded GSS and SOT in [§15.7](15_target-extraction-diarization.md#sec-15-7)).

When inspecting the [DiCoW demo repository](https://github.com/BUTSpeechFIT/DiCoW) and the companion [training/inference codebase `TS-ASR-Whisper`](https://github.com/BUTSpeechFIT/TS-ASR-Whisper), separate entry points and revisions carefully: in the pinned release, different demo scripts invoke DiCoW v1 and v2 (both paired with Pyannote 3.1), while later main-branch DiariZen additions are not prerequisites of the pinned commits (recorded in [`SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)).

Audit code and checkpoint licenses separately: source code is Apache-2.0, [DiCoW v1](https://huggingface.co/BUT-FIT/DiCoW_v1)/[v2](https://huggingface.co/BUT-FIT/DiCoW_v2) weights are CC BY 4.0, [DiariZen weights](https://github.com/BUTSpeechFIT/DiariZen/blob/main/MODEL_LICENSE) are non-commercial CC BY-NC 4.0, and [Pyannote 3.1](https://huggingface.co/pyannote/speaker-diarization-3.1) is gated. Fix diarization mask sources, chunking, and text normalizers during benchmarks, and note that this offline transcription model cannot serve as a $20\ \mathrm{ms}$ ECHI hearing-aid enhancer.

#### Direction 8: Diffusion Priors for Unsupervised Blind Source Separation

ArrayDPS (Xu et al., ICML 2025; [PMLR 267 paper](https://proceedings.mlr.press/v267/xu25f.html)) studies multi-channel blind separation given neither array geometry/RIR priors nor paired clean separation labels. Unlike AuxIVA relying purely on statistical independence, ArrayDPS performs posterior sampling under a pretrained single-speaker diffusion prior while jointly estimating Relative RIRs at each reverse step to compute reconstruction likelihood gradients. It still requires a known speaker count, synchronous sampling, linear convolutive mixing, and acoustic domain coverage by the prior.

Check the target definition in §2: ArrayDPS reconstructs each talker's **reverberant source image** at the reference microphone rather than dry speech, so evaluation references must align to that sensor. A minimal reproduction against the [author repository](https://github.com/ArrayDPS/ArrayDPS) aligns with the SMS-WSJ 2-speaker, 3-channel, $8\ \mathrm{kHz}$, 400-step sampling recipe against IVA initialization while logging runtime, seeds, and peak VRAM (documented at $>7\ \mathrm{GB}$, targeting offline research rather than streaming).

Two paper-versus-code differences also warrant care: first, the paper specifies Forward Convolutive Projection (FCP) with a 512-point FFT and 64-sample hop, whereas the public default uses a 512-sample window and 128-sample hop; second, while core posterior sampling never reads clean references, the outer evaluation workflow checks reference SDR for diagnostic early stopping and restarts, which cannot be carried over to blind deployment.

Finally, §4.2 distinguishes Mean/SD across five independent sampling runs (averaging scalar scores rather than waveforms), oracle Max selection using ground truth, and unsupervised Maximum-Likelihood (ML) selection using mixture reconstruction loss (static contract details in [Speech Separation Research Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md)).

#### Direction 9: Front-End Positioning in the Era of Full-Duplex Audio-LLMs and Spatial-LLMs

Audio language models differ in their input and output modalities. [Moshi](https://kyutai.org/assets/pdfs/Moshi.pdf) models user and system speech streams for full-duplex spoken dialogue. [Qwen2-Audio](https://qwenlm.github.io/blog/qwen2-audio/) accepts audio and text and generates text responses. BAT and Spatial-AST investigate binaural and spatial-sound understanding. The downstream task determines which sounds the front end should make clear and which spatial cues it should preserve.

- **Playback reference, array cues, and sample timing**: A hands-free microphone receives nearby speech together with loudspeaker echo, and their sum alone does not determine the two waveforms. Linear AEC uses the digital playback reference to estimate the echo path and subtract predicted echo ([Chapter 6](06_aec.md#sec-6-1)). Wavefront curvature and multichannel activity help separate a nearby primary speaker from a distant co-directional source ([§15.3–§15.4](15_target-extraction-diarization.md#sec-15-3)), and multi-device recordings require timing and sampling-rate offset alignment before fusion ([§10.2](10_engineering-practice.md#sec-10-2)).
- **Comparing front-end outputs for the downstream task**: [Mimi](https://kyutai.org/assets/pdfs/Moshi.pdf#page=10), [EnCodec](https://arxiv.org/abs/2210.13438), and [DAC](https://arxiv.org/abs/2306.06546) encode audio as discrete tokens, so spectral or phase edits can alter the token stream. Compare a baseline front end, a post-filtered version, and an observation-adding version ([§10.3.1](10_engineering-practice.md#sec-10-3-1)) on the same recordings for WER, barge-in onset preservation, or spatial bearing; if passing DOA tracks and activity intervals alongside audio, state which device clock defines the timestamps.

#### Special Focus: Generalization Mismatch in Neural Front-Ends and Four Engineering Countermeasures

Neural front-ends tuned on a fixed laboratory array and simulated rooms often lose performance on unfamiliar array geometries, real rooms, or new downstream consumers—a phenomenon termed **generalization mismatch**. Below we break mismatch into three sources and four countermeasures.

**Three primary sources of mismatch**:

1. **Physical array mismatch**: Sensor layout, channel count, gain/phase tolerances, or clock sync on the target device differ from training. Whenever an input layer memorizes fixed channel order and baseline phase differences, changing enclosures or spacing breaks learned spatial filters, especially in direct weight-regressing beamformers (§5.9).
2. **Acoustic environment mismatch**: Room $T_{60}$, nonstationary noise, or talker distance exceeds training distributions. Missed detections and false alarms in TF masks contaminate target and interference covariances, eroding downstream MVDR nulling.
3. **Task and domain mismatch**: Synthetic training omits coordinate tolerances, baffle diffraction, and mic frequency ripple; language or accent shifts; or a perceptual enhancer sits unadapted ahead of an ASR decoder (with generative front-ends also risking low-SNR hallucination).

**Four engineering countermeasures**:

1. **Diverse physical data augmentation and domain fine-tuning**: Randomize array topologies, room sizes, $T_{60}$, and real noises during training, followed by adaptation on small hardware captures to broaden cross-channel gain–phase exposure.
2. **Decoupling intermediate neural estimation from analytical spatial filtering**: Use networks to estimate coordinate-insensitive statistics (TF masks, covariances, activity posteriors) while handing spatial filtering to transparent analytical solvers such as MVDR and GSS (§5.9, §8.4); verify mask generalization across arrays empirically.
3. **Symmetry-preserving architectures and training regularization**: Apply random channel dropout, random channel permutation, and coordinate jitter during training while enforcing channel permutation invariance or equivariance in network layers.
4. **In-field calibration and confidence-gated fallback**: Calibrate gain/phase offsets before deployment and monitor runtime SNR, mask entropy, or covariance condition numbers online, falling back smoothly to a robust analytical beamformer when confidence drops or compute tightens.

**Universal building blocks for array-agnostic front-ends: TAC and VarArray**. Cross-device architectures typically apply shared per-channel encoders followed by permutation-invariant pooling or self-attention. Transform–Average–Concatenate (TAC; Yi Luo et al., [ICASSP 2020 §2.1](https://arxiv.org/html/1910.14104v3)) averages shared per-channel nonlinear features across active channels and concatenates the pooled summary back onto each channel: arithmetic averaging is **permutation-invariant**, making per-channel outputs **permutation-equivariant**.

Keep one distinction in mind: accepting arbitrary channel counts does not make numerical outputs invariant to adding or duplicating microphones—duplicating Channel 1 shifts its weight in the mean from $1/M$ to $2/(M+1)$, changing every channel's output (worked by hand in [E17-09](#e17-09)).

VarArray (Takuya Yoshioka et al., [ICASSP 2022](https://doi.org/10.1109/ICASSP43922.2022.9746876)) combines TAC blocks, Conformer sequence modeling, and IPD features for geometry-agnostic continuous speech separation, validating sa-WER on AMI meetings. When reproducing such pipelines, sketch the dataflow first, marking which stages depend on learned distributions, which aggregate across channels, and which enforce analytical constraints.

<a name="sec-17-4"></a>

### 17.4 Common Pitfalls and Debugging Guide

During hardware bring-up and algorithm reproduction, engineers routinely encounter "the code runs without crashing, yet metrics or audio quality look wrong." Below we first list the twelve most common foundational and real-time hardware-streaming symptoms in "Observed Symptom → Priority Diagnostic Order," followed by an extended troubleshooting table covering dereverberation, separation, tracking, acoustic imaging, distributed arrays, spatial/wearable audio, and conditional target extraction / diarization.

1. **MUSIC shows no peak or unstable peak locations** → Check sample covariance rank and 2-norm condition number first. Forming an uncentered second-moment matrix from $L$ snapshots in $\mathbb{C}^M$ caps rank at $L$ (singular whenever $L<M$); subtracting the sample mean imposes a zero-sum constraint across the $L$ centered vectors, capping rank at $\min(M,L-1)$ (singular whenever $L\le M$). Even past this algebraic threshold, snapshot starvation causes severe subspace jitter.

    Next verify configured source count $K$ against eigenvalue gap separation, and check whether strong specular wall reflections are coherent with the direct path. Remember that forward–backward or subarray spatial smoothing applies only to shift-invariant regular geometries (such as ULAs) at the cost of reduced effective aperture—it is not a universal cure for arbitrary reverberant arrays (§2.5, §4.6).

2. **GCC-PHAT peak jumps between discrete sample lags** → Typically caused by omitting fractional-sample peak refinement or using too coarse a correlation grid; another frequent culprit is a strong room reflection outvoting the direct path (Fig. 13). Figure 12 uses $16\times$ frequency-domain zero-padded cross-spectrum interpolation (rather than 3-point parabolic fitting); production systems may choose time-domain sinc/parabolic interpolation or frequency-domain weighted phase-slope fitting per compute budget (§4.2).

3. **Target speech sounds distorted or muffled after beamforming** → Audit target DOA, Relative Transfer Function (RTF), and inter-channel gain/phase calibration consistency first, then check whether target speech leaked into the noise covariance matrix (**target signal cancellation**).

    Noise covariance may be accumulated over confirmed target-absent frames or weighted via TF masks, balancing sufficient snapshot support against target leakage. In reverberant rooms, check whether the distortionless constraint should switch from an anechoic plane-wave vector to an early-reflection RTF (§5.4, §5.9).

4. **Superdirective beamformer outputs loud hiss** → Inspect White Noise Gain (WNG), diffuse coherence matrix condition number, sensor gain/phase matching, and manifold tolerances. No universal "allowable mismatch dB constant" exists across all hardware; derive tolerances backward from your minimum WNG target, highest operating frequency, and measured beampatterns, applying diagonal loading or explicit WNG norm constraints at low frequencies (§5.3, §5.4).

5. **High residual echo after AEC** → Trace the signal chain sequentially: check whether the digital loopback reference missed OS audio effects or post-EQ, whether fixed bulk delay between playback and capture is aligned, whether the micro-speaker is clipping nonlinearly, and whether adaptive filter tap length covers the dominant early echo path. Bulk delay mismatch is common, though never assume without checking that every residual echo stems from delay offset.

    If the linear path has converged yet audible harmonics or intermodulation correlated with far-end playback persist, tune the [Non-Linear Residual Echo Suppression (RES/NLP) operating point](06_aec.md#sec-6-5) or evaluate [neural-assisted / learning-based AEC](06_aec.md#sec-6-5); see [§6.8](06_aec.md#sec-6-8) for WebRTC AEC3 suppression architecture diagnostics.

6. **Symmetric ghost peaks in SRP-PHAT** → Separate three distinct physical causes before blaming sensor spacing:

    - Geometric unidentifiability: ULAs exhibit intrinsic front–back / 3D cone-of-confusion TDOA symmetry, while planar arrays exhibit upper/lower hemisphere mirror symmetry; widening signal bandwidth cannot break geometrically identical TDOAs (§3.1).
    - Spatial aliasing: Jointly check upper analysis frequency, sensor spacing, and scan range; exceeding $\lambda/2$ forfeits full-FOV alias-free guarantees, though whether a specific look angle spawns a visible grating lobe requires explicit calculation (§2.6 and Problem 2 below).
    - Specular multipath: Strong wall reflections create virtual image-source peaks; evaluate alongside line-of-sight occlusion, room geometry, and mounting boundaries. Restricting angular scan sectors requires genuine mounting priors (e.g., flush wall mounting)—never crop scan grids merely to hide inconvenient peaks.

7. **Multi-channel recordings drift out of alignment over time** → Distinguish a constant initial trigger offset, sporadic driver buffer drops, and cross-crystal Sampling Rate Offset (SRO). Single-enclosure arrays should lock all ADCs/PDM mics onto a single hardware master clock; separate wireless devices lacking a shared clock require continuous online SRO estimation plus fractional-delay resampling. Remember that PDM and TDM are board-level serial bus protocols—they do not synchronize independent oscillators across separate devices (§10.2).

8. **Great in simulation, poor on real hardware** → Inject controlled non-idealities one at a time into simulation—sensor position tolerances, gain/phase mismatch, enclosure diffraction, transducer frequency-response ripple, SRO clock drift, and speaker nonlinearity—to isolate the dominant degradation factor.

    Convert allowable phase error budgets (e.g., $\pi/12$ or $\pi/8$ at maximum frequency) into physical millimeter tolerances rather than applying one fixed millimeter rule across all bands and beamformers, and cross-validate calibrated hardware across tolerance envelopes and multiple range/azimuth test points.

9. **Amplitude ripples after inverse STFT** → Check how synthesis normalizes overlap. With periodic Hann windows at analysis and synthesis and $50\%$ overlap ($H=N/2$), the steady-state overlap sum is $\tfrac12[1+\cos^2(2\pi n/N)]$, within $[0.5,1]$. Its minimum reaches $0.5$ when $N$ is divisible by $4$, giving about $6.02\ \mathrm{dB}$ peak-to-valley ripple with fixed gain. For example, $N=6$ gives a minimum of $0.625$ and about $4.08\ \mathrm{dB}$ of ripple.

    A periodic square-root Hann pair with $H=N/2$ or a periodic Hann pair with integer hop $H=N/4$ makes the steady-state sum constant. With sample-by-sample normalization, check that the sum of window products stays nonzero and that the boundaries are covered. See [§0.2.4](00_math-foundations.md#sec-0-2-4) and §2.5.

10. **MEMS differential / superdirective array loses low-frequency directivity completely** → Inspect the enclosure assembly for **acoustic gasket seal leaks around the MEMS microphone ports**. Differential and low-frequency superdirective arrays depend critically on minute acoustic pressure phase differences between adjacent ports; if a dust mesh or rubber gasket leaks and causes internal-cavity acoustic short-circuit crosstalk, the low-frequency inter-mic phase difference collapses immediately, erasing beam nulls while severely amplifying low-frequency self-noise (see §5.3, §10.2).

11. **PDM / TDM digital array outputs full-scale screech, DC saturation, or channel swaps** → Audit bus timing and DC offsets sequentially: (1) inverted PDM `L/R` select strapping or mismatched rising/falling clock edges interleave and corrupt the two bitstreams; (2) a 1-bit shift in TDM frame sync (`FSYNC`) polarity, word length (16/24/32 bit), or slot alignment corrupts sign bits into full-scale pops; (3) omitting a front-end DC-blocking high-pass filter causes low-frequency offset drift and fixed-point saturation (see §10.2).

12. **Short echo bursts in a static room** → Compare driver `xrun` logs, frame counts, and queue watermarks. If one side drops a block and packs subsequent samples together, the relative delay can jump by one block. If zero filling preserves sample timestamps, check how adaptation handles the gap in valid data. See the timing example in [§10.2.1](10_engineering-practice.md#sec-10-2-1) and the alignment checks in [§6.4](06_aec.md#sec-6-4).

For dereverberation, multi-source separation, dynamic tracking, and the four extended special topics in the second half of this monograph, consult the extended diagnostic table below column by column:

| Module & Task | Typical Failure Symptom | Priority Checks & Physical Boundaries | Reference Sections |
|---|---|---|---|
| WPE Blind Dereverberation | Direct speech sounds dull/clipped on consonants, or noise floor surges during pauses | Check whether prediction delay $\Delta$ is too small (e.g., $\Delta=1$ predicts away early reflections needed for intelligibility; Figure 23 & Problem 11); check variance floor $\varepsilon$ on silence frames against ill-conditioned inversion; match frame size, taps $K$, and iterations to $T_{60}$ | §7.2, §7.3 |
| Speech Separation (GSS / CSS / IVA) | Clean intra-chunk separation, but speaker swaps, polarity flips, or level jumps at chunk seams | In Continuous Speech Separation (CSS), verify inter-chunk permutation alignment, overlap polarity sign, and gain scaling sequentially (correct permutation alone does not fix sign or gain; Fig. 71); check inter-frequency alignment in AuxIVA and target leakage in mask beamforming | §8.3–§8.6 |
| Multi-Source Tracking | Tracks lag walking talkers, brief pauses cause track fragmentation/ID switches, or particle collapse | Separate overly tight gating thresholds from overly small process noise; check whether track lifecycle conflates "measurement-arrival age" with "physical state-clock age" (Fig. 72); inspect particle $N_{\mathrm{eff}}$ resampling rate and bounded-sector boundary reflections | §9.2–§9.4 |
| Acoustic Imaging (DAS / DAMAS / CMF) | Fat mainlobes, dense sidelobe ghosts, or deconvolved source sum mismatching SPL | Plot array Point Spread Function (PSF) over the active band/grid first; check whether coherent reflections violate uncorrelated-source CSM premises; check whether diagonal removal breaks PSD structure, and distinguish peak vs. integrated zone power (Figs. 62–64, 75) | §12.3–§12.10 |
| Distributed Array Enhancement | Multi-node fusion SNR worse than single-node local beam, or progressive comb filtering | Check inter-node SRO and block-start offsets destroying cross-device coherence first; check whether packet-drop gap windows inject zeros or stale statistics into covariances; in DANSE, verify cached receive weights reassemble immediately upon broadcast updates (Figs. 65–67) | §13.5–§13.15 |
| Spatial Capture & Wearable Arrays (FOA / BSM / Cross-Modal / Hear-Through) | High-frequency omnidirectional sphere notches, hollow eyeglass treble, in-head background localization, outdoor wind roar, or metallic hear-through coloration | Check open-sphere $\kappa R=\pi$ nulls and spatial aliasing; switch to BSM-MagLS at high frequencies; tune BMVDR reference mix $\beta$ to restore IC; detect wind via low-frequency coherence drop and fuse occluded inner mic via MVDR (avoid unregularized high-frequency bone-mic inverse EQ); check the relative delay and gain/phase of electronic and direct sound; in the equal-gain, initially in-phase two-path model, $100\,\mu\mathrm{s}$ places the first cancellation zero at or above $5\,\mathrm{kHz}$ | [§14.2–§14.10](14_spatial-wearable-arrays.md#sec-14-2) |
| Conditional Target Extraction & Diarization (TSE / Distance Bubble / TS-VAD / AV) | Bystander bleed during target silence, muffled solo fricatives, small-aperture bubble roar, meeting DER stuck $>25\%$, or AV front-end swallowing utterance-initial consonants | Enable Eq. (15-6) dual-state floor loss with target-silent training clips; enable Eq. (15-8) zero-overlap bypass; check Fresnel $r_F=2D^2/\lambda$ against $\mathrm{WNG}\propto d^4$ collapse; upgrade single-label clustering to multi-label spatial–spectral TS-VAD + Eq. (15-27) exclusive GSS masks; calibrate camera lag $\Delta t_{\mathrm{av}}$ and lip-occlusion fallback | [§15.2–§15.6](15_target-extraction-diarization.md#sec-15-2) |

<a name="sec-17-5"></a>

### 17.5 Core Formula Quick-Reference Card

The table below consolidates core array equations and validity boundaries across all main chapters and four extended special topics in chapter order; pure mathematical identities and complex-matrix calculus reside in [Chapter 0](00_math-foundations.md) and [Appendix A §16.3](16_appendix-symbols-math.md#sec-16-3). Consult each linked chapter for complete regularity assumptions.

| Formula | Physical Meaning & Key Validity Boundaries | Section |
|---|---|---|
| $10\log_{10}M$ | White Noise Gain (WNG, in dB) of an $M$-element DSB under unit-modulus steering, distortionless normalization, and i.i.d. equal-power white sensor noise; invalid under unequal channel gains | §1, §5.2 |
| $r_F=2D^2/\lambda$ | Fraunhofer spherical-wave quadratic phase curvature gauge (not a hard binary cutoff); plane-wave steering additionally requires checking $r\gg D$, inter-sensor $1/r$ amplitude spread, and phase error budgets | §2.2, [§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $T_{60} = 0.161V/A$ | Sabine empirical reverberation-time formula (weakly absorbing, approximately diffuse room) | §2.4 |
| $d_c = 0.057\sqrt{QV/T_{60}}$ | Critical distance where direct and reverberant energies match; $Q$ is source directivity factor ($Q=1$ for omnidirectional source) | §2.4 |
| $\vec{x} = \vec{a}(\theta)s + \vec{v}$ | Narrowband far-field single-source array observation model | §2.3 |
| $\hat{\mathbf{R}}_{xx} = \frac{1}{L}\sum_{\ell=1}^L \vec{x}_\ell\vec{x}_\ell^H$ | Uncentered sample spatial second-moment matrix (commonly termed sample spatial covariance) | §2.5 |
| $d < \lambda/2$ | Sufficient condition on a ULA to eliminate endfire periodic grating-lobe ambiguity across the entire closed FOV $[-90^\circ,+90^\circ]$; at $d=\lambda/2$, $\pm 90^\circ$ endfire phases alias identically | §2.6 |
| HPBW, DI, WNG: $\mathrm{HPBW}\approx\dfrac{0.886\lambda}{Md\cos\theta_0}$; $\mathrm{DI}=10\log_{10}\dfrac{\lvert B(\Omega_0)\rvert^2}{\frac{1}{4\pi}\int_{4\pi}\lvert B(\Omega)\rvert^2\mathrm{d}\Omega}$; $\mathrm{WNG}=\dfrac{\lvert\vec w^H\vec a(\theta_0)\rvert^2}{\|\vec w\|_2^2}$ | Half-power beamwidth (narrow-beam ULA approximation away from endfire), full-sphere spatially averaged directivity index, and white noise gain, Eqs. (2-11)–(2-13) | §2.6 |
| $\mathrm{CRLB}(\theta)=\dfrac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,M(M^2-1)\eta^2(\theta)}$,<br>$\eta(\theta)=\dfrac{2\pi d}{\lambda}\cos\theta$ | Local variance lower bound for any unbiased ULA azimuth estimator under single narrowband far-field deterministic unknown source and circular complex white Gaussian noise (Eq. (4-30), $L_{\mathrm{snap}}$ independent snapshots; does not guard against global aliasing) | §2.6, §4.8 |
| $R_{ij}=\sum_{k=1}^K P_k e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u_k}+\sigma_v^2\delta_{ij}$; $\hat r[\ell]=\dfrac{1}{N_\ell}\sum_{p_i-p_j=\ell}\hat R_{ij}$ | Sparse-array difference coarray (signed lag $\ell=p_i-p_j$, redundancy $N_\ell$) second-order statistical virtual aperture extension (Eq. (3-10)); requires uncorrelated sources, quasi-stationarity, and matched channel gain/phase | §3.3, E03-07 |
| $\hat\theta = \arcsin(c\hat\tau_{12}/d)$ | Far-field two-mic TDOA-to-front-hemisphere principal azimuth mapping; $\tau_{12}=t_1-t_2$ estimated from $X_1X_2^*$ peak, requiring non-collinear baselines to resolve front–back ambiguity | §2.1, §4.2 |
| $R(\tau)$: $\int\Phi G_{12}e^{\mathrm{j}2\pi f\tau}\mathrm{d}f$ | Generalized Cross-Correlation (GCC) delay function ($G_{12}=X_1 X_2^*$); $\Phi=1/\lvert G_{12}\rvert$ gives PHAT weighting | §4.2 |
| $\hat{\vec p}=\arg\max_{\vec r}\sum R^{\mathrm{PHAT}}$ | Steered Response Power (SRP-PHAT) multi-pair spatial grid voting localization | §4.3 |
| $P_C(\theta)=1/\bigl(\vec{a}^H(\theta)\hat{\mathbf{R}}_{xx}^{-1}\vec{a}(\theta)\bigr)$ | Capon minimum-variance spatial spectrum | §4.5 |
| $P_{\mathrm{MU}}(\theta)=\|\mathbf E_n^H\vec a\|_2^{-2}$ | MUSIC noise-subspace orthogonality pseudospectrum | §4.6 |
| $\vec{w}_{\mathrm{DSB}} = \vec{a}/M$ | Delay-and-sum weights under unit-modulus steering ($\vec a^H\vec a=M$); general distortionless matched-filter weight is $\vec a/(\vec a^H\vec a)$ | §5.2 |
| $\lvert B(\theta)\rvert=\lvert\sin(M\psi/2)/[M\sin(\psi/2)]\rvert$ | Normalized equal-weight ULA array factor, residual spatial phase $\psi=2\pi d(\sin\theta-\sin\theta_0)/\lambda$ | §5.2 |
| $\vec w_{\mathrm{SD}}$: $\mathbf{\Gamma}^{-1}\vec a/q_{\Gamma}$ | Superdirective weights ($q_{\Gamma}=\vec a^H\mathbf{\Gamma}^{-1}\vec a$) minimizing isotropic diffuse noise power under distortionless constraint | §5.3 |
| $\vec w_{\mathrm{MVDR}}=\mathbf R_{nn}^{-1}\vec a/q$ ($q=\vec a^H\mathbf R_{nn}^{-1}\vec a$) | Minimum Variance Distortionless Response (MVDR) beamformer weights | §5.4 |
| $\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | Linearly Constrained Minimum Variance weights, Eq. (5-11): in $\mathbf C^H\vec w=\vec f$, target complex response $g_k=\vec w^H\vec c_k$ requires conjugated entry $f_k=g_k^*$ | §5.5 |
| $\vec w_{\mathrm{SDW}}=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r$ | Speech-Distortion-Weighted Multichannel Wiener Filter, Eq. (5-13): $\mu>0$ trades noise suppression against speech distortion for reference channel $r$ | [§5.5.1](05_beamforming.md#sec-5-5-1) |
| $e=d-y$ | Generalized Sidelobe Canceller (GSC) subtracting blocking adaptive branch $y$ from fixed target branch $d$; matches LCMV under ideal orthogonal blocking, sufficient DOFs, and convergence | §5.6 |
| $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\dfrac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon}$ | NLMS adaptive echo cancellation update (Eq. (6-3), $e[n]=d[n]-\hat{\vec w}^\top[n]\vec x[n]$); ideal noiseless one-step contraction requires $0<\mu<2$, with low-energy frames safeguarded by $\varepsilon>0$ | §6.1 |
| $\mathrm{ERLE}=10\log_{10}(E_y/E_e)$ | Echo Return Loss Enhancement over far-end single-talk window $\mathcal W$ (Eq. (6-35), pure echo energy $E_y$ over residual echo energy $E_e$) | [§6.9](06_aec.md#sec-6-9) |
| WPE prediction model, Eq. (7-1) | Linearly predicts late reverberation from past STFT frames beyond protection delay $\Delta$; expanded below | §7.1 |
| $\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_N}\sum_{n=1}^N \mathcal L(\hat s_n,s_{\pi(n)})$ | Permutation Invariant Training (PIT) loss (Eq. (8-5)); mask statistical beamforming estimates $\mathbf R_{\mathrm{tar}}(f),\mathbf R_{\mathrm{int}}(f)$ via soft-mask-weighted averages using $\gamma_{ft}$ (Eq. (8-23)) | §8.1, §8.4 |
| $\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1},\ \mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$; $\mathbf K_t=\mathbf P_t^-\mathbf H^\top(\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R)^{-1}$; $\hat{\vec s}_t=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t,\ \mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-$ | Five-step Kalman Filter (KF) recursion (Eqs. (9-3)–(9-7)); circular azimuth innovations $\vec\nu_t$ require angle wrapping first, and finite precision favors symmetric Joseph updates | §9.2 |
| PHD intensity recursion, Eqs. (9-35)–(9-36) | Probability Hypothesis Density (PHD) multi-target intensity prediction and Bayesian update; integral equations expanded below | §9.3 |
| $\varepsilon=\dfrac{f_d-f_s}{f_s},\ \Delta t(T)\approx\varepsilon T$;<br>$L_{\mathrm{e2e}}=\max_p(L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}$<br>$+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}})$ | Relative Sampling Rate Offset of asynchronous devices (Eq. (10-5), $f_d=f_s(1+\varepsilon)$, phase rotation $2\pi f\varepsilon T$) and five-term critical-path end-to-end latency (Eq. (10-2)) | §10.1, §10.2 |
| $\mathrm{SI\text{-}SDR}=10\log_{10}\dfrac{\|\alpha\vec s\|_2^2}{\|\vec e_\perp\|_2^2}$;<br>$e_{\mathrm{mix}}=\sum_j\omega_j e_j,\ S=\max_j e_j$;<br>$R=\max_{\vec\omega\in\mathcal W}\sum_j\omega_j e_j$ | Scale-Invariant SDR (Eq. (8-25), $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$) and multi-scenario weighted mean $e_{\mathrm{mix}}$, interval worst-case risk $R$, and per-scenario worst-case risk $S$ (Eqs. (11-10)–(11-11)) | §8.5, §10.5, §11.5 |
| $b_i=\vec{w}_i^H\hat{\mathbf{R}}\vec{w}_i$, $\vec{b}=\mathbf{P}\vec{q}+\vec{b}_n$ ($\vec{q}\ge\vec{0}$); CMF: $\min_{\vec q\ge 0}\|\hat{\mathbf R}-\mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | CSM delay-and-sum dirty map, uncorrelated-source PSF forward model (DAMAS / NNLS), and CMF direct CSM objective (Eq. (12-17); power maps are not enhanced waveforms) | §12.3–§12.5, §12.7 |
| Single-channel ($Q=1$): $z_u=\vec f_u^H\vec x_u,\ \hat d_u=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}$; general $Q$-dim: $\vec z_u=\mathbf F_u^H\vec x_u,\ \tilde{\vec x}_u=\mathbf T_u^H\vec x$ | Distributed node DANSE local compressed broadcast and receive fusion (Eqs. (13-7), (13-12)); converging to centralized MWF requires synchronous clocks, gap-free links, and connected topology | §13.5, §13.9 |
| $\psi=1-\dfrac{\|\bar{\vec I}_a\|_2}{c\bar E}$, $\psi\in[0,1]$ | DirAC diffuseness from FOA time-averaged active intensity $\bar{\vec I}_a=\mathbb{E}[\vec I_a]$ and energy density $\bar E=\mathbb{E}[E]$; coherent opposing waves trigger $\psi\to 1$ phantom diffuseness | [§14.4](14_spatial-wearable-arrays.md#sec-14-4) |
| $\vec w_e^{(t+1)}=\mathbf A^{-1}\mathbf H\mathbf W_\Omega(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}})$,<br>$\phi_q^{(t+1)}=\angle(\vec w_e^{(t+1)H}\vec h(\Omega_q))$;<br>$f_m=\dfrac{2m+1}{2\tau_{\mathrm{proc}}}$ ($m=0,1,\ldots$) | BSM-MagLS high-frequency alternating projection releasing absolute phase (Eq. (14-18), preserving ITD at low frequencies); same-polarity active hear-through comb-notch frequencies (Eq. (14-27)) | [§14.6](14_spatial-wearable-arrays.md#sec-14-6), [§14.10](14_spatial-wearable-arrays.md#sec-14-10) |
| $\mathcal L_{\mathrm{dual}}=-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})$ (active) or $10\log_{10}\!\bigl(1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}\bigr)$ (silent); $\mathrm{WNG}=\dfrac{8}{3}\sin^2(\phi_1/2)$ | Dual-state loss resolves $0/0$ SI-SDR singularity on silent chunks (Eq. (15-6)); three-mic near-field distance-bubble WNG (Eq. (15-17), $\phi_1$ curvature lag, collapsing as $d^4$ on miniature apertures) | [§15.2](15_target-extraction-diarization.md#sec-15-2), [§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $\mathrm{DER}=\dfrac{\sum_t(E_{\mathrm{miss}}+E_{\mathrm{FA}}+E_{\mathrm{conf}}^{(\pi^\star)})}{\sum_t N_{\mathrm{ref}}(t)}$; $m_{k,t}^{\mathrm{tar}}=\gamma_{k,t}\prod_{j\ne k}(1-\gamma_{j,t})$ | Diarization Error Rate (requires positive reference speaker time and can exceed $100\%$ under heavy false alarms, Eqs. (15-23)–(15-24)) and the simplified GSS target-only weight (Eq. (15-27)). The weight reduces the influence of overlap on the target covariance. It gives a joint probability when activities are independent given the observations. | [§15.4](15_target-extraction-diarization.md#sec-15-4), [§15.5](15_target-extraction-diarization.md#sec-15-5) |

Two multi-indexed summation and integral expressions from the table above are expanded below so conjugations and integration variables remain clear on narrow screens and in print, retaining original chapter notation without duplicate appendix equation numbers.

**WPE prediction model, Eq. (7-1)**: Retaining Chapter 7's local frequency notation where $f$ denotes discrete STFT bin index (distinct from continuous frequency $f$ in Hz) and $X(n,f)$ is the observed complex spectrum at frame $n$, bin $f$: the sum linearly predicts late reverberation from $K$ past frames preceding protection delay $\Delta$, leaving residual $E(n,f)$ to preserve direct speech plus early reflections (vectorized MIMO prediction appears in [§7.3](07_wpe-dereverberation.md#sec-7-3)):

$$
X(n,f)=E(n,f)+\sum_{k=\Delta}^{\Delta+K-1}G^*(k,f)X(n-k,f).
$$

**PHD prediction and update, Eqs. (9-35)–(9-36)**: Random Finite Set multi-target tracking propagates a non-negative intensity function (first-moment density) across state space rather than enumerating target-to-track permutations. Denoting surviving intensity $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$, predicted prior intensity $D_t^-(\vec{x})=D_{t\vert t-1}(\vec{x})$, and detected intensity $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$, the prediction and Bayesian update steps read:

$$\begin{gathered}
D_{t\vert t-1}(\vec{x})=\gamma_t(\vec{x})
+\int f_t(\vec{x}\mid\vec{\xi})\,s_t(\vec{\xi})\,\mathrm{d}\vec{\xi},
\end{gathered}$$

$$\begin{gathered}
\eta_t(\vec{z})=\kappa_t(\vec{z})
+\int g_t(\vec{z}\mid\vec{\xi})\,u_t(\vec{\xi})\,\mathrm{d}\vec{\xi},\\
D_t(\vec{x})=[1-p_D(\vec{x})]\,D_t^-(\vec{x})
+\sum_{\vec{z}\in Z_t}
\frac{g_t(\vec{z}\mid\vec{x})\,u_t(\vec{x})}{\eta_t(\vec{z})}.
\end{gathered}$$

In both equations, state vector $\vec{x}$, dummy variable $\vec{\xi}$, and measurement $\vec{z}$ reduce to scalars in 1D azimuth tracking. In prediction, $D_{t-1}(\vec{\xi})$ is prior posterior intensity, $p_S(\vec{\xi})$ is survival probability, $f_t(\vec{x}\mid\vec{\xi})$ is Markov transition density, and $\gamma_t(\vec{x})$ is birth intensity.

In update, $D_t^-(\vec{x})$ incorporates measurement set $Z_t$ via detection probability $p_D(\vec{x})$, single-target likelihood $g_t(\vec{z}\mid\vec{x})$, and clutter intensity $\kappa_t(\vec{z})$. Note $p_D(\vec{\xi})$ varies with state inside the denominator integral and factors out only when constant; integrating intensity over a region yields the **expected number of targets** rather than single-target existence probability (§9.3).

**Single-cell mental-arithmetic check**. Collapsing state space to a single discrete cell: let prior posterior intensity be $0.6$, survival probability $p_S=0.9$ staying wholly in-cell, and birth intensity $\gamma_t=0.26$, giving predicted intensity $D_{t\vert t-1}=0.26+0.9\times0.6=0.8$.

Suppose measurement set $Z_t=\{z_1\}$ arrives with cell detection probability $p_D=0.75$, likelihood $g_t(z_1\mid x)=0.5$, and clutter intensity $\kappa_t(z_1)=0.1$. Missed-detection retention equals $(1-0.75)\times0.8=0.2$; measurement numerator is $0.75\times 0.5\times 0.8=0.3$ over denominator $\eta_t(z_1)=0.1+0.3=0.4$, contributing $0.3/0.4=0.75$; summing gives posterior intensity $D_t=0.2+0.75=0.95$. This figure represents $0.95$ expected targets in the cell rather than a $95\%$ probability that $z_1$ is a true target.

<a name="sec-17-6"></a>

### 17.6 Conceptual Questions and Exercises

This section is organized into two parts: **Part 1 (`17.6.1`–`17.6.6`)** arranges 17 cross-chapter conceptual, analytical, and hands-on experimental problems (Problems 1–17) in chapter order; **Part 2 (`17.6.7`–`17.6.8` and `E17-03`–`E17-13`)** provides 13 quantitative verification and counterexample exercises (`E17-01`–`E17-13`) paired with executable scripts. Use the tiering guide below to select exercises on demand:

| Difficulty Tier | Recommended Problems | Core Focus & Entry Point |
|---|---|---|
| **Foundations** | Problems 1–4, 10, 12; [E17-01](#e17-01), [E17-02](#e17-02), [E17-04](#e17-04), [E17-05](#e17-05) | Physical intuition, hand array calculations, peak normalization, fractional delay, single-bin SRP |
| **Core Derivations & Labs** | Problems 5–9, 11, 13, 16; [E17-03](#e17-03), [E17-06](#e17-06), [E17-08](#e17-08), [E17-10](#e17-10), [E17-11](#e17-11), [E17-12](#e17-12) | DOA/beamforming sweeps, PBFDAF aliasing, room simulation, and DRR/$T_{60}$ bounds (`appendix_b_experiments`) |
| **★ Advanced & Cross-Chapter** | Problems 14–15, 17; [E17-07](#e17-07), [E17-09](#e17-09), [E17-13](#e17-13) | Real-time latency budgets, automotive sizing, system audits, TAC equivariance, and full-chain triage |

> **Scope & Reproduction Tips**: When editing plotting functions under `scripts/` for parameter sweeps (Problems 4–6, 8, 11, 13), copy the script to a personal scratch folder and save new plots, updated captions, and JSON logs to separate paths so repository publication figures and chapter baseline reports remain intact. Re-running Problem 16's room synthesis requires `pyroomacoustics==0.10.0` in an isolated virtual environment. Main-chapter stably numbered exercises (`E01-01`, etc.) are indexed separately in the [Exercises and Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md); work each calculation on paper first before checking with its script.

Hands-on problems map to the following plotting entry functions:

| Function Name | Plot Content | Problem # |
|---|---|---|
| `fig_geometries` | Standard array geometric topologies | Problem 4 |
| `fig_gcc_phat` | GCC-PHAT cross-correlation delay estimation | Problem 5 |
| `fig_doa_spectrum` | Bartlett, Capon, and MUSIC spatial spectra | Problem 6 |
| `fig_wng_di` | Superdirective WNG–DI trade-off across frequency | Problem 8 |
| `fig_wpe` | WPE linear-prediction dereverberation comparison | Problem 11 |
| `fig_tracking` | Particle-filter dynamic azimuth tracking | Problem 13 |

<a name="sec-17-6-1"></a>

#### 17.6.1 Fundamentals and Geometry: Problems 1–4 (Chapters 1–3)

**Chapter 1 (Problem Formulation)**

1. Conceptual question: Why does "binaural listening + voluntary head rotation" typically resolve front–back confusion much more reliably than holding the head motionless?

    **Hint**: Even with a stationary head, the two ears receive far more than two scalar numbers—Interaural Time Difference (ITD), Interaural Level Difference (ILD), and pinna-induced Head-Related Transfer Function (HRTF) spectral notches all vary across frequency; along front–back mirror directions, however, static cues can still look ambiguous. The moment the listener rotates their head slightly, interaural time delays of a source in front versus a source behind shift continuously in **opposite** directions, breaking static geometric symmetry when coupled with vestibular/proprioceptive head-pose feedback. Connect the binaural localization cues subsection in [Chapter 1](01_problem-definition.md) with §3.1 geometric identifiability.

**Chapter 2 (Fundamentals)**

2. Hand calculation: Consider a 3-element ULA with spacing $d=3$ cm receiving a far-field narrowband plane wave from $\theta_0=45^\circ$ at $f=2$ kHz. Write down the steering vector and determine whether the full-FOV alias-free criterion holds at $2$ kHz; what changes when frequency rises to $6$ kHz?

    **Reference solution**: Using $c=343$ m/s, at $f=2$ kHz the wavelength is $\lambda=c/f=17.15$ cm and adjacent phase shift is $\psi=\frac{2\pi d}{\lambda}\sin 45^\circ\approx0.777$ rad, giving steering vector $\vec a = [1,e^{\mathrm{j}0.777},e^{\mathrm{j}1.554}]^\top$. Under our coordinate and Fourier conventions, a positive-azimuth wave hits $+x$ elements earlier, imparting positive phase lead. Since $d=3\ \mathrm{cm}<\lambda/2=8.575\ \mathrm{cm}$, full-FOV alias-free operation holds strictly.

    At $6$ kHz, wavelength shrinks to $\lambda\approx5.72$ cm so $d>\lambda/2$, forfeiting full-FOV alias-free guarantees. Yet for this specific look direction $\theta_0=45^\circ$, checking the grating-lobe periodicity condition $\sin\theta=\sin 45^\circ\pm\lambda/d \approx 0.707\pm 1.906$ shows both non-zero grating orders fall outside the visible physical domain $[-1,1]$, so no equal-height grating lobe enters real space at $\theta_0=45^\circ$—demonstrating why "violating the half-wavelength sufficient condition" and "spawning a visible grating lobe at a specific steering angle" must be checked separately.

3. Use Sabine's formula to estimate reverberation time $T_{60}$ and critical distance $d_c$ of your room, and determine whether a $3$ m pickup distance sits in the direct-sound-dominated or reverberation-dominated zone.

    **Reference example**: For an ordinary living room of length $5$ m, width $4$ m, and height $2.8$ m, volume is $V=5\times4\times2.8=56\ \mathrm{m^3}$ and six-surface area is $S=2(5\times4+5\times2.8+4\times2.8)=90.4\ \mathrm{m^2}$. Approximating uniform average absorption $\bar\alpha=0.2$ gives equivalent absorption area $A=\bar\alpha S=18.08\ \mathrm{m^2}$ and Sabine $T_{60}=0.161V/A=0.161\times56/18.08\approx0.499$ s.

    Approximating an omnidirectional talker ($Q=1$), $d_c=0.057\sqrt{QV/T_{60}}=0.057\sqrt{56/0.499}\approx0.604$ m. A $3$ m pickup range sits well beyond $d_c$ deep inside the reverberation-dominated zone under diffuse assumptions (high-frequency mouth directivity $Q>1$ scales $d_c$ outward by $\sqrt{Q}$). Real rooms exhibit localized furniture absorption and line-of-sight occlusion, so hand estimates provide order-of-magnitude guidance rather than replacing acoustic measurements.

**Chapter 3 (Array Geometry)**

4. Inspect `fig_geometries` generating Fig. 8(e) (6-mic ring plus 1 center mic, 7 mics total). Hold the center mic and outer radius $r$ fixed while changing the outer ring to 7 uniformly spaced mics (8 mics total). What new information does the center microphone contribute?

    **Hint**: The center element supplies both an azimuth-invariant phase/amplitude reference and 7 radial short baselines in the difference coarray. Note that "equal geometric distance $r$ from center to every outer sensor" does NOT mean an arbitrary plane wave arrives in phase between center and outer ring. Moreover, holding radius $r$ fixed, the 6-element even ring contains antipodal diameters of maximum physical aperture $2r$; in the odd seven-element ring the farthest pair is three sensor spacings apart around the ring. The single chord joining them measures $2r\sin(3\pi/7)\approx1.950r < 2r$. Adding the center microphone does not increase this aperture ([Chapter 3 Array Geometry](03_array-geometry.md#sec-3-1)).

<a name="sec-17-6-2"></a>

#### 17.6.2 Localization and Beamforming: Problems 5–8 (Chapters 4–5)

**Chapter 4 (DOA Estimation)**

5. `fig_gcc_phat` (Fig. 12) currently plots PHAT-weighted cross-correlation without overlaying unweighted cross-correlation. Holding observation pair $x_1, x_2$ fixed, compute unweighted cross-correlation per Fig. 28 / §4.2 and compare peak locations over the identical physical delay window; then sweep additive noise variance upward while logging random seeds, source spectral tilt, noise variance, FFT size, subsample interpolation scheme, and TDOA error (Fig. 12 is anechoic; log RIR parameters separately if adding multipath). Match interpolation oversampling factors fairly—do not pit integer-grid cross-correlation against $16\times$ zero-padded PHAT—and avoid assuming a universal SNR breakdown threshold.

    **Hint**: PHAT flattens spectral magnitude coloration to sharpen wideband peaks at high SNR, yet boosts noise-only subbands to unit weight alongside speech formants at low SNR; which wins depends on source spectral flatness, noise coloration, and early reflections.

6. In `fig_doa_spectrum()`, narrow the angular separation of two equal-power uncorrelated sources from $50^\circ$ ($-20^\circ$ and $+30^\circ$) down to $15^\circ$ and $8^\circ$, tracking Bartlett, Capon, and MUSIC peaks from resolved twin peaks to coalescence. Specify exact source bearings and center steering angle beforehand, and log per-channel SNR ($20$ dB baseline), snapshots ($400$), assumed source count ($K=2$), and peak-resolution criterion.

    **Comparison benchmark**: For an 8-element half-wavelength ULA at broadside ($\theta_0=0^\circ$), conventional HPBW is $\approx 0.886\lambda/(Md)\ \mathrm{rad} \approx 12.7^\circ$, while Rayleigh scale $\lambda/D$ over $D=(M-1)d=3.5\lambda$ is $\approx 16.4^\circ$. Off broadside, uniform mainlobe width in $u=\sin\theta$ stretches in angle $\theta$ by $1/\cos\theta_0$, so broadside $12.7^\circ$ is not constant across azimuth.

    Resolvability hinges jointly on snapshots, SNR, source coherence, diagonal loading, and peak-picking rules; MUSIC surpasses the Rayleigh limit under uncorrelated sources and exact manifolds, yet merges or biases peaks under coherent multipath or gain/phase errors.

**Chapter 5 (Beamforming)**

7. Hand calculation (steering mismatch and diagonal loading in practice): Building on [Chapter 5 E05-08](05_beamforming.md#e05-08)'s unloaded MPDR self-cancellation, suppose a 2-element array at a given frequency has true target steering vector $\vec a_{\mathrm{true}}=[1,1]^\top$, target power $\phi_s=10$, and spatially white noise covariance $\mathbf R_{nn}=\mathbf I_2$ (single-mic input SNR $+10\ \mathrm{dB}$), so the target-present observation covariance is $\mathbf R_{xx}=10\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H+\mathbf I_2=\begin{bmatrix}11&10\\10&11\end{bmatrix}$.

    Due to DOA or inter-channel phase calibration error in deployment, the beamformer uses an assumed steering vector $\vec a_{\mathrm{est}}=[1,\mathrm{j}]^\top$ ($90^\circ$ phase mismatch). Applying loaded MPDR $\vec w_\varepsilon=\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}}/(\vec a_{\mathrm{est}}^H\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}})$ with $\mathbf R_\varepsilon=\mathbf R_{xx}+\varepsilon\mathbf I_2$, hand-calculate $\vec w_\varepsilon$, true target power gain $\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2$, squared weight norm $\|\vec w_\varepsilon\|_2^2$, and output SNR for $\varepsilon=0$ and $\varepsilon=10$, quantifying how diagonal loading mitigates target self-cancellation.

    **Reference solution**: Denote the loaded diagonal entry by $a=11+\varepsilon$, so $\mathbf R_\varepsilon=\begin{bmatrix}a&10\\10&a\end{bmatrix}$. Multiplying the $2\times 2$ adjugate onto $\vec a_{\mathrm{est}}$ gives $\operatorname{adj}(\mathbf R_\varepsilon)\vec a_{\mathrm{est}}=[a-10\mathrm{j},\ -10+a\mathrm{j}]^\top$; the determinant cancels between numerator and denominator, and $\vec a_{\mathrm{est}}^H\operatorname{adj}(\mathbf R_\varepsilon)\vec a_{\mathrm{est}}=(a-10\mathrm{j})+(-\mathrm{j})(-10+a\mathrm{j})=2a$. Exact weights, true target response, and output SNR therefore reduce to closed-form rational expressions:

    $$\begin{aligned}
    \vec w_\varepsilon&=\frac{1}{2a}\begin{bmatrix}a-10\mathrm{j}\\-10+a\mathrm{j}\end{bmatrix},\qquad
    \vec w_\varepsilon^H\vec a_{\mathrm{true}}=\frac{a-10}{2a}(1-\mathrm{j}),\\
    \mathrm{SNR}_{\mathrm{out}}&=\frac{10\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2}{\|\vec w_\varepsilon\|_2^2}
    =\frac{10(a-10)^2}{a^2+100}.
    \end{aligned}$$

    - **Unloaded ($\varepsilon=0,\ a=11$)**: $\vec w_0=\frac{1}{22}[11-10\mathrm{j},\ -10+11\mathrm{j}]^\top$; true target power gain drops to $\lvert\vec w_0^H\vec a_{\mathrm{true}}\rvert^2=\frac{1}{242}\approx -23.84\ \mathrm{dB}$ (the strong target is treated as an interferer and nulled), squared weight norm is $\|\vec w_0\|_2^2=\frac{221}{242}\approx 0.913$, and output SNR drops from $+10\ \mathrm{dB}$ single-mic input down to $\frac{10}{221}\approx -13.44\ \mathrm{dB}$.
    - **Diagonally loaded ($\varepsilon=10,\ a=21$)**: $\vec w_{10}=\frac{1}{42}[21-10\mathrm{j},\ -10+21\mathrm{j}]^\top$; true target power gain rebounds by $+15.21\ \mathrm{dB}$ to $\frac{121}{882}\approx -8.63\ \mathrm{dB}$, squared weight norm drops to $\frac{541}{882}\approx 0.613$, and output SNR recovers by $+16.94\ \mathrm{dB}$ to $\frac{1210}{541}\approx +3.50\ \mathrm{dB}$. As $\varepsilon\to\infty$, weights smoothly approach mismatched DSB $\vec a_{\mathrm{est}}/2$ and output SNR approaches $+10\ \mathrm{dB}$. Thus, inverting target-present $\mathbf R_{xx}$ at high SNR without diagonal loading turns moderate steering mismatch into severe target self-cancellation (see §5.4 and [E05-08](05_beamforming.md#e05-08)).

8. `fig_wng_di()` (Fig. 15) plots diagonally loaded WNG and DI on a 6-mic uniform circular array without showing unloaded solutions or coherence condition numbers. Holding 6-mic UCA topology fixed, change circumradius (equal to adjacent chord length) from $4$ cm to $2$ cm and $8$ cm, compute 2-norm condition numbers of spherically isotropic coherence $\mathbf{\Gamma}$ across the identical frequency grid, and overlay unloaded superdirective curves wherever $\mathbf{\Gamma}$ is numerically invertible. Log the loading factor, singular frequencies, and WNG/DI, reporting genuine singularity cleanly rather than substituting pseudoinverses.

    **Key physical insight**: With wavenumber $\kappa=2\pi f/c$ (rad/m) and spacing $d$, at low frequencies $\kappa d\ll 1$ all sensors receive nearly identical phase so $\mathbf{\Gamma}$ approaches the rank-1 all-ones matrix and condition number explodes; unloaded superdirective weights assign huge opposing gains across adjacent mics to squeeze out directivity, driving WNG into deep negative-dB valleys (magnifying thermal self-noise and calibration errors). Enlarging aperture improves low-frequency conditioning while pulling high-frequency spatial aliasing downward, demanding full-band co-design.

<a name="sec-17-6-3"></a>

#### 17.6.3 Enhancement, Separation, and Tracking: Problems 9–13 (Chapters 6–9)

**Chapter 6 (AEC)**

9. Hand calculation—2-partition overlap-save PBFDAF contrasting constrained vs. unconstrained circular gradient aliasing (matching Chapter 6 §6.2.1–§6.2.2 and Fig. 34): To separate partition length from FFT size $N_{\mathrm{FFT}}$, this problem denotes the per-partition block length $N$ of §6.2.1 by $B$ (so $B\leftrightarrow N$ and $N_{\mathrm{FFT}}=2B$). Let block length be $B=2$, $N_{\mathrm{FFT}}=2B=4$, and $P=2$ partitions (total modeled length $L=PB=4$). Let the true 4-tap echo path be $h=[1,0,0,0]$ (partitions $h_0=[1,0]$ and $h_1=[0,0]$), excited during far-end single-talk by $x=[1,1,0,0]$ (blocks $b_0=[1,1]$, $b_1=[0,0]$, zero prior history $b_{-1}=[0,0]$), so microphone echo blocks are $d_0=[1,1]$ and $d_1=[0,0]$.

    Initializing both partition weights to zero and using the unnormalized block-gradient update of §6.2.2 Eq. (6-7), $\Delta W_{p,m}=\mu E_m\odot X_{m-p}^*$ with fixed step size $\mu=0.5$ and $E_m=\operatorname{FFT}_4([0,0,e_m])$, hand-calculate across blocks $m=0,1$ the time-domain weights, overlap-save prediction $\hat y_1$, and block error energy $\|e_1\|_2^2$ for two variants: **constrained PBFDAF**, which zeroes the trailing $B=2$ forbidden taps $r=2,3$ after $\operatorname{IFFT}_4$, and **unconstrained PBFDAF**, which omits time-domain projection. Show how circular gradient aliasing corrupts linear convolution on the next block.

    **Reference solution**:

    - **Block $m=0$ (circular gradient leaks into the forbidden trailing half)**: Overlap-save window $u_0=[0,0,1,1]$ has 4-point DFT $X_0=[2,\ -1+\mathrm{j},\ 0,\ -1-\mathrm{j}]$ (with prior block spectrum $X_{-1}=\vec 0$). Initial prediction $\hat y_0=[0,0]$ gives $e_0=[1,1]$ and zero-padded error spectrum $E_0=\operatorname{FFT}_4([0,0,1,1])=[2,\ -1+\mathrm{j},\ 0,\ -1-\mathrm{j}]$. Partition $p=0$ receives candidate update $\Delta W_{0,0}=0.5\,E_0\odot X_0^*=0.5[4,2,0,2]=[2,1,0,1]$, whose 4-point IFFT is $\tilde w_{0,1}=\operatorname{IFFT}_4([2,1,0,1])=[1,\ 0.5,\ 0,\ 0.5]$ (partition $p=1$ stays $[0,0,0,0]$ since $X_{-1}=\vec 0$). Circular correlation thus leaks nonzero aliased weight **$0.5$** into forbidden tap $r=3$:
        - **Constrained PBFDAF** zeroes $r=2,3$, giving legal taps $w_{0,1}^{\mathrm{con}}=[1,\ 0.5,\ 0,\ 0]$ and $w_{1,1}^{\mathrm{con}}=[0,0,0,0]$;
        - **Unconstrained PBFDAF** retains all four taps, leaving $w_{0,1}^{\mathrm{unc}}=[1,\ 0.5,\ 0,\ 0.5]$ and $w_{1,1}^{\mathrm{unc}}=[0,0,0,0]$.
    - **Block $m=1$ (forbidden taps immediately corrupt the overlap-save valid half)**: Overlap window $u_1=[1,1,0,0]$ gives $X_1=[2,\ 1-\mathrm{j},\ 0,\ 1+\mathrm{j}]$ against true echo $d_1=[0,0]$ (with $W_{1,1}=\vec 0$ in both variants):
        - **Constrained PBFDAF**: Circular convolution yields $q_1^{\mathrm{con}}=\operatorname{IFFT}_4(W_{0,1}^{\mathrm{con}}\odot X_1)=[1,\ 1.5,\ 0.5,\ 0]$; discarding the leading $B=2$ samples gives $\hat y_1^{\mathrm{con}}=[0.5,\ 0]$—matching **exact linear convolution** of $[1,0.5,0,0]$ with $x=[1,1,0,0]$ at $n=2,3$—with $e_1^{\mathrm{con}}=[-0.5,\ 0]$ ($\|e_1^{\mathrm{con}}\|_2^2=0.25$).

            Updating both partitions via $E_1^{\mathrm{con}}=\operatorname{FFT}_4([0,0,-0.5,0])=[-0.5,0.5,-0.5,0.5]$ and zero-projecting gives $w_{0,2}^{\mathrm{con}}=[1,\ 0.25,\ 0,\ 0]$ (from $\tilde w_{0,2}^{\mathrm{con}}=[1,\ 0.25,\ -0.25,\ 0]$) and $w_{1,2}^{\mathrm{con}}=[-0.25,\ 0,\ 0,\ 0]$ (from $\tilde w_{1,2}^{\mathrm{con}}=[-0.25,\ 0,\ 0,\ -0.25]$), cleanly excising circular leakage in both partitions.

        - **Unconstrained PBFDAF**: Forbidden tap $w_{0,1}^{\mathrm{unc}}[3]=0.5$ wraps $u_1[0]=1$ circularly onto index $r=3$, giving $q_1^{\mathrm{unc}}=[1.5,\ 1.5,\ 0.5,\ 0.5]$ and valid-half output $\hat y_1^{\mathrm{unc}}=[0.5,\ 0.5]$—fabricating a spurious $0.5$ wrap-around echo at $n=3$ even though $x[2]=x[3]=0$. Squared block error doubles to $\|e_1^{\mathrm{unc}}\|_2^2=(-0.5)^2+(-0.5)^2=0.50$, and unconstrained updating propagates further illegal weight energy into both partitions: $w_{0,2}^{\mathrm{unc}}=[1,\ 0.25,\ -0.5,\ 0.25]$ and $w_{1,2}^{\mathrm{unc}}=[-0.5,\ -0.25,\ 0,\ -0.25]$.

    Bin-wise frequency-domain multiplication in PBFDAF corresponds to circular cross-correlation in time; enforcing **both** overlap-save truncations—discarding the leading $B$ prediction samples and zeroing the trailing $B$ gradient taps (Fig. 34)—is required to preserve exact linear convolution and clean convergence.

10. Essay question: Why do most multi-microphone front-ends with dynamic speaker tracking place per-microphone AEC ahead of adaptive beamforming (`AEC-first`) rather than behind it (`BF-first`)? When can `BF-first` be justified?

    **Key reasoning**: Whenever adaptive beamformer weights $\vec{w}(t)$ slew dynamically to track walking talkers or shifting noise, a single post-beamformer AEC faces a rapidly time-varying composite echo path $h_{\mathrm{eff}}(t)=\vec{w}^H(t)\vec{h}(t)$, causing chronic reconvergence lag. Conversely, behind time-invariant fixed beams or inside a joint multi-channel space–echo state-space filter, `BF-first` remains mathematically viable on tight compute budgets provided path-switch handling, double-talk detection, and multi-beam scaling are co-designed.

**Chapter 7 (Dereverberation)**

11. Using `fig_wpe`'s synthetic model, sweep the **nominal RIR exponential envelope decay parameter** from $0.6$ s to $0.3$ s and $1.0$ s, and change `prediction_delay` from $6$ to $1$ while holding `prediction_order=10` and `iters=3` fixed. Note carefully that this parameter is not an empirically re-measured $T_{60}$—the baseline script truncates generated RIRs at $0.8$ s and crops convolved signals to $1.4$ s of clean speech, subjecting a nominal $1.0$ s tail to double-sided truncation. Log decay parameters, crop intervals, seeds, input/output DRR, pause residual energy ratios, and active spectral distortion strictly within this truncated synthetic setup.

    **Hint**: `wpe_past_frames` enforces `delay>=1` (passing `delay=0` raises `ValueError`). At an $8$ ms hop, `delay=6` predicts late reverb from frames $\ge 48$ ms old, whereas `delay=1` begins whitening linear correlation just $8$ ms back—eroding direct-speech formants and early reflections vital to intelligibility.

**Chapter 8 (Speech Separation)**

12. Hand calculation and system architecture:

    1. A two-output separation network produces pairwise utterance loss matrix $\begin{bmatrix}1.2&0.3\\0.4&1.5\end{bmatrix}$ against two clean references. Find the optimal output-to-reference permutation selected by PIT and minimum total loss.
    2. Given two two-channel snapshots $\vec{x}_1=[1,1]^\top$ and $\vec{x}_2=[1,-1]^\top$ at a fixed frequency bin with target mask sequence $\gamma=[0.75,0.25]$, compute the normalized mask-weighted target covariance and complementary-mask covariance.
    3. Deploying this short-window separator onto tens-of-minutes continuous multi-party meetings requires adding at least what three system-level mechanisms?

    **Reference solution**:

    1. Identity assignment $(1\to 1, 2\to 2)$ sums to $1.2+1.5=2.7$; swap assignment $(1\to 2, 2\to 1)$ sums to $0.3+0.4=0.7$, so PIT selects the swap permutation with minimum total loss $0.7$.
    2. Both $\gamma$ ($0.75+0.25=1$) and $1-\gamma=[0.25,0.75]$ sum to $1$. Weighted outer products give $\mathbf R_{\mathrm{tar}} = 0.75\vec x_1\vec x_1^H+0.25\vec x_2\vec x_2^H$ ($2\times 2$ matrix with diagonal $1$ and off-diagonal $+0.5$) and $\mathbf R_{\mathrm{int}} = 0.25\vec x_1\vec x_1^H+0.75\vec x_2\vec x_2^H$ (diagonal $1$, off-diagonal $-0.5$). Note: when competing talkers and ambient noise coexist, complementary mask $1-\gamma$ aggregates **all non-target talkers plus ambient background** rather than pure stationary noise alone.
    3. Long-form meeting deployment requires at least: (i) sliding window length, hop stride, and bilateral lookahead/history buffering; (ii) inter-chunk permutation stitching, sign/polarity alignment, and overlap-add gain reconciliation (CSS); and (iii) dynamic idle-slot recycling plus global speaker embedding clustering when speaker-attributed transcripts are needed downstream.

**Chapter 9 (Source Tracking)**

13. Using `fig_tracking`, evaluate particle filtering under heavy measurement noise:

    - **Published baseline**: $N=200$ particles, measurement noise SD $7^\circ$, Gaussian-target + uniform-clutter mixture likelihood (clutter weight $0.1$), consecutive missed detections across Frames 48–57, specular boundary reflection on $[0^\circ, 120^\circ]$, and systematic resampling whenever $N_{\mathrm{eff}} < N/2$;
    - **Experimental sweep**: Increase **both** the synthetic measurement generator SD and filter argument `particle_filter_doa(..., observation_std=...)` synchronously from $7^\circ$ to $20^\circ$, running across $N=200, 500, 1000$;
    - **Controlled invariants**: Keep clutter weight, dropout interval, sector reflection rules, and $N/2$ resampling threshold identical to baseline;
    - **Logged metrics**: Full-trajectory RMSE, min/median pre-resampling `n_eff`, total resampled frames (`resampled == True`), max/median `reflection_fraction` and count of frames $\ge 5\%$, plus isolated dropout-window (Frames 48–57) RMSE.

    **Hint**: Fig. 21(b) plots post-likelihood, pre-resampling `n_eff` with orange vertical lines marking resampling steps and purple crosses marking $\ge 5\%$ boundary reflection. Update generator and filter SDs together (changing only one tests model mismatch instead), and test across independent RNG seeds on a fixed measurement trace to quantify variance reduction with $N$.

<a name="sec-17-6-4"></a>

#### 17.6.4 Engineering Budgets and Architecture Selection: Problems 14–15

**Chapter 10 (Engineering Practice)**

14. Design problem: A 6-microphone smart speaker product spec mandates `< 300 ms` end-to-end latency from the end of the user's wake word to audible chime onset. Allocate millisecond budgets across stages using §10.1's latency ledger and critical-path equations, identifying the top three bottlenecks to compress first.

    **Hint**: Account explicitly for algorithmic lookahead, DMA/hop block buffering, worst-case frame compute, thread scheduling queue wait, and wake-word back-end verification / playback trigger latency. Halving STFT window length from $32$ ms to $16$ ms trims only frame-fill wait rather than halving the entire $300$ ms chain; online WPE history overhead and two-stage cascade wake arbitration must be profiled on target silicon.

    Hands-on check: Run `.venv/bin/python -m codes.chapters.ch10.examples.ch10_engineering_baselines` and progressively inflate the two $18$ ms burst-load frames in the single-worker queue simulator, logging `deadline_misses`, `queue_high_water` (including the in-service frame), and buffer-overflow drops. This deterministic single-thread model clarifies queueing causality rather than replacing RTOS kernel jitter profiling.

**Chapter 11 (Selection Guide)**

15. Design problem: Draft an audio front-end architecture proposal for a "passenger-car 4-zone distributed 4-mic cabin + heavy low-frequency engine/road rumble at idle and highway speeds + wake-word-free full-duplex continuous conversation," justifying array placement, zone localization, spatial beamforming, and multi-channel AEC choices.

    **Hint**: Start with the [six requirement questions in §11.1](11_selection-guide.md#sec-11-1). Check sampling-rate offset across cabin modules and use white noise gain and measured vibration noise to assess low-frequency beams. Tap the digital AEC reference after mixing, EQ, and digital limiting, before the DAC or analog amplifier. If the design adds amplifier voltage or current feedback, calibrate its gain and delay separately and still measure loudspeaker distortion. Set a power budget for always-on and on-demand processing ([§10.4](10_engineering-practice.md#sec-10-4), [§11.4](11_selection-guide.md#sec-11-4)).

Furthermore, all four extended special topics include self-contained deterministic numerical and synthetic-audio exercise suites: [Extended Topic I](12_acoustic-imaging.md#sec-12-13) (`E12-01`–`E12-18`), [Extended Topic II](13_distributed-enhancement.md#sec-13-16) (`E13-01`–`E13-21`), [Extended Topic III](14_spatial-wearable-arrays.md#sec-14-11) (`E14-01`–`E14-16`), and [Extended Topic IV](15_target-extraction-diarization.md#sec-15-9) (`E15-01`–`E15-15`), served by `chapter12_exercises`–`chapter15_exercises` under `codes.chapters.ch12`–`ch15`.

<a name="sec-17-6-5"></a>

#### 17.6.5 Room Simulation: Inputs, Measurements, and Results for Problem 16

16. **Deterministic room simulation: Source distance, Direct-to-Reverberant Ratio (DRR), and DOA error comparison**. Using version-pinned `pyroomacoustics==0.10.0` to synthesize shoebox Room Impulse Responses (RIRs) targeting $T_{60}=0.6$ s, estimate single-source azimuth via our pedagogical SRP-PHAT core. Before running simulations, you can execute two clearly scoped read-only commands inside the main repo `.venv`:

    - `.venv/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --check`: validates preset room geometry and Sabine configuration parameters only. It outputs `geometry_checked_only`, requires no `pyroomacoustics`, does not run image-source synthesis, and does not audit exported WAVs;
    - `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`: read-only verification of member completeness, format, and SHA256 digests across all 21 archived assets under `room_audio/` (18 WAVs, manifest, `RESULTS.json`, and `ROOM_RESULTS.png`).

**Problem 16: Geometric inputs and image-source acoustic model**

The simulated enclosure is a closed $12\ \mathrm{m}\times 10\ \mathrm{m}\times 6\ \mathrm{m}$ shoebox room. The array geometric center sits at the room midpoint $(6,5,3)$ m, with four omnidirectional microphones arranged horizontally at $z=3$ m at offsets $(\pm0.03,\pm0.03)$ m ($6$ cm square 4-mic array). Sound speed is $c=343$ m/s and sampling rate is $f_s=16$ kHz; horizontal azimuth takes $+y$ as $0^\circ$ and increases clockwise toward $+x$.

All six test sources sit coplanar with the array ($z=3$ m): the first four are symmetric fixed positions at radial distances $1$ m and $2.5$ m along $-30^\circ$ and $+30^\circ$; the final two are drawn uniformly over $[1, 2.5]$ m and $[-60^\circ, +60^\circ]$ via a deterministic pseudo-random stream (fixed seed `20260924`). Each position uses an independently seeded $1$ s zero-mean white Gaussian noise dry excitation with zero added sensor noise; all six points inhabit a single idealized uniform-absorption shoebox rather than six independent physical rooms.

Wall energy absorption follows `inverse_sabine` in `pyroomacoustics` 0.10.0: from volume $V=12\times10\times6=720\ \mathrm{m^3}$ and surface area $S=2(12\cdot10+12\cdot6+10\cdot6)=504\ \mathrm{m^2}$ at $c=343\ \mathrm{m/s}$ and target $T_{60}=0.6\ \mathrm{s}$, uniform energy absorption $\alpha$ solves to:

$$
\alpha=\frac{24\ln(10)V}{cST_{60}}
=\frac{24\ln(10)\cdot720}{343\cdot504\cdot0.6}
\approx0.38360.\tag{17-1}
$$

Maximum reflection order follows that release's image-radius coverage rule: evaluating pairwise face-altitude scales $ab/\sqrt{a^2+b^2}$ across room dimensions yields minimum $10\cdot6/\sqrt{10^2+6^2}=60/\sqrt{136}\approx5.145$ m; substituting the unrounded value into the ceiling formula (avoid pre-rounding intermediate decimals near integer thresholds) gives `max_order` $= \lceil343\cdot0.6/(60/\sqrt{136})-1\rceil=40$.

Random phase jitter, hybrid ray tracing, and air absorption are disabled throughout, with `max_order` recorded in `RESULTS.json`. Crucially, $\alpha$ in Eq. (17-1) and nominal `"0.6 s"` are image-source **input parameters**; actual decay time must be re-measured from synthesized RIR waveforms (pinned release tracked in [`SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)).

**Problem 16: Execution command and three physical metric protocols**

To re-run room synthesis from scratch, create an isolated virtual environment installing `pyroomacoustics==0.10.0` and `matplotlib`, then invoke its interpreter from the repo root: `python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --plot /tmp/room_srp_exercise.png`. `--run` prints full JSON metrics across all six positions to stdout, while `--plot` renders a three-panel chart of 4-mic median DRR, median reverberation time estimated by the $T_{20}$ method, and SRP-PHAT absolute azimuth error.

Window cropping during localization evaluation is pivotal: after linearly convolving the $1$ s dry noise with full 4-mic RIRs, the script **passes only the leading half-open interval $[0,16000)$ samples per channel** into SRP-PHAT, excluding decaying reverb tails (see [E17-08](#e17-08)).

STFT uses a 512-sample periodic Hann window, 128-sample hop, and `center=True`, accumulating discrete bins across $300$–$2000$ Hz over a $1^\circ$ far-field grid spanning $[-80^\circ,+80^\circ]$ to report $|\hat\theta-\theta|$. Maximum diagonal aperture of the $6$ cm square is $0.06\sqrt{2}\approx0.0849$ m, strictly below half-wavelength $0.08575$ m at $2$ kHz, ruling out in-band spatial aliasing.

Direct-to-Reverberant Ratio (DRR) measures direct-path energy over total reflected energy at a given sensor. To eliminate fractional-delay filter and high-pass boundary mismatches, the script synthesizes two equal-length RIRs per source and microphone under identical geometry, sampling rate, total length, and default $10$ Hz zero-phase high-pass filter.

Specifically, it builds full response $h_{\mathrm{full}}[n]$ at wall absorption $\alpha$ and direct-only response $h_{\mathrm{direct}}[n]$ keeping the 40th-order image framework intact while setting wall energy absorption to $1$. Subtracting $h_{\mathrm{reverb}}[n] = h_{\mathrm{full}}[n] - h_{\mathrm{direct}}[n]$ and summing $E_{\mathrm{direct}}=\sum_n h_{\mathrm{direct}}[n]^2$ and $E_{\mathrm{reverb}}=\sum_n h_{\mathrm{reverb}}[n]^2$ defines single-microphone DRR:

$$\begin{aligned}
\mathrm{DRR}&=10\log_{10}\!\left(
\frac{E_{\mathrm{direct}}}{E_{\mathrm{reverb}}}\right).
\end{aligned}\tag{17-2}$$

Because time-domain RIRs are real-valued, squaring requires no modulus bars; equal direct and reflected energy gives $\mathrm{DRR}=0$ dB, with weaker reflections yielding larger positive dB. Generating a short order-0 RIR and zero-padding afterward would create mismatched $10$ Hz zero-phase high-pass boundary ringing upon subtraction (see `pyroomacoustics` 0.10.0 release details in [`SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)). Array-level summary takes the **median across the four per-mic dB values** rather than pooling raw energies before taking $10\log_{10}$ (see [E17-04](#e17-04)).

**Reverberation time estimated by the $T_{20}$ method**. On each microphone's full RIR, compute the normalized Schroeder backward energy integration curve ($0$ dB at $t=0$), fit an ordinary least-squares line of dB level versus time from the first sample $\le -5$ dB through the first sample $\le -25$ dB with slope $\beta<0$ (dB/s), and extrapolate $60$ dB decay time as $-60/\beta$—the $T_{20}$-method reverberation time; the subscript 20 identifies the fitted decay range, while $-20/\beta$ is only the time taken to decay by $20$ dB (noisy/truncated failure modes analyzed in [E17-12](#e17-12)).

Checking Mic 1 at `"fixed_near_left"` ($1$ m, $-30^\circ$): $E_{\mathrm{direct}}\approx0.96774$ and $E_{\mathrm{reverb}}\approx0.24448$ give $\mathrm{DRR}\approx5.975$ dB, with 4-mic median $5.755\ \mathrm{dB}$; fitting $[-5,-25]$ dB gives slope $\beta\approx-109.682$ dB/s and extrapolated $-60/(-109.682)\approx0.547$ s.

**Problem 16: Six-position summary table and figure walkthrough**

Baseline assets were generated in an isolated environment running `pyroomacoustics==0.10.0` at order 40 with a fixed RIR construction thread count of 2 so `float32` accumulation order stays reproducible. [`RESULTS.json`](../codes/chapters/appendix_b/room_audio/RESULTS.json) archives environment metadata and source digests. The table below reports the four-microphone medians of $T_{20}$-method reverberation time and DRR to three decimal places alongside SRP grid outputs $[-29,29,-32,32,-40,3]^\circ$; read unrounded `float64` values from `RESULTS.json` when differencing:

| Source Position | Distance (m) | True Azimuth (°) | $T_{20}$-method reverberation time (s) | DRR (dB) | SRP Azimuth (°) | Abs. Error (°) |
|---|---:|---:|---:|---:|---:|---:|
| Fixed Near Left | 1.000 | −30.000 | 0.546 | 5.755 | −29 | 1.000 |
| Fixed Near Right | 1.000 | +30.000 | 0.546 | 5.755 | +29 | 1.000 |
| Fixed Far Left | 2.500 | −30.000 | 0.553 | −2.113 | −32 | 2.000 |
| Fixed Far Right | 2.500 | +30.000 | 0.553 | −2.113 | +32 | 2.000 |
| Seeded Position 1 | 1.099 | −41.244 | 0.555 | 4.866 | −40 | 1.244 |
| Seeded Position 2 | 1.973 | +2.396 | 0.563 | −0.003 | +3 | 0.604 |

![Room simulation results across six source positions comparing 4-mic median DRR, T20-method reverberation time, and SRP-PHAT absolute azimuth error](../codes/chapters/appendix_b/room_audio/ROOM_RESULTS.png)

Each panel uses the same six positions from left to right. The top panel shows the median DRR across four microphones. At “Seeded Position 2” ($1.973$ m), its unrounded value is $-0.00304$ dB, close to the $0$ dB critical-distance boundary. The middle panel compares the $0.6$ s Sabine input (dashed line) with median reverberation times estimated from the simulated RIRs by the $T_{20}$ method ($0.546$–$0.563$ s). The bottom panel shows the absolute azimuth error of SRP-PHAT on a $1^\circ$ grid.

**Problem 16: Image-order convergence spot-check, companion audio, and interpretation boundaries**

On `"Fixed Near Left"`, comparing order 32 against order 40 alters the four-microphone median $T_{20}$-method reverberation time by just $\approx 2.08\times10^{-6}$ s and median DRR by $\approx 7.55\times10^{-7}$ dB—well inside the $0.02$ s and $0.5$ dB tolerances. To audit order 48 across all six positions, run `python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --max-order 48` in an isolated environment against `RESULTS.json`.

Companion audio comprising 18 PCM16 WAVs—6 mono dry sources, 6 four-channel full room outputs, and 6 four-channel direct-only outputs—is archived in `codes/chapters/appendix_b/room_audio/`. Metadata, common gain, and SHA256 hashes reside in [`MANIFEST.json`](../codes/chapters/appendix_b/room_audio/MANIFEST.json), with a listening guide in [six-position room simulation listening guide](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#201-six-position-image-source-room-simulation-and-srp-phat-dedicated-manifest-18-wavs-e17-03e17-08-capstone-16).

All 18 WAVs share one export gain, preserving propagation delays and relative levels. The six dry sources last $1$ s each. The twelve four-channel outputs preserve the full linear-convolution length. To reproduce the SRP bearings in the table, use samples with indices $0\le n<16000$ ($1$ s) from each channel of the full room output. Lower playback volume before listening to the white-noise stimuli.

Avoid over-extrapolating these six rows: moving from $1$ m to $2.5$ m along $\pm30^\circ$ lowers DRR while raising error from $1^\circ$ to $2^\circ$, yet simultaneously alters wall-reflection geometry and independent noise realizations; gain/phase mismatch, ambient noise, and 3D elevation are excluded.

<a name="sec-17-6-6"></a>

#### 17.6.6 Open-Source System Audit: Problem 17

17. **(Research extension)** Select one CHiME-8 distant multi-speaker ASR system technical report (from the §17.3 references), draw its complete deployed front-end dataflow diagram, and map it module by module against Chapter 10 Fig. 22's reference front-end pipeline (see also Chapter 8 Fig. 37 for the GSS separation branch).

    Verify the presence and exact ordering of DOA localization, diarization, GSS/statistical beamforming, single-channel post-filtering, and pretrained ASR back-end (do not assume all top systems share a single template), identifying whether cross-array generalization stems from multi-geometry training data or analytical spatial clustering at inference.

Below begins **Part 2 of this section (quantitative verification and counterexample exercises `E17-01`–`E17-13`)**: `E17-01` (`exercises_engineering.py`) and `E17-02` (`interpolation_exercise.py`) dissect audio normalization and fractional-delay distortion; `E17-03`–`E17-06`, `E17-08`, and `E17-10`–`E17-12` audit the room-acoustics and reverberation metric boundaries of Problem 16; and `E17-07`, `E17-09`, and `E17-13` cover reproduction evidence tiers, TAC channel symmetry, and full-chain cascaded fault attribution. Exercises `E17-03`–`E17-13` are verified jointly via `.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments`.

<a name="sec-17-6-7"></a>

#### 17.6.7 Supplementary Calculation: Peak Normalization in Listening Tests

<a id="e17-01"></a>

**E17-01: What physical quantity does per-file peak normalization erase?** This exercise is the WAV-level counterpart to [Chapter 1 E01-02](01_problem-definition.md#e01-02): whereas `E01-02` shows uniform scaling leaves SNR unchanged, here we audit how independent per-file peak normalization erases physical level attenuation across exported WAVs. Consider two 4-sample sequences $a=[0,0.4,-0.4,0]$ and $b=[0,0.2,-0.2,0]$ (arithmetic fixture, not speech). Compute their level difference in dB, and contrast exporting with "common fixed gain $2$" versus "independent per-file peak normalization."

**Reference solution**: Sequence $b$ has half the amplitude of $a$, sitting $20\log_{10}2\approx6.0206$ dB lower. Multiplying both by common gain $2$ yields peaks $0.8$ and $0.4$, preserving the exact $6.0206$ dB physical attenuation; dividing each independently by its own peak turns **both** into $[0,1,-1,0]$ with zero difference—erasing physical attenuation completely.

Run `E17-01` in `.venv/bin/python -m codes.chapters.ch00.cross_chapter.exercises_engineering` to verify (listening fixtures in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md)). When evaluating AEC residual echo or AGC steady-state gain, avoid peak-normalizing before/after clips independently; if loudness-matched blind listening is needed for timbre comparison, archive unnormalized scoring WAVs separately.

![Figure 30: Synthetic audio counterexamples of correlated noise, inverted polarity, and ill-conditioned inversion](../figures_en/fig30_audio_counterexamples.png)

Figure 30 uses $16$ kHz, $2$ s PCM16 synthetic fixtures—generated with shared intra-group export gain and fixed seed `20260923` (13 WAVs in [Audio Manual entries on polarity, correlated noise, and propagation](../codes/chapters/ch00/research_en/05_exercises_and_audio.md))—to illustrate three classic physical and numerical pitfalls **from top to bottom**:

- **Subplot (a) Noise correlation limiting averaging gain**: With delay-aligned target speech and additive noise SD $0.07$ per mic, equal-weight two-mic averaging reduces output noise RMS as expected when channel noises are independent, yet yields zero noise reduction when both channels carry an identical correlated noise copy.
- **Subplot (b) Target cancellation from inverted microphone polarity**: With target gains $+1$ and $-0.9$ ($500$–$510$ ms zoom), naive averaging without noticing Mic 2's inverted polarity cancels target amplitude down to $0.05\times$, whereas flipping Mic 2's sign restores $0.95\times$ immediately.
- **Subplot (c) Noise blow-up from direct inversion of an ill-conditioned mixing matrix**: Directly inverting two known $2\times 2$ mixing matrices of condition numbers $3$ (well-conditioned) versus $199$ (ill-conditioned) under identical input sensor noise SD $0.003$ magnifies weak input noise dramatically in the ill-conditioned case. Bars show fixed-seed realizations rather than Monte Carlo expectations, and distinct physical setups are not ranked across subplots.

<a name="sec-17-6-8"></a>

#### 17.6.8 Fractional Delay: Why Amplitude Changes Even When Delay Is Exact

<a id="e17-02"></a>

**E17-02: Can two cascaded half-sample linear interpolators replace an exact one-sample integer delay?** This exercise complements [Chapter 2 E02-20](02_basics-signal-model.md#e02-20): whereas `E02-20` examines how single-stage half-sample interpolation degrades DSB gain and blocking-matrix nulls, here we derive the cascaded two-stage frequency response and audit exported PCM16 WAV readback.

At $f_s=16$ kHz, an input sums a $500$ Hz tone and a $6000$ Hz tone each of amplitude $0.18$. Implement "single half-sample delay" and "two cascaded half-sample delays" via 2-tap causal linear interpolation, derive and compute output amplitude ratios and dB losses at both frequencies, and determine whether cascading two half-sample linear interpolators reproduces a pure one-sample delay. The analysis focuses strictly on fixed fractional-delay FIR frequency response rather than SRO estimation.

**Reference solution**:

**Step 1: Discrete-time frequency response of 2-tap linear interpolation**. For fractional delay $\alpha\in[0,1]$ samples, 2-tap causal linear interpolation takes the convex combination $y[n]=(1-\alpha)x[n]+\alpha x[n-1]$. For example, $\alpha=0.5$ outputs midpoint $0.4$ between $0.2$ and $0.6$, drawing a straight chord blind to true bandlimited curvature; compare J. O. Smith III, [Fractional Delay Filtering by Linear Interpolation Figs. 4.1–4.2](https://ccrma.stanford.edu/~jos/pasp/Fractional_Delay_Filtering_Linear.html).

Substituting $x[n]=e^{\mathrm{j}\Omega_{\mathrm{d}} n}$ ($\Omega_{\mathrm{d}}=2\pi f/f_s$ rad/sample) into the difference equation gives $y[n]=(1-\alpha)e^{\mathrm{j}\Omega_{\mathrm{d}} n}+\alpha e^{\mathrm{j}\Omega_{\mathrm{d}}(n-1)}$; factoring out $e^{\mathrm{j}\Omega_{\mathrm{d}} n}$ yields the discrete-time frequency response:

$$\begin{aligned}
H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=(1-\alpha)+\alpha e^{-\mathrm{j}\Omega_{\mathrm{d}}},\\
y[n]&=H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})e^{\mathrm{j}\Omega_{\mathrm{d}} n}.
\end{aligned}\tag{17-3}$$

Multiplying $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$ by its conjugate and applying $\cos\Omega_{\mathrm{d}}=1-2\sin^2(\Omega_{\mathrm{d}}/2)$ to $2\alpha(1-\alpha)\cos\Omega_{\mathrm{d}}$ gives exact power gain:

$$
\lvert H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})\rvert^2
=1-4\alpha(1-\alpha)\sin^2(\Omega_{\mathrm{d}}/2).\tag{17-4}
$$

Equation (17-4) equals $1$ solely at integer endpoints $\alpha\in\{0,1\}$ or DC $\Omega_{\mathrm{d}}=0$; for every $0<\alpha<1$ and $\Omega_{\mathrm{d}}\in(0,\pi]$, $\lvert H_\alpha\rvert^2<1$, imparting low-pass high-frequency roll-off. Note that Eq. (17-4) is the exact discrete 2-tap filter response, distinct from continuous-time tent-kernel $\mathrm{sinc}^2$.

**Non-symmetric fractional delays additionally introduce phase (group-delay) error**. Take $\alpha=1/4$ at $f=f_s/4$ ($\Omega_{\mathrm{d}}=\pi/2$): Eq. (17-3) gives $H_{1/4}(e^{\mathrm{j}\pi/2})=(3-\mathrm{j})/4$ with magnitude $\sqrt{10}/4\approx0.7906$ and phase $-\arctan(1/3)\approx-0.3218$ rad, deviating from ideal $-\Omega_{\mathrm{d}}/4=-\pi/8\approx-0.3927$ rad. Zero phase error at $\alpha=1/2$ below is a special symmetry property of $[1/2,1/2]$ that does not hold for general $\alpha\ne 1/2$.

**Step 2: Half-sample delay $\alpha=1/2$ and two-stage cascade**. Setting $\alpha=1/2$ in Eq. (17-3) and factoring out $e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}$ collapses the sum into a real cosine, squared upon cascading twice:

$$\begin{aligned}
H_{1/2}(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=e^{-\mathrm{j}\Omega_{\mathrm{d}}/2}\cos(\Omega_{\mathrm{d}}/2),\\
H_{1/2}^2(e^{\mathrm{j}\Omega_{\mathrm{d}}})
&=e^{-\mathrm{j}\Omega_{\mathrm{d}}}\cos^2(\Omega_{\mathrm{d}}/2).
\end{aligned}\tag{17-5}$$

Over $0\le f<f_s/2$, $\cos(\Omega_{\mathrm{d}}/2)>0$, so single-stage phase matches $0.5$ samples and two-stage phase matches $1$ sample; yet whereas pure delay $z^{-1}$ has unit magnitude $|e^{-\mathrm{j}\Omega_{\mathrm{d}}}|=1$ everywhere, cascading two half-sample interpolators multiplies magnitude by $\cos^2(\Omega_{\mathrm{d}}/2)$ (vanishing at Nyquist $\Omega_{\mathrm{d}}=\pi$). Evaluating Eq. (17-5) at $500$ Hz and $6000$ Hz ($20\log_{10}|H|$ doubles upon cascading):

| Tone Frequency $f$ | Half-Angle $\Omega_{\mathrm{d}}/2=\pi f/f_s$ | 1-Stage Ratio $\cos(\Omega_{\mathrm{d}}/2)$ | 2-Stage Ratio $\cos^2(\Omega_{\mathrm{d}}/2)$ | 1-Stage Gain | 2-Stage Gain |
|---|---|---|---|---|---|
| 500 Hz | $\pi/32$ | 0.995185 | 0.990393 | −0.04 dB | −0.08 dB |
| 6000 Hz | $3\pi/8$ | 0.382683 | 0.146447 | −8.34 dB | −16.69 dB |

Multiplying initial amplitude $0.18$ shows the $6000$ Hz tone shrinks to $0.18\times0.382683\approx0.068883$ after one stage and $0.026360$ ($-16.69$ dB) after two stages—showing that $-0.08$ dB accuracy at $500$ Hz does not imply wideband treble transparency. In the time domain, convolving $[1/2,1/2]*[1/2,1/2]=[1/4,1/2,1/4]$ smears energy across three taps rather than reproducing pure unit delay $[0,1,0]$.

![Figure 36: Analytical magnitude response and PCM16 measurements of 2-tap linear fractional delay](../figures_en/fig36_interpolation_error.png)

Figure 36 contrasts the analytical derivation above against archived PCM16 readback vertically on a $2$ s two-tone fixture with $20\ \mathrm{ms}$ linear fades and common export gain $1$. In the **top panel** (a), continuous solid and dashed curves trace Eq. (17-5) analytically while **open circles and open squares** measure single-stage and two-stage amplitude ratios directly from exported PCM files; in the **bottom panel** (b), the same PCM amplitude ratios are converted to dB attenuation using distinct bar hatching for single-stage versus two-stage cascades.

**Audio readback verification and filter selection lesson**. Checking the [four interpolation WAV files](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#52-one-sample-alignment-error-and-linear-fractional-delay-distortion-main-manifest-8-wavs-e01-05-e02-20-e17-02) over the steady interior window $[1600,30400)$—spanning $0.1$–$1.9$ s, where $N=28800$ samples equal $900$ cycles at $500$ Hz and $10800$ cycles at $6000$ Hz—extracts exact tone amplitudes via $\frac{2}{N}|\sum_n x[n]e^{-\mathrm{j}2\pi fn/f_s}|$ divided by ideal continuous-time shifted references.

Run `.venv/bin/python -m codes.chapters.appendix_b.interpolation_exercise` to verify analytical versus PCM16 readback agreement. Time-domain beamformers and asynchronous resamplers should audit passband droop, group-delay flatness, and filter state continuity up to the highest operating frequency. Windowed-sinc FIR and all-pass Thiran interpolators offer distinct compute trade-offs; for C++ STK `DelayL` API and state-reset audits, see [the STK DelayL study in the Industrial Deployment Research Manual](../codes/chapters/ch00/research_en/03_industrial_deployment.md#i29stkdelayl).

<a id="e17-03"></a>

#### E17-03: Across the Six Positions, Does Greater Distance Always Mean Larger DOA Error?

**Inputs and audit protocol**. Reading Problem 16's archived six-row summary and unrounded [`RESULTS.json`](../codes/chapters/appendix_b/room_audio/RESULTS.json) without re-running synthesis, compare $1$ m near versus $2.5$ m far pairs along $\pm30^\circ$ first, then inspect the two seeded positions to test whether localization error increases monotonically with distance.

**Reference solution**: Along symmetric $\pm30^\circ$, displayed DRR drops from $5.755$ dB to $-2.113$ dB—a shift of $-7.868$ dB from 3-decimal rounded entries, or $\Delta\mathrm{DRR}=-7.869$ dB on both sides when differencing unrounded `float64` JSON values first—while SRP error rises from $1.000^\circ$ to $2.000^\circ$ ($+1.000^\circ$). Note two coupled confounders: left and right halves inhabit one mirror-symmetric shoebox rather than two independent rooms, and all six positions draw independent white-noise realizations rather than reusing one dry waveform—mixing stimulus realization variance with wall-proximity reflection geometry.

Now inspect the two seeded positions: `"Seeded Position 1"` at $1.099$ m has $1.244^\circ$ error, whereas `"Seeded Position 2"` nearly twice as far away at $1.973$ m ($\mathrm{DRR}\approx 0$ dB) has **smaller** error $0.604^\circ$, sitting at $+2.396^\circ$ near broadside with a smaller $1^\circ$-grid rounding offset to $+3^\circ$. This counterexample refutes naive monotonic error-versus-range assumptions without implying greater distance helps localization either—bearing, grid alignment, and mirror reflections all co-vary.

Run `E17-03` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py) to audit the unrounded deltas. Isolating a pure single-factor range effect requires fixing one excitation along a fixed ray, refining the azimuth grid to sub-degree steps, and logging individual wall reflection DOAs.

<a id="e17-04"></a>

#### E17-04: Can Pooled 4-Mic Energy Replace the Median of Per-Mic DRRs?

Construct four-microphone direct and reverberant RIR energy pairs $(E_{\mathrm d},E_{\mathrm r})$ equal to $(1,1)$, $(4,1)$, $(1,4)$, and $(4,1)$, computing DRR via both "median of per-mic DRRs" and "ratio of pooled total energies"; then take short sequences $h_{\mathrm d}=[1,0]$, $h_{\mathrm r}=[0,1/2]$, and excitation $x=[1,1]$ to verify why total convolved output energy does not equal the sum of direct-only and reverberant-only output energies.

**Reference solution**:

**Step 1: Per-microphone median versus pooled-energy ratio**. Evaluate Eq. (17-2) per sensor:

| Mic # | Direct Energy $E_{\mathrm d}$ | Reverb Energy $E_{\mathrm r}$ | Per-Mic DRR (dB) |
|---|---:|---:|---:|
| 1 | 1 | 1 | $0$ |
| 2 | 4 | 1 | $10\log_{10}4\approx6.0206$ |
| 3 | 1 | 4 | $10\log_{10}(1/4)\approx-6.0206$ |
| 4 | 4 | 1 | $10\log_{10}4\approx6.0206$ |

Sorting $[-6.0206,\ 0,\ 6.0206,\ 6.0206]$ gives 4-mic median DRR $(0+6.0206)/2\approx3.0103$ dB; pooling $\sum E_{\mathrm d}=10$ over $\sum E_{\mathrm r}=7$ first gives $10\log_{10}(10/7)\approx1.5490$ dB. The median summarizes typical single-channel conditions robustly against outlier sensors, whereas pooled energy is dominated by high-gain channels—Problem 16 reports the median of per-mic DRRs, so never substitute pooled energy under that column header.

**Step 2: Impulse-response energy sum versus convolved output waveform energy**. Full linear convolution yields $y_{\mathrm d}=[1,1,0]$ ($\|y_{\mathrm d}\|^2=2$) and $y_{\mathrm r}=[0,1/2,1/2]$ ($\|y_{\mathrm r}\|^2=1/2$), whose sum $y_{\mathrm d}+y_{\mathrm r}=[1,3/2,1/2]$ has total energy:

$$
\|y_{\mathrm d}+y_{\mathrm r}\|^2
=\|y_{\mathrm d}\|^2+\|y_{\mathrm r}\|^2
+2\langle y_{\mathrm d},y_{\mathrm r}\rangle
=2+\tfrac12+1=\tfrac72.
$$

Constructive overlap at $n=1$ adds cross-term $2\langle y_{\mathrm d},y_{\mathrm r}\rangle=1$, showing total output energy under colored or finite-length inputs generally differs from $\|y_{\mathrm d}\|^2+\|y_{\mathrm r}\|^2$ (`E17-04` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).

<a id="e17-05"></a>

#### E17-05: How One Microphone Pair and One Frequency Bin Score an SRP Candidate Direction

Following §4.2's cross-spectrum conjugation convention $X_1(f)X_2^*(f)$ and TDOA definition $\tau_{12}=t_1-t_2$: place two omnidirectional microphones $d=0.04$ m apart along the $x$-axis at $c=343$ m/s and $f=1000$ Hz, receiving a far-field plane wave from $\theta_{\mathrm{true}}=+30^\circ$. Compute the true relative delay $\tau_{12}$, ideal PHAT-normalized cross-spectrum phase, and single-bin real SRP scores at candidate bearings $-30^\circ, 0^\circ, +30^\circ$.

**Reference solution**: Azimuth is positive clockwise from broadside $+y$ toward $+x$ (Mic 2 side). A plane wave from $+30^\circ$ hits Mic 2 before Mic 1 ($t_1>t_2$), giving positive TDOA $\tau_{12}=d\sin 30^\circ/c = 0.020/343\ \mathrm{s} \approx 58.3090\ \mu\mathrm{s}$.

At $f=1000$ Hz, ideal noiseless PHAT-normalized cross-spectrum phase is $-\phi$ where $\phi=2\pi f\tau_{12}\approx0.366366$ rad. With candidate steering phase $\psi(\theta)=2\pi fd\sin\theta/c$, the single-pair single-bin real SRP contribution $s(\theta)=\cos[\psi(\theta)-\phi] = \operatorname{Re}\{e^{\mathrm{j}[\psi(\theta)-\phi]}\}$ (§4.3) evaluates across three symmetric candidates to:

| Candidate Bearing $\theta$ | Candidate Delay $\tau(\theta)$ | Residual Phase | Single-Bin Real Score $s(\theta)$ |
|---|---|---|---:|
| $-30^\circ$ | $-\tau_{12}$ | $-2\phi$ | $\cos(2\phi)\approx0.743349$ |
| $0^\circ$ | $0$ | $-\phi$ | $\cos\phi\approx0.933635$ |
| $+30^\circ$ | $+\tau_{12}$ | $0$ | $1$ |

At true bearing $+30^\circ$, compensating shift $+\phi$ cancels $-\phi$ to reach the theoretical ceiling $1$; swapping Mic 1 and Mic 2 indices requires negating both cross-spectrum phase and candidate delay together lest bearings mirror left-to-right. Because a single high-frequency bin suffers $2\pi$ wrapping and a single linear baseline suffers cone-of-confusion ambiguity, Problem 16 pools all 6 pairs of the 4-mic square across all discrete bins in $300$–$2000$ Hz (`E17-05` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).

<a id="e17-06"></a>

#### E17-06: What Shared Export Gain and Peak Correlation Lag Reveal in the Room WAVs

Parse [`MANIFEST.json`](../codes/chapters/appendix_b/room_audio/MANIFEST.json) and the three published $16$ kHz PCM16 WAVs for `"Fixed Near Left"`—the mono $16000$-sample dry source, 4-channel $38497$-frame full room output, and 4-channel $38497$-frame direct-only output—read-only without re-running synthesis. Answer two questions: (1) why do the three files exhibit different peak amplitudes despite sharing one export gain? (2) can the source-to-microphone cross-correlation peak lag be multiplied directly by sound speed to recover room distance?

**Reference solution**:

**Question 1: Why do the three files have different peaks despite sharing one export gain?** Pre-quantization `float64` peak amplitudes are $\approx 4.11995$ (dry source), $5.15997$ (full room), and $4.05164$ (direct-only); to fit all 18 room WAVs inside $[-1,1)$ without clipping, the exporter multiplies all 18 files by a single shared scalar $g\approx0.151697$, scaling those peaks to $\approx 0.624984$, $0.782752$, and $0.614621$ (up to $1/32768$ PCM16 rounding). Distinct file peaks confirm that **true room multipath superposition and $1/r$ attenuation ratios are preserved** rather than erased by per-file normalization, though instantaneous peak ratios never substitute for integrated squared-energy DRR.

**Question 2: Can the source-to-microphone cross-correlation peak lag be multiplied directly by sound speed to recover room range?** From manifest coordinates, Euclidean distance from `"Fixed Near Left"` to Mic 1 is $\approx 1.011811$ m, or $1.011811\times16000/343\approx47.198$ acoustic propagation samples. Yet cross-correlating the published dry PCM against the 4-channel direct-only PCM peaks at lags $+87, +89, +85, +86$ samples—Mic 1's $87$ samples exceed pure acoustic flight by **$40$ samples**.

The extra offset comes from `pyroomacoustics`'s default $81$-tap symmetric windowed fractional-delay filter, whose causal group delay adds $(81-1)/2=40$ samples to every channel. That shared offset cancels out in pairwise TDOAs across microphones, whereas multiplying raw lag $87$ by $c/f_s$ yields an erroneous $1.865$ m range (`E17-06` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).

<a id="e17-07"></a>

#### E17-07: Does Seeing Public Source Code Mean Reproducing a Paper?

In technical surveys or experimental reports, given three verification evidence packages A, B, and C of increasing depth (table below), define the strongest permissible claim each package supports and explain why earlier stages cannot be skipped.

**Reference solution.** Package A records the official source URL, the complete commit identifier, and the license text. Package B also checks out and builds that revision with its dependencies, then runs one inference entry point on a short synthetic sequence. This establishes that the entry point ran in the recorded environment. Package C obtains the weights and evaluation corpus under their licenses. It matches the preprocessing, splits, hyperparameters, baselines, and official scorer, and archives per-utterance scores, failures, and hardware details for comparison with the paper.

| Evidence Tier | Pinned Source & License | Local Build & Toy Forward Run | Matched Weights, Test Set, Scorer & Baselines | Strongest Permissible Claim in Technical Reports |
|---|---|---|---|---|
| Package A | Yes | No | No | Located and audited commit-pinned upstream source entry; zero build or runtime evidence |
| Package B | Yes | Yes | No | Verified target entry point executes under logged software/hardware; zero paper-score reproduction evidence |
| Package C | Yes | Yes | Yes | Quantifies exact delta against published tables; claims reproduction only if delta falls within pre-declared tolerance |

Public readability, toy execution, and leaderboard reproduction sit on three separate rungs—and an open-source code license (such as Apache-2.0) never automatically grants commercial rights over model checkpoints or evaluation corpora (`E17-07` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).

<a id="e17-08"></a>

#### E17-08: Why Scoring the Leading 1 Second vs. the Full Room WAV Yields Different SRP Bearings

Across all six archived 4-channel `*_full.wav` files from Problem 16, run identical SRP-PHAT localization using a 512-sample periodic Hann window, 128-sample hop, `center=True`, and the $300$–$2000$ Hz band. Evaluate first on the leading $16000$ samples ($1$ s on the receiver timeline) and then on the full WAV. Analyze why five of six positions exhibit systematic bearing shifts.

**Reference solution.** Verify SHA256 digests, channel ordering, and $16$ kHz PCM16 format against [`MANIFEST.json`](../codes/chapters/appendix_b/room_audio/MANIFEST.json) first, decoding via $/ 32768$. Crop the PCM before running the centered STFT. The cropped run's last two frames are zero-padded where they extend beyond the cut. The corresponding frames in the full run contain actual samples there.

At `"Fixed Near Left"`, cropping `[0, 16000)` peaks at $-29^\circ$ with a mean cosine alignment score of $\approx 0.843335$. Scanning all $38497$ samples lowers the score to $\approx 0.460251$ and shifts the peak by $-6^\circ$ to $-35^\circ$.

| Source Position | Full WAV Frames | Leading 1 s SRP Bearing | Full-File SRP Bearing | Full Minus 1 s |
|---|---:|---:|---:|---:|
| Fixed Near Left | 38497 | $-29^\circ$ | $-35^\circ$ | $-6^\circ$ |
| Fixed Near Right | 38497 | $+29^\circ$ | $+35^\circ$ | $+6^\circ$ |
| Fixed Far Left | 38532 | $-32^\circ$ | $-41^\circ$ | $-9^\circ$ |
| Fixed Far Right | 38532 | $+32^\circ$ | $+39^\circ$ | $+7^\circ$ |
| Seeded Position 1 | 38507 | $-40^\circ$ | $-47^\circ$ | $-7^\circ$ |
| Seeded Position 2 | 38478 | $+3^\circ$ | $+3^\circ$ | $0^\circ$ |

The table above is recomputed independently from **quantized PCM** by [`E17-08` in `appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py). It matches Problem 16's pre-quantization `float64` leading-16000-sample peaks on the $1^\circ$ grid despite tiny floating-point spectrum differences, showing why data provenance should always be stated explicitly.

Five of the six bearings shift by $6^\circ$–$9^\circ$ when scoring the full file. The dry excitation stops at $1$ s on the source timeline. Propagation delay puts the final direct arrivals after $1$ s on the receiver timeline, followed by a reverberation tail.

For each microphone pair, PHAT retains the unit-magnitude phase only in time-frequency bins above the magnitude gate and assigns zero to the rest. Reflections that pass the gate can move the peak, while zero-valued frames can also lower the full-window mean score. In speech localization, voice activity detection (VAD) can help select intervals for accumulating the spatial spectrum.

<a id="e17-09"></a>

#### E17-09: Why TAC's Pooled Mean Is Permutation-Invariant While Per-Channel Outputs Are Only Equivariant

Consider $M$-channel scalar features $x_m\ (m=1,\ldots,M)$ inside one frame. Following the Transform–Average–Concatenate (TAC) dataflow from the [original paper §2.1 Eqs. (1)–(4)](https://arxiv.org/html/1910.14104v3), each channel passes through shared mapping $P$, the cross-channel arithmetic mean passes through shared global mapping $R$, per-channel and global features concatenate into shared fusion mapping $S$, and residual $x_m$ is added back:

$$
 u_m=P(x_m),\quad \bar u=\frac1M\sum_{m=1}^M u_m,\quad
 o_m=x_m+S\bigl([u_m,R(\bar u)]\bigr).\tag{17-6}
$$

Fix deterministic linear maps $P(x)=2x$, $R(z)=z$, and $S([u,v])=u+v$. On baseline 2-channel input $x=[1,3]$, hand-calculate $\bar u$ and $o$ for "original order," "swapped channels," "duplicating Channel 1 only ($M=3$)," and "balanced duplication of both channels ($M=4$)," and explain the variable-channel zero-padding mask trap.

**Reference solution**: On $x=[1,3]$, $u=[2,6]$ and $\bar u=(2+6)/2=4$, giving $o_1=1+2+4=7$ and $o_2=3+6+4=13$:

| Input Channel Vector | Pooled Global Mean $\bar u$ | Per-Channel Output $o$ |
|---|---|---|
| Baseline 2-ch $[1,3]$ | $4$ | $[7,13]$ |
| Permuted order $[3,1]$ | $4$ | $[13,7]$ |
| Unbalanced duplicate $[1,1,3]$ | $10/3$ | $[19/3,19/3,37/3]$ |
| Balanced duplicate $[1,3,1,3]$ | $4$ | $[7,13,7,13]$ |

Three structural properties stand out: (1) permuting channel order leaves $\bar u=4$ **permutation-invariant**, while per-channel residuals and $P,S$ permute outputs synchronously to $[13,7]$ (**permutation-equivariant**); (2) duplicating Channel 1 alone into $[1,1,3]$ inflates its mean weight from $1/2$ to $2/3$, altering **every** channel's output; (3) only balanced replication $[1,3,1,3]$ scales numerator and denominator equally by $2$ to preserve $\bar u=4$ (`E17-09` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).

**Variable-microphone zero-padding and upstream contract traps**. Padding 2-mic sample $[1,3]$ to 3-channel batch tensor $[1,3,0]$ requires a valid-channel mask averaging only the first two active channels ($\bar u=4$); averaging unmasked zeros drags the mean down to $(2+6+0)/3=8/3$. Even subtler: permuting a padded tensor to $[0,3,1]$ requires permuting the validity mask alongside it rather than hardcoding a prefix slice `[:num_mic]`.

Auditing pinned FaSNet source in [`tac_contracts_current.json`](../codes/chapters/appendix_b/reports/tac_contracts_current.json) confirms that its variable-mic branch slices prefixes `[:num_mic]` while its outer wrapper hardcodes Channel 0 as the output waveform reference—proving that local block equivariance does not automatically render an entire end-to-end network immune to arbitrary channel reordering or padding placement.

<a id="e17-10"></a>

#### E17-10: Common Scaling Leaves DRR Invariant—Why Does Naive Squaring Fail?

Mathematically, multiplying both real direct component $h_{\mathrm d}[n]$ and reflected component $h_{\mathrm r}[n]$ by any non-zero constant $c\ne 0$ leaves Eq. (17-2) DRR invariant. Derive a log-scale decomposition avoiding floating-point squaring overflow/underflow, and test numerical stability under extreme scaling on $h_{\mathrm d}=[1,0]$, $h_{\mathrm r}=[0,1/2]$, and a $2\ \mathrm{s}$ exponential decay sequence.

**Reference solution**: In IEEE-754 `float64` (normal magnitude range $\approx 10^{-308}$–$10^{308}$), naive $\sum h[n]^2$ overflows to `inf` above $\sim 10^{154}$ and underflows to `0.0` (`0.0 / 0.0 = nan`) below $\sim 10^{-154}$. Extracting per-component peak magnitudes $s_{\mathrm d}=\max_n\lvert h_{\mathrm d}[n]\rvert>0$ and $s_{\mathrm r}=\max_n\lvert h_{\mathrm r}[n]\rvert>0$ first, then accumulating bounded $[0,1]$ normalized sums $q_{\mathrm d}=\sum_n(h_{\mathrm d}[n]/s_{\mathrm d})^2 \ge 1$ and $q_{\mathrm r}=\sum_n(h_{\mathrm r}[n]/s_{\mathrm r})^2 \ge 1$, rewrites Eq. (17-2) as a log-difference:

$$\begin{aligned}
\mathrm{DRR}&=20(\log_{10}s_{\mathrm d}-\log_{10}s_{\mathrm r})\\
&\quad+10(\log_{10}q_{\mathrm d}-\log_{10}q_{\mathrm r}).
\end{aligned}\tag{17-7}$$

Equation (17-7) shifts order-of-magnitude spans into linear $20\log_{10}s$ subtraction without forming extreme squared ratios. If either component is identically zero, [`room_metrics.py`](../codes/chapters/appendix_b/core/room_metrics.py) raises an explicit zero-energy exception rather than fabricating a finite sentinel.

- **Extreme common scaling and cross-scale ratios**: On $h_{\mathrm d}=[1,0], h_{\mathrm r}=[0,1/2]$ (exact $\mathrm{DRR}=10\log_{10}4\approx6.0206\ \mathrm{dB}$), scaling both well beyond the `float64` squaring ceiling ($10^{\pm 160}$ and beyond) still outputs $6.0206\ \mathrm{dB}$ cleanly; with single-sample amplitudes $10^{160}$ and $10^{-160}$, Eq. (17-7) yields exact $6400\ \mathrm{dB}$ even though energy ratio $10^{640}$ exceeds `float64` range.
- **Scale invariance of Schroeder backward integration**: Dividing by $\max_n\lvert h[n]\rvert$ before computing $10\log_{10}(E[n]/E[0])$ makes the $32000$-sample ($f_s=16000\ \mathrm{Hz}$) exponential yield identical extrapolated $T_{60}$ under arbitrary extreme common amplitude scaling (`E17-10` in [`appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py)).
- **Additive absorption boundary**: Distinguish post-hoc squaring overflow from input loss via floating-point absorption—if direct $1$ and reflection $10^{-20}$ are added at the same sample before storage in `float64`, the sum rounds to exact `1.0` and no log formula can recover the vanished component afterward.

<a id="e17-11"></a>

#### E17-11: Do Two Equal-DRR Short RIRs Share the Same Frequency Response and Actual PCM Output?

Take two causal length-3 real discrete RIRs sharing direct path $h_{\mathrm d}=[1,0,0]$ with same-sign reflections $h_{\mathrm r}^{(A)}=[0,\tfrac12,\tfrac12]$ versus opposite-sign reflections $h_{\mathrm r}^{(B)}=[0,\tfrac12,-\tfrac12]$, forming $h^{(i)}=h_{\mathrm d}+h_{\mathrm r}^{(i)}$ ($i\in\{A,B\}$). (1) Find their channel DRRs and compare frequency responses at DC ($\Omega_{\mathrm d}=0$) and Nyquist ($\Omega_{\mathrm d}=\pi$); (2) convolve both channels linearly with a $16\ \mathrm{kHz}$, $32000$-sample ($2\ \mathrm{s}$, $20\ \mathrm{ms}$ end tapers) equal-amplitude ($0.1$) $2000\ \mathrm{Hz}+4000\ \mathrm{Hz}$ two-tone dry source, comparing steady-window ($[1600,30400)$, $N=28800$) analytical reflection errors against readback errors of the five published PCM16 WAVs.

**Reference solution**:

**Step 1: Opposite endpoint frequency responses at identical DRR**. Both reflection sequences have energy $(1/2)^2+(1/2)^2=1/2$ against unit direct energy $1$, yielding identical $\mathrm{DRR}=10\log_{10}2\approx 3.0103\ \mathrm{dB}$. Yet writing $H_{\mathrm r}^{(A)}(e^{\mathrm{j}\Omega_{\mathrm d}})=0.5(e^{-\mathrm{j}\Omega_{\mathrm d}}+e^{-\mathrm{j}2\Omega_{\mathrm d}})$ and $H_{\mathrm r}^{(B)}(e^{\mathrm{j}\Omega_{\mathrm d}})=0.5(e^{-\mathrm{j}\Omega_{\mathrm d}}-e^{-\mathrm{j}2\Omega_{\mathrm d}})$ and evaluating at $\Omega_{\mathrm d}=0$ and $\Omega_{\mathrm d}=\pi$ yields:

| Short RIR | Reflection $H_{\mathrm r}(e^{\mathrm{j}0})$ | Reflection $H_{\mathrm r}(e^{\mathrm{j}\pi})$ | Full $H(e^{\mathrm{j}0})$ | Full $H(e^{\mathrm{j}\pi})$ |
|---|---:|---:|---:|---:|
| A: Same-sign reflections | $1$ | $0$ | $2$ | $1$ |
| B: Opposite-sign second tap | $0$ | $-1$ | $1$ | $0$ |

By Parseval's theorem, equal total reflection energy pins only the full-band integral mean of $|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm d}})|^2$ over $[-\pi,\pi]$ without constraining low- versus high-frequency energy placement: Channel A concentrates reflections at low frequencies (constructive DC sum $2$), whereas Channel B pushes reflections to high frequencies (canceling Nyquist completely to $0$). Under any colored excitation $X(e^{\mathrm{j}\Omega_{\mathrm d}})$, reflected output energy obeys the weighted spectral integral:

$$\begin{aligned}
E_{y_{\mathrm r}}&=\frac{1}{2\pi}\int_{-\pi}^{\pi}
|X(e^{\mathrm{j}\Omega_{\mathrm{d}}})|^2\\
&\quad\cdot|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm{d}}})|^2
\,\mathrm{d}\Omega_{\mathrm{d}}.
\end{aligned}\tag{17-8}$$

**Step 2: Steady-window two-tone analytical check versus PCM16 readback**. At $f_s=16\ \mathrm{kHz}$, $2000\ \mathrm{Hz}$ and $4000\ \mathrm{Hz}$ correspond to $\Omega_{\mathrm{d},1}=\pi/4$ and $\Omega_{\mathrm{d},2}=\pi/2$; over $N=28800$ samples both tones contain integer cycles and are strictly orthogonal, each carrying mean-square power $0.1^2/2=0.005$ (reference total power $0.01$).

Weighting by $|H_{\mathrm r}^{(A)}|^2=\cos^2(\Omega_{\mathrm d}/2)$ and $|H_{\mathrm r}^{(B)}|^2=\sin^2(\Omega_{\mathrm d}/2)$ compares with the five full $32002$-sample PCM16 WAVs, exported at common gain $1$ and decoded via $/32768$; exact big-integer squared error sums and SHA digests reside in [`response_audio/MANIFEST.json`](../codes/chapters/appendix_b/response_audio/MANIFEST.json):

| Reflection Channel | $2000\ \mathrm{Hz}$ / $4000\ \mathrm{Hz}$ Squared Gain | Analytical MSE | Actual PCM MSE | Analytical NMSE | Actual PCM NMSE |
|---|---|---:|---:|---:|---:|
| A: Same-sign taps | $\frac{2+\sqrt2}{4}\approx 0.854$ / $0.500$ | 0.006768 | 0.006768 | 0.676777 | 0.676769 |
| B: Opposite-sign taps | $\frac{2-\sqrt2}{4}\approx 0.146$ / $0.500$ | 0.003232 | 0.003232 | 0.323223 | 0.323154 |

Despite identical scalar DRR ($3.0103\ \mathrm{dB}$), actual reflected output interference power differs by **more than $2\times$**. Actual PCM16 readback differs from analytical values only in tiny trailing digits from independent 16-bit quantization. Recompute and verify read-only via `E17-11` in `.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` and `.venv/bin/python -m codes.chapters.appendix_b.examples.generate_response_audio --check`.

![Figure 61: Analytical frequency responses and common-source output errors of two equal-DRR short RIRs](../figures_en/fig61_equal_drr_response.png)

Inspecting Figure 61's three panels: left panel (a) draws stem plots contrasting the reflection taps of A (blue circles) and B (orange squares); middle panel (b) compares grouped reflection power gains $|H_{\mathrm r}|^2$ across both tones—identical $0.500$ at $4000\ \mathrm{Hz}$ versus sharp divergence at $2000\ \mathrm{Hz}$ ($0.854$ for A vs. $0.146$ for B); right panel (c) draws green bars for analytical reflection-to-source power ratio ($0.677$ vs. $0.323$) overlaid with white diamonds marking actual PCM16 readback NMSE in tight agreement. Lower playback volume and audition the five synthetic WAVs at fixed volume to hear opposite tonal coloration under identical DRR:

- [Common two-tone source reference](../codes/chapters/appendix_b/response_audio/response_source.wav)
- [Channel A reflection-only component](../codes/chapters/appendix_b/response_audio/response_reflection_a.wav)
- [Channel B reflection-only component](../codes/chapters/appendix_b/response_audio/response_reflection_b.wav)
- [Channel A full output](../codes/chapters/appendix_b/response_audio/response_full_a.wav)
- [Channel B full output](../codes/chapters/appendix_b/response_audio/response_full_b.wav)

<a id="e17-12"></a>

#### E17-12: Why Do T20 Slope Extrapolation, Timestamp Conditioning, and Truncated Tail Length Alter T60?

(1) **Slope definition and large-timestamp conditioning**: Suppose a noiseless Schroeder backward curve crosses $[-5,\ -15,\ -25]\ \mathrm{dB}$ at $t=[0.05,\ 0.15,\ 0.25]\ \mathrm{s}$; find the $20$ dB decay interval and the $T_{20}$-method reverberation time. If hardware capture attaches a huge epoch offset $t=[10^{16},\ 10^{16}+2,\ 10^{16}+4]\ \mathrm{s}$, show how dimensionless coordinate conditioning avoids ill-conditioned normal equations.

(2) **Systematic downward bias from truncated tails**: Extending [Chapter 10 E10-22](10_engineering-practice.md#e10-22)'s 4-point Schroeder truncation toy to a $16\ \mathrm{kHz}$, $0.6\ \mathrm{s}$ RIR, consider a noiseless mono-exponential impulse response at $f_s=16000\ \mathrm{Hz}$ with infinite-record nominal decay time $T_\infty=0.6\ \mathrm{s}$. Keeping leading samples identical, truncate saved length to $N=3200$ ($0.2\ \mathrm{s}$), $N=9600$ ($0.6\ \mathrm{s}$), and $N=32000$ ($2.0\ \mathrm{s}$); derive the exact effect on the Schroeder curve and $[-5,-25]\ \mathrm{dB}$ extrapolated $T_{60}$, and analyze the opposite upward bias caused by additive measurement noise.

**Reference solution**:

**Part 1: T20 extrapolation and dimensionless timestamp conditioning**. On $t=[0.05,\ 0.15,\ 0.25]\ \mathrm{s}$ and $d=[-5,\ -15,\ -25]\ \mathrm{dB}$, all three points are collinear with slope $\beta=(-25+5)/(0.25-0.05)=-100\ \mathrm{dB/s}$, so the $20$ dB decay interval is $\Delta t_{20}=0.20\ \mathrm{s}$ and the reverberation time estimated by the $T_{20}$ method is $T_{20}=-60/\beta=3\Delta t_{20}=0.60\ \mathrm{s}$, equal to the extrapolated $T_{60}$ here (strictly invariant to shifting all timestamps by $+0.10\ \mathrm{s}$).

When long recordings carry huge absolute epoch offsets $t_0\gg\Delta t$, solving normal equations directly in raw columns $[1, t_i]$ triggers catastrophic cancellation. Shift the origin and normalize by window span first:

$$
\begin{aligned}
 t_0&=t_{\min},\qquad \Delta t=t_{\max}-t_{\min}>0,\\
 z_i&=\frac{t_i-t_0}{\Delta t},\qquad d_i=\alpha+\beta_z z_i,\\
 \beta&=\beta_z/\Delta t,\qquad T_{60}=-60\Delta t/\beta_z.
\end{aligned}\tag{17-9}
$$

Applying Eq. (17-9) to $t=[10^{16},\ 10^{16}+2,\ 10^{16}+4]\ \mathrm{s}$ sets $t_0=10^{16}$, $\Delta t=4$, and well-conditioned $z=[0,1/2,1]$. Regression yields $\beta_z=(-25+5)/(1-0)=-20$, physical slope $\beta=-20/4=-5\ \mathrm{dB/s}$, a $20$ dB decay interval of $4\ \mathrm{s}$, and $T_{20}=T_{60}=12\ \mathrm{s}$. With dimensionless conditioning, even extremely tiny or huge time spans recover exact slopes cleanly; note that `t20_from_edc_points` expects `times_s` in seconds, so divide millisecond logs by $1000$ first.

**Part 2: Closed-form truncated exponential tail and regression bias**. An infinite exponential decaying in amplitude to $10^{-3}$ ($-60\ \mathrm{dB}$ energy) over $T_\infty f_s$ samples has per-sample energy ratio $q=10^{-1/1600}\approx 0.99856192$:

$$
\begin{aligned}
 h_\infty[n]&=10^{-3n/(T_\infty f_s)},\qquad n\ge0,\\
 q&=10^{-6/(T_\infty f_s)},\qquad
 \lvert h_\infty[n]\rvert^2=q^n.
\end{aligned}\tag{17-10}
$$

Saving only the leading $N$ samples ($0\le n<N$) gives the closed-form finite geometric-series backward energy curve:

$$
\begin{aligned}
 E_N[n]&=\sum_{k=n}^{N-1}q^k=\frac{q^n-q^N}{1-q},\\
 R_N[n]&=\frac{E_N[n]}{E_N[0]}=\frac{q^n-q^N}{1-q^N},\\
 d_N[n]&=10\log_{10}R_N[n],\qquad 0\le n<N.
\end{aligned}\tag{17-11}
$$

Relative to the straight infinite-record line $d_\infty[n]=10\log_{10}(q^n)$, Eq. (17-11) subtracts missing tail $q^N$ from numerator and denominator, bowing the curve downward as $n\to N$. At midpoint $n=1600$ ($0.1\ \mathrm{s}$) of the short $N=3200$ ($0.2\ \mathrm{s}$) record, $q^{1600}=0.1$ and $q^{3200}=0.01$ give:

$$
\begin{aligned}
 R_{3200}[1600]&=\frac{0.1-0.01}{1-0.01}=\frac1{11},\\
 d_{3200}[1600]&=-10\log_{10}11\approx-10.4139\ \mathrm{dB}.
\end{aligned}\tag{17-12}
$$

Where the infinite record sits at exact $-10\ \mathrm{dB}$, losing the post-$0.2\ \mathrm{s}$ tail already pulls $d_{3200}[1600]$ down by $\approx 0.414\ \mathrm{dB}$. Following `measured_t60_from_t20` in [`room_metrics.py`](../codes/chapters/appendix_b/core/room_metrics.py), OLS regression across inclusive integer crossings from $\le -5\ \mathrm{dB}$ through $\le -25\ \mathrm{dB}$ yields centered slope:

$$
 \beta=\frac{\sum_i(t_i-\bar t)(d_i-\bar d)}
              {\sum_i(t_i-\bar t)^2}.\tag{17-13}
$$

Results across the three saved lengths are summarized below to 5 significant digits; full `float64` values across all five tail lengths are verified in [`E17-12` of `appendix_b_experiments.py`](../codes/chapters/appendix_b/appendix_b_experiments.py):

| Saved Samples $N$ | Nominal Duration (s) | Fitted Integer Index Span | OLS Slope $\beta$ (dB/s) | Fitted 20 dB interval (s) | Extrapolated $T_{60}$ (s) |
|---|---:|---|---:|---:|---:|
| 3200 | 0.2 | 786–3011 | −130.11 | 0.15372 | 0.46116 |
| 9600 | 0.6 | 800–4000 | −100.01 | 0.19999 | 0.59997 |
| 32000 | 2.0 | 800–4000 | −100.00 | 0.20000 | 0.60000 |

Saving only $0.2\ \mathrm{s}$ underestimates $T_{60}$ severely at $\approx 0.4612\ \mathrm{s}$; global nonzero amplitude rescaling cancels out of $E_N[n]/E_N[0]$, so [E17-10](#e17-10)'s log scaling prevents overflow but can never restore truncated tail energy.

**Extended contrast: opposite bias under additive measurement noise**. Opposite to noiseless truncation, stationary white measurement noise (variance $\sigma^2$) elevates expected backward energy to $E_N[n]+(N-n)\sigma^2$. At $N=32000$, even when total noise energy $N\sigma^2$ is only $1\%$ of total signal energy, expected energy ratio at $n=4000$ (noiseless $-25\ \mathrm{dB}$) rises to:

$$
10\log_{10}\frac{10^{-2.5}+0.01(1-4000/32000)}{1+0.01}
\approx -19.28\ \mathrm{dB}.
$$

Empirical $T_{60}$ measurement therefore requires both ample saved tail length and sufficient SNR margin so $[-5,-25]\ \mathrm{dB}$ remains well above the noise knee. For joint noise-floor subtraction and truncation compensation, see [JASA noisy-RIR estimation Table II](https://doi.org/10.1121/1.4943547).

<a id="e17-13"></a>

#### E17-13: Full-Chain Cascaded Fault Attribution and Upstream-First Triage Accounting

Hands-free terminals and conferencing front-ends typically cascade "hardware clock sync $\to$ linear AEC $\to$ MIMO-WPE $\to$ MVDR beamforming $\to$ multi-speaker diarization & separation." Normalize target near-end speech power at the reference mic to $P_{\mathrm{tar}} = 1.0$ amid three uncorrelated disturbances: strong linear far-end echo $P_{\mathrm{echo}}^{(0)} = 10.0$ ($\mathrm{SER} = -10.00\ \mathrm{dB}$), late room reverberation $P_{\mathrm{rev}}^{(0)} = 0.50$ ($\mathrm{DRR} = +3.01\ \mathrm{dB}$), and thermal sensor noise $P_v^{(0)} = 0.01$ ($\mathrm{SNR} = +20.00\ \mathrm{dB}$). After stage $s$, total residual disturbance and output SINR are:

$$\begin{aligned}
P_{\mathrm{dist}}^{(s)}
&=P_{\mathrm{echo}}^{(s)}+P_{\mathrm{rev}}^{(s)}
+P_{v}^{(s)},\\
\mathrm{SINR}_{\mathrm{dB}}^{(s)}
&=10\log_{10}\!\left(
\frac{P_{\mathrm{tar}}}{P_{\mathrm{dist}}^{(s)}}\right).
\end{aligned}\tag{17-14}$$

Compute: (1) compare stage-by-stage $\mathrm{SINR}_{\mathrm{dB}}$ between "wrongly tuning downstream WPE ($0.20$ reverb retention) + 2-mic MVDR ($0.50$ diffuse/noise factor) while upstream AEC delay is unlocked ($\mathrm{ERLE} = 0\ \mathrm{dB}$) on a speaker near the target bearing" versus "fixing upstream linear AEC first ($\mathrm{ERLE} = 20\ \mathrm{dB}$), followed by MIMO-WPE ($0.20$ retention) + 4-mic MVDR ($0.25$ factor across disturbances)"; (2) when the measured values are `sro_ppm = 80`, `overlap_speech_ratio = 0.24`, and `der_percent = 32`, use this exercise’s six specified diagnostic rules to determine which module to inspect first.

**Reference solution**:

**Step 1: Stage-by-stage power ledger comparison**. Raw input disturbance is $P_{\mathrm{dist}}^{(0)} = 10.0 + 0.50 + 0.01 = 10.51$ ($95.15\%$ echo), giving baseline $\mathrm{SINR} = 10\log_{10}(1 / 10.51) \approx -10.22\ \mathrm{dB}$ ([`diagnostic_roadmap.py`](../codes/chapters/appendix_b/core/diagnostic_roadmap.py) and `E17-13`):

| Triage Stage | Residual Echo $P_{\mathrm{echo}}$ | Residual Reverb $P_{\mathrm{rev}}$ | Sensor Noise $P_v$ | Total $P_{\mathrm{dist}}$ | Output SINR (dB) |
|---|---:|---:|---:|---:|---:|
| Raw single-mic input | 10.0000 | 0.5000 | 0.0100 | 10.5100 | −10.22 |
| Wrong path: tune downstream WPE + 2-mic BF only | 10.0000 | 0.0500 | 0.0050 | 10.0550 | −10.02 |
| Correct Stage 1: fix linear AEC (20 dB) | 0.1000 | 0.5000 | 0.0100 | 0.6100 | +2.15 |
| Correct Stage 2: cascade MIMO-WPE | 0.1000 | 0.1000 | 0.0100 | 0.2100 | +6.78 |
| Correct Stage 3: cascade 4-mic MVDR | 0.0250 | 0.0250 | 0.0025 | 0.0525 | +12.80 |

Echo accounts for over $95\%$ of the initial interference. In the downstream-only case, WPE and the beamformer reduce reverberation power to one tenth and halve sensor-noise power while echo power remains $10$. The total drops from $10.51$ to $10.055$, a $+0.19\,\mathrm{dB}$ gain in SINR. The $20\,\mathrm{dB}$ AEC attenuation specified for the second path raises SINR by $+12.36\,\mathrm{dB}$ to $+2.15\,\mathrm{dB}$. Late reverb then accounts for $0.50/0.61\approx82.0\%$ of the interference. With the specified WPE and four-microphone MVDR factors, the final SINR is $10\log_{10}(400/21)\approx+12.80\,\mathrm{dB}$. The difference between the two final outputs is $10\log_{10}(4022/21)\approx22.82\,\mathrm{dB}$.

**Step 2: Upstream-first order for this exercise’s six diagnostic rules**. The supplied measurements trigger the clock check (`sro_ppm = 80 > 5`) and the overlap check (`0.24 > 0.10` and `der_percent = 32 > 20`). The clock check takes priority in this exercise. The six rules use the measurements available. If none fires and some measurements are missing, the result is insufficient telemetry.

1. **Hardware clock & bus synchronization (§10.2, §13.15)**: SRO-induced cross-node phase drift grows with frequency and elapsed time. The exercise’s $80\ \mathrm{ppm}$ exceeds its $5\ \mathrm{ppm}$ check threshold, so inspect shared sampling clocks or continuous resampling first (`clock_sro_drift`), then assess spatial covariance, IPD, and GSS coherence using the residual drift and statistical window;
2. **Active hear-through electroacoustic latency (§14.10)**: Check relative electronic/direct-path delay and gain/phase against the exercise’s $100\ \mu\mathrm{s}$ budget. Equal-gain, initially in-phase paths separated by $2000\ \mu\mathrm{s}$ have their first cancellation zero at $250\ \mathrm{Hz}$. Finite post-gain cannot restore that exactly cancelled output component; changing the electronic branch’s gain, phase, or relative delay changes the cancellation itself;
3. **Micro-aperture turbulent wind overload (§14.8, §14.9)**: In this exercise, low-frequency coherence below $0.25$ with a recorded level above $-15\,\mathrm{dB}$ prompts a wind check. Inspect the low-frequency waveform and overload before comparing high-pass filtering, array weighting, or an inner-mic cue;
4. **Linear AEC loopback & bulk delay alignment (§6.1, §6.4, §6.9)**: Check the reference tap, alignment, and loudspeaker clipping when far-end activity exceeds $0.10$ and measured far-end single-talk ERLE is below $10\,\mathrm{dB}$, or when the absolute reference delay error exceeds $2\,\mathrm{ms}$;
5. **MIMO-WPE protection delay & tap length (§7.2, §7.6)**: The exercise prompts a WPE check when $T_{60}>0.40\,\mathrm{s}$ and either DRR is below $0\,\mathrm{dB}$ or $\Delta$ is below two frames. Convert frame counts to time and check delay and filter length against the early reflections and late tail;
6. **Overlapped diarization & target-exclusive gating (§8.4, §15.5)**: This exercise flags the diarization and separation stage when the overlap fraction is above $0.10$ and DER exceeds $20\%$. Compare single-label and multi-label outputs and inspect the overlap DER components. Multi-label spatial–spectral TS-VAD and Eq. (15-27) exclusive GSS masks aim to reduce contaminated overlap statistics; compare recognition, confusion, and misses on the same recording and scoring protocol.

<a name="sec-17-7"></a>

### 17.7 Reproducibility Notes

Set up your Python virtual environment using the [Quick-Start](00a_quickstart.md), then run the commands below from the repository root. In Windows PowerShell, use `.\.venv\Scripts\python.exe` in place of `.venv/bin/python`. For routine cross-platform checks, start at row 5. For the full regression suite, see row 1.

| Task Group | Representative Entry Commands | Scope & Complete Reference Index |
|---|---|---|
| **1. Full Regression Suite** | `.venv/bin/python -m unittest discover -s tests` | Full coverage requires the source caches, optional dependencies, and original generation host described in the [testing notes](../scripts/README_EN.md#optional-verification). Read the skip records. |
| **2. Chapter & Cross-Chapter Exercises** | `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises`<br>`.venv/bin/python -m codes.chapters.ch10.examples.ch10_engineering_baselines`<br>`.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` | Verifies Ch. 0 math foundations, Ch. 10 baselines, cross-chapter checks, and Appendix B `E17-03`–`E17-13`; See the [code directory](../codes/chapters/README_EN.md). Full Appendix B audio replay requires the original generation environment recorded in the manifest. |
| **3. Figure & Audio Verification** | `.venv/bin/python codes/chapters/ch00/examples/generate_audio_samples.py`<br>`.venv/bin/python scripts/make_figures.py`<br>`.venv/bin/python scripts/make_concept_figures.py` | Examples for the main audio manifest, selected data plots, and conceptual figures 88–126. Other figures have their own scripts: `make_tse_figures.py` generates Figs. 80–83. See the [complete figure-to-script map](../scripts/README_EN.md). Use `--check` for read-only audio verification |
| **4. Site & PDF Builds** | `.venv/bin/python scripts/make_figures_en.py`<br>`.venv/bin/python scripts/build_site.py`<br>`.venv/bin/python scripts/build_site_en.py`<br>`.venv/bin/python scripts/build_pdf.py`<br>`.venv/bin/python scripts/build_pdf_en.py` | Regenerates English figures, bilingual static websites, and bilingual print-ready PDFs |
| **5. Portable CI checks** | `.venv/bin/python scripts/run_portable_ci.py --simulate-portable` | Updates the combined HTML and checks the committed sites, PDFs, audio manifests, figure reports and exercise catalog before running cross-chapter baselines and selected tests. The [CI workflow](../.github/workflows/ci.yml) also checks the lab and both home-page exports |

Core cross-chapter teaching runners cover distinct deterministic contracts:

- **Chapter 10 engineering baselines (`ch10_engineering_baselines`)**: Covers SRO line fitting and linear resampling, hysteresis/hangover VAD, peak-protected AGC, fixed-capacity ring buffers, non-preemptive frame queue simulation, and `Q1.15` saturating quantization. These are pure NumPy teaching models; production firmware substitutes polyphase anti-aliased resamplers, lock-free queues, and on-chip profiling.
- **Appendix B step-by-step experiments (`appendix_b_experiments`)**: Verifies all hand-calculated intermediate quantities and read-only PCM SHA digests across `E17-03`–`E17-13`. It does not re-run Problem 16's `pyroomacoustics` synthesis, which runs separately in an isolated environment against [`RESULTS.json`](../codes/chapters/appendix_b/room_audio/RESULTS.json).
- **State-clock and engineering boundary runners**: [`tracking_time_exercises.py`](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py) (with its companion boundary unit tests) verifies `E09-07`–`E09-08`, `E10-15`, and `E11-08`; [`engineering_boundary_exercises.py`](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py) verifies `E10-16`–`E10-17` real-time deadline timelines and `E11-09` paired sign tests.

For real-hardware bring-up or upstream benchmark audits, consult [Industrial Deployment Research](../codes/chapters/ch00/research_en/03_industrial_deployment.md) for capture routing, continuous resampling, fixed-point DSP firmware, or edge neural runtimes, keeping "source fetched," "locally compiled," and "measured on target silicon" strictly distinct. When reproducing distant meeting transcription (such as CHiME-8), pin data-prep and text-normalizer versions: official [`chime-utils`](https://github.com/chimechallenge/chime-utils) defines SegLST formatting and `cpWER`/`tcpWER` collars (exact pinned commit archived in [`SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json)); validate scorer behavior on tiny synthetic swap/deletion fixtures before running full benchmarks.

The complete numbered-figure index (plus Problem 16's standalone `ROOM_RESULTS.png`) and synthetic-audio dependency map are maintained centrally in the [Overview](00_overview.md) and [`scripts/README_EN.md`](../scripts/README_EN.md). Plotting scripts draw either directly from deterministic closed-form models or from manifest-checked synthetic PCM16 WAV fixtures (auditable read-only via each generator's `--check` flag).

All core pedagogical modules across this repository depend solely on `numpy`, while plotting scripts depend solely on `numpy` and `matplotlib` with pinned random seeds, guaranteeing deterministic reproducibility under identical library versions and inputs. Per-chapter code layouts, exercise runners, commit-pinned upstream reference repositories, and open-source license boundaries are cataloged in `codes/chapters/README_EN.md`, `codes/chapters/ch00/COVERAGE_EN.md`, and `codes/chapters/ch00/SOURCES.lock.json`.

---

> 📄 Page Info: 3 numbered figures (Figures 30, 36, 61), plus the room-simulation figure | [Back to Overview](00_overview.md)
