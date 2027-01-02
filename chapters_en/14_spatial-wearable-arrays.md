🌐 [简体中文](../chapters/14_spatial-wearable-arrays.md) ｜ **English**

> **Chapter 14 · Extended Topic III (Spatial Audio and Wearable Arrays)** | [Overview](00_overview.md) | Previous: [Chapter 13](13_distributed-enhancement.md) | Next: [Chapter 15](15_target-extraction-diarization.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m16)

---

## 14. Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to spatial and wearable audio** should audition the G11 real air-plus-bone and causal latency clinic in §14.1 first (with genuine Vibravox body conduction, official EBEN bandwidth extension, and 4 ms hearing-aid latency), then follow Pillar 1 and Pillar 2 across `§14.1–§14.10`. Skip `[★★ Advanced]` SH conversions and HOA decoding on a first pass. **Audio algorithm and wearable hardware engineers** can jump straight to [§14.2](#sec-14-2) (AmbiX/FuMa and rigid-sphere radial EQ), [§14.4](#sec-14-4) (DirAC and 3GPP IVAS MASA / MPEG-H), [§14.6](#sec-14-6) (BSM-iMagLS and SPARO), [§14.7](#sec-14-7) (BLCMV and BMWF-IC), and [§14.9–§14.10](#sec-14-9) (air–bone neural fusion, hybrid ANC+OEC, and Clarity / CHiME-9 ECHI / `StreamGTCRN` deployment).
> - **Three Time Tiers**: **Skim 30 min** (audition Clinic G11 and G02 and study Figures 218, 171–174, and 113–114) | **Deep Read 85 min** (work through both the spatial sound-field and wearable/hearing-aid pillars) | **Hands-On 120 min** (run `chapter14_exercises` for all 16 items and open the interactive wearable lab).
> - **Cross-Chapter Baton**: Following the spherical-harmonic pointer in [Chapter 5, §5.8](05_beamforming.md#sec-5-8) and narrowband cross-device links in [Chapter 13](13_distributed-enhancement.md), this chapter advances from mono pickup to **Pillar A (3D Ambisonic capture, Wigner-D rotation, IVAS MASA / MPEG-H coding, and BSM-iMagLS / neural binaural rendering)** and **Pillar B (cue-preserving binaural beamforming, Corcos wind defense, air–bone neural fusion, hybrid ANC+OEC, and ultra-low-latency hearing-aid deployment)**. Next, [Chapter 15](15_target-extraction-diarization.md) combines voiceprints, near-field distance bubbles, and lip-motion cues for conditional target extraction and multi-talker diarization.

Earlier chapters aimed for one clean mono waveform. Step into 3D Ambisonic capture, XR headsets, smart glasses, true-wireless (TWS) earbuds, and binaural hearing aids, and the goal shifts completely. Audio must sound clear while preserving full 3D direction, out-of-head externalization, and world-locked stability during head turns.

Meanwhile, wearable hardware faces severe physical limits. Apertures shrink below $2\,\mathrm{cm}$, head shadowing cuts $-10\text{--}-20\,\mathrm{dB}$, wind swamps outer mics, heads absorb $30\,\mathrm{dB}$ of cross-head RF, and $2\,\mathrm{ms}$ of hear-through latency carves metallic comb notches. Fulfilling the pointer from [Chapter 5, §5.8](05_beamforming.md#sec-5-8), this chapter consolidates the book's **spherical-harmonic and rigid-sphere acoustics** across two complete engineering pillars: 3D spatial sound-field rendering and wearable/hearing-aid micro-arrays.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Spatial Sound-Field Pillar (~45 min)** | `§14.1` (Clinic G11 + G02 link) → `§14.2` (FOA/HOA, AmbiX/FuMa, Eigenmike rigid sphere) → `§14.3` (Wigner-D counter-rotation and OLA smoothing) → `§14.4` (DirAC, 3GPP IVAS MASA, MPEG-H / MPEG-I) → `§14.5–§14.6` (BRIR, BSM-MagLS/iMagLS, WarpNet / SPARO) | Master spherical-harmonic sound fields, standardized parametric metadata codecs, and high-frequency magnitude least-squares binaural rendering |
| **Track 2 · Wearable & Hearing-Aid Pillar (~40 min)** | `§14.7` (BMVDR rank-1 collapse, BLCMV, BMWF-IC) → `§14.8` (Corcos wind model and fallback state machine) → `§14.9` (linear air–bone ceiling, EBEN / TRAMBA / VibOmni, OVD) → `§14.10` (hybrid ANC+OEC+hear-through, asymmetric WOLA, Clarity / CHiME-9 ECHI, `StreamGTCRN`) | Master binaural cue preservation, neural air–bone recovery, microsecond comb budgets, 2–5 ms asymmetric WOLA, and edge hearing-aid streaming |
| **Track 3 · `[★★ Advanced]` (Skip on First Pass)** | `§14.2` (real/complex SH bridge and $N_{\mathrm{sh}}=1,2,4$ radial EQ table), `§14.4` (diffuseness bounds and HOA $\max\text{-}r_E$ decoding), `§14.6` (MagLS monotonicity and iMagLS pseudocode), `§14.7` (BLCMV Lagrangian closed form) | Dive into SH conventions, energy-vector decoding, and joint optimization; spherical Helmholtz and Wronskian proofs live in [Math Toolbox Card M-16](../deep-dives_en/math-toolbox.md#card-m16) |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| FOA / HOA ($N_{\mathrm{sh}}$) | First-Order / Higher-Order Ambisonics (max order $N_{\mathrm{sh}}$) | $(N_{\mathrm{sh}}+1)^2$ spherical-harmonic channels under AmbiX (ACN + SN3D) |
| DirAC / IVAS MASA | Directional Audio Coding / 3GPP 5G Metadata-Assisted Spatial Audio | Encodes 1–2 downmix channels plus direction and diffuseness across 13.2–512 kbps |
| BRIR / BSM-iMagLS / SPARO | Binaural Room Impulse Response / Joint-ILD MagLS / Neural-Operator HRTF | Combines direct ITD, pinna spectral notches, binaural ILD, and fast personalization |
| BLCMV / BMWF-IC / OVD | Binaural LCMV / Coherence-Preserving Binaural MWF / Own-Voice Detection | Breaks pure-BMVDR in-head collapse and guards air–bone fusion from false triggers |
| ANC / OEC / NFMI / BLE | Active Noise Cancellation / Occlusion Effect Cancellation / Magnetic & BLE Links | Coordinates ear-canal feedback loops, microsecond comb limits, and cross-head links |
| $\mathbf A,\vec v_{\mathrm{p}},\varepsilon_{\mathrm{reg}},\vec v,\mathbf R_{nn}$ | Array manifold $\mathbf A$; particle velocity $\vec v_{\mathrm{p}}$; radial loading $\varepsilon_{\mathrm{reg}}$; noise $\vec v$ and covariance $\mathbf R_{nn}$ | Follows `N1–N10`; wavenumber $\kappa=2\pi f/c$, STFT indices `[k,\ell]` |

> **Scope and Reproducibility**: The primary listening desk connects the **G11 genuine air-plus-bone and causal latency clinic (five 16 kHz real WAV clips plus five spectrograms)** alongside **G02 measured binaural cues (SADIE II KU100 HRIR)** and the interactive [Wearable Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en) (featuring real 48 kHz voice comb-filtering sweeps). Pure-NumPy kernels live under `codes/chapters/ch14/`; run `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` to verify all 16 exercises. Full 3D $\mathrm{SO}(3)$ rotation and spherical-harmonic proofs reside in [Math Toolbox Card M-13](../deep-dives_en/math-toolbox.md#card-m13) and [Card M-16](../deep-dives_en/math-toolbox.md#card-m16).

<a name="sec-14-1"></a>

### 14.1 Listen First (30 Seconds): From Mono Enhancement to 3D and Wearable Hearing

#### Front-Page Listening Hook: Three Wearable Pain Points in Headphones (G11 Tour)

Before diving into equations, spend 30 seconds on headphones with **Audio Clinic G11** (five genuine 16 kHz recordings sourced from the CC BY 4.0 Vibravox synchronized air-plus-bone corpus and the official EBEN streaming demo, replacing artificial third-order low-pass proxies; full metadata live in the [real audio clinic metadata manifest](../assets/real_audio_clinic_v3/MANIFEST.json)):

| Track and Audio Link | Waveform & Spectrogram | Measured Physical Metrics | Core Listening Takeaway |
|---|---|---|---|
| 1. [Vibravox Real Synchronized Air Mic](../assets/real_audio_clinic_v3/audio/g11_vibravox_air_raw.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g11_vibravox_air_raw.webp) | 4.5 s, SRMR `14.01 dB`, RMS `-19.30 dBFS` | Full-bandwidth headset air capture with crisp sibilants, directly exposed to ambient noise and wind |
| 2. [Vibravox Synchronized Bone Sensor](../assets/real_audio_clinic_v3/audio/g11_vibravox_bone_raw.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g11_vibravox_bone_raw.webp) | 2–6 kHz vs. air **`-2.97 dB`** | Simultaneous forehead accelerometer pickup: naturally noise-immune with genuine cranial HF roll-off |
| 3. [Blind Welch RTF Air–Bone Fusion](../assets/real_audio_clinic_v3/audio/g11_blind_crossmodal_fusion.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g11_blind_crossmodal_fusion.webp) | Bone active **`0.495`**, crossover **`1400 Hz`** | Blind non-parametric RTF estimation fuses noise-immune bone lows with crisp air highs |
| 4. [EBEN Official Streaming Bone BWE](../assets/real_audio_clinic_v3/audio/g11_eben_demo_bwe_out.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g11_eben_demo_bwe_out.webp) | 2–6 kHz HF recovery **`+23.77 dB`** | Single-bone PQMF generative BWE reconstructs sibilants without any air mic, contrasting with linear fusion |
| 5. [Causal WOLA Latency Pair (L: 4 ms / R: 32 ms)](../assets/real_audio_clinic_v3/audio/g11_wearable_wola_4ms_vs_32ms.wav) | [Spectrogram](../assets/real_audio_clinic_v3/plots/g11_wearable_wola_4ms_vs_32ms.webp) | Left **`4.0 ms`** vs. Right **`32.0 ms`** | Stereo comparison illustrating causal hearing-aid latency budgets against open-ear acoustic leakage |

Pair this primary listening desk with two complementary reference sets:

- **Measured binaural spatial cues (linked G02, SADIE II KU100 HRIR x human speech)**: Compare [ITD only (0.505 ms right lead)](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav), [ILD only (4.43 dB head shadow)](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav), [full ITD+ILD $60^\circ$ right synergy](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav), and [ITD/ILD cue conflict](../assets/real_audio_clinic_v3/audio/g02_conflict.wav) to hear duplex localization theory firsthand before studying BRIR and BSM-iMagLS in §§14.5–14.6.
- **Controlled single-factor mechanism demonstrations (retained for conceptual isolation)**: Compare [pure BMVDR collapse](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) against [reference mixing at $\beta=0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav) (§14.7), [controlled outer air mic in wind](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav), [controlled third-order low-pass bone proxy](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav), and [controlled linear cross-modal fusion](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav) (§14.9), plus [2.0 ms hear-through delay](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) against [0.1 ms ultra-low delay](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) (§14.10). Treat the third-order low-pass clip strictly as a controlled mechanism illustration; genuine body-conducted acoustics are anchored on the Vibravox + EBEN clinic above. For interactive 48 kHz real-voice hear-through comb sweeps, open the [Wearable Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en).

| Device Form Factor | Typical Sensors | Target Output | Core Physical and Engineering Bottlenecks |
|---|---|---|---|
| Compact 3D capture | 4-capsule tetrahedron or 32/64-mic Eigenmike | Orthogonal SH channels and IVAS MASA streams | High-frequency aliasing $\kappa R\approx N_{\mathrm{sh}}$, open-sphere nulls, low-frequency EQ boost |
| Smart glasses / XR headsets | 4–7 irregular frame mics + 6DoF IMU | BSM-iMagLS binaural match or head-tracked audio | High-frequency phase-wrapping dips, head shadowing, motion-to-sound lag |
| Binaural hearing aids | 2–3 mics per ear + NFMI / BLE link | Denoised audio preserving ITD, ILD, and ambience | Pure-BMVDR in-head collapse, $\le 5\,\mathrm{ms}$ comb latency cap, $1\text{--}3\,\mathrm{mW}$ power |
| TWS voice and hear-through | Dual outer mics + in-ear / bone VPU / IMU | Wind-resistant uplink and natural transparency | Corcos turbulent decorrelation, bone HF roll-off, ANC/OEC coupling, microsecond comb notches |

<a name="sec-14-2"></a>

### 14.2 Spherical-Harmonic Sound Fields, First-Order Ambisonics (FOA), and Rigid Spheres

> **Book-Wide Spherical-Harmonic Physics Reference**: Fulfilling the pointer from [Chapter 5, §5.8](05_beamforming.md#sec-5-8), this section consolidates FOA/HOA coding, AmbiX versus FuMa conversion, tetrahedral and Lebedev sampling, open-sphere nulls, rigid-sphere scattering, and Tikhonov radial equalization. Underlying Helmholtz PDE and Wronskian proofs live in [Math Toolbox Card M-16](../deep-dives_en/math-toolbox.md#card-m16).

#### 1. FOA Directional Petals and 30-Second Virtual Cardioid Steering

Picture wrapping a transparent globe around the array center. Any 3D sound field decomposes into standard **directional petals** (spherical harmonics). Order $l=0$ is an omnidirectional sphere **$W$** capturing total pressure. Order $l=1$ adds three orthogonal figure-of-eight dipoles **$X, Y, Z$** along front–back ($+x$), left–right ($+y$), and up–down ($+z$). Together these four streams form **First-Order Ambisonics (FOA)**. Expanding up to order $N_{\mathrm{sh}}$ yields $(N_{\mathrm{sh}}+1)^2$ channels of **Higher-Order Ambisonics (HOA)**.

Following AmbiX / `SOFA` listener-local right-handed coordinates ($+x$ front, $+y$ left, $+z$ up; azimuth $\theta$ counterclockwise from $+x$ toward $+y$; elevation $\phi\in[-\pi/2,\pi/2]$ upward), the unit vector pointing toward a far-field source is:

$$\vec n_{\mathrm{src}}(\theta,\phi)
=\begin{bmatrix}n_x\\n_y\\n_z\end{bmatrix}
=\begin{bmatrix}
\cos\phi\cos\theta\\
\cos\phi\sin\theta\\
\sin\phi
\end{bmatrix}.\tag{14-1}$$

For a far-field plane wave with origin pressure $p$, ideal SN3D (Schmidt semi-normalized, unit dipole peak) FOA channels write in Cartesian `WXYZ` order and standard `ACN` order as:

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}
&=\begin{bmatrix}W & X & Y & Z\end{bmatrix}^\top
 =p\begin{bmatrix}1 & n_x & n_y & n_z\end{bmatrix}^\top,\\
\vec b_{\mathrm{ACN}}
&=\begin{bmatrix}W & Y & Z & X\end{bmatrix}^\top
 =p\begin{bmatrix}1 & n_y & n_z & n_x\end{bmatrix}^\top.
\end{aligned}\tag{14-2}$$

**Worked Example (30-Second Virtual Cardioid Steered to $+45^\circ$ Without Moving Hardware).** Let a horizontal source with $p=1$ produce $[W,X,Y]=[1,\cos\theta,\sin\theta]$. To synthesize a **virtual cardioid** aimed at $\theta_0=45^\circ$, combine $y = 0.5\,W + 0.5\,(\cos 45^\circ X + \sin 45^\circ Y) = 0.5\,W + 0.354\,X + 0.354\,Y$:

- Source on axis at $\theta=+45^\circ$: $y = 0.5 + 0.5\cos 0^\circ = \mathbf{1.000}$ (full pickup).
- Source dead ahead at $\theta=0^\circ$: $y = 0.5 + 0.354 = \mathbf{0.854}$ ($-1.4\,\mathrm{dB}$).
- Source behind at $\theta=-135^\circ$: $y = 0.5 + 0.5\cos 180^\circ = \mathbf{0.000}$ (exact rear null).

Figure 218(a) shows how the $W/X/Y/Z$ petals combine into this green $45^\circ$ virtual cardioid (Panels (b) and (c) on BRIR and four-stage spatialization follow in §14.5).

![Figure 218: First-Order Ambisonic directional petals and four-stage binaural BRIR externalization](../figures_en/fig218_foa_petals_and_binaural_brir.png)

#### 2. Tetrahedral A-to-B Encoding and Open- Versus Rigid-Sphere Radial EQ

Mounting four cardioid capsules on alternate cube corners (FLU, FRD, BLD, BRU—**A-format**) yields the regular tetrahedral direction matrix $\mathbf U\in\mathbb{R}^{4\times 3}$:

$$\begin{aligned}
\mathbf U
&=\bigl[\vec u_1,\vec u_2,\vec u_3,\vec u_4\bigr]^\top
 =\frac{1}{\sqrt{3}}\begin{bmatrix}
+1 & +1 & +1\\
+1 & -1 & -1\\
-1 & +1 & -1\\
-1 & -1 & +1
\end{bmatrix}.
\end{aligned}\tag{14-3}$$

Using $\vec 1_4^\top\mathbf U=\vec 0^\top$ and $\mathbf U^\top\mathbf U=\frac{4}{3}\mathbf I_3$, four capsules with directivity mix $\alpha\in(0,1)$ (Eq. (14-4)) decouple cleanly into `WXYZ` B-format by sums and differences (Eq. (14-5); for standard cardioids $\alpha=1/2$, $g_W=\frac{1}{2}$ and $g_1=\frac{\sqrt{3}}{2}\approx 0.866$; see [E14-01](#e14-01)):

$$\vec a=(1-\alpha)p\vec 1_4+\alpha p\mathbf U\vec n_{\mathrm{src}},\tag{14-4}$$

$$\begin{aligned}
\vec b_{\mathrm{WXYZ}}&=\mathbf E_{\mathrm{A}\to\mathrm{B}}\vec a,\qquad
\mathbf E_{\mathrm{A}\to\mathrm{B}}
=\begin{bmatrix}
g_W & g_W & g_W & g_W\\
g_1 & g_1 & -g_1 & -g_1\\
g_1 & -g_1 & g_1 & -g_1\\
g_1 & -g_1 & -g_1 & g_1
\end{bmatrix},\\
g_W&=\frac{1}{4(1-\alpha)},\qquad g_1=\frac{\sqrt{3}}{4\alpha}.
\end{aligned}\tag{14-5}$$

Physical spherical arrays have nonzero radius $R>0$. Under sphere-mean normalization ($b_0(0)=1$; full PDE and Wronskian proofs live in [Math Toolbox Card M-16](../deep-dives_en/math-toolbox.md#card-m16)), radial modal weights for acoustically transparent **open spheres** and solid **rigid spheres** are:

$$\begin{aligned}
b_0^{\mathrm{open}}(\kappa R)&=j_0(\kappa R)=\frac{\sin(\kappa R)}{\kappa R},\qquad
b_1^{\mathrm{open}}(\kappa R)=\mathrm{j}\,j_1(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)},\qquad
\big|b_0^{\mathrm{rigid}}(\kappa R)\big|=\frac{1}{\sqrt{1+(\kappa R)^2}}>0.
\end{aligned}\tag{14-6}$$

The physics is crisp. An **open sphere** hits an exact zero-order null at $\kappa R=\pi$ ($2R=\lambda$) where interior standing waves cancel ($b_0^{\mathrm{open}}(\pi)=0$), blowing up naive inversion noise. Switching to a solid **rigid sphere** blocks interior standing waves, removes every modal null across frequency, and boosts effective first-order low-frequency aperture by $3/2\times$ ($+3.52\,\mathrm{dB}$). Still, order-$l$ modes roll off as $(\kappa R)^l$ at low frequency (demanding $+6l\,\mathrm{dB/oct}$ boost), so **Tikhonov soft-limiting radial equalization** $d_l(\kappa R)=b_l^*/(|b_l|^2+\varepsilon_{\mathrm{reg}}^2)$ caps peak modal gain at $1/(2\varepsilon_{\mathrm{reg}})$ (e.g., $+20\,\mathrm{dB}$ at $\varepsilon_{\mathrm{reg}}=0.05$) and exports cleanly to short minimum-phase or linear-phase FIR filters.

![Figure 171: Tetrahedral First-Order Ambisonic encoding and open- versus rigid-sphere radial equalization](../figures_en/fig171_tetrahedron_foa_open_rigid_eq.png)

Figure 171 confirms both mechanisms. Panel (a) shows tetrahedral capsule placement and Eq. (14-5) A-to-B coding (with no extra `/4`). Panel (b) contrasts the red dashed open-sphere null at $\kappa R=\pi$ against null-free rigid-sphere curves (blue/purple), while green Tikhonov EQ ($\varepsilon_{\mathrm{reg}}=0.05$) caps low-frequency boost at $+20\,\mathrm{dB}$.

##### AmbiX Versus FuMa Conversion Table, Lebedev Quadrature, and Eigenmike Aliasing Limits

When chaining Ambisonic libraries across capture, rotation, and rendering, mixing up **AmbiX (modern standard)** and **FuMa (legacy B-format)** causes flipped images or a $3.01\,\mathrm{dB}$ omnidirectional gain offset. The exact first-order channel indices and scale factors are:

| SH Order $(n, m)$ | Physical Basis | ACN Index (AmbiX) | FuMa Index (Max Order 3) | SN3D $\to$ N3D Scale | SN3D $\to$ FuMa (`maxN`) Scale |
|---|---|---:|---:|---:|---:|
| $(0, 0)$ | Omni pressure $W$ | `0` ($W$) | `0` (`W`) | $1$ | $1/\sqrt{2} \approx 0.7071$ |
| $(1, -1)$ | Left dipole $Y$ | `1` ($Y$) | `2` (`Y`) | $\sqrt{3}$ | $1$ |
| $(1, 0)$ | Up dipole $Z$ | `2` ($Z$) | `3` (`Z`) | $\sqrt{3}$ | $1$ |
| $(1, +1)$ | Front dipole $X$ | `3` ($X$) | `1` (`X`) | $\sqrt{3}$ | $1$ |

Three practical checks prevent silent integration bugs. First, **ACN indexing** follows $\mathrm{ACN}=n^2+n+m$ to arbitrary order, whereas FuMa stops at order $3$ (16 channels) and cannot carry $N_{\mathrm{sh}}\ge 4$. Second, FuMa scales $W$ by $1/\sqrt{2}$ ($-3.01\,\mathrm{dB}$); feeding raw FuMa into an SN3D decoder corrupts cardioid nulls immediately. Third, `SOFA` uses elevation $\phi\in[-90^\circ,90^\circ]$, whereas libraries such as `spaudiopy` expect colatitude $\vartheta = 90^\circ - \phi\in[0,\pi]$, so always verify axis signs with unit test vectors.

Projecting discrete capsule pressures onto order-$N_{\mathrm{sh}}$ spherical harmonics relies on discrete quadrature orthogonality $\sum_{q=1}^{Q} w_q Y_{l,m}(\Omega_q)Y_{l',m'}(\Omega_q)=\delta_{ll'}\delta_{mm'}$. Arrays therefore adopt **spherical $t$-designs** (equal weights $w_q=4\pi/Q$) or **Lebedev quadrature nodes** (octahedrally symmetric grids with non-uniform weights $w_q$ minimizing node count for degree $2N_{\mathrm{sh}}$), subject to $Q\ge (N_{\mathrm{sh}}+1)^2$.

Above the spatial aliasing ceiling **$\kappa R \approx N_{\mathrm{sh}}$** ($f_{\mathrm{alias}}\approx N_{\mathrm{sh}}c/(2\pi R)$), higher-order spatial energy folds back into lower-order channels. On commercial rigid spheres ($R=4.2\,\mathrm{cm}$, $c=343\,\mathrm{m/s}$), **Eigenmike em32** ($Q=32$ capsules, $N_{\mathrm{sh}}=4$, 25 HOA channels) reaches $f_{\mathrm{alias}}\approx \mathbf{5.20\,\mathrm{kHz}}$, while **Eigenmike em64** ($Q=64$ capsules, $N_{\mathrm{sh}}=6$, 49 HOA channels) extends the aliasing ceiling to $f_{\mathrm{alias}}\approx \mathbf{7.80\,\mathrm{kHz}}$.

#### Real–Complex SH Bridge and Higher-Order Trade-Offs `[★★ Advanced]`

Standard SH normalizations relate by $Y_{l,m}^{\mathrm{N3D}}=\sqrt{2l+1}\,Y_{l,m}^{\mathrm{SN3D}}=\sqrt{4\pi}\,Y_{l,m}^{\mathrm{ortho}}$. Under SN3D, the addition theorem simplifies to $\sum_{m=-l}^l Y_{l,m}^{\mathrm{SN3D}}(\Omega_1)Y_{l,m}^{\mathrm{SN3D}}(\Omega_2)=P_l(\cos\gamma)$ (omitting Condon–Shortley sign flips so $X$ and $Y$ keep positive polarity). A 4-capsule tetrahedron is only a spherical $2$-design: at $\kappa R=0.5$ for a $45^\circ$ horizontal wave, vertical leakage already reaches $|Z|/|X|=\tan(\kappa R/\sqrt{6})\approx 20.7\%$ ([E14-02](#e14-02)). On a 32-capsule rigid sphere ($R=4.2\,\mathrm{cm}$, $\varepsilon_{\mathrm{reg}}=0.05$), raising $N_{\mathrm{sh}}$ narrows the mainlobe and lifts $f_{\mathrm{alias}}\approx N_{\mathrm{sh}}c/(2\pi R)$, yet unregularized low-frequency $\mathrm{WNG}/Q$ collapses rapidly, forcing smooth radial rollback below cutoff ([E14-16](#e14-16)):

| Order $N_{\mathrm{sh}}$ (Channels) | Max 3D DI / $-3\,\mathrm{dB}$ Beamwidth | Aliasing Scale $f_{\mathrm{alias}}$ | $\kappa R=0.5$ Unreg / Reg $\mathrm{WNG}/Q$ |
|---|---|---|---|
| $N_{\mathrm{sh}}=1$ ($4$ ch) | $6.02\,\mathrm{dB}$ / $104.9^\circ$ | $1.30\,\mathrm{kHz}$ | $-4.95\,\mathrm{dB}$ / $-4.88\,\mathrm{dB}$ |
| $N_{\mathrm{sh}}=2$ ($9$ ch) | $9.54\,\mathrm{dB}$ / $65.0^\circ$ | $2.60\,\mathrm{kHz}$ | $-19.18\,\mathrm{dB}$ / $-12.00\,\mathrm{dB}$ |
| $N_{\mathrm{sh}}=4$ ($25$ ch) | $13.98\,\mathrm{dB}$ / $37.7^\circ$ | $5.20\,\mathrm{kHz}$ | $-60.17\,\mathrm{dB}$ / $-12.03\,\mathrm{dB}$ |

<a name="sec-14-3"></a>

### 14.3 3D Sound-Field Rotation, Head-Tracked Counter-Rotation, and Latency Limits

Rotating an FOA scene requires no source separation. Leave omnidirectional $W$ unchanged and multiply $[X,Y,Z]^\top$ by the $Z$-$Y$-$X$ Euler matrix $\mathbf R_{\mathrm{scene}}=\mathbf R_z(\phi_z)\mathbf R_y(\phi_y)\mathbf R_x(\phi_x)\in\mathrm{SO}(3)$. Higher-order HOA uses block-diagonal Wigner-D matrices $\operatorname{blkdiag}(1,\mathbf D^{(1)},\ldots,\mathbf D^{(N_{\mathrm{sh}})})$. Quaternion SLERP lives in [Math Toolbox Card M-13](../deep-dives_en/math-toolbox.md#card-m13):

$$\begin{aligned}
\mathbf R_z(\phi_z)&=\begin{bmatrix}
\cos\phi_z & -\sin\phi_z & 0\\
\sin\phi_z & \cos\phi_z & 0\\
0 & 0 & 1
\end{bmatrix},\quad
\mathbf R_y(\phi_y)=\begin{bmatrix}
\cos\phi_y & 0 & \sin\phi_y\\
0 & 1 & 0\\
-\sin\phi_y & 0 & \cos\phi_y
\end{bmatrix},\quad
\mathbf R_x(\phi_x)=\begin{bmatrix}
1 & 0 & 0\\
0 & \cos\phi_x & -\sin\phi_x\\
0 & \sin\phi_x & \cos\phi_x
\end{bmatrix},
\end{aligned}\tag{14-7}$$

$$\vec b'_{\mathrm{WXYZ}}
=\begin{bmatrix}1 & \vec 0^\top\\ \vec 0 & \mathbf R_{\mathrm{scene}}(\phi_z,\phi_y,\phi_x)\end{bmatrix}\vec b_{\mathrm{WXYZ}}.\tag{14-8}$$

**Head tracking requires the inverse transpose $\mathbf R^\top$.** Suppose a TV sits ahead at $+x_w$. Turn your head left by $+90^\circ$ and your **right ear** faces the TV—meaning the TV moved to $-y_{\mathrm{head}}$ ($-90^\circ$) in head coordinates. World-locked rendering therefore applies $\mathbf R_{\mathrm{scene}}^\top$; forgetting the transpose swings the audio $180^\circ$ to the wrong ear (see [E14-03](#e14-03) and Fig. 172):

$$\vec b_{\mathrm{head}}
=\begin{bmatrix}1 & \vec 0^\top\\ \vec 0 & \mathbf R_{\mathrm{scene}}^\top(\phi_z,\phi_y,\phi_x)\end{bmatrix}\vec b_{\mathrm{world}}.\tag{14-9}$$

![Figure 172: World-locked Ambisonic head tracking showing why the inverse rotation matrix R^T is required](../figures_en/fig172_ambisonic_head_tracking_rt.png)

**Higher-Order Block-Sparse Wigner-D Rotation (ZYZ Euler / Quaternion) and OLA Click Smoothing**

For higher-order Ambisonics ($N_{\mathrm{sh}}\ge 2$), 3D rotation leaves each spherical-harmonic order invariant. The full rotation operator $\mathbf T_{\mathrm{SH}}(\mathbf q)\in\mathbb{R}^{(N_{\mathrm{sh}}+1)^2\times(N_{\mathrm{sh}}+1)^2}$ is strictly **block-diagonal sparse**: each order-$n$ block $\mathbf D^{(n)}\in\mathbb{R}^{(2n+1)\times(2n+1)}$ mixes only channels within order $n$. To accelerate real-time updates, renderers convert the head-tracker unit quaternion $\mathbf q$ into **$Z$-$Y$-$Z$ Euler angles $(\alpha,\beta,\gamma)$** and factor every block into three sparse steps:

$$\mathbf D^{(n)}(\alpha,\beta,\gamma)
=\mathbf D_z^{(n)}(\alpha)\,\mathbf D_y^{(n)}(\beta)\,\mathbf D_z^{(n)}(\gamma),\qquad n=1,\ldots,N_{\mathrm{sh}}.$$

Each $z$-axis matrix $\mathbf D_z^{(n)}(\alpha)$ performs independent $2\times 2$ planar rotations between paired indices $(m,-m)$ using only $\cos(m\alpha)$ and $\sin(m\alpha)$ ($O(n)$ multiply-adds per order), while $\mathbf D_y^{(n)}(\beta)$ follows Ivanic–Ruedenberg recurrence or a fixed $90^\circ$ axis swap around $z$-rotation. Block-sparse factorization lowers complexity from dense $O(N_{\mathrm{sh}}^4)$ to **$O(N_{\mathrm{sh}}^3)$**, cutting multiplications by more than 60% at third order (16 channels).

**OLA Matrix Crossfading Against Zipper Noise.** Head-tracker IMU rates ($50\text{--}200\,\mathrm{Hz}$) rarely align with audio block boundaries ($128\text{--}256$ samples). Hard-switching $\mathbf T_{\mathrm{SH}}(\mathbf q_{\ell-1})\to\mathbf T_{\mathrm{SH}}(\mathbf q_\ell)$ between blocks injects high-frequency steps audible as clicks or granular zipper noise during brisk head turns. Robust renderers combine quaternion SLERP at each frame midpoint with half-sine or Hann overlap-add (OLA) crossfading between consecutive rotated blocks, keeping 48 kHz head tracking click-free.

**Motion-to-Sound Latency Limits and Prediction Overshoot.** Even with the right matrix sign, accumulated IMU, BLE, and audio-buffer lag $\tau_{\mathrm{lag}}$ causes images to smear during quick head turns. At a brisk yaw speed $\dot\theta_{\mathrm{yaw}}=180^\circ/\mathrm{s}$, dynamic angular lag equals $\Delta\theta = \dot\theta_{\mathrm{yaw}}\tau_{\mathrm{lag}}$:

- **Low-latency link ($\tau_{\mathrm{lag}} = 20\,\mathrm{ms}$)**: Lag is only **$3.6^\circ$**, near the dynamic localization threshold, keeping images rock-steady.
- **High-latency Bluetooth link ($\tau_{\mathrm{lag}} = 80\,\mathrm{ms}$)**: Lag jumps to **$14.4^\circ$**, making the sound audibly chase the head.
- **Sudden-stop overshoot under linear prediction**: Extrapolating angular velocity by $\hat\tau=65\,\mathrm{ms}$ shrinks steady-turn lag to $2.7^\circ$, yet **stopping suddenly triggers a $\dot\theta_{\mathrm{yaw}}\hat\tau = 11.7^\circ$ reverse overshoot** (see [E14-15](#e14-15)). Practical XR headsets and spatial earbuds hold end-to-end head-tracking latency $\lesssim 30\text{--}50\,\mathrm{ms}$ and damp prediction on deceleration.

<a name="sec-14-4"></a>

### 14.4 Active Intensity, Diffuseness (DirAC), and HOA Loudspeaker Decoding

**Directional Audio Coding (DirAC; Pulkki 2007)** estimates dominant direction and ambient ratio at every STFT bin $[k,\ell]$. It uses origin pressure $p$ and 3D **particle velocity phasor $\vec v_{\mathrm{p}}$** ($\mathrm{m/s}$). By Euler's momentum equation $\mathrm{j}\omega\rho_0\vec v_{\mathrm{p}}=-\nabla p$, particle velocity points along **propagation direction** $\vec d_{\mathrm{prop}}=-\vec n_{\mathrm{src}}$, opposite to FOA dipoles:

$$\begin{aligned}
\vec v_{\mathrm{p}}
&=-\frac{p}{\rho_0 c}\vec n_{\mathrm{src}}
=+\frac{p}{\rho_0 c}\vec d_{\mathrm{prop}}
=-\frac{1}{\rho_0 c}\begin{bmatrix}X & Y & Z\end{bmatrix}^\top.
\end{aligned}\tag{14-10}$$

Time-averaged **active intensity** $\vec I_a$ (net energy flow, like a river), **reactive intensity** $\vec I_r$ (local sloshing energy), and **total energy density** $E$ (potential plus kinetic) are:

$$\begin{aligned}
\vec I_a&=\frac{1}{2}\operatorname{Re}\{p^*\vec v_{\mathrm{p}}\},\qquad
\vec I_r=\frac{1}{2}\operatorname{Im}\{p^*\vec v_{\mathrm{p}}\},\\
E&=\frac{|p|^2}{4\rho_0 c^2}+\frac{\rho_0\|\vec v_{\mathrm{p}}\|_2^2}{4}.
\end{aligned}\tag{14-11}$$

The source direction estimate is $\hat{\vec n}_{\mathrm{DOA}}=-\mathbb{E}[\vec I_a]/\|\mathbb{E}[\vec I_a]\|_2$, and dimensionless **diffuseness $\psi$** (bounded in $[0,1]$ since $cE-\|\vec I_a\|_2\ge\frac{1}{4}(|p|/\sqrt{\rho_0 c}-\sqrt{\rho_0 c}\,\|\vec v_{\mathrm{p}}\|_2)^2\ge 0$) is:

$$\psi = 1-\frac{\|\mathbb{E}[\vec I_a]\|_2}{c\,\mathbb{E}[E]}\in[0,1].\tag{14-12}$$

A single traveling plane wave yields $\psi=0$, whereas a standing wave or isotropic diffuse field yields $\psi=1$. For direct sound plus uncorrelated diffuse sound, $\psi=1/(1+\mathrm{DDR}_{\mathrm{lin}})$. Higher-order spherical arrays ($N_{\mathrm{sh}}\ge 2$) extend this via **COMEDIE** covariance-eigenvalue diffuseness estimation (Epain and Jin 2016). Watch the **multi-source failure mode**: one vector $\vec I_a$ blends two orthogonal equal waves into a phantom $45^\circ$ direction ($\psi=1-1/\sqrt{2}\approx 0.293$ at $\Delta\phi=90^\circ$), and two opposing waves cancel into $\psi=1$ pure reverberation (see Fig. 76 and [E14-05](#e14-05)).

![Figure 76: FOA intensity analysis showing two-wave interference, diffuseness mapping, and open-sphere modal limits](../figures_en/fig76_foa_intensity_diffuseness.png)

**DirAC Direct/Diffuse Synthesis and International Codecs: 3GPP IVAS MASA, MPEG-H 3D, and MPEG-I**

Once direction $\hat{\vec n}_{\mathrm{DOA}}[k,\ell]$ and diffuseness $\psi[k,\ell]$ are extracted, DirAC avoids rendering low-resolution raw FOA directly. Instead, it splits the omnidirectional stream into an energy-conserving **direct stream** and a **decorrelated diffuse stream**:

```text
FOA [W,X,Y,Z] -> [STFT/CLDFB] -+-> Intensity -> DOA (th,ph) + Diffuseness
                               |
  +----------------------------+---------------------------------------+
  | 1. Direct:  X_dir = sqrt(1-psi)*W -> VBAP / HRTF spatial panning   |
  | 2. Diffuse: X_dif = sqrt(psi)*W   -> Allpass / Velvet decorrelator |
  +------------------------+------------------------+------------------+
                           v                        v
                    [Spatial Mix & Smooth] -> [Synth FB] -> Output
```

This parametric model underpins **MASA (Metadata-Assisted Spatial Audio)** inside the 5G voice and audio standard **3GPP IVAS (TS 26.253 / TS 26.254 / Rel-19 TS 26.249)**. Rather than transmitting bandwidth-heavy HOA channels, MASA sends 1–2 backward-compatible mono or stereo transport channels alongside compact spatial metadata across **13.2–512 kbps**:

1. **Exact time–frequency grid**: At $f_s=48\,\mathrm{kHz}$ with **$20\,\mathrm{ms}$ frames (960 samples)**, a **60-bin CLDFB (Complex Low-Delay Filter Bank)** produces 16 time slots by 60 complex bands ($1.25\,\mathrm{ms}$ slot, $400\,\mathrm{Hz}$ bin). Parameters aggregate into **24 non-uniform MASA bands by 4 subframes ($5\,\mathrm{ms}$ each)**: Bands 0–19 keep $400\,\mathrm{Hz}$ spacing across $0\text{--}8\,\mathrm{kHz}$, while Bands 20–23 widen to $2000/2000/4000/8000\,\mathrm{Hz}$ across $8\text{--}24\,\mathrm{kHz}$.
2. **Physical metadata fields**: Each band–subframe block carries 1–2 spherically quantized directions $(\theta,\phi)$, direct and diffuse energy ratios $r_{\mathrm{dir}}\in[0,1]$ and $r_{\mathrm{diff}}=1-r_{\mathrm{dir}}$, plus **spread coherence** and **surround coherence** to separate point sources, wide instruments, and isotropic ambience.
3. **Four binaural renderers and Rel-19 Split Rendering**: TS 26.254 dispatches four engines by input format—**Parametric Binaural** (lowest compute for MASA and low-rate SBA via closed-form CLDFB covariance mixing), **FastConv** (block frequency convolution for mid/high-rate HOA), **Crend** (full-length BRIR externalization), and **TD Object Renderer** (time-domain B-spline fractional-ITD rendering for moving objects without block zipper artifacts). **Rel-19 TS 26.249 Split Rendering** offloads heavy pre-rendering to a phone or edge node and ships pose-correction metadata to glasses or earbuds for sub-millisecond local IMU refinement.

For broadcast, streaming, and 6DoF XR, ISO/IEC standardizes **MPEG-H 3D Audio (ISO/IEC 23008-3)**—combining channels, objects, and HOA scenes with listener-side dialogue control—and **MPEG-I Immersive Audio (ISO/IEC 23090-4)**, which adds 6DoF geometric acoustics:

```text
[Streams: Ch / Objects / HOA / MASA] + [6DoF Pose (x,y,z,q) & 3D Scene]
  |
  v 1. Core Decode & Metadata Parse (IVAS 26.253/254 | MPEG-H | MPEG-I)
  v 2. Geometric Physics (Distance / Doppler / Occlusion / Diffraction)
  v 3. Head-Tracked Counter-Rotation R^T + OLA + HRTF / BSM-iMagLS
  v 4. Externalized Binaural [L, R] (or Rel-19 Split Rendering)
```

Two protocol limits matter in practice. First, MASA tracks at most two dominant directions per time–frequency tile, so three or more equal-energy simultaneous sources collapse toward an energy centroid. Second, realistic AR room matching in MPEG-I 6DoF depends on accurate on-device estimation of the physical room's early reflections and $T_{60}$.

![Figure 258: End-to-end 3D spatial audio coding and binaural rendering loop spanning SH capture, IVAS MASA, and BSM-iMagLS](../figures_en/fig258_ivas_masa_dirac_bsm_flow.png)

Figure 258 connects rigid-sphere FOA/HOA capture and Wigner-D head-tracked rotation with DirAC and 3GPP IVAS MASA parametric coding and split-band BSM-iMagLS binaural rendering. The bottom IMU pose feedback loop updates both spherical counter-rotation and binaural lookup filters synchronously to keep head-tracking latency below $20\,\mathrm{ms}$.

#### HOA Loudspeaker Decoding and Gerzon's $\max\text{-}r_E$ Energy Vector `[★★ Advanced]`

For simultaneous multi-source playback, loudspeaker domes use fixed linear decoders: SAD or MMD for regular layouts, and energy-preserving EPAD ($\propto\mathbf U\mathbf V^\top$) or AllRAD (VBAP-mapped; Zotter and Frank 2012) for irregular theaters. Above $\approx 700\,\mathrm{Hz}$, speakers add incoherently in power, governed by **Gerzon's energy vector $\vec r_E$**. On a centrally symmetric $D$-dimensional spherical $3$-design with first-order gains $d_\ell(\vec n_s)=\frac{1}{L}(1+D g_1\vec u_\ell^\top\vec n_s)$, the energy vector and optimal $\max\text{-}r_E$ weight have exact closed forms (see [E14-14](#e14-14)):

$$\begin{aligned}
\vec r_E&=\frac{\sum_{\ell=1}^L d_\ell^2\vec u_\ell}{\sum_{\ell=1}^L d_\ell^2}
=\frac{2g_1}{1+D g_1^2}\vec n_s,\\
g_1^\star&=\arg\max_{g_1\ge 0}\|\vec r_E\|_2=\frac{1}{\sqrt{D}}
\quad\big(D=2:\;0.707;\;D=3:\;0.577\big).
\end{aligned}\tag{14-13}$$

General $N_{\mathrm{sh}}$-order 3D decoders pair **Basic** weights ($g_l=1$) below $700\,\mathrm{Hz}$ with **$\max\text{-}r_E$** weights above ($g_l\approx P_l(\cos\frac{137.9^\circ}{N_{\mathrm{sh}}+1.51})$, cutting rear power by $8.73\,\mathrm{dB}$ at first order), while large off-center theaters use non-negative **in-phase** decoding ($g_1=1/3$).

<a name="sec-14-5"></a>

### 14.5 BRIR Externalization, Irregular Wearable Arrays, and Binaural Signal Matching (BSM)

#### 1. Anatomy of a BRIR and Four-Stage Binaural Spatialization

Why does headphone audio sometimes feel trapped inside your skull (internalized) yet other times place a singer convincingly in the room (externalized)? The answer lies in the three temporal regions of a **Binaural Room Impulse Response (BRIR)** (see **Fig. 218(b)–(c)**):

1. **Direct sound ($0\text{--}10\,\mathrm{ms}$)**: Delivers interaural time difference (ITD) and level difference (ILD) for direction. Dry anechoic **HRTFs** alone, however, lack room cues and often feel flat or close to the head.
2. **Early reflections ($\approx 10\text{--}50\,\mathrm{ms}$)**: Distinct bounces off walls, desks, and ceilings arrive from different angles and delays, supplying room scale and distance cues that **push sound outside the head (externalization)**.
3. **Late reverberation ($>50\,\mathrm{ms}$)**: Dense multi-directional reflections decorrelate left and right ears (low interaural coherence), creating natural envelopment.

These stages define the **four-stage binaural evolution** in Figure 218(c):
- **Stage 1 (Mono / rank-1 beam collapse)**: Sound collapses into the center of the head.
- **Stage 2 (Dry HRTF / target-ITD only)**: Direction appears, yet sound remains dry and head-bound.
- **Stage 3 (Static BRIR / preserved ambient cues)**: Room externalization feels natural, yet the room spins with your head.
- **Stage 4 (Head-tracked $\mathbf R^\top$ + dynamic BRIR)**: The sound field stays world-locked and immersive.

**Linked Listening Check (G02, Measured SADIE II KU100 HRIR x Human Speech).** Audition the four measured KU100 clips to hear each duplex component in isolation: [ITD only (0.505 ms)](../assets/real_audio_clinic_v3/audio/g02_itd_only.wav) ([plot](../assets/real_audio_clinic_v3/plots/g02_itd_only.webp)) pulls low frequencies right while staying tonally flat; [ILD only (4.43 dB)](../assets/real_audio_clinic_v3/audio/g02_ild_only.wav) ([plot](../assets/real_audio_clinic_v3/plots/g02_ild_only.webp)) exposes contralateral high-frequency shadowing; [consistent ITD+ILD ($60^\circ$ right)](../assets/real_audio_clinic_v3/audio/g02_synergy_right.wav) ([plot](../assets/real_audio_clinic_v3/plots/g02_synergy_right.webp)) locks an externalized image; and [ITD/ILD conflict](../assets/real_audio_clinic_v3/audio/g02_conflict.wav) ([plot](../assets/real_audio_clinic_v3/plots/g02_conflict.webp)) splits the image apart. Standard public `SOFA` datasets include **SADIE II** (Apache-2.0, KU100 dummy head and human HRIR/BRIR), **HUTUBS** (CC BY 4.0, 96 subjects with 3D head meshes), and **SONICOM** (over 200 human subjects at 48 kHz).

#### 2. Head-Shadow Cutoff and Complex Binaural Signal Matching (BSM-LS)

Modeling an adult head as a rigid sphere of radius **$a \approx 8.75\,\mathrm{cm}$** (matching Fig. 113(b) in §14.9) sets the diffraction-to-shadow boundary $\kappa a = 1$ at $f_{\mathrm{hs}}=c/(2\pi a)\approx 624\,\mathrm{Hz}$. Above $\approx 620\,\mathrm{Hz}$, the contralateral ear enters a $-10\text{--}-20\,\mathrm{dB}$ acoustic shadow. Irregular glasses-mounted arrays therefore fit eardrum pressures directly from measured on-head manifolds (**BSM**).

Across $Q$ directions $\Omega_1,\ldots,\Omega_Q$, stack the $M$-mic **array manifold matrix $\mathbf A\in\mathbb{C}^{M\times Q}$** (book-wide symbol) and target-ear ($e\in\{\mathrm{L},\mathrm{R}\}$) HRTF vector $\vec p_e\in\mathbb{C}^{Q\times 1}$:

$$\begin{aligned}
\mathbf A&=\bigl[\vec a(\Omega_1),\ldots,\vec a(\Omega_Q)\bigr]
\in\mathbb{C}^{M\times Q},\\
\vec p_e&=\bigl[p_e(\Omega_1),\ldots,p_e(\Omega_Q)\bigr]^\top
\in\mathbb{C}^{Q\times 1}.
\end{aligned}\tag{14-14}$$

Writing $\hat{\vec p}_e^\top = \vec w_e^H\mathbf A$ and taking conjugate transposes gives $\mathbf A^H\vec w_e=\hat{\vec p}_e^*$ (do not drop the target conjugate $*$ or ear phases flip). With directional weights $\mathbf W_\Omega$ and diagonal loading $\varepsilon\ge 0$, **complex least-squares BSM (BSM-LS)** minimizes Eq. (14-15) with regularized normal matrix $\mathbf M_{\mathrm{reg}}=\mathbf A\mathbf W_\Omega\mathbf A^H+\varepsilon\mathbf I_M$:

$$\begin{aligned}
J_{\mathrm{LS}}(\vec w_e)
&=\bigl(\mathbf A^H\vec w_e-\vec p_e^*\bigr)^H
\mathbf W_\Omega\bigl(\mathbf A^H\vec w_e-\vec p_e^*\bigr)
+\varepsilon\|\vec w_e\|_2^2,
\end{aligned}\tag{14-15}$$

$$\begin{aligned}
\mathbf M_{\mathrm{reg}}
&=\mathbf A\mathbf W_\Omega\mathbf A^H+\varepsilon\mathbf I_M,\\
\vec w_{e,\mathrm{LS}}
&=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega\vec p_e^*.
\end{aligned}\tag{14-16}$$

![Figure 173: Wearable BSM high-frequency phase-mismatch amplitude collapse and MagLS circle-projection geometry](../figures_en/fig173_wearable_bsm_phase_collapse.png)

Figure 173 shows why BSM-LS breaks down above $1.5\,\mathrm{kHz}$. In Panel (a), frame mics sit centimeters from the ear canal, so high-frequency phase wraps rapidly with angle. In Panel (b), suppose a target lies at $-1$ in the complex plane while a low-rank array can output only the positive real axis. Matching magnitude at $+1$ incurs squared error $|1-(-1)|^2=4$, so **BSM-LS collapses amplitude to $0$** (error $1$), causing deep $6\text{--}12\,\mathrm{dB}$ high-frequency dips.

<a name="sec-14-6"></a>

### 14.6 High-Frequency Magnitude Least Squares (BSM-MagLS) and Phase Projection

By duplex hearing theory, human ears above $1.5\text{--}2\,\mathrm{kHz}$ rely mainly on ILD and pinna spectral magnitudes $m_{e,q}=|p_e(\Omega_q)|$ rather than fine absolute phase. **BSM-MagLS** (Schörkhuber et al. 2018; Madmoni et al. 2020/2025) relaxes each fixed target point into a target circle $|z|=m_{e,q}$ (green dashed circle in Fig. 173(b)) by introducing free phases $\vec\phi$:

$$\begin{aligned}
J_{\mathrm{MagLS}}(\vec w_e,\vec\phi)
&=\bigl\|\mathbf W_\Omega^{1/2}\bigl(\mathbf A^H\vec w_e
-\vec m_e\odot e^{-\mathrm{j}\vec\phi}\bigr)\bigr\|_2^2
+\varepsilon\|\vec w_e\|_2^2.
\end{aligned}\tag{14-17}$$

Two alternating steps drive monotonic descent (see [Math Toolbox Card M-15](../deep-dives_en/math-toolbox.md#card-m15))—solve the linear normal equations for fixed $\vec\phi^{(t)}$, then slide each target point along the synthesized ray:

$$\begin{aligned}
\vec w_e^{(t+1)}&=\mathbf M_{\mathrm{reg}}^{-1}\mathbf A\mathbf W_\Omega
\bigl(\vec m_e\odot e^{-\mathrm{j}\vec\phi^{(t)}}\bigr),\\
\phi_q^{(t+1)}
&=\angle\bigl(\vec w_e^{(t+1)H}\vec a(\Omega_q)\bigr),\qquad q=1,\ldots,Q.
\end{aligned}\tag{14-18}$$

Monotonicity follows directly from the triangle inequality $\big||z|-m\big|\le |z-m e^{-\mathrm{j}\phi}|$: aligning phase with $\vec w_e^H\vec a_q$ minimizes complex distance for fixed $\vec w_e$, and solving the regularized normal equations achieves the global minimum for fixed $\vec\phi$. To prevent cross-bin phase jumps from causing time-domain FIR pre-ringing, practical designs initialize high frequencies via upward **frequency recursion** ($\phi_q[k]=\angle(\vec w_e^H[k-1]\vec a_q[k])$) before alternating projection.

**Minimal Two-Mic, Three-Direction Example ([E14-06](#e14-06), [E14-07](#e14-07)).** Set $\mathbf W_\Omega=\mathbf I_3$ and $\varepsilon=0$ with unit target magnitudes and an inverted $0^\circ$ target phase:

$$\mathbf A
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.\tag{14-19}$$

BSM-LS yields $\vec w_{\mathrm{LS}}=[0.5,-0.5]^\top$, carving an exact **zero null** at $0^\circ$ (magnitudes $[0.707,\,0,\,0.707]^\top$, mean magnitude error $0.391$). Starting from zero phase, BSM-MagLS reaches $\vec w_{\mathrm{MagLS}}^{(1)}=[1,0]^\top$ in **1 step**, recovering $[1,1,1]^\top$ with zero magnitude error.

**BSM-iMagLS (2025) Joint Spectral-Derivative and ILD Optimization with Pseudocode**

Solving left and right ears independently in standard BSM-MagLS still leaves two perceptual defects. First, at lateral angles ($\theta=90^\circ$) where the contralateral ear sits deep in the head shadow, a $+2\,\mathrm{dB}$ left overshoot paired with a $-3\,\mathrm{dB}$ right undershoot compounds into a **$+5\,\mathrm{dB}$ ILD localization error**. Second, pointwise magnitude fitting can smooth over fine $6\text{--}12\,\mathrm{kHz}$ pinna notches essential for elevation and front–back discrimination.

**BSM-iMagLS** (Berebi et al., *IEEE/ACM TASLP* 2025, [arXiv:2501.18227](https://arxiv.org/abs/2501.18227)) couples $(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})$ in a single joint objective balancing monaural magnitude, frequency-axis spectral derivative, and explicit binaural ILD error:

$$\begin{aligned}
J_{\mathrm{iMagLS}}(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})
&=\sum_{e\in\{\mathrm{L},\mathrm{R}\}}\Bigl\|\mathbf W_\Omega^{1/2}\bigl(|\mathbf A^H\vec w_e|-\vec m_e\bigr)\Bigr\|_2^2
+\alpha_{\mathrm{deriv}}\sum_{e\in\{\mathrm{L},\mathrm{R}\}}\Bigl\|\mathbf W_\Omega^{1/2}\bigl(\partial_f|\mathbf A^H\vec w_e|-\partial_f\vec m_e\bigr)\Bigr\|_2^2\\
&\quad+\alpha_{\mathrm{ILD}}\sum_{q=1}^{Q} w_{\Omega,q}\left|20\log_{10}\frac{|\vec w_{\mathrm{L}}^H\vec a_q|+\delta}{|\vec w_{\mathrm{R}}^H\vec a_q|+\delta}-\mathrm{ILD}_{\mathrm{ref},q}\right|^2
+\varepsilon\bigl(\|\vec w_{\mathrm{L}}\|_2^2+\|\vec w_{\mathrm{R}}\|_2^2\bigr).
\end{aligned}$$

The offline design pipeline below exports causal short FIR lookup tables ready for on-device wearable DSPs:

```python
def solve_bsm_imagls(A_all, p_l_all, p_r_all, w_omega, f_cut_idx,
                     alpha_deriv=0.2, alpha_ild=0.5, reg=1e-3, steps=300):
    """Offline BSM-iMagLS filter design: A_all [F, M, Q], p_l_all/p_r_all [F, Q]."""
    # 1. Low-band BSM-LS (ITD) + high-band recursive MagLS smooth init (anti-pre-ringing)
    w_l, w_r = init_bsm_ls_and_recursive_magls(A_all, p_l_all, p_r_all, w_omega, f_cut_idx, reg)
    # 2. Joint differentiable optimization across k >= f_cut_idx (Adam / L-BFGS)
    for _ in range(steps):
        mag_l = np.abs(np.einsum("fmq,fm->fq", A_all[f_cut_idx:].conj(), w_l[f_cut_idx:]))
        mag_r = np.abs(np.einsum("fmq,fm->fq", A_all[f_cut_idx:].conj(), w_r[f_cut_idx:]))
        ref_l, ref_r = np.abs(p_l_all[f_cut_idx:]), np.abs(p_r_all[f_cut_idx:])
        loss_mag = weighted_mse(mag_l, ref_l, w_omega) + weighted_mse(mag_r, ref_r, w_omega)
        loss_der = (weighted_mse(np.diff(mag_l, axis=0), np.diff(ref_l, axis=0), w_omega)
                    + weighted_mse(np.diff(mag_r, axis=0), np.diff(ref_r, axis=0), w_omega))
        ild_hat = 20.0 * np.log10((mag_l + 1e-6) / (mag_r + 1e-6))
        ild_ref = 20.0 * np.log10((ref_l + 1e-6) / (ref_r + 1e-6))
        loss_ild = weighted_mse(ild_hat, ild_ref, w_omega)
        loss = loss_mag + alpha_deriv * loss_der + alpha_ild * loss_ild + reg * l2_norm(w_l, w_r)
        w_l, w_r = complex_optimizer_step(w_l, w_r, loss)
    # 3. Export phase-smoothed causal short FIR filter banks for wearable DSP lookup
    return freq_to_causal_fir(w_l), freq_to_causal_fir(w_r)
```

Production renderers splice low-frequency BSM-LS (ITD) with high-frequency BSM-MagLS/iMagLS (pinna spectrum and ILD). When inputs are already Ambisonic streams, use SH-domain **HOA-MagLS** for lightweight Wigner-D tracking; for irregular glasses, use mic-domain **BSM-iMagLS**. Keep $\alpha_{\mathrm{ILD}}$ balanced, as over-weighting ILD degrades monaural timbral flatness.

**Neural Binaural Rendering and HRTF Personalization: WarpNet, Perceptual Latents, and SPARO (2021–2026)**

Neural spatial rendering advances along two complementary fronts to tackle 6DoF dynamics and listener-specific ear geometry:

1. **End-to-end time-domain neural binaural synthesis (WarpNet; Richard et al., ICLR 2021 Oral)**: Direct waveform $\ell_2$ regression penalizes tiny phase shifts heavily and induces high-frequency roll-off. WarpNet introduces differentiable **Neural Time Warping** to factor out geometric propagation delay, ITD, and Doppler shifts explicitly, letting a 3-block, 10-layer causal dilated convolutional stack (conditioned on 7-D 3D pose) learn fine pinna notches and early reflections with explicit phase loss for real-time 48 kHz synthesis. Its weights remain tied to the captured head geometry, motivating personalized HRTF models.
2. **Neural-operator HRTF upsampling and perceptual latents (SPARO & MMDS, 2025–2026)**: Implicit neural fields (such as RANF) re-run an MLP per queried direction, creating bottlenecks under rapid head tracking. **SPARO** (Krishnan et al., 2026, [arXiv:2610.20400](https://arxiv.org/abs/2610.20400)) projects sparse measured directions onto compact spherical latent modes via cross-attention, applies global spherical self-attention, and decodes dense all-direction HRTFs in one parallel pass under joint LSD and ILD loss. On SONICOM and HUTUBS, SPARO runs **`15x`–`373x` faster** than RANF while lowering both LSD and ILD errors. In parallel, Zhang et al. (WASPAA 2025, [arXiv:2507.02815](https://arxiv.org/abs/2507.02815)) align latent HRTF spaces via metric multidimensional scaling (MMDS) to match human localization distances rather than raw log-spectral MSE. When sparse inputs omit rear or high-elevation points, extrapolated $>8\,\mathrm{kHz}$ pinna notches still rely on population priors and can allow occasional front–back confusions.

![Figure 288: High-frequency BSM-LS versus BSM-iMagLS error comparison and the SPARO neural-operator binaural rendering architecture](../figures_en/fig288_bsm_imagls_and_sparo_arch.png)

Figure 288 summarizes two advances in high-frequency binaural matching and HRTF upsampling, independently redrawn from Berebi et al. (2025, `arXiv:2501.18227`) and Krishnan et al. (2026, `arXiv:2610.20400`). Panel (a) shows BSM-iMagLS cutting both monaural magnitude and binaural ILD error above $1.5\,\mathrm{kHz}$, while Panel (b) outlines SPARO's single-pass parallel spherical neural-operator decoding.

<a name="sec-14-7"></a>

### 14.7 Binaural Spatial Collapse, Reference Mixing, and BLCMV / BMWF-IC

In binaural hearing aids and earbuds with reference mics $r_{\mathrm{L}},r_{\mathrm{R}}$, enforcing distortionless target response produces **Binaural MVDR (BMVDR)** filters whose left and right weights are strictly collinear ($\vec w_{\mathrm{R}}=\eta\vec w_{\mathrm{L}}$):

$$\vec w_{e,\mathrm{BMVDR}}
=\frac{\mathbf R_{nn}^{-1}\vec a}
{\vec a^H\mathbf R_{nn}^{-1}\vec a}a_{r_e}^*,
\qquad e\in\{\mathrm{L},\mathrm{R}\}.\tag{14-20}$$

That rank-one collinearity forces residual background noise to be linearly dependent across ears, pinning output interaural coherence at **$\mathrm{IC}_{\mathrm{out}}\equiv 1$** and collapsing the entire room into the center of the head. Three progressive engineering remedies restore externalized ambience:

1. **Reference microphone mixing (lowest compute)**: Blend $(1-\beta)$ of BMVDR with $\beta\in[0,1]$ of raw local reference mics. Target ITD and ILD remain **strictly distortionless** ($\tilde{\vec w}_e^H(\beta)\vec a=a_{r_e}$), while independent selectors $\vec e_{r_{\mathrm{L}}},\vec e_{r_{\mathrm{R}}}$ break rank-one collapse immediately:

$$\begin{aligned}
\tilde{\vec w}_{\mathrm{L}}(\beta)
&=(1-\beta)\vec w_{\mathrm{L},\mathrm{BMVDR}}+\beta\vec e_{r_{\mathrm{L}}},\\
\tilde{\vec w}_{\mathrm{R}}(\beta)
&=(1-\beta)\vec w_{\mathrm{R},\mathrm{BMVDR}}+\beta\vec e_{r_{\mathrm{R}}},
\end{aligned}\tag{14-21}$$

$$\begin{aligned}
\sigma_{e,\mathrm{out}}^2(\beta)&=\tilde{\vec w}_e^H(\beta)\,\mathbf R_{nn}\,\tilde{\vec w}_e(\beta),\qquad
r_{\mathrm{LR}}(\beta)=\tilde{\vec w}_{\mathrm{L}}^H(\beta)\,\mathbf R_{nn}\,\tilde{\vec w}_{\mathrm{R}}(\beta),\\
\mathrm{IC}_{\mathrm{out}}(\beta)&=\frac{|r_{\mathrm{LR}}(\beta)|}{\sqrt{\sigma_{\mathrm{L},\mathrm{out}}^2(\beta)\,\sigma_{\mathrm{R},\mathrm{out}}^2(\beta)}}.
\end{aligned}\tag{14-22}$$

2. **BLCMV (Binaural Linearly Constrained Minimum Variance)**: Best suited for localized **point interferers** (such as a loud neighbor). Add scaled directional constraints alongside target unity so each interferer is attenuated while keeping its outside bearing, at the cost of one spatial degree of freedom per locked source.
3. **BMWF-IC (Interaural-Coherence-Preserving Binaural MWF; Marquardt et al. 2015/2018)**: Tailored to **diffuse ambient noise**, augmenting the multichannel Wiener objective with an explicit coherence deviation penalty (or partial noise estimation with spectral postfiltering).

**Rigorous Proof of BMVDR Rank-1 Collapse, Closed-Form BLCMV Derivation, and BMWF-IC / Neural Cue Preservation**

Let the $M$-mic binaural array normalize target RTF to left reference $r_{\mathrm{L}}$ as $\vec a_{\mathrm{L}}=\vec a/a_{r_{\mathrm{L}}}$, with target interaural transfer function $\mathrm{ITF}_{\mathrm{tar}}\triangleq a_{r_{\mathrm{R}}}/a_{r_{\mathrm{L}}}$. By Eq. (14-20), the $M\times 2$ binaural filter matrix factors as $\mathbf W_{\mathrm{BMVDR}}=\vec w_{\mathrm{L},\mathrm{BMVDR}}\,[1,\;\mathrm{ITF}_{\mathrm{tar}}^*]$, which has rank $1$. For any positive-definite noise covariance $\mathbf R_{nn}$, the $2\times 2$ output residual noise matrix collapses to:

$$\mathbf R_{v,\mathrm{out}}
=\mathbf W_{\mathrm{BMVDR}}^H\mathbf R_{nn}\mathbf W_{\mathrm{BMVDR}}
=\bigl(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}}\bigr)
\begin{bmatrix}1 & \mathrm{ITF}_{\mathrm{tar}}^*\\ \mathrm{ITF}_{\mathrm{tar}} & |\mathrm{ITF}_{\mathrm{tar}}|^2\end{bmatrix}
\implies \mathrm{IC}_{\mathrm{out}}=\frac{\mathrm{ITF}_{\mathrm{tar}}^*}{|\mathrm{ITF}_{\mathrm{tar}}|}.$$

Hence $|\mathrm{IC}_{\mathrm{out}}|\equiv 1$ holds unconditionally, forcing all ambient noise onto the target's bearing and stripping away street-crossing awareness and binaural unmasking.

**Closed-Form BLCMV Lagrangian Derivation.** Suppose $K$ directional interferers have left-normalized RTFs $\vec b_1,\ldots,\vec b_K$ and true interaural transfer functions $\mathrm{ITF}_i$. Stack $\mathbf C=[\vec a_{\mathrm{L}},\vec b_1,\ldots,\vec b_K]\in\mathbb{C}^{M\times(K+1)}$ and enforce distortionless target cues plus scaled interferer preservation ($\vec w_{\mathrm{R}}^H\vec a_{\mathrm{L}}=\mathrm{ITF}_{\mathrm{tar}}$ and $\vec w_{\mathrm{R}}^H\vec b_i=\eta_i\mathrm{ITF}_i$ with $0<\eta_i<1$; taking conjugate transposes conjugates every $\mathrm{ITF}$ entry in the right-ear column):

$$\min_{\mathbf W\in\mathbb{C}^{M\times 2}}\ \operatorname{tr}\!\bigl(\mathbf W^H\mathbf R_{nn}\mathbf W\bigr)
\qquad\text{s.t.}\qquad
\mathbf C^H\mathbf W=\mathbf F
=\begin{bmatrix}
1 & \mathrm{ITF}_{\mathrm{tar}}^*\\
\eta_1 & \eta_1\mathrm{ITF}_1^*\\
\vdots & \vdots\\
\eta_K & \eta_K\mathrm{ITF}_K^*
\end{bmatrix}.$$

Form the Lagrangian $\mathcal L(\mathbf W,\mathbf\Lambda)=\operatorname{tr}(\mathbf W^H\mathbf R_{nn}\mathbf W)-\operatorname{tr}(\mathbf\Lambda^H(\mathbf C^H\mathbf W-\mathbf F))-\operatorname{tr}((\mathbf W^H\mathbf C-\mathbf F^H)\mathbf\Lambda)$ with multiplier matrix $\mathbf\Lambda\in\mathbb{C}^{(K+1)\times 2}$. Setting the Wirtinger gradient $\nabla_{\mathbf W^*}\mathcal L=\mathbf R_{nn}\mathbf W-\mathbf C\mathbf\Lambda=\mathbf 0$ yields $\mathbf W=\mathbf R_{nn}^{-1}\mathbf C\mathbf\Lambda$; substituting into $\mathbf C^H\mathbf W=\mathbf F$ gives the exact **BLCMV closed form**:

$$\mathbf W_{\mathrm{BLCMV}}=\mathbf R_{nn}^{-1}\mathbf C\bigl(\mathbf C^H\mathbf R_{nn}^{-1}\mathbf C\bigr)^{-1}\mathbf F.$$

Two verification checks confirm numerical and physical fidelity. First, at $K=0$ ($\mathbf C=\vec a_{\mathrm{L}}$, $\mathbf F=[1,\mathrm{ITF}_{\mathrm{tar}}^*]$), BLCMV reduces strictly to Eq. (14-20) with output target cue $(\vec w_{\mathrm{R}}^H\vec a_{\mathrm{L}})/(\vec w_{\mathrm{L}}^H\vec a_{\mathrm{L}})=(\mathrm{ITF}_{\mathrm{tar}}^*)^*=\mathrm{ITF}_{\mathrm{tar}}$ (zero ITD sign flip). Second, double-precision evaluation achieves machine-precision constraint residual $\|\mathbf C^H\mathbf W_{\mathrm{BLCMV}}-\mathbf F\|_F$ at **`7.85e-17`**. Respect the degree-of-freedom boundary **$M\ge K+2$**: a 4-mic binaural hearing aid preserves at most one target and two directional interferers; near $K+1\approx M$ or under heavy reverberation ($T_{60}>0.6\,\mathrm{s}$), add diagonal loading or combine with BMWF-IC.

**BMWF-IC and Neural Binaural Cue Preservation.** For diffuse background fields without discrete interferer bearings, BMWF-IC adds an explicit interaural coherence penalty to the multichannel Wiener cost:

$$\min_{\vec w_{\mathrm{L}},\vec w_{\mathrm{R}}}\ \mathcal J_{\mathrm{BMWF}}(\vec w_{\mathrm{L}},\vec w_{\mathrm{R}})
+\mu_{\mathrm{IC}}\left|\frac{\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{R}}}{\sqrt{(\vec w_{\mathrm{L}}^H\mathbf R_{nn}\vec w_{\mathrm{L}})(\vec w_{\mathrm{R}}^H\mathbf R_{nn}\vec w_{\mathrm{R}})}}-\mathrm{IC}_{\mathrm{in}}\right|^2.$$

In causal neural binaural enhancement (such as Clarity 5 ms hearing-aid and CHiME-9 ECHI 20 ms glasses pipelines), optimizing left and right SI-SDR independently also distorts natural spatial cues. Modern neural binaural front-ends therefore pair weight-shared dual-ear heads with explicit spatial cue losses $\lambda_{\mathrm{ILD}}\mathcal L_{\mathrm{ILD}}+\lambda_{\mathrm{IPD}}\mathcal L_{\mathrm{IPD}}$, maintaining accurate bearings within $5\text{--}20\,\mathrm{ms}$ causal latency budgets.

![Figure 174: Binaural MVDR spatial collapse and the envelopment versus noise-reduction trade-off of reference mixing beta](../figures_en/fig174_binaural_mvdr_collapse_beta.png)

Figure 174 pinpoints a practical sweet spot: on a 4-mic $1.2\,\mathrm{kHz}$ setup, **$\beta=0.25$** drops output coherence to $0.74$—returning background ambience outside the head—for only $-0.82\,\mathrm{dB}$ in monaural SNR gain. In the symmetric 2-mic model ($\gamma_{\mathrm{in}}=0.2$; [E14-08](#e14-08)), closed-form coherence obeys $\mathrm{IC}_{\mathrm{out}}(\beta)=\frac{3-2\beta^2}{3+2\beta^2}$, lowering $\mathrm{IC}$ to $0.714$ at $\beta=0.5$ while retaining $+1.55\,\mathrm{dB}$ SNR gain.

**Controlled Real-Voice Binaural Mechanism Check (Headphones Required):**

| Stereo Clip | Processing | Measured Residual Noise IC | Listening Impression |
|---|---|---:|---|
| 1. [Pure BMVDR Collapse](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) | Pure BMVDR ($\beta = 0$) | **$0.943$** | Residual noise locks in phase and collapses inside head center |
| 2. [BMVDR + Mixing $\beta=0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav) | $25\%$ raw binaural reference mixed back | **$0.618$** | Noise reduction barely budges while room width returns outside the ears |

**12-Line Core NumPy Micro-Code (FOA $45^\circ$ Virtual Cardioid + Binaural BMVDR Reference Mixing):**

```python
import numpy as np

# 1. FOA virtual cardioid: steer to +45 deg via [W, X, Y] weights alone
w_card = np.array([0.5, 0.5 * np.cos(np.pi / 4), 0.5 * np.sin(np.pi / 4)])
for ang in (45, 0, -135):                                       # On-axis=1.000, front=0.854, rear=0.000
    b = np.array([1.0, np.cos(np.deg2rad(ang)), np.sin(np.deg2rad(ang))])
    print(f"FOA({ang:+4d} deg) -> {w_card @ b:.3f}")
# 2. Binaural BMVDR + reference mixing beta: break IC=1 in-head collapse
a, R_nn = np.array([1.0, 1.0]), np.array([[1.0, 0.2], [0.2, 1.0]])
w_bm = np.linalg.solve(R_nn, a) / (a @ np.linalg.solve(R_nn, a))
for beta in (0.0, 0.25, 0.5):                                   # beta=0.5: IC 1.000->0.714, SNR=+1.55 dB
    wL = (1 - beta) * w_bm + beta * np.array([1.0, 0.0])
    wR = (1 - beta) * w_bm + beta * np.array([0.0, 1.0])
    ic = abs(wL @ R_nn @ wR) / np.sqrt((wL @ R_nn @ wL) * (wR @ R_nn @ wR))
    print(f"beta={beta:.2f}: IC={ic:.3f}, SNR_gain={10*np.log10(1/(wL@R_nn@wL)):+.2f} dB")
```

![Figure 77: High-frequency BSM-LS versus BSM-MagLS matching and binaural diffuse-noise coherence preservation](../figures_en/fig77_bsm_ls_vs_magls.png)

Figure 77 summarizes §§14.5–14.7 across four checks. Panel (a) shows MagLS filling Eq. (14-19)'s $0^\circ$ null in one step. Panel (b) shows BSM-LS dipping $>12\,\mathrm{dB}$ in the head shadow on a $4\,\mathrm{kHz}$ 4-mic ring while MagLS hugs the target. Panel (c) confirms monotonic MagLS descent, and Panel (d) plots the smooth $\mathrm{IC}_{\mathrm{out}}(\beta)$ versus monaural SNR trade-off.

<a name="sec-14-8"></a>

### 14.8 Turbulent Wind-Noise Physics on Compact Wearable Arrays

Outdoor wind noise does not travel at $c=343\,\mathrm{m/s}$. It consists of **local turbulent pseudo-pressure eddies** shedding off the pinna and drifting slowly at $U_c\approx 2\text{--}5\,\mathrm{m/s}$. By **Corcos (1964)**, wind coherence across mic spacing $d$ decays exponentially with convective wavenumber—opposite to the acoustic diffuse $\operatorname{sinc}$ kernel ([E14-09](#e14-09)):

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)
=\frac{\sin(2\pi fd/c)}{2\pi fd/c}.
\end{aligned}\tag{14-23}$$

For earbud spacing $d=1.5\,\mathrm{cm}$, $U_c=3\,\mathrm{m/s}$, and $\alpha_{\mathrm{long}}=0.14$, acoustic coherence at $250\,\mathrm{Hz}$ stays at $0.999$, while wind coherence drops to $0.333$ and plunges to $0.012$ by $1\,\mathrm{kHz}$. Consequently, a compact differential beamformer cancels $86\%$ of own-voice speech at $250\,\mathrm{Hz}$; restoring speech with $+17.3\,\mathrm{dB}$ of low-frequency EQ amplifies uncorrelated wind noise by over **$+20.3\,\mathrm{dB}$**.

**Full Corcos Streamwise/Cross-Stream Decay, Low-Frequency Coherence Detector, and Fallback State Machine**

On 2D glasses or earbud housings with streamwise separation $\Delta x$ and cross-stream separation $\Delta y$, the full complex Corcos spatial coherence includes **streamwise decay**, **steeper lateral decay** ($\alpha_{\mathrm{lat}}\approx 0.7\text{--}1.2 \gg \alpha_{\mathrm{long}}\approx 0.10\text{--}0.16$), and convective phase lag:

$$\Gamma_{\mathrm{wind}}(f,\Delta x,\Delta y)
=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f|\Delta x|}{U_c}
-\alpha_{\mathrm{lat}}\frac{2\pi f|\Delta y|}{U_c}\right)
\exp\!\left(-\mathrm{j}\frac{2\pi f\Delta x}{U_c}\right).$$

This physics yields a reliable **blind low-frequency coherence wind detector**. Between $100\text{--}500\,\mathrm{Hz}$, acoustic wavelengths exceed $0.68\,\mathrm{m}$ so cross-mic magnitude-squared coherence $\overline{\mathrm{MSC}}_{\mathrm{low}}$ stays near $1$; once turbulent wind strikes, $\overline{\mathrm{MSC}}_{\mathrm{low}}$ drops below $0.4$ while low-band power surges and windward/leeward mic levels diverge. Wearable front-ends pair windscreen meshes (shifting Strouhal shedding $f_{\mathrm{St}}=\mathrm{St}\,U/D$) with a three-state graceful fallback machine:

```text
[Dual-Outer 100-500 Hz Monitor: MSC_low + LF Power Ratio + Level Diff]
  |
  +-- MSC_low >= 0.75 (Calm)  -> State 0: Full diff / adaptive beam
  +-- 0.35 <= MSC_low < 0.75  -> State 1: Heavy loading -> DSB fallback
  +-- MSC_low < 0.35 (Strong) -> State 2: Freeze diff; leeward / bone
                                          (150-300 ms hysteresis guard)
```

<a name="sec-14-9"></a>

### 14.9 Cross-Modal Fusion of Outer Air Mics with In-Ear and Bone-Conduction Sensors

![Figure 113: Wearable micro-array acoustic anatomy and cross-modal own-voice propagation paths](../figures_en/fig113_wearable_own_voice_anatomy.png)

Figure 113 contrasts two complementary wearable paths. In Panel (a), outer air mics capture crisp broadband consonants yet suffer Corcos wind. Sealed in-ear mics and bone-conduction VPUs block wind and gain **ear-canal occlusion boost** ($|H_{\mathrm{occ}}|>1$) across $100\text{--}800\,\mathrm{Hz}$, yet roll off above $2\,\mathrm{kHz}$ ($|H_{\mathrm{occ}}|\ll 1$). In Panel (b), an adult head of radius **$a\approx 8.75\,\mathrm{cm}$** creates high-frequency shadowing (ILD) and diffraction delay (ITD), requiring on-head manifold BSM for 4-mic glasses.

Stack outer air mic $Y_{\mathrm{air}}$ and inner/bone sensor $Y_{\mathrm{in}}$ into $\vec y$, setting clean outer own-voice $S_{\mathrm{air}}$ as the timbral reference (tracking cross-modal transfer ratio $H_{\mathrm{occ}}$ during calm segments):

$$\begin{aligned}
\vec y&=\begin{bmatrix}Y_{\mathrm{air}}\\Y_{\mathrm{in}}\end{bmatrix}
=\vec c\,S_{\mathrm{air}}+\vec v,\qquad
\vec c=\begin{bmatrix}1\\H_{\mathrm{occ}}\end{bmatrix},\qquad
\mathbf R_{nn}=\mathbb{E}[\vec v\vec v^H].
\end{aligned}\tag{14-24}$$

Applying [Chapter 5, §5.3](05_beamforming.md#sec-5-3) and Wiener postfiltering yields **cross-modal MVDR and MMSE fusion weights** ([E14-10](#e14-10)):

$$\begin{aligned}
\vec g_{\mathrm{MVDR}}&=\frac{\mathbf R_{nn}^{-1}\vec c}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\qquad
\sigma_{\mathrm{out,MVDR}}^2=\frac{1}{\vec c^H\mathbf R_{nn}^{-1}\vec c},\\
\gamma_{\mathrm{out}}&=\phi_s\bigl(\vec c^H\mathbf R_{nn}^{-1}\vec c\bigr),\qquad
\vec g_{\mathrm{MMSE}}=\frac{\gamma_{\mathrm{out}}}{1+\gamma_{\mathrm{out}}}\vec g_{\mathrm{MVDR}}.
\end{aligned}\tag{14-25}$$

Under diagonal noise, output SINR equals the sum of both channels' SNRs (Maximum Ratio Combining, MRC). With $\phi_s=1$, under $250\,\mathrm{Hz}$ heavy wind ($H_{\mathrm{occ}}=2.0$, $\sigma_{\mathrm{air}}^2=4.0$, $\sigma_{\mathrm{in}}^2=0.04$), fusion suppresses the outer mic to weight $1/401$ and lifts SINR to **$+20.01\,\mathrm{dB}$**. At $4\,\mathrm{kHz}$ ($H_{\mathrm{occ}}=0.1$, $\sigma_{\mathrm{air}}^2=0.05$, $\sigma_{\mathrm{in}}^2=0.04$), the outer mic carries $80/81\approx 98.8\%$ of target gain and holds **$+13.06\,\mathrm{dB}$** SINR, avoiding the $+20\,\mathrm{dB}$ noise blowup of naive single-in-ear inverse EQ.

![Figure 78: Wearable wind resistance and cross-modal air/in-ear MVDR own-voice fusion](../figures_en/fig78_own_voice_fusion.png)

**Primary Genuine Air–Bone and Official EBEN Listening Clinic (G11, Zero Synthetic Low-Pass):**

| Genuine Recording | Sensor and Pipeline | Key Measured Metric | Listening Comparison |
|---|---|---|---|
| 1. [Vibravox Synchronized Air Ref](../assets/real_audio_clinic_v3/audio/g11_vibravox_air_raw.wav) | External headset air mic | SRMR `14.01 dB` | Full bandwidth and bright sibilants, without acoustic wind shielding |
| 2. [Vibravox Genuine Bone Sensor](../assets/real_audio_clinic_v3/audio/g11_vibravox_bone_raw.wav) | Simultaneous forehead accelerometer | 2–6 kHz **`-2.97 dB`** | Authentic cranial response: noise-immune lows with muffled high frequencies |
| 3. [Blind Welch RTF Fusion](../assets/real_audio_clinic_v3/audio/g11_blind_crossmodal_fusion.wav) | Zero-oracle non-parametric fusion | Active **`0.495`**, crossover `1400 Hz` | Estimates RTF blindly from speech frames, joining bone lows with air highs |
| 4. [EBEN Official Streaming BWE](../assets/real_audio_clinic_v3/audio/g11_eben_demo_bwe_out.wav) | Single-bone PQMF generative BWE | 2–6 kHz gain **`+23.77 dB`** | Regenerates sibilants from bone alone, showing the nonlinear BWE ceiling |

For controlled single-factor mechanism illustration (using a third-order low-pass bone proxy, distinct from the genuine Vibravox recordings above): [controlled wind outer air mic ($-4.00\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) | [controlled low-pass bone proxy ($+26.97\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) | [controlled linear fusion ($+24.59\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav).

**Information-Theoretic Ceiling of Linear Fusion and Neural Air–Bone Models: EBEN, TRAMBA, VibOmni, and OVD**

Equation (14-25) exposes an exact physical ceiling. Above $2\,\mathrm{kHz}$, skull and tissue damping drives $|H_{\mathrm{occ}}(f)|\to 0$ (commercial TWS IMUs sample at only $800\text{--}1600\,\mathrm{Hz}$, imposing a hard $400\text{--}800\,\mathrm{Hz}$ Nyquist cutoff). When broadband noise also swamps the outer air mic ($\mathrm{SNR}_{\mathrm{air}}\to 0$), effective SNR $\mathrm{SNR}_{\mathrm{eff}}=\mathrm{SNR}_{\mathrm{air}}+\mathrm{SNR}_{\mathrm{bone}}\to 0$, leaving linear filters unable to recover fricatives such as `/s/`, `/f/`, or `/sh/`. Crossing this wall calls for generative bandwidth extension and cross-modal neural fusion:

1. **EBEN (Lightweight PQMF Subband U-Net GAN for Bone BWE; Hauret et al., *IEEE/ACM TASLP* 2023, [arXiv:2303.10008](https://arxiv.org/abs/2303.10008))**: A fixed $M=4$-band pseudo-QMF bank downsamples $16\,\mathrm{kHz}$ body-conducted audio $4\times$ into four $2\,\mathrm{kHz}$ subbands. **EBEN discards the noisy top three bands and feeds only the valid low band ($P=1$) into a lightweight causal U-Net running at a 4 kHz rate**, sharply cutting edge compute. Training pairs three high-band PQMF discriminators with one MelGAN waveform discriminator under combined Hinge adversarial, multi-layer feature-matching, and reconstruction losses:

$$\mathcal L_G = -\mathbb E\bigl[D(G(x_{\mathrm{bc}}))\bigr]
+\lambda_{\mathrm{fm}}\sum_{d=1}^{4}\sum_{l=1}^{L_d}\frac{1}{N_{d,l}}\bigl\|D_d^{(l)}(y)-D_d^{(l)}(G(x_{\mathrm{bc}}))\bigr\|_1
+\lambda_{\mathrm{rec}}\mathcal L_{\mathrm{rec}}\bigl(y,G(x_{\mathrm{bc}})\bigr).$$

Its companion dataset **Vibravox** (Hauret et al., 2024, [arXiv:2407.11828](https://arxiv.org/abs/2407.11828), CC BY 4.0) records 188 speakers across five body-conduction sensors under 3D HOA noise at 48 kHz and supplies our G11 listening desk. Pure single-bone BWE still faces an information-theoretic limit: fricatives with near-identical low-frequency footprints (such as `/s/` vs. `/f/`) remain ambiguous, and jaw-clench transients can hallucinate high-band clicks.

2. **TRAMBA (Hybrid Transformer SAFiLM + Mamba Air–Bone Enhancement; Sui et al., 2024, [arXiv:2405.01242](https://arxiv.org/abs/2405.01242))**: Embeds scale-only attention modulation (**SAFiLM**, retaining dynamic scale $\gamma$ while omitting bias for amplitude stability) across 1D convolutional encoder/decoder stages, paired with a linear-complexity **$O(T)$ Mamba** bottleneck to track long-range harmonics. Two-stage transfer from degraded air speech to real bone/IMU corpora keeps total size **`< 20 MB`** with up to **`465x` faster** inference and gains up to `+7.3%` PESQ and `+1.8%` STOI on ABCS and Vibravox.
3. **VibOmni (Commercial TWS IMU Bone-Vibration + Air Fusion; He et al., *IEEE TMC* 2026, [arXiv:2512.02515](https://arxiv.org/abs/2512.02515))**: Addresses low-rate commercial IMUs ($800\text{--}1600\,\mathrm{Hz}$) and fit drift using dual causal encoders (16 kHz air STFT plus aligned low-band IMU spectra) joined by cross-modal gated attention. Bone vibrations anchor voice activity and pitch masks against competing talkers, while air mics preserve crisp sibilants—delivering up to **`+21%` PESQ**, **`+26%` SNR/SI-SDR**, **`~40%` relative WER reduction**, and **`31x` lower** mobile latency (complementing air-only wireless earbuds such as ClearBuds, [arXiv:2206.13611](https://arxiv.org/abs/2206.13611), which achieve $<64\,\mu\mathrm{s}$ binaural sync and $21.4\,\mathrm{ms}$ phone inference).
4. **OVD (Own-Voice Detection) Against Wind and Bystander False Triggers**: Air–bone fusion applies strictly when the wearer speaks. If a bystander talks while bone weighting stays active, speech drops out; conversely, footsteps or chewing send broadband shocks into bone sensors that trick energy-only VPU detectors into opening wind gates. Production earbuds combine low-band pitch-harmonicity tests (separating periodic glottal speech from impulsive chewing), air–bone cross-correlation gates, and in-ear speaker seal calibration into a closed-loop OVD.

| Paradigm | Physical Information Source | Extreme Broadband Noise | Typical Edge Cost & Models | Key Failure Boundary |
|---|---|---|---|---|
| Linear cross-modal MVDR / MMSE | Live air + bone physical weighting | Strong lows; highs hit Eq. (14-25) ceiling | Minimal ($<10\,\mathrm{kB}$ SRAM) | Needs live $H_{\mathrm{occ}}$ tracking and accurate OVD |
| Single-bone neural BWE | Low-band body signal + speech prior | Restores full-band clarity without air mic | 4x-decimated PQMF U-Net (EBEN) | Fricative `/s/` vs. `/f/` ambiguity and jaw-click artifacts |
| Dual-branch neural fusion | High-band air cues + bone noise anchor | Best overall clarity and low hallucination | `< 20 MB` / `31x` lower lag (TRAMBA / VibOmni) | Loose ear fit or heavy jogging shock requires bone down-weighting |

![Figure 289: Three generations of air-bone fusion speech enhancement architectures: EBEN, TRAMBA, and VibOmni](../figures_en/fig289_eben_tramba_vibomni_arch.png)

Figure 289 traces three generations of body-conducted and air–bone enhancement architectures, independently redrawn from Hauret et al. (2023), Sui et al. (2024), and He et al. (2025). The designs progress from PQMF single-bone bandwidth extension and SAFiLM–Mamba modeling to commercial TWS dual-branch air–IMU fusion gated by own-voice detection.

<a name="sec-14-10"></a>

### 14.10 Hear-Through Comb Filtering, ANC Coupling, and Narrowband Cross-Head Links

#### 1. Dual Hear-Through Paths and Microsecond Comb-Notch Limits

In transparency (hear-through) mode, passive acoustic leakage $g_{\mathrm{leak}}$ through the ear tip combines coherently at the eardrum with active playback $g_{\mathrm{ht}}$ delayed by ADC/DSP/DAC latency $\tau_{\mathrm{proc}}$ (Fig. 114):

![Figure 114: Physical dual paths of hear-through mode and the origin of eardrum comb filtering](../figures_en/fig114_hear_through_leakage_path.png)

$$\begin{aligned}
H_{\mathrm{total}}(f)&=g_{\mathrm{leak}}+g_{\mathrm{ht}}e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}},\\
|H_{\mathrm{total}}(f)|^2&=g_{\mathrm{leak}}^2+g_{\mathrm{ht}}^2+2g_{\mathrm{leak}}g_{\mathrm{ht}}\cos(2\pi f\tau_{\mathrm{proc}}).
\end{aligned}\tag{14-26}$$

Under matched polarity, every odd multiple of half a period carves a deep **comb notch** ([E14-11](#e14-11)):

$$f_m = \frac{2m+1}{2\tau_{\mathrm{proc}}},\qquad m=0,1,2,\ldots\tag{14-27}$$

A latency of $\tau_{\mathrm{proc}}=2.0\,\mathrm{ms}$ slices $9$ deep notches starting at $250\,\mathrm{Hz}$ every $500\,\mathrm{Hz}$ (metallic barrel sound). Pushing the first notch past the $1\,\mathrm{kHz}$ vowel core requires $\tau_{\mathrm{proc}}<0.5\,\mathrm{ms}$, and cutting $\tau_{\mathrm{proc}}\le 100\,\mu\mathrm{s}$ clears the voice band out to $5\,\mathrm{kHz}$ (see Fig. 79, the controlled clinic table below, and the real 48 kHz voice comb-filtering demo in the [Wearable Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en)).

**Hybrid ANC (FF+FB FxLMS) + Occlusion Effect Cancellation (OEC) + Ultra-Low-Latency Hear-Through Signal Flow.** In-ear buds and hearing devices run ANC, OEC, and hear-through jointly on a dedicated high-rate ($96\text{--}768\,\mathrm{kHz}$) time-domain hardware coprocessor isolated from frame-based uplink DSP:

```text
Ambient x(n) -> [Primary P(z) + Vent Leakage H_leak(z)] --------------+
  |                                                                   v (+)
  +-> [FF Mic] -+-> FF FxLMS W_ff(z) (Broadband ANC) --+      [Eardrum e(n)]
  |             +-> Hear-Through EQ H_ht(z) (<0.5 ms) -+            |
  |                                                    v (+)        v
  |  [Bone Voice] -> [Occlusion 100-800 Hz] -> [Rec S(z)] <-- [FB Mic]
  |                                                    ^            |
  |  [Playback/HA] -> [Secondary Cancel S_hat(z)] -----+- FB FxLMS + OEC
  +------------------- (OVD freezes FxLMS on own-voice; AFC guards howl)
```

Four design principles govern this hardware loop. First, **feedforward (FF)** `FxLMS` uses the outer mic to cancel broadband external noise before it reaches the eardrum. Second, **feedback (FB)** uses the inner error mic for low-band attenuation and extends directly to **Active Occlusion Effect Cancellation (OEC; Liebich and Vary 2022)**, suppressing the $100\text{--}800\,\mathrm{Hz}$ booming resonance of the wearer's own voice. Third, playback music or hear-through audio passes through a secondary-path estimate $\hat S(z)$ to subtract itself from the error mic so the feedback loop never cancels desired sound. Fourth, vented high-gain hearing aids add **adaptive feedback cancellation (AFC)** against acoustic howling and freeze `FxLMS` updates during OVD speech activity.

![Figure 259: Wearable earbud three-loop acoustic hardware integration: hybrid ANC, occlusion cancellation OEC, and ultra-low-latency hear-through](../figures_en/fig259_hybrid_anc_oec_hearthrough_flow.png)

Figure 259 details the hardware loop integrating hybrid ANC, active occlusion effect cancellation (OEC), and sub-$0.5\,\mathrm{ms}$ hear-through on a dedicated $96\text{--}768\,\mathrm{kHz}$ acoustic coprocessor. Residual ear-canal pressure $e(n)$ drives feedback adaptation continuously while $\hat S(z)$ cancels playback audio from the error mic so desired sound is never attenuated.

**2–5 ms Ultra-Low-Latency Asymmetric WOLA (Breaking the Hearing-Aid Wall).** A symmetric Hann window achieving $62.5\,\mathrm{Hz}$ resolution at $16\,\mathrm{kHz}$ requires $N=256$ ($16\,\mathrm{ms}$ algorithmic delay), violating the $5\,\mathrm{ms}$ hearing-aid ceiling. Commercial hearing-aid ASICs adopt **asymmetric WOLA** (Mauler and Martin 2007): retain a long $N=256$ analysis window $w_{\mathrm{a}}[n]$ for sharp frequency selectivity, pick a short tail window $g[m]=\sin^2(\pi m/M_{\mathrm{s}})$ spanning only the newest $M_{\mathrm{s}}=2H$ samples, and solve for the exact dual synthesis window $w_{\mathrm{s}}[n]$:

$$w_{\mathrm{s}}[n]=
\begin{cases}
0, & 0 \le n < N - M_{\mathrm{s}},\\
\dfrac{g[n-(N-M_{\mathrm{s}})]}{w_{\mathrm{a}}[n]}, & N - M_{\mathrm{s}} \le n < N,
\end{cases}\tag{14-28}$$

Because $w_{\mathrm{a}}[n]w_{\mathrm{s}}[n]\equiv g[n-(N-M_{\mathrm{s}})]$, exact COLA reconstruction holds at hop $H=M_{\mathrm{s}}/2$ while algorithmic latency drops from $N/f_s$ to the short synthesis tail:

$$T_{\mathrm{WOLA,asym}}=\frac{M_{\mathrm{s}}}{f_s}.\tag{14-29}$$

At $f_s=16\,\mathrm{kHz}$, $H=32$, and $M_{\mathrm{s}}=64$, $T_{\mathrm{WOLA,asym}}=4.0\,\mathrm{ms}$ ($2.0\,\mathrm{ms}$ at $H=16,M_{\mathrm{s}}=32$), preserving $62.5\,\mathrm{Hz}$ bin spacing inside the $5\,\mathrm{ms}$ ceiling. Audition G11 Track 5 ([causal WOLA latency pair: L=4.0 ms vs. R=32.0 ms](../assets/real_audio_clinic_v3/audio/g11_wearable_wola_4ms_vs_32ms.wav), [spectrogram](../assets/real_audio_clinic_v3/plots/g11_wearable_wola_4ms_vs_32ms.webp)) to hear this latency regime directly. Meanwhile, uplink frame-based WOLA at $16\,\mathrm{kHz}, N=256, H=128$ needs only $9.3\,\mathrm{kB}$ of SRAM for $3$-mic `complex64` covariances ([E14-12](#e14-12)).

**Controlled Real-Voice Hear-Through Check:**

| Real-Voice Clip | Hear-Through Delay | Comb-Notch Pattern | Listening Impression |
|---|---|---|---|
| 1. [Hear-Through 2.0 ms Delay](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) | $2.0\,\mathrm{ms}$ | First notch at $250\,\mathrm{Hz}$, repeating every $500\,\mathrm{Hz}$ | Distinct hollow metallic barrel coloration |
| 2. [Hear-Through 0.1 ms Ultra-Low Delay](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav) | $0.1\,\mathrm{ms}$ | First notch pushed out to $5000\,\mathrm{Hz}$ | Transparent, natural voice band free of hollowness |

![Figure 79: Comb-filtering notches from TWS hear-through latency combined with ear-canal acoustic leakage](../figures_en/fig79_hear_through_comb.png)

#### 2. Narrowband Ear-to-Ear Links: NFMI Versus 2.4 GHz and BLE LE Audio

Joining left and right earbuds or hearing aids into §14.7's 4-mic binaural array faces an awkward obstacle—your own head. **Because human head tissue is $\approx 70\%$ water, $2.4\,\mathrm{GHz}$ RF suffers $20\text{--}35\,\mathrm{dB}$ of through-head attenuation.** Wearable systems split across three wireless link architectures:

| Wireless Link | Carrier and Head-Propagation Physics | Net Bandwidth and Range | Impact on Binaural Front-End |
|---|---|---|---|
| **NFMI (Near-Field Magnetic Induction)** (hearing-aid mainstay) | $10\text{--}13\,\mathrm{MHz}$ non-radiative magnetic coupling; **virtually lossless through tissue**, microwatt draw | Ultra-narrowband (tens to hundreds of $\mathrm{kbit/s}$), range $<20\,\mathrm{cm}$ | Cannot ship raw multichannel streams; ideal match for [Chapter 13](13_distributed-enhancement.md)'s 1-stream compression or low-rate stats |
| **Ear-to-ear 2.4 GHz proprietary RF / BT mirroring** (TWS earbuds) | $2.4\,\mathrm{GHz}$ creeps around the head; vulnerable to hand blockage and burst drops | Hundreds of $\mathrm{kbit/s}$ to several $\mathrm{Mbit/s}$ | Strict duty-cycle limits for battery life; coherent cross-ear beams need instant fallback and SRO sync |
| **Host uplink: Classic HFP vs. BLE LE Audio (CIS/BIS)** | Classic HFP (`mSBC`/`LC3-SWB`) forces **mono uplink**; LE Audio `CIS` supports $80\,\mathrm{kbit/s}$ ($48\,\mathrm{kHz}$ LC3) stereo per channel | Several meters to host; measure end-to-end lag on hardware | Classic HFP collapses spatial cues on-bud; LE Audio and Auracast unlock independent binaural uplink and accessibility broadcast |

##### International Wearable and Hearing-Aid Benchmarks (Denk Hearpiece / EasyCom / SPEAR / Clarity CEC / CHiME-9 ECHI) and `StreamGTCRN` Edge Deployment

Shipping wearable and hearing-aid front-ends requires testing against real ear-canal variability and strict causal latency ceilings established by five flagship benchmarks:

| Benchmark / Corpus | Array Geometry and Acoustic Scenario | Causal Latency & Power Cap | Metrics and Milestone Findings |
|---|---|---|---|
| **Denk Hearpiece** (Zenodo [3733190](https://doi.org/10.5281/zenodo.3733190), CC BY-SA 4.0) | 25 human subjects + KEMAR 4-mic vented/occluded transfer functions and 87-dir HRTFs | Open-vent comb boundary $<5\,\mathrm{ms}$ | Quantifies individual ear-canal acoustics and vent low-pass leakage for realistic hear-through design |
| **EasyCom** ([arXiv:2107.04174](https://arxiv.org/abs/2107.04174)) | 6-mic AR glasses (4 frame + 2 binaural) in noisy restaurant conversations | Real-time head motion, low-SNR talkers | Canonical egocentric audiovisual + head-pose corpus exposing fixed-beam failures under quick turns |
| **SPEAR** ([challenge site](https://imperialcollegelondon.github.io/spear-challenge/)) | 6-mic head-worn glasses measured `Device_ATFs` with moving multi-talker scenes | Online low-latency head-tracked enhancement | Drives subspace hybrid beamforming and motion-tolerant binaural evaluation ([arXiv:2303.08967](https://arxiv.org/abs/2303.08967)) |
| **Clarity CEC1–3** ([official portal](https://claritychallenge.org/)) | 6-mic binaural BTE hearing aids (3 left + 3 right) + 2–3 interferers + head turns | **Strict $\le 5\,\mathrm{ms}$ causal algorithmic latency** ($1\text{--}3\,\mathrm{mW}$ target) | Anchored on **HASPI v2** / **HASQI v2**; CEC2 winner WavLab E009 ([arXiv:2302.07928](https://arxiv.org/abs/2302.07928), 4 ms window / 2 ms hop causal MC TF-GridNet) lifted NAL-R baseline HASPI from ~`0.25` to **`0.85`–`0.96`** |
| **CHiME-9 ECHI** ([arXiv:2609.26306](https://arxiv.org/abs/2609.26306)) | Real noisy restaurant 4-person conversations (~29 h): 7-mic Aria glasses + 4-mic hearing aids | **Strict $\le 20\,\mathrm{ms}$ causal algorithmic latency** | Evaluates STOI, PESQ, DNSMOS, HASPI, and human listening on natural head motion and multi-mic wearables |

Compressing STFT windows to $4\,\mathrm{ms}$ under Clarity degrades frequency spacing from $31.25\,\mathrm{Hz}$ to $250\,\mathrm{Hz}$, forcing heavy reliance on spatial cues and strict causal recurrence. Deploying lightweight neural front-ends onto companion chips or wearable DSPs hinges on **explicit streaming cache contracts**. Taking the ultra-light edge baseline **`StreamGTCRN`** (Rong et al., ICASSP 2024, [arXiv:2308.15165](https://arxiv.org/abs/2308.15165): `48.2K` params, `33 MMAC/s`, 512-point FFT, 256-sample hop, 33 ERB subbands), each frame call `forward(spec, conv_cache, tra_cache, inter_cache)` carries three persistent state tensors totaling only **`70.5 KiB`** of SRAM:

| Streaming Cache | Fixed Shape (Batch $B=1$) | Internal Slice Ownership and Deployment Contract |
|---|---|---|
| `conv_cache` | `(2, B, 16, 16, 33)` | Axis 0 is `[encoder, decoder]`; temporal history length $16=8(k_T-1)$ splits as `:2`, `2:6`, `6:16` for causal dilated rates $d_T\in\{1,2,5\}$ |
| `tra_cache` | `(2, 3, 1, B, 16)` | Axis 0 is `[encoder, decoder]`; axis 1 stores single-layer GRU states for the three `StreamTRA` temporal attention blocks |
| `inter_cache` | `(2, 1, B*33, 16)` | Two-stage `DPGRNN` inter-frame GRU hidden states preserved in parallel across all 33 ERB subbands |

Before shipping to an embedded NPU or C/ONNX runtime, run three verification checks: measure max pointwise parity between offline `GTCRN` and frame-by-frame `StreamGTCRN` on fixed random inputs to guarantee zero future leakage; verify silence-reset and packet-loss cache clearing to prevent state drift; and pair this lightweight post-filter with upstream BLCMV or air–bone fusion to balance power, latency, and spatial fidelity.

<a name="sec-14-11"></a>

### 14.11 Reproducible Code Entry Points, Synthetic Audio Comparisons, and Exercises (E14-01–E14-16)

- **Pure-NumPy kernels and exercise runner**: Source code and all 16 exercise checks live under `codes/chapters/ch14/`. Run `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` to verify `E14-01`–`E14-16`.
- **Deterministic $16\,\mathrm{kHz}$ dual-tone benchmarks** (mechanism tests containing $4\,\mathrm{kHz}$ pure tones; lower volume before listening): [Clean Ref](../codes/chapters/ch14/wearable_audio/wearable_clean_ref.wav) | [Outer Wind](../codes/chapters/ch14/wearable_audio/wearable_air_wind_2ch.wav) | [Occluded In-Ear](../codes/chapters/ch14/wearable_audio/wearable_inear_occluded.wav) | [Naive Inverse EQ](../codes/chapters/ch14/wearable_audio/wearable_inear_equalized.wav) | [Cross-Modal MVDR Fused](../codes/chapters/ch14/wearable_audio/wearable_fused_output.wav) | [Hear-Through 2 ms Comb](../codes/chapters/ch14/wearable_audio/wearable_hearthrough_comb.wav). Full synthesis recipes and library interface audits live in the [Exercises & Audio Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md) and [Frontier & Verification Manual](../codes/chapters/ch00/research_en/06_frontier_and_verification.md).

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch14/wearable_audio/MANIFEST.json).

| Study Tier | Exercise IDs | Core Skills |
|---|---|---|
| **Core Foundations & Derivations** | [E14-01](#e14-01)–[E14-11](#e14-11) | FOA coding and open-sphere nulls, head-tracked rotation, DirAC diffuseness, BSM-MagLS, reference-mixed IC, Corcos wind, cross-modal fusion, and comb notches |
| **★ Advanced & Cross-Chapter Extensions** | [E14-12](#e14-12)–[E14-16](#e14-16) | SoC compute/SRAM, 3-tier WAV check, `max-rE` decoding, `SOFA` head-tracking lag, and rigid-sphere $N_{\mathrm{sh}}=2$ HOA |

<a id="e14-01"></a>

#### E14-01: Tetrahedral A-Format to SN3D B-Format Encoding and Channel Ordering

**Problem.** Verify $\vec 1_4^\top\mathbf U = \vec 0^\top$ and $\mathbf U^\top\mathbf U = \frac{4}{3}\mathbf I_3$ in Eq. (14-3). At $\alpha = 0.5$, hand-calculate A-format responses to a unit wave at $\theta = 45^\circ, \phi = 0^\circ$ and encode into `WXYZ` and `ACN` SN3D B-format via Eq. (14-5).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-01">
<summary>Hint and Full Solution (Vol. 3 · E14-01)</summary>

- **Starting hint**: Compute $\vec 1_4^\top\mathbf U$ and $\mathbf U^\top\mathbf U$ directly from the $\pm 1/\sqrt{3}$ signs in Eq. (14-3), then substitute $\vec n_{\mathrm{src}}(\theta=45^\circ, \phi=0^\circ)$ into Eqs. (14-4)–(14-5) and reorder `[W,X,Y,Z]` to ACN `[W,Y,Z,X]`.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-01](../solutions_en/exercises/ch14.md#e14-01)
</details>

<a id="e14-02"></a>

#### E14-02: Open-Sphere Modal Null $\kappa R = \pi$ and Spatial Aliasing Ceiling

**Problem.** For open-sphere tetrahedral radius $R = 1.5\ \mathrm{cm}$ at $c = 343\ \mathrm{m/s}$, find: (1) first $b_0(\kappa R) = 0$ null $f_{\mathrm{null}}$; (2) $\kappa R = 1$ estimated aliasing scale $f_{\mathrm{alias}}$; (3) $|b_1(\kappa R)|$ and inverse-EQ dB boost at $f = 100\ \mathrm{Hz}$, plus the spherical 2-design discrete leakage boundary below $\kappa R = 1$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-02">
<summary>Hint and Full Solution (Vol. 3 · E14-02)</summary>

- **Starting hint**: Solve $\kappa R = 2\pi f R / c = \pi$ and $\kappa R = 1$ for $f_{\mathrm{null}}$ and $f_{\mathrm{alias}}$, then evaluate the small-argument spherical Bessel limit $j_1(\kappa R)\approx \kappa R / 3$ at $100\ \mathrm{Hz}$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-02](../solutions_en/exercises/ch14.md#e14-02)
</details>

<a id="e14-03"></a>

#### E14-03: Active 3D Scene Rotation Versus Head-Tracked Counter-Rotation

**Problem.** Given world Source A at $+x$ ($\vec b_A = [1, 1, 0, 0]^\top$) and Source B at $+y$ ($\vec b_B = [1, 0, 1, 0]^\top$): (1) rotate the scene actively by yaw $\phi_z = +90^\circ$; (2) hold the scene fixed while the wearer yaws left $\phi_z = +90^\circ$; (3) verify non-commutativity of $+90^\circ$ yaw and $+90^\circ$ pitch.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-03">
<summary>Hint and Full Solution (Vol. 3 · E14-03)</summary>

- **Starting hint**: Apply $\mathbf R_z(+90^\circ)$ for active scene rotation versus its transpose $\mathbf R_z^\top(+90^\circ)$ for head-tracked counter-rotation on $[X,Y,Z]^\top$, then compare $\mathbf R_y\mathbf R_z$ against $\mathbf R_z\mathbf R_y$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-03](../solutions_en/exercises/ch14.md#e14-03)
</details>

<a id="e14-04"></a>

#### E14-04: Endpoint Verification of Active Intensity, Reactive Intensity, and Diffuseness $\psi \in [0, 1]$

**Problem.** At $\rho_0 = c = 1$, compute $\vec I_a, \vec I_r, E, \psi$ for: (1) traveling wave $p = 1, \vec v_{\mathrm{p}} = [1, 0, 0]^\top$; (2) standing-wave pressure antinode $p = 2, \vec v_{\mathrm{p}} = \vec 0$; (3) pure quadrature reactive field $p = 1, \vec v_{\mathrm{p}} = [\mathrm{j}, 0, 0]^\top$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-04">
<summary>Hint and Full Solution (Vol. 3 · E14-04)</summary>

- **Starting hint**: Substitute each $(p, \vec v_{\mathrm{p}})$ pair directly into Eqs. (14-11)–(14-12) and track whether $p^*\vec v_{\mathrm{p}}$ is purely real, zero, or purely imaginary.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-04](../solutions_en/exercises/ch14.md#e14-04)
</details>

<a id="e14-05"></a>

#### E14-05: DirAC Direct/Diffuse Energy Split and Opposing-Talker Failure Mode

**Problem.** (1) Split $E = 1.0, \psi = 1 - 1/\sqrt{2}$ ($\Delta\phi = 90^\circ$) into $(1 - \psi)E$ and $\psi E$; (2) average two equal-power four-phase-orthogonal opposing sources along $+x$ and $-x$ ($0^\circ, 90^\circ, 180^\circ, 270^\circ$) to expose DirAC's multi-source boundary.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-05">
<summary>Hint and Full Solution (Vol. 3 · E14-05)</summary>

- **Starting hint**: Split $E$ into $(1-\psi)E$ and $\psi E$ first, then average $p^*\vec v_{\mathrm{p}}$ across the four quadrature snapshots to see how opposing equal-power waves cancel net active intensity $\mathbb E[\vec I_a]$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-05](../solutions_en/exercises/ch14.md#e14-05)
</details>

<a id="e14-06"></a>

#### E14-06: One-Step BSM-MagLS Exact Recovery and Monotonicity Verification

**Problem.** (1) On the two-mic three-direction array of §14.6 Eq. (14-19), run $1$ step of BSM-MagLS from zero initial phase and verify exact match to target magnitudes. (2) As a coarse-grid check alongside Figure 77(b)'s $Q = 72$ grid, run $25$ iterations of BSM-MagLS on a $2.5\ \mathrm{cm}$ 4-mic ring at $4\ \mathrm{kHz}$ across $Q = 12$ azimuths (target $1 + 0.60\sin\varphi$, $\varepsilon = 0.05$). Verify monotonic objective descent and lower magnitude MSE than BSM-LS.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-06">
<summary>Hint and Full Solution (Vol. 3 · E14-06)</summary>

- **Starting hint**: Run one alternating phase-projection step from zero phase on Eq. (14-19) to verify exact magnitude matching, then track objective monotonicity and weighted magnitude MSE over 25 iterations on the $4\ \mathrm{kHz}$ 4-mic ring ($Q=12$).
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-06](../solutions_en/exercises/ch14.md#e14-06)
</details>

<a id="e14-07"></a>

#### E14-07: Directional Quadrature Weighting vs. Tikhonov Regularization in BSM

**Problem.** On Eq. (14-19) with frontal priority $\mathbf W_\Omega = \operatorname{diag}(1, 4, 1)$, compare $\vec w$, $\|\vec w\|_2^2$, and frontal $|\hat p_2|$ at $\varepsilon = 0$ vs. $\varepsilon = 2.0$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-07">
<summary>Hint and Full Solution (Vol. 3 · E14-07)</summary>

- **Starting hint**: Substitute $\mathbf W_\Omega=\operatorname{diag}(1,4,1)$ into the weighted Tikhonov BSM-LS solution for Eq. (14-19), and compare $\vec w$, white-noise norm $\|\vec w\|_2^2$, and frontal $|\hat p_2|$ at $\varepsilon=0$ versus $\varepsilon=2.0$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-07](../solutions_en/exercises/ch14.md#e14-07)
</details>

<a id="e14-08"></a>

#### E14-08: Fine Trade-Off Between Interaural Coherence and Noise Reduction via Reference Mixing $\beta$

**Problem.** In §14.7 Eqs. (14-21)–(14-22)'s symmetric binaural model ($\gamma_{\mathrm{in}} = 0.2$), verify pure BMVDR ($\beta = 0$) coherence and gain, then solve for the minimum mixing ratio $\beta_{\min}$ enforcing $\mathrm{IC}_{\mathrm{out}} \le \mathrm{IC}_{\max} = 0.5$ along with retained monaural SNR gain.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-08">
<summary>Hint and Full Solution (Vol. 3 · E14-08)</summary>

- **Starting hint**: Plug $\gamma_{\mathrm{in}}=0.2$ into Eqs. (14-21)–(14-22) to check pure BMVDR coherence collapse at $\beta=0$, then solve $\mathrm{IC}_{\mathrm{out}}(\beta)\le 0.5$ for $\beta_{\min}$ and evaluate the retained monaural SNR gain.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-08](../solutions_en/exercises/ch14.md#e14-08)
</details>

<a id="e14-09"></a>

#### E14-09: Corcos Wind Coherence vs. Acoustic Diffuse Coherence Across Frequency

**Problem.** At $d = 1.5\ \mathrm{cm}, U_c = 3.0\ \mathrm{m/s}, \alpha_{\mathrm{long}} = 0.14, c = 343\ \mathrm{m/s}$, evaluate $\gamma_{\mathrm{wind}}(f)$ and $\gamma_{\mathrm{acoustic}}(f)$ across $f \in \{100, 250, 500, 1000, 2000\}\ \mathrm{Hz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-09">
<summary>Hint and Full Solution (Vol. 3 · E14-09)</summary>

- **Starting hint**: Evaluate the Corcos exponential decay $\exp(-2\pi f\alpha_{\mathrm{long}}d/U_c)$ alongside the diffuse acoustic field $\operatorname{sinc}(2fd/c)$ at all five frequencies using $d=1.5\ \mathrm{cm}$, $U_c=3.0\ \mathrm{m/s}$, and $c=343\ \mathrm{m/s}$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-09](../solutions_en/exercises/ch14.md#e14-09)
</details>

<a id="e14-10"></a>

#### E14-10: Cross-Modal MVDR and Wiener Post-Filtered MMSE Weights

**Problem.** Using the two parameter sets from §14.9 Eqs. (14-24)–(14-25) ($\phi_s = 1$)—low frequency $250\ \mathrm{Hz}$ ($H_{\mathrm{occ}} = 2.0$, $\mathbf R_{nn} = \operatorname{diag}(4.0, 0.04)$) and high frequency $4000\ \mathrm{Hz}$ ($H_{\mathrm{occ}} = 0.1$, $\mathbf R_{nn} = \operatorname{diag}(0.05, 0.04)$)—evaluate the Eq. (14-25) Wiener post-filter gains, $\vec g_{\mathrm{MMSE}}$, and minimum mean-square error $\mathrm{MSE}_{\mathrm{MMSE}}$, plus the naive single-in-ear noise inflation factor at $4000\ \mathrm{Hz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-10">
<summary>Hint and Full Solution (Vol. 3 · E14-10)</summary>

- **Starting hint**: Plug $\vec h=[1,H_{\mathrm{occ}}]^\top$ and diagonal $\mathbf R_{nn}$ into Eqs. (14-24)–(14-25) for both frequencies to find the Wiener gain, $\vec g_{\mathrm{MMSE}}$, and $\mathrm{MSE}_{\mathrm{MMSE}}$, then contrast with the $1/H_{\mathrm{occ}}^2$ noise inflation of naive in-ear inversion at $4000\ \mathrm{Hz}$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-10](../solutions_en/exercises/ch14.md#e14-10)
</details>

<a id="e14-11"></a>

#### E14-11: Hear-Through Comb-Notch Enumeration and Phase-Lag Ceiling

**Problem.** At $g_{\mathrm{leak}} = g_{\mathrm{ht}} = 1.0$: (1) list all notches in $[0, 4500]\ \mathrm{Hz}$ at $\tau_{\mathrm{proc}} = 2.0\ \mathrm{ms}$; (2) find the maximum active-to-passive arrival delay $\tau_{\max}$ keeping their phase lag $\le 30^\circ$ ($\pi/6\ \mathrm{rad}$) across $f \le 2000\ \mathrm{Hz}$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-11">
<summary>Hint and Full Solution (Vol. 3 · E14-11)</summary>

- **Starting hint**: Form the equal-gain sum $1+e^{-\mathrm{j}2\pi f\tau_{\mathrm{proc}}}$, set $2\pi f\tau_{\mathrm{proc}}=(2k+1)\pi$ to list all notches in $[0,4500]\ \mathrm{Hz}$, and solve $2\pi f\tau_{\max}\le\pi/6$ at $f=2000\ \mathrm{Hz}$ for $\tau_{\max}$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-11](../solutions_en/exercises/ch14.md#e14-11)
</details>

<a id="e14-12"></a>

#### E14-12: Ultra-Low-Power Compute, SRAM, and Frame-Cadence Budgets

**Problem.** Compare two pipelines on the same wearable audio SoC. (1) Consider a 3-channel (dual outer air mics + single in-ear mic) uplink WOLA cross-modal pipeline at $f_s = 16\ \mathrm{kHz}$, FFT length $N = 256$, and hop $H = 128$. Compute window duration, frame hop cadence, non-negative FFT bin count, and SRAM bytes for `complex64` noise covariances. (2) Consider a $16$-tap mono time-domain Hear-Through FIR at $96\ \mathrm{kHz}$. Compute sample period and MAC/s.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-12">
<summary>Hint and Full Solution (Vol. 3 · E14-12)</summary>

- **Starting hint**: For uplink WOLA, compute $N/f_s$, $H/f_s$, $N/2+1$ bins, and $8$-byte `complex64` storage for $3\times 3$ covariances per bin; for the $96\ \mathrm{kHz}$ FIR, compute $1/f_s$ and $16\times f_s$ MAC/s.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-12](../solutions_en/exercises/ch14.md#e14-12)
</details>

<a id="e14-13"></a>

#### E14-13: Three-Tier Reconciliation Across All Six Wearable Synthetic WAVs

**Problem.** Run `E14-13` in `chapter14_exercises` to verify steady-window $[1600, 30400)$ analytical, `float64`, and 16-bit PCM MSEs across `wearable_air_wind_2ch` (Ch 0), `wearable_inear_equalized`, `wearable_fused_output`, and `wearable_hearthrough_comb` relative to `wearable_clean_ref`. Explain the $\approx 7.83 \times 10^{-9}$ causal boundary delta ($4000\ \mathrm{Hz}$ projection delta $\approx 3.64 \times 10^{-8}$) on `wearable_hearthrough_comb`.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-13">
<summary>Hint and Full Solution (Vol. 3 · E14-13)</summary>

- **Starting hint**: Compare steady-window MSEs across analytical, `float64`, and PCM16 tiers first, then inspect how a finite causal delay at the start of the taper window leaves a tiny transient tail inside `[1600, 30400)`.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-13](../solutions_en/exercises/ch14.md#e14-13)
</details>

<a id="e14-14"></a>

#### E14-14: First-Order Ambisonic Energy-Vector ($\max\text{-}r_E$) Decoding and Sidelobe Suppression

**Problem.** Consider an $L$-loudspeaker centrally symmetric $D$-dimensional spherical 3-design isotropic layout whose first and third directional moments vanish ($\sum_\ell \vec u_\ell = \vec 0$, $\sum_\ell (\vec u_\ell^\top \vec n_s)^2 \vec u_\ell = \vec 0$) with second moment $\mathbf U^\top\mathbf U = \frac{L}{D}\mathbf P_D$. The unit source direction lies in the layout's span, so $\mathbf P_D\vec n_s=\vec n_s$. Here $D = 2$ uses a horizontal regular hexagon ($L = 6, \mathbf P_2 = \operatorname{diag}(1, 1, 0)$) and $D = 3$ uses a regular octahedron ($L = 6, \mathbf P_3 = \mathbf I_3$; §14.2's 4-point tetrahedron is only a 2-design).

A first-order decoder feeds loudspeaker $\ell$ with dipole weight $g_1 \ge 0$. (1) Prove that the sum of squared feed gains $\sum_\ell d_\ell^2$ is independent of $\vec n_s$, derive Gerzon's energy vector $\vec r_E$, and find optimal $g_1^{\star}$ maximizing $\|\vec r_E\|_2$ for $D = 2, 3$. (2) For $\vec n_s = [1, 0, 0]^\top$, evaluate $\|\vec r_E\|_2$, minimum gain, and rear feed power relative to Basic under Basic ($g_1 = 1$), $\max\text{-}r_E$, and in-phase ($g_1 = 1/D$) decoding. Use the same zero-order feed gain $1/L$ in each mode.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-14">
<summary>Hint and Full Solution (Vol. 3 · E14-14)</summary>

- **Starting hint**: Use the 3-design first-, second-, and third-moment identities to eliminate source-direction dependence from $\sum_\ell d_\ell^2$ and $\vec r_E$, differentiate $\|\vec r_E(g_1)\|_2$ for optimal $g_1^\star$ at $D=2,3$, and compare rear power across Basic, $\max\text{-}r_E$, and in-phase modes.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-14](../solutions_en/exercises/ch14.md#e14-14)
</details>

<a id="e14-15"></a>

#### E14-15: SOFA Binaural Coordinate Conventions and Head-Tracking Latency Bounds

**Problem.** (1) Under AES69-2022 (`SOFA 2.1`) `SimpleFreeFieldHRIR`, `ReceiverPosition` uses listener-local coordinates ($+x$ front, $+y$ left, $+z$ up) while `ListenerView`/`ListenerUp` give global directions; spherical triplets `[az_deg, el_deg, r_m]` convert via $x = r\cos\phi\cos\theta$, $y = r\cos\phi\sin\theta$, and $z = r\sin\phi$. Compute exact Cartesian coordinates for `[30, 45, 1.5]`, and diagnose the failures triggered under default pose by omitting `Type = "spherical"` on receiver matrix $\begin{bmatrix}90 & 0 & 0.09\\ -90 & 0 & 0.09\end{bmatrix}$ versus swapping ears to $\begin{bmatrix}0 & -0.09 & 0\\ 0 & +0.09 & 0\end{bmatrix}$.

(2) For a horizontal-plane ($\phi = 0^\circ$) unit plane wave $\lvert p\rvert = 1$ under head yaw rate $\dot\theta_{\mathrm{yaw}} = 180^\circ/\mathrm{s}$, derive angular lag and FOA chord error for $\tau_{\mathrm{lag}} = 20\ \mathrm{ms}$, $80\ \mathrm{ms}$, and $\hat\tau = 65\ \mathrm{ms}$ linear lookahead (including steady lag and sudden-stop overshoot).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-15">
<summary>Hint and Full Solution (Vol. 3 · E14-15)</summary>

- **Starting hint**: Convert `[30, 45, 1.5]` via AES69-2022 spherical formulas and inspect Cartesian-default vs. $+y$ left-ear sign errors; then map yaw lag $\Delta\theta=\dot\theta_{\mathrm{yaw}}\tau_{\mathrm{lag}}$ to FOA chord error and compare lookahead lag against sudden-stop overshoot.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-15](../solutions_en/exercises/ch14.md#e14-15)
</details>

<a id="e14-16"></a>

#### E14-16: Rigid-Sphere Higher-Order Ambisonics ($N_{\mathrm{sh}}=2$, 9-Channel vs. $N_{\mathrm{sh}}=1$, 4-Channel) Radial Mode Boost and Low-Frequency WNG Amplification

**Problem.** Consider a rigid solid spherical array of radius $R = 4.2\ \mathrm{cm}$ (commercial $Q = 32$-capsule Eigenmike em32 scale) at $c = 343\ \mathrm{m/s}$, using §14.2 sphere-mean normalization ($b_0^{\mathrm{rigid}}(0) = 1$, with the rigid-sphere weights in [Appendix C, §18.6.2 Eq. (18-20)](18_appendix-advanced-math.md#sec-18-6-2) divided by $4\pi$):

$$\begin{aligned}
b_l^{\mathrm{rigid}}(\kappa R)
&=\mathrm{j}^l\!\left[j_l(\kappa R)
-\frac{j_l'(\kappa R)}{h_l^{(2)\prime}(\kappa R)}\,
h_l^{(2)}(\kappa R)\right]\\
&=\frac{\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}$$

Compare first-order FOA ($N_{\mathrm{sh}} = 1$, $4$ channels) against second-order HOA ($N_{\mathrm{sh}} = 2$, $9$ channels) at $\kappa R \in \{0.2, 0.5, 1.0\}$:

1. Compute physical frequency $f$, modal magnitudes $\lvert b_l^{\mathrm{rigid}}\rvert$, and unregularized boosts $20\log_{10}(1/\lvert b_l^{\mathrm{rigid}}\rvert)$, verifying low-frequency slopes ($+20\ \mathrm{dB/dec}$ for $l = 1$ vs. $+40\ \mathrm{dB/dec}$ for $l = 2$);
2. Apply §14.2's Tikhonov radial equalization $d_l(\kappa R) = b_l^{\mathrm{rigid}*} / (\lvert b_l^{\mathrm{rigid}}\rvert^2 + \varepsilon_{\mathrm{reg}}^2)$ ($\varepsilon_{\mathrm{reg}} = 0.05$), comparing regularized gains, retained responses $h_l^{\mathrm{reg}} = d_l b_l^{\mathrm{rigid}}$, PWD beamformer $\mathrm{WNG}^{(N_{\mathrm{sh}})}/Q$ (plus $\mathrm{WNG}_{Q=32}^{(N_{\mathrm{sh}})}$), and mean N3D channel noise $\bar{G}_{\mathrm{noise}}^{(N_{\mathrm{sh}})}$, showing why practical HOA encoders gracefully roll back from $N_{\mathrm{sh}} = 2$ to $N_{\mathrm{sh}} = 1$ below cutoff.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch14.md#e14-16">
<summary>Hint and Full Solution (Vol. 3 · E14-16)</summary>

- **Starting hint**: Convert $\kappa R$ to frequency via $f=c(\kappa R)/(2\pi R)$, verify $+20/+40\ \mathrm{dB/dec}$ unregularized low-frequency slopes for $l=1,2$, and compare regularized ($\varepsilon_{\mathrm{reg}}=0.05$) WNG and N3D noise amplification between $N_{\mathrm{sh}}=1$ and $N_{\mathrm{sh}}=2$.
- **Full derivation and check**: See [solutions_en/exercises/ch14.md#e14-16](../solutions_en/exercises/ch14.md#e14-16)
</details>

<a name="sec-14-12"></a>

### 14.12 Primary References and Further Reading

#### Foundational Literature on Spatial Sound Coding, Binaural Matching, and Wearable Fusion

The primary papers, international standards, and measured databases below anchor this chapter's spherical-harmonic capture, parametric spatial codecs, binaural signal matching, neural rendering, and wearable/hearing-aid front-ends:

- Gerzon, M. A., *Periphony: With-Height Sound Reproduction*, *Journal of the Audio Engineering Society (JAES)* 21(1), 1973, pp. 2–10 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=2012)): establishes First-Order Ambisonics ($W, X, Y, Z$) and tetrahedral spherical capture geometry.
- Nachbar, C., Zotter, F., Deleflie, E., & Sontacchi, A., *AmbiX — A Suggested Ambisonics Format*, Ambisonics Symposium 2011: defines ACN channel ordering, SN3D normalization, and 3D rotation interfaces.
- Rafaely, B., *Fundamentals of Spherical Array Processing*, Springer (1st ed. 2015; 2nd ed. 2019, Chs. 2–4, [DOI](https://doi.org/10.1007/978-3-319-99561-8)); and Zotter, F. & Frank, M., *Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*, Springer, 2019 ([DOI](https://doi.org/10.1007/978-3-030-17207-7)): systematically develop open- and rigid-sphere radial modal weights $b_l(\kappa R)$, HOA rotations, and 3D Ambisonic encoding/decoding theory.
- Pulkki, V., *Spatial Sound Reproduction with Directional Audio Coding*, *JAES* 55(6), 2007, pp. 503–516 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=14170)); and Epain, N. & Jin, C. T., *Spherical Harmonic Signal Covariance and Sound Field Diffuseness*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 24(10), 2016, pp. 1796–1807 ([DOI](https://doi.org/10.1109/TASLP.2016.2585862)): introduce DirAC parametric spatial coding via short-time active intensity and diffuseness $\psi$ Eq. (14-12) and higher-order covariance-eigenvalue diffuseness estimation (COMEDIE).
- 3GPP, *TS 26.253 / TS 26.254 / Rel-19 TS 26.249: Codec for Immersive Voice and Audio Services (IVAS) & Split Rendering*, 2024–2026; ISO/IEC, *ISO/IEC 23008-3: MPEG-H 3D Audio* and *ISO/IEC 23090-4:2025: MPEG-I Immersive Audio*, 2025–2026: standardize 5G real-time MASA spatial voice, hybrid channel/object/HOA broadcast, and 6DoF rendering with occlusion and diffraction.
- Schörkhuber, C., Zaunschirm, M., & Höldrich, R., *Binaural Rendering of Ambisonic Signals via Magnitude Least Squares*, DAGA 2018, pp. 339–342. Eq. (12) defines complex fitting at low frequencies and magnitude fitting at high frequencies. Eqs. (13)–(15) align the overall phase of neighboring bins. [Author paper](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf)
- Madmoni, L., Donley, J., Tourbabin, V., & Rafaely, B., *Beamforming-Based Binaural Reproduction by Matching of Binaural Signals*, AES AVAR, 2020; Madmoni, L., Ben-Hur, Z., Donley, J., Tourbabin, V., & Rafaely, B., *Design and Analysis of Binaural Signal Matching with Arbitrary Microphone Arrays and Listener Head Rotations*, *EURASIP Journal on Audio, Speech, and Music Processing* 2025:11, 2025 ([DOI](https://doi.org/10.1186/s13636-025-00402-9)); and Berebi, O. et al., *BSM-iMagLS: Binaural Signal Matching with Joint Magnitude, Spectral-Derivative, and ILD Optimization*, *IEEE/ACM TASLP* 2025 ([arXiv:2501.18227](https://arxiv.org/abs/2501.18227)): build the complete design pipeline from BSM-LS and BSM-MagLS to joint dual-ear BSM-iMagLS.
- Richard, A. et al., *Neural Synthesis of Binaural Speech From Mono Audio (WarpNet)*, ICLR 2021 Oral; Zhang, Y. et al., *Towards Perception-Informed Latent HRTF Representations*, WASPAA 2025 ([arXiv:2507.02815](https://arxiv.org/abs/2507.02815)); and Krishnan, M. et al., *SPARO: HRTF Upsampling and Personalization via Neural Operators*, 2026 ([arXiv:2610.20400](https://arxiv.org/abs/2610.20400)): cover differentiable neural time-warping synthesis, perceptual latent HRTF alignment, and fast neural-operator HRTF personalization.
- Armstrong, C. et al., *SADIE II Database* ([DOI](https://doi.org/10.5281/zenodo.12542676), Apache-2.0); Brinkmann, F. et al., *The HUTUBS HRTF Database* ([DOI](https://doi.org/10.14279/depositonce-8487), CC BY 4.0); Donley, J. et al., *EasyCom: An Augmented Reality Dataset*, 2021 ([arXiv:2107.04174](https://arxiv.org/abs/2107.04174)); Engel, J. et al., *Project Aria*, 2023 ([arXiv:2308.13561](https://arxiv.org/abs/2308.13561)); SPEAR Challenge and head-worn hybrid beamforming ([challenge site](https://imperialcollegelondon.github.io/spear-challenge/); Hafezi, S. et al., ICASSP 2023, [arXiv:2303.08967](https://arxiv.org/abs/2303.08967)); and Corey, R. M. & Singer, A. C., *Motion-Tolerant Beamforming with Deformable Microphone Arrays*, IEEE WASPAA 2019 ([DOI](https://doi.org/10.1109/WASPAA.2019.8937147)): provide canonical binaural databases and egocentric smart-glasses benchmarks.
- Marquardt, D., Hohmann, V., & Doclo, S., *Interaural Coherence Preservation in Multi-Channel Wiener Filtering-Based Noise Reduction for Binaural Hearing Aids*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 23(12), 2015, pp. 2162–2176 ([DOI](https://doi.org/10.1109/TASLP.2015.2471096)); and Marquardt, D. & Doclo, S., *Interaural Coherence Preservation for Binaural Noise Reduction Using Partial Noise Estimation and Spectral Postfiltering*, *IEEE/ACM TASLP* 26(7), 2018, pp. 1261–1274 ([DOI](https://doi.org/10.1109/TASLP.2018.2823081)): analyze diffuse-noise coherence collapse under single-target binaural filtering and formulate BMWF-IC and partial noise estimation.
- Corcos, G. M., *The Structure of the Turbulent Pressure Field in Boundary-Layer Flows*, *Journal of Fluid Mechanics* 18(3), 1964, pp. 353–378 ([DOI](https://doi.org/10.1017/S002211206400026X)): establishes streamwise/cross-stream exponential wall-pressure coherence Eq. (14-23).
- Tagliasacchi, M. et al., *SEANet: A Multi-Modal Speech Enhancement Network*, Interspeech 2020 ([DOI](https://doi.org/10.21437/Interspeech.2020-1563)); Hauret, J., Joubaud, T., Zimpfer, V., & Bavu, É., *Configurable EBEN: Extreme Bandwidth Extension Network to Enhance Body-Conducted Speech Capture*, *IEEE/ACM TASLP* 31, 2023, pp. 3499–3512 ([DOI](https://doi.org/10.1109/TASLP.2023.3313433), [arXiv:2303.10008](https://arxiv.org/abs/2303.10008), [Official Demo](https://jhauret.github.io/eben/)); Hauret, J. et al., *Vibravox: A Dataset of French Speech Captured with Body-Conduction Audio Sensors*, 2024 ([arXiv:2407.11828](https://arxiv.org/abs/2407.11828), [Hugging Face Dataset](https://huggingface.co/datasets/Cnam-LMSSC/vibravox)); Sui, Y. et al., *TRAMBA: A Hybrid Transformer and Mamba Architecture for Practical Audio and Bone Conduction Speech Super Resolution and Enhancement*, 2024 ([arXiv:2405.01242](https://arxiv.org/abs/2405.01242)); He, L. et al., *VibOmni: Towards Scalable Bone-conduction Speech Enhancement on Earables*, *IEEE TMC* 2026 ([arXiv:2512.02515](https://arxiv.org/abs/2512.02515)); and Chatterjee, I. et al., *ClearBuds: Wireless Binaural Earbuds for Learning-Based Speech Enhancement*, ACM MobiSys 2022 ([arXiv:2206.13611](https://arxiv.org/abs/2206.13611)): trace genuine synchronized air–bone corpora, neural bandwidth extension, and commercial earable fusion.
- Liebich, S. & Vary, P., *Occlusion Effect Cancellation in Headphones and Hearing Devices—The Sister of Active Noise Cancellation*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 30, 2022, pp. 35–48 ([DOI](https://doi.org/10.1109/TASLP.2021.3130966); and Liebich et al., ICASSP 2018): analyzes sealed ear-canal occlusion physics and closed-loop control coupling between Active Occlusion Effect Cancellation (OEC) and ANC.
- Stone, M. A. & Moore, B. C. J., *Tolerable Hearing Aid Delays. I.*, *Ear and Hearing* 20(3), 1999, pp. 182–192 ([DOI](https://doi.org/10.1097/00003446-199906000-00002)); Denk, F. et al., *Adapting Hearing Devices to the Individual Ear Acoustics*, *Trends in Hearing* 22, 2018 ([DOI](https://doi.org/10.1177/2331216518779313)); Denk, F. & Kollmeier, B., *The Hearpiece Database*, Zenodo ([DOI](https://doi.org/10.5281/zenodo.3733190), CC BY-SA 4.0); and Denk, F., Ohlmann, K., & Kollmeier, B., *Detection Mechanisms for Processing Delays in Simulated Vented Hearing Devices*, *JASA Express Letters* 1(1), 014402, 2021 ([DOI](https://doi.org/10.1121/10.0003064)): quantify vented ear-device processing delays, acoustic-leakage comb filtering, and individual ear acoustics.
- Clarity Challenge ([official portal](https://claritychallenge.org/)); Cornell, S. et al., *Multi-Channel Target Speaker Extraction with Refinement: The WavLab Submission to the Second Clarity Enhancement Challenge*, 2023 ([arXiv:2302.07928](https://arxiv.org/abs/2302.07928)); CHiME-9 Task 2 ECHI, *Enhancing Conversations to Address Hearing Impairment*, 2026 ([arXiv:2609.26306](https://arxiv.org/abs/2609.26306)); and Rong, X. et al., *GTCRN: A Speech Enhancement Model Requiring Ultralow Computational Resources*, ICASSP 2024 ([arXiv:2308.15165](https://arxiv.org/abs/2308.15165)): anchor the 5 ms medical hearing-aid ceiling, 20 ms real-restaurant wearable benchmark, and ultra-light streaming cache deployment.
- Zotter, F. & Frank, M., *All-Round Ambisonic Panning and Decoding*, *JAES* 60(10), 2012, pp. 807–820 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=16554)): introduces the AllRAD architecture for irregular loudspeaker layouts and derives closed-form 2D Chebyshev and 3D Legendre $\max\text{-}r_E$ energy-vector weights and dual-band decoding.
- Audio Engineering Society, *AES69-2022: AES Standard for File Exchange — Spatial Acoustic Data File Format (SOFA 2.1)*, 2022 ([AES Standards](https://www.aes.org/publications/standards/preview.cfm?ID=99)): standardizes `SimpleFreeFieldHRIR` spherical/Cartesian coordinates, listener orientation axes, and binaural receiver metadata.

> **Cross-Chapter Baton**: Having mastered 3D spatial capture and wearable micro-arrays, finish the extended topics with [Chapter 15: Conditional Target Extraction, Multichannel Diarization, and Far-Field Multimodal Front-Ends](15_target-extraction-diarization.md) to handle voiceprints, distance bubbles, and crowded overlapping meetings.

---

> 📄 Page Info: 11 figures | [Back to Overview](00_overview.md)
