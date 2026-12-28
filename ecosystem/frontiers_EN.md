🌐 [简体中文](frontiers.md) ｜ **English**

> **Layer 4 Living Ecosystem Yearbook (Excluded from Print Volumes)** | [Ecosystem Index](README_EN.md) | [Layer 2 Advanced Deep Dives](../deep-dives_en/README.md)
>
> **Verification Date: 2026-12-27** | **Update Cadence: Quarterly Rolling Updates (End of Q1/Q2/Q3/Q4; decoupled from printed volumes)**

---

# Microphone Array Living Ecosystem Yearbook: Frontiers, Hardware BOM, Standards, and Open-Source Governance

This yearbook forms **Layer 4 (fast-moving ecosystem, 3–18 month half-life)** of the tutorial and is **excluded from printed volumes**.

It tracks four rapidly changing domains: 2024–2027 research frontiers and challenge schedules (CHiME and DCASE), reference hardware part numbers and USD BOM budgets, 2026 ITU-T and industry certification editions, and governance for core open-source libraries plus the 129 upstream Git repositories and 2 archived sources tracked by this project.

---

## 1. 2024–2027 Research Frontiers and Challenge Schedules

### 1.1 International Challenge Calendar (CHiME-8 / 9 / 10 and DCASE 2023–2026)

| Challenge & Edition | Tasks and Hardware Setup | Scoring Protocol | Status (Verified 2026-12-27) |
|---|---|---|---|
| **CHiME-8 (2024)** | Task 1 DASR (heterogeneous devices); Task 2 [NOTSOFAR-1](https://www.chimechallenge.org/challenges/chime8/task2/rules) (single-device 1-ch SC or 7-ch MC) | [tcpWER](https://www.chimechallenge.org/challenges/chime8/task1/submission): Task 1 pools words per scenario then macro-averages; Task 2 averages per session | Concluded; primary public benchmark for array-agnostic far-field ASR |
| **CHiME-9 (2025)** | [MCoRec](https://www.chimechallenge.org/challenges/chime9/task1/rules) (panoramic AV multi-session transcription); [ECHI](https://www.chimechallenge.org/challenges/chime9/task2/rules) ($20\ \mathrm{ms}$ head-worn hearing-aid enhancement) | MCoRec averages $(\mathrm{WER}+1-F_1)/2$ per speaker; ECHI ranks by human listening tests on summed streams | Concluded; distinct latency and modality rules prevent cross-track ranking |
| **CHiME-10 (2026–2027)** | [Official Task Page](https://www.chimechallenge.org/challenges/chime10/index): ECHI-2, URGENT universal enhancement joint track, and SG-TSE (smart-glasses TSE) | Task-specific listening, universal multi-degradation enhancement, and wearable extraction | [Schedule](https://www.chimechallenge.org/challenges/chime10/dates) targets data/baselines on 2027-02-04 and submissions in Aug–Sep 2027 |
| **DCASE Task 3 (2023–2026)** | 2023 [STARSS23](https://dcase.community/challenge2023/task-sound-event-localization-and-detection-evaluated-in-real-spatial-sound-scenes) (DOA); 2024 [SELD+SDE](https://dcase.community/challenge2024/task-audio-and-audiovisual-sound-event-localization-and-detection-with-source-distance-estimation) (distance); 2025 [stereo video](https://dcase.community/challenge2025/task-stereo-sound-event-localization-and-detection-in-regular-video-content); 2026 [Semantic Acoustic Imaging](https://dcase.community/challenge2026/task-semantic-acoustic-imaging-for-sound-event-localization-and-detection-from-spatial-audio-and-audiovisual-scenes) | 2026 maps 4-channel input to framewise classes, confidences, and dense spatial energy masks | [DCASE 2026](https://dcase.community/challenge2026/) closed 2026-06-15; [results published](https://dcase.community/articles/dcase2026-challenge-results-published) 2026-07-01 |
| **SPEAR 2023 / URGENT** | [SPEAR 2023](https://signalprocessingsociety.org/publications-resources/data-challenges/speech-enhancement-augmented-reality-spear-challenge-2023) (6-ch AR headset, concluded); URGENT (NeurIPS 2024 / Interspeech 2025 / ICASSP 2026) | SPEAR tied to fixed headset geometry; URGENT spans reverberation, clipping, and bandwidth limits | SPEAR is a static concluded benchmark; URGENT joins CHiME-10 in 2027 |

### 1.2 Nine Active Research Frontiers (2024–2027)

| Research Frontier | Problem and Core Mechanism | Representative Methods | Key Assumptions and Boundaries |
|---|---|---|---|
| **1. Pretrained ASR Backends** | Pair spatial GSS/MVDR front-ends with Whisper/WavLM backends ([CHiME-7/8 Survey](https://arxiv.org/abs/2507.18161)) | Whisper / WavLM + GSS | Front-ends complement large models; lock decoder, diarization, and text normalization |
| **2. Array-Agnostic Front-Ends** | Process unknown geometries and channel counts across heterogeneous devices ([CHiME-8 DASR](https://www.isca-archive.org/chime_2024/cornell24_chime.pdf)) | ESPnet / NeMo baselines, TAC / [VarArray](https://doi.org/10.1109/ICASSP43922.2022.9746876) | Still bounded by clock sync and training diversity; duplicating a channel shifts TAC means |
| **3. Target Speech Extraction** | Extract one target using enrollment voiceprints, visual cues, or passive acoustics | [TEA-PSE](https://doi.org/10.1109/ICASSP43922.2022.9747765) / [3.0](https://arxiv.org/abs/2303.07704), [CIENet](https://arxiv.org/abs/2402.17146), [SonicSieve](https://arxiv.org/abs/2504.10793v3) | Passive microstructures require matched physical shells and cannot be replicated in software |
| **4. Generative Speech Enhancement** | Reconstruct speech via diffusion or flow matching to avoid muffled low-SNR output | [SGMSE+](https://github.com/sp-uhh/sgmse), [StoRM](https://github.com/sp-uhh/storm), [FlowSep](https://doi.org/10.1109/ICASSP49660.2025.10890129) | Phoneme hallucination at very low SNR can raise DNSMOS while hurting WER |
| **5. Complex Spectral Backbones** | Alternate frequency, time, and full-band scanning directly on complex spectra | [TF-GridNet](https://doi.org/10.1109/TASLP.2023.3304482), [TF-Locoformer](https://arxiv.org/abs/2408.03440) | Separate single-channel anechoic conference versions from multichannel journal versions |
| **6. Geometry-Free Meeting Chains** | Use diarization + TS-VAD + EV/$C_{50}$ mic selection ahead of WPE and GSS | Kamo et al. ([*CSL* 2026](https://arxiv.org/html/2502.09859v2)) | Removes 3D coordinate calibration but still requires synchronized sampling clocks |
| **7. Diarization-Conditioned LLMs** | Inject diarization masks directly into Whisper encoders, or target $20\ \mathrm{ms}$ hearing aids | [DiCoW](https://doi.org/10.1016/j.csl.2025.101841) (*CSL* 2026), CHiME-9 ECHI | DiCoW is an offline transcription system and cannot serve as a $20\ \mathrm{ms}$ streaming front-end |
| **8. Unsupervised Diffusion BSS** | Use pretrained single-speaker diffusion priors to jointly infer RIRs and source images | [ArrayDPS](https://proceedings.mlr.press/v267/xu25f.html) (ICML 2025) | Outputs reverberant images; requires known source count and 400-step offline sampling |
| **9. Speech/Spatial-LLM Front-Ends** | Feed low-distortion, spatially faithful audio into discrete neural audio tokenizers | [Moshi](https://kyutai.org/assets/pdfs/Moshi.pdf) (Mimi), [Qwen2-Audio](https://qwenlm.github.io/blog/qwen2-audio/), [EnCodec](https://arxiv.org/abs/2210.13438), [DAC](https://arxiv.org/abs/2306.06546) | Hands-free full-duplex still needs digital reference AEC; observation adding mitigates token drift |

**Four engineering defenses against neural generalization mismatch**: Combine (1) multi-topology augmentation plus small-set target-device fine-tuning; (2) decoupling neural masks from analytic MVDR/GSS beamformers; (3) permutation-symmetric layers (TAC) with channel dropout; and (4) calibration plus smooth fallback to analytic beamformers under low confidence.

---

## 2. Reference Hardware Part Numbers, Buses, and USD BOM Budgets

> **Timeliness Disclaimer (Verified 2026-12-27)**: Part numbers and USD BOM ranges below illustrate structural cost ratios at ~100k consumer volume, not live distributor quotes. Re-verify pricing and datasheet revisions before mass-production freeze.

### 2.1 Reference Electroacoustic Parts, Buses, and DSP Runtimes

| Category | Reference Parts / Platforms | Key Specifications (Datasheet Basis) | Engineering Traps and Limits |
|---|---|---|---|
| **High-AOP MEMS Mics** | TDK [MMICT4078-00-908](https://product.tdk.com/en/search/sw_piezo/mic/mems-mic/info?part_no=MMICT4078-00-908); ADI [ADMP411 (AN-1328)](https://www.analog.com/en/resources/app-notes/an-1328.html) | MMICT4078: $135\ \mathrm{dB\ SPL}$ @ $10\%\ \mathrm{THD}$ / $130\ \mathrm{dB\ SPL}$ @ $1\%\ \mathrm{THD}$; ADMP411: $131\ \mathrm{dB\ SPL}$ @ $10\%\ \mathrm{THD}$ | Align THD threshold and A-weighting before comparing; 24-bit DSP cannot undo analog clipping |
| **Automotive Audio Bus** | ADI [AD2426 / AD2427 / AD2428W (A²B)](https://www.analog.com/media/en/technical-documentation/data-sheets/ad2426-ad2427-ad2428.pdf#page=4) | 2-wire UTP daisy chain; up to 32 up/down slots; AD2428W $\le 15\ \mathrm{m}$ hop / $\le 40\ \mathrm{m}$ total; $<50\ \mu\mathrm{s}$ transfer at $48\ \mathrm{kHz}$ | Zero relative SRO within one locked A²B domain; Bluetooth/USB/cross-ECU streams still need ASRC |
| **Board-Level Audio Buses** | PDM / I²S / TDM8 / MIPI SoundWire / USB UAC2 | PDM shares 2 mics/wire ($1.024$–$3.072\ \mathrm{MHz}$); $48\ \mathrm{kHz}$ 32-bit TDM8 runs at $12.288\ \mathrm{MHz}$ | Distinguish SoundWire v1.3 physical spec from DisCo v2.0; compensate PDM half-cycle skew |
| **Fixed & BFP DSP Libraries** | XMOS `lib_xcore_math`, ADI SHARC, Cadence HiFi, [ARM CMSIS-DSP](https://github.com/ARM-software/CMSIS-DSP) | Block floating point preserves weak-signal squares; CMSIS-DSP FIR uses 64-bit accumulators with truncation | Truncation differs by up to $1\ \mathrm{LSB}$ from round-to-even; raw `Q1.15` squares underflow at $-48.2\ \mathrm{dBFS}$ |
| **Edge Inference Runtimes** | [ONNX Runtime](https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html), [TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro) | Dynamic/static PTQ, `W8A16` mixed precision, separate `intra_op`/`inter_op` thread pools | `.tflite` weight size understates SRAM `tensor arena`; $4\times$ smaller `INT8` rarely yields $4\times$ speedup |

### 2.2 Seven Product Envelopes and Reference USD BOM Breakdown

| Product Form Factor | Array & Bus | Compute, Power, and Thermal Budget | Latency Ceiling | Key Compliance & Certification |
|---|---|---|---|---|
| **Smart Speakers** | 2–6 mic UCA/ULA (PDM/I²S/TDM) | Multi-core SoC/DSP; $1$–$5\ \mathrm{W}$ passive | Wake $<200$–$300\ \mathrm{ms}$; call $<150\ \mathrm{ms}$ | False wake $\le 0.05$–$0.1$/h, EMC |
| **Conference Bars & Ceiling Arrays** | 4–16 mic ULA/planar (TDM/Dante/UAC) | Mid/high SoC/DSP+NPU; $5$–$25\ \mathrm{W}$ | Uplink DSP $20$–$40\ \mathrm{ms}$; E2E $<150\ \mathrm{ms}$ | Teams Rooms (`TCLw`, ETSI TS 103 224, `3QUEST`), Zoom Rooms |
| **Automotive Cabins** | 4–16+ overhead & headrest mics (A²B) | Auto DSP/SoC; audio subsystem $2$–$8\ \mathrm{W}$ | ICC $\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$ (target $4$–$10\ \mathrm{ms}$) | ITU-T P.1100–P.1150, AEC-Q100 chip reliability (not echo cancellation) |
| **Smartphones (multi-mic)** | 3–4 distributed mics (bottom/top/earpiece/camera; ~$15\ \mathrm{cm}$ body aperture; analog/PDM/SoundWire) | Shared phone SoC + low-power audio DSP/NPU; ~$120\ \mathrm{mW}$ ($50$–$200\ \mathrm{mW}$) subsystem | Uplink ~$40\ \mathrm{ms}$ ($<30$–$50\ \mathrm{ms}$); video A/V sync $<20\ \mathrm{ms}$ | 3GPP / ITU-T terminal voice specs, carrier VoLTE/VoNR certification, SAR |
| **TWS & Smart Glasses** | 2–4 air mics + inner mic / bone VPU | Ultra-low-power BT SoC; $5$–$15\ \mathrm{mW}$/bud, $20$–$60\ \mathrm{mW}$ glasses | Transparency $\le 100\ \mu\mathrm{s}$ (notch $\ge 5\ \mathrm{kHz}$); uplink $<30$–$60\ \mathrm{ms}$ | Bluetooth HFP / LE Audio, skin temperature, SAR |
| **Medical & OTC Hearing Aids** | 2–4 binaural mics (PDM + NFMI/BLE) | Hearing ASIC/DSP; $1$–$3\ \mathrm{mW}$, $16$–$24\ \mathrm{h}$ battery | Local direct budget $5$–$10\ \mathrm{ms}$ | IEC 60601-2-66, FDA 21 CFR 800.30 (2025, OTC air-conduction), ANSI/CTA-2051, OSPL90 |
| **Industrial IoT Acoustic Nodes** | 1–4 MEMS or ultrasonic mics | Always-on VAD ($10$–$200\ \mu\mathrm{W}$) + sleep MCU/NPU ($10$–$100\ \mathrm{mW}$) | Wake $50$–$200\ \mathrm{ms}$; $1$–$5\ \mathrm{yr}$ battery | Industrial EMC (IEC 61000), ATEX/IECEx |

**Reference Audio Front-End USD BOM Breakdown** (100k-unit volume estimate; excludes EOL fixtures, certification fees, and NRE):

| Front-End BOM Line Item | 6-Mic Smart Speaker | 8-Mic Conference Bar | 3–4 Mic Smartphone | Single-Ear 3-Mic TWS | Primary Cost Drivers |
|---|---:|---:|---:|---:|---|
| MEMS Mics + Inner / Bone VPU | \$1.8–\$3.0 | \$3.2–\$5.6 | \$1.2–\$2.2 | \$1.5–\$2.8 | $66$–$69\ \mathrm{dB}$ high-SNR analog/PDM mics and VPU cost |
| Codec / Multi-Channel ADC / TDM | \$1.2–\$2.2 | \$2.5–\$4.5 | Shared w/ SoC / Codec | Integrated in BT SoC | Channel count, $105+\ \mathrm{dB}$ DR, clock sync |
| Acoustics (FPC / Gaskets / ePTFE) | \$0.6–\$1.2 | \$1.5–\$3.0 | \$0.5–\$1.1 | \$0.4–\$0.9 | Sealing, vibration isolation, IP68 membranes |
| Front-End Compute Share (DSP / NPU) | \$1.5–\$3.0 | \$5.0–\$12.0 | Shared w/ phone SoC / DSP | \$2.0–\$4.0 (full SoC) | Neural separation / WPE and certification headroom |
| **Front-End Subsystem Total** | **\$5.1–\$9.4** | **\$12.2–\$25.1** | **\$1.7–\$3.3** (excl. SoC) | **\$3.9–\$7.7** | $5$–$30\ \mathrm{s}$ EOL acoustic box and lab fees separate |

---

## 3. ITU-T and Industry Acoustic Standards Tracker (2026 Editions)

> **Verification Date: 2026-12-27**. Always confirm the latest in-force clause numbers and measurement conditions on ITU-T and ETSI portals before formal compliance sign-off.

| Standard | Tracked Edition / Status | Scope and Core Provisions | Common Misuse Warning |
|---|---|---|---|
| **ITU-T P.340** | [07/2026 Pre-published](https://www.itu.int/rec/T-REC-P.340-202607-P) (historical [05/2000](https://www.itu.int/rec/T-REC-P.340-200005-S)) | Hands-free transmission and double-talk classification (Type 1/2a/2b/2c/3 via attenuation + $\mathrm{TELR}_{\mathrm{dt}}$); replaces withdrawn [G.167](https://www.itu.int/rec/T-REC-G.167) | High single-talk ERLE never substitutes for double-talk attenuation and $\mathrm{TELR}_{\mathrm{dt}}$ |
| **ITU-T G.168** | [In force](https://www.itu.int/rec/T-REC-G.168) | Digital network echo cancellers (PSTN hybrid impedance mismatch) | Separate from room acoustic echo cancellation |
| **ITU-T P.835** | [07/2026 In force](https://www.itu.int/rec/T-REC-P.835-202607-I/en) | Three-pass subjective listening (`SIG`, `BAK`, `OVRL`) | Automated predictors such as `DNSMOS` cannot replace P.835 human sign-off |
| **ITU-T P.566** | [07/2026 Edition](https://www.itu.int/rec/T-REC-P.566/en) | Non-intrusive objective speech quality prediction | Suitable for CI regression screening, not formal P.835/P.808 acceptance |
| **ITU-T P.862 / P.863** | **[P.862 (PESQ) withdrawn 2024-01-05](https://www.itu.int/rec/T-REC-P.862/en)**; superseded by [P.863 (POLQA)](https://www.itu.int/rec/T-REC-P.863/en) | Full-reference objective speech quality from narrowband to fullband | Use PESQ only for legacy reproduction; POLQA time alignment hides fixed latency |
| **ITU-T P.808 / P.804 / P.831 / P.832** | In force ([P.804](https://www.itu.int/rec/T-REC-P.804/en), [P.831](https://www.itu.int/rec/T-REC-P.831/en), [P.832](https://www.itu.int/rec/T-REC-P.832/en)) | P.808 crowdsourced QC (gold/trapping clips); P.804 backs [SigMOS](https://github.com/microsoft/SIG-Challenge/tree/main/ICASSP2024/sigmos); P.832 hands-free listening | Automated proxies miss generative phoneme hallucination and spatial cues |
| **ITU-T P.1100–P.1150** | Automotive family (e.g., [P.1110](https://www.itu.int/rec/T-REC-P.1110-201703-S)) | P.1100/1110/1120 NB/WB/SWB hands-free; P.1130 subsystems; P.1140 eCall; P.1150 ICC ($\Delta_{\mathrm{Rx}} < 15\ \mathrm{ms}$) | Verify ICC loop gain margin ($\ge 6\ \mathrm{dB}$) alongside added reinforcement delay |
| **ITU-T P.501 / P.57 / P.58 & ETSI** | In force | P.501 $350\ \mathrm{ms}$ CSS test signal; P.57/P.58 artificial ear & HATS; ETSI TS 103 224 sound field & TS 103 106 `3QUEST` | Lock lab fixture calibration and background reproduction clauses in specs |

---

## 4. Open-Source Toolchain and Upstream 129-Repo Governance

### 4.1 Core Open-Source Audio and Array Libraries

| Library | Code License | Core Capabilities | Version & Caveats (Verified 2026-12-27) |
|---|---|---|---|
| `pyroomacoustics` | MIT | Image-source / ray-tracing room simulation, STFT, DOA, BF, BSS | PyPI `v0.10.1`; frozen book room assets pinned to `v0.10.0` |
| `Acoular` | BSD-3-Clause | Acoustic imaging CSM, DAS, CLEAN-SC, DAMAS, calibration | PyPI `v26.08` (calendar-versioned releases) |
| `doatools` | MIT | Array manifolds, coarrays, MUSIC/ESPRIT, sparse DOA | Active library; verify coordinate axes and azimuth zero |
| `nara_wpe` | MIT | NumPy/PyTorch multichannel WPE dereverberation | `v0.0.11` offline/online `delay` parameters differ by 1–2 frames |
| `pyfar` / `libmysofa` | MIT / BSD-3-Clause | Sweep deconvolution & SOFA (`pyfar v0.8.1`); C HRTF loader (`libmysofa v1.3.5`) | Check AES69 SOFA coordinate frames and interpolation contracts |
| `pb_bss` / `ESPnet` / `SpeechBrain` | MIT / Apache-2.0 | Spatial mixture models (cACGMM/GSS), TF-GridNet, CHiME baselines | Audit code licenses and pretrained weight licenses separately |
| `pyannote.audio` | MIT (code) | Neural speaker diarization, VAD, and embeddings | `v4.1.0`; Hugging Face weights often carry CC BY 4.0 or gated terms |
| WebRTC AEC3 / SpeexDSP / Silero VAD | BSD-3-Clause / MIT | Production real-time AEC3/AUMDF and lightweight VAD | Do not confuse with unmaintained `py-webrtcvad`; check patent clauses |

### 4.2 Quarterly Maintenance Policy for 129 Upstream Git Repos and 2 Archives

External code references are tracked under read-only lockfiles covering **129 upstream Git repositories** ([`codes/chapters/ch00/SOURCES.lock.json`](../codes/chapters/ch00/SOURCES.lock.json), baseline verified `2026-11-17`, with 32 sparse-checkout exclusion rules omitting LFS/weights/large audio) and **2 non-Git archive sources** ([`codes/chapters/ch00/ARCHIVE_SOURCES.lock.json`](../codes/chapters/ch00/ARCHIVE_SOURCES.lock.json)).

**Quarterly Rolling Update Policy**:

1. **Quarterly Audit Cadence (End of Q1/Q2/Q3/Q4)**: Perform incremental checks confined strictly to Layer 4 and lockfiles—updating CHiME/DCASE timelines, ITU-T/ETSI edition promotions, breaking library APIs, and hardware lifecycle notices—without altering frozen print-volume derivations.
2. **Read-Only Audits and Immutable History**: Run offline verification, write fresh audit reports only to `*_current.json`, preserve historical reports byte-for-byte, and never equate source checkout with numerical validation.
3. **Three-Track License Separation**: Audit source code, pretrained weights, and benchmark datasets independently on every upgrade, then refresh the top-level `Verification Date` header.
