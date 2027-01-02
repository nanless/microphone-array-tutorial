🌐 [简体中文](../chapters/14_spatial-wearable-arrays.md) ｜ **English**

> **Chapter 14 · Extended Topic III (Spatial Audio and Wearable Arrays)** | [Overview](00_overview.md) | Previous: [Chapter 13](13_distributed-enhancement.md) | Next: [Chapter 15](15_target-extraction-diarization.md) | Quick Reference: [Appendix A](16_appendix-symbols-math.md#sec-16-1) · [Unified Math Toolbox](../deep-dives_en/math-toolbox.md#card-m16)

---

## 14. Spatial Sound Field Capture, Parametric Coding, and Wearable Arrays

> **Chapter Navigation**
> - **Skip-to-Delta Entry**: **Newcomers to spatial and wearable audio** should audition the three G11 headphone pairs in §14.1 first, then follow Track 1 across `§14.1–§14.10` (skip `[★★ Advanced]` SH conversions and HOA decoding on a first pass). **Audio algorithm and wearable hardware engineers** can jump straight to [§14.2](#sec-14-2) (rigid-sphere radial EQ), [§14.6](#sec-14-6) (BSM-MagLS high-band recovery), [§14.7](#sec-14-7) (reference mixing against in-head collapse), and [§14.9–§14.10](#sec-14-9) (air–bone fusion, microsecond comb limits, and NFMI/BLE links).
> - **Three Time Tiers**: **Skim 25 min** (listen to Clinic G11 and study Figures 218, 171–174, and 113–114) | **Deep Read 65 min** (work virtual FOA steering, counter-rotation, BSM-MagLS, and air–bone fusion derivations) | **Hands-On 100 min** (run `chapter14_exercises` for all 16 items and open the interactive wearable lab).
> - **Cross-Chapter Baton**: Following the spherical-harmonic pointer in [Chapter 5, §5.8](05_beamforming.md#sec-5-8) and narrowband cross-device links in [Chapter 13](13_distributed-enhancement.md), this chapter advances from mono pickup to 3D Ambisonics, head-tracked rendering, binaural spatiality, and wind-proof microsecond hear-through. Next, [Chapter 15](15_target-extraction-diarization.md) combines voiceprints, near-field distance bubbles, and lip-motion cues for conditional target extraction and multi-talker diarization.

Earlier chapters aimed for one clean mono waveform. Step into 3D Ambisonic capture, XR headsets, smart glasses, true-wireless (TWS) earbuds, and binaural hearing aids, and the goal shifts completely. Audio must sound clear while preserving full 3D direction, out-of-head externalization, and world-locked stability during head turns.

Meanwhile, wearable hardware faces severe physical limits. Apertures shrink below $2\,\mathrm{cm}$, head shadowing cuts $-10\text{--}-20\,\mathrm{dB}$, wind swamps outer mics, heads absorb $30\,\mathrm{dB}$ of cross-head RF, and $2\,\mathrm{ms}$ of hear-through latency carves metallic comb notches. Fulfilling the pointer from [Chapter 5, §5.8](05_beamforming.md#sec-5-8), this chapter consolidates the book's **spherical-harmonic and rigid-sphere acoustics** and connects Ambisonic capture and rotation, BRIR and BSM-MagLS rendering, binaural coherence preservation, and wind-proof cross-modal wearable front-ends.

| Reading Track | Sections | Goal and Suggested Time |
|---|---|---|
| **Track 1 · Core Backbone (~65 min)** | `§14.1` (listen to Clinic G11 first) → `§14.2` (FOA petals, tetrahedral coding, rigid sphere) → `§14.3` (head-tracked inverse rotation and lag) → `§14.4` (intensity and DirAC) → `§14.5–§14.7` (BRIR states, BSM-MagLS, BLCMV/BMWF-IC, reference mixing) → `§14.8–§14.10` (Corcos wind, air–bone fusion, comb notches, NFMI/BLE) | Hear in-head collapse, wind handover, and comb coloration first; master virtual FOA mics, BRIR externalization, MagLS high-frequency rescue, binaural spatiality, and microsecond hardware budgets |
| **Track 2 · `[★★ Advanced]` (Skip on First Pass)** | `§14.2` (real/complex SH bridge, addition theorem, $N_{\mathrm{sh}}=1,2,4$ radial EQ table), `§14.4` (diffuseness bounds and HOA $\max\text{-}r_E$ decoding), `§14.6` (MagLS monotonicity and HOA-MagLS), `§14.9` (full cross-modal MVDR/MMSE derivation) | Dive into SH conventions, energy-vector decoding, and alternating phase projection; spherical Helmholtz and Wronskian proofs live in [Math Toolbox Card M-16](../deep-dives_en/math-toolbox.md#card-m16) |

| Abbreviation / Symbol | Meaning and Book-Wide `N1–N10` Convention | Role in This Chapter |
|---|---|---|
| FOA / HOA ($N_{\mathrm{sh}}$) | First-Order / Higher-Order Ambisonics (max order $N_{\mathrm{sh}}$) | $(N_{\mathrm{sh}}+1)^2$ spherical-harmonic channels ($W,X,Y,Z$ for first order) |
| BRIR / HRTF / BSM | Binaural Room Impulse Response / Head-Related Transfer Function / Binaural Signal Matching | Models direct ITD/ILD, early-reflection externalization, and irregular-array matching |
| MagLS / BLCMV / BMWF-IC | Magnitude Least Squares / Binaural LCMV / Coherence-Preserving Binaural MWF | Fixes high-frequency phase collapse and pure-BMVDR in-head collapse |
| NFMI / BLE LE Audio | Near-Field Magnetic Induction ($10\text{--}13\,\mathrm{MHz}$) / Isochronous BLE Audio (CIS/BIS) | Overcomes head-tissue RF attenuation across left/right wearable links |
| $\mathbf A,\vec v_{\mathrm{p}},\varepsilon_{\mathrm{reg}},\vec v,\mathbf R_{nn}$ | Array manifold $\mathbf A$; particle velocity $\vec v_{\mathrm{p}}$; radial loading $\varepsilon_{\mathrm{reg}}$; noise $\vec v$ and covariance $\mathbf R_{nn}$ | Follows `N1–N10`; wavenumber $\kappa=2\pi f/c$, STFT indices `[k,\ell]` |

> **Scope and Reproducibility**: This chapter ships three **16 kHz real-voice Audio Clinic groups (G11 Groups 1–3)** and an interactive [Wearable Hear-Through & Head-Tracking Lab](../assets/readme/lab/pipeline-lab.html?tab=wearable&lang=en). Pure-NumPy kernels live under `codes/chapters/ch14/`; run `.venv/bin/python -m codes.chapters.ch14.chapter14_exercises` to verify all 16 exercises. Full 3D $\mathrm{SO}(3)$ rotation and spherical-harmonic proofs reside in [Math Toolbox Card M-13](../deep-dives_en/math-toolbox.md#card-m13) and [Card M-16](../deep-dives_en/math-toolbox.md#card-m16).

<a name="sec-14-1"></a>

### 14.1 Listen First (30 Seconds): From Mono Enhancement to 3D and Wearable Hearing

#### Front-Page Listening Hook: Three Wearable Pain Points in Headphones (G11 Tour)

Before diving into equations, spend 30 seconds on headphones with **Audio Clinic G11** (real speech at 16 kHz / 3.6 s, shared group gain; full metrics appear in §§14.7, 14.9, and 14.10):

- **Pain Point 1 (In-head binaural collapse)**: Compare [pure BMVDR collapse](../assets/real_audio_clinic/audio/g11_bmvdr_collapse.wav) against [reference mixing at $\beta=0.25$](../assets/real_audio_clinic/audio/g11_bmvdr_mix_beta025.wav). Pure single-target binaural beamforming drags ambient room sound straight into the center of your head, whereas mixing back $25\%$ original cues restores natural out-of-head width.
- **Pain Point 2 (Wind swamping outer mics)**: Compare [outer air mic in heavy wind ($-4.0\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav), [muffled bone/in-ear sensor ($+27.0\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav), and [cross-modal air–bone fusion ($+24.6\,\mathrm{dB}$)](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav). Low frequencies lean on the wind-proof inner sensor while high frequencies borrow crisp consonants from outside.
- **Pain Point 3 (Metallic hear-through comb coloration)**: Compare [2.0 ms hear-through delay](../assets/real_audio_clinic/audio/g11_hearthrough_2ms_comb.wav) against [0.1 ms ultra-low delay](../assets/real_audio_clinic/audio/g11_hearthrough_01ms_transparent.wav). Just $1.9\,\mathrm{ms}$ of extra lag carves $9$ deep comb notches right across the voice band.

| Device Form Factor | Typical Sensors | Target Output | Core Physical and Engineering Bottlenecks |
|---|---|---|---|
| Compact 3D capture | 4-capsule tetrahedral array | Orthogonal SH streams and parametric audio | High-frequency aliasing, open-sphere $\kappa R=\pi$ null, low-frequency EQ blowup |
| Smart glasses / XR headsets | 4–6 irregular frame mics | Binaural Signal Matching (BSM) or head-tracked audio | High-frequency phase wrapping dips, head shadowing, motion-to-sound lag |
| Binaural hearing aids | 2 mics per ear + cross-head link | Denoised audio preserving ITD, ILD, and ambience | Single-target collapse, $2.4\,\mathrm{GHz}$ through-head absorption |
| TWS voice and hear-through | Dual outer mics + in-ear / bone VPU | Wind-resistant uplink and natural transparency | Corcos turbulent decorrelation, bone high-frequency roll-off, microsecond comb notches |

<a name="sec-14-2"></a>

### 14.2 Spherical-Harmonic Sound Fields, First-Order Ambisonics (FOA), and Rigid Spheres

> **Book-Wide Spherical-Harmonic Physics Reference**: Fulfilling the pointer from [Chapter 5, §5.8](05_beamforming.md#sec-5-8), this section consolidates FOA/HOA coding, tetrahedral encoding, open-sphere nulls, rigid-sphere scattering, and Tikhonov radial equalization. Underlying Helmholtz PDE and Wronskian proofs live in [Math Toolbox Card M-16](../deep-dives_en/math-toolbox.md#card-m16).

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

The physics is crisp. An **open sphere** hits an exact zero-order null at $\kappa R=\pi$ ($2R=\lambda$) where interior standing waves cancel ($b_0^{\mathrm{open}}(\pi)=0$), blowing up naive inversion noise. Switching to a solid **rigid sphere** blocks interior standing waves, removes every modal null across frequency, and boosts effective first-order low-frequency aperture by $3/2\times$ ($+3.52\,\mathrm{dB}$). Still, order-$l$ modes roll off as $(\kappa R)^l$ at low frequency (demanding $+6l\,\mathrm{dB/oct}$ boost), so **Tikhonov radial equalization** $d_l(\kappa R)=b_l^*/(|b_l|^2+\varepsilon_{\mathrm{reg}}^2)$ caps peak modal gain at $1/(2\varepsilon_{\mathrm{reg}})$ (e.g., $+20\,\mathrm{dB}$ at $\varepsilon_{\mathrm{reg}}=0.05$).

![Figure 171: Tetrahedral First-Order Ambisonic encoding and open- versus rigid-sphere radial equalization](../figures_en/fig171_tetrahedron_foa_open_rigid_eq.png)

Figure 171 confirms both mechanisms. Panel (a) shows tetrahedral capsule placement and Eq. (14-5) A-to-B coding (with no extra `/4`). Panel (b) contrasts the red dashed open-sphere null at $\kappa R=\pi$ against null-free rigid-sphere curves (blue/purple), while green Tikhonov EQ ($\varepsilon_{\mathrm{reg}}=0.05$) caps low-frequency boost at $+20\,\mathrm{dB}$.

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

A single traveling plane wave yields $\psi=0$, whereas a standing wave or isotropic diffuse field yields $\psi=1$. For direct sound plus uncorrelated diffuse sound, $\psi=1/(1+\mathrm{DDR}_{\mathrm{lin}})$. DirAC splits energy into direct $(1-\psi)E$ and decorrelated diffuse $\psi E$ streams—powering 5G **3GPP TS 26.253 IVAS MASA** and 6DoF **MPEG-I** standards. Watch the **multi-source failure mode**: one vector $\vec I_a$ blends two orthogonal equal waves into a phantom $45^\circ$ direction ($\psi=1-1/\sqrt{2}\approx 0.293$ at $\Delta\phi=90^\circ$), and two opposing waves cancel into $\psi=1$ pure reverberation (see Fig. 76 and [E14-05](#e14-05)).

![Figure 76: FOA intensity analysis showing two-wave interference, diffuseness mapping, and open-sphere modal limits](../figures_en/fig76_foa_intensity_diffuseness.png)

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

Figure 173 shows why BSM-LS breaks down above $1.5\,\mathrm{kHz}$. In Panel (a), frame mics sit centimeters from the ear canal, so high-frequency phase wraps rapidly with angle. In Panel (b), suppose a target lies at $-1$ in the complex plane while a low-rank array can output only the positive real axis. Matching magnitude at $+1$ incurs squared error $|1-(-1)|^2=4$, so **BSM-LS collapses amplitude to $0$** (error $1$), causing deep high-frequency dips.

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

**Minimal Two-Mic, Three-Direction Example ([E14-06](#e14-06), [E14-07](#e14-07)).** Set $\mathbf W_\Omega=\mathbf I_3$ and $\varepsilon=0$ with unit target magnitudes and an inverted $0^\circ$ target phase:

$$\mathbf A
=\begin{bmatrix}
1 & 1 & 1\\
\mathrm{j} & 1 & -\mathrm{j}
\end{bmatrix},\qquad
\vec p_e
=\begin{bmatrix}1\\-1\\1\end{bmatrix}.\tag{14-19}$$

BSM-LS yields $\vec w_{\mathrm{LS}}=[0.5,-0.5]^\top$, carving an exact **zero null** at $0^\circ$ (magnitudes $[0.707,\,0,\,0.707]^\top$, mean magnitude error $0.391$). Starting from zero phase, BSM-MagLS reaches $\vec w_{\mathrm{MagLS}}^{(1)}=[1,0]^\top$ in **1 step**, recovering $[1,1,1]^\top$ with zero magnitude error. Production renderers crossfade **low-frequency BSM-LS (preserving ITD)** into **high-frequency BSM-MagLS (saving ILD and pinna notches)** with cross-bin phase alignment to avoid FIR pre-ringing. When inputs are already Ambisonic streams, use SH-domain **HOA-MagLS** (allowing lightweight Wigner-D head tracking); for irregular glasses, use mic-domain **BSM-MagLS**.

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

2. **BLCMV (Binaural Linearly Constrained Minimum Variance)**: Best suited for a few localized **point interferers** (such as a loud neighbor). Add scaled directional constraints $\vec w_e^H\vec b_i=\eta_i b_{i,r_e}$ ($0<\eta_i<1$) alongside target unity $\vec w_e^H\vec a=a_{r_e}$. Each interferer is attenuated while **keeping its true outside bearing**, at the cost of one spatial degree of freedom per locked source.
3. **BMWF-IC (Interaural-Coherence-Preserving Binaural MWF; Marquardt et al. 2015/2018)**: Tailored to **diffuse ambient noise**. Augment the multichannel Wiener objective directly with a coherence penalty $\lambda_{\mathrm{IC}}|\mathrm{IC}_{\mathrm{out}}-\mathrm{IC}_{\mathrm{in}}|^2$ (or partial noise estimation with spectral postfiltering), preserving frequency-dependent spatial width with less unfiltered noise bleed than a fixed scalar $\beta$.

![Figure 174: Binaural MVDR spatial collapse and the envelopment versus noise-reduction trade-off of reference mixing beta](../figures_en/fig174_binaural_mvdr_collapse_beta.png)

Figure 174 pinpoints a practical sweet spot: on a 4-mic $1.2\,\mathrm{kHz}$ setup, **$\beta=0.25$** drops output coherence to $0.74$—returning background ambience outside the head—for only $-0.82\,\mathrm{dB}$ in monaural SNR gain. In the symmetric 2-mic model ($\gamma_{\mathrm{in}}=0.2$; [E14-08](#e14-08)), closed-form coherence obeys $\mathrm{IC}_{\mathrm{out}}(\beta)=\frac{3-2\beta^2}{3+2\beta^2}$, lowering $\mathrm{IC}$ to $0.714$ at $\beta=0.5$ while retaining $+1.55\,\mathrm{dB}$ SNR gain.

**Real-Voice Binaural Listening Clinic (G11 Group 1, Headphones Required):**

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

Outdoor wind noise does not travel at $c=343\,\mathrm{m/s}$. It consists of **local turbulent pseudo-pressure eddies** shedding off the pinna and drifting slowly at $U_c\approx 2\text{--}5\,\mathrm{m/s}$ (a bullet train versus a stroll). By **Corcos (1964)**, wind coherence across mic spacing $d$ decays exponentially with convective wavenumber—opposite to the acoustic diffuse $\operatorname{sinc}$ kernel ([E14-09](#e14-09)):

$$\begin{aligned}
\gamma_{\mathrm{wind}}(f)
&=\exp\!\left(-\alpha_{\mathrm{long}}\frac{2\pi f d}{U_c}\right),\\
\gamma_{\mathrm{acoustic}}(f)
&=\operatorname{sinc}\!\left(\frac{2fd}{c}\right)
=\frac{\sin(2\pi fd/c)}{2\pi fd/c}.
\end{aligned}\tag{14-23}$$

For earbud spacing $d=1.5\,\mathrm{cm}$, $U_c=3\,\mathrm{m/s}$, and $\alpha_{\mathrm{long}}=0.14$, acoustic coherence at $250\,\mathrm{Hz}$ stays at $0.999$, while wind coherence drops to $0.333$ and plunges to $0.012$ by $1\,\mathrm{kHz}$. Consequently, a compact differential beamformer cancels $86\%$ of own-voice speech at $250\,\mathrm{Hz}$; restoring speech with $+17.3\,\mathrm{dB}$ of low-frequency EQ amplifies uncorrelated wind noise by over **$+20.3\,\mathrm{dB}$**! Mechanical foam windscreens help by shifting the Strouhal frequency ($f_{\mathrm{St}}=\mathrm{St}\,U/D$) and averaging eddies spatially. In addition, TWS earbuds run low-frequency coherence wind detectors. When wind strikes, heavy diagonal loading reverts outer beamforming to delay-and-sum while handing low frequencies to the in-ear sensor.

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

Under diagonal noise, output SINR equals the sum of both channels' SNRs (Maximum Ratio Combining, MRC). With $\phi_s=1$, under $250\,\mathrm{Hz}$ heavy wind ($H_{\mathrm{occ}}=2.0$, $\sigma_{\mathrm{air}}^2=4.0$, $\sigma_{\mathrm{in}}^2=0.04$), fusion suppresses the outer mic to weight $1/401$ and lifts SINR to **$+20.01\,\mathrm{dB}$**. At $4\,\mathrm{kHz}$ ($H_{\mathrm{occ}}=0.1$, $\sigma_{\mathrm{air}}^2=0.05$, $\sigma_{\mathrm{in}}^2=0.04$), the outer mic carries $80/81\approx 98.8\%$ of target gain and holds **$+13.06\,\mathrm{dB}$** SINR. This completely avoids the $+20\,\mathrm{dB}$ noise blowup of naive single-in-ear inverse EQ. Under extreme wind, on-device neural bandwidth extension (such as EBEN or TRAMBA) can reconstruct missing sibilants.

![Figure 78: Wearable wind resistance and cross-modal air/in-ear MVDR own-voice fusion](../figures_en/fig78_own_voice_fusion.png)

**Real-Voice Wind and Air–Bone Fusion Clinic (G11 Group 2):**

| Real-Voice Clip | Sensor and Processing | Measured Output SNR | Listening Impression |
|---|---|---:|---|
| 1. [Outer Air Mic in Wind](../assets/real_audio_clinic/audio/g11_wind_outer_mic.wav) | Exposed external air microphone | **$-4.00\,\mathrm{dB}$** | Heavy sub-$400\,\mathrm{Hz}$ wind roar masks voice fundamentals |
| 2. [In-Ear / Bone Sensor](../assets/real_audio_clinic/audio/g11_inner_bone_muffled.wav) | Sealed ear-canal / bone VPU pickup | **$+26.97\,\mathrm{dB}$** | Wind vanishes almost completely, yet speech above $1\,\mathrm{kHz}$ sounds muffled |
| 3. [Cross-Modal Air–Bone Fusion](../assets/real_audio_clinic/audio/g11_air_bone_fusion.wav) | Frequency-domain MVDR + MMSE fusion | **$+24.59\,\mathrm{dB}$** | Wind-free lows from bone paired with crisp highs from outer air mic |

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

A latency of $\tau_{\mathrm{proc}}=2.0\,\mathrm{ms}$ slices $9$ deep notches starting at $250\,\mathrm{Hz}$ every $500\,\mathrm{Hz}$ (metallic barrel sound), whereas cutting $\tau_{\mathrm{proc}}\le 100\,\mu\mathrm{s}$ pushes the first notch past $5\,\mathrm{kHz}$ (Fig. 79 and Clinic G11 Group 3). Wearable SoCs therefore split into **heterogeneous dual pipelines**. Hear-through and ANC run sample-by-sample on ultra-low-latency time-domain biquad or short-FIR coprocessors (with secondary-path $\hat S(z)$ cancellation, feedback gain margins, and own-voice `FxLMS` freeze). Uplink voice and spatial rendering run on frame-based WOLA DSPs. At $16\,\mathrm{kHz}, N=256, H=128$, storing $3$-mic `complex64` covariances requires only $9.3\,\mathrm{kB}$ of on-chip SRAM ([E14-12](#e14-12)).

**Real-Voice Hear-Through Clinic (G11 Group 3):**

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
| **Host uplink: Classic HFP vs. BLE LE Audio (CIS/BIS)** | Classic HFP (`mSBC`/`LC3-SWB`) forces **mono uplink**; LE Audio `CIS` supports $80\,\mathrm{kbit/s}$ ($48\,\mathrm{kHz}$ LC3) stereo per channel | Several meters to host; measure end-to-end lag on hardware | Classic HFP collapses spatial cues on-bud; LE Audio unlocks independent binaural uplink and low-power isochronous streams |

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

- Gerzon, M. A., *Periphony: With-Height Sound Reproduction*, *Journal of the Audio Engineering Society (JAES)* 21(1), 1973, pp. 2–10 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=2012)): establishes First-Order Ambisonics ($W, X, Y, Z$) and tetrahedral spherical capture geometry.
- Nachbar, C., Zotter, F., Deleflie, E., & Sontacchi, A., *AmbiX — A Suggested Ambisonics Format*, Ambisonics Symposium 2011: defines ACN channel ordering, SN3D normalization, and 3D rotation interfaces.
- Rafaely, B., *Fundamentals of Spherical Array Processing*, Springer (1st ed. 2015; 2nd ed. 2019, Chs. 2–4, [DOI](https://doi.org/10.1007/978-3-319-99561-8)); and Zotter, F. & Frank, M., *Ambisonics: A Practical 3D Audio Theory for Recording, Studio Production, Sound Reinforcement, and Virtual Reality*, Springer, 2019 ([DOI](https://doi.org/10.1007/978-3-030-17207-7)): systematically develop open- and rigid-sphere radial modal weights $b_l(\kappa R)$, HOA rotations, and 3D Ambisonic encoding/decoding theory.
- Pulkki, V., *Spatial Sound Reproduction with Directional Audio Coding*, *JAES* 55(6), 2007, pp. 503–516 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=14170)); and Epain, N. & Jin, C. T., *Spherical Harmonic Signal Covariance and Sound Field Diffuseness*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 24(10), 2016, pp. 1796–1807 ([DOI](https://doi.org/10.1109/TASLP.2016.2585862)): introduce DirAC parametric spatial coding via short-time active intensity and diffuseness $\psi$ Eq. (14-12) and higher-order covariance-eigenvalue diffuseness estimation (COMEDIE).
- 3GPP, *TS 26.253: Codec for Immersive Voice and Audio Services (IVAS); Detailed Algorithmic Description*, 2024–2025; and ISO/IEC, *ISO/IEC 23090-4:2025: Information Technology — Coded Representation of Immersive Media — Part 4: MPEG-I Immersive Audio*, 2025: standardize DirAC-derived MASA parametric spatial audio for 5G communications and 6DoF immersive audio rendering with occlusion, diffraction, and Doppler acoustics.
- Schörkhuber, C., Zaunschirm, M., & Höldrich, R., *Binaural Rendering of Ambisonic Signals via Magnitude Least Squares*, DAGA 2018, pp. 339–342. Eq. (12) defines complex fitting at low frequencies and magnitude fitting at high frequencies. Eqs. (13)–(15) align the overall phase of neighboring bins. [Author paper](https://pub.dega-akustik.de/DAGA_2018/data/articles/000301.pdf)
- Madmoni, L., Donley, J., Tourbabin, V., & Rafaely, B., *Beamforming-Based Binaural Reproduction by Matching of Binaural Signals*, AES AVAR, 2020; and Madmoni, L., Ben-Hur, Z., Donley, J., Tourbabin, V., & Rafaely, B., *Design and Analysis of Binaural Signal Matching with Arbitrary Microphone Arrays and Listener Head Rotations*, *EURASIP Journal on Audio, Speech, and Music Processing* 2025:11, 2025 ([DOI](https://doi.org/10.1186/s13636-025-00402-9)): establishes complete BSM-LS, high-frequency BSM-MagLS, and head-tracked pipelines for smart glasses and irregular head-worn arrays.
- Donley, J. et al., *EasyCom: An Augmented Reality Dataset to Support Algorithms for Easy Communication in Noisy Environments*, 2021 ([arXiv:2107.04174](https://arxiv.org/abs/2107.04174)); Engel, J. et al., *Project Aria: A New Tool for Egocentric Multi-Modal AI Research*, 2023 ([arXiv:2308.13561](https://arxiv.org/abs/2308.13561)); Hafezi, S. et al., *Subspace Hybrid Beamforming for Head-Worn Microphone Arrays*, ICASSP 2023 ([arXiv:2303.08967](https://arxiv.org/abs/2303.08967)); and Corey, R. M. & Singer, A. C., *Motion-Tolerant Beamforming with Deformable Microphone Arrays*, IEEE WASPAA 2019 ([DOI](https://doi.org/10.1109/WASPAA.2019.8937147)): provide canonical egocentric smart-glasses benchmarks and adaptive beamforming architectures for rapid head motion and deformable wearable arrays.
- Marquardt, D., Hohmann, V., & Doclo, S., *Interaural Coherence Preservation in Multi-Channel Wiener Filtering-Based Noise Reduction for Binaural Hearing Aids*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 23(12), 2015, pp. 2162–2176 ([DOI](https://doi.org/10.1109/TASLP.2015.2471096)): systematically analyzes diffuse-noise interaural coherence collapse under single-target binaural Wiener and MVDR filtering and formulates BMWF-IC optimization.
- Marquardt, D. & Doclo, S., *Interaural Coherence Preservation for Binaural Noise Reduction Using Partial Noise Estimation and Spectral Postfiltering*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 26(7), 2018, pp. 1261–1274 ([DOI](https://doi.org/10.1109/TASLP.2018.2823081)): achieves smooth trade-offs between noise reduction and ambient spatial naturalness via partial noise estimation and spectral postfiltering.
- Corcos, G. M., *The Structure of the Turbulent Pressure Field in Boundary-Layer Flows*, *Journal of Fluid Mechanics* 18(3), 1964, pp. 353–378 ([DOI](https://doi.org/10.1017/S002211206400026X)): establishes streamwise/cross-stream exponential wall-pressure coherence Eq. (14-23).
- Tagliasacchi, M. et al., *SEANet: A Multi-Modal Speech Enhancement Network*, Interspeech 2020 ([DOI](https://doi.org/10.21437/Interspeech.2020-1563)); Hauret, J., Joubaud, T., Zimpfer, V., & Bavu, É., *Configurable EBEN: Extreme Bandwidth Extension Network to Enhance Body-Conducted Speech Capture*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 31, 2023, pp. 3499–3512 ([DOI](https://doi.org/10.1109/TASLP.2023.3313433)); and Sui, Y. et al., *TRAMBA: A Hybrid Transformer and Mamba Architecture for Practical Audio and Bone Conduction Speech Super Resolution and Enhancement on Mobile and Wearable Platforms*, 2024 ([arXiv:2405.01242](https://arxiv.org/abs/2405.01242)): trace neural air–bone fusion and lightweight body-conducted bandwidth extension for wearable devices.
- Liebich, S. & Vary, P., *Occlusion Effect Cancellation in Headphones and Hearing Devices—The Sister of Active Noise Cancellation*, *IEEE/ACM Transactions on Audio, Speech, and Language Processing* 30, 2022, pp. 35–48 ([DOI](https://doi.org/10.1109/TASLP.2021.3130966); and Liebich et al., ICASSP 2018): analyzes sealed ear-canal occlusion physics and closed-loop control coupling between Active Occlusion Effect Cancellation (OEC) and ANC.
- Stone, M. A. & Moore, B. C. J., *Tolerable Hearing Aid Delays. I. Estimation of Limits Imposed by the Auditory Path Alone Using Simulated Hearing Losses*, *Ear and Hearing* 20(3), 1999, pp. 182–192 ([DOI](https://doi.org/10.1097/00003446-199906000-00002)); Denk, F., Ernst, S. M. A., Ewert, S. D., & Kollmeier, B., *Adapting Hearing Devices to the Individual Ear Acoustics: Database and Target Response Correction Functions for Various Device Styles*, *Trends in Hearing* 22, 2018 ([DOI](https://doi.org/10.1177/2331216518779313)); and Denk, F., Ohlmann, K., & Kollmeier, B., *Detection Mechanisms for Processing Delays in Simulated Vented Hearing Devices*, *JASA Express Letters* 1(1), 014402, 2021 ([DOI](https://doi.org/10.1121/10.0003064)): quantify processing delays, acoustic-leakage comb filtering, and subjective coloration thresholds in hear-through and vented ear-worn devices.
- Zotter, F. & Frank, M., *All-Round Ambisonic Panning and Decoding*, *JAES* 60(10), 2012, pp. 807–820 ([AES E-Library](https://www.aes.org/publications/elibrary-page/?id=16554)): introduces the AllRAD architecture for irregular loudspeaker layouts and derives closed-form 2D Chebyshev and 3D Legendre $\max\text{-}r_E$ energy-vector weights and dual-band decoding.
- Audio Engineering Society, *AES69-2022: AES Standard for File Exchange — Spatial Acoustic Data File Format (SOFA 2.1)*, 2022 ([AES Standards](https://www.aes.org/publications/standards/preview.cfm?ID=99)): standardizes `SimpleFreeFieldHRIR` spherical/Cartesian coordinates, listener orientation axes, and binaural receiver metadata.

> **Cross-Chapter Baton**: Having mastered 3D spatial capture and wearable micro-arrays, finish the extended topics with [Chapter 15: Conditional Target Extraction, Multichannel Diarization, and Far-Field Multimodal Front-Ends](15_target-extraction-diarization.md) to handle voiceprints, distance bubbles, and crowded overlapping meetings.

---

> 📄 Page Info: 11 figures | [Back to Overview](00_overview.md)
