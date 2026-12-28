🌐 [简体中文](../chapters/15_target-extraction-diarization.md) ｜ **English**

> **Chapter 15 · Extended Topic IV (Conditional Target Extraction and Diarization)** | [Overview](00_overview.md) | Previous: [Chapter 14](14_spatial-wearable-arrays.md) | Next: [Appendix A](16_appendix-symbols-math.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m17)

---

## 15. Conditional Target Extraction, Multichannel Diarization, and Far-Field Multimodal Front-Ends

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to conditioned TSE and diarization** should listen to the two G12 Mandarin dialogue pairs in §15.1 first, then follow Track 1 across `§15.1–§15.6` and `§15.8` (skip `[★★ Advanced]` subsections on a first pass). **Engineers familiar with blind separation and neural front-ends** can jump straight to [§15.2](#sec-15-2) (dual-state floor loss and Silent Collapse), [§15.3](#sec-15-3) (near-field distance bubble and `toy12`), [§15.5](#sec-15-5) (spatial–spectral TS-VAD + exclusive GSS), and [§15.7](#sec-15-7) (cascaded vs. SOT vs. DiCoW meeting benchmarks).
> - **Three Time Tiers**: **Skim 20 min** (listen to Clinic G12 and review Figures 115 and 219, the three-cue table, and §15.8 triage) | **Deep Read 60 min** (work the 3D voiceprint gate, $[1,-2,1]$ distance bubble, DER floor, and AV lag derivations) | **Hands-On 100 min** (run `toy12` fault injections and verify all 15 items in `chapter15_exercises`).
> - **Cross-Chapter Baton**: Building on blind separation in [Chapter 8](08_speech-separation.md) and wearable micro-arrays in [Chapter 14](14_spatial-wearable-arrays.md), this chapter unites voiceprint, near-field distance-bubble, and lip-ROI cues with meeting diarization, GSS beamforming, and multi-talker ASR. With all four Extended Topics complete, continue to [Appendix A](16_appendix-symbols-math.md) for the master symbol charter, [Appendix B](17_appendix-guide.md) for triage and capstone practice, and [Appendix C](18_appendix-advanced-math.md) for Gate 3 math rescue cards.

Blind speech separation in [Chapter 8](08_speech-separation.md) splits a mixture into $K$ anonymous tracks. Real products rarely want anonymous tracks. Instead, they face two sharper needs. One is to **lock onto a single designated speaker**—such as a watch owner or a nearby conversation partner—and stay silent whenever that speaker pauses.

The other is to answer **"who spoke when"** in a crowded meeting with unknown talker count and crosstalk, then drive multichannel beamforming or multi-talker ASR. This chapter links both frontiers cleanly: **conditional Target Speaker Extraction (TSE)** across voiceprint, near-field distance-bubble, and lip-motion cues, followed by the **four-stage diarization pipeline**, **multi-label TS-VAD + GSS beamforming**, and **meeting transcription architectures**.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~60 min)** | `§15.1` (listen to Clinic G12 first) → `§15.2` (3D unit-sphere voiceprint, FiLM/cross-attention, dual-state loss, Silent Collapse) → `§15.3` (distance bubble and `toy12`) → `§15.4–§15.5` (4-stage diarization, DER lower bound, TS-VAD, GSS) → `§15.6` (lip ROI, camera lag, occlusion fallback, 3-cue table) → `§15.8` | Hear silent-segment leakage and AV lag clipping first; master voiceprint, distance, and visual cues plus meeting diarization–beamforming loops, and run `toy12` fault injections |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§15.2` (speaker backbones and spatial-angle networks), `§15.3` ($d^4$ small-aperture WNG limit and 2-tap causal FIR), `§15.4` (EEND-PIT/EDA and streaming neural diarization), `§15.5` (GSS silence-noise subtraction), `§15.7` (cascaded vs. SOT vs. DiCoW benchmarks and `cpWER`) | Dive into small-aperture regularization, dynamic attractor stopping, Souden MVDR silence subtraction, and meeting WER scoring |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| TSE / FiLM / AF | Target Speaker Extraction / Feature-wise Linear Modulation / Angle Feature | Extracts one target conditioned on voiceprint, direction, distance, or lip motion |
| SI-SDR / Silent Collapse | Scale-Invariant Signal-to-Distortion Ratio / Over-gating target silence | Balances active speech fidelity against false suppression of quiet targets |
| DER / EEND-EDA | Diarization Error Rate / Encoder–Decoder Attractors | Breaks down miss, false alarm, and confusion; removes fixed speaker-slot caps |
| TS-VAD / GSS / SOT / DiCoW | Target-Speaker VAD / Guided Source Separation / Serialized Output Training / Diarization-Conditioned Whisper | Links multi-label activity detection, spatial beamforming, and meeting ASR |
| $\vec x[k,\ell],\vec v,\mathbf R_{vv},\mathbf R_{nn},r_F$ | STFT vector (bin $k$, frame $\ell$); noise; silence and interference covariances; Fraunhofer boundary $r_F=2D^2/\lambda$ | Strictly follows `N1–N10`, preventing speaker-index clashes with bin $k$ |

> **Scope and Reproducibility**: This chapter pairs two **16 kHz real Mandarin dialogue Audio Clinic groups (G12 Groups 1–2)** with an interactive near-field bubble and 3D voiceprint micro-toy (`.venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en`). Pure-NumPy kernels and 15 exercises live under `codes/chapters/ch15/`; run `.venv/bin/python -m codes.chapters.ch15.chapter15_exercises` to verify every item. AMI far-field tests and NOTSOFAR-1 scoring details live in the [AEC, WPE & Separation Manual](../codes/chapters/ch00/research_en/02_aec_wpe_separation.md#target-extraction-diarization).

<a name="sec-15-1"></a>

### 15.1 Listen First (30 Seconds): From Blind Separation to Cue-Driven Extraction and Diarization

#### Front-Page Listening Hook: Two Classic TSE Failures (G12 Tour)

Before writing any equations, audition **Audio Clinic G12** (real Mandarin dialogue at 16 kHz / 4.0 s, shared group gain: only an interfering male talks during the first $1.5\,\mathrm{s}$, then the target female joins at $1.5\,\mathrm{s}$):

- **Failure 1 (Leaking interferers during target silence)**: Compare [raw two-talker mix](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav), [pure SI-SDR output leaking at $-33.5\,\mathrm{dBFS}$](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav), and [dual-state floor TSE quiet at $-71.1\,\mathrm{dBFS}$](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav). Without a silence loss, the extractor lets the bystander leak straight through whenever the target stays quiet.
- **Failure 2 (160 ms camera lag clipping word onsets)**: Compare [zero-lag clean extraction](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) against [160 ms visual lag clipping onset energy by $-21.9\,\mathrm{dB}$](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav). Late video frames still show closed lips right as the talker starts speaking, chopping off the initial consonant.

**Target Speaker Extraction (TSE)** bypasses blind separation's permutation swaps, unknown speaker counts, and wasted compute. Given a conditioning cue $\mathcal C$ (enrolled voiceprint, angular cone, near-field distance bubble, lip motion, or sound class), TSE extracts only the matching speaker and outputs silence when the target is absent. Figure 115 maps both single-target conditional extraction and the three main multi-speaker meeting pipelines.

![Figure 115: Conditional Target Speaker Extraction (TSE) and multi-speaker meeting front-end architectures](../figures_en/fig115_tse_multitalker_architectures.png)

Figure 115 outlines both tracks. In Panel (a), **conditional TSE** uses FiLM ($\vec\gamma(\vec e)\odot\mathbf H+\vec\beta(\vec e)$) to steer acoustic features $\mathbf H$ with cue $\vec e$. A **target-presence gate $g_{\mathrm{act}}$** inspects both $\mathbf H$ and $\vec e$ to mute absent segments. In Panel (b), **multi-speaker meeting pipelines** span modular cascades (`TS-VAD → GSS → ASR`), end-to-end serialized decoding (`SOT`), and diarization-gated speech LLMs (`DiCoW`).

<a name="sec-15-2"></a>

### 15.2 Unit-Sphere Voiceprint Geometry, Conditioning, and Silent Collapse

#### 1. Cornerstone 1: 3D Unit-Sphere Cosine Geometry of Speaker Embeddings

What does a speaker encoder (x-vector, ECAPA-TDNN, ReDimNet, or WavLM) actually turn a 3-second enrollment clip into? Geometrically, it projects variable-length speech onto a **unit-norm direction vector $\vec e$ ($\|\vec e\|_2 = 1$) on a hypersphere**. Loudness and utterance duration normalize out; **speaker identity lives strictly in the cosine angle $\cos(\vec e_a,\vec e_b)=\vec e_a^\top\vec e_b\in[-1,1]$**. Utterances from the same talker cluster tightly ($\cos\approx 0.85$), whereas different talkers open wide angles ($\cos\approx 0.1$; visualized in §15.4, **Fig. 219(a)**).

**Worked Example (30-Second 3D Unit-Sphere Voiceprint Gate).** Matching §15.3's micro-toy `toy12`, place the enrolled embedding along $+x$ at $\vec e_{\mathrm{enroll}}=[1,\,0,\,0]^\top$. Let a noisy target frame drift slightly to $\vec e_{\mathrm{tar}}=[0.96,\,0.28,\,0]^\top$ ($0.96^2+0.28^2=1$) while an orthogonal interferer sits at $\vec e_{\mathrm{int}}=[0,\,0.8,\,0.6]^\top$ ($0.8^2+0.6^2=1$). Inner products give $\cos_t = 0.96$ and $\cos_i = 0.00$. Passing both through sigmoid gate $g = \sigma(12(\cos - 0.5))$ yields $g_t = \sigma(+5.52) = \mathbf{0.996}$ for the target and $g_i = \sigma(-6.0) = \mathbf{0.0025}$ for the interferer—a **$+52.1\,\mathrm{dB}$** gate rejection ratio!

#### 2. Conditioning the Backbone: Concat, FiLM, and Cross-Attention

Once you have a static speaker vector $\vec e\in\mathbb{R}^D$ or time-varying lip features $\mathbf E_{\mathrm{lip}}\in\mathbb{R}^{D\times T_{\mathrm{v}}}$, how do you steer backbone activations $\mathbf H\in\mathbb{R}^{C\times T}$? Picture operating an audio mixing console (Fig. 175):

- **Concatenation (Concat)**: $\mathbf Z_{\mathrm{cat}}=\mathbf W_H\mathbf H+\mathbf W_e\vec e\vec 1_T^\top+\vec b$ adds only a fixed bias in a single layer and cannot scale channel faders directly.
- **FiLM affine modulation (Perez et al. 2018; SpeakerBeam)**: Ideal for static voiceprints or fixed spatial cones. The cue predicts per-channel gain and bias vectors, acting like motorized faders via Hadamard product $\odot$ to boost target channels and mute interferers (dynamic-range robustness appears in [E15-15](#e15-15)):

$$\begin{aligned}
\vec\gamma&=\mathbf W_\gamma\vec e+\vec b_\gamma,\qquad
\vec\beta=\mathbf W_\beta\vec e+\vec b_\beta,
\end{aligned}\tag{15-1}$$

$$\begin{gathered}
Z_{c,t}=\gamma_c H_{c,t}+\beta_c,\qquad
\mathbf Z=\vec\gamma\odot\mathbf H+\vec\beta.
\end{gathered}\tag{15-2}$$

- **Cross-Attention**: Built for time-varying lip tracks or pooling-free enrollment (such as USEF-TSE). Audio queries $\mathbf Q=\mathbf W_Q\mathbf H$ attend softly to cue keys/values $\mathbf K,\mathbf V$ at cost $\mathcal O(TT_{\mathrm{v}})$. Causal streaming masks future scores to $-\infty$ (never $0$) before softmax:

$$\mathbf Z_{\mathrm{attn}}=\mathbf H
+\mathbf V\,\operatorname{softmax}\!\left(
\frac{\mathbf K^\top\mathbf Q}{\sqrt{d_k}}\right).\tag{15-3}$$

![Figure 175: Three conditioning mechanisms for TSE showing tensor flow and modulation intuition](../figures_en/fig175_tse_concat_film_crossattn.png)

For unenrolled strangers, multichannel front-ends also compute **Spatial Angle Features (AF)** by averaging cosines between measured and theoretical inter-mic phase differences (single-pair phase blurs at low frequencies and aliases past half a wavelength). Speaker backbones progressed from frame-averaged d-vectors and x-vectors through ECAPA-TDNN and ReDimNet to overlap-pretrained WavLM. Six representative TSE families compare below:

| Representative Architecture | Cue and Input | Core Mechanism | Best Operating Fit |
|---|---|---|---|
| **Cone of Silence** / **ReZero** | Azimuth window / custom 3D box | Binary angular search or 3D region queries | Unenrolled strangers and open-office spatial pickup |
| **Semantic Hearing** | Binaural audio + text/event class | $\approx 6.6\,\mathrm{ms}$ causal binaural filtering | Earbuds and glasses filtering target sound classes |
| **SpatialNet** | Multichannel complex STFT | Alternating narrowband and cross-band spatial attention | Reverberant joint separation, denoising, dereverberation |
| **USEF-TSE** / **pBSRNN** | Mixture + raw enrollment / embedding | Frame-level cross-attention / band-split RNN | Short enrollment mismatch and lightweight edge streaming |

#### 3. Dual-State Floor Loss and the "Silent Collapse" Two-Way Trade-Off

In long conversations, the target speaker is often silent across entire chunks ($\vec s_{\mathrm{ref}}=\vec 0$). Recall Scale-Invariant SDR (SI-SDR) from [Chapter 8, §8.5](08_speech-separation.md#sec-8-5):

$$\begin{aligned}
\alpha&=\frac{\hat{\vec s}^\top\vec s_{\mathrm{ref}}}{\|\vec s_{\mathrm{ref}}\|_2^2},\qquad
\vec s_{\mathrm{proj}}=\alpha\vec s_{\mathrm{ref}},\qquad
\vec e_{\mathrm{noise}}=\hat{\vec s}-\vec s_{\mathrm{proj}},
\end{aligned}\tag{15-4}$$

$$\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}})
=10\log_{10}\!\left(\frac{\|\vec s_{\mathrm{proj}}\|_2^2}{\|\vec e_{\mathrm{noise}}\|_2^2}\right).\tag{15-5}$$

When $\vec s_{\mathrm{ref}}=\vec 0$, the projection axis vanishes, Eq. (15-4) hits a $0/0$ singularity (`NaN`), and scale invariance provides zero pull toward silence. A **dual-state loss** switches at energy threshold $\varepsilon_s$, using mixture-scaled floor $E_{\mathrm{floor}}=\tau_{\mathrm{floor}}\|\vec x\|_2^2$ (typically $\tau_{\mathrm{floor}}=10^{-3}$, or $-30\,\mathrm{dB}$; [E15-01](#e15-01)):

$$\mathcal L_{\mathrm{dual}}=
\begin{cases}
-\mathrm{SI\text{-}SDR}(\hat{\vec s},\vec s_{\mathrm{ref}}),
& \|\vec s_{\mathrm{ref}}\|_2^2>\varepsilon_s,\\
10\log_{10}\!\left(1+\dfrac{\|\hat{\vec s}\|_2^2}{E_{\mathrm{floor}}}\right),
& \|\vec s_{\mathrm{ref}}\|_2^2\le\varepsilon_s,
\end{cases}\tag{15-6}$$

$$\mathcal L_{\mathrm{absent}}(\hat{\vec s},\vec x)
=10\log_{10}\!\left(1+\frac{\|\hat{\vec s}\|_2^2}{\tau_{\mathrm{floor}}\|\vec x\|_2^2}\right)\ge 0.\tag{15-7}$$

The "$1+$" inside the logarithm anchors exact silence at $0\,\mathrm{dB}$ with bounded gradient norm $\le\frac{10}{\ln 10\sqrt{E_{\mathrm{floor}}}}$, while scaling $E_{\mathrm{floor}}$ with $\|\vec x\|_2^2$ stays invariant to input volume.

**Watch the two-way trade-off of "Silent Collapse"** (bottom of §15.4, Fig. 219(a)). Target-presence gating is a double-edged sword. **Push the gate threshold or silent-segment penalty too hard, and the model learns a lazy shortcut—muting whenever uncertain (Silent Collapse).** That wipes out soft replies, hoarse voices, and reverberant onsets. Conversely, **set the gate too loose or skip silence losses**, and bystanders leak straight through as in G12 Group 1 below. Dual-slot models also apply a **zero-overlap bypass gate** (typically $\eta_{\mathrm{dB}}=-18\,\mathrm{dB}$; [E15-02](#e15-02)) so unvoiced fricatives are not split into the second slot:

$$\begin{gathered}
R_{21,\mathrm{dB}}=10\log_{10}\!\left(\frac{\|\vec y_2\|_2^2}{\|\vec y_1\|_2^2}\right),\qquad
\vec y_{\mathrm{out}}=\begin{cases}
\vec y_1+\vec y_2, & R_{21,\mathrm{dB}}<\eta_{\mathrm{dB}},\\
\vec y_1, & R_{21,\mathrm{dB}}\ge\eta_{\mathrm{dB}}.
\end{cases}
\end{gathered}\tag{15-8}$$

**Real-Voice Conditional TSE Clinic (G12 Group 1: First $1.5\,\mathrm{s}$ Target Silent):**

| Real-Voice Clip | Extraction Loss | First $1.5\,\mathrm{s}$ Silent RMS | Listening Impression |
|---|---|---:|---|
| 1. [Raw Two-Talker Mix](../assets/real_audio_clinic/audio/g12_mix_target_silent_1p5s.wav) | Raw mixture (interfering male only in first $1.5\,\mathrm{s}$) | **$-17.08\,\mathrm{dBFS}$** | Male interferer speaks first; target female overlaps at $1.5\,\mathrm{s}$ |
| 2. [Dual-State Floor TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Eq. (15-6) dual-state silence floor | **$-71.06\,\mathrm{dBFS}$** | Dead quiet for $1.5\,\mathrm{s}$, then clean target female entry |
| 3. [Pure SI-SDR Output](../assets/real_audio_clinic/audio/g12_tse_pure_sisdr_leak.wav) | Scale-invariant SI-SDR only | **$-33.45\,\mathrm{dBFS}$** | Audible male crosstalk leaks across the silent opening |

![Figure 80: TSE conditioning modes, dual-state silence floor loss, and single-speaker bypass gating](../figures_en/fig80_tse_conditioning_modes.png)

<a name="sec-15-3"></a>

### 15.3 Spatial Distance Cues: Fraunhofer Boundary, Distance Bubbles, and Micro-Toy `toy12`

What if an interferer stands directly behind the target along the same angle ($\theta=0^\circ$) and the target has no enrolled voiceprint? Far-field angular beamforming fails completely. Near-field spherical wavefront curvature, however, carves an **acoustic distance bubble (Sound Bubble)**—the second physical cue alongside voiceprints (§15.2) and lip motion (§15.6).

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

> **Hands-On Fault Injection (Micro-Toy `toy12`)**: Run the built-in micro-toy to watch a $0^\circ$ near-field bubble ($0.35\,\mathrm{m}$ vs. $5.0\,\mathrm{m}$) and 3D unit-sphere cosine gate cooperate, then inject two classic faults:
> ```bash
> .venv/bin/python micro_toys/toy12_spatial_tse_bubble.py --en                        # Baseline: Bubble SIR=+48.0 dB, Gate=+52.1 dB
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

Companion $16\,\mathrm{kHz}$ distance-bubble test WAVs ($3200\,\mathrm{Hz}$ near target vs. $2500\,\mathrm{Hz}$ co-directional far tone; lower volume first): [Near-Field Ref](../codes/chapters/ch15/tse_audio/tse_near_target_ref.wav) | [Far-Field DSB](../codes/chapters/ch15/tse_audio/tse_farfield_dsb.wav) | [10 cm Distance Bubble ($21.7\,\mathrm{dB}$ Rejection)](../codes/chapters/ch15/tse_audio/tse_bubble_d10cm.wav) | [2 cm Regularized Bubble](../codes/chapters/ch15/tse_audio/tse_bubble_d2cm_illcond.wav).

- [Co-directional far interferer reference](../codes/chapters/ch15/tse_audio/tse_far_interferer_ref.wav)
- [3-mic near-field mixture observation](../codes/chapters/ch15/tse_audio/tse_array_3ch.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch15/tse_audio/MANIFEST.json).

<a name="sec-15-4"></a>

### 15.4 Four-Stage Diarization Pipeline, DER Lower Bounds, and Multi-Label Evolution

When a meeting has an unknown number of talkers and the system must map **"who spoke when,"** we move from single-target TSE to **Speaker Diarization**.

#### 1. Cornerstone 2: Traditional Four-Stage Diarization Pipeline and Single-Mic TS-VAD

Newcomers often treat diarization as a black box, yet classical modular diarization is a transparent four-stage factory line (see **Fig. 219(b)**):

1. **Voice Activity Detection (VAD)**: Strips long silences and marks active speech regions.
2. **Sliding-Window Speaker Embeddings**: Runs ECAPA-TDNN or ReDimNet over overlapping $\approx 1.5\,\mathrm{s}$ windows to extract unit-sphere voiceprint vectors.
3. **Unsupervised Clustering**: Groups same-speaker embeddings by cosine affinity using **Agglomerative Hierarchical Clustering (AHC)**, **spectral clustering**, or **VBx** (variational Bayes HMM clustering with PLDA).
4. **Post-Processing and Overlap Handling**: Smooths short glitches, merges tiny fragments, optionally adds overlap detection, and emits a standard **RTTM** timeline (`Spk A | A+B | Spk B`).

![Figure 219: Speaker embedding 3D unit-sphere cosine geometry, Silent Collapse trade-off, and four-stage diarization pipeline](../figures_en/fig219_speaker_embedding_and_diarization_pipe.png)

Figure 219 unifies both cornerstones in one glance. **Panel (a)** illustrates unit-sphere clustering (same speaker $\cos\approx 0.85$ vs. different speaker $\cos\approx 0.1$). Its bottom callout contrasts over-strict thresholds (**Silent Collapse**) against loose thresholds (interferer leakage). **Panel (b)** lays out stages `01` through `04` of the classical pipeline down to the RTTM timeline.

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

- **End-to-End Neural Diarization (EEND / EEND-EDA)**: Multi-label binary cross-entropy with PIT allows simultaneous speakers per frame. **EEND-EDA** (Horiguchi et al. 2022) generates dynamic speaker attractors $\vec a_s$ via an LSTM decoder and stops once existence probability $q_s<0.5$, removing fixed speaker caps ([E15-13](#e15-13)). Five modern neural diarization families divide practical deployments:

| Architecture | Core Mechanism | Streaming Fit and Use Case |
|---|---|---|
| **EEND-STB** (Xue et al. 2021) | Speaker-Tracing Buffer caches representative past frames | $1\text{--}2\,\mathrm{s}$ chunk streaming without cross-chunk label flips |
| **EEND-GLA** (Horiguchi et al. 2023) | Local chunk attractors merged via online global clustering | Low-latency streaming with unbounded global speaker counts |
| **Powerset** (pyannote 3.0) | Maps active combinations to mutually exclusive classes (e.g., 7) | Eliminates per-speaker threshold tuning; robust production baseline |
| **Sortformer / Streaming** (2025) | Arrival-order supervision (Sort Loss + AOSC) | Replaces PIT to remove permutation ambiguity for live captions |
| **DiariZen** (Han et al. 2025) | Multi-layer WavLM + Conformer powerset + AHC | High-accuracy offline/chunked meeting archives under heavy noise |

- **Single-Mic TS-VAD (Medennikov et al. 2020)**: When pure EEND struggles to scale cleanly to 4–8 speakers, **single-mic TS-VAD** bridges classical clustering and multi-label neural decoding. First, classical clustering estimates initial speaker embeddings (i-vectors or ECAPA) for every participant. Next, a bidirectional sequence network takes all candidate embeddings alongside the audio frames and predicts an independent activity curve $\gamma_{s,\ell}\in(0,1)$ per speaker—letting both curves cross $0.5$ simultaneously on double-talk even from a single microphone.

![Figure 176: Overlapped-speech DER lower bound and EEND-EDA dynamic attractor multi-label decoding](../figures_en/fig176_der_overlap_eend_attractors.png)

Figure 176 contrasts both paradigms. In Panel (a), a $10\,\mathrm{s}$ two-talker meeting with $2.0\,\mathrm{s}$ overlap locks hard single-label output to a $2.0/10.4=19.2\%$ floor (with hatched `SC` confusion and `FA` bars). In Panel (b), EEND-EDA emits two active attractors $\vec a_1(q_1=0.94)$ and $\vec a_2(q_2=0.89)$, stops at $q_3=0.12<0.5$, and pushes both overlap posteriors past $0.5$.

<a name="sec-15-5"></a>

### 15.5 Multichannel Spatial–Spectral TS-VAD and GSS Beamforming Loop

On heavy double-talk frames, single-mic spectral embeddings often hover indecisively near $\cos\approx 0.45$. With a microphone array, fusing **spatial phase match $c_{s,\ell}^{\mathrm{sp}}$** and **voiceprint cosine $c_{s,\ell}^{\mathrm{emb}}$** via Bayesian log-odds builds a robust multichannel spatial–spectral TS-VAD posterior ([E15-09](#e15-09)):

$$\begin{aligned}
\eta_{s,\ell}&=\ln\!\left(\frac{\pi_s}{1-\pi_s}\right)
+\kappa_{\mathrm{sp}}\bigl(c_{s,\ell}^{\mathrm{sp}}-\tau_{\mathrm{sp}}\bigr)
+\kappa_{\mathrm{emb}}\bigl(c_{s,\ell}^{\mathrm{emb}}-\tau_{\mathrm{emb}}\bigr),
\end{aligned}\tag{15-25}$$

$$\gamma_{s,\ell}=\sigma(\eta_{s,\ell})=\frac{1}{1+\exp(-\eta_{s,\ell})}.\tag{15-26}$$

**Guided Source Separation (GSS; Boeddeker et al. 2018)** converts posteriors $\gamma_{c,\ell}$ into spatial MVDR beams, linking [Chapter 5, §5.9](05_beamforming.md#sec-5-9) and [Chapter 8, §8.4](08_speech-separation.md#sec-8-4) cACGMM. Below is the closed-form frame-level teaching model; full time–frequency cACGMM handles even $100\%$ continuous overlap. Two safety locks prevent covariance leakage:

- **Target-exclusive masks $m_{c,\ell}^{\mathrm{tar}}$**: On double-talk with $(\gamma_1,\gamma_2)=(0.85,0.86)$, the target weight drops from $0.85$ to $0.119$, keeping interferers out of target statistics.
- **Silence noise subtraction $\hat{\mathbf R}_{vv}$**: Keeps Souden MVDR from "protecting" HVAC hum. Skipping subtraction shrinks target power by $-4.08\,\mathrm{dB}$ at $M=4, 0\,\mathrm{dB}$ SNR ([E15-10](#e15-10)).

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

### 15.6 Visual Lip-ROI Multimodal Front-Ends and Three-Cue Synthesis

#### 1. Cornerstone 3: Visual Lip-ROI Feature Extraction Pipeline

Audio–visual front-ends (Looking to Listen, MuSE, AV-SepFormer) never feed full raw HD video frames into a speech extractor—background motion and lighting flicker are pure nuisance. Production pipelines follow three standardized **Lip ROI** stages:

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

**Real-Voice AV Lag Clinic (G12 Group 2: $160\,\mathrm{ms}$ Lag Clipping Word Onsets):**

| Real-Voice Clip | Visual Gate State | $1.50\text{--}1.66\,\mathrm{s}$ Onset Energy | Listening Impression |
|---|---|---:|---|
| 1. [Zero-Lag Clean TSE](../assets/real_audio_clinic/audio/g12_tse_silence_floor_clean.wav) | Synchronized visual gate | **$0.00\,\mathrm{dB}$** (baseline) | Crisp initial consonant and smooth attack at $1.50\,\mathrm{s}$ |
| 2. [160 ms Lagged Visual Gate](../assets/real_audio_clinic/audio/g12_av_lag_160ms_clipped.wav) | Camera delayed by $160\,\mathrm{ms}$ | **$-21.94\,\mathrm{dB}$** | Late gate opening audibly chops off the first syllable onset |

When a coffee mug or head turn hides the lips, blend audio–visual mask $M_{\mathrm{av}}$ smoothly back to audio-only mask $M_{\mathrm{audio}}$ using per-frame visual confidence $\alpha_\ell\in[0,1]$ (log-odds form in [E15-15](#e15-15)):

$$M_{\mathrm{fused}}[k,\ell]=\bigl(1-\alpha_\ell\bigr)M_{\mathrm{audio}}[k,\ell]+\alpha_\ell\,M_{\mathrm{av}}[k,\ell].\tag{15-32}$$

![Figure 83: Heterogeneous audio-visual frame mapping, camera-lag onset clipping, and occlusion confidence fallback](../figures_en/fig83_av_asynchrony_occlusion.png)

Figure 83 confirms all three guards:
- **Panel (a)**: Audio index $\ell$ maps to the latest arrived video frame, leaving the first 9 frames blind under $+120\,\mathrm{ms}$ lag.
- **Panel (b)**: A $+120\,\mathrm{ms}$ lag clips $100\%$ of a $128\,\mathrm{ms}$ onset consonant. Align streams with a calibrated audio FIFO, or let audio lead onsets in ultra-low-latency gear.
- **Panel (c)**: Across occluded frames $\ell=6\text{--}9$, ungated AV (red) crashes to $0.04$ while confidence gating (blue) holds steady at $0.74\text{--}0.78$.

#### 3. Complementary Three-Cue Synthesis (Voiceprint + Distance Bubble + Lip ROI)

| Conditioning Cue | Physical Lever and Core Equations | Killer Strength | Blind Spot | Best Engineering Partner |
|---|---|---|---|---|
| **1. Enrolled Voiceprint** (§15.2) | Unit-sphere cosine + FiLM + dual-state loss (Eqs. (15-1)–(15-8)) | Immune to co-directional occlusion; works on 1 mic | Similar voices, colds/short clips, crosstalk enrollment ([E15-14](#e15-14)) | Spatial anchor + exclusive enrollment pooling |
| **2. Distance Bubble** (§15.3) | Near-field curvature + Fraunhofer boundary $r_F=2D^2/\lambda$ (Eqs. (15-9)–(15-20)) | Zero enrollment; splits co-directional $0^\circ$ talkers | Small-aperture / low-frequency $\mathrm{WNG}\propto d^4$ collapse | First-order low-band beam or voiceprint/bone sensor |
| **3. Visual Lip ROI** (§15.6) | Lip ROI + 3D-CNN/ResNet + confidence fallback (Eqs. (15-30)–(15-32)) | Completely immune to reverb and acoustic crosstalk | Mugs, side profiles, $+120\,\mathrm{ms}$ camera-lag clipping | Audio FIFO alignment + Eq. (15-32) audio fallback |

<a name="sec-15-7"></a>

### 15.7 Meeting Transcription Architectures: Cascaded Versus End-to-End `[★★ Advanced]`

Multi-speaker meeting transcription follows three architectures (Fig. 115(b)): **modular cascades (`TS-VAD → GSS → single-talker ASR`)**, **Serialized Output Training (`SOT`, inserting `<sc>` speaker-change tokens)**, and **diarization-conditioned LLMs (`DiCoW`, modulating Whisper via frame-level FDDT)**. Standardized scoring uses `cpWER` and `tcpWER` ([Chapter 11, §11.2](11_selection-guide.md#sec-11-2)). A **10-word ledger** shows why speaker attribution mistakes hurt twice. Suppose Speaker A says 6 words and Speaker B says 4. Recognizing every word cleanly yet assigning 3 of A's words to B counts 3 deletions on A and 3 insertions on B, spiking to **$60\%$ `cpWER`**.

<a id="same-meetings-transcript-scoring"></a>

On NOTSOFAR-1 dev-set-2, BUT/JHU's multichannel `Diarization + GSS + Whisper Medium` reaches `29.6%` tcpWER, beating `FDDT + Whisper Large` (`33.2%`). Offline scoring across three overlapped far-field slices of AMI ES2011a ($48.21\,\mathrm{s}$, $150$ reference words) underscores why both spatial enhancement and activity segmentation matter:

| Offline Pipeline | Ins / Del / Sub | cpWER | Compute Time (s) | RTF |
|---|---:|---:|---:|---:|
| Raw 1-mic segmented → Whisper Tiny | 23 / 14 / 46 | 55.3% | 11.73 | 0.24 |
| 2-mic GSS segmented → Whisper Tiny | 12 / 15 / 38 | **43.3%** | 32.64 | 0.68 |
| 2-mic GSS unsegmented full clip → Whisper Tiny | 103 / 14 / 41 | **105.3%** | 24.76 | 0.51 |
| 1-mic ESPnet Whisper Small SOT | 7 / 6 / 21 | 22.7% | 38.92 | 0.81 |
| 1-mic DiCoW v3.3 (oracle activity) | 2 / 8 / 15 | 16.7% | 158.18 | 3.28 |

Choose `TS-VAD + WPE + GSS + single-talker ASR` whenever you need playable per-speaker audio for QA, custom hotwords, or calibrated multi-mic arrays. Weigh `SOT` and `DiCoW` when only text matters and compute headroom supports higher per-speaker RTF.

<a name="sec-15-8"></a>

### 15.8 Engineering Troubleshooting and Selection Checklist

Pair this table with the book-wide architecture decision tree in [Chapter 11, §11.2 Fig. 108](11_selection-guide.md#sec-11-2) during live debugging:

| Field Symptom | Likely Root Cause | Quantitative Check and Fix |
|---|---|---|
| Bystanders leak during target silence | Scale-invariant SI-SDR only, or missing silent training chunks | Keep $15\%\text{--}25\%$ target-absent clips; enable Eq. (15-6) dual-state floor |
| Quiet or hoarse target speech gets muted | Over-strict gate or heavy silence weight causing **Silent Collapse** | Relax gate hysteresis; fuse spatial anchors so voiceprints do not veto alone |
| Unvoiced `s / sh / f` fricatives sound hollow | Two-slot network over-splits solo fricatives into Slot 2 | Add Eq. (15-8) zero-overlap bypass gate (e.g., $-18\,\mathrm{dB}$) |
| Loud hiss erupts when distance bubble turns on | Target lies beyond Fraunhofer boundary ($r_1\gg r_F$), $\mathrm{WNG}\propto d^4$ collapses | Plot Eq. (15-17) WNG; add Eq. (15-18) regularization or fall back to 1st-order beam |
| Meeting DER stalls around $20\%\text{--}30\%$ | Hard single-label clustering locked to Eq. (15-24) overlap floor | Upgrade to EEND-EDA, Powerset, or multichannel spatial–spectral TS-VAD |
| Word onsets vanish after pauses in AV mode | Camera lag ($+80\text{--}+150\,\mathrm{ms}$) feeds stale closed-lip frames | Calibrate $\Delta t_{\mathrm{av}}$ via clap-flash; add audio FIFO and Eq. (15-32) fallback |
| One coworker leaks consistently during silence | Crosstalk tainted enrollment under energy-only VAD pooling | Filter enrollment frames with Eq. (15-27) exclusive mask ([E15-14](#e15-14)) |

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

**Conditional Modulation, Speaker Backbones, and Target Speaker Extraction**

- Perez, E., Strub, F., de Vries, H., Dumoulin, V., & Courville, A. (2018), *FiLM: Visual Reasoning with a General Conditioning Layer*, AAAI 2018 ([arXiv:1709.07871](https://arxiv.org/abs/1709.07871)).
- Snyder, D., Garcia-Romero, D., Sell, G., Povey, D., & Khudanpur, S. (2018), *X-Vectors: Robust DNN Embeddings for Speaker Recognition*, ICASSP 2018, pp. 5329–5333 ([DOI](https://doi.org/10.1109/ICASSP.2018.8461375)).
- Desplanques, B., Thienpondt, J., & Demuynck, K. (2020), *ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification*, Interspeech 2020 ([arXiv:2005.07143](https://arxiv.org/abs/2005.07143)).
- Chen, S., et al. (2022), *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing*, *IEEE JSTSP*, 16(6), 1505–1518 ([DOI](https://doi.org/10.1109/JSTSP.2022.3188113)).
- Žmolíková, K., Delcroix, M., Ochiai, T., Kinoshita, K., Černocký, J., & Yu, D. (2023), *Neural Target Speech Extraction: An Overview*, *IEEE Signal Processing Magazine*, 40(3), 8–29 ([DOI](https://doi.org/10.1109/MSP.2023.3240008)).
- Žmolíková, K., et al. (2019), *SpeakerBeam: Speaker Aware Neural Network for Target Speaker Extraction in Speech Mixtures*, *IEEE JSTSP*, 13(4), 800–814 ([DOI](https://doi.org/10.1109/JSTSP.2019.2922820)).
- Wang, Q., et al. (2019), *VoiceFilter: Targeted Voice Separation by Speaker-Conditioned Spectrogram Masking*, Interspeech 2019 ([arXiv:1810.04826](https://arxiv.org/abs/1810.04826)).
- Delcroix, M., et al. (2020), *Improving Speaker Discrimination of Target Speech Extraction With Time-Domain SpeakerBeam*, ICASSP 2020 ([DOI](https://doi.org/10.1109/ICASSP40776.2020.9054683)).
- Ge, M., Xu, C., Wang, L., Chng, E. S., Dang, J., & Li, H. (2020), *SpEx+: A Complete Time Domain Speaker Extraction Network*, Interspeech 2020 ([arXiv:2005.04686](https://arxiv.org/abs/2005.04686)).
- Jenrungrot, T., Jayaram, V., Seitz, S. M., & Kemelmacher-Shlizerman, I. (2020), *The Cone of Silence: Speech Separation by Localization*, NeurIPS 2020 ([arXiv:2010.06007](https://arxiv.org/abs/2010.06007)).
- Borsdorf, M., Xu, C., Li, H., & Schultz, T. (2021), *Universal Speaker Extraction in the Presence and Absence of Target Speakers for Speech of One and Two Talkers*, Interspeech 2021, pp. 1469–1473 ([DOI](https://doi.org/10.21437/Interspeech.2021-1939)).
- Delcroix, M., et al. (2022), *Listen only to me! How well can target speech extraction handle false alarms?*, Interspeech 2022, pp. 216–220 ([DOI](https://doi.org/10.21437/Interspeech.2022-11252)).
- Veluri, B., Itani, M., Chan, J., Yoshioka, T., & Gollakota, S. (2023), *Semantic Hearing: Programming Acoustic Scenes with Binaural Hearables*, ACM UIST 2023 ([DOI](https://doi.org/10.1145/3586183.3606779)).
- Yu, J., Chen, H., Luo, Y., Gu, R., & Weng, C. (2023), *High Fidelity Speech Enhancement with Band-split RNN*, Interspeech 2023, pp. 2483–2487 ([DOI](https://doi.org/10.21437/Interspeech.2023-1433)).
- Gu, R., & Luo, Y. (2024), *ReZero: Region-Customizable Sound Extraction*, *IEEE/ACM TASLP*, 32, 2576–2589 ([DOI](https://doi.org/10.1109/TASLP.2024.3393713)).
- Quan, C., & Li, X. (2024), *SpatialNet: Extensively Learning Spatial Information for Multichannel Joint Speech Separation, Denoising and Dereverberation*, *IEEE/ACM TASLP*, 32, 1310–1323 ([DOI](https://doi.org/10.1109/TASLP.2024.3357036)).
- Zeng, B., & Li, M. (2025), *USEF-TSE: Universal Speaker Embedding Free Target Speaker Extraction*, *IEEE TASLP*, 33, 2110–2124 ([arXiv:2409.02615](https://arxiv.org/abs/2409.02615)).

**Near-Field Acoustic Distance Bubbles and Wearable Enhancement**

- Chatterjee, I., et al. (2022), *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022 ([DOI](https://doi.org/10.1145/3498361.3538933)).
- Chen, T., et al. (2024), *Hearable devices with sound bubbles*, *Nature Electronics*, 7, 1047–1058 ([DOI](https://doi.org/10.1038/s41928-024-01276-z)).

**Multi-Label Speaker Diarization, Streaming Extensions, and GSS**

- Boeddeker, C., et al. (2018), *Front-end Processing for the CHiME-5 Dinner Party Scenario*, CHiME-5 Workshop 2018 ([ISCA Archive](https://www.isca-archive.org/chime_2018/boeddecker18_chime.pdf)).
- Fujita, Y., et al. (2019), *End-to-End Neural Speaker Diarization with Permutation-Free Objectives*, Interspeech 2019 ([DOI](https://doi.org/10.21437/Interspeech.2019-2899)).
- Medennikov, I., et al. (2020), *Target-Speaker Voice Activity Detection: A Novel Approach for Multi-Speaker Diarization in a Dinner Party Scenario*, Interspeech 2020 ([arXiv:2005.07272](https://arxiv.org/abs/2005.07272)).
- Xue, Y., et al. (2021), *Online End-to-End Neural Diarization with Speaker-Tracing Buffer*, IEEE SLT 2021 ([DOI](https://doi.org/10.1109/SLT48900.2021.9383523)).
- Horiguchi, S., et al. (2022), *Encoder-Decoder Based Attractors for End-to-End Neural Diarization*, *IEEE/ACM TASLP*, 30, 1493–1507 ([DOI](https://doi.org/10.1109/TASLP.2022.3162080)).
- Horiguchi, S., et al. (2023), *Online Neural Diarization of Unlimited Numbers of Speakers Using Global and Local Attractors*, *IEEE/ACM TASLP*, 31, 706–720 ([DOI](https://doi.org/10.1109/TASLP.2022.3233237)).
- Plaquet, A., & Bredin, H. (2023), *Powerset Multi-Class Cross Entropy Loss for Neural Speaker Diarization*, Interspeech 2023 ([DOI](https://doi.org/10.21437/Interspeech.2023-205)).
- Park, T. J., et al. (2025), *Sortformer: A Novel Approach for Permutation-Resolved Speaker Supervision in Speech-to-Text Systems*, ICML 2025 ([arXiv:2409.06656](https://arxiv.org/abs/2409.06656)).
- Medennikov, I., Park, T. J., et al. (2025), *Streaming Sortformer: Speaker Cache-Based Online Speaker Diarization with Arrival-Time Ordering*, Interspeech 2025 ([arXiv:2507.18446](https://arxiv.org/abs/2507.18446)).
- Han, J., et al. (2025), *Leveraging Self-Supervised Learning for Speaker Diarization* (DiariZen), ICASSP 2025 ([arXiv:2409.09408](https://arxiv.org/abs/2409.09408)).

**Far-Field Audio–Visual Fusion, Meeting Benchmarks, and Joint Transcription**

- ITU-R Recommendation BT.1359-1 (1998), *Relative Timing of Sound and Vision for Broadcasting*.
- Ephrat, A., et al. (2018), *Looking to Listen at the Cocktail Party*, ACM SIGGRAPH 2018 ([arXiv:1804.03619](https://arxiv.org/abs/1804.03619)).
- Afouras, T., Chung, J. S., & Zisserman, A. (2018), *The Conversation: Deep Audio-Visual Speech Enhancement*, Interspeech 2018 ([arXiv:1804.04121](https://arxiv.org/abs/1804.04121)).
- Kanda, N., et al. (2019), *Auxiliary Interference Speaker Loss for Target-Speaker Speech Recognition*, Interspeech 2019, pp. 236–240 ([DOI](https://doi.org/10.21437/Interspeech.2019-1126); [paper PDF](https://www.isca-archive.org/interspeech_2019/kanda19_interspeech.pdf)).
- Kanda, N., et al. (2020), *Serialized Output Training for End-to-End Overlapped Speech Recognition*, Interspeech 2020 ([arXiv:2003.12687](https://arxiv.org/abs/2003.12687)).
- Pan, Z., Tao, R., Xu, C., & Li, H. (2021), *MuSE: Multi-Modal Target Speaker Extraction with Visual Cues*, ICASSP 2021 ([arXiv:2010.07775](https://arxiv.org/abs/2010.07775)).
- Lin, J., et al. (2023), *AV-SepFormer: Cross-Attention SepFormer for Audio-Visual Target Speaker Extraction*, ICASSP 2023 ([DOI](https://doi.org/10.1109/ICASSP49357.2023.10094306)).
- von Neumann, T., Boeddeker, C., Delcroix, M., & Haeb-Umbach, R. (2023), *MeetEval: A Toolkit for Computation of Word Error Rates for Meeting Transcription Systems*, CHiME-7 Workshop 2023 ([DOI](https://doi.org/10.21437/CHiME.2023-6)).
- Vinnikov, A., et al. (2024), *NOTSOFAR-1 Challenge: New Datasets, Baseline, and Tasks for Distant Meeting Transcription*, Interspeech 2024 ([DOI](https://doi.org/10.21437/Interspeech.2024-1788)).
- Polok, A., et al. (2026), *DiCoW: Diarization-Conditioned Whisper for Target Speaker Automatic Speech Recognition*, *Computer Speech & Language*, Vol. 95, 101841 ([DOI](https://doi.org/10.1016/j.csl.2025.101841)).

> **Cross-Chapter Baton**: All four Extended Topics are now complete. Use [Appendix A](16_appendix-symbols-math.md) for book-wide symbol and numerical lookup, [Appendix B](17_appendix-guide.md) for upstream-first triage and capstone exercises, and [Appendix C](18_appendix-advanced-math.md) for Gate 3 mathematical rescue cards.

---

> 📄 Page Info: 9 figures (also references Chapter 11, Figure 108) | [Back to Overview](00_overview.md)
