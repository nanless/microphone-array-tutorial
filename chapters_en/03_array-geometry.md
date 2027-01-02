🌐 [简体中文](../chapters/03_array-geometry.md) ｜ **English**

> Chapter 3 · [Overview](00_overview.md) | Previous: [Chapter 2](02_basics-signal-model.md) | Next: [Chapter 4](04_doa-estimation.md) · Math prerequisite: [Chapter 0 Gate 1B](00_math-foundations.md#sec-0-2)

---

## 3. Array Geometries and Hardware Calibration

> **Chapter Navigation**
> - **Quick Routing**: **First-time readers** should listen to the 30-second G03 polarity-flip clips below, then read along **1D ULA → DMA → 2D Ring → 3D Sphere → Sparse Ruler → Calibration**. **Hardware or audio engineers** can jump straight to [§3.2.1 Core Checkpoint 2 (wideband aliasing disambiguation)](#sec-3-2-1), [§3.3 sparse four-piece ruler](#sec-3-3), and [§3.4 mismatch budgets and low-frequency vent leaks](#sec-3-4).
> - **Three Time Tiers**: **Skim 25 min** (hear G03, grasp Core Checkpoint 2 and selection checklist) | **Deep Read 70 min** (work 1D/DMA/2D examples and the sparse ruler game by hand) | **Hands-On 105 min** (run Toy 03 and solve core exercises).
> - **Cross-Chapter Handoff**: Builds on [Chapter 2](02_basics-signal-model.md) steering vectors and DSB flashlights. This chapter progresses from 1D to 3D layouts, resolves spatial aliasing via wideband voting, introduces sparse coarrays intuitively, and budgets hardware tolerances. [Chapter 4](04_doa-estimation.md) next builds DOA localization on this coordinate and manifold foundation.

### Opening 30-Second Real-Audio Check: How Much Voice Does One Inverted Mic Erase?

Array beamforming relies on consistent inter-channel phase. Lower your headphone volume and compare two real Mandarin female-speech clips (**Real-Audio Clinic G03**, shared export gain; see the [clinic notice](../assets/real_audio_clinic/NOTICE.txt)):

| Audio Clip (G03 · Shared Export Gain) | Measured Target Level | Audible Effect & Fault Mechanism |
|---|---:|---|
| 1. [1-Mic Inverted Polarity Sum](../assets/real_audio_clinic/audio/g03_polarity_flip_disaster.wav) | **`-32.42 dB`** | One swapped PDM edge or inverted differential line flips phase by $180^\circ$, canceling frontal speech into hollow leakage |
| 2. [Polarity-Corrected Sum](../assets/real_audio_clinic/audio/g03_polarity_fixed.wav) | `0.00 dB` (ref.) | Restoring consistent polarity stacks both waves cleanly in phase, returning clear, natural speech immediately |

One wiring error can sink an array by over $32\ \mathrm{dB}$. This chapter tackles three core questions: where to place microphones (1D / DMA / 2D / 3D), why wideband speech survives past the half-wavelength limit, and how to budget and calibrate real production mismatches.

<a name="sec-3-1"></a>

### 3.1 Topology Overview and Unified 3D Coordinate Frames

![Figure 8 Common microphone array geometries](../figures_en/fig08_geometries.png)

Figure 8 collects eight geometries common in products and research. Panels `(a)/(b)` show the same dual-mic pair operating in **endfire** vs. **broadside** orientation. Panel `(c)` concentrates aperture onto one axis in a 4-mic Uniform Linear Array (ULA). Panels `(d)` and `(e)` span the horizontal plane with a 4-mic square and $6+1$ Uniform Circular Array (UCA). Panel `(f)` covers full 3D space with a 32-mic Fibonacci sphere, `(g)` breaks periodic grating lobes with a 12-mic logarithmic spiral, and `(h)` gains meter-scale spatial diversity at the cost of cross-device clock synchronization.

Clear up one common misconception first: **placing bare omnidirectional mics in a line or ring does not create a hardware mainlobe.** Geometry only sets inter-channel arrival delays. Backend signal-processing weights synthesize the actual mainlobe and nulls. The table below summarizes six mainstream topologies:

| Topology | Geometric Coverage | Core Strengths | Main Limitations | Typical Host Devices |
|---|---|---|---|---|
| **Uniform Linear Array (ULA)** | One-sided 1D $\pm90^\circ$ | Largest axial aperture for fixed $M$ and spacing; shift-invariant | 3D cone of confusion around axis; endfire errors blow up | Soundbars, TV bars |
| **Uniform Circular Array (UCA)** | Horizontal $360^\circ$ | Balanced horizontal aperture across all azimuths; no endfire blind spot | Single coplanar ring retains upper/lower mirror ambiguity | Smart speakers, conference pucks |
| **Square / Planar Array** | One-sided hemisphere | Two orthogonal baselines estimate both azimuth and elevation | Opposite sides of an open plane produce identical delays | Wall panels, display bezels |
| **Spherical Array (Rigid / Open)** | Full $4\pi$ space | Isotropic 3D sensitivity; direct spherical-harmonic expansion | Higher cost and volume; open spheres have Bessel nulls | Robot heads, acoustic cameras |
| **Spiral / Aperiodic Array** | Depends on coplanarity | Short and long baselines cover wide bands; breaks periodic grating lobes | No shift invariance; check ambiguities across band | Acoustic imaging cameras |
| **Distributed / Irregular Array** | Depends on 3D span | Meter-scale diversity resists occlusion and enables near-field 3D | Independent crystal drift and unequal path loss; needs sync | Multi-node rooms, robot teams |

<a name="sec-3-1-1"></a>

#### 3.1.1 From 3D Coordinates to Steering Vectors and Four Coordinate Frames

Following our book-wide **N1 convention**, physical microphones use **1-based numbering $m=1,2,\dots,M$**, with **Mic 1** (at $\vec r_1$) as reference. We switch explicitly to 0-based loop indices $i,j=0,\dots,M-1$ only inside geometric sums, circular mounting angles, or integer coarray ticks. Along $+x$, a ULA sits at $\vec r_m=((m-1)d,0,0)^\top$. A radius-$r$ horizontal UCA sits at $\vec r_m=(r\cos\alpha_i,r\sin\alpha_i,0)^\top$ ($i=m-1$, polar mounting angle $\alpha_i=2\pi i/M$, adjacent chord $2r\sin(\pi/M)$).

Decompose 3D source direction $(\theta,\phi_{\mathrm{el}})$ into unit vector $\vec u$ (azimuth $\theta$ clockwise from $+y$ toward $+x$; elevation $\phi_{\mathrm{el}}$ upward toward $+z$). For any 3D array, relative delay $\tau_{m1}=t_m-t_1$ and far-field steering entry $a_m$ follow directly from one inner product:

$$\begin{aligned}
\vec u&=\begin{bmatrix}
\sin\theta\cos\phi_{\mathrm{el}}\\
\cos\theta\cos\phi_{\mathrm{el}}\\
\sin\phi_{\mathrm{el}}
\end{bmatrix},\\
\tau_{m1}&=-\frac{(\vec r_m-\vec r_1)^\top\vec u}{c},\\
a_m(f,\vec u)&=e^{-\mathrm{j}2\pi f\tau_{m1}}.
\end{aligned}\tag{3-1}$$

Reference Mic 1 satisfies $\tau_{11}=0$ and $a_1=1$. Collecting $\vec a(f,\vec u)$ across every direction $\vec u$ forms the **array manifold**—simply a continuous lookup table mapping **direction → multichannel phase fingerprint**. Translating the whole array leaves $\vec r_m-\vec r_1$ unchanged, and switching reference mics only adds a common scalar phase.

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

### 3.2 From 1D Linear and Differential Arrays to 2D Rings and 3D Spheres

We now build upward by spatial dimension: first **1D ULA** beampatterns and wideband aliasing disambiguation, then **1 cm earbud differential arrays**, next **2D rings and 3D spheres** breaking mirror ambiguities, and finally four practical design rules.

<a name="sec-3-2-1"></a>

#### 3.2.1 One-Dimensional Uniform Linear Arrays (ULA): Beampattern Anatomy, Spatial Aliasing, and Wideband Disambiguation (Core Checkpoint 2)

Put a 1D ULA under the microscope first. Place $M$ mics along $+x$ at spacing $d$ (0-based loop index $i=0,\dots,M-1$ for physical mic $m=i+1$) with residual inter-mic phase $\psi=\frac{2\pi d}{\lambda}(\sin\theta-\sin\theta_0)$. Summing the finite geometric series $\sum_{i=0}^{M-1}e^{\mathrm{j}i\psi}=(1-e^{\mathrm{j}M\psi})/(1-e^{\mathrm{j}\psi})$ under the phasor convention of [Chapter 0 §0.2.2](00_math-foundations.md#sec-0-2-2) gives the equal-weight DSB Dirichlet kernel and broadside ($\theta_0=0^\circ$) narrow-beam approximation:

$$\begin{aligned}
\bigl|B(f,\theta;\theta_0)\bigr|
&=\left|\frac{\sin(M\psi/2)}{M\sin(\psi/2)}\right|
\quad(\psi\neq 2k\pi),\\
\mathrm{HPBW}&\approx\frac{0.886\,\lambda}{Md}.
\end{aligned}\tag{3-2}$$

Figure 188 dissects an 8-mic half-wavelength broadside ULA so you can spot mainlobe, HPBW, first sidelobe, and nulls at once (click [open full resolution](../figures_en/fig188_ula_beampattern_anatomy.png)):

![Figure 188: Uniform linear array beampattern anatomy (8 mics, d=lambda/2, steered to 0 deg)](../figures_en/fig188_ula_beampattern_anatomy.png)

Four landmarks stand out in Figure 188. The green central **mainlobe ($0\ \mathrm{dB}$)** aims at the target, crossing $-3\ \mathrm{dB}$ at **$\mathrm{HPBW}=12.8^\circ$**. Deep natural **nulls** sit right beside it ($\pm 14.5^\circ,\pm 30^\circ$), while the **first sidelobe still reaches $-12.8\ \mathrm{dB}$**, letting strong off-axis noise leak in.

**Worked Example 3-1 (Compact 4-Mic ULA Beamwidth Check)**: Take $M=4$ and $d=3\ \mathrm{cm}$ (physical span $9\ \mathrm{cm}$, Dirichlet scale $Md=12\ \mathrm{cm}$), steered to broadside $0^\circ$:

- **At $1\ \mathrm{kHz}$ (approximation breaks)**: $\lambda=0.343\ \mathrm{m}$. Plugging into Eq. (3-2) yields an absurd $145.1^\circ$. Evaluating the exact kernel at endfire $90^\circ$ gives $|B(90^\circ)|\approx 0.8208$ ($-1.72\ \mathrm{dB}$)—it never hits $-3.01\ \mathrm{dB}$, so **no half-power crossing exists**.
- **At $8\ \mathrm{kHz}$ (narrow mainlobe, watch grating lobes)**: $\lambda=4.29\ \mathrm{cm}$. Eq. (3-2) gives $18.14^\circ$ vs. exact **$18.73^\circ$**. Here $d/\lambda\approx 0.700$: broadside $0^\circ$ stays alias-free, yet steering to $\theta_0=60^\circ$ spawns a $0\ \mathrm{dB}$ grating lobe at $\theta=\arcsin(\sin 60^\circ - 1/0.700)\approx -34.27^\circ$.

---

**Core Checkpoint 2: A 4 cm smart speaker aliases above 4.3 kHz—why doesn't 16 kHz speech fall apart?**

Every newcomer asks this question. **Smart speakers commonly use $d=4\ \mathrm{cm}$ mic spacing, placing the half-wavelength ceiling at $f_{\mathrm{alias}}=c/(2d)=343/0.08\approx 4.29\ \mathrm{kHz}$. Yet speech front ends run at $16\ \mathrm{kHz}$ (up to $8\ \mathrm{kHz}$). Why don't frequencies from 4.3 to 8 kHz wreck localization and recognition?**

Split the answer in two: first see why a single tone spawns a ghost, then watch broadband speech expose the fake by multi-frequency voting.

**Step 1 (Why one tone spawns a 0 dB ghost): 30-second mental check at $d=4\ \mathrm{cm}$ and $f=8.575\ \mathrm{kHz}$.** Spatial sensor spacing is the exact dual of time-domain sampling ($d>\lambda/2$ mirrors $f_s<2f_{\max}$). At $d=0.04\ \mathrm{m}$ and $f=8.575\ \mathrm{kHz}$, wavelength matches spacing identically: $\lambda = 343/8575 = 0.04\ \mathrm{m} = d$. Then:

- A broadside wave ($\theta=0^\circ$) hits every mic together, giving adjacent phase $\psi = 0$.
- An endfire wave ($\theta=+90^\circ$) advances by $\psi = \frac{2\pi d}{\lambda}\sin 90^\circ = 2\pi$ per step—**one full turn, producing the exact same phase fingerprint as $0^\circ$**.

Figure 93 shows this mechanism directly. In `(a)`, $d=\lambda$ makes broadside and endfire waves sample identical phases on every mic. In `(b)`, an 8-mic $d=5\ \mathrm{cm}$ ULA steered to $+45^\circ$ spawns a $0\ \mathrm{dB}$ grating lobe entering from $-90^\circ$ above $4.02\ \mathrm{kHz}$ and sliding inward with frequency.

![Figure 93: Spatial aliasing mechanism and ULA grating-lobe map across frequency](../figures_en/fig93_spatial_aliasing_grating.png)

**Step 2 (How broadband speech disambiguates the ghost: true peak stands still, ghosts scatter).** Human speech is **wideband**, spanning hundreds of hertz to $8\ \mathrm{kHz}$. In the grating-lobe equation $\sin\theta_g = \sin\theta_{\mathrm{true}} - c/(f d)$, **true bearing $\theta_{\mathrm{true}}$ stays fixed across frequency, whereas ghost angle $\theta_g$ jumps around with $f$**.

Figure 189 demonstrates wideband voting on an 8-mic $d=4\ \mathrm{cm}$ array with a true source at $+30^\circ$ (click [open full resolution](../figures_en/fig189_wideband_grating_lobe_voting.png)):

![Figure 189: Wideband voting exposes spatial aliasing (8 mics, d=4 cm, true source at +30 deg)](../figures_en/fig189_wideband_grating_lobe_voting.png)

Read Figure 189 top to bottom:

- **Top panel `(a)` Single frequencies look alone**: At $6\ \mathrm{kHz}$, $7\ \mathrm{kHz}$, and $8\ \mathrm{kHz}$, each bin produces a full $0\ \mathrm{dB}$ ghost, yet they land at **$-68.3^\circ$, $-46.5^\circ$, and $-34.9^\circ$**. Only the true source stays locked at **$+30^\circ$** across all four frequencies.
- **Bottom panel `(b)` Four-frequency power average**: Averaging across bins keeps the true peak anchored at **`0.0 dB`**, while scattered ghosts undermine each other and collapse to **`-5.6 dB`** (measured `-5.57 dB` in Figure 189(b), about $28\%$ power). Folding in alias-free $0.3\text{--}3.4\ \mathrm{kHz}$ speech energy suppresses ghosts even further—explaining why $4\ \mathrm{cm}$ smart speakers handle $16\ \mathrm{kHz}$ speech reliably.

**Failure boundary**: If a loud interferer is a **narrowband whistle or pure-tone alarm** above $6\ \mathrm{kHz}$, wideband voting loses its low-frequency allies, and grating-lobe leakage still lets high-frequency off-axis energy through.

**10-Line Wideband Disambiguation Python Snippet**: Paste these 10 lines into a terminal to watch a wide $d=12\ \mathrm{cm}$ 4-mic ULA spawn a `0 dB` ghost at `4 kHz`, then collapse it with `2.6 / 3.3 / 4.0 kHz` averaging:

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

**Hands-On Micro-Toy (Toy 03) & Browser Lab**: Run [Toy 03 (Spatial Aliasing & 3-Freq Voting)](../micro_toys/toy03_spatial_aliasing.py) to compare safe $4\ \mathrm{cm}$ vs. wide $12\ \mathrm{cm}$ spacing, or drag frequency sliders live in the [4-Mic Interactive Lab](../assets/readme/lab/array-lab.html?lang=en):

```bash
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --mode baseline --en
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --break wide_spacing --en
.venv/bin/python micro_toys/toy03_spatial_aliasing.py --verify --en
```

**Worked Example 3-2 (Endfire Sensitivity: One $10\ \mu\mathrm{s}$ Error Across Directions)**: Beyond grating lobes, 1D ULAs suffer **endfire compression**. Differentiating $\tau_{12}=(d/c)\sin\theta$ gives the small-error mapping:

$$\begin{aligned}
\frac{\mathrm{d}\tau_{12}}{\mathrm{d}\theta}
&=\frac{d}{c}\cos\theta, &
\delta\theta&\approx\frac{c\,\delta\tau_{12}}{d\cos\theta}.
\end{aligned}\tag{3-3}$$

Take $d=4\ \mathrm{cm}$, $c=343\ \mathrm{m/s}$, and subsample jitter $\delta\tau_{12}=10\ \mu\mathrm{s}$ (physical ceiling $\tau_{\max}=d/c\approx 116.62\ \mu\mathrm{s}$):

- **Broadside ($\theta=0^\circ$)**: $\cos 0^\circ=1$, giving only **$4.91^\circ$** bias (exact arcsine $4.92^\circ$).
- **Near endfire ($\theta=85^\circ$)**: True delay $116.17\ \mu\mathrm{s}$ hugs the ceiling. A $-10\ \mu\mathrm{s}$ error inverts to $\hat\theta=\arcsin(343\times 106.17\times 10^{-6}/0.04)\approx 65.57^\circ$—a **$19.4^\circ$** bias ($4\times$ broadside). A $+10\ \mu\mathrm{s}$ error gives $126.17\ \mu\mathrm{s}>\tau_{\max}$, driving $c\tau_{12}/d$ outside $[-1,1]$ completely; code must flag out-of-range delays explicitly (all four cases in [E03-02](#e03-02); curve in Figure 139(b) below).

<a name="sec-3-2-2"></a>

#### 3.2.2 First-Order Differential Arrays (DMA): Cardioid Directivity Across a 1 cm Earbud Stem (Worked Example 3-3)

A wireless earbud stem is only about $d=1\ \mathrm{cm}$ long—under one-thirtieth of a $1\ \mathrm{kHz}$ wavelength. By Eq. (3-2), equal-weight DSB is nearly omnidirectional. Miniature wearables instead build a frontal cardioid via a **first-order Differential Microphone Array (DMA)**.

Direct subtraction $x_1(t)-x_2(t)$ stays front–back symmetric, yielding only a figure-of-eight ([E03-05](#e03-05)). Breaking symmetry to null rear noise requires **inserting an electrical delay $\tau_0=d/c$ into rear mic $x_2$ before subtracting**:

$$\begin{aligned}
y(t)&=x_1(t)-x_2(t-d/c),\\
Y(f)&=X_1(f)-e^{-\mathrm{j}2\pi fd/c}X_2(f).
\end{aligned}\tag{3-4}$$

Figure 190 connects the unit-circle chord length $|1-e^{\mathrm{j}\psi}|$ directly to four classic first-order polar patterns (click [open full resolution](../figures_en/fig190_dma_cardioid_figure8.png)):

![Figure 190: First-order DMA unit-circle chord geometry and four classic polar patterns](../figures_en/fig190_dma_cardioid_figure8.png)

In Figure 190(a), response magnitude equals the green **chord** between $(1,0)$ and $e^{\mathrm{j}\psi}$. Whenever electrical delay cancels acoustic lag ($\psi=0$), the points coincide and chord length hits zero—creating an exact null. Tuning delay and ratio $\alpha$ sweeps $B(\theta)=\alpha+(1-\alpha)\cos\theta$ across four classic shapes on the right: **omnidirectional ($\alpha=1$), figure-of-eight ($\alpha=0$), cardioid ($\alpha=0.5$, rear null at $180^\circ$), and hypercardioid ($\alpha=0.25$, nulls at $\pm 109.5^\circ$)**.

**Worked Example 3-3 (Five-Step $1\ \mathrm{cm}$ Endfire Cardioid Calculation)**: Take $d=1\ \mathrm{cm}$ ($0.01\ \mathrm{m}$), $c=343\ \mathrm{m/s}$, and $f=1\ \mathrm{kHz}$:

1. **One-way delay and phase angle**: $\Delta\tau=d/c\approx 29.15\ \mu\mathrm{s}$, giving spacing phase $\phi_{\mathrm d}=2\pi f\Delta\tau\approx 0.1832\ \mathrm{rad}\approx 10.50^\circ$.
2. **Rear incidence ($180^\circ$) exact null**: Rear sound hits $x_2$ first and reaches $x_1$ after $\Delta\tau$. Delaying $x_2$ electrically by $\Delta\tau$ matches both channels identically, giving $y(t)=0$.
3. **Frontal incidence ($0^\circ$) chord attenuation**: Frontal sound hits $x_1$ first, while $x_2$ accumulates acoustic plus electrical lag $2\phi_{\mathrm d}\approx 21.0^\circ$. Factoring the half-angle gives $|1-e^{-\mathrm{j}2\phi_{\mathrm d}}|=2\sin\phi_{\mathrm d}\approx 0.3643$, dropping speech by **$20\log_{10}0.3643\approx -8.77\ \mathrm{dB}$** (normalizing to exact cardioid $\frac{1+\cos\beta}{2}$ as $\phi_{\mathrm d}\to 0$).
4. **Independent self-noise penalty**: Subtracting two independent unit noises still adds their powers because $(-1)^2=+1$: output noise power doubles to $2\sigma_v^2$ ($+3.01\ \mathrm{dB}$). Combining $-8.77\ \mathrm{dB}$ target loss and $+3.01\ \mathrm{dB}$ noise rise yields $\mathrm{WNG}_{\mathrm{dB}}=10\log_{10}(2\sin^2\phi_{\mathrm d})\approx\mathbf{-11.78\ \mathrm{dB}}$. Adding $+8.77\ \mathrm{dB}$ makeup gain lifts circuit noise by $+11.78\ \mathrm{dB}$ ($15.07\times$ power).
5. **Impact of $1\%$ gain mismatch**: If rear mic sensitivity sits $1\%$ high ($1.01$), rear residual is $|1-1.01|=0.01$ ($-40\ \mathrm{dB}$ vs. single mic). Dividing by mismatched frontal response $|1-1.01e^{-\mathrm{j}2\phi_{\mathrm d}}|\approx 0.3663$ fills the normalized null from $-\infty\ \mathrm{dB}$ up to **$-31.28\ \mathrm{dB}$** (hear this in [E03-12](#e03-12); higher-order DMAs follow in [Chapter 5 §5.4.1](05_beamforming.md#sec-5-4-1)).

<a name="sec-3-2-3"></a>

#### 3.2.3 Two-Dimensional Rings and Three-Dimensional Spheres: Baseline Rank, 6-Mic UCA, and Rigid Spheres

Both 1D ULAs and dual-mic DMAs resolve only a 1D cone angle. Why does a planar array keep an upper/lower mirror ambiguity until one sensor steps out of plane? Stack relative baselines $\vec b_m^\top=(\vec r_m-\vec r_1)^\top$ into $(M-1)\times 3$ matrix $\mathbf G$. Equation (3-1) becomes a linear system (bottom line gives unconstrained normal shift from $\Delta\tau_z$ on orthogonal near-planar $\mathbf G=\operatorname{diag}(d,d,h)$):

$$\begin{aligned}
\mathbf G\vec u&=-c\vec\tau,\qquad \|\vec u\|_2=1,\\
\Delta u_{z,\mathrm{lin}}&=-\frac{c\,\Delta\tau_z}{h}.
\end{aligned}\tag{3-5}$$

Baseline rank $\operatorname{rank}(\mathbf G)$ counts independent spatial dimensions spanned (Figures 139 and 46):

- **$\operatorname{rank}(\mathbf G)=1$ (1D line)**: Locks $u_x$ only, leaving a **cone of confusion** around the axis.
- **$\operatorname{rank}(\mathbf G)=2$ (2D plane)**: Locks $(u_x,u_y)$, leaving symmetric **upper/lower mirrors** $u_z=\pm\sqrt{1-u_x^2-u_y^2}$.
- **$\operatorname{rank}(\mathbf G)=3$ (3D non-coplanar)**: One out-of-plane sensor locks 3D $\vec u$ uniquely. Yet height $h$ cannot be paper-thin: shrinking $h$ from $40\ \mathrm{mm}$ to $0.4\ \mathrm{mm}$ (Figure 46) multiplies condition number $100\times$, letting $1\ \mu\mathrm{s}$ jitter push $u_z$ outside $[-1,1]$ ([E03-14](#e03-14)).

![Figure 139 Geometric rank-deficiency mirror ambiguities and endfire 1/cos(theta) error amplification](../figures_en/fig139_rank_ambiguity_endfire_error.png)

![Figure 46 Unconstrained linear normal-component sensitivity and mirror delay gap on near-planar layouts](../figures_en/fig46_near_planar_sensitivity.png)

Figure 139 pairs rank 1 / 2 / 3 disambiguation on the left with Worked Example 3-2's endfire blow-up and arcsine overflow on the right.

**Worked Example 3-4 (2D 6-Mic UCA Landmarks and Dual-Frequency Disambiguation)**: Tabletop smart speakers often use a 6-mic ring of radius $r=3.75\ \mathrm{cm}$ (diameter $D=7.5\ \mathrm{cm}$, $60^\circ$ spacing, adjacent chord $d=r=3.75\ \mathrm{cm}$):

1. **Exact horizontal alias ceiling $d<\lambda/\sqrt{3}$ ($5.28\ \mathrm{kHz}$)**: The six hexagon vertices form three horizontal rows spaced by $d_\perp=\frac{\sqrt{3}}{2}d$. Separating front from back requires $d_\perp<\lambda/2 \iff d<\lambda/\sqrt{3}\approx 0.577\lambda$, giving critical frequency **$f_*=c/(\sqrt{3}d)\approx 5280.8\ \mathrm{Hz}$**—wider than the naive chord estimate $4.57\ \mathrm{kHz}$ (reciprocal-lattice proof in [Tucker et al., IEEE SPL 2022](https://doi.org/10.1109/LSP.2022.3224834) and the [Advanced Deep Dive](../deep-dives_en/doa-bf-advanced.md#sec-1-1)). In general, full 3D aliasing occurs when every baseline phase difference is an integer turn:

   $$\begin{aligned}
   \frac{(\vec r_m-\vec r_1)^\top(\vec u-\vec v)}{\lambda}&\in\mathbb{Z}
   \qquad(m=2,\dots,M).
   \end{aligned}\tag{3-6}$$

2. **Exact circular beamwidth**: With 0-based loop index $i=0,\dots,M-1$ for mic $m=i+1$, equal-weight UCA response reads:

   $$\begin{aligned}
   \vec u_\theta&=(\sin\theta,\cos\theta,0)^\top,\\
   \psi_i&=\kappa\,\vec r_{i+1}^\top(\vec u_\theta-\vec u_{\theta_0}),\\
   B(f,\theta;\theta_0)&=\frac1M\sum_{i=0}^{M-1}e^{\mathrm{j}\psi_i}.
   \end{aligned}\tag{3-7}$$

   Root-finding yields exact $\mathrm{HPBW}=220.23^\circ$ at $1\ \mathrm{kHz}$ ($D/\lambda\approx 0.219$, weak low-frequency directivity), tightening to **$47.31^\circ$** at $4\ \mathrm{kHz}$ ($D/\lambda\approx 0.875$). A continuous ring approaches $J_0$, with a $-7.90\ \mathrm{dB}$ first sidelobe ([Appendix C §18.6.1](18_appendix-advanced-math.md#sec-18-6-1)).

3. **Why add a 7th center mic ($6+1$ UCA)**: An open ring hits a standing-wave blind spot at Bessel zero $J_0(\kappa r)=0$ (**$3.50\ \mathrm{kHz}$** for $r=3.75\ \mathrm{cm}$). A center mic at $r=0$ always has $J_0(0)=1$, rescuing the omnidirectional mode (though it does not eliminate $8\ \mathrm{kHz}$ horizontal aliasing; check [E03-08](#e03-08)).

4. **Multi-frequency relative manifold disambiguation above $5.28\ \mathrm{kHz}$ (Figure 47)**: Because unknown speech bin amplitude $\beta$ varies across frequency, least-squares projection cancels $\beta$ per bin, leaving normalized coherence $\rho_f$ and residual $\eta_f$ between true steering $\vec a_t$ and candidate $\vec a_c$:

   $$\begin{aligned}
   \hat\beta&=\underset{\beta\in\mathbb{C}}{\arg\min}\|\vec a_t-\beta\vec a_c\|_2^2
   =\frac{\vec a_c^H\vec a_t}{\vec a_c^H\vec a_c},\\
   \rho_f&=\frac{|\vec a_c^H\vec a_t|}{\|\vec a_c\|_2\|\vec a_t\|_2},\\
   \eta_f&=\frac{\|\vec a_t-\hat\beta\vec a_c\|_2^2}{\|\vec a_t\|_2^2}=1-\rho_f^2.
   \end{aligned}\tag{3-8}$$

   ![Figure 47 Multi-frequency relative manifold comparison on a 6-mic ring](../figures_en/fig47_hexagon_multifrequency.png)

   In Figure 47, symmetric $8\ \mathrm{kHz}$ aliases $\vec u$ ($48.69^\circ$) and $\vec v$ ($131.31^\circ$) both score $1$ on the dashed $8\ \mathrm{kHz}$ curve. At $4\ \mathrm{kHz}$ (solid curve), false direction $\vec v$ drops to $\rho_f^2=1/9\approx 0.111$ ($\eta_f=8/9$), cleanly breaking the tie (full check and octave-ULA counterexample in [E03-15](#e03-15)).

**3D spherical arrays and rigid-baffle scattering**: Covering full $4\pi$ space (such as 32-mic spheres) separates **open spheres** from **rigid spheres** by radial gain at spherical-harmonic order $l$ (radius $R$, derivative of second-kind spherical Hankel function $h_l^{(2)\prime}$):

$$\begin{aligned}
b_l^{\mathrm{open}}(\kappa R)&=4\pi\mathrm{j}^l\,j_l(\kappa R),\\
b_l^{\mathrm{rigid}}(\kappa R)&=\frac{4\pi\mathrm{j}^{l-1}}{(\kappa R)^2\,h_l^{(2)\prime}(\kappa R)}.
\end{aligned}\tag{3-9}$$

Open spheres go deaf at Bessel zeros $j_l(\kappa R)=0$ (e.g., $4.08\ \mathrm{kHz}$ for $R=4.2\ \mathrm{cm}$). Rigid spheres excite quadrature scattered waves, guaranteeing $|b_l^{\mathrm{rigid}}(\kappa R)|>0$ everywhere by the Wronskian identity ([Appendix C §18.6.3](18_appendix-advanced-math.md#sec-18-6-3), [Chapter 14 §14.2](14_spatial-wearable-arrays.md#sec-14-2)). Remember that rigid scattering magnifies low-frequency effective delay to $1.5\times$ free-field diameter, biasing naive free-field DOA estimates ([E03-17](#e03-17)).

<a name="sec-3-2-4"></a>

#### 3.2.4 Four Design Rules, Sensor-Count Trade-Offs, and Selection Checklist

Four rules distill all 1D–3D physics: (1) angular resolution tracks electrical size $D/\lambda$; (2) topology must match target angular coverage and rank; (3) rigid baffles and tabletops belong inside the manifold; and (4) **doubling mics adds only $+3.01\ \mathrm{dB}$ WNG while covariance storage scales as $O(M^2)$ and inversion as $O(M^3)$** (Figure 9; click [open full resolution](../figures_en/fig09_tradeoffs.png)).

![Figure 9 Microphone count, ideal White Noise Gain, and covariance data scaling](../figures_en/fig09_tradeoffs.png)

Follow a five-step selection checklist at project kickoff:

1. Fix speech band $[f_{\min},f_{\max}]$ and angular coverage (1D ULA, 2D UCA, or 3D sphere).
2. Lock alias-free spacing from $f_{\max}$ ($c/(2f_{\max})$ for a ULA; $c/(\sqrt{3}f_{\max})$ for a 6-mic UCA).
3. Check the low-frequency mainlobe from $f_{\min}$ and enclosure span $D_{\max}$; switch to a DMA or superdirective design if $D_{\max}\ll\lambda_{\max}$.
4. Trade sensor count $M$ across WNG, interference DOFs ($\le M-1$), and compute cost.
5. Verify out-of-plane conditioning, baffle scattering, tabletop comb notches, and port sealing tolerances.

<a name="sec-3-3"></a>

### 3.3 Sparse Arrays and Difference Coarrays: The Four-Piece Ruler Intuition

<a name="sec-3-3-1"></a>

#### 3.3.1 Complex-Free Sparse Ruler Game: How Four Physical Sensors Span a Seven-Mic Aperture

Uniform arrays waste many repeated spacings: a 6-mic ULA `{0,1,2,3,4,5}` measures spacing `1` five times yet caps its span at `5`. **Sparse arrays** work like a **clever ruler missing middle ticks**. Place just 4 physical mics at integer ticks **`{0, 1, 4, 6}`** (dropping ticks `2, 3, 5`) and inspect every pairwise difference $p_i-p_j$:

- Missing spacing `2`? Built from `6 - 4 = 2`!
- Missing spacing `3`? Built from `4 - 1 = 3`!
- Missing spacing `5`? Built from `6 - 1 = 5`!
- Together with `0, 1, 4, 6` and their negatives, pairwise differences fill **all 13 consecutive integer lags from `-6` to `+6` without a single hole**, matching a continuous 7-mic virtual ULA `{0,1,2,3,4,5,6}`!

Figure 191 captures this complex-free four-piece ruler trick in one glance (click [open full resolution](../figures_en/fig191_sparse_ruler_virtual_coarray.png)):

![Figure 191: Sparse-array four-piece ruler game building a continuous 7-mic virtual aperture](../figures_en/fig191_sparse_ruler_virtual_coarray.png)

Why do second-order array statistics care only about pairwise differences? In spatial covariance $R_{ij}=\mathbb{E}[X_i X_j^*]$, conjugating channel $j$ subtracts sensor coordinates inside $e^{\mathrm{j}\kappa(\vec r_i-\vec r_j)^\top\vec u}$. Collecting all unique ordered differences forms the **difference coarray**.

Figure 10 compares three classic $M=6$ arrays (in half-wavelength units). A 6-mic ULA `{0,1,2,3,4,5}` yields 11 consecutive lags (6 virtual mics). A **nested array** `{0,1,2,3,7,11}` fills `-11..+11` with 23 hole-free lags (12 virtual mics). A **coprime array** `{0,3,4,6,8,9}` spans 17 lags with holes at $\pm 7$, leaving hole-free segment `-6..+6` (7 virtual mics; see [E03-01](#e03-01) and [E03-11](#e03-11)).

![Figure 10 Sparse arrays and difference coarrays](../figures_en/fig10_sparse_array.png)

Keep two limits straight. First, virtual lags are second-order statistics rearranged from $M\times M$ covariances—**hardware captures no extra audio channels**, so they serve uncorrelated subspace DOA beyond $M-1$ sources rather than conventional waveform capture. Second, at fixed $0.11\ \mathrm{m}$ span, equal-weight DSB gives both 6-mic ULA and nested arrays $\approx 33.87^\circ$ HPBW and $7.78\ \mathrm{dB}$ WNG, yet nested-array gaps raise peak sidelobes from $-12.43\ \mathrm{dB}$ to $-5.60\ \mathrm{dB}$.

<a name="sec-3-3-2"></a>

#### 3.3.2 Extracting Virtual Lags from Physical Covariance and Deep-Dive Link [★★★ Deep Dive]

For $K$ uncorrelated far-field sources (powers $P_k$) plus white noise $\sigma_v^2$, physical covariance entries and lag averages (0-based ticks $p_i$, $i,j=0,\dots,M-1$) read:

$$\begin{aligned}
R_{ij}&=\sum_{k=1}^{K}P_k\,
e^{\mathrm{j}\kappa(\vec r_{i+1}-\vec r_{j+1})^\top\vec u_k}
+\sigma_v^2\delta_{ij},\\
\hat r[\ell]&=\frac{1}{N_\ell}
\sum_{(i,j):\,p_i-p_j=\ell}\hat R_{ij}.
\end{aligned}\tag{3-10}$$

Filling contiguous lags $\hat r[-L],\dots,\hat r[+L]$ into $(L+1)\times(L+1)$ Toeplitz matrix $T_{\alpha\beta}=\hat r[\alpha-\beta]$ and applying spatial smoothing $\mathbf R_{\mathrm{ss}}=\frac{1}{L+1}\mathbf T\mathbf T^H$ restores full signal rank and positive semidefiniteness for Chapter 4 MUSIC/ESPRIT to resolve $K>M-1$ sources (e.g., 3 mics `{0,1,3}` resolving 3 sources).

> **Direct Link to Full Derivations**: Closed-form nested and extended-coprime DOF proofs, Khatri–Rao vectorization $\operatorname{vec}(\mathbf R_{xx})=(\mathbf A^*\diamond\mathbf A)\vec p+\sigma_v^2\operatorname{vec}(\mathbf I_M)$, the 3-to-4-mic hand calculation, and single-snapshot non-PSD counterexamples live in **[Advanced Deep Dive: Sparse Arrays and Nested/Coprime Difference Coarrays](../deep-dives_en/doa-bf-advanced.md#sec-1-1)**, paired with [E03-07](#e03-07) and [Vol. 3 Solutions](../solutions_en/exercises/ch03.md#e03-07).

<a name="sec-3-3-3"></a>

#### 3.3.3 Practical Hurdles and Wideband Harmonic Nested Subarrays

Deploying sparse coarrays on indoor speech hits three hurdles: (1) coherent early reflections break equal-lag invariance and finite snapshots add variance; (2) fixed coordinates change electrical spacing across octaves; (3) dense inner nested elements increase mutual coupling.

Speech products more commonly use **wideband harmonic nested subarrays**—a distinct idea sharing the word "nested." Overlapping symmetric uniform subarrays with doubling spacings let tight spacings serve high bands and wide spacings serve low bands. Placing **9 physical mics** at $\{-16,-8,-4,-2,0,2,4,8,16\}\ \mathrm{cm}$ builds three 5-mic subarrays at $d=2,4,8\ \mathrm{cm}$, cleanly spanning $4\text{--}8$, $2\text{--}4$, and $1\text{--}2\ \mathrm{kHz}$.

<a name="sec-3-4"></a>

### 3.4 Array Calibration and Hardware Mismatches: When Microphones Differ

On a real factory floor, MEMS capsules carry $\pm 1\ \mathrm{dB}$ sensitivity scatter, molded housings vary by fractions of a millimeter, glue thickness varies across ports, and inverted wiring flips phase by $180^\circ$ (Clinic G03). Figure 140 visualizes how three hardware mismatches directly degrade steering vectors and baseline DSB beampatterns (click [open full resolution](../figures_en/fig140_array_hardware_mismatch.png)):

![Figure 140 Three major hardware mismatches degrading steering vectors and baseline DSB beampatterns](../figures_en/fig140_array_hardware_mismatch.png)

Check all three DSB distortions in Figure 140:

- **Panel `(a)` Gain/phase mismatch ($\pm 2\ \mathrm{dB},\pm 20^\circ$)**: Imperfect vector cancellation fills deep natural nulls up to **`-26 dB`** and lifts sidelobes.
- **Panel `(b)` Position tolerance ($\pm 4\ \mathrm{mm}\ @\ 4\ \mathrm{kHz}$)**: Short wavelengths turn millimeter offsets into scattered phases, raising sidelobes across the band.
- **Panel `(c)` Inter-channel clock skew ($45\ \mu\mathrm{s}/\text{mic}\ @\ 3\ \mathrm{kHz}$)**: A linear delay ramp mimics a false steering slope, pushing the DSB mainlobe **`+23°`** off target and dropping $0^\circ$ gain by **`-12.9 dB`**.

<a name="sec-3-4-1"></a>

#### 3.4.1 Gain–Phase Calibration and the ULA Phase-Ramp Ambiguity

At a fixed frequency, record $q=1,\dots,Q$ single-source scenes ($T$ frames each, 1-based physical mics $m=1,\dots,M$). With complex channel gains $g_m(f)=[1+\Delta g_m(f)]e^{\mathrm{j}\Delta\phi_m(f)}$, the narrowband mismatch model and least-squares cost $\mathcal J$ read:

$$\begin{aligned}
g_m(f)&=[1+\Delta g_m(f)]\,e^{\mathrm{j}\Delta\phi_m(f)},\\
\vec x_{qt}&=\operatorname{diag}(\vec g)\,\vec a(\theta_q)\,s_{qt}+\vec n_{qt},\\
\mathcal J&=\sum_{q,t,m}\bigl|x_{qtm}-g_m a_m(\theta_q)s_{qt}\bigr|^2.
\end{aligned}\tag{3-11}$$

Fixing $g_1=1$ removes global scale ambiguity, yet blind ULA self-calibration still faces a **linear phase-ramp ambiguity**. With $i=m-1$, adding linear phase ramp $g'_m=g_m e^{-\mathrm{j}\kappa i d\delta}$ while shifting every bearing by $\sin\theta'_q=\sin\theta_q+\delta$ leaves $g'_m a_m(\theta'_q)\equiv g_m a_m(\theta_q)$ identical. Blind estimation cannot separate a linear phase ramp (or linear hardware delay ramp $\tau_{\mathrm{cal},m} + i d\delta/c$) from rotating the whole room. Our [self-calibration demo](../codes/chapters/ch03/examples/self_calibration_demo.py) confirms this: a $+5^\circ$ anchor error yields near-zero residual while biasing all estimated bearings—**tiny residuals prove self-consistency, not anchor accuracy**.

Factory calibration therefore uses known source directions and reference predictors $z_i$ ($i=1,\dots,Q$) in closed-form complex least squares (conjugating $z_i^*$ in the numerator; hand check in [E03-10](#e03-10), noisy-reference bias in [E03-13](#e03-13)):

$$\begin{aligned}
\hat g&=\underset{g\in\mathbb{C}}{\arg\min}\sum_{i=1}^{Q}|y_i-g z_i|^2
=\frac{\sum_{i=1}^Q z_i^* y_i}{\sum_{i=1}^Q |z_i|^2}.
\end{aligned}\tag{3-12}$$

For slow aging or dust clogging after deployment, diffuse-field auto-power ratios $\hat\gamma_m(f)=\sqrt{\bar\Phi_{mm}(f)/\bar\Phi_{11}(f)}$ track relative magnitudes when ambient sound dominates self-noise (remembering that auto-power drops phase, needs low-coherence gating against nearby fans, and needs minimum ambient-level gating in quiet rooms).

<a name="sec-3-4-2"></a>

#### 3.4.2 Mutual Coupling Compensation and Acoustic Cavity Mismatches

When compact PCB routing causes angle-independent electrical crosstalk, an $M\times M$ coupling matrix $\mathbf C(f)$ models the mixing. Left-multiplying by exact $\mathbf C^{-1}$ scales **post-coupling** ADC readout noise $\vec n_{\mathrm{post}}$ by $\mathbf C^{-1}$:

$$\begin{aligned}
\vec x&=\mathbf C(\vec s+\vec n_{\mathrm{pre}})+\vec n_{\mathrm{post}},\\
\mathbf C^{-1}\vec x&=\vec s+\vec n_{\mathrm{pre}}+\mathbf C^{-1}\vec n_{\mathrm{post}}.
\end{aligned}\tag{3-13}$$

Strong coupling shrinks the smallest singular value of $\mathbf C$, blowing up readout noise. Adding absolute diagonal loading $\varepsilon>0$ (or relative $\varepsilon=\alpha_{\mathrm{dl}}\operatorname{tr}(\mathbf C^H\mathbf C)/M$) solves Tikhonov regularized least squares with bounded singular-value gain $\sigma/(\sigma^2+\varepsilon)$ ([E03-09](#e03-09), [Chapter 0 §0.3.3](00_math-foundations.md#sec-0-3-3), and [Card M-03](../deep-dives_en/math-toolbox.md#card-m03)):

$$\begin{aligned}
\mathcal J(\vec v)&=\|\mathbf C\vec v-\vec x\|_2^2+\varepsilon\|\vec v\|_2^2,\\
\hat{\vec s}&=\underset{\vec v}{\arg\min}\,\mathcal J(\vec v),\\
(\mathbf C^H\mathbf C+\varepsilon\mathbf I)\hat{\vec s}&=\mathbf C^H\vec x.
\end{aligned}\tag{3-14}$$

Mechanical packaging adds two acoustic mismatches. First, **tabletop comb filtering** arises when a housing sits off a hard surface: flush mounting ($h\to 0$) adds $+6\ \mathrm{dB}$ without notches, whereas lifting by $h$ (e.g., $2\ \mathrm{cm}$) carves notches at odd quarter-wavelengths $f=(2k+1)c/(4h)$ (first notch at $4.29\ \mathrm{kHz}$). Second, **MEMS port Helmholtz resonance** peaks at $8\text{--}15\ \mathrm{kHz}$ for short straight ports, whereas narrow ducts drop peaks into $3\text{--}8\ \mathrm{kHz}$ where glue variations worsen high-band mismatch ([Chapter 10 §10.2](10_engineering-practice.md#sec-10-2)).

<a name="sec-3-4-3"></a>

#### 3.4.3 Sensor Position Self-Calibration: Anchored Surveying vs. Anchor-Free Degrees of Freedom

Coordinate errors scale linearly with frequency into phase errors. With relative baseline error $\delta\vec b_m=\Delta\vec r_m-\Delta\vec r_1$, steering phase error (in $\mathrm{rad}$) is:

$$\begin{aligned}
\Delta\phi_m&=\frac{2\pi f}{c}\,\delta\vec b_m^\top\vec u.
\end{aligned}\tag{3-15}$$

A $2\ \mathrm{mm}$ axial offset shifts phase by $2.1^\circ$ at $1\ \mathrm{kHz}$ endfire, rising to $16.8^\circ$ at $8\ \mathrm{kHz}$ (degrading subtraction residual to $\approx -11\ \mathrm{dB}$).

- **Anchored surveying**: Playing test audio from known directions $\vec u_q$ stacks 3D baseline $\vec b$ and unknown fixed delay offset $\ell_t=c\delta_t$ into $\mathbf D\,\vec p_{\mathrm{cal}}=c\vec\tau$ ($\mathbf D=[-\mathbf U,\,\vec 1_Q]$, $\vec p_{\mathrm{cal}}=(\vec b^\top,\ell_t)^\top$). **Test sources must span at least two distinct elevations**, or constant $-u_{q,z}$ becomes collinear with $\vec 1_Q$, making height $b_z$ inseparable from hardware delay $\delta_t$ (see [E03-16](#e03-16) and [Vol. 3 Solutions](../solutions_en/exercises/ch03.md#e03-16)).
- **Anchor-free self-calibration**: Jointly recovering unknown sources and sensors leaves global rigid translation, rotation, and reflection free (plus global scale from far-field angles alone; see [Zhayida et al., 2016](https://arxiv.org/abs/1610.02392)).

<a name="sec-3-4-4"></a>

#### 3.4.4 Mismatch Sensitivity Table and Factory Screening Blind Spots

The table below summarizes five typical hardware mismatches, their primary impact, and engineering fixes:

| Mismatch Type | Example Scale | First Impacted Metric | Quantitative Consequence | Engineering Countermeasure |
|---|---|---|---|---|
| **Gain mismatch** | $1\%$ ($\approx 0.1\ \mathrm{dB}$) | Differential null | $-40\ \mathrm{dB}$ vs. single mic; $\approx -31\ \mathrm{dB}$ normalized to mainlobe | Controlled-field relative gain calibration |
| **Phase mismatch** | $2^\circ$ (high band) | High-band nulls & peaks | Equals $0.24\ \mathrm{mm}$ at $8\ \mathrm{kHz}$; raises sidelobes | Per-bin complex response calibration |
| **Position error** | $2\ \mathrm{mm}$ projected | High-band steering vector | $2.1^\circ$ at $1\ \mathrm{kHz}$ ($-29\ \mathrm{dB}$); $16.8^\circ$ at $8\ \mathrm{kHz}$ ($-11\ \mathrm{dB}$) | Anchored or anchor-free 3D surveying |
| **Coupling & baffle** | Housing & $f$-dependent | Nulls & mainlobe shape | Departs from free-field plane-wave manifold | Measured manifold or regularized inverse |
| **Clock drift** | $50\ \mathrm{ppm}$ relative | Systematic TDOA bias | Slips $0.18\ \mathrm{s}$ in $1\ \mathrm{h}$, swamping microsecond TDOAs | Shared hardware clock or online sync |

Watch one notorious **factory screening blind spot: low-frequency gasket micro-leaks**. A micron-scale gap in MEMS sealing foam shifts its first-order acoustic high-pass pole from $25\ \mathrm{Hz}$ to $80\ \mathrm{Hz}$. At a standard $1\ \mathrm{kHz}$ QC tone, sensitivity shifts by just **$-0.025\ \mathrm{dB}$** and passes easily. At $100\ \mathrm{Hz}$, however, the leak injects a **$24.6^\circ$** parasitic phase lead—$11.7\times$ the entire physical phase across a $2\ \mathrm{cm}$ baseline—flipping a cardioid backward ([E03-18](#e03-18)). Always add a $100\text{--}125\ \mathrm{Hz}$ low-frequency gain–phase gate on differential lines, and equalize curved phase poles with digital biquad IIR filters rather than integer sample delays.

With array geometry and calibration in place, [Chapter 4](04_doa-estimation.md) launches into multichannel algorithms, building Sound Source Localization (DOA estimation) from GCC-PHAT upward.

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

- **Starting hint**: Apply integer-turn condition Eq. (3-6) across all ring baselines, then check whether the center-to-ring baseline also gives an integer turn.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-08](../solutions_en/exercises/ch03.md#e03-08)
</details>

<a id="e03-09"></a>

#### E03-09: The Coupling Matrix Is Invertible — Why Is Post-Compensation Noise Still Large?

Given $\vec x=\mathbf C\vec s+\vec n$ with coupling matrix

$$\mathbf C=\begin{bmatrix}1&0.9\\0.9&1\end{bmatrix}$$

and independent unit-variance noise $\vec n$ added **after** coupling ($\mathbb{E}[\vec n\vec n^H]=\mathbf I_2$), compare exact inversion against Tikhonov regularization in Eq. (3-14) with $\varepsilon=0.01$.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-09">
<summary>Hint and Full Solution (Vol. 3 · E03-09)</summary>

- **Starting hint**: Find eigenvalues $1.9$ and $0.1$ of $\mathbf C$, then compare noise amplification $1/\sigma^2$ against regularized $\sigma^2/(\sigma^2+\varepsilon)^2$.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-09](../solutions_en/exercises/ch03.md#e03-09)
</details>

<a id="e03-10"></a>

#### E03-10: Hand-Calculating a Complex Channel Calibration Factor from Two Observations

Known clean input $\vec z=[1,2\mathrm{j}]^\top$ and true gain $g=1+0.5\mathrm{j}$ suffer additive noise $\vec n=[0.1,-0.2\mathrm{j}]^\top$, yielding $\vec y=[1.1+0.5\mathrm{j},-1+1.8\mathrm{j}]^\top$. Estimate $\hat g$ via Eq. (3-12), compute residuals and squared norm, and state how to handle $\vec z=\vec 0$.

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

Consider a noiseless-output channel $y_i=2s_i$ ($g=2$) where only noisy reference $z_i=s_i+e_i$ (independent error $e_i$) is observed. Estimate $\hat g$ via Eq. (3-12) from these four equal-weight observations:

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

Complete three tasks: (1) check TDOAs and rank for $h=0$ (coplanar 3-mic array); (2) evaluate $\operatorname{rank}(\mathbf G)$, $\kappa_2(\mathbf G)$, third TDOA, and mirror TDOA gap for $h=0.04,0.004,0.0004\ \mathrm{m}$; (3) keeping horizontal TDOAs exact and adding $+1\ \mathrm{\mu s}$ to the third TDOA, compute the **unconstrained linear inverse** via Eq. (3-5) and explain why it cannot serve as a unit direction.

<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-14">
<summary>Hint and Full Solution (Vol. 3 · E03-14)</summary>

- **Starting hint**: Evaluate $\Delta u_{z,\mathrm{lin}} = -c\Delta\tau_z/h$ across all three heights and check whether $\|\hat{\vec u}_{\mathrm{lin}}\|_2 = 1$ still holds.
- **Full derivation and check**: See [solutions_en/exercises/ch03.md#e03-14](../solutions_en/exercises/ch03.md#e03-14)
</details>

<a id="e03-15"></a>

#### E03-15: Allowing Unknown Per-Frequency Source Amplitudes — Can Multiple Frequencies Still Separate Aliased Directions?

Using [E03-08](#e03-08)'s 6-mic ring ($r=0.0375\ \mathrm{m}$, reference at $(r,0,0)$), fix the horizontal aliased pair constructed at the **$8\ \mathrm{kHz}$ wavelength** (keeping geometric unit vectors fixed across frequencies):

$$\vec u=(a,b,0)^\top,\qquad\vec v=(a,-b,0)^\top,$$

where $b=(343/8000)/(\sqrt{3}r)\approx0.6601$ and $a=\sqrt{1-b^2}\approx0.7512$. Allowing unknown per-frequency source amplitudes, compute normalized residuals at $4\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$ via §3.2.3 Eq. (3-8), verify floating-point and PCM16 residuals on synthetic 6-channel WAVs, and construct an octave-spaced ULA counterexample.

Companion listening (bundled synthetic PCM; listen in this order):

- [Center source reference: mono](../codes/chapters/ch03/geometry_audio/geometry_reference.wav)
- [Direction $\vec u$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_u.wav)
- [Direction $\vec v$: 6-channel observation](../codes/chapters/ch03/geometry_audio/geometry_v.wav)

Generation parameters and checksums for every file are in the [audio parameter and checksum manifest](../codes/chapters/ch03/geometry_audio/MANIFEST.json).


<details class="tutorial-details is-hint" data-pdf="summary-ref" data-ref="../solutions_en/exercises/ch03.md#e03-15">
<summary>Hint and Full Solution (Vol. 3 · E03-15)</summary>

- **Starting hint**: Project true steering vector $\vec a_t$ onto candidate $\vec a_c$ via Eq. (3-8) at $4\ \mathrm{kHz}$ and $8\ \mathrm{kHz}$ to separate $\rho_f$ and $\eta_f$.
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

> 📄 Page Info: 13 figures | [Back to Overview](00_overview.md)
