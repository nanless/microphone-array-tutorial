🌐 [简体中文](../chapters/15_target-extraction-diarization.md) ｜ **English**

> **Chapter 15 · Extended Topic IV (Conditional Target Extraction, Multichannel Diarization, and Full-Duplex Speech LLM Front-Ends)** | [Overview](00_overview.md) | Previous: [Chapter 14](14_spatial-wearable-arrays.md) | Next: [Appendix A](16_appendix-symbols-math.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m17)

---

## 15. Conditional Target Extraction, Multichannel Diarization, and Full-Duplex Speech LLM Front-Ends

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to conditioned TSE and diarization** should audition the real-audio G12 and G15 Audio Clinics in §15.1 first, then follow Track 1 across `§15.1–§15.6` and `§15.8` (skip `[★★ Advanced]` subsections on a first pass). **Engineers familiar with blind separation and neural front-ends** can jump straight to [§15.2](#sec-15-2) (four-generation voiceprint TSE tensor flows, silence-loss gradient bounds, and `toy16`), [§15.3](#sec-15-3) (near-field distance bubbles, Sound Bubbles / SonicSieve, and `toy12`), [§15.4](#sec-15-4)–[§15.5](#sec-15-5) (VBx, Powerset, DiariZen, Streaming Sortformer, MC-NSD-MS2S, and exclusive GSS), and [§15.7](#sec-15-7) (DiCoW / SE-DiCoW, unified meeting benchmarks, and full-duplex Speech LLM front-ends).
> - **Three Time Tiers**: **Skim 25 min** (listen to Clinic G12/G15 and review Figures 115 and 219, the four-modality table, full-duplex latency budget, and §15.8 triage) | **Deep Read 75 min** (work the 3D voiceprint gate, silence-loss gradient bound, $[1,-2,1]$ distance bubble, VBx/Powerset/STNO derivations, and full-duplex barge-in state machine) | **Hands-On 120 min** (run `toy12` and `toy16` fault injections and verify all 15 items in `chapter15_exercises`).
> - **Cross-Chapter Baton**: Building on full-duplex AEC in [Chapter 6](06_aec.md), blind separation in [Chapter 8](08_speech-separation.md), and wearable micro-arrays in [Chapter 14](14_spatial-wearable-arrays.md), this chapter unites **voiceprint, spatial distance-bubble, visual lip-ROI, and natural-language** Target Speaker Extraction (TSE), modern multichannel diarization–beamforming–ASR loops, and front-end architectures for native full-duplex and spatial Speech LLMs. With all four Extended Topics complete, continue to [Appendix A](16_appendix-symbols-math.md) for the master symbol charter, [Appendix B](17_appendix-guide.md) for triage and capstone practice, and [Appendix C](18_appendix-advanced-math.md) for Gate 3 math rescue cards.

Blind speech separation in [Chapter 8](08_speech-separation.md) splits a mixture into $K$ anonymous tracks, yet deployed products usually pose three sharper requirements. First, **lock onto a single designated target** (a watch owner, a nearby talker, or a text-described sound) and stay quiet whenever that target pauses. Second, answer **"who spoke when"** in a crowded meeting with unknown talker count and heavy overlap, then drive multichannel beamforming or conditioned meeting ASR. Third, feed **native full-duplex and spatial Speech LLMs** (Moshi, Qwen3–3.8-Omni, Freeze-Omni, Spatial-AST, and BAT) with millisecond barge-in while preserving neural audio codec tokens and spatial cues.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~70 min)** | `§15.1` (listen to Clinic G12/G15) → `§15.2` (3D unit-sphere voiceprint, FiLM/cross-attention, 4-generation voiceprint TSE tensor flows, dual-state silence loss, `toy16`) → `§15.3` (distance bubble, Sound Bubbles / SonicSieve, `toy12`) → `§15.4–§15.5` (4-stage pipeline, VBx, Powerset, DiariZen, Sortformer, MC-NSD-MS2S, GSS) → `§15.6` (lip ROI, Falcon/MoMuSE, AudioSep/FlowSep/FlowTSE, G12 clinic, 4-modality table) → `§15.8` | Audition real conditional extraction and over-aggressive barge-in gating; master four-modality TSE and modern multichannel diarization–beamforming loops; run `toy12` and `toy16` fault injections |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§15.2` (CIENet frame-level cross-attention and gradient bound proof), `§15.3` ($d^4$ small-aperture WNG limit and 2-tap causal FIR), `§15.4` (VBx variational EM and Sortformer AOSC compression), `§15.5` (GSS silence-noise subtraction), `§15.7` (DiCoW/SE-DiCoW STNO/FDDT, unified meeting benchmarks, and full-duplex Speech LLM front-ends + G15 clinic) | Dive into pooling-free enrollment alignment, variational HMM tuning, arrival-order streaming diarization, STNO/FDDT meeting ASR, and Echo Guard full-duplex state machines |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| TSE / FiLM / AF | Target Speaker Extraction / Feature-wise Linear Modulation / Angle Feature | Extracts one target conditioned on voiceprint, spatial range, lip motion, or text |
| SI-SDR / Silent Collapse | Scale-Invariant Signal-to-Distortion Ratio / Over-gating target silence | Balances active speech fidelity against silent-segment leakage and false muting |
| DER / VBx / EEND-EDA | Diarization Error Rate / Variational Bayes HMM / Dynamic Attractors | Breaks down miss, false alarm, and confusion; supports overlap and open talker counts |
| TS-VAD / GSS / SOT / DiCoW | Target-Speaker VAD / Guided Source Separation / Serialized Output Training / Diarization-Conditioned Whisper | Links multi-label activity detection, spatial beamforming, and meeting ASR |
| STNO / FDDT / Echo Guard | Four-state activity mask / Frame-level Diarization-Dependent Transform / Playback barge-in guard | Drives conditioned Whisper transcription and protects full-duplex barge-in and codec fidelity |
| $\vec x[k,\ell],\vec v,\mathbf R_{vv},\mathbf R_{nn},r_F$ | STFT vector (bin $k$, frame $\ell$); noise; silence and interference covariances; Fraunhofer boundary $r_F=2D^2/\lambda$ | Strictly follows `N1–N10`, preventing speaker-index clashes with bin $k$ |

> **Scope and Reproducibility**: This chapter features two zero-oracle real-audio main clinics—**G12 (5 tracks: FlowSep official text-conditioned pairs + LOCATA Task 2 blind dual-talker contrast)** and **G15 (3 tracks: AEC-Challenge full-duplex dense double-talk barge-in and OA-floor contrast)**—paired with interactive micro-toys `micro_toys/toy12_spatial_tse_bubble.py` and `micro_toys/toy16_upit_graph_pit.py`. Pure-NumPy kernels and 15 exercises live under `codes/chapters/ch15/`; run `.venv/bin/python -m codes.chapters.ch15.chapter15_exercises` to verify every item. AMI and NOTSOFAR-1 scoring details live in the [AEC, WPE & Separation Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#target-extraction-diarization).

<a name="sec-15-1"></a>

### 15.1 Listen First (30 Seconds): From Blind Separation to Cue-Driven Extraction and Diarization

#### Front-Page Listening Hook: Two Classic TSE Failures (G12 Tour)

Before diving into equations, put on headphones at moderate volume and audition the two zero-oracle real-audio clinics for this chapter (full checksums and upstream licenses appear in the [real-audio metrics ledger](../assets/real_audio_clinic_v3/MANIFEST.json) and [source attribution notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

- **Main Clinic G12 (Real Neural Conditional Extraction and Dual-Talker Blind Contrast, 5 WAV + 5 WebP)**: Compare the [FlowSep official mixture (SRMR `1.59 dB`)](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_mix.wav), the [FlowSep text-conditioned extraction (SRMR lifted to **`4.36 dB`**)](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_target.wav), and the [official paired target reference (SRMR `8.34 dB`)](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_contrast.wav). Then compare the LOCATA Task 2 real-room dual-talker [blind target stream (`-20.48 dBFS`)](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_target.wav) against its [blind non-target interferer (`-23.27 dBFS`, **`2.79 dB`** level contrast)](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_nontarget.wav); full spectrograms appear in §15.6.
- **Main Clinic G15 (Full-Duplex Speech LLM Barge-In Front-End, 3 WAV + 3 WebP)**: On real Microsoft AEC-Challenge dense double-talk, compare the [raw mic without AEC (high self-barge-in risk)](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav), the [blind `160 ms` AEC + OA `0.16` floor anti-self-barge-in gate (**`56.3%`** active retention)](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav), and the [over-aggressive `0.02` hard gate (active speech slashed to **`37.4%`**, clipping onsets)](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav); full spectrograms and state-machine analysis appear in §15.7.
- **Companion Controlled Mechanism Demos (Isolated TSE Failure Modes)**: Alongside the real-world G12 and G15 clinics, controlled Mandarin dialogue clips ($16\,\mathrm{kHz}$, $4.0\,\mathrm{s}$, target silent for the first $1.5\,\mathrm{s}$) isolate two classic mechanisms: compare the [controlled two-talker mix](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav), [unprotected silence-leak demo (`-33.5 dBFS`)](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav), [dual-state silence-floor demo (`-71.1 dBFS`)](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav), and [160 ms visual-lag onset-clipping demo (`-21.9 dB` onset drop)](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav). Treat these four clips strictly as controlled mechanism illustrations; real neural TSE and zero-oracle multi-talker evidence rests on Clinics G12 and G15 above.

**Target Speaker Extraction (TSE)** bypasses blind separation's permutation swaps, unknown speaker counts, and wasted compute. Given a conditioning cue $\mathcal C$ (enrolled voiceprint, angular cone, near-field distance bubble, lip motion, or natural-language prompt), TSE extracts only the matching speaker and stays silent when the target is absent. Figure 115 maps both single-target conditional extraction and the three main multi-speaker meeting pipelines.

![Figure 115: Conditional Target Speaker Extraction (TSE) and multi-speaker meeting front-end architectures](../figures_en/fig115_tse_multitalker_architectures.png)

Figure 115 outlines both tracks. In Panel (a), **conditional TSE** uses FiLM ($\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$) to steer acoustic features $\mathbf H$ with cue $\vec e$. A **target-presence gate $g_{\mathrm{act}}$** inspects both $\mathbf H$ and $\vec e$ to mute absent segments. In Panel (b), **multi-speaker meeting pipelines** span modular cascades (`TS-VAD → GSS → ASR`), end-to-end serialized decoding (`SOT`), and diarization-gated speech LLMs (`DiCoW`).

<a name="sec-15-2"></a>

### 15.2 Unit-Sphere Voiceprint Geometry, Conditioning, and Silent Collapse

#### 1. Cornerstone 1: 3D Unit-Sphere Cosine Geometry of Speaker Embeddings

What does a speaker encoder (x-vector, ECAPA-TDNN, ReDimNet, or WavLM) actually turn a 3-second enrollment clip into? Geometrically, it projects variable-length speech onto a **unit-norm direction vector $\vec e$ ($\|\vec e\|_2 = 1$) on a hypersphere**. Loudness and utterance duration normalize out, so **speaker identity lives strictly in the cosine angle $\cos(\vec e_a,\vec e_b)=\vec e_a^\top\vec e_b\in[-1,1]$**. Utterances from the same talker cluster tightly ($\cos\approx 0.85$), whereas different talkers open wide angles ($\cos\approx 0.1$; visualized in §15.4, **Fig. 219(a)**).

**Worked Example (30-Second 3D Unit-Sphere Voiceprint Gate).** Matching §15.3's micro-toy `toy12`, place the enrolled embedding along $+x$ at $\vec e_{\mathrm{enroll}}=[1,\,0,\,0]^\top$. Let a noisy target frame drift slightly to $\vec e_{\mathrm{tar}}=[0.96,\,0.28,\,0]^\top$ ($0.96^2+0.28^2=1$) while an orthogonal interferer sits at $\vec e_{\mathrm{int}}=[0,\,0.8,\,0.6]^\top$ ($0.8^2+0.6^2=1$). Inner products give $\cos_t = 0.96$ and $\cos_i = 0.00$. Passing both through sigmoid gate $g = \sigma(12(\cos - 0.5))$ yields $g_t = \sigma(+5.52) = \mathbf{0.996}$ for the target and $g_i = \sigma(-6.0) = \mathbf{0.0025}$ for the interferer—a **$+52.1\,\mathrm{dB}$** gate rejection ratio.

#### 2. Conditioning the Backbone: Concat, FiLM, and Cross-Attention

Once you have a static speaker vector $\vec e\in\mathbb{R}^D$ or time-varying lip features $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$, how do you steer backbone activations $\mathbf H\in\mathbb{R}^{C\times T}$? Picture operating an audio mixing console (Fig. 175):

- **Concatenation (Concat) and Multiplicative Gating**: Concatenation $\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b$ adds only a fixed bias in a single layer and cannot scale channel faders directly. Multiplicative gating $\hat{\vec z}_t = \vec z_t\odot\sigma(\mathbf W_c\vec c+\vec b_c)$ (SpeakerBeam / SpEx+) scales channels, but lacks an additive offset to shift post-normalization feature centers.
- **FiLM affine modulation (Perez et al. 2018; default in WeSep, Sound Bubbles, and AudioSep)**: Ideal for static voiceprints, programmable radii, or text prompts. The cue predicts per-channel gain and bias vectors acting like motorized faders via Hadamard product $\odot$; fine-tuning typically adopts zero-initialized residual scaling $\mathbf Z=(\mathbf 1+\vec\gamma)\odot\mathbf H+\vec\beta$ to preserve pretrained representations (dynamic-range robustness appears in [E15-15](#e15-15)):

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\qquad
\vec\beta=\mathbf W_\beta\vec e+\vec b_\beta,
\end{aligned}\tag{15-1}$$

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\qquad
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

- **Frame-level Cross-Attention (USEF-TSE / CIENet)**: Built for time-varying lip tracks or pooling-free enrollment. Audio queries $\mathbf Q=\mathbf W_Q\mathbf H$ attend softly to cue keys and values $\mathbf K,\mathbf V$. Because enrollment audio stays fixed over a session, $\mathbf K,\mathbf V$ can be precomputed once and cached, reducing online alignment to $\mathcal O(d\,T_{\mathrm{v}})$ per frame; causal streaming masks future scores to $-\infty$ (never $0$) before softmax:

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

![Figure 175: Three conditioning mechanisms for TSE showing tensor flow and modulation intuition](../figures_en/fig175_tse_concat_film_crossattn.png)

For unenrolled strangers, multichannel front-ends also compute **Spatial Angle Features (AF)** by averaging cosines between measured and theoretical inter-mic phase differences, although single-pair phase blurs at low frequencies and aliases past half a wavelength. Speaker backbones progressed from frame-averaged d-vectors and x-vectors through ECAPA-TDNN and ReDimNet to overlap-pretrained WavLM.

##### Four Generations of Voiceprint TSE and Layer-Wise Tensor Flows (SpeakerBeam / SpEx+ / WeSep BSRNN-TSE / TEA-PSE 3.0 / CIENet / ClearerVoice)

Across four architectural generations, voiceprint-conditioned TSE evolved from **TD-SpeakerBeam** (`arXiv:2001.08378`, factorized adaptation in time domain) and **SpEx+** (`arXiv:2005.04686`, shared multi-scale time-domain encoder eliminating domain mismatch, `~16.9–17.4 dB` SI-SDRi on WSJ0-2mix) to modular industrial baselines such as **WeSep BSRNN-TSE** (`arXiv:2409.15799` and the 2026 cue-composable edition `arXiv:2607.27436`, Apache-2.0), the 48 kHz real-time DNS5 dual-track winner **TEA-PSE 3.0** (`arXiv:2303.07704`), pooling-free frame-level cross-attention **CIENet** (`arXiv:2402.17146`), and the open-source **ClearerVoice-Studio** toolkit built around MossFormer2 (`arXiv:2312.11825`) for production enhancement and separation.

Below are the exact layer-wise tensor flows for **WeSep BSRNN-TSE** (16 kHz, 512/128 STFT) and **CIENet-mDPTNet** (breaking the single-vector bottleneck):

```text
[Path A: WeSep BSRNN-TSE Static Voiceprint FiLM Flow (16 kHz, 512/128 STFT)]
Enroll e:[B, L_e] -> WeSpeaker (ECAPA/ResNet34) -> emb c:[B, 192]
                                                     |-> FiLM (gamma, beta)
Mix x:[B, L] -> STFT -> X:[B, 2, 257, T]             v
  -> Band-Split (K=25..41 auditory subbands) -> Z_0:[B, K, T, N=128]
  -> Stack B=6..12 BSRNN Dual-Axis Blocks:
     1) FiLM mod: (1 + gamma) * Z + beta (c cached offline; 0 online cost)
     2) Time axis (T): BiLSTM (offline) or UniLSTM (causal, 16-32 ms lag)
     3) Band axis (K): BiLSTM -> subband MLP -> complex mask M:[B,2,257,T]
  -> Y_hat = M * X -> iSTFT -> target waveform y_hat:[B, L]

[Path B: CIENet Frame-Level Complex Cross-Attention (2.9M params, no pool)]
Mix X_c:[B,2,F,T_m] -> 2D Conv -> H_x:[B,C,F',T_m] -> Q:[B,D_k,T_m]
Enr E_c:[B,2,F,T_e] -> 2D Conv -> H_e:[B,C,F',T_e] -> K,V (cached once)
  -> A = Softmax(Q^T K / sqrt(d_k)):[B,T_m,T_e] (frame-to-phoneme lookup)
  -> E_aligned = Reshape(V A^T) -> Concat [H_x; E_aligned]:[B,2C,F',T_m]
  -> Masked dual-path mDPTNet (2.9M) -> mask M -> iSTFT -> y_hat:[B, L]
```

Representative voiceprint TSE models and spatial/semantic peers compare as follows:

| Representative Model | Cue and Injection | Size / Compute / Latency | Benchmarks and Training Recipe | Primary Operating Boundary |
|---|---|---|---|---|
| **TD-SpeakerBeam / SpEx+** | Static voiceprint; multiplicative gate / shared multi-scale encoder | `~8–12M`; causal conv option | WSJ0-2mix `~16.9–17.4 dB` SI-SDRi; joint speaker CE + multi-scale SI-SDR | Multiplicative gating lacks bias; similar same-gender voices confuse easily |
| **WeSep BSRNN-TSE** (`2607.27436`) | Composable voiceprint/spatial/visual/text; subband FiLM or cross-attn | `8M–25M`; causal UniLSTM `16–32 ms` | On-the-fly dynamic mixing (`-5 to +5 dB` SNR, `2–10 s` enroll, `10%–25%` absent) | Short enrollment (`< 1.5 s`) or crosstalk enrollment degrades lock |
| **TEA-PSE 3.0** (`2303.07704`) | 48 kHz voiceprint; **LGR local-global correlation** + S-TCN/UniLSTM | `22.24M` / `19.66 GMACs/s`; **`20 ms` causal**, Xeon CPU **RTF `0.46`** | ICASSP 2023 DNS5 Track 1 & 2 winner (Track 1 SIG **`4.12`** / OVRL `~3.91`) | Sized for PC/conferencing CPUs; too heavy for earbud DSPs |
| **CIENet-mDPTNet** (`2402.17146`) | Raw enrollment complex spectrum; frame-level cross-attention | **`2.9M`** (mDPRNN `2.7M`); static cached `K,V` | WSJ0-2mix **`21.4 dB` SI-SDRi** / `21.6 dB` SDRi without external speaker ID net | Extreme reverb/channel mismatch lowers direct spectral correlation |
| **ClearerVoice-Studio / USEF-TSE** | Voiceprint or pooling-free enrollment; MossFormer2 / cross-attention | Modular Apache-2.0 production suite | Bridges short-enrollment mismatch and real-world deployment | Heavy offline backbones require distillation for edge streaming |
| **Cone of Silence / ReZero / SpatialNet** | Azimuth cone / 3D box / multichannel complex STFT | Edge streaming to high-fidelity multi-mic | Extracts unenrolled strangers purely by spatial geometry | Co-directional overlap or strong reflections need voiceprint/visual cues |

#### 3. Dual-State Floor Loss and the "Silent Collapse" Two-Way Trade-Off

In long conversations, the target speaker is often silent across entire chunks ($\vec s_{\mathrm{ref}}=\vec 0$). Recall Scale-Invariant SDR (SI-SDR) from [Chapter 8, §8.5](08_speech-separation.md#sec-8-5):

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}{\|\vec s_{\mathrm{ref}}\|_2^2},\qquad
\vec s_{\mathrm{proj}}=\alpha\vec s_{\mathrm{ref}},\qquad
\vec e_{\mathrm{noise}}=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{proj}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).\tag{15-5}$$

When $\vec s_{\mathrm{ref}}=\vec 0$, the projection axis vanishes, Eq. (15-4) hits a $0/0$ singularity, and scale invariance provides zero pull toward silence. A **dual-state loss** switches at energy threshold $\varepsilon_s$, using mixture-scaled floor $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$ (typically $\tau_{\mathrm{floor}}=10^{-3}$, or $-30\,\mathrm{dB}$; [E15-01](#e15-01)):

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s,
\end{cases}\tag{15-6}$$

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}\right)\ge 0.\tag{15-7}$$

##### Target-Absent Dual-State Silence-Aware Loss: Gradient Bound Proof and Four Engineering Recipes

Why does adding a tiny stabilizer $\varepsilon=10^{-8}$ and passing $\vec s_{\mathrm{ref}}=\vec 0$ into raw $-\mathrm{SI\text{-}SDR}$ break training? With $\alpha=0$, raw negative SI-SDR reduces to $\mathcal L_{\mathrm{raw}}(\hat{\vec s}) = 10\log_{10}(\|\hat{\vec s}\|_2^2+\varepsilon)-10\log_{10}\varepsilon$, whose gradient norm peaks at $\|\hat{\vec s}\|_2=\sqrt{\varepsilon}$:

$$\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{raw}} = \frac{20}{\ln 10}\cdot\frac{\hat{\vec s}}{\|\hat{\vec s}\|_2^2+\varepsilon},\qquad \max_{\hat{\vec s}}\big\|\nabla_{\hat{\vec s}}\mathcal L_{\mathrm{raw}}\big\|_2 = \frac{10}{\ln 10\sqrt{\varepsilon}} \approx 4.343\times 10^4.$$

Even after suppressing leakage down to $\|\hat{\vec s}\|_2=10^{-3}$, raw loss stays near $+20\,\mathrm{dB}$ with massive gradient spikes that shove the optimizer toward the trivial zero solution $\hat{\vec s}\equiv\vec 0$—**Silent Collapse**, where active target speech is muted too. Weighting Eq. (15-7) by $\lambda_{\mathrm{sil}}$ with relative floor $\tau_{\mathrm{floor}}\|\vec x\|_2^2$ locks the gradient norm below a strict bound:

$$\max_{\hat{\vec s}}\big\|\nabla_{\hat{\vec s}}\bigl(\lambda_{\mathrm{sil}}\mathcal L_{\mathrm{absent}}\bigr)\big\|_2 = \frac{10\lambda_{\mathrm{sil}}}{\ln 10\,\sqrt{\tau_{\mathrm{floor}}}\,\|\vec x\|_2}.$$

For $\|\vec x\|_2^2=1$, $\tau_{\mathrm{floor}}=10^{-3}$ ($-30\,\mathrm{dB}$ floor), and $\lambda_{\mathrm{sil}}=0.2$, the global gradient ceiling drops to **$27.5$**—more than **$1500\times$** lower than naive SI-SDR—while $-40\,\mathrm{dB}$ leakage incurs only $0.083\,\mathrm{dB}$ loss. Production dynamic-mixing pipelines combine four recipes: (1) mixture-relative energy floor Eq. (15-6) with $\tau_{\mathrm{floor}}\in[10^{-4},10^{-3}]$; (2) **`10%–25%`** target-absent slices per batch (exceeding `40%` risks collapse), evaluated on $1\text{--}2\,\mathrm{s}$ sub-windows so partially silent utterances still get penalized; (3) zero-inference-cost **encoder-space speaker contrastive loss** pushing target and near-field interferer latent representations apart during training; and (4) a parallel **frame-level target activity head (TSE-V)** with `150–250 ms` hangover smoothing to prevent onset/offset clipping.

> **Hands-On Fault Injection (Micro-Toy `toy16`)**: Run the built-in micro-toy on real speech to compare bounded dual-state silence loss against naive SI-SDR gradient spikes:
> ```bash
> .venv/bin/python micro_toys/toy16_upit_graph_pit.py --en                           # Baseline: absent grad norm 8.68, leak -120.00 dB
> .venv/bin/python micro_toys/toy16_upit_graph_pit.py --en --break naive_sisdr_silent # Fault: naive grad spikes to 8599.89, leak -16.70 dB
> ```

**Watch the two-way trade-off of "Silent Collapse"** (bottom of §15.4, Fig. 219(a)). Pushing the gate threshold or silence penalty too hard wipes out soft replies, hoarse voices, and reverberant onsets; setting it too loose lets bystanders leak straight through. Dual-slot models also apply a **zero-overlap bypass gate** (typically $\eta_{\mathrm{dB}}=-18\,\mathrm{dB}$; [E15-02](#e15-02)) so unvoiced fricatives are not split into the second slot:

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\qquad
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

**Controlled Mechanism Demo (First $1.5\,\mathrm{s}$ Target-Silent Isolation; see §15.6 Clinic G12 for real neural model pairs):**

| Controlled Mechanism Clip | Mechanism Illustrated | First $1.5\,\mathrm{s}$ Silent RMS | Listening Impression |
|---|---|---:|---|
| 1. [Controlled Two-Talker Mix](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | Raw mixture (interfering male only in first $1.5\,\mathrm{s}$) | **$-17.08\,\mathrm{dBFS}$** | Male interferer speaks first; target female overlaps at $1.5\,\mathrm{s}$ |
| 2. [Dual-State Floor Mechanism Demo](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Controlled illustration of Eq. (15-6) silence suppression | **$-71.06\,\mathrm{dBFS}$** | Dead quiet for $1.5\,\mathrm{s}$, then clean target female entry |
| 3. [Unprotected Crosstalk Leak Demo](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | Controlled illustration of absent-segment leakage | **$-33.45\,\mathrm{dBFS}$** | Audible male crosstalk leaks across the silent opening |

![Figure 80: TSE conditioning modes, dual-state silence floor loss, and single-speaker bypass gating](../figures_en/fig80_tse_conditioning_modes.png)

<a name="sec-15-3"></a>

### 15.3 Spatial Distance Cues: Fraunhofer Boundary, Distance Bubbles, and Micro-Toy `toy12`

What if an interferer stands directly behind the target along the same angle ($\theta=0^\circ$) and the target has no enrolled voiceprint? Far-field angular beamforming fails completely. Near-field spherical wavefront curvature, however, carves an **acoustic distance bubble (Sound Bubble)**—the second physical modality alongside voiceprint (§15.2), visual lip motion, and text prompts (§15.6).

#### 1. Spherical Wavefront Curvature and the Fraunhofer Boundary

For a symmetric ULA with sensors at $(x_m,0)$ and total aperture $D=\max x_m - \min x_m$, a point source at $(r\sin\theta,r\cos\theta)$ obeys exact range and second-order expansion:

$$\begin{aligned}
r_m(r,\theta)&=\sqrt{r^2+x_m^2-2rx_m\sin\theta},
\end{aligned}\tag{15-9}$$

$$\begin{aligned}
r_m(r,\theta)-r
&=-x_m\sin\theta+\frac{x_m^2\cos^2\theta}{2r}+\mathcal O\!\left(\frac{|x_m|^3}{r^2}\right).
\end{aligned}\tag{15-10}$$

At broadside ($\theta=0^\circ$), linear angular delay vanishes while quadratic curvature $+\frac{x_m^2}{2r}$ peaks. This yields phase-only and spherical-attenuation steering vectors ([E15-04](#e15-04)) and defines the **Fraunhofer boundary $r_F$**, where aperture-edge curvature reaches $\lambda/16$ (phase $\pi/8$):

$$\begin{aligned}
\bigl[\vec a_{\mathrm{ph}}(r,\theta)\bigr]_m&=\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),\qquad
\bigl[\vec a_{\mathrm{att}}(r,\theta)\bigr]_m=\frac{r}{r_m(r,\theta)}\,\exp\bigl(-\mathrm{j}\kappa\,[r_m(r,\theta)-r]\bigr),
\end{aligned}\tag{15-11}$$

$$r_F=\frac{2D^2}{\lambda}=\frac{2D^2 f}{c}.\tag{15-12}$$

#### 2. Three-Mic $[1,-2,1]$ Second-Difference Bubble and the $d^4$ WNG Wall

Place three symmetric sensors at $(-d,0,+d)$. A broadside source at range $r$ creates outer-mic path lag and phase:

$$\begin{aligned}
\Delta r(r)&=\sqrt{r^2+d^2}-r,\qquad
\phi(r)=-\kappa\,\Delta r(r)<0.
\end{aligned}\tag{15-13}$$

Enforcing unity gain on near target $\vec a_1=[e^{\mathrm{j}\phi_1},1,e^{\mathrm{j}\phi_1}]^\top$ and an exact null on co-directional plane wave $\vec a_\infty=[1,1,1]^\top$ (Fig. 126(a)):

$$\begin{gathered}
\min_{\vec w\in\mathbb{C}^3}\;\|\vec w\|_2^2,\qquad
\text{s.t.}\quad\vec w^H\vec a_1=1,\quad\vec w^H\vec a_\infty=0,
\end{gathered}\tag{15-14}$$

gives a closed-form weight proportional to the second spatial difference $[1,-2,1]^\top$, radial response, and White Noise Gain ([E15-03](#e15-03)):

$$\vec w_{\mathrm{bubble}}
=\frac{1}{2\bigl(e^{-\mathrm{j}\phi_1}-1\bigr)}
\begin{bmatrix}1\\-2\\1\end{bmatrix},\tag{15-15}$$

$$|B(r,0^\circ)|^2=\frac{\sin^2\!\bigl(\phi(r)/2\bigr)}{\sin^2(\phi_1/2)},\tag{15-16}$$

$$\mathrm{WNG}=\frac{1}{\|\vec w_{\mathrm{bubble}}\|_2^2}
=\frac{8}{3}\sin^2\!\left(\frac{\phi_1}{2}\right).\tag{15-17}$$

![Figure 126: Near-field spherical wavefront curvature, second spatial difference, and Fraunhofer boundary geometry](../figures_en/fig126_nearfield_distance_bubble_geometry.png)

Figure 126 pins down the physical limit. In Panel (a), $[1,-2,1]$ zeroes flat plane waves $[1,1,1]^\top$ while passing curved near wavefronts. In Panel (b), the **Fraunhofer boundary $r_F=2D^2/\lambda$** marks strong curvature. Shrinking aperture $5\times$ shrinks $r_F$ by $25\times$, and for small $|\phi_1|$, $\mathrm{WNG}\approx\frac{2}{3}\phi_1^2\propto d^4$ collapses as the **fourth power of aperture**. At $f=3430\,\mathrm{Hz}$, $r_1=0.4\,\mathrm{m}$, and $r_2=4.0\,\mathrm{m}$, a desktop array ($d=10\,\mathrm{cm}$, $r_F=0.80\,\mathrm{m}$) suppresses the co-directional $4\,\mathrm{m}$ interferer by **$19.65\,\mathrm{dB}$** at $\mathrm{WNG}=-4.21\,\mathrm{dB}$. Shrinking to an earbud stem ($d=2\,\mathrm{cm}$, $r_F=3.2\,\mathrm{cm}$) crashes WNG to **$-31.82\,\mathrm{dB}$**, requiring Tikhonov constraint damping $\delta\mathbf I_2$ ([E15-05](#e15-05)):

$$\vec w_{\mathrm{reg}}=\mathbf C\bigl(\mathbf C^H\mathbf C+\delta\mathbf I_2\bigr)^{-1}\vec f.\tag{15-18}$$

Converting complex weights into a 2-tap causal real FIR (zero-based channel $m\in\{0,1,2\}$) preserves the broadside plane-wave null across all frequencies ([E15-12](#e15-12)):

$$\begin{aligned}
h_m[1]&=\frac{\operatorname{Im}(w_m)}{\sin\Omega_{\mathrm{tar}}},\qquad
h_m[0]=\operatorname{Re}(w_m)-h_m[1]\cos\Omega_{\mathrm{tar}},
\end{aligned}\tag{15-19}$$

$$y[n]=\sum_{m=0}^{M-1}\bigl(h_m[0]\,x_m[n]+h_m[1]\,x_m[n-1]\bigr).\tag{15-20}$$

![Figure 81: Radial suppression and small-aperture white-noise boundaries of a near-field distance bubble](../figures_en/fig81_nearfield_distance_bubble.png)

##### Neural Distance Bubbles and Bio-Inspired Microstructure Extraction (Sound Bubbles and SonicSieve)

Classical linear three-mic second differencing quickly hits the $d^4$ noise wall on compact wearables. Two spatial-conditioning breakthroughs bypass this barrier using cross-head neural range filtering and passive acoustic microstructures:

- **Sound Bubbles (*Nature Electronics* 2024, [DOI](https://doi.org/10.1038/s41928-024-01276-z))**: Places **6 microphones** across headphone earcups and headband (leveraging an $18\text{--}22\,\mathrm{cm}$ cross-head aperture) to capture spherical-wave complex spectra plus inter-mic IPD and ILD range gradients. A lightweight causal TF-GridNet variant (Frequency-LSTM + strictly causal Time-LSTM) processes `8 ms` blocks (`288`-point Hann window, `192`-point hop) while injecting a programmable radius embedding $r_0 \in \{1.0\,\mathrm{m}, 1.5\,\mathrm{m}, 2.0\,\mathrm{m}\}$ via FiLM. Active inside-bubble speech trains with SNR + complex L1 loss, switching to a silence energy floor when no speaker stands inside the bubble. On embedded CPUs (Raspberry Pi 4B / GAP9), inference takes only **`6.36 ms`** per `8 ms` chunk (locking onto talkers within $r_0$ at `<= 10 ms` compute and `< 20 ms` end-to-end latency), suppressing out-of-bubble noise by up to **`49 dB`**. Its boundary is cross-head aperture dependence and strong early wall reflections creating image sources near $r_0 \pm 0.3\,\mathrm{m}$.
- **SonicSieve (`arXiv:2504.10793`, 2025)**: Targets smartphones that have only 2 microphones and limited free-field aperture. A passive 3D-printed **acoustic microstructure** mounted on a wired mic imprints angle-dependent diffraction notches $H_{\mathrm{micro}}(f,\theta)$, paired with the phone's top reference mic. A lightweight causal **DSENet** (`4 ms` algorithmic latency) injects the desired $30^\circ$ target sector angle via FiLM to decode direction from inter-channel spectral and phase cues. On `8 ms` chunks, it runs in **`4.46 ms`** on Google Pixel 7 CPU (`7.12 ms` on Motorola Edge) and delivers **`+5.0 dB` SI-SDRi**, matching 5–6 mic arrays using only 2 mics. Its failure mode is mechanical orientation drift when the wired mic swings or gets muffled by clothing.

```text
[Sound Bubbles 6-Mic Neural Distance Bubble (Nat. Elec. 2024, 6.36 ms/8 ms)]
6-mic chunk x:[1,6,8ms] -> STFT(288/192) -> X:[1,6,145,T] (IPD + ILD cues)
  -> Causal lightweight TF-GridNet (Freq-LSTM + causal Time-LSTM)
     + radius emb Z_q(r_0 in {1.0,1.5,2.0}m) via FiLM: gamma(Z_q)*H + beta
  -> Complex mask M:[1,2,145,T] -> OLA iSTFT -> 49 dB outside attenuation

[SonicSieve Acoustic Microstructure + Dual-Mic DSENet (4 ms lag, Pixel 7)]
Ch1 (inline+microstructure H_micro) + Ch2 (top ref) -> STFT:[1,4,F,T]
  -> Causal DSENet + 30-deg angle FiLM(gamma, beta) -> mask M -> s_hat
```

> **Hands-On Fault Injection (Micro-Toy `toy12`)**: Run the built-in micro-toy to verify the analytical baseline, inject two classic faults, or run `--mode real` on real speech recordings:
> ```bash
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en                        # Baseline: Bubble SIR=+48.0 dB, Gate=+52.1 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en --mode real            # Real: 5-mic broadband SIR=+24.59 dB, gate=+34.7 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en --break farfield_model # Fault 1: Plane-wave model -> SIR crashes to -1.3 dB
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en --break wrong_embedding # Fault 2: Wrong enrollment -> Gate inverts to -29.1 dB
> ```

**12-Line Core NumPy Micro-Code (Near-Field Distance Bubble + 3D Unit-Sphere Voiceprint Gate):**

```python
import numpy as np

def nearfield_sv(r, mic_x, f=2000.0, c=343.0):
    d = np.sqrt(r**2 + mic_x**2)
    a = (r / d) * np.exp(-1j * 2 * np.pi * f * (d - r) / c)
    return a / np.linalg.norm(a)

mic_x = np.array([-0.16, -0.08, 0.0, 0.08, 0.16])                   # 5-mic 32 cm ULA
a_near, a_far = nearfield_sv(0.35, mic_x), nearfield_sv(5.0, mic_x) # Co-directional 0 deg near/far SVs
R = np.outer(a_far, a_far.conj()) + 1e-3 * np.eye(5)                # Null co-directional 5 m interferer
w = np.linalg.solve(R, a_near); w /= (a_near.conj() @ w)            # MVDR bubble: SIR = +48.0 dB
# Add 3D unit-sphere cosine gate: target cos=0.96 -> 0.996, interferer cos=0.00 -> 0.0025 (+52.1 dB)
e_reg, e_t, e_i = np.array([1.,0.,0.]), np.array([.96,.28,0.]), np.array([0.,.8,.6])
gate = lambda e: 1.0 / (1.0 + np.exp(-12.0 * (float(e @ e_reg) - 0.5)))
print(f"SIR={20*np.log10(abs(w.conj()@a_near)/abs(w.conj()@a_far)):+.1f} dB, g_t={gate(e_t):.3f}, g_i={gate(e_i):.4f}")
```

Companion $16\,\mathrm{kHz}$ controlled distance-bubble WAVs ($3200\,\mathrm{Hz}$ near target vs. $2500\,\mathrm{Hz}$ co-directional far tone; lower volume first): [Near-Field Ref](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) | [Far-Field DSB](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) | [10 cm Distance Bubble ($21.7\,\mathrm{dB}$ Rejection)](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) | [2 cm Regularized Bubble](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav).

- [Co-directional far interferer reference](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav)
- [3-mic near-field mixture observation](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch15/tse_audio/MANIFEST.json).

<a name="sec-15-4"></a>

### 15.4 Four-Stage Diarization Pipeline, DER Lower Bounds, and Multi-Label Evolution

When a meeting has an unknown number of talkers and the system must map **"who spoke when,"** we move from single-target TSE to **Speaker Diarization**.

#### 1. Cornerstone 2: Traditional Four-Stage Diarization Pipeline and Single-Mic TS-VAD

Newcomers often treat diarization as a black box, yet classical modular diarization is a transparent four-stage factory line (see **Fig. 219(b)**):

1. **Voice Activity Detection (VAD)**: Strips long silences and marks active speech regions.
2. **Sliding-Window Speaker Embeddings**: Runs ECAPA-TDNN, ResNet34-LM, or ReDimNet over overlapping $\approx 1.5\,\mathrm{s}$ windows to extract unit-sphere voiceprint vectors.
3. **Unsupervised Clustering**: Groups same-speaker embeddings by cosine or PLDA affinity using **Agglomerative Hierarchical Clustering (AHC)**, **spectral clustering**, or **VBx** (variational Bayes HMM clustering).
4. **Post-Processing and Overlap Handling**: Smooths short glitches, merges tiny fragments, optionally adds overlap detection, and emits a standard **RTTM** timeline (`Spk A | A+B | Spk B`).

![Figure 219: Speaker embedding 3D unit-sphere cosine geometry, Silent Collapse trade-off, and four-stage diarization pipeline](../figures_en/fig219_speaker_embedding_and_diarization_pipe.png)

Figure 219 unifies both cornerstones in one glance. **Panel (a)** illustrates unit-sphere clustering (same speaker $\cos\approx 0.85$ vs. different speaker $\cos\approx 0.1$). Its bottom callout contrasts over-strict thresholds (**Silent Collapse**) against loose thresholds (interferer leakage). **Panel (b)** lays out stages `01` through `04` of the classical pipeline down to the RTTM timeline.

##### Deep Dive into Classical Clustering: AHC, Spectral Clustering, and VBx Variational Bayes HMM

In Stage 3, **AHC** merges embedding clusters bottom-up using average linkage and a fixed stopping threshold, whereas **spectral clustering** estimates cluster count from eigengaps of the normalized graph Laplacian. Both ignore temporal continuity and often emit rapid spurious speaker switches mid-sentence. **VBx** (Variational Bayes HMM clustering of x-vectors) adds first-order Markov smoothing inside a whitened diagonal PLDA space, making it the global clustering engine behind both DiariZen and pyannote 4.0:

1. **Diagonal PLDA Space and High Self-Loop HMM**: Centering, length normalization, and whitening map each segment embedding to $\vec y_t\in\mathbb R^{d_p}$, where each global speaker $s$ carries latent identity $\vec\mu_s\sim\mathcal N(\vec 0,\mathbf I)$, unit within-class covariance $\mathbf I$, and diagonal between-class covariance $\boldsymbol\Phi=\operatorname{diag}(\phi_1,\dots,\phi_{d_p})$. A high self-loop probability $P_{\mathrm{loop}}\in[0.85,0.99]$ discourages rapid fragmentation:

$$p(\vec y_t\mid z_t=s,\vec\mu_s)=\mathcal N\!\big(\vec y_t\mid\boldsymbol\Phi^{1/2}\vec\mu_s,\mathbf I\big),\qquad P(z_t=s'\mid z_{t-1}=s)=P_{\mathrm{loop}}\,\delta_{s,s'}+(1-P_{\mathrm{loop}})\,\pi_{s'}.$$

2. **Variational EM and Physical Meaning of $F_A$ and $F_B$**: Factorizing the approximate posterior as $q(\mathbf Z,\boldsymbol\mu)=q(\mathbf Z)\prod_s q(\vec\mu_s)$ introduces two key hyperparameters. The **acoustic scale $F_A$** (typically $0.2\text{--}0.4$) compensates for statistical correlation across overlapping sliding windows, while the **speaker regularization scale $F_B$** controls the switching and cluster-creation penalty—larger $F_B$ tightens speaker posteriors and drives redundant speaker weights $\pi_s\to 0$ to prune talker count automatically:

$$\mathbf V_s=\Big(\mathbf I+\frac{F_A}{F_B}N_s\boldsymbol\Phi\Big)^{-1},\qquad \vec m_s=\frac{F_A}{F_B}\mathbf V_s\boldsymbol\Phi^{1/2}\sum_{t=1}^{T_{\mathrm{seg}}}\gamma_{t,s}\vec y_t,\qquad N_s=\sum_{t=1}^{T_{\mathrm{seg}}}\gamma_{t,s},$$

$$\ln\tilde L_{t,s}=F_A\!\left(\vec y_t^\top\boldsymbol\Phi^{1/2}\vec m_s-\frac{1}{2}\operatorname{tr}\!\big(\boldsymbol\Phi(\mathbf V_s+\vec m_s\vec m_s^\top)\big)\right),\qquad \gamma_{t,s}=\operatorname{ForwardBackward}\!\big(\ln\tilde{\mathbf L},P_{\mathrm{loop}},\vec\pi\big).$$

Production systems usually initialize $\gamma_{t,s}$ with AHC and run 10–20 VB iterations. Setting $P_{\mathrm{loop}} > 0.99$ erases quick $0.3\text{--}0.5\,\mathrm{s}$ interjections, whereas excessive $F_B$ merges acoustically similar talkers.

#### 2. DER Decomposition and the Hard Single-Label Overlap Floor

Let reference and hypothesis binary activity matrices be $\mathbf R,\mathbf H\in\{0,1\}^{K\times T}$ with frame step $\Delta T$ and speaker index $s=1,\ldots,K$. Notice that **$1\,\mathrm{s}$ of two-talker overlap contributes $2\,\mathrm{s}$ to total reference duration $T_{\mathrm{ref}}$**:

$$\begin{aligned}
N_{\mathrm{ref}}(t)&=\sum_{s=1}^{K}r_{s,t},\qquad
T_{\mathrm{ref}}=\Delta T\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t),
\end{aligned}\tag{15-21}$$

$$\begin{aligned}
E_{\mathrm{miss}}(t)&=\max\bigl(0,\;N_{\mathrm{ref}}(t)-N_{\mathrm{hyp}}(t)\bigr),\qquad
E_{\mathrm{FA}}(t)=\max\bigl(0,\;N_{\mathrm{hyp}}(t)-N_{\mathrm{ref}}(t)\bigr),\\
E_{\mathrm{conf}}^{(\pi)}(t)&=\min\bigl(N_{\mathrm{ref}}(t),N_{\mathrm{hyp}}(t)\bigr)-N_{\mathrm{cor}}^{(\pi)}(t).
\end{aligned}\tag{15-22}$$

Solving optimal permutation $\pi^\star$ via the Hungarian algorithm yields **Diarization Error Rate (DER)**. Because false alarms can stack atop misses, **DER can legitimately exceed $100\%$**—evaluation scripts should never clamp it at $100\%$ (see [E15-06](#e15-06), [E15-08](#e15-08)):

$$\begin{aligned}
\pi^\star&=\arg\max_{\pi\in\mathcal S_K}\sum_{s=1}^{K}\sum_{t=0}^{T-1}r_{s,t}\,h_{\pi(s),t},\qquad
\mathrm{DER}=\frac{\sum_{t=0}^{T-1}\bigl[E_{\mathrm{miss}}(t)+E_{\mathrm{FA}}(t)+E_{\mathrm{conf}}^{(\pi^\star)}(t)\bigr]}{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.
\end{aligned}\tag{15-23}$$

Because Stage 3 assigns at most one label per frame ($N_{\mathrm{hyp}}(t)\le 1$), even flawless VAD and clustering hit an unavoidable overlap miss floor ([E15-07](#e15-07)):

$$\mathrm{DER}_{\mathrm{single}}
\ge\mathrm{DER}_{\min}^{\mathrm{single}}
=\frac{\sum_{t=0}^{T-1}\max\!\bigl(0,\;N_{\mathrm{ref}}(t)-1\bigr)}
{\sum_{t=0}^{T-1}N_{\mathrm{ref}}(t)}.\tag{15-24}$$

#### 3. Breaking the Overlap Floor: EEND-EDA and Single-Mic TS-VAD

- **End-to-End Neural Diarization (EEND / EEND-EDA)**: Multi-label binary cross-entropy with PIT allows simultaneous speakers per frame. **EEND-EDA** (Horiguchi et al. 2022) generates dynamic speaker attractors $\vec a_s$ via an LSTM decoder and stops once existence probability $q_s<0.5$, removing fixed speaker caps ([E15-13](#e15-13)).
- **Single-Mic TS-VAD (Medennikov et al. 2020)**: When pure EEND struggles to scale cleanly to 4–8 speakers, **single-mic TS-VAD** bridges classical clustering and multi-label neural decoding by predicting an independent activity curve $\gamma_{s,\ell}\in(0,1)$ per enrolled participant—letting both curves cross $0.5$ simultaneously on double-talk even from one microphone.

##### Flagship End-to-End and Hybrid Diarization: pyannote 3.1/4.0, DiariZen-s80, and Streaming Sortformer v2

Three production-grade architectures address threshold-free overlap decoding, reverberation robustness, and sub-second online streaming:

1. **pyannote 3.1 to 4.0 (`community-1`, 7-Class Powerset Encoding)**: Within each `10 s` local window (at most $K_{\mathrm{loc}}=3$ local speakers and $M_{\mathrm{ov}}=2$ simultaneous speakers), every valid active subset maps to $\binom{3}{0}+\binom{3}{1}+\binom{3}{2}=7$ mutually exclusive classes via binary matrix $\mathbf M_{\mathrm{pow}}\in\{0,1\}^{7\times 3}$:

$$\mathbf M_{\mathrm{pow}} = \begin{bmatrix}0&0&0\\ 1&0&0\\ 0&1&0\\ 0&0&1\\ 1&1&0\\ 1&0&1\\ 0&1&1\end{bmatrix},\qquad \vec p_{\mathrm{pow}}[t]=\operatorname{Softmax}(\vec o[t]),\qquad \vec a_{\mathrm{soft}}[t]=\mathbf M_{\mathrm{pow}}^\top\vec p_{\mathrm{pow}}[t].$$

   `pyannote/segmentation-3.0` (SincNet + 4-layer BiLSTM, `1.47M` parameters, GPU RTF `< 0.02`) eliminates per-speaker sigmoid threshold tuning via 7-class cross-entropy; `community-1` upgrades cross-window smoothing and global VBx clustering, cutting zero-collar DER from `22.7%` to `19.9%` on AMI-SDM and from `24.5%` to `20.3%` on AliMeeting.
2. **DiariZen-Large-s80 (`arXiv:2505.24111`, `2506.18623`, Multi-Layer WavLM + Structured Pruning + TensorRT Optimization)**: Replaces SincNet with learnable multi-layer **WavLM-Large** fusion feeding a Conformer powerset local segmenter (`~6.1M`), followed by WeSpeaker ResNet34-LM embeddings on solo frames and global VBx. Its core recipe—**fine-tuning on diarization before 80% structured pruning and feature distillation**—avoids pruning away speaker-discriminative heads, compressing WavLM-Large from `316.6M` to **`63.3M`** and compute from `17.8` to **`3.8 GMACs/s`** (`~4x` speedup with near-zero accuracy drop). Exporting the pruned Conformer segmentation graph to **ONNX / TensorRT FP16** with static-batch windowing delivers millisecond edge-GPU inference while maintaining zero-collar offline SOTA: AMI-SDM **`13.9%`**, AliMeeting **`10.8%`**, DIHARD III **`14.5%`**, and VoxConverse **`9.1%`**. Its constraints remain offline windowing and the local 7-class `<= 2`-overlap cap.
3. **Streaming Sortformer v2 (`arXiv:2409.06656`, `2507.18446`, Arrival-Order End-to-End Streaming)**: Standard EEND trained with permutation-invariant loss (PIL) swaps speaker slots across streaming chunks. Sortformer fixes slot ordering permanently by **arrival time of first speech**, optimizing hybrid $\mathcal L_{\mathrm{Sortformer}}=(1-\alpha_{\mathrm{sort}})\mathcal L_{\mathrm{PIL}}+\alpha_{\mathrm{sort}}\mathcal L_{\mathrm{BCE}}(\hat{\mathbf P},\mathbf Y^{\mathrm{sort}})$. Online decoding pairs a **`109M` NEST Fast-Conformer** (`8x` subsampling, `80 ms/frame`, `117M` total) with bounded **AOSC (`188` high-purity arrival-ordered frames)** and a **`188`-frame FIFO queue**:

```text
16 kHz audio stream -> 128-dim Log-Mel (no global CMVN; strictly streaming)
  -> NEST Fast-Conformer encoder (8x subsample, 1 frame = 80 ms)
  -> Current chunk C_t [L_k frames] + Right context R_t [L_r frames]
  -> Concatenate bounded context into Transformer encoder-decoder:
     [ AOSC arrival cache (<=188 fr) | FIFO queue (<=188 fr) | C_t | R_t ]
  -> Emit 4-track arrival-ordered posteriors P_t:[L_k, 4] (2..4 overlaps)
  -> Cache update: push C_t to FIFO; compress overflow + AOSC by solo purity
     u_{t,s} = p_{t,s} * prod_{j!=s}(1 - p_{t,j}), keeping arrival order
```

   Buffering latency obeys $\mathrm{Latency}_{\mathrm{buf}}=(L_k+L_r)\times 80\,\mathrm{ms}$. On an RTX 6000 Ada GPU, the **ultra-low-latency tier ($L_k=3, L_r=1$)** runs at **`0.32 s`** (RTF `0.180`), while the **primary streaming tier ($L_k=6, L_r=7$)** runs at **`1.04 s`** (RTF `0.093`) and achieves **`14.49%` DER** on DIHARD III (`<= 4` speakers). Its hard ceiling is **4 speakers**: on `>= 5`-speaker DIHARD III sessions, DER climbs to **`40.74%–42.22%`**, requiring DiariZen or global clustering for larger roundtables.

![Figure 304: Official pyannote.audio modular diarization pipeline and Sortformer arrival-time hybrid-loss architecture](../figures_en/fig304_paper_pyannote_sortformer.png)

Figure 304 contrasts two diarization paradigms using official paper figures. Panel (a) maps the modular `pyannote.audio` pipeline, while Panel (b) illustrates Sortformer's end-to-end hybrid Sort-Loss and permutation-invariant supervision. Source attribution: Bredin et al., `arXiv:1911.01255` Fig. 1 & Park et al., `arXiv:2409.06656` Fig. 2, CC BY 4.0.

| Architecture | Core Mechanism | Latency and Footprint | Operating Fit and Hard Ceiling |
|---|---|---|---|
| **EEND-STB / EEND-GLA** | Speaker-tracing buffer / local attractors + online global clustering | `1–2 s` chunk streaming; unbounded global talkers | Long online multi-talker streams |
| **pyannote 3.1 / 4.0** | SincNet + BiLSTM + **7-class Powerset** + AHC/VBx | `1.47M` segmenter, GPU RTF `< 0.02` (offline) | Threshold-free baseline; weaker than SSL in heavy reverb |
| **DiariZen-Large-s80** | 80%-pruned WavLM-Large + Conformer powerset + VBx | `63.3M` (`3.8 GMACs/s`) + `6.1M`; TensorRT-ready | Offline high-accuracy archives; local `<= 2`-overlap cap |
| **Streaming Sortformer v2** | **Arrival-order Sort Loss** + 188-frame AOSC + FIFO | `117M`; **`0.32 s / 1.04 s`** streaming (RTF `0.093`) | Live sub-second/second captions; hard cap **`<= 4` talkers** |
| **MC-NSD-MS2S** (§15.5) | MA-MSE memory-denoised embeddings + multichannel MS2S | Offline server cascade | Crowded 4–8 talker multichannel/AV meetings (CHiME, MISP) |

![Figure 176: Overlapped-speech DER lower bound and EEND-EDA dynamic attractor multi-label decoding](../figures_en/fig176_der_overlap_eend_attractors.png)

Figure 176 contrasts both paradigms. In Panel (a), a $10\,\mathrm{s}$ two-talker meeting with $2.0\,\mathrm{s}$ overlap locks hard single-label output to a $2.0/10.4=19.2\%$ floor. In Panel (b), EEND-EDA emits two active attractors $\vec a_1(q_1=0.94)$ and $\vec a_2(q_2=0.89)$, stops at $q_3=0.12<0.5$, and pushes both overlap posteriors past $0.5$.

<a name="sec-15-5"></a>

### 15.5 Multichannel Spatial–Spectral TS-VAD and GSS Beamforming Loop

On heavy double-talk frames, single-mic spectral embeddings often hover indecisively near $\cos\approx 0.45$. With a microphone array, fusing **spatial phase match $c_{s,\ell}^{\mathrm{sp}}$** and **voiceprint cosine $c_{s,\ell}^{\mathrm{emb}}$** via Bayesian log-odds builds a robust multichannel spatial–spectral TS-VAD posterior ([E15-09](#e15-09)):

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)
+\kappa_{\mathrm{emb}}\bigl(c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

**Multichannel Neural TS-VAD and Memory-Aware Sequence Decoding (NSD-MS2S / MC-NSD-MS2S)**

While Bayesian log-odds capture spatial–spectral fusion cleanly, crowded 4–8 speaker conferences (CHiME-7/8 and MISP 2025) rely on **NSD-MS2S** (`arXiv:2305.06071`, `2309.09180`) and its multichannel extension **MC-NSD-MS2S** (`arXiv:2505.16387`) to solve two industrial bottlenecks:

- **MA-MSE Memory-Aware Embedding Denoising**: Standard TS-VAD depends heavily on initial embeddings from first-pass clustering; under 40% far-field overlap, those embeddings absorb bystander crosstalk. NSD-MS2S maintains a learnable cross-corpus speaker prototype bank $\mathbf M_{\mathrm{mem}}\in\mathbb R^{K_{\mathrm{mem}}\times D_{\mathrm{spk}}}$ that queries and purifies noisy initial embeddings before feeding a **multi-speaker sequence-to-sequence (MS2S)** decoder attending across both time and speaker axes.
- **Multichannel Spatial Fusion and MISP 2025 Evidence**: MC-NSD-MS2S injects inter-mic phase differences (IPD) and beamformed spatial features into the acoustic stream; paired with lip cues on MISP 2025 home-meeting data, this family reaches **`8.09%` AVSD DER** and **`11.56%` AVDR cpCER** (`arXiv:2505.13971`). Its limits are offline two-stage latency and potential slot omission if a brief 1–2 s overlapped interjection is missed by initial clustering.

**Guided Source Separation (GSS; Boeddeker et al. 2018)** converts posteriors $\gamma_{c,\ell}$ into spatial MVDR beams, linking [Chapter 5, §5.9](05_beamforming.md#sec-5-9) and [Chapter 8, §8.4](08_speech-separation.md#sec-8-4) cACGMM. Below is the closed-form frame-level teaching model; full time–frequency cACGMM handles even $100\%$ continuous overlap. Two safety locks prevent covariance leakage:

- **Target-exclusive masks $m_{c,\ell}^{\mathrm{tar}}$**: On double-talk with $(\gamma_1,\gamma_2)=(0.85,0.86)$, the target weight drops from $0.85$ to $0.119$, keeping interferers out of target statistics.
- **Silence noise subtraction $\hat{\mathbf R}_{vv}$**: Keeps Souden MVDR from protecting HVAC hum. Skipping subtraction shrinks target power by $-4.08\,\mathrm{dB}$ at $M=4, 0\,\mathrm{dB}$ SNR ([E15-10](#e15-10)).

$$\begin{aligned}
m_{c,\ell}^{\mathrm{tar}}&=\gamma_{c,\ell}\prod_{j\ne c}\bigl(1-\gamma_{j,\ell}\bigr),\qquad
m_{c,\ell}^{\mathrm{int}}=1-\gamma_{c,\ell},\qquad
m_\ell^{\mathrm{sil}}=\prod_{j=1}^{K}\bigl(1-\gamma_{j,\ell}\bigr),
\end{aligned}\tag{15-27}$$

$$\begin{aligned}
\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}
&=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{tar}}},\qquad
\hat{\mathbf R}_{vv}
=\frac{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_\ell^{\mathrm{sil}}},\\
\hat{\mathbf R}_{ss}^{(c)}&=\bigl(\hat{\mathbf R}_{xx,\mathrm{solo}}^{(c)}-\hat{\mathbf R}_{vv}\bigr)_+,\qquad
\hat{\mathbf R}_{nn}^{(c)}=\frac{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}\,\vec x_\ell\vec x_\ell^H}{\sum_{\ell=0}^{T-1}m_{c,\ell}^{\mathrm{int}}}+\frac{\alpha_{\mathrm{dl}}\operatorname{tr}(\hat{\mathbf R}_{nn,0}^{(c)})}{M}\mathbf I_M,
\end{aligned}\tag{15-28}$$

$$\begin{aligned}
\vec w_c&=\frac{\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{ss}^{(c)}\vec e_r}{\operatorname{tr}\bigl[\bigl(\hat{\mathbf R}_{nn}^{(c)}\bigr)^{-1}\hat{\mathbf R}_{ss}^{(c)}\bigr]},\qquad
\hat s_{c,r}[k,\ell]=\vec w_c^H\vec x_\ell.
\end{aligned}\tag{15-29}$$

![Figure 82: DER breakdown, spatial-spectral TS-VAD fusion, and target-exclusive GSS masks on a six-frame overlapping meeting](../figures_en/fig82_diarization_tsvad_gss.png)

Figure 82 walks through a 6-frame overlapping meeting ($T_{\mathrm{ref}}=3.5\,\mathrm{s}$, step $0.5\,\mathrm{s}$):
- **Panel (a)**: Ground truth marks $1.0\,\mathrm{s}$ of two-talker overlap.
- **Panel (b)**: DER compares the single-label floor ($28.6\%$), confused clusters ($57.1\%$), legitimate $>100\%$ over-triggering ($114.3\%$), and spatial–spectral TS-VAD ($0.0\%$).
- **Panel (c)**: Against frame index $\ell$, adding spatial phase lifts both overlap posteriors at $\ell=2,3$ above $0.83$.
- **Panel (d)**: Exclusive masks $m_{\mathrm{tar}}$ suppress overlap frames $\ell=2,3$ so solo frames $\ell=0,1$ dominate target statistics.

<a name="sec-15-6"></a>

### 15.6 Visual Lip-ROI, Text-Generative TSE, and Four-Modality Synthesis

#### 1. Cornerstone 3: Visual Lip-ROI Feature Extraction Pipeline

Audio–visual front-ends (Looking to Listen, MuSE, AV-SepFormer, AV-TF-GridNet) never feed full raw HD video frames into a speech extractor—background motion and lighting flicker are pure nuisance. Production pipelines follow three standardized **Lip ROI** stages:

1. **Face detection and tracking**: Detect the target face across $25\text{--}30\,\mathrm{fps}$ frames and maintain consistent track IDs.
2. **Lip Region-of-Interest (ROI) alignment and cropping**: Use facial landmarks (mouth corners and lip midpoints) to affinely align and crop a tight mouth patch (typically $88\times 88$ grayscale or RGB).
3. **Spatiotemporal visual encoding**: Pass the crop stack through a **3D convolution** to capture 3–5 frame lip-opening velocity, followed by a lightweight **ResNet-18** and temporal convolutional network (V-TCN). This yields frame-wise visual embeddings $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$, injected into the audio backbone via §15.2 cross-attention Eq. (15-3) or time-varying FiLM.

#### 2. Heterogeneous Frame Rates, $+120\,\mathrm{ms}$ Onset Clipping, and Occlusion Fallback

Audio STFT hops often run at $H_{\mathrm{a}}=16\,\mathrm{ms}$ ($62.5\,\mathrm{Hz}$), while cameras run at $25\,\mathrm{fps}$ ($T_{\mathrm{v}}=40\,\mathrm{ms}$) with ISP and USB pipeline lag $\Delta t_{\mathrm{av}}=+60\text{--}+150\,\mathrm{ms}$. At audio frame center $t_{\mathrm{a}}[\ell]=(\ell+0.5)H_{\mathrm{a}}$, a causal system sees only the latest arrived video frame $m[\ell]$:

$$\begin{gathered}
t_{\mathrm{a}}[\ell]=\bigl(\ell+0.5\bigr)H_{\mathrm{a}},\qquad
m[\ell]=\left\lfloor\frac{t_{\mathrm{a}}[\ell]-\Delta t_{\mathrm{av}}}{T_{\mathrm{v}}}-\frac{1}{2}\right\rfloor,\qquad
\mathrm{valid}[\ell]=\mathbf{1}\{m[\ell]\ge0\}.
\end{gathered}\tag{15-30}$$

Right as a word-initial unvoiced fricative ($L_{\mathrm{cons}}$ frames, $\approx 100\text{--}160\,\mathrm{ms}$) begins, a lagged camera still reports closed lips, clipping fraction $R_{\mathrm{clip}}$ of the consonant ([E15-11](#e15-11)):

$$R_{\mathrm{clip}}=\frac{1}{L_{\mathrm{cons}}}
\sum_{\ell=\ell_0}^{\ell_0+L_{\mathrm{cons}}-1}
\mathbf{1}\!\Bigl\{m[\ell]<0\ \mathrm{or}\ \bigl(m[\ell]+0.5\bigr)T_{\mathrm{v}}<t_{\mathrm{onset}}\Bigr\}.\tag{15-31}$$

**Controlled AV-Lag Mechanism Demo ($160\,\mathrm{ms}$ Lag Clipping Word Onsets):**

| Controlled Mechanism Clip | Visual Gate State | $1.50\text{--}1.66\,\mathrm{s}$ Onset Energy | Listening Impression |
|---|---|---:|---|
| 1. [Zero-Lag Clean Mechanism Demo](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Synchronized visual gate | **$0.00\,\mathrm{dB}$** (baseline) | Crisp initial consonant and smooth attack at $1.50\,\mathrm{s}$ |
| 2. [160 ms Lagged Visual Gate Demo](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | Camera delayed by $160\,\mathrm{ms}$ | **$-21.94\,\mathrm{dB}$** | Late gate opening audibly chops off the first syllable onset |

When a coffee mug or head turn hides the lips, blend audio–visual mask $M_{\mathrm{av}}$ smoothly back to audio-only mask $M_{\mathrm{audio}}$ using per-frame visual confidence $\alpha_\ell\in[0,1]$ (log-odds form in [E15-15](#e15-15)):

$$M_{\mathrm{fused}}[k,\ell]=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].\tag{15-32}$$

![Figure 83: Heterogeneous audio-visual frame mapping, camera-lag onset clipping, and occlusion confidence fallback](../figures_en/fig83_av_asynchrony_occlusion.png)

Figure 83 confirms all three guards:
- **Panel (a)**: Audio index $\ell$ maps to the latest arrived video frame, leaving the first 9 frames blind under $+120\,\mathrm{ms}$ lag.
- **Panel (b)**: A $+120\,\mathrm{ms}$ lag clips $100\%$ of a $128\,\mathrm{ms}$ onset consonant. Align streams with a calibrated audio FIFO, or let audio lead onsets in ultra-low-latency gear.
- **Panel (c)**: Across occluded frames $\ell=6\text{--}9$, ungated AV (red) crashes to $0.04$ while confidence gating (blue) holds steady at $0.74\text{--}0.78$.

##### Causal Streaming Audio-Visual TSE and Occlusion Retention (Falcon / AV-TF-GridNet / MoMuSE)

High-accuracy offline AV-TSE models such as **AV-TF-GridNet** (`arXiv:2310.19644`, 3D-Conv + ResNet-18 lip encoder with TF-GridNet) incur heavy compute and struggle with low-latency streaming; meanwhile, real video calls suffer from **side profiles, cup/mask lip occlusion, out-of-frame turns, and AV clock drift**. Two recent advances resolve both bottlenecks:

- **Falcon (NeurIPS 2026, `arXiv:2610.32749`)**: Uses chunked causal STFT and a **single-pass multi-scale time-frequency encoder–decoder** to avoid stacked recurrent delay, trained with a zero-inference-cost **encoder-space speaker contrastive loss** that separates target and near-field interferer embeddings in latent space. Compared to causal AV-TF-GridNet, Falcon trims parameters by **`91.9%`** down to **`~0.5M`**, cuts compute by **`20.2x`**, and lowers GPU latency by **`11.1x`** to **`~51.3 ms`**. Its companion **RealSSA** benchmark (1–5 near-field plus 10–15 far-field interferers across simulated and real recordings) validates streaming robustness outside clean two-speaker studio mixtures.
- **Occlusion Retention and MoMuSE (`arXiv:2412.08247`)**: Whenever lips turn away or disappear behind a cup, pure visual gating drops target speech. **MoMuSE** accumulates an online exponential-momentum speaker embedding $\vec m_t = \alpha_{\mathrm{mem}}\vec m_{t-1} + (1-\alpha_{\mathrm{mem}})\vec e_t$ during visually confident frames so the audio extractor seamlessly retains target lock across occlusions. Long-form deployments pair this momentum memory with online AV drift calibration and `150–250 ms` hangover smoothing to prevent brief head turns from muting speech.

![Figure 290: Sound Bubbles 8 ms distance-bubble extraction and Falcon single-pass causal audio-visual TSE architectures](../figures_en/fig290_sound_bubbles_and_falcon_arch.png)

Figure 290 is independently redrawn from Chen et al. (*Nature Electronics* 2024) and Falcon (`arXiv:2610.32749`). Panel (a) summarizes the 6-mic `8 ms` Sound Bubbles radius-FiLM pipeline from §15.3, while Panel (b) details Falcon's single-pass causal AV backbone with contrastive loss and MoMuSE occlusion retention.

##### Text and Open-Vocabulary Semantic TSE: AudioSep, CLAPSep, FlowSep, and FlowTSE

When a user specifies a sound source via natural language (such as `"female speech"` or `"dog barking"`) instead of enrolled speech, extraction enters the **fourth modality—text and open-semantic conditioning**:

- **AudioSep (ICLR 2024, `arXiv:2308.04437`) and CLAPSep (`arXiv:2402.17455`)**: AudioSep encodes queries via a frozen 512-dim LAION-CLAP text encoder and modulates a 30-layer ResUNet via FiLM to predict magnitude masks and phase residuals. Trained on **`14,100` hours** of multimodal audio, it reaches `7.03 dB` SI-SDRi (`6.45 dB` SI-SDR / `7.68 dB` SDRi) on AudioCaps and `4.84 dB` SI-SDR / `6.51 dB` SDRi on Clotho. **CLAPSep** reuses CLAP audio and text priors at lower compute and supports compound **positive-keep plus negative-suppress** prompts.
- **FlowSep (ICASSP 2025, `arXiv:2409.07614`) and FlowTSE (`arXiv:2505.14465`)**: Bring conditional flow matching (CFM) to target extraction. FlowSep decodes language-queried sources along straight rectified-flow trajectories, while **FlowTSE** trains a 22-layer DiT (`16` heads, $D=1024$) conditioned on mixture and enrollment 100-bin log-mel spectrograms and feeds the generated mel together with the **mixture complex STFT into a phase-conditioned Vocos vocoder**—lifting generative TSE waveform SI-SDR on Libri2Mix from **`-25.64 dB`** (phase-blind vocoder) to **`+10.81 dB`**. Two boundaries remain: pure text cannot distinguish two speakers sharing the same semantic label (e.g., two male talkers), and generative extractors risk phoneme hallucination below `-10 dB` SIR with heavier offline compute.

```text
[Path 1: Falcon Causal Streaming AV-TSE (~0.5M, ~51.3 ms, Contrastive Loss)]
Causal lip video V:[B,T_v,..] -> light causal visual enc -> aligned V_t
Audio x -> causal STFT -> single-pass multi-scale TF enc -> fuse -> y_hat
                            |-> [train-only, 0 infer cost] contrastive loss
                            +-> [occlusion fallback] MoMuSE momentum m_t

[Path 2: FlowTSE Flow Matching + Phase Vocos (SI-SDR -25.64 -> +10.81 dB)]
Enroll Mel M_e + Mix Mel M_x + noise z_0 -> 22-layer DiT v_theta (AdaLN t)
  -> Euler ODE -> clean target Mel M_hat_s:[B,T_x,100]
  -> [Phase-Conditioned Vocos(M_hat_s, raw mix X_complex)] -> 24 kHz y_hat
```

##### Main Clinic G12: FlowSep Official Text-Conditioned Pairs and LOCATA Task 2 Blind Contrast (5 WAV + 5 WebP)

Below is the **G12 zero-oracle real-audio main clinic** ($16\,\mathrm{kHz}$, shared export gain `1.7825`), pairing official FlowSep / AudioSep multi-event text extraction clips with LOCATA Task 2 physical-room dual-talker blind separation streams (full metadata in the [real-audio metrics ledger](../assets/real_audio_clinic_v3/MANIFEST.json)):

| Main Clinic G12 Track | Source Tier and Algorithm | Duration / RMS (dBFS) | Measured Metrics and Listening Notes |
|---|---|---:|---|
| 1. [FlowSep Official Real Multi-Event Mix](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_mix.wav) | Official demo authentic mixture | `5.0 s` / `-14.74` | SRMR clarity **`1.59 dB`** across overlapping real sound events |
| 2. [FlowSep Text-Conditioned Target Output](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_target.wav) | FlowSep rectified-flow text query | `5.0 s` / `-32.07` | SRMR jumps to **`4.36 dB`** (`+2.77 dB`), demonstrating genuine neural extraction and mild residuals |
| 3. [FlowSep Official Target Reference](../assets/real_audio_clinic_v3/audio/g12_flowsep_demo_contrast.wav) | Paired official reference (audit contrast) | `5.0 s` / `-25.18` | SRMR **`8.34 dB`**, establishing an authentic fidelity ceiling |
| 4. [LOCATA T2 Blind Target Stream](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_target.wav) | LOCATA Task 2 4-mic blind AuxIVA (0 oracle) | `4.5 s` / **`-20.48`** | Target talker stream extracted blindly in real room reverb (`-25.50 dBFS` pre-export) |
| 5. [LOCATA T2 Blind Non-Target Contrast](../assets/real_audio_clinic_v3/audio/g12_real_mix_blind_nontarget.wav) | Complementary non-target stream | `4.5 s` / **`-23.27`** | **`2.79 dB`** below target (`-28.29 dBFS` pre-export), providing a direct spatial target/interferer contrast |

![G12 Clip 1: FlowSep official real multi-event mixture waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_mix.webp)

![G12 Clip 2: FlowSep text-conditioned target extraction (SRMR 4.36 dB) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_target.webp)

![G12 Clip 3: FlowSep official paired target reference (SRMR 8.34 dB) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g12_flowsep_demo_contrast.webp)

![G12 Clip 4: LOCATA Task 2 real dual-talker blind target stream (-20.48 dBFS) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g12_real_mix_blind_target.webp)

![G12 Clip 5: LOCATA Task 2 complementary non-target interferer stream (-23.27 dBFS) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g12_real_mix_blind_nontarget.webp)

#### 3. Complementary Four-Modality Synthesis (Voiceprint + Distance Bubble + Lip ROI + Text Semantics)

| Conditioning Cue | Physical or Semantic Lever and Models | Killer Strength | Blind Spot | Best Engineering Partner |
|---|---|---|---|---|
| **1. Enrolled Voiceprint** (§15.2) | Unit-sphere cosine + FiLM/cross-attn + dual-state loss (WeSep, TEA-PSE 3.0, CIENet) | Immune to co-directional occlusion; works on 1 mic | Similar voices, short clips, crosstalk enrollment ([E15-14](#e15-14)) | Spatial anchor + exclusive enrollment pooling |
| **2. Spatial Geometry & Distance Bubble** (§15.3) | Near-field curvature + IPD/ILD or microstructures (Sound Bubbles, SonicSieve) | Zero enrollment; splits co-directional $0^\circ$ talkers at `<= 10 ms` | Small-aperture $\mathrm{WNG}\propto d^4$ drop; hard-wall early reflections | First-order low-band beam or voiceprint/bone sensor |
| **3. Visual Lip ROI** (§15.6) | Lip ROI + 3D-CNN/ResNet + causal multi-scale fusion (Falcon, MoMuSE) | Completely immune to reverb and acoustic crosstalk | Mugs, side profiles, $+120\,\mathrm{ms}$ camera-lag clipping | Audio FIFO + Eq. (15-32) fallback + MoMuSE momentum |
| **4. Text & Open Semantics** (§15.6) | CLAP embeddings + rectified flow matching (AudioSep, CLAPSep, FlowSep, FlowTSE) | Zero enrollment for arbitrary classes; positive/negative prompts | Cannot split two talkers sharing a label; low-SIR hallucination | Combine with voiceprint/spatial anchors; light discriminative edge models |

![Figure 260: Unified four-modality target speaker extraction fusion framework across voiceprint, distance, visual, and text cues](../figures_en/fig260_four_modality_tse_fusion_flow.png)

Figure 260 unifies voiceprint, near-field distance-bubble, lip-ROI, and text cues inside one extraction architecture. Conditioned features enter discriminative or generative FlowTSE backbones through Concat, FiLM, or cross-attention under a dual-state silence-aware loss.

<a name="sec-15-7"></a>

### 15.7 Meeting Transcription Architectures, Benchmarks, and Full-Duplex Speech LLM Front-Ends `[★★ Advanced]`

Multi-speaker meeting transcription follows three architectures (Fig. 115(b)): **modular cascades (`TS-VAD → GSS → single-talker ASR`)**, **Serialized Output Training (`SOT`, inserting `<sc>` speaker-change tokens)**, and **diarization-conditioned LLMs (`DiCoW / SE-DiCoW`, driving Whisper via frame-level four-state masks)**. Standardized scoring uses `cpWER` and `tcpWER` ([Chapter 11, §11.2](11_selection-guide.md#sec-11-2)). A **10-word ledger** shows why speaker attribution mistakes hurt twice: if Speaker A says 6 words and Speaker B says 4, recognizing every word cleanly yet assigning 3 of A's words to B counts 3 deletions on A and 3 insertions on B, spiking to **$60\%$ `cpWER`**.

**DiCoW v3.3 and SE-DiCoW: STNO Four-State Masks and FDDT-Conditioned Whisper Data Flow**

On single-mic far-field recordings (SDM), multichannel GSS is unavailable, whereas SOT risks weakening pretrained Whisper language priors and drifting timestamps. **DiCoW v3.3** (`arXiv:2501.00114`, *CSL* 2026) and **SE-DiCoW** (`arXiv:2601.19194`, ICASSP 2026) eliminate external speaker embeddings by mapping upstream diarization posteriors $p_{t,j}\in[0,1]$ (aligned to Whisper's 50 Hz / 20 ms encoder rate) into four mutually exclusive **STNO** probabilities for target speaker $k$—Silence $S_t$, Target-solo $T_t$, Overlap $O_t$, and Non-target $N_t$:

$$\begin{aligned}
S_t &= \prod_{j=1}^{S}(1-p_{t,j}), &
T_t &= p_{t,k}\prod_{j\ne k}(1-p_{t,j}),\\
O_t &= p_{t,k}\!\left(1-\prod_{j\ne k}(1-p_{t,j})\right), &
N_t &= (1-p_{t,k})\!\left(1-\prod_{j\ne k}(1-p_{t,j})\right),
\end{aligned}$$

which identically sum to $S_t+T_t+O_t+N_t \equiv 1$. Every Whisper encoder layer $l$ applies **FDDT (Frame-level Diarization-Dependent Transformation)** to hidden state $\vec z_t^l\in\mathbb R^d$:

$$\hat{\vec z}_t^l = (\mathbf W_S^l\vec z_t^l+\vec b_S^l)\,S_t + (\mathbf W_T^l\vec z_t^l+\vec b_T^l)\,T_t + (\mathbf W_N^l\vec z_t^l+\vec b_N^l)\,N_t + (\mathbf W_O^l\vec z_t^l+\vec b_O^l)\,O_t.$$

Initializing $\mathbf W_T^l=\mathbf I_d,\ \vec b_T^l=\vec 0$ preserves native Whisper representations on target-solo frames, while zero-initializing $\mathbf W_S^l,\mathbf W_N^l$ suppresses silence and interferers (paired with decoder QKb negative bias against hallucination). When an entire window is overlapped ($O_t\approx 1$), **SE-DiCoW** automatically crops the highest-purity solo segment ($T_t\approx 1$) of speaker $k$ from the same meeting as a **self-enrollment feature $\mathbf E_{\mathrm{self}}$** injected via cross-attention, slashing Libri3Mix three-talker error by **`> 70%`** over base DiCoW.

```text
16 kHz meeting audio -> Diarization (DiariZen / Sortformer) -> probs p_{t,j}
                           |-> Build target-k STNO mask:[B, 1500, 4]
                           |-> [SE-DiCoW] crop purest solo span -> E_self
30 s Log-Mel [128,3000] -> Whisper 2xConv1d (50 Hz, T=1500) -> Enc layer l:
  1) FDDT affine: z_hat^l = sum_{c in {S,T,N,O}} (W_c^l z^l + b_c^l)*c_t
  2) [SE-DiCoW] CrossAttn(Q=z_hat^l, K=E_self, V=E_self) -> resolve full O_t
  3) Native Whisper Transformer Self-Attention + FFN
  -> Whisper Decoder (QKb suppresses N_t) -> timestamped text -> tcpWER
```

![Figure 261: End-to-end meeting pipeline linking DiariZen and Sortformer v2 diarization with SE-DiCoW target-conditioned transcription](../figures_en/fig261_diarization_sedicow_meeting_flow.png)

Figure 261 links modern diarization front-ends, STNO four-state masks, and FDDT-conditioned transcription into one meeting loop. Frame probabilities feed layerwise Whisper FDDT transforms alongside optional multichannel GSS and SE-DiCoW self-enrollment to cut overlap crosstalk.

**Unified Meeting Benchmark Comparison (AMI / AliMeeting / NOTSOFAR-1 / CHiME-8 / MISP)**

Fair cross-system evaluation separates **DER (`0 s` collar with overlap)** from **cpWER / tcpWER (`5 s` collar with matched ASR backbone)**:

| Benchmark | Capture Setup and Acoustic Stress | Metric Protocol | Representative Systems and Reported Scores (through 2026-12-25) |
|---|---|---|---|
| **AMI (SDM / MDM)** | 8-mic UCA + single distant mic, 4-person meetings | DER (`0 s` collar) / tcpWER (`5 s`) | Diarization: pyannote 3.1 `22.4%` → `community-1` `19.9%` → **DiariZen-s80 `13.9%`**; ASR (Whisper-large-v3-turbo): mask baseline `52.8%` → DiCoW v3.3 `18.7%` → **SE-DiCoW `18.5%`** |
| **AliMeeting (Far)** | 8-mic UCA Mandarin meetings (`~40%–42%` overlap) | DER (`0 s` collar) | pyannote 3.1 `24.4%` → `community-1` `20.3%` → **DiariZen-Large-s80 `10.8%`** (8-ch TS-VAD pipelines reach `~3%–5%`) |
| **NOTSOFAR-1** | 7-mic UCA + commercial single mics, 4–8 talkers | tcpWER (`5 s` collar) | Single-ch Small-SC: baseline `61.6%` → DiCoW v3.3 `26.6%` → **SE-DiCoW `26.2%`**; multi-ch Eval: baseline `41.4%` → **USTC-NERCSLIP cascade `10.8%–22.2%`** |
| **CHiME-8 DASR** | 4 heterogeneous arrays (no hardcoded geometry) | Eval Macro tcpWER (`5 s`) | Multi-device cascade winner **STCON `20.24% / 19.86%`** (Dev `21.3%`); multi-system voting cuts error further |
| **MISP 2025** | 6-mic linear array + multi-view cameras (home) | AVSD DER / AVDR cpCER | Multichannel AV **MC-NSD-MS2S** family reaches **`8.09%` AVSD DER** and **`11.56%` AVDR cpCER** (`2505.13971`) |
| **DIHARD III / VoxConverse** | 11 hard domains (1–9 spk) / in-the-wild (1–21 spk) | DER (`0 s` collar) | Offline **DiariZen-s80**: DIHARD III **`14.5%`**, VoxConverse **`9.1%`**; online **Streaming Sortformer v2** (`1.04 s`): DIHARD III `<= 4` spk **`14.49%`** (`>= 5` spk `40.74%–42.22%`) |
| **CHiME-9 MCoRec** | 8 talkers in 4 parallel room groups (up to `100%` overlap + 360-deg video) | AVSD + grouping + tcpWER | Stress-tests 360-deg visual + spatial grouping beyond local `<= 2`-overlap caps (`2510.23276`) |

![Figure 291: Architectural triad of DiariZen-Large-s80, Streaming Sortformer v2, and SE-DiCoW STNO+FDDT](../figures_en/fig291_diarizen_sortformer_dicow_arch.png)

Figure 291 is independently redrawn from Han et al. (2025), Park et al. (2025), and Polok et al. (2026). Panels (a)–(c) contrast pruned-WavLM offline diarization, AOSC/FIFO sub-second streaming, and STNO/FDDT self-enrolled Whisper transcription.

<a id="same-meetings-transcript-scoring"></a>

On NOTSOFAR-1 dev-set-2, BUT/JHU's multichannel `Diarization + GSS + Whisper Medium` reaches `29.6%` tcpWER, beating `FDDT + Whisper Large` (`33.2%`). Offline scoring across three overlapped far-field slices of AMI ES2011a ($48.21\,\mathrm{s}$, $150$ reference words) underscores why both spatial enhancement and activity segmentation matter (the top three rows share Whisper Tiny to isolate GSS and segmentation gains, whereas the bottom two use larger backbones and oracle activity, so compare RTF and model size alongside cpWER):

| Offline Pipeline | Ins / Del / Sub | cpWER | Compute Time (s) | RTF |
|---|---:|---:|---:|---:|
| Raw 1-mic segmented → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| 2-mic GSS segmented → Whisper Tiny | 12 / 15 / 38 | **43.3%** | 32.64 | 0.68 |
| 2-mic GSS unsegmented full clip → Whisper Tiny | 103 / 14 / 41 | **105.3%** | 24.76 | 0.51 |
| 1-mic ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| 1-mic DiCoW v3.3 (oracle activity) | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

Choose `DiariZen/MC-NSD-MS2S + WPE + GSS + single-talker ASR` whenever you need playable per-speaker audio, custom hotwords, or calibrated multi-mic arrays. Weigh `DiariZen + SE-DiCoW` on single-mic far-field audio when compute headroom accommodates 30 s chunked Whisper decoding.

**Full-Duplex and Spatially Native Speech LLM Front-Ends (Moshi / Qwen3–3.8-Omni / Freeze-Omni / Spatial-AST / BAT)**

Between 2024 and 2026, voice interaction shifted from half-duplex cascades (`VAD → ASR → text LLM → TTS`, `1.5–4.0 s` turn latency) to **native full-duplex and spatial Speech LLMs**. Flagship systems include **Moshi** (`arXiv:2410.00037`, 12.5 Hz / `80 ms` Mimi neural codec with three parallel streams, `160 ms` theoretical / `~200 ms` L4 GPU latency), **Qwen2.5 / Qwen3 / Qwen3.5–3.8-Omni** (`arXiv:2503.20215`, `2509.17765`, `2604.15804`, `2609.25611`, Thinker-Talker dual tracks with TMRoPE and sliding DiT, **`234 ms`** theoretical Qwen3-Omni first-packet latency), **Freeze-Omni** (`arXiv:2411.00774`, frozen text LLM plus chunk-level dialogue-state head, `~745 ms` experimental), **StepAudio 3 Realtime** (`arXiv:2609.14005`, think-while-speaking), **LLaMA-Omni 2** (`arXiv:2505.02625`, `0.5B–14B`), and 3D spatial reasoning models such as **Spatial-AST** and **BAT**. This paradigm imposes five disruptive demands on microphone-array front-ends:

1. **Millisecond Full-Duplex Barge-In State Machine**: Because the agent speaks expressively (laughs, sighs, prosody) while listening continuously, even `100 ms` of `-20 dB` residual playback echo triggers a **self-interruption loop**. Hardware-clock-locked **WebRTC AEC3** plus light nonlinear RES (Align-ULCNet `2410.13620` / EchoFree `2508.06271`) feeds an ultra-light acoustic VAD (**TEN-VAD**, `306 KiB`, `RTF < 0.015`) guarded by an **Echo Guard dynamic threshold** that raises trigger height during `AGENT_SPEAKING` based on reference energy $E_{\mathrm{ref}}[\ell]$ and estimated $\widehat{\mathrm{ERLE}}[\ell]$:

$$\theta_{\mathrm{vad}}^{\mathrm{eff}}[\ell] = \mathrm{clip}\!\Big(\theta_0 + \kappa_{\mathrm{eg}}\cdot\max\!\big(0,\,E_{\mathrm{ref}}[\ell]-E_{\mathrm{ref,min}}-\widehat{\mathrm{ERLE}}[\ell]\big) + \kappa_{\mathrm{dt}}\cdot\mathbb{I}(\mathrm{ERL}_{\mathrm{low}}),\,\theta_0,\,0.95\Big).$$

Suspected barge-in ducks playback by `6 dB` during a `150–300 ms` grace window while a lightweight semantic turn detector (Pipecat **Smart Turn v3** ONNX or LiveKit Turn Detector) distinguishes backchannels (`Keep`) from true interruptions (`Yield`). Upon `Yield`, the client flushes its local speaker ring buffer in **`< 20 ms`** and sends `response.cancel` asynchronously.

2. **Protecting Neural Audio Codec Tokens Against Aggressive Single-Channel Denoising**: **Mimi**, **EnCodec**, and **Qwen Audio Tokenizer** quantize waveforms into discrete acoustic tokens that carry laughter, breaths, timbre, and intonation. Heavy single-channel spectral subtraction or hard noise gates strip onset consonants and distort token distributions. Front-ends therefore rely on **linear multi-mic beamforming + gentle residual suppression + Observation Adding (OA) floor `0.10–0.16`** to keep paralinguistic cues intact.

3. **Passing Spatial Azimuth and Range Metadata to Spatial Audio LLMs (Spatial-AST / BAT)**: Collapsing an array into one mono channel discards hard-won 3D geometry. For **Spatial-AST**, **BAT**, and spatial reasoning aligned with DCASE 3D SELD / **SAID** (`arXiv:2609.31492`), the array should deliver both a high-fidelity near-field target stream (using Sound Bubbles or angular sectors to reject a 3 m television or bystander) and structured spatial metadata (estimated azimuth $\hat\theta$, elevation $\hat\phi$, distance $\hat r$, and speaker track ID).

4. **End-to-End Streaming Latency Budget (Target Mouth-to-Ear TTFA `200–350 ms`)**: Transport uses **WebRTC UDP + 20 ms Opus frames + PLC/FEC** instead of TCP WebSocket (which suffers head-of-line stalls). Hardware audio capture requires synchronous DAC loopback reference and high-AOP ($\ge 130\,\mathrm{dB\ SPL}$) MEMS mics, benchmarked via Full-Duplex-Bench (`arXiv:2503.04721`, `2507.23159`) on stop latency, TTFA, and Yield/Keep accuracy.

5. **Five-Stage Full-Duplex Hardware Front-End and Anti-Self-Barge-In Loop**:

```text
[5-Stage Full-Duplex Front-End & Barge-In Loop (Target TTFA 200-350 ms)]
(1) Sync capture + AEC3 + linear beam/bubble (12-20 ms) -> high-AOP + Ref
(2) Edge TEN-VAD (306 KiB, RTF<0.015) + light RES/OA 0.10-0.16 (10-16 ms)
(3) Echo Guard theta_vad^eff + Smart Turn v3 (15-40 ms overlapped compute)
    |-- Backchannel / cough / echo (Keep) -> continue playback normally
    +-- True barge-in (Yield) -> flush RingBuffer <20 ms + response.cancel
(4) WebRTC UDP (Opus 20 ms + PLC/FEC) + spatial (theta, phi, r) (20-60 ms)
(5) Speech LLM first packet + streaming synthesis (120-220 ms) -> speaker
```

| Flagship Full-Duplex Model | Architecture and Audio Codec | Reported First-Packet Latency | Barge-In Mechanism and Front-End Constraint |
|---|---|---|---|
| **Moshi** (`2410.00037`) | 7B Temporal+Depth Transformer (3 streams); **Mimi** `80 ms` codec | **`160 ms`** theoretical; **`~200 ms`** on L4 | Native overlapping dual-stream; speakerphone requires client AEC3 + OA fidelity |
| **Qwen3–3.8-Omni** (`2509.17765` / `2609.25611`) | **Thinker-Talker** + TMRoPE + causal ConvNet / sliding DiT | **`234 ms`** Qwen3-Omni theoretical | Continuous multimodal listening in Thinker with instant Talker interruption |
| **Freeze-Omni** (`2411.00774`) | Frozen text LLM + 3-stage prefix tuning + **chunk state head** | **`~745 ms`** lab (`~1.2 s` deployed) | Chunk-level head predicts listen/interrupt states while preserving text IQ |
| **StepAudio 3 Realtime** (`2609.14005`) | **Think-While-Speaking** parallel reasoning and vocalization | Real-time low latency (FD-Bench `98.9`) | Evaluates incoming interruptions and context continuously while speaking |
| **LLaMA-Omni 2** (`2505.02625`) | Speech encoder + adapter + `0.5B–14B` LLM + streaming decoder | v1 `226–346 ms`; v2 **`540–580 ms`** | Streams speech alongside text; barge-in relies on front-end VAD + cancel frame |

![Figure 292: Three-track hardware front-end interface and TTFA latency breakdown for full-duplex and spatially native Speech LLMs](../figures_en/fig292_fullduplex_speech_llm_interface.png)

Figure 292 is independently redrawn from studies on Moshi, Qwen3-Omni, Freeze-Omni, and Spatial-AST. Panel (a) separates fidelity audio, barge-in control, and spatial-metadata tracks, while Panel (b) compares end-to-end TTFA budgets against half-duplex cascades.

**Main Clinic G15: Full-Duplex Dense Double-Talk Anti-Self-Barge-In and OA-Floor Contrast (3 WAV + 3 WebP)**

Audition **Main Clinic G15** (Microsoft AEC-Challenge ICASSP 2022 dense real double-talk, `6.0 s`, $16\,\mathrm{kHz}$, shared export gain `1.4011`, zero oracle; full ledger in [real-audio metrics manifest](../assets/real_audio_clinic_v3/MANIFEST.json)). Compare raw mic capture against blind `160 ms` PBFDAF AEC (blind lag `3415` samples, blind DTD throttling `44.5%`, blind ERLE `2.56 dB`) paired with energy/spectral-flatness gating and **`0.16` OA floor** versus an **over-aggressive `0.02` hard gate**:

| Main Clinic G15 Track | Front-End Configuration and Floor | RMS (dBFS) | Active Retention | Listening and Codec Token Impact |
|---|---|---:|---:|---|
| 1. [G15-1 Raw Mic Without AEC](../assets/real_audio_clinic_v3/audio/g15_fullduplex_raw_mic.wav) | Unprocessed mic (`30.0%` far-end active) | `-19.76` | — | Uncancelled playback dominates mic input, causing self-barge-in loops |
| 2. [G15-2 Blind AEC + Flatness Gate + OA `0.16`](../assets/real_audio_clinic_v3/audio/g15_aec_plus_oa_bargein_gate.wav) | Blind `160 ms` AEC + 10-frame hangover + **`0.16` OA floor** | `-21.38` | **`56.3%`** | Suppresses echo while preserving vocal harmonics, onsets, and paralinguistics |
| 3. [G15-3 Over-Aggressive Hard Gate (`0.02` Floor)](../assets/real_audio_clinic_v3/audio/g15_over_aggressive_gate_hurt.wav) | Same linear AEC + 2-frame hangover + **`0.02` floor** | `-21.96` | **`37.4%`** | Silences noise floor but cuts active retention by ~19 points, clipping onsets and breaths |

![G15 Clip 1: Raw full-duplex double-talk mic without AEC waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_fullduplex_raw_mic.webp)

![G15 Clip 2: Blind 160 ms AEC + flatness anti-self-barge-in gate + 0.16 OA floor (56.3% active) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_aec_plus_oa_bargein_gate.webp)

![G15 Clip 3: Over-aggressive 0.02 hard gate clipping onsets (37.4% active) waveform and spectrogram](../assets/real_audio_clinic_v3/plots/g15_over_aggressive_gate_hurt.webp)

<a name="sec-15-8"></a>

### 15.8 Engineering Troubleshooting and Selection Checklist

Pair this table with the book-wide architecture decision tree in [Chapter 11, §11.2 Fig. 108](11_selection-guide.md#sec-11-2) during live debugging:

| Field Symptom | Likely Root Cause | Quantitative Check and Fix |
|---|---|---|
| Bystanders leak during target silence | Scale-invariant SI-SDR only, or missing silent training chunks | Keep `10%–25%` target-absent clips; enable Eq. (15-6) dual-state floor on short sub-windows |
| Quiet or hoarse target speech gets muted | Over-strict gate or heavy silence weight causing **Silent Collapse** | Relax gate hysteresis; cap absent ratio `<= 25%`; fuse spatial anchors with voiceprints |
| Unvoiced `s / sh / f` fricatives sound hollow | Two-slot network over-splits solo fricatives into Slot 2 | Add Eq. (15-8) zero-overlap bypass gate (e.g., `-18 dB`) |
| Loud hiss erupts when distance bubble turns on | Target lies beyond Fraunhofer boundary ($r_1\gg r_F$), $\mathrm{WNG}\propto d^4$ collapses | Plot Eq. (15-17) WNG; add Eq. (15-18) regularization or switch to cross-head neural bubbles |
| Meeting DER stalls around $20\%\text{--}30\%$ | Hard single-label clustering locked to Eq. (15-24) overlap floor | Upgrade to Powerset (pyannote/DiariZen), EEND-EDA, or MC-NSD-MS2S |
| Streaming diarization drops speakers past 4 talkers | Hard-coded 4-slot cap in Streaming Sortformer v2 | Use Sortformer (`0.32–1.04 s`) for `<= 4` talkers; switch to DiariZen/global clustering for large tables |
| Word onsets vanish after pauses in AV mode | Camera lag ($+80\text{--}+150\,\mathrm{ms}$) feeds stale closed-lip frames | Calibrate $\Delta t_{\mathrm{av}}$ via clap-flash; add audio FIFO, Eq. (15-32) fallback, and MoMuSE memory |
| One coworker leaks consistently during silence | Crosstalk tainted enrollment under energy-only VAD pooling | Filter enrollment frames with Eq. (15-27) exclusive mask ([E15-14](#e15-14)) |
| Full-duplex LLM interrupts itself on playback laughter | Nonlinear speaker echo breaks through bare VAD and sends `CancelFrame` | Lock DAC loopback Ref for AEC3 + light RES + Echo Guard + Smart Turn v3 (Keep vs. Yield) |
| Speech LLM loses emotion or clips syllables after denoising | Aggressive single-channel gate destroys Mimi/Qwen codec tokens | Switch to linear multi-mic beamforming + light RES with `0.10–0.16` OA floor (Clinic G15) |

<a name="sec-15-9"></a>

### 15.9 Chapter Exercises (E15-01–E15-15)

The 15 exercises below span dual-state losses, single-speaker bypass protection, near-field distance bubbles, overlapped diarization bounds, spatial–spectral TS-VAD/GSS, audio–visual lag clipping, variable-speaker attractors, crosstalk-resilient enrollment, and FiLM modulation with occlusion fallback. Run all exercises or verify one item (e.g., `--exercise E15-02`) via:

```bash
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises
.venv/bin/python -m codes.chapters.ch15.chapter15_exercises --exercise E15-02
```

For staged study, the table below groups all 15 exercises in place into two tiers (all IDs and anchors remain unchanged):

| Study Tier | Exercise IDs (Jump In-Page) | Core Learning Objectives |
|---|---|---|
| **Core & Foundations** | [E15-01](#e15-01), [E15-02](#e15-02), [E15-03](#e15-03), [E15-06](#e15-06), [E15-07](#e15-07), [E15-09](#e15-09), [E15-11](#e15-11), [E15-12](#e15-12) | Dual-state loss, fricative bypass, distance-bubble closed form & 2-tap real FIR, DER breakdown & lower bound, TS-VAD fusion, camera-lag clipping |
| **★ Advanced & System Boundaries** | [E15-04](#e15-04), [E15-05](#e15-05), [E15-08](#e15-08), [E15-10](#e15-10), [E15-13](#e15-13), [E15-14](#e15-14), [E15-15](#e15-15) | Spherical-spreading mismatch, small-aperture regularization, $>100\%$ DER, exclusive GSS noise subtraction, EEND-EDA stopping, enrollment crosstalk, dynamic-range fallback |

<a id="e15-01"></a>

#### E15-01: Standard SI-SDR Singularity on Target-Silent Segments and Dual-State Floor Loss Calculation

**Problem**: Let orthogonal 4D vectors be $\vec s_{\mathrm{ref}} = [1, 1, -1, -1]^\top$ and interferer $\vec v = [1, -1, 1, -1]^\top$.

1. When the target is active with mixture $\vec x = \vec s_{\mathrm{ref}} + \vec v$ and output $\hat{\vec s} = 0.5\vec s_{\mathrm{ref}} + 0.05\vec v$, evaluate the dual-state loss Eq. (15-6);
2. When the target is silent ($\vec s_{\mathrm{ref}} = \vec 0$, $\vec x = \vec v$, $\tau_{\mathrm{floor}} = 10^{-3}$), identify where standard SI-SDR fails and evaluate the dual-state loss for $\hat{\vec s} = \vec 0$, $\sqrt{0.099}\,\vec v$, and $\vec v$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-01">
<summary>Hint and Full Solution (Vol. 3 · E15-01)</summary>

- **Starting hint**: Check why $\vec s_{\mathrm{ref}}=\vec 0$ triggers a $0/0$ projection singularity in standard SI-SDR, then plug active and silent outputs into Eq. (15-6) to compare leakage penalties against the energy floor.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-01](../solutions_en/exercises/ch15.md#e15-01)
</details>

<a id="e15-02"></a>

#### E15-02: Single-Speaker Zero-Overlap Bypass Threshold and Unvoiced Fricative Over-Splitting Recovery

**Problem**: Complementing [Chapter 8 E08-26](08_speech-separation.md#e08-26), isolate the two-slot TSE fricative bypass gate: primary output $\vec y_1 = [1.0, 0.0, -1.0, 0.0]^\top$, threshold $\eta_{\mathrm{dB}} = -18.0\ \mathrm{dB}$. For (a) fricative leakage $\vec y_2^{(a)} = [0.0, 0.1, 0.0, -0.1]^\top$ and (b) true overlap $\vec y_2^{(b)} = [0.0, 0.5, 0.0, -0.5]^\top$, compute $R_{21,\mathrm{dB}}$, the bypass decision, and final output energy.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-02">
<summary>Hint and Full Solution (Vol. 3 · E15-02)</summary>

- **Starting hint**: Compute the secondary-to-primary energy ratio $R_{21,\mathrm{dB}}$ against threshold $\eta_{\mathrm{dB}}$, then compare final output energy under single-speaker bypass recombination versus active two-slot separation.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-02](../solutions_en/exercises/ch15.md#e15-02)
</details>

<a id="e15-03"></a>

#### E15-03: Closed-Form Weights, WNG, and Co-Directional Far-Field Suppression of a Three-Mic Broadside Distance Bubble

**Problem**: Continuing §15.3 Eqs. (15-13)–(15-17) ($c = 343\ \mathrm{m/s}$, $f = 3430\ \mathrm{Hz}$, $r_1 = 0.40\ \mathrm{m}$), use Eqs. (15-15)–(15-17) to compute outer phase lag $\phi_1$, $\mathrm{WNG}$ (dB), and power suppression at $r_2 = 4.00\ \mathrm{m}$ for $d = 0.10\ \mathrm{m}$ and $d = 0.02\ \mathrm{m}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-03">
<summary>Hint and Full Solution (Vol. 3 · E15-03)</summary>

- **Starting hint**: Compute the outer-sensor phase lag $\phi_1$ from path difference $\sqrt{r_1^2+d^2}-r_1$ for each aperture, then substitute into Eqs. (15-15)–(15-17) to compare WNG against $4.00\ \mathrm{m}$ rejection.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-03](../solutions_en/exercises/ch15.md#e15-03)
</details>

<a id="e15-04"></a>

#### E15-04: Distance-Bubble Mismatch Analysis Between Phase-Only and Spherical-Spreading Attenuation Steering Models

**Problem**: At $d = 0.10\ \mathrm{m}$, $r_1 = 0.40\ \mathrm{m}$, and $f = 3430\ \mathrm{Hz}$, a free-field spherical wave adds Eq. (15-11) amplitude attenuation $\rho = r_1 / \sqrt{r_1^2 + d^2}$ at the outer sensors. (1) Compute $\rho$; (2) if the phase-only weights Eq. (15-15) receive this attenuated wave, how much does target power gain deviate from $0\ \mathrm{dB}$, and is the plane-wave null affected?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-04">
<summary>Hint and Full Solution (Vol. 3 · E15-04)</summary>

- **Starting hint**: Form the spherical-spreading steering vector with outer attenuation $\rho$, take the inner product $\vec w^H\vec d$ with phase-only weights Eq. (15-15), and check both target gain offset and plane-wave null invariance.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-04](../solutions_en/exercises/ch15.md#e15-04)
</details>

<a id="e15-05"></a>

#### E15-05: Tikhonov Regularization Trade-Offs for an Ill-Conditioned Small-Aperture Distance Bubble

**Problem**: For $d = 0.02\ \mathrm{m}$, $r_1 = 0.40\ \mathrm{m}$, and $f = 3430\ \mathrm{Hz}$, evaluate Eq. (15-18) at $\delta \in \{0, 10^{-4}, 5\times 10^{-4}, 2\times 10^{-3}\}$, tracking $\|\vec w\|_2$, $|B(r_1)|^2$, and $4.0\ \mathrm{m}$ residual $|B(r_2)|^2$, and summarize the governing trade-off.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-05">
<summary>Hint and Full Solution (Vol. 3 · E15-05)</summary>

- **Starting hint**: Substitute the four Tikhonov penalties $\delta$ into Eq. (15-18) for the $d=0.02\ \mathrm{m}$ aperture, tracking how shrinking $\|\vec w\|_2$ trades near-field gain $|B(r_1)|^2$ against far-field leakage $|B(r_2)|^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-05](../solutions_en/exercises/ch15.md#e15-05)
</details>

<a id="e15-06"></a>

#### E15-06: DER Decomposition and Label-Permutation Invariance Check on a Six-Frame Overlapping Meeting

**Problem**: For the six-frame matrix $\mathbf R$ of §15.5 (rows $[1, 1, 1, 1, 0, 0]$ and $[0, 0, 1, 1, 1, 0]$, $\Delta T = 0.5\ \mathrm{s}$) and hypothesis $\mathbf H$ (rows $[1, 1, 1, 0, 1, 0]$ and $[0, 0, 0, 1, 0, 1]$), compute $\mathbf M = \mathbf R\mathbf H^\top$, $\pi^\star$, the three error durations, and $\mathrm{DER}$; then swap rows of $\mathbf H$ to verify invariance.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-06">
<summary>Hint and Full Solution (Vol. 3 · E15-06)</summary>

- **Starting hint**: Form co-occurrence matrix $\mathbf M=\mathbf R\mathbf H^\top$ to pick the maximum-overlap permutation $\pi^\star$, tally framewise miss, false alarm, and confusion seconds, then confirm invariance under row swapping of $\mathbf H$.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-06](../solutions_en/exercises/ch15.md#e15-06)
</details>

<a id="e15-07"></a>

#### E15-07: Minimum DER Lower Bound of Hard Single-Label Clustering on Multi-Speaker Overlapped Speech

**Problem**: For a $10\ \mathrm{s}$ meeting with $5\ \mathrm{s}$ solo speech, $3\ \mathrm{s}$ two-speaker overlap, and $2\ \mathrm{s}$ three-speaker overlap, calculate $T_{\mathrm{ref}}$ and the minimum $\mathrm{DER}_{\min}^{\mathrm{single}}$ for any hard single-label clusterer, and verify the §15.5 six-frame bound in code.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-07">
<summary>Hint and Full Solution (Vol. 3 · E15-07)</summary>

- **Starting hint**: Sum active speakers times duration across all intervals to obtain $T_{\mathrm{ref}}$, then apply the hard single-label constraint that every $k$-speaker overlap frame incurs at least $k-1$ unavoidable misses.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-07](../solutions_en/exercises/ch15.md#e15-07)
</details>

<a id="e15-08"></a>

#### E15-08: Constructive Example of Combined False Alarms and Misses Producing a Legitimate DER Above 100%

**Problem**: Against $\mathbf R$ from [E15-06](#e15-06) ($T_{\mathrm{ref}} = 3.5\ \mathrm{s}$), evaluate three-track hypothesis $\mathbf H$ with rows $[0, 0, 0, 0, 1, 1]$, $[0, 0, 1, 0, 1, 1]$, and $[1, 1, 0, 0, 1, 1]$. Compute the padded $3 \times 3$ optimal permutation, error durations, and exact $\mathrm{DER}$, explaining why scripts should not clamp $\mathrm{DER}$ at $100\%$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-08">
<summary>Hint and Full Solution (Vol. 3 · E15-08)</summary>

- **Starting hint**: Zero-pad $\mathbf R$ to $3\times 3$ to find the optimal track assignment, then accumulate extra-track false alarms alongside misses across frames to see why total error legitimately exceeds $T_{\mathrm{ref}}$.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-08](../solutions_en/exercises/ch15.md#e15-08)
</details>

<a id="e15-09"></a>

#### E15-09: TS-VAD Log-Odds Bayesian Fusion of Spatial Phase Difference and Voiceprint Similarity

**Problem**: With $\pi_s = 0.5$, $\kappa_{\mathrm{sp}} = 3.0, \tau_{\mathrm{sp}} = 0.25$, and $\kappa_{\mathrm{emb}} = 4.0, \tau_{\mathrm{emb}} = 0.45$, Frame $3$ measures spatial/voiceprint cosines $(0.80, 0.47)$ for Speaker 1 and $(0.81, 0.49)$ for Speaker 2. Compute voiceprint-only ($\kappa_{\mathrm{sp}} = 0$) versus joint posteriors, and explain why they can sum above $1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-09">
<summary>Hint and Full Solution (Vol. 3 · E15-09)</summary>

- **Starting hint**: Convert each speaker's voiceprint and spatial cosines into additive log-odds before applying the sigmoid, noting why independent per-speaker binary posteriors naturally sum above $1$ on overlap frames.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-09](../solutions_en/exercises/ch15.md#e15-09)
</details>

<a id="e15-10"></a>

#### E15-10: Constructing GSS Target-Exclusive Masks from TS-VAD Soft Posteriors to Drive MVDR Beamforming

**Problem**: Using overlap posteriors $(\gamma_1, \gamma_2) = (0.849, 0.863)$ from [E15-09](#e15-09), contrast raw $\gamma_1$ against Eq. (15-27) exclusive mask $m_1^{\mathrm{tar}} = \gamma_1(1 - \gamma_2)$ for estimating target covariance, check the interferer-direction gain difference in the companion two-mic MVDR simulation, and explain why omitting background-noise $\hat{\mathbf R}_{vv}$ subtraction is negligible at high SNR yet essential at low SNR.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-10">
<summary>Hint and Full Solution (Vol. 3 · E15-10)</summary>

- **Starting hint**: Contrast raw $\gamma_1$ against exclusive mask $\gamma_1(1-\gamma_2)$ from Eq. (15-27) on overlap frames, then assess how interferer leakage and background noise ratio govern omitting $\hat{\mathbf R}_{vv}$ subtraction.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-10](../solutions_en/exercises/ch15.md#e15-10)
</details>

<a id="e15-11"></a>

#### E15-11: Quantitative Onset-Consonant Energy Clipping Under Positive Camera Pipeline Lag

**Problem**: Under §15.6 Eqs. (15-30)–(15-31) ($H_{\mathrm{a}} = 16\ \mathrm{ms}$, $f_{\mathrm{v}} = 25\ \mathrm{fps}$, $T_{\mathrm{v}} = 40\ \mathrm{ms}$), a talker starts an $L_{\mathrm{cons}} = 8$-frame ($128\ \mathrm{ms}$) word-initial fricative at $\ell_0 = 10$ ($t_{\mathrm{onset}} = 160\ \mathrm{ms}$). Using Eqs. (15-30)–(15-31), compute clipped frame counts and loss percentages for $\Delta t_{\mathrm{av}} \in \{0, 40, 80, 120\}\ \mathrm{ms}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-11">
<summary>Hint and Full Solution (Vol. 3 · E15-11)</summary>

- **Starting hint**: Use Eq. (15-30) with audio hop $H_{\mathrm{a}}$ and video period $T_{\mathrm{v}}$ to locate the first visually gated audio frame for each $\Delta t_{\mathrm{av}}$, then intersect with the $L_{\mathrm{cons}}$-frame consonant onset window.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-11](../solutions_en/exercises/ch15.md#e15-11)
</details>

<a id="e15-12"></a>

#### E15-12: Two-Tap Causal Real FIR Implementation of a Broadside Distance Bubble and Three-Tier Error Verification

**Problem**: For the §15.3 synthetic audio setup ($f_s = 16\ \mathrm{kHz}$, $f_{\mathrm{tar}} = 3200\ \mathrm{Hz}$, $f_{\mathrm{int}} = 2500\ \mathrm{Hz}$, $r_1 = 0.40\ \mathrm{m}$, $r_2 = 4.00\ \mathrm{m}$, $m \in \{0, 1, 2\}$): (1) prove that Eq. (15-19) yields $\sum_{m=0}^2 h_m[0] = 0$ and $\sum_{m=0}^2 h_m[1] = 0$; (2) compare steady-window NMSEs across analytical, float64, and PCM16 tiers for far-field DSB, the $10\ \mathrm{cm}$ bubble, and the $2\ \mathrm{cm}$ bubble.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-12">
<summary>Hint and Full Solution (Vol. 3 · E15-12)</summary>

- **Starting hint**: Sum real taps $h_m[0]$ and $h_m[1]$ across channels in Eq. (15-19) using the far-field null condition $\sum_m w_m^*=0$, then compare analytical, float64, and PCM16 steady-window NMSE across apertures.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-12](../solutions_en/exercises/ch15.md#e15-12)
</details>

<a id="e15-13"></a>

#### E15-13: EEND-EDA Attractor Existence Gating and Fixed-Slot Error Lower Bounds

**Problem**: Given $D = 3$ frame features $\mathbf E \in \mathbb{R}^{3 \times T}$, an attractor decoder emits $\vec a_s \in \mathbb{R}^3$ gated by $\vec w_{\mathrm{exist}} = [1, 1, 1]^\top$, $b = -1.0$, and threshold $0.5$ to retain $\hat S$ attractors in $\mathbf A = [\vec a_1, \ldots, \vec a_{\hat S}]$:

$$\begin{aligned}
p_s&=\sigma\bigl(\vec w_{\mathrm{exist}}^\top\vec a_s+b\bigr),\\
\hat{\mathbf Y}
&=\sigma\bigl(\mathbf A^\top\mathbf E\bigr)
\in(0,1)^{\hat S\times T}.
\end{aligned}\tag{15-33}$$

1. For two-speaker attractors $\vec a_1 = [2, 0, 0]^\top$, $\vec a_2 = [0, 2, 0]^\top$, $\vec a_3 = [0.1, 0.1, 0]^\top$, compute $p_1, p_2, p_3$ and $\hat S$;
2. For a three-speaker scene ($T = 4$ frames at $0.5\ \mathrm{s}$) with $\mathbf R_{\mathrm{3spk}}$ rows $[1, 1, 1, 0]$, $[0, 1, 1, 0]$, $[0, 0, 1, 1]$, $\mathbf E$ rows $[2, 2, 2, -2]$, $[-2, 2, 2, -2]$, $[-2, -2, 2, 2]$, and attractors $2\vec e_1, 2\vec e_2, 2\vec e_3$ plus $\vec a_4 = [0.1, 0.1, 0.1]^\top$, compare EEND-EDA's $\mathrm{DER}$ against the minimum $\mathrm{DER}$ of any fixed two-slot PIT model.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-13">
<summary>Hint and Full Solution (Vol. 3 · E15-13)</summary>

- **Starting hint**: Evaluate existence probabilities $p_s$ in Eq. (15-33) to determine the stopping count $\hat S$ and activity matrix $\hat{\mathbf Y}$, then count the unavoidable misses of any fixed two-slot model on the three-speaker scene.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-13](../solutions_en/exercises/ch15.md#e15-13)
</details>

<a id="e15-14"></a>

#### E15-14: Enrollment Crosstalk Contamination and Target-Exclusive Gating in Conditional Target Extraction

**Problem**: Let unit-norm target and interferer embeddings satisfy $\|\vec e_1\|_2 = \|\vec e_2\|_2 = 1$ with cosine $\rho_{12} = \vec e_1^\top\vec e_2 \in (-1, 1)$. Blending proportion $\alpha > 0$ of interferer crosstalk and normalizing produces:

$$\begin{aligned}
\vec e_{\mathrm{cont}}
&=\frac{\vec e_1+\alpha\vec e_2}
{\|\vec e_1+\alpha\vec e_2\|_2},\\
\vec e_{\mathrm{cont}}^\top\vec e_1
&=\frac{1+\alpha\rho_{12}}
{\sqrt{1+2\alpha\rho_{12}+\alpha^2}}.
\end{aligned}\tag{15-34}$$

1. At $\alpha = 0.5$, compute target and interferer cosines for $\rho_{12} = 0$ and $\rho_{12} = 0.3$, plus the orthogonal interferer gate inflation under $g_k = \sigma(8(\vec e^\top\vec e_k - 0.40))$;
2. For a $6$-frame buffer—first $4$ frames target solo ($\vec e_1 = [1, 0, 0]^\top$, $\mathrm{SNR}_t = 20\ \mathrm{dB}$, $\gamma_{1,t} = 0.95, \gamma_{2,t} = 0.04$) and last $2$ frames interferer ($\vec e_2 = [0, 1, 0]^\top$, $\mathrm{SNR}_t = 15\ \mathrm{dB}$, $\gamma_{1,t} = 0.05, \gamma_{2,t} = 0.92$)—compare energy-only pooling ($\mathrm{SNR}_t \ge 10\ \mathrm{dB}$) against Eq. (15-27) exclusive gating ($m_{1,t}^{\mathrm{tar}} \ge 0.60$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-14">
<summary>Hint and Full Solution (Vol. 3 · E15-14)</summary>

- **Starting hint**: Evaluate Eq. (15-34) for contaminated cosines and gate inflation first, then filter the $6$-frame enrollment buffer under energy-only SNR gating versus Eq. (15-27) target-exclusive gating.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-14](../solutions_en/exercises/ch15.md#e15-14)
</details>

<a id="e15-15"></a>

#### E15-15: FiLM Affine Modulation Conditioning and Lip-Occlusion Visual Confidence Gating Fallback

**Problem**:

1. **FiLM dynamic-range robustness (§15.2)**: Given $\vec h = [2.0, -1.0]^\top$ (raw ratio $4.0$, $+6.02\ \mathrm{dB}$), Eq. (15-1) maps targets A and B to $\vec\gamma_A = [1.5, 0.2]^\top, \vec\beta_A = [0.1, 0.0]^\top$ and $\vec\gamma_B = [0.2, 1.5]^\top, \vec\beta_B = [0.0, 0.1]^\top$. Compute Eq. (15-2) outputs and contrast swing, comparing against additive $\vec h + \vec\beta_k$ (including $10\times$ scaled input $10\vec h$).
2. **Lip-occlusion log-odds gating (§15.6)**: Parallel to Eq. (15-32), consider

$$\begin{aligned}
\ell_{\mathrm{AV}}&=\ell_A+w_v(c_v)\,\ell_V,\\
p_{\mathrm{AV}}&=\sigma(\ell_{\mathrm{AV}})
=\frac{1}{1+e^{-\ell_{\mathrm{AV}}}},\\
w_v(c_v)&=\operatorname{clip}\!\left(
\frac{c_v-c_{\min}}{c_{\max}-c_{\min}},\,0,\,1\right),
\end{aligned}$$

with $c_{\min} = 0.3, c_{\max} = 0.8$. Given $\ell_A = +2.0$ and occluded $\ell_V = -4.0$, compute $p_A, p_V$, and $(\ell_{\mathrm{AV}}, p_{\mathrm{AV}})$ for (a) ungated ($w_v = 1.0$), (b) severe occlusion ($c_v = 0.25$), and (c) partial occlusion ($c_v = 0.45$), plus the critical confidence $c_v^\star$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch15.md#e15-15">
<summary>Hint and Full Solution (Vol. 3 · E15-15)</summary>

- **Starting hint**: For Part 1, evaluate Eq. (15-2) on both $\vec h$ and $10\vec h$ to contrast multiplicative scaling against additive bias; for Part 2, solve $\ell_{\mathrm{AV}}=0$ through piecewise-linear weight $w_v(c_v)$ for critical confidence $c_v^\star$.
- **Full derivation and check**: See [solutions_en/exercises/ch15.md#e15-15](../solutions_en/exercises/ch15.md#e15-15)
</details>

<a name="sec-15-10"></a>

### 15.10 Primary References and Further Reading

#### Core Literature on Conditional Extraction, Near-Field Bubbles, Multi-Speaker Diarization, and Audio–Visual Front-Ends

**Conditional Modulation, Speaker Backbones, and Four-Modality Target Speaker Extraction**

- Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018), *FiLM: Visual Reasoning with a General Conditioning Layer*, AAAI 2018 ([arXiv:1709.07871](https://arxiv.org/abs/1709.07871)).
- Snyder, D., Garcia-Romero, D., Sell, G., Povey, D., & Khudanpur, S. (2018), *X-Vectors: Robust DNN Embeddings for Speaker Recognition*, ICASSP 2018, pp. 5329–5333 ([DOI](https://doi.org/10.1109/ICASSP.2018.8461375)).
- Desplanques, B., Thienpondt, J., & Demuynck, K. (2020), *ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification*, Interspeech 2020 ([arXiv:2005.07143](https://arxiv.org/abs/2005.07143)).
- Chen, S., et al. (2022), *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing*, *IEEE JSTSP*, 16(6), 1505–1518 ([DOI](https://doi.org/10.1109/JSTSP.2022.3188113)).
- Žmolíková, K., Delcroix, M., Ochiai, T., Kinoshita, K., Černocký, J., & Yu, D. (2023), *Neural Target Speech Extraction: An Overview*, *IEEE Signal Processing Magazine*, 40(3), 8–29 ([DOI](https://doi.org/10.1109/MSP.2023.3240008)).
- Žmolíková, K., et al. (2019), *SpeakerBeam: Speaker Aware Neural Network for Target Speaker Extraction in Speech Mixtures*, *IEEE JSTSP*, 13(4), 800–814 ([DOI](https://doi.org/10.1109/JSTSP.2019.2922820)).
- Wang, Q., et al. (2019), *VoiceFilter: Targeted Voice Separation by Speaker-Conditioned Spectrogram Masking*, Interspeech 2019 ([arXiv:1810.04826](https://arxiv.org/abs/1810.04826)).
- Delcroix, M., et al. (2020), *Improving Speaker Discrimination of Target Speech Extraction With Time-Domain SpeakerBeam*, ICASSP 2020 ([DOI](https://doi.org/10.1109/ICASSP40776.2020.9054683); [arXiv:2001.08378](https://arxiv.org/abs/2001.08378)).
- Ge, M., Xu, C., Wang, L., Chng, E. S., Dang, J., & Li, H. (2020), *SpEx+: A Complete Time Domain Speaker Extraction Network*, Interspeech 2020 ([arXiv:2005.04686](https://arxiv.org/abs/2005.04686)).
- Jenrungrot, T., Jayaram, V., Seitz, S. M., & Kemelmacher-Shlizerman, I. (2020), *The Cone of Silence: Speech Separation by Localization*, NeurIPS 2020 ([arXiv:2010.06007](https://arxiv.org/abs/2010.06007)).
- Borsdorf, M., Xu, C., Li, H., & Schultz, T. (2021), *Universal Speaker Extraction in the Presence and Absence of Target Speakers for Speech of One and Two Talkers*, Interspeech 2021, pp. 1469–1473 ([DOI](https://doi.org/10.21437/Interspeech.2021-1939)).
- Delcroix, M., et al. (2022), *Listen only to me! How well can target speech extraction handle false alarms?*, Interspeech 2022, pp. 216–220 ([DOI](https://doi.org/10.21437/Interspeech.2022-11252); [arXiv:2204.04811](https://arxiv.org/abs/2204.04811)).
- Veluri, B., Itani, M., Chan, J., Yoshioka, T., & Gollakota, S. (2023), *Semantic Hearing: Programming Acoustic Scenes with Binaural Hearables*, ACM UIST 2023 ([DOI](https://doi.org/10.1145/3586183.3606779)).
- Ju, Y., et al. (2023), *TEA-PSE 3.0: Tencent-Ethereal-Audio-Lab Personalized Speech Enhancement System For ICASSP 2023 DNS Challenge*, ICASSP 2023 ([arXiv:2303.07704](https://arxiv.org/abs/2303.07704)).
- Yu, J., Chen, H., Luo, Y., Gu, R., & Weng, C. (2023), *High Fidelity Speech Enhancement with Band-split RNN*, Interspeech 2023, pp. 2483–2487 ([DOI](https://doi.org/10.21437/Interspeech.2023-1433)).
- Zhao, S., et al. (2024), *MossFormer2: Combining Transformer and RNN-Free Recurrent Network for Enhanced Time-Domain Monaural Speech Separation*, ICASSP 2024 ([arXiv:2312.11825](https://arxiv.org/abs/2312.11825); [ClearerVoice-Studio](https://github.com/modelscope/ClearerVoice-Studio)).
- Yang, Y., et al. (2024), *Target Speaker Extraction by Directly Exploiting Contextual Information in the Time-Frequency Domain* (CIENet), ICASSP / *IEEE/ACM TASLP* 2024 ([arXiv:2402.17146](https://arxiv.org/abs/2402.17146)).
- Gu, R., & Luo, Y. (2024), *ReZero: Region-Customizable Sound Extraction*, *IEEE/ACM TASLP*, 32, 2576–2589 ([DOI](https://doi.org/10.1109/TASLP.2024.3393713)).
- Quan, C., & Li, X. (2024), *SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation*, *IEEE/ACM TASLP*, 32, 1310–1323 ([DOI](https://doi.org/10.1109/TASLP.2024.3357036)).
- Wang, S., et al. (2024 / 2026), *WeSep: A Modular and Cue-Composable Framework for Target Speaker Extraction* ([arXiv:2409.15799](https://arxiv.org/abs/2409.15799); [arXiv:2607.27436](https://arxiv.org/abs/2607.27436); [GitHub](https://github.com/wenet-e2e/wesep)).
- Zeng, B., & Li, M. (2025), *USEF-TSE: Universal Speaker Embedding Free Target Speaker Extraction*, *IEEE TASLP*, 33, 2110–2124 ([arXiv:2409.02615](https://arxiv.org/abs/2409.02615)).
- Liu, X., et al. (2024), *Separate Anything You Describe* (AudioSep), ICLR 2024 ([arXiv:2308.04437](https://arxiv.org/abs/2308.04437)).
- Ma, H., et al. (2024), *CLAPSep: Leveraging Contrastive Pre-trained Models for Multi-Modal Query-Conditioned Target Sound Extraction* ([arXiv:2402.17455](https://arxiv.org/abs/2402.17455)).
- Yuan, Y., Liu, X., et al. (2025), *FlowSep: Language-Queried Sound Separation with Rectified Flow Matching*, ICASSP 2025 ([arXiv:2409.07614](https://arxiv.org/abs/2409.07614); [DOI](https://doi.org/10.1109/ICASSP49660.2025.10890129); [Official Demo](https://audio-agi.github.io/FlowSep_demo/)).
- Navon, A., et al. (2025), *FlowTSE: Target Speaker Extraction with Flow Matching* ([arXiv:2505.14465](https://arxiv.org/abs/2505.14465)).

**Near-Field Acoustic Distance Bubbles, Microstructures, and Wearable Enhancement**

- Chatterjee, I., et al. (2022), *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022 ([DOI](https://doi.org/10.1145/3498361.3538933)).
- Chen, T., et al. (2024), *Hearable devices with sound bubbles*, *Nature Electronics*, 7, 1047–1058 ([DOI](https://doi.org/10.1038/s41928-024-01276-z)).
- Chen, T., et al. (2025), *SonicSieve: Bringing Directional Speech Extraction to Smartphones Using Acoustic Microstructures* ([arXiv:2504.10793](https://arxiv.org/abs/2504.10793)).

**Multi-Label Speaker Diarization, Streaming Extensions, Multichannel TS-VAD, and GSS**

- Boeddeker, C., et al. (2018), *Front-end Processing for the CHiME-5 Dinner Party Scenario*, CHiME-5 Workshop 2018 ([ISCA Archive](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)).
- Fujita, Y., et al. (2019), *End-to-End Neural Speaker Diarization with Permutation-Free Objectives*, Interspeech 2019 ([DOI](https://doi.org/10.21437/Interspeech.2019-2899)).
- Bredin, H., et al. (2020), *pyannote.audio: neural building blocks for speaker diarization*, ICASSP 2020 ([arXiv:1911.01255](https://arxiv.org/abs/1911.01255)).
- Medennikov, I., et al. (2020), *Target-Speaker Voice Activity Detection: A Novel Approach for Multi-Speaker Diarization in a Dinner Party Scenario*, Interspeech 2020 ([arXiv:2005.07272](https://arxiv.org/abs/2005.07272)).
- Xue, Y., et al. (2021), *Online End-to-End Neural Diarization with Speaker-Tracing Buffer*, IEEE SLT 2021 ([DOI](https://doi.org/10.1109/SLT48900.2021.9383523)).
- Horiguchi, S., et al. (2022), *Encoder-Decoder Based Attractors for End-to-End Neural Diarization*, *IEEE/ACM TASLP*, 30, 1493–1507 ([DOI](https://doi.org/10.1109/TASLP.2022.3162080)).
- Horiguchi, S., et al. (2023), *Online Neural Diarization of Unlimited Numbers of Speakers Using Global and Local Attractors*, *IEEE/ACM TASLP*, 31, 706–720 ([DOI](https://doi.org/10.1109/TASLP.2022.3233237)).
- Plaquet, A., & Bredin, H. (2023), *Powerset Multi-Class Cross Entropy Loss for Neural Speaker Diarization*, Interspeech 2023 ([DOI](https://doi.org/10.21437/Interspeech.2023-205); [arXiv:2310.13025](https://arxiv.org/abs/2310.13025)).
- He, M., Cai, D., & Li, M. (2023–2025), *NSD-MS2S & MC-NSD-MS2S: Memory-Aware Multi-Speaker Embedding and Multi-Channel Sequence-to-Sequence Diarization* ([arXiv:2305.06071](https://arxiv.org/abs/2305.06071); [arXiv:2309.09180](https://arxiv.org/abs/2309.09180); [arXiv:2505.16387](https://arxiv.org/abs/2505.16387)).
- Park, T. J., et al. (2025), *Sortformer: A Novel Approach for Permutation-Resolved Speaker Supervision in Speech-to-Text Systems*, ICML 2025 ([arXiv:2409.06656](https://arxiv.org/abs/2409.06656)).
- Medennikov, I., Park, T. J., et al. (2025), *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*, Interspeech 2025 ([arXiv:2507.18446](https://arxiv.org/abs/2507.18446)).
- Han, J., et al. (2025), *Leveraging Self-Supervised Learning and Structured Pruning for Speaker Diarization* (DiariZen / DiariZen-s80), ICASSP 2025 ([arXiv:2409.09408](https://arxiv.org/abs/2409.09408); [arXiv:2505.24111](https://arxiv.org/abs/2505.24111); [arXiv:2506.18623](https://arxiv.org/abs/2506.18623)).

**Far-Field Audio–Visual Fusion, Meeting Benchmarks, Target-Conditioned ASR, and Full-Duplex Speech LLM Front-Ends**

- ITU-R Recommendation BT.1359-1 (1998), *Relative Timing of Sound and Vision for Broadcasting*.
- Ephrat, A., et al. (2018), *Looking to Listen at the Cocktail Party*, ACM SIGGRAPH 2018 ([arXiv:1804.03619](https://arxiv.org/abs/1804.03619)).
- Afouras, T., Chung, J. S., & Zisserman, A. (2018), *The Conversation: Deep Audio-Visual Speech Enhancement*, Interspeech 2018 ([arXiv:1804.04121](https://arxiv.org/abs/1804.04121)).
- Kanda, N., et al. (2019), *Auxiliary Interference Speaker Loss for Target-Speaker Speech Recognition*, Interspeech 2019, pp. 236–240 ([DOI](https://doi.org/10.21437/Interspeech.2019-1126); [paper PDF](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf)).
- Kanda, N., et al. (2020), *Serialized Output Training for End-to-End Overlapped Speech Recognition*, Interspeech 2020 ([arXiv:2003.12687](https://arxiv.org/abs/2003.12687)).
- Pan, Z., Tao, R., Xu, C., & Li, H. (2021 / 2023 / 2024), *MuSE / AV-TF-GridNet / MoMuSE Audio-Visual Target Speaker Extraction* ([arXiv:2010.07775](https://arxiv.org/abs/2010.07775); [arXiv:2310.19644](https://arxiv.org/abs/2310.19644); [arXiv:2412.08247](https://arxiv.org/abs/2412.08247)).
- Lin, J., et al. (2023), *AV-SepFormer: Cross-Attention SepFormer for Audio-Visual Target Speaker Extraction*, ICASSP 2023 ([DOI](https://doi.org/10.1109/ICASSP49357.2023.10094306)).
- Li, K., et al. (2026), *Falcon: Efficient Streaming Audio-Visual Target Speaker Extraction for Real-World Acoustic Scenes*, NeurIPS 2026 ([arXiv:2610.32749](https://arxiv.org/abs/2610.32749)).
- von Neumann, T., Boeddeker, C., Delcroix, M., & Haeb-Umbach, R. (2023), *MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems*, CHiME-7 Workshop 2023 ([DOI](https://doi.org/10.21437/CHiME.2023-6)).
- Vinnikov, A., et al. (2024), *NOTSOFAR-1 Challenge: New Datasets, Baseline, and Tasks for Distant Meeting Transcription*, Interspeech 2024 ([DOI](https://doi.org/10.21437/Interspeech.2024-1788); [arXiv:2401.08887](https://arxiv.org/abs/2401.08887)).
- CHiME-8 / MISP 2025 / CHiME-9 MCoRec multichannel meeting benchmarks ([arXiv:2410.13411](https://arxiv.org/abs/2410.13411); [arXiv:2505.13971](https://arxiv.org/abs/2505.13971); [arXiv:2510.23276](https://arxiv.org/abs/2510.23276)).
- Polok, A., et al. (2026), *DiCoW & SE-DiCoW: Diarization-Conditioned Whisper for Target Speaker Automatic Speech Recognition*, *Computer Speech & Language*, Vol. 95, 101841 & ICASSP 2026 ([DOI](https://doi.org/10.1016/j.csl.2025.101841); [arXiv:2501.00114](https://arxiv.org/abs/2501.00114); [arXiv:2601.19194](https://arxiv.org/abs/2601.19194)).
- Full-duplex and spatially native Speech LLM front-ends: Moshi ([arXiv:2410.00037](https://arxiv.org/abs/2410.00037)), Freeze-Omni ([arXiv:2411.00774](https://arxiv.org/abs/2411.00774)), LLaMA-Omni 2 ([arXiv:2505.02625](https://arxiv.org/abs/2505.02625)), Qwen2.5 / Qwen3 / Qwen3.5–3.8-Omni ([arXiv:2503.20215](https://arxiv.org/abs/2503.20215); [arXiv:2509.17765](https://arxiv.org/abs/2509.17765); [arXiv:2604.15804](https://arxiv.org/abs/2604.15804); [arXiv:2609.25611](https://arxiv.org/abs/2609.25611)), StepAudio 3 Realtime ([arXiv:2609.14005](https://arxiv.org/abs/2609.14005)), Full-Duplex-Bench ([arXiv:2503.04721](https://arxiv.org/abs/2503.04721); [arXiv:2507.23159](https://arxiv.org/abs/2507.23159)), Align-ULCNet / EchoFree ([arXiv:2410.13620](https://arxiv.org/abs/2410.13620); [arXiv:2508.06271](https://arxiv.org/abs/2508.06271)), and SAID semantic acoustic imaging ([arXiv:2609.31492](https://arxiv.org/abs/2609.31492)).

> **Cross-Chapter Baton**: All four Extended Topics are now complete. Use [Appendix A](16_appendix-symbols-math.md) for book-wide symbol and numerical lookup, [Appendix B](17_appendix-guide.md) for upstream-first triage and capstone exercises, and [Appendix C](18_appendix-advanced-math.md) for Gate 3 mathematical rescue cards.

---

> 📄 Page Info: 17 figures (9 numbered chapter figures + 8 Real Audio Clinic G12/G15 spectrograms; also references Chapter 11, Figure 108) | [Back to Overview](00_overview.md)
