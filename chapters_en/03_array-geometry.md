🌐 [简体中文](../chapters/03_array-geometry.md) ｜ **English**

> Chapter 3 · [Overview](00_overview.md) | Previous: [Chapter 2](02_basics-signal-model.md) | Next: [Chapter 4](04_doa-estimation.md) · Math prerequisite: [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2)

---

## 3. Array Geometries, Sparse Coarrays, and Hardware Calibration

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the 30-second G03 real multi-mic polarity-flip clips below, then read along **1D ULA & Circular Phase Modes → General-Order DMA → 3D Rigid Spherical Harmonics → Sparse Coarrays → Mismatch Calibration & Factory SOP → Differentiable Array Geometry**. **Hardware or audio engineers** can jump straight to [§3.2.1 wideband aliasing & UCA Bessel nulls](#sec-3-2-1), [§3.3 sparse coarrays](#sec-3-3), [§3.4 calibration & factory QC SOP](#sec-3-4), and [§3.4.5 differentiable array co-design](#sec-3-4-5).
> - **Three Time Tiers**: **Skim 30 min** (hear G03, grasp aliasing and factory QC loop) | **Deep Read 85 min** (work all six core geometry and calibration algorithms with toy calculations) | **Hands-On 120 min** (run Toys 03/13/15 and solve core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 2](02_basics-signal-model.md) steering vectors and spatial covariances. This chapter systematically develops 1D–3D layouts, spherical harmonics, high-order DMAs, difference coarrays, hardware self-calibration, and differentiable geometry. [Chapter 4](04_doa-estimation.md) builds DOA localization and 3D semantic acoustic sensing on this manifold foundation.

### Opening 30-Second Real-Audio Check: Why Does One Inverted MEMS Mic Break the Whole Array?

Array beamforming depends on consistent inter-channel phase. Lower your headphone volume and compare the **G03 real physical multi-mic clinic clips** recorded on adjacent native $48\ \mathrm{kHz}$ channels of the LOCATA Task 1 DICIT array under shared export gain (full provenance and licenses in the [Real-Audio Clinic v3 notice](../assets/real_audio_clinic_v3/NOTICE.txt)):

| Physical Audio Clip (G03 v3 · Shared Export Gain) | Measured Level / HF Metric | Audible Effect & Physical Mechanism |
|---|---:|---|
| 1. [Real Adjacent 2-Mic Normal Sum](../assets/real_audio_clinic_v3/audio/g03_real_2mic_normal.wav) | **`0.00 dB`** (RMS `-16.43 dBFS`) | Adjacent physical channels aligned blindly and summed in phase yield full, clear direct speech |
| 2. [Single-Mic Inverted Polarity Sum](../assets/real_audio_clinic_v3/audio/g03_real_2mic_polarity_flip.wav) | **`-8.41 dB`** (RMS `-24.84 dBFS`) | Inverting one PDM clock edge or differential pair cancels direct speech by `-8.41 dB`, leaving hollow diffuse room residue |
| 3. [Half-Sample 2-Point Linear Interpolation](../assets/real_audio_clinic_v3/audio/g03_linear_interp_half.wav) | 4–7.5 kHz **`-6.53 dB`** | Linear interpolation imposes $\cos(\pi f/f_s)$ low-pass roll-off, dulling high-band consonants |
| 4. [31-Tap Windowed-Sinc Half-Sample Interp](../assets/real_audio_clinic_v3/audio/g03_sinc31_interp_half.wav) | 4–7.5 kHz **`-0.02 dB`** | Accurate fractional-delay filtering keeps the high band crisp with negligible attenuation |

![Waveform and spectrogram of real adjacent 2-mic normal in-phase sum](../assets/real_audio_clinic_v3/plots/g03_real_2mic_normal.webp)

![Waveform and spectrogram of single-channel inverted polarity sum](../assets/real_audio_clinic_v3/plots/g03_real_2mic_polarity_flip.webp)

Comparing both spectrograms reveals a real-room physics lesson. In an ideal free field, inverting one mic erases speech almost completely—compare our archived free-field reference clips ([inverted sum `-32.42 dB`](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav) vs. [polarity-corrected `0.00 dB`](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav), see the [archived clinic notice](../assets/real_audio_clinic/NOTICE.txt)). In a real physical room, however, diffuse wall reflections are partially incoherent across mics, so polarity inversion drops direct speech by **`-8.41 dB`** and leaves a hollow reverberant tail that degrades both human listening and ASR.

How do you catch inverted polarity and low-frequency port leaks automatically on a production line? Section [§3.4.4](#sec-3-4-4) closes this opening loop with a complete three-gate factory QC SOP and code. Across the chapter, we unpack six core geometry and calibration algorithms: classic 1D/2D/spiral/UCA manifolds, general-order DMAs, 3D rigid spherical harmonics, sparse difference coarrays, mismatch calibration with anchor-free MDS, and differentiable array geometry co-design.

<a name="sec-3-1"></a>

### 3.1 Topology Overview and Unified 3D Coordinate Frames

![Figure 8 Common microphone array geometries](../figures_en/fig08_geometries.png)

Figure 8 collects eight geometries common in products and research. Panels `(a)/(b)` show the same dual-mic pair operating in **endfire** vs. **broadside** orientation. Panel `(c)` concentrates aperture onto one axis in a 4-mic Uniform Linear Array (ULA). Panels `(d)` and `(e)` span the horizontal plane with a 4-mic square and $6+1$ Uniform Circular Array (UCA). Panel `(f)` covers full 3D space with a 32-mic Fibonacci sphere, `(g)` breaks periodic grating lobes with a 12-mic logarithmic spiral, and `(h)` gains meter-scale spatial diversity at the cost of cross-device clock synchronization.

Clear up one common misconception first: **placing bare omnidirectional mics in a line or ring does not create a hardware mainlobe.** Geometry only sets inter-channel arrival delays. Backend signal-processing weights synthesize the actual mainlobe and nulls. The table below summarizes six mainstream topologies:

| Topology | Geometric Coverage | Core Strengths | Main Limitations | Typical Host Devices |
|---|---|---|---|---|
| **Uniform Linear Array (ULA)** | One-sided 1D $\pm90^\circ$ | Largest axial aperture for fixed $M$ and spacing; shift-invariant | 3D cone of confusion around axis; endfire errors blow up | Soundbars, TV bars |
| **Uniform Circular Array (UCA)** | Horizontal $360^\circ$ | Balanced horizontal aperture across all azimuths; no endfire blind spot | Single coplanar ring retains upper/lower mirror ambiguity; open rings hit Bessel nulls | Smart speakers, conference pucks |
| **Square / Planar Array** | One-sided hemisphere | Two orthogonal baselines estimate both azimuth and elevation | Opposite sides of an open plane produce identical delays | Wall panels, display bezels |
| **Spherical Array (Rigid / Open)** | Full $4\pi$ space | Isotropic 3D sensitivity; direct spherical-harmonic expansion | Higher cost and volume; open spheres have Bessel nulls | Robot heads, acoustic cameras |
| **Spiral / Aperiodic Array** | Depends on coplanarity | Short and long baselines cover wide bands; breaks periodic grating lobes | No shift invariance; check ambiguities across band | Acoustic imaging cameras |
| **Distributed / Irregular Array** | Depends on 3D span | Meter-scale diversity resists occlusion and enables near-field 3D | Independent crystal drift and unequal path loss; needs sync | Multi-node rooms, robot teams |

<a name="sec-3-1-1"></a>

#### 3.1.1 From 3D Coordinates to Steering Vectors and Four Coordinate Frames

Following our book-wide **N1 convention**, physical microphones use **1-based numbering $m=1,2,\dots,M$**, with **Mic 1** (at $\vec r_1$) as reference. We switch explicitly to 0-based loop indices $i,j=0,\dots,M-1$ only inside geometric sums, circular mounting angles, or integer coarray ticks. Along $+x$, a ULA sits at $\vec r_m=((m-1)d,0,0)^\top$. A radius-$r$ horizontal UCA sits at $\vec r_m=(r\cos\alpha_i,r\sin\alpha_i,0)^\top$ with $i=m-1$, polar mounting angle $\alpha_i=2\pi i/M$, and adjacent chord $2r\sin(\pi/M)$.

Decompose 3D source direction $(\theta,\phi_{\mathrm{el}})$ into unit vector $\vec u$ (azimuth $\theta$ clockwise from $+y$ toward $+x$; elevation $\phi_{\mathrm{el}}$ upward toward $+z$). For any 3D array, relative delay $\tau_{m1}=t_m-t_1$ and far-field positive-exponent steering entry $a_m$ follow directly from one inner product:

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m1}}
=e^{+\mathrm{j}\kappa(\vec r_m-\vec r_1)^\top\vec u}.
\end{aligned}\tag{3-1}$$

Reference Mic 1 satisfies $\tau_{11}=0$ and $a_1=1$, with wavenumber $\kappa=2\pi f/c$. Collecting $\vec a(f,\vec u)$ across every direction $\vec u$ forms the **array manifold**—a continuous lookup table mapping **direction → multichannel phase fingerprint**. Translating the whole array leaves $\vec r_m-\vec r_1$ unchanged, and switching reference mics only adds a common scalar phase.

When loading measured HRTFs or spherical calibrations, mismatched coordinate axes are a frequent bug. Figure 138 is our single authoritative side-by-side reference across all four 3D frames (click [open full resolution](../figures_en/fig138_unified_3d_coordinates.png)):

![Figure 138 Unified comparison of the book's four 3D spatial coordinate systems and angle sign conventions](../figures_en/fig138_unified_3d_coordinates.png)

Keep three conversion rules handy from Figure 138 (full rotation matrices appear in [Appendix C §18.1.1](18_appendix-advanced-math.md#sec-18-1-1)):

- **1D ULA and 2D horizontal angle**: Panels `(a)/(b)` lock 1-based `M1–M4` numbering and $\tau_{m1}=-(\vec r_m-\vec r_1)^\top\vec u/c$. Clockwise book azimuth $\theta$ maps to standard counterclockwise polar angle $\varphi=90^\circ-\theta\pmod{360^\circ}$.
- **3D spherical-harmonic colatitude $\vartheta$**: Panel `(c)` sets zenith $+z$ at $\vartheta=0^\circ$ and the horizon at $\vartheta=90^\circ$, so $\vartheta=90^\circ-\phi_{\mathrm{el}}$. Passing elevation $0^\circ$ straight into a colatitude API collapses the equator onto the overhead pole.
- **AES69 (SOFA) head frame**: Panel `(d)` measures SOFA azimuth counterclockwise from front $+x_H$ toward left $+y_H$, giving $\varphi_H=-\theta$, elevation $\beta=\phi_{\mathrm{el}}=90^\circ-\vartheta$, and $\vec u_H=[u_y,-u_x,u_z]^\top$.

| Physical Direction | Book $(\theta,\phi_{\mathrm{el}})$ | SH Colatitude $\vartheta$ | SOFA $(\varphi_H,\beta)$ | SOFA Cartesian $(x_H,y_H,z_H)$ |
|---|---|---|---|---|
| Horizontal straight ahead | $0^\circ,\ 0^\circ$ | $90^\circ$ | $0^\circ,\ 0^\circ$ | $(1, 0, 0)$ |
| Horizontal due right | $+90^\circ,\ 0^\circ$ | $90^\circ$ | $-90^\circ,\ 0^\circ$ | $(0, -1, 0)$ |
| Horizontal due left | $-90^\circ,\ 0^\circ$ | $90^\circ$ | $+90^\circ,\ 0^\circ$ | $(0, 1, 0)$ |
| Horizontal straight behind | $\pm 180^\circ,\ 0^\circ$ | $90^\circ$ | $180^\circ,\ 0^\circ$ | $(-1, 0, 0)$ |
| Overhead zenith | arbitrary, $+90^\circ$ | $0^\circ$ | $0^\circ,\ +90^\circ$ | $(0, 0, 1)$ |
| $30^\circ$ front-right, $+30^\circ$ elev. | $+30^\circ,\ +30^\circ$ | $60^\circ$ | $-30^\circ,\ +30^\circ$ | $(0.75, -0.4330, 0.5)$ |

<a name="sec-3-2"></a>

### 3.2 Classic Beampatterns, General-Order DMAs, and 3D Rigid Spherical Harmonics

This section unpacks three classical geometric pillars in full detail: **Algorithm 3.1 (ULA, planar, Vogel spiral, and UCA phase modes)** covering spatial aliasing and Bessel nulls; **Algorithm 3.3 (general $N$-th-order DMAs)** explaining superdirectivity in tiny apertures and the $(\kappa d)^{-2N}$ white-noise cliff; and **Algorithm 3.2 (baseline rank and 3D rigid spherical arrays)** showing how rigid scattering eliminates open-sphere blind spots.

<a name="sec-3-2-1"></a>

#### 3.2.1 Algorithm 3.1: Classic Geometries (ULA / UCA / Planar / Vogel Spiral), Spatial Aliasing, and Phase Modes

**Physical intuition**: A microphone array samples a continuous sound field at discrete spatial points. Wider aperture sharpens the mainlobe, yet spacing beyond half a wavelength lets distinct directions share identical phase fingerprints and spawn grating lobes. Aperiodic layouts (such as Vogel spirals) and wideband multi-frequency voting break periodic aliasing. On circular rings, transforming into circular-harmonic phase modes reveals a second hazard: radial Bessel zeros that blind open rings at specific frequencies.

##### 1. ULA Beampattern, Spatial Sampling Theorem, and Exact Grating-Lobe Positions

Place $M$ mics along $+x$ at spacing $d$ (0-based loop index $i=0,\dots,M-1$ for physical mic $m=i+1$) with residual inter-mic phase $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$. Summing $\sum_{i=0}^{M-1}e^{\mathrm{j}i\psi}$ and factoring the half-angle $e^{\mathrm{j}(M-1)\psi/2}$ yields the equal-weight DSB Dirichlet kernel and broadside narrow-beam approximation:

$$\begin{aligned}
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\quad(\psi\neq 2q\pi),\\
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md}.
\end{aligned}\tag{3-2}$$

Whenever $\psi=2q\pi$ ($q\in\mathbb Z\setminus\{0\}$), numerator and denominator vanish together and magnitude returns to $1$ ($0\ \mathrm{dB}$), spawning a **grating lobe**. Solving for $\sin\theta_g$ yields the exact grating-lobe formula and the **spatial sampling theorem**:

$$\begin{aligned}
\sin\theta_g&=\sin\theta_0 + q\,\frac{\lambda}{d}
\qquad(q\in\mathbb Z\setminus\{0\},\ |\sin\theta_g|\le 1),\\
d&\le\frac{\lambda_{\min}}{2}=\frac{c}{2f_{\max}}
\quad\Longleftrightarrow\quad
f_{\mathrm{alias}}=\frac{c}{2d}.
\end{aligned}\tag{3-3}$$

Eq. (3-3) separates two regimes. At broadside $\theta_0=0^\circ$, a grating lobe enters $[-90^\circ,+90^\circ]$ only once $d\ge\lambda$. Once steering approaches endfire $\theta_0=\pm 90^\circ$, however, any $d>\lambda/2$ immediately pulls in the $q=\mp 1$ grating lobe. Full-FOV alias-free operation therefore demands $d\le\lambda_{\min}/2$.

![Figure 188: Uniform linear array beampattern anatomy (8 mics, d=lambda/2, steered to 0 deg)](../figures_en/fig188_ula_beampattern_anatomy.png)

Four landmarks stand out in Figure 188 (click [open full resolution](../figures_en/fig188_ula_beampattern_anatomy.png)): the green central **mainlobe ($0\ \mathrm{dB}$)** crosses $-3\ \mathrm{dB}$ at **$\mathrm{HPBW}=12.8^\circ$**, flanked by natural nulls ($\pm 14.5^\circ,\pm 30^\circ$) and a **$-12.8\ \mathrm{dB}$ first sidelobe**.

**Worked Example 3-1 (Compact 4-Mic ULA Beamwidth Check)**: Take $M=4$ and $d=3\ \mathrm{cm}$ (physical span $9\ \mathrm{cm}$, $Md=12\ \mathrm{cm}$), steered to broadside $0^\circ$:

- **At $1\ \mathrm{kHz}$ (approximation breaks)**: $\lambda=0.343\ \mathrm{m}$. Eq. (3-2) gives an unphysical $145.1^\circ$; the exact kernel at endfire $90^\circ$ is $|B(90^\circ)|\approx 0.8208$ ($-1.72\ \mathrm{dB}$), so **no half-power crossing exists**.
- **At $8\ \mathrm{kHz}$ (narrow mainlobe, check grating lobes)**: $\lambda=4.29\ \mathrm{cm}$. Eq. (3-2) gives $18.14^\circ$ vs. exact **$18.73^\circ$**. Here $d/\lambda\approx 0.700$: broadside $0^\circ$ stays alias-free, yet steering to $\theta_0=60^\circ$ spawns a $0\ \mathrm{dB}$ grating lobe at $\theta_g=\arcsin(\sin 60^\circ - 1/0.700)\approx -34.27^\circ$ via Eq. (3-3) ($q=-1$).

---

**Core Checkpoint 2: A 4 cm smart speaker aliases above 4.3 kHz—why doesn't 16 kHz speech fall apart?**

Smart speakers often space mics at $d=4\ \mathrm{cm}$, setting $f_{\mathrm{alias}}=c/(2d)\approx 4.29\ \mathrm{kHz}$, yet speech front ends run at $16\ \mathrm{kHz}$ (up to $8\ \mathrm{kHz}$). Split the answer into two steps:

**Step 1 (Why one tone spawns a 0 dB ghost)**: At $d=0.04\ \mathrm{m}$ and $f=8.575\ \mathrm{kHz}$, wavelength equals spacing ($\lambda=d$). A broadside wave ($\theta=0^\circ$) gives $\psi=0$, while an endfire wave ($\theta=+90^\circ$) advances by $\psi=2\pi$ per step—one full turn, producing the exact same phase fingerprint (Figure 93).

![Figure 93: Spatial aliasing mechanism and ULA grating-lobe map across frequency](../figures_en/fig93_spatial_aliasing_grating.png)

**Step 2 (Wideband voting: true peak stands still, ghosts scatter)**: Human speech spans hundreds of hertz to $8\ \mathrm{kHz}$. In Eq. (3-3), $\sin\theta_g = \sin\theta_{\mathrm{true}} - c/(fd)$ keeps **$\theta_{\mathrm{true}}$ locked across frequency while pushing $\theta_g$ to a different angle in every bin**. In Figure 189 (8 mics, $d=4\ \mathrm{cm}$, source at $+30^\circ$; click [open full resolution](../figures_en/fig189_wideband_grating_lobe_voting.png)), single-bin $0\ \mathrm{dB}$ ghosts at $6,7,8\ \mathrm{kHz}$ scatter across $-68.3^\circ,-46.5^\circ,-34.9^\circ$. Averaging across four bins keeps $+30^\circ$ anchored at **`0.0 dB`** while collapsing the tallest ghost to **`-5.6 dB`** (measured `-5.57 dB`). Adding alias-free $0.3\text{--}3.4\ \mathrm{kHz}$ speech energy suppresses ghosts even further.

![Figure 189: Wideband voting exposes spatial aliasing (8 mics, d=4 cm, true source at +30 deg)](../figures_en/fig189_wideband_grating_lobe_voting.png)

**10-Line Wideband Disambiguation Python Snippet** (comparing $d=12\ \mathrm{cm}$ at single `4 kHz` vs. `2.6 / 3.3 / 4.0 kHz` voting):

```python
import numpy as np
grid = np.linspace(-90, 90, 361); idx = np.arange(4)
def scan(freqs, d=0.12, true_deg=30.0):
    p = np.zeros_like(grid)
    for f in freqs:
        a = np.exp(+1j*2*np.pi*f*d/343*idx*np.sin(np.deg2rad(true_deg)))
        A = np.exp(+1j*2*np.pi*f*d/343*idx[:, None]*np.sin(np.deg2rad(grid))[None, :])
        p += np.abs((a.conj() @ A) / 4) ** 2
    return 10 * np.log10(np.maximum(p / len(freqs), 1e-12))
for name, fs in [("Single 4kHz", (4000,)), ("3-Freq Vote", (2600, 3300, 4000))]:
    s = scan(fs); fmax = np.max(s[np.abs(grid - 30) > 12])
    print(f"{name}: True +30 deg = {s[240]:+.2f} dB, Max Ghost = {fmax:+.2f} dB")
```

**Endfire Sensitivity Degradation (Worked Example 3-2)**: Differentiating $\tau_{12}=(d/c)\sin\theta$ yields the small-error mapping:

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta, &
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-4}$$

For $d=4\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, and jitter $\delta\tau_{12}=10\ \mu\mathrm{s}$ (ceiling $\tau_{\max}=d/c\approx 116.62\ \mu\mathrm{s}$): broadside $\theta=0^\circ$ shifts by only **$4.91^\circ$** (exact $4.92^\circ$). Near endfire $\theta=85^\circ$ (true delay $116.17\ \mu\mathrm{s}$), $-10\ \mu\mathrm{s}$ shifts exact inversion to $65.57^\circ$ (**$19.4^\circ$** bias), while $+10\ \mu\mathrm{s}$ reaches $126.17\ \mu\mathrm{s}>\tau_{\max}$, overflowing $[-1,1]$ completely (all four cases in [E03-02](#e03-02); curve in Figure 139(b)).

##### 2. Planar Rectangular Arrays and Vogel Golden-Angle Spirals

On an $M_x\times M_y$ rectangular planar array with spacings $(d_x,d_y)$, coordinate separability factors the 2D response into a product of two axial ULAs, yet regular grids still suffer 2D periodic grating lobes at high frequencies. Acoustic imaging cameras (e.g., 64-mic arrays) instead adopt a **Vogel golden-angle spiral**, using irrational angle $\theta_{\mathrm{gold}}=\pi(3-\sqrt{5})\approx 137.508^\circ$ to avoid repeating integer baseline ratios:

$$\begin{aligned}
B_{\mathrm{rect}}(u_x,u_y)&=B_x(u_x)\,B_y(u_y),\\
r_m&=R\sqrt{\frac{m}{M}},\qquad
\alpha_m=\pi m\bigl(3-\sqrt{5}\bigr)
\qquad(m=1,\dots,M).
\end{aligned}\tag{3-5}$$

In `micro_toys/toy13_acoustic_imaging_clean_sc.py` (64 mics, $R=0.25\ \mathrm{m}$, $6\ \mathrm{kHz}$), replacing equal-angle spacing with Eq. (3-5) lifts the point-spread function's peak-to-sidelobe ratio (PSLR) from `4.4 dB` to **`21.3 dB`**.

##### 3. UCA Modal Space (Phase-Mode Transform) and the $J_n(\kappa r)$ Bessel Null Trap

Place $M$ mics uniformly around radius $r$ at angles $\alpha_i=2\pi i/M$ ($i=m-1$). Expanding the horizontal steering vector via the **Jacobi-Anger identity** and applying an $n$-th-order circular spatial DFT $w_{n,i}=\frac{1}{M}e^{+\mathrm{j}n\alpha_i}$ yields the excited phase mode $b_n(\theta)$ via discrete orthogonality $\frac{1}{M}\sum_{i=0}^{M-1}e^{\mathrm{j}(q-n)\alpha_i}=\sum_{p\in\mathbb Z}\delta_{q-n,pM}$:

$$\begin{aligned}
a_{i+1}(\theta)&=e^{+\mathrm{j}\kappa r\cos(\theta-\alpha_i)}
=\sum_{q=-\infty}^{\infty}\mathrm{j}^q J_q(\kappa r)\,e^{\mathrm{j}q(\theta-\alpha_i)},\\
b_n(\theta)&=\underbrace{\mathrm{j}^n J_n(\kappa r)\,e^{\mathrm{j}n\theta}}_{\text{desired main mode}}
+\underbrace{\sum_{p\neq 0}\mathrm{j}^{n+pM}J_{n+pM}(\kappa r)\,e^{\mathrm{j}(n+pM)\theta}}_{\text{spatial-aliasing error modes}}.
\end{aligned}\tag{3-6}$$

Because $J_q(\kappa r)$ decays super-exponentially for $|q|>\kappa r$, the active modal order is $N_{\mathrm{eff}}\approx\lceil\kappa r\rceil$, and alias-free extraction caps order at $N_{\max}=\lfloor(M-1)/2\rfloor$ (for even $M$, modes $\pm M/2$ overlap into a standing wave, so $M=6$ supports $N_{\max}=2$ while $M=7$ supports $N_{\max}=3$).

**Why do hollow circular rings go deaf at specific high frequencies?** The main-mode amplitude $|J_n(\kappa r)|$ in Eq. (3-6) vanishes identically at every cylindrical Bessel zero $J_n(\kappa r)=0$! The omnidirectional mode $J_0(\kappa r)$ nulls at $\kappa r\approx 2.4048$ and dipole mode $J_1(\kappa r)$ nulls at $\kappa r\approx 3.8317$. Naive division by $\mathrm{j}^n J_n(\kappa r)$ blows up sensor white noise to infinity around those zeros.

Three remedies break the trap: (1) **Tikhonov radial equalization** capping noise amplification; (2) adding a **7th center microphone ($6+1$ UCA)** whose $r=0$ response stays at $J_0(0)=1$ forever, fused via maximal-ratio combining on $n=0$; or (3) using **concentric dual rings** (choosing radii without shared $J_n$ zeros) or a **rigid cylindrical/spherical baffle** (see §3.2.3):

$$\begin{aligned}
x_{\mathrm{eq},n}&=\frac{(-\mathrm{j})^n J_n(\kappa r)}{|J_n(\kappa r)|^2+\lambda_{\mathrm{reg}}}\,x_{\mathrm{pm},n},\\
y_0&=\frac{J_0(\kappa r)\,x_{\mathrm{pm},0}+x_{\mathrm{center}}}{J_0^2(\kappa r)+1}.
\end{aligned}\tag{3-7}$$

**Algorithm 3.1 Diagram (UCA Phase-Mode Transform with 6+1 Center-Mic Rescue)**:

```text
+-----------------------+      +------------------------------------------+
| M-mic UCA snap X_f    | ---> | Circular DFT matrix F_e: (2N+1) x M      |
| shape: (M, T)         |      | [F_e]_{n,i} = (1/M) * exp(+j * n * a_i)  |
+-----------------------+      +------------------------------------------+
                                                    | x_pm: (2N+1, T)
                                                    v
+-----------------------+      +------------------------------------------+
| Center mic x_center   | ---> | Radial Tikhonov EQ + n=0 MRC fusion      |
| shape: (1, T), J0=1   |      | Prevents J_n(kr)=0 blow-up on open rings |
+-----------------------+      +------------------------------------------+
                                                    | x_eq: (2N+1, T)
                                                    v
                               +------------------------------------------+
                               | ULA-like Vandermonde modes -> UCA-ESPRIT |
                               +------------------------------------------+
```

**Algorithm 3.1 Executable Pseudocode (UCA Phase-Mode Transform)**:

```python
def uca_phase_mode_transform(X_f, f_hz, r_m, M, N_mode=None,
                             reg=1e-2, c=343.0, x_center=None):
    """X_f: complex128 (M, T) single-bin UCA snapshot -> equalized modes (2N+1, T)"""
    kr = 2.0 * np.pi * f_hz * r_m / c
    if N_mode is None:
        N_mode = min(int(np.ceil(kr)), (M - 1) // 2)
    modes = np.arange(-N_mode, N_mode + 1)
    alpha = 2.0 * np.pi * np.arange(M) / M            # 0-based ring angles (M,)
    F_e = np.exp(1j * np.outer(modes, alpha)) / float(M)
    x_pm = F_e @ X_f                                  # raw phase modes (2N+1, T)

    Jn = bessel_jv(modes, kr)                         # first-kind Bessel J_n(kr)
    c_n = (1j ** modes) * Jn
    # Tikhonov radial EQ prevents division by zero near Bessel nulls
    eq_gain = np.conj(c_n) / (np.abs(c_n) ** 2 + reg)
    x_eq = eq_gain[:, None] * x_pm
    if x_center is not None:                          # 6+1 center mic rescues n=0
        idx0 = N_mode
        j0 = Jn[idx0]
        x_eq[idx0] = (j0 * x_pm[idx0] + x_center) / (j0 ** 2 + 1.0)
    return x_eq, modes
```

**Toy Calculation (6+1 Tabletop Ring $J_0$ Null Rescue)**: On a common $6+1$ development board with outer radius $r=4.63\ \mathrm{cm}$, setting $\kappa r=2.4048$ places the $0$-th-order null squarely at $f_{J_0}=\frac{2.4048\times 343}{2\pi\times 0.0463}=\mathbf{2835\ \mathrm{Hz}}$ ($2.84\ \mathrm{kHz}$), right inside the critical speech consonant band. A hollow 6-mic ring loses $n=0$ completely there; fusing the 7th center mic via Eq. (3-7) gives $y_0=\frac{0\cdot x_{\mathrm{pm},0}+x_{\mathrm{center}}}{0+1}=x_{\mathrm{center}}$, preserving a smooth omnidirectional reference.

**Failure boundaries**: (1) Wideband voting fails if a loud interferer is a narrowband whistle or pure-tone alarm above $6\ \mathrm{kHz}$; (2) for $\kappa r > M/2$, spatial-aliasing terms $p=\pm 1$ in Eq. (3-6) corrupt the Vandermonde structure and lift modal sidelobes, requiring smaller effective aperture or wideband spatial-domain methods.

**Hands-On Micro-Toy (Toy 03 Real Mode) & Browser Lab**: Run [Toy 03 (Spatial Aliasing)](../micro_toys/toy03_spatial_aliasing.py) in `--mode real` on genuine speech spectra (collapsing the `12 cm` `0.0 dB` single-tone ghost to a `+3.71 dB` true-to-ghost margin), or drag sliders live in the [4-Mic Interactive Lab](../assets/readme/lab/array-lab.html?lang=en):

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode baseline --en
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode real --en
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --break wide_spacing --en
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --verify --en
```

<a name="sec-3-2-2"></a>

#### 3.2.2 Algorithm 3.3: General $N$-th-Order Differential Arrays (DMA) and the White-Noise Gain Cliff

**Physical intuition**: An earbud stem or AR-glasses temple leaves only $d=1\text{--}1.5\ \mathrm{cm}$ between mics—under one-twentieth of a $1\ \mathrm{kHz}$ wavelength—where equal-weight DSB is nearly omnidirectional. **Differential Microphone Arrays (DMAs)** measure first- or $N$-th-order spatial pressure differences (approximating $\partial^N p/\partial x^N$) to carve frequency-invariant cardioid, hypercardioid, or higher-order patterns inside tiny apertures. The price is steep: low-frequency target amplitude drops as $(\kappa d)^N$ while independent circuit noise adds constructively, plunging White Noise Gain (WNG) at a $(\kappa d)^{2N}$ slope (noise power scaling as $(\kappa d)^{-2N}$).

##### 1. First-Order Endfire DMA and Unit-Circle Chord Geometry (Worked Example 3-3)

Direct subtraction $x_1(t)-x_2(t)$ stays front–back symmetric, yielding only a figure-of-eight ([E03-05](#e03-05)). Inserting an electrical delay $\tau_0=d/c$ on rear mic $x_2$ breaks symmetry and nulls $180^\circ$ sound:

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-8}$$

![Figure 190: First-order DMA unit-circle chord geometry and four classic polar patterns](../figures_en/fig190_dma_cardioid_figure8.png)

In Figure 190(a) (click [open full resolution](../figures_en/fig190_dma_cardioid_figure8.png)), magnitude $|1-e^{\mathrm{j}\psi}|$ equals the green unit-circle chord; when electrical delay cancels acoustic lag ($\psi=0$), chord length hits zero. Tuning weight ratio $\alpha$ sweeps $B(\theta)=\alpha+(1-\alpha)\cos\theta$ across **omnidirectional ($\alpha=1$), figure-of-eight ($\alpha=0$), cardioid ($\alpha=0.5$, null at $180^\circ$), hypercardioid ($\alpha=0.25$, nulls at $\pm 109.5^\circ$), and supercardioid ($\alpha\approx 0.366$, nulls at $\pm 125.3^\circ$)**.

**Worked Example 3-3 (Five-Step $1\ \mathrm{cm}$ Endfire Cardioid Check)**: Take $d=1\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, and $f=1\ \mathrm{kHz}$:

1. **One-way delay and phase**: $\Delta\tau=d/c\approx 29.15\ \mu\mathrm{s}$, $\phi_{\mathrm d}=\kappa d\approx 0.1832\ \mathrm{rad}\approx 10.50^\circ$.
2. **Rear null ($180^\circ$)**: Electrical delay $\Delta\tau$ matches rear acoustic lag exactly, giving $y(t)=0$.
3. **Frontal loss ($0^\circ$)**: Cumulative rear lag $2\phi_{\mathrm d}\approx 21.0^\circ$ gives chord $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|=2\sin\phi_{\mathrm d}\approx 0.3643$ (**$-8.77\ \mathrm{dB}$**).
4. **White-noise penalty**: Subtracting independent noises doubles noise power ($+3.01\ \mathrm{dB}$), giving $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(2\sin^2\phi_{\mathrm d})\approx\mathbf{-11.78\ \mathrm{dB}}$ ($15.07\times$ noise power after makeup gain).
5. **$1\%$ gain mismatch**: A $1.01$ rear gain leaves $0.01$ ($-40\ \mathrm{dB}$) leakage; dividing by frontal $0.3663$ fills the normalized null to **$-31.28\ \mathrm{dB}$** (hear [E03-12](#e03-12)).

##### 2. General $N$-th-Order Endfire and 2D Steerable Circular Jacobi-Anger DMAs

Generalizing to order $N$ (Elko 2000; Benesty & Chen 2012) follows two canonical paths:

- **Minimum-norm endfire $N$-th-order DMA**: Cascade $N$ first-order stages or enforce distortionless response at $0^\circ$ plus $N$ nulls $\theta_1,\dots,\theta_N$ across $M\ge N+1$ tight ULA sensors. Stacking $\mathbf A(f)=[\vec a(f,0),\vec a(f,\theta_1),\dots,\vec a(f,\theta_N)]\in\mathbb C^{M\times(N+1)}$ and taking the regularized minimum-norm solution exploits extra mics ($M>N+1$) to raise low-frequency WNG:

$$\begin{aligned}
\mathbf A^H(f)\,\vec w(f)&=\vec e_1=[1,0,\dots,0]^\top,\\
\vec w_{\mathrm{MN}}(f)&=\mathbf A(f)\bigl(\mathbf A^H(f)\mathbf A(f)+\delta_{\mathrm{dl}}\mathbf I_{N+1}\bigr)^{-1}\vec e_1.
\end{aligned}\tag{3-9}$$

- **2D steerable circular $N$-th-order DMA**: Linear DMAs peak only along endfire ($0^\circ/180^\circ$). Placing $M\ge 2N+1$ mics on a small radius-$r$ ring, expand the desired symmetric $N$-th-order pattern around arbitrary steering angle $\theta_0$ as $\mathcal B_N(\theta-\theta_0)=\sum_{n=-N}^{N}c_n e^{\mathrm{j}n(\theta-\theta_0)}$ (e.g., cardioid $c_0=1/2,\ c_{\pm 1}=1/4$). Matching circular harmonics against Eq. (3-6) under $B(\theta)=\vec w^H(f)\vec a(f,\theta)$ yields a linear system in **conjugated weights $\vec w^*(f)$** (keep the outer conjugate so steering does not mirror):

$$\begin{aligned}
\mathbf\Psi(f)\,\vec w^*(f)&=\vec b(\theta_0),\\
[\mathbf\Psi]_{n,m}&=\mathrm{j}^n J_n(\kappa r)\,e^{-\mathrm{j}n\alpha_{m-1}},
\qquad [\vec b(\theta_0)]_n=c_n e^{-\mathrm{j}n\theta_0},\\
\vec w(f)&=\Bigl[\mathbf\Psi^H\bigl(\mathbf\Psi\mathbf\Psi^H+\varepsilon_{\mathrm{dl}}\mathbf I_{2N+1}\bigr)^{-1}\vec b(\theta_0)\Bigr]^*.
\end{aligned}\tag{3-10}$$

**Algorithm 3.3 Diagram (2D Steerable Circular $N$-th-Order DMA with Adaptive WNG Guard)**:

```text
+------------------------------+     +------------------------------------+
| Steer angle θ0 + coeffs c_n  | --> | Build modal target b(θ0): (2N+1,)  |
+------------------------------+     +------------------------------------+
                                                      |
+------------------------------+     +------------------------------------+
| UCA angles α_i, radius r, f  | --> | Build Jacobi-Anger matrix Ψ(f)     |
+------------------------------+     | shape: (2N+1) x M (needs M >= 2N+1)|
                                     +------------------------------------+
                                                      |
                                                      v
                                     +------------------------------------+
                                     | Regularized min-norm (with conj!): |
                                     | w = conj(Ψ^H(Ψ Ψ^H + δ I)^-1 b)    |
                                     +------------------------------------+
                                                      |
                                                      v
                                     +------------------------------------+
                                     | Check WNG = 1/||w||^2 >= WNG_min?  |
                                     | No -> raise δ; Yes -> output w(f)  |
                                     +------------------------------------+
```

**Algorithm 3.3 Executable Pseudocode (Steerable Circular $N$-th-Order DMA)**:

```python
def steerable_circular_dma(f_hz, theta0_rad, r_m, M, c_coeffs,
                           wng_min_db=-10.0, c=343.0):
    """c_coeffs: length 2N+1 (cardioid [0.25, 0.5, 0.25], supercardioid [0.317, 0.366, 0.317])"""
    N = (len(c_coeffs) - 1) // 2
    assert M >= 2 * N + 1, "Requires M >= 2N + 1 for alias-free Nth-order circular DMA"
    modes = np.arange(-N, N + 1)
    alpha = 2.0 * np.pi * np.arange(M) / M
    kr = 2.0 * np.pi * f_hz * r_m / c

    Jn = bessel_jv(modes, kr)
    Psi = ((1j ** modes) * Jn)[:, None] * np.exp(-1j * np.outer(modes, alpha))
    b = np.asarray(c_coeffs, dtype=np.complex128) * np.exp(-1j * modes * theta0_rad)

    wng_min_lin = 10.0 ** (wng_min_db / 10.0)
    delta = 1e-10
    gram = Psi @ Psi.conj().T
    a0 = np.exp(1j * kr * np.cos(theta0_rad - alpha))
    for _ in range(40):
        # Solve Ψ w* = b and normalize unity distortionless response at θ0
        w = np.conj(Psi.conj().T @ np.linalg.solve(gram + delta * np.eye(2 * N + 1), b))
        w = w / (np.vdot(w, a0) + 1e-12)
        if 1.0 / np.real(np.vdot(w, w)) >= wng_min_lin:
            break
        delta *= 2.5
    return w
```

**Quantitative Toy Calculation (First- vs. Second-Order DMA at $d=1.5\ \mathrm{cm}$, $f=300\ \mathrm{Hz}$)**: Here $\kappa d = 2\pi\times 300\times 0.015/343 = \mathbf{0.08243\ \mathrm{rad}}$ ($4.72^\circ$):

| Differential Order $N$ | Endfire $0^\circ$ Magnitude $\|H(0^\circ)\|$ | Independent Noise Sum $\sum\|w_m\|^2$ | Computed $\mathrm{WNG}$ | Post-EQ Noise Power Gain |
|---|---:|---:|---:|---:|
| **1st-Order Cardioid ($M=2$)** | $2\sin(\kappa d)=0.1647$ (`-15.67 dB`) | $1^2+(-1)^2=2$ (`+3.01 dB`) | **`-18.68 dB`** | **$73.8\times$** |
| **2nd-Order Cascade ($M=3$)** | $(2\sin\kappa d)^2=0.02712$ (`-31.33 dB`) | $1^2+(-2)^2+1^2=6$ (`+7.78 dB`) | **`-39.12 dB`** | **$8158\times$** |

Stepping from first- to second-order at $300\ \mathrm{Hz}$ drops WNG by another **`20.44 dB`**—magnifying circuit noise power from $73.8\times$ to **$8158\times$** and confirming the $(\kappa d)^{-2N}$ noise cliff. Worse, $1/f^N$ makeup EQ also boosts MEMS $1/f$ flicker noise, so below a knee frequency ($250\text{--}400\ \mathrm{Hz}$) regularization $\delta_{\mathrm{dl}}$ must smoothly relax the pattern toward lower order or omnidirectional ([Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1)).

**Failure boundaries**: (1) A tiny $\pm 0.5\ \mathrm{dB}$ / $\pm 2^\circ$ mismatch degrades a second-order $-30\ \mathrm{dB}$ null to $-8\ \mathrm{dB}$; (2) above $\kappa d=\pi$ ($11.43\ \mathrm{kHz}$ at $d=1.5\ \mathrm{cm}$), the cardioid null flips to the front, reversing front-to-back directivity.

<a name="sec-3-2-3"></a>

#### 3.2.3 Algorithm 3.2: 2D Rings, Baseline Rank, and 3D Rigid Spherical Arrays

**Physical intuition**: Linear arrays and dual-mic DMAs resolve only a 1D cone angle, and planar arrays retain upper/lower mirrors until sensors span a full 3D rank-3 baseline. Flush-mounting mics onto a solid rigid sphere goes one step further: quadrature scattered waves on the hard boundary completely eliminate every open-sphere Bessel blind spot.

##### 1. Baseline Rank and Near-Planar Conditioning

Stack relative baselines $\vec b_m^\top=(\vec r_m-\vec r_1)^\top$ into $(M-1)\times 3$ matrix $\mathbf G$. Eq. (3-1) becomes a linear system (bottom line gives unconstrained normal shift from $\Delta\tau_z$ on orthogonal near-planar $\mathbf G=\operatorname{diag}(d,d,h)$):

$$\begin{aligned}
\mathbf G\vec u&=-c\vec\tau,\qquad \|\vec u\|_2=1,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-11}$$

Baseline rank $\operatorname{rank}(\mathbf G)$ sets independent spatial DOFs (Figures 139 and 46): rank 1 leaves a **cone of confusion**, rank 2 leaves **upper/lower mirrors** $u_z=\pm\sqrt{1-u_x^2-u_y^2}$, and rank 3 locks 3D $\vec u$ uniquely. Yet out-of-plane height $h$ cannot be paper-thin: shrinking $h$ from $40\ \mathrm{mm}$ to $0.4\ \mathrm{mm}$ (Figure 46) multiplies condition number $100\times$, letting $1\ \mu\mathrm{s}$ jitter push $u_z$ outside $[-1,1]$ ([E03-14](#e03-14)).

![Figure 139 Geometric rank-deficiency mirror ambiguities and endfire 1/cos(theta) error amplification](../figures_en/fig139_rank_ambiguity_endfire_error.png)

![Figure 46 Unconstrained linear normal-component sensitivity and mirror delay gap on near-planar layouts](../figures_en/fig46_near_planar_sensitivity.png)

##### 2. 2D 6-Mic UCA Exact Aliasing and Multi-Frequency Disambiguation (Worked Example 3-4)

Tabletop smart speakers often use a 6-mic ring of radius $r=3.75\ \mathrm{cm}$ (diameter $D=7.5\ \mathrm{cm}$, adjacent chord $d=r=3.75\ \mathrm{cm}$):

1. **Exact horizontal alias ceiling $d<\lambda/\sqrt{3}$ ($5.28\ \mathrm{kHz}$)**: Six hexagon vertices form three horizontal rows spaced by $d_\perp=\frac{\sqrt{3}}{2}d$. Separating front from back requires $d_\perp<\lambda/2\iff d<\lambda/\sqrt{3}\approx 0.577\lambda$, giving critical frequency **$f_*=c/(\sqrt{3}d)\approx 5280.8\ \mathrm{Hz}$** (reciprocal-lattice proof in [Tucker et al., IEEE SPL 2022](https://doi.org/10.1109/LSP.2022.3224834) and the [Advanced Deep Dive](../deep-dives_en/doa-bf-advanced.md#sec-1-1)). Full 3D aliasing occurs when every baseline phase difference is an integer turn:

   $$\begin{aligned}
   \frac{(\vec r_m-\vec r_1)^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
   \qquad(m=2,\dots,M).
   \end{aligned}\tag{3-12}$$

2. **Exact circular beamwidth**: With 0-based loop index $i=0,\dots,M-1$ for mic $m=i+1$, equal-weight UCA response reads:

   $$\begin{aligned}
   \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
   \psi_i&=\kappa\,\vec r_{i+1}^\top(\vec u_\theta-\vec u_{\theta_0}),\\
   B(f,\theta;\theta_0)&=\frac1M\sum_{i=0}^{M-1}e^{\mathrm{j}\psi_i}.
   \end{aligned}\tag{3-13}$$

   Root-finding yields exact $\mathrm{HPBW}=220.23^\circ$ at $1\ \mathrm{kHz}$ ($D/\lambda\approx 0.219$), tightening to **$47.31^\circ$** at $4\ \mathrm{kHz}$ ($D/\lambda\approx 0.875$). A continuous ring approaches $J_0$, with a $-7.90\ \mathrm{dB}$ first sidelobe ([Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)).

3. **Multi-frequency relative manifold disambiguation above $5.28\ \mathrm{kHz}$ (Figure 47)**: Because unknown speech bin amplitude $\beta$ varies across frequency, least-squares projection cancels $\beta$ per bin, leaving normalized coherence $\rho_f$ and residual $\eta_f$ between true steering $\vec a_t$ and candidate $\vec a_c$:

   $$\begin{aligned}
   \hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}\|\vec a_t-\beta\vec a_c\|_2^2
   =\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
   \rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
   \eta_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}{\|\vec a_t\|_2^2}=1-\rho_f^2.
   \end{aligned}\tag{3-14}$$

   ![Figure 47 Multi-frequency relative manifold comparison on a 6-mic ring](../figures_en/fig47_hexagon_multifrequency.png)

   In Figure 47, symmetric $8\ \mathrm{kHz}$ aliases $\vec u$ ($48.69^\circ$) and $\vec v$ ($131.31^\circ$) both score $1$ on the dashed $8\ \mathrm{kHz}$ curve, whereas $4\ \mathrm{kHz}$ (solid curve) drops false direction $\vec v$ to $\rho_f^2=1/9\approx 0.111$ ($\eta_f=8/9$), cleanly breaking the tie (see [E03-15](#e03-15) and [E03-08](#e03-08)).

##### 3. 3D Rigid Spherical Array and Radial Modal Strength $b_n(\kappa R)$

For full $4\pi$ coverage (such as a 32-mic Eigenmike em32), place $M$ mics on a radius-$R$ sphere at directions $\Omega_m$ under a unit plane wave from $\Omega_k$ (Meyer & Elko 2002; Rafaely 2015). Expanding incident and outgoing scattered fields in spherical harmonics $Y_n^{m'}(\Omega)$ gives:

- **Incident wave**: $p_{\mathrm{inc}}(r,\Omega)=\sum_{n=0}^{\infty}\sum_{m'=-n}^{n} 4\pi\mathrm{j}^n j_n(\kappa r)Y_n^{m'*}(\Omega_k)Y_n^{m'}(\Omega)$;
- **Scattered wave**: $p_{\mathrm{scat}}(r,\Omega)=\sum_{n=0}^{\infty}\sum_{m'=-n}^{n} c_{nm'} h_n^{(2)}(\kappa r)Y_n^{m'}(\Omega)$, where $h_n^{(2)}=j_n-\mathrm{j}y_n$ is the second-kind spherical Hankel function satisfying outgoing radiation.

Imposing zero normal particle velocity on the rigid surface $r=R$, $\left.\frac{\partial}{\partial r}(p_{\mathrm{inc}}+p_{\mathrm{scat}})\right|_{r=R}=0$, solves $c_{nm'}=-4\pi\mathrm{j}^n\frac{j_n'(\kappa R)}{h_n^{(2)\prime}(\kappa R)}Y_n^{m'*}(\Omega_k)$. Substituting back into $p(R,\Omega)=p_{\mathrm{inc}}+p_{\mathrm{scat}}$ and applying the Wronskian identity $j_n(x)h_n^{(2)\prime}(x)-j_n'(x)h_n^{(2)}(x)=-\mathrm{j}/x^2$ gives the open- and rigid-sphere modal strengths $b_n(\kappa R)$:

$$\begin{aligned}
b_n^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^n\,j_n(\kappa R),\\
b_n^{\mathrm{rigid}}(\kappa R)&=4\pi\mathrm{j}^n\left[j_n(\kappa R)-\frac{j_n'(\kappa R)}{h_n^{(2)\prime}(\kappa R)}\,h_n^{(2)}(\kappa R)\right]
=\frac{4\pi\mathrm{j}^{n-1}}{(\kappa R)^2\,h_n^{(2)\prime}(\kappa R)}.
\end{aligned}\tag{3-15}$$

**Why rigid spheres kill $j_n(\kappa R)=0$ nulls yet need low-frequency Tikhonov limiting**:

- **Zero blind spots across frequency**: An open sphere depends only on real standing-wave $j_n(\kappa R)$, vanishing at every spherical Bessel root. A rigid sphere adds quadrature scattered $y_n$ into $h_n^{(2)\prime}=j_n'-\mathrm{j}y_n'$; because zeros of $j_n'$ and $y_n'$ interlace and $|h_n^{(2)\prime}(x)|$ stays finite for all $x>0$, $|b_n^{\mathrm{rigid}}(\kappa R)|>0$ holds everywhere ([Appendix C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3), [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)).
- **Low-frequency $1/b_n$ noise blow-up and Tikhonov radial EQ**: For $\kappa R\ll n$, $|b_n^{\mathrm{rigid}}(\kappa R)|\propto (\kappa R)^n$ plunges rapidly. Direct plane-wave decomposition $a_{nm'}=p_{nm'}/b_n(\kappa R)$ amplifies circuit noise by tens of thousands. **Tikhonov radial equalization** $d_n(\kappa R)$ locks peak modal gain strictly to $G_{\max}$ (typically $15\text{--}20\ \mathrm{dB}$):

$$\begin{aligned}
d_n(\kappa R)&=\frac{b_n^*(\kappa R)}{|b_n(\kappa R)|^2+\lambda_{\mathrm{reg}}^2}, &
\lambda_{\mathrm{reg}}&=\frac{1}{2\,G_{\max}}, &
G_{\max}&=10^{G_{\max,\mathrm{dB}}/20}.
\end{aligned}\tag{3-16}$$

Because $|b_n|/(|b_n|^2+\lambda_{\mathrm{reg}}^2)\le 1/(2\lambda_{\mathrm{reg}})=G_{\max}$, Eq. (3-16) caps noise amplification globally, while alias-free $N_{\mathrm{sh}}$-order encoding requires $M\ge (N_{\mathrm{sh}}+1)^2$ quadrature sensors.

**Algorithm 3.2 Diagram (3D Rigid Spherical Encoding and Tikhonov PWD)**:

```text
+---------------------------+     +----------------------------------------+
| M-mic sphere spectrum P_f | --> | Forward SHT: p_nm = Y^H diag(w_m) P_f  |
| shape: (M, T), M>=(N+1)^2 |     | shape: ((N_sh+1)^2, T), weights w_m    |
+---------------------------+     +----------------------------------------+
                                                      |
                                                      v
+---------------------------+     +----------------------------------------+
| Rigid b_n(kR) + cap G_max | --> | Tikhonov radial EQ d_n(kR):            |
| λ_reg = 1 / (2 * G_max)   |     | d_n = b_n* / (|b_n|^2 + λ_reg^2)       |
+---------------------------+     +----------------------------------------+
                                                  | a_nm: ((N_sh+1)^2, T)
                                                      v
                                  +----------------------------------------+
                                  | Plane-Wave Decomp / SH Beam y(Ω0)      |
                                  +----------------------------------------+
```

**Algorithm 3.2 Executable Pseudocode (Rigid-Sphere Radial Strength & Tikhonov SHT)**:

```python
def rigid_sphere_bn(n_max, kr):
    """Compute rigid-sphere modal strengths b_n(kr) for n=0..n_max in pure NumPy."""
    x = max(float(kr), 1e-6)
    j = np.zeros(n_max + 2); y = np.zeros(n_max + 2)
    j[0], j[1] = np.sin(x) / x, np.sin(x) / (x ** 2) - np.cos(x) / x
    y[0], y[1] = -np.cos(x) / x, -np.cos(x) / (x ** 2) - np.sin(x) / x
    for n in range(1, n_max + 1):
        j[n + 1] = (2 * n + 1) / x * j[n] - j[n - 1]
        y[n + 1] = (2 * n + 1) / x * y[n] - y[n - 1]
    b = np.zeros(n_max + 1, dtype=np.complex128)
    for n in range(n_max + 1):
        jp = -j[1] if n == 0 else j[n - 1] - (n + 1) / x * j[n]
        yp = -y[1] if n == 0 else y[n - 1] - (n + 1) / x * y[n]
        hn2_p = jp - 1j * yp
        b[n] = 4.0 * np.pi * (1j ** (n - 1)) / ((x ** 2) * hn2_p)
    return b

def sma_tikhonov_encode(P_f, Y_mat, quad_w, f_hz, R_m, N_sh,
                        max_gain_db=18.0, c=343.0):
    """P_f: (M, T); Y_mat: (M, (N_sh+1)^2) -> regularized SH coefficients a_nm."""
    kr = 2.0 * np.pi * f_hz * R_m / c
    b_n = rigid_sphere_bn(N_sh, kr)
    b_vec = np.concatenate([np.full(2 * n + 1, b_n[n]) for n in range(N_sh + 1)])
    lam_reg = 1.0 / (2.0 * (10.0 ** (max_gain_db / 20.0)))
    d_vec = np.conj(b_vec) / (np.abs(b_vec) ** 2 + lam_reg ** 2)
    p_nm = (Y_mat.conj().T * quad_w[None, :]) @ P_f
    return d_vec[:, None] * p_nm
```

**Toy Calculation (Eigenmike em32 Rigid Sphere $R=4.2\ \mathrm{cm}$ Dual-Frequency Check)**:

- **At $4083\ \mathrm{Hz}$ ($\kappa R=\pi$, open-sphere $n=0$ null)**: Open sphere gives $|b_0^{\mathrm{open}}|=4\pi|j_0(\pi)|=0$ (completely deaf), whereas rigid sphere sustains $|b_0^{\mathrm{rigid}}|=3.81$ ($+11.62\ \mathrm{dB}$).
- **At $300\ \mathrm{Hz}$ ($\kappa R=0.2308$, low-frequency noise cliff)**: Rigid $0$-th order gives $|b_0^{\mathrm{rigid}}|=12.24$ ($+21.76\ \mathrm{dB}$), $1$-st order gives $1.45$ ($+3.23\ \mathrm{dB}$), yet $4$-th order drops to $6.78\times 10^{-5}$ ($-83.38\ \mathrm{dB}$—a **`-105.1 dB`** gap below $n=0$). Capping $G_{\max,\mathrm{dB}}=18\ \mathrm{dB}$ ($\lambda_{\mathrm{reg}}\approx 0.0629$) via Eq. (3-16) smoothly rolls off $|d_4|\approx 0.017$ ($-35\ \mathrm{dB}$), preventing noise explosion.

**Failure boundaries**: (1) Above spatial-aliasing limit $\kappa R>N_{\mathrm{sh}}$ (around $f_{\mathrm{alias}}=\frac{4\times 343}{2\pi\times 0.042}\approx 5.20\ \mathrm{kHz}$ on em32), higher orders alias into lower SH channels; (2) rigid scattering magnifies low-frequency effective delay to $1.5\times$ free-field diameter (Kuhn diffraction), biasing naive free-field DOA inversion ([E03-17](#e03-17)).

<a name="sec-3-2-4"></a>

#### 3.2.4 Four Design Rules, Sensor-Count Trade-Offs, and Selection Checklist

Four rules distill all 1D–3D physics: (1) angular resolution tracks electrical size $D/\lambda$; (2) topology must match target angular coverage and rank; (3) rigid baffles and tabletops belong inside the manifold; and (4) **doubling mics adds only $+3.01\ \mathrm{dB}$ WNG while covariance storage scales as $O(M^2)$ and inversion as $O(M^3)$** (Figure 9; click [open full resolution](../figures_en/fig09_tradeoffs.png)).

![Figure 9 Microphone count, ideal White Noise Gain, and covariance data scaling](../figures_en/fig09_tradeoffs.png)

Follow a five-step selection checklist at project kickoff: (1) fix speech band $[f_{\min},f_{\max}]$ and coverage (1D ULA, 2D UCA, or 3D sphere); (2) lock alias-free spacing from $f_{\max}$ ($c/(2f_{\max})$ for ULA, $c/(\sqrt{3}f_{\max})$ for 6-mic UCA); (3) check low-frequency mainlobe from $f_{\min}$ and enclosure span $D_{\max}$, switching to DMA/superdirective if $D_{\max}\ll\lambda_{\max}$; (4) trade $M$ across WNG, interference DOFs ($\le M-1$), and compute cost; (5) verify out-of-plane conditioning, baffle scattering, tabletop comb notches, and port sealing tolerances.

<a name="sec-3-3"></a>

### 3.3 Algorithm 3.4: Sparse Arrays (Nested / Coprime / Super-Nested) and Difference Coarrays

<a name="sec-3-3-1"></a>

#### 3.3.1 Sparse Ruler Intuition and Three Closed-Form Layouts (Nested / Coprime / Super-Nested)

**Physical intuition**: Uniform arrays waste repeated spacings—a 6-mic ULA `{0,1,2,3,4,5}` measures spacing `1` five times yet caps its span at `5`. **Sparse arrays** act like a **ruler missing middle ticks**: placing just 4 physical mics at **`{0, 1, 4, 6}`** builds `2 = 6-4`, `3 = 4-1`, and `5 = 6-1`, filling **all 13 consecutive integer lags from `-6` to `+6` without a single hole**, equivalent to a 7-mic virtual ULA `{0,1,2,3,4,5,6}` (Figure 191; click [open full resolution](../figures_en/fig191_sparse_ruler_virtual_coarray.png)).

![Figure 191: Sparse-array four-piece ruler game building a continuous 7-mic virtual aperture](../figures_en/fig191_sparse_ruler_virtual_coarray.png)

Because spatial covariance $R_{ij}=\mathbb E[X_i X_j^*]$ conjugates channel $j$, phases subtract into $e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u}$. The unique set of ordered differences $\mathbb D=\{p_i-p_j\}$ forms the **difference coarray**.

In half-wavelength grid units $d_0=\lambda/2$, three canonical sparse layouts follow closed-form position sets (Pal & Vaidyanathan 2010; Vaidyanathan & Pal 2011; Liu & Vaidyanathan 2016):

$$\begin{aligned}
\mathbb S_{\mathrm{NA}}&=\{1,2,\dots,N_1\}\cup\bigl\{m(N_1+1)\mid m=1,\dots,N_2\bigr\}
\qquad(M=N_1+N_2),\\
\mathbb S_{\mathrm{ECA}}&=\bigl\{0,N_c,\dots,(2M_c-1)N_c\bigr\}\cup\bigl\{0,M_c,\dots,(N_c-1)M_c\bigr\}
\qquad(\gcd(M_c,N_c)=1),\\
L_u^{\mathrm{NA}}&=N_2(N_1+1)-1=O(M^2/4),
\qquad L_u^{\mathrm{ECA}}=M_c N_c+M_c-1.
\end{aligned}\tag{3-17}$$

- **Two-Level Nested Array**: Combines a dense $N_1$-mic subarray (spacing $1\cdot d_0$) with a sparse $N_2$-mic subarray (spacing $(N_1+1)d_0$). Setting $N_1=\lfloor M/2\rfloor,\ N_2=\lceil M/2\rceil$ yields a **hole-free** coarray over $[-L_u,+L_u]$, expanding $M$ physical mics into $2L_u+1=O(M^2/2)$ consecutive virtual lags.
- **Extended Coprime Array**: Uses coprime integers $M_c<N_c$ across $2M_c+N_c-1$ mics, reducing adjacent pairs at the cost of outer coarray holes.
- **Super-Nested Array**: Standard nested arrays pack $\{1,2,\dots,N_1\}$ side by side, creating $w(1)=N_1$ tightly coupled unit-spaced pairs vulnerable to acoustic/electrical mutual coupling. **Super-nested arrays ($N_1\ge 4,\ N_2\ge 2$)** preserve the **exact same hole-free span $[-L_u,+L_u]$** while redistributing dense elements into alternating odd/even positions. For $M=10$ ($N_1=N_2=5$), a standard nested array $\{1,2,3,4,5,6,12,18,24,30\}$ has **5** unit-spaced pairs, whereas the second-order super-nested array $\{1,3,5,8,10,12,18,24,29,30\}$ keeps $L_u=29$ hole-free while slashing unit-spaced pairs to just **1** (`(29,30)`), dramatically suppressing mutual coupling!

![Figure 10 Sparse arrays and difference coarrays](../figures_en/fig10_sparse_array.png)

**Toy Calculation (6-Mic Nested Array $N_1=3,N_2=3$ Resolving More Sources Than Mics)**: Setting $N_1=3,N_2=3$ ($M=6$) in Eq. (3-17) gives $\mathbb S_{\mathrm{NA}}=\{1,2,3,4,8,12\}$ (shifted by 1, $\{0,1,2,3,7,11\}$ in Figure 10):

1. **Coarray enumeration**: Pairwise differences hit `12-1=11`, `12-2=10`, `12-3=9`, `12-4=8`, `8-1=7`, `8-2=6`, `8-3=5`, `8-4=4`, `4-1=3`, `4-2=2`, `4-3=1`, filling **$[-11,+11]$ with $2L_u+1=23$ contiguous hole-free virtual lags** ($L_u=3\times 4-1=11$).
2. **Exceeding the $M-1$ source barrier**: Those 23 lags build an $L_s=12$-element virtual ULA capable of resolving up to **$K_{\max}=11$ uncorrelated sources from only 6 physical mics** (e.g., 8 sources cleanly separated at $T=2000$ snapshots and $\mathrm{SNR}=10\ \mathrm{dB}$)—nearly doubling a 6-mic ULA's 5-source limit.
3. **Coprime and DSB contrast**: Figure 10's 6-mic coprime array $\{0,3,4,6,8,9\}$ spans 17 lags with holes at $\pm 7$, leaving 7 virtual mics ([E03-01](#e03-01), [E03-11](#e03-11)). Remember that for conventional equal-weight DSB at fixed $0.11\ \mathrm{m}$ span, both 6-mic ULA and nested arrays share $\approx 33.87^\circ$ HPBW and $7.78\ \mathrm{dB}$ WNG, while nested gaps raise peak sidelobes from $-12.43\ \mathrm{dB}$ to $-5.60\ \mathrm{dB}$.

![Figure 265: Rigid vs. open sphere radial modal amplitude and Nested/Coprime/Super-Nested coarray weights](../figures_en/fig265_rigid_sphere_bn_and_supernested.png)

Figure 265 is independently redrawn after Rafaely (2005), Pal & Vaidyanathan (2010), and Liu & Vaidyanathan (2016). Panel `(a)` contrasts §3.2.3's null-free rigid-sphere modal gain against open-sphere $j_0(\pi)=0$ nulls, while `(b)` compares 6-mic sparse layouts and coarray weights $w(\ell)$, showing how Super-Nested preserves hole-free $L_u=11$ while cutting adjacent pairs $w(1)$ from `3` to `1`.

<a name="sec-3-3-2"></a>

#### 3.3.2 Difference-Coarray Vectorization, Toeplitz Assembly, and Spatial Smoothing (SS-MUSIC)

For $K$ uncorrelated far-field sources (powers $P_k$) plus white noise $\sigma_v^2\mathbf I_M$, physical covariance entries and redundancy-averaged lags (0-based ticks $p_i$) read:

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa(\vec r_{i+1}-\vec r_{j+1})^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{w(\ell)}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}
\qquad(\ell=-L_u,\dots,+L_u).
\end{aligned}\tag{3-18}$$

Vectorizing $\mathbf R_{xx}$ yields the Khatri–Rao virtual snapshot equation. Because single vector $\vec z_u=[\hat r[-L_u],\dots,\hat r[+L_u]]^\top$ acts like a **single snapshot** ($\vec z_u\vec z_u^H$ has rank $1$), we assemble $L_s\times L_s$ ($L_s=L_u+1$) Hermitian Toeplitz matrix $[\mathbf T_u]_{\alpha,\beta}=\hat r[\alpha-\beta]$ and apply coarray spatial smoothing to restore full rank and guaranteed positive semidefiniteness:

$$\begin{aligned}
\vec z&=\operatorname{vec}(\mathbf R_{xx})
=(\mathbf A^*\diamond\mathbf A)\vec p+\sigma_v^2\operatorname{vec}(\mathbf I_M),\\
\mathbf R_{\mathrm{ss}}&=\frac{1}{L_s}\mathbf T_u\mathbf T_u^H
=\frac{1}{L_s}\bigl(\mathbf A_1\mathbf P\mathbf A_1^H+\sigma_v^2\mathbf I_{L_s}\bigr)^2.
\end{aligned}\tag{3-19}$$

**Algorithm 3.4 Diagram (Sparse Coarray `vec → Toeplitz → SS-MUSIC` Tensor Flow)**:

```text
+--------------------+     +--------------------+     +--------------------+
| M-mic snapshots X  | --> | Sample cov R_hat   | --> | Vectorize vec(R)   |
| shape: (M, T)      |     | shape: (M, M)      |     | shape: (M^2, 1)    |
+--------------------+     +--------------------+     +--------------------+
                                                                 |
                                                                 v
+--------------------+     +--------------------+     +--------------------+
| MUSIC noise space  | <-- | Spatial smoothing  | <-- | Lag-average z_u    |
| E_n: L_s x (L_s-K) |     | R_ss = T_u T_u^H/Ls|     | Build Toeplitz T_u |
| Resolves K > M src |     | Strictly PSD       |     | shape: (L_u+1)^2   |
+--------------------+     +--------------------+     +--------------------+
```

**Algorithm 3.4 Executable Pseudocode (Sparse Array Construction & SS-MUSIC)**:

```python
def build_sparse_positions(kind, M=6, Mc=2, Nc=3):
    """Return integer sensor ticks pos (M,) in half-wavelength units."""
    if kind == "nested":
        N1, N2 = M // 2, M - M // 2
        return np.concatenate([np.arange(1, N1 + 1), np.arange(1, N2 + 1) * (N1 + 1)])
    if kind == "super_nested":
        N1, N2 = M // 2, M - M // 2
        assert N1 >= 4 and N2 >= 2, "2nd-order super-nested requires N1 >= 4, N2 >= 2"
        p1 = list(range(1, N1 + 1, 2)) if N1 % 2 else [1] + list(range(2, N1 + 1, 2))
        p2 = list(range(N1 + 3 if N1 % 2 else N1 + 4, 2 * (N1 + 1), 2))
        z1 = [m * (N1 + 1) for m in range(2, N2 + 1)]
        return np.array(sorted(p1 + p2 + z1 + [N2 * (N1 + 1) - 1]), dtype=int)
    if kind == "extended_coprime":
        return np.unique(np.concatenate([np.arange(2 * Mc) * Nc, np.arange(Nc) * Mc]))
    raise ValueError(kind)

def coarray_ss_music(X, pos_int, d0, f_hz, K_src, c=343.0):
    """X: (M, T) complex snapshots -> (thetas, music_spec, L_u)."""
    M, T = X.shape
    R_hat = 0.5 * ((X @ X.conj().T) / T + ((X @ X.conj().T) / T).conj().T)
    lags = {}
    for i in range(M):
        for j in range(M):
            lags.setdefault(int(pos_int[i] - pos_int[j]), []).append(R_hat[i, j])
    L_u = 0
    while (L_u + 1) in lags and -(L_u + 1) in lags:
        L_u += 1
    assert K_src < L_u + 1, f"K_src={K_src} exceeds virtual DOF limit {L_u}"
    z_u = {l: np.mean(lags[l]) for l in range(-L_u, L_u + 1)}
    for l in range(1, L_u + 1):
        avg = 0.5 * (z_u[l] + np.conj(z_u[-l]))
        z_u[l], z_u[-l] = avg, np.conj(avg)
    z_u[0] = float(np.real(z_u[0]))

    L_s = L_u + 1
    T_u = np.array([[z_u[a - b] for b in range(L_s)] for a in range(L_s)], dtype=np.complex128)
    R_ss = 0.5 * ((T_u @ T_u.conj().T) / L_s + ((T_u @ T_u.conj().T) / L_s).conj().T)
    _, evecs = np.linalg.eigh(R_ss)
    E_n = evecs[:, : L_s - K_src]
    thetas = np.linspace(-90.0, 90.0, 1801)
    v_pos = np.arange(L_s) * d0
    A_v = np.exp(+1j * 2.0 * np.pi * f_hz * np.outer(v_pos, np.sin(np.deg2rad(thetas))) / c)
    denom = np.real(np.sum(np.conj(A_v) * (E_n @ (E_n.conj().T @ A_v)), axis=0))
    return thetas, 1.0 / np.maximum(denom, 1e-15), L_u
```

**Failure boundaries**: (1) **Coherent sources collapse virtual DOFs**—strong early room reflections correlate with direct speech and break Toeplitz structure; (2) **slower finite-snapshot convergence** demands hundreds to thousands of snapshots; (3) **mutual coupling** distorts dense nested subarrays unless super-nested or coprime layouts are used.

> **Direct Link to Full Derivations**: Closed-form nested/coprime DOF proofs, the 3-to-4-mic hand calculation, and single-snapshot non-PSD counterexamples live in **[Advanced Deep Dive: Sparse Arrays and Nested/Coprime Difference Coarrays](../deep-dives_en/doa-bf-advanced.md#sec-1-1)**, paired with [E03-07](#e03-07) and [Vol. 3 Solutions](../solutions_en/exercises/ch03.md#e03-07).

<a name="sec-3-3-3"></a>

#### 3.3.3 Practical Hurdles and Wideband Harmonic Nested Subarrays

Speech products more commonly use **wideband harmonic nested subarrays**—a distinct design sharing the word "nested." Overlapping symmetric uniform subarrays with doubling spacings let tight spacings serve high bands and wide spacings serve low bands. Placing **9 physical mics** at $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$ builds three 5-mic subarrays at $d=2,4,8\ \mathrm{cm}$, cleanly spanning $4\text{--}8$, $2\text{--}4$, and $1\text{--}2\ \mathrm{kHz}$.

<a name="sec-3-4"></a>

### 3.4 Algorithm 3.5: Hardware Mismatch Modeling, Factory QC Loop, and Anchor-Free Self-Calibration

Real factory MEMS capsules carry $\pm 1\ \mathrm{dB}$ sensitivity scatter, $\pm 5^\circ$ phase spread, sub-millimeter housing tolerances, varying port glue thickness, and occasional $180^\circ$ inverted wiring (Clinic G03). Figure 140 shows how three hardware mismatches directly degrade baseline DSB beampatterns (click [open full resolution](../figures_en/fig140_array_hardware_mismatch.png)):

![Figure 140 Three major hardware mismatches degrading steering vectors and baseline DSB beampatterns](../figures_en/fig140_array_hardware_mismatch.png)

Check all three DSB distortions in Figure 140:

- **Panel `(a)` Gain/phase mismatch ($\pm 2\ \mathrm{dB},\pm 20^\circ$)**: Imperfect cancellation fills deep natural nulls up to **`-26 dB`** and lifts sidelobes.
- **Panel `(b)` Position tolerance ($\pm 4\ \mathrm{mm}\ @\ 4\ \mathrm{kHz}$)**: Short wavelengths turn millimeter offsets into scattered phases, raising sidelobes across the band.
- **Panel `(c)` Inter-channel clock skew ($45\ \mu\mathrm{s}/\text{mic}\ @\ 3\ \mathrm{kHz}$)**: A linear delay ramp mimics a false steering slope, pushing the DSB mainlobe **`+23°`** off target and dropping $0^\circ$ gain by **`-12.9 dB`**.

<a name="sec-3-4-1"></a>

#### 3.4.1 Gain–Phase Mismatch Impact and Alternating Minimization / Weiss-Friedlander Calibration

**Physical intuition & quantitative production-tolerance check**: Even tight production tolerances of **$\pm 1\ \mathrm{dB},\ \pm 5^\circ$** severely hurt deep nulls and superdirective WNG. For dual-mic cancellation, $+1\ \mathrm{dB}$ gain error ($g=10^{1/20}\approx 1.122$) alone fills the null to $|1-1.122|=0.122$ (**`-18.27 dB`**); $+5^\circ$ phase error alone fills it to $2\sin 2.5^\circ=0.0872$ (**`-21.19 dB`**); both together leave $|1-1.122e^{\mathrm{j}5^\circ}|=0.153$ (**`-16.30 dB`**). On a $d=1.5\ \mathrm{cm}$ first-order cardioid at $1\ \mathrm{kHz}$ (whose frontal gain is already `-6.01 dB`), the normalized null shrinks to just **`-10.29 dB`**! Under MVDR, mismatch variance $\sigma_e^2\approx(\Delta g)^2+(\Delta\phi)^2$ causes target self-cancellation unless diagonal loading enforces a WNG floor (run `micro_toys/toy15_diff_mvdr_wng.py`).

At a fixed frequency, record $q=1,\dots,Q$ single-source scenes ($T$ frames each, 1-based physical mics $m=1,\dots,M$). With complex gains $g_m(f)=[1+\Delta g_m(f)]e^{\mathrm{j}\Delta\phi_m(f)}$ and $\mathbf\Gamma=\operatorname{diag}(\vec g)$, the narrowband mismatch model and least-squares cost read:

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{q\ell}&=\mathbf\Gamma\,\vec a(\theta_q)\,s_{q\ell}+\vec n_{q\ell},\\
\mathcal J(\vec g,\boldsymbol\theta,\mathbf S)&=\sum_{q,\ell,m}\bigl|x_{q\ell m}-g_m a_m(\theta_q)s_{q\ell}\bigr|^2.
\end{aligned}\tag{3-20}$$

**Known-direction calibration vs. ULA phase-ramp ambiguity**: Under known source directions and clean predictors $z_i$ ($i=1,\dots,Q$), closed-form complex least squares yields the optimal gain (conjugating $z_i^*$; hand check [E03-10](#e03-10), noisy-reference bias [E03-13](#e03-13)):

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}\sum_{i=1}^{Q}|y_i-g z_i|^2
=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-21}$$

For unknown directions on a ULA, fixing $g_1=1$ still leaves a **linear phase-ramp ambiguity**: multiplying $g'_m=g_m e^{-\mathrm{j}\kappa i d\delta}$ ($i=m-1$) while shifting $\sin\theta'_q=\sin\theta_q+\delta$ leaves $g'_m a_m(\theta'_q)\equiv g_m a_m(\theta_q)$ identical. Our [self-calibration demo](../codes/chapters/ch03/examples/self_calibration_demo.py) verifies that a $+5^\circ$ anchor bias yields near-zero residual while rotating all bearings—tiny residuals prove self-consistency, not anchor truth. Blind ULA calibration therefore requires at least **1 known anchor angle** (or a non-collinear 2D ring).

**Alternating Minimization (AM) and Weiss-Friedlander Eigenstructure Calibration**:

1. **Deterministic AM**: Fix $(\vec g,\boldsymbol\theta)$ to solve $\hat{\mathbf S}=(\mathbf\Gamma\mathbf A)^+\mathbf X$; fix $(\boldsymbol\theta,\mathbf S)$ to update each $\hat g_m$ via Eq. (3-21) and normalize $\hat g_m\leftarrow \hat g_m/\hat g_1$; fix $\hat{\mathbf\Gamma}$ to update DOAs $\boldsymbol\theta$.
2. **Weiss-Friedlander (1989) eigenstructure closed form**: Avoid estimating waveforms $\mathbf S$ by minimizing noise-subspace projection $\sum_{q=1}^K\vec a^H(\theta_q)\mathbf\Gamma^H\mathbf E_n\mathbf E_n^H\mathbf\Gamma\vec a(\theta_q)$. Using $\mathbf\Gamma\vec a(\theta_q)=\mathbf D_q\vec g$ ($\mathbf D_q=\operatorname{diag}(\vec a(\theta_q))$) gives a closed-form quadratic update:

$$\begin{aligned}
\mathbf Q(\boldsymbol\theta)&=\sum_{q=1}^{K}\mathbf D_q^H\mathbf E_n\mathbf E_n^H\mathbf D_q
=\sum_{q=1}^{K}\bigl(\vec a^*(\theta_q)\vec a^\top(\theta_q)\bigr)\odot\bigl(\mathbf E_n\mathbf E_n^H\bigr),\\
\hat{\vec g}&=\frac{\mathbf Q(\boldsymbol\theta)^{-1}\vec e_1}{\vec e_1^H\mathbf Q(\boldsymbol\theta)^{-1}\vec e_1}
\qquad(\text{subject to }\vec e_1^H\vec g = g_1 = 1).
\end{aligned}\tag{3-22}$$

**Alternating Minimization / Weiss-Friedlander Flow Diagram**:

```text
+-----------------------+     +-------------------------------------------+
| Sample cov R_hat (M,M)| --> | EVD -> noise subspace E_n: (M, M-K)       |
| Init g^(0) = 1_M      |     | P_n = E_n E_n^H                           |
+-----------------------+     +-------------------------------------------+
                                                    |
            +---------------------------------------+
            v
+-------------------------------------------+
| Step A: Fix g^(k), search K MUSIC peaks   |
|         using diag(g)*a(θ) (lock 1 anchor)|
+-------------------------------------------+
            |
            v
+-------------------------------------------+
| Step B: Build Q = Σ (a* a^T) ⊙ P_n        |
|         Solve g^(k+1) = Q^-1 e1/(e1^H ..) |
+-------------------------------------------+
            |
            v
   ||g^(k+1) - g^(k)|| < tol ?  --[No]--> Back to Step A
            | [Yes]
            v
+-------------------------------------------+
| Output calibrated gain g_hat & DOAs θ_hat |
+-------------------------------------------+
```

**Executable Pseudocode (Joint Gain–Phase & DOA Calibration)**:

```python
def alternating_wf_calibrate(R_hat, K, steer_fn, theta_grid,
                             anchor_theta=None, max_iter=30, tol=1e-5, reg=1e-6):
    """Weiss-Friedlander alternating minimization for gain-phase and DOA."""
    M = R_hat.shape[0]
    _, evecs = np.linalg.eigh(0.5 * (R_hat + R_hat.conj().T))
    E_n = evecs[:, : M - K]
    P_n = E_n @ E_n.conj().T
    g = np.ones(M, dtype=np.complex128)
    e1 = np.zeros(M, dtype=np.complex128); e1[0] = 1.0

    for _ in range(max_iter):
        # Step A: Fix g and search K MUSIC peaks
        A_grid = np.column_stack([g * steer_fn(th) for th in theta_grid])
        denom = np.real(np.sum(np.conj(A_grid) * (P_n @ A_grid), axis=0))
        thetas = find_top_k_peaks(theta_grid, 1.0 / np.maximum(denom, 1e-15), K)
        if anchor_theta is not None:                  # lock ULA linear phase ramp
            thetas[int(np.argmin(np.abs(thetas - anchor_theta)))] = anchor_theta

        # Step B: Build Q and update g in closed form
        Q = np.zeros((M, M), dtype=np.complex128)
        for th in thetas:
            a_q = steer_fn(th)
            Q += np.outer(np.conj(a_q), a_q) * P_n
        Q = 0.5 * (Q + Q.conj().T) + reg * np.eye(M)
        q_inv_e1 = np.linalg.solve(Q, e1)
        g_new = q_inv_e1 / (q_inv_e1[0] + 1e-12)
        g_new = np.clip(np.abs(g_new), 0.5, 2.0) * np.exp(1j * np.angle(g_new))
        g_new /= g_new[0]
        if np.linalg.norm(g_new - g) < tol:
            g = g_new
            break
        g = g_new
    return g, thetas
```

**Numerical check & failure boundaries**: On a 6-mic UCA with $\pm 3\ \mathrm{dB}$ gain and $\pm 25^\circ$ phase scatter, uncalibrated MUSIC errs by $12^\circ$; after 10 iterations of Eq. (3-22) with 3 separated sources, gain error drops under $0.1\ \mathrm{dB}$, phase error under $1^\circ$, and DOA error under $0.5^\circ$. Failure boundaries: (1) unanchored ULAs converge to an arbitrary rotated equivalent solution; (2) too few independent sources ($K<2\text{--}3$) leave $\mathbf Q$ underdetermined. For slow dust clogging in the field, diffuse auto-power ratios $\hat\gamma_m(f)=\sqrt{\bar\Phi_{mm}(f)/\bar\Phi_{11}(f)}$ track magnitude under low-coherence and ambient-level gating.

<a name="sec-3-4-2"></a>

#### 3.4.2 Mutual Coupling Compensation and Acoustic Cavity Mismatches

When compact PCB routing or tight sensor spacing introduces angle-independent coupling matrix $\mathbf C(f)$, exact inversion $\mathbf C^{-1}$ scales **post-coupling** ADC readout noise $\vec n_{\mathrm{post}}$ by $\mathbf C^{-1}$:

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x&=\vec s+\vec n_{\mathrm{pre}}+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-23}$$

Strong coupling shrinks the smallest singular value of $\mathbf C$, amplifying readout noise. Tikhonov regularization ($\varepsilon>0$ or $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$) bounds singular-value gain to $\sigma/(\sigma^2+\varepsilon)$ ([E03-09](#e03-09), [Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3), [Card M-03](../deep-dives_en/math-toolbox.md#card-m03)):

$$\begin{aligned}
\mathcal J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,\mathcal J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}&=\mathbf C^H\vec x.
\end{aligned}\tag{3-24}$$

On ULAs, coupling decays with distance into a banded symmetric Toeplitz matrix $\mathbf C_{\mathrm{mc}}(\vec c)=\operatorname{Toeplitz}([1,c_1,\dots,c_{B-1},0,\dots,0])$ (Friedlander & Weiss 1991), rewriting $\mathbf C_{\mathrm{mc}}(\vec c)\vec a(\theta)=\mathbf T(\vec a(\theta))\vec c$ and slashing unknown parameters from $M^2$ to $B-1$. Mechanical housings add two acoustic mismatches: **tabletop comb filtering** ($h\to 0$ flush adds $+6\ \mathrm{dB}$ without notches; height $h=2\ \mathrm{cm}$ cuts odd quarter-wave notches starting at $4.29\ \mathrm{kHz}$) and **MEMS port Helmholtz resonance** (area $A_{\mathrm{port}}$, effective length $L_{\mathrm{eff}}=L_{\mathrm{hole}}+1.7r_{\mathrm{hole}}$, front cavity $V_{\mathrm{cav}}$):

$$\begin{aligned}
\mathbf C_{\mathrm{mc}}(\vec c)\,\vec a(\theta)&=\mathbf T\bigl(\vec a(\theta)\bigr)\,\vec c,\\
f_H&=\frac{c}{2\pi}\sqrt{\frac{A_{\mathrm{port}}}{V_{\mathrm{cav}}\,L_{\mathrm{eff}}}}.
\end{aligned}\tag{3-25}$$

A $1.0\ \mathrm{mm}$-diameter, $2.5\ \mathrm{mm}$-long duct into $V_{\mathrm{cav}}=12\ \mathrm{mm}^3$ resonates at $f_H\approx 7.63\ \mathrm{kHz}$ inside the speech band; widening the port to $1.5\ \mathrm{mm}$, shortening length to $1.5\ \mathrm{mm}$, and shrinking cavity volume to $3\ \mathrm{mm}^3$ pushes $f_H$ safely to $25.15\ \mathrm{kHz}$ ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)).

<a name="sec-3-4-3"></a>

#### 3.4.3 Anchored Surveying and Diffuse-Field $\operatorname{sinc}$ + Classical MDS Anchor-Free Self-Calibration

Coordinate offsets scale linearly with frequency into steering phase error. With relative baseline error $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_1$:

$$\begin{aligned}
\Delta\phi_m&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-26}$$

A $2\ \mathrm{mm}$ axial offset shifts phase by $2.1^\circ$ at $1\ \mathrm{kHz}$ endfire and $16.8^\circ$ at $8\ \mathrm{kHz}$ (residual $\approx -11\ \mathrm{dB}$). **Anchored surveying** plays known directions $\vec u_q$ to solve $\mathbf D\,\vec p_{\mathrm{cal}}=c\vec\tau$ ($\mathbf D=[-\mathbf U,\,\vec 1_Q]$, $\vec p_{\mathrm{cal}}=(\vec b^\top,c\delta_t)^\top$), requiring at least two distinct elevations so height $b_z$ separates from hardware delay $\delta_t$ ([E03-16](#e03-16)).

**Anchor-Free Self-Calibration (Diffuse-Field $\operatorname{sinc}$ + Classical MDS)**: Without calibration speakers or a ruler, recording stationary diffuse ambient noise recovers relative 2D/3D sensor coordinates automatically (McCowan 2008; Taghizadeh et al. 2015; Plinge et al. 2016):

1. **Step 1 (Diffuse-field $\operatorname{sinc}$ pairwise ranging)**: In an isotropic 3D diffuse noise field, the real part of spatial coherence between sensors separated by $d_{ij}$ follows $\operatorname{sinc}(2fd_{ij}/c)$. Nonlinear least-squares fitting over active SNR band $\mathcal F$ estimates every pairwise distance $\hat d_{ij}$ and builds squared-distance matrix $D_{ij}^{(2)}=\hat d_{ij}^2$:

$$\begin{aligned}
\operatorname{Re}\bigl\{\hat\Gamma_{ij}(f)\bigr\}&\approx\operatorname{sinc}\!\left(\frac{2fd_{ij}}{c}\right)
=\frac{\sin(2\pi fd_{ij}/c)}{2\pi fd_{ij}/c},\\
\hat d_{ij}&=\underset{d\in[d_{\min},d_{\max}]}{\arg\min}\sum_{f\in\mathcal F}w(f)
\left[\operatorname{Re}\bigl\{\hat\Gamma_{ij}(f)\bigr\}-\operatorname{sinc}\!\left(\frac{2fd}{c}\right)\right]^2.
\end{aligned}\tag{3-27}$$

2. **Step 2 (Classical MDS double centering + eigendecomposition)**: Let centered coordinates be $\mathbf X=[\vec r_1,\dots,\vec r_M]^\top\in\mathbb R^{M\times D_{\mathrm{dim}}}$ ($\mathbf X^\top\vec 1=\vec 0$). Expanding $D_{ij}^{(2)}=\|\vec r_i\|_2^2+\|\vec r_j\|_2^2-2\vec r_i^\top\vec r_j$ gives $\mathbf D^{(2)}=\vec g\vec 1^\top+\vec 1\vec g^\top-2\mathbf X\mathbf X^\top$ ($\vec g_i=\|\vec r_i\|_2^2$). Sandwiching with centering matrix $\mathbf J=\mathbf I_M-\frac{1}{M}\vec 1\vec 1^\top$ ($\mathbf J\vec 1=\vec 0$) eliminates $\vec g$ cleanly to reveal Gram matrix $\mathbf B=\mathbf X\mathbf X^\top$, whose top $D_{\mathrm{dim}}$ positive eigenpairs recover the geometry:

$$\begin{aligned}
\mathbf J&=\mathbf I_M-\frac{1}{M}\vec 1\vec 1^\top,\\
\mathbf B&=-\frac{1}{2}\mathbf J\,\mathbf D^{(2)}\,\mathbf J=\mathbf X\mathbf X^\top,\\
\hat{\mathbf X}&=\mathbf V_D\,\mathbf\Lambda_D^{1/2}
\qquad\bigl(\mathbf\Lambda_D=\operatorname{diag}(\lambda_1,\dots,\lambda_{D_{\mathrm{dim}}})\bigr).
\end{aligned}\tag{3-28}$$

**Anchor-Free Self-Calibration Diagram (Diffuse $\operatorname{sinc}$ + Classical MDS)**:

```text
+-----------------------+     +-------------------------------------------+
| Diffuse noise capture | --> | Welch CPSD -> real coherence Re{Γ_ij(f)}  |
| shape: (M, T_wav)     |     | shape: (F_sel, M, M), active band F_sel   |
+-----------------------+     +-------------------------------------------+
                                                    |
                                                    v
+-----------------------+     +-------------------------------------------+
| Coordinates X (M, D)  | <-- | Classical MDS double centering + EVD      |
| Optional Procrustes   |     | B = -0.5 * J * D^(2) * J -> V_D Λ_D^{1/2} |
+-----------------------+     +-------------------------------------------+
                                                    ^
                                                    | D_hat: (M, M)
                              +-------------------------------------------+
                              | Per-pair coarse-to-fine fit of sinc(...)  |
                              | Estimates Euclidean distance matrix D_hat |
                              +-------------------------------------------+
```

![Figure 225: Diffuse-field sinc coherence and Classical MDS anchor-free self-calibration flow](../figures_en/fig225_diffuse_mds_self_calibration_flow.png)

Figure 225 illustrates the six-step anchor-free geometry calibration loop. Diffuse-noise Welch cross-spectra across `200–4000 Hz` are fitted against $\operatorname{sinc}(2fd/c)$ to recover pairwise distances $\hat{\mathbf D}$, followed by double centering and eigendecomposition to return centered 2D/3D relative coordinates.

**Executable Pseudocode (Diffuse-Field $\operatorname{sinc}$ Ranging & Classical MDS)**:

```python
def blind_geometry_calibration_mds(X_stft, fs, n_fft, dim=2, d_max=0.5,
                                   f_range=(200.0, 4000.0), c=343.0):
    """X_stft: complex128 (F, M, T) diffuse noise STFT -> X_mds (M, dim)."""
    F, M, T = X_stft.shape
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / fs)
    mask_f = (freqs >= f_range[0]) & (freqs <= f_range[1])
    f_sel = freqs[mask_f]

    # 1. Real spatial coherence Re{Gamma_ij(f)}
    S_xx = np.einsum("fmt,fnt->fmn", X_stft[mask_f], np.conj(X_stft[mask_f])) / T
    psd = np.maximum(np.real(np.diagonal(S_xx, axis1=1, axis2=2)), 1e-12)
    gamma_re = np.clip(np.real(S_xx) / np.sqrt(psd[:, :, None] * psd[:, None, :]), -1.0, 1.0)

    # 2. Coarse-to-fine sinc(2 f d / c) fit for pairwise distances
    d_grid = np.linspace(0.005, d_max, 500)
    sinc_dict = np.sinc(2.0 * np.outer(f_sel, d_grid) / c)
    D_hat = np.zeros((M, M), dtype=np.float64)
    for i in range(M):
        for j in range(i + 1, M):
            g_ij = gamma_re[:, i, j]
            d0 = d_grid[int(np.argmin(np.sum((g_ij[:, None] - sinc_dict) ** 2, axis=0)))]
            d_fine = np.linspace(max(0.002, d0 - 0.005), d0 + 0.005, 101)
            err_f = np.sum((g_ij[:, None] - np.sinc(2.0 * np.outer(f_sel, d_fine) / c)) ** 2, axis=0)
            D_hat[i, j] = D_hat[j, i] = d_fine[int(np.argmin(err_f))]

    # 3. Classical MDS double centering and truncated eigendecomposition
    J = np.eye(M) - np.ones((M, M)) / float(M)
    B = -0.5 * (J @ (D_hat ** 2) @ J)
    B = 0.5 * (B + B.T)
    evals, evecs = np.linalg.eigh(B)
    order = np.argsort(evals)[::-1]
    lam = np.maximum(evals[order[:dim]], 0.0)         # clip noise-induced negative eigs
    X_mds = evecs[:, order[:dim]] * np.sqrt(lam)[None, :]
    return X_mds, D_hat
```

**Toy Calculation (3-Mic Right Triangle Exact MDS Recovery)**: Place 3 mics at $(0,0)$, $(4,0)$, and $(0,4)\ \mathrm{cm}$ with pairwise distances $4,4,4\sqrt{2}\ \mathrm{cm}$. Squared distances and double-centered Gram matrix (in $\mathrm{cm}^2$) are:

$$\mathbf D^{(2)}=\begin{bmatrix}0&16&16\\16&0&32\\16&32&0\end{bmatrix},\qquad
\mathbf B=-\frac{1}{2}\mathbf J\mathbf D^{(2)}\mathbf J
=\frac{16}{9}\begin{bmatrix}2&-1&-1\\-1&5&-4\\-1&-4&5\end{bmatrix}.$$

The eigenvalues of $\mathbf B$ are exact: $\lambda_1=16$, $\lambda_2=16/3\approx 5.3333$, and $\lambda_3=0$ (from $\mathbf B\vec 1=\vec 0$). Reconstructing $\hat{\mathbf X}=\mathbf V_2\mathbf\Lambda_2^{1/2}$ recovers exact pairwise distances $4.000$, $4.000$, and $5.657\ \mathrm{cm}$. On $10\ \mathrm{s}$ of real meeting-room noise, 8-mic blind MDS achieves $3\text{--}6\ \mathrm{mm}$ RMSE.

**Failure boundaries & asynchronous multi-array extensions**: (1) Directional point-source noise replaces $\operatorname{sinc}$ with $\cos(2\pi f\tau_{ij})$, biasing distance estimates; (2) for spacings $>1\ \mathrm{m}$, high-band diffuse coherence collapses into noise; (3) pure distance MDS retains global rigid translation, rotation, and reflection ambiguity (plus global scale from far-field angles alone; [Zhayida et al., 2016](https://arxiv.org/abs/1610.02392)). Recent asynchronous multi-array methods jointly estimate node poses and crystal rate drift while characterizing Jacobian rank identifiability ([Wang et al., 2024](https://arxiv.org/abs/2405.19813); [Zhang et al., 2025](https://arxiv.org/abs/2502.06195)).

<a name="sec-3-4-4"></a>

#### 3.4.4 Mismatch Sensitivity Table and Three-Gate Factory QC SOP (Closing the Opening G03 Loop)

The table below summarizes five typical hardware mismatches, primary damage, and countermeasures:

| Mismatch Type | Example Scale | First Impacted Metric | Quantitative Consequence | Engineering Countermeasure |
|---|---|---|---|---|
| **Gain mismatch** | $1\%$ ($\approx 0.1\ \mathrm{dB}$) | Differential null | $-40\ \mathrm{dB}$ vs. single mic; $\approx -31\ \mathrm{dB}$ normalized to mainlobe | Controlled-field relative gain calibration |
| **Phase mismatch** | $2^\circ$ (high band) | High-band nulls & peaks | Equals $0.24\ \mathrm{mm}$ at $8\ \mathrm{kHz}$; raises sidelobes | Per-bin complex response calibration |
| **Position error** | $2\ \mathrm{mm}$ projected | High-band steering vector | $2.1^\circ$ at $1\ \mathrm{kHz}$ ($-29\ \mathrm{dB}$); $16.8^\circ$ at $8\ \mathrm{kHz}$ ($-11\ \mathrm{dB}$) | Anchored or anchor-free 3D surveying |
| **Coupling & baffle** | Housing & $f$-dependent | Nulls & mainlobe shape | Departs from free-field plane-wave manifold | Measured manifold or regularized inverse |
| **Clock drift** | $50\ \mathrm{ppm}$ relative | Systematic TDOA bias | Slips $0.18\ \mathrm{s}$ in $1\ \mathrm{h}$, swamping microsecond TDOAs | Shared hardware clock or online sync |

**Closing the Opening G03 Loop with a Three-Gate Factory QC SOP**: Our opening G03 real capture showed one inverted mic collapsing direct speech by `-8.41 dB`. A second notorious factory blind spot is **low-frequency gasket micro-leaks**: a micron gap shifts a MEMS high-pass corner from $25\ \mathrm{Hz}$ to $80\ \mathrm{Hz}$, changing $1\ \mathrm{kHz}$ QC sensitivity by just **$-0.025\ \mathrm{dB}$** while injecting **$24.6^\circ$** parasitic phase lead at $100\ \mathrm{Hz}$—$11.7\times$ the physical phase of a $2\ \mathrm{cm}$ baseline—flipping a cardioid backward ([E03-18](#e03-18)).

Production fixtures therefore play a broadband ESS sweep or $100\ \mathrm{Hz}+1\ \mathrm{kHz}$ dual tone from an equidistant on-axis speaker and evaluate three automated gates in one pass:

$$\begin{aligned}
\rho_{m1}&=\frac{\sum_n x_m[n]x_1[n]}{\sqrt{\sum x_m^2\sum x_1^2}},
\qquad \phi_{\mathrm{LF},m1}=\arg\!\left(\sum_{f\in[100,500]}X_m(f)X_1^*(f)\right),\\
\Delta L_f&=20\log_{10}\!\left|\frac{X_m(f)}{X_1(f)}\right|,
\qquad \Delta\phi_{100}=\arg\!\left(\frac{X_m(100)}{X_1(100)}\right).
\end{aligned}\tag{3-29}$$

**Three-Gate Factory QC SOP Diagram**:

```text
+---------------------------+     +----------------------------------------+
| Equidistant on-axis test  | --> | Gate 1: Polarity flip catch (G03 loop) |
| ESS sweep or 100Hz+1kHz   |     | ρ_m1 < -0.75 & |φ_LF ± 180°| < 25°     |
+---------------------------+     +----------------------------------------+
                                                      | Pass
                                                      v
+---------------------------+     +----------------------------------------+
| Gate 3: Per-bin cal LUT   | <-- | Gate 2: 1kHz gain & 100Hz leak screen  |
| Store H_cal[m,f] in OTP   |     | |ΔL_1k|>1.5 dB or |ΔL_100-ΔL_1k|>1.5dB |
| Minor phase -> biquad IIR |     | or |Δφ_100| > 8° -> reject for rework  |
+---------------------------+     +----------------------------------------+
```

![Figure 226: Three-gate factory hardware self-test and acoustic sealing QC flow](../figures_en/fig226_factory_three_gate_selftest_flow.png)

Figure 226 maps the sequential pass/reject branches of the three-gate production QC flow. Units must clear polarity inversion, $1\ \mathrm{kHz}$ sensitivity matching, and $100\ \mathrm{Hz}$ gasket micro-leak screening before their per-bin calibration table $H_{\mathrm{cal}}$ is written to OTP.

**Executable Pseudocode (Automated Polarity / Gain / 100 Hz Leak QC)**:

```python
def factory_array_qc(x_rec, fs=16000, ref_idx=0, n_fft=4096):
    """x_rec: float64 (M, T) equidistant on-axis capture -> per-mic QC report."""
    M, T = x_rec.shape
    N = max(n_fft, T)
    win = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(T) / T))
    X = np.fft.rfft((x_rec - np.mean(x_rec, axis=-1, keepdims=True)) * win[None, :], n=N, axis=-1)
    freqs = np.fft.rfftfreq(N, d=1.0 / fs)
    idx_100 = int(np.argmin(np.abs(freqs - 100.0)))
    idx_1k = int(np.argmin(np.abs(freqs - 1000.0)))
    lf_band = (freqs >= 100.0) & (freqs <= 500.0)

    x_ref = x_rec[ref_idx] - np.mean(x_rec[ref_idx])
    X_ref = X[ref_idx]
    reports = []
    for m in range(M):
        xm = x_rec[m] - np.mean(x_rec[m])
        # Gate 1: Signed normalized cross-correlation (±2-sample tolerance) + LF phase
        cc = [np.dot(xm, np.roll(x_ref, s)) / (np.linalg.norm(xm) * np.linalg.norm(x_ref) + 1e-12)
              for s in range(-2, 3)]
        peak_val = float(cc[int(np.argmax(np.abs(cc)))])
        phi_lf_deg = float(np.rad2deg(np.angle(np.sum(X[m, lf_band] * np.conj(X_ref[lf_band])))))

        # Gate 2: Relative gain & phase at 100 Hz and 1 kHz (±2-bin average)
        def band_ratio(idx_c):
            sl = slice(max(1, idx_c - 2), idx_c + 3)
            return np.sum(X[m, sl] * np.conj(X_ref[sl])) / (np.sum(np.abs(X_ref[sl]) ** 2) + 1e-12)

        r100, r1k = band_ratio(idx_100), band_ratio(idx_1k)
        dL_100 = float(20.0 * np.log10(max(abs(r100), 1e-8)))
        dL_1k = float(20.0 * np.log10(max(abs(r1k), 1e-8)))
        dphi_100 = float(np.rad2deg(np.angle(r100 * (1.0 if peak_val >= 0 else -1.0))))

        status = "PASS"
        if peak_val < -0.75 and abs(abs(phi_lf_deg) - 180.0) < 25.0:
            status = "FAIL_POLARITY_INVERTED"
        elif abs(dL_1k) > 1.5:
            status = "FAIL_SENSITIVITY_OUT_OF_SPEC"
        elif abs(dL_100 - dL_1k) > 1.5 or abs(dphi_100) > 8.0:
            status = "FAIL_100HZ_ACOUSTIC_LEAK"
        reports.append({"mic": m + 1, "status": status, "corr": peak_val,
                        "dL_1k_dB": dL_1k, "dL_100_dB": dL_100, "dphi_100_deg": dphi_100})
    return reports
```

**Failure boundaries**: On unshielded floors with $50/60\ \mathrm{Hz}$ mains hum and $100\ \mathrm{Hz}$ harmonics, maintain test level $\ge 85\ \mathrm{dB\ SPL}$ or shift the low-frequency probe tone to **$115\ \mathrm{Hz}$**; equalize minor curved low-band phase shifts with digital biquad IIR filters rather than pure sample delays.

<a name="sec-3-4-5"></a>

#### 3.4.5 Algorithm 3.6: 2024–2026 Differentiable Array Geometry Co-Design and Multi-Form-Factor Selection

**Physical intuition**: Traditional hardware development drills microphone holes first and forces DSP algorithms to compensate afterward. Modern **differentiable array geometry co-design** elevates 3D sensor coordinates $\mathbf P=[\vec r_1,\dots,\vec r_M]^\top\in\mathbb R^{M\times 3}$ into learnable parameters differentiated jointly with backend neural beamformers or SELD networks—connecting differentiable steering vectors, differentiable WNG-constrained MVDR ([Deng et al., Interspeech 2026](https://arxiv.org/abs/2606.24137)), and explicit coordinate-conditioned dynamic convolution Geo-DConv + TACT ([Liu et al., Interspeech 2026](https://arxiv.org/abs/2607.18658)). For non-spherical rigid robot heads, [Tourbabin & Rafaely (2024)](https://arxiv.org/abs/2401.03286) optimize curved surface placements via generalized HRTF (GHRTF) effective rank, while RealMAN's 32-mic nested composite benchmark ([Yang et al., NeurIPS 2024](https://arxiv.org/abs/2406.19959)) evaluates real-world generalization across linear, circular, planar, and 3D subarrays.

**Projected gradient joint optimization under mechanical constraints**: Let $\Theta$ denote neural backend weights, $\mathcal L_{\mathrm{task}}$ the end-task loss (e.g., SI-SDR or SELD error), $\mathcal C$ the feasible housing envelope, and $d_{\min}$ the minimum acoustic-port clearance:

$$\begin{aligned}
\min_{\mathbf P\in\mathcal C,\,\Theta}\;
&\mathcal L_{\mathrm{task}}\bigl(\mathbf P,\Theta\bigr)
+\lambda_{\mathrm{gap}}\sum_{1\le i<j\le M}\max\bigl(0,\,d_{\min}-\|\vec r_i-\vec r_j\|_2\bigr)^2,\\
\mathbf P^{(t+1)}&=\Pi_{\mathcal C}\!\left(\mathbf P^{(t)}-\eta_p\nabla_{\mathbf P}\mathcal L_{\mathrm{total}}\right).
\end{aligned}\tag{3-30}$$

Projection operator $\Pi_{\mathcal C}$ clips updated coordinates back onto the permitted enclosure surface or bounding box.

**Algorithm 3.6 Diagram (Differentiable Array Geometry & Neural Backend Co-Optimization)**:

```text
+---------------------------+     +----------------------------------------+
| Learnable coords P: (M,3) | --> | Differentiable forward (steering/RIR/  |
| + training jitter δ_p     |     | Geo-DConv) -> multichannel X(P)        |
+---------------------------+     +----------------------------------------+
              ^                                       |
              | Projected gradient Π_C                v
+---------------------------+     +----------------------------------------+
| Housing box projection Π_C| <-- | Neural beamformer / SELD backend Θ     |
| + min-spacing d_min repul |     | Joint backprop ∇_P L_task & ∇_Θ L_task |
+---------------------------+     +----------------------------------------+
```

**Algorithm 3.6 Executable Pseudocode (Constrained Differentiable Coordinate Update)**:

```python
def diff_geometry_step(P, grad_task_P, box_min, box_max, d_min=0.012,
                       lam_gap=50.0, lr_p=1e-3, jitter_std=0.001):
    """One projected-gradient update for learnable 3D sensor coordinates P."""
    M = P.shape[0]
    grad_gap = np.zeros_like(P)
    # Pairwise repulsion keeps adjacent acoustic ports >= d_min apart
    for i in range(M):
        for j in range(i + 1, M):
            diff = P[i] - P[j]
            dist = float(np.linalg.norm(diff)) + 1e-12
            if dist < d_min:
                coeff = -2.0 * lam_gap * (d_min - dist) / dist
                grad_gap[i] += coeff * diff
                grad_gap[j] -= coeff * diff
    P_next = P - lr_p * (grad_task_P + grad_gap)
    # Project coordinates back inside the mechanical enclosure bounding box
    P_next = np.clip(P_next, box_min, box_max)
    return P_next
```

**Toy example & failure boundaries**: Optimizing 4 mics inside a $10\ \mathrm{cm}$ bar with $d_{\min}=1.5\ \mathrm{cm}$ against joint $1\text{--}8\ \mathrm{kHz}$ sidelobe and WNG loss nudges uniform $\{0,3.33,6.67,10\}\ \mathrm{cm}$ toward a minimum-redundancy layout (e.g., $\{0,1.6,5.8,10\}\ \mathrm{cm}$), cutting $6\text{--}8\ \mathrm{kHz}$ grating peaks by $3\text{--}5\ \mathrm{dB}$ at fixed mainlobe width. **Failure boundaries**: (1) Free-field analytical gradients omit complex housing diffraction, risking a Sim-to-Real gap unless surrogate acoustic models or measured manifolds are used; (2) omitting $\pm 1\ \mathrm{mm}$ training jitter overfits coordinates to brittle tolerances.

**Four-Form-Factor Industrial Geometry Selection Matrix**:

| Form Factor | Typical Topology & $M$ | Aperture / Key Limit | Primary Acoustic Bottleneck | Recommended Geometry & Backend |
|---|---|---|---|---|
| **Smart speaker** | $6+1$ UCA ring | $D\approx 7.5\text{--}9.3\ \mathrm{cm}$; horizontal $f_*\approx 4.3\text{--}5.3\ \mathrm{kHz}$ | Open-ring $J_0$ blind spot ($2.8\text{--}3.5\ \mathrm{kHz}$); strong self-playback echo | $6+1$ center mic rescuing $J_0$ + wideband SRP/modal beamformer + multichannel AEC |
| **Conference bar** | 4–8 mic ULA or 9-mic harmonic nested | $D\approx 15\text{--}32\ \mathrm{cm}$; one-sided $\pm 90^\circ$ | Endfire $1/\cos\theta$ blow-up, wideband grating lobes, tabletop comb notches | Harmonic nested subarrays + flush low-profile mount + linear/neural MVDR |
| **AR glasses** | 4–6 mic irregular temple & bridge | Local $1\text{--}2\ \mathrm{cm}$, cross-temple $\approx 14\ \mathrm{cm}$ | Tiny-aperture WNG cliff, strong head shadowing, wearing-pose shift | Band-limited 1st-order DMA; cross-topology AmbiDrop ([Tatarjitzky & Rafaely, 2025](https://arxiv.org/abs/2509.14855)) or virtual-mic Spatial-Magnifier ([Meta Reality Labs & KAIST, 2026](https://arxiv.org/abs/2605.04749)) |
| **Humanoid robot head** | 8–32 mic rigid sphere / curved array | $D\approx 8.4\text{--}18\ \mathrm{cm}$; full $4\pi$ space | Non-spherical head scattering, motor ego-noise, high-order low-band noise cliff | GHRTF effective-rank curved placement ([Tourbabin & Rafaely, 2024](https://arxiv.org/abs/2401.03286)) + Tikhonov SH limiting + measured-manifold calibration |

![Figure 293: LOCATA official multi-form-factor real hardware arrays (12-mic robot head, 15-mic DICIT, and 4-mic hearing aids)](../figures_en/fig293_paper_locata_arrays.png)

Figure 293 reproduces the official LOCATA hardware schematics from Evers et al., *IEEE/ACM TASLP* 2020, `arXiv:1909.01008`, CC BY 4.0. Panels `(a)`–`(c)` document a 12-mic NAO robot head, the 15-mic DICIT harmonic nested linear array (source of our opening G03 capture), and 4-mic dummy-head hearing aids, grounding the multi-form-factor selection matrix above in real benchmark hardware.

**Three-Toy Hands-On Suite**: Run these three commands together to verify **real-speech wideband anti-aliasing (Toy 03)**, **Vogel golden-angle sidelobe suppression (Toy 13)**, and **$O(M)$ eigendomain bisection WNG protection under mismatch (Toy 15)**:

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode real --en
.venv/bin/python micro_toys/toy13_acoustic_imaging_clean_sc.py --verify --en
.venv/bin/python micro_toys/toy15_diff_mvdr_wng.py --verify --en
```

With classic manifolds, spherical harmonics, high-order DMAs, sparse coarrays, hardware self-calibration, and differentiable geometry in place, [Chapter 4](04_doa-estimation.md) launches into multichannel algorithms, building DOA localization and 3D semantic acoustic sensing from GCC-PHAT upward.

<a name="sec-3-5"></a>

### 3.5 Chapter Exercises

> **Scope & Reproduction Note**: Exercises take $c=343\ \mathrm{m/s}$ by default; shared synthetic-audio conventions live in the [15-Minute Quick-Start](00a_quickstart.md) and [Audio Experiments Manual](../codes/chapters/ch00/research_en/05_exercises_and_audio.md). Run `.venv/bin/python -m codes.chapters.ch03.chapter03_experiments` for the main suite, plus the [cross-chapter spatial script](../codes/chapters/ch00/cross_chapter/exercises_spatial.py), [coarray covariance script](../codes/chapters/ch03/coarray_covariance_exercise.py), and [self-calibration demo](../codes/chapters/ch03/examples/self_calibration_demo.py).

All 18 exercises are grouped into two tiers below. Master Tier 1 first, then revisit Tier 2 alongside Chapters 4, 5, and 14:

| Tier | Exercises & Topics |
|---|---|
| **Core & Foundations (15 exercises)** | **Geometry & Near/Far Field**: [E03-02](#e03-02) (endfire overflow), [E03-03](#e03-03) (azimuth conversion), [E03-04](#e03-04) (spherical-wave error), [E03-14](#e03-14) (near-planar height sensitivity);<br>**Differential & Spatial Aliasing**: [E03-05](#e03-05) (2-mic subtraction symmetry), [E03-08](#e03-08) (hexagonal aliasing), [E03-12](#e03-12) (1% gain-mismatch audio), [E03-15](#e03-15) (dual-frequency disambiguation audio);<br>**Coarray Counting & Calibration**: [E03-01](#e03-01) (lag multiplicities), [E03-06](#e03-06) (DOA vs. phase error), [E03-09](#e03-09) (regularized coupling inverse), [E03-10](#e03-10) (complex gain hand check), [E03-13](#e03-13) (noisy-reference bias), [E03-16](#e03-16) (anchored baseline & delay audio), [E03-18](#e03-18) (MEMS leak low-freq phase) |
| **★ Advanced & Cross-Chapter (3 exercises, optional first pass)** | [E03-07](#e03-07) (virtual covariance, spatial smoothing & coherent breakdown → [Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)); [E03-11](#e03-11) (coprime lag holes → [Ch. 4 §4.6](04_doa-estimation.md#sec-4-6)); [E03-17](#e03-17) (rigid-sphere scattering manifold & overflow → [Ch. 5 §5.8](05_beamforming.md#sec-5-8), [Ch. 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)) |

<a id="e03-01"></a>

#### E03-01: Equal Difference Lags — Do They Have Equal Observation Counts?

For integer grid positions $\{0,1,2,3,4,5\}$ and $\{0,1,2,3,7,11\}$ (in half-wavelength units), enumerate all ordered sensor pairs including self-pairs. Compute the multiplicity of each difference lag and verify the sum of multiplicities.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-01">
<summary>Hint and Full Solution (Vol. 3 · E03-01)</summary>

- **Starting hint**: Enumerate all $6\times 6=36$ ordered pairs $(p_i,p_j)$ to compute differences $p_i-p_j$, tally each integer lag's multiplicity, and verify that the multiplicities sum to $M^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-01](../solutions_en/exercises/ch03.md#e03-01)
</details>

<a id="e03-02"></a>

#### E03-02: Separating Out-of-Range Delays from Large Angle Errors

Continuing Worked Example 3-2 (Mic 1 at $x=0$, Mic 2 at $x=d=4\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, $\tau_{12}=-\tau_{21}=d\sin\theta/c$), apply $\pm10\ \mathrm{\mu s}$ perturbations at true angles $0^\circ$ and $85^\circ$. Invert via exact arcsine, summarize all four validity states, and specify the interface policy when arguments leave $[-1,1]$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-02">
<summary>Hint and Full Solution (Vol. 3 · E03-02)</summary>

- **Starting hint**: Write the exact arcsine argument $c\hat\tau_{12}/d$ for each perturbation before checking $[-1,1]$ validity.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-02](../solutions_en/exercises/ch03.md#e03-02)
</details>

<a id="e03-03"></a>

#### E03-03: Why Does the Same Direction Have Two Different Azimuth Numbers?

Given unit direction $\vec u=[-1/2,-1/\sqrt{2},1/2]^\top$, recover azimuth and elevation under this book's convention ($0^\circ$ at $+y$, positive clockwise toward $+x$). Substitute back to verify, then compare with the standard polar convention ($0^\circ$ at $+x$, counterclockwise toward $+y$).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-03">
<summary>Hint and Full Solution (Vol. 3 · E03-03)</summary>

- **Starting hint**: Solve elevation from $u_z = \sin\phi_{\mathrm{el}}$ first, then use two-argument $\operatorname{atan2}$ for azimuth in both conventions.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-03](../solutions_en/exercises/ch03.md#e03-03)
</details>

<a id="e03-04"></a>

#### E03-04: When Is a Spherical Wave Sufficiently Close to a Plane Wave?

Three mics sit at $(-0.05,0)$, $(0,0)$, and $(0.05,0)\ \mathrm{m}$ (center reference, $c=343\ \mathrm{m/s}$). A source at azimuth $30^\circ$ stands at $r\in\{0.2,0.5,2,20\}\ \mathrm{m}$. Compare exact spherical delays against planar projections, compute 3-channel RMS delay error, and convert to $4\ \mathrm{kHz}$ phase error.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-04">
<summary>Hint and Full Solution (Vol. 3 · E03-04)</summary>

- **Starting hint**: Compute exact Euclidean distances $\|\vec p - \vec r_m\|_2$ relative to the center mic, then subtract the plane-wave dot-product projection.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-04](../solutions_en/exercises/ch03.md#e03-04)
</details>

<a id="e03-05"></a>

#### E03-05: Why Isn't Front–Back Symmetry Necessarily a Figure-of-Eight?

Take two ideal omnidirectional mics spaced by $1\ \mathrm{cm}$ ($c=343\ \mathrm{m/s}$, $1\ \mathrm{kHz}$). First evaluate $y=x_1-gx_2$ without electrical delay for $g=0,0.5,1$ at front endfire, rear endfire, and broadside. Then set $g=1$, add rear delay $d/c$, and compare both endfire responses.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-05">
<summary>Hint and Full Solution (Vol. 3 · E03-05)</summary>

- **Starting hint**: Write complex magnitude $|1 - g e^{\pm \mathrm{j}\phi_{\mathrm d}}|$ at $0^\circ$, $180^\circ$, and $90^\circ$ to see why front–back equality holds for any real $g$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-05](../solutions_en/exercises/ch03.md#e03-05)
</details>

<a id="e03-06"></a>

#### E03-06: Direction Error or Channel Phase Error?

Two synchronized mics sit at $x_1=0$ and $x_2=d=8.575\ \mathrm{cm}$ ($c=343\ \mathrm{m/s}$, $1\ \mathrm{kHz}$). Following [§2.3](02_basics-signal-model.md#sec-2-3), Mic 1 is reference while Mic 2 has constant unknown complex gain $g$. Known sources at $+30^\circ$ and $-30^\circ$ give measured ratios $q_\theta=X_2/X_1$ of $1.2e^{\mathrm{j}75^\circ}$ and $1.2e^{-\mathrm{j}15^\circ}$.

Find ideal steering ratios and $g$. Compute the angle bias if $g=1$ is assumed on the $+30^\circ$ measurement, and explain why one unknown-direction observation cannot separate DOA from phase error.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-06">
<summary>Hint and Full Solution (Vol. 3 · E03-06)</summary>

- **Starting hint**: Divide measured $q_\theta$ by ideal steering entry $e^{+\mathrm{j}\kappa d\sin\theta}$ at both known angles to recover complex gain $g$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-06](../solutions_en/exercises/ch03.md#e03-06)
</details>

<a id="e03-07"></a>

#### E03-07: Constructing Virtual 4-Element Statistics from a 3-Microphone Covariance

Continuing §3.3.2 on $p=\{0,1,3\}$ (half-wavelength units) with two uncorrelated unit-power sources ($0^\circ,+30^\circ$, $\sigma_v^2=0.1$), check Hermitian symmetry, eigenvalues, and physical channels of $4\times4$ virtual Toeplitz matrix $T_{ij}=r[i-j]$. Then test a single-snapshot non-PSD counterexample, spatial smoothing, and coherent-source breakdown.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-07">
<summary>Hint and Full Solution (Vol. 3 · E03-07)</summary>

- **Starting hint**: Map physical $3\times 3$ entries onto lags $-3..+3$, assemble $4\times 4$ Toeplitz $\mathbf T$, and compare $\mathbf T$ against $\mathbf R_{\mathrm{ss}}=\frac{1}{4}\mathbf T\mathbf T^H$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-07](../solutions_en/exercises/ch03.md#e03-07)
</details>

<a id="e03-08"></a>

#### E03-08: Comparing All Six Channels Together — Can Two Directions Still Share Identical Phases?

Take Worked Example 3-4's 6-mic ring ($r=0.0375\ \mathrm{m}$, horizontal positions $r(\cos i\pi/3,\sin i\pi/3)$ for 0-based angular index $i=m-1\in\{0,\dots,5\}$ corresponding to physical Mics $m=1,\dots,6$, with reference Mic 1 at $i=0$, $(r,0)$). Compute critical aliasing frequency $f_*=c/(\sqrt{3}r)$ and check $\theta=0^\circ$ vs. $180^\circ$. Then construct two horizontal directions at $8\ \mathrm{kHz}$ with identical 6D steering vectors, and test whether a 7th center mic breaks the tie.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-08">
<summary>Hint and Full Solution (Vol. 3 · E03-08)</summary>

- **Starting hint**: Apply integer-turn condition Eq. (3-12) across all ring baselines, then check whether the center-to-ring baseline also gives an integer turn.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-08](../solutions_en/exercises/ch03.md#e03-08)
</details>

<a id="e03-09"></a>

#### E03-09: The Coupling Matrix Is Invertible — Why Is Post-Compensation Noise Still Large?

Given $\vec x=\mathbf C\vec s+\vec n$ with coupling matrix

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix}$$

and independent unit-variance noise $\vec n$ added **after** coupling ($\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$), compare exact inversion against Tikhonov regularization in Eq. (3-24) with $\varepsilon=0.01$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-09">
<summary>Hint and Full Solution (Vol. 3 · E03-09)</summary>

- **Starting hint**: Find eigenvalues $1.9$ and $0.1$ of $\mathbf C$, then compare noise amplification $1/\sigma^2$ against regularized $\sigma^2/(\sigma^2+\varepsilon)^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-09](../solutions_en/exercises/ch03.md#e03-09)
</details>

<a id="e03-10"></a>

#### E03-10: Hand-Calculating a Complex Channel Calibration Factor from Two Observations

Known clean input $\vec z=[1,2\mathrm{j}]^\top$ and true gain $g=1+0.5\mathrm{j}$ suffer additive noise $\vec n=[0.1,-0.2\mathrm{j}]^\top$, yielding $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$. Estimate $\hat g$ via Eq. (3-21), compute residuals and squared norm, and state how to handle $\vec z=\vec 0$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-10">
<summary>Hint and Full Solution (Vol. 3 · E03-10)</summary>

- **Starting hint**: Conjugate $\vec z$ in numerator $\vec z^H\vec y$ before dividing by $\|\vec z\|_2^2=5$, then evaluate $\vec y - \hat g\vec z$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-10](../solutions_en/exercises/ch03.md#e03-10)
</details>

<a id="e03-11"></a>

#### E03-11: A Coprime Array Has 17 Lags — Why Can't Its Virtual Matrix Directly Use Dimension 9?

The coprime array in Figure 10 sits at $\{0,3,4,6,8,9\}$ in half-wavelength units. Enumerate all $36$ ordered pairs for distinct lags, multiplicities, holes, and hole-free central segment, then compare physical span and virtual matrix dimension with the 6-mic ULA and nested array.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-11">
<summary>Hint and Full Solution (Vol. 3 · E03-11)</summary>

- **Starting hint**: Enumerate all pairwise differences $p_i - p_j$, locate the missing lags at $\pm 7$, and count the longest hole-free segment around $0$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-11](../solutions_en/exercises/ch03.md#e03-11)
</details>

<a id="e03-12"></a>

#### E03-12: How Does a 1% Gain Error Turn into Audible Rear Leakage?

Four $16\ \mathrm{kHz}$, $2\ \mathrm{s}$ ($32000$-sample) synthetic WAVs accompany Worked Example 3-3's $d=1\ \mathrm{cm}$ first-order DMA.

With reference delay $b=2\ \mathrm{ms}$ and $\tau=d/c$, frontal target $F(t)$ is a $1\ \mathrm{kHz}$ tone (amplitude $0.25$) over $[0.1,0.7)\ \mathrm{s}$ and rear interferer $B(t)$ is a $1.6\ \mathrm{kHz}$ tone (amplitude $0.25$, both with $10\ \mathrm{ms}$ linear ramps) over $[0.9,1.5)\ \mathrm{s}$. The rear channel has $+1\%$ gain error ($1.01$):

$$\begin{aligned}
x_1(t)&=F(t-b)+B(t-b-\tau),\\
x_2(t)&=1.01\bigl[F(t-b-\tau)+B(t-b)\bigr].
\end{aligned}$$

Uncalibrated DMA computes $x_1(t)-x_2(t-\tau)$, while calibrated DMA computes $x_1(t)-x_2(t-\tau)/1.01$. Compute steady-state amplitudes and decibel levels for both tones and compare with the WAV files below:

- Dual-channel raw input: [Play 2-mic observation](../codes/chapters/ch03/audio/dma_calibration_array.wav)
- Ideal frontal differential reference: [Play target reference](../codes/chapters/ch03/audio/dma_calibration_target.wav)
- $1\%$ gain-mismatched output: [Play gain-mismatched output](../codes/chapters/ch03/audio/dma_calibration_mismatch.wav)
- Known-gain calibrated output: [Play calibrated output](../codes/chapters/ch03/audio/dma_calibration_corrected.wav)

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-12">
<summary>Hint and Full Solution (Vol. 3 · E03-12)</summary>

- **Starting hint**: Evaluate complex responses $|1 - 1.01 e^{-\mathrm{j}2\phi_{\mathrm d}}|$ at $1\ \mathrm{kHz}$ and $|1 - 1.01|$ at $1.6\ \mathrm{kHz}$, then compare with calibrated $1.00$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-12](../solutions_en/exercises/ch03.md#e03-12)
</details>

<a id="e03-13"></a>

#### E03-13: When the Reference Microphone Is Noisy, Why Does a Smaller Residual Still Give the Wrong Gain?

Consider a noiseless-output channel $y_i=2s_i$ ($g=2$) where only noisy reference $z_i=s_i+e_i$ (independent error $e_i$) is observed. Estimate $\hat g$ via Eq. (3-21) from these four equal-weight observations:

| Observation $i$ | Clean Input $s_i$ | Reference Noise $e_i$ | Observed Reference $z_i$ | Output $y_i$ |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $0.5$ | $1.5$ | $2$ |
| $2$ | $1$ | $-0.5$ | $0.5$ | $2$ |
| $3$ | $-1$ | $0.5$ | $-0.5$ | $-2$ |
| $4$ | $-1$ | $-0.5$ | $-1.5$ | $-2$ |

All amplitudes share one unit and $g$ is dimensionless. Compute $\hat g$, fitted residuals, squared norm, and orthogonality to $\vec z$, then compare with true gain $2$. Does repeating these four rows $100$ times remove the bias?

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-13">
<summary>Hint and Full Solution (Vol. 3 · E03-13)</summary>

- **Starting hint**: Compute $\sum z_i y_i / \sum z_i^2$ directly and check how reference noise power $\sum e_i^2$ inflates the denominator.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-13](../solutions_en/exercises/ch03.md#e03-13)
</details>

<a id="e03-14"></a>

#### E03-14: From Coplanar Mirroring to Near-Planar Full Rank — How Does Out-of-Plane Height Govern Normal Sensitivity?

Four synchronized ideal mics sit at $(0,0,0)$, $(0.04,0,0)$, $(0,0.04,0)$, and $(0,0,h)\ \mathrm{m}$ with Mic 1 as reference. Mirror directions are $\vec u_\pm=(0.3,0.4,\pm\sqrt{0.75})^\top$ with true $\vec u_+$.

Complete three tasks: (1) check TDOAs and rank for $h=0$ (coplanar 3-mic array); (2) evaluate $\operatorname{rank}(\mathbf G)$, $\kappa_2(\mathbf G)$, third TDOA, and mirror TDOA gap for $h=0.04,0.004,0.0004\ \mathrm{m}$; (3) keeping horizontal TDOAs exact and adding $+1\ \mathrm{\mu s}$ to the third TDOA, compute the **unconstrained linear inverse** via Eq. (3-11) and explain why it cannot serve as a unit direction.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-14">
<summary>Hint and Full Solution (Vol. 3 · E03-14)</summary>

- **Starting hint**: Evaluate $\Delta u_{z,\mathrm{lin}} = -c\Delta\tau_z/h$ across all three heights and check whether $\|\hat{\vec u}_{\mathrm{lin}}\|_2 = 1$ still holds.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-14](../solutions_en/exercises/ch03.md#e03-14)
</details>

<a id="e03-15"></a>

#### E03-15: Allowing Unknown Per-Frequency Source Amplitudes — Can Multiple Frequencies Still Separate Aliased Directions?

Using [E03-08](#e03-08)'s 6-mic ring ($r=0.0375\ \mathrm{m}$, reference at $(r,0,0)$), fix the horizontal aliased pair constructed at the **$8\ \mathrm{kHz}$ wavelength** (keeping geometric unit vectors fixed across frequencies):

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

where $b=(343/8000)/(\sqrt{3}r)\approx0.6601$ and $a=\sqrt{1-b^2}\approx0.7512$. Allowing unknown per-frequency source amplitudes, compute normalized residuals at $4\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$ via §3.2.3 Eq. (3-14), verify floating-point and PCM16 residuals on synthetic 6-channel WAVs, and construct an octave-spaced ULA counterexample.

Companion listening (bundled synthetic PCM; listen in this order):

- [Center source reference: mono](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
- [Direction $\vec u$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
- [Direction $\vec v$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch03/geometry_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-15">
<summary>Hint and Full Solution (Vol. 3 · E03-15)</summary>

- **Starting hint**: Project true steering vector $\vec a_t$ onto candidate $\vec a_c$ via Eq. (3-14) at $4\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$ to separate $\rho_f$ and $\eta_f$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-15](../solutions_en/exercises/ch03.md#e03-15)
</details>

<a id="e03-16"></a>

#### E03-16: Can Known Source Directions Separate Microphone Coordinates from a Fixed Channel Delay?

Reference Mic 1 sits at the origin while Mic 2 sits at unknown 3D baseline $\vec b=(b_x,b_y,b_z)^\top$ ($\mathrm{m}$) with constant relative delay $\delta_t$ ($\delta_t>0$ means extra lag on Mic 2 relative to Mic 1, zero clock drift, $c=343\ \mathrm{m/s}$).

Calibration sources from known directions $+x,-x,+y,+z$ yield signed TDOAs $\tau_q=t_{2,q}-t_{1,q}$ generated from true $\vec b=(0.04,0.03,0.02)^\top\ \mathrm{m}$ and $\delta_t=20\ \mathrm{\mu s}$ (invert using directions, TDOAs, and $c$ only):

| Known Training Direction | Observed $\tau_q$ (μs) |
|---|---:|
| $+x$ | $-96.62$ |
| $-x$ | $+136.62$ |
| $+y$ | $-67.46$ |
| $+z$ | $-38.31$ |

Complete three tasks: (1) form the linear system for $(\vec b,\delta_t)$, solve all four unknowns, and predict TDOA on held-out direction $(0.6,0.8,0)^\top$; (2) replace training directions with azimuths $0^\circ,90^\circ,180^\circ,270^\circ$ at common elevation $30^\circ$, check ranks of $\mathbf U$ and $\mathbf D$, and test whether $b_z$ and $\delta_t$ separate; (3) verify PCM16 phase inversion on $500\ \mathrm{Hz}$ audio.

Companion listening (bundled synthetic PCM; listen in this order):

- [Source reference: mono](../codes/chapters/ch03/baseline_audio/baseline_source.wav)
- [$+x$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_px.wav)
- [$-x$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_nx.wav)
- [$+y$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_py.wav)
- [$+z$ training: stereo](../codes/chapters/ch03/baseline_audio/baseline_train_pz.wav)
- [Held-out direction: stereo](../codes/chapters/ch03/baseline_audio/baseline_heldout.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch03/baseline_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-16">
<summary>Hint and Full Solution (Vol. 3 · E03-16)</summary>

- **Starting hint**: Stack $\mathbf D = [-\mathbf U, \vec 1_Q]$ for $\mathbf D \vec p_{\mathrm{cal}} = c\vec\tau$ and check column dependence when elevation is constant.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-16](../solutions_en/exercises/ch03.md#e03-16)
</details>

<a id="e03-17"></a>

#### E03-17: Why Does a Rigid Enclosure Bias Angles Inverted with a Free-Field Steering Vector?

Flush-mount two ideal omnidirectional mics diametrically opposite on a rigid sphere of radius $a=5\ \mathrm{cm}=0.05\ \mathrm{m}$ (diameter $2a=10\ \mathrm{cm}$): Mic 1 at $(-a,0,0)$ and Mic 2 at $(+a,0,0)$, $c=343\ \mathrm{m/s}$, with horizontal plane waves from $\theta\in\{20^\circ,30^\circ,45^\circ,60^\circ\}$.

Derive $\tau_{21}=t_2-t_1$ in the Rayleigh limit ($\kappa a\ll1$) and Woodworth regime ($\kappa a\gg1$), and compute free-field inversion biases and out-of-range critical angles. The companion [rigid-sphere scattering and vent-leak module](../codes/chapters/ch03/core/baffle_and_vent.py) checks the low-frequency limit via truncated spherical harmonics (where `tau_10_sphere_s`, using 0-based channel indices $i\in\{0,1\}$ for Mics 1 and 2, divides principal phase by $-2\pi f$; cross-frequency comparisons require choosing phase unwrapping or time-domain arrival).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-17">
<summary>Hint and Full Solution (Vol. 3 · E03-17)</summary>

- **Starting hint**: Compare Kuhn's $3a\sin\theta/c$ and Woodworth's $a(\theta+\sin\theta)/c$ delays against free-field $2a\sin\theta/c$ to find bias and overflow angles.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-17](../solutions_en/exercises/ch03.md#e03-17)
</details>

<a id="e03-18"></a>

#### E03-18: Matched Within Tolerance at 1 kHz — Why Does Phase Diverge by 24.6° at 100 Hz?

Two MEMS mics spaced by $d=2\ \mathrm{cm}=0.02\ \mathrm{m}$ form a first-order cardioid DMA ($c=343\ \mathrm{m/s}$). Sealed front Mic 1 has high-pass corner $f_{c1}=25\ \mathrm{Hz}$; rear Mic 2 has a gasket micro-leak shifting its corner up to $f_{c2}=80\ \mathrm{Hz}$.

Under $e^{-\mathrm{j}2\pi ft}$: (1) write the causal first-order high-pass response and check $1\ \mathrm{kHz}$ QC sensitivity; (2) compute $100\ \mathrm{Hz}$ phase mismatch versus maximum acoustic propagation phase; (3) evaluate $100\ \mathrm{Hz}$ cardioid front-to-back ratio (FBR).

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-18">
<summary>Hint and Full Solution (Vol. 3 · E03-18)</summary>

- **Starting hint**: Evaluate $H(f) = \frac{\mathrm{j}f/f_c}{1+\mathrm{j}f/f_c}$ magnitude and phase $\arctan(f_c/f)$ at $1\ \mathrm{kHz}$ and $100\ \mathrm{Hz}$, then plug into the cardioid difference.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-18](../solutions_en/exercises/ch03.md#e03-18)
</details>

---

> 📄 Page Info: 15 figures (including 2 real-audio clinic waveform/spectrogram plots) | [Back to Overview](00_overview.md)
