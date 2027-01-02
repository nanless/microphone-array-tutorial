🌐 [简体中文](../chapters/17_appendix-guide.md) ｜ **English**

> **Appendix B (Chapter 17) · Dataset Encyclopedia, Dynamic Simulation Infrastructure, Triage & Exercises** | [Overview](00_overview.md) | Previous: [Appendix A](16_appendix-symbols-math.md) | Next: [Appendix C: Advanced Math Toolbox](18_appendix-advanced-math.md)

---

## Chapter 17 · Appendix B: Field-Wide Dataset Encyclopedia, Simulation Infrastructure, Triage, and Reproducibility

<a name="sec-17-1"></a>

### 17.1 Advanced Study and Experimental Roadmap

The complete role-based reading paths and four-gate mathematical roadmap are maintained solely in **[Course Overview (`00_overview.md`)](00_overview.md)** and are not repeated here. After completing the core curriculum (Chapters 0–11), consult [Appendix C Advanced Math Quick-Rescue Cards](18_appendix-advanced-math.md) and the [Layer 2 Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m01) as needed. Pair them with the foundational papers and five-step experimental discipline below when transitioning to research reproduction or hardware deployment.

**Hands-on first**: Do not wait until you finish all four literature groups before running code. Run the pure NumPy kernels and controlled room simulations first so you can observe waveforms, beampatterns, and error curves firsthand, then return to original papers with sharp questions.

1. **Classic surveys**: Van Veen & Buckley, [*Beamforming: A Versatile Approach to Spatial Filtering*](https://doi.org/10.1109/53.665) (*IEEE ASSP Magazine*, 1988); Krim & Viberg, [*Two Decades of Array Signal Processing Research*](https://doi.org/10.1109/79.526899) (*IEEE SPM*, 1996); Kumatani et al., [*Microphone Array Processing for Distant Speech Recognition*](https://doi.org/10.1109/MSP.2012.2205285) (*IEEE SPM*, 2012); Gannot et al., *A Consolidated Perspective on Multimicrophone Speech Enhancement and Source Separation* (*IEEE/ACM TASLP*, 2017).
2. **Foundational papers**: Capon (1969); [Griffiths & Jim's GSC](https://doi.org/10.1109/TAP.1982.1142739) (1982); [Schmidt's MUSIC](https://doi.org/10.1109/TAP.1986.1143830) (1986); Roy & Kailath's ESPRIT (1989); Allen & Berkley's image-source method (1979); [Nakatani et al.'s WPE](https://doi.org/10.1109/TASL.2010.2052251) (2010); [Pal & Vaidyanathan's nested arrays](https://doi.org/10.1109/TSP.2010.2049264) (2010). Cross-check Fourier signs and conjugation conventions against [Appendix A §16.1](16_appendix-symbols-math.md#sec-16-1).
3. **Echo cancellation and deep learning**: Hänsler & Schmidt, *Acoustic Echo and Noise Control* (Wiley, 2004). For neural localization and separation, see Chakrabarty & Habets ([*IEEE JSTSP* 2019](https://doi.org/10.1109/JSTSP.2019.2901664)) and Gu et al. (*IEEE/ACM TASLP* 2023, DOI `10.1109/TASLP.2022.3229261`).
4. **Five-step experimental progression**: Change one variable at a time and keep each stage's deterministic output as the baseline for the next: (1) pure NumPy kernel check → (2) isolated controlled room simulation → (3) public corpora with locked baseline commits → (4) Special Topics (Chapters 12–15) matched to your target product → (5) on-target latency, clock-sync, and gain/phase hardware calibration.

<a name="sec-17-2"></a>

### 17.2 Field Map: Textbooks, Venues, Datasets, and Open-Source Libraries

This section catalogs classic textbooks, public benchmarks, open-source software, premier venues, and historical milestones for quick reference.

**Textbooks, Monographs, and Landmark Surveys** (ordered roughly from accessible to advanced, closing with two core surveys):

| Book / Survey and Authors | Focus and Reading Notes |
|---|---|
| Benesty, Chen & Huang, *Microphone Array Signal Processing* (Springer, 2008) | Concise monograph covering array models, localization, beamforming, and multichannel enhancement |
| Loizou, *Speech Enhancement: Theory and Practice* (2nd ed., CRC Press, 2013) | Standard reference for spectral subtraction, statistical estimators, intelligibility, and objective metrics |
| Vary & Martin, *Digital Speech Transmission: Enhancement, Coding and Error Concealment* (Wiley, 2006) | Deep coverage of noise PSD tracking, speech enhancement, and front-end/codec interaction |
| Brandstein & Ward (eds.), *Microphone Arrays: Signal Processing Techniques and Applications* (Springer, 2001) | Classic edited volume written by pioneers across subfields |
| Tashev, *Sound Capture and Processing: Practical Approaches* (Wiley, 2009) | Industrial perspective on capture pipelines, hardware imperfections, and real-time trade-offs |
| Naylor & Gaubitch (eds.), *Speech Dereverberation* (Springer, 2010) | Foundational text on room inversion, MINT, spectral enhancement, and linear prediction (pairs with Ch. 7) |
| Doclo, Gannot, Moonen & Spriet, *Acoustic Beamforming for Hearing Aid Applications*, in *Handbook on Array Processing and Sensor Networks* (Wiley-IEEE Press, 2010, Ch. 9) | Classic chapter on binaural MWF/SDW-MWF and spatial cue preservation (pairs with [§5.5.1](05_beamforming.md#sec-5-5-1) & [§14.7](14_spatial-wearable-arrays.md#sec-14-7)) |
| Johnson & Dudgeon, *Array Signal Processing: Concepts and Techniques* (Prentice Hall, 1993) | Unifies radar, sonar, and acoustic array theory |
| Van Trees, *Optimum Array Processing: Part IV of Detection, Estimation, and Modulation Theory* (Wiley, 2002) | Rigorous derivations of optimum array processing and theoretical bounds |
| Vincent, Virtanen & Gannot (eds.), *Audio Source Separation and Speech Enhancement* (Wiley, 2018) | Modern synthesis of source separation and multichannel enhancement |
| Rafaely, *Fundamentals of Spherical Array Processing* (Springer, 2015 / 2nd ed. 2019, DOI `10.1007/978-3-319-99561-8`) | Comprehensive treatment of spherical arrays and spherical-harmonic beamforming (pairs with §5.8 & [§14.2](14_spatial-wearable-arrays.md#sec-14-2)) |
| Zotter & Frank, *Ambisonics: A Practical 3D Audio Theory* (Springer, 2019, Open Access) | Covers ACN/SN3D encoding, $\max\text{-}r_E$ decoding, 3D rotation, and binaural rendering (pairs with [Topic III](14_spatial-wearable-arrays.md)) |
| Surveys: Park et al., *A Review of Speaker Diarization*, *CSL* 72:101317 (2022); Žmolíková et al., *Neural Target Speech Extraction*, *IEEE SPM* 40(3):8–29 (2023) | Authoritative overviews of diarization (clustering, EEND, TS-VAD, DER) and conditioned TSE (pairs with [§8.6](08_speech-separation.md#sec-8-6) & [Topic IV](15_target-extraction-diarization.md)) |

**Field-Wide Public Dataset and Benchmark Encyclopedia (8 Task Tracks, 58+ Corpora)**

Before reproducing published results or choosing a system benchmark, lock down the task track, array geometry, realism tier, and license boundary. The eight tracks below cover more than 58 public corpora and benchmarks across the entire book, annotated with a three-tier license system:

- **T1 (Permissive Open)**: MIT, Apache-2.0, BSD-3-Clause, CC0, CC BY 4.0, ODC-By 1.0, or CDLA-Permissive-1.0, allowing free research and integration with attribution.
- **T2 (Share-Alike)**: CC BY-SA 3.0 or 4.0, permitting modification and redistribution under compatible share-alike terms.
- **T3 (Non-Commercial / No-Derivatives / Gated DUA)**: Carries NC/ND clauses, requires an LDC license, or requires manual approval under a Data Use Agreement; verify upstream terms before use.

**Track 1: RIR, Room Acoustics, and Dereverberation Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 1 | **[OpenSLR SLR26 / SLR28](https://www.openslr.org/28)** | Single-mic & multi-mic (REVERB 8-mic UCA, RWCP, AIR) | SLR26 synthetic; SLR28 real RIRs + 60,000 sim RIRs + MUSAN noise | 8 / 16 kHz; SLR28 ~1.2 GiB | **T1** (Apache-2.0) | Default industrial RIR base; separate real and simulated subdirectories when mixing |
| 2 | **[BUT ReverbDB](https://arxiv.org/abs/1811.06795)** | 31 mics per room (8-mic UCA, linear, mono, binaural) | Pure real captures (9 rooms, $T_{60}$ 0.59–1.85 s) + replayed LibriSpeech | 16 / 48 kHz; 1,426+ real RIRs (8.7 GB) + 117 GB replay | **T1** (CC BY 4.0) | Real-room replayed speech without LDC terms; keep physical rooms disjoint across splits |
| 3 | **[ACE Challenge](https://doi.org/10.5281/zenodo.6257551)** | 6 heterogeneous arrays (32-mic sphere, 8/4-mic ULA, 5-mic cross, 3/2-mic) | Pure real captures (7 rooms, $T_{60}$ 0.34–1.25 s + real ambient noise) | 48 kHz; 700 RIRs (12 archives, 23.33 GB total) | **T1** (CC BY 4.0) | Core blind $T_{60}$ and DRR benchmark; download per-array archives instead of all at once |
| 4 | **REVERB Challenge** | 1 / 2 / 8-mic UCA ($r=10\ \mathrm{cm}$) | Measured-RIR sims (0.25/0.5/0.7 s) + real MC-WSJ-AV captures | 16 kHz; SimData 11,521 utt + RealData 551 utt | **T1/T3** (RIR open; speech LDC) | RealData lacks dry references; evaluate with non-intrusive SRMR and ASR WER |
| 5 | **[dEchorate](https://arxiv.org/abs/2104.13168)** | 30 mics (six 5-mic non-uniform linear subarrays) + 4 sources | Pure real captures with laser-calibrated early-reflection TOAs | 48 kHz / 32-bit; 600–1,800 annotated RIRs | **T1** (CC BY 4.0 / MIT) | **Monolithic-file trap**: single [Zenodo HDF5](https://doi.org/10.5281/zenodo.4626590) is 80 GB (~74.5–78 GiB); avoid blind bulk downloads |
| 6 | **[OpenAIR](https://github.com/UoYWEAVER/OpenAirLib) & MIT IR Survey** | OpenAIR 4-ch B-format/stereo/mono; MIT mono | Pure real architectural & everyday spaces ($T_{60}$ 0.3 s to >10 s) | 44.1 / 48 / 96 kHz; 60+ venues & 271 everyday IRs | **T1** (CC BY 4.0 / CC0) | Strong long-tail stress tests; use the GitHub mirror when legacy host TLS expires |
| 7 | **[Arni](https://doi.org/10.5281/zenodo.6985104)** | 5 discrete positions (plus 32-mic Eigenmike extension) | Pure real variable-acoustics room (55 panels, $T_{60}$ 0.25–1.50 s) | 48 kHz; 26,560–132,037 real RIRs (48.53 GB) | **T1** (CC BY 4.0) | Densest single-room boundary sweep; do not split correlated room configs across train/test |
| 8 | **[Motus](https://doi.org/10.5281/zenodo.4923187)** | 32-ch Eigenmike em32 (4th-order HOA) | Pure real room across 830 furniture layouts ($T_{60}$ 0.50–1.50 s) | 48 kHz; 3,320 HOA RIRs (7 files, 60.70 GB) | **T1** (CC BY 4.0) | Benchmark for spherical-harmonic fields and BRIRs; fetch the 68 MB metadata archive first |
| 9 | **[EARS-Reverb](https://arxiv.org/abs/2406.06185)** | Single-channel fullband | Semi-synthetic (100 h anechoic speech x 7 real RIR corpora) | 48 kHz; 100 h speech + multi-corpus real RIR test set | **T1** (CC BY / MIT) | Dry-reference SI-SDR is often negative; pair with 50 ms early-ref, SRMR, and WER |

**Track 2: DOA, 3D SELD, and Multi-Target Tracking Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 10 | **[LOCATA](https://doi.org/10.5281/zenodo.3630471)** | 4 real arrays (15-mic DICIT, 32-mic sphere, 12-mic robot, 4-mic BTE) | Pure real indoor captures (Tasks 1–6, optical mocap ground truth) | 48 kHz; dev 5.92 GB + eval 12.44 GB | **T1** (ODC-By 1.0) | Including vs. excluding silent frames shifts MAE by 2–3x; license is ODC-By, not CC BY |
| 11 | **TNSSE (2020 / 2021)** | 4-ch FOA (ACN/SN3D) + 4-ch tetrahedral MIC | Measured SRIR convolved with NIGENS (2021 adds interferers) | 24 kHz; 10 h Dev + 3.33 h Eval (12–14 classes) | **T1/T3** (Academic open) | 2021 directional interferers elevate false alarms; report location-dependent $F_{20^\circ}$ |
| 12 | **[STARSS22 / STARSS23](https://doi.org/10.5281/zenodo.7880637)** | 4-ch FOA + 4-ch MIC + 360-deg video (STARSS23) | Pure real multi-room captures with azimuth, elevation, and distance | 24 kHz; STARSS23 >7 h Dev (15.50 GB) + Eval | **T1** (MIT) | Small real duration needs measured-SRIR augmentation; distinguish FOA from MIC |
| 13 | **[RealMAN](https://arxiv.org/abs/2406.19959)** | 32-mic composite array (ULA/UCA/planar/3D subarrays) | Pure real 32-scene captures with 360-deg fisheye 3D labels | 48 kHz; 228.2 h (83.7 h speech + 144.5 h real noise) | **T1** (CC BY 4.0) | Flagship Sim-to-Real warning: sim-only training worsens CER on real captures |
| 14 | **[DCASE 2025 Stereo-SELD](https://doi.org/10.5281/zenodo.15559774)** | 2-ch Mid/Side stereo + 100-deg regular video (10 fps) | Real audio-visual crops rotated from STARSS23 FOA and 360 video | 24 kHz; 13 classes, range 0.05–7.5 m | **T1** (MIT) | Two-mic stereo carries front-back/up-down ambiguity; adds on-screen/off-screen scoring |
| 15 | **[STAIRS26](https://doi.org/10.5281/zenodo.18171005) ([SAID](https://arxiv.org/abs/2609.31492))** | 32-mic ground-truth maps -> 4-ch low-channel input + video | Pure real extension (DCASE 2026 Task 3 semantic acoustic imaging) | 24 kHz; ~7.5 h (27.35 GB), 10 FPS radiation maps | **T1** (MIT) | Super-resolving 32-mic 360x180 semantic maps from 4 mics; scored by Macro mAP and $r$ |
| 16 | **[L3DAS22 / L3DAS23](https://arxiv.org/abs/2202.10372)** | Dual FOA (8-ch B-format, 20 cm baseline) + RGB image | Semi-synthetic (real office Ambisonics RIR / SoundSpaces) | 16 / 32 kHz; ~94–100 h | **T1** (MIT / CC BY 4.0) | Short 20 cm dual-FOA baseline yields weak far-range triangulation parallax |
| 17 | **AV16.3** | Dual 8-mic UCA (16 ch, $r=10\ \mathrm{cm}$) + 3 cameras | Pure real walking, crossing, and overlapping meeting captures | 16 kHz; 43 sequences (~1–2 h, 25 fps, ~1.2 cm truth) | **T3** (Idiap EULA) | Legacy single-room 16 kHz corpus suited for classic particle-filter and A/V baselines |
| 18 | **[CAV3D](https://arxiv.org/abs/2410.05964)** | 8-mic UCA + co-located monocular camera (15 fps) | Pure real reverberant room with frequent occlusion and out-of-FOV | 96 kHz; 20 calibrated sequences (15–80 s) | **T1/T3** (CC BY 4.0 / request) | Verify 96 kHz downsampling alignment against 15 fps video timestamps |
| 19 | **SSLRL (Real Multi-Mic SSL Benchmark)** | 4–8 mic indoor and tabletop real arrays | Real room speech localization captures with measured geometry | 16 / 48 kHz; multi-room real SSL clips | **T1/T3** (Per release terms) | Align coordinate origins, active-frame gates, and circular wrapping before comparing |

**Track 3: Multichannel Enhancement, Separation, and Long-Meeting ASR Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 20 | **CHiME-3 / CHiME-4** | 6-mic tablet frame array (5 front + 1 rear) | Real outdoor (bus/cafe/street/pedestrian) + simulated | 16 kHz; Real 4,560 utt + Simu 7,138 train utt | **T3** (Needs LDC WSJ0) | Rear mic #2 frequently suffers occlusion or dropout; exclude bad channels before MVDR |
| 21 | **CHiME-5 / CHiME-6** | Six 4-mic Kinects (24 far-field ch) + 4 binaural headsets | Pure real 4-person dinner parties across home rooms | 16 kHz; 40–50 h (20 dinner sessions) | **T3** (Academic registration) | CHiME-5 suffers severe cross-Kinect drift/drops (aligned offline in CHiME-6); >15% overlap |
| 22 | **[CHiME-7 / CHiME-8 DASR](https://arxiv.org/abs/2410.13411)** | Heterogeneous arrays across 3–4 corpora | Pure real multi-corpus test (geometry-agnostic rules) | 16 kHz; 150+ h combined meetings and dinners | **T3** (Per-subset terms) | Score with Macro cpWER / tcpWER (5 s collar) via `meeteval`; avoid hardcoded geometry |
| 23 | **[CHiME-9](https://arxiv.org/abs/2510.23276) / CHiME-10** | MCoRec 360 A/V+array; [ECHI](https://arxiv.org/abs/2609.26306) 7-mic glasses + 4-mic BTE | Pure real dense cocktail parties and 4-person cafe talk | 16 / 48 kHz; ECHI ~29 h (48–49 sessions) | **T3** (Manual-approval DUA) | **Gating note**: CHiME-9 ECHI requires manual approval and enforces $\le 20\ \mathrm{ms}$ causal latency |
| 24 | **[AMI Meeting Corpus](https://www.openslr.org/16)** | 8-mic table UCA ($r=10\ \mathrm{cm}$) + headsets + video | Pure real workplace meetings (4 talkers/session) | 16 kHz; ~100 h (171 meetings) | **T1** (CC BY 4.0) | Always state DER `collar` (0 vs. 0.25 s) and whether overlapped speech is scored |
| 25 | **[AliMeeting](https://www.openslr.org/119)** | 8-mic far-field UCA + headset IHM | Pure real Mandarin meetings (~40%–42% overlap) | 16 kHz; 118.75 h (Train 104.75 / Eval 4 / Test 10) | **T2** (CC BY-SA 4.0) | High Mandarin overlap breaks single-label clustering; prefer TS-VAD or multi-label logs |
| 26 | **[AISHELL-3](https://huggingface.co/datasets/AISHELL/AISHELL-3) / AISHELL-4** | AISHELL-3 mono; AISHELL-4 8-mic conference UCA | AISHELL-3 dry Mandarin; AISHELL-4 real Mandarin meetings | 44.1 kHz (85 h) / 16 kHz (120 h, SLR111) | **T1/T2** (Apache-2.0 / BY-SA 4.0) | AISHELL-3 feeds clean Mandarin dynamic mixing; AISHELL-4 targets real meeting ASR |
| 27 | **[LibriSpeech](https://www.openslr.org/12)** | Single-channel close-talk audiobooks | Real read speech (`clean` / `other` splits) | 16 kHz; ~960 h (SLR12) | **T1** (CC BY 4.0) | Primary English dry speech pool; note prosody gap between read speech and conversation |
| 28 | **LibriCSS** | 7-mic tabletop UCA (6 outer + 1 center, $r\approx 4.25\ \mathrm{cm}$) | Semi-real room playback (0S/0L/OV10–OV40 overlap tiers) | 16 kHz; 10 h (60 ten-minute recordings) | **T1** (CC BY 4.0) | Lock the identical ASR backend and continuous slicing protocol when comparing WER |
| 29 | **[NOTSOFAR-1](https://arxiv.org/abs/2401.08887)** | 7-mic UCA + commercial single-mic devices + close-talk | Real 30-office meetings + 1,000 h measured-ATF simulation | 16 kHz; 280–315 real 6-min meetings | **T1** (CC BY 4.0 / MIT) | **Revision trap**: early `dev-set-2` underwent withdrawal/revisions; lock the final split |
| 30 | **[SMS-WSJ](https://arxiv.org/abs/2307.16516)** | 6-mic UCA ($r=10\ \mathrm{cm}$) | Pure sim (ISM RIR 0.2–0.5 s + 2-talker full overlap + white noise) | 8 / 16 kHz; 33,561 train / 982 dev / 1,332 test | **T1/T3** (MIT scripts; LDC speech) | Narrowband 8 kHz full-overlap simulation does not reflect sparse real meetings |
| 31 | **[WSJ0-2mix / 3mix](https://arxiv.org/abs/2408.03440)** | Single-channel (1-ch) | Pure anechoic noiseless linear superposition | 8 / 16 kHz; 30 h train / 10 h cv / 5 h test | **T3** (Needs LDC WSJ0) | Highly saturated; do not mix Dynamic Mixing (DM) scores with static-set scores |
| 32 | **[LibriMix](https://arxiv.org/abs/2005.11262) / SparseLibriMix** | Single-channel (extensible to multi-ch) | Semi-synthetic (LibriSpeech + WHAM! noise; 0%–100% overlap) | 8 / 16 kHz; train-360 (212 h) + train-100 (58 h) | **T1/T3** (Speech T1; noise BY-NC) | Separate `mix_clean` from `mix_both`; full-overlap models often fracture 0% single talk |
| 33 | **WHAM! / WHAMR!** | Mono / 2-ch binaural | Semi-synthetic (WSJ0 + real cafe noise; WHAMR! adds sim RIR) | 8 / 16 kHz; 20k train / 5k cv / 3k test | **T3** (Noise BY-NC; speech LDC) | State whether WHAMR! targets anechoic dry speech or reverberant direct speech (3–5 dB gap) |
| 34 | **[EchoSet](https://arxiv.org/abs/2410.01469)** | Single-channel | 3D physical reverberation with object occlusion + real materials | 16 kHz; large-scale reverberant split from TIGER | **T1** (Open with repo) | More realistic non-shoebox diffraction than ISM; strong stress test for compact separators |
| 35 | **[DNS Challenge 1–5](https://arxiv.org/abs/2303.11510)** | Mainly 1-ch (DNS4/5 add 2.5 min personalized track) | Dynamic synthesis + crowdsourced real-device blind test | 16 / 48 kHz; hundreds to thousands of hours | **T1/T3** (MIT code; [mixed clips](https://github.com/microsoft/DNS-Challenge#dataset-licenses)) | Hard $\le 40\ \mathrm{ms}$ latency cap; aggressive suppression boosts BAK while hurting WAcc |
| 36 | **[URGENT 2024](https://arxiv.org/abs/2406.04660) / [2025](https://arxiv.org/abs/2505.23212) / 2026** | 1-ch universal track across 8–48 kHz sampling rates | Dynamic 7-distortion synthesis + 5-language real blind set | 8–48 kHz; ~2.5k h (2024) -> ~60k h (2025) | **T1/T2** (Apache-2.0 / CC BY) | 13+ metric composite rank; pure generative models score high DNSMOS yet risk WER drift |
| 37 | **[DEMAND](https://doi.org/10.5281/zenodo.1227121) & VoiceBank+DEMAND** | DEMAND 16-mic 4x4 planar; VB-DEMAND mono | DEMAND pure real noise; VB-DEMAND semi-synthetic dry | 16 / 48 kHz; DEMAND >6 h (7.02 GB); VB ~4 GB | **T1/T2** (CC BY 4.0 / BY-SA 3.0) | VB-DEMAND tests only 2 speakers with zero reverb; see [book excerpt](../codes/chapters/ch02/real_audio/README.md) |
| 38 | **[DIHARD III / VoxConverse](https://arxiv.org/abs/2506.18623)** | Mono (DIHARD 11 domains; VoxConverse in-the-wild A/V) | Pure real hard multi-speaker speech and broadcasts | 16 kHz; DIHARD ~67 h; VoxConverse ~64–74 h | **T3/T1** (DIHARD LDC; Vox BY 4.0) | DIHARD III enforces 0 s collar + overlap; VoxConverse intro music/applause drives FA |

**Track 4: Acoustic Echo Cancellation and Non-Intrusive Scoring Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 39 | **[Microsoft AEC Challenge](https://arxiv.org/abs/2309.12553)** (2021–2023) | 1 mic + 1 far-end loopback (plus pAEC track) | Crowdsourced >10,000 real devices + 10,000 synthetic clips | 16 / 48 kHz; tens of thousands of STFE/DT/STNE clips | **T1/T3** (MIT code; [clip terms](https://github.com/microsoft/AEC-Challenge#dataset-licenses)) | 2023 tightened latency to $\le 20\ \mathrm{ms}$; real clips contain lag jumps and clipping |
| 40 | **[AECMOS Benchmark & Model](https://arxiv.org/abs/2110.03010)** | Three inputs (loopback + mic + enhanced output) | Trained/validated on crowdsourced ITU-T P.808 ratings | 16 / 48 kHz; needs no clean near-end reference | **T1** (MIT code & ONNX scorer) | ERLE or DNSMOS alone can score leaked echo highly; report DT Echo and DT Deg separately |

**Track 5: Distributed Asynchronous Wireless Array (WASN) Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 41 | **[LibriWASN](https://arxiv.org/abs/2308.10682)** | 9 heterogeneous async devices, 29 ch (5 phones + 4 nodes) | Real-room playback (2 rooms, real SRO −40 to +416 ppm) | 16 kHz nominal; ~20 h ([19 Zenodo parts](https://doi.org/10.5281/zenodo.7960972), 53.26 GB) | **T1** (CC BY 4.0) | Cross-device MVDR self-cancels within seconds without SRO sync; supports single-part fetch |
| 42 | **[DiPCo](https://doi.org/10.5281/zenodo.8122551) & Mixer 6 Speech** | DiPCo five 7-mic UCAs (35 ch); Mixer 6 14 mixed mics | Pure real multi-room dinners (DiPCo) and interviews (Mixer 6) | 16 kHz; DiPCo ~6 h; Mixer 6 ~80+ h | **T1/T3** (DiPCo CDLA-1.0; Mixer 6 LDC) | Core CHiME-7/8 heterogeneous subsets; watch clock skew and large channel-level spread |
| 43 | **ASN-UPB (CN-UPB / WASN)** | Multi-node asynchronous Raspberry Pi sensor network | Real-room captures and async clock-sync testbeds | 16 kHz; multi-room asynchronous synchronization suite | **T1** (Academic open) | Checks sub-ppm blind SRO tracking (WACD/DWACD) over long continuous recordings |

**Track 6: Spatial Sound Fields, HRTF, Wearables, and Hearing-Aid Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 44 | **[SADIE II](https://doi.org/10.5281/zenodo.12542676)** | 20 subjects (incl. KU100 & KEMAR) HRIR/BRIR in SOFA | Pure real anechoic and reverberant measurements | 44.1 / 48 / 96 kHz; 124.6 MB total (0.71 MB/subject) | **T1** (Apache-2.0) | Lightweight standard SOFA library; align SOFA azimuth convention to textbook coordinates |
| 45 | **[HUTUBS](https://doi.org/10.14279/depositonce-8487)** | 96 subjects, 440/1730 grids (measured + BEM + 3D meshes) | Pure real captures paired with BEM simulations | 44.1 kHz; 96 subjects with full anthropometry | **T1** (CC BY 4.0) | Mainstay corpus for personalized HRTF upsampling and anthropometric regression |
| 46 | **[SONICOM](https://doi.org/10.60887/pj6ung2un646z221) & CIPIC** | SONICOM >200 humans; CIPIC 45 humans (SOFA) | Pure real multi-lab anechoic HRTF measurements | 48 / 96 kHz (SONICOM); 44.1 kHz (CIPIC) | **T1** (CC BY 4.0 / academic) | Fetch SONICOM via its official DOI rather than unrelated Zenodo PDF records |
| 47 | **[Denk Hearpiece](https://doi.org/10.5281/zenodo.3733190) & COAT** | 4-mic open in-ear device (87 angles + eardrum/canal TFs) | Pure real 25-human repeated re-insertion + KEMAR | 48 kHz; open vs. occluded canal TFs and feedback paths | **T1/T2** (CC BY / BY-SA 4.0) | Captures true occlusion boost (10–25 dB) and hear-through comb notches over scalar models |
| 48 | **[Vibravox](https://arxiv.org/abs/2407.11828) & ABCS** | Vibravox 5 body sensors + air; ABCS air + bone 2-ch | Pure real synchronized captures (3D HOA noise / Mandarin) | 48 kHz (188 talkers, 38–45.5 h/sensor); 16 kHz (42 h) | **T1/T3** (Vibravox BY 4.0; ABCS acad.) | Body sensors roll off sharply above 2 kHz; separate fusion from bone-only BWE |
| 49 | **[EasyCom](https://arxiv.org/abs/2107.04174) & SPEAR** | 6-mic AR glasses + 6-DoF head pose + 102-deg RGB | Pure real noisy restaurant talk (SPEAR adds TASCAR + ATFs) | 48 kHz / 32-bit; EasyCom 5.3–6.6 h; SPEAR ~102 GB | **T3/T1** (EasyCom BY-NC; tools T1) | Frequent head turns and loud self-speech make head-scattering manifold priors vital |
| 50 | **[Project Aria AEA](https://arxiv.org/abs/2402.13349) & Ego4D** | 7-mic smart glasses + eye gaze + 6-DoF SLAM + RGB/IMU | Pure real egocentric everyday multimodal sequences | 48 kHz; Aria AEA 143 indoor activity sequences | **T3** (Official research agreement) | Same hardware lineage as CHiME-8 MMCSG and CHiME-9 ECHI with real head turns |
| 51 | **[Clarity CEC1–3 / CPC](https://arxiv.org/abs/2311.14490)** | Binaural 6-mic BTE hearing aids (3L + 3R) + audiograms | CEC1–2 sim living rooms; [CEC3](https://doi.org/10.5281/zenodo.17063943) adds real HOA RIRs & turns | 32 / 44.1 kHz; thousands of scenes (CEC3 20.3 GB) | **T1** (CEC3 CC BY 4.0) | **Hard $\le 5\ \mathrm{ms}$ causal cap**: standard 32 ms frames violate hearing-aid limits |
| 52 | **Spatial-LibriSpeech & SonicSet** | Sphere, FOA, and dynamic binaural multi-mic renders | Geometric acoustic rendering with moving sources | 16 / 48 kHz; large-scale geometry & acoustic ground truth | **T1/T3** (Per release terms) | Useful for $T_{60}$/DRR pretraining and 3D ablations; fine-tune on real data before ship |

**Track 7: Industrial Acoustic Imaging and Embodied Robot Ego-Noise Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 53 | **[Pyramic](https://doi.org/10.5281/zenodo.1209563)** | 48-mic 3D MEMS tetrahedral/planar array | Pure real anechoic RIRs and indoor multi-source captures | 48 kHz; 48 synchronized channels + calibration | **T1** (CC BY 4.0) | Tests high-channel MEMS gain/phase uniformity and wideband spatial listening focus |
| 54 | **[MIRACLE](https://doi.org/10.14279/depositonce-20106)** | 64-mic Vogel golden-angle spiral ($1.5\times 1.5\ \mathrm{m}$) | Pure real anechoic + rigid-wall specular reflection captures | High-precision rig; 856,128 measured IRs | **T1** (DepositOnce open) | Primary Sim-to-Real and specular ghost-removal benchmark for neural acoustic imaging |
| 55 | **[FAN-01 Axial Fan](https://doi.org/10.5281/zenodo.15113105)** | Multichannel phased-array HDF5 (VRA-M derotated) | Pure real rotating axial-fan aeroacoustic captures | Industrial tunnel rate; Acoular reference dataset | **T1** (BSD-3-Clause) | Direct benchmark for rotating blade-tip vortex DAMAS and CLEAN-SC maps |
| 56 | **BTU / DLR / NASA / ONERA Array Benchmark** | `b0`–`b15` / B1–B12 (64-mic spiral); DLR ATRA 231-mic | Synthetic aeroacoustics + real wind-tunnel and flyover runs | 48–51.2 kHz; 15+ synthetic and 6+ real wind-tunnel HDF5 | **T1/T3** ([b11 open](https://doi.org/10.14279/depositonce-8460); rest request) | Integrated SPL depends on grid spacing and diagonal removal (DR); report integration area |
| 57 | **[IICA](https://doi.org/10.5281/zenodo.7551606) & SRIRACHA** | IICA mono industrial leak; SRIRACHA variable-wall multi-mic | Pure real compressed-air valve/pipe leaks + hydraulic press | 48 kHz / 32-bit (30 s industrial leak clips) | **T3** (IICA **CC BY-NC-ND 4.0**) | **License trap**: IICA forbids commercial/derivative redistribution; use FAN-01/Pyramic publicly |
| 58 | **DREGON & SPCup19** | 8-mic 3D cube (8SoundSEE) mounted under a quadcopter | Pure real hovering and flight captures + OptiTrack pose | 44.1 kHz; ego-noise, clean speech, and live flight sets | **T1/T3** (Inria academic open) | Non-stationary rotor ego-noise hits −15 to −25 dB SNR; static noise covariances leak |
| 59 | **AIRA & AIRA-UAS** | Equilateral triangle, 3D 16-mic, and UAV arrays | Pure real captures from anechoic chambers to loud malls | 16 / 48 kHz; real-time robot DOA & enhancement clips | **T1/T3** (Academic open) | Pairs with ODAS / HARK to stress-test multi-source robot tracking in real crowds |
| 60 | **[RoboHEARD](https://arxiv.org/abs/2612.40614)** | Mobile service-robot multi-mic array + multi-view cameras | Pure real HRI with motor/fan ego-noise and body motion | Multimodal synchronized A/V and 3D tracking sequences | **T3** (Per project release) | Jointly scores multi-talker ASR WER and dynamic 3D tracking under robot self-noise |

**Track 8: Conditional Target Extraction, Audio-Visual, and Full-Duplex LLM Benchmarks**

| # | Dataset / Benchmark | Channels & Geometry | Real vs. Synthetic | Sample Rate & Scale | License Tier | Key Pitfalls & Evaluation Notes |
|---|---|---|---|---|---|---|
| 61 | **[MISP 2021–2025](https://arxiv.org/abs/2505.13971)** | Far 6-mic ULA + mid 2-mic + near wearable + cameras | Pure real Mandarin living-room TV chat and meetings | 16 kHz; 120+ h (sliced ~20 min to curb clock drift) | **T3** (Academic registration) | Covers AVSD, AVSR, AVTSE, and AVDR; must handle low-pixel far-field lip occlusion |
| 62 | **[Sound Bubbles](https://doi.org/10.1038/s41928-024-01276-z) & [RealSSA](https://arxiv.org/abs/2610.32749)** | Sound Bubbles 6-mic headphones; RealSSA A/V multi-talker | Mixed sim & real (RealSSA: 1–5 near + 10–15 far talkers) | 16 kHz; distance-zone control and dense AV-TSE | **T1/T3** (Bubbles CC0; RealSSA acad.) | Small headphone apertures weaken far-distance resolution; RealSSA avoids 2-talker overfit |
| 63 | **VoxCeleb2** | Mono audio + speaker face video | In-the-wild real celebrity interviews and talks | 16 kHz; ~2,400 h, 6,112 speakers, >1M clips | **T3** (Academic research license) | Backbone for voiceprint enrollment and AV-TSE; clips contain real applause and music |
| 64 | **LRS2 / LRS3** | Mono audio + lip-aligned video (25 fps) | Real broadcast TV and TED talk audio-visual clips | 16 kHz; LRS2 ~224 h; LRS3 ~438 h | **T3** (Signed DUA; no open direct link) | Clean 2-talker LRS2-2Mix overfits quickly; validate with heavy noise and lip occlusion |
| 65 | **[AudioCaps / AudioSet](https://arxiv.org/abs/2308.04437)** | Mono/stereo general environmental audio | Real in-the-wild sounds (527 AudioSet classes; captions) | 16 / 32 / 48 kHz; AudioSet ~5,800 h; AudioCaps ~51k | **T1/T3** (Labels BY 4.0; media terms) | Standard text-queried extraction benchmark (AudioSep/FlowSep); report SI-SDRi & SDRi |
| 66 | **[Full-Duplex-Bench](https://arxiv.org/abs/2503.04721) ([v1.5](https://arxiv.org/abs/2507.23159))** | Full-duplex Speech-LLM bidirectional real-time streams | Interactive barge-in, backchannel, and pause dialogue suite | 16 / 24 kHz; covers Yield, Keep, and background talk | **T1** (Academic open suite) | Measures Stop Latency, Yield/Keep accuracy, and overlapping semantic/ASR preservation |

**Cross-Track Lookup by Array Geometry and Causal Latency Budget**

Use this cross-reference matrix to map hardware geometry or end-to-end latency caps directly onto target benchmarks:

| Geometry / Latency Tier | Physical or Latency Boundary | Representative Benchmarks | Key Metrics & Engineering Focus |
|---|---|---|---|
| **Linear / Nested ULA** | 4–15 mics, 2–32 cm spacing | CHiME-5/6, MISP, LOCATA (DICIT), ACE, dEchorate, RealMAN | Watch $180^\circ$ front-back mirroring and endfire widening |
| **Tabletop Circular UCA** | 6–8 mics, $r=4.25$–$10\ \mathrm{cm}$ | SMS-WSJ, LibriCSS, NOTSOFAR-1, AMI, AliMeeting, REVERB, CAV3D | Full $360^\circ$ coverage; focus on high-overlap CSS |
| **Spherical & FOA/HOA** | 4-mic tetra to 32-mic sphere | LOCATA (Eigenmike), STARSS22/23, STAIRS26, L3DAS, Motus, OpenAIR | Watch low-band $b_n(\kappa r)$ noise blow-up and 3D range |
| **Large Planar / Spiral** | 16–231 element 2D arrays | DEMAND, RealMAN, Pyramic, MIRACLE, FAN-01, BTU B1–B12 | Check PSF sidelobes, diagonal removal, and derotation |
| **Wearables, BTE & Body** | 4–7 head/ear mics or bone | EasyCom, SPEAR, Aria AEA, Clarity CEC, CHiME-9 ECHI, Vibravox, Hearpiece | Head diffraction manifolds, occlusion boost, self-speech |
| **Async WASN & Robots** | Unsynced clocks / ego-noise | LibriWASN, DiPCo, ASN-UPB, DREGON, AIRA, RoboHEARD | Validate blind SRO sync and −15 dB non-stationary noise |
| **Ultra-Low Latency ($\le 5\ \mathrm{ms}$)** | Open-canal hearing-aid cap | Clarity CEC1–3, Denk Hearpiece hear-through | Requires 2–4 ms oversampled WOLA; report HASPI/HASQI v2 |
| **Real-Time Telecom (10–40 ms)** | AEC $\le 20\ \mathrm{ms}$; ECHI $\le 20\ \mathrm{ms}$; DNS $\le 40\ \mathrm{ms}$ | AEC Challenge, CHiME-9 ECHI, DNS 1–5, Full-Duplex-Bench | Report AECMOS, P.835, WAcc, Stop Latency, and OS jitter |
| **Streaming Chunks (32 ms–1 s)** | Bounded-lookahead CSS/logs | LibriCSS streaming, RealSSA, CHiME-8 MMCSG | Plot latency-quality Pareto curves; test long-stream drift |
| **Offline Meeting & Metrology** | Non-causal multi-pass allowed | CHiME-6/7/8 DASR, NOTSOFAR-1, AMI, AliMeeting, URGENT, BTU | Never label offline scores as real-time on-device metrics |

**Core Open-Source Libraries** (track active releases and API changes in the [Living Ecosystem Yearbook §4.1](../ecosystem/frontiers_EN.md#sec-4-1)):

| Library | Source License | Capabilities & Chapters | Engineering Notes |
|---|---|---|---|
| `pyroomacoustics` | MIT | Image-source/ray-tracing RIRs, DOA, beamforming (§2.4, §4, Prob. 16) | Go-to room simulator; not a real-time embedded benchmark |
| `Acoular` | BSD-3-Clause | Acoustic imaging CSM, DAS, CLEAN-SC, DAMAS ([Topic I](12_acoustic-imaging.md)) | Check `steer_type` and mic sensitivity calibration before plotting |
| `doatools` | MIT | Manifolds, difference coarrays, MUSIC/ESPRIT, sparse DOA (§3.3, §4) | Verify coordinate axis order and zero-degree angle convention |
| `nara_wpe` | MIT | NumPy/PyTorch multichannel WPE reference (§7) | Watch offline vs. online `delay` frame-indexing conventions |
| `pyfar` / `libmysofa` | MIT / BSD-3-Clause | Sweep deconvolution and lightweight AES69 SOFA HRTF I/O (§2.4, [Topic III](14_spatial-wearable-arrays.md)) | Convert SOFA angles to book array frame before combining |
| `pb_bss` / `ESPnet` / `SpeechBrain` | MIT / Apache-2.0 | Spatial mixtures (cACGMM/GSS), separation, ASR pipelines (§5.9, §8, §15) | Check pretrained checkpoint licenses separately from source code |
| `pyannote.audio` | MIT (code) | Neural diarization, VAD, speaker embeddings ([Topic IV](15_target-extraction-diarization.md)) | Pretrained weights often carry CC BY 4.0 or gated terms |
| WebRTC AEC3 / Silero VAD | BSD-3-Clause / MIT | Production real-time AEC3/NS/AGC and light VAD (§6.8) | Distinguish maintained libraries from archived `py-webrtcvad` |

**Core Conferences**: ICASSP, Interspeech, WASPAA, IWAENC, HSCMA, DCASE Workshop.

**Core Journals**: *IEEE Transactions on Audio, Speech and Language Processing* (TASLP), *IEEE JSTSP*, *JASA*, *Speech Communication*.

**Challenges and Historical Milestones**: CHiME drives far-field multi-talker ASR, DCASE drives spatial sound event detection, and REVERB / ICASSP DNS & AEC drive dereverberation, enhancement, and full-duplex echo cancellation. For recent calendars (CHiME-9/10, latest DCASE tracks, URGENT), consult the quarterly updated **[Living Ecosystem Yearbook §1.1](../ecosystem/frontiers_EN.md#sec-1-1)**. Classic milestones appear below:

| Era | Defining Milestones |
|---|---|
| 1940s–1960s | Radar and sonar array foundations (Bartlett conventional beam scan) |
| 1969–1972 | Capon minimum-variance spectral estimation (1969); Frost time-domain LCMV beamforming (1972) |
| 1979–1982 | Allen & Berkley rectangular image-source model (1979); Griffiths & Jim GSC (1982) |
| 1986–1989 | MUSIC (1986) and ESPRIT (1989) super-resolution DOA; 1990s Elko differential arrays |
| 2001–2010 | Brandstein & Ward and Benesty monographs; Nakatani et al. WPE (2010); Pal & Vaidyanathan nested arrays (2010) |
| 2011–2018 | First CHiME challenge (2011); consumer smart speakers (2014); neural-mask beamforming and GSS |
| 2019–present | Deep DOA, complex-spectrum separators, conditioned TSE, geometry-agnostic front-ends, and full-duplex Audio-LLM front-ends |

<a name="sec-17-3"></a>

### 17.3 Dynamic Simulation Infrastructure, Sim-to-Real Gap, Evaluation Pitfalls, and Frontiers

Fast-moving frontier surveys, CHiME/DCASE calendars, open-source releases, and hardware BOMs live in Layer 4 at **[Living Ecosystem Yearbook §1.2](../ecosystem/frontiers_EN.md#sec-1-2)**, while detailed reproduction scopes stay in the [Source Reproduction Guide](../codes/chapters/ch00/research_en/04_source_reproduction.md#appendix-b-reproduction) and [AEC/WPE/Separation Research Guide](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md). This section consolidates three durable training and evaluation foundations: dynamic multichannel simulation pipelines, the measured Sim-to-Real gap with mixed-data recipes, and ten recurring evaluation pitfalls, closing with the permutation-symmetry rule for [E17-09](#e17-09).

**Industrial Dynamic Online Mixing and Multichannel RIR Simulation Pipeline**

Static pre-mixed synthetic datasets allow deep networks to memorize fixed early-reflection patterns and speaker pairings. Production multichannel training therefore relies on **dynamic online mixing**: every training step draws disjoint dry speech, measured or image-source RIRs, multichannel noise, and hardware perturbations on the fly while isolating speakers and physical rooms strictly across train, validation, and test splits.

```text
+------------------+    +------------------+    +------------------+
| Dry Speech Pool  |    | RIR Pool         |    | Noise Pool       |
| Disjoint talkers |    | Measured + ISM   |    | Diffuse + point  |
| across splits    |    | Disjoint rooms   |    | DEMAND / WHAM    |
+--------+---------+    +--------+---------+    +--------+---------+
         |                       |                       |
         +-----------+-----------+                       |
                     v                                   v
         +---------------------------------------------------+
         | Online Multichannel Convolution & Dual-Ref Labels |
         |  - Peak align: track direct peak, trim FIR lag    |
         |  - Dual targets: dry s_dry vs. 0-50 ms s_early    |
         +-------------------------+-------------------------+
                                   v
         +---------------------------------------------------+
         | Dynamic Degradation & Hardware Non-Ideality       |
         |  - Random SNR / DRR  - Speaker clipping & AGC/DRC |
         |  - Clock SRO drift   - Gain/phase error, dead mic |
         +-------------------------+-------------------------+
                                   v
         +---------------------------------------------------+
         | Multi-Topology Sampling & Perm-Invariant Batch    |
         +---------------------------------------------------+
```

Four engineering rules govern this pipeline. First, enforce **strict disjoint splits** across speakers, physical rooms (such as multi-position captures inside BUT ReverbDB, ACE, or Arni), and source noise files. Second, **align direct-path peaks** to the reference-mic RIR maximum so the model does not waste receptive field compensating fractional-delay group lag. Third, **inject realistic hardware imperfections** after RIR convolution, including $\pm 1$–$3\ \mathrm{dB}$ gain error, $\pm 5^\circ$–$15^\circ$ phase skew, soft speaker clipping, cross-device SRO drift, and random channel zeroing for dead-mic resilience. Fourth, **balance operating regimes** across single-talk, double-talk, zero-overlap, and target-silent segments so models remain stable outside full-overlap mixtures.

![Figure 262: Dynamic online multichannel simulation training pipeline with hardware non-ideality injection](../figures_en/fig262_dynamic_multich_sim_training_flow.png)

Figure 262 summarizes the online multichannel simulation pipeline from disjoint source pools to Sim-to-Real fine-tuning. On-the-fly RIR convolution injects gain/phase skew, clipping, SRO drift, and dead-mic dropouts while generating paired $s_{\mathrm{dry}}$ and $s_{\mathrm{early50}}$ targets.

**Quantified Sim-to-Real Gap and Mixed Real-Data Recipes**

Multichannel corpora span three realism tiers: **L1 pure real recordings** (preserving true vocal directivity, head shadowing, mic mismatch, and speaker nonlinearity, but lacking sample-exact dry targets), **L2 semi-synthetic bridges** (real-room playback or measured RIR/ATF convolution such as LibriCSS, NOTSOFAR-1's 1,000 h ATF set, and EARS-Reverb), and **L3 pure geometric simulation** (shoebox ISM, ideal for ablations and pretraining yet separated from reality by five gaps: ideal transducers, flat rigid walls, omnidirectional point sources, zero nonlinearity, and zero SRO).

Table 4 of [RealMAN (NeurIPS 2024)](https://arxiv.org/abs/2406.19959) provides hard evidence of Sim-to-Real reversal on real 32-mic recordings:

| 32-Mic Real Test Condition | SpatialNet Training Source | SI-SDR (dB ↑) | WB-PESQ (↑) | DNSMOS-OVR (↑) | Mandarin CER (% ↓) | Engineering Takeaway |
|---|---|---:|---:|---:|---:|---|
| Real static talker | Unprocessed single mic | −9.8 | 1.15 | 1.51 | **19.9%** | Raw far-field noisy baseline |
| Real static talker | Pure simulation training | **−2.6** | 1.38 | 1.89 | **26.5%** | Denoising metrics rise, yet manifold mismatch worsens CER by 6.6 pp |
| Real static talker | RealMAN real recordings | **+6.1** | **2.10** | **2.62** | **16.0%** | Gains +8.7 dB SI-SDR over sim training and cuts CER by 10.5 pp |
| Real moving talker | Sim vs. real training | −2.7 vs. **+3.8** | 1.30 vs. **1.90** | 1.78 vs. **2.52** | ~30.2% vs. **21.5%** | Moving talkers and room diffraction widen the Sim-to-Real drop further |

Production teams therefore adopt a **two-stage mixed recipe**: pretrain on L3 dynamic simulation blended with 20%–40% L2 measured RIRs, real multichannel noise, and aggressive mic/channel perturbations, then fine-tune at a low learning rate on L1 real recordings or L2 target-hardware ATFs while retaining replay regularization. For cross-array deployment, pair geometry-agnostic networks with analytic mask-based MVDR/GSS and smooth low-confidence fallback.

**Ten Recurring Evaluation Pitfalls Checklist**

Before citing external numbers or signing off internal releases, audit these ten recurring benchmark failures:

| # | Evaluation Pitfall | Misleading Consequence | Recommended Fix |
|---:|---|---|---|
| 1 | **Oracle masks or truth in main tables** | True DOA, oracle VAD, or oracle noise covariance inflates gain by 5–15 dB | Run primary benchmarks strictly zero-Oracle; isolate Oracle as an upper bound |
| 2 | **Speaker, RIR, or noise split leakage** | Inflated test metrics that collapse in a new physical room | Enforce disjoint speaker IDs, physical room IDs, and noise recordings |
| 3 | **Mixing dry vs. early-reflection references** | Early-preserving WPE yields negative dry SI-SDR and looks broken | Report $\mathrm{SI\text{-}SDR}_{\mathrm{dry}}$, $\mathrm{SI\text{-}SDR}_{\mathrm{early50}}$, SRMR, and WER together |
| 4 | **Dividing RTF by window length or channels** | Using $32\ \mathrm{ms}$ window hides deadline overruns under $10\ \mathrm{ms}$ hops | Compute RTF strictly over the newly consumed **hop $H/f_s$**, plus p99 lag |
| 5 | **High DNSMOS/BAK hiding ASR WER collapse** | Heavy suppression or generative hallucination degrades word accuracy | Gate enhancement scores jointly with frozen downstream ASR WER/CER or WAcc |
| 6 | **Scoring AEC by ERLE or DNSMOS alone** | Clean leaked echo scores high on DNSMOS; single-talk ERLE hides DT cuts | Use 3-input [AECMOS](https://arxiv.org/abs/2110.03010) (DT Echo & DT Deg) plus ITU-T P.340 |
| 7 | **Mixing DER collars or omitting overlap** | A `0.25 s` collar without overlap can cut reported DER in half | State `collar` (0 s vs. 0.25 s) and overlap inclusion explicitly |
| 8 | **Comparing WER across mismatched ASR backends** | Better language models or text cleaning get credited to the array front-end | Lock identical ASR weights, decoding flags, and [MeetEval](https://arxiv.org/abs/2307.11394) / `chime-utils` |
| 9 | **Mixing Dynamic Mixing or silence-gate rules** | Static vs. DM mixing or active-frame filters shift DOA MAE by 2–3x | Match augmentation recipes, overlap ratios, and active-speech gates |
| 10 | **Labeling offline non-causal scores as real-time** | Bidirectional models fail 5–20 ms hearing-aid and telecom caps | State lookahead, STFT framing latency, parameter count, and on-target RTF |

**Permutation-Symmetric Front-End Principle (Anchoring E17-09)**

Beyond data recipes, array-agnostic neural front-ends rely on permutation symmetry. The canonical **Transform-Average-Concatenate (TAC)** block (Luo et al., [ICASSP 2020](https://arxiv.org/html/1910.14104v3)) keeps the pooled mean permutation-invariant and per-channel outputs permutation-equivariant, though adding or duplicating channels shifts the mean (see [E17-09](#e17-09) for hand checks and zero-padding mask traps).

<a name="sec-17-4"></a>

### 17.4 Common Pitfalls and Troubleshooting Guide

> **Fast Reverse Lookup by Audible Symptom**: Hearing muffled voice, echo howling, 1.25-second periodic drop-outs, metallic comb timbre, water-bubble artifacts, or clipped word onsets? Open the **[Audio Symptom Troubleshooting Cheatsheet](../solutions_en/cheatsheets/symptom_troubleshooting.md)** to jump directly from 13 audible symptoms to root causes, listening clinics, and NumPy micro-toys.

During integration, pipelines often run without crashing while audio quality collapses. For cascaded multi-mic front-ends, follow **upstream-first triage**: inspect hardware clipping, polarity, and clock synchronization before touching AEC, WPE, DOA, or beamformer tuning, because downstream stages cannot repair upstream physical distortion.

The hands-free energy ledger from [E17-13](#e17-13) shows why order matters. With unit reference speech $P_{\mathrm{tar}}=1.0$ and initial total interference $10.5$ (far-end echo $10.0$, late reverb $0.50$, self-noise $0.01$), baseline $\mathrm{SINR}=-10.2\ \mathrm{dB}$:

| Triage Path | Residual Echo | Residual Reverb | Self-Noise | Output SINR (dB) | Diagnostic Takeaway |
|---|---:|---:|---:|---:|---|
| Raw single-mic input | 10.0 | 0.50 | 0.010 | −10.2 | Far-end echo accounts for $95\%$ of interference |
| Wrong: skip AEC; tune WPE + 2-mic BF only | 10.0 | 0.05 | 0.005 | −10.0 | Cutting reverb $10\times$ lifts total SINR by just $0.2\ \mathrm{dB}$ |
| Right Step 1: fix 20 dB linear AEC first | 0.10 | 0.50 | 0.010 | +2.2 | Single step jumps $+12.4\ \mathrm{dB}$; reverb now dominates |
| Right Steps 2–3: add MIMO-WPE + 4-mic MVDR | 0.025 | 0.025 | 0.0025 | +12.8 | Outperforms wrong path by **$22.8\ \mathrm{dB}$** |

Figure 178 turns this energy ledger into the textbook's unified **six-stage upstream-first triage tree**:

![Figure 178: Six-stage upstream-first troubleshooting decision tree for microphone-array systems](../figures_en/fig178_upstream_first_troubleshooting.png)

Read Figure 178 top to bottom and branch right on any red arrow. Stages 01–06 screen hardware/ADC clipping and polarity, SRO and reference delay, AEC convergence and nonlinear residuals, WPE prediction delay and early-reflection safety, DOA calibration and steering mismatch, and beamformer diagonal loading plus post-NS. Advance down green arrows only after the current stage passes.

Below are twelve high-frequency field failures organized by Figure 178's six stages:

**Stage 1 · Hardware / ADC Clipping and Inverted Polarity**

One-minute check—**Green**: per-channel peak $<-1\ \mathrm{dBFS}$, positive zero-lag cross-correlation, airtight acoustic gaskets. **Red**: flat-top full-scale clipping, inverted-phase negative correlation, or low-band cavity leakage. Lower **PGA** gain, fix TDM polarity, and seal gaskets first.

1. **Full-scale screeching, DC saturation, or channel swaps on PDM/TDM arrays** → Inspect bus timing and bias in order: (1) swapped PDM `L/R` select pins or clock-edge mismatch causing dual-channel aliasing; (2) inverted TDM `FSYNC` polarity, wrong word length (16/24/32-bit), or 1-bit slot shift flipping the sign bit; (3) missing input DC-blocking high-pass filter causing fixed-point saturation. Lower **PGA** gain below $-1\ \mathrm{dBFS}$ and check zero-lag cross-correlation signs (§10.2).
2. **Differential or superdirective MEMS arrays lose low-frequency directivity completely** → Inspect **silicone mic gasket seals** immediately. Low-frequency differential patterns rely on tiny pressure phase differences across ports; any internal cavity air leak shorts those pressures together, erasing nulls and exploding self-noise (§5.4, §10.2).

**Stage 2 · Sampling Rate Offset (SRO) and Reference Alignment**

One-minute check—**Green**: $|\rho_{\mathrm{sro}}| < 5\ \mathrm{ppm}$, zero driver `xrun` glitches, aligned reference buffer. **Red**: sliding inter-mic phase slope, `xrun` jumps, or periodic volume ripples after ISTFT. Lock one master clock, add fractional resampling, and verify buffers.

3. **Multi-mic recordings drift progressively out of alignment** → Distinguish fixed startup offset, sporadic driver `xrun` drops, and cross-crystal $\rho_{\mathrm{sro}}$. Drive all single-device mics from one shared hardware master clock. Across independent devices, estimate $\rho_{\mathrm{sro}}$ continuously and apply fractional-delay resampling. PDM and TDM are board-level serial buses; they do not synchronize separate crystals (§10.2).
4. **Real-time AEC suffers sudden brief echo bursts in a quiet static room** → Check driver `xrun` logs, frame counters, and ring-buffer levels. Compacting samples after a drop shifts capture-to-reference lag by one block, while zero-filling injects invalid frames that perturb filter weights ([§10.2.1](10_engineering-practice.md#sec-10-2-1), [§6.4](06_aec.md#sec-6-4)).
5. **Periodic volume pumping after inverse STFT** → Verify whether synthesis divides sample-wise by the overlapped analysis-synthesis window product sum. Dual periodic Hann windows at $50\%$ overlap ($H=N/2$) fluctuate over $[0.5, 1]$, causing a $6.0\ \mathrm{dB}$ ripple whenever $4\mid N$. Switch to periodic square-root Hann at $H=N/2$ or periodic Hann at $H=N/4$ ([§0.2.4](00_math-foundations.md#sec-0-2-4), §2.5).

**Stage 3 · Linear AEC Convergence and Nonlinear Residuals**

One-minute check—**Green**: far-end single-talk linear $\mathrm{ERLE}\ge 10$–$15\ \mathrm{dB}$ and reference-capture lag error $\le 2\ \mathrm{ms}$. **Red**: single-talk $\mathrm{ERLE}<10\ \mathrm{dB}$, double-talk divergence, or amplifier harmonic clipping. Extend tail length, verify tap points, and tune nonlinear RES.

6. **Heavy residual echo or double-talk divergence** → Walk the reference path: verify digital tap placement includes EQ and sound effects, confirm block alignment, check loudspeaker clipping, and verify total tap length covers the acoustic tail. Once linear AEC converges cleanly yet harmonic residuals remain, tune [nonlinear RES/NLP](06_aec.md#sec-6-5) or evaluate neural AEC; see [§6.8](06_aec.md#sec-6-8) for WebRTC AEC3 triage.

**Stage 4 · WPE Prediction Delay and Early-Reflection Protection**

One-minute check—**Green**: prediction delay duration $\Delta H/f_s \in [20, 50]\ \mathrm{ms}$ ($\Delta\approx 2$–$6$ frames, sparing early reflections) and silence variance floor $\varepsilon_{\mathrm{dl}}>0$. **Red**: tiny $\Delta$ eroding direct speech/consonants, or noise surges in silence. Raise $\Delta$ and enforce floor $\varepsilon_{\mathrm{dl}}$.

7. **Muffled direct voice, weak consonants, or silence noise bursts after WPE** → First verify that prediction delay $\Delta$ is not too small ($\Delta=1$ cancels useful early reflections; see Fig. 23 and Prob. 11). Next check the variance regularization floor $\varepsilon_{\mathrm{dl}}$ preventing ill-conditioned silence inversions. Finally match frame length, prediction order $K$, and iterations to room $T_{60}$ (§7.2, §7.3).

**Stage 5 · DOA Calibration and Steering Mismatch**

One-minute check—**Green**: uncentered $L\ge M$ or centered $L>M$ (practice $L\ge 2M$), bounded covariance condition number, main peak inside valid angular field. **Red**: mirror false peak beats true peak, phase errors exceed $\pi/8$, or geometry tolerance fails. Recalibrate manifolds, check mirror aliasing, and inspect $\vec h_{\mathrm{rtf}}$.

8. **MUSIC shows no peak or jittery peaks** → Inspect covariance rank and 2-norm condition number: uncentered moments are singular for $L<M$ and centered covariances for $L\le M$. Check source count $K$, eigenvalue gaps, and strong coherent specular reflections. Forward-backward spatial smoothing applies only to shift-invariant layouts (such as ULAs) at the cost of aperture (§2.5, §4.6).
9. **GCC-PHAT peaks jump between discrete lag bins** → Usually caused by missing subsample interpolation, coarse lag grids, or strong reflections beating the direct peak (Fig. 13). Figure 12 uses $16\times$ frequency zero-padding; embedded code can substitute parabolic time interpolation or weighted phase-slope fitting (§4.2).
10. **SRP-PHAT produces mirror false peaks** → Separate three causes instead of blaming mic spacing blindly: (1) **geometric ambiguity**—ULAs have front-back/cone symmetry and planar arrays have top-bottom symmetry that bandwidth cannot break (§3.1); (2) **spatial aliasing**—check upper frequency, spacing, and steering angle jointly (§2.6, Prob. 2); (3) **multipath reflections**—evaluate wall geometry before restricting scan angles using valid mounting priors.
11. **Simulation shines while hardware fails** → Inject hardware tolerances one by one into simulation: element position error, gain/phase mismatch, enclosure diffraction, frequency ripple, $\rho_{\mathrm{sro}}$, and speaker distortion. Back-calculate millimeter placement tolerances from the allowable phase error ($\pi/12$ or $\pi/8$) at the highest operating frequency, and verify across multiple angles and distances.

**Stage 6 · Beamformer Diagonal Loading and Post-Filtering**

One-minute check—**Green**: undistorted target voice and $\mathrm{WNG}\ge 0\ \mathrm{dB}$. **Red**: muffled self-cancelled speech, negative-dB WNG with rising hiss, or musical noise. Switch to trace-relative $\alpha_{\mathrm{dl}}$, clean $\mathbf R_{nn}$, and tune post-filter smoothing.

12. **Target distortion or superdirective noise explosion** → For muffled targets, verify DOA, $\vec h_{\mathrm{rtf}}$, and array calibration, then check whether target leakage is contaminating noise covariance; reverberant rooms often require early-reflection $\vec h_{\mathrm{rtf}}$ instead of free-field plane waves (§5.3, §5.9). For excessive hiss, inspect WNG and diffuse-matrix condition number, adopt trace-relative loading $\alpha_{\mathrm{dl}}$ or explicit WNG floors, and tune post-filter smoothing to curb musical noise (§5.3, §5.4).

For multi-talker separation, tracking, and the four Special Topics, continue triage with this extension table:

| Module / Task | Typical Failure | First Checks & Physical Boundaries | Chapter |
|---|---|---|---|
| Separation (GSS / CSS / IVA) | Clean single chunks, yet speaker swaps, polarity flips, or level jumps at chunk seams | CSS: cross-chunk alignment, overlap polarity, scale (Fig. 71); AuxIVA: cross-bin alignment; mask BF: target leakage into interference covariance | §8.3–§8.6 |
| Multi-source tracking | Lagging tracks, dropped IDs during short pauses, or particle collapse | Separate tight gating from tiny process noise; distinguish observation age from state age (Fig. 72); check $N_{\mathrm{eff}}$ resampling and boundary reflections | §9.2–§9.4 |
| Acoustic imaging (DAS / DAMAS / CMF) | Broad mainlobes, dense sidelobe ghosts, or deconvolved SPL mismatch | Plot band PSF first; check coherent reflections violating independent CSM assumptions; check DR semidefiniteness and peak vs. integrated power (Figs. 62–64, 75) | §12.3–§12.10 |
| Distributed arrays | Multi-node SNR falls below single node, or comb distortion grows over time | Check cross-node SRO and startup lag first; check packet-loss windows injecting stale stats; in DANSE, verify cached weight updates right after broadcast (Figs. 65–67) | §13.5–§13.15 |
| Spatial & wearable arrays (FOA / BSM / wind / hear-through) | Open-sphere nulls, glasses high-band notches, in-head collapse, wind roar, metallic hear-through | Check open-sphere $\kappa R=\pi$ null; switch high band to BSM-MagLS; raise BMVDR mix $\beta$ for IC; trigger in-ear wind fusion via low-band coherence; check hear-through lag ($100\,\mu\mathrm{s}\to 5\,\mathrm{kHz}$ notch) | [§14.2–§14.10](14_spatial-wearable-arrays.md#sec-14-2) |
| Target extraction & diarization (TSE / bubble / TS-VAD / A/V) | Bystander leaks in target silence, dull single-talk fricatives, noisy micro-bubble, DER stuck $>25\%$, clipped A/V onsets | Enable Eq. (15-6) dual-state loss & Eq. (15-8) bypass; check $r_F=2D^2/\lambda$ against $\mathrm{WNG}\propto d^4$ drop; upgrade to multi-label TS-VAD + Eq. (15-27) exclusive GSS; compensate $\Delta t_{\mathrm{av}}$ with occlusion fallback | [§15.2–§15.6](15_target-extraction-diarization.md#sec-15-2) |

<a name="sec-17-5"></a>

### 17.5 Core Formula Quick-Reference Card

This section **exclusively covers acoustic physics and array-processing formulas** across Chapters 1–15. Pure math identities, decibel scales, complex calculus, and NumPy/SciPy pitfalls live in [Appendix A §16.3](16_appendix-symbols-math.md#sec-16-3) and [Chapter 0](00_math-foundations.md) with zero overlap. Always verify full assumptions in the linked chapter.

| Formula | Meaning and Validity Boundaries | Chapter |
|---|---|---|
| $10\log_{10}M$ | WNG (dB) of $M$-mic DSB under unit-modulus steering, distortionless normalization, and independent equal-power white noise; does not hold for unequal channel gains | §1, §5.2 |
| $r_F=2D^2/\lambda$ | Fraunhofer far-field phase-curvature scale (not a hard binary cutoff); check $r\gg D$, $1/r$ spread, and phase tolerance before assuming plane waves | §2.2, [§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $T_{60} = 0.161V/A$ | Sabine empirical reverberation time (weak uniform absorption, diffuse field) | §2.4 |
| $d_c = 0.057\sqrt{Q_{\mathrm{dir}}V/T_{60}}$ | Critical distance where direct and diffuse energies match; $Q_{\mathrm{dir}}=1$ for omnidirectional source | §2.4 |
| $\vec{x} = \vec{a}(\theta)s + \vec{v}$ | Far-field narrowband single-source array observation model | §2.3 |
| $\hat{\mathbf{R}}_{xx} = \frac{1}{L}\sum_{\ell=1}^L \vec{x}_\ell\vec{x}_\ell^H$ | Uncentered sample spatial second moment (widely called sample spatial covariance) | §2.5 |
| $d < \lambda/2$ | Sufficient condition eliminating endfire aliasing across $[-90^\circ,+90^\circ]$ for a ULA; at $d=\lambda/2$, $\pm 90^\circ$ endfire phases coincide | §2.6 |
| $\mathrm{HPBW}\approx\dfrac{0.886\lambda}{Md\cos\theta_0}$; $\mathrm{DI}=10\log_{10}\dfrac{\lvert B(\Omega_0)\rvert^2}{\frac{1}{4\pi}\int_{4\pi}\lvert B(\Omega)\rvert^2\mathrm{d}\Omega}$; $\mathrm{WNG}=\dfrac{\lvert\vec w^H\vec a(\theta_0)\rvert^2}{\|\vec w\|_2^2}$ | ULA half-power beamwidth (narrow mainlobe off endfire), 3D spherical directivity index, and white noise gain (Eqs. (2-11)–(2-13)) | §2.6 |
| $\mathrm{CRLB}(\theta)=\dfrac{6}{L_{\mathrm{snap}}\,\mathrm{SNR}\,M(M^2-1)\eta^2(\theta)}$,<br>$\eta(\theta)=\dfrac{2\pi d}{\lambda}\cos\theta$ | Local unbiased ULA azimuth variance floor for one deterministic far-field source in circular complex white Gaussian noise (Eq. (4-30), $L_{\mathrm{snap}}$ independent snapshots; ignores global aliasing) | §2.6, §4.8 |
| $R_{ij}=\sum_{k=1}^K P_k e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u_k}+\sigma_v^2\delta_{ij}$; $\hat r[\ell]=\dfrac{1}{N_\ell}\sum_{p_i-p_j=\ell}\hat R_{ij}$ | Sparse difference coarray virtual aperture extension (lag $\ell=p_i-p_j$, redundancy $N_\ell$, Eq. (3-10)); needs uncorrelated quasi-stationary sources and matched gains | §3.3, E03-07 |
| $\hat\theta = \arcsin(c\hat\tau_{12}/d)$ | Two-mic far-field TDOA-to-azimuth principal branch ($\tau_{12}=t_1-t_2$ from $X_1X_2^*$ peak); resolving front-back mirroring needs extra baselines | §2.1, §4.2 |
| $R_{12}(\tau)=\int_{-\infty}^{\infty}\Phi(f)G_{12}(f)e^{\mathrm{j}2\pi f\tau}\mathrm{d}f$ | Generalized Cross-Correlation ($G_{12}=X_1X_2^*$); $\Phi(f)=1/\lvert G_{12}(f)\rvert$ gives PHAT weighting | §4.2 |
| $\hat{\vec p}=\arg\max_{\vec r}\sum_{(i,j)}R_{ij}^{\mathrm{PHAT}}\bigl(\tau_{ij}(\vec r)\bigr)$ | Steered-Response Power (SRP-PHAT) multi-pair spatial grid voting | §4.3 |
| $P_C(\theta)=1/\bigl(\vec{a}^H(\theta)\hat{\mathbf{R}}_{xx}^{-1}\vec{a}(\theta)\bigr)$ | Capon minimum-variance spatial spectrum | §4.5 |
| $P_{\mathrm{MU}}(\theta)=\|\mathbf E_n^H\vec a\|_2^{-2}$ | MUSIC noise-subspace orthogonality pseudospectrum | §4.6 |
| $\vec{w}_{\mathrm{DSB}} = \vec{a}/M$ | Delay-and-Sum weights for unit-modulus steering ($\vec a^H\vec a=M$); general distortionless matched weights read $\vec a/(\vec a^H\vec a)$ | §5.2 |
| $\lvert B(\theta)\rvert=\lvert\sin(M\psi/2)/[M\sin(\psi/2)]\rvert$ | Normalized equal-weight ULA array factor with $\psi=2\pi d(\sin\theta-\sin\theta_0)/\lambda$ | §5.2 |
| $\vec w_{\mathrm{SD}}=\dfrac{\mathbf{\Gamma}^{-1}\vec a}{\vec a^H\mathbf{\Gamma}^{-1}\vec a}$ | Superdirective beamformer minimizing isotropic diffuse noise ($\mathbf\Gamma$) subject to distortionless target gain | §5.4 |
| $\vec w_{\mathrm{MVDR}}=\dfrac{\mathbf R_{nn}^{-1}\vec a}{\vec a^H\mathbf R_{nn}^{-1}\vec a}$ | Minimum Variance Distortionless Response (MVDR) weights | §5.3 |
| $\vec w_{\mathrm{LCMV}}=\mathbf R^{-1}\mathbf C(\mathbf C^H\mathbf R^{-1}\mathbf C)^{-1}\vec f$ | Linearly Constrained Minimum Variance (Eq. (5-11)): $\mathbf C^H\vec w=\vec f$ requires $f_k=g_k^*$ for desired response $g_k=\vec w^H\vec c_k$ | §5.5 |
| $\vec w_{\mathrm{SDW}}=(\mathbf R_{ss}+\mu\mathbf R_{nn})^{-1}\mathbf R_{ss}\vec e_r$ | Speech Distortion Weighted MWF (Eq. (5-13)): $\mu>0$ trades noise suppression against distortion at reference mic $r$ | [§5.5.1](05_beamforming.md#sec-5-5-1) |
| $y_{\mathrm{GSC}}=\vec w_q^H\vec x-\vec w_a^H\mathbf B^H\vec x$ | Generalized Sidelobe Canceller combining quiescent distortionless branch $\vec w_q^H\vec x$ and blocked adaptive branch ($\mathbf B^H\vec a=\vec 0$); matches LCMV at convergence | §5.6 |
| $\hat{\vec w}[n+1]=\hat{\vec w}[n]+\mu\dfrac{e[n]\vec x[n]}{\|\vec x[n]\|_2^2+\varepsilon_{\mathrm{nlms}}}$ | NLMS adaptive echo update (Eq. (6-3), $e[n]=d[n]-\hat{\vec w}^\top[n]\vec x[n]$); noiseless contraction needs $0<\mu<2$ with guard $\varepsilon_{\mathrm{nlms}}>0$ | §6.1 |
| $\mathrm{ERLE}=10\log_{10}(E_y/E_e)$ | Pure-echo attenuation in dB during far-end single-talk window $\mathcal W$ (Eq. (6-15)) | [§6.9](06_aec.md#sec-6-9) |
| WPE prediction model, Eq. (7-1) | Predicts late reverberation from frames beyond prediction delay $\Delta$; expanded below | §7.1 |
| $\mathcal L_{\mathrm{PIT}}=\min_{\pi\in\mathcal S_K}\sum_{c=1}^K \mathcal L(\hat s_c,s_{\pi(c)})$ | Permutation Invariant Training loss (Eq. (8-28)); mask beamformers accumulate $\mathbf R_{\mathrm{tar}}[k],\mathbf R_{\mathrm{int}}[k]$ with soft weights $\gamma[k,\ell]$ (Eq. (8-22)) | §8.1, §8.4 |
| $\hat{\vec s}_t^-=\mathbf F\hat{\vec s}_{t-1},\ \mathbf P_t^-=\mathbf F\mathbf P_{t-1}\mathbf F^\top+\mathbf Q$; $\mathbf K_t=\mathbf P_t^-\mathbf H^\top(\mathbf H\mathbf P_t^-\mathbf H^\top+\mathbf R_{\mathrm{obs}})^{-1}$; $\hat{\vec s}_t=\hat{\vec s}_t^-+\mathbf K_t\vec\nu_t,\ \mathbf P_t=(\mathbf I-\mathbf K_t\mathbf H)\mathbf P_t^-$ | Five Kalman filter equations (Eqs. (9-3)–(9-7)); wrap circular bearing innovations $\vec\nu_t$ and use Joseph form for finite-precision symmetry | §9.2 |
| PHD intensity recursion, Eq. (9-20) | Random Finite Set multi-target intensity prediction and Bayes update; expanded below (full derivations in [Advanced Separation & Tracking §3.3](../deep-dives_en/separation-tracking-advanced.md#sec-3-3)) | §9.3 |
| $\rho_{\mathrm{sro}}=\dfrac{f_d-f_s}{f_s},\ \Delta t(T)\approx\rho_{\mathrm{sro}} T$;<br>$L_{\mathrm{e2e}}=\max_p(L_{p,\mathrm{look}}+L_{p,\mathrm{buf}}$<br>$+L_{p,\mathrm{comp}}+L_{p,\mathrm{sched}}+L_{p,\mathrm{decode}})$ | Relative sampling rate offset (Eq. (10-5)) causing phase drift $2\pi f\rho_{\mathrm{sro}} T$; five-term critical-path latency (Eq. (10-2)) | §10.1, §10.2 |
| $\mathrm{SI\text{-}SDR}=10\log_{10}\dfrac{\|\alpha\vec s\|_2^2}{\|\vec e_\perp\|_2^2}$;<br>$e_{\mathrm{mix}}=\sum_j\omega_j e_j,\ S=\max_j e_j$;<br>$R=\max_{\vec\omega\in\mathcal W}\sum_j\omega_j e_j$ | Scale-invariant SDR (Eq. (8-25), $\alpha=\langle\hat{\vec s},\vec s\rangle/\|\vec s\|_2^2$); stratified mix $e_{\mathrm{mix}}$, bounded worst risk $R$, and minimax $S$ (Eqs. (11-9)–(11-10)) | §8.5, §10.5, §11.5 |
| $b_i=\vec{w}_i^H\hat{\mathbf{R}}\vec{w}_i$, $\vec{b}=\mathbf{P}\vec{q}+\vec{b}_n$ ($\vec{q}\ge\vec{0}$); CMF: $\min_{\vec q\ge 0}\|\hat{\mathbf R}-\mathbf A\operatorname{diag}(\vec q)\mathbf A^H\|_F^2$ | Acoustic imaging dirty map, uncorrelated PSF deconvolution (DAMAS / NNLS), and direct CMF objective (Eq. (12-17); power maps are not audio waveforms) | §12.3–§12.5, §12.7 |
| $Q=1$: $z_u=\vec f_u^H\vec x_u,\ \hat d_u=\vec f_u^H\vec x_u+\vec g_u^H\vec z_{-u}$; general $Q$: $\vec z_u=\mathbf F_u^H\vec x_u,\ \tilde{\vec x}_u=\mathbf T_u^H\vec x$ | DANSE local compression broadcast and fusion (Eqs. (13-7), (13-12)); matching centralized MWF requires synchronized clocks, lossless frames, and connected graphs | §13.5, §13.9 |
| $\psi=1-\dfrac{\|\bar{\vec I}_a\|_2}{c\bar E}$, $\psi\in[0,1]$ | DirAC sound-field diffuseness from mean active intensity $\bar{\vec I}_a$ and energy density $\bar E$; opposing coherent sources can trigger phantom $\psi\to 1$ | [§14.4](14_spatial-wearable-arrays.md#sec-14-4) |
| $\vec w_e^{(t+1)}=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}})$,<br>$\phi_q^{(t+1)}=\angle(\vec w_e^{(t+1)H}\vec a(\Omega_q))$;<br>$f_m=\dfrac{2m+1}{2\tau_{\mathrm{proc}}}$ ($m=0,1,\ldots$) | BSM-MagLS high-band alternating phase projection eliminating magnitude notches (Eq. (14-18); keep low-band ITD); hear-through same-polarity comb notches (Eq. (14-27)) | [§14.6](14_spatial-wearable-arrays.md#sec-14-6), [§14.10](14_spatial-wearable-arrays.md#sec-14-10) |
| $\mathcal L_{\mathrm{dual}}=-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})$ (active) or $10\log_{10}\!\bigl(1+\|\hat{\vec s}\|_2^2/E_{\mathrm{floor}}\bigr)$ (silent); $\mathrm{WNG}=\dfrac{8}{3}\sin^2(\phi_1/2)$ | Dual-state loss fixing $0/0$ SI-SDR singularity in silence (Eq. (15-6)); 3-mic distance-bubble WNG (Eq. (15-17), $\mathrm{WNG}\propto d^4$ for tiny apertures) | [§15.2](15_target-extraction-diarization.md#sec-15-2), [§15.3](15_target-extraction-diarization.md#sec-15-3) |
| $\mathrm{DER}=\dfrac{\sum_t(E_{\mathrm{miss}}+E_{\mathrm{FA}}+E_{\mathrm{conf}}^{(\pi^\star)})}{\sum_t N_{\mathrm{ref}}(t)}$; $m_{c,\ell}^{\mathrm{tar}}=\gamma_{c,\ell}\prod_{j\ne c}(1-\gamma_{j,\ell})$ | Diarization Error Rate (positive reference duration; can exceed $100\%$, Eqs. (15-23)–(15-24)) and exclusive-target GSS mask weight (Eq. (15-27)) | [§15.4](15_target-extraction-diarization.md#sec-15-4), [§15.5](15_target-extraction-diarization.md#sec-15-5) |

Two multi-term expressions from the table are expanded below for clear typography under Rules `N1–N10` (without assigning new appendix equation tags):

**WPE Prediction Model (Eq. (7-1))**: Under unified STFT indexing $[k,\ell]$ (frequency bin $k$, frame $\ell$), $K$ past frames beyond prediction delay $\Delta$ linearly predict late reverberation so residual $E[k,\ell]$ preserves direct speech and early reflections (multichannel form in [§7.3](07_wpe-dereverberation.md#sec-7-3)):

$$
X[k,\ell]=E[k,\ell]+\sum_{\tau=\Delta}^{\Delta+K-1}G^*[k,\tau]X[k,\ell-\tau].
$$

**PHD Prediction and Update (Eq. (9-20))**: Random Finite Set multi-target tracking propagates a non-negative first-order intensity density rather than enumerating track permutations. With survival intensity $s_t(\vec{\xi})=p_S(\vec{\xi})D_{t-1}(\vec{\xi})$, predicted prior $D_t^-(\vec{x})=D_{t\vert t-1}(\vec{x})$, and detected intensity $u_t(\vec{x})=p_D(\vec{x})D_t^-(\vec{x})$:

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

Here $D_{t-1}$ is the prior intensity, $p_S$ is survival probability, $f_t$ is the Markov transition density, and $\gamma_t$ is birth intensity. In the update, $Z_t$ is the measurement set, $p_D$ is detection probability, $g_t$ is single-target likelihood, and $\kappa_t$ is clutter intensity. Keep state-dependent $p_D(\vec\xi)$ inside the integral; integrating $D_t$ over a region yields the **expected target count**, not a single-target existence probability (§9.3).

**Single-cell mental-math check**: Collapse state space to one discrete cell with prior intensity $0.6$, survival $p_S=0.9$, self-transition $1$, and birth $\gamma_t=0.26$. Prediction yields $D_{t\vert t-1}=0.26+0.9\times 0.6=0.8$. Given one measurement $Z_t=\{z_1\}$ with $p_D=0.75$, $g_t(z_1\mid x)=0.5$, and clutter $\kappa_t(z_1)=0.1$, missed-detection mass is $(1-0.75)\times 0.8=0.2$, likelihood numerator is $0.75\times 0.5\times 0.8=0.3$, denominator $\eta_t(z_1)=0.1+0.3=0.4$, and update term is $0.3/0.4=0.75$. Summing gives posterior intensity $D_t=0.95$ expected targets—not a "$95\%$ chance that $z_1$ came from a true target."

<a name="sec-17-6"></a>

### 17.6 Conceptual Questions and Exercises

This section splits into two parts. **Part 1 (`17.6.1`–`17.6.6`)** offers 17 cross-chapter conceptual, derivation, and hands-on coding problems (Problems 1–17). **Part 2 (`17.6.7`–`17.6.8` and `E17-03`–`E17-13`)** provides 13 scripted quantitative verification exercises (`E17-01`–`E17-13`). Use the four-gate study table below to pick problems matching your current progress:

| Mathematical & Curriculum Gate | Recommended Problems | Core Skills Trained |
|---|---|---|
| **Gate 1A–1B (Physics & Geometry)** | Probs. 1–4; [E17-01](#e17-01), [E17-02](#e17-02), [E17-04](#e17-04), [E17-05](#e17-05) | Binaural intuition, Sabine reverb, aperture, peak normalization, fractional-delay droop, single-bin SRP |
| **Gate 2A–2B (DOA, BF & AEC)** | Probs. 5–10; [E17-03](#e17-03), [E17-06](#e17-06), [E17-08](#e17-08) | GCC/MUSIC resolution, MPDR mismatch loading, PBFDAF wrap-around, room windowing & group delay |
| **Gate 2C (WPE, BSS, Tracking & Systems)** | Probs. 11–16; [E17-10](#e17-10), [E17-11](#e17-11), [E17-12](#e17-12), [E17-13](#e17-13) | WPE prediction delay, PIT/CSS, particle filtering, latency budgets, room sim, DRR/$T_{60}$ limits, cascade triage |
| **Gate 3 (Frontiers & Public Audits)** | Prob. 17; [E17-07](#e17-07), [E17-09](#e17-09) (plus `E12`–`E15`) | Meeting system comparison, reproduction evidence tiers, TAC channel equivariance & zero-padding masks |

> **Scope and Reproducibility Note**: When modifying `scripts/` plotting functions for parameter sweeps (Probs. 4–6, 8, 11, 13), copy scripts to a scratch folder and write outputs to separate paths so repository figures remain untouched. To rerun Problem 16's image-source simulation, install `pyroomacoustics==0.10.0` in an isolated virtual environment. Chapter-level numbered exercises (`E01-01`, etc.) are indexed in the [Exercises and Audio Research Guide](../codes/chapters/ch00/research_en/05_exercises_and_audio.md).

Plotting entry points for the hands-on problems:

| Function Name | Figure Content | Problem |
|---|---|---|
| `fig_geometries` | Common array geometric topologies | Prob. 4 |
| `fig_gcc_phat` | GCC-PHAT cross-correlation delay estimation | Prob. 5 |
| `fig_doa_spectrum` | Bartlett, Capon, and MUSIC spatial spectra | Prob. 6 |
| `fig_wng_di` | Superdirective WNG–DI frequency trade-off | Prob. 8 |
| `fig_wpe` | WPE dereverberation before/after comparison | Prob. 11 |
| `fig_tracking` | Particle-filter dynamic azimuth tracking | Prob. 13 |

<a name="sec-17-6-1"></a>

#### 17.6.1 Fundamentals and Geometry: Problems 1–4 (Chapters 1–3)

**Chapter 1 (Problem Definition)**

**1.** Conceptual question: Why does "two ears plus free head rotation" usually resolve front-back ambiguity much more reliably than a stationary head?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-01">
<summary>Hint and Full Solution (Vol. 3 · Comp. 1)</summary>

- **Starting hint**: Compare the sign of the interaural time difference (ITD) shift for a front source versus a rear mirror source during a small head turn.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-01](../solutions_en/exercises/ch17.md#comp-01)
</details>

**Chapter 2 (Fundamentals)**

**2.** Hand calculation: Consider a 3-mic ULA with spacing $d=3\ \mathrm{cm}$ and a far-field narrowband source at $\theta_0=45^\circ$, $f=2\ \mathrm{kHz}$. Write the steering vector and check whether full-field aliasing-free operation holds. What changes if $f$ rises to $6\ \mathrm{kHz}$?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-02">
<summary>Hint and Full Solution (Vol. 3 · Comp. 2)</summary>

- **Starting hint**: Compare $d$ against $\lambda/2$ at both frequencies, then test whether $\sin\theta = \sin 45^\circ \pm \lambda/d$ lands inside visible space $[-1, 1]$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-02](../solutions_en/exercises/ch17.md#comp-02)
</details>

**3.** Use Sabine's formula to estimate $T_{60}$ and critical distance $d_c$ for your own room, and determine whether a talker $3\ \mathrm{m}$ away sits in the direct-dominated or reverberant-dominated zone.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-03">
<summary>Hint and Full Solution (Vol. 3 · Comp. 3)</summary>

- **Starting hint**: Measure room volume $V$ and total surface area $S$, pick an average absorption $\bar\alpha$ to compute $T_{60}$ and $d_c$, and compare $d_c$ against $3\ \mathrm{m}$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-03](../solutions_en/exercises/ch17.md#comp-03)
</details>

**Chapter 3 (Geometry)**

**4.** Inspect the code generating Figure 8(e) inside `fig_geometries` (6 perimeter mics plus 1 center mic, 7 total). Keeping the center mic and outer radius $r$ fixed, change the outer ring to 7 uniform mics (8 total). What new spatial information does the center mic add?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-04">
<summary>Hint and Full Solution (Vol. 3 · Comp. 4)</summary>

- **Starting hint**: Contrast 6+1 versus 7+1 layouts across new radial difference-coarray baselines, azimuth-invariant reference placement, and maximum outer aperture.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-04](../solutions_en/exercises/ch17.md#comp-04)
</details>

<a name="sec-17-6-2"></a>

#### 17.6.2 Localization and Beamforming: Problems 5–8 (Chapters 4–5)

**Chapter 4 (Localization)**

**5.** `fig_gcc_phat` (Fig. 12) currently plots only PHAT-weighted cross-correlation. On the exact same signal pair $(x_1, x_2)$, add unweighted cross-correlation over the same search window (compare Fig. 28 and §4.2). Sweep additive noise power upward while logging seed, source spectrum, noise variance, FFT length, interpolation factor, and delay error. Match interpolation factors across both curves rather than comparing integer-bin raw correlation against $16\times$-padded PHAT.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-05">
<summary>Hint and Full Solution (Vol. 3 · Comp. 5)</summary>

- **Starting hint**: Track how PHAT magnitude whitening sharpens high-SNR wideband peaks while boosting pure-noise phase in very low-SNR frequency bins.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-05](../solutions_en/exercises/ch17.md#comp-05)
</details>

**6.** In a personal copy of `fig_doa_spectrum()`, narrow the angular separation of two equal-power uncorrelated sources from $50^\circ$ ($-20^\circ$ and $+30^\circ$) down to $15^\circ$ and $8^\circ$. Observe Bartlett, Capon, and MUSIC peaks merging. Fix both source angles, midpoint steering angle, per-mic SNR ($20\ \mathrm{dB}$ default), snapshots ($400$), source count ($K=2$), and your dual-peak resolution criterion beforehand.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-06">
<summary>Hint and Full Solution (Vol. 3 · Comp. 6)</summary>

- **Starting hint**: Benchmark both separations against the 8-mic $\lambda/2$ ULA HPBW and Rayleigh scale (noting the $1/\cos\theta_0$ off-broadside widening) before comparing Capon and MUSIC.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-06](../solutions_en/exercises/ch17.md#comp-06)
</details>

**Chapter 5 (Beamforming)**

**7.** Hand calculation (steering mismatch and diagonal loading): Extending [Chapter 5 E05-08](05_beamforming.md#e05-08), take a two-mic array with true steering $\vec a_{\mathrm{true}}=[1,1]^\top$, target power $\phi_s=10$, white noise $\mathbf R_{nn}=\mathbf I_2$ ($+10\ \mathrm{dB}$ input SNR), and total covariance $\mathbf R_{xx}=10\vec a_{\mathrm{true}}\vec a_{\mathrm{true}}^H+\mathbf I_2=\begin{bmatrix}11&10\\10&11\end{bmatrix}$.

Due to calibration error, the beamformer assumes $\vec a_{\mathrm{est}}=[1,\mathrm{j}]^\top$ ($90^\circ$ mismatch) and applies loaded MPDR $\vec w_\varepsilon=\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}}/(\vec a_{\mathrm{est}}^H\mathbf R_\varepsilon^{-1}\vec a_{\mathrm{est}})$ with $\mathbf R_\varepsilon=\mathbf R_{xx}+\varepsilon\mathbf I_2$. Compute weights, true target power gain $\lvert\vec w_\varepsilon^H\vec a_{\mathrm{true}}\rvert^2$, $\|\vec w_\varepsilon\|_2^2$, and output SNR for $\varepsilon=0$ and $\varepsilon=10$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-07">
<summary>Hint and Full Solution (Vol. 3 · Comp. 7)</summary>

- **Starting hint**: Set $a = 11 + \varepsilon$, use the $2\times 2$ adjugate to express $\vec w_\varepsilon$ and $\mathrm{SNR}_{\mathrm{out}}$ in closed form as functions of $a$, and evaluate at $\varepsilon = 0$ and $\varepsilon = 10$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-07](../solutions_en/exercises/ch17.md#comp-07)
</details>

**8.** `fig_wng_di()` (Fig. 15) shows **loaded** WNG and DI for a 6-mic UCA without plotting unloaded curves or condition numbers. Keep the 6-mic circle and vary radius from $4\ \mathrm{cm}$ to $2\ \mathrm{cm}$ and $8\ \mathrm{cm}$. Compute $\kappa_2(\mathbf\Gamma)$ across frequency and overlay the unloaded superdirective solution wherever $\mathbf\Gamma$ is invertible (log singular bins explicitly without substituting pseudoinverses).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-08">
<summary>Hint and Full Solution (Vol. 3 · Comp. 8)</summary>

- **Starting hint**: Track how $\kappa_2(\mathbf\Gamma)$ and unloaded WNG behave as $\kappa d \ll 1$ drives $\mathbf\Gamma$ toward a rank-1 matrix of ones, weighed against earlier high-band aliasing at larger radii.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-08](../solutions_en/exercises/ch17.md#comp-08)
</details>

<a name="sec-17-6-3"></a>

#### 17.6.3 Enhancement, Separation, and Tracking: Problems 9–13 (Chapters 6–9)

**Chapter 6 (AEC)**

**9.** Hand calculation (2-partition OLSave PBFDAF: constrained vs. unconstrained circular gradient aliasing; pairs with §6.2.1–§6.2.2 and Fig. 34): Let block length $B=2$, $N_{\mathrm{FFT}}=2B=4$, partitions $P=2$ ($L=4$ taps), true path $h=[1,0,0,0]$, far-end reference $x=[1,1,0,0]$ ($b_0=[1,1]$, $b_1=[0,0]$, $b_{-1}=[0,0]$), and echo $d_0=[1,1]$, $d_1=[0,0]$.

Start from zero weights and apply unnormalized Eq. (6-7) updates $\Delta W_{p,m}=\mu E_m\odot X_{m-p}^*$ with $\mu=0.5$ and $E_m=\operatorname{FFT}_4([0,0,e_m])$. Compute time-domain weights, prediction $\hat y_1$, and error energy $\|e_1\|_2^2$ for blocks $m=0,1$ under **constrained PBFDAF** (zeroing trailing $B=2$ taps) versus **unconstrained PBFDAF**.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-09">
<summary>Hint and Full Solution (Vol. 3 · Comp. 9)</summary>

- **Starting hint**: Take the 4-point IFFT of the block $m=0$ gradient update to locate the aliased component in the trailing $B=2$ taps, then trace how keeping or zeroing it affects $\hat y_1$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-09](../solutions_en/exercises/ch17.md#comp-09)
</details>

**10.** Discussion: Why do most dynamic-tracking multi-mic front-ends place independent multichannel AEC before adaptive beamforming (AEC-first) rather than after (BF-first)? Are there valid exceptions?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-10">
<summary>Hint and Full Solution (Vol. 3 · Comp. 10)</summary>

- **Starting hint**: Write the effective echo path $h_{\mathrm{eff}}(t)=\vec w^H(t)\vec h(t)$ seen by a post-beamformer AEC and compare time-varying adaptive weights against fixed static beams.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-10](../solutions_en/exercises/ch17.md#comp-10)
</details>

**Chapter 7 (Dereverberation)**

**11.** Run a parameter sweep on `fig_wpe`: change the **nominal RIR exponential decay parameter** from $0.6\ \mathrm{s}$ to $0.3\ \mathrm{s}$ and $1.0\ \mathrm{s}$, and change `prediction_delay` from $6$ to $1$ (keeping `prediction_order=10`, `iters=3`). Because the script truncates RIRs at $0.8\ \mathrm{s}$ and crops outputs to $1.4\ \mathrm{s}$, the nominal $1.0\ \mathrm{s}$ tail is heavily truncated (not a re-measured $T_{60}$). Log tail setting, crop bounds, seed, input/output DRR, silence tail energy, and speech distortion strictly within this truncated model.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-11">
<summary>Hint and Full Solution (Vol. 3 · Comp. 11)</summary>

- **Starting hint**: Convert `prediction_delay` to milliseconds at the $8\ \mathrm{ms}$ hop (noting the `delay>=1` interface contract) and compare it against the direct-speech and early-reflection span.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-11](../solutions_en/exercises/ch17.md#comp-11)
</details>

**Chapter 8 (Speech Separation)**

**12.** Hand calculation and system design:

1. A two-output separator yields pairwise loss matrix $\begin{bmatrix}1.2&0.3\\0.4&1.5\end{bmatrix}$ against two clean targets. Find the PIT optimal assignment and minimum total loss.
2. Observe two dual-mic snapshots $\vec{x}_1=[1,1]^\top$, $\vec{x}_2=[1,-1]^\top$ with target masks $\gamma=[0.75,0.25]$. Compute normalized mask-weighted target and complementary spatial covariances.
3. Name at least three engineering mechanisms needed to deploy this short-clip separator on 30-minute continuous multi-talker meetings.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-12">
<summary>Hint and Full Solution (Vol. 3 · Comp. 12)</summary>

- **Starting hint**: Compare both $2!$ output-to-reference pairings, form weighted outer products with $\gamma$ and $1-\gamma$, and review §8.6 CSS mechanisms for long-meeting stitching.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-12](../solutions_en/exercises/ch17.md#comp-12)
</details>

**Chapter 9 (Tracking)**

**13.** Open `fig_tracking` and study particle filtering under heavy measurement noise:

- **Published baseline**: $N=200$ particles, $7^\circ$ observation std, Gaussian + uniform clutter likelihood (clutter weight $0.1$), missing frames 48–57, specular reflection at $0^\circ$–$120^\circ$, systematic resampling when $N_{\mathrm{eff}}<N/2$.
- **Swept variables**: Raise **both** synthetic observation noise std and `particle_filter_doa(..., observation_std=...)` from $7^\circ$ to $20^\circ$ across $N=200, 500, 1000$.
- **Controlled invariants**: Keep clutter weight, dropout frames, reflection bounds, and $N/2$ threshold fixed.
- **Metrics**: Full-track RMSE, pre-resampling `n_eff` min/median, resampling count, max/median `reflection_fraction`, frames with reflection $\ge 5\%$, and dropout-segment (frames 48–57) RMSE.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-13">
<summary>Hint and Full Solution (Vol. 3 · Comp. 13)</summary>

- **Starting hint**: Update both measurement-generator and filter standard deviations together to avoid variance mismatch, then test how scaling $N$ affects pre-resampling `n_eff` and dropout RMSE.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-13](../solutions_en/exercises/ch17.md#comp-13)
</details>

<a name="sec-17-6-4"></a>

#### 17.6.4 Engineering Budgets and Architecture Selection: Problems 14–15

**Chapter 10 (Engineering Practice)**

**14.** Conceptual design: A 6-mic smart speaker must respond within $<300\ \mathrm{ms}$ from end of wake word to chime output. Allocate millisecond budgets using §10.1's critical-path ledger and name the top three bottlenecks to trim first.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-14">
<summary>Hint and Full Solution (Vol. 3 · Comp. 14)</summary>

- **Starting hint**: Budget all five Eq. (10-2) critical-path terms (lookahead, buffering, worst-case compute, scheduling, and wake-word confirmation), and test spike frames in `ch10_engineering_baselines`.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-14](../solutions_en/exercises/ch17.md#comp-14)
</details>

**Chapter 11 (Selection Guide)**

**15.** Design brief: Draft a front-end architecture proposal for a 4-zone passenger vehicle with 4 distributed mics, loud low-frequency engine/tire noise at idle and highway speeds, and wake-word-free full-duplex conversation. Justify array layout, zone selection, beamforming, and multichannel AEC trade-offs.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#comp-15">
<summary>Hint and Full Solution (Vol. 3 · Comp. 15)</summary>

- **Starting hint**: Lock down constraints via [§11.1's six questions](11_selection-guide.md#sec-11-1) first, then justify cross-module SRO, low-band WNG, multichannel AEC digital reference taps, and always-on power budgets.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#comp-15](../solutions_en/exercises/ch17.md#comp-15)
</details>

Each Special Topic also ships its own deterministic numerical and synthetic-audio exercise suite: [Topic I](12_acoustic-imaging.md#sec-12-13) (`E12-01`–`E12-18`), [Topic II](13_distributed-enhancement.md#sec-13-16) (`E13-01`–`E13-21`), [Topic III](14_spatial-wearable-arrays.md#sec-14-11) (`E14-01`–`E14-16`), and [Topic IV](15_target-extraction-diarization.md#sec-15-9) (`E15-01`–`E15-15`), run via `codes.chapters.ch12`–`ch15`.

<a name="sec-17-6-5"></a>

#### 17.6.5 Room Simulation: Inputs, Measurements, and Results for Problem 16

16. **Deterministic room simulation: source distance, DRR, and localization error.** Use locked `pyroomacoustics==0.10.0` to synthesize RIRs for a rectangular room targeting $T_{60}=0.6\ \mathrm{s}$, then run the textbook's SRP-PHAT kernel to estimate single-source azimuth. Before running simulations, verify presets and archived files with two read-only commands:

    - `.venv/bin/python -m codes.chapters.appendix_b.examples.room_srp_exercise --check`: checks room geometry and Sabine parameters without requiring `pyroomacoustics`.
    - `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`: verifies integrity and format of all archived files under `codes/chapters/appendix_b/room_audio/`.

**Problem 16: Geometry Inputs and Image-Source Model**

The room measures $12\ \mathrm{m} \times 10\ \mathrm{m} \times 6\ \mathrm{m}$. Four omnidirectional mics sit centered at $(6,5,3)\ \mathrm{m}$ in the $z=3\ \mathrm{m}$ plane at offsets $(\pm 0.03,\pm 0.03)\ \mathrm{m}$ ($6\ \mathrm{cm}$ square). Sound speed is $c=343\ \mathrm{m/s}$, $f_s=16\ \mathrm{kHz}$, and azimuth runs clockwise from $+y$ toward $+x$.

All six sources sit at $z=3\ \mathrm{m}$: four fixed symmetric points at distances $1\ \mathrm{m}$ and $2.5\ \mathrm{m}$ for bearings $\pm 30^\circ$, plus two seeded points (seed `20260924`) drawn uniformly over $1$–$2.5\ \mathrm{m}$ and $-60^\circ$ to $+60^\circ$. Each position uses an independently seeded $1\ \mathrm{s}$ zero-mean white Gaussian dry signal with zero additive sensor noise. Because all six points share one uniform-absorption shoebox room, they are not six independent physical rooms.

Wall absorption follows `pyroomacoustics` 0.10.0's `inverse_sabine` formula. With volume $V=720\ \mathrm{m^3}$, surface area $S=504\ \mathrm{m^2}$, $c=343\ \mathrm{m/s}$, and target $T_{60}=0.6\ \mathrm{s}$, uniform energy absorption $\alpha$ is:

$$
\alpha=\frac{24\ln(10)V}{cST_{60}}
=\frac{24\ln(10)\cdot720}{343\cdot504\cdot0.6}
\approx0.38360.\tag{17-1}
$$

Maximum reflection order follows the image-sphere coverage rule. For each pair of walls $(a,b)$, the altitude to the diagonal hypotenuse $h=ab/\sqrt{a^2+b^2}$ sets the shortest perpendicular advance per mirror order. The $10\ \mathrm{m}$ and $6\ \mathrm{m}$ walls yield the minimum $60/\sqrt{136}\approx 5.145\ \mathrm{m}$. Keeping full precision inside the ceiling gives order $\lceil 343\cdot 0.6/(60/\sqrt{136})-1\rceil=40$.

Air absorption, ray tracing, and position jitter stay disabled. Note that Eq. (17-1)'s $\alpha$ and "$0.6\ \mathrm{s}$" are simulation inputs; actual decay must still be measured from the generated RIR waveforms (locked commit metadata in the [upstream source lock](../codes/chapters/ch00/SOURCES.lock.json)).

**Problem 16: Run Command and Three Physical Metric Definitions**

To rerun from scratch, install `pyroomacoustics==0.10.0` and `matplotlib` in an isolated venv and run `python -m codes.chapters.appendix_b.examples.room_srp_exercise --run --plot /tmp/room_srp_exercise.png`. `--run` prints per-source JSON metrics, and `--plot` charts 4-mic median DRR, $T_{20}$ reverberation time, and SRP-PHAT error.

Window cropping is decisive: after convolving the $1\ \mathrm{s}$ dry source with the full 4-mic RIR, the script feeds **only the leading $[0,16000)$ samples** into SRP-PHAT (see [E17-08](#e17-08) for full-WAV differences). STFT uses a 512-point periodic Hann window, 128-sample hop, `center=True`, and $300$–$2000\ \mathrm{Hz}$ band scanned over $-80^\circ$ to $+80^\circ$ in $1^\circ$ steps. The square's $0.0849\ \mathrm{m}$ diagonal sits below $\lambda/2=0.08575\ \mathrm{m}$ at $2\ \mathrm{kHz}$, preventing aliasing across the scan band.

To cancel fractional-delay and default $10\ \mathrm{Hz}$ zero-phase high-pass edge mismatch, the script runs two equal-length 40-order simulations: full response $h_{\mathrm{full}}[n]$ at absorption $\alpha$, and direct-only response $h_{\mathrm{direct}}[n]$ at absorption $1$. Subtracting isolates $h_{\mathrm{reverb}}[n]$, with energies $E_{\mathrm{direct}}=\sum_n h_{\mathrm{direct}}[n]^2$ and $E_{\mathrm{reverb}}=\sum_n h_{\mathrm{reverb}}[n]^2$:

$$\begin{aligned}
\mathrm{DRR}&=10\log_{10}\!\left(
\frac{E_{\mathrm{direct}}}{E_{\mathrm{reverb}}}\right).
\end{aligned}\tag{17-2}$$

Equal direct and reverberant energy yields $\mathrm{DRR}=0\ \mathrm{dB}$. Zero-padding a short 0-order RIR to subtract from $h_{\mathrm{full}}$ would introduce mismatched zero-phase high-pass ringing. When summarizing 4 mics, compute Eq. (17-2) per mic first and take the median rather than pooling energies before taking logarithms (see [E17-04](#e17-04)).

**$T_{20}$ extrapolation**: Compute each mic's Schroeder backward energy curve (normalized to $0\ \mathrm{dB}$ at $t=0$) and fit linear least squares over the $-5\ \mathrm{dB}$ to $-25\ \mathrm{dB}$ decay span. Slope $\beta<0\ (\mathrm{dB/s})$ extrapolates $60\ \mathrm{dB}$ decay time as $-60/\beta$ ("20" refers to the fit span; $-20/\beta$ is only the $20\ \mathrm{dB}$ drop time; see [E17-12](#e17-12)).

Checking "Fixed Near Left" ($1\ \mathrm{m}$, $-30^\circ$) mic 1: $E_{\mathrm{direct}}\approx 0.96774$, $E_{\mathrm{reverb}}\approx 0.24448$, giving $\mathrm{DRR}\approx 5.975\ \mathrm{dB}$ (4-mic median $5.755\ \mathrm{dB}$). Its $-5$ to $-25\ \mathrm{dB}$ slope $\beta\approx -109.682\ \mathrm{dB/s}$ extrapolates to $-60/(-109.682)\approx 0.547\ \mathrm{s}$.

**Problem 16: Six-Position Results and Figure Guide**

Archived baseline outputs were generated in the locked isolated environment (`pyroomacoustics==0.10.0`, order 40, fixed 2 threads to prevent float32 summation drift). The table lists 4-mic medians ($T_{20}$ and DRR) and SRP outputs $[-29,29,-32,32,-40,3]^\circ$:

| Source Position | Distance (m) | True Azimuth (°) | $T_{20}$ Reverb Time (s) | DRR (dB) | SRP Azimuth (°) | Abs. Error (°) |
|---|---:|---:|---:|---:|---:|---:|
| Fixed Near Left | 1.00 | −30.0 | 0.546 | +5.76 | −29 | 1.00 |
| Fixed Near Right | 1.00 | +30.0 | 0.546 | +5.76 | +29 | 1.00 |
| Fixed Far Left | 2.50 | −30.0 | 0.553 | −2.11 | −32 | 2.00 |
| Fixed Far Right | 2.50 | +30.0 | 0.553 | −2.11 | +32 | 2.00 |
| Seeded Pos. 1 | 1.10 | −41.2 | 0.555 | +4.87 | −40 | 1.24 |
| Seeded Pos. 2 | 1.97 | +2.4 | 0.563 | −0.003 | +3 | 0.60 |

![2x2 six-position shoebox room simulation results: top-down geometry, 4-mic median DRR, measured T20 vs. Sabine input, and leading-1s SRP-PHAT error](../figures_en/fig_room_results_en.png)

The $2\times 2$ summary figure above visualizes all six positions (original archived reproduction records and verified WAV assets remain under `codes/chapters/appendix_b/room_audio/`):

- **Top-left (a) Top-down geometry (1:1 zoomed view)**: Shows the $12\times 10\ \mathrm{m}$ room ($z=3.0\ \mathrm{m}$), central 4-mic square, $1.0\ \mathrm{m}$ and $2.5\ \mathrm{m}$ range arcs, and Sources 1–6.
- **Top-right (b) DRR with 4-mic range whiskers**: Highlights Source 6 ($1.97\ \mathrm{m}$) sitting right on critical distance at $\mathrm{DRR}\approx -0.003\ \mathrm{dB}$.
- **Bottom-left (c) Measured $T_{20}$ vs. $0.6\ \mathrm{s}$ Sabine input**: All six measured medians ($0.546$–$0.563\ \mathrm{s}$) fall below the dashed $0.6\ \mathrm{s}$ input line.
- **Bottom-right (d) Leading-1 s SRP-PHAT error ($1^\circ$ grid)**: Notes that Source 6 achieves only $0.60^\circ$ error despite $1.97\ \mathrm{m}$ distance thanks to near-broadside geometry and low grid rounding bias.

**Problem 16: Order Convergence, Audio Assets, and Scope Limits**

Comparing order 32 against order 40 on "Fixed Near Left" shows median $T_{20}$ and DRR shifts far smaller than $0.02\ \mathrm{s}$ and $0.5\ \mathrm{dB}$ (pass `--max-order 48` to check higher orders). Eighteen PCM16 WAVs (dry source, 4-mic full room, and 4-mic direct per position) live in `codes/chapters/appendix_b/room_audio/` with shared export gain and SHA-256 digests in the [room audio inventory](../codes/chapters/appendix_b/room_audio/MANIFEST.json) (auditioning index in [Research Guide §20.1](../codes/chapters/ch00/research_en/05_exercises_and_audio.md#201-six-position-image-source-room-simulation-and-srp-phat-dedicated-manifest-18-wavs-e17-03e17-08-capstone-16); lower volume before playing white noise).

Do not over-generalize the table: moving from $1\ \mathrm{m}$ to $2.5\ \mathrm{m}$ at $\pm 30^\circ$ lowers DRR and increases error from $1^\circ$ to $2^\circ$, yet simultaneously alters wall reflection paths and random noise draws while omitting channel mismatch, ambient noise, and elevation.

<a name="sec-17-6-6"></a>

#### 17.6.6 Open-Source System Audit: Problem 17

17. **(Research extension)** Read one CHiME-8 distant multi-talker ASR system description (see the challenge links in [Living Ecosystem Yearbook §1.1](../ecosystem/frontiers_EN.md#sec-1-1)), diagram its deployed data flow, and compare it module by module against Chapter 10 Figure 22 (and Chapter 8 Figure 37 for separation). Verify whether DOA, diarization, GSS/beamforming, post-filtering, and pretrained ASR appear and in what order, and identify whether cross-array generalization comes from multi-geometry training data or analytic spatial clustering.

Part 2 below presents 13 scripted verification exercises (`E17-01`–`E17-13`). Run `E17-03`–`E17-13` via `.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments`.

<a name="sec-17-6-7"></a>

#### 17.6.7 Supplementary Calculation: Peak Normalization in Listening Tests

<a id="e17-01"></a>

**E17-01: Which Physical Quantity Does Per-File Peak Normalization Erase?** Pairing with [Chapter 1 E01-02](01_problem-definition.md#e01-02) (common gain preserves SNR), take $a=[0,0.4,-0.4,0]$ and $b=[0,0.2,-0.2,0]$. Compute their relative level difference, then compare exporting both with common gain $2$ versus per-file peak normalization.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-01">
<summary>Hint and Full Solution (Vol. 3 · E17-01)</summary>

- **Starting hint**: Compute amplitude ratios in dB after common fixed scaling versus per-file peak normalization.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-01](../solutions_en/exercises/ch17.md#e17-01)
</details>

![Figure 30: Synthetic audio counterexamples for correlated noise, inverted polarity, and ill-conditioned matrix inversion](../figures_en/fig30_audio_counterexamples.png)

Figure 30 summarizes 13 synthetic $16\ \mathrm{kHz}$ PCM16 audio counterexamples (shared per-group export gain, seed `20260923`, $2\ \mathrm{s}$ duration; details in [Exercises and Audio Research Guide](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) §§6.1, 8.1, 19.1) from top to bottom:

- **Panel (a) Noise correlation blocks averaging gain**: Aligned target channels carry noise std $0.07$. Independent noise drops RMS as expected under averaging, whereas identical duplicated noise shows zero reduction.
- **Panel (b) Inverted mic polarity cancels speech**: Gains $+1$ and $-0.9$ ($500$–$510\ \mathrm{ms}$ zoom). Averaging without fixing inversion collapses target amplitude to $0.05\times$; flipping polarity restores $0.95\times$.
- **Panel (c) Ill-conditioned inversion amplifies self-noise**: Comparing condition numbers $3$ vs. $199$ under $0.003$ sensor noise RMS shows massive noise amplification after direct inversion (single-seed values; do not rank across distinct panel setups).

<a name="sec-17-6-8"></a>

#### 17.6.8 Fractional Delay: Why Amplitude Changes Even When Delay Is Exact

<a id="e17-02"></a>

**E17-02: Can Two Cascaded Half-Sample Linear Interpolations Replace One Whole-Sample Pure Delay?** Complementing [Chapter 2 E02-20](02_basics-signal-model.md#e02-20), sum equal-amplitude ($0.18$) $500\ \mathrm{Hz}$ and $6000\ \mathrm{Hz}$ cosines at $f_s=16\ \mathrm{kHz}$. Apply two-point linear interpolation once ($\alpha=0.5$) and twice in cascade, compute output magnitude ratios and dB attenuation at both frequencies, and test equivalence against a pure 1-sample delay.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-02">
<summary>Hint and Full Solution (Vol. 3 · E17-02)</summary>

- **Starting hint**: Write $H_\alpha(e^{\mathrm{j}\Omega_{\mathrm{d}}})$, square its half-sample response, and compare against $e^{-\mathrm{j}\Omega_{\mathrm{d}}}$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-02](../solutions_en/exercises/ch17.md#e17-02)
</details>

<a id="e17-03"></a>

#### E17-03: Across the Six Positions, Does Greater Distance Always Mean Larger DOA Error?

Read the archived six-row summary from Problem 16 without rerunning `pyroomacoustics`. Compare $1\ \mathrm{m}$ versus $2.5\ \mathrm{m}$ at fixed $\pm 30^\circ$, then include both seeded positions to test whether localization error increases monotonically with source distance.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-03">
<summary>Hint and Full Solution (Vol. 3 · E17-03)</summary>

- **Starting hint**: Compare Seeded Position 2 ($1.97\ \mathrm{m}$, near broadside) against Fixed Near Left/Right ($1.00\ \mathrm{m}$, $\pm 30^\circ$).
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-03](../solutions_en/exercises/ch17.md#e17-03)
</details>

<a id="e17-04"></a>

#### E17-04: Can Pooled 4-Mic Energy Replace the Median of Per-Mic DRRs?

Given four per-mic direct/reverberant energy pairs $(E_{\mathrm d},E_{\mathrm r}) = (1,1),(4,1),(1,4),(4,1)$, compare the median of per-mic DRRs against the DRR of pooled energies. Then use $h_{\mathrm d}=[1,0]$, $h_{\mathrm r}=[0,1/2]$, and input $x=[1,1]$ to show why total output energy does not equal direct plus reverberant output energy.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-04">
<summary>Hint and Full Solution (Vol. 3 · E17-04)</summary>

- **Starting hint**: Check per-mic ratios $\{1, 4, 1/4, 4\}$ versus total ratio $10/7$, and compute the cross-term $2\langle x*h_{\mathrm d},\,x*h_{\mathrm r}\rangle$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-04](../solutions_en/exercises/ch17.md#e17-04)
</details>

<a id="e17-05"></a>

#### E17-05: How One Microphone Pair and One Frequency Bin Score an SRP Candidate Direction

Using §4.2 conventions $X_1(f)X_2^*(f)$ and $\tau_{12}=t_1-t_2$, place two omnidirectional mics $d=0.04\ \mathrm{m}$ apart along $x$ ($c=343\ \mathrm{m/s}$, $f=1000\ \mathrm{Hz}$) with a far-field wave from $\theta_{\mathrm{true}}=+30^\circ$. Compute true $\tau_{12}$, normalized PHAT cross-spectrum phase, and single-bin real SRP scores at $-30^\circ, 0^\circ, +30^\circ$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-05">
<summary>Hint and Full Solution (Vol. 3 · E17-05)</summary>

- **Starting hint**: Evaluate $\cos\bigl(2\pi f(\tau_{\mathrm{cand}}-\tau_{12})\bigr)$ after verifying the sign of $\tau_{12}=t_1-t_2$ for $+30^\circ$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-05](../solutions_en/exercises/ch17.md#e17-05)
</details>

<a id="e17-06"></a>

#### E17-06: What Shared Export Gain and Peak Correlation Lag Reveal in the Room WAVs

Inspect the three $16\ \mathrm{kHz}$ PCM16 files for "Fixed Near Left" in the [room audio inventory](../codes/chapters/appendix_b/room_audio/MANIFEST.json) (16000-frame dry mono source, 38497-frame 4-ch full room, and 4-ch direct). Explain: (1) Why do peak values still differ despite sharing one export gain? (2) Can source-to-mic correlation peak lag be multiplied directly by $c$ to measure physical distance?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-06">
<summary>Hint and Full Solution (Vol. 3 · E17-06)</summary>

- **Starting hint**: Account for $1/r$ geometric spreading plus RIR gain and the fractional-delay FIR group delay inside `pyroomacoustics`.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-06](../solutions_en/exercises/ch17.md#e17-06)
</details>

<a id="e17-07"></a>

#### E17-07: Does Seeing Public Source Code Mean Reproducing a Paper?

Given three evidence bundles A, B, and C of increasing depth (code read only, local smoke run, full benchmark match), define the strongest scientifically valid claim each tier supports and explain why earlier stages cannot be skipped.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-07">
<summary>Hint and Full Solution (Vol. 3 · E17-07)</summary>

- **Starting hint**: Separate source inspection, local build verification, and matched-corpus quantitative reproduction strictly by observed evidence.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-07](../solutions_en/exercises/ch17.md#e17-07)
</details>

<a id="e17-08"></a>

#### E17-08: Why Scoring the Leading 1 Second vs. the Full Room WAV Yields Different SRP Bearings

On all six archived 4-ch `*_full.wav` files from Problem 16, run identical SRP-PHAT (512-point periodic Hann, hop 128, `center=True`, $300$–$2000\ \mathrm{Hz}$) on the leading $16000$ samples ($1\ \mathrm{s}$) versus the full WAV length. Explain why peak bearings shift systematically across five positions.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-08">
<summary>Hint and Full Solution (Vol. 3 · E17-08)</summary>

- **Starting hint**: Notice that frames beyond $1\ \mathrm{s}$ contain pure late reverberation tails with zero active direct speech.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-08](../solutions_en/exercises/ch17.md#e17-08)
</details>

<a id="e17-09"></a>

#### E17-09: Why TAC's Pooled Mean Is Permutation-Invariant While Per-Channel Outputs Are Only Equivariant

Consider scalar per-channel features $x_m\ (m=1,\ldots,M)$ processed by Transform-Average-Concatenate (TAC, [original paper §2.1](https://arxiv.org/html/1910.14104v3)) via shared maps $P$, $R$, and $S$ plus residual $x_m$:

$$
 u_m=P(x_m),\quad \bar u=\frac1M\sum_{m=1}^M u_m,\quad
 o_m=x_m+S\bigl([u_m,R(\bar u)]\bigr).\tag{17-3}
$$

Set linear maps $P(x)=2x$, $R(z)=z$, and $S([u,v])=u+v$. Starting from $x=[1,3]$, compute $\bar u$ and $o$ for four cases: original order, swapped channels, duplicating channel 1 to 3 channels, and duplicating both channels equally to 4 channels. Explain the zero-padding mask trap in variable-channel batches.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-09">
<summary>Hint and Full Solution (Vol. 3 · E17-09)</summary>

- **Starting hint**: Track how unweighted arithmetic mean $\bar u$ responds to channel permutation versus unbalanced duplication or unmasked zero padding.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-09](../solutions_en/exercises/ch17.md#e17-09)
</details>

<a id="e17-10"></a>

#### E17-10: Common Scaling Leaves DRR Invariant—Why Does Naive Squaring Fail?

Mathematically, multiplying both $h_{\mathrm d}[n]$ and $h_{\mathrm r}[n]$ by any $c\ne 0$ leaves Eq. (17-2) invariant. Derive a log-scale-normalized DRR formula that prevents float64 overflow/underflow, and test dynamic-range scaling and floating-point absorption on $h_{\mathrm d}=[1,0]$, $h_{\mathrm r}=[0,1/2]$, and a $2\ \mathrm{s}$ exponential decay.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-10">
<summary>Hint and Full Solution (Vol. 3 · E17-10)</summary>

- **Starting hint**: Divide each vector by its max absolute value before squaring, then carry the scale factor cleanly outside the logarithm.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-10](../solutions_en/exercises/ch17.md#e17-10)
</details>

<a id="e17-11"></a>

#### E17-11: Do Two Equal-DRR Short RIRs Share the Same Frequency Response and Actual PCM Output?

Take two length-3 causal RIRs sharing $h_{\mathrm d}=[1,0,0]$, with same-sign reflections $h_{\mathrm r}^{(A)}=[0,\tfrac12,\tfrac12]$ and opposite-sign reflections $h_{\mathrm r}^{(B)}=[0,\tfrac12,-\tfrac12]$, forming $h^{(i)}=h_{\mathrm d}+h_{\mathrm r}^{(i)}$.

(1) Compute both DRRs and compare their DC ($\Omega_{\mathrm d}=0$) and Nyquist ($\Omega_{\mathrm d}=\pi$) frequency responses. (2) Convolve both with a $16\ \mathrm{kHz}$, $32000$-sample ($2\ \mathrm{s}$, $20\ \mathrm{ms}$ tapers) equal-amplitude ($0.1$) $2000+4000\ \mathrm{Hz}$ dual-tone dry signal, and compare analytic vs. 16-bit PCM reflection errors over steady window $[1600,30400)$.

Companion listening (bundled synthetic PCM; listen in this order):

- [Common two-tone source reference](../codes/chapters/appendix_b/response_audio/response_source.wav)
- [Channel A reflection-only component](../codes/chapters/appendix_b/response_audio/response_reflection_a.wav)
- [Channel B reflection-only component](../codes/chapters/appendix_b/response_audio/response_reflection_b.wav)
- [Channel A full output](../codes/chapters/appendix_b/response_audio/response_full_a.wav)
- [Channel B full output](../codes/chapters/appendix_b/response_audio/response_full_b.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/appendix_b/response_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-11">
<summary>Hint and Full Solution (Vol. 3 · E17-11)</summary>

- **Starting hint**: Evaluate $|H_{\mathrm r}(e^{\mathrm{j}\Omega_{\mathrm d}})|$ at $2000\ \mathrm{Hz}$ ($\pi/4$) and $4000\ \mathrm{Hz}$ ($\pi/2$) to see how reflection polarity shapes spectral interference.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-11](../solutions_en/exercises/ch17.md#e17-11)
</details>

<a id="e17-12"></a>

#### E17-12: Why Do T20 Slope Extrapolation, Timestamp Conditioning, and Truncated Tail Length Alter T60?

(1) **Slope definition and timestamp conditioning**: A noiseless Schroeder curve crosses $[-5,-15,-25]\ \mathrm{dB}$ at $t=[0.05,0.15,0.25]\ \mathrm{s}$. Find the $20\ \mathrm{dB}$ drop duration and extrapolated $T_{20}$ time. If timestamps carry a massive offset $t=[10^{16},10^{16}+2,10^{16}+4]\ \mathrm{s}$, show how dimensionless centering prevents ill-conditioned normal equations.

(2) **Finite-tail truncation bias**: Extending [Chapter 10 E10-22](10_engineering-practice.md#e10-22), take a noiseless single-exponential RIR with nominal $T_\infty=0.6\ \mathrm{s}$ at $16\ \mathrm{kHz}$ truncated to $N=3200$ ($0.2\ \mathrm{s}$), $9600$ ($0.6\ \mathrm{s}$), and $32000$ ($2.0\ \mathrm{s}$) samples. Derive how truncation underestimates $T_{60}$ and contrast with additive noise-floor overestimation.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-12">
<summary>Hint and Full Solution (Vol. 3 · E17-12)</summary>

- **Starting hint**: Compute the exact truncated backward integral $\int_t^T e^{-2\gamma\tau}\mathrm{d}\tau$ to see the sharp downward bend near $t=T$.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-12](../solutions_en/exercises/ch17.md#e17-12)
</details>

<a id="e17-13"></a>

#### E17-13: Full-Chain Cascaded Fault Attribution and Upstream-First Triage Accounting

A hands-free chain cascades "clock sync $\to$ linear AEC $\to$ MIMO-WPE $\to$ MVDR beamformer $\to$ diarization/separation." Reference-mic target speech has power $P_{\mathrm{tar}} = 1.0$ with three uncorrelated interferences: far-end echo $P_{\mathrm{echo}}^{(0)} = 10.0$ ($\mathrm{SER}=-10.00\ \mathrm{dB}$), late reverb $P_{\mathrm{rev}}^{(0)} = 0.50$ ($\mathrm{DRR}=+3.01\ \mathrm{dB}$), and self-noise $P_v^{(0)} = 0.01$ ($\mathrm{SNR}=+20.00\ \mathrm{dB}$). At stage $s$:

$$\begin{aligned}
P_{\mathrm{dist}}^{(s)}
&=P_{\mathrm{echo}}^{(s)}+P_{\mathrm{rev}}^{(s)}
+P_{v}^{(s)},\\
\mathrm{SINR}_{\mathrm{dB}}^{(s)}
&=10\log_{10}\!\left(
\frac{P_{\mathrm{tar}}}{P_{\mathrm{dist}}^{(s)}}\right).
\end{aligned}\tag{17-4}$$

(1) Compare stage-by-stage $\mathrm{SINR}_{\mathrm{dB}}$ for "diverged AEC ($\mathrm{ERLE}=0\ \mathrm{dB}$, speaker near target angle) while tuning WPE (reverb factor $0.20$) and 2-mic MVDR (reverb/noise factor $0.50$)" versus "fixing AEC first ($\mathrm{ERLE}=20\ \mathrm{dB}$), then MIMO-WPE ($0.20$) and 4-mic MVDR (all-interference factor $0.25$)." (2) Given telemetry `sro_ppm = 80`, `overlap_speech_ratio = 0.24`, and `der_percent = 32`, pick the first triage target using the six-stage rules.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch17.md#e17-13">
<summary>Hint and Full Solution (Vol. 3 · E17-13)</summary>

- **Starting hint**: Track each interference component through both paths in Eq. (17-4), then apply Figure 178's Stage 2 SRO priority rule.
- **Full derivation and check**: See [solutions_en/exercises/ch17.md#e17-13](../solutions_en/exercises/ch17.md#e17-13)
</details>

<a name="sec-17-7"></a>

### 17.7 Reproducibility Notes

Configure the Python virtual environment per [Quickstart](00a_quickstart.md), then run these verification commands from the repository root (substitute `.\.venv\Scripts\python.exe` on Windows PowerShell):

| Task Group | Representative Entry Points | Scope & Related Indexes |
|---|---|---|
| **1. Core Math & Baselines** | `.venv/bin/python -m codes.chapters.ch00.chapter00_exercises`<br>`.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch02_05_baselines`<br>`.venv/bin/python -m codes.chapters.ch00.cross_chapter.ch06_09_baselines` | Verifies Ch. 0 math foundations plus Ch. 2–9 DOA, beamforming, AEC, WPE, separation, and tracking |
| **2. Engineering & Appendix B** | `.venv/bin/python -m codes.chapters.ch10.examples.ch10_engineering_baselines`<br>`.venv/bin/python -m codes.chapters.appendix_b.appendix_b_experiments` | Verifies Ch. 10 state machines and Appendix B `E17-03`–`E17-13`; all chapters indexed in [Code README](../codes/chapters/README_EN.md) |
| **3. Room Assets & Unit Tests** | `.venv/bin/python -m codes.chapters.appendix_b.examples.check_room_assets`<br>`.venv/bin/python -m unittest discover -s tests` | Read-only check of Prob. 16 room assets plus full unit suite; optional checks in [Scripts Guide](../scripts/README_EN.md#optional-verification) |

Key cross-chapter modules divide responsibilities cleanly:

- **Chapter 10 engineering baselines (`ch10_engineering_baselines`)**: Tests linear SRO resampling, hysteresis/hangover VAD, peak-protected AGC, fixed ring buffers, non-preemptive frame queuing, and `Q1.15` saturation. Use pure NumPy code to verify state logic, then substitute polyphase anti-aliasing resamplers and on-target benchmarks for shipping products.
- **Appendix B experiments (`appendix_b_experiments`)**: Reproduces intermediate numbers and read-only audio checks for `E17-03`–`E17-13` without rerunning Problem 16's `pyroomacoustics` simulation.
- **State-clock and boundary exercises**: The [state-clock exercises module](../codes/chapters/ch00/cross_chapter/tracking_time_exercises.py) verifies `E09-07`–`E09-08`, `E10-15`, and `E11-08`; the [boundary exercises module](../codes/chapters/ch00/cross_chapter/engineering_boundary_exercises.py) checks `E10-16`–`E10-17` real-time deadlines and `E11-09` paired sign testing.

For real hardware or public challenge reproduction, consult the [Industrial Deployment Research Guide](../codes/chapters/ch00/research_en/03_industrial_deployment.md) and distinguish "source fetched," "built locally," and "measured on target." Lock preprocessing and text-normalization versions for multi-talker ASR—for instance, the official [CHiME-8 `chime-utils` scorer](https://github.com/chimechallenge/chime-utils) defines SegLST format and cpWER/tcpWER rules (locked commit in the [upstream source lock](../codes/chapters/ch00/SOURCES.lock.json)).

Figure regeneration, audio manifest checks, bilingual site/PDF builds, and portable CI workflows live in [Scripts Guide](../scripts/README_EN.md) and the [Source Reproduction Guide](../codes/chapters/ch00/research_en/04_source_reproduction.md). Core instructional code depends solely on `numpy`, plotting depends on `numpy` and `matplotlib` with fixed seeds, and full coverage matrices live in [Code README](../codes/chapters/README_EN.md), [Exercise Coverage Index](../codes/chapters/ch00/COVERAGE_EN.md), and the [upstream source lock](../codes/chapters/ch00/SOURCES.lock.json).

**Book-Wide 16-Group, 66-Track Zero-Oracle Real Audio Clinic Index and Practice Loop**

Alongside scripted tests, the textbook ships a **16-group, 66-track 16 kHz / 16-bit PCM zero-Oracle real audio clinic** (zero synthetic pseudo-speech, shared per-group export gains). Every audio file and spectrogram's SHA-256 digest, blind algorithm parameters, and upstream credits are recorded in the [Real Audio Clinic Inventory](../assets/real_audio_clinic_v3/MANIFEST.json) and [Real Audio Attribution and License Notice](../assets/real_audio_clinic_v3/NOTICE.txt):

| Group | Chapters | Tracks | Upstream Real Corpora & Licenses | Key Blind Measurement Takeaways |
|---|---|---:|---|---|
| **G01** | 00a, 01 | 3 | LOCATA DICIT 4-mic (ODC-By 1.0) | Unaligned sum rolls off 2–6 kHz by −3.69 dB; blind GCC-PHAT + 31-tap sinc recovers to −1.20 dB |
| **G02** | 01 | 4 | LibriSpeech x SADIE II KU100 HRIR (CC BY 4.0 / Apache-2.0) | Isolates measured 0.505 ms ITD and 4.43 dB ILD across synergy and cue-conflict renders |
| **G03** | 02, 03 | 4 | LOCATA adjacent 2-mic (48 kHz native, ODC-By 1.0) | Polarity flip cuts direct speech by −8.41 dB; linear half-sample drops 4–7.5 kHz −6.53 dB vs. −0.02 dB sinc |
| **G04-DOA** | 04 | 4 | LOCATA / STARSS23 FOA / RealMAN (T1) | Blind SRP-PHAT and FBSS-MUSIC bearings on real 1/2-source rooms plus STARSS23 3D FOA cues |
| **G04-BF** | 05 | 5 | RealMAN + SpatialNet Official Demo (CC BY 4.0 / Demo) | Single mic SRMR 13.42 dB -> blind MCRA-MVDR 14.05 dB; SpatialNet demo climbs from 14.49 to 16.39 dB |
| **G05** | 06 | 5 | Microsoft AEC-Challenge + NKF / Align-ULCNet Demo (MIT / Demo) | 160 ms blind PBFDAF without DTD diverges at 4.88 dB ERLE; blind DTD + RES lifts ERLE to 14.44 dB |
| **G06** | 07 | 5 | LibriSpeech x SLR28 REVERB RIR + StoRM/SGMSE+ Demo (T1) | Dual-reference proof: $\Delta=3$ blind WPE keeps 18.87 dB SRMR while $\Delta=1$ damages vowels to 17.48 dB |
| **G07** | 08 | 5 | LOCATA Task 2 overlap + ArrayDPS Official Demo (T1) | Blind AuxIVA-IP lowers output cross-correlation to 0.077; ArrayDPS diffusion improves clarity further |
| **G08** | 09 | 5 | LOCATA Tasks 3/4/5 walking & robot motion (ODC-By 1.0) | Constant-velocity Kalman tracking trims step jitter from 5.2°/4.22°/6.09° down to 2.0°/1.79°/1.77° |
| **G09** | 10, 11 | 4 | URGENT 2025 Demo + RealMAN + DEMAND (T1) | URGENT lifts SRMR 13.91 -> 18.88 dB; blind MSC (0.0 vs. ~0.19) isolates dead Ch0 and heals 3-mic MVDR |
| **G10** | 13 | 3 | LibriWASN 3 async real smartphones (CC BY 4.0) | Blind DWACD tracks −285.67 and +124.94 ppm SRO so blind GEVD-DANSE avoids comb-filter collapse |
| **G11** | 14 | 5 | Vibravox air+bone + EBEN Official Demo (CC BY 4.0 / MIT) | Real bone mic drops −2.97 dB over 2–6 kHz; EBEN BWE restores +23.77 dB; contrasts 4 ms vs. 32 ms WOLA |
| **G12** | 15 | 5 | FlowSep / AudioSep Official Demo + LOCATA blind pair (T1) | Text-queried extraction raises mixture SRMR from 1.59 to 4.36 dB alongside blind speaker contrast |
| **G13** | 12 | 3 | Pyramic 48-mic MEMS real capture (CC BY 4.0) | Diagonal-removed 16-mic focus adds +11.22 dB over 1–6.5 kHz, auditioned via 2800 Hz Hilbert-SSB |
| **G14** | 09, 10, 11 | 3 | DREGON 8-mic quadcopter hover (Academic open) | Static noise covariance leaks under rotor drift (−0.05 dB); blind time-varying MVDR reaches −0.95 dB |
| **G15** | 06, 10, 11, 15 | 3 | Microsoft AEC-Challenge real double-talk (MIT) | Compares raw self-triggering, blind AEC + OA gate (0.563 active ratio), and over-aggressive clipping (0.374) |

Together with two companion interactive suites, these 16 real-audio clinic groups complete the textbook's hands-on workflow:

1. **7 Offline Real-Audio Interactive Labs** ([Lab Overview and Launch Guide](../assets/readme/lab/README_EN.md)): `array-lab`, `doa-lab`, `aec-lab`, `wpe-lab`, `separation-lab`, `tracking-lab`, and `pipeline-lab`, bundling 23 real-recording presets and 27 deduplicated 16 kHz PCM WAV files with interactive failure toggles.
2. **18 Self-Contained Pure-NumPy Micro-Toys** ([Micro-Toys Index and Run Guide](../micro_toys/README_EN.md)): `toy01` through `toy18` covering two-mic alignment, spatial aliasing, MVDR self-cancellation, PBFDAF wrap-around, WPE prediction delay, circular tracking, CLEAN-SC imaging, distributed DANSE+SRO, differentiable WNG-MVDR, uPIT/Graph-PIT, causal streaming caches, and flow-matching ODEs with `--break` and `--verify` switches.

Follow the closed practice loop—lock benchmarks in Chapter 17's dataset encyclopedia, audition failure signatures in the 16-group clinic, sweep parameters across the 7 browser labs, and trigger break switches across the 18 NumPy micro-toys—to connect mathematical theory directly to real-device deployment.

---

> 📄 Page Info: 3 Figures (Figure 30, Figure 178, and the English Room-Simulation Results Figure) | [Back to Overview](00_overview.md)
